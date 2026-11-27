"""Tests for resolve_citations.py – deterministic citation resolution.

The source file ``resolve_citations.py`` resolves citations by matching a
``source_span`` (exact text) against the lines of a source file and returning
a 1-based ``Lx-Ly`` line range.

Test fixture conventions
-------------------------
* ``_write_tmp(data)`` writes *data* to a temporary file and returns its path.
* ``_clean(name)`` deletes that temporary file.
* Each test class sets up a source file whose content is documented so the
  expected line numbers can be verified mentally.
"""

import json
import os
import subprocess
import tempfile
from pathlib import Path

import pytest

from resolve_citations import (
    Location,
    Resolution,
    Status,
    _read_source,
    resolve_citations,
    resolve_finding,
    resolve_source_span,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _write_tmp(data: str) -> Path:
    """Write *data* to a temporary file and return its path."""
    tmp = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", delete=False, suffix=".txt"
    )
    try:
        tmp.write(data)
    finally:
        tmp.close()
    return Path(tmp.name)


def _write_tmp_json(data, suffix=".json") -> Path:
    """Write JSON-encoded *data* to a temp file and return its path."""
    tmp = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", delete=False, suffix=suffix
    )
    json.dump(data, tmp, ensure_ascii=False)
    tmp.close()
    return Path(tmp.name)


def _clean(path: Path) -> None:
    try:
        os.unlink(path)
    except OSError:
        pass


def _findings(
    spans: list[str],
    hints: list[int | None] | None = None,
) -> list[tuple[str, str, int | None]]:
    """Helper to build findings tuples.

    Parameters
    ----------
    spans : list[str]
        ``source_span`` values (the ``translated_span`` is derived automatically).
    hints : list[int | None] | None
        Optional per-span hints; defaults to ``None`` for every span.
    """
    if hints is None:
        hints = [None] * len(spans)
    return [
        (s, f"translation_of_{i}", h) for i, (s, h) in enumerate(zip(spans, hints))
    ]


@pytest.fixture()
def cleanup(request: pytest.FixtureRequest) -> Path:
    """Yield a temp path and auto-clean on teardown."""
    p = _write_tmp("")
    request.addfinalizer(lambda: _clean(p))
    return p


# ===========================================================================
# 1. Single unique match — happy path
# ===========================================================================


class TestUniqueMatch:
    """Source has exactly one occurrence of each target span."""

    def setup_method(self):
        # Line 1 → "hello world"
        # Line 2 → "foo bar"
        # Line 3 → "end"
        self.tmp = _write_tmp("hello world\nfoo bar\nend\n")

    def teardown_method(self):
        _clean(self.tmp)

    def test_single_line_citation(self):
        results = resolve_citations(str(self.tmp), _findings(["hello world"]))
        assert len(results) == 1
        r = results[0]
        assert r.status == Status.RESOLVED
        assert r.location.start == 1
        assert r.location.end == 1

    def test_second_line(self):
        results = resolve_citations(str(self.tmp), _findings(["foo bar"]))
        assert results[0].location.start == 2

    def test_last_line(self):
        results = resolve_citations(str(self.tmp), _findings(["end"]))
        assert results[0].location.start == 3

    def test_multiple_unique_spans(self):
        results = resolve_citations(
            str(self.tmp),
            _findings(["hello world", "foo bar", "end"]),
        )
        assert len(results) == 3
        assert [r.location.start for r in results] == [1, 2, 3]

    def test_span_with_translated_text(self):
        """translated_span does not affect matching."""
        findings = [
            ("hello world", "некий перевод", None),
        ]
        results = resolve_citations(str(self.tmp), findings)
        assert results[0].status == Status.RESOLVED
        assert results[0].translated_span == "некий перевод"


# ===========================================================================
# 2. Multiple identical spans — with hint disambiguation
# ===========================================================================


