# -*- coding: utf-8 -*-
"""Тесты для term_f1.py -- терминологическая точность T (§5.2 SPECIFICATION)."""

from __future__ import annotations

import math

import pytest

from testbed.eval.term_f1 import (
    build_reference_base,
    compute_T,
    parse_renderings,
    _en_lemmatize,
    _ru_lemmatize,
    _lemma_of,
    _count_non_overlapping,
)


def is_close(a, b, rel_tol=1e-9):
    return math.isclose(a, b, rel_tol=rel_tol)


# ═══════════════════ Утилитные helpers ═══════════════════

_TAB = "\t"


def _gloss_row(src, tgt, alts="", anti="", src_alts=""):
    return f"{src}{_TAB}{tgt}{_TAB}{alts}{_TAB}{anti}{_TAB}{src_alts}"


def _make_gloss(rows):
    """Создать текст глоссария из строк списка."""
    return "\n".join(rows) + "\n"


def _single_row(src, tgt, alts="", anti="", src_alts=""):
    """Одна словарная статья в виде одного элемента списка."""
    return [_gloss_row(src, tgt, alts, anti, src_alts)]


# ═══════════════════ Тест 1: 10 записей n_e=1 ═══════════════════

class TestMetricTenEntriesOneDeclaredBad:
    def test_tp9_fp1_fn1_t_eq_0_9(self):
        # 10 записей n_e=1, одна переведена неканоническим
        # рендерингом -> TP=9, FP=1, FN=1, P=R=0.9, T=0.90
        gloss_rows = [
            _gloss_row("pull", "запрос"),
            _gloss_row("merge", "объединение"),
            _gloss_row("commit", "коммит"),
            _gloss_row("push", "отправка"),
            _gloss_row("branch", "ветка"),
            _gloss_row("stash", "запас"),
            _gloss_row("rebase", "переоснование"),
            _gloss_row("checkout", "выгрузка"),
            _gloss_row("fetch", "получка"),
            _gloss_row("clone", "клон"),
        ]

        base = build_reference_base(_make_gloss(gloss_rows))
        assert len(base) == 10

        orig_words = ["pull", "merge", "commit", "push", "branch",
                       "stash", "rebase", "checkout", "fetch", "clone"]
        source = " ".join(orig_words)

        trans_words = ["запрос", "объединение", "коммит", "wrongrend",
                       "ветка", "запас", "переоснование",
                       "выгрузка", "получка", "клон"]
        translated = " ".join(trans_words)

        result = compute_T(
            source_text=source,
            translated_text=translated,
            direction="en2ru",
            reference_base=base,
            renderings={"push": ["wrongrend"]},
        )

        assert result["TP"] == 9
        assert result["FP"] == 1
        assert result["FN"] == 1
        assert is_close(result["P"], 0.9, rel_tol=1e-9)
        assert is_close(result["R"], 0.9, rel_tol=1e-9)
        assert is_close(result["T"], 0.9, rel_tol=1e-9)


# ═══════════════════ Тест 2: один термин, неканонический ═══════════════════

class TestSingleEntryWrongRendering:
    def test_single_entry_wrong_rendering_t_equals_zero(self):
        # Одна запись, переведённая неканоническим заявленным
        # рендерингом -> TP=0 -> T=0
        base = build_reference_base(_make_gloss(_single_row("commit", "коммит")))
        result = compute_T(
            source_text="executed commit today",
            translated_text="выполнил коммитмистификация сегодня",
            direction="en2ru",
            reference_base=base,
            renderings={"commit": ["коммитмистификация"]},
        )
        assert result["TP"] == 0
        assert is_close(result["T"], 0.0, rel_tol=1e-9)


# ═══════════════════ Тест 3: все верно ═══════════════════

class TestAllCorrect:
    def test_all_correct(self):
        # Все верны -> T=1, T_na=False, FP=FN=0
        base = build_reference_base(_make_gloss(_single_row("commit", "коммит")))
        result = compute_T(
            source_text="executed commit",
            translated_text="выполнил коммит",
            direction="en2ru",
            reference_base=base,
        )
        assert is_close(result["T"], 1.0, rel_tol=1e-9)
        assert result["T_na"] is False
        assert result["FP"] == 0
        assert result["FN"] == 0


# ═══════════════════ Тест 4: нет термина в прозе ═══════════════════

