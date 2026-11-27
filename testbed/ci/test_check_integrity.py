# -*- coding: utf-8 -*-
"""Тесты для check_integrity.py — CI-гейт целостности runs/."""

import json
from pathlib import Path

import pytest

from verify_batch import (
    append_index,
    find_closed_batches,
    render_index_row,
    verify_batch,
    write_hashes,
)
from .check_integrity import (
    check_dirty_rules,
    check_index_hashes,
    check_index_runs_present,
    check_meta_required,
    check_orphans,
    main,
    run_all,
)


# ──────────────────── вспомогательные функции ────────────────────

def _mkrun(
    runs_root: Path,
    *,
    dir_name: str = "v1.3--2026-01-01",
    version: str = "v1.3",
    rev: str = "abc123",
    batch_type: str = "smoke",
    status: str = "closed",
    meta_runs: list | None = None,
    qi_agg=None,
    pass_share=None,
    hashes: bool = True,
    addendum: bool = False,
    diff_patch: bool = False,
) -> None:
    """Создать структуру одного batch внутри runs_root/dir_name/.

    Параметры по умолчанию дают полностью валидный закрытый батч без проблем.
    """
    batch_dir = runs_root / dir_name
    batch_dir.mkdir(parents=True, exist_ok=True)

    # meta.json
    if meta_runs is None:
        meta_runs = [{"run_id": "programming/05-objects--ru2en--gloss",
                       "status": "ok"}]
    meta = {
        "version": version,
        "date": "2026-01-01",
        "batch_type": batch_type,
        "rev": rev,
        "runs": meta_runs,
        "pipeline_hashes": {},
        "manifest_hash": "",
        "preflight_script_hash": "",
        "models": {"orchestrator": "test", "translate": "test"},
        "decode": {},
        "judge_prompt_rev": "r1",
        "judge_prompt_hash": "",
        "eval_scripts": {},
        "spec_version": "1.3",
        "b_scorer": "llm:test@r1",
        "timeout_min": 30,
        "retries_max": 1,
    }
    meta_path = batch_dir / "meta.json"
    meta_path.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")

    # batch.md — заглушка
    (batch_dir / "batch.md").write_text("Батч\n", encoding="utf-8")

    # summary.md
    (batch_dir / "summary.md").write_text("# Summary\n", encoding="utf-8")

    # compare.md
    (batch_dir / "compare.md").write_text("# Compare\n", encoding="utf-8")

    # Один прогон: <domain>/<pair>--<dir>--<gloss|nogloss>/grade.md
    run_sub = batch_dir / "programming/05-objects--ru2en--gloss"
    run_sub.mkdir(parents=True, exist_ok=True)
    (run_sub / "source.md").write_text("Original text.\n", encoding="utf-8")
    grade_md = """---
spec_version: "1.3"
run_id: programming/05-objects--ru2en--gloss
pair: programming/05-objects
direction: ru2en
glossary: true
repeat: 1
batch_valid: true
valid: true
fail_reason: null
I: 1
term_precision: 0.94
term_recall: 1.0
term_fp_anti: 0
term_fp_declared: 1
T: 0.97
T_na: false
W: 200
critical: 0
major: 0
minor: 0
M: 1.0
judge_unresolved_share: 0.0
unresolved_citations: []
drift_count: 0
D_drift: 1.0
QI_diag: 0.970
QI_agg: 0.970
verdict: PASS
unaccounted: []
blocks:
  A: {A1: true, A2: true, A3: true, A4: true, A5: true, A6: true, score: "6/6"}
  B: {B1: 3, B2: 3, B3: 3, B4: 3, score: "12/12", B_na: false}
  C: {k: 2, n: 2, score: "2/2", C_na: false, low_n: false, items: []}
  P_run: {count: 0, items: []}
citations: []
---
Переведённый текст.
"""
    (run_sub / "grade.md").write_text(grade_md, encoding="utf-8")

    # Классифицированный артефакт
    (run_sub / "classified.md").write_text("---\ntags: []\n---\n", encoding="utf-8")
    (run_sub / "decisions.md").write_text("---\n---\n", encoding="utf-8")
    (run_sub / "translated.md").write_text("Перевод.\n", encoding="utf-8")
    (run_sub / "check-report.md").write_text("---\n---\n", encoding="utf-8")

    # hashes.json — через verify_batch.write_hashes, чтобы хеши были корректными
    if hashes:
        write_hashes(batch_dir)

    # addendum_*.md (если нужно)
    if addendum:
        (batch_dir / "addendum_1.md").write_text(
            "Причина отзыва.\n", encoding="utf-8"
        )

    # diff.patch (если нужно)
    if diff_patch:
        (batch_dir / "diff.patch").write_text("diff --git\n", encoding="utf-8")

    # Запись в INDEX.md
    row_text = render_index_row(
        version=version,
        rev=rev,
        batch_type=batch_type,
        date_utc="2026-01-01",
        status=status,
        qi_agg=qi_agg,
        pass_share=pass_share,
        dir_name=dir_name,
    )
    append_index(runs_root, row_text)


