# Acceptance and observed failure cases

## Small release rubric for an actual rendered figure

Apply these gates at each intended viewing size, not to source code or a prompt. Mark each applicable gate **0 = observed failure**, **1 = not yet verified or ambiguous**, or **2 = observed pass**; write one concrete observation per gate. A candidate can be shown for feedback, but do not replace an accepted figure unless every applicable gate scores 2 and any requested user-preview approval is received. This is a visual release check, not a claim that an untested audience understood the figure.

| Gate | What an observed pass means |
|---|---|
| Meaning and direction | A reader can trace input → process → output; all arrows, comparison links, geographic/data claims, and counts match the checked content map. |
| General-audience language | The first unfamiliar abbreviation is expanded or plainly explained near its first use; labels say what each stage does, without unexplained code or specialist shorthand; in an icon-led framework figure, a role noun such as “Retriever” next to its icon does this. Do not print instructional scaffolding such as “Plain-language guide” or “How to read this” inside the figure; the labels themselves should teach. |
| Layout and legibility | Main elements follow a deliberate grid; labels align with their objects; visual weights and whitespace are balanced; no crop, seam, collision, or floating explanation competes with the route. Necessary text meets the brief's display-size threshold, and printed text is at least 6 pt at the final width (`scripts/audit_paper_figure.py --print-width`). Purposeful breathing room is allowed; empty regions are judged under compactness. |
| Compactness | Each card's content fills most of its card (start from about two thirds of its area); card heights follow their content rather than a shared maximum; in an icon-led module the icon spans about 70–80% of the module width; no empty region larger than a card remains; the aspect ratio suits the target column. When several candidate layouts exist, score this gate for each before choosing. |
| Role icons and color | Each role has one recognizable icon from one consistent set, filled in its role color and identifiable at print size; the role palette passes `scripts/check_palette.py`, or a WARN is backed by labels and icons. In an icon-led figure with detailed colored icons, the frame around them stays gray and thin; role color is limited to the icons, number badges and branch lines. An accepted figure's icons, palette, and wording are kept unless the user asked to change them. |
| Editable handoff, when requested | Exact labels and connectors are native editable objects; illustrations can be moved separately; a label, image, and connector survive edit → save → reopen. |
| Replacement evidence, when applicable | Identify the *actual* accepted reference, not an intermediate candidate; view it beside the revision at matching size. The new figure fixes named defects without collapsing accepted pathways or degrading accepted regions; requested user approval is obtained before promotion. |

Automated package, spelling, or token tests can support the check but cannot award a 2 for visual layout or audience comprehension. If a gate scores 0 or 1, keep the existing accepted figure and revise or document the missing evidence. When the brief asks for a novice figure, a jargon-free trace test with a fresh reader is stronger evidence; without that test, report the audience outcome as unmeasured.

## Three independent evidence layers

1. **Content graph:** required objects/relations, names, stages and statuses match the brief. Check conditions, unreachable objects, bypasses, false joins and exact return destinations.
2. **Actual image:** inspect every important arrow start, end and arrowhead; visible spelling; reading hierarchy; color/shape roles; cropping and overlap. Inspect at the requested destination's size. For slide-and-README delivery inspect both presentation size and the intended README width (about 900 px for the current user case); do not require unused destinations. A text file or PPT package pass proves none of these.
3. **Audience:** can a fresh listener state the input, main path, decisions and limit? Until observed, comprehension and style satisfaction remain unmeasured.

For a family, additionally compare stable navigation labels/order/positions, focus versus implementation status, recurring icons and boundary meaning. A contact sheet is useful for continuity but does not replace inspecting individual pages.

When filled colored icons are requested, inspect the actual internal color areas, not just card borders or a prompt saying “colorful”. Pick recurring objects and trace their category, silhouette and colored parts from overview to detail. Verify each standalone image is interpretable through its labels and local keys; require a legend only for necessary encodings left unexplained. Examine consecutive views at the intended screen size, including the least-emphasized stage and longest label. A screen test observes layout and navigation, not audience understanding.

Check visible text separately from topology: overview and detail should contain functional labels, short checks/conditions and essential status, with narration in notes or an external caption. Find and remove repeated scope sentences and takeaways that merely describe the arrows. Then judge whether a legend is needed at all; if needed, inspect its area, contrast and prominence at delivery size. It must not compete with the main diagram. Correct arrows do not compensate for missing requested icons or excessive prose, and a successful editing test does not establish acceptable design.

For requested editable companions, additionally follow [editable-companions](editable-companions.md). Compare the target-editor baseline with the unchanged master at matching dimensions, including outer frames, separators, typography and spacing. Separately verify actual editable object types, endpoint identities and connection sites; edit, save, reopen and inspect the resulting routes. Report specific visual differences, independent labels, raster-only icons, unsynchronized aliases and untested editors explicitly.

For a proposed replacement, keep the accepted image untouched while making a candidate. Show old and new at the same intended display widths and at presentation size. Record legibility, seams, crop, overlap, causal accuracy, and editability as separate observations. Passing these checks does not substitute for the user's requested visual approval; only promote after that approval. If key labels become too small, move details to an adjacent table rather than shrinking them.

## Failure record from AutoResearchAgent

