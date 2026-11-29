"""Campus energy calculations, priority aggregation, deduplicated supply, and scenario metrics."""

from __future__ import annotations

from typing import Any
import numpy as np
import pandas as pd
from utils.data_loader import get_deduplicated_campus_supply


def compute_campus_kpis(df: pd.DataFrame) -> dict[str, Any]:
    """
    Calculate executive campus KPIs.
    Strictly deduplicates campus-level supply to prevent 12x inflation.
    """
    if df.empty:
        return {
            "total_demand_kwh": 0.0,
            "total_available_supply_kwh": 0.0,
            "total_allocated_kwh": 0.0,
            "total_unmet_kwh": 0.0,
            "demand_coverage_percent": 100.0,
            "total_cost_inr": 0.0,
            "total_co2_kg": 0.0,
            "total_min_need_kwh": 0.0,
            "grid_available_kwh": 0.0,
            "solar_available_kwh": 0.0,
            "battery_available_kwh": 0.0,
            "generator_available_kwh": 0.0,
            "grid_allocated_kwh": 0.0,
            "solar_allocated_kwh": 0.0,
            "battery_allocated_kwh": 0.0,
            "generator_allocated_kwh": 0.0,
            "grid_dependence_percent": 0.0,
            "renewable_share_percent": 0.0,
            "critical_coverage_percent": 100.0,
            "record_count": 0,
        }

    total_demand = float(df["energy_demand_kwh"].sum())
    total_allocated = float(df["allocated_energy_kwh"].sum())
    total_unmet = float(df["unmet_demand_kwh"].sum())
    total_cost = float(df["estimated_energy_cost_inr"].sum())
    total_co2 = float(df["estimated_co2_kg"].sum())
    total_min_need = float(df["minimum_operational_need_kwh"].sum())

    coverage_pct = (total_allocated / total_demand * 100.0) if total_demand > 0 else 100.0

    # Source-wise allocated (from building rows)
    grid_allocated = float(df["grid_energy_allocated_kwh"].sum())
    solar_allocated = float(df["solar_energy_allocated_kwh"].sum())
    battery_allocated = float(df["battery_energy_allocated_kwh"].sum())
    gen_allocated = float(df["generator_energy_allocated_kwh"].sum())

    grid_dependence = (grid_allocated / total_allocated * 100.0) if total_allocated > 0 else 0.0
    renewable_share = (
        ((solar_allocated + battery_allocated) / total_allocated * 100.0)
        if total_allocated > 0
        else 0.0
    )

    # Deduplicated campus-level supply
    dedup_supply = get_deduplicated_campus_supply(df)
    total_avail_supply = float(dedup_supply["total_campus_supply_kwh"].sum())
    grid_avail = float(dedup_supply["grid_supply_available_kwh"].sum())
    solar_avail = float(dedup_supply["solar_supply_available_kwh"].sum())
    battery_avail = float(dedup_supply["battery_supply_available_kwh"].sum())
    gen_avail = float(dedup_supply["generator_supply_available_kwh"].sum())

    # Critical facilities coverage
    critical_df = df[df["priority_level"] == "Critical"]
    crit_demand = float(critical_df["energy_demand_kwh"].sum())
    crit_allocated = float(critical_df["allocated_energy_kwh"].sum())
    crit_coverage = (crit_allocated / crit_demand * 100.0) if crit_demand > 0 else 100.0

    return {
        "total_demand_kwh": total_demand,
        "total_available_supply_kwh": total_avail_supply,
        "total_allocated_kwh": total_allocated,
        "total_unmet_kwh": total_unmet,
        "demand_coverage_percent": coverage_pct,
        "total_cost_inr": total_cost,
        "total_co2_kg": total_co2,
        "total_min_need_kwh": total_min_need,
        "grid_available_kwh": grid_avail,
        "solar_available_kwh": solar_avail,
        "battery_available_kwh": battery_avail,
        "generator_available_kwh": gen_avail,
        "grid_allocated_kwh": grid_allocated,
        "solar_allocated_kwh": solar_allocated,
        "battery_allocated_kwh": battery_allocated,
        "generator_allocated_kwh": gen_allocated,
        "grid_dependence_percent": grid_dependence,
        "renewable_share_percent": renewable_share,
        "critical_coverage_percent": crit_coverage,
        "record_count": len(df),
    }


