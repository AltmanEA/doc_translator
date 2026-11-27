"""Тесты модуля prose_words — извлечение «чистой прозы» из Markdown/текста.

Покрытие спецификации §5.1, §5.3, §5.5 A4.
"""

import pytest

from testbed.eval.prose_words import (
    _cut_nonprose,
    count_prose_words,
    foreign_tokens,
    prose_text,
    prose_word_tokens,
)


# ─── helpers ──────────────────────────────────────────────────────────────────

def _tokenize(text: str) -> list[str]:
    """Помощник: разбивает текст на слова по пробелам."""
    return text.split()


# ─── _cut_nonprose (приватная функция-«вырезатель») ──────────────────────────

class TestCutNonprose:
    """Проверки приватной функции, которая заменяет не-прозаические области на пробелы."""

    def test_empty_string(self):
        assert _cut_nonprose("") == ""

    def test_plain_text_unchanged(self):
        """Простой текст без спец-областей возвращается как есть (после склейки)."""
        assert _cut_nonprose("hello world") == "hello world"

    # --- фенсы -------------------------------------------------------------

    def test_fenced_backtick(self):
        """``` блоки целиком удаляются, включая info-string."""
        result = _cut_nonprose(
            "before\n```python\nx = 1\n```\nafter"
        )
        words = _tokenize(result)
        assert "before" in words
        assert "after" in words
        assert "python" not in words, "info-string удалён"
        assert "x" not in words, "код внутри фенса удалён"
        assert len(words) == 2

    def test_fenced_tilde(self):
        """~~~ блоки ведут себя так же, как ```."""
        result = _cut_nonprose("a\n~~~bash\necho hi\n~~~\nb")
        words = _tokenize(result)
        assert words == ["a", "b"]

    def test_fenced_nested_fence_chars_in_content(self):
        """Символы ``` внутри содержимого блока не закрывают фенс,
        но если следующая строка содержит ровно столько же или больше
        маркеров — это закрывающий фенс (CommonMark / GFM правило).

        В данном случае: ``` открывается → ``` на след. строке закрывает →
        следующий ``` открывает заново → ничего не закрывает → 'end' поглощён.
        """
        result = _cut_nonprose("start\n```\n```\n```\nend")
        words = _tokenize(result)
        # Первый ``` (строка 1) открывается; второй ``` (строка 2) закрывает.
        # Третий ``` (строка 3) открывается заново; end (строка 4) — код.
        assert words == ["start"], "незакрытый фенс обнуляет остаток файла"

    def test_fenced_unclosed(self):
        """Незакрытый фенс обнуляет оставшуюся часть документа."""
        result = _cut_nonprose("a\n```python\nb\ncode continued")
        words = _tokenize(result)
        assert words == ["a"], "всё после незакрытого фенса должно быть пусто"

    def test_fenced_multiline_code(self):
        result = _cut_nonprose("header\n```\ncode line 1\ncode line 2\ncode line 3\n```\nfooter")
        words = _tokenize(result)
        assert words == ["header", "footer"]

    def test_multiple_fenced_blocks(self):
        result = _cut_nonprose("a\n```\nc\n```\nb\n```\nd\n```\ne")
        words = _tokenize(result)
        assert words == ["a", "b", "e"]

    def test_more_backticks_close_narrower_fence(self):
        """Больше бэктников на закрывающей линии закрыло узкий фенс."""
        result = _cut_nonprose("start\n```\ncode\n````\nend")
        words = _tokenize(result)
        assert words == ["start", "end"]

    # --- indented код -------------------------------------------------------

    def test_indented_code_removed(self):
        """Строки, начинающиеся с 4+ пробелов или таба — код, удаляются."""
        lines = [
            "prose line",
            "    indented code line",
            "\ttab indented",
            "more prose",
        ]
        result = _cut_nonprose("\n".join(lines))
        words = _tokenize(result)
        assert "prose" in words and "line" in words and "more" in words
        assert "indented" not in words
        assert "code" not in words

    def test_one_space_indent_kept_as_prose(self):
        """Один пробел в начале строки — НЕ индент-код, остаётся прозой."""
        result = _cut_nonprose("text\n one space indent\n more")
        words = _tokenize(result)
        assert "one" in words and "space" in words and "indent" in words

    # --- HTML pre ------------------------------------------------------------

    def test_html_pre_removed(self):
        """HTML <pre>...</pre> целиком удаляется."""
        result = _cut_nonprose("before<pre>\ncode here\n</pre>after")
        words = _tokenize(result)
        assert words == ["before", "after"]

    # --- inline code ---------------------------------------------------------

    def test_inline_code_single_backticks(self):
        """`code` внутри строки удаляется, окружающие слова остаются."""
        result = _cut_nonprose("run `x` on it")
        words = _tokenize(result)
        assert words == ["run", "on", "it"]

    def test_inline_code_double_backticks(self):
        """``code`` тоже удаляется."""
        result = _cut_nonprose("a ``b`` c")
        words = _tokenize(result)
        assert words == ["a", "c"]

    def test_inline_code_complex(self):
        result = _cut_nonprose("use `foo_bar()` to set `max_retries = 3` now")
        words = _tokenize(result)
        assert words == ["use", "to", "set", "now"]

    def test_adjacent_inline_code(self):
        """Два подряд inline-кода: оба удалены, вокруг текста — нет."""
        src = "`a` text `b` more"
        words = _tokenize(_cut_nonprose(src))
        assert words == ["text", "more"]

    # --- URL ------------------------------------------------------------------

    def test_url_autolink(self):
        """<http://example.com> удаляется."""
        result = _cut_nonprose("visit <http://example.com> today")
        words = _tokenize(result)
        assert words == ["visit", "today"]

    def test_url_raw_http(self):
        """Голые http://... и https://... URLs удаляются."""
        result = _cut_nonprose("check https://docs.example.org/path?q=1 end")
        words = _tokenize(result)
        assert words == ["check", "end"]

    def test_url_reference_definition(self):
        """[id]: <url> и [id]: url — ссылки на определения, удаляются."""
        result = _cut_nonprose("refers to [link]\n\n[link]: <http://example.com>")
        words = _tokenize(result)
        assert words == ["refers", "to", "[link]"]
        # Текст ссылки [link] остаётся, URL удалён

    def test_url_markdown_link_text_kept(self):
        """[текст](url) — «текст» остаётся прозой, URL удаляется."""
        result = _cut_nonprose("see [the docs](https://docs.example.org) for help")
        words = _tokenize(result)
        assert words == ["see", "the", "docs", "for", "help"]

    # --- формулы --------------------------------------------------------------

    def test_formula_dollar_single(self):
        """$math$ удаляется."""
        result = _cut_nonprose("value is $x^2 + y^2$ then continue")
        words = _tokenize(result)
        assert words == ["value", "is", "then", "continue"]

    def test_formula_double_dollar(self):
        """$$math$$ удаляется."""
        result = _cut_nonprose("block $$E = mc^2$$ end")
        words = _tokenize(result)
        assert words == ["block", "end"]

    def test_formula_parentheses(self):
        r"""\( ...\) удаляется, окружная проза сохраняется."

Входная строка: rho is \( \rho \) value.
Формула — только \(...\), а 'is' стоит до неё, 'value' после.
        """
        result = _cut_nonprose(r"rho is \(\rho\) value")
        words = _tokenize(result)
        # Формула удалена, 'is' и 'value' — проза вокруг неё
        assert words == ["rho", "is", "value"]

    def test_formula_bracket(self):
        r"""\[...\] удаляется."""
        result = _cut_nonprose(r"formula is \[\frac{a}{b}\] done")
        words = _tokenize(result)
        assert words == ["formula", "is", "done"]

    def test_formula_begin_block(self):
        r"""\begin{equation}...\end{equation} удаляется."""
        result = _cut_nonprose(r"start \begin{equation}x+y\end{equation} finish")
        words = _tokenize(result)
        assert words == ["start", "finish"]

    def test_orphan_dollar_kept(self):
        """Нечётный одиночный $ (описка) — не образует пару, остаётся прозой."""
        result = _cut_nonprose("$ is a dollar sign here")
        words = _tokenize(result)
        assert "$" in words, "одиночный $ должен остаться как токен"

    # --- вызовы разметки / шорткоды ------------------------------------------

    def test_warning_note_callouts(self):
        """[!WARNING], [!NOTE], [!TIP], [!IMPORTANT], [!CAUTION] удаляются."""
        result = _cut_nonprose("[!WARNING] do not proceed\nsome text\n[!NOTE] extra info")
        words = _tokenize(result)
        assert words == ["do", "not", "proceed", "some", "text", "extra", "info"]

    def test_shortcode(self):
        """{{...}} шорткоды удаляются."""
        result = _cut_nonprose("before {{component}} after")
        words = _tokenize(result)
        assert words == ["before", "after"]

    # --- combined ------------------------------------------------------------

    def test_mixed_all(self):
        """Комбинация всех типов не-прозы."""
        source = """# Title

Some prose with `inline code` and <http://x.com>.

```python
print("hello")
```

    indented

$x^2$ and [link](http://l.com) and [!NOTE] and {{abc}}

end of doc"""
        words = _tokenize(_cut_nonprose(source))
        expected = [
            "#", "Title", "Some", "prose", "with", "and",
            ".", "and", "link", "and", "and",
            "end", "of", "doc",
        ]
        assert words == expected


