# -*- coding: utf-8 -*-
"""Агрегация прогонов и рендер summary.md.

Слой аналитики: работает со словарями front matter grade.md (Приложение A),
не вызывает LLM, не читает файлы batch — чтение является задачей вызывающего.
"""

from __future__ import annotations

import statistics
from pathlib import Path
from typing import Any

import yaml as _yaml

from testbed.eval.batch import select_representatives
from testbed.eval.grade import parse_grade_md
from testbed.eval.judge import UNRESOLVED_THRESHOLD


# ──────────────────── compute_qi_deg ────────────────────

def compute_qi_deg(reps: list[dict]) -> list[dict]:
    """Вычислить ΔQI_deg по парам (pair, direction).

    Для каждой пары-направления, где есть валидные прогоны и с глоссарием,
    и без глоссария, вычисляется разность QI_agg(gloss) − QI_agg(nogloss).
    Невалидные прогоны исключаются; пара, у которой нет обеих сторон, пропускается.

    Args:
        reps: список front matter представителей.

    Returns:
        Список {'pair', 'direction', 'gloss', 'nogloss', 'deg'},
        отсортированный по (pair, direction).
    """
    # Собираем валидные прогоны: ключ gloss/nogloss → QI_agg
    side_qi: dict[tuple[str, str], dict[str, float | None]] = {}
    for fm in reps:
        if not fm.get("valid", False):
            continue
        key = (fm["pair"], fm["direction"])
        side = "gloss" if fm.get("glossary") else "nogloss"
        qi = fm.get("QI_agg")
        if qi is None:
            continue
        side_qi.setdefault(key, {})[side] = qi

    result: list[dict] = []
    for key in sorted(side_qi.keys()):
        sides = side_qi[key]
        gloss_qi = sides.get("gloss")
        nogloss_qi = sides.get("nogloss")
        # Пара отсутствует если нет обеих сторон
        if gloss_qi is None or nogloss_qi is None:
            continue
        deg = gloss_qi - nogloss_qi
        pair, direction = key
        result.append({
            "pair": pair,
            "direction": direction,
            "gloss": gloss_qi,
            "nogloss": nogloss_qi,
            "deg": deg,
        })

    return result


def _mean(vals: list[float]) -> float | None:
    """Среднее арифметическое; None если список пуст."""
    if not vals:
        return None
    return statistics.mean(vals)


# ──────────────────── compute_aggregates ────────────────────

def compute_aggregates(reps: list[dict]) -> dict:
    """Агрегация представителей прогонов.

    Args:
        reps: front matter'ы проходов-представителей (по одному на группу).

    Returns:
        Словарь агрегатов (см. сигнатуру в задании).
    """
    n_runs = len(reps)

    # Валидные
    valid_fms = [fm for fm in reps if fm.get("valid", False)]
    n_invalid = n_runs - len(valid_fms)

    # QI_agg среднее по валидным
    qi_vals: list[float] = []
    qi_diag_vals: list[float] = []
    for fm in valid_fms:
        qi = fm.get("QI_agg")
        if qi is not None:
            qi_vals.append(float(qi))
        qi_diag = fm.get("QI_diag")
        if qi_diag is not None:
            qi_diag_vals.append(float(qi_diag))

    qi_agg_mean = _mean(qi_vals)
    qi_diag_mean = _mean(qi_diag_vals)

    # Доли вердиктов — от всех прогонов (вкл. невалидных)
    verdict_counts: dict[str, int] = {"PASS": 0, "WEAK": 0, "FAIL": 0}
    for fm in reps:
        v = fm.get("verdict")
        if v in verdict_counts:
            verdict_counts[v] += 1
    if n_runs > 0:
        verdict_shares = {k: v / n_runs for k, v in verdict_counts.items()}
    else:
        verdict_shares = {"PASS": 0.0, "WEAK": 0.0, "FAIL": 0.0}

    # FAIL-прогоны и невалидные → fails
    def _run_id(fm: dict) -> str:
        return fm.get("run_id", "")

    fails: list[dict] = []
    for fm in reps:
        if not fm.get("valid", False) or fm.get("verdict") == "FAIL":
            # fail_reasons (ред. 1.4) — все причины; для старых grade.md
            # (ред. 1.3) — fallback на единичный скаляр.
            reasons = fm.get("fail_reasons")
            if not isinstance(reasons, list):
                scalar = fm.get("fail_reason")
                reasons = [scalar] if scalar else []
            fails.append({
                "run_id": _run_id(fm),
                "pair": fm.get("pair", ""),
                "fail_reason": fm.get("fail_reason"),
                "fail_reasons": reasons,
            })

    # Флаги
    flags: dict[str, list[str]] = {
        "T_na": [],
        "B_na": [],
        "C_na": [],
        "low_n": [],
        "unaccounted": [],
        "judge_unresolved": [],
    }
    for fm in reps:
        rid = _run_id(fm)
        if fm.get("T_na"):
            flags["T_na"].append(rid)
        blocks_b = fm.get("blocks", {}).get("B", {})
        if blocks_b.get("B_na"):
            flags["B_na"].append(rid)
        blocks_c = fm.get("blocks", {}).get("C", {})
        if blocks_c.get("C_na"):
            flags["C_na"].append(rid)
        if blocks_c.get("low_n"):
            flags["low_n"].append(rid)
        ua = fm.get("unaccounted")
        if isinstance(ua, list) and len(ua) > 0:
            flags["unaccounted"].append(rid)
        # Сигнал неразрешённости цитат судьи (SPEC §7, ред. 1.4): share выше
        # порога делает M хрупким даже при непрошедшем в FAIL — показываем явно.
        share = fm.get("judge_unresolved_share")
        if isinstance(share, (int, float)) and share > UNRESOLVED_THRESHOLD:
            flags["judge_unresolved"].append(f"{rid} (share={share:.2f})")

    # ΔQI_deg
    qi_deg_list = compute_qi_deg(reps)

    # Средний ΔQI_deg — по парам где обе стороны валидны (уже так в compute_qi_deg)
    deg_values: list[float] = [d["deg"] for d in qi_deg_list]
    qi_deg_mean = _mean(deg_values)

    # Дефекты полигона (batch_valid == False)
    defects: list[dict] = []
    for fm in reps:
        if fm.get("batch_valid") is False:
            defects.append({
                "pair": fm.get("pair", ""),
                "run_id": _run_id(fm),
                "reason": "batch_valid=false",
            })

    return {
        "n_runs": n_runs,
        "n_invalid": n_invalid,
        "qi_agg_mean": qi_agg_mean,
        "qi_diag_mean": qi_diag_mean,
        "verdict_shares": verdict_shares,
        "fails": fails,
        "flags": flags,
        "qi_deg": qi_deg_list,
        "qi_deg_mean": qi_deg_mean,
        "defects": defects,
    }


