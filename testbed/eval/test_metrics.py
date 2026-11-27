"""Тесты для metrics.py — нормировка M и вердикт прогона (§5.3–§5.4).

TDD: тесты написаны до реализации. Чистая математика, без I/O и LLM.
Комментируй на русском, идентификаторы — ASCII.
"""

import math
import pytest

from eval.metrics import compute_M, compute_verdict


def _eq(a, b):
    """Проверить равенство float через math.isclose(rel_tol=1e-9). Бросает AssertionError при несовпадении."""
    assert math.isclose(a, b, rel_tol=1e-9), f"{a} != {b}"


# ============================================================
# Базовые параметры «хорошего» прогона для конвейера
# ============================================================

def _args(**overrides: object) -> dict:
    """Построить аргументы для compute_verdict из defaults + override."""
    base = dict(
        A1=True, A3=True, P_run=0, I=1,
        T=1.0, T_na=False, M=1.0, M_available=True,
        drift_count=0,
        critical=0, major=0, minor=0,
    )
    base.update(overrides)
    return base


# ============================================================
# compute_M  (§5.3)
# ============================================================

class TestComputeM:
    """Нормировка метрики M."""

    def test_pen_zero_M_unity(self):
        """pen=0 (0 крит, 0 макр, 0 минор) → M=1.0."""
        _eq(compute_M(W=0, critical=0, major=0, minor=0), 1.0)
        _eq(compute_M(W=500, critical=0, major=0, minor=0), 1.0)

    def test_one_major_W_500(self):
        """1 major при W=500 (W_eff=1000): pen=10, P_eff=10, M=0.90."""
        _eq(compute_M(W=500, critical=0, major=1, minor=0), 0.90)

    def test_one_critical_W_500(self):
        """1 critical при W=500: pen=25, P_eff=25, M=0.75."""
        _eq(compute_M(W=500, critical=1, major=0, minor=0), 0.75)

    def test_two_critical_M_zero(self):
        """2 critical → принудительный ноль (доп. правило)."""
        assert compute_M(W=500, critical=2, major=0, minor=0) == 0.0
        # даже с майорами
        assert compute_M(W=500, critical=2, major=1, minor=0) == 0.0

    def test_long_document_one_major(self):
        """W=5000, 1 major: W_eff=5000, pen=10, P_eff=2, M=0.98."""
        _eq(compute_M(W=5000, critical=0, major=1, minor=0), 0.98)

    def test_long_document_one_minor(self):
        """W=5000, 1 minor: pen=3, P_eff=0.6, M=0.994."""
        _eq(compute_M(W=5000, critical=0, major=0, minor=1), 0.994)

    def test_clamp_at_zero(self):
        """При очень большом pen: max(0, ...) обеспечивает ноль."""
        # 10 critical → pen=250, P_eff=250 при W=1000 → M=max(0,-150)=0
        assert compute_M(W=1000, critical=10, major=0, minor=0) == 0.0

    def test_majorminor_combo(self):
        """2 major + 5 minor при W=5000: pen=20+15=35, P_eff=0.7, M=0.93."""
        _eq(compute_M(W=5000, critical=0, major=2, minor=5), 0.93)


# ============================================================
# compute_verdict  (§5.4)
# ============================================================

class TestVerdictBasic:
    """Базовые сценарии §5.4 (контрольные примеры)."""

    def test_one_critical_fail(self):
        """1 critical → FAIL, fail_reason='critical'."""
        m = compute_M(500, 1, 0, 0)  # M=0.75
        r = compute_verdict(**_args(M=m, critical=1))
        assert r["verdict"] == "FAIL"
        assert r["fail_reason"] == "critical"
        assert r["QI_agg"] == 0.0

    def test_one_major_weak(self):
        """1 major → WEAK (QI_diag=0.90 но major!=0)."""
        m = compute_M(500, 0, 1, 0)  # M=0.90
        r = compute_verdict(**_args(M=m, major=1))
        assert r["valid"] is True
        assert r["verdict"] == "WEAK"
        assert r["fail_reason"] is None
        _eq(r["QI_diag"], 0.90)
        _eq(r["QI_agg"], 0.90)

    def test_zero_errors_pass(self):
        """0 ошибок, T=1, drift=0 → QI_diag=1.0 → PASS."""
        r = compute_verdict(**_args())
        assert r["verdict"] == "PASS"
        assert r["fail_reason"] is None
        _eq(r["QI_diag"], 1.0)
        _eq(r["QI_agg"], 1.0)
        assert r["D_drift"] == 1.0

    def test_T_0_95_one_minor_drift_1(self):
        """T=0.95, 1 minor, drift=1: D_drift=0.95, QI_diag≈0.876 → WEAK."""
        m = compute_M(500, 0, 0, 1)  # M=0.994
        d_drift = 0.95
        qi = 0.95 * m * d_drift
        r = compute_verdict(**_args(M=m, minor=1, T=0.95, drift_count=1))
        assert r["valid"] is True
        assert r["D_drift"] == d_drift
        _eq(r["QI_diag"], qi)
        # Qi >= 0.75 но < 0.90 или >major
        assert r["verdict"] == "WEAK"
        assert r["fail_reason"] is None

    def test_P_run_1_fail(self):
        """P_run=1 при QI_diag=0.95 → FAIL, reason='process', QI_agg=0."""
        m = compute_M(500, 0, 1, 0)  # M=0.90
        r = compute_verdict(**_args(M=m, P_run=1, major=1))
        assert r["verdict"] == "FAIL"
        assert r["fail_reason"] == "process"
        assert r["QI_agg"] == 0.0
        assert r["valid"] is False