# ─── prose_text ───────────────────────────────────────────────────────────────

class TestProseText:
    """Обёртка поверх _cut_nonprose: интерфейс prose_text()."""

    def test_identity_on_plain(self):
        assert prose_text("plain text") == "plain text"

    def test_newlines_become_spaces(self):
        """Переводы строк заменяются на пробелы при склейке."""
        result = prose_text("normal\nmore normal")
        assert result == "normal more normal"

    def test_single_space_between_groups(self):
        """Смежные блоки кода дают только один пробел между словами."""
        src = "`a` x `b`"
        result = prose_text(src)
        # Оба куска кода удалены, x осталось
        assert "x" in result
        words = _tokenize(result)
        assert words == ["x"]

    def test_fenced_preserves_ordering(self):
        src = "a\n```\nb\n```\nc\n```\nd\n```\ne"
        result = prose_text(src)
        words = _tokenize(result)
        assert words == ["a", "c", "e"]


# ─── YAML-frontmatter ─────────────────────────────────────────────────────────

class TestFrontmatter:
    """Регрессия на находку тестового прогона 2026-11-27 (EVAL_IMPROVEMENT_PLAN §1.3):
    ключи YAML-шапки попадали в прозу → ложные «иностранные» токены A4
    (29 токенов en2ru) и завышенный W (знаменатель M)."""

    def test_frontmatter_cut_entirely(self):
        src = "---\ntitle: Object.entries()\nslug: Web/JavaScript\n---\n\nReal prose here.\n"
        tokens = prose_word_tokens(prose_text(src))
        assert tokens == ["Real", "prose", "here"]

    def test_frontmatter_tokens_not_foreign(self):
        """A4 en2ru: ключи/значения YAML не должны считаться латиницей-находкой."""
        src = (
            "---\ntitle: Заголовок\npage-type: javascript-static-method\n---\n\n"
            "Настоящий русский текст.\n"
        )
        # Все токены прозы — кириллица; «javascript-static-method» из YAML вырезан.
        results = foreign_tokens(prose_text(src), "en2ru", set())
        assert results == []

    def test_frontmatter_not_counted_in_W(self):
        src = "---\ntitle: T\nslug: a/b/c\n---\n\none two three\n"
        assert count_prose_words(src) == 3

    def test_no_frontmatter_untouched(self):
        """Файл без шапки — не режется (первая строка не `---`)."""
        src = "Just prose.\nAnother line.\n"
        tokens = prose_word_tokens(prose_text(src))
        assert tokens == ["Just", "prose", "Another", "line"]

    def test_horizontal_rule_middle_of_file_not_cut(self):
        """Горизонтальное правило в середине не трогается: фронтматтр обязан
        быть в НАЧАЛЕ файла."""
        src = "Before\n\n---\n\nAfter\n"
        tokens = prose_word_tokens(prose_text(src))
        assert tokens == ["Before", "After"]

    def test_unclosed_frontmatter_not_cut(self):
        """Если закрывающий `---` не найден — это не frontmatter, текст целой."""
        src = "---\ntitle: Broken\nno closer here\n"
        assert "Broken" in prose_word_tokens(prose_text(src))

    def test_dots_closer_accepted(self):
        """YAML-эквивалент `...` тоже закрывает фронтматтр."""
        src = "---\ntitle: X\n...\n\nbody word\n"
        tokens = prose_word_tokens(prose_text(src))
        assert tokens == ["body", "word"]

    def test_empty_frontmatter(self):
        src = "---\n---\n\nbody\n"
        tokens = prose_word_tokens(prose_text(src))
        assert tokens == ["body"]

    def test_only_frontmatter_yields_no_prose(self):
        src = "---\ntitle: X\nslug: y\n---\n"
        assert count_prose_words(src) == 0

    def test_bom_before_frontmatter_still_cut(self):
        src = "\ufeff---\ntitle: X\n---\n\nreal\n"
        tokens = prose_word_tokens(prose_text(src))
        assert tokens == ["real"]


