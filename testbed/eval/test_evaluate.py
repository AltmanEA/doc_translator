# -*- coding: utf-8 -*-
"""Тесты для evaluate.py (оркестратор оценки прогона).

Создают временный полигон через фикстуру, инжектируют фейковый EvalInvoker,
проверяют все ветки конвейера (\u00a75 SPECIFICATION).
"""

import json
import tempfile
from pathlib import Path
from typing import Any

import pytest

from testbed.eval.evaluate import (
    EvalInvoker,
    evaluate_run,
    write_grade,
)


# ------------------------------------------------------------------
# Фейковый EvalInvoker с заготовленными ответами
# ------------------------------------------------------------------

class FakeInvoker(EvalInvoker):
    """Возвращает заранее заготовленные JSON-строки."""

    def __init__(
        self,
        judge_response: str = '{"errors": []}',
        b_response: str | None = None,
        c_responses: list[dict] | None = None,
        call_history: list[str] | None = None,
    ) -> None:
        self.judge_response = judge_response
        if b_response is not None:
            self.b_response = b_response
        else:
            self.b_response = '{"B1": 3, "B2": 3, "B3": 3, "B4": 3}'
        if c_responses is not None:
            if isinstance(c_responses[0], dict) and "id" in c_responses[0]:
                self.c_responses_list = c_responses
            else:
                self.c_responses_list = [{"id": "NM-01", "pass": True}]
        else:
            self.c_responses_list = [{"id": "NM-01", "pass": True}]
        self.call_history = call_history or []

    def run_judge(self, source_text: str, translated_text: str,
                  direction: str, terms_text: str) -> str:
        self.call_history.append("run_judge")
        return self.judge_response

    def run_b(self, source_text: str, translated_text: str,
              reference_text: str, direction: str, terms_text: str) -> str:
        self.call_history.append("run_b")
        return self.b_response

    def run_c(self, source_text: str, translated_text: str,
              items_text: str) -> list[dict]:
        self.call_history.append("run_c")
        return list(self.c_responses_list)


# ------------------------------------------------------------------
# Фикстура полигона
# ------------------------------------------------------------------

