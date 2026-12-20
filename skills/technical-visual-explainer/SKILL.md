---
name: technical-visual-explainer
description: >-
  Create unified research and publication visuals: progressive overview-to-detail talk diagrams, 4-step hybrid concept and system architectures (4-6 layout exploration, custom icons or CS semantic primitives, unified styling, SVG/PDF + .drawio/PPTX), and domain-routed quantitative plots and tables (Earth/hydrology (a)/(b), CS/ML Pareto/ablations/Banded tables, Nature a/b, Science A/B, APA 7).
---

# Technical Visual Explainer

Make the relationships correct before making the picture attractive. A viewer should be able to trace what enters a component, what it does, and what happens next. Match the user's audience, research discipline, manuscript section, references, and requested level of detail.

> **Upstream Inspirations (Clean-Room MIT Attribution):** Multi-composition exploration, CS semantic hierarchy, PDF slot/font preflight, domain-separated chart styling, and Banded tables synthesize design lessons from [`xzx34/PaperDraw`](https://github.com/xzx34/PaperDraw) (Apache-2.0), [`ChenLiu-1996/figures4papers`](https://github.com/ChenLiu-1996/figures4papers) (CC BY-NC 4.0), and [`garrettj403/SciencePlots`](https://github.com/garrettj403/SciencePlots) (MIT). All templates, code, styles, and synthetic examples here are 100% original MIT implementations.

## Start from the accepted figure

If the user already accepts a figure (a published version, one they said they prefer, or a named reference), treat it as the master. Keep its layout, icons, palette, wording, and reading order; fix only the defects the user names or the gates in [acceptance-and-failures](references/acceptance-and-failures.md) find, and show old and new side by side at print size. Do not rerun the 4–6 layout exploration on it unless the user asks for a new layout. Explicit user styles, icon sets, palettes, and reference designs override every default in this skill, including the hydrology palette and the icon-size tiers.

## Choose a research-visual workflow

Select the right visual mode for each asset (avoid overlapping triggers—let `research-analysis-verifier` audit experiment/split integrity and `academic-writing-skills` audit manuscript prose-to-caption alignment):

1. **Mode 1 — Progressive overview-to-detail talk & README visual sequences:** read [progressive-views](references/progressive-views.md) and [visual-grammar](references/visual-grammar.md). When building slide decks, pair with `research-talk-coach` for storyline/scripts and reuse a single SVG master without redrawing nodes inside the deck.
2. **Mode 2 — 4-step hybrid concept, architecture & mechanism diagrams:** read [hybrid-composition-and-cs-primitives](references/hybrid-composition-and-cs-primitives.md). Run the 4-step workflow: (1) when no accepted figure exists, explore 4–6 candidate compositions to lock narrative order, preferring the most compact; (2) insert custom vector semantic primitives (CS attention/mask grids, `O(n)` topologies, equations) via `diagram-design`/SVG, deterministic SVG + `.drawio` generation via `scripts/flowchart_kit.py` (`--preset literature|hydro-abm`, `--svg`, `--drawio`, auto-validating branches with `scripts/check_graph.py`), or one set of text-free, role-colored icons (one per role, generated together) via `imagegen`, following [icon-sets](references/icon-sets.md) (style recipe for AI-agent framework figures, generation steps, checks, and a bundled reference set in `assets/icons/agent-workflow/`); (3) unify typography, palette, stroke widths & arrows; (4) export SVG + Type 42 PDF + preview PNG, run `scripts/audit_paper_figure.py` (`FIG010`–`FIG011` SVG geometry/overflow/overlap preflight; `FIG012` text of at least 6 pt at `--print-width`), and retain an editable `.drawio` or PPTX companion when needed.
3. **Mode 3 — Domain-routed statistical plots & publication tables (`Matplotlib` / LaTeX / APA 7):** read [domain-plots-and-tables](references/domain-plots-and-tables.md). Keep numeric charts reproducible with `scripts/paper_figure_kit.py` + `assets/publication_clean.mplstyle` tailored by discipline (`earth-hydro-engineering` `(a)`/`(b)`, `cs-ai-ml` `(a)`/`(b)` + Pareto/Banded tables, `nature-science-cell` `a`/`b` or `A`/`B`, `social-psychometrics-apa` `(a)`/`(b)` + APA 7) and run internal preflight `scripts/audit_paper_figure.py` (300 DPI, Open L-axes, Type 42 PDF fonts) before delivery. Route manuscript prose-to-caption lock checks to `academic-writing-skills`.

For research assets, prefer static SVG/HTML/PDF (Type 42 fonts) and fonts installed on the user's system. Do not send research material to external services or load external fonts/CDNs by default. Keep source-to-node and source-to-edge mappings, and mark unresolved labels or relationships. Structural or geometry checks do not validate scientific meaning.

## Establish the brief

Inspect supplied images and relevant source material. Reuse facts and choices already given. Ask only consequential missing questions, grouped into at most three questions per exchange:

1. **Use and audience:** slide, README, paper, or teaching; prior knowledge; the one understanding the picture should produce.
2. **Structure:** process, layered architecture, mechanism, comparison, coupling, or concept relationships; single picture or progressive family; necessary detail.
3. **Appearance and constraints:** reference images, light/dark, language, aspect ratio, must-keep objects, scope and claims to avoid.

Do not re-ask known answers, impose a routine approval gate, or add a diagram family when one picture suffices. If enough is known, state the working brief and proceed. See [intake-and-patterns](references/intake-and-patterns.md) when the request is ambiguous.

## Plan the relationships

Before generation, record a compact content-and-relationship map. Use ordinary tables or prose; no mandatory API or deep schema is needed.

- For each object: stable name, actual job, input/output, parent boundary, role, and implementation status.
- For each connection: exact source, destination, relation, and condition where relevant.
- For each view: question answered, focus, visible objects, and intended reading order.

Keep conceptual roles separate: agent, method skill, tool, information source, interface, check, human actor or decision maker, physical model, and output. Name people for the actual context: researcher, applicant, reviewer, operator, or another supported role. An interface is not a decision maker. A skill name does not establish an implemented agent or orchestrator. Keep **Existing**, **Proposed**, and **Future** distinct from the visual emphasis of the current slide.

Inspect current evidence before making implementation claims. Style references are not factual sources. Do not copy their model names, counts, dates, or architecture claims into a new subject. For HydroCNHS work, read [hydrocnhs](references/hydrocnhs.md); otherwise leave its vocabulary unloaded.

## Choose the view and style

Read [visual-grammar](references/visual-grammar.md). Default to a white or warm-white background, dark ink text, one color per role that stays distinct for color-blind readers (check it with `scripts/check_palette.py`), and simple filled icons, with space between connected objects. For hydrology and coupled water-system figures, the calm Nippon Colors palette in visual-grammar is the house style; its colors are close by design, so category words must carry the distinction. Match an explicit outline or dark reference when requested. Change appearance without changing the graph.

Color the meaningful internal icons/elements by function, not only their surrounding cards. When colored icons are requested, retain recognizable filled icons for key concepts even in a precise scientific workflow; density alone is not permission to replace them with colored boxes. Allocate space or separate overview and detail. Use a legend only when labels, icons and local keys leave a necessary encoding unclear; otherwise omit it. When needed, keep it small, readable and visually quiet. Preserve color semantics even when no legend is shown. Stage identity, component role, current focus and implementation status are separate encodings. Every color, fill, fade, gradient, and emphasis must encode a recorded meaning; omit effects that carry no information. When extending an existing harness, preserve that foundation relationship explicitly rather than implying a second independent execution system.

Keep both overview and detail diagrams label-led: short names, inputs/outputs, checks and branch conditions. Detail means more precise relationships, not explanatory sentences. Put takeaways, rationale and spoken scope explanations in notes or an external caption; retain only the shortest in-image status needed to avoid a false claim. Apply the text and legend checks in [visual-grammar](references/visual-grammar.md) to the actual rendered image, not only the prompt. In an icon-led framework figure (AI-agent paper style), each module shows one small line icon and one core-concept label of 1–3 words, with no description line ([hybrid-composition-and-cs-primitives](references/hybrid-composition-and-cs-primitives.md)).

Each visible card, caption, or key must answer a distinct reader question about an input, transformation, setting, comparison, or output. Replace vague or redundant category text with its specific function; remove it if no distinct meaning remains. When editable delivery is requested, deliver the assembled image and editable source along with the individual generated illustration layers so the user can revise both wording and artwork.

- **Overview:** major boundaries, stages, handoffs, and essential dependencies. Represent all required stages without exposing every internal operation.
- **Detail:** actual inputs, work, tools, important check, branch conditions, return targets, and named output.
- **Comparison:** equal sibling alternatives, shared input and convergence only where the domain supports them.
- **Mechanism/coupling:** show the relevant physical or operational causal sequence; do not force a generic agent loop onto it.

Use concrete labels such as “Search papers”, “Compare methods”, “Research plan”, or “Source records”. Avoid generic “artifact” labels. Explain unfamiliar terms through their function. Do not shrink text to rescue a crowded layout; simplify, allocate more space, or split views while preserving necessary relationships.

For a general audience, make the main route teach in stages: **what enters → what changes it → what comes out**. Place the first unfamiliar model name beside a plain-language function and write its full name with its abbreviation together; do not show that abbreviation alone anywhere in the visible figure unless the audience explicitly knows it. A reader should not need the notebook, presenter, or legend to identify the primary route. Keep calibration/observation links visually distinct from physical flow. Test the figure by asking someone to trace it in reading order and explain it without specialist vocabulary; record uncertainty rather than claiming comprehension without that test.

## Make connected progressive views

For a sequence, read [progressive-views](references/progressive-views.md). Establish and inspect the master before producing dependent detail images. Show the master first; wait only if the user requested a review pause or a material ambiguity requires a decision.

Keep the same map, labels, stage order, icons, and reading positions. Highlight the current stage and expand it in a stable detail region. Focus fading must not mean “unimplemented”; future status needs its own explicit label. Use consecutive static slides by default.

For applicable checked loops:

- **PASS:** connect the check to the named accepted output or next operation.
- **REVISE:** connect the check through a specific correction back to the operation that must change; show the subsequent recheck.
- **HUMAN:** show the question/choice and its resume destination, or label it explicitly as waiting/stopped.

Never join all outcomes to a record/checkpoint line that appears to advance the workflow. Do not add pass/revise/human to concepts that lack those outcomes. A future stage may be explained in detail without being claimed as implemented.

## Generate and inspect

Use the current built-in imagegen for illustrative image assets, following the user's requested route; use one request per distinct asset. Before generating, assign ownership of every visible element: generated illustration, evidence-based map/chart, or exact text/connector. For a bitmap-only diagram, a complete imagegen composition is suitable. When labels must be exact or the diagram must be editable, generate text-free illustration assets with intentional empty space and assemble them with native editable text and connectors in the requested editor; render its PNG for delivery. Do not generate baked-in labels only to hide them with opaque strips and redraw them. If a generated asset contains unwanted text, regenerate or make a targeted image edit. For an image edit, inspect the target first and provide it as an edit reference. Scientific data charts and exact geographic boundaries use data-backed tools, not imagegen.

Choose typography at the **actual delivery size**, not just the source canvas. Run `scripts/audit_paper_figure.py --print-width <inches>` on the exported PDF or the `.drawio` source; it reports text that will print below 6 pt (FIG012). For a project with `.paper/figures.yml`, run `scripts/audit_figures_manifest.py .paper/figures.yml --json` (read-only; checks declared `figure_sha256`, print legibility, and explicit `palette` colors without modifying the manifest). A large canvas hides small text: 28 px on a 2730-px-wide figure prints at about 5 pt when the figure is placed 7 inches wide. Expand or plainly explain unfamiliar abbreviations for the audience; move parameter inventories and narration to adjacent teaching material when they crowd the main image. Read [visual-grammar](references/visual-grammar.md) for the compositing and text checks. Preserve accepted regions when editing, and compare a candidate with the previous accepted version at the same viewing size before replacement. A requested user-preview gate prevents replacing the accepted image until the user confirms it.

Record the tool used and only model/version information actually exposed by that tool. Do not assert a requested model was used without evidence. Save selected images in the project, not only the image cache. Keep original generated files as provenance. Do not silently fall back to another provider, CLI, or drawing method.

Inspect actual output at full resolution and intended display size. Verify every important edge against the map, all exact labels, branch order, color roles, boundaries, spacing, and legibility. Full-image generation cannot guarantee identical pixels between views; require stable meaning and recognizable layout instead.

Correct the observed defect with a targeted edit. If the desired symbol/style already exists inside the target, prefer that single target reference over adding another full page that could be mistaken for the edit target. After any local edit, verify the whole page's title, active stage, labels and branches; a correct replacement icon does not prove the correct page was edited. If the same defect persists, simplify/restructure the affected layout before another attempt. Preserve failure history; use the active environment's retry limits rather than inventing an unbounded regeneration loop. Do not accept a wrong arrow because the figure looks polished.

## Verify and hand off

For editable delivery, read [editable-companions](references/editable-companions.md). Preserve the generated master's visual design unless redesign is requested. Compare the rendered companion with the accepted image at matching size, separately from testing actual edits. Individually movable raster illustrations are compatible with editable native text and connectors; their pixels are not editable. A whole-page PNG in a PPTX is a reference image, not an editable workflow. State editable object types and remaining reconstruction differences.

Choose the editable source for the handoff: PowerPoint when the user will revise a slide, draw.io when the primary object is a reusable flowchart, and a GIS source for a map. A companion `.drawio` is useful but not mandatory when native slide objects already permit editing. Computer use can inspect the real editor and test a manual edit; it need not be the authoring method when structured source creation is more precise and reproducible. In every case, actually change a label, move an illustration and connector, save, reopen, and check the rendered result.

Use [acceptance-and-failures](references/acceptance-and-failures.md), including its short 0–2 visual rubric, on the rendered figure at each intended display size. A revised image remains a candidate if any applicable gate fails or is unverified. Separate graph/spec checks, actual-image review, and audience feedback. Text matching and package validation cannot prove arrow correctness or comprehension.

Deliver the requested images and, when requested, a slideshow, reading cues, prompt/reference records, and concise QA findings. Use the presentation skill for file mechanics and research-talk-coach for requested talk/script work; their absence should not block a standalone diagram. Each view should have a clear pointing order and a transition to the next.

Preserve unaffected decks and project code. Keep proposals, examples, and generated figures distinguishable from empirical results. A successful example demonstrates that example, not general reliability. Do not claim listener understanding, scientific peer review, or precise timing without corresponding evidence.
