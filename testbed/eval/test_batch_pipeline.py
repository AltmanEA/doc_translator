# -*- coding: utf-8 -*-
"""Тесты двухпроходного пайплайна batch_pipeline.py — функция run_batch.

Создаёт полигон в tmp-каталоге с полным набором smoke-пар, инжектирует
FakePipelineInvoker и FakeEvalInvoker, проверяет все шаги пайплайна §4.10.
"""

import json
import shutil as _shutil
from pathlib import Path

import pytest

from testbed.eval.batch_pipeline import run_batch


# ═══════════ фикстуры конвейера ═══════════


class FakePipelineInvoker:
    """Фальшивый Invoker конвейера translate-document."""

    def __init__(self):
        self.call_history: list[tuple[str, str, bool]] = []
        self.behaviour: list[tuple[bool, str | None]] = []
        self.mode: str = "ok"
        self.fallback_to_timeout: bool = False

    def run_pipeline(
        self, work_dir: Path, *, direction: str, glossary: bool, timeout_min: int
    ) -> tuple[bool, str | None]:
        wd = Path(work_dir) if isinstance(work_dir, str) else work_dir

        if self.behaviour:
            ok, reason = self.behaviour.pop(0)
        else:
            if self.fallback_to_timeout:
                return (False, "timeout")
            ok = (self.mode == "ok")
            reason = ("timeout" if not ok else None)

        if ok:
            self.call_history.append((str(wd), direction, glossary))
            (wd / "classified.md").write_text("## Classified\n", encoding="utf-8")
            renderings = "\n".join([
                "## Renderings",
                "- array (массив)",
                "- object (объект)",
            ])
            (wd / "decisions.md").write_text(renderings + "\n", encoding="utf-8")
            src_file = wd / "source"
            translated_content = "# Translated\nplaceholder text\n"
            if src_file.is_file():
                src_text = src_file.read_text(encoding="utf-8")
                if direction == "ru2en":
                    translated_content = _simple_translate(src_text, "ru2en")
                elif direction == "en2ru":
                    translated_content = _simple_translate(src_text, "en2ru")
            (wd / "translated.md").write_text(translated_content, encoding="utf-8")
            (wd / "check-report.md").write_text(
                "## Check Report\nall pass\n", encoding="utf-8"
            )
        return ok, reason


def _simple_translate(text: str, direction: str) -> str:
    if direction == "ru2en":
        return (text
                .replace("# ", "# [EN] ")
                .replace("Это ", "This ")
                .replace("текст ", "text ")
                .replace("документ ", "document ")
                .replace("термины ", "terms "))
    else:
        return (text
                .replace("# [EN] ", "# [RU] ")
                .replace("This ", "Это ")
                .replace("text ", "текст ")
                .replace("document ", "документ ")
                .replace("terms ", "термины "))


class FakeEvalInvoker:
    """Фальшивый EvalInvoker: судья, B-оценщик, C-оценщик — всё ОК."""

    def __init__(self):
        self.call_history: list[str] = []

    def run_judge(self, source_text: str, translated_text: str,
                  direction: str, terms_text: str) -> str:
        self.call_history.append("judge")
        return '{"errors": []}'

    def run_b(self, source_text: str, translated_text: str,
              reference_text: str, direction: str, terms_text: str) -> str:
        self.call_history.append("b_scorer")
        return '{"B1": 3, "B2": 3, "B3": 3, "B4": 3}'

    def run_c(self, source_text: str, translated_text: str,
              items_text: str) -> list[dict]:
        self.call_history.append("c_scorer")
        return [{"id": "NM-01", "pass": True}]


# ═══════════ фикстура полигона ═══════════


_TERMS_HEADER = "```terms\nsrc\ttgt\talts\tanti\tsrc_alts\n```\n"


def _fake_notices_md(pair_name: str) -> str:
    notes = (
        "# Notes\n"
        "## Термины\n"
        + _TERMS_HEADER
        + "## Что должен сохранить перевод\n"
        "```\n"
        + pair_name + "\n"
        "```\n"
        "## Трудные места\n"
        f"- id: NM-01 | ожидание: перевод | описание: check {pair_name}\n"
    )
    return notes


def _copy_real_eval_files(dest_tb: Path) -> None:
    src_dir = Path(__file__).resolve().parent
    dest_eval = dest_tb / "eval"
    dest_eval.mkdir(exist_ok=True)
    for name in ["judge_prompt.md", "b_prompt.md"]:
        src_f = src_dir / name
        if src_f.exists():
            _shutil.copy2(src_f, dest_eval / name)
    script = src_dir / "check_pair.sh"
    if script.exists():
        _shutil.copy2(script, dest_eval / "check_pair.sh")
        (dest_eval / "check_pair.sh").chmod(0o755)


