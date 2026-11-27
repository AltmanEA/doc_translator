# -*- coding: utf-8 -*-
"""B-оценщик: постобработка JSON-ответа от LLM/человека.

Не вызывает LLM. Единственная задача — валидировать оценки B1..B4,
разрешить цитаты через resolve_citations и решить, годен ли результат
(B_na) или его нужно доделывать из-за слишком большого процента
неразрешённых ссылок.
"""

from __future__ import annotations

import json
import os
import re
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Union

from testbed.eval.resolve_citations import (
    Resolution,
    Status,
    resolve_citations,
)


# ===================================================================
# Публичные типы данных
# ===================================================================


def _is_existing_path(candidate: str) -> bool:
    """True, если candidate — путь к реальному файлу.

    candidate может быть БОЛЬШИМ ТЕКСТОМ (не путём): os.stat на строке длиной
    больше PATH_MAX бросает OSError(ENAMETOOLONG). Считаем такой текст не
    путём, а содержимым.
    """
    try:
        return Path(candidate).is_file()
    except (OSError, ValueError):
        return False


@dataclass
class BResult:
    """Итоговый результат оценки блока B."""

    B1: int
    B2: int
    B3: int
    B4: int
    score: int | None   # None когда B_na=True
    B_na: bool
    unresolved_share: float
    unresolved_citations: list[str]
    evidence: list[dict]  # только RESOLVED с citation 'Lx-Ly'

    def as_frontmatter(self) -> dict:
        """Выдать словарь для вставки в метаданные файла.

        При нормальном результате:
            {'B1': ..., 'B2': ..., 'B3': ..., 'B4': ..., 'score': 'x/12'}

        При B_na:
            {'B_na': True, 'score': None}
            остальные поля отсутствуют / null.
        """
        if self.B_na:
            return {"B_na": True, "score": None}
        return {
            "B1": self.B1,
            "B2": self.B2,
            "B3": self.B3,
            "B4": self.B4,
            "score": f"{self.score}/12",
        }


# ===================================================================
# Публичные функции
# ===================================================================

def validate_scores(B1: int, B2: int, B3: int, B4: int) -> None:
    """Проверить, что каждая оценка — целое 0..3.

    Исключения:
        ValueError: если аргумент не является ``int`` (логический тип
        ``bool`` также запрещён, так как ``bool`` — подкласс ``int``),
        либо значение вне диапазона 0..3.
    """
    for val in (B1, B2, B3, B4):
        _validate_single(val)


def _validate_single(val: object) -> None:
    """Внутренняя проверка одного значения."""
    # bool — подкласс int, явно запрещён
    if isinstance(val, bool):
        raise ValueError(
            f"Оценка должна быть целым числом 0–3, получен bool({val!r})"
        )
    if not isinstance(val, int):
        raise ValueError(
            f"Оценка должна быть целым числом 0–3, получен {type(val).__name__}({val!r})"
        )
    if not (0 <= val <= 3):
        raise ValueError(
            f"Оценка должно быть в диапазоне 0–3, получено {val}"
        )


def parse_b_response(raw: str) -> dict:
    """Распарсить ответ B-оценщика (JSON, возможно с `````json`` обрамлением).

    Требует обязательные поля ``B1`` … ``B4``, каждое — целое 0..3.
    Поле ``evidence`` опционально; если отсутствует — возвращает пустой список.

    Возвращаемый словарь:
        {"B1": int, "B2": int, "B3": int, "B4": int, "evidence": list[dict]}

    Исключения:
        ValueError при отсутствии полей, неверных типах или значениях.
    """
    # 1. Извлечь JSON-объект, пропуская ```json … ``` и прочий мусор.
    text = _extract_json(raw)

    try:
        data: Dict[str, Any] = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Невозможно распарсить JSON: {exc}") from exc

    if not isinstance(data, dict):
        raise ValueError("Ожидался JSON-объект, получен другой тип")

    # 2. Проверить наличие и тип B1..B4
    keys = ("B1", "B2", "B3", "B4")
    parsed: Dict[str, int] = {}
    for k in keys:
        if k not in data:
            raise ValueError(f"Отсутствует обязательное поле {k}")
        v = data[k]
        if isinstance(v, bool):
            raise ValueError(
                f"Поле {k} должно быть целым числом, получен bool({v!r})"
            )
        if not isinstance(v, int):
            raise ValueError(
                f"Поле {k} должно быть целым числом, получен {type(v).__name__}({v!r})"
            )
        if not (0 <= v <= 3):
            raise ValueError(
                f"Поле {k} должно быть в диапазоне 0–3, получено {v}"
            )
        parsed[k] = v

    # 3. Evidence опционален
    evidence = data.get("evidence", [])
    if not isinstance(evidence, list):
        evidence = []

    parsed["evidence"] = evidence
    return parsed


def _extract_json(text: str) -> str:
    """Извлечь JSON-строку из текста, возможно, заключённого в ```json … ```.

    Алгоритм:
    1. Если текст содержит `` ```json ``, вырезать содержимое между
       `` ```json `` и следующим `` ``` ``.
    2. Найти первое ``{`` и последнее ``}`` и вернуть фрагмент.
    """
    # Проверяем наличие кодового блока ```json ... ```
    fence_pattern = re.compile(r'```(?:json)?\s*\n?(.*?)\n?\s*```', re.DOTALL)
    m = fence_pattern.search(text)
    if m:
        return m.group(1).strip()

    # Иначе — ищем первое { и последнее } в исходном тексте
    first_brace = text.find('{')
    last_brace = text.rfind('}')
    if first_brace == -1 or last_brace == -1 or last_brace < first_brace:
        return text  # делегируем json.loads — вернёт понятную ошибку

    return text[first_brace:last_brace + 1]


