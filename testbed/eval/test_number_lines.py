"""Tests for number_lines.py – prefix every line with N: ."""

import os
import tempfile
from pathlib import Path

import pytest

from number_lines import number_lines


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _write_tmp(data: str) -> Path:
    """Write *data* to a temporary file and return its path."""
    tmp = tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", delete=False
    )
    tmp.write(data)
    tmp.close()
    return Path(tmp.name)


def _clean(name: str) -> None:
    try:
        os.unlink(name)
    except OSError:
        pass


# ---------------------------------------------------------------------------
# 1. Empty file
# ---------------------------------------------------------------------------

class TestEmptyFile:
    def setup_method(self):
        self.tmp = _write_tmp("")

    def teardown_method(self):
        _clean(self.tmp)

    def test_returns_empty_string(self):
        assert number_lines(str(self.tmp)) == ""


# ---------------------------------------------------------------------------
# 2. Single line (no trailing newline)
# ---------------------------------------------------------------------------

class TestSingleLineNoNewline:
    def setup_method(self):
        self.tmp = _write_tmp("hello")

    def teardown_method(self):
        _clean(self.tmp)

    def test_single_numbered_line(self):
        expected = "1: hello"
        assert number_lines(str(self.tmp)) == expected

    def test_no_trailing_newline(self):
        # Original has no trailing newline → result shouldn't either
        assert not number_lines(str(self.tmp)).endswith("\n")


# ---------------------------------------------------------------------------
# 3. Single line with trailing newline
# ---------------------------------------------------------------------------

class TestSingleLineWithNewline:
    def setup_method(self):
        self.tmp = _write_tmp("hello\n")

    def teardown_method(self):
        _clean(self.tmp)

    def test_single_numbered_line_with_newline(self):
        expected = "1: hello\n"
        assert number_lines(str(self.tmp)) == expected


# ---------------------------------------------------------------------------
# 4. Multi-line file
# ---------------------------------------------------------------------------

class TestMultiLine:
    def setup_method(self):
        self.tmp = _write_tmp("alpha\nbeta\ngamma\n")

    def teardown_method(self):
        _clean(self.tmp)

    def test_all_lines_numbered_correctly(self):
        result = number_lines(str(self.tmp))
        expected = "1: alpha\n2: beta\n3: gamma\n"
        assert result == expected

    def test_preserves_line_count(self):
        # Count non-empty chunks split by the prefix pattern
        result = number_lines(str(self.tmp))
        lines = [l for l in result.splitlines(True) if l.strip()]
        assert len(lines) == 3

    def test_last_line_has_newline(self):
        result = number_lines(str(self.tmp))
        assert result.endswith("\n")


class TestMultiLineNoTrailingNewline:
    def setup_method(self):
        self.tmp = _write_tmp("first\nsecond")

    def teardown_method(self):
        _clean(self.tmp)

    def test_last_line_not_numbered_as_trailing(self):
        result = number_lines(str(self.tmp))
        assert result == "1: first\n2: second"
        assert not result.endswith("\n")


# ---------------------------------------------------------------------------
# 5. File with empty lines
# ---------------------------------------------------------------------------

class TestEmptyLines:
    def setup_method(self):
        # line 1, blank line 2, line 3, blank line 4, line 5
        self.tmp = _write_tmp("a\n\nb\n\nend\n")

    def teardown_method(self):
        _clean(self.tmp)

    def test_empty_lines_are_numbered(self):
        result = number_lines(str(self.tmp))
        expected = "1: a\n2: \n3: b\n4: \n5: end\n"
        assert result == expected

    def test_empty_line_still_gets_prefix(self):
        result = number_lines(str(self.tmp))
        # Line 2 is empty but should still have "2: " before the \n
        assert "\n2: \n" in result


# ---------------------------------------------------------------------------
# 6. Special characters
# ---------------------------------------------------------------------------

