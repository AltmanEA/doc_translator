"""Идентификация версии и meta.json — публичный API §2."""

import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
VALID_BATCH_TYPES = {"smoke", "full", "targeted"}
SPEC_VERSION = "1.4"

# Путь к корню репозитория (откуда идёт работа).
_REPO_ROOT = Path(__file__).resolve().parent.parent.parent


def _sha256_bytes(data: bytes) -> str:
    """Хеш SHA-256 набора байт."""
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path | str) -> str:
    """SHA-256 файла, прочитанного как двоичные данные."""
    p = Path(path) if isinstance(path, str) else path
    with open(p, "rb") as f:
        return _sha256_bytes(f.read())


def sha256_text(text: str) -> str:
    """SHA-256 текстовой строки (кодировка UTF-8)."""
    return _sha256_bytes(text.encode("utf-8"))


def git_rev(repo_root: Path | str) -> tuple[str, bool]:
    """(ревизия HEAD, признак грязности).

    Если `git rev-parse HEAD` падает → ("unknown", False).
    Dirty определяется по непустому выводу `git status --porcelain`; untracked считаются.
    Флаг dirty определяет «чистоту» рабочей директории; суффикс -dirty добавляется
    внутри collect_meta, а не здесь.
    """
    r = Path(repo_root) if isinstance(repo_root, str) else repo_root
    try:
        res = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=str(r), capture_output=True, text=True, timeout=30,
        )
        if res.returncode != 0:
            return "unknown", False
        rev = res.stdout.strip()
    except (subprocess.SubprocessError, FileNotFoundError):
        return "unknown", False

    # Dirty check: любой вывод означает изменения или untracked.
    try:
        res2 = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=str(r), capture_output=True, text=True, timeout=30,
        )
        dirty = bool(res2.stdout.strip()) if res2.returncode == 0 else False
    except (subprocess.SubprocessError, FileNotFoundError):
        dirty = False

    return rev, dirty


def pipeline_hashes(repo_root: Path | str) -> dict[str, str]:
    """SHA-256 всех файлов конвейера: .agents/agents/* и .agents/skills/translate-document/**."""
    r = Path(repo_root) if isinstance(repo_root, str) else repo_root
    result: dict[str, str] = {}

    agents_dir = r / ".agents" / "agents"
    skills_dir = r / ".agents" / "skills" / "translate-document"

    def _walk_and_hash(directory: Path) -> None:
        if not directory.is_dir():
            return
        for entry in sorted(directory.rglob("*")):
            if entry.is_file():
                rel = str(entry.relative_to(r)).replace(os.sep, "/")
                result[rel] = sha256_file(entry)

    _walk_and_hash(agents_dir)
    _walk_and_hash(skills_dir)

    # Сортировка по ключам для детерминизма.
    return dict(sorted(result.items()))


_EVAL_SCRIPTS = [
    "testbed/eval/invariants.py",
    "testbed/eval/term_f1.py",
    "testbed/eval/prose_words.py",
    "testbed/eval/number_lines.py",
    "testbed/eval/resolve_citations.py",
    "testbed/eval/glossary_parse.py",
    "testbed/eval/parse_notes.py",
    "testbed/eval/metrics.py",
    "testbed/eval/judge.py",
    "testbed/eval/b_scorer.py",
    "testbed/eval/release_gate.py",
    "testbed/eval/qi_calibration.py",
]


def eval_script_hashes(repo_root: Path | str) -> dict[str, str]:
    """SHA-256 оценочных скриптов + версия лемматизатора."""
    import importlib.metadata

    r = Path(repo_root) if isinstance(repo_root, str) else repo_root
    result: dict[str, str] = {}

    for name in _EVAL_SCRIPTS:
        fp = r / name
        if fp.exists():
            result[name] = sha256_file(fp)

    try:
        pymorphy_ver = importlib.metadata.version("pymorphy3")
    except importlib.metadata.PackageNotFoundError:
        pymorphy_ver = "unknown"
    result["lemmatizer"] = pymorphy_ver

    return dict(sorted(result.items()))


def _required_hash(repo_root: Path | str, label: str, *rel_paths: str) -> str:
    """SHA-256 первого существующего обязательного пути (бросает FileNotFoundError)."""
    r = Path(repo_root) if isinstance(repo_root, str) else repo_root
    for rel in rel_paths:
        fp = r / rel
        if fp.exists():
            return sha256_file(fp)
    # Последний шанс: самый конкретный путь.
    fp = r / rel_paths[0]
    if not fp.exists():
        raise FileNotFoundError(f"{label}: {fp}")
    return sha256_file(fp)


