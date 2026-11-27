"""Тесты для testbed/eval/meta.py — идентификация версии и meta.json §2."""

import hashlib
import json
import re
import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest

import meta  # noqa: E402 (локальный модуль)

# ---------------------------------------------------------------------------
# Хелперы
# ---------------------------------------------------------------------------

EVAL = Path(__file__).resolve().parent  # testbed/eval/
ROOT = EVAL.parent.parent               # корень репозитория


def _make_tree(tmp_path: Path, structure: dict[str, str]) -> Path:
    """Создать дерево файлов из {относительный_путь: содержимое}."""
    for rel, content in structure.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    return tmp_path


def _git_init(tmp_path: Path) -> None:
    """Инициализировать git-репозиторий и сделать первый коммит."""
    subprocess.run(["git", "init"], cwd=str(tmp_path), check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "qa@test.dev"], cwd=str(tmp_path), check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "QA Bot"], cwd=str(tmp_path), check=True, capture_output=True)
    subprocess.run(["git", "add", "."], cwd=str(tmp_path), check=True, capture_output=True)
    subprocess.run(["git", "commit", "-m", "initial"], cwd=str(tmp_path), check=True, capture_output=True)


_GIT_AVAILABLE = False
try:
    _GIT_AVAILABLE = subprocess.run(
        ["git", "--version"], capture_output=True, timeout=5
    ).returncode == 0
except Exception:
    pass


def _minimal_files(tmp_path: Path) -> None:
    """Минимальное дерево: manifest, check_pair.sh, judge_prompt.md, b_prompt.md, fake eval scripts."""
    _make_tree(tmp_path, {
        "testbed/manifest.md": "# manifest",
        "testbed/eval/check_pair.sh": "#!/bin/bash\necho ok",
        "testbed/eval/judge_prompt.md": "# judge prompt",
        "testbed/eval/b_prompt.md": "# b prompt",
        "testbed/eval/invariants.py": "pass",
        "testbed/eval/term_f1.py": "pass",
        "testbed/eval/prose_words.py": "pass",
        "testbed/eval/number_lines.py": "pass",
        "testbed/eval/resolve_citations.py": "pass",
        "testbed/eval/glossary_parse.py": "pass",
        "testbed/eval/parse_notes.py": "pass",
        "testbed/eval/metrics.py": "pass",
        "testbed/eval/judge.py": "pass",
        "testbed/eval/b_scorer.py": "pass",
    })


def _kw(repo_root: Path) -> dict:
    """Возвращает все аргументы для collect_meta кроме repo_root (ключ уже есть в kw).
    
    Используется с **kw для передачи в collect_meta; ключ repo_root нужно добавить явно.
    """
    return {
        "version": "v01-test",
        "batch_type": "smoke",
        "models": {"orchestrator": "gpt-4", "translate": "claude-3", "judge": "claude-3"},
        "decode": {"translate": {"temperature": 0, "seed": 42}, "judge": {"temperature": 0}},
        "b_scorer": "human",
        "judge_prompt_rev": "abc123",
        "date_utc": "2026-11-26",
        "timeout_min": 30,
        "retries_max": 1,
    }


# ---------------------------------------------------------------------------
# sha256_file
# ---------------------------------------------------------------------------

class TestSha256File:
    def test_empty_bytes(self, tmp_path):
        f = tmp_path / "empty.bin"
        f.write_bytes(b"")
        expected = hashlib.sha256(b"").hexdigest()
        assert meta.sha256_file(f) == expected

    def test_single_byte(self, tmp_path):
        f = tmp_path / "a.bin"
        f.write_bytes(b"a")
        expected = hashlib.sha256(b"a").hexdigest()
        assert meta.sha256_file(f) == expected

    def test_known_multi_byte(self, tmp_path):
        data = b"Hello, World!\n" * 100
        f = tmp_path / "data.bin"
        f.write_bytes(data)
        expected = hashlib.sha256(data).hexdigest()
        assert meta.sha256_file(f) == expected

    def test_with_str_argument(self, tmp_path):
        f = tmp_path / "x.txt"
        f.write_bytes(b"binary\x00\x01\x02")
        expected = hashlib.sha256(b"binary\x00\x01\x02").hexdigest()
        assert meta.sha256_file(str(f)) == expected


