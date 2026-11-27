"""Математика итоговой метрики и вердикта прогона (SPECIFICATION §5.3–§5.4).

Чистые вычисления по переданным параметрам — без I/O и LLM.
"""


def compute_M(W: int, critical: int, major: int, minor: int) -> float:
    """Нормировка метрики M (§5.3).

    Формула:
        W_eff  = max(W, 1000)
        pen    = 25·critical + 10·major + 3·minor
        P_eff  = pen · 1000 / W_eff
        M      = max(0 − P_eff) / 100
        если critical >= 2 → M = 0

    Args:
        W: число слов прозы оригинала.
        critical: число ЗАРЕЗОВАННЫХ критических ошибок судьи.
        major: число ЗАРЕЗОВАННЫХ крупных ошибок.
        minor: число ЗАРЕЗОВАННЫХ мелких ошибок.

    Returns:
        Нормированная метрика M ∈ [0, 1].
    """
    W_eff = max(W, 1000)
    pen = 25 * critical + 10 * major + 3 * minor
    P_eff = pen * 1000 / W_eff
    M_val = max(0.0, 100.0 - P_eff) / 100.0

    # доп. правило: 2+ критических → ноль
    if critical >= 2:
        M_val = 0.0

    return M_val


def compute_verdict(*, A1: bool, A3: bool, P_run: int, I: int,
                    T: float | None, T_na: bool, M: float,
                    M_available: bool, drift_count: int,
                    critical: int, major: int, minor: int) -> dict:
    """Итог прогона и вердикт (§5.4).

    Args:
        A1: артефакты проверены (true → гейт пройден).
        A3: источник проверен.
        P_run: количество нерезолвленных process-ошибок.
        I: инвариант запустимости (должен быть 1).
        T: доля терминов с переводом (∈[0,1]).
        T_na: если истинно — термин в области нет;
              тогда при расчёте QI_diag подставляется T=1.
        M: нормированная метрика из compute_M.
        M_available: есть ли результатjudge (M посчитано).
        drift_count: число drift-отклонений.
        critical, major, minor: числа ЗАРЕЗОВАННЫХ ошибок судьи.

    Returns:
        Dict со всеми полями front-matter grade.md, включая `fail_reasons` —
        список ВСЕХ применимых причин отказа в порядке приоритета
        (SPEC §5.4, ред. 1.4). `fail_reason` — первая по приоритету причина
        (скаляр, совместимость с ред. 1.3); при пустом списке — None.
    """
    # --- D_drift ---
    D_drift = max(0.0, 1.0 - 0.05 * drift_count)

    # --- эффективный T для QI_diag ---
    # Если T_na=True, то терминов в области нет → используем T=1,
    # даже если передан 0 или None (подмена семантики вызывающим).
    effective_T: float
    if T_na and (T is None or T == 0):
        effective_T = 1.0
    else:
        effective_T = T if T is not None else 0.0

    # --- гейт валидности ---
    valid = A1 and A3 and (P_run == 0) and (I == 1)

    # --- QI_diag ---
    if A1 and I == 1 and M_available:
        QI_diag = effective_T * M * D_drift
    else:
        QI_diag = 0.0

    # --- вердикт ---
    # SPEC §5.4 (ред. 1.4): собираем ВСЕ применимые причины, а не первую.
    # Скаляр fail_reason = первая по приоритету (совместимость с ред. 1.3).
    fail_reasons: list[str] = []

    # Гейты валидности: artifacts > source > process > invariants
    if not A1:
        fail_reasons.append("artifacts")
    if not A3:
        fail_reasons.append("source")
    if P_run > 0:
        fail_reasons.append("process")
    if I != 1:
        fail_reasons.append("invariants")

    # Неразрешённость судьи и critical больше не маскируются провалом гейтов:
    # починка гейта I не должна обнажать скрытые дефекты внезапно.
    if not M_available:
        fail_reasons.append("judge_unresolved")
    if critical >= 1:
        fail_reasons.append("critical")

    # Низкое качество — только когда QI_diag реально вычислим
    # (иначе его нуль уже объяснен причинами выше).
    qi_computable = A1 and I == 1 and M_available
    if qi_computable and QI_diag < 0.75:
        fail_reasons.append("qi")

    if fail_reasons:
        verdict = "FAIL"
        fail_reason = fail_reasons[0]
    else:
        # Проходные гейты — смотрим на качество
        if QI_diag >= 0.90 and major == 0:
            verdict = "PASS"
        else:
            verdict = "WEAK"
        fail_reason = None

    # --- QI_agg ---
    QI_agg = 0.0 if verdict == "FAIL" else QI_diag

    return {
        "valid": valid,
        "fail_reason": fail_reason,
        "fail_reasons": fail_reasons,
        "D_drift": round(D_drift, 6),
        "M_available": M_available,
        "QI_diag": round(QI_diag, 6),
        "QI_agg": round(QI_agg, 6),
        "verdict": verdict,
    }