class TestNoTermsInProse:
    def test_no_terms_in_prose(self):
        # Ни одного термина в прозе -> T=1, T_na=True, P=R=None
        base = build_reference_base(_make_gloss(_single_row("commit", "коммит")))
        result = compute_T(
            source_text="абракадабра нет слов",
            translated_text="пустой текст без смысла",
            direction="en2ru",
            reference_base=base,
        )
        assert result["T"] == 1.0
        assert result["T_na"] is True
        assert result["P"] is None
        assert result["R"] is None


# ═══════════════════ Тест 5: anti ═══════════════════

class TestAntiUsed:
    def test_anti_causes_fp(self):
        # Использован anti -> w_e>0, term_fp_anti>0
        base = build_reference_base(
            _make_gloss([_gloss_row("request", "запрос", "", "commits")])
        )
        result = compute_T(
            source_text="я вижу request",
            translated_text="на экране commits и ещё commits",
            direction="en2ru",
            reference_base=base,
        )
        print(f"entry n/c/w/d: {result['entries']}")
        assert result["term_fp_anti"] > 0


# ═══════════════════ Тест 6: RU-формы ═══════════════════

class TestRussianForms:
    def test_russian_forms_count(self):
        # Запись хранится в ориентации en→ru ('commit' → 'коммит'); при
        # ru2en поверхностью оригинала служит tgt (находка тестового
        # прогона 2026-11-27, EVAL_IMPROVEMENT_PLAN §1.1).
        # 'сделал коммита' + 'два коммита' -> n_e=2
        base = build_reference_base(_make_gloss(_single_row("commit", "коммит")))
        source = "сделал коммита и два коммита"
        result = compute_T(
            source_text=source,
            translated_text="did commit",
            direction="ru2en",
            reference_base=base,
        )
        entry = result["entries"][0]
        assert entry["n"] == 2, f"n={entry['n']}"
        assert entry["c"] == 1
        assert entry["src"] == "коммит"


# ═══════════════════ Тест 6b: симметрия направлений ═══════════════════

class TestDirectionSymmetry:
    """Один и тот же глоссарий (хранится en→ru), зеркальные прогоны
    дают сопоставимые T. Регрессия на баг ориентации (план §1.1): раньше
    для ru2en английские поверхности искали в русском оригинале → T=0.0
    при P=R=0 на терминологически чистом переводе."""

    GLOSS = _make_gloss([
        _gloss_row("pull request", "запрос на слияние"),
        _gloss_row("commit", "коммит", src_alts="commits"),
        _gloss_row("branch", "ветка"),
    ])

    def test_mirror_runs_same_T(self):
        base = build_reference_base(self.GLOSS)
        en = "the pull request and the commit updated every branch"
        ru = "запрос на слияние и коммит обновили каждую ветку"

        f = compute_T(en, ru, "en2ru", base)
        r = compute_T(ru, en, "ru2en", base)

        assert f["T_na"] is False and r["T_na"] is False
        assert is_close(f["T"], 1.0)
        assert is_close(r["T"], 1.0), f"зеркальный ru2en T={r['T']}, entries={r['entries']}"
        assert f["TP"] == r["TP"] == 3
        assert f["FP"] == r["FP"] == 0
        assert f["FN"] == r["FN"] == 0

    def test_ru2en_missing_canonical_is_low_not_garbage(self):
        # Термины в русском оригинале есть, канона в переводе нет:
        # n_e считаются по РУССКИМ поверхностям (не по английским, как раньше)
        base = build_reference_base(self.GLOSS)
        ru = "запрос на слияние и коммит обновили каждую ветку"
        r = compute_T(ru, "the thing updated everything", "ru2en", base)
        assert r["T"] == 0.0
        assert r["TP"] == 0 and r["FN"] == 3
        srcs = {e["src"] for e in r["entries"]}
        assert srcs == {"запрос на слияние", "коммит", "ветка"}

    def test_ru2en_uses_alt_sides_symmetrically(self):
        # alts — варианты ПЕРЕВОДА (ru), src_alts — варианты ТЕРМИНА (en)
        # (контракт glossary_parse). Для ru2en оригинал RU → его поверхностями
        # служат tgt ∪ alts; перевод EN → src ∪ src_alts.
        base = build_reference_base(_make_gloss([
            _gloss_row("commit", "коммит", alts="коммитик", src_alts="commits")
        ]))
        r = compute_T(
            "сделали коммитик вчера",
            "did commits yesterday",
            "ru2en",
            base,
        )
        entry = r["entries"][0]
        assert entry["n"] == 1 and entry["c"] == 1
        assert is_close(r["T"], 1.0)

    def test_ru2en_ignores_anti(self):
        # anti — не-переводы русской стороны (для en→ru); в английском
        # переводе их искать бессмысленно → w_e=0 даже при вхождении
        base = build_reference_base(_make_gloss([
            _gloss_row("request", "запрос", anti="запросы")
        ]))
        r = compute_T("вижу запрос", "I see requests", "ru2en", base)
        assert r["term_fp_anti"] == 0
        entry = r["entries"][0]
        assert entry["w"] == 0

    def test_ru2en_renderings_keyed_by_source_side(self):
        # Ключ ## Renderings — «точная форма оригинала» (контракт
        # decisions.md): для ru2en это русская форма.
        base = build_reference_base(_make_gloss(_single_row("commit", "коммит")))
        r = compute_T(
            "сделали коммит вчера",
            "did commitmystification yesterday",
            "ru2en",
            base,
            renderings={"коммит": ["commitmystification"]},
        )
        assert r["term_fp_declared"] == 1
        assert r["FP"] == 1
        assert r["TP"] == 0



