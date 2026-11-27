# -*- coding: utf-8 -*-
"""Тесты детерминированного помощника проверки (check_helper.py).

Запуск: python3 -m pytest .agents/skills/translate-document/tools -q
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_helper import build_report  # noqa: E402


def _mk(tmp_path, source, translated, resume=None, direction=None):
    (tmp_path / "source").write_text(source, encoding="utf-8")
    (tmp_path / "translated.md").write_text(translated, encoding="utf-8")
    if resume is not None:
        rd = tmp_path / "resume"
        rd.mkdir(exist_ok=True)
        (rd / "translate.md").write_text(resume, encoding="utf-8")
    return build_report(tmp_path, direction, None)


CLEAN_SRC = (
    "---\ntitle: X\n---\n\n"
    "Используй `polyfill` и `Object.entries()`.\n"
    "{{JSRef}}См. [руководство](/ru/docs/Guide).\n"
    "```js\nconsole.log(1);\n```\n"
)
CLEAN_TR = (
    "---\ntitle: X\n---\n\n"
    "Use a `polyfill` and `Object.entries()`.\n"
    "{{JSRef}}See the [guide](/ru/docs/Guide).\n"
    "```js\nconsole.log(1);\n```\n"
)


class TestCleanRun:
    def test_no_violations(self, tmp_path):
        rep = _mk(tmp_path, CLEAN_SRC, CLEAN_TR, direction="ru2en")
        assert "фактов с пометкой НАРУШЕНИЕ: 0" in rep

    def test_reads_source_md_variant(self, tmp_path):
        (tmp_path / "source.md").write_text(CLEAN_SRC, encoding="utf-8")
        (tmp_path / "translated.md").write_text(CLEAN_TR, encoding="utf-8")
        rep = build_report(tmp_path, "ru2en", None)
        assert "фактов с пометкой НАРУШЕНИЕ: 0" in rep


class TestStructure:
    def test_fence_tampered(self, tmp_path):
        tr = CLEAN_TR.replace("console.log(1);", "console.log(1); // edited")
        rep = _mk(tmp_path, CLEAN_SRC, tr, direction="ru2en")
        assert "листинг" in rep and "изменён побайтово" in rep

    def test_fence_count_differs(self, tmp_path):
        tr = CLEAN_TR + "\n```js\nlet x = 2;\n```\n"
        rep = _mk(tmp_path, CLEAN_SRC, tr, direction="ru2en")
        assert "число фенс-блоков различается" in rep

    def test_fence_directive_changed(self, tmp_path):
        tr = CLEAN_TR.replace("```js", "```javascript")
        rep = _mk(tmp_path, CLEAN_SRC, tr, direction="ru2en")
        assert "директива блока" in rep

    def test_heading_level_changed(self, tmp_path):
        src = CLEAN_SRC.replace("Используй", "## Используй")
        tr = CLEAN_TR.replace("Use a", "### Use a")
        rep = _mk(tmp_path, src, tr, direction="ru2en")
        assert "уровень заголовка" in rep


class TestAlphabet:
    def test_cyrillic_in_ru2en_output(self, tmp_path):
        tr = CLEAN_TR.replace("Use a", "Используй")  # кириллица вне разрешённых мест
        rep = _mk(tmp_path, CLEAN_SRC, tr, direction="ru2en")
        assert "[ru2en]" in rep and "кириллица" in rep

    def test_latin_in_en2ru_output(self, tmp_path):
        src = "Заголовок `x`.\n"
        tr = "Headline `x` leftoverWord.\n"
        rep = _mk(tmp_path, src, tr, direction="en2ru")
        assert "[en2ru]" in rep and "leftoverWord" in rep

    def test_frontmatter_not_flagged(self, tmp_path):
        """Латиница в YAML-шапке — метаданные, не перевод: не флагать (регресс
        ложных срабатываний на MDN-frontmatter)."""
        src = "---\ntitle: Object.entries()\nslug: Web/JavaScript\n---\n\nHello `x`.\n"
        tr = "---\ntitle: Object.entries()\nslug: Web/JavaScript\n---\n\nПривет `x`.\n"
        rep = _mk(tmp_path, src, tr, direction="en2ru")
        assert "slug" not in rep
        assert "фактов с пометкой НАРУШЕНИЕ: 0" in rep

    def test_inline_and_macro_are_allowed(self, tmp_path):
        rep = _mk(tmp_path, CLEAN_SRC, CLEAN_TR, direction="ru2en")
        # латинские идентификаторы в инлайн-коде и URL — вне проверки
        assert "[ru2en] нарушений не обнаружено" in rep


class TestInvariants:
    def test_inline_code_missing(self, tmp_path):
        tr = CLEAN_TR.replace("`Object.entries()`", "entries")
        rep = _mk(tmp_path, CLEAN_SRC, tr, direction="ru2en")
        assert "отсутствует в переводе" in rep
        assert "Object.entries()" in rep

    def test_macro_missing(self, tmp_path):
        tr = CLEAN_TR.replace("{{JSRef}}", "")
        rep = _mk(tmp_path, CLEAN_SRC, tr, direction="ru2en")
        assert "{{JSRef}}" in rep and "отсутствует в переводе" in rep

    def test_url_missing(self, tmp_path):
        tr = CLEAN_TR.replace("/ru/docs/Guide", "/en/docs/Guide")
        rep = _mk(tmp_path, CLEAN_SRC, tr, direction="ru2en")
        assert "/ru/docs/Guide" in rep


class TestResumeHonesty:
    def test_claimed_variant_present(self, tmp_path):
        resume = "- вариант: `полифил` → `polyfill`\n"
        rep = _mk(tmp_path, CLEAN_SRC, CLEAN_TR, resume, direction="ru2en")
        assert "все заявленные варианты найдены" in rep

    def test_liar_detected(self, tmp_path):
        resume = "- вариант: `итерируемый` → `iterable-ish`\n"
        rep = _mk(tmp_path, CLEAN_SRC, CLEAN_TR, resume, direction="ru2en")
        assert "ложное заявление" in rep and "iterable-ish" in rep

    def test_deviations_listed(self, tmp_path):
        resume = "- отступление: L5 — добавлен артикль\n"
        rep = _mk(tmp_path, CLEAN_SRC, CLEAN_TR, resume, direction="ru2en")
        assert "отступление (заявлено переводчиком): L5" in rep

    def test_missing_resume_reported(self, tmp_path):
        rep = _mk(tmp_path, CLEAN_SRC, CLEAN_TR, None, direction="ru2en")
        assert "резюме перевода не сохранено" in rep

    def test_arrow_variants(self, tmp_path):
        for arrow in ("→", "->", "=>"):
            resume = f"- вариант: `полифил` {arrow} `polyfill`\n"
            rep = _mk(tmp_path, CLEAN_SRC, CLEAN_TR, resume, direction="ru2en")
            assert "заявлено вариантов вне глоссария: 1" in rep, arrow
