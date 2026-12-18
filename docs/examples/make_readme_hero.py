#!/usr/bin/env python3
"""Draw the README top figure: an icon-first research workflow figure in the style of CS papers.

This is the skill's Mode 2 hybrid method in small: one large generated icon per module (the skill's bundled
set, skills/technical-visual-explainer/assets/icons/agent-workflow/), a short label, a concrete example going in
and coming out, and the thing that flows drawn on each arrow. Every word, arrow and branch is vector SVG, so the
text stays editable and sharp. The workflow is a generic retrieval-augmented answer-checking example with no
empirical results.

Text sizes are fixed so that the smallest text still prints at 6 pt when the figure is printed 7 in wide.
Pure Python standard library.

usage: python docs/examples/make_readme_hero.py {en,zh-TW} OUT.svg
"""
from __future__ import annotations

import base64
import html
import sys
from pathlib import Path

ICON_DIR = Path(__file__).resolve().parents[2] / "skills" / "technical-visual-explainer" / "assets" / "icons" / "agent-workflow"

W, H = 1620, 500
M = 16
FONT = "'Segoe UI', 'Microsoft JhengHei', 'Noto Sans', Arial, sans-serif"
INK = "#1C1C1C"
ROLE = {"tool": "#B37FC2", "model": "#DE7409", "check": "#11A86A",
        "revise": "#981B0E", "human": "#7A3190"}

TEXT = {
    "en": {
        "ask": ["Does coffee", "raise blood", "pressure?"],
        "p1": "Retrieve", "d1": ["search papers", "and data"],
        "p2": "LLM drafts", "d2": ["writes an answer", "from the passages"],
        "p3": "Check", "d3": ["is every claim", "in a passage?"],
        "p4": "Answer", "reply": ["A little, for", "a few hours", "[1] [2]"],
        "e12": ["5 best", "passages"], "e23": ["draft with", "citations"],
        "revise": "REVISE: search again, wider",
        "wait": ["WAIT: unsure?", "a person", "decides"],
    },
    "zh-TW": {
        "ask": ["咖啡會讓", "血壓升高嗎？"],
        "p1": "檢索", "d1": ["搜尋論文", "與資料"],
        "p2": "LLM 草擬", "d2": ["根據原文", "寫出答案"],
        "p3": "查核", "d3": ["每個主張", "都有原文支持？"],
        "p4": "答案", "reply": ["會，但只升高", "幾個小時", "[1] [2]"],
        "e12": ["最相關的", "5 段原文"], "e23": ["附出處的", "草稿"],
        "revise": "REVISE：擴大範圍再搜尋",
        "wait": ["WAIT：沒把握？", "由人決定"],
    },
}


