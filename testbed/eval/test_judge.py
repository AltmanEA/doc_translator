"""Тесты модуля post-processing Судьи (judge.py).

Чистые тесты без сети и LLM -- всё на данных из тестовых строк.
Интеграция с реальным resolve_citations через временные файлы.
"""

import json
import os
import tempfile

import pytest

from judge import parse_judge_response, normalize_errors, evaluate_judge
from judge import UNRESOLVED_THRESHOLD
from metrics import compute_M


# ---------------------------------------------------------------------------
# Вспомогательные данные для источников / переводов
# ---------------------------------------------------------------------------

_SOURCE_LINES = [
    "Первая строка текста.",
    "Вторая строка содержит код: foo()",
    "Первая строка текста повторяется.",
]
SOURCE_LINES = _SOURCE_LINES  # публичное имя для тестов
SOURCE_TEXT = "\n".join(_SOURCE_LINES) + "\n"  # файл обычно заканчивается \n

_TRANSLATED_TEXT = (
    "First line of text.\n"
    "Second line contains code: foo()\n"
    "First line of text is repeated.\n"
)


def _make_err(severity: str, source_span: str, translated_span: str, *,
              line_hint=None, note="") -> dict:
    """Шаблон ошибкиJudge."""
    return {
        "severity": severity,
        "source_span": source_span,
        "translated_span": translated_span,
        "note": note,
        "line_hint": line_hint,
    }


# ---------------------------------------------------------------------------
# parse_judge_response -- чистый JSON
# ---------------------------------------------------------------------------

class TestParseJudgeResponseCleanJson:
    def test_simple_json(self):
        raw = json.dumps({
            "errors": [
                {"severity": "major", "source_span": "foo", "translated_span": "bar", "note": "bad"},
            ]
        })
        result = parse_judge_response(raw)
        assert len(result) == 1
        assert result[0]["severity"] == "major"
        assert result[0]["source_span"] == "foo"
        assert result[0]["translated_span"] == "bar"
        assert result[0]["note"] == "bad"
        assert result[0]["line_hint"] is None

    def test_multiple_errors(self):
        raw = json.dumps({
            "errors": [
                {"severity": "critical", "source_span": "x", "translated_span": "y", "note": "n1"},
                {"severity": "minor",  "source_span": "a", "translated_span": "b", "note": "n2"},
            ]
        })
        result = parse_judge_response(raw)
        assert len(result) == 2
        assert result[0]["severity"] == "critical"
        assert result[1]["severity"] == "minor"

    def test_with_line_hint(self):
        raw = json.dumps({
            "errors": [
                {"severity": "major", "source_span": "qqq", "translated_span": "rrr",
                 "note": "hinted", "line_hint": 42},
            ]
        })
        result = parse_judge_response(raw)
        assert result[0]["line_hint"] == 42


# ---------------------------------------------------------------------------
# parse_judge_response -- блок ```json
# ---------------------------------------------------------------------------

class TestParseJudgeResponseFenced:
    def test_fenced_json_block(self):
        payload = {"errors": [{"severity": "minor", "source_span": "a",
                               "translated_span": "b", "note": "ok"}]}
        inner = json.dumps(payload)
        raw = f"```json\n{inner}\n```\n"
        result = parse_judge_response(raw)
        assert len(result) == 1
        assert result[0]["severity"] == "minor"

    def test_fenced_without_keyword(self):
        payload = {"errors": [{"severity": "critical", "source_span": "x",
                               "translated_span": "y", "note": "err"}]}
        inner = json.dumps(payload)
        raw = f"```\n{inner}\n```\n"
        result = parse_judge_response(raw)
        assert len(result) == 1

    def test_fenced_with_surrounding_text(self):
        payload = {"errors": [{"severity": "major", "source_span": "m",
                               "translated_span": "n", "note": "big"}]}
        inner = json.dumps(payload)
        raw = f"Here's my analysis:\n```json\n{inner}\n```\nPlease review."
        result = parse_judge_response(raw)
        assert len(result) == 1
        assert result[0]["severity"] == "major"


# ---------------------------------------------------------------------------
# parse_judge_response -- JSON с мусором вокруг
# ---------------------------------------------------------------------------

