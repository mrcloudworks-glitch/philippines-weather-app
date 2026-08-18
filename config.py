"""Configuration for Philippines Weather App."""

# ─── Map Defaults ───────────────────────────────────────────────
PH_CENTER = [12.8797, 121.7740]
PH_ZOOM = 6
PH_BOUNDS = {
    "lat_min": 4.0,
    "lat_max": 21.5,
    "lon_min": 116.0,
    "lon_max": 127.5,
}

# ─── Open-Meteo API ─────────────────────────────────────────────
OPEN_METEO_BASE = "https://api.open-meteo.com/v1/forecast"
OPEN_METEO_GEOCODING = "https://geocoding-api.open-meteo.com/v1/search"

# ─── Philippine Locations ───────────────────────────────────────
PHILIPPINE_LOCATIONS = {
    # ── Luzon ──
    "Manila": {"lat": 14.5995, "lon": 120.9842, "region": "NCR"},
    "Quezon City": {"lat": 14.6760, "lon": 121.0437, "region": "NCR"},
    "Baguio": {"lat": 16.4023, "lon": 120.5960, "region": "CAR"},
    "Clark": {"lat": 15.1847, "lon": 120.5564, "region": "Region III"},
    "Subic": {"lat": 14.7942, "lon": 120.2829, "region": "Region III"},
    "Laoag": {"lat": 18.1969, "lon": 120.5930, "region": "Region I"},
    "Vigan": {"lat": 17.5748, "lon": 120.3869, "region": "Region I"},
    "Tuguegarao": {"lat": 17.6131, "lon": 121.7269, "region": "Region II"},
    "Legazpi": {"lat": 13.1373, "lon": 123.7430, "region": "Region V"},
    "Naga": {"lat": 13.6244, "lon": 123.1843, "region": "Region V"},
    "Lucena": {"lat": 13.9375, "lon": 121.6175, "region": "Region IV-A"},
    "Tagaytay": {"lat": 14.0931, "lon": 120.9440, "region": "Region IV-A"},
    "Batangas": {"lat": 13.7565, "lon": 121.0581, "region": "Region IV-A"},
    "Olongapo": {"lat": 14.8307, "lon": 120.2847, "region": "Region III"},
    "Angeles": {"lat": 15.1449, "lon": 120.5887, "region": "Region III"},
    "San Fernando (La Union)": {"lat": 16.6159, "lon": 120.3168, "region": "Region I"},

    # ── Visayas ──
    "Cebu": {"lat": 10.3157, "lon": 123.8854, "region": "Region VII"},
    "Iloilo": {"lat": 10.7202, "lon": 122.5621, "region": "Region VI"},
    "Bacolod": {"lat": 10.6763, "lon": 122.9482, "region": "Region VI"},
    "Tacloban": {"lat": 11.2490, "lon": 124.9980, "region": "Region VIII"},
    "Roxas": {"lat": 11.5896, "lon": 122.7548, "region": "Region VI"},
    "Ormoc": {"lat": 11.0059, "lon": 124.6066, "region": "Region VIII"},
    "Dumaguete": {"lat": 9.3069, "lon": 123.3054, "region": "Region VII"},

    # ── Mindanao ──
    "Davao": {"lat": 7.1907, "lon": 125.4553, "region": "Region XI"},
    "Cagayan de Oro": {"lat": 8.4542, "lon": 124.6311, "region": "Region X"},
    "Zamboanga": {"lat": 6.9214, "lon": 122.0790, "region": "Region IX"},
    "General Santos": {"lat": 6.1164, "lon": 125.1716, "region": "Region XII"},
    "Butuan": {"lat": 8.9472, "lon": 125.5406, "region": "Region XIII"},
    "Surigao": {"lat": 9.7883, "lon": 125.4919, "region": "Region XIII"},
    "Pagadian": {"lat": 7.8272, "lon": 123.4356, "region": "Region IX"},
    "Kidapawan": {"lat": 7.0083, "lon": 125.0894, "region": "Region XII"},

    # ── Island Destinations ──
    "Boracay": {"lat": 11.9674, "lon": 121.9248, "region": "Region VI"},
    "Siargao": {"lat": 9.8482, "lon": 126.0458, "region": "Region XIII"},
    "Palawan (Puerto Princesa)": {"lat": 9.7392, "lon": 118.7353, "region": "Region IV-B"},
    "El Nido": {"lat": 11.1753, "lon": 119.3911, "region": "Region IV-B"},
    "Coron": {"lat": 11.9986, "lon": 120.2045, "region": "Region IV-B"},
    "Caramoan": {"lat": 13.7687, "lon": 123.8653, "region": "Region V"},
    "Camiguin": {"lat": 9.1833, "lon": 124.7167, "region": "Region X"},
    "Batanes": {"lat": 20.4495, "lon": 121.9698, "region": "Region II"},
}

