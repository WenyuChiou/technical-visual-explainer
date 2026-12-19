# Role Icon Sets

Use this reference when a Mode 2 figure needs generated icons: a framework, architecture or workflow figure in which
each module or actor gets one recognizable picture. It gives a style recipe for figures of AI-agent and LLM-agent
frameworks, the steps to generate a matching set, the checks before use, and a bundled reference set.

## Bundled reference set

[`assets/icons/agent-workflow/`](../assets/icons/agent-workflow/) holds thirteen line icons in one style, each a
512 x 512 transparent PNG, made with an image generator from the recipe below: one robot agent in five roles, two
people and six objects, enough for a retrieval-and-check workflow and a tool-using agent. The README figure and the
example agent framework figure of this repository use them. Use them directly in a figure of that kind, or give two
of them (one agent and one object) to the image generator as the style reference for a new set. Lay them out by the
icon-led figure rules in [hybrid-composition-and-cs-primitives](hybrid-composition-and-cs-primitives.md): one small
icon beside or under one core-concept label per module.

| File | Shows | Accent color |
|---|---|---|
| `user-question.png` | a person at a laptop with a question-mark speech bubble | blue |
| `documents.png` | a fanned stack of pages with highlighted lines | blue, yellow highlight |
| `agent-retriever.png` | the agent robot head beside a page under a magnifying glass | purple |
| `agent-writer.png` | the agent robot head beside a pencil writing on a page | orange |
| `citation-link.png` | a page with a highlighted line chained to a bookmark | blue, yellow highlight |
| `agent-checker.png` | the agent robot head beside a clipboard with check marks | green |
| `human-reviewer.png` | a person with a headset holding a clipboard with check marks | purple |
| `answer-report.png` | an answer page with text lines and a check badge | green |
| `retry-search.png` | a circular arrow around a magnifying glass | red |
| `agent-planner.png` | the agent robot head beside a card with three steps joined by arrows | blue |
| `agent-tool-user.png` | the agent robot head with a wrench and a gear | orange |
| `memory-store.png` | a database stack with a note card in front | purple |
| `environment-web.png` | a globe behind a browser window with a search field | blue, orange |

## Style recipe for AI-agent framework figures

Overview figures in AI-agent papers (for example Reflexion, Voyager, MetaGPT and AutoGen) keep their icons small and
simple: a monoline outline or flat two-tone pictogram beside or above each module title, about 3 to 5 times the
label's text height, inside a light module with a thin border. Roles are told apart by the object an agent holds or by one
accent color, not by detailed drawing. Recipe:

- Monoline outline: one dark ink stroke of the same width on every icon, round caps and joins. White fill only, plus
  one flat accent color on a few small areas (the agent's visor, a badge, a highlighted line). No shading, gradient,
  drop shadow, glow, 3D, or background circle or tile.
- One agent character for every language-model agent: the same rounded robot head with a visor and antenna and the
  same body in every icon. Only its accent color and the object beside it change. People are simple outlined figures;
  never a specific real person.
- Few details: an object reads from its silhouette and two or three inner lines (a page has a folded corner and three
  text lines; a database is three stacked disks). Leave out detail that disappears at 0.3 in.
- No readable text, letters or numbers inside icons; lines stand for text. A symbol such as a question mark or a
  check mark is fine. The figure's labels stay vector text next to the icon.
- Accent colors come from the figure's palette, the one that passes `scripts/check_palette.py`, so an icon's accent
  matches its number badge.

## Generating a set

1. Write one brief: the style recipe, a palette, and per icon a file name, its subject, its object and its accent color.
2. Generate the main agent icon first. Give it as the reference image for every other icon with that character, and
   one finished object icon as the style reference for the rest.
3. Ask for a transparent background. If the generator can only return white, remove only the white region that
   touches the image border, so white inside the icon stays.
4. Look at every icon at its final display size on its module fill. Regenerate any icon that shows text, a different
   character, a drifted stroke width or color, or an object that does not read at that size.
5. Trim each icon to its subject, pad it to a square, and store a transparent PNG at least twice the largest size it
   is shown at (512 px covers display sizes up to 256 px).
6. Keep the brief with the set and reuse the set in later figures and revisions instead of regenerating single
   icons.

## Checks before use

- Every icon reads at the printed size, about 0.3 to 0.5 in wide, and the role is clear from silhouette and object.
- The agent character is identical across roles; only the accent and object differ.
- Stroke width and accent color match across the set; no icon looks heavier or busier than the others.
- Icons carry no text, and no white box remains around an icon on a gray module.
- One icon per role. An agent character is a role icon, not a mascot: it appears at the module it stands for, not as
  decoration.
