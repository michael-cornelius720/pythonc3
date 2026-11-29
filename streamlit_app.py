"""CHRIST EnergyGuard – Campus Energy Optimization and Management.

An intelligent campus energy analytics and optimization dashboard built with
Streamlit, Pandas, NumPy, and Matplotlib.

Preserves the Nimbus BI visual design language, compact card spacing,
typography, and responsive layout while transforming the underlying domain
to university campus electricity distribution and resilience.
"""

import os
os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib"

from pathlib import Path
import streamlit as st

from utils import assistant, data_loader

st.set_page_config(
    page_title="CHRIST EnergyGuard",
    page_icon=":material/bolt:",
    layout="wide",
)

STATIC = Path(__file__).parent / "static"
logo_variant = "dark" if st.context.theme.type == "dark" else "light"
st.logo(
    STATIC / f"logo-{logo_variant}.svg",
    icon_image=STATIC / "icon.svg",
    size="large",
)

# -----------------------------------------------------------------------------
# 5 Dashboard Modules via Multi-Page Navigation
# -----------------------------------------------------------------------------
page = st.navigation(
    [
        st.Page(
            "app_pages/overview.py",
            title="Executive Overview",
            icon=":material/dashboard:",
            default=True,
        ),
        st.Page(
            "app_pages/building_analytics.py",
            title="Building Analytics",
            icon=":material/domain:",
        ),
        st.Page(
            "app_pages/energy_sources.py",
            title="Energy Sources",
            icon=":material/solar_power:",
        ),
        st.Page(
            "app_pages/scenario_simulator.py",
            title="Scenario Simulator",
            icon=":material/tune:",
        ),
        st.Page(
            "app_pages/optimization.py",
            title="Optimization & Advice",
            icon=":material/psychology:",
        ),
    ],
    position="top",
)


def reset_filters() -> None:
    """Reset all interactive session filters to default."""
    st.session_state.selected_scenario = data_loader.ALL_SCENARIOS_LABEL
    st.session_state.selected_time_slots = []
    st.session_state.selected_categories = []
    st.session_state.selected_priorities = []
    st.session_state.selected_buildings = []
    st.session_state.annotations = False


# -----------------------------------------------------------------------------
# Sidebar: Operational Status & Academic Metadata
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### **CHRIST EnergyGuard**")
    st.caption("Campus Energy Optimization & Resilience")

    st.markdown("---")
    st.markdown("**Campus Operational Status**")
    active_scenario = st.session_state.get("selected_scenario", data_loader.ALL_SCENARIOS_LABEL)
    if active_scenario == "Severe Energy Shortage":
        st.error("Campus Deficit Alert: Prioritized Load Shedding Active")
    elif active_scenario == "Grid Outage":
        st.warning("Island Mode: Solar + Battery + Diesel Generators Active")
    elif active_scenario == "Peak Demand":
        st.info("High Campus Demand: Battery Peak Shaving Engaged")
    else:
        st.success("Normal Operation: Grid & Solar Synchronized")

# -----------------------------------------------------------------------------
# Top Header & Action Controls
# -----------------------------------------------------------------------------
with st.container(horizontal=True, vertical_alignment="center"):
    with st.container(gap=None):
        st.title(page.title, icon=page.icon, anchor=False)
        summary = st.empty()
    st.button(
        "Reset",
        icon=":material/restart_alt:",
        type="tertiary",
        on_click=reset_filters,
        help="Reset scenario and filters to default view",
    )
    if st.button(
        "Ask Energy Advisor",
        icon=":material/auto_awesome:",
        help="Open AI operational advisor with current filter context",
    ):
        assistant.ask_ai_drawer(page.title)

# -----------------------------------------------------------------------------
# Persistent Global Filter Toolbar
# -----------------------------------------------------------------------------
with st.container(horizontal=True, vertical_alignment="center", gap="medium"):
    st.segmented_control(
        "Scenario",
        [data_loader.ALL_SCENARIOS_LABEL, *data_loader.SCENARIOS],
        default=data_loader.ALL_SCENARIOS_LABEL,
        key="selected_scenario",
        label_visibility="collapsed",
    )
    with st.popover("Campus Filters", icon=":material/tune:"):
        st.pills(
            "Time Slots",
            data_loader.TIME_SLOTS,
            selection_mode="multi",
            key="selected_time_slots",
            help="Select one or more daily operational time slots.",
        )
        st.pills(
            "Building Categories",
            data_loader.BUILDING_CATEGORIES,
            selection_mode="multi",
            key="selected_categories",
            help="Filter campus facilities by functional category.",
        )
        st.pills(
            "Priority Levels",
            data_loader.PRIORITY_LEVELS,
            selection_mode="multi",
            key="selected_priorities",
            help="Filter by building life-safety and operational priority.",
        )
        st.caption("Filters update all 5 modules and charts dynamically.")
    st.toggle(
        "Annotations",
        value=False,
        key="annotations",
        help="Highlight critical operational thresholds on visual charts.",
    )

# Dynamic filter summary caption
summary.caption(data_loader.current_filters().describe())

# Execute the active page
page.run()
