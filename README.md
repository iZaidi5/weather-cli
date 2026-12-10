# Weather CLI

A small Python command line tool that shows current weather and a short forecast
for any place you type. It uses the free [Open-Meteo](https://open-meteo.com/) API,
so there is no API key to set up, and it has no third-party dependencies.

## Install

```bash
cd weather-cli
python3 -m pip install -e .
```

Or run it without installing: `PYTHONPATH=src python3 -m weather_cli Chicago`

## Usage

```bash
weather Chicago                 # current conditions + 3-day forecast (°F)
weather "Austin, TX" -d 5       # 5-day forecast; state/country after a comma narrows the match
weather London --metric         # °C, km/h, mm
weather Tokyo --json            # raw JSON
weather                         # prompts for a location
```

| Option | Meaning |
| --- | --- |
| `-m`, `--metric` | Celsius, km/h, mm |
| `-i`, `--imperial` | Fahrenheit, mph, inches (default) |
| `-d N`, `--days N` | Forecast days, 1-16 (default 3) |
| `--json` | Print the raw API data |
| `--no-emoji` | Plain text without weather icons |

Exit code is 0 on success and 1 when the place can't be found or the service is unreachable.

## Development

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Layout:

```
src/weather_cli/
  api.py      # geocoding + forecast calls (Open-Meteo)
  format.py   # weather-code descriptions and terminal output
  cli.py      # argparse entry point (`weather` command)
tests/        # unit tests with the network mocked out
```
