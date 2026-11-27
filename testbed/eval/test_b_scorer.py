# -*- coding: utf-8 -*-
"""Тесты модуля b_scorer — постобработка ответа B-оценщика."""

import copy
import json
import tempfile
from pathlib import Path
from typing import Dict, Any

import pytest

from testbed.eval.b_scorer import (
    BResult,
    parse_b_response,
    score_b,
    validate_scores,
)


# ===================================================================
# Хелперы для создания временных файлов с содержимым оригинала
# ===================================================================

def _mksource(lines: list[str]) -> str:
    """Записать список строк во временный файл и вернуть путь."""
    tmp = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", suffix=".md", delete=False,
    )
    tmp.write("\n".join(lines))
    tmp.close()
    return tmp.name


SOURCE_WITH_TEXT: list[str] = [
    "Это исходный текст документа.",
    "Здесь содержится несколько предложений.",
    "Некоторые строки повторяются.",
    "Некоторые строки повторяются.",  # второе вхождение → AMBIGUOUS при совпадении spans
    "Уникальная строка без повторов.",
]


# ===================================================================
# validate_scores
# ===================================================================

class TestValidateScores:
    """Публичная функция validate_scores(B1, B2, B3, B4)."""

    def test_all_valid(self):
        """Все оценки допустимы: 0..3."""
        for i in range(4):
            for v in (0, 1, 2, 3):
                args = [0, 0, 0, 0]
                args[i] = v
                validate_scores(*args)  # не должен бросать

    def test_invalid_4(self):
        """Оценка == 4 → ValueError."""
        pytest.raises(ValueError, validate_scores, 4, 0, 0, 0)

    def test_invalid_negative(self):
        """Оценка == -1 → ValueError."""
        pytest.raises(ValueError, validate_scores, -1, 0, 0, 0)

    def test_invalid_float(self):
        """Оценка == 3.5 → ValueError."""
        pytest.raises(ValueError, validate_scores, 3.5, 0, 0, 0)

    def test_invalid_string(self):
        """Оценка == 'two' → ValueError."""
        pytest.raises(ValueError, validate_scores, "two", 0, 0, 0)

    def test_boolean_true(self):
        """bool(True) == 1, но логический тип запрещён → ValueError."""
        with pytest.raises(ValueError):
            validate_scores(True, 0, 0, 0)

    def test_boolean_false(self):
        """bool(False) == 0, но логический тип запрещён → ValueError."""
        with pytest.raises(ValueError):
            validate_scores(False, 0, 0, 0)

    def test_one_valid_others_invalid(self):
        """Допустимая оценка на одном месте, invalid на другом."""
        pytest.raises(ValueError, validate_scores, 2, "x", 0, 0)
        pytest.raises(ValueError, validate_scores, 2, None, 0, 0)


# ===================================================================
# parse_b_response
# ===================================================================

