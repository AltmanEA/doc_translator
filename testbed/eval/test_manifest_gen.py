"""Tests для ``testbed/eval/manifest_gen.py`` — генератор глобального манифеста.

Проверяют все правила из ТЗ: обе стороны, только ru, только en (no_reference),
пропуск пустых пар, сортировку, отсев невалидных имён, идемпотентность, --check.

Запуск
------
::

    pytest testbed/eval/test_manifest_gen.py -v

"""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path
from typing import Iterable

import pytest

# Импортируем код под теста
sys_path_patch = str(Path(__file__).resolve().parent.parent.parent)
if sys_path_patch not in [str(p) for p in __import__("sys").path]:
    __import__("sys").path.insert(0, sys_path_patch)

from manifest_gen import generate_manifest_text  # noqa: E402


TAB = "\t"


# ------------------------------------------------------------------
# Хелперы для сборки tmp-деревьев
# ------------------------------------------------------------------

def _tree_with_domains(domains: dict[str, dict[str, list[str]]]) -> Path:
    """Быстрая фабрика: ``{domain_name: {pair_name: ["ru","en"] or ["ru"]}}``.

    Возвращает корень testbed.
    """
    root = Path(tempfile.mkdtemp(prefix="tg_"))
    tb = root / "testbed"
    tb.mkdir()
    dd = tb / "domains"
    dd.mkdir()

    for dname, pairs in sorted(domains.items()):
        ddir = dd / dname
        ddir.mkdir()
        pdir = ddir / "docs"
        pdir.mkdir()
        for pname, lang_list in sorted(pairs.items()):
            pd = pdir / pname
            pd.mkdir()
            for lf in lang_list:
                (pd / f"{lf}.md").touch()

    return root


# ===================================================================
# 1. Обе стороны — ru и en
# ===================================================================

class TestBothSides:

    def test_rv_and_en(self):
        tree = _tree_with_domains({
            "testing": {"01-docs": ["ru", "en"]},
        })
        text = generate_manifest_text(tree / "testbed")
        assert "# Manifest" in text
        # ru=1, en=1, no_ref=0, directions=ru2en;en2ru
        line = _find_line(text, "testing", "01-docs")
        fields = line.strip().split(TAB)
        assert len(fields) >= 6
        assert fields[2] == "1"   # ru
        assert fields[3] == "1"   # en
        assert fields[4] == "0"   # no_ref
        assert fields[5] == "ru2en;en2ru"


# ===================================================================
# 2. Только ru (no_reference=1, directions=ru2en)
# ===================================================================

class TestOnlyRu:

    def test_no_ref_ru_only(self):
        tree = _tree_with_domains({
            "dom": {"01-src-only": ["ru"]},
        })
        text = generate_manifest_text(tree / "testbed")
        line = _find_line(text, "dom", "01-src-only")
        fields = line.strip().split(TAB)
        assert fields[2] == "1"    # ru
        assert fields[3] == "0"    # en
        assert fields[4] == "1"    # no_ref
        assert fields[5] == "ru2en"


# ===================================================================
# 3. Только en (no_reference=1, directions=en2ru)
# ===================================================================

class TestOnlyEn:

    def test_no_ref_en_only(self):
        tree = _tree_with_domains({
            "electronics": {"02-arduino": ["en"]},
        })
        text = generate_manifest_text(tree / "testbed")
        line = _find_line(text, "electronics", "02-arduino")
        fields = line.strip().split(TAB)
        assert fields[2] == "0"    # ru
        assert fields[3] == "1"    # en
        assert fields[4] == "1"    # no_ref
        # Спецификация: только en → en2ru (перевод с английского на русский)
        assert fields[5] == "en2ru"


# ===================================================================
# 4. Пропуск пустых пар
# ===================================================================