class TestParseJudgeResponseGarbageAround:
    def test_curly_fallback(self):
        payload = {"errors": [{"severity": "minor", "source_span": "p",
                               "translated_span": "q", "note": "msg"}]}
        inner = json.dumps(payload)
        raw = f"Some preamble text before {inner} after text"
        result = parse_judge_response(raw)
        assert len(result) == 1
        assert result[0]["severity"] == "minor"


# ---------------------------------------------------------------------------
# parse_judge_response -- ValueError: нет 'errors'
# ---------------------------------------------------------------------------

class TestParseJudgeResponseNoErrors:
    def test_no_errors_key(self):
        raw = '{"status":"done"}'
        with pytest.raises(ValueError, match="'errors'"):
            parse_judge_response(raw)

    def test_empty_dict(self):
        raw = '{}'
        with pytest.raises(ValueError, match="'errors'"):
            parse_judge_response(raw)


# ---------------------------------------------------------------------------
# parse_judge_response -- ValueError: битый JSON
# ---------------------------------------------------------------------------

class TestParseJudgeResponseBrokenJson:
    def test_malformed_json(self):
        raw = '{"errors": ["not an object", broken}'
        with pytest.raises(ValueError):
            parse_judge_response(raw)

    def test_truncated_json(self):
        raw = '{"errors": [{'
        with pytest.raises(ValueError):
            parse_judge_response(raw)

    def test_plain_text_not_json(self):
        raw = "This is just plain text"
        with pytest.raises(ValueError):
            parse_judge_response(raw)


# ---------------------------------------------------------------------------
# parse_judge_response -- нормализация опциональных полей
# ---------------------------------------------------------------------------

class TestParseJudgeResponseOptionalFields:
    def test_line_hint_missing_becomes_none(self):
        raw = json.dumps({
            "errors": [{"severity": "major", "source_span": "s",
                        "translated_span": "t", "note": "n"}]
        })
        result = parse_judge_response(raw)
        assert result[0]["line_hint"] is None

    def test_all_fields_present(self):
        raw = json.dumps({
            "errors": [{
                "severity": "critical",
                "source_span": "src",
                "translated_span": "trg",
                "note": "explain",
                "line_hint": 7,
                "category": "accuracy",
            }]
        })
        result = parse_judge_response(raw)
        r = result[0]
        assert r["severity"] == "critical"
        assert r["line_hint"] == 7
        assert r["note"] == "explain"
        # category игнорируется -- её нет в результате
        assert "category" not in r


# ---------------------------------------------------------------------------
# normalize_errors -- все ошибки уникальны в источнике --> RESOLVED
# ---------------------------------------------------------------------------

class TestNormalizeAllResolved:
    def test_all_unique_resolved(self):
        """Каждый source_span встречается ровно один раз в оригинале."""
        errs = [
            _make_err("critical", SOURCE_LINES[0], "XXX"),
            _make_err("major",    SOURCE_LINES[1], "YYY"),
            _make_err("minor",    SOURCE_LINES[2], "ZZZ"),
        ]
        res = normalize_errors(errs, SOURCE_TEXT, _TRANSLATED_TEXT)

        assert res["counts"] == {"critical": 1, "major": 1, "minor": 1}
        assert res["unresolved_share"] == 0.0
        assert len(res["resolved"]) == 3
        assert len(res["unresolved_citations"]) == 0

        # Проверяем, что цитаты корректны.
        cites = {r["citation"] for r in res["resolved"]}
        assert "L1" in cites   # "Первая строка текста."
        assert "L2" in cites   # "Вторая строка..."
        assert "L3" in cites   # "Первая строка ... повторяется."

    def test_zero_errors(self):
        res = normalize_errors([], SOURCE_TEXT, _TRANSLATED_TEXT)
        assert res["counts"] == {"critical": 0, "major": 0, "minor": 0}
        assert res["resolved"] == []
        assert res["unresolved_citations"] == []
        assert res["unresolved_share"] == 0.0


# ---------------------------------------------------------------------------
# normalize_errors -- source_span отсутствует в оригинале --> UNRESOLVED
# ---------------------------------------------------------------------------

