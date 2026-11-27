# -*- coding: utf-8 -*-
"""Закрытие batch (§6 SPECIFICATION.md): summary → compare → шум → статус → хеши → INDEX.

Публичное API:
    collect_representatives — найти всех представителей в batch.
    find_base_dir           — найти базовый батч для сравнения.
    has_noise_repeats       — есть ли шумовые повторы (--r2/--r3).
    close_batch             — шаг закрытия (строгий порядок §6).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from testbed.eval.batch import select_representatives
from testbed.eval.compare_runs import make_compare
from testbed.eval.grade import parse_grade_md
from testbed.eval.report import compute_aggregates, make_summary
from testbed.eval.verify_batch import (
    append_index,
    find_closed_batches,
    render_index_row,
    write_hashes,
)


# ──────────────────── collect_representatives ────────────────────


def collect_representatives(batch_dir: Path | str) -> list[dict]:
    """Найти всех представителей из grade.md внутри batch_dir.

    Рекурсивно обходит batch_dir, находит все grade.md, парсит front matter,
    применяет select_representatives (по ключам pair/direction/glossary/repeat/QI_agg).

    Args:
        batch_dir: корневой каталог batch (runs/<version>--<date>).

    Returns:
        Список front matter'ов-представителей (подмножество grade.md).
    """
    bd = Path(batch_dir)
    all_fms: list[dict] = []

    for grade_path in bd.rglob("grade.md"):
        fm = parse_grade_md(grade_path.read_text(encoding="utf-8"))
        all_fms.append(fm)

    return select_representatives(all_fms)


# ──────────────────── find_base_dir ────────────────────


def find_base_dir(
    runs_root: Path | str,
    *,
    batch_type: str,
    version: str,
) -> Optional[Path]:
    """Найти последний закрытый батч с тем же batch_type и ДРУГОЙ версией.

    §7: база = последний closed batch тем же batch_type и ДРУГОЙ version;
    сортировка по дате закрытия затем K (лексикографический порядок имени каталога).

    Args:
        runs_root: корень runs/.
        batch_type: тип батча ('smoke'/'full'/'targeted').
        version: текущая версия; базу с этой версией игнорируем.

    Returns:
        Path к базе или None если подходящих нет.
    """
    rr = Path(runs_root)
    rows = find_closed_batches(rr)

    # Фильтр: status == 'closed', type == batch_type, version != текущая
    candidates = [
        r for r in rows
        if r["status"] == "closed"
        and r["type"] == batch_type
        and r["version"] != version
    ]

    if not candidates:
        return None

    # Сортировка: по date (строка YYYY-MM-DD лексикографически совпадает с датой),
    # затем по dir (имя каталога, '--K' позже лексикографически).
    candidates.sort(key=lambda r: (r["date"], r["dir"]))

    # Берём ПОСЛЕДНИЙ после сортировки
    best = candidates[-1]

    candidate_dir = rr / best["dir"]
    if candidate_dir.is_dir():
        return candidate_dir

    return None


# ──────────────────── has_noise_repeats ────────────────────


def has_noise_repeats(batch_dir: Path | str) -> bool:
    """Проверить наличие шумовых повторных прогонов (--r2/--r3).

    Проверяет по ИМЕНАМ каталогов-прогонов (родитель grade.md),
    суффикс в конце имени.

    Args:
        batch_dir: корневой каталог batch.

    Returns:
        True если хоть один прогон имеет суффикс --r2 или --r3.
    """
    bd = Path(batch_dir)

    for grade_path in bd.rglob("grade.md"):
        parent = grade_path.parent.name
        if parent.endswith("--r2") or parent.endswith("--r3"):
            return True

    return False


# ──────────────────── close_batch ────────────────────


def close_batch(runs_root: Path | str, batch_dir: Path | str) -> dict:
    """Шаг закрытия batch (строгий порядок §6).

    Порядок:
      0. Чтение batch_dir/meta.json (версия, дата, тип, валидность, rev).
      1. Финальный summary.md: make_summary(..., preliminary=False, ...).
      2. База: find_base_dir → make_compare (base_dir=None → стаб 'no base').
      3. Шум (§7): если cmp noise_trigger непустой И НЕ has_noise_repeats → ОТКАЗ.
         НЕ пишем hashes/INDEX, НЕ закрываем.
      4. Статус: 'closed' если valid, иначе 'invalid'.
      5. write_hashes (ПОСЛЕ summary/compare, до INDEX).
      6. append_index строки с агрегатами представителей.
      7. Возврат результата.

    Args:
        runs_root: корень runs/.
        batch_dir: каталог batch.

    Returns:
        {
            'closed': True/False,
            'status': 'closed'/'invalid' | None (при отказе),
            'qi_agg': float|None,
            'pass_share': float|None,
            'noise_trigger': list[str],
            'base': str|None,
            'summary': str,
            'compare': str,
            'needs_noise': list[str] | None (только при closed=False),
        }
    """
    root = Path(runs_root)
    bd = Path(batch_dir)

    # 0. Читаем meta.json
    meta_path = bd / "meta.json"
    with open(meta_path, "r", encoding="utf-8") as f:
        meta = json.load(f)

    version = meta.get("version", "")
    date_utc = meta.get("date", "")
    batch_type_value = meta.get("batch_type", "")
    batch_valid = meta.get("batch_valid", True)
    batch_invalid_reasons = meta.get("batch_invalid_reasons", [])
    rev = meta.get("rev", "")

    # 1. Финальный summary.md
    summary_text = make_summary(
        bd,
        batch_type=batch_type_value,
        version=version,
        date_utc=date_utc,
        preliminary=False,
        batch_valid=batch_valid,
        batch_invalid_reasons=batch_invalid_reasons,
    )

    # 2. База и compare
    base_dir = find_base_dir(root, batch_type=batch_type_value, version=version)
    cmp_dict, compare_text = make_compare(bd, base_dir, batch_type=batch_type_value)

    # 3. Шум: проверка noise_trigger + отсутствие r2/r3 → отказ
    if cmp_dict is not None and cmp_dict.get("noise_trigger"):
        if not has_noise_repeats(bd):
            return {
                "closed": False,
                "needs_noise": cmp_dict["noise_trigger"],
                "noise_trigger": cmp_dict["noise_trigger"],
                "status": None,
                "summary": summary_text,
                "compare": compare_text,
                "base": str(base_dir) if base_dir else None,
                "qi_agg": None,
                "pass_share": None,
            }

    # 4. Статус
    status = "closed" if batch_valid else "invalid"

    # 5. write_hashes — ПОСЛЕ финальных summary/compare
    write_hashes(bd)

    # 6. Индексная строка: агрегаты представителей
    reps = collect_representatives(bd)

    # qi_agg: среднее по валидным представителям (float|None)
    qi_vals = []
    for fm in reps:
        if fm.get("valid", False):
            q = fm.get("QI_agg")
            if q is not None:
                qi_vals.append(float(q))
    qi_agg_mean = _mean_float(qi_vals) if qi_vals else None

    # pass_share: доля PASS среди ВСЕХ представителей
    pass_share = None
    if reps:
        n_pass = sum(1 for fm in reps if fm.get("verdict") == "PASS")
        pass_share = n_pass / len(reps)

    idx_row = render_index_row(
        version=version,
        rev=rev,
        batch_type=batch_type_value,
        date_utc=date_utc,
        status=status,
        qi_agg=qi_agg_mean,
        pass_share=pass_share,
        dir_name=bd.name,
    )
    append_index(root, idx_row)

    return {
        "closed": True,
        "status": status,
        "qi_agg": qi_agg_mean,
        "pass_share": pass_share,
        "noise_trigger": cmp_dict.get("noise_trigger", []) if cmp_dict else [],
        "base": str(base_dir) if base_dir else None,
        "summary": summary_text,
        "compare": compare_text,
    }


# ──────────────────── helpers ────────────────────


def _mean_float(vals: list[float]) -> float:
    """Среднее арифметическое; None если список пуст."""
    if not vals:
        return None
    return sum(vals) / len(vals)
