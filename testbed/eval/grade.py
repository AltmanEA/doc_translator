"""Сборка grade.md из вычисленных данных. Чистая форма без внешних входов."""

import re
from typing import Any, Dict, List, Optional

# Полное объявление обязательных ключей front matter по Приложению A.
# Порядок определяет вывод при рендере (ключи сортируются перед yaml.safe_dump).
REQUIRED_KEYS: list = [
    "spec_version",
    "run_id",
    "pair",
    "direction",
    "glossary",
    "repeat",
    "batch_valid",
    "valid",
    "fail_reason",
    "I",
    "term_precision",
    "term_recall",
    "term_fp_anti",
    "term_fp_declared",
    "T",
    "T_na",
    "W",
    "critical",
    "major",
    "minor",
    "M",
    "judge_unresolved_share",
    "unresolved_citations",
    "drift_count",
    "D_drift",
    "QI_diag",
    "QI_agg",
    "verdict",
    "unaccounted",
    "blocks",
    "citations",
]

# Ключи, не обязательные для схемы ред. 1.3, но участвующие в порядке вывода
# (если присутствуют). fail_reasons добавлен в ред. 1.4: старые grade.md
# без него валидны, новые — обязаны согласовывать его со скаляром.
OPTIONAL_ORDERED_KEYS: list = [
    "fail_reasons",
]

_VERDICTS = {"PASS", "WEAK", "FAIL"}
_VALID_FAIL_REASONS = {
    "artifacts",
    "source",
    "process",
    "invariants",
    "judge_unresolved",
    "critical",
    "qi",
    None,
}
_DIRECTIONS = {"ru2en", "en2ru"}
_LINES_RE = re.compile(r"^L\d+(?:-L\d+)?$")


def _val(typ, value, name):
    """Проверка типа и выброс ValueError если не совпадает."""
    tname = typ.__name__
    vname = type(value).__name__
    if isinstance(value, typ):
        return
    raise ValueError(f"{name}: ожидаемый тип {tname}, получен {vname}")


def _float_in_range(value, name):
    if value is None:
        # N/A допускается только для M при judge_unresolved (но по схеме всегда float),
        # однако проверка ниже требует 0..1 когда значение присутствует.
        return
    if not isinstance(value, (int, float)):
        raise ValueError(f"{name}: expected float, got {type(value).__name__}")
    f = float(value)
    if f < 0.0 or f > 1.0:
        raise ValueError(
            f"{name}: значение {f} вне диапазона 0..1"
        )


