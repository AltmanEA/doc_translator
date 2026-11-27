# -*- coding: utf-8 -*-
"""Терминологическая точность T (§5.2 SPECIFICATION).

Публичный API:
    build_reference_base(domain_glossary_text, notes_text) → list[GlossaryEntry]
    parse_renderings(decisions_text)                        → dict[str, list[str]]
    compute_T(source_text, translated_text, direction, reference_base, renderings) → dict
"""

from __future__ import annotations

import re
from typing import Optional

from pymorphy3 import MorphAnalyzer

from .glossary_parse import GlossaryEntry, parse_tsv, parse_terms_section
from .prose_words import prose_text, prose_word_tokens


# ───────── lazy singleton ─────────────────────────────────────────────────────

_morph: Optional[MorphAnalyzer] = None


def _get_morph() -> MorphAnalyzer:
    global _morph
    if _morph is None:
        _morph = MorphAnalyzer()
    return _morph


# ───────── EN de-plural ───────────────────────────────────────────────────────

_re_es = re.compile(r"(?i)(.+[aeiouy])es$")
_re_s = re.compile(r"(?i)(.+)s$")

_NON_PLURALS_SIS = frozenset(
    {"analysis", "crisis", "hypothesis", "thesis", "oasis", "basis"},
)


def _en_lemmatize(word: str) -> str:
    """casefold + снятие регулярного мн.ч. (-s, -es)."""
    w = word.casefold()
    m = _re_es.search(w)
    if m and len(m.group(1)) > 1:
        return m.group(1)
    m = _re_s.search(w)
    if m and len(m.group(1)) > 1 and w not in _NON_PLURALS_SIS:
        return m.group(1)
    return w


# ───────── RU lemmatize ───────────────────────────────────────────────────────

def _ru_lemmatize(word: str) -> str:
    """pymorphy3 normal_form."""
    m = _get_morph().parse(word)
    if m and m[0].normal_form:
        return m[0].normal_form
    return word.lower()


# ───────── Lemmatizer per side ────────────────────────────────────────────────

def _lemma_of(token: str, side: str) -> str:
    if side == "ru":
        return _ru_lemmatize(token)
    else:
        return _en_lemmatize(token)


# ───────── Matching engine ────────────────────────────────────────────────────

def _match_surface(surface: str, tokens: list[str], side: str) -> list[tuple[int, int]]:
    """Найти неперекрывающиеся вхождения surface в tokens по леммам.

    Возвращает список (start, end_exclusive).
    """
    parts = surface.split()
    n_parts = len(parts)
    targets = [_lemma_of(p, side) for p in parts]
    found: list[tuple[int, int]] = []
    used: set[int] = set()

    i = 0
    while i <= len(tokens) - n_parts:
        if all(_lemma_of(tokens[i + j], side) == targets[j] for j in range(n_parts)):
            span = list(range(i, i + n_parts))
            if all(idx not in used for idx in span):
                found.append((span[0], span[-1] + 1))
                for idx in span:
                    used.add(idx)
                i += n_parts
                continue
        i += 1

    return found


def _count_non_overlapping(forms: list[str], tokens: list[str], side: str) -> int:
    """Подсчёт числа неперекрывающихся вхождений множества surface forms.

    Multiword приоритетнее коротких. Каждая пара совпадающих поверхностей
    считается за **одно** вхождение (n_e = число вхождений, а не токенов).
    """
    if not forms:
        return 0

    unique_forms = sorted(set(forms), key=lambda s: len(s.split()), reverse=True)

    used: set[int] = set()
    total: int = 0

    for sf in unique_forms:
        matches = _match_surface(sf, tokens, side)
        for start, end in matches:
            # Проверяем что все токены span свободны
            if all(idx not in used for idx in range(start, end)):
                total += 1
                for idx in range(start, end):
                    used.add(idx)

    return total


# ───────── renderings parsing ─────────────────────────────────────────────────

