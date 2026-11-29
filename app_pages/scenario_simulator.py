"""Module 4: Scenario Simulator – Campus EnergyGuard.

Interactive what-if simulator testing campus electricity distribution and resilience
across actual dataset records for Normal Operation, Peak Demand, Grid Outage,
Low Solar Availability, and Severe Energy Shortage.
"""

from __future__ import annotations

import streamlit as st
import matplotlib.pyplot as plt

from utils import calculations, charts, data_loader, formatting
from utils.components import card_header, card_menu, section_header

df = data_loader.load_dataset()

# Page Header
actions = section_header(
    "Campus Electricity Scenario Simulator",
    help="Interactive simulation driven by 7,200 empirical dataset records.",
    sql="scenario_simulator",
)

# -----------------------------------------------------------------------------
# Scenario Selector & Controls
# -----------------------------------------------------------------------------
with st.container(border=True):
    st.markdown("**Select Campus Operational Scenario**")
    scenario_choice = st.segmented_control(
        "Operational Condition",
        data_loader.SCENARIOS,
        default="Grid Outage",
        key="sim_scenario_selector",
        label_visibility="collapsed",
    )

# Filter dataset for selected scenario
scenario_df = df[df["scenario"] == scenario_choice]

# Baseline: Normal Operation for delta comparisons
baseline_df = df[df["scenario"] == "Normal Operation"]
baseline_kpis = calculations.compute_campus_kpis(baseline_df)
sim_kpis = calculations.compute_campus_kpis(scenario_df)

# Deltas against Normal Operation baseline
demand_delta = formatting.signed_pct(formatting.change(sim_kpis["total_demand_kwh"], baseline_kpis["total_demand_kwh"]))
supply_delta = formatting.signed_pct(formatting.change(sim_kpis["total_available_supply_kwh"], baseline_kpis["total_available_supply_kwh"]))
coverage_delta = formatting.signed_pts(sim_kpis["demand_coverage_percent"] - baseline_kpis["demand_coverage_percent"])
cost_delta = formatting.signed_pct(formatting.change(sim_kpis["total_cost_inr"], baseline_kpis["total_cost_inr"]))

# -----------------------------------------------------------------------------
# Scenario Impact KPIs
# -----------------------------------------------------------------------------
sim_c1, sim_c2, sim_c3, sim_c4 = st.columns(4)

with sim_c1:
    st.metric(
        "Simulated Demand",
        formatting.format_kwh(sim_kpis["total_demand_kwh"]),
        delta=f"{demand_delta} vs Normal" if demand_delta else None,
        border=True,
    )

with sim_c2:
    st.metric(
        "Available Supply (Deduplicated)",
        formatting.format_kwh(sim_kpis["total_available_supply_kwh"]),
        delta=f"{supply_delta} vs Normal" if supply_delta else None,
        delta_color="normal" if sim_kpis["total_available_supply_kwh"] >= baseline_kpis["total_available_supply_kwh"] else "inverse",
        border=True,
    )

with sim_c3:
    st.metric(
        "Demand Coverage",
        f"{sim_kpis['demand_coverage_percent']:.1f}%",
        delta=f"{coverage_delta}" if coverage_delta else None,
        delta_color="normal" if sim_kpis["demand_coverage_percent"] >= 95 else "inverse",
        border=True,
    )

with sim_c4:
    st.metric(
        "Unmet Deficit",
        formatting.format_kwh(sim_kpis["total_unmet_kwh"]),
        delta="Deficit Occurring" if sim_kpis["total_unmet_kwh"] > 0 else "0 kWh Deficit",
        delta_color="inverse" if sim_kpis["total_unmet_kwh"] > 0 else "normal",
        border=True,
    )

# -----------------------------------------------------------------------------
# Scenario Insights & Facility Status
# -----------------------------------------------------------------------------
b_summary = calculations.compute_building_summary(scenario_df)
unserved = b_summary[b_summary["allocation_status"] == "Unserved"]
partial = b_summary[b_summary["allocation_status"] == "Partially Supplied"]
crit_protected = (
    b_summary[b_summary["priority_level"] == "Critical"]["min_need_coverage_percent"] >= 99.9
).all()

col_status1, col_status2 = st.columns([1, 1])

