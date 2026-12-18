"""Fetch and cache the SWE-bench Verified gold dataset and 12 mini-SWE-agent v2.0.0 runs."""

from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import requests
import yaml
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "data" / "raw"
PATCHES_DIR = RAW_DIR / "patches_and_reports"

HF_URL = (
    "https://datasets-server.huggingface.co/rows"
    "?dataset=princeton-nlp/SWE-bench_Verified&config=default&split=test"
    "&offset={offset}&length=100"
)
GH_BASE = "https://raw.githubusercontent.com/swe-bench/experiments/main/evaluation/verified"
S3_BASE = "https://swe-bench-submissions.s3.amazonaws.com/bash-only"

RUN_SPECS: list[dict[str, str]] = [
    {
        "run_id": "20260217_mini-v2.0.0_claude-4-6-opus",
        "display_name": "Claude 4.6 Opus",
        "short_name": "Claude 4.6 Opus",
        "org": "Anthropic",
        "license_tier": "Proprietary",
    },
    {
        "run_id": "20260217_mini-v2.0.0_claude-4-5-sonnet-high",
        "display_name": "Claude 4.5 Sonnet (High)",
        "short_name": "Claude 4.5 Sonnet",
        "org": "Anthropic",
        "license_tier": "Proprietary",
    },
    {
        "run_id": "20260217_mini-v2.0.0_claude-4-5-haiku-high",
        "display_name": "Claude 4.5 Haiku (High)",
        "short_name": "Claude 4.5 Haiku",
        "org": "Anthropic",
        "license_tier": "Proprietary",
    },
    {
        "run_id": "20260217_mini-v2.0.0_gpt-5-2-high",
        "display_name": "GPT-5.2 (High)",
        "short_name": "GPT-5.2 High",
        "org": "OpenAI",
        "license_tier": "Proprietary",
    },
    {
        "run_id": "20260219_mini-v2.0.0_gpt-5-2-codex",
        "display_name": "GPT-5.2 Codex",
        "short_name": "GPT-5.2 Codex",
        "org": "OpenAI",
        "license_tier": "Proprietary",
    },
    {
        "run_id": "20260217_mini-v2.0.0_gpt-5-mini",
        "display_name": "GPT-5 Mini",
        "short_name": "GPT-5 Mini",
        "org": "OpenAI",
        "license_tier": "Proprietary",
    },
    {
        "run_id": "20260226_mini-v2.0.0_gemini-3-pro-high",
        "display_name": "Gemini 3 Pro (High)",
        "short_name": "Gemini 3 Pro",
        "org": "Google",
        "license_tier": "Proprietary",
    },
    {
        "run_id": "20260217_mini-v2.0.0_gemini-3-flash-high",
        "display_name": "Gemini 3 Flash (High)",
        "short_name": "Gemini 3 Flash",
        "org": "Google",
        "license_tier": "Proprietary",
    },
    {
        "run_id": "20260217_mini-v2.0.0_deepseek-3-2-high",
        "display_name": "DeepSeek 3.2 (High)",
        "short_name": "DeepSeek 3.2",
        "org": "DeepSeek",
        "license_tier": "Open-Weights",
    },
    {
        "run_id": "20260217_mini-v2.0.0_glm-5-high",
        "display_name": "GLM-5 (High)",
        "short_name": "GLM-5",
        "org": "Zhipu AI",
        "license_tier": "Open-Weights",
    },
    {
        "run_id": "20260217_mini-v2.0.0_kimi-k2-5-high",
        "display_name": "Kimi K2.5 (High)",
        "short_name": "Kimi K2.5",
        "org": "Moonshot",
        "license_tier": "Open-Weights",
    },
    {
        "run_id": "20260217_mini-v2.0.0_minimax-2-5-high",
        "display_name": "MiniMax 2.5 (High)",
        "short_name": "MiniMax 2.5",
        "org": "MiniMax",
        "license_tier": "Open-Weights",
    },
]

GOLD_FIELDS = [
    "instance_id",
    "repo",
    "base_commit",
    "patch",
    "test_patch",
    "problem_statement",
    "created_at",
    "version",
    "FAIL_TO_PASS",
    "PASS_TO_PASS",
    "difficulty",
]


