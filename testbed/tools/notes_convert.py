#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Детерминированная конвертация NOTES.md полигона в строгий формат SPEC Прил. B.

Пункт 4 плана улучшений судейства (EVAL_IMPROVEMENT_PLAN §2.3): полигонные NOTES
лежат в свободном авторском формате, из-за чего `parse_difficulties` и
`parse_invariant_lines` дают 0 у всех 38 пар → блок C и `notes_lines` гейта I
молча мертвы.

Конвертер делает две вещи детерминированно (без LLM), оставляя остальное
агенту-вычитчику:

1. `## Трудные места`  →  `- id: NM-NN | ожидание: <X> | описание: <Y>`
   Пункты извлекаются из нумерованного списка, маркированного списка,
   таблицы или абзацев `**термин** — …`. `expectation` получает эвристику
   (см. `_guess_expectation`); это НЕ ломает метрику (`score_c` по нему не
   сверяет), неточные лейблы правит агент-вычитчик.

2. `## Что должен сохранить перевод`  →  ```invariants с точными строками.
   Строки — побайтовые литералы, которые присутствуют в ОБОИХ языковых
   файлах пары (en.md ∩ ru.md). Это принципиально: NOTES один на пару, а
   прогонов два с разными оригиналами; строка из одного оригинала дала бы
   ложный FAIL гейта I на противоположном направлении (§5.1 — точное
   побайтовое присутствие). Кандидаты: inline-код (только литералы
   синтаксиса через `_is_code_literal`), URL, шорткоды/маркеры — плюс
   backtick-литералы из авторской секции сохранения. Всё фильтруется по
   фактическому присутствию в обоих файлах.

Использование:
    python3 testbed/tools/notes_convert.py [--repo-root PATH] [--pair D/P ...]
                                           [--apply] [--verbose]

Без --apply — только dry-run: печатает, что изменилось бы, файлы не трогает.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
_eval_dir = _project_root / "testbed" / "eval"
for _p in (str(_project_root), str(_eval_dir)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import invariants as inv  # noqa: E402


# ---------------------------------------------------------------------------
# Извлечение секции по заголовку
# ---------------------------------------------------------------------------

def _section(text: str, title_re: str) -> str | None:
    """Тело секции `## <title_re>` до следующего заголовка уровня 2+."""
    m = re.search(r"^##\s+" + title_re + r"\s*$", text, re.MULTILINE)
    if not m:
        return None
    start = m.end()
    nxt = re.search(r"^##", text[start:], re.MULTILINE)
    end = start + (nxt.start() if nxt else len(text[start:]))
    return text[start:end]


# ---------------------------------------------------------------------------
# Трудные места
# ---------------------------------------------------------------------------

def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def _guess_expectation(desc: str, term: str) -> str:
    """Эвристика expectation. Не влияет на score_c — только контекст C-агенту.

    'не-перевод' — когда описание прямо говорит не переводить / это идентификатор
    или код; иначе 'перевод'.
    """
    hay = (term + " " + desc).lower()
    notrans = re.search(
        r"не перевод|не translating|не пер.\s*вод|не перевести|"
        r"идентификатор|имя переменной|не трогать|leave|do not translate|"
        r"остается латиницей|остаётся латиницей|не менять",
        hay,
    )
    if notrans:
        return "не-перевод"
    codeish = re.search(r"`[^`]*[()\[\]{}<>|/@#;:.,=+*/\\$%^&~_][^`]*`|\b[A-Z][A-Za-z]+\(\)", desc)
    if codeish:
        return "не-перевод"
    return "перевод"


def _term_from_item(body: str) -> str:
    """Термин = жирный `**...**` или обратные кавычки в начале, иначе первое слово."""
    m = re.search(r"\*\*(.+?)\*\*", body)
    if m:
        return _clean(m.group(1))
    m = re.search(r"`(.+?)`", body)
    if m:
        return _clean(m.group(1))
    return _clean(body.split("—")[0].split(":")[0].split("/")[0])[:60]


