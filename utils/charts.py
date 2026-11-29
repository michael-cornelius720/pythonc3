"""Publication-grade Matplotlib chart builders for CHRIST EnergyGuard.

Strictly adheres to:
- Pure Matplotlib implementation (Zero Plotly, Zero ECharts).
- Styled to match the Nimbus UI theme (fonts, palettes, transparent backgrounds, subtle grids).
- Proper sizing, zero overlapping labels, text wrapping, and compact number formatters.
- Zero emojis.
"""

from __future__ import annotations

import os
os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib"

import textwrap
from typing import Any
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import matplotlib.dates as mdates
import numpy as np
import pandas as pd

from utils.data_loader import (
    BUILDING_CATEGORIES,
    BUILDINGS,
    ENERGY_SOURCES,
    PRIORITY_LEVELS,
    SCENARIOS,
    TIME_SLOTS,
)

# Theme color constants matching .streamlit/config.toml
COLOR_PRIMARY = "#5B5BD6"
COLOR_TEAL = "#0F9D8A"
COLOR_ORANGE = "#E2590F"
COLOR_MAGENTA = "#D6409F"
COLOR_BLUE = "#0B84E5"
COLOR_GOLD = "#B87A00"
COLOR_VIOLET = "#8E4EC6"
COLOR_RED = "#DC2626"
COLOR_GREEN = "#16A34A"
COLOR_GRAY = "#71727F"
COLOR_LIGHT_GRAY = "#E4E4EC"
COLOR_DARK_TEXT = "#14151C"

# Categorical mapping
PRIORITY_COLORS = {
    "Critical": "#DC2626",  # Red
    "High": "#EA580C",      # Orange
    "Medium": "#CA8A04",    # Gold/Yellow
    "Low": "#0B84E5",       # Blue
}

SOURCE_COLORS = {
    "Grid": "#5B5BD6",       # Primary Indigo
    "Solar": "#CA8A04",      # Solar Gold
    "Battery": "#16A34A",    # Battery Green
    "Generator": "#E2590F",  # Generator Orange
}

STATUS_COLORS = {
    "Fully Supplied": "#16A34A",
    "Partially Supplied": "#CA8A04",
    "Unserved": "#DC2626",
}


def _kwh_formatter(x: float, pos: Any) -> str:
    """Format large numbers compactly (e.g. 150k, 1.2M, 850) to prevent label overlap."""
    abs_x = abs(x)
    sign = "-" if x < 0 else ""
    if abs_x >= 1_000_000:
        return f"{sign}{abs_x * 1e-6:.1f}M"
    if abs_x >= 1_000:
        return f"{sign}{abs_x * 1e-3:.0f}k"
    return f"{sign}{abs_x:.0f}"


def _apply_theme_style(ax: plt.Axes, *, grid: str = "y", remove_spines: bool = True) -> None:
    """Apply Nimbus dashboard aesthetic: transparent bg, subtle grid, clean spines."""
    ax.set_facecolor("none")
    if remove_spines:
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(COLOR_LIGHT_GRAY)
        ax.spines["bottom"].set_color(COLOR_LIGHT_GRAY)

    ax.tick_params(colors=COLOR_GRAY, labelsize=8.5)
    ax.xaxis.label.set_color(COLOR_GRAY)
    ax.yaxis.label.set_color(COLOR_GRAY)

    if grid == "y":
        ax.yaxis.grid(True, linestyle="--", alpha=0.25, color=COLOR_GRAY)
        ax.xaxis.grid(False)
    elif grid == "x":
        ax.xaxis.grid(True, linestyle="--", alpha=0.25, color=COLOR_GRAY)
        ax.yaxis.grid(False)
    elif grid == "both":
        ax.grid(True, linestyle="--", alpha=0.2, color=COLOR_GRAY)
    else:
        ax.grid(False)

    ax.set_axisbelow(True)


# =============================================================================
# 1. Executive Overview Charts
# =============================================================================


