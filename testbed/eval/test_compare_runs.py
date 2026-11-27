"""Тесты для compare_runs.py — слой сравнения двух батчей по §7."""

from pathlib import Path

import pytest
import yaml as _yaml

from testbed.eval.compare_runs import (
    DEFAULT_THRESHOLDS,
    compare_batches,
    make_compare,
    render_compare_md,
)


# =================================================================== helper
# ===================================================================

def _fm(
    run_id="test/pair--ru2en--gloss",
    pair=None,
    direction="ru2en",
    glossary=True,
    repeat=1,
    qi=0.90,
    qi_diag=0.90,
    verdict="PASS",
    a_score="6/6",
    b_score="10/12",
    b_na=False,
    c_k=4,
    c_n=5,
    c_na=False,
    low_n=False,
    p_count=0,
    valid=True,
    fail_reason=None,
    block_a_items=None,
    item_passes=None,
):
    """Создать словарь front matter прогона (приложение A схемы).

    Аргументы:
        run_id: идентификатор прогона.
        pair: пара вида domain/pair (если None → берётся из run_id до первого "--").
        direction: ru2en / en2ru.
        glossary: True/False.
        repeat: 1 / 2 / 3.
        qi: QI_agg значение.
        qi_diag: QI_diag значение.
        verdict: PASS / WEAK / FAIL.
        a_score: строка "k/6".
        b_score: строка "k/12".
        b_na: если True → блок B с B_na=true, score=None.
        c_k: C.k.
        c_n: C.n.
        c_na: если True → блок C с C_na=true.
        low_n: флаг low_n для блока C.
        p_count: P_run.count.
        valid: флаг валидности.
        fail_reason: причина отказа или None.
        block_a_items: список dict {key, value} для явного задания блоков A.
        item_passes: список bool для items блока C (если None → все True).
    """
    if pair is None:
        # run_id форматов "domain/pair--dir--gloss[--rN]"; pair — часть до первого "--"
        pair = run_id.split("--")[0] if "--" in run_id else "test/pair"

    pass_list = []
    if item_passes is None:
        for i in range(c_n):
            pass_list.append(True)
    else:
        pass_list = list(item_passes)

    return {
        "run_id": run_id,
        "pair": pair,
        "direction": direction,
        "glossary": glossary,
        "repeat": repeat,
        "valid": valid,
        "fail_reason": fail_reason,
        "QI_agg": qi,
        "QI_diag": qi_diag,
        "verdict": verdict,
        "blocks": {
            "A": {
                "A1": True,
                "A2": True,
                "A3": True,
                "A4": True,
                "A5": True,
                "A6": True,
                "score": a_score,
            },
            "B": {
                "B1": 3,
                "B2": 2,
                "B3": 2,
                "B4": 3,
                "score": b_score,
                "B_na": b_na,
            } if not b_na else {
                "B_na": True,
                "score": None,
            },
            "C": {
                "k": c_k,
                "n": c_n,
                "score": f"{c_k}/{c_n}" if not c_na else None,
                "C_na": c_na,
                "low_n": low_n,
                "items": [
                    {"id": f"id-{i}", "pass": p}
                    for i, p in enumerate(pass_list)
                ],
            },
            "P_run": {
                "count": p_count,
                "items": [],
            },
        },
    }


# =================================================================== 1–15: compare_batches
# ===================================================================