# ═══════════════════ Тест 7: EN plurals ═══════════════════

class TestEnPluralsSameLemma:
    def test_commits_and_commit_same_lemma(self):
        # commits и commit -- одна лемма, оба находятся в оригинале
        base = build_reference_base(_make_gloss(_single_row("commit", "коммит")))
        source = "commit and commits appeared"
        result = compute_T(
            source_text=source,
            translated_text="появился коммит",
            direction="en2ru",
            reference_base=base,
        )
        entry = result["entries"][0]
        assert entry["n"] == 2, f"n={entry['n']}, ожидаю два токена"


# ═══════════════════ Тест 8: multiword overlap ═══════════════════

class TestMultiwordOverlap:
    def test_multiword_blocks_single(self):
        # Multiword 'pull request' перекрывает 'request'.
        from testbed.eval.prose_words import prose_word_tokens

        tokens = prose_word_tokens("the pull request for request")
        forms = ["request", "pull request"]

        count = _count_non_overlapping(forms, tokens, "en")
        assert count == 2, f"expected 2, got {count}"


# ═══════════════════ Тест 9: Notes > glossary conflict ═══════════════════

class TestNotesConflict:
    def test_notes_overrides_glossary(self):
        # Конфликт src: NOTES > глоссарий (tgt из NOTES)
        gloss_text = _make_gloss(_single_row("commit", "старый перевод", "альт1"))
        notes = """## Термины
```terms
commit\tновый перевод
```
"""
        base = build_reference_base(gloss_text, notes)
        result = compute_T(
            source_text="executed commit",
            translated_text="выполнил новый перевод",
            direction="en2ru",
            reference_base=base,
        )
        entry = result["entries"][0]
        # 'новый перевод' -- два совпадающих токена
        assert entry["c"] >= 1


# ═══════════════════ Тест 10: Дрейф ═══════════════════

class TestDrift:
    def test_drift_two_distinct_lemmas(self):
        # >=2 различные леммы рендеринга, не все в tgt/alts -> drift>=1
        base = build_reference_base(_make_gloss(_single_row("commit", "коммит")))
        result = compute_T(
            source_text="commit happened",
            translated_text="произошло firstvariant secondvariant",
            direction="en2ru",
            reference_base=base,
            renderings={"commit": ["firstvariant", "secondvariant"]},
        )
        assert result["drift_count"] >= 1

    def test_drift_all_subset(self):
        # Все леммы <= tgt/alts -> drift_count=0
        base = build_reference_base(
            _make_gloss(_single_row("commit", "коммит", "alternate"))
        )
        result = compute_T(
            source_text="commit done",
            translated_text="сделан коммит",
            direction="en2ru",
            reference_base=base,
            renderings={"commit": ["коммит"]},
        )
        assert result["drift_count"] == 0

    def test_drift_decay(self):
        # D_drift=0.95 при 1 дрейфе
        base = build_reference_base(_make_gloss(_single_row("commit", "коммит")))
        result = compute_T(
            source_text="commit here",
            translated_text="здесь какой то",
            direction="en2ru",
            reference_base=base,
            renderings={"commit": ["разное", "вещество"]},
        )
        assert is_close(result["D_drift"], 0.95, rel_tol=1e-9)


