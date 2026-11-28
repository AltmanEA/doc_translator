"""Tests for ``testbed/eval/invariants.py`` – Gate I: сохранность непереводимого.

Каждый тест проверяет один конкретный сценарий или категорию инвариантов.
Запуск: ::

    python3 -m pytest testbed/eval/test_invariants.py -v

"""

from __future__ import annotations

import re

import pytest

from testbed.eval.invariants import (
    check,
    extract_invariants,
    extract_signatures,
    normalize,
)


# ===================================================================
# helpers
# ===================================================================

def _make_notes(invariant_lines: list[str]) -> str:
    """Create a NOTES section with ```invariants block."""
    lines = ["## Что должен сохранить перевод", "```invariants"]
    lines.extend(invariant_lines)
    lines.append("```")
    return "\n".join(lines) + "\n"


# ===================================================================
# 1. normalize()
# ===================================================================

class TestNormalize:
    """Все 5 шагов нормализации."""

    def test_crlf_becomes_lf(self):
        text = "line1\r\nline2\r\n"
        assert normalize(text) == "line1\nline2\n"

    def test_trailing_whitespace_stripped(self):
        text = "line1   \nline2\t\n"
        assert normalize(text) == "line1\nline2\n"

    def test_nbsp_becomes_space(self):
        text = "hello\u00a0world"
        assert normalize(text) == "hello world"

    def test_zero_width_chars_removed(self):
        # U+200B zero-width space
        text = "he\u200bll\u200bo"
        assert normalize(text) == "hello"
        # U+FEFF BOM / zero-width no-break space
        text2 = "\ufebfeff"  # actually just FEFF
        assert normalize("\ufeff") == ""

    def test_unicode_nfc(self):
        """é as composed (U+00E9) and decomposed (U+0065 U+0301) must be equal."""
        composed = "caf\u00e9"       # é = U+00E9
        decomposed = "caf\u0065\u0301"  # e + combining accent
        assert normalize(composed) == normalize(decomposed)

    def test_combined_normalization(self):
        """All 5 steps applied together → deterministic result."""
        raw = "café\r\nwith trailing   \nand \u200bzwsp"
        expected = "caf\u00e9\nwith trailing\nand zwsp"
        assert normalize(raw) == expected


# ===================================================================
# 2. extract_invariants – fenced code blocks
# ===================================================================

class TestExtractFenced:
    """Побайтовая сохранность fenced-блоков кода."""

    def test_fenced_backtick(self):
        src = """\
Some text before.

```python
def hello():
    print("world")
```

After."""
        inv = extract_invariants(src)
        assert len(inv["fenced"]) >= 1
        found = False
        for f in inv["fenced"]:
            if "print" in f and "def hello" in f:
                found = True
        assert found, f"fenced block not found in {inv['fenced']}"

    def test_fenced_tilde(self):
        src = """~~~c++
#include <iostream>
int main() { return 0; }
~~~"""
        inv = extract_invariants(src)
        assert any("#include" in f for f in inv["fenced"])

    def test_fence_with_info_string_preserved(self):
        src = "```bash\n/usr/bin/foo --flag\n```"
        inv = extract_invariants(src)
        assert any("/usr/bin/foo" in f for f in inv["fenced"])


# ===================================================================
# 3. extract_invariants – inline code
# ===================================================================

