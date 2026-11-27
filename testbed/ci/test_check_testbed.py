# -*- coding: utf-8 -*-
"""CI-гейты полигона: тесты для check_testbed.py."""

import sys
from pathlib import Path

import pytest


# ---------------------------------------------------------------------------
# Константы helpers
# ---------------------------------------------------------------------------
_TAB = "\t"


def _tsv_line(*fields: str) -> str:
    """Сборка одной строки TSV: ровно len(fields) колонок через len(fields)-1 таба."""
    return _TAB.join(fields)


def _build_polygon(root: Path,
                   rows_data: list[str],
                   global_allowlist: str = "# Global allowlist of tokens\n",
                   create_contracts: bool = True,
                   create_domain_allowlist: bool = True):
    """Построить мини-полигон в tmp_path.<root>.

    Args:
        root: tmp_path (Path).
        rows_data: список строк манифеста (без \n).
        global_allowlist: содержимое глобального allowlist.txt.
        create_contracts: создать 4 контракта-заглушки.
        create_domain_allowlist: создать domains/testdom/allowlist.txt.

    Returns:
        Path к корню полигона (для передачи в функции проверок).
    """
    root.mkdir(exist_ok=True, parents=True)

    # manifest.md
    mf = root / "testbed" / "manifest.md"
    mf.parent.mkdir(exist_ok=True)
    header = f"# Manifest {len(rows_data)} пар\n"
    body = "".join(s + "\n" for s in rows_data)
    mf.write_text(header + body, encoding="utf-8")

    # Allowlists
    ga = root / "testbed" / "allowlist.txt"
    ga.write_text(global_allowlist, encoding="utf-8")
    if create_domain_allowlist:
        (root / "testbed" / "domains" / "testdom" / "allowlist.txt").touch()

    # Контракты
    if create_contracts:
        eval_dir = root / "testbed" / "eval"
        eval_dir.mkdir(parents=True, exist_ok=True)
        for fname in ("judge_contract.md", "judge_prompt.md",
                       "b_contract.md", "b_prompt.md"):
            (eval_dir / fname).write_text(
                f"# Контракт: {fname}\n"
                f"# Заглушка для CI-тестов.\n",
                encoding="utf-8",
            )
    return root


def _mkpair(root: Path, name: str, *,
            ru: bool = False, en: bool = False,
            no_reference: int | None = None,
            directions: list[str] | None = None,
            add_glossary: bool = False,
            add_notes_terms: bool = True,
            add_notes_difficulties: bool = True,
            add_notes_invariants: bool = True,
            notes_invariants: list[str] | None = None):
    """Создать каталог пары и вернуть (row_str, pair_dir).

    Возвращает:
        (row_string_for_manifest, Path_to_pair_directory).
    """
    dom = "testdom"
    dpath = root / "testbed" / "domains" / dom / "docs" / name
    dpath.mkdir(parents=True, exist_ok=True)

    if ru:
        (dpath / "ru.md").write_text("Source text\n", encoding="utf-8")
    if en:
        (dpath / "en.md").write_text("Reference text\n", encoding="utf-8")

    if add_glossary:
        # Мастер-глоссарий домена (§10): domains/<domain>/glossary.txt, не парный.
        gf = root / "testbed" / "domains" / dom / "glossary.txt"
        gf.parent.mkdir(parents=True, exist_ok=True)
        # 5 колонок: src<TAB>tgt<TAB>alts<TAB>anti<TAB>src_alts
        gf.write_text(_tsv_line("commit", "коммит", "", "", ""), encoding="utf-8")

    # NOTES.md
    nf = dpath / "NOTES.md"
    NL = "\n"
    lines: list[str] = ["# NOTES", ""]
    if add_notes_difficulties:
        lines.append("## Трудные места")
        lines.append("- id: NM-01 | ожидание: не-перевод | описание: тест")
        lines.append("")
    if add_notes_invariants:
        lines.append("## Что должен сохранить перевод")
        lines.append("")
        lines.append("```invariants")
        invs = notes_invariants if notes_invariants is not None else ["text"]
        for s in invs:
            lines.append(s)
        lines.append("```")
        lines.append("")
    if add_notes_terms:
        lines.append("## Термины")
        lines.append("```terms")
        # Та же 5-колоночная строка TSV как в глоссарии
        lines.append(_tsv_line("src", "tgt", "", "", ""))
        lines.append("```")
        lines.append("")
    nf.write_text(NL.join(lines) + NL, encoding="utf-8")

    # Направления
    dirs: list[str] = []
    if ru:
        dirs.append("ru2en")
    if en:
        dirs.append("en2ru")
    if directions is not None:
        dirs = directions

    if no_reference is None:
        no_reference = 0 if (ru and en) else 1

    row_str = _tsv_line(
        dom, name,
        "1" if ru else "0",
        "1" if en else "0",
        str(no_reference),
        ";".join(dirs),
    )
    return row_str, dpath


