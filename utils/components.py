"""Shared UI components for CHRIST EnergyGuard: headers, card menus, drawers, and tables."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal, TypeAlias
import pandas as pd
import streamlit as st

from utils import assistant, formatting
from utils.definitions import DEFINITIONS

if TYPE_CHECKING:
    from streamlit.delta_generator import DeltaGenerator

BadgeColor: TypeAlias = Literal[
    "red", "orange", "yellow", "blue", "green", "violet", "gray", "primary"
]

PRIORITY_BADGES: dict[str, BadgeColor] = {
    "Critical": "red",
    "High": "orange",
    "Medium": "yellow",
    "Low": "blue",
}

PRIORITY_ICONS = {
    "Critical": ":material/emergency:",
    "High": ":material/priority_high:",
    "Medium": ":material/low_priority:",
    "Low": ":material/arrow_downward:",
}

STATUS_BADGES: dict[str, BadgeColor] = {
    "Fully Supplied": "green",
    "Partially Supplied": "yellow",
    "Unserved": "red",
}

STATUS_ICONS = {
    "Fully Supplied": ":material/check_circle:",
    "Partially Supplied": ":material/warning:",
    "Unserved": ":material/cancel:",
}

VIEW_ACTION = ":material/visibility: View"
VERIFIED = ":green-badge[:material/verified:]"

_CARD_ACTIONS = {
    "ask": ":material/auto_awesome: Ask Energy Advisor",
    "measured": ":material/menu_book: What's measured",
    "sql": ":material/data_object: SQL logic",
    "feedback": ":material/rate_review: Feedback",
}


def section_header(
    title: str, *, help: str | None = None, sql: str | None = None
) -> DeltaGenerator:
    """Render a section title with right-aligned action container."""
    with st.container(horizontal=True, vertical_alignment="center"):
        st.subheader(title, help=help, anchor=False)
        actions = st.container(
            horizontal=True,
            horizontal_alignment="right",
            vertical_alignment="center",
            width="content",
        )
    if sql and sql in DEFINITIONS:
        with actions.popover("SQL", icon=":material/data_object:", type="tertiary"):
            st.caption(f"Warehouse logic for **{DEFINITIONS[sql].title}**")
            st.code(DEFINITIONS[sql].sql, language="sql")
    return actions


def card_header(
    title: str,
    caption: str | None = None,
    *,
    certified: bool = False,
    help: str | None = None,
) -> DeltaGenerator:
    """Render a card title row with an optional verified badge and right-aligned controls."""
    with st.container(horizontal=True, vertical_alignment="center", gap="small"):
        with st.container(gap=None):
            st.markdown(
                f"**{title}** {VERIFIED}" if certified else f"**{title}**", help=help
            )
            if caption:
                st.caption(caption)
        controls = st.container(
            horizontal=True,
            horizontal_alignment="right",
            vertical_alignment="center",
            width="content",
        )
    return controls


def card_menu(
    controls: DeltaGenerator,
    card: str,
    toggles: dict[str, str] | None = None,
    *,
    key: str | None = None,
) -> None:
    """Action menu with Ask AI, definition, SQL, and feedback options."""
    toggles = toggles or {}
    menu_key = key or f"{card}_menu"

    def label(option: str) -> str:
        if option in toggles:
            if st.session_state.get(option, False):
                return f":material/visibility_off: Hide {toggles[option]}"
            return f":material/add_chart: Show {toggles[option]}"
        return _CARD_ACTIONS.get(option, option)

    def flip_toggle() -> None:
        if st.session_state.get(menu_key) in toggles:
            flag = st.session_state[menu_key]
            st.session_state[flag] = not st.session_state.get(flag, False)

    choice = controls.menu_button(
        ":material/more_vert:",
        ["ask", *toggles, *(a for a in _CARD_ACTIONS if a != "ask")],
        format_func=label,
        type="tertiary",
        key=menu_key,
        help="More options",
        on_click=flip_toggle,
    )
    if choice == "ask":
        assistant.ask_ai_drawer(card)
    elif choice == "measured":
        definition_drawer(card)
    elif choice == "sql":
        sql_dialog(card)
    elif choice == "feedback":
        feedback_dialog(card)


@st.dialog("What's measured", position="right", width=520, icon=":material/menu_book:")
def definition_drawer(card: str) -> None:
    """Modal displaying metric logic, ownership, and SQL."""
    definition = DEFINITIONS.get(card, DEFINITIONS["executive_kpis"])
    st.subheader(definition.title, anchor=False)
    with st.container(horizontal=True, gap="small"):
        st.badge("Verified Metric", icon=":material/verified:", color="green")
        st.badge(definition.owner, icon=":material/domain:", color="gray")
        st.badge(definition.refresh, icon=":material/update:", color="gray")
    st.markdown(definition.measures)
    st.markdown("**Analytical SQL Logic**")
    st.code(definition.sql, language="sql")


@st.dialog("SQL logic", width="medium", icon=":material/data_object:")
def sql_dialog(card: str) -> None:
    """Modal displaying the backend warehouse SQL definition."""
    definition = DEFINITIONS.get(card, DEFINITIONS["executive_kpis"])
    st.caption(
        f"Query behind **{definition.title}**, refreshed {definition.refresh.lower()}"
    )
    st.code(definition.sql, language="sql")


@st.dialog("Feedback", icon=":material/rate_review:")
def feedback_dialog(card: str) -> None:
    """User feedback dialog."""
    definition = DEFINITIONS.get(card, DEFINITIONS["executive_kpis"])
    st.markdown(f"Is the calculation for **{definition.title}** accurate and clear?")
    rating = st.feedback("thumbs", key=f"{card}_rating")
    st.text_area(
        "Comments or optimization suggestions",
        placeholder="e.g. adjust generator dispatch threshold or solar rating",
        key=f"{card}_comment",
    )
    if st.button("Submit Feedback", type="primary", disabled=rating is None, key=f"{card}_send"):
        st.toast(f"Thank you! Campus Energy Operations will review this.", icon=":material/check:")
        st.rerun()


def building_columns(*, compact: bool = False, key: str) -> dict[str, Any]:
    """Column configuration for building dataframes."""
    columns: dict[str, Any] = {
        "view": st.column_config.ButtonColumn(
            "",
            type="tertiary",
            pinned=True,
            key=key,
            help="Open building energy profile",
        ),
        "building": st.column_config.TextColumn("Building", pinned=True),
        "building_category": st.column_config.TextColumn("Category"),
        "priority_level": st.column_config.TextColumn("Priority"),
        "energy_demand_kwh": st.column_config.NumberColumn("Demand", format="%.1f kWh"),
        "allocated_energy_kwh": st.column_config.NumberColumn("Allocated", format="%.1f kWh"),
        "unmet_demand_kwh": st.column_config.NumberColumn("Unmet Deficit", format="%.1f kWh"),
        "demand_coverage_percent": st.column_config.ProgressColumn(
            "Coverage",
            min_value=0,
            max_value=100,
            format="%.1f%%",
        ),
        "allocation_status": st.column_config.TextColumn("Status"),
        "minimum_operational_need_kwh": st.column_config.NumberColumn("Min Need", format="%.1f kWh"),
        "estimated_energy_cost_inr": st.column_config.NumberColumn("Cost", format="₹%,.0f"),
        "estimated_co2_kg": st.column_config.NumberColumn("CO₂", format="%.1f kg"),
    }
    if compact:
        for col in ["building_category", "minimum_operational_need_kwh", "estimated_energy_cost_inr", "estimated_co2_kg"]:
            columns[col] = None
    return columns


def format_building_table(df: pd.DataFrame) -> pd.DataFrame:
    """Prepares building summary dataframe for display with view action button."""
    table = df.copy()
    table["view"] = VIEW_ACTION
    preferred_order = [
        "view",
        "building",
        "priority_level",
        "building_category",
        "energy_demand_kwh",
        "allocated_energy_kwh",
        "unmet_demand_kwh",
        "demand_coverage_percent",
        "allocation_status",
        "minimum_operational_need_kwh",
        "estimated_energy_cost_inr",
        "estimated_co2_kg",
    ]
    cols = [c for c in preferred_order if c in table.columns]
    return table[cols]


@st.dialog("Building Energy Profile", position="right", width=580, icon=":material/domain:")
def building_drawer(building_name: str, full_df: pd.DataFrame) -> None:
    """Side drawer showing building energy profile, priority constraints, and operational facts."""
    b_df = full_df[full_df["building"] == building_name]
    if b_df.empty:
        st.warning(f"No records found for {building_name}.")
        return

    first_row = b_df.iloc[0]
    category = first_row["building_category"]
    priority = first_row["priority_level"]
    score = first_row["priority_score"]
    min_need = float(b_df["minimum_operational_need_kwh"].sum())
    demand = float(b_df["energy_demand_kwh"].sum())
    allocated = float(b_df["allocated_energy_kwh"].sum())
    unmet = float(b_df["unmet_demand_kwh"].sum())
    cost = float(b_df["estimated_energy_cost_inr"].sum())
    co2 = float(b_df["estimated_co2_kg"].sum())
    coverage = (allocated / demand * 100.0) if demand > 0 else 100.0

    st.subheader(building_name, anchor=False)
    with st.container(horizontal=True, gap="small"):
        st.badge(priority, icon=PRIORITY_ICONS.get(priority, ":material/flag:"), color=PRIORITY_BADGES.get(priority, "gray"))
        st.badge(category, icon=":material/category:", color="gray")
        st.badge(f"Priority Score: {score}/5", icon=":material/star:", color="primary")

    c1, c2, c3 = st.columns(3)
    c1.metric("Demand", formatting.format_kwh(demand), border=True)
    c2.metric("Allocated", formatting.format_kwh(allocated), f"{coverage:.1f}%", border=True)
    c3.metric("Deficit", formatting.format_kwh(unmet), delta_color="inverse" if unmet > 0 else "off", border=True)

    with st.container(border=True):
        st.markdown("**Operational Thresholds & Resilience**")
        st.table(
            {
                "Minimum Operational Need": formatting.format_kwh(min_need),
                "Min Need Coverage": f"{(allocated / min_need * 100.0):.1f}%" if min_need > 0 else "100%",
                "Estimated Energy Cost": formatting.format_inr(cost),
                "Estimated CO₂ Footprint": formatting.format_co2(co2),
                "Critical Facility Protected": "Yes (Tier 1)" if priority == "Critical" else "Standard Allocation",
            }
        )

    with st.container(horizontal=True, horizontal_alignment="right"):
        if st.button("Close Profile", type="primary", key="close_building_drawer"):
            st.rerun()


def open_clicked_building(table: pd.DataFrame, key: str, full_df: pd.DataFrame) -> None:
    """Detect click on view button and open building drawer."""
    click = st.session_state.get(key)
    if click is not None:
        idx = click.row
        if 0 <= idx < len(table):
            building_name = table.iloc[idx]["building"]
            building_drawer(building_name, full_df)