class TestParseBResponse:
    """parse_b_response(raw: str) -> dict со значениями B1..B4 + опционально evidence."""

    def _make_json(self, **kw) -> str:
        data = {"B1": 0, "B2": 0, "B3": 0, "B4": 0, "evidence": []}
        data.update(kw)
        return json.dumps(data, ensure_ascii=False)

    def test_pure_json(self):
        raw = self._make_json(B1=3, B2=2, B3=2, B4=3)
        result = parse_b_response(raw)
        assert result["B1"] == 3
        assert result["B2"] == 2
        assert result["B3"] == 2
        assert result["B4"] == 3
        assert result["evidence"] == []

    def test_code_fence(self):
        """Обрамление ```json … ``` корректно обрабатывается."""
        raw = ("```json\n" + self._make_json(B1=1, B2=0) + "\n```\n")
        result = parse_b_response(raw)
        assert result["B1"] == 1
        assert result["B2"] == 0

    def test_garbage_around(self):
        """Мусор вокруг JSON (заголовки, комментарии) — отбрасывается."""
        raw = (
            "Вот ответ оценщика:\n"
            + self._make_json(B1=0, B2=1, B3=2, B4=3) + "\nКонец."
        )
        result = parse_b_response(raw)
        assert result["B1"] == 0
        assert result["B2"] == 1
        assert result["B3"] == 2
        assert result["B4"] == 3

    def test_missing_B1(self):
        """Отсутствие поля B1 → ValueError."""
        raw = self._make_json()
        raw = raw.replace('"B1": 0', "").replace(',"B2"', ",\"B2\"")
        # Удаляем B1 из JSON
        raw2 = '{"B2": 0, "B3": 0, "B4": 0}'
        pytest.raises(ValueError, parse_b_response, raw2)

    def test_B2_out_of_range(self):
        """Значение за пределами 0..3 → ValueError."""
        raw = self._make_json(B2=5)
        pytest.raises(ValueError, parse_b_response, raw)

    def test_evidence_absent(self):
        """Если evidence вообще нет — возвращается []."""
        raw = '{"B1": 1, "B2": 1, "B3": 1, "B4": 1}'
        result = parse_b_response(raw)
        assert result["evidence"] == []

    def test_evidence_present(self):
        """Evidence-массив передаётся без изменений."""
        raw = (
            '{"B1": 2, "B2": 2, "B3": 2, "B4": 2, '
            '"evidence": [{"criterion":"B1","note":"ok"}]}'
        )
        result = parse_b_response(raw)
        assert len(result["evidence"]) == 1

    def test_B1_as_string(self):
        """Строковое значение B1 → ValueError."""
        raw = self._make_json(**{"B1": "three"})
        pytest.raises(ValueError, parse_b_response, raw)

    def test_empty_string(self):
        """Пустая строка → ValueError (невозможно распарсить JSON)."""
        pytest.raises(ValueError, parse_b_response, "")


# ===================================================================
# score_b — reference_present=False
# ===================================================================

class TestScoreBNa:
    """Блок с no-reference: всегда B_na=True."""

    def test_b_na_when_no_reference(self):
        raw_resp = '{"B1": 3, "B2": 2, "B3": 2, "B4": 3}'
        res = score_b(
            raw_resp, "", "", reference_present=False,
        )
        assert res.B_na is True
        assert res.score is None

    def test_frontmatter_score_none_for_na(self):
        raw_resp = '{"B1": 3, "B2": 2, "B3": 2, "B4": 3}'
        res = score_b(
            raw_resp, "", "", reference_present=False,
        )
        fm = res.as_frontmatter()
        assert fm["B_na"] is True
        assert fm["score"] is None


# ===================================================================
# score_b — нормальный случай (reference_present=True)
# ===================================================================

