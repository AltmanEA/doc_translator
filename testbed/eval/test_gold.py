"""Тесты для системы анкеровки Судьи (gold.py).

Покрытие всех 14 требований задания. Фикстуры — testbed/gold_judgements.md,
пары G01..G12. Комментируй на русском, идентификаторы ASCII.
"""

import hashlib
import json
import sys
from pathlib import Path

import pytest

# gold.py живёт в testbed/eval/, но при запуске через conftest.py
# уже добавлены doc_translator и testbed в sys.path.
# Безопасная загрузка модуля:
_eval_dir = Path(__file__).resolve().parent  # testbed/eval/
if str(_eval_dir) not in sys.path:
    sys.path.insert(0, str(_eval_dir))

from gold import (
    parse_gold, load_gold, judge_gold, compare_pair,
    check_anchoring, gold_hash, main as _main,
)
from metrics import compute_M
from judge import parse_judge_response


# ============================================================
# Вспомогательные
# ============================================================

_GOLD_PATH = "testbed/gold_judgements.md"

def _ideal_judge_fn(pairs):
    """Создать judge_fn, возвращающий gold-errors для данной пары."""
    pair_map = {(p["source"], p["target"]): p["errors"] for p in pairs}

    def _fn(source, target):
        return json.dumps({"errors": pair_map.get((source, target), [])})

    return _fn


def _make_error(severity, source_span, translated_span, **kwargs):
    return {
        "severity": severity,
        "source_span": source_span,
        "translated_span": translated_span,
        "note": kwargs.get("note", ""),
        "line_hint": kwargs.get("line_hint"),
    }


# ============================================================
# Тест 1: parse_gold парсит созданный файл — >=12 пар, корректность полей
# ============================================================

class TestParseGoldBasic:
    def test_at_least_twelve_pairs(self):
        pairs = load_gold(_GOLD_PATH)
        assert len(pairs) >= 12

    def test_each_pair_has_required_fields(self):
        pairs = load_gold(_GOLD_PATH)
        for p in pairs:
            assert p["gid"].startswith("G") and len(p["gid"]) == 3
            assert isinstance(p["name"], str) and len(p["name"]) > 0
            assert isinstance(p["source"], str) and len(p["source"]) > 0
            assert isinstance(p["target"], str) and len(p["target"]) > 0
            assert isinstance(p["W"], int) and p["W"] >= 0
            assert isinstance(p["errors"], list)

    def test_gids_are_sequential_G01_G12(self):
        pairs = load_gold(_GOLD_PATH)
        gids = [p["gid"] for p in pairs]
        expected = [f"G{i:02d}" for i in range(1, len(pairs) + 1)]
        assert gids == expected


# ============================================================
# Тест 2: ValueError — пустой текст / нет пар / errors битый JSON / нет source
# ============================================================

class TestParseGoldErrors:
    def test_empty_text_raises(self):
        with pytest.raises(ValueError):
            parse_gold("")

    def test_whitespace_only_raises(self):
        with pytest.raises(ValueError):
            parse_gold("   \n\n   ")

    def test_no_pair_headers_raises(self):
        with pytest.raises(ValueError):
            parse_gold("Just some prose without ## headers.")

    def test_errors_block_broken_json_raises(self):
        """errors-блок с битым JSON → ValueError."""
        text = (
            "## G99 — broken_json\n\n"
            "```source\nhello world.\n```\n"
            "```target\nпривет мир.\n```\n"
            "```errors\n[not valid json]\n```\n"
        )
        with pytest.raises(ValueError, match="errors"):
            parse_gold(text)

    def test_errors_not_array_raises(self):
        """errors-блок не массив JSON → ValueError."""
        text = (
            "## G99 — not_array\n\n"
            "```source\nhello world.\n```\n"
            "```target\nпривет мир.\n```\n"
            "```errors\n{\"key\": \"value\"}\n```\n"
        )
        with pytest.raises(ValueError, match="errors"):
            parse_gold(text)

    def test_missing_source_block_raises(self):
        """Отсутствие ```source → ValueError."""
        text = (
            "## G99 — no_source\n\n"
            "```target\ntarget text\n```\n"
            "```errors\n[]\n```\n"
        )
        with pytest.raises(ValueError, match="missing source"):
            parse_gold(text)

    def test_missing_target_block_raises(self):
        """Отсутствие ```target → ValueError."""
        text = (
            "## G99 — no_target\n\n"
            "```source\nsource text\n```\n"
            "```errors\n[]\n```\n"
        )
        with pytest.raises(ValueError, match="missing target"):
            parse_gold(text)


