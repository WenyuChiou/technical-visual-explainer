#!/usr/bin/env python3
"""Deterministic clean-room MIT generator for the 4 domain showcase figures in docs/assets/."""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "skills" / "technical-visual-explainer" / "scripts"
OUT_DIR = REPO_ROOT / "docs" / "assets"

sys.path.insert(0, str(SCRIPTS_DIR))
from paper_figure_kit import (  # noqa: E402
    PALETTE,
    add_panel_label,
    apply_domain_style,
    axis_label_with_direction,
    export_figure,
    plot_pareto_frontier,
    plot_pathway_comparison,
    plot_split_violin,
    plot_trajectory_band,
    style_open_axes,
)


def render_hydro_agu(out_path: Path) -> None:
    apply_domain_style("earth-hydro-engineering", "en")
    years = np.arange(2016, 2024)
    obs = np.array([42.0, 45.5, 48.2, 51.0, 54.6, 56.1, 58.3, 60.4])
    base = np.array([41.0, 42.2, 43.8, 45.1, 46.2, 47.0, 48.1, 49.0])
    base_se = np.array([2.1, 2.3, 2.4, 2.6, 2.8, 2.9, 3.0, 3.1])
    abm = np.array([41.8, 44.8, 47.5, 50.4, 53.8, 55.3, 57.2, 59.6])
    abm_se = np.array([1.9, 2.0, 2.1, 2.2, 2.4, 2.5, 2.5, 2.6])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.7), gridspec_kw={"width_ratios": [1.15, 1.0]})
    fig.subplots_adjust(wspace=0.35, top=0.80, bottom=0.17)

    style_open_axes(ax1)
    add_panel_label(ax1, "a", "Basin Trajectory", domain="earth-hydro-engineering", x=-0.13, y=1.06)
    plot_trajectory_band(ax1, years, obs, label="Gauge Obs.", color=PALETTE["charcoal"], marker="o", zorder=4)
    plot_trajectory_band(
        ax1, years, base, ci_low=base - 1.96 * base_se, ci_high=base + 1.96 * base_se,
        label="Baseline", color=PALETTE["blue"], marker="s", zorder=3,
    )
    plot_trajectory_band(
        ax1, years, abm, ci_low=abm - 1.96 * abm_se, ci_high=abm + 1.96 * abm_se,
        label="Coupled ABM", color=PALETTE["vermilion"], marker="D", linestyle="--", zorder=3,
    )
    ax1.set_xticks([2016, 2018, 2020, 2022])
    ax1.set_ylim(34, 68)
    ax1.set_xlabel("Water Year")
    ax1.set_ylabel(axis_label_with_direction("Peak Runoff Response", "%"))

    rng = np.random.default_rng(101)
    left = [rng.normal(2.9, 0.55, 80), rng.normal(3.0, 0.50, 80), rng.normal(2.7, 0.52, 80)]
    right = [rng.normal(3.7, 0.48, 80), rng.normal(3.8, 0.45, 80), rng.normal(2.9, 0.50, 80)]

    style_open_axes(ax2)
    add_panel_label(ax2, "b", "Regime Spread", domain="earth-hydro-engineering", x=-0.14, y=1.06)
    plot_split_violin(
        ax2, left, right, ["Risk", "Coping", "Norms"],
        left_color=PALETTE["vermilion"], right_color=PALETTE["blue"],
        left_label="High-Risk Tract", right_label="Low-Risk Tract",
        stars=["*", "*", "n.s."], y_star=5.05,
    )
    ax2.set_ylim(1.0, 5.55)
    ax2.set_yticks([1, 2, 3, 4, 5])
    ax2.set_ylabel("Normalized Response Index (-)")

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    fig.legend(
        h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, 0.99),
        ncol=5, frameon=False, fontsize=12.5, columnspacing=1.5,
    )
    export_figure(fig, out_path, dpi=220)
    plt.close(fig)


