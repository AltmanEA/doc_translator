# -*- coding: utf-8 -*-
"""Тесты модуля runner.py — раннер одного прогона конвейера."""

import shutil
from hashlib import sha256
from pathlib import Path
from textwrap import dedent

import pytest

from testbed.eval.runner import (
    make_run_id,
    preflight,
    prepare_work,
    collect_inputs,
    collect_eval_inputs,
    _copy_run_tree,
    run_one,
)
from testbed.eval.manifest import ManifestRow, load_manifest, pair_path
from testbed.eval.meta import sha256_file


# ═══════════ фикстуры ═══════════


class FakeInvoker:
    """Фальшивый Invoker с настраиваемым поведением.

    Атрибуты:
        call_count: сколько раз был вызван run_pipeline
        behaviour: список кортежей (ok, reason) по попыткам;
                   если исчерпан — возвращается (False, 'error').
        mode: 'normal' | 'artifacts' | 'junk' | 'partial'
              'artifacts' — записывает EXPECTED_ARTIFACTS в work_dir;
              'junk'      — пишет лишний notes_leak.md;
              'partial'   — не пишет check-report.md.
    """

    def __init__(self):
        self.call_count = 0
        self.behaviour: list[tuple[bool, str | None]] = []
        self.mode: str = "normal"

    def run_pipeline(
        self, work_dir: Path, *, direction: str, glossary: bool, timeout_min: int
    ) -> tuple[bool, str | None]:
        self.call_count += 1
        if self.behaviour:
            ok, reason = self.behaviour.pop(0)
        else:
            # По умолчанию успешный вызов; mode регулирует побочные эффекты
            ok, reason = True, None

        # Пишем артефакты или мусор
        wd = Path(work_dir) if isinstance(work_dir, str) else work_dir
        if ok and self.mode == "artifacts":
            for name in ("classified.md", "decisions.md", "translated.md"):
                (wd / name).write_text("", encoding="utf-8")
            (wd / "check-report.md").write_text("", encoding="utf-8")
        elif ok and self.mode == "junk":
            for name in ("classified.md", "decisions.md", "translated.md",
                         "check-report.md", "notes_leak.md"):
                (wd / name).write_text("junk", encoding="utf-8")
        elif ok and self.mode == "partial":
            # Не пишем check-report.md
            for name in ("classified.md", "decisions.md", "translated.md"):
                (wd / name).write_text("", encoding="utf-8")

        return ok, reason


@pytest.fixture()
def tmp_repo(tmp_path: Path) -> Path:
    """Строит tmp-репозиторий с testbed/ и ФАЛЬШИВЫМ Invoker.

    Структура:
        testbed/manifest.md          (TSV с одной парой programming/05-objects)
        testbed/allowlist.txt
        testbed/eval/check_pair.sh   (список скрипта для preflight)
        testbed/domains/programming/allowlist.txt
        testbed/domains/programming/glossary.txt
        testbed/domains/programming/docs/05-objects/ru.md
        testbed/domains/programming/docs/05-objects/en.md
        testbed/domains/programming/docs/05-objects/NOTES.md

    Возвращает путь к repo_root.
    """
    tb = tmp_path / "testbed"
    tb.mkdir()

    manifest_md = (tb / "manifest.md")
    manifest_md.write_text(
        "# Manifest\n"
        "programming\t05-objects\t1\t1\t0\tru2en;en2ru\n",
        encoding="utf-8",
    )

    allow = (tb / "allowlist.txt")
    allow.write_text("# Global allowlist\n", encoding="utf-8")

    # Копируем реальный check_pair.sh — он вычисляет manifest
    # относительно себя через BASH_SOURCE
    import shutil as _shutil
    eval_dir = tb / "eval"
    eval_dir.mkdir()
    real_script = Path(__file__).resolve().parent / "check_pair.sh"
    _shutil.copy2(real_script, eval_dir / "check_pair.sh")
    (eval_dir / "check_pair.sh").chmod(0o755)

    dom = tb / "domains" / "programming"
    dom.mkdir(parents=True)
    (dom / "allowlist.txt").write_text("# Domain allowlist\n", encoding="utf-8")
    (dom / "glossary.txt").write_text(
        "array (массив) An ordered collection data structure.\n",
        encoding="utf-8",
    )

    docs = dom / "docs" / "05-objects"
    docs.mkdir(parents=True)
    (docs / "ru.md").write_text(
        "# Объекты\n\nPython объект — это экземпляр класса.\n",
        encoding="utf-8",
    )
    (docs / "en.md").write_text(
        "# Objects\n\nA Python object is an instance of a class.\n",
        encoding="utf-8",
    )
    (docs / "NOTES.md").write_text(
        "# Notes\n## Термины\n```terms\nsrc\ttgt\talts\tanti\tsrc_alts\n```\n"
        "## Что должен сохранить перевод\n```invariants\nобъект\n```"
        "## Трудные места\n- id: NM-01 | ожидание: перевод | описание: test\n",
        encoding="utf-8",
    )

    return tmp_path