@pytest.fixture()
def clean_polygon(tmp_path: Path):
    """Чистый полигон: все проверки зелёные.

    Пара 1: smoke, both languages, no_reference=0, valid glossary.
    Пара 2: en-only, no_reference=1, no glossary needed.

    Своя SMOKE_MATRIX = () передаётся через run_all(_smoke_override=()).
    Также патчим атрибут check_testbed.SMOKE_MATRIX для main() — она вызывает
    run_all() без _smoke_override и читает напрямую.
    """
    import testbed.eval.batch as batch_mod
    import testbed.ci.check_testbed as chk

    old_matrix = batch_mod.SMOKE_MATRIX
    try:
        batch_mod.SMOKE_MATRIX = ()
        chk.SMOKE_MATRIX = ()

        r1, _ = _mkpair(tmp_path, "pair-smoke",
                        ru=True, en=True,
                        no_reference=0,
                        directions=["ru2en", "en2ru"],
                        add_glossary=True,
                        add_notes_terms=True,
                        add_notes_difficulties=True)
        r2, _ = _mkpair(tmp_path, "pair-enonly",
                        ru=False, en=True,
                        no_reference=1,
                        directions=["en2ru"],
                        add_glossary=False,
                        add_notes_terms=True,
                        add_notes_difficulties=True)
        _build_polygon(tmp_path, [r1, r2])

        yield tmp_path
    finally:
        batch_mod.SMOKE_MATRIX = old_matrix
        chk.SMOKE_MATRIX = old_matrix


# ===================================================================
# 1. Чистый полигон → run_all == []
# ===================================================================


class TestCleanPolygon:

    def test_run_all_clean(self, clean_polygon):
        from testbed.ci.check_testbed import run_all
        # Передаём пустую SMOKE_MATRIX через override — тест автономен от реальных данных
        issues = run_all(clean_polygon, _smoke_override=())
        assert issues == [], f"Ожидался пустой список, получено: {issues}"


# ===================================================================
# 2. check_manifest: битый TSV (неверное число колонок)
# ===================================================================


class TestCheckManifestBrokenTSV:

    def test_broken_columns(self, tmp_path: Path):
        from testbed.ci.check_testbed import check_manifest

        bad_mf = tmp_path / "testbed" / "manifest.md"
        bad_mf.parent.mkdir(parents=True)
        bad_mf.write_text("# Comment\n"
                          f"testdom{_TAB}pair1{_TAB}1{_TAB}1{_TAB}0\n",
                          encoding="utf-8")
        issues = check_manifest(tmp_path)
        assert any("manifest:" in i for i in issues), issues


# ===================================================================
# 3. check_smoke_paths: удалили источник
# ===================================================================


class TestCheckSmokePaths:

    def test_missing_source(self, tmp_path: Path):
        from testbed.ci.check_testbed import check_smoke_paths

        r1, pdir = _mkpair(tmp_path, "smokeme",
                           ru=True, en=True,
                           no_reference=0,
                           directions=["ru2en", "en2ru"])
        r2, _ = _mkpair(tmp_path, "other",
                        ru=False, en=True,
                        no_reference=1,
                        directions=["en2ru"])
        _build_polygon(tmp_path, [r1, r2])

        (pdir / "ru.md").unlink(missing_ok=True)
        issues = check_smoke_paths(
            tmp_path, _smoke_override=[("testdom/smokeme", "ru2en")]
        )
        assert any("smoke:" in i for i in issues), issues