@pytest.fixture()
def tmp_poligon() -> dict:
    """Создать полный временный полигон для ru\u2192en.

    Возвращает словарь: repo_root, domain, pair, direction,
    run_dir, ru_md, en_md, notes_text, ru_path, en_path.
    """
    repo_root = Path(tempfile.mkdtemp(prefix="tp_"))

    domain = "test-domain"
    pair = "test-pair"
    direction = "ru2en"

    pair_path = repo_root / "testbed" / domain / pair
    pair_path.mkdir(parents=True)

    # ru.md (исходник \u2014 4 предложения на русском)
    ru_md = (
        "# \u0417\u0430\u0433\u043e\u043b\u043e\u0432\u043e\u043a\n\n"
        "\u041f\u0435\u0440\u0432\u0430\u044f \u0441\u0442\u0440\u043e\u043a\u0430 \u0442\u0435\u043a\u0441\u0442\u0430.\n\n"
        "\u0412\u0442\u043e\u0440\u0430\u044f \u0441\u0442\u0440\u043e\u043a\u0430 \u0441\u043e\u0434\u0435\u0440\u0436\u0438\u0442 \u043a\u043e\u0434: foo()\n\n"
        "\u041f\u0435\u0440\u0432\u0430\u044f \u0441\u0442\u0440\u043e\u043a\u0430 \u0442\u0435\u043a\u0441\u0442\u0430 \u043f\u043e\u0432\u0442\u043e\u0440\u044f\u0435\u0442\u0441\u044f.\n"
    )
    (pair_path / "ru.md").write_text(ru_md, encoding="utf-8")

    # en.md (\u044d\u0442\u0430\u043b\u043e\u043d \u0434\u043b\u044f ru2en \u2014 \u0434\u043e\u0441\u043b\u043e\u0432\u043d\u044b\u0439 \u043f\u0435\u0440\u0435\u0432\u043e\u0434)
    en_md = (
        "# Title\n\n"
        "First line of text.\n\n"
        "Second line contains code: foo()\n\n"
        "First line of text is repeated.\n"
    )
    (pair_path / "en.md").write_text(en_md, encoding="utf-8")

    # glossary.txt (TSV)
    glossary_text = "\t".join(["commit", "commit", "", "commits"]) + "\n"
    (pair_path.parent / "glossary.txt").write_text(glossary_text, encoding="utf-8")

    # Global allowlist: заполняем всеми словами из en.md, чтобы A4 passed для ru2en
    # Для ru2en foreign_tokens(flags ASCII-alpha) требует, чтобы каждое английское слово было в allowlist.
    common_en_words = [
        "title", "first", "line", "of", "text",
        "second", "contains", "code", "foo",
        "is", "repeated",
        "the", "and", "in", "to", "a", "for", "on",
    ]
    allow_content = "# global allowlist\n" + "\n".join(common_en_words) + "\n"
    (repo_root / "testbed" / "allowlist.txt").write_text(allow_content, encoding="utf-8")
    (repo_root / "testbed" / domain / "allowlist.txt").write_text("# domain\n", encoding="utf-8")

    # NOTES.md — заголовки должны иметь `## `, иначе parse_difficulties вернёт пустой список.
    notes_text = (
        "## \u0427\u0442\u043e \u0434\u043e\u043b\u0436\u0435\u043d \u0441\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c \u043f\u0435\u0440\u0435\u0432\u043e\u0434\n"
        "```\n"
        "First line of text\n"
        "```\n"
        "## \u0422\u0435\u0440\u043c\u0438\u043d\u044b\n"
        "```terms\n"
        "commit\t\u043a\u043e\u043c\u043c\u0438\u0442\t;\tcommits\n"
        "```\n"
        "## \u0422\u0440\u0443\u0434\u043d\u044b\u0435 \u043c\u0435\u0441\u0442\u0430\n"
        "- id: NM-01 | \u043e\u0436\u0438\u0434\u0430\u043d\u0438\u0435: \u043f\u0435\u0440\u0435\u0432\u043e\u0434 | \u043e\u043f\u0438\u0441\u0430\u043d\u0438\u0435: commit should be translated\n"
        "- id: NM-02 | \u043e\u0436\u0438\u0434\u0430\u043d\u0438\u0435: \u043f\u0435\u0440\u0435\u0432\u043e\u0434 | \u043e\u043f\u0438\u0441\u0430\u043d\u0438\u0435: another term check\n"
    )
    (pair_path / "NOTES.md").write_text(notes_text, encoding="utf-8")

    # run_dir
    run_dir = repo_root / "runs" / "batch" / pair
    run_dir.mkdir(parents=True)

    (run_dir / "source.md").write_text(ru_md, encoding="utf-8")
    (run_dir / "classified.md").write_text(
        "## Inventory\nfound things\n", encoding="utf-8",
    )
    (run_dir / "decisions.md").write_text(
        "## Renderings\n- commit: commit\n", encoding="utf-8",
    )
    (run_dir / "check-report.md").write_text(
        "## Check Report\nOK\n", encoding="utf-8",
    )

    return {
        "repo_root": repo_root,
        "domain": domain,
        "pair": domain + "/" + pair,
        "direction": direction,
        "run_dir": run_dir,
        "ru_md": ru_md,
        "en_md": en_md,
        "notes_text": notes_text,
        "ru_path": pair_path / "ru.md",
        "en_path": pair_path / "en.md",
    }


# ------------------------------------------------------------------
# Вспомогательные
# ------------------------------------------------------------------

def _make_fake_artifacts(run_dir: Path, source: str, translated: str,
                          decisions_extra: str = "") -> None:
    (run_dir / "source.md").write_text(source, encoding="utf-8")
    (run_dir / "translated.md").write_text(translated, encoding="utf-8")
    (run_dir / "classified.md").write_text(
        "## Inventory\n" + translated[:100] + "\n", encoding="utf-8",
    )
    (run_dir / "decisions.md").write_text(
        "## Renderings\n" + decisions_extra, encoding="utf-8",
    )
    (run_dir / "check-report.md").write_text(
        "## Check Report\nOK\n", encoding="utf-8",
    )


# ------------------------------------------------------------------
# ТЕСТЫ
# ------------------------------------------------------------------