def parse_renderings(decisions_text: Optional[str]) -> dict[str, list[str]]:
    """Парсит секцию ``## Renderings`` из decisions.md.

    Строки вида:
        commit: коммит, коммита
        commit: коммит; коммита
        key-value pairs: пары ключ-значение, пар ключ-значение
        Object.keys: ключи объекта, ключей объекта
        coerced / coerce: привести, приведение типа

    Ключ — вся строка до ПЕРВОГО двоеточия: поддерживает многословные и
    «точечные» термины (``Object.keys``, ``key-value pairs``, ``for…in``,
    ``coerced / coerce``). Разделители рендерингов — ТОЛЬКО ``;`` или ``,``
    (контракт glossary §5.2); пробел — часть рендеринга, поэтому многословные
    формы не дробятся. Маркер списка (``-``/``*``) и пробелы вокруг двоеточия
    опциональны. Строки прозы (описание секции) отбрасываются.

    Возвращает: {src_term: [rendering1, rendering2, ...]}
    """
    if decisions_text is None:
        return {}

    result: dict[str, list[str]] = {}
    lines = decisions_text.splitlines()
    in_renderings = False

    for line in lines:
        stripped = line.strip()

        # Определяем заголовки markdown
        heading_match = re.match(r"^#+\s*(.*)$", stripped)
        if heading_match:
            heading = heading_match.group(1).strip()
            if heading == "Renderings":
                in_renderings = True
            elif not heading.startswith("Renderings"):
                in_renderings = False
            continue

        if not in_renderings:
            continue

        if not stripped:
            continue

        # Формат: `- ключ: рендеринг1, рендеринг2` (маркер списка и пробелы
        # вокруг двоеточия опциональны). Ключ — ВСЯ строка до ПЕРВОГО двоеточия,
        # включая пробелы и точки (многословные термины вида `Object.keys`,
        # `key-value pairs`, `coerced / coerce`, `for…in`).
        m = re.match(r"^[-*]?\s*(.+?)\s*:\s*(.+)$", stripped)
        if not m:
            continue

        key = m.group(1).strip()
        values_str = m.group(2).strip()
        if not key:
            continue
        # Отсекаем прозу/описание секции, случайно содержащее двоеточие
        # («Каждая строка: …»). Признак предложения — «. » (точка + пробел),
        # которого нет в терминах (ср. «Object.keys» — точка без пробела, «for…in»).
        if ". " in key:
            continue

        # Разделители рендерингов — ТОЛЬКО запятая или `;` (контракт glossary,
        # §5.2). Пробел — часть рендеринга (многословные формы: «записи объекта»,
        # «пара ключ-значение»), режет по пробелу было багом (находка пилота №4).
        raw_values = re.split(r"[;,]", values_str)
        values = [v.strip() for v in raw_values if v.strip()]
        if not values:
            continue

        result[key] = values

    return result


# ───────── reference base ─────────────────────────────────────────────────────

def build_reference_base(
    domain_glossary_text: str,
    notes_text: Optional[str] = None,
) -> list[GlossaryEntry]:
    """Мастер-глоссарий домена ∪ NOTES ``## Термины``.

    При конфликте по src (совпадение леммных последовательностей) приоритет у NOTES.
    """
    gloss_entries = parse_tsv(domain_glossary_text, origin="glossary")

    notes_entries: list[GlossaryEntry] = []
    if notes_text:
        notes_entries = parse_terms_section(notes_text)

    lookup: dict[str, GlossaryEntry] = {}
    for e in gloss_entries:
        lookup[e.src.lower()] = e
    for e in notes_entries:
        lookup[e.src.lower()] = e

    return list(lookup.values())


# ───────── main metric ────────────────────────────────────────────────────────