class TestSpecialCharacters:
    def setup_method(self):
        text = 'tab\there\nunicode: café\nemoji: 🚀\ncurlies: {name}\nquotes: "yes"\nbackslash: \\path\\'
        self.tmp = _write_tmp(text + "\n")

    def teardown_method(self):
        _clean(self.tmp)

    def test_tabs_preserved(self):
        result = number_lines(str(self.tmp))
        assert "\t" in result

    def test_unicode_preserved(self):
        result = number_lines(str(self.tmp))
        assert "café" in result
        assert "🚀" in result

    def test_braces_preserved(self):
        result = number_lines(str(self.tmp))
        assert "{name}" in result

    def test_quotes_preserved(self):
        result = number_lines(str(self.tmp))
        assert '"yes"' in result

    def test_backslashes_preserved(self):
        result = number_lines(str(self.tmp))
        assert "\\path\\" in result

    def test_line_ending_preserved(self):
        # Each original line was terminated with \n; check result keeps them
        result = number_lines(str(self.tmp))
        parts = result.splitlines(True)
        for part in parts[:-1]:  # last already ends with \n
            assert part.endswith("\n"), f"Expected line ending on chunk: {part!r}"


# ---------------------------------------------------------------------------
# 7. Trailing spaces
# ---------------------------------------------------------------------------

class TestTrailingSpaces:
    def setup_method(self):
        # Note: trailing spaces are NOT stripped by our function
        self.tmp = _write_tmp("spaces   \nmore \n")

    def teardown_method(self):
        _clean(self.tmp)

    def test_trailing_spaces_preserved(self):
        result = number_lines(str(self.tmp))
        assert "spaces   " in result
        assert "more " in result

    def test_spaces_after_prefix(self):
        result = number_lines(str(self.tmp))
        # Verify structure: "N: <content>" where content keeps trailing spaces
        assert "1: spaces   \n" in result


# ---------------------------------------------------------------------------
# 8. CRLF line endings
# ---------------------------------------------------------------------------

class TestCRLF:
    def setup_method(self):
        self.tmp = _write_tmp("win\r\nlinux\r\n")

    def teardown_method(self):
        _clean(self.tmp)

    def test_crlf_preserved(self):
        result = number_lines(str(self.tmp))
        assert "\r\n" in result

    def test_each_line_ends_crlf(self):
        result = number_lines(str(self.tmp))
        parts = result.splitlines(True)
        for part in parts:
            assert part.endswith("\r\n"), f"Expected CRLF: {part!r}"


# ---------------------------------------------------------------------------
# 9. Only whitespace / blank lines
# ---------------------------------------------------------------------------

class TestOnlyWhitespace:
    def setup_method(self):
        # Three purely-whitespace lines (each just a space)
        self.tmp = _write_tmp(" \n \n \n")

    def teardown_method(self):
        _clean(self.tmp)

    def test_whitespace_lines_numbered(self):
        result = number_lines(str(self.tmp))
        expected = "1:  \n2:  \n3:  \n"
        assert result == expected


# ---------------------------------------------------------------------------
# 10. Many lines (continuity of numbering)
# ---------------------------------------------------------------------------

class TestManyLines:
    def setup_method(self):
        lines = [f"line_{i}\n" for i in range(1, 101)]
        self.tmp = _write_tmp("".join(lines))

    def teardown_method(self):
        _clean(self.tmp)

    def test_continued_numbering(self):
        result = number_lines(str(self.tmp))
        # Spot-check: first, middle, last
        lines_out = result.splitlines(True)
        assert lines_out[0].startswith("1: ")
        assert lines_out[50].startswith("51: ")  # 0-indexed → line 51
        assert lines_out[-1].startswith("100: ")

    def test_exactly_100_output_lines(self):
        result = number_lines(str(self.tmp))
        count = sum(1 for ch in result if ch == "\n")
        assert count == 100


# ---------------------------------------------------------------------------
# 11. Non-existent file → exception semantics
# ---------------------------------------------------------------------------

class TestNonExistentFile:
    def test_raises_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            number_lines("/tmp/does_not_exist_xyz_12345.txt")


# ---------------------------------------------------------------------------
# 12. Integration: round-trip via command-line tool
# ---------------------------------------------------------------------------

class TestCommandLine:
    def setup_method(self):
        self.tmp = _write_tmp("hello world\nfoo bar\n")

    def teardown_method(self):
        _clean(self.tmp)

    def test_main_output(self):
        from subprocess import run, PIPE
        out = run(
            ["python", "number_lines.py", str(self.tmp)],
            capture_output=True,
            text=True,
            cwd=os.path.dirname(__file__),
        )
        assert out.returncode == 0
        assert out.stdout == "1: hello world\n2: foo bar\n"
