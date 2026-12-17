from .models import AirQualityReading


def us_aqi_category(aqi: float) -> tuple[str, str, str]:
    if aqi <= 50:
        return "Good", "Low", "green"
    if aqi <= 100:
        return "Moderate", "Moderate", "gold"
    if aqi <= 150:
        return "Unhealthy for sensitive groups", "Elevated", "orange"
    if aqi <= 200:
        return "Unhealthy", "High", "red"
    if aqi <= 300:
        return "Very unhealthy", "Very high", "purple"
    return "Hazardous", "Emergency", "maroon"


def deterministic_guidance(reading: AirQualityReading, activity: str, medical_conditions: str) -> str:
    category, risk, _ = us_aqi_category(reading.us_aqi)
    sensitive = bool(medical_conditions.strip())
    if reading.us_aqi <= 50:
        advice = "Outdoor activity is generally suitable. Normal precautions are appropriate."
    elif reading.us_aqi <= 100:
        advice = "Outdoor activity is usually suitable. Sensitive people may prefer shorter or lighter activity."
    elif reading.us_aqi <= 150:
        advice = "Reduce prolonged or strenuous outdoor activity, especially for sensitive groups."
    elif reading.us_aqi <= 200:
        advice = "Consider moving activity indoors or shortening and postponing strenuous outdoor activity."
    else:
        advice = "Avoid strenuous outdoor activity; consider indoor alternatives and follow local health guidance."

    return f"""### Health and activity assessment
- **AQI category:** {category}
- **Relative risk:** {risk}
- **Activity:** {activity or "Not specified"}
- **Assessment:** {advice}

### Practical precautions
- Check local forecasts and re-check conditions before leaving.
- Take breaks and reduce intensity if you develop coughing, chest discomfort, dizziness, or unusual breathlessness.
- {'Because sensitive conditions were noted, consult a clinician for a plan tailored to them.' if sensitive else 'People with asthma, heart or lung conditions, children, older adults, and pregnant people may be more sensitive.'}
- This guidance is informational and does not replace professional medical advice.
"""