class TestScoreBNormal:
    """С эталоном: проверяем оценку, разрешение цитат, B_na."""

    def _raw(self, **kw) -> str:
        d: Dict[str, Any] = {
            "B1": 3, "B2": 3, "B3": 3, "B4": 3, "evidence": [],
        }
        d.update(kw)
        return json.dumps(d, ensure_ascii=False)

    def test_all_three_evidence_unique_resolved(self):
        """Все 3 evidence уникальны и разрешены → B_na False, share=0."""
        src = _mksource(SOURCE_WITH_TEXT)
        try:
            raw = (
                '{"B1": 2, "B2": 2, "B3": 2, "B4": 3, "evidence": ['
                '{"criterion":"B1","source_span":"Это исходный текст документа.","translated_span":"This is source text.",'
                '"line_hint":1,"note":"minor difference"},'
                '{"criterion":"B2","source_span":"Некоторые строки повторяются.","translated_span":"Some lines are repeated.",'
                '"line_hint":3,"note":""},'
                '{"criterion":"B3","source_span":"Уникальная строка без повторов.","translated_span":"Unique line without repeats.",'
                '"line_hint":5,"note":""}'
                "]}"
            )
            res = score_b(raw, src, "translated", reference_present=True)
            assert res.B_na is False
            assert res.score == 9
            assert res.unresolved_share == 0.0
            # Все evidence должны быть RESOLVED с citation Lx-Ly
            for e in res.evidence:
                assert "L" in e.get("citation", ""), f"expected citation, got {e}"
            assert len(res.evidence) == 3
        finally:
            Path(src).unlink(missing_ok=True)

    def test_evidence_empty_share_zero(self):
        """Пустой evidence → share 0, B_na False."""
        raw = self._raw(B1=3, B2=3, B3=3, B4=3)
        res = score_b(raw, "", "", reference_present=True)
        assert res.B_na is False
        assert res.score == 12
        assert res.unresolved_share == 0.0
        assert res.evidence == []

    def test_unknown_span_unresolved(self):
        """Evidence с неизвестным span → UNRESOLVED."""
        src = _mksource(["Есть такая строка."])
        try:
            raw = (
                '{"B1": 1, "B2": 1, "B3": 1, "B4": 1, "evidence": ['
                '{"criterion":"B1","source_span":"Этого текста нигде нет.","translated_span":"missing",'
                '"line_hint":1,"note":"not found"}]}'
            )
            res = score_b(raw, src, "t", reference_present=True)
            assert res.B_na is True  # 1/1 = 1.0 > 0.20
            assert res.unresolved_share == 1.0
            assert res.evidence == []  # только RESOLVED остаются
            assert len(res.unresolved_citations) == 1
        finally:
            Path(src).unlink(missing_ok=True)

    def test_one_of_two_unresolved(self):
        """1 из 2 неразрешён → share 0.5 → B_na True."""
        src = _mksource(["Есть такая строка."])
        try:
            raw = (
                '{"B1": 2, "B2": 2, "B3": 2, "B4": 2, "evidence": ['
                '{"criterion":"B1","source_span":"Есть такая строка.","translated_span":"exists",'
                '"line_hint":1,"note":"ok"},'
                '{"criterion":"B2","source_span":"Нет такой строки.","translated_span":"absent",'
                '"line_hint":2,"note":"bad"}]}'
            )
            res = score_b(raw, src, "t", reference_present=True)
            assert res.B_na is True  # 1/2 = 0.5 > 0.20
            assert res.unresolved_share == 0.5
            assert len(res.evidence) == 1  # только resolved прошли
            assert len(res.unresolved_citations) == 1
        finally:
            Path(src).unlink(missing_ok=True)

    def test_share_exactly_threshold(self):
        """Доля ровно threshold (0.20, т.е. 1 из 5) → НЕ > 0.20 → B_na False."""
        src_lines = ["Строка {}".format(i) for i in range(6)]
        src = _mksource(src_lines)
        try:
            evs = []
            for i in range(5):
                criterion = ["B1", "B2", "B3", "B4", "B1"][i % 5]
                if i == 0:
                    # неразрешённый
                    span = "НЕТ ТАКОЙ СТРОКИ {}".format(i)
                else:
                    span = "Строка {}".format(i)
                evs.append({
                    "criterion": criterion,
                    "source_span": span,
                    "translated_span": "trans",
                    "line_hint": i + 1,
                    "note": "test",
                })
            raw = json.dumps({
                "B1": 2, "B2": 2, "B3": 2, "B4": 2, "evidence": evs,
            }, ensure_ascii=False)
            res = score_b(raw, src, "t", reference_present=True)
            assert res.B_na is False  # 1/5 = 0.20, NOT > 0.20
            assert res.unresolved_share == 0.20
            assert len(res.evidence) == 4
        finally:
            Path(src).unlink(missing_ok=True)

    def test_share_above_threshold(self):
        """Доля > threshold (2 из 5 = 0.40) → B_na True."""
        src_lines = ["Строка {}".format(i) for i in range(6)]
        src = _mksource(src_lines)
        try:
            evs = []
            for i in range(5):
                criterion = ["B1", "B2", "B3", "B4", "B1"][i % 5]
                if i < 2:
                    span = "НЕТ ТАКОЙ СТРОКИ {}".format(i)
                else:
                    span = "Строка {}".format(i)
                evs.append({
                    "criterion": criterion,
                    "source_span": span,
                    "translated_span": "trans",
                    "line_hint": i + 1,
                    "note": "test",
                })
            raw = json.dumps({
                "B1": 2, "B2": 2, "B3": 2, "B4": 2, "evidence": evs,
            }, ensure_ascii=False)
            res = score_b(raw, src, "t", reference_present=True)
            assert res.B_na is True  # 2/5 = 0.40 > 0.20
            assert res.unresolved_share == 0.40
            assert len(res.evidence) == 3  # только resolved
        finally:
            Path(src).unlink(missing_ok=True)

    def test_duplicate_source_span_in_evidence(self):
        """Два evidence с одинаковым source_span: resolve_citations вызывает
        функцию дважды; результаты независимы. Вхождения могут быть
        AMBIGUOUS из-за повторов в source."""
        src = _mksource(SOURCE_WITH_TEXT)  # есть дубликат «Некоторые строки повторяются.»
        try:
            dup_span = "Некоторые строки повторяются."  # встречается в строках 3 и 4
            raw = (
                '{"B1": 2, "B2": 2, "B3": 2, "B4": 2, "evidence": ['
                '{"criterion":"B1","source_span":"' + dup_span + '","translated_span":"A",'
                '"line_hint":3,"note":""},'
                '{"criterion":"B2","source_span":"' + dup_span + '","translated_span":"B",'
                '"line_hint":3,"note":""},'
                '{"criterion":"B3","source_span":"Уникальная строка без повторов.","translated_span":"C",'
                '"line_hint":5,"note":""}]}'
            )
            res = score_b(raw, src, "t", reference_present=True)
            # line_hint=3 выбирает первое вхождение → RESOLVED для обоих дубликатов
            # Уникальная строка тоже RESOLVED → все 3 resolved
            assert res.B_na is False
            assert res.unresolved_share == 0.0
            assert len(res.evidence) == 3
        finally:
            Path(src).unlink(missing_ok=True)


