# Beyond Pass@1: Scaffold-Controlled Empirical Audit of AI Software Engineering Agents

[![Project Page](https://img.shields.io/badge/Project%20Page-GitHub%20Pages-14558F)](https://ilikeapplesandbananas.github.io/swe-agent-failure-audit/)
[![Paper PDF](https://img.shields.io/badge/Paper-PDF%20(17%20pages)-0D1B2A)](paper/paper.pdf)
[![Dataset](https://img.shields.io/badge/Dataset-6%2C000%20Trajectories-009E73)](data/processed/full_audit_dataset.csv)
[![Google Scholar](https://img.shields.io/badge/Google%20Scholar-Indexed-4285F4)](https://scholar.google.com/citations?user=VQpqvJ4AAAAJ&hl=en)

**Author:** Mbesa Lephoto, BSc Information Technology (Software Engineering), Eduvos, Johannesburg, South Africa (`con-1522995-q3g8@vossie.net`)

---

## Overview

Single-attempt Pass@1 scores on **SWE-bench Verified** leave open how coding agents fail, what share of compute funds failed runs, and whether test-passing patches match human engineering discipline. This study holds the scaffold fixed (`mini-SWE-agent v2.0.0`, single-attempt bash-only harness) across **12 frontier models** (8 proprietary, 4 open-weights) and all **500 SWE-bench Verified** issues (**6,000 trajectories**).

* **Interactive Project Page:** [https://ilikeapplesandbananas.github.io/swe-agent-failure-audit/](https://ilikeapplesandbananas.github.io/swe-agent-failure-audit/)
* **Full Preprint PDF:** [paper/paper.pdf](paper/paper.pdf) (`17` pages, [LaTeX source](paper/paper.tex), [BibTeX](paper/references.bib))

---

## Key Empirical Findings

| Dimension | Core Result | Scope |
|---|---|---|
| **Cost-Accuracy Pareto Frontier** | **GPT-5 Mini** (`56.2%`, `$23.60`) and open-weights **MiniMax 2.5** (`75.8%`, `$36.64`) anchor the empirical frontier; MiniMax 2.5 matches Claude 4.6 Opus (`75.6%`, `$275.76`) at `7.5x` lower spend | 12 models (`6,000` runs) |
| **Six-Category Failure Taxonomy** | `0 / 5,998` evaluated patches fail `git apply`; **39.21%** fail at targeted synthesis (`J = 1.0`), **21.76%** show partial localization/spillover, **18.48%** induce regressions (`162/322` pass all target tests), **15.56%** miss all gold files | `1,742` unresolved runs |
| **Structural Divergence** | **15.52%** (`661`) of resolved patches diverge structurally: `8.92%` extreme bloat (`>=3x`), `8.06%` spillover, `15.85%` defensive excess, and **2.82%** (`120` patches) with zero gold file overlap; GPT-5.2 High (`24.45%` bloat) vs. Codex (`9.07%`) at `72.8%` Pass@1 | `4,258` resolved runs |
| **Effort-Failure Inversion** | **38.23%** of spend (`$875.25 / $2,289.59`) funds failed trajectories running `1.11x` to `1.48x` longer than resolved fixes across every model (`delta = 0.195`, `p < 1e-12`) | 11 models (`5,500` runs) |
| **Calibrated Early Stopping** | Model-calibrated caps (`alpha * median_resolved`) retain **94.32%** of baseline wins at `alpha = 2.00` while trimming `5.94%` pro-rata spend without penalizing verbose models | 11 models (`5,500` runs) |
| **Complementarity & Hard Core** | Mean pairwise agreement `kappa = 0.642`; oracle union reaches **88.4%** (`442/500`), while **11.6%** (`58/500`) remain unsolved by every model | `500` issues |

---

## Visual Highlights

| Cost-Accuracy Pareto Frontier (Figure 1) | Effort-Failure Inversion & Stopping Frontier (Figure 4) |
|---|---|
| ![Pareto Frontier](results/figures/fig1_pareto_frontier.png) | ![Effort and Stopping Frontier](results/figures/fig4_effort_failure_and_stopping.png) |

---

## Repository Structure

```text
swe-agent-failure-audit/
|-- src/
|   |-- 01_fetch_data.py        # Fetch SWE-bench Verified ground truth + S3/GitHub artifacts
|   |-- 02_analyze_patches.py   # AST/diff metrics, failure taxonomy, stats, step-cap simulations
|   |-- 03_generate_figures.py  # Generate 6 PNG + PDF figures
|   |-- 04_build_paper.py       # Compile paper.tex, references.bib, and paper.pdf
|   |-- 05_audit_paper.py       # Verify citations, figures, and metrics consistency
|   |-- 06_build_site.py        # Build static GitHub Pages showcase in docs/
|-- data/processed/
|   |-- full_audit_dataset.csv  # Normalized 6,000-row empirical dataset
|-- results/
|   |-- metrics.json            # Full machine-readable statistical summary
|   |-- tables/                 # Summary CSV tables (leaderboard, taxonomy, divergence, regressions)
|   |-- figures/                # 6 empirical figures (300 DPI PNG + vector PDF)
|-- paper/                      # paper.pdf, paper.tex, references.bib, fonts/
|-- docs/                       # Static GitHub Pages website (index.html, app.js, styles.css, data.json)
|-- CITATION.cff
|-- requirements.txt
```

---

## Reproduction

```bash
pip install -r requirements.txt
python src/01_fetch_data.py
python src/02_analyze_patches.py
python src/03_generate_figures.py
python src/04_build_paper.py
python src/05_audit_paper.py
python src/06_build_site.py
```

---

## Citation

```bibtex
@misc{lephoto2026beyondpass1,
  title={Beyond Pass@1: A Scaffold-Controlled Empirical Audit of Failure Modes, Structural Divergence, and Trajectory Economics in AI Software Engineering},
  author={Lephoto, Mbesa},
  year={2026},
  month={December},
  institution={Eduvos, Johannesburg, South Africa},
  url={https://github.com/ilikeapplesandbananas/swe-agent-failure-audit}
}
```
