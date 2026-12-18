"""Build static GitHub Pages project website in docs/ from verified empirical outputs."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
RES_DIR = ROOT_DIR / "results"
FIG_DIR = RES_DIR / "figures"
PAPER_DIR = ROOT_DIR / "paper"
DOCS_DIR = ROOT_DIR / "docs"
DOCS_FIG_DIR = DOCS_DIR / "figures"

SITE_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; object-src 'none'; base-uri 'self';">
  <title>Beyond Pass@1: Scaffold-Controlled Empirical Audit of SWE Coding Agents</title>
  <link rel="stylesheet" href="styles.css">
  <script src="app.js" defer></script>
</head>
<body>
  <header class="hero">
    <div class="container">
      <div class="eyebrow">Empirical Software Engineering &bull; SWE-bench Verified (mini-SWE-agent v2.0.0)</div>
      <h1>Beyond Pass@1: A Scaffold-Controlled Empirical Audit of Failure Modes, Structural Divergence, and Trajectory Economics in AI Software Engineering</h1>
      <div class="author-bar">
        <span><strong>Mbesa Lephoto</strong> &middot; BSc Information Technology (Software Engineering), Eduvos, Johannesburg, South Africa</span>
        <span><code>con-1522995-q3g8@vossie.net</code></span>
      </div>
      <div class="cta-row">
        <a class="btn btn-primary" href="paper.pdf" target="_blank" rel="noopener noreferrer">Read Paper (PDF)</a>
        <a class="btn btn-secondary" href="https://github.com/ilikeapplesandbananas/swe-agent-failure-audit" target="_blank" rel="noopener noreferrer">GitHub Repository</a>
        <a class="btn btn-secondary" href="https://scholar.google.com/citations?user=VQpqvJ4AAAAJ&amp;hl=en" target="_blank" rel="noopener noreferrer">Google Scholar</a>
        <a class="btn btn-secondary" href="#bibtex-section">Cite BibTeX</a>
      </div>
    </div>
  </header>

  <main class="container">
    <section class="summary-grid" aria-label="Headline Empirical Metrics">
      <article class="kpi-card">
        <div class="kpi-val" id="kpi-trajectories">6,000</div>
        <div class="kpi-label">Audited Trajectories</div>
        <div class="kpi-sub" id="kpi-resolved-sub">12 models &times; 500 tasks (70.97% resolved)</div>
      </article>
      <article class="kpi-card">
        <div class="kpi-val" id="kpi-apply">0 / 5,998</div>
        <div class="kpi-label">Patch Apply Failures</div>
        <div class="kpi-sub">39.21% targeted synthesis, 18.48% regressions</div>
      </article>
      <article class="kpi-card">
        <div class="kpi-val" id="kpi-divergence">15.52%</div>
        <div class="kpi-label">Diverging Resolved Fixes</div>
        <div class="kpi-sub" id="kpi-divergence-sub">661 of 4,258 patches; 120 zero-file overlap</div>
      </article>
      <article class="kpi-card">
        <div class="kpi-val" id="kpi-waste">38.23%</div>
        <div class="kpi-label">Spend on Failed Runs</div>
        <div class="kpi-sub" id="kpi-waste-sub">$875.25 of $2,289.59 (11 telemetry models)</div>
      </article>
    </section>

    <section class="card" id="abstract-section">
      <h2>Abstract</h2>
      <p>
        Headline Pass@1 scores on SWE-bench Verified obscure how frontier coding agents fail, how much compute goes to failed runs, and whether test-passing patches match human engineering discipline. Holding the bash-only harness fixed (<code>mini-SWE-agent v2.0.0</code>, single attempt) across 12 frontier models (8 proprietary, 4 open-weights) and all 500 SWE-bench Verified issues isolates model behavior across 6,000 real trajectories. Two models anchor the cost-accuracy Pareto frontier: GPT-5 Mini (56.2% at $23.60) and open-weights MiniMax 2.5 (75.8% at $36.64), matching Gemini 3 Flash ($177.98) and Claude 4.6 Opus (75.6%, $275.76) at 7.5x lower cost. Zero of 5,998 evaluated patches fail <code>git apply</code>; instead, 39.21% fail during targeted synthesis after exact production-file localization and 18.48% introduce regressions. Among 4,258 test-passing patches, 15.52% (661) structurally diverge from human commits, including 120 fixes touching zero gold files. Across 11 models with authentic per-instance telemetry (5,500 runs), 38.23% of spend funds failed trajectories running 1.11x to 1.48x longer than resolved fixes, while all 12 models fail on a shared 58-issue hard core (11.6%).
      </p>
    </section>

    <section class="card" id="leaderboard-section">
      <div class="section-head">
        <div>
          <h2>12-Model Scaffold-Controlled Leaderboard</h2>
          <p class="muted">Click any column header to sort or filter by release tier. Dagger (&dagger;) denotes cost-accuracy Pareto optimality.</p>
        </div>
        <div class="filter-group" role="group" aria-label="License filter">
          <button type="button" class="chip active" data-filter="All">All (12)</button>
          <button type="button" class="chip" data-filter="Proprietary">Proprietary (8)</button>
          <button type="button" class="chip" data-filter="Open-Weights">Open-Weights (4)</button>
        </div>
      </div>
      <div class="table-wrap">
        <table id="leaderboard-table">
          <thead>
            <tr>
              <th><button type="button" class="sort-btn" data-col="model_short">Model</button></th>
              <th>License</th>
              <th class="num"><button type="button" class="sort-btn" data-col="resolve_rate_pct">Pass@1</button></th>
              <th class="num"><button type="button" class="sort-btn" data-col="total_cost_usd">Total Spend</button></th>
              <th class="num"><button type="button" class="sort-btn" data-col="cost_per_resolved_usd">$/Resolved</button></th>
              <th class="num"><button type="button" class="sort-btn" data-col="mean_api_calls">Mean Calls</button></th>
              <th class="num"><button type="button" class="sort-btn" data-col="any_divergence_pct">Any Div. %</button></th>
              <th class="num"><button type="button" class="sort-btn" data-col="extreme_bloat_pct">&ge;3x Bloat %</button></th>
            </tr>
          </thead>
          <tbody id="leaderboard-body"></tbody>
        </table>
      </div>
      <p class="table-note">*GPT-5.2 Codex aggregate spend ($224.71) and mean calls (28.1) use verified <code>metadata.yaml</code> logs; per-instance telemetry curves reflect the 11 uncorrupted runs (N = 5,500).</p>
    </section>

    <section class="card" id="figures-section">
      <h2>Empirical Figures</h2>
      <div class="tab-bar" role="tablist" aria-label="Paper Figures">
        <button type="button" class="tab-btn active" data-fig="fig1">Fig 1: Pareto Frontier</button>
        <button type="button" class="tab-btn" data-fig="fig2">Fig 2: Failure Taxonomy</button>
        <button type="button" class="tab-btn" data-fig="fig3">Fig 3: Structural Divergence</button>
        <button type="button" class="tab-btn" data-fig="fig4">Fig 4: Effort &amp; Stopping</button>
        <button type="button" class="tab-btn" data-fig="fig5">Fig 5: Agreement &amp; Hard Core</button>
        <button type="button" class="tab-btn" data-fig="fig6">Fig 6: Predictors (OR)</button>
      </div>
      <div class="figure-viewer">
        <img id="active-figure-img" src="figures/fig1_pareto_frontier.png" alt="Cost-Accuracy Pareto Frontier">
        <p id="active-figure-caption" class="figure-caption"></p>
      </div>
    </section>

    <section class="card" id="stopping-section">
      <h2>Interactive Stopping-Policy Explorer (N = 5,500)</h2>
      <p class="muted">Compare static uniform step caps against model-calibrated multipliers anchored to each model's baseline resolved median.</p>
      <div class="explorer-grid">
        <div class="explorer-panel">
          <h3>Uniform Step Cap (<i>T</i><sub>max</sub>)</h3>
          <label for="uniform-slider">Step cap index: <strong id="uniform-label">T = 50</strong></label>
          <input id="uniform-slider" type="range" min="0" max="8" value="3" step="1">
          <div class="stat-pair"><span>Retained Resolutions</span><strong id="u-ret">59.32%</strong></div>
          <div class="stat-pair"><span>Effective Pass@1</span><strong id="u-pass">42.00%</strong></div>
          <div class="stat-pair"><span>API Calls Saved</span><strong id="u-calls">25.35%</strong></div>
          <div class="stat-pair"><span>Pro-Rata Spend Saved</span><strong id="u-cost">23.76%</strong></div>
        </div>
        <div class="explorer-panel">
          <h3>Model-Calibrated Cap (&alpha; &middot; Median Resolved)</h3>
          <label for="cal-slider">Multiplier index: <strong id="cal-label">&alpha; = 2.00x</strong></label>
          <input id="cal-slider" type="range" min="0" max="8" value="4" step="1">
          <div class="stat-pair"><span>Retained Resolutions</span><strong id="c-ret">94.32%</strong></div>
          <div class="stat-pair"><span>Effective Pass@1</span><strong id="c-pass">66.78%</strong></div>
          <div class="stat-pair"><span>API Calls Saved</span><strong id="c-calls">4.37%</strong></div>
          <div class="stat-pair"><span>Pro-Rata Spend Saved</span><strong id="c-cost">5.94%</strong></div>
        </div>
      </div>
    </section>

    <section class="card" id="cases-section">
      <h2>Qualitative Side-by-Side Diff Case Studies</h2>
      <div class="tab-bar" role="tablist" aria-label="Case Studies">
        <button type="button" class="tab-btn active" data-case="0">Case 1: Zero File Overlap (django-13297)</button>
        <button type="button" class="tab-btn" data-case="1">Case 2: 60.5x Bloat (sphinx-8621)</button>
      </div>
      <div id="case-meta" class="case-meta"></div>
      <div class="diff-grid">
        <div class="diff-box">
          <div class="diff-head" id="diff-gold-head">Human Gold Patch</div>
          <pre id="diff-gold-pre"></pre>
        </div>
        <div class="diff-box">
          <div class="diff-head" id="diff-agent-head">Agent Patch</div>
          <pre id="diff-agent-pre"></pre>
        </div>
      </div>
    </section>

    <section class="card" id="bibtex-section">
      <div class="section-head">
        <h2>Citation (BibTeX)</h2>
        <button type="button" class="btn btn-small" id="copy-bib-btn">Copy BibTeX</button>
      </div>
      <pre id="bibtex-block" class="bib-pre">@misc{lephoto2026beyondpass1,
  title={Beyond Pass@1: A Scaffold-Controlled Empirical Audit of Failure Modes, Structural Divergence, and Trajectory Economics in AI Software Engineering},
  author={Lephoto, Mbesa},
  year={2026},
  month={December},
  institution={Eduvos, Johannesburg, South Africa},
  url={https://github.com/ilikeapplesandbananas/swe-agent-failure-audit}
}</pre>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container">
      <span>Mbesa Lephoto &middot; Eduvos, Johannesburg, South Africa &middot; <a href="https://github.com/ilikeapplesandbananas/swe-agent-failure-audit" target="_blank" rel="noopener noreferrer">GitHub Source &amp; Data</a></span>
    </div>
  </footer>
</body>
</html>
"""