# ===================================================================
# BResult.as_frontmatter
# ===================================================================

class TestBResultAsFrontmatter:
    """Формат frontmatter-вывода."""

    def test_normal_format(self):
        r = BResult(B1=3, B2=2, B3=2, B4=3,
                     score=10, B_na=False, unresolved_share=0.0,
                     unresolved_citations=[], evidence=[])
        fm = r.as_frontmatter()
        assert fm == {
            "B1": 3, "B2": 2, "B3": 2, "B4": 3,
            "score": "10/12",
        }

    def test_na_format(self):
        r = BResult(B1=0, B2=0, B3=0, B4=0,
                     score=None, B_na=True, unresolved_share=1.0,
                     unresolved_citations=["L1-L2"], evidence=[])
        fm = r.as_frontmatter()
        assert fm["B_na"] is True
        assert fm["score"] is None
        assert "B1" not in fm  # при B_na остальные null / отсутствуют

    def test_max_score(self):
        r = BResult(B1=3, B2=3, B3=3, B4=3,
                     score=12, B_na=False, unresolved_share=0.0,
                     unresolved_citations=[], evidence=[])
        fm = r.as_frontmatter()
        assert fm["score"] == "12/12"

    def test_min_score(self):
        r = BResult(B1=0, B2=0, B3=0, B4=0,
                     score=0, B_na=False, unresolved_share=0.0,
                     unresolved_citations=[], evidence=[])
        fm = r.as_frontmatter()
        assert fm["score"] == "0/12"


# ===================================================================
# Интеграция с реальным resolve_citations
# ===================================================================