def demand_vs_allocation_chart(df: pd.DataFrame) -> plt.Figure:
    """Grouped bar chart comparing Demand vs Allocated by Building Category."""
    fig, ax = plt.subplots(figsize=(7.5, 4.0), dpi=160)
    fig.patch.set_facecolor("none")

    cat_agg = (
        df.groupby("building_category")[["energy_demand_kwh", "allocated_energy_kwh"]]
        .sum()
        .sort_values(by="energy_demand_kwh", ascending=False)
    )

    categories = cat_agg.index.tolist()
    demands = cat_agg["energy_demand_kwh"].values
    allocated = cat_agg["allocated_energy_kwh"].values

    wrapped_labels = [textwrap.fill(c, width=10) for c in categories]

    x = np.arange(len(categories))
    width = 0.36

    ax.bar(x - width / 2, demands, width, label="Demand", color=COLOR_PRIMARY, alpha=0.9, edgecolor="none", zorder=3)
    ax.bar(x + width / 2, allocated, width, label="Allocated", color=COLOR_TEAL, alpha=0.9, edgecolor="none", zorder=3)

    ax.yaxis.set_major_formatter(ticker.FuncFormatter(_kwh_formatter))
    ax.set_ylabel("Electricity (kWh)", fontsize=9, fontweight=500, labelpad=6)
    ax.set_xticks(x)
    ax.set_xticklabels(wrapped_labels, fontsize=7.5, ha="center")
    ax.margins(y=0.15)
    ax.legend(
        loc="lower right",
        bbox_to_anchor=(1.0, 1.02),
        ncol=2,
        frameon=False,
        fontsize=8.5,
    )

    _apply_theme_style(ax, grid="y")
    fig.tight_layout()
    return fig


def daily_energy_trends_chart(df: pd.DataFrame) -> plt.Figure:
    """Time-series curve across dates showing daily Demand vs Allocated Electricity."""
    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=160)
    fig.patch.set_facecolor("none")

    daily = (
        df.groupby("date")[["energy_demand_kwh", "allocated_energy_kwh", "unmet_demand_kwh"]]
        .sum()
        .reset_index()
    )

    dates = pd.to_datetime(daily["date"])
    ax.plot(dates, daily["energy_demand_kwh"], label="Demand", color=COLOR_PRIMARY, linewidth=2, marker="o", markersize=3)
    ax.plot(dates, daily["allocated_energy_kwh"], label="Allocated", color=COLOR_TEAL, linewidth=2, marker="s", markersize=3)

    if daily["unmet_demand_kwh"].sum() > 0:
        ax.fill_between(
            dates,
            daily["allocated_energy_kwh"],
            daily["energy_demand_kwh"],
            where=(daily["energy_demand_kwh"] > daily["allocated_energy_kwh"]),
            color=COLOR_RED,
            alpha=0.18,
            label="Unmet Deficit",
        )

    ax.yaxis.set_major_formatter(ticker.FuncFormatter(_kwh_formatter))
    ax.set_ylabel("Daily Electricity (kWh)", fontsize=9, fontweight=500, labelpad=6)

    # Set 5-day interval locator to completely eliminate overlapping dates
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=5))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax.tick_params(axis="x", rotation=0, labelsize=8)

    ax.margins(y=0.15)
    # Top horizontal legend positioned above axes - NEVER overlaps data curve
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=3,
        frameon=False,
        fontsize=8.5,
    )

    _apply_theme_style(ax, grid="y")
    fig.tight_layout()
    return fig


