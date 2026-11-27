# -*- coding: utf-8 -*-
"""Тесты модуля report.py -- агрегация и рендер summary.md."""

from __future__ import annotations

import yaml as _yaml
from pathlib import Path
from textwrap import dedent

import pytest

from testbed.eval.report import (
    compute_aggregates,
    compute_qi_deg,
    make_summary,
    render_summary_md,
)


# ════════════════════════════════════════════════════════════
# Хелперы для построения front-matter dict'ов
# ════════════════════════════════════════════════════════════

def _default_blocks() -> dict:
    """Блоки по умолчанию (валидные)."""
    return {
        "A": {"A1": True, "A2": True, "A3": True, "A4": True, "A5": True, "A6": True, "score": "6/6"},
        "B": {"B1": 3, "B2": 3, "B3": 3, "B4": 3, "score": "12/12", "B_na": False},
        "C": {"k": 5, "n": 5, "score": "5/5", "C_na": False, "low_n": False,
              "items": [{"id": f"NM-{i}", "pass": True} for i in range(1, 6)]},
        "P_run": {"count": 0, "items": []},
    }


def _fm(**overrides) -> dict:
    """Построить корректный front-matter dict с дефолтами; overrides поверх."""
    fm: dict = {
        "spec_version": "1.3",
        "run_id": "dom/p1--ru2en--gloss",
        "pair": "dom/p1",
        "direction": "ru2en",
        "glossary": True,
        "repeat": 1,
        "batch_valid": True,
        "valid": True,
        "fail_reason": None,
        "I": 1,
        "term_precision": 1.0,
        "term_recall": 1.0,
        "term_fp_anti": 0,
        "term_fp_declared": 0,
        "T": 1.0,
        "T_na": False,
        "W": 500,
        "critical": 0,
        "major": 0,
        "minor": 0,
        "M": 1.0,
        "judge_unresolved_share": 0.0,
        "unresolved_citations": [],
        "drift_count": 0,
        "D_drift": 1.0,
        "QI_diag": 0.95,
        "QI_agg": 0.95,
        "verdict": "PASS",
        "unaccounted": [],
        "blocks": _default_blocks(),
        "citations": [],
    }
    fm.update(overrides)
    return fm


# ── короткоживущие хелперы ──

def _fm_pass(qi: float = 0.90, **extra) -> dict:
    """Валидный PASS прогон с заданным QI."""
    base = {"QI_agg": qi, "QI_diag": qi, "valid": True, "verdict": "PASS", "fail_reason": None}
    base.update(extra)
    return _fm(**base)


def _fm_fail_verdict(fail_reason="qi", qi: float = 0.50, **extra) -> dict:
    """FAIL вердикт (низкий QI при валидном прогоне)."""
    base = {"QI_agg": qi, "QI_diag": qi, "valid": True, "verdict": "FAIL", "fail_reason": fail_reason}
    base.update(extra)
    return _fm(**base)


def _fm_invalid(**overrides) -> dict:
    """Невалидный прогон → FAIL."""
    base = {"valid": False, "verdict": "FAIL", "fail_reason": "invariants",
            "QI_agg": 0.0, "QI_diag": 0.0}
    base.update(overrides)
    return _fm(**base)


def _fm_flags(B_na: bool = False, C_na: bool = False, low_n: bool = False,
              T_na: bool = False, unaccounted=None, **overrides) -> dict:
    """Прогон с определёнными флагами блоков B/C."""
    blocks = _default_blocks()
    blocks["B"] = dict(blocks["B"])
    blocks["B"]["B_na"] = B_na
    if B_na:
        blocks["B"].pop("B1", None)
        blocks["B"].pop("B2", None)
        blocks["B"].pop("B3", None)
        blocks["B"].pop("B4", None)
        blocks["B"]["score"] = None
    blocks["C"] = dict(blocks["C"])
    blocks["C"]["C_na"] = C_na
    if C_na:
        blocks["C"]["k"] = 0
        blocks["C"]["n"] = 0
        blocks["C"]["score"] = None
        blocks["C"].pop("items", None)
        blocks["C"].pop("low_n", None)
    elif low_n:
        blocks["C"]["low_n"] = True
    extra: dict = {"T_na": T_na, "unaccounted": unaccounted or []}
    extra.update(overrides)
    result = _fm(**extra)
    result["blocks"] = blocks
    return result