# ──────────────────── render_summary_md ────────────────────

def _fmt_qi(val: float | None) -> str:
    """Форматирование QI до 3 знаков."""
    if val is None:
        return "н/д"
    return f"{val:.3f}"


def render_summary_md(
    agg: dict,
    *,
    batch_type: str,
    version: str,
    date_utc: str,
    preliminary: bool,
    batch_valid: bool,
    batch_invalid_reasons: list[str],
) -> str:
    """Собрать summary.md из агрегатов.

    Args:
        agg: результат compute_aggregates.
        batch_type: тип батча.
        version: версия.
        date_utc: дата UTC.
        preliminary: предварительный файл?
        batch_valid: валиден ли батч.
        batch_invalid_reasons: причины невалидности.

    Returns:
        Строка Markdown с YAML front matter + секции.
    """
    # --- YAML front matter ---
    front = {
        "preliminary": preliminary,
        "batch_type": batch_type,
        "version": version,
        "date": date_utc,
        "batch_valid": batch_valid,
        "batch_invalid_reasons": batch_invalid_reasons or [],
    }
    front_yaml = "---\n" + _yaml.safe_dump(
        front, allow_unicode=True, sort_keys=False, default_flow_style=False
    ) + "---\n\n"

    lines: list[str] = []

    # ---- ## Итог ----
    header_cols = ["Поле", "Значение"]
    header_sep = " | ".join("-" * max(len(c), 2) for c in header_cols)
    metrics_rows = [
        ["Средний QI_agg", _fmt_qi(agg["qi_agg_mean"])],
        ["Средний QI_diag", _fmt_qi(agg["qi_diag_mean"])],
        ["Число представителей", str(agg["n_runs"])],
        ["Невалидные", str(agg["n_invalid"])],
    ]
    lines.append("## Итог\n")
    lines.append(" | ".join(header_cols))
    lines.append(header_sep)
    for row in metrics_rows:
        lines.append(" | ".join(str(c) for c in row))
    lines.append("")

    # ---- ## Вердикты ----
    shares = agg["verdict_shares"]
    verdict_rows = [
        ["PASS", f"{shares['PASS'] * 100:.1f} %"],
        ["WEAK", f"{shares['WEAK'] * 100:.1f} %"],
        ["FAIL", f"{shares['FAIL'] * 100:.1f} %"],
    ]
    lines.append("## Вердикты\n")
    ver_header_sep = " | ".join("-" * max(len(c), 2) for c in ["Вердикт", "Доля"])
    lines.append(" | ".join(["Вердикт", "Доля"]))
    lines.append(ver_header_sep)
    for row in verdict_rows:
        lines.append(" | ".join(str(c) for c in row))
    lines.append("")

    # ---- ## FAIL ----
    lines.append("## FAIL\n")
    if agg["fails"]:
        fail_sep = " | ".join("-" * 6 for _ in ["run_id", "fail_reasons"])
        lines.append(" | ".join(["run_id", "fail_reasons"]))
        lines.append(fail_sep)
        for f_item in agg["fails"]:
            # все причины (ред. 1.4); fallback на скаляр уже применён в агрегатах
            reasons = f_item.get("fail_reasons") or (
                [f_item["fail_reason"]] if f_item.get("fail_reason") else []
            )
            reason = ", ".join(reasons) if reasons else "—"
            lines.append(f"{f_item['run_id']} | {reason}")
    else:
        lines.append("нет")
    lines.append("")

    # ---- ## ΔQI_deg ----
    lines.append("## ΔQI_deg\n")
    if agg["qi_deg"]:
        deg_sep = " | ".join("-" * 8 for _ in ["pair", "direction", "gloss", "nogloss", "deg"])
        lines.append(" | ".join(["pair", "direction", "gloss", "nogloss", "deg"]))
        lines.append(deg_sep)
        for d in agg["qi_deg"]:
            lines.append(
                f"{d['pair']} | {d['direction']} | {_fmt_qi(d['gloss'])} | {_fmt_qi(d['nogloss'])} | {_fmt_qi(d['deg'])}"
            )
        mean_label = f"Средний ΔQI_deg: {_fmt_qi(agg['qi_deg_mean'])}"
    else:
        mean_label = "Средний ΔQI_deg: н/д"
    lines.append(mean_label)
    lines.append("")

    # ---- ## Пометки ----
    lines.append("## Пометки\n")
    flag_labels = ["T_na", "B_na", "C_na", "low_n", "unaccounted", "judge_unresolved"]
    for flag_name in flag_labels:
        flag_ids = agg["flags"].get(flag_name, [])
        if flag_ids:
            lines.append(f"{flag_name}: {', '.join(flag_ids)}")
        else:
            lines.append(f"{flag_name}: нет")
    lines.append("")

    # ---- ## Дефекты полигона ----
    lines.append("## Дефекты полигона\n")
    if agg["defects"]:
        defect_sep = " | ".join("-" * 4 for _ in ["pair", "run_id", "reason"])
        lines.append(" | ".join(["pair", "run_id", "reason"]))
        lines.append(defect_sep)
        for d in agg["defects"]:
            lines.append(f"{d['pair']} | {d['run_id']} | {d['reason']}")
    else:
        lines.append("нет")
    lines.append("")

    return front_yaml + "\n".join(lines)


