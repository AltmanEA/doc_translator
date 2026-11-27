"""Извлечение «чистой прозы» из Markdown/текста.

Заменяет все не-прозаические области на одиночные пробелы, сохраняя
относительное расположение прозаических слов.

Публичный интерфейс:
    prose_text(text)      → строка без не-прозы
    prose_word_tokens(...)→ список токенов слов
    count_prose_words(...)→ количество токенов
    foreign_tokens(...)   → A4: инородные язык-токены
"""

import re


# ──────────────────────────────────────────────────────────────────────────────
# Приватная функция-«вырезатель» не-прозаических областей
# ──────────────────────────────────────────────────────────────────────────────

def _cut_nonprose(text: str) -> str:
    """Заменить все не-прозаические области на одиночные пробелы.

    Результат склеивается одной строкой; пробелы и переводы строк
    равнозначны как разделители.
    """

    # --- 0. YAML-frontmatter (`---` … `---` в начале файла) --------------------
    # Находка тестового прогона 2026-11-27 (EVAL_IMPROVEMENT_PLAN §1.3): ключи
    # YAML-шапки (`title`, `slug`, `page-type`, …) попадали в прозу и считались
    # «иностранными» токенами A4, а также завышали W (знаменатель M).
    # Блок удаляется, только если файл НАЧИНАЕТСЯ со строки `---` и закрывающий
    # `---` (или YAML-эквивалент `...`) найден ниже; иначе это не frontmatter
    # (например, горизонтальные правила) и текст остаётся как есть.
    fm_lines = text.lstrip("\ufeff").split("\n")
    if fm_lines and fm_lines[0].strip() == "---":
        for k in range(1, len(fm_lines)):
            if fm_lines[k].strip() in ("---", "..."):
                text = "\n".join(fm_lines[k + 1:])
                break

    # --- 1. Фенсы ``` и ~~~ (построчный сканер) -------------------------------
    lines = text.split("\n")
    kept_lines: list[str] = []
    i = 0

    while i < len(lines):
        line = lines[i]
        open_m = re.match(r"^(`{3,}|~{3,})(.*)$", line)
        if open_m:
            fence_char = open_m.group(1)[0]
            min_len = len(open_m.group(1))

            j = i + 1
            found_close = False
            while j < len(lines):
                close_m = re.match(
                    r"^(" + re.escape(fence_char) + r"{" + str(min_len) + r",})\s*$",
                    lines[j],
                )
                if close_m:
                    found_close = True
                    break
                j += 1

            if not found_close:
                # Незакрытый фенс: всё до конца файла пропускаем
                i = len(lines)
            else:
                # Блок [i..j] полностью удаляется
                i = j + 1
        else:
            kept_lines.append(line)
            i += 1

    text = "\n".join(kept_lines)

    # --- 2. Indented код (4 пробела или таб в начале строки) ------------------
    new_lines: list[str] = []
    for ln in text.split("\n"):
        if ln.startswith("    ") or ln.startswith("\t"):
            continue                          # удалённый код — пропускаем строку
        else:
            new_lines.append(ln)
    text = "\n".join(new_lines)

    # --- 3. HTML <pre>…</pre> ------------------------------------------------
    text = re.sub(r"<pre\b[^>]*>.*?</pre>", " ", text, flags=re.IGNORECASE | re.DOTALL)

    # --- 4. Формулы -----------------------------------------------------------

    # 4a. $$ … $$  (многострочные / однострочные)
    text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.DOTALL)

    # 4b. \[…\]  (escape-версия блочной формулы)
    text = re.sub(r"\\\[\s*.*?\s*\\\]", " ", text, flags=re.DOTALL)

    # 4c. \( ...\)  (inline-формула, escape)
    text = re.sub(r"\\\((.*?)\\\)", " ", text)

    # 4d. \begin{...} … \end{...}  (многострочное окружение)
    text = re.sub(
        r"\\begin\s*\{[^}]*\}.*?\\end\s*\{[^}]*\}",
        " ",
        text,
        flags=re.DOTALL,
    )

    # 4e. $ … $  (однострочная формула). Нечётный $ остаётся.
    text = _fix_single_dollars(text)

    # --- 5. Reference-определения ссылок --------------------------------------
    # Удаляем строки вида `[id]: url` или `[id]: <url>` целиком.
    text = re.sub(
        r"^\[[\w-]+\]\s*:\s*(?:<[^>]+>|[^\s]+)\s*$",
        "",
        text,
        flags=re.MULTILINE,
    )

    # --- 6. Голые URL (http/https) --------------------------------------------
    text = re.sub(r"https?://[^\s<>\"\'\)]+", " ", text)

    # --- 7. Автолинки <http://...>, email-автолинки <...@...> -----------------
    # Обрабатываем ПОСЛЕ удаления голых URL, чтобы не конфликтовать:
    # автолинк может содержать URL, который уже был вырезан. Поэтому
    # подставляем обработчик, который вернёт пробел даже если внутри пусто.
    def _autolink_replace(m: "re.Match") -> str:
        inner = m.group(1) or ""
        return " " if inner.strip() else ""

    text = re.sub(r"<https?://[^>]*>", _autolink_replace, text)
    text = re.sub(r"<[^\s<>]+@[^\s<>]+>", " ", text)

    # После замены автолинков могут остаться осколки `< >` — убираем их.
    text = re.sub(r"<\s*>", " ", text)

    # --- 8. Markdown-ссылки [text](url) — текст остаётся, URL — нет ----------
    def _replace_md_link(m: "re.Match") -> str:
        inner = m.group(0)
        idx = inner.index("]")
        return inner[1:idx] if idx > 0 else ""

    text = re.sub(r"\[[^\]]*\]\([^)]*\)", _replace_md_link, text)

    # --- 9. Шорткоды {{…}} ----------------------------------------------------
    text = re.sub(r"\{\{.*?\}\}", " ", text, flags=re.DOTALL)

    # --- 10. Вызовы разметки [!WARNING] и пр. ---------------------------------
    text = re.sub(
        r"\[!(?:WARNING|NOTE|TIP|IMPORTANT|CAUTION)\]",
        " ",
        text,
    )

    # --- 11. Инлайн-код ``…`` и `…` -------------------------------------------
    text = re.sub(r"``[^\n]*?``", " ", text)
    text = re.sub(r"`[^\n]*?`", " ", text)

    # --- Склеивание ------------------------------------------------------------
    # Переводы строк и множественные пробелы → один пробел.
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n", " ", text)
    return text.strip()