# ──────────────────── тесты ────────────────────


class TestCleanBatch:
    """Тест 1: чистый closed batch → run_all == []."""

    def test_clean_batch_no_problems(self, tmp_path: Path) -> None:
        _mkrun(tmp_path)
        problems = run_all(tmp_path)
        assert problems == [], f"Ожидалось [], получено: {problems}"


class TestIndexHashes:
    """Тест 2-3: правка файлов после write_hashes → integrity проблемы."""

    def test_changed_file_detected(self, tmp_path: Path) -> None:
        _mkrun(tmp_path, dir_name="v1.3--2026-01-01")
        # Правим grade.md после write_hashes → хеш изменится.
        run_sub = tmp_path / "v1.3--2026-01-01" / "programming/05-objects--ru2en--gloss"
        (run_sub / "grade.md").write_text("ПОРЧЕННЫЙ ФАЙЛ\n", encoding="utf-8")

        problems = check_index_hashes(tmp_path)
        integrity_lines = [p for p in problems if p.startswith("integrity:")]
        assert len(integrity_lines) == 1
        assert "v1.3--2026-01-01" in integrity_lines[0]
        assert "changed=" in integrity_lines[0], f"Ожидалось 'changed=', got: {integrity_lines}"

    def test_missing_file_detected(self, tmp_path: Path) -> None:
        _mkrun(tmp_path, dir_name="v1.3--2026-01-02")
        # Удаляем один из хешированных файлов.
        run_sub = tmp_path / "v1.3--2026-01-02" / "programming/05-objects--ru2en--gloss"
        grade_path = run_sub / "grade.md"
        grade_path.unlink()

        problems = check_index_hashes(tmp_path)
        integrity_lines = [p for p in problems if p.startswith("integrity:")]
        assert len(integrity_lines) == 1
        assert "missing=" in integrity_lines[0], f"Ожидалось 'missing=', got: {integrity_lines}"


class TestRevokedLogic:
    """Тест 4: статус revoked — хеши могут расходиться, но нужен addendum."""

    def test_revoked_with_addendum_no_problem(self, tmp_path: Path) -> None:
        """revoked + есть addendum → не ругаемся на хеши."""
        _mkrun(
            tmp_path,
            dir_name="v1.3--2026-01-03",
            status="revoked",
            addendum=True,
        )
        # Порчим файлы, но это должно быть нормально для revoked.
        run_sub = tmp_path / "v1.3--2026-01-03" / "programming/05-objects--ru2en--gloss"
        (run_sub / "grade.md").write_text("ПОРЧЕННЫЙ\n", encoding="utf-8")

        problems = check_index_hashes(tmp_path)
        # Должно быть 0 integrity-проблем, т.к. revoked пропускает проверку хешей.
        integrity_lines = [p for p in problems if p.startswith("integrity:")]
        assert len(integrity_lines) == 0, f"revoked с addendum должен игнорировать хеши: {integrity_lines}"

    def test_revoked_without_addendum_problem(self, tmp_path: Path) -> None:
        """revoked БЕЗ addendum → 'revoked без addendum'."""
        _mkrun(
            tmp_path,
            dir_name="v1.3--2026-01-04",
            status="revoked",
            addendum=False,  # явно без addendum
        )

        problems = check_index_hashes(tmp_path)
        revoked_lines = [p for p in problems if "revoked без addendum" in p]
        assert len(revoked_lines) >= 1, f"Ожидался сигнал 'revoked без addendum': {problems}"
        assert "v1.3--2026-01-04" in revoked_lines[0]


