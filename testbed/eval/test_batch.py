# -*- coding: utf-8 -*-
"""Тесты модуля batch.py -- планировщик батчей и вспомогательные функции."""

import pytest
from pathlib import Path

from testbed.eval.batch import (
    SMOKE_MATRIX,
    SMOKE_EXPECTED,
    PlannedRun,
    make_run_id,
    plan_batch,
    smoke_coverage,
    batch_dir_name,
    next_batch_dir,
    plan_noise_repeats,
    select_representatives,
)
from testbed.eval.manifest import ManifestRow

# ──────────────────── фикстуры ────────────────────

_MIXED_ROWS = [
    ManifestRow(domain="programming", pair="05-objects", ru=1, en=1,
                no_reference=0, directions=["ru2en", "en2ru"]),
    ManifestRow(domain="ai-ml", pair="03-finetuning-training-loop", ru=0, en=1,
                no_reference=1, directions=["en2ru"]),
]

# Полностью покрытый smoke: 7 строк, все 8 пар-направлений из SMOKE_MATRIX
_FULLY_COVERED_SMOKE_ROWS = [
    ManifestRow(domain="programming", pair="05-objects", ru=1, en=1,
                no_reference=0, directions=["ru2en", "en2ru"]),
    ManifestRow(domain="programming", pair="04-functions", ru=1, en=1,
                no_reference=0, directions=["ru2en"]),
    ManifestRow(domain="ai-ml", pair="03-finetuning-training-loop", ru=0, en=1,
                no_reference=1, directions=["en2ru"]),
    ManifestRow(domain="electronics", pair="09-mqtt-connect-internet", ru=1, en=1,
                no_reference=0, directions=["ru2en"]),
    ManifestRow(domain="networks-security", pair="04-iptables-logging", ru=1, en=1,
                no_reference=0, directions=["ru2en"]),
    ManifestRow(domain="electronics", pair="02-arduino-serial", ru=0, en=1,
                no_reference=1, directions=["en2ru"]),
    ManifestRow(domain="math-statistics", pair="13-r-viz-relationships", ru=1, en=1,
                no_reference=0, directions=["ru2en"]),
]

# Smoke-ряды без electronics/02-arduino-serial (пропущенная пара)
_SMOKES_MISSING_ARDUINO = []
for r in _FULLY_COVERED_SMOKE_ROWS:
    if r.pair != "02-arduino-serial":
        _SMOKES_MISSING_ARDUINO.append(r)


class TestMakeRunId:
    def test_basic_gloss(self):
        rid = make_run_id("domain/pair", "ru2en", True)
        assert rid == "domain/pair--ru2en--gloss"

    def test_basic_nogloss(self):
        rid = make_run_id("domain/pair", "en2ru", False)
        assert rid == "domain/pair--en2ru--nogloss"

    def test_repeat_r2(self):
        rid = make_run_id("d/p", "ru2en", True, repeat=2)
        assert rid == "d/p--ru2en--gloss--r2"

    def test_repeat_r3(self):
        rid = make_run_id("d/p", "en2ru", False, repeat=3)
        assert rid == "d/p--en2ru--nogloss--r3"