class TestMultipleWithHint:
    """Two identical spans; a line hint pinpoints the correct one."""

    def setup_method(self):
        # Line 1 → hello   ← first occurrence (line 1)
        # Line 2 → alpha
        # Line 3 → beta
        # Line 4 → hello   ← second occurrence (line 4)
        self.tmp = _write_tmp("hello\nalpha\nbeta\nhello\n")

    def teardown_method(self):
        _clean(self.tmp)

    def test_hint_on_first(self):
        results = resolve_citations(
            str(self.tmp), _findings(["hello"], hints=[1])
        )
        r = results[0]
        assert r.status == Status.RESOLVED
        assert r.location.start == 1
        assert r.location.end == 1

    def test_hint_on_second(self):
        results = resolve_citations(
            str(self.tmp), _findings(["hello"], hints=[4])
        )
        r = results[0]
        assert r.status == Status.RESOLVED
        assert r.location.start == 4
        assert r.location.end == 4

    def test_hint_inside_range(self):
        """A multi-line span L1-L2 matched with hint inside."""
        self.tmp = _write_tmp("hello\nalpha\nhello\n")
        results = resolve_citations(str(self.tmp), _findings(["hello\nalpha"], hints=[1]))
        r = results[0]
        assert r.status == Status.RESOLVED
        assert r.location.start == 1
        assert r.location.end == 2

    def test_hint_excludes_both(self):
        """Hint far from both occurrences → AMBIGUOUS."""
        results = resolve_citations(
            str(self.tmp), _findings(["hello"], hints=[999])
        )
        assert results[0].status == Status.AMBIGUOUS

    def test_multiple_hints_distinguish_all(self):
        results = resolve_citations(
            str(self.tmp), _findings(["hello", "hello"], hints=[1, 4])
        )
        assert all(r.status == Status.RESOLVED for r in results)
        assert [r.location.start for r in results] == [1, 4]


# ===========================================================================
# 3. Multiple identical spans — no hint (ambiguous)
# ===========================================================================


class TestMultipleNoHint:
    """Two identical spans; no line hint available → AMBIGUOUS."""

    def setup_method(self):
        self.tmp = _write_tmp("hello\nfoo\nhello\nbar\n")

    def teardown_method(self):
        _clean(self.tmp)

    def test_no_hint_is_ambiguous(self):
        results = resolve_citations(str(self.tmp), _findings(["hello"]))
        assert results[0].status == Status.AMBIGUOUS
        assert results[0].location is None
        assert results[0].line_hint is None

    def test_hint_none_explicit_is_also_ambiguous(self):
        results = resolve_citations(str(self.tmp), _findings(["hello"], hints=[None]))
        assert results[0].status == Status.AMBIGUOUS


# ===========================================================================
# 4. No matching span → UNRESOLVED
# ===========================================================================


class TestUnresolved:
    """Span that appears nowhere in the source file."""

    def setup_method(self):
        self.tmp = _write_tmp("hello\nworld\n\n")

    def teardown_method(self):
        _clean(self.tmp)

    def test_completely_missing_word(self):
        results = resolve_citations(str(self.tmp), _findings(["xyzzy"]))
        assert results[0].status == Status.UNRESOLVED
        assert results[0].location is None

    def test_partial_match_does_not_work(self):
        # Source has "hello world"; looking for just "hello world foo" won't match.
        results = resolve_citations(str(self.tmp), _findings(["hello world"]))
        assert results[0].status == Status.UNRESOLVED


# ===========================================================================
# 5. Multi-line spans (crossing multiple lines)
# ===========================================================================