def _lum(c: str) -> float:
    def ch(v: int) -> float:
        s = v / 255
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def _mix(c: str, other: str, t: float) -> str:
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(other[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def _contrast(a: str, b: str) -> float:
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _ink(color: str, ground: str) -> str:
    """The role color, darkened until it reads at 4.5:1 on its ground."""
    t = 0.0
    out = color
    while _contrast(out, ground) < 4.5 and t < 1:
        t += 0.05
        out = _mix(color, "#000000", t)
    return out


def _tint(color: str) -> str:
    return _mix(color, "#FFFFFF", 0.92)


class Svg:
    def __init__(self) -> None:
        self.out: list[str] = []

    def add(self, s: str) -> None:
        self.out.append(s)

    def rect(self, x, y, w, h, fill, stroke=None, sw=2.0, rx=14, dash=None, node=False) -> None:
        extra = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        extra += f' stroke-dasharray="{dash}"' if dash else ""
        extra += ' data-node-box="true"' if node else ""
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx}" fill="{fill}"{extra}/>')

    def text(self, x, y, s, size=22, color=INK, bold=False, anchor="start") -> None:
        weight = ' font-weight="700"' if bold else ""
        self.add(f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{color}"{weight} '
                 f'text-anchor="{anchor}">{html.escape(s)}</text>')

    def icon(self, name, x, y, size) -> None:
        data = base64.b64encode((ICON_DIR / f"{name}.png").read_bytes()).decode("ascii")
        self.add(f'<image x="{x:g}" y="{y:g}" width="{size}" height="{size}" '
                 f'href="data:image/png;base64,{data}" xlink:href="data:image/png;base64,{data}"/>')

    def line(self, pts, color, marker, sw=3.0, dash=None) -> None:
        d = " ".join(f"{'M' if i == 0 else 'L'} {x:g} {y:g}" for i, (x, y) in enumerate(pts))
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        end = f' marker-end="url(#{marker})"' if marker else ""
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{extra}{end}/>')

    def pill(self, cx, cy, s, color, icon=None, size=22) -> None:
        w = _w(s, size, True) + 32 + (46 if icon else 0)
        self.rect(cx - w / 2, cy - 20, w, 40, "#FFFFFF", color, 2.2, rx=20)
        tx = cx - w / 2 + 16
        if icon:
            self.icon(icon, tx - 4, cy - 19, 38)
            tx += 46
        self.text(tx, cy + 8, s, size, color, True)


def _w(s: str, size: float, bold: bool = False) -> float:
    em = sum(0.95 if ord(ch) > 0x2E80 else 0.34 if ch in " .,:;!|'iIljtf" else 0.82 if ch in "MW"
             else 0.68 if ch.isupper() else 0.55 for ch in s)
    return em * size * (1.07 if bold else 1.0)


def panel(svg: Svg, x, y, w, h, role, number, title) -> str:
    color = ROLE[role]
    ground = _tint(color)
    svg.add("<g>")
    svg.rect(x, y, w, h, ground, color, 3.0, rx=24, node=True)
    svg.add(f'<circle cx="{x + 34:g}" cy="{y + 36:g}" r="20" fill="{color}"/>')
    svg.text(x + 34, y + 44, str(number), 22, "#FFFFFF", True, "middle")
    svg.text(x + 64, y + 45, title, 26, _ink(color, ground), True)
    return color


def lines(svg: Svg, cx, y, parts, size=22, color=INK, bold=False) -> None:
    for i, part in enumerate(parts):
        svg.text(cx, y + i * 28, part, size, color, bold, "middle")


def bubble(svg: Svg, x, y, w, parts, tail_x) -> None:
    """A speech bubble with its tail pointing up at tail_x."""
    h = 18 + 28 * len(parts)
    edge = "#8A939E"
    svg.rect(x, y, w, h, "#FFFFFF", edge, 2.0, rx=16)
    svg.add(f'<path d="M {tail_x - 12:g} {y + 1:g} L {tail_x:g} {y - 14:g} L {tail_x + 12:g} {y + 1:g}" '
            f'fill="#FFFFFF" stroke="{edge}" stroke-width="2" stroke-linejoin="round"/>')
    svg.add(f'<rect x="{tail_x - 11:g}" y="{y:g}" width="22" height="3" fill="#FFFFFF"/>')
    lines(svg, x + w / 2, y + 36, parts)


def build(lang: str) -> str:
    t = TEXT[lang]
    svg = Svg()
    markers = {"ink": INK, "pass": ROLE["check"], "revise": ROLE["revise"], "human": ROLE["human"]}
    svg.add(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    svg.add(f"<style>text {{ font-family: {FONT}; }}</style>")
    svg.add("<defs>" + "".join(
        f'<marker id="{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
        f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{c}"/></marker>' for k, c in markers.items()) + "</defs>")
    svg.rect(0, 0, W, H, "#FFFFFF", rx=0)

    y0, ph = 24, 310
    mid = y0 + 155
    xin, win = M, 200
    xs, ws = [276, 666, 1056, 1376], [240, 240, 240, 228]

    # The question going in, as a concrete example.
    svg.icon("user-question", xin + win / 2 - 62, y0 + 4, 124)
    bubble(svg, xin, y0 + 150, win, t["ask"], xin + win / 2)
    svg.line([(xin + win + 6, mid), (xs[0] - 2, mid)], INK, "ink", 3.0)

    # 1-3: one large icon and one short line per module.
    for i, (role, icon) in enumerate((("tool", "agent-retriever"), ("model", "agent-writer"), ("check", "agent-checker"))):
        panel(svg, xs[i], y0, ws[i], ph, role, i + 1, t[f"p{i + 1}"])
        svg.icon(icon, xs[i] + ws[i] / 2 - 70, y0 + 64, 140)
        lines(svg, xs[i] + ws[i] / 2, y0 + 238, t[f"d{i + 1}"])
        svg.add("</g>")

    # 4: the answer coming out, with its citations.
    panel(svg, xs[3], y0, ws[3], ph, "check", 4, t["p4"])
    svg.icon("answer-report", xs[3] + ws[3] / 2 - 56, y0 + 60, 112)
    bubble(svg, xs[3] + 12, y0 + 192, ws[3] - 24, t["reply"], xs[3] + ws[3] / 2)
    svg.add("</g>")

    # What flows between modules, drawn on the arrow.
    for i, (icon, label) in enumerate((("documents", t["e12"]), ("citation-link", t["e23"]))):
        x1, x2 = xs[i] + ws[i], xs[i + 1]
        cx = (x1 + x2) / 2
        svg.icon(icon, cx - 40, mid - 88, 80)
        svg.line([(x1, mid), (x2 - 2, mid)], INK, "ink", 3.0)
        lines(svg, cx, mid + 32, label, 22, INK, True)
    svg.line([(xs[2] + ws[2], mid), (xs[3] - 2, mid)], ROLE["check"], "pass", 3.0)
    svg.text((xs[2] + ws[2] + xs[3]) / 2, mid - 14, "PASS", 22, _ink(ROLE["check"], "#FFFFFF"), True, "middle")

    # REVISE back to retrieval; HUMAN to a person who decides.
    bottom = y0 + ph
    loop_y, rx, hx = bottom + 56, xs[2] + 90, xs[2] + 200
    svg.line([(rx, bottom), (rx, loop_y), (xs[0] + ws[0] / 2, loop_y), (xs[0] + ws[0] / 2, bottom + 2)],
             ROLE["revise"], "revise", 3.0, "10 6")
    svg.pill((xs[0] + ws[0] / 2 + rx) / 2, loop_y, t["revise"], ROLE["revise"], "retry-search")

    hb_x, hb_y, hb_h = 1316, bottom + 30, 112
    svg.add("<g>")
    ground = _tint(ROLE["human"])
    svg.rect(hb_x, hb_y, W - M - hb_x, hb_h, ground, ROLE["human"], 2.4, dash="10 7", node=True)
    svg.icon("human-reviewer", hb_x + 12, hb_y + 18, 76)
    first = hb_y + hb_h / 2 + 8 - 14 * (len(t["wait"]) - 1)
    for i, part in enumerate(t["wait"]):
        svg.text(hb_x + 98, first + i * 28, part, 22, _ink(ROLE["human"], ground), i == 0)
    svg.add("</g>")
    svg.line([(hx, bottom), (hx, hb_y + hb_h / 2), (hb_x - 2, hb_y + hb_h / 2)], ROLE["human"], "human", 3.0, "3 6")
    svg.text(hx - 10, bottom + 40, "HUMAN", 22, _ink(ROLE["human"], "#FFFFFF"), True, "end")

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
