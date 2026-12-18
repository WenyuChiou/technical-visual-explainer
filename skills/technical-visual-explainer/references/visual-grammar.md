# Visual grammar and style profiles

## Default: one distinct color per role

Use a white or warm-white background and dark ink text. Give each role (stage, actor, or information category) one flat color, and check that every pair stays apart for readers with normal vision and with color blindness: run `python scripts/check_palette.py "#hex,#hex,..."` and fix any FAIL before drawing. A WARN means the pair works only for large filled areas that also carry a label or icon. Medium gray, blue, orange, and green at different lightness are a safe start for four roles; for example `#666666`, `#3366CC`, `#CB6B0B`, `#33995E` passes. `scripts/flowchart_kit.py` ships a seven-role palette that passes (`ROLE_PALETTES["distinct"]`). Orange and green at the same lightness fail for red-green color blindness, and a blue-gray next to a blue is weak for everyone. Avoid neon colors, gradients, glow, decorative mascots, and 3D scenes unless the user requests them. Explicit user palettes, reference designs, dark themes, physical color conventions, contrast requirements, and accessibility needs take precedence.

## Hydrology profile: calm Japanese-inspired palette

For hydrology, regionalized-model, and related scientific-process explanations, use this verified Nippon Colors category palette as the house style. Apply the Japanese-inspired treatment to **category colors**, not to decorative backgrounds. Prefer low-saturation, gray-shifted tea, ink, blue-gray, and gray-green colors with generous whitespace. Boxes encode real module boundaries rather than dashboard decoration. Avoid bright purple, vivid blue, bright green, red-magenta accents, neon colors, gradients, glow, mascot robots, and 3D scenes unless the user explicitly requests them. Exact names and RGB values come from [Nippon Colors](https://nipponcolors.com/).

| Information category | Nippon color | Required redundant cue |
|---|---|---|
| Local input, forcing, or state | AINEZUMI `#566C73` | `LOCAL` plus source/state icon |
| Regionalized or locally derived parameter | RIKYUCHA `#897D55` | `REGIONALIZED` plus map/lookup label |
| Calibrated model-process parameter | NAMAKABE `#7D6C46` | `CALIBRATED · MODEL` plus parameter list |
| Calibrated routing or transfer parameter | GINSUSUTAKE `#82663A` | `CALIBRATED · ROUTING` plus route/curve symbol |
| Observed or measured reference | SUMI `#1C1C1C` | `OBSERVED` plus gauge/marker symbol |
| Simulated or modeled output | RIKYUNEZUMI `#707C74` | `SIMULATED` plus solid model-output line |

Use SHIRONERI `#FCFAF2` only as an optional neutral ground; the user may prefer pure white. The three parameter colors intentionally belong to one quiet tea/earth family (they fail `scripts/check_palette.py`), so explicit category words and parameter lists are mandatory. Use solid arrows for physical flow, dashed labeled arrows for parameter transfer, and dotted connectors for comparison or calibration evidence. Never rely on muted hue alone: preserve labels, icons, geometry, markers, or line patterns, then inspect the final figure at delivery size and in grayscale.

Use color by information category, not by stage or column. For physical hydrology diagrams, natural water may remain a subdued blue-gray, but it must not be confused with the categorical color key. Record the adjusted role map for the whole figure family. Do not add culturally themed decoration merely to make a figure look Japanese.

For an editable explanatory figure, use imagegen for the illustrative elements and render the primary PNG from the layered native composition. Keep exact labels and connectors editable in the requested source format. Choose one background at composition time; do not cover baked-in text with large opaque rectangles or bands, since their seams and changed texture remain visible. If a generated element has an unwanted label, regenerate or edit that element before composition. Prefer short labels over shrinking text, and verify glyph size at the user's actual notebook, slide, or print width. An SVG or PPTX is editable only to the extent that its objects actually remain separate; embedded raster illustration pixels are still raster.

## Meaningful color inside each module

- Apply role color to substantial visible areas of the functional icon itself. On the lighter muted fills, use deep-navy details or outlines; reserve white negative details for fills that retain enough contrast at delivery size. A colored card or thin colored outline around a white interior is insufficient for a filled-color brief. Flat solid fills do not require gradients or lighting effects. Keep labels navy for readability.
- Assign color by the represented object's function, not its stage or column. A stage can include multiple roles. Use a neutral stage boundary and a small composite icon when useful: teal papers plus blue search, or green review shield plus orange revision pen. Every colored subpart must have an identifiable meaning; a palette is not a requirement to make every icon multicolored.
- Decide whether a legend is needed. If names, recognizable icons, branch labels and local keys already explain the necessary distinctions, omit it, including on a standalone image. Functional color consistency still applies. If an otherwise unexplained color, symbol, scale or line type changes interpretation, retain the smallest local key or legend that explains it; a detached image must not depend on a previous page. Keep meanings and ordering stable when keys recur, without forcing unused entries onto every view.
- Minimize the legend's visual weight: short labels, tiny color/icon samples, no prominent heading, large enclosing card or competing full-width band. A single quiet line or local key is preferable. For a landscape diagram, about 5% of canvas height is a starting upper allocation to try, not space to fill or a universal limit. First remove redundant entries or shorten labels; never make essential text unreadable. Judge area, contrast and hierarchy at delivery size, not just height. A scientific scale or substantive feedback mapping is not expendable legend decoration.
- Preserve a requested colored-icon vocabulary in key concepts of scientific diagrams. For example, assets can use an orange house, flood hazard blue water, vulnerability a teal house/waterline, household behavior purple people, and insurance a plum policy document. Register each icon's meaning for that figure; these are examples, not a fixed domain palette. Icons sit with the concepts they identify and do not replace decision diamonds, equations or necessary labels. Avoid adding an icon to every minor predictor merely to fill space.
- Register important icon silhouettes and semantic parts, including their overview and detail instances. A document stays teal when attached to a tool; a plotting operation is blue while its saved results are teal. A correction is orange even on the main route. Distinguish a tool that inspects a file from the acceptance check that judges its findings. Do not substitute a database symbol for an execution platform.
- Record the meaning of every visual effect. A pale fill and its darker stroke may express the same category with a subordinate background. A focus outline means “this view”; status words mean Existing/Proposed/Future. Neither implies success without an actual verdict.
- Use a gradient only for a real ordered/continuous quantity or transition, with its direction and endpoints explained. For discrete module classes, use flat colors. Remove an effect if its meaning cannot be stated.
- Color must be redundant with names, shapes or labels; do not require color perception to identify an important branch. Do not add decorative colored objects unrelated to a node or connection.

For the AutoResearchAgent example, stage containers are neutral. Literature combines teal papers and blue search; topic debate uses purple reasoning bubbles; planning combines a teal plan and purple design checklist; execution/validation combines blue execution tools, teal results and a green check; plotting/writing combines blue plot and purple writing; review/revision combines green check and orange correction; records combine teal package and green completeness check. Number, name, silhouette and position identify each stage. Existing Codex uses a neutral terminal/platform symbol as the shared execution foundation. The proposed research layer specifies how that foundation is used for research, not a second runtime. This is an example registry, not a universal seven-stage template.

## Optional: dark technical explanation

Use deep navy #0C1428, light text #F1F4FA, and brighter versions of the same role colors. Preserve the graph, reading order and relative emphasis. Avoid glowing borders that obscure arrow endpoints. Do not inherit a dark reference's technical statements or promotional wording.

## Structure and lines

Choose one primary reading direction. Use direct orthogonal routes with room around arrowheads. Distinguish flow from dependency/containment/zoom using line style and a short label when needed. Within a figure, one line style must not silently carry incompatible meanings.

Prefer solid directed lines for work/data flow and clearly labeled dashed returns for correction. A dependency link such as “Uses Codex execution and tools” must land on a boundary or component it actually supports, not resemble an alternative step in the main process. Do not draw a broad horizontal bus unless a shared bus genuinely exists.

Sibling alternatives must join at a common recipient, not travel through each other. Never let an arrow terminate on text, a random panel edge, or the middle of an unrelated chain. A source-supported dependency into a named panel boundary is valid; do not invent edges into all internal nodes to make it look more explicit. If a connection would crowd the figure, change the layout while preserving its meaning.

## Text allocation: labels in the diagram, explanation outside

Use short verb/object module labels and noun output labels. Start with roughly 2–5 words for a label, adjusted for language and necessary technical meaning; this is not a rigid word cap. A node gets one primary label and only a necessary qualifier. In an icon-led framework figure (AI-agent paper style), the module label is the core concept alone, 1–3 words, and the icon carries the rest ([hybrid-composition-and-cs-primitives](hybrid-composition-and-cs-primitives.md)). Check questions such as “Claims supported?” and branch conditions are functional labels, not narrative prose. Preserve exact equations, units and scientific conditions when needed.

Before generation, separate exact **visible labels** from **notes/caption only**. A heading names the subject. Put takeaway sentences, teaching commentary, transition sentences and repeated architecture/scope explanations outside the diagram by default. This also applies to detail views: added detail belongs in nodes, relationships and checks. User-requested annotated teaching graphics can use concise callouts when those callouts are the intended content.

For example, “Stage 3 decides how to study the selected direction” belongs in the speaker notes; the diagram already shows the planning operations. Replace “Future extension — current case ends before execution” with a small “Future work” label on the relevant stage boundary, and explain the case limit in notes. Keep a necessary endpoint such as “Case ends at Stage 3” once, rather than repeating it across the title, output and footer. “Existing Codex harness” on the actual foundation boundary conveys the relationship without an extra explanatory footer sentence.

After rendering, inspect every visible text block: does it name an object, relation, condition, status or necessary quantity? If it merely narrates what the arrows already show, move it outside. Inspect legend salience separately: if it attracts attention before the main process, remove redundancy or simplify its treatment. Do not refill space recovered by deleting prose with new text; shrink the card or move its neighbors closer instead, so no large empty region remains (see the compactness gate in [acceptance-and-failures](acceptance-and-failures.md)).

For beginner-facing figures, use a plain-language function name before a technical model name. Define an abbreviation at first use in the image or adjacent teaching text, and test whether the detached image is still understandable. Keep long parameter lists in a neighboring table unless the parameter relationships are the actual subject of the figure.

## Reference use

When supplied, the user's AI Research Skills reference illustrates stage organization and cross-stage support. The AI Agent learning project illustrates modular boundaries, parallel branches and convergence. Preserve those design principles, not their exact counts, identifiers or claims. These historical examples are optional, not prerequisites for another user's diagram.

For each reference record: source, image role (style, topology evidence, edit target), features adopted, and features intentionally not adopted. A local path is provenance, not a required runtime dependency of this skill. The prose profiles above remain usable without the original machine.

## Prompt outline

Use case / audience / aspect ratio / one message.
Reference image roles, retained regions and accepted master.
Exact short labels and their placement.
Directed edges and branch conditions; allowed return targets and terminal waits.
Role colors, reading order, whitespace and fixed family anchors.
Scientific/software non-claims and forbidden layout implications.
Change only the identified defect when editing.