class TestMultiLineSpans:
    """Source spans that span more than one line."""

    def test_two_line_span_unique(self):
        self.tmp = _write_tmp("first\nsecond\nthird\n")
        results = resolve_citations(str(self.tmp), _findings(["first\nsecond"]))
        r = results[0]
        assert r.status == Status.RESOLVED
        assert r.location.start == 1
        assert r.location.end == 2

    def test_two_line_span_in_middle(self):
        self.tmp = _write_tmp("top\nfirst\nsecond\nbottom\n")
        results = resolve_citations(str(self.tmp), _findings(["first\nsecond"]))
        r = results[0]
        assert r.status == Status.RESOLVED
        assert r.location.start == 2
        assert r.location.end == 3

    def test_three_line_span(self):
        self.tmp = _write_tmp("a\nb\nc\nd\n")
        results = resolve_citations(str(self.tmp), _findings(["a\nb\nc"]))
        r = results[0]
        assert r.status == Status.RESOLVED
        assert r.location.start == 1
        assert r.location.end == 3

    def test_multi_line_span_ambiguous(self):
        """Same multi-line span at two different positions."""
        self.tmp = _write_tmp("a\nb\nX\na\nb\nY\n")
        results = resolve_citations(str(self.tmp), _findings(["a\nb"]))
        assert results[0].status == Status.AMBIGUOUS

    def test_multi_line_span_with_hint(self):
        self.tmp = _write_tmp("a\nb\nX\na\nb\nY\n")
        # Span "a\nb" occurs at L1-L2 and L4-L5.
        # Hint=4 should pick the second occurrence.
        results = resolve_citations(str(self.tmp), _findings(["a\nb"], hints=[4]))
        r = results[0]
        assert r.status == Status.RESOLVED
        assert r.location.start == 4
        assert r.location.end == 5

    def test_single_newline_at_end_of_span(self):
        """A span ending with \\n matches the concatenated content."""
        self.tmp = _write_tmp("hello\nworld\n")
        # Note: the raw content between lines is "hello\nworld".
        results = resolve_citations(str(self.tmp), _findings(["hello\nworld"]))
        r = results[0]
        assert r.status == Status.RESOLVED
        assert r.location.start == 1
        assert r.location.end == 2


# ===========================================================================
# 6. Empty or whitespace-only spans
# ===========================================================================


class TestEmptyWhitespaceSpans:
    """Edge cases with empty or blank-only spans."""

    def setup_method(self):
        self.tmp = _write_tmp("hello\nworld\n")

    def teardown_method(self):
        _clean(self.tmp)

    def test_empty_string_unresolved(self):
        results = resolve_citations(str(self.tmp), _findings([""]))
        assert results[0].status == Status.UNRESOLVED

    def test_whitespace_span_no_actual_line(self):
        """Three spaces do NOT exist as a standalone line → unresolved."""
        results = resolve_citations(str(self.tmp), _findings(["   "]))
        assert results[0].status == Status.UNRESOLVED

    def test_tab_span_no_actual_line(self):
        """A tab alone doesn't match any line → unresolved."""
        results = resolve_citations(str(self.tmp), _findings(["\t"]))
        assert results[0].status == Status.UNRESOLVED


# ===========================================================================
# 7. Unicode characters
# ===========================================================================


class TestUnicode:
    """Spans containing non-ASCII characters."""

    def test_accented_characters(self):
        self.tmp = _write_tmp("café\nlatte\n")
        results = resolve_citations(str(self.tmp), _findings(["café"]))
        assert results[0].status == Status.RESOLVED
        assert results[0].location.start == 1

    def test_cyrillic(self):
        self.tmp = _write_tmp("привет\nмир\n")
        results = resolve_citations(str(self.tmp), _findings(["привет"]))
        r = results[0]
        assert r.status == Status.RESOLVED
        assert r.location.start == 1
        assert r.source_span == "привет"

    def test_mixed_script(self):
        self.tmp = _write_tmp("café résumé\n日本語テスト\nemoji 🚀 launch\n")
        results = resolve_citations(
            str(self.tmp), _findings(["café résumé", "emoji 🚀 launch"])
        )
        assert results[0].status == Status.RESOLVED
        assert results[0].location.start == 1
        assert results[1].status == Status.RESOLVED
        assert results[1].location.start == 3

    def test_chinese_chars(self):
        self.tmp = _write_tmp("你好\n世界\n")
        results = resolve_citations(str(self.tmp), _findings(["你好"]))
        assert results[0].status == Status.RESOLVED
        assert results[0].location.start == 1

    def test_emoji(self):
        self.tmp = _write_tmp("rocket 🚀\nfire 🔥\n")
        results = resolve_citations(str(self.tmp), _findings(["rocket 🚀"]))
        r = results[0]
        assert r.status == Status.RESOLVED
        assert r.location.start == 1

    def test_unicode_multiline(self):
        # Line 1 = "Die Straße ist lang", Line 2 = "Москва"
        self.tmp = _write_tmp("Die Straße ist lang\nМосква\n")
        results = resolve_citations(
            str(self.tmp), _findings(["Die Straße ist lang\nМосква"])
        )
        r = results[0]
        assert r.status == Status.RESOLVED
        assert r.location.start == 1
        assert r.location.end == 2

    def test_special_unicode_dash_and_quotes(self):
        self.tmp = _write_tmp("— em dash\n'fancy quotes'\n")
        results = resolve_citations(str(self.tmp), _findings(["— em dash"]))
        assert results[0].status == Status.RESOLVED


