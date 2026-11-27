# -*- coding: utf-8 -*-
"""Контроль целостности ЗАКРЫТЫХ batch по хешам (§6, §9 SPECIFICATION.md).

Скрипт не вызывает LLM, ничего не чинит — только вычисляет хеши, читает/записывает
hashes.json и сверяет их с текущим состоянием диска.

Функции публичного API (импортируемые):
    compute_hashes   – SHA-256 для всех файлов батча (кроме hashes.json и addendum_*.md).
    write_hashes     – compute + запись hashes.json.
    read_hashes      – чтение hashes.json -> dict файлов.
    verify_batch     – сравнение текущего состояния с сохранёнными хешами.
    find_closed_batches – парсинг INDEX.md для статусов closed/invalid/revoked.
    render_index_row – формирование строки таблицы INDEX.
    append_index     – дописывание строки в INDEX.md.
    batch_dir_name_from_row – извлечение имени каталога из строки ROW.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Optional


# ──────────────────── утилиты хеширования ────────────────────


def _sha256_file(path: Path | str) -> str:
    """SHA-256 файла, прочитанного как двоичные данные."""
    p = Path(path) if isinstance(path, str) else path
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


_ADDENDUM_RE = re.compile(r"^addendum_.*\.md$")


def _is_excluded(rel_path: str, base: Path) -> bool:
    """Возвращает True, если файл следует пропустить из хеширования."""
    # hashes.json в корне батча
    if rel_path == "hashes.json":
        return True
    # addendum_*.md ТОЛЬКО в корневом каталоге batch_dir
    if _ADDENDUM_RE.match(os.path.basename(rel_path)) and (
        "/" not in rel_path and "\\" not in rel_path
    ):
        return True
    return False


def compute_hashes(batch_dir: Path | str) -> dict[str, str]:
    """Вычислить SHA-256 всех файлов в batch_dir рекурсивно.

    Исключены:
        - 'hashes.json' (сам файл хешей);
        - 'addendum_*.md' в корне batch_dir (не в подкаталогах).

    Возвращает словарь {относительный_путь: sha256}, где пути — прямые слэши,
    отсортированный лексикографически по ключам.
    """
    bd = Path(batch_dir) if isinstance(batch_dir, str) else batch_dir
    result: dict[str, str] = {}

    for entry in sorted(bd.rglob("*")):
        if entry.is_file():
            try:
                rel = str(entry.relative_to(bd)).replace(os.sep, "/")
            except ValueError:
                continue
            if _is_excluded(rel, bd):
                continue
            result[rel] = _sha256_file(entry)

    # Сортировка ключей для детерминизма.
    return dict(sorted(result.items()))


def write_hashes(batch_dir: Path | str) -> dict[str, str]:
    """Вычислить хеши и записать hashes.json.

    Формат JSON: {"files": {path: sha}, ...}, ensure_ascii=False, sort_keys=True, indent=2,
    с завершающим переводом строки.

    Возвращает тот же словарь, что compute_hashes.
    """
    hashes = compute_hashes(batch_dir)
    bd = Path(batch_dir) if isinstance(batch_dir, str) else batch_dir
    out_path = bd / "hashes.json"

    data = {"files": hashes}
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, sort_keys=True, indent=2)
        f.write("\n")

    return hashes


def read_hashes(batch_dir: Path | str) -> dict[str, str]:
    """Прочитать hashes.json -> dict файлов.

    Бросает FileNotFoundError, если файла нет.
    """
    bd = Path(batch_dir) if isinstance(batch_dir, str) else batch_dir
    out_path = bd / "hashes.json"

    if not out_path.is_file():
        raise FileNotFoundError(f"{out_path}: no hashes.json")

    with open(out_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    return data.get("files", {})


# ──────────────────── верификация ────────────────────


def verify_batch(batch_dir: Path | str) -> dict:
    """Проверить целостность закрытого batch по hashes.json.

    Возвращает:
        {'ok': bool,
         'missing': [path...],    # в hashes.json есть, на диске нет
         'extra': [path...],      # на диске есть (кроме hashes.json/addendum_*.md), в hashes.json нет
         'changed': [path...],    # есть там и там, хеш разный
         'error': str | None}    # например 'no hashes.json'

    addendum_*.md в корне НЕ считаются extra.
    missing/extra/changed отсортированы.
    ok = нет missing/extra/changed и нет error.
    """
    bd = Path(batch_dir) if isinstance(batch_dir, str) else batch_dir

    # 1. Попытка чтения
    try:
        saved_hashes = read_hashes(batch_dir)
    except FileNotFoundError:
        return {"ok": False, "missing": [], "extra": [], "changed": [],
                "error": "no hashes.json"}

    # 2. Текущие хеши
    current_hashes = compute_hashes(batch_dir)

    saved_set = set(saved_hashes.keys())
    current_set = set(current_hashes.keys())

    # 3. Сравнение множеств
    missing_paths = sorted(saved_set - current_set)       # в индексе, но нет на диске
    raw_extra = current_set - saved_set                    # на диске, нет в индексе

    # 4. filter extra: пропускаем hashes.json и addendum_*.md в корне
    extra_paths = sorted(
        p for p in raw_extra
        if not _is_excluded(p, bd)
    )

    # 5. Изменённые файлы
    common = saved_set & current_set
    changed_paths = sorted(
        p for p in common if saved_hashes[p] != current_hashes[p]
    )

    ok = len(missing_paths) == 0 and len(extra_paths) == 0 and len(changed_paths) == 0

    return {
        "ok": ok,
        "missing": missing_paths,
        "extra": extra_paths,
        "changed": changed_paths,
        "error": None,
    }


# ──────────────────── INDEX ────────────────────

_INDEX_HEADER = (
    "| version | rev | type | date | status | qi_agg | pass_share | dir |\n"
    "|---|---|---|---|---|---|---|---|"
)


def _index_header_lines() -> list[str]:
    """Заголовок INDEX: '# INDEX' + шапка + разделитель."""
    return ["# INDEX", "", _INDEX_HEADER]


def render_index_row(*, version, rev, batch_type, date_utc, status,
                     qi_agg, pass_share, dir_name) -> str:
    """Сформировать одну строку таблицы INDEX (8 колонок).

    qi_agg — 3 знака после запятой или '-' при None;
    pass_share — проценты вида '62.5 %' (float 0..1) или '-'.
    """
    if qi_agg is not None:
        qi_str = f"{qi_agg:.3f}"
    else:
        qi_str = "-"

    if pass_share is not None:
        ps_str = f"{pass_share * 100:.1f} %"
    else:
        ps_str = "-"

    return (
        f"| {version} | {rev} | {batch_type} | {date_utc} | "
        f"{status} | {qi_str} | {ps_str} | {dir_name} |"
    )


def append_index(runs_root: Path | str, row: str) -> None:
    """Дописать строку row в runs_root/'INDEX.md'.

    Если файла нет — создать с заголовком '# INDEX', шапкой и разделителем.
    При наличии файла — дописать строку без повторной записи шапки.
    """
    r = Path(runs_root) if isinstance(runs_root, str) else runs_root
    idx_path = r / "INDEX.md"
    idx_path.parent.mkdir(parents=True, exist_ok=True)

    lines = []

    if not idx_path.is_file():
        lines.extend(_index_header_lines())
        lines.append("")

    lines.append(row)
    lines.append("")

    with open(idx_path, "a", encoding="utf-8") as f:
        f.write("\n".join(lines))


_INDEX_RE = re.compile(
    r"^\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*"
    r"(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|$"
)


def find_closed_batches(runs_root: Path | str) -> list[dict]:
    """Парсит runs_root/'INDEX.md' и возвращает dict'и строк со статусом
    closed, invalid или revoked.

    Формат строки INDEX (8 колонок):
        | version | rev | type | date | status | qi_agg | pass_share | dir |

    Колонки в результате: version, rev, type, date, status, qi_agg, pass_share, dir.
    Все значения — строки, пробелы срезаны.

    Нет INDEX.md → [].
    """
    r = Path(runs_root) if isinstance(runs_root, str) else runs_root
    idx_path = r / "INDEX.md"

    if not idx_path.is_file():
        return []

    closed_statuses = {"closed", "invalid", "revoked"}
    results: list[dict] = []
    headers = ["version", "rev", "type", "date", "status", "qi_agg", "pass_share", "dir"]

    text = idx_path.read_text(encoding="utf-8")
    for line in text.splitlines():
        stripped = line.strip()
        m = _INDEX_RE.match(stripped)
        if not m:
            continue
        values = [v.strip() for v in m.groups()]
        if len(values) != 8:
            continue
        row = dict(zip(headers, values))
        if row["status"] in closed_statuses:
            results.append(row)

    return results


def batch_dir_name_from_row(row: dict) -> str:
    """Извлечь имя каталога batch из поля 'dir' строки index.

    Бросает ValueError, если поле пусто.
    """
    val = row.get("dir", "")
    if not val:
        raise ValueError("поле 'dir' пусто или отсутствует")
    return val


# ──────────────────── CLI ────────────────────


def main(argv: list[str] | None = None) -> int:
    """Точка входа CLI через argparse."""
    parser = argparse.ArgumentParser(
        description="Контроль целостности закрытых batch по хешам."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("batch_dir", nargs="?", help="Каталог batch для verify.")
    group.add_argument(
        "--index", dest="runs_root", metavar="RUNS_ROOT",
        help="Путь к runs/ — вывести закрытые строки INDEX.",
    )

    args = parser.parse_args(argv)

    if args.runs_root is not None:
        # --index режим: выводим строки INDEX для smoke-смоков CI
        rows = find_closed_batches(args.runs_root)
        for row in rows:
            print(row["version"], row["rev"], row["type"], row["date"],
                  row["status"], row["qi_agg"], row["pass_share"], row["dir"])
        return 0

    # Обычный режим: verify single batch
    if args.batch_dir is None:
        parser.print_help()
        return 1

    result = verify_batch(args.batch_dir)

    if result["ok"]:
        print("OK: batch целен")
        return 0

    if result["error"]:
        print(f"ERROR: {result['error']}")

    for p in result["missing"]:
        print(f"MISSING: {p}")
    for p in result["extra"]:
        print(f"EXTRA: {p}")
    for p in result["changed"]:
        print(f"CHANGED: {p}")

    return 1


if __name__ == "__main__":
    sys.exit(main())
