#!/usr/bin/env python3
"""Генератор глобального манифеста для testbed.

Сканирует ``testbed/domains/<domain>/docs/<pair>/`` и пишет единый
TSV-манифест ``testbed/manifest.md`` (Приложение B спецификации):

    domain\t\tpair\tru\ten\tno_reference\tdirections

Правила вывода:
- ru = 1, если есть ru.md; en = 1, если есть en.md;
- пара без обоих файлов пропускается;
- no_reference = 1 ⇔ ровно один из файлов; иначе 0;
- directions: оба → ru2en;en2ru, только ru → ru2en, только en → en2ru;
- домены и пары сортируются лексикографически;
- невалидные имена (не ^[a-z0-9]+(-[a-z0-9]+)*$) пропускаются с warning на stderr.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

_VALID_NAME_RE = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')


def _is_valid_name(name: str) -> bool:
    return bool(_VALID_NAME_RE.fullmatch(name))


def generate_manifest_text(testbed_root: Path) -> str:
    """Вернуть текст манифеста как строку.

    Параметры
    ---------
    testbed_root : Path
        Корень тестового стенда (в нём ожидается *domains/*).

    Возвращает
    ----------
    str
        UTF-8 текст, начинающийся с комментария ``# Manifest …``, далее —
        отсортированные TSV-строки, разделённые ``\n``.
    """
    domains_dir = testbed_root / "domains"
    if not domains_dir.is_dir():
        raise FileNotFoundError(f"каталог {domains_dir} не найден")

    rows: list[tuple[str, str, int, int]] = []  # domain, pair, ru, en

    for domain in sorted(domains_dir.iterdir()):
        if not domain.is_dir():
            continue
        if not _is_valid_name(domain.name):
            print(
                f"warning: пропускаем невалидный домен «{domain.name}»",
                file=sys.stderr,
            )
            continue
        docs_dir = domain / "docs"
        if not docs_dir.is_dir():
            continue
        for pair in sorted(docs_dir.iterdir()):
            if not pair.is_dir():
                continue
            if not _is_valid_name(pair.name):
                print(
                    f"warning: пропускаем невалидную пару «{domain}/{pair.name}»",
                    file=sys.stderr,
                )
                continue
            has_ru = (pair / "ru.md").is_file()
            has_en = (pair / "en.md").is_file()
            if not (has_ru or has_en):
                # Пара без обоих файлов — пропускается
                continue
            ru_val = 1 if has_ru else 0
            en_val = 1 if has_en else 0
            no_ref = 1 if (ru_val + en_val) == 1 else 0
            dirs_parts = []
            if has_ru:
                dirs_parts.append("ru2en")
            if has_en:
                dirs_parts.append("en2ru")
            directions = ";".join(dirs_parts)
            rows.append((domain.name, pair.name, ru_val, en_val, no_ref, directions))

    lines = [f"# Manifest — глобальный справочник пар перевода\n"]
    for d, p, r, e, nr, dr in rows:
        lines.append(f"{d}\t{p}\t{r}\t{e}\t{nr}\t{dr}\n")

    return "".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Генератор глобального манифеста")
    parser.add_argument(
        "testbed",
        nargs="?",
        default=None,
        help="путь к testbed (по умолчанию testbed относительно репозитория)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        default=False,
        help="сравнить с существующим манифестом; выйти 1 при расхождении",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent.parent  # doc_translator
    if args.testbed:
        tb = Path(args.testbed).resolve()
    else:
        tb = repo_root / "testbed"

    out_path = tb / "manifest.md"

    try:
        new_content = generate_manifest_text(tb)
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)

    if args.check:
        if out_path.exists():
            existing = out_path.read_text(encoding="utf-8")
            if existing != new_content:
                print(f"расхождение с {out_path}", file=sys.stderr)
                sys.exit(1)
            else:
                print("совпадение (--check passed)", file=sys.stderr)
                sys.exit(0)
        else:
            print(f"{out_path} не существует (--check failed)", file=sys.stderr)
            sys.exit(1)

    out_path.write_text(new_content, encoding="utf-8")
    count = new_content.strip().count("\n") - 1  # первая строка — комментарий
    if count < 0:
        count = 0
    print(f"написано {count} строк в {out_path}")


if __name__ == "__main__":
    main()
