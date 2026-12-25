"""Build static GitHub Pages research website in docs/ from verified empirical metrics."""

from __future__ import annotations

import html
import json
import re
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
  <meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; style-src 'self'; font-src 'self'; script-src 'self'; object-src 'none'; base-uri 'self';">
  <title>Beyond Pass@1: Scaffold-Controlled Empirical Audit of AI Software Engineering Agents</title>
<!-- SCHOLAR_META -->
  <link rel="stylesheet" href="styles.css">
  <script src="app.js" defer></script>
</head>
<body>
  <header class="masthead">
    <div class="container">
      <div class="masthead-bar">
        <span class="kicker">RESEARCH PREPRINT</span>
        <span class="kicker-muted">DECEMBER 2026</span>
      </div>
      <div class="rule rule-accent"></div>
    </div>
  </header>

  <main>
    <section class="hero">
      <div class="container hero-inner">
        <div class="title-stack">
          <h1 class="display-lead">Beyond Pass@1:</h1>
          <p class="display-sub">Scaffold-Controlled Empirical Audit of AI Software Engineering Agents</p>
        </div>

        <div class="byline">
          <div class="author-name">Mbesa Lephoto</div>
          <div class="author-affil">BSc Information Technology (Software Engineering), Eduvos, Johannesburg, South Africa</div>
          <div class="author-email"><a href="mailto:con-1522995-q3g8@vossie.net">con-1522995-q3g8@vossie.net</a></div>
        </div>

        <nav class="btn-row" aria-label="Project resources">
          <a class="btn btn-outline" href="https://github.com/ilikeapplesandbananas/swe-agent-failure-audit" target="_blank" rel="noopener noreferrer">GitHub Repo &#8599;</a>
          <a class="btn btn-wine" href="paper.pdf" target="_blank" rel="noopener noreferrer">Paper PDF &#8599;</a>
          <a class="btn btn-outline" href="https://github.com/ilikeapplesandbananas/swe-agent-failure-audit/blob/main/data/processed/full_audit_dataset.csv" target="_blank" rel="noopener noreferrer">Dataset &#8599;</a>
          <a class="btn btn-outline" href="https://scholar.google.com/citations?user=VQpqvJ4AAAAJ&amp;hl=en" target="_blank" rel="noopener noreferrer">Google Scholar &#8599;</a>
        </nav>
      </div>
    </section>

    <section class="band" id="overview">
      <div class="container">
        <div class="rule rule-hairline"></div>
        <div class="overview-grid">
          <div class="overview-copy">
            <div class="section-eyebrow">01 / THE STUDY</div>
            <h2>Overview</h2>
            <p>
              Single-attempt Pass@1 scores on SWE-bench Verified leave open how coding agents fail, what share of compute funds failed runs, and whether test-passing patches match human engineering discipline. This study holds the scaffold fixed (<code>mini-SWE-agent v2.0.0</code>, single-attempt bash-only harness) across 12 frontier models (8 proprietary, 4 open-weights) and all 500 SWE-bench Verified issues (6,000 trajectories).
            </p>
          </div>
          <aside class="study-card" aria-label="Study design">
            <div class="study-card-head">STUDY DESIGN</div>
            <div class="rule rule-hairline"></div>
            <div class="kv-row"><span>Benchmark</span><strong>SWE-bench Verified</strong></div>
            <div class="rule rule-hairline"></div>
            <div class="kv-row"><span>Scaffold</span><strong>mini-SWE-agent v2.0.0</strong></div>
            <div class="rule rule-hairline"></div>
            <div class="kv-row"><span>Protocol</span><strong>Single-attempt, bash-only</strong></div>
            <div class="rule rule-hairline"></div>
            <div class="kv-row"><span>Coverage</span><strong>12 models &times; 500 issues</strong></div>
          </aside>
        </div>
      </div>
    </section>

    <section class="band" id="results">
      <div class="container">
        <div class="rule rule-hairline"></div>
        <div class="section-body">
          <div class="section-eyebrow">02 / RESULTS</div>
          <h2>Key Empirical Findings</h2>
          <div class="editorial-table-wrap">
            <table class="editorial-table">
              <thead>
                <tr>
                  <th class="col-dim">Dimension</th>
                  <th class="col-res">Core Result</th>
                  <th class="col-scope">Scope</th>
                </tr>
              </thead>
              <tbody>
                <tr class="row-alt">
                  <td class="dim-cell">Cost-Accuracy Pareto Frontier</td>
                  <td class="res-cell"><strong>GPT-5 Mini (56.2%, $23.60) and open-weights MiniMax 2.5 (75.8%, $36.64) anchor the empirical frontier.</strong> MiniMax 2.5 matches Claude 4.6 Opus (75.6%, $275.76) at 7.5&times; lower spend.</td>
                  <td class="scope-cell">12 models<br>6,000 runs</td>
                </tr>
                <tr>
                  <td class="dim-cell">Six-Category Failure Taxonomy</td>
                  <td class="res-cell"><strong>0 / 5,998 evaluated patches fail git apply.</strong> Of unresolved runs, <strong>39.21% fail at targeted synthesis (J = 1.0)</strong>, 21.76% show partial localization or spillover, 18.48% induce regressions (162/322 pass all target tests), and 15.56% miss all gold files.</td>
                  <td class="scope-cell">1,742 unresolved runs</td>
                </tr>
                <tr class="row-alt">
                  <td class="dim-cell">Structural Divergence</td>
                  <td class="res-cell"><strong>15.52% (661) of resolved patches diverge structurally:</strong> 8.92% extreme bloat (&ge;3&times;), 8.06% spillover, 15.85% defensive excess, and <strong>2.82% (120 patches)</strong> with zero gold file overlap. At 72.8% Pass@1, GPT-5.2 High shows 24.45% bloat versus 9.07% for Codex.</td>
                  <td class="scope-cell">4,258 resolved runs</td>
                </tr>
                <tr>
                  <td class="dim-cell">Effort-Failure Inversion</td>
                  <td class="res-cell"><strong>38.23% of spend ($875.25 / $2,289.59) funds failed trajectories</strong> that run <strong>1.11&times; to 1.48&times;</strong> longer than resolved fixes across every model with per-instance telemetry (pooled Cliff's &delta; = 0.195, p &lt; 10<sup>&minus;12</sup>).</td>
                  <td class="scope-cell">11 models<br>5,500 runs</td>
                </tr>
                <tr class="row-alt">
                  <td class="dim-cell">Calibrated Early Stopping</td>
                  <td class="res-cell">Model-calibrated caps (&alpha; &times; each model's median for resolved runs) retain <strong>94.32% of baseline wins at &alpha; = 2.00</strong> while trimming <strong>5.94% of pro-rata spend</strong>.</td>
                  <td class="scope-cell">11 models<br>5,500 runs</td>
                </tr>
                <tr>
                  <td class="dim-cell">Complementarity &amp; Hard Core</td>
                  <td class="res-cell">Mean pairwise agreement is &kappa; = 0.642. The oracle union reaches <strong>88.4% (442/500)</strong>, while <strong>11.6% (58/500)</strong> remain unsolved by every model.</td>
                  <td class="scope-cell">500 issues</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    <section class="band" id="interactive">
      <div class="container">
        <div class="rule rule-hairline"></div>
        <div class="section-body">
          <div class="section-eyebrow">03 / INTERACTIVE EXPLORER</div>
          <div class="section-head">
            <div>
              <h2>Leaderboard, Figures &amp; Stopping Policies</h2>
              <p class="section-sub">Sort columns, filter Proprietary vs. Open-Weights models, inspect all 6 figures, and compare Uniform vs. Calibrated stopping thresholds.</p>
            </div>
            <div class="filter-group" role="group" aria-label="License filter">
              <button type="button" class="chip active" data-filter="All">All (12)</button>
              <button type="button" class="chip" data-filter="Proprietary">Proprietary (8)</button>
              <button type="button" class="chip" data-filter="Open-Weights">Open-Weights (4)</button>
            </div>
          </div>

          <div class="editorial-table-wrap">
            <table class="data-table" id="leaderboard-table">
              <thead>
                <tr>
                  <th><button type="button" class="sort-btn" data-col="model_short">Model</button></th>
                  <th>License</th>
                  <th class="num"><button type="button" class="sort-btn" data-col="resolve_rate_pct">Pass@1</button></th>
                  <th class="num"><button type="button" class="sort-btn" data-col="total_cost_usd">Total Spend</button></th>
                  <th class="num"><button type="button" class="sort-btn" data-col="cost_per_resolved_usd">$/Resolved</button></th>
                  <th class="num"><button type="button" class="sort-btn" data-col="mean_api_calls">Mean Calls</button></th>
                  <th class="num"><button type="button" class="sort-btn" data-col="any_divergence_pct">Any Div. %</button></th>
                  <th class="num"><button type="button" class="sort-btn" data-col="extreme_bloat_pct">&ge;3&times; Bloat %</button></th>
                </tr>
              </thead>
              <tbody id="leaderboard-body"></tbody>
            </table>
          </div>
          <p class="table-note">*GPT-5.2 Codex aggregate spend ($224.71) and mean calls (28.1) use verified <code>metadata.yaml</code> logs; dagger (&dagger;) marks cost-accuracy Pareto optimality.</p>

          <div class="sub-panel">
            <h3>Empirical Figures</h3>
            <div class="tab-bar" role="tablist" aria-label="Paper Figures">
              <button type="button" class="tab-btn active" data-fig="fig1">Fig 1: Pareto Frontier</button>
              <button type="button" class="tab-btn" data-fig="fig2">Fig 2: Failure Taxonomy</button>
              <button type="button" class="tab-btn" data-fig="fig3">Fig 3: Structural Divergence</button>
              <button type="button" class="tab-btn" data-fig="fig4">Fig 4: Effort &amp; Stopping</button>
              <button type="button" class="tab-btn" data-fig="fig5">Fig 5: Agreement &amp; Hard Core</button>
              <button type="button" class="tab-btn" data-fig="fig6">Fig 6: Predictors (OR)</button>
            </div>
            <div class="figure-frame">
              <img id="active-figure-img" src="figures/fig1_pareto_frontier.png" alt="Cost-Accuracy Pareto Frontier">
              <p id="active-figure-caption" class="figure-caption"></p>
            </div>
          </div>

          <div class="sub-panel">
            <h3>Uniform vs. Model-Calibrated Stopping Explorer (N = 5,500)</h3>
            <div class="explorer-grid">
              <div class="explorer-card">
                <h4>Uniform Step Cap (<i>T</i><sub>max</sub>)</h4>
                <label for="uniform-slider">Selected threshold: <strong id="uniform-label">T = 50</strong></label>
                <input id="uniform-slider" type="range" min="0" max="8" value="4" step="1">
                <div class="kv-row"><span>Retained Resolutions</span><strong id="u-ret">59.32%</strong></div>
                <div class="kv-row"><span>Effective Pass@1</span><strong id="u-pass">42.00%</strong></div>
                <div class="kv-row"><span>API Calls Saved</span><strong id="u-calls">25.35%</strong></div>
                <div class="kv-row"><span>Pro-Rata Spend Saved</span><strong id="u-cost">23.76%</strong></div>
              </div>
              <div class="explorer-card">
                <h4>Calibrated Multiplier (&alpha; &times; Median Resolved)</h4>
                <label for="cal-slider">Selected multiplier: <strong id="cal-label">&alpha; = 2.00&times;</strong></label>
                <input id="cal-slider" type="range" min="0" max="8" value="4" step="1">
                <div class="kv-row"><span>Retained Resolutions</span><strong id="c-ret">94.32%</strong></div>
                <div class="kv-row"><span>Effective Pass@1</span><strong id="c-pass">66.78%</strong></div>
                <div class="kv-row"><span>API Calls Saved</span><strong id="c-calls">4.37%</strong></div>
                <div class="kv-row"><span>Pro-Rata Spend Saved</span><strong id="c-cost">5.94%</strong></div>
              </div>
            </div>
          </div>

          <div class="sub-panel">
            <h3>Side-by-Side Diff Case Studies</h3>
            <div class="tab-bar" role="tablist" aria-label="Case Studies">
              <button type="button" class="tab-btn active" data-case="0">Case 1: Zero File Overlap (django-13297)</button>
              <button type="button" class="tab-btn" data-case="1">Case 2: 60.5&times; Bloat (sphinx-8621)</button>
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
          </div>
        </div>
      </div>
    </section>

    <section class="band" id="materials">
      <div class="container">
        <div class="rule rule-hairline"></div>
        <div class="materials-bar">
          <div class="materials-copy">
            <div class="section-eyebrow">04 / PUBLICATION MATERIALS</div>
            <h2 class="materials-title">Full preprint</h2>
            <p class="materials-sub">17 pages, with LaTeX source and a BibTeX bibliography.</p>
          </div>
          <div class="btn-row">
            <a class="btn btn-wine" href="paper.pdf" target="_blank" rel="noopener noreferrer">Paper PDF &#8599;</a>
            <a class="btn btn-outline" href="paper.tex" target="_blank" rel="noopener noreferrer">LaTeX source &#8599;</a>
            <a class="btn btn-outline" href="references.bib" target="_blank" rel="noopener noreferrer">BibTeX &#8599;</a>
          </div>
        </div>

        <div class="bibtex-wrap">
          <div class="bibtex-head">
            <span>CITATION (BIBTEX)</span>
            <button type="button" class="btn btn-outline btn-compact" id="copy-bib-btn">Copy BibTeX</button>
          </div>
          <pre id="bibtex-block" class="bib-pre">@misc{lephoto2026beyondpass1,
  title={Beyond Pass@1: A Scaffold-Controlled Empirical Audit of Failure Modes, Structural Divergence, and Trajectory Economics in AI Software Engineering},
  author={Lephoto, Mbesa},
  year={2026},
  month={December},
  institution={Eduvos, Johannesburg, South Africa},
  url={https://github.com/ilikeapplesandbananas/swe-agent-failure-audit}
}</pre>
        </div>
      </div>
    </section>
  </main>

  <footer class="pub-footer">
    <div class="container footer-bar">
      <span>Mbesa Lephoto &middot; Eduvos, Johannesburg, South Africa</span>
      <a href="https://github.com/ilikeapplesandbananas/swe-agent-failure-audit" target="_blank" rel="noopener noreferrer">GitHub repository &#8599;</a>
    </div>
  </footer>
</body>
</html>
"""

SITE_CSS = """@font-face {
  font-family: 'Newsreader';
  src: url('fonts/newsreader-400.woff2') format('woff2');
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: 'Newsreader';
  src: url('fonts/newsreader-500.woff2') format('woff2');
  font-weight: 500;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: 'Inter';
  src: url('fonts/inter-400.woff2') format('woff2');
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: 'Inter';
  src: url('fonts/inter-500.woff2') format('woff2');
  font-weight: 500;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: 'Inter';
  src: url('fonts/inter-600.woff2') format('woff2');
  font-weight: 600;
  font-style: normal;
  font-display: swap;
}
@font-face {
  font-family: 'Inter';
  src: url('fonts/inter-700.woff2') format('woff2');
  font-weight: 700;
  font-style: normal;
  font-display: swap;
}

*, *::before, *::after { box-sizing: border-box; }

:root {
  --bg: #F9F5ED;
  --surface: #F1E9DF;
  --row-alt: #F6EFE6;
  --wine: #702D43;
  --wine-dark: #572033;
  --ink: #28211E;
  --muted: #61534C;
  --rule: #D8CABD;
  --cream: #FFF9F2;
}

body {
  margin: 0;
  background: var(--bg);
  color: var(--ink);
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  line-height: 1.55;
  -webkit-font-smoothing: antialiased;
}

.container {
  max-width: 1104px;
  margin: 0 auto;
  padding: 0 24px;
}

.rule {
  width: 100%;
  height: 1px;
}
.rule-accent { background: var(--wine); }
.rule-hairline { background: var(--rule); }

/* Masthead */
.masthead-bar {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  padding: 24px 0 21px 0;
}
.kicker, .section-eyebrow, .study-card-head {
  font-family: 'Inter', sans-serif;
  font-weight: 700;
  font-size: 11px;
  line-height: 16px;
  letter-spacing: 1.55px;
  color: var(--wine);
  text-transform: uppercase;
}
.kicker-muted {
  font-family: 'Inter', sans-serif;
  font-weight: 700;
  font-size: 11px;
  line-height: 16px;
  letter-spacing: 1.55px;
  color: var(--muted);
  text-transform: uppercase;
}

/* Hero */
.hero-inner {
  padding-top: 50px;
  padding-bottom: 45px;
  display: flex;
  flex-direction: column;
  gap: 21px;
}
.title-stack {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.display-lead {
  margin: 0;
  font-family: 'Newsreader', Georgia, serif;
  font-weight: 500;
  font-size: clamp(38px, 5.7vw, 82px);
  line-height: 1.07;
  letter-spacing: -0.025em;
  color: var(--wine);
}
.display-sub {
  margin: 0;
  max-width: 760px;
  font-family: 'Newsreader', Georgia, serif;
  font-weight: 400;
  font-size: clamp(26px, 3.5vw, 50px);
  line-height: 1.06;
  letter-spacing: -0.013em;
  color: var(--ink);
}
.byline {
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.author-name {
  font-weight: 700;
  font-size: 17px;
  line-height: 24px;
  color: var(--ink);
}
.author-affil {
  font-weight: 400;
  font-size: 14px;
  line-height: 21px;
  color: var(--muted);
}
.author-email a {
  font-weight: 500;
  font-size: 13px;
  line-height: 20px;
  color: var(--wine);
  text-decoration: none;
}
.author-email a:hover { text-decoration: underline; }

.btn-row {
  display: flex;
  flex-wrap: wrap;
  gap: 9px;
}
.btn {
  display: inline-flex;
  align-items: center;
  padding: 11px 15px;
  border-radius: 4px;
  font-family: 'Inter', sans-serif;
  font-weight: 600;
  font-size: 13px;
  line-height: 20px;
  text-decoration: none;
  cursor: pointer;
  transition: background-color 0.15s ease, border-color 0.15s ease;
}
.btn-wine {
  background: var(--wine);
  color: var(--cream);
  border: 1px solid var(--wine);
}
.btn-wine:hover { background: var(--wine-dark); border-color: var(--wine-dark); }
.btn-outline {
  background: transparent;
  color: var(--ink);
  border: 1px solid var(--rule);
}
.btn-outline:hover { background: var(--surface); border-color: var(--muted); }
.btn-compact { padding: 6px 12px; font-size: 12px; }

/* Overview */
.overview-grid {
  padding: 36px 0 40px 0;
  display: grid;
  grid-template-columns: minmax(0, 1fr) 325px;
  gap: 67px;
  align-items: start;
}
.overview-copy {
  display: flex;
  flex-direction: column;
  gap: 9px;
}
.overview-copy h2, .section-body h2 {
  margin: 0;
  font-family: 'Newsreader', Georgia, serif;
  font-weight: 500;
  font-size: 43px;
  line-height: 48px;
  color: var(--ink);
}
.overview-copy p {
  margin: 0;
  font-size: 17px;
  line-height: 28px;
  color: var(--ink);
}
.overview-copy code, .table-note code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 0.9em;
  background: var(--surface);
  padding: 1px 5px;
  border-radius: 3px;
}

.study-card {
  background: var(--surface);
  border-radius: 4px;
  padding: 17px 18px;
  display: flex;
  flex-direction: column;
  gap: 13px;
}
.kv-row {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 10px;
  font-size: 12px;
  line-height: 18px;
}
.kv-row span { color: var(--muted); font-weight: 500; }
.kv-row strong { color: var(--ink); font-weight: 600; text-align: right; }

/* Editorial Findings Table */
.section-body {
  padding: 36px 0 40px 0;
  display: flex;
  flex-direction: column;
  gap: 17px;
}
.editorial-table-wrap { overflow-x: auto; width: 100%; }
.editorial-table {
  width: 100%;
  border-collapse: collapse;
}
.editorial-table thead th {
  background: var(--wine);
  color: var(--cream);
  font-weight: 700;
  font-size: 11px;
  line-height: 17px;
  letter-spacing: 0.9px;
  text-transform: uppercase;
  text-align: left;
  padding: 12px 18px;
}
.editorial-table tbody tr { border-bottom: 1px solid var(--rule); }
.editorial-table tbody tr.row-alt { background: var(--row-alt); }
.editorial-table td {
  padding: 16px 18px;
  vertical-align: top;
}
.col-dim { width: 225px; }
.col-scope { width: 175px; }
.dim-cell {
  font-family: 'Newsreader', Georgia, serif;
  font-weight: 500;
  font-size: 20px;
  line-height: 24px;
  color: var(--wine);
}
.res-cell {
  font-size: 14px;
  line-height: 23px;
  color: var(--ink);
}
.scope-cell {
  font-size: 12px;
  line-height: 19px;
  font-weight: 500;
  color: var(--muted);
}

/* Interactive Section */
.section-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-end;
  gap: 16px;
}
.section-sub {
  margin: 6px 0 0 0;
  font-size: 14px;
  color: var(--muted);
}
.filter-group, .tab-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.chip, .tab-btn {
  background: transparent;
  color: var(--ink);
  border: 1px solid var(--rule);
  border-radius: 4px;
  padding: 7px 13px;
  font-family: 'Inter', sans-serif;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}
.chip:hover, .tab-btn:hover { background: var(--surface); }
.chip.active, .tab-btn.active {
  background: var(--wine);
  color: var(--cream);
  border-color: var(--wine);
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}
.data-table thead th {
  background: var(--surface);
  color: var(--ink);
  font-weight: 700;
  font-size: 12px;
  text-align: left;
  padding: 10px 12px;
  border-top: 1px solid var(--wine);
  border-bottom: 1px solid var(--wine);
  white-space: nowrap;
}
.data-table td {
  padding: 9px 12px;
  border-bottom: 1px solid var(--rule);
}
.data-table tr.pareto-row {
  background: var(--row-alt);
  font-weight: 600;
}
.data-table th.num, .data-table td.num {
  text-align: right;
  font-variant-numeric: tabular-nums;
}
.sort-btn {
  background: none;
  border: none;
  padding: 0;
  font: inherit;
  font-weight: 700;
  color: inherit;
  cursor: pointer;
}
.sort-btn:hover { color: var(--wine); text-decoration: underline; }
.table-note { margin: 0; font-size: 12px; color: var(--muted); }

.sub-panel {
  margin-top: 14px;
  padding-top: 22px;
  border-top: 1px solid var(--rule);
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.sub-panel h3 {
  margin: 0;
  font-family: 'Newsreader', Georgia, serif;
  font-weight: 500;
  font-size: 26px;
  line-height: 32px;
  color: var(--ink);
}
.figure-frame {
  background: #FFFFFF;
  border: 1px solid var(--rule);
  border-radius: 4px;
  padding: 14px;
}
.figure-frame img {
  display: block;
  width: 100%;
  height: auto;
}
.figure-caption {
  margin: 10px 0 0 0;
  font-size: 13px;
  line-height: 20px;
  color: var(--muted);
}

.explorer-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(280px, 100%), 1fr));
  gap: 18px;
}
.explorer-card {
  background: var(--surface);
  border-radius: 4px;
  padding: 18px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.explorer-card h4 {
  margin: 0;
  font-family: 'Newsreader', Georgia, serif;
  font-weight: 500;
  font-size: 20px;
  color: var(--wine);
}
.explorer-card label { font-size: 13px; color: var(--muted); }
.explorer-card input[type="range"] {
  width: 100%;
  accent-color: var(--wine);
}

.case-meta {
  background: var(--surface);
  border-left: 3px solid var(--wine);
  padding: 10px 14px;
  font-size: 13px;
  color: var(--ink);
}
.diff-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(300px, 100%), 1fr));
  gap: 14px;
  align-items: start;
}
.diff-box {
  border: 1px solid var(--rule);
  border-radius: 4px;
  background: #FFFFFF;
  overflow: hidden;
}
.diff-head {
  background: var(--surface);
  padding: 8px 12px;
  font-size: 12px;
  font-weight: 700;
  color: var(--wine);
}
.diff-box pre {
  margin: 0;
  padding: 12px;
  font-size: 12px;
  line-height: 1.4;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  white-space: pre-wrap;
  overflow-wrap: break-word;
  max-height: 540px;
  overflow-y: auto;
}
.bib-pre {
  margin: 0;
  padding: 12px;
  font-size: 12px;
  line-height: 1.4;
  overflow-x: auto;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
}

