# -*- coding: utf-8 -*-
"""Предварительный gate выпуска (§7 SPECIFICATION, отдельно от вердикта PASS).

Решение о выпуске принимает lead QA по `summary.md` + `compare.md`; вердикт
прогона сам по себе выпуск не означает. Этот модуль — чистая функция-помощник:
он НЕ решает за lead QA, а сводит формальные критерии предварительного gate в
единый отчёт (что можно приложить к summary/compare при решении).

Критерии предварительного gate (спека §7, калибруемые):

  - batch_type == 'full' (решение о выпуске — только для полного batch);
  - batch закрыт (`closed`);
  - `batch_valid: true` (необходим, но недостаточен);
  - FAIL-доля представителей == 0;
  - нет сигналов регресса (по результату `compare_runs.compare_batches`);
  - средний B ≥ 8/12 на парах с эталоном (прогоны с `B_na` исключаются).

Пороги и константы вынесены в `DEFAULT_GATE` — они калибруемы (§7/§9), их
изменение согласуется отдельно.
"""

from __future__ import annotations

from typing import Any

from testbed.eval.batch import select_representatives

# Калибруемые константы предварительного gate (§7).
DEFAULT_GATE: dict[str, Any] = {
    "b_min_mean": 8.0,          # средний B ≥ 8/12 на парах с эталоном
    "b_max_total": 12.0,        # шкала B
    "fail_share_max": 0.0,      # FAIL-доля представителей == 0
}


def _parse_score(score_str, max_val: int) -> float | None:
    """'10/12' → 10.0; None/некорректный/не тот знаменатель → None."""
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


def _mean(vals: list[float]) -> float | None:
    if not vals:
        return None
    return sum(vals) / len(vals)


def mean_b(reps: list[dict]) -> float | None:
    """Средний B (в баллах 0..12) на парах С эталоном.

    Прогоны без эталона (`blocks.B.B_na is True`) исключаются — gate считается
    «на парах с эталоном». Если пригодных прогонов нет → None (B недоступен).
    """
    scores: list[float] = []
    for fm in reps:
        block_b = (fm.get("blocks") or {}).get("B") or {}
        if block_b.get("B_na") is True:
            continue
        val = _parse_score(block_b.get("score"), 12)
        if val is None:
            continue
        scores.append(val)
    return _mean(scores)


def _has_regression(cmp_result: dict | None) -> bool:
    """Есть ли сигналы регресса в результате сравнения batch'ей.

    Регрессом считаются: непустой список регрессий (`regressions`) и любой
    «боевой» сигнал (`signals` с `tripped` и `kind != 'info'`). Сигналы-инфо
    (`kind == 'info'`) регрессом не считаются — они фиксируются, но не блокируют
    (§7: «ΔQI_deg фиксируется; углубление — сигнал к анализу»). Отсутствие базы
    сравнения (cmp_result is None) трактуется как «регрессий не обнаружено».
    """
    if cmp_result is None:
        return False
    if cmp_result.get("regressions"):
        return True
    for sig in cmp_result.get("signals", []):
        if sig.get("tripped") and sig.get("kind") != "info":
            return True
    return False


def release_gate(
    reps: list[dict],
    *,
    batch_type: str,
    batch_closed: bool,
    batch_valid: bool,
    compare_result: dict | None = None,
    thresholds: dict | None = None,
) -> dict:
    """Свести критерии предварительного gate (§7) в отчёт.

    Args:
        reps: front matter'ы прогонов-представителей (уже можно передать
              все прогоны — внутри применится `select_representatives`).
        batch_type: 'smoke' | 'full' | 'targeted'.
        batch_closed: закрыт ли batch (хеш + строка INDEX проставлены).
        batch_valid: значение `batch_valid` из meta.json.
        compare_result: результат `compare_runs.compare_batches` или None
                        (нет базы).
        thresholds: опциональное перекрытие констант `DEFAULT_GATE`.

    Returns:
        dict:
          release_ok   — bool, пройдены ли ВСЕ критерии gate;
          mean_B       — средний B (или None);
          fail_share   — доля FAIL среди представителей;
          checks       — список {name, ok, detail} по каждому критерию;
          blockers     — список текстовых причин непрохождения (пусто при ok).
    """
    cfg = {**DEFAULT_GATE, **(thresholds or {})}

    # Представители (гарантируем один на группу) — если передали все прогоны.
    if reps:
        reps = select_representatives(reps)

    n_runs = len(reps)

    # --- FAIL-доля ---
    fail_count = sum(1 for fm in reps if fm.get("verdict") == "FAIL")
    fail_share = (fail_count / n_runs) if n_runs else 0.0

    # --- средний B ---
    b_mean = mean_b(reps)

    # --- регрессия ---
    reg = _has_regression(compare_result)

    checks: list[dict] = []

    def _add(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    is_full = batch_type == "full"
    _add("full-batch", is_full,
         f"batch_type={batch_type!r} (нужен 'full')")

    _add("closed", batch_closed,
         "batch закрыт" if batch_closed else "batch не закрыт")

    _add("batch_valid", batch_valid,
         "batch_valid=true" if batch_valid else "batch_valid=false")

    _add("fail_share_zero", fail_share <= cfg["fail_share_max"],
         f"FAIL-доля={fail_share:.3f} (лимит ≤ {cfg['fail_share_max']})")

    _add("no_regression", not reg,
         "нет сигналов регресса" if not reg else "обнаружены сигналы регресса")

    if b_mean is None:
        _add("mean_B", False, "B недоступен (нет пар с эталоном)")
    else:
        _add("mean_B", b_mean >= cfg["b_min_mean"],
             f"средний B={b_mean:.2f}/{cfg['b_max_total']:.0f} "
             f"(порог ≥ {cfg['b_min_mean']})")

    blockers = [c["detail"] for c in checks if not c["ok"]]
    release_ok = all(c["ok"] for c in checks)

    return {
        "release_ok": release_ok,
        "mean_B": round(b_mean, 4) if b_mean is not None else None,
        "fail_share": round(fail_share, 4),
        "n_representatives": n_runs,
        "checks": checks,
        "blockers": blockers,
    }