def render_cs_pareto(out_path: Path) -> None:
    apply_domain_style("cs-ai-ml", "en")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.7))
    fig.subplots_adjust(wspace=0.34, top=0.80, bottom=0.17)

    style_open_axes(ax1)
    add_panel_label(ax1, "a", "Efficiency Frontier", domain="cs-ai-ml", x=-0.12, y=1.06)
    lat = np.array([48.0, 39.5, 31.0, 27.5, 19.2, 14.5])
    acc = np.array([82.1, 84.4, 83.0, 86.1, 88.2, 85.8])
    names = ["RNN-Base", "SparseAttn", "LinFormer", "DenseTrans", "Ours-Full", "Ours-Lite"]
    ours = [False, False, False, False, True, True]
    offs = [(-16, -15), (7, 6), (-18, -15), (7, 6), (8, 5), (8, -6)]
    plot_pareto_frontier(ax1, lat, acc, names, is_ours=ours, offsets=offs)
    ax1.set_xlim(10, 56)
    ax1.set_ylim(79, 91)
    ax1.invert_xaxis()
    ax1.set_xlabel(axis_label_with_direction("Inference Latency", "ms", better="low"))
    ax1.set_ylabel(axis_label_with_direction("Test Accuracy", "%", better="high"))

    style_open_axes(ax2)
    add_panel_label(ax2, "b", "Seed Scaling (5 seeds)", domain="cs-ai-ml", x=-0.13, y=1.06)
    steps = np.array([10, 25, 50, 100, 200])
    m_base = np.array([71.0, 76.2, 79.8, 82.5, 84.1])
    s_base = np.array([1.4, 1.2, 1.0, 0.9, 0.8])
    m_ours = np.array([73.5, 79.6, 83.9, 86.8, 88.2])
    s_ours = np.array([1.2, 1.0, 0.8, 0.7, 0.6])
    plot_trajectory_band(
        ax2, steps, m_base, ci_low=m_base - 1.96 * s_base, ci_high=m_base + 1.96 * s_base,
        label="DenseTrans", color=PALETTE["slate"], marker="s",
    )
    plot_trajectory_band(
        ax2, steps, m_ours, ci_low=m_ours - 1.96 * s_ours, ci_high=m_ours + 1.96 * s_ours,
        label="Ours-Full", color=PALETTE["vermilion"], marker="o",
    )
    ax2.set_xticks([10, 50, 100, 150, 200])
    ax2.set_ylim(68, 92)
    ax2.set_xlabel("Training Budget (k steps)")
    ax2.set_ylabel(axis_label_with_direction("Test Accuracy", "%", better="high"))

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    fig.legend(
        h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, 0.99),
        ncol=4, frameon=False, fontsize=12.5, columnspacing=1.6,
    )
    export_figure(fig, out_path, dpi=220)
    plt.close(fig)


def render_nature_minimal(out_path: Path) -> None:
    apply_domain_style("nature-science-cell", "en")
    t = np.arange(0, 6)
    ctrl = np.array([0.12, 0.19, 0.27, 0.35, 0.42, 0.48])
    ctrl_ci = np.array([0.03, 0.035, 0.04, 0.042, 0.045, 0.046])
    trt = np.array([0.13, 0.25, 0.41, 0.56, 0.69, 0.78])
    trt_ci = np.array([0.028, 0.032, 0.036, 0.038, 0.04, 0.039])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.5), gridspec_kw={"width_ratios": [1.15, 0.95]})
    fig.subplots_adjust(wspace=0.35, top=0.80, bottom=0.17)

    style_open_axes(ax1)
    add_panel_label(ax1, "a", "Time Course", domain="nature-science-cell", x=-0.12, y=1.06)
    plot_trajectory_band(ax1, t, ctrl, ci_low=ctrl - ctrl_ci, ci_high=ctrl + ctrl_ci, label="Control", color=PALETTE["slate"], marker="o")
    plot_trajectory_band(ax1, t, trt, ci_low=trt - trt_ci, ci_high=trt + trt_ci, label="Treatment", color=PALETTE["teal"], marker="s")
    ax1.set_xticks(t)
    ax1.set_xticklabels([f"D{d}" for d in t])
    ax1.set_ylim(0.0, 0.92)
    ax1.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8])
    ax1.set_xlabel("Time (day)")
    ax1.set_ylabel("Activation Fraction")

    style_open_axes(ax2)
    add_panel_label(ax2, "b", "Day 5 Yield", domain="nature-science-cell", x=-0.14, y=1.06)
    rng = np.random.default_rng(7)
    xs = np.array([0.0, 1.0])
    means = np.array([0.48, 0.78])
    errs = np.array([0.046, 0.039])
    cols = [PALETTE["slate"], PALETTE["teal"]]
    for x0, mv, ev, col in zip(xs, means, errs, cols):
        ax2.bar(x0, mv, width=0.50, color=col, alpha=0.80, zorder=2)
        ax2.errorbar(x0, mv, yerr=ev, fmt="none", ecolor=PALETTE["ink"], elinewidth=1.4, capsize=4, zorder=4)
        pts = mv + rng.normal(0.0, 0.025, size=6)
        jit = rng.uniform(-0.12, 0.12, size=6)
        ax2.scatter(x0 + jit, pts, s=34, color=col, edgecolors="#FFFFFF", linewidths=1.0, zorder=5)
    ax2.set_xticks(xs)
    ax2.set_xticklabels(["Control", "Treatment"])
    ax2.set_xlim(-0.55, 1.55)
    ax2.set_ylim(0.0, 0.92)
    ax2.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8])
    ax2.set_ylabel("Activation Fraction")

    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, 0.98), ncol=2, frameon=False, fontsize=13.0)
    export_figure(fig, out_path, dpi=220)
    plt.close(fig)


