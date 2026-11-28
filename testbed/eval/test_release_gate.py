# -*- coding: utf-8 -*-
"""Тесты предварительного gate выпуска (§7) — testbed/eval/release_gate.py."""

from __future__ import annotations

from testbed.eval.release_gate import DEFAULT_GATE, mean_b, release_gate


def _fm(pair, *, verdict="PASS", b_score="12/12", b_na=False,
        direction="ru2en", glossary=True, repeat=1, QI_agg=0.95):
    return {
        "run_id": f"{pair}--{direction}--{'gloss' if glossary else 'nogloss'}",
        "pair": pair,
        "direction": direction,
        "glossary": glossary,
        "repeat": repeat,
        "QI_agg": QI_agg,
        "verdict": verdict,
        "blocks": {
            "A": {"score": "6/6"},
            "B": ({"B_na": True, "score": None} if b_na
                  else {"B1": 3, "B2": 3, "B3": 3, "B4": 3, "score": b_score, "B_na": False}),
            "C": {"k": 1, "n": 1, "score": "1/1", "C_na": False, "low_n": False},
        },
    }


def _cmp(no_regression=True):
    if no_regression:
        return {"signals": [{"name": "A", "tripped": False, "kind": "info"}],
                "regressions": []}
    return {"signals": [], "regressions": [{"run_id": "x", "delta": -0.1}]}


# ──────────────────── mean_b ────────────────────

class TestMeanB:
    def test_mean_over_referenced(self):
        reps = [_fm("p1", b_score="12/12"), _fm("p2", b_score="8/12")]
        assert mean_b(reps) == 10.0

    def test_excludes_no_reference(self):
        reps = [_fm("p1", b_score="12/12"), _fm("p2", b_na=True)]
        assert mean_b(reps) == 12.0

    def test_none_when_all_na(self):
        reps = [_fm("p1", b_na=True), _fm("p2", b_na=True)]
        assert mean_b(reps) is None

    def test_empty(self):
        assert mean_b([]) is None


# ──────────────────── release_gate happy path ────────────────────

class TestReleaseGatePass:
    def setup_method(self):
        self.reps = [_fm("p1", b_score="10/12"), _fm("p2", b_score="9/12")]
        self.res = release_gate(
            self.reps, batch_type="full", batch_closed=True,
            batch_valid=True, compare_result=_cmp(True),
        )

    def test_ok(self):
        assert self.res["release_ok"] is True
        assert self.res["blockers"] == []

    def test_mean_B(self):
        assert self.res["mean_B"] == 9.5

    def test_fail_share_zero(self):
        assert self.res["fail_share"] == 0.0


# ──────────────────── блокеры ────────────────────

class TestReleaseGateBlockers:
    def _gate(self, **kw):
        args = dict(batch_type="full", batch_closed=True, batch_valid=True,
                    compare_result=_cmp(True))
        args.update(kw)
        return release_gate(args.pop("reps"), **args)

    def test_smoke_not_release(self):
        r = self._gate(reps=[_fm("p1")], batch_type="smoke")
        assert r["release_ok"] is False
        assert any("full" in b for b in r["blockers"])

    def test_not_closed(self):
        r = self._gate(reps=[_fm("p1")], batch_closed=False)
        assert r["release_ok"] is False
        assert any("закрыт" in b for b in r["blockers"])

    def test_batch_invalid(self):
        r = self._gate(reps=[_fm("p1")], batch_valid=False)
        assert r["release_ok"] is False
        assert any("batch_valid" in b for b in r["blockers"])

    def test_fail_present(self):
        r = self._gate(reps=[_fm("p1"), _fm("p2", verdict="FAIL")])
        assert r["release_ok"] is False
        assert any("FAIL" in b for b in r["blockers"])

    def test_regression_blocks(self):
        r = self._gate(reps=[_fm("p1")], compare_result=_cmp(False))
        assert r["release_ok"] is False
        assert any("регресс" in b for b in r["blockers"])

    def test_low_mean_B_blocks(self):
        r = self._gate(reps=[_fm("p1", b_score="4/12")])
        assert r["release_ok"] is False
        assert any("средний B" in b for b in r["blockers"])

    def test_no_reference_b_blocks(self):
        """B недоступен (все пары без эталона) → gate не проходит (§7: ≥8 на парах с эталоном)."""
        r = self._gate(reps=[_fm("p1", b_na=True)])
        assert r["release_ok"] is False
        assert any("B недоступен" in b for b in r["blockers"])


# ──────────────────── edge cases ────────────────────

class TestReleaseGateEdge:
    def test_no_base_compare_passes(self):
        """Нет базы сравнения (cmp=None) → регрессий нет → gate не блокируется регрессом."""
        r = release_gate([_fm("p1", b_score="12/12")],
                         batch_type="full", batch_closed=True,
                         batch_valid=True, compare_result=None)
        assert r["release_ok"] is True

    def test_info_signal_not_regression(self):
        """Сигнал kind='info' с tripped не считается регрессом."""
        cmp = {"signals": [{"name": "ΔQI_deg", "tripped": True, "kind": "info"}],
               "regressions": []}
        r = release_gate([_fm("p1", b_score="12/12")],
                         batch_type="full", batch_closed=True,
                         batch_valid=True, compare_result=cmp)
        assert r["release_ok"] is True

    def test_reps_deduplicated(self):
        """Повторные прогоны одной группы → один представитель, fail_share корректен."""
        reps = [
            _fm("p1", repeat=1, QI_agg=0.9),
            _fm("p1", repeat=2, QI_agg=0.8),
            _fm("p1", repeat=3, QI_agg=0.95),
        ]
        r = release_gate(reps, batch_type="full", batch_closed=True,
                         batch_valid=True, compare_result=_cmp(True))
        assert r["n_representatives"] == 1

    def test_threshold_override(self):
        """Перекрытие порога B."""
        r = release_gate([_fm("p1", b_score="6/12")],
                         batch_type="full", batch_closed=True,
                         batch_valid=True, compare_result=_cmp(True),
                         thresholds={"b_min_mean": 5.0})
        assert r["release_ok"] is True

    def test_default_gate_constants(self):
        assert DEFAULT_GATE["b_min_mean"] == 8.0
        assert DEFAULT_GATE["fail_share_max"] == 0.0