# ═══════════════════ Тест 11: c_e > n_e ═══════════════════

class TestExtraCorrect:
    def test_extras_not_penalized(self):
        # c_e > n_e -> TP=min, не штрафуется
        base = build_reference_base(_make_gloss(_single_row("commit", "коммит")))
        result = compute_T(
            source_text="одна commit",
            translated_text="коммит коммит коммит",
            direction="en2ru",
            reference_base=base,
        )
        entry = result["entries"][0]
        assert entry["n"] == 1
        assert entry["c"] == 3
        assert result["TP"] == 1
        assert result["FN"] == 0


# ═══════════════════ Тест 12: unaccounted ═══════════════════

class TestUnaccounted:
    def test_unaccounted_flag(self):
        # n_e=2, c_e=0, w_e=0, d_e=0 -> unaccounted содержит src
        base = build_reference_base(_make_gloss(_single_row("commit", "коммит")))
        result = compute_T(
            source_text="выполнен commit и ещё commit",
            translated_text="ничего нет термина",
            direction="en2ru",
            reference_base=base,
        )
        entry = result["entries"][0]
        assert entry["n"] == 2
        assert entry["c"] == 0
        assert entry["w"] == 0
        assert entry["d"] == 0
        assert "commit" in result["unaccounted"]


# ═══════════════════ Тест 13: en2ru зеркально ═══════════════════

class TestEn2ruMirrored:
    def test_en2ru_direction(self):
        # en2ru: src английские, tgt русские
        base = build_reference_base(
            _make_gloss(_single_row("pull request", "запрос на слияние"))
        )
        result = compute_T(
            source_text="the pull request was merged",
            translated_text="запрос на слияние был объединён",
            direction="en2ru",
            reference_base=base,
        )
        entry = result["entries"][0]
        # 'pull request' встречается один раз -> n=1
        assert entry["n"] == 1, f"n={entry['n']}"


# ═══════════════════ Тест 14: регистронезависимость ═══════════════════

class TestCaseInsensitive:
    def test_case_insensitive_en(self):
        # Регистронезависимость EN -- COMMIT, Commit, commit равны
        base = build_reference_base(_make_gloss(_single_row("commit", "коммит")))
        result = compute_T(
            source_text="COMMIT and Commit and commit",
            translated_text="сделан коммит сделан коммит сделан коммит",
            direction="en2ru",
            reference_base=base,
        )
        entry = result["entries"][0]
        assert entry["n"] == 3, f"n={entry['n']}"


# ═══════════════════ Юнит-тесты lemmatization ═══════════════════

class TestEnLemmatize:
    def test_plural_s(self):
        assert _en_lemmatize("commits") == "commit"

    def test_plural_es(self):
        assert _en_lemmatize("requests") == "request"

    def test_singular_preserved(self):
        assert _en_lemmatize("commit") == "commit"
        assert _en_lemmatize("request") == "request"

    def test_non_plural_preserved(self):
        assert _en_lemmatize("running") == "running"


class TestRuLemmatize:
    def test_infinitive(self):
        assert _ru_lemmatize("коммит") == "коммит"

    def test_genitive_sg(self):
        assert _ru_lemmatize("коммита") == "коммит"

    def test_dative_sg(self):
        assert _ru_lemmatize("коммиту") == "коммит"


# ═══════════════════ parse_renderings ═══════════════════