def build_session(pool_size: int = 64) -> requests.Session:
    """Create a pooled HTTP session with retries on transient failures."""
    session = requests.Session()
    retry = Retry(
        total=4,
        backoff_factor=0.6,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET", "HEAD"],
    )
    adapter = HTTPAdapter(pool_connections=pool_size, pool_maxsize=pool_size, max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def fetch_gold_dataset(session: requests.Session) -> list[dict[str, Any]]:
    """Fetch all 500 SWE-bench Verified rows from Hugging Face Datasets Server."""
    out_path = RAW_DIR / "swebench_verified_gold.json"
    if out_path.exists():
        cached = json.loads(out_path.read_text(encoding="utf-8"))
        if isinstance(cached, list) and len(cached) == 500:
            print(f"[CACHE] Loaded 500 gold instances from {out_path}")
            return cached

    rows: list[dict[str, Any]] = []
    for offset in range(0, 500, 100):
        url = HF_URL.format(offset=offset)
        resp = session.get(url, timeout=30)
        resp.raise_for_status()
        payload = resp.json()
        batch = payload.get("rows", [])
        for item in batch:
            row = item["row"]
            rows.append({k: row.get(k) for k in GOLD_FIELDS})
        print(f"[HF] Fetched offset={offset}, batch={len(batch)}, total={len(rows)}")

    assert len(rows) == 500, f"Expected 500 gold instances, got {len(rows)}"
    out_path.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    print(f"[SAVE] Wrote 500 gold instances to {out_path}")
    return rows


def fetch_codex_details_from_s3(
    session: requests.Session, run_id: str, instance_ids: list[str]
) -> dict[str, dict[str, Any]]:
    """Reconstruct per_instance_details from S3 traj.json + report.json when GitHub lacks it."""
    def _one(iid: str) -> tuple[str, dict[str, Any]]:
        traj_url = f"{S3_BASE}/{run_id}/trajs/{iid}/{iid}.traj.json"
        rep_url = f"{S3_BASE}/{run_id}/logs/{iid}/report.json"
        cost = 0.0
        api_calls = 0
        resolved = False
        for attempt in range(3):
            try:
                rt = session.get(traj_url, timeout=25)
                if rt.status_code == 200:
                    stats = rt.json().get("info", {}).get("model_stats", {})
                    cost = float(stats.get("instance_cost", 0.0))
                    api_calls = int(stats.get("api_calls", 0))
                break
            except (requests.RequestException, ValueError):
                time.sleep(0.4 * (attempt + 1))
        for attempt in range(3):
            try:
                rr = session.get(rep_url, timeout=20)
                if rr.status_code == 200:
                    rep = rr.json()
                    resolved = bool(rep.get(iid, {}).get("resolved", False))
                break
            except (requests.RequestException, ValueError):
                time.sleep(0.4 * (attempt + 1))
        return iid, {"cost": cost, "api_calls": api_calls, "resolved": resolved}

    details: dict[str, dict[str, Any]] = {}
    with ThreadPoolExecutor(max_workers=32) as pool:
        futs = [pool.submit(_one, iid) for iid in instance_ids]
        for fut in as_completed(futs):
            iid, val = fut.result()
            details[iid] = val
    return {iid: details[iid] for iid in instance_ids}


def fetch_models_metadata(
    session: requests.Session, instance_ids: list[str]
) -> dict[str, Any]:
    """Fetch metadata.yaml and per_instance_details.json for all 12 runs."""
    out_path = RAW_DIR / "models_metadata.json"
    if out_path.exists():
        cached = json.loads(out_path.read_text(encoding="utf-8"))
        if isinstance(cached, dict) and len(cached) == len(RUN_SPECS):
            valid = all(
                len(cached[spec["run_id"]].get("per_instance_details", {})) == 500
                for spec in RUN_SPECS
                if spec["run_id"] in cached
            )
            if valid:
                print(f"[CACHE] Loaded metadata for {len(cached)} models from {out_path}")
                return cached

    all_meta: dict[str, Any] = {}
    for spec in RUN_SPECS:
        run_id = spec["run_id"]
        meta_url = f"{GH_BASE}/{run_id}/metadata.yaml"
        det_url = f"{GH_BASE}/{run_id}/per_instance_details.json"

        r_meta = session.get(meta_url, timeout=20)
        r_meta.raise_for_status()
        meta_yaml = yaml.safe_load(r_meta.text)

        r_det = session.get(det_url, timeout=20)
        if r_det.status_code == 200:
            details = r_det.json()
        elif r_det.status_code == 404:
            print(f"[S3-FALLBACK] {run_id}: reconstructing per_instance_details from S3 trajs+reports...")
            details = fetch_codex_details_from_s3(session, run_id, instance_ids)
        else:
            r_det.raise_for_status()
            details = {}

        assert len(details) == 500, f"{run_id}: expected 500 details, got {len(details)}"
        all_meta[run_id] = {
            "spec": spec,
            "metadata_yaml": meta_yaml,
            "per_instance_details": details,
        }
        print(f"[GH] {run_id}: resolved={meta_yaml['info']['resolved']}%, details=500")

    out_path.write_text(json.dumps(all_meta, indent=2), encoding="utf-8")
    print(f"[SAVE] Wrote metadata for {len(all_meta)} models to {out_path}")
    return all_meta


def fetch_single_instance(
    session: requests.Session, run_id: str, instance_id: str
) -> dict[str, Any]:
    """Fetch patch.diff and report.json for one (run_id, instance_id) pair."""
    patch_url = f"{S3_BASE}/{run_id}/logs/{instance_id}/patch.diff"
    report_url = f"{S3_BASE}/{run_id}/logs/{instance_id}/report.json"

    patch_text = ""
    patch_status = 0
    for attempt in range(3):
        try:
            rp = session.get(patch_url, timeout=20)
            patch_status = rp.status_code
            if rp.status_code == 200:
                patch_text = rp.text
            break
        except requests.RequestException:
            if attempt == 2:
                patch_status = -1
            time.sleep(0.4 * (attempt + 1))

    report_obj: Any = None
    report_status = 0
    for attempt in range(3):
        try:
            rr = session.get(report_url, timeout=20)
            report_status = rr.status_code
            if rr.status_code == 200:
                report_obj = rr.json()
            break
        except (requests.RequestException, ValueError):
            if attempt == 2:
                report_status = -1
            time.sleep(0.4 * (attempt + 1))

    return {
        "run_id": run_id,
        "instance_id": instance_id,
        "patch_http_status": patch_status,
        "report_http_status": report_status,
        "patch_diff": patch_text,
        "report": report_obj,
    }


def fetch_all_runs(
    session: requests.Session,
    instance_ids: list[str],
    models_meta: dict[str, Any],
) -> None:
    """Download patches and reports for all 12 runs (500 instances each)."""
    PATCHES_DIR.mkdir(parents=True, exist_ok=True)
    summary_rows: list[tuple[str, int, int, int, int, int]] = []

    for spec in RUN_SPECS:
        run_id = spec["run_id"]
        out_jsonl = PATCHES_DIR / f"{run_id}.jsonl"
        details = models_meta[run_id]["per_instance_details"]

        if out_jsonl.exists():
            lines = out_jsonl.read_text(encoding="utf-8").splitlines()
            if len(lines) == 500:
                records = [json.loads(line) for line in lines]
                # Check if there were network errors (-1); only re-fetch if needed
                net_errs = sum(
                    1
                    for rec in records
                    if rec["patch_http_status"] < 0 or rec["report_http_status"] < 0
                )
                if net_errs == 0:
                    p200 = sum(1 for r in records if r["patch_http_status"] == 200)
                    p404 = sum(1 for r in records if r["patch_http_status"] == 404)
                    r200 = sum(1 for r in records if r["report_http_status"] == 200)
                    r404 = sum(1 for r in records if r["report_http_status"] == 404)
                    summary_rows.append((run_id, p200, p404, r200, r404, net_errs))
                    print(f"[CACHE] {run_id}: 500 records verified (p200={p200}, r200={r200})")
                    continue

        t0 = time.time()
        results: dict[str, dict[str, Any]] = {}
        with ThreadPoolExecutor(max_workers=32) as pool:
            futures = {
                pool.submit(fetch_single_instance, session, run_id, iid): iid
                for iid in instance_ids
            }
            for fut in as_completed(futures):
                rec = fut.result()
                results[rec["instance_id"]] = rec

        ordered = [results[iid] for iid in instance_ids]
        with out_jsonl.open("w", encoding="utf-8") as fh:
            for rec in ordered:
                fh.write(json.dumps(rec) + "\n")

        p200 = sum(1 for r in ordered if r["patch_http_status"] == 200)
        p404 = sum(1 for r in ordered if r["patch_http_status"] == 404)
        r200 = sum(1 for r in ordered if r["report_http_status"] == 200)
        r404 = sum(1 for r in ordered if r["report_http_status"] == 404)
        net_errs = sum(
            1 for r in ordered if r["patch_http_status"] < 0 or r["report_http_status"] < 0
        )

        # Cross-check resolved flag between report.json and per_instance_details.json
        mismatches = 0
        for rec in ordered:
            iid = rec["instance_id"]
            det_resolved = bool(details[iid]["resolved"])
            rep = rec.get("report")
            rep_resolved = bool(rep.get(iid, {}).get("resolved", False)) if isinstance(rep, dict) else False
            if det_resolved != rep_resolved:
                mismatches += 1

        elapsed = time.time() - t0
        summary_rows.append((run_id, p200, p404, r200, r404, net_errs))
        print(
            f"[S3] {run_id}: p200={p200}, p404={p404}, r200={r200}, r404={r404}, "
            f"net_err={net_errs}, det_vs_rep_mismatch={mismatches} ({elapsed:.1f}s)"
        )

    print("\n=== DOWNLOAD SUMMARY (500 instances per run) ===")
    print(f"{'Run ID':48s} {'p200':>5s} {'p404':>5s} {'r200':>5s} {'r404':>5s} {'err':>5s}")
    total_err = 0
    for row in summary_rows:
        print(f"{row[0]:48s} {row[1]:5d} {row[2]:5d} {row[3]:5d} {row[4]:5d} {row[5]:5d}")
        total_err += row[5]
    if total_err > 0:
        print(f"WARNING: {total_err} network errors detected!", file=sys.stderr)
        sys.exit(1)


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    session = build_session()
    gold_rows = fetch_gold_dataset(session)
    instance_ids = [r["instance_id"] for r in gold_rows]
    models_meta = fetch_models_metadata(session, instance_ids)
    fetch_all_runs(session, instance_ids, models_meta)


if __name__ == "__main__":
    main()
