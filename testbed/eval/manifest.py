# -*- coding: utf-8 -*-
"""Глобальный манифест тестовых пар.

TSV UTF-8, без заголовка, столбцы:
    domain<TAB>pair<TAB>ru(0|1)<TAB>en(0|1)<TAB>no_reference(0|1)<TAB>directions

Направление в колонке «directions» — ';'-разделённый список из
'ru2en' и/или 'en2ru'.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

_TAB = "\t"
_VALID_DIRS = {"ru2en", "en2ru"}


# ──────────────────── data class ────────────────────


@dataclass
class ManifestRow:
    """Одна строка манифеста."""
    domain: str
    pair: str
    ru: int               # 0 или 1
    en: int               # 0 или 1
    no_reference: int     # 0 или 1
    directions: List[str] = field(default_factory=list)


class ManifestError(ValueError):
    """Ошибка разбора манифеста (содержит номер строки)."""

    pass


# ──────────────────── helpers ────────────────────


def _split_semi(text: str) -> List[str]:
    """Разбить ';' с trim и удалением пустых элементов."""
    if not text:
        return []
    parts = [p.strip() for p in text.split(";") if p.strip()]
    # Проверяем отсутствие дубликатов
    seen: set = set()
    for p in parts:
        if p in seen:
            raise ManifestError(
                f"дубликат направления '{p}' в строке: {text!r}"
            )
        seen.add(p)
    return parts


def _validate_flags(value: int, name: str, line_no: int) -> None:
    if value not in (0, 1):
        raise ManifestError(f"строка {line_no}: неверный флаг {name}={value}")


# ──────────────────── public API ────────────────────


def parse_manifest(text: str) -> List[ManifestRow]:
    """Строгий разбор текста манифеста.

    Правила:
    - строки вида '#' и пустые пропускаются;
    - ровно 6 колонок через U+0009;
    - флаги ∈ {0, 1};
    - directions — непустой ';' список из {'ru2en', 'en2ru'} без повторов;
    - любая ошибка → ManifestError с номером строки.

    Args:
        text: текст манифеста.

    Returns:
        Список ManifestRow.
    """
    rows: List[ManifestRow] = []
    for i, raw_line in enumerate(text.splitlines(), start=1):
        # Пустая строка — пропуск
        if not raw_line:
            continue
        # Пробелы только — тоже пропуск (аналогично glossary_parse)
        if not raw_line.strip():
            continue
        # Комментарий — пропуск
        if raw_line.lstrip().startswith("#"):
            continue

        # Обязательна табуляция
        if _TAB not in raw_line:
            raise ManifestError(
                f"строка {i}: ожидается минимум одна таблица"
            )

        parts = raw_line.split(_TAB)
        if len(parts) != 6:
            raise ManifestError(
                f"строка {i}: ожидалось 6 колонок, найдено {len(parts)}"
            )

        domain, pair, ru_s, en_s, nr_s, dirs_s = parts

        # Строковые поля не должны содержать '--'
        if "--" in domain or "--" in pair:
            raise ManifestError(
                f"строка {i}: '--' запрещён в domain/pair"
            )

        # Флаги
        try:
            ru_val = int(ru_s.strip())
        except ValueError:
            raise ManifestError(
                f"строка {i}: неверное значение ru='{ru_s.strip()}'"
            )
        try:
            en_val = int(en_s.strip())
        except ValueError:
            raise ManifestError(
                f"строка {i}: неверное значение en='{en_s.strip()}'"
            )
        try:
            nr_val = int(nr_s.strip())
        except ValueError:
            raise ManifestError(
                f"строка {i}: неверное значение no_reference='{nr_s.strip()}'"
            )

        _validate_flags(ru_val, "ru", i)
        _validate_flags(en_val, "en", i)
        _validate_flags(nr_val, "no_reference", i)

        # Направления
        if not dirs_s.strip():
            raise ManifestError(
                f"строка {i}: колонка directions пуста"
            )
        directions = _split_semi(dirs_s.strip())
        if not directions:
            raise ManifestError(
                f"строка {i}: после разбора directions пусто"
            )
        # Строгая проверка: только разрешённые имена направлений
        for d in directions:
            if d not in _VALID_DIRS:
                raise ManifestError(
                    f"строка {i}: неизвестное направление {d!r}; "
                    f"разрешены только {_VALID_DIRS}"
                )

        rows.append(
            ManifestRow(
                domain=domain.strip(),
                pair=pair.strip(),
                ru=ru_val,
                en=en_val,
                no_reference=nr_val,
                directions=directions,
            )
        )
    return rows


def validate_rows(rows: List[ManifestRow]) -> List[str]:
    """Проверить семантику строк манифеста.

    Возвращает список нарушений (пусто — всё ок):
    - no_reference=1 ⇒ ровно один из ru/en=1; no_reference=0 ⇒ хотя бы один язык=1
    - directions ⊆ доступных языкам направлений
    - domain/pair соответствуют NAME_RE
    - компоненты домена / пары не содержат '--'
    - дубликаты (domain, pair)

    Args:
        rows: разобранная коллекция.

    Returns:
        Список строк-нарушений.
    """
    issues: List[str] = []
    seen_pairs: dict = {}  # (domain, pair) -> индекс первого

    for idx, r in enumerate(rows):
        tag = f"[{idx + 1}]"  # метка для отчётности

        # --- no_reference: bidirectional invariant
        # no_reference=1 ⇔ ровно один язык;
        # no_reference=0 ⇒ НЕ ровно один язык (0 или >=2)
        if r.no_reference == 1:
            if r.ru + r.en != 1:
                issues.append(
                    f"{tag} no_reference=1 требует ровно один язык "
                    f"(ru={r.ru}, en={r.en})"
                )
        else:
            if r.ru + r.en == 1:
                issues.append(
                    f"{tag} no_reference=0, но ровно один язык "
                    f"(ru={r.ru}, en={r.en})"
                )

        # --- directions ---
        avail_lang_dirs: set = set()
        if r.ru == 1:
            avail_lang_dirs.add("ru2en")
        if r.en == 1:
            avail_lang_dirs.add("en2ru")
        for d in r.directions:
            if d not in avail_lang_dirs:
                issues.append(
                    f"{tag} направление {d} недоступно при "
                    f"ru={r.ru}, en={r.en}"
                )
        # Дубликаты внутри направления уже ловятся на parse,
        # но если вызвали validate_rows напрямую — перехватим тут
        if len(r.directions) != len(set(r.directions)):
            seen_d: set = set()
            for d in r.directions:
                if d in seen_d:
                    issues.append(
                        f"{tag} дубликат направления '{d}'"
                    )
                seen_d.add(d)

        # --- NAME_RE и '--' ---
        for label, val in [("domain", r.domain), ("pair", r.pair)]:
            if "--" in val:
                issues.append(
                    f"{tag} {label} содержит '--': {val!r}"
                )
            elif not NAME_RE.match(val):
                issues.append(
                    f"{tag} {label} не соответствует NAME_RE: {val!r}"
                )

        # --- дубликаты (domain, pair) ---
        key = (r.domain, r.pair)
        if key in seen_pairs:
            issues.append(
                f"{tag} дубликат пары ({r.domain!r}, {r.pair!r}); "
                f"первая запись — [{seen_pairs[key] + 1}]"
            )
        else:
            seen_pairs[key] = idx

    return issues


def load_manifest(path) -> List[ManifestRow]:
    """Прочитать файл манифеста и разобрать его.

    Args:
        path: путь к файлу.

    Returns:
        Список ManifestRow.

    Raises:
        FileNotFoundError, ManifestError.
    """
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"манифест не найден: {p}")
    text = p.read_text(encoding="utf-8")
    return parse_manifest(text)


def pair_path(repo_root, row) -> Path:
    """Путь к каталогу пары в репозитории полигона.

    Формат: <repo_root>/testbed/domains/<domain>/docs/<pair>
    """
    return (
        Path(repo_root) / "testbed" / "domains"
        / row.domain / "docs" / row.pair
    )


def paths_exist(repo_root, rows) -> List[str]:
    """Проверить существование ожидаемых каталогов/файлов.

    Для каждой строки проверяется:
    - каталог пары (pair_path);
    - ru.md, если ru=1;
    - en.md, если en=1;
    - NOTES.md всегда.

    Args:
        repo_root: корень репозитория (Path | str).
        rows: список ManifestRow.

    Returns:
        Список путей, которые не существуют.
    """
    root = Path(repo_root)
    missing: List[str] = []

    for r in rows:
        base = pair_path(root, r)
        if not base.is_dir():
            missing.append(str(base))
        if r.ru == 1:
            ru_f = base / "ru.md"
            if not ru_f.is_file():
                missing.append(str(ru_f))
        if r.en == 1:
            en_f = base / "en.md"
            if not en_f.is_file():
                missing.append(str(en_f))
        notes = base / "NOTES.md"
        if not notes.is_file():
            missing.append(str(notes))

    return missing


def available_directions(row: ManifestRow) -> List[str]:
    """Направления, реально поддерживаемые наличием исходного языка.

    Если ru=1, доступен 'ru2en'. Если en=1, доступен 'en2ru'.
    Пересекается с явно перечисленными row.directions.
    """
    avail: List[str] = []
    if row.ru == 1 and "ru2en" in row.directions:
        avail.append("ru2en")
    if row.en == 1 and "en2ru" in row.directions:
        avail.append("en2ru")
    return avail


def plan_directions(
    row: ManifestRow, requested: str | None
) -> List[str]:
    """Выбрать направления для прогона.

    Args:
        row: строка манифеста.
        requested: 'ru2en', 'en2ru' или None (все доступные).

    Returns:
        Отфильтрованный список направлений.

    Raises:
        ValueError: если запрошенное направление недопустимо.
    """
    all_avail = available_directions(row)
    if requested is None:
        return all_avail[:]
    if requested not in _VALID_DIRS:
        raise ValueError(
            f"недопустимое направление {requested!r}; "
            f"ожидается {sorted(_VALID_DIRS)!r}"
        )
    if requested not in all_avail:
        raise ValueError(
            f"запрошенное направление {requested!r} недоступно "
            f"(available: {all_avail})"
        )
    return [requested]
