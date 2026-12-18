#!/usr/bin/env python3
"""Check that diagram role colors stay distinct for readers with and without color blindness.

Every pair of colors is compared in OKLab (distance x 100) as seen with normal vision
and as simulated for protanopia, deuteranopia and tritanopia (Machado, Oliveira and
Fernandes 2009, severity 1.0, applied in linear sRGB). All pairs are checked, because in
a diagram any two role colors can sit side by side.

A pair FAILS below 10 (normal vision) or 6 (any simulated color blindness): readers
will mix the two roles up. It gets a WARN below 15 or 8: the colors work only for large
filled areas that also carry a label or icon, not for thin lines or small dots. These
are starting values; change them with --fail-normal, --fail-cvd, --warn-normal and
--warn-cvd. Standard library only. Implemented cleanly under MIT.

Usage: python check_palette.py "#5F6B7A,#3B6FB6,#C9740A,#4E9A3E" [--json]
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import re
import sys

HEX_RE = re.compile(r"^#?([0-9a-fA-F]{6})$")

# Machado et al. (2009) simulation matrices, severity 1.0, for linear sRGB.
CVD_MATRICES = {
    "protan": ((0.152286, 1.052583, -0.204868),
               (0.114503, 0.786281, 0.099216),
               (-0.003882, -0.048116, 1.051998)),
    "deutan": ((0.367322, 0.860646, -0.227968),
               (0.280085, 0.672501, 0.047413),
               (-0.011820, 0.042940, 0.968881)),
    "tritan": ((1.255528, -0.076749, -0.178779),
               (-0.078411, 0.930809, 0.147602),
               (0.004733, 0.691367, 0.303900)),
}
VISIONS = ("normal", "protan", "deutan", "tritan")


def parse_hex(value: str) -> tuple[float, float, float]:
    m = HEX_RE.match(value.strip())
    if not m:
        raise ValueError(f"not a #RRGGBB color: {value!r}")
    h = m.group(1)
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))  # type: ignore[return-value]


def _to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _oklab(rgb_lin: tuple[float, float, float]) -> tuple[float, float, float]:
    r, g, b = rgb_lin
    l_ = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m_ = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s_ = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (math.copysign(abs(v) ** (1 / 3), v) for v in (l_, m_, s_))
    return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
            1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
            0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_)


def lab_as_seen(hex_color: str, vision: str) -> tuple[float, float, float]:
    lin = tuple(_to_linear(c) for c in parse_hex(hex_color))
    if vision != "normal":
        mat = CVD_MATRICES[vision]
        lin = tuple(min(1.0, max(0.0, sum(mat[i][j] * lin[j] for j in range(3)))) for i in range(3))
    return _oklab(lin)  # type: ignore[arg-type]


def check_palette(colors: list[str], fail_normal: float = 10.0, fail_cvd: float = 6.0,
                  warn_normal: float = 15.0, warn_cvd: float = 8.0) -> dict:
    for c in colors:
        parse_hex(c)
    if len(colors) < 2:
        raise ValueError("give at least two colors")
    pairs = []
    for a, b in itertools.combinations(colors, 2):
        dists = {}
        for vision in VISIONS:
            la, lb = lab_as_seen(a, vision), lab_as_seen(b, vision)
            dists[vision] = round(100 * math.dist(la, lb), 1)
        fails = [v for v in VISIONS if dists[v] < (fail_normal if v == "normal" else fail_cvd)]
        warns = [v for v in VISIONS if v not in fails and dists[v] < (warn_normal if v == "normal" else warn_cvd)]
        pairs.append({"pair": [a, b], "distance": dists, "fails": fails, "warns": warns})
    worst = {v: min(p["distance"][v] for p in pairs) for v in VISIONS}
    status = "FAIL" if any(p["fails"] for p in pairs) else "WARN" if any(p["warns"] for p in pairs) else "PASS"
    limits = {"fail_normal": fail_normal, "fail_cvd": fail_cvd, "warn_normal": warn_normal, "warn_cvd": warn_cvd}
    return {"status": status, "limits": limits, "worst": worst, "pairs": pairs}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("colors", help='comma-separated #RRGGBB colors, e.g. "#5F6B7A,#3B6FB6"')
    parser.add_argument("--fail-normal", type=float, default=10.0)
    parser.add_argument("--fail-cvd", type=float, default=6.0)
    parser.add_argument("--warn-normal", type=float, default=15.0)
    parser.add_argument("--warn-cvd", type=float, default=8.0)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        colors = [c.strip() for c in args.colors.split(",") if c.strip()]
        report = check_palette(colors, args.fail_normal, args.fail_cvd, args.warn_normal, args.warn_cvd)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        worst = ", ".join(f"{v} {d:g}" for v, d in report["worst"].items())
        print(f"{report['status']}: closest pair distance by vision: {worst}")
        for p in report["pairs"]:
            for kind, visions in (("too close", p["fails"]), ("close, needs a label or icon", p["warns"])):
                if visions:
                    d = ", ".join(f"{v} {p['distance'][v]:g}" for v in visions)
                    print(f"  {kind}: {p['pair'][0]} vs {p['pair'][1]} ({d})")
    return 1 if report["status"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
