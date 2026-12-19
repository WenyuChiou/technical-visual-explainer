#!/usr/bin/env python3
"""Deterministic Mode 2 vector flowchart builder (SVG + editable .drawio).

Builds workflow diagrams from a compact JSON specification, enforces loop and
branch semantics via check_graph.py before writing output, and exports a
standalone vector SVG and an editable .drawio file drawn from the same layout.

Text sets the layout. Every label is drawn at a size that stays at least 6 pt
when the figure is printed at the target width (7 in unless the spec sets
``print_width_in``); long labels wrap instead of shrinking, and a workflow with
too many steps for one print-safe row is refused rather than squeezed. Each role
gets one filled icon and one color from a palette that passes
scripts/check_palette.py (``"palette": "nippon"`` selects the muted hydrology
house palette, which needs its category words). Pure Python stdlib; original
MIT authoring.
"""
from __future__ import annotations

import argparse
import base64
import copy
import html
import importlib.util
import json
import math
import re
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

FONT_STACK = "'Segoe UI', 'Microsoft JhengHei', 'Noto Sans', Arial, sans-serif"
MONO_STACK = "'Consolas', 'Cascadia Mono', monospace"
DRAWIO_FONT = "Segoe UI"
DRAWIO_MONO = "Consolas"

HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")

# Type scale in canvas px. FS is the smallest text in the figure; the canvas width is
# capped so FS still prints at MIN_PRINT_PT (with a little headroom) at the target width.
FS = 20
FS_NODE = 23
FS_TITLE = 30
LINE = 1.25
PAD = 14
PUNCT_OVERHANG = 10  # a merged trailing "?" may use this much of PAD
ICON = 44
MARGIN = 24
SLANT = 28
COL_GAP_MIN = 44
HUMAN_BAND = 64
GROUND_PAD = 16
CARD_W = 236
CARD_W_PLAIN = 220
CHECK_W = 250
WAIT_W = 440
REVISE_W = 300
MIN_COLUMN_W = 150
MIN_STAGE_W = 130
MIN_PRINT_PT = 6.0
PRINT_HEADROOM = 1.03
DEFAULT_PRINT_WIDTH_IN = 7.0
EDGE_W = 2.6

INK = "#1C1C1C"
SUB_INK = "#3E4852"
PARAM_INK = "#4F5B66"
WHITE = "#FFFFFF"
GROUND = "#F8F7F3"
GROUND_BORDER = "#E3DFD3"

# "distinct" passes scripts/check_palette.py for all seven role colors (check shares the
# output color; its hexagon shape tells them apart). "nippon" is the muted hydrology
# house palette from references/visual-grammar.md and relies on the category tags.
ROLE_PALETTES: dict[str, dict[str, str]] = {
    "distinct": {
        "input": "#6B6C64",
        "work": "#2B6FD1",
        "tool": "#B37FC2",
        "model": "#DE7409",
        "check": "#11A86A",
        "output": "#11A86A",
        "revise": "#981B0E",
        "human": "#7A3190",
        "neutral": "#6B6C64",
    },
    "nippon": {
        "input": "#566C73",
        "work": "#897D55",
        "tool": "#4B6574",
        "model": "#707C74",
        "check": "#3F624D",
        "output": "#3F624D",
        "revise": "#B5653B",
        "human": "#566C73",
        "neutral": "#4F5B66",
    },
}

ROLE_TAGS = {
    "input": "INPUT",
    "work": "SETUP",
    "tool": "TOOL",
    "model": "MODEL",
    "check": "CHECK",
    "output": "OUTPUT",
    "revise": "REVISE",
    "human": "WAIT",
    "neutral": "STAGE",
}

ROLE_ICONS = {
    "input": "database",
    "work": "sliders",
    "tool": "search",
    "model": "matrix",
    "check": "shield",
    "output": "document",
    "revise": "revise",
    "human": "human",
    "neutral": "document",
}

EDGE_DASH = {"solid": None, "param": "8 5", "pass": None, "revise": "9 6", "human": "3 5"}
LEGEND_TEXT = {
    "solid": "Primary flow",
    "param": "Parameter transfer",
    "pass": "PASS to accepted output",
    "revise": "REVISE loop",
    "human": "HUMAN wait",
}


def _safe_hex(value: Any, fallback: str) -> str:
    if isinstance(value, str) and HEX_COLOR_RE.match(value.strip()):
        return value.strip()
    return fallback


def _esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def _rgb(color: str) -> tuple[int, int, int]:
    c = color.lstrip("#")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def _mix(color: str, other: str, share_other: float) -> str:
    a, b = _rgb(color), _rgb(other)
    mixed = (round(x * (1.0 - share_other) + y * share_other) for x, y in zip(a, b))
    return "#" + "".join(f"{max(0, min(255, v)):02X}" for v in mixed)


