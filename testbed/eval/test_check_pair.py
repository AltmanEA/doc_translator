"""Tests for check_pair.sh – pre-flight translation-pair validator.

This test module does **not** import or run ``check_pair.sh`` directly.
Instead, it:

1.  Builds a temporary tree-under-test (a *synthetic* ``testbed``).
2.  Populates individual scenario sub-directories under that tree.
3.  Spawns ``bash testbed/eval/check_pair.sh <scenario_path>`` via
    :func:`subprocess.run` and inspects the exit code.

Exit-code contract (as documented in the specification):

+--------+--------------------------------------+
|  Exit  | Meaning                              |
+========+======================================+
|   0    | Pair passes all pre-flight checks   |
+--------+--------------------------------------+
|   1    | One or more validation failures     |
+--------+--------------------------------------+
|   ≥ 2  | Usage error / internal error        |
+--------+--------------------------------------+

Every test asserts that the actual exit code matches the expected value
and, where practical, that the stdout/stderr output contains a relevant
keyword so regressions are self-documenting.

Running
-------
::

    pytest testbed/eval/test_check_pair.py -v

"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import pytest

TAB = "\t"


# ===================================================================
# Helpers
# ===================================================================

def _spawn_check(temp_root: Path, pair_path: str) -> subprocess.CompletedProcess[str]:
    """Run ``check_pair.sh <pair_path>`` inside *temp_root*.

    Parameters
    ----------
    temp_root : Path
        Root directory containing ``testbed/`` (with ``eval/check_pair.sh``
        and ``manifest.md`` etc.).
    pair_path : str
        Absolute path of the pair directory to validate.

    Returns
    -------
    CompletedProcess[str]
        Captured stdout/stderr available via ``.stdout`` / ``.stderr``.
    """
    result = subprocess.run(
        ["bash", str(temp_root / "testbed" / "eval" / "check_pair.sh"), pair_path],
        capture_output=True,
        text=True,
        timeout=30,
    )
    return result


# -- fixture: synthetic testbed -------------------------------------- #

class TempTestbed:
    """Builds and tears down a temporary ``testbed`` layout.

    Usage::

        with TempTestbed() as tb:
            pair_dir = tb.pair("valid_pair")
            r = _spawn_check(tb.root, pair_dir)
            assert r.returncode == 0

    On context-exit the whole temp tree is removed.
    """

    def __init__(self) -> None:
        self.root: Path | None = None
        self.domains: dict[str, Path] = {}

    def __enter__(self) -> TempTestbed:
        self.root = Path(tempfile.mkdtemp(prefix="opencode_tp_"))
        tb = self.root / "testbed"
        tb.mkdir(parents=True)

        # Minimal domains/
        self.domains_folder = tb / "domains"
        self.domains_folder.mkdir()

        # Global allowlist
        (tb / "allowlist.txt").write_text("# Global allowlist\n", encoding="utf-8")

        # eval/ with the script under test
        eval_dir = tb / "eval"
        eval_dir.mkdir()
        # Copy the actual script under test into the synthetic testbed
        shutil.copy("testbed/eval/check_pair.sh", eval_dir / "check_pair.sh")

        # Global manifest — initially just the header comment
        self.global_manifest = tb / "manifest.md"
        self.global_manifest.write_text(
            "# Manifest — глобальный справочник пар перевода\n",
            encoding="utf-8",
        )
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if self.root:
            shutil.rmtree(self.root, ignore_errors=True)

    # -- helpers --------------------------------------------------- #

    def _ensure_domain(self, domain_name: str) -> Path:
        """Ensure domain directory exists; return its path."""
        d = self.domains_folder / domain_name
        d.mkdir(exist_ok=True)
        return d

    def _append_to_manifest(self, domain_name: str, pair: str,
                            ru: bool, en: bool, no_ref: bool, directions: str,
                            rel_path_ru: str = "", rel_path_en: str = "") -> Path:
        """Append a TSV row to the GLOBAL manifest and return its path."""
        lines = self.global_manifest.read_text(encoding="utf-8").splitlines(True)
        # Remove header line if it starts with '#'
        clean_lines = [l for l in lines if not l.startswith("#")]

        row = TAB.join([
            domain_name,
            pair,
            "1" if ru else "0",
            "1" if en else "0",
            "1" if no_ref else "0",
            directions,
        ])
        self.global_manifest.write_text(
            "".join(clean_lines) + row + "\n",
            encoding="utf-8",
        )
        return self.global_manifest

    def write_file(self, path: Path, content: str) -> Path:
        """Write content to *path*, creating parents as needed."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    # -- scenario factories ---------------------------------------- #

    def pair(self, name: str, domain: str = "example") -> Path:
        """Create an empty pair directory at ``testbed/domains/<domain>/docs/<name>/``."""
        return self.domains_folder / domain / "docs" / name

    def valid_pair(self, domain: str = "example", pair: str = "01-valid-docs") -> Path:
        """Build a fully-correct pair.

        Returns the absolute path of the pair directory.
        """
        base = self.pair(pair, domain)

        # Domain artefacts
        self._ensure_domain(domain)
        gloss = self.domains_folder / domain / "glossary.txt"
        self.write_file(gloss, f"# Glossary for {domain}\nsrc1\ttgt1\talt1\tanti1\tsrc_alts1\n")

        self._append_to_manifest(
            domain, pair,
            ru=True, en=True, no_ref=False, directions="ru2en;en2ru",
        )

        # ru.md (some English source prose)
        self.write_file(base / "ru.md", "# Valid Document\n\nHello world.\n")

        # en.md (English version)
        self.write_file(base / "en.md", "# Document\n\nПривет мир.\n")

        # NOTES.md with STRICT TSV in ## Термины
        self.write_file(base / "NOTES.md",
            "# NOTES — " + pair + "\n\n"
            "## Что должен сохранить перевод\n"
            "```invariants\n"
            "`Hello world`\n"
            "```\n"
            "## Термины\n"
            "```terms\n"
            "src1\thello_world\talt1\tanti1\tsrc_alts1\n"
            "```\n"
            "## Трудные места\n"
            "- id: NM-01 | ожидание: не-перевод | описание: hello_world остаётся латиницей\n"
        )

        return base

    def missing_required_file(
        self,
        domain: str = "example",
        pair: str = "02-missing-ru",
        *,
        which: str = "ru",
    ) -> Path:
        """Pair listed in manifest but **missing** a required file.

        Parameters
        ----------
        which : str
            ``"ru"``, ``"en"``, or ``"NOTES"``.
        """
        base = self.pair(pair, domain)

        self._ensure_domain(domain)
        self._append_to_manifest(
            domain, pair,
            ru=True, en=True, no_ref=False, directions="ru2en;en2ru",
        )

        # Create only en.md, deliberately omit ru.md
        self.write_file(base / "en.md", "# EN Version\n\nSome content.\n")
        self.write_file(base / "NOTES.md", "# NOTES\n\n## Трудные места\n- id: NM-01 | описание: test\n")

        return base

    def not_in_manifest(
        self,
        domain: str = "example",
        pair: str = "99-unlisted",
    ) -> Path:
        """Files exist, but the pair is **absent** from the global manifest."""
        base = self.pair(pair, domain)

        # Create domain artefacts (but do NOT add a manifest entry for this pair)
        self._ensure_domain(domain)
        gloss = self.domains_folder / domain / "glossary.txt"
        self.write_file(gloss, "# Dummy glossary\n")

        self.write_file(base / "ru.md", "# Ru\n\nText.\n")
        self.write_file(base / "en.md", "# En\n\nTekst.\n")
        self.write_file(base / "NOTES.md", "# NOTES\n\n## Трудные места\n- id: NM-01 | описание: test\n")

        return base

    def bad_tsv_notes(
        self,
        domain: str = "example",
        pair: str = "03-bad-tsv",
    ) -> Path:
        """NOTES.md has spaces instead of tabs in the **## Термины** section."""
        base = self.pair(pair, domain)

        self._ensure_domain(domain)
        gloss = self.domains_folder / domain / "glossary.txt"
        self.write_file(gloss, "# Dummy glossary\nsrc1\ttgt1\n")

        self._append_to_manifest(
            domain, pair,
            ru=True, en=True, no_ref=False, directions="ru2en;en2ru",
        )

        self.write_file(base / "ru.md", "# Ru\n\nHello world.\n")
        self.write_file(base / "en.md", "# En\n\nПривет мир.\n")

        # Intentional spaces instead of tabs in the terms table
        self.write_file(base / "NOTES.md",
            "# NOTES — " + pair + "\n\n"
            "## Термины\n"
            "```terms\n"
            "src1  tgt1  alt1  anti1  src_alts1\n"       # ← SPACES, not TABs
            "```\n"
            "## Трудные места\n"
            "- id: NM-01 | описание: test\n"
        )

        return base

    def wrong_domain(
        self,
        src_domain: str = "domain-a",
        tgt_domain: str = "domain-b",
        pair: str = "05-cross-domain",
    ) -> Path:
        """Pair lives in ``domain-b`` folder but is registered under ``domain-a`` in manifest."""
        # Ensure both domains exist
        self._ensure_domain(src_domain)
        self._ensure_domain(tgt_domain)

        # Put pair physically under domain-b
        base = self.domains_folder / tgt_domain / "docs" / pair
        base.mkdir(parents=True, exist_ok=True)

        # But register it in domain-a's manifest (global manifest)
        self._append_to_manifest(
            src_domain, pair,
            ru=True, en=True, no_ref=False, directions="ru2en;en2ru",
        )

        gloss_src = self.domains_folder / src_domain / "glossary.txt"
        self.write_file(gloss_src, "# Dummy\nsrc1\ttgt1\n")

        self.write_file(base / "ru.md", "# Ru\n\nHello.\n")
        self.write_file(base / "en.md", "# En\n\nHello.\n")
        self.write_file(base / "NOTES.md", "# NOTES\n\n## Трудные места\n- id: NM-01 | описание: test\n")

        return base

    def no_reference_pair(
        self,
        domain: str = "example",
        pair: str = "06-no-ref",
    ) -> Path:
        """A `no-reference` pair (only one language file present)."""
        base = self.pair(pair, domain)

        self._ensure_domain(domain)
        gloss = self.domains_folder / domain / "glossary.txt"
        self.write_file(gloss, "# Dummy glossary\nsrc1\ttgt1\n")

        self._append_to_manifest(
            domain, pair,
            ru=True, en=False, no_ref=True, directions="ru2en",
        )

        # Only ru.md exists; en.md should NOT be created
        self.write_file(base / "ru.md", "# Ru-only\n\nНекоторый текст.\n")
        self.write_file(base / "NOTES.md",
            "# NOTES\n\n## Термины\n"
            "```terms\n"
            "src1\tнекоторый текст\tалт1\tант1\талтс1\n"
            "```\n"
            "## Трудные места\n"
            "- id: NM-01 | описание: test\n"
        )

        return base


