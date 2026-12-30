"""The weather forecast from Open-Meteo, which is free for non-commercial use and needs no key."""

import datetime as dt

import requests
from pydantic import BaseModel

from outfitiq.wardrobe import Season

CITY_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
TIMEOUT = 10  # seconds


class Weather(BaseModel):
    place: str
    date: dt.date
    feels_like_low: float  # coldest point of the day and night, in °C
    feels_like_high: float  # warmest point of the day, in °C
    rain_chance: int  # per cent

    @property
    def is_wet(self) -> bool:
        return self.rain_chance >= 50

    @property
    def is_cold(self) -> bool:
        """Cold enough for a coat. Go by the warmest point: the coldest is usually at night."""
        return self.feels_like_high < 14

    @property
    def seasons(self) -> set[Season]:
        """Which clothes suit the temperature. The month won't do: December is summer in Sydney."""
        if self.feels_like_high < 10:
            return {"winter"}
        if self.feels_like_high < 18:
            return {"spring", "autumn"}
        return {"summer"}

    def describe(self) -> str:
        return (
            f"{self.place}, {self.date:%A %d %B}: feels like {self.feels_like_low:.0f} to "
            f"{self.feels_like_high:.0f}°C, {self.rain_chance}% chance of rain"
        )


def get_weather(city: str) -> Weather:
    """Today's weather."""
    return get_forecast(city, days=1)[0]


def get_forecast(city: str, days: int = 7) -> list[Weather]:
    """Find the city, then ask for the forecast there, starting today."""
    found = _get(CITY_URL, {"name": city, "count": 1}).get("results")
    if not found:
        raise ValueError(f"I can't find a place called {city!r}")
    place = found[0]
    daily = _get(
        FORECAST_URL,
        {
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "daily": "apparent_temperature_min,apparent_temperature_max,precipitation_probability_max",
            "timezone": "auto",
            "forecast_days": days,
        },
    )["daily"]
    return [
        Weather(
            place=", ".join(filter(None, [place["name"], place.get("country")])),
            date=daily["time"][day],
            feels_like_low=daily["apparent_temperature_min"][day],
            feels_like_high=daily["apparent_temperature_max"][day],
            rain_chance=daily["precipitation_probability_max"][day] or 0,
        )
        for day in range(len(daily["time"]))
    ]


def _get(url: str, params: dict) -> dict:
    response = requests.get(url, params=params, timeout=TIMEOUT)
    if response.status_code == 429:
        raise ValueError("The free weather service has had too many requests today from your network")
    response.raise_for_status()
    return response.json()
