# -*- coding: utf-8 -*-
"""CI-гейт целостности runs/ — проверка INDEX, хешей, meta.json, грязных батчей.

Статусы exit:
    0 — проблем не найдено (или runs/ отсутствует),
    1 — обнаружены нарушения целостности.

Публичный API (list[str] проблем; пустой список = всё ок):
    check_index_hashes(runs_root)       # верификация хешей закрытых batch
    check_index_runs_present(runs_root) # наличие успешных прогонов в meta.json['runs']
    check_dirty_rules(runs_root)        # запрет full-batch на -dirty (§8.9)
    check_meta_required(runs_root)      # обязательные поля meta.json (§2)
    check_orphans(runs_root)            # каталоги без записей в INDEX
    run_all(runs_root)                  # конкатенация всех проверок
    main(argv=None)                     # CLI-точка входа через argparse
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Optional

# Бутстрап путей при standalone-запуске (пакетный __init__ при этом не импортируется).
_project_root = Path(__file__).resolve().parents[2]
_eval_dir = _project_root / "testbed" / "eval"
for _p in (str(_project_root), str(_eval_dir)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from verify_batch import (
    append_index,
    find_closed_batches,
    read_hashes,
    render_index_row,
    verify_batch,
)


def _repo_root(file_path: Path) -> Path:
    """Корень репозитория: parents[2] от testbed/ci/check_integrity.py."""
    return file_path.resolve().parents[2]


# ──────────────────── проверки ────────────────────


def check_index_hashes(runs_root: Path | str) -> list[str]:
    """Проверить хеши всех строк INDEX со статусом closed/invalid/revoked.

    Для каждой строки:
    - если каталог отсутствует → 'index: <dir>'
    - status == 'revoked' → хеши могут расходиться; требуем addendum_*.md
    - status != 'revoked' и verify_batch не ok → 'integrity: <dir>: missing=.. extra=.. changed=..'
    """
    problems: list[str] = []
    r = Path(runs_root) if isinstance(runs_root, str) else runs_root

    rows = find_closed_batches(r)

    for row in rows:
        dir_name = row.get("dir", "")
        status = row.get("status", "")
        batch_dir = r / dir_name

        # Каталог существует?
        if not batch_dir.is_dir():
            problems.append(f"index: {dir_name}")
            continue

        # revoked — пропускаем хеши, но требуем addendum
        if status == "revoked":
            has_addendum = any(
                f.name.startswith("addendum_") and f.suffix == ".md"
                for f in batch_dir.iterdir()
                if f.is_file()
            )
            if not has_addendum:
                problems.append(
                    f"integrity: {dir_name}: revoked без addendum"
                )
            continue

        # Проверка хешей для closed / invalid
        result = verify_batch(batch_dir)
        if not result["ok"]:
            parts = []
            if result.get("missing"):
                parts.append(f"missing={len(result['missing'])}")
            if result.get("extra"):
                parts.append(f"extra={len(result['extra'])}")
            if result.get("changed"):
                parts.append(f"changed={len(result['changed'])}")
            if result.get("error"):
                parts.append(f"error={result['error']}")
            detail = "; ".join(parts) if parts else ""
            problems.append(f"integrity: {dir_name}: {detail}")

    return problems


def check_index_runs_present(runs_root: Path | str) -> list[str]:
    """Для каждого closed batch: meta.json['runs'] содержит хотя бы одну запись со status=='ok'."""
    problems: list[str] = []
    r = Path(runs_root) if isinstance(runs_root, str) else runs_root

    rows = find_closed_batches(r)

    for row in rows:
        dir_name = row.get("dir", "")
        status = row.get("status", "")
        batch_dir = r / dir_name

        if not batch_dir.is_dir():
            continue

        meta_path = batch_dir / "meta.json"
        if not meta_path.is_file():
            continue

        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
        except (json.JSONDecodeError, OSError):
            continue

        if not isinstance(meta, dict):
            continue

        runs_list = meta.get("runs")
        if not isinstance(runs_list, list):
            continue

        # Проверяем, есть ли хоть один прогон со статусом 'ok'.
        ok_found = False
        all_crashed = False
        for run in runs_list:
            if not isinstance(run, dict):
                continue
            run_status = run.get("status", "")
            if run_status == "ok":
                ok_found = True
                break
            if run_status == "crashed":
                all_crashed = True

        # Если есть записи и все crashed — проблема.
        # Также считаем проблемой случай, когда runs пуст.
        if runs_list and not ok_found:
            problems.append(f"integrity: {dir_name}: нет успешных прогонов")
        elif not runs_list:
            # Пустой runs тоже проблема (нет ни одного ok).
            problems.append(f"integrity: {dir_name}: нет успешных прогонов")

    return problems


def check_dirty_rules(runs_root: Path | str) -> list[str]:
    """§8.9: full-batch на -dirty запрещён; smoke/targeted на -dirty требуют diff.patch.

    Определяем '-dirty' подстрокой в поле version meta.json.
    """
    problems: list[str] = []
    r = Path(runs_root) if isinstance(runs_root, str) else runs_root

    rows = find_closed_batches(r)

    for row in rows:
        dir_name = row.get("dir", "")
        status = row.get("status", "")
        batch_type = row.get("type", "")
        batch_dir = r / dir_name

        if not batch_dir.is_dir():
            continue

        meta_path = batch_dir / "meta.json"
        if not meta_path.is_file():
            continue

        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
        except (json.JSONDecodeError, OSError):
            continue

        if not isinstance(meta, dict):
            continue

        # Суффикс -dirty пишется в поле "rev" (meta.py: rev = <sha> + "-dirty"),
        # а НЕ в "version" (имя версии вида v0-test). Гейт обязан смотреть rev,
        # иначе прогон на грязном дереве пройдёт без diff.patch (см. §8.2).
        rev = meta.get("rev", "")
        if "-dirty" not in str(rev):
            continue

        is_full = batch_type == "full"
        is_smoke_or_targeted = batch_type in ("smoke", "targeted")

        if is_full:
            problems.append(
                f"dirty: {dir_name}: full-batch на -dirty запрещено"
            )
        elif is_smoke_or_targeted:
            diff_patch = batch_dir / "diff.patch"
            if not diff_patch.is_file():
                problems.append(
                    f"dirty: {dir_name}: -dirty без diff.patch"
                )

    return problems


def check_meta_required(runs_root: Path | str) -> list[str]:
    """Каждая строка INDEX (все статусы): meta.json с обязательными полями."""
    problems: list[str] = []
    r = Path(runs_root) if isinstance(runs_root, str) else runs_root

    rows = find_closed_batches(r)

    required_keys = ("version", "date", "batch_type", "rev", "runs")
    valid_batch_types = {"smoke", "full", "targeted"}

    for row in rows:
        dir_name = row.get("dir", "")
        batch_dir = r / dir_name

        if not batch_dir.is_dir():
            continue

        meta_path = batch_dir / "meta.json"
        if not meta_path.is_file():
            problems.append(f"meta: {dir_name}: отсутствует meta.json")
            continue

        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
        except (json.JSONDecodeError, OSError):
            problems.append(
            f"meta: {dir_name}: невалидный JSON"
        )
            continue

        if not isinstance(meta, dict):
            problems.append(f"meta: {dir_name}: meta.json не dict")
            continue

        for key in required_keys:
            val = meta.get(key)
            if val is None or val == "":
                problems.append(
                    f"meta: {dir_name}: отсутствует ключ '{key}'"
                )
                continue
            if key == "runs" and not isinstance(val, list):
                problems.append(
                    f"meta: {dir_name}: runs — expected list, got {type(val).__name__}"
                )

        batch_type = meta.get("batch_type")
        if batch_type not in valid_batch_types:
            problems.append(
                f"meta: {dir_name}: недопустимый batch_type '{batch_type}'"
            )

    return problems


def check_orphans(runs_root: Path | str) -> list[str]:
    """Каталоги в runs_root с meta.json, не упомянутые ни в одной строке INDEX."""
    problems: list[str] = []
    r = Path(runs_root) if isinstance(runs_root, str) else runs_root

    if not r.is_dir():
        return problems

    # Собираем все dir из всех строк INDEX.
    index_dirs: set[str] = set()
    rows = find_closed_batches(r)
    for row in rows:
        d = row.get("dir", "")
        if d:
            index_dirs.add(d)

    # Ищем каталоги, содержащие meta.json.
    for entry in sorted(r.iterdir()):
        if not entry.is_dir():
            continue
        name = entry.name
        # пропускаем INDEX.md и скрытые
        if name == "INDEX.md":
            continue
        if name.startswith("."):
            continue

        meta_path = entry / "meta.json"
        if meta_path.is_file():
            # Это batch-каталог
            if name not in index_dirs:
                problems.append(
                    f"orphan: {name}: каталог без записи INDEX"
                )

    return problems


def run_all(runs_root: Path | str) -> list[str]:
    """Конкатенация всех проверок в фиксированном порядке."""
    results = []
    results.extend(check_meta_required(runs_root))
    results.extend(check_index_hashes(runs_root))
    results.extend(check_index_runs_present(runs_root))
    results.extend(check_dirty_rules(runs_root))
    results.extend(check_orphans(runs_root))
    return results


def main(argv: list[str] | None = None) -> int:
    """CLI-точка входа: --runs-root (default: runs/)."""
    parser = argparse.ArgumentParser(
        description="CI-гейт целостности runs/"
    )
    parser.add_argument(
        "--runs-root",
        default=None,
        help="Путь к runs/ (по умолчанию: <repo_root>/runs)",
    )
    args = parser.parse_args(argv)

    # Определяем runs_root.
    repo_root = _repo_root(Path(__file__))
    if args.runs_root is None:
        runs_root = repo_root / "runs"
    else:
        runs_root = Path(args.runs_root)

    # Если runs_root не существует — OK, нет закрытых батчей.
    if not runs_root.is_dir():
        print("OK: runs/ отсутствует (нет закрытых батчей)")
        return 0

    problems = run_all(runs_root)

    if problems:
        for p in problems:
            print(p)
        print(f"\nНайдено нарушений: {len(problems)}")
        return 1

    print("OK: целостность")
    return 0


if __name__ == "__main__":
    sys.exit(main())