def score_b(
    raw_or_dict: Union[str, dict],
    source_text: str,
    translated_text: str,
    *,
    reference_present: bool,
    unresolved_threshold: float = 0.20,
) -> BResult:
    """Главная функция оценки блока B.

    Параметры
    ---------
    raw_or_dict : str | dict
        Ответ от LLM (JSON-строка или уже спаршенный словарь) либо путь к файлу.
        Поддерживается dict, чтобы вызывающий код мог сконструировать
        результат напрямую без лишнего сериализации.
    source_text : str
        Путь к исходному файлу или строка. Для совместимости с
        resolve_citations (который принимает path) — если это существующий
        файл, используем его; иначе создаём временный файл на основе текста.
    translated_text : str
        Переведённый текст (не используется, но входит в контракт).
    reference_present : bool
        Если False → сразу возвращается BResult с B_na=True.
    unresolved_threshold : float
        Порог доли неразрешённых цитат (> threshold → B_na=True).
        Значение по умолчанию 0.20 (согласно контракту).

    Возвращает
    ---------
    BResult
    """
    # --- No-reference режим -------------------------------------------
    if not reference_present:
        return BResult(
            B1=0, B2=0, B3=0, B4=0,
            score=None, B_na=True,
            unresolved_share=0.0,
            unresolved_citations=[],
            evidence=[],
        )

    # --- Парсим ответ --------------------------------------------------
    if isinstance(raw_or_dict, str):
        parsed = parse_b_response(raw_or_dict)
    elif isinstance(raw_or_dict, dict):
        # Пропускаем parse_b_response, проверяем вручную
        keys = ("B1", "B2", "B3", "B4")
        for k in keys:
            if k not in raw_or_dict:
                raise ValueError(f"Отсутствует обязательное поле {k} в dict")
            _validate_single(raw_or_dict[k])
        parsed = {
            "B1": raw_or_dict["B1"],
            "B2": raw_or_dict["B2"],
            "B3": raw_or_dict["B3"],
            "B4": raw_or_dict["B4"],
            "evidence": raw_or_dict.get("evidence", []),
        }
    else:
        raise TypeError(
            f"raw_or_dict должен быть str или dict, получен {type(raw_or_dict).__name__}"
        )

    B1, B2, B3, B4 = parsed["B1"], parsed["B2"], parsed["B3"], parsed["B4"]
    evidence_raw: list[dict] = parsed["evidence"]

    # --- Разрешение цитат ----------------------------------------------
    # Если evidence пусто — нет цитат для разрешения
    if not evidence_raw:
        resolved_evidence = []
        unresolved_citations = []
        total_evidence = 0
    else:
        findings = []
        for ev in evidence_raw:
            source_span: str = ev.get("source_span", "")
            translated_span: str = ev.get("translated_span", "")
            line_hint: int | None = ev.get("line_hint")
            # line_hint может отсутствовать (None) — корректно
            if line_hint is not None and not isinstance(line_hint, int):
                line_hint = None
            findings.append((source_span, translated_span, line_hint))

        # resolve_citations принимает ПУТЬ, а score_b получает ТЕКСТ
        # (документировано: «путь к исходному файлу или строка»). Если это
        # существующий файл — используем как есть; иначе пишем во временный
        # файл (тот же приём, что judge.normalize_errors).
        if _is_existing_path(source_text):
            resolutions = resolve_citations(source_text, findings)
        else:
            fd, tmp_src = tempfile.mkstemp(suffix=".txt", prefix="bsrc_")
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as fh:
                    fh.write(source_text)
                resolutions = resolve_citations(tmp_src, findings)
            finally:
                Path(tmp_src).unlink(missing_ok=True)

        resolved_evidence: list[dict] = []
        unresolved_citations: list[str] = []

        for res, ev in zip(resolutions, evidence_raw):
            meta: dict[str, Any] = {
                "criterion": ev.get("criterion", ""),
                "note": ev.get("note", ""),
            }
            meta["source_span"] = res.source_span
            meta["translated_span"] = res.translated_span

            if res.status == Status.RESOLVED and res.location is not None:
                cit = f"L{res.location.start}-{res.location.end}"
                meta["citation"] = cit
                resolved_evidence.append(meta)
            else:
                # AMBIGUOUS или UNRESOLVED
                label = res.status.value
                if res.location is not None:
                    label += f"(L{res.location.start}-{res.location.end})"
                unresolved_citations.append(label)

        total_evidence = len(evidence_raw)

    # --- Расчёт показателей -------------------------------------------
    unresolved_count = len(unresolved_citations)
    unresolved_count = len(unresolved_citations)
    if total_evidence > 0:
        unresolved_share = unresolved_count / total_evidence
    else:
        unresolved_share = 0.0

    # --- Решение B_na -------------------------------------------------
    b_na = unresolved_share > unresolved_threshold

    # --- Формирование результата --------------------------------------
    score = B1 + B2 + B3 + B4 if not b_na else None

    return BResult(
        B1=B1, B2=B2, B3=B3, B4=B4,
        score=score,
        B_na=b_na,
        unresolved_share=unresolved_share,
        unresolved_citations=unresolved_citations,
        evidence=resolved_evidence,
    )