class TestPlanBatchFull:
    def test_full_three_rows_two_bilingual_one_enonly(self):
        """Две двуязычные + одна en-only --> 2*2*2 + 1*1*2 = 10 планов.

        Порядок: gloss прежде nogloss, строки по порядку манифеста.
        Все run_id уникальны.
        """
        rows = [
            ManifestRow(domain="programming", pair="05-objects", ru=1, en=1,
                        no_reference=0, directions=["ru2en", "en2ru"]),
            ManifestRow(domain="electronics", pair="09-mqtt", ru=1, en=1,
                        no_reference=0, directions=["ru2en", "en2ru"]),
            ManifestRow(domain="ai-ml", pair="03-finetuning", ru=0, en=1,
                        no_reference=1, directions=["en2ru"]),
        ]
        result = plan_batch(rows, "full")
        assert len(result) == 10

        ids = [r.run_id for r in result]
        assert len(ids) == len(set(ids))

        # Двуязычная 1: 4 плана (2 направления * 2 условия), gloss прежде nogloss
        assert result[0].run_id == "programming/05-objects--ru2en--gloss"
        assert result[0].glossary is True
        assert result[0].pair == "programming/05-objects"
        assert result[0].direction == "ru2en"
        assert result[1].run_id == "programming/05-objects--ru2en--nogloss"
        assert result[1].glossary is False
        assert result[2].run_id == "programming/05-objects--en2ru--gloss"
        assert result[2].glossary is True
        assert result[3].run_id == "programming/05-objects--en2ru--nogloss"
        assert result[3].glossary is False

        # Двуязычная 2: 4 плана
        assert result[4].run_id == "electronics/09-mqtt--ru2en--gloss"
        assert result[4].glossary is True
        assert result[7].run_id == "electronics/09-mqtt--en2ru--nogloss"
        assert result[7].glossary is False

        # En-only: 2 плана
        assert result[8].run_id == "ai-ml/03-finetuning--en2ru--gloss"
        assert result[8].glossary is True
        assert result[9].run_id == "ai-ml/03-finetuning--en2ru--nogloss"
        assert result[9].glossary is False


class TestPlanBatchSmoke:
    def test_smoke_all_present(self):
        """Все 8 пар-направлений присутствуют --> ровно 16 планов."""
        result = plan_batch(_FULLY_COVERED_SMOKE_ROWS, "smoke")

        assert len(result) == 16

        # Все run_id уникальны
        ids = [r.run_id for r in result]
        assert len(ids) == len(set(ids))

        # Каждый run_id содержит --gloss или --nogloss; нет --r2/--r3 повторов
        for rid in ids:
            assert "--gloss" in rid or "--nogloss" in rid
            assert "--r2" not in rid and "--r3" not in rid

        # Все пары-направления из SMOKE_MATRIX представлены
        covered = {(r.pair, r.direction) for r in result}
        expected = set(SMOKE_MATRIX)
        assert covered == expected

        # Каждое направление встречается дважды (gloss + nogloss)
        for pair, direction in SMOKE_MATRIX:
            matching = [r for r in result
                        if r.pair == pair and r.direction == direction]
            assert len(matching) == 2
            gloss_runs = [r for r in matching if r.glossary]
            no_gloss_runs = [r for r in matching if not r.glossary]
            assert len(gloss_runs) == 1
            assert len(no_gloss_runs) == 1

    def test_smoke_missing_row(self):
        """Нет electronics/02-arduino-serial --> 14 планов."""
        result = plan_batch(_SMOKES_MISSING_ARDUINO, "smoke")

        assert len(result) == 14

        # Проверяем отсутствие arduino
        for r in result:
            assert r.pair != "electronics/02-arduino-serial"


class TestPlanBatchTargeted:
    def test_targeted_subset(self):
        """targeted с подмножеством пар."""
        rows = _FULLY_COVERED_SMOKE_ROWS
        result = plan_batch(rows, "targeted",
                            targeted_pairs=["programming/05-objects"])

        # Только эта пара, оба направления * 2 условия = 4
        assert len(result) == 4
        for r in result:
            assert r.pair == "programming/05-objects"

        # Оба направления
        dirs = {r.direction for r in result}
        assert dirs == {"ru2en", "en2ru"}

        # gloss + nogloss
        gloss_count = sum(1 for r in result if r.glossary)
        no_gloss_count = sum(1 for r in result if not r.glossary)
        assert gloss_count == 2
        assert no_gloss_count == 2

    def test_targeted_empty_raises(self):
        """Пустой targeted_pairs --> ValueError."""
        with pytest.raises(ValueError, match="пустой"):
            plan_batch(_MIXED_ROWS, "targeted", targeted_pairs=[])

    def test_unknown_type_raises(self):
        """Неизвестный batch_type --> ValueError."""
        with pytest.raises(ValueError):
            plan_batch(_MIXED_ROWS, "phantom")