class TestParseRenderings:
    def test_none_input(self):
        assert parse_renderings(None) == {}

    def test_empty_string(self):
        assert parse_renderings("") == {}

    def test_no_renderings_section(self):
        assert parse_renderings("just random text\nno heading") == {}

    def test_single_comma_sep(self):
        text = "## Renderings\n- commit: коммит, коммита\n"
        result = parse_renderings(text)
        assert result["commit"] == ["коммит", "коммита"]

    def test_single_semi_sep(self):
        text = "## Renderings\n- commit: коммит; коммита\n"
        result = parse_renderings(text)
        assert result["commit"] == ["коммит", "коммита"]

    def test_multiple_entries(self):
        text = """## Renderings
- commit: коммит, коммита
- merge: слияние, объединение
"""
        result = parse_renderings(text)
        assert len(result) == 2
        assert "commit" in result
        assert "merge" in result

    def test_dash_optional(self):
        text = "## Renderings\ncommit: коммит, коммита\n"
        result = parse_renderings(text)
        assert result["commit"] == ["коммит", "коммита"]

    def test_line_without_colon_skipped(self):
        text = """## Renderings
plain line without colon
- commit: коммит
another plain line
"""
        result = parse_renderings(text)
        assert "commit" in result
        assert len(result["commit"]) == 1

    def test_another_heading_ends_section(self):
        text = """## Renderings
- commit: коммит

## Another Section
- other: другое
"""
        result = parse_renderings(text)
        assert "commit" in result
        assert "other" not in result

    def test_multiword_key_preserved(self):
        """Регрессия (находка пилота №4): ключ со пробелом/точкой/слэшем не
        должен теряться. Раньше `^-?\\s*(\\S+)\\s*:` не матчил такие строки →
        термин молча выбрасывался (терялись Object.keys, key-value pairs,
        coerced / coerce)."""
        text = (
            "## Renderings\n"
            "- Object.keys: ключи объекта, ключей объекта\n"
            "- key-value pairs: пары ключ-значение, пар ключ-значение\n"
            "- coerced / coerce: привести, приведение типа\n"
        )
        result = parse_renderings(text)
        assert result["Object.keys"] == ["ключи объекта", "ключей объекта"]
        assert result["key-value pairs"] == ["пары ключ-значение", "пар ключ-значение"]
        assert result["coerced / coerce"] == ["привести", "приведение типа"]

    def test_multiword_rendering_not_split_on_space(self):
        """Регрессия (находка пилота №4): разделители рендерингов — только `,`
        и `;`. Многословный рендеринг не должен дробиться по пробелам.
        Раньше `re.split(r'[,\\s;]+')` резало «ключи объекта» на два."""
        text = "## Renderings\n- Object.keys: ключи объекта; ключам объекта\n"
        result = parse_renderings(text)
        assert result["Object.keys"] == ["ключи объекта", "ключам объекта"]

    def test_prose_line_in_section_ignored(self):
        """Строка прозы-описания секции (как в реальном decisions.md) не должна
        превращаться в фантомный термин. Реальное описание — предложение с `. `
        перед двоеточием: «…глоссарных решений. Каждая строка: точная форма…»."""
        text = (
            "## Renderings\n"
            "Машинно-читаемый блок. Каждая строка: точная форма оригинала, формы.\n"
            "- commit: коммит\n"
        )
        result = parse_renderings(text)
        assert list(result) == ["commit"]


# ═══════════════════ build_reference_base ═══════════════════

class TestBuildReferenceBase:
    def test_only_glossary(self):
        result = build_reference_base(_make_gloss(_single_row("commit", "коммит")))
        assert len(result) == 1
        assert result[0].src == "commit"
        assert result[0].origin == "glossary"

    def test_union_with_notes(self):
        gloss = _make_gloss(_single_row("commit", "коммит"))
        notes = """## Термины
```terms
merge\tслияние
```
"""
        result = build_reference_base(gloss, notes)
        srcs = {e.src for e in result}
        assert "commit" in srcs
        assert "merge" in srcs

    def test_notes_conflict_precedence(self):
        # При конфликте по src приоритет у NOTES
        gloss = _make_gloss(_single_row("commit", "старый перевод", "альт1"))
        notes = """## Термины
```terms
commit\tновый перевод
```
"""
        base = build_reference_base(gloss, notes)
        commit_entries = [e for e in base if e.src.lower() == "commit"]
        assert len(commit_entries) == 1
        assert commit_entries[0].tgt == "новый перевод"

    def test_duplicate_glossary_later_wins(self):
        # Последняя запись в глоссарии переписывает предыдущую
        gloss = _make_gloss([
            _gloss_row("commit", "первый", "альт1"),
            _gloss_row("commit", "второй"),
        ])
        result = build_reference_base(gloss)
        commit_entries = [e for e in result if e.src.lower() == "commit"]
        assert len(commit_entries) == 1
        assert commit_entries[0].tgt == "второй"