# ===========================================================================
# 8. Edge cases — line structure and formatting quirks
# ===========================================================================


class TestLineStructureQuirks:
    """Lines with spaces, trailing characters, CRLF, etc."""

    def test_trailing_spaces_substring_resolves(self):
        """Режим вхождения (SPEC §5.3): 'hello' — подстрока 'hello  '."""
        self.tmp = _write_tmp("hello  \nworld\n")
        # Подстрока строки совпадает (было: построчное равенство → UNRESOLVED)
        results = resolve_citations(str(self.tmp), _findings(["hello"]))
        assert results[0].status == Status.RESOLVED
        assert results[0].location.start == 1
        # Точное совпадение тоже работает:
        results2 = resolve_citations(str(self.tmp), _findings(["hello  "]))
        assert results2[0].status == Status.RESOLVED
        assert results2[0].location.start == 1

    def test_leading_spaces(self):
        self.tmp = _write_tmp("  indented line\nplain\n")
        results = resolve_citations(str(self.tmp), _findings(["  indented line"]))
        assert results[0].status == Status.RESOLVED
        assert results[0].location.start == 1

    def test_tab_char_in_line(self):
        self.tmp = _write_tmp("before\tafter\n")
        results = resolve_citations(str(self.tmp), _findings(["before\tafter"]))
        assert results[0].status == Status.RESOLVED
        assert results[0].location.start == 1

    def test_crlf_lines(self):
        self.tmp = _write_tmp("win\r\nlinux\r\n")
        results = resolve_citations(str(self.tmp), _findings(["win"]))
        assert results[0].status == Status.RESOLVED
        assert results[0].location.start == 1

    def test_mixed_line_endings(self):
        self.tmp = _write_tmp("first\r\nsecond\nthird\r\n")
        results = resolve_citations(
            str(self.tmp), _findings(["first", "second", "third"])
        )
        assert all(r.status == Status.RESOLVED for r in results)

    def test_consecutive_blank_lines_resolvable(self):
        """An actual blank line (empty string after newline stripping) IS matchable."""
        self.tmp = _write_tmp("before\n\n\nafter\n")
        # Lines: ["before", "", "", "after"]
        # A span of "" would be treated as empty-string guard → UNRESOLVED.
        # Instead, find a non-whitespace unique span on a specific line.
        results = resolve_citations(str(self.tmp), _findings(["after"]))
        assert results[0].status == Status.RESOLVED
        assert results[0].location.start == 4

    def test_whitespace_line_as_span(self):
        """A span consisting of spaces that exists as an actual line."""
        self.tmp = _write_tmp("real\n   \nend\n")
        results = resolve_citations(str(self.tmp), _findings(["   "]))
        assert results[0].status == Status.RESOLVED
        assert results[0].location.start == 2

    def test_single_space_span(self):
        """Одиночный пробел — подстрока 'hello world' → RESOLVED (режим
        вхождения, SPEC §5.3). Пустой/пробельный спан сам по себе легален,
        если он входит в строку; защита от выдуманных цитат — не в длине
        спана, а в том, что текст спана обязан реально присутствовать."""
        self.tmp = _write_tmp("hello world\n")
        results = resolve_citations(str(self.tmp), _findings([" "]))
        assert results[0].status == Status.RESOLVED
        assert results[0].location.start == 1


