"""Гейт I: сохранность непереводимого.

Извлекает из ОРИГИНАЛА побайтово инвариантные фрагменты и структурные
сигнатуры, затем проверяет их присутствие в ПЕРЕВОДЕ.  Результат `I == 1`,
только если все инварианты целы; иначе — FAIL с детализацией нарушений.

Публичный интерфейс зафиксирован §5.1 SPECIFICATION.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any


# ===================================================================
# Константы нормализации
# ===================================================================

ZERO_WIDTH_CHARS = re.compile(r"[\u200b\ufeff]")  # U+200B, U+FEFF


# ===================================================================
# normalize()
# ===================================================================

def normalize(text: str) -> str:
    """Все 5 шагов нормализации §5.1.

    Порядок (детали не меняются между этапами):
      1) концы строк → \\n;
      2) удаление конечных пробелов;
      3) Unicode NFC;
      4) NBSP (U+00A0) → обычный пробел;
      5) удаление zero-width символов (U+200B, U+FEFF).
    """
    # 1) CRLF / CR → LF
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # 2) Конечные пробелы по строкам
    lines = text.split("\n")
    lines = [line.rstrip() for line in lines]
    text = "\n".join(lines)
    # 3) Unicode NFC
    text = unicodedata.normalize("NFC", text)
    # 4) NBSP → пробел
    text = text.replace("\u00a0", " ")
    # 5) Zero-width chars
    text = ZERO_WIDTH_CHARS.sub("", text)
    return text


# ===================================================================
# extract_invariants()
# ===================================================================

def _extract_fenced(text: str) -> list[str]:
    """Побайтовые fenced-блоки кода: ``` или ~~~ (оба вида).

    Возвращаем содержимое блоков (между маркерами открытия/закрытия),
    целиком как одну строку.
    """
    results: list[str] = []
    i = 0
    lines_list = text.split("\n")
    n = len(lines_list)
    while i < n:
        m = re.match(r"^(`{3,}|~{3,})\s*(.*)?$", lines_list[i])
        if m is not None:
            fence_char = m.group(1)[0]  # '`' or '~'
            fence_len = len(m.group(1))
            i += 1
            content_lines: list[str] = []
            closed = False
            while i < n:
                close_m = re.match(
                    r"^({0}{{{1},}})\s*$".format(re.escape(fence_char), fence_len),
                    lines_list[i],
                )
                if close_m and len(close_m.group(1)) >= fence_len:
                    closed = True
                    break
                content_lines.append(lines_list[i])
                i += 1
            if closed:
                full_block = "\n".join(content_lines)
                results.append(full_block)
        i += 1
    return results


def _mask_fenced(text: str) -> str:
    """Заменяет каждую строку, принадлежащую fenced-блоку (включая оба
    маркера), строкой из пробелов той же длины.

    Назначение: изолировать прозу от кодовых блоков перед поиском inline-кода.
    Внутри fenced-блоков обратные кавычки не являются inline-маркерами — они
    часть синтаксиса блока (в т.ч. сами маркеры ``` / ~~~), и их сканирование
    regex'ом inline-кода порождает ложные «склеенные» спаны через весь документ
    (например ``` между закрывающим ``` одного блока и открывающим ```
    следующего). Содержимое блоков проверяется отдельно (_extract_fenced).

    Структура строк сохраняется (то же число строк), чтобы не сдвигать позиции
    в прозе и не создавать ложных склеек через границы блоков.
    """
    lines = text.split("\n")
    n = len(lines)
    out = list(lines)
    i = 0
    while i < n:
        m = re.match(r"^(`{3,}|~{3,})\s*(.*)?$", lines[i])
        if m is not None:
            fence_char = m.group(1)[0]  # '`' or '~'
            fence_len = len(m.group(1))
            start = i
            i += 1
            closed = False
            while i < n:
                close_m = re.match(
                    r"^({0}{{{1},}})\s*$".format(re.escape(fence_char), fence_len),
                    lines[i],
                )
                if close_m and len(close_m.group(1)) >= fence_len:
                    closed = True
                    break
                i += 1
            if closed:
                # маскируем строки от открывающего до закрывающего маркера вкл.
                for k in range(start, i + 1):
                    out[k] = " " * len(lines[k])
                i += 1
                continue
            # незакрытый блок — маркер оставляем, содержимое не трогаем
        i += 1
    return "\n".join(out)