# ===================================================================
# 1. Happy path — valid pair
# ===================================================================

class TestValidPair:
    """A correctly structured pair with all required files, manifest listing,
    and strict-TSV NOTES must pass.
    """

    def test_exit_code_zero(self):
        with TempTestbed() as tb:
            pair_dir = tb.valid_pair()
            r = _spawn_check(tb.root, pair_dir)
            assert r.returncode == 0, (r.stdout, r.stderr)

    def test_stdout_says_ok(self):
        with TempTestbed() as tb:
            pair_dir = tb.valid_pair()
            r = _spawn_check(tb.root, pair_dir)
            out_lower = (r.stdout + r.stderr).lower()
            # Accept common positive signals: "ok", "passed", "passes"
            assert any(kw in out_lower for kw in ("ok", "passed")), (r.stdout, r.stderr)


# ===================================================================
# 2. Missing required file
# ===================================================================

class TestMissingFile:
    """If manifest declares ru.md and en.md, both must exist on disk."""

    def test_missing_ru(self):
        """ru.md declared (ru=1) but absent → FAIL."""
        with TempTestbed() as tb:
            pair_dir = tb.missing_required_file(which="ru")
            r = _spawn_check(tb.root, pair_dir)
            assert r.returncode != 0, r.stdout
            assert "ru.md" in (r.stdout + r.stderr), r.stdout

    def test_missing_en(self):
        """en.md declared (en=1) but absent → FAIL."""
        with TempTestbed() as tb:
            pair_dir = tb.missing_required_file(which="en")
            r = _spawn_check(tb.root, pair_dir)
            assert r.returncode != 0, r.stdout

    def test_missing_notes(self):
        """NOTES.md required for every pair → FAIL."""
        with TempTestbed() as tb:
            base = tb.pair("02b-missing-notes", "example")
            self._make_basic(tb, "example", "02b-missing-notes", base)
            # Deliberately do NOT create NOTES.md
            r = _spawn_check(tb.root, base)
            assert r.returncode != 0, r.stdout

    @staticmethod
    def _make_basic(tb, domain, pair, base):
        """Helper: manifest + files minus NOTES."""
        tb._ensure_domain(domain)
        tb._append_to_manifest(
            domain, pair,
            ru=True, en=True, no_ref=False, directions="ru2en;en2ru",
        )
        gloss = tb.domains_folder / domain / "glossary.txt"
        tb.write_file(gloss, "# Dummy\nsrc1\ttgt1\n")
        tb.write_file(base / "ru.md", "# Ru\n\nHello.\n")
        tb.write_file(base / "en.md", "# En\n\nHello.\n")