def test_01_ideal_run(tmp_poligon: dict) -> None:
    """\u0418\u0434\u0435\u0430\u043b\u044c\u043d\u044b\u0439 \u043f\u0440\u043e\u0433\u043e\u043d: translated == \u044d\u0442\u0430\u043b\u043e\u043d \u043d\u0430 \u0446\u0435\u043b\u0435\u0432\u043e\u0439 \u044f\u0437\u044b\u043a.

    \u0421\u0443\u0434\u044c\u044f \u0447\u0438\u0441\u0442, B \u0432\u0441\u0435 3, C pass \u2192 verdict PASS, A1..A6 true, I 1, T 1, M 1.0, B 12/12.
    """
    poligon = tmp_poligon
    run_dir = poligon["run_dir"]

    # \u041a\u0430\u043d\u043e\u043d\u0438\u0447\u0435\u0441\u043a\u0438\u0439 \u043f\u0435\u0440\u0435\u0432\u043e\u0434 ru\u2192en
    translated = (
        "# Title\n\n"
        "First line of text.\n\n"
        "Second line contains code: foo()\n\n"
        "First line of text is repeated.\n"
    )

    _make_fake_artifacts(run_dir, poligon["ru_md"], translated)

    invoker = FakeInvoker(
        judge_response='{"errors": []}',
        c_responses=[{"id": "NM-01", "pass": True}, {"id": "NM-02", "pass": True}],
    )

    fm = evaluate_run(
        poligon["repo_root"], poligon["pair"],
        direction=poligon["direction"], glossary=True, repeat=1,
        run_dir=run_dir, invoker=invoker,
    )

    from testbed.eval.grade import validate_frontmatter
    validate_frontmatter(fm)

    assert fm["verdict"] == "PASS"
    assert fm["valid"] is True
    assert fm["I"] == 1
    for i in range(1, 7):
        assert fm["blocks"]["A"][f"A{i}"] is True, f"A{i} failed"
    assert fm["M"] == 1.0
    assert fm["blocks"]["B"]["score"] == "12/12"
    C = fm["blocks"]["C"]
    assert C["k"] == 2
    assert C["n"] == 2
    assert C["score"] == "2/2"


def test_02_no_reference(tmp_poligon: dict) -> None:
    """no-reference: \u0443\u0434\u0430\u043b\u044f\u0435\u043c \u044d\u0442\u0430\u043b\u043e\u043d \u2192 blocks.B == {B_na: True, score: None}."""
    poligon = tmp_poligon
    run_dir = poligon["run_dir"]

    poligon["en_path"].unlink(missing_ok=True)

    translated = (
        "# Title\n\n"
        "First line of text.\n\n"
        "Second line contains code: foo()\n\n"
        "First line of text is repeated.\n"
    )
    _make_fake_artifacts(run_dir, poligon["ru_md"], translated)

    invoker = FakeInvoker()
    fm = evaluate_run(
        poligon["repo_root"], poligon["pair"],
        direction=poligon["direction"], glossary=True, repeat=1,
        run_dir=run_dir, invoker=invoker,
    )

    from testbed.eval.grade import validate_frontmatter
    validate_frontmatter(fm)

    assert fm["blocks"]["B"]["B_na"] is True
    assert fm["blocks"]["B"]["score"] is None
    assert "run_b" not in invoker.call_history


def test_03_gate_I_failure(tmp_poligon: dict) -> None:
    """\u0413\u0435\u0439\u0442 I: fenced \u043a\u043e\u0434 \u0438\u0437\u043c\u0435\u043d\u0451\u043d \u2192 I=0, valid=False, fail_reason 'invariants'."""
    poligon = tmp_poligon
    run_dir = poligon["run_dir"]

    ru_src_with_code = (
        "# Title\n\n"
        "First line of text.\n\n"
        "```python\nprint('hello')\n```\n\n"
        "Another sentence.\n"
    )
    (poligon["ru_path"]).write_text(ru_src_with_code, encoding="utf-8")
    (run_dir / "source.md").write_text(ru_src_with_code, encoding="utf-8")

    translated = (
        "# Title\n\n"
        "First line of text.\n\n"
        "```python\nprint('world')\n```\n\n"  # \u0438\u0437\u043c\u0435\u043d\u0435\u043d\u043e!
        "Another sentence.\n"
    )
    _make_fake_artifacts(run_dir, ru_src_with_code, translated)

    invoker = FakeInvoker(judge_response='{"errors": []}')
    fm = evaluate_run(
        poligon["repo_root"], poligon["pair"],
        direction=poligon["direction"], glossary=True, repeat=1,
        run_dir=run_dir, invoker=invoker,
    )

    assert fm["verdict"] == "FAIL"
    assert fm["fail_reason"] == "invariants"
    assert fm["I"] == 0
    assert fm["valid"] is False

    item_ids = [c["item"] for c in fm["citations"]]
    assert any(id.startswith("I.") for id in item_ids)