# ---------------------------------------------------------------------------
# sha256_text
# ---------------------------------------------------------------------------

class TestSha256Text:
    def test_ascii(self):
        assert meta.sha256_text("hello") == hashlib.sha256(
            "hello".encode("utf-8")
        ).hexdigest()

    def test_unicode(self):
        text = "Привет мир \U0001f30d"
        expected = hashlib.sha256(text.encode("utf-8")).hexdigest()
        assert meta.sha256_text(text) == expected

    def test_newlines(self):
        text = "line1\nline2\r\nline3"
        expected = hashlib.sha256(text.encode("utf-8")).hexdigest()
        assert meta.sha256_text(text) == expected

    def test_empty_vs_space(self):
        assert meta.sha256_text("") != meta.sha256_text(" ")


# ---------------------------------------------------------------------------
# git_rev
# ---------------------------------------------------------------------------

class TestGitRev:
    @pytest.mark.skipif(not _GIT_AVAILABLE, reason="git не доступен")
    def test_clean_repo(self, tmp_path):
        _make_tree(tmp_path, {"README.md": "# hello"})
        _git_init(tmp_path)
        rev, dirty = meta.git_rev(tmp_path)
        assert dirty is False
        assert "-dirty" not in rev
        assert len(rev) >= 7
        assert all(c in "0123456789abcdef" for c in rev.lower())

    @pytest.mark.skipif(not _GIT_AVAILABLE, reason="git не доступен")
    def test_dirty_untracked(self, tmp_path):
        _make_tree(tmp_path, {"README.md": "# hello"})
        _git_init(tmp_path)
        (tmp_path / "untracked.txt").write_text("new", encoding="utf-8")
        rev, dirty = meta.git_rev(tmp_path)
        assert dirty is True
        # git_rev НЕ добавляет суффикс -dirty, это делает collect_meta.
        base = rev.replace("-dirty", "")
        assert len(base) >= 7
        assert all(c in "0123456789abcdef" for c in base.lower())

    @pytest.mark.skipif(not _GIT_AVAILABLE, reason="git не доступен")
    def test_not_a_repo(self, tmp_path):
        _make_tree(tmp_path, {"readme.txt": "no git"})
        rev, dirty = meta.git_rev(tmp_path)
        assert rev == "unknown"
        assert dirty is False

    def test_not_a_repo_mocked(self):
        with patch("subprocess.run") as mock_run:
            err_res = subprocess.CalledProcessError(1, ["git", "rev-parse", "HEAD"])
            mock_run.side_effect = err_res
            rev, dirty = meta.git_rev("/nonexistent/path")
            assert rev == "unknown"
            assert dirty is False


# ---------------------------------------------------------------------------
# pipeline_hashes
# ---------------------------------------------------------------------------

class TestPipelineHashes:
    def test_basic_structure(self, tmp_path):
        structure = {
            ".agents/agents/a.md": "# a",
            ".agents/skills/translate-document/SKILL.md": "# skill",
            ".agents/skills/translate-document/references/x.md": "# ref",
        }
        _make_tree(tmp_path, structure)
        result = meta.pipeline_hashes(tmp_path)
        assert len(result) == 3

        keys = list(result.keys())
        assert ".agents/agents/a.md" in keys
        assert ".agents/skills/translate-document/SKILL.md" in keys
        assert ".agents/skills/translate-document/references/x.md" in keys
        assert keys == sorted(keys)

        for k, h in result.items():
            fp = tmp_path / k
            assert h == meta.sha256_file(fp)

    def test_only_agents(self, tmp_path):
        _make_tree(tmp_path, {".agents/agents/x.md": "content"})
        result = meta.pipeline_hashes(tmp_path)
        assert len(result) == 1
        assert result[".agents/agents/x.md"] == meta.sha256_text("content")

    def test_empty_no_dirs(self, tmp_path):
        result = meta.pipeline_hashes(tmp_path)
        assert result == {}

    def test_nested_skills(self, tmp_path):
        structure = {
            ".agents/skills/translate-document/deep/nested/file.md": "nested",
            ".agents/skills/translate-document/root.md": "root",
        }
        _make_tree(tmp_path, structure)
        result = meta.pipeline_hashes(tmp_path)
        assert len(result) == 2
        assert ".agents/skills/translate-document/deep/nested/file.md" in result
        assert ".agents/skills/translate-document/root.md" in result


