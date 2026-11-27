# -*- coding: utf-8 -*-
"""Тесты для модуля manifest.py — глобальный манифест тестовых пар."""

import re
from pathlib import Path

import pytest

from testbed.eval.manifest import (
    ManifestError,
    ManifestRow,
    available_directions,
    load_manifest,
    parse_manifest,
    paths_exist,
    pair_path,
    plan_directions,
    validate_rows,
)


# ──────────────────── fixtures / helpers ────────────────────


def _good_manifest() -> str:
    """Простой манифест из трёх строк данных."""
    return (
        "programming\t01-intro\t1\t1\t0\tru2en;en2ru\n"
        "ai-ml\t02-basics\t0\t1\t1\ten2ru\n"
        "networks\t03-routes\t1\t0\t1\tru2en\n"
    )


_NAME_RE_STR = r"^[a-z0-9]+(-[a-z0-9]+)*$"


# ═══════════════════════════ parse_manifest ═══════════════════════════


class TestParseManifestGood:
    """Корректный манифест."""

    def test_three_lines(self):
        rows = parse_manifest(_good_manifest())
        assert len(rows) == 3
        assert rows[0].domain == "programming"
        assert rows[0].pair == "01-intro"
        assert rows[0].ru == 1 and rows[0].en == 1
        assert rows[0].no_reference == 0
        assert rows[0].directions == ["ru2en", "en2ru"]

        assert rows[1].no_reference == 1
        assert rows[1].ru == 0 and rows[1].en == 1
        assert rows[1].directions == ["en2ru"]

    def test_comments_and_blank_lines(self):
        text = (
            "# global header comment\n"
            "\n"
            "programming\t01\t1\t0\t0\tru2en\n"
            "   \n"
            "# another comment\n"
            "ai-ml\t02\t0\t1\t1\ten2ru\n"
        )
        rows = parse_manifest(text)
        assert len(rows) == 2
        assert rows[0].domain == "programming"
        assert rows[1].domain == "ai-ml"


class TestParseManifestErrors:
    """Ошибки разбора — каждый случай должен бросить ManifestError с номером строки."""

    @pytest.mark.parametrize(
        "bad_line,label",
        [
            ("programming-no-tab", "без табуляции"),
            ("programming\t01\t1", "только 3 колонки"),
            (
                "p\tq\t1\t0\t0\tru2en\textra",
                "7 колонок",
            ),
        ],
    )
    def test_colon_count_or_tab(self, bad_line, label):
        text = bad_line + "\n"
        with pytest.raises(ManifestError, match=r"строка 1"):
            parse_manifest(text)

    def test_ru_flag_invalid(self):
        text = "programming\t01\t2\t1\t0\tru2en\n"
        with pytest.raises(ManifestError, match=r"строка 1.*ru"):
            parse_manifest(text)

    def test_en_flag_invalid(self):
        text = "programming\t01\t1\t2\t0\tru2en\n"
        with pytest.raises(ManifestError, match=r"строка 1.*en"):
            parse_manifest(text)

    def test_no_ref_flag_invalid(self):
        text = "programming\t01\t1\t0\t2\tru2en\n"
        with pytest.raises(ManifestError, match=r"строка 1.*no_reference"):
            parse_manifest(text)

    def test_directions_empty(self):
        text = "programming\t01\t1\t0\t0\t\n"
        with pytest.raises(ManifestError, match=r"строка 1.*directions"):
            parse_manifest(text)

    def test_directions_unknown_language(self):
        text = "programming\t01\t1\t0\t0\tde2ru\n"
        with pytest.raises(ManifestError, match=r"строка 1"):
            parse_manifest(text)

    def test_duplicate_directions(self):
        text = "programming\t01\t1\t0\t0\tru2en;ru2en\n"
        with pytest.raises(ManifestError, match=r"дубликат направления"):
            parse_manifest(text)


# ═══════════════════════════ validate_rows ═══════════════════════════