def energy_source_mix_chart(df: pd.DataFrame) -> plt.Figure:
    """Stacked bar chart of energy source allocations across Time Slots."""
    fig, ax = plt.subplots(figsize=(6.5, 4.2), dpi=160)
    fig.patch.set_facecolor("none")

    slot_agg = (
        df.groupby("time_slot")[
            [
                "grid_energy_allocated_kwh",
                "solar_energy_allocated_kwh",
                "battery_energy_allocated_kwh",
                "generator_energy_allocated_kwh",
            ]
        ]
        .sum()
        .reindex(TIME_SLOTS)
        .fillna(0.0)
    )

    x = np.arange(len(TIME_SLOTS))
    width = 0.45

    grid_vals = slot_agg["grid_energy_allocated_kwh"].values
    solar_vals = slot_agg["solar_energy_allocated_kwh"].values
    battery_vals = slot_agg["battery_energy_allocated_kwh"].values
    gen_vals = slot_agg["generator_energy_allocated_kwh"].values

    ax.bar(x, grid_vals, width, label="Grid", color=SOURCE_COLORS["Grid"], alpha=0.9)
    ax.bar(x, solar_vals, width, bottom=grid_vals, label="Solar", color=SOURCE_COLORS["Solar"], alpha=0.9)
    ax.bar(x, battery_vals, width, bottom=grid_vals + solar_vals, label="Battery", color=SOURCE_COLORS["Battery"], alpha=0.9)
    ax.bar(x, gen_vals, width, bottom=grid_vals + solar_vals + battery_vals, label="Generator", color=SOURCE_COLORS["Generator"], alpha=0.9)

    ax.yaxis.set_major_formatter(ticker.FuncFormatter(_kwh_formatter))
    ax.set_ylabel("Allocated Electricity (kWh)", fontsize=9, labelpad=6)
    ax.set_xticks(x)
    ax.set_xticklabels(TIME_SLOTS, fontsize=8.5)
    ax.margins(y=0.15)
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=4,
        frameon=False,
        fontsize=8.0,
    )

    _apply_theme_style(ax, grid="y")
    fig.tight_layout()
    return fig


def scenario_comparison_chart(df: pd.DataFrame) -> plt.Figure:
    """Grouped bar chart comparing Demand, Allocated, and Unmet across the 5 scenarios."""
    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=160)
    fig.patch.set_facecolor("none")

    scn_agg = (
        df.groupby("scenario")[["energy_demand_kwh", "allocated_energy_kwh", "unmet_demand_kwh"]]
        .sum()
        .reindex(SCENARIOS)
        .fillna(0.0)
    )

    clean_labels = [
        "Normal\nOperation",
        "Peak\nDemand",
        "Grid\nOutage",
        "Low Solar\nAvail.",
        "Severe\nShortage",
    ]

    x = np.arange(len(SCENARIOS))
    width = 0.25

    ax.bar(x - width, scn_agg["energy_demand_kwh"], width, label="Demand", color=COLOR_PRIMARY, alpha=0.9)
    ax.bar(x, scn_agg["allocated_energy_kwh"], width, label="Allocated", color=COLOR_TEAL, alpha=0.9)
    ax.bar(x + width, scn_agg["unmet_demand_kwh"], width, label="Unmet Deficit", color=COLOR_RED, alpha=0.9)

    ax.yaxis.set_major_formatter(ticker.FuncFormatter(_kwh_formatter))
    ax.set_ylabel("Electricity (kWh)", fontsize=9, labelpad=6)
    ax.set_xticks(x)
    ax.set_xticklabels(clean_labels, fontsize=8, ha="center")
    ax.margins(y=0.15)
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=3,
        frameon=False,
        fontsize=8.5,
    )

    _apply_theme_style(ax, grid="y")
    fig.tight_layout()
    return fig


# =============================================================================
# 2. Building Analytics Charts
# =============================================================================


