#!/usr/bin/env python3
"""Internal preflight auditor for generated plot scripts, PNGs, SVGs, PDFs, and draw.io files.

Checks AST rules FIG001-FIG003 and FIG007-FIG009 (.py), minimum raster pixel
width FIG006 (PNG), viewBox bounds FIG010 (SVG), geometric node-overlap /
text-clipping / micro-font checks FIG011 (SVG), Type 3 bitmap font / optional
PyMuPDF print geometry checks FIG010 (PDF), and text size at the printed width
FIG012 (SVG and .drawio with the standard library; PDF via optional PyMuPDF).
Rules FIG004-FIG005 (manuscript prose/caption cross-checks) live in
academic-writing-skills.

FIG012 judges text at the size it will be printed, not at the file's own size:
a 27-inch-wide draw.io or PDF page whose smallest text is 20 pt prints at about
5 pt when the figure is placed 7 inches wide. Pass --print-width with the
journal's column width (for example 3.5 or 7); without it, a page wider than
7 inches is judged at 7 inches and a narrower page at its own width. A check
that cannot run (PyMuPDF missing, unreadable drawing) is reported as SKIPPED,
never as a pass. Implemented cleanly under MIT.
"""

from __future__ import annotations

import argparse
import ast
import base64
import json
import math
import re
import struct
import zlib
from pathlib import Path
from typing import Any
from urllib.parse import unquote
from xml.etree import ElementTree as ET

CUR_MINUS_RE = re.compile(r"\$-(?=[0-9])")
VALID_NEGATIVE_MATHTEXT_RE = re.compile(
    r"(?<!\\)\$-[0-9]+(?:\.[0-9]+)?(?:\\[A-Za-z]+|\s+|[-+*/^_=<>(),.{}\[\]0-9%]|[A-Za-z](?![A-Za-z]))*(?<!\\)\$(?![0-9-])"
)
INFIGURE_NOTE_RE = re.compile(r"^\s*(?:notes?\s*[.:：]|註\s*[：:]|注\s*[：:])", re.IGNORECASE)
GENERIC_PANEL_LABEL_RE = re.compile(
    r"^\s*panel\s+(?:[a-z]|\d{1,2}|i{1,3}|iv|v|vi{0,3})(?=$|[\s:.\-)–—])", re.IGNORECASE
)
FIG007_TEXT_METHODS = frozenset({"text", "figtext", "annotate", "set_title", "suptitle", "title"})
FIG008_MIN_FONT_PT = 11.0
FIG008_SMALL_SIZE_NAMES = frozenset({"xx-small", "x-small", "small"})
FIG008_TEXT_SIZE_CALLS = frozenset({
    "text", "figtext", "annotate", "set_xlabel", "set_ylabel", "xlabel", "ylabel",
    "set_title", "title", "suptitle", "set_xticklabels", "set_yticklabels",
    "xticks", "yticks", "legend", "figlegend",
})
FIG008_RCPARAM_FONT_KEYS = frozenset({
    "font.size", "axes.labelsize", "axes.titlesize",
    "xtick.labelsize", "ytick.labelsize", "legend.fontsize", "figure.titlesize",
})


def _call_name(call: ast.Call) -> tuple[str | None, str]:
    if isinstance(call.func, ast.Attribute):
        recv = call.func.value.id if isinstance(call.func.value, ast.Name) else ""
        return call.func.attr, recv
    if isinstance(call.func, ast.Name):
        return call.func.id, ""
    return None, ""


def _applies_clean_style(tree: ast.AST) -> bool:
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name, _ = _call_name(node)
        if name in {"apply_publication_style", "apply_domain_style"}:
            return True
        if (
            isinstance(node.func, ast.Attribute)
            and node.func.attr in {"use", "context"}
            and (
                (isinstance(node.func.value, ast.Name) and node.func.value.id == "style")
                or (isinstance(node.func.value, ast.Attribute) and node.func.value.attr == "style")
            )
        ):
            for arg in list(node.args) + [kw.value for kw in node.keywords if kw.arg in {"style", "styles"}]:
                for sub in ast.walk(arg):
                    if isinstance(sub, ast.Constant) and isinstance(sub.value, str) and "publication_clean.mplstyle" in sub.value:
                        return True
                    if isinstance(sub, ast.Name) and sub.id == "STYLE_PATH":
                        return True
    return False


def _is_micro_font(node: ast.AST) -> str | None:
    if isinstance(node, ast.Constant):
        val = node.value
        if isinstance(val, (int, float)) and not isinstance(val, bool) and float(val) < FIG008_MIN_FONT_PT:
            return f"{val:g} pt (< {FIG008_MIN_FONT_PT:g} pt)"
        if isinstance(val, str) and val.strip().lower() in FIG008_SMALL_SIZE_NAMES:
            return f"{val.strip()!r} (< {FIG008_MIN_FONT_PT:g} pt)"
    return None


def _span_text(lines: list[str], node: ast.AST) -> str:
    start_ln = max(1, getattr(node, "lineno", 1))
    end_ln = min(len(lines), getattr(node, "end_lineno", start_ln))
    return "\n".join(lines[start_ln - 1:end_ln]) if lines else ""