class TestValidateRows:

    def test_ok(self):
        rows = parse_manifest(_good_manifest())
        issues = validate_rows(rows)
        assert issues == []

    def test_no_ref_one_lang_each(self):
        # no_reference=1 при двух языках — нарушение
        row1 = ManifestRow("d", "p", 1, 1, 1, ["ru2en"])
        issues = validate_rows([row1])
        assert any("no_reference" in i for i in issues), issues

        # no_reference=0 при одном языке — нарушение (один язык → не ок)
        row2 = ManifestRow("d", "p2", 1, 0, 0, ["ru2en"])
        issues = validate_rows([row2])
        assert any("no_reference" in i for i in issues), issues

    def test_no_ref_valid_single_lang(self):
        # no_reference=1, ровно один язык — ок
        row = ManifestRow("d", "p", 1, 0, 1, ["ru2en"])
        assert validate_rows([row]) == []

        row2 = ManifestRow("d", "p", 0, 1, 1, ["en2ru"])
        assert validate_rows([row2]) == []

    def test_directions_not_in_available(self):
        # ru=1, en=1, directions содержит ru2en OK, но также 'xyz' было бы ошибка.
        # Конкретно по заданию: ru=1,en=0,directions='ru2en;en2ru' → en2ru violation
        row = ManifestRow("d", "p", 1, 0, 0, ["ru2en", "en2ru"])
        issues = validate_rows([row])
        # ru=1 → доступен только ru2en; en=0 → en2ru недоступен
        assert any("en2ru" in i and "недоступно" in i for i in issues), issues

        # Ещё пример из задания: directions ⊂ {доступных}
        # domain ok
        pass

    def test_bad_domain_name(self):
        # Capital letter
        row = ManifestRow("Bad_Name", "p", 1, 0, 0, ["ru2en"])
        issues = validate_rows([row])
        assert any("Bad_Name" in i for i in issues), issues

        # '--' в домене
        row2 = ManifestRow("a--b", "p", 1, 0, 0, ["ru2en"])
        issues2 = validate_rows([row2])
        assert any("--" in i for i in issues2), issues2

    def test_duplicate_pair(self):
        rows = [
            ManifestRow("d", "p", 1, 0, 0, ["ru2en"]),
            ManifestRow("d", "p", 0, 1, 1, ["en2ru"]),
        ]
        issues = validate_rows(rows)
        assert any("дубликат" in i for i in issues), issues

    def test_bad_pair_name(self):
        row = ManifestRow("d", "Bad_Pair", 1, 0, 0, ["ru2en"])
        issues = validate_rows([row])
        assert any("Bad_Pair" in i for i in issues), issues

        row2 = ManifestRow("d", "a--b", 1, 0, 0, ["ru2en"])
        issues2 = validate_rows([row2])
        assert any("--" in i for i in issues2), issues2

    def test_zero_languages_no_ref(self):
        # Оба языка отсутствую => не "ровно один" => с no_ref=0 согласовано
        row = ManifestRow("d", "p", 0, 0, 0, [])
        assert validate_rows([row]) == []

        # Два языка + no_ref=0 => тоже согласовано
        row2 = ManifestRow("d2", "p2", 1, 1, 0, ["ru2en"])
        # Но ru2en должен быть в доступных — en=0 => en2ru недоступен, но
        # ru2en доступен (ru=1), так что ok, если нет 'en2ru' в списке
        assert validate_rows([row2]) == []


# ═══════════════════════════ pair_path / paths_exist ═══════════════════════════