/* Publication Materials */
.materials-bar {
  padding: 36px 0 28px 0;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
}
.materials-copy {
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.materials-title {
  margin: 0;
  font-family: 'Newsreader', Georgia, serif;
  font-weight: 500;
  font-size: 33px;
  line-height: 37px;
  color: var(--ink);
}
.materials-sub {
  margin: 0;
  font-size: 14px;
  line-height: 21px;
  color: var(--muted);
}
.bibtex-wrap {
  margin-bottom: 38px;
  background: var(--surface);
  border-radius: 4px;
  padding: 14px 16px;
}
.bibtex-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 1.2px;
  color: var(--wine);
  margin-bottom: 8px;
}
.bib-pre {
  background: var(--bg);
  border: 1px solid var(--rule);
  border-radius: 4px;
}

/* Footer */
.pub-footer {
  background: var(--wine);
  color: var(--cream);
}
.footer-bar {
  padding: 21px 24px;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  font-size: 13px;
  line-height: 20px;
}
.footer-bar span { font-weight: 500; }
.footer-bar a {
  color: var(--cream);
  font-weight: 600;
  text-decoration: none;
}
.footer-bar a:hover { text-decoration: underline; }

@media (max-width: 900px) {
  .overview-grid {
    grid-template-columns: 1fr;
    gap: 24px;
  }
  .data-table th:first-child,
  .data-table td:first-child {
    position: sticky;
    left: 0;
    z-index: 1;
    background: var(--bg);
    border-right: 1px solid var(--rule);
  }
  .data-table thead th:first-child {
    background: var(--surface);
    z-index: 2;
  }
  .data-table tr.pareto-row td:first-child {
    background: var(--row-alt);
  }
}