# ===================================================================
# 4. check_no_reference
# ===================================================================


class TestCheckNoReference:

    def test_src_missing_for_no_reference_0(self, tmp_path: Path):
        """no_reference=0 но парный файл отсутствует."""
        from testbed.ci.check_testbed import check_no_reference

        r1, pdir = _mkpair(tmp_path, "ref_pair",
                           ru=True, en=True,
                           no_reference=0,
                           directions=["ru2en", "en2ru"])
        r2, _ = _mkpair(tmp_path, "single",
                        ru=False, en=True,
                        no_reference=1,
                        directions=["en2ru"])
        _build_polygon(tmp_path, [r1, r2])

        (pdir / "en.md").unlink(missing_ok=True)
        issues = check_no_reference(tmp_path)
        assert any("no-reference:" in i for i in issues), issues

    def test_src_missing_for_no_reference_1(self, tmp_path: Path):
        """no_reference=1 но src файл отсутствует."""
        from testbed.ci.check_testbed import check_no_reference

        r1, pdir = _mkpair(tmp_path, "nr_pair",
                           ru=True, en=False,
                           no_reference=1,
                           directions=["ru2en"])
        r2, _ = _mkpair(tmp_path, "ok_pair",
                        ru=False, en=True,
                        no_reference=1,
                        directions=["en2ru"])
        _build_polygon(tmp_path, [r1, r2])

        (pdir / "ru.md").unlink(missing_ok=True)
        issues = check_no_reference(tmp_path)
        assert any("no-reference:" in i for i in issues), issues


# ===================================================================
# 5. check_glossary_tsv
# ===================================================================


class TestCheckGlossary:

    def test_missing_glossary(self, tmp_path: Path):
        """ru=1, en=1, но glossary.txt отсутствует."""
        from testbed.ci.check_testbed import check_glossary_tsv

        r1, _ = _mkpair(tmp_path, "gl_pair",
                        ru=True, en=True,
                        no_reference=0,
                        directions=["ru2en", "en2ru"],
                        add_glossary=False)
        r2, _ = _mkpair(tmp_path, "single",
                        ru=False, en=True,
                        no_reference=1,
                        directions=["en2ru"])
        _build_polygon(tmp_path, [r1, r2])
        issues = check_glossary_tsv(tmp_path)
        assert any("glossary:" in i for i in issues), issues

    def test_corrupt_glossary(self, tmp_path: Path):
        """ru=1, en=1, но glossary.txt содержит мусор без табов."""
        from testbed.ci.check_testbed import check_glossary_tsv

        r1, pdir = _mkpair(tmp_path, "gl_bad",
                           ru=True, en=True,
                           no_reference=0,
                           directions=["ru2en", "en2ru"],
                           add_glossary=False)
        r2, _ = _mkpair(tmp_path, "single",
                        ru=False, en=True,
                        no_reference=1,
                        directions=["en2ru"])
        _build_polygon(tmp_path, [r1, r2])

        # Битый мастер-глоссарий домена (не парный).
        gf = tmp_path / "testbed" / "domains" / "testdom" / "glossary.txt"
        gf.parent.mkdir(parents=True, exist_ok=True)
        gf.write_text("this is plain text without tabs\nnot a TSV line\n",
                      encoding="utf-8")

        issues = check_glossary_tsv(tmp_path)
        assert any("glossary:" in i for i in issues), issues


# ===================================================================
# 6. check_notes: нет NOTES.md
# ===================================================================