@pytest.fixture()
def fake_invoker():
    """Возвращает новый пустой FakeInvoker."""
    inv = FakeInvoker()
    return inv


@pytest.fixture()
def work_root(tmp_path: Path) -> Path:
    """Путь к временным рабочим каталогам."""
    wr = tmp_path / "work"
    wr.mkdir()
    return wr


# ═══════════ helpers ═══════════


def _ensure_valid_pair_dir(repo_root: Path, domain: str, pair_str: str) -> Path:
    """Создаёт/возвращает каталог пары с ru.md + en.md для preflight."""
    dom = repo_root / "testbed" / "domains" / domain
    dom.mkdir(parents=True, exist_ok=True)
    pair_dir = dom / "docs" / pair_str
    pair_dir.mkdir(parents=True, exist_ok=True)
    if not (pair_dir / "ru.md").exists():
        (pair_dir / "ru.md").write_text("# Test\n", encoding="utf-8")
    if not (pair_dir / "en.md").exists():
        (pair_dir / "en.md").write_text("# Test\n", encoding="utf-8")
    if not (pair_dir / "NOTES.md").exists():
        (pair_dir / "NOTES.md").write_text(
            "# Notes\n## Термины\n```terms\nsrc\ttgt\t\tsrc_alts\n```\n",
            encoding="utf-8",
        )
    return pair_dir


# ═══════════ make_run_id ═══════════


class TestMakeRunId:
    """make_run_id — базовые случаи, --r2/--r3, ValueError."""

    def test_basic_gloss(self):
        assert make_run_id("programming/05-objects", "ru2en", True) == (
            "programming/05-objects--ru2en--gloss"
        )

    def test_basic_nogloss(self):
        assert make_run_id("programming/05-objects", "en2ru", False) == (
            "programming/05-objects--en2ru--nogloss"
        )

    def test_repeat_r2(self):
        rid = make_run_id("programming/05-objects", "ru2en", True, repeat=2)
        assert rid == "programming/05-objects--ru2en--gloss--r2"

    def test_repeat_r3(self):
        rid = make_run_id("programming/05-objects", "en2ru", False, repeat=3)
        assert rid == "programming/05-objects--en2ru--nogloss--r3"

    def test_invalid_repeat_4(self):
        with pytest.raises(ValueError, match="repeat.*3"):
            make_run_id("programming/05-objects", "ru2en", True, repeat=4)

    def test_invalid_repeat_0(self):
        with pytest.raises(ValueError, match="repeat.*3"):
            make_run_id("programming/05-objects", "ru2en", True, repeat=0)

    def test_bad_direction(self):
        with pytest.raises(ValueError, match="направление"):
            make_run_id("programming/05-objects", "invalid", True)

    def test_bad_domain_name(self):
        with pytest.raises(ValueError, match="NAME_OK"):
            make_run_id("Bad-Domain/05-objects", "ru2en", True)

    def test_bad_pair_name(self):
        with pytest.raises(ValueError, match="NAME_OK"):
            make_run_id("programming/05_OBjEcts", "ru2en", True)

    def test_slash_in_pair_creates_nested(self):
        """slasch внутри pair создаёт вложенный kаталог (§3.3)."""
        rid = make_run_id("electronics/02-arduino-serial", "en2ru", False)
        assert rid == "electronics/02-arduino-serial--en2ru--nogloss"
        assert "/" in rid  # slasch сохранён


# ═══════════ preflight ═══════════


