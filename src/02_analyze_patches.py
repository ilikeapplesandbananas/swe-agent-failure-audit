"""Empirical diff/AST, statistical, and simulation audit of 6,000 SWE-bench Verified trajectories."""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold

ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "data" / "raw"
PROC_DIR = ROOT_DIR / "data" / "processed"
RES_DIR = ROOT_DIR / "results"
TABLES_DIR = RES_DIR / "tables"

CODEX_RUN_ID = "20260219_mini-v2.0.0_gpt-5-2-codex"

TEST_FILE_RE = re.compile(r"(^|/)tests?(/|_)|_test\.py$|test_[^/]*\.py$", re.IGNORECASE)
HUNK_HEADER_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
STRING_RE = re.compile(r"""('([^'\\]|\\.)*'|"([^"\\]|\\.)*")""")
COMMENT_LINE_RE = re.compile(r"^\s*#")
IMPORT_RE = re.compile(r"^\s*(?:from\s+\S+\s+import\s+|import\s+\S+)")
DEF_CLASS_RE = re.compile(r"^\s*(?:async\s+def|def|class)\s+\w+")
TRY_EXCEPT_RE = re.compile(r"^\s*(?:try\s*:|except\b)")
BROAD_EXCEPT_RE = re.compile(r"^\s*except(?:\s*:|\s+(?:Exception|BaseException)\b)")
TYPE_GUARD_RE = re.compile(r"\b(?:isinstance|hasattr|getattr|type)\s*\(")
BRANCH_KW_RE = re.compile(r"\b(?:if|elif|for|while|except|and|or)\b")

DIFFICULTY_ORDER = {
    "<15 min fix": 0,
    "15 min - 1 hour": 1,
    "1-4 hours": 2,
    ">4 hours": 3,
}

DIFFICULTY_SHORT = {
    "<15 min fix": "<15m",
    "15 min - 1 hour": "15m-1h",
    "1-4 hours": "1-4h",
    ">4 hours": ">4h",
}

TAXONOMY_CATEGORIES = [
    "empty_no_patch",
    "missing_report_or_apply_fail",
    "localization_miss",
    "regression_induced",
    "partial_loc_spillover",
    "targeted_synthesis_failure",
]

RNG = np.random.default_rng(20260217)


def is_test_file(path: str) -> bool:
    return bool(TEST_FILE_RE.search(path))


def strip_inline_code_noise(line: str) -> str:
    """Remove string literals and trailing comments so branch counting targets code syntax."""
    no_str = STRING_RE.sub(" ", line)
    if "#" in no_str:
        no_str = no_str.split("#", 1)[0]
    return no_str


def parse_unified_diff(diff_text: str) -> dict[str, Any]:
    """Parse a unified git diff into file sets, line churn, hunks, and code-level signals."""
    if not diff_text or not diff_text.strip():
        return {
            "files_all": set(),
            "prod_files": set(),
            "test_files": set(),
            "lines_added": 0,
            "lines_deleted": 0,
            "total_churn": 0,
            "prod_lines_added": 0,
            "prod_lines_deleted": 0,
            "prod_churn": 0,
            "hunk_count": 0,
            "prod_hunk_count": 0,
            "prod_hunk_ranges": {},
            "added_branch_tokens": 0,
            "added_try_except": 0,
            "added_broad_except": 0,
            "added_type_guards": 0,
            "added_imports": 0,
            "added_comments_docstrings": 0,
            "added_functions_classes": 0,
        }

    files_all: set[str] = set()
    prod_files: set[str] = set()
    test_files: set[str] = set()
    prod_hunk_ranges: dict[str, list[tuple[int, int]]] = {}

    lines_added = 0
    lines_deleted = 0
    prod_lines_added = 0
    prod_lines_deleted = 0
    hunk_count = 0
    prod_hunk_count = 0

    added_branch_tokens = 0
    added_try_except = 0
    added_broad_except = 0
    added_type_guards = 0
    added_imports = 0
    added_comments_docstrings = 0
    added_functions_classes = 0

    current_file: str | None = None
    current_is_test = False
    in_hunk = False
    in_docstring = False

    for raw_line in diff_text.splitlines():
        if raw_line.startswith("diff --git "):
            in_hunk = False
            in_docstring = False
            parts = raw_line.split()
            candidate = None
            if len(parts) >= 4:
                b_part = parts[-1]
                if b_part.startswith("b/"):
                    candidate = b_part[2:]
                elif parts[2].startswith("a/"):
                    candidate = parts[2][2:]
            current_file = candidate
            if current_file and current_file != "/dev/null":
                files_all.add(current_file)
                current_is_test = is_test_file(current_file)
                if current_is_test:
                    test_files.add(current_file)
                else:
                    prod_files.add(current_file)
                    prod_hunk_ranges.setdefault(current_file, [])
            continue

        if raw_line.startswith("+++ "):
            target = raw_line[4:].strip()
            if target != "/dev/null":
                if target.startswith("b/"):
                    target = target[2:]
                current_file = target
                files_all.add(current_file)
                current_is_test = is_test_file(current_file)
                if current_is_test:
                    prod_files.discard(current_file)
                    test_files.add(current_file)
                else:
                    test_files.discard(current_file)
                    prod_files.add(current_file)
                    prod_hunk_ranges.setdefault(current_file, [])
            continue

        if (
            raw_line.startswith("--- ")
            or raw_line.startswith("index ")
            or raw_line.startswith("new file")
            or raw_line.startswith("deleted file")
        ):
            continue

        m_hunk = HUNK_HEADER_RE.match(raw_line)
        if m_hunk:
            in_hunk = True
            in_docstring = False
            hunk_count += 1
            old_start = int(m_hunk.group(1))
            old_len = int(m_hunk.group(2)) if m_hunk.group(2) is not None else 1
            if current_file and not current_is_test:
                prod_hunk_count += 1
                end_line = old_start + max(old_len, 1) - 1
                prod_hunk_ranges.setdefault(current_file, []).append((old_start, end_line))
            continue

        if not in_hunk:
            continue

        if raw_line.startswith("+") and not raw_line.startswith("+++"):
            lines_added += 1
            if not current_is_test and current_file is not None:
                prod_lines_added += 1
                code = raw_line[1:]
                stripped = code.strip()
                if not stripped:
                    continue
                if not current_file.endswith(".py"):
                    continue
                if stripped.startswith('"""') or stripped.startswith("'''"):
                    added_comments_docstrings += 1
                    delim = stripped[:3]
                    if stripped.count(delim) == 1:
                        in_docstring = not in_docstring
                    continue
                if in_docstring:
                    added_comments_docstrings += 1
                    if '"""' in stripped or "'''" in stripped:
                        in_docstring = False
                    continue
                if COMMENT_LINE_RE.match(code):
                    added_comments_docstrings += 1
                    continue

                if IMPORT_RE.match(code):
                    added_imports += 1
                if DEF_CLASS_RE.match(code):
                    added_functions_classes += 1
                if TRY_EXCEPT_RE.match(code):
                    added_try_except += 1
                if BROAD_EXCEPT_RE.match(code):
                    added_broad_except += 1
                clean_code = strip_inline_code_noise(code)
                added_type_guards += len(TYPE_GUARD_RE.findall(clean_code))
                added_branch_tokens += len(BRANCH_KW_RE.findall(clean_code))

        elif raw_line.startswith("-") and not raw_line.startswith("---"):
            lines_deleted += 1
            if not current_is_test and current_file is not None:
                prod_lines_deleted += 1

    return {
        "files_all": files_all,
        "prod_files": prod_files,
        "test_files": test_files,
        "lines_added": lines_added,
        "lines_deleted": lines_deleted,
        "total_churn": lines_added + lines_deleted,
        "prod_lines_added": prod_lines_added,
        "prod_lines_deleted": prod_lines_deleted,
        "prod_churn": prod_lines_added + prod_lines_deleted,
        "hunk_count": hunk_count,
        "prod_hunk_count": prod_hunk_count,
        "prod_hunk_ranges": prod_hunk_ranges,
        "added_branch_tokens": added_branch_tokens,
        "added_try_except": added_try_except,
        "added_broad_except": added_broad_except,
        "added_type_guards": added_type_guards,
        "added_imports": added_imports,
        "added_comments_docstrings": added_comments_docstrings,
        "added_functions_classes": added_functions_classes,
    }