def building_demand_vs_allocation_chart(df: pd.DataFrame) -> plt.Figure:
    """Horizontal grouped bar chart showing Demand vs Allocated for each building."""
    fig, ax = plt.subplots(figsize=(8.0, 5.8), dpi=160)
    fig.patch.set_facecolor("none")

    b_agg = (
        df.groupby("building")[["energy_demand_kwh", "allocated_energy_kwh"]]
        .sum()
        .sort_values(by="energy_demand_kwh", ascending=True)
    )

    buildings = b_agg.index.tolist()
    demands = b_agg["energy_demand_kwh"].values
    allocated = b_agg["allocated_energy_kwh"].values

    # Clean building names for compact y-ticks
    clean_bldgs = [
        b.replace("Research and Innovation Block", "Research & Innovation")
        .replace("Campus Medical Centre", "Medical Centre")
        .replace("Computer Science Block", "CS Block")
        for b in buildings
    ]

    y = np.arange(len(buildings))
    height = 0.36

    ax.barh(y + height / 2, demands, height, label="Demand", color=COLOR_PRIMARY, alpha=0.9)
    ax.barh(y - height / 2, allocated, height, label="Allocated", color=COLOR_TEAL, alpha=0.9)

    ax.xaxis.set_major_formatter(ticker.FuncFormatter(_kwh_formatter))
    ax.set_xlabel("Electricity (kWh)", fontsize=9, labelpad=6)
    ax.set_yticks(y)
    ax.set_yticklabels(clean_bldgs, fontsize=8)
    ax.margins(x=0.08)
    ax.legend(
        loc="lower right",
        bbox_to_anchor=(1.0, 1.02),
        ncol=2,
        frameon=False,
        fontsize=8.5,
    )

    _apply_theme_style(ax, grid="x")
    fig.tight_layout()
    return fig


def building_unmet_demand_chart(df: pd.DataFrame) -> plt.Figure:
    """Horizontal bar chart of unmet demand per building, color-coded by priority level."""
    fig, ax = plt.subplots(figsize=(8.0, 5.8), dpi=160)
    fig.patch.set_facecolor("none")

    b_agg = (
        df.groupby(["building", "priority_level"], as_index=False)["unmet_demand_kwh"]
        .sum()
        .sort_values(by="unmet_demand_kwh", ascending=True)
    )

    buildings = b_agg["building"].tolist()
    unmet = b_agg["unmet_demand_kwh"].values
    priorities = b_agg["priority_level"].tolist()

    clean_bldgs = [
        b.replace("Research and Innovation Block", "Research & Innovation")
        .replace("Campus Medical Centre", "Medical Centre")
        .replace("Computer Science Block", "CS Block")
        for b in buildings
    ]

    bar_colors = [PRIORITY_COLORS.get(p, COLOR_GRAY) for p in priorities]

    y = np.arange(len(buildings))
    bars = ax.barh(y, unmet, height=0.52, color=bar_colors, alpha=0.9)

    max_val = max(unmet) if len(unmet) > 0 and max(unmet) > 0 else 100
    ax.set_xlim(0, max_val * 1.28)  # Generous headroom for labels
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(_kwh_formatter))
    ax.set_xlabel("Unmet Electricity Deficit (kWh)", fontsize=9, labelpad=6)
    ax.set_yticks(y)
    ax.set_yticklabels(clean_bldgs, fontsize=8)

    # Place compact value labels only on nonzero bars without overflowing
    for bar in bars:
        w = bar.get_width()
        if w > 10.0:
            ax.text(
                w + max_val * 0.015,
                bar.get_y() + bar.get_height() / 2,
                f"{w:,.0f} kWh",
                va="center",
                fontsize=7.5,
                color=COLOR_DARK_TEXT,
                fontweight=500,
            )

    legend_elements = [
        plt.Rectangle((0, 0), 1, 1, color=PRIORITY_COLORS[p], label=p)
        for p in ["Critical", "High", "Medium", "Low"]
    ]
    ax.legend(
        handles=legend_elements,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=4,
        frameon=False,
        fontsize=8.0,
    )

    _apply_theme_style(ax, grid="x")
    fig.tight_layout()
    return fig


