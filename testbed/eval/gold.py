#!/usr/bin/env python3
"""Parse, judge, compare, and self-check anchor gold judgements (§9).

Public API (fixed contract):
    parse_gold(text)       -> list[dict]
    load_gold(path)        -> list[dict]
    judge_gold(pair, fn)   -> dict
    compare_pair(pair, j)  -> dict
    check_anchoring(pairs, judged_list) -> dict
    gold_hash(path)         -> str
    main(argv)              -> int
"""

import hashlib
import json
import re
import sys
from pathlib import Path

# When run directly, add parent dirs so imports work.
_script_dir = Path(__file__).resolve().parent          # testbed/eval/
_parent   = _script_dir.parent                          # testbed/
_grandpa  = _parent.parent                              # doc_translator/
for d in (_grandpa, _parent):
    if str(d) not in sys.path:
        sys.path.insert(0, str(d))

from prose_words import count_prose_words as prose_words
from metrics import compute_M
from judge import parse_judge_response, evaluate_judge


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _parse_prose_w(source: str) -> int:
    """Вычислить W по тексту источника."""
    return prose_words(source)


# ---------------------------------------------------------------------------
# parse_gold
# ---------------------------------------------------------------------------

_SECTION_RE = re.compile(r"^##\s+G(\d{2})\s+[-—–]+\s+(.+)$", re.MULTILINE)


def parse_gold(text: str) -> list[dict]:
    """Парсит содержимое gold_judgements.md → список пар.

    Каждая пара — dict с ключами: gid, name, source, target, W, errors.
    Бросает ValueError при: пустой текст / нет пар / errors не JSON-список /
    нет source или target блока.
    """
    if not text or not text.strip():
        raise ValueError("Empty input text")

    # Найти все заголовки секций ## GNN — name
    sections = []
    pos = 0
    for m in _SECTION_RE.finditer(text):
        start = m.start()
        end = m.end(0)  # до конца заголовка
        sections.append((m.group(1), m.group(2).strip(), start, end))

    if not sections:
        raise ValueError("No golden pairs found (missing ## GNN header)")

    pairs: list[dict] = []
    for i, (nn, name, start, _) in enumerate(sections):
        gid = f"G{nn}"
        # Тело: от конца текущего заголовка до начала следующего или EOF
        body_start = start + len(text[start:].split("\n", 1)[0]) + 1
        if i < len(sections) - 1:
            body_end = sections[i + 1][2]
        else:
            body_end = len(text)
        body = text[body_start:body_end]

        # Извлечь W из строки "- W: N"
        w_match = re.search(r"^-\s+W:\s*(\d+)\s*$", body, re.MULTILINE)
        if w_match:
            W = int(w_match.group(1))
        else:
            # Попытаться найти source для авто-W
            src_blocks = _extract_fenced(body, "source")
            if src_blocks:
                W = _parse_prose_w(src_blocks[0])
            else:
                W = 0  # fallback; parse будет валидировать позже

        # Извлечь fenced блоки
        source_text = _extract_fenced(body, "source")
        target_text = _extract_fenced(body, "target")
        errors_raw = _extract_fenced(body, "errors")

        if not source_text:
            raise ValueError(f"{gid}: missing source block")
        if not target_text:
            raise ValueError(f"{gid}: missing target block")

        if not errors_raw:
            raise ValueError(f"{gid}: missing errors block")

        # Парсить ошибки как JSON
        try:
            errors = json.loads(errors_raw[0])
        except json.JSONDecodeError:
            raise ValueError(f"{gid}: errors block is not valid JSON")

        if not isinstance(errors, list):
            raise ValueError(f"{gid}: errors block must be a JSON array")

        pairs.append({
            "gid": gid,
            "name": name,
            "source": source_text[0],
            "target": target_text[0],
            "W": W,
            "errors": errors,
        })

    if not pairs:
        raise ValueError("Parsed zero pairs")

    return pairs


def _extract_fenced(body: str, lang: str) -> list[str]:
    """Извлечь все fenced блоки данного языка из тела секции."""
    pattern = re.compile(
        r"^```" + re.escape(lang) + r"\s*\n(.*?)^```\s*$",
        re.MULTILINE | re.DOTALL,
    )
    return [m.group(1) for m in pattern.finditer(body)]


# ---------------------------------------------------------------------------
# load_gold
# ---------------------------------------------------------------------------

def load_gold(path: str) -> list[dict]:
    """Прочитать UTF-8 файл и распарсить через parse_gold."""
    text = Path(path).read_text(encoding="utf-8")
    return parse_gold(text)


# ---------------------------------------------------------------------------
# judge_gold
# ---------------------------------------------------------------------------

def judge_gold(pair: dict, judge_fn) -> dict:
    """Прогнать пару через judge_fn и оценить результат.

    judge_fn(source, target) -> raw_json_str (сиgнатура оркестратора LLM).

    Возвращает dict с полями:
        gid, M, M_available, pred_counts, unresolved_share.
    """
    raw = judge_fn(pair["source"], pair["target"])
    errors_parsed = parse_judge_response(raw)
    res = evaluate_judge(errors_parsed, pair["W"], pair["source"], pair["target"])

    return {
        "gid": pair["gid"],
        "M": res["M"],
        "M_available": res["M_available"],
        "pred_counts": {
            "critical": res["critical"],
            "major": res["major"],
            "minor": res["minor"],
        },
        "unresolved_share": res["judge_unresolved_share"],
    }