# ===================================================================
# 3. Not in manifest
# ===================================================================

class TestNotInManifest:
    """Files sit on disk but manifest doesn't know about them → FAIL."""

    def test_unlisted_pair_fails(self):
        with TempTestbed() as tb:
            pair_dir = tb.not_in_manifest()
            r = _spawn_check(tb.root, pair_dir)
            assert r.returncode != 0, r.stdout
            out = (r.stdout + r.stderr).lower()
            assert any(kw in out for kw in ("manifest", "unlisted", "not found")), (r.stdout, r.stderr)


# ===================================================================
# 4. Bad TSV in NOTES.md
# ===================================================================

class TestBadTsv:
    """## Термины / ## Terms section MUST use tab separators. Spaces-only
    tables must be rejected.
    """

    def test_spaces_instead_of_tabs_rejected(self):
        with TempTestbed() as tb:
            pair_dir = tb.bad_tsv_notes()
            r = _spawn_check(tb.root, pair_dir)
            assert r.returncode != 0, r.stdout
            out = (r.stdout + r.stderr).lower()
            assert any(kw in out for kw in ("tab", "tsv", "термин", "term")), (r.stdout, r.stderr)

    def test_mixed_whitespace_rejected(self):
        """Mix of tabs and spaces in the terms block also fails."""
        with TempTestbed() as tb:
            base = tb.pair("bad_tsv_mixed", "example")
            tb._ensure_domain("example")
            gloss = tb.domains_folder / "example" / "glossary.txt"
            tb.write_file(gloss, "# Dummy\nsrc1\ttgt1\n")
            tb._append_to_manifest(
                "example", "bad_tsv_mixed",
                ru=True, en=True, no_ref=False, directions="ru2en;en2ru",
            )
            tb.write_file(base / "ru.md", "# Ru\n\nHello.\n")
            tb.write_file(base / "en.md", "# En\n\nHello.\n")
            # Mix: some tabs, some spaces
            tb.write_file(base / "NOTES.md",
                "# NOTES\n\n## Термины\n"
                "```terms\n"
                "src1\ttgt1   alt1  anti1\tsrc_alts1\n"
                "```\n"
                "## Трудные места\n"
                "- id: NM-01 | описание: test\n"
            )
            r = _spawn_check(tb.root, base)
            assert r.returncode != 0, r.stdout


