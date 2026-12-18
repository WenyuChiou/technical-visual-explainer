"""Clean-room MIT publication figure kit for domain-separated scientific plots.

Architectural inspirations: xzx34/PaperDraw (printed slot sizing, visual layering,
better-direction axis labels), ChenLiu-1996/figures4papers (high-contrast top-venue
statistical charts), and garrettj403/SciencePlots (minimalist stylesheets).
Implemented 100% from scratch under the MIT License.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

import matplotlib.pyplot as plt
import numpy as np

STYLE_PATH = Path(__file__).resolve().parents[1] / "assets" / "publication_clean.mplstyle"

PALETTE: dict[str, str] = {
    "charcoal": "#2D3136",
    "ink": "#1A1D21",
    "blue": "#0072B2",
    "vermilion": "#D55E00",
    "teal": "#009E73",
    "purple": "#7A5195",
    "gold": "#E69F00",
    "slate": "#6C757D",
    "sky": "#56B4E9",
}

SLOT_WIDTHS_IN: dict[str, float] = {
    "single_col": 3.45,
    "double_col": 7.05,
    "showcase": 11.2,
}

DOMAIN_PROFILES: dict[str, dict[str, Any]] = {
    "earth-hydro-engineering": {
        "panel_style": "paren_lower",
        "boxed": False,
        "tick_direction": "out",
        "palette": [PALETTE["charcoal"], PALETTE["blue"], PALETTE["vermilion"], PALETTE["teal"]],
    },
    "cs-ai-ml": {
        "panel_style": "paren_lower",
        "boxed": False,
        "tick_direction": "out",
        "palette": [PALETTE["blue"], PALETTE["vermilion"], PALETTE["teal"], PALETTE["purple"]],
    },
    "nature-science-cell": {
        "panel_style": "bold_lower",
        "boxed": False,
        "tick_direction": "out",
        "palette": [PALETTE["charcoal"], PALETTE["blue"], PALETTE["vermilion"], PALETTE["teal"]],
    },
    "science-cell": {
        "panel_style": "bold_upper",
        "boxed": False,
        "tick_direction": "out",
        "palette": [PALETTE["charcoal"], PALETTE["blue"], PALETTE["vermilion"], PALETTE["teal"]],
    },
    "social-psychometrics-apa": {
        "panel_style": "paren_lower",
        "boxed": False,
        "tick_direction": "out",
        "palette": [PALETTE["vermilion"], PALETTE["blue"], PALETTE["teal"], PALETTE["slate"]],
    },
}

_LOCALE_FONTS: dict[str, list[str]] = {
    "en": ["Arial", "DejaVu Sans", "Liberation Sans"],
    "zh-tw": ["Microsoft JhengHei", "Noto Sans TC", "Noto Sans CJK TC", "Noto Sans CJK JP", "WenQuanYi Zen Hei", "PingFang TC", "DejaVu Sans"],
    "zh-cn": ["Microsoft YaHei", "SimHei", "Noto Sans SC", "Noto Sans CJK SC", "Noto Sans CJK JP", "WenQuanYi Zen Hei", "DejaVu Sans"],
}


def apply_domain_style(domain: str = "earth-hydro-engineering", locale: str = "en") -> dict[str, Any]:
    """Apply publication stylesheet plus domain profile and safe trilingual fonts."""
    if domain not in DOMAIN_PROFILES:
        raise ValueError(f"Unsupported domain profile {domain!r}; expected one of {sorted(DOMAIN_PROFILES)}")
    plt.style.use(str(STYLE_PATH))
    key = locale.strip().lower().replace("_", "-")
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = _LOCALE_FONTS.get(key, _LOCALE_FONTS["en"])
    plt.rcParams["axes.unicode_minus"] = False
    profile = DOMAIN_PROFILES[domain]
    plt.rcParams["xtick.direction"] = profile["tick_direction"]
    plt.rcParams["ytick.direction"] = profile["tick_direction"]
    return profile


def format_panel_tag(tag: str | int, *, style: str = "paren_lower", domain: str | None = None) -> str:
    """Format a panel identifier consistently according to domain or explicit style."""
    if domain is not None:
        if domain not in DOMAIN_PROFILES:
            raise ValueError(f"Unsupported domain {domain!r}")
        style = DOMAIN_PROFILES[domain]["panel_style"]
    if isinstance(tag, int):
        if tag < 0 or tag > 25:
            raise ValueError(f"Panel index out of range: {tag}")
        letter = chr(ord("a") + tag)
    else:
        cleaned = tag.strip().strip("()")
        if len(cleaned) != 1 or not cleaned.isalpha():
            return tag.strip()
        letter = cleaned
    if style == "paren_lower":
        return f"({letter.lower()})"
    if style == "bold_lower":
        return letter.lower()
    if style == "bold_upper":
        return letter.upper()
    raise ValueError(f"Unsupported panel style {style!r}")


def style_open_axes(ax: Any, *, boxed: bool = False, tick_labelsize: float = 12.5) -> Any:
    """Apply crisp Open L-axes (or boxed axes when explicitly required by a venue)."""
    ax.grid(False)
    for side in ("top", "right"):
        ax.spines[side].set_visible(boxed)
        if boxed:
            ax.spines[side].set_linewidth(1.1)
            ax.spines[side].set_color(PALETTE["charcoal"])
    for side in ("bottom", "left"):
        ax.spines[side].set_visible(True)
        ax.spines[side].set_linewidth(1.2)
        ax.spines[side].set_color(PALETTE["charcoal"])
    ax.tick_params(
        axis="both",
        which="major",
        direction="in" if boxed else "out",
        top=boxed,
        right=boxed,
        length=4.5,
        width=1.15,
        colors=PALETTE["charcoal"],
        labelsize=tick_labelsize,
    )
    ax.xaxis.label.set_color(PALETTE["ink"])
    ax.yaxis.label.set_color(PALETTE["ink"])
    return ax


def add_panel_label(
    ax: Any,
    tag: str | int,
    label: str | None = None,
    *,
    domain: str = "earth-hydro-engineering",
    style: str | None = None,
    x: float = -0.11,
    y: float = 1.06,
    fontsize: float = 14.5,
) -> Any:
    """Place a formatted panel tag ('(a)', 'a', or 'A') with optional concise facet title."""
    if style is None and domain not in DOMAIN_PROFILES:
        raise ValueError(f"Unsupported domain profile {domain!r}; expected one of {sorted(DOMAIN_PROFILES)}")
    eff_style = style or DOMAIN_PROFILES[domain]["panel_style"]
    formatted = format_panel_tag(tag, style=eff_style)
    text = f"{formatted} {label}" if label else formatted
    return ax.text(
        x,
        y,
        text,
        transform=ax.transAxes,
        fontsize=fontsize,
        fontweight="bold",
        color=PALETTE["ink"],
        va="bottom",
        ha="left",
    )


def axis_label_with_direction(name: str, unit: str | None = None, better: str | None = None) -> str:
    """Build clean axis labels like 'Discharge (m^3/s)' or 'Latency (ms) ↓'."""
    base = f"{name} ({unit})" if unit else name
    if better == "high":
        return f"{base} \u2191"
    if better == "low":
        return f"{base} \u2193"
    if better is not None:
        raise ValueError(f"Unsupported better direction {better!r}; expected 'high', 'low', or None")
    return base


def plot_trajectory_band(
    ax: Any,
    x: Sequence[float],
    y: Sequence[float],
    *,
    ci_low: Sequence[float] | None = None,
    ci_high: Sequence[float] | None = None,
    label: str | None = None,
    color: str = PALETTE["blue"],
    marker: str = "o",
    linestyle: str = "-",
    linewidth: float = 2.3,
    markersize: float = 7.2,
    band_alpha: float = 0.16,
    zorder: int = 3,
) -> Any:
    """Plot a curve with translucent uncertainty band and crisp white-haloed markers."""
    if ci_low is not None and ci_high is not None:
        ax.fill_between(x, ci_low, ci_high, color=color, alpha=band_alpha, linewidth=0, zorder=max(zorder - 1, 1))
    (line,) = ax.plot(
        x,
        y,
        label=label,
        color=color,
        marker=marker,
        linestyle=linestyle,
        linewidth=linewidth,
        markersize=markersize,
        markerfacecolor=color,
        markeredgecolor="#FFFFFF",
        markeredgewidth=1.35,
        zorder=zorder,
    )
    return line


def plot_split_violin(
    ax: Any,
    left_groups: Sequence[Sequence[float]],
    right_groups: Sequence[Sequence[float]],
    categories: Sequence[str],
    *,
    left_color: str = PALETTE["vermilion"],
    right_color: str = PALETTE["blue"],
    left_label: str = "Group A",
    right_label: str = "Group B",
    stars: Sequence[str] | None = None,
    y_star: float | None = None,
) -> None:
    """Render clean split-violin distributions across categories with optional significance markers."""
    if not (len(left_groups) == len(right_groups) == len(categories)):
        raise ValueError("left_groups, right_groups, and categories must have equal length")
    if stars is not None and len(stars) != len(categories):
        raise ValueError("stars must match len(categories)")
    positions = np.arange(len(categories), dtype=float)
    width = 0.38
    for idx, (lg, rg) in enumerate(zip(left_groups, right_groups)):
        pos = positions[idx]
        for vals, side, col, lbl in (
            (np.asarray(lg, dtype=float), -1, left_color, left_label if idx == 0 else None),
            (np.asarray(rg, dtype=float), 1, right_color, right_label if idx == 0 else None),
        ):
            parts = ax.violinplot([vals], positions=[pos], widths=width * 2, showmeans=False, showextrema=False)
            body = parts["bodies"][0]
            verts = body.get_paths()[0].vertices
            if side < 0:
                verts[:, 0] = np.minimum(verts[:, 0], pos - 0.015)
            else:
                verts[:, 0] = np.maximum(verts[:, 0], pos + 0.015)
            body.set_facecolor(col)
            body.set_edgecolor(col)
            body.set_alpha(0.42)
            body.set_linewidth(1.1)
            if lbl is not None:
                ax.bar(pos, 0.0, width=0.0, color=col, alpha=0.45, edgecolor=col, label=lbl)
            med = float(np.median(vals))
            q1, q3 = float(np.percentile(vals, 25)), float(np.percentile(vals, 75))
            x_off = pos + side * 0.14
            ax.plot([pos + side * 0.02, pos + side * 0.28], [med, med], color=col, linewidth=2.2, zorder=4)
            ax.plot([x_off, x_off], [q1, q3], color=col, linewidth=1.3, zorder=3)
    ax.set_xticks(positions)
    ax.set_xticklabels(categories)
    if stars is not None and y_star is not None:
        for pos, st in zip(positions, stars):
            is_ns = st.strip().lower() in {"n.s.", "ns"}
            ax.text(
                pos,
                y_star,
                st,
                ha="center",
                va="bottom",
                fontsize=12.0,
                fontweight="normal" if is_ns else "bold",
                color=PALETTE["slate"] if is_ns else PALETTE["ink"],
            )


def plot_pareto_frontier(
    ax: Any,
    xs: Sequence[float],
    ys: Sequence[float],
    names: Sequence[str],
    *,
    is_ours: Sequence[bool],
    offsets: Sequence[tuple[float, float]] | None = None,
) -> None:
    """Plot efficiency-vs-performance Pareto frontier with direct non-overlapping labels."""
    if not (len(xs) == len(ys) == len(names) == len(is_ours)):
        raise ValueError("xs, ys, names, and is_ours must have equal length")
    if offsets is not None and len(offsets) != len(names):
        raise ValueError("offsets must match len(names)")
    offsets = offsets or [(6.0, 6.0)] * len(names)
    ours_pts = [(x, y, n, off) for x, y, n, mine, off in zip(xs, ys, names, is_ours, offsets) if mine]
    base_pts = [(x, y, n, off) for x, y, n, mine, off in zip(xs, ys, names, is_ours, offsets) if not mine]
    if base_pts:
        ax.scatter(
            [p[0] for p in base_pts],
            [p[1] for p in base_pts],
            s=72,
            color=PALETTE["slate"],
            edgecolors="#FFFFFF",
            linewidths=1.3,
            zorder=3,
            label="Baselines",
        )
    if ours_pts:
        ax.scatter(
            [p[0] for p in ours_pts],
            [p[1] for p in ours_pts],
            s=115,
            marker="D",
            color=PALETTE["vermilion"],
            edgecolors="#FFFFFF",
            linewidths=1.5,
            zorder=5,
            label="Proposed",
        )
    for x, y, name, mine, (dx, dy) in zip(xs, ys, names, is_ours, offsets):
        ax.annotate(
            name,
            xy=(x, y),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=11.5,
            fontweight="bold" if mine else "normal",
            color=PALETTE["vermilion"] if mine else PALETTE["ink"],
        )


def plot_pathway_comparison(
    ax: Any,
    human_vals: Sequence[float],
    model_vals: Sequence[float],
    states: Sequence[str],
    labels: Sequence[str],
    *,
    color: str = PALETTE["blue"],
    lim: tuple[float, float] = (-0.6, 1.0),
) -> None:
    """Plot 1:1 standardized effect scatter encoding both/one/none significance states."""
    if not (len(human_vals) == len(model_vals) == len(states) == len(labels)):
        raise ValueError("human_vals, model_vals, states, and labels must have equal length")
    lo, hi = lim
    ax.axhspan(0, hi, xmin=0, xmax=(0 - lo) / (hi - lo), color="#F1F3F5", zorder=0)
    ax.axhspan(lo, 0, xmin=(0 - lo) / (hi - lo), xmax=1, color="#F1F3F5", zorder=0)
    ax.plot([lo, hi], [lo, hi], linestyle="--", linewidth=1.2, color=PALETTE["slate"], zorder=1)
    ax.axhline(0.0, linewidth=0.9, color=PALETTE["slate"], alpha=0.6, zorder=1)
    ax.axvline(0.0, linewidth=0.9, color=PALETTE["slate"], alpha=0.6, zorder=1)
    for hx, my, st, lbl in zip(human_vals, model_vals, states, labels):
        fillstyle = {"both": "full", "human": "left", "model": "right", "none": "none"}.get(st, "full")
        ax.plot(
            hx,
            my,
            marker="o",
            markersize=9.5,
            color=color,
            markerfacecolor=color,
            markerfacecoloralt="#FFFFFF",
            markeredgecolor=color,
            fillstyle=fillstyle,
            markeredgewidth=1.6,
            linestyle="none",
            zorder=4,
        )
        ax.annotate(lbl, xy=(hx, my), xytext=(6, 4), textcoords="offset points", fontsize=11.5, color=PALETTE["ink"])
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)


def export_figure(fig: Any, path: str | Path, *, dpi: int = 300, pad_inches: float = 0.14) -> Path:
    """Export publication-ready PNG or Type-42 PDF figure with crisp margins."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=dpi, bbox_inches="tight", pad_inches=pad_inches, facecolor="#FFFFFF")
    return out