def _grade_md(fm: dict) -> str:
    """Сериялизует front-matter dict как Markdown grade.md."""
    from testbed.eval.grade import render_grade_md
    return render_grade_md(fm)


# ════════════════════════════════════════════════════════════
# compute_aggregates — тесты §№ 1–7
# ════════════════════════════════════════════════════════════

class TestComputeAggregatesEmpty:
    """Тест 1: пустой список → нули / None."""

    def test_empty_list(self):
        agg = compute_aggregates([])
        assert agg["n_runs"] == 0
        assert agg["n_invalid"] == 0
        assert agg["qi_agg_mean"] is None
        assert agg["qi_diag_mean"] is None
        assert agg["verdict_shares"] == {"PASS": 0.0, "WEAK": 0.0, "FAIL": 0.0}
        assert agg["fails"] == []
        assert agg["flags"] == {
            "T_na": [], "B_na": [], "C_na": [], "low_n": [],
            "unaccounted": [], "judge_unresolved": [],
        }
        assert agg["qi_deg"] == []
        assert agg["qi_deg_mean"] is None
        assert agg["defects"] == []


class TestComputeAggregatesMixedVerdicts:
    """Тест 2: 3 валидных прогона PASS / WEAK / FAIL → средние, доли, fails."""

    def test_three_fms(self):
        reps = [
            _fm_pass(qi=0.95),
            _fm_pass(qi=0.80, verdict="WEAK"),
            _fm_fail_verdict(qi=0.50, fail_reason="qi"),
        ]
        agg = compute_aggregates(reps)

        assert agg["n_runs"] == 3
        assert agg["n_invalid"] == 0
        # Средний QI_agg: (0.95 + 0.80 + 0.50) / 3
        assert agg["qi_agg_mean"] == pytest.approx(0.75)
        assert agg["qi_diag_mean"] == pytest.approx(0.75)

        # Доли: 1/3, 1/3, 1/3 ≈ 0.3333...
        for share in agg["verdict_shares"].values():
            assert share == pytest.approx(1.0 / 3.0)

        # fails — только FAIL с fail_reason
        fail_ids = [f["fail_reason"] for f in agg["fails"]]
        assert "qi" in fail_ids
        assert len(agg["fails"]) == 1


class TestComputeAggregatesInvalidRun:
    """Тест 3: невалидный прогон входит в n_runs и доли, но не в qi_agg_mean."""

    def test_invalid_excluded_from_qi_mean(self):
        reps = [
            _fm_pass(qi=0.90),
            _fm_invalid(run_id="dom/p1--ru2en--nogloss"),
            _fm_pass(qi=0.70),
        ]
        agg = compute_aggregates(reps)

        assert agg["n_runs"] == 3
        assert agg["n_invalid"] == 1
        # Только два валидных: (0.90 + 0.70) / 2 = 0.80
        assert agg["qi_agg_mean"] == pytest.approx(0.80)
        # Невалидный идёт в fails
        assert len(agg["fails"]) == 1
        assert agg["fails"][0]["run_id"] == "dom/p1--ru2en--nogloss"


