# -*- coding: utf-8 -*-
"""Калибровка метрики QI (§9 SPECIFICATION, квартальный аудит data-team).

Процедура (§9): «ROC на ≥ 50 прогонах, размеченных lead QA; пороги 0.90/0.75,
веса 25/10/3, вес дрейфа 0.05, нормировка». Веса/нормировка реализованы в
`metrics.compute_M`/`compute_verdict`; здесь — ROC-оценка того, насколько
`QI_diag` разделяет прогоны по lead-QA-приемлемости, и операционная проверка
порогов PASS (0.90) и WEAK (0.75).

До 50 меток пороги считаются предварительными (`preliminary: true`) — это
согласно §9, а не сигнал ошибки.

Чистая функция: работает со списками чисел, без I/O и LLM. Вызывающий
(data-team-скрипт) собирает пары (QI_diag, lead_qa_acceptable) из
размеченных прогонов.
"""

from __future__ import annotations

from typing import Any

# Калибруемые пороги спеки (§5.4/§7).
PASS_THRESHOLD = 0.90   # PASS: QI_diag ≥ 0.90 (и major == 0 — см. metrics)
WEAK_THRESHOLD = 0.75   # WEAK-граница: ниже 0.75 → fail_reason 'qi'
MIN_LABELS = 50         # ниже — пороги предварительные (§9)


def _mean(vals: list[float]) -> float | None:
    if not vals:
        return None
    return sum(vals) / len(vals)


def auc_trapezoid(fpr: list[float], tpr: list[float]) -> float:
    """Площадь под ROC-кривой методом трапеций.

    Точки должны быть упорядочены по возрастанию fpr. Возвращает AUC ∈ [0,1].
    """
    if len(fpr) != len(tpr) or len(fpr) < 2:
        return 0.0
    area = 0.0
    for i in range(1, len(fpr)):
        dx = fpr[i] - fpr[i - 1]
        area += dx * (tpr[i] + tpr[i - 1]) / 2.0
    return round(area, 6)


