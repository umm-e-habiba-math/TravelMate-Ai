from unittest.mock import MagicMock, patch

import requests

from tools import weather_checker as w


def test_network_failure():
    w.geocode.cache_clear()
    with patch.object(w.requests, "get", side_effect=requests.ConnectionError):
        assert "error" in w.get_weather("Lahore")


def test_success():
    geo = {"results": [{"name": "Lahore", "latitude": 31.5, "longitude": 74.3}]}
    fc = {"current": {"time": "t", "temperature_2m": 8, "precipitation": 0, "wind_speed_10m": 5, "weather_code": 45},
          "daily": {"time": ["d"], "weather_code": [0], "temperature_2m_max": [18], "temperature_2m_min": [7],
                    "precipitation_probability_max": [0], "wind_speed_10m_max": [9]}}
    w.geocode.cache_clear()
    with patch.object(w.requests, "get", side_effect=[MagicMock(json=lambda: geo), MagicMock(json=lambda: fc)]):
        out = w.get_weather("Lahore")
    assert out["condition"] == "Fog" and "warm" in out["advice"]