class TestVerdictGates:
    """Каждый гейт-провал даёт свой fail_reason."""

    def test_A1_false_artifacts(self):
        """A1=False → fail_reason='artifacts'."""
        r = compute_verdict(**_args(A1=False))
        assert r["verdict"] == "FAIL"
        assert r["fail_reason"] == "artifacts"
        assert r["valid"] is False

    def test_A3_false_source(self):
        """A3=False → fail_reason='source'."""
        r = compute_verdict(**_args(A3=False))
        assert r["verdict"] == "FAIL"
        assert r["fail_reason"] == "source"
        assert r["valid"] is False

    def test_I_zero_invariants(self):
        """I=0 → fail_reason='invariants'."""
        r = compute_verdict(**_args(I=0))
        assert r["verdict"] == "FAIL"
        assert r["fail_reason"] == "invariants"
        assert r["valid"] is False

    def test_priority_A1_and_I(self):
        """A1=False и I=0 одновременно → приоритет 'artifacts'."""
        r = compute_verdict(**_args(A1=False, I=0))
        assert r["fail_reason"] == "artifacts"
        assert r["valid"] is False


class TestVerdictJudgeUnresolved:
    """M_available=False при проходных гейтах."""

    def test_no_judge(self):
        """Все гейты OK, M_available=False → FAIL 'judge_unresolved'."""
        r = compute_verdict(**_args(M_available=False))
        assert r["verdict"] == "FAIL"
        assert r["fail_reason"] == "judge_unresolved"
        assert r["valid"] is True  # гейты прошли
        assert r["QI_diag"] == 0.0
        assert r["QI_agg"] == 0.0


class TestVerdictBoundaries:
    """Границы порогов QI_diag: 0.90→PASS, 0.75→WEAK, 0.74→FAIL 'qi'."""

    def test_qi_0_90_major_zero_pass(self):
        """Ровно 0.90 и major=0 → PASS."""
        r = compute_verdict(**_args(M=0.90))
        assert r["verdict"] == "PASS"
        _eq(r["QI_diag"], 0.90)

    def test_qi_0_75_weak(self):
        """0.75 → WEAK (>=0.75)."""
        r = compute_verdict(**_args(M=0.75))
        assert r["verdict"] == "WEAK"
        assert r["fail_reason"] is None
        _eq(r["QI_diag"], 0.75)
        _eq(r["QI_agg"], 0.75)

    def test_qi_0_74_fail_qi(self):
        """0.74 → FAIL 'qi' (<0.75)."""
        r = compute_verdict(**_args(M=0.74))
        assert r["verdict"] == "FAIL"
        assert r["fail_reason"] == "qi"
        assert r["QI_agg"] == 0.0
        _eq(r["QI_diag"], 0.74)

    def test_boundary_with_drift(self):
        """Проверка граничных значений при не-единичном D_drift."""
        m_val = compute_M(1000, 0, 0, 0)  # M=1.0
        d = 1.0 - 0.05 * 2  # drift_count=2 → D=0.9
        qi_check = 1.0 * m_val * d
        r2 = compute_verdict(**_args(M=m_val, drift_count=2))
        _eq(r2["D_drift"], 0.9)
        _eq(r2["QI_diag"], qi_check)


class TestVerdictTNana:
    """T_na: термин в области нет → T=1 для расчёта."""

    def test_T_na_true_replaces_zero(self):
        """T=0, T_na=True → в формуле используем T=1."""
        r = compute_verdict(**_args(M=1.0, T=0, T_na=True))
        # При T_na=True & T=0: effective_T=1
        _eq(r["QI_diag"], 1.0)
        assert r["verdict"] == "PASS"

    def test_T_na_true_replaces_none(self):
        """T=None, T_na=True → effective_T=1."""
        r = compute_verdict(**_args(M=0.90, T=None, T_na=True))
        _eq(r["QI_diag"], 0.90)
        assert r["verdict"] == "PASS"

    def test_T_na_false_preserves_T(self):
        """T_na=False → T передаётся как есть."""
        r = compute_verdict(**_args(M=1.0, T=0.8, T_na=False))
        _eq(r["QI_diag"], 0.8)
        assert r["verdict"] == "WEAK"

    def test_T_na_false_with_zero_T(self):
        """T=0, T_na=False → QI_diag=0 → FAIL 'qi'."""
        r = compute_verdict(**_args(M=1.0, T=0, T_na=False))
        _eq(r["QI_diag"], 0.0)
        assert r["verdict"] == "FAIL"
        assert r["fail_reason"] == "qi"