# ---------------------------------------------------------------------------
# eval_script_hashes
# ---------------------------------------------------------------------------

class TestEvalScriptHashes:
    def test_all_scripts_present(self):
        """Все 10 оценочных скриптов существуют в реальном репозитории."""
        result = meta.eval_script_hashes(ROOT)
        names = [
            "testbed/eval/invariants.py",
            "testbed/eval/term_f1.py",
            "testbed/eval/prose_words.py",
            "testbed/eval/number_lines.py",
            "testbed/eval/resolve_citations.py",
            "testbed/eval/glossary_parse.py",
            "testbed/eval/parse_notes.py",
            "testbed/eval/metrics.py",
            "testbed/eval/judge.py",
            "testbed/eval/b_scorer.py",
        ]
        for name in names:
            assert name in result, f"{name} отсутствует в результатах"

    def test_lemmatizer_key_exists(self):
        result = meta.eval_script_hashes(ROOT)
        assert "lemmatizer" in result

    def test_lemmatizer_is_pymorphy3_version(self):
        import importlib.metadata
        try:
            pymorphy_ver = importlib.metadata.version("pymorphy3")
        except importlib.metadata.PackageNotFoundError:
            pymorphy_ver = "unknown"
        result = meta.eval_script_hashes(ROOT)
        assert result["lemmatizer"] == pymorphy_ver

    def test_sort_order(self):
        result = meta.eval_script_hashes(ROOT)
        keys = list(result.keys())
        assert keys == sorted(keys), "Ключи eval_script_hashes не отсортированы"


# ---------------------------------------------------------------------------
# collect_meta — валидация входных параметров
# ---------------------------------------------------------------------------

class TestCollectMetaValidation:
    def test_bad_version_Bad_Name(self, tmp_path):
        _minimal_files(tmp_path)
        with pytest.raises(ValueError, match=r"[Нн]едопустим"):
            meta.collect_meta(tmp_path, version="Bad_Name", batch_type="smoke",
                              models={}, decode={}, b_scorer="human",
                              judge_prompt_rev="r")

    def test_bad_version_double_dash(self, tmp_path):
        _minimal_files(tmp_path)
        with pytest.raises(ValueError):
            meta.collect_meta(tmp_path, version="a--b", batch_type="smoke",
                              models={}, decode={}, b_scorer="human",
                              judge_prompt_rev="r")

    def test_bad_version_empty(self, tmp_path):
        _minimal_files(tmp_path)
        with pytest.raises(ValueError):
            meta.collect_meta(tmp_path, version="", batch_type="smoke",
                              models={}, decode={}, b_scorer="human",
                              judge_prompt_rev="r")

    def test_valid_simple_version(self, tmp_path):
        _minimal_files(tmp_path)
        result = meta.collect_meta(tmp_path, version="v01-test", batch_type="smoke",
                                   models={}, decode={}, b_scorer="human",
                                   judge_prompt_rev="r")
        assert result["version"] == "v01-test"

    def test_batch_type_invalid_quick(self, tmp_path):
        _minimal_files(tmp_path)
        with pytest.raises(ValueError):
            meta.collect_meta(tmp_path, version="v01-test", batch_type="quick",
                              models={}, decode={}, b_scorer="human",
                              judge_prompt_rev="r")

    def test_batch_type_all_valid(self, tmp_path):
        _minimal_files(tmp_path)
        for bt in ("smoke", "full", "targeted"):
            res = meta.collect_meta(tmp_path, version="v01-test", batch_type=bt,
                                    models={}, decode={}, b_scorer="human",
                                    judge_prompt_rev="r")
            assert res["batch_type"] == bt