class TestRunsPresent:
    """Тест 5: успешные прогоны в meta.json['runs']."""

    def test_all_crashed(self, tmp_path: Path) -> None:
        """Все прогоны crashed → 'нет успешных прогонов'."""
        meta_runs_crash = [
            {"run_id": "a", "status": "crashed"},
            {"run_id": "b", "status": "crashed"},
        ]
        _mkrun(
            tmp_path,
            dir_name="v1.3--2026-01-05",
            meta_runs=meta_runs_crash,
        )
        problems = check_index_runs_present(tmp_path)
        assert len(problems) == 1
        assert "нет успешных прогонов" in problems[0]

    def test_one_ok_exists(self, tmp_path: Path) -> None:
        """Есть хотя бы один ok → []."""
        meta_runs_mixed = [
            {"run_id": "a", "status": "crashed"},
            {"run_id": "b", "status": "ok"},
        ]
        _mkrun(
            tmp_path,
            dir_name="v1.3--2026-01-06",
            meta_runs=meta_runs_mixed,
        )
        problems = check_index_runs_present(tmp_path)
        assert problems == [], f"Ожидалось [], получено: {problems}"

    def test_empty_runs_list(self, tmp_path: Path) -> None:
        """Пустой список runs → 'нет успешных прогонов'."""
        _mkrun(
            tmp_path,
            dir_name="v1.3--2026-01-07",
            meta_runs=[],
        )
        problems = check_index_runs_present(tmp_path)
        assert len(problems) == 1
        assert "нет успешных прогонов" in problems[0]


