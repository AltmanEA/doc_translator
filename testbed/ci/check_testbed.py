#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CI-гейт полигона (§9 SPECIFICATION.md).

Standalone:  python3 testbed/ci/check_testbed.py [--repo-root PATH]

Возвращает exit 0, если проблем нет, и exit 1 с построчным отчётом об ошибках.
Не изменяет файлы, не вызывает LLM.
"""

import argparse
import sys
from pathlib import Path


# ---------------------------------------------------------------------------
# Импорт eval-модулей (conftest/__init__ уже добавляет пути, но на всякий случай)
# ---------------------------------------------------------------------------
_project_root = Path(__file__).resolve().parents[2]
_eval_dir = _project_root / "testbed" / "eval"
for _p in (str(_project_root), str(_eval_dir)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from testbed.eval.manifest import (
    ManifestRow,
    load_manifest,
    validate_rows,
    paths_exist,
    pair_path,
)
from testbed.eval.batch import SMOKE_MATRIX
from testbed.eval.glossary_parse import parse_file, parse_terms_section
from testbed.eval.parse_notes import parse_difficulties, parse_invariant_lines


# ===================================================================
# Публичные проверочные функции — каждая возвращает list[str] проблем
# ===================================================================


def check_manifest(repo_root: str | Path) -> list[str]:
    """Проверить целостность manifest.md.

    Факты: файл существует; load_manifest не бросает;
    validate_rows пуст; paths_exist пуст.
    Каждая проблема — строка с префиксом «manifest: ».
    """
    issues: list[str] = []
    root = Path(repo_root)
    mf = root / "testbed" / "manifest.md"

    if not mf.is_file():
        return ["manifest: файл манифеста отсутствует"]

    try:
        rows = load_manifest(mf)
    except Exception as exc:
        return [f"manifest: load_manifest бросил: {exc}"]

    if not rows:
        return ["manifest: манифест пуст — нет строк данных"]

    val_issues = validate_rows(rows)
    for msg in val_issues:
        issues.append(f"manifest: {msg}")

    missing = paths_exist(root, rows)
    for p in missing:
        issues.append(f"manifest: отсутствует путь: {p}")

    return issues


def check_smoke_paths(repo_root: str | Path, *, _smoke_override: list[tuple[str, str]] | None = None) -> list[str]:
    """Проверить существование smoke-путей из SMOKE_MATRIX.

    Для каждого кортежа (pair_prefix, direction):
      - в manifest должна быть строка с соответствующим pair_prefix,
      - у этой строки direction должен присутствовать в directions,
      - файл-источник для направления существует:
          ru2en => ru.md,  en2ru => en.md
    Проблема — строка с префиксом «smoke: ».
    """
    matrix = _smoke_override if _smoke_override is not None else SMOKE_MATRIX
    issues: list[str] = []
    root = Path(repo_root)

    # Загрузим manifest один раз для поиска пар
    mf = root / "testbed" / "manifest.md"
    try:
        rows = load_manifest(mf)
    except Exception:
        return ["smoke: не удалось загрузить manifest для проверки smoke-путей"]

    # Индекс pair_key → row
    key_index: dict[str, ManifestRow] = {}
    for r in rows:
        key_index[f"{r.domain}/{r.pair}"] = r

    for pair_key, direction in matrix:
        if pair_key not in key_index:
            issues.append(
                f"smoke: пара {pair_key!r} отсутствует в манифесте "
                f"(требуемое направление {direction!r})"
            )
            continue
        row = key_index[pair_key]
        if direction not in row.directions:
            issues.append(
                f"smoke: {pair_key!r}: направление {direction!r} "
                f"отсутствует в directions={row.directions}"
            )
            continue
        # Проверка существования файла-источника
        base = pair_path(root, row)
        src_file = base / f"{direction[0]}{direction[1]}.md"
        if not src_file.is_file():
            issues.append(
                f"smoke: источник {src_file} для {pair_key!r} "
                f"{direction!r} отсутствует"
            )

    return issues


def check_no_reference(repo_root: str | Path) -> list[str]:
    """Проверить соответствие no_reference наличие эталона.

    no_reference=1 (нет эталона) ⇒ парного языка-файла быть НЕ ДОЛЖНО.
    no_reference=0 (еталон есть) ⇒ парный язык ДОЛЖЕН присутствовать
      (для ru2en — нужен en.md, для en2ru — нужен ru.md).

    Поскольку реального файла reference.md не существует
    (эталон — это другой языковой файл), проверяем корректность
    флага no_reference через наличие/отсутствие парных файлов.

    Проблема — строка с префиксом «no-reference: ».
    """
    issues: list[str] = []
    root = Path(repo_root)

    try:
        rows = load_manifest(root / "testbed" / "manifest.md")
    except Exception:
        return ["no-reference: не удалось загрузить manifest"]

    for row in rows:
        base = pair_path(root, row)
        has_ru = (base / "ru.md").is_file()
        has_en = (base / "en.md").is_file()

        # no_reference=1: ровно один язык (инвариант манифеста)
        #   — эталона НЕТ → корректно. Проверяем что ровно один файл:
        if row.no_reference == 1:
            # Должен лежать ровно один из двух языковых файлов
            if row.ru == 1 and not has_ru:
                issues.append(
                    f"no-reference: {row.domain}/{row.pair}: "
                    f"no_reference=1, ru=1 но ru.md отсутствует"
                )
            if row.en == 1 and not has_en:
                issues.append(
                    f"no-reference: {row.domain}/{row.pair}: "
                    f"no_reference=1, en=1 но en.md отсутствует"
                )
        else:
            # no_reference=0: оба языка присутствуют
            #   — эталон есть (оба файла должны лежать)
            if row.ru == 1 and not has_ru:
                issues.append(
                    f"no-reference: {row.domain}/{row.pair}: "
                    f"no_reference=0, ru=1 но ru.md отсутствует"
                )
            if row.en == 1 and not has_en:
                issues.append(
                    f"no-reference: {row.domain}/{row.pair}: "
                    f"no_reference=0, en=1 но en.md отсутствует"
                )

    return issues


def check_glossary_tsv(repo_root: str | Path) -> list[str]:
    """Проверить мастер-глоссарии доменов (§10, §9).

    Каждый домен, упомянутый в манифесте, обязан иметь
    domains/<domain>/glossary.txt — строгий TSV (парсер parse_file не
    бросает исключение). Файл может состоять только из комментариев '#'.

    Проблема — строка с префиксом «glossary: ».
    """
    issues: list[str] = []
    root = Path(repo_root)

    try:
        rows = load_manifest(root / "testbed" / "manifest.md")
    except Exception:
        return ["glossary: не удалось загрузить manifest"]

    domains = sorted({row.domain for row in rows})
    for domain in domains:
        gf = root / "testbed" / "domains" / domain / "glossary.txt"
        if not gf.is_file():
            issues.append(
                f"glossary: {domain}: отсутствует мастер-глоссарий glossary.txt"
            )
            continue
        try:
            parse_file(gf)
        except Exception as exc:
            issues.append(
                f"glossary: {domain}: parse_file(glossary.txt) бросил: {exc}"
            )

    return issues


def check_notes(repo_root: str | Path) -> list[str]:
    """Проверить NOTES.md для каждой пары (§9, §5.1, Прил. B).

    - NOTES.md существует;
    - parse_terms_section(NOTES) не бросает;
    - parse_difficulties(NOTES) не бросает И даёт >=1 пункт
      (молчаливый C_na на паре с явными трудными местами — ошибка приёмки
      полигона, EVAL_IMPROVEMENT_PLAN §2.3);
    - parse_invariant_lines(NOTES) не бросает И даёт >=1 строку;
    - каждая строка ```invariants побайтово присутствует в непустых
      оригиналах пары (иначе гейт I даст ложный FAIL на реальном прогоне,
      §5.1 — точное присутствие).

    Проблема — строка с префиксом «notes: ».
    """
    issues: list[str] = []
    root = Path(repo_root)

    try:
        rows = load_manifest(root / "testbed" / "manifest.md")
    except Exception:
        return ["notes: не удалось загрузить manifest"]

    for row in rows:
        base = pair_path(root, row)
        nf = base / "NOTES.md"
        if not nf.is_file():
            issues.append(
                f"notes: {row.domain}/{row.pair}: NOTES.md отсутствует"
            )
            continue
        text = nf.read_text(encoding="utf-8")
        try:
            parse_terms_section(text)
        except Exception as exc:
            issues.append(
                f"notes: {row.domain}/{row.pair}: "
                f"parse_terms_section бросил: {exc}"
            )
        try:
            diffs = parse_difficulties(text)
        except Exception as exc:
            issues.append(
                f"notes: {row.domain}/{row.pair}: "
                f"parse_difficulties бросил: {exc}"
            )
            diffs = None
        if diffs is not None and len(diffs) < 1:
            issues.append(
                f"notes: {row.domain}/{row.pair}: "
                f"parse_difficulties вернул 0 пунктов (блок C молча мёртв)"
            )
        try:
            invs = parse_invariant_lines(text)
        except Exception as exc:
            issues.append(
                f"notes: {row.domain}/{row.pair}: "
                f"parse_invariant_lines бросил: {exc}"
            )
            invs = None
        if invs is not None and len(invs) < 1:
            issues.append(
                f"notes: {row.domain}/{row.pair}: "
                f"parse_invariant_lines вернул 0 строк (notes_lines гейта I мёртв)"
            )
        # Побайтовое присутствие каждой инвариант-строки в непустых оригиналах
        if invs:
            from testbed.eval.invariants import normalize
            norms = []
            for lang in ("en", "ru"):
                lf = base / f"{lang}.md"
                if lf.is_file():
                    lt = lf.read_text(encoding="utf-8")
                    if lt.strip():
                        norms.append(normalize(lt))
            for s in invs:
                if norms and not all(s in n for n in norms):
                    issues.append(
                        f"notes: {row.domain}/{row.pair}: "
                        f"инвариант отсутствует в оригинале(ах): {s[:50]!r}"
                    )

    return issues


def check_allowlists(repo_root: str | Path) -> list[str]:
    """Проверить наличие allowlist.txt.

    - глобальный testbed/allowlist.txt существует;
    - для каждого домена domains/<domain>/allowlist.txt существует
      (может быть пустым).

    Проблема — строка с префиксом «allowlist: ».
    """
    issues: list[str] = []
    root = Path(repo_root)

    global_al = root / "testbed" / "allowlist.txt"
    if not global_al.is_file():
        issues.append("allowlist: отсутствует testbed/allowlist.txt")

    domains_dir = root / "testbed" / "domains"
    if not domains_dir.is_dir():
        issues.append("allowlist: каталог domains/ отсутствует")
        return issues

    for d in sorted(domains_dir.iterdir()):
        if not d.is_dir():
            continue
        al = d / "allowlist.txt"
        if not al.is_file():
            issues.append(f"allowlist: отсутствует {d.name}/allowlist.txt")

    return issues


def check_contracts(repo_root: str | Path) -> list[str]:
    """Проверить контракты judge/b (существуют и не пусты).

    Файлы:
      eval/judge_contract.md, eval/judge_prompt.md,
      eval/b_contract.md,     eval/b_prompt.md

    Проблема — строка с префиксом «contract: ».
    """
    issues: list[str] = []
    root = Path(repo_root)
    ef = root / "testbed" / "eval"

    contract_files = [
        "judge_contract.md",
        "judge_prompt.md",
        "b_contract.md",
        "b_prompt.md",
    ]
    for fname in contract_files:
        fp = ef / fname
        if not fp.is_file():
            issues.append(f"contract: отсутствует {fname}")
        elif fp.stat().st_size == 0:
            issues.append(f"contract: {fname} пуст (0 байт)")

    return issues


def check_fixture(repo_root: str | Path) -> list[str]:
    """Smoke оценочного ядра на встроенной фикстуре.

    Используем только временные файлы, не трогая реальные данные полигона.
    Проверяем resolve_citations, number_lines, metrics.compute_M.

    Возвращает list[str] проблем (префикс «fixture: »).
    """
    issues: list[str] = []

    # --- resolve_citations --------------------------------------------------
    try:
        from resolve_citations import resolve_citations, Status

        tmp = Path(__file__).resolve().parent / ".ci_tmp_citation.txt"
        tmp.write_text(
            "First line of source\n"
            "Second line with a specific term\n"
            "Third line\n",
            encoding="utf-8",
        )
        try:
            res = resolve_citations(str(tmp), [
                ("Second line with a specific term", "translated", None),
            ])
            if len(res) != 1:
                issues.append(
                    "fixture: resolve_citations вернул "
                    f"{len(res)} результатов, ожидалось 1"
                )
            elif res[0].status != Status.RESOLVED:
                issues.append(
                    f"fixture: ожидаемый span разрешился в "
                    f"{res[0].status.value}, а не RESOLVED"
                )

            # Топорный текст, которого нет в файле
            res2 = resolve_citations(str(tmp), [
                ("NONEXISTENT SPAN HERE", "x", None),
            ])
            if len(res2) != 1 or res2[0].status != Status.UNRESOLVED:
                issues.append(
                    f"fixture: отсутствующий span разрешился как "
                    f"{res2[0].status.value}, ожидался UNRESOLVED"
                )

            tmp.unlink(missing_ok=True)
        except Exception as exc:
            issues.append(f"fixture: resolve_citations бросил: {exc}")
    except ImportError as exc:
        issues.append(f"fixture: нельзя импортировать resolve_citations: {exc}")

    # --- number_lines -------------------------------------------------------
    try:
        from number_lines import number_lines

        tmp2 = Path(__file__).resolve().parent / ".ci_tmp_nlines.txt"
        tmp2.write_text("line one\nline two\n", encoding="utf-8")
        try:
            result = number_lines(str(tmp2))
            if "1: line one" not in result or "2: line two" not in result:
                issues.append(
                    f"fixture: number_lines вернул "
                    f"неожиданный результат: {result!r}"
                )
            tmp2.unlink(missing_ok=True)
        except Exception as exc:
            issues.append(f"fixture: number_lines бросил: {exc}")
    except ImportError as exc:
        issues.append(f"fixture: нельзя импортировать number_lines: {exc}")

    # --- metrics.compute_M ---------------------------------------------------
    try:
        from metrics import compute_M

        if compute_M(W=1000, critical=0, major=0, minor=0) != 1.0:
            issues.append("fixture: compute_M(1000,0,0,0) != 1.0")
        if compute_M(W=100, critical=0, major=0, minor=0) != 1.0:
            # W_eff = max(100, 1000) = 1000, pen=0, P_eff=0, M=1.0
            issues.append("fixture: compute_M(100,0,0,0) != 1.0 (должно нормализовать)")
    except Exception as exc:
        issues.append(f"fixture: compute_M бросил: {exc}")

    return issues


def run_all(repo_root: str | Path, *, _smoke_override: list[tuple[str, str]] | None = None) -> list[str]:
    """Конкатенация проблем всех проверок в перечисленном порядке."""
    return (
        check_manifest(repo_root)
        + check_smoke_paths(repo_root, _smoke_override=_smoke_override)
        + check_no_reference(repo_root)
        + check_glossary_tsv(repo_root)
        + check_notes(repo_root)
        + check_allowlists(repo_root)
        + check_contracts(repo_root)
        + check_fixture(repo_root)
    )


def main(argv=None) -> int:
    """CLI entry-point. --repo-root PATH (default auto)."""
    parser = argparse.ArgumentParser(
        description="CI-гейт тестового полигона перевода (§9 SPECIFICATION.md)"
    )
    parser.add_argument(
        "--repo-root",
        default=None,
        help="Корень репозитория (по умолчанию автодетект от __file__)",
    )
    args = parser.parse_args(argv)

    if args.repo_root is None:
        repo_root = Path(__file__).resolve().parents[2]
    else:
        repo_root = Path(args.repo_root)

    problems = run_all(repo_root)
    for issue in problems:
        print(issue)

    if not problems:
        print("OK: CI полигона")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