class TestComputeAggregatesMissingQIDiag:
    """Тест 4: QI_diag отсутствует у одного — qi_diag_mean по остальным."""

    def test_missing_qi_diag(self):
        reps = [
            _fm_pass(qi=0.90),
            _fm_pass(qi=0.80),
            _fm_pass(qi=0.70),
        ]
        # Удалить QI_diag у второго
        del reps[1]["QI_diag"]

        agg = compute_aggregates(reps)

        assert agg["n_runs"] == 3
        assert agg["n_invalid"] == 0
        # Все три участвуют в qi_agg_mean
        assert agg["qi_agg_mean"] == pytest.approx(0.80)
        # У второго нет QI_diag → игнорируем для qi_diag_mean: (0.90+0.70)/2 = 0.80
        assert agg["qi_diag_mean"] == pytest.approx(0.80)


class TestComputeAggregatesFlags:
    """Тест 5: флаги — B_na, C_na, low_n, unaccounted."""

    def test_all_flag_types(self):
        fm_bna = _fm_flags(B_na=True, run_id="run-bna")
        fm_cna = _fm_flags(C_na=True, run_id="run-cna")
        fm_low = _fm_flags(low_n=True, run_id="run-low")
        fm_ua = _fm(unaccounted=["term1"], run_id="run-ua")
        fm_plain = _fm_pass()

        reps = [fm_bna, fm_cna, fm_low, fm_ua, fm_plain]
        agg = compute_aggregates(reps)

        assert set(agg["flags"]["B_na"]) == {"run-bna"}
        assert set(agg["flags"]["C_na"]) == {"run-cna"}
        assert set(agg["flags"]["low_n"]) == {"run-low"}
        assert set(agg["flags"]["unaccounted"]) == {"run-ua"}
        assert agg["flags"]["T_na"] == []
        assert agg["flags"]["judge_unresolved"] == []


class TestComputeAggregatesJudgeUnresolved:
    """Тест 5б: сигнал неразрешённости цитат судьи (план п.7 / SPEC §7)."""

    def test_high_share_flagged_even_when_pass(self):
        """share выше порога 0.20 → в пометках, даже при PASS (кейс §3.3)."""
        reps = [_fm(valid=True, verdict="PASS", judge_unresolved_share=1.0,
                    run_id="run-huge-share")]
        agg = compute_aggregates(reps)
        assert len(agg["flags"]["judge_unresolved"]) == 1
        assert "run-huge-share" in agg["flags"]["judge_unresolved"][0]
        assert "1.00" in agg["flags"]["judge_unresolved"][0]

    def test_share_within_threshold_not_flagged(self):
        """share ровно на пороге (0.20) — не выше → не флагуется (строгое >)."""
        reps = [_fm(judge_unresolved_share=0.20, run_id="run-edge")]
        agg = compute_aggregates(reps)
        assert agg["flags"]["judge_unresolved"] == []

    def test_share_above_threshold_flagged(self):
        reps = [_fm(judge_unresolved_share=0.25, run_id="run-above")]
        agg = compute_aggregates(reps)
        assert len(agg["flags"]["judge_unresolved"]) == 1


class TestComputeAggregatesFailReasons:
    """Тест 5в: fails содержат список fail_reasons (ред. 1.4) с fallback."""

    def test_list_preferred(self):
        reps = [_fm_fail_verdict(fail_reason="invariants",
                                 fail_reasons=["invariants", "judge_unresolved"])]
        agg = compute_aggregates(reps)
        assert agg["fails"][0]["fail_reasons"] == ["invariants", "judge_unresolved"]

    def test_scalar_fallback_for_old_grade(self):
        """Старый grade.md (ред. 1.3, без fail_reasons) → список из скаляра."""
        reps = [_fm_fail_verdict(fail_reason="qi")]
        agg = compute_aggregates(reps)
        assert agg["fails"][0]["fail_reasons"] == ["qi"]


class TestComputeAggregatesDefects:
    """Тест 6: batch_valid=False в одном fm → defects."""

    def test_batch_defect(self):
        reps = [
            _fm(batch_valid=True),
            _fm(batch_valid=False, run_id="bad-run"),
            _fm(batch_valid=True),
        ]
        agg = compute_aggregates(reps)

        assert len(agg["defects"]) == 1
        assert agg["defects"][0]["run_id"] == "bad-run"
        assert agg["defects"][0]["reason"] == "batch_valid=false"