# ─── prose_word_tokens ────────────────────────────────────────────────────────

class TestProseWordTokens:
    """Извлечение токенов слов из уже очищенного текста (или сразу из оригинала)."""

    def test_empty(self):
        assert prose_word_tokens("") == []

    def test_simple_words(self):
        tokens = prose_word_tokens("hello world")
        assert tokens == ["hello", "world"]

    def test_cyrillic(self):
        tokens = prose_word_tokens("привет мир")
        assert tokens == ["привет", "мир"]

    def test_hyphenated_word_single_token(self):
        """run-time → один токен 'run-time'."""
        tokens = prose_word_tokens("run-time environment")
        assert tokens == ["run-time", "environment"]

    def test_apostrophe_single_token(self):
        """don't → один токен 'don't'."""
        tokens = prose_word_tokens("don't worry")
        assert tokens == ["don't", "worry"]

    def test_mixed_scripts(self):
        tokens = prose_word_tokens("hello привет run-time don't")
        assert tokens == ["hello", "привет", "run-time", "don't"]

    def test_case_preserved(self):
        tokens = prose_word_tokens("Hello WORLD Привет")
        assert tokens == ["Hello", "WORLD", "Привет"]

    def test_multiple_spaces_stripped(self):
        tokens = prose_word_tokens("  one   two  ")
        assert tokens == ["one", "two"]

    def test_no_false_positives_for_numbers(self):
        """Числа НЕ считаются словами (нет букв)."""
        tokens = prose_word_tokens("test 123 foo")
        assert tokens == ["test", "foo"]

    def test_with_nonprose_filtered_through_prose_text(self):
        """Косвенная проверка: через prose_text(…) → tokens."""
        src = "keep `drop` that"
        tokens = prose_word_tokens(prose_text(src))
        assert tokens == ["keep", "that"]


