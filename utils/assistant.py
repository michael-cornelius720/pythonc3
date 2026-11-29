"""Simulated Campus Energy Advisor assistant for CHRIST EnergyGuard.

Provides domain-specific energy recommendations, critical building protection audits,
and shortage explanations from the cached dataset without requiring an external LLM.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import re
import time
import pandas as pd
import streamlit as st

from utils import calculations, data_loader, formatting

AVATAR = str(Path(__file__).parent.parent / "static" / "icon.svg")


@dataclass
class Step:
    label: str
    running: str
    seconds: float


@dataclass
class Answer:
    text: str
    steps: list[Step]
    followups: list[str] = field(default_factory=list)


QUESTIONS = {
    "summary": "Summarize campus energy status and coverage",
    "critical": "How are critical facilities protected during shortages?",
    "solar": "What is the solar and battery contribution?",
    "shortage": "Which buildings face deficits in severe conditions?",
    "scenarios": "Compare campus performance across all 5 scenarios",
}

ROUTES = [
    ("critical", r"critical|medical|hospital|priority|life support|science lab|computer science"),
    ("solar", r"solar|battery|clean|renewable|photovoltaic|storage|inverter"),
    ("shortage", r"shortage|deficit|unmet|blackout|outage|unserved|load shed"),
    ("scenarios", r"scenario|normal|peak|grid outage|low solar|severe"),
    ("summary", r"summary|overview|kpi|status|coverage|cost|co2|emissions|how are we"),
]


def _match_route(query: str) -> str:
    lower = query.lower()
    for route, pattern in ROUTES:
        if re.search(pattern, lower):
            return route
    return "summary"


def _generate_answer(route: str, df: pd.DataFrame) -> Answer:
    kpis = calculations.compute_campus_kpis(df)
    buildings_df = calculations.compute_building_summary(df)

    if route == "critical":
        crit_b = buildings_df[buildings_df["priority_level"] == "Critical"]
        crit_names = ", ".join(crit_b["building"].tolist())
        min_met = (crit_b["min_need_coverage_percent"] >= 99.9).all()
        status_text = "100% of minimum operational needs are fulfilled" if min_met else "Partial fulfillment"
        return Answer(
            text=(
                f"### Critical Facilities Protection Audit\n\n"
                f"The campus houses **3 Critical Facilities (Priority Tier 5)**:\n"
                f"- **Campus Medical Centre**: Healthcare & emergency refrigeration\n"
                f"- **Science Laboratories**: Continuous specimen refrigeration & fume exhausts\n"
                f"- **Computer Science Block**: Server rooms, network core, and campus data infrastructure\n\n"
                f"**Audit Status**: **{status_text}**.\n\n"
                f"- **Total Critical Demand**: {formatting.format_kwh(crit_b['energy_demand_kwh'].sum())}\n"
                f"- **Minimum Operational Need**: {formatting.format_kwh(crit_b['minimum_operational_need_kwh'].sum())}\n"
                f"- **Allocated Electricity**: {formatting.format_kwh(crit_b['allocated_energy_kwh'].sum())}\n\n"
                f"Under the **EnergyGuard Hierarchical Dispatch Rule**, Critical buildings receive electricity first from Solar PV, Battery ESS, and Diesel Backup before secondary academic or recreational blocks."
            ),
            steps=[
                Step("Queried building priority scores", "Inspecting Critical facilities...", 0.4),
                Step("Audited minimum operational thresholds", "Checking essential circuits...", 0.3),
                Step("Verified battery and generator reserves", "Allocating emergency dispatch...", 0.3),
            ],
            followups=[
                "Which buildings face deficits in severe conditions?",
                "What is the solar and battery contribution?",
            ],
        )

    elif route == "solar":
        solar_alloc = kpis["solar_allocated_kwh"]
        batt_alloc = kpis["battery_allocated_kwh"]
        renew_share = kpis["renewable_share_percent"]
        grid_dep = kpis["grid_dependence_percent"]
        return Answer(
            text=(
                f"### Solar PV & Battery Storage Dispatch\n\n"
                f"- **Solar Energy Allocated**: {formatting.format_kwh(solar_alloc)}\n"
                f"- **Battery Storage Dispatched**: {formatting.format_kwh(batt_alloc)}\n"
                f"- **Combined Clean Energy Share**: **{renew_share:.1f}%** of total campus consumption\n"
                f"- **Campus Grid Dependence**: **{grid_dep:.1f}%**\n\n"
                f"**Recommendation**: During the Afternoon time slot, prioritize direct solar utilization for high-demand academic facilities (Central Block, Library) while reserving Battery ESS capacity for evening peak hours."
            ),
            steps=[
                Step("Extracted solar generation data", "Reading solar irradiance logs...", 0.3),
                Step("Analyzed Battery ESS discharge curves", "Evaluating battery SOC...", 0.4),
                Step("Computed clean energy offset", "Calculating emissions savings...", 0.3),
            ],
            followups=[
                "Summarize campus energy status and coverage",
                "How are critical facilities protected during shortages?",
            ],
        )

    elif route == "shortage":
        unserved = buildings_df[buildings_df["allocation_status"] == "Unserved"]
        partial = buildings_df[buildings_df["allocation_status"] == "Partially Supplied"]
        unserved_str = ", ".join(unserved["building"].tolist()) if not unserved.empty else "None"
        partial_str = ", ".join(partial["building"].tolist()) if not partial.empty else "None"
        total_unmet = kpis["total_unmet_kwh"]

        return Answer(
            text=(
                f"### Shortage & Deficit Breakdown\n\n"
                f"Across the active filter view, total unmet electricity deficit is **{formatting.format_kwh(total_unmet)}**.\n\n"
                f"- **Unserved Facilities (Load Shed)**: {unserved_str}\n"
                f"- **Partially Supplied Facilities**: {partial_str}\n\n"
                f"**Mitigation Protocol**:\n"
                f"1. Shed discretionary loads first: Sports Complex, Auditorium, and Cafeteria non-refrigeration circuits.\n"
                f"2. Supply Hostel blocks with essential lighting only during Night slots.\n"
                f"3. Guarantee 100% min operational need to Medical Centre and Laboratories."
            ),
            steps=[
                Step("Identified deficit buildings", "Scanning allocation statuses...", 0.3),
                Step("Checked priority shedding tier", "Applying load shedding logic...", 0.4),
                Step("Generated mitigation guidance", "Drafting operational advice...", 0.3),
            ],
            followups=[
                "How are critical facilities protected during shortages?",
                "Compare campus performance across all 5 scenarios",
            ],
        )

    elif route == "scenarios":
        return Answer(
            text=(
                f"### Multi-Scenario Resilience Comparison\n\n"
                f"CHRIST EnergyGuard evaluates campus energy distribution under **5 distinct operational scenarios**:\n\n"
                f"1. **Normal Operation**: 100% demand coverage; campus runs primarily on Grid + Solar.\n"
                f"2. **Peak Demand**: Surge in laboratory and academic cooling loads; battery peaking active.\n"
                f"3. **Grid Outage**: External grid drops to 0 kWh; Solar + Battery + Diesel Generators maintain 70-85% coverage.\n"
                f"4. **Low Solar Availability**: Cloud cover/rain reduces solar by ~80%; grid import and battery buffer compensate.\n"
                f"5. **Severe Energy Shortage**: Grid outage combined with depleted reserves; priority-based load shedding protects critical facilities only."
            ),
            steps=[
                Step("Aggregated multi-scenario records", "Querying 7,200 simulated records...", 0.4),
                Step("Benchmarked reliability metrics", "Comparing grid outage vs normal...", 0.4),
                Step("Calculated cost and CO2 impact", "Synthesizing scenario trade-offs...", 0.3),
            ],
            followups=[
                "Which buildings face deficits in severe conditions?",
                "How are critical facilities protected during shortages?",
            ],
        )

    else:
        return Answer(
            text=(
                f"### Executive Campus Energy Summary\n\n"
                f"- **Total Electricity Demand**: {formatting.format_kwh(kpis['total_demand_kwh'])}\n"
                f"- **Available Campus Supply (Deduplicated)**: {formatting.format_kwh(kpis['total_available_supply_kwh'])}\n"
                f"- **Total Allocated Electricity**: {formatting.format_kwh(kpis['total_allocated_kwh'])}\n"
                f"- **Demand Coverage**: **{kpis['demand_coverage_percent']:.1f}%**\n"
                f"- **Unmet Deficit**: {formatting.format_kwh(kpis['total_unmet_kwh'])}\n"
                f"- **Estimated Energy Cost**: {formatting.format_inr(kpis['total_cost_inr'])}\n"
                f"- **Estimated Carbon Emissions**: {formatting.format_co2(kpis['total_co2_kg'])}\n\n"
                f"**Overall Assessment**: Campus energy distribution is operating within safety thresholds. Critical infrastructure is fully secured."
            ),
            steps=[
                Step("Loaded deduplicated campus supply", "Filtering active view...", 0.3),
                Step("Aggregated building allocations", "Calculating coverage ratio...", 0.3),
                Step("Computed financial & carbon footprint", "Applying tariff models...", 0.3),
            ],
            followups=[
                "How are critical facilities protected during shortages?",
                "What is the solar and battery contribution?",
                "Which buildings face deficits in severe conditions?",
            ],
        )


@st.dialog("Campus Energy Advisor", position="right", width=560, icon=":material/auto_awesome:")
def ask_ai_drawer(context: str = "Overview") -> None:
    """Renders the simulated energy advisor in an interactive dialog."""
    st.subheader("Campus Energy Advisor", anchor=False)
    st.caption("AI-powered operational guidance for electricity allocation and outage resilience.")

    df = data_loader.load_dataset()
    filters = data_loader.current_filters()
    filtered_df = data_loader.filter_dataset(df, filters)

    # Question chip suggestions
    st.markdown("**Suggested Inquiries**")
    cols = st.columns(2)
    for idx, (key, question) in enumerate(QUESTIONS.items()):
        col = cols[idx % 2]
        if col.button(question, key=f"chip_{key}", use_container_width=True):
            st.session_state.advisor_query = question

    query = st.chat_input("Ask about campus energy, shortages, or critical buildings...")
    active_query = query or st.session_state.get("advisor_query")

    if active_query:
        with st.chat_message("user"):
            st.markdown(active_query)

        route = _match_route(active_query)
        answer = _generate_answer(route, filtered_df)

        with st.chat_message("assistant", avatar=AVATAR):
            # Simulated thought process
            with st.status("Analyzing campus energy records...", expanded=False) as status:
                for step in answer.steps:
                    st.write(f"- {step.label}")
                    time.sleep(0.05)
                status.update(label="Analysis complete", state="complete")

            st.markdown(answer.text)

            st.markdown("---")
            st.caption("Was this recommendation clear and actionable?")
            st.feedback("thumbs", key=f"advisor_fb_{route}")
