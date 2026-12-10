"""Command line entry point: `weather <location> [options]`."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .api import WeatherError, fetch_forecast, geocode
from .format import render


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="weather",
        description="Show current weather and a short forecast for a location.",
        epilog="Examples:  weather Chicago   |   weather \"Austin, TX\" -d 5   |   weather London --metric",
    )
    p.add_argument("location", nargs="*", help="City or place name, e.g. Chicago or \"Paris, France\"")
    units = p.add_mutually_exclusive_group()
    units.add_argument("-m", "--metric", action="store_true", help="Use °C, km/h and mm")
    units.add_argument("-i", "--imperial", action="store_true", help="Use °F, mph and inches (default)")
    p.add_argument("-d", "--days", type=int, default=3, help="Days of forecast to show, 1-16 (default 3)")
    p.add_argument("--json", action="store_true", help="Print the raw JSON response instead")
    p.add_argument("--no-emoji", action="store_true", help="Plain text output without weather icons")
    p.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    location = " ".join(args.location).strip()
    if not location:
        try:
            location = input("Location: ").strip()
        except EOFError:
            location = ""
    units = "metric" if args.metric else "imperial"

    try:
        place = geocode(location)
        data = fetch_forecast(place, units=units, days=args.days)
    except WeatherError as e:
        print(f"weather: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130

    if args.json:
        print(json.dumps({"place": place.__dict__, "weather": data}, indent=2))
    else:
        print(render(place.label, data, emoji=not args.no_emoji))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