with col_status1.container(border=True):
    st.markdown(f"### Operational Assessment: **{scenario_choice}**")
    if scenario_choice == "Normal Operation":
        st.success("All 12 campus buildings receive 100% of requested electricity. Zero deficits reported.")
    elif scenario_choice == "Peak Demand":
        st.info("Peak cooling and laboratory surge. Battery ESS active; all essential facilities remain fully supplied.")
    elif scenario_choice == "Grid Outage":
        st.warning("External grid down (0 kWh). Island mode active: Solar PV + Battery + Diesel backup sustain campus life-safety.")
    elif scenario_choice == "Low Solar Availability":
        st.warning("Solar irradiance dropped significantly (~80% reduction). Grid imports and storage buffering absorb the gap.")
    else:  # Severe Energy Shortage
        st.error("Severe supply constraints. Prioritized load shedding active: non-essential buildings shed to protect medical and research labs.")

    st.markdown(
        f"- **Critical Infrastructure Status**: {'Protected (100% Min Need Fulfilled)' if crit_protected else 'Alert: Partial Critical Deficit'}\n"
        f"- **Unserved Facilities (Load Shed)**: {len(unserved)} buildings\n"
        f"- **Partially Supplied Facilities**: {len(partial)} buildings\n"
        f"- **Estimated Operational Cost**: {formatting.format_inr(sim_kpis['total_cost_inr'])}\n"
        f"- **Estimated Carbon Impact**: {formatting.format_co2(sim_kpis['total_co2_kg'])}"
    )

with col_status2.container(border=True):
    st.markdown("### Disruption Protocol")
    if not unserved.empty:
        st.markdown("**Shedded / Unserved Facilities:**")
        for _, row in unserved.iterrows():
            st.markdown(f"- :red-badge[Unserved] **{row['building']}** ({row['building_category']}) – Deficit: {formatting.format_kwh(row['unmet_demand_kwh'])}")
    else:
        st.markdown("No facilities have been unserved under this operational condition.")

    if not partial.empty:
        st.markdown("**Partially Supplied Facilities:**")
        for _, row in partial.head(4).iterrows():
            st.markdown(f"- :yellow-badge[{row['demand_coverage_percent']:.0f}%] **{row['building']}** – Supplied: {formatting.format_kwh(row['allocated_energy_kwh'])}")

# -----------------------------------------------------------------------------
# Visualizations: Building Impact Stacked Chart
# -----------------------------------------------------------------------------
with st.container(border=True):
    controls = card_header(
        f"Facility Allocation & Deficit Under '{scenario_choice}'",
        "Green: Supplied Energy, Red: Unmet Deficit across all 12 facilities",
        certified=True,
    )
    card_menu(controls, "scenario_simulator")
    fig_sim = charts.scenario_building_impact_chart(scenario_df)
    st.pyplot(fig_sim, use_container_width=True)
    plt.close(fig_sim)

# -----------------------------------------------------------------------------
# Full Multi-Scenario Comparison Table
# -----------------------------------------------------------------------------
with st.container(border=True):
    st.markdown("**Cross-Scenario Empirical Comparison (Deduplicated Campus Totals)**")
    scn_table = calculations.compute_scenario_comparison_table(df)
    st.dataframe(
        scn_table,
        column_config={
            "Scenario": st.column_config.TextColumn("Scenario"),
            "Demand (kWh)": st.column_config.NumberColumn("Demand", format="%.0f kWh"),
            "Supply (kWh)": st.column_config.NumberColumn("Available Supply", format="%.0f kWh"),
            "Allocated (kWh)": st.column_config.NumberColumn("Allocated", format="%.0f kWh"),
            "Unmet (kWh)": st.column_config.NumberColumn("Unmet Deficit", format="%.0f kWh"),
            "Coverage (%)": st.column_config.ProgressColumn("Coverage", min_value=0, max_value=100, format="%.1f%%"),
            "Grid Dependence (%)": st.column_config.NumberColumn("Grid Dep.", format="%.1f%%"),
            "Cost (₹)": st.column_config.NumberColumn("Cost", format="₹%,.0f"),
            "CO₂ (kg)": st.column_config.NumberColumn("CO₂", format="%.0f kg"),
            "Unserved Buildings": st.column_config.NumberColumn("Unserved Bldgs"),
        },
        hide_index=True,
        use_container_width=True,
    )

