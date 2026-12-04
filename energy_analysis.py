"""Simple campus energy analysis and Matplotlib charts for CHRIST EnergyGuard."""

import os

os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib"

from matplotlib.figure import Figure
import numpy as np
import pandas as pd

SCENARIOS = [
    "Normal Operation",
    "Peak Demand",
    "Grid Outage",
    "Low Solar Availability",
    "Severe Energy Shortage",
]

TIME_SLOTS = ["Morning", "Afternoon", "Evening", "Night"]
PRIORITY_LEVELS = ["Critical", "High", "Medium", "Low"]


def load_data():
    """Load the campus energy CSV file and convert date values."""
    if os.path.exists("data/christ_energyguard_large_dataset.csv"):
        path = "data/christ_energyguard_large_dataset.csv"
    else:
        path = "christ_energyguard_large_dataset.csv"

    df = pd.read_csv(path)
    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
    return df


def filter_data(df, scenario, time_slots, priorities):
    """Filter the dataset using the selected sidebar options."""
    filtered = df.copy()

    if scenario != "All Scenarios":
        filtered = filtered[filtered["scenario"] == scenario]
    if time_slots:
        filtered = filtered[filtered["time_slot"].isin(time_slots)]
    if priorities:
        filtered = filtered[filtered["priority_level"].isin(priorities)]

    return filtered


def get_deduplicated_supply(df):
    """Keep one supply row per (date, time_slot, scenario).

    Campus supply totals are repeated across all 12 building rows, so
    dropping duplicates prevents counting the same supply 12 times.
    """
    supply_cols = [
        "date",
        "time_slot",
        "scenario",
        "grid_supply_available_kwh",
        "solar_supply_available_kwh",
        "battery_supply_available_kwh",
        "generator_supply_available_kwh",
        "total_campus_supply_kwh",
    ]
    return df[supply_cols].drop_duplicates(subset=["date", "time_slot", "scenario"])


def calculate_kpis(df):
    """Compute main campus energy KPIs using Pandas and NumPy."""
    if df.empty:
        return {
            "demand": 0.0,
            "supply": 0.0,
            "allocated": 0.0,
            "unmet": 0.0,
            "coverage_pct": 0.0,
            "cost": 0.0,
            "co2": 0.0,
            "grid_alloc": 0.0,
            "solar_alloc": 0.0,
            "battery_alloc": 0.0,
            "gen_alloc": 0.0,
            "grid_avail": 0.0,
            "solar_avail": 0.0,
            "battery_avail": 0.0,
            "gen_avail": 0.0,
            "renewable_pct": 0.0,
            "grid_pct": 0.0,
            "critical_coverage_pct": 0.0,
        }

    demand = float(df["energy_demand_kwh"].sum())
    allocated = float(df["allocated_energy_kwh"].sum())
    unmet = float(df["unmet_demand_kwh"].sum())
    cost = float(df["estimated_energy_cost_inr"].sum())
    co2 = float(df["estimated_co2_kg"].sum())

    coverage_pct = (allocated / demand * 100) if demand > 0 else 100.0

    # Energy allocated by each source
    grid_alloc = float(df["grid_energy_allocated_kwh"].sum())
    solar_alloc = float(df["solar_energy_allocated_kwh"].sum())
    battery_alloc = float(df["battery_energy_allocated_kwh"].sum())
    gen_alloc = float(df["generator_energy_allocated_kwh"].sum())

    grid_pct = (grid_alloc / allocated * 100) if allocated > 0 else 0.0
    renewable_pct = (
        ((solar_alloc + battery_alloc) / allocated * 100) if allocated > 0 else 0.0
    )

    # Deduplicated available supply
    dedup = get_deduplicated_supply(df)
    supply = float(dedup["total_campus_supply_kwh"].sum())
    grid_avail = float(dedup["grid_supply_available_kwh"].sum())
    solar_avail = float(dedup["solar_supply_available_kwh"].sum())
    battery_avail = float(dedup["battery_supply_available_kwh"].sum())
    gen_avail = float(dedup["generator_supply_available_kwh"].sum())

    # Critical building coverage
    critical_df = df[df["priority_level"] == "Critical"]
    crit_demand = float(critical_df["energy_demand_kwh"].sum())
    crit_alloc = float(critical_df["allocated_energy_kwh"].sum())
    crit_cov = (crit_alloc / crit_demand * 100) if crit_demand > 0 else 100.0

    return {
        "demand": demand,
        "supply": supply,
        "allocated": allocated,
        "unmet": unmet,
        "coverage_pct": coverage_pct,
        "cost": cost,
        "co2": co2,
        "grid_alloc": grid_alloc,
        "solar_alloc": solar_alloc,
        "battery_alloc": battery_alloc,
        "gen_alloc": gen_alloc,
        "grid_avail": grid_avail,
        "solar_avail": solar_avail,
        "battery_avail": battery_avail,
        "gen_avail": gen_avail,
        "renewable_pct": renewable_pct,
        "grid_pct": grid_pct,
        "critical_coverage_pct": crit_cov,
    }


