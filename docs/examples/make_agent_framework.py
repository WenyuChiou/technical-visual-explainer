#!/usr/bin/env python3
"""Draw a paper-style framework figure of a simple tool-using LLM agent.

The kind of overview figure an AI-agent paper opens its method section with: the agent drawn as one container
holding its modules (1 planner, 2 actor, 3 critic, 4 memory), the person who gives the task, the environment the
agent acts on, and the result. The actor calls tools and reads the observations, step after step, until it has a
draft answer; the critic sends the draft on with PASS, or with REVISE writes a lesson into memory, which the planner
reads on the next attempt. Each module is a short wide box: one small line icon from the skill's bundled set, its
number and one core-concept label; each arrow names what flows. The frame is quiet (light grey panels, thin grey
borders), so color comes only from the icon accents, the number badges and the branches. The agent design is
generic, with no empirical results.

Text sizes are fixed so that the smallest text still prints at 6 pt when the figure is printed 7 in wide.
Pure Python standard library; drawing helpers come from make_readme_hero.py in this folder.

usage: python docs/examples/make_agent_framework.py {en,zh-TW} OUT.svg
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_readme_hero import FONT, FRAME, FRAME_FILL, INK, Svg, _ink, bubble, lines  # noqa: E402

W, H = 1620, 478
M = 16
ROLE = {"plan": "#3B6FB6", "act": "#DE7409", "critic": "#11A86A", "memory": "#B37FC2", "revise": "#981B0E"}

TEXT = {
    "en": {
        "agent": "LLM agent",
        "task": ["Compare three", "phones under", "$500"],
        "plan": "Planner", "act": "Actor", "critic": "Critic", "memory": "Memory",
        "env": "Environment", "result": "Result",
        "reply": ["Phone B:", "best value"],
        "give": "task", "next": "next step", "call": "tool call", "obs": "observation",
        "draft": "draft answer", "revise": ["REVISE", "falls short"], "lesson": "lesson", "recall": "past lessons",
    },
    "zh-TW": {
        "agent": "LLM 代理人",
        "task": ["比較三款", "500 美元內", "的手機"],
        "plan": "規劃", "act": "行動", "critic": "評估", "memory": "記憶",
        "env": "環境", "result": "結果",
        "reply": ["B 款最划算"],
        "give": "任務", "next": "下一步", "call": "呼叫工具", "obs": "觀察結果",
        "draft": "答案草稿", "revise": ["REVISE", "不合格"], "lesson": "教訓", "recall": "過往教訓",
    },
}

# Grid: the person on the left, the agent container (two rows of two modules), the environment and the result on
# the right. Each module is a short wide box: a line icon on the left, the number and the label beside it.
XP, WP = M, 188                     # person column
CX0, PAD = 280, 18                  # agent container left edge, inner padding
MW, MH, ICON = 320, 140, 108        # module width, height, icon size
XA = CX0 + PAD                      # module column A (planner, memory)
XB = XA + MW + 170                  # module column B (actor, critic)
CX1 = XB + MW + PAD                 # container right edge
XR = W - M - MW                     # right column (environment, result)
Y0 = M                              # container top
Y1 = Y0 + 52                        # row 1 (planner, actor, environment)
Y2 = Y1 + MH + 96                   # row 2 (memory, critic, result)
Y1M, Y2M = Y1 + MH / 2, Y2 + MH / 2
GAP_Y = (Y1 + MH + Y2) / 2          # middle of the band between the rows


def module(svg: Svg, x, y, role, number, title, icon) -> None:
    svg.add("<g>")
    svg.rect(x, y, MW, MH, FRAME_FILL, FRAME, 1.6, rx=16, node=True)
    svg.icon(icon, x + 16, y + (MH - ICON) / 2, ICON)
    svg.add(f'<circle cx="{x + 160:g}" cy="{y + MH / 2:g}" r="20" fill="{ROLE[role]}"/>')
    svg.text(x + 160, y + MH / 2 + 8, str(number), 22, "#FFFFFF", True, "middle")
    svg.text(x + 190, y + MH / 2 + 9, title, 26, INK, True)
    svg.add("</g>")


def outside(svg: Svg, x, y, title, title_y) -> None:
    """A panel outside the agent: a title, no number."""
    svg.rect(x, y, MW, MH, FRAME_FILL, FRAME, 1.6, rx=16, node=True)
    svg.text(x + ICON + 32, y + title_y, title, 26, INK, True)


def build(lang: str) -> str:
    t = TEXT[lang]
    svg = Svg()
    pass_ink = _ink(ROLE["critic"], "#FFFFFF")
    markers = {"ink": INK, "pass": pass_ink, "revise": ROLE["revise"]}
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
    outside(svg, XR, Y1, t["env"], MH / 2 + 9)
    svg.icon("environment-web", XR + 16, Y1 + (MH - ICON) / 2, ICON)
    svg.add("</g>")
    svg.add("<g>")
    outside(svg, XR, Y2, t["result"], 38)
    svg.icon("answer-report", XR + 16, Y2 + (MH - ICON) / 2, ICON)
    bubble(svg, XR + ICON + 28, Y2 + 56, MW - ICON - 40, t["reply"], XR + ICON + 52)
    svg.add("</g>")

    # The person gives the task (the one concrete example) to the agent.
    icon_size = 116
    svg.icon("user-question", XP + WP / 2 - icon_size / 2, GAP_Y - icon_size / 2, icon_size)
    bubble(svg, XP, GAP_Y + icon_size / 2 + 18, WP, t["task"], XP + WP / 2)
    svg.line([(XP + WP + 6, GAP_Y), (CX0 - 2, GAP_Y)], INK, "ink", 2.0)
    svg.text((XP + WP + CX0) / 2, GAP_Y - 12, t["give"], 22, INK, True, "middle")

    def label(x1, x2, y, text, color=INK) -> None:
        svg.text((x1 + x2) / 2, y, text, 22, color, True, "middle")

    # Inner loop: plan, then act on the environment and read what comes back, step after step.
    svg.line([(XA + MW, Y1M), (XB - 2, Y1M)], INK, "ink", 2.0)
    label(XA + MW, XB, Y1M - 12, t["next"])
    svg.line([(XB + MW, Y1M - 24), (XR - 2, Y1M - 24)], INK, "ink", 2.0)
    label(XB + MW, XR, Y1M - 36, t["call"])
    svg.line([(XR, Y1M + 24), (XB + MW + 2, Y1M + 24)], INK, "ink", 2.0)
    label(XB + MW, XR, Y1M + 54, t["obs"])

    # Outer loop: the draft goes to the critic; PASS to the result, REVISE writes a lesson the planner reads next.
    cx, ax = XB + MW / 2, XA + MW / 2
    svg.line([(cx, Y1 + MH), (cx, Y2 - 2)], INK, "ink", 2.0)
    svg.text(cx - 14, GAP_Y + 8, t["draft"], 22, INK, True, "end")
    svg.line([(XB + MW, Y2M), (XR - 2, Y2M)], pass_ink, "pass", 2.0)
    label(XB + MW, XR, Y2M - 12, "PASS", pass_ink)
    svg.line([(XB, Y2M), (XA + MW + 2, Y2M)], ROLE["revise"], "revise", 2.0, "8 6")
    lines(svg, (XA + MW + XB) / 2, Y2M - 44, t["revise"], 22, _ink(ROLE["revise"], "#FFFFFF"), True)
    label(XA + MW, XB, Y2M + 30, t["lesson"])
    svg.line([(ax, Y2), (ax, Y1 + MH + 2)], INK, "ink", 2.0)
    svg.text(ax + 14, GAP_Y + 8, t["recall"], 22, INK, True)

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
