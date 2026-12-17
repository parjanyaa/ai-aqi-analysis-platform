import httpx

from .models import AirQualityReading, Location


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
AQI_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


class DataProviderError(RuntimeError):
    pass


def geocode(query: str, count: int = 8) -> list[Location]:
    try:
        response = httpx.get(GEOCODING_URL, params={"name": query, "count": count, "language": "en"}, timeout=15)
        response.raise_for_status()
        results = response.json().get("results", [])
    except (httpx.HTTPError, ValueError) as exc:
        raise DataProviderError(f"Location search failed: {exc}") from exc

    return [
        Location(
            name=item["name"],
            latitude=float(item["latitude"]),
            longitude=float(item["longitude"]),
            country=item.get("country", ""),
            admin1=item.get("admin1", ""),
        )
        for item in results
    ]


def fetch_reading(location: Location) -> AirQualityReading:
    common = {"latitude": location.latitude, "longitude": location.longitude, "timezone": "auto"}
    try:
        aq_response = httpx.get(
            AQI_URL,
            params={
                **common,
                "current": "european_aqi,us_aqi,pm2_5,pm10,carbon_monoxide,nitrogen_dioxide,ozone",
            },
            timeout=20,
        )
        aq_response.raise_for_status()
        aq_payload = aq_response.json()

        weather_response = httpx.get(
            WEATHER_URL,
            params={**common, "current": "temperature_2m,relative_humidity_2m,wind_speed_10m"},
            timeout=20,
        )
        weather_response.raise_for_status()
        weather_payload = weather_response.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise DataProviderError(f"Air-quality data request failed: {exc}") from exc

    aq = aq_payload.get("current", {})
    weather = weather_payload.get("current", {})
    required = ("european_aqi", "us_aqi", "pm2_5", "pm10")
    if not aq or any(aq.get(key) is None for key in required):
        raise DataProviderError("The provider returned incomplete air-quality data.")

    def number(key: str, default: float = 0.0) -> float:
        value = aq.get(key)
        return float(value if value is not None else default)

    return AirQualityReading(
        location=location,
        observed_at=str(aq.get("time", "")),
        european_aqi=number("european_aqi"),
        us_aqi=number("us_aqi"),
        pm2_5=number("pm2_5"),
        pm10=number("pm10"),
        carbon_monoxide=number("carbon_monoxide"),
        nitrogen_dioxide=number("nitrogen_dioxide"),
        ozone=number("ozone"),
        temperature_c=weather.get("temperature_2m"),
        humidity_percent=weather.get("relative_humidity_2m"),
        wind_speed_kmh=weather.get("wind_speed_10m"),
    )