# Символы «машинного» алфавита: не встречаются в слове естественного языка
# (ни в русском, ни в английском), поэтому их наличие отличает литерал
# синтаксиса от упомянутого термина. Дефис сюда сознательно НЕ включён:
# в русском он обычный элемент слова («по-прежнему»), его включение было бы
# допущением о языке документа (§4 AGENTS).
_CODE_PUNCT = re.compile(r"[()\[\]{}<>|/@#;:.,=+*/\\$%^&~_]")
_WHITESPACE = re.compile(r"\s")


def _is_code_literal(inv: str) -> bool:
    """True, если inline-спан — литерал синтаксиса (его нужно морозить
    побайтово). False — если это упомянутое слово-термин прозы (переводится,
    его судьба — глоссарий/Судья, а не побайтовый гейт I).

    Чисто структурный критерий (форма написания + регистр), БЕЗ словарей и
    допущений о языке документа (§4 AGENTS):

      * заглавная буква → имя API / класс (`Object`, `Map`, `Promise`);
      * цифра → идентификатор/литерал (`utf8`, `l10n`, `x1`);
      * машинный символ → код/путь/выражение (`Object.entries`, `for...in`,
        `foo_bar`, `a==b`, `[]`);
      * пробел/таб → фрагмент выражения (многословный код).

    Голые строчные слова без перечисленного (`entries`, `object`) трактуются
    как упомянутые термины: автор выделил их как понятие, а не потребовал
    воспроизвести литерал. Это осознанная цена: плейсхолдеры (`foo`, `bar`)
    и строчные имена параметров перестают защищаться гейтом,
    зато корректный перевод терминов прозы больше не бракуется (регрессия
    MDN-документов: ложный FAIL на `entries`).
    """
    core = inv.strip("`")
    if not core:
        return False
    if any(c.isupper() for c in core):
        return True
    if any(c.isdigit() for c in core):
        return True
    if _CODE_PUNCT.search(core):
        return True
    if _WHITESPACE.search(core):
        return True
    return False


def _extract_inline_code(text: str) -> list[str]:
    """inline-код одинарными и двойными обратными кавычками.

    Ищем только в прозе: fenced-области (маркеры ``` / ~~~ и их содержимое)
    предварительно маскируются _mask_fenced, иначе regex'ы склеивают backtick'и
    фенс-маркеров через весь документ и порождают ложные инварианты
    (регрессия MDN-документов с частыми фенс-блоками).
    """
    prose = _mask_fenced(text)
    results: list[str] = []
    seen: set[str] = set()
    # Двойные сначала — они длиннее, чтобы не перекрыться одиночными
    for m in re.finditer(r"`{2,}[^`]+`{2,}", prose):
        val = m.group()
        if val not in seen:
            seen.add(val)
            results.append(val)
    for m in re.finditer(r"`[^`]+`", prose):
        val = m.group()
        if val not in seen:
            seen.add(val)
            results.append(val)
    return results


def _extract_urls(text: str) -> list[str]:
    """URL в автолинках <...>, reference-определениях, обычные https:// ."""
    results: list[str] = []
    seen: set[str] = set()

    def add(url: str) -> None:
        norm = normalize(url)
        if norm not in seen:
            seen.add(norm)
            results.append(norm)

    # Автолинки: <https://...>  или  <http://...>  или  <mailto:...>
    for m in re.finditer(r"<((?:https?|ftp|mailto):[^\s>]+)>", text):
        add(m.group(1))

    # Reference-определения: [label]: URL  (с optional title)
    for m in re.finditer(r"^\[[^\]]+\]:\s+(https?://[^\s\(]+)", text, re.MULTILINE):
        add(m.group(1))

    # Обычные URL-ссылки: https:// ... до пробела/конца строки/скобки
    for m in re.finditer(r"(https?://[^\s\)\]>]+)", text):
        add(m.group(1))

    return results