class TestBatchDirName:
    def test_basic(self):
        name = batch_dir_name("v1", "2026-01-15")
        assert name == "v1--2026-01-15"

    def test_invalid_version(self):
        with pytest.raises(ValueError):
            batch_dir_name("invalid version!", "2026-01-15")
        with pytest.raises(ValueError):
            batch_dir_name("has.dot", "2026-01-15")
        with pytest.raises(ValueError):
            batch_dir_name("INVALID", "2026-01-15")

    def test_invalid_date(self):
        with pytest.raises(ValueError):
            batch_dir_name("v1", "2026-1-15")
        with pytest.raises(ValueError):
            batch_dir_name("v1", "20260115")
        with pytest.raises(ValueError):
            batch_dir_name("v1", "Jan 15, 2026")

    def test_valid_extreme(self):
        name = batch_dir_name("a-b-c", "2000-12-31")
        assert name == "a-b-c--2000-12-31"


class TestNextBatchDir:
    def test_new_dir(self, tmp_path):
        runs_root = tmp_path / "runs"
        runs_root.mkdir()
        p = next_batch_dir(runs_root, "v1", "2026-01-15")
        assert p == runs_root / "v1--2026-01-15"
        assert not p.exists()

    def test_existing_suffix_2(self, tmp_path):
        runs_root = tmp_path / "runs"
        runs_root.mkdir()
        base = runs_root / "v1--2026-01-15"
        base.mkdir()

        p = next_batch_dir(runs_root, "v1", "2026-01-15")
        assert p == runs_root / "v1--2026-01-15--2"
        assert not p.exists()

    def test_existing_suffix_3(self, tmp_path):
        runs_root = tmp_path / "runs"
        runs_root.mkdir()
        (runs_root / "v1--2026-01-15").mkdir()
        (runs_root / "v1--2026-01-15--2").mkdir()

        p = next_batch_dir(runs_root, "v1", "2026-01-15")
        assert p == runs_root / "v1--2026-01-15--3"

    def test_does_not_overwrite(self, tmp_path):
        """next_batch_dir не перезаписывает существующий каталог."""
        runs_root = tmp_path / "runs"
        runs_root.mkdir()
        existing = runs_root / "v1--2026-01-01"
        existing.mkdir()

        target2 = runs_root / "v1--2026-01-01--2"
        target2.mkdir()

        p = next_batch_dir(runs_root, "v1", "2026-01-01")
        assert p == runs_root / "v1--2026-01-01--3"


class TestSmokeCoverage:
    def test_fully_covered(self):
        result = smoke_coverage(_FULLY_COVERED_SMOKE_ROWS)
        assert result["complete"] is True
        assert result["missing"] == []

    def test_missing_arduino(self):
        result = smoke_coverage(_SMOKES_MISSING_ARDUINO)
        assert result["complete"] is False
        missing_pairs = {m[0] for m in result["missing"]}
        assert "electronics/02-arduino-serial" in missing_pairs
        assert len(result["missing"]) >= 1

    def test_all_missing(self):
        """Нулевые строки --> все пропущены."""
        result = smoke_coverage([])
        assert result["complete"] is False
        assert len(result["missing"]) == len(SMOKE_MATRIX)