def _ensure_agents_dir(tmp_path: Path) -> Path:
    agents = tmp_path / ".agents" / "agents"
    agents.mkdir(parents=True, exist_ok=True)
    skills = tmp_path / ".agents" / "skills" / "translate-document"
    skills.mkdir(parents=True, exist_ok=True)
    return tmp_path


def _build_smoke_polyon(base_tmp: Path) -> Path:
    """Строит tmp-репозиторий со всеми парами из SMOKE_MATRIX.

    Важно: каждая пара должна иметь направления, которые запрашивает
    SMOKE_MATRIX (нужно проверить plan_batch заранее).
    """
    repo_root = base_tmp / "polygon_repo"
    _ensure_agents_dir(repo_root)

    tb = repo_root / "testbed"
    tb.mkdir()

    # Smoke matrix пары — точно как в testbed.eval.batch.SMOKE_MATRIX
    # Нужно обеспечить оба направления для пар, где это требуется
    smoke_pairs_data = [
        # (domain, pair, ru, en, no_reference)
        ("programming", "05-objects", 1, 1, 0),       # ru2en, en2ru
        ("programming", "04-functions", 1, 1, 0),     # ru2en (в матрице только ru2en)
        ("ai-ml", "03-finetuning-training-loop", 0, 1, 1),  # en2ru (en-only)
        ("electronics", "09-mqtt-connect-internet", 1, 1, 0),  # ru2en (в матрице есть!)
        ("networks-security", "04-iptables-logging", 1, 1, 0),  # ru2en
        ("electronics", "02-arduino-serial", 0, 1, 1),    # en2ru (en-only)
        ("math-statistics", "13-r-viz-relationships", 1, 1, 0),  # ru2en
    ]

    manifest_lines: list[str] = []
    for domain, pair, ru, en, nr in smoke_pairs_data:
        avail = []
        if ru:
            avail.append("ru2en")
        if en:
            avail.append("en2ru")
        dirs = ";".join(avail) if avail else "ru2en"
        manifest_lines.append(f"{domain}\t{pair}\t{ru}\t{en}\t{nr}\t{dirs}")

    (tb / "manifest.md").write_text(
        "# Manifest\n" + "\n".join(manifest_lines) + "\n",
        encoding="utf-8",
    )

    # Global allowlist
    (tb / "allowlist.txt").write_text("# Global allowlist\n", encoding="utf-8")

    # Копируем real eval/*
    _copy_real_eval_files(tb)

    glossary_entries = {
        "programming": [
            "array\tмассив\t\t\t",
            "object\tобъект\t\t\t",
        ],
        "ai-ml": [
            "epoch\tэпоха\t\t\t",
            "batch\tбатч\t\t\t",
        ],
        "electronics": [
            "GPIO\tГПВ\t\t\t",
            "I2C\tI²C\t\t\t",
        ],
        "networks-security": [
            "firewall\tбрандмауэр\t\t\t",
            "rule\tправило\t\t\t",
        ],
        "math-statistics": [
            "distribution\tраспределение\t\t\t",
            "regression\tрегрессия\t\t\t",
        ],
    }

    for domain, pair, ru, en, nr in smoke_pairs_data:
        # ── Путь префлайта: testbed/domains/{domain}/docs/{pair} ──
        dom_path = tb / "domains" / domain
        dom_path.mkdir(parents=True, exist_ok=True)

        entries = glossary_entries.get(domain, [])
        (dom_path / "glossary.txt").write_text(
            "\n".join(entries) + "\n", encoding="utf-8"
        )

        docs_path = dom_path / "docs" / pair
        docs_path.mkdir(parents=True, exist_ok=True)

        if ru:
            (docs_path / "ru.md").write_text(
                f"# {pair} (RU)\n\nЭто документ по теме {pair}.\n"
                f"Текст содержит термины.\n",
                encoding="utf-8",
            )
        if en:
            (docs_path / "en.md").write_text(
                f"# {pair} (EN)\n\nThis is documentation about {pair}.\n"
                f"The text contains glossary terms.\n",
                encoding="utf-8",
            )
        (docs_path / "NOTES.md").write_text(
            _fake_notices_md(pair), encoding="utf-8"
        )

        # ── Эхо для evaluate_run: тест читает из testbed/{domain}/{pair}/ ──
        eval_dir = tb / domain / pair
        eval_dir.mkdir(parents=True, exist_ok=True)
        if ru:
            (eval_dir / "ru.md").write_text(
                f"# {pair} (RU)\n\nЭто документ по теме {pair}.\n"
                f"Текст содержит термины.\n",
                encoding="utf-8",
            )
        if en:
            (eval_dir / "en.md").write_text(
                f"# {pair} (EN)\n\nThis is documentation about {pair}.\n"
                f"The text contains glossary terms.\n",
                encoding="utf-8",
            )
        (eval_dir / "NOTES.md").write_text(
            _fake_notices_md(pair), encoding="utf-8"
        )

        # ── Эхо глоссария: evaluate_run ищет в testbed/{domain}/glossary.txt ──
        (tb / domain / "glossary.txt").write_text(
            "\n".join(entries) + "\n", encoding="utf-8"
        )

    return repo_root


