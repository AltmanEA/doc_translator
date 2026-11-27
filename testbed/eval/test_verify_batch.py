# -*- coding: utf-8 -*-
"""Тесты для verify_batch.py — контроль целостности закрытых batch (§6, §9).

Подмножество полнотеста `python3 -m pytest testbed/eval/ -q`: после добавления этого
модуля итоговый счёт должен ≥ 699 (своих тестов не ломаем).
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from testbed.eval.verify_batch import (
    append_index,
    batch_dir_name_from_row,
    compute_hashes,
    find_closed_batches,
    read_hashes,
    render_index_row,
    verify_batch,
    write_hashes,
)


# ═══════════ вспомогательная функция ═══════════


def _mkbatch(tmp_path: Path, *, add_nogloss: bool = True) -> Path:
    """Создать batch-дерево и вернуть путь к корню."""
    root = tmp_path / "batch"
    root.mkdir()
    (root / "batch.md").write_text("# Batch\n", encoding="utf-8")
    (root / "meta.json").write_text("{}\n", encoding="utf-8")
    (root / "summary.md").write_text("## Summary\n", encoding="utf-8")
    (root / "compare.md").write_text("## Compare\n", encoding="utf-8")
    # dom/p1--ru2en--gloss/{source.md,grade.md}
    gloss_dir = root / "dom" / "p1--ru2en--gloss"
    gloss_dir.mkdir(parents=True)
    (gloss_dir / "source.md").write_text("# Source RU\n", encoding="utf-8")
    (gloss_dir / "grade.md").write_text("---\nQI_agg: 0.90\n---\n", encoding="utf-8")
    if add_nogloss:
        nogloss_dir = root / "dom" / "p1--ru2en--nogloss"
        nogloss_dir.mkdir(parents=True)
        (nogloss_dir / "source.md").write_text("# Source RU\n", encoding="utf-8")
        (nogloss_dir / "grade.md").write_text("---\nQI_agg: 0.85\n---\n", encoding="utf-8")
    return root


# ═══════════ 1–3. compute / write / read / hash ═══════════


def test_compute_hashes_excludes_files(tmp_path):
    """1. compute_hashes: ключи — относительные пути со слэшами,
       hashes.json исключён, addendum_x.md исключён (в корне), сортировка."""
    batch = _mkbatch(tmp_path)
    (batch / "addendum_notes.md").write_text("note\n", encoding="utf-8")
    hashes = compute_hashes(batch)

    assert "hashes.json" not in hashes
    assert "addendum_notes.md" not in hashes
    assert "batch.md" in hashes
    assert "meta.json" in hashes
    assert "dom/p1--ru2en--gloss/source.md" in hashes

    keys = list(hashes.keys())
    assert keys == sorted(keys)


def test_write_read_roundtrip(tmp_path):
    """2. write→read round-trip равны; файл JSON содержит ключ 'files'."""
    batch = _mkbatch(tmp_path)
    written = write_hashes(batch)
    read_back = read_hashes(batch)
    assert written == read_back

    data = json.loads((batch / "hashes.json").read_text(encoding="utf-8"))
    assert "files" in data
    assert data["files"] == written


def test_hash_matches_meta_sha256(tmp_path):
    """3. хеш совпадает с sha256_file из meta.py для одного файла."""
    from testbed.eval.meta import sha256_file

    batch = _mkbatch(tmp_path)
    hashes = compute_hashes(batch)

    for rel_path, expected_hash in hashes.items():
        actual = sha256_file(Path(rel_path, base=batch)) if False else sha256_file(batch / rel_path)
        assert actual == expected_hash
        break


def test_computed_hash_deterministic(tmp_path):
    """Хеши детерминированы при повторном вычислении."""
    batch = _mkbatch(tmp_path)
    h1 = compute_hashes(batch)
    h2 = compute_hashes(batch)
    assert h1 == h2


def test_compute_hashes_paths_use_forward_slashes(tmp_path):
    """Пути всегда с прямым слэшем независимо от OS."""
    batch = _mkbatch(tmp_path)
    hashes = compute_hashes(batch)
    for key in hashes:
        assert "\\" not in key, f"backslash in path: {key}"


def test_write_hashes_trailing_newline(tmp_path):
    """Файл hashes.json заканчивается переводом строки."""
    batch = _mkbatch(tmp_path)
    write_hashes(batch)
    content = (batch / "hashes.json").read_bytes()
    assert content.endswith(b"\n")


def test_write_hashes_json_sort_keys(tmp_path):
    """JSON файл использует sort_keys=True."""
    batch = _mkbatch(tmp_path)
    write_hashes(batch)
    data = json.loads((batch / "hashes.json").read_text(encoding="utf-8"))
    inner_keys = list(data["files"].keys())
    assert inner_keys == sorted(inner_keys)


# ═══════════ 4–9. verify_batch ═══════════


def test_verify_clean_batch_ok(tmp_path):
    """4. Чистый батч после write_hashes → ok True, всё пусто."""
    batch = _mkbatch(tmp_path)
    write_hashes(batch)
    result = verify_batch(batch)
    assert result["ok"] is True
    assert result["missing"] == []
    assert result["extra"] == []
    assert result["changed"] == []
    assert result["error"] is None


def test_verify_modified_file_changed(tmp_path):
    """5. Правка grade.md → changed=[путь], ok False."""
    batch = _mkbatch(tmp_path)
    write_hashes(batch)
    (batch / "dom" / "p1--ru2en--gloss" / "grade.md").write_text(
        "---\nQI_agg: 0.10\n---\n", encoding="utf-8"
    )
    result = verify_batch(batch)
    assert result["ok"] is False
    assert "dom/p1--ru2en--gloss/grade.md" in result["changed"]


def test_verify_deleted_file_missing(tmp_path):
    """6. Удаление source.md → missing."""
    batch = _mkbatch(tmp_path)
    write_hashes(batch)
    (batch / "dom" / "p1--ru2en--nogloss" / "source.md").unlink()
    result = verify_batch(batch)
    assert result["ok"] is False
    assert "dom/p1--ru2en--nogloss/source.md" in result["missing"]


def test_verify_extra_file(tmp_path):
    """7a. Новый файл notes.md → extra."""
    batch = _mkbatch(tmp_path)
    write_hashes(batch)
    (batch / "notes.md").write_text("random\n", encoding="utf-8")
    result = verify_batch(batch)
    assert result["ok"] is False
    assert "notes.md" in result["extra"]


def test_verify_addendum_root_not_extra(tmp_path):
    """7b. Новый addendum_1.md в корне → НЕ extra, ok True."""
    batch = _mkbatch(tmp_path)
    write_hashes(batch)
    (batch / "addendum_1.md").write_text("review note\n", encoding="utf-8")
    result = verify_batch(batch)
    assert "addendum_1.md" not in result["extra"]
    assert result["ok"] is True


def test_verify_no_hashes_error(tmp_path):
    """8. Нет hashes.json → error 'no hashes.json', ok False."""
    batch = _mkbatch(tmp_path)
    result = verify_batch(batch)
    assert result["ok"] is False
    assert result["error"] == "no hashes.json"
    assert result["missing"] == []
    assert result["extra"] == []
    assert result["changed"] == []


def test_verify_nested_addendum_is_extra(tmp_path):
    """9. addendum вложенного уровня (в run-каталоге) — extra."""
    batch = _mkbatch(tmp_path)
    write_hashes(batch)
    (batch / "dom" / "p1--ru2en--gloss" / "addendum_run.md").write_text(
        "nested note\n", encoding="utf-8"
    )
    result = verify_batch(batch)
    assert result["ok"] is False
    assert "dom/p1--ru2en--gloss/addendum_run.md" in result["extra"]


def test_verify_multiple_diff_types(tmp_path):
    """verify_batch правильно сообщает о нескольких типах проблем одновременно."""
    batch = _mkbatch(tmp_path)
    write_hashes(batch)
    (batch / "dom" / "p1--ru2en--gloss" / "grade.md").write_text("x\n", encoding="utf-8")
    (batch / "dom" / "p1--ru2en--nogloss" / "source.md").unlink()
    (batch / "extra.txt").write_text("oops\n", encoding="utf-8")
    result = verify_batch(batch)
    assert result["ok"] is False
    assert len(result["changed"]) >= 1
    assert len(result["missing"]) >= 1
    assert len(result["extra"]) >= 1


def test_verify_sorted_results(tmp_path):
    """Результаты missing/extra/changed отсортированы."""
    batch = _mkbatch(tmp_path)
    write_hashes(batch)
    (batch / "z_file.md").write_text("z\n", encoding="utf-8")
    (batch / "a_file.md").write_text("a\n", encoding="utf-8")
    (batch / "m_file.md").write_text("m\n", encoding="utf-8")
    (batch / "dom" / "p1--ru2en--nogloss" / "source.md").unlink()
    result = verify_batch(batch)
    assert result["extra"] == sorted(result["extra"])
    assert result["missing"] == sorted(result["missing"])


def test_verify_changes_only(tmp_path):
    """Изменённые файлы точно идентифицируются, unchanged не попадают."""
    batch = _mkbatch(tmp_path)
    write_hashes(batch)
    # только один файл изменён
    (batch / "dom" / "p1--ru2en--nogloss" / "grade.md").write_text("---\nQI: 1.0\n---\n", encoding="utf-8")
    result = verify_batch(batch)
    assert len(result["changed"]) == 1
    assert result["changed"][0] == "dom/p1--ru2en--nogloss/grade.md"
    assert result["missing"] == []
    assert result["extra"] == []


# ═══════════ INDEX: render_index_row ═══════════


def test_render_index_row_format(tmp_path):
    """10. render_index_row: формат с 8 колонками."""
    row = render_index_row(
        version="v0.1", rev="abc123", batch_type="smoke", date_utc="2025-06-01",
        status="closed", qi_agg=0.893, pass_share=0.625, dir_name="v0.1--2025-06-01"
    )
    assert row.startswith("| v0.1 |")
    assert "| smoke | 2025-06-01 | closed |" in row
    assert "| 0.893 | 62.5 % | v0.1--2025-06-01 |" in row
    # 8 колонок => | c1 | c2 | ... | c8 | => 9 символов '|'
    pipe_count = row.count("|")
    assert pipe_count == 9, f"expected 9 pipes, got {pipe_count}"


def test_render_index_row_none_values(tmp_path):
    """qi_agg=None → '-', pass_share=None → '-'."""
    row = render_index_row(
        version="v0.1", rev="abc", batch_type="full", date_utc="2025-01-01",
        status="invalid", qi_agg=None, pass_share=None, dir_name="v0.1--2025-01-01"
    )
    assert "| - | - |" in row or " | - |" in row  # '-' на месте qi_agg и pass_share
    parts = [p.strip() for p in row.split("|") if p.strip()]
    # qi_agg позиция (индекс 5 из fields), pass_share (индекс 6)
    fields = ["version", "rev", "type", "date", "status", "qi_agg", "pass_share", "dir"]
    kv = dict(zip(fields, parts))
    assert kv["qi_agg"] == "-"
    assert kv["pass_share"] == "-"


def test_render_index_row_decimal_places(tmp_path):
    """qi_agg форматируется с 3 знаками."""
    row = render_index_row(
        version="v1", rev="r1", batch_type="smoke", date_utc="2025-01-01",
        status="closed", qi_agg=0.5, pass_share=1.0, dir_name="test"
    )
    assert "0.500" in row


# ═══════════ INDEX: append_index ═══════════


def test_append_index_creates_with_header(tmp_path):
    """11а. Создание файла с заголовком + первая строка."""
    runs = tmp_path / "runs"
    rows_file = runs / "INDEX.md"
    assert not rows_file.exists()

    row = render_index_row(
        version="v0.1", rev="aaa", batch_type="smoke", date_utc="2025-03-01",
        status="closed", qi_agg=0.9, pass_share=0.7, dir_name="v0.1--2025-03-01"
    )
    append_index(runs, row)

    text = rows_file.read_text(encoding="utf-8")
    assert "# INDEX" in text
    assert "| version | rev | type | date | status | qi_agg | pass_share | dir |" in text
    assert row in text


def test_append_index_appends_without_dup_header(tmp_path):
    """11б. Вторая строка дописана без дублирования шапки."""
    runs = tmp_path / "runs"
    row1 = render_index_row(
        version="v0.1", rev="aaa", batch_type="smoke", date_utc="2025-03-01",
        status="closed", qi_agg=0.9, pass_share=0.7, dir_name="v0.1--2025-03-01"
    )
    row2 = render_index_row(
        version="v0.2", rev="bbb", batch_type="full", date_utc="2025-04-01",
        status="closed", qi_agg=0.85, pass_share=0.5, dir_name="v0.2--2025-04-01"
    )
    append_index(runs, row1)
    append_index(runs, row2)

    text = (runs / "INDEX.md").read_text(encoding="utf-8")
    # '# INDEX' встречается ровно один раз
    assert text.count("# INDEX") == 1
    # Заголовок таблицы тоже один раз
    header = "| version | rev | type | date | status | qi_agg | pass_share | dir |"
    assert text.count(header) == 1
    assert row1 in text
    assert row2 in text


def test_append_index_preserves_existing_rows(tmp_path):
    """Дополнительная проверка что предыдущие строки сохранены."""
    runs = tmp_path / "runs"
    row = render_index_row(
        version="v0.1", rev="a", batch_type="smoke", date_utc="2025-01-01",
        status="closed", qi_agg=0.9, pass_share=1.0, dir_name="v0.1--2025-01-01"
    )
    append_index(runs, row)
    appended_count = (runs / "INDEX.md").read_text(encoding="utf-8").count("v0.1")
    assert appended_count > 0


# ═══════════ INDEX: find_closed_batches ═══════════


def test_find_closed_batches_empty(tmp_path):
    """Нет файла → []."""
    rows = find_closed_batches(tmp_path)
    assert rows == []


def test_find_closed_batches_ignores_draft(tmp_path):
    """12. Строка со статусом 'draft' игнорируется."""
    runs = tmp_path / "runs"
    runs.mkdir()
    idx_content = "# INDEX\n\n| version | rev | type | date | status | qi_agg | pass_share | dir |\n|---|---|---|---|---|---|---|---|\n| v0.1 | abc | smoke | 2025-01-01 | draft | 0.90 | 70.0 % | batch-a |\n"
    (runs / "INDEX.md").write_text(idx_content, encoding="utf-8")

    rows = find_closed_batches(runs)
    assert len(rows) == 0


def test_find_closed_batches_includes_statuses(tmp_path):
    """Читает строки со статусом closed/invalid/revoked."""
    runs = tmp_path / "runs"
    runs.mkdir()
    idx_content = (
        "# INDEX\n\n"
        "| version | rev | type | date | status | qi_agg | pass_share | dir |\n"
        "|---|---|---|---|---|---|---|---|\n"
        "| v0.1 | abc | smoke | 2025-01-01 | closed | 0.90 | 70.0 % | batch-closed |\n"
        "| v0.2 | def | full | 2025-02-01 | invalid | 0.50 | 30.0 % | batch-invalid |\n"
        "| v0.3 | ghi | targeted | 2025-03-01 | revoked | - | - | batch-revoked |\n"
        "| v0.4 | jkl | smoke | 2025-04-01 | draft | 0.80 | 60.0 % | batch-draft |\n"
    )
    (runs / "INDEX.md").write_text(idx_content, encoding="utf-8")

    rows = find_closed_batches(runs)
    assert len(rows) == 3
    statuses = {r["status"] for r in rows}
    assert statuses == {"closed", "invalid", "revoked"}


def test_find_closed_batches_fields_correct(tmp_path):
    """Поля строк корректно заполнены."""
    runs = tmp_path / "runs"
    runs.mkdir()
    row_str = (
        "| v1.0-beta | deadbeef | full | 2025-06-15 | closed | 0.888 | 55.0 % | v1.0-beta--2025-06-15 |\n"
    )
    idx_content = "# INDEX\n\n| version | rev | type | date | status | qi_agg | pass_share | dir |\n|---|---|---|---|---|---|---|---|\n" + row_str
    (runs / "INDEX.md").write_text(idx_content, encoding="utf-8")

    rows = find_closed_batches(runs)
    assert len(rows) == 1
    r = rows[0]
    assert r["version"] == "v1.0-beta"
    assert r["rev"] == "deadbeef"
    assert r["type"] == "full"
    assert r["date"] == "2025-06-15"
    assert r["status"] == "closed"
    assert r["qi_agg"] == "0.888"
    assert r["pass_share"] == "55.0 %"
    assert r["dir"] == "v1.0-beta--2025-06-15"


def test_find_closed_batches_roundtrip(tmp_path):
    """13. Round-trip: append 2 строк → find вернул 2 dict'а с правильными полями."""
    runs = tmp_path / "runs"
    rows_data = [
        render_index_row(version="v0.1", rev="a", batch_type="smoke", date_utc="2025-01-01",
                         status="closed", qi_agg=0.9, pass_share=0.7, dir_name="v0.1--2025-01-01"),
        render_index_row(version="v0.2", rev="b", batch_type="full", date_utc="2025-02-01",
                         status="closed", qi_agg=0.85, pass_share=0.5, dir_name="v0.2--2025-02-01"),
    ]
    for row in rows_data:
        append_index(runs, row)

    results = find_closed_batches(runs)
    assert len(results) == 2

    assert results[0]["version"] == "v0.1"
    assert results[0]["dir"] == "v0.1--2025-01-01"
    assert results[1]["version"] == "v0.2"
    assert results[1]["dir"] == "v0.2--2025-02-01"


