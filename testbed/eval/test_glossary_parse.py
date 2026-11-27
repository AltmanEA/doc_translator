"""Тесты для testbed/eval/glossary_parse.py — парсер глоссариев в строгом TSV."""

from dataclasses import fields
import pytest

from testbed.eval.glossary_parse import (
    GlossaryEntry,
    parse_tsv,
    parse_file,
    parse_terms_section,
)


# ─────────────────── fixtures / helpers ───────────────────

def _make_tsv(rows: list[str]) -> str:
    """Склеить строки списка в единый текст (с окончанием \\n)."""
    return "\n".join(rows) + "\n"


class TestGlossaryEntry:
    """Базовые проверки dataclass GlossaryEntry."""

    def test_default_values(self):
        entry = GlossaryEntry(src="hello", tgt="привет")
        assert entry.src == "hello"
        assert entry.tgt == "привет"
        assert entry.alts == []
        assert entry.anti == []
        assert entry.src_alts == []
        assert entry.origin == "glossary"

    def test_custom_origin(self):
        entry = GlossaryEntry(
            src="commit", tgt="коммит", alts=["cmt"], origin="notes"
        )
        assert entry.origin == "notes"


# ─────────────────── parse_tsv — базовый синтаксис ───────────────────

class TestParseTSVBasics:
    """Общие проверки парсинга TSV-текста."""

    def test_empty_input(self):
        assert parse_tsv("") == []
        assert parse_tsv("\n\n") == []

    def test_comments_and_blanks_ignored(self):
        tsv = _make_tsv(["# это комментарий", "", "hello\tпривет\t"])
        result = parse_tsv(tsv)
        assert len(result) == 1
        assert result[0].src == "hello"
        assert result[0].tgt == "привет"

    def test_origin_passed_through(self):
        tsv = _make_tsv(["hello\tпривет"])
        result = parse_tsv(tsv, origin="notes")
        assert result[0].origin == "notes"

    def test_case_preserved(self):
        tsv = _make_tsv(["HelloWorld\tПриветМир"])
        result = parse_tsv(tsv)
        assert result[0].src == "HelloWorld"
        assert result[0].tgt == "ПриветМир"


# ─────────────────── parse_tsv — колонки и списки ───────────────────

class TestParseTSVColsAndLists:
    """Проверки колонок и разделения по `;`."""

    def test_three_columns(self):
        tsv = _make_tsv(["term\tперевод\tальт1"])
        result = parse_tsv(tsv)
        assert len(result) == 1
        e = result[0]
        assert e.src == "term"
        assert e.tgt == "перевод"
        assert e.alts == ["альт1"]
        assert e.anti == []
        assert e.src_alts == []

    def test_all_five_columns(self):
        tsv = _make_tsv(["src	ttg	alt1;alt2	anti1;anti2	src_alt"])
        result = parse_tsv(tsv)
        e = result[0]
        assert e.src == "src"
        assert e.tgt == "ttg"
        assert e.alts == ["alt1", "alt2"]
        # anti пустой после trim? Нет — "anti1;anti2" → две штуки
        assert e.anti == ["anti1", "anti2"]
        assert e.src_alts == ["src_alt"]

    def test_semicolon_lists_trimmed(self):
        tsv = _make_tsv(["t\ttr\t a ; b \t x \t"])
        result = parse_tsv(tsv)
        e = result[0]
        assert e.alts == ["a", "b"]
        assert e.anti == ["x"]

    def test_trailing_semicolon_empty_elements_dropped(self):
        """Комма в конце создаёт пустой элемент — он должен отбрасываться."""
        tsv = _make_tsv(["t\ttr\ta;;b;\t\t"])
        result = parse_tsv(tsv)
        assert result[0].alts == ["a", "b"]
        assert result[0].anti == []

    def test_single_no_semicolon(self):
        tsv = _make_tsv(["t\ttr\tsingle\t"])
        result = parse_tsv(tsv)
        assert result[0].alts == ["single"]


# ─────────────────── parse_tsv — обязательная табуляция ───────────────────