def _fix_single_dollars(text: str) -> str:
    """Замена парных $ … $ внутри каждой строки.

    Нечётный одиночный `$` оставляется как есть (описка автора).
    """
    result_parts: list[str] = []
    for raw_line in text.split("\n"):
        out: list[str] = []
        i = 0
        n = len(raw_line)
        while i < n:
            ch = raw_line[i]
            if ch == "$":
                j = raw_line.find("$", i + 1)
                if j != -1:
                    out.append(" ")
                    i = j + 1
                else:
                    out.append("$")
                    i += 1
            else:
                out.append(ch)
                i += 1
        result_parts.append("".join(out))
    return "\n".join(result_parts)


# ──────────────────────────────────────────────────────────────────────────────
# Публичные функции
# ──────────────────────────────────────────────────────────────────────────────

def prose_text(text: str) -> str:
    """Текст оригинала с заменой всех не-прозаических областей на одиночные пробелы.

    Порядок и относительное расположение прозаических слов сохраняются.
    Не-прозаические области заменяются на один пробел.
    """
    return _cut_nonprose(text)


def prose_word_tokens(text: str) -> list[str]:
    """Упорядоченный список слов прозы.

    Слово = максимальная последовательность букв любой письменности
    и дефисов/апострофов **внутри** слова.

    Дефис и апостроф в середине строки являются частью токена
    (run-time → один токен, don't → один токен).
    """
    words: list[str] = []
    current = ""
    for ch in text.replace("\n", " ").replace("\t", " "):
        if ch.isalpha() or ch == "-" or ch == "'":
            current += ch
        elif current:
            stripped = current.strip("-'")
            if stripped:
                words.append(stripped)
            current = ""
    if current:
        stripped = current.strip("-'")
        if stripped:
            words.append(stripped)
    return words


def count_prose_words(text: str) -> int:
    """Количество слов прозы в документе.

    Эквивалентно ``len(prose_word_tokens(prose_text(text)))``.
    """
    return len(prose_word_tokens(prose_text(text)))


def foreign_tokens(
    text: str,
    direction: str,
    allowed: set[str],
) -> list[dict]:
    """A4: находит прозаические токены на «чужом» языке.

    Параметры
    ---------
    text : str
        Очищенный прозаический текст (результат prose_text).
    direction : str
        Направление перевода: ``'ru2en'`` или ``'en2ru'``.
    allowed : set[str]
        Effective допустимый набор исключений, сравнение casefold().

    Возвращает
    ----------
    list[dict]
        ``[{'token': str, 'index': int}, …]`` — токены с «чужим» алфавитом,
        не входящие в allowed.

    «Чужой» язык (§5.5 SPECIFICATION) — язык ОРИГИНАЛА, оставшийся в ПЕРЕВОДЕ:

    - ``ru2en`` (перевод на английский): чужой — кириллица (непереведённый
      русскоязычный фрагмент в английском выходе);
    - ``en2ru`` (перевод на русский): чужой — латиница (непереведённый
      англоязычный фрагмент в русском выходе).
    """
    tokens = prose_word_tokens(text)
    if direction == "ru2en":
        is_foreign = lambda t: any(
            "\u0400" <= c <= "\u04FF" or "\u0500" <= c <= "\u052F" for c in t
        )
    elif direction == "en2ru":
        is_foreign = lambda t: any(c.isascii() and c.isalpha() for c in t)
    else:
        raise ValueError(f"unknown direction: {direction!r}")

    allowed_cf = {a.casefold() for a in allowed}

    results: list[dict] = []
    for i, tok in enumerate(tokens):
        if is_foreign(tok) and tok.casefold() not in allowed_cf:
            results.append({"token": tok, "index": i})
    return results
