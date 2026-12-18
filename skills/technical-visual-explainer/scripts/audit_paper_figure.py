#!/usr/bin/env python3
"""Internal preflight auditor for generated plot scripts, PNGs, SVGs, and PDFs.

Checks AST rules FIG001-FIG003 and FIG007-FIG009 (.py), minimum raster pixel
width FIG006 (PNG), explicit viewBox bounds FIG010 (SVG), and Type 3 bitmap font /
optional PyMuPDF print geometry checks FIG010 (PDF). Rules FIG004-FIG005
(manuscript prose/caption cross-checks) live in academic-writing-skills.
Implemented cleanly under MIT.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import struct
from pathlib import Path
from typing import Any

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


def lint_svg_file(path: Path) -> list[dict[str, Any]]:
    """Check SVG root header and viewBox declaration (FIG010)."""
    text = path.read_text(encoding="utf-8", errors="replace")
    if "<svg" not in text or "viewBox=" not in text:
        return [{"code": "FIG010", "artifact": str(path), "line": 1, "message": "SVG missing <svg> or viewBox attribute"}]
    return []


def lint_pdf_file(path: Path, min_pt: float = 4.5) -> list[dict[str, Any]]:
    """Inspect exported PDF figures for Type 3 fonts and optional PyMuPDF print geometry checks (FIG010)."""
    raw = path.read_bytes()
    findings: list[dict[str, Any]] = []
    if not raw.startswith(b"%PDF-"):
        return [{"code": "FIG010", "artifact": str(path), "line": 0, "message": "not a valid PDF file"}]
    has_raw_type3 = b"/Type3" in raw
    try:
        import pymupdf  # optional print-geometry check
    except ImportError:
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
        blocks = page.get_text("dict").get("blocks", [])
        for blk in blocks:
            for ln in blk.get("lines", []):
                for span in ln.get("spans", []):
                    if span.get("text", "").strip() and float(span.get("size", 10.0)) < min_pt:
                        findings.append({
                            "code": "FIG010", "artifact": str(path), "line": 0,
                            "message": f"PDF text {span['text']!r} size {span['size']:.1f} pt < {min_pt:.1f} pt floor",
                        })
    finally:
        doc.close()
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--min-width", type=int, default=900)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    findings: list[dict[str, Any]] = []
    for p in args.paths:
        sfx = p.suffix.lower()
        if sfx == ".py":
            findings.extend(lint_python_script(p))
        elif sfx == ".png":
            findings.extend(lint_png_file(p, min_width=args.min_width))
        elif sfx == ".svg":
            findings.extend(lint_svg_file(p))
        elif sfx == ".pdf":
            findings.extend(lint_pdf_file(p))

    if args.json:
        print(json.dumps({"status": "PASS" if not findings else "FINDINGS", "findings": findings}, indent=2))
    else:
        print(f"{'PASS' if not findings else 'FINDINGS'}: {len(findings)} finding(s)")
        for f in findings:
            print(f"{f['code']}: {f['message']} ({f['artifact']}:{f['line']})")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