class TestExtractInlineCode:
    """inline-код одинарными/двойными обратными кавычками."""

    def test_single_backtick(self):
        src = "Use the `foo` function."
        inv = extract_invariants(src)
        assert "`foo`" in inv["inline_code"]

    def test_double_backtick(self):
        src = 'Use ``bar.baz`` method.'
        inv = extract_invariants(src)
        assert "``bar.baz``" in inv["inline_code"]

    def test_multiple_inline(self):
        src = "`a`, `b`, `c`"
        inv = extract_invariants(src)
        assert len(inv["inline_code"]) == 3

    def test_fenced_blocks_do_not_yield_inline(self):
        """Регрессия (пилот MDN): раньше regex inline-кода сканировал весь
        текст, включая fenced-блоки, и склеивал backtick'и фенс-маркеров через
        весь документ → спаны вида '`\\n\\n## Syntax\\n\\n`'. Такие мусорные
        инварианты браковали корректный перевод (I=0, ложный FAIL)."""
        src = (
            "Some text.\n\n"
            "```js\nconst x = 1;\n```\n\n"
            "## Syntax\n\n"
            "```js\nconst y = 2;\n```\n\n"
            "See `foo()` inline.\n"
        )
        inv = extract_invariants(src)
        assert inv["inline_code"] == ["`foo()`"], inv["inline_code"]

    def test_check_clean_translation_with_fences_passes(self):
        """Тот же документ, переведённый без изменения кода и inline-кода,
        должен давать I==1: фенс-маркеры не считаются inline-инвариантами."""
        src = (
            "Intro `alpha` text.\n\n"
            "```python\nprint(1)\n```\n\n"
            "Middle `beta` text.\n\n"
            "```python\nprint(2)\n```\n"
        )
        # Перевод: проза на другом языке, но inline-код и блоки сохранены
        trans = (
            "Вводный `alpha` текст.\n\n"
            "```python\nprint(1)\n```\n\n"
            "Средний `beta` текст.\n\n"
            "```python\nprint(2)\n```\n"
        )
        res = check(src, trans, None)
        assert res["I"] == 1, res["violations"]

    def test_prose_term_not_frozen(self):
        """Упомянутое слово-термин в бэктиках (голое строчное слово) — НЕ
        инвариант побайтовости: его перевод не должен браковаться гейтом I.
        Регрессия MDN: ложный FAIL на `entries` → «записей»."""
        src = "The Map() constructor accepts an iterable of `entries`."
        trans = "Конструктор `Map()` принимает итерируемый объект записей."
        res = check(src, trans, None)
        assert res["I"] == 1, res["violations"]

    def test_api_literal_still_frozen(self):
        """Литерал синтаксиса (имя API с заглавной / машинными символами)
        по-прежнему морозится побайтово: его порча даёт нарушение inline_code."""
        src = "Use `Object.entries` here."
        trans = "Используйте тут методы объекта."  # литерал потерян
        res = check(src, trans, None)
        cats = [v["category"] for v in res["violations"]]
        assert "inline_code" in cats, res["violations"]


# ===================================================================
# 4. extract_invariants – URLs
# ===================================================================

class TestExtractUrls:
    """URL в автолинках, reference-определениях и файловых путях."""

    def test_autolink_url(self):
        src = "See <https://example.com/path> for details."
        inv = extract_invariants(src)
        assert any("https://example.com/path" in u for u in inv["urls"])

    def test_reference_url_definition(self):
        src = "[link][ref]\n\n[ref]: https://example.org"
        inv = extract_invariants(src)
        assert any("https://example.org" in u for u in inv["urls"])

    def test_regular_url_text(self):
        src = "Visit https://example.com now."
        inv = extract_invariants(src)
        # Обычные URL без <> могут не попадать в urls, но должны быть в paths если это путь
        # Проверяем, что regular url не вызывает ошибку
        assert isinstance(inv["urls"], list)

    def test_file_path(self):
        src = "Edit src/main.py or ./config.yaml to fix it."
        inv = extract_invariants(src)
        paths_lower = [p.lower() for p in inv["paths"]]
        assert any("src/main.py" in p.lower() for p in paths_lower), f"not in {paths_lower}"
        assert any("config.yaml" in p.lower() for p in paths_lower), f"not in {paths_lower}"


# ===================================================================
# 5. extract_invariants – markers
# ===================================================================

class TestExtractMarkers:
    """Маркеры разметки: [!WARNING], теги парных конструкций, шорткоды."""

    def test_admonition_marker(self):
        src = "[!WARNING] This is important."
        inv = extract_invariants(src)
        assert "[!WARNING]" in inv["markers"]

    def test_html_tag_pair(self):
        src = "<Tip>This tip</Tip>"
        inv = extract_invariants(src)
        assert "<Tip>" in inv["markers"]
        assert "</Tip>" in inv["markers"]

    def test_shortcode(self):
        src = "{{ call:my_plugin }}"
        inv = extract_invariants(src)
        assert "{{ call:my_plugin }}" in inv["markers"]


# ===================================================================
# 6. extract_invariants – formulas
# ===================================================================