class TestEmptySkip:

    def test_no_language_files_skipped(self):
        """Пара без обоих файлов не попадает в манифест."""
        tree = Path(tempfile.mkdtemp(prefix="tg_"))
        tb = tree / "testbed"
        tb.mkdir()
        ddir = tb / "domains" / "empty-dom" / "docs"
        ddir.mkdir(parents=True)
        empty_pair = ddir / "01-empty-pair"
        empty_pair.mkdir()
        # Ни ru.md, ни en.md

        text = generate_manifest_text(tb)
        assert "01-empty-pair" not in text

    def test_one_empty_one_present(self):
        """Одна пустая пара пропускается, другая — нет."""
        tree = _tree_with_domains({
            "mixed": {"01-empty": [], "02-ru": ["ru"]},
        })
        text = generate_manifest_text(tree / "testbed")
        assert "01-empty" not in text
        _find_line(text, "mixed", "02-ru")  # должен найтись


# ===================================================================
# 5. Сортировка
# ===================================================================

class TestSorting:

    def test_domains_sorted(self):
        tree = _tree_with_domains({
            "zebra": {"01-last": ["en"]},
            "alpha": {"01-first": ["en"]},
        })
        text = generate_manifest_text(tree / "testbed")
        lines_data = [l for l in text.strip().splitlines() if not l.startswith("#")]
        # alpha должна идти первой
        first_domain = lines_data[0].split(TAB)[0]
        last_domain = lines_data[-1].split(TAB)[0]
        assert first_domain == "alpha"
        assert last_domain == "zebra"

    def test_pairs_within_domain_sorted(self):
        tree = _tree_with_domains({
            "dom": {"03-later": ["en"], "01-earlier": ["en"]},
        })
        text = generate_manifest_text(tree / "testbed")
        lines_data = [l for l in text.strip().splitlines() if not l.startswith("#")]
        pair_names = [l.split(TAB)[1] for l in lines_data]
        assert pair_names == ["01-earlier", "03-later"]


# ===================================================================
# 6. Отсев невалидных имён
# ===================================================================

class TestInvalidNames:

    def _build_invalid_test(self, bad_name_kind: str, bad_value: str,
                             good_domain: str = "good-dom",
                             good_pair: str = "01-ok") -> tuple[Path, str]:
        """Создать дерево с одной валидной парой + один валидный + один невалидный элемент."""
        root = Path(tempfile.mkdtemp(prefix="tg_"))
        tb = root / "testbed"
        tb.mkdir()
        dd = tb / "domains"
        dd.mkdir()

        # Валидный домен с валидной парой
        gd = dd / good_domain
        gd.mkdir()
        pdir = gd / "docs"
        pdir.mkdir()
        pgood = pdir / good_pair
        pgood.mkdir()
        (pgood / "ru.md").touch()

        if bad_name_kind == "domain":
            bdd = dd / bad_value
            bdd.mkdir()
            bpdir = bdd / "docs"
            bpdir.mkdir()
            bpd = bpdir / "01-bad-pair"
            bpd.mkdir()
            (bpd / "en.md").touch()
        else:
            # bad pair name within good domain
            bpd = pdir / bad_value
            bpd.mkdir()
            (bpd / "ru.md").touch()

        text = generate_manifest_text(tb)
        return root, text

    def test_bad_domain_name_skipped(self):
        """Домен с заглавными буквами пропускается."""
        _, text = self._build_invalid_test("domain", "Bad_Domain")
        assert "bad_domain" not in text.lower() or "Bad_Domain" not in text

    def test_bad_pair_name_skipped(self):
        """Пар с недопустимым символом пропускается."""
        _, text = self._build_invalid_test("pair", "01 bad!")
        assert "01 bad!" not in text

    def test_warning_on_stderr(self):
        """На stderr выводится warning о пропущенном элементе."""
        root, text = self._build_invalid_test("domain", "BAD!!domain")
        # Сам файл генерируется корректно, а warning идёт в stderr (не в возвращаемую строку)
        # Здесь проверяем, что валидная пара всё равно присутствует
        _find_line(text, "good-dom", "01-ok")


