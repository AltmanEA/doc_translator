"""Слой сравнения двух батчей по §7 SPECIFICATION.md.

Работает со СЛОВАРЯМИ front matter (файлы читает вызывающий через grade.parse_grade_md).
Не вызывает LLM. Использует select_representatives из batch и parse_grade_md из grade.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from testbed.eval.batch import select_representatives
from testbed.eval.grade import parse_grade_md

# =================================================================== пороги §7
# ===================================================================

DEFAULT_THRESHOLDS: dict = {
    'qi_agg_batch': -0.02,   # Δ ≤ −0.02 → регресс batch
    'qi_agg_pair': -0.05,    # Δ ≤ −0.05 → регресс пары
    'a_delta_points': -2.0,  # Δ ≤ −2 пункта
    'b_delta_points': -2.0,  # Δ ≤ −2 пункта (сопоставимое подмножество)
    'c_share': -0.10,        # low_n False: Δ доля ≤ −0.10
    'c_low_n_abs': -1,       # low_n True: Δk ≤ −1 абсолютное
    'p_delta': 2,            # Δ P ≥ +2 нарушения
    'qi_deg_deepen': -0.02,  # Δ(средний ΔQI_deg) ≤ −0.02 → углубление
    'border': 0.01,          # пограничные: |Δ − порог пары| ≤ 0.01
}

# =================================================================== helpers
# ===================================================================


def _safe_delta(cur_val, base_val):
    """cur − base, корректно обрабатывая None."""
    if cur_val is None or base_val is None:
        return None
    return cur_val - base_val


def _round4(v):
    """Округлить до 4 знака после запятой."""
    if v is None:
        return None
    r = round(v, 4)
    return r


# ----------------------------------------------------------------------- фронт-матер парсеров
# -----------------------------------------------------------------------


def _parse_fm_from_file(path: Path) -> dict:
    """Прочитать grade.md с диска → front matter dict."""
    text = path.read_text(encoding="utf-8")
    return parse_grade_md(text)


# =================================================================== main API
# ===================================================================


def compare_batches(
    cur_runs: list[dict],
    base_runs: list[dict],
    *,
    batch_type: str,
    thresholds: dict | None = None,
) -> dict:
    """Сравнить два набора прогонов-представителей.

    Аргументы:
        cur_runs:  front matter'ы прогонов ТЕКУЩЕГО батча
                    (вызывающий уже применил select_representatives).
        base_runs: front matter'ы проготов БАЗОВОГО батча.
        batch_type: 'smoke' | 'full' | 'targeted'.
        thresholds: опциональный словарь перекрывающих порогов.

    Возвращает:
        dict с ключами 'batch_type', 'coverage', 'signals', 'regressions',
        'borderline', 'noise_trigger', 'qi_deg'.
    """
    cfg = {**DEFAULT_THRESHOLDS, **(thresholds or {})}

    # Общие run-id — для targeted это явное пересечение,
    # для smoke/full — это тоже пересечение по run_id (оба батча содержат
    # одни и те же прогоны; если какой-то прогон отсутствует в базе,
    # он просто не участвует в попарных сигналах).
    cur_ids = {r["run_id"] for r in cur_runs}
    base_ids = {r["run_id"] for r in base_runs}
    common_ids = cur_ids & base_ids

    coverage: float | None = None
    if batch_type == "targeted":
        coverage = len(common_ids) / len(cur_ids) if cur_ids else 0.0
    # smoke / full → coverage остаётся None

    # Индексы по run_id для быстрого доступа
    cur_by_id: dict[str, dict] = {r["run_id"]: r for r in cur_runs}
    base_by_id: dict[str, dict] = {r["run_id"]: r for r in base_runs}

    signals: list[dict] = []
    regressions: list[dict] = []
    borderline_list: list[str] = []
    noise_pairs_set: set[str] = set()

    # ---------- QI_agg(batch) ----------
    # Среднее по всем валидным представителям каждого батча независимо.
    cur_valid_qi = [
        r["QI_agg"] for r in cur_runs if r.get("valid") is True
    ]
    base_valid_qi = [
        r["QI_agg"] for r in base_runs if r.get("valid") is True
    ]
    cur_qi_agg_mean = _mean(cur_valid_qi) if cur_valid_qi else None
    base_qi_agg_mean = _mean(base_valid_qi) if base_valid_qi else None
    d_qi_batch = _safe_delta(cur_qi_agg_mean, base_qi_agg_mean)
    sig_qi = {
        "name": "QI_agg(batch)",
        "rule": f"Δ ≤ {cfg['qi_agg_batch']:.2f} → регресс batch",
        "delta": _round4(d_qi_batch),
        "tripped": bool(d_qi_batch is not None and d_qi_batch <= cfg["qi_agg_batch"]),
        "kind": "batch",
    }
    signals.append(sig_qi)

    # ---------- QI_agg(pair) — по общему run-id ----------
    for rid in sorted(common_ids):
        cr = cur_by_id[rid]
        br = base_by_id[rid]
        if cr.get("valid") is True and br.get("valid") is True:
            d = cr["QI_agg"] - br["QI_agg"]
            if d <= cfg["qi_agg_pair"]:
                regressions.append({
                    "run_id": rid,
                    "pair": rid,
                    "delta": _round4(d),
                })
            elif abs(d - cfg["qi_agg_pair"]) <= cfg["border"]:
                borderline_list.append(rid)

    # noise_trigger: уникальные run_id из regressions + borderline
    reg_rids = {re["run_id"] for re in regressions}
    noise_pairs_set.update(reg_rids)
    noise_pairs_set.update(set(borderline_list))

    # ---------- Block A: score "k/6" → пункты ----------
    _collect_signal_A(
        cur_runs, base_runs, common_ids, cur_by_id, base_by_id,
        cfg, signals,
    )

    # ---------- Block B ----------
    _collect_signal_B(
        cur_runs, base_runs, common_ids, cur_by_id, base_by_id,
        cfg, signals,
    )

    # ---------- Block C ----------
    _collect_signal_C(
        cur_runs, base_runs, common_ids, cur_by_id, base_by_id,
        cfg, signals,
    )

    # ---------- P_run ----------
    _collect_signal_P(
        cur_runs, base_runs, common_ids, cur_by_id, base_by_id,
        cfg, signals,
    )

    # ---------- ΔQI_deg ----------
    qi_deg_result = _compute_qi_deg(
        cur_runs, base_runs, cfg, signals,
    )

    return {
        "batch_type": batch_type,
        "coverage": coverage,
        "signals": signals,
        "regressions": regressions,
        "borderline": sorted(borderline_list),
        "noise_trigger": sorted(noise_pairs_set),
        "qi_deg": qi_deg_result,
    }


def _collect_signal_A(
    cur_runs, base_runs, common_ids, cur_by_id, base_by_id,
    cfg, signals,
):
    """A: 'k/6' → доля*100 пунктов; Δ = среднее(cur−base) по общим run-id."""
    ids_to_check = sorted(common_ids)
    candidates = []
    for rid in ids_to_check:
        cblock = (cur_by_id[rid].get("blocks") or {}).get("A")
        bblock = (base_by_id[rid].get("blocks") or {}).get("A")
        if cblock is None or bblock is None:
            continue
        cs = _parse_score(cblock.get("score"), 6)
        bs = _parse_score(bblock.get("score"), 6)
        if cs is None or bs is None:
            continue
        # cs/bs — номера, делим на max_val=6, умножаем на 100 → пункты
        candidates.append((rid, cs / 6 * 100, bs / 6 * 100))

    if candidates:
        deltas_pts = [cs_p - bs_p for _, cs_p, bs_p in candidates]
        avg_delta = sum(deltas_pts) / len(deltas_pts)
    else:
        avg_delta = None

    signals.append({
        "name": "A",
        "rule": f"Δ ≤ {int(cfg['a_delta_points'])} пункта (A: k/6×100 пунктов)",
        "delta": _round4(avg_delta),
        "tripped": bool(avg_delta is not None and avg_delta <= cfg["a_delta_points"]),
        "kind": "info",
    })


def _collect_signal_B(
    cur_runs, base_runs, common_ids, cur_by_id, base_by_id,
    cfg, signals,
):
    """B: только прогоны, где B_na=False в обоих батчах."""
    candidates = []
    for rid in sorted(common_ids):
        cb = (cur_by_id[rid].get("blocks") or {}).get("B", {})
        bb = (base_by_id[rid].get("blocks") or {}).get("B", {})
        if cb.get("B_na") is True or bb.get("B_na") is True:
            continue
        cs = _parse_score(cb.get("score"), 12)
        bs = _parse_score(bb.get("score"), 12)
        if cs is None or bs is None:
            continue
        candidates.append((rid, cs, bs))

    if candidates:
        deltas_pts = [cs / 12 * 100 - bs / 12 * 100 for _, cs, bs in candidates]
        avg_delta = sum(deltas_pts) / len(deltas_pts)
    else:
        avg_delta = None

    signals.append({
        "name": "B",
        "rule": f"Δ ≤ {int(cfg['b_delta_points'])} пункта (B: сопоставимое подмножество)",
        "delta": _round4(avg_delta),
        "tripped": bool(avg_delta is not None and avg_delta <= cfg["b_delta_points"]),
        "kind": "info",
    })


def _collect_signal_C(
    cur_runs, base_runs, common_ids, cur_by_id, base_by_id,
    cfg, signals,
):
    """C: C_na исключается; low_n логика."""
    cur_c_runs: list[dict] = []
    base_c_runs: list[dict] = []

    for rid in sorted(common_ids):
        cb = (cur_by_id[rid].get("blocks") or {}).get("C")
        bb = (base_by_id[rid].get("blocks") or {}).get("C")
        if cb is None or bb is None:
            continue
        if cb.get("C_na") is True or bb.get("C_na") is True:
            continue
        c_k = cb.get("k")
        c_n = cb.get("n")
        b_k = bb.get("k")
        b_n = bb.get("n")
        if c_k is None or c_n is None or b_k is None or b_n is None:
            continue
        clow = cb.get("low_n", False)
        blow = bb.get("low_n", False)
        cur_c_runs.append({"rid": rid, "k": c_k, "n": c_n, "low_n": clow})
        base_c_runs.append({"rid": rid, "k": b_k, "n": b_n, "low_n": blow})

    if not cur_c_runs:
        signals.append({
            "name": "C",
            "rule": f"ΔC ≤ {cfg['c_share']:.2f} (или Δk ≤ {int(cfg['c_low_n_abs'])})",
            "delta": None,
            "tripped": False,
            "kind": "info",
        })
        return

    # Определяем режим: low_n в обоих → Δk; иначе → Δ share
    both_low_n = any(
        c["low_n"] is True and b["low_n"] is True
        for c, b in zip(cur_c_runs, base_c_runs)
    )

    if both_low_n:
        all_deltas_k: list[float] = []
        for c, b in zip(cur_c_runs, base_c_runs):
            dk = float(c["k"] - b["k"])
            all_deltas_k.append(dk)
        min_dk = min(all_deltas_k)
        tripped_any = any(dk <= cfg["c_low_n_abs"] for dk in all_deltas_k)
        signals.append({
            "name": "C",
            "rule": f"C low_n: Δk ≤ {int(cfg['c_low_n_abs'])} (абсолютное падение)",
            "delta": _round4(min_dk),
            "tripped": tripped_any,
            "kind": "info",
        })
    else:
        deltas_share: list[float] = []
        for c, b in zip(cur_c_runs, base_c_runs):
            cs_frac = c["k"] / c["n"] if c["n"] > 0 else 0.0
            bs_frac = b["k"] / b["n"] if b["n"] > 0 else 0.0
            deltas_share.append(cs_frac - bs_frac)
        avg_delta_share = sum(deltas_share) / len(deltas_share)
        signals.append({
            "name": "C",
            "rule": f"ΔC ≤ {cfg['c_share']:.2f} (доля k/n)",
            "delta": _round4(avg_delta_share),
            "tripped": bool(avg_delta_share is not None and avg_delta_share <= cfg["c_share"]),
            "kind": "info",
        })


def _collect_signal_P(
    cur_runs, base_runs, common_ids, cur_by_id, base_by_id,
    cfg, signals,
):
    """P_run: среднее count по общим run-id; триггер Δ ≥ +2."""
    counts_cur: list[int] = []
    counts_base: list[int] = []
    for rid in sorted(common_ids):
        pr_cr = (cur_by_id[rid].get("blocks") or {}).get("P_run")
        pr_br = (base_by_id[rid].get("blocks") or {}).get("P_run")
        if pr_cr is None or pr_br is None:
            continue
        counts_cur.append(pr_cr.get("count", 0))
        counts_base.append(pr_br.get("count", 0))

    if counts_cur:
        avg_cur = sum(counts_cur) / len(counts_cur)
        avg_base = sum(counts_base) / len(counts_base)
        d_p = avg_cur - avg_base
    else:
        d_p = None

    signals.append({
        "name": "P_run",
        "rule": f"Δ ≥ +{cfg['p_delta']} нарушения",
        "delta": _round4(d_p),
        "tripped": bool(d_p is not None and d_p >= cfg["p_delta"]),
        "kind": "info",
    })


def _compute_qi_deg(
    cur_runs, base_runs, cfg, signals,
) -> dict:
    """ΔQI_deg: средний deg gloss−nogloss каждого батча.

    Для каждого батча группируем валидные прогоны по паре (pair),
    находим пары у которых есть и glossary=True, и glossary=False,
    вычисляем nogloss.QI_diag − gloss.QI_diag, усредняем по парам.
    """
    def _batch_qi_deg(runs_list):
        by_pair_dir: dict[str, dict] = {}
        for r in runs_list:
            if r.get("valid") is not True:
                continue
            key = r["pair"]
            is_gloss = r.get("glossary")
            if is_gloss is True:
                by_pair_dir.setdefault(key, {})["gloss"] = r
            else:
                by_pair_dir.setdefault(key, {})["nogloss"] = r

        deg_values: list[float] = []
        for key, sub in by_pair_dir.items():
            g = sub.get("gloss")
            ng = sub.get("nogloss")
            if g is None or ng is None:
                continue
            qg = g.get("QI_diag")
            qng = ng.get("QI_diag")
            if qg is None or qng is None:
                continue
            deg_values.append(qng - qg)

        return _mean(deg_values) if deg_values else None

    cur_avg = _batch_qi_deg(cur_runs)
    base_avg = _batch_qi_deg(base_runs)
    d_deg = _safe_delta(cur_avg, base_avg)

    result = {
        "cur": _round4(cur_avg),
        "base": _round4(base_avg),
        "delta": _round4(d_deg),
    }

    signals.append({
        "name": "ΔQI_deg",
        "rule": f"Δ(средний ΔQI_deg) ≤ {cfg['qi_deg_deepen']:.2f} → углубление",
        "delta": _round4(d_deg),
        "tripped": bool(d_deg is not None and d_deg <= cfg["qi_deg_deepen"]),
        "kind": "info",
    })

    return result


# ---- small utils ----

def _mean(vals: list[float]) -> float:
    return sum(vals) / len(vals)


def _parse_score(score_str, max_val: int):
    """Парсит строку типа '4/6' → 4.0; None/invalid → None."""
    if score_str is None:
        return None
    parts = str(score_str).split("/")
    if len(parts) != 2:
        return None
    try:
        num = int(parts[0])
        den = int(parts[1])
    except (ValueError, TypeError):
        return None
    if den != max_val:
        return None
    return float(num)


# =================================================================== render
# ===================================================================


def render_compare_md(
    cmp: dict | None,
    *,
    cur_info: dict,
    base_info: dict | None = None,
) -> str:
    """Рендерит compare.md в Markdown.

    Args:
        cmp: результат compare_batches или None.
        cur_info: метаданные текущего батча (версия, дата…).
        base_info: метаданные базового батча; None → стаб-рендер.

    Returns:
        Строка Markdown.
    """
    if cmp is None or base_info is None:
        return "---\npreliminary: false\n---\n\n# compare\n\nno base\n"

    lines: list[str] = []
    fm_lines = [
        "---",
        f"preliminary: false",
        f"batch_type: {cmp['batch_type']}",
    ]
    cov = cmp["coverage"]
    fm_lines.append(f"coverage: {'null' if cov is None else round(cov, 4)}")
    bm = base_info.get("version", "?")
    bd = base_info.get("date", "?")
    fm_lines.append(f"base_version: {bm}")
    fm_lines.append(f"base_date: {bd}")
    fm_lines.append("---")
    lines.extend(fm_lines)
    lines.append("")

    # Заголовок
    lines.append("# compare")
    lines.append(f"База: {bm} ({bd})")
    lines.append("")

    # === Сигналы ===
    lines.append("## Сигналы")
    lines.append("")
    lines.append("Signal | Rule | Δ | Status")
    lines.append("-" * 30)
    for s in cmp["signals"]:
        if s["tripped"] and s["kind"] != "info":
            status = "РЕГРЕСС"
        elif s["kind"] == "info":
            status = "инфо"
        else:
            status = "ok"
        dstr = f"{s['delta']}" if s['delta'] is not None else "н/д"
        lines.append(f"{s['name']} | {s['rule']} | {dstr} | {status}")
    lines.append("")

    # === Список регрессий ===
    lines.append("## Список регрессий")
    lines.append("")
    if cmp["regressions"]:
        lines.append("run_id | Δ")
        lines.append("-" * 20)
        for r in cmp["regressions"]:
            lines.append(f"{r['run_id']} | {r['delta']}")
    else:
        lines.append("нет")
    lines.append("")

    # === Пограничные ===
    lines.append("## Пограничные")
    lines.append("")
    if cmp["borderline"]:
        for b in cmp["borderline"]:
            lines.append(b)
    else:
        lines.append("нет")
    lines.append("")

    # === ΔQI_deg ===
    lines.append("## ΔQI_deg")
    lines.append("")
    qdeg = cmp["qi_deg"]
    c_str = f"{qdeg['cur']}" if qdeg["cur"] is not None else "н/д"
    b_str = f"{qdeg['base']}" if qdeg["base"] is not None else "н/д"
    d_str = f"{qdeg['delta']}" if qdeg["delta"] is not None else "н/д"
    lines.append(f"Текущий: {c_str}")
    lines.append(f"Базовый: {b_str}")
    lines.append(f"Δ: {d_str}")
    lines.append("")

    # === Триггер шума ===
    lines.append("## Триггер шума")
    lines.append("")
    if cmp["noise_trigger"]:
        for p in cmp["noise_trigger"]:
            lines.append(p)
    else:
        lines.append("нет")
    lines.append("")

    return "\n".join(lines)


# =================================================================== make_compare (disk-aware)
# ===================================================================


def make_compare(
    batch_dir,
    base_dir=None,
    *,
    batch_type: str,
) -> tuple[dict | None, str]:
    """Читает grade.md фронт-матеры, применяет select_representatives,
    вызывает compare_batches и render_compare_md.

    Args:
        batch_dir: корневой каталог текущего батча.
        base_dir: корневой каталог базового батча или None.
        batch_type: 'smoke' | 'full' | 'targeted'.

    Returns:
        (cmp_dict | None, markdown_str).
        Markdown всегда записывается в <batch_dir>/compare.md.
    """
    cur_fms = _gather_grade_fms(batch_dir)
    base_fms = _gather_grade_fms(base_dir) if base_dir else []

    cur_repr = select_representatives(cur_fms)
    base_repr = select_representatives(base_fms) if base_fms else []

    cmp_dict: dict | None = None
    if base_repr:
        cmp_dict = compare_batches(cur_repr, base_repr, batch_type=batch_type)

    md_text = render_compare_md(
        cmp_dict, cur_info=_mk_info(batch_dir), base_info=_mk_info(base_dir),
    )

    Path(batch_dir).joinpath("compare.md").write_text(md_text, encoding="utf-8")

    return (cmp_dict, md_text)


def _gather_grade_fms(root_path) -> list[dict]:
    """Найти все grade.md рекурсивно, собрать фронт-матеры списком."""
    root = Path(root_path)
    results: list[dict] = []
    for gm in sorted(root.rglob("grade.md")):
        try:
            fm = _parse_fm_from_file(gm)
            results.append(fm)
        except Exception:
            pass
    return results


def _mk_info(dir_path):
    """Извлечь version/date из meta.json."""
    if dir_path is None:
        return {}
    root = Path(dir_path)
    mj = root / "meta.json"
    if mj.exists():
        try:
            d = json.loads(mj.read_text())
            return {"version": d.get("version", "?"), "date": d.get("date", "?")}
        except Exception:
            pass
    name = root.name
    if "--" in name:
        parts = name.split("--")
        return {"version": parts[0], "date": parts[1] if len(parts) > 1 else "?"}
    return {"version": name, "date": "?"}
