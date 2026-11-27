#!/usr/bin/env python3
"""Resolve source-span citations to 1-based line ranges in a source file."""

import argparse
import json
import sys
from dataclasses import dataclass
from enum import Enum
from typing import Literal


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

class Status(Enum):
    RESOLVED = "resolved"
    AMBIGUOUS = "citation_ambiguous"
    UNRESOLVED = "citation_unresolved"


@dataclass(frozen=True)
class Location:
    """A line range within the source file (inclusive, 1-based)."""
    start: int
    end: int


@dataclass(frozen=True)
class Resolution:
    """Result of resolving a single finding."""
    source_span: str
    translated_span: str
    line_hint: int | None
    status: Status
    location: Location | None = None

    def as_dict(self) -> dict:
        return {
            "source_span": self.source_span,
            "translated_span": self.translated_span,
            "line_hint": self.line_hint,
            "status": self.status.value,
            "location": (
                {"start": self.location.start, "end": self.location.end}
                if self.location
                else None
            ),
        }


# ---------------------------------------------------------------------------
# Core resolution engine
# ---------------------------------------------------------------------------


def _read_source(path: str) -> list[str]:
    """Read a source file and return its lines (without line endings).

    Returns an empty list for an empty file.  Handles both LF and CRLF.
    Trailing-empty final line (file ending with \n) is NOT dropped –
    it maps to a real numbered line when present.
    """
    with open(path, encoding="utf-8", newline="") as fh:
        raw = fh.read()

    if not raw:
        return []

    splitlines = raw.splitlines(True)
    # Strip the line-ending suffix (LF or CRLF); keep content intact.
    result: list[str] = []
    for line in splitlines:
        stripped = line
        if stripped.endswith("\r\n"):
            stripped = stripped[:-2]
        elif stripped.endswith("\n"):
            stripped = stripped[:-1]
        result.append(stripped)
    return result


def resolve_source_span(source_lines: list[str], span: str) -> list[Location]:
    """Find every occurrence of *span* within *source_lines*.

    Returns a sorted de-duplicated list of Locations (1-based, inclusive).

    Режим совпадения — **точное вхождение** (SPECIFICATION §5.3, «Lx-Ly по
    точному вхождению»; находка тестового прогона 2026-11-27, план §1.2):
    цитата судьи — дословная подстрока файла, а не обязательно целая строка.

    * Однострочный спан: совпадает каждая строка, содержащая его как
      подстроку.
    * Многострочный спан: окно по строкам, где первая и последняя строки
      спана входят в соответствующие строки файла, а средний — совпадает
      посрочно целиком. Цитата из целых строк (как предписывает b_prompt)
      остаётся частным случаем такого окна.

    An empty span returns an empty list (no valid citation).
    """
    if not span:
        return []

    lines = span.split("\n")
    span_len = len(lines)

    if span_len == 1:
        # Single-line span: every line containing it as a substring.
        needle = lines[0]
        return [Location(start=idx, end=idx)
                for idx, line in enumerate(source_lines, start=1)
                if needle in line]

    # Multi-line span: slide a window over the source. Anchoring lines
    # (first/last) match by containment; interior lines match exactly.
    total = len(source_lines)
    targets: list[Location] = []
    for i in range(total - span_len + 1):
        if not (lines[0] in source_lines[i]
                and lines[-1] in source_lines[i + span_len - 1]):
            continue
        if all(
            source_lines[i + j] == lines[j]
            for j in range(1, span_len - 1)
        ):
            targets.append(Location(start=i + 1, end=i + span_len))
    return targets


def resolve_finding(
    source_lines: list[str],
    source_span: str,
    translated_span: str,
    line_hint: int | None,
) -> Resolution:
    """Resolve a single citation finding against the source file lines.

    Algorithm
    ---------
    1. Empty span → UNRESOLVED (nothing meaningful to cite).
    2. Find all matching locations.
    3. Unique match → RESOLVED with that Location.
    4. Zero matches → UNRESOLVED.
    5. Multiple matches → use *line_hint*:
       - If hint is given and exactly one match is on that line → RESOLVED.
       - Otherwise → AMBIGUOUS.
    """
    # --- Case A: truly empty span (zero length) ----------------------------
    if source_span == "":
        return Resolution(
            source_span=source_span,
            translated_span=translated_span,
            line_hint=line_hint,
            status=Status.UNRESOLVED,
        )

    matches = resolve_source_span(source_lines, source_span)

    # --- Case B: zero matches ---------------------------------------------
    if not matches:
        return Resolution(
            source_span=source_span,
            translated_span=translated_span,
            line_hint=line_hint,
            status=Status.UNRESOLVED,
        )

    # --- Case C: unique match ---------------------------------------------
    if len(matches) == 1:
        loc = matches[0]
        return Resolution(
            source_span=source_span,
            translated_span=translated_span,
            line_hint=line_hint,
            status=Status.RESOLVED,
            location=loc,
        )

    # --- Case D: multiple matches — try to disambiguate --------------------
    assert len(matches) >= 2

    if line_hint is not None:
        hinted_matches = [m for m in matches if m.start <= line_hint <= m.end]
        if len(hinted_matches) == 1:
            return Resolution(
                source_span=source_span,
                translated_span=translated_span,
                line_hint=line_hint,
                status=Status.RESOLVED,
                location=hinted_matches[0],
            )

    # Either no hint or hint didn't narrow to exactly one.
    return Resolution(
        source_span=source_span,
        translated_span=translated_span,
        line_hint=line_hint,
        status=Status.AMBIGUOUS,
    )


def resolve_citations(
    source_path: str,
    findings: list[tuple[str, str, int | None]],
) -> list[Resolution]:
    """Public entry-point.

    Parameters
    ----------
    source_path : str
        Path to the source file (plain text, UTF-8).
    findings : list[(source_span, translated_span, line_hint | None)]
        Each tuple defines one citation to resolve.

    Returns
    -------
    list[Resolution]
        One item per finding, in order.
    """
    source_lines = _read_source(source_path)

    results: list[Resolution] = []
    for src_span, trans_span, hint in findings:
        results.append(resolve_finding(source_lines, src_span, trans_span, hint))
    return results


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="Path to the source file")
    parser.add_argument(
        "findings_json",
        nargs="?",
        default="-",
        help="JSON file / stdin with an array of "
             "[source_span, translated_span, line_hint?]",
    )
    args = parser.parse_args()

    # Read findings
    input_text = args.findings_json
    if input_text == "-":
        input_text = sys.stdin.read()
    with open(input_text, encoding="utf-8") as fh:
        raw_findings = json.load(fh)

    resolutions = resolve_citations(args.source, raw_findings)

    output: list[dict] = [r.as_dict() for r in resolutions]
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
