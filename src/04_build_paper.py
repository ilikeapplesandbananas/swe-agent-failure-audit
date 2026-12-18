"""Build BibTeX, LaTeX, single-column Computer Modern HTML, and compiled PDF from verified metrics."""

from __future__ import annotations

import base64
import html
import json
import subprocess
from pathlib import Path
from typing import Any

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
RES_DIR = ROOT_DIR / "results"
TABLES_DIR = RES_DIR / "tables"
FIG_DIR = RES_DIR / "figures"
PAPER_DIR = ROOT_DIR / "paper"
FONTS_DIR = PAPER_DIR / "fonts"

CHROME_PATHS = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]

BIBTEX_ENTRIES = r"""@inproceedings{jimenez2024swebench,
  title={{SWE-bench}: Can Language Models Resolve Real-World {GitHub} Issues?},
  author={Jimenez, Carlos E. and Yang, John and Wettig, Alexander and Yao, Shunyu and Pei, Kexin and Press, Ofir and Narasimhan, Karthik},
  booktitle={Proceedings of the International Conference on Learning Representations (ICLR)},
  year={2024},
  note={arXiv:2310.06770}
}

@misc{chowdhury2024swebenchverified,
  title={Introducing {SWE-bench Verified}},
  author={Chowdhury, Neil and Aung, James and Shern, Chan Jun and Jaffe, Oliver and Sherburn, Dane and Starace, Giulio and Mays, Evan and Dias, Rachel and Aljubeh, Marwan and Glaese, Mia and Jimenez, Carlos E. and Yang, John and Ho, Leyton and Patwardhan, Tejal and Liu, Kevin and Madry, Aleksander},
  year={2024},
  howpublished={OpenAI Technical Report},
  url={https://openai.com/index/introducing-swe-bench-verified/}
}

@inproceedings{yang2024sweagent,
  title={{SWE-agent}: Agent-Computer Interfaces Enable Automated Software Engineering},
  author={Yang, John and Jimenez, Carlos E. and Wettig, Alexander and Lieret, Kilian and Yao, Shunyu and Narasimhan, Karthik and Press, Ofir},
  booktitle={Advances in Neural Information Processing Systems (NeurIPS)},
  year={2024},
  note={arXiv:2405.15793}
}

@article{xia2024agentless,
  title={Agentless: Demystifying {LLM}-Based Software Engineering Agents},
  author={Xia, Chunqiu Steven and Deng, Yinlin and Dunn, Soren and Zhang, Lingming},
  journal={arXiv preprint arXiv:2407.01489},
  year={2024}
}

@inproceedings{zhang2024autocoderover,
  title={{AutoCodeRover}: Autonomous Program Improvement},
  author={Zhang, Yuntong and Ruan, Haifeng and Fan, Zhiyu and Roychoudhury, Abhik},
  booktitle={Proceedings of the 33rd ACM SIGSOFT International Symposium on Software Testing and Analysis (ISSTA)},
  year={2024},
  note={arXiv:2404.05427}
}

@inproceedings{wang2025openhands,
  title={{OpenHands}: An Open Platform for {AI} Software Developers as Generalist Agents},
  author={Wang, Xingyao and Li, Boxuan and Song, Yufan and Xu, Frank F. and Tang, Xiangru and Zhuge, Mingchen and Pan, Jiayi and Song, Yueqi and Li, Bowen and Singh, Jaskirat and others},
  booktitle={Proceedings of the International Conference on Learning Representations (ICLR)},
  year={2025},
  note={arXiv:2407.16741}
}

@article{wang2025patchdiff,
  title={Are ``Solved Issues'' in {SWE-bench} Really Solved Correctly? An Empirical Study},
  author={Wang, You and Pradel, Michael and Liu, Zhongxin},
  journal={arXiv preprint arXiv:2503.15223},
  year={2025}
}

@inproceedings{yu2025utboost,
  title={{UTBoost}: Rigorous Evaluation of Coding Agents on {SWE-Bench}},
  author={Yu, Boxi and Zhu, Yuxuan and He, Pinjia and Kang, Daniel},
  booktitle={Proceedings of the Annual Meeting of the Association for Computational Linguistics (ACL)},
  year={2025},
  note={arXiv:2506.09289}
}

@article{zhang2025swebenchlive,
  title={{SWE-bench Goes Live!}},
  author={Zhang, Linghao and He, Shilin and Zhang, Chaoyun and Kang, Yu and Li, Bowen and Xie, Chengxing and Wang, Junhao and Wang, Maoquan and Huang, Yufan and Fu, Shengyu and Nallipogu, Elsie and Lin, Qingwei and Dang, Yingnong and Rajmohan, Saravan and Zhang, Dongmei},
  journal={arXiv preprint arXiv:2505.23419},
  year={2025}
}

@article{prathifkumar2025memory,
  title={Does {SWE-Bench-Verified} Test Agent Ability or Model Memory?},
  author={Prathifkumar, Thanosan},
  journal={arXiv preprint arXiv:2512.10218},
  year={2025}
}

@inproceedings{smith2015cure,
  title={Is the Cure Worse than the Disease? Overfitting in Automated Program Repair},
  author={Smith, Edward K. and Barr, Earl T. and Le Goues, Claire and Brun, Yuriy},
  booktitle={Proceedings of the 10th Joint Meeting on Foundations of Software Engineering (ESEC/FSE)},
  pages={532--543},
  year={2015}
}

@inproceedings{qi2015plausibility,
  title={An Analysis of Patch Plausibility and Correctness for Generate-and-Validate Patch Generation Systems},
  author={Qi, Zichao and Long, Fan and Acharya, Sidharth and Rinard, Martin},
  booktitle={Proceedings of the 2015 International Symposium on Software Testing and Analysis (ISSTA)},
  pages={24--36},
  year={2015}
}

@article{legoues2019apr,
  title={Automated Program Repair},
  author={Le Goues, Claire and Pradel, Michael and Roychoudhury, Abhik},
  journal={Communications of the ACM},
  volume={62},
  number={12},
  pages={56--65},
  year={2019},
  doi={10.1145/3318162}
}

@inproceedings{liu2020efficiency,
  title={On the Efficiency of Test Suite Based Program Repair: A Systematic Assessment of 16 Automated Repair Systems for {Java} Programs},
  author={Liu, Kui and Wang, Shangwen and Koyuncu, Anil and Kim, Kisub and Bissyand{\'e}, Tegawend{\'e} F. and Kim, Dongsun and Wu, Peng and Klein, Jacques and Mao, Xiaoguang and Le Traon, Yves},
  booktitle={Proceedings of the ACM/IEEE 42nd International Conference on Software Engineering (ICSE)},
  pages={615--627},
  year={2020}
}

@article{cliff1993dominance,
  title={Dominance Statistics: Ordinal Analyses to Answer Ordinal Questions},
  author={Cliff, Norman},
  journal={Psychological Bulletin},
  volume={114},
  number={3},
  pages={494--509},
  year={1993}
}

@article{benjamini1995fdr,
  title={Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing},
  author={Benjamini, Yoav and Hochberg, Yosef},
  journal={Journal of the Royal Statistical Society: Series B (Methodological)},
  volume={57},
  number={1},
  pages={289--300},
  year={1995}
}

@article{mccabe1976complexity,
  title={A Complexity Measure},
  author={McCabe, Thomas J.},
  journal={IEEE Transactions on Software Engineering},
  volume={SE-2},
  number={4},
  pages={308--320},
  year={1976}
}

@article{cohen1960kappa,
  title={A Coefficient of Agreement for Nominal Scales},
  author={Cohen, Jacob},
  journal={Educational and Psychological Measurement},
  volume={20},
  number={1},
  pages={37--46},
  year={1960}
}

@article{wilson1927probable,
  title={Probable Inference, the Law of Succession, and Statistical Inference},
  author={Wilson, Edwin B.},
  journal={Journal of the American Statistical Association},
  volume={22},
  number={158},
  pages={209--212},
  year={1927}
}

@misc{lieret2025minisweagent,
  title={mini-{SWE}-agent: A Minimalist Software Engineering Agent},
  author={Lieret, Kilian and Yang, John and {SWE-agent Contributors}},
  year={2025},
  howpublished={GitHub Repository},
  url={https://github.com/SWE-agent/mini-swe-agent}
}
"""

FONT_SPECS = [
    ("CMU Serif", "normal", "normal", "cmunrm.woff"),
    ("CMU Serif", "bold", "normal", "cmunbx.woff"),
    ("CMU Serif", "normal", "italic", "cmunti.woff"),
    ("CMU Serif", "bold", "italic", "cmunbi.woff"),
    ("CMU Sans Serif", "normal", "normal", "cmunss.woff"),
    ("CMU Sans Serif", "bold", "normal", "cmunsx.woff"),
    ("CMU Typewriter Text", "normal", "normal", "cmuntt.woff"),
]

REFERENCES_LIST = [
    ("benjamini1995fdr", "Benjamini, Y. and Hochberg, Y. (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. <i>Journal of the Royal Statistical Society: Series B (Methodological)</i>, 57(1):289-300."),
    ("chowdhury2024swebenchverified", "Chowdhury, N., Aung, J., Shern, C. J., Jaffe, O., Sherburn, D., Starace, G., Mays, E., Dias, R., Aljubeh, M., Glaese, M., et al. (2024). Introducing SWE-bench Verified. <i>OpenAI Technical Report</i>."),
    ("cliff1993dominance", "Cliff, N. (1993). Dominance statistics: ordinal analyses to answer ordinal questions. <i>Psychological Bulletin</i>, 114(3):494-509."),
    ("cohen1960kappa", "Cohen, J. (1960). A coefficient of agreement for nominal scales. <i>Educational and Psychological Measurement</i>, 20(1):37-46."),
    ("jimenez2024swebench", "Jimenez, C. E., Yang, J., Wettig, A., Yao, S., Pei, K., Press, O., and Narasimhan, K. (2024). SWE-bench: can language models resolve real-world GitHub issues? In <i>Proceedings of ICLR</i> (arXiv:2310.06770)."),
    ("legoues2019apr", "Le Goues, C., Pradel, M., and Roychoudhury, A. (2019). Automated program repair. <i>Communications of the ACM</i>, 62(12):56-65."),
    ("lieret2025minisweagent", "Lieret, K., Yang, J., and SWE-agent Contributors (2025). mini-SWE-agent: a minimalist software engineering agent. GitHub repository, SWE-agent/mini-swe-agent."),
    ("liu2020efficiency", "Liu, K., Wang, S., Koyuncu, A., Kim, K., Bissyande, T. F., Kim, D., Wu, P., Klein, J., Mao, X., and Le Traon, Y. (2020). On the efficiency of test suite based program repair: a systematic assessment of 16 automated repair systems for Java programs. In <i>Proceedings of ICSE</i>, pages 615-627."),
    ("mccabe1976complexity", "McCabe, T. J. (1976). A complexity measure. <i>IEEE Transactions on Software Engineering</i>, SE-2(4):308-320."),
    ("prathifkumar2025memory", "Prathifkumar, T. (2025). Does SWE-Bench-Verified test agent ability or model memory? <i>arXiv preprint arXiv:2512.10218</i>."),
    ("qi2015plausibility", "Qi, Z., Long, F., Acharya, S., and Rinard, M. (2015). An analysis of patch plausibility and correctness for generate-and-validate patch generation systems. In <i>Proceedings of ISSTA</i>, pages 24-36."),
    ("smith2015cure", "Smith, E. K., Barr, E. T., Le Goues, C., and Brun, Y. (2015). Is the cure worse than the disease? Overfitting in automated program repair. In <i>Proceedings of ESEC/FSE</i>, pages 532-543."),
    ("wang2025openhands", "Wang, X., Li, B., Song, Y., Xu, F. F., Tang, X., Zhuge, M., Pan, J., Song, Y., Li, B., Singh, J., et al. (2025a). OpenHands: an open platform for AI software developers as generalist agents. In <i>Proceedings of ICLR</i> (arXiv:2407.16741)."),
    ("wang2025patchdiff", "Wang, Y., Pradel, M., and Liu, Z. (2025b). Are &ldquo;solved issues&rdquo; in SWE-bench really solved correctly? An empirical study. <i>arXiv preprint arXiv:2503.15223</i>."),
    ("wilson1927probable", "Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. <i>Journal of the American Statistical Association</i>, 22(158):209-212."),
    ("xia2024agentless", "Xia, C. S., Deng, Y., Dunn, S., and Zhang, L. (2024). Agentless: demystifying LLM-based software engineering agents. <i>arXiv preprint arXiv:2407.01489</i>."),
    ("yang2024sweagent", "Yang, J., Jimenez, C. E., Wettig, A., Lieret, K., Yao, S., Narasimhan, K., and Press, O. (2024). SWE-agent: agent-computer interfaces enable automated software engineering. In <i>Advances in Neural Information Processing Systems (NeurIPS)</i> (arXiv:2405.15793)."),
    ("yu2025utboost", "Yu, B., Zhu, Y., He, P., and Kang, D. (2025). UTBoost: rigorous evaluation of coding agents on SWE-Bench. In <i>Proceedings of ACL</i> (arXiv:2506.09289)."),
    ("zhang2025swebenchlive", "Zhang, L., He, S., Zhang, C., Kang, Y., Li, B., Xie, C., Wang, J., Wang, M., Huang, Y., Fu, S., et al. (2025). SWE-bench goes live! <i>arXiv preprint arXiv:2505.23419</i>."),
    ("zhang2024autocoderover", "Zhang, Y., Ruan, H., Fan, Z., and Roychoudhury, A. (2024). AutoCodeRover: autonomous program improvement. In <i>Proceedings of ISSTA</i> (arXiv:2404.05427)."),
]

PREDICTOR_LABELS_HTML = {
    "difficulty_ord": "Human Difficulty Tier",
    "gold_multi_file": "Multi-File Gold Patch (I<sub>multi</sub>)",
    "log_gold_churn": "log(1 + Gold Prod. Churn)",
    "log_problem_words": "log(1 + Issue Words)",
    "log_f2p_count": "log(1 + FAIL_TO_PASS Count)",
    "log_p2p_count": "log(1 + PASS_TO_PASS Count)",
    "log_api_calls": "log(1 + Agent API Calls)",
}

PREDICTOR_LABELS_TEX = {
    "difficulty_ord": "Human Difficulty Tier",
    "gold_multi_file": "Multi-File Gold Patch ($I_{\\text{multi}}$)",
    "log_gold_churn": "$\\log(1 + \\text{Gold Prod. Churn})$",
    "log_problem_words": "$\\log(1 + \\text{Issue Words})$",
    "log_f2p_count": "$\\log(1 + \\text{FAIL\\_TO\\_PASS})$",
    "log_p2p_count": "$\\log(1 + \\text{PASS\\_TO\\_PASS})$",
    "log_api_calls": "$\\log(1 + \\text{Agent API Calls})$",
}