def get_building_summary(df):
    """Aggregate electricity metrics for each building."""
    if df.empty:
        return pd.DataFrame()

    cols = [
        "energy_demand_kwh",
        "minimum_operational_need_kwh",
        "allocated_energy_kwh",
        "unmet_demand_kwh",
        "estimated_energy_cost_inr",
        "estimated_co2_kg",
    ]
    summary = (
        df.groupby(
            ["building", "building_category", "priority_level", "priority_score"],
            as_index=False,
        )[cols]
        .sum()
    )

    summary["coverage_pct"] = np.where(
        summary["energy_demand_kwh"] > 0,
        (summary["allocated_energy_kwh"] / summary["energy_demand_kwh"]) * 100,
        100.0,
    ).round(1)

    summary["status"] = np.select(
        [summary["coverage_pct"] >= 99.9, summary["coverage_pct"] > 0],
        ["Fully Supplied", "Partially Supplied"],
        default="Unserved",
    )

    return summary.sort_values(
        by=["priority_score", "energy_demand_kwh"], ascending=[False, False]
    ).reset_index(drop=True)


def get_source_summary(df):
    """Summarize available vs allocated energy for each power source."""
    kpis = calculate_kpis(df)
    sources = ["Grid", "Solar", "Battery", "Generator"]
    available = np.array([
        kpis["grid_avail"],
        kpis["solar_avail"],
        kpis["battery_avail"],
        kpis["gen_avail"],
    ])
    allocated = np.array([
        kpis["grid_alloc"],
        kpis["solar_alloc"],
        kpis["battery_alloc"],
        kpis["gen_alloc"],
    ])

    safe_available = np.where(available > 0, available, 1.0)
    utilization = np.where(available > 0, (allocated / safe_available) * 100, 0.0).round(1)
    total_alloc = allocated.sum()
    safe_total = total_alloc if total_alloc > 0 else 1.0
    share = np.where(total_alloc > 0, (allocated / safe_total) * 100, 0.0).round(1)

    return pd.DataFrame(
        {
            "Energy Source": sources,
            "Available (kWh)": np.round(available, 1),
            "Allocated (kWh)": np.round(allocated, 1),
            "Utilization (%)": utilization,
            "Share (%)": share,
        }
    )


def get_scenario_summary(df):
    """Compare KPIs across all 5 operational scenarios."""
    rows = []
    for scenario in SCENARIOS:
        sub = df[df["scenario"] == scenario]
        kpis = calculate_kpis(sub)
        rows.append(
            {
                "Scenario": scenario,
                "Demand (kWh)": round(kpis["demand"], 1),
                "Available Supply (kWh)": round(kpis["supply"], 1),
                "Allocated (kWh)": round(kpis["allocated"], 1),
                "Unmet Deficit (kWh)": round(kpis["unmet"], 1),
                "Coverage (%)": round(kpis["coverage_pct"], 1),
                "Cost (INR)": round(kpis["cost"], 0),
                "CO2 (kg)": round(kpis["co2"], 1),
            }
        )
    return pd.DataFrame(rows)


