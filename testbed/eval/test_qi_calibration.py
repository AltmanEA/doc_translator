# -*- coding: utf-8 -*-
"""Тесты калибровки QI (§9) — testbed/eval/qi_calibration.py."""

from __future__ import annotations

import pytest

from testbed.eval.qi_calibration import (
    MIN_LABELS,
    PASS_THRESHOLD,
    WEAK_THRESHOLD,
    auc_trapezoid,
    calibrate_qi,
    operating_point,
    recommended_threshold,
    roc_curve,
)


# ──────────────────── ROC / AUC ────────────────────

class TestRoc:
    def test_perfect_separation_auc_1(self):
        scores = [0.1, 0.2, 0.8, 0.9]
        labels = [0, 0, 1, 1]
        pts = roc_curve(scores, labels)
        from testbed.eval.qi_calibration import _auc_from_points
        assert _auc_from_points(pts) == 1.0

    def test_perfect_anti_separation_auc_0(self):
        scores = [0.9, 0.8, 0.2, 0.1]
        labels = [0, 0, 1, 1]
        pts = roc_curve(scores, labels)
        from testbed.eval.qi_calibration import _auc_from_points
        assert _auc_from_points(pts) == 0.0

    def test_roc_length_mismatch_raises(self):
        with pytest.raises(ValueError):
            roc_curve([0.5, 0.6], [1])

    def test_trapezoid_simple(self):
        # линия (0,0)->(1,1): площадь 0.5
        assert auc_trapezoid([0.0, 1.0], [0.0, 1.0]) == 0.5

    def test_trapezoid_degenerate(self):
        assert auc_trapezoid([0.5], [0.5]) == 0.0


# ──────────────────── операционная точка ────────────────────

class TestOperatingPoint:
    def test_counts(self):
        scores = [0.95, 0.80, 0.70, 0.40]
        labels = [1, 1, 0, 0]
        op = operating_point(scores, labels, 0.75)
        # приёмлемо при score≥0.75: 0.95(TP), 0.80(TP); 0.70,0.40 → не приняты
        assert op["tp"] == 2
        assert op["fp"] == 0
        assert op["fn"] == 0
        assert op["tn"] == 2
        assert op["precision"] == 1.0

    def test_false_release(self):
        scores = [0.95, 0.80, 0.76, 0.40]
        labels = [1, 1, 0, 0]  # 0.76 принят порогом 0.75, но lead QA неприемлем
        op = operating_point(scores, labels, 0.75)
        assert op["fp"] == 1
        assert op["false_release_rate"] == 0.5  # 1 из 2 отрицательных

    def test_mismatch_raises(self):
        with pytest.raises(ValueError):
            operating_point([0.5], [1, 0], 0.5)


# ──────────────────── calibrate_qi ────────────────────

def _labeled(qi, acc):
    return {"QI_diag": qi, "acceptable": acc}


class TestCalibrate:
    def test_preliminary_below_min(self):
        runs = [_labeled(0.9, True), _labeled(0.5, False)]
        res = calibrate_qi(runs)
        assert res["preliminary"] is True
        assert res["n"] == 2
        assert any("предварительные" in w for w in res["warnings"])

    def test_not_preliminary_at_min(self):
        runs = [_labeled(0.95, True) for _ in range(30)] + \
               [_labeled(0.4, False) for _ in range(MIN_LABELS - 30)]
        res = calibrate_qi(runs)
        assert res["preliminary"] is False

    def test_perfect_auc(self):
        # высокие QI у положительных (i>=5), низкие у отрицательных → AUC 1.0
        runs = [_labeled(0.1 + i * 0.01, i >= 5) for i in range(10)]
        res = calibrate_qi(runs)
        assert res["auc"] == 1.0

    def test_counts(self):
        runs = [_labeled(0.9, True), _labeled(0.8, True), _labeled(0.3, False)]
        res = calibrate_qi(runs)
        assert res["n_positive"] == 2
        assert res["n_negative"] == 1

    def test_empty_runs_warns(self):
        res = calibrate_qi([])
        assert res["n"] == 0
        assert res["auc"] == 0.0
        assert any("невозможна" in w for w in res["warnings"])

    def test_skips_missing_fields(self):
        runs = [{"QI_diag": 0.9}, {"acceptable": True}, _labeled(0.5, False)]
        res = calibrate_qi(runs)
        assert res["n"] == 1

    def test_low_auc_warning(self):
        runs = [_labeled(0.9, False), _labeled(0.8, False),
                _labeled(0.1, True), _labeled(0.2, True)]
        res = calibrate_qi(runs)
        assert res["auc"] < 0.5
        assert any("не разделяет" in w for w in res["warnings"])

    def test_high_false_release_warning(self):
        # много неприемлемых проходят порог PASS 0.90
        runs = [_labeled(0.95, False), _labeled(0.92, False), _labeled(0.5, True)]
        res = calibrate_qi(runs)
        assert any("false release" in w for w in res["warnings"])

    def test_operating_points_present(self):
        runs = [_labeled(0.95, True), _labeled(0.5, False)]
        res = calibrate_qi(runs)
        assert res["operating_points"]["pass"]["threshold"] == PASS_THRESHOLD
        assert res["operating_points"]["weak"]["threshold"] == WEAK_THRESHOLD

    def test_recommended_threshold_in_range(self):
        runs = [_labeled(0.1 + i * 0.08, i >= 5) for i in range(10)]
        res = calibrate_qi(runs)
        assert 0.0 <= res["recommended_pass_threshold"] <= 1.0