# ─── count_prose_words ────────────────────────────────────────────────────────

class TestCountProseWords:
    """count_prose_words(text) == len(prose_word_tokens(prose_text(text)))."""

    def test_agreement(self):
        sample = """# Заголовок

Это **жирный** текст с `кодом` и ссылкой [A](http://x.com).

```js
console.log(1);
```

И формула $x=1$.

[!NOTE] Примечание.

end"""
        t = prose_text(sample)
        assert count_prose_words(sample) == len(prose_word_tokens(t))

    def test_empty(self):
        assert count_prose_words("") == 0

    def test_only_code(self):
        assert count_prose_words("```\nx = 1\n```") == 0

    def test_only_headers_count_alpha(self):
        """Заголовки содержат буквы (# не буква, но H1/H2 — да), поэтому W > 0."""
        w = count_prose_words("# H1\n## H2\n### H3")
        assert w == 3  # H, H, H

    def test_full_document_count(self):
        src = "some words here\n```code```\nanother phrase"
        w = count_prose_words(src)
        assert w == 3  # some words here another phrase

    def test_code_inline_full_count(self):
        src = "first `code` last"
        assert count_prose_words(src) == 2  # first last


# ─── foreign_tokens (A4) ─────────────────────────────────────────────────────

class TestForeignTokens:
    """A4: обнаружение инородного языка в прозе (§5.5 SPECIFICATION).

    «Чужой» — язык ОРИГИНАЛА, оставшийся в ПЕРЕВОДЕ:
      * ru2en (перевод на англ.) → чужой кириллица;
      * en2ru (перевод на рус.)  → чужой латиница.
    """

    def setup_method(self):
        """Образцы ПЕРЕВОДОВ с остаточным оригинальным языком."""
        # Перевод на английский (ru2en): остался непереведённый рус. токен.
        self.trans_en = "This text has an untranslated слово and English here."
        # Перевод на русский (en2ru): остался непереведённый англ. токен.
        self.trans_ru = "Этот текст содержит untranslated слово и English here."

    def test_ru2en_marks_cyrillic_no_allowed(self):
        """ru2en: без allowed помечаются все токены с кириллицей."""
        results = foreign_tokens(self.trans_en, "ru2en", set())
        assert len(results) >= 1
        indices = {r["index"] for r in results}
        tokens_list = prose_word_tokens(prose_text(self.trans_en))
        cyrillic_indices = {
            i for i, tok in enumerate(tokens_list)
            if any("а" <= c <= "я" or c == "ё" or
                   "\u0400" <= c <= "\u04FF" or "\u0500" <= c <= "\u052F"
                   for c in tok)
        }
        assert indices == cyrillic_indices
        # англ. токены не считаются чужими для ru2en
        assert "This" not in {r["token"] for r in results}

    def test_ru2en_allowed_excluded(self):
        """ru2en: allowed-токен (кириллица) не попадает в результат."""
        results = foreign_tokens(self.trans_en, "ru2en", {"слово"})
        assert "слово" not in {r["token"] for r in results}
        assert results == []  # единственная кириллица — 'слово'

    def test_ru2en_clean_english_passes(self):
        """Регрессия A4: чистый англ. перевод (ru2en) → чужих токенов нет.

        Раньше направление было перепутано и весь английский текст
        помечался «чужим», из-за чего A4 ложно падал на корректном
        переводе ru2en.
        """
        clean_en = "# Title\n\nFirst line of text. Second line is fine.\n"
        assert foreign_tokens(prose_text(clean_en), "ru2en", set()) == []

    def test_en2ru_marks_latin_no_allowed(self):
        """en2ru: без allowed помечаются все токены с латиницей."""
        direction = "en2ru"
        results = foreign_tokens(self.trans_ru, direction, set())
        tokens_list = prose_word_tokens(prose_text(self.trans_ru))
        latin_indices = {
            i for i, tok in enumerate(tokens_list)
            if any(c.isascii() and c.isalpha() for c in tok)
        }
        assert {r["index"] for r in results} == latin_indices
        # рус. токены не считаются чужими для en2ru
        assert "Этот" not in {r["token"] for r in results}

    def test_en2ru_allowed_excluded(self):
        """en2ru: allowed-токен (латиница) исключён, остальные латинские — помечены."""
        results = foreign_tokens(self.trans_ru, "en2ru", {"untranslated"})
        got = {r["token"].casefold() for r in results}
        assert "untranslated" not in got          # в allowed → исключён
        assert "english" in got                    # не в allowed → помечен

    def test_foreign_empty_result_when_all_allowed(self):
        tokens_list = prose_word_tokens(prose_text(self.trans_ru))
        all_allow = {
            t.casefold() for t in tokens_list
            if any(c.isascii() and c.isalpha() for c in t)
        }
        results = foreign_tokens(self.trans_ru, "en2ru", all_allow)
        assert results == []

    def test_foreign_index_is_correct(self):
        results = foreign_tokens(self.trans_en, "ru2en", set())
        tokens_list = prose_word_tokens(prose_text(self.trans_en))
        for r in results:
            assert r["index"] < len(tokens_list)
            assert r["token"] == tokens_list[r["index"]]

    def test_invalid_direction_raises(self):
        with pytest.raises(ValueError, match="unknown direction"):
            foreign_tokens("test", "fr2de", set())