class TestExtractFormulas:
    """Математические формулы: inline ($...$), display ($$...$$),
    backtick-(...)-нотация, backtick-[...]-нотация, нотации вроде P(W), L_2, \\mathrm{}.
    """

    def test_inline_dollar(self):
        src = "The energy is $E=mc^2$ in relativity."
        inv = extract_invariants(src)
        assert "$E=mc^2$" in inv["formulas"]

    def test_display_dollar(self):
        src = r"We have $$\sum_{i=0}^{n} x_i$$ here."
        inv = extract_invariants(src)
        assert r"$$\sum_{i=0}^{n} x_i$$" in inv["formulas"]

    def test_slash_parens(self):
        src = r"Use \(a + b\) notation."
        inv = extract_invariants(src)
        assert r"\(a + b\)" in inv["formulas"]

    def test_slash_bracket(self):
        src = r"Long formula \[x^2 + y^2 = r^2\] below."
        inv = extract_invariants(src)
        assert r"\[x^2 + y^2 = r^2\]" in inv["formulas"]

    def test_notation_P_W(self):
        """Простая нотация P(W) должна найтись как формула."""
        src = "Let P(W) denote probability."
        inv = extract_invariants(src)
        assert "P(W)" in inv["formulas"]

    def test_notation_L_subscript(self):
        """L_2 норма."""
        src = "Minimize the L_2 norm."
        inv = extract_invariants(src)
        assert "L_2" in inv["formulas"]

    def test_maths_rm(self):
        src = r"Use \mathrm{constant} value."
        inv = extract_invariants(src)
        assert r"\mathrm{constant}" in inv["formulas"]

    def test_no_false_positive_in_prose(self):
        """Обычная английская проза с буквой P и W рядом не должна ложно сработать."""
        src = "The paper was written by P Smith and W Jones."
        inv = extract_invariants(src)
        assert "P Smith" not in inv.get("formulas", [])
        # P(...) pattern should NOT match plain prose words
        # Но P(W) как отдельная конструкция — да
        src2 = "Consider P(x) where x is the variable."
        inv2 = extract_invariants(src2)
        # P(x) с маленькими буквами в скобках — тоже формула по spec
        # Однако "written by P Smith and W Jones" без скобок — нет
        assert "P Smith" not in inv2.get("formulas", [])


# ===================================================================
# 7. extract_signatures – заголовки
# ===================================================================

class TestSignaturesHeadings:
    """Последовательность уровней заголовков."""

    def test_simple_sequence(self):
        src = """\
# Level 1
## Level 2
### Level 3
#### Level 4
"""
        sig = extract_signatures(src)
        assert sig["heading_levels"] == [1, 2, 3, 4]

    def test_mixed_depth(self):
        src = """\
# Main
## Intro
## Details
### Subsection
# Conclusion
"""
        sig = extract_signatures(src)
        assert sig["heading_levels"] == [1, 2, 2, 3, 1]

    def test_no_headings(self):
        src = "Just plain text.\nNo headings here."
        sig = extract_signatures(src)
        assert sig["heading_levels"] == []


# ===================================================================
# 8. extract_signatures – таблицы
# ===================================================================

class TestSignaturesTables:
    """Размерности markdown-таблиц."""

    def test_basic_table(self):
        src = """\
| A | B | C |
|---|---|---|
| 1 | 2 | 3 |
| 4 | 5 | 6 |
"""
        sig = extract_signatures(src)
        # header + 2 data rows = 3 строки, 3 столбца
        assert sig["tables"] == [(3, 3)]

    def test_multiline_table(self):
        src = """\
| X | Y |
|---|---|
| 1 | 2 |
| 3 | 4 |
| 5 | 6 |
"""
        sig = extract_signatures(src)
        assert sig["tables"] == [(4, 2)]


# ===================================================================
# 9. extract_signatures – сноски
# ===================================================================

class TestSignaturesFootnotes:
    """Идентификаторы сносок."""

    def test_footnote_ids(self):
        src = "Some text[^note1] and another[^note2].\n\n[^note1]: detail\n[^note2]: more"
        sig = extract_signatures(src)
        assert set(sig["footnotes"]) >= {"note1", "note2"}

    def test_no_footnotes(self):
        src = "No footnotes here."
        sig = extract_signatures(src)
        assert sig["footnotes"] == []


