# -*- coding: utf-8 -*-
"""Тесты модуля close.py — закрытие batch (§6, §7 SPECIFICATION.md)."""

import json
from pathlib import Path

import pytest

from testbed.eval.close import (
    collect_representatives,
    find_base_dir,
    has_noise_repeats,
    close_batch,
)


# ═══════════ вспомогательная функция ═══════════


def _grade_fm(
    run_id="dom/p1--ru2en--gloss",
    pair="dom/p1",
    direction="ru2en",
    glossary=True,
    repeat=1,
    qi_agg=0.90,
    qi_diag=0.90,
    valid=True,
    verdict="PASS",
    fail_reason=None,
    **extra,
):
    """Построить front matter grade.md и вернуть (fm_dict, markdown_text).

    Минимально полный по Приложению A: все поля из grade.py REQUIRED_KEYS.
    """
    fm = {
        "spec_version": "1.3",
        "run_id": run_id,
        "pair": pair,
        "direction": direction,
        "glossary": glossary,
        "repeat": repeat,
        "batch_valid": True,
        "valid": valid,
        "fail_reason": fail_reason,
        "I": 1 if valid else 0,
        "term_precision": 0.95 if valid else 0.0,
        "term_recall": 1.0 if valid else 0.0,
        "term_fp_anti": 0,
        "term_fp_declared": 0,
        "T": 0.97 if valid else 0.0,
        "T_na": False,
        "W": 500,
        "critical": 0 if valid else 2,
        "major": 0 if valid else 1,
        "minor": 0,
        "M": 0.95 if valid else 0.0,
        "judge_unresolved_share": 0.0,
        "unresolved_citations": [],
        "drift_count": 0,
        "D_drift": 1.0,
        "QI_diag": qi_diag,
        "QI_agg": qi_agg,
        "verdict": verdict,
        "unaccounted": [],
        "blocks": {
            "A": {"A1": valid, "A2": valid, "A3": valid, "A4": valid,
                  "A5": valid, "A6": True,
                  "score": extra.get("blocks.A.score", "6/6" if valid else "3/6")},
            "B": {"B1": 3, "B2": 3, "B3": 3, "B4": 3, "score": "12/12", "B_na": False},
            "C": {"k": 5, "n": 5, "score": "5/5", "C_na": False, "low_n": False,
                  "items": [{"id": f"NM-{i}", "pass": True} for i in range(1, 6)]},
            "P_run": {"count": 0, "items": []},
        },
        "citations": [],
    }
    fm.update(extra)
    from testbed.eval.grade import render_grade_md
    return fm, render_grade_md(fm)


def _mkbatch(root: Path, *, version: str, batch_type: str = "smoke",
             batch_valid: bool = True, grades: list[dict] | None = None,
             date_utc: str = "2026-01-15"):
    """Создать каталог батча с meta.json и прогонами.

    Args:
        root: корень runs/.
        version: имя версии (батч станет root/version--date).
        batch_type: тип батча.
        batch_valid: валиден ли батч.
        grades: список FM-словарей для grade.md; если None → 2 прогона.
        date_utc: дата batсh (по умолчанию 2026-01-15).

    Returns:
        Путь к batch_dir.
    """
    bd = root / f"{version}--{date_utc}"
    bd.mkdir(parents=True)

    # meta.json
    meta = {
        "version": version,
        "date": date_utc,
        "batch_type": batch_type,
        "batch_valid": batch_valid,
        "batch_invalid_reasons": [],
        "rev": "deadbeef",
    }
    (bd / "meta.json").write_text(json.dumps(meta), encoding="utf-8")

    # Прогоны
    if grades is None:
        grades = [
            {"run_id": "dom/p1--ru2en--gloss", "pair": "dom/p1", "direction": "ru2en",
             "glossary": True, "repeat": 1, "qi_agg": 0.90, "verdict": "PASS"},
            {"run_id": "dom/p1--ru2en--nogloss", "pair": "dom/p1", "direction": "ru2en",
             "glossary": False, "repeat": 1, "qi_agg": 0.85, "verdict": "PASS"},
        ]

    for g in grades:
        run_dir = bd / g.get("run_id", "dom/p1--ru2en--gloss")
        run_dir.mkdir(parents=True, exist_ok=True)
        fm, md_text = _grade_fm(**g)
        (run_dir / "grade.md").write_text(md_text, encoding="utf-8")

    return bd


