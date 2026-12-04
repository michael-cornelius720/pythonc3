"""CHRIST EnergyGuard - Simple Campus Energy Optimization Dashboard.

Built using only Streamlit, Pandas, NumPy, and Matplotlib.
"""

import streamlit as st

import energy_analysis as ea

st.set_page_config(
    page_title="CHRIST EnergyGuard",
    page_icon=":material/bolt:",
    layout="wide",
)


@st.cache_data
def load_cached_data():
    return ea.load_data()


def reset_filters():
    st.session_state.scenario_filter = "All Scenarios"
    st.session_state.slot_filter = ea.TIME_SLOTS
    st.session_state.priority_filter = ea.PRIORITY_LEVELS


# Load dataset
df = load_cached_data()

# Sidebar filters
with st.sidebar:
    st.title("CHRIST EnergyGuard")
    st.caption("Campus Energy Analytics & Optimization")
    st.divider()

    selected_scenario = st.selectbox(
        "Operational Scenario",
        ["All Scenarios"] + ea.SCENARIOS,
        key="scenario_filter",
    )
    selected_slots = st.multiselect(
        "Time Slots",
        ea.TIME_SLOTS,
        default=ea.TIME_SLOTS,
        key="slot_filter",
    )
    selected_priorities = st.multiselect(
        "Priority Levels",
        ea.PRIORITY_LEVELS,
        default=ea.PRIORITY_LEVELS,
        key="priority_filter",
    )

    st.button("Reset Filters", on_click=reset_filters, width="stretch")
    st.divider()

    if selected_scenario == "Severe Energy Shortage":
        st.error("Severe Shortage: Load shedding active for non-critical blocks.")
    elif selected_scenario == "Grid Outage":
        st.warning("Grid Outage: Running on Solar, Battery, and Diesel Generators.")
    elif selected_scenario == "Peak Demand":
        st.info("Peak Demand: High campus load, Battery support engaged.")
    else:
        st.success("Normal / Balanced Operation")

# Apply filters
filtered_df = ea.filter_data(df, selected_scenario, selected_slots, selected_priorities)

st.title("CHRIST EnergyGuard Dashboard")
st.caption(
    f"Scenario: {selected_scenario} | Records shown: {len(filtered_df):,} / {len(df):,}"
)

if filtered_df.empty:
    st.warning("No records match the selected filters. Please adjust the sidebar filters.")
    st.stop()

kpis = ea.calculate_kpis(filtered_df)

# Four main tabs replacing multiple separate page files
tab1, tab2, tab3, tab4 = st.tabs(
    ["Overview", "Building Analytics", "Energy Sources", "Optimization & Scenarios"]
)

# -------------------------------------------------------------------------
# Tab 1: Executive Overview
# -------------------------------------------------------------------------
with tab1:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Demand", f"{kpis['demand']:,.0f} kWh", border=True)
    c2.metric("Available Supply (Deduplicated)", f"{kpis['supply']:,.0f} kWh", border=True)
    c3.metric(
        "Allocated Energy",
        f"{kpis['allocated']:,.0f} kWh",
        f"{kpis['coverage_pct']:.1f}% Coverage",
        border=True,
    )
    c4.metric(
        "Unmet Deficit",
        f"{kpis['unmet']:,.0f} kWh",
        delta="Deficit" if kpis["unmet"] > 0 else "Fully Met",
        delta_color="inverse" if kpis["unmet"] > 0 else "off",
        border=True,
    )

    s1, s2, s3 = st.columns(3)
    s1.metric("Demand Coverage", f"{kpis['coverage_pct']:.1f}%", border=True)
    s2.metric("Estimated Cost", f"₹{kpis['cost']:,.0f}", border=True)
    s3.metric("Estimated CO₂ Emissions", f"{kpis['co2']:,.1f} kg", border=True)

    col_left, col_right = st.columns(2)
    with col_left:
        fig1 = ea.plot_category_demand_vs_allocated(filtered_df)
        st.pyplot(fig1, width="stretch")

    with col_right:
        fig2 = ea.plot_daily_trend(filtered_df)
        st.pyplot(fig2, width="stretch")

    col_bot_left, col_bot_right = st.columns(2)
    with col_bot_left:
        fig3 = ea.plot_scenario_comparison(df)
        st.pyplot(fig3, width="stretch")

    with col_bot_right:
        fig4 = ea.plot_demand_frequency_polygon(filtered_df)
        st.pyplot(fig4, width="stretch")

