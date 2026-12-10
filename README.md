# weather-cli

Get the weather for a city from your terminal.

```
$ weather Chicago
Weather for Chicago, Illinois, United States
  ☀️ Clear sky
  Temperature: 35°F (feels like 27°F)
  Humidity:    78%
  Wind:        7 mph SW
  Precip:      0 inch

Forecast
  Today      ☁️ Overcast   46°F / 30°F   0% rain
  ...
```

Weather data comes from [Open-Meteo](https://open-meteo.com/). It's free and you don't need an API key. The script only uses the Python standard library, so there's nothing else to install.

## Install

You need Python 3.9 or newer.

```bash
git clone https://github.com/izaidi5/weather-cli
cd weather-cli
pip install -e .
```

If you'd rather not install it, this works from the repo folder:

```bash
PYTHONPATH=src python3 -m weather_cli Chicago
```

## Usage

```bash
weather Chicago               # current weather + 3 day forecast
weather "Austin, TX" -d 5     # 5 days instead of 3
weather London --metric       # Celsius, km/h, mm
weather Tokyo --json          # raw JSON from the API
weather                       # asks you for a city
```

Lots of cities share a name, so you can add a state or country after a comma ("Springfield, IL", "Paris, France") to get the right one. Without it you get whichever match Open-Meteo ranks first.

Options:

- `-m`, `--metric`: Celsius, km/h and mm
- `-i`, `--imperial`: Fahrenheit, mph and inches (this is the default)
- `-d N`, `--days N`: number of forecast days, 1 to 16 (default 3)
- `--json`: print the raw data
- `--no-emoji`: leave out the weather icons

It exits with 1 if it can't find the place or can't reach Open-Meteo, so you can use it in scripts.

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

The tests mock the network, so they run offline.

## Code layout

- `src/weather_cli/api.py`: looks up the city and fetches the forecast
- `src/weather_cli/format.py`: turns the response into the output above
- `src/weather_cli/cli.py`: command line arguments
- `tests/`: unit tests