class TestComputeAggregatesQIDeg:
    """Тест 7: ΔQI_deg — вычисление, отсутствие пары, невалидный, qi_deg_mean, сортировка."""

    def test_delta_computation(self):
        gloss = _fm_pass(qi=0.90, glossary=True)
        nogloss = _fm_pass(qi=0.80, glossary=False)
        reps = [gloss, nogloss]
        degs = compute_qi_deg(reps)
        assert len(degs) == 1
        assert degs[0]["deg"] == pytest.approx(0.10)
        assert degs[0]["gloss"] == pytest.approx(0.90)
        assert degs[0]["nogloss"] == pytest.approx(0.80)

    def test_pair_without_nogloss_absent(self):
        gloss = _fm_pass(qi=0.90, pair="dom/x")
        reps = [gloss]
        degs = compute_qi_deg(reps)
        assert degs == []

    def test_invalid_nogloss_excludes_pair(self):
        gloss = _fm_pass(qi=0.90, pair="dom/x")
        neg = _fm_invalid(QI_agg=0.5, valid=False, glossary=False, pair="dom/x")
        reps = [gloss, neg]
        degs = compute_qi_deg(reps)
        assert degs == []

    def test_qi_deg_mean(self):
        reps = [
            _fm_pass(qi=0.90, pair="dom/a", direction="ru2en"),
            _fm_pass(qi=0.80, pair="dom/a", direction="ru2en", glossary=False),
            _fm_pass(qi=0.70, pair="dom/b", direction="en2ru"),
            _fm_pass(qi=0.60, pair="dom/b", direction="en2ru", glossary=False),
        ]
        agg = compute_aggregates(reps)
        # deg_a = 0.10, deg_b = 0.10 → mean = 0.10
        assert agg["qi_deg_mean"] == pytest.approx(0.10)

    def test_sorting_by_pair_direction(self):
        reps = [
            _fm_pass(pair="dom/z", direction="en2ru", glossary=True),
            _fm_pass(pair="dom/a", direction="ru2en", glossary=True),
            _fm_pass(pair="dom/z", direction="en2ru", glossary=False),
            _fm_pass(pair="dom/a", direction="ru2en", glossary=False),
        ]
        degs = compute_qi_deg(reps)
        assert len(degs) == 2
        pairs_dirs = [(d["pair"], d["direction"]) for d in degs]
        assert pairs_dirs == [("dom/a", "ru2en"), ("dom/z", "en2ru")]


class TestComputeQiDegDirect:
    """compute_qi_deg прямые тесты 1–2."""

    def test_two_pairs_different_degs(self):
        reps = [
            _fm_pass(qi=0.90, pair="A", direction="ru2en", glossary=True),
            _fm_pass(qi=0.70, pair="A", direction="ru2en", glossary=False),
            _fm_pass(qi=0.60, pair="B", direction="en2ru", glossary=True),
            _fm_pass(qi=0.60, pair="B", direction="en2ru", glossary=False),
        ]
        degs = compute_qi_deg(reps)
        assert len(degs) == 2
        assert degs[0]["deg"] == pytest.approx(0.20)
        assert degs[1]["deg"] == pytest.approx(0.00)

    def test_empty_input(self):
        assert compute_qi_deg([]) == []


class TestComputeAggregatesSortingQiDeg:
    """Тест 8: сортировка qi_deg по (pair, direction)."""

    def test_sorted_order(self):
        reps = []
        for pair_dir_g in [
            ("z-pair", "ru2en", True, 0.5),
            ("z-pair", "ru2en", False, 0.4),
            ("a-pair", "en2ru", True, 0.9),
            ("a-pair", "en2ru", False, 0.6),
            ("m-pair", "ru2en", True, 0.8),
            ("m-pair", "ru2en", False, 0.7),
        ]:
            pair, direction, glossary, qi = pair_dir_g
            reps.append(_fm_pass(pair=pair, direction=direction,
                                  glossary=glossary, QI_agg=qi))
        degs = compute_qi_deg(reps)
        assert len(degs) == 3
        pairs_dirs = [(d["pair"], d["direction"]) for d in degs]
        assert pairs_dirs == [("a-pair", "en2ru"), ("m-pair", "ru2en"), ("z-pair", "ru2en")]