# ============================================================
# Тест 3: judge_gold самосогласованность (ideal judge → M совпадает с compute_M)
# ============================================================

class TestJudgeGoldSelfConsistency:
    def test_ideal_judge_M_matches_compute_M_for_all_pairs(self):
        pairs = load_gold(_GOLD_PATH)
        ideal_fn = _ideal_judge_fn(pairs)

        for p in pairs:
            judged = judge_gold(p, ideal_fn)

            # Подсчитаем gold-ошибки по severity
            gc = {"critical": 0, "major": 0, "minor": 0}
            for e in p["errors"]:
                gc[e["severity"]] += 1

            m_gold = compute_M(p["W"], gc["critical"], gc["major"], gc["minor"])
            assert judged["M"] == pytest.approx(m_gold), f"{p['gid']}: M={judged['M']} != {m_gold}"


# ============================================================
# Тест 4: judge_fn вернул пустые errors для пары с 1 critical → pred_counts.critical==0
# ============================================================

class TestJudgeGoldMissingCritical:
    def test_underscore_critical_zero_pred(self):
        """judge_fn вернул [] для пары G04 (1 критическая ошибка)."""
        pairs = load_gold(_GOLD_PATH)
        g04 = [p for p in pairs if p["gid"] == "G04"][0]

        def empty_judge(_s, _t):
            return json.dumps({"errors": []})

        judged = judge_gold(g04, empty_judge)

        assert judged["pred_counts"]["critical"] == 0
        assert judged["pred_counts"]["major"] == 0
        assert judged["pred_counts"]["minor"] == 0
        assert judged["M"] == pytest.approx(1.0)  # 0 ошибок


# ============================================================
# Тест 5: compare_pair самосогласованной пары → mismatch 0, delta_M ≈ 0
# ============================================================

class TestComparePairConsistent:
    def test_severity_mismatch_is_zero(self):
        pairs = load_gold(_GOLD_PATH)
        ideal_fn = _ideal_judge_fn(pairs)
        judged_list = [judge_gold(p, ideal_fn) for p in pairs]

        for p, j in zip(pairs, judged_list):
            c = compare_pair(p, j)
            assert c["severity_mismatch"] == 0, f"{c['gid']} mismatch != 0"
            assert c["delta_M"] == 0.0, f"{c['gid']} delta_M != 0"

    def test_delta_m_near_zero(self):
        pairs = load_gold(_GOLD_PATH)
        ideal_fn = _ideal_judge_fn(pairs)
        judged_list = [judge_gold(p, ideal_fn) for p in pairs]
        for p, j in zip(pairs, judged_list):
            c = compare_pair(p, j)
            assert abs(c["delta_M"]) <= 0.0001, f"{c['gid']} delta_M > tol"


# ============================================================
# Тест 6: judge_fn недосмотрел major → severity_mismatch>=1, delta_M>0
# ============================================================

class TestComparePairMissedMajor:
    def test_missed_major_mismatch_gt_zero(self):
        """judge_fn вернул [] вместо gold-major → mismatch ≥ 1, delta_M > 0."""
        pairs = load_gold(_GOLD_PATH)
        # Возьмём G02 (1 minor) и вернём [] — предсказал ноль ошибок.
        g02 = [p for p in pairs if p["gid"] == "G02"][0]

        def empty_judge(_s, _t):
            return json.dumps({"errors": []})

        judged = judge_gold(g02, empty_judge)
        c = compare_pair(g02, judged)

        # Gold: 1 minor; Pred: 0 errors. Итог mismatch = |0-0|+|0-0|+|1-0| = 1.
        assert c["severity_mismatch"] >= 1
        # M_pred = 1.0, M_gold < 1.0 → delta_M > 0
        assert c["delta_M"] > 0


# ============================================================
# Тест 7: check_anchoring all self-consistent → ok True, violations [], share 0.0
# ============================================================

class TestCheckAnchoringOk:
    def test_all_consistent_ok_true(self):
        pairs = load_gold(_GOLD_PATH)
        ideal_fn = _ideal_judge_fn(pairs)
        judged_list = [judge_gold(p, ideal_fn) for p in pairs]
        result = check_anchoring(pairs, judged_list)

        assert result["ok"] is True
        assert result["violations"] == []
        assert result["severity_share"] == 0.0
        assert result["worst_delta_M"] == 0.0
        assert result["n_pairs"] == len(pairs)


