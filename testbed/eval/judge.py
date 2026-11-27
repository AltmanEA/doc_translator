"""Пост-обработка ответа Судьи.

Не вызывает LLM — только парсинг, разрешение цитат и расчёт метрики M.
Вызов модели делает оркестратор на Этапе 3.
"""

import json
import os
import re
import tempfile
from pathlib import Path

from resolve_citations import resolve_citations as _resolve_citations
from resolve_citations import Resolution, Status
from metrics import compute_M


# ---------------------------------------------------------------------------
# Константы
# ---------------------------------------------------------------------------

UNRESOLVED_THRESHOLD: float = 0.20


# ---------------------------------------------------------------------------
# parse_judge_response
# ---------------------------------------------------------------------------

def parse_judge_response(raw: str) -> list[dict]:
    """Парсит JSON-ответ судьи (строка) в список ошибок.

    Допускает обрамление `````json ... ````` и surrounding text
    (извлекает первый ``{...}``). Бросает ValueError если не валидный JSON
    или нет поля 'errors' (список). Каждая ошибка нормализуется к ключам
    severity, source_span, translated_span, line_hint, note
    (отсутствующие опциональные → None).
    """
    # Извлекаем первый JSON-объект из строки (включая ```json … ```).
    parsed = _extract_json_obj(raw)

    if not isinstance(parsed, dict):
        raise ValueError("Ответ судьи не является JSON-объектом")

    if "errors" not in parsed:
        raise ValueError("JSON не содержит поля 'errors'")

    errors_raw = parsed["errors"]
    if not isinstance(errors_raw, list):
        raise ValueError("Поле 'errors' должно быть списком")

    result: list[dict] = []
    for item in errors_raw:
        if not isinstance(item, dict):
            raise ValueError(f"Элемент 'errors' должен быть объектом, получен: {type(item).__name__}")
        normed: dict = {}
        normed["severity"] = item["severity"]
        normed["source_span"] = item["source_span"]
        normed["translated_span"] = item["translated_span"]
        normed["note"] = item.get("note")
        normed["line_hint"] = item.get("line_hint", None)
        # Остальные поля (category и прочее) игнорируем — не нужны для метрики.
        result.append(normed)
    return result


def _extract_json_obj(s: str) -> object:
    """Извлечь первый валидный JSON-объект ``{...}`` из строки *s*."""
    # Сначала пробуем разобрать строку целиком.
    try:
        return json.loads(s)
    except (json.JSONDecodeError, ValueError):
        pass

    # Попробуем вырезать блок ```json … ```.
    fenced = re.search(r'```(?:json)?\s*\n(.*?)```', s, re.DOTALL)
    if fenced:
        try:
            return json.loads(fenced.group(1))
        except (json.JSONDecodeError, ValueError):
            pass

    # fallback: найти первый '{' и последний '}' в оставшемся тексте.
    m = re.search(r'\{.*\}', s, re.DOTALL)
    if m:
        try:
            return json.loads(m.group())
        except (json.JSONDecodeError, ValueError):
            pass

    raise ValueError("Не удалось извлечь JSON-объект из ответа судьи")


# ---------------------------------------------------------------------------
# normalize_errors
# ---------------------------------------------------------------------------

def normalize_errors(
    errors: list[dict],
    source_text: str,
    translated_text: str,
) -> dict:
    """Разрешает цитаты через resolve_citations.

    Создаёт временные файлы с содержимым source_text / translated_text и
    передаёт их в resolve_citations.

    Возвращает dict:
      {
        'counts': {'critical': int, 'major': int, 'minor': int},
        'resolved': [...],
        'unresolved_citations': [...],
        'unresolved_share': float,
      }
    """
    # Пишем source_text во временный файл — именно так требует API.
    fd_src, src_path = tempfile.mkstemp(suffix=".txt", prefix="src_")
    try:
        with os.fdopen(fd_src, "w", encoding="utf-8") as fh:
            fh.write(source_text)

        findings: list[tuple[str, str, int | None]] = []
        for err in errors:
            findings.append((
                err["source_span"],
                err["translated_span"],
                err.get("line_hint"),
            ))

        resolutions: list[Resolution] = _resolve_citations(src_path, findings)
    finally:
        Path(src_path).unlink(missing_ok=True)

    # Пересобираем аккуратно.
    counts = {"critical": 0, "major": 0, "minor": 0}
    resolved_out: list[dict] = []
    unresolved_out: list[dict] = []

    for i, err in enumerate(errors):
        res = resolutions[i]
        sev = err["severity"]
        span = err["source_span"]

        if res.status in (Status.RESOLVED,):
            counts[sev] = counts.get(sev, 0) + 1
            loc = res.location
            if loc is not None:
                if loc.start == loc.end:
                    citation = f"L{loc.start}"
                else:
                    citation = f"L{loc.start}-L{loc.end}"
            else:
                citation = None
            note_msg = err.get("note") or ""
            resolved_out.append({
                "severity": sev,
                "citation": citation,
                "note": note_msg,
                "file_hint": None,
            })
        else:
            # AMBIGUOUS или UNRESOLVED — неразрешённые.
            reason = "citation_ambiguous" if res.status == Status.AMBIGUOUS else "citation_unresolved"
            unresolved_out.append({
                "severity": sev,
                "source_span": span,
                "reason": reason,
            })

    total = len(resolutions)
    unresolved_count = len(unresolved_out)
    unresolved_share = unresolved_count / total if total > 0 else 0.0

    return {
        "counts": counts,
        "resolved": resolved_out,
        "unresolved_citations": unresolved_out,
        "unresolved_share": unresolved_share,
    }


# ---------------------------------------------------------------------------
# evaluate_judge
# ---------------------------------------------------------------------------

def evaluate_judge(
    errors: list[dict],
    W: int,
    source_text: str,
    translated_text: str,
) -> dict:
    """Полный цикл: normalize_errors + compute_M.

    Возвращает словарь со всеми полями, требуемыми оркестратором.
    """
    normed = normalize_errors(errors, source_text, translated_text)

    critical = normed["counts"]["critical"]
    major = normed["counts"]["major"]
    minor = normed["counts"]["minor"]

    M_val = compute_M(W, critical, major, minor)

    unresolved_share = normed["unresolved_share"]
    M_available = not (unresolved_share > UNRESOLVED_THRESHOLD)
    needs_retry = unresolved_share > UNRESOLVED_THRESHOLD

    return {
        "critical": critical,
        "major": major,
        "minor": minor,
        "M": M_val,
        "M_available": M_available,
        "judge_unresolved_share": unresolved_share,
        "unresolved_citations": normed["unresolved_citations"],
        "resolved": normed["resolved"],
        "needs_retry": needs_retry,
    }