# ---------------------------------------------------------------------------
# collect_meta — проверка структуры и значений
# ---------------------------------------------------------------------------

class TestCollectMetaStructure:
    _EXPECTED_KEYS_ORDERED = [
        "version", "rev", "pipeline_hashes", "manifest_hash",
        "preflight_script_hash", "models", "decode",
        "judge_prompt_rev", "judge_prompt_hash", "b_prompt_hash",
        "eval_scripts", "gold_judgements_hash", "spec_version",
        "date", "batch_type", "timeout_min", "retries_max",
        "b_scorer", "batch_valid", "batch_invalid_reasons", "runs",
    ]

    def _build_meta_args(self, root: Path, **overrides) -> dict:
        """Базовые аргументы + оверрайды для collect_meta."""
        args = {
            "repo_root": root,
            "version": "v01-test",
            "batch_type": "smoke",
            "models": {"orchestrator": "mod-1", "translate": "mod-2", "judge": "mod-3"},
            "decode": {"translate": {"temperature": 0, "seed": 1}, "judge": {"temperature": 0}},
            "b_scorer": "human",
            "judge_prompt_rev": "rrr111",
            "date_utc": "2026-11-26",
            "timeout_min": 30,
            "retries_max": 1,
        }
        args.update(overrides)
        return args

    def test_all_keys_present_and_ordered(self, tmp_path):
        _minimal_files(tmp_path)
        m = meta.collect_meta(**self._build_meta_args(tmp_path))
        keys = list(m.keys())
        assert keys == self._EXPECTED_KEYS_ORDERED

    def test_spec_version(self, tmp_path):
        _minimal_files(tmp_path)
        m = meta.collect_meta(**self._build_meta_args(tmp_path))
        assert m["spec_version"] == "1.4"

    def test_b_prompt_hash_none_for_human(self, tmp_path):
        _minimal_files(tmp_path)
        m = meta.collect_meta(**self._build_meta_args(tmp_path, b_scorer="human"))
        assert m["b_prompt_hash"] is None

    def test_b_prompt_hash_sha_for_llm(self, tmp_path):
        _minimal_files(tmp_path)
        m = meta.collect_meta(**self._build_meta_args(tmp_path, b_scorer="llm:x@1"))
        # При b_scorer.startswith("llm") бросается FileNotFoundError на отсутствие b_prompt.md
        # (мы его создали в _minimal_files), значит хеш должен быть строкой hex.
        assert m["b_prompt_hash"] is not None
        assert len(m["b_prompt_hash"]) == 64

    def test_date_default(self, tmp_path):
        _minimal_files(tmp_path)
        m = meta.collect_meta(**self._build_meta_args(tmp_path, date_utc=None))
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", m["date"]), \
            f"Дата '{m['date']}' не совпадает с форматом YYYY-MM-DD"

    def test_gold_judgements_optional_missing(self, tmp_path):
        _minimal_files(tmp_path)
        m = meta.collect_meta(**self._build_meta_args(tmp_path))
        assert m["gold_judgements_hash"] is None

    def test_gold_judgements_present(self, tmp_path):
        _make_tree(tmp_path, {
            "testbed/manifest.md": "m", "testbed/eval/check_pair.sh": "c",
            "testbed/eval/judge_prompt.md": "j", "testbed/eval/b_prompt.md": "b",
            "testbed/eval/invariants.py": "p", "testbed/eval/term_f1.py": "p",
            "testbed/eval/prose_words.py": "p", "testbed/eval/number_lines.py": "p",
            "testbed/eval/resolve_citations.py": "p", "testbed/eval/glossary_parse.py": "p",
            "testbed/eval/parse_notes.py": "p", "testbed/eval/metrics.py": "p",
            "testbed/eval/judge.py": "p", "testbed/eval/b_scorer.py": "p",
            "testbed/gold_judgements.md": "gold content here",
        })
        m = meta.collect_meta(**self._build_meta_args(tmp_path))
        assert m["gold_judgements_hash"] is not None
        assert m["gold_judgements_hash"] == meta.sha256_text("gold content here")

    def test_timeout_retries_defaults(self, tmp_path):
        _minimal_files(tmp_path)
        m = meta.collect_meta(**self._build_meta_args(tmp_path, timeout_min=60, retries_max=3))
        assert m["timeout_min"] == 60
        assert m["retries_max"] == 3

    def test_git_rev_includes_dirty_suffix(self, tmp_path):
        _minimal_files(tmp_path)
        if _GIT_AVAILABLE:
            _git_init(tmp_path)
            (tmp_path / "dirty_note.txt").write_text("dirty", encoding="utf-8")
            m = meta.collect_meta(**self._build_meta_args(tmp_path))
            assert m["rev"].endswith("-dirty")
            base_rev = m["rev"][:-6]
            assert len(base_rev) >= 7

    def test_models_decode_passed_through(self, tmp_path):
        _minimal_files(tmp_path)
        models_in = {"orchestrator": "orch-1", "translate": "tr-2", "judge": "jud-3"}
        decode_in = {"translate": {"temperature": 0.1, "seed": 123}, "judge": {"temperature": 0}}
        m = meta.collect_meta(
            **self._build_meta_args(tmp_path, models=models_in, decode=decode_in),
        )
        assert m["models"] == models_in
        assert m["decode"] == decode_in

    def test_batch_valid_and_runs_initial(self, tmp_path):
        _minimal_files(tmp_path)
        m = meta.collect_meta(**self._build_meta_args(tmp_path))
        assert m["batch_valid"] is None
        assert m["batch_invalid_reasons"] == []
        assert m["runs"] == []