def _extract_paths(text: str) -> list[str]:
    """Файловые пути типа src/main.py, ./config.yaml, ../lib/foo.c."""
    results: list[str] = []
    seen: set[str] = set()

    def add(path: str) -> None:
        normalized = normalize(path)
        if normalized not in seen and normalized.strip():
            seen.add(normalized)
            results.append(normalized)

    # Относительные пути: ./foo, ../foo, ./foo/bar
    for m in re.finditer(r"(?:^|[\"`\s,\(\[{])(\.?/?[a-zA-Z0-9_.\-\/]+(?:\.[a-zA-Z0-9_\-]+)+)", text):
        add(m.group(1))

    # Относительные пути с явным префиксом
    for m in re.finditer(r"(?:\.\/|\.\.\/)[a-zA-Z0-9_.\-\/]+(?:\.[a-zA-Z0-9_\-]+)+", text):
        add(m.group())

    # Абсолютные Unix-пути
    for m in re.finditer(r"/([a-zA-Z0-9_.\-/]+(?:\.[a-zA-Z0-9_\-]+)+)", text):
        add("/" + m.group(1))

    # Пути с расширением файла в общем контексте
    for m in re.finditer(r"(?:^|[\"`\s,\(\[{])([a-zA-Z0-9_.\-\/]+(?:\.[a-zA-Z0-9_\-]+)+)", text):
        add(m.group(1))

    return results


def _extract_markers(text: str) -> list[str]:
    """[!WARNING]-маркеры, HTML-теги (<Tag>.../, </Tag>), шорткоды {{...}}."""
    results: list[str] = []
    seen: set[str] = set()

    def add(marker: str) -> None:
        norm = normalize(marker)
        if norm not in seen:
            seen.add(norm)
            results.append(norm)

    # Admonition markers: [!WARNING], [!NOTE], [!TIP]
    for m in re.finditer(r"\[[!?][A-Z]+\]", text):
        add(m.group())

    # HTML tags — открывающие и закрывающие
    for m in re.finditer(r"</?[A-Za-z][A-Za-z0-9]*\b[^>]*>", text):
        add(m.group())

    # Шорткоды: {{ ... }}
    for m in re.finditer(r"\{\{[^\}]+\}\}", text):
        add(m.group())

    return results


def _extract_formulas(text: str) -> list[str]:
    """Математические формулы: $$..$$, $..$, \\(..\\), \\[..\\].

    Также выделяем нотации вида P(W), L_2, R^n, \\mathrm{...}.
    """
    results: list[str] = []
    seen: set[str] = set()

    def add(formula: str) -> None:
        norm = normalize(formula)
        if norm not in seen:
            seen.add(norm)
            results.append(norm)

    # Display math: $$ ... $$  (multi-line safe via DOTALL)
    for m in re.finditer(r"\$\$.*?\$\$", text, re.DOTALL):
        add(m.group())

    # Inline math: $ ... $
    for m in re.finditer(r"(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)", text):
        add("$" + m.group(1) + "$")

    # \( ... \)
    for m in re.finditer(r"\\\((.+?)\\\)", text):
        add("\\(" + m.group(1) + "\\)")

    # \[ ... \]
    for m in re.finditer(r"\\\[(.+?)\\\]", text):
        add("\\[" + m.group(1) + "\\]")

    # \mathrm{...}
    for m in re.finditer(r"\\mathrm\{[^}]+\}", text):
        add(m.group())

    # Нотации: буква(...): P(W), F(x), Q(X,Y). Одна латинская буква + круглые скобки,
    # внутри нет пробелов и не пустые. Исключаем known English functions.
    excluded_funcs = {"if", "for", "while", "def", "class", "return", "true", "false",
                      "none", "null", "new", "this", "self", "print", "len", "range"}
    for m in re.finditer(r"\b([A-Za-z])(\([^)]*\))(?=\s|$)", text):
        func_name, args = m.group(1), m.group(2)
        # Должно выглядеть как математическая нотация
        if (func_name.isalpha() and len(func_name) <= 3
                and args[1:-1] and " " not in args
                and func_name.lower() not in excluded_funcs):
            add(func_name + args)

    # Подстрочная нотация: W_n, L_2, x_i
    for m in re.finditer(r"\b([A-Za-z][A-Za-z0-9]*)_(\d+)\b", text):
        base, sub = m.group(1), m.group(2)
        add(base + "_" + sub)

    return results


