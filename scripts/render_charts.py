#!/usr/bin/env python3
"""Render the 8 static 240-DPI English publication figures from trends.json."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

ROOT = Path(__file__).resolve().parent.parent
TRENDS_PATH = ROOT / "data" / "trends.json"
OUT_DIR = ROOT / "assets" / "charts"

BG = "#FAFAF8"
AX_BG = "#FFFFFF"
INK = "#17191D"
MUTED = "#555C68"
GRID = "#E5E8EE"
PAL = {
    "VLA": "#2563EB",
    "WAM": "#E5A00D",
    "JEPA": "#009E7E",
    "RUA": "#DC2626",
    "PI": "#DB2777",
    "SLATE": "#64748B",
}


def setup_rc() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.5,
        "axes.facecolor": AX_BG,
        "figure.facecolor": BG,
        "axes.edgecolor": "#D5DAE2",
        "axes.linewidth": 0.9,
        "axes.labelcolor": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "text.color": INK,
        "savefig.dpi": 240,
        "savefig.facecolor": BG,
    })


def style_ax(ax: plt.Axes, grid_axis: str = "y") -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, axis=grid_axis, color=GRID, linestyle="--", linewidth=0.75, zorder=0)
    ax.set_axisbelow(True)


def save_fig(fig: plt.Figure, filename: str, suptitle: str, subtitle: str) -> None:
    fig.text(0.035, 0.965, suptitle, fontsize=13.5, fontweight="bold", color=INK)
    fig.text(0.035, 0.922, subtitle, fontsize=9.2, color=MUTED)
    fig.text(0.965, 0.015, "EAI Pulse · 5,025 cleaned works · Snapshot 2026-12-17",
             ha="right", fontsize=7.8, color="#7B8494")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUT_DIR / filename
    fig.savefig(out, dpi=240)
    plt.close(fig)


def render_fig01(d: dict) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 5.8))
    fig.subplots_adjust(left=0.06, right=0.90, top=0.82, bottom=0.14, wspace=0.23)

    sq = d["paradigm_share_quarterly"]
    qs = [r["quarter"].replace("20", "'") for r in sq]
    x = np.arange(len(qs))
    bottom = np.zeros(len(qs))
    for k in ["VLA", "WAM", "JEPA", "RUA"]:
        vals = np.array([r["shares"][k] for r in sq])
        ax1.bar(x, vals, bottom=bottom, width=0.68, color=PAL[k], label=k, zorder=3, alpha=0.92)
        for i, v in enumerate(vals):
            if v >= 13.5 or (i == len(qs) - 1 and v >= 10):
                ax1.text(i, bottom[i] + v / 2, f"{v:.0f}%", ha="center", va="center",
                         fontsize=7.2, color="#FFFFFF", fontweight="bold", zorder=4)
        bottom += vals
    style_ax(ax1, "y")
    ax1.set_xticks(x)
    ax1.set_xticklabels(qs, rotation=32, ha="right", fontsize=8)
    ax1.set_ylim(0, 106)
    ax1.set_ylabel("Quarterly New-Paper Share (%)")
    ax1.set_title("A. 100% Share Compression: VLA 87.9% -> 45.1%", loc="left", fontsize=10.5, fontweight="bold", pad=10)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, 1.02), ncol=4, frameon=False, fontsize=8.3)

    months = d["months_25_26"]
    mx = np.arange(len(months))
    proj = d["monthly_25_26_dec_projected"]
    end_offsets = {"VLA": 1.15, "WAM": 1.24, "RUA": 0.78, "JEPA": 0.96}
    for k in ["VLA", "WAM", "RUA", "JEPA"]:
        vals = [max(d["monthly_25_26"][k].get(m, 0), 0.7) for m in months]
        ax2.plot(mx[:-1], vals[:-1], color=PAL[k], linewidth=2.2, label=k, zorder=4)
        ax2.plot([mx[-2], mx[-1]], [vals[-2], proj[k]], color=PAL[k], linewidth=2.0, linestyle="--", zorder=4)
        ax2.scatter([mx[-1]], [proj[k]], color=PAL[k], s=32, zorder=5)
        ax2.text(mx[-1] + 0.40, proj[k] * end_offsets[k], f"{k} ~{proj[k]}",
                 color=PAL[k], fontsize=8.2, fontweight="bold", va="center")

    for ym, lbl in [("2025-09", "Isola RUA"), ("2026-06", "V-JEPA 2")]:
        idx = months.index(ym)
        ax2.axvline(idx, color="#94A3B8", linestyle=":", linewidth=1.1, zorder=2)
        ax2.text(idx + 0.2, 490 if ym == "2026-06" else 310, lbl, fontsize=7.7, color=MUTED,
                 bbox=dict(boxstyle="round,pad=0.2", fc="#F1F5F9", ec="#CBD5E1", lw=0.6))

    style_ax(ax2, "y")
    ax2.set_yscale("log")
    ax2.set_ylim(0.7, 920)
    ax2.set_xlim(-0.4, len(months) + 2.9)
    tick_idx = [0, 4, 8, 12, 16, 20, 23]
    ax2.set_xticks(tick_idx)
    ax2.set_xticklabels([months[i][2:] for i in tick_idx], fontsize=8)
    ax2.set_ylabel("Papers / Month (Log Scale)")
    ax2.set_title("B. Monthly Acceleration & Dec Run-Rate Projection", loc="left", fontsize=10.5, fontweight="bold", pad=10)

    save_fig(
        fig,
        "fig01_paradigm_growth.png",
        "Fig 1. Four-Paradigm Regime Shift: Share Compression & Monthly Log Surge",
        "VLA's share halves from 87.9% (25-Q4) to 45.1% (26-Q4) as WAM (20.0%) and RUA (20.7%) break out in 2026.",
    )


def render_fig02(d: dict) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.2, 5.8))
    fig.subplots_adjust(left=0.06, right=0.95, top=0.82, bottom=0.14, wspace=0.24)

    hp = d["jepa_penetration_half_year"]
    hys = hp["half_years"]
    x = np.arange(len(hys))
    tracks = hp["tracks"]
    spec = [
        ("WAM", "pct", PAL["WAM"], "-", "WAM Total", 1.1),
        ("WAM", "ext_pct", "#B45309", "--", "WAM Ext", -1.4),
        ("VLA", "pct", PAL["VLA"], "-", "VLA Total", 0.5),
        ("RUA_broad", "pct", PAL["SLATE"], ":", "RUA Broad", 1.3),
        ("RUA_strict", "pct", PAL["RUA"], "-", "RUA Strict", -1.3),
    ]
    for tk, field, col, ls, lbl, dy in spec:
        ys = [r[field] for r in tracks[tk]["series"]]
        ax1.plot(x, ys, color=col, linestyle=ls, linewidth=2.2, marker="o", markersize=4.5, zorder=4)
        ax1.text(x[-1] + 0.14, ys[-1] + dy, f"{lbl} ({ys[-1]:.1f}%)", color=col, fontsize=7.9, fontweight="bold", va="center")

    style_ax(ax1, "y")
    ax1.set_xticks(x)
    ax1.set_xticklabels(hys, fontsize=8.5)
    ax1.set_xlim(-0.2, len(hys) + 1.55)
    ax1.set_ylim(-1.8, 43)
    ax1.set_ylabel("Papers Citing JEPA Core (%)")
    ax1.set_title("A. Half-Year JEPA Citation Penetration by Paradigm", loc="left", fontsize=10.5, fontweight="bold", pad=10)

    imp = d["jepa_impact_premium"]
    labels = ["WAM\n2026 Cohort", "VLA\n2026 Cohort", "VLA\n2025 Cohort"]
    ix = np.arange(len(imp))
    w = 0.34
    y_j = [r["mean_jepa"] for r in imp]
    y_c = [r["mean_ctrl"] for r in imp]
    ax2.bar(ix - w / 2, y_j, width=w, color=PAL["JEPA"], label="Cites JEPA Core", zorder=3)
    ax2.bar(ix + w / 2, y_c, width=w, color="#CBD5E1", edgecolor="#94A3B8", label="Non-JEPA Control", zorder=3)

    for i, r in enumerate(imp):
        top = max(r["mean_jepa"], r["mean_ctrl"])
        ax2.text(ix[i] - w / 2, r["mean_jepa"] + 2, f"{r['mean_jepa']:.1f}", ha="center", fontsize=8.2, fontweight="bold", color=PAL["JEPA"])
        ax2.text(ix[i] + w / 2, r["mean_ctrl"] + 2, f"{r['mean_ctrl']:.1f}", ha="center", fontsize=8.2, color=MUTED)
        badge = f"+{r['mean_lift_pct']:.1f}% mean\nFWCI +{r['fwci_lift_pct']:.1f}%\nMed: {r['median_jepa']:.0f} vs {r['median_ctrl']:.0f}"
        ax2.text(ix[i], top + 11, badge, ha="center", va="bottom", fontsize=7.5, color=INK,
                 bbox=dict(boxstyle="round,pad=0.25", fc="#F0FDF9", ec="#99F6E4", lw=0.8))

    style_ax(ax2, "y")
    ax2.set_xticks(ix)
    ax2.set_xticklabels(labels, fontsize=9)
    ax2.set_ylim(0, 125)
    ax2.set_ylabel("Mean Citations per Paper")
    ax2.set_title("B. Same-Cohort A/B Citation Lift & Median Caveat", loc="left", fontsize=10.5, fontweight="bold", pad=10)
    ax2.legend(loc="upper left", frameon=False, fontsize=8.5)

    save_fig(
        fig,
        "fig02_jepa_penetration.png",
        "Fig 2. JEPA Cross-Paradigm Penetration Slopes & Same-Cohort Citation Lift",
        "WAM hits 36.4% JEPA penetration (34.2% external); VLA climbs 18x while 2026 medians remain 2.0 vs 2.0.",
    )


def _short_rocket(title: str, org: str) -> str:
    base = title.split(":")[0].strip()
    if len(base) > 22:
        words, out = base.split(), []
        for w in words:
            if sum(len(x) + 1 for x in out) + len(w) <= 21:
                out.append(w)
            else:
                break
        base = " ".join(out) if out else base[:21]
    alias = {
        "University of Michigan": "UMich",
        "University of Illinois Urbana-Champaign": "UIUC",
        "UC Berkeley": "UCB",
    }
    first_org = (org or "").split(",")[0].strip()
    first_org = alias.get(first_org, first_org)[:11]
    return f"{base} [{first_org}]" if first_org else base


def render_fig03(d: dict) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.6, 5.9))
    fig.subplots_adjust(left=0.06, right=0.96, top=0.82, bottom=0.13, wspace=0.40)

    pick = ["OpenVLA", "π₀", "π₀.₅", "RT-2", "GR00T N1", "I-JEPA", "V-JEPA 2"]
    traj = [r for r in d["citation_trajectories"] if r["label"] in pick]
    yrs = np.array([2023, 2024, 2025, 2026])
    label_y_targets = {
        "OpenVLA": 4700,
        "π₀": 3500,
        "π₀.₅": 2450,
        "RT-2": 1650,
        "GR00T N1": 1080,
        "I-JEPA": 680,
        "V-JEPA 2": 420,
    }
    for r in traj:
        vals = np.array([max(r[f"y{y}"], 1) for y in yrs], dtype=float)
        col = PAL.get(r["paradigm"], PAL["SLATE"])
        ls = "--" if r["paradigm"] == "JEPA" else "-"
        ax1.plot(yrs, vals, color=col, linestyle=ls, linewidth=2.2, marker="o", markersize=4.5, zorder=4)
        ty = label_y_targets[r["label"]]
        ax1.annotate(
            f"{r['label']} ({r['m2026']:.0f}/mo, {r['accel_x']:.1f}×)",
            xy=(2026, vals[-1]), xytext=(2026.18, ty),
            color=col, fontsize=7.6, fontweight="bold", va="center",
            arrowprops=dict(arrowstyle="-", color=col, lw=0.75, alpha=0.65),
        )

    style_ax(ax1, "y")
    ax1.set_yscale("log")
    ax1.set_xticks(yrs)
    ax1.set_xlim(2022.8, 2028.35)
    ax1.set_ylim(0.8, 7500)
    ax1.set_ylabel("Annual Citations (Log Scale)")
    ax1.set_title("A. Annual Citation Re-Acceleration (2023–2026)", loc="left", fontsize=10.5, fontweight="bold", pad=10)

    rockets = list(reversed(d["cohort_2026_rockets"][:10]))
    ry = np.arange(len(rockets))
    vals = [r["vel"] for r in rockets]
    cols = [PAL["JEPA"] if r.get("j") else PAL.get(r["p"][0], PAL["VLA"]) for r in rockets]
    ax2.barh(ry, vals, color=cols, height=0.64, zorder=3, alpha=0.9)
    ylabels = [_short_rocket(r["t"], r.get("o", "")) for r in rockets]
    for i, r in enumerate(rockets):
        ax2.text(r["vel"] + 1.8, i, f"{r['vel']:.1f}/mo ({r['c']})", va="center", fontsize=7.7, color=INK)

    style_ax(ax2, "x")
    ax2.set_yticks(ry)
    ax2.set_yticklabels(ylabels, fontsize=8.0)
    ax2.set_xlim(0, 148)
    ax2.set_xlabel("Age-Normalized Velocity (Citations / Month)")
    ax2.set_title("B. Top 10 Age-Normalized 2026 Rockets", loc="left", fontsize=10.5, fontweight="bold", pad=10)
    patches = [
        mpatches.Patch(color=PAL["JEPA"], label="Uses JEPA"),
        mpatches.Patch(color=PAL["VLA"], label="VLA / WAM"),
        mpatches.Patch(color=PAL["RUA"], label="RUA"),
    ]
    ax2.legend(handles=patches, loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor=GRID, fontsize=7.8)

    save_fig(
        fig,
        "fig03_pi_benchmark_velocity.png",
        "Fig 3. Cross-Year Citation Re-Acceleration & Age-Normalized 2026 Rockets",
        "I-JEPA re-accelerates 4.3x in Year 4 (146.9/mo) while DreamZero (108.6/mo) and Fast-WAM lead 2026 newcomers.",
    )


def render_fig04(d: dict) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.2, 6.0))
    fig.subplots_adjust(left=0.06, right=0.95, top=0.82, bottom=0.20, wspace=0.28)

    pm = d["pi_monthly_citing"]
    ms = pm["months"]
    exact = pm["exact_counts"]
    cum = pm["cum_series"]
    x = np.arange(len(ms))

    ax1.bar(x, exact, width=0.68, color="#F4A2C4", edgecolor=PAL["PI"], linewidth=0.5, zorder=3, label="Monthly Unique Citers")
    proj_extra = max(0, pm["dec_projected"] - exact[-1])
    ax1.bar([x[-1]], [proj_extra], bottom=[exact[-1]], width=0.68, color="none",
            edgecolor=PAL["PI"], hatch="///", linewidth=1.0, zorder=3, label=f"Dec Run-Rate (~{pm['dec_projected']})")

    ax1_r = ax1.twinx()
    ax1_r.plot(x, cum, color=PAL["WAM"], linewidth=2.2, linestyle="--", zorder=5, label="Cumulative Citers")
    ax1_r.spines["top"].set_visible(False)
    ax1_r.spines["left"].set_visible(False)
    ax1_r.set_ylim(0, 7200)
    ax1_r.set_ylabel("Cumulative Unique Citers", color="#B45309", fontsize=8.8)
    ax1_r.tick_params(axis="y", colors="#B45309", labelsize=8)
    ax1_r.text(x[-1], cum[-1] + 230, f"Cum. {cum[-1]:,}", ha="right", color="#B45309", fontsize=8.2, fontweight="bold")

    ms_offsets = {
        "24-11": (0, 55), "25-02": (0, 115), "25-04": (0, 60),
        "25-11": (-0.6, 85), "26-04": (-0.3, 95), "26-09": (-1.3, 45),
    }
    for ym, (dx, dy) in ms_offsets.items():
        if ym in ms:
            idx = ms.index(ym)
            lbl = pm["milestones"][ym]["en"]
            ax1.annotate(lbl, xy=(idx, exact[idx]), xytext=(idx + dx, exact[idx] + dy),
                         ha="center", fontsize=7.5, fontweight="bold", color=INK,
                         arrowprops=dict(arrowstyle="->", color=PAL["PI"], lw=0.8),
                         bbox=dict(boxstyle="round,pad=0.18", fc="#FFF1F5", ec="#FBCFE8", lw=0.7), zorder=6)

    style_ax(ax1, "y")
    t_idx = [0, 4, 8, 12, 16, 20, 25]
    ax1.set_xticks(t_idx)
    ax1.set_xticklabels([ms[i] for i in t_idx], fontsize=8)
    ax1.set_ylim(0, 1140)
    ax1.set_ylabel("Unique Citing Papers / Month")
    ax1.set_title("A. Physical Intelligence Monthly Citers & Compounding Reach", loc="left", fontsize=10.5, fontweight="bold", pad=10)

    hz = d["pi_horizon"]
    hx = np.arange(len(hz))
    secs = [r["sec"] for r in hz]
    cols = ["#F9A8D4", "#EC4899", "#BE185D"]
    bars = ax2.bar(hx, secs, width=0.52, color=cols, zorder=3)
    for i, r in enumerate(hz):
        ax2.text(i, secs[i] + 12, r["label"]["en"], ha="center", va="bottom",
                 fontsize=9.5, fontweight="bold", color=INK)
        ax2.text(i, -0.105, r["date"], ha="center", va="top", transform=ax2.get_xaxis_transform(), fontsize=8.2, color=MUTED)
        ax2.text(i, -0.165, r["note"]["en"], ha="center", va="top", transform=ax2.get_xaxis_transform(), fontsize=7.5, color=INK)

    ax2.annotate("51.6x Horizon Leap\n(8s -> 413s across 20 mos)", xy=(1.74, 395), xytext=(0.10, 310),
                 fontsize=8.6, fontweight="bold", color="#9D174D",
                 arrowprops=dict(arrowstyle="->", color="#9D174D", lw=1.4),
                 bbox=dict(boxstyle="round,pad=0.35", fc="#FDF2F8", ec="#F9A8D4", lw=1.0))
    style_ax(ax2, "y")
    ax2.set_xticks(hx)
    ax2.set_xticklabels([r["model"] for r in hz], fontsize=10.5, fontweight="bold")
    ax2.set_ylim(0, 480)
    ax2.set_ylabel("Autonomous Horizon at 50% Progress (Seconds)")
    ax2.set_title("B. PI Autonomous Task Horizon Leap (π₀.₅ -> π₀.₇ -> π₁)", loc="left", fontsize=10.5, fontweight="bold", pad=10)

    save_fig(
        fig,
        "fig04_pi_autonomy_horizon.png",
        "Fig 4. Physical Intelligence Compounding Citers & 51.6x Autonomy Horizon Leap",
        "Unique citing papers grow from 2/mo to 926/mo peak (6,120 cumulative) while autonomous task duration reaches 6m53s.",
    )


def render_fig05(d: dict) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 5.8))
    fig.subplots_adjust(left=0.06, right=0.96, top=0.82, bottom=0.14, wspace=0.28)

    orgs = d["org_quadrant_rua"][:14]
    reg_col = {"US": PAL["VLA"], "CN/APAC": PAL["RUA"], "EU/UK": PAL["JEPA"], "Global": PAL["SLATE"]}
    for r in orgs:
        col = reg_col.get(r["region"], PAL["SLATE"])
        sz = max(45, np.sqrt(r["cites"]) * 4.2)
        ax1.scatter(r["papers"], r["cpp"], s=sz, color=col, alpha=0.8, edgecolors="#FFFFFF", linewidth=1.2, zorder=4)

    coords = {
        "NVIDIA": (35.0, 175.0, "left"),
        "Stanford": (31.0, 140.0, "left"),
        "CMU": (38.0, 126.0, "left"),
        "MIT": (20.8, 69.0, "left"),
        "UC Berkeley": (32.8, 62.5, "left"),
        "NUS": (37.5, 31.0, "left"),
        "NTU": (29.2, 16.0, "right"),
        "Fudan": (21.5, 25.5, "right"),
        "CUHK": (14.5, 31.5, "left"),
        "Nanjing University": (14.5, 11.5, "left"),
        "PKU": (36.5, 7.5, "center"),
        "ZJU": (32.2, 6.0, "right"),
        "SJTU": (42.0, 16.5, "left"),
        "Tsinghua": (59.0, 31.0, "center"),
    }
    short_org = {"Nanjing University": "NJU", "UC Berkeley": "UC Berkeley"}
    for r in orgs:
        tx, ty, ha = coords.get(r["org"], (r["papers"] + 1.5, r["cpp"] + 3, "left"))
        lbl = f"{short_org.get(r['org'], r['org'])} ({r['cpp']:.0f})"
        ax1.annotate(lbl, xy=(r["papers"], r["cpp"]), xytext=(tx, ty), ha=ha, va="center",
                     fontsize=7.5, fontweight="bold" if r["cpp"] > 100 or r["papers"] > 45 else "normal",
                     color=INK, zorder=5)

    ax1.axvline(32, color="#94A3B8", linestyle=":", linewidth=1.0)
    ax1.axhline(55, color="#94A3B8", linestyle=":", linewidth=1.0)
    ax1.text(12, 184, "High-Impact Pioneers", fontsize=8.0, color=MUTED, style="italic")
    ax1.text(34, 184, "Volume + Impact", fontsize=8.0, color=MUTED, style="italic")
    style_ax(ax1, "both")
    ax1.set_xlim(10, 67)
    ax1.set_ylim(-4, 198)
    ax1.set_xlabel("Published RUA / Embodied Papers")
    ax1.set_ylabel("Citations per Paper")
    ax1.set_title("A. RUA Institutional Quadrant (Volume vs Impact)", loc="left", fontsize=10.5, fontweight="bold", pad=10)
    ax1.legend(handles=[
        mpatches.Patch(color=PAL["VLA"], label="US Labs"),
        mpatches.Patch(color=PAL["RUA"], label="CN / APAC"),
    ], loc="upper right", frameon=True, facecolor="#FFFFFF", edgecolor=GRID, fontsize=8.2)

    cm = list(reversed(d["concentration_metrics"]))
    cy = np.arange(len(cm))
    shares = [r["top10_share"] for r in cm]
    bar_cols = [PAL["VLA"], PAL["WAM"], PAL["JEPA"], PAL["RUA"]]
    ax2.barh(cy, shares, height=0.56, color=bar_cols, zorder=3, alpha=0.9)
    for i, r in enumerate(cm):
        ax2.text(r["top10_share"] + 1.5, i, f"{r['top10_share']:.1f}% | Med {r['median']:.0f} | h={r['h']}",
                 va="center", fontsize=8.1, color=INK, fontweight="bold")
    style_ax(ax2, "x")
    ax2.set_yticks(cy)
    ax2.set_yticklabels([r["label"]["en"].split(" (")[0] + "\n(" + r["stage"]["en"] + ")" for r in cm], fontsize=8.3)
    ax2.set_xlim(0, 132)
    ax2.set_xlabel("Top-10 Paper Share of Paradigm Citations (%)")
    ax2.set_title("B. Paradigm Maturity Spectrum (Concentration Drops 97% -> 28%)", loc="left", fontsize=10.5, fontweight="bold", pad=10)

    save_fig(
        fig,
        "fig05_rua_landscape.png",
        "Fig 5. RUA Institutional Quadrant & Four-Paradigm Maturity Spectrum",
        "NVIDIA (173.5/paper), Stanford (139), and CMU (125) lead impact while Tsinghua (60) leads volume.",
    )


def render_fig06(d: dict) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.2, 5.8))
    fig.subplots_adjust(left=0.06, right=0.95, top=0.82, bottom=0.14, wspace=0.28)

    fr = d["capability_latency_frontier"]
    tz = fr["target_zone"]
    rect = mpatches.FancyBboxPatch((tz["hz_min"], tz["succ_min"]), tz["hz_max"] - tz["hz_min"],
                                   tz["succ_max"] - tz["succ_min"], boxstyle="round,pad=0.3",
                                   facecolor="#ECFDF5", edgecolor="#009E7E", linestyle="--", linewidth=1.3, zorder=1)
    ax1.add_patch(rect)
    ax1.text(28, 96.5, "2027 Converged Target\n(S2 + JEPA S1.5 + Flow S1)", ha="center", va="bottom",
             fontsize=7.8, fontweight="bold", color="#047857")

    pt_offsets = {
        "AMP1": (0.28, 86.2, "left"),
        "GPT-6 Astra (RUA)": (0.22, 74.8, "left"),
        "Claude Fable 5.2": (0.31, 64.9, "left"),
        "Leading VLA Policy": (35.0, 52.8, "left"),
        "Baseline Policy": (35.0, 44.2, "left"),
        "Video WAM": (8.0, 38.2, "right"),
    }
    for p in fr["points"]:
        col = PAL.get(p["group"], PAL["SLATE"])
        ax1.scatter(p["hz"], p["succ"], s=110, color=col, edgecolors="#FFFFFF", linewidth=1.4, zorder=4)
        tx, ty, ha = pt_offsets.get(p["name"], (p["hz"] * 1.15, p["succ"] + 1.5, "left"))
        ax1.text(tx, ty, f"{p['name']}\n({p['succ']}% @ {p['hz']}Hz)", ha=ha, fontsize=7.6, color=INK, fontweight="bold", va="center")

    style_ax(ax1, "both")
    ax1.set_xscale("log")
    ax1.set_xlim(0.08, 155)
    ax1.set_ylim(33, 105)
    ax1.set_xlabel("Control Loop Frequency (Hz, Log Scale)")
    ax1.set_ylabel("Manipulation Success Rate (%)")
    ax1.set_title("A. Compute-Latency Frontier (Slow Agents vs Fast VLAs)", loc="left", fontsize=10.5, fontweight="bold", pad=10)

    cats = [
        "Deduplicated RUA\nTotal Papers",
        "Strict RUA Wave\n(2026 Q4 Cohort)",
        "RUA Papers Citing\nAny JEPA Paper",
        "Explicit RUA x JEPA\nHybrid Architecture",
    ]
    vals = [660, 43, 15, 1]
    cols = [PAL["SLATE"], PAL["RUA"], PAL["WAM"], PAL["JEPA"]]
    by = np.arange(len(cats))[::-1]
    ax2.barh(by, vals, height=0.52, color=cols, zorder=3)
    notes = ["660 papers (100%)", "43 papers (6.5%)", "15 papers (2.2%)", "1 paper (0.15%) — 99.1% Void"]
    for i, (y_i, v, n) in enumerate(zip(by, vals, notes)):
        ax2.text(max(v * 1.18, 2.2), y_i, n, va="center", fontsize=8.4,
                 fontweight="bold" if i == 3 else "normal", color=PAL["JEPA"] if i == 3 else INK)

    style_ax(ax2, "x")
    ax2.set_xscale("log")
    ax2.set_yticks(by)
    ax2.set_yticklabels(cats, fontsize=8.6)
    ax2.set_xlim(0.6, 4800)
    ax2.set_xlabel("Paper Count (Log Scale)")
    ax2.set_title("B. The 99.1% RUA x JEPA Convergence Void", loc="left", fontsize=10.5, fontweight="bold", pad=10)

    save_fig(
        fig,
        "fig06_rua_jepa_convergence.png",
        "Fig 6. Compute-Latency Frontier & The 99.1% RUA x JEPA Convergence Void",
        "Slow agentic models (AMP1 85.6% @ 0.2Hz) outscore reactive VLAs (49.2% @ 30Hz); only 1 RUA work fuses JEPA.",
    )


def render_fig07(d: dict) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.4, 6.0))
    fig.subplots_adjust(left=0.18, right=0.95, top=0.82, bottom=0.13, wspace=0.38)

    kw = sorted(d["jepa_keyword_shift"], key=lambda r: r["delta_pp"])
    ky = np.arange(len(kw))
    deltas = [r["delta_pp"] for r in kw]
    cols = [PAL["JEPA"] if v >= 0 else "#E11D48" for v in deltas]
    ax1.barh(ky, deltas, height=0.62, color=cols, zorder=3)
    ax1.axvline(0, color=INK, linewidth=0.9, zorder=4)
    for i, r in enumerate(kw):
        v = r["delta_pp"]
        ha = "left" if v >= 0 else "right"
        dx = 1.0 if v >= 0 else -1.0
        ax1.text(v + dx, i, f"{v:+.1f}pp", va="center", ha=ha, fontsize=7.9, fontweight="bold", color=INK)

    style_ax(ax1, "x")
    ax1.set_yticks(ky)
    ax1.set_yticklabels([r["topic_bi"]["en"] for r in kw], fontsize=8.0)
    ax1.set_xlim(-35, 44)
    ax1.set_xlabel("Share Shift from 2023–24 to 2026 Late (pp)")
    ax1.set_title("A. JEPA Topic Identity Flip (+33.4pp Robotics Shift)", loc="left", fontsize=10.5, fontweight="bold", pad=10)

    geo = list(reversed(d["geo_jepa_asymmetry"]))
    gy = np.arange(len(geo))
    h = 0.36
    cr = [r["creators"] for r in geo]
    em = [r["embodied_citers"] for r in geo]
    ax2.barh(gy + h / 2, cr, height=h, color=PAL["VLA"], label="Core JEPA Creators", zorder=3)
    ax2.barh(gy - h / 2, em, height=h, color=PAL["RUA"], label="Embodied JEPA Adopters", zorder=3)
    for i, (c_v, e_v) in enumerate(zip(cr, em)):
        ax2.text(c_v + 4, i + h / 2, str(c_v), va="center", fontsize=7.4, color=PAL["VLA"], fontweight="bold")
        ax2.text(e_v + 4, i - h / 2, str(e_v), va="center", fontsize=7.4, color=PAL["RUA"], fontweight="bold")

    style_ax(ax2, "x")
    ax2.set_yticks(gy)
    ax2.set_yticklabels([f"{r['country']['en']} ({r['code']})" for r in geo], fontsize=8.2)
    ax2.set_xlim(0, 335)
    ax2.set_xlabel("Paper Count")
    ax2.set_title("B. US Creators (255) vs CN+HK+SG Embodied Adopters (393)", loc="left", fontsize=10.5, fontweight="bold", pad=10)
    ax2.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor=GRID, fontsize=8.2)

    save_fig(
        fig,
        "fig07_who_cites_jepa.png",
        "Fig 7. JEPA Topic Identity Flip & Geographic Creator-vs-Adopter Scissor Gap",
        "Robotics (+33.4pp) and World Models (+29.8pp) overtake ImageNet (-21.5pp); US leads theory while Asia leads embodied adoption.",
    )


def render_fig08(d: dict) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.6, 5.9))
    fig.subplots_adjust(left=0.22, right=0.96, top=0.82, bottom=0.15, wspace=0.26)

    mat = d["jepa_core_matrix"]
    cols_k = ["vla", "wam", "rua", "embodied", "jepa_self"]
    cols_lbl = ["VLA\nCiters", "WAM\nCiters", "RUA\nCiters", "Total\nEmbodied", "JEPA\nSelf"]
    raw = np.array([[r[k] for k in cols_k] for r in mat], dtype=float)
    norm = np.sqrt(raw) / np.maximum(np.sqrt(raw).max(axis=0), 1.0)

    ax1.imshow(norm, cmap="YlGnBu", aspect="auto", vmin=0, vmax=1.05)
    ax1.set_xticks(np.arange(len(cols_k)))
    ax1.set_xticklabels(cols_lbl, fontsize=8.3, fontweight="bold")
    ax1.set_yticks(np.arange(len(mat)))
    ax1.set_yticklabels([f"{r['label']}  [{r['ext_ratio']:.2f}×]" for r in mat], fontsize=8.0)

    for i in range(len(mat)):
        for j in range(len(cols_k)):
            val = int(raw[i, j])
            txt_col = "#FFFFFF" if norm[i, j] > 0.56 else INK
            ax1.text(j, i, str(val), ha="center", va="center", color=txt_col, fontsize=8.8, fontweight="bold")

    ax1.set_title("A. Core JEPA Cross-Paradigm Diffusion [Outward Ratio]", loc="left", fontsize=10.5, fontweight="bold", pad=10)

    sub = d["jepa_subdomains_half_year"]
    hys = sorted(sub.keys())
    domains = [
        ("Embodied AI / Robotics / VLA / WAM", "Embodied / Robotics", PAL["JEPA"]),
        ("Video & General World Models", "Video & World Models", PAL["WAM"]),
        ("Core Theory & Image SSL", "Core Theory & SSL", PAL["VLA"]),
        ("Audio / Medical / Science", "Audio / Bio / Science", "#8B5CF6"),
        ("Multimodal / VLM / LLM", "Multimodal / VLM", "#EC4899"),
        ("3D / Point Cloud / Graph", "3D / Point Cloud", PAL["SLATE"]),
        ("Autonomous Driving", "Autonomous Driving", "#F97316"),
    ]
    sx = np.arange(len(hys))
    bottom = np.zeros(len(hys))
    for full_k, short_k, col in domains:
        vals = np.array([sub[hy].get(full_k, 0) for hy in hys], dtype=float)
        ax2.bar(sx, vals, bottom=bottom, width=0.66, color=col, label=short_k, zorder=3, alpha=0.92)
        bottom += vals

    for i, tot in enumerate(bottom):
        ax2.text(i, tot + 10, f"{int(tot)}", ha="center", fontsize=8.0, fontweight="bold", color=INK)
        emb = sub[hys[i]].get("Embodied AI / Robotics / VLA / WAM", 0)
        if emb >= 30:
            ax2.text(i, emb / 2, str(emb), ha="center", va="center", fontsize=7.6, color="#FFFFFF", fontweight="bold")

    style_ax(ax2, "y")
    ax2.set_xticks(sx)
    ax2.set_xticklabels([h[2:] for h in hys], fontsize=8.3)
    ax2.set_ylim(0, 610)
    ax2.set_ylabel("JEPA Ecosystem Papers / Half-Year")
    ax2.set_title("B. JEPA Subdomain Expansion (Embodied 1 -> 179)", loc="left", fontsize=10.5, fontweight="bold", pad=10)
    ax2.legend(loc="upper left", frameon=True, facecolor="#FFFFFF", edgecolor=GRID, fontsize=7.6)

    save_fig(
        fig,
        "fig08_jepa_diffusion_matrix.png",
        "Fig 8. Core JEPA Cross-Paradigm Diffusion Heatmap & Subdomain Growth",
        "V-JEPA 2 leads embodied gravity (254 citations); VLA-JEPA pulls 4.97x outward while Embodied JEPA hits 179 in 26-H2.",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 8 bilingual-site default English publication figures.")
    parser.add_argument("--trends", type=Path, default=TRENDS_PATH, help="Path to data/trends.json")
    args = parser.parse_args()
    data = json.loads(args.trends.read_text(encoding="utf-8"))
    setup_rc()
    for idx, fn in enumerate([
        render_fig01, render_fig02, render_fig03, render_fig04,
        render_fig05, render_fig06, render_fig07, render_fig08,
    ], start=1):
        fn(data)
        print(f"Rendered fig0{idx}")


if __name__ == "__main__":
    main()