@pytest.fixture()
def tmp_polygon(tmp_path: Path) -> Path:
    return _build_smoke_polyon(tmp_path)


@pytest.fixture()
def fake_pipeline_invoker():
    return FakePipelineInvoker()


@pytest.fixture()
def fake_eval_invoker():
    return FakeEvalInvoker()


# ═══════════ тест 1: smoke-полный ═══════════


class TestSmokeComplete:
    @pytest.fixture(autouse=True)
    def setup(self, tmp_polygon, tmp_path, fake_pipeline_invoker,
              fake_eval_invoker):
        self.tmp_path = tmp_path
        self.repo_root = tmp_polygon
        self.pipeline_invoker = fake_pipeline_invoker
        self.eval_invoker = fake_eval_invoker
        self.runs_root = tmp_path / "runs"
        self.runs_root.mkdir()
        self.work_root = tmp_path / "work"
        self.work_root.mkdir()

        self.result = run_batch(
            self.repo_root,
            self.runs_root,
            version="test-v1",
            batch_type="smoke",
            pipeline_invoker=self.pipeline_invoker,
            eval_invoker=self.eval_invoker,
            models={"orchestrator": "test", "translate": "test", "judge": "test"},
            decode={"translate": {"temperature": 0, "seed": 42},
                    "judge": {"temperature": 0}},
            date_utc="2026-01-15",
            timeout_min=30,
            retries_max=1,
            work_root=self.work_root,
        )

    def test_returns_correct_keys(self):
        assert set(self.result.keys()) >= {"batch_dir", "meta", "summary"}

    def test_batch_dir_structure(self):
        bd = Path(self.result["batch_dir"])
        expected = self.runs_root / "test-v1--2026-01-15"
        assert bd == expected

    def test_meta_keys(self):
        m = self.result["meta"]
        required = {"version", "rev", "pipeline_hashes", "manifest_hash",
                     "preflight_script_hash", "models", "decode",
                     "judge_prompt_rev", "judge_prompt_hash", "b_prompt_hash",
                     "eval_scripts", "spec_version", "date", "batch_type",
                     "timeout_min", "retries_max", "b_scorer",
                     "batch_valid", "batch_invalid_reasons", "runs"}
        assert required.issubset(m.keys()), f"missing keys: {required - m.keys()}"

    def test_meta_date(self):
        assert self.result["meta"]["date"] == "2026-01-15"

    def test_meta_batch_type(self):
        assert self.result["meta"]["batch_type"] == "smoke"

    def test_runs_count_is_16(self):
        assert len(self.result["meta"]["runs"]) == 16

    def test_all_runs_ok(self):
        for rec in self.result["meta"]["runs"]:
            assert rec["status"] == "ok", (
                f"{rec['run_id']}: expected ok, got {rec['status']}")

    def test_directory_structure(self):
        bd = Path(self.result["batch_dir"])
        for rec in self.result["meta"]["runs"]:
            run_id = rec["run_id"]
            run_dir = bd / run_id
            assert run_dir.is_dir(), f"run_dir missing: {run_dir}"

            inputs_required = {"source.md"}
            if rec["glossary"]:
                inputs_required.add("glossary.txt")
            actual_input_files = {f.name for f in run_dir.iterdir() if f.is_file()}
            assert inputs_required.issubset(actual_input_files), (
                f"{run_id}: missing {inputs_required - actual_input_files}"
            )

            artifact_names = {"classified.md", "decisions.md", "translated.md",
                             "check-report.md", "grade.md"}
            assert artifact_names.issubset(actual_input_files), (
                f"{run_id}: missing artifacts {artifact_names - actual_input_files}"
            )

    def test_meta_json_written(self):
        bd = Path(self.result["batch_dir"])
        meta_file = bd / "meta.json"
        assert meta_file.is_file()
        data = json.loads(meta_file.read_text(encoding="utf-8"))
        assert len(data["runs"]) == 16

    def test_batch_md_exists(self):
        bd = Path(self.result["batch_dir"])
        batch_md = bd / "batch.md"
        assert batch_md.is_file()
        content = batch_md.read_text(encoding="utf-8")
        assert "smoke" in content

    def test_summary_md_exists(self):
        bd = Path(self.result["batch_dir"])
        summary_md = bd / "summary.md"
        assert summary_md.is_file()
        content = summary_md.read_text(encoding="utf-8")
        assert "---" in content
        assert "preliminary" in content

    def test_compare_md_stub(self):
        bd = Path(self.result["batch_dir"])
        compare_md = bd / "compare.md"
        assert compare_md.is_file()
        content = compare_md.read_text(encoding="utf-8")
        assert "no base" in content.lower()

    def test_batch_valid_true(self):
        assert self.result["meta"]["batch_valid"] is True

    def test_summary_contains_pass_share(self):
        summary = self.result["summary"]
        assert "PASS" in summary
        assert "share" in summary.lower() or "доля" in summary

    def test_no_noise_repeats_in_runs(self):
        run_ids = {r["run_id"] for r in self.result["meta"]["runs"]}
        for rid in run_ids:
            assert "--r2" not in rid
            assert "--r3" not in rid