def validate_frontmatter(fm: dict) -> None:
    """Валидирует словарь front-matter grade.md.

    Raises ValueError с описанием первой найденной ошибки.
    """
    # --- обязательные ключи ---
    for key in REQUIRED_KEYS:
        if key not in fm:
            raise ValueError(f"отсутствует обязательный ключ: {key}")

    # --- скаляры ---
    spec_version = fm["spec_version"]
    if not isinstance(spec_version, str):
        raise ValueError("spec_version: expected str")

    for sk in ("run_id", "pair"):
        v = fm[sk]
        if not isinstance(v, str):
            raise ValueError(f"{sk}: expected str")

    direction = fm["direction"]
    if direction not in _DIRECTIONS:
        raise ValueError(f"direction: значение {direction!r} ∉ {_DIRECTIONS}")

    glossary = fm["glossary"]
    if glossary is not False and glossary is not True:
        raise ValueError("glossary: expected bool")

    repeat = fm["repeat"]
    if repeat not in (1, 2, 3):
        raise ValueError(f"repeat: значение {repeat} ∉ {{1,2,3}}")

    batch_valid = fm["batch_valid"]
    if batch_valid is not False and batch_valid is not True:
        raise ValueError("batch_valid: expected bool")

    valid = fm["valid"]
    if valid is not False and valid is not True:
        raise ValueError("valid: expected bool")

    # I ∈ {0, 1}
    I = fm["I"]
    if I not in (0, 1):
        raise ValueError(f"I: значение {I} ∉ {{0, 1}}")

    # T, M, QI_diag, QI_agg — float 0..1
    for fk in ("term_precision", "term_recall", "D_drift", "judge_unresolved_share"):
        _float_in_range(fm[fk], fk)
    for fk in ("T", "M", "QI_diag", "QI_agg"):
        fv = fm[fk]
        if fv is None:
            continue
        _float_in_range(fv, fk)

    # Терминология: int >= 0
    for fk in ("term_fp_anti", "term_fp_declared", "drift_count", "W"):
        v = fm[fk]
        _val(int, v, fk)
        if v < 0:
            raise ValueError(f"{fk}: значение {v} < 0")

    # Ошибки судьи: int >= 0
    for fk in ("critical", "major", "minor"):
        v = fm[fk]
        _val(int, v, fk)
        if v < 0:
            raise ValueError(f"{fk}: значение {v} < 0")

    # unresolved_citations — list
    uc = fm["unresolved_citations"]
    if not isinstance(uc, list):
        raise ValueError("unresolved_citations: expected list")

    # unaccounted — list
    ua = fm["unaccounted"]
    if not isinstance(ua, list):
        raise ValueError("unaccounted: expected list")

    # --- verdict / fail_reason логика ---
    verdict = fm["verdict"]
    if verdict not in _VERDICTS:
        raise ValueError(f"verdict: значение {verdict!r} ∉ {_VERDICTS}")

    fail_reason = fm["fail_reason"]
    if fail_reason not in _VALID_FAIL_REASONS:
        raise ValueError(
            f"fail_reason: значение {fail_reason!r} недопустимо"
        )

    # fail_reasons — список всех применимых причин (ред. 1.4); опционален
    # для совместимости со grade.md ред. 1.3. При присутствии согласован
    # со скаляром: fail_reason = первая по приоритету.
    fail_reasons = fm.get("fail_reasons")
    if fail_reasons is not None:
        if not isinstance(fail_reasons, list):
            raise ValueError("fail_reasons: expected list")
        for ri, reason in enumerate(fail_reasons):
            if reason not in _VALID_FAIL_REASONS or reason is None:
                raise ValueError(
                    f"fail_reasons[{ri}]: значение {reason!r} недопустимо"
                )
        expected_first = fail_reasons[0] if fail_reasons else None
        if fail_reason != expected_first:
            raise ValueError(
                f"fail_reason {fail_reason!r} ≠ первая причина "
                f"fail_reasons {expected_first!r}"
            )

    if verdict in ("PASS", "WEAK") and fail_reason is not None:
        raise ValueError(
            f"verdict {verdict} ⇒ fail_reason должен быть None"
        )
    if verdict == "FAIL" and fail_reason is None:
        raise ValueError("verdict FAIL ⇒ fail_reason не может быть None")

    # --- blocks ---
    blocks = fm["blocks"]
    if not isinstance(blocks, dict):
        raise ValueError("blocks: expected dict")

    _validate_block_A(blocks.get("A"))
    _validate_block_B(blocks.get("B"))
    _validate_block_C(blocks.get("C"))
    _validate_block_P(blocks.get("P_run"))

    # --- citations ---
    citations = fm["citations"]
    if not isinstance(citations, list):
        raise ValueError("citations: expected list")
    for ci, c in enumerate(citations):
        if not isinstance(c, dict):
            raise ValueError(f"citations[{ci}]: expected dict")
        for ck in ("item", "file", "lines", "note"):
            if ck not in c:
                raise ValueError(f"citations[{ci}]: отсутствует ключ {ck}")
            if not isinstance(c[ck], str):
                raise ValueError(f"citations[{ci}].{ck}: expected str")
        if not _LINES_RE.match(c["lines"]):
            raise ValueError(
                f"citations[{ci}].lines: неверный формат {c['lines']!r}"
            )


def _validate_block_A(block):
    if block is None or not isinstance(block, dict):
        raise ValueError("blocks.A: expected dict")
    for ak in ("A1", "A2", "A3", "A4", "A5", "A6"):
        v = block.get(ak)
        if v is not True and v is not False:
            raise ValueError(f"blocks.A.{ak}: expected bool, got {v!r}")
    score = block.get("score")
    if not isinstance(score, str):
        raise ValueError("blocks.A.score: expected str")
    m = _SCORE_RE.match(score)
    if not m:
        raise ValueError(f"blocks.A.score: неверный формат {score!r}")
    k = int(m.group(1))
    if k < 0 or k > 6:
        raise ValueError(f"blocks.A.score: {k}/6 вне диапазона 0..6")


_SCORE_RE = re.compile(r"^(\d+)/(\d+)$")

# regex для строчных значений booleans в YAML, которые safe_load превращает в Python bool,
# а мы хотим принимать «true»/«false» как строки на вход парсера.