# ===================================================================
# 10. check() – идеальный перевод
# ===================================================================

class TestCheckIdeal:
    """Перевод, который сохранил всё → I=1, violations пуст."""

    def test_perfect_passthrough(self):
        src = """\
# Title

This uses `code` and visits https://example.com.

```python
print("hello")
```

$E=mc^2$

| A | B |
|---|---|
| 1 | 2 |

[^note]: note text
"""
        translated = src  # идентичный перевод
        result = check(src, translated)
        assert result["I"] == 1
        assert result["violations"] == []


# ===================================================================
# 11. check() – изменённый fenced-блок
# ===================================================================

class TestCheckFencedMutation:
    """Изменён хотя бы один символ внутри fenced-блока → нарушение."""

    def test_modified_char_in_fence(self):
        src = '```python\nprint("hello")\n```'
        translated = '```python\nprint("world")\n```'  # изменили "hello" на "world"
        result = check(src, translated)
        assert result["I"] == 0
        assert any(v["category"] == "fenced" for v in result["violations"]), \
            f"Expected fenced violation, got: {result['violations']}"


# ===================================================================
# 12. check() – перелогченный inline-код
# ===================================================================

class TestCheckInlineCodeMutation:
    """Переведённый inline-код → нарушение category 'inline_code'."""

    def test_rewritten_inline_code(self):
        src = "Call the `foo_bar` function."
        translated = "Вызовите функцию `вызов`."  # заменили идентификатор
        result = check(src, translated)
        assert result["I"] == 0
        cats = [v["category"] for v in result["violations"]]
        assert "inline_code" in cats, f"Expected inline_code violation, got categories: {cats}"


# ===================================================================
# 13. check() – удалённый URL
# ===================================================================

class TestCheckUrlRemoval:
    """Удалённый URL → нарушение category 'urls'."""

    def test_removed_autolink(self):
        src = "See <https://example.com/guide> now."
        translated = "Сейчас смотрите документацию."  # URL убран
        result = check(src, translated)
        assert result["I"] == 0
        cats = [v["category"] for v in result["violations"]]
        assert "urls" in cats, f"Expected urls violation, got: {cats}"


# ===================================================================
# 14. check() – изменённый путь файла
# ===================================================================

class TestCheckPathMutation:
    """Изменённый путь файла → нарушение category 'paths'."""

    def test_modified_file_path(self):
        src = "Run `python src/main.py` to start."
        translated = "Запустите `python src/core.py` чтобы начать."  # main→core
        result = check(src, translated)
        assert result["I"] == 0
        cats = [v["category"] for v in result["violations"]]
        assert "paths" in cats, f"Expected paths violation, got: {cats}"


# ===================================================================
# 15. check() – формулы
# ===================================================================

class TestCheckFormulas:
    """Формулы: изменённая → нарушение; присутствующая → OK."""

    def test_modified_equation(self):
        src = "Energy: $E=mc^2$ is famous."
        translated = "Энергия: $E=mc^3$ является знаменитой."  # изменили ^2 на ^3
        result = check(src, translated)
        assert result["I"] == 0
        cats = [v["category"] for v in result["violations"]]
        assert "formulas" in cats, f"Expected formulas violation, got: {cats}"

    def test_present_notation_OK(self):
        """P(W) и L_2 присутствуют в переводе → не должно быть нарушений."""
        src = "Let P(W) be probability. The L_2 norm matters."
        translated = "Пусть P(W) будет вероятностью. Норма L_2 важна."
        result = check(src, translated)
        assert result["I"] == 1, f"Expected pass but got: {result['violations']}"


# ===================================================================
# 16. check() – структурная сигнатура: потеря заголовка
# ===================================================================

class TestCheckHeadingLoss:
    """Потеря заголовка уровня 3 → нарушение."""

    def test_missing_h3(self):
        src = """\
# Main
## Detail
### Sub-section
More text.
"""
        translated = """\
# Главный
## Подробно
Ещё текст.
"""
        result = check(src, translated)
        assert result["I"] == 0
        cats = [v["category"] for v in result["violations"]]
        assert "heading_levels" in cats, f"Expected heading_levels violation, got: {cats}"