# ═══════════ тест 2: crashed-прогон ═══════════


class TestCrashRun:
    @pytest.fixture(autouse=True)
    def setup(self, tmp_polygon, tmp_path, fake_eval_invoker):
        self.tmp_path = tmp_path
        self.repo_root = tmp_polygon
        self.eval_invoker = fake_eval_invoker
        self.runs_root = tmp_path / "runs"
        self.runs_root.mkdir()
        self.work_root = tmp_path / "work"
        self.work_root.mkdir()

        class TimeoutFirstInvoker(FakePipelineInvoker):
            def __init__(self):
                super().__init__()
                # [False, timeout] × 2 → первая попытка + повтор одной пары → crashed
                # все остальные вызовы используют parent → ok
                self.behaviour = [(False, "timeout"), (False, "timeout")]

            def run_pipeline(self, *args, **kwargs):
                ok, reason = super().run_pipeline(*args, **kwargs)
                if not ok:
                    # Краш: удаляем work-каталог, чтобы следующий повтор мог создать его снова.
                    work_dir = Path(args[0]) if args else kwargs.get("work_dir")
                    if work_dir and work_dir.is_dir():
                        import shutil
                        shutil.rmtree(work_dir)
                return ok, reason

        self.pipeline_invoker = TimeoutFirstInvoker()

        self.result = run_batch(
            self.repo_root,
            self.runs_root,
            version="crash-test",
            batch_type="smoke",
            pipeline_invoker=self.pipeline_invoker,
            eval_invoker=self.eval_invoker,
            models={"orchestrator": "test", "translate": "test", "judge": "test"},
            decode={"translate": {"temperature": 0, "seed": 42},
                    "judge": {"temperature": 0}},
            date_utc="2026-02-01",
            timeout_min=30,
            retries_max=1,
            work_root=self.work_root,
        )

    def test_one_crashed(self):
        statuses = [r["status"] for r in self.result["meta"]["runs"]]
        assert statuses.count("crashed") == 1
        assert statuses.count("ok") == 15

    def test_crashed_no_grade(self):
        bd = Path(self.result["batch_dir"])
        for rec in self.result["meta"]["runs"]:
            if rec["status"] == "crashed":
                run_dir = bd / rec["run_id"]
                if run_dir.exists():
                    assert not (run_dir / "grade.md").exists(), (
                        f"crashed run should not have grade.md: {rec['run_id']}")

    def test_other_runs_ok(self):
        for rec in self.result["meta"]["runs"]:
            if rec["status"] == "ok":
                bd = Path(self.result["batch_dir"])
                run_dir = bd / rec["run_id"]
                assert (run_dir / "grade.md").exists(), (
                    f"ok run missing grade.md: {rec['run_id']}")

    def test_batch_valid_true_with_crash(self):
        assert self.result["meta"]["batch_valid"] is True

    def test_crash_not_skipped(self):
        statuses = [r["status"] for r in self.result["meta"]["runs"]]
        assert "skipped" not in statuses


# ═══════════ тест 3: skipped через preflight ═══════════


