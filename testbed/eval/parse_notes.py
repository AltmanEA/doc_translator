# -*- coding: utf-8 -*-
"""Парсер секций NOTES.md (SPECIFICATION §5.5 блок C, §5.1 строки инвариантов, Приложение B).

Публичный интерфейс фиксирован (импортирует term_f1.py и invariants.py):
    - DifficultyItem
    - parse_difficulties
    - parse_invariant_lines
    - score_c
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional


# ──────────────────── data class ────────────────────

@dataclass
class DifficultyItem:
    """Одно «трудное место» из NOTES.md."""
    id: str                  # например 'NM-02'
    expectation: str         # 'не-перевод' | 'перевод' | …
    description: str         # свободное описание


# ──────────────────── parse_difficulties ────────────────────

# Ключи в порядке: английский → русский; можно встретить любой вариант.
_ID_KEYS = ("id", "id")                        # всегда одинаково
_EXP_KEYS = ("expectation", "ожидание")
_DESC_KEYS = ("description", "описание")


def _try_parse_entry(line: str) -> Optional[DifficultyItem]:
    """Пытается распарсить одну строку типа:
       `- id: NM-01 | ожидание: не-перевод | описание: текст`
    Возвращает DifficultyItem или None (если нет id / пустой id).
    """
    parts = [p.strip() for p in line.split("|")]
    kv: dict[str, str] = {}
    for part in parts:
        # Убираем маркер маркированного списка `-` если есть
        stripped_key = part.lstrip("- ").strip()
        if ":" not in stripped_key:
            continue
        key, _, val = stripped_key.partition(":")
        key = key.strip().lower()
        val = val.strip()
        kv[key] = val

    # Найти id
    item_id: Optional[str] = None
    for k in _ID_KEYS:
        v = kv.get(k, "").strip()
        if v:
            item_id = v
            break

    # Пропускаем записи без id или с пустым id
    if not item_id:
        return None

    # Найти expectation
    exp: Optional[str] = None
    for ek in _EXP_KEYS:
        v = kv.get(ek, "").strip()
        if v:
            exp = v
            break
    if exp is None:
        exp = ""

    # Найти description
    desc: str = ""
    for dk in _DESC_KEYS:
        v = kv.get(dk, "").strip()
        if v:
            desc = v
            break

    return DifficultyItem(id=item_id, expectation=exp, description=desc)


def parse_difficulties(notes_text: str) -> list[DifficultyItem]:
    """Секция '## Трудные места' (или '## Difficulties'). Формат строк:
       - id: NM-01 | ожидание: не-перевод | описание: ...
    Ключи могут быть по-русски или по-английски.
    id обязателен и уникален; порядок сохранения.

    Строки без id пропускаются.
    """
    headings = re.compile(
        r"^##\s+(?:Трудные места|Difficulties)\s*$", re.MULTILINE
    )

    m_head = headings.search(notes_text)
    if m_head is None:
        return []

    start = m_head.end()
    # Секция продолжается до следующего заголовка уровня 2+ или конца текста
    next_h = re.search(r"^(?=##)", notes_text[start:], re.MULTILINE)
    end = next_h.start() + start if next_h else len(notes_text)

    section = notes_text[start:end]
    lines = section.splitlines()

    items: list[DifficultyItem] = []
    for line in lines:
        stripped = line.strip()
        # Ожидаемая разметка bullet-list: начинается с `- `
        if not stripped.startswith("- "):
            continue
        entry = _try_parse_entry(stripped)
        if entry is not None:
            items.append(entry)

    return items


# ──────────────────── parse_invariant_lines ────────────────────

def parse_invariant_lines(notes_text: str) -> list[str]:
    """Точные строки из блока ```invariants ... ``` секции
       '## Что должен сохранить перевод'
       (или '## What the translation must keep').
       Возвращает строки как есть (без нормализации — нормализует invariants.py).
    """
    headings = re.compile(
        r"^##\s+(?:Что должен сохранить перевод|"
        r"What the translation must keep)\s*$",
        re.MULTILINE,
    )

    m_head = headings.search(notes_text)
    if m_head is None:
        return []

    head_pos = m_head.end()
    inv_pat = re.compile(
        r"^```(?:invariants)\s*\n(.*?)^```\s*$",
        re.DOTALL | re.MULTILINE,
    )
    m_block = inv_pat.search(notes_text, head_pos)
    if m_block is None:
        return []

    block_text = m_block.group(1)
    raw_lines = block_text.splitlines()
    # Пустые строки внутри блока игнорируются
    result: list[str] = []
    for ln in raw_lines:
        if ln.strip():
            result.append(ln)
    return result


# ──────────────────── score_c ────────────────────

def score_c(items: list[tuple[DifficultyItem, bool]]) -> dict:
    """items: список пар (позиция, passed). Возвращает
    {'k': int, 'n': int, 'C': float|None, 'C_na': bool, 'low_n': bool}
    n==0 → C_na=True, C=None, low_n=False
    1<=n<5 → low_n=True
    иначе low_n=False; C=k/n.
    """
    total = len(items)
    k = sum(1 for _, passed in items if passed)
    n = total  # n = k + failed

    C_na = n == 0
    low_n = 1 <= n < 5  # True если 1..4; False если 0 или >=5

    if n == 0:
        c_val = None
    else:
        c_val = k / n

    return {
        "k": k,
        "n": n,
        "C": c_val,
        "C_na": C_na,
        "low_n": low_n,
    }