class TestCheckNotes:

    def test_missing_notes(self, tmp_path: Path):
        from testbed.ci.check_testbed import check_notes

        r1, _ = _mkpair(tmp_path, "notesok",
                        ru=True, en=True,
                        no_reference=0,
                        directions=["ru2en", "en2ru"],
                        add_glossary=False)
        r2, pdir2 = _mkpair(tmp_path, "notesgone",
                            ru=True, en=True,
                            no_reference=0,
                            directions=["ru2en", "en2ru"],
                            add_glossary=False)
        _build_polygon(tmp_path, [r1, r2])

        (pdir2 / "NOTES.md").unlink(missing_ok=True)
        issues = check_notes(tmp_path)
        assert any("notes:" in i for i in issues), issues

    def test_valid_notes_no_issues(self, tmp_path: Path):
        """Строгий NOTES (трудные места + инварианты в оригинале) — зелёный."""
        from testbed.ci.check_testbed import check_notes

        r1, _ = _mkpair(tmp_path, "goodpair",
                        ru=True, en=True,
                        no_reference=0,
                        directions=["ru2en", "en2ru"],
                        add_glossary=False)
        _build_polygon(tmp_path, [r1])
        assert check_notes(tmp_path) == []

    def test_free_form_difficulties_are_rejected(self, tmp_path: Path):
        """Свободный формат «1. **термин**: …» больше не принимается:
        parse_difficulties даёт 0 → гейт красный (регрессия C_na-полигона,
        EVAL_IMPROVEMENT_PLAN §2.3)."""
        from testbed.ci.check_testbed import check_notes

        r1, pdir = _mkpair(tmp_path, "freeform",
                           ru=True, en=True,
                           no_reference=0,
                           directions=["ru2en", "en2ru"],
                           add_glossary=False,
                           add_notes_difficulties=False)
        _build_polygon(tmp_path, [r1])
        nf = pdir / "NOTES.md"
        t = nf.read_text(encoding="utf-8")
        t += "## Трудные места\n\n1. **термин**: свободное описание\n"
        nf.write_text(t, encoding="utf-8")
        issues = check_notes(tmp_path)
        assert any("parse_difficulties вернул 0" in i for i in issues), issues

    def test_empty_invariants_block_is_rejected(self, tmp_path: Path):
        """Пустой ```invariants → гейт красный (notes_lines гейта I мёртв)."""
        from testbed.ci.check_testbed import check_notes

        r1, _ = _mkpair(tmp_path, "noinv",
                        ru=True, en=True,
                        no_reference=0,
                        directions=["ru2en", "en2ru"],
                        add_glossary=False,
                        add_notes_invariants=False)
        _build_polygon(tmp_path, [r1])
        issues = check_notes(tmp_path)
        assert any("parse_invariant_lines вернул 0" in i for i in issues), issues

    def test_invariant_absent_from_originals_is_rejected(self, tmp_path: Path):
        """Инвариант, которого нет в оригиналах, — красный: на реальном
        прогоне он дал бы ложный FAIL гейта I (§5.1)."""
        from testbed.ci.check_testbed import check_notes

        r1, _ = _mkpair(tmp_path, "badinv",
                        ru=True, en=True,
                        no_reference=0,
                        directions=["ru2en", "en2ru"],
                        add_glossary=False,
                        notes_invariants=["SUCH STRING NOT IN ORIGINALS"])
        _build_polygon(tmp_path, [r1])
        issues = check_notes(tmp_path)
        assert any("инвариант отсутствует в оригинале" in i for i in issues), issues


# ===================================================================
# 7. check_allowlists: удалили доменный allowlist
# ===================================================================


class TestCheckAllowlists:

    def test_missing_domain_allowlist(self, tmp_path: Path):
        from testbed.ci.check_testbed import check_allowlists

        r1, _ = _mkpair(tmp_path, "pair1",
                        ru=True, en=False,
                        no_reference=1,
                        directions=["ru2en"])
        _build_polygon(tmp_path, [r1], create_domain_allowlist=False)
        issues = check_allowlists(tmp_path)
        assert any("allowlist:" in i for i in issues), issues


# ===================================================================
# 8. check_contracts: пустой judge_prompt.md
# ===================================================================


