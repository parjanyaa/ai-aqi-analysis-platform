import os
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent / "src"))

from aqi_platform.ai import ai_guidance
from aqi_platform.data import DataProviderError, fetch_reading, geocode
from aqi_platform.health import deterministic_guidance, us_aqi_category
from aqi_platform.models import ActivityProfile


st.set_page_config(page_title="AI AQI Analysis Platform", page_icon="🌿", layout="wide")


def apply_secrets() -> None:
    try:
        secret_key = st.secrets.get("OPENAI_API_KEY", "")
        secret_model = st.secrets.get("OPENAI_MODEL", "")
    except Exception:
        secret_key = secret_model = ""
    if secret_key:
        os.environ["OPENAI_API_KEY"] = str(secret_key)
    if secret_model:
        os.environ["OPENAI_MODEL"] = str(secret_model)


apply_secrets()

st.markdown(
    """
    <style>
    .main {background: #f7faf9;} 
    .metric-card {border: 1px solid #dfe7e3; border-radius: 14px; padding: 1rem; background: white;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🌿 AI AQI Analysis Platform")
st.caption("Air-quality intelligence and activity-aware health guidance")

with st.sidebar:
    st.header("Search location")
    query = st.text_input("City or place", placeholder="e.g. Pune, India")
    st.divider()
    st.subheader("Activity profile")
    activity = st.text_input("Planned activity", value="Outdoor walking")
    duration = st.slider("Duration (minutes)", 10, 300, 60, 10)
    conditions = st.text_area("Medical conditions (optional)", placeholder="e.g. asthma")

    ai_available = bool(os.getenv("OPENAI_API_KEY"))
    st.caption("AI enhancement: " + ("enabled" if ai_available else "not configured (rule-based guidance active)"))

if not query:
    st.info("Enter a location in the sidebar, then select **Search**.")
    st.stop()

if st.button("Search", type="primary"):
    try:
        with st.spinner("Searching locations..."):
            st.session_state.locations = geocode(query)
    except DataProviderError as exc:
        st.error(str(exc))

locations = st.session_state.get("locations", [])
if not locations:
    if query:
        st.warning("No locations selected yet. Search and choose a matching place.")
    st.stop()

labels = [location.label for location in locations]
selected_label = st.selectbox("Choose a matching location", labels)
location = locations[labels.index(selected_label)]

if st.button("Analyze air quality", type="primary"):
    try:
        with st.spinner("Retrieving current air quality and weather..."):
            reading = fetch_reading(location)
        st.session_state.reading = reading
    except DataProviderError as exc:
        st.error(str(exc))

reading = st.session_state.get("reading")
if not reading or reading.location != location:
    st.stop()

category, risk, color = us_aqi_category(reading.us_aqi)
st.subheader(location.label)
st.caption(f"Observed: {reading.observed_at or 'Not provided'}")

metric_cols = st.columns(4)
metric_cols[0].metric("US AQI", f"{reading.us_aqi:.0f}", category)
metric_cols[1].metric("PM2.5", f"{reading.pm2_5:.1f} µg/m³")
metric_cols[2].metric("PM10", f"{reading.pm10:.1f} µg/m³")
metric_cols[3].metric("Risk", risk)

left, right = st.columns([1.4, 1])
with left:
    st.subheader("Current conditions")
    c1, c2, c3 = st.columns(3)
    c1.metric("Temperature", "N/A" if reading.temperature_c is None else f"{reading.temperature_c:.1f} °C")
    c2.metric("Humidity", "N/A" if reading.humidity_percent is None else f"{reading.humidity_percent:.0f} %")
    c3.metric("Wind", "N/A" if reading.wind_speed_kmh is None else f"{reading.wind_speed_kmh:.1f} km/h")
    st.caption(f"European AQI: {reading.european_aqi:.0f} · CO: {reading.carbon_monoxide:.0f} · NO₂: {reading.nitrogen_dioxide:.0f} · O₃: {reading.ozone:.0f}")

with right:
    st.subheader("Category")
    st.info(f"**{category}** — {risk} relative risk")

profile = ActivityProfile(activity=activity, duration_minutes=duration, medical_conditions=conditions)
guidance = ai_guidance(reading, profile)
if guidance:
    st.subheader("AI-enhanced guidance")
    st.markdown(guidance)
else:
    st.subheader("Personalized guidance")
    st.markdown(deterministic_guidance(reading, activity, conditions))

st.divider()
report = f"""AI AQI Analysis Platform report
Location: {location.label}
Observed: {reading.observed_at}
US AQI: {reading.us_aqi:.0f} ({category})
PM2.5: {reading.pm2_5:.1f} ug/m3
PM10: {reading.pm10:.1f} ug/m3
Activity: {activity} ({duration} minutes)

{guidance or deterministic_guidance(reading, activity, conditions)}
"""
st.download_button("Download report", report, file_name="ai_aqi_report.txt")
st.caption("Data: Open-Meteo. For emergencies or medical decisions, consult qualified local professionals.")