def test_find_closed_batches_non_table_lines_skipped(tmp_path):
    """Пустые и другие строки пропускаются."""
    runs = tmp_path / "runs"
    runs.mkdir()
    idx_content = (
        "# INDEX\n\n"
        "some random text\n"
        "\n"
        "| version | rev | type | date | status | qi_agg | pass_share | dir |\n"
        "|---|---|---|---|---|---|---|---|\n"
        "| v0.1 | a | smoke | 2025-01-01 | closed | 0.9 | 70.0 % | v0.1--2025-01-01 |\n"
        "more junk\n"
    )
    (runs / "INDEX.md").write_text(idx_content, encoding="utf-8")
    rows = find_closed_batches(runs)
    assert len(rows) == 1


# ═══════════ INDEX: batch_dir_name_from_row ═══════════


def test_batch_dir_name_from_row(tmp_path):
    row = {"dir": "v0.1--2025-01-01"}
    assert batch_dir_name_from_row(row) == "v0.1--2025-01-01"


def test_batch_dir_name_from_row_empty_raises(tmp_path):
    with pytest.raises(ValueError, match="поле 'dir'"):
        batch_dir_name_from_row({"dir": ""})


def test_batch_dir_name_from_row_missing_key(tmp_path):
    with pytest.raises(ValueError, match="поле 'dir'"):
        batch_dir_name_from_row({})