class TestSkippedPreflight:
    @pytest.fixture(autouse=True)
    def setup(self, tmp_path, fake_pipeline_invoker, fake_eval_invoker):
        self.tmp_path = tmp_path
        self.eval_invoker = fake_eval_invoker
        self.runs_root = tmp_path / "runs"
        self.runs_root.mkdir()
        self.work_root = tmp_path / "work"
        self.work_root.mkdir()

        poly_path = _build_smoke_polyon(tmp_path / "polygon_build")
        repo_root = poly_path

        # Не удаляем пару из манифеста (тогда она исчезнет из плана),
        # а убираем её файлы документов → preflight провалится → skipped
        arduino_docs = repo_root / "testbed" / "domains" / "electronics" / "docs" / "02-arduino-serial"
        if arduino_docs.exists():
            import shutil as _shutil
            _shutil.rmtree(arduino_docs)

        self.result = run_batch(
            repo_root,
            self.runs_root,
            version="skip-test",
            batch_type="smoke",
            pipeline_invoker=fake_pipeline_invoker,
            eval_invoker=self.eval_invoker,
            models={"orchestrator": "test", "translate": "test", "judge": "test"},
            decode={"translate": {"temperature": 0, "seed": 42},
                    "judge": {"temperature": 0}},
            date_utc="2026-03-01",
            timeout_min=30,
            retries_max=1,
            work_root=self.work_root,
        )

    def test_has_skipped_run(self):
        statuses = [r["status"] for r in self.result["meta"]["runs"]]
        assert "skipped" in statuses
        assert statuses.count("skipped") == 2

    def test_skipped_runs_have_no_grade(self):
        bd = Path(self.result["batch_dir"])
        for rec in self.result["meta"]["runs"]:
            if rec["status"] == "skipped":
                run_dir = bd / rec["run_id"]
                if run_dir.exists():
                    assert not (run_dir / "grade.md").exists()

    def test_batch_valid_false(self):
        assert self.result["meta"]["batch_valid"] is False

    def test_invalid_reason_mentions_skip(self):
        reasons = self.result["meta"]["batch_invalid_reasons"]
        combined = " ".join(reasons)
        # Проверяем что причина указывает на пропуск (preflight failed → skipped)
        assert "пропус" in combined or "preflight" in combined.lower() or "missing" in combined.lower()


# ═══════════ тест 4: шумовые повторы ═══════════


class TestNoiseRepeats:
    @pytest.fixture(autouse=True)
    def setup(self, tmp_polygon, tmp_path, fake_pipeline_invoker,
              fake_eval_invoker):
        self.tmp_path = tmp_path
        self.repo_root = tmp_polygon
        self.pipeline_invoker = fake_pipeline_invoker
        self.eval_invoker = fake_eval_invoker
        self.runs_root = tmp_path / "runs"
        self.runs_root.mkdir()
        self.work_root = tmp_path / "work"
        self.work_root.mkdir()

        self.result = run_batch(
            self.repo_root,
            self.runs_root,
            version="noise-v1",
            batch_type="smoke",
            pipeline_invoker=self.pipeline_invoker,
            eval_invoker=self.eval_invoker,
            models={"orchestrator": "test", "translate": "test", "judge": "test"},
            decode={"translate": {"temperature": 0, "seed": 42},
                    "judge": {"temperature": 0}},
            date_utc="2026-04-01",
            timeout_min=30,
            retries_max=1,
            noise_trigger=["programming/05-objects"],
            work_root=self.work_root,
        )

    def test_extra_runs_added(self):
        run_ids = [r["run_id"] for r in self.result["meta"]["runs"]]
        target = "programming/05-objects"
        r2_gloss = f"{target}--ru2en--gloss--r2"
        r3_gloss = f"{target}--ru2en--gloss--r3"
        r2_nogloss = f"{target}--ru2en--nogloss--r2"
        r3_nogloss = f"{target}--ru2en--nogloss--r3"
        r2_gloss_en2ru = f"{target}--en2ru--gloss--r2"
        r3_gloss_en2ru = f"{target}--en2ru--gloss--r3"
        r2_nogloss_en2ru = f"{target}--en2ru--nogloss--r2"
        r3_nogloss_en2ru = f"{target}--en2ru--nogloss--r3"
        for rid in [r2_gloss, r3_gloss, r2_nogloss, r3_nogloss,
                    r2_gloss_en2ru, r3_gloss_en2ru, r2_nogloss_en2ru, r3_nogloss_en2ru]:
            assert rid in run_ids, f"Missing {rid}"

    def test_total_runs_24(self):
        # 16 базовых smoke-записей + 8 шумовых (4 пары × 2 повтора)
        assert len(self.result["meta"]["runs"]) == 24

    def test_representatives_dont_double_average(self):
        summary = self.result["summary"]
        assert "representative_count" in summary

    def test_pass2_summary_without_preliminary(self):
        import re
        summary = self.result["summary"]
        prelim_match = re.search(r"preliminary:\s*(true|false)", summary)
        assert prelim_match is not None
        assert prelim_match.group(1) == "false"

    def test_noise_runs_have_status_ok(self):
        run_ids = [r["run_id"] for r in self.result["meta"]["runs"]]
        for suffix in ["--ru2en--gloss--r2", "--ru2en--gloss--r3",
                       "--ru2en--nogloss--r2", "--ru2en--nogloss--r3",
                       "--en2ru--gloss--r2", "--en2ru--gloss--r3",
                       "--en2ru--nogloss--r2", "--en2ru--nogloss--r3"]:
            rid = f"programming/05-objects{suffix}"
            if rid in run_ids:
                rec = next(
                    r for r in self.result["meta"]["runs"]
                    if r["run_id"] == rid
                )
                assert rec["status"] == "ok", f"{rid}: {rec['status']}"


