"""Конфигурация pytest для каталога ci.

Добавляет корень проекта и каталог testbed/eval в sys.path: модули eval
используют плоские внутренние импорты (`from resolve_citations import ...`).
"""

import sys
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
_eval_dir = _project_root / "testbed" / "eval"
for _p in (str(_project_root), str(_eval_dir)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
