from typing import Any
import json
from functools import lru_cache

import requests
from crewai.tools import BaseTool
from pydantic import BaseModel

CODES = {0: "Clear", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast", 45: "Fog", 48: "Rime fog",
         51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle", 56: "Freezing drizzle", 57: "Freezing drizzle",
         61: "Light rain", 63: "Rain", 65: "Heavy rain", 66: "Freezing rain", 67: "Freezing rain",
         71: "Light snow", 73: "Snow", 75: "Heavy snow", 77: "Snow grains", 80: "Light showers",
         81: "Showers", 82: "Violent showers", 85: "Snow showers", 86: "Heavy snow showers",
         95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Thunderstorm with heavy hail"}


@lru_cache(maxsize=128)
def geocode(name: str):
    r = requests.get("https://geocoding-api.open-meteo.com/v1/search",
                     params={"name": name.split(",")[0].strip(), "count": 1}, timeout=10)
    r.raise_for_status()
    hits = r.json().get("results")
    if not hits:
        return None
    h = hits[0]
    return {"name": h["name"], "country": h.get("country", ""), "lat": h["latitude"], "lon": h["longitude"]}


def advice(temp, rain, wind) -> str:
    tips = []
    if temp is not None and temp >= 35: tips.append("Avoid midday sun and carry water.")
    if temp is not None and temp <= 10: tips.append("Pack warm layers.")
    if (rain or 0) >= 50: tips.append("Carry rain gear and keep an indoor backup.")
    if (wind or 0) >= 40: tips.append("Take care at exposed viewpoints.")
    return " ".join(tips) or "Conditions look manageable for sightseeing."


def get_weather(destination: str) -> dict:
    try:
        place = geocode(destination)
        if not place:
            return {"error": f"Could not find a place called '{destination}'."}
        r = requests.get("https://api.open-meteo.com/v1/forecast", timeout=10, params={
            "latitude": place["lat"], "longitude": place["lon"], "timezone": "auto", "forecast_days": 7,
            "current": "temperature_2m,apparent_temperature,precipitation,wind_speed_10m,weather_code",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,wind_speed_10m_max"})
        r.raise_for_status()
        data = r.json()
        c, d = data["current"], data["daily"]
        forecast = [{"date": day, "condition": CODES.get(d["weather_code"][i], "Unknown"),
                     "max_c": d["temperature_2m_max"][i], "min_c": d["temperature_2m_min"][i],
                     "rain_chance_pct": d["precipitation_probability_max"][i],
                     "max_wind_kmh": d["wind_speed_10m_max"][i]} for i, day in enumerate(d["time"])]
        return {"place": place, "observed_at": c["time"], "timezone": data.get("timezone"),
                "temp_c": c["temperature_2m"], "feels_like_c": c.get("apparent_temperature"),
                "precipitation_mm": c["precipitation"], "wind_kmh": c["wind_speed_10m"],
                "condition": CODES.get(c["weather_code"], "Unknown"), "forecast": forecast,
                "advice": advice(c["temperature_2m"], forecast[0]["rain_chance_pct"] if forecast else 0,
                                 c["wind_speed_10m"])}
    except (requests.RequestException, KeyError, ValueError, IndexError):
        return {"error": "Live weather is temporarily unavailable."}


class WeatherInput(BaseModel):
    destination: str


class WeatherCheckerTool(BaseTool):
    name: str = "WeatherCheckerTool"
    description: str = "Current weather and 7-day forecast for a destination (city or town)."
    args_schema: type[BaseModel] = WeatherInput
    store: Any  # Any keeps the same dict; a dict annotation would copy it

    def _run(self, destination: str) -> str:
        result = get_weather(destination)
        if "error" not in result:
            self.store["weather"] = result
        return json.dumps(result)