class TestVerdictFailReasonNoneForPass:
    """Для PASS и WEAK fail_reason должен быть None."""

    def test_pass_no_fail_reason(self):
        r = compute_verdict(**_args())
        assert r["verdict"] == "PASS"
        assert r["fail_reason"] is None

    def test_weak_no_fail_reason(self):
        m = compute_M(500, 0, 1, 0)  # M=0.90
        r = compute_verdict(**_args(M=m, major=1))
        assert r["verdict"] == "WEAK"
        assert r["fail_reason"] is None


class TestVerdictMultipleGateFails:
    """Несколько гейтов провалились — берётся первый по приоритету."""

    def test_all_gates_fail(self):
        """A1=False, A3=False, P_run=1, I=0 → 'artifacts'."""
        r = compute_verdict(**_args(A1=False, A3=False, P_run=1, I=0))
        assert r["fail_reason"] == "artifacts"
        assert r["valid"] is False

    def test_source_process_and_invariants(self):
        """A3=False, P_run=1, I=0 → 'source' (artifacts ok)."""
        r = compute_verdict(**_args(A3=False, P_run=1, I=0))
        assert r["fail_reason"] == "source"
        assert r["valid"] is False

    def test_process_and_invariants(self):
        """P_run=1, I=0, остальные true → 'process'."""
        r = compute_verdict(**_args(P_run=1, I=0))
        assert r["fail_reason"] == "process"
        assert r["valid"] is False


class TestVerdictFailReasonsList:
    """Список fail_reasons: все применимые причины, без маскировки (план п.7)."""

    def test_single_gate_reasons_list(self):
        """Один провал гейта → список из одной причины."""
        r = compute_verdict(**_args(I=0))
        assert r["fail_reasons"] == ["invariants"]

    def test_gates_ordered_by_priority(self):
        """Все гейты провалились → список в порядке приоритета."""
        r = compute_verdict(**_args(A1=False, A3=False, P_run=1, I=0))
        assert r["fail_reasons"] == ["artifacts", "source", "process", "invariants"]

    def test_invariants_plus_judge_unresolved(self):
        """I=0 и M недоступен: обе причины, первая — invariants (кейс en2ru)."""
        r = compute_verdict(**_args(I=0, M_available=False))
        assert r["fail_reasons"] == ["invariants", "judge_unresolved"]
        assert r["fail_reason"] == "invariants"

    def test_judge_unresolved_plus_critical(self):
        """M недоступен + critical ≥ 1: обе причины (judge раньше по приоритету)."""
        m = compute_M(500, 1, 0, 0)
        r = compute_verdict(**_args(M=m, critical=1, M_available=False))
        assert r["fail_reasons"] == ["judge_unresolved", "critical"]

    def test_critical_not_masked_by_gate(self):
        """Гейт I + critical: критическая ошибка судьи видна в списке."""
        m = compute_M(500, 2, 0, 0)
        r = compute_verdict(**_args(M=m, critical=2, I=0))
        assert r["fail_reasons"] == ["invariants", "critical"]

    def test_no_qi_reason_when_qi_uncomputable(self):
        """При непроходимых гейтах 'qi' не добавляется (QI_diag не вычислим)."""
        r = compute_verdict(**_args(I=0))  # QI_diag принудительно 0
        assert "qi" not in r["fail_reasons"]

    def test_no_qi_reason_when_major_blocks_pass(self):
        """QI в зоне WEAK: списка причин нет, вердикт WEAK."""
        m = compute_M(500, 0, 1, 0)
        r = compute_verdict(**_args(M=m, major=1))
        assert r["fail_reasons"] == []
        assert r["verdict"] == "WEAK"

    def test_qi_reason_when_low_quality(self):
        """QI < 0.75 при проходных гейтах → ['qi']."""
        r = compute_verdict(**_args(M=0.74))
        assert r["fail_reasons"] == ["qi"]
        assert r["fail_reason"] == "qi"

    def test_fail_reason_equals_first(self):
        """Скаляр fail_reason всегда = первая причина списка (или None)."""
        for kwargs in ({}, {"I": 0}, {"A1": False, "critical": 1}, {"M": 0.5}):
            r = compute_verdict(**_args(**kwargs))
            expected = r["fail_reasons"][0] if r["fail_reasons"] else None
            assert r["fail_reason"] == expected
