"""CI-гейты полигона перевода (§9).

Скрипты standalone: каждый запускается как `python3 testbed/ci/<имя>.py ...`
с exit 0/1 и может вызываться любым CI-харнессом или оркестратором вручную.
"""

import sys
from pathlib import Path

# Бутстрап путей: корень проекта (для `testbed.eval.*`) и каталог eval
# (для плоских импортов вида `from resolve_citations import ...`,
# которые используют модули eval).
_project_root = Path(__file__).resolve().parents[2]
_eval_dir = _project_root / "testbed" / "eval"
for _p in (str(_project_root), str(_eval_dir)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