# -------------------------------------------------------------------------
# Tab 2: Building Analytics
# -------------------------------------------------------------------------
with tab2:
    building_df = ea.get_building_summary(filtered_df)

    search = st.text_input("Search Building", placeholder="Type a building name...")
    if search:
        building_df = building_df[
            building_df["building"].str.contains(search, case=False, regex=False)
        ]

    m1, m2, m3 = st.columns(3)
    m1.metric("Buildings Shown", f"{len(building_df)}", border=True)
    m2.metric(
        "Fully Supplied",
        f"{(building_df['status'] == 'Fully Supplied').sum()}",
        border=True,
    )
    m3.metric(
        "Unserved Buildings",
        f"{(building_df['status'] == 'Unserved').sum()}",
        border=True,
    )

    col_b1, col_b2 = st.columns(2)
    with col_b1:
        fig_b = ea.plot_building_allocation(filtered_df)
        st.pyplot(fig_b, width="stretch")

    with col_b2:
        fig_box = ea.plot_demand_boxplot(filtered_df)
        st.pyplot(fig_box, width="stretch")

    st.subheader("Building Energy Summary Table")
    st.dataframe(building_df, hide_index=True, width="stretch")

# -------------------------------------------------------------------------
# Tab 3: Energy Sources
# -------------------------------------------------------------------------
with tab3:
    src_c1, src_c2, src_c3, src_c4 = st.columns(4)
    src_c1.metric("Grid Allocated", f"{kpis['grid_alloc']:,.0f} kWh", border=True)
    src_c2.metric("Solar Allocated", f"{kpis['solar_alloc']:,.0f} kWh", border=True)
    src_c3.metric("Battery Allocated", f"{kpis['battery_alloc']:,.0f} kWh", border=True)
    src_c4.metric("Generator Allocated", f"{kpis['gen_alloc']:,.0f} kWh", border=True)

    st.info(
        f"Clean Renewable Share (Solar + Battery): **{kpis['renewable_pct']:.1f}%** | "
        f"Grid Dependence: **{kpis['grid_pct']:.1f}%**"
    )

    col_src1, col_src2 = st.columns(2)
    with col_src1:
        fig_s = ea.plot_source_mix_by_timeslot(filtered_df)
        st.pyplot(fig_s, width="stretch")

    with col_src2:
        fig_pie = ea.plot_source_pie_chart(filtered_df)
        st.pyplot(fig_pie, width="stretch")

    st.subheader("Source Utilization Table")
    source_df = ea.get_source_summary(filtered_df)
    st.dataframe(source_df, hide_index=True, width="stretch")

# -------------------------------------------------------------------------
# Tab 4: Optimization & Scenarios
# -------------------------------------------------------------------------
with tab4:
    if kpis["unmet"] > 0:
        st.error(
            f"Active Shortage: {kpis['unmet']:,.0f} kWh unmet. "
            "Priority allocation protects Tier 1 Critical buildings first."
        )
    else:
        st.success("Optimal Supply: 100% of campus electricity demand is covered.")

    col_opt1, col_opt2 = st.columns([3, 2])
    with col_opt1:
        fig_crit = ea.plot_critical_audit(filtered_df)
        st.pyplot(fig_crit, width="stretch")

    with col_opt2:
        st.subheader("Priority Allocation Rule")
        st.markdown(
            """
            When electricity supply is limited, power is distributed by priority:
            1. **Critical (Score 5)**: Medical Centre, Science Labs, CS Block — minimum operational need protected first.
            2. **High (Score 4)**: Central Block, Library, Hostels, Research Block.
            3. **Medium (Score 3)**: Administrative Block, Cafeteria.
            4. **Low (Score 1–2)**: Sports Complex, Auditorium — shed first during severe shortages.
            """
        )

    st.subheader("Priority Tier Summary")
    tier_df = ea.get_priority_summary(filtered_df)
    st.dataframe(tier_df, hide_index=True, width="stretch")

    st.subheader("All Scenarios Comparison")
    scn_df = ea.get_scenario_summary(df)
    st.dataframe(scn_df, hide_index=True, width="stretch")