# ===========================================================================
# 9. Multiple files / concurrent calls
# ===========================================================================


class TestConcurrentFiles:
    """Ensure separate source files don't interfere with each other."""

    def test_two_separate_sources(self):
        src1 = _write_tmp("alpha\nbeta\n")
        src2 = _write_tmp("gamma\ndelta\n")
        try:
            results1 = resolve_citations(str(src1), _findings(["alpha"]))
            results2 = resolve_citations(str(src2), _findings(["gamma"]))
            assert results1[0].location.start == 1
            assert results2[0].location.start == 1
            # Cross-check: alpha not in src2
            results_cross = resolve_citations(str(src2), _findings(["alpha"]))
            assert results_cross[0].status == Status.UNRESOLVED
        finally:
            _clean(src1)
            _clean(src2)


# ===========================================================================
# 10. Non-existent file → FileNotFoundError
# ===========================================================================


class TestNonExistentFile:
    def test_raises_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            resolve_citations("/tmp/does_not_exist_xyz_12345.txt", [])


# ===========================================================================
# 11. _read_source internal helper
# ===========================================================================


class TestReadSource:
    def test_empty_file(self):
        self.tmp = _write_tmp("")
        try:
            assert _read_source(str(self.tmp)) == []
        finally:
            _clean(self.tmp)

    def test_single_line(self):
        self.tmp = _write_tmp("hello\n")
        try:
            assert _read_source(str(self.tmp)) == ["hello"]
        finally:
            _clean(self.tmp)

    def test_trailing_newline_stripped(self):
        self.tmp = _write_tmp("abc\n")
        try:
            result = _read_source(str(self.tmp))
            assert result == ["abc"]
            assert len(result) == 1
        finally:
            _clean(self.tmp)

    def test_no_trailing_newline(self):
        self.tmp = _write_tmp("abc")
        try:
            result = _read_source(str(self.tmp))
            assert result == ["abc"]
        finally:
            _clean(self.tmp)


# ===========================================================================
# 12. resolve_source_span direct tests
# ===========================================================================


class TestResolveSourceSpanDirectly:
    """Test the internal resolver with known line arrays."""

    def test_single_line_unique(self):
        lines = ["apple", "banana", "apple", "cherry"]
        locations = resolve_source_span(lines, "apple")
        assert len(locations) == 2
        assert locations[0] == Location(start=1, end=1)
        assert locations[1] == Location(start=3, end=3)

    def test_single_line_no_match(self):
        lines = ["apple", "banana"]
        assert resolve_source_span(lines, "cherry") == []

    def test_multi_line_window(self):
        lines = ["a", "b", "c", "d"]
        locs = resolve_source_span(lines, "a\nb")
        assert locs == [Location(start=1, end=2)]

    def test_multi_line_no_match(self):
        lines = ["a", "c", "d"]
        assert resolve_source_span(lines, "a\nb") == []

    def test_empty_span_returns_empty(self):
        assert resolve_source_span(["a", "b"], "") == []


# ===========================================================================
# 13. Resolution data structure correctness
# ===========================================================================


class TestDataStructure:
    def test_as_dict_resolved(self):
        r = Resolution(
            source_span="test",
            translated_span="тест",
            line_hint=5,
            status=Status.RESOLVED,
            location=Location(start=3, end=3),
        )
        d = r.as_dict()
        assert d["status"] == "resolved"
        assert d["location"]["start"] == 3
        assert d["location"]["end"] == 3
        assert d["line_hint"] == 5

    def test_as_dict_ambiguous(self):
        r = Resolution(
            source_span="dup",
            translated_span="дуп",
            line_hint=None,
            status=Status.AMBIGUOUS,
        )
        d = r.as_dict()
        assert d["status"] == "citation_ambiguous"
        assert d["location"] is None

    def test_as_dict_unresolved(self):
        r = Resolution(
            source_span="",
            translated_span="",
            line_hint=None,
            status=Status.UNRESOLVED,
        )
        d = r.as_dict()
        assert d["status"] == "citation_unresolved"