def get_priority_summary(df):
    """Aggregate demand and allocation coverage by priority tier."""
    if df.empty:
        return pd.DataFrame()

    cols = [
        "energy_demand_kwh",
        "minimum_operational_need_kwh",
        "allocated_energy_kwh",
        "unmet_demand_kwh",
    ]
    tier_df = (
        df.groupby(["priority_level", "priority_score"], as_index=False)[cols]
        .sum()
        .sort_values(by="priority_score", ascending=False)
        .reset_index(drop=True)
    )

    tier_df["Demand Coverage (%)"] = np.where(
        tier_df["energy_demand_kwh"] > 0,
        (tier_df["allocated_energy_kwh"] / tier_df["energy_demand_kwh"]) * 100,
        100.0,
    ).round(1)

    tier_df["Min Need Coverage (%)"] = np.where(
        tier_df["minimum_operational_need_kwh"] > 0,
        (tier_df["allocated_energy_kwh"] / tier_df["minimum_operational_need_kwh"]) * 100,
        100.0,
    ).round(1)

    return tier_df


def _new_figure(figsize=(8, 4.2)):
    """Create a Matplotlib Figure and Axes without pyplot."""
    fig = Figure(figsize=figsize)
    ax = fig.add_subplot(1, 1, 1)
    return fig, ax


