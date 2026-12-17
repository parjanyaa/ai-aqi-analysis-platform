from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Location:
    name: str
    latitude: float
    longitude: float
    country: str = ""
    admin1: str = ""

    @property
    def label(self) -> str:
        parts = [self.name, self.admin1, self.country]
        return ", ".join(dict.fromkeys(p for p in parts if p))


@dataclass(frozen=True)
class AirQualityReading:
    location: Location
    observed_at: str
    european_aqi: float
    us_aqi: float
    pm2_5: float
    pm10: float
    carbon_monoxide: float
    nitrogen_dioxide: float
    ozone: float
    temperature_c: Optional[float]
    humidity_percent: Optional[float]
    wind_speed_kmh: Optional[float]


@dataclass(frozen=True)
class ActivityProfile:
    activity: str
    duration_minutes: int
    medical_conditions: str = ""

