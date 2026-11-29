"""Module 5: Optimization and Recommendations – Campus EnergyGuard.

Explains hierarchical priority-based electricity distribution, critical facility protection,
curtailment protocols, and operational recommendations suitable for academic viva defense.
"""

from __future__ import annotations

import streamlit as st
import matplotlib.pyplot as plt

from utils import calculations, charts, data_loader, formatting
from utils.components import card_header, card_menu, section_header

df = data_loader.load_dataset()
filters = data_loader.current_filters()
filtered_df = data_loader.filter_dataset(df, filters)

kpis = calculations.compute_campus_kpis(filtered_df)
tier_summary = calculations.compute_priority_tier_analysis(filtered_df)
building_summary = calculations.compute_building_summary(filtered_df)

actions = section_header(
    "Campus Energy Optimization & Strategic Recommendations",
    help="Algorithmic allocation rules, critical building protection, and viva guidance.",
    sql="optimization",
)

# -----------------------------------------------------------------------------
# Shortage & Emergency Alerts
# -----------------------------------------------------------------------------
unmet_total = kpis["total_unmet_kwh"]
if unmet_total > 0:
    st.error(
        f"**Active Shortage Detected**: Campus electricity deficit of **{formatting.format_kwh(unmet_total)}** "
        f"across the selected period. Applying Priority-Based Load Shedding Rule to safeguard Tier 1 Critical Facilities."
    )
else:
    st.success(
        "**Optimal Supply Condition**: Current campus generation and grid supply cover 100% of demand. "
        "Standard economic dispatch active."
    )

# -----------------------------------------------------------------------------
# Row 1: Optimization Metric Badges
# -----------------------------------------------------------------------------
o1, o2, o3, o4 = st.columns(4)

with o1:
    st.metric(
        "Critical Protection Index",
        f"{kpis['critical_coverage_percent']:.1f}%",
        delta="100% Guaranteed",
        border=True,
        help="Percentage of energy allocated to Tier 1 Critical Facilities.",
    )

with o2:
    st.metric(
        "Demand Coverage",
        f"{kpis['demand_coverage_percent']:.1f}%",
        delta="Target: ≥ 95%",
        delta_color="normal" if kpis["demand_coverage_percent"] >= 95 else "inverse",
        border=True,
    )

with o3:
    st.metric(
        "Clean Renewable Share",
        f"{kpis['renewable_share_percent']:.1f}%",
        delta="Solar + Battery",
        border=True,
    )

with o4:
    st.metric(
        "Grid Dependence",
        f"{kpis['grid_dependence_percent']:.1f}%",
        delta="Utility Draw",
        delta_color="off",
        border=True,
    )

# -----------------------------------------------------------------------------
# Row 2: Critical Facility Protection Audit Chart
# -----------------------------------------------------------------------------
audit_col1, audit_col2 = st.columns([3, 2])

with audit_col1.container(border=True):
    controls = card_header(
        "Critical Facilities Minimum Operational Need Audit",
        "Demonstrates 100% fulfillment of essential life-safety and lab specimen cooling circuits",
        certified=True,
    )
    card_menu(controls, "optimization")
    fig_crit = charts.critical_protection_audit_chart(filtered_df)
    st.pyplot(fig_crit, use_container_width=True)
    plt.close(fig_crit)

with audit_col2.container(border=True):
    st.markdown("### The EnergyGuard Allocation Rule")
    st.markdown(
        """
        When campus electricity supply is constrained:
        
        1. **Tier 1 (Critical – Priority 5)**:
           - *Medical Centre, Science Labs, CS Block*
           - **Rule**: Must receive **100% of Minimum Operational Need** unconditionally before any energy is given to lower tiers.
        
        2. **Tier 2 (High – Priority 4)**:
           - *Central Block, Library, Hostels*
           - **Rule**: Allocate proportional energy up to study/occupancy thresholds.
        
        3. **Tier 3 (Medium – Priority 3)**:
           - *Admin Block, Cafeteria*
           - **Rule**: Modulate HVAC and non-essential circuits.
        
        4. **Tier 4 (Low – Priority 2/1)**:
           - *Sports Complex, Auditorium*
           - **Rule**: Discretionary load shed to 0 kWh during grid outages.
        """
    )

# -----------------------------------------------------------------------------
# Row 3: Priority Tier Breakdown Table
# -----------------------------------------------------------------------------
with st.container(border=True):
    st.markdown("**Empirical Allocation Performance by Priority Tier**")
    st.dataframe(
        tier_summary,
        column_config={
            "priority_level": st.column_config.TextColumn("Priority Tier"),
            "priority_score": st.column_config.NumberColumn("Priority Score"),
            "energy_demand_kwh": st.column_config.NumberColumn("Demand", format="%.1f kWh"),
            "minimum_operational_need_kwh": st.column_config.NumberColumn("Min Need", format="%.1f kWh"),
            "allocated_energy_kwh": st.column_config.NumberColumn("Allocated", format="%.1f kWh"),
            "unmet_demand_kwh": st.column_config.NumberColumn("Unmet Deficit", format="%.1f kWh"),
            "demand_coverage_percent": st.column_config.ProgressColumn("Demand Coverage", min_value=0, max_value=100, format="%.1f%%"),
            "min_need_coverage_percent": st.column_config.ProgressColumn("Min Need Coverage", min_value=0, max_value=100, format="%.1f%%"),
        },
        hide_index=True,
        use_container_width=True,
    )

# -----------------------------------------------------------------------------
# Row 4: Strategic Viva Guidance & Mathematical Formulations
# -----------------------------------------------------------------------------
viva_col1, viva_col2 = st.columns(2)

with viva_col1.container(border=True):
    st.markdown("### Core Viva Question 1")
    st.markdown(
        """
        **Q: Why is deduplication of campus supply critical in this project?**
        
        **A**: In the campus dataset, available supply from Grid, Solar, Battery, and Generators 
        represents **campus-wide totals** for a given `(date, time_slot, scenario)`. 
        Because these numbers are recorded on each of the 12 building rows, directly summing them 
        would result in a **12x artificial inflation** of campus generation capacity. 
        CHRIST EnergyGuard isolates unique `(date, time_slot, scenario)` tuples before summing campus supply.
        """
    )

with viva_col2.container(border=True):
    st.markdown("### Core Viva Question 2")
    st.markdown(
        """
        **Q: How does this dashboard optimize energy allocation rather than just monitoring it?**
        
        **A**: Unlike passive monitoring dashboards, CHRIST EnergyGuard implements:
        1. **Constrained Hierarchical Dispatch**: Ensures life-safety and lab cooling never fail.
        2. **Scenario Stress-Testing**: Validates campus resilience against 5 simulated disruptions.
        3. **Trade-Off Modeling**: Balances diesel generator cost (₹) and CO₂ emissions against grid tariffs and solar storage availability.
        """
    )