# ---------------------------------------------------------------------------
# write_meta
# ---------------------------------------------------------------------------

class TestWriteMeta:
    def _sample_meta(self) -> dict:
        return {
            "version": "v10",
            "rev": "abc123",
            "pipeline_hashes": {"a/b": "hash1"},
            "manifest_hash": "mhash",
            "preflight_script_hash": "phash",
            "models": {"orchestrator": "mod"},
            "decode": {},
            "judge_prompt_rev": "r1",
            "judge_prompt_hash": "jhash",
            "b_prompt_hash": None,
            "eval_scripts": {"invariants.py": "shasum"},
            "gold_judgements_hash": None,
            "spec_version": "1.3",
            "date": "2026-11-26",
            "batch_type": "smoke",
            "timeout_min": 30,
            "retries_max": 1,
            "b_scorer": "human",
            "batch_valid": None,
            "batch_invalid_reasons": [],
            "runs": [],
        }

    def test_file_created(self, tmp_path):
        bd = tmp_path / "batch1"
        out = meta.write_meta(bd, self._sample_meta())
        assert out == bd / "meta.json"
        assert out.exists()

    def test_json_loadable(self, tmp_path):
        bd = tmp_path / "batch2"
        sample = self._sample_meta()
        meta.write_meta(bd, sample)
        with open(bd / "meta.json", encoding="utf-8") as f:
            loaded = json.load(f)
        assert loaded["version"] == sample["version"]
        assert loaded["spec_version"] == "1.3"
        assert loaded["runs"] == []

    def test_keys_order_preserved(self, tmp_path):
        bd = tmp_path / "batch3"
        sample = self._sample_meta()
        meta.write_meta(bd, sample)
        # Проще всего: загрузить JSON и убедиться что top-level ключи совпадают по порядку.
        with open(bd / "meta.json", encoding="utf-8") as f:
            restored = json.load(f, object_pairs_hook=lambda pairs: pairs)
        # restored — список кортежей (key, value) в порядке появления.
        found_top_keys = [k for k, v in restored]
        expected_top_keys = list(sample.keys())
        assert found_top_keys == expected_top_keys, (
            f"Порядок key order:\n  found:    {found_top_keys}\n  expected: {expected_top_keys}"
        )

    def test_ensure_ascii_false(self, tmp_path):
        r"""Кириллица должна быть в файле как UTF-8 символы, а не \uXXXX-последовательности."""
        bd = tmp_path / "batch4"
        sample = self._sample_meta()
        sample["note"] = "Привет мир"
        meta.write_meta(bd, sample)
        text = (bd / "meta.json").read_text(encoding="utf-8")
        # При ensure_ascii=False кириллические буквы идут как байты UTF-8.
        assert "Привет" in text, (
            f"Кириллица экранирована? Фрагмент файла: {text[:200]}"
        )

    def test_nested_dicts_indentation(self, tmp_path):
        bd = tmp_path / "batch5"
        sample = self._sample_meta()
        sample["models"] = {"main": {"deep": {"level": 1}}}
        out = meta.write_meta(bd, sample)
        text = out.read_text(encoding="utf-8")
        assert "  " in text