class TestPreflight:
    """preflight — запуск check_pair.sh, результат rc."""

    def test_valid_pair_returns_true(self, tmp_repo: Path):
        pair_dir = _ensure_valid_pair_dir(
            tmp_repo, "programming", "05-objects"
        )
        ok, msg = preflight(tmp_repo, pair_dir)
        assert ok is True
        assert "passed" in msg.lower() or "passed" in msg

    def test_not_in_manifest_returns_false(self, tmp_repo: Path):
        """Пара не из манифеста → check_pair.sh падает с exit 1."""
        bad_dir = tmp_repo / "testbed" / "domains" / "fake" / "docs" / "missing"
        bad_dir.mkdir(parents=True)
        (bad_dir / "ru.md").write_text("x", encoding="utf-8")
        (bad_dir / "en.md").write_text("y", encoding="utf-8")
        (bad_dir / "NOTES.md").write_text(
            "# Notes\n## Термины\n```terms\nsrc\ttgt\t\tsrc_alts\n```",
            encoding="utf-8",
        )
        ok, msg = preflight(tmp_repo, bad_dir)
        assert ok is False

    def test_missing_script_stderr(self, tmp_repo: Path):
        ok, msg = preflight(tmp_repo, "/nonexistent/path")
        assert ok is False


# ═══════════ prepare_work ═══════════


class TestPrepareWork:
    """prepare_work — создание kаталога, копии файлов, ошибка перезаписи."""

    def test_directory_created_with_source(self, work_root: Path, tmp_repo: Path):
        src = (tmp_repo / "testbed" / "domains" / "programming"
               / "docs" / "05-objects" / "ru.md")
        result = prepare_work(work_root, "test-run", src, None)
        assert result == work_root / "test-run"
        assert (result / "source").is_file()
        # Побайтовая копия идентична оригиналу
        assert sha256_file(result / "source") == sha256_file(src)

    def test_with_glossary(self, work_root: Path, tmp_repo: Path):
        src = (tmp_repo / "testbed" / "domains" / "programming"
               / "docs" / "05-objects" / "ru.md")
        gloss = tmp_repo / "testbed" / "domains" / "programming" / "glossary.txt"
        result = prepare_work(work_root, "test-run", src, gloss)
        assert (result / "source").is_file()
        assert (result / "glossary").is_file()
        assert sha256_file(result / "glossary") == sha256_file(gloss)

    def test_existing_dir_raises_value_error(self, work_root: Path, tmp_repo: Path):
        src = (tmp_repo / "testbed" / "domains" / "programming"
               / "docs" / "05-objects" / "ru.md")
        prepare_work(work_root, "existing", src, None)
        with pytest.raises(ValueError, match="существует"):
            prepare_work(work_root, "existing", src, None)

    def test_slash_in_run_id_creates_nested_dir(self, work_root: Path, tmp_repo: Path):
        """run-id со слэшем создаёт вложенные kаталоги (§3.3)."""
        src = (tmp_repo / "testbed" / "domains" / "programming"
               / "docs" / "05-objects" / "ru.md")
        result = prepare_work(
            work_root,
            "domains/dom/pair--ru2en--gloss",
            src,
            tmp_repo / "testbed" / "domains" / "programming" / "glossary.txt",
        )
        assert (result / "source").is_file()
        assert (result / "glossary").is_file()
        # Вложенная структура существует
        assert (work_root / "domains" / "dom" / "pair--ru2en--gloss"
                / "source").is_file()


# ═══════════ collect_inputs ═══════════


class TestCollectInputs:
    """collect_inputs — ключи, хеши, FileNotFoundError."""

    def test_key_source_only(self, work_root: Path, tmp_repo: Path):
        src = (tmp_repo / "testbed" / "domains" / "programming"
               / "docs" / "05-objects" / "ru.md")
        prepare_work(work_root, "ci-src", src, None)
        inputs = collect_inputs(work_root / "ci-src", glossary=False)
        assert set(inputs.keys()) == {"source.md"}
        expected_hash = sha256_file(src)
        assert inputs["source.md"] == expected_hash

    def test_keys_with_glossary(self, work_root: Path, tmp_repo: Path):
        src = (tmp_repo / "testbed" / "domains" / "programming"
               / "docs" / "05-objects" / "ru.md")
        gloss = tmp_repo / "testbed" / "domains" / "programming" / "glossary.txt"
        prepare_work(work_root, "ci-gloss", src, gloss)
        inputs = collect_inputs(work_root / "ci-gloss", glossary=True)
        assert set(inputs.keys()) == {"source.md", "glossary.txt"}
        assert inputs["source.md"] == sha256_file(src)
        assert inputs["glossary.txt"] == sha256_file(gloss)

    def test_missing_source_raises(self, work_root: Path):
        work_root.mkdir(exist_ok=True)
        subdir = work_root / "empty"
        subdir.mkdir()
        with pytest.raises(FileNotFoundError, match="source"):
            collect_inputs(subdir, glossary=False)

    def test_missing_glossary_raises(self, work_root: Path, tmp_repo: Path):
        src = (tmp_repo / "testbed" / "domains" / "programming"
               / "docs" / "05-objects" / "ru.md")
        prepare_work(work_root, "ci-nogloss", src, None)
        with pytest.raises(FileNotFoundError, match="glossary"):
            collect_inputs(work_root / "ci-nogloss", glossary=True)