def lint_python_script(path: Path) -> list[dict[str, Any]]:
    """Run AST checks FIG001-FIG003 and FIG007-FIG009 on a Python Matplotlib script."""
    source = path.read_text(encoding="utf-8")
    lines = source.splitlines()
    tree = ast.parse(source, filename=str(path))
    findings: list[dict[str, Any]] = []
    artifact = str(path)

    has_plt_plot = ".savefig(" in source or "plt.subplots" in source or "plt.figure" in source or "export_figure(" in source
    has_unicode_minus_false = bool(re.search(
        r"unicode_minus[\"']?\s*\]\s*=\s*False"
        r"|[\"']axes\.unicode_minus[\"']\s*:\s*False"
        r"|unicode_minus\s*=\s*False",
        source,
    )) or _applies_clean_style(tree)
    if has_plt_plot and not has_unicode_minus_false:
        findings.append({
            "code": "FIG003", "artifact": artifact, "line": 1,
            "message": "plotting script does not explicitly set axes.unicode_minus = False",
        })
    if "Microsoft JhengHei" in source:
        for ln, line in enumerate(lines, start=1):
            if "\u2264" in line and r"\leq" not in line and "# allow-raw-leq" not in line:
                findings.append({
                    "code": "FIG003", "artifact": artifact, "line": ln,
                    "message": "raw Unicode U+2264 used with Microsoft JhengHei; use mathtext r'$\\leq$'",
                })

    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            stripped = VALID_NEGATIVE_MATHTEXT_RE.sub("", node.value)
            if CUR_MINUS_RE.search(stripped):
                findings.append({
                    "code": "FIG003", "artifact": artifact, "line": node.lineno,
                    "message": f"misplaced minus after dollar sign in string: {node.value!r}",
                })
        if isinstance(node, ast.Call):
            call_name, recv = _call_name(node)
            call_txt = _span_text(lines, node)
            if call_name in {"suptitle", "title", "set_title"} and "# intentional-title" not in call_txt:
                findings.append({
                    "code": "FIG001", "artifact": artifact, "line": node.lineno,
                    "message": f"baked-in figure/axis title via .{call_name}(); move title to caption",
                })
            if call_name == "legend" and recv not in {"fig"} and "# intentional-legend" not in call_txt:
                if not any(kw.arg == "bbox_to_anchor" for kw in node.keywords):
                    findings.append({
                        "code": "FIG002", "artifact": artifact, "line": node.lineno,
                        "message": f"inside-axes {recv or 'ax'}.legend() may cover data; place outside axes or use fig.legend(...)",
                    })
            if call_name == "bar_label" and "# intentional-bar-label" not in call_txt:
                findings.append({
                    "code": "FIG009", "artifact": artifact, "line": node.lineno,
                    "message": "bar-top .bar_label() call detected; report exact values in a table or caption",
                })
            if call_name in FIG007_TEXT_METHODS:
                str_args = [a.value.strip() for a in node.args if isinstance(a, ast.Constant) and isinstance(a.value, str)] + [
                    kw.value.value.strip() for kw in node.keywords
                    if kw.arg in {"s", "text", "t", "label"} and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str)
                ]
                for val in str_args:
                    if INFIGURE_NOTE_RE.match(val) and "# intentional-note" not in call_txt:
                        findings.append({
                            "code": "FIG007", "artifact": artifact, "line": node.lineno,
                            "message": f"in-figure Note text via .{call_name}() ({val[:40]!r})",
                        })
                    if GENERIC_PANEL_LABEL_RE.match(val) and "# intentional-panel-label" not in call_txt:
                        findings.append({
                            "code": "FIG007", "artifact": artifact, "line": node.lineno,
                            "message": f"generic 'Panel A/B' header ({val[:40]!r}); use '(a)' / 'a' / 'A'",
                        })
            if "# intentional-small-text" not in call_txt:
                for kw in node.keywords:
                    if kw.arg in {"fontsize", "labelsize", "titlesize"} or (kw.arg == "size" and call_name in FIG008_TEXT_SIZE_CALLS):
                        desc = _is_micro_font(kw.value)
                        if desc:
                            findings.append({
                                "code": "FIG008", "artifact": artifact, "line": node.lineno,
                                "message": f"micro-text {kw.arg}={desc} in .{call_name}(); use >= {FIG008_MIN_FONT_PT:g} pt",
                            })
        elif isinstance(node, ast.Assign):
            if "# intentional-small-text" not in _span_text(lines, node):
                for t in node.targets:
                    if isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant) and t.slice.value in FIG008_RCPARAM_FONT_KEYS:
                        desc = _is_micro_font(node.value)
                        if desc:
                            findings.append({
                                "code": "FIG008", "artifact": artifact, "line": node.lineno,
                                "message": f"micro-text rcParams[{t.slice.value!r}]={desc}",
                            })
        elif isinstance(node, ast.Dict):
            if "# intentional-small-text" not in _span_text(lines, node):
                for k, v in zip(node.keys, node.values):
                    if isinstance(k, ast.Constant) and isinstance(k.value, str) and k.value in FIG008_RCPARAM_FONT_KEYS:
                        desc = _is_micro_font(v)
                        if desc:
                            findings.append({
                                "code": "FIG008", "artifact": artifact, "line": getattr(k, "lineno", node.lineno),
                                "message": f"micro-text font key {k.value!r}={desc}",
                            })
    findings.sort(key=lambda item: (item["line"], item["code"]))
    return findings


def lint_png_file(path: Path, min_width: int = 900) -> list[dict[str, Any]]:
    """Verify minimum pixel width on exported PNG figures (FIG006)."""
    header = path.read_bytes()[:24]
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        return [{"code": "FIG006", "artifact": str(path), "line": 0, "message": "not a valid PNG file"}]
    width, height = struct.unpack(">II", header[16:24])
    if width < min_width:
        return [{"code": "FIG006", "artifact": str(path), "line": 0, "message": f"PNG width {width}px < {min_width}px ({width}x{height})"}]
    return []


