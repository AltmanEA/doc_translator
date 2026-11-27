# -*- coding: utf-8 -*-
"""Парсер глоссариев в строгом TSV.

Используется для `glossary.txt` (файл домена) и для секции `## Термины`
в NOTES.md — тот же формат, тот же парсер.

Формат по строке:
    src<TAB>tgt<TAB>alts<TAB>anti<TAB>src_alts

Разделитель — СТРОГО U+0009. Строки, начинающиеся с `#`, и пустые строки
игнорируются как комментарии. Колонки 3–5 опциональны, но каждая строка данных
должна содержать хотя бы одну табуляцию; иначе это ValueError с номером строки.
Лишние колонки (>5) → ValueError.

Списковые колонки (`alts`, `anti`, `src_alts`) разбиваются по `;`; пустые
элементы после strip() отбрасываются.

Публичный интерфейс фиксирован (импортирует term_f1.py):
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path

log = logging.getLogger(__name__)

TAB = "\t"
MAX_COLS = 5


# ──────────────────── data class ────────────────────

@dataclass
class GlossaryEntry:
    """Одна словарная статья глоссария."""
    src: str                     # исходный термин (en)
    tgt: str                     # перевод (ru)
    alts: list[str] = field(default_factory=list)
                                  # альтернативные варианты перевода
    anti: list[str] = field(default_factory=list)
                                  # антонимы / не-переводы
    src_alts: list[str] = field(default_factory=list)
                                  # альтернативные варианты исходного термина
    origin: str = "glossary"     # 'glossary' | 'notes'


# ──────────────────── helpers ────────────────────

def _split_semi(text: str) -> list[str]:
    """Разбить строку по ';', trim каждого элемента, отбросить пустые."""
    if not text:
        return []
    parts = text.split(";")
    result = [p.strip() for p in parts if p.strip()]
    return result


def _validate_columns(parts: list[str], line_no: int) -> list[str]:
    """Проверить количество колонок; бросить ValueError если > MAX_COLS."""
    n = len(parts)
    if n > MAX_COLS:
        raise ValueError(
            f"{n} колонок на строке {line_no}: максимум {MAX_COLS}"
        )
    # Расширить до MAX_COLS пробелами для единообразной индексации,
    # чтобы caller мог безопасно читать по индексу.
    while len(parts) < MAX_COLS:
        parts.append("")
    return parts


# ──────────────────── public API ────────────────────

def parse_tsv(text: str, origin: str = "glossary") -> list[GlossaryEntry]:
    """Разбирает TSV-текст. Пустые/комментарные строки пропускает.

    Каждую строку данных (не пустую и не комментарий) необходимо разделить
    минимум одной табуляцией; иначе ValueError с номером строки.

    Args:
        text: текст в формате TSV.
        origin: 'glossary' или 'notes'.

    Returns:
        Список GlossaryEntry.

    Raises:
        ValueError: если найдена «строка данных», которая не содержит
            ни одного символа табуляции.
    """
    entries: list[GlossaryEntry] = []
    lines = text.splitlines()

    for i, raw_line in enumerate(lines, start=1):
        # Пустая строка (полностью) пропускается
        if not raw_line:
            continue

        # Строка только из пробельных символов И БЕЗ табов => пропуск
        # Но строка вида "\\t\\t\\t\\t" (только табы) содержит табы => обрабатываем
        if TAB not in raw_line and not raw_line.strip():
            continue

        # Пропуск комментариев (строка начинается с #)
        if raw_line.lstrip().startswith("#"):
            continue

        # Проверка наличия хотя бы одного таба
        if TAB not in raw_line:
            raise ValueError(
                f"строка {i}: ожидается таблица, но табуляция отсутствует "
                f"(найдены пробелы?): {raw_line!r}"
            )

        # Проверка наличия табуляции
        if TAB not in raw_line:
            raise ValueError(
                f"строка {i}: ожидается таблица, но табуляция отсутствует "
                f"(найдены пробелы?): {raw_line!r}"
            )

        parts = raw_line.split(TAB)
        parts = _validate_columns(parts, i)

        entry = GlossaryEntry(
            src=parts[0].strip(),
            tgt=parts[1].strip(),
            alts=_split_semi(parts[2]),
            anti=_split_semi(parts[3]),
            src_alts=_split_semi(parts[4]),
            origin=origin,
        )
        entries.append(entry)

    return entries


def parse_file(path: str, origin: str = "glossary") -> list[GlossaryEntry]:
    """Читает файл UTF-8 и вызывает parse_tsv.

    Args:
        path: путь к файлу.
        origin: 'glossary' или 'notes'.

    Returns:
        Список GlossaryEntry.
    """
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"файл не найден: {path}")
    text = p.read_text(encoding="utf-8")
    return parse_tsv(text, origin=origin)


def parse_terms_section(notes_text: str) -> list[GlossaryEntry]:
    """Извлекает блок ```terms ... ``` внутри секции '## Термины'
    (или '## Terms') и парсит его parse_tsv(origin='notes').

    Извлекается только первый совпадающий блок ```terms. Текст вне блока
    игнорируется.

    Args:
        notes_text: полный текст NOTES.md.

    Returns:
        Список GlossaryEntry из секции ````terms`.
    """
    import re

    headings = re.compile(
        r"^##\s+(?:Термины|Terms)\s*$", re.MULTILINE
    )

    # Найти позицию заголовка секции
    m_head = headings.search(notes_text)
    if m_head is None:
        return []

    # Найти блок ```terms после заголовка
    head_pos = m_head.end()
    terms_pat = re.compile(
        r"^```(?:terms)\s*\n(.*?)^```\s*$", re.DOTALL | re.MULTILINE
    )
    m_block = terms_pat.search(notes_text, head_pos)
    if m_block is None:
        return []

    block_text = m_block.group(1)
    return parse_tsv(block_text, origin="notes")