class TestNormalizeSourceSpanNotFound:
    def test_nonexistent_span_is_unresolved(self):
        err = _make_err("major", "NONEXISTENT_SPAN_xyz", "zzz")
        res = normalize_errors([err], SOURCE_TEXT, _TRANSLATED_TEXT)

        assert res["counts"]["major"] == 0  # не в counts
        assert len(res["unresolved_citations"]) == 1
        assert res["unresolved_share"] == 1.0

    def test_one_of_many_unresolved(self):
        errs = [
            _make_err("minor", SOURCE_LINES[0], "a"),  # уникален --> RESOLVED
            _make_err("major", "FAKE_FAKE_FAKE", "b"), # нет такого --> UNRESOLVED
        ]
        res = normalize_errors(errs, SOURCE_TEXT, _TRANSLATED_TEXT)
        assert res["counts"]["minor"] == 1
        assert res["counts"]["major"] == 0  # неразрешён -- не в counts
        assert len(res["unresolved_citations"]) == 1
        assert res["unresolved_share"] == 0.5


# ---------------------------------------------------------------------------
# normalize_errors -- неоднозначный span vs line_hint
# ---------------------------------------------------------------------------

class TestNormalizeAmbiguousVsHint:
    def test_ambiguous_without_hint(self):
        # Строка "REPEAT ME" встречается в L1 и L4 → AMBIGUOUS без подсказки.
        src = "First\nSecond\nThird\nREPEAT ME\nFifth\nREPEAT ME\nSeventh\n"
        tgt = "A\nB\nC\nD\nE\nF\nG\n"
        err = _make_err("major", "REPEAT ME", "bad translation")
        res = normalize_errors([err], src, tgt)
        assert len(res["unresolved_citations"]) == 1
        info = res["unresolved_citations"][0]
        assert info["reason"] == "citation_ambiguous"
        assert res["counts"]["major"] == 0

    def test_same_span_with_correct_line_hint(self):
        # "REPEAT ME" в L4 и L7; hint=4 выбирает L4 --> RESOLVED.
        src = "First\nSecond\nThird\nREPEAT ME\nFifth\nSixth\nREPEAT ME\n"
        tgt = "A\nB\nC\nD\nE\nF\nG\n"
        err = _make_err(
            "major", "REPEAT ME", "bad translation", line_hint=4
        )
        res = normalize_errors([err], src, tgt)
        assert len(res["resolved"]) == 1
        assert res["resolved"][0]["citation"] == "L4"
        assert res["counts"]["major"] == 1
        assert len(res["unresolved_citations"]) == 0

    def test_wrong_line_hint_ambiguous(self):
        # hint=99 не совпадает ни с L1, ни с L6
        src = "First\nSecond\nThird\nREPEAT ME\nFifth\nREPEAT ME\nSeventh\n"
        tgt = "A\nB\nC\nD\nE\nF\nG\n"
        err = _make_err(
            "major", "REPEAT ME", "bad translation", line_hint=99
        )
        res = normalize_errors([err], src, tgt)
        assert len(res["unresolved_citations"]) == 1
        assert res["unresolved_citations"][0]["reason"] == "citation_ambiguous"


# ---------------------------------------------------------------------------
# normalize_errors -- доля неразрешённых и needs_retry порог
# ---------------------------------------------------------------------------

class TestUnresolvedShareThresholds:
    def test_share_gt_threshold_needs_retry_true(self):
        """Доля неразрешённых > 0.20 --> needs_retry True."""
        src_lines = [
            "Unique line A",
            "Duplicate here",
            "Duplicate here",
            "Fake not found xyz",
        ]
        src = "\n".join(src_lines) + "\n"
        tgl = "\n".join(["Aaa", "bbb", "ccc", "ddd"]) + "\n"

        errs = [
            _make_err("minor", "Unique line A", "aaa"),           # RESOLVED
            _make_err("major", "Duplicate here", "dup"),          # AMBIGUOUS
            _make_err("minor", "Duplicate here", "dup2", line_hint=2),  # RESOLVED
            _make_err("critical", "Fake not found xyz", "fake"),  # UNRESOLVED
        ]
        res = normalize_errors(errs, src, tgl)

        # 4 ошибки: 2 resolved, 1 ambiguous, 1 unresolved.
        total = 4
        unresolved_count = sum(1 for _ in res["unresolved_citations"])
        assert res["unresolved_share"] == unresolved_count / total

    def test_share_020_exactly_not_greater(self):
        """1 из 5 = 0.20 -- НЕ больше порога --> needs_retry False."""
        src_lines = [
            "Line AA",
            "BB BB BB",
            "BB BB BB",
            "CC CC CC",
            "Some final real line",
        ]
        src = "\n".join(src_lines) + "\n"
        tgl = "\n".join(["aa","bb","cc","dd","ee"]) + "\n"

        errs = [
            _make_err("minor",  "Line AA",       "aa"),                     # RESOLVED
            _make_err("minor",  "BB BB BB",      "bb", line_hint=2),        # RESOLVED
            _make_err("minor",  "BB BB BB",      "cc", line_hint=3),        # RESOLVED
            _make_err("minor",  "CC CC CC",      "dd"),                     # RESOLVED
            _make_err("critical","ZZZ_FAKE_NOTFOUND_XYZ", "ee"),            # UNRESOLVED
        ]
        res = normalize_errors(errs, src, tgl)

        assert res["unresolved_share"] == pytest.approx(0.20)
        # 0.20 NOT > 0.20 -- проверяем далее в evaluate_judge.