SITE_CSS = """*, *::before, *::after { box-sizing: border-box; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  color: #1A202C;
  background: #F7F9FC;
  line-height: 1.55;
}
.container {
  max-width: 1120px;
  margin: 0 auto;
  padding: 0 20px;
}
.hero {
  background: linear-gradient(135deg, #0D1B2A 0%, #14558F 100%);
  color: #FFFFFF;
  padding: 40px 0 36px 0;
}
.eyebrow {
  font-size: 0.85rem;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: #BEE3F8;
  margin-bottom: 10px;
}
.hero h1 {
  font-family: Georgia, "Times New Roman", serif;
  font-size: clamp(1.5rem, 2.6vw, 2.2rem);
  line-height: 1.24;
  margin: 0 0 14px 0;
}
.author-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 12px 24px;
  font-size: 0.95rem;
  color: #E2E8F0;
  margin-bottom: 20px;
}
.author-bar code {
  background: rgba(255, 255, 255, 0.14);
  padding: 2px 7px;
  border-radius: 4px;
  color: #FFFFFF;
}
.cta-row {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}
.btn {
  display: inline-block;
  padding: 9px 16px;
  border-radius: 6px;
  font-weight: 600;
  font-size: 0.92rem;
  text-decoration: none;
  cursor: pointer;
  border: 1px solid transparent;
}
.btn-primary { background: #FFFFFF; color: #0D1B2A; }
.btn-primary:hover { background: #EDF2F7; }
.btn-secondary { background: rgba(255, 255, 255, 0.12); color: #FFFFFF; border-color: rgba(255, 255, 255, 0.3); }
.btn-secondary:hover { background: rgba(255, 255, 255, 0.22); }
.btn-small { padding: 6px 12px; font-size: 0.85rem; background: #14558F; color: #FFFFFF; }
.btn-small:hover { background: #0D3C66; }

main.container { padding-top: 26px; padding-bottom: 40px; }
.summary-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 14px;
  margin-bottom: 22px;
}
.kpi-card {
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  border-top: 3px solid #14558F;
  border-radius: 8px;
  padding: 16px 18px;
}
.kpi-val { font-size: 1.75rem; font-weight: 700; color: #0D1B2A; line-height: 1.15; }
.kpi-label { font-weight: 600; margin-top: 4px; color: #2D3748; }
.kpi-sub { font-size: 0.84rem; color: #4A5568; margin-top: 4px; }

.card {
  background: #FFFFFF;
  border: 1px solid #E2E8F0;
  border-radius: 8px;
  padding: 22px 24px;
  margin-bottom: 20px;
}
.card h2 {
  font-family: Georgia, "Times New Roman", serif;
  margin: 0 0 10px 0;
  font-size: 1.32rem;
  color: #0D1B2A;
}
.muted { color: #4A5568; font-size: 0.92rem; margin: 0 0 12px 0; }
.section-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 10px;
}
.filter-group, .tab-bar { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }
.chip, .tab-btn {
  background: #EDF2F7;
  color: #2D3748;
  border: 1px solid #CBD5E0;
  border-radius: 6px;
  padding: 6px 12px;
  font-size: 0.86rem;
  font-weight: 600;
  cursor: pointer;
}
.chip.active, .tab-btn.active {
  background: #14558F;
  color: #FFFFFF;
  border-color: #14558F;
}

.table-wrap { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; font-size: 0.9rem; }
th { text-align: left; border-bottom: 2px solid #14558F; padding: 8px 8px; color: #0D1B2A; white-space: nowrap; }
td { padding: 7px 8px; border-bottom: 1px solid #EDF2F7; }
th.num, td.num { text-align: right; font-variant-numeric: tabular-nums; }
tr.pareto-row { background: #EFF7F4; font-weight: 600; }
.sort-btn {
  background: none;
  border: none;
  padding: 0;
  font: inherit;
  font-weight: 700;
  color: inherit;
  cursor: pointer;
}
.sort-btn:hover { color: #14558F; text-decoration: underline; }
.table-note { font-size: 0.83rem; color: #4A5568; margin-top: 8px; }

.figure-viewer { text-align: center; }
.figure-viewer img { max-width: 100%; height: auto; border: 1px solid #E2E8F0; border-radius: 6px; }
.figure-caption { font-size: 0.9rem; color: #2D3748; text-align: left; margin-top: 10px; }

.explorer-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 16px;
}
.explorer-panel {
  background: #F8FAFC;
  border: 1px solid #CBD5E0;
  border-radius: 8px;
  padding: 16px;
}
.explorer-panel h3 { margin: 0 0 10px 0; font-size: 1.02rem; color: #0D1B2A; }
.explorer-panel input[type="range"] { width: 100%; margin: 8px 0 12px 0; }
.stat-pair { display: flex; justify-content: space-between; padding: 4px 0; border-bottom: 1px dashed #E2E8F0; font-size: 0.92rem; }

.case-meta { background: #F8FAFC; border-left: 3px solid #14558F; padding: 10px 14px; font-size: 0.91rem; margin-bottom: 12px; }
.diff-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 14px; }
.diff-box { border: 1px solid #CBD5E0; border-radius: 6px; background: #FAFCFF; overflow: hidden; }
.diff-head { background: #EDF2F7; padding: 7px 12px; font-weight: 700; font-size: 0.85rem; color: #0D1B2A; }
.diff-box pre, .bib-pre {
  margin: 0;
  padding: 12px;
  font-size: 0.8rem;
  line-height: 1.38;
  overflow-x: auto;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
}
.bib-pre { background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 6px; }
.site-footer { border-top: 1px solid #CBD5E0; padding: 18px 0; font-size: 0.88rem; color: #4A5568; text-align: center; }
"""

