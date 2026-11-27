"""Тесты для testbed/eval/parse_notes.py — парсер секций NOTES.md."""

import pytest

from testbed.eval.parse_notes import (
    DifficultyItem,
    parse_difficulties,
    parse_invariant_lines,
    score_c,
)


# ─────────────────── parse_difficulties: корректный список ───────────────────

class TestParseDifficultiesBasic:
    def test_parses_valid_entries(self):
        notes = """## Трудные места

- id: NM-01 | ожидание: не-перевод | описание: Имя собственное, не переводим
- id: NM-02 | ожидание: перевод | описание: Термин из глоссария
"""
        result = parse_difficulties(notes)
        assert len(result) == 2
        assert result[0].id == "NM-01"
        assert result[0].expectation == "не-перевод"
        assert "Имя собственное" in result[0].description
        assert result[1].id == "NM-02"
        assert result[1].expectation == "перевод"

    def test_preserves_order(self):
        notes = """## Трудные места

- id: B-01 | ожидание: A | описание: first
- id: A-01 | ожидание: B | описание: second
- id: C-01 | ожидание: C | описание: third
"""
        result = parse_difficulties(notes)
        ids = [r.id for r in result]
        assert ids == ["B-01", "A-01", "C-01"]


# ─────────────────── parse_difficulties: русские и английские ключи ───────────────────

class TestParseDifficultiesLangVariants:
    def test_english_keys(self):
        notes = """## Difficulties

- id: DM-01 | expectation: translate | description: English key version
"""
        result = parse_difficulties(notes)
        assert len(result) == 1
        assert result[0].id == "DM-01"
        assert result[0].expectation == "translate"

    def test_mixed_keys_same_section(self):
        notes = """## Трудные места

- id: M-01 | expectation: not-translate | описание: Russian section, English keys
- id: M-02 | ожидание: translate | description: Both languages
"""
        r = parse_difficulties(notes)
        # В этом тесте мы просто проверяем что оба распарсились.
        assert len(r) == 2

    def test_heading_both_languages(self):
        """Работает и '## Трудные места', и '## Difficulties'."""
        notes_ru = """## Трудные места

- id: R-01 | ожидание: перевод | описание: русская заголовок
"""
        notes_en = """## Difficulties

- id: E-01 | expectation: translate | description: english heading
"""
        assert len(parse_difficulties(notes_ru)) == 1
        assert len(parse_difficulties(notes_en)) == 1


# ─────────────────── parse_difficulties: отсутствие/кривой id ───────────────────

class TestParseDifficultiesMissingBadId:
    """Решение: строка пропускается с предупреждением, если нет id; строки без id не добавляются в список."""

    def test_missing_id_skipped(self):
        notes = """## Трудные места

- | ожидание: перевод | описание: Нет ID
- id: GOOD | ожидание: перевод | описание: Всё хорошо
"""
        result = parse_difficulties(notes)
        assert len(result) == 1
        assert result[0].id == "GOOD"

    def test_empty_id_skipped(self):
        notes = """## Трудные места

- id:  | ожидание: перевод | описание: Пустой ID
- id: OK-01 | ожидание: перевод | описание: Нормальный
"""
        result = parse_difficulties(notes)
        assert len(result) == 1
        assert result[0].id == "OK-01"


# ─────────────────── parse_difficulties: пустая секция ───────────────────

class TestParseDifficultiesEmpty:
    def test_no_section_returns_empty(self):
        assert parse_difficulties("no section here") == []

    def test_section_with_no_lines(self):
        notes = """## Трудные места
"""
        assert parse_difficulties(notes) == []


# ─────────────────── parse_invariant_lines ───────────────────

class TestParseInvariantLines:
    def test_extract_from_block(self):
        notes = """## Что должен сохранить перевод

Some text before.

```invariants
keep all identifiers exactly as-is
don't reformat code blocks
preserve original casing of proper nouns
```

Text after.
"""
        result = parse_invariant_lines(notes)
        assert len(result) == 3
        assert "identifiers exactly as-is" in result[0]
        assert "reformat code blocks" in result[1]
        assert "casing of proper nouns" in result[2]

    def test_english_heading(self):
        notes = """## What the translation must keep

```invariants
rule one
rule two
```
"""
        result = parse_invariant_lines(notes)
        assert len(result) == 2
        assert result[0] == "rule one"
        assert result[1] == "rule two"

    def test_no_block_returns_empty(self):
        notes = """## Что должен сохранить перевод

Just prose.
"""
        assert parse_invariant_lines(notes) == []

    def test_only_block_content(self):
        notes = """## Что должен сохранить перевод

```invariants
line a
line b
```"""
        r = parse_invariant_lines(notes)
        assert len(r) == 2


# ─────────────────── score_c ───────────────────

class TestScoreC:
    def test_n_zero(self):
        items: list[tuple[DifficultyItem, bool]] = []
        res = score_c(items)
        assert res["n"] == 0
        assert res["k"] == 0
        assert res["C"] is None
        assert res["C_na"] is True
        assert res["low_n"] is False

    def test_three_items_low_n(self):
        items = [(DifficultyItem(id="M-01", expectation="", description=""), True)] * 3
        res = score_c(items)
        assert res["n"] == 3
        assert res["k"] == 3
        assert res["C"] == pytest.approx(1.0)
        assert res["low_n"] is True
        assert res["C_na"] is False

    def test_seven_items_k5(self):
        passed_items = [(DifficultyItem(id=f"M-{i:02d}", expectation="", description=""), True) for i in range(5)]
        failed_items = [(DifficultyItem(id=f"M-{i:02d}", expectation="", description=""), False) for i in range(5, 7)]
        items = passed_items + failed_items
        res = score_c(items)
        assert res["n"] == 7
        assert res["k"] == 5
        assert res["C"] == pytest.approx(5 / 7, abs=1e-9)
        assert res["low_n"] is False
        assert res["C_na"] is False

    def test_all_pass(self):
        items = [(DifficultyItem(id=f"M-{i}", expectation="", description=""), True) for i in range(5)]
        res = score_c(items)
        assert res["k"] == 5
        assert res["n"] == 5
        assert res["C"] == 1.0
        assert res["low_n"] is False

    def test_all_fail(self):
        items = [(DifficultyItem(id=f"M-{i}", expectation="", description=""), False) for i in range(4)]
        res = score_c(items)
        assert res["k"] == 0
        assert res["n"] == 4
        assert res["C"] == 0.0
        # 1<=n<5 → low_n=True
        assert res["low_n"] is True

    def test_partial_pass(self):
        items = [
            (DifficultyItem(id="M-01", expectation="", description=""), True),
            (DifficultyItem(id="M-02", expectation="", description=""), False),
            (DifficultyItem(id="M-03", expectation="", description=""), True),
        ]
        res = score_c(items)
        assert res["n"] == 3
        assert res["k"] == 2
        assert res["C"] == pytest.approx(2 / 3, abs=1e-9)
        assert res["low_n"] is True

    def test_score_c_idempotent(self):
        items = [
            (DifficultyItem(id="M-01", expectation="", description=""), True),
            (DifficultyItem(id="M-02", expectation="", description=""), False),
        ]
        r1 = score_c(items)
        r2 = score_c(items)
        assert r1 == r2