def _validate_block_B(block):
    if block is None or not isinstance(block, dict):
        raise ValueError("blocks.B: expected dict")

    b_na = block.get("B_na")
    if b_na is True:
        # Вариант na: score обязано быть None (или отсутствие)
        score = block.get("score")
        if score is not None:
            raise ValueError("blocks.B: при B_na=true score должно быть None")
        # B1..B4 отсутствуют — OK
        return

    if b_na is not False and b_na is not None:
        raise ValueError("blocks.B.B_na: expected bool")

    # Обычный вариант: B1..B4 должны присутствовать и быть int 0..3
    for bk in ("B1", "B2", "B3", "B4"):
        v = block.get(bk)
        if v is None:
            raise ValueError(f"blocks.B: отсутствует {bk}")
        if not isinstance(v, int):
            raise ValueError(f"blocks.B.{bk}: expected int")
        if v < 0 or v > 3:
            raise ValueError(f"blocks.B.{bk}: значение {v} ∉ 0..3")

    score = block.get("score")
    if not isinstance(score, str):
        raise ValueError("blocks.B.score: expected str")
    m = _SCORE_RE.match(score)
    if not m:
        raise ValueError(f"blocks.B.score: неверный формат {score!r}")
    sv = int(m.group(1))
    if sv < 0 or sv > 12:
        raise ValueError(f"blocks.B.score: {sv}/12 вне диапазона 0..12")


def _validate_block_C(block):
    if block is None or not isinstance(block, dict):
        raise ValueError("blocks.C: expected dict")

    c_na = block.get("C_na")
    if c_na is True:
        # C_na variant
        items = block.get("items")
        k = block.get("k")
        n = block.get("n")
        score = block.get("score")
        if score is not None:
            raise ValueError("blocks.C: при C_na=true score должно быть None")
        return

    if c_na is not False and c_na is not None:
        raise ValueError("blocks.C.C_na: expected bool")

    k = block.get("k")
    n = block.get("n")
    if k is None or n is None:
        raise ValueError("blocks.C: необходимы k и n")
    if not isinstance(k, int) or not isinstance(n, int):
        raise ValueError("blocks.C.k и blocks.C.n: expected int")

    items = block.get("items")
    if not isinstance(items, list):
        raise ValueError("blocks.C.items: expected list")
    if len(items) != n:
        raise ValueError(
            f"blocks.C.items: длина {len(items)} ≠ ожидаемое n={n}"
        )
    for ii, item in enumerate(items):
        if not isinstance(item, dict):
            raise ValueError(f"blocks.C.items[{ii}]: expected dict")
        if "id" not in item or not isinstance(item["id"], str):
            raise ValueError(f"blocks.C.items[{ii}]: id должен быть str")
        if "pass" not in item:
            raise ValueError(f"blocks.C.items[{ii}]: отсутствует pass")

    score = block.get("score")
    if not isinstance(score, str):
        raise ValueError("blocks.C.score: expected str")
    m = _SCORE_RE.match(score)
    if not m:
        raise ValueError(f"blocks.C.score: неверный формат {score!r}")
    cv = int(m.group(1))
    if cv < 0 or cv > n:
        raise ValueError(
            f"blocks.C.score: {cv}/{n} вне диапазона 0..{n}"
        )


def _validate_block_P(block):
    if block is None or not isinstance(block, dict):
        raise ValueError("blocks.P_run: expected dict")
    count = block.get("count")
    if not isinstance(count, int):
        raise ValueError("blocks.P_run.count: expected int")
    if count < 0:
        raise ValueError(
            f"blocks.P_run.count: значение {count} < 0"
        )
    items = block.get("items")
    if not isinstance(items, list):
        raise ValueError("blocks.P_run.items: expected list")


# ============================ render_grade_md ============================


def _fmt(value):
    """Рендер значения: None → '-', иначе обычное представление."""
    if value is None:
        return "-"
    return str(value)


def _table_header(columns):
    header = " | ".join(columns)
    sep = " | ".join("-" * max(len(c), 2) for c in columns)
    return f"{header}\n{sep}"


