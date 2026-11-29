"""Data loading, validation, caching, and filter management for CHRIST EnergyGuard."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
import pandas as pd
import streamlit as st

DATASET_PATHS = [
    Path(__file__).parent.parent / "data" / "christ_energyguard_large_dataset.csv",
    Path(__file__).parent.parent / "christ_energyguard_large_dataset.csv",
]

SCENARIOS = [
    "Normal Operation",
    "Peak Demand",
    "Grid Outage",
    "Low Solar Availability",
    "Severe Energy Shortage",
]

ALL_SCENARIOS_LABEL = "All Scenarios"
DEFAULT_SCENARIO = "Normal Operation"

BUILDINGS = [
    "Central Block",
    "Library",
    "Computer Science Block",
    "Science Laboratories",
    "Campus Medical Centre",
    "Administrative Block",
    "Auditorium",
    "Cafeteria",
    "Sports Complex",
    "Hostel Block A",
    "Hostel Block B",
    "Research and Innovation Block",
]

BUILDING_CATEGORIES = [
    "Academic",
    "Laboratory",
    "Healthcare",
    "Administration",
    "Events",
    "Food Services",
    "Sports",
    "Residential",
    "Research",
]

PRIORITY_LEVELS = ["Critical", "High", "Medium", "Low"]

TIME_SLOTS = ["Morning", "Afternoon", "Evening", "Night"]

ALLOCATION_STATUSES = ["Fully Supplied", "Partially Supplied", "Unserved"]

ENERGY_SOURCES = ["Grid", "Solar", "Battery", "Generator"]

REQUIRED_COLUMNS = [
    "date",
    "day_type",
    "time_slot",
    "scenario",
    "building",
    "building_category",
    "priority_level",
    "priority_score",
    "energy_demand_kwh",
    "minimum_operational_need_kwh",
    "grid_supply_available_kwh",
    "solar_supply_available_kwh",
    "battery_supply_available_kwh",
    "generator_supply_available_kwh",
    "total_campus_supply_kwh",
    "allocated_energy_kwh",
    "unmet_demand_kwh",
    "demand_coverage_percent",
    "allocation_status",
    "grid_energy_allocated_kwh",
    "solar_energy_allocated_kwh",
    "battery_energy_allocated_kwh",
    "generator_energy_allocated_kwh",
    "estimated_energy_cost_inr",
    "estimated_co2_kg",
]


@dataclass(frozen=True)
class Filters:
    """Global filters set in the toolbar and sidebar."""

    scenario: str
    time_slots: tuple[str, ...]
    categories: tuple[str, ...]
    buildings: tuple[str, ...]
    priority_levels: tuple[str, ...]
    date_range: tuple[date, date] | None = None
    annotations: bool = False

    def describe(self) -> str:
        scenario_desc = self.scenario
        slots_desc = (
            "All Time Slots"
            if len(self.time_slots) == len(TIME_SLOTS)
            else ", ".join(self.time_slots)
        )
        cat_desc = (
            "All Categories"
            if len(self.categories) == len(BUILDING_CATEGORIES)
            else f"{len(self.categories)} Categories"
        )
        prio_desc = (
            "All Priorities"
            if len(self.priority_levels) == len(PRIORITY_LEVELS)
            else ", ".join(self.priority_levels)
        )
        date_desc = (
            f"{self.date_range[0]} to {self.date_range[1]}"
            if self.date_range and len(self.date_range) == 2
            else "Oct 2026"
        )
        return f"{scenario_desc} · {slots_desc} · {cat_desc} · {prio_desc} · {date_desc}"


def current_filters() -> Filters:
    """Read the active filters from Streamlit Session State."""
    scenario = st.session_state.get("selected_scenario") or ALL_SCENARIOS_LABEL
    time_slots = tuple(st.session_state.get("selected_time_slots") or TIME_SLOTS)
    categories = tuple(st.session_state.get("selected_categories") or BUILDING_CATEGORIES)
    buildings = tuple(st.session_state.get("selected_buildings") or BUILDINGS)
    priority_levels = tuple(st.session_state.get("selected_priorities") or PRIORITY_LEVELS)
    date_range = st.session_state.get("selected_date_range")
    annotations = st.session_state.get("annotations", False)

    return Filters(
        scenario=scenario,
        time_slots=time_slots,
        categories=categories,
        buildings=buildings,
        priority_levels=priority_levels,
        date_range=date_range,
        annotations=annotations,
    )


@st.cache_data(ttl="1h", show_spinner="Loading CHRIST EnergyGuard dataset...")
def load_dataset() -> pd.DataFrame:
    """Load, validate, and clean the primary campus energy dataset."""
    target_path = None
    for p in DATASET_PATHS:
        if p.exists():
            target_path = p
            break

    if target_path is None:
        raise FileNotFoundError(
            f"Dataset not found. Checked: {[str(p) for p in DATASET_PATHS]}"
        )

    df = pd.read_csv(target_path)

    # Column validation
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Dataset is missing required columns: {missing}")

    # Clean types
    df["date"] = pd.to_datetime(df["date"]).dt.date
    numeric_cols = [
        "priority_score",
        "energy_demand_kwh",
        "minimum_operational_need_kwh",
        "grid_supply_available_kwh",
        "solar_supply_available_kwh",
        "battery_supply_available_kwh",
        "generator_supply_available_kwh",
        "total_campus_supply_kwh",
        "allocated_energy_kwh",
        "unmet_demand_kwh",
        "demand_coverage_percent",
        "grid_energy_allocated_kwh",
        "solar_energy_allocated_kwh",
        "battery_energy_allocated_kwh",
        "generator_energy_allocated_kwh",
        "estimated_energy_cost_inr",
        "estimated_co2_kg",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)

    # Ensure valid categories & categorical consistency
    df["building"] = df["building"].astype(str).str.strip()
    df["scenario"] = df["scenario"].astype(str).str.strip()
    df["building_category"] = df["building_category"].astype(str).str.strip()
    df["priority_level"] = df["priority_level"].astype(str).str.strip()
    df["time_slot"] = df["time_slot"].astype(str).str.strip()
    df["allocation_status"] = df["allocation_status"].astype(str).str.strip()

    return df


def filter_dataset(df: pd.DataFrame, filters: Filters) -> pd.DataFrame:
    """Apply global and interactive filters to the dataset."""
    filtered = df.copy()

    if filters.scenario and filters.scenario != ALL_SCENARIOS_LABEL:
        filtered = filtered[filtered["scenario"] == filters.scenario]

    if filters.time_slots:
        filtered = filtered[filtered["time_slot"].isin(filters.time_slots)]

    if filters.categories:
        filtered = filtered[filtered["building_category"].isin(filters.categories)]

    if filters.buildings:
        filtered = filtered[filtered["building"].isin(filters.buildings)]

    if filters.priority_levels:
        filtered = filtered[filtered["priority_level"].isin(filters.priority_levels)]

    if filters.date_range and len(filters.date_range) == 2:
        start_d, end_d = filters.date_range
        filtered = filtered[(filtered["date"] >= start_d) & (filtered["date"] <= end_d)]

    return filtered


def get_deduplicated_campus_supply(df: pd.DataFrame) -> pd.DataFrame:
    """
    Strict deduplication of campus supply records.
    Campus-level supply values are repeated across all 12 building rows
    for each (date, time_slot, scenario).
    This function extracts one supply record per (date, time_slot, scenario)
    to prevent 12x inflation.
    """
    supply_cols = [
        "date",
        "day_type",
        "time_slot",
        "scenario",
        "grid_supply_available_kwh",
        "solar_supply_available_kwh",
        "battery_supply_available_kwh",
        "generator_supply_available_kwh",
        "total_campus_supply_kwh",
    ]
    return df[supply_cols].drop_duplicates(subset=["date", "time_slot", "scenario"])


def dataset_to_csv(df: pd.DataFrame) -> bytes:
    """Convert dataframe to CSV bytes for export."""
    return df.to_csv(index=False).encode("utf-8")