def _extract_notes_lines(notes_text: str | None) -> list[str]:
    """Строки из секции ```invariants внутри NOTES."""
    if notes_text is None:
        return []
    results: list[str] = []
    in_invariant_block = False
    for line in notes_text.split("\n"):
        stripped = line.strip()
        if stripped == "```invariants":
            in_invariant_block = True
            continue
        if in_invariant_block:
            if stripped == "```":
                in_invariant_block = False
                continue
            results.append(stripped)
    return results


def _blank_pre(text: str) -> str:
    """Заменяет содержимое ``<pre>…</pre>`` переводом строк той же высоты.

    Нужно, чтобы indented-сканер не принял строки внутри ``<pre>`` за
    indented-код: ``<pre>``-блоки проверяются отдельно (`_extract_pre`), и их
    строки-«заглушки» пусты (strip() == "") → в indented-блоки не попадают.
    """
    def _blank(m: "re.Match") -> str:
        return "\n" * m.group(0).count("\n")
    return re.sub(r"<pre\b[^>]*>.*?</pre>", _blank, text,
                  flags=re.IGNORECASE | re.DOTALL)


def _extract_indented(text: str) -> list[str]:
    """Indented-код: смежные строки с 4 пробелами или табом в начале.

    Побайтовый инвариант гейта I (§5.1). Fenced-блоки и ``<pre>`` предварительно
    маскируются, чтобы их содержимое (или отступы-маркеры) не породили ложных
    indented-блоков: `_mask_fenced` превращает fenced-строки в пробелы, а
    `_blank_pre` обнуляет строки внутри ``<pre>``.

    Строки, ставшие полностью пробельными после маскирования, не считаются
    кодом (strip() == ""). Пустой блок (только отступы без содержимого) не
    извлекается.
    """
    masked = _blank_pre(_mask_fenced(text))
    lines = masked.split("\n")
    blocks: list[str] = []
    seen: set[str] = set()
    cur: list[str] = []

    def flush() -> None:
        if not cur:
            return
        norm = normalize("\n".join(cur))
        if norm and norm not in seen:
            seen.add(norm)
            blocks.append(norm)
        cur.clear()

    for ln in lines:
        is_code = (ln.startswith("    ") or ln.startswith("\t")) and ln.strip() != ""
        if is_code:
            cur.append(ln)
        else:
            flush()
    flush()
    return blocks


def _extract_pre(text: str) -> list[str]:
    """Содержимое HTML-блоков ``<pre>…</pre>`` (регистронезависимо).

    Побайтовый инвариант гейта I (§5.1). Извлекается только внутреннее
    содержимое (без тегов), нормализованное.
    """
    blocks: list[str] = []
    seen: set[str] = set()
    for m in re.finditer(r"<pre\b[^>]*>(.*?)</pre>", text,
                         flags=re.IGNORECASE | re.DOTALL):
        norm = normalize(m.group(1))
        if norm.strip() and norm not in seen:
            seen.add(norm)
            blocks.append(norm)
    return blocks


