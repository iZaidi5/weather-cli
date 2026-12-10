import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

from weather_cli import api, cli
from weather_cli.format import compass, describe, render

GEO = {"results": [
    {"name": "Springfield", "country": "United States", "country_code": "US", "admin1": "Missouri",
     "latitude": 37.2, "longitude": -93.3, "timezone": "America/Chicago"},
    {"name": "Springfield", "country": "United States", "country_code": "US", "admin1": "Illinois",
     "latitude": 39.8, "longitude": -89.6, "timezone": "America/Chicago"},
]}

FORECAST = {
    "current_units": {"temperature_2m": "°F", "wind_speed_10m": "mp/h", "precipitation": "inch"},
    "current": {"temperature_2m": 41.3, "apparent_temperature": 35.2, "relative_humidity_2m": 70,
                "weather_code": 3, "wind_speed_10m": 9.4, "wind_direction_10m": 200, "precipitation": 0},
    "daily": {"time": ["2026-12-10", "2026-12-11"], "weather_code": [3, 61],
              "temperature_2m_max": [45, 50], "temperature_2m_min": [30, 38],
              "precipitation_probability_max": [5, 80]},
}


def fake_get_json(url, params):
    return GEO if url == api.GEOCODE_URL else FORECAST


class GeocodeTests(unittest.TestCase):
    @mock.patch.object(api, "_get_json", side_effect=fake_get_json)
    def test_first_result_by_default(self, _):
        self.assertEqual(api.geocode("Springfield").admin1, "Missouri")

    @mock.patch.object(api, "_get_json", side_effect=fake_get_json)
    def test_state_name_hint(self, _):
        self.assertEqual(api.geocode("Springfield, Illinois").admin1, "Illinois")

    @mock.patch.object(api, "_get_json", side_effect=fake_get_json)
    def test_state_abbreviation_hint(self, _):
        self.assertEqual(api.geocode("Springfield, IL").admin1, "Illinois")

    @mock.patch.object(api, "_get_json", return_value={})
    def test_unknown_place(self, _):
        with self.assertRaises(api.WeatherError):
            api.geocode("Nowhereville")

    def test_empty_query(self):
        with self.assertRaises(api.WeatherError):
            api.geocode("   ")


class FormatTests(unittest.TestCase):
    def test_describe(self):
        self.assertEqual(describe(0, emoji=False), "Clear sky")
        self.assertEqual(describe(1234, emoji=False), "Unknown")

    def test_compass(self):
        self.assertEqual(compass(0), "N")
        self.assertEqual(compass(200), "S")
        self.assertEqual(compass(350), "N")

    def test_render(self):
        out = render("Springfield, Missouri, United States", FORECAST, emoji=False)
        self.assertIn("41°F (feels like 35°F)", out)
        self.assertIn("Overcast", out)
        self.assertIn("Today", out)
        self.assertIn("80% rain", out)
        self.assertIn("mph", out)
        self.assertIn("45°F / 30°F", out)


class CliTests(unittest.TestCase):
    @mock.patch.object(api, "_get_json", side_effect=fake_get_json)
    def test_main_prints_weather(self, _):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli.main(["Springfield,", "IL", "--no-emoji"])
        self.assertEqual(code, 0)
        self.assertIn("Weather for Springfield, Illinois, United States", buf.getvalue())

    @mock.patch.object(api, "_get_json", side_effect=fake_get_json)
    def test_json_output(self, _):
        buf = io.StringIO()
        with redirect_stdout(buf):
            cli.main(["Springfield", "--json"])
        self.assertIn("weather", json.loads(buf.getvalue()))

    @mock.patch.object(api, "_get_json", side_effect=api.WeatherError("boom"))
    def test_error_exit_code(self, _):
        err = io.StringIO()
        with redirect_stderr(err):
            code = cli.main(["Chicago"])
        self.assertEqual(code, 1)
        self.assertIn("boom", err.getvalue())


if __name__ == "__main__":
    unittest.main()