def _svg_local_tag(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def _parse_svg_float(val: str | None) -> float | None:
    if not val:
        return None
    m = re.match(r"^\s*([+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)\s*(px|pt)?\s*$", val)
    if not m:
        return None
    num = float(m.group(1))
    if not math.isfinite(num):
        return None
    if m.group(2) == "pt":
        return num * (96.0 / 72.0)
    return num


def _parse_font_shorthand(font_val: str | None) -> tuple[str | None, str | None]:
    """Extract (font_size_token, font_family_tail) from CSS shorthand `font:`."""
    if not font_val:
        return None, None
    m = re.match(
        r"^\s*(?:(?:italic|oblique|normal|small-caps|bold|bolder|lighter|[1-9]00)\s+)*"
        r"(\d+(?:\.\d+)?|\.\d+)(px|pt)(?:/\S+)?\s+(.+)$",
        font_val.strip(),
        re.IGNORECASE,
    )
    if not m:
        return None, None
    return f"{m.group(1)}{m.group(2)}", m.group(3)


def _parse_inline_style(style_attr: str | None) -> dict[str, str]:
    props: dict[str, str] = {}
    if not style_attr:
        return props
    for decl in style_attr.split(";"):
        if ":" in decl:
            k, v = decl.split(":", 1)
            key = k.strip().lower()
            val = v.strip()
            props[key] = val
            if key == "font":
                fs_tok, ff_tok = _parse_font_shorthand(val)
                if fs_tok:
                    props["font-size"] = fs_tok
                if ff_tok:
                    props["font-family"] = ff_tok
    return props


def _parse_svg_css(root: ET.Element) -> dict[str, dict[str, str]]:
    rules: dict[str, dict[str, str]] = {}
    for elem in root.iter():
        if _svg_local_tag(elem.tag) != "style":
            continue
        css_text = "".join(elem.itertext())
        for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css_text):
            props = _parse_inline_style(body)
            for s in sel.split(","):
                key = s.strip()
                if key:
                    rules.setdefault(key, {}).update(props)
    return rules


def _resolve_elem_props(
    elem: ET.Element,
    inherited: dict[str, str],
    css_rules: dict[str, dict[str, str]],
    include_base: bool = False,
) -> dict[str, str]:
    """Resolve SVG styling using spec cascade: inherited -> tag -> attr -> .class -> inline style."""
    merged = dict(inherited)
    tag = _svg_local_tag(elem.tag)
    if include_base:
        merged.update(css_rules.get(tag, {}))
    for attr in ("font-size", "font-family", "text-anchor", "font"):
        if attr in elem.attrib and elem.attrib[attr].strip():
            merged[attr] = elem.attrib[attr].strip()
            if attr == "font":
                fs_tok, ff_tok = _parse_font_shorthand(elem.attrib[attr])
                if fs_tok:
                    merged["font-size"] = fs_tok
                if ff_tok:
                    merged["font-family"] = ff_tok
    for cls in (elem.attrib.get("class") or "").split():
        merged.update(css_rules.get(f".{cls}", {}))
    merged.update(_parse_inline_style(elem.attrib.get("style")))
    return merged


AffineMatrix = tuple[float, float, float, float, float, float]
IDENTITY_MATRIX: AffineMatrix = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def _mat_mul(m1: AffineMatrix, m2: AffineMatrix) -> AffineMatrix:
    a1, b1, c1, d1, e1, f1 = m1
    a2, b2, c2, d2, e2, f2 = m2
    return (
        a1 * a2 + c1 * b2,
        b1 * a2 + d1 * b2,
        a1 * c2 + c1 * d2,
        b1 * c2 + d1 * d2,
        a1 * e2 + c1 * f2 + e1,
        b1 * e2 + d1 * f2 + f1,
    )


def _apply_matrix(m: AffineMatrix, x: float, y: float) -> tuple[float, float]:
    a, b, c, d, e, f = m
    return a * x + c * y + e, b * x + d * y + f


def _transform_bbox(m: AffineMatrix, x1: float, y1: float, x2: float, y2: float) -> tuple[float, float, float, float]:
    pts = [
        _apply_matrix(m, x1, y1),
        _apply_matrix(m, x2, y1),
        _apply_matrix(m, x1, y2),
        _apply_matrix(m, x2, y2),
    ]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def _parse_svg_transform(transform: str | None) -> tuple[AffineMatrix, bool]:
    """Parse translate/scale/rotate/matrix SVG transforms; flag unsupported ops conservatively."""
    if not transform or not transform.strip():
        return IDENTITY_MATRIX, True
    mat = IDENTITY_MATRIX
    pattern = re.compile(r"([A-Za-z]+)\s*\(\s*([^)]*)\)")
    pos = 0
    for m in pattern.finditer(transform):
        between = transform[pos:m.start()].strip(" ,\t\r\n")
        if between:
            return mat, False
        pos = m.end()
        op = m.group(1).lower()
        nums: list[float] = []
        for tok in re.split(r"[\s,]+", m.group(2).strip()):
            if not tok:
                continue
            val = _parse_svg_float(tok)
            if val is None:
                return mat, False
            nums.append(val)
        if op == "translate":
            if not nums:
                return mat, False
            tx = nums[0]
            ty = nums[1] if len(nums) > 1 else 0.0
            mat = _mat_mul(mat, (1.0, 0.0, 0.0, 1.0, tx, ty))
        elif op == "scale":
            if not nums:
                return mat, False
            sx = nums[0]
            sy = nums[1] if len(nums) > 1 else sx
            mat = _mat_mul(mat, (sx, 0.0, 0.0, sy, 0.0, 0.0))
        elif op == "rotate":
            if not nums:
                return mat, False
            rad = math.radians(nums[0])
            cos_a, sin_a = math.cos(rad), math.sin(rad)
            cx = nums[1] if len(nums) > 2 else 0.0
            cy = nums[2] if len(nums) > 2 else 0.0
            ex = cx * (1.0 - cos_a) + cy * sin_a
            ey = cy * (1.0 - cos_a) - cx * sin_a
            mat = _mat_mul(mat, (cos_a, sin_a, -sin_a, cos_a, ex, ey))
        elif op == "matrix":
            if len(nums) != 6:
                return mat, False
            mat = _mat_mul(mat, (nums[0], nums[1], nums[2], nums[3], nums[4], nums[5]))
        else:
            return mat, False
    if transform[pos:].strip(" ,\t\r\n"):
        return mat, False
    return mat, True