def _luminance(color: str) -> float:
    def lin(v: int) -> float:
        c = v / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (lin(v) for v in _rgb(color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast(a: str, b: str) -> float:
    hi, lo = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def _readable(color: str, background: str, target: float = 4.5) -> str:
    """Darken a role color until text in it reaches the contrast target on the background."""
    out = color
    step = 0
    while _contrast(out, background) < target and step < 20:
        step += 1
        out = _mix(color, "#000000", step * 0.05)
    return out


def _char_em(ch: str, mono: bool) -> float:
    # At least as wide as audit_paper_figure.py's estimate, so a label that fits here
    # also fits its node box there.
    if ord(ch) >= 0x2E80:
        return 0.95
    if mono:
        return 0.60
    if ch in " .,:;!|'`\"iIljtf":
        return 0.34
    if ch in "MW@#%&":
        return 0.82
    if "A" <= ch <= "Z":
        return 0.66
    return 0.56


def _text_w(text: str, size: float, bold: bool = False, mono: bool = False) -> float:
    return sum(_char_em(ch, mono) for ch in text) * size * (1.07 if bold else 1.0)


def _split_long(word: str, size: float, max_w: float, bold: bool, mono: bool) -> list[str]:
    if _text_w(word, size, bold, mono) <= max_w:
        return [word]
    pieces: list[str] = []
    cur = ""
    for ch in word:
        if cur and _text_w(cur + ch, size, bold, mono) > max_w:
            pieces.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        pieces.append(cur)
    if (len(pieces) > 1 and len(pieces[-1]) <= 2 and not any(ch.isalnum() for ch in pieces[-1])
            and _text_w(pieces[-2] + pieces[-1], size, bold, mono) <= max_w + PUNCT_OVERHANG):
        # Keep trailing punctuation ("?", ").") with its word; it may reach into the box padding, not past it.
        tail = pieces.pop()
        pieces[-1] += tail
    return pieces


def _wrap(text: Any, size: float, max_w: float, bold: bool = False, mono: bool = False) -> list[str]:
    """Greedy word wrap that never drops text; over-long words break between characters."""
    words = str(text).split()
    lines: list[str] = []
    cur = ""
    for word in words:
        for piece in _split_long(word, size, max_w, bold, mono):
            cand = f"{cur} {piece}" if cur else piece
            if _text_w(cand, size, bold, mono) <= max_w:
                cur = cand
            else:
                if cur:
                    lines.append(cur)
                cur = piece
    if cur:
        lines.append(cur)
    # A separator dot left at a line end reads as a stray mark; the line break already separates.
    return [ln[:-2] if ln.endswith(" ·") and idx < len(lines) - 1 else ln for idx, ln in enumerate(lines)]


def _block_h(n_lines: int, size: float) -> float:
    return 0.0 if n_lines <= 0 else size * (1.2 + (n_lines - 1) * LINE)


def _load_check_graph():
    """Import sibling check_graph.py without assuming repo layout or sys.path."""
    try:
        import check_graph  # type: ignore
        return check_graph
    except ImportError:
        helper = Path(__file__).resolve().with_name("check_graph.py")
        spec = importlib.util.spec_from_file_location("check_graph", helper)
        if spec is None or spec.loader is None:
            raise RuntimeError(f"Unable to load sibling check_graph.py from {helper}")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod


def validate_workflow_spec(spec: dict[str, Any]) -> None:
    """Validate structural topology via check_graph.audit and reject ambiguous check/loop specs."""
    if not isinstance(spec, dict) or not spec.get("nodes"):
        raise ValueError("Workflow specification must contain a non-empty 'nodes' list")

    nodes = spec.get("nodes", [])
    edges = spec.get("edges", [])
    loops = spec.get("loops") or []

    cg = _load_check_graph()
    findings = cg.audit(spec)
    if findings:
        raise ValueError("Graph topology check failed: " + "; ".join(findings))

    has_check_constructs = (
        any(n.get("role") == "check" for n in nodes)
        or any(n.get("role") == "revise" for n in nodes)
        or any(e.get("outcome") in {"PASS", "REVISE", "HUMAN"} for e in edges)
    )
    if has_check_constructs and not loops:
        raise ValueError(
            "Specification declares check/revise roles or PASS/REVISE/HUMAN outcomes without an explicit 'loops' entry"
        )

    stages = spec.get("overview_stages") or []
    if stages:
        nums = [str(s.get("num", idx + 1)) for idx, s in enumerate(stages)]
        if len(set(nums)) != len(nums):
            raise ValueError("overview_stages stage numbers must be unique")
        if sum(1 for s in stages if s.get("active")) > 1:
            raise ValueError("overview_stages can highlight at most one active stage")

    palette = spec.get("palette", "distinct")
    if not isinstance(palette, str) or palette not in ROLE_PALETTES:
        raise ValueError(f"Unknown palette {palette!r}; expected one of {sorted(ROLE_PALETTES)}")
    _max_canvas_width(spec)


def _max_canvas_width(spec: dict[str, Any]) -> int:
    """Widest canvas whose smallest text still prints at MIN_PRINT_PT at the target width."""
    try:
        width_in = float(spec.get("print_width_in", DEFAULT_PRINT_WIDTH_IN))
    except (TypeError, ValueError):
        raise ValueError("print_width_in must be a number of inches") from None
    if not (math.isfinite(width_in) and width_in > 0):
        raise ValueError("print_width_in must be a positive, finite number of inches")
    return int(FS * width_in * 72.0 / (MIN_PRINT_PT * PRINT_HEADROOM))


def demo_workflow_spec() -> dict[str, Any]:
    """Return a clean coupled Hydro-ABM verification workflow fixture for Mode 2."""
    return {
        "title": "Coupled Hydro-ABM Experiment & Verification Workflow",
        "subtitle": "Mode 2 vector hybrid diagram: role colors and icons, domain primitives, explicit branches",
        "status_note": "Example architecture generated by flowchart_kit.py (--preset hydro-abm, no empirical claims)",
        "nodes": [
            {
                "id": "forcing_data",
                "role": "input",
                "tag": "LOCAL · OBSERVED",
                "label": "Observed Forcing & Basin Data",
                "subtitle": "Daily met & streamflow",
                "icon": "database",
                "primitive": {
                    "kind": "hydrograph",
                    "header": "P_t, ET_t, Q_obs (mm/d)",
                    "footer": "1981–2020 · Clean QC",
                },
            },
            {
                "id": "param_split",
                "role": "work",
                "tag": "SETUP · CALIBRATION",
                "label": "Split & Parameter Setup",
                "subtitle": "Leakage-safe window & bounds",
                "icon": "sliders",
                "primitive": {
                    "kind": "split_bar",
                    "header": "Chronological Split",
                    "left_label": "Train 1981–2008",
                    "right_label": "Val 09–20",
                    "cards": [
                        {"title": "MODEL · θ_h", "body": "S_max, k_q", "note": "Soil & routing", "color": "#DE7409"},
                        {"title": "AGENT · α_b", "body": "w_risk, η_ad", "note": "Behavior rule", "color": "#7A3190"},
                    ],
                },
            },
            {
                "id": "coupled_sim",
                "role": "model",
                "tag": "SIMULATED · COUPLED",
                "label": "Coupled Hydro-ABM Simulation",
                "subtitle": "",
                "icon": "coupled",
                "primitive": {
                    "kind": "coupling_matrix",
                    "header": "Physical–Human Coupling",
                    "cells": ["H → H", "H → A", "A → H", "A → A"],
                    "notes": ["H: basin hydrology", "A: agent diversion", "Δt = 1 day · N=20"],
                    "formula": "Q_t = f(P_t, ET_t, a_t; θ_h, α_b)",
                },
            },
            {
                "id": "verify_gate",
                "role": "check",
                "label": "Verification Gate?",
                "subtitle": "Split · NSE · Hash",
                "icon": "shield",
            },
            {
                "id": "verified_pkg",
                "role": "output",
                "tag": "ACCEPTED OUTPUT",
                "label": "Verified Figure & Claim Package",
                "subtitle": "Reproducible manuscript assets",
                "icon": "document",
                "primitive": {
                    "kind": "chips",
                    "items": ["Type 42 PDF + 300-DPI PNG", "claims.yml + figures.yml"],
                },
            },
            {
                "id": "human_decision",
                "role": "human",
                "tag": "WAIT · TERMINAL HUMAN GATE",
                "label": "WAIT: Researcher Decision",
                "subtitle": "Confirm scope before continuing",
                "icon": "human",
            },
        ],
        "edges": [
            {"source": "forcing_data", "target": "param_split", "label": "series", "style": "solid"},
            {"source": "param_split", "target": "coupled_sim", "label": "θ, α", "style": "param"},
            {"source": "coupled_sim", "target": "verify_gate", "label": "runs", "style": "solid"},
            {"source": "verify_gate", "target": "verified_pkg", "outcome": "PASS", "label": "PASS", "style": "pass"},
            {
                "source": "verify_gate",
                "target": "param_split",
                "outcome": "REVISE",
                "label": "REVISE · Recalibrate or fix split",
                "style": "revise",
            },
            {"source": "verify_gate", "target": "human_decision", "outcome": "HUMAN", "label": "HUMAN", "style": "human"},
        ],
        "loops": [
            {
                "check": "verify_gate",
                "work": "param_split",
                "output": "verified_pkg",
                "human": "human_decision",
            }
        ],
    }


def original_literature_spec() -> dict[str, Any]:
    """Return the upgraded Stage 1: Literature example from README progressive views."""
    return {
        "title": "Stage 1: Literature Review & Evidence Loop",
        "subtitle": "Progressive zoom from the 7-stage overview into search, cross-study synthesis, and explicit checks",
        "status_note": "Proposed Stage 1 research loop for an agent harness (no empirical counts)",
        "overview_stages": [
            {"num": 1, "label": "Literature", "active": True},
            {"num": 2, "label": "Topic debate", "active": False},
            {"num": 3, "label": "Plan & execute", "active": False},
            {"num": 4, "label": "Validate results", "active": False},
            {"num": 5, "label": "Visualize & write", "active": False},
            {"num": 6, "label": "Review & revise", "active": False},
            {"num": 7, "label": "Paper & records", "active": False},
        ],
        "nodes": [
            {
                "id": "research_topic",
                "role": "input",
                "tag": "LOCAL · INPUT",
                "label": "Research topic",
                "subtitle": "Core question & gap",
                "icon": "document",
                "primitive": {
                    "kind": "chips",
                    "items": ["Domain boundary", "Key variables"],
                },
            },
            {
                "id": "plan_search",
                "role": "work",
                "tag": "PLAN · CRITERIA",
                "label": "Plan search",
                "subtitle": "Query & screening rules",
                "icon": "sliders",
                "primitive": {
                    "kind": "chips",
                    "items": ["Query strings & API", "Include / exclude rule"],
                },
            },
            {
                "id": "search_read",
                "role": "tool",
                "tag": "TOOL · RETRIEVAL",
                "label": "Search & read",
                "subtitle": "Index query & full-text pass",
                "icon": "search",
                "primitive": {
                    "kind": "funnel",
                    "header": "Screening funnel (example)",
                    "bars": [
                        {"label": "Hits", "frac": 0.92, "color": "#B37FC2"},
                        {"label": "Screened", "frac": 0.56, "color": "#B37FC2"},
                        {"label": "Selected", "frac": 0.30, "color": "#11A86A"},
                    ],
                },
            },
            {
                "id": "compare_studies",
                "role": "model",
                "tag": "SYNTHESIS · MATRIX",
                "label": "Compare studies",
                "subtitle": "Cross-paper support check",
                "icon": "matrix",
                "primitive": {
                    "kind": "evidence_matrix",
                    "header": "Claim × Study Support",
                    "rows": ["C1", "C2", "C3"],
                    "cols": ["S1", "S2", "S3"],
                    "grid": [
                        ["#11A86A", "#11A86A", "#D9DDE0"],
                        ["#11A86A", "#9ED9BC", "#11A86A"],
                        ["#D9DDE0", "#981B0E", "#9ED9BC"],
                    ],
                },
            },
            {
                "id": "claims_check",
                "role": "check",
                "label": "Claims supported?",
                "subtitle": "Traceability gate",
                "icon": "shield",
            },
            {
                "id": "evidence_notes",
                "role": "output",
                "tag": "ACCEPTED",
                "label": "Evidence notes",
                "subtitle": "Verified synthesis",
                "icon": "document",
                "primitive": {
                    "kind": "chips",
                    "items": ["Cited claims list", "Open gaps matrix"],
                },
            },
            {
                "id": "refine_search",
                "role": "revise",
                "label": "Refine search",
                "subtitle": "Narrow query or relax terms",
                "icon": "revise",
            },
            {
                "id": "human_wait",
                "role": "human",
                "tag": "WAIT · HUMAN GATE",
                "label": "WAIT: Researcher",
                "subtitle": "Unclear evidence · decide scope",
                "icon": "human",
            },
        ],
        "edges": [
            {"source": "research_topic", "target": "plan_search", "style": "solid"},
            {"source": "plan_search", "target": "search_read", "style": "param"},
            {"source": "search_read", "target": "compare_studies", "style": "solid"},
            {"source": "compare_studies", "target": "claims_check", "style": "solid"},
            {"source": "claims_check", "target": "evidence_notes", "outcome": "PASS", "label": "PASS", "style": "pass"},
            {"source": "claims_check", "target": "refine_search", "outcome": "REVISE", "label": "REVISE", "style": "revise"},
            {"source": "refine_search", "target": "plan_search", "style": "revise"},
            {"source": "claims_check", "target": "human_wait", "outcome": "HUMAN", "label": "HUMAN", "style": "human"},
        ],
        "loops": [
            {
                "check": "claims_check",
                "work": "plan_search",
                "output": "evidence_notes",
                "human": "human_wait",
            }
        ],
    }


def get_preset_spec(name: str) -> dict[str, Any]:
    """Return a built-in demonstration specification by preset name."""
    presets = {
        "hydro-abm": demo_workflow_spec,
        "literature": original_literature_spec,
    }
    if name not in presets:
        raise ValueError(f"Unknown preset {name!r}; expected one of {sorted(presets)}")
    return presets[name]()



def _svg_icon(icon_name: str, stroke: str = "#FFFFFF", bg_fill: str = "#897D55") -> str:
    sc = _esc(stroke)
    bg = _esc(bg_fill)
    if icon_name == "database":
        return (
            f'<g stroke="{sc}" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round">'
            '<ellipse cx="8" cy="3.5" rx="5.5" ry="2.2"/>'
            '<path d="M2.5 3.5 v8.5 c0 1.2 2.5 2.2 5.5 2.2 s5.5 -1 5.5 -2.2 v-8.5"/>'
            '<path d="M2.5 7.8 c0 1.2 2.5 2.2 5.5 2.2 s5.5 -1 5.5 -2.2"/>'
            "</g>"
        )
    if icon_name == "sliders":
        return (
            f'<g stroke="{sc}" stroke-width="1.5" fill="none" stroke-linecap="round">'
            f'<line x1="2" y1="4" x2="14" y2="4"/><circle cx="6" cy="4" r="1.8" fill="{bg}"/>'
            f'<line x1="2" y1="8.5" x2="14" y2="8.5"/><circle cx="11" cy="8.5" r="1.8" fill="{bg}"/>'
            f'<line x1="2" y1="13" x2="14" y2="13"/><circle cx="5" cy="13" r="1.8" fill="{bg}"/>'
            "</g>"
        )
    if icon_name == "search":
        return (
            f'<g stroke="{sc}" stroke-width="1.6" fill="none" stroke-linecap="round">'
            '<circle cx="6.8" cy="6.8" r="4.3"/>'
            '<line x1="10" y1="10" x2="14" y2="14"/>'
            "</g>"
        )
    if icon_name == "matrix":
        return (
            f'<g stroke="{sc}" stroke-width="1.5" fill="none">'
            '<rect x="2" y="2" width="5" height="5" rx="1"/>'
            '<rect x="9" y="2" width="5" height="5" rx="1"/>'
            '<rect x="2" y="9" width="5" height="5" rx="1"/>'
            '<rect x="9" y="9" width="5" height="5" rx="1"/>'
            "</g>"
        )
    if icon_name == "revise":
        return (
            f'<g stroke="{sc}" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M12.5 5 A5 5 0 1 0 11 12"/>'
            '<polyline points="9.5,5 12.8,5 12.8,2"/>'
            "</g>"
        )
    if icon_name == "coupled":
        return (
            f'<g stroke="{sc}" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round">'
            '<rect x="1.5" y="2" width="5.5" height="5.5" rx="1.2"/>'
            '<rect x="9" y="8.5" width="5.5" height="5.5" rx="1.2"/>'
            '<path d="M8.5 4.5 H12 V7"/><path d="M7.5 11.5 H4 V9"/>'
            "</g>"
        )
    if icon_name == "shield":
        return (
            f'<g stroke="{sc}" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M8 1.5 L13.5 3.6 V7.8 C13.5 11.2 11 13.7 8 14.8 C5 13.7 2.5 11.2 2.5 7.8 V3.6 Z"/>'
            '<polyline points="5.3,8 7.2,9.8 11,6"/>'
            "</g>"
        )
    if icon_name == "human":
        return (
            f'<g stroke="{sc}" stroke-width="1.6" fill="none" stroke-linecap="round">'
            '<circle cx="8" cy="5.5" r="3"/>'
            '<path d="M2.5 14 c0.5 -2.8 2.8 -4.2 5.5 -4.2 s5 1.4 5.5 4.2"/>'
            "</g>"
        )
    return (
        f'<g stroke="{sc}" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round">'
        '<rect x="2.5" y="1.5" width="11" height="13" rx="1.5"/>'
        '<polyline points="5.2,8.2 7.2,10.2 10.8,6.2"/>'
        "</g>"
    )


# --------------------------------------------------------------------------- drawing ops
# Layout produces a small list of drawing operations per node, in node-local px. The SVG
# and .drawio renderers both read the same operations, so the two outputs match.


def _rect(x: float, y: float, w: float, h: float, fill: str, stroke: str | None = None,
          sw: float = 1.0, rx: float = 6.0, dash: str | None = None) -> dict[str, Any]:
    return {"type": "rect", "x": x, "y": y, "w": w, "h": h, "fill": fill, "stroke": stroke, "sw": sw, "rx": rx, "dash": dash}


def _text(x: float, y: float, w: float, text: Any, size: float = FS, bold: bool = False, mono: bool = False,
          color: str = INK, anchor: str = "start") -> tuple[dict[str, Any], float]:
    lines = _wrap(text, size, w, bold, mono)
    # "text" keeps the unwrapped words so the .drawio label stays editable; draw.io re-wraps it in the same box.
    op = {"type": "text", "x": x, "y": y, "w": w, "lines": lines, "text": " ".join(str(text).split()), "size": size,
          "bold": bold, "mono": mono, "color": color, "anchor": anchor}
    return op, _block_h(len(lines), size)


def _poly(pts: list[tuple[float, float]], stroke: str, sw: float = 1.5, dash: str | None = None) -> dict[str, Any]:
    return {"type": "poly", "pts": [(float(a), float(b)) for a, b in pts], "stroke": stroke, "sw": sw, "dash": dash}


def _dot(cx: float, cy: float, r: float, fill: str) -> dict[str, Any]:
    return {"type": "dot", "cx": cx, "cy": cy, "r": r, "fill": fill}


def _icon_op(x: float, y: float, size: float, name: str, color: str, bg: str) -> dict[str, Any]:
    return {"type": "icon", "x": x, "y": y, "size": size, "name": name, "color": color, "bg": bg}


def _shift(ops: list[dict[str, Any]], dx: float, dy: float) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for op in ops:
        o = copy.deepcopy(op)
        if o["type"] == "poly":
            o["pts"] = [(a + dx, b + dy) for a, b in o["pts"]]
        elif o["type"] == "dot":
            o["cx"] += dx
            o["cy"] += dy
        else:
            o["x"] += dx
            o["y"] += dy
        out.append(o)
    return out


HYDROGRAPH_SHAPE = [
    (0.0, 0.90), (0.10, 0.84), (0.20, 0.58), (0.28, 0.08), (0.37, 0.60), (0.48, 0.80),
    (0.60, 0.74), (0.70, 0.30), (0.80, 0.70), (0.90, 0.84), (1.0, 0.86),
]


def _primitive(prim: dict[str, Any], accent: str, w: float) -> tuple[list[dict[str, Any]], float]:
    """Draw one semantic primitive at the local origin, w px wide; return (ops, height)."""
    kind = prim.get("kind", "")
    ink = _readable(accent, WHITE)
    ops: list[dict[str, Any]] = []

    def header(y0: float, text: Any) -> float:
        if not text:
            return y0
        op, h = _text(0, y0, w, text, bold=True)
        ops.append(op)
        return y0 + h + 8

    if kind == "hydrograph":
        hdr, h = _text(10, 10, w - 20, prim.get("header", ""), mono=True, bold=True, color=ink)
        y = 10 + h + 8
        plot_h = 72.0
        x0, x1 = 14.0, w - 14.0
        axis = _poly([(x0, y), (x0, y + plot_h), (x1, y + plot_h)], INK, 1.4)
        pts = [(x0 + 6 + fx * (x1 - x0 - 10), y + 4 + fy * (plot_h - 10)) for fx, fy in HYDROGRAPH_SHAPE]
        trace = _poly(pts, INK, 2.0)
        dots = [_dot(pts[3][0], pts[3][1], 4.5, accent), _dot(pts[7][0], pts[7][1], 4.5, accent)]
        y += plot_h + 8
        ftr, h = _text(10, y, w - 20, prim.get("footer", ""), color=SUB_INK)
        y += h + 10
        return [_rect(0, 0, w, y, WHITE, "#C5CCD2", 1.2, 8), hdr, axis, trace, *dots, ftr], y

    if kind == "split_bar":
        y = header(0.0, prim.get("header", ""))
        frac = min(0.9, max(0.1, float(prim.get("split", 0.65))))
        right_col = "#8C949C"
        lw = round(w * frac)
        ops += [_rect(0, y, lw - 2, 16, accent, rx=3), _rect(lw + 2, y, w - lw - 2, 16, right_col, rx=3)]
        y += 16 + 8
        for col, label in ((accent, prim.get("left_label", "")), (right_col, prim.get("right_label", ""))):
            if not label:
                continue
            op, h = _text(26, y, w - 26, label)
            ops += [_rect(0, y + 3, 16, 16, col, rx=3), op]
            y += max(h, 22) + 4
        for card in prim.get("cards", [])[:2]:
            y += 4
            ccol = _safe_hex(card.get("color"), accent)
            cfill = _mix(ccol, WHITE, 0.9)
            texts: list[dict[str, Any]] = []
            yy = y + 8
            for key, opts in (("title", {"bold": True, "color": _readable(ccol, cfill)}),
                              ("body", {"mono": True}), ("note", {"color": SUB_INK})):
                if card.get(key):
                    op, h = _text(10, yy, w - 20, card[key], **opts)
                    texts.append(op)
                    yy += h + 2
            yy += 6
            ops.append(_rect(0, y, w, yy - y, cfill, ccol, 1.4, 6))
            ops += texts
            y = yy + 4
        return ops, y

    if kind == "coupling_matrix":
        y = header(0.0, prim.get("header", ""))
        cells = prim.get("cells", ["H → H", "H → A", "A → H", "A → A"])[:4]
        cw, ch = (w - 8) / 2, 38.0
        for idx, lbl in enumerate(cells):
            col, row = idx % 2, idx // 2
            cx, cy = col * (cw + 8), y + row * (ch + 8)
            op, th = _text(cx + cw / 2, 0, cw - 8, lbl, bold=True, anchor="middle")
            op["y"] = cy + (ch - th) / 2
            ops += [_rect(cx, cy, cw, ch, _mix(accent, WHITE, 0.62 if col == row else 0.86), accent, 1.2, 5), op]
        y += 2 * ch + 8 + 10
        for note in prim.get("notes", [])[:3]:
            op, h = _text(0, y, w, note, color=SUB_INK)
            ops.append(op)
            y += h + 2
        formula = prim.get("formula", "")
        if formula:
            y += 6
            op, h = _text(8, y + 8, w - 16, formula, mono=True, bold=True)
            ops += [_rect(0, y, w, h + 16, _mix(accent, WHITE, 0.92), accent, 1.2, 6), op]
            y += h + 16
        return ops, y

    if kind == "funnel":
        y = header(0.0, prim.get("header", ""))
        for bar in prim.get("bars", [])[:3]:
            op, h = _text(0, y, w, bar.get("label", ""))
            ops.append(op)
            y += h + 2
            frac = min(1.0, max(0.05, float(bar.get("frac", 0.5))))
            ops.append(_rect(0, y, max(18.0, w * frac), 14, _safe_hex(bar.get("color"), accent), rx=3))
            y += 14 + 8
        return ops, max(0.0, y - 8)

    if kind == "evidence_matrix":
        y = header(0.0, prim.get("header", ""))
        rows = [str(r) for r in prim.get("rows", [])[:3]]
        cols = [str(c) for c in prim.get("cols", [])[:3]]
        grid = prim.get("grid", [])
        if not rows or not cols:
            return ops, y
        gap, ch = 6.0, 26.0
        rlw = max(_text_w(r, FS, True, True) for r in rows) + 10
        cw = (w - rlw - gap * (len(cols) - 1)) / len(cols)
        if cw < 24:
            raise ValueError("evidence_matrix row or column labels are too long for the card; shorten them (e.g. C1, S1)")
        head_h = 0.0
        for cidx, clbl in enumerate(cols):
            op, th = _text(rlw + cidx * (cw + gap) + cw / 2, y, cw, clbl, bold=True, mono=True, anchor="middle")
            ops.append(op)
            head_h = max(head_h, th)
        y += head_h + 4
        for ridx, rlbl in enumerate(rows):
            op, _ = _text(0, y + (ch - _block_h(1, FS)) / 2, rlw, rlbl, bold=True, mono=True)
            ops.append(op)
            rcolors = grid[ridx] if ridx < len(grid) else []
            for cidx in range(len(cols)):
                ccol = _safe_hex(rcolors[cidx] if cidx < len(rcolors) else None, "#D9DDE0")
                ops.append(_rect(rlw + cidx * (cw + gap), y, cw, ch, ccol, rx=4))
            y += ch + gap
        return ops, y - gap

    if kind == "chips":
        y = 0.0
        border = _mix(accent, WHITE, 0.45)
        for item in prim.get("items", []):
            op, h = _text(10, y + 7, w - 20, item, bold=True, color=ink)
            ops += [_rect(0, y, w, h + 14, WHITE, border, 1.4, 7), op]
            y += h + 14 + 8
        return ops, max(0.0, y - 8)

    if kind == "bullets":
        y = 0.0
        for item in prim.get("items", []):
            op, h = _text(16, y, w - 16, item, color=SUB_INK)
            ops += [_rect(2, y + 8, 7, 7, SUB_INK, rx=1), op]
            y += h + 4
        return ops, max(0.0, y - 4)

    return [], 0.0


# --------------------------------------------------------------------------- node contents


def _style_for(role: str, pal: dict[str, str]) -> dict[str, str]:
    accent = pal.get(role, pal["neutral"])
    fill = _mix(accent, WHITE, 0.93)
    return {"accent": accent, "fill": fill, "ink": _readable(accent, fill)}


def _icon_name(node: dict[str, Any]) -> str:
    return node.get("icon") or ROLE_ICONS.get(node.get("role", "neutral"), "document")


def _tile(x: float, y: float, node: dict[str, Any], st: dict[str, str]) -> list[dict[str, Any]]:
    """Filled role icon: one per role, white glyph on the role color."""
    return [_rect(x, y, ICON, ICON, st["accent"], rx=9),
            _icon_op(x + 8, y + 8, ICON - 16, _icon_name(node), WHITE, st["accent"])]


def _header(node: dict[str, Any], st: dict[str, str], w: float) -> tuple[list[dict[str, Any]], float]:
    ops = _tile(PAD, PAD, node, st)
    tx = PAD + ICON + 10
    tag = str(node.get("tag") or ROLE_TAGS.get(node.get("role", "neutral"), "STAGE"))
    op, th = _text(tx, PAD, w - PAD - tx, tag, bold=True, color=st["ink"])
    parts = [p for p in tag.split(" · ") if p]
    if len(op["lines"]) > 1 and len(parts) > 1:
        # Break a "LOCAL · OBSERVED" tag at its separators rather than mid-phrase.
        op["lines"] = [ln for p in parts for ln in _wrap(p, FS, w - PAD - tx, True)]
        op["text"] = "\n".join(op["lines"])
        th = _block_h(len(op["lines"]), FS)
    if th < ICON:
        op["y"] = PAD + (ICON - th) / 2
    ops.append(op)
    return ops, PAD + max(ICON, th)


def _title_block(node: dict[str, Any], w: float, y: float) -> tuple[list[dict[str, Any]], float]:
    op, h = _text(PAD, y, w - 2 * PAD, node.get("label", node["id"]), FS_NODE, bold=True)
    ops = [op]
    y += h
    if node.get("subtitle"):
        sub, h = _text(PAD, y + 4, w - 2 * PAD, node["subtitle"], color=SUB_INK)
        ops.append(sub)
        y += 4 + h
    return ops, y


def _card_parts(node: dict[str, Any], st: dict[str, str], w: float) -> dict[str, Any]:
    ops, y = _header(node, st, w)
    more, y = _title_block(node, w, y + 10)
    prim_ops: list[dict[str, Any]] = []
    prim_h = 0.0
    if node.get("primitive"):
        prim_ops, prim_h = _primitive(node["primitive"], st["accent"], w - 2 * PAD)
    need = y + (14 + prim_h if prim_ops else 0.0) + PAD
    return {"ops": ops + more, "prim": prim_ops, "prim_h": prim_h, "need": need}


def _check_parts(node: dict[str, Any], st: dict[str, str], w: float) -> dict[str, Any]:
    # The text sits around mid-height, where the hexagon is at least w - SLANT wide.
    inner = w - SLANT - 2 * PAD
    cx = w / 2
    ops = _tile(cx - ICON / 2, 0, node, st)
    y = ICON + 10.0
    op, h = _text(cx, y, inner, node.get("label", node["id"]), FS_NODE, bold=True, anchor="middle")
    ops.append(op)
    y += h
    if node.get("subtitle"):
        sub, h = _text(cx, y + 4, inner, node["subtitle"], color=SUB_INK, anchor="middle")
        ops.append(sub)
        y += 4 + h
    return {"ops": ops, "block": y, "need": y + 2 * PAD + 20}


def _wait_parts(node: dict[str, Any], st: dict[str, str], w: float) -> dict[str, Any]:
    ops, y = _header(node, st, w)
    more, y = _title_block(node, w, y + 10)
    return {"ops": ops + more, "need": y + PAD}


def _revise_parts(node: dict[str, Any], st: dict[str, str], w: float) -> dict[str, Any]:
    ops = _tile(PAD, PAD, node, st)
    tx = PAD + ICON + 10
    op, h = _text(tx, PAD, w - PAD - tx, node.get("label", node["id"]), FS_NODE, bold=True, color=st["ink"])
    if h < ICON:
        op["y"] = PAD + (ICON - h) / 2
    ops.append(op)
    y = PAD + max(ICON, h)
    if node.get("subtitle"):
        sub, h = _text(PAD, y + 6, w - 2 * PAD, node["subtitle"], color=SUB_INK)
        ops.append(sub)
        y += 6 + h
    return {"ops": ops, "need": y + PAD}


def _stage_parts(stage: dict[str, Any], idx: int, w: float) -> dict[str, Any]:
    active = bool(stage.get("active"))
    badge = 34.0
    ops = [_rect(10, 10, badge, badge, PARAM_INK if active else "#E6E4DC", rx=7)]
    num, nh = _text(10 + badge / 2, 0, badge, str(stage.get("num", idx + 1)), bold=True,
                    color=WHITE if active else INK, anchor="middle")
    num["y"] = 10 + (badge - nh) / 2
    label, h = _text(10 + badge + 8, 10, w - badge - 28, stage.get("label", ""), bold=active)
    if h < badge:
        label["y"] = 10 + (badge - h) / 2
    ops += [num, label]
    return {"ops": ops, "need": 10 + max(badge, h) + 10, "active": active}


# --------------------------------------------------------------------------- layout


def _edge_colors(pal: dict[str, str]) -> dict[str, str]:
    return {"solid": INK, "param": PARAM_INK, "pass": pal["output"], "revise": pal["revise"], "human": pal["human"]}


def _edge_kind(edge: dict[str, Any], revise_id: str | None, human_id: str | None) -> str:
    outcome = edge.get("outcome", "")
    if outcome == "PASS":
        return "pass"
    if outcome == "REVISE" or (revise_id and edge["source"] == revise_id):
        return "revise"
    if outcome == "HUMAN" or (human_id and edge["source"] == human_id):
        return "human"
    return "param" if edge.get("style") == "param" else "solid"


def _check_edge_topology(edges: list[dict[str, Any]], boxes: dict[str, Any], spine_ids: list[str],
                         ids: dict[str, Any]) -> None:
    """Reject edges the fixed layout cannot route without crossing unrelated nodes."""
    check_id, output_id, human_id = ids["check"], ids["output"], ids["human"]
    revise_id, human_wait_id, work_ids = ids["revise"], ids["human_wait"], ids["work"]
    spine_order = {nid: idx for idx, nid in enumerate(spine_ids)}
    for edge in edges:
        src_id, dst_id = edge["source"], edge["target"]
        if src_id not in boxes or dst_id not in boxes:
            raise ValueError(f"Unplaced edge endpoint: {src_id} -> {dst_id}")
        outcome = edge.get("outcome", "")
        if outcome == "PASS":
            if not (check_id and output_id and src_id == check_id and dst_id == output_id):
                raise ValueError(f"Unsupported PASS edge topology {src_id} -> {dst_id}; PASS must connect declared check to output")
            continue
        if outcome == "REVISE":
            valid = ({revise_id} if revise_id else set()) | work_ids
            if not (check_id and src_id == check_id and dst_id in valid):
                raise ValueError(f"Unsupported REVISE edge topology {src_id} -> {dst_id}; REVISE must exit declared check into rework/work")
            continue
        if outcome == "HUMAN":
            if not (check_id and human_id and src_id == check_id and dst_id == human_id):
                raise ValueError(f"Unsupported HUMAN edge topology {src_id} -> {dst_id}; HUMAN must connect declared check to declared human gate")
            continue
        if outcome:
            raise ValueError(f"Unsupported edge outcome {outcome!r} on {src_id} -> {dst_id}")
        if revise_id and src_id == revise_id:
            if dst_id not in work_ids:
                raise ValueError(f"Unsupported revise return edge {src_id} -> {dst_id}; rework must return to declared work node")
            continue
        if human_id and src_id == human_id:
            allowed = ({human_wait_id} if human_wait_id else set()) | work_ids | ({check_id} if check_id else set())
            if dst_id not in allowed:
                raise ValueError(f"Unsupported human branch edge {src_id} -> {dst_id}")
            continue
        s_idx, d_idx = spine_order.get(src_id), spine_order.get(dst_id)
        if s_idx is not None and d_idx is not None:
            if d_idx != s_idx + 1:
                raise ValueError(f"Unsupported non-adjacent spine edge {src_id} -> {dst_id}; keep spine sequential or use check/REVISE loop")
        elif s_idx is not None and dst_id in {check_id, output_id}:
            if s_idx != len(spine_ids) - 1:
                raise ValueError(f"Edge {src_id} -> {dst_id} bypasses downstream spine stage(s)")
        else:
            raise ValueError(f"Unsupported edge topology {src_id} -> {dst_id}")


def _route(edge: dict[str, Any], boxes: dict[str, Any], ids: dict[str, Any], revise_y: float | None) -> dict[str, Any]:
    """Orthogonal route and label position for one edge, in canvas px."""
    src, dst = boxes[edge["source"]], boxes[edge["target"]]
    kind = _edge_kind(edge, ids["revise"], ids["human"])
    label = edge.get("label") or edge.get("outcome") or ""
    pill = False
    outcome = edge.get("outcome", "")
    scx, dcx = src["x"] + src["w"] / 2, dst["x"] + dst["w"] / 2
    if outcome == "REVISE":
        ry = float(revise_y if revise_y is not None else src["y"] + src["h"] + 44)
        pts = [(scx, src["y"] + src["h"]), (scx, ry)]
        if dst["kind"] == "revise":
            pts.append((dst["x"] + dst["w"], ry))
        else:
            pts += [(dcx, ry), (dcx, dst["y"] + dst["h"])]
        lab = ((scx + pts[2][0]) / 2, ry)
        pill = True
    elif ids["revise"] and edge["source"] == ids["revise"]:
        ry = src["y"] + src["h"] / 2
        pts = [(src["x"], ry), (dcx, ry), (dcx, dst["y"] + dst["h"])]
        lab = ((src["x"] + dcx) / 2, ry)
        pill = True
    elif outcome == "HUMAN":
        if dst["x"] + 20 <= scx <= dst["x"] + dst["w"] - 20:
            pts = [(scx, src["y"]), (scx, dst["y"] + dst["h"])]
            pw = _text_w(label, FS, True) + 22
            lab = (scx + 12 + pw / 2, (src["y"] + dst["y"] + dst["h"]) / 2)
        else:
            mid = (src["y"] + dst["y"] + dst["h"]) / 2
            pts = [(scx, src["y"]), (scx, mid), (dcx, mid), (dcx, dst["y"] + dst["h"])]
            lab = ((scx + dcx) / 2, mid)
        pill = True
    elif ids["human"] and edge["source"] == ids["human"]:
        ym = src["y"] + min(src["h"], dst["h"]) / 2
        if edge["target"] == ids["human_wait"]:
            pts = [(src["x"] + src["w"], ym), (dst["x"], ym)]
            lab = ((src["x"] + src["w"] + dst["x"]) / 2, ym - 18)
        elif dst["kind"] == "hex":
            xr = dcx + 40
            pts = [(xr, src["y"] + src["h"]), (xr, dst["y"])]
            pw = _text_w(label, FS, True) + 22
            lab = (xr + 12 + pw / 2, (src["y"] + src["h"] + dst["y"]) / 2)
            pill = True
        else:
            ym = src["y"] + src["h"] / 2
            pts = [(src["x"], ym), (dcx, ym), (dcx, dst["y"])]
            lab = ((src["x"] + dcx) / 2, ym)
            pill = True
    else:
        y = src["y"] + src["h"] / 2
        pts = [(src["x"] + src["w"], y), (dst["x"], dst["y"] + dst["h"] / 2)]
        lab = ((pts[0][0] + pts[1][0]) / 2, y - 18)
    return {"edge": edge, "kind": kind, "pts": [(float(a), float(b)) for a, b in pts], "label": label,
            "label_pos": (float(lab[0]), float(lab[1])), "pill": pill}


def compute_layout(spec: dict[str, Any]) -> dict[str, Any]:
    """Size every node from its text, place nodes and route edges; all values in canvas px."""
    nodes = spec.get("nodes", [])
    by_id = {n["id"]: n for n in nodes}
    edges = spec.get("edges", [])
    loops = spec.get("loops") or []
    pal = ROLE_PALETTES[spec.get("palette", "distinct")]
    w_max = _max_canvas_width(spec)

    check_id: str | None = loops[0]["check"] if loops else None
    human_id: str | None = loops[0].get("human") if loops else None
    output_id: str | None = loops[0].get("output") if loops else None
    work_ids = {lp["work"] for lp in loops if "work" in lp}

    revise_targets = {e["target"] for e in edges if e.get("outcome") == "REVISE"}
    revise_nodes = [
        n for n in nodes
        if n["id"] not in work_ids and n["id"] != check_id and (n.get("role") == "revise" or n["id"] in revise_targets)
    ]
    revise_id = revise_nodes[0]["id"] if revise_nodes else None

    human_wait_id: str | None = None
    if human_id:
        for e in edges:
            if e["source"] == human_id and e["target"] not in work_ids and e["target"] not in (check_id, output_id):
                human_wait_id = e["target"]
                break

    special = {i for i in (check_id, human_id, human_wait_id, output_id, revise_id) if i}
    spine_nodes = [n for n in nodes if n["id"] not in special]
    stages = spec.get("overview_stages") or []
    inset = MARGIN + (GROUND_PAD if stages else 0)

    columns: list[tuple[dict[str, Any], str]] = [(n, "card") for n in spine_nodes]
    if check_id and check_id in by_id:
        columns.append((by_id[check_id], "hex"))
    if output_id and output_id in by_id:
        columns.append((by_id[output_id], "card"))
    if not columns:
        raise ValueError("Unsupported workflow topology; no node can be placed in the main row")

    gaps: list[float] = []
    for (a, _), (b, _) in zip(columns, columns[1:]):
        label = next((e.get("label") or e.get("outcome") or "" for e in edges
                      if e["source"] == a["id"] and e["target"] == b["id"]), "")
        gaps.append(max(COL_GAP_MIN, _text_w(label, FS, True) + 24) if label else COL_GAP_MIN)
    natural = [CHECK_W if kind == "hex" else (CARD_W if n.get("primitive") else CARD_W_PLAIN) for n, kind in columns]
    widths = [float(v) for v in natural]
    if 2 * inset + sum(widths) + sum(gaps) > w_max:
        share = math.floor((w_max - 2 * inset - sum(gaps)) / len(columns))
        if share < MIN_COLUMN_W:
            raise ValueError(
                f"{len(columns)} steps in one row leave {share} px per step, too narrow for text that prints at "
                f"{MIN_PRINT_PT:g} pt; shorten edge labels, split the workflow, or set a larger print_width_in"
            )
        widths = [min(float(v), float(share)) for v in natural]

    parts: dict[str, dict[str, Any]] = {}
    for (n, kind), w in zip(columns, widths):
        st = _style_for(n.get("role", "neutral"), pal)
        parts[n["id"]] = _check_parts(n, st, w) if kind == "hex" else _card_parts(n, st, w)
    row_h = float(math.ceil(max([p["need"] for p in parts.values()] + [200.0])))

    col_x: dict[str, float] = {}
    x = float(inset)
    for (n, _), w, g in zip(columns, widths, gaps + [0.0]):
        col_x[n["id"]] = x
        x += w + g
    lefts, rights = [float(inset)], [x]
    col_w = {n["id"]: w for (n, _), w in zip(columns, widths)}

    wait_ids = [i for i in (human_id, human_wait_id) if i and i in by_id and i not in col_x]
    wait_parts = {i: _wait_parts(by_id[i], _style_for(by_id[i].get("role", "human"), pal), WAIT_W) for i in wait_ids}
    wait_x: dict[str, float] = {}
    if wait_ids:
        anchor = col_x[check_id] + col_w[check_id] / 2 if check_id in col_x else lefts[0] + WAIT_W / 2
        hx = anchor - WAIT_W / 2
        for i in wait_ids:
            wait_x[i] = hx
            lefts.append(hx)
            rights.append(hx + WAIT_W)
            hx += WAIT_W + 64

    revise_part = None
    revise_x = 0.0
    if revise_id and revise_id in by_id:
        revise_part = _revise_parts(by_id[revise_id], _style_for(by_id[revise_id].get("role", "revise"), pal), REVISE_W)
        back = next((e["target"] for e in edges if e["source"] == revise_id), None)
        cx = col_x[check_id] + col_w[check_id] / 2 if check_id in col_x else rights[0]
        wx = col_x[back] + col_w[back] / 2 if back in col_x else cx - 480
        revise_x = (cx + wx) / 2 - REVISE_W / 2
        hi, lo = cx - 40 - REVISE_W, wx + 40
        if lo <= hi:
            revise_x = min(max(revise_x, lo), hi)
        lefts.append(revise_x)
        rights.append(revise_x + REVISE_W)

    edge_pad = GROUND_PAD if stages else 0
    shift = max(0.0, MARGIN + edge_pad - min(lefts))
    content_w = max(rights) + shift + MARGIN + edge_pad
    width = content_w
    if stages:
        width = max(width, len(stages) * MIN_STAGE_W + 10 * (len(stages) - 1) + 2 * MARGIN)
    width = float(math.ceil(width))
    if width > w_max:
        raise ValueError(
            f"Layout needs a {width:.0f} px canvas but text printed at {MIN_PRINT_PT:g} pt allows {w_max} px; "
            "shorten labels, use fewer overview stages, split the workflow, or set a larger print_width_in"
        )
    shift += (width - content_w) / 2

    # Vertical placement, top to bottom.
    y = float(MARGIN)
    top_ops: list[dict[str, Any]] = []
    title = spec.get("title", "") if spec.get("show_title", True) else ""
    title_right = float(MARGIN)
    if title:
        op, h = _text(MARGIN, y, width - 2 * MARGIN, title, FS_TITLE, bold=True)
        top_ops.append(op)
        title_right = max(title_right, MARGIN + max(_text_w(ln, FS_TITLE, True) for ln in op["lines"]))
        y += h + 6
        if spec.get("subtitle"):
            op, h = _text(MARGIN, y, width - 2 * MARGIN, spec["subtitle"], color=SUB_INK)
            top_ops.append(op)
            title_right = max(title_right, MARGIN + max(_text_w(ln, FS) for ln in op["lines"]))
            y += h
        y += 18
    title_bottom = y

    stage_boxes: list[dict[str, Any]] = []
    ground = None
    stage_link = None
    if stages:
        n_st = len(stages)
        sw = (width - 2 * MARGIN - 10 * (n_st - 1)) / n_st
        sparts = [_stage_parts(s, i, sw) for i, s in enumerate(stages)]
        sh = max(p["need"] for p in sparts)
        for i, (s, p) in enumerate(zip(stages, sparts)):
            stage_boxes.append({"x": MARGIN + i * (sw + 10), "y": y, "w": sw, "h": sh, "stage": s,
                                "active": p["active"], "ops": p["ops"], "num": i + 1})
        y += sh + 22
        ground_top = y
        y += GROUND_PAD

    boxes: dict[str, dict[str, Any]] = {}
    if wait_ids:
        wait_h = float(math.ceil(max(wait_parts[i]["need"] for i in wait_ids)))
        wait_y = y
        if not stages and title and min(wait_x.values()) + shift > title_right + 40:
            # Compact: the human row sits beside the title instead of below it.
            wait_y = float(MARGIN)
        for i in wait_ids:
            boxes[i] = {"kind": "wait", "x": wait_x[i] + shift, "y": wait_y, "w": float(WAIT_W),
                        "h": wait_h, "node": by_id[i], "ops": wait_parts[i]["ops"]}
        y = max(title_bottom, wait_y + wait_h + HUMAN_BAND)

    spine_top = y
    for (n, kind), w in zip(columns, widths):
        p = parts[n["id"]]
        box_y, box_h = spine_top, row_h
        if kind == "hex" or n["id"] == output_id:
            # The decision hexagon and the accepted output keep their own height, centered on the row so the
            # arrows still meet them at mid-height; only the working steps share the full row height.
            box_h = float(math.ceil(p["need"]))
            box_y = spine_top + (row_h - box_h) / 2
        if kind == "hex":
            ops = _shift(p["ops"], 0, (box_h - p["block"]) / 2)
        else:
            ops = list(p["ops"])
            if p["prim"]:
                ops += _shift(p["prim"], PAD, box_h - PAD - p["prim_h"])
        boxes[n["id"]] = {"kind": kind, "x": col_x[n["id"]] + shift, "y": box_y, "w": w, "h": box_h,
                          "node": n, "ops": ops}
    y += row_h

    revise_y = None
    if any(e.get("outcome") == "REVISE" for e in edges):
        if revise_part is not None:
            rh = float(math.ceil(revise_part["need"]))
            revise_y = y + max(44.0, rh / 2 + 24)
            boxes[revise_id] = {"kind": "revise", "x": revise_x + shift, "y": revise_y - rh / 2, "w": float(REVISE_W),
                                "h": rh, "node": by_id[revise_id], "ops": revise_part["ops"]}
            y = revise_y + rh / 2
        else:
            revise_y = y + 44.0
            y = revise_y + 16

    if set(boxes) != {n["id"] for n in nodes}:
        missing = sorted({n["id"] for n in nodes} - set(boxes))
        raise ValueError(f"Unsupported workflow topology; nodes could not be placed: {missing}")

    for info in boxes.values():
        info["style"] = _style_for(info["node"].get("role", "neutral"), pal)

    ids = {"check": check_id, "output": output_id, "human": human_id, "revise": revise_id,
           "human_wait": human_wait_id, "work": work_ids}
    _check_edge_topology(edges, boxes, [n["id"] for n in spine_nodes], ids)
    routes = [_route(e, boxes, ids, revise_y) for e in edges]

    if stages:
        y += GROUND_PAD
        ground = {"x": float(MARGIN), "y": ground_top, "w": width - 2 * MARGIN, "h": y - ground_top}
        active = next((b for b in stage_boxes if b["active"]), None)
        if active is not None:
            ax = active["x"] + active["w"] / 2
            stage_link = [(ax, active["y"] + active["h"]), (ax, ground_top)]

    # Legend of the line styles actually drawn, then the status note.
    y += 22
    bottom_ops: list[dict[str, Any]] = []
    legend: list[dict[str, Any]] = []
    used = [k for k in ("solid", "param", "pass", "revise", "human") if any(r["kind"] == k for r in routes)]
    legend_text = {**LEGEND_TEXT, **{k: str(v) for k, v in (spec.get("legend_text") or {}).items() if k in LEGEND_TEXT}}
    lx = float(MARGIN)
    line_h = _block_h(1, FS)
    for k in used:
        text_w = _text_w(legend_text[k], FS) + 4
        if lx > MARGIN and lx + 48 + text_w > width - MARGIN:
            lx = float(MARGIN)
            y += line_h + 8
        legend.append({"kind": k, "pts": [(lx, y + line_h / 2), (lx + 40, y + line_h / 2)]})
        op, _ = _text(lx + 48, y, text_w, legend_text[k], color=SUB_INK)
        bottom_ops.append(op)
        lx += 48 + text_w + 30
    if used:
        y += line_h + 8
    note = spec.get("status_note", "")
    if note:
        op, h = _text(MARGIN, y, width - 2 * MARGIN, note, color=SUB_INK)
        bottom_ops.append(op)
        y += h
    height = float(math.ceil(y + MARGIN))

    return {
        "width": width,
        "height": height,
        "palette": pal,
        "boxes": boxes,
        "stage_boxes": stage_boxes,
        "stage_link": stage_link,
        "ground": ground,
        "edges": routes,
        "top_ops": top_ops,
        "bottom_ops": bottom_ops,
        "legend": legend,
        "spine_top": spine_top,
        "spine_y_mid": spine_top + row_h / 2,
        "revise_y": revise_y,
        "revise_id": revise_id,
        "human_id": human_id,
        "human_wait_id": human_wait_id,
        "check_id": check_id,
        "output_id": output_id,
    }


# --------------------------------------------------------------------------- SVG


def _fmt(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".")


def _svg_ops(ops: list[dict[str, Any]], dx: float = 0.0, dy: float = 0.0) -> list[str]:
    out: list[str] = []
    for op in _shift(ops, dx, dy):
        kind = op["type"]
        if kind == "rect":
            stroke = f' stroke="{op["stroke"]}" stroke-width="{_fmt(op["sw"])}"' if op["stroke"] else ""
            dash = f' stroke-dasharray="{op["dash"]}"' if op.get("dash") else ""
            out.append(
                f'<rect x="{_fmt(op["x"])}" y="{_fmt(op["y"])}" width="{_fmt(op["w"])}" height="{_fmt(op["h"])}" '
                f'rx="{_fmt(op["rx"])}" fill="{op["fill"]}"{stroke}{dash}/>'
            )
        elif kind == "text":
            anchor = ' text-anchor="middle"' if op["anchor"] == "middle" else ""
            cls = ' class="mono"' if op["mono"] else ""
            weight = "700" if op["bold"] else "400"
            for idx, line in enumerate(op["lines"]):
                base = op["y"] + 0.92 * op["size"] + idx * LINE * op["size"]
                out.append(
                    f'<text x="{_fmt(op["x"])}" y="{_fmt(base)}"{anchor}{cls} '
                    f'style="font-size:{_fmt(op["size"])}px; font-weight:{weight}; fill:{op["color"]};">{_esc(line)}</text>'
                )
        elif kind == "poly":
            pts = " ".join(f"{_fmt(a)},{_fmt(b)}" for a, b in op["pts"])
            dash = f' stroke-dasharray="{op["dash"]}"' if op.get("dash") else ""
            out.append(f'<polyline points="{pts}" fill="none" stroke="{op["stroke"]}" stroke-width="{_fmt(op["sw"])}" '
                       f'stroke-linejoin="round" stroke-linecap="round"{dash}/>')
        elif kind == "dot":
            out.append(f'<circle cx="{_fmt(op["cx"])}" cy="{_fmt(op["cy"])}" r="{_fmt(op["r"])}" fill="{op["fill"]}"/>')
        elif kind == "icon":
            scale = op["size"] / 16.0
            out.append(f'<g transform="translate({_fmt(op["x"])}, {_fmt(op["y"])}) scale({scale:g})">'
                       f'{_svg_icon(op["name"], op["color"], op["bg"])}</g>')
    return out


def _hex_points(x: float, y: float, w: float, h: float) -> list[tuple[float, float]]:
    return [(x, y + h / 2), (x + SLANT, y), (x + w - SLANT, y), (x + w, y + h / 2), (x + w - SLANT, y + h), (x + SLANT, y + h)]


def _label_ops(route: dict[str, Any], color: str) -> list[dict[str, Any]]:
    label = route["label"]
    if not label:
        return []
    cx, cy = route["label_pos"]
    ink = _readable(color, WHITE)
    op, h = _text(cx, 0, _text_w(label, FS, True) + 4, label, bold=True, color=ink, anchor="middle")
    op["y"] = cy - h / 2
    if not route["pill"]:
        return [op]
    pw = _text_w(label, FS, True) + 22
    return [_rect(cx - pw / 2, cy - 15, pw, 30, WHITE, color, 1.5, 15), op]


def render_flowchart_svg(spec: dict[str, Any]) -> str:
    """Validate spec via check_graph.py and render a standalone Mode 2 SVG."""
    validate_workflow_spec(spec)
    layout = compute_layout(spec)
    w, h = layout["width"], layout["height"]
    colors = _edge_colors(layout["palette"])
    title = spec.get("title", "Research Workflow")
    subtitle = spec.get("subtitle", "")

    out: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_fmt(w)} {_fmt(h)}" width="{_fmt(w)}" height="{_fmt(h)}" '
        'role="img" aria-labelledby="fig-title fig-desc">',
        f"  <title id=\"fig-title\">{_esc(title)}</title>",
        f"  <desc id=\"fig-desc\">{_esc(subtitle or title)}</desc>",
        "  <defs>",
        "    <style>",
        f"      text {{ font-family: {FONT_STACK}; }}",
        f"      .mono {{ font-family: {MONO_STACK}; }}",
        "    </style>",
    ]
    for key, col in colors.items():
        out.append(
            f'    <marker id="arrow-{key}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" '
            f'orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="{col}"/></marker>'
        )
    out += ["  </defs>", f'  <rect x="0" y="0" width="{_fmt(w)}" height="{_fmt(h)}" fill="{WHITE}"/>']
    out += ["  " + s for s in _svg_ops(layout["top_ops"])]

    for sb in layout["stage_boxes"]:
        enid = _esc(f"stage_{sb['num']}")
        stroke, sw = (INK, "2.4") if sb["active"] else ("#CFCBC0", "1.2")
        fill = "#EEF1F3" if sb["active"] else WHITE
        out.append(f'  <g id="stage-{sb["num"]}">')
        out.append(f'    <rect data-node-box="true" data-node-id="{enid}" x="{_fmt(sb["x"])}" y="{_fmt(sb["y"])}" '
                   f'width="{_fmt(sb["w"])}" height="{_fmt(sb["h"])}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        out += ["    " + s for s in _svg_ops(sb["ops"], sb["x"], sb["y"])]
        out.append("  </g>")
    if layout["ground"]:
        g = layout["ground"]
        out.append(f'  <rect x="{_fmt(g["x"])}" y="{_fmt(g["y"])}" width="{_fmt(g["w"])}" height="{_fmt(g["h"])}" rx="16" '
                   f'fill="{GROUND}" stroke="{GROUND_BORDER}" stroke-width="1.2"/>')
    if layout["stage_link"]:
        (x1, y1), (x2, y2) = layout["stage_link"]
        out.append(f'  <line x1="{_fmt(x1)}" y1="{_fmt(y1)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" stroke="{INK}" '
                   'stroke-width="2" stroke-dasharray="5 4"/>')

    for nid, info in layout["boxes"].items():
        st = info["style"]
        enid = _esc(nid)
        x, y, bw, bh = info["x"], info["y"], info["w"], info["h"]
        out.append(f'  <g id="node-{enid}">')
        if info["kind"] == "hex":
            pts = " ".join(f"{_fmt(a)},{_fmt(b)}" for a, b in _hex_points(x, y, bw, bh))
            out.append(f'    <rect data-node-box="true" data-node-id="{enid}" x="{_fmt(x)}" y="{_fmt(y)}" width="{_fmt(bw)}" '
                       f'height="{_fmt(bh)}" fill="none" stroke="none"/>')
            out.append(f'    <polygon points="{pts}" fill="{st["fill"]}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>')
        else:
            dashed = info["kind"] == "wait" or info["node"].get("role") == "human"
            dash = ' stroke-dasharray="8 5"' if dashed else ""
            out.append(f'    <rect data-node-box="true" data-node-id="{enid}" x="{_fmt(x)}" y="{_fmt(y)}" width="{_fmt(bw)}" '
                       f'height="{_fmt(bh)}" rx="12" fill="{st["fill"]}" stroke="{st["accent"]}" stroke-width="2.2"{dash}/>')
        out += ["    " + s for s in _svg_ops(info["ops"], x, y)]
        out.append("  </g>")

    for route in layout["edges"]:
        col = colors[route["kind"]]
        pts = list(route["pts"])
        (ax, ay), (bx, by) = pts[-2], pts[-1]
        seg = math.hypot(bx - ax, by - ay)
        if seg > 4:
            pts[-1] = (bx - (bx - ax) * 2.0 / seg, by - (by - ay) * 2.0 / seg)
        d = "M " + " L ".join(f"{_fmt(a)} {_fmt(b)}" for a, b in pts)
        dash = f' stroke-dasharray="{EDGE_DASH[route["kind"]]}"' if EDGE_DASH[route["kind"]] else ""
        out.append(f'  <path d="{d}" fill="none" stroke="{col}" stroke-width="{EDGE_W}" stroke-linejoin="round"{dash} '
                   f'marker-end="url(#arrow-{route["kind"]})"/>')
        out += ["  " + s for s in _svg_ops(_label_ops(route, col))]

    for item in layout["legend"]:
        (x1, y1), (x2, y2) = item["pts"]
        col = colors[item["kind"]]
        dash = f' stroke-dasharray="{EDGE_DASH[item["kind"]]}"' if EDGE_DASH[item["kind"]] else ""
        out.append(f'  <line x1="{_fmt(x1)}" y1="{_fmt(y1)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" stroke="{col}" '
                   f'stroke-width="{EDGE_W}"{dash}/>')
    out += ["  " + s for s in _svg_ops(layout["bottom_ops"])]
    out.append("</svg>")
    return "\n".join(out) + "\n"


# --------------------------------------------------------------------------- draw.io


class _DrawioWriter:
    def __init__(self, root: ET.Element) -> None:
        self.root = root
        self.seq = 0

    def _id(self, prefix: str) -> str:
        self.seq += 1
        return f"{prefix}{self.seq}"

    def vertex(self, value: str, style: str, x: float, y: float, w: float, h: float,
               parent: str = "1", cid: str | None = None) -> str:
        cid = cid or self._id("v")
        cell = ET.SubElement(self.root, "mxCell", id=cid, value=value, style=style, vertex="1", parent=parent)
        ET.SubElement(cell, "mxGeometry", {"x": _fmt(x), "y": _fmt(y), "width": _fmt(max(w, 1.0)),
                                           "height": _fmt(max(h, 1.0)), "as": "geometry"})
        return cid

    def line(self, style: str, pts: list[tuple[float, float]], parent: str = "1", value: str = "",
             source: str | None = None, target: str | None = None,
             label_geom: tuple[float, tuple[float, float]] | None = None) -> str:
        cid = self._id("e")
        attrs = {"id": cid, "value": value, "style": style, "edge": "1", "parent": parent}
        if source:
            attrs["source"] = source
        if target:
            attrs["target"] = target
        cell = ET.SubElement(self.root, "mxCell", attrs)
        geo_attrs = {"relative": "1", "as": "geometry"}
        if label_geom is not None:
            geo_attrs["x"] = f"{label_geom[0]:.3f}"
        geom = ET.SubElement(cell, "mxGeometry", geo_attrs)
        ET.SubElement(geom, "mxPoint", {"x": _fmt(pts[0][0]), "y": _fmt(pts[0][1]), "as": "sourcePoint"})
        ET.SubElement(geom, "mxPoint", {"x": _fmt(pts[-1][0]), "y": _fmt(pts[-1][1]), "as": "targetPoint"})
        if len(pts) > 2:
            arr = ET.SubElement(geom, "Array", {"as": "points"})
            for px, py in pts[1:-1]:
                ET.SubElement(arr, "mxPoint", {"x": _fmt(px), "y": _fmt(py)})
        if label_geom is not None:
            ox, oy = label_geom[1]
            ET.SubElement(geom, "mxPoint", {"x": _fmt(ox), "y": _fmt(oy), "as": "offset"})
        return cid

    def ops(self, ops: list[dict[str, Any]], parent: str = "1") -> None:
        for op in ops:
            kind = op["type"]
            if kind == "rect":
                stroke = f"strokeColor={op['stroke']};strokeWidth={_fmt(op['sw'])};" if op["stroke"] else "strokeColor=none;"
                dash = _dio_dash(op.get("dash"), op["sw"]) if op["stroke"] else ""
                self.vertex("", f"rounded=1;absoluteArcSize=1;arcSize={_fmt(2 * op['rx'])};whiteSpace=wrap;html=0;"
                                f"fillColor={op['fill']};{stroke}{dash}", op["x"], op["y"], op["w"], op["h"], parent)
            elif kind == "text":
                if not op["lines"]:
                    continue
                align = "center" if op["anchor"] == "middle" else "left"
                x = op["x"] - op["w"] / 2 if op["anchor"] == "middle" else op["x"]
                style = (
                    "text;html=0;whiteSpace=wrap;strokeColor=none;fillColor=none;"
                    f"align={align};verticalAlign=top;spacing=0;"
                    f"fontFamily={DRAWIO_MONO if op['mono'] else DRAWIO_FONT};fontSize={_fmt(op['size'])};"
                    f"fontStyle={1 if op['bold'] else 0};fontColor={op['color']};"
                )
                self.vertex(op.get("text") or "\n".join(op["lines"]), style, x, op["y"], op["w"],
                            _block_h(len(op["lines"]), op["size"]), parent)
            elif kind == "poly":
                dash = _dio_dash(op.get("dash"), op["sw"])
                self.line(f"endArrow=none;html=0;rounded=0;strokeColor={op['stroke']};strokeWidth={_fmt(op['sw'])};{dash}",
                          op["pts"], parent)
            elif kind == "dot":
                self.vertex("", f"ellipse;whiteSpace=wrap;html=0;aspect=fixed;fillColor={op['fill']};strokeColor=none;",
                            op["cx"] - op["r"], op["cy"] - op["r"], 2 * op["r"], 2 * op["r"], parent)
            elif kind == "icon":
                svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" width="16" height="16">'
                       f'{_svg_icon(op["name"], op["color"], op["bg"])}</svg>')
                data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
                self.vertex("", f"shape=image;html=0;imageAspect=0;aspect=fixed;image=data:image/svg+xml,{data};",
                            op["x"], op["y"], op["size"], op["size"], parent)