def test_04_a3_violation(tmp_poligon: dict) -> None:
    """A3: source.md \u0432 run_dir \u2260 \u043e\u0440\u0438\u0433\u0438\u043d\u0430\u043b."""
    poligon = tmp_poligon
    run_dir = poligon["run_dir"]

    translated = (
        "# Title\n\n"
        "First line of text.\n\n"
        "Second line contains code: foo()\n\n"
        "First line of text is repeated.\n"
    )
    _make_fake_artifacts(run_dir, poligon["ru_md"], translated)

    (run_dir / "source.md").write_text(
        "# MODIFIED\n\nSome different text.\n", encoding="utf-8"
    )

    invoker = FakeInvoker(judge_response='{"errors": []}')
    fm = evaluate_run(
        poligon["repo_root"], poligon["pair"],
        direction=poligon["direction"], glossary=True, repeat=1,
        run_dir=run_dir, invoker=invoker,
    )

    assert fm["valid"] is False
    assert fm["fail_reason"] == "source"


def test_05_critical_errors(tmp_poligon: dict) -> None:
    """\u041a\u0440\u0438\u0442\u0438\u0447\u043d\u0430\u044f \u043e\u0448\u0438\u0431\u043a\u0430 \u0441\u0443\u0434\u044c\u0438: 1 critical \u2192 FAIL; 2 critical \u2192 M=0.

    source_span \u0434\u043e\u043b\u0436\u0435\u043d \u0441\u0443\u0449\u0435\u0441\u0442\u0432\u043e\u0432\u0430\u0442\u044c \u0432 source_text (\u0441\u0442\u0440\u043e\u043a\u0430), \u0447\u0442\u043e\u0431\u044b
    resolve_citations \u0432\u0435\u0440\u043d\u0443\u043b RESOLVED (\u043e\u0448\u0438\u0431\u043a\u0430 \u043f\u043e\u0434\u0441\u0447\u0438\u0442\u0430\u043d\u0430),
    \u0430 \u043d\u0435 UNRESOLVED (\u0442\u043e\u0433\u0434\u0430 verdict \u0441\u0442\u0430\u043d\u0435\u0442 'judge_unresolved').
    """
    poligon = tmp_poligon
    run_dir = poligon["run_dir"]

    translated = (
        "# Title\n\n"
        "First line of text.\n\n"
        "Second line contains code: foo()\n\n"
        "First line of text is repeated.\n"
    )
    _make_fake_artifacts(run_dir, poligon["ru_md"], translated)

    # 1 critical — span '\u0412\u0442\u043e\u0440\u0430\u044f \u0441\u0442\u0440\u043e\u043a\u0430 \u0441\u043e\u0434\u0435\u0440\u0436\u0438\u0442 \u043a\u043e\u0434: foo()' 
    # \u0434\u043e\u0441\u0442\u043e\u0432\u0435\u0440\u043d\u043e \u0441\u0443\u0449\u0435\u0441\u0442\u0432\u0443\u0435\u0442 \u0432 ru.md
    invoker1 = FakeInvoker(
        judge_response=json.dumps({
            "errors": [{
                "severity": "critical",
                "source_span": "\u0412\u0442\u043e\u0440\u0430\u044f \u0441\u0442\u0440\u043e\u043a\u0430 \u0441\u043e\u0434\u0435\u0440\u0436\u0438\u0442 \u043a\u043e\u0434: foo()",
                "translated_span": "\u0438\u0441\u043a\u0430\u0436\u0435\u043d\u0438\u0435",
                "note": "\u0438\u0441\u043a\u0430\u0436\u0435\u043d\u0438\u0435 \u0444\u0430\u043a\u0442\u0430",
            }],
        }),
    )
    fm1 = evaluate_run(
        poligon["repo_root"], poligon["pair"],
        direction=poligon["direction"], glossary=True, repeat=1,
        run_dir=run_dir, invoker=invoker1,
    )
    assert fm1["verdict"] == "FAIL"
    assert fm1["fail_reason"] == "critical"

    # 2 critical → M=0 (используем точные строки из ru.md)
    invoker2 = FakeInvoker(
        judge_response=json.dumps({
            "errors": [
                {"severity": "critical", "source_span": "Первая строка текста.", "translated_span": "err1", "note": "e1"},
                {"severity": "critical", "source_span": "Вторая строка содержит код: foo()", "translated_span": "err2", "note": "e2"},
            ],
        }),
    )
    fm2 = evaluate_run(
        poligon["repo_root"], poligon["pair"],
        direction=poligon["direction"], glossary=True, repeat=1,
        run_dir=run_dir, invoker=invoker2,
    )
    assert fm2["critical"] == 2
    assert fm2["M"] == 0.0