class TestPairPathAndPathsExist:
    """pair_path и paths_exist на временной структуре каталогов."""

    def test_pair_path(self, tmp_path: Path):
        row = ManifestRow("test-dom", "pair-a", 1, 1, 0, ["ru2en"])
        expected = tmp_path / "testbed" / "domains" / "test-dom" / "docs" / "pair-a"
        result = pair_path(str(tmp_path), row)
        assert result == expected

    def test_paths_exist_all_present(self, tmp_path: Path):
        # Создаём полную структуру
        base = tmp_path / "testbed" / "domains" / "test-dom" / "docs" / "pair-a"
        base.mkdir(parents=True)
        (base / "ru.md").touch()
        (base / "en.md").touch()
        (base / "NOTES.md").touch()

        rows = [ManifestRow("test-dom", "pair-a", 1, 1, 0, ["ru2en"])]
        missing = paths_exist(tmp_path, rows)
        assert missing == []

    def test_paths_exist_missing_dir(self, tmp_path: Path):
        # Каталог пары отсутствует полностью
        rows = [ManifestRow("test-dom", "pair-a", 1, 0, 0, ["ru2en"])]
        missing = paths_exist(tmp_path, rows)
        # Должен содержать путь к каталогу
        assert any("pair-a" in m for m in missing), missing

    def test_paths_exist_missing_notes(self, tmp_path: Path):
        base = tmp_path / "testbed" / "domains" / "test-dom" / "docs" / "pair-a"
        base.mkdir(parents=True)
        (base / "ru.md").touch()
        # NOTES.md нет
        rows = [ManifestRow("test-dom", "pair-a", 1, 0, 0, ["ru2en"])]
        missing = paths_exist(tmp_path, rows)
        assert any("NOTES.md" in m for m in missing), missing

    def test_paths_exist_missing_rumark(self, tmp_path: Path):
        base = tmp_path / "testbed" / "domains" / "test-dom" / "docs" / "pair-a"
        base.mkdir(parents=True)
        (base / "en.md").touch()
        (base / "NOTES.md").touch()
        # ru.md нет
        rows = [ManifestRow("test-dom", "pair-a", 1, 0, 0, ["ru2en"])]
        missing = paths_exist(tmp_path, rows)
        assert any("ru.md" in m for m in missing), missing

    def test_paths_exist_missing_enmark(self, tmp_path: Path):
        base = tmp_path / "testbed" / "domains" / "test-dom" / "docs" / "pair-a"
        base.mkdir(parents=True)
        (base / "ru.md").touch()
        (base / "NOTES.md").touch()
        # en.md нет, но en=0 → не должно быть нарушением
        rows = [ManifestRow("test-dom", "pair-a", 1, 0, 0, ["ru2en"])]
        missing = paths_exist(tmp_path, rows)
        assert missing == []

    def test_paths_exist_multiple_rows(self, tmp_path: Path):
        # Два ряда, один полный, второй без всех файлов
        base1 = tmp_path / "testbed" / "domains" / "d1" / "docs" / "p1"
        base1.mkdir(parents=True)
        (base1 / "ru.md").touch()
        (base1 / "NOTES.md").touch()

        # d1/p1: ru=1, en=0 → нужен ru.md и NOTES.md
        rows = [ManifestRow("d1", "p1", 1, 0, 0, ["ru2en"])]
        assert paths_exist(tmp_path, rows) == []

        # d2/p2: всё отсутствует
        rows2 = [ManifestRow("d2", "p2", 1, 1, 0, ["ru2en"])]
        miss2 = paths_exist(tmp_path, rows2)
        assert len(miss2) > 0


# ═══════════════════════════ available_directions ═══════════════════════════


class TestAvailableDirections:

    def test_both_langs(self):
        row = ManifestRow("d", "p", 1, 1, 0, ["ru2en", "en2ru"])
        assert available_directions(row) == ["ru2en", "en2ru"]

    def test_ru_only(self):
        row = ManifestRow("d", "p", 1, 0, 0, ["ru2en"])
        assert available_directions(row) == ["ru2en"]

    def test_en_only(self):
        row = ManifestRow("d", "p", 0, 1, 1, ["en2ru"])
        assert available_directions(row) == ["en2ru"]

    def test_partial_directions(self):
        # оба языка есть, но в directions только ru2en
        row = ManifestRow("d", "p", 1, 1, 0, ["ru2en"])
        assert available_directions(row) == ["ru2en"]

    def test_no_flags(self):
        row = ManifestRow("d", "p", 0, 0, 0, ["ru2en"])
        assert available_directions(row) == []


# ═══════════════════════════ plan_directions ═══════════════════════════


class TestPlanDirections:

    def test_requested_none(self):
        row = ManifestRow("d", "p", 1, 1, 0, ["ru2en", "en2ru"])
        assert plan_directions(row, None) == ["ru2en", "en2ru"]

    def test_requested_specific_valid(self):
        row = ManifestRow("d", "p", 1, 0, 0, ["ru2en"])
        assert plan_directions(row, "ru2en") == ["ru2en"]

    def test_requested_unavailable_raises(self):
        row = ManifestRow("d", "p", 1, 0, 0, ["ru2en"])
        # en2ru недоступен (en=0)
        with pytest.raises(ValueError, match="недоступно"):
            plan_directions(row, "en2ru")

    def test_requested_invalid_string(self):
        row = ManifestRow("d", "p", 1, 0, 0, ["ru2en"])
        with pytest.raises(ValueError, match="недопустимое направление"):
            plan_directions(row, "de2ru")

    def test_requested_none_en_only(self):
        row = ManifestRow("d", "p", 0, 1, 1, ["en2ru"])
        assert plan_directions(row, None) == ["en2ru"]


# ═══════════════════════════ load_manifest ═══════════════════════════


class TestLoadManifest:

    def test_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            load_manifest("/nonexistent/path/manifest.md")

    def test_parseable_file(self, tmp_path: Path):
        mf = tmp_path / "manifest.md"
        mf.write_text(_good_manifest(), encoding="utf-8")
        rows = load_manifest(mf)
        assert len(rows) == 3