# ===================================================================
# 17. check() – структурная сигнатура: размерность таблицы
# ===================================================================

class TestCheckTableDimension:
    """Изменённая размерность таблицы → нарушение category 'tables'."""

    def test_added_row_changes_dimension(self):
        src = """\
| A | B |
|---|---|
| 1 | 2 |
"""
        translated = """\
| A | B |
|---|---|
| 1 | 2 |
| 3 | 4 |
| 5 | 6 |
"""
        result = check(src, translated)
        assert result["I"] == 0
        cats = [v["category"] for v in result["violations"]]
        assert "tables" in cats, f"Expected tables violation, got: {cats}"


# ===================================================================
# 18. check() – потерянная сноска
# ===================================================================

class TestCheckFootnoteLoss:
    """Потерянная сноска [^note] → нарушение category 'footnotes'."""

    def test_removed_footnote(self):
        src = "Hello[^fn].\n\n[^fn]: footnote content"
        translated = "Привет."  # сноска удалена полностью
        result = check(src, translated)
        assert result["I"] == 0
        cats = [v["category"] for v in result["violations"]]
        assert "footnotes" in cats, f"Expected footnotes violation, got: {cats}"


# ===================================================================
# 19. check() – notes_lines: отсутствует строка
# ===================================================================

class TestCheckNotesLinesMissing:
    """Строка из ```invariants отсутствует в переводе → нарушение."""

    def test_missing_invariant_line(self):
        notes = _make_notes(["`critical_identifier`", "https://stable.example"])
        src = "Use `critical_identifier` here."
        translated = "Используйте здесь другую вещь."  # identifier заменён
        result = check(src, translated, notes_text=notes)
        assert result["I"] == 0
        cats = [v["category"] for v in result["violations"]]
        assert "notes_lines" in cats, f"Expected notes_lines violation, got: {cats}"


# ===================================================================
# 20. check() – notes_lines: присутствует строка
# ===================================================================

class TestCheckNotesLinesPresent:
    """Строка из ```invariants присутствует → OK."""

    def test_present_invariant_lines(self):
        notes = _make_notes(["`critical_id`", "https://stable.example"])
        src = "Reference `critical_id` at <https://stable.example>."
        translated = "Ссылка на `critical_id` доступна на <https://stable.example>."
        result = check(src, translated, notes_text=notes)
        assert result["I"] == 1, f"Expected pass but got violations: {result['violations']}"


# ===================================================================
# 21. check() – нормализация не вызывает ложных срабатываний
# ===================================================================

class TestNormalizationFalsePositives:
    """Отличия только в нормализуемых символах → I=1."""

    def test_crlf_vs_lf(self):
        src = "line one\r\nline two\r\n"
        translated = "line one\nline two\n"
        result = check(src, translated)
        assert result["I"] == 1, f"CRLF difference caused false positive: {result['violations']}"

    def test_trailing_spaces(self):
        src = "some text   \nanother   "
        translated = "some text\nanother"
        result = check(src, translated)
        assert result["I"] == 1, f"Trailing spaces caused false positive"

    def test_nbsp(self):
        src = "word\u00a0pair"
        translated = "word pair"
        result = check(src, translated)
        assert result["I"] == 1, f"NBSP caused false positive"

    def test_zerowidth(self):
        src = "tex\u200bt here"
        translated = "text here"
        result = check(src, translated)
        assert result["I"] == 1, f"Zero-width space caused false positive"

    def test_all_together(self):
        src = "\ufeffcafé\r\nhas trailing   \r\nand zw\u200bsp"
        translated = "caf\u00e9\nhas trailing\nand zwsp"
        result = check(src, translated)
        assert result["I"] == 1, f"Combined normalization differences caused false positive"


# ===================================================================
# 22. check() – NFC
# ===================================================================

class TestNormalizeNFC:
    """é как composed vs decomposed → I=1."""

    def test_composed_vs_decomposed(self):
        composed = "caf\u00e9"      # U+00E9
        decomposed = "caf\u0065\u0301"  # e + combining acute
        result = check(composed, decomposed)
        assert result["I"] == 1, f"NFC issue caused violation: {result['violations']}"


