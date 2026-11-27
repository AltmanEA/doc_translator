"""Тесты для grade.py — сборка и валидация grade.md."""

from pathlib import Path

import pytest
import yaml as _yaml

# Путь к testbed/eval (откуда берутся модули grade).
_HERE = Path(__file__).resolve().parent

import sys  # noqa: E402 — до импорта grade, чтобы добавить путь
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from grade import REQUIRED_KEYS, parse_grade_md, render_grade_md, validate_frontmatter


def _extract_yaml_from_spec():
    """Прочитать SPECIFICATION.md и извлечь YAML-блок Примера A."""
    spec_path = _HERE.parent.parent / "SPECIFICATION.md"
    text = spec_path.read_text(encoding="utf-8")
    # Находим блок между ```yaml и ``` внутри секции "Приложение A"
    start_marker = "\n```yaml\n"
    end_marker = "\n```\n"
    idx_start = text.index(start_marker) + len(start_marker)
    idx_end = text.index(end_marker, idx_start)
    return text[idx_start:idx_end]


# ======================== эталонный пример Приложение A =======================


def _example_fm():
    """Front-matter словаря из Примера Приложения A (буквально)."""
    return {
        "spec_version": "1.3",
        "run_id": "programming/04-functions--ru2en--gloss",
        "pair": "programming/04-functions",
        "direction": "ru2en",
        "glossary": True,
        "repeat": 1,
        "batch_valid": True,
        "valid": True,
        "fail_reason": None,
        "I": 1,
        "term_precision": 0.94,
        "term_recall": 1.0,
        "term_fp_anti": 0,
        "term_fp_declared": 1,
        "T": 0.97,
        "T_na": False,
        "W": 5200,
        "critical": 0,
        "major": 1,
        "minor": 2,
        "M": 0.969,
        "judge_unresolved_share": 0.0,
        "unresolved_citations": [],
        "drift_count": 1,
        "D_drift": 0.95,
        "QI_diag": 0.893,
        "QI_agg": 0.893,
        "verdict": "WEAK",
        "unaccounted": [],
        "blocks": {
            "A": {
                "A1": True,
                "A2": True,
                "A3": True,
                "A4": True,
                "A5": True,
                "A6": True,
                "score": "6/6",
            },
            "B": {
                "B1": 3,
                "B2": 2,
                "B3": 2,
                "B4": 3,
                "score": "10/12",
                "B_na": False,
            },
            "C": {
                "k": 4,
                "n": 5,
                "score": "4/5",
                "C_na": False,
                "low_n": False,
                "items": [
                    {"id": "NM-01", "pass": True},
                    {"id": "NM-02", "pass": False},
                    {"id": "NM-03", "pass": True},
                    {"id": "NM-04", "pass": True},
                    {"id": "NM-05", "pass": True},
                ],
            },
            "P_run": {"count": 0, "items": []},
        },
        "citations": [
            {
                "item": "M.major.1",
                "file": "translated.md",
                "lines": "L120-L124",
                "note": "пропуск предложения",
            },
            {
                "item": "drift.1",
                "file": "decisions.md",
                "lines": "L31-L33",
                "note": "scope: область видимости / сфера",
            },
            {
                "item": "C.NM-02",
                "file": "translated.md",
                "lines": "L402-L405",
                "note": "this переведён, ожидалось не-перевод",
            },
        ],
    }


EXAMPLE_YAML_RAW = _extract_yaml_from_spec()


class TestExampleAppendixA:
    """Эталонный пример из Приложения A SPECIFICATION.md."""

    def test_parse_example(self):
        fm = parse_grade_md(EXAMPLE_YAML_RAW)
        assert isinstance(fm, dict)

    def test_validate_passes(self):
        fm = parse_grade_md(EXAMPLE_YAML_RAW)
        validate_frontmatter(fm)  # не бросает

    def test_render_contains_values_and_sections(self):
        fm = parse_grade_md(EXAMPLE_YAML_RAW)
        rendered = render_grade_md(fm)

        # Значения
        assert "0.893" in rendered
        assert "WEAK" in rendered
        assert "10/12" in rendered
        assert "4/5" in rendered
        assert "NM-02" in rendered

        # Секции
        for heading in ["Метрики", "Блок A", "Блок B", "Блок C", "P_run", "Цитаты"]:
            assert f"## {heading}" in rendered, f"Отсутствует заголовок: ## {heading}"


# ============================ round-trip ============================


class TestRoundTrip:
    """parse(render(fm)) == fm для трёх вариантов."""

    def _rt(self, fm, label=""):
        rendered = render_grade_md(fm)
        parsed_again = parse_grade_md(rendered)
        assert parsed_again is not None
        for key in REQUIRED_KEYS:
            if key not in parsed_again:
                pytest.fail(f"{label}: после roundtrip пропущен ключ {key}")
            left = parsed_again[key]
            right = fm.get(key)
            if isinstance(right, list):
                assert list(left) == list(right), (
                    f"{label} [{key}]:\n  orig={right!r}\n  rt={left!r}"
                )
            elif isinstance(right, dict):
                assert dict(left) == dict(right), (
                    f"{label} [{key}]:\n  orig={right!r}\n  rt={left!r}"
                )
            else:
                assert left == right, (
                    f"{label} [{key}]:\n  orig={right!r}\n  rt={left!r}"
                )

    def test_roundtrip_pass_full(self):
        self._rt(_example_fm(), "PASS-full")

    def test_roundtrip_fail_qi_b_na(self):
        fm = _example_fm()
        fm["verdict"] = "FAIL"
        fm["fail_reason"] = "qi"
        fm["QI_diag"] = 0.70
        fm["QI_agg"] = 0
        fm["blocks"]["B"] = {"B_na": True, "score": None}
        self._rt(fm, "FAIL-qib")

    def test_roundtrip_c_na(self):
        fm = _example_fm()
        fm["verdict"] = "PASS"
        fm["fail_reason"] = None
        fm["blocks"]["C"] = {
            "C_na": True,
            "k": 0,
            "n": 0,
            "score": None,
        }
        self._rt(fm, "C_na")