# ════════════════════════════════════════════════════════════
# render_summary_md — тесты 9–12
# ════════════════════════════════════════════════════════════

def _make_agg(
    n_runs=3, qi_agg_mean=0.85, qi_diag_mean=0.90,
    verdict_shares=None, fails=None, flags=None,
    qi_deg=None, qi_deg_mean=0.05, defects=None,
):
    """Помощник создания свёрточного словаря агрегатов для рендера."""
    if verdict_shares is None:
        verdict_shares = {"PASS": 2/3, "WEAK": 1/6, "FAIL": 1/6}
    if fails is None:
        fails = [{"run_id": "dom/p--ru2en--gloss--r2", "pair": "dom/p", "fail_reason": "qi"}]
    if flags is None:
        flags = {"T_na": [], "B_na": ["run1"], "C_na": [], "low_n": [], "unaccounted": []}
    if qi_deg is None:
        qi_deg = [{"pair": "dom/p", "direction": "ru2en", "gloss": 0.95,
                    "nogloss": 0.90, "deg": 0.05}]
    if defects is None:
        defects = []
    return {
        "n_runs": n_runs,
        "n_invalid": 1,
        "qi_agg_mean": qi_agg_mean,
        "qi_diag_mean": qi_diag_mean,
        "verdict_shares": verdict_shares,
        "fails": fails,
        "flags": flags,
        "qi_deg": qi_deg,
        "qi_deg_mean": qi_deg_mean,
        "defects": defects,
    }


class TestRenderSummaryFrontmatter:
    """Тест 9: front matter парсится yaml.safe_load, preliminary=True в нём."""

    def test_frontmatter_parses_yaml(self):
        agg = _make_agg()
        md = render_summary_md(agg, batch_type="full", version="v1", date_utc="2026-01-01",
                               preliminary=True, batch_valid=True, batch_invalid_reasons=[])
        # Front matter: между первыми двумя строками '---'
        first_dash = md.index("---")
        second_dash = md.index("---", first_dash + 3)
        front_text = md[first_dash:second_dash + 3]
        # safe_load видит trailing '---' как новый документ; используем load_all и берём первый.
        fms = [f for f in _yaml.safe_load_all(front_text) if f is not None]
        assert len(fms) == 1
        fm = fms[0]
        assert isinstance(fm, dict)
        assert fm["preliminary"] is True
        assert fm["batch_type"] == "full"
        assert fm["version"] == "v1"
        assert fm["date"] == "2026-01-01"
        assert fm["batch_valid"] is True


class TestRenderSummarySections:
    """Тест 10: все 6 заголовков '## ' присутствуют; секция 'нет' при пустых FAIL."""

    def test_all_section_headers(self):
        agg = _make_agg()
        md = render_summary_md(agg, batch_type="smoke", version="v0.1", date_utc="2026-05-10",
                               preliminary=False, batch_valid=True, batch_invalid_reasons=[])
        expected_headers = [
            "## Итог", "## Вердикты", "## FAIL", "## ΔQI_deg", "## Пометки", "## Дефекты полигона",
        ]
        for h in expected_headers:
            assert h in md, f"отсутствует заголовок: {h}"

    def test_fail_section_empty(self):
        agg = _make_agg(fails=[], qi_deg=[])
        md = render_summary_md(agg, batch_type="smoke", version="v0.1", date_utc="2026-05-10",
                               preliminary=False, batch_valid=True, batch_invalid_reasons=[])
        assert "## FAIL" in md
        fail_start = md.index("## FAIL\n")
        next_sec = md.index("## ", fail_start + 6)
        fail_section = md[fail_start:next_sec]
        assert "нет" in fail_section


