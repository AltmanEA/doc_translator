#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Детерминированный помощник шага «Проверка».

Шаг «Проверка» не должен искать глазами то, что считается скриптом
(AGENTS.md §2.2). Этот помощник извлекает из оригинала все механически
опознаваемые позиции (фенс-листинги, инлайн-код, макросы, URL) и
докладывает фактическое состояние каждой в переводе, а также алфавитную
чистоту перевода и сверку заявлений из резюме перевода.

Помощник НЕ выносит вердиктов «ошибка/предупреждение» — он даёт факты
с привязкой к строкам; классификацию и трактовку делает агент.

Запуск:

    python3 check_helper.py <каталог-запуска> [--direction ru2en|en2ru]
                            [--resume <файл резюме перевода>]

Читает:  source (или source.md), translated.md, resume/translate.md (опц.).
Пишет:  отчёт в stdout.

Внешние зависимости — только стандартная библиотека.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Извлечение позиций из текста
# ---------------------------------------------------------------------------

FENCE_RE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
MACRO_RE = re.compile(r"\{\{[^{}\n]*\}\}")
URL_RE = re.compile(r"https?://[^\s)>\]]+")
REL_LINK_RE = re.compile(r"\]\((/[^)\s]+)\)")   # относительные ссылки MDN
TAG_RE = re.compile(r"<[^<>\n]+>")
CYRILLIC_RE = re.compile(r"[\u0400-\u04ff]")
LATIN_RE = re.compile(r"[A-Za-z]{2,}")
RESUME_VARIANT_RE = re.compile(
    r"^\s*[-*]\s*вариант:\s*(.+?)\s*(?:→|->|=>)\s*(.+?)\s*$", re.MULTILINE
)
RESUME_DEVIATION_RE = re.compile(
    r"^\s*[-*]\s*отступление:\s*(.+?)\s*$", re.MULTILINE
)


def split_fences(lines: list[str]) -> tuple[list[str], list[dict]]:
    """Разделить строки на «вне фенсов» и список фенс-блоков.

    Возвращает (mask, fences): mask[i] — '' если строка внутри фенса
    (или сама граница), иначе исходная строка; fences — список
    {start, end, directive, content} (номера строк 1-based, inclusive).
    """
    mask = list(lines)
    fences: list[dict] = []
    i = 0
    n = len(lines)
    while i < n:
        m = FENCE_RE.match(lines[i])
        if not m:
            i += 1
            continue
        marker = m.group(1)
        directive = lines[i].strip()[len(marker):].strip()
        start = i
        j = i + 1
        content: list[str] = []
        closed = False
        while j < n:
            if lines[j].strip().startswith(marker):
                closed = True
                break
            content.append(lines[j])
            j += 1
        end = j if closed else n - 1
        fences.append({
            "start": start + 1,
            "end": end + 1,
            "directive": directive,
            "content": "\n".join(content),
        })
        for k in range(start, end + 1):
            mask[k] = ""
        i = end + 1
    return mask, fences


def residue(line: str) -> str:
    """«Голая проза» строки: без инлайн-кода, макросов, URL, ссылок, тегов."""
    s = INLINE_CODE_RE.sub(" ", line)
    s = MACRO_RE.sub(" ", s)
    s = URL_RE.sub(" ", s)
    s = REL_LINK_RE.sub("](", s)
    s = TAG_RE.sub(" ", s)
    return s


def occurrences(lines: list[str]) -> dict[str, list[int]]:
    """Каждая позиция (инлайн-код/макрос/URL/относит. ссылка) → строки."""
    found: dict[str, list[int]] = {}
    mask, _ = split_fences(lines)
    for idx, line in enumerate(mask, start=1):
        if not line:
            continue
        items = (
            [m.group(0) for m in INLINE_CODE_RE.finditer(line)]
            + [m.group(0) for m in MACRO_RE.finditer(line)]
            + [m.group(0) for m in URL_RE.finditer(line)]
            + [m.group(1) for m in REL_LINK_RE.finditer(line)]
        )
        for it in items:
            it = it.strip()
            if it:
                found.setdefault(it, []).append(idx)
    return found