def building_category_pie_chart(df: pd.DataFrame) -> plt.Figure:
    """Ranked horizontal bar chart of energy demand distribution across building categories.
    
    Replaces crowded pie charts to ensure text and percentages never collide or overlap.
    """
    fig, ax = plt.subplots(figsize=(6.5, 4.2), dpi=160)
    fig.patch.set_facecolor("none")

    cat_agg = df.groupby("building_category")["energy_demand_kwh"].sum().sort_values(ascending=True)
    labels = cat_agg.index.tolist()
    values = cat_agg.values
    total = sum(values) if sum(values) > 0 else 1.0

    y = np.arange(len(labels))
    bars = ax.barh(y, values, height=0.55, color=COLOR_PRIMARY, alpha=0.88)

    max_v = max(values) if len(values) > 0 else 100
    ax.set_xlim(0, max_v * 1.35)
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(_kwh_formatter))
    ax.set_xlabel("Total Demand (kWh)", fontsize=9, labelpad=6)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8)

    # Data labels on bars: percentage and value
    for bar in bars:
        w = bar.get_width()
        pct = (w / total) * 100
        ax.text(
            w + max_v * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"{pct:.1f}% ({_kwh_formatter(w, 0)} kWh)",
            va="center",
            fontsize=7.5,
            color=COLOR_DARK_TEXT,
            fontweight=500,
        )

    _apply_theme_style(ax, grid="x")
    fig.tight_layout()
    return fig


def priority_coverage_chart(df: pd.DataFrame) -> plt.Figure:
    """Grouped bar chart showing Demand Coverage % and Min Operational Need Coverage % by Priority."""
    fig, ax = plt.subplots(figsize=(6.8, 4.0), dpi=160)
    fig.patch.set_facecolor("none")

    prio_agg = (
        df.groupby("priority_level")[["energy_demand_kwh", "minimum_operational_need_kwh", "allocated_energy_kwh"]]
        .sum()
        .reindex(PRIORITY_LEVELS)
        .fillna(0.0)
    )

    prio_agg["demand_coverage"] = np.where(
        prio_agg["energy_demand_kwh"] > 0,
        prio_agg["allocated_energy_kwh"] / prio_agg["energy_demand_kwh"] * 100,
        100.0,
    )
    prio_agg["min_need_coverage"] = np.where(
        prio_agg["minimum_operational_need_kwh"] > 0,
        prio_agg["allocated_energy_kwh"] / prio_agg["minimum_operational_need_kwh"] * 100,
        100.0,
    )

    x = np.arange(len(PRIORITY_LEVELS))
    width = 0.30

    b1 = ax.bar(x - width / 2, prio_agg["demand_coverage"], width, label="Demand Coverage %", color=COLOR_PRIMARY, alpha=0.9)
    b2 = ax.bar(x + width / 2, prio_agg["min_need_coverage"], width, label="Min Need Coverage %", color=COLOR_TEAL, alpha=0.9)

    ax.axhline(100, color=COLOR_RED, linestyle=":", alpha=0.8, linewidth=1.2, label="100% Target")
    ax.set_ylabel("Coverage (%)", fontsize=9, labelpad=6)
    ax.set_xticks(x)
    ax.set_xticklabels(PRIORITY_LEVELS, fontsize=8.5)
    ax.set_ylim(0, 130)

    # Clean text labels above bars
    for bar in b1:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 2.0, f"{h:.0f}%", ha="center", fontsize=7.5, color=COLOR_DARK_TEXT, fontweight=500)
    for bar in b2:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 2.0, f"{h:.0f}%", ha="center", fontsize=7.5, color=COLOR_DARK_TEXT, fontweight=500)

    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=3,
        frameon=False,
        fontsize=8.0,
    )

    _apply_theme_style(ax, grid="y")
    fig.tight_layout()
    return fig


# =============================================================================
# 3. Energy Source Analytics Charts
# =============================================================================