class TestRenderSummaryFormatting:
    """Тест 11: '62.5 %' форматирование долей; QI до 3 знаков ('0.893')."""

    def test_percentage_format(self):
        agg = _make_agg(verdict_shares={"PASS": 0.625, "WEAK": 0.25, "FAIL": 0.125})
        md = render_summary_md(agg, batch_type="smoke", version="v0.1", date_utc="2026-05-10",
                               preliminary=False, batch_valid=True, batch_invalid_reasons=[])
        assert "62.5 %" in md

    def test_qi_precision(self):
        # Используем значение которое округляется предсказуемо до 3 знаков: 0.8926 → 0.893
        agg = _make_agg(qi_agg_mean=0.8926, qi_diag_mean=0.9999)
        md = render_summary_md(agg, batch_type="smoke", version="v0.1", date_utc="2026-05-10",
                               preliminary=False, batch_valid=True, batch_invalid_reasons=[])
        assert "0.893" in md
        assert "1.000" in md


class TestRenderSummaryNoQIDeg:
    """Тест 12: 'Средний ΔQI_deg: н/д' при пустом qi_deg."""

    def test_empty_qi_deg_means_nd(self):
        agg = _make_agg(qi_deg=[], qi_deg_mean=None)
        md = render_summary_md(agg, batch_type="smoke", version="v0.1", date_utc="2026-05-10",
                               preliminary=False, batch_valid=True, batch_invalid_reasons=[])
        assert "Средний ΔQI_deg: н/д" in md


# ════════════════════════════════════════════════════════════
# make_summary — интеграционный тест tmp_path (13+)
# ════════════════════════════════════════════════════════════

def _assert_table_value(result: str, label: str, expected: str):
    """Найти строку таблицы 'label | <value>' и проверить value."""
    for line in result.split("\n"):
        if label in line and "|" in line:
            parts = [p.strip() for p in line.split("|")]
            if len(parts) >= 2:
                val = parts[-1].strip()
                if val == expected:
                    return True
    return False