def extract_invariants(source_text: str, notes_text: str | None = None) -> dict[str, Any]:
    """Возвращает категории инвариантов (нормализованные значения).

    Возвращаемый словарь содержит ключи:
      'fenced', 'indented', 'pre', 'inline_code', 'urls', 'paths', 'markers',
      'formulas', 'notes_lines'.

    Все значения отнормализованы.
    """
    norm_src = normalize(source_text)

    return {
        "fenced": _extract_fenced(norm_src),
        "indented": _extract_indented(norm_src),
        "pre": _extract_pre(norm_src),
        "inline_code": _extract_inline_code(norm_src),
        "urls": _extract_urls(norm_src),
        "paths": _extract_paths(norm_src),
        "markers": _extract_markers(norm_src),
        "formulas": _extract_formulas(norm_src),
        "notes_lines": _extract_notes_lines(notes_text),
    }


# ===================================================================
# extract_signatures()
# ===================================================================

def extract_signatures(source_text: str) -> dict[str, Any]:
    """{'heading_levels': [int,...], 'tables': [(rows,cols),...], 'footnotes': [id,...]}."""
    norm_src = normalize(source_text)

    # Заголовки: # Level-1 через ###### Level-6
    heading_levels: list[int] = []
    for m in re.finditer(r"^(#{1,6})\s+", norm_src, re.MULTILINE):
        level = len(m.group(1))
        heading_levels.append(level)

    # Таблицы: markdown tables — блок строк где первая строка имеет pipe и separator
    table_dims: list[tuple[int, int]] = []
    lines_list = norm_src.split("\n")
    i = 0
    n = len(lines_list)
    consumed: set[int] = set()
    while i < n:
        if i in consumed:
            i += 1
            continue
        row = lines_list[i]
        # Ищем строку с |, за которой идёт строка с ---
        if "|" in row and "---" in row and i + 1 < n:
            cols = [c for c in row.split("|") if c.strip()]
            num_cols = len(cols)
            if num_cols > 0:
                rows_count = 1  # header
                j = i + 1
                consumed.add(i)
                consumed.add(j)
                # Считаем строки данных
                while j < n:
                    cell_row = lines_list[j]
                    if "|" not in cell_row:
                        break
                    rows_count += 1
                    consumed.add(j)
                    j += 1
                if rows_count > 1:  # минимум header + 1 data row
                    table_dims.append((rows_count, num_cols))
                i = j
                continue
        i += 1

    # Сноски: [^id]
    footnotes: list[str] = []
    for m in re.finditer(r"\[\^(.+?)\]", norm_src):
        footnotes.append(m.group(1))

    return {
        "heading_levels": heading_levels,
        "tables": table_dims,
        "footnotes": footnotes,
    }


# ===================================================================
# check()
# ===================================================================

class Violation(dict[str, Any]):
    """Неизменяемый по структуре тип нарушения."""

    def __init__(self, category: str, expected: str, reason: str,
                 source_span: str) -> None:
        super().__init__(
            category=category,
            expected=expected,
            reason=reason,
            source_span=source_span,
            file_hint="source",
        )