# ──────────────────── make_summary ────────────────────

def make_summary(
    batch_dir: Path | str,
    *,
    batch_type: str,
    version: str,
    date_utc: str,
    preliminary: bool,
    batch_valid: bool,
    batch_invalid_reasons: list[str] | None = None,
) -> str:
    """Обёртка для close.py: собрать summary.md из файлов batch.

    Алгоритм:
      1. Обойти batch_dir рекурсивно по run-каталогам (те, где есть grade.md).
      2. Распарсить front matter каждого grade.md.
      3. Отфильтровать через select_representatives.
      4. Вычислить агрегаты через compute_aggregates.
      5. Рендерить render_summary_md.
      6. Записать в batch_dir/'summary.md'.

    Args:
        batch_dir: путь к каталогу батча.
        batch_type: тип батча.
        version: версия.
        date_utc: дата UTC.
        preliminary: предварительный?
        batch_valid: валидность батча.
        batch_invalid_reasons: причины невалидности.

    Returns:
        Содержимое summary.md как строка.
    """
    bd = Path(batch_dir) if isinstance(batch_dir, str) else batch_dir
    batch_invalid_reasons = batch_invalid_reasons or []

    # Сбор всех grade.md
    all_fms: list[dict] = []
    for grade_path in bd.rglob("grade.md"):
        fm = parse_grade_md(grade_path.read_text(encoding="utf-8"))
        all_fms.append(fm)

    # select_representatives требует keys: pair, direction, glossary, repeat, QI_agg
    reps = select_representatives(all_fms)

    # Агрегация
    agg = compute_aggregates(reps)

    # Рендер
    md = render_summary_md(
        agg,
        batch_type=batch_type,
        version=version,
        date_utc=date_utc,
        preliminary=preliminary,
        batch_valid=batch_valid,
        batch_invalid_reasons=batch_invalid_reasons,
    )

    # Запись
    out_path = bd / "summary.md"
    out_path.write_text(md, encoding="utf-8")

    return md