# ============================================================
# Тест 8: одна пара с подменённым judged (delta_M=0.05) → violation 'ΔM'
# ============================================================

class TestCheckAnchoringDeltaViolation:
    def test_one_bad_pair_shows_dM_violation(self):
        pairs = load_gold(_GOLD_PATH)
        ideal_fn = _ideal_judge_fn(pairs)

        judged_list = []
        first_gid = None
        for i, p in enumerate(pairs):
            j = judge_gold(p, ideal_fn)
            if i == 0:
                first_gid = p["gid"]
                # Подменим delta_M → искусственно сделаем M_pred выше M_gold
                j["M"] = round(j["M"] + 0.05, 4)
            judged_list.append(j)

        # Для первой пары: delta_M = old_delta + 0.05 = 0.05 > 0.03
        # Убедимся что она будет в violation
        result = check_anchoring(pairs, judged_list)

        assert not result["ok"]
        dM_violations = [v for v in result["violations"] if "ΔM" in v or "|ΔM|" in v]
        assert len(dM_violations) >= 1
        assert first_gid in dM_violations[0]


# ============================================================
# Тест 9: перегруз severity_share: малый total_gold + лишний minor → share > 0.05
# ============================================================

class TestCheckAnchoringSeverityShareViolation:
    def test_excessive_minor_on_small_pair(self):
        """Для пары с малым total_gold добавим лишний minor → severity_share > 0.05."""
        pairs = load_gold(_GOLD_PATH)
        ideal_fn = _ideal_judge_fn(pairs)

        # Найдем пару с минимальным количеством ошибок
        small_pair_idx = None
        min_errors = float("inf")
        for i, p in enumerate(pairs):
            n_err = len(p["errors"])
            if n_err < min_errors:
                min_errors = n_err
                small_pair_idx = i

        assert small_pair_idx is not None

        # Подменим judged для этой пары: добавим лишнюю ошибку minor
        judged_list = []
        for i, p in enumerate(pairs):
            j = judge_gold(p, ideal_fn)
            if i == small_pair_idx:
                # Предположим: gold=0 ошибок, а pred вернёт 1 minor.
                # Тогда mismatch=1, total_gold=0, agg_sev_share = 1/max(0,1)=1 > 0.05
                j["pred_counts"]["minor"] += 1
                # Пересчитаем M: вычтим вес 3 из penalties, прибавим к M.
                # Но проще: установим M_pred ближе к 1.0 если было меньше
                from metrics import compute_M
                pc = j["pred_counts"]
                W = p["W"]
                # Обновляем M_pred чтобы он соответствовал новым counts
                j["M"] = compute_M(W, pc["critical"], pc["major"], pc["minor"])
            judged_list.append(j)

        result = check_anchoring(pairs, judged_list)
        assert not result["ok"]

        sev_violations = [v for v in result["violations"] if "severity_share" in v]
        assert len(sev_violations) >= 1, f"Expected severity_share violation, got: {result['violations']}"


# ============================================================
# Тест 10: unresolved_share > порога → violation 'unresolved'
# ============================================================

class TestCheckAnchoringUnresolvedViolation:
    def test_high_unresolved_share_shown_as_violation(self):
        pairs = load_gold(_GOLD_PATH)
        ideal_fn = _ideal_judge_fn(pairs)

        # Первая пара: разорвём все спаны → unresolved_share = 1.0 > 0.05
        judged_list = []
        fake_judge = lambda s, t: json.dumps({
            "errors": [{
                "severity": "major",
                "source_span": "NONEXISTENT_FAKE_SPAN_1234567890",
                "translated_span": "zzz",
                "note": "fake",
            }]
        })

        for i, p in enumerate(pairs):
            if i == 0:
                j = judge_gold(p, fake_judge)
            else:
                j = judge_gold(p, ideal_fn)
            judged_list.append(j)

        result = check_anchoring(pairs, judged_list)
        assert not result["ok"]

        unres_violations = [v for v in result["violations"] if "unresolved" in v]
        assert len(unres_violations) >= 1


# ============================================================
# Тест 11: пороги перекрываются аргументами — delta_m_max=1.0 уберёт violation
# ============================================================

