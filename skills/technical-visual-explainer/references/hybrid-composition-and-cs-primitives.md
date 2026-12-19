# Hybrid Concept/Architecture Diagrams & CS Semantic Visual Primitives

Use this reference for Mode 2 of `technical-visual-explainer`: **conceptual overviews, Figure 1 method/architecture diagrams, agent-coupled frameworks, and CS/AI/engineering system figures** where pure icon-box clipart is too generic and pure statistical plotting does not apply.

> **Upstream Inspirations (Clean-Room MIT Attribution):** Multi-composition exploration, CS Figure 1 semantic hierarchy, and printed PDF slot checks draw design inspiration from [`xzx34/PaperDraw`](https://github.com/xzx34/PaperDraw) (Apache-2.0) and [`ChenLiu-1996/figures4papers`](https://github.com/ChenLiu-1996/figures4papers) (CC BY-NC 4.0). All workflows, templates, and instructions here are original MIT authoring.

---

## The 4-Step Hybrid Production Workflow

Instead of relying purely on unguided AI bitmaps (blurry labels, wrong arrows) or rigid default boxes, run this four-step hybrid pipeline:

1. **Explore 4–6 candidate compositions (`PaperDraw`-inspired layout triage), only when no accepted figure exists:**
   If the user already accepts a figure, keep its layout and fix the named defects instead (see *Start from the accepted figure* in SKILL.md). Otherwise, before committing to artwork, sketch 4–6 structurally distinct compositions (as compact wireframe specs or layout options) matched to the research question's reading order:
   - *Left-to-right stage pipeline* (inputs -> transformations -> checks -> outputs)
   - *Top-down hierarchical / layered stack* (infrastructure -> runtime -> governance -> interface)
   - *Central feedback / coupled loop* (human/agent decision core interacting with physical simulator & audit gate)
   - *Split comparison lanes* (baseline vs proposed architecture with shared inputs)
   - *Overview strip + zoomed mechanism inset* (macro flow paired with mathematical/operator close-up)
   Select the single composition whose **reading order mirrors the paper's core scientific claim**. Among compositions that do, prefer the most compact: score each with the compactness gate in [acceptance-and-failures](acceptance-and-failures.md) (cards sized to their content, no large empty region).
2. **Insert custom icons & CS semantic visual primitives:**
   Combine custom artwork with exact domain geometry rather than falling back to bloated cartoon clipart:
   - **Own/authored vector primitives (`diagram-design` or inline SVG):** preferred for crisp mathematical, matrix, or topology operators.
   - **AI-generated bespoke icons (`imagegen` with zero text):** generate text-free, isolated role-colored icons with transparent backgrounds (style recipe, generation steps, checks and a bundled reference set: [icon-sets](icon-sets.md); editable delivery: [editable-companions](editable-companions.md)) when bespoke physical or institutional illustrations help scanning. For a framework figure that shows who does what, give each role (for example the language model, the theory, an institution, the world) one recognizable filled icon in its role color. Generate the whole set in one pass from one style reference so stroke, fill, and perspective match, and reuse that set in later figures and revisions instead of regenerating single icons.
3. **Unify typography, domain palette, stroke widths & arrows:**
   Enforce one typography scale at target print/screen width, one documented role palette that passes `scripts/check_palette.py` (the Nippon Colors table in [visual-grammar](visual-grammar.md) is the hydrology house style; the CS 3-tier lightness ramp below suits CS figures), consistent stroke weights (`1.0–1.5 pt` containers, `1.5–2.2 pt` signal flows), and explicit arrow styles (solid = primary data/physical flow, dashed = parameter/control transfer, dotted = calibration/audit check).
4. **Export vector SVG + Type 42 PDF, plus editable `.drawio` / PPTX companion:**
   Always retain vector **SVG and PDF (embedded TrueType/Type 42 fonts, zero Type 3 bitmap fonts)** alongside PNG inspection renders at actual destination width. When manual post-editing is requested, preserve a synchronized **`.drawio`** (flowcharts/architectures) or **PPTX** (slides) master and verify edit → save → reopen per [editable-companions](editable-companions.md), plus structural loop checks via `scripts/check_graph.py`.

---

## Upgrading CS & ML Diagrams Beyond Generic Icon Boxes

Generic automated CS Figure 1 diagrams fail reviewers by chaining oversized mascot icons (robots, gears, brains, magnifying glasses) or stuffing dense paragraphs into flat colored rectangles. Enforce a **3-tier visual hierarchy**:

### Tier 1 (Primary): Domain-Authentic Semantic Visual Primitives
Replace generic metaphor labels with the actual mathematical or structural object wherever space permits:
- **Matrix / Attention / Tensor Operators:** Render small aligned matrix grids (`Q`, `K^T`, causal lower-triangular mask tiles, multi-head stacked rounded cards) with muted contrast cells rather than vague "Matrix Op" boxes.
- **Graph / Sequence / Tree Topologies:** Draw compact node-edge primitives directly (dense all-to-all arcs vs sparse window vs tree hierarchy) paired with crisp complexity tags (`O(1)`, `O(n)`, `O(log n)`).
- **Embedded Equations & Mini Metric Tiles:** Include compact formula pills (`Attention = softmax(QK^T / sqrt(d_k)) V`), 2-column hyperparameter strips, and real mini warmup/convergence insets (using actual data only—never fabricated numbers).
- **Three-Level Contrast & Whitespace Discipline:**
  - *Grounds (lightest tint, low contrast or dashed neutral boundary):* group sub-modules cleanly without heavy black borders.
  - *Containers (medium soft tint + crisp 1 pt border):* delineate system blocks (`Encoder`, `Verifier`, `Physical Model`).
  - *Signal Layer (deep ink + orthogonal arrows + bold key labels):* carry reading flow and key state transitions.

### Tier 2 (Secondary, Restrained): Single-Weight Vector Utility Icons
- Reserve icons strictly for fast modality/role recognition (`document`, `image`, `database`, `policy`, `shield/gate`).
- Keep utility icons small (`14–18 px` at showcase scale), uniform in stroke weight, and harmonized with the region palette.
- Role icons are not utility icons. When the figure's job is to show which actor or component does each step, the role icons are essential content: one per role, drawn in one style with the role color as its accent, and recognizable at the final print width (roughly 0.3–0.5 in). A robot that stands for the language model is a role icon, not a mascot; use it once, at that role. When several modules are language-model agents, one agent character may stand for each of them, the same character told apart by role color and held object, still once per role.
- Never place decorative mascot robots at center stage, avoid middle-dot (`·`) text bloat inside bullets, and never repeat identical boilerplate icons on adjacent cards.

### Icon-led framework figures (AI-agent paper style)
Overview figures of AI-agent and LLM-agent frameworks are read through their icons; the words only name what the icons show.
- **One core concept per module.** A module shows its number, one icon, and one label that names its core concept in 1–3 words (for example "Retriever", "LLM writer", "Checker"). Put no description line under it, no lead-in words ("Step 1:", "This module", "Used to"), and nothing the arrows already show; explanations go in the caption.
- **Arrows name what flows** in 1–3 words ("passages", "cited draft"), with a small icon of it when one helps.
- **One concrete example at most**, at the input or the output, in a few short lines.
- **Small icon, compact module.** As in the framework figures of AI-agent papers, the icon sits beside or under the label at about 3–5 times the label's text height (about 0.3–0.5 in when printed): it identifies the module, it does not illustrate it. Prefer simple line icons (see [icon-sets](icon-sets.md)). The module hugs its icon and label so no band of empty fill remains, and the canvas height follows the content.
- **Branches keep their keywords** (`PASS`, `REVISE`, `HUMAN`, `WAIT`) plus a condition of at most 3 words.
- **Quiet frame.** The frame stays plain: white or very light gray modules with a thin gray border, dark titles, thin dark arrows. Role color appears only in the number badges, the icon accents and the branches. A branch is a thin colored line with its keyword in that color on white, with no filled pill or tinted box.
- After rendering, count the words in every module. Anything beyond its label moves to the caption, and the module shrinks to fit.

### Tier 3 (Vector Composition & Final Preflight Checks)
- Use `scripts/flowchart_kit.py` (`--preset literature|hydro-abm` or a JSON spec with `--svg` and `--drawio`) for deterministic semantic-primitive workflow diagrams. It gives each role one color from a palette that passes `scripts/check_palette.py` and one filled icon (`"palette": "nippon"` selects the hydrology profile), sets every label at a size that stays at least 6 pt at the print width (`print_width_in`, default 7), wraps long labels instead of shrinking them, refuses a row too wide to print safely, and validates `PASS` / `REVISE` / `HUMAN` branches via `scripts/check_graph.py` before writing output.
- Use `diagram-design` (when installed) to scaffold custom HTML + inline SVG figures when non-standard layouts are needed, or author pure SVG/Draw.io XML directly.
- Never paste whole-page bitmaps when editable labels are required; composite any AI-generated vignettes behind native vector SVG labels and arrows.
- Before finishing an SVG, PDF or `.drawio` diagram, run `scripts/audit_paper_figure.py` to catch overlapping node boxes, clipped or overflowing SVG text, micro-fonts (`< 6.5 px`), `/Type3` bitmap fonts (`FIG010`–`FIG011`), and text that prints below 6 pt at the delivery width (`FIG012`, `--print-width 3.5` or `7`), alongside visual inspection at that width.
