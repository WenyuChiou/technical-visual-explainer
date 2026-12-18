# Domain-Routed Quantitative Plots, Tables & Internal Preflight

Use this reference for Mode 3 of `technical-visual-explainer`: **reproducible scientific data figures (Matplotlib/Python) and publication-ready tables (LaTeX/OOXML)** separated cleanly by research domain and manuscript section.

> **Upstream Inspirations (Clean-Room MIT Attribution):** Workflow patterns synthesize ideas from [`xzx34/PaperDraw`](https://github.com/xzx34/PaperDraw) (Apache-2.0; printed slot sizing, PDF preflight, CS Banded tables), [`ChenLiu-1996/figures4papers`](https://github.com/ChenLiu-1996/figures4papers) (CC BY-NC 4.0; high-contrast top-venue chart craft), and [`garrettj403/SciencePlots`](https://github.com/garrettj403/SciencePlots) (MIT; minimalist axis stylesheets). All scripts, styles, and examples in this skill are 100% original MIT code.

---

## 1. Domain Visual Profiles

Apply styling cleanly via `scripts/paper_figure_kit.py` (`apply_domain_style(domain, locale)`) backed by `assets/publication_clean.mplstyle`:

| Profile (`domain`) | Venues | Panel Tag Format | Frame, Axes & Chart Idioms | Default Table Style |
|---|---|---|---|---|
| `earth-hydro-engineering` | AGU *WRR*, Elsevier *JoH*, *JGR*, IEEE | **`(a)`**, **`(b)`**, **`(c)`** bold top-left + concise facet label (e.g., `(a) Basin Trajectory`) | Open L-axes (`top=False`, `right=False`, or boxed inward ticks if IEEE/AGU requires); `Variable (SI unit)` labels; trajectories + 95% CI bands, AEP/exceedance curves, split-violins + `*`/`n.s.` brackets | `booktabs` + `siunitx` decimal alignment + concise `Note.` (see Elsevier proof-stage note below) |
| `cs-ai-ml` | NeurIPS, ICML, ICLR, ACL, CVPR, *Nature MI* | **`(a)`**, **`(b)`** (conferences) or bare **`a`**, **`b`** (*Nature MI*) | Printed slots (`single_col = 3.45 in`, `double_col = 7.05 in`); Accuracy–Cost/Latency Pareto frontiers with `↑`/`↓` markers and direct `beside` labels; multi-seed variance bands; vary chart types across main text | Main text: **Banded Main Table** (tinted header & `Ours` row, **bold best**, `\underline{second}`); Appendix: `Open booktabs` |
| `nature-science-cell` | *Nature*, *Science*, *Cell*, *PNAS* | No parens on graphic: *Nature* bold **`a`**, **`b`**; *Science/Cell/PNAS* bold **`A`**, **`B`** (`science-cell`) | Strict Open L-axes (`89 mm` 1-col / `183 mm` 2-col); `5–7 pt` printed tick / `8–10 pt` label (`>= 13 pt` on wide previews); soft CI ribbons + white-haloed markers + borderless external legend | Minimal 3 horizontal rules (`\toprule`, `\midrule`, `\bottomrule`), zero vertical lines or shading |
| `social-psychometrics-apa` | Behavioral sciences, Survey/SEM, Policy, APA 7 | **`(a)`**, **`(b)`** top-left + group label | Open L-axes; split-violins (`HC (n=...)` vs `LC (n=...)`); 1:1 standardized `β` scatter encoding joint significance (`full` / `left` / `none` marker fill); vector SVG SEM path diagrams | **APA 7**: flush-left bold **`Table 1`**, *Italic Title*, 3 horizontal rules, zero vertical rules/shading, *`Note.`* ordered General -> Specific (`^a`) -> `*p` |

*Elsevier copyediting note:* While "Your Paper Your Way" submissions accept `booktabs` broadly, Elsevier XML copyediting frequently strips background shading, avoids bold body-column headers, enforces uniform decimal precision, and maps table footnotes to lowercase superscripts (`^a, ^b`).

---

## 2. Manuscript Section × Chart-Form Decision Matrix

| Manuscript Section | Core Goal | Primary Visual / Helper Route | Avoid |
|---|---|---|---|
| **Introduction (Fig. 1 / Teaser)** | Frame the paper's contribution & flow at a glance | Read [hybrid-composition-and-cs-primitives](hybrid-composition-and-cs-primitives.md) (4-step hybrid workflow; semantic primitives + SVG/PDF + optional `.drawio`) | Cartoon robot clipart; raw Matplotlib flowcharts; fabricated scores |
| **Study Area / Methods / Setup** | Anchor spatial extent, workflow, coupling, or parameters | Maps (scale bar + North arrow); Workflows (`diagram-design` / `progressive-views`); Params (`booktabs` table) | Blurry screenshot flowcharts; equations with undefined variables |
| **Results — Multi-Timepoint / Training** | Show trajectory separation & seed/ensemble spread | `paper_figure_kit.plot_trajectory_band` (translucent 95% CI ribbons + white-haloed markers) | Unbanded jagged lines; inside-axes legend covering lines |
| **Results — Group Contrasts** | Show full sample distribution across cohorts | `paper_figure_kit.plot_split_violin` (medians, IQR bars, `*`/`n.s.` brackets) | Bare mean bar charts hiding bimodal distributions; 15+ repeated bars |
| **Results — Trade-offs & Effect Alignment** | Show Pareto dominance or standardized `β` agreement | `paper_figure_kit.plot_pareto_frontier` (`↑`/`↓` + direct labels) or `plot_pathway_comparison` (full/half/hollow markers) | `.bar_label()` clutter on every bar; 3D bars; colliding ticks |
| **Results / Discussion — Tables** | Report exact benchmarks, CIs & ablations | Recipe A (**Banded CS**) or Recipe B (**`siunitx` Decimal / APA 7**) below | All-grid spreadsheet borders; `$-40K` instead of `-$40K`; essay notes |

---

## 3. Whole-Paper Planning Rules

1. **One takeaway per display:** Give every figure and table a distinct analytical purpose; never duplicate identical table numbers and full bar plots verbatim.
2. **Plot raw spread first:** Prefer multi-seed / ensemble IQRs, split-violins, or jittered points over bare mean bars.
3. **Vary chart forms across sections:** Avoid chaining three consecutive grouped bar charts in the Results section.
4. **Match publication slots & fonts:** Export PNG (`>= 300 DPI` / `>= 900 px`) and Type 42 PDF (`pdf.fonttype: 42`, `ps.fonttype: 42`, `svg.fonttype: none`) via `paper_figure_kit.export_figure(...)`.
5. **No manuscript prose review here:** This skill generates and preflight-checks visual outputs; route full manuscript caption/prose/number lock audits to `academic-writing-skills`.

---

## 4. Internal Preflight Gate (Before Delivery)

Before delivering generated plotting code or exported figure assets, run the internal preflight check on the script and outputs:

```bash
python scripts/audit_paper_figure.py my_plot.py my_plot.png my_plot.pdf
```

`audit_paper_figure.py` checks exported figure quality (`FIG001`–`FIG003` and `FIG007`–`FIG009` AST checks on Python plotting scripts, `FIG006` minimum PNG width `>= 900 px`, `FIG010` SVG `viewBox` + PDF `/Type3` fonts, and `FIG012` text size at the printed width for PDF (with PyMuPDF), `.drawio` and SVG). For literal 1:1 `89 mm` printed scripts using `8–10 pt` *Nature* typography intentionally, append `# intentional-small-text` on that line to exempt `FIG008`. Rules `FIG004`–`FIG005` (manuscript text and sibling-panel cross-checks) remain in `academic-writing-skills`.

---

## 5. Publication LaTeX Table Templates (No Vertical Rules)

### Recipe A — CS Top-Venue Banded Main Table (`booktabs` + `colortbl` + `xcolor`)
Set `\aboverulesep=0pt` and `\belowrulesep=0pt` without `@{}` edge trimming so row tints join horizontal rules cleanly:

```latex
\begin{table}[t]
  \centering
  \caption{Main benchmark comparison across five seeds. Best in \textbf{bold}; second-best \underline{underlined}.}
  \label{tab:cs-main}
  \setlength{\aboverulesep}{0pt}
  \setlength{\belowrulesep}{0pt}
  \renewcommand{\arraystretch}{1.18}
  \begin{tabular}{l cccc}
    \toprule
    \rowcolor{gray!12}
    \textbf{Method} & \textbf{Acc. (\%) $\uparrow$} & \textbf{F1 (\%) $\uparrow$} & \textbf{Latency (ms) $\downarrow$} & \textbf{Params (M)} \\
    \midrule
    Baseline-A       & 81.4 $\pm$ 0.4 & 79.8 $\pm$ 0.5 & 42.1 & 110 \\
    \rowcolor{gray!6}
    StrongPrior-B    & \underline{84.2 $\pm$ 0.3} & \underline{82.6 $\pm$ 0.4} & \underline{31.5} & 125 \\
    \rowcolor{cyan!10}
    \textbf{Ours}    & \textbf{87.9 $\pm$ 0.2} & \textbf{86.4 $\pm$ 0.3} & \textbf{19.8} & \textbf{88} \\
    \bottomrule
  \end{tabular}
\end{table}
```

### Recipe B — Hydrology / Science / APA Decimal-Aligned Table (`booktabs` + `siunitx` + `threeparttable`)

```latex
\begin{table}[htbp]
  \centering
  \begin{threeparttable}
    \caption{Validation fit and bias summary across synthetic watershed runs ($N = 1{,}200$).}
    \label{tab:hydro-fit}
    \sisetup{detect-weight=true, detect-inline-weight=math}
    \begin{tabular}{ll S[table-format=+2.0] c l}
      \toprule
      & & & \multicolumn{2}{c}{\textbf{Out-of-Sample Fit}} \\
      \cmidrule(lr){4-5}
      \textbf{Model} & \textbf{Condition} & {\textbf{Net Bias (\$K)}} & {\textbf{RMSEA [95\% CI]}} & \textbf{Scope} \\
      \midrule
      Model A & Current         & -40 & 0.068 [0.061, 0.075] & 4-item primary \\
      Model A & History         & -24 & \textbf{0.064} [0.057, 0.071] & 4-item primary \\
      Model B & Current         & +18 & 0.094 [0.086, 0.102] & 4-item primary \\
      Model B & Legacy\tnote{a} & +22 & 0.106 [0.097, 0.115] & 3-item subset \\
      \bottomrule
    \end{tabular}
    \begin{tablenotes}[flushleft]
      \footnotesize
      \item \textit{Note.} $N = 1{,}200$ across 5 seeds; brackets report 95\% CI. \textsuperscript{a}Excludes 1 auxiliary indicator.
    \end{tablenotes}
  \end{threeparttable}
\end{table}
```