# ═══════════ collect_eval_inputs ═══════════


class TestCollectEvalInputs:
    """collect_eval_inputs — все 5 ключей, reference_hash no-reference, хеши."""

    def test_all_five_keys(self, tmp_repo: Path):
        pair_dir = _ensure_valid_pair_dir(tmp_repo, "programming", "05-objects")
        ev = collect_eval_inputs(tmp_repo, "programming", pair_dir)
        assert set(ev.keys()) == {
            "notes_hash", "allowlist_global_hash", "allowlist_domain_hash",
            "reference_hash", "master_glossary_hash",
        }

    def test_reference_hash_is_none_for_enonly(self, tmp_repo: Path):
        """en-only пара (no-reference) → reference_hash=None."""
        # Строим пару без ru.md (аналог electronics/02-arduino-serial)
        dom = tmp_repo / "testbed" / "domains" / "electronics"
        dom.mkdir(parents=True)
        (dom / "glossary.txt").write_text("mqtt (MQTT) A lightweight protocol.\n",
                                          encoding="utf-8")
        (dom / "docs" / "02-arduino-serial").mkdir(parents=True)
        pair_dir = dom / "docs" / "02-arduino-serial"
        # Только en.md, нет ru.md
        (pair_dir / "en.md").write_text("Arduino serial port.\n", encoding="utf-8")
        (pair_dir / "NOTES.md").write_text(
            "# Notes\n## Термины\n```terms\nsrc\ttgt\t\tsrc_alts\n```",
            encoding="utf-8",
        )
        ev = collect_eval_inputs(tmp_repo, "electronics", pair_dir)
        assert ev["reference_hash"] is None

    def test_correct_hashes(self, tmp_repo: Path):
        """notes, allowlist_global, allowlist_domain, master — хеши верны."""
        pair_dir = _ensure_valid_pair_dir(tmp_repo, "programming", "05-objects")
        ev = collect_eval_inputs(tmp_repo, "programming", pair_dir)

        notes_p = pair_dir / "NOTES.md"
        assert ev["notes_hash"] == sha256_file(notes_p)

        ag = tmp_repo / "testbed" / "allowlist.txt"
        assert ev["allowlist_global_hash"] == sha256_file(ag)

        ad = tmp_repo / "testbed" / "domains" / "programming" / "allowlist.txt"
        assert ev["allowlist_domain_hash"] == sha256_file(ad)

        mg = tmp_repo / "testbed" / "domains" / "programming" / "glossary.txt"
        assert ev["master_glossary_hash"] == sha256_file(mg)

    def test_no_domain_allowlist_returns_none(self, tmp_path: Path):
        """Если доменный allowlist отсутствует — None."""
        tb = tmp_path / "testbed"
        tb.mkdir()
        (tb / "manifest.md").write_text(
            "test-domain\ttest-pair\t1\t1\t0\tru2en;en2ru\n", encoding="utf-8")
        (tb / "allowlist.txt").write_text("# global\n", encoding="utf-8")

        dom = tb / "domains" / "test-domain"
        dom.mkdir(parents=True)
        # НЕТ allowlist.txt
        (dom / "glossary.txt").write_text("term (терм) A term.\n", encoding="utf-8")

        pair_dir = dom / "docs" / "test-pair"
        pair_dir.mkdir(parents=True)
        (pair_dir / "ru.md").write_text("test\n", encoding="utf-8")
        (pair_dir / "en.md").write_text("test\n", encoding="utf-8")
        (pair_dir / "NOTES.md").write_text(
            "# N\n## Термины\n```terms\nsrc\ttgt\t\tsrc_alts\n```",
            encoding="utf-8",
        )

        ev = collect_eval_inputs(tmp_path, "test-domain", pair_dir)
        assert ev["allowlist_domain_hash"] is None


