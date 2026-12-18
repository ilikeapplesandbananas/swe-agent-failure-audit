"""Verify BibTeX citations, figure assets, and numeric consistency between metrics.json and the manuscript."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from pypdf import PdfReader

ROOT_DIR = Path(__file__).resolve().parent.parent
RES_DIR = ROOT_DIR / "results"
FIG_DIR = RES_DIR / "figures"
PAPER_DIR = ROOT_DIR / "paper"


def main() -> None:
    failures: list[str] = []

    tex_path = PAPER_DIR / "paper.tex"
    bib_path = PAPER_DIR / "references.bib"
    html_path = PAPER_DIR / "paper.html"
    pdf_path = PAPER_DIR / "paper.pdf"
    metrics = json.loads((RES_DIR / "metrics.json").read_text(encoding="utf-8"))

    tex_text = tex_path.read_text(encoding="utf-8")
    bib_text = bib_path.read_text(encoding="utf-8")
    html_text = html_path.read_text(encoding="utf-8") if html_path.exists() else ""

    reader = PdfReader(str(pdf_path))
    pdf_pages = len(reader.pages)
    pdf_text = "\n".join((page.extract_text() or "") for page in reader.pages)
    pdf_norm = re.sub(r"-\s*\n\s*", "-", pdf_text)
    pdf_norm = re.sub(r"\s+", " ", pdf_norm)
    print(f"[PDF] Pages={pdf_pages}, Extracted chars={len(pdf_text):,}, Size={pdf_path.stat().st_size:,} bytes")

    if pdf_pages < 8 or pdf_pages > 38:
        failures.append(f"Unexpected PDF page count: {pdf_pages}")

    # 1. Check BibTeX citations match paper.tex
    bib_keys = set(re.findall(r"@\w+\{([^,]+),", bib_text))
    cite_groups = re.findall(r"\\cite[pt]?\{([^}]+)\}", tex_text)
    cited_keys: set[str] = set()
    for grp in cite_groups:
        for k in grp.split(","):
            cited_keys.add(k.strip())

    missing_in_bib = cited_keys - bib_keys
    uncited_in_bib = bib_keys - cited_keys
    if missing_in_bib:
        failures.append(f"Citations missing from references.bib: {sorted(missing_in_bib)}")
    if uncited_in_bib:
        failures.append(f"Uncited entries in references.bib: {sorted(uncited_in_bib)}")
    print(f"[BIB] Total entries={len(bib_keys)}, Cited in paper.tex={len(cited_keys)}")

    # 2. Check all 6 figures exist and are referenced in both tex and html
    fig_stems = [
        "fig1_pareto_frontier",
        "fig2_failure_taxonomy",
        "fig3_structural_divergence",
        "fig4_effort_failure_and_stopping",
        "fig5_model_agreement_and_hardcore",
        "fig6_failure_predictors",
    ]
    for stem in fig_stems:
        png = FIG_DIR / f"{stem}.png"
        pdf_f = FIG_DIR / f"{stem}.pdf"
        if not png.exists() or png.stat().st_size < 10_000:
            failures.append(f"Missing or tiny PNG figure: {png}")
        if not pdf_f.exists() or pdf_f.stat().st_size < 5_000:
            failures.append(f"Missing or tiny PDF figure: {pdf_f}")
        if stem not in tex_text:
            failures.append(f"Figure {stem} not referenced in paper.tex")

    if html_text:
        n_b64 = len(re.findall(r"data:image/png;base64,", html_text))
        if n_b64 != 6:
            failures.append(f"Expected 6 embedded PNGs in paper.html, found {n_b64}")

    # 3. Numeric and metadata consistency checks against metrics.json
    cohort = metrics["cohort"]
    tel11 = cohort["telemetry_subset_11_models"]
    div_pool = metrics["pooled_structural_divergence"]
    agree = metrics["agreement_and_hard_core"]
    must_appear = [
        "Mbesa Lephoto",
        "https://github.com/ilikeapplesandbananas",
        "Calibrated",
        f"{cohort['n_trajectories']:,}",
        f"{cohort['n_resolved']:,}",
        f"{cohort['pooled_resolve_rate_pct']:.2f}%",
        f"{tel11['unresolved_spend_pct']:.2f}%",
        f"{div_pool['any_divergence_pct']:.2f}%",
        f"{div_pool['zero_file_overlap_cnt']}",
        f"{agree['hard_core_count']}",
        f"{agree['oracle_union_pct']:.1f}%",
        metrics["case_studies"][0]["instance_id"],
        metrics["case_studies"][1]["instance_id"],
        metrics["case_studies"][2]["instance_id"],
        metrics["case_studies"][3]["instance_id"],
    ]
    for token in must_appear:
        if token not in pdf_norm:
            failures.append(f"Expected metric token {token!r} missing from paper.pdf")
        tex_token = token.replace("%", "\\%").replace("_", "\\_")
        if token not in tex_text and tex_token not in tex_text:
            failures.append(f"Expected metric token {token!r} (or {tex_token!r}) missing from paper.tex")

    # 4. Check accidental Python/LaTeX runtime error tokens
    for bad in ["nan", "NaN", "Traceback"]:
        if re.search(rf"\b{bad}\b", pdf_text):
            failures.append(f"Artifact string {bad!r} found as standalone token in paper.pdf")

    if failures:
        print("\n[CHECK FAILED]")
        for f in failures:
            print("  FAIL:", f)
        sys.exit(1)

    print(
        f"[CHECK PASSED] BibTeX citations matched ({len(cited_keys)}/{len(bib_keys)}), "
        "6/6 figures verified, and manuscript metrics consistent with metrics.json."
    )


if __name__ == "__main__":
    main()
