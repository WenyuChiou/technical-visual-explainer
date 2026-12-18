#!/usr/bin/env python3
"""Draw a paper-style framework figure of a simple tool-using LLM agent.

The kind of overview figure an AI-agent paper opens its method section with: the agent drawn as one container
holding its modules (1 planner, 2 actor, 3 critic, 4 memory), the environment it acts on, the person who gives the
task and the feedback, and the result. Each module is one large icon from the skill's bundled set and one
core-concept label; each arrow names what flows. The frame is quiet (light grey panels, thin grey borders), so color
comes only from the icons, the number badges and the branches. The agent design is generic, with no empirical
results.

Text sizes are fixed so that the smallest text still prints at 6 pt when the figure is printed 7 in wide.
Pure Python standard library; drawing helpers come from make_readme_hero.py in this folder.

usage: python docs/examples/make_agent_framework.py {en,zh-TW} OUT.svg
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_readme_hero import FONT, FRAME, FRAME_FILL, HUMAN_FRAME, INK, Svg, _ink, bubble, lines  # noqa: E402

W, H = 1620, 784
M = 16
ROLE = {"plan": "#3B6FB6", "act": "#DE7409", "critic": "#11A86A", "memory": "#B37FC2",
        "revise": "#981B0E", "human": "#7A3190"}

TEXT = {
    "en": {
        "agent": "LLM agent",
        "task": ["Compare three", "phones under", "$500"],
        "plan": "Planner", "act": "Actor", "critic": "Critic", "memory": "Memory",
        "env": "Environment", "result": "Result",
        "reply": ["Phone B", "best value"],
        "next": "next step", "call": "tool call", "obs": "observation", "recall": "recall",
        "lesson": ["REVISE", "lesson"], "feedback": "feedback",
    },
    "zh-TW": {
        "agent": "LLM 代理人",
        "task": ["比較三款", "500 美元內", "的手機"],
        "plan": "規劃", "act": "行動", "critic": "評估", "memory": "記憶",
        "env": "環境", "result": "結果",
        "reply": ["B 款", "最划算"],
        "next": "下一步", "call": "呼叫工具", "obs": "觀察結果", "recall": "取用經驗",
        "lesson": ["REVISE", "記下教訓"], "feedback": "回饋",
    },
}

# Grid: a person column on the left, the agent container (two rows of two modules), the environment and the
# result on the right. Modules hug their icon (about 75% of the module width).
XP, WP = M, 228                     # person column
CX0, PAD = 300, 18                  # agent container left edge, inner padding
MW, MH, ICON = 290, 298, 220        # module width, height, icon size
XA = CX0 + PAD                      # module column A (planner, memory)
XB = XA + MW + 180                  # module column B (actor, critic)
CX1 = XB + MW + PAD                 # container right edge
XR = W - M - MW                     # right column (environment, result)
Y0 = M                              # container top
Y1 = Y0 + 52                        # row 1 (planner, actor, environment)
Y2 = Y1 + MH + 86                   # row 2 (memory, critic, result)
Y1M, Y2M = Y1 + MH / 2, Y2 + MH / 2
GAP_Y = (Y1 + MH + Y2) / 2          # middle of the band between the rows


def module(svg: Svg, x, y, role, number, title, icon) -> None:
    svg.add("<g>")
    svg.rect(x, y, MW, MH, FRAME_FILL, FRAME, 1.6, rx=16, node=True)
    svg.add(f'<circle cx="{x + 34:g}" cy="{y + 36:g}" r="20" fill="{ROLE[role]}"/>')
    svg.text(x + 34, y + 44, str(number), 22, "#FFFFFF", True, "middle")
    svg.text(x + 64, y + 45, title, 26, INK, True)
    svg.icon(icon, x + MW / 2 - ICON / 2, y + 64, ICON)
    svg.add("</g>")


def outside(svg: Svg, x, y, title) -> None:
    """A panel outside the agent: a grey title, no number."""
    svg.rect(x, y, MW, MH, FRAME_FILL, FRAME, 1.6, rx=16, node=True)
    svg.text(x + 22, y + 45, title, 26, INK, True)


def build(lang: str) -> str:
    t = TEXT[lang]
    svg = Svg()
    markers = {"ink": INK, "revise": ROLE["revise"], "human": ROLE["human"]}
    svg.add(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    svg.add(f"<style>text {{ font-family: {FONT}; }}</style>")
    svg.add("<defs>" + "".join(
        f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
        f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{c}"/></marker>' for k, c in markers.items()) + "</defs>")
    svg.rect(0, 0, W, H, "#FFFFFF", rx=0)

    # The agent: one dashed container around its four modules.
    svg.rect(CX0, Y0, CX1 - CX0, Y2 + MH + PAD - Y0, "#FFFFFF", "#9AA3AE", 1.6, rx=20, dash="8 6")
    svg.text(XA, Y0 + 36, t["agent"], 24, INK, True)
    module(svg, XA, Y1, "plan", 1, t["plan"], "agent-planner")
    module(svg, XB, Y1, "act", 2, t["act"], "agent-tool-user")
    module(svg, XB, Y2, "critic", 3, t["critic"], "agent-checker")
    module(svg, XA, Y2, "memory", 4, t["memory"], "memory-store")

    # Outside the agent: the environment it acts on, and the result it returns.
    svg.add("<g>")
    outside(svg, XR, Y1, t["env"])
    svg.icon("environment-web", XR + MW / 2 - ICON / 2, Y1 + 64, ICON)
    svg.add("</g>")
    svg.add("<g>")
    outside(svg, XR, Y2, t["result"])
    svg.icon("answer-report", XR + MW / 2 - 70, Y2 + 58, 140)
    bubble(svg, XR + 20, Y2 + 212, MW - 40, t["reply"], XR + MW / 2)
    svg.add("</g>")

    # The person: gives the task (the one concrete example) and, later, feedback.
    svg.icon("user-question", XP + WP / 2 - 80, Y1 + 6, 160)
    bubble(svg, XP + 4, Y1 + 184, WP - 8, t["task"], XP + WP / 2)
    svg.line([(XP + WP + 4, Y1M - 50), (XA - 2, Y1M - 50)], INK, "ink", 2.0)
    svg.icon("human-reviewer", XP + WP / 2 - 80, Y2 + 46, 160)
    svg.text(XP + WP / 2, Y2 + 240, t["feedback"], 22, _ink(ROLE["human"], "#FFFFFF"), True, "middle")
    svg.line([(XP + WP + 4, Y2M - 34), (XA - 2, Y2M - 34)], ROLE["human"], "human", 2.0, "3 5")

    # The loop: plan -> act -> environment -> observe -> critic -> lesson -> memory -> recall -> plan.
    def label(x1, x2, y, text, color=INK) -> None:
        svg.text((x1 + x2) / 2, y - 12, text, 22, color, True, "middle")

    svg.line([(XA + MW, Y1M), (XB - 2, Y1M)], INK, "ink", 2.0)
    label(XA + MW, XB, Y1M, t["next"])
    svg.line([(XB + MW, Y1M), (XR - 2, Y1M)], INK, "ink", 2.0)
    label(XB + MW, XR, Y1M, t["call"])
    ex, cx = XR + MW / 2, XB + MW / 2
    svg.line([(ex, Y1 + MH), (ex, GAP_Y), (cx, GAP_Y), (cx, Y2 - 2)], INK, "ink", 2.0)
    label(CX1, XR, GAP_Y, t["obs"])
    svg.line([(XB, Y2M), (XA + MW + 2, Y2M)], ROLE["revise"], "revise", 2.0, "8 6")
    lines(svg, (XA + MW + XB) / 2, Y2M - 44, t["lesson"], 22, _ink(ROLE["revise"], "#FFFFFF"), True)
    ax = XA + MW / 2
    svg.line([(ax, Y2), (ax, Y1 + MH + 2)], INK, "ink", 2.0)
    svg.text(ax + 14, GAP_Y + 8, t["recall"], 22, INK, True)
    svg.line([(XB + MW, Y2M), (XR - 2, Y2M)], INK, "ink", 2.0)
    label(XB + MW, XR, Y2M, "PASS", _ink(ROLE["critic"], "#FFFFFF"))

    svg.add("</svg>")
    return "\n".join(svg.out) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) != 3 or argv[1] not in TEXT:
        print(__doc__.strip().splitlines()[-1])
        return 2
    Path(argv[2]).write_text(build(argv[1]), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