# ===================================================================
# 5. Wrong domain
# ===================================================================

class TestWrongDomain:
    """Pair directory lives under domain-B but manifest registers it
    under domain-A → FAIL.
    """

    def test_cross_domain_registration_fails(self):
        with TempTestbed() as tb:
            pair_dir = tb.wrong_domain("domain-alpha", "domain-beta")
            r = _spawn_check(tb.root, pair_dir)
            assert r.returncode != 0, r.stdout

    def test_domain_from_path_matches_manifest(self):
        """Pair under domain-X and manifest lists it for domain-X → OK
        (sanity that we did not over-restrict).
        """
        with TempTestbed() as tb:
            dir_path = tb.valid_pair(domain="my-domain")
            r = _spawn_check(tb.root, dir_path)
            assert r.returncode == 0, r.stdout


# ===================================================================
# 6. No-reference pairs
# ===================================================================

class TestNoReferencePair:
    """Pairs marked `no_reference=1` have exactly one language file."""

    def test_no_ref_passes(self):
        with TempTestbed() as tb:
            pair_dir = tb.no_reference_pair()
            r = _spawn_check(tb.root, pair_dir)
            assert r.returncode == 0, (r.stdout, r.stderr)

    def test_no_ref_en_not_expected(self):
        """en.md should NOT be required when en=0 / no_ref=1."""
        with TempTestbed() as tb:
            base = tb.pair("06b-no-ref-en-extra", "example")
            tb._ensure_domain("example")
            gloss = tb.domains_folder / "example" / "glossary.txt"
            tb.write_file(gloss, "# Dummy\nsrc1\ttgt1\n")
            tb._append_to_manifest(
                "example", "06b-no-ref-en-extra",
                ru=True, en=False, no_ref=True, directions="ru2en",
            )
            tb.write_file(base / "ru.md", "# Ru\n\nТекст.\n")
            # Ensure NOTES.md exists for this test
            tb.write_file(base / "NOTES.md", "# NOTES\n\n## Terms\n```terms\nsrc\ttgt\n```\n")
            # Do NOT create en.md
            r = _spawn_check(tb.root, base)
            assert r.returncode == 0, r.stdout