# ═══════════ Тест 1: collect_representatives ─────────────────═══


class TestCollectRepresentatives:
    """Тест 1: 5 grade (группа r1/r2/r3 + 2 одиночных) → 3 представителя; медиана в группе."""

    def test_median_selected(self, tmp_path):
        bd = tmp_path / "v1--2026-01-15"
        bd.mkdir()
        (bd / "meta.json").write_text(json.dumps({
            "version": "v1", "date": "2026-01-15", "batch_type": "smoke",
            "batch_valid": True, "batch_invalid_reasons": [], "rev": "abc",
        }), encoding="utf-8")

        # Группа: r1=0.5, r2=0.9, r3=0.7 → медиана = 0.7 (r3)
        _, r1_md = _grade_fm(run_id="dom/p--ru2en--gloss", repeat=1,
                             qi_agg=0.50, qi_diag=0.50, verdict="FAIL", fail_reason="qi",
                             valid=False, I=0)
        r1_dir = bd / "dom/p--ru2en--gloss"
        r1_dir.mkdir(parents=True)
        (r1_dir / "grade.md").write_text(r1_md, encoding="utf-8")

        _, r2_md = _grade_fm(run_id="dom/p--ru2en--gloss--r2", repeat=2,
                             qi_agg=0.90, qi_diag=0.90)
        r2_dir = bd / "dom/p--ru2en--gloss--r2"
        r2_dir.mkdir(parents=True)
        (r2_dir / "grade.md").write_text(r2_md, encoding="utf-8")

        _, r3_md = _grade_fm(run_id="dom/p--ru2en--gloss--r3", repeat=3,
                             qi_agg=0.70, qi_diag=0.70)
        r3_dir = bd / "dom/p--ru2en--gloss--r3"
        r3_dir.mkdir(parents=True)
        (r3_dir / "grade.md").write_text(r3_md, encoding="utf-8")

        # Одиночные прогоны
        _, single1_md = _grade_fm(run_id="dom/q--en2ru--gloss",
                                  pair="dom/q", direction="en2ru",
                                  glossary=True, qi_agg=0.95)
        s1_dir = bd / "dom/q--en2ru--gloss"
        s1_dir.mkdir(parents=True)
        (s1_dir / "grade.md").write_text(single1_md, encoding="utf-8")

        _, single2_md = _grade_fm(run_id="dom/q--en2ru--nogloss",
                                  pair="dom/q", direction="en2ru",
                                  glossary=False, qi_agg=0.80)
        s2_dir = bd / "dom/q--en2ru--nogloss"
        s2_dir.mkdir(parents=True)
        (s2_dir / "grade.md").write_text(single2_md, encoding="utf-8")

        reps = collect_representatives(bd)

        assert len(reps) == 3, f"ожидалось 3 представителя, получено {len(reps)}"

        # Найти представителя группы p--ru2en--gloss (повторы r1/r2/r3)
        group_rep = next(r for r in reps
                         if r["run_id"].startswith("dom/p--"))
        assert group_rep["repeat"] == 3
        assert group_rep["QI_agg"] == 0.70

        # Одиночные должны присутствовать напрямую
        ids = {r["run_id"] for r in reps}
        assert "dom/q--en2ru--gloss" in ids
        assert "dom/q--en2ru--nogloss" in ids


# ═══════════ Тест 2: find_base_dir ───────────────────═