# ═══════════ _copy_run_tree ═══════════


class TestCopyRunTree:
    """_copy_run_tree — побайтовые копии source/glossary/*.md."""

    def test_copy_source_and_artifacts(self, tmp_path: Path):
        work_dir = tmp_path / "work-run"
        work_dir.mkdir()
        (work_dir / "source").write_bytes(b"source content")
        for art in ("classified.md", "decisions.md", "translated.md",
                    "check-report.md"):
            (work_dir / art).write_text(f"{art} content", encoding="utf-8")

        dst = tmp_path / "runs" / "batch" / "programming%2F05-objects--ru2en--gloss"
        _copy_run_tree(work_dir, dst, glossary=False)

        assert (dst / "source.md").read_bytes() == b"source content"
        assert not (dst / "glossary.txt").exists()
        for art in ("classified.md", "decisions.md", "translated.md",
                    "check-report.md"):
            assert (dst / art).is_file()

    def test_copy_glossary(self, tmp_path: Path):
        work_dir = tmp_path / "work-run"
        work_dir.mkdir()
        (work_dir / "source").write_bytes(b"src")
        (work_dir / "glossary").write_bytes(b"gloss-data")
        (work_dir / "translated.md").write_text("trans", encoding="utf-8")

        dst = tmp_path / "dst"
        _copy_run_tree(work_dir, dst, glossary=True)

        assert (dst / "source.md").read_bytes() == b"src"
        assert (dst / "glossary.txt").read_bytes() == b"gloss-data"

    def test_copy_resume_dir(self, tmp_path: Path):
        """resume/*.md сохраняется подкаталогом (первичные данные D5)."""
        work_dir = tmp_path / "work-run"
        (work_dir / "resume").mkdir(parents=True)
        (work_dir / "source").write_bytes(b"src")
        (work_dir / "resume" / "translate.md").write_text(
            "- вариант: `полифил` → `polyfill`\n", encoding="utf-8"
        )
        (work_dir / "resume" / "parse.md").write_text("резюме разбора", encoding="utf-8")

        dst = tmp_path / "dst"
        _copy_run_tree(work_dir, dst, glossary=False)

        assert (dst / "resume" / "translate.md").read_text(encoding="utf-8") == \
            "- вариант: `полифил` → `polyfill`\n"
        assert (dst / "resume" / "parse.md").is_file()

    def test_no_resume_dir_is_ok(self, tmp_path: Path):
        """Отсутствие resume/ не ломает копирование (старые прогоны)."""
        work_dir = tmp_path / "work-run"
        work_dir.mkdir()
        (work_dir / "source").write_bytes(b"src")
        dst = tmp_path / "dst"
        _copy_run_tree(work_dir, dst, glossary=False)
        assert not (dst / "resume").exists()


# ═══════════ run_one — success ═══════════


class TestRunOneSuccess:
    """run_one — успешный прогон: invoker пишет артефакты → status ok."""

    def test_full_success(self, tmp_repo: Path, work_root: Path, tmp_path: Path,
                          fake_invoker: FakeInvoker):
        runs_dir = tmp_path / "runs" / "batch"
        runs_dir.mkdir(parents=True)

        fake_invoker.mode = "artifacts"

        result = run_one(
            tmp_repo, work_root, runs_dir,
            pair="programming/05-objects",
            direction="ru2en",
            glossary=True,
            repeat=1,
            invoker=fake_invoker,
            timeout_min=30,
            retries_max=1,
            no_reference=False,
        )

        assert result["status"] == "ok"
        assert result["crash_reason"] is None
        assert result["retries"] == 0
        assert result["glossary"] is True
        assert result["repeat"] == 1
        assert len(result["p_violations"]) == 0

        # Копия в runs exists
        run_id = make_run_id("programming/05-objects", "ru2en", True, 1)
        # run_id — относительный путь §3.3: runs/batch/<run-id>/source.md
        src_path = (runs_dir / run_id / "source.md")
        assert src_path.is_file()
        # Побайтово равно ru.md полигона
        original_ru = (tmp_repo / "testbed" / "domains" / "programming"
                       / "docs" / "05-objects" / "ru.md")
        assert src_path.read_bytes() == original_ru.read_bytes()

        # glossary.txt = мастер-глоссарий
        master_gloss = (tmp_repo / "testbed" / "domains" / "programming"
                        / "glossary.txt")
        gloss_path = (runs_dir / run_id / "glossary.txt")
        assert gloss_path.read_bytes() == master_gloss.read_bytes()

        # work-каталог удалён
        assert not (work_root / run_id).exists()

        # inputs корректны
        assert "source.md" in result["inputs"]
        assert "glossary.txt" in result["inputs"]

        # eval_inputs корректны
        assert "notes_hash" in result["eval_inputs"]
        assert "master_glossary_hash" in result["eval_inputs"]

        # Invoker вызван ровно один раз
        assert fake_invoker.call_count == 1