def _estimate_svg_text_width(text: str, font_size: float, is_mono: bool = False) -> float:
    total = 0.0
    for ch in text:
        code = ord(ch)
        if code >= 0x2E80:
            total += 0.95
        elif is_mono:
            total += 0.60
        elif ch in " .,:;!|'`\"iIljtf":
            total += 0.34
        elif ch in "MW@#%&":
            total += 0.78
        else:
            total += 0.55
    return total * font_size


def _extract_svg_text_runs(
    elem: ET.Element,
    text_props: dict[str, str],
    css_rules: dict[str, dict[str, str]],
) -> tuple[list[tuple[str, float, float, float, str, float]], list[tuple[str, float, bool]]]:
    """Return (geom_runs, font_runs) where font_runs preserve each styled fragment unmerged."""
    raw_x = _parse_svg_float(elem.attrib.get("x")) or 0.0
    raw_y = _parse_svg_float(elem.attrib.get("y")) or 0.0
    has_child_elem = any(_svg_local_tag(c.tag) == "tspan" for c in elem)

    def _font_flags(props: dict[str, str], classes_str: str) -> tuple[float, bool, str, bool]:
        raw_fs = props.get("font-size")
        exp_fs = _parse_svg_float(raw_fs)
        fs = exp_fs if exp_fs is not None else 12.0
        anchor = (props.get("text-anchor") or "start").strip().lower()
        ff = props.get("font-family", "")
        cls_list = classes_str.split()
        is_mono = ("mono" in cls_list) or ("consolas" in ff.lower()) or ("monospace" in ff.lower())
        return fs, (exp_fs is not None), anchor, is_mono

    if not has_child_elem:
        content = "".join(elem.itertext()).strip()
        if not content:
            return [], []
        fs, has_fs, anchor, is_mono = _font_flags(text_props, elem.attrib.get("class") or "")
        w = _estimate_svg_text_width(content, fs, is_mono=is_mono)
        return [(content, raw_x, raw_y, fs, anchor, w)], [(content, fs, has_fs)]

    geom_runs: list[tuple[str, float, float, float, str, float]] = []
    font_runs: list[tuple[str, float, bool]] = []
    cur_x, cur_y = raw_x, raw_y

    def _append_piece(txt: str, fs: float, has_fs: bool, anchor: str, is_mono: bool, positioned: bool) -> None:
        stxt = txt.strip()
        if not stxt:
            return
        font_runs.append((stxt, fs, has_fs))
        pw = _estimate_svg_text_width(stxt, fs, is_mono=is_mono)
        if not positioned and geom_runs and abs(geom_runs[-1][2] - cur_y) < 1e-3:
            gtxt, gx, gy, gfs, ganch, gw = geom_runs[-1]
            geom_runs[-1] = (f"{gtxt} {stxt}", gx, gy, max(gfs, fs), ganch, gw + pw + fs * 0.3)
        else:
            geom_runs.append((stxt, cur_x, cur_y, fs, anchor, pw))

    t_fs, t_has_fs, t_anchor, t_mono = _font_flags(text_props, elem.attrib.get("class") or "")
    if elem.text:
        _append_piece(elem.text, t_fs, t_has_fs, t_anchor, t_mono, positioned=True)

    def _walk_children(parent: ET.Element, parent_props: dict[str, str], p_fs: float, p_has_fs: bool, p_anchor: str, p_mono: bool) -> None:
        nonlocal cur_x, cur_y
        for sub in parent:
            if _svg_local_tag(sub.tag) != "tspan":
                continue
            sub_props = _resolve_elem_props(sub, parent_props, css_rules, include_base=False)
            s_fs, s_has_fs, s_anchor, s_mono = _font_flags(sub_props, sub.attrib.get("class") or "")
            has_pos = any(a in sub.attrib for a in ("x", "y", "dx", "dy"))
            if "x" in sub.attrib:
                cur_x = _parse_svg_float(sub.attrib["x"].split()[0]) or 0.0
            if "y" in sub.attrib:
                cur_y = _parse_svg_float(sub.attrib["y"].split()[0]) or 0.0
            if "dx" in sub.attrib:
                cur_x += _parse_svg_float(sub.attrib["dx"].split()[0]) or 0.0
            if "dy" in sub.attrib:
                cur_y += _parse_svg_float(sub.attrib["dy"].split()[0]) or 0.0
            if sub.text:
                _append_piece(sub.text, s_fs, s_has_fs, s_anchor, s_mono, positioned=has_pos)
            _walk_children(sub, sub_props, s_fs, s_has_fs, s_anchor, s_mono)
            if sub.tail:
                _append_piece(sub.tail, p_fs, p_has_fs, p_anchor, p_mono, positioned=False)

    _walk_children(elem, text_props, t_fs, t_has_fs, t_anchor, t_mono)
    return geom_runs, font_runs