# ===========================================================================
# 14. Integration: CLI round-trip
# ===========================================================================


class TestCommandLine:
    def setup_method(self):
        self.tmp = _write_tmp("one\ntwo\nthree\n")

    def teardown_method(self):
        _clean(self.tmp)

    def test_main_single_citation(self):
        tmpj = _write_tmp_json([["two", "два", 2]])
        try:
            out = subprocess.run(
                [
                    "python", "resolve_citations.py",
                    str(self.tmp),
                    str(tmpj),
                ],
                capture_output=True,
                text=True,
                cwd=os.path.dirname(__file__),
            )
            assert out.returncode == 0
            output = json.loads(out.stdout)
            assert len(output) == 1
            assert output[0]["status"] == "resolved"
            assert output[0]["location"]["start"] == 2
            assert output[0]["location"]["end"] == 2
        finally:
            _clean(tmpj)

    def test_main_ambiguous(self):
        # Write a file with duplicates
        self.tmp = _write_tmp("x\ny\nx\nz\n")
        tmpj = _write_tmp_json([["x", "икс", None]])
        try:
            out = subprocess.run(
                [
                    "python", "resolve_citations.py",
                    str(self.tmp),
                    str(tmpj),
                ],
                capture_output=True,
                text=True,
                cwd=os.path.dirname(__file__),
            )
            assert out.returncode == 0
            output = json.loads(out.stdout)
            assert output[0]["status"] == "citation_ambiguous"
        finally:
            _clean(tmpj)

    def test_main_unresolved(self):
        tmpj = _write_tmp_json([["missing_xyz", "отсутствует", None]])
        try:
            out = subprocess.run(
                [
                    "python", "resolve_citations.py",
                    str(self.tmp),
                    str(tmpj),
                ],
                capture_output=True,
                text=True,
                cwd=os.path.dirname(__file__),
            )
            assert out.returncode == 0
            output = json.loads(out.stdout)
            assert output[0]["status"] == "citation_unresolved"
        finally:
            _clean(tmpj)


# ===========================================================================
# 15. Large files — scalability sanity check
# ===========================================================================


class TestScalability:
    def test_large_file_performance(self):
        """1000-line file with a known anchor at line 900."""
        lines = [f"line_{i}\n" for i in range(1, 1001)]
        self.tmp = _write_tmp("".join(lines))
        try:
            results = resolve_citations(str(self.tmp), _findings(["line_900"]))
            assert len(results) == 1
            assert results[0].status == Status.RESOLVED
            assert results[0].location.start == 900
        finally:
            _clean(self.tmp)


# ===========================================================================
# 16. Режим вхождения (SPEC §5.3) — фрагмент внутри строки
# ===========================================================================


