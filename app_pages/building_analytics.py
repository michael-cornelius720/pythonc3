"""Module 2: Building Analytics – Campus EnergyGuard.

Deep-dive analysis of electricity demand, prioritized allocation, minimum operational needs,
and deficit distribution across all 12 CHRIST University campus facilities.
"""

from __future__ import annotations

import streamlit as st
import matplotlib.pyplot as plt

from utils import calculations, charts, data_loader, formatting
from utils.components import (
    PRIORITY_BADGES,
    card_header,
    card_menu,
    format_building_table,
    building_columns,
    open_clicked_building,
    section_header,
)

# Load data and read active filters
df = data_loader.load_dataset()
filters = data_loader.current_filters()
filtered_df = data_loader.filter_dataset(df, filters)

# Aggregate summary per building
building_summary = calculations.compute_building_summary(filtered_df)

# Header
actions = section_header(
    "Campus Building Energy Analytics",
    help="Facility-level electricity demand, priority distribution, and operational fulfillment.",
    sql="building_analytics",
)


def export_csv() -> bytes:
    return data_loader.dataset_to_csv(building_summary)


actions.download_button(
    "Export Building Data",
    export_csv,
    file_name="christ_energyguard_buildings.csv",
    mime="text/csv",
    icon=":material/download:",
)

# Quick search and filter bar
with st.container(horizontal=True, vertical_alignment="center"):
    search_query = st.text_input(
        "Search Buildings",
        placeholder="Filter by building name or category...",
        key="building_search",
        label_visibility="collapsed",
    )
    selected_status = st.pills(
        "Allocation Status",
        data_loader.ALLOCATION_STATUSES,
        selection_mode="multi",
        default=data_loader.ALLOCATION_STATUSES,
        key="b_status_filter",
        label_visibility="collapsed",
    )

# Filter building summary based on interactive pills and search box
display_df = building_summary.copy()
if selected_status:
    display_df = display_df[display_df["allocation_status"].isin(selected_status)]
if search_query:
    mask = (
        display_df["building"].str.contains(search_query, case=False, regex=False)
        | display_df["building_category"].str.contains(search_query, case=False, regex=False)
    )
    display_df = display_df[mask]

# -----------------------------------------------------------------------------
# Summary Metrics Row
# -----------------------------------------------------------------------------
m1, m2, m3, m4 = st.columns(4)
crit_buildings = display_df[display_df["priority_level"] == "Critical"]
fully_supplied_cnt = (display_df["allocation_status"] == "Fully Supplied").sum()
unserved_cnt = (display_df["allocation_status"] == "Unserved").sum()

m1.metric("Facilities Analyzed", f"{len(display_df)} Buildings", border=True)
m2.metric(
    "Critical Facilities",
    f"{len(crit_buildings)} Active",
    f"{(crit_buildings['allocated_energy_kwh'].sum() / max(crit_buildings['energy_demand_kwh'].sum(), 1) * 100):.1f}% Protected",
    border=True,
)
m3.metric("Fully Supplied", f"{fully_supplied_cnt} / {len(display_df)}", border=True)
m4.metric(
    "Load Shed / Unserved",
    f"{unserved_cnt} Facilities",
    delta="Deficit" if unserved_cnt > 0 else "None",
    delta_color="inverse" if unserved_cnt > 0 else "normal",
    border=True,
)

# -----------------------------------------------------------------------------
# Visualizations Row 1: Demand vs Allocation & Unmet Deficits
# -----------------------------------------------------------------------------
c1, c2 = st.columns([1, 1])

with c1.container(border=True):
    controls = card_header(
        "Building Electricity: Demand vs. Allocated",
        "Comparison of requested electricity against delivered supply",
        certified=True,
    )
    card_menu(controls, "building_analytics")
    fig_b1 = charts.building_demand_vs_allocation_chart(filtered_df)
    st.pyplot(fig_b1, use_container_width=True)
    plt.close(fig_b1)

with c2.container(border=True):
    controls = card_header(
        "Unmet Electricity Deficit by Priority Tier",
        "Red: Critical, Orange: High, Yellow: Medium, Blue: Low",
        certified=True,
    )
    card_menu(controls, "unmet_demand")
    fig_b2 = charts.building_unmet_demand_chart(filtered_df)
    st.pyplot(fig_b2, use_container_width=True)
    plt.close(fig_b2)

# -----------------------------------------------------------------------------
# Visualizations Row 2: Category Demand Share & Priority Tier Coverage
# -----------------------------------------------------------------------------
c3, c4 = st.columns([1, 1])

with c3.container(border=True):
    controls = card_header(
        "Demand Share by Campus Category",
        "Distribution of electricity demand across academic, residential, and lab zones",
        certified=True,
    )
    card_menu(controls, "total_demand")
    fig_b3 = charts.building_category_pie_chart(filtered_df)
    st.pyplot(fig_b3, use_container_width=True)
    plt.close(fig_b3)

with c4.container(border=True):
    controls = card_header(
        "Priority Tier Compliance Audit",
        "Total Demand Coverage % vs. Minimum Operational Need Coverage %",
        certified=True,
    )
    card_menu(controls, "optimization")
    fig_b4 = charts.priority_coverage_chart(filtered_df)
    st.pyplot(fig_b4, use_container_width=True)
    plt.close(fig_b4)

# -----------------------------------------------------------------------------
# Interactive Building Table with Detail Drawer
# -----------------------------------------------------------------------------
with st.container(border=True):
    t_controls = card_header(
        "Campus Facility Energy Ledger",
        "Click the View button to inspect operational details, thresholds, and resilience metrics for any building.",
        certified=True,
    )
    t_controls.badge(f"{len(display_df)} Buildings", color="gray")

    formatted_table = format_building_table(display_df)
    st.dataframe(
        formatted_table,
        column_config=building_columns(key="building_table_click"),
        hide_index=True,
        use_container_width=True,
    )

    open_clicked_building(formatted_table, "building_table_click", filtered_df)