def _svg_length_pt(value: str | None, user_width: float) -> float:
    """An SVG width attribute in points; a bare number or an unknown unit counts as CSS px (0.75 pt)."""
    m = re.fullmatch(r"\s*([0-9]*\.?[0-9]+)\s*(px|pt|pc|in|cm|mm)?\s*", value or "")
    if not m:
        return user_width * 0.75
    unit = {"px": 0.75, None: 0.75, "pt": 1.0, "pc": 12.0, "in": 72.0, "cm": 72 / 2.54, "mm": 72 / 25.4}[m.group(2)]
    return float(m.group(1)) * unit


def lint_svg_file(path: Path, min_font_px: float = 6.5, min_pt: float | None = None,
                  print_width_in: float | None = None) -> list[dict[str, Any]]:
    """Check SVG root/viewBox (FIG010), node overlap, text clipping and micro-font (FIG011), and text size at the
    printed width (FIG012): the viewBox width is mapped onto --print-width, or onto at most 7 in without it."""
    text = path.read_text(encoding="utf-8", errors="replace")
    artifact = str(path)
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        return [{"code": "FIG010", "artifact": artifact, "line": 1, "message": f"invalid SVG XML: {exc}"}]

    if _svg_local_tag(root.tag) != "svg" or "viewBox" not in root.attrib:
        return [{"code": "FIG010", "artifact": artifact, "line": 1, "message": "SVG missing <svg> or viewBox attribute"}]

    vb_parts = [p for p in re.split(r"[\s,]+", root.attrib["viewBox"].strip()) if p]
    if len(vb_parts) != 4:
        return [{"code": "FIG010", "artifact": artifact, "line": 1, "message": "SVG viewBox must have 4 numbers"}]
    try:
        vb_x, vb_y, vb_w, vb_h = (float(p) for p in vb_parts)
    except ValueError:
        return [{"code": "FIG010", "artifact": artifact, "line": 1, "message": "SVG viewBox contains non-numeric bounds"}]
    if not all(math.isfinite(v) for v in (vb_x, vb_y, vb_w, vb_h)) or vb_w <= 0 or vb_h <= 0:
        return [{"code": "FIG010", "artifact": artifact, "line": 1, "message": "SVG viewBox dimensions must be finite and positive"}]

    findings: list[dict[str, Any]] = []
    css_rules = _parse_svg_css(root)
    node_boxes: list[tuple[str, float, float, float, float]] = []
    text_sizes: list[tuple[str, float]] = []

    def walk(
        elem: ET.Element,
        parent_mat: AffineMatrix,
        parent_supported: bool,
        inherited_props: dict[str, str],
        container_box: tuple[str, float, float, float, float] | None,
        in_defs: bool,
    ) -> None:
        tag = _svg_local_tag(elem.tag)
        if tag == "defs":
            in_defs = True
        local_mat, local_ok = _parse_svg_transform(elem.attrib.get("transform"))
        cur_mat = _mat_mul(parent_mat, local_mat)
        cur_ok = parent_supported and local_ok

        cur_props = _resolve_elem_props(elem, inherited_props, css_rules, include_base=(tag in {"text", "tspan"}))

        local_box = container_box
        if not in_defs and tag == "g":
            for child in elem:
                if _svg_local_tag(child.tag) == "rect" and child.attrib.get("data-node-box") == "true":
                    c_mat, c_ok = _parse_svg_transform(child.attrib.get("transform"))
                    if cur_ok and c_ok:
                        rx = _parse_svg_float(child.attrib.get("x")) or 0.0
                        ry = _parse_svg_float(child.attrib.get("y")) or 0.0
                        rw = _parse_svg_float(child.attrib.get("width")) or 0.0
                        rh = _parse_svg_float(child.attrib.get("height")) or 0.0
                        nid = child.attrib.get("data-node-id") or elem.attrib.get("id") or "node"
                        if rw > 0 and rh > 0:
                            bx1, by1, bx2, by2 = _transform_bbox(_mat_mul(cur_mat, c_mat), rx, ry, rx + rw, ry + rh)
                            local_box = (nid, bx1, by1, bx2, by2)
                    break

        if not in_defs and tag == "rect" and elem.attrib.get("data-node-box") == "true" and cur_ok:
            rx = _parse_svg_float(elem.attrib.get("x")) or 0.0
            ry = _parse_svg_float(elem.attrib.get("y")) or 0.0
            rw = _parse_svg_float(elem.attrib.get("width")) or 0.0
            rh = _parse_svg_float(elem.attrib.get("height")) or 0.0
            nid = elem.attrib.get("data-node-id") or f"node_{len(node_boxes)}"
            if rw > 0 and rh > 0:
                bx1, by1, bx2, by2 = _transform_bbox(cur_mat, rx, ry, rx + rw, ry + rh)
                node_boxes.append((nid, bx1, by1, bx2, by2))

        if not in_defs and tag == "text":
            geom_runs, font_runs = _extract_svg_text_runs(elem, cur_props, css_rules)
            scale_x = math.hypot(cur_mat[0], cur_mat[1]) if cur_ok else 1.0
            scale_y = math.hypot(cur_mat[2], cur_mat[3]) if cur_ok else 1.0
            scale_eff = min(scale_x, scale_y) if cur_ok else 1.0
            for frag, fs, has_fs in font_runs:
                eff_fs = fs * (scale_eff if scale_eff > 1e-6 else 1.0)
                text_sizes.append((frag, eff_fs))
                if has_fs and eff_fs < min_font_px:
                    findings.append({
                        "code": "FIG011",
                        "artifact": artifact,
                        "line": 0,
                        "message": f"SVG micro-font text {frag!r} ({eff_fs:g} px < {min_font_px:g} px floor)",
                    })
            if cur_ok:
                for content, lx, ly, fs, anchor, est_w in geom_runs:
                    if anchor == "middle":
                        lx1, lx2 = lx - est_w / 2.0, lx + est_w / 2.0
                    elif anchor == "end":
                        lx1, lx2 = lx - est_w, lx
                    else:
                        lx1, lx2 = lx, lx + est_w
                    ly1, ly2 = ly - fs * 0.85, ly + fs * 0.25

                    tx1, ty1, tx2, ty2 = _transform_bbox(cur_mat, lx1, ly1, lx2, ly2)

                    if tx1 < vb_x - 2.0 or tx2 > vb_x + vb_w + 2.0 or ty1 < vb_y - 2.0 or ty2 > vb_y + vb_h + 2.0:
                        findings.append({
                            "code": "FIG011",
                            "artifact": artifact,
                            "line": 0,
                            "message": f"SVG text clipped outside viewBox bounds: {content!r}",
                        })

                    if local_box is not None:
                        nid, bx1, by1, bx2, by2 = local_box
                        if tx1 < bx1 - 2.0 or tx2 > bx2 + 2.0 or ty1 < by1 - 2.0 or ty2 > by2 + 2.0:
                            findings.append({
                                "code": "FIG011",
                                "artifact": artifact,
                                "line": 0,
                                "message": f"SVG text {content!r} overflows node container {nid!r}",
                            })
            return

        for child in elem:
            walk(child, cur_mat, cur_ok, cur_props, local_box, in_defs)

    walk(root, IDENTITY_MATRIX, True, {}, None, False)

    for i in range(len(node_boxes)):
        id_a, ax1, ay1, ax2, ay2 = node_boxes[i]
        for j in range(i + 1, len(node_boxes)):
            id_b, bx1, by1, bx2, by2 = node_boxes[j]
            if min(ax2, bx2) - max(ax1, bx1) > 2.0 and min(ay2, by2) - max(ay1, by1) > 2.0:
                findings.append({
                    "code": "FIG011",
                    "artifact": artifact,
                    "line": 0,
                    "message": f"overlapping node containers: {id_a!r} and {id_b!r}",
                })

    floor = PRINT_MIN_PT if min_pt is None else min_pt
    own_pt = _svg_length_pt(root.attrib.get("width"), vb_w)
    target_pt = _print_target_pt(own_pt, print_width_in)
    small: dict[float, list[str]] = {}
    for frag, size in text_sizes:
        printed = round(size * target_pt / vb_w, 1)
        if printed < floor:
            small.setdefault(printed, []).append(frag)
    findings.extend(_small_text_findings("FIG012", artifact, "", small, floor, f"{own_pt / 72:.1f}-in", target_pt))
    return findings