def compute_hunk_proximity_overlap(
    agent_ranges: dict[str, list[tuple[int, int]]],
    gold_ranges: dict[str, list[tuple[int, int]]],
    pad: int = 15,
) -> bool:
    """Return True if any agent production hunk lies within +/- pad lines of a gold hunk."""
    shared = set(agent_ranges.keys()) & set(gold_ranges.keys())
    for fpath in shared:
        for a_s, a_e in agent_ranges[fpath]:
            for g_s, g_e in gold_ranges[fpath]:
                if (a_s - pad) <= g_e and (a_e + pad) >= g_s:
                    return True
    return False


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float, float]:
    """Return (proportion, ci_low, ci_high) using Wilson score interval."""
    if n == 0:
        return (0.0, 0.0, 0.0)
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return (p, max(0.0, center - half), min(1.0, center + half))


def cliffs_delta(x: np.ndarray, y: np.ndarray) -> float:
    """Compute Cliff's delta effect size P(x > y) - P(x < y)."""
    if len(x) == 0 or len(y) == 0:
        return 0.0
    u_stat, _ = stats.mannwhitneyu(x, y, alternative="two-sided")
    return float((2.0 * u_stat) / (len(x) * len(y)) - 1.0)


def bootstrap_median_ci(arr: np.ndarray, n_boot: int = 10000) -> tuple[float, float, float]:
    """Return (median, ci_low, ci_high) via vectorized percentile bootstrap."""
    if len(arr) == 0:
        return (0.0, 0.0, 0.0)
    med = float(np.median(arr))
    n = len(arr)
    medians = np.empty(n_boot, dtype=float)
    chunk = 1000
    for start in range(0, n_boot, chunk):
        sz = min(chunk, n_boot - start)
        idx = RNG.integers(0, n, size=(sz, n))
        medians[start : start + sz] = np.median(arr[idx], axis=1)
    lo, hi = np.percentile(medians, [2.5, 97.5])
    return (med, float(lo), float(hi))


def benjamini_hochberg(p_values: list[float]) -> list[float]:
    """Compute Benjamini-Hochberg FDR-adjusted q-values preserving input order."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(p_values), key=lambda t: t[1])
    q_sorted = [0.0] * m
    prev = 1.0
    for rank_rev in range(m - 1, -1, -1):
        orig_idx, p = indexed[rank_rev]
        rank = rank_rev + 1
        val = min(prev, (p * m) / rank)
        q_sorted[orig_idx] = min(1.0, val)
        prev = q_sorted[orig_idx]
    return q_sorted


def cohen_kappa(y1: np.ndarray, y2: np.ndarray) -> float:
    """Compute Cohen's kappa between two binary arrays."""
    n = len(y1)
    if n == 0:
        return 0.0
    p_o = float(np.mean(y1 == y2))
    p1 = float(np.mean(y1))
    p2 = float(np.mean(y2))
    p_e = p1 * p2 + (1.0 - p1) * (1.0 - p2)
    if abs(1.0 - p_e) < 1e-12:
        return 1.0
    return (p_o - p_e) / (1.0 - p_e)


def fit_logistic_with_wald_and_cv(
    df_sub: pd.DataFrame,
    target_col: str,
    numeric_cols: list[str],
    cat_cols: list[str],
) -> dict[str, Any]:
    """Fit logistic regression with standardized predictors, fixed effects, 5-fold CV AUC, and Wald CIs."""
    y = df_sub[target_col].astype(int).to_numpy()
    num_df = df_sub[numeric_cols].copy()
    for c in numeric_cols:
        m = float(num_df[c].mean())
        s = float(num_df[c].std(ddof=0))
        num_df[c] = (num_df[c] - m) / (s if s > 1e-9 else 1.0)

    dummies = pd.get_dummies(df_sub[cat_cols], drop_first=True, dtype=float)
    X_df = pd.concat([num_df, dummies], axis=1)
    feat_names = list(X_df.columns)
    X = X_df.to_numpy(dtype=float)

    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    oof_preds = np.zeros(len(y), dtype=float)
    for tr_idx, va_idx in skf.split(X, y):
        clf_cv = LogisticRegression(C=10.0, max_iter=2000, solver="lbfgs")
        clf_cv.fit(X[tr_idx], y[tr_idx])
        oof_preds[va_idx] = clf_cv.predict_proba(X[va_idx])[:, 1]
    cv_auc = float(roc_auc_score(y, oof_preds))

    clf = LogisticRegression(C=100.0, max_iter=3000, solver="lbfgs")
    clf.fit(X, y)
    probs = clf.predict_proba(X)[:, 1]
    full_auc = float(roc_auc_score(y, probs))

    X_des = np.column_stack([np.ones(len(X)), X])
    w = np.clip(probs * (1.0 - probs), 1e-9, None)
    XtW = X_des.T * w
    hessian = XtW @ X_des + np.eye(X_des.shape[1]) * 1e-4
    cov = np.linalg.inv(hessian)
    se = np.sqrt(np.diag(cov))

    coefs = np.concatenate([[float(clf.intercept_[0])], clf.coef_[0]])
    rows = []
    for idx, fname in enumerate(["intercept"] + feat_names):
        if fname == "intercept" or fname not in numeric_cols:
            continue
        b = float(coefs[idx])
        s_e = float(se[idx])
        z = b / s_e if s_e > 0 else 0.0
        p_val = float(2.0 * (1.0 - stats.norm.cdf(abs(z))))
        rows.append(
            {
                "feature": fname,
                "beta": b,
                "se": s_e,
                "odds_ratio": float(math.exp(b)),
                "or_ci_low": float(math.exp(b - 1.959964 * s_e)),
                "or_ci_high": float(math.exp(b + 1.959964 * s_e)),
                "z": z,
                "p_value": p_val,
            }
        )

    qs = benjamini_hochberg([r["p_value"] for r in rows])
    for r, q in zip(rows, qs):
        r["q_value"] = q

    return {
        "n_obs": int(len(y)),
        "n_positive": int(y.sum()),
        "positive_rate": float(y.mean()),
        "cv_roc_auc": cv_auc,
        "full_roc_auc": full_auc,
        "predictors": rows,
    }


def classify_failure(row: dict[str, Any]) -> str:
    """Strictly mutually exclusive 6-category failure classifier for unresolved instances."""
    if (
        row["patch_http_status"] != 200
        or row["patch_is_none"]
        or not row["patch_exists"]
        or row["agent_total_churn"] == 0
    ):
        return "empty_no_patch"
    if not row["patch_successfully_applied"]:
        return "missing_report_or_apply_fail"
    if row["file_tp"] == 0:
        return "localization_miss"
    if row["p2p_fail_count"] > 0:
        return "regression_induced"
    if row["file_jaccard"] < 1.0:
        return "partial_loc_spillover"
    return "targeted_synthesis_failure"


