"""Open-Meteo API handler for weather data fetching."""

import requests
import streamlit as st
from config import OPEN_METEO_BASE, PH_BOUNDS


@st.cache_data(ttl=600)
def fetch_current_weather(lat: float, lon: float) -> dict | None:
    """Fetch current weather for a single location."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": ",".join([
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "precipitation",
            "weather_code",
            "cloud_cover",
            "pressure_msl",
            "surface_pressure",
            "wind_speed_10m",
            "wind_direction_10m",
            "wind_gusts_10m",
        ]),
        "timezone": "Asia/Manila",
    }
    try:
        resp = requests.get(OPEN_METEO_BASE, params=params, timeout=15)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException:
        return None


@st.cache_data(ttl=600)
def fetch_hourly_forecast(lat: float, lon: float, hours: int = 48) -> dict | None:
    """Fetch hourly forecast for a location."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": ",".join([
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "precipitation_probability",
            "precipitation",
            "weather_code",
            "visibility",
            "wind_speed_10m",
            "wind_direction_10m",
            "wind_gusts_10m",
            "uv_index",
            "surface_pressure",
        ]),
        "timezone": "Asia/Manila",
        "forecast_hours": hours,
    }
    try:
        resp = requests.get(OPEN_METEO_BASE, params=params, timeout=15)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException:
        return None