def test_06_judge_retry(tmp_poligon: dict) -> None:
    """Judge retry: \u043f\u0435\u0440\u0432\u044b\u0439 \u043e\u0442\u0432\u0435\u0442 >20% \u043d\u0435\u0440\u0430\u0437\u0440\u0435\u0448\u0451\u043d\u043d\u044b\u043c\u0438 \u2192 \u043f\u043e\u0432\u0442\u043e\u0440\u043d\u044b\u0439 \u0432\u044b\u0437\u043e\u0432."""
    poligon = tmp_poligon
    run_dir = poligon["run_dir"]

    translated = (
        "# Title\n\n"
        "First line of text.\n\n"
        "Second line contains code: foo()\n\n"
        "First line of text is repeated.\n"
    )
    _make_fake_artifacts(run_dir, poligon["ru_md"], translated)

    counter: list[int] = [0]

    class RetryPassInvoker(FakeInvoker):
        def run_judge(self, source_text, translated_text, direction, terms_text):
            self.call_history.append("run_judge")
            counter[0] += 1
            if counter[0] == 1:
                # Первым вызовом возвращаем ошибки, у которых source_span существует в исходнике
                # но встречается несколько раз — это приводит к AMBIGUOUS → unresolved_share > 20%.
                # 'Первая' есть и в "Первая строка текста.", и в "Первая строка текста повторяется."
                return json.dumps({
                    "errors": [
                        {"severity": "minor", "source_span": "\u041f\u0435\u0440\u0432\u0430\u044f \u0441\u0442\u0440\u043e\u043a\u0430 \u0442\u0435\u043a\u0441\u0442\u0430",
                         "translated_span": "text_a", "note": "m1"},
                        {"severity": "critical", "source_span": "\u041f\u0435\u0440\u0432\u0430\u044f \u0441\u0442\u0440\u043e\u043a\u0430 \u0442\u0435\u043a\u0441\u0442\u0430",
                         "translated_span": "text_b", "line_hint": 3, "note": "m2"},
                        {"severity": "major", "source_span": "\u041f\u0435\u0440\u0432\u0430\u044f \u0441\u0442\u0440\u043e\u043a\u0430 \u0442\u0435\u043a\u0441\u0442\u0430",
                         "translated_span": "text_c", "note": "m3"},
                        {"severity": "minor", "source_span": "\u043a\u043e\u0434: foo()",
                         "translated_span": "code_foo", "note": "m4"},
                    ],
                })
            return '{"errors": []}'

    inv_pass = RetryPassInvoker()
    fm_pass = evaluate_run(
        poligon["repo_root"], poligon["pair"],
        direction=poligon["direction"], glossary=True, repeat=1,
        run_dir=run_dir, invoker=inv_pass,
    )
    assert inv_pass.call_history.count("run_judge") == 2
    assert fm_pass["M_available"] is True


def test_07_c_fail(tmp_poligon: dict) -> None:
    """C: NM-01 pass, NM-02 fail \u2192 k=1 n=2, low_n True, \u0446\u0438\u0442\u0430\u0442\u0430 C.NM-02."""
    poligon = tmp_poligon
    run_dir = poligon["run_dir"]

    translated = (
        "# Title\n\n"
        "First line of text.\n\n"
        "Second line contains code: foo()\n\n"
        "First line of text is repeated.\n"
    )
    _make_fake_artifacts(run_dir, poligon["ru_md"], translated)

    invoker = FakeInvoker(
        judge_response='{"errors": []}',
        c_responses=[{"id": "NM-01", "pass": True}, {"id": "NM-02", "pass": False}],
    )
    fm = evaluate_run(
        poligon["repo_root"], poligon["pair"],
        direction=poligon["direction"], glossary=True, repeat=1,
        run_dir=run_dir, invoker=invoker,
    )

    C = fm["blocks"]["C"]
    assert C["k"] == 1
    assert C["n"] == 2
    assert C["low_n"] is True
    assert C["score"] == "1/2"

    item_ids = [c["item"] for c in fm["citations"]]
    assert "C.NM-02" in item_ids