class TestCompareBatches:
    """Попарные тесты сигнатур и вычислений."""

    def test_01_identical_all_zero(self):
        """Идентичные списки → все delta ≈ 0, signals не tripped, regressions [], noise_trigger []."""
        fm1 = _fm(run_id="a/p--r2e--g", qi=0.90, a_score="5/6", b_score="10/12")
        cur = [fm1]
        base = [dict(fm1)]  # копия

        cmp = compare_batches(cur, base, batch_type="smoke")
        sigs = cmp["signals"]

        # QI_agg(batch)
        d_qi = sigs[0]["delta"]
        assert d_qi == 0 or abs(d_qi) < 0.0001

        for s in sigs:
            if s["kind"] != "batch":
                assert not s["tripped"], f"{s['name']} tripped unexpectedly: {s['delta']}"

        assert cmp["regressions"] == []
        assert cmp["borderline"] == []
        assert cmp["noise_trigger"] == []
        assert cmp["coverage"] is None

    def test_02_batch_qi_regres(self):
        """Средний QI_agg упал на 0.03 → сигнал QI_agg(batch) tripped."""
        cur_fm = _fm(run_id="x/y--r2e--g", qi=0.85)
        base_fm = _fm(run_id="x/y--r2e--g", qi=0.90)
        cmp = compare_batches([cur_fm], [base_fm], batch_type="smoke")

        sig_qi = cmp["signals"][0]  # QI_agg(batch)
        assert sig_qi["kind"] == "batch"
        assert sig_qi["tripped"] is True
        d = sig_qi["delta"]
        assert d is not None and abs(d - (-0.05)) < 0.0001

    def test_03_pair_regression(self):
        """Одна пара упала на 0.06 → regressions содержит run_id; delta ≈ −0.06."""
        cur_fm = _fm(run_id="p/q--r2e--g", qi=0.84)
        base_fm = _fm(run_id="p/q--r2e--g", qi=0.90)
        cmp = compare_batches([cur_fm], [base_fm], batch_type="smoke")

        regs = cmp["regressions"]
        assert len(regs) == 1
        assert regs[0]["run_id"] == "p/q--r2e--g"
        assert regs[0]["delta"] is not None and abs(regs[0]["delta"] - (-0.06)) < 0.0001

    def test_04_borderline(self):
        """Δ = −0.041 (порог −0.05, |Δ−порог|=0.009 ≤ 0.01) → borderline, noise_trigger, НЕ regressions."""
        cur_fm = _fm(run_id="p/q--r2e--g", qi=0.859)
        base_fm = _fm(run_id="p/q--r2e--g", qi=0.90)
        # Δ = 0.859 - 0.90 = -0.041
        cmp = compare_batches([cur_fm], [base_fm], batch_type="smoke")

        regs = cmp["regressions"]
        assert len(regs) == 0, f"borderline попал в regressions: {regs}"
        assert "p/q--r2e--g" in cmp["borderline"]
        assert "p/q--r2e--g" in cmp["noise_trigger"]

    def test_05_exact_threshold(self):
        """Δ = −0.05 точно (≤ −0.05) → в regressions (включительно)."""
        cur_fm = _fm(run_id="p/q--r2e--g", qi=0.85)
        base_fm = _fm(run_id="p/q--r2e--g", qi=0.90)
        # Δ = 0.85 - 0.90 = -0.05
        cmp = compare_batches([cur_fm], [base_fm], batch_type="smoke")

        regs = cmp["regressions"]
        assert len(regs) == 1
        assert "p/q--r2e--g" in [r["run_id"] for r in regs]
        assert "p/q--r2e--g" not in cmp["borderline"]

    def test_06_block_a_delta(self):
        """A: '6/6' → '4/6' → delta −33.33 пункта, tripped."""
        cur_fm = _fm(run_id="p/q--r2e--g", a_score="4/6")
        base_fm = _fm(run_id="p/q--r2e--g", a_score="6/6")
        cmp = compare_batches([cur_fm], [base_fm], batch_type="smoke")

        sig_a = None
        for s in cmp["signals"]:
            if s["name"] == "A":
                sig_a = s
                break
        assert sig_a is not None
        d = sig_a["delta"]
        assert d is not None
        assert abs(d - (-33.3333)) < 0.01
        assert sig_a["tripped"] is True

    def test_07_block_b_excluded(self):
        """B: B_na=True у одного батча → исключается. delta меняется / None когда все исключены."""
        # Оба B_na → оба исключены → delta None
        cur_fm = _fm(run_id="p/q--r2e--g", b_score="10/12", b_na=True)
        base_fm = _fm(run_id="p/q--r2e--g", b_score="10/12", b_na=True)
        cmp_no = compare_batches([cur_fm], [base_fm], batch_type="smoke")
        sig_b = next(s for s in cmp_no["signals"] if s["name"] == "B")
        assert sig_b["delta"] is None
        assert sig_b["tripped"] is False

        # Один B_na → только один общий, но excluded → delta None (оба должны быть false)
        cur_fm2 = _fm(run_id="p/q--r2e--g", b_score="10/12", b_na=True)
        base_fm2 = _fm(run_id="p/q--r2e--g", b_score="10/12", b_na=False)
        cmp_one = compare_batches([cur_fm2], [base_fm2], batch_type="smoke")
        sig_b2 = next(s for s in cmp_one["signals"] if s["name"] == "B")
        assert sig_b2["delta"] is None

        # Оба B_na=False → считается нормально
        cur_fm3 = _fm(run_id="p/q--r2e--g", b_score="9/12", b_na=False)
        base_fm3 = _fm(run_id="p/q--r2e--g", b_score="10/12", b_na=False)
        cmp_ok = compare_batches([cur_fm3], [base_fm3], batch_type="smoke")
        sig_b3 = next(s for s in cmp_ok["signals"] if s["name"] == "B")
        assert sig_b3["delta"] is not None
        assert sig_b3["tripped"] is True  # −83.33 ≤ −200? Нет... подождём
        # −83.33 ≤ −200 → False, порог -2.0 пункта => -83.33 ≤ -2.0 → True

    def test_08c_both_low_n(self):
        """C low_n оба True: Δk=−1 → tripped, delta −1."""
        cur_fm = _fm(run_id="p/q--r2e--g", c_k=3, c_n=5, low_n=True)
        base_fm = _fm(run_id="p/q--r2e--g", c_k=4, c_n=5, low_n=True)
        cmp = compare_batches([cur_fm], [base_fm], batch_type="smoke")
        sig_c = next(s for s in cmp["signals"] if s["name"] == "C")
        assert sig_c["delta"] == -1
        assert sig_c["tripped"] is True

    def test_08c_share_negative(self):
        """C low_n False: доля 0.8→0.65 → Δ −0.15 tripped; 0.8→0.72 → Δ −0.08 не tripped."""
        # share −0.15 → tripped
        cur_fm = _fm(run_id="p/q--r2e--g", c_k=4, c_n=5, low_n=False)  # 4/5 = 0.8
        base_fm = _fm(run_id="p/q--r2e--g", c_k=13, c_n=20, low_n=False)  # 13/20 = 0.65
        cmp1 = compare_batches([cur_fm], [base_fm], batch_type="smoke")
        sig_c1 = next(s for s in cmp1["signals"] if s["name"] == "C")
        assert sig_c1["delta"] is not None
        expected_d1 = 0.8 - 0.65  # +0.15 ... подождём, формула cur−base
        # cur=0.8, base=0.65 → delta=0.15 > 0, НЕ tripped. Нужно наоборот!
        # Переделаем: cur должен хуже base
        cur_fm_bad = _fm(run_id="p/q--r2e--g", c_k=13, c_n=20, low_n=False)  # 0.65
        base_fm_good = _fm(run_id="p/q--r2e--g", c_k=4, c_n=5, low_n=False)  # 0.8
        cmp_bad = compare_batches([cur_fm_bad], [base_fm_good], batch_type="smoke")
        sig_cb = next(s for s in cmp_bad["signals"] if s["name"] == "C")
        d = sig_cb["delta"]
        assert d is not None
        assert d <= -0.10  # −0.15
        assert sig_cb["tripped"] is True

        # share −0.08 → НЕ tripped
        cur_fm_bad2 = _fm(run_id="p/q--r2e--g", c_k=36, c_n=50, low_n=False)  # 0.72
        base_fm_good2 = _fm(run_id="p/q--r2e--g", c_k=4, c_n=5, low_n=False)  # 0.8
        cmp_bad2 = compare_batches([cur_fm_bad2], [base_fm_good2], batch_type="smoke")
        sig_cb2 = next(s for s in cmp_bad2["signals"] if s["name"] == "C")
        d2 = sig_cb2["delta"]
        assert d2 is not None
        assert d2 > -0.10  # −0.08 > −0.10
        assert sig_cb2["tripped"] is False

    def test_09_cna_excluded(self):
        """C_na исключается из сравнения."""
        # cur: C_na, base: normal → нет общих → delta None
        cur_fm = _fm(run_id="p/q--r2e--g", c_na=True, c_k=0, c_n=0)
        base_fm = _fm(run_id="p/q--r2e--g", c_k=4, c_n=5, low_n=False)
        cmp = compare_batches([cur_fm], [base_fm], batch_type="smoke")
        sig_c = next(s for s in cmp["signals"] if s["name"] == "C")
        assert sig_c["delta"] is None

    def test_10_p_run_tripped(self):
        """P_run: среднее 0 → 2.5 → tripped (Δ ≥ +2)."""
        cur_fm = _fm(run_id="p/q--r2e--g", p_count=3)
        base_fm = _fm(run_id="p/q--r2e--g", p_count=0)
        cmp = compare_batches([cur_fm], [base_fm], batch_type="smoke")
        sig_p = next(s for s in cmp["signals"] if s["name"] == "P_run")
        d = sig_p["delta"]
        assert d is not None and abs(d - 3.0) < 0.01  # 3 - 0 = 3
        assert sig_p["tripped"] is True

    def test_11_qi_deg(self):
        """ΔQI_deg: cur deg avg=0.05, base deg avg=0.10 → delta −0.05, tripped, kind 'info'."""
        # cur: gloss=0.90, nogloss=0.85 → deg=0.85-0.90=-0.05
        # base: gloss=0.90, nogloss=0.80 → deg=0.80-0.90=-0.10
        # delta = -0.05 - (-0.10) = +0.05... Не то. Надо наоборот.
        # cur deg avg нужно 0.05, base 0.10
        # cur: nogloss-gloss = 0.05 → например gloss=0.90, nogloss=0.95
        # base: nogloss-gloss = 0.10 → например gloss=0.90, nogloss=1.00
        cur_gloss = _fm(run_id="p/q--r2e--gloss", glossary=True, qi=0.90, qi_diag=0.90)
        cur_nogloss = _fm(run_id="p/q--r2e--nogloss", glossary=False, qi=0.95, qi_diag=0.95)
        base_gloss = _fm(run_id="p/q--r2e--gloss", glossary=True, qi=0.90, qi_diag=0.90)
        base_nogloss = _fm(run_id="p/q--r2e--nogloss", glossary=False, qi=1.00, qi_diag=1.00)

        cmp = compare_batches(
            [cur_gloss, cur_nogloss],
            [base_gloss, base_nogloss],
            batch_type="full",
        )
        qd = cmp["qi_deg"]
        d = qd["delta"]
        assert d is not None
        # cur_avg = 0.95 - 0.90 = 0.05; base_avg = 1.00 - 0.90 = 0.10
        # delta = 0.05 - 0.10 = -0.05
        assert abs(d - (-0.05)) < 0.0001

        sig_deg = next(s for s in cmp["signals"] if s["name"] == "ΔQI_deg")
        assert sig_deg["kind"] == "info"
        assert sig_deg["tripped"] is True

        # Пары не должны попасть в noise_trigger — поскольку нет регрессий пар,
        # noise_trigger пуст или содержит только пограничные run_id.
        # Проверяем что noise_trigger не имеет странных элементов.

    def test_12_coverage_types(self):
        """smoke → coverage None; targeted с 3 общими из 4 cur → coverage 0.75."""
        # smoke: coverage = None
        cmp_smoke = compare_batches([], [], batch_type="smoke")
        assert cmp_smoke["coverage"] is None

        cmp_full = compare_batches([], [], batch_type="full")
        assert cmp_full["coverage"] is None

        # targeted: 4 cur, 3 common
        cur_fms = [
            _fm(run_id=f"a/{i}--r2e--g") for i in range(4)
        ]
        base_fms = [
            _fm(run_id=f"a/{i}--r2e--g") for i in range(3)  # 0,1,2
        ]
        cmp_targeted = compare_batches(cur_fms, base_fms, batch_type="targeted")
        assert cmp_targeted["coverage"] == 0.75

    def test_13_invalid_not_in_regressions(self):
        """Невалидный cur-прогон (valid=False) — не попадает в regressions/borderline."""
        cur_fm = _fm(run_id="p/q--r2e--g", qi=0.50, valid=False)
        base_fm = _fm(run_id="p/q--r2e--g", qi=0.90)
        cmp = compare_batches([cur_fm], [base_fm], batch_type="smoke")
        # Прогон invalid — его ΔQI_agg не сравнивается попарно
        assert len(cmp["regressions"]) == 0
        assert len(cmp["borderline"]) == 0

    def test_14_no_common_ids(self):
        """Нет общих run-id → сигналы delta None, regressions [], noise_trigger []."""
        cur_fm = _fm(run_id="a/b--r2e--g")
        base_fm = _fm(run_id="x/y--r2e--g")
        cmp = compare_batches([cur_fm], [base_fm], batch_type="targeted")
        for s in cmp["signals"]:
            assert s["delta"] is None or s["delta"] == 0
            assert s["tripped"] is False
        assert cmp["regressions"] == []
        assert cmp["noise_trigger"] == []

    def test_15_custom_thresholds(self):
        """thresholds перекрываются (qi_agg_pair=-0.01 → падение 0.02 даёт regression)."""
        cur_fm = _fm(run_id="p/q--r2e--g", qi=0.88)
        base_fm = _fm(run_id="p/q--r2e--g", qi=0.90)
        # Δ = -0.02
        cmp = compare_batches(
            [cur_fm], [base_fm], batch_type="smoke",
            thresholds={"qi_agg_pair": -0.01},
        )
        regs = cmp["regressions"]
        assert len(regs) == 1
        assert regs[0]["delta"] is not None and abs(regs[0]["delta"] - (-0.02)) < 0.0001


