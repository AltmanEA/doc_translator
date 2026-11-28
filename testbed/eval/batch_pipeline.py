# -*- coding: utf-8 -*-
"""Двухпроходный пайплайн запуска полного batch (§4.10 SPECIFICATION.md).

Функция ``run_batch`` — это функция-вершина оркестратора, которая прогоняет
ВЕСЬ batch описанной механикой, при этом конвейер-исполнитель и LLM-оценщики
инъектируемы.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Protocol, Sequence

from testbed.eval.batch import (
    PlannedRun,
    plan_batch,
    plan_noise_repeats,
    select_representatives,
    SMOKE_MATRIX,
    SMOKE_EXPECTED,
    smoke_coverage,
    next_batch_dir,
)
from testbed.eval.evaluate import EvalInvoker, evaluate_run, write_grade
from testbed.eval.grade import parse_grade_md
from testbed.eval.manifest import load_manifest, ManifestRow
from testbed.eval.meta import SPEC_VERSION, collect_meta, write_meta
from testbed.eval.runner import Invoker, run_one, make_run_id


class RunRec(Protocol):
    """Тип возвращаемый run_one — запись Runs[]."""
    run_id: str
    pair: str
    direction: str
    glossary: bool
    repeat: int
    inputs: dict[str, str]
    eval_inputs: dict[str, str | None]
    status: str            # 'ok' | 'crashed' | 'skipped'
    crash_reason: str | None
    retries: int
    p_violations: list[dict]


# ═══════════ helpers для summary/batch.md ═══════════


def _make_batch_md(batch_type: str, runs_list: list[dict],
                   coverage_info: dict, reason_lines: list[str]) -> str:
    lines: list[str] = []
    lines.append(f"# Batch {batch_type}")
    lines.append("")
    lines.append("## Тип")
    lines.append("")
    lines.append(f"**{batch_type}**")
    lines.append("")
    lines.append("## Матрица")
    lines.append("")
    lines.append("| run_id | status | verdict |")
    lines.append("|--------|--------|---------|")
    for rec in runs_list:
        verdict = rec.get("_verdict", "—")
        lines.append(
            f"| {rec['run_id']} | {rec['status']} | {verdict} |"
        )
    lines.append("")
    lines.append("## Покрытие")
    lines.append("")
    complete = coverage_info.get("complete", False)
    lines.append(f"- Полное: **{complete}**")
    missing = coverage_info.get("missing", [])
    if missing:
        lines.append(f"- Пропущено пар-направлений: {len(missing)}")
        for pair, dir_name in missing:
            lines.append(f"  - `{pair}/{dir_name}`")
    lines.append("")
    if reason_lines:
        lines.append("## Причины пропусков / невалидности")
        lines.append("")
        for rline in reason_lines:
            lines.append(f"- {rline}")
        lines.append("")
    return "\n".join(lines) + "\n"


def _make_summary_from_runs(runs_list: list[dict],
                            has_pass2: bool = False) -> str:
    """Собрать summary.md из front matter grade.md прогонов."""
    from yaml import safe_dump

    ok_runs: list[dict] = []
    for rec in runs_list:
        if rec["status"] != "ok":
            continue
        gp = rec.get("_grade_path")
        if not gp:
            continue
        grade_path = Path(gp) if isinstance(gp, str) else gp
        if not grade_path.is_file():
            continue
        md_text = grade_path.read_text(encoding="utf-8")
        try:
            fm = parse_grade_md(md_text)
        except Exception:
            continue
        rec["_fm"] = fm
        ok_runs.append(rec)

    reps = select_representatives([
        {
            "pair": r["pair"],
            "direction": r["direction"],
            "glossary": r["glossary"],
            "repeat": r["repeat"],
            "QI_agg": r.get("_fm", {}).get("QI_agg", 0.0),
        }
        for r in ok_runs
    ])
    reps_qi_vals = [r["QI_agg"] for r in reps]
    avg_qi = sum(reps_qi_vals) / len(reps_qi_vals) if reps_qi_vals else 0.0

    verdict_counts: dict[str, int] = {"PASS": 0, "WEAK": 0, "FAIL": 0}
    fail_details: list[dict] = []
    for r in ok_runs:
        fm = r.get("_fm", {})
        v = fm.get("verdict", "FAIL")
        verdict_counts[v] = verdict_counts.get(v, 0) + 1
        if v == "FAIL":
            fail_details.append({
                "run_id": r["run_id"],
                "fail_reason": fm.get("fail_reason"),
            })

    total_ok = max(len(ok_runs), 1)
    pass_share = verdict_counts.get("PASS", 0) / total_ok

    flags: list[str] = []
    for r in ok_runs:
        fm = r.get("_fm", {})
        if fm.get("T_na"):
            flags.append(f"T_na ({r['run_id']})")
        b_fm = fm.get("blocks", {}).get("B", {})
        if b_fm.get("B_na"):
            flags.append(f"B_na ({r['run_id']})")
        c_fm = fm.get("blocks", {}).get("C", {})
        if c_fm.get("C_na"):
            flags.append(f"C_na ({r['run_id']})")
        if c_fm.get("low_n"):
            flags.append(f"low_n ({r['run_id']})")
        if fm.get("unaccounted"):
            flags.append(f"unaccounted ({r['run_id']})")

    unique_flags = sorted(set(flags))

    front_matter = {
        "preliminary": not has_pass2,
        "spec_version": SPEC_VERSION,
        "mean_QI_agg": round(avg_qi, 4),
        "total_ok": len(ok_runs),
        "representative_count": len(reps_qi_vals),
        "pass_share": round(pass_share, 4),
        "PASS": verdict_counts.get("PASS", 0),
        "WEAK": verdict_counts.get("WEAK", 0),
        "FAIL": verdict_counts.get("FAIL", 0),
        "flags": unique_flags,
    }
    fm_str = safe_dump(front_matter, allow_unicode=True, sort_keys=False)

    lines: list[str] = [f"---\n{fm_str}---", "", "## Summary"]
    lines.append("")
    lines.append(f"- Средний QI_agg (по представителям): **{avg_qi:.4f}**")
    lines.append(f"- Всего ok-прогонов: {len(ok_runs)}, представителей: {len(reps_qi_vals)}")
    lines.append(f"- PASS: {verdict_counts.get('PASS', 0)}, WEAK: {verdict_counts.get('WEAK', 0)}, FAIL: {verdict_counts.get('FAIL', 0)}")
    lines.append(f"- Доля PASS: {pass_share:.4f}")
    if unique_flags:
        lines.append(f"- Пометки: {', '.join(unique_flags)}")
    if fail_details:
        lines.append("")
        lines.append("## FAIL-прогоны")
        lines.append("")
        for fd in fail_details:
            reason = fd.get("fail_reason") or "unknown"
            lines.append(f"- `{fd['run_id']}`: {reason}")
    lines.append("")

    return "\n".join(lines) + "\n"


def _write_compare_stub(path: Path) -> None:
    path.write_text("# Compare\n\nno base\n", encoding="utf-8")


# ═══════════ главный API ═══════════


def run_batch(
    repo_root,
    runs_root,
    *,
    version: str,
    batch_type: str,
    pipeline_invoker: Invoker,
    eval_invoker: EvalInvoker,
    models: dict,
    decode: dict,
    b_scorer: str = "human",
    judge_prompt_rev: str = "n/a",
    date_utc: str | None = None,
    timeout_min: int = 30,
    retries_max: int = 1,
    targeted_pairs: list[str] | None = None,
    noise_trigger: list[str] | None = None,
    work_root=None,
) -> dict:
    """Запустить весь batch §4.10 двухпроходным пайплайном.

    Возвращает {'batch_dir': str, 'meta': meta, 'summary': summary_text}.
    """
    r_root = Path(repo_root) if isinstance(repo_root, str) else repo_root
    runs_root_p = Path(runs_root) if isinstance(runs_root, str) else runs_root

    # 1. Манифест + план
    rows = load_manifest(r_root / "testbed" / "manifest.md")
    planned: list[PlannedRun] = plan_batch(
        rows, batch_type, targeted_pairs=targeted_pairs
    )

    # 2. Каталог батча
    if date_utc is None:
        date_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    batch_dir = next_batch_dir(runs_root_p, version, date_utc)
    batch_dir.mkdir(parents=True, exist_ok=True)

    # 3. Meta
    meta = collect_meta(
        r_root,
        version=version,
        batch_type=batch_type,
        models=models,
        decode=decode,
        b_scorer=b_scorer,
        judge_prompt_rev=judge_prompt_rev,
        date_utc=date_utc,
        timeout_min=timeout_min,
        retries_max=retries_max,
    )

    wr_root = work_root
    if wr_root is None:
        wr_root = r_root / "work"
    wr_root = Path(wr_root) if isinstance(wr_root, str) else wr_root
    wr_root.mkdir(parents=True, exist_ok=True)

    # ──────────── ПРОХОД 1 ────────────
    pass1_runs: list[dict] = []
    for pr in planned:
        rec = run_one(
            r_root,
            wr_root,
            batch_dir,
            pair=pr.pair,
            direction=pr.direction,
            glossary=pr.glossary,
            repeat=pr.repeat,
            invoker=pipeline_invoker,
            timeout_min=timeout_min,
            retries_max=retries_max,
        )
        rec["_grade_path"] = ""
        rec["_verdict"] = ""

        if rec["status"] == "ok":
            run_id = rec["run_id"]
            run_dir = batch_dir / run_id
            if run_dir.is_dir():
                try:
                    fm = evaluate_run(
                        r_root, pr.pair,
                        direction=pr.direction,
                        glossary=pr.glossary,
                        repeat=pr.repeat,
                        run_dir=run_dir,
                        invoker=eval_invoker,
                        p_violations=rec.get("p_violations"),
                        batch_valid=True,
                    )
                    write_grade(run_dir, fm)
                    rec["_grade_path"] = str(run_dir / "grade.md")
                    rec["_verdict"] = fm.get("verdict", "")
                except Exception as exc:
                    import traceback; traceback.print_exc()
                    pass

        pass1_runs.append(rec)

    meta["runs"] = list(pass1_runs)

    # ──────────── ПРОХОД 2 (шум) ────────────
    has_pass2 = False
    if noise_trigger:
        extra_planned = plan_noise_repeats(planned, noise_trigger)
        if extra_planned:
            has_pass2 = True
            for pr in extra_planned:
                rec = run_one(
                    r_root,
                    wr_root,
                    batch_dir,
                    pair=pr.pair,
                    direction=pr.direction,
                    glossary=pr.glossary,
                    repeat=pr.repeat,
                    invoker=pipeline_invoker,
                    timeout_min=timeout_min,
                    retries_max=retries_max,
                )
                rec["_grade_path"] = ""
                rec["_verdict"] = ""

                if rec["status"] == "ok":
                    run_id = rec["run_id"]
                    run_dir = batch_dir / run_id
                    if run_dir.is_dir():
                        try:
                            fm = evaluate_run(
                                r_root, pr.pair,
                                direction=pr.direction,
                                glossary=pr.glossary,
                                repeat=pr.repeat,
                                run_dir=run_dir,
                                invoker=eval_invoker,
                                p_violations=rec.get("p_violations"),
                                batch_valid=True,
                            )
                            write_grade(run_dir, fm)
                            rec["_grade_path"] = str(run_dir / "grade.md")
                            rec["_verdict"] = fm.get("verdict", "")
                        except Exception:
                            pass

                meta["runs"].append(rec)

    # ──────────── batch_valid ────────────
    batch_invalid_reasons: list[str] = []
    batch_valid_flag = True

    if batch_type == "smoke":
        cov = smoke_coverage(rows)
        if not cov["complete"]:
            missing_names = [f"{p}/{d}" for p, d in cov["missing"]]
            batch_invalid_reasons.append(
                f"smoke покрытие неполное, пропущены: {', '.join(missing_names)}"
            )
            batch_valid_flag = False

        for rec in pass1_runs:
            if rec["status"] == "skipped":
                reason = f"пара {rec['pair']} {rec['direction']} {'gloss' if rec['glossary'] else 'nogloss'} пропущена (preflight)"
                if reason not in batch_invalid_reasons:
                    batch_invalid_reasons.append(reason)
                batch_valid_flag = False

    meta["batch_valid"] = batch_valid_flag
    meta["batch_invalid_reasons"] = batch_invalid_reasons

    # ──────────── batch.md ────────────
    actual_coverage: dict = {"complete": True, "missing": []}
    if batch_type == "smoke":
        cov = smoke_coverage(rows)
        all_not_skipped = all(r["status"] != "skipped" for r in pass1_runs)
        if not all_not_skipped:
            actual_coverage["complete"] = False
            existing = set()
            for r in pass1_runs:
                if r["status"] == "skipped":
                    continue
                existing.add((r["pair"], r["direction"]))
            expected_set = {(pr.pair, pr.direction) for pr in planned}
            missing_actual = expected_set - existing
            actual_coverage["missing"] = sorted(missing_actual)

    batch_md_content = _make_batch_md(
        batch_type, pass1_runs, actual_coverage, batch_invalid_reasons
    )
    (batch_dir / "batch.md").write_text(batch_md_content, encoding="utf-8")

    # ──────────── meta['date'] + write_meta ────────────
    meta["date"] = date_utc
    write_meta(batch_dir, meta)

    # ──────────── summary.md ────────────
    all_runs_for_summary = meta["runs"]
    summary_text = _make_summary_from_runs(all_runs_for_summary, has_pass2=has_pass2)
    (batch_dir / "summary.md").write_text(summary_text, encoding="utf-8")

    # ──────────── compare.md ────────────
    _write_compare_stub(batch_dir / "compare.md")

    return {
        "batch_dir": str(batch_dir),
        "meta": meta,
        "summary": summary_text,
    }