# ─── Weather Code Descriptions (WMO) ────────────────────────────
WMO_CODES = {
    0: {"desc": "Clear sky", "icon": "☀️", "severity": "normal"},
    1: {"desc": "Mainly clear", "icon": "🌤️", "severity": "normal"},
    2: {"desc": "Partly cloudy", "icon": "⛅", "severity": "normal"},
    3: {"desc": "Overcast", "icon": "☁️", "severity": "normal"},
    45: {"desc": "Fog", "icon": "🌫️", "severity": "caution"},
    48: {"desc": "Rime fog", "icon": "🌫️", "severity": "caution"},
    51: {"desc": "Light drizzle", "icon": "🌦️", "severity": "normal"},
    53: {"desc": "Moderate drizzle", "icon": "🌦️", "severity": "normal"},
    55: {"desc": "Dense drizzle", "icon": "🌧️", "severity": "caution"},
    56: {"desc": "Freezing drizzle (light)", "icon": "🌧️", "severity": "caution"},
    57: {"desc": "Freezing drizzle (dense)", "icon": "🌧️", "severity": "warning"},
    61: {"desc": "Slight rain", "icon": "🌦️", "severity": "normal"},
    63: {"desc": "Moderate rain", "icon": "🌧️", "severity": "caution"},
    65: {"desc": "Heavy rain", "icon": "🌧️", "severity": "warning"},
    66: {"desc": "Freezing rain (light)", "icon": "🌧️", "severity": "warning"},
    67: {"desc": "Freezing rain (heavy)", "icon": "🌧️", "severity": "warning"},
    71: {"desc": "Slight snow", "icon": "❄️", "severity": "caution"},
    73: {"desc": "Moderate snow", "icon": "❄️", "severity": "warning"},
    75: {"desc": "Heavy snow", "icon": "❄️", "severity": "warning"},
    77: {"desc": "Snow grains", "icon": "❄️", "severity": "caution"},
    80: {"desc": "Slight rain showers", "icon": "🌦️", "severity": "normal"},
    81: {"desc": "Moderate rain showers", "icon": "🌧️", "severity": "caution"},
    82: {"desc": "Violent rain showers", "icon": "⛈️", "severity": "severe"},
    85: {"desc": "Slight snow showers", "icon": "🌨️", "severity": "caution"},
    86: {"desc": "Heavy snow showers", "icon": "🌨️", "severity": "warning"},
    95: {"desc": "Thunderstorm", "icon": "⛈️", "severity": "warning"},
    96: {"desc": "Thunderstorm with hail (slight)", "icon": "⛈️", "severity": "severe"},
    99: {"desc": "Thunderstorm with hail (heavy)", "icon": "⛈️", "severity": "severe"},
}

# ─── PAGASA Signal Level Thresholds ─────────────────────────────
PAGASA_SIGNALS = {
    1: {
        "name": "Signal #1",
        "wind_kph": (30, 60),
        "rain_mm": (0, 30),
        "color": "#FFD700",
        "bg": "#3d3500",
        "desc": "Winds of 30-60 km/h expected within 36 hours.",
    },
    2: {
        "name": "Signal #2",
        "wind_kph": (61, 100),
        "rain_mm": (30, 65),
        "color": "#FF8C00",
        "bg": "#3d2200",
        "desc": "Winds of 61-100 km/h expected within 24 hours.",
    },
    3: {
        "name": "Signal #3",
        "wind_kph": (101, 185),
        "rain_mm": (65, 130),
        "color": "#FF4500",
        "bg": "#3d1000",
        "desc": "Winds of 101-185 km/h expected within 18 hours.",
    },
    4: {
        "name": "Signal #4",
        "wind_kph": (186, 220),
        "rain_mm": (130, 250),
        "color": "#DC143C",
        "bg": "#3d0505",
        "desc": "Winds of 186-220 km/h expected within 12 hours.",
    },
    5: {
        "name": "Signal #5",
        "wind_kph": (221, 999),
        "rain_mm": (250, 999),
        "color": "#8B0000",
        "bg": "#2d0000",
        "desc": "Winds exceeding 220 km/h expected within 12 hours.",
    },
}

# ─── Heat Index Thresholds (Philippines DOH) ────────────────────
HEAT_INDEX_LEVELS = [
    (27, "#00BFFF", "normal", "Comfortable"),
    (32, "#FFD700", "caution", "Caution - Fatigue possible"),
    (39, "#FF8C00", "warning", "Warning - Heat cramps/exhaustion"),
    (42, "#FF4500", "severe", "Danger - Heat stroke likely"),
    (52, "#DC143C", "extreme", "Extreme Danger - Heat stroke imminent"),
]

# ─── UV Index Levels ────────────────────────────────────────────
UV_LEVELS = [
    (2, "#4CAF50", "low", "Low - Minimal protection needed"),
    (5, "#FFD700", "moderate", "Moderate - Wear sunscreen"),
    (7, "#FF8C00", "high", "High - Reduce sun exposure"),
    (10, "#FF4500", "very_high", "Very High - Extra precautions"),
    (11, "#9C27B0", "extreme", "Extreme - Avoid outdoor exposure"),
]

# ─── Color Palette (Dark Theme / Windy-inspired) ────────────────
COLORS = {
    "bg_primary": "#0B0E17",
    "bg_secondary": "#141926",
    "bg_card": "#1A1F2E",
    "bg_sidebar": "#0D1117",
    "text_primary": "#E0E0E0",
    "text_secondary": "#8892A0",
    "accent_blue": "#2196F3",
    "accent_cyan": "#00BCD4",
    "accent_green": "#4CAF50",
    "accent_yellow": "#FFD700",
    "accent_orange": "#FF8C00",
    "accent_red": "#FF4500",
    "accent_purple": "#9C27B0",
    "border": "#2A3040",
}

# ─── Wind Direction Labels ──────────────────────────────────────
def wind_direction_label(degrees: float) -> str:
    """Convert wind degrees to compass direction."""
    dirs = [
        "N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
        "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW",
    ]
    idx = round(degrees / 22.5) % 16
    return dirs[idx]