SITE_JS = """(function () {
  "use strict";

  const FIG_META = {
    fig1: {
      src: "figures/fig1_pareto_frontier.png",
      alt: "Cost-Accuracy Pareto Frontier Across 12 Models",
      caption: "Figure 1. Cost-accuracy Pareto frontier and trajectory efficiency across 12 frontier models under identical bash-only scaffolding (mini-SWE-agent v2.0.0). Marker color encodes median resolved production churn ratio."
    },
    fig2: {
      src: "figures/fig2_failure_taxonomy.png",
      alt: "Six-Category Failure Taxonomy",
      caption: "Figure 2. (A) Mutually exclusive six-category failure breakdown across all 12 models (n = 1,742 unresolved runs). (B) Pass@1 decay and failure shift toward partial localization and spillover across SWE-bench Verified difficulty tiers."
    },
    fig3: {
      src: "figures/fig3_structural_divergence.png",
      alt: "Structural Divergence Distributions and Heatmap",
      caption: "Figure 3. (A) Distribution of production line churn ratios across models against 1.0x gold parity and 3.0x bloat threshold. (B) Structural divergence heatmap illustrating the 2.7x bloat contrast between GPT-5.2 High (24.45%) and GPT-5.2 Codex (9.07%)."
    },
    fig4: {
      src: "figures/fig4_effort_failure_and_stopping.png",
      alt: "Effort-Failure Inversion and Step-Cap Frontier",
      caption: "Figure 4. (A) Universal effort-failure inversion across all 11 authentic-telemetry models (N = 5,500). (B) Counterfactual step-cap frontier comparing uniform step ceilings against the model-calibrated multiplier curve."
    },
    fig5: {
      src: "figures/fig5_model_agreement_and_hardcore.png",
      alt: "Inter-Model Agreement and Universal Hard Core",
      caption: "Figure 5. (A) Pairwise Cohen's kappa agreement matrix (mean = 0.642). (B) Task solve-count histogram showing the 88.4% oracle union (442/500) and the 58-issue universal hard core (11.6%)."
    },
    fig6: {
      src: "figures/fig6_failure_predictors.png",
      alt: "Multivariable Logistic Regression Predictors",
      caption: "Figure 6. Standardized multivariable logistic regression odds ratios (95% Wald CIs) for Model A (unresolved failure, CV AUC = 0.7663) and Model B (structural divergence, CV AUC = 0.7595)."
    }
  };

  let state = {
    data: null,
    filter: "All",
    sortCol: "resolve_rate_pct",
    sortAsc: false
  };

  function makeCell(text, isNum) {
    const td = document.createElement("td");
    td.textContent = text;
    if (isNum) td.className = "num";
    return td;
  }

  function renderLeaderboard() {
    if (!state.data) return;
    const tbody = document.getElementById("leaderboard-body");
    tbody.replaceChildren();

    let rows = state.data.leaderboard.slice();
    if (state.filter !== "All") {
      rows = rows.filter((r) => r.license_tier === state.filter);
    }

    rows.sort((a, b) => {
      const va = a[state.sortCol];
      const vb = b[state.sortCol];
      if (typeof va === "string") {
        return state.sortAsc ? va.localeCompare(vb) : vb.localeCompare(va);
      }
      return state.sortAsc ? va - vb : vb - va;
    });

    for (const r of rows) {
      const tr = document.createElement("tr");
      if (r.is_pareto_optimal) tr.className = "pareto-row";
      const label = r.is_pareto_optimal ? r.model_short + " \u2020" : r.model_short;
      const callsTxt = r.has_authentic_per_instance_telemetry ? r.mean_api_calls.toFixed(1) : r.mean_api_calls.toFixed(1) + "*";
      tr.appendChild(makeCell(label, false));
      tr.appendChild(makeCell(r.license_tier, false));
      tr.appendChild(makeCell(r.resolve_rate_pct.toFixed(1) + "% (" + r.resolved_count + ")", true));
      tr.appendChild(makeCell("$" + r.total_cost_usd.toFixed(2), true));
      tr.appendChild(makeCell("$" + r.cost_per_resolved_usd.toFixed(3), true));
      tr.appendChild(makeCell(callsTxt, true));
      tr.appendChild(makeCell(r.any_divergence_pct.toFixed(2) + "%", true));
      tr.appendChild(makeCell(r.extreme_bloat_pct.toFixed(2) + "%", true));
      tbody.appendChild(tr);
    }
  }

  function renderStopping(uniformIdx, calIdx) {
    if (!state.data) return;
    const uList = state.data.uniform_caps;
    const cList = state.data.calibrated_caps;
    const u = uList[uniformIdx];
    const c = cList[calIdx];

    if (u) {
      document.getElementById("uniform-label").textContent = u.t_max > 1000 ? "Uncapped" : "T = " + u.t_max;
      document.getElementById("u-ret").textContent = u.resolve_retention_pct.toFixed(2) + "% (" + u.retained_resolved_count + ")";
      document.getElementById("u-pass").textContent = u.retained_resolve_rate_pct.toFixed(2) + "%";
      document.getElementById("u-calls").textContent = u.api_calls_saved_pct.toFixed(2) + "%";
      document.getElementById("u-cost").textContent = u.pro_rata_cost_saved_pct.toFixed(2) + "%";
    }
    if (c) {
      document.getElementById("cal-label").textContent = "\u03b1 = " + Number(c.alpha).toFixed(2) + "x (caps " + c.min_cap_calls + "-" + c.max_cap_calls + ")";
      document.getElementById("c-ret").textContent = c.resolve_retention_pct.toFixed(2) + "% (" + c.retained_resolved_count + ")";
      document.getElementById("c-pass").textContent = c.retained_resolve_rate_pct.toFixed(2) + "%";
      document.getElementById("c-calls").textContent = c.api_calls_saved_pct.toFixed(2) + "%";
      document.getElementById("c-cost").textContent = c.pro_rata_cost_saved_pct.toFixed(2) + "%";
    }
  }

  function renderCase(idx) {
    if (!state.data) return;
    const c = state.data.case_studies[idx];
    if (!c) return;
    document.getElementById("case-meta").textContent =
      c.instance_id + " (" + c.model_short + ", " + c.api_calls + " calls, $" + c.cost_usd.toFixed(4) +
      ") | Gold prod churn: " + c.gold_prod_churn + " lines (" + c.gold_prod_files.join(", ") +
      ") vs. Agent prod churn: " + c.agent_prod_churn + " lines (" + c.agent_prod_files.join(", ") + ")";
    document.getElementById("diff-gold-head").textContent = "Human Gold Patch (" + c.gold_prod_files.join(", ") + ")";
    document.getElementById("diff-agent-head").textContent = "Agent Patch (" + c.agent_prod_files.join(", ") + ")";
    document.getElementById("diff-gold-pre").textContent = c.gold_patch_excerpt;
    document.getElementById("diff-agent-pre").textContent = c.patch_excerpt;
  }

  function bindEvents() {
    document.querySelectorAll(".chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".chip").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.filter = btn.getAttribute("data-filter") || "All";
        renderLeaderboard();
      });
    });

    document.querySelectorAll(".sort-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const col = btn.getAttribute("data-col");
        if (state.sortCol === col) {
          state.sortAsc = !state.sortAsc;
        } else {
          state.sortCol = col;
          state.sortAsc = col === "model_short";
        }
        renderLeaderboard();
      });
    });

    document.querySelectorAll("[data-fig]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-fig]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        const key = btn.getAttribute("data-fig");
        const meta = FIG_META[key];
        if (meta) {
          const img = document.getElementById("active-figure-img");
          img.src = meta.src;
          img.alt = meta.alt;
          document.getElementById("active-figure-caption").textContent = meta.caption;
        }
      });
    });

    const uSlider = document.getElementById("uniform-slider");
    const cSlider = document.getElementById("cal-slider");
    const syncSliders = () => renderStopping(Number(uSlider.value), Number(cSlider.value));
    uSlider.addEventListener("input", syncSliders);
    cSlider.addEventListener("input", syncSliders);

    document.querySelectorAll("[data-case]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-case]").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        renderCase(Number(btn.getAttribute("data-case")));
      });
    });

    document.getElementById("copy-bib-btn").addEventListener("click", async () => {
      const txt = document.getElementById("bibtex-block").textContent;
      const btn = document.getElementById("copy-bib-btn");
      try {
        await navigator.clipboard.writeText(txt);
        btn.textContent = "Copied";
        setTimeout(() => { btn.textContent = "Copy BibTeX"; }, 1800);
      } catch (_err) {
        btn.textContent = "Select & Copy";
      }
    });
  }

  document.addEventListener("DOMContentLoaded", async () => {
    bindEvents();
    document.getElementById("active-figure-caption").textContent = FIG_META.fig1.caption;
    const resp = await fetch("data.json", { cache: "no-store" });
    state.data = await resp.json();

    const uSlider = document.getElementById("uniform-slider");
    const cSlider = document.getElementById("cal-slider");
    uSlider.max = String(state.data.uniform_caps.length - 1);
    uSlider.value = String(Math.min(4, state.data.uniform_caps.length - 1));
    cSlider.max = String(state.data.calibrated_caps.length - 1);
    cSlider.value = String(Math.min(4, state.data.calibrated_caps.length - 1));

    renderLeaderboard();
    renderStopping(Number(uSlider.value), Number(cSlider.value));
    renderCase(0);
  });
})();
"""