@st.cache_data(ttl=3600)
def fetch_daily_forecast(lat: float, lon: float) -> dict | None:
    """Fetch 7-day daily forecast."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": ",".join([
            "temperature_2m_max",
            "temperature_2m_min",
            "apparent_temperature_max",
            "apparent_temperature_min",
            "sunrise",
            "sunset",
            "uv_index_max",
            "precipitation_sum",
            "precipitation_probability_max",
            "weather_code",
            "wind_speed_10m_max",
            "wind_gusts_10m_max",
            "wind_direction_10m_dominant",
        ]),
        "timezone": "Asia/Manila",
    }
    try:
        resp = requests.get(OPEN_METEO_BASE, params=params, timeout=15)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException:
        return None


@st.cache_data(ttl=600)
def fetch_wind_grid_data() -> dict | None:
    """Fetch wind data across the Philippine grid for map overlay."""
    lats = [x * 0.5 for x in range(int(PH_BOUNDS["lat_min"] * 2), int(PH_BOUNDS["lat_max"] * 2) + 1)]
    lons = [x * 0.5 for x in range(int(PH_BOUNDS["lon_min"] * 2), int(PH_BOUNDS["lon_max"] * 2) + 1)]

    points = []
    batch_size = 20
    lat_batches = [lats[i:i + batch_size] for i in range(0, len(lats), batch_size)]
    lon_batches = [lons[i:i + batch_size] for i in range(0, len(lons), batch_size)]

    for lat_batch in lat_batches:
        for lon_batch in lon_batches:
            for lat in lat_batch:
                for lon in lon_batch:
                    points.append({"lat": lat, "lon": lon})

    results = []
    chunk_size = 50
    for i in range(0, len(points), chunk_size):
        chunk = points[i:i + chunk_size]
        lats_str = ",".join(str(p["lat"]) for p in chunk)
        lons_str = ",".join(str(p["lon"]) for p in chunk)
        params = {
            "latitude": lats_str,
            "longitude": lons_str,
            "current": "wind_speed_10m,wind_direction_10m",
            "timezone": "Asia/Manila",
        }
        try:
            resp = requests.get(OPEN_METEO_BASE, params=params, timeout=20)
            if resp.status_code == 200:
                data = resp.json()
                if isinstance(data, list):
                    for j, entry in enumerate(data):
                        if "current" in entry and entry["current"]:
                            results.append({
                                "lat": chunk[j]["lat"],
                                "lon": chunk[j]["lon"],
                                "wind_speed": entry["current"].get("wind_speed_10m", 0),
                                "wind_dir": entry["current"].get("wind_direction_10m", 0),
                            })
                elif "current" in data and data["current"]:
                    results.append({
                        "lat": chunk[0]["lat"],
                        "lon": chunk[0]["lon"],
                        "wind_speed": data["current"].get("wind_speed_10m", 0),
                        "wind_dir": data["current"].get("wind_direction_10m", 0),
                    })
        except requests.RequestException:
            continue

    return {"points": results} if results else None


@st.cache_data(ttl=600)
def fetch_temperature_grid() -> dict | None:
    """Fetch temperature grid data across the Philippines."""
    lats = [x * 1.0 for x in range(int(PH_BOUNDS["lat_min"]), int(PH_BOUNDS["lat_max"]) + 1)]
    lons = [x * 1.0 for x in range(int(PH_BOUNDS["lon_min"]), int(PH_BOUNDS["lon_max"]) + 1)]

    results = []
    for lat in lats:
        for lon in lons:
            params = {
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m",
                "timezone": "Asia/Manila",
            }
            try:
                resp = requests.get(OPEN_METEO_BASE, params=params, timeout=10)
                if resp.status_code == 200:
                    data = resp.json()
                    if "current" in data and data["current"]:
                        results.append({
                            "lat": lat,
                            "lon": lon,
                            "temp": data["current"].get("temperature_2m", 0),
                            "humidity": data["current"].get("relative_humidity_2m", 0),
                        })
            except requests.RequestException:
                continue

    return {"points": results} if results else None


@st.cache_data(ttl=600)
def fetch_precipitation_grid() -> dict | None:
    """Fetch precipitation grid data across the Philippines."""
    lats = [x * 1.0 for x in range(int(PH_BOUNDS["lat_min"]), int(PH_BOUNDS["lat_max"]) + 1)]
    lons = [x * 1.0 for x in range(int(PH_BOUNDS["lon_min"]), int(PH_BOUNDS["lon_max"]) + 1)]

    results = []
    for lat in lats:
        for lon in lons:
            params = {
                "latitude": lat,
                "longitude": lon,
                "current": "precipitation,cloud_cover",
                "timezone": "Asia/Manila",
            }
            try:
                resp = requests.get(OPEN_METEO_BASE, params=params, timeout=10)
                if resp.status_code == 200:
                    data = resp.json()
                    if "current" in data and data["current"]:
                        results.append({
                            "lat": lat,
                            "lon": lon,
                            "precipitation": data["current"].get("precipitation", 0),
                            "cloud_cover": data["current"].get("cloud_cover", 0),
                        })
            except requests.RequestException:
                continue

    return {"points": results} if results else None


@st.cache_data(ttl=300)
def search_location(query: str) -> list[dict]:
    """Search for locations via Open-Meteo Geocoding API, filtered to PH."""
    params = {
        "name": query,
        "count": 10,
        "language": "en",
        "format": "json",
    }
    try:
        resp = requests.get(OPEN_METEO_GEOCODING, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        results = data.get("results", [])
        return [
            r for r in results
            if PH_BOUNDS["lat_min"] <= r.get("latitude", 0) <= PH_BOUNDS["lat_max"]
            and PH_BOUNDS["lon_min"] <= r.get("longitude", 0) <= PH_BOUNDS["lon_max"]
        ]
    except requests.RequestException:
        return []


@st.cache_data(ttl=300)
def fetch_rain_grid() -> dict | None:
    """Fetch rain data across the Philippines for rain monitoring layer.
    Returns ALL points with any rain activity or significant rain forecast."""
    lats = [round(x * 1.0, 1) for x in range(4, 22)]
    lons = [round(x * 1.0, 1) for x in range(116, 128)]

    results = []
    chunk_size = 50
    all_points = [(lat, lon) for lat in lats for lon in lons]

    for i in range(0, len(all_points), chunk_size):
        chunk = all_points[i:i + chunk_size]
        lats_str = ",".join(str(p[0]) for p in chunk)
        lons_str = ",".join(str(p[1]) for p in chunk)
        params = {
            "latitude": lats_str,
            "longitude": lons_str,
            "current": "precipitation,rain,showers,weather_code,cloud_cover",
            "hourly": "precipitation_probability,precipitation,rain",
            "timezone": "Asia/Manila",
            "forecast_hours": 12,
        }
        try:
            resp = requests.get(OPEN_METEO_BASE, params=params, timeout=25)
            if resp.status_code == 200:
                data = resp.json()
                entries = data if isinstance(data, list) else [data]
                for j, entry in enumerate(entries):
                    current = entry.get("current", {})
                    hourly = entry.get("hourly", {})
                    precip_prob_vals = hourly.get("precipitation_probability", []) or []
                    rain_vals = hourly.get("rain", []) or []

                    precip_prob_1h = precip_prob_vals[0] if precip_prob_vals else 0
                    precip_prob_3h = max(precip_prob_vals[:3]) if precip_prob_vals else 0
                    precip_prob_6h = max(precip_prob_vals[:6]) if precip_prob_vals else 0
                    precip_prob_12h = max(precip_prob_vals[:12]) if precip_prob_vals else 0
                    rain_3h = sum(rain_vals[:3]) if rain_vals else 0
                    rain_6h = sum(rain_vals[:6]) if rain_vals else 0
                    rain_12h = sum(rain_vals[:12]) if rain_vals else 0
                    precipitation = current.get("precipitation", 0)
                    weather_code = current.get("weather_code", 0)

                    has_rain = (
                        precipitation > 0.0
                        or precip_prob_1h > 15
                        or precip_prob_3h > 25
                        or precip_prob_6h > 30
                        or rain_3h > 0.1
                        or rain_6h > 0.2
                        or weather_code >= 45
                    )

                    if has_rain:
                        idx = j if isinstance(data, list) else 0
                        results.append({
                            "lat": chunk[idx][0],
                            "lon": chunk[idx][1],
                            "precipitation": precipitation,
                            "rain": current.get("rain", 0),
                            "showers": current.get("showers", 0),
                            "weather_code": weather_code,
                            "cloud_cover": current.get("cloud_cover", 0),
                            "precip_prob": precip_prob_1h,
                            "precip_prob_3h": precip_prob_3h,
                            "precip_prob_6h": precip_prob_6h,
                            "precip_prob_12h": precip_prob_12h,
                            "rain_3h": rain_3h,
                            "rain_6h": rain_6h,
                            "rain_12h": rain_12h,
                        })
        except requests.RequestException:
            continue

    return {"points": results} if results else None