# ═══════════════════ matching engine ═══════════════════

class TestMatchingEngine:
    def test_simple_match(self):
        tokens = ["hello", "world"]
        assert _count_non_overlapping(["hello"], tokens, "en") == 1

    def test_no_match(self):
        tokens = ["hello", "world"]
        assert _count_non_overlapping(["foo"], tokens, "en") == 0

    def test_plural_match(self):
        tokens = ["commits", "and", "pull"]
        assert _count_non_overlapping(["commit"], tokens, "en") == 1

    def test_multiword_before_single(self):
        # Multiword имеет приоритет над single-word
        tokens = ["the", "pull", "request", "for", "request"]
        forms = ["request", "pull request"]
        count = _count_non_overlapping(forms, tokens, "en")
        assert count == 2, f"expected 2, got {count}"

    def test_case_insensitive(self):
        tokens = ["Hello", "WORLD"]
        assert _count_non_overlapping(["hello"], tokens, "en") == 1
        assert _count_non_overlapping(["world"], tokens, "en") == 1


# ═══════════════════ структура возврата compute_T ═══════════════════

class TestComputeTReturnStructure:
    def test_all_required_keys(self):
        required = {
            "T", "T_na", "P", "R", "TP", "FP", "FN",
            "term_fp_anti", "term_fp_declared",
            "drift_count", "D_drift", "unaccounted", "entries",
        }
        base = build_reference_base(_make_gloss(_single_row("commit", "коммит")))
        result = compute_T(
            source_text="test",
            translated_text="тест",
            direction="en2ru",
            reference_base=base,
        )
        assert required.issubset(set(result.keys()))

    def test_bad_direction_raises(self):
        base = build_reference_base(_make_gloss(_single_row("commit", "коммит")))
        with pytest.raises(ValueError, match="unknown direction"):
            compute_T("", "", "xx2yy", base)


# ═══════════════════ спецификация §5.2 -- пример 1 ═══════════════════

class TestSpecificationExample1:
    """10 записей n_e=1, одна != tgt -> TP=9, FP=1, FN=1, P=R=0.9, T=0.90."""

    def test_exact_values(self):
        rows = [
            _gloss_row("pull", "запрос"),
            _gloss_row("merge", "объединение"),
            _gloss_row("commit", "коммит"),
            _gloss_row("push", "отправка"),
            _gloss_row("branch", "ветка"),
            _gloss_row("stash", "запас"),
            _gloss_row("rebase", "переоснование"),
            _gloss_row("checkout", "выгрузка"),
            _gloss_row("fetch", "получка"),
            _gloss_row("clone", "клон"),
        ]

        base = build_reference_base(_make_gloss(rows))

        orig_words = ["pull", "merge", "commit", "push", "branch",
                       "stash", "rebase", "checkout", "fetch", "clone"]
        orig = " ".join(orig_words)

        trans_words = ["запрос", "объединение", "коммит", "wrongrend",
                       "ветка", "запас", "переоснование",
                       "выгрузка", "получка", "клон"]
        translated = " ".join(trans_words)

        result = compute_T(
            source_text=orig,
            translated_text=translated,
            direction="en2ru",
            reference_base=base,
            renderings={"push": ["wrongrend"]},
        )

        assert result["TP"] == 9
        assert result["FP"] == 1
        assert result["FN"] == 1
        assert is_close(result["P"], 0.9, rel_tol=1e-9)
        assert is_close(result["R"], 0.9, rel_tol=1e-9)
        assert is_close(result["T"], 0.9, rel_tol=1e-9)
        assert result["term_fp_declared"] == 1


# ═══════════════════ спецификация §5.2 -- пример 2 ═══════════════════

class TestSpecificationExample2:
    """Единственная запись с неканоническим заявленным рендерингом -> T=0."""

    def test_single_wrong_rendering(self):
        base = build_reference_base(_make_gloss(_single_row("commit", "коммит")))
        result = compute_T(
            source_text="committed commit today",
            translated_text="выполнил wrongcommit сейчас",
            direction="en2ru",
            reference_base=base,
            renderings={"commit": ["wrongcommit"]},
        )
        assert result["TP"] == 0
        assert is_close(result["T"], 0.0, rel_tol=1e-9)