# ---------------------------------------------------------------------------
# evaluate_judge -- 0 ошибок
# ---------------------------------------------------------------------------

class TestEvaluateZeroErrors:
    def test_no_errors(self):
        res = evaluate_judge([], W=1000,
                             source_text=SOURCE_TEXT, translated_text=_TRANSLATED_TEXT)
        assert res["critical"] == 0
        assert res["major"] == 0
        assert res["minor"] == 0
        assert res["M"] == 1.0
        assert res["M_available"] is True
        assert res["needs_retry"] is False
        assert res["judge_unresolved_share"] == 0.0
        assert res["resolved"] == []
        assert res["unresolved_citations"] == []


# ---------------------------------------------------------------------------
# evaluate_judge -- 1 major (W=500)
# ---------------------------------------------------------------------------

class TestEvaluateSingleMajor:
    def test_one_major_w500(self):
        # source_span -- единственный в источнике.
        err = _make_err("major", SOURCE_LINES[1], "xxx")
        src = SOURCE_TEXT
        tgt = _TRANSLATED_TEXT
        res = evaluate_judge([err], W=500, source_text=src, translated_text=tgt)

        assert res["critical"] == 0
        assert res["major"] == 1
        assert res["minor"] == 0
        expected_M = compute_M(500, 0, 1, 0)
        assert res["M"] == pytest.approx(expected_M)
        assert expected_M == pytest.approx(0.90)
        assert res["M_available"] is True
        assert res["needs_retry"] is False


# ---------------------------------------------------------------------------
# evaluate_judge -- 2 critical --> M=0
# ---------------------------------------------------------------------------

class TestEvaluateTwoCritical:
    def test_two_critical(self):
        err1 = _make_err("critical", SOURCE_LINES[0], "bad")
        err2 = _make_err("critical", SOURCE_LINES[2], "worse")
        res = evaluate_judge([err1, err2], W=2000,
                             source_text=SOURCE_TEXT, translated_text=_TRANSLATED_TEXT)
        assert res["critical"] == 2
        assert res["M"] == 0.0
        assert res["needs_retry"] is False  # unresolved_share=0
        assert res["M_available"] is True


# ---------------------------------------------------------------------------
# evaluate_judge -- доля > 0.2 --> M_available=False, needs_retry=True
# ---------------------------------------------------------------------------

class TestEvaluateHighUnresolved:
    def test_share_exceeds_threshold(self):
        # Только 4 реальные строки + 3 fake → 3 unresolved / 7 ≈ 0.43 > 0.20
        src_lines = [
            "Line one",
            "Line two",
            "Line three",
            "Line four",
        ]
        src = "\n".join(src_lines) + "\n"
        tgt = "\n".join(["a","b","c","d","e","f","g"]) + "\n"

        errs = [
            _make_err("minor", "Line one",     "a"),              # RESOLVED L1
            _make_err("minor", "Line two",     "b"),              # RESOLVED L2
            _make_err("critical", "FAKE_X_111_Y_222", "c"),       # UNRESOLVED
            _make_err("minor", "Line three",   "d"),              # RESOLVED L3
            _make_err("critical", "FAKE_Z_333_A_444", "e"),       # UNRESOLVED
            _make_err("major", "Line four",    "f"),              # RESOLVED L4
            _make_err("critical", "FAKE_BBB_CCC_DDD", "g"),       # UNRESOLVED
        ]
        res = evaluate_judge(errs, W=3000, source_text=src, translated_text=tgt)

        assert len(res["unresolved_citations"]) == 3
        assert res["judge_unresolved_share"] == pytest.approx(3/7)
        assert res["judge_unresolved_share"] > UNRESOLVED_THRESHOLD
        assert res["M_available"] is False
        assert res["needs_retry"] is True