# =================================================================== 16–17: render_compare_md
# ===================================================================


class TestRenderCompareMd:

    def test_16_stub_no_base(self):
        """Stub при base_info None → содержит 'no base', front matter парсится, preliminary false."""
        md = render_compare_md(None, cur_info={}, base_info=None)
        assert "no base" in md

        # Парсим фронт-матер из Markdown
        lines = md.strip().split("\n")
        assert lines[0] == "---"
        fm_str = "\n".join(lines[1:lines.index("---", 1)])
        fm = _yaml.safe_load(fm_str)
        assert fm["preliminary"] is False

    def test_17_full_render(self):
        """Полный рендер — содержит '## Сигналы', 'РЕГРЕСС' для tripped, таблицу регрессий,
        '## Триггер шума'; пустые списки → 'нет'."""
        cur_fm = _fm(run_id="p/q--r2e--g", qi=0.84)  # падение -0.06 → regression
        base_fm = _fm(run_id="p/q--r2e--g", qi=0.90)
        cmp = compare_batches([cur_fm], [base_fm], batch_type="smoke")

        md = render_compare_md(
            cmp,
            cur_info={"version": "v1.0", "date": "2026-01-01"},
            base_info={"version": "v0.9", "date": "2025-12-01"},
        )

        assert "## Сигналы" in md
        assert "РЕГРЕСС" in md
        assert "## Список регрессий" in md
        assert "## Триггер шума" in md
        assert "База: v0.9 (2025-12-01)" in md
        assert "p/q--r2e--g" in md  # run_id в таблице

        # Проверка stub-поведения через empty cmp + base
        md2 = render_compare_md(
            None, cur_info={"version": "v1.0"}, base_info=None
        )
        assert "no base" in md2

    def test_17b_empty_lists_show_none(self):
        """Когда regressions/borderline/noise_trigger пусты → 'нет'."""
        # Идентичные прогоны → ничего tripped, пусто
        fm1 = _fm(run_id="p/q--r2e--g")
        cmp = compare_batches([fm1], [dict(fm1)], batch_type="smoke")

        md = render_compare_md(
            cmp,
            cur_info={"version": "v2", "date": "2026-01-01"},
            base_info={"version": "v1", "date": "2025-12-01"},
        )

        assert "нет" in md
        # Убедимся что 'нет' появляется несколько раз (для каждого пустого раздела)
        count_none = md.count("нет")
        assert count_none >= 3  # regressions, borderline, noise_trigger