# ═══════════ тест 5: summary только из front matter ═══════════


class TestSummaryFromFrontmatter:
    @pytest.fixture(autouse=True)
    def setup(self, tmp_polygon, tmp_path, fake_pipeline_invoker,
              fake_eval_invoker):
        self.tmp_path = tmp_path
        self.repo_root = tmp_polygon
        self.pipeline_invoker = fake_pipeline_invoker
        self.eval_invoker = fake_eval_invoker
        self.runs_root = tmp_path / "runs"
        self.runs_root.mkdir()
        self.work_root = tmp_path / "work"
        self.work_root.mkdir()

        self.result = run_batch(
            self.repo_root,
            self.runs_root,
            version="fm-test",
            batch_type="smoke",
            pipeline_invoker=self.pipeline_invoker,
            eval_invoker=self.eval_invoker,
            models={"orchestrator": "test", "translate": "test", "judge": "test"},
            decode={"translate": {"temperature": 0, "seed": 42},
                    "judge": {"temperature": 0}},
            date_utc="2026-05-01",
            timeout_min=30,
            retries_max=1,
            work_root=self.work_root,
        )

    def test_modify_grade_changes_summary(self):
        import yaml as _yaml
        from testbed.eval.grade import render_grade_md

        bd = Path(self.result["batch_dir"])
        grade_found = None
        for rec in self.result["meta"]["runs"][:3]:
            gp = rec.get("_grade_path")
            if gp:
                grade_found = Path(gp)
                break
        assert grade_found is not None and grade_found.is_file()

        md_text = grade_found.read_text(encoding="utf-8")
        first_dash = md_text.strip().index("---")
        second_dash = md_text.strip().index("---", first_dash + 3)
        fm_str = md_text.strip()[first_dash + 3:second_dash].strip()
        fm = _yaml.safe_load(fm_str)

        fm["verdict"] = "FAIL"
        fm["fail_reason"] = "qi"
        fm["valid"] = False
        fm["QI_agg"] = 0.5
        fm["QI_diag"] = 0.5

        new_md = render_grade_md(fm)
        grade_found.write_text(new_md, encoding="utf-8")

        from testbed.eval.batch_pipeline import _make_summary_from_runs
        new_summary = _make_summary_from_runs(
            self.result["meta"]["runs"], has_pass2=False
        )
        assert "FAIL" in new_summary

    def test_summary_parsable_frontmatter(self):
        summary = self.result["summary"]
        import re
        fm_match = re.match(r"^---\n(.+?)\n---", summary, re.DOTALL)
        assert fm_match is not None
        import yaml as _yaml
        fm = _yaml.safe_load(fm_match.group(1))
        assert "preliminary" in fm
        assert "mean_QI_agg" in fm
        assert "pass_share" in fm


# ═══════════ тест 6: повторный вызов ═══════════