def _clean_axes(ax, grid_axis="y"):
    """Apply clean visual styling to a Matplotlib axes."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis=grid_axis, linestyle="--", alpha=0.3)
    ax.set_axisbelow(True)


def plot_category_demand_vs_allocated(df):
    """Bar chart comparing Demand vs Allocated electricity by category."""
    cat_df = (
        df.groupby("building_category")[["energy_demand_kwh", "allocated_energy_kwh"]]
        .sum()
        .sort_values(by="energy_demand_kwh", ascending=False)
    )

    x = np.arange(len(cat_df))
    width = 0.35

    fig, ax = _new_figure((8, 4.2))
    ax.bar(x - width / 2, cat_df["energy_demand_kwh"], width, label="Demand", color="#5B5BD6")
    ax.bar(x + width / 2, cat_df["allocated_energy_kwh"], width, label="Allocated", color="#0F9D8A")

    ax.set_title("Demand vs. Allocated Energy by Category")
    ax.set_ylabel("Electricity (kWh)")
    ax.set_xticks(x)
    ax.set_xticklabels(cat_df.index, rotation=25, ha="right", fontsize=8.5)
    ax.legend()
    _clean_axes(ax, "y")
    fig.tight_layout()
    return fig


def plot_daily_trend(df):
    """Line chart showing daily Demand and Allocated energy over time."""
    daily = (
        df.groupby("date")[["energy_demand_kwh", "allocated_energy_kwh"]]
        .sum()
        .sort_index()
    )

    fig, ax = _new_figure((8, 4.2))
    ax.plot(daily.index, daily["energy_demand_kwh"], label="Demand", color="#5B5BD6", marker="o", markersize=3)
    ax.plot(daily.index, daily["allocated_energy_kwh"], label="Allocated", color="#0F9D8A", marker="s", markersize=3)

    step = max(1, len(daily) // 6)
    tick_positions = np.arange(0, len(daily), step)
    ax.set_xticks(tick_positions)
    ax.set_xticklabels([daily.index[i] for i in tick_positions], rotation=20, ha="right", fontsize=8.5)

    ax.set_title("Daily Campus Energy Trend")
    ax.set_ylabel("Electricity (kWh)")
    ax.legend()
    _clean_axes(ax, "y")
    fig.tight_layout()
    return fig


def plot_scenario_comparison(df):
    """Grouped bar chart comparing Demand, Allocated, and Unmet across scenarios."""
    scn_df = (
        df.groupby("scenario")[["energy_demand_kwh", "allocated_energy_kwh", "unmet_demand_kwh"]]
        .sum()
        .reindex(SCENARIOS)
        .fillna(0.0)
    )

    x = np.arange(len(SCENARIOS))
    width = 0.25

    fig, ax = _new_figure((9, 4.2))
    ax.bar(x - width, scn_df["energy_demand_kwh"], width, label="Demand", color="#5B5BD6")
    ax.bar(x, scn_df["allocated_energy_kwh"], width, label="Allocated", color="#0F9D8A")
    ax.bar(x + width, scn_df["unmet_demand_kwh"], width, label="Unmet Deficit", color="#DC2626")

    ax.set_title("Scenario Comparison (All 5 Conditions)")
    ax.set_ylabel("Electricity (kWh)")
    ax.set_xticks(x)
    ax.set_xticklabels(SCENARIOS, rotation=15, ha="right", fontsize=8.5)
    ax.legend()
    _clean_axes(ax, "y")
    fig.tight_layout()
    return fig


def plot_building_allocation(df):
    """Horizontal bar chart comparing Demand vs Allocated for each building."""
    b_df = (
        df.groupby("building")[["energy_demand_kwh", "allocated_energy_kwh"]]
        .sum()
        .sort_values(by="energy_demand_kwh", ascending=True)
    )

    y = np.arange(len(b_df))
    height = 0.36

    fig, ax = _new_figure((8.5, 5.5))
    ax.barh(y + height / 2, b_df["energy_demand_kwh"], height, label="Demand", color="#5B5BD6")
    ax.barh(y - height / 2, b_df["allocated_energy_kwh"], height, label="Allocated", color="#0F9D8A")

    ax.set_title("Building-Wise Demand vs. Allocated Energy")
    ax.set_xlabel("Electricity (kWh)")
    ax.set_yticks(y)
    ax.set_yticklabels(b_df.index, fontsize=8.5)
    ax.legend()
    _clean_axes(ax, "x")
    fig.tight_layout()
    return fig


def plot_source_mix_by_timeslot(df):
    """Stacked bar chart of energy sources across time slots."""
    cols = [
        "grid_energy_allocated_kwh",
        "solar_energy_allocated_kwh",
        "battery_energy_allocated_kwh",
        "generator_energy_allocated_kwh",
    ]
    slot_df = df.groupby("time_slot")[cols].sum().reindex(TIME_SLOTS).fillna(0.0)

    x = np.arange(len(TIME_SLOTS))
    grid = slot_df["grid_energy_allocated_kwh"].values
    solar = slot_df["solar_energy_allocated_kwh"].values
    battery = slot_df["battery_energy_allocated_kwh"].values
    gen = slot_df["generator_energy_allocated_kwh"].values

    fig, ax = _new_figure((8, 4.3))
    ax.bar(x, grid, 0.5, label="Grid", color="#5B5BD6")
    ax.bar(x, solar, 0.5, bottom=grid, label="Solar", color="#CA8A04")
    ax.bar(x, battery, 0.5, bottom=grid + solar, label="Battery", color="#16A34A")
    ax.bar(x, gen, 0.5, bottom=grid + solar + battery, label="Generator", color="#E2590F")

    ax.set_title("Energy Source Mix by Time Slot")
    ax.set_ylabel("Allocated Electricity (kWh)")
    ax.set_xticks(x)
    ax.set_xticklabels(TIME_SLOTS)
    ax.legend()
    _clean_axes(ax, "y")
    fig.tight_layout()
    return fig


def plot_critical_audit(df):
    """Compare Full Demand, Minimum Need, and Allocated Energy for Critical buildings."""
    crit_df = df[df["priority_level"] == "Critical"]
    fig, ax = _new_figure((8, 4.2))
    if crit_df.empty:
        ax.text(0.5, 0.5, "No Critical priority buildings selected", ha="center", va="center")
        ax.axis("off")
        return fig

    agg = (
        crit_df.groupby("building")[
            ["energy_demand_kwh", "minimum_operational_need_kwh", "allocated_energy_kwh"]
        ]
        .sum()
        .sort_values(by="energy_demand_kwh", ascending=False)
    )

    x = np.arange(len(agg))
    width = 0.25

    ax.bar(x - width, agg["energy_demand_kwh"], width, label="Full Demand", color="#5B5BD6")
    ax.bar(x, agg["minimum_operational_need_kwh"], width, label="Min Need", color="#E2590F")
    ax.bar(x + width, agg["allocated_energy_kwh"], width, label="Allocated", color="#16A34A")

    ax.set_title("Critical Buildings: Demand vs. Minimum Need vs. Allocated")
    ax.set_ylabel("Electricity (kWh)")
    ax.set_xticks(x)
    ax.set_xticklabels(agg.index, fontsize=8.5)
    ax.legend()
    _clean_axes(ax, "y")
    fig.tight_layout()
    return fig


def plot_demand_boxplot(df):
    """Box plot showing distribution of building electricity demand by time slot."""
    slots = [s for s in TIME_SLOTS if not df[df["time_slot"] == s].empty]
    data = [df[df["time_slot"] == s]["energy_demand_kwh"].values for s in slots]

    fig, ax = _new_figure((8, 4.5))
    if not data:
        ax.text(0.5, 0.5, "No data available", ha="center", va="center")
        ax.axis("off")
        return fig

    box = ax.boxplot(data, patch_artist=True)
    ax.set_xticks(np.arange(1, len(slots) + 1))
    ax.set_xticklabels(slots)
    colors = ["#5B5BD6", "#0F9D8A", "#E2590F", "#7C5BD6"]
    for patch, color in zip(box["boxes"], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.6)

    ax.set_title("Electricity Demand Distribution by Time Slot (Box Plot)")
    ax.set_xlabel("Time Slot")
    ax.set_ylabel("Building Demand (kWh)")
    _clean_axes(ax, "y")
    fig.tight_layout()
    return fig


def plot_demand_frequency_polygon(df):
    """Frequency polygon of building electricity demand using NumPy histogram."""
    values = df["energy_demand_kwh"].values

    fig, ax = _new_figure((8, 4.2))
    if len(values) == 0:
        ax.text(0.5, 0.5, "No data available", ha="center", va="center")
        ax.axis("off")
        return fig

    counts, bin_edges = np.histogram(values, bins=12)
    midpoints = (bin_edges[:-1] + bin_edges[1:]) / 2

    ax.plot(midpoints, counts, marker="o", linewidth=2, color="#5B5BD6", label="Frequency")
    ax.fill_between(midpoints, counts, color="#5B5BD6", alpha=0.15)

    ax.set_title("Building Electricity Demand Frequency Polygon")
    ax.set_xlabel("Electricity Demand (kWh)")
    ax.set_ylabel("Number of Records (Frequency)")
    ax.legend()
    _clean_axes(ax, "y")
    fig.tight_layout()
    return fig


def plot_source_pie_chart(df):
    """Pie chart showing percentage share of each energy source."""
    kpis = calculate_kpis(df)
    all_sources = [
        ("Grid", kpis["grid_alloc"], "#5B5BD6"),
        ("Solar", kpis["solar_alloc"], "#CA8A04"),
        ("Battery", kpis["battery_alloc"], "#16A34A"),
        ("Generator", kpis["gen_alloc"], "#E2590F"),
    ]
    active = [(name, val, col) for name, val, col in all_sources if val > 0]

    fig, ax = _new_figure((7, 4.3))
    if not active:
        ax.text(0.5, 0.5, "No allocated energy in current view", ha="center", va="center")
        ax.axis("off")
        return fig

    labels = [item[0] for item in active]
    sizes = [item[1] for item in active]
    colors = [item[2] for item in active]

    ax.pie(
        sizes,
        labels=labels,
        colors=colors,
        autopct="%1.1f%%",
        startangle=90,
        pctdistance=0.75,
    )
    ax.set_title("Energy Source Share (Pie Chart)")
    fig.tight_layout()
    return fig


def plot_demand_vs_co2_scatter(df):
    """Scatter plot showing relationship between electricity demand and CO2 emissions."""
    fig, ax = _new_figure((8, 4.2))
    if df.empty:
        ax.text(0.5, 0.5, "No data available", ha="center", va="center")
        ax.axis("off")
        return fig

    colors = {
        "Critical": "#DC2626",
        "High": "#EA580C",
        "Medium": "#CA8A04",
        "Low": "#0B84E5",
    }
    for priority in PRIORITY_LEVELS:
        sub = df[df["priority_level"] == priority]
        if not sub.empty:
            ax.scatter(
                sub["energy_demand_kwh"],
                sub["estimated_co2_kg"],
                label=priority,
                color=colors[priority],
                alpha=0.55,
                s=22,
            )

    ax.set_title("Electricity Demand vs. CO₂ Emissions (Scatter Plot)")
    ax.set_xlabel("Electricity Demand (kWh)")
    ax.set_ylabel("Estimated CO₂ Emissions (kg)")
    ax.legend()
    _clean_axes(ax, "both")
    fig.tight_layout()
    return fig