class TestIntegrationWithResolveCitations:
    """Интеграция: используем реальные resolve_citations, не мокируя их."""

    def test_full_pipeline_resolved(self):
        """Полный цикл: source → evidence → resolve → score."""
        src_lines = [
            "Hello world.",
            "How are you?",
            "Goodbye.",
        ]
        src = _mksource(src_lines)
        try:
            raw = (
                '{"B1": 3, "B2": 3, "B3": 3, "B4": 3, "evidence": ['
                '{"criterion":"B1","source_span":"Hello world.","translated_span":"Привет мир.",'
                '"line_hint":1,"note":"perfect translation"},'
                '{"criterion":"B2","source_span":"How are you?","translated_span":"Как дела?",'
                '"line_hint":2,"note":""},'
                '{"criterion":"B3","source_span":"Goodbye.","translated_span":"Прощай.",'
                '"line_hint":3,"note":""}]}'
            )
            res = score_b(raw, src, "translated", reference_present=True)
            assert res.B_na is False
            assert res.score == 12
            assert res.unresolved_share == 0.0
            assert len(res.evidence) == 3
            # Проверим, что в evidence есть citation вида Lx-Ly
            for e in res.evidence:
                assert "citation" in e
                assert "L" in e["citation"]
        finally:
            Path(src).unlink(missing_ok=True)

    def test_ambiguous_resolution_via_line_hint(self):
        """Дублирующийся span: line_hint разбивает неоднозначность."""
        src_lines = [
            "Repeat line.",
            "Other line.",
            "Repeat line.",
        ]
        src = _mksource(src_lines)
        try:
            dup = "Repeat line."
            raw = (
                '{"B1": 2, "B2": 2, "B3": 2, "B4": 2, "evidence": ['
                '{"criterion":"B1","source_span":"' + dup + '","translated_span":"first occurrence",'
                '"line_hint":1,"note":"first match"},'
                '{"criterion":"B2","source_span":"' + dup + '","translated_span":"second occurrence",'
                '"line_hint":3,"note":"second match"}]}'
            )
            res = score_b(raw, src, "translated", reference_present=True)
            assert res.B_na is False  # оба resolved через line_hint
            assert res.unresolved_share == 0.0
            assert len(res.evidence) == 2
        finally:
            Path(src).unlink(missing_ok=True)

    def test_ambiguous_without_hint(self):
        """Дублирующийся span без line_hint → AMBIGUOUS → unresolved."""
        src_lines = [
            "Repeat line.",
            "Other line.",
            "Repeat line.",
        ]
        src = _mksource(src_lines)
        try:
            dup = "Repeat line."
            raw = (
                '{"B1": 2, "B2": 2, "B3": 2, "B4": 2, "evidence": ['
                '{"criterion":"B1","source_span":"' + dup + '","translated_span":"dup",'
                '"line_hint":null,"note":"no hint to disambiguate"}]}'
            )
            res = score_b(raw, src, "translated", reference_present=True)
            assert res.B_na is True  # 1 unresolved from 1 = 1.0
            assert res.unresolved_share == 1.0
            assert len(res.evidence) == 0  # AMBIGUOUS исключён из evidence
            assert len(res.unresolved_citations) == 1
        finally:
            Path(src).unlink(missing_ok=True)

    def test_custom_unresolved_threshold(self):
        """Пользовательский порог unresolved_threshold."""
        src = _mksource(["Строка одна."])
        try:
            raw = (
                '{"B1": 2, "B2": 2, "B3": 2, "B4": 2, "evidence": ['
                '{"criterion":"B1","source_span":"НЕ НАЙДЕНО А","translated_span":"A",'
                '"line_hint":1,"note":""},'
                '{"criterion":"B2","source_span":"НЕ НАЙДЕНО Б","translated_span":"B",'
                '"line_hint":1,"note":""}]}'
            )
            # Порог 0.50 → 2/2 = 1.0 > 0.50 → B_na
            res_hi = score_b(raw, src, "t", reference_present=True, unresolved_threshold=0.50)
            assert res_hi.B_na is True

            # Порог 1.00 → 1.0 NOT > 1.0 → B_na False
            res_lo = score_b(raw, src, "t", reference_present=True, unresolved_threshold=1.00)
            assert res_lo.B_na is False

            # Порог 0.99 → 1.0 > 0.99 → B_na True
            res_med = score_b(raw, src, "t", reference_present=True, unresolved_threshold=0.99)
            assert res_med.B_na is True
        finally:
            Path(src).unlink(missing_ok=True)

    def test_passing_raw_dict_instead_of_string(self):
        """score_b принимает dict или строку (JSON)."""
        src = _mksource(["Строка тест."])
        try:
            raw_dict = {"B1": 3, "B2": 3, "B3": 3, "B4": 3, "evidence": [
                {"criterion": "B1", "source_span": "Строка тест.", "translated_span": "text", "line_hint": 1, "note": ""},
            ]}
            res = score_b(raw_dict, src, "t", reference_present=True)
            assert res.B_na is False
            assert res.score == 12
        finally:
            Path(src).unlink(missing_ok=True)