@media (max-width: 760px) {
  .hero-inner {
    padding-top: 34px;
    padding-bottom: 32px;
  }
  .overview-copy h2, .section-body h2 {
    font-size: 32px;
    line-height: 38px;
  }
  .editorial-table thead {
    display: none;
  }
  .editorial-table,
  .editorial-table tbody,
  .editorial-table tr,
  .editorial-table td {
    display: block;
    width: 100%;
  }
  .editorial-table tbody tr {
    padding: 16px;
    border-top: 1px solid var(--rule);
  }
  .editorial-table tbody tr:first-child {
    border-top: 2px solid var(--wine);
  }
  .editorial-table td {
    padding: 0;
  }
  .col-dim, .col-scope {
    width: auto;
  }
  .dim-cell {
    font-size: 19px;
    line-height: 24px;
    margin-bottom: 6px;
  }
  .res-cell {
    margin-bottom: 8px;
  }
  .scope-cell {
    font-size: 12px;
    line-height: 18px;
  }
}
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
      caption: "Figure 3. (A) Distribution of production line churn ratios across models against 1.0x gold parity and 3.0x bloat threshold. (B) Structural divergence heatmap showing the 2.7x bloat contrast between GPT-5.2 High (24.45%) and GPT-5.2 Codex (9.07%)."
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

  const state = {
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
    const u = state.data.uniform_caps[uniformIdx];
    const c = state.data.calibrated_caps[calIdx];

    if (u) {
      document.getElementById("uniform-label").textContent = u.t_max > 1000 ? "Uncapped" : "T = " + u.t_max;
      document.getElementById("u-ret").textContent = u.resolve_retention_pct.toFixed(2) + "% (" + u.retained_resolved_count + ")";
      document.getElementById("u-pass").textContent = u.retained_resolve_rate_pct.toFixed(2) + "%";
      document.getElementById("u-calls").textContent = u.api_calls_saved_pct.toFixed(2) + "%";
      document.getElementById("u-cost").textContent = u.pro_rata_cost_saved_pct.toFixed(2) + "%";
    }
    if (c) {
      document.getElementById("cal-label").textContent = "\u03b1 = " + Number(c.alpha).toFixed(2) + "\u00d7 (caps " + c.min_cap_calls + "-" + c.max_cap_calls + ")";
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
    const fmtLines = (n) => n + (Number(n) === 1 ? " line" : " lines");
    document.getElementById("case-meta").textContent =
      c.instance_id + " (" + c.model_short + ", " + c.api_calls + " calls, $" + c.cost_usd.toFixed(4) +
      ") | Gold prod churn: " + fmtLines(c.gold_prod_churn) + " (" + c.gold_prod_files.join(", ") +
      ") vs. Agent prod churn: " + fmtLines(c.agent_prod_churn) + " (" + c.agent_prod_files.join(", ") + ")";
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
        const meta = FIG_META[btn.getAttribute("data-fig")];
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


def _clean_latex(text: str) -> str:
    replacements = {
        r"{\'e}": "é", r"{\'E}": "É", r"{\'a}": "á", r"{\'o}": "ó",
        r"{\"u}": "ü", r"{\"o}": "ö", r"{\"a}": "ä", r"\`a": "à",
        "``": '"', "''": '"', "--": "-", "~": " ",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)
    text = text.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", text).strip()


def _parse_bibtex(bib_path: Path) -> list[dict[str, str]]:
    raw = bib_path.read_text(encoding="utf-8")
    entries: list[dict[str, str]] = []
    chunks = re.split(r"(?m)^@", raw)
    for chunk in chunks[1:]:
        header = re.match(r"(\w+)\s*\{\s*([^,]+),", chunk)
        if not header:
            continue
        fields: dict[str, str] = {"_key": header.group(2).strip(), "_type": header.group(1).lower()}
        pos = header.end()
        while pos < len(chunk):
            m = re.match(r"\s*(\w+)\s*=\s*", chunk[pos:])
            if not m:
                break
            name = m.group(1).lower()
            pos += m.end()
            if pos >= len(chunk):
                break
            if chunk[pos] == "{":
                depth = 1
                start = pos + 1
                pos += 1
                while pos < len(chunk) and depth > 0:
                    if chunk[pos] == "{":
                        depth += 1
                    elif chunk[pos] == "}":
                        depth -= 1
                    pos += 1
                val = chunk[start : pos - 1]
            elif chunk[pos] == '"':
                start = pos + 1
                pos += 1
                while pos < len(chunk) and chunk[pos] != '"':
                    pos += 1
                val = chunk[start:pos]
                pos += 1
            else:
                m_val = re.match(r"([^,\s}]+)", chunk[pos:])
                val = m_val.group(1) if m_val else ""
                pos += len(val)
            fields[name] = _clean_latex(val)
            comma = chunk.find(",", pos)
            if comma == -1:
                break
            pos = comma + 1
        entries.append(fields)
    return entries


def build_scholar_meta_tags(bib_path: Path, meta: dict[str, object]) -> str:
    lines: list[str] = []

    def add(name: str, content: str) -> None:
        lines.append(f'  <meta name="{name}" content="{html.escape(content, quote=True)}">')

    add("citation_title", str(meta["title"]))
    add("citation_author", str(meta["author"]))
    add("citation_publication_date", str(meta["pub_date"]))
    add("citation_online_date", str(meta["online_date"]))
    add("citation_technical_report_institution", str(meta["institution"]))
    add("citation_pdf_url", str(meta["pdf_url"]))
    add("citation_abstract_html_url", str(meta["page_url"]))
    add("citation_fulltext_html_url", str(meta["page_url"]))
    add("citation_language", "en")
    add("citation_keywords", str(meta["keywords"]))

    for entry in _parse_bibtex(bib_path):
        parts: list[str] = []
        if entry.get("title"):
            parts.append(f"citation_title={entry['title']}")
        if entry.get("author"):
            parts.append(f"citation_author={entry['author']}")
        if entry.get("year"):
            parts.append(f"citation_publication_date={entry['year']}")
        venue = entry.get("journal") or entry.get("booktitle") or entry.get("howpublished") or entry.get("publisher")
        if venue:
            key = "citation_journal_title" if entry.get("journal") else "citation_conference_title"
            parts.append(f"{key}={venue}")
        if entry.get("volume"):
            parts.append(f"citation_volume={entry['volume']}")
        if entry.get("number"):
            parts.append(f"citation_issue={entry['number']}")
        if entry.get("pages"):
            p_bits = entry["pages"].split("-")
            if p_bits[0].strip():
                parts.append(f"citation_firstpage={p_bits[0].strip()}")
            if len(p_bits) > 1 and p_bits[-1].strip():
                parts.append(f"citation_lastpage={p_bits[-1].strip()}")
        if entry.get("doi"):
            parts.append(f"citation_doi={entry['doi']}")
        note_arxiv = re.search(r"arXiv:\s*(\d{4}\.\d{4,5})", f"{entry.get('note', '')} {entry.get('journal', '')}")
        if note_arxiv:
            parts.append(f"citation_arxiv_id={note_arxiv.group(1)}")
        if parts:
            add("citation_reference", "; ".join(parts) + ";")
    return "\n".join(lines)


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

    scholar_meta = build_scholar_meta_tags(PAPER_DIR / "references.bib", {
        "title": "Beyond Pass@1: A Scaffold-Controlled Empirical Audit of Failure Modes, Structural Divergence, and Trajectory Economics in AI Software Engineering",
        "author": "Lephoto, Mbesa",
        "pub_date": "2026/12/18",
        "online_date": "2026/12/18",
        "institution": "Eduvos, Johannesburg, South Africa",
        "pdf_url": "https://ilikeapplesandbananas.github.io/swe-agent-failure-audit/paper.pdf",
        "page_url": "https://ilikeapplesandbananas.github.io/swe-agent-failure-audit/",
        "keywords": "AI Software Engineering, SWE-bench Verified, Coding Agents, Failure Taxonomy, Structural Divergence, Trajectory Economics, Pass@1",
    })
    rendered_html = SITE_HTML.replace("<!-- SCHOLAR_META -->", scholar_meta)

    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")
    (DOCS_DIR / "data.json").write_text(json.dumps(site_data, indent=2, allow_nan=False), encoding="utf-8")
    (DOCS_DIR / "index.html").write_text(rendered_html, encoding="utf-8")
    (DOCS_DIR / "styles.css").write_text(SITE_CSS, encoding="utf-8")
    (DOCS_DIR / "app.js").write_text(SITE_JS, encoding="utf-8")

    shutil.copy2(PAPER_DIR / "paper.pdf", DOCS_DIR / "paper.pdf")
    shutil.copy2(PAPER_DIR / "paper.tex", DOCS_DIR / "paper.tex")
    shutil.copy2(PAPER_DIR / "references.bib", DOCS_DIR / "references.bib")
    for png in sorted(FIG_DIR.glob("*.png")):
        shutil.copy2(png, DOCS_FIG_DIR / png.name)

    print(f"[DONE] Built editorial GitHub Pages site in {DOCS_DIR}")


if __name__ == "__main__":
    main()
