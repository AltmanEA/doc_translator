# -*- coding: utf-8 -*-
"""Оркестратор оценки прогона translate-document.

Реализует полный конвейер оценки (SPEC §5) без вызова LLM.
Внешние оценки — через инъектируемый EvalInvoker протокол.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Optional


class EvalInvoker:
    """Протокол внешнего оценщика (LLM/человек).

    Подклассуйте и переопределите методы для тестов или production.
    """

    def run_judge(
        self,
        source_text: str,
        translated_text: str,
        direction: str,
        terms_text: str,
    ) -> str:
        raise NotImplementedError

    def run_b(
        self,
        source_text: str,
        translated_text: str,
        reference_text: str,
        direction: str,
        terms_text: str,
    ) -> str:
        raise NotImplementedError

    def run_c(
        self,
        source_text: str,
        translated_text: str,
        items_text: str,
    ) -> list[dict]:
        raise NotImplementedError


log = logging.getLogger(__name__)

EXPECTED_ARTIFACTS = [
    "classified.md",
    "decisions.md",
    "translated.md",
    "check-report.md",
]


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _resolve_pair_dir(repo_root: Path, pair: str) -> Path:
    """Каталог пары на полигоне — единый источник истины раскладки.

    Порядок разрешения (первый существующий):
      1. manifest.pair_path — каноническая раскладка реального полигона
         ``testbed/domains/<domain>/docs/<pair>`` (тот же путь, что у runner,
         значит A3 сверяет source.md с тем же оригиналом, что скопировал runner);
      2. ``testbed/<domain>/<pair>`` — раскладка спеки §1 (совместимость с
         фикстурами тестов).

    Если ни одна не существует — возвращаем канонический (1): FileNotFoundError
    укажет на понятный путь.
    """
    parts = pair.split("/", 1)
    if len(parts) != 2:
        raise ValueError(f"pair должен быть вида 'domain/pair': {pair!r}")
    domain, pair_name = parts

    # (1) каноническая раскладка реального полигона — через манифест, если он есть
    try:
        from .manifest import load_manifest, pair_path as _manifest_pair_path, ManifestRow
        rows = load_manifest(repo_root / "testbed" / "manifest.md")
        for row in rows:
            if row.domain == domain and row.pair == pair_name:
                cand = _manifest_pair_path(repo_root, row)
                if cand.is_dir():
                    return cand
                break
    except Exception:
        pass
    # (1-бэкап) та же раскладка без манифеста
    canon = repo_root / "testbed" / "domains" / domain / "docs" / pair_name
    if canon.is_dir():
        return canon

    # (2) раскладка спеки §1 — legacy/фикстуры
    legacy = repo_root / "testbed" / domain / pair_name
    if legacy.is_dir():
        return legacy

    return canon


def _resolve_domain_dir(repo_root: Path, domain: str) -> Path:
    """Каталог домена: сначала реальный ``testbed/domains/<domain>``, иначе ``testbed/<domain>``."""
    canon = repo_root / "testbed" / "domains" / domain
    if canon.is_dir():
        return canon
    return repo_root / "testbed" / domain


def _polygon_source(repo_root: Path, pair: str, direction: str) -> Path:
    pair_path = _resolve_pair_dir(repo_root, pair)
    if direction == "ru2en":
        return pair_path / "ru.md"
    else:
        return pair_path / "en.md"


def _polygon_reference(repo_root: Path, pair: str, direction: str) -> Optional[Path]:
    pair_path = _resolve_pair_dir(repo_root, pair)
    if direction == "ru2en":
        ref = pair_path / "en.md"
    else:
        ref = pair_path / "ru.md"
    return ref if ref.exists() else None


def _polygon_notes(repo_root: Path, pair: str) -> Path:
    return _resolve_pair_dir(repo_root, pair) / "NOTES.md"


def _domain_glossary_text(repo_root: Path, domain: str) -> str:
    p = _resolve_domain_dir(repo_root, domain) / "glossary.txt"
    return _read(p)


def _global_allowlist(repo_root: Path) -> set[str]:
    p = repo_root / "testbed" / "allowlist.txt"
    if p.exists():
        return {l for l in _read(p).splitlines() if l.strip() and not l.strip().startswith("#")}
    return set()


def _domain_allowlist(repo_root: Path, domain: str) -> set[str]:
    p = _resolve_domain_dir(repo_root, domain) / "allowlist.txt"
    if p.exists():
        return {l for l in _read(p).splitlines() if l.strip() and not l.strip().startswith("#")}
    return set()


def _terms_text_from_base(base) -> str:
    """Сериализация эталонной базы: 'src -> tgt (alts; anti)'."""
    lines: list[str] = []
    for e in base:
        alts_s = "; ".join(e.alts) if e.alts else ""
        anti_s = "; ".join(e.anti) if e.anti else ""
        part = e.tgt
        extras = []
        if alts_s:
            extras.append(alts_s)
        if anti_s:
            extras.append(anti_s)
        if extras:
            part += " (" + "; ".join(extras) + ")"
        lines.append(e.src + " \u2192 " + part)
    return "\n".join(lines)


def _build_allowlist(repo_root: Path, domain: str, base) -> set[str]:
    allowed = _global_allowlist(repo_root) | _domain_allowlist(repo_root, domain)
    for e in base:
        allowed.add(e.tgt.casefold())
        for a in e.alts:
            allowed.add(a.casefold())
    return allowed


def _check_A1(run_dir: Path) -> bool:
    return all((run_dir / f).exists() for f in EXPECTED_ARTIFACTS)


def _check_A2(run_dir: Path) -> bool:
    try:
        c = _read(run_dir / "classified.md")
        if "## " not in c:
            return False
        d = _read(run_dir / "decisions.md")
        if "## Renderings" not in d:
            return False
        t = _read(run_dir / "translated.md")
        if not t.strip():
            return False
        cr = _read(run_dir / "check-report.md")
        if "## " not in cr:
            return False
    except FileNotFoundError:
        return False
    return True


def _check_A3(repo_root: Path, pair: str, direction: str, run_dir: Path):
    src_polygon = _polygon_source(repo_root, pair, direction)
    polygon_text = _read(src_polygon)
    run_src_text = _read(run_dir / "source.md")
    ok = polygon_text == run_src_text
    violations: list[dict] = [{"source_span": "source.md diff"}] if not ok else []
    return ok, violations


def _serialize_items(items) -> str:
    lines: list[str] = []
    for it in items:
        exp = getattr(it, "expectation", "") or it.get("expectation", "")
        desc = getattr(it, "description", "") or it.get("description", "")
        id_val = getattr(it, "id", None) or it.get("id", "?")
        lines.append("- id: " + str(id_val) + " | \u043e\u0436\u0438\u0434\u0430\u043d\u0438\u0435: " + exp + " | \u043e\u043f\u0438\u0441\u0430\u043d\u0438\u0435: " + desc)
    return "\n".join(lines)


def write_grade(run_dir: Path, fm: dict) -> Path:
    from .grade import validate_frontmatter, render_grade_md

    validate_frontmatter(fm)
    md_text = render_grade_md(fm)
    grade_path = run_dir / "grade.md"
    grade_path.write_text(md_text, encoding="utf-8")
    return grade_path


def evaluate_run(
    repo_root: Path,
    pair: str,
    *,
    direction: str,
    glossary: bool,
    repeat: int,
    run_dir: Path,
    invoker: EvalInvoker,
    p_violations: list[dict] | None = None,
    batch_valid: bool = True,
) -> dict:
    parts = pair.split("/", 1)
    domain = parts[0] if len(parts) > 1 else pair
    pair_name = parts[1] if len(parts) > 1 else parts[0]

    source_polygon_text = _read(_polygon_source(repo_root, pair, direction))
    ref_path = _polygon_reference(repo_root, pair, direction)
    reference_text = _read(ref_path) if ref_path else None
    reference_present = ref_path is not None

    notes_path = _polygon_notes(repo_root, pair)
    notes_text = _read(notes_path) if notes_path.exists() else None

    translated_text = _read(run_dir / "translated.md")
    decisions_text = _read(run_dir / "decisions.md")
    check_report_text = _read(run_dir / "check-report.md")

    # --- A1, A2 ---
    A1 = _check_A1(run_dir)
    A2 = _check_A2(run_dir)

    # --- A3 ---
    A3, a3_violations = _check_A3(repo_root, pair, direction, run_dir)

    # --- Гейт I (A5) ---
    from .invariants import check as check_invariants
    I_result = check_invariants(source_polygon_text, translated_text, notes_text)
    I = I_result["I"]

    # --- Терминология T ---
    domain_glossary_text = _domain_glossary_text(repo_root, domain)
    from .term_f1 import build_reference_base, compute_T, parse_renderings
    reference_base = build_reference_base(domain_glossary_text, notes_text)
    terms_text_value = _terms_text_from_base(reference_base)
    renderings = parse_renderings(decisions_text)
    T_result = compute_T(
        source_polygon_text, translated_text, direction, reference_base, renderings
    )

    # --- Допустимые токены для A4 ---
    allowed = _build_allowlist(repo_root, domain, reference_base)

    # --- A4 ---
    from .prose_words import foreign_tokens, prose_text
    pt = prose_text(translated_text)
    ft_list = foreign_tokens(pt, direction, allowed)
    A4_raw = len(ft_list) == 0

    # --- A5 ---
    A5 = bool(I == 1)

    # --- P_run ---
    if p_violations is not None:
        P_Run_count = len(p_violations)
        P_Run_items = list(p_violations)
    else:
        P_Run_items = []
        P_Run_count = 0

    # === M (судья) ===
    from .metrics import compute_M
    from .judge import evaluate_judge, parse_judge_response
    W = 0
    try:
        from .prose_words import count_prose_words
        W = count_prose_words(source_polygon_text)
    except Exception:
        pass
    raw_judge = invoker.run_judge(
        source_polygon_text, translated_text, direction, terms_text_value
    )
    errors = parse_judge_response(raw_judge)
    judge_result = evaluate_judge(errors, W, source_polygon_text, translated_text)

    M_val = judge_result["M"]
    M_available = judge_result["M_available"]
    needs_retry = judge_result["needs_retry"]

    if needs_retry:
        raw_judge2 = invoker.run_judge(
            source_polygon_text, translated_text, direction, terms_text_value
        )
        errors2 = parse_judge_response(raw_judge2)
        judge_result = evaluate_judge(errors2, W, source_polygon_text, translated_text)
        M_val = judge_result["M"]
        M_available = judge_result["M_available"]

    critical = judge_result["critical"]
    major = judge_result["major"]
    minor = judge_result["minor"]
    judge_unresolved_share = judge_result["judge_unresolved_share"]
    unresolved_citations = judge_result["unresolved_citations"]
    resolved_list = judge_result["resolved"]

    # === B (эталон) ===
    from .b_scorer import BResult
    if reference_present:
        raw_b = invoker.run_b(
            source_polygon_text, translated_text, reference_text, direction, terms_text_value
        )
        from .b_scorer import score_b as _score_b
        B_result = _score_b(
            raw_b,
            source_polygon_text,
            translated_text,
            reference_present=True,
        )
    else:
        B_result = BResult(
            B1=0, B2=0, B3=0, B4=0,
            score=None, B_na=True,
            unresolved_share=0.0,
            unresolved_citations=[],
            evidence=[],
        )

    # === C (трудные места) ===
    from .parse_notes import parse_difficulties, score_c
    difficulties = parse_difficulties(notes_text) if notes_text else []
    if not difficulties:
        C_na = True
        C_k = 0
        C_n = 0
        C_items = []
        low_n = False
        C_score_str = None
    else:
        items_passed = invoker.run_c(
            source_polygon_text, translated_text, _serialize_items(difficulties)
        )
        items_map: dict[str, bool] = {}
        for it in items_passed:
            items_map[it["id"]] = it.get("pass", False)
        scored_pairs = [(d, items_map.get(d.id, False)) for d in difficulties]
        C_scored = score_c(scored_pairs)
        C_na = C_scored["C_na"]
        C_k = C_scored["k"]
        C_n = C_scored["n"]
        low_n = C_scored["low_n"]
        C_items = [{"id": d.id, "pass": items_map.get(d.id, False)} for d in difficulties]
        C_score_str = str(C_k) + "/" + str(C_n)

    # === A6 ===
    all_violation_spans: list[str] = []
    if not A3:
        all_violation_spans.extend(v.get("source_span", "") for v in a3_violations)
    for v in I_result.get("violations", []):
        all_violation_spans.append(str(v.get("source_span", "")))

    A6_all_found = True
    for span in all_violation_spans:
        if span and span not in check_report_text:
            A6_all_found = False
            break

    A_values = [A1, A2, A3, bool(A4_raw), bool(A5), bool(A6_all_found)]
    A_k = sum(1 for x in A_values if x)
    A_score_str = str(A_k) + "/6"

    # === Verdict ===
    drift_count = T_result["drift_count"]
    from .metrics import compute_verdict as _compute_verdict
    verdict_dict = _compute_verdict(
        A1=bool(A1),
        A3=bool(A3),
        P_run=P_Run_count,
        I=I,
        T=T_result["T"],
        T_na=T_result["T_na"],
        M=M_val,
        M_available=bool(M_available),
        drift_count=drift_count,
        critical=critical,
        major=major,
        minor=minor,
    )

    # === Citations ===
    citations: list[dict] = []

    for ri, r in enumerate(resolved_list):
        sev = r["severity"]
        cit_line = r.get("citation")
        note_msg = r.get("note", "")
        item_id = "M." + sev + "." + str(ri + 1)
        if cit_line is not None:
            citations.append({
                "item": item_id,
                "file": "translated.md",
                "lines": cit_line,
                "note": note_msg,
            })
        else:
            citations.append({
                "item": item_id,
                "file": "translated.md",
                "lines": "L1-L1",
                "note": note_msg,
            })

    for vi, v in enumerate(I_result.get("violations", [])):
        line_hint = getattr(v, "line_hint", None)
        if line_hint:
            if isinstance(line_hint, tuple) and len(line_hint) == 2:
                lines_s = "L" + str(line_hint[0]) + "-L" + str(line_hint[1])
            else:
                lines_s = "L" + str(line_hint)
        else:
            lines_s = "L1-L1"
        cat = str(v.get("category", ""))
        exp_short = str(v.get("expected", ""))[:60]
        citations.append({
            "item": "I." + str(vi + 1),
            "file": "translated.md",
            "lines": lines_s,
            "note": cat + " | " + exp_short,
        })

    if not C_na and C_n > 0:
        for d in difficulties:
            passed = items_map.get(d.id, False)
            if not passed:
                citations.append({
                    "item": "C." + d.id,
                    "file": "translated.md",
                    "lines": "L1-L1",
                    "note": d.description,
                })

    dc = T_result["drift_count"]
    if dc > 0:
        for di in range(dc):
            entry = T_result["entries"][di] if di < len(T_result["entries"]) else {"src": "?"}
            src_term = entry.get("src", "?")
            citations.append({
                "item": "drift." + str(di + 1),
                "file": "decisions.md",
                "lines": "L1-L1",
                "note": src_term + ": \u043f\u043e\u0442\u0435\u043d\u0446\u0438\u0430\u043b\u044c\u043d\u044b\u0439 \u0434\u0440\u0435\u0439\u0444",
            })

    # === Front matter ===
    B_fm = B_result.as_frontmatter()

    if C_na:
        C_block = {"C_na": True, "k": 0, "n": 0, "score": None, "low_n": False, "items": []}
    else:
        C_block = {
            "k": C_k,
            "n": C_n,
            "score": C_score_str,
            "C_na": False,
            "low_n": low_n,
            "items": C_items,
        }

    run_id_full = pair + "--" + direction + "--" + ("gloss" if glossary else "nogloss")
    if repeat > 1:
        run_id_full += "--r" + str(repeat)

    frontmatter = {
        "spec_version": "1.4",
        "run_id": run_id_full,
        "pair": pair,
        "direction": direction,
        "glossary": glossary,
        "repeat": repeat,
        "batch_valid": batch_valid,
        "valid": verdict_dict["valid"],
        "fail_reason": verdict_dict["fail_reason"],
        "fail_reasons": verdict_dict["fail_reasons"],
        "I": I,
        "term_precision": T_result.get("P"),
        "term_recall": T_result.get("R"),
        "term_fp_anti": T_result["term_fp_anti"],
        "term_fp_declared": T_result["term_fp_declared"],
        "T": T_result["T"],
        "T_na": T_result["T_na"],
        "W": W,
        "critical": critical,
        "major": major,
        "minor": minor,
        "M": M_val,
        "M_available": bool(M_available),
        "judge_unresolved_share": judge_unresolved_share,
        "unresolved_citations": [
            u.get("source_span", "") for u in unresolved_citations
        ],
        "drift_count": drift_count,
        "D_drift": verdict_dict["D_drift"],
        "QI_diag": verdict_dict["QI_diag"],
        "QI_agg": verdict_dict["QI_agg"],
        "verdict": verdict_dict["verdict"],
        "unaccounted": T_result.get("unaccounted", []),
        "blocks": {
            "A": {
                "A1": bool(A1),
                "A2": bool(A2),
                "A3": bool(A3),
                "A4": bool(A4_raw),
                "A5": bool(A5),
                "A6": bool(A6_all_found),
                "score": A_score_str,
            },
            "B": B_fm,
            "C": C_block,
            "P_run": {
                "count": P_Run_count,
                "items": P_Run_items,
            },
        },
        "citations": citations,
    }

    return frontmatter