PRINT_MIN_PT = 6.0
DEFAULT_MAX_PRINT_WIDTH_IN = 7.0
DRAWIO_DEFAULT_FONT_PX = 11.0  # draw.io's smaller built-in default, used when a cell sets no fontSize
DRAWIO_MAX_INFLATED_BYTES = 50_000_000
HTML_FONT_SIZE_RE = re.compile(r"font-size\s*:\s*([0-9]+(?:\.[0-9]+)?)\s*px", re.IGNORECASE)
HTML_TAG_RE = re.compile(r"<[^>]+>")


def _print_target_pt(own_width_pt: float, print_width_in: float | None) -> float:
    """Width in points at which the figure will be printed."""
    if print_width_in is not None:
        return print_width_in * 72.0
    return min(own_width_pt, DEFAULT_MAX_PRINT_WIDTH_IN * 72.0)


def _small_text_findings(code: str, artifact: str, where: str, small: dict[float, list[str]],
                         min_pt: float, own_width: str, target_pt: float) -> list[dict[str, Any]]:
    """One finding per printed size below the floor, smallest first, with a count and an example."""
    findings = []
    for printed in sorted(small):
        texts = small[printed]
        findings.append({
            "code": code, "artifact": artifact, "line": 0,
            "message": (f"{where}{len(texts)} text item(s) print at {printed:.1f} pt (< {min_pt:g} pt) when the "
                        f"{own_width}-wide figure is printed {target_pt / 72.0:.1f} in wide, e.g. {texts[0][:40]!r}"),
        })
    return findings