def compute_building_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Group metrics by building with priority and operational need analysis."""
    if df.empty:
        return pd.DataFrame()

    grouped = (
        df.groupby(
            ["building", "building_category", "priority_level", "priority_score"],
            as_index=False,
        )
        .agg(
            {
                "energy_demand_kwh": "sum",
                "minimum_operational_need_kwh": "sum",
                "allocated_energy_kwh": "sum",
                "unmet_demand_kwh": "sum",
                "estimated_energy_cost_inr": "sum",
                "estimated_co2_kg": "sum",
                "grid_energy_allocated_kwh": "sum",
                "solar_energy_allocated_kwh": "sum",
                "battery_energy_allocated_kwh": "sum",
                "generator_energy_allocated_kwh": "sum",
            }
        )
    )

    grouped["demand_coverage_percent"] = np.where(
        grouped["energy_demand_kwh"] > 0,
        (grouped["allocated_energy_kwh"] / grouped["energy_demand_kwh"]) * 100.0,
        100.0,
    ).round(1)

    grouped["min_need_coverage_percent"] = np.where(
        grouped["minimum_operational_need_kwh"] > 0,
        (grouped["allocated_energy_kwh"] / grouped["minimum_operational_need_kwh"]) * 100.0,
        100.0,
    ).round(1)

    grouped["allocation_status"] = np.select(
        [
            grouped["demand_coverage_percent"] >= 99.9,
            grouped["demand_coverage_percent"] > 0,
        ],
        ["Fully Supplied", "Partially Supplied"],
        default="Unserved",
    )

    return grouped.sort_values(
        by=["priority_score", "energy_demand_kwh"], ascending=[False, False]
    ).reset_index(drop=True)


def compute_source_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    """Breakdown of available vs allocated energy across Grid, Solar, Battery, and Generator."""
    kpis = compute_campus_kpis(df)
    sources = ["Grid", "Solar", "Battery", "Generator"]
    available = [
        kpis["grid_available_kwh"],
        kpis["solar_available_kwh"],
        kpis["battery_available_kwh"],
        kpis["generator_available_kwh"],
    ]
    allocated = [
        kpis["grid_allocated_kwh"],
        kpis["solar_allocated_kwh"],
        kpis["battery_allocated_kwh"],
        kpis["generator_allocated_kwh"],
    ]

    source_df = pd.DataFrame(
        {
            "Energy Source": sources,
            "Available Supply (kWh)": available,
            "Allocated Energy (kWh)": allocated,
        }
    )
    source_df["Utilization (%)"] = np.where(
        source_df["Available Supply (kWh)"] > 0,
        (source_df["Allocated Energy (kWh)"] / source_df["Available Supply (kWh)"]) * 100.0,
        0.0,
    ).round(1)
    source_df["Share of Total Allocated (%)"] = (
        (source_df["Allocated Energy (kWh)"] / max(sum(allocated), 1e-6)) * 100.0
    ).round(1)

    return source_df


def compute_scenario_comparison_table(df: pd.DataFrame) -> pd.DataFrame:
    """Compare performance metrics across all 5 campus energy scenarios."""
    scenarios = df["scenario"].unique()
    records = []

    for scn in scenarios:
        sub = df[df["scenario"] == scn]
        kpis = compute_campus_kpis(sub)
        unserved_cnt = (
            sub.groupby("building")["allocated_energy_kwh"].sum() == 0
        ).sum()
        partially_cnt = (
            (sub.groupby("building")["unmet_demand_kwh"].sum() > 0)
            & (sub.groupby("building")["allocated_energy_kwh"].sum() > 0)
        ).sum()

        records.append(
            {
                "Scenario": scn,
                "Demand (kWh)": kpis["total_demand_kwh"],
                "Supply (kWh)": kpis["total_available_supply_kwh"],
                "Allocated (kWh)": kpis["total_allocated_kwh"],
                "Unmet (kWh)": kpis["total_unmet_kwh"],
                "Coverage (%)": kpis["demand_coverage_percent"],
                "Grid Dependence (%)": kpis["grid_dependence_percent"],
                "Cost (₹)": kpis["total_cost_inr"],
                "CO₂ (kg)": kpis["total_co2_kg"],
                "Partially Supplied Buildings": partially_cnt,
                "Unserved Buildings": unserved_cnt,
            }
        )

    return pd.DataFrame(records).sort_values(by="Coverage (%)", ascending=False)


def compute_priority_tier_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Examine demand fulfillment and deficit across priority tiers."""
    grouped = (
        df.groupby(["priority_level", "priority_score"], as_index=False)
        .agg(
            {
                "energy_demand_kwh": "sum",
                "minimum_operational_need_kwh": "sum",
                "allocated_energy_kwh": "sum",
                "unmet_demand_kwh": "sum",
            }
        )
    )

    grouped["demand_coverage_percent"] = np.where(
        grouped["energy_demand_kwh"] > 0,
        (grouped["allocated_energy_kwh"] / grouped["energy_demand_kwh"]) * 100.0,
        100.0,
    ).round(1)

    grouped["min_need_coverage_percent"] = np.where(
        grouped["minimum_operational_need_kwh"] > 0,
        (grouped["allocated_energy_kwh"] / grouped["minimum_operational_need_kwh"]) * 100.0,
        100.0,
    ).round(1)

    return grouped.sort_values(by="priority_score", ascending=False).reset_index(drop=True)

