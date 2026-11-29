"""Metric definitions and warehouse SQL descriptions for CHRIST EnergyGuard.

Cards display these in their 'What's measured' and 'SQL query' action menus,
and section headers show the analytical query in a tertiary popover.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Definition:
    title: str
    measures: str
    sql: str
    owner: str = "Campus Energy Operations"
    refresh: str = "Every 15 mins"


DEFINITIONS = {
    "executive_kpis": Definition(
        "Executive Campus Energy KPIs",
        "Campus-wide electricity demand, deduplicated supply, allocation fulfillment, and carbon footprint.",
        """\
-- Executive Campus Energy Overview
WITH campus_supply_dedup AS (
    SELECT date, time_slot, scenario,
           MAX(total_campus_supply_kwh) AS available_supply_kwh
    FROM energy_guard.campus_energy_log
    GROUP BY date, time_slot, scenario
)
SELECT 
    SUM(b.energy_demand_kwh) AS total_demand_kwh,
    SUM(s.available_supply_kwh) AS total_available_supply_kwh,
    SUM(b.allocated_energy_kwh) AS total_allocated_kwh,
    SUM(b.unmet_demand_kwh) AS total_unmet_kwh,
    (SUM(b.allocated_energy_kwh) / NULLIF(SUM(b.energy_demand_kwh), 0)) * 100 AS demand_coverage_pct,
    SUM(b.estimated_energy_cost_inr) AS total_cost_inr,
    SUM(b.estimated_co2_kg) AS total_co2_kg
FROM energy_guard.building_allocations b
JOIN campus_supply_dedup s 
  ON b.date = s.date AND b.time_slot = s.time_slot AND b.scenario = s.scenario
WHERE b.scenario = :selected_scenario;""",
    ),
    "total_demand": Definition(
        "Total Electricity Demand",
        "Total electric energy requested by all campus facilities based on scheduled classes, labs, and activities.",
        """\
SELECT date, time_slot, SUM(energy_demand_kwh) AS campus_demand_kwh
FROM energy_guard.building_allocations
GROUP BY date, time_slot;""",
    ),
    "campus_supply": Definition(
        "Total Available Electricity Supply",
        "Total electricity available from Grid, Solar PV, Battery Storage, and Diesel Backup. "
        "Strictly deduplicated by date, time slot, and scenario to prevent double-counting across buildings.",
        """\
SELECT date, time_slot, scenario,
       MAX(grid_supply_available_kwh) AS grid_kwh,
       MAX(solar_supply_available_kwh) AS solar_kwh,
       MAX(battery_supply_available_kwh) AS battery_kwh,
       MAX(generator_supply_available_kwh) AS generator_kwh,
       MAX(total_campus_supply_kwh) AS total_supply_kwh
FROM energy_guard.campus_energy_log
GROUP BY date, time_slot, scenario;""",
    ),
    "allocated_energy": Definition(
        "Total Allocated Electricity",
        "Electricity safely delivered to campus buildings based on building priority tiers and availability.",
        """\
SELECT building, priority_level, SUM(allocated_energy_kwh) AS allocated_kwh
FROM energy_guard.building_allocations
GROUP BY building, priority_level
ORDER BY priority_score DESC;""",
    ),
    "unmet_demand": Definition(
        "Unmet Electricity Deficit",
        "Shortfall between electricity demand and allocated electricity during supply shortages or outages.",
        """\
SELECT building, SUM(energy_demand_kwh - allocated_energy_kwh) AS unmet_demand_kwh
FROM energy_guard.building_allocations
WHERE energy_demand_kwh > allocated_energy_kwh
GROUP BY building;""",
    ),
    "demand_coverage": Definition(
        "Demand Coverage Percentage",
        "Percentage of campus electricity demand fulfilled by available energy generation and storage assets.",
        """\
SELECT (SUM(allocated_energy_kwh) / NULLIF(SUM(energy_demand_kwh), 0)) * 100 AS coverage_pct
FROM energy_guard.building_allocations;""",
    ),
    "building_analytics": Definition(
        "Building Energy Analytics",
        "Granular building-wise breakdown of energy demand, operational thresholds, priority scores, and deficits.",
        """\
SELECT building, building_category, priority_level,
       SUM(energy_demand_kwh) AS demand_kwh,
       SUM(minimum_operational_need_kwh) AS min_need_kwh,
       SUM(allocated_energy_kwh) AS allocated_kwh,
       SUM(unmet_demand_kwh) AS unmet_kwh
FROM energy_guard.building_allocations
GROUP BY building, building_category, priority_level;""",
    ),
    "energy_sources": Definition(
        "Energy Source Analytics",
        "Generation and dispatch distribution across Grid, Rooftop Solar PV, Battery ESS, and Diesel Generators.",
        """\
SELECT 
    SUM(grid_energy_allocated_kwh) AS grid_allocated,
    SUM(solar_energy_allocated_kwh) AS solar_allocated,
    SUM(battery_energy_allocated_kwh) AS battery_allocated,
    SUM(generator_energy_allocated_kwh) AS generator_allocated
FROM energy_guard.building_allocations;""",
    ),
    "scenario_simulator": Definition(
        "Campus Scenario Simulator",
        "Stress-testing electricity distribution under simulated grid blackout, low solar irradiance, and severe deficits.",
        """\
SELECT scenario,
       SUM(energy_demand_kwh) AS demand,
       SUM(allocated_energy_kwh) AS allocated,
       SUM(unmet_demand_kwh) AS unmet
FROM energy_guard.building_allocations
GROUP BY scenario;""",
    ),
    "optimization": Definition(
        "Priority-Based Optimization",
        "Hierarchical dispatch algorithm ensuring Critical facilities receive 100% minimum operational need.",
        """\
-- Priority Allocation Hierarchy:
-- 1. Critical facilities (Medical Centre, Science Labs, CS Block) -> 100% min need
-- 2. High priority (Central Block, Library, Hostels) -> operational threshold
-- 3. Medium & Low priority -> shed load when total supply < demand
SELECT building, priority_level, minimum_operational_need_kwh, allocated_energy_kwh
FROM energy_guard.building_allocations
ORDER BY priority_score DESC;""",
    ),
}