def lint_pdf_file(path: Path, min_pt: float = PRINT_MIN_PT, print_width_in: float | None = None,
                  skipped: list[str] | None = None) -> list[dict[str, Any]]:
    """Inspect PDF figures for Type 3 fonts (FIG010) and text size at the printed width (FIG012, needs PyMuPDF)."""
    raw = path.read_bytes()
    findings: list[dict[str, Any]] = []
    if not raw.startswith(b"%PDF-"):
        return [{"code": "FIG010", "artifact": str(path), "line": 0, "message": "not a valid PDF file"}]
    has_raw_type3 = b"/Type3" in raw
    try:
        import pymupdf  # optional print-geometry check
    except ImportError:
        if skipped is not None:
            skipped.append(f"FIG012 printed text size not checked for {path}: PyMuPDF is not importable")
        if has_raw_type3:
            findings.append({
                "code": "FIG010", "artifact": str(path), "line": 0,
                "message": "PDF contains /Type3 fonts; export with pdf.fonttype=42 (TrueType)",
            })
        return findings
    try:
        doc = pymupdf.open(str(path))
    except Exception as exc:
        extra = " and /Type3 marker" if has_raw_type3 else ""
        findings.append({
            "code": "FIG010", "artifact": str(path), "line": 0,
            "message": f"corrupt or unreadable PDF{extra}: {exc}",
        })
        return findings
    try:
        if len(doc) == 0:
            findings.append({
                "code": "FIG010", "artifact": str(path), "line": 0,
                "message": "PDF contains zero pages",
            })
            return findings
        page = doc[0]
        saw_type3 = False
        for font_info in page.get_fonts():
            if len(font_info) > 3 and str(font_info[2]).lower() == "type3":
                saw_type3 = True
                findings.append({
                    "code": "FIG010", "artifact": str(path), "line": 0,
                    "message": f"embedded Type3 font {font_info[3]!r}; set pdf.fonttype=42",
                })
        if has_raw_type3 and not saw_type3:
            findings.append({
                "code": "FIG010", "artifact": str(path), "line": 0,
                "message": "PDF contains /Type3 fonts; export with pdf.fonttype=42 (TrueType)",
            })
        own_pt = float(page.rect.width)
        target_pt = _print_target_pt(own_pt, print_width_in)
        scale = target_pt / own_pt if own_pt > 0 else 1.0
        small: dict[float, list[str]] = {}
        blocks = page.get_text("dict").get("blocks", [])
        for blk in blocks:
            for ln in blk.get("lines", []):
                for span in ln.get("spans", []):
                    text = span.get("text", "").strip()
                    printed = round(float(span.get("size", 10.0)) * scale, 1)
                    if text and printed < min_pt:
                        small.setdefault(printed, []).append(text)
        findings.extend(_small_text_findings("FIG012", str(path), "", small, min_pt,
                                             f"{own_pt / 72.0:.1f}-in", target_pt))
    finally:
        doc.close()
    return findings


