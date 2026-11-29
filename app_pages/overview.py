"""Module 1: Executive Overview – Campus EnergyGuard.

Displays high-level campus energy KPIs, demand vs. supply allocation,
daily load trends, source distribution, and scenario benchmarks.
"""

from __future__ import annotations

import streamlit as st
import matplotlib.pyplot as plt

from utils import calculations, charts, data_loader, formatting
from utils.components import card_header, card_menu, section_header
from utils.definitions import DEFINITIONS

KPI_HEIGHT = 160
CHART_HEIGHT = 340

# Load data and read active filters
df = data_loader.load_dataset()
filters = data_loader.current_filters()
filtered_df = data_loader.filter_dataset(df, filters)

# Deduplicated supply and aggregated KPIs
kpis = calculations.compute_campus_kpis(filtered_df)


def export_csv() -> bytes:
    return data_loader.dataset_to_csv(filtered_df)


# Page Section Header
actions = section_header(
    "Campus Energy Operations",
    help="Campus-wide electricity demand, deduplicated supply, and allocation metrics.",
    sql="executive_kpis",
)
actions.badge("Simulated Data", icon=":material/science:", color="green")
actions.download_button(
    "Export View",
    export_csv,
    file_name="christ_energyguard_overview.csv",
    mime="text/csv",
    icon=":material/download:",
)

# -----------------------------------------------------------------------------
# Row 1: Primary Campus Energy KPIs
# -----------------------------------------------------------------------------
kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)

with kpi_col1:
    st.metric(
        "Total Electricity Demand",
        formatting.format_kwh(kpis["total_demand_kwh"]),
        delta=None,
        border=True,
        help="Total electricity requested by all campus facilities in the active view.",
    )

with kpi_col2:
    st.metric(
        "Available Supply (Deduplicated)",
        formatting.format_kwh(kpis["total_available_supply_kwh"]),
        delta=f"Grid: {kpis['grid_dependence_percent']:.0f}%",
        delta_color="off",
        border=True,
        help="Available electricity from Grid, Solar, Battery, and Generators. Deduplicated by date, time slot, and scenario.",
    )

with kpi_col3:
    st.metric(
        "Total Allocated Electricity",
        formatting.format_kwh(kpis["total_allocated_kwh"]),
        delta=f"{kpis['demand_coverage_percent']:.1f}% Coverage",
        delta_color="normal" if kpis["demand_coverage_percent"] >= 95 else "inverse",
        border=True,
        help="Electricity distributed across campus buildings based on priority tiers.",
    )

with kpi_col4:
    unmet_val = kpis["total_unmet_kwh"]
    st.metric(
        "Unmet Electricity Deficit",
        formatting.format_kwh(unmet_val),
        delta="Deficit" if unmet_val > 0 else "Fully Met",
        delta_color="inverse" if unmet_val > 0 else "off",
        border=True,
        help="Shortfall between electricity demand and allocated supply during supply deficits.",
    )

# -----------------------------------------------------------------------------
# Row 2: Secondary Operational & Financial KPIs
# -----------------------------------------------------------------------------
sec_col1, sec_col2, sec_col3 = st.columns(3)

with sec_col1:
    st.metric(
        "Demand Coverage Percentage",
        f"{kpis['demand_coverage_percent']:.1f}%",
        delta="Target: 100%",
        delta_color="normal" if kpis["demand_coverage_percent"] >= 99.9 else "inverse",
        border=True,
        help="Overall percentage of requested electricity successfully allocated to facilities.",
    )

with sec_col2:
    st.metric(
        "Estimated Electricity Cost",
        formatting.format_inr(kpis["total_cost_inr"]),
        delta=f"₹{(kpis['total_cost_inr'] / max(kpis['total_allocated_kwh'], 1)):.2f}/kWh avg",
        delta_color="off",
        border=True,
        help="Estimated operational electricity expenditure under utility and generator tariffs.",
    )

with sec_col3:
    st.metric(
        "Estimated CO₂ Emissions",
        formatting.format_co2(kpis["total_co2_kg"]),
        delta=f"{kpis['renewable_share_percent']:.1f}% Clean Share",
        delta_color="normal",
        border=True,
        help="Estimated carbon emissions associated with grid draw and diesel backup usage.",
    )

# -----------------------------------------------------------------------------
# Row 3: Visualizations – Demand vs Allocation & Daily Trends
# -----------------------------------------------------------------------------
chart_col1, chart_col2 = st.columns([1, 1])

with chart_col1.container(border=True):
    controls = card_header(
        "Electricity Demand vs. Allocation by Category",
        "Category-wise comparison of requested electricity vs allocated energy",
        certified=True,
    )
    card_menu(controls, "executive_kpis")
    fig1 = charts.demand_vs_allocation_chart(filtered_df)
    st.pyplot(fig1, use_container_width=True)
    plt.close(fig1)

with chart_col2.container(border=True):
    controls = card_header(
        "Daily Campus Energy Trends",
        "Time-series load profile and deficit curve across dates",
        certified=True,
    )
    card_menu(controls, "total_demand")
    fig2 = charts.daily_energy_trends_chart(filtered_df)
    st.pyplot(fig2, use_container_width=True)
    plt.close(fig2)

# -----------------------------------------------------------------------------
# Row 4: Visualizations – Energy Source Mix & Scenario Comparison
# -----------------------------------------------------------------------------
mix_col1, mix_col2 = st.columns([1, 1])

with mix_col1.container(border=True):
    controls = card_header(
        "Campus Energy Source Mix by Time Slot",
        "Stacked dispatch of Grid, Solar PV, Battery ESS, and Diesel Backup",
        certified=True,
    )
    card_menu(controls, "energy_sources")
    fig3 = charts.energy_source_mix_chart(filtered_df)
    st.pyplot(fig3, use_container_width=True)
    plt.close(fig3)

with mix_col2.container(border=True):
    controls = card_header(
        "Multi-Scenario Benchmark",
        "Comparison of demand, allocation, and unmet energy across all 5 operational conditions",
        certified=True,
    )
    card_menu(controls, "scenario_simulator")
    fig4 = charts.scenario_comparison_chart(df)
    st.pyplot(fig4, use_container_width=True)
    plt.close(fig4)

# Operational note
st.caption("Campus supply values are deduplicated across buildings.")