class TestFindBaseDir:
    """Тест 2: INDEX с closed-строкой подходящего типа/версии → путь; revoked игнорируется;
       другой batch_type игнорируется; та же version игнорируется; нет существующего каталога → None;
       два кандидата → позже по дате, при равной дате '--2' позже."""

    def _write_index(self, runs_root, rows):
        """Записать INDEX.md со строками."""
        from testbed.eval.verify_batch import _INDEX_HEADER
        header_line = "| version | rev | type | date | status | qi_agg | pass_share | dir |"
        separator = "|---|---|---|---|---|---|---|---|"
        lines = ["# INDEX", "", header_line, separator]
        for row in rows:
            lines.append(row)
        lines.append("")
        idx_path = runs_root / "INDEX.md"
        idx_path.write_text("\n".join(lines), encoding="utf-8")

    def test_closed_returns_path(self, tmp_path):
        rows_data = [
            "| v0.1 | abc | smoke | 2026-01-10 | closed | 0.90 | 70.0 % | v0.1--2026-01-10 |",
        ]
        self._write_index(tmp_path, rows_data)
        base_dir = tmp_path / "v0.1--2026-01-10"
        base_dir.mkdir()

        result = find_base_dir(tmp_path, batch_type="smoke", version="v0.2")
        assert result == base_dir

    def test_revoked_ignored(self, tmp_path):
        rows_data = [
            "| v0.1 | abc | smoke | 2026-01-10 | revoked | 0.90 | 70.0 % | v0.1--2026-01-10 |",
        ]
        self._write_index(tmp_path, rows_data)
        result = find_base_dir(tmp_path, batch_type="smoke", version="v0.2")
        assert result is None

    def test_wrong_batch_type_ignored(self, tmp_path):
        rows_data = [
            "| v0.1 | abc | full | 2026-01-10 | closed | 0.90 | 70.0 % | v0.1--2026-01-10 |",
        ]
        self._write_index(tmp_path, rows_data)
        # Ищем базу smoke → full не подходит
        result = find_base_dir(tmp_path, batch_type="smoke", version="v0.2")
        assert result is None

    def test_same_version_ignored(self, tmp_path):
        rows_data = [
            "| v0.1 | abc | smoke | 2026-01-10 | closed | 0.90 | 70.0 % | v0.1--2026-01-10 |",
        ]
        self._write_index(tmp_path, rows_data)
        result = find_base_dir(tmp_path, batch_type="smoke", version="v0.1")
        assert result is None

    def test_nonexistent_dir_returns_none(self, tmp_path):
        rows_data = [
            "| v0.1 | abc | smoke | 2026-01-10 | closed | 0.90 | 70.0 % | v0.1--2026-01-10 |",
        ]
        self._write_index(tmp_path, rows_data)
        # Каталог НЕ создан → None
        result = find_base_dir(tmp_path, batch_type="smoke", version="v0.2")
        assert result is None

    def test_two_candidates_later_date_wins(self, tmp_path):
        rows_data = [
            "| v0.1 | a | smoke | 2026-01-10 | closed | 0.90 | 70.0 % | v0.1--2026-01-10 |",
            "| v0.2 | b | smoke | 2026-01-12 | closed | 0.85 | 50.0 % | v0.2--2026-01-12 |",
        ]
        self._write_index(tmp_path, rows_data)
        d1 = tmp_path / "v0.2--2026-01-12"
        d1.mkdir()

        result = find_base_dir(tmp_path, batch_type="smoke", version="v0.3")
        assert result == d1

    def test_equal_date_k_lexicographically_later_wins(self, tmp_path):
        """При одинаковой дате K побеждает лексикографически (v0.2 > v0.1)."""
        rows_data = [
            "| v0.1 | a | smoke | 2026-01-10 | closed | 0.90 | 70.0 % | v0.1--2026-01-10 |",
            "| v0.2 | b | smoke | 2026-01-10 | closed | 0.85 | 50.0 % | v0.2--2026-01-10 |",
        ]
        self._write_index(tmp_path, rows_data)
        d2 = tmp_path / "v0.2--2026-01-10"
        d2.mkdir()

        result = find_base_dir(tmp_path, batch_type="smoke", version="v0.3")
        assert result == d2


# ═══════════ Тест 3: has_noise_repeats ─────────────────═══


class TestHasNoiseRepeats:
    """has_noise_repeats: --r2/--r3 суффиксы."""

    def test_no_noise(self, tmp_path):
        bd = tmp_path / "batch"
        bd.mkdir()
        gd = bd / "p/run--ru2en--gloss"
        gd.mkdir(parents=True)
        (_, md) = _grade_fm()
        (gd / "grade.md").write_text(md, encoding="utf-8")
        assert has_noise_repeats(bd) is False

    def test_r2_present(self, tmp_path):
        bd = tmp_path / "batch"
        bd.mkdir()
        gd = bd / "p/run--ru2en--gloss--r2"
        gd.mkdir(parents=True)
        (_, md) = _grade_fm()
        (gd / "grade.md").write_text(md, encoding="utf-8")
        assert has_noise_repeats(bd) is True

    def test_r3_present(self, tmp_path):
        bd = tmp_path / "batch"
        bd.mkdir()
        gd = bd / "p/run--ru2en--gloss--r3"
        gd.mkdir(parents=True)
        (_, md) = _grade_fm()
        (gd / "grade.md").write_text(md, encoding="utf-8")
        assert has_noise_repeats(bd) is True