class TestMakeSummary:
    """Интеграционные тесты make_summary через файловую систему."""

    def test_basic_workflow(self, tmp_path):
        """Дерево: dom/p1-gloss r1, p1-nogloss r1, p2-gloss r2/r3.

        Ожидаемо: 4 grade.md файла, 3 представителя, n_runs==3.
        """
        bd = tmp_path / "runs/v1--2026-01-15"

        # p1/gloss — r1
        p1_gloss_dir = bd / "dom/p1--ru2en--gloss"
        p1_gloss_dir.mkdir(parents=True)
        p1_gloss_dir.joinpath("grade.md").write_text(
            _grade_md(_fm(run_id="dom/p1--ru2en--gloss", pair="dom/p1", direction="ru2en",
                          glossary=True, repeat=1, QI_agg=0.90, QI_diag=0.90)),
            encoding="utf-8",
        )

        # p1/nogloss — r1
        p1_nogloss_dir = bd / "dom/p1--ru2en--nogloss"
        p1_nogloss_dir.mkdir(parents=True)
        p1_nogloss_dir.joinpath("grade.md").write_text(
            _grade_md(_fm(run_id="dom/p1--ru2en--nogloss", pair="dom/p1", direction="ru2en",
                          glossary=False, repeat=1, QI_agg=0.80, QI_diag=0.80)),
            encoding="utf-8",
        )

        # p2/gloss — r2, r3 (повторы)
        p2_r2_dir = bd / "dom/p2--en2ru--gloss--r2"
        p2_r2_dir.mkdir(parents=True)
        p2_r2_dir.joinpath("grade.md").write_text(
            _grade_md(_fm(run_id="dom/p2--en2ru--gloss--r2", pair="dom/p2", direction="en2ru",
                          glossary=True, repeat=2, QI_agg=0.70, QI_diag=0.70)),
            encoding="utf-8",
        )

        p2_r3_dir = bd / "dom/p2--en2ru--gloss--r3"
        p2_r3_dir.mkdir(parents=True)
        p2_r3_dir.joinpath("grade.md").write_text(
            _grade_md(_fm(run_id="dom/p2--en2ru--gloss--r3", pair="dom/p2", direction="en2ru",
                          glossary=True, repeat=3, QI_agg=0.75, QI_diag=0.75)),
            encoding="utf-8",
        )

        # Каталог без grade.md — должен быть проигнорирован
        bd.joinpath("dom/crashed-run").mkdir(parents=True)

        result = make_summary(bd, batch_type="full", version="v1", date_utc="2026-01-15",
                              preliminary=False, batch_valid=True, batch_invalid_reasons=[])

        # Результат == содержимое summary.md
        summary_file = bd / "summary.md"
        assert summary_file.exists()
        assert summary_file.read_text(encoding="utf-8") == result

        # Проверка n_runs == 3
        assert _assert_table_value(result, "Число представителей", "3")

        # медиана r2=0.70, r3=0.75 → представитель r3 (больший QI при чётной группе)
        # средний QI_agg = (0.90 + 0.80 + 0.75) / 3 = 0.8167
        assert _assert_table_value(result, "Средний QI_agg", "0.817")

    def test_crashed_runs_absent(self, tmp_path):
        """run без grade.md просто отсутствует."""
        bd = tmp_path / "runs/v1--2026-01-15"
        bd.mkdir(parents=True)
        crashed = bd / "dom/crash-run"
        crashed.mkdir(parents=True)

        result = make_summary(bd, batch_type="smoke", version="v1", date_utc="2026-01-15",
                              preliminary=True, batch_valid=False,
                              batch_invalid_reasons=["missing_runs"])

        assert "## Итог" in result
        # 0 grade.md → 0 n_runs
        assert _assert_table_value(result, "Число представителей", "0")

    def test_repeat_medians_selected(self, tmp_path):
        """Группа repeat > 1: представитель с медианным QI_agg выбран верно.

        Повторы: r1=0.5, r2=0.9, r3=0.7 → отсортировано [0.5, 0.7, 0.9],
        медиана (нечётная) → 0.7 (r3).
        """
        bd = tmp_path / "runs/v1--2026-01-15"

        r1_dir = bd / "dom/p--ru2en--gloss"
        r1_dir.mkdir(parents=True)
        r1_dir.joinpath("grade.md").write_text(
            _grade_md(_fm(run_id="dom/p--ru2en--gloss", QI_agg=0.5, QI_diag=0.5, repeat=1)),
            encoding="utf-8",
        )
        r2_dir = bd / "dom/p--ru2en--gloss--r2"
        r2_dir.mkdir(parents=True)
        r2_dir.joinpath("grade.md").write_text(
            _grade_md(_fm(run_id="dom/p--ru2en--gloss--r2", QI_agg=0.9, QI_diag=0.9, repeat=2)),
            encoding="utf-8",
        )
        r3_dir = bd / "dom/p--ru2en--gloss--r3"
        r3_dir.mkdir(parents=True)
        r3_dir.joinpath("grade.md").write_text(
            _grade_md(_fm(run_id="dom/p--ru2en--gloss--r3", QI_agg=0.7, QI_diag=0.7, repeat=3)),
            encoding="utf-8",
        )

        result = make_summary(bd, batch_type="targeted", version="v1", date_utc="2026-01-15",
                              preliminary=False, batch_valid=True, batch_invalid_reasons=[])

        # Единственный представитель с QI_agg = 0.7
        assert _assert_table_value(result, "Средний QI_agg", "0.700")
        # n_runs == 1
        assert _assert_table_value(result, "Число представителей", "1")