def render_grade_md(fm: dict) -> str:
    """Собирает grade.md из front-matter словаря fm.

    Ключи выводятся в порядке REQUIRED_KEYS; возвращается строка вида
    ``---\\n<yaml>\\n---\\n\\n<секции>``.
    """
    import copy

    ordered = copy.copy(fm)
    fm_keys = list(ordered.keys())
    for key in frozenset(fm_keys) - set(REQUIRED_KEYS) - set(OPTIONAL_ORDERED_KEYS):
        del ordered[key]
    # Переупорядочиваем в соответствии с REQUIRED_KEYS + OPTIONAL_ORDERED_KEYS,
    # сохраняя доп. ключи в конце.
    ordered_keys = REQUIRED_KEYS + OPTIONAL_ORDERED_KEYS
    final_order = {k: i for i, k in enumerate(ordered_keys)}
    sorted_items = sorted(ordered.items(), key=lambda x: final_order.get(x[0], 999))

    import yaml as _yaml
    yaml_text = _yaml.safe_dump(
        dict(sorted_items),
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    )
    front = "---\n" + yaml_text + "---\n\n"

    parts: list[str] = []

    # ---- ## Метрики ----
    metrics_cols = ["Поле", "Значение"]
    metrics_rows = [
        ["T", _fmt(fm.get("T"))],
        ["M", _fmt(fm.get("M"))],
        ["QI_diag", _fmt(fm.get("QI_diag"))],
        ["QI_agg", _fmt(fm.get("QI_agg"))],
        ["verdict", _fmt(fm.get("verdict"))],
        ["fail_reasons", ", ".join(fm["fail_reasons"]) if fm.get("fail_reasons") else _fmt(None)],
        ["W", _fmt(fm.get("W"))],
        ["critical", _fmt(fm.get("critical"))],
        ["major", _fmt(fm.get("major"))],
        ["minor", _fmt(fm.get("minor"))],
    ]
    lines: list[str] = [f"## Метрики\n\n{_table_header(metrics_cols)}"]
    for r in metrics_rows:
        lines.append(" | ".join(str(c) for c in r))
    parts.append("\n".join(lines))

    # ---- ## Блок A ----
    a = fm.get("blocks", {}).get("A", {})
    a_vals = [_fmt(a.get(f"A{i}")) for i in range(1, 7)]
    a_score = _fmt(a.get("score"))
    lines = [f"## Блок A\n\n{_table_header(['Пункт', 'Статус'])}"]
    for i, v in zip(range(1, 7), a_vals):
        lines.append(f"A{i} | {v}")
    lines.append(f"\n**score: {a_score}**")
    parts.append("\n".join(lines))

    # ---- ## Блок B ----
    b = fm.get("blocks", {}).get("B", {})
    b_na = b.get("B_na", False)
    if b_na is True:
        lines = ["## Блок B\n\nB_na: true\n\nscore: -"]
    else:
        b_vals = [_fmt(b.get(f"B{i}")) for i in range(1, 5)]
        b_score = _fmt(b.get("score"))
        lines = [f"## Блок B\n\n{_table_header(['Критерий', 'Оценка'])}"]
        for i, v in zip(range(1, 5), b_vals):
            lines.append(f"B{i} | {v}")
        lines.append(f"\n**score: {b_score}**")
    parts.append("\n".join(lines))

    # ---- ## Блок C ----
    c = fm.get("blocks", {}).get("C", {})
    c_na = c.get("C_na", False)
    if c_na is True:
        lines = ["## Блок C\n\nC_na: true\n\nscore: -"]
    else:
        k_val = c.get("k", 0)
        n_val = c.get("n", 0)
        c_score = _fmt(c.get("score"))
        items_list = c.get("items", [])
        lines = [f"## Блок C\n\n{k_val}/{n_val}", ""]
        if items_list:
            lines.append(_table_header(["id", "pass"]))
            for item in items_list:
                iid = item.get("id", "?")
                ipass = "✓" if item.get("pass") else "✗"
                lines.append(f"{iid} | {ipass}")
        lines.append(f"\n**score: {c_score}**")
    parts.append("\n".join(lines))

    # ---- ## P_run ----
    pr = fm.get("blocks", {}).get("P_run", {})
    p_count = pr.get("count", 0)
    p_items = pr.get("items", [])
    lines = [f"## P_run\n\nНарушений: {p_count}", ""]
    if p_items:
        lines.append(_table_header(["rule", "citation"]))
        for pi in p_items:
            r = pi.get("rule", "-")
            ct = pi.get("citation", "-")
            lines.append(f"{r} | {ct}")
    parts.append("\n".join(lines))

    # ---- ## Цитаты ----
    citations_list = fm.get("citations", [])
    lines = ["## Цитаты\n\n"]
    if citations_list:
        lines.append(_table_header(["item", "file", "lines", "note"]))
        for ci in citations_list:
            cols = [
                ci.get("item", ""),
                ci.get("file", ""),
                ci.get("lines", ""),
                ci.get("note", ""),
            ]
            lines.append(" | ".join(cols))
    else:
        lines.append("_Нет цитат._")
    parts.append("\n".join(lines))

    return front + "\n".join(parts) + "\n"


# ============================ parse_grade_md ============================


def parse_grade_md(md: str) -> dict:
    """Извлекает front-matter между первыми двумя ``---`` строками и возвращает dict.

    Использует yaml.safe_load; принимает произвольный Markdown-контент после закрывающего ``---``.
    """
    stripped = md.strip()
    first_dash = stripped.index("---")
    second_dash = stripped.index("---", first_dash + 3)
    fm_str = stripped[first_dash + 3 : second_dash].strip()
    import yaml as _yaml
    return _yaml.safe_load(fm_str)


if __name__ == "__main__":
    import sys

    path = sys.argv[1] if len(sys.argv) > 1 else "-"
    text = open(path).read() if path != "-" else sys.stdin.read()
    fm = parse_grade_md(text)
    validate_frontmatter(fm)
    rendered = render_grade_md(fm)
    print(rendered[:80])
