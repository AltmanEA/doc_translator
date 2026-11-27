"""Конфигурация pytest для поддиректории eval.

Добавляет родительскую директорию проекта в sys.path, чтобы можно было
импортировать модули eval через полные пути, например:
    from testbed.eval.glossary_parse import parse_tsv
"""

import os
import sys
from pathlib import Path

_project_root = Path(__file__).resolve().parents[1]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))