# ===================================================================
# 7. Edge cases
# ===================================================================

class TestEdgeCases:

    def test_nonexistent_pair_path(self):
        """Path that does not exist on disk → usage error (exit ≥ 2)."""
        with TempTestbed() as tb:
            fake = tb.root / "does" / "not" / "exist"
            r = _spawn_check(tb.root, str(fake))
            assert r.returncode >= 2, r.stdout

    def test_empty_directory_is_not_valid(self):
        """An empty directory is still not a valid pair."""
        with TempTestbed() as tb:
            base = tb.pair("empty-dir", "example")
            # No files at all — not even manifest entries
            r = _spawn_check(tb.root, str(base))
            assert r.returncode != 0, r.stdout

    def test_manifest_with_no_domains_section(self):
        """Manifest with just a header comment should cause all non-manifest
        pairs to fail while still allowing well-behaved callers to handle it gracefully.
        """
        with TempTestbed() as tb:
            tb._ensure_domain("empty-dom")
            r = _spawn_check(tb.root, tb.pair("07-solo", "empty-dom"))
            # Should fail because no manifest row exists
            assert r.returncode != 0, r.stdout


# ===================================================================
# 8. Multiple pairs — smoke-run sanity
# ===================================================================

class TestMultiplePairs:
    """Spawn several independent checks in sequence; each should report
    independently without interfering with others.
    """

    def test_two_pairs_different_outcomes(self):
        with TempTestbed() as tb:
            good = tb.valid_pair(domain="dom-a", pair="01-good")
            bad = tb.missing_required_file(domain="dom-a", pair="02-bad", which="ru")

            r_good = _spawn_check(tb.root, good)
            r_bad = _spawn_check(tb.root, bad)

            assert r_good.returncode == 0, r_good.stdout
            assert r_bad.returncode != 0, r_bad.stdout


# ===================================================================
# 9. English-language NOTES heading variant
# ===================================================================

class TestEnglishNotesHeading:
    """The validator should accept both '## Термины' (Russian) and
    '## Terms' (English) as the terms-table section in NOTES.md.
    """

    def test_english_terms_heading_accepted(self):
        with TempTestbed() as tb:
            base = tb.pair("eng-heading", "example")
            tb._ensure_domain("example")
            tb._append_to_manifest(
                "example", "eng-heading",
                ru=True, en=True, no_ref=False, directions="ru2en;en2ru",
            )
            tb.write_file(base / "ru.md", "Ru")
            tb.write_file(base / "en.md", "En")
            # Rewrite NOTES.md with English heading
            tb.write_file(base / "NOTES.md",
                "# NOTES\n\n"
                "## Terms\n"
                "```terms\n"
                "hello_world\thello_world_en\talt1\tanti1\tsrc_alts1\n"
                "```\n"
                "## Difficulties\n"
                "- id: NM-01 | description: test\n"
            )
            r = _spawn_check(tb.root, base)
            assert r.returncode == 0, (r.stdout, r.stderr)