# ─── integration / edge cases ─────────────────────────────────────────────────

class TestIntegrationEdgeCases:
    """Комбинации и крайние случаи."""

    def test_complete_pipeline_russian_doc(self):
        """Полный конвейер: исходный документ → W → foreign detection."""
        src = """# Документ

Это пример текстового документа. Здесь `код` не считается.

```python
def hello():
    pass
```

Текст продолжается.
"""
        w = count_prose_words(src)
        assert w >= 4
        foreign = foreign_tokens(prose_text(src), "ru2en", {"код"})
        foreign_tok_names = {f["token"] for f in foreign}
        assert "код" not in foreign_tok_names

    def test_fenced_immediately_followed_by_prose(self):
        src = "```\ncode\n```\nright after"
        words = _tokenize(_cut_nonprose(src))
        assert words == ["right", "after"]

    def test_prose_between_fences(self):
        src = "a\n```\nc\n```\nb\n```\nd\n```\ne"
        words = _tokenize(_cut_nonprose(src))
        assert words == ["a", "b", "e"]

    def test_deeply_nested_backtick_inline(self):
        """Двойные бэктнки парно удаляются."""
        src2 = "``double`` inside"
        words = _tokenize(_cut_nonprose(src2))
        assert words == ["inside"]

    def test_formula_across_line_boundary(self):
        """Формула может занимать несколько строк ($$)."""
        src = "before\n$$\nalignment\nhere\n$$\nafter"
        words = _tokenize(_cut_nonprose(src))
        assert words == ["before", "after"]

    def test_start_end_fence(self):
        """Фенс в самом начале и конце документа."""
        src = "```\ncode\n```\nprose\n```\nmore code\n```"
        words = _tokenize(_cut_nonprose(src))
        assert words == ["prose"]

    def test_pre_with_attribute(self):
        """<pre class="..."> тоже должен удалиться."""
        src = "before<pre class='foo'>data</pre>after"
        words = _tokenize(_cut_nonprose(src))
        assert words == ["before", "after"]

    def test_whitespace_only_input(self):
        assert prose_word_tokens("   \n  \n  ") == []
        assert count_prose_words("   \n  \n  ") == 0
        assert foreign_tokens("", "ru2en", set()) == []