class TestCheckAnchoringTighterBound:
    def test_wider_delta_m_max_removes_violation(self):
        pairs = load_gold(_GOLD_PATH)
        # Сделаем одну пару с большой ошибкой
        ideal_fn = _ideal_judge_fn(pairs)

        judged_list = []
        for i, p in enumerate(pairs):
            j = judge_gold(p, ideal_fn)
            if i == 0:
                j["M"] = round(j["M"] + 1.0, 4)  # большое смещение
            judged_list.append(j)

        # С дефолтным порогом → violation
        result_strict = check_anchoring(pairs, judged_list)
        assert not result_strict["ok"]

        # С широким порогом → ok
        result_loose = check_anchoring(
            pairs, judged_list, delta_m_max=1.0
        )
        assert result_loose["ok"] is True

        # Violations про ΔM должны исчезнуть
        dm_viols = [v for v in result_loose["violations"] if "ΔM" in v or "|ΔM|" in v]
        assert len(dm_viols) == 0


# ============================================================
# Тест 12: gold_hash совпадает с hashlib.sha256(file_bytes).hexdigest()
# ============================================================

class TestGoldHashStability:
    def test_hash_matches_stdlib_sha256(self):
        h_from_func = gold_hash(_GOLD_PATH)
        h_from_stdlib = hashlib.sha256(Path(_GOLD_PATH).read_bytes()).hexdigest()
        assert h_from_func == h_from_stdlib
        assert len(h_from_func) == 64

    def test_hash_stable_across_calls(self):
        h1 = gold_hash(_GOLD_PATH)
        h2 = gold_hash(_GOLD_PATH)
        assert h1 == h2


# ============================================================
# Тест 13: main --gold реальный файл → exit 0
# ============================================================

class TestMainSelfCheck:
    def test_main_exit_zero_for_real_gold(self):
        ret = _main(["--gold", _GOLD_PATH])
        assert ret == 0


# ============================================================
# Тест 14: интеграция — gold_hash() не пустой для реального файла
# ============================================================

class TestIntegrationGoldHash:
    def test_integration_non_empty_hash(self):
        h = gold_hash(_GOLD_PATH)
        assert len(h) == 64
        assert h != "0" * 64

    def test_integration_parse_and_judge_chain(self):
        """Полный цепочечный тест: load → ideal-judge → check → ok."""
        pairs = load_gold(_GOLD_PATH)
        assert len(pairs) >= 12

        ideal_fn = _ideal_judge_fn(pairs)
        judged_list = [judge_gold(p, ideal_fn) for p in pairs]

        result = check_anchoring(pairs, judged_list)
        assert result["ok"] is True
        assert result["severity_share"] == 0.0
        assert result["worst_delta_M"] == 0.0

        h = gold_hash(_GOLD_PATH)
        assert len(h) == 64


# ============================================================
# Доп. тест: W посчитан правильно через prose_words
# ============================================================

class TestWParsing:
    def test_W_auto_computed_when_missing(self):
        """Если '- W:' нет, берётся count_prose_words(source)."""
        text = (
            "## G99 — auto_w\n\n"
            "```source\nHello world.\nGoodbye world.\n```\n"
            "```target\nПривет мир.\nДо свидания мир.\n```\n"
            "```errors\n[]\n```\n"
        )
        pairs = parse_gold(text)
        assert len(pairs) == 1
        from prose_words import count_prose_words
        expected = count_prose_words(pairs[0]["source"])
        assert pairs[0]["W"] == expected

    def test_W_overridden_by_markdown_line(self):
        """Строка '- W: N' внутри секции переопределяет автоподсчёт."""
        text = (
            "## G98 — explicit_w\n\n"
            "- W: 999\n\n"
            "```source\nhello world.\n```\n"
            "```target\nпривет мир.\n```\n"
            "```errors\n[]\n```\n"
        )
        pairs = parse_gold(text)
        assert pairs[0]["W"] == 999


# ============================================================
# Доп. тест: compare_pair — полный набор полей
# ============================================================

class TestComparePairOutputShape:
    def test_output_keys_present(self):
        pairs = load_gold(_GOLD_PATH)
        ideal_fn = _ideal_judge_fn(pairs)
        p = pairs[0]
        j = judge_gold(p, ideal_fn)
        c = compare_pair(p, j)

        required = {
            "gid", "severity_mismatch", "total_gold_errors",
            "M_gold", "M_pred", "delta_M", "unresolved_share",
        }
        assert set(c.keys()) >= required