class TestRepeatedCall:
    @pytest.fixture(autouse=True)
    def setup(self, tmp_polygon, tmp_path, fake_pipeline_invoker,
              fake_eval_invoker):
        self.tmp_path = tmp_path
        self.repo_root = tmp_polygon
        self.pipeline_invoker = fake_pipeline_invoker
        self.eval_invoker = fake_eval_invoker
        self.runs_root = tmp_path / "runs"
        self.runs_root.mkdir()
        self.work_root = tmp_path / "work"
        self.work_root.mkdir()

        self.r1 = run_batch(
            self.repo_root,
            self.runs_root,
            version="dup-test",
            batch_type="smoke",
            pipeline_invoker=self.pipeline_invoker,
            eval_invoker=self.eval_invoker,
            models={"orchestrator": "test", "translate": "test", "judge": "test"},
            decode={"translate": {"temperature": 0, "seed": 42},
                    "judge": {"temperature": 0}},
            date_utc="2026-06-01",
            timeout_min=30,
            retries_max=1,
            work_root=self.work_root,
        )

        self.r2 = run_batch(
            self.repo_root,
            self.runs_root,
            version="dup-test",
            batch_type="smoke",
            pipeline_invoker=self.pipeline_invoker,
            eval_invoker=self.eval_invoker,
            models={"orchestrator": "test", "translate": "test", "judge": "test"},
            decode={"translate": {"temperature": 0, "seed": 42},
                    "judge": {"temperature": 0}},
            date_utc="2026-06-01",
            timeout_min=30,
            retries_max=1,
            work_root=tmp_path / "work2",
        )

    def test_second_batch_dir_suffix_2(self):
        assert self.r2["batch_dir"] == str(
            self.runs_root / "dup-test--2026-06-01--2"
        )

    def test_first_batch_untouched(self):
        bd1 = Path(self.r1["batch_dir"])
        bd2 = Path(self.r2["batch_dir"])
        assert bd1 != bd2
        assert bd1.is_dir()
        assert bd2.is_dir()
        meta1_runs = json.loads(
            (bd1 / "meta.json").read_text(encoding="utf-8")
        )["runs"]
        assert len(meta1_runs) == 16

    def test_both_have_16_runs(self):
        assert len(self.r1["meta"]["runs"]) == 16
        assert len(self.r2["meta"]["runs"]) == 16


# ═══════════ тест 7: nogloss ═══════════


class TestNoGloss:
    @staticmethod
    def _run_test(poly_base: Path, runs_root: Path, work_root: Path, version: str):
        result = run_batch(
            poly_base,
            runs_root,
            version=version,
            batch_type="smoke",
            pipeline_invoker=FakePipelineInvoker(),
            eval_invoker=FakeEvalInvoker(),
            models={"orchestrator": "test", "translate": "test", "judge": "test"},
            decode={"translate": {"temperature": 0, "seed": 42},
                    "judge": {"temperature": 0}},
            date_utc="2026-07-01",
            timeout_min=30,
            retries_max=1,
            work_root=work_root,
        )
        return result

    def test_nogloss_inputs_source_only(self, tmp_polygon, tmp_path):
        runs_root = tmp_path / "runs"
        runs_root.mkdir()
        work_root = tmp_path / "work"
        work_root.mkdir()

        result = self._run_test(tmp_polygon, runs_root, work_root, "nogloss-test")
        bd = Path(result["batch_dir"])
        nogloss_runs = [r for r in result["meta"]["runs"] if not r["glossary"]]
        assert len(nogloss_runs) > 0
        for rec in nogloss_runs:
            assert set(rec["inputs"].keys()) == {"source.md"}, (
                f"{rec['run_id']}: expected {{'source.md'}}, "
                f"got {set(rec['inputs'].keys())}"
            )
            run_dir = bd / rec["run_id"]
            assert run_dir.is_dir()
            assert not (run_dir / "glossary.txt").exists(), (
                f"{rec['run_id']}: should not have glossary.txt"
            )
            assert (run_dir / "source.md").exists()

    def test_gloss_has_glossary_txt(self, tmp_polygon, tmp_path):
        runs_root = tmp_path / "runs2"
        runs_root.mkdir()
        work_root = tmp_path / "work2"
        work_root.mkdir()

        result = self._run_test(tmp_polygon, runs_root, work_root, "gloss-test")
        bd = Path(result["batch_dir"])
        gloss_runs = [r for r in result["meta"]["runs"] if r["glossary"]]
        assert len(gloss_runs) > 0
        for rec in gloss_runs:
            assert "glossary.txt" in rec["inputs"]
            run_dir = bd / rec["run_id"]
            assert (run_dir / "glossary.txt").exists()


# ═══════════ интеграция и edge cases ═══════════