class TestDirtyRules:
    """Тест 6: §8.9 — грязные версии и diff.patch.

    Суффикс ``-dirty`` пишется в ``meta["rev"]`` (meta.py: rev = <sha>-dirty),
    а НЕ в ``meta["version"]``. Эти тесты закрепляют именно это: гейт обязан
    смотреть rev. ``version`` здесь всегда чистое имя (вид ``v1.3``).
    """

    def test_full_dirty(self, tmp_path: Path) -> None:
        """full-batch + rev содержит '-dirty' → 'dirty:'."""
        _mkrun(
            tmp_path,
            dir_name="v1.3--2026-01-08",
            version="v1.3",
            rev="abc123-dirty",
            batch_type="full",
        )
        problems = check_dirty_rules(tmp_path)
        dirty_lines = [p for p in problems if p.startswith("dirty:")]
        assert len(dirty_lines) >= 1
        assert "full-batch" in dirty_lines[0]

    def test_smoke_dirty_without_diff(self, tmp_path: Path) -> None:
        """smoke + rev '-dirty' + нет diff.patch → 'dirty:'."""
        _mkrun(
            tmp_path,
            dir_name="v1.3--2026-01-09",
            version="v1.3",
            rev="abc123-dirty",
            batch_type="smoke",
            diff_patch=False,
        )
        problems = check_dirty_rules(tmp_path)
        dirty_lines = [p for p in problems if p.startswith("dirty:")]
        assert len(dirty_lines) >= 1
        assert "diff.patch" in dirty_lines[0]

    def test_smoke_dirty_with_diff(self, tmp_path: Path) -> None:
        """smoke + rev '-dirty' + есть diff.patch → []."""
        _mkrun(
            tmp_path,
            dir_name="v1.3--2026-01-10",
            version="v1.3",
            rev="abc123-dirty",
            batch_type="smoke",
            diff_patch=True,
        )
        problems = check_dirty_rules(tmp_path)
        dirty_lines = [p for p in problems if p.startswith("dirty:")]
        assert len(dirty_lines) == 0

    def test_full_clean_version(self, tmp_path: Path) -> None:
        """Чистый rev (без '-dirty') → []."""
        _mkrun(
            tmp_path,
            dir_name="v1.3--2026-01-11",
            version="v1.3",
            rev="abc123",
            batch_type="full",
        )
        problems = check_dirty_rules(tmp_path)
        dirty_lines = [p for p in problems if p.startswith("dirty:")]
        assert len(dirty_lines) == 0

    def test_targeted_dirty_rev_without_diff_detected(self, tmp_path: Path) -> None:
        """Регрессия: targeted-batch на грязном дереве без diff.patch.

        Ровно случай реального прогона (v0-test): чистое имя версии
        (``version`` не содержит '-dirty'), грязный ``rev`` (``<sha>-dirty``),
        ``batch_type='targeted'``, diff.patch отсутствует. Раньше гейт смотрел
        ``version`` и пропускал такое дерево молча; теперь обязан поймать.
        """
        _mkrun(
            tmp_path,
            dir_name="v0-test--2026-11-27",
            version="v0-test",
            rev="b400c4cc36b7568d117f93f5e6231aa1d01607ed-dirty",
            batch_type="targeted",
            diff_patch=False,
        )
        problems = check_dirty_rules(tmp_path)
        dirty_lines = [p for p in problems if p.startswith("dirty:")]
        assert len(dirty_lines) >= 1
        assert "diff.patch" in dirty_lines[0]

    def test_dirty_in_version_only_is_not_flagged(self, tmp_path: Path) -> None:
        """'-dirty' в version, но чистый rev → НЕ флаг (гейт смотрит rev).

        Закрепляет направление фикса: решение принимается по rev, а не по
        имени версии.
        """
        _mkrun(
            tmp_path,
            dir_name="v1.3-dirty--2026-01-12",
            version="v1.3-dirty",
            rev="abc123",
            batch_type="targeted",
            diff_patch=False,
        )
        problems = check_dirty_rules(tmp_path)
        dirty_lines = [p for p in problems if p.startswith("dirty:")]
        assert len(dirty_lines) == 0