# ═══════════ Тест 3: close_batch без базы ─────────────────═══


class TestCloseBatchNoBase:
    """Тест 3: закрытие без базы → closed=True, status 'closed',
       summary.md без preliminary:true (preliminary: false), compare.md содержит 'no base',
       hashes.json создан, INDEX.md содержит строку с версией и статусом closed,
       qi_agg в строке = среднее по представителям (3 знака)."""

    def test_close_without_base(self, tmp_path):
        bd = _mkbatch(tmp_path, version="test-close-no-base", batch_type="smoke",
                      grades=[
                          {"run_id": "dom/p1--ru2en--gloss", "pair": "dom/p1",
                           "direction": "ru2en", "glossary": True, "repeat": 1,
                           "qi_agg": 0.90, "verdict": "PASS"},
                          {"run_id": "dom/p1--ru2en--nogloss", "pair": "dom/p1",
                           "direction": "ru2en", "glossary": False, "repeat": 1,
                           "qi_agg": 0.85, "verdict": "PASS"},
                          {"run_id": "dom/q1--en2ru--gloss", "pair": "dom/q1",
                           "direction": "en2ru", "glossary": True, "repeat": 1,
                           "qi_agg": 0.95, "verdict": "PASS"},
                      ])

        result = close_batch(tmp_path, bd)

        assert result["closed"] is True
        assert result["status"] == "closed"
        assert result["base"] is None

        # summary.md: preliminary: false (не true)
        summary_content = (bd / "summary.md").read_text(encoding="utf-8")
        assert "preliminary: false" in summary_content

        # compare.md: 'no base'
        compare_content = (bd / "compare.md").read_text(encoding="utf-8")
        assert "no base" in compare_content

        # hashes.json существует
        assert (bd / "hashes.json").exists()

        # INDEX.md содержит строку с версией и closed
        index_path = tmp_path / "INDEX.md"
        assert index_path.exists()
        index_text = index_path.read_text(encoding="utf-8")
        assert "test-close-no-base" in index_text
        assert "| closed |" in index_text

        # qi_agg: среднее трёх PASS = (0.90+0.85+0.95)/3 = 0.900
        assert "0.900" in index_text


# ═══════════ Тест 4: batch_valid=False → invalid ─────────────────═══


class TestCloseBatchInvalid:
    """Тест 4: batch_valid=False → статус invalid в INDEX, hashes есть."""

    def test_invalid_status(self, tmp_path):
        bd = _mkbatch(tmp_path, version="test-invalid", batch_type="smoke",
                      batch_valid=False,
                      grades=[
                          {"run_id": "dom/p1--ru2en--gloss", "pair": "dom/p1",
                           "direction": "ru2en", "glossary": True, "repeat": 1,
                           "qi_agg": 0.90, "verdict": "PASS"},
                      ])

        result = close_batch(tmp_path, bd)

        assert result["closed"] is True
        assert result["status"] == "invalid"

        assert (bd / "hashes.json").exists()
        index_text = (tmp_path / "INDEX.md").read_text(encoding="utf-8")
        assert "| invalid |" in index_text


# ═══════════ Тест 5: noise refusal and retry ─────────────────═══