class TestWorkflowIntegration:
    def test_order_of_operations(self, tmp_polygon, tmp_path,
                                 fake_pipeline_invoker, fake_eval_invoker):
        runs_root = tmp_path / "runs"
        runs_root.mkdir()
        work_root = tmp_path / "work"
        work_root.mkdir()

        result = run_batch(
            tmp_polygon,
            runs_root,
            version="order-test",
            batch_type="smoke",
            pipeline_invoker=fake_pipeline_invoker,
            eval_invoker=fake_eval_invoker,
            models={"orchestrator": "test", "translate": "test", "judge": "test"},
            decode={"translate": {"temperature": 0, "seed": 42},
                    "judge": {"temperature": 0}},
            date_utc="2026-08-01",
            timeout_min=30,
            retries_max=1,
            work_root=work_root,
        )

        bd = Path(result["batch_dir"])
        for rec in result["meta"]["runs"]:
            if rec["status"] == "ok":
                run_dir = bd / rec["run_id"]
                assert (run_dir / "grade.md").exists()

        assert (bd / "summary.md").is_file()
        assert (bd / "compare.md").is_file()
        assert result["meta"]["batch_valid"] is True

        meta_file = bd / "meta.json"
        assert meta_file.is_file()
        meta_data = json.loads(meta_file.read_text(encoding="utf-8"))
        assert len(meta_data["runs"]) == 16


class TestEmptyTrigger:
    def test_empty_trigger_no_pass2(self, tmp_polygon, tmp_path,
                                     fake_pipeline_invoker, fake_eval_invoker):
        runs_root = tmp_path / "runs"
        runs_root.mkdir()
        work_root = tmp_path / "work"
        work_root.mkdir()

        result = run_batch(
            tmp_polygon,
            runs_root,
            version="empty-trig",
            batch_type="smoke",
            pipeline_invoker=fake_pipeline_invoker,
            eval_invoker=fake_eval_invoker,
            models={"orchestrator": "test", "translate": "test", "judge": "test"},
            decode={"translate": {"temperature": 0, "seed": 42},
                    "judge": {"temperature": 0}},
            date_utc="2026-09-01",
            timeout_min=30,
            retries_max=1,
            noise_trigger=[],
            work_root=work_root,
        )

        assert len(result["meta"]["runs"]) == 16
        assert "preliminary:" in result["summary"]


class TestNoneTrigger:
    def test_none_trigger_no_pass2(self, tmp_polygon, tmp_path,
                                    fake_pipeline_invoker, fake_eval_invoker):
        runs_root = tmp_path / "runs"
        runs_root.mkdir()
        work_root = tmp_path / "work"
        work_root.mkdir()

        result = run_batch(
            tmp_polygon,
            runs_root,
            version="none-trig",
            batch_type="smoke",
            pipeline_invoker=fake_pipeline_invoker,
            eval_invoker=fake_eval_invoker,
            models={"orchestrator": "test", "translate": "test", "judge": "test"},
            decode={"translate": {"temperature": 0, "seed": 42},
                    "judge": {"temperature": 0}},
            date_utc="2026-10-01",
            timeout_min=30,
            retries_max=1,
            noise_trigger=None,
            work_root=work_root,
        )

        assert len(result["meta"]["runs"]) == 16


class TestDefaultDate:
    def test_default_date_is_today(self, tmp_polygon, tmp_path,
                                    fake_pipeline_invoker, fake_eval_invoker):
        from datetime import datetime, timezone
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

        runs_root = tmp_path / "runs"
        runs_root.mkdir()
        work_root = tmp_path / "work"
        work_root.mkdir()

        result = run_batch(
            tmp_polygon,
            runs_root,
            version="auto-date",
            batch_type="smoke",
            pipeline_invoker=fake_pipeline_invoker,
            eval_invoker=fake_eval_invoker,
            models={"orchestrator": "test", "translate": "test", "judge": "test"},
            decode={"translate": {"temperature": 0, "seed": 42},
                    "judge": {"temperature": 0}},
            date_utc=None,
            timeout_min=30,
            retries_max=1,
            work_root=work_root,
        )

        assert result["meta"]["date"] == today
        assert f"auto-date--{today}" in result["batch_dir"]


class TestFullBatchType:
    def test_full_runs_more_than_smoke(self, tmp_polygon, tmp_path,
                                         fake_pipeline_invoker, fake_eval_invoker):
        runs_root = tmp_path / "runs"
        runs_root.mkdir()
        work_root = tmp_path / "work"
        work_root.mkdir()

        result = run_batch(
            tmp_polygon,
            runs_root,
            version="full-test",
            batch_type="full",
            pipeline_invoker=fake_pipeline_invoker,
            eval_invoker=fake_eval_invoker,
            models={"orchestrator": "test", "translate": "test", "judge": "test"},
            decode={"translate": {"temperature": 0, "seed": 42},
                    "judge": {"temperature": 0}},
            date_utc="2026-11-01",
            timeout_min=30,
            retries_max=1,
            work_root=work_root,
        )

        total_runs = len(result["meta"]["runs"])
        assert total_runs > 16, f"full batch should have >16 runs, got {total_runs}"
        assert result["meta"]["batch_type"] == "full"
