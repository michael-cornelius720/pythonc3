"""Formatting helpers for CHRIST EnergyGuard: kWh, INR (₹), CO2 (kg), and percentage metrics."""

from __future__ import annotations


def format_kwh(value: float, compact: bool = True) -> str:
    """Format electricity in kWh or MWh compactly."""
    if value is None or (isinstance(value, float) and value != value):
        return "0 kWh"
    abs_val = abs(value)
    sign = "-" if value < 0 else ""
    if compact and abs_val >= 1_000_000:
        return f"{sign}{abs_val / 1_000_000:.2f} GWh"
    if compact and abs_val >= 10_000:
        return f"{sign}{abs_val / 1_000:.1f} MWh"
    if compact and abs_val >= 1_000:
        return f"{sign}{abs_val / 1_000:.2f} MWh"
    return f"{sign}{abs_val:,.1f} kWh"


def format_inr(value: float, compact: bool = True) -> str:
    """Format Indian Rupees (₹) compactly or with commas."""
    if value is None or (isinstance(value, float) and value != value):
        return "₹0"
    abs_val = abs(value)
    sign = "-" if value < 0 else ""
    if compact and abs_val >= 10_000_000:
        return f"{sign}₹{abs_val / 10_000_000:.2f} Cr"
    if compact and abs_val >= 100_000:
        return f"{sign}₹{abs_val / 100_000:.2f} L"
    if compact and abs_val >= 10_000:
        return f"{sign}₹{abs_val / 1_000:.1f} k"
    return f"{sign}₹{abs_val:,.0f}"


def format_co2(value: float, compact: bool = True) -> str:
    """Format carbon emissions in kg or metric tons."""
    if value is None or (isinstance(value, float) and value != value):
        return "0 kg"
    abs_val = abs(value)
    sign = "-" if value < 0 else ""
    if compact and abs_val >= 10_000:
        return f"{sign}{abs_val / 1_000:.1f} t CO₂"
    if compact and abs_val >= 1_000:
        return f"{sign}{abs_val / 1_000:.2f} t CO₂"
    return f"{sign}{abs_val:,.1f} kg CO₂"


def format_pct(value: float) -> str:
    """Format a percentage, e.g. 94.5%."""
    if value is None or (isinstance(value, float) and value != value):
        return "0.0%"
    return f"{value:.1f}%"


def signed_pct(value: float) -> str | int:
    """Format a relative change as a delta, e.g. +5.2% or -1.4%."""
    if value is None or (isinstance(value, float) and value != value) or not value:
        return 0
    return f"{value:+.1%}"


def signed_pts(value: float) -> str | int:
    """Format a percentage-point change, e.g. +3.4 pts."""
    if value is None or (isinstance(value, float) and value != value) or not round(value, 1):
        return 0
    return f"{value:+.1f} pts"


def change(current: float, previous: float) -> float:
    """Return the relative change between two values."""
    if not previous:
        return 0.0
    return round(current / previous - 1, 3)