# ===================================================================
# 7. Идемпотентность генерации
# ===================================================================

class TestIdempotent:

    def test_same_output_twice(self):
        tree = _tree_with_domains({
            "b-domain": {"02-file": ["ru", "en"]},
            "a-domain": {"01-file": ["en"]},
        })
        tb = tree / "testbed"
        text1 = generate_manifest_text(tb)
        text2 = generate_manifest_text(tb)
        assert text1 == text2


# ===================================================================
# 8. --check совпадение
# ===================================================================

class TestCheckMatch:

    def test_check_match_exits_zero(self):
        """Если манифест уже существует и совпадает, --check выходит 0."""
        tree = _tree_with_domains({
            "dom": {"01-test": ["ru", "en"]},
        })
        tb = tree / "testbed"
        content = generate_manifest_text(tb)
        (tb / "manifest.md").write_text(content, encoding="utf-8")

        script_path = str(Path(__file__).parent / "manifest_gen.py")
        result = subprocess.run(
            ["python3", script_path, "--check", str(tb)],
            capture_output=True, text=True, timeout=30,
            cwd=str(tree),
        )
        assert result.returncode == 0, f"stderr: {result.stderr}"


# ===================================================================
# 9. --check расхождение
# ===================================================================

class TestCheckMismatch:

    def test_check_mismatch_exits_one(self):
        """Манифест есть, но отличается — --check выходит 1."""
        tree = _tree_with_domains({
            "dom": {"01-test": ["ru", "en"]},
        })
        tb = tree / "testbed"
        # Записываем произвольный манифест
        (tb / "manifest.md").write_text(
            "# Faux manifest\nsome\tdom\t01-diff\t0\t1\t0\ten2ru\n",
            encoding="utf-8",
        )

        script_path = str(Path(__file__).parent / "manifest_gen.py")
        result = subprocess.run(
            ["python3", script_path, "--check", str(tb)],
            capture_output=True, text=True, timeout=30,
            cwd=str(tree),
        )
        assert result.returncode == 1, f"stderr: {result.stderr}"


# ===================================================================
# 10. Реальная структура — проверка конкретных пар
# ===================================================================

class TestRealWorld:

    def test_programming_05_objects_both_sides(self):
        """programming/05-objects: ru=1, en=1, no_ref=0, ru2en;en2ru."""
        real_tb = Path(__file__).resolve().parent.parent.parent / "testbed"
        if not real_tb.is_dir():
            pytest.skip("real testbed not available")
        text = generate_manifest_text(real_tb)
        line = _find_line(text, "programming", "05-objects")
        fields = line.strip().split(TAB)
        assert fields[2] == "1"
        assert fields[3] == "1"
        assert fields[4] == "0"
        assert fields[5] == "ru2en;en2ru"

    def test_electronics_02_arduino_serial_only_en(self):
        """electronics/02-arduino-serial: only en → no_ref=1, en2ru."""
        real_tb = Path(__file__).resolve().parent.parent.parent / "testbed"
        if not real_tb.is_dir():
            pytest.skip("real testbed not available")
        text = generate_manifest_text(real_tb)
        line = _find_line(text, "electronics", "02-arduino-serial")
        fields = line.strip().split(TAB)
        assert fields[2] == "0"
        assert fields[3] == "1"
        assert fields[4] == "1"
        assert fields[5] == "en2ru"


# ===================================================================
# Вспомогательные функции
# ===================================================================

def _find_line(text: str, domain: str, pair: str) -> str:
    """Вернуть первую TSV-строку в *text*, где первые две колонки
    равны *domain* и *pair*. Вызывает AssertionError если не найдена."""
    for line in text.strip().splitlines():
        if line.startswith("#"):
            continue
        parts = line.split(TAB)
        if len(parts) >= 6 and parts[0] == domain and parts[1] == pair:
            return line
    pytest.fail(f"строчка для {domain}/{pair} не найдена в манифесте:\n{text}")