def test_08_no_difficulties(tmp_poligon: dict) -> None:
    """NOTES \u0431\u0435\u0437 \u0441\u0435\u043a\u0446\u0438\u0438 \u00ab\u0422\u0440\u0443\u0434\u043d\u044b\u0435 \u043c\u0435\u0441\u0442\u0430\u00bb \u2192 C_na, score None."""
    poligon = tmp_poligon
    run_dir = poligon["run_dir"]

    new_ru_md = (
        "# Title\n\nFirst line of text.\n\n"
        "Second line contains code: foo()\n\n"
        "First line of text is repeated.\n"
    )
    (poligon["ru_path"]).write_text(new_ru_md, encoding="utf-8")
    (run_dir / "source.md").write_text(new_ru_md, encoding="utf-8")

    (poligon["en_path"]).parent.joinpath("NOTES.md").write_text(
        "What translation must preserve\n"
        "```\nFirst\n```\n"
        "Terms\n"
        "```terms\ncommit\t\u043a\u043e\u043c\u043c\u0438\u0442\t;\tcommits\n```\n",
        encoding="utf-8",
    )

    translated = (
        "# Title\n\n"
        "First line of text.\n\n"
        "Second line contains code: foo()\n\n"
        "First line of text is repeated.\n"
    )
    _make_fake_artifacts(run_dir, new_ru_md, translated, decisions_extra="")

    invoker = FakeInvoker(judge_response='{"errors": []}')
    fm = evaluate_run(
        poligon["repo_root"], poligon["pair"],
        direction=poligon["direction"], glossary=True, repeat=1,
        run_dir=run_dir, invoker=invoker,
    )

    C = fm["blocks"]["C"]
    assert C["C_na"] is True
    assert C["score"] is None


def test_09_a4_foreign_token(tmp_poligon: dict) -> None:
    """A4: \u043f\u0440\u043e\u0432\u0435\u0440\u043a\u0430 \u0440\u0430\u0431\u043e\u0442\u044b foreign_tokens \u0434\u043b\u044f en2ru.

    \u0414\u043b\u044f en2ru: \u043b\u0430\u0442\u0438\u043d\u0438\u0446\u0430 \u0432 \u043f\u0435\u0440\u0435\u0432\u0435\u0434\u0451\u043d\u043d\u043e\u043c \u0442\u0435\u043a\u0441\u0442\u0435 \u0432\u043d\u0435 allowlist \u2192 A4 False.
    \u0421 \u0442\u043e\u043a\u0435\u043d\u043e\u043c \u0432 allowlist \u2192 A4 True.
    """
    poligon = tmp_poligon
    run_dir = poligon["run_dir"]

    direction = "en2ru"
    poligon["direction"] = direction

    # \u0421\u043e\u0437\u0434\u0430\u0451\u043c en-source \u0438 ru-target \u0444\u0430\u0439\u043b\u044b
    en_source = (
        "# Title\n\nHello world. This is a test.\n\n"
        "Another paragraph about code.\n"
    )
    (poligon["ru_path"]).unlink(missing_ok=True)
    (poligon["en_path"]).write_text(en_source, encoding="utf-8")

    # \u041f\u0435\u0440\u0435\u0432\u043e\u0434 \u0441 \u043a\u0438\u0440\u0438\u043b\u043b\u0438\u0447\u0435\u0441\u043a\u0438\u043c contamination (\u043d\u0435-\u043f\u0435\u0440\u0435\u0432\u043e\u0434)
    contaminated_translated = (
        "# Title\n\nHello \u043f\u0440\u0438\u0432\u0435\u0442 world. Test again.\n\n"
        "Clean paragraph.\n"
    )
    _make_fake_artifacts(run_dir, en_source, contaminated_translated)

    invoker1 = FakeInvoker(judge_response='{"errors": []}')
    fm1 = evaluate_run(
        poligon["repo_root"], poligon["pair"],
        direction=direction, glossary=True, repeat=1,
        run_dir=run_dir, invoker=invoker1,
    )
    # \u041a\u0438\u0440\u0438\u043b\u043b\u0438\u0447\u0435\u0441\u043a\u0438\u0439 \u0442\u043e\u043a\u0435\u043d '\u043f\u0440\u0438\u0432\u0435\u0442' \u043d\u0435 \u0432 allowlist \u2192 A4 False
    assert fm1["blocks"]["A"]["A4"] is False

    # \u0414\u043e\u0431\u0430\u0432\u043b\u044f\u0435\u043c \u043a\u0438\u0440\u0438\u043b\u043b\u0438\u0446\u0443 \u0432 allowlist
    cyr_word = "\u043f\u0440\u0438\u0432\u0435\u0442"
    allow_path = poligon["repo_root"] / "testbed" / "allowlist.txt"
    allow_path.write_text("title\nfirst\nline\nof\ntext\n" + cyr_word + "\n", encoding="utf-8")

    invoker2 = FakeInvoker(judge_response='{"errors": []}')
    fm2 = evaluate_run(
        poligon["repo_root"], poligon["pair"],
        direction=direction, glossary=True, repeat=1,
        run_dir=run_dir, invoker=invoker2,
    )
    assert fm2["blocks"]["A"]["A4"] is True