class TestMetaRequired:
    """Тест 7: обязательные поля meta.json."""

    def test_no_meta_json(self, tmp_path: Path) -> None:
        """Нет meta.json → 'meta:'."""
        batch_dir = tmp_path / "v1.3--2026-01-12"
        batch_dir.mkdir(parents=True, exist_ok=True)
        row_text = render_index_row(
            version="v1.3", rev="abc", batch_type="smoke",
            date_utc="2026-01-12", status="closed", qi_agg=0.9, pass_share=0.5,
            dir_name="v1.3--2026-01-12",
        )
        append_index(tmp_path, row_text)

        problems = check_meta_required(tmp_path)
        meta_lines = [p for p in problems if p.startswith("meta:")]
        assert len(meta_lines) >= 1
        assert "v1.3--2026-01-12" in meta_lines[0]
        assert "отсутствует" in meta_lines[0] or "Невалидный JSON" in meta_lines[0]

    def test_invalid_batch_type(self, tmp_path: Path) -> None:
        """batch_type='weird' → 'meta:'."""
        _mkrun(
            tmp_path,
            dir_name="v1.3--2026-01-13",
            batch_type="weird",
            hashes=False,  # пишем meta вручную ниже
        )
        batch_dir = tmp_path / "v1.3--2026-01-13"
        # Перезаписываем meta.json с batch_type='weird'
        meta = {
            "version": "v1.3", "date": "2026-01-13", "batch_type": "weird",
            "rev": "abc", "runs": [{"run_id": "x", "status": "ok"}],
            "pipeline_hashes": {}, "manifest_hash": "",
            "preflight_script_hash": "", "models": {},
            "decode": {}, "judge_prompt_rev": "r1",
            "judge_prompt_hash": "", "eval_scripts": {},
            "spec_version": "1.3", "b_scorer": "human",
            "timeout_min": 30, "retries_max": 1,
        }
        (batch_dir / "meta.json").write_text(
            json.dumps(meta, ensure_ascii=False), encoding="utf-8"
        )
        row_text = render_index_row(
            version="v1.3", rev="abc", batch_type="weird",
            date_utc="2026-01-13", status="closed", qi_agg=0.9, pass_share=0.5,
            dir_name="v1.3--2026-01-13",
        )
        append_index(tmp_path, row_text)

        problems = check_meta_required(tmp_path)
        meta_lines = [p for p in problems if p.startswith("meta:")]
        assert len(meta_lines) >= 1
        assert "недопустимый batch_type" in meta_lines[0]

    def test_runs_not_list(self, tmp_path: Path) -> None:
        """runs — не список → 'meta:'."""
        _mkrun(
            tmp_path,
            dir_name="v1.3--2026-01-14",
            hashes=False,
        )
        batch_dir = tmp_path / "v1.3--2026-01-14"
        meta = {
            "version": "v1.3", "date": "2026-01-14", "batch_type": "smoke",
            "rev": "abc", "runs": "oops-not-a-list",
            "pipeline_hashes": {}, "manifest_hash": "",
            "preflight_script_hash": "", "models": {},
            "decode": {}, "judge_prompt_rev": "r1",
            "judge_prompt_hash": "", "eval_scripts": {},
            "spec_version": "1.3", "b_scorer": "human",
            "timeout_min": 30, "retries_max": 1,
        }
        (batch_dir / "meta.json").write_text(
            json.dumps(meta, ensure_ascii=False), encoding="utf-8"
        )
        row_text = render_index_row(
            version="v1.3", rev="abc", batch_type="smoke",
            date_utc="2026-01-14", status="closed", qi_agg=0.9, pass_share=0.5,
            dir_name="v1.3--2026-01-14",
        )
        append_index(tmp_path, row_text)

        problems = check_meta_required(tmp_path)
        meta_lines = [p for p in problems if p.startswith("meta:")]
        assert len(meta_lines) >= 1
        assert "expected list" in meta_lines[0]

    def test_all_fields_present(self, tmp_path: Path) -> None:
        """Все обязательные поля на месте → []."""
        _mkrun(tmp_path, dir_name="v1.3--2026-01-15")
        problems = check_meta_required(tmp_path)
        meta_lines = [p for p in problems if p.startswith("meta:")]
        assert meta_lines == [], f"Ожидалось [] метрика-проблем: {problems}"


class TestOrphans:
    """Тест 8: каталоги без записей INDEX."""

    def test_orphan_detected(self, tmp_path: Path) -> None:
        """Каталог с meta.json, но без записи INDEX → 'orphan:'."""
        # Создаём батч без записи в INDEX.
        orphan_dir = tmp_path / "v1.3--2026-01-16"
        orphan_dir.mkdir(parents=True, exist_ok=True)
        meta = {
            "version": "v1.3", "date": "2026-01-16", "batch_type": "smoke",
            "rev": "xyz", "runs": [{"run_id": "a", "status": "ok"}],
            "pipeline_hashes": {}, "manifest_hash": "",
            "preflight_script_hash": "", "models": {},
            "decode": {}, "judge_prompt_rev": "r1",
            "judge_prompt_hash": "", "eval_scripts": {},
            "spec_version": "1.3", "b_scorer": "human",
            "timeout_min": 30, "retries_max": 1,
        }
        (orphan_dir / "meta.json").write_text(
            json.dumps(meta, ensure_ascii=False), encoding="utf-8"
        )
        (orphan_dir / "batch.md").write_text("", encoding="utf-8")

        problems = check_orphans(tmp_path)
        orphan_lines = [p for p in problems if p.startswith("orphan:")]
        assert len(orphan_lines) >= 1
        assert "v1.3--2026-01-16" in orphan_lines[0]

    def test_mentioned_in_index_not_orphan(self, tmp_path: Path) -> None:
        """Каталог упомянут в INDEX → не сирота."""
        _mkrun(tmp_path, dir_name="v1.3--2026-01-17")
        problems = check_orphans(tmp_path)
        orphan_lines = [p for p in problems if p.startswith("orphan:")]
        assert "v1.3--2026-01-17" not in str(orphan_lines)

    def test_index_md_skipped(self, tmp_path: Path) -> None:
        """INDEX.md не считается каталогом."""
        # INDEX.md существует как файл, а не каталог — просто проверяем.
        _mkrun(tmp_path, dir_name="v1.3--2026-01-18")
        problems = check_orphans(tmp_path)
        orphan_lines = [p for p in problems if p.startswith("orphan:")]
        # Не должны получать ошибку для INDEX.md.
        for line in orphan_lines:
            assert "INDEX" not in line.split(":")[0].split()[-1]