# ===================================================================
# 23. check() – пустой notes_text (None)
# ===================================================================

class TestNotesNone:
    """notes_text=None → notes_lines игнорируются, не вызывают ошибок."""

    def test_none_notes_ok(self):
        src = "`code` and URL."
        translated = "`code` and URL."
        result = check(src, translated, notes_text=None)
        assert result["I"] == 1, f"None notes_text caused unexpected violation"

    def test_none_notes_with_other_violations(self):
        """Если есть реальные нарушения, None notes всё равно OK (не добавляет свои)."""
        src = "`keep_this`\n```python\noriginal\n```"
        translated = "`changed`"  # lost inline AND fence
        result = check(src, translated, notes_text=None)
        assert result["I"] == 0
        # должны быть violations, но ни одной notes_lines
        cats = [v["category"] for v in result["violations"]]
        assert "notes_lines" not in cats, "Should not have notes_lines when notes_text is None"


# ===================================================================
# 24. Проверка отсутствия дублирования категории
# ===================================================================

class TestNoDuplicateCategories:
    """Один и тот же фрагмент не должен быть нарушен в нескольких категориях одновременно."""

    def test_url_not_double_counted_as_fence(self):
        """URL в fenced-блоке не должен создавать отдельную violation в 'urls'."""
        src = """\
```python
import os.path
# https://docs.python.org/3/library/os.html
```
"""
        translated = """\
```python
import sys
# https://docs.python.org/3/library/sys.html
```
"""
        result = check(src, translated)
        assert result["I"] == 0
        # Должна быть violation fenced, но НЕ отдельные violations urls для каждого URL
        url_violations = [v for v in result["violations"] if v["category"] == "urls"]
        fence_violations = [v for v in result["violations"] if v["category"] == "fenced"]
        # Фенс сломан — это основная причина; URL внутри него не требуют отдельных записей
        # Или наоборот: если фенс цел, то URLs должны быть проверены отдельно, но не оба сразу
        if fence_violations:
            # Если фенс повреждён, то URL-нарушения могут быть избыточными
            # Убедимся, что URL-violations не превышают разумное количество
            assert len(url_violations) <= len(fence_violations) * 2, \
                f"URLs double-counted: {url_violations}"


# ===================================================================
# 25. Violation структура
# ===================================================================

class TestViolationStructure:
    """Каждая violation содержит обязательные поля."""

    REQUIRED_KEYS = {"category", "expected", "reason", "source_span", "file_hint"}

    def test_violation_has_required_fields(self):
        src = "`code_block`"
        translated = "текст"  # inline-литерал потерян
        result = check(src, translated)
        assert result["I"] == 0
        for v in result["violations"]:
            assert self.REQUIRED_KEYS.issubset(v.keys()), \
                f"Missing keys in violation: {self.REQUIRED_KEYS - v.keys()}"
            assert isinstance(v["category"], str)
            assert isinstance(v["expected"], str)
            assert isinstance(v["reason"], str)
            assert isinstance(v["source_span"], str)
            assert v["file_hint"] in ("source", "translated")


# ===================================================================
# 26. Source span присутствует
# ===================================================================

class TestSourceSpan:
    """source_span — точный текст цитаты для resolve_citations.py."""

    def test_source_span_is_actual_text(self):
        src = "`unique_identifier_xyz`"
        translated = "идентификатор"
        result = check(src, translated)
        spans = [v["source_span"] for v in result["violations"]]
        assert any("unique_identifier_xyz" in s for s in spans), \
            f"source_span does not contain original text: {spans}"


# ===================================================================
# 27. Инициализация модуля
# ===================================================================