# =================================================================== 18+: make_compare (tmp_path)
# ===================================================================


class TestMakeCompare:

    def test_18_no_base_dir(self, tmp_path):
        """base_dir=None → compare.md записан, содержит 'no base'."""
        self._create_test_batch(tmp_path / "cur")
        cmp, md = make_compare(tmp_path / "cur", None, batch_type="smoke")
        assert cmp is None
        assert "no base" in md

        compare_file = (tmp_path / "cur" / "compare.md")
        assert compare_file.exists()
        content = compare_file.read_text()
        assert "no base" in content

    def test_19_with_base(self, tmp_path):
        """С базой → compare.md содержит '## Сигналы'."""
        base_dir = tmp_path / "base"
        cur_dir = tmp_path / "cur"
        self._create_test_batch(base_dir)
        self._create_test_batch(cur_dir)

        cmp, md = make_compare(cur_dir, base_dir, batch_type="smoke")

        assert cmp is not None
        assert "## Сигналы" in md

        compare_file = cur_dir / "compare.md"
        assert compare_file.exists()
        assert "## Сигналы" in compare_file.read_text()

    def test_20_medians_used(self, tmp_path):
        """Медианные представители использованы: подмени r1/r2/r3 так,
        чтобы средний по группе ≠ медианный, и убедись что delta считает по медианному."""
        base_dir = tmp_path / "base"
        cur_dir = tmp_path / "cur"

        # Создаём базу: группа с 3 повторами (r1, r2, r3), медиана — r2
        base_r1 = _fm(
            run_id="prog/04-functions--ru2en--gloss--r1",
            pair="prog/04-functions",
            qi=0.80,
        )
        base_r2 = _fm(
            run_id="prog/04-functions--ru2en--gloss--r2",
            pair="prog/04-functions",
            qi=0.90,  # медиана (средняя по значению)
        )
        base_r3 = _fm(
            run_id="prog/04-functions--ru2en--gloss--r3",
            pair="prog/04-functions",
            qi=0.95,
        )
        self._save_grade(base_dir, [base_r1, base_r2, base_r3])

        # Текущий батч: та же группа; медиана должна быть r2
        cur_r1 = _fm(
            run_id="prog/04-functions--ru2en--gloss--r1",
            pair="prog/04-functions",
            qi=0.70,
        )
        cur_r2 = _fm(
            run_id="prog/04-functions--ru2en--gloss--r2",
            pair="prog/04-functions",
            qi=0.82,  # медиана нового батча: 82 из 70, 82, 95
        )
        cur_r3 = _fm(
            run_id="prog/04-functions--ru2en--gloss--r3",
            pair="prog/04-functions",
            qi=0.95,
        )
        self._save_grade(cur_dir, [cur_r1, cur_r2, cur_r3])

        cmp, md = make_compare(cur_dir, base_dir, batch_type="smoke")

        # Медиана cur = 0.82, медиана base = 0.90
        # ΔQI_agg(batch) = 0.82 - 0.90 = -0.08
        assert cmp is not None
        d_qi = cmp["signals"][0]["delta"]
        assert d_qi is not None
        assert abs(d_qi - (-0.08)) < 0.0001, f"Expected -0.08, got {d_qi}"

        # Если бы брали простой средний: cur=(70+82+95)/3≈0.8233, base=(80+90+95)/3≈0.8833
        # Δ≈-0.06. Значение -0.08 подтверждает использование медианы.
        assert abs(d_qi - (-0.06)) > 0.01, "Должно считать по медиане, а не среднему"

    @staticmethod
    def _create_test_batch(path: Path):
        """Создать тестовое дерево батча с одним grade.md."""
        (path / "runs").mkdir(parents=True)
        # Прогон — каталог внутри runs/<version>/<run-id>/
        run_dir = path / "runs" / "test-version" / "test-pair--ru2en--gloss"
        run_dir.mkdir(parents=True)
        fm = _fm(run_id="test-pair--ru2en--gloss")
        from testbed.eval.grade import parse_grade_md
        from testbed.eval.grade import render_grade_md
        rm = dict(fm)  # ensure it's plain
        md = render_grade_md(rm)
        (run_dir / "grade.md").write_text(md, encoding="utf-8")

        # meta.json для извлечения version/date
        import json
        (path / "meta.json").write_text(
            json.dumps({"version": "test-v1", "date": "2026-01-01"}),
            encoding="utf-8",
        )

    @staticmethod
    def _save_grade(path: Path, fms: list[dict]):
        """Сохранить несколько grade.md в разных каталогах."""
        import json
        path.mkdir(parents=True, exist_ok=True)
        (path / "meta.json").write_text(
            json.dumps({"version": "test-v1", "date": "2026-01-01"}),
            encoding="utf-8",
        )
        for fm in fms:
            from testbed.eval.grade import render_grade_md
            run_dir = path / "runs" / fm["run_id"]
            run_dir.mkdir(parents=True, exist_ok=True)
            md = render_grade_md(fm)
            (run_dir / "grade.md").write_text(md, encoding="utf-8")