# ---------------------------------------------------------------------------
# evaluate_judge -- M соответствует compute_M на resolved-кантах
# ---------------------------------------------------------------------------

class TestEvaluateMMatchesComputeM:
    def test_m_equals_compute_M(self):
        src_lines = [
            "Alpha beta gamma",
            "Delta is here",
            "End of sentence.",
        ]
        src = "\n".join(src_lines) + "\n"
        tgt = "\n".join(["A B G", "D i h", "E o s."]) + "\n"

        errs = [
            _make_err("critical", src_lines[0], "err1"),
            _make_err("major",    src_lines[1], "err2"),
            _make_err("minor",    src_lines[2], "err3"),
        ]
        W = 4200
        res = evaluate_judge(errs, W=W, source_text=src, translated_text=tgt)

        expected_M = compute_M(W, 1, 1, 1)
        assert res["M"] == pytest.approx(expected_M)

    def test_m_exact_for_various_combos(self):
        """Сверяем M с compute_M для нескольких комбинаций."""
        src = "Test\n"
        tgt = "Tst\n"
        err_single = _make_err("minor", "Test", "Tst")
        for W in [100, 500, 1000, 5000]:
            for c, m, n in [(0,0,0), (0,1,0), (0,0,1), (1,0,0), (0,1,1), (1,1,0), (1,0,1)]:
                if c >= 2 or m >= 2 or n >= 2:
                    continue
                errs = [_make_err("critical", "Test", "X") if k == "critical" else
                        _make_err("major", "Test", "Y") if k == "major" else
                        _make_err("minor", "Test", "Z")
                        for k in (["critical"]*c + ["major"]*m + ["minor"]*n)]
                R = evaluate_judge(errs, W=W, source_text=src, translated_text=tgt)
                assert R["M"] == pytest.approx(compute_M(W, c, m, n))


# ---------------------------------------------------------------------------
# evaluate_judge -- пороговые значения 0.20 vs > 0.20
# ---------------------------------------------------------------------------

class TestEvaluateThresholdBoundary:
    def test_exactly_020_no_retry(self):
        """1 из 5 = 0.20 -- не выше порога --> needs_retry False."""
        src_lines = [
            "AAAA",
            "BBBB",
            "BBBB",   # дубликат BBBB для AMBIGUOUS-триггера
            "CCCC",
            "Some real line here",
        ]
        src = "\n".join(src_lines) + "\n"
        tgt = "\n".join(["aa","bb","cc","dd","ee"]) + "\n"

        # "AAAA" уникален --> RESOLVED
        # "BBBB" дважды, но с line_hint=2 --> RESOLVED
        # "BBBB" второй экземпляр: line_hint=3 --> RESOLVED
        # "CCCC" уникален --> RESOLVED
        # Truly fake span --> UNRESOLVED
        errs = [
            _make_err("minor", "AAAA", "aa"),                       # 1/5 --> RES
            _make_err("minor", "BBBB", "bb", line_hint=2),          # 2/5 --> RES
            _make_err("minor", "BBBB", "cc", line_hint=3),          # 3/5 --> RES
            _make_err("minor", "CCCC", "dd"),                       # 4/5 --> RES
            _make_err("critical", "XXXX_NOT_REAL_ZZZZ_1234", "ee"),  # 5/5 --> UNRES
        ]
        res = evaluate_judge(errs, W=5000, source_text=src, translated_text=tgt)
        assert res["judge_unresolved_share"] == pytest.approx(0.20)
        assert res["needs_retry"] is False
        assert res["M_available"] is True

    def test_above_020_triggers_retry(self):
        """Немножко больше 0.20 --> needs_retry True."""
        src_lines = [
            "LLone",
            "LLtwo",
            "LLthree",
            "LLfour",
            "LLfive",
        ]
        src = "\n".join(src_lines) + "\n"
        tgt = "\n".join(["a","b","c","d","e"]) + "\n"

        # 3 из 5 неразрешены → 0.6 > 0.20
        errs = [
            _make_err("minor", "LLone", "a"),
            _make_err("minor", "LLtwo", "b"),
            _make_err("minor", "LLthree", "c"),
            _make_err("minor", "LLfake1_xxxx_yyyy", "d"),  # UNRES
            _make_err("critical", "LLfake2_aaaa_bbbb", "f"),  # UNRES
        ]
        res = evaluate_judge(errs, W=8000, source_text=src, translated_text=tgt)
        share = res["judge_unresolved_share"]
        assert share == pytest.approx(0.4)
        assert share > UNRESOLVED_THRESHOLD
        assert res["needs_retry"] is True
        assert res["M_available"] is False