class TestPlanNoiseRepeats:
    def test_basic_trigger(self):
        """2 прогона pair A (gloss+nogloss r1) + trigger ['A'] --> +4 (r2,r3 x gloss/nogloss)."""
        first_pass = [
            PlannedRun(run_id="dom/a--ru2en--gloss", pair="dom/a", direction="ru2en",
                       glossary=True, repeat=1),
            PlannedRun(run_id="dom/a--ru2en--nogloss", pair="dom/a", direction="ru2en",
                       glossary=False, repeat=1),
        ]
        result = plan_noise_repeats(first_pass, ["dom/a"])

        assert len(result) == 4
        run_ids = {r.run_id for r in result}
        assert "dom/a--ru2en--gloss--r2" in run_ids
        assert "dom/a--ru2en--gloss--r3" in run_ids
        assert "dom/a--ru2en--nogloss--r2" in run_ids
        assert "dom/a--ru2en--nogloss--r3" in run_ids

    def test_no_trigger(self):
        """trigger на неизвестный pair --> []."""
        first_pass = [
            PlannedRun(run_id="A--ru2en--gloss", pair="A", direction="ru2en",
                       glossary=True, repeat=1),
        ]
        result = plan_noise_repeats(first_pass, ["unknown_pair"])
        assert result == []

    def test_empty_trigger(self):
        """Пустой trigger --> []."""
        first_pass = [
            PlannedRun(run_id="A--ru2en--gloss", pair="A", direction="ru2en",
                       glossary=True, repeat=1),
        ]
        result = plan_noise_repeats(first_pass, [])
        assert result == []

    def test_repeat_already_present(self):
        """Повторный вызов с уже присутствующими r2 -- r2 не дублируется."""
        first_pass = [
            PlannedRun(run_id="dom/a--ru2en--gloss", pair="dom/a", direction="ru2en",
                       glossary=True, repeat=1),
            PlannedRun(run_id="dom/a--ru2en--gloss--r2", pair="dom/a", direction="ru2en",
                       glossary=True, repeat=2),
            PlannedRun(run_id="dom/a--ru2en--nogloss", pair="dom/a", direction="ru2en",
                       glossary=False, repeat=1),
        ]
        # r2 уже есть, поэтому --gloss добавляется только r3
        result = plan_noise_repeats(first_pass, ["dom/a"])

        run_ids = {r.run_id for r in result}
        assert "dom/a--ru2en--gloss--r3" in run_ids
        assert "dom/a--ru2en--nogloss--r2" in run_ids
        assert "dom/a--ru2en--nogloss--r3" in run_ids
        # r2 для gloss уже есть -- не дублируется
        assert "dom/a--ru2en--gloss--r2" not in run_ids
        assert len(result) == 3

    def test_skip_non_repeat_one(self):
        """Планы с repeat > 1 пропускаются (только r1 --> r2,r3)."""
        first_pass = [
            PlannedRun(run_id="A--ru2en--gloss--r2", pair="A", direction="ru2en",
                       glossary=True, repeat=2),
            PlannedRun(run_id="A--ru2en--gloss--r3", pair="A", direction="ru2en",
                       glossary=True, repeat=3),
        ]
        result = plan_noise_repeats(first_pass, ["A"])
        assert result == []