# ---------------------------------------------------------------------------
# Секции отчёта
# ---------------------------------------------------------------------------

def section_structure(src: list[str], tr: list[str]) -> list[str]:
    out: list[str] = []
    s_mask, s_fences = split_fences(src)
    t_mask, t_fences = split_fences(tr)
    out.append(f"фенс-блоков: оригинал {len(s_fences)}, перевод {len(t_fences)}")
    if len(s_fences) != len(t_fences):
        out.append("- НАРУШЕНИЕ: число фенс-блоков различается")
    else:
        for a, b in zip(s_fences, t_fences):
            if a["directive"] != b["directive"]:
                out.append(
                    f"- НАРУШЕНИЕ: директива блока L{a['start']} "
                    f"{a['directive']!r} → {b['directive']!r}"
                )
            if a["content"] != b["content"]:
                out.append(
                    f"- НАРУШЕНИЕ: листинг L{a['start']}-L{a['end']} "
                    f"изменён побайтово (перевод L{b['start']}-L{b['end']})"
                )
    s_head = [(i, l) for i, l in enumerate(s_mask, 1) if l.lstrip().startswith("#")]
    t_head = [(i, l) for i, l in enumerate(t_mask, 1) if l.lstrip().startswith("#")]
    out.append(f"заголовков: оригинал {len(s_head)}, перевод {len(t_head)}")
    if len(s_head) != len(t_head):
        out.append("- НАРУШЕНИЕ: число заголовков различается")
    else:
        for (i, a), (j, b) in zip(s_head, t_head):
            la = len(a) - len(a.lstrip("#"))
            lb = len(b) - len(b.lstrip("#"))
            if la != lb:
                out.append(
                    f"- НАРУШЕНИЕ: уровень заголовка L{i} ({la}) → "
                    f"L{j} ({lb})"
                )
    out.append(f"строк: оригинал {len(src)}, перевод {len(tr)}")
    return out


def cut_frontmatter(lines: list[str]) -> list[str]:
    """Обнулить YAML-frontmatter (первый блок `---` … `---` в начале файла).

    Консервативно, как prose_words._cut_nonprose: срезается только если файл
    НАЧИНАЕТСЯ со строки `---` и закрывающий `---`/`...` найден; иначе это
    горизонтальная черта, не frontmatter.
    """
    out = list(lines)
    if out and out[0].strip() == "---":
        for k in range(1, len(out)):
            if out[k].strip() in ("---", "..."):
                for j in range(0, k + 1):
                    out[j] = ""
                break
    return out


def section_alphabet(tr: list[str], direction: str | None) -> list[str]:
    out: list[str] = []
    t_mask, _ = split_fences(cut_frontmatter(tr))
    targets: list[tuple[str, str, re.Pattern[str]]] = []
    if direction in (None, "ru2en"):
        targets.append(("ru2en", "кириллица вне разрешённых мест", CYRILLIC_RE))
    if direction in (None, "en2ru"):
        targets.append(("en2ru", "латиница вне разрешённых мест", LATIN_RE))
    for name, label, rx in targets:
        n = 0
        for idx, line in enumerate(t_mask, start=1):
            if not line:
                continue
            hits = rx.findall(residue(line))
            if hits:
                uniq = sorted(set(h.strip() for h in hits if h.strip()))
                out.append(
                    f"- [{name}] L{idx} {label}: "
                    + ", ".join(repr(h) for h in uniq[:10])
                    + (" …" if len(uniq) > 10 else "")
                )
                n += 1
        if n == 0:
            out.append(f"- [{name}] нарушений не обнаружено")
    return out


