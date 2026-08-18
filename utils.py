"""Utility functions for weather calculations and formatting."""

import math
from datetime import datetime
from config import (
    WMO_CODES,
    PAGASA_SIGNALS,
    HEAT_INDEX_LEVELS,
    UV_LEVELS,
    wind_direction_label,
)


# ─── Heat Index (Steadman, simplified for PH context) ───────────
def calculate_heat_index(temp_c: float, humidity: float) -> float:
    """Calculate heat index in Celsius using Rothfusz regression."""
    temp_f = temp_c * 9 / 5 + 32
    rh = humidity

    if temp_f < 80:
        hi_f = 0.5 * (temp_f + 61.0 + ((temp_f - 68.0) * 1.2) + (rh * 0.094))
        return round((hi_f - 32) * 5 / 9, 1)

    hi_f = (
        -42.379
        + 2.04901523 * temp_f
        + 10.14333127 * rh
        - 0.22475541 * temp_f * rh
        - 0.00683783 * temp_f**2
        - 0.05481717 * rh**2
        + 0.00122874 * temp_f**2 * rh
        + 0.00085282 * temp_f * rh**2
        - 0.00000199 * temp_f**2 * rh**2
    )

    if rh < 13 and 80 <= temp_f <= 112:
        adjustment = ((13 - rh) / 4) * math.sqrt((17 - abs(temp_f - 95)) / 17)
        hi_f -= adjustment
    elif rh > 85 and 80 <= temp_f <= 87:
        adjustment = ((rh - 85) / 10) * ((87 - temp_f) / 5)
        hi_f += adjustment

    return round((hi_f - 32) * 5 / 9, 1)


def get_heat_index_level(hi: float) -> dict:
    """Return the severity level for a heat index value."""
    for threshold, color, level, desc in HEAT_INDEX_LEVELS:
        if hi <= threshold:
            return {"color": color, "level": level, "desc": desc}
    return {"color": HEAT_INDEX_LEVELS[-1][1], "level": HEAT_INDEX_LEVELS[-1][2], "desc": HEAT_INDEX_LEVELS[-1][3]}


# ─── UV Index Levels ────────────────────────────────────────────
def get_uv_level(uv: float) -> dict:
    """Return the severity level for a UV index value."""
    for threshold, color, level, desc in UV_LEVELS:
        if uv <= threshold:
            return {"color": color, "level": level, "desc": desc}
    return {"color": UV_LEVELS[-1][1], "level": UV_LEVELS[-1][2], "desc": UV_LEVELS[-1][3]}


# ─── Weather Code Helpers ────────────────────────────────────────
def get_weather_info(code: int) -> dict:
    """Get description, icon, and severity for a WMO weather code."""
    return WMO_CODES.get(code, {"desc": "Unknown", "icon": "❓", "severity": "normal"})


def get_weather_emoji(code: int) -> str:
    """Return an emoji icon for a weather code."""
    return get_weather_info(code)["icon"]


# ─── PAGASA Signal Level Assessment ─────────────────────────────
def assess_pagasa_signal(wind_kph: float, rain_mm: float) -> list[dict]:
    """Assess PAGASA signal levels based on wind speed and rainfall."""
    active_signals = []
    for level, info in PAGASA_SIGNALS.items():
        wind_min, wind_max = info["wind_kph"]
        rain_min, rain_max = info["rain_mm"]
        if wind_kph >= wind_min or rain_mm >= rain_min:
            active_signals.append({
                "level": level,
                "name": info["name"],
                "color": info["color"],
                "bg": info["bg"],
                "desc": info["desc"],
            })
    return active_signals


# ─── Severity Color Mapping ─────────────────────────────────────
def get_severity_color(severity: str) -> str:
    """Map severity string to color."""
    mapping = {
        "normal": "#4CAF50",
        "caution": "#FFD700",
        "warning": "#FF8C00",
        "severe": "#FF4500",
        "extreme": "#DC143C",
    }
    return mapping.get(severity, "#8892A0")


def get_severity_bg(severity: str) -> str:
    """Map severity string to background color."""
    mapping = {
        "normal": "#0d2818",
        "caution": "#2d2500",
        "warning": "#2d1a00",
        "severe": "#2d0a00",
        "extreme": "#2d0005",
    }
    return mapping.get(severity, "#1A1F2E")


# ─── Formatting Helpers ──────────────────────────────────────────
def format_temperature(temp: float) -> str:
    """Format temperature with degree symbol."""
    return f"{temp:.1f}°C"


def format_wind(speed: float, direction: float) -> str:
    """Format wind speed and direction."""
    label = wind_direction_label(direction)
    return f"{speed:.1f} km/h {label}"


def format_time(iso_str: str) -> str:
    """Format ISO datetime string to readable time."""
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime("%I:%M %p")
    except (ValueError, TypeError):
        return iso_str


def format_date(iso_str: str) -> str:
    """Format ISO date string to readable date."""
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime("%a, %b %d")
    except (ValueError, TypeError):
        return iso_str


def format_datetime(iso_str: str) -> str:
    """Format ISO datetime string."""
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime("%a, %b %d %I:%M %p")
    except (ValueError, TypeError):
        return iso_str


# ─── Wind Chill (for cooler Philippine highlands like Baguio) ───
def calculate_wind_chill(temp_c: float, wind_kph: float) -> float:
    """Calculate wind chill temperature in Celsius."""
    if temp_c > 10 or wind_kph < 4.8:
        return temp_c
    wc = 13.12 + 0.6215 * temp_c - 11.37 * (wind_kph ** 0.16) + 0.3965 * temp_c * (wind_kph ** 0.16)
    return round(wc, 1)


# ─── Visibility Descriptor ──────────────────────────────────────
def get_visibility_desc(meters: float) -> str:
    """Describe visibility in human-readable terms."""
    if meters >= 10000:
        return "Excellent"
    elif meters >= 5000:
        return "Good"
    elif meters >= 2000:
        return "Moderate"
    elif meters >= 1000:
        return "Poor"
    elif meters >= 200:
        return "Very Poor"
    else:
        return "Dense Fog"


# ─── Cloud Cover Descriptor ─────────────────────────────────────
def get_cloud_desc(cover: int) -> str:
    """Describe cloud cover percentage."""
    if cover <= 10:
        return "Clear"
    elif cover <= 30:
        return "Mostly Clear"
    elif cover <= 60:
        return "Partly Cloudy"
    elif cover <= 80:
        return "Mostly Cloudy"
    else:
        return "Overcast"