class TestSelectRepresentatives:
    def test_group_three_median(self):
        """Группа r1..r3 QI 0.8, 0.95, 0.9 --> представитель с медианным QI = 0.9 (r3)."""
        runs = [
            {"pair": "A", "direction": "ru2en", "glossary": True,
             "repeat": 1, "QI_agg": 0.8},
            {"pair": "A", "direction": "ru2en", "glossary": True,
             "repeat": 2, "QI_agg": 0.95},
            {"pair": "A", "direction": "ru2en", "glossary": True,
             "repeat": 3, "QI_agg": 0.9},
        ]
        reps = select_representatives(runs)
        assert len(reps) == 1
        # Медиана [0.8, 0.9, 0.95] = 0.9, это r3
        assert reps[0]["repeat"] == 3
        assert reps[0]["QI_agg"] == 0.9

    def test_group_two_larger_median(self):
        """Группа из 2 (0.8, 0.9) --> 0.9 (большая из двух средних)."""
        runs = [
            {"pair": "A", "direction": "ru2en", "glossary": True,
             "repeat": 1, "QI_agg": 0.8},
            {"pair": "A", "direction": "ru2en", "glossary": True,
             "repeat": 2, "QI_agg": 0.9},
        ]
        reps = select_representatives(runs)
        assert len(reps) == 1
        assert reps[0]["repeat"] == 2
        assert reps[0]["QI_agg"] == 0.9

    def test_group_single(self):
        """Группа из 1 --> она же."""
        runs = [
            {"pair": "A", "direction": "ru2en", "glossary": True,
             "repeat": 1, "QI_agg": 0.85},
        ]
        reps = select_representatives(runs)
        assert len(reps) == 1
        assert reps[0]["repeat"] == 1
        assert reps[0]["QI_agg"] == 0.85

    def test_equal_qi_smaller_repeat_even_group(self):
        """Чётная группа: одинаковые QI_agg --> меньший repeat."""
        runs = [
            {"pair": "A", "direction": "ru2en", "glossary": True,
             "repeat": 2, "QI_agg": 0.7},
            {"pair": "A", "direction": "ru2en", "glossary": True,
             "repeat": 1, "QI_agg": 0.7},
        ]
        reps = select_representatives(runs)
        assert len(reps) == 1
        assert reps[0]["repeat"] == 1

    def test_equal_qi_smaller_repeat_odd_group(self):
        """При равных QI_agg в группе из 3: после сортировки median - средний."""
        runs = [
            {"pair": "A", "direction": "ru2en", "glossary": True,
             "repeat": 1, "QI_agg": 0.9},
            {"pair": "A", "direction": "ru2en", "glossary": True,
             "repeat": 2, "QI_agg": 0.9},
            {"pair": "A", "direction": "ru2en", "glossary": True,
             "repeat": 3, "QI_agg": 0.9},
        ]
        reps = select_representatives(runs)
        assert len(reps) == 1
        # После сортировки по (QI, repeat): [(0.9, 1), (0.9, 2), (0.9, 3)]
        # Средний индекс = 1 --> repeat=2
        assert reps[0]["repeat"] == 2

    def test_mixed_groups_no_merge(self):
        """Разные gloss/direction не группируются вместе."""
        runs = [
            {"pair": "A", "direction": "ru2en", "glossary": True,
             "repeat": 1, "QI_agg": 0.8},
            {"pair": "A", "direction": "ru2en", "glossary": False,
             "repeat": 1, "QI_agg": 0.7},
            {"pair": "A", "direction": "en2ru", "glossary": True,
             "repeat": 1, "QI_agg": 0.9},
        ]
        reps = select_representatives(runs)
        assert len(reps) == 3

    def test_output_order_first_occurrence(self):
        """Порядок вывода = первые вхождения групп."""
        runs = [
            {"pair": "B", "direction": "ru2en", "glossary": True,
             "repeat": 1, "QI_agg": 0.5},
            {"pair": "A", "direction": "ru2en", "glossary": True,
             "repeat": 1, "QI_agg": 0.6},
            {"pair": "C", "direction": "ru2en", "glossary": True,
             "repeat": 1, "QI_agg": 0.7},
        ]
        reps = select_representatives(runs)
        assert len(reps) == 3
        assert reps[0]["pair"] == "B"
        assert reps[1]["pair"] == "A"
        assert reps[2]["pair"] == "C"

    def test_multiple_groups_mixed_sizes(self):
        """Смешанная группа: одна с повторами, другая без."""
        runs = [
            {"pair": "A", "direction": "ru2en", "glossary": True,
             "repeat": 1, "QI_agg": 0.8},
            {"pair": "A", "direction": "ru2en", "glossary": True,
             "repeat": 2, "QI_agg": 0.7},
            {"pair": "B", "direction": "ru2en", "glossary": True,
             "repeat": 1, "QI_agg": 0.9},
        ]
        reps = select_representatives(runs)
        assert len(reps) == 2
        # Группа A: 2 элемента, медиана (чётное) = больший QI --> 0.8 (r1)
        assert reps[0]["pair"] == "A"
        assert reps[0]["QI_agg"] == 0.8
        # Группа B: 1 элемент
        assert reps[1]["pair"] == "B"
        assert reps[1]["QI_agg"] == 0.9

    def test_empty_input(self):
        """Пустой список --> пустой результат."""
        assert select_representatives([]) == []