# ---------------------------------------------------------------------------
# Integration: collect_meta + write_meta round-trip
# ---------------------------------------------------------------------------

class TestRoundTrip:
    def test_roundtrip_happy(self, tmp_path):
        _minimal_files(tmp_path)
        meta_dict = meta.collect_meta(
            tmp_path,
            version="v20-integration",
            batch_type="full",
            models={"orchestrator": "o1", "translate": "t1", "judge": "j1"},
            decode={"translate": {"temperature": 0, "seed": 99}, "judge": {"temperature": 0}},
            b_scorer="llm:grok-2@beta",
            judge_prompt_rev="rev-abc",
            date_utc="2026-01-15",
            timeout_min=45,
            retries_max=2,
        )
        bd = tmp_path / "run123"
        written_path = meta.write_meta(bd, meta_dict)

        with open(written_path, encoding="utf-8") as f:
            restored = json.load(f)

        assert restored["version"] == "v20-integration"
        assert restored["batch_type"] == "full"
        assert restored["spec_version"] == "1.4"
        assert restored["models"]["orchestrator"] == "o1"
        assert restored["timeout_min"] == 45
        assert restored["retries_max"] == 2
        assert restored["b_scorer"] == "llm:grok-2@beta"


# ---------------------------------------------------------------------------
# Edge cases: required files missing → FileNotFoundError
# ---------------------------------------------------------------------------

class TestCollectMetaMissingFiles:
    def _empty_tree(self, tmp_path: Path) -> None:
        _make_tree(tmp_path, {})

    def test_manifest_missing(self, tmp_path):
        self._empty_tree(tmp_path)
        with pytest.raises(FileNotFoundError, match="[Mm]anifest"):
            meta.collect_meta(tmp_path, version="v1", batch_type="smoke",
                              models={}, decode={}, b_scorer="human",
                              judge_prompt_rev="r")

    def test_check_pair_missing(self, tmp_path):
        self._empty_tree(tmp_path)
        _make_tree(tmp_path, {"testbed/manifest.md": "m"})
        with pytest.raises(FileNotFoundError, match="[Cc]heck|[Pp]reflight"):
            meta.collect_meta(tmp_path, version="v1", batch_type="smoke",
                              models={}, decode={}, b_scorer="human",
                              judge_prompt_rev="r")

    def test_judge_prompt_missing(self, tmp_path):
        self._empty_tree(tmp_path)
        _make_tree(tmp_path, {
            "testbed/manifest.md": "m",
            "testbed/eval/check_pair.sh": "bash",
        })
        with pytest.raises(FileNotFoundError, match="[Jj]udge.*prompt"):
            meta.collect_meta(tmp_path, version="v1", batch_type="smoke",
                              models={}, decode={}, b_scorer="human",
                              judge_prompt_rev="r")