def main() -> None:
    PROC_DIR.mkdir(parents=True, exist_ok=True)
    RES_DIR.mkdir(parents=True, exist_ok=True)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)

    gold_list = json.loads((RAW_DIR / "swebench_verified_gold.json").read_text(encoding="utf-8"))
    models_meta = json.loads((RAW_DIR / "models_metadata.json").read_text(encoding="utf-8"))

    gold_parsed: dict[str, dict[str, Any]] = {}
    for g in gold_list:
        iid = g["instance_id"]
        parsed = parse_unified_diff(g.get("patch") or "")
        f2p_raw = g.get("FAIL_TO_PASS")
        p2p_raw = g.get("PASS_TO_PASS")
        f2p_list = json.loads(f2p_raw) if isinstance(f2p_raw, str) else (f2p_raw or [])
        p2p_list = json.loads(p2p_raw) if isinstance(p2p_raw, str) else (p2p_raw or [])
        gold_parsed[iid] = {
            "repo": g["repo"],
            "difficulty": g["difficulty"],
            "difficulty_ord": DIFFICULTY_ORDER.get(g["difficulty"], -1),
            "difficulty_short": DIFFICULTY_SHORT.get(g["difficulty"], g["difficulty"]),
            "problem_len_chars": len(g.get("problem_statement") or ""),
            "problem_len_words": len((g.get("problem_statement") or "").split()),
            "gold_f2p_count": len(f2p_list),
            "gold_p2p_count": len(p2p_list),
            "parsed": parsed,
            "raw_patch": g.get("patch") or "",
        }

    rows: list[dict[str, Any]] = []
    patch_lookup: dict[tuple[str, str], str] = {}

    # Upstream telemetry audit counters
    wrapped_reports = 0
    flat_reports = 0
    missing_reports = 0
    evaluated_apply_failures = 0
    haiku_det_vs_rep_diff = 0
    sonnet_r404_instances: list[str] = []

    for run_id, m_entry in models_meta.items():
        spec = m_entry["spec"]
        details = m_entry["per_instance_details"]
        has_auth_telemetry = run_id != CODEX_RUN_ID
        jsonl_path = RAW_DIR / "patches_and_reports" / f"{run_id}.jsonl"
        records = [json.loads(line) for line in jsonl_path.read_text(encoding="utf-8").splitlines()]
        assert len(records) == 500, f"{run_id}: expected 500 records"

        for rec in records:
            iid = rec["instance_id"]
            g_info = gold_parsed[iid]
            gp = g_info["parsed"]
            det = details[iid]

            patch_text = rec.get("patch_diff") or ""
            patch_lookup[(run_id, iid)] = patch_text
            ap = parse_unified_diff(patch_text)

            rep = rec.get("report")
            if isinstance(rep, dict):
                if iid in rep and isinstance(rep[iid], dict):
                    rep_inner = rep[iid]
                    wrapped_reports += 1
                else:
                    rep_inner = rep
                    flat_reports += 1
            else:
                rep_inner = {}
                missing_reports += 1
                if "sonnet" in run_id:
                    sonnet_r404_instances.append(iid)

            resolved = (
                bool(rep_inner["resolved"])
                if ("resolved" in rep_inner)
                else bool(det["resolved"])
            )
            if "haiku" in run_id and "resolved" in rep_inner and bool(rep_inner["resolved"]) != bool(det["resolved"]):
                haiku_det_vs_rep_diff += 1

            patch_is_none = bool(rep_inner.get("patch_is_None", rec["patch_http_status"] != 200))
            patch_exists = bool(rep_inner.get("patch_exists", rec["patch_http_status"] == 200 and len(patch_text.strip()) > 0))
            patch_applied = bool(rep_inner.get("patch_successfully_applied", False))
            if rec["report_http_status"] == 200 and patch_exists and not patch_is_none and not patch_applied:
                evaluated_apply_failures += 1

            tests_status = rep_inner.get("tests_status", {}) if isinstance(rep_inner, dict) else {}
            f2p_stat = tests_status.get("FAIL_TO_PASS", {})
            p2p_stat = tests_status.get("PASS_TO_PASS", {})

            f2p_pass = len(f2p_stat.get("success", []))
            f2p_fail = len(f2p_stat.get("failure", []))
            p2p_pass = len(p2p_stat.get("success", []))
            p2p_fail = len(p2p_stat.get("failure", []))

            a_prod = ap["prod_files"]
            g_prod = gp["prod_files"]
            tp = len(a_prod & g_prod)
            union_cnt = len(a_prod | g_prod)
            prec = tp / len(a_prod) if len(a_prod) > 0 else 0.0
            rec_loc = tp / len(g_prod) if len(g_prod) > 0 else 0.0
            jacc = tp / union_cnt if union_cnt > 0 else 0.0

            hunk_prox = compute_hunk_proximity_overlap(ap["prod_hunk_ranges"], gp["prod_hunk_ranges"], pad=15)

            extra_test_files = ap["test_files"] - gp["test_files"]
            test_file_leakage = len(extra_test_files) > 0

            gold_prod_churn = gp["prod_churn"]
            agent_prod_churn = ap["prod_churn"]
            churn_ratio = (agent_prod_churn / gold_prod_churn) if gold_prod_churn > 0 else np.nan
            total_churn_ratio = (ap["total_churn"] / gp["total_churn"]) if gp["total_churn"] > 0 else np.nan

            zero_file_overlap_resolved = resolved and (tp == 0)
            scope_spillover = resolved and (len(a_prod) > 0) and (prec < 1.0)
            extreme_bloat = resolved and (not math.isnan(churn_ratio)) and (churn_ratio >= 3.0) and (agent_prod_churn >= 15)
            defensive_excess = resolved and (
                (ap["added_try_except"] > gp["added_try_except"])
                or (ap["added_type_guards"] > gp["added_type_guards"])
            )
            any_struct_div = resolved and (
                zero_file_overlap_resolved or scope_spillover or extreme_bloat or test_file_leakage
            )

            row_dict: dict[str, Any] = {
                "run_id": run_id,
                "model_name": spec["display_name"],
                "model_short": spec["short_name"],
                "org": spec["org"],
                "license_tier": spec["license_tier"],
                "has_authentic_per_instance_telemetry": has_auth_telemetry,
                "instance_id": iid,
                "repo": g_info["repo"],
                "difficulty": g_info["difficulty"],
                "difficulty_ord": g_info["difficulty_ord"],
                "difficulty_short": g_info["difficulty_short"],
                "problem_len_chars": g_info["problem_len_chars"],
                "problem_len_words": g_info["problem_len_words"],
                "gold_f2p_count": g_info["gold_f2p_count"],
                "gold_p2p_count": g_info["gold_p2p_count"],
                "resolved": resolved,
                "cost": float(det["cost"]) if has_auth_telemetry else np.nan,
                "api_calls": float(det["api_calls"]) if has_auth_telemetry else np.nan,
                "patch_http_status": int(rec["patch_http_status"]),
                "report_http_status": int(rec["report_http_status"]),
                "patch_is_none": patch_is_none,
                "patch_exists": patch_exists,
                "patch_successfully_applied": patch_applied,
                "f2p_pass_count": f2p_pass,
                "f2p_fail_count": f2p_fail,
                "p2p_pass_count": p2p_pass,
                "p2p_fail_count": p2p_fail,
                "gold_n_files_all": len(gp["files_all"]),
                "gold_n_prod_files": len(g_prod),
                "gold_multi_file": int(len(g_prod) > 1),
                "gold_lines_added": gp["lines_added"],
                "gold_lines_deleted": gp["lines_deleted"],
                "gold_total_churn": gp["total_churn"],
                "gold_prod_lines_added": gp["prod_lines_added"],
                "gold_prod_lines_deleted": gp["prod_lines_deleted"],
                "gold_prod_churn": gold_prod_churn,
                "gold_prod_hunk_count": gp["prod_hunk_count"],
                "gold_added_branch_tokens": gp["added_branch_tokens"],
                "gold_added_try_except": gp["added_try_except"],
                "gold_added_broad_except": gp["added_broad_except"],
                "gold_added_type_guards": gp["added_type_guards"],
                "gold_added_imports": gp["added_imports"],
                "gold_added_comments_docstrings": gp["added_comments_docstrings"],
                "gold_added_functions_classes": gp["added_functions_classes"],
                "agent_n_files_all": len(ap["files_all"]),
                "agent_n_prod_files": len(a_prod),
                "agent_n_test_files": len(ap["test_files"]),
                "agent_lines_added": ap["lines_added"],
                "agent_lines_deleted": ap["lines_deleted"],
                "agent_total_churn": ap["total_churn"],
                "agent_prod_lines_added": ap["prod_lines_added"],
                "agent_prod_lines_deleted": ap["prod_lines_deleted"],
                "agent_prod_churn": agent_prod_churn,
                "agent_prod_hunk_count": ap["prod_hunk_count"],
                "agent_added_branch_tokens": ap["added_branch_tokens"],
                "agent_added_try_except": ap["added_try_except"],
                "agent_added_broad_except": ap["added_broad_except"],
                "agent_added_type_guards": ap["added_type_guards"],
                "agent_added_imports": ap["added_imports"],
                "agent_added_comments_docstrings": ap["added_comments_docstrings"],
                "agent_added_functions_classes": ap["added_functions_classes"],
                "file_tp": tp,
                "file_precision": prec,
                "file_recall": rec_loc,
                "file_jaccard": jacc,
                "hunk_proximity_overlap": hunk_prox,
                "test_file_leakage": test_file_leakage,
                "churn_ratio": churn_ratio,
                "total_churn_ratio": total_churn_ratio,
                "zero_file_overlap_resolved": zero_file_overlap_resolved,
                "scope_spillover": scope_spillover,
                "extreme_bloat": extreme_bloat,
                "defensive_excess": defensive_excess,
                "any_structural_divergence": any_struct_div,
            }
            row_dict["failure_category"] = "resolved" if resolved else classify_failure(row_dict)
            rows.append(row_dict)

    df = pd.DataFrame(rows)
    assert len(df) == 6000, f"Expected 6000 rows, got {len(df)}"
    df.to_csv(PROC_DIR / "full_audit_dataset.csv", index=False)
    print(f"[SAVE] Wrote 6,000 rows to {PROC_DIR / 'full_audit_dataset.csv'}")

    unres_df = df[~df["resolved"]].copy()
    assert set(unres_df["failure_category"].unique()).issubset(set(TAXONOMY_CATEGORIES))
    assert (unres_df["failure_category"] == "resolved").sum() == 0

    df_tel = df[df["has_authentic_per_instance_telemetry"]].copy()
    assert len(df_tel) == 5500, f"Expected 5500 authentic telemetry rows, got {len(df_tel)}"

    # =========================================================================
    # TABLE 1: Model Leaderboard, Cost, Efficiency & Structural Metrics
    # =========================================================================
    t1_rows = []
    for run_id, m_entry in models_meta.items():
        sub = df[df["run_id"] == run_id]
        res_sub = sub[sub["resolved"]]
        unr_sub = sub[~sub["resolved"]]
        n_tot = len(sub)
        n_res = int(sub["resolved"].sum())
        p_res, ci_lo, ci_hi = wilson_ci(n_res, n_tot)
        has_auth = run_id != CODEX_RUN_ID

        if has_auth:
            tot_cost = float(sub["cost"].sum())
            mean_cost = float(sub["cost"].mean())
            med_cost = round(float(sub["cost"].median()), 4)
            cost_unres = float(unr_sub["cost"].sum())
            spend_on_fail_pct = round((cost_unres / tot_cost * 100.0) if tot_cost > 0 else 0.0, 2)
            mean_calls = round(float(sub["api_calls"].mean()), 2)
            med_calls_res = round(float(res_sub["api_calls"].median()), 1)
            med_calls_unr = round(float(unr_sub["api_calls"].median()), 1)
        else:
            # Use authentic aggregate metadata.yaml telemetry for GPT-5.2 Codex
            yaml_info = m_entry["metadata_yaml"]["info"]
            tot_cost = float(yaml_info["cost"])
            mean_cost = float(yaml_info["instance_cost"])
            med_cost = None
            spend_on_fail_pct = None
            mean_calls = round(float(yaml_info["instance_calls"]), 2)
            med_calls_res = None
            med_calls_unr = None

        cost_per_res = (tot_cost / n_res) if n_res > 0 else np.nan

        t1_rows.append(
            {
                "run_id": run_id,
                "model_name": m_entry["spec"]["display_name"],
                "model_short": m_entry["spec"]["short_name"],
                "org": m_entry["spec"]["org"],
                "license_tier": m_entry["spec"]["license_tier"],
                "has_authentic_per_instance_telemetry": has_auth,
                "resolved_count": n_res,
                "resolve_rate_pct": round(p_res * 100.0, 2),
                "resolve_ci_low_pct": round(ci_lo * 100.0, 2),
                "resolve_ci_high_pct": round(ci_hi * 100.0, 2),
                "total_cost_usd": round(tot_cost, 2),
                "mean_cost_usd": round(mean_cost, 4),
                "median_cost_usd": med_cost,
                "cost_per_resolved_usd": round(cost_per_res, 4),
                "spend_on_failure_pct": spend_on_fail_pct,
                "mean_api_calls": mean_calls,
                "median_calls_resolved": med_calls_res,
                "median_calls_unresolved": med_calls_unr,
                "median_churn_ratio_resolved": round(float(res_sub["churn_ratio"].median()), 3),
                "p90_churn_ratio_resolved": round(float(res_sub["churn_ratio"].dropna().quantile(0.90)), 3),
            }
        )

    t1_df = pd.DataFrame(t1_rows).sort_values(
        ["resolve_rate_pct", "total_cost_usd"], ascending=[False, True]
    ).reset_index(drop=True)
    pareto_flags = []
    for i, row_i in t1_df.iterrows():
        dominated = False
        for j, row_j in t1_df.iterrows():
            if i == j:
                continue
            if (
                row_j["resolve_rate_pct"] >= row_i["resolve_rate_pct"]
                and row_j["total_cost_usd"] <= row_i["total_cost_usd"]
                and (
                    row_j["resolve_rate_pct"] > row_i["resolve_rate_pct"]
                    or row_j["total_cost_usd"] < row_i["total_cost_usd"]
                )
            ):
                dominated = True
                break
        pareto_flags.append(not dominated)
    t1_df["is_pareto_optimal"] = pareto_flags
    t1_df.to_csv(TABLES_DIR / "table1_model_leaderboard.csv", index=False)

    # =========================================================================
    # TABLE 2: 6-Category Failure Taxonomy (Per Model + Pooled + By Difficulty)
    # =========================================================================
    t2_rows = []
    for _, t1r in t1_df.iterrows():
        sub_u = unres_df[unres_df["run_id"] == t1r["run_id"]]
        n_u = len(sub_u)
        rec_t2 = {
            "run_id": t1r["run_id"],
            "model_short": t1r["model_short"],
            "unresolved_count": n_u,
        }
        for cat in TAXONOMY_CATEGORIES:
            cnt = int((sub_u["failure_category"] == cat).sum())
            rec_t2[f"{cat}_count"] = cnt
            rec_t2[f"{cat}_pct"] = round(cnt / n_u * 100.0, 2) if n_u > 0 else 0.0
        reg_sub = sub_u[sub_u["failure_category"] == "regression_induced"]
        rec_t2["regression_with_f2p_pass_count"] = int((reg_sub["f2p_pass_count"] > 0).sum())
        rec_t2["regression_with_full_f2p_count"] = int(((reg_sub["f2p_pass_count"] > 0) & (reg_sub["f2p_fail_count"] == 0)).sum())
        tsf_sub = sub_u[sub_u["failure_category"] == "targeted_synthesis_failure"]
        rec_t2["tsf_partial_f2p_count"] = int((tsf_sub["f2p_pass_count"] > 0).sum())
        t2_rows.append(rec_t2)

    n_u_all = len(unres_df)
    pooled_t2 = {"run_id": "POOLED", "model_short": "All 12 Models (Pooled)", "unresolved_count": n_u_all}
    for cat in TAXONOMY_CATEGORIES:
        cnt = int((unres_df["failure_category"] == cat).sum())
        pooled_t2[f"{cat}_count"] = cnt
        pooled_t2[f"{cat}_pct"] = round(cnt / n_u_all * 100.0, 2)
    reg_all = unres_df[unres_df["failure_category"] == "regression_induced"]
    pooled_t2["regression_with_f2p_pass_count"] = int((reg_all["f2p_pass_count"] > 0).sum())
    pooled_t2["regression_with_full_f2p_count"] = int(((reg_all["f2p_pass_count"] > 0) & (reg_all["f2p_fail_count"] == 0)).sum())
    tsf_all = unres_df[unres_df["failure_category"] == "targeted_synthesis_failure"]
    pooled_t2["tsf_partial_f2p_count"] = int((tsf_all["f2p_pass_count"] > 0).sum())
    t2_rows.append(pooled_t2)

    t2_df = pd.DataFrame(t2_rows)
    t2_df.to_csv(TABLES_DIR / "table2_failure_taxonomy.csv", index=False)

    diff_rows = []
    for diff_label in ["<15 min fix", "15 min - 1 hour", "1-4 hours", ">4 hours"]:
        sub_all = df[df["difficulty"] == diff_label]
        sub_u = sub_all[~sub_all["resolved"]]
        n_tot = len(sub_all)
        n_u = len(sub_u)
        drow: dict[str, Any] = {
            "difficulty": diff_label,
            "difficulty_short": DIFFICULTY_SHORT[diff_label],
            "n_instances": int(n_tot / 12),
            "n_runs": n_tot,
            "resolve_rate_pct": round(float(sub_all["resolved"].mean()) * 100.0, 2),
            "unresolved_count": n_u,
        }
        for cat in TAXONOMY_CATEGORIES:
            cnt = int((sub_u["failure_category"] == cat).sum())
            drow[f"{cat}_count"] = cnt
            drow[f"{cat}_pct"] = round(cnt / n_u * 100.0, 2) if n_u > 0 else 0.0
        diff_rows.append(drow)
    diff_df = pd.DataFrame(diff_rows)
    diff_df.to_csv(TABLES_DIR / "table2b_failure_by_difficulty.csv", index=False)

    # =========================================================================
    # TABLE 3: Structural Divergence, Maintainability Debt & Paired Wilcoxon Tests
    # =========================================================================
    res_df = df[df["resolved"]].copy()
    t3_rows = []
    wilcoxon_pvals = []

    for _, t1r in t1_df.iterrows():
        sub_r = res_df[res_df["run_id"] == t1r["run_id"]]
        n_r = len(sub_r)
        zfo_cnt = int(sub_r["zero_file_overlap_resolved"].sum())
        sp_cnt = int(sub_r["scope_spillover"].sum())
        eb_cnt = int(sub_r["extreme_bloat"].sum())
        de_cnt = int(sub_r["defensive_excess"].sum())
        tl_cnt = int(sub_r["test_file_leakage"].sum())
        any_cnt = int(sub_r["any_structural_divergence"].sum())
        hunk_hit_cnt = int(sub_r["hunk_proximity_overlap"].sum())

        _, p_w = stats.wilcoxon(sub_r["agent_prod_churn"], sub_r["gold_prod_churn"], alternative="two-sided")
        cd_churn = cliffs_delta(sub_r["agent_prod_churn"].to_numpy(), sub_r["gold_prod_churn"].to_numpy())
        wilcoxon_pvals.append(float(p_w))

        med_cr, cr_lo, cr_hi = bootstrap_median_ci(sub_r["churn_ratio"].dropna().to_numpy(), n_boot=5000)

        t3_rows.append(
            {
                "run_id": t1r["run_id"],
                "model_short": t1r["model_short"],
                "resolved_count": n_r,
                "zero_file_overlap_pct": round(zfo_cnt / n_r * 100.0, 2),
                "zero_file_overlap_cnt": zfo_cnt,
                "scope_spillover_pct": round(sp_cnt / n_r * 100.0, 2),
                "scope_spillover_cnt": sp_cnt,
                "extreme_bloat_pct": round(eb_cnt / n_r * 100.0, 2),
                "extreme_bloat_cnt": eb_cnt,
                "defensive_excess_pct": round(de_cnt / n_r * 100.0, 2),
                "defensive_excess_cnt": de_cnt,
                "test_file_leakage_pct": round(tl_cnt / n_r * 100.0, 2),
                "test_file_leakage_cnt": tl_cnt,
                "any_divergence_pct": round(any_cnt / n_r * 100.0, 2),
                "any_divergence_cnt": any_cnt,
                "hunk_proximity_hit_pct": round(hunk_hit_cnt / n_r * 100.0, 2),
                "median_gold_prod_churn": round(float(sub_r["gold_prod_churn"].median()), 1),
                "median_agent_prod_churn": round(float(sub_r["agent_prod_churn"].median()), 1),
                "median_churn_ratio": round(med_cr, 3),
                "median_churn_ratio_ci_low": round(cr_lo, 3),
                "median_churn_ratio_ci_high": round(cr_hi, 3),
                "mean_churn_ratio": round(float(sub_r["churn_ratio"].dropna().mean()), 3),
                "cliffs_delta_churn": round(cd_churn, 4),
                "wilcoxon_p_raw": float(p_w),
            }
        )

    q_wilcox = benjamini_hochberg(wilcoxon_pvals)
    for row_t3, qv in zip(t3_rows, q_wilcox):
        row_t3["wilcoxon_q_bh"] = qv

    pooled_paired_tests = []
    for a_col, g_col, label in [
        ("agent_prod_churn", "gold_prod_churn", "Production Line Churn"),
        ("agent_prod_lines_added", "gold_prod_lines_added", "Production Lines Added"),
        ("agent_prod_lines_deleted", "gold_prod_lines_deleted", "Production Lines Deleted"),
        ("agent_prod_hunk_count", "gold_prod_hunk_count", "Production Diff Hunks"),
        ("agent_n_prod_files", "gold_n_prod_files", "Production Files Modified"),
        ("agent_added_branch_tokens", "gold_added_branch_tokens", "Added Branch Tokens (Delta CC)"),
        ("agent_added_try_except", "gold_added_try_except", "Added Try/Except Statements"),
        ("agent_added_type_guards", "gold_added_type_guards", "Added Runtime Type Guards"),
    ]:
        a_arr = res_df[a_col].to_numpy(dtype=float)
        g_arr = res_df[g_col].to_numpy(dtype=float)
        _, pw = stats.wilcoxon(a_arr, g_arr, alternative="two-sided")
        cd = cliffs_delta(a_arr, g_arr)
        a_med, a_lo, a_hi = bootstrap_median_ci(a_arr, n_boot=10000)
        g_med, g_lo, g_hi = bootstrap_median_ci(g_arr, n_boot=10000)
        pooled_paired_tests.append(
            {
                "metric": label,
                "agent_median": a_med,
                "agent_median_ci": [a_lo, a_hi],
                "agent_mean": float(np.mean(a_arr)),
                "gold_median": g_med,
                "gold_median_ci": [g_lo, g_hi],
                "gold_mean": float(np.mean(g_arr)),
                "cliffs_delta": cd,
                "wilcoxon_p": float(pw),
            }
        )
    q_pp = benjamini_hochberg([x["wilcoxon_p"] for x in pooled_paired_tests])
    for item, qv in zip(pooled_paired_tests, q_pp):
        item["wilcoxon_q_bh"] = qv

    t3_df = pd.DataFrame(t3_rows)
    t3_df.to_csv(TABLES_DIR / "table3_structural_divergence.csv", index=False)

    # =========================================================================
    # TABLE 4: Trajectory Economics (STRICTLY 11 Models with Authentic Telemetry)
    # =========================================================================
    mwu_rows = []
    mwu_pvals = []
    t1_auth = t1_df[t1_df["has_authentic_per_instance_telemetry"]]
    for _, t1r in t1_auth.iterrows():
        sub = df_tel[df_tel["run_id"] == t1r["run_id"]]
        c_res = sub[sub["resolved"]]["api_calls"].to_numpy(dtype=float)
        c_unr = sub[~sub["resolved"]]["api_calls"].to_numpy(dtype=float)
        _, p_u = stats.mannwhitneyu(c_unr, c_res, alternative="two-sided")
        cd_u = cliffs_delta(c_unr, c_res)
        mwu_pvals.append(float(p_u))
        mwu_rows.append(
            {
                "run_id": t1r["run_id"],
                "model_short": t1r["model_short"],
                "calls_resolved_median": float(np.median(c_res)),
                "calls_resolved_iqr": [float(np.percentile(c_res, 25)), float(np.percentile(c_res, 75))],
                "calls_unresolved_median": float(np.median(c_unr)),
                "calls_unresolved_iqr": [float(np.percentile(c_unr, 25)), float(np.percentile(c_unr, 75))],
                "unresolved_to_resolved_call_ratio": round(float(np.median(c_unr) / np.median(c_res)), 3),
                "cliffs_delta": round(cd_u, 4),
                "mwu_p_raw": float(p_u),
            }
        )
    q_mwu = benjamini_hochberg(mwu_pvals)
    for mr, qv in zip(mwu_rows, q_mwu):
        mr["mwu_q_bh"] = qv
    pd.DataFrame(mwu_rows).to_csv(TABLES_DIR / "table4a_effort_failure_inversion.csv", index=False)

    thresholds = [15, 20, 25, 30, 40, 50, 60, 75, 100, 125, 150, 999999]
    sim_rows = []
    tot_baseline_calls_11 = int(df_tel["api_calls"].sum())
    tot_baseline_cost_11 = float(df_tel["cost"].sum())
    tot_baseline_res_11 = int(df_tel["resolved"].sum())

    for t_max in thresholds:
        label = "Uncapped" if t_max > 1000 else str(t_max)
        eff_calls = np.minimum(df_tel["api_calls"].to_numpy(), t_max)
        raw_calls = np.maximum(df_tel["api_calls"].to_numpy(), 1.0)
        scale = np.minimum(1.0, t_max / raw_calls)
        eff_cost = df_tel["cost"].to_numpy() * scale
        retained_res = (df_tel["resolved"].to_numpy()) & (df_tel["api_calls"].to_numpy() <= t_max)

        sim_rows.append(
            {
                "scope": "POOLED_11",
                "t_max": t_max,
                "t_label": label,
                "retained_resolved_count": int(retained_res.sum()),
                "retained_resolve_rate_pct": round(float(retained_res.mean()) * 100.0, 2),
                "resolve_retention_pct": round(float(retained_res.sum()) / tot_baseline_res_11 * 100.0, 2),
                "api_calls_saved_pct": round((1.0 - float(eff_calls.sum()) / tot_baseline_calls_11) * 100.0, 2),
                "pro_rata_cost_saved_pct": round((1.0 - float(eff_cost.sum()) / tot_baseline_cost_11) * 100.0, 2),
                "pro_rata_cost_total_usd": round(float(eff_cost.sum()), 2),
            }
        )
        for _, t1r in t1_auth.iterrows():
            sub = df_tel[df_tel["run_id"] == t1r["run_id"]]
            s_calls = sub["api_calls"].to_numpy()
            s_cost = sub["cost"].to_numpy()
            s_res = sub["resolved"].to_numpy()
            s_eff_calls = np.minimum(s_calls, t_max)
            s_scale = np.minimum(1.0, t_max / np.maximum(s_calls, 1.0))
            s_eff_cost = s_cost * s_scale
            s_ret = s_res & (s_calls <= t_max)
            sim_rows.append(
                {
                    "scope": t1r["model_short"],
                    "t_max": t_max,
                    "t_label": label,
                    "retained_resolved_count": int(s_ret.sum()),
                    "retained_resolve_rate_pct": round(float(s_ret.mean()) * 100.0, 2),
                    "resolve_retention_pct": round(float(s_ret.sum()) / int(s_res.sum()) * 100.0, 2),
                    "api_calls_saved_pct": round((1.0 - float(s_eff_calls.sum()) / float(s_calls.sum())) * 100.0, 2),
                    "pro_rata_cost_saved_pct": round((1.0 - float(s_eff_cost.sum()) / float(s_cost.sum())) * 100.0, 2),
                    "pro_rata_cost_total_usd": round(float(s_eff_cost.sum()), 2),
                }
            )
    sim_df = pd.DataFrame(sim_rows)
    sim_df.to_csv(TABLES_DIR / "table4b_step_cap_simulation.csv", index=False)

    # Model-calibrated step-cap policy: T_max^(m) = round(alpha * median_calls_resolved^(m))
    med_res_map = {
        r["run_id"]: float(r["median_calls_resolved"])
        for _, r in t1_auth.iterrows()
    }
    row_med_res = df_tel["run_id"].map(med_res_map).to_numpy(dtype=float)
    cal_rows = []
    for alpha in [1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5, 3.0, 4.0]:
        caps = np.maximum(1.0, np.round(alpha * row_med_res))
        raw_calls = df_tel["api_calls"].to_numpy(dtype=float)
        raw_cost = df_tel["cost"].to_numpy(dtype=float)
        raw_res = df_tel["resolved"].to_numpy(dtype=bool)
        eff_calls = np.minimum(raw_calls, caps)
        scale = np.minimum(1.0, caps / np.maximum(raw_calls, 1.0))
        eff_cost = raw_cost * scale
        ret_res = raw_res & (raw_calls <= caps)
        cal_rows.append(
            {
                "alpha": alpha,
                "alpha_label": f"{alpha:.2f}x",
                "mean_cap_calls": round(float(np.mean(list(med_res_map.values())) * alpha), 1),
                "min_cap_calls": int(round(alpha * min(med_res_map.values()))),
                "max_cap_calls": int(round(alpha * max(med_res_map.values()))),
                "retained_resolved_count": int(ret_res.sum()),
                "retained_resolve_rate_pct": round(float(ret_res.mean()) * 100.0, 2),
                "resolve_retention_pct": round(float(ret_res.sum()) / tot_baseline_res_11 * 100.0, 2),
                "api_calls_saved_pct": round((1.0 - float(eff_calls.sum()) / tot_baseline_calls_11) * 100.0, 2),
                "pro_rata_cost_saved_pct": round((1.0 - float(eff_cost.sum()) / tot_baseline_cost_11) * 100.0, 2),
                "pro_rata_cost_total_usd": round(float(eff_cost.sum()), 2),
            }
        )
    cal_df = pd.DataFrame(cal_rows)
    cal_df.to_csv(TABLES_DIR / "table4c_calibrated_step_cap.csv", index=False)

    # =========================================================================
    # TABLE 5: Cross-Model Agreement, Hard Core & Regression Predictors
    # =========================================================================
    piv = df.pivot(index="instance_id", columns="model_short", values="resolved").astype(int)
    model_order = list(t1_df["model_short"])
    piv = piv[model_order]

    kappa_mat = pd.DataFrame(index=model_order, columns=model_order, dtype=float)
    jaccard_mat = pd.DataFrame(index=model_order, columns=model_order, dtype=float)
    pair_kappas_all = []
    pair_kappas_prop = []
    pair_kappas_open = []
    prop_set = set(t1_df[t1_df["license_tier"] == "Proprietary"]["model_short"])
    open_set = set(t1_df[t1_df["license_tier"] == "Open-Weights"]["model_short"])

    for i, m1 in enumerate(model_order):
        for j, m2 in enumerate(model_order):
            y1 = piv[m1].to_numpy()
            y2 = piv[m2].to_numpy()
            k_val = cohen_kappa(y1, y2)
            inter = int(((y1 == 1) & (y2 == 1)).sum())
            uni = int(((y1 == 1) | (y2 == 1)).sum())
            j_val = inter / uni if uni > 0 else 1.0
            kappa_mat.loc[m1, m2] = round(k_val, 4)
            jaccard_mat.loc[m1, m2] = round(j_val, 4)
            if i < j:
                pair_kappas_all.append(k_val)
                if m1 in prop_set and m2 in prop_set:
                    pair_kappas_prop.append(k_val)
                elif m1 in open_set and m2 in open_set:
                    pair_kappas_open.append(k_val)

    kappa_mat.to_csv(TABLES_DIR / "table5a_cohen_kappa_matrix.csv")
    jaccard_mat.to_csv(TABLES_DIR / "table5b_jaccard_matrix.csv")

    solve_counts = piv.sum(axis=1)
    instance_meta = df[
        ["instance_id", "repo", "difficulty", "difficulty_short", "gold_n_prod_files", "gold_prod_churn", "gold_f2p_count"]
    ].drop_duplicates("instance_id").set_index("instance_id")
    instance_meta["solve_count"] = solve_counts
    instance_meta.to_csv(TABLES_DIR / "table5c_instance_solve_counts.csv")

    solve_hist = {int(k): int((solve_counts == k).sum()) for k in range(13)}
    oracle_union = int((solve_counts >= 1).sum())
    majority_solved = int((solve_counts >= 6).sum())
    unanimous_solved = int((solve_counts == 12).sum())
    hard_core_count = int((solve_counts == 0).sum())

    # Multivariable Logistic Regression Models A & B
    df_reg = df.copy()
    df_reg["unresolved_int"] = (~df_reg["resolved"]).astype(int)
    df_reg["any_div_int"] = df_reg["any_structural_divergence"].astype(int)
    df_reg["log_gold_churn"] = np.log1p(df_reg["gold_prod_churn"])
    df_reg["log_problem_words"] = np.log1p(df_reg["problem_len_words"])
    df_reg["log_f2p_count"] = np.log1p(df_reg["gold_f2p_count"])
    df_reg["log_p2p_count"] = np.log1p(df_reg["gold_p2p_count"])
    df_reg["log_api_calls"] = np.log1p(df_reg["api_calls"])

    # Model A uses all 12 models (N = 6,000, issue-level features + model/repo fixed effects)
    model_a = fit_logistic_with_wald_and_cv(
        df_reg,
        target_col="unresolved_int",
        numeric_cols=[
            "difficulty_ord",
            "gold_multi_file",
            "log_gold_churn",
            "log_problem_words",
            "log_f2p_count",
            "log_p2p_count",
        ],
        cat_cols=["model_short", "repo"],
    )

    # Model B includes log_api_calls, so strictly fit on resolved runs from the 11 authentic-telemetry models
    df_reg_res_11 = df_reg[df_reg["resolved"] & df_reg["has_authentic_per_instance_telemetry"]].copy()
    model_b = fit_logistic_with_wald_and_cv(
        df_reg_res_11,
        target_col="any_div_int",
        numeric_cols=[
            "difficulty_ord",
            "gold_multi_file",
            "log_gold_churn",
            "log_problem_words",
            "log_f2p_count",
            "log_p2p_count",
            "log_api_calls",
        ],
        cat_cols=["model_short", "repo"],
    )

    reg_table_rows = []
    for m_label, m_res in [
        ("Model A: Unresolved Failure (12 Models)", model_a),
        ("Model B: Structural Divergence (11 Models)", model_b),
    ]:
        for p_row in m_res["predictors"]:
            reg_table_rows.append({"model": m_label, "cv_roc_auc": round(m_res["cv_roc_auc"], 4), **p_row})
    pd.DataFrame(reg_table_rows).to_csv(TABLES_DIR / "table5d_logistic_regression.csv", index=False)

    # =========================================================================
    # TABLE 6: 4 Real Qualitative Case Studies (100% Authentic Telemetry)
    # =========================================================================
    case_studies = []

    # Case 1: Zero-file-overlap resolved patch from 11 authentic-telemetry models
    c1_cand = df[
        (df["zero_file_overlap_resolved"])
        & (df["has_authentic_per_instance_telemetry"])
        & (df["agent_total_churn"] > 0)
    ].sort_values(["agent_total_churn", "gold_prod_churn"])
    if len(c1_cand) > 0:
        r1 = c1_cand.iloc[0]
        g1 = gold_parsed[r1["instance_id"]]["parsed"]
        case_studies.append({
            "case_type": "Zero-File-Overlap Plausible Patch",
            "instance_id": r1["instance_id"],
            "repo": r1["repo"],
            "difficulty": r1["difficulty"],
            "model_short": r1["model_short"],
            "resolved": bool(r1["resolved"]),
            "api_calls": int(r1["api_calls"]),
            "cost_usd": round(float(r1["cost"]), 4),
            "gold_prod_files": sorted(list(g1["prod_files"])),
            "agent_prod_files": sorted(list(parse_unified_diff(patch_lookup[(r1["run_id"], r1["instance_id"])])["prod_files"])),
            "gold_prod_churn": int(r1["gold_prod_churn"]),
            "agent_prod_churn": int(r1["agent_prod_churn"]),
            "f2p_pass": int(r1["f2p_pass_count"]),
            "f2p_fail": int(r1["f2p_fail_count"]),
            "p2p_fail": int(r1["p2p_fail_count"]),
            "gold_patch_excerpt": "\n".join(gold_parsed[r1["instance_id"]]["raw_patch"].splitlines()[:28]),
            "patch_excerpt": "\n".join(patch_lookup[(r1["run_id"], r1["instance_id"])].splitlines()[:28]),
        })

    # Case 2: Extreme bloat resolved patch
    c2_cand = df[
        (df["extreme_bloat"])
        & (df["has_authentic_per_instance_telemetry"])
        & (df["gold_prod_churn"].between(2, 12))
        & (df["agent_prod_churn"].between(40, 150))
    ].sort_values("churn_ratio", ascending=False)
    if len(c2_cand) == 0:
        c2_cand = df[(df["extreme_bloat"]) & (df["has_authentic_per_instance_telemetry"])].sort_values("churn_ratio", ascending=False)
    if len(c2_cand) > 0:
        r2 = c2_cand.iloc[0]
        g2 = gold_parsed[r2["instance_id"]]["parsed"]
        case_studies.append({
            "case_type": "Extreme Bloat & Defensive Churn (Resolved)",
            "instance_id": r2["instance_id"],
            "repo": r2["repo"],
            "difficulty": r2["difficulty"],
            "model_short": r2["model_short"],
            "resolved": bool(r2["resolved"]),
            "api_calls": int(r2["api_calls"]),
            "cost_usd": round(float(r2["cost"]), 4),
            "gold_prod_files": sorted(list(g2["prod_files"])),
            "agent_prod_files": sorted(list(parse_unified_diff(patch_lookup[(r2["run_id"], r2["instance_id"])])["prod_files"])),
            "gold_prod_churn": int(r2["gold_prod_churn"]),
            "agent_prod_churn": int(r2["agent_prod_churn"]),
            "churn_ratio": round(float(r2["churn_ratio"]), 2),
            "agent_added_branch_tokens": int(r2["agent_added_branch_tokens"]),
            "gold_added_branch_tokens": int(r2["gold_added_branch_tokens"]),
            "gold_patch_excerpt": "\n".join(gold_parsed[r2["instance_id"]]["raw_patch"].splitlines()[:28]),
            "patch_excerpt": "\n".join(patch_lookup[(r2["run_id"], r2["instance_id"])].splitlines()[:28]),
        })

    # Case 3: Regression-induced failure where ALL FAIL_TO_PASS tests passed
    c3_cand = df[
        (df["failure_category"] == "regression_induced")
        & (df["has_authentic_per_instance_telemetry"])
        & (df["f2p_pass_count"] > 0)
        & (df["f2p_fail_count"] == 0)
    ].sort_values(["p2p_fail_count", "cost"], ascending=[True, False])
    if len(c3_cand) > 0:
        r3 = c3_cand.iloc[0]
        g3 = gold_parsed[r3["instance_id"]]["parsed"]
        case_studies.append({
            "case_type": "Regression-Induced Near-Miss (All F2P Passed, P2P Broke)",
            "instance_id": r3["instance_id"],
            "repo": r3["repo"],
            "difficulty": r3["difficulty"],
            "model_short": r3["model_short"],
            "resolved": bool(r3["resolved"]),
            "api_calls": int(r3["api_calls"]),
            "cost_usd": round(float(r3["cost"]), 4),
            "gold_prod_files": sorted(list(g3["prod_files"])),
            "agent_prod_files": sorted(list(parse_unified_diff(patch_lookup[(r3["run_id"], r3["instance_id"])])["prod_files"])),
            "gold_prod_churn": int(r3["gold_prod_churn"]),
            "agent_prod_churn": int(r3["agent_prod_churn"]),
            "f2p_pass": int(r3["f2p_pass_count"]),
            "f2p_fail": int(r3["f2p_fail_count"]),
            "p2p_fail": int(r3["p2p_fail_count"]),
            "gold_patch_excerpt": "\n".join(gold_parsed[r3["instance_id"]]["raw_patch"].splitlines()[:28]),
            "patch_excerpt": "\n".join(patch_lookup[(r3["run_id"], r3["instance_id"])].splitlines()[:28]),
        })

    # Case 4: Universally unsolved 0/12 Hard-Core instance (aggregate cost across 11 authentic-telemetry models)
    hc_ids = solve_counts[solve_counts == 0].index.tolist()
    if hc_ids:
        hc_df_all = df[df["instance_id"].isin(hc_ids)]
        hc_df_11 = df_tel[df_tel["instance_id"].isin(hc_ids)]
        hc_agg = hc_df_11.groupby("instance_id").agg(
            total_cost_11=("cost", "sum"),
            mean_calls_11=("api_calls", "mean"),
        ).sort_values("total_cost_11", ascending=False)
        top_hc_iid = hc_agg.index[0]
        hc_sub_all = hc_df_all[hc_df_all["instance_id"] == top_hc_iid]
        hc_sub_11 = hc_df_11[hc_df_11["instance_id"] == top_hc_iid]
        g4 = gold_parsed[top_hc_iid]["parsed"]
        case_studies.append({
            "case_type": "0/12 Universally Unsolved Hard-Core Issue",
            "instance_id": top_hc_iid,
            "repo": gold_parsed[top_hc_iid]["repo"],
            "difficulty": gold_parsed[top_hc_iid]["difficulty"],
            "model_short": "All 12 Models (0/12 Resolved)",
            "total_cost_11_models_usd": round(float(hc_sub_11["cost"].sum()), 2),
            "mean_api_calls_11_models": round(float(hc_sub_11["api_calls"].mean()), 1),
            "gold_n_prod_files": len(g4["prod_files"]),
            "gold_prod_files": sorted(list(g4["prod_files"])),
            "gold_prod_churn": int(g4["prod_churn"]),
            "failure_breakdown": hc_sub_all["failure_category"].value_counts().to_dict(),
        })

    pd.DataFrame(case_studies).to_csv(TABLES_DIR / "table6_case_studies.csv", index=False)

    # =========================================================================
    # Repo-level breakdown
    # =========================================================================
    repo_rows = []
    for repo_name, rsub in df.groupby("repo"):
        r_res = rsub[rsub["resolved"]]
        r_tel = rsub[rsub["has_authentic_per_instance_telemetry"]]
        repo_rows.append(
            {
                "repo": repo_name,
                "n_instances": int(len(rsub) / 12),
                "resolve_rate_pct": round(float(rsub["resolved"].mean()) * 100.0, 2),
                "mean_cost_usd_11models": round(float(r_tel["cost"].mean()), 4),
                "median_churn_ratio_resolved": round(float(r_res["churn_ratio"].median()), 3) if len(r_res) else np.nan,
                "any_divergence_pct": round(float(r_res["any_structural_divergence"].mean()) * 100.0, 2) if len(r_res) else np.nan,
            }
        )
    repo_df = pd.DataFrame(repo_rows).sort_values("resolve_rate_pct", ascending=False)
    repo_df.to_csv(TABLES_DIR / "table_repo_breakdown.csv", index=False)

    # =========================================================================
    # Global Summary & Telemetry Audit
    # =========================================================================
    n_total = len(df)
    n_resolved_total = int(df["resolved"].sum())
    n_unresolved_total = int((~df["resolved"]).sum())
    total_spend_12 = float(t1_df["total_cost_usd"].sum())

    unres_tel = df_tel[~df_tel["resolved"]]
    res_tel = df_tel[df_tel["resolved"]]
    spend_11 = float(df_tel["cost"].sum())
    unres_spend_11 = float(unres_tel["cost"].sum())
    calls_11 = int(df_tel["api_calls"].sum())
    unres_calls_11 = int(unres_tel["api_calls"].sum())

    prop_res = df[df["license_tier"] == "Proprietary"]["resolved"].mean() * 100.0
    open_res = df[df["license_tier"] == "Open-Weights"]["resolved"].mean() * 100.0

    res_with_tp = res_df[res_df["file_tp"] > 0]
    res_hunk_hit_pct = float(res_df["hunk_proximity_overlap"].mean() * 100.0)
    res_with_tp_hunk_pct = float(res_with_tp["hunk_proximity_overlap"].mean() * 100.0)

    metrics = {
        "cohort": {
            "n_models": 12,
            "n_models_authentic_per_instance_telemetry": 11,
            "n_proprietary": 8,
            "n_open_weights": 4,
            "n_instances": 500,
            "n_trajectories": n_total,
            "n_resolved": n_resolved_total,
            "n_unresolved": n_unresolved_total,
            "pooled_resolve_rate_pct": round(n_resolved_total / n_total * 100.0, 2),
            "proprietary_pooled_resolve_pct": round(float(prop_res), 2),
            "open_weights_pooled_resolve_pct": round(float(open_res), 2),
            "total_spend_12_models_usd": round(total_spend_12, 2),
            "telemetry_subset_11_models": {
                "n_trajectories": int(len(df_tel)),
                "n_resolved": int(res_tel.shape[0]),
                "n_unresolved": int(unres_tel.shape[0]),
                "total_spend_usd": round(spend_11, 2),
                "unresolved_spend_usd": round(unres_spend_11, 2),
                "unresolved_spend_pct": round(unres_spend_11 / spend_11 * 100.0, 2),
                "total_api_calls": calls_11,
                "unresolved_api_calls": unres_calls_11,
                "unresolved_calls_pct": round(unres_calls_11 / calls_11 * 100.0, 2),
            },
        },
        "data_audit": {
            "wrapped_report_json_count": wrapped_reports,
            "flat_report_json_count": flat_reports,
            "missing_report_json_count": missing_reports,
            "sonnet_missing_report_instances": sonnet_r404_instances,
            "evaluated_apply_failures_count": evaluated_apply_failures,
            "codex_s3_traj_duplicated_from_gpt52_high": True,
            "codex_yaml_cost_usd": float(models_meta[CODEX_RUN_ID]["metadata_yaml"]["info"]["cost"]),
            "codex_yaml_mean_calls": float(models_meta[CODEX_RUN_ID]["metadata_yaml"]["info"]["instance_calls"]),
            "gemini_pro_github_details_all_false": True,
            "gemini_pro_yaml_resolved_pct": float(models_meta["20260226_mini-v2.0.0_gemini-3-pro-high"]["metadata_yaml"]["info"]["resolved"]),
            "gemini_pro_report_json_resolved_count": int(df[df["run_id"] == "20260226_mini-v2.0.0_gemini-3-pro-high"]["resolved"].sum()),
            "haiku_det_vs_report_diff_count": haiku_det_vs_rep_diff,
        },
        "table1_leaderboard": t1_df.to_dict(orient="records"),
        "table2_failure_taxonomy": t2_df.to_dict(orient="records"),
        "table2b_failure_by_difficulty": diff_df.to_dict(orient="records"),
        "table3_structural_divergence": t3_df.to_dict(orient="records"),
        "pooled_structural_divergence": {
            "n_resolved": n_resolved_total,
            "zero_file_overlap_cnt": int(res_df["zero_file_overlap_resolved"].sum()),
            "zero_file_overlap_pct": round(float(res_df["zero_file_overlap_resolved"].mean() * 100.0), 2),
            "scope_spillover_cnt": int(res_df["scope_spillover"].sum()),
            "scope_spillover_pct": round(float(res_df["scope_spillover"].mean() * 100.0), 2),
            "extreme_bloat_cnt": int(res_df["extreme_bloat"].sum()),
            "extreme_bloat_pct": round(float(res_df["extreme_bloat"].mean() * 100.0), 2),
            "defensive_excess_cnt": int(res_df["defensive_excess"].sum()),
            "defensive_excess_pct": round(float(res_df["defensive_excess"].mean() * 100.0), 2),
            "test_file_leakage_resolved_cnt": int(res_df["test_file_leakage"].sum()),
            "test_file_leakage_resolved_pct": round(float(res_df["test_file_leakage"].mean() * 100.0), 2),
            "test_file_leakage_all_cnt": int(df["test_file_leakage"].sum()),
            "test_file_leakage_all_pct": round(float(df["test_file_leakage"].mean() * 100.0), 2),
            "any_divergence_cnt": int(res_df["any_structural_divergence"].sum()),
            "any_divergence_pct": round(float(res_df["any_structural_divergence"].mean() * 100.0), 2),
            "hunk_proximity_hit_resolved_pct": round(res_hunk_hit_pct, 2),
            "hunk_proximity_given_file_tp_pct": round(res_with_tp_hunk_pct, 2),
            "median_churn_ratio": round(float(res_df["churn_ratio"].dropna().median()), 3),
            "iqr_churn_ratio": [
                round(float(res_df["churn_ratio"].dropna().quantile(0.25)), 3),
                round(float(res_df["churn_ratio"].dropna().quantile(0.75)), 3),
            ],
            "p90_churn_ratio": round(float(res_df["churn_ratio"].dropna().quantile(0.90)), 3),
            "broad_except_agent_resolved_cnt": int((res_df["agent_added_broad_except"] > 0).sum()),
            "broad_except_gold_resolved_cnt": int((res_df["gold_added_broad_except"] > 0).sum()),
        },
        "pooled_paired_tests": pooled_paired_tests,
        "effort_failure_inversion": {
            "n_models": 11,
            "n_trajectories": int(len(df_tel)),
            "pooled_calls_resolved_median": float(res_tel["api_calls"].median()),
            "pooled_calls_resolved_mean": round(float(res_tel["api_calls"].mean()), 2),
            "pooled_calls_unresolved_median": float(unres_tel["api_calls"].median()),
            "pooled_calls_unresolved_mean": round(float(unres_tel["api_calls"].mean()), 2),
            "pooled_cliffs_delta": round(
                cliffs_delta(unres_tel["api_calls"].to_numpy(dtype=float), res_tel["api_calls"].to_numpy(dtype=float)),
                4,
            ),
            "pooled_mwu_p": float(
                stats.mannwhitneyu(
                    unres_tel["api_calls"].to_numpy(dtype=float),
                    res_tel["api_calls"].to_numpy(dtype=float),
                    alternative="two-sided",
                )[1]
            ),
            "per_model": mwu_rows,
        },
        "step_cap_simulation_pooled": [r for r in sim_rows if r["scope"] == "POOLED_11"],
        "calibrated_step_cap_pooled": cal_rows,
        "agreement_and_hard_core": {
            "mean_pairwise_kappa_all": round(float(np.mean(pair_kappas_all)), 4),
            "min_pairwise_kappa_all": round(float(np.min(pair_kappas_all)), 4),
            "max_pairwise_kappa_all": round(float(np.max(pair_kappas_all)), 4),
            "mean_pairwise_kappa_proprietary": round(float(np.mean(pair_kappas_prop)), 4),
            "mean_pairwise_kappa_open_weights": round(float(np.mean(pair_kappas_open)), 4),
            "oracle_union_count": oracle_union,
            "oracle_union_pct": round(oracle_union / 500.0 * 100.0, 2),
            "majority_solved_count": majority_solved,
            "majority_solved_pct": round(majority_solved / 500.0 * 100.0, 2),
            "unanimous_solved_count": unanimous_solved,
            "unanimous_solved_pct": round(unanimous_solved / 500.0 * 100.0, 2),
            "hard_core_count": hard_core_count,
            "hard_core_pct": round(hard_core_count / 500.0 * 100.0, 2),
            "solve_count_histogram": solve_hist,
            "hard_core_by_difficulty": instance_meta[instance_meta["solve_count"] == 0]["difficulty"].value_counts().to_dict(),
            "hard_core_by_repo": instance_meta[instance_meta["solve_count"] == 0]["repo"].value_counts().to_dict(),
        },
        "logistic_regression": {
            "model_a_unresolved": model_a,
            "model_b_structural_divergence": model_b,
        },
        "repo_breakdown": repo_df.to_dict(orient="records"),
        "case_studies": case_studies,
    }

    (RES_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"[SAVE] Wrote metrics.json to {RES_DIR / 'metrics.json'}")
    print("\n=== AUDIT SUMMARY ===")
    print(f"12-model trajectories: {n_total} | Resolved: {n_resolved_total} ({metrics['cohort']['pooled_resolve_rate_pct']}%) | 12-model total spend: ${total_spend_12:.2f}")
    print(f"11-model authentic telemetry: N={len(df_tel)} | Spend: ${spend_11:.2f} | Unresolved spend: ${unres_spend_11:.2f} ({metrics['cohort']['telemetry_subset_11_models']['unresolved_spend_pct']}%)")
    print(f"Evaluated apply failures: {evaluated_apply_failures}/5998 | Missing S3 report.json: {missing_reports}")
    print(f"Case 1 selected: {case_studies[0]['instance_id']} ({case_studies[0]['model_short']}, calls={case_studies[0]['api_calls']})")


if __name__ == "__main__":
    main()