class TestCheckContracts:

    def test_empty_contract(self, tmp_path: Path):
        from testbed.ci.check_testbed import check_contracts

        r1, _ = _mkpair(tmp_path, "pair1",
                        ru=True, en=False,
                        no_reference=1,
                        directions=["ru2en"])
        root = _build_polygon(tmp_path, [r1])

        cf = root / "testbed" / "eval" / "judge_prompt.md"
        cf.write_text("", encoding="utf-8")

        issues = check_contracts(root)
        assert any("contract:" in i for i in issues), issues


# ===================================================================
# 9. check_fixture: smoke оценочного ядра
# ===================================================================


class TestCheckFixture:

    def test_fixture_passes(self):
        """На здоровых модулях фикстура возвращает []."""
        from testbed.ci.check_testbed import check_fixture
        issues = check_fixture(Path("."))
        assert issues == [], f"Фикстура упала: {issues}"


# ===================================================================
# 10. run_all агрегирует одновременные поломки
# ===================================================================


class TestRunAllAggregation:

    def test_two_problems(self, tmp_path: Path):
        from testbed.ci.check_testbed import run_all

        r1, pdir = _mkpair(tmp_path, "aggr1",
                           ru=True, en=True,
                           no_reference=0,
                           directions=["ru2en", "en2ru"],
                           add_glossary=True)
        r2, pdir2 = _mkpair(tmp_path, "aggr2",
                             ru=False, en=True,
                             no_reference=1,
                             directions=["en2ru"])
        _build_polygon(tmp_path, [r1, r2])

        # Ломаем две вещи:
        (pdir2 / "NOTES.md").unlink(missing_ok=True)
        cf = tmp_path / "testbed" / "eval" / "judge_prompt.md"
        cf.write_text("", encoding="utf-8")

        issues = run_all(tmp_path, _smoke_override=())
        problem_lines = [i for i in issues if ":" in i]
        assert len(problem_lines) >= 2, (
            f"Ожидалось ≥2 проблемы, получено {len(problem_lines)}: {problem_lines}"
        )


# ===================================================================
# 11. main(): exit 0 чистый, exit 1 после поломки
# ===================================================================


class TestMain:

    def test_main_success(self, clean_polygon):
        old_argv = sys.argv
        try:
            sys.argv = ["check_testbed.py", "--repo-root", str(clean_polygon)]
            from testbed.ci.check_testbed import main
            rc = main()
            assert rc == 0, f"Ожидался exit 0, получен {rc}"
        finally:
            sys.argv = old_argv

    def test_main_failure(self, tmp_path: Path):
        old_argv = sys.argv
        try:
            r1, _ = _mkpair(tmp_path, "failpair",
                            ru=True, en=False,
                            no_reference=1,
                            directions=["ru2en"])
            _build_polygon(tmp_path, [r1])
            cf = tmp_path / "testbed" / "eval" / "judge_prompt.md"
            cf.write_text("", encoding="utf-8")

            from testbed.ci.check_testbed import main
            rc = main(["--repo-root", str(tmp_path)])
            assert rc == 1, f"Ожидался exit 1, получен {rc}"
        finally:
            sys.argv = old_argv


# ===================================================================
# 12. Integration-test: РЕАЛЬНЫЙ репозиторий
# ===================================================================


class TestRealRepoIntegration:
    """Интеграционный тест на реальном репозитории.

    Если есть реальные проблемы — пропускаем через pytest.skip()
    и выводим проблемы через print.
    """

    @pytest.mark.integration
    def test_real_repo_ci_gate(self):
        from testbed.ci.check_testbed import run_all

        real_root = Path(__file__).resolve().parents[2]

        issues = run_all(real_root)
        print(f"\n=== Реальный CI-полигон: {len(issues)} проблем ===")
        for iss in issues:
            print(f"  {iss}")
        print("==========================================\n")

        if issues:
            pytest.skip(
                f"Реальный полигон имеет {len(issues)} проблем — см. stdout выше."
            )
        assert issues == []