def main() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_FIG_DIR.mkdir(parents=True, exist_ok=True)

    metrics = json.loads((RES_DIR / "metrics.json").read_text(encoding="utf-8"))
    t3_map = {r["model_short"]: r for r in metrics["table3_structural_divergence"]}

    leaderboard = []
    for r in metrics["table1_leaderboard"]:
        t3 = t3_map[r["model_short"]]
        leaderboard.append({
            "model_short": r["model_short"],
            "license_tier": r["license_tier"],
            "has_authentic_per_instance_telemetry": bool(r["has_authentic_per_instance_telemetry"]),
            "resolved_count": int(r["resolved_count"]),
            "resolve_rate_pct": float(r["resolve_rate_pct"]),
            "total_cost_usd": float(r["total_cost_usd"]),
            "cost_per_resolved_usd": float(r["cost_per_resolved_usd"]),
            "mean_api_calls": float(r["mean_api_calls"]),
            "is_pareto_optimal": bool(r["is_pareto_optimal"]),
            "any_divergence_pct": float(t3["any_divergence_pct"]),
            "extreme_bloat_pct": float(t3["extreme_bloat_pct"]),
        })

    uniform_caps = [r for r in metrics["step_cap_simulation_pooled"] if r["t_max"] >= 20]
    calibrated_caps = metrics["calibrated_step_cap_pooled"]
    cases = metrics["case_studies"][:2]

    site_data = {
        "leaderboard": leaderboard,
        "uniform_caps": uniform_caps,
        "calibrated_caps": calibrated_caps,
        "case_studies": cases,
    }

    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")
    (DOCS_DIR / "data.json").write_text(json.dumps(site_data, indent=2), encoding="utf-8")
    (DOCS_DIR / "index.html").write_text(SITE_HTML, encoding="utf-8")
    (DOCS_DIR / "styles.css").write_text(SITE_CSS, encoding="utf-8")
    (DOCS_DIR / "app.js").write_text(SITE_JS, encoding="utf-8")

    shutil.copy2(PAPER_DIR / "paper.pdf", DOCS_DIR / "paper.pdf")
    for png in sorted(FIG_DIR.glob("*.png")):
        shutil.copy2(png, DOCS_FIG_DIR / png.name)

    print(f"[DONE] Built static GitHub Pages site in {DOCS_DIR}")


if __name__ == "__main__":
    main()
