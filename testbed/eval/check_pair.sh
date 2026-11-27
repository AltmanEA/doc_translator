#!/bin/bash
set -e

# Usage: ./check_pair.sh <path_to_pair>
# Example: ./check_pair.sh testbed/domains/programming/docs/05-objects

TESTBED_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MANIFEST="$TESTBED_DIR/manifest.md"

PAIR_PATH="$1"
if [ -z "$PAIR_PATH" ]; then
    echo "Error: No pair path provided."
    echo "Usage: $0 <path_to_pair>"
    exit 2
fi

# Check if path exists before calling realpath to avoid exit 1 from realpath
if [ ! -d "$PAIR_PATH" ]; then
    echo "Error: Path does not exist or is not a directory: $PAIR_PATH"
    exit 2
fi

ABS_PAIR_PATH=$(realpath "$PAIR_PATH")

# Handle path structure: testbed/domains/<domain>/docs/<pair> OR testbed/domains/<domain>/<pair>
PARENT_DIR=$(dirname "$ABS_PAIR_PATH")
if [[ $(basename "$PARENT_DIR") == "docs" ]]; then
    DOMAIN_DIR=$(dirname "$PARENT_DIR")
else
    DOMAIN_DIR="$PARENT_DIR"
fi

DOMAIN=$(basename "$DOMAIN_DIR")
PAIR=$(basename "$ABS_PAIR_PATH")

if [ ! -f "$MANIFEST" ]; then
    echo "Error: Manifest not found at $MANIFEST"
    exit 1
fi

# 1. Manifest Correspondence (global manifest)
MANIFEST_LINE=$(grep -P "^${DOMAIN}\t${PAIR}\t" "$MANIFEST" || true)

if [ -z "$MANIFEST_LINE" ]; then
    echo "Error: Pair $DOMAIN/$PAIR not found in manifest.md"
    exit 1
fi

# Extract columns from manifest line (TSV)
RU_REQUIRED=$(echo "$MANIFEST_LINE" | cut -f3)
EN_REQUIRED=$(echo "$MANIFEST_LINE" | cut -f4)

# 2. Structure Check
if [ "$RU_REQUIRED" = "1" ] && [ ! -f "$ABS_PAIR_PATH/ru.md" ]; then
    echo "Error: Missing ru.md"
    exit 1
fi

if [ "$EN_REQUIRED" = "1" ] && [ ! -f "$ABS_PAIR_PATH/en.md" ]; then
    echo "Error: Missing en.md"
    exit 1
fi

if [ ! -f "$ABS_PAIR_PATH/NOTES.md" ]; then
    echo "Error: Missing NOTES.md"
    exit 1
fi

# 3. Strict TSV in NOTES.md
NOTES_FILE="$ABS_PAIR_PATH/NOTES.md"
TERMS_SECTION=$(sed -n '/## \(Термины\|Terms\)/,/^## /p' "$NOTES_FILE" | grep -v "^## " || true)

if [ -n "$TERMS_SECTION" ]; then
    while IFS= read -r line; do
        [[ -z "$line" || "$line" =~ ^# ]] && continue

        CLEAN_LINE=$(echo "$line" | sed 's/^```terms//;s/```$//')
        [[ -z "$CLEAN_LINE" ]] && continue

        # 1. Must contain at least one tab
        if [[ ! "$CLEAN_LINE" =~ $'\t' ]]; then
            echo "Error: Term line does not use tabs (strict TSV required): $CLEAN_LINE"
            exit 1
        fi

        # 2. Strictly TSV check: no internal space-based delimiters.
        # We split by tab and check if any part contains multiple spaces (indicative of space-delimiters).
        # This covers the 'mixed whitespace' case.
        IFS=$'\t' read -ra PARTS <<< "$CLEAN_LINE"
        for part in "${PARTS[@]}"; do
            if [[ "$part" =~ [[:space:]]{2,} ]]; then
                echo "Error: Term line contains space-based delimiters (strict TSV required): $CLEAN_LINE"
                exit 1
            fi
        done
    done <<< "$TERMS_SECTION"
fi

echo "Pair $DOMAIN/$PAIR passed pre-flight checks."
exit 0