def _dio_dash(pattern: str | None, stroke_w: float) -> str:
    if not pattern:
        return ""
    units = " ".join(_fmt(float(v) / stroke_w) for v in pattern.split())
    return f"dashed=1;dashPattern={units};"


def _label_geometry(pts: list[tuple[float, float]], cx: float, cy: float) -> tuple[float, tuple[float, float]]:
    """draw.io edge-label position: relative place along the path and the offset to the label center."""
    lengths = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    total = sum(lengths) or 1.0
    best = (math.inf, 0.0, pts[0])
    walked = 0.0
    for (a, b), seg in zip(zip(pts, pts[1:]), lengths):
        if seg > 0:
            t = max(0.0, min(1.0, ((cx - a[0]) * (b[0] - a[0]) + (cy - a[1]) * (b[1] - a[1])) / (seg * seg)))
            px, py = a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
            dist = math.hypot(cx - px, cy - py)
            if dist < best[0]:
                best = (dist, walked + t * seg, (px, py))
        walked += seg
    _, along, (px, py) = best
    return 2.0 * along / total - 1.0, (cx - px, cy - py)


def render_flowchart_drawio(spec: dict[str, Any]) -> str:
    """Validate spec via check_graph.py and emit an editable .drawio file matching the SVG layout."""
    validate_workflow_spec(spec)
    layout = compute_layout(spec)
    colors = _edge_colors(layout["palette"])

    mxfile = ET.Element("mxfile", host="app.diagrams.net", agent="flowchart_kit.py")
    diagram = ET.SubElement(mxfile, "diagram", id="workflow-diagram", name="Workflow")
    model = ET.SubElement(
        diagram, "mxGraphModel", dx="1200", dy="800", grid="1", gridSize="10", guides="1", tooltips="1",
        connect="1", arrows="1", fold="1", page="1", pageScale="1",
        pageWidth=_fmt(layout["width"]), pageHeight=_fmt(layout["height"]),
    )
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")
    dw = _DrawioWriter(root)

    if layout["ground"]:
        g = layout["ground"]
        dw.vertex("", f"rounded=1;absoluteArcSize=1;arcSize=32;whiteSpace=wrap;html=0;fillColor={GROUND};"
                      f"strokeColor={GROUND_BORDER};connectable=0;", g["x"], g["y"], g["w"], g["h"], cid="bg_ground")
    dw.ops(layout["top_ops"])
    for sb in layout["stage_boxes"]:
        stroke, sw = (INK, "2.4") if sb["active"] else ("#CFCBC0", "1.2")
        fill = "#EEF1F3" if sb["active"] else WHITE
        sid = dw.vertex("", f"rounded=1;absoluteArcSize=1;arcSize=18;whiteSpace=wrap;html=0;fillColor={fill};"
                            f"strokeColor={stroke};strokeWidth={sw};container=1;collapsible=0;recursiveResize=0;",
                        sb["x"], sb["y"], sb["w"], sb["h"], cid=f"s{sb['num']}")
        dw.ops(sb["ops"], sid)
    if layout["stage_link"]:
        dw.line(f"endArrow=none;html=0;rounded=0;strokeColor={INK};strokeWidth=2;{_dio_dash('5 4', 2.0)}",
                layout["stage_link"])

    cell_ids: dict[str, str] = {}
    for idx, (nid, info) in enumerate(layout["boxes"].items(), start=2):
        st = info["style"]
        common = "whiteSpace=wrap;html=0;container=1;collapsible=0;recursiveResize=0;"
        if info["kind"] == "hex":
            style = (f"shape=hexagon;perimeter=hexagonPerimeter2;fixedSize=1;size={SLANT};{common}"
                     f"fillColor={st['fill']};strokeColor={INK};strokeWidth=2.4;")
        else:
            dashed = info["kind"] == "wait" or info["node"].get("role") == "human"
            style = (f"rounded=1;absoluteArcSize=1;arcSize=24;{common}fillColor={st['fill']};"
                     f"strokeColor={st['accent']};strokeWidth=2.2;" + (_dio_dash("8 5", 2.2) if dashed else ""))
        cid = dw.vertex("", style, info["x"], info["y"], info["w"], info["h"], cid=f"n{idx}")
        cell_ids[nid] = cid
        dw.ops(info["ops"], cid)

    boxes = layout["boxes"]
    for route in layout["edges"]:
        edge = route["edge"]
        col = colors[route["kind"]]
        src, dst = boxes[edge["source"]], boxes[edge["target"]]
        (sx, sy), (tx, ty) = route["pts"][0], route["pts"][-1]
        style = [
            "edgeStyle=none", "rounded=0", "html=0", "endArrow=block", "endFill=1", "endSize=10",
            f"strokeColor={col}", f"strokeWidth={EDGE_W}", f"fontFamily={DRAWIO_FONT}", f"fontSize={FS}", "fontStyle=1",
            f"fontColor={_readable(col, WHITE)}", "labelBackgroundColor=#FFFFFF",
            f"exitX={(sx - src['x']) / src['w']:.4f}", f"exitY={(sy - src['y']) / src['h']:.4f}", "exitPerimeter=0",
            f"entryX={(tx - dst['x']) / dst['w']:.4f}", f"entryY={(ty - dst['y']) / dst['h']:.4f}", "entryPerimeter=0",
        ]
        if EDGE_DASH[route["kind"]]:
            style.append(_dio_dash(EDGE_DASH[route["kind"]], EDGE_W).rstrip(";"))
        if route["pill"]:
            style += [f"labelBorderColor={col}", "spacing=6"]
        label_geom = _label_geometry(route["pts"], *route["label_pos"]) if route["label"] else None
        dw.line(";".join(style) + ";", route["pts"], value=route["label"], source=cell_ids[edge["source"]],
                target=cell_ids[edge["target"]], label_geom=label_geom)

    for item in layout["legend"]:
        col = colors[item["kind"]]
        dash = _dio_dash(EDGE_DASH[item["kind"]], EDGE_W)
        dw.line(f"endArrow=none;html=0;rounded=0;strokeColor={col};strokeWidth={EDGE_W};{dash}", item["pts"])
    dw.ops(layout["bottom_ops"])

    ET.indent(mxfile, space="  ")
    return ET.tostring(mxfile, encoding="unicode") + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", nargs="?", type=Path, help="Workflow JSON specification")
    parser.add_argument("--demo", action="store_true", help="Render built-in demo workflow")
    parser.add_argument("--preset", choices=("hydro-abm", "literature"), default=None, help="Built-in preset when using --demo or --preset")
    parser.add_argument("--svg", type=Path, help="Output path for standalone vector SVG")
    parser.add_argument("--drawio", type=Path, help="Output path for editable .drawio XML")
    parser.add_argument("--print-width", type=float, default=None, metavar="INCHES",
                        help="width the figure will be printed at; overrides the spec's print_width_in (default 7)")
    args = parser.parse_args()

    if args.spec is None and not args.demo and args.preset is None:
        parser.error("Provide a spec JSON path, --demo, or --preset {hydro-abm,literature}")
    if args.svg is None and args.drawio is None:
        parser.error("Specify at least one of --svg or --drawio")

    preset_name = args.preset or "hydro-abm"
    spec = json.loads(args.spec.read_text(encoding="utf-8")) if args.spec is not None else get_preset_spec(preset_name)
    if args.print_width is not None:
        spec["print_width_in"] = args.print_width
    if args.svg is not None:
        svg_text = render_flowchart_svg(spec)
        args.svg.parent.mkdir(parents=True, exist_ok=True)
        args.svg.write_text(svg_text, encoding="utf-8", newline="\n")
    if args.drawio is not None:
        drawio_text = render_flowchart_drawio(spec)
        args.drawio.parent.mkdir(parents=True, exist_ok=True)
        args.drawio.write_text(drawio_text, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