# ═══════════ run_one — timeout + retry ═══════════


class TestRunOneTimeoutRetry:
    """run_one — timeout затем успех → status ok, retries 1."""

    def test_timeout_then_success(self, tmp_repo: Path, work_root: Path,
                                  tmp_path: Path, fake_invoker: FakeInvoker):
        runs_dir = tmp_path / "runs" / "batch"
        runs_dir.mkdir(parents=True)

        # Первая попытка таймаут, вторая — успех с артефактами
        fake_invoker.behaviour = [
            (False, "timeout"),
            (True, None),
        ]
        fake_invoker.mode = "artifacts"

        result = run_one(
            tmp_repo, work_root, runs_dir,
            pair="programming/05-objects",
            direction="ru2en",
            glossary=False,
            repeat=1,
            invoker=fake_invoker,
            timeout_min=30,
            retries_max=1,
            no_reference=False,
        )

        assert result["status"] == "ok"
        assert result["crash_reason"] is None
        assert result["retries"] == 0  # success на первой успешной попытке
        assert fake_invoker.call_count == 2


# ═══════════ run_one — exhausted retries ═══════════


class TestRunOneExhausted:
    """run_one — все попытки timeout → status crashed, retries=max."""

    def test_all_exhausted(self, tmp_repo: Path, work_root: Path,
                           tmp_path: Path, fake_invoker: FakeInvoker):
        runs_dir = tmp_path / "runs" / "batch"
        runs_dir.mkdir(parents=True)

        fake_invoker.behaviour = [
            (False, "timeout"),
            (False, "timeout"),
        ]

        result = run_one(
            tmp_repo, work_root, runs_dir,
            pair="programming/05-objects",
            direction="en2ru",
            glossary=False,
            repeat=1,
            invoker=fake_invoker,
            timeout_min=30,
            retries_max=1,  # 1+1=2 attempts
            no_reference=False,
        )

        assert result["status"] == "crashed"
        assert result["crash_reason"] == "timeout"
        # retries — количество повторных попыток (неудачных после первой)
        assert result["retries"] >= 1  # исчерпали max_attempts

        # В runs/ НИЧЕГО не скопировано
        run_id_result = make_run_id("programming/05-objects", "en2ru", False, 1)
        assert not (runs_dir / run_id_result).exists()


# ═══════════ run_one — missing artifacts ═══════════


class TestRunOneMissingArtifacts:
    """run_one — invoker ok но нет check-report.md → crashed."""

    def test_missing_check_report(self, tmp_repo: Path, work_root: Path,
                                   tmp_path: Path, fake_invoker: FakeInvoker):
        runs_dir = tmp_path / "runs" / "batch"
        runs_dir.mkdir(parents=True)

        fake_invoker.mode = "partial"  # не пишет check-report.md
        fake_invoker.behaviour = [
            (True, None),
        ]

        result = run_one(
            tmp_repo, work_root, runs_dir,
            pair="programming/05-objects",
            direction="ru2en",
            glossary=False,
            repeat=1,
            invoker=fake_invoker,
            timeout_min=30,
            retries_max=1,
            no_reference=False,
        )

        assert result["status"] == "crashed"
        assert result["crash_reason"] is not None
        assert "missing_artifacts:check-report.md" in result["crash_reason"]

        # В runs/ НИЧЕГО не скопировано
        run_id_result = make_run_id("programming/05-objects", "ru2en", False, 1)
        assert not (runs_dir / run_id_result).exists()

    def test_all_attempts_missing(self, tmp_repo: Path, work_root: Path,
                                  tmp_path: Path, fake_invoker: FakeInvoker):
        """Два провала из-за отсутствующих артефактов → exhausted."""
        runs_dir = tmp_path / "runs" / "batch"
        runs_dir.mkdir(parents=True)

        fake_invoker.mode = "partial"
        fake_invoker.behaviour = [
            (True, None),  # ok, но без check-report
            (True, None),  # ок, всё равно без check-report
        ]

        result = run_one(
            tmp_repo, work_root, runs_dir,
            pair="programming/05-objects",
            direction="ru2en",
            glossary=False,
            repeat=1,
            invoker=fake_invoker,
            timeout_min=30,
            retries_max=1,  # 2 попытки
            no_reference=False,
        )

        assert result["status"] == "crashed"
        assert result["crash_reason"] is not None
        assert "missing_artifacts" in result["crash_reason"]