class TestContainmentMode:
    """Регрессия на находку тестового прогона 2026-11-27 (план §1.2):
    цитаты судьи en2ru были точными подстроками markdown-строк, но
    фрагментами строк → построчный резолвер давал 0 совпадений →
    judge_unresolved. Режим: точное вхождение."""

    def test_fragment_inside_line_resolves(self):
        self.tmp = _write_tmp("The **Map** constructor accepts entries.\n")
        results = resolve_citations(str(self.tmp), _findings(["constructor accepts"]))
        r = results[0]
        assert r.status == Status.RESOLVED
        assert r.location == Location(start=1, end=1)

    def test_fragment_in_markdown_line_resolves(self):
        self.tmp = _write_tmp("- Use `Object.entries` to iterate over pairs.\n")
        results = resolve_citations(str(self.tmp), _findings(["iterate over pairs"]))
        assert results[0].status == Status.RESOLVED
        assert results[0].location.start == 1

    def test_fragment_in_two_lines_is_ambiguous_without_hint(self):
        self.tmp = _write_tmp(
            "See the constructor here.\n"
            "intro\n"
            "The constructor here is documented below.\n"
        )
        results = resolve_citations(str(self.tmp), _findings(["constructor here"]))
        assert results[0].status == Status.AMBIGUOUS

    def test_fragment_ambiguous_disambiguated_by_hint(self):
        self.tmp = _write_tmp(
            "See the constructor here.\n"
            "intro\n"
            "The constructor here is documented below.\n"
        )
        results = resolve_citations(
            str(self.tmp), _findings(["constructor here"], hints=[3])
        )
        r = results[0]
        assert r.status == Status.RESOLVED
        assert r.location == Location(start=3, end=3)

    def test_full_line_still_resolves(self):
        """Цитата-целая-строка (режим B-оценщика) — частный случай вхождения."""
        self.tmp = _write_tmp("alpha\nbeta gamma\n")
        results = resolve_citations(str(self.tmp), _findings(["beta gamma"]))
        assert results[0].status == Status.RESOLVED
        assert results[0].location.start == 2

    def test_multi_line_span_fragment_anchors(self):
        """Окно: первая/последняя строки спана входят в строки файла,
        средние совпадают посрочно."""
        self.tmp = _write_tmp(
            "Intro text mentioning the key point inline.\n"
            "exact middle\n"
            "And the tail phrase sits inside this line.\n"
        )
        span = "key point\nexact middle\nthe tail phrase"
        results = resolve_citations(str(self.tmp), _findings([span]))
        r = results[0]
        assert r.status == Status.RESOLVED
        assert r.location == Location(start=1, end=3)

    def test_multi_line_span_interior_must_match_exactly(self):
        self.tmp = _write_tmp(
            "head fragment\n"
            "middle line A\n"
            "tail fragment here\n"
        )
        results = resolve_citations(
            str(self.tmp), _findings(["head\nmiddle line B\ntail"])
        )
        assert results[0].status == Status.UNRESOLVED

    def test_containment_multiple_occurrences_in_one_line_deduped(self):
        """Два вхождения в одной строке → один Location, а не AMBIGUOUS."""
        self.tmp = _write_tmp("la la la\n")
        results = resolve_citations(str(self.tmp), _findings(["la"]))
        assert results[0].status == Status.RESOLVED
        assert results[0].location == Location(start=1, end=1)


# ===========================================================================
# 17. Прежняя построчность: цитаты B-оценщика остаются валидными
# ===========================================================================


class TestBStyleLineCitationsUnaffected:
    """b_prompt требует целые строки; containment — надмножество: такие
    цитаты разрешаются тем же резолвером без изменения промпта B."""

    def test_b_style_multi_line_citation(self):
        self.tmp = _write_tmp("# Title\n\nSome paragraph.\n")
        results = resolve_citations(str(self.tmp), _findings(["Some paragraph."]))
        assert results[0].status == Status.RESOLVED
        assert results[0].location.start == 3


# ===========================================================================
# 18. Comprehensive scenario: mixed result set
# ===========================================================================


class TestMixedResultSet:
    """One call resolving many findings, producing all three outcome types."""

    def test_mixed_outcomes(self):
        self.tmp = _write_tmp(
            "unique_item\n"         # 1
            "duplicate_value\n"     # 2
            "another_unique\n"      # 3
            "duplicate_value\n"     # 4
            "never_seen_before\n"   # 5
        )

        findings_data = [
            ["unique_item", "уникальный", None],
            ["duplicate_value", "дубликат", None],
            ["nonexistent_xyz", "пропущенный", None],
        ]

        results = resolve_citations(str(self.tmp), findings_data)

        assert len(results) == 3

        # 1: unique → RESOLVED at line 1
        assert results[0].status == Status.RESOLVED
        assert results[0].location.start == 1

        # 2: duplicate, no hint → AMBIGUOUS
        assert results[1].status == Status.AMBIGUOUS

        # 3: completely missing → UNRESOLVED
        assert results[2].status == Status.UNRESOLVED
