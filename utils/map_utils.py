import html
import time
from functools import lru_cache

import folium
import requests

from tools.weather_checker import geocode

COLORS = ["green", "blue", "purple", "orange", "red", "cadetblue", "darkgreen"]


@lru_cache(maxsize=256)
def find_place(name: str, lat: float, lon: float):
    """OpenStreetMap lookup, limited to about 60 km around the destination."""
    time.sleep(1)  # Nominatim usage policy: at most 1 request per second
    r = requests.get("https://nominatim.openstreetmap.org/search", timeout=10,
                     headers={"User-Agent": "TravelMateAI-demo/1.0"},
                     params={"q": name, "format": "jsonv2", "limit": 1, "bounded": 1,
                             "viewbox": f"{lon-.6},{lat+.6},{lon+.6},{lat-.6}"})
    r.raise_for_status()
    hits = r.json()
    return (float(hits[0]["lat"]), float(hits[0]["lon"])) if hits else None


def collect_points(destination: str, plan: list) -> list:
    try:
        city = geocode(destination)
    except requests.RequestException:
        return []
    if not city:
        return []
    points = [{"name": city["name"], "lat": city["lat"], "lon": city["lon"], "day": 0}]
    for day in plan[:7]:
        for stop in day["stops"]:
            try:
                found = find_place(stop["name"], city["lat"], city["lon"])
            except (requests.RequestException, ValueError, KeyError):
                continue
            if found:
                points.append({"name": stop["name"], "lat": found[0], "lon": found[1], "day": day["day"]})
    return points


def make_map(points: list) -> folium.Map:
    fmap = folium.Map(location=[points[0]["lat"], points[0]["lon"]], zoom_start=11)
    for p in points:
        text = html.escape(f"Day {p['day']}: {p['name']}" if p["day"] else p["name"])
        folium.Marker([p["lat"], p["lon"]], tooltip=text, popup=text,
                      icon=folium.Icon(color=COLORS[(p["day"] - 1) % 7] if p["day"] else "black")).add_to(fmap)
    if len(points) > 1:
        fmap.fit_bounds([[p["lat"], p["lon"]] for p in points])
    return fmap