| Observed problem | Prevention / acceptance question |
|---|---|
| User requested a precise workflow but received mascot/cartoon styling | Distinguish illustrative icons from narrative cartoons; inspect actual style references |
| Overview accumulated coordinator, state buses and internal decisions | Keep architecture level explicit; move operations to details without deleting stage coverage |
| Generic agent proposal obscured its Codex foundation | Show the actual existing/proposed boundary and dependency |
| Several pages behaved like unrelated diagrams | Use a stable stage registry and recurring map with one current focus |
| Literature revision line had an unclear origin | Trace from check to correction to the exact rework node |
| PASS, REVISE and HUMAN joined a checkpoint bus | Records are not a control-flow continuation; no bypass around acceptance |
| Stages 5–7 had outcome labels without clearly closed loops | Separate each detail stage and inspect each branch |
| “Accepted paper” could imply external publication | Use “Reviewed draft” or explicitly internal acceptance when intended |
| Color encoded roles, stages and future state inconsistently | Separate role, focus and implementation status |
| Removing gradients accidentally forced hollow single-color outlines | Keep flat filled color areas; remove only the unwanted lighting effect |
| Necessary color/line meaning was explained only in chat | Make the image self-contained with labels or a minimal key; a full legend is optional |
| Detail views contained “Stage 3 decides…” and long “Future extension…” explanations | Move narration to notes; retain actual operations and one necessary short scope label |
| A prominent repeated legend occupied space despite self-explanatory labels | Omit the redundant legend; keep the semantic palette and necessary local keys |
| An entire stage was assigned one color although its detail contained several roles | Neutral stage container; meaningful colored subparts and stable stage ID/name |
| A repeated module changed category because of its column or icon choice | Trace recurring semantic objects and distinguish operation, information and verdict |
| Repeated full generation changed stage names and layouts | Edit with accepted references and an exact shared registry |
| Token tests passed while arrows remained wrong | Keep text smoke checks separate from image evidence |
| A stage PPTX passed editing tests but dropped the legend frame/dividers and changed fonts and spacing | Compare the rendered baseline against the unchanged master; editing success does not establish appearance fidelity |
| Watershed Routing concept image contained generated text covered by wide opaque strips, followed by vector text cards | Give generated assets and editable text distinct responsibilities from the start; request text-free assets, leave label space, and never conceal generated wording with a matching-color mask. Inspect the rendered candidate at notebook and slide sizes. |
| Watershed Routing revised candidate kept the science but had uneven stage widths, floating comparison text, excess lower whitespace and unexplained abbreviations | Retain accepted central illustrations and map; repair the text hierarchy and alignment on a shared grid, define first-use terms, then score the actual notebook-width and slide renders before promotion. |
| A visually tidy Watershed Routing revision was compared against the wrong “old” candidate and collapsed seven parallel runoff/routing pathways into one | Name and show the user's accepted reference before judging improvement. Preserve its seven-path topology; remove meta-annotations and repair terminology without replacing the scientific story with a simpler one. A high layout score cannot compensate for failed reference fidelity. |

## Failure record from an accepted framework figure

| Observed problem | Prevention / acceptance question |
|---|---|
| Applying the default style rules to an accepted framework figure shrank its role icons to one ink color, replaced its distinct role colors with four close tea tones, and removed the robot that marked the language model; the user preferred the accepted version | Start from the accepted figure; user styles override defaults; role icons stay recognizable and colored; check the palette with `scripts/check_palette.py` |
| Running the 4–6 layout exploration on an already accepted figure produced a layout with large empty areas, which the user rejected | Skip layout exploration when an accepted figure exists unless asked; score compactness for every candidate |
| The preflight audit passed a full-width figure whose smallest text printed at about 5 pt: it compared PDF font sizes in page units without scaling to the print width, and it skipped the check silently when PyMuPDF was not importable | Audit with `--print-width`; `.drawio` sources are checked without PyMuPDF; a check that cannot run is reported as skipped, not as a pass |
| The accepted figure itself had orange and green at the same lightness, which red-green color-blind readers cannot tell apart | Run `scripts/check_palette.py` on accepted figures too, and report the result instead of assuming an accepted palette is safe |

## Negative development example: flood–household coupling

A coupled flood/household redesign preserved the checked decision branches and produced a working editable companion, but the user rejected its visual design: the legend was oversized and meaningful colored icons had been removed. Treat it as a failed example for that brief, not an approved style reference. This does not erase the narrower editing-test evidence.

The correction is to retain colored icons on key physical/behavioral concepts, keep a small readable legend, and preserve equations, conditional routes and model boundaries. A large feedback mapping must not be confused with a legend. If named mappings replace connected feedback lines, disclose the representational change and verify each origin/recipient; never imply aliases are automatically synchronized. A legend showing colored arrows must match the actual arrows. Missing scientific notation blocks an exact publication replacement even when a simplified demonstration is usable.

## Behavioral tests

Use realistic tasks with sufficient raw context, not the expected answer. Check: complete brief proceeds; missing purpose/audience triggers only relevant questions; consumer process contains no water assumptions; an empirical scatterplot uses real data/standard plotting; false branch joins are found; a future stage is not described as already implemented.

In a forward test, let an independent agent read the skill and task without the author's conclusions. Preserve the actual response and inspect its decisions. Do not replace this with hand-written “passing” fixtures. For a negative test, report the defect and why it breaks the graph, not merely a missing keyword.

Completion requires no unresolved critical semantic errors and no unreadable key labels. Record observations and remaining limitations, not unsupported self-scores. A test topic used to refine the skill is a development example, not an untouched held-out benchmark.

## Optional structural helper

`../scripts/check_graph.py` checks a small directed specification for unknown endpoints, acceptance bypasses, rework paths and unresolved human terminals. Its CLI describes the optional input fields. Use it for larger checked-loop families when a graph record already exists; it does not impose a schema on the research agent. `../evals/test_graph.py` exercises positive and deliberately broken graphs. A passing graph must still be traced against the actual image.