# ============================ validate_frontmatter отрицательные ============================


class TestValidateNegative:
    """validate_frontmatter raises ValueError для невалидных данных."""

    @pytest.mark.parametrize("missing_key", sorted(REQUIRED_KEYS))
    def test_missing_key_raises(self, missing_key):
        fm = _example_fm()
        del fm[missing_key]
        with pytest.raises(ValueError, match=r"^отсутствует обязательный ключ"):
            validate_frontmatter(fm)

    def test_verdict_maybe(self):
        fm = _example_fm()
        fm["verdict"] = "MAYBE"
        with pytest.raises(ValueError, match="verdict"):
            validate_frontmatter(fm)

    def test_pass_with_fail_reason(self):
        fm = _example_fm()
        fm["verdict"] = "PASS"
        fm["fail_reason"] = "artifacts"
        with pytest.raises(ValueError, match="verdict.*PASS"):
            validate_frontmatter(fm)

    def test_fail_with_none_reason(self):
        fm = _example_fm()
        fm["verdict"] = "FAIL"
        fm["fail_reason"] = None
        with pytest.raises(ValueError, match="verdict FAIL.*None"):
            validate_frontmatter(fm)

    def test_b_no_score(self):
        fm = _example_fm()
        fm["blocks"]["B"]["score"] = None
        fm["blocks"]["B"]["B1"] = 3
        fm["blocks"]["B"]["B_na"] = False
        with pytest.raises(ValueError, match="blocks.B.score"):
            validate_frontmatter(fm)

    def test_c_length_incompatible(self):
        """C score «4/5» при items.length 3 → ValueError (n≠len(items))."""
        fm = _example_fm()
        fm["blocks"]["C"]["n"] = 3
        fm["blocks"]["C"]["score"] = "3/3"  # согласованный score
        fm["blocks"]["C"]["items"] = [
            {"id": "NM-01", "pass": True},
            {"id": "NM-02", "pass": False},
            {"id": "NM-03", "pass": True},
            {"id": "NM-04", "pass": True},  # 4 items, n=3 → mismatch
        ]
        with pytest.raises(ValueError, match="blocks.C.items"):
            validate_frontmatter(fm)

    def test_p_run_count_negative(self):
        fm = _example_fm()
        fm["blocks"]["P_run"]["count"] = -1
        with pytest.raises(ValueError, match="blocks.P_run.count"):
            validate_frontmatter(fm)

    def test_lines_bad_format(self):
        fm = _example_fm()
        fm["citations"][0]["lines"] = "120-124"
        with pytest.raises(ValueError, match="lines.*верный формат"):
            validate_frontmatter(fm)

    def test_repeat_4(self):
        fm = _example_fm()
        fm["repeat"] = 4
        with pytest.raises(ValueError, match="repeat"):
            validate_frontmatter(fm)


# ============================ positive no-reference ============================


class TestNoReference:
    """no-reference: B_na=true, score=None → валиден, рендер содержит 'B_na'."""

    def test_b_na_valid(self):
        fm = _example_fm()
        fm["blocks"]["B"] = {"B_na": True, "score": None}
        validate_frontmatter(fm)  # не бросает

    def test_b_na_rerender_contains_na(self):
        fm = _example_fm()
        fm["blocks"]["B"] = {"B_na": True, "score": None}
        rendered = render_grade_md(fm)
        assert "B_na: true" in rendered


# ============================ ensure_ascii / unicode ============================


class TestUnicode:
    """render содержит кириллицу из note без экранирования."""

    def test_cyrillic_note_not_escaped(self):
        fm = _example_fm()
        rendered = render_grade_md(fm)
        assert "пропуск предложения" in rendered
        assert "область видимости" in rendered


# ============================ порядок ключей ============================


class TestKeyOrder:
    """Ключи в front-matter выводятся в порядке REQUIRED_KEYS."""

    def test_sorted_keys_match_required_keys(self):
        fm = _example_fm()
        rendered = render_grade_md(fm)

        # Парсим front-matter из рендера, чтобы получить порядок ключей
        stripped = rendered.strip()
        first_dash = stripped.index("---")
        second_dash = stripped.index("---", first_dash + 3)
        yaml_part = stripped[first_dash + 3 : second_dash]

        keys_in_order: list[str] = []
        for line in yaml_part.splitlines():
            line_stripped = line.lstrip()
            if line_stripped and ":" in line_stripped and not line_stripped.startswith("#"):
                key = line_stripped.split(":", 1)[0].strip()
                if key:
                    keys_in_order.append(key)

        required_set = set(REQUIRED_KEYS)
        required_found = [k for k in keys_in_order if k in required_set]

        assert required_found == REQUIRED_KEYS, (
            f"\nОжидаемый порядок:\n  {REQUIRED_KEYS}\nПолучено:\n  {required_found}"
        )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