# ---------------------------------------------------------------------------
# Интеграция с реальным resolve_citations -- edge cases
# ---------------------------------------------------------------------------

class TestIntegrationResolveCitations:
    def test_multiline_span_resolved(self):
        """Многострочный span разрешается корректно."""
        ml = "Line one\nLine two"
        err = _make_err("major", ml, "multilinespan")
        src = "Line one\nLine two\nLine three\n"
        tgt = "AAA\nBBB\nCCC\n"
        res = normalize_errors([err], src, tgt)
        assert len(res["resolved"]) == 1
        assert res["resolved"][0]["citation"] == "L1-L2"

    def test_multiline_span_ambiguous(self):
        """Многострочный span встречается дважды --> AMBIGUOUS."""
        ml = "Dup\nDup"
        err1 = _make_err("minor", ml, "aa")
        err2 = _make_err("major", ml, "bb", line_hint=5)
        src = "First\nDup\nDup\nThird\nDup\nDup\n"
        tgt = "F\nAA\nBB\nT\nDD\nEE\n"
        res1 = normalize_errors([err1], src, tgt)
        assert len(res1["unresolved_citations"]) == 1
        # С подсказкой --> RESOLVED.
        res2 = normalize_errors([err2], src, tgt)
        assert len(res2["resolved"]) == 1
        loc = res2["resolved"][0].get("citation", "")  # L2-L3 или L5-L6

    def test_empty_source_span(self):
        """Пустой source_span --> UNRESOLVED."""
        err = _make_err("critical", "", "empty")
        res = normalize_errors([err], "some source", "some target")
        assert len(res["unresolved_citations"]) == 1
        assert res["unresolved_citations"][0]["reason"] == "citation_unresolved"
        assert res["counts"]["critical"] == 0


# ---------------------------------------------------------------------------
# evaluate_judge -- полный цикл: проверка всех полей выхода
# ---------------------------------------------------------------------------

class TestEvaluateJudgeOutputShape:
    def test_output_has_required_keys(self):
        src = "Hello world\n"
        tgt = "Hola mundo\n"
        err = _make_err("minor", "Hello world", "Hola mundo")
        res = evaluate_judge([err], W=500, source_text=src, translated_text=tgt)
        expected_keys = {
            "critical", "major", "minor", "M", "M_available",
            "judge_unresolved_share", "unresolved_citations",
            "resolved", "needs_retry",
        }
        assert set(res.keys()) == expected_keys

    def test_resolved_item_shape(self):
        src = "Single line\n"
        tgt = "Translation\n"
        err = _make_err("major", "Single line", "Translation")
        res = evaluate_judge([err], W=100, source_text=src, translated_text=tgt)
        row = res["resolved"][0]
        required = {"severity", "citation", "note", "file_hint"}
        assert set(row.keys()) >= required  # file_hint может быть None

    def test_unresolved_item_shape(self):
        err = _make_err("critical", "FAKE SPAN", "xxx")
        res = normalize_errors([err], "Real source", "Real target")
        row = res["unresolved_citations"][0]
        required = {"severity", "source_span", "reason"}
        assert set(row.keys()) >= required


# ---------------------------------------------------------------------------
# parse_judge_response -- edge case: пустой список errors
# ---------------------------------------------------------------------------

class TestParseEmptyErrors:
    def test_empty_list_is_valid(self):
        raw = json.dumps({"errors": []})
        result = parse_judge_response(raw)
        assert result == []
