"""Philippines Weather App — Streamlit-based Windy-inspired interface."""

import streamlit as st
import pydeck as pdk
import pandas as pd
import numpy as np
import os
import signal
import sys
from datetime import datetime, timedelta

from config import (
    PHILIPPINE_LOCATIONS,
    PH_CENTER,
    PH_ZOOM,
    PH_BOUNDS,
    PAGASA_SIGNALS,
    COLORS,
    wind_direction_label,
)
from api_handler import (
    fetch_current_weather,
    fetch_hourly_forecast,
    fetch_daily_forecast,
    fetch_wind_grid_data,
    fetch_temperature_grid,
    fetch_precipitation_grid,
    search_location,
)
from utils import (
    calculate_heat_index,
    get_heat_index_level,
    get_uv_level,
    get_weather_info,
    get_weather_emoji,
    assess_pagasa_signal,
    get_severity_color,
    get_severity_bg,
    format_temperature,
    format_wind,
    format_time,
    format_date,
    format_datetime,
    get_visibility_desc,
    get_cloud_desc,
)

# ─── Page Config ─────────────────────────────────────────────────
st.set_page_config(
    page_title="PhilWeather — Philippine Weather Tracker",
    page_icon="🌧️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ──────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    * { font-family: 'Inter', sans-serif; }

    .stApp {
        background: linear-gradient(135deg, #0B0E17 0%, #141926 100%);
    }

    section[data-testid="stSidebar"] {
        background: #0D1117;
        border-right: 1px solid #2A3040;
    }

    .weather-card {
        background: #1A1F2E;
        border: 1px solid #2A3040;
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 12px;
        transition: transform 0.2s;
    }
    .weather-card:hover {
        transform: translateY(-2px);
        border-color: #2196F3;
    }

    .metric-card {
        background: #1A1F2E;
        border: 1px solid #2A3040;
        border-radius: 10px;
        padding: 16px;
        text-align: center;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #E0E0E0;
        margin: 4px 0;
    }
    .metric-label {
        font-size: 0.75rem;
        color: #8892A0;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    .signal-badge {
        display: inline-block;
        padding: 6px 16px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
        margin: 4px;
        border: 1px solid;
    }

    .severity-badge {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 12px;
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
    }

    .location-header {
        font-size: 1.6rem;
        font-weight: 700;
        color: #E0E0E0;
        margin-bottom: 4px;
    }
    .region-tag {
        font-size: 0.8rem;
        color: #8892A0;
        margin-bottom: 16px;
    }

    .forecast-day {
        background: #1A1F2E;
        border: 1px solid #2A3040;
        border-radius: 10px;
        padding: 14px;
        text-align: center;
        margin: 4px;
    }

    .tooltip-text {
        font-size: 0.75rem;
        color: #8892A0;
        font-style: italic;
    }

    h1, h2, h3, h4, h5, h6 { color: #E0E0E0 !important; }

    div[data-testid="stMetric"] {
        background: #1A1F2E;
        border: 1px solid #2A3040;
        border-radius: 10px;
        padding: 12px;
    }
    div[data-testid="stMetric"] label { color: #8892A0 !important; }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] { color: #E0E0E0 !important; }

    .stTabs [data-baseweb="tab-list"] { gap: 4px; }
    .stTabs [data-baseweb="tab"] {
        background: #1A1F2E;
        border-radius: 8px 8px 0 0;
        color: #8892A0;
        border: 1px solid #2A3040;
    }
    .stTabs [aria-selected="true"] {
        background: #2196F3 !important;
        color: white !important;
    }

    .par-banner {
        background: linear-gradient(90deg, #1a237e 0%, #0d47a1 100%);
        border-radius: 10px;
        padding: 12px 20px;
        margin-bottom: 16px;
        border: 1px solid #1565c0;
    }
    .par-banner h3 { color: #64B5F6 !important; margin: 0; font-size: 0.9rem; }
    .par-banner p { color: #BBDEFB; margin: 4px 0 0 0; font-size: 0.8rem; }
</style>
""", unsafe_allow_html=True)


# ─── Sidebar ─────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🌏 PhilWeather")
    st.markdown("*Philippine Weather Tracker*")
    st.divider()

    # Location selector
    st.markdown("### 📍 Location")
    location_options = list(PHILIPPINE_LOCATIONS.keys())
    selected_city = st.selectbox(
        "Choose a Philippine city",
        location_options,
        index=0,
        label_visibility="collapsed",
    )

    # Custom search
    st.markdown("**Or search any location:**")
    search_query = st.text_input("Search", placeholder="e.g., Boracay, Siargao...", label_visibility="collapsed")
    search_results = []
    if search_query and len(search_query) >= 3:
        search_results = search_location(search_query)

    if search_results:
        result_labels = [
            f"{r.get('name', 'Unknown')}, {r.get('admin1', '')}, {r.get('country', '')}"
            for r in search_results
        ]
        chosen = st.selectbox("Search results", result_labels, label_visibility="collapsed")
        chosen_idx = result_labels.index(chosen) if chosen in result_labels else 0
        lat = search_results[chosen_idx]["latitude"]
        lon = search_results[chosen_idx]["longitude"]
        location_name = search_results[chosen_idx].get("name", "Unknown")
        region_name = search_results[chosen_idx].get("admin1", "Philippines")
    else:
        loc_data = PHILIPPINE_LOCATIONS[selected_city]
        lat = loc_data["lat"]
        lon = loc_data["lon"]
        location_name = selected_city
        region_name = loc_data["region"]

    st.divider()

    # Info
    st.markdown("### ℹ️ About")
    st.markdown(
        "Real-time weather data powered by **Open-Meteo API**. "
        "PAGASA signal levels are estimated based on wind and rainfall thresholds."
    )
    st.markdown(
        f"*Last updated: {datetime.now().strftime('%I:%M %p')}*"
    )

    st.divider()

    # Stop server button
    st.markdown("### ⏹️ Server Control")
    if st.button("🛑 Stop Server", type="primary", use_container_width=True):
        st.success("Shutting down...")
        st.stop()
        try:
            os.kill(os.getppid(), signal.SIGTERM)
        except Exception:
            try:
                os.kill(os.getpid(), signal.SIGKILL)
            except Exception:
                sys.exit(0)


# ─── Fetch Data ──────────────────────────────────────────────────
current_data = fetch_current_weather(lat, lon)
hourly_data = fetch_hourly_forecast(lat, lon, hours=48)
daily_data = fetch_daily_forecast(lat, lon)


# ─── Main Content ────────────────────────────────────────────────

# Location Header
st.markdown(f'<div class="location-header">📍 {location_name}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="region-tag">{region_name}, Philippines</div>', unsafe_allow_html=True)

if current_data and "current" in current_data:
    current = current_data["current"]
    temp = current.get("temperature_2m", 0)
    humidity = current.get("relative_humidity_2m", 0)
    feels_like = current.get("apparent_temperature", 0)
    weather_code = current.get("weather_code", 0)
    wind_speed = current.get("wind_speed_10m", 0)
    wind_dir = current.get("wind_direction_10m", 0)
    wind_gust = current.get("wind_gusts_10m", 0)
    pressure = current.get("pressure_msl", 0)
    cloud_cover = current.get("cloud_cover", 0)
    precip = current.get("precipitation", 0)

    heat_index = calculate_heat_index(temp, humidity)
    hi_level = get_heat_index_level(heat_index)
    weather_info = get_weather_info(weather_code)
    signals = assess_pagasa_signal(wind_speed, precip * 24)

    # ── PAGASA Warning Banner ────────────────────────────────────
    if signals:
        highest = signals[-1]
        signal_html = "".join(
            f'<span class="signal-badge" style="color:{s["color"]};border-color:{s["color"]};background:{s["bg"]}">{s["name"]}</span>'
            for s in signals
        )
        st.markdown(
            f"""<div class="par-banner">
                <h3>⚠️ PAGASA Warning Active — {location_name}</h3>
                <p>{highest['desc']}</p>
                <div style="margin-top:8px">{signal_html}</div>
            </div>""",
            unsafe_allow_html=True,
        )

    # ── Current Weather Hero ─────────────────────────────────────
    col_hero1, col_hero2, col_hero3 = st.columns([2, 1, 1])

    with col_hero1:
        st.markdown(
            f"""<div class="weather-card">
                <div style="font-size:4rem;margin:-10px 0">{weather_info['icon']}</div>
                <div style="font-size:3.2rem;font-weight:700;color:#E0E0E0">{format_temperature(temp)}</div>
                <div style="font-size:1.1rem;color:#8892A0">{weather_info['desc']}</div>
                <div style="margin-top:8px">
                    <span class="severity-badge" style="background:{get_severity_bg(weather_info['severity'])};color:{get_severity_color(weather_info['severity'])}">{weather_info['severity'].upper()}</span>
                </div>
            </div>""",
            unsafe_allow_html=True,
        )

    with col_hero2:
        st.markdown(
            f"""<div class="weather-card">
                <div class="metric-label">Feels Like</div>
                <div class="metric-value">{format_temperature(feels_like)}</div>
                <div style="margin-top:8px">
                    <div class="metric-label">Heat Index</div>
                    <div class="metric-value" style="color:{hi_level['color']}">{format_temperature(heat_index)}</div>
                    <div class="tooltip-text">{hi_level['desc']}</div>
                </div>
            </div>""",
            unsafe_allow_html=True,
        )

    with col_hero3:
        st.markdown(
            f"""<div class="weather-card">
                <div class="metric-label">Wind</div>
                <div class="metric-value">{wind_speed:.1f} km/h</div>
                <div class="tooltip-text">{wind_direction_label(wind_dir)} · Gusts {wind_gust:.1f} km/h</div>
                <div style="margin-top:12px">
                    <div class="metric-label">Humidity</div>
                    <div class="metric-value">{humidity}%</div>
                </div>
            </div>""",
            unsafe_allow_html=True,
        )

    # ── Detailed Metrics Row ─────────────────────────────────────
    st.markdown("")
    m1, m2, m3, m4, m5, m6 = st.columns(6)

    with m1:
        uv_val = hourly_data["hourly"]["uv_index"][0] if hourly_data and "hourly" in hourly_data else 0
        uv_info = get_uv_level(uv_val)
        st.markdown(
            f"""<div class="metric-card">
                <div class="metric-label">UV Index</div>
                <div class="metric-value" style="color:{uv_info['color']}">{uv_val:.1f}</div>
                <div class="tooltip-text">{uv_info['desc']}</div>
            </div>""",
            unsafe_allow_html=True,
        )

    with m2:
        vis = hourly_data["hourly"]["visibility"][0] if hourly_data and "hourly" in hourly_data else 10000
        st.markdown(
            f"""<div class="metric-card">
                <div class="metric-label">Visibility</div>
                <div class="metric-value">{vis/1000:.1f} km</div>
                <div class="tooltip-text">{get_visibility_desc(vis)}</div>
            </div>""",
            unsafe_allow_html=True,
        )

    with m3:
        st.markdown(
            f"""<div class="metric-card">
                <div class="metric-label">Pressure</div>
                <div class="metric-value">{pressure:.0f} hPa</div>
                <div class="tooltip-text">{'Low' if pressure < 1005 else 'Normal' if pressure < 1020 else 'High'}</div>
            </div>""",
            unsafe_allow_html=True,
        )

    with m4:
        st.markdown(
            f"""<div class="metric-card">
                <div class="metric-label">Cloud Cover</div>
                <div class="metric-value">{cloud_cover}%</div>
                <div class="tooltip-text">{get_cloud_desc(cloud_cover)}</div>
            </div>""",
            unsafe_allow_html=True,
        )

    with m5:
        precip_prob = hourly_data["hourly"]["precipitation_probability"][0] if hourly_data and "hourly" in hourly_data else 0
        st.markdown(
            f"""<div class="metric-card">
                <div class="metric-label">Rain Chance</div>
                <div class="metric-value">{precip_prob}%</div>
                <div class="tooltip-text">{precip:.1f} mm current</div>
            </div>""",
            unsafe_allow_html=True,
        )

    with m6:
        sunrise = daily_data["daily"]["sunrise"][0] if daily_data and "daily" in daily_data else "N/A"
        sunset = daily_data["daily"]["sunset"][0] if daily_data and "daily" in daily_data else "N/A"
        st.markdown(
            f"""<div class="metric-card">
                <div class="metric-label">Sunrise / Sunset</div>
                <div class="metric-value" style="font-size:1.1rem">{format_time(sunrise)} / {format_time(sunset)}</div>
            </div>""",
            unsafe_allow_html=True,
        )

    st.markdown("")

    # ── Tabs ─────────────────────────────────────────────────────
    tab_rain, tab_map, tab_hourly, tab_daily, tab_typhoon = st.tabs([
        "🌧️ Rain Radar", "🗺️ Wind & Temperature", "🕐 Hourly Forecast", "📅 7-Day Outlook", "🌀 Typhoon Tracker"
    ])

    # ══════════════════════════════════════════════════════════════
    # TAB: Rain Radar (Windy.com)
    # ══════════════════════════════════════════════════════════════
    with tab_rain:
        st.markdown("#### 🌧️ Live Rain Radar — Windy.com")

        windy_url = (
            f"https://embed.windy.com/embed2.html?"
            f"lat={lat}&lon={lon}&zoom=6&level=surface"
            f"&overlay=radar&product=radar"
            f"&menu=&message=true&marker=true"
            f"&calendar=now&pressure=false"
            f"&type=map&location=coordinates"
            f"&detail=&detailLat={lat}&detailLon={lon}"
            f"&metricWind=km/h&metricTemp=%C2%B0C&metricRain=mm%2Fh"
            f"&radarRange=-6"
        )

        st.components.v1.html(
            f'<iframe src="{windy_url}" width="100%" height="700" style="border:none;border-radius:12px;" allowfullscreen></iframe>',
            height=720,
        )

        st.caption("Radar data from Windy.com — animated precipitation overlay with 6h history + forecast")

    # ══════════════════════════════════════════════════════════════
    # TAB: Interactive Map (Wind / Temperature / Cloud Cover)
    # ══════════════════════════════════════════════════════════════
    with tab_map:
        map_layer = st.radio(
            "Overlay",
            ["Wind", "Temperature", "Cloud Cover"],
            index=0,
            horizontal=True,
            label_visibility="collapsed",
        )

        if map_layer == "Wind":
            grid_data = fetch_wind_grid_data()
            if grid_data and grid_data["points"]:
                df_wind = pd.DataFrame(grid_data["points"])
                df_wind["rad"] = df_wind["wind_speed"].clip(2, 30) * 80
                df_wind["angle"] = df_wind["wind_dir"]

                rad = np.radians(df_wind["angle"])
                df_wind["dx"] = np.sin(rad) * 0.5
                df_wind["dy"] = np.cos(rad) * 0.5

                arrow_layer = pdk.Layer(
                    "ArrowLayer",
                    data=df_wind,
                    get_position=["lon", "lat"],
                    get_color=[100, 180, 255, 160],
                    get_width=2,
                    get_heading="angle",
                    width_min_pixels=1,
                    width_max_pixels=4,
                    pickable=True,
                )

                scatter_layer = pdk.Layer(
                    "ScatterplotLayer",
                    data=df_wind,
                    get_position=["lon", "lat"],
                    get_radius="rad",
                    get_fill_color=[
                        "interpolate",
                        ["linear", ["get", "wind_speed"]],
                        0, [30, 144, 255, 40],
                        10, [0, 200, 255, 80],
                        25, [0, 255, 128, 120],
                        40, [255, 200, 0, 160],
                        60, [255, 80, 0, 200],
                    ],
                    pickable=True,
                )

                marker_layer = pdk.Layer(
                    "ScatterplotLayer",
                    data=pd.DataFrame([{"lat": lat, "lon": lon, "name": location_name}]),
                    get_position=["lon", "lat"],
                    get_radius=200,
                    get_fill_color=[255, 50, 50, 255],
                    pickable=True,
                )

                view_state = pdk.ViewState(
                    latitude=PH_CENTER[0],
                    longitude=PH_CENTER[1],
                    zoom=PH_ZOOM,
                    pitch=30,
                )

                st.pydeck_chart(pdk.Deck(
                    layers=[scatter_layer, arrow_layer, marker_layer],
                    initial_view_state=view_state,
                    map_style="https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
                    tooltip={"text": "📍 {name}\n💨 {wind_speed:.1f} km/h\n🧭 {wind_dir}°"},
                ))
            else:
                st.info("Loading wind data across the Philippines...")

        elif map_layer == "Temperature":
            grid_data = fetch_temperature_grid()
            if grid_data and grid_data["points"]:
                df_temp = pd.DataFrame(grid_data["points"])

                scatter_layer = pdk.Layer(
                    "ScatterplotLayer",
                    data=df_temp,
                    get_position=["lon", "lat"],
                    get_radius=35000,
                    get_fill_color=[
                        "interpolate",
                        ["linear", ["get", "temp"]],
                        15, [0, 0, 255, 120],
                        22, [0, 200, 255, 120],
                        28, [0, 255, 100, 140],
                        32, [255, 200, 0, 160],
                        36, [255, 100, 0, 180],
                        40, [255, 0, 0, 200],
                    ],
                    pickable=True,
                )

                marker_layer = pdk.Layer(
                    "ScatterplotLayer",
                    data=pd.DataFrame([{"lat": lat, "lon": lon, "name": location_name, "temp": temp}]),
                    get_position=["lon", "lat"],
                    get_radius=200,
                    get_fill_color=[255, 50, 50, 255],
                    pickable=True,
                )

                view_state = pdk.ViewState(
                    latitude=PH_CENTER[0],
                    longitude=PH_CENTER[1],
                    zoom=PH_ZOOM,
                    pitch=0,
                )

                st.pydeck_chart(pdk.Deck(
                    layers=[scatter_layer, marker_layer],
                    initial_view_state=view_state,
                    map_style="https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
                    tooltip={"text": "🌡️ {temp:.1f}°C | 💧 {humidity}%"},
                ))
            else:
                st.info("Loading temperature data...")

        else:  # Cloud Cover
            grid_data = fetch_precipitation_grid()
            if grid_data and grid_data["points"]:
                df_cloud = pd.DataFrame(grid_data["points"])

                scatter_layer = pdk.Layer(
                    "ScatterplotLayer",
                    data=df_cloud,
                    get_position=["lon", "lat"],
                    get_radius=35000,
                    get_fill_color=[
                        "interpolate",
                        ["linear", ["get", "cloud_cover"]],
                        0, [255, 255, 255, 20],
                        20, [200, 200, 220, 60],
                        40, [160, 160, 180, 100],
                        60, [120, 120, 140, 140],
                        80, [80, 80, 100, 180],
                        100, [50, 50, 70, 200],
                    ],
                    pickable=True,
                )

                marker_layer = pdk.Layer(
                    "ScatterplotLayer",
                    data=pd.DataFrame([{"lat": lat, "lon": lon, "name": location_name}]),
                    get_position=["lon", "lat"],
                    get_radius=200,
                    get_fill_color=[255, 50, 50, 255],
                    pickable=True,
                )

                view_state = pdk.ViewState(
                    latitude=PH_CENTER[0],
                    longitude=PH_CENTER[1],
                    zoom=PH_ZOOM,
                    pitch=0,
                )

                st.pydeck_chart(pdk.Deck(
                    layers=[scatter_layer, marker_layer],
                    initial_view_state=view_state,
                    map_style="https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
                    tooltip={"text": "☁️ {cloud_cover}% cloud cover"},
                ))
            else:
                st.info("Loading cloud cover data...")

    # ══════════════════════════════════════════════════════════════
    # TAB: Hourly Forecast
    # ══════════════════════════════════════════════════════════════
    with tab_hourly:
        if hourly_data and "hourly" in hourly_data:
            h = hourly_data["hourly"]
            times = h["time"]
            temps = h["temperature_2m"]
            feels = h["apparent_temperature"]
            precip_probs = h["precipitation_probability"]
            precip_vals = h["precipitation"]
            codes = h["weather_code"]
            wind_speeds = h["wind_speed_10m"]
            wind_dirs = h["wind_direction_10m"]
            uvs = h["uv_index"]

            # Temperature chart
            df_chart = pd.DataFrame({
                "Time": [datetime.fromisoformat(t).strftime("%b %d %I%p") for t in times],
                "Temperature (°C)": temps,
                "Feels Like (°C)": feels,
            })
            st.markdown("#### 🌡️ Temperature Trend (48h)")
            st.line_chart(df_chart.set_index("Time"), use_container_width=True)

            # Precipitation chart
            df_precip = pd.DataFrame({
                "Time": [datetime.fromisoformat(t).strftime("%b %d %I%p") for t in times],
                "Rain Probability (%)": precip_probs,
                "Precipitation (mm)": precip_vals,
            })
            st.markdown("#### 🌧️ Precipitation Forecast")
            st.bar_chart(df_precip.set_index("Time")["Precipitation (mm)"], use_container_width=True)

            # Hourly detail cards (next 24h)
            st.markdown("#### 🕐 Next 24 Hours")
            cols_per_row = 6
            hours_to_show = min(24, len(times))

            for row_start in range(0, hours_to_show, cols_per_row):
                cols = st.columns(cols_per_row)
                for i, col in enumerate(cols):
                    idx = row_start + i
                    if idx >= len(times):
                        break
                    wi = get_weather_info(codes[idx])
                    hi_val = calculate_heat_index(temps[idx], h["relative_humidity_2m"][idx] if "relative_humidity_2m" in h else 70)
                    uv_info = get_uv_level(uvs[idx] if uvs[idx] else 0)

                    col.markdown(
                        f"""<div class="forecast-day">
                            <div style="font-size:0.75rem;color:#8892A0">{format_time(times[idx])}</div>
                            <div style="font-size:1.8rem;margin:4px 0">{wi['icon']}</div>
                            <div style="font-size:1.1rem;font-weight:600;color:#E0E0E0">{temps[idx]:.0f}°</div>
                            <div style="font-size:0.7rem;color:#8892A0">Rain {precip_probs[idx]}%</div>
                            <div style="font-size:0.65rem;color:{uv_info['color']}">UV {uvs[idx]:.1f}</div>
                            <div style="font-size:0.65rem;color:#8892A0">{wind_speeds[idx]:.0f} km/h {wind_direction_label(wind_dirs[idx])}</div>
                        </div>""",
                        unsafe_allow_html=True,
                    )
        else:
            st.warning("Hourly forecast data unavailable.")

    # ══════════════════════════════════════════════════════════════
    # TAB: 7-Day Outlook
    # ══════════════════════════════════════════════════════════════
    with tab_daily:
        if daily_data and "daily" in daily_data:
            d = daily_data["daily"]
            dates = d["time"]
            max_temps = d["temperature_2m_max"]
            min_temps = d["temperature_2m_min"]
            feels_max = d["apparent_temperature_max"]
            feels_min = d["apparent_temperature_min"]
            codes_d = d["weather_code"]
            precip_sums = d["precipitation_sum"]
            precip_probs_d = d["precipitation_probability_max"]
            uv_maxs = d["uv_index_max"]
            wind_maxs = d["wind_speed_10m_max"]
            wind_gusts_max = d["wind_gusts_10m_max"]

            # Temperature range chart
            df_daily_chart = pd.DataFrame({
                "Date": [format_date(dt) for dt in dates],
                "Max (°C)": max_temps,
                "Min (°C)": min_temps,
                "Feels Like Max (°C)": feels_max,
            })
            st.markdown("#### 🌡️ 7-Day Temperature Range")
            st.line_chart(df_daily_chart.set_index("Date"), use_container_width=True)

            # Daily forecast cards
            st.markdown("#### 📅 Daily Breakdown")
            for i in range(len(dates)):
                wi = get_weather_info(codes_d[i])
                hi_max = calculate_heat_index(max_temps[i], 70)
                hi_level = get_heat_index_level(hi_max)
                uv_info = get_uv_level(uv_maxs[i])
                signals_day = assess_pagasa_signal(wind_maxs[i], precip_sums[i])

                signal_html = ""
                if signals_day:
                    signal_html = " ".join(
                        f'<span class="severity-badge" style="background:{s["bg"]};color:{s["color"]}">{s["name"]}</span>'
                        for s in signals_day
                    )

                st.markdown(
                    f"""<div class="weather-card" style="display:flex;align-items:center;gap:20px">
                        <div style="font-size:2rem">{wi['icon']}</div>
                        <div style="flex:1">
                            <div style="font-weight:600;color:#E0E0E0">{format_date(dates[i])}</div>
                            <div style="font-size:0.85rem;color:#8892A0">{wi['desc']}</div>
                            {f'<div style="margin-top:4px">{signal_html}</div>' if signal_html else ''}
                        </div>
                        <div style="text-align:center;min-width:80px">
                            <div style="font-size:1.3rem;font-weight:600;color:#FF6B6B">{max_temps[i]:.0f}°</div>
                            <div style="font-size:1rem;color:#6B9FFF">{min_temps[i]:.0f}°</div>
                        </div>
                        <div style="text-align:center;min-width:100px">
                            <div style="font-size:0.8rem;color:{hi_level['color']}">HI: {hi_max:.0f}°C</div>
                            <div style="font-size:0.75rem;color:#8892A0">{hi_level['desc']}</div>
                        </div>
                        <div style="text-align:center;min-width:80px">
                            <div style="font-size:0.8rem;color:{uv_info['color']}">UV {uv_maxs[i]:.1f}</div>
                            <div style="font-size:0.75rem;color:#8892A0">Rain {precip_probs_d[i]}%</div>
                        </div>
                        <div style="text-align:center;min-width:80px">
                            <div style="font-size:0.8rem;color:#8892A0">💨 {wind_maxs[i]:.0f} km/h</div>
                            <div style="font-size:0.75rem;color:#8892A0">Gust {wind_gusts_max[i]:.0f} km/h</div>
                        </div>
                    </div>""",
                    unsafe_allow_html=True,
                )

            # Precipitation weekly summary
            df_rain = pd.DataFrame({
                "Date": [format_date(dt) for dt in dates],
                "Precipitation (mm)": precip_sums,
                "Rain Probability (%)": precip_probs_d,
            })
            st.markdown("#### 🌧️ Weekly Precipitation")
            st.bar_chart(df_rain.set_index("Date")["Precipitation (mm)"], use_container_width=True)
        else:
            st.warning("7-day forecast data unavailable.")

    # ══════════════════════════════════════════════════════════════
    # TAB: Typhoon Tracker
    # ══════════════════════════════════════════════════════════════
    with tab_typhoon:
        st.markdown("#### 🌀 Typhoon & Tropical Cyclone Tracker")
        st.markdown(
            """This section provides context for monitoring tropical cyclones within the
            **Philippine Area of Responsibility (PAR)**. PAGASA monitors weather systems
            and assigns Signal Levels based on expected wind speeds and rainfall."""
        )

        # PAR boundary visualization
        par_coords = [
            [115.0, 5.0], [127.5, 5.0], [127.5, 21.5], [115.0, 21.5], [115.0, 5.0]
        ]

        # Show current conditions that might indicate typhoon activity
        st.markdown("##### 📊 Current Weather Conditions — PAR Overview")

        # Quick overview of major cities
        overview_cities = ["Manila", "Cebu", "Davao", "Clark", "Tacloban", "Legazpi", "Baguio"]
        cols_overview = st.columns(len(overview_cities))

        for i, city in enumerate(overview_cities):
            city_data = PHILIPPINE_LOCATIONS[city]
            cw = fetch_current_weather(city_data["lat"], city_data["lon"])
            if cw and "current" in cw:
                c = cw["current"]
                wi = get_weather_info(c.get("weather_code", 0))
                ws = c.get("wind_speed_10m", 0)
                signals = assess_pagasa_signal(ws, c.get("precipitation", 0) * 24)

                signal_badge = ""
                if signals:
                    highest = signals[-1]
                    signal_badge = f'<div style="color:{highest["color"]};font-size:0.7rem;font-weight:600">{highest["name"]}</div>'

                cols_overview[i].markdown(
                    f"""<div class="metric-card">
                        <div style="font-size:0.75rem;color:#8892A0;font-weight:500">{city}</div>
                        <div style="font-size:1.4rem;margin:2px 0">{wi['icon']}</div>
                        <div style="font-size:1rem;font-weight:600;color:#E0E0E0">{c.get('temperature_2m', 0):.0f}°C</div>
                        <div style="font-size:0.7rem;color:#8892A0">💨 {ws:.0f} km/h</div>
                        {signal_badge}
                    </div>""",
                    unsafe_allow_html=True,
                )

        st.markdown("---")

        # Signal Level Reference
        st.markdown("##### ⚠️ PAGASA Tropical Cyclone Wind Signal Reference")
        st.markdown(
            "PAGASA assigns warning signals based on expected wind speeds. "
            "These thresholds are used for assessment when severe conditions are detected."
        )

        for level, info in PAGASA_SIGNALS.items():
            wind_min, wind_max = info["wind_kph"]
            st.markdown(
                f"""<div class="weather-card" style="border-left:4px solid {info['color']};padding:12px 16px">
                    <div style="display:flex;justify-content:space-between;align-items:center">
                        <div>
                            <span style="color:{info['color']};font-weight:700;font-size:1rem">{info['name']}</span>
                            <span style="color:#8892A0;font-size:0.85rem;margin-left:12px">{info['desc']}</span>
                        </div>
                        <div style="color:#8892A0;font-size:0.8rem">
                            Wind: {wind_min}–{wind_max} km/h
                        </div>
                    </div>
                </div>""",
                unsafe_allow_html=True,
            )

        st.markdown("---")

        # Typhoon advisory text
        st.markdown("##### 📋 Typhoon Preparedness Reminders")
        st.markdown("""
        - **Monitor PAGASA bulletins** at [pagasa.dost.gov.ph](https://pagasa.dost.gov.ph)
        - **Keep emergency supplies** ready during typhoon season (June–November)
        - **Avoid coastal areas** during Signal #3 and above
        - **Secure loose objects** and check drainage systems
        - **Listen to local authorities** for evacuation orders
        """)

else:
    st.error("Unable to fetch current weather data. Please check your internet connection and try again.")

# ─── Footer ──────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    f"""<div style="text-align:center;color:#8892A0;font-size:0.75rem;padding:16px">
        PhilWeather — Philippine Weather Tracker | Data from <a href="https://open-meteo.com" style="color:#2196F3">Open-Meteo API</a><br>
        PAGASA signal levels are estimated for reference. Always follow official PAGASA bulletins.<br>
        © {datetime.now().year} PhilWeather App
    </div>""",
    unsafe_allow_html=True,
)
