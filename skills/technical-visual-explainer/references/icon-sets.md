# Role Icon Sets

Use this reference when a Mode 2 figure needs generated icons: a framework, architecture or workflow figure in which
each module or actor gets one recognizable picture. It gives a style recipe for figures of AI-agent and LLM-agent
frameworks, the steps to generate a matching set, the checks before use, and a bundled reference set.

## Bundled reference set

[`assets/icons/agent-workflow/`](../assets/icons/agent-workflow/) holds thirteen icons in one style, each a 512 x 512
transparent PNG, made with an image generator from the recipe below: nine for a generic retrieval-and-check agent
workflow, and four (planner, tool user, memory, environment) added later for a tool-using agent, with two of the first
nine given as the style reference. The README figure and the example agent framework figure of this repository use
them. Use them directly in a figure of that kind, or give two of them (one
agent and one object) to the image generator as the style reference for a new set. Lay them out by the icon-led
figure rules in [hybrid-composition-and-cs-primitives](hybrid-composition-and-cs-primitives.md): one large icon and
one core-concept label per module.

| File | Shows | Role color |
|---|---|---|
| `user-question.png` | a person at a laptop asking a question | blue |
| `documents.png` | a fanned stack of pages with highlighted lines | blue, yellow highlight |
| `agent-retriever.png` | the agent robot searching papers with a magnifying glass | purple |
| `agent-writer.png` | the agent robot typing an answer at a laptop | orange |
| `citation-link.png` | a highlighted line chained to a bookmark | blue, yellow highlight |
| `agent-checker.png` | the agent robot holding a checklist | green |
| `human-reviewer.png` | a person with a headset reviewing a checklist | purple |
| `answer-report.png` | an answer page with a chart and a check badge | green |
| `retry-search.png` | a circular arrow around a magnifying glass over a page | red |
| `agent-planner.png` | the agent robot pointing at a flowchart on a whiteboard | blue |
| `agent-tool-user.png` | the agent robot holding a wrench next to an open toolbox | orange |
| `memory-store.png` | a database stack holding note cards | light purple, yellow highlight |
| `environment-web.png` | a globe behind a browser window and a terminal window | blue |

## Style recipe for AI-agent framework figures

Overview figures of multi-agent LLM frameworks usually show each module as an agent with a role, holding a prop that
says what it does, inside a tinted module panel. Recipe:

- Detailed flat illustration with soft cel shading: each surface has its base color, one slightly darker shade and one
  small highlight. One dark outline of the same width on every icon. No drop shadow, glow, photo-realism, heavy 3D,
  gradient background, or background circle or tile.
- One agent character for every language-model agent: the same head, eyes, body and proportions in every icon. Only
  its role accent (for example a scarf, a chest badge and ear pieces in the role color) and its prop change. People
  are simple characters with a face; never a specific real person.
- Props carry real detail at a readable scale: pages with a header bar and text lines, charts with bars and an axis, a
  laptop with a keyboard and colored code lines.
- No readable text, letters or numbers inside icons; bars or squiggles stand for text. A symbol such as a question
  mark or a check mark is fine. The figure's labels stay vector text next to the icon.
- Role colors come from the figure's palette, the one that passes `scripts/check_palette.py`, so the icon accent
  matches its panel.

## Generating a set

1. Write one brief: the style recipe, a palette, and per icon a file name, its subject, its prop and its role color.
2. Generate the main agent icon first. Give it as the reference image for every other icon with that character, and
   one finished object icon as the style reference for the rest.
3. Ask for a transparent background. If the generator can only return white, remove only the white region that
   touches the image border, so white inside the icon stays.
4. Look at every icon at its final display size on its panel tint. Regenerate any icon that shows text, a different
   character, a drifted outline or color, or a prop that does not read at that size.
5. Trim each icon to its subject, pad it to a square, and store a transparent PNG at least twice the largest size it
   is shown at (512 px covers display sizes up to 256 px).
6. Keep the brief with the set and reuse the set in later figures and revisions instead of regenerating single
   icons.

## Checks before use

- Every icon reads at the printed size, about 0.3 to 0.5 in wide, and the role is clear from silhouette and prop.
- The agent character is identical across roles; only the accent and prop differ.
- Outline width, shading and color saturation match across the set; no icon looks heavier than the others.
- Icons carry no text, and no white box remains around an icon on a tinted panel.
- One icon per role. An agent character is a role icon, not a mascot: it appears at the module it stands for, not as
  decoration.