def _extract_difficulty_items(section_text: str) -> list[str]:
    """Извлекает тела пунктов трудных мест (без префикса маркера/номера)."""
    items: list[str] = []
    ordered = re.compile(r"^\s*\d+[.)]\s+(.*)$")
    bullet = re.compile(r"^\s*[-*]\s+(.*)$")
    table_row = re.compile(r"^\s*\|(.+)\|\s*$")

    # Таблица (например RFC2119): строки данных → пункты из joined ячеек
    if any(table_row.match(l) for l in section_text.splitlines()):
        lines = section_text.splitlines()
        # индекс строки-разделителя (---)
        sep_idx = None
        for k, l in enumerate(lines):
            m = table_row.match(l)
            if m and re.match(r"^\s*:?-{2,}", m.group(1)):
                sep_idx = k
                break
        for k, line in enumerate(lines):
            m = table_row.match(line)
            if not m:
                continue
            row = m.group(1)
            if re.match(r"^\s*:?-{2,}", row):
                continue  # separator
            if sep_idx is not None and k == sep_idx - 1:
                continue  # header строка таблицы
            cells = [c.strip() for c in row.split("|")]
            body = " — ".join(c for c in cells if c)
            if body:
                items.append(body)
        if items:
            return items

    for line in section_text.splitlines():
        m = ordered.match(line) or bullet.match(line)
        if m:
            items.append(m.group(1).strip())
    if items:
        return items

    # prose: абзацы с жирным/стрелкой → каждый непустой абзац = пункт
    for para in re.split(r"\n\s*\n", section_text):
        p = para.strip()
        if p:
            items.append(_clean(p))
    return items


def _make_id(domain: str, pair: str, idx: int) -> str:
    """Стабильный читаемый id: NM-<NN> (уникален в пределах NOTES)."""
    return f"NM-{idx:02d}"


# ---------------------------------------------------------------------------
# Invariants — гарвест побайтовых литералов из пересечения обоих оригиналов
# ---------------------------------------------------------------------------

def _candidate_literals(en_text: str, ru_text: str, notes_save_text: str) -> list[str]:
    """Побайтовые литералы, присутствующие во всех существующих оригиналах пары.

    NOTES один на пару, а прогонов два (en2ru/ru2en) с разными оригиналами;
    строка из одного оригинала дала бы ложный FAIL гейта I на противоположном
    направлении (§5.1 — точное побайтовое присутствие). Поэтому кандидаты
    фильтруются по факту присутствия во ВСЕХ непустых языковых файлах пары
    (для no_reference-пар это единственный оригинал).

    Порядок детерминирован: сортировка по длине (убывает), затем лексикографически,
    с удалением подстрок других кандидатов (чтобы не плодить вложенные строки).
    """
    originals = [t for t in (en_text, ru_text) if t.strip()]
    norm_originals = [inv.normalize(t) for t in originals]

    raw: list[str] = []

    def struct_from(t: str) -> None:
        n = inv.normalize(t)
        for x in inv._extract_inline_code(n):
            if inv._is_code_literal(x):
                raw.append(x.strip("`"))
        for u in inv._extract_urls(n):
            raw.append(u)
        for mk in inv._extract_markers(n):
            raw.append(mk)

    for t in originals:
        struct_from(t)

    # backtick-литералы из авторской секции «Что должен сохранить»
    if notes_save_text:
        for m in re.finditer(r"`([^`]+)`", notes_save_text):
            raw.append(m.group(1))

    # фильтр: побайтово во всех существующих оригиналах
    kept = []
    for s in raw:
        s = s.strip()
        if not s:
            continue
        if all(s in n for n in norm_originals):
            kept.append(s)

    # дедуп + удаление строк, являющихся подстрокой другой оставшейся
    uniq = sorted(set(kept), key=lambda x: (-len(x), x))
    result: list[str] = []
    for s in uniq:
        if any(s != o and s in o for o in result):
            continue
        result.append(s)
    return result


# ---------------------------------------------------------------------------
# Сборка строгой секции
# ---------------------------------------------------------------------------

def _render_save_section(invariants: list[str]) -> str:
    if not invariants:
        lines = ["```invariants", "```"]
    else:
        lines = ["```invariants"] + invariants + ["```"]
    return "## Что должен сохранить перевод\n\n" + "\n".join(lines) + "\n"


def _render_difficulties_section(items: list[str], domain: str, pair: str) -> str:
    lines = []
    for i, body in enumerate(items, start=1):
        term = _term_from_item(body)
        exp = _guess_expectation(body, term)
        idv = _make_id(domain, pair, i)
        desc = _clean(body)
        # описание не должно содержать '|', ломающий парсер полей
        desc = desc.replace("|", "¦")
        lines.append(f"- id: {idv} | \u043e\u0436\u0438\u0434\u0430\u043d\u0438\u0435: {exp} | \u043e\u043f\u0438\u0441\u0430\u043d\u0438\u0435: {desc}")
    return "## \u0422\u0440\u0443\u0434\u043d\u044b\u0435 \u043c\u0435\u0441\u0442\u0430\n\n" + "\n".join(lines) + "\n"