def source_contribution_chart(available_dict: dict[str, float], allocated_dict: dict[str, float]) -> plt.Figure:
    """Grouped bar chart comparing Available Supply vs Allocated Energy by Source."""
    fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=160)
    fig.patch.set_facecolor("none")

    sources = ENERGY_SOURCES
    avail_vals = [available_dict.get(s, 0.0) for s in sources]
    alloc_vals = [allocated_dict.get(s, 0.0) for s in sources]

    x = np.arange(len(sources))
    width = 0.32

    ax.bar(x - width / 2, avail_vals, width, label="Available Supply (kWh)", color=COLOR_GRAY, alpha=0.6)
    ax.bar(x + width / 2, alloc_vals, width, label="Allocated Energy (kWh)", color=COLOR_PRIMARY, alpha=0.9)

    ax.yaxis.set_major_formatter(ticker.FuncFormatter(_kwh_formatter))
    ax.set_ylabel("Electricity (kWh)", fontsize=9, labelpad=6)
    ax.set_xticks(x)
    ax.set_xticklabels(sources, fontsize=9)
    ax.margins(y=0.15)
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=2,
        frameon=False,
        fontsize=8.5,
    )

    _apply_theme_style(ax, grid="y")
    fig.tight_layout()
    return fig


def grid_dependence_gauge_chart(grid_pct: float) -> plt.Figure:
    """Half-donut gauge displaying Campus Grid Dependence Index."""
    fig, ax = plt.subplots(figsize=(5.5, 3.2), dpi=160, subplot_kw=dict(projection="polar"))
    fig.patch.set_facecolor("none")
    ax.set_facecolor("none")

    theta_pct = np.clip(grid_pct, 0.0, 100.0) / 100.0
    val_angle = np.pi * (1.0 - theta_pct)

    # Background arc (gray)
    theta_bg = np.linspace(np.pi, 0, 100)
    ax.plot(theta_bg, [1] * 100, color=COLOR_LIGHT_GRAY, linewidth=16, solid_capstyle="round")

    # Filled arc based on value
    gauge_color = COLOR_GREEN if grid_pct < 50 else (COLOR_GOLD if grid_pct < 75 else COLOR_RED)
    theta_fill = np.linspace(np.pi, val_angle, max(2, int(theta_pct * 100)))
    ax.plot(theta_fill, [1] * len(theta_fill), color=gauge_color, linewidth=16, solid_capstyle="round")

    # Center text without overlapping
    ax.text(0, 0.0, f"{grid_pct:.1f}%", ha="center", va="center", fontsize=20, fontweight="bold", color=COLOR_DARK_TEXT)
    ax.text(0, -0.38, "Grid Dependence Index", ha="center", va="center", fontsize=8.5, color=COLOR_GRAY, fontweight=500)

    ax.set_ylim(0, 1.35)
    ax.axis("off")
    fig.tight_layout()
    return fig


def hourly_source_breakdown_chart(df: pd.DataFrame) -> plt.Figure:
    """Multi-line plot of source-wise energy across Time Slots."""
    fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=160)
    fig.patch.set_facecolor("none")

    slot_src = (
        df.groupby("time_slot")[
            [
                "grid_energy_allocated_kwh",
                "solar_energy_allocated_kwh",
                "battery_energy_allocated_kwh",
                "generator_energy_allocated_kwh",
            ]
        ]
        .sum()
        .reindex(TIME_SLOTS)
        .fillna(0.0)
    )

    x = np.arange(len(TIME_SLOTS))

    ax.plot(x, slot_src["grid_energy_allocated_kwh"], label="Grid", color=SOURCE_COLORS["Grid"], marker="o", markersize=4, linewidth=2.0)
    ax.plot(x, slot_src["solar_energy_allocated_kwh"], label="Solar", color=SOURCE_COLORS["Solar"], marker="s", markersize=4, linewidth=2.0)
    ax.plot(x, slot_src["battery_energy_allocated_kwh"], label="Battery", color=SOURCE_COLORS["Battery"], marker="^", markersize=4, linewidth=2.0)
    ax.plot(x, slot_src["generator_energy_allocated_kwh"], label="Generator", color=SOURCE_COLORS["Generator"], marker="d", markersize=4, linewidth=2.0)

    ax.yaxis.set_major_formatter(ticker.FuncFormatter(_kwh_formatter))
    ax.set_ylabel("Allocated Electricity (kWh)", fontsize=9, labelpad=6)
    ax.set_xticks(x)
    ax.set_xticklabels(TIME_SLOTS, fontsize=8.5)
    ax.margins(y=0.15)
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=4,
        frameon=False,
        fontsize=8.0,
    )

    _apply_theme_style(ax, grid="y")
    fig.tight_layout()
    return fig


