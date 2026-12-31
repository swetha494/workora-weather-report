
"""weather.py: today's weather for any city, from the free Open-Meteo service."""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass

import requests

from offline import saved_answers


GEOCODING_URL = 'https://geocoding-api.open-meteo.com/v1/search'
FORECAST_URL = 'https://api.open-meteo.com/v1/forecast'

TIMEOUT = 10

CURRENT = [
    'temperature_2m',
    'relative_humidity_2m',
    'wind_speed_10m',
    'weather_code'
]

DAILY = [
    'temperature_2m_max',
    'temperature_2m_min',
    'precipitation_probability_max',
    'wind_speed_10m_max',
    'weather_code'
]


WEATHER_CODES = {
    0: 'clear sky',
    1: 'mainly clear',
    2: 'partly cloudy',
    3: 'overcast',
    45: 'fog',
    48: 'depositing rime fog',
    51: 'light drizzle',
    53: 'moderate drizzle',
    55: 'dense drizzle',
    56: 'light freezing drizzle',
    57: 'dense freezing drizzle',
    61: 'slight rain',
    63: 'moderate rain',
    65: 'heavy rain',
    66: 'light freezing rain',
    67: 'heavy freezing rain',
    71: 'slight snowfall',
    73: 'moderate snowfall',
    75: 'heavy snowfall',
    77: 'snow grains',
    80: 'slight rain showers',
    81: 'moderate rain showers',
    82: 'violent rain showers',
    85: 'slight snow showers',
    86: 'heavy snow showers',
    95: 'thunderstorm',
    96: 'thunderstorm with slight hail',
    97: 'heavy thunderstorm',
    99: 'thunderstorm with heavy hail',
}


class WeatherError(Exception):
    """A problem to tell the user in plain words, instead of a Traceback."""


@dataclass
class Place:
    name: str
    region: str
    country: str
    latitude: float
    longitude: float

    def label(self) -> str:
        return ', '.join(
            part for part in (self.name, self.region, self.country) if part
        )


def describe(code) -> str:
    """Convert a weather code into words."""
    return WEATHER_CODES.get(code, f'weather code {code}')


# TODO 1: one request
def get_json(url: str, params: dict, get=requests.get) -> dict:
    """Send a request and return its JSON answer."""

    try:
        response = get(url, params=params, timeout=TIMEOUT)

    except requests.Timeout:
        raise WeatherError(
            f'The weather service did not answer within {TIMEOUT} seconds.'
        ) from None

    except requests.ConnectionError:
        raise WeatherError(
            'Could not reach the weather service. Check your internet connection.'
        ) from None

    try:
        data = response.json()

    except ValueError:
        data = None

    if response.status_code != 200:

        if isinstance(data, dict) and data.get('reason'):
            raise WeatherError(data['reason'])

        raise WeatherError(
            f'The weather service returned status {response.status_code}.'
        )

    if not isinstance(data, dict):
        raise WeatherError(
            'The weather service sent an answer that is not JSON.'
        )

    return data


# TODO 2: where is it?
def find_place(name: str, get=requests.get) -> Place:
    """Find a city and return its location."""

    name = name.strip()

    if not name:
        raise WeatherError('Please type a city name.')

    params = {
        'name': name,
        'count': 1,
        'language': 'en',
        'format': 'json'
    }

    data = get_json(GEOCODING_URL, params, get)

    results = data.get('results')

    if not results:
        raise WeatherError(
            f"No place called '{name}' was found. "
            'Check the spelling, or add the country: Pune, India.'
        )

    result = results[0]

    return Place(
        name=result.get('name', ''),
        region=result.get('admin1', ''),
        country=result.get('country', ''),
        latitude=result['latitude'],
        longitude=result['longitude']
    )


# TODO 3: the forecast
def get_forecast(place: Place, get=requests.get) -> dict:
    """Get the current weather and today's forecast."""

    params = {
        'latitude': place.latitude,
        'longitude': place.longitude,
        'current': ','.join(CURRENT),
        'daily': ','.join(DAILY),
        'timezone': 'auto',
        'forecast_days': 1
    }

    data = get_json(FORECAST_URL, params, get)

    if not isinstance(data.get('current'), dict) or not isinstance(data.get('daily'), dict):
        raise WeatherError(
            'The weather service did not return a complete forecast.'
        )

    return data


# TODO 4: the report
def make_report(place: Place, data: dict) -> str:
    """Create a readable weather report."""

    current = data.get('current', {})
    daily = data.get('daily', {})

    current_units = data.get('current_units', {})
    daily_units = data.get('daily_units', {})

    def value_or_missing(value):
        if value is None:
            return 'not available'
        return str(value)

    def daily_value(key):
        values = daily.get(key)

        if not isinstance(values, list) or not values:
            return None

        return values[0]

    temperature = value_or_missing(current.get('temperature_2m'))
    temperature_unit = current_units.get('temperature_2m', '')

    condition = describe(current.get('weather_code')) if current.get('weather_code') is not None else 'not available'

    minimum = value_or_missing(daily_value('temperature_2m_min'))
    minimum_unit = daily_units.get('temperature_2m_min', '')

    maximum = value_or_missing(daily_value('temperature_2m_max'))
    maximum_unit = daily_units.get('temperature_2m_max', '')

    rain = value_or_missing(daily_value('precipitation_probability_max'))
    rain_unit = daily_units.get('precipitation_probability_max', '')

    wind = value_or_missing(daily_value('wind_speed_10m_max'))
    wind_unit = daily_units.get('wind_speed_10m_max', '')

    daily_code = daily_value('weather_code')
    daily_condition = describe(daily_code) if daily_code is not None else 'not available'

    report = [
        f'Weather Report: {place.label()}',
        '',
        'Current Weather',
        f'Temperature: {temperature} {temperature_unit}'.rstrip(),
        f'Condition: {condition}',
        '',
        "Today's Forecast",
        f'Lowest temperature: {minimum} {minimum_unit}'.rstrip(),
        f'Highest temperature: {maximum} {maximum_unit}'.rstrip(),
        f'Chance of rain: {rain}{rain_unit}',
        f'Maximum wind speed: {wind} {wind_unit}'.rstrip(),
        f'Forecast condition: {daily_condition}',
        '',
        'Weather data by Open-Meteo.com'
    ]

    return '\n'.join(report)


# TODO 5: all together
def weather_for(name: str, get=requests.get) -> str:
    """Find the place, get its forecast and create the report."""

    place = find_place(name, get)
    forecast = get_forecast(place, get)

    return make_report(place, forecast)


def main(argv: list[str] | None = None) -> int:

    parser = argparse.ArgumentParser(
        description="Today's weather for a city, from Open-Meteo."
    )

    parser.add_argument(
        'city',
        nargs='*',
        help='the city, such as Pune or "Leh, India"'
    )

    parser.add_argument(
        '--saved',
        metavar='FOLDER',
        help='answer from saved files instead of the internet'
    )

    args = parser.parse_args(argv)

    try:
        name = ' '.join(args.city) or input('City: ')

        get = saved_answers(args.saved) if args.saved else requests.get

        print(weather_for(name, get))

    except WeatherError as err:
        print(f'Sorry: {err}')
        return 1

    except (EOFError, KeyboardInterrupt):
        print()
        return 1

    return 0


if __name__ == '__main__':
    sys.exit(main())