def b64_file(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def img_to_data_uri(path: Path) -> str:
    return f"data:image/png;base64,{b64_file(path)}"


def build_font_faces() -> str:
    blocks = []
    for family, weight, style, fname in FONT_SPECS:
        fpath = FONTS_DIR / fname
        if not fpath.exists():
            raise FileNotFoundError(f"Missing Computer Modern font file: {fpath}")
        b64 = b64_file(fpath)
        blocks.append(
            f"@font-face {{\n"
            f"  font-family: '{family}';\n"
            f"  src: url(data:font/woff;base64,{b64}) format('woff');\n"
            f"  font-weight: {weight};\n"
            f"  font-style: {style};\n"
            f"}}"
        )
    return "\n".join(blocks)


def fmt_p(p: float) -> str:
    if p < 1e-12:
        return "&lt; 10<sup>-12</sup>"
    if p < 1e-4:
        exp = int(f"{p:.1e}".split("e")[1])
        mant = float(f"{p:.1e}".split("e")[0])
        return f"{mant:.1f} &times; 10<sup>{exp}</sup>"
    return f"{p:.4f}"


def fmt_p_tex(p: float) -> str:
    if p < 1e-12:
        return "$< 10^{-12}$"
    if p < 1e-4:
        exp = int(f"{p:.1e}".split("e")[1])
        mant = float(f"{p:.1e}".split("e")[0])
        return f"${mant:.1f} \\times 10^{{{exp}}}$"
    return f"{p:.4f}"


def latex_escape(s: str) -> str:
    return (
        s.replace("\\", "\\textbackslash{}")
        .replace("&", "\\&")
        .replace("%", "\\%")
        .replace("$", "\\$")
        .replace("#", "\\#")
        .replace("_", "\\_")
        .replace("{", "\\{")
        .replace("}", "\\}")
    )


def find_browser() -> Path:
    for p in CHROME_PATHS:
        if p.exists():
            return p
    raise FileNotFoundError("Neither Google Chrome nor Microsoft Edge was found for PDF rendering.")


AUTHOR_META = {
    "name": "Mbesa Lephoto",
    "affiliation": "BSc Information Technology (Software Engineering), Eduvos, Johannesburg, South Africa",
    "email": "con-1522995-q3g8@vossie.net",
    "scholar_url": "https://scholar.google.com/citations?user=VQpqvJ4AAAAJ&hl=en",
    "repo_url": "https://github.com/ilikeapplesandbananas",
    "date": "December 2026",
}


def cite_h(ref_id: str, text: str) -> str:
    return f'<a class="cite" href="#ref-{ref_id}">{html.escape(text)}</a>'


def main() -> None:
    PAPER_DIR.mkdir(parents=True, exist_ok=True)
    author_cfg = AUTHOR_META
    metrics = json.loads((RES_DIR / "metrics.json").read_text(encoding="utf-8"))

    t1_df = pd.read_csv(TABLES_DIR / "table1_model_leaderboard.csv")
    mwu_df = pd.read_csv(TABLES_DIR / "table4a_effort_failure_inversion.csv")
    cal_df = pd.read_csv(TABLES_DIR / "table4c_calibrated_step_cap.csv")
    reg_df = pd.read_csv(TABLES_DIR / "table5d_logistic_regression.csv")
    repo_df = pd.read_csv(TABLES_DIR / "table_repo_breakdown.csv")

    cohort = metrics["cohort"]
    tel11 = cohort["telemetry_subset_11_models"]
    audit = metrics["data_audit"]
    div_pool = metrics["pooled_structural_divergence"]
    paired_tests = metrics["pooled_paired_tests"]
    efi = metrics["effort_failure_inversion"]
    agree = metrics["agreement_and_hard_core"]
    reg_a = metrics["logistic_regression"]["model_a_unresolved"]
    reg_b = metrics["logistic_regression"]["model_b_structural_divergence"]
    cases = metrics["case_studies"]

    t1_map = {r["model_short"]: r for r in metrics["table1_leaderboard"]}
    t2_pooled = [r for r in metrics["table2_failure_taxonomy"] if r["run_id"] == "POOLED"][0]
    t2_map = {r["model_short"]: r for r in metrics["table2_failure_taxonomy"] if r["run_id"] != "POOLED"}
    t3_map = {r["model_short"]: r for r in metrics["table3_structural_divergence"]}
    sim_map = {int(r["t_max"]): r for r in metrics["step_cap_simulation_pooled"]}
    cal_map = {float(r["alpha"]): r for _, r in cal_df.iterrows()}
    mwu_map = {r["model_short"]: r for r in efi["per_model"]}
    diff_map = {r["difficulty_short"]: r for r in metrics["table2b_failure_by_difficulty"]}
    pt_map = {r["metric"]: r for r in paired_tests}
    repo_map = {r["repo"]: r for r in metrics["repo_breakdown"]}
    pred_a = {p["feature"]: p for p in reg_a["predictors"]}
    pred_b = {p["feature"]: p for p in reg_b["predictors"]}

    minimax = t1_map["MiniMax 2.5"]
    gflash = t1_map["Gemini 3 Flash"]
    opus = t1_map["Claude 4.6 Opus"]
    gpt52h = t1_map["GPT-5.2 High"]
    gpt52c = t1_map["GPT-5.2 Codex"]
    glm5 = t1_map["GLM-5"]
    sonnet = t1_map["Claude 4.5 Sonnet"]
    kimi = t1_map["Kimi K2.5"]
    gpro = t1_map["Gemini 3 Pro"]
    deepseek = t1_map["DeepSeek 3.2"]
    haiku = t1_map["Claude 4.5 Haiku"]
    gpt5m = t1_map["GPT-5 Mini"]

    cost_ratio_gpro_minimax = gpro["total_cost_usd"] / minimax["total_cost_usd"]
    cost_ratio_opus_minimax = opus["total_cost_usd"] / minimax["total_cost_usd"]
    min_efi_mod = min(efi["per_model"], key=lambda x: x["cliffs_delta"])
    max_efi_mod = max(efi["per_model"], key=lambda x: x["cliffs_delta"])

    (PAPER_DIR / "references.bib").write_text(BIBTEX_ENTRIES.strip() + "\n", encoding="utf-8")

    # =========================================================================
    # Helper table row builders (LaTeX + HTML)
    # =========================================================================
    def tex_t1_rows() -> str:
        out = []
        for _, r in t1_df.iterrows():
            star = "$^\\dagger$" if r["is_pareto_optimal"] else ""
            auth = bool(r["has_authentic_per_instance_telemetry"])
            fail_s = f"{r['spend_on_failure_pct']:.1f}\\%" if auth else "N/A$^*$"
            med_c = f"{r['median_calls_resolved']:.0f} / {r['median_calls_unresolved']:.0f}" if auth else "N/A$^*$"
            out.append(
                f"{latex_escape(r['model_short'])}{star} & {r['license_tier']} & "
                f"{r['resolve_rate_pct']:.1f}\\% ({int(r['resolved_count'])}) & "
                f"[{r['resolve_ci_low_pct']:.1f}, {r['resolve_ci_high_pct']:.1f}] & "
                f"\\${r['total_cost_usd']:.2f} & \\${r['cost_per_resolved_usd']:.3f} & "
                f"{fail_s} & {r['mean_api_calls']:.1f} & {med_c} \\\\"
            )
        return "\n".join(out)

    def tex_t2_rows() -> str:
        out = []
        for r in metrics["table2_failure_taxonomy"]:
            name = "\\textbf{Pooled (12 Models)}" if r["run_id"] == "POOLED" else latex_escape(r["model_short"])
            out.append(
                f"{name} & {int(r['unresolved_count'])} & "
                f"{r['empty_no_patch_pct']:.1f}\\% & "
                f"{r['missing_report_or_apply_fail_pct']:.2f}\\% & "
                f"{r['localization_miss_pct']:.1f}\\% & "
                f"{r['regression_induced_pct']:.1f}\\% & "
                f"{r['partial_loc_spillover_pct']:.1f}\\% & "
                f"{r['targeted_synthesis_failure_pct']:.1f}\\% \\\\"
            )
        return "\n".join(out)

    def tex_t3_rows() -> str:
        out = []
        for r in metrics["table3_structural_divergence"]:
            p90 = t1_map[r["model_short"]]["p90_churn_ratio_resolved"]
            out.append(
                f"{latex_escape(r['model_short'])} & {int(r['resolved_count'])} & "
                f"{r['zero_file_overlap_pct']:.2f}\\% & "
                f"{r['scope_spillover_pct']:.1f}\\% & "
                f"{r['extreme_bloat_pct']:.1f}\\% & "
                f"{r['defensive_excess_pct']:.1f}\\% & "
                f"{r['test_file_leakage_pct']:.2f}\\% & "
                f"{r['any_divergence_pct']:.1f}\\% & "
                f"{r['median_churn_ratio']:.2f}x ({p90:.2f}x) & "
                f"{r['cliffs_delta_churn']:+.3f} ({fmt_p_tex(r['wilcoxon_q_bh'])}) \\\\"
            )
        return "\n".join(out)

    def tex_paired_rows() -> str:
        out = []
        for pt in paired_tests:
            out.append(
                f"{latex_escape(pt['metric'])} & {pt['gold_median']:.1f} ({pt['gold_mean']:.2f}) & "
                f"{pt['agent_median']:.1f} ({pt['agent_mean']:.2f}) & "
                f"{pt['cliffs_delta']:+.3f} & {fmt_p_tex(pt['wilcoxon_q_bh'])} \\\\"
            )
        return "\n".join(out)

    def tex_efi_rows() -> str:
        out = []
        for _, r in mwu_df.iterrows():
            out.append(
                f"{latex_escape(r['model_short'])} & {r['calls_resolved_median']:.0f} {r['calls_resolved_iqr']} & "
                f"{r['calls_unresolved_median']:.1f} {r['calls_unresolved_iqr']} & "
                f"{r['unresolved_to_resolved_call_ratio']:.2f}x & {r['cliffs_delta']:+.4f} & "
                f"{fmt_p_tex(float(r['mwu_q_bh']))} \\\\"
            )
        return "\n".join(out)

    def tex_t6_rows() -> str:
        out = []
        for t in [25, 30, 40, 50, 60, 75, 100, 150, 999999]:
            r = sim_map[t]
            lbl = "Uncapped" if t > 1000 else f"Uniform $T_{{\\max}}={t}$"
            out.append(
                f"{lbl} & {int(r['retained_resolved_count']):,} & {r['retained_resolve_rate_pct']:.2f}\\% & "
                f"{r['resolve_retention_pct']:.2f}\\% & {r['api_calls_saved_pct']:.2f}\\% & "
                f"{r['pro_rata_cost_saved_pct']:.2f}\\% & \\${r['pro_rata_cost_total_usd']:,.2f} \\\\"
            )
        out.append("\\midrule")
        for alpha in [1.0, 1.5, 2.0, 2.25, 3.0]:
            r = cal_map[alpha]
            lbl = f"Calibrated $\\alpha={alpha:.2f}$ (range {int(r['min_cap_calls'])}--{int(r['max_cap_calls'])})"
            out.append(
                f"{lbl} & {int(r['retained_resolved_count']):,} & {r['retained_resolve_rate_pct']:.2f}\\% & "
                f"{r['resolve_retention_pct']:.2f}\\% & {r['api_calls_saved_pct']:.2f}\\% & "
                f"{r['pro_rata_cost_saved_pct']:.2f}\\% & \\${r['pro_rata_cost_total_usd']:,.2f} \\\\"
            )
        return "\n".join(out)

    def tex_repo_rows() -> str:
        out = []
        for _, r in repo_df.iterrows():
            out.append(
                f"\\texttt{{{latex_escape(r['repo'])}}} & {int(r['n_instances'])} & "
                f"{r['resolve_rate_pct']:.2f}\\% & \\${r['mean_cost_usd_11models']:.4f} & "
                f"{r['median_churn_ratio_resolved']:.2f}x & {r['any_divergence_pct']:.2f}\\% \\\\"
            )
        return "\n".join(out)

    def tex_reg_rows() -> str:
        out = []
        for _, r in reg_df.iterrows():
            lbl = "Model A (Unresolved)" if "Model A" in str(r["model"]) else "Model B (Divergence)"
            flbl = PREDICTOR_LABELS_TEX.get(r["feature"], latex_escape(str(r["feature"])))
            out.append(
                f"{lbl} & {flbl} & {r['beta']:+.4f} & {r['se']:.4f} & "
                f"{r['odds_ratio']:.3f} [{r['or_ci_low']:.3f}, {r['or_ci_high']:.3f}] & "
                f"{r['z']:+.2f} & {fmt_p_tex(float(r['q_value']))} \\\\"
            )
        return "\n".join(out)

    # =========================================================================
    # Build Clean Single-Column arXiv-Style LaTeX Source (paper/paper.tex)
    # =========================================================================
    title_str = (
        "Beyond Pass@1: A Scaffold-Controlled Empirical Audit of Failure Modes, "
        "Structural Divergence, and Trajectory Economics in AI Software Engineering"
    )
    author_name = latex_escape(author_cfg["name"])
    author_aff = latex_escape(author_cfg["affiliation"])
    author_email = latex_escape(author_cfg["email"])
    scholar_url = author_cfg["scholar_url"]
    repo_url = author_cfg["repo_url"]
    paper_date = latex_escape(author_cfg["date"])

    latex_template = r"""\documentclass[11pt]{article}
\usepackage[margin=1.0in]{geometry}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage{amsmath,amssymb}
\usepackage{booktabs}
\usepackage{graphicx}
\usepackage[round]{natbib}
\usepackage{hyperref}
\usepackage{microtype}
\usepackage{enumitem}
\usepackage{xcolor}

\definecolor{linkblue}{HTML}{14558F}
\hypersetup{colorlinks=true,linkcolor=linkblue,citecolor=linkblue,urlcolor=linkblue}

\pagestyle{plain}

\begin{document}

\noindent\rule{\textwidth}{1.4pt}\\[0.5em]
{\Large\bfseries\raggedright <<TITLE>>\par}
\vspace{0.8em}
\begin{tabular}{@{}p{0.56\textwidth}p{0.41\textwidth}@{}}
\textbf{<<AUTHOR>>} & \textbf{GitHub:} \href{<<REPO_URL>>}{\texttt{<<REPO_URL_ESC>>}} \\
{\small <<AFFIL>>} & \textbf{Google Scholar:} \href{<<SCHOLAR_URL>>}{Profile} \\
{\small \texttt{<<EMAIL>>}} & \textbf{Date:} <<DATE>> \\
\end{tabular}
\par\vspace{0.4em}\noindent\rule{\textwidth}{0.5pt}

\begin{abstract}
\noindent Headline benchmark scores on SWE-bench Verified obscure how modern coding agents fail, what share of compute is spent on failed trajectories, and whether test-passing patches preserve software maintainability. To isolate foundation-model behavior from scaffold engineering confounds, we audit <<N_TRAJ>> trajectories across 12 frontier models (8 proprietary, 4 open-weights) running the identical minimalist bash-only harness (\texttt{mini-SWE-agent v2.0.0}, single attempt) on all 500 SWE-bench Verified tasks. Across <<N_RES>> resolved runs (<<POOL_RES_PCT>>\%), GPT-5 Mini (<<GPT5M_PCT>>\% at \$<<GPT5M_COST>>) and open-weights MiniMax 2.5 (<<MINIMAX_PCT>>\% at \$<<MINIMAX_COST>>) anchor the cost-accuracy Pareto frontier, with MiniMax 2.5 matching Gemini 3 Flash (\$<<GFLASH_COST>>) and Claude 4.6 Opus (<<OPUS_PCT>>\%, \$<<OPUS_COST>>) at <<OPUS_MINIMAX_X>>x lower spend. Classifying all <<N_UNRES>> unresolved runs into a mutually exclusive six-category taxonomy shows that zero of 5,998 evaluated patches fail \texttt{git apply}; instead, <<TSF_PCT>>\% fail at targeted synthesis despite exact production-file localization, <<REG_PCT>>\% induce regressions on existing tests (<<REG_FULL_F2P>> of <<REG_CNT>> pass every target bug test), and <<PARTIAL_PCT>>\% suffer partial localization or spillover. Among resolved patches, <<ANY_DIV_PCT>>\% (<<ANY_DIV_CNT>>) structurally diverge from human fixes, including <<ZFO_PCT>>\% (<<ZFO_CNT>>) with zero gold file overlap and a 2.7x bloat gap between GPT-5.2 High (<<G52H_BLOAT>>\%) and GPT-5.2 Codex (<<G52C_BLOAT>>\%) at identical 72.8\% Pass@1. Across 11 models with authentic per-instance telemetry ($N=5{,}500$), <<UNRES_SPEND_PCT>>\% of spend (\$<<UNRES_SPEND>> of \$<<TOT_SPEND_11>>) is consumed by failed trajectories, which run 1.11x to 1.48x longer than successful runs (pooled Cliff's $\delta = <<EFI_DELTA>>$, $p <<EFI_P_TEX>>$). All 12 models fail on a shared 58-issue hard core (11.6\%), whereas an oracle union reaches 88.4\% (442/500).\\[0.5em]
\noindent\textbf{Keywords:} Automated Program Repair, AI Software Engineering, Coding Agents, SWE-bench Verified, Patch Quality, Overfitting, Trajectory Economics
\end{abstract}

\section{Introduction}
Automated software engineering has progressed from single-function code completion to autonomous repository agents capable of diagnosing issues, editing multiple files, and executing test suites inside containers \citep{jimenez2024swebench,yang2024sweagent,wang2025openhands}. On SWE-bench Verified \citep{chowdhury2024swebenchverified}, frontier models now exceed 75\% Pass@1 resolution. Yet headline pass rates obscure three operational concerns for software engineering teams, benchmark maintainers, and reliability researchers. First, public leaderboards conflate foundation-model capability with scaffold tooling such as AST search, retry loops, and specialized edit commands \citep{zhang2024autocoderover,xia2024agentless}. Second, classical automated program repair (APR) studies demonstrated that test-passing patches are often plausible workarounds that overfit weak suites \citep{qi2015plausibility,smith2015cure,legoues2019apr}, a concern recently confirmed on SWE-bench \citep{wang2025patchdiff,yu2025utboost}. Third, multi-turn agents incur large inference costs when stuck in unproductive loops \citep{liu2020efficiency}.

We hold the scaffold completely fixed by auditing <<N_TRAJ>> trajectories across 12 frontier models executed under the identical minimalist bash-only harness, \texttt{mini-SWE-agent v2.0.0} \citep{lieret2025minisweagent}, across all 500 SWE-bench Verified tasks. We examine four research questions:
\begin{itemize}[leftmargin=*,nosep]
  \item \textbf{RQ1 (Failure Anatomy):} Where do coding agents fail along the pipeline from patch formatting and file localization to regression avoidance and targeted synthesis?
  \item \textbf{RQ2 (Structural Divergence):} How often do test-passing patches diverge from human commits in file scope, line churn, branch additions, defensive guards, and test boundaries?
  \item \textbf{RQ3 (Trajectory Economics):} What fraction of compute and spend funds failed runs, and how do uniform versus model-calibrated early-stopping caps shift the cost-retention frontier?
  \item \textbf{RQ4 (Complementarity and Predictors):} To what degree do frontier models fail on a shared hard core, and which issue or trajectory variables predict failure and structural divergence?
\end{itemize}

\section{Background and related work}
Early APR evaluations showed that generate-and-validate patches frequently pass test suites by deleting functionality or inserting brittle special cases \citep{qi2015plausibility,smith2015cure,legoues2019apr}, while weak localization wastes search budgets on irrelevant files \citep{liu2020efficiency}. In the LLM agent era, frameworks such as SWE-agent \citep{yang2024sweagent}, AutoCodeRover \citep{zhang2024autocoderover}, Agentless \citep{xia2024agentless}, and OpenHands \citep{wang2025openhands} introduced diverse retrieval interfaces, making cross-model comparisons difficult. Separately, patch audits on SWE-bench revealed specification gaps and semantic discrepancies among test-passing solutions \citep{wang2025patchdiff,yu2025utboost}, while contamination studies raised questions regarding benchmark memory \citep{zhang2025swebenchlive,prathifkumar2025memory}. Unlike scaffold-heterogeneous leaderboards, our audit isolates foundation-model behavior under identical bash-only execution across 12 models.

\section{Experimental design and definitions}
\subsection{Data sources and scaffold control}
All trajectories run \texttt{mini-SWE-agent v2.0.0} \citep{lieret2025minisweagent} with a bash-only terminal tool in a single attempt. Eight runs are proprietary (Claude 4.6 Opus, Claude 4.5 Sonnet, Claude 4.5 Haiku, GPT-5.2 High, GPT-5.2 Codex, GPT-5 Mini, Gemini 3 Flash, Gemini 3 Pro) and four are open-weights (MiniMax 2.5, GLM-5, Kimi K2.5, DeepSeek 3.2). We fetch all 6,000 \texttt{patch.diff} and \texttt{report.json} artifacts directly from the official SWE-bench S3 archive and pair them with official human gold patches and \texttt{FAIL\_TO\_PASS}/\texttt{PASS\_TO\_PASS} ground truth. Resolution rates use Wilson 95\% confidence intervals \citep{wilson1927probable}:
\begin{equation}
  \text{CI}_{95\%}(\hat{p}) = \frac{\hat{p} + \frac{z^2}{2n} \pm z\sqrt{\frac{\hat{p}(1-\hat{p})}{n} + \frac{z^2}{4n^2}}}{1 + \frac{z^2}{n}}, \qquad z = 1.96.
\end{equation}

Our ingestion checks revealed four upstream telemetry anomalies in public archives: (i) two missing \texttt{report.json} files on Claude 4.5 Sonnet; (ii) mixed wrapped and flat \texttt{report.json} schemas (492 vs. 5,506); (iii) corrupted all-false \texttt{resolved} booleans in the GitHub summary of Gemini 3 Pro despite S3 logs confirming 353/500 passes; and (iv) duplicated \texttt{gpt-5-2-high} trajectory files uploaded under \texttt{gpt-5-2-codex/trajs/}. Accordingly, we report 12-model patch and taxonomy metrics ($N=6{,}000$), Codex aggregate spend (\$224.71) from verified YAML logs, and per-instance trajectory economics on the 11 uncorrupted telemetry runs ($N=5{,}500$).

\subsection{Formal failure taxonomy and structural metrics}
Let $\mathcal{F}_A^{\text{prod}}(m,i)$ and $\mathcal{F}_G^{\text{prod}}(i)$ denote the production Python files modified by agent $m$ and human fix on issue $i$. Precision, recall, and Jaccard file localization overlap are:
\begin{equation}
  P_{\text{file}} = \frac{|\mathcal{F}_A^{\text{prod}} \cap \mathcal{F}_G^{\text{prod}}|}{|\mathcal{F}_A^{\text{prod}}|}, \quad
  R_{\text{file}} = \frac{|\mathcal{F}_A^{\text{prod}} \cap \mathcal{F}_G^{\text{prod}}|}{|\mathcal{F}_G^{\text{prod}}|}, \quad
  J_{\text{file}} = \frac{|\mathcal{F}_A^{\text{prod}} \cap \mathcal{F}_G^{\text{prod}}|}{|\mathcal{F}_A^{\text{prod}} \cup \mathcal{F}_G^{\text{prod}}|}.
\end{equation}
Each unresolved run ($n=1{,}742$) maps onto a mutually exclusive piecewise predicate (Definition 1):
\begin{equation}
  C(m,i) =
  \begin{cases}
    \text{Empty / No Patch}, & \text{if } \text{patch} = \varnothing, \\
    \text{Missing Report / Apply Fail}, & \text{if } \neg \text{report} \lor \neg \text{applied}, \\
    \text{Localization Miss}, & \text{if } |\mathcal{F}_A^{\text{prod}} \cap \mathcal{F}_G^{\text{prod}}| = 0, \\
    \text{Regression-Induced}, & \text{if } |\mathcal{P}_{\text{fail}}| > 0, \\
    \text{Partial Loc. / Spillover}, & \text{if } J_{\text{file}} < 1, \\
    \text{Targeted Synthesis Failure}, & \text{otherwise}.
  \end{cases}
\end{equation}
On resolved patches ($n=4{,}258$), we measure production churn ratio and added branch tokens \citep{mccabe1976complexity}:
\begin{equation}
  r_{\text{churn}}(m,i) = \frac{\text{Churn}_A^{\text{prod}}(m,i)}{\max(1, \text{Churn}_G^{\text{prod}}(i))},
\end{equation}
\begin{equation}
  \Delta\text{CC}_{\text{add}} = \sum_{\ell \in \text{added}} \mathbb{I}[\ell \text{ introduces } \texttt{if}/\texttt{elif}/\texttt{for}/\texttt{while}/\texttt{except}/\text{boolean op}].
\end{equation}
We define composite structural divergence (Definition 2) as:
\begin{equation}
  D_{\text{struct}}(m,i) = \mathbb{I}\Big[(P_{\text{file}} = 0) \lor (P_{\text{file}} < 1) \lor (r_{\text{churn}} \ge 3 \land \text{Churn}_A^{\text{prod}} \ge 15) \lor (|\mathcal{F}_A^{\text{test}} \setminus \mathcal{F}_G^{\text{test}}| > 0)\Big].
\end{equation}
Group differences use Mann-Whitney U, paired Wilcoxon signed-rank tests, Cliff's $\delta$ \citep{cliff1993dominance}, Benjamini-Hochberg FDR control \citep{benjamini1995fdr}, and Cohen's $\kappa$ \citep{cohen1960kappa}.

\subsection{Counterfactual early-stopping policies}
For trajectory $(m,i)$ with authentic call count $t_{m,i}$ and cost $c_{m,i}$, a uniform step cap $T_{\max}$ yields pro-rata cost $\tilde{c}_{m,i} = c_{m,i}\min(1, T_{\max}/\max(1,t_{m,i}))$. Because models differ widely in native verbosity, we also evaluate a model-calibrated policy scaled to each model's baseline resolved median $\tilde{T}_{\text{res}}^{(m)}$:
\begin{equation}
  R_{\text{ret}}(T) = \frac{\sum_{m,i} \mathbb{I}[y_{m,i}=1 \land t_{m,i} \le T]}{\sum_{m,i} y_{m,i}}, \qquad
  S_{\text{calls}}(T) = 1 - \frac{\sum_{m,i} \min(t_{m,i}, T)}{\sum_{m,i} t_{m,i}},
\end{equation}
\begin{equation}
  T_{\max}^{(m)}(\alpha) = \max\Big(1,\; \operatorname{round}\big(\alpha \cdot \tilde{T}_{\text{res}}^{(m)}\big)\Big), \qquad \alpha \in \{1.0, 1.25, 1.5, \dots, 4.0\}.
\end{equation}
Finally, we fit standardized multivariable logistic regressions ($z_k = (x_k - \mu_k)/\sigma_k$) predicting unresolved failure (Model A, $N=6{,}000$) and structural divergence (Model B, $N=3{,}894$) using 5-fold stratified cross-validation:
\begin{equation}
  \operatorname{logit}\,\Pr(Y_{m,i}=1 \mid \mathbf{z}_{m,i}) = \beta_0 + \sum_{k=1}^{K} \beta_k z_{k,m,i} + \mathbf{u}_m,
\end{equation}
where $\mathbf{u}_m$ absorbs model-level fixed effects.

\section{Empirical results}
\subsection{Model leaderboard and cost-accuracy Pareto frontier}
Across <<N_TRAJ>> runs, agents resolve <<N_RES>> issues (<<POOL_RES_PCT>>\%) at total cost \$<<TOT_SPEND_12>>. Open-weights models achieve <<OPEN_PCT>>\% pooled Pass@1 versus <<PROP_PCT>>\% for proprietary models. Only GPT-5 Mini (<<GPT5M_PCT>>\%, \$<<GPT5M_COST>>) and MiniMax 2.5 (<<MINIMAX_PCT>>\%, \$<<MINIMAX_COST>>) sit on the cost-accuracy Pareto frontier (Table~\ref{tab:leaderboard}, Figure~\ref{fig:pareto}). MiniMax 2.5 ties Gemini 3 Flash (\$<<GFLASH_COST>>) and matches Claude 4.6 Opus (<<OPUS_PCT>>\%, \$<<OPUS_COST>>) at <<OPUS_MINIMAX_X>>x lower total cost.

\begin{table}[t]
\centering
\caption{Model leaderboard, inference economics, and effort-failure split across 12 frontier models (500 instances each). Dagger ($\dagger$) marks cost-accuracy Pareto optimality. Asterisk ($^*$) marks GPT-5.2 Codex aggregate YAML telemetry.}
\label{tab:leaderboard}
\scriptsize
\begin{tabular}{llrrrrrrr}
\toprule
Model & License & Pass@1 ($n$) & 95\% Wilson CI & Spend & \$/Resolved & Fail Spend & Mean Calls & Med. R/U \\
\midrule
<<T1_ROWS>>
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[t]
  \centering
  \includegraphics[width=0.92\textwidth]{../results/figures/fig1_pareto_frontier.pdf}
  \caption{Cost-accuracy Pareto frontier and trajectory efficiency across 12 models. Only GPT-5 Mini and MiniMax 2.5 are non-dominated.}
  \label{fig:pareto}
\end{figure}

\subsection{RQ1: Six-category failure taxonomy}
Across <<N_UNRES>> unresolved runs, zero of 5,998 evaluated patches fail \texttt{git apply} (only two Claude 4.5 Sonnet runs lacked S3 reports). Syntax formatting is effectively solved; instead, <<TSF_PCT>>\% fail during targeted synthesis after exact production-file localization ($J_{\text{file}}=1.0$), <<REG_PCT>>\% induce regressions (162 of 322 passing 100\% of \texttt{FAIL\_TO\_PASS} tests), and <<PARTIAL_PCT>>\% involve partial localization or spillover (Table~\ref{tab:taxonomy}, Figure~\ref{fig:taxonomy}). Across difficulty tiers, Pass@1 falls from <<DIFF_LT15_PCT>>\% (<15 min fixes) to <<DIFF_GT4H_PCT>>\% (>4 hour fixes); partial localization and spillover surge over sevenfold from <<DIFF_LT15_PARTIAL>>\% to <<DIFF_GT4H_PARTIAL>>\%, while single-target synthesis failures fall from <<DIFF_LT15_TSF>>\% to <<DIFF_GT4H_TSF>>\%.

\begin{table}[t]
\centering
\caption{Mutually exclusive six-category failure taxonomy (\% of unresolved runs per model and pooled).}
\label{tab:taxonomy}
\scriptsize
\begin{tabular}{lrrrrrrr}
\toprule
Model & Unres. & Empty & Apply/Rpt & Loc. Miss & Regress. & Partial Loc. & Synth. Fail \\
\midrule
<<T2_ROWS>>
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[t]
  \centering
  \includegraphics[width=0.95\textwidth]{../results/figures/fig2_failure_taxonomy.pdf}
  \caption{(A) Mutually exclusive failure breakdown by model. (B) Resolution rate and failure shift across human difficulty tiers.}
  \label{fig:taxonomy}
\end{figure}

\subsection{RQ2: Structural divergence among test-passing patches}
Among <<N_RES>> resolved runs, <<ANY_DIV_PCT>>\% (<<ANY_DIV_CNT>>) exhibit structural divergence from human fixes (Table~\ref{tab:divergence}, Figure~\ref{fig:divergence}). In particular, <<ZFO_CNT>> test-passing patches (<<ZFO_PCT>>\%) touch zero gold files, while agent patches inflate production churn by 3x or more in <<BLOAT_PCT>>\% of resolved runs and add excess defensive guards (\texttt{try/except} or runtime type checks) in <<DEF_PCT>>\%. Agents added broad \texttt{except Exception} or bare \texttt{except:} handlers in <<BROAD_AGENT>> resolved patches versus <<BROAD_GOLD>> human gold fixes. At an identical 72.8\% Pass@1, GPT-5.2 High shows <<G52H_BLOAT>>\% extreme bloat versus <<G52C_BLOAT>>\% for GPT-5.2 Codex ($\delta = +0.098$). Paired Wilcoxon tests confirm statistically significant agent differences across all 8 AST and diff metrics after Benjamini-Hochberg correction (six reach $q_{\text{BH}} < 10^{-12}$, diff hunks give $q_{\text{BH}} = 1.1 \times 10^{-9}$, and files modified gives $q_{\text{BH}} = 0.0481$, Table~\ref{tab:paired}).

\begin{table}[t]
\centering
\caption{Structural divergence metrics across 4,258 resolved runs, with paired agent-vs-gold churn Wilcoxon BH $q$-values.}
\label{tab:divergence}
\scriptsize
\begin{tabular}{lrrrrrrrrr}
\toprule
Model & Res. & 0-Overlap & Spillover & $\ge$3x Bloat & Def. Excess & Test Leak & Any Div. & Churn Med (p90) & $\delta$ ($q_{\text{BH}}$) \\
\midrule
<<T3_ROWS>>
\bottomrule
\end{tabular}
\end{table}

\begin{table}[t]
\centering
\caption{Pooled paired agent-versus-gold patch comparisons across all 4,258 resolved runs.}
\label{tab:paired}
\small
\begin{tabular}{lrrrr}
\toprule
Metric & Gold Med. (Mean) & Agent Med. (Mean) & Cliff's $\delta$ & Wilcoxon $q_{\text{BH}}$ \\
\midrule
<<T4_PAIRED_ROWS>>
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[t]
  \centering
  \includegraphics[width=0.95\textwidth]{../results/figures/fig3_structural_divergence.pdf}
  \caption{(A) Gold vs. agent production churn distributions. (B) Multi-dimensional structural divergence heatmap by model.}
  \label{fig:divergence}
\end{figure}

\subsection{RQ3: Trajectory economics, effort-failure inversion, and step-cap policies}
Across the 11 uncorrupted telemetry models ($N=5{,}500$), failed trajectories burn \$<<UNRES_SPEND>> of \$<<TOT_SPEND_11>> (<<UNRES_SPEND_PCT>>\% of spend) and <<UNRES_CALLS_PCT>>\% of all API calls. In every model without exception, unresolved trajectories run 1.11x to 1.48x longer than resolved runs (Table~\ref{tab:efi}, Figure~\ref{fig:effort}). Uniform static step caps penalize verbose reasoners unevenly: at $T_{\max}=50$, GPT-5 Mini retains 99.64\% of wins whereas DeepSeek 3.2 retains only 7.71\%. By contrast, model-calibrated caps $T_{\max}^{(m)} = \alpha \cdot \tilde{T}_{\text{res}}^{(m)}$ equalize impact across verbosity regimes, preserving 83.38\% of wins at $\alpha=1.5$ (12.67\% pro-rata cost saved) and 94.32\% at $\alpha=2.0$ (Table~\ref{tab:stopping}).

\begin{table}[t]
\centering
\caption{Per-model effort-failure inversion across all 11 authentic-telemetry models ($N=5{,}500$, Mann-Whitney U with BH FDR).}
\label{tab:efi}
\scriptsize
\begin{tabular}{lrrrrr}
\toprule
Model & Med. Calls Res. [IQR] & Med. Calls Unres. [IQR] & Unres./Res. Ratio & Cliff's $\delta$ & MWU $q_{\text{BH}}$ \\
\midrule
<<T5_EFI_ROWS>>
\bottomrule
\end{tabular}
\end{table}

\begin{table}[t]
\centering
\caption{Counterfactual step-cap policy comparison: uniform ($T_{\max}$) vs. model-calibrated ($\alpha \cdot \tilde{T}_{\text{res}}^{(m)}$) caps ($N=5{,}500$).}
\label{tab:stopping}
\small
\begin{tabular}{lrrrrrr}
\toprule
Policy & Retained Res. & Eff. Pass@1 & Retention (\%) & Calls Saved & Pro-Rata Saved & Cost Total \\
\midrule
<<T6_CAP_ROWS>>
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[t]
  \centering
  \includegraphics[width=0.95\textwidth]{../results/figures/fig4_effort_failure_and_stopping.pdf}
  \caption{(A) Universal effort-failure inversion across all 11 authentic-telemetry models. (B) Uniform vs. model-calibrated stopping frontiers.}
  \label{fig:effort}
\end{figure}

\subsection{RQ4: Cross-model complementarity, repository stratification, and failure predictors}
Average pairwise inter-model agreement is Cohen's $\kappa = <<MEAN_KAPPA>>$. While <<UNAN_CNT>>/500 issues (<<UNAN_PCT>>\%) are solved unanimously by all 12 models, an oracle union reaches <<ORACLE_PCT>>\% (<<ORACLE_CNT>>/500) and <<HC_CNT>> issues (<<HC_PCT>>\%) form a shared hard core where zero models pass (Figure~\ref{fig:agreement}). Across repositories (Table~\ref{tab:repos}), resolution ranges from 85.16\% on \texttt{scikit-learn} down to 22.50\% on \texttt{pylint}, while \texttt{requests} exhibits 40.00\% structural divergence. Multivariable logistic regressions (Figure~\ref{fig:predictors}, Appendix Table~\ref{tab:logreg}) show that failure is driven by human difficulty tier ($\text{OR}=<<PA_DIFF_OR>>$), target test count ($\text{OR}=<<PA_F2P_OR>>$), multi-file patches ($\text{OR}=<<PA_MULTI_OR>>$), and log gold churn ($\text{OR}=<<PA_CHURN_OR>>$, 5-fold CV AUC $= <<AUC_A>>$), whereas structural divergence among resolved runs is overwhelmingly predicted by log API calls ($\text{OR}=<<PB_CALLS_OR>>$, $q_{\text{BH}} < 10^{-12}$, CV AUC $= <<AUC_B>>$).

\begin{table}[t]
\centering
\caption{Cross-repository stratification across all 12 SWE-bench Verified Python repositories.}
\label{tab:repos}
\small
\begin{tabular}{lrrrrr}
\toprule
Repository & Instances & Pass@1 (\%) & Mean Cost (11m) & Med. Churn Ratio & Any Divergence \\
\midrule
<<T7_REPO_ROWS>>
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[t]
  \centering
  \includegraphics[width=0.95\textwidth]{../results/figures/fig5_model_agreement_and_hardcore.pdf}
  \caption{(A) Pairwise Cohen's $\kappa$ agreement matrix. (B) Solve-count distribution, 88.4\% oracle union, and 58-issue hard core.}
  \label{fig:agreement}
\end{figure}

\begin{figure}[t]
  \centering
  \includegraphics[width=0.95\textwidth]{../results/figures/fig6_failure_predictors.pdf}
  \caption{Standardized odds ratios (95\% Wald CI) for Model A (unresolved failure) and Model B (structural divergence).}
  \label{fig:predictors}
\end{figure}

\subsection{Qualitative side-by-side patch case studies}
Four authentic-telemetry trajectories illustrate concrete mechanisms behind these aggregate metrics:
\begin{itemize}[leftmargin=*,nosep]
  \item \textbf{Case 1 (\texttt{django\_\_django-13297}, DeepSeek 3.2, 71 calls, \$0.2549):} Passed all tests with zero file overlap. The human fix wraps context kwargs in \texttt{django/views/generic/base.py} (5 churn lines) using \texttt{lazy(..., type(value))()}, whereas the agent left \texttt{base.py} untouched and added a SQLite \texttt{\_\_conform\_\_} proxy inside \texttt{django/utils/functional.py}.
  \item \textbf{Case 2 (\texttt{sphinx-doc\_\_sphinx-8621}, GPT-5.2 High, 42 calls, \$0.8531):} Passed all tests with 60.5x bloat (121 churn lines and +30 branch tokens vs. the human 2-line lookaround regex edit in \texttt{sphinx/builders/html/transforms.py}).
  \item \textbf{Case 3 (\texttt{psf\_\_requests-2931}, Gemini 3 Pro, 45 calls, \$3.0165):} Passed 1/1 target \texttt{FAIL\_TO\_PASS} test across 7 modified files (24 vs. 5 churn lines) yet failed 1 \texttt{PASS\_TO\_PASS} regression check.
  \item \textbf{Case 4 (\texttt{sphinx-doc\_\_sphinx-9229}, 0/12 Hard Core):} All 12 models failed on this multi-file issue (\$16.75 across 11 telemetry models, averaging 123.6 calls per attempt).
\end{itemize}

\section{Implications, surprises, and threats to validity}
First, reward models and CI pipelines should penalize churn inflation, extraneous file edits, and broad exception handlers rather than binary test pass alone, given the 2.7x bloat split between GPT-5.2 Codex and GPT-5.2 High at identical Pass@1. Second, deployment routers should use model-calibrated alarms ($T_{\max}^{(m)} \approx 2.0\,\tilde{T}_{\text{res}}^{(m)}$) and cross-model escalation instead of uniform step caps. Three initial expectations failed empirically: open-weights MiniMax 2.5 matched top proprietary Pass@1 at 7.5x lower spend than Opus, zero patches failed \texttt{git apply}, and uniform $T_{\max}=50$ devastated verbose models. Limitations include static structural proxies relative to human commits, linear pro-rata cost scaling without prompt-cache nonlinearities, exclusion of Codex from per-instance trajectory distributions due to duplicated S3 logs, and restriction to 12 Python repositories under one bash-only harness.

\section{Open problems and future work}
Four research questions emerge directly from this audit:
\begin{itemize}[leftmargin=*,nosep]
  \item \textbf{Q1 (Minimal-Diff RL Objectives):} Can length- and AST-regularized reinforcement learning preserve Pass@1 while eliminating the 15.52\% structural divergence gap?
  \item \textbf{Q2 (Dynamic Hazard-Based Early Stopping):} Can online trajectory classifiers using edit-churn velocity and test-output entropy beat fixed $\alpha$-multipliers on the cost-retention curve?
  \item \textbf{Q3 (Breaking the 58-Issue Hard Core):} Why do 11.6\% of verified tasks resist all 12 frontier models simultaneously under bash-only execution?
  \item \textbf{Q4 (Immutable Sandboxes and Archive Linters):} Automated schema validators and read-only test mounts should become mandatory in future benchmark releases.
\end{itemize}

\section{Conclusion}
Auditing 6,000 scaffold-controlled trajectories across 12 frontier models shows that the bottleneck in AI software engineering has shifted from patch formatting to targeted semantic precision without maintainability bloat or wasted compute. Nearly four out of ten inference dollars fund failed runs that execute longer than successful fixes, while roughly one in six test-passing patches structurally diverges from human engineering standards. Improving the reliability of autonomous coding agents therefore requires optimizing diff minimalism, regression awareness, and calibrated early stopping alongside Pass@1.

\bibliographystyle{plainnat}
\bibliography{references}

\appendix
\section{Logistic regression coefficients and reproducibility checklist}
Table~\ref{tab:logreg} reports full standardized coefficients from Equation (9). Every dataset fetch, metric table, and figure reproduces deterministically via \texttt{src/01\_fetch\_data.py} through \texttt{src/05\_audit\_paper.py} at \texttt{<<REPO_URL_ESC>>}. All verification scripts are included.

\begin{table}[h]
\centering
\caption{Full standardized multivariable logistic regression results (Model A: unresolved failure, $N=6{,}000$; Model B: structural divergence among resolved runs, $N=3{,}894$), with model fixed effects and BH-adjusted $q$-values.}
\label{tab:logreg}
\scriptsize
\begin{tabular}{llrrrrr}
\toprule
Model & Predictor & $\beta$ & SE & Odds Ratio [95\% CI] & $z$ & $q_{\text{BH}}$ \\
\midrule
<<A1_REG_ROWS>>
\bottomrule
\end{tabular}
\end{table}

\end{document}
"""

    replacements_tex = {
        "<<TITLE>>": title_str,
        "<<AUTHOR>>": author_name,
        "<<AFFIL>>": author_aff,
        "<<EMAIL>>": author_email,
        "<<SCHOLAR_URL>>": scholar_url,
        "<<REPO_URL>>": repo_url,
        "<<REPO_URL_ESC>>": latex_escape(repo_url),
        "<<DATE>>": paper_date,
        "<<N_TRAJ>>": f"{cohort['n_trajectories']:,}",
        "<<N_RES>>": f"{cohort['n_resolved']:,}",
        "<<N_UNRES>>": f"{cohort['n_unresolved']:,}",
        "<<POOL_RES_PCT>>": f"{cohort['pooled_resolve_rate_pct']:.2f}",
        "<<OPEN_PCT>>": f"{cohort['open_weights_pooled_resolve_pct']:.2f}",
        "<<PROP_PCT>>": f"{cohort['proprietary_pooled_resolve_pct']:.2f}",
        "<<TOT_SPEND_12>>": f"{cohort['total_spend_12_models_usd']:,.2f}",
        "<<TOT_SPEND_11>>": f"{tel11['total_spend_usd']:,.2f}",
        "<<UNRES_SPEND>>": f"{tel11['unresolved_spend_usd']:,.2f}",
        "<<UNRES_SPEND_PCT>>": f"{tel11['unresolved_spend_pct']:.2f}",
        "<<UNRES_CALLS_PCT>>": f"{tel11['unresolved_calls_pct']:.2f}",
        "<<GPT5M_PCT>>": f"{gpt5m['resolve_rate_pct']:.1f}",
        "<<GPT5M_COST>>": f"{gpt5m['total_cost_usd']:.2f}",
        "<<MINIMAX_PCT>>": f"{minimax['resolve_rate_pct']:.1f}",
        "<<MINIMAX_COST>>": f"{minimax['total_cost_usd']:.2f}",
        "<<GFLASH_COST>>": f"{gflash['total_cost_usd']:.2f}",
        "<<OPUS_PCT>>": f"{opus['resolve_rate_pct']:.1f}",
        "<<OPUS_COST>>": f"{opus['total_cost_usd']:.2f}",
        "<<OPUS_MINIMAX_X>>": f"{cost_ratio_opus_minimax:.1f}",
        "<<TSF_PCT>>": f"{t2_pooled['targeted_synthesis_failure_pct']:.1f}",
        "<<REG_PCT>>": f"{t2_pooled['regression_induced_pct']:.1f}",
        "<<REG_FULL_F2P>>": f"{t2_pooled['regression_with_full_f2p_count']}",
        "<<REG_CNT>>": f"{t2_pooled['regression_induced_count']}",
        "<<PARTIAL_PCT>>": f"{t2_pooled['partial_loc_spillover_pct']:.1f}",
        "<<ANY_DIV_PCT>>": f"{div_pool['any_divergence_pct']:.2f}",
        "<<ANY_DIV_CNT>>": f"{div_pool['any_divergence_cnt']}",
        "<<ZFO_PCT>>": f"{div_pool['zero_file_overlap_pct']:.2f}",
        "<<ZFO_CNT>>": f"{div_pool['zero_file_overlap_cnt']}",
        "<<BLOAT_PCT>>": f"{div_pool['extreme_bloat_pct']:.2f}",
        "<<DEF_PCT>>": f"{div_pool['defensive_excess_pct']:.2f}",
        "<<BROAD_AGENT>>": f"{div_pool['broad_except_agent_resolved_cnt']}",
        "<<BROAD_GOLD>>": f"{div_pool['broad_except_gold_resolved_cnt']}",
        "<<G52H_BLOAT>>": f"{t3_map['GPT-5.2 High']['extreme_bloat_pct']:.2f}",
        "<<G52C_BLOAT>>": f"{t3_map['GPT-5.2 Codex']['extreme_bloat_pct']:.2f}",
        "<<EFI_DELTA>>": f"{efi['pooled_cliffs_delta']:.3f}",
        "<<EFI_P_TEX>>": fmt_p_tex(efi["pooled_mwu_p"]).strip("$"),
        "<<MEAN_KAPPA>>": f"{agree['mean_pairwise_kappa_all']:.3f}",
        "<<ORACLE_PCT>>": f"{agree['oracle_union_pct']:.1f}",
        "<<ORACLE_CNT>>": f"{agree['oracle_union_count']}",
        "<<HC_CNT>>": f"{agree['hard_core_count']}",
        "<<HC_PCT>>": f"{agree['hard_core_pct']:.1f}",
        "<<DIFF_LT15_PCT>>": f"{diff_map['<15m']['resolve_rate_pct']:.1f}",
        "<<DIFF_GT4H_PCT>>": f"{diff_map['>4h']['resolve_rate_pct']:.1f}",
        "<<DIFF_LT15_PARTIAL>>": f"{diff_map['<15m']['partial_loc_spillover_pct']:.1f}",
        "<<DIFF_GT4H_PARTIAL>>": f"{diff_map['>4h']['partial_loc_spillover_pct']:.1f}",
        "<<DIFF_LT15_TSF>>": f"{diff_map['<15m']['targeted_synthesis_failure_pct']:.1f}",
        "<<DIFF_GT4H_TSF>>": f"{diff_map['>4h']['targeted_synthesis_failure_pct']:.1f}",
        "<<UNAN_CNT>>": f"{agree['unanimous_solved_count']}",
        "<<UNAN_PCT>>": f"{agree['unanimous_solved_pct']:.1f}",
        "<<PA_DIFF_OR>>": f"{pred_a['difficulty_ord']['odds_ratio']:.2f}",
        "<<PA_F2P_OR>>": f"{pred_a['log_f2p_count']['odds_ratio']:.2f}",
        "<<PA_MULTI_OR>>": f"{pred_a['gold_multi_file']['odds_ratio']:.2f}",
        "<<PA_CHURN_OR>>": f"{pred_a['log_gold_churn']['odds_ratio']:.2f}",
        "<<PB_CALLS_OR>>": f"{pred_b['log_api_calls']['odds_ratio']:.2f}",
        "<<AUC_A>>": f"{reg_a['cv_roc_auc']:.4f}",
        "<<AUC_B>>": f"{reg_b['cv_roc_auc']:.4f}",
        "<<T1_ROWS>>": tex_t1_rows(),
        "<<T2_ROWS>>": tex_t2_rows(),
        "<<T3_ROWS>>": tex_t3_rows(),
        "<<T4_PAIRED_ROWS>>": tex_paired_rows(),
        "<<T5_EFI_ROWS>>": tex_efi_rows(),
        "<<T6_CAP_ROWS>>": tex_t6_rows(),
        "<<T7_REPO_ROWS>>": tex_repo_rows(),
        "<<A1_REG_ROWS>>": tex_reg_rows(),
    }
    latex_doc = latex_template
    for k, v in replacements_tex.items():
        latex_doc = latex_doc.replace(k, v)
    (PAPER_DIR / "paper.tex").write_text(latex_doc, encoding="utf-8")

    # =========================================================================
    # Build Single-Column Computer Modern Unicode HTML -> PDF via Chrome
    # =========================================================================
    font_faces_css = build_font_faces()
    fig_uris = {
        f"fig{i}": img_to_data_uri(FIG_DIR / name)
        for i, name in [
            (1, "fig1_pareto_frontier.png"),
            (2, "fig2_failure_taxonomy.png"),
            (3, "fig3_structural_divergence.png"),
            (4, "fig4_effort_failure_and_stopping.png"),
            (5, "fig5_model_agreement_and_hardcore.png"),
            (6, "fig6_failure_predictors.png"),
        ]
    }

    def html_t1_rows() -> str:
        out = []
        for _, r in t1_df.iterrows():
            star = "<sup>&dagger;</sup>" if r["is_pareto_optimal"] else ""
            auth = bool(r["has_authentic_per_instance_telemetry"])
            fail_s = f"{r['spend_on_failure_pct']:.1f}%" if auth else "N/A<sup>*</sup>"
            med_c = f"{r['median_calls_resolved']:.0f} / {r['median_calls_unresolved']:.0f}" if auth else "N/A<sup>*</sup>"
            cls = ' class="pareto-row"' if r["is_pareto_optimal"] else ""
            out.append(
                f"<tr{cls}><td>{html.escape(r['model_short'])}{star}</td><td>{html.escape(r['license_tier'])}</td>"
                f"<td class='num'>{r['resolve_rate_pct']:.1f}% ({int(r['resolved_count'])})</td>"
                f"<td class='num'>[{r['resolve_ci_low_pct']:.1f}, {r['resolve_ci_high_pct']:.1f}]</td>"
                f"<td class='num'>${r['total_cost_usd']:.2f}</td><td class='num'>${r['cost_per_resolved_usd']:.3f}</td>"
                f"<td class='num'>{fail_s}</td><td class='num'>{r['mean_api_calls']:.1f}</td>"
                f"<td class='num'>{med_c}</td></tr>"
            )
        return "\n".join(out)

    def html_t2_rows() -> str:
        out = []
        for r in metrics["table2_failure_taxonomy"]:
            is_pool = r["run_id"] == "POOLED"
            cls = ' class="pooled-row"' if is_pool else ""
            name = "<b>Pooled (All 12 Models)</b>" if is_pool else html.escape(r["model_short"])
            out.append(
                f"<tr{cls}><td>{name}</td><td class='num'>{int(r['unresolved_count'])}</td>"
                f"<td class='num'>{r['empty_no_patch_pct']:.1f}%</td>"
                f"<td class='num'>{r['missing_report_or_apply_fail_pct']:.2f}%</td>"
                f"<td class='num'>{r['localization_miss_pct']:.1f}%</td>"
                f"<td class='num'>{r['regression_induced_pct']:.1f}%</td>"
                f"<td class='num'>{r['partial_loc_spillover_pct']:.1f}%</td>"
                f"<td class='num'>{r['targeted_synthesis_failure_pct']:.1f}%</td></tr>"
            )
        return "\n".join(out)

    def html_t3_rows() -> str:
        out = []
        for r in metrics["table3_structural_divergence"]:
            p90 = t1_map[r["model_short"]]["p90_churn_ratio_resolved"]
            out.append(
                f"<tr><td>{html.escape(r['model_short'])}</td><td class='num'>{int(r['resolved_count'])}</td>"
                f"<td class='num'>{r['zero_file_overlap_pct']:.2f}%</td>"
                f"<td class='num'>{r['scope_spillover_pct']:.1f}%</td>"
                f"<td class='num'>{r['extreme_bloat_pct']:.1f}%</td>"
                f"<td class='num'>{r['defensive_excess_pct']:.1f}%</td>"
                f"<td class='num'>{r['test_file_leakage_pct']:.2f}%</td>"
                f"<td class='num'>{r['any_divergence_pct']:.1f}%</td>"
                f"<td class='num'>{r['median_churn_ratio']:.2f}x ({p90:.2f}x)</td>"
                f"<td class='num'>{r['cliffs_delta_churn']:+.3f} ({fmt_p(r['wilcoxon_q_bh'])})</td></tr>"
            )
        return "\n".join(out)

    def html_paired_rows() -> str:
        out = []
        for pt in paired_tests:
            out.append(
                f"<tr><td>{html.escape(pt['metric'])}</td>"
                f"<td class='num'>{pt['gold_median']:.1f} ({pt['gold_mean']:.2f})</td>"
                f"<td class='num'>{pt['agent_median']:.1f} ({pt['agent_mean']:.2f})</td>"
                f"<td class='num'>{pt['cliffs_delta']:+.3f}</td>"
                f"<td class='num'>{fmt_p(pt['wilcoxon_q_bh'])}</td></tr>"
            )
        return "\n".join(out)

    def html_efi_rows() -> str:
        out = []
        for _, r in mwu_df.iterrows():
            out.append(
                f"<tr><td>{html.escape(r['model_short'])}</td>"
                f"<td class='num'>{r['calls_resolved_median']:.0f} {html.escape(str(r['calls_resolved_iqr']))}</td>"
                f"<td class='num'>{r['calls_unresolved_median']:.1f} {html.escape(str(r['calls_unresolved_iqr']))}</td>"
                f"<td class='num'>{r['unresolved_to_resolved_call_ratio']:.2f}x</td>"
                f"<td class='num'>{r['cliffs_delta']:+.4f}</td>"
                f"<td class='num'>{fmt_p(float(r['mwu_q_bh']))}</td></tr>"
            )
        return "\n".join(out)

    def html_t6_rows() -> str:
        out = []
        for t in [25, 30, 40, 50, 60, 75, 100, 150, 999999]:
            r = sim_map[t]
            cls = ' class="pooled-row"' if t > 1000 else ""
            lbl = "<b>Uncapped Baseline</b>" if t > 1000 else f"Uniform <i>T</i><sub>max</sub> = {t}"
            out.append(
                f"<tr{cls}><td>{lbl}</td><td class='num'>{int(r['retained_resolved_count']):,}</td>"
                f"<td class='num'>{r['retained_resolve_rate_pct']:.2f}%</td>"
                f"<td class='num'>{r['resolve_retention_pct']:.2f}%</td>"
                f"<td class='num'>{r['api_calls_saved_pct']:.2f}%</td>"
                f"<td class='num'>{r['pro_rata_cost_saved_pct']:.2f}%</td>"
                f"<td class='num'>${r['pro_rata_cost_total_usd']:,.2f}</td></tr>"
            )
        for idx, alpha in enumerate([1.0, 1.5, 2.0, 2.25, 3.0]):
            r = cal_map[alpha]
            cls = ' class="cal-divider"' if idx == 0 else ""
            lbl = f"Calibrated &alpha; = {alpha:.2f} (caps {int(r['min_cap_calls'])}-{int(r['max_cap_calls'])})"
            out.append(
                f"<tr{cls}><td>{lbl}</td><td class='num'>{int(r['retained_resolved_count']):,}</td>"
                f"<td class='num'>{r['retained_resolve_rate_pct']:.2f}%</td>"
                f"<td class='num'>{r['resolve_retention_pct']:.2f}%</td>"
                f"<td class='num'>{r['api_calls_saved_pct']:.2f}%</td>"
                f"<td class='num'>{r['pro_rata_cost_saved_pct']:.2f}%</td>"
                f"<td class='num'>${r['pro_rata_cost_total_usd']:,.2f}</td></tr>"
            )
        return "\n".join(out)

    def html_repo_rows() -> str:
        out = []
        for _, r in repo_df.iterrows():
            out.append(
                f"<tr><td><code>{html.escape(r['repo'])}</code></td>"
                f"<td class='num'>{int(r['n_instances'])}</td>"
                f"<td class='num'>{r['resolve_rate_pct']:.2f}%</td>"
                f"<td class='num'>${r['mean_cost_usd_11models']:.4f}</td>"
                f"<td class='num'>{r['median_churn_ratio_resolved']:.2f}x</td>"
                f"<td class='num'>{r['any_divergence_pct']:.2f}%</td></tr>"
            )
        return "\n".join(out)

    def html_reg_rows() -> str:
        out = []
        for _, r in reg_df.iterrows():
            is_first_b = "Model B" in str(r["model"]) and r["feature"] == "difficulty_ord"
            cls = ' class="cal-divider"' if is_first_b else ""
            mlbl = "Model A (Unresolved)" if "Model A" in str(r["model"]) else "Model B (Divergence)"
            flbl = PREDICTOR_LABELS_HTML.get(str(r["feature"]), html.escape(str(r["feature"])))
            out.append(
                f"<tr{cls}><td>{mlbl}</td><td>{flbl}</td>"
                f"<td class='num'>{r['beta']:+.4f}</td><td class='num'>{r['se']:.4f}</td>"
                f"<td class='num'>{r['odds_ratio']:.3f} [{r['or_ci_low']:.3f}, {r['or_ci_high']:.3f}]</td>"
                f"<td class='num'>{r['z']:+.2f}</td><td class='num'>{fmt_p(float(r['q_value']))}</td></tr>"
            )
        return "\n".join(out)

    refs_html_items = "\n".join(
        f'<p id="ref-{rid}" class="ref-item">{rtxt}</p>'
        for rid, rtxt in REFERENCES_LIST
    )

    c1_gold_diff = "\n".join(cases[0].get("gold_patch_excerpt", "").splitlines()[:16])
    c1_agent_diff = "\n".join(cases[0].get("patch_excerpt", "").splitlines()[:16])
    c2_gold_diff = "\n".join(cases[1].get("gold_patch_excerpt", "").splitlines()[:14])
    c2_agent_diff = "\n".join(cases[1].get("patch_excerpt", "").splitlines()[:14])

    html_template = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title><<TITLE>></title>
<style>
<<FONT_FACES>>

@page {
  size: letter portrait;
  margin: 0.92in 0.98in 0.92in 0.98in;
  @bottom-center {
    content: counter(page);
    font-family: 'CMU Serif', Georgia, serif;
    font-size: 9pt;
    color: #222222;
  }
}

body {
  font-family: 'CMU Serif', Georgia, serif;
  font-size: 10.2pt;
  line-height: 1.44;
  color: #111111;
  margin: 0;
  padding: 0;
  text-rendering: geometricPrecision;
}

.paper-header {
  border-top: 2.2pt solid #14558F;
  border-bottom: 0.75pt solid #333333;
  padding: 10pt 0 9pt 0;
  margin-bottom: 14pt;
}
.paper-title {
  font-family: 'CMU Serif', Georgia, serif;
  font-size: 16.8pt;
  font-weight: bold;
  line-height: 1.24;
  text-align: left;
  color: #0D1B2A;
  margin: 0 0 10pt 0;
}
.author-grid {
  display: table;
  width: 100%;
  border-collapse: collapse;
}
.author-col-left {
  display: table-cell;
  width: 55%;
  vertical-align: top;
  padding-right: 12pt;
}
.author-col-right {
  display: table-cell;
  width: 45%;
  vertical-align: top;
  font-size: 9pt;
  line-height: 1.42;
}
.author-name {
  font-weight: bold;
  font-size: 10.5pt;
  color: #111111;
}
.author-affil {
  font-size: 9pt;
  color: #333333;
}
.author-email {
  font-family: 'CMU Typewriter Text', monospace;
  font-size: 8.6pt;
  color: #14558F;
}
a {
  color: #14558F;
  text-decoration: none;
}
a.cite {
  color: #14558F;
}

.abstract-section {
  width: 90%;
  margin: 0 auto 14pt auto;
}
.abstract-heading {
  font-family: 'CMU Sans Serif', sans-serif;
  font-size: 10.8pt;
  font-weight: bold;
  text-align: center;
  color: #0D1B2A;
  margin: 0 0 6pt 0;
}
.abstract-body {
  font-size: 9.3pt;
  line-height: 1.39;
  text-align: justify;
  hyphens: auto;
  margin: 0 0 6pt 0;
}
.keywords-line {
  font-size: 8.9pt;
  line-height: 1.35;
  color: #222222;
  margin: 0;
}

h1 {
  font-family: 'CMU Sans Serif', sans-serif;
  font-size: 12.2pt;
  font-weight: bold;
  color: #0D1B2A;
  margin: 15pt 0 6pt 0;
  break-after: avoid;
}
h1 .sec-num {
  color: #14558F;
  margin-right: 6pt;
}
h2 {
  font-family: 'CMU Sans Serif', sans-serif;
  font-size: 10.5pt;
  font-weight: bold;
  color: #14558F;
  margin: 11pt 0 4pt 0;
  break-after: avoid;
}
p {
  margin: 0 0 7pt 0;
  text-align: justify;
  hyphens: auto;
}
ul, ol {
  margin: 3pt 0 8pt 17pt;
  padding: 0;
}
li {
  margin-bottom: 3.5pt;
  text-align: justify;
}
code {
  font-family: 'CMU Typewriter Text', monospace;
  font-size: 8.9pt;
  color: #1B365D;
}

.eq-row {
  display: table;
  width: 100%;
  margin: 7pt 0 8pt 0;
  break-inside: avoid;
}
.eq-math {
  display: table-cell;
  text-align: center;
  vertical-align: middle;
  font-size: 9.2pt;
  padding: 2pt 6pt;
}
.eq-num {
  display: table-cell;
  width: 34pt;
  text-align: right;
  vertical-align: middle;
  font-size: 9.5pt;
  color: #333333;
}

.takeaway-box {
  border: 1pt solid #14558F;
  background: #F6F9FC;
  border-radius: 3pt;
  padding: 7pt 10pt;
  margin: 9pt 0 11pt 0;
  font-size: 9.3pt;
  line-height: 1.38;
  break-inside: avoid;
}
.takeaway-box b {
  font-family: 'CMU Sans Serif', sans-serif;
  color: #0D1B2A;
}

.shaded-box {
  background: #F4F5F7;
  border-left: 2.5pt solid #4A5568;
  padding: 7pt 10pt;
  margin: 9pt 0 10pt 0;
  font-size: 9.1pt;
  line-height: 1.38;
  break-inside: avoid;
}
.shaded-box .box-title {
  font-family: 'CMU Sans Serif', sans-serif;
  font-weight: bold;
  font-size: 9.4pt;
  color: #1A202C;
  margin-bottom: 3pt;
}

.table-block {
  margin: 10pt 0 12pt 0;
  break-inside: avoid;
}
.table-caption {
  font-size: 9pt;
  line-height: 1.32;
  margin-bottom: 5pt;
  color: #1A1A1A;
  text-align: left;
}
.table-caption b {
  font-family: 'CMU Sans Serif', sans-serif;
  color: #0D1B2A;
}
table {
  width: 100%;
  border-collapse: collapse;
  font-size: 8.2pt;
  line-height: 1.26;
  border-top: 1.3pt solid #14558F;
  border-bottom: 1.3pt solid #14558F;
}
thead th {
  text-align: left;
  font-family: 'CMU Sans Serif', sans-serif;
  font-weight: bold;
  font-size: 7.9pt;
  color: #0D1B2A;
  padding: 4pt 4pt;
  border-bottom: 0.75pt solid #333333;
}
thead th.num, tbody td.num {
  text-align: right;
  font-variant-numeric: tabular-nums;
}
tbody td {
  padding: 2.6pt 4pt;
  vertical-align: top;
}
tr.pareto-row {
  background: #EFF7F4;
}
tr.pooled-row {
  border-top: 0.75pt solid #333333;
  background: #F4F7FA;
}
tr.cal-divider {
  border-top: 0.75pt solid #666666;
}
.table-note {
  font-size: 7.8pt;
  color: #444444;
  margin-top: 3pt;
  line-height: 1.28;
}

.figure-block {
  margin: 11pt 0 12pt 0;
  text-align: center;
  break-inside: avoid;
}
.figure-block img {
  width: 98%;
  height: auto;
  display: block;
  margin: 0 auto 5pt auto;
}
.figure-caption {
  font-size: 9pt;
  line-height: 1.33;
  text-align: justify;
  color: #1A1A1A;
  width: 98%;
  margin: 0 auto;
}
.figure-caption b {
  font-family: 'CMU Sans Serif', sans-serif;
  color: #0D1B2A;
}

.diff-grid {
  display: table;
  width: 100%;
  table-layout: fixed;
  margin-top: 5pt;
  border-collapse: separate;
  border-spacing: 6pt 0;
}
.diff-col {
  display: table-cell;
  width: 50%;
  vertical-align: top;
  background: #FFFFFF;
  border: 0.6pt solid #CBD5E0;
  border-radius: 2pt;
  padding: 4pt 5pt;
}
.diff-col-head {
  font-family: 'CMU Sans Serif', sans-serif;
  font-size: 7.8pt;
  font-weight: bold;
  color: #14558F;
  margin-bottom: 3pt;
  border-bottom: 0.5pt solid #E2E8F0;
  padding-bottom: 2pt;
}
.diff-col pre {
  font-family: 'CMU Typewriter Text', monospace;
  font-size: 6.7pt;
  line-height: 1.22;
  margin: 0;
  white-space: pre-wrap;
  word-break: break-word;
  color: #1A202C;
}

.ref-item {
  font-size: 8.6pt;
  line-height: 1.33;
  margin: 0 0 4.5pt 16pt;
  text-indent: -16pt;
  text-align: left;
}
</style>
</head>
<body>

<div class="paper-header">
  <div class="paper-title"><<TITLE>></div>
  <div class="author-grid">
    <div class="author-col-left">
      <div class="author-name"><<AUTHOR>></div>
      <div class="author-affil"><<AFFIL>></div>
      <div class="author-email"><<EMAIL>></div>
    </div>
    <div class="author-col-right">
      <div><b>GitHub:</b> <a href="<<REPO_URL>>"><<REPO_URL>></a></div>
      <div><b>Google Scholar:</b> <a href="<<SCHOLAR_URL>>">Google Scholar Profile</a></div>
      <div><b>Date:</b> <<DATE>></div>
    </div>
  </div>
</div>

<div class="abstract-section">
  <div class="abstract-heading">Abstract</div>
  <p class="abstract-body">
    Headline leaderboard metrics on SWE-bench Verified obscure how frontier coding agents actually break down, what fraction of inference compute funds failed trajectories, and whether test-passing patches respect human engineering discipline. To separate foundation-model behavior from scaffold engineering confounds, we audit all <b><<N_TRAJ>></b> trajectories produced by <b>12 frontier models</b> (8 proprietary, 4 open-weights) running the identical minimalist bash-only harness (<code>mini-SWE-agent v2.0.0</code>, single attempt) on all <b>500 SWE-bench Verified</b> tasks. Across <<N_RES>> resolved runs (<<POOL_RES_PCT>>%), two models anchor the empirical cost-accuracy Pareto frontier: GPT-5 Mini (<<GPT5M_PCT>>% at $<<GPT5M_COST>>) and open-weights MiniMax 2.5 (<<MINIMAX_PCT>>% at $<<MINIMAX_COST>>), which ties Gemini 3 Flash ($<<GFLASH_COST>>) and matches Claude 4.6 Opus (<<OPUS_PCT>>%, $<<OPUS_COST>>) at <<OPUS_MINIMAX_X>>x lower total spend. Classifying all <<N_UNRES>> unresolved runs into a mutually exclusive six-category taxonomy proves that syntax and patch application are effectively solved (0 of 5,998 evaluated patches failed <code>git apply</code>); instead, <<TSF_PCT>>% fail during targeted synthesis after exact production-file localization, <<REG_PCT>>% induce regressions on <code>PASS_TO_PASS</code> checks (with <<REG_FULL_F2P>> of <<REG_CNT>> passing all target bug tests), and <<PARTIAL_PCT>>% exhibit partial localization or spillover. Among the <<N_RES>> test-passing patches, <<ANY_DIV_PCT>>% (<<ANY_DIV_CNT>>) diverge structurally from human commits: <<BLOAT_PCT>>% inflate production churn by at least 3x, <<DEF_PCT>>% add excess defensive guards, and <<ZFO_PCT>>% (<<ZFO_CNT>> patches) pass every test while touching zero files from the human gold commit. At identical 72.8% Pass@1, GPT-5.2 High exhibits <<G52H_BLOAT>>% extreme bloat versus <<G52C_BLOAT>>% for GPT-5.2 Codex. Across 11 models with uncorrupted per-instance telemetry (<i>N</i> = 5,500), <b><<UNRES_SPEND_PCT>>%</b> of total API spend ($<<UNRES_SPEND>> of $<<TOT_SPEND_11>>) is consumed by failed trajectories, which run 1.11x to 1.48x longer than resolved runs across every model (pooled Cliff's &delta; = <<EFI_DELTA>>, <i>p</i> <<EFI_P_HTML>>). Finally, all 12 models fail simultaneously on a 58-issue hard core (11.6%), whereas an oracle union solves 88.4% (442/500).
  </p>
  <p class="keywords-line"><b>Keywords:</b> Automated Program Repair, AI Software Engineering, Coding Agents, SWE-bench Verified, Patch Overfitting, Maintainability Debt, Trajectory Economics</p>
</div>

<h1><span class="sec-num">1</span>Introduction</h1>
<p>Autonomous repository agents have moved AI-assisted software development beyond single-function autocomplete toward multi-file bug diagnosis, iterative patch synthesis, and shell-driven test execution (<<CITE_JIMENEZ>>; <<CITE_YANG>>; <<CITE_WANG_OH>>). On SWE-bench Verified (<<CITE_CHOWDHURY>>), frontier coding models now surpass 75% Pass@1 resolution. Yet relying on single-attempt pass rates leaves three practical questions open for engineering organizations, benchmark maintainers, and post-training researchers.</p>

<p>First, public agent leaderboards confound foundation-model reasoning with scaffold design. Competing systems alter repository retrieval indices, AST navigation primitives, retry orchestration, and specialized editing abstractions (<<CITE_ZHANG_ACR>>; <<CITE_XIA>>). Comparing models evaluated under mismatched harnesses prevents attributing accuracy gaps, patch quality, or inference costs to the underlying weights.</p>

<p>Second, binary test-suite success conceals semantic fragility and maintainability debt. Classic automated program repair (APR) studies demonstrated that test-passing patches are often plausible workarounds that bypass failing assertions without fixing root causes (<<CITE_QI>>; <<CITE_SMITH>>; <<CITE_LEGOUES>>). Recent SWE-bench audits confirm that weak tests and alternative control-flow paths allow structurally divergent solutions to pass verification (<<CITE_WANG_DIFF>>; <<CITE_YU>>).</p>

<p>Third, interactive coding agents carry asymmetric compute risk. Because unproductive sessions rarely recognize failure early, stalled trajectories continue issuing tool calls until token or iteration limits expire, mirroring the fault-localization search overhead documented in classical APR (<<CITE_LIU>>).</p>

<p>To eliminate scaffold variance completely, we audit all <b><<N_TRAJ>></b> real patches and execution reports produced by <b>12 frontier models</b> executing the identical minimalist bash-only agent, <code>mini-SWE-agent v2.0.0</code> (<<CITE_LIERET>>), across all <b>500 SWE-bench Verified</b> tasks. We address four research questions:</p>
<ul>
  <li><b>RQ1 (Failure Anatomy):</b> Where do frontier coding models fail along the pipeline from patch formatting and file localization to regression avoidance and targeted synthesis?</li>
  <li><b>RQ2 (Structural Divergence and Maintainability):</b> How frequently do test-passing agent patches diverge from human commits in file scope, churn inflation, incremental branching, defensive boilerplate, and test-file boundaries?</li>
  <li><b>RQ3 (Trajectory Economics):</b> What share of inference dollars and API calls goes to unresolved runs, and how do uniform versus model-calibrated early-stopping thresholds alter the cost-retention frontier?</li>
  <li><b>RQ4 (Complementarity and Predictors):</b> How strongly do frontier models fail on a shared hard core, how does performance vary across Python repositories, and which issue or trajectory properties predict failure and divergence?</li>
</ul>

<div class="takeaway-box">
  <b>Summary.</b> Under identical bash-only scaffolding, patch syntax/application errors have fallen to 0 / 5,998 evaluated runs. The main reliability challenges are semantic precision (39.21% targeted synthesis failure, 18.48% regressions), structural debt (15.52% diverging resolved patches, 120 zero-file-overlap passes), and compute waste (38.23% of spend spent on failed runs that last significantly longer than wins across every model).
</div>

<h1><span class="sec-num">2</span>Background and related work</h1>
<h2>2.1 Plausible patches and overfitting in program repair</h2>
<p>A decade of APR literature established that passing an incomplete test suite does not ensure repair correctness. <<CITE_QI_T>> showed that most patches generated by early search-based repair systems were test-passing workarounds such as deleting broken checks. <<CITE_SMITH_T>> proved against independent held-out suites that overfitting increases as test coverage drops, while <<CITE_LEGOUES_T>> framed patch maintainability and human acceptability as co-equal objectives alongside fix rate. <<CITE_LIU_T>> further quantified that imperfect fault localization drives heavy candidate-search waste. Recent empirical work on SWE-bench extended these concerns to LLM agents: <<CITE_WANG_DIFF_T>> documented semantic differences between agent and developer fixes on solved issues, and <<CITE_YU_T>> uncovered insufficient assertions through automated test augmentation. Our audit adds scaffold-controlled, 12-model paired statistical comparisons of churn, branch complexity, and defensive boilerplate across all 4,258 resolved runs.</p>

<h2>2.2 Scaffold heterogeneity and benchmark integrity</h2>
<p>Modern coding agent frameworks differ substantially in action spaces. Systems such as SWE-agent (<<CITE_YANG>>), AutoCodeRover (<<CITE_ZHANG_ACR>>), Agentless (<<CITE_XIA>>), and OpenHands (<<CITE_WANG_OH>>) combine custom file viewers, AST symbol search, and execution sandboxes. While specialized interfaces boost peak resolution, they obscure model-intrinsic failure patterns. Meanwhile, evaluation audits on SWE-bench Live (<<CITE_ZHANG_LIVE>>) and contamination analyses (<<CITE_PRATHIF>>) warn against treating static repository scores as uncontaminated reasoning measures. Auditing <code>mini-SWE-agent v2.0.0</code> logs holds the bash interface fixed across 12 proprietary and open-weights models, while also uncovering four real data-integrity flaws inside public benchmark archives.</p>

<h1><span class="sec-num">3</span>Experimental design and definitions</h1>
<h2>3.1 Corpus selection and upstream telemetry integrity audit</h2>
<p>We extract all 500 gold tasks from SWE-bench Verified (<<CITE_CHOWDHURY>>) spanning 12 mature Python repositories, alongside official <code>mini-SWE-agent v2.0.0</code> single-attempt logs for 12 models released between late 2025 and early 2026: 8 proprietary (Claude 4.6 Opus, Claude 4.5 Sonnet, Claude 4.5 Haiku, GPT-5.2 High, GPT-5.2 Codex, GPT-5 Mini, Gemini 3 Flash, Gemini 3 Pro) and 4 open-weights (MiniMax 2.5, GLM-5, Kimi K2.5, DeepSeek 3.2). All 6,000 <code>patch.diff</code> files and 5,998 available <code>report.json</code> test execution reports are parsed directly from the official SWE-bench S3 repository.</p>

<div class="shaded-box">
  <div class="box-title">Upstream Telemetry Integrity Audit (Four Public Archive Anomalies)</div>
  Systematic verification of raw S3 and GitHub leaderboard files surfaced four real upstream defects handled via strict sample separation:
  <ol style="margin: 3pt 0 2pt 16pt;">
    <li><b>Duplicated Codex Trajectory Archive:</b> In S3, <code>gpt-5-2-codex/trajs/</code> stores identical JSON trajectory files copied from <code>gpt-5-2-high/trajs/</code> (byte-for-byte duplicate call counts and costs), whereas its 500 <code>patch.diff</code> and <code>report.json</code> files are authentic and distinct. We therefore include GPT-5.2 Codex across all 12-model patch, taxonomy, and agreement analyses (<i>N</i> = 6,000), use its verified YAML aggregate spend ($224.71) and mean calls (28.07), and exclude it from per-instance trajectory distributions (<i>N</i> = 5,500 across 11 authentic-telemetry models).</li>
    <li><b>Corrupted GitHub Pass Booleans:</b> For Gemini 3 Pro, the GitHub summary <code>per_instance_details.json</code> erroneously flags every instance as <code>resolved: false</code>, whereas official S3 <code>report.json</code> files record 353/500 passes (70.60%, vs. 69.6% YAML summary).</li>
    <li><b>Mixed Report Schemas:</b> Of 5,998 S3 reports, 492 wrap metrics under an outer instance-ID key and 5,506 use flat top-level schemas; our normalizer handles both deterministically.</li>
    <li><b>Missing S3 Reports:</b> Two Claude 4.5 Sonnet instances (<code>django__django-13315</code> and <code>django__django-14376</code>) return HTTP 404 for <code>report.json</code> and are isolated in the Missing Report category.</li>
  </ol>
</div>

<h2>3.2 Mathematical definitions and statistical protocol</h2>
<p>Uncertainty on single-attempt Pass@1 rates uses the two-sided 95% Wilson score confidence interval (<<CITE_WILSON>>):</p>
<div class="eq-row">
  <div class="eq-math">CI<sub>95%</sub>(<i>p</i>&#770;) = [ <i>p</i>&#770; + <i>z</i><sup>2</sup>/(2<i>n</i>) &plusmn; <i>z</i> &radic;( <i>p</i>&#770;(1 &minus; <i>p</i>&#770;)/<i>n</i> + <i>z</i><sup>2</sup>/(4<i>n</i><sup>2</sup>) ) ] / (1 + <i>z</i><sup>2</sup>/<i>n</i>), &nbsp;&nbsp; <i>z</i> = 1.96.</div>
  <div class="eq-num">(1)</div>
</div>

<p>Let <i>F</i><sub>A</sub><sup>prod</sup>(<i>m</i>, <i>i</i>) and <i>F</i><sub>G</sub><sup>prod</sup>(<i>i</i>) denote the sets of non-test production Python files edited by model <i>m</i> and by the human maintainer on instance <i>i</i>. File localization precision, recall, and Jaccard overlap are defined as:</p>
<div class="eq-row">
  <div class="eq-math"><i>P</i><sub>file</sub> = |<i>F</i><sub>A</sub><sup>prod</sup> &cap; <i>F</i><sub>G</sub><sup>prod</sup>| / |<i>F</i><sub>A</sub><sup>prod</sup>|, &nbsp;&nbsp; <i>R</i><sub>file</sub> = |<i>F</i><sub>A</sub><sup>prod</sup> &cap; <i>F</i><sub>G</sub><sup>prod</sup>| / |<i>F</i><sub>G</sub><sup>prod</sup>|,<br><i>J</i><sub>file</sub> = |<i>F</i><sub>A</sub><sup>prod</sup> &cap; <i>F</i><sub>G</sub><sup>prod</sup>| / |<i>F</i><sub>A</sub><sup>prod</sup> &cup; <i>F</i><sub>G</sub><sup>prod</sup>|.</div>
  <div class="eq-num">(2)</div>
</div>

<p><b>Definition 1 (Mutually Exclusive Six-Category Failure Taxonomy).</b> Every unresolved trajectory (<i>y</i><sub><i>m</i>,<i>i</i></sub> = 0, <i>n</i> = 1,742) maps deterministically to exactly one terminal category ordered by execution stage:</p>
<div class="eq-row">
  <div class="eq-math">
    <i>C</i>(<i>m</i>, <i>i</i>) = Empty if patch = &empty;; &nbsp; else Missing Report/Apply if &not;report &or; &not;applied; &nbsp; else Loc. Miss if |<i>F</i><sub>A</sub><sup>prod</sup> &cap; <i>F</i><sub>G</sub><sup>prod</sup>| = 0; &nbsp; else Regression if |<i>P</i><sub>fail</sub>| &gt; 0; &nbsp; else Partial/Spillover if <i>J</i><sub>file</sub> &lt; 1; &nbsp; else Targeted Synthesis Failure.
  </div>
  <div class="eq-num">(3)</div>
</div>

<p>On resolved patches (<i>y</i><sub><i>m</i>,<i>i</i></sub> = 1, <i>n</i> = 4,258), we quantify relative production line churn (added plus deleted lines in non-test files) and incremental diff-level branch complexity tokens (&Delta;CC<sub>add</sub>, adapting <<CITE_MCCABE_T>>):</p>
<div class="eq-row">
  <div class="eq-math"><i>r</i><sub>churn</sub>(<i>m</i>, <i>i</i>) = Churn<sub>A</sub><sup>prod</sup>(<i>m</i>, <i>i</i>) / max(1, Churn<sub>G</sub><sup>prod</sup>(<i>i</i>)),</div>
  <div class="eq-num">(4)</div>
</div>
<div class="eq-row">
  <div class="eq-math">&Delta;CC<sub>add</sub> = &Sigma;<sub>&ell; &isin; added</sub> <b>I</b>[&ell; introduces <code>if</code> / <code>elif</code> / <code>for</code> / <code>while</code> / <code>except</code> / boolean op].</div>
  <div class="eq-num">(5)</div>
</div>

<p><b>Definition 2 (Composite Structural Divergence).</b> A test-passing patch exhibits composite structural divergence if it satisfies zero gold file overlap, scope spillover, extreme bloat (&ge;3x gold churn with &ge;15 agent lines), or leaked modifications to unrequested test files:</p>
<div class="eq-row">
  <div class="eq-math"><i>D</i><sub>struct</sub>(<i>m</i>, <i>i</i>) = <b>I</b>[ (<i>P</i><sub>file</sub> = 0) &or; (<i>P</i><sub>file</sub> &lt; 1) &or; (<i>r</i><sub>churn</sub> &ge; 3.0 &and; Churn<sub>A</sub><sup>prod</sup> &ge; 15) &or; (|<i>F</i><sub>A</sub><sup>test</sup> \ <i>F</i><sub>G</sub><sup>test</sup>| &gt; 0) ].</div>
  <div class="eq-num">(6)</div>
</div>

<p>We also track defensive excess independently whenever an agent adds strictly more <code>try/except</code> blocks or runtime type checks (<code>isinstance</code>, <code>hasattr</code>) than the human commit. Non-parametric comparisons use paired Wilcoxon signed-rank tests (resolved diffs), two-sided Mann-Whitney U tests (trajectory lengths), non-parametric Cliff's &delta; (<<CITE_CLIFF>>), and Benjamini-Hochberg false discovery rate (FDR) control across test families (<<CITE_BH>>).</p>

<h2>3.3 Counterfactual stopping policies and regression modeling</h2>
<p>Given call count <i>t</i><sub><i>m</i>,<i>i</i></sub> and API cost <i>c</i><sub><i>m</i>,<i>i</i></sub> across the 11 authentic-telemetry models (<i>N</i> = 5,500), a uniform step budget <i>T</i><sub>max</sub> yields pro-rata cost <i>c&#771;</i><sub><i>m</i>,<i>i</i></sub> = <i>c</i><sub><i>m</i>,<i>i</i></sub> min(1, <i>T</i><sub>max</sub> / max(1, <i>t</i><sub><i>m</i>,<i>i</i></sub>)). Resolution retention and call savings obey:</p>
<div class="eq-row">
  <div class="eq-math"><i>R</i><sub>ret</sub>(<i>T</i>) = &Sigma; <b>I</b>[<i>y</i><sub><i>m</i>,<i>i</i></sub>=1 &and; <i>t</i><sub><i>m</i>,<i>i</i></sub> &le; <i>T</i>] / &Sigma; <i>y</i><sub><i>m</i>,<i>i</i></sub>, &nbsp;&nbsp;&nbsp; <i>S</i><sub>calls</sub>(<i>T</i>) = 1 &minus; &Sigma; min(<i>t</i><sub><i>m</i>,<i>i</i></sub>, <i>T</i>) / &Sigma; <i>t</i><sub><i>m</i>,<i>i</i></sub>.</div>
  <div class="eq-num">(7)</div>
</div>
<p>Because baseline resolved medians vary nearly 5x across models (16 calls for GPT-5 Mini to 79 for DeepSeek 3.2), we contrast uniform caps against a model-calibrated multiplier rule anchored to each model's resolved median <i>T&#771;</i><sub>res</sub><sup>(<i>m</i>)</sup>:</p>
<div class="eq-row">
  <div class="eq-math"><i>T</i><sub>max</sub><sup>(<i>m</i>)</sup>(&alpha;) = max(1, round(&alpha; &middot; <i>T&#771;</i><sub>res</sub><sup>(<i>m</i>)</sup>)), &nbsp;&nbsp; &alpha; &isin; {1.00, 1.25, 1.50, ..., 4.00}.</div>
  <div class="eq-num">(8)</div>
</div>
<p>Inter-model agreement is measured via pairwise Cohen's &kappa; (<<CITE_COHEN>>). Finally, we fit standardized multivariable logistic regressions with model fixed effects <i>u</i><sub><i>m</i></sub> and 5-fold stratified cross-validation predicting unresolved failure (Model A, <i>N</i> = 6,000) and structural divergence (Model B, <i>N</i> = 3,894):</p>
<div class="eq-row">
  <div class="eq-math">logit Pr(<i>Y</i><sub><i>m</i>,<i>i</i></sub> = 1 | <b>z</b><sub><i>m</i>,<i>i</i></sub>) = &beta;<sub>0</sub> + &Sigma;<sub><i>k</i></sub> &beta;<sub><i>k</i></sub> <i>z</i><sub><i>k</i>,<i>m</i>,<i>i</i></sub> + <i>u</i><sub><i>m</i></sub>.</div>
  <div class="eq-num">(9)</div>
</div>

<h1><span class="sec-num">4</span>Empirical results</h1>
<h2>4.1 Model leaderboard and cost-accuracy Pareto frontier</h2>
<p>Across <<N_TRAJ>> trajectories, the 12 models resolve <b><<N_RES>></b> issues (<<POOL_RES_PCT>>% pooled Pass@1) for $<<TOT_SPEND_12>> total inference cost (Table 1, Figure 1). Open-weights models average <<OPEN_PCT>>% Pass@1 versus <<PROP_PCT>>% across proprietary systems. Two models form the empirical cost-accuracy Pareto frontier: GPT-5 Mini (<<GPT5M_PCT>>% at $<<GPT5M_COST>>) and open-weights MiniMax 2.5 (<<MINIMAX_PCT>>% at $<<MINIMAX_COST>>). MiniMax 2.5 ties Gemini 3 Flash ($<<GFLASH_COST>>) at top Pass@1, edges out Claude 4.6 Opus (<<OPUS_PCT>>%, $<<OPUS_COST>>) at <<OPUS_MINIMAX_X>>x lower spend, and costs <<GPRO_MINIMAX_X>>x less than Gemini 3 Pro (<<GPRO_PCT>>%, $<<GPRO_COST>>). Per successful fix, MiniMax 2.5 ($0.097) and GPT-5 Mini ($0.084) remain over 10x cheaper than Gemini 3 Pro ($1.360).</p>

<div class="table-block">
  <div class="table-caption"><b>Table 1:</b> Model leaderboard, inference economics, and effort-failure split across 12 frontier models (500 SWE-bench Verified instances each). Dagger (&dagger;) marks non-dominated cost-accuracy Pareto frontier models; shaded rows highlight frontier anchors.</div>
  <table>
    <thead>
      <tr>
        <th>Model</th><th>License</th><th class="num">Pass@1 (<i>n</i>)</th><th class="num">95% Wilson CI</th><th class="num">Spend</th><th class="num">$/Res.</th><th class="num">Fail $ %</th><th class="num">Mean Calls</th><th class="num">Med. R / U</th>
      </tr>
    </thead>
    <tbody>
      <<T1_ROWS>>
    </tbody>
  </table>
  <div class="table-note">*GPT-5.2 Codex aggregate spend ($224.71) and mean calls (28.1) originate from verified <code>metadata.yaml</code> logs due to duplicated S3 <code>trajs/</code> files.</div>
</div>

<div class="figure-block">
  <img src="<<FIG1_URI>>" alt="Figure 1: Cost-Accuracy Pareto Frontier">
  <div class="figure-caption"><b>Figure 1.</b> Cost-accuracy Pareto frontier and trajectory efficiency across 12 models under identical bash-only scaffolding. Marker color encodes median resolved production churn ratio (viridis scale spanning 1.00x to 2.00x), while marker shape separates proprietary (circles) from open-weights (diamonds) releases. Only GPT-5 Mini and MiniMax 2.5 are Pareto-optimal.</div>
</div>

<h2>4.2 RQ1: Six-category failure anatomy</h2>
<p>Classifying all <<N_UNRES>> unresolved runs via Equation (3) shows a clear shift in where agents fail (Table 2, Figure 2A). Across all 5,998 trajectories possessing an evaluation report, <b>zero patches failed <code>git apply</code></b>; patch syntax and unified-diff formatting are completely solved under bash-only execution. Empty submissions account for just <<EMPTY_PCT>>% (<<EMPTY_CNT>> runs, led by Gemini 3 Pro at 17.0% and GPT-5 Mini at 10.1%). Instead, <b><<TSF_PCT>>%</b> (<<TSF_CNT>> failures) are targeted synthesis failures where the agent edits the exact production file set (<i>J</i><sub>file</sub> = 1.0) with zero existing-test regressions yet fails target bug assertions (128 pass partial <code>FAIL_TO_PASS</code> cases). Another <b><<REG_PCT>>%</b> (<<REG_CNT>>) break existing <code>PASS_TO_PASS</code> tests, including <<REG_FULL_F2P>> fixes that pass 100% of target bug tests while breaking unrelated invariants. Partial localization or spillover accounts for <<PARTIAL_PCT>>% (<<PARTIAL_CNT>>), and complete localization misses account for <<LOC_PCT>>% (<<LOC_CNT>>).</p>

<p>Failure anatomy shifts systematically with human repair difficulty (Figure 2B). Pooled Pass@1 drops from <b><<DIFF_LT15_PCT>>%</b> on &lt;15 min issues (<i>n</i> = 194) to <b><<DIFF_15M_1H_PCT>>%</b> on 15 min-1 hour issues (<i>n</i> = 261), <b><<DIFF_1H_4H_PCT>>%</b> on 1-4 hour issues (<i>n</i> = 42), and <b><<DIFF_GT4H_PCT>>%</b> on &gt;4 hour issues (<i>n</i> = 3). As complexity rises, partial localization and spillover surge over sevenfold from <<DIFF_LT15_PARTIAL>>% to <<DIFF_GT4H_PARTIAL>>%, while single-file targeted synthesis failures drop from <<DIFF_LT15_TSF>>% to <<DIFF_GT4H_TSF>>%.</p>

<div class="table-block">
  <div class="table-caption"><b>Table 2:</b> Mutually exclusive six-category failure taxonomy (% of unresolved runs per model and pooled across all 1,742 failures).</div>
  <table>
    <thead>
      <tr>
        <th>Model</th><th class="num">Unres.</th><th class="num">Empty Patch</th><th class="num">Apply/Report</th><th class="num">Loc. Miss</th><th class="num">Regression</th><th class="num">Partial Loc.</th><th class="num">Synth. Fail</th>
      </tr>
    </thead>
    <tbody>
      <<T2_ROWS>>
    </tbody>
  </table>
</div>

<div class="figure-block">
  <img src="<<FIG2_URI>>" alt="Figure 2: Failure Taxonomy">
  <div class="figure-caption"><b>Figure 2.</b> (A) Mutually exclusive six-category failure distribution across all 12 models and pooled unresolved runs (<i>n</i> = 1,742). (B) Pass@1 decay and failure shift toward localization misses and spillover across SWE-bench Verified human difficulty tiers.</div>
</div>

<h2>4.3 RQ2: Structural divergence and maintainability debt</h2>
<p>Passing all tests does not imply parity with human engineering changes. Among all <<N_RES>> resolved trajectories, <b><<ANY_DIV_PCT>>%</b> (<<ANY_DIV_CNT>> patches) exhibit composite structural divergence under Equation (6) (Table 3, Figure 3). Specifically, <b><<BLOAT_PCT>>%</b> (<<BLOAT_CNT>>) inflate production line churn by at least 3.0x (&ge;15 lines), <b><<SPILL_PCT>>%</b> (<<SPILL_CNT>>) modify extraneous production files outside the gold patch, <b><<DEF_PCT>>%</b> (<<DEF_CNT>>) inject defensive excess (adding broad <code>except Exception</code> or bare <code>except:</code> handlers in <<BROAD_AGENT>> resolved runs versus <<BROAD_GOLD>> in human commits), and <<TL_RES_PCT>>% (<<TL_RES_CNT>> resolved; 34 across all 6,000 runs) modify unrequested test files.</p>

<p>In particular, <b><<ZFO_CNT>> test-passing patches (<<ZFO_PCT>>%) exhibit zero file overlap</b> (<i>P</i><sub>file</sub> = 0) with the human gold patch, while achieving only <<HUNK_HIT_PCT>>% hunk proximity overall (within &plusmn;15 lines of gold hunks, rising to <<HUNK_GIVEN_TP_PCT>>% when at least one gold file matches). Moreover, two models from the same provider achieving identical <b>72.8% Pass@1</b> diverge sharply in editing style: <b>GPT-5.2 High</b> exhibits <b><<G52H_BLOAT>>%</b> extreme bloat and 29.95% composite divergence (Cliff's &delta; = +0.417), whereas code-tuned <b>GPT-5.2 Codex</b> reduces extreme bloat 2.7x to <b><<G52C_BLOAT>>%</b> (&delta; = +0.098). Across all 8 AST and diff metrics (Table 4), agent patches differ significantly from human commits after Benjamini-Hochberg correction (six metrics reach <i>q</i><sub>BH</sub> &lt; 10<sup>-12</sup>, diff hunks give <i>q</i><sub>BH</sub> = 1.1 &times; 10<sup>-9</sup>, and production files give <i>q</i><sub>BH</sub> = 0.0481).</p>

<div class="table-block">
  <div class="table-caption"><b>Table 3:</b> Structural divergence and maintainability debt among test-passing patches (<i>n</i> = 4,258 resolved runs), with paired agent-vs-gold churn Cliff's &delta; and Wilcoxon BH <i>q</i>-values.</div>
  <table>
    <thead>
      <tr>
        <th>Model</th><th class="num">Res.</th><th class="num">0-Overlap</th><th class="num">Spillover</th><th class="num">&ge;3x Bloat</th><th class="num">Def. Excess</th><th class="num">Test Leak</th><th class="num">Any Div.</th><th class="num">Churn Med (p90)</th><th class="num">&delta; (<i>q</i><sub>BH</sub>)</th>
      </tr>
    </thead>
    <tbody>
      <<T3_ROWS>>
    </tbody>
  </table>
</div>

<div class="table-block">
  <div class="table-caption"><b>Table 4:</b> Pooled paired Wilcoxon signed-rank comparisons between agent and gold patches across all 4,258 resolved runs.</div>
  <table>
    <thead>
      <tr>
        <th>Metric (Production Diff Scope)</th><th class="num">Gold Median (Mean)</th><th class="num">Agent Median (Mean)</th><th class="num">Cliff's &delta;</th><th class="num">Wilcoxon <i>q</i><sub>BH</sub></th>
      </tr>
    </thead>
    <tbody>
      <<T4_PAIRED_ROWS>>
    </tbody>
  </table>
</div>

<div class="figure-block">
  <img src="<<FIG3_URI>>" alt="Figure 3: Structural Divergence">
  <div class="figure-caption"><b>Figure 3.</b> (A) Distribution of production line churn ratios across models against the 1.0x human parity baseline and 3.0x extreme-bloat threshold. (B) Model-by-dimension structural divergence heatmap showing the 2.7x bloat contrast between GPT-5.2 High and GPT-5.2 Codex at identical 72.8% Pass@1.</div>
</div>

<h2>4.4 RQ3: Trajectory economics and uniform vs. calibrated stopping</h2>
<p>Across the 11 authentic-telemetry models (<i>N</i> = 5,500), <b><<UNRES_SPEND_PCT>>% of total inference dollars ($<<UNRES_SPEND>> of $<<TOT_SPEND_11>>)</b> and <<UNRES_CALLS_PCT>>% of all API calls (<<UNRES_CALLS:,>> of <<TOT_CALLS:,>>) are spent on unresolved runs. Every model displays statistically significant <b>effort-failure inversion</b> (Table 5, Figure 4A): median unresolved trajectory lengths run 1.11x (Gemini 3 Pro, &delta; = +0.143) to 1.48x (Claude 4.6 Opus, &delta; = +0.363) longer than resolved trajectories (pooled 60 vs. 44 calls, Cliff's &delta; = <<EFI_DELTA>>, <i>p</i> <<EFI_P_HTML>>).</p>

<p>Table 6 and Figure 4B quantify counterfactual early stopping across both uniform and model-calibrated budgets (Equations 7-8). A static uniform ceiling such as <i>T</i><sub>max</sub> = 50 cuts 25.35% of calls overall, yet severely penalizes verbose reasoners (DeepSeek 3.2 drops to 7.71% retention while GPT-5 Mini keeps 99.64%). Model-calibrated budgets anchored to twice each model's resolved median (&alpha; = 2.00, caps ranging from 32 calls for GPT-5 Mini to 158 for DeepSeek 3.2) equalize disruption across models and preserve <b><<CAL20_RET>>%</b> of baseline wins while trimming <<CAL20_COST_PCT>>% of pro-rata spend; tighter &alpha; = 1.50 retains <<CAL15_RET>>% while saving <<CAL15_COST_PCT>>% of spend.</p>

<div class="table-block">
  <div class="table-caption"><b>Table 5:</b> Per-model effort-failure inversion across all 11 authentic-telemetry models (<i>N</i> = 5,500; two-sided Mann-Whitney U with BH FDR adjustment).</div>
  <table>
    <thead>
      <tr>
        <th>Model</th><th class="num">Resolved Med. Calls [IQR]</th><th class="num">Unresolved Med. Calls [IQR]</th><th class="num">Unres. / Res. Ratio</th><th class="num">Cliff's &delta;</th><th class="num">MWU <i>q</i><sub>BH</sub></th>
      </tr>
    </thead>
    <tbody>
      <<T5_EFI_ROWS>>
    </tbody>
  </table>
</div>

<div class="table-block">
  <div class="table-caption"><b>Table 6:</b> Counterfactual step-cap policy frontier comparing uniform caps (<i>T</i><sub>max</sub>) against model-calibrated multipliers (&alpha; &middot; <i>T&#771;</i><sub>res</sub><sup>(<i>m</i>)</sup>) across 11 authentic-telemetry models (<i>N</i> = 5,500).</div>
  <table>
    <thead>
      <tr>
        <th>Stopping Policy</th><th class="num">Retained Res.</th><th class="num">Eff. Pass@1</th><th class="num">Retention</th><th class="num">Calls Saved</th><th class="num">Pro-Rata $ Saved</th><th class="num">Cost Total</th>
      </tr>
    </thead>
    <tbody>
      <<T6_CAP_ROWS>>
    </tbody>
  </table>
</div>

<div class="figure-block">
  <img src="<<FIG4_URI>>" alt="Figure 4: Effort-Failure Inversion and Step-Cap Frontier">
  <div class="figure-caption"><b>Figure 4.</b> (A) Median trajectory lengths for resolved versus unresolved runs across all 11 telemetry-verified models. (B) Counterfactual step-cap retention versus API-call savings frontier comparing uniform caps against the model-calibrated multiplier policy (&alpha; &middot; <i>T&#771;</i><sub>res</sub>).</div>
</div>

<h2>4.5 RQ4: Complementarity, repository stratification, and failure predictors</h2>
<p>Pairwise resolution agreement averages Cohen's &kappa; = <b><<MEAN_KAPPA>></b> (range <<MIN_KAPPA>> to <<MAX_KAPPA>>, Figure 5A). While <b><<UNAN_CNT>> / 500 tasks (<<UNAN_PCT>>%)</b> pass across all 12 models, model diversity remains valuable on harder issues: an oracle union across the cohort reaches <b><<ORACLE_PCT>>% (<<ORACLE_CNT>>/500)</b>, whereas <b><<HC_CNT>> issues (<<HC_PCT>>%) form a shared hard core</b> unsolved by every model (Figure 5B). Stratifying by Python repository (Table 7) exposes wide domain variance: Pass@1 peaks at 85.16% on <code>scikit-learn</code> (with only 5.81% structural divergence) and 75.43% on <code>django</code> (231 issues), but plunges to 22.50% on <code>pylint</code> ($0.5536 mean cost) and shows 40.00% divergence on <code>requests</code>.</p>

<p>In multivariable logistic regressions with model fixed effects (Equation 9, Figure 6, Appendix Table A1), unresolved failure (Model A, 5-fold CV AUC = <b><<AUC_A>></b>) increases strongly with human difficulty tier (OR = <<PA_DIFF_OR>>), <code>FAIL_TO_PASS</code> assertion count (OR = <<PA_F2P_OR>>), log gold churn (OR = <<PA_CHURN_OR>>), and multi-file gold patches (OR = <<PA_MULTI_OR>>). Conversely, structural divergence among resolved runs (Model B, 5-fold CV AUC = <b><<AUC_B>></b>) is dominated by trajectory length: log(1 + API calls) yields <b>OR = <<PB_CALLS_OR>></b> (<i>q</i><sub>BH</sub> &lt; 10<sup>-12</sup>), while larger gold churn slightly lowers relative inflation ratios (OR = 0.74).</p>

<div class="table-block">
  <div class="table-caption"><b>Table 7:</b> Cross-repository stratification of resolution rate, inference cost (11 models), churn ratio, and structural divergence across all 12 SWE-bench Verified repositories.</div>
  <table>
    <thead>
      <tr>
        <th>Repository</th><th class="num">Instances</th><th class="num">Pass@1</th><th class="num">Mean Cost (11m)</th><th class="num">Med. Churn Ratio</th><th class="num">Any Divergence</th>
      </tr>
    </thead>
    <tbody>
      <<T7_REPO_ROWS>>
    </tbody>
  </table>
</div>

<div class="figure-block">
  <img src="<<FIG5_URI>>" alt="Figure 5: Agreement and Hard Core">
  <div class="figure-caption"><b>Figure 5.</b> (A) Pairwise Cohen's &kappa; agreement across all 12 models (&kappa; = 0.642 mean). (B) Issue solve-count distribution across 500 tasks showing the 88.4% oracle union and the 58-issue universal hard core.</div>
</div>

<div class="figure-block">
  <img src="<<FIG6_URI>>" alt="Figure 6: Logistic Regression Predictors">
  <div class="figure-caption"><b>Figure 6.</b> Standardized multivariable logistic regression odds ratios (95% Wald CIs, BH FDR <i>q</i>-values) with model fixed effects for (A) unresolved failure (AUC = <<AUC_A>>) and (B) structural divergence among resolved patches (AUC = <<AUC_B>>).</div>
</div>

<h2>4.6 Qualitative side-by-side patch case studies</h2>
<p>To ground these aggregate statistics in real code, Case Studies 1 and 2 contrast agent patches side-by-side against human maintainer commits, followed by regression near-miss (Case 3) and hard-core exhaustion (Case 4) examples.</p>

<div class="shaded-box">
  <div class="box-title">Case Study 1: Zero-File-Overlap Plausible Patch (<code>django__django-13297</code>, DeepSeek 3.2, 71 calls, $0.2549)</div>
  <b>Mechanism:</b> Passed all target and regression tests despite touching zero files from the human commit. The maintainer replaced <code>@SimpleLazyObject</code> with <code>lazy(..., type(value))()</code> in <code>django/views/generic/base.py</code> (5 lines). DeepSeek 3.2 left <code>base.py</code> untouched and injected a SQLite adaptation proxy (<code>__conform__</code>) directly into core <code>django/utils/functional.py</code>, masking the view-layer typing bug.
  <div class="diff-grid">
    <div class="diff-col">
      <div class="diff-col-head">Human Gold Patch (<code>base.py</code>, 5 prod lines)</div>
      <pre><<C1_GOLD>></pre>
    </div>
    <div class="diff-col">
      <div class="diff-col-head">Agent Patch (<code>functional.py</code>, 1 prod line, 0 overlap)</div>
      <pre><<C1_AGENT>></pre>
    </div>
  </div>
</div>

<div class="shaded-box">
  <div class="box-title">Case Study 2: Extreme Bloat at 60.5x Churn (<code>sphinx-doc__sphinx-8621</code>, GPT-5.2 High, 42 calls, $0.8531)</div>
  <b>Mechanism:</b> Passed verification by replacing a concise 2-line lookaround regex fix in <code>sphinx/builders/html/transforms.py</code> with 121 churn lines and +30 incremental branch tokens, rewriting imports, docstrings, and custom character-level parsing state.
  <div class="diff-grid">
    <div class="diff-col">
      <div class="diff-col-head">Human Gold Patch (2 prod lines, 0 added branches)</div>
      <pre><<C2_GOLD>></pre>
    </div>
    <div class="diff-col">
      <div class="diff-col-head">Agent Patch (121 prod lines, +30 added branches)</div>
      <pre><<C2_AGENT>></pre>
    </div>
  </div>
</div>

<div class="shaded-box">
  <div class="box-title">Case Studies 3 &amp; 4: Regression Near-Miss and Universal Hard-Core Exhaustion</div>
  <b>Case 3 (<code>psf__requests-2931</code>, Gemini 3 Pro, 45 calls, $3.0165):</b> Fixed the reported 1/1 <code>FAIL_TO_PASS</code> bug test, yet touched 7 production files (24 churn lines vs. 5 gold lines in <code>requests/models.py</code>) and broke 1 <code>PASS_TO_PASS</code> invariant.<br>
  <b>Case 4 (<code>sphinx-doc__sphinx-9229</code>, 0/12 Resolved Hard Core):</b> Unsolved by every model despite consuming $16.75 across the 11 telemetry-verified models at a mean of 123.6 API calls per trajectory.
</div>

<h1><span class="sec-num">5</span>Implications, surprises, and threats to validity</h1>
<h2>5.1 Actionable engineering recommendations and disconfirmed priors</h2>
<ol>
  <li><b>Penalize Bloat and Defensive Workarounds in Post-Training:</b> The 2.7x bloat split between GPT-5.2 Codex and GPT-5.2 High at identical 72.8% Pass@1 demonstrates that post-training objectives shape diff discipline independently of functional pass rates. RL reward shaping should penalize excess churn ratio, extraneous files, and broad <code>except</code> blocks.</li>
  <li><b>Deploy Calibrated Step-Cap Alarms and Cross-Model Escalation:</b> Because log API calls predict structural divergence (OR = <<PB_CALLS_OR>>) and failed runs consume <<UNRES_SPEND_PCT>>% of spend, routers should trigger escalation at 1.5x to 2.0x a model's resolved median step count and route stalled tasks to a diverse model family (e.g., MiniMax 2.5 escalating to Claude 4.6 Opus) given &kappa; = <<MEAN_KAPPA>> and an 88.4% oracle union.</li>
  <li><b>Harden Benchmark Harnesses:</b> Read-only test mounts prevent the 0.57% observed test-file leakage rate, and automated schema validation catches archive duplicates before leaderboard publication.</li>
</ol>
<p>Three prior expectations were disconfirmed: (a) open-weights MiniMax 2.5 tied top proprietary Pass@1 (75.8%) at 7.5x lower cost than Opus; (b) patch application failures vanished to zero across 5,998 evaluated runs; and (c) static uniform early stopping at <i>T</i><sub>max</sub> = 50 crippled verbose reasoners like DeepSeek 3.2 rather than saving cost without accuracy loss.</p>

<h2>5.2 Threats to validity</h2>
<p><b>Construct validity:</b> Structural metrics compare against single human commits rather than formal semantic equivalence specs (<<CITE_WANG_DIFF>>; <<CITE_YU>>); some zero-overlap patches may reflect valid alternative designs rather than overfitting. Diff-level branch tokens approximate incremental complexity rather than repository-wide AST depth. <b>Internal validity:</b> SWE-bench Verified is a static 2024 corpus susceptible to prior memorization (<<CITE_ZHANG_LIVE>>; <<CITE_PRATHIF>>), linear pro-rata cost scaling underestimates late-turn prompt caching or quadratic context costs, and Codex lacked uncorrupted per-instance call logs. <b>External validity:</b> Findings cover 12 Python repositories under one bash-only harness (<code>mini-SWE-agent v2.0.0</code>); enterprise multi-language monorepos or IDE toolsets may shift localization-to-synthesis ratios.</p>

<h1><span class="sec-num">6</span>Open problems and future work</h1>
<p>Four open technical problems follow directly from this empirical audit:</p>
<ul>
  <li><b>Q1 (Minimal-Diff Reinforcement Learning):</b> Can AST-regularized rewards constrain churn inflation and broad exception handling without sacrificing edge-case test recall?</li>
  <li><b>Q2 (Dynamic Hazard-Based Early Stopping):</b> Can online classifiers ingesting edit velocity, file churn breadth, and repeating compiler outputs outperform static &alpha;-calibrated caps?</li>
  <li><b>Q3 (Deconstructing the 58-Issue Hard Core):</b> Controlled human-protocol studies on the 11.6% universally unsolved issues are needed to separate missing specification context from genuine multi-file reasoning limits.</li>
  <li><b>Q4 (Continuous Uncontaminated Verification):</b> Translating single-attempt bash audits to rolling post-cutoff issue streams such as SWE-bench Live (<<CITE_ZHANG_LIVE>>) will test whether Pareto efficiency and structural discipline generalize out of distribution.</li>
</ul>

<h1><span class="sec-num">7</span>Conclusion</h1>
<p>Auditing <<N_TRAJ>> trajectories across 12 frontier models under identical bash-only constraints shows that AI software engineering has moved past syntax and diff-application failures toward targeted semantic synthesis, structural discipline, and trajectory cost control. Nearly 38.23% of inference dollars fund failed runs that execute longer than resolved ones across every model, while 15.52% of test-passing patches diverge structurally from human fixes. Improving the reliability of autonomous coding agents therefore requires evaluating and training for diff minimalism, regression awareness, and calibrated early stopping alongside Pass@1.</p>

<h1><span class="sec-num"></span>References</h1>
<<REFS_HTML>>

<h1><span class="sec-num">A</span>Appendix: Logistic regression estimates and reproducibility</h1>
<p>Table A1 reports full standardized odds ratios and Benjamini-Hochberg <i>q</i>-values for Model A and Model B (Equation 9). All ingestion, analysis, figure generation, and verification scripts are published at <a href="<<REPO_URL>>"><code><<REPO_URL>></code></a>.</p>

<div class="table-block">
  <div class="table-caption"><b>Table A1:</b> Full standardized multivariable logistic regression results predicting unresolved failure (Model A, <i>N</i> = 6,000, CV AUC = <<AUC_A>>) and structural divergence among resolved runs (Model B, <i>N</i> = 3,894, CV AUC = <<AUC_B>>).</div>
  <table>
    <thead>
      <tr>
        <th>Regression</th><th>Predictor</th><th class="num">&beta;</th><th class="num">SE</th><th class="num">Odds Ratio [95% CI]</th><th class="num"><i>z</i></th><th class="num"><i>q</i><sub>BH</sub></th>
      </tr>
    </thead>
    <tbody>
      <<A1_REG_ROWS>>
    </tbody>
  </table>
</div>

</body>
</html>
"""

    replacements_html = {
        "<<FONT_FACES>>": font_faces_css,
        "<<TITLE>>": html.escape(title_str),
        "<<AUTHOR>>": html.escape(author_cfg["name"]),
        "<<AFFIL>>": html.escape(author_cfg["affiliation"]),
        "<<EMAIL>>": html.escape(author_cfg["email"]),
        "<<SCHOLAR_URL>>": html.escape(scholar_url),
        "<<REPO_URL>>": html.escape(repo_url),
        "<<DATE>>": html.escape(author_cfg["date"]),
        "<<N_TRAJ>>": f"{cohort['n_trajectories']:,}",
        "<<N_RES>>": f"{cohort['n_resolved']:,}",
        "<<N_UNRES>>": f"{cohort['n_unresolved']:,}",
        "<<POOL_RES_PCT>>": f"{cohort['pooled_resolve_rate_pct']:.2f}",
        "<<OPEN_PCT>>": f"{cohort['open_weights_pooled_resolve_pct']:.2f}",
        "<<PROP_PCT>>": f"{cohort['proprietary_pooled_resolve_pct']:.2f}",
        "<<TOT_SPEND_12>>": f"{cohort['total_spend_12_models_usd']:,.2f}",
        "<<TOT_SPEND_11>>": f"{tel11['total_spend_usd']:,.2f}",
        "<<UNRES_SPEND>>": f"{tel11['unresolved_spend_usd']:,.2f}",
        "<<UNRES_SPEND_PCT>>": f"{tel11['unresolved_spend_pct']:.2f}",
        "<<UNRES_CALLS_PCT>>": f"{tel11['unresolved_calls_pct']:.2f}",
        "<<UNRES_CALLS:,>>": f"{tel11['unresolved_api_calls']:,}",
        "<<TOT_CALLS:,>>": f"{tel11['total_api_calls']:,}",
        "<<GPT5M_PCT>>": f"{gpt5m['resolve_rate_pct']:.1f}",
        "<<GPT5M_COST>>": f"{gpt5m['total_cost_usd']:.2f}",
        "<<MINIMAX_PCT>>": f"{minimax['resolve_rate_pct']:.1f}",
        "<<MINIMAX_COST>>": f"{minimax['total_cost_usd']:.2f}",
        "<<GFLASH_COST>>": f"{gflash['total_cost_usd']:.2f}",
        "<<OPUS_PCT>>": f"{opus['resolve_rate_pct']:.1f}",
        "<<OPUS_COST>>": f"{opus['total_cost_usd']:.2f}",
        "<<GPRO_PCT>>": f"{gpro['resolve_rate_pct']:.1f}",
        "<<GPRO_COST>>": f"{gpro['total_cost_usd']:.2f}",
        "<<OPUS_MINIMAX_X>>": f"{cost_ratio_opus_minimax:.1f}",
        "<<GPRO_MINIMAX_X>>": f"{cost_ratio_gpro_minimax:.1f}",
        "<<EMPTY_PCT>>": f"{t2_pooled['empty_no_patch_pct']:.2f}",
        "<<EMPTY_CNT>>": f"{t2_pooled['empty_no_patch_count']}",
        "<<TSF_PCT>>": f"{t2_pooled['targeted_synthesis_failure_pct']:.2f}",
        "<<TSF_CNT>>": f"{t2_pooled['targeted_synthesis_failure_count']}",
        "<<REG_PCT>>": f"{t2_pooled['regression_induced_pct']:.2f}",
        "<<REG_FULL_F2P>>": f"{t2_pooled['regression_with_full_f2p_count']}",
        "<<REG_CNT>>": f"{t2_pooled['regression_induced_count']}",
        "<<PARTIAL_PCT>>": f"{t2_pooled['partial_loc_spillover_pct']:.2f}",
        "<<PARTIAL_CNT>>": f"{t2_pooled['partial_loc_spillover_count']}",
        "<<LOC_PCT>>": f"{t2_pooled['localization_miss_pct']:.2f}",
        "<<LOC_CNT>>": f"{t2_pooled['localization_miss_count']}",
        "<<DIFF_LT15_PCT>>": f"{diff_map['<15m']['resolve_rate_pct']:.1f}",
        "<<DIFF_15M_1H_PCT>>": f"{diff_map['15m-1h']['resolve_rate_pct']:.1f}",
        "<<DIFF_1H_4H_PCT>>": f"{diff_map['1-4h']['resolve_rate_pct']:.1f}",
        "<<DIFF_GT4H_PCT>>": f"{diff_map['>4h']['resolve_rate_pct']:.1f}",
        "<<DIFF_LT15_PARTIAL>>": f"{diff_map['<15m']['partial_loc_spillover_pct']:.1f}",
        "<<DIFF_GT4H_PARTIAL>>": f"{diff_map['>4h']['partial_loc_spillover_pct']:.1f}",
        "<<DIFF_LT15_TSF>>": f"{diff_map['<15m']['targeted_synthesis_failure_pct']:.1f}",
        "<<DIFF_GT4H_TSF>>": f"{diff_map['>4h']['targeted_synthesis_failure_pct']:.1f}",
        "<<ANY_DIV_PCT>>": f"{div_pool['any_divergence_pct']:.2f}",
        "<<ANY_DIV_CNT>>": f"{div_pool['any_divergence_cnt']}",
        "<<BLOAT_PCT>>": f"{div_pool['extreme_bloat_pct']:.2f}",
        "<<BLOAT_CNT>>": f"{div_pool['extreme_bloat_cnt']}",
        "<<SPILL_PCT>>": f"{div_pool['scope_spillover_pct']:.2f}",
        "<<SPILL_CNT>>": f"{div_pool['scope_spillover_cnt']}",
        "<<DEF_PCT>>": f"{div_pool['defensive_excess_pct']:.2f}",
        "<<DEF_CNT>>": f"{div_pool['defensive_excess_cnt']}",
        "<<BROAD_AGENT>>": f"{div_pool['broad_except_agent_resolved_cnt']}",
        "<<BROAD_GOLD>>": f"{div_pool['broad_except_gold_resolved_cnt']}",
        "<<TL_RES_PCT>>": f"{div_pool['test_file_leakage_resolved_pct']:.2f}",
        "<<TL_RES_CNT>>": f"{div_pool['test_file_leakage_resolved_cnt']}",
        "<<ZFO_PCT>>": f"{div_pool['zero_file_overlap_pct']:.2f}",
        "<<ZFO_CNT>>": f"{div_pool['zero_file_overlap_cnt']}",
        "<<HUNK_HIT_PCT>>": f"{div_pool['hunk_proximity_hit_resolved_pct']:.2f}",
        "<<HUNK_GIVEN_TP_PCT>>": f"{div_pool['hunk_proximity_given_file_tp_pct']:.2f}",
        "<<G52H_BLOAT>>": f"{t3_map['GPT-5.2 High']['extreme_bloat_pct']:.2f}",
        "<<G52C_BLOAT>>": f"{t3_map['GPT-5.2 Codex']['extreme_bloat_pct']:.2f}",
        "<<EFI_DELTA>>": f"{efi['pooled_cliffs_delta']:.3f}",
        "<<EFI_P_HTML>>": fmt_p(efi["pooled_mwu_p"]),
        "<<CAL20_RET>>": f"{cal_map[2.0]['resolve_retention_pct']:.2f}",
        "<<CAL20_COST_PCT>>": f"{cal_map[2.0]['pro_rata_cost_saved_pct']:.2f}",
        "<<CAL15_RET>>": f"{cal_map[1.5]['resolve_retention_pct']:.2f}",
        "<<CAL15_COST_PCT>>": f"{cal_map[1.5]['pro_rata_cost_saved_pct']:.2f}",
        "<<MEAN_KAPPA>>": f"{agree['mean_pairwise_kappa_all']:.3f}",
        "<<MIN_KAPPA>>": f"{agree['min_pairwise_kappa_all']:.3f}",
        "<<MAX_KAPPA>>": f"{agree['max_pairwise_kappa_all']:.3f}",
        "<<UNAN_CNT>>": f"{agree['unanimous_solved_count']}",
        "<<UNAN_PCT>>": f"{agree['unanimous_solved_pct']:.1f}",
        "<<ORACLE_PCT>>": f"{agree['oracle_union_pct']:.1f}",
        "<<ORACLE_CNT>>": f"{agree['oracle_union_count']}",
        "<<HC_CNT>>": f"{agree['hard_core_count']}",
        "<<HC_PCT>>": f"{agree['hard_core_pct']:.1f}",
        "<<PA_DIFF_OR>>": f"{pred_a['difficulty_ord']['odds_ratio']:.2f}",
        "<<PA_F2P_OR>>": f"{pred_a['log_f2p_count']['odds_ratio']:.2f}",
        "<<PA_CHURN_OR>>": f"{pred_a['log_gold_churn']['odds_ratio']:.2f}",
        "<<PA_MULTI_OR>>": f"{pred_a['gold_multi_file']['odds_ratio']:.2f}",
        "<<PB_CALLS_OR>>": f"{pred_b['log_api_calls']['odds_ratio']:.2f}",
        "<<AUC_A>>": f"{reg_a['cv_roc_auc']:.4f}",
        "<<AUC_B>>": f"{reg_b['cv_roc_auc']:.4f}",
        "<<T1_ROWS>>": html_t1_rows(),
        "<<T2_ROWS>>": html_t2_rows(),
        "<<T3_ROWS>>": html_t3_rows(),
        "<<T4_PAIRED_ROWS>>": html_paired_rows(),
        "<<T5_EFI_ROWS>>": html_efi_rows(),
        "<<T6_CAP_ROWS>>": html_t6_rows(),
        "<<T7_REPO_ROWS>>": html_repo_rows(),
        "<<A1_REG_ROWS>>": html_reg_rows(),
        "<<FIG1_URI>>": fig_uris["fig1"],
        "<<FIG2_URI>>": fig_uris["fig2"],
        "<<FIG3_URI>>": fig_uris["fig3"],
        "<<FIG4_URI>>": fig_uris["fig4"],
        "<<FIG5_URI>>": fig_uris["fig5"],
        "<<FIG6_URI>>": fig_uris["fig6"],
        "<<C1_GOLD>>": html.escape(c1_gold_diff),
        "<<C1_AGENT>>": html.escape(c1_agent_diff),
        "<<C2_GOLD>>": html.escape(c2_gold_diff),
        "<<C2_AGENT>>": html.escape(c2_agent_diff),
        "<<REFS_HTML>>": refs_html_items,
        "<<CITE_JIMENEZ>>": cite_h("jimenez2024swebench", "Jimenez et al., 2024"),
        "<<CITE_YANG>>": cite_h("yang2024sweagent", "Yang et al., 2024"),
        "<<CITE_WANG_OH>>": cite_h("wang2025openhands", "Wang et al., 2025a"),
        "<<CITE_CHOWDHURY>>": cite_h("chowdhury2024swebenchverified", "Chowdhury et al., 2024"),
        "<<CITE_ZHANG_ACR>>": cite_h("zhang2024autocoderover", "Zhang et al., 2024"),
        "<<CITE_XIA>>": cite_h("xia2024agentless", "Xia et al., 2024"),
        "<<CITE_QI>>": cite_h("qi2015plausibility", "Qi et al., 2015"),
        "<<CITE_QI_T>>": cite_h("qi2015plausibility", "Qi et al. (2015)"),
        "<<CITE_SMITH>>": cite_h("smith2015cure", "Smith et al., 2015"),
        "<<CITE_SMITH_T>>": cite_h("smith2015cure", "Smith et al. (2015)"),
        "<<CITE_LEGOUES>>": cite_h("legoues2019apr", "Le Goues et al., 2019"),
        "<<CITE_LEGOUES_T>>": cite_h("legoues2019apr", "Le Goues et al. (2019)"),
        "<<CITE_WANG_DIFF>>": cite_h("wang2025patchdiff", "Wang et al., 2025b"),
        "<<CITE_WANG_DIFF_T>>": cite_h("wang2025patchdiff", "Wang et al. (2025b)"),
        "<<CITE_YU>>": cite_h("yu2025utboost", "Yu et al., 2025"),
        "<<CITE_YU_T>>": cite_h("yu2025utboost", "Yu et al. (2025)"),
        "<<CITE_LIU>>": cite_h("liu2020efficiency", "Liu et al., 2020"),
        "<<CITE_LIU_T>>": cite_h("liu2020efficiency", "Liu et al. (2020)"),
        "<<CITE_LIERET>>": cite_h("lieret2025minisweagent", "Lieret et al., 2025"),
        "<<CITE_ZHANG_LIVE>>": cite_h("zhang2025swebenchlive", "Zhang et al., 2025"),
        "<<CITE_PRATHIF>>": cite_h("prathifkumar2025memory", "Prathifkumar, 2025"),
        "<<CITE_WILSON>>": cite_h("wilson1927probable", "Wilson, 1927"),
        "<<CITE_MCCABE_T>>": cite_h("mccabe1976complexity", "McCabe, 1976"),
        "<<CITE_CLIFF>>": cite_h("cliff1993dominance", "Cliff, 1993"),
        "<<CITE_BH>>": cite_h("benjamini1995fdr", "Benjamini and Hochberg, 1995"),
        "<<CITE_COHEN>>": cite_h("cohen1960kappa", "Cohen, 1960"),
    }

    html_doc = html_template
    for k, v in replacements_html.items():
        html_doc = html_doc.replace(k, v)
    html_path = PAPER_DIR / "paper.html"
    html_path.write_text(html_doc, encoding="utf-8")

    pdf_path = PAPER_DIR / "paper.pdf"
    browser = find_browser()
    subprocess.run(
        [
            str(browser),
            "--headless",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            html_path.resolve().as_uri(),
        ],
        check=True,
    )
    print(f"[DONE] Built references.bib, paper.tex, paper.html, and {pdf_path} ({pdf_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