def test_10_p_violations(tmp_poligon: dict) -> None:
    """p_violations \u2192 P_run count 1, valid=False, fail_reason 'process'."""
    poligon = tmp_poligon
    run_dir = poligon["run_dir"]

    translated = (
        "# Title\n\n"
        "First line of text.\n\n"
        "Second line contains code: foo()\n\n"
        "First line of text is repeated.\n"
    )
    _make_fake_artifacts(run_dir, poligon["ru_md"], translated)

    violations = [{"rule": "1.1", "citation": "some citation text"}]
    invoker = FakeInvoker(judge_response='{"errors": []}')
    fm = evaluate_run(
        poligon["repo_root"], poligon["pair"],
        direction=poligon["direction"], glossary=True, repeat=1,
        run_dir=run_dir, invoker=invoker,
        p_violations=violations,
    )

    assert fm["blocks"]["P_run"]["count"] == 1
    assert fm["valid"] is False
    assert fm["fail_reason"] == "process"


def test_11_write_grade(tmp_poligon: dict) -> None:
    """write_grade: \u0444\u0430\u0439\u043b \u0441\u043e\u0437\u0434\u0430\u043d, \u043f\u0430\u0440\u0441\u0438\u0442\u0441\u044f parse_grade_md, front matter \u0432\u0430\u043b\u0438\u0434\u0435\u043d."""
    poligon = tmp_poligon
    run_dir = poligon["run_dir"]

    translated = (
        "# Title\n\n"
        "First line of text.\n\n"
        "Second line contains code: foo()\n\n"
        "First line of text is repeated.\n"
    )
    _make_fake_artifacts(run_dir, poligon["ru_md"], translated)

    invoker = FakeInvoker(
        judge_response='{"errors": []}',
        c_responses=[{"id": "NM-01", "pass": True}, {"id": "NM-02", "pass": True}],
    )
    fm = evaluate_run(
        poligon["repo_root"], poligon["pair"],
        direction=poligon["direction"], glossary=True, repeat=1,
        run_dir=run_dir, invoker=invoker,
    )

    from testbed.eval.grade import parse_grade_md
    grade_path = write_grade(run_dir, fm)
    assert grade_path.exists()

    md_text = grade_path.read_text(encoding="utf-8")
    parsed_fm = parse_grade_md(md_text)
    assert parsed_fm["spec_version"] == "1.3"
    assert parsed_fm["pair"] == poligon["pair"]

    from testbed.eval.grade import validate_frontmatter
    validate_frontmatter(parsed_fm)


def test_12_terms_base_not_in_conveyor_input(tmp_poligon: dict) -> None:
    """\u042d\u0442\u0430\u043b\u043e\u043d\u043d\u0430\u044f \u0431\u0430\u0437\u0430 \u041d\u0415 \u043f\u043e\u043f\u0430\u0434\u0430\u0435\u0442 \u0432 \u043a\u043e\u043d\u0432\u0435\u0439\u0435\u0440\u043d\u044b\u0439 \u0432\u0445\u043e\u0434.

    terms_text \u0441\u043e\u0434\u0435\u0440\u0436\u0438\u0442 tgt/anti, \u043d\u043e \u041d\u0415 \u0441\u043e\u0434\u0435\u0440\u0436\u0438\u0442 \u0441\u043e\u0434\u0435\u0440\u0436\u0438\u043c\u043e\u0435 NOTES.
    """
    poligon = tmp_poligon
    run_dir = poligon["run_dir"]

    translated = (
        "# Title\n\n"
        "First line of text.\n\n"
        "Second line contains code: foo()\n\n"
        "First line of text is repeated.\n"
    )
    _make_fake_artifacts(run_dir, poligon["ru_md"], translated)

    captured_terms: list[str] = []

    class TrackingInvoker(EvalInvoker):
        def run_judge(self, source_text, translated_text, direction, terms_text):
            captured_terms.append(terms_text)
            return '{"errors": []}'
        def run_b(self, source_text, translated_text, reference_text, direction, terms_text):
            return '{"B1": 3, "B2": 3, "B3": 3, "B4": 3}'
        def run_c(self, source_text, translated_text, items_text):
            return [{"id": "NM-01", "pass": True}, {"id": "NM-02", "pass": True}]

    invoker = TrackingInvoker()
    fm = evaluate_run(
        poligon["repo_root"], poligon["pair"],
        direction=poligon["direction"], glossary=True, repeat=1,
        run_dir=run_dir, invoker=invoker,
    )

    assert len(captured_terms) >= 1
    terms_text = captured_terms[0]
    assert "commit" in terms_text       # tgt
    assert "commits" in terms_text      # anti
    # \u041d\u0415 \u0434\u043e\u043b\u0436\u043d\u043e \u0441\u043e\u0434\u0435\u0440\u0436\u0430\u0442\u044c \u0441\u043e\u0434\u0435\u0440\u0436\u0438\u043c\u043e\u0435 \u0438\u0437 NOTES (\u043f\u0435\u0440\u0432\u0430\u044f \u0441\u0442\u0440\u043e\u043a\u0430 \u0442\u0435\u043a\u0441\u0442\u0430)
    assert "\u043f\u0435\u0440\u0432\u0430\u044f" not in terms_text.lower()


