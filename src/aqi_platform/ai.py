from openai import OpenAI

from .config import openai_key, openai_model
from .health import us_aqi_category
from .models import ActivityProfile, AirQualityReading


def ai_guidance(reading: AirQualityReading, profile: ActivityProfile) -> str | None:
    key = openai_key()
    if not key:
        return None

    category, _, _ = us_aqi_category(reading.us_aqi)
    prompt = f"""Provide concise, cautious health guidance for an outdoor activity.
Location: {reading.location.label}
US AQI: {reading.us_aqi} ({category})
PM2.5: {reading.pm2_5} ug/m3
PM10: {reading.pm10} ug/m3
Activity: {profile.activity}
Duration: {profile.duration_minutes} minutes
Medical context supplied by user: {profile.medical_conditions or "None"}

Include: health impact, whether the activity is advisable, precautions, and a suggested timing/check. Do not diagnose.
State that local guidance and a healthcare professional should take priority."""
    try:
        response = OpenAI(api_key=key).responses.create(model=openai_model(), input=prompt)
        return response.output_text
    except Exception:
        return None