# ---------------------------------------------------------------------------
# compare_pair
# ---------------------------------------------------------------------------

def compare_pair(pair: dict, judged: dict) -> dict:
    """Сравнить gold counts (из pair['errors']) c judged['pred_counts'].

    Возвращает:
        severity_mismatch, total_gold_errors, M_gold, M_pred, delta_M,
        unresolved_share.
    """
    gold_counts = {"critical": 0, "major": 0, "minor": 0}
    for e in pair.get("errors", []):
        sev = e.get("severity")
        if sev in gold_counts:
            gold_counts[sev] += 1

    total_gold = sum(gold_counts.values())
    M_gold = compute_M(pair["W"], *gold_counts.values())

    pc = judged["pred_counts"]
    mismatch = (
        abs(gold_counts["critical"] - pc["critical"])
        + abs(gold_counts["major"] - pc["major"])
        + abs(gold_counts["minor"] - pc["minor"])
    )

    delta_M = round(judged["M"] - M_gold, 4)

    return {
        "gid": pair["gid"],
        "severity_mismatch": mismatch,
        "total_gold_errors": total_gold,
        "M_gold": M_gold,
        "M_pred": judged["M"],
        "delta_M": delta_M,
        "unresolved_share": judged["unresolved_share"],
    }


# ---------------------------------------------------------------------------
# check_anchoring
# ---------------------------------------------------------------------------

def check_anchoring(
    pairs: list[dict],
    judged_list: list[dict],
    *,
    severity_mismatch_share_max: float = 0.05,
    delta_m_max: float = 0.03,
    unresolved_share_max: float = 0.05,
) -> dict:
    """Проверить самосогласованность gold-markup.

    judged_list — уже прогнанный через judge_gold + compare_pair список.

    Возвращает ok, severity_share, worst_delta_M, n_pairs, violations.
    """
    assert len(pairs) == len(judged_list), "pairs and judged_list must align"

    comparisons = [compare_pair(p, j) for p, j in zip(pairs, judged_list)]

    total_gold = sum(c["total_gold_errors"] for c in comparisons)
    total_mismatch = sum(c["severity_mismatch"] for c in comparisons)
    agg_sev_share = total_mismatch / max(total_gold, 1) if total_gold > 0 else 0.0

    violations: list[str] = []
    if agg_sev_share > severity_mismatch_share_max:
        violations.append(
            f"severity_share={agg_sev_share:.4f} > {severity_mismatch_share_max:.4f}"
        )

    worst_dM = 0.0
    for c in comparisons:
        dM = abs(c["delta_M"])
        if dM > worst_dM:
            worst_dM = dM
        if dM > delta_m_max:
            violations.append(f"pair {c['gid']}: |ΔM|={dM:.4f} > {delta_m_max:.4f}")
        if c["unresolved_share"] > unresolved_share_max:
            violations.append(
                f"pair {c['gid']}: unresolved={c['unresolved_share']:.4f} > {unresolved_share_max:.4f}"
            )

    return {
        "ok": len(violations) == 0,
        "severity_share": round(agg_sev_share, 4),
        "worst_delta_M": round(worst_dM, 4),
        "n_pairs": len(pairs),
        "violations": violations,
    }


# ---------------------------------------------------------------------------
# gold_hash
# ---------------------------------------------------------------------------

def gold_hash(path: str) -> str:
    """SHA-256 hex-digest файла (байтовый, без изменения encoding)."""
    data = Path(path).read_bytes()
    return hashlib.sha256(data).hexdigest()


# ---------------------------------------------------------------------------
# main (self-check CLI)
# ---------------------------------------------------------------------------

def main(argv=None) -> int:
    """CLI: проверяет gold на самосогласованность без LLM.

    Для каждой пары пропускает через «идеального» судью (возвращает
    оригинальные errors пары) → ожидаем ΔM≈0, unresolved≤5 %, check_anchoring.ok.

    Usage: python gold.py [--gold path/to/gold_judgements.md]
    """
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--gold", default="testbed/gold_judgements.md",
        help="Path to gold_judgements.md",
    )
    args = parser.parse_args(argv)

    pairs = load_gold(args.gold)
    h = gold_hash(args.gold)
    print(f"Loaded {len(pairs)} pairs  hash={h[:16]}...")

    # Идеальный судья: замыкание над мапой (source+target)→errors.
    # Каждая пара уникальна по source/target, поэтому мапа работает без конфликтов.
    _pair_map: dict[tuple[str, str], list[dict]] = {
        (p["source"], p["target"]): p["errors"] for p in pairs
    }

    def _ideal_judge_fn(source: str, target: str) -> str:
        return json.dumps({"errors": _pair_map.get((source, target), [])})

    judged: list[dict] = []
    for p in pairs:
        j = judge_gold(p, _ideal_judge_fn)
        judged.append(j)

    result = check_anchoring(pairs, judged)
    result["hash"] = h

    print(f"Anchoring ok: {result['ok']}")
    print(f"  severity_share: {result['severity_share']}")
    print(f"  worst |ΔM|:     {result['worst_delta_M']}")
    print(f"  n_pairs:        {result['n_pairs']}")
    for v in result["violations"]:
        print(f"  VIOLATION: {v}")

    if result["ok"]:
        print("PASS — self-check succeeded.")
        return 0
    else:
        print("FAIL — anchoring violations detected.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