class TestCloseBatchNoiseRefuseAndRetry:
    """Тест 5: база с регрессией QI_agg на 0.06 → cmp noise_trigger непустой,
       в batch нет r2/r3 → closed=False, needs_noise содержит пару,
       hashes.json НЕ создан, INDEX НЕ содержит строку;
       затем создаём --r2 каталоги (grade.md продублирован с изменённым run_id/repeat),
       close снова → closed=True."""

    def test_refuse_and_retry(self, tmp_path):
        # Базовый батч с датой 2026-01-10
        base_v0 = _mkbatch(tmp_path, version="v0-base", batch_type="smoke",
                           batch_valid=True, date_utc="2026-01-10",
                           grades=[
                               {"run_id": "dom/p1--ru2en--gloss", "pair": "dom/p1",
                                "direction": "ru2en", "glossary": True, "repeat": 1,
                                "qi_agg": 0.90, "verdict": "PASS"},
                               {"run_id": "dom/p1--ru2en--nogloss", "pair": "dom/p1",
                                "direction": "ru2en", "glossary": False, "repeat": 1,
                                "qi_agg": 0.88, "verdict": "PASS"},
                           ])
        from testbed.eval.verify_batch import (
            write_hashes, append_index, render_index_row,
        )
        write_hashes(base_v0)

        # Пишем INDEX с правильным именем каталога (соответствует директории на диске)
        idx_row_v0 = render_index_row(version="v0-base", rev="base01", batch_type="smoke",
                                      date_utc="2026-01-10", status="closed",
                                      qi_agg=0.89, pass_share=1.0,
                                      dir_name="v0-base--2026-01-10")
        (tmp_path / "INDEX.md").write_text(
            "# INDEX\n\n| version | rev | type | date | status | qi_agg | pass_share | dir |\n"
            "|---|---|---|---|---|---|---|---|\n"
            f"{idx_row_v0}\n",
            encoding="utf-8",
        )

        # --- Текущий батч с регрессией (−0.06 для пары) ---
        cur_v1_bd = _mkbatch(tmp_path, version="v1-regress", batch_type="smoke",
                             batch_valid=True,
                             grades=[
                                 {"run_id": "dom/p1--ru2en--gloss", "pair": "dom/p1",
                                  "direction": "ru2en", "glossary": True, "repeat": 1,
                                  "qi_agg": 0.84, "verdict": "PASS"},
                                 {"run_id": "dom/p1--ru2en--nogloss", "pair": "dom/p1",
                                  "direction": "ru2en", "glossary": False, "repeat": 1,
                                  "qi_agg": 0.80, "verdict": "PASS"},
                             ])

        # Первый close → отказ
        result1 = close_batch(tmp_path, cur_v1_bd)

        assert result1["closed"] is False
        assert "dom/p1--ru2en--gloss" in result1["needs_noise"]
        assert "dom/p1--ru2en--nogloss" in result1["needs_noise"]
        # hashes.json НЕ создан
        assert not (cur_v1_bd / "hashes.json").exists()
        # INDEX НЕ содержит строку v1-regress
        assert "v1-regress" not in (tmp_path / "INDEX.md").read_text()

        # --- Добавляем шумовые повторы --r2 ---
        r2_gloss_fm, r2_gloss_md = _grade_fm(
            run_id="dom/p1--ru2en--gloss--r2", repeat=2,
            qi_agg=0.92, verdict="PASS", valid=True, fail_reason=None, I=1,
            T=0.98, M=0.96, QI_diag=0.92, QI_agg=0.92)
        r2_gloss_dir = cur_v1_bd / "dom/p1--ru2en--gloss--r2"
        r2_gloss_dir.mkdir(parents=True)
        (r2_gloss_dir / "grade.md").write_text(r2_gloss_md, encoding="utf-8")

        r2_nogloss_fm, r2_nogloss_md = _grade_fm(
            run_id="dom/p1--ru2en--nogloss--r2", repeat=2,
            qi_agg=0.91, verdict="PASS", valid=True, fail_reason=None, I=1,
            T=0.97, M=0.95, QI_diag=0.91, QI_agg=0.91)
        r2_nogloss_dir = cur_v1_bd / "dom/p1--ru2en--nogloss--r2"
        r2_nogloss_dir.mkdir(parents=True)
        (r2_nogloss_dir / "grade.md").write_text(r2_nogloss_md, encoding="utf-8")

        # Повторный close → должен закрыться (has_noise_repeats снимает отказ)
        result2 = close_batch(tmp_path, cur_v1_bd)

        assert result2["closed"] is True
        assert result2["status"] == "closed"
        assert (cur_v1_bd / "hashes.json").exists()


# ═══════════ Тест 6: уже есть r2 каталог ─────────────────═══


