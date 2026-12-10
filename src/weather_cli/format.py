"""Turn Open-Meteo responses into readable terminal output."""

from __future__ import annotations

from datetime import date

# WMO weather interpretation codes used by Open-Meteo.
WMO_CODES = {
    0: ("Clear sky", "☀️"), 1: ("Mainly clear", "🌤️"), 2: ("Partly cloudy", "⛅"),
    3: ("Overcast", "☁️"), 45: ("Fog", "🌫️"), 48: ("Freezing fog", "🌫️"),
    51: ("Light drizzle", "🌦️"), 53: ("Drizzle", "🌦️"), 55: ("Heavy drizzle", "🌧️"),
    56: ("Freezing drizzle", "🌧️"), 57: ("Heavy freezing drizzle", "🌧️"),
    61: ("Light rain", "🌦️"), 63: ("Rain", "🌧️"), 65: ("Heavy rain", "🌧️"),
    66: ("Freezing rain", "🌧️"), 67: ("Heavy freezing rain", "🌧️"),
    71: ("Light snow", "🌨️"), 73: ("Snow", "🌨️"), 75: ("Heavy snow", "❄️"),
    77: ("Snow grains", "🌨️"), 80: ("Light showers", "🌦️"), 81: ("Showers", "🌧️"),
    82: ("Violent showers", "⛈️"), 85: ("Snow showers", "🌨️"), 86: ("Heavy snow showers", "❄️"),
    95: ("Thunderstorm", "⛈️"), 96: ("Thunderstorm with hail", "⛈️"),
    99: ("Severe thunderstorm with hail", "⛈️"),
}

COMPASS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]


def describe(code: int | None, emoji: bool = True) -> str:
    text, icon = WMO_CODES.get(code if code is not None else -1, ("Unknown", "❔"))
    return f"{icon} {text}" if emoji else text


def compass(degrees: float | None) -> str:
    if degrees is None:
        return ""
    return COMPASS[int((degrees % 360) / 45 + 0.5) % 8]


def render(label: str, data: dict, emoji: bool = True) -> str:
    cu = data.get("current_units", {})
    c = data["current"]
    t_unit = cu.get("temperature_2m", "°")
    w_unit = cu.get("wind_speed_10m", "").replace("mp/h", "mph")
    p_unit = cu.get("precipitation", "")

    lines = [
        f"Weather for {label}",
        f"  {describe(c.get('weather_code'), emoji)}",
        f"  Temperature: {c['temperature_2m']:.0f}{t_unit} (feels like {c['apparent_temperature']:.0f}{t_unit})",
        f"  Humidity:    {c['relative_humidity_2m']:.0f}%",
        f"  Wind:        {c['wind_speed_10m']:.0f} {w_unit} {compass(c.get('wind_direction_10m'))}".rstrip(),
        f"  Precip:      {c.get('precipitation', 0):g} {p_unit}",
    ]

    d = data.get("daily")
    if d and d.get("time"):
        lines.append("")
        lines.append("Forecast")
        for i, day in enumerate(d["time"]):
            name = "Today" if i == 0 else date.fromisoformat(day).strftime("%a %b %d")
            hi, lo = d["temperature_2m_max"][i], d["temperature_2m_min"][i]
            pop = (d.get("precipitation_probability_max") or [None] * len(d["time"]))[i]
            rain = f"  {pop:.0f}% rain" if pop is not None else ""
            lines.append(
                f"  {name:<10} {describe(d['weather_code'][i], emoji):<26} "
                f"{f'{hi:.0f}{t_unit}':>6} / {f'{lo:.0f}{t_unit}':<6}{rain}".rstrip()
            )
    return "\n".join(lines)