# ===================================================================
# Дополнительные пограничные случаи
# ===================================================================

class TestEdgeCases:
    """Различные edge-кейсы."""

    def test_evidence_with_none_line_hint_field(self):
        """line_hint может отсутствовать в словаре evidence."""
        src = _mksource(["Линия номер один."])
        try:
            raw = (
                '{"B1": 1, "B2": 1, "B3": 1, "B4": 1, "evidence": ['
                '{"criterion":"B1","source_span":"Линия номер один.","translated_span":"line one",\n'
                '"note":"no line_hint provided"}]}'
            )
            res = score_b(raw, src, "t", reference_present=True)
            assert res.B_na is False
            assert res.score == 4
        finally:
            Path(src).unlink(missing_ok=True)

    def test_parse_b_response_preserves_evidence_items(self):
        """Evidence элементы целиком переносятся в результат."""
        raw = (
            '{"B1": 2, "B2": 1, "B3": 3, "B4": 0, "evidence": ['
            '{"criterion":"B1","source_span":"src","translated_span":"trn",\n'
            '"line_hint":7,"note":"reason A"},'
            '{"criterion":"B3","source_span":"","translated_span":"","line_hint":null,"note":"empty span"}]}'
        )
        result = parse_b_response(raw)
        assert len(result["evidence"]) == 2
        assert result["evidence"][0]["note"] == "reason A"
        assert result["evidence"][0]["line_hint"] == 7
        assert result["evidence"][1]["note"] == "empty span"

    def test_validate_scores_all_same(self):
        """Все четыре оценки одинаковы — ок."""
        validate_scores(0, 0, 0, 0)
        validate_scores(1, 1, 1, 1)
        validate_scores(3, 3, 3, 3)

    def test_multiple_invalid_raises_on_first(self):
        """Multiple invalid arguments — ValueError поднимается."""
        with pytest.raises(ValueError):
            validate_scores(5, -1, 3.5, "x")

    def test_score_b_returns_correct_unresolved_citations(self):
        """unresolved_citations содержит citation ключи неразрешённых."""
        src = _mksource(["Текст здесь."])
        try:
            raw = (
                '{"B1": 2, "B2": 2, "B3": 2, "B4": 2, "evidence": ['
                '{"criterion":"B1","source_span":"Отсутствует текст 1","translated_span":"A",'
                '"line_hint":1,"note":"not found"},'
                '{"criterion":"B2","source_span":"Текст здесь.","translated_span":"text",'
                '"line_hint":1,"note":"ok"},'
                '{"criterion":"B3","source_span":"Отсутствует текст 2","translated_span":"C",'
                '"line_hint":1,"note":"not found"}]}'
            )
            res = score_b(raw, src, "t", reference_present=True)
            assert res.B_na is True
            assert len(res.unresolved_citations) == 2
            for uc in res.unresolved_citations:
                assert isinstance(uc, str)
                assert len(uc) > 0
        finally:
            Path(src).unlink(missing_ok=True)


def test_score_b_accepts_source_as_text_not_path():
    """score_b задокументирован как «путь ИЛИ строка». Реальный вызов из
    evaluate_run передаёт ТЕКСТ (не путь). Раньше это падало: resolve_citations
    получал большой текст как путь → OSError(ENAMETOOLONG). Регрессия:
    источник — большой текст, evidence с разрешимым спаном → B считается."""
    src_text = ("# Заголовок\n\nПервое предложение оригинала.\n\n"
                "Второе предложение с уникальным термином здесь.\n\n"
                "Заключение оригинала.\n")
    raw = (
        '{"B1": 3, "B2": 2, "B3": 3, "B4": 3, "evidence": ['
        '{"criterion":"B2","source_span":"Второе предложение с уникальным термином здесь.",'
        '"translated_span":"Second sentence.","note":"пропуск"}]}'
    )
    res = score_b(raw, src_text, "Second sentence.\n", reference_present=True)
    assert res.B_na is False
    assert res.B2 == 2
    assert res.score == 11  # 3+2+3+3
    # единственное evidence разрешено (SPAN есть в тексте) → неразрешённых нет
    assert res.unresolved_share == 0.0