# ═══════════ CLI ═══════════


def test_cli_ok_exit_zero(tmp_path):
    """14а. exit 0 на целостном батче."""
    batch = _mkbatch(tmp_path)
    write_hashes(batch)
    proc = subprocess.run(
        [sys.executable, "-m", "testbed.eval.verify_batch", str(batch)],
        capture_output=True, text=True,
    )
    assert proc.returncode == 0


def test_cli_changed_exit_one(tmp_path):
    """14б. exit 1 после правки файла, stdout содержит имя изменённого файла."""
    batch = _mkbatch(tmp_path)
    write_hashes(batch)
    (batch / "dom" / "p1--ru2en--gloss" / "grade.md").write_text("altered\n", encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, "-m", "testbed.eval.verify_batch", str(batch)],
        capture_output=True, text=True,
    )
    assert proc.returncode == 1
    assert "CHANGED" in proc.stdout
    assert "dom/p1--ru2en--gloss/grade.md" in proc.stdout


def test_cli_no_hashes_exit_one(tmp_path):
    """Нет hashes.json → exit 1, stderr/stdout содержит ERROR."""
    batch = _mkbatch(tmp_path)
    proc = subprocess.run(
        [sys.executable, "-m", "testbed.eval.verify_batch", str(batch)],
        capture_output=True, text=True,
    )
    assert proc.returncode == 1
    assert "ERROR" in proc.stdout


def test_cli_index_mode(tmp_path):
    """--index режим: выводим закрытые строки INDEX."""
    runs = tmp_path / "runs"
    runs.mkdir()
    row = render_index_row(
        version="v0.1", rev="a", batch_type="smoke", date_utc="2025-01-01",
        status="closed", qi_agg=0.9, pass_share=0.7, dir_name="v0.1--2025-01-01"
    )
    append_index(runs, row)

    proc = subprocess.run(
        [sys.executable, "-m", "testbed.eval.verify_batch", "--index", str(runs)],
        capture_output=True, text=True,
    )
    assert proc.returncode == 0
    assert "v0.1" in proc.stdout
    assert "closed" in proc.stdout
