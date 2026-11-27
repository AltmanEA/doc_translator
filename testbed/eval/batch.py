# -*- coding: utf-8 -*-
"""Планировщик батчей и вспомогательные функции для оценки переводчика.

Модуль определяет:
- фиксированный smoke-матричный набор прогонов;
- планы прогонов (full / smoke / targeted);
- проверку покрытия smoke;
- именование каталогов батчей (§3.3 SPECIFICATION.md);
- шумовые повторы (§7);
- выбор представителей из многократных прогонов (§7).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import List

from testbed.eval.manifest import ManifestRow, available_directions, NAME_RE


# ──────────────────── PlannedRun ────────────────────

@dataclass(frozen=True)
class PlannedRun:
    """Единица плана прогона."""
    run_id: str
    pair: str
    direction: str
    glossary: bool
    repeat: int


# ──────────────────── Smoke-набор (§3.2) ────────────────────

SMOKE_MATRIX: tuple[tuple[str, str], ...] = (
    ("programming/05-objects", "ru2en"),
    ("programming/05-objects", "en2ru"),
    ("programming/04-functions", "ru2en"),
    ("ai-ml/03-finetuning-training-loop", "en2ru"),
    ("electronics/09-mqtt-connect-internet", "ru2en"),
    ("networks-security/04-iptables-logging", "ru2en"),
    ("electronics/02-arduino-serial", "en2ru"),
    ("math-statistics/13-r-viz-relationships", "ru2en"),
)

SMOKE_EXPECTED = 16  # 8 пар-направлений x 2 условия (gloss / nogloss)


# ──────────────────── make_run_id ────────────────────
# Единый источник истины формата run-id (§3.3) — runner.make_run_id
# (он же валидирует компоненты по NAME_OK и repeat ∈ 1..3). Реэкспортируем,
# чтобы batch и runner никогда не разошлись в формате.

from testbed.eval.runner import make_run_id  # noqa: E402,F401


# ──────────────────── helpers ────────────────────

def _pair_key(row: ManifestRow) -> str:
    """Возвращает ключ pair в формате 'domain/pair'."""
    return f"{row.domain}/{row.pair}"


# ──────────────────── plan_batch ────────────────────

def plan_batch(
    rows: list[ManifestRow],
    batch_type: str,
    *,
    targeted_pairs: list[str] | None = None,
) -> list[PlannedRun]:
    """Спланировать прогоны батча.

    Типы:
        smoke -- строго SMOKE_MATRIX, каждое направление x gloss/nogloss.
                 Отсутствующие строки манифеста НЕ включаются (coverage -- отдельно).
        full  -- каждая строка манифеста x доступные направления x gloss/nogloss.
        targeted -- строки манифеста, чей pair x targeted_pairs
                    (пустой список --> ValueError) x доступные x gloss/nogloss.

    Порядок: по порядку строк манифеста, внутри каждой строки -- gloss прежде nogloss.

    Args:
        rows: разобранная коллекция строк манифеста.
        batch_type: 'smoke', 'full' или 'targeted'.
        targeted_pairs: подмножество пар для targeted-батча.

    Returns:
        Список PlannedRun.

    Raises:
        ValueError: неизвестный batch_type или пустой targeted_pairs.
    """
    if batch_type not in ("smoke", "full", "targeted"):
        raise ValueError(
            f"неизвестный тип батча {batch_type!r}; "
            f"ожидается 'smoke', 'full' или 'targeted'"
        )

    # Построим индекс: 'domain/pair' -> set направлений (через available_directions)
    pair_dirs: dict[str, set[str]] = {}
    for row in rows:
        pk = _pair_key(row)
        avail = set(available_directions(row))
        pair_dirs.setdefault(pk, set()).update(avail)

    results: list[PlannedRun] = []

    if batch_type == "smoke":
        _plan_smoke(pair_dirs, results)
    elif batch_type == "full":
        _plan_full(rows, pair_dirs, results)
    else:  # targeted
        _plan_targeted(rows, pair_dirs, targeted_pairs or [], results)

    return results


def _plan_smoke(
    pair_dirs: dict[str, set[str]],
    results: list[PlannedRun],
) -> None:
    """Smoke-план: строго SMOKE_MATRIX."""
    for pair, direction in SMOKE_MATRIX:
        dirs_for_pair = pair_dirs.get(pair, set())
        if direction not in dirs_for_pair:
            continue  # пара отсутствует в манифесте -- пропускаем
        for glossary in (True, False):
            run_id = make_run_id(pair, direction, glossary)
            results.append(PlannedRun(
                run_id=run_id,
                pair=pair,
                direction=direction,
                glossary=glossary,
                repeat=1,
            ))


def _plan_full(
    rows: list[ManifestRow],
    pair_dirs: dict[str, set[str]],
    results: list[PlannedRun],
) -> None:
    """Full-план: каждая строка x все доступные направления x gloss/nogloss."""
    for row in rows:
        pk = _pair_key(row)
        dirs = sorted(pair_dirs.get(pk, set()), key=lambda d: {"ru2en": 0, "en2ru": 1}.get(d, 2))
        for direction in dirs:
            for glossary in (True, False):
                run_id = make_run_id(pk, direction, glossary)
                results.append(PlannedRun(
                    run_id=run_id,
                    pair=pk,
                    direction=direction,
                    glossary=glossary,
                    repeat=1,
                ))


def _plan_targeted(
    rows: list[ManifestRow],
    pair_dirs: dict[str, set[str]],
    targeted_pairs: list[str],
    results: list[PlannedRun],
) -> None:
    """Targeted-план: строки с pair x targeted_pairs."""
    if not targeted_pairs:
        raise ValueError("пустой список targeted_pairs недопустим; укажите хотя бы одну пару")
    target_set = set(targeted_pairs)
    for row in rows:
        pk = _pair_key(row)
        if pk not in target_set:
            continue
        dirs = sorted(pair_dirs.get(pk, set()), key=lambda d: {"ru2en": 0, "en2ru": 1}.get(d, 2))
        for direction in dirs:
            for glossary in (True, False):
                run_id = make_run_id(pk, direction, glossary)
                results.append(PlannedRun(
                    run_id=run_id,
                    pair=pk,
                    direction=direction,
                    glossary=glossary,
                    repeat=1,
                ))


# ──────────────────── smoke_coverage ────────────────────

def smoke_coverage(rows: list[ManifestRow]) -> dict:
    """Проверить покрытие smoke-матрицы строками манифеста.

    Определяет, какие пары-направления из SMOKE_MATRIX отсутствуют в rows.

    Args:
        rows: разобранная коллекция строк манифеста.

    Returns:
        {'missing': [(pair, direction), ...], 'complete': bool}.
    """
    # Индекс: 'domain/pair' -> set направлений
    pair_dirs: dict[str, set[str]] = {}
    for row in rows:
        pk = _pair_key(row)
        avail = set(available_directions(row))
        pair_dirs.setdefault(pk, set()).update(avail)

    missing: list[tuple[str, str]] = []
    for pair, direction in SMOKE_MATRIX:
        if direction not in pair_dirs.get(pair, set()):
            missing.append((pair, direction))

    return {
        "missing": missing,
        "complete": len(missing) == 0,
    }


# ──────────────────── Именование каталогов (§3.3) ────────────────────

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def batch_dir_name(version: str, date_utc: str) -> str:
    """Имя каталога батча: '<version>--<date>'.

    Args:
        version: версия (должна соответствовать NAME_RE).
        date_utc: дата в формате YYYY-MM-DD.

    Returns:
        Имя каталога.

    Raises:
        ValueError: если version или date невалидны.
    """
    if not NAME_RE.match(version):
        raise ValueError(
            f"invalid version {version!r}; expected pattern {NAME_RE.pattern}"
        )
    if not _DATE_RE.match(date_utc):
        raise ValueError(
            f"invalid date {date_utc!r}; expected YYYY-MM-DD"
        )
    return f"{version}--{date_utc}"


def next_batch_dir(runs_root: Path, version: str, date_utc: str) -> Path:
    """Возвращает свободный путь каталога батча.

    Если '<version>--<date>' существует, пробует '--2', '--3' и т.д.
    Не перезаписывает существующий каталог.

    Args:
        runs_root: корень runs/.
        version: версия.
        date_utc: дата.

    Returns:
        Path до свободного каталога.
    """
    base = batch_dir_name(version, date_utc)
    candidate = runs_root / base
    if not candidate.exists():
        return candidate

    suffix = 2
    while True:
        named = f"{base}--{suffix}"
        candidate = runs_root / named
        if not candidate.exists():
            return candidate
        suffix += 1


# ──────────────────── Шумовые повторы (§7) ────────────────────

def plan_noise_repeats(
    first_pass: list[PlannedRun],
    trigger_pairs: list[str],
) -> list[PlannedRun]:
    """Сгенерировать шумовые повторы (§7 SPECIFICATION.md).

    Для каждого PlannedRun с repeat==1, чей pair x trigger_pairs,
    создаются копии с --r2 и --r3 (repeat 2 и 3), только если такой
    run_id ещё не представлен в first_pass.

    Args:
        first_pass: прогоны первого прохода.
        trigger_pairs: пары, для которых нужны повторы.

    Returns:
        Список новых PlannedRun (шумовые повторы).
    """
    if not trigger_pairs:
        return []

    trigger_set = set(trigger_pairs)
    # Набор уже существующих run_id
    existing_ids = {r.run_id for r in first_pass}

    repeats: list[PlannedRun] = []
    for run in first_pass:
        if run.repeat != 1:
            continue
        if run.pair not in trigger_set:
            continue
        for rep in (2, 3):
            rid = make_run_id(run.pair, run.direction, run.glossary, rep)
            if rid not in existing_ids:
                repeats.append(PlannedRun(
                    run_id=rid,
                    pair=run.pair,
                    direction=run.direction,
                    glossary=run.glossary,
                    repeat=rep,
                ))
    return repeats


# ──────────────────── Представители (§7) ────────────────────

def select_representatives(all_runs: list[dict]) -> list[dict]:
    """Выбрать представителей из групп повторных прогонов (§7).

    Группирует записи runs[] по ключу (pair, direction, glossary) -- так называемая
    «repeat-группа». Внутри группы:
      - группа из 1 элемента --> она же;
      - группа из N (>1) --> представитель с МЕДИАННЫМ QI_agg.
        При чётном N -- большая из двух средних по QI_agg,
        при равенстве QI_agg -- элемент с меньшим repeat.

    Возвращает представителей в порядке первых вхождений их групп.

    Args:
        all_runs: список записей runs[], каждая с полями
                  pair, direction, glossary, repeat, QI_agg.

    Returns:
        Список representatives (подмножество входных записей).
    """
    if not all_runs:
        return []

    # 1. Группировка: ключ->список индексов + порядок появления ключей
    groups: dict[tuple, list[int]] = {}
    group_keys_order: list[tuple] = []  # уникальные ключи в порядке появления
    for idx, run in enumerate(all_runs):
        key = (run["pair"], run["direction"], run["glossary"])
        if key not in groups:
            groups[key] = []
            group_keys_order.append(key)
        groups[key].append(idx)

    result: list[dict] = []
    for key in group_keys_order:
        indices = groups[key]
        if len(indices) == 1:
            result.append(all_runs[indices[0]])
        else:
            # Сортировка: по QI_agg, при равенстве -- по repeat (меньший раньше)
            indices_sorted = sorted(
                indices,
                key=lambda i: (all_runs[i]["QI_agg"], all_runs[i]["repeat"]),
            )
            n = len(indices_sorted)
            # Медиана: при нечётном -- средний; при чётном -- больший из двух средних
            if n % 2 == 1:
                median_idx = indices_sorted[n // 2]
            else:
                # Два средних: n//2 - 1 и n//2; выбираем больший по QI_agg
                lo = indices_sorted[n // 2 - 1]
                hi = indices_sorted[n // 2]
                qi_lo = all_runs[lo]["QI_agg"]
                qi_hi = all_runs[hi]["QI_agg"]
                if qi_hi > qi_lo:
                    median_idx = hi
                elif qi_lo > qi_hi:
                    median_idx = lo
                else:
                    # Равные QI_agg -- выбираем меньший repeat
                    median_idx = lo if all_runs[lo]["repeat"] < all_runs[hi][
                        "repeat"
                    ] else hi
            result.append(all_runs[median_idx])

    return result
