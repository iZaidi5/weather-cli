"""Thin client for the free Open-Meteo APIs (no API key required)."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
USER_AGENT = "weather-cli/0.1"
TIMEOUT = 10


class WeatherError(Exception):
    """Raised for any user-facing failure (bad location, network, API)."""


@dataclass
class Place:
    name: str
    country: str
    admin1: str
    latitude: float
    longitude: float
    timezone: str

    @property
    def label(self) -> str:
        parts = [self.name]
        if self.admin1 and self.admin1 != self.name:
            parts.append(self.admin1)
        if self.country:
            parts.append(self.country)
        return ", ".join(parts)


def _get_json(url: str, params: dict) -> dict:
    full = f"{url}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(full, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        raise WeatherError(f"Weather service returned HTTP {e.code}.") from e
    except (urllib.error.URLError, TimeoutError) as e:
        raise WeatherError(f"Could not reach the weather service: {e}") from e
    except json.JSONDecodeError as e:
        raise WeatherError("Weather service returned an unreadable response.") from e


def geocode(query: str) -> Place:
    """Turn a free-text place name (e.g. 'Austin, TX' or 'Paris') into coordinates."""
    query = query.strip()
    if not query:
        raise WeatherError("Please give a location, e.g. `weather Chicago`.")

    # Open-Meteo matches on the place name only, so search on the part before
    # the first comma and use the rest to pick the best match.
    name, _, hint = query.partition(",")
    data = _get_json(GEOCODE_URL, {"name": name.strip(), "count": 10, "language": "en"})
    results = data.get("results") or []
    if not results:
        raise WeatherError(f"Couldn't find a place called '{query}'.")

    hint = hint.strip().lower()
    if hint:
        def matches(r: dict) -> bool:
            fields = [r.get("country", ""), r.get("country_code", ""), r.get("admin1", "")]
            return any(hint == f.lower() or hint in f.lower() for f in fields if f)

        filtered = [r for r in results if matches(r)]
        results = filtered or [r for r in results if _us_state_match(hint, r)] or results

    r = results[0]
    return Place(
        name=r.get("name", name),
        country=r.get("country", ""),
        admin1=r.get("admin1", ""),
        latitude=r["latitude"],
        longitude=r["longitude"],
        timezone=r.get("timezone", "auto"),
    )


_US_STATES = {
    "al": "alabama", "ak": "alaska", "az": "arizona", "ar": "arkansas", "ca": "california",
    "co": "colorado", "ct": "connecticut", "de": "delaware", "fl": "florida", "ga": "georgia",
    "hi": "hawaii", "id": "idaho", "il": "illinois", "in": "indiana", "ia": "iowa",
    "ks": "kansas", "ky": "kentucky", "la": "louisiana", "me": "maine", "md": "maryland",
    "ma": "massachusetts", "mi": "michigan", "mn": "minnesota", "ms": "mississippi",
    "mo": "missouri", "mt": "montana", "ne": "nebraska", "nv": "nevada", "nh": "new hampshire",
    "nj": "new jersey", "nm": "new mexico", "ny": "new york", "nc": "north carolina",
    "nd": "north dakota", "oh": "ohio", "ok": "oklahoma", "or": "oregon", "pa": "pennsylvania",
    "ri": "rhode island", "sc": "south carolina", "sd": "south dakota", "tn": "tennessee",
    "tx": "texas", "ut": "utah", "vt": "vermont", "va": "virginia", "wa": "washington",
    "wv": "west virginia", "wi": "wisconsin", "wy": "wyoming", "dc": "district of columbia",
}


def _us_state_match(hint: str, r: dict) -> bool:
    state = _US_STATES.get(hint)
    return bool(state) and r.get("country_code") == "US" and r.get("admin1", "").lower() == state


def fetch_forecast(place: Place, units: str = "imperial", days: int = 3) -> dict:
    """Fetch current conditions plus a daily forecast for `place`."""
    imperial = units == "imperial"
    params = {
        "latitude": place.latitude,
        "longitude": place.longitude,
        "timezone": place.timezone or "auto",
        "current": ",".join([
            "temperature_2m", "apparent_temperature", "relative_humidity_2m",
            "weather_code", "wind_speed_10m", "wind_direction_10m", "precipitation",
        ]),
        "daily": ",".join([
            "weather_code", "temperature_2m_max", "temperature_2m_min",
            "precipitation_probability_max",
        ]),
        "forecast_days": max(1, min(days, 16)),
        "temperature_unit": "fahrenheit" if imperial else "celsius",
        "wind_speed_unit": "mph" if imperial else "kmh",
        "precipitation_unit": "inch" if imperial else "mm",
    }
    data = _get_json(FORECAST_URL, params)
    if "current" not in data:
        raise WeatherError(data.get("reason", "Weather service returned no data."))
    return data