# =============================================================================
# 4. Scenario Simulator & Optimization Charts
# =============================================================================


def scenario_building_impact_chart(df_scenario: pd.DataFrame) -> plt.Figure:
    """Horizontal stacked bar showing Supplied vs Unmet Electricity by building in a scenario."""
    fig, ax = plt.subplots(figsize=(8.0, 5.8), dpi=160)
    fig.patch.set_facecolor("none")

    agg = (
        df_scenario.groupby(["building", "priority_level"])[["allocated_energy_kwh", "unmet_demand_kwh"]]
        .sum()
        .sort_values(by="unmet_demand_kwh", ascending=True)
    )

    buildings = [b for b, _ in agg.index]
    clean_bldgs = [
        b.replace("Research and Innovation Block", "Research & Innovation")
        .replace("Campus Medical Centre", "Medical Centre")
        .replace("Computer Science Block", "CS Block")
        for b in buildings
    ]
    allocated = agg["allocated_energy_kwh"].values
    unmet = agg["unmet_demand_kwh"].values

    y = np.arange(len(buildings))
    height = 0.52

    ax.barh(y, allocated, height, label="Supplied Energy", color=COLOR_TEAL, alpha=0.9)
    ax.barh(y, unmet, height, left=allocated, label="Unmet Deficit", color=COLOR_RED, alpha=0.9)

    ax.xaxis.set_major_formatter(ticker.FuncFormatter(_kwh_formatter))
    ax.set_xlabel("Electricity (kWh)", fontsize=9, labelpad=6)
    ax.set_yticks(y)
    ax.set_yticklabels(clean_bldgs, fontsize=8)
    ax.margins(x=0.08)
    ax.legend(
        loc="lower right",
        bbox_to_anchor=(1.0, 1.02),
        ncol=2,
        frameon=False,
        fontsize=8.5,
    )

    _apply_theme_style(ax, grid="x")
    fig.tight_layout()
    return fig


def critical_protection_audit_chart(df: pd.DataFrame) -> plt.Figure:
    """Audit bar chart showing critical facilities vs minimum operational need."""
    fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=160)
    fig.patch.set_facecolor("none")

    crit_df = df[df["priority_level"] == "Critical"]
    agg = (
        crit_df.groupby("building")[["minimum_operational_need_kwh", "allocated_energy_kwh", "energy_demand_kwh"]]
        .sum()
        .sort_values(by="energy_demand_kwh", ascending=False)
    )

    buildings = agg.index.tolist()
    clean_bldgs = [
        b.replace("Campus Medical Centre", "Medical\nCentre")
        .replace("Science Laboratories", "Science\nLabs")
        .replace("Computer Science Block", "CS\nBlock")
        for b in buildings
    ]
    min_need = agg["minimum_operational_need_kwh"].values
    allocated = agg["allocated_energy_kwh"].values
    demands = agg["energy_demand_kwh"].values

    x = np.arange(len(buildings))
    width = 0.25

    ax.bar(x - width, demands, width, label="Full Demand", color=COLOR_PRIMARY, alpha=0.85)
    ax.bar(x, min_need, width, label="Min Need", color=COLOR_ORANGE, alpha=0.9)
    ax.bar(x + width, allocated, width, label="Allocated", color=COLOR_GREEN, alpha=0.95)

    ax.yaxis.set_major_formatter(ticker.FuncFormatter(_kwh_formatter))
    ax.set_ylabel("Electricity (kWh)", fontsize=9, labelpad=6)
    ax.set_xticks(x)
    ax.set_xticklabels(clean_bldgs, fontsize=8, ha="center")
    ax.margins(y=0.15)
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        ncol=3,
        frameon=False,
        fontsize=8.5,
    )

    _apply_theme_style(ax, grid="y")
    fig.tight_layout()
    return fig