def compute_T(
    source_text: str,
    translated_text: str,
    direction: str,
    reference_base: list[GlossaryEntry],
    renderings: Optional[dict] = None,
) -> dict:
    """Вычислить терминологическую точность T.

    Parameters
    ----------
    source_text : str
        Оригинальный документ.
    translated_text : str
        Переведённый документ.
    direction : str
        "ru2en" или "en2ru".
    reference_base : list[GlossaryEntry]
        Результат build_reference_base.
    renderings : dict | None
        Результат parse_renderings.

    Returns
    -------
    dict с полями: T, T_na, P, R, TP, FP, FN, term_fp_anti, term_fp_declared,
    drift_count, D_drift, unaccounted, entries
    """
    src_side, tgt_side = {"ru2en": ("ru", "en"), "en2ru": ("en", "ru")}.get(
        direction, (None, None)
    )
    if src_side is None:
        raise ValueError(f"unknown direction: {direction!r}")

    source_prose = prose_text(source_text)
    translated_prose = prose_text(translated_text)

    source_tokens = prose_word_tokens(source_prose)
    translated_tokens = prose_word_tokens(translated_prose)

    rends = renderings or {}

    total_tp = 0
    total_fp = 0
    total_fn = 0
    term_fp_anti_count = 0
    term_fp_declared_count = 0
    entries_out: list[dict] = []
    unaccounted: list[str] = []
    drift_count = 0

    for entry in reference_base:
        # Ориентация записи по направлению. Мастер-глоссарии хранятся в одной
        # ориентации en→ru: entry.src — английская поверхность, entry.tgt —
        # русская (glossary_parse.GlossaryEntry), alts — русские варианты
        # перевода, src_alts — английские варианты термина. Формат симметричен
        # (agents.md §2.4), поэтому для ru2en роли полей меняются местами
        # (находка тестового прогона 2026-11-27, EVAL_IMPROVEMENT_PLAN §1.1):
        # русская поверхность ищется в оригинале, английская — в переводе.
        if direction == "ru2en":
            src_term = entry.tgt
            src_surfaces: list[str] = [entry.tgt] + entry.alts
            tgt_surfaces: list[str] = [entry.src] + entry.src_alts
            # anti — «не-переводы» стороны перевода (русские), определены для
            # en→ru; в английскому переводе их искать бессмысленно, а в
            # русском оригинале они легальны — не участвуют.
            anti: list[str] = []
        else:
            src_term = entry.src
            src_surfaces = [entry.src] + entry.src_alts
            tgt_surfaces = [entry.tgt] + entry.alts
            anti = entry.anti

        # --- n_e: вхождения исходных поверхностей в оригинале ---
        n_e = _count_non_overlapping(src_surfaces, source_tokens, src_side)

        if n_e == 0:
            continue

        # --- c_e: вхождения переводных поверхностей в переводе ---
        c_e = _count_non_overlapping(tgt_surfaces, translated_tokens, tgt_side)

        # --- w_e: вхождения anti в переводе ---
        w_e = 0
        if anti:
            w_e = _count_non_overlapping(anti, translated_tokens, tgt_side)
            term_fp_anti_count += w_e

        # --- d_e: заявленные рендеринги ≠ tgt/alts/anti ---
        # Ключи ## Renderings — «точные формы оригинала» (контракт
        # decisions.md), т.е. поверхности исходной стороны: для ru2en это
        # русские формы. Ищем по всем исходным поверхностям записи.
        declared_surfaces = []
        seen_declared: set[str] = set()
        for s in src_surfaces:
            for r in rends.get(s, []):
                if r not in seen_declared:
                    seen_declared.add(r)
                    declared_surfaces.append(r)
        declared_surfaces = [
            r for r in declared_surfaces
            if r not in tgt_surfaces and r not in anti
        ]

        d_e = 0
        if declared_surfaces:
            d_e = _count_non_overlapping(
                declared_surfaces, translated_tokens, tgt_side
            )
            term_fp_declared_count += d_e

        # --- TP, FP, FN ---
        tp_contribution = min(c_e, n_e)
        fp_contribution = w_e + d_e
        fn_contribution = n_e - tp_contribution

        total_tp += tp_contribution
        total_fp += fp_contribution
        total_fn += fn_contribution

        entries_out.append({
            "src": src_term,
            "n": n_e,
            "c": c_e,
            "w": w_e,
            "d": d_e,
        })

        # --- unaccounted ---
        remainder = n_e - c_e - w_e - d_e
        if remainder > 0:
            unaccounted.append(src_term)

        # --- Дрейф ---
        tgt_set = set(tgt_surfaces)
        candidate_values: list[str] = list(tgt_surfaces) + list(anti)
        for s in src_surfaces:
            candidate_values.extend(rends.get(s, []))

        if candidate_values:
            lemma_set: set[str] = set()
            all_in_tgt_alts = all(cv in tgt_set for cv in candidate_values)

            for cv in candidate_values:
                lemma_set.add(_lemma_of(cv, tgt_side))

            if not all_in_tgt_alts and len(lemma_set) >= 2:
                drift_count += 1

    # --- Формулы ---
    if total_tp + total_fp + total_fn == 0:
        T = 1.0
        T_na = True
        P = None
        R = None
    elif total_tp == 0:
        T = 0.0
        T_na = False
        P = 0.0
        R = 0.0
    else:
        P_val = total_tp / (total_tp + total_fp)
        R_val = total_tp / (total_tp + total_fn)
        P = P_val
        R = R_val
        if P_val + R_val == 0:
            T = 0.0
        else:
            T = 2 * P_val * R_val / (P_val + R_val)
        T_na = False

    D_drift = max(0.0, 1.0 - 0.05 * drift_count)

    return {
        "T": T,
        "T_na": T_na,
        "P": P,
        "R": R,
        "TP": total_tp,
        "FP": total_fp,
        "FN": total_fn,
        "term_fp_anti": term_fp_anti_count,
        "term_fp_declared": term_fp_declared_count,
        "drift_count": drift_count,
        "D_drift": D_drift,
        "unaccounted": unaccounted,
        "entries": entries_out,
    }