class TestHasNoiseAlreadyPresent:
    """Тест 6: уже есть r2 каталог и noise_trigger → закрывает
    (has_noise_repeats снимает отказ)."""

    def test_existing_r2_closes(self, tmp_path):
        # Базовый батч
        base_v0 = _mkbatch(tmp_path, version="v0-base", batch_type="smoke",
                           batch_valid=True, date_utc="2026-01-10",
                           grades=[
                               {"run_id": "dom/p1--ru2en--gloss", "pair": "dom/p1",
                                "direction": "ru2en", "glossary": True, "repeat": 1,
                                "qi_agg": 0.90, "verdict": "PASS"},
                           ])
        from testbed.eval.verify_batch import write_hashes, render_index_row
        write_hashes(base_v0)
        idx_row_v0 = render_index_row(version="v0-base", rev="base01", batch_type="smoke",
                                      date_utc="2026-01-10", status="closed",
                                      qi_agg=0.90, pass_share=1.0,
                                      dir_name="v0-base--2026-01-10")
        (tmp_path / "INDEX.md").write_text(
            "# INDEX\n\n| version | rev | type | date | status | qi_agg | pass_share | dir |\n"
            "|---|---|---|---|---|---|---|---|\n"
            f"{idx_row_v0}\n",
            encoding="utf-8",
        )

        # Текущий батч с низким QI + уже существующий --r2
        cur_v1_bd = _mkbatch(tmp_path, version="v1-r2", batch_type="smoke",
                             batch_valid=True,
                             grades=[
                                 {"run_id": "dom/p1--ru2en--gloss", "pair": "dom/p1",
                                  "direction": "ru2en", "glossary": True, "repeat": 1,
                                  "qi_agg": 0.80, "verdict": "PASS"},
                             ])

        # Уже есть --r2 каталог
        r2_fm, r2_md = _grade_fm(
            run_id="dom/p1--ru2en--gloss--r2", repeat=2,
            qi_agg=0.95, verdict="PASS", valid=True, fail_reason=None, I=1,
            T=0.98, M=0.96, QI_diag=0.95, QI_agg=0.95)
        r2_dir = cur_v1_bd / "dom/p1--ru2en--gloss--r2"
        r2_dir.mkdir(parents=True)
        (r2_dir / "grade.md").write_text(r2_md, encoding="utf-8")

        result = close_batch(tmp_path, cur_v1_bd)
        assert result["closed"] is True
        assert result["status"] == "closed"


# ═══════════ Тест 7: verify_batch после изменения summary ───────────────


class TestHashesAfterModification:
    """Тест 7: hashes.json покрывает финальные summary.md/compare.md
    (измени summary.md после close → verify_batch.verify_batch
    → changed содержит summary.md)."""

    def test_changed_summary_detected(self, tmp_path):
        from testbed.eval.verify_batch import verify_batch

        bd = _mkbatch(tmp_path, version="test-hash-check", batch_type="smoke",
                      grades=[
                          {"run_id": "dom/p1--ru2en--gloss", "pair": "dom/p1",
                           "direction": "ru2en", "glossary": True, "repeat": 1,
                           "qi_agg": 0.90, "verdict": "PASS"},
                      ])

        close_batch(tmp_path, bd)
        assert (bd / "hashes.json").exists()

        # Изменяем summary.md
        (bd / "summary.md").write_text(
            "## Summary\n\nИзменённый контент\n", encoding="utf-8")

        result = verify_batch(bd)
        assert result["ok"] is False
        assert "summary.md" in result["changed"]


# ═══════════ Тест 8: addendum_*.md не extra ───────────────────═


class TestAddendumNotExtra:
    """Тест 8: addendum_*.md в корне после hashes → verify ok (не extra)."""

    def test_addendum_is_ok(self, tmp_path):
        from testbed.eval.verify_batch import verify_batch

        bd = _mkbatch(tmp_path, version="test-addendum", batch_type="smoke",
                      grades=[
                          {"run_id": "dom/p1--ru2en--gloss", "pair": "dom/p1",
                           "direction": "ru2en", "glossary": True, "repeat": 1,
                           "qi_agg": 0.90, "verdict": "PASS"},
                      ])

        close_batch(tmp_path, bd)

        # Добавляем addendum_*.md
        (bd / "addendum_notes.md").write_text("review note\n", encoding="utf-8")

        result = verify_batch(bd)
        assert result["ok"] is True
        assert "addendum_notes.md" not in result.get("extra", [])