def convert_notes_text(text: str, en_text: str, ru_text: str,
                       domain: str, pair: str) -> str:
    """Заменяет секции «Что должен сохранить перевод» и «Трудные места» на
    строгие. Прочее (Заголовок, Происхождение, Совпадение пар, Термины) сохраняется.
    """
    save_sec = _section(text, r"(?:\u0427\u0442\u043e \u0434\u043e\u043b\u0436\u0435\u043d \u0441\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c \u043f\u0435\u0440\u0435\u0432\u043e\u0434|What the translation must keep)")
    diff_sec = _section(text, r"(?:\u0422\u0440\u0443\u0434\u043d\u044b\u0435 \u043c\u0435\u0441\u0442\u0430|Difficulties)")

    invariants = _candidate_literals(en_text, ru_text, save_sec or "")
    items = _extract_difficulty_items(diff_sec or "")

    new_save = _render_save_section(invariants)
    new_diff = _render_difficulties_section(items, domain, pair)

    def replace_section(body: str, title_re: str, replacement: str) -> str:
        m = re.search(r"^##\s+" + title_re + r"\s*$", body, re.MULTILINE)
        if not m:
            return body + "\n\n" + replacement
        start = m.start()
        nxt = re.search(r"^##", body[m.end():], re.MULTILINE)
        end = m.end() + (nxt.start() if nxt else len(body[m.end():]))
        return body[:start] + replacement + "\n" + body[end:]

    out = replace_section(text,
        r"(?:\u0427\u0442\u043e \u0434\u043e\u043b\u0436\u0435\u043d \u0441\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c \u043f\u0435\u0440\u0435\u0432\u043e\u0434|What the translation must keep)",
        new_save)
    out = replace_section(out,
        r"(?:\u0422\u0440\u0443\u0434\u043d\u044b\u0435 \u043c\u0435\u0441\u0442\u0430|Difficulties)",
        new_diff)
    # схлопнуть 3+ пустых строки
    out = re.sub(r"\n{3,}", "\n\n", out).rstrip() + "\n"
    return out


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _pair_files(root: Path, domain: str, pair: str) -> tuple[Path, Path, Path]:
    base = root / "testbed" / "domains" / domain / "docs" / pair
    return base / "en.md", base / "ru.md", base / "NOTES.md"


def all_pairs(root: Path) -> list[tuple[str, str]]:
    out = []
    for notes in sorted((root / "testbed" / "domains").rglob("NOTES.md")):
        rel = notes.relative_to(root / "testbed" / "domains")
        parts = rel.parts  # domain/docs/pair/NOTES.md
        if len(parts) == 4:
            out.append((parts[0], parts[2]))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Конвертация NOTES в строгий формат (Прил. B)")
    ap.add_argument("--repo-root", default=str(_project_root))
    ap.add_argument("--pair", action="append", default=None,
                    help="domain/pair (можно несколько); по умолчанию все)")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args(argv)

    root = Path(args.repo_root)
    if args.pair:
        pairs = []
        for spec in args.pair:
            d, _, p = spec.partition("/")
            pairs.append((d, p))
    else:
        pairs = all_pairs(root)

    changed = 0
    for domain, pair in pairs:
        en_f, ru_f, notes_f = _pair_files(root, domain, pair)
        if not notes_f.is_file():
            print(f"SKIP {domain}/{pair}: нет NOTES.md")
            continue
        text = notes_f.read_text(encoding="utf-8")
        en_text = en_f.read_text(encoding="utf-8") if en_f.is_file() else ""
        ru_text = ru_f.read_text(encoding="utf-8") if ru_f.is_file() else ""

        new = convert_notes_text(text, en_text, ru_text, domain, pair)
        if new != text:
            changed += 1
            print(f"{'APPLY' if args.apply else 'DRY '} {domain}/{pair}")
            if args.apply:
                notes_f.write_text(new, encoding="utf-8")
        elif args.verbose:
            print(f"OK   {domain}/{pair} (без изменений)")

    print(f"\nЗатронуто пар: {changed} из {len(pairs)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