def roc_curve(scores: list[float], labels: list[int]) -> list[dict]:
    """ROC-точки по всевозможным порогам на QI_diag (скор выше → «приемлемо»).

    Args:
        scores: значения QI_diag (чем выше, тем лучше).
        labels: lead-QA-метки 1 (приемлемо) / 0 (неприемлемо), попарно со scores.

    Returns:
        Список точек {'threshold', 'fpr', 'tpr', 'tp', 'fp', 'fn', 'tn'},
        отсортированный по убыванию порога. Порог классифицирует прогон как
        «приемлемый», если score ≥ threshold.
    """
    if len(scores) != len(labels):
        raise ValueError("scores and labels must have equal length")
    pos = sum(1 for x in labels if x == 1)
    neg = len(labels) - pos

    # Уникальные пороги — сами значения скоров (+1 над максимумом и -1 ниже минимума).
    thresholds = sorted(set(scores), reverse=True)

    points: list[dict] = []
    for th in thresholds:
        tp = sum(1 for s, y in zip(scores, labels) if s >= th and y == 1)
        fp = sum(1 for s, y in zip(scores, labels) if s >= th and y == 0)
        fn = pos - tp
        tn = neg - fp
        fpr = (fp / neg) if neg else 0.0
        tpr = (tp / pos) if pos else 0.0
        points.append({
            "threshold": round(th, 6),
            "fpr": round(fpr, 6),
            "tpr": round(tpr, 6),
            "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        })
    return points


def _auc_from_points(points: list[dict]) -> float:
    """AUC по ROC-точкам (независимо от порядка — сортируем по fpr)."""
    pts = sorted(points, key=lambda p: p["fpr"])
    return auc_trapezoid([p["fpr"] for p in pts], [p["tpr"] for p in pts])


def recommended_threshold(points: list[dict]) -> float | None:
    """Рекомендованный порог — по максимуму Youden's J (tpr − fpr).

    Используется data-team как ориентир при пересмотре 0.90/0.75. None если
    точек нет.
    """
    if not points:
        return None
    best = max(points, key=lambda p: p["tpr"] - p["fpr"])
    return best["threshold"]


def operating_point(scores: list[float], labels: list[int], threshold: float) -> dict:
    """Операционная точка для конкретного порога (PASS/WEAK).

    «Прогноз приемлемо» ⇔ score ≥ threshold. Возвращает confusion-матрицу и
    precision/recall, а также «false release» — долю lead-QA-неприемлемых
    прогонов, ошибочно помеченных приемлемыми (главный риск выпуска).
    """
    if len(scores) != len(labels):
        raise ValueError("scores and labels must have equal length")
    pos = sum(1 for x in labels if x == 1)
    neg = len(labels) - pos
    tp = sum(1 for s, y in zip(scores, labels) if s >= threshold and y == 1)
    fp = sum(1 for s, y in zip(scores, labels) if s >= threshold and y == 0)
    fn = pos - tp
    tn = neg - fp
    precision = (tp / (tp + fp)) if (tp + fp) else 1.0
    recall = (tp / pos) if pos else 0.0
    false_release_rate = (fp / neg) if neg else 0.0
    return {
        "threshold": round(threshold, 4),
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "false_release_rate": round(false_release_rate, 4),
    }


def calibrate_qi(
    labeled_runs: list[dict],
    *,
    pass_threshold: float = PASS_THRESHOLD,
    weak_threshold: float = WEAK_THRESHOLD,
    min_labels: int = MIN_LABELS,
) -> dict:
    """Полная процедура калибровки QI (§9).

    Args:
        labeled_runs: список прогонов, размеченных lead QA. Каждый элемент —
            dict как минимум с полями:
              'QI_diag' (float) — оцениваемый скор;
              'acceptable' (bool) — вердикт lead QA (приемлем ли перевод).
        pass_threshold / weak_threshold: текущие пороги спеки для операционной
            проверки (калибруемы).
        min_labels: порог «достаточности» разметки (§9 = 50).

    Returns:
        dict:
          n / n_positive / n_negative — объём выборки;
          preliminary — True если меток меньше min_labels (пороги предварительные);
          auc — AUC по ROC на QI_diag;
          roc — точки ROC;
          recommended_pass_threshold — ориентир по Youden's J;
          operating_points — {'pass': ..., 'weak': ...} операционные точки;
          warnings — список замечаний (низкая AUC, высокий false release и т.п.).
    """
    scores: list[float] = []
    labels: list[int] = []
    for r in labeled_runs:
        qi = r.get("QI_diag")
        acc = r.get("acceptable")
        if qi is None or acc is None:
            continue
        scores.append(float(qi))
        labels.append(1 if acc else 0)

    n = len(scores)
    n_pos = sum(labels)
    n_neg = n - n_pos
    preliminary = n < min_labels

    points = roc_curve(scores, labels) if n else []
    auc = _auc_from_points(points) if points else 0.0
    rec = recommended_threshold(points)

    op_pass = operating_point(scores, labels, pass_threshold) if n else None
    op_weak = operating_point(scores, labels, weak_threshold) if n else None

    warnings: list[str] = []
    if n == 0:
        warnings.append("нет ни одной размеченной пары — калибровка невозможна")
    if preliminary:
        warnings.append(
            f"меток {n} < {min_labels} — пороги предварительные (§9)"
        )
    if n and n_pos == 0:
        warnings.append("нет положительных меток — ROC вырожден")
    if n and n_neg == 0:
        warnings.append("нет отрицательных меток — ROC вырожден")
    if n and auc < 0.5:
        warnings.append(f"AUC={auc:.3f} < 0.5 — QI_diag не разделяет классы")
    if op_pass and op_pass["false_release_rate"] > 0.05:
        warnings.append(
            f"порог PASS {pass_threshold}: false release "
            f"{op_pass['false_release_rate']:.3f} > 0.05 — выпуск неприемлемых"
        )

    return {
        "n": n,
        "n_positive": n_pos,
        "n_negative": n_neg,
        "preliminary": preliminary,
        "auc": auc,
        "roc": points,
        "recommended_pass_threshold": rec,
        "operating_points": {"pass": op_pass, "weak": op_weak},
        "warnings": warnings,
    }