def section_invariants(src: list[str], tr: list[str]) -> list[str]:
    out: list[str] = []
    src_occ = occurrences(src)
    tr_text = "\n".join(tr)
    tr_occ = occurrences(tr)
    total = len(src_occ)
    missing = []
    for pos, lines_src in sorted(src_occ.items()):
        in_tr_text = pos in tr_text
        in_tr_inv = pos in tr_occ
        if not in_tr_text:
            missing.append((pos, lines_src[0]))
        elif not in_tr_inv:
            # встречается как подстрока, но не как позиция (искажение?)
            missing.append((pos + "  (только как подстрока)", lines_src[0]))
    out.append(f"позиций непереводимого в оригинале: {total}")
    for pos, ln in missing:
        out.append(f"- НАРУШЕНИЕ: отсутствует в переводе: {pos!r} "
                   f"(оригинал L{ln})")
    if not missing:
        out.append("- все позиции присутствуют побайтово")
    return out


def section_resume(tr_text: str, resume_text: str | None) -> list[str]:
    out: list[str] = []
    if resume_text is None:
        out.append("- резюме перевода не сохранено (resume/translate.md нет) — "
                   "сверка заявлений невозможна")
        return out
    variants = []
    for m in RESUME_VARIANT_RE.finditer(resume_text):
        variants.append((m.group(1).strip().strip("`"),
                         m.group(2).strip().strip("`")))
    deviations = [m.group(1) for m in RESUME_DEVIATION_RE.finditer(resume_text)]
    out.append(f"заявлено вариантов вне глоссария: {len(variants)}, "
               f"отступлений: {len(deviations)}")
    liars = 0
    for term, variant in variants:
        if not variant:
            continue
        if variant not in tr_text:
            out.append(
                f"- НАРУШЕНИЕ (ложное заявление): вариант {variant!r} "
                f"для {term!r} заявлен, но в translated.md отсутствует"
            )
            liars += 1
    if variants and liars == 0:
        out.append("- все заявленные варианты найдены в переводе")
    for d in deviations:
        out.append(f"- отступление (заявлено переводчиком): {d}")
    return out


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_report(run_dir: Path,
                 direction: str | None,
                 resume_path: Path | None) -> str:
    src_file = run_dir / "source"
    if not src_file.is_file():
        src_file = run_dir / "source.md"
    tr_file = run_dir / "translated.md"
    if not src_file.is_file():
        raise SystemExit(f"source не найден в {run_dir}")
    if not tr_file.is_file():
        raise SystemExit(f"translated.md не найден в {run_dir}")

    src = src_file.read_text(encoding="utf-8").splitlines()
    tr = tr_file.read_text(encoding="utf-8").splitlines()

    if resume_path is None:
        cand = run_dir / "resume" / "translate.md"
        resume_path = cand if cand.is_file() else None
    resume_text = resume_path.read_text(encoding="utf-8") if resume_path else None

    sections = [
        ("1. Структура (фенсы, заголовки)", section_structure(src, tr)),
        ("2. Алфавит", section_alphabet(tr, direction)),
        ("3. Непереводимое (инлайн-код, макросы, URL)",
         section_invariants(src, tr)),
        ("4. Резюме перевода (сверка заявлений)",
         section_resume("\n".join(tr), resume_text)),
    ]
    lines = ["# Отчёт детерминированного помощника проверки", ""]
    total = 0
    for title, body in sections:
        lines.append(f"## {title}")
        lines.extend(body)
        total += sum(1 for l in body if "НАРУШЕНИЕ" in l)
        lines.append("")
    lines.append(f"## Сводка")
    lines.append(f"фактов с пометкой НАРУШЕНИЕ: {total}")
    lines.append("Классификация (ошибка/предупреждение) и трактовка — за агентом.")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("run_dir", help="каталог запуска конвейера")
    ap.add_argument("--direction", choices=["ru2en", "en2ru"], default=None,
                    help="без флага проверяются обе алфавитные стороны")
    ap.add_argument("--resume", default=None,
                    help="файл резюме перевода (по умолчанию resume/translate.md)")
    args = ap.parse_args(argv)
    print(build_report(Path(args.run_dir), args.direction,
                       Path(args.resume) if args.resume else None))
    return 0


if __name__ == "__main__":
    sys.exit(main())