def render_apa_pathway(out_path: Path) -> None:
    apply_domain_style("social-psychometrics-apa", "en")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.7), gridspec_kw={"width_ratios": [0.95, 1.25]})
    fig.subplots_adjust(wspace=0.34, top=0.80, bottom=0.17)

    style_open_axes(ax1)
    add_panel_label(ax1, "a", "Pathway Alignment", domain="social-psychometrics-apa", x=-0.13, y=1.06)
    hx = [-0.25, 0.30, 0.32, 0.04, 0.46, 0.15]
    my = [0.24, -0.14, 0.72, 0.03, 0.51, 0.18]
    states = ["both", "human", "both", "none", "both", "model"]
    lbls = ["P4", "P2", "P3", "P6", "P5", "P12"]
    plot_pathway_comparison(ax1, hx, my, states, lbls, color=PALETTE["blue"], lim=(-0.5, 0.9))
    ax1.set_xlabel(r"Human Survey $\beta$")
    ax1.set_ylabel(r"LLM Persona $\beta$")
    for lbl_st, fs in (("Both sig.", "full"), ("Human only", "left"), ("Both n.s.", "none")):
        ax1.plot([], [], marker="o", markersize=8.5, color=PALETTE["blue"], markerfacecolor=PALETTE["blue"],
                 markerfacecoloralt="#FFFFFF", markeredgecolor=PALETTE["blue"], fillstyle=fs,
                 markeredgewidth=1.6, linestyle="none", label=lbl_st)

    ax2.axis("off")
    add_panel_label(ax2, "b", "APA 7 & Decimal Layout", domain="social-psychometrics-apa", x=-0.02, y=1.06)
    ax2.text(0.0, 0.94, "Table 1", fontsize=12.5, fontweight="bold", color=PALETTE["ink"], transform=ax2.transAxes)
    ax2.text(0.0, 0.85, "Standardized Pathway Fit & Bias Summary", fontsize=12.0, style="italic", color=PALETTE["charcoal"], transform=ax2.transAxes)
    ax2.plot([0.0, 1.0], [0.79, 0.79], color=PALETTE["ink"], linewidth=1.6, transform=ax2.transAxes, clip_on=False)
    headers = [("Condition", 0.00, "left"), ("Net Bias", 0.44, "right"), ("RMSEA [95% CI]", 0.83, "right"), ("Scope", 1.00, "right")]
    for htxt, hx_pos, halign in headers:
        ax2.text(hx_pos, 0.70, htxt, fontsize=11.5, fontweight="bold", ha=halign, color=PALETTE["ink"], transform=ax2.transAxes)
    ax2.plot([0.0, 1.0], [0.64, 0.64], color=PALETTE["ink"], linewidth=0.9, transform=ax2.transAxes, clip_on=False)
    rows = [
        ("Current", "-$40K", "0.068 [0.061, 0.075]", "4-item"),
        ("History", "-$24K", "0.064 [0.057, 0.071]", "4-item"),
        ("Alt. Baseline", "+$18K", "0.094 [0.086, 0.102]", "4-item"),
        ("Legacy Checkᵃ", "+$22K", "0.106 [0.097, 0.115]", "3-item"),
    ]
    for r_i, (c0, c1, c2, c3) in enumerate(rows):
        y_pos = 0.52 - r_i * 0.12
        ax2.text(0.00, y_pos, c0, fontsize=11.2, ha="left", color=PALETTE["ink"], transform=ax2.transAxes)
        ax2.text(0.44, y_pos, c1, fontsize=11.2, ha="right", color=PALETTE["ink"], transform=ax2.transAxes)
        ax2.text(0.83, y_pos, c2, fontsize=11.2, fontweight="bold" if r_i == 1 else "normal",
                 ha="right", color=PALETTE["ink"], transform=ax2.transAxes)
        ax2.text(1.00, y_pos, c3, fontsize=11.2, ha="right", color=PALETTE["slate"], transform=ax2.transAxes)
    ax2.plot([0.0, 1.0], [0.10, 0.10], color=PALETTE["ink"], linewidth=1.6, transform=ax2.transAxes, clip_on=False)
    ax2.text(0.0, 0.01, "Note. N = 1,200; 95% CI in brackets. ᵃExcludes 1 indicator.", fontsize=11.0,
             color=PALETTE["slate"], transform=ax2.transAxes)  # intentional-note

    h1, l1 = ax1.get_legend_handles_labels()
    fig.legend(h1, l1, loc="upper center", bbox_to_anchor=(0.28, 0.99), ncol=3, frameon=False, fontsize=12.0, columnspacing=1.2)
    export_figure(fig, out_path, dpi=220)
    plt.close(fig)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    render_hydro_agu(OUT_DIR / "domain_hydro_agu_en.png")
    render_cs_pareto(OUT_DIR / "domain_cs_pareto_en.png")
    render_nature_minimal(OUT_DIR / "domain_nature_minimal_en.png")
    render_apa_pathway(OUT_DIR / "domain_apa_pathway_en.png")
    print(f"Generated 4 domain showcase figures in {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