# ═══════════ Тест 9: повторный close_batch ───────────────────═


class TestRepeatedClose:
    """Тест 9: повторный close_batch того же batch → вторая строка в INDEX.

    Повторное закрытие — аномалия, но не падает: дописывает вторую строку в INDEX.
    """

    def test_duplicate_index_entry(self, tmp_path):
        # Создаём batch и закрываем его один раз
        bd = _mkbatch(tmp_path, version="dup-test", batch_type="smoke",
                      grades=[
                          {"run_id": "dom/p1--ru2en--gloss", "pair": "dom/p1",
                           "direction": "ru2en", "glossary": True, "repeat": 1,
                           "qi_agg": 0.90, "verdict": "PASS"},
                      ])

        result1 = close_batch(tmp_path, bd)
        assert result1["closed"] is True
        assert result1["status"] == "closed"

        # Подсчёт строк версии до повтора
        text_before = (tmp_path / "INDEX.md").read_text()
        v_count_before = text_before.count("dup-test")

        # Второй closeBatch того же batch — перезаписывает hashes.json,
        # дописывает ещё одну строку
        result2 = close_batch(tmp_path, bd)

        assert result2["closed"] is True
        assert result2["status"] == "closed"

        text_after = (tmp_path / "INDEX.md").read_text()
        v_count_after = text_after.count("dup-test")
        # Должно быть больше — новая строка дописана
        assert v_count_after > v_count_before, \
            "повторный close должен добавить новую строку в INDEX"


# ═══════════ Тест 10: pass_share ─────────────────═══


class TestPassShare:
    """Тест 10: pass_share: 2 представителя PASS и 1 FAIL → ≈ 0.667 в агрегате."""

    def test_pass_share_approx_2_3(self, tmp_path):
        bd = _mkbatch(tmp_path, version="share-test", batch_type="smoke",
                      batch_valid=True,
                      grades=[
                          {"run_id": "dom/p1--ru2en--gloss", "pair": "dom/p1",
                           "direction": "ru2en", "glossary": True, "repeat": 1,
                           "qi_agg": 0.95, "verdict": "PASS"},
                          {"run_id": "dom/p1--ru2en--nogloss", "pair": "dom/p1",
                           "direction": "ru2en", "glossary": False, "repeat": 1,
                           "qi_agg": 0.90, "verdict": "PASS"},
                          {"run_id": "dom/q1--en2ru--gloss", "pair": "dom/q1",
                           "direction": "en2ru", "glossary": True, "repeat": 1,
                           "qi_agg": 0.50, "verdict": "FAIL", "fail_reason": "qi",
                           "valid": False, "I": 0, "T": 0.0, "M": 0.0,
                           "QI_diag": 0.0, "critical": 2, "major": 1,
                           "blocks.A.score": "0/6"},
                      ])

        result = close_batch(tmp_path, bd)

        # 2 PASS out of 3 → 2/3 ≈ 0.667
        assert abs(result["pass_share"] - 2.0 / 3.0) < 0.001

        # Индексная строка должна содержать примерно 66.7 %
        index_text = (tmp_path / "INDEX.md").read_text()
        assert "66.7 %" in index_text


# ═══════════ Дополнительная проверка: noise_trigger пуст без базы ──


class TestNoiseTriggerNoBase:
    """Шум не срабатывает без базы — compare returns no base, noise_trigger пуст."""

    def test_no_noise_trigger_without_base(self, tmp_path):
        bd = _mkbatch(tmp_path, version="test-no-noise", batch_type="smoke",
                      grades=[
                          {"run_id": "dom/p1--ru2en--gloss", "pair": "dom/p1",
                           "direction": "ru2en", "glossary": True, "repeat": 1,
                           "qi_agg": 0.90, "verdict": "PASS"},
                      ])

        result = close_batch(tmp_path, bd)

        assert result["closed"] is True
        # noise_trigger пуст при отсутствии базы
        assert result["noise_trigger"] == []
        assert (bd / "hashes.json").exists()
