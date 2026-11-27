#!/usr/bin/env python3
"""Prefix every line of a file with its 1-based line number."""

import argparse
import sys


def number_lines(path: str) -> str:
    """Read *path* and return content with each line prefixed by ``N: ``."""
    with open(path, encoding="utf-8", newline="") as fh:
        raw = fh.read()

    # Split into lines while keeping line endings (splitlines keeps them).
    if not raw:
        return ""

    parts = raw.splitlines(True)

    result_parts = []
    for index, line in enumerate(parts, start=1):
        result_parts.append(f"{index}: {line}")

    return "".join(result_parts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="Path to the file to number")
    args = parser.parse_args()

    try:
        print(number_lines(args.file), end="")
    except FileNotFoundError:
        print(f"Error: file not found: {args.file}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