def _local_tag(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _drawio_pages(path: Path) -> list[tuple[str, ET.Element]]:
    """Return (page name, mxGraphModel) pairs, inflating compressed draw.io pages."""
    root = ET.parse(path).getroot()
    if _local_tag(root.tag) == "mxGraphModel":
        return [("page 1", root)]
    pages = []
    for i, diagram in enumerate(el for el in root.iter() if _local_tag(el.tag) == "diagram"):
        name = diagram.get("name") or f"page {i + 1}"
        model = next((el for el in diagram if _local_tag(el.tag) == "mxGraphModel"), None)
        if model is None and (diagram.text or "").strip():
            inflater = zlib.decompressobj(-15)
            xml = inflater.decompress(base64.b64decode(diagram.text.strip()), DRAWIO_MAX_INFLATED_BYTES)
            if inflater.unconsumed_tail:
                raise ValueError(f"compressed page {name!r} inflates past {DRAWIO_MAX_INFLATED_BYTES} bytes")
            model = ET.fromstring(unquote(xml.decode("utf-8")))
        if model is not None:
            pages.append((name, model))
    return pages


def _num(value: str | None) -> float:
    """A draw.io coordinate as a number; missing or non-numeric values count as 0."""
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def _style_dict(style: str) -> dict[str, str]:
    out = {}
    for part in style.split(";"):
        if "=" in part:
            key, val = part.split("=", 1)
            out[key.strip()] = val.strip()
    return out


def _drawio_cells(model: ET.Element) -> dict[str, dict[str, Any]]:
    cells: dict[str, dict[str, Any]] = {}
    for el in model.iter():
        tag = _local_tag(el.tag)
        if tag in ("object", "UserObject"):
            cell = next((c for c in el if _local_tag(c.tag) == "mxCell"), None)
            cid, label = el.get("id"), el.get("label", "")
        elif tag == "mxCell" and el.get("id"):
            cell, cid, label = el, el.get("id"), el.get("value", "")
        else:
            continue
        if cell is None or cid is None:
            continue
        geo = next((g for g in cell if _local_tag(g.tag) == "mxGeometry"), None)
        box = {k: _num(geo.get(k)) for k in ("x", "y", "width", "height")} if geo is not None else None
        points = [(_num(pt.get("x")), _num(pt.get("y")))
                  for pt in (geo.iter() if geo is not None else []) if _local_tag(pt.tag) == "mxPoint"]
        cells[cid] = {
            "label": label or "", "style": _style_dict(cell.get("style", "")), "parent": cell.get("parent"),
            "vertex": cell.get("vertex") == "1", "edge": cell.get("edge") == "1",
            "visible": cell.get("visible", "1") != "0",
            "relative": geo is not None and geo.get("relative") == "1", "box": box, "points": points,
        }
    return cells


def _drawio_offset(cells: dict[str, dict[str, Any]], cid: str | None, seen: set[str] | None = None) -> tuple[float, float]:
    """Absolute offset of a cell's coordinate frame: the sum of its vertex ancestors' positions."""
    seen = seen or set()
    cell = cells.get(cid or "")
    if cell is None or cid in seen or not cell["vertex"] or cell["box"] is None or cell["relative"]:
        return (0.0, 0.0)
    seen.add(cid)
    px, py = _drawio_offset(cells, cell["parent"], seen)
    return (px + cell["box"]["x"], py + cell["box"]["y"])


def lint_drawio_file(path: Path, min_pt: float = PRINT_MIN_PT, print_width_in: float | None = None,
                     skipped: list[str] | None = None) -> list[dict[str, Any]]:
    """Check text size at the printed width in a draw.io file (FIG012), page by page."""
    try:
        pages = _drawio_pages(path)
    except (ET.ParseError, ValueError, UnicodeDecodeError, zlib.error) as exc:
        return [{"code": "FIG012", "artifact": str(path), "line": 0, "message": f"unreadable draw.io file: {exc}"}]
    if not pages:
        if skipped is not None:
            skipped.append(f"FIG012 printed text size not checked for {path}: no diagram pages found")
        return []
    findings: list[dict[str, Any]] = []
    for name, model in pages:
        cells = _drawio_cells(model)
        xs: list[float] = []
        for cid, cell in cells.items():
            ox, oy = _drawio_offset(cells, cell["parent"])
            if cell["vertex"] and cell["box"] and not cell["relative"] and cell["visible"]:
                box = cell["box"]
                if box["width"] > 0 and box["height"] > 0:
                    span = box["width"]
                    if cell["style"].get("rotation", "0").lstrip("-") in ("90", "270"):
                        span = box["height"]  # a quarter-turned label spans its height horizontally
                    left = ox + box["x"] + (box["width"] - span) / 2
                    xs += [left, left + span]
            if cell["edge"] and cell["visible"]:
                xs += [ox + x for x, _ in cell["points"]]
        width_px = max(xs) - min(xs) if xs else 0.0
        if width_px <= 0:
            if skipped is not None:
                skipped.append(f"FIG012 printed text size not checked for {path} ({name}): no drawn shapes found")
            continue
        target_pt = _print_target_pt(width_px * 0.75, print_width_in)
        scale = target_pt / width_px
        small: dict[float, list[str]] = {}
        for cell in cells.values():
            label = cell["label"]
            style = cell["style"]
            is_html = style.get("html") == "1"
            text = HTML_TAG_RE.sub(" ", label) if is_html else label
            if not cell["visible"] or style.get("noLabel") == "1" or not text.strip():
                continue
            inline = [float(v) for v in HTML_FONT_SIZE_RE.findall(label)] if is_html else []
            try:
                font_px = min(inline) if inline else float(style.get("fontSize", DRAWIO_DEFAULT_FONT_PX))
            except ValueError:
                continue
            printed = round(font_px * scale, 1)
            if printed < min_pt:
                small.setdefault(printed, []).append(" ".join(text.split()))
        findings.extend(_small_text_findings("FIG012", str(path), f"{name}: ", small, min_pt,
                                             f"{width_px:.0f}-px", target_pt))
    return findings


def audit_single_path(
    path: Path,
    *,
    min_width: int = 900,
    min_print_pt: float = PRINT_MIN_PT,
    print_width_in: float | None = None,
) -> tuple[list[dict[str, Any]], list[str]]:
    """Run applicable preflight checks for one artifact path."""
    findings: list[dict[str, Any]] = []
    skipped: list[str] = []
    sfx = path.suffix.lower()
    if sfx == ".py":
        findings.extend(lint_python_script(path))
    elif sfx == ".png":
        findings.extend(lint_png_file(path, min_width=min_width))
    elif sfx == ".svg":
        findings.extend(lint_svg_file(path, min_pt=min_print_pt, print_width_in=print_width_in))
    elif sfx == ".pdf":
        findings.extend(lint_pdf_file(path, min_print_pt, print_width_in, skipped))
    elif sfx == ".drawio":
        findings.extend(lint_drawio_file(path, min_print_pt, print_width_in, skipped))
    else:
        skipped.append(f"{path}: no checks for {sfx or 'files without a suffix'}")
    return findings, skipped


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--min-width", type=int, default=900)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--print-width", type=float, default=None, metavar="INCHES",
                        help="width the figure will be printed at (e.g. 3.5 or 7); default: own width, at most 7 in")
    parser.add_argument("--min-print-pt", type=float, default=PRINT_MIN_PT,
                        help=f"smallest allowed printed text size in pt (default {PRINT_MIN_PT:g})")
    args = parser.parse_args()
    if args.print_width is not None and args.print_width <= 0:
        parser.error("--print-width must be positive")

    findings: list[dict[str, Any]] = []
    skipped: list[str] = []
    for p in args.paths:
        f_items, s_items = audit_single_path(
            p, min_width=args.min_width, min_print_pt=args.min_print_pt, print_width_in=args.print_width
        )
        findings.extend(f_items)
        skipped.extend(s_items)

    if args.json:
        print(json.dumps({"status": "PASS" if not findings else "FINDINGS", "findings": findings,
                          "skipped": skipped}, indent=2))
    else:
        note = f" ({len(skipped)} check(s) skipped)" if skipped else ""
        print(f"{'PASS' if not findings else 'FINDINGS'}: {len(findings)} finding(s){note}")
        for f in findings:
            print(f"{f['code']}: {f['message']} ({f['artifact']}:{f['line']})")
        for s in skipped:
            print(f"SKIPPED: {s}")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