def _optional_hash(repo_root: Path | str, label: str, *rel_paths: str) -> Optional[str]:
    """SHA-256 опционального пути или None."""
    r = Path(repo_root) if isinstance(repo_root, str) else repo_root
    for rel in rel_paths:
        fp = r / rel
        if fp.exists():
            return sha256_file(fp)
    return None


def collect_meta(
    repo_root: Path | str,
    *,
    version: str,
    batch_type: str,
    models: dict,
    decode: dict,
    b_scorer: str,
    judge_prompt_rev: str,
    date_utc: Optional[str] = None,
    timeout_min: int = 30,
    retries_max: int = 1,
) -> dict:
    """Собрать полный словарь meta.json по §2.

    Параметры валидируются; при ошибке — ValueError.
    Обязательные файлы бросают FileNotFoundError при отсутствии.
    """
    # --- Валидации ---
    if not NAME_RE.fullmatch(version):
        raise ValueError(
            f"Недопустимое имя версии '{version}': разрешён только "
            r"^[a-z0-9]+(-[a-z0-9]+)*$, подстрока '--' запрещена."
        )
    if batch_type not in VALID_BATCH_TYPES:
        raise ValueError(
            f"Недопустимый batch_type '{batch_type}': "
            f"допустимые значения: {sorted(VALID_BATCH_TYPES)}."
        )

    # Дата UTC по умолчанию.
    if date_utc is None:
        date_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_utc):
        raise ValueError(f"Недопустимый формат даты '{date_utc}': ожидаемый YYYY-MM-DD.")

    r = Path(repo_root) if isinstance(repo_root, str) else repo_root

    # --- Git ревизия ---
    rev_raw, dirty_flag = git_rev(r)
    if dirty_flag:
        rev = rev_raw + "-dirty"
    else:
        rev = rev_raw

    # --- Хеши ---
    ph = pipeline_hashes(r)
    manifest_hash = _required_hash(r, "manifest_hash", "testbed/manifest.md")
    preflight_hash = _required_hash(r, "preflight_script_hash", "testbed/eval/check_pair.sh")
    judge_prompt_hash = _required_hash(r, "judge_prompt_hash", "testbed/eval/judge_prompt.md")

    if b_scorer.startswith("llm"):
        b_prompt_hash = _required_hash(r, "b_prompt_hash", "testbed/eval/b_prompt.md")
    else:
        b_prompt_hash = None

    gold_hash = _optional_hash(r, "gold_judgements_hash", "testbed/gold_judgements.md")

    ev = eval_script_hashes(r)

    # --- Итоговый порядок ключей (§2) ---
    meta: dict = {
        "version": version,
        "rev": rev,
        "pipeline_hashes": ph,
        "manifest_hash": manifest_hash,
        "preflight_script_hash": preflight_hash,
        "models": models,
        "decode": decode,
        "judge_prompt_rev": judge_prompt_rev,
        "judge_prompt_hash": judge_prompt_hash,
        "b_prompt_hash": b_prompt_hash,
        "eval_scripts": ev,
        "gold_judgements_hash": gold_hash,
        "spec_version": SPEC_VERSION,
        "date": date_utc,
        "batch_type": batch_type,
        "timeout_min": timeout_min,
        "retries_max": retries_max,
        "b_scorer": b_scorer,
        "batch_valid": None,
        "batch_invalid_reasons": [],
        "runs": [],
    }
    return meta


def write_meta(batch_dir: Path | str, meta: dict) -> Path:
    """Записать meta.json в batch_dir и вернуть путь к файлу."""
    bd = Path(batch_dir) if isinstance(batch_dir, str) else batch_dir
    bd.mkdir(parents=True, exist_ok=True)
    out_path = bd / "meta.json"

    # Переводим \n внутри строк значений, чтобы JSON сохранял literal переносы.
    def _prepare(obj):
        """Рекурсивно заменяем символы новой строки на экранированные."""
        if isinstance(obj, dict):
            return {k: _prepare(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [_prepare(v) for v in obj]
        elif isinstance(obj, str):
            return obj.replace("\n", "\\n")
        return obj

    prepared = _prepare(meta)

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(prepared, f, ensure_ascii=False, indent=2, sort_keys=False)

    return out_path