def _find_violations(invariants: dict[str, list[str]],
                     translated_normalized: str) -> list[Violation]:
    """Найти нарушения во всех категориях.

    Возвращает список Violation; каждая содержит source_span — точный текст
    из оригинала для цитирования resolve_citations.py.
    """
    violations: list[Violation] = []

    # --- fenced blocks ---
    for inv in invariants["fenced"]:
        if inv not in translated_normalized:
            violations.append(Violation(
                "fenced",
                inv,
                "fenced code block changed or missing (modified content)",
                inv,
            ))

    # --- indented code (4 пробела / таб) ---
    for inv in invariants["indented"]:
        if inv not in translated_normalized:
            violations.append(Violation(
                "indented",
                inv,
                "indented code block changed or missing (modified content)",
                inv,
            ))

    # --- HTML <pre> blocks ---
    for inv in invariants["pre"]:
        if inv not in translated_normalized:
            violations.append(Violation(
                "pre",
                inv,
                "HTML <pre> block changed or missing (modified content)",
                inv,
            ))

    # --- inline code ---
    # Побайтово замораживаются только литералы синтаксиса (см. _is_code_literal);
    # упомянутые слова-термины прозы не считаются инвариантом побайтовости.
    for inv in invariants["inline_code"]:
        if not _is_code_literal(inv):
            continue
        if inv not in translated_normalized:
            violations.append(Violation(
                "inline_code",
                inv,
                "inline code identifier rewritten or removed",
                inv,
            ))

    # --- URLs ---
    for inv in invariants["urls"]:
        if inv not in translated_normalized:
            violations.append(Violation(
                "urls",
                inv,
                "URL missing from translation",
                inv,
            ))

    # --- paths ---
    for inv in invariants["paths"]:
        if inv not in translated_normalized:
            violations.append(Violation(
                "paths",
                inv,
                "file path changed or removed from translation",
                inv,
            ))

    # --- markers ---
    for inv in invariants["markers"]:
        if inv not in translated_normalized:
            violations.append(Violation(
                "markers",
                inv,
                "markup marker lost in translation",
                inv,
            ))

    # --- formulas ---
    for inv in invariants["formulas"]:
        if inv not in translated_normalized:
            violations.append(Violation(
                "formulas",
                inv,
                "mathematical formula changed or missing",
                inv,
            ))

    # --- notes_lines ---
    for inv in invariants["notes_lines"]:
        if inv not in translated_normalized:
            violations.append(Violation(
                "notes_lines",
                inv,
                "required invariant line absent from translation",
                inv,
            ))

    return violations


def check(source_text: str, translated_text: str,
          notes_text: str | None = None) -> dict[str, Any]:
    """Главная функция гейта I.

    Возвращает:
        {'I': 0|1, 'violations': [Violation,...]}
    где Violation — dict с полями: category, expected, reason, source_span,
    file_hint.  I==1 iff violations пусто.
    """
    # Извлекаем инварианты из оригинала
    invariants = extract_invariants(source_text, notes_text)

    # Нормализуем перевод
    trans_norm = normalize(translated_text)

    # Получаем структурные сигнатуры оригинала и перевода
    orig_sigs = extract_signatures(source_text)
    trans_sigs = extract_signatures(trans_norm)

    violation_list: list[Violation] = []

    # Находим текстовые нарушения
    violation_list.extend(_find_violations(invariants, trans_norm))

    # --- Проверка структурных сигнатур ---

    # 1) Heading levels
    orig_headings = orig_sigs["heading_levels"]
    trans_headings = trans_sigs["heading_levels"]

    if orig_headings != trans_headings:
        violation_list.append(Violation(
            "heading_levels",
            str(orig_headings),
            f"heading level sequence differs: original={orig_headings}, translated={trans_headings}",
            str(orig_headings),
        ))

    # 2) Tables — размерности должны совпадать
    orig_tables = orig_sigs["tables"]
    trans_tables = trans_sigs["tables"]

    for dim in orig_tables:
        if dim not in trans_tables:
            violation_list.append(Violation(
                "tables",
                f"{dim[0]}x{dim[1]}",
                f"table dimension {dim[0]}x{dim[1]} not found in translation (found: {trans_tables})",
                f"{dim[0]} rows, {dim[1]} columns",
            ))

    # 3) Footnotes — идентификаторы
    orig_footnotes = orig_sigs["footnotes"]
    trans_footnotes = trans_sigs["footnotes"]

    for fn_id in orig_footnotes:
        if fn_id not in trans_footnotes:
            violation_list.append(Violation(
                "footnotes",
                f"[^{fn_id}]",
                f"footnote [{fn_id}] missing from translation",
                f"[^{fn_id}]",
            ))

    result: dict[str, Any] = {
        "I": 1 if not violation_list else 0,
        "violations": violation_list,
    }
    return result