class TestRunAllAggregation:
    """Тест 9: run_all агрегирует несколько независимых поломок ≥2."""

    def test_multiple_problems(self, tmp_path: Path) -> None:
        """Две разные поломки → ≥2 строк проблем."""
        # Поломка 1: full-batch на грязном дереве (dirty rules, -dirty в rev).
        _mkrun(
            tmp_path,
            dir_name="v1.3--2026-02-01",
            version="v1.3",
            rev="abc123-dirty",
            batch_type="full",
        )
        # Поломка 2: пустые runs (runs present).
        _mkrun(
            tmp_path,
            dir_name="v1.3--2026-02-02",
            batch_type="smoke",
            meta_runs=[],
        )
        # Поломка 3: сирота.
        orphan_dir = tmp_path / "v1.3--2026-02-03"
        orphan_dir.mkdir(parents=True, exist_ok=True)
        meta = {
            "version": "v1.3", "date": "2026-02-03", "batch_type": "targeted",
            "rev": "zzz", "runs": [{"run_id": "a", "status": "ok"}],
            "pipeline_hashes": {}, "manifest_hash": "",
            "preflight_script_hash": "", "models": {},
            "decode": {}, "judge_prompt_rev": "r1",
            "judge_prompt_hash": "", "eval_scripts": {},
            "spec_version": "1.3", "b_scorer": "human",
            "timeout_min": 30, "retries_max": 1,
        }
        (orphan_dir / "meta.json").write_text(
            json.dumps(meta, ensure_ascii=False), encoding="utf-8"
        )
        (orphan_dir / "batch.md").write_text("", encoding="utf-8")

        problems = run_all(tmp_path)
        assert len(problems) >= 2, f"Ожидалось ≥2 проблем, получено {len(problems)}: {problems}"


class TestMainCLI:
    """Тест 10: main() — argparse, exit code, вывод."""

    def test_nonexistent_runs_root(self, tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
        """Несуществующий runs-root → exit 0 + сообщение."""
        fake_path = tmp_path / "nonexistent"
        rc = main(["--runs-root", str(fake_path)])
        assert rc == 0
        captured = capsys.readouterr()
        assert "OK:" in captured.out
        assert "отсутствует" in captured.out

    def test_clean_batch_returns_zero(self, tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
        """Чистый батч → exit 0."""
        _mkrun(tmp_path, dir_name="v1.3--2026-01-19")
        rc = main(["--runs-root", str(tmp_path)])
        assert rc == 0
        captured = capsys.readouterr()
        assert "OK: целостность" in captured.out

    def test_corrupted_batch_returns_one(self, tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
        """После порчи файла → exit 1."""
        _mkrun(tmp_path, dir_name="v1.3--2026-01-20")
        # Портим grade.md.
        run_sub = tmp_path / "v1.3--2026-01-20" / "programming/05-objects--ru2en--gloss"
        (run_sub / "grade.md").write_text("ПОРЧА\n", encoding="utf-8")

        rc = main(["--runs-root", str(tmp_path)])
        assert rc == 1
        captured = capsys.readouterr()
        assert "integrity:" in captured.out
