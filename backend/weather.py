import json
import os
import urllib.parse
import urllib.request


def get_json(url, **params):
    with urllib.request.urlopen(f"{url}?{urllib.parse.urlencode(params)}", timeout=20) as response:
        return json.load(response)


def get_weather():
    city = os.getenv("CITY")
    if not city:
        return ["Weather is not set up."]

    try:
        place = get_json("https://geocoding-api.open-meteo.com/v1/search",
                         name=city, count=1, countryCode="IN")["results"][0]
        day = get_json(
            "https://api.open-meteo.com/v1/forecast",
            latitude=place["latitude"],
            longitude=place["longitude"],
            daily="temperature_2m_max,temperature_2m_min,precipitation_probability_max",
            timezone="Asia/Kolkata",
            forecast_days=1,
        )["daily"]
        return [
            f"{place['name']} weather",
            f"High {round(day['temperature_2m_max'][0])}C, low {round(day['temperature_2m_min'][0])}C",
            f"Rain chance {day['precipitation_probability_max'][0]}%",
        ]
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        return ["Could not get weather."]