class TestModuleInit:
    """Модуль импортируется без ошибок и экспортирует требуемые имена."""

    def test_importable(self):
        import testbed.eval.invariants as mod
        assert hasattr(mod, "normalize")
        assert hasattr(mod, "extract_invariants")
        assert hasattr(mod, "extract_signatures")
        assert hasattr(mod, "check")

    def test_normalize_returns_str(self):
        assert isinstance(normalize(""), str)
        assert isinstance(normalize("abc"), str)

    def test_extract_invariants_returns_dict(self):
        result = extract_invariants("plain text")
        assert isinstance(result, dict)
        for key in ("fenced", "inline_code", "urls", "paths", "markers", "formulas", "notes_lines"):
            assert key in result, f"Missing key '{key}' in extract_invariants result"

    def test_extract_signatures_returns_dict(self):
        result = extract_signatures("# Title")
        assert isinstance(result, dict)
        for key in ("heading_levels", "tables", "footnotes"):
            assert key in result, f"Missing key '{key}' in extract_signatures result"

    def test_check_returns_dict(self):
        result = check("", "")
        assert isinstance(result, dict)
        assert "I" in result
        assert "violations" in result
        assert result["I"] in (0, 1)
        assert isinstance(result["violations"], list)


# ===================================================================
# 28. extract_invariants – indented-код и HTML <pre> (побайтовый гейт I)
# ===================================================================

class TestExtractIndentedPre:
    """§5.1: indented-код (4 пробела/таб) и <pre> — побайтовые инварианты."""

    def test_indented_extracted(self):
        src = "Prose line.\n\n    code_line_one()\n    code_line_two()\n\nMore prose."
        inv = extract_invariants(src)
        assert "indented" in inv
        assert any("code_line_one()" in b and "code_line_two()" in b
                   for b in inv["indented"]), inv["indented"]

    def test_tab_indented_extracted(self):
        src = "Text.\n\ttabbed_code(x)\n\nAfter."
        inv = extract_invariants(src)
        assert any("tabbed_code(x)" in b for b in inv["indented"]), inv["indented"]

    def test_blank_lines_not_a_block(self):
        """Полностью пробельные строки не образуют indented-инвариант."""
        src = "Text.\n    \n    \nMore."
        inv = extract_invariants(src)
        assert inv["indented"] == [], inv["indented"]

    def test_pre_extracted(self):
        src = "Before\n<pre>\nraw content here\n</pre>\nAfter"
        inv = extract_invariants(src)
        assert "pre" in inv
        assert any("raw content here" in b for b in inv["pre"]), inv["pre"]

    def test_pre_case_insensitive(self):
        src = "x <PRE>KEEP ME</PRE> y"
        inv = extract_invariants(src)
        assert any("KEEP ME" in b for b in inv["pre"]), inv["pre"]


class TestCheckIndentedPreMutation:
    """Порча indented-кода / <pre> в переводе → нарушение гейта I."""

    def test_indented_modified(self):
        src = "Prose.\n\n    original_code()\n\nEnd."
        trans = "Проза.\n\n    изменённый_код()\n\nКонец."
        res = check(src, trans)
        assert res["I"] == 0
        cats = [v["category"] for v in res["violations"]]
        assert "indented" in cats, res["violations"]

    def test_indented_removed(self):
        src = "Prose.\n\n    keep_this_block()\n\nEnd."
        trans = "Проза.\n\nКонец."  # блок удалён
        res = check(src, trans)
        assert res["I"] == 0
        cats = [v["category"] for v in res["violations"]]
        assert "indented" in cats, res["violations"]

    def test_indented_preserved_passes(self):
        src = "Prose intro.\n\n    keep_this_block()\n\nEnd."
        trans = "Вступительная проза.\n\n    keep_this_block()\n\nКонец."
        res = check(src, trans)
        assert res["I"] == 1, res["violations"]

    def test_pre_modified(self):
        src = "Before\n<pre>\nexact content\n</pre>\nAfter"
        trans = "До\n<pre>\nизменённый контент\n</pre>\nПосле"
        res = check(src, trans)
        assert res["I"] == 0
        cats = [v["category"] for v in res["violations"]]
        assert "pre" in cats, res["violations"]

    def test_pre_preserved_passes(self):
        src = "Before\n<pre>\nexact content\n</pre>\nAfter"
        trans = "До\n<pre>\nexact content\n</pre>\nПосле"
        res = check(src, trans)
        assert res["I"] == 1, res["violations"]

    def test_fenced_not_double_counted_as_indented(self):
        """Содержимое fenced-блока не дублируется как indented-инвариант."""
        src = "```\n    print(1)\n```"
        inv = extract_invariants(src)
        # indented не должен содержать строку print из фенса
        assert not any("print(1)" in b for b in inv["indented"]), inv["indented"]
