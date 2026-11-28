# -*- coding: utf-8 -*-
"""Раннер одного прогона конвейера translate-document.

Гибридная модель исполнения: раннер НЕ вызывает LLM и не порождает агентов.
Внешний мир — инъектируемый ``Invoker``. Раннер отвечает за инфраструктуру:
подготовку work-каталога, циклы повторов, копирование результатов в runs/,
проверки изоляции (§1.1) и сбор метаданных.

Рабочий каталог конвейера оперирует именами контракта artifacts.md —
``work/<run-id>/source`` и ``work/<run-id>/glossary`` (без расширения);
при переносе в runs/ раннер пишет КОПИИ с именами спецификации —
``source.md`` и ``glossary.txt`` (§4 шаг 3, §6 дерево).
Побайтовые копии, оригинал полигона не трогается.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from hashlib import sha256
from pathlib import Path
from typing import Protocol

from testbed.eval.manifest import ManifestRow, load_manifest, pair_path
from testbed.eval.meta import sha256_file

NAME_OK = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
EXPECTED_ARTIFACTS = ("classified.md", "decisions.md", "translated.md", "check-report.md")
_VALID_DIRS = {"ru2en", "en2ru"}


class Invoker(Protocol):
    def run_pipeline(
        self,
        work_dir: Path,
        *,
        direction: str,
        glossary: bool,
        timeout_min: int,
    ) -> tuple[bool, str | None]:
        """Одна попытка запустить конвейер translate-document в work_dir.

        Возвращает ``(ok, crash_reason)``: ok=True если шаги отработали; иначе
        crash_reason 'timeout' | 'error'. Повторы и таймауты — ответственность
        раннера.
        """


# ──────────────────── публичные функции ────────────────────


def make_run_id(
    pair: str, direction: str, glossary: bool, repeat: int = 1
) -> str:
    """Сформировать run-id по §3.3.

    Формат: ``<domain>/<pair>--<dir>--<gloss|nogloss>``
    (слэш внутри создаёт вложенный каталог, парсеры НЕ заменяют / на -).

    repeat 2→--r2, 3→--r3; вне 1..3 → ValueError.
    direction вне {ru2en, en2ru} → ValueError.
    Компоненты pair и direction должны соответствовать NAME_OK → иначе ValueError.
    """
    if repeat not in (1, 2, 3):
        raise ValueError(f"repeat={repeat}; ожидается 1..3")
    if direction not in _VALID_DIRS:
        raise ValueError(f"направление {direction!r}; допустимы {_VALID_DIRS}")

    # Парсим pair='domain/pair'
    if "/" not in pair:
        raise ValueError(f"параметр pair должен содержать '/': {pair!r}")
    domain_str, pair_str = pair.split("/", 1)

    # Проверка компонентов NAME_OK
    if not NAME_OK.fullmatch(domain_str):
        raise ValueError(
            f"компонент домена '{domain_str}' не соответствует NAME_OK"
        )
    if not NAME_OK.fullmatch(pair_str):
        raise ValueError(
            f"компонент пары '{pair_str}' не соответствует NAME_OK"
        )
    if not NAME_OK.fullmatch(direction):
        raise ValueError(
            f"направление '{direction}' не соответствует NAME_OK"
        )

    gloss_tag = "gloss" if glossary else "nogloss"
    repeat_suffix = ""
    if repeat == 2:
        repeat_suffix = "--r2"
    elif repeat == 3:
        repeat_suffix = "--r3"

    return f"{domain_str}/{pair_str}--{direction}--{gloss_tag}{repeat_suffix}"


def preflight(repo_root: str | Path, pair_dir: str | Path) -> tuple[bool, str]:
    """Запустить ``bash testbed/eval/check_pair.sh <pair_dir>``.

    Returns:
        ``(True, stdout+stderr)`` при успехе (rc==0),
        ``(False, stdout+stderr)`` при провале.
    """
    r = Path(repo_root)
    script = r / "testbed" / "eval" / "check_pair.sh"
    result = subprocess.run(
        ["bash", str(script), str(pair_dir)],
        capture_output=True, text=True, timeout=30,
    )
    combined = (result.stdout or "") + "\n" + (result.stderr or "")
    return (result.returncode == 0, combined.strip())


def prepare_work(
    work_root: Path,
    run_id: str,
    source_file: Path,
    glossary_file: Path | None,
) -> Path:
    """Подготовить рабочий каталог конвейера по контракту artifacts.md.

    Создаёт ``work_root/run_id/`` (рекурсивно). Если каталог уже существует —
    ``ValueError`` (не перезаписывать).

    Копирует побайтово:
    - ``source_file`` → ``work/run_id/source``
    - ``glossary_file`` → ``work/run_id/glossary`` (если дан)

    Рабочий каталог = ``work/run_id/`` где run-id может содержать ``/``,
    что создаёт вложенные каталоги (§3.3).

    Args:
        work_root: корень временных рабочих каталогов (обычно work/).
        run_id: идентификатор прогона (может содержать '/').
        source_file: путь к исходному файлу полигона.
        glossary_file: путь к мастер-глоссарию или None.

    Returns:
        Путь к созданному рабочему каталогу.

    Raises:
        ValueError: если каталог уже существует.
    """
    work_dir = work_root / run_id

    if work_dir.exists():
        raise ValueError(
            f"рабочий каталог уже существует: {work_dir}. "
            f"Не перезаписываем (артефакты)."
        )

    work_dir.mkdir(parents=True, exist_ok=False)

    # Копия source → work/source
    shutil.copy2(source_file, work_dir / "source")

    # Копия glossary → work/glossary (если дан)
    if glossary_file is not None:
        shutil.copy2(glossary_file, work_dir / "glossary")

    return work_dir


def collect_inputs(
    work_dir: Path, glossary: bool
) -> dict[str, str]:
    """Зафиксировать входные файлы прогона §2.

    Keys: ``{'source.md', 'glossary.txt'}`` ровно столько, сколько передано.

    Args:
        work_dir: рабочий каталог (содержит 'source' [, 'glossary'].
        glossary: есть ли глоссарий в этом прогоне.

    Returns:
        Словарь {имя_по_контракту: sha256}.

    Raises:
        FileNotFoundError: если ожидаемый файл отсутствует.
    """
    result: dict[str, str] = {}
    source_path = work_dir / "source"
    if not source_path.is_file():
        raise FileNotFoundError(
            f"ожидался файл source в {work_dir}: {source_path}"
        )
    result["source.md"] = sha256_file(source_path)

    if glossary:
        gloss_path = work_dir / "glossary"
        if not gloss_path.is_file():
            raise FileNotFoundError(
                f"ожидался файл glossary в {work_dir}: {gloss_path}"
            )
        result["glossary.txt"] = sha256_file(gloss_path)

    return result


def collect_eval_inputs(
    repo_root: str | Path,
    domain: str,
    pair_dir: Path,
) -> dict[str, str | None]:
    """Собрать eval_inputs для meta.json §2.

    Ключи строго:
        notes_hash, allowlist_global_hash, allowlist_domain_hash,
        reference_hash (или None), master_glossary_hash

    reference_hash определяется так: если source — ru.md → эталон en.md
    (и наоборот). Если парный файл отсутствует — None (no-reference).

    Args:
        repo_root: корень репозитория.
        domain: имя домена.
        pair_dir: каталог пары (содержит ru.md|en.md, NOTES.md).

    Returns:
        Словарь с хешами eval_input'ов.
    """
    r = Path(repo_root)
    result: dict[str, str | None] = {}

    # notes_hash — хешируем содержимое NOTES.md пары
    notes_path = pair_dir / "NOTES.md"
    result["notes_hash"] = sha256_file(notes_path)

    # allowlist_global_hash
    ag_path = r / "testbed" / "allowlist.txt"
    result["allowlist_global_hash"] = sha256_file(ag_path)

    # allowlist_domain_hash — доменный allowlist (если нет — None)
    ad_path = r / "testbed" / "domains" / domain / "allowlist.txt"
    if ad_path.is_file():
        result["allowlist_domain_hash"] = sha256_file(ad_path)
    else:
        result["allowlist_domain_hash"] = None

    # reference_hash:
    #   ru.md → source, en.md → reference;  en.md → source, ru.md → reference
    #   Если парный файл отсутствует — None (no-reference)
    ru_path = pair_dir / "ru.md"
    en_path = pair_dir / "en.md"
    ref_hash: str | None = None
    if ru_path.is_file() and not en_path.is_file():
        # Только ru.md → no-reference (нет английского эталона)
        ref_hash = None
    elif en_path.is_file() and not ru_path.is_file():
        # Только en.md → no-reference (нет русского эталона)
        ref_hash = None
    elif ru_path.is_file() and en_path.is_file():
        # Оба есть — reference зависит от направления вызова.
        # Эта функция НЕ знает направление, поэтому берём ru как source,
        # en как reference. Вызывающий при необходимости переопределит на None
        # через run_one (устанавливает no_reference=True).
        ref_hash = sha256_file(en_path)

    result["reference_hash"] = ref_hash

    # master_glossary_hash
    mg_path = r / "testbed" / "domains" / domain / "glossary.txt"
    result["master_glossary_hash"] = sha256_file(mg_path)

    return result


def _copy_run_tree(work_dir: Path, dst: Path, glossary: bool) -> None:
    """Скопировать дерево рабочего каталога в runs/ с именованием по спецификации.

    Побайтовые копии:
    - ``work/source`` → ``dst/source.md``
    - ``work/glossary`` → ``dst/glossary.txt`` (если glossary)
    - *.md артефакты (classified.md, decisions.md, translated.md, check-report.md) как есть
    - ``work/resume/*.md`` → ``dst/resume/*.md`` (резюме шагов; входят в
      протокол как первичные данные для сверки честности заявлений — A6 и
      дисциплина процесса P, SPECIFICATION §5.5)

    Вызывается отдельно — тестируется отдельно.
    """
    dst.mkdir(parents=True, exist_ok=True)

    # source → source.md
    src_file = work_dir / "source"
    if src_file.is_file():
        shutil.copy2(src_file, dst / "source.md")

    # glossary → glossary.txt
    if glossary:
        g_file = work_dir / "glossary"
        if g_file.is_file():
            shutil.copy2(g_file, dst / "glossary.txt")

    # Остальные .md артефакты
    for md_file in sorted(work_dir.glob("*.md")):
        shutil.copy2(md_file, dst / md_file.name)

    # Резюме шагов — сохраняется подкаталогом
    resume_dir = work_dir / "resume"
    if resume_dir.is_dir():
        (dst / "resume").mkdir(parents=True, exist_ok=True)
        for md_file in sorted(resume_dir.glob("*.md")):
            shutil.copy2(md_file, dst / "resume" / md_file.name)


def run_one(
    repo_root: str | Path,
    work_root: Path,
    runs_batch_dir: Path,
    *,
    pair: str,
    direction: str,
    glossary: bool,
    repeat: int,
    invoker: Invoker,
    timeout_min: int = 30,
    retries_max: int = 1,
    no_reference: bool = False,
) -> dict:
    """Полный цикл §4.1–§4.8 для ОДНОГО прогона.

    Args:
        repo_root: корень репозитория.
        work_root: путь к временным рабочим каталогам (work/).
        runs_batch_dir: цель копирования успешных прогонов (runs/batch/).
        pair: строка вида 'domain/pair'.
        direction: 'ru2en' или 'en2ru'.
        glossary: True если прогон с глоссарием.
        repeat: номер повтора шума (1, 2 или 3).
        invoker: инъектируемый объект, запускающий конвейер.
        timeout_min: таймаут одной попытки в минутах.
        retries_max: макс. кол-во повторных попыток (инфраструктурные сбои).
        no_reference: True если пара не имеет эталона.

    Returns:
        dict записи runs[] по §2.
    """
    r = Path(repo_root)

    # Разбираем pair
    domain_str, pair_str = pair.split("/", 1)

    # Запоминаем кол-во вызовов invoker для проверки preflight-fail
    invoker_call_count: list[int] = [0]
    _orig_run_pipeline = invoker.run_pipeline
    def _tracked_run_pipeline(*args, **kwargs):
        invoker_call_count[0] += 1
        return _orig_run_pipeline(*args, **kwargs)
    invoker.run_pipeline = _tracked_run_pipeline

    # Шаг 1: preflight
    row = _find_manifest_row(r, domain_str, pair_str)
    pair_dir_for_preflight = pair_path(r, row) if row else None
    if row is None:
        # Пара не в манифесте — пропускаем
        pf_ok, pf_msg = (False, "not-in-manifest")
    else:
        pf_ok, pf_msg = preflight(r, pair_dir_for_preflight)

    if not pf_ok:
        return {
            "run_id": "",
            "pair": pair,
            "direction": direction,
            "glossary": glossary,
            "repeat": repeat,
            "inputs": {},
            "eval_inputs": {},
            "status": "skipped",
            "crash_reason": "preflight",
            "retries": 0,
            "p_violations": [],
        }

    # Определяем source файл для направления
    if direction == "ru2en":
        source_file = pair_dir_for_preflight / "ru.md"
    else:
        source_file = pair_dir_for_preflight / "en.md"

    master_glossary = (
        r / "testbed" / "domains" / domain_str / "glossary.txt"
    ) if glossary else None

    # Шаг 2: prepare_work
    work_dir = prepare_work(work_root, pair, source_file, master_glossary)

    # Шаг 3: фиксируем inputs
    inputs = collect_inputs(work_dir, glossary)

    # collect_eval_inputs
    ev_inputs = collect_eval_inputs(r, domain_str, pair_dir_for_preflight)
    if no_reference:
        ev_inputs["reference_hash"] = None
    # Также добавляем no-reference флаг в eval_inputs чтобы он был явным
    ev_inputs["no_reference"] = no_reference

    # Проверка изоляции §1.1: содержимое work == {source[,glossary]}
    # «на момент запуска» — до вызова конвейера, после prepare_work
    p_violations: list[dict] = []
    expected_files_in_work = {"source", "glossary"} if glossary else {"source"}
    actual_files_before = {f.name for f in work_dir.iterdir()}
    extra_files_before = actual_files_before - expected_files_in_work
    if extra_files_before:
        for ef in sorted(extra_files_before):
            p_violations.append({
                "rule": "1.1",
                "citation": f"work/{pair}/{ef}",
            })

    # Шаг 4: цикл попыток (retries_max + 1 попыток)
    status: str = "crashed"
    crash_reason: str | None = None
    attempt_retries: int = 0

    max_attempts = 1 + retries_max
    for attempt in range(max_attempts):
        ok, reason = invoker.run_pipeline(
            work_dir,
            direction=direction,
            glossary=glossary,
            timeout_min=timeout_min,
        )

        if ok:
            # Проверяем ожидаемые артефакты
            missing = []
            for art_name in EXPECTED_ARTIFACTS:
                if not (work_dir / art_name).is_file():
                    missing.append(art_name)
            if missing:
                crash_reason = f"missing_artifacts:{','.join(missing)}"
                status = "crashed"
                attempt_retries += 1
                continue

            # Успех!
            status = "ok"
            crash_reason = None
            break
        else:
            attempt_retries += 1
            crash_reason = reason or "error"
            status = "crashed"
            if attempt < max_attempts - 1:
                continue
            # Исчерпали попытки
            break

    # Проверка изоляции §1.1 после успешного выполнения конвейера:
    # в work_dir кроме {source, glossary?} и ожидаемых артефактов не должно быть файлов.
    if status == "ok":
        allowed_after = set(expected_files_in_work) | set(EXPECTED_ARTIFACTS)
        actual_files_after = {f.name for f in work_dir.iterdir()}
        extra_after = actual_files_after - allowed_after
        if extra_after:
            for ef in sorted(extra_after):
                p_violations.append({
                    "rule": "1.1",
                    "citation": f"work/{pair}/{ef}",
                })

    # Обновляем run_id в результате
    run_id_result = make_run_id(pair, direction, glossary, repeat)
    if status == "skipped":
        run_id_result = ""

    # Шаг 5: успешный → копируем в runs
    if status == "ok":
        dst_dir = runs_batch_dir / run_id_result  # §6: runs/<batch>/<run-id>/
        _copy_run_tree(work_dir, dst_dir, glossary)
        # Шаг 8: удаляем work-каталог
        shutil.rmtree(work_dir)
    # Если статус != ok — ничего не копируем, work/ остаётся (будет удалён batch-уровнем)

    result: dict = {
        "run_id": run_id_result,
        "pair": pair,
        "direction": direction,
        "glossary": glossary,
        "repeat": repeat,
        "inputs": inputs,
        "eval_inputs": ev_inputs,
        "status": status,
        "crash_reason": crash_reason,
        "retries": attempt_retries if status == "crashed" else 0,
        "p_violations": p_violations,
    }
    if status == "skipped":
        result["retries"] = 0

    return result


# ──────────────────── вспомогательные ────────────────────


def _find_manifest_row(
    repo_root: Path, domain: str, pair: str
) -> ManifestRow | None:
    """Найти строку манифеста по (domain, pair)."""
    try:
        rows = load_manifest(repo_root / "testbed" / "manifest.md")
    except FileNotFoundError:
        return None
    for row in rows:
        if row.domain == domain and row.pair == pair:
            return row
    return None