class TestParseTSVObligatoryTab:
    """Решение: если строка данных не содержит ни одной табуляции — ValueError с номером строки."""

    def test_space_separator_raises(self):
        """Строка с пробелами вместо табуляции → ValueError."""
        tsv = "hello world привет\n"
        with pytest.raises(ValueError, match=r"строка 1"):
            parse_tsv(tsv)

    def test_mixed_valid_invalid(self):
        """Валидная строка + строка без табов → ValueError на плохой строке."""
        tsv = _make_tsv([
            "valid\tперевод\t",
            "bad line no tab",
        ])
        with pytest.raises(ValueError, match=r"строка 2"):
            parse_tsv(tsv)

    def test_tab_only_column_one_or_more(self):
        """Любая строка с >=1 табуляцией считается потенциальной статьёй."""
        tsv = _make_tsv(["a\tb"])  # всего одна таб - ok, 2 колонки
        result = parse_tsv(tsv)
        assert len(result) == 1


# ─────────────────── parse_tsv — лишние колонки ───────────────────

class TestParseTSVExtraColumns:
    """Если больше 5 колонок — ValueError."""

    def test_six_columns_raises(self):
        tsv = _make_tsv(["a\tb\tc\td\te\tf"])
        with pytest.raises(ValueError, match=r"6.*колонок"):
            parse_tsv(tsv)

    def test_exactly_five_ok(self):
        tsv = _make_tsv(["a\tb\tc\td\te"])
        result = parse_tsv(tsv)
        assert len(result) == 1

    def test_four_columns_ok(self):
        tsv = _make_tsv(["a\tb\tc\td"])
        result = parse_tsv(tsv)
        assert len(result) == 1


# ─────────────────── parse_file ───────────────────

class TestParseFile:
    def test_read_utf8_file(self, tmp_path):
        f = tmp_path / "glossary.txt"
        f.write_text("word\tслово\twurd\n", encoding="utf-8")
        result = parse_file(str(f))
        assert len(result) == 1
        assert result[0].src == "word"
        assert result[0].tgt == "слово"

    def test_file_with_comments(self, tmp_path):
        f = tmp_path / "g.txt"
        content = "# header\n\nhello\tпривет\n"
        f.write_text(content, encoding="utf-8")
        result = parse_file(str(f))
        assert len(result) == 1
        assert result[0].src == "hello"


# ─────────────────── parse_terms_section ───────────────────

class TestParseTermsSection:
    """Извлечение блока ```terms из секции '## Термины' / '## Terms'."""

    def test_cyrillic_heading(self):
        notes = """## Термины

```terms
commit\tкоммит\tcmt\tcommits
```
"""
        result = parse_terms_section(notes)
        assert len(result) == 1
        assert result[0].src == "commit"
        assert result[0].origin == "notes"

    def test_english_heading(self):
        notes = """## Terms

```terms
pull request\tзапрос на слияние
```
"""
        result = parse_terms_section(notes)
        assert len(result) == 1
        assert result[0].src == "pull request"
        assert result[0].origin == "notes"

    def test_outside_block_ignored(self):
        notes = """## Термины

text before block
```terms
term\tpered
```
text after block
"""
        result = parse_terms_section(notes)
        assert len(result) == 1
        assert result[0].src == "term"
        # Текст вне блока ```terms игнорируется

    def test_multiple_blocks_take_first(self):
        notes = """## Термины

```terms
first\tпёрвый
```
some noise
```terms
second\tсеканд
```
"""
        result = parse_terms_section(notes)
        assert len(result) == 1
        assert result[0].src == "first"

    def test_no_sections_returns_empty(self):
        result = parse_terms_section("just random text")
        assert result == []

    def test_section_without_terms_block(self):
        notes = """## Термины

Just prose here.
"""
        result = parse_terms_section(notes)
        assert result == []


# ─────────────────── edge cases ───────────────────

class TestEdgeCases:
    def test_unicode_in_all_cols(self):
        tsv = _make_tsv(["café\tкафе\tкофейня\tкофе\tcoffee shop"])
        r = parse_tsv(tsv)
        assert r[0].src == "café"
        assert r[0].tgt == "кафе"
        assert r[0].alts == ["кофейня"]
        assert r[0].anti == ["кофе"]
        assert r[0].src_alts == ["coffee shop"]

    def test_empty_strings_between_tabs(self):
        """Пустые поля между табами — допустимы."""
        tsv = _make_tsv(["\t\t\t\t"])
        r = parse_tsv(tsv)
        assert len(r) == 1
        assert r[0].src == ""
        assert r[0].tgt == ""

    def test_multiline_notes_content(self):
        """Notes могут содержать многострочные секции; извлекается только блок."""
        notes = """## Terms

some intro text

```terms
deep\tглубокий
surface\tповерхность
```

conclusion text
"""
        r = parse_terms_section(notes)
        assert len(r) == 2
        assert r[0].src == "deep"
        assert r[1].src == "surface"