def test_13_run_id_format(tmp_poligon: dict) -> None:
    """run_id: domain/pair--direction--[gloss|nogloss] [--rN]."""
    poligon = tmp_poligon
    run_dir = poligon["run_dir"]

    translated = (
        "# Title\n\n"
        "First line of text.\n\n"
        "Second line contains code: foo()\n\n"
        "First line of text is repeated.\n"
    )
    _make_fake_artifacts(run_dir, poligon["ru_md"], translated)

    invoker = FakeInvoker(judge_response='{"errors": []}')
    fm = evaluate_run(
        poligon["repo_root"], poligon["pair"],
        direction=poligon["direction"], glossary=True, repeat=1,
        run_dir=run_dir, invoker=invoker,
    )
    assert fm["run_id"] == "test-domain/test-pair--ru2en--gloss"

    fm_r2 = evaluate_run(
        poligon["repo_root"], poligon["pair"],
        direction=poligon["direction"], glossary=False, repeat=2,
        run_dir=run_dir, invoker=FakeInvoker(),
    )
    assert fm_r2["run_id"] == "test-domain/test-pair--ru2en--nogloss--r2"


# ------------------------------------------------------------------
# Регрессия: резолвер путей полигона (реальная раскладка domains/.../docs/)
# ------------------------------------------------------------------

class TestResolvePolygonLayout:
    """evaluate-хелперы обязаны находить полигон в реальной раскладке
    testbed/domains/<domain>/docs/<pair>/, а не только в legacy testbed/<domain>/<pair>/."""

    def _mk(self, repo: Path, *, canonical: bool):
        domain, pair = "dom", "pp"
        if canonical:
            d = repo / "testbed" / "domains" / domain / "docs" / pair
            gdir = repo / "testbed" / "domains" / domain
        else:  # legacy §1
            d = repo / "testbed" / domain / pair
            gdir = repo / "testbed" / domain
        d.mkdir(parents=True)
        gdir.mkdir(parents=True, exist_ok=True)
        d.joinpath("en.md").write_text("English source text here.\n", encoding="utf-8")
        d.joinpath("ru.md").write_text("Русский эталон текста.\n", encoding="utf-8")
        d.joinpath("NOTES.md").write_text("## Термины\n", encoding="utf-8")
        gdir.joinpath("glossary.txt").write_text("# пусто\n", encoding="utf-8")

    def test_canonical_layout_resolves(self, tmp_path):
        from testbed.eval import evaluate as ev
        self._mk(tmp_path, canonical=True)
        src = ev._polygon_source(tmp_path, "dom/pp", "en2ru")
        assert src == tmp_path / "testbed" / "domains" / "dom" / "docs" / "pp" / "en.md"
        assert src.exists()
        ref = ev._polygon_reference(tmp_path, "dom/pp", "en2ru")
        assert ref is not None and ref.name == "ru.md"
        assert ev._polygon_notes(tmp_path, "dom/pp").exists()
        assert ev._domain_glossary_text(tmp_path, "dom") == "# пусто\n"

    def test_legacy_layout_resolves(self, tmp_path):
        from testbed.eval import evaluate as ev
        self._mk(tmp_path, canonical=False)
        src = ev._polygon_source(tmp_path, "dom/pp", "ru2en")
        assert src == tmp_path / "testbed" / "dom" / "pp" / "ru.md"
        assert src.exists()

    def test_a3_uses_same_original_as_runner(self, tmp_path):
        """A3 сверяет runs source.md с оригиналом из реальной раскладки."""
        from testbed.eval import evaluate as ev
        self._mk(tmp_path, canonical=True)
        run_dir = tmp_path / "runs" / "b" / "dom/pp--en2ru--gloss"
        run_dir.mkdir(parents=True)
        # копия, идентичная каноническому en.md
        src = ev._polygon_source(tmp_path, "dom/pp", "en2ru")
        run_dir.joinpath("source.md").write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        ok, viol = ev._check_A3(tmp_path, "dom/pp", "en2ru", run_dir)
        assert ok is True and viol == []
