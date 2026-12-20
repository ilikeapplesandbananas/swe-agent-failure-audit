(function () {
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
      const label = r.is_pareto_optimal ? r.model_short + " †" : r.model_short;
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
      document.getElementById("cal-label").textContent = "α = " + Number(c.alpha).toFixed(2) + "× (caps " + c.min_cap_calls + "-" + c.max_cap_calls + ")";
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