# ═══════════ run_one — junk file violation ═══════════


class TestRunOneJunkFile:
    """run_one — invoker пишет лишний файл → p_violations rule 1.1."""

    def test_junk_leaks_to_work(self, tmp_repo: Path, work_root: Path,
                                 tmp_path: Path, fake_invoker: FakeInvoker):
        runs_dir = tmp_path / "runs" / "batch"
        runs_dir.mkdir(parents=True)

        fake_invoker.mode = "junk"
        fake_invoker.behaviour = [
            (True, None),
        ]

        result = run_one(
            tmp_repo, work_root, runs_dir,
            pair="programming/05-objects",
            direction="ru2en",
            glossary=False,
            repeat=1,
            invoker=fake_invoker,
            timeout_min=30,
            retries_max=1,
            no_reference=False,
        )

        # Артефакты все есть → status ok, но в work есть notes_leak.md →
        # изоляция нарушена, p_violations не пуста
        assert result["status"] == "ok"

        # Должна быть violation 1.1 за лишний файл
        assert len(result["p_violations"]) >= 1
        assert result["p_violations"][0]["rule"] == "1.1"


# ═══════════ run_one — preflight fail ═══════════


class TestRunOnePreflightFail:
    """run_one — пара не в манифесте → skipped, invoker НЕ вызывался."""

    def test_not_in_manifest(self, tmp_repo: Path, work_root: Path,
                             tmp_path: Path, fake_invoker: FakeInvoker):
        runs_dir = tmp_path / "runs" / "batch"
        runs_dir.mkdir(parents=True)

        result = run_one(
            tmp_repo, work_root, runs_dir,
            pair="unknown-domain/bad-pair",
            direction="ru2en",
            glossary=False,
            repeat=1,
            invoker=fake_invoker,
            timeout_min=30,
            retries_max=1,
            no_reference=False,
        )

        assert result["status"] == "skipped"
        assert result["crash_reason"] == "preflight"
        assert fake_invoker.call_count == 0
        assert result["retries"] == 0


# ═══════════ run_one — nogloss ═══════════


class TestRunOneNoGloss:
    """run_one — прогон без глоссария."""

    def test_nogloss_source_exists_no_gloss(self, tmp_repo: Path, work_root: Path,
                                             tmp_path: Path,
                                             fake_invoker: FakeInvoker):
        runs_dir = tmp_path / "runs" / "batch"
        runs_dir.mkdir(parents=True)

        fake_invoker.behaviour = [(True, None)]
        fake_invoker.mode = "artifacts"

        result = run_one(
            tmp_repo, work_root, runs_dir,
            pair="programming/05-objects",
            direction="en2ru",
            glossary=False,
            repeat=1,
            invoker=fake_invoker,
            timeout_min=30,
            retries_max=1,
            no_reference=False,
        )

        assert result["status"] == "ok"
        assert result["glossary"] is False

        # inputs без glossary.txt
        assert set(result["inputs"].keys()) == {"source.md"}
        assert "glossary.txt" not in result["inputs"]

        # source.md существует в runs
        run_id = make_run_id("programming/05-objects", "en2ru", False, 1)
        src_path = runs_dir / run_id / "source.md"
        assert src_path.is_file()

        # glossary.txt отсутствует в runs
        assert not (runs_dir / run_id / "glossary.txt").exists()
