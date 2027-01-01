# title: Weather
# side: right
# refresh: 1800
# order: 20
# Sends your city to open-meteo.com. Delete this file if you do not want that.
import json
import os
import urllib.parse
import urllib.request


def get(url, **query):
    with urllib.request.urlopen(f"{url}?{urllib.parse.urlencode(query)}", timeout=10) as r:
        return json.load(r)


city = os.environ.get("JARVIS_CITY")
if not city:
    print("Run setup and enter a city")
else:
    places = get("https://geocoding-api.open-meteo.com/v1/search", name=city, count=1).get("results")
    if not places:
        print(f"City not found: {city}")
    else:
        p = places[0]
        w = get("https://api.open-meteo.com/v1/forecast", latitude=p["latitude"], longitude=p["longitude"], timezone="auto", forecast_days=2,
                current="temperature_2m", daily="temperature_2m_min,temperature_2m_max,precipitation_probability_max")
        d = w["daily"]
        print(f"{p['name']} | {w['current']['temperature_2m']:.0f}°")
        for i, label in enumerate(("Today", "Tomorrow")):
            print(f"{label} | {d['temperature_2m_min'][i]:.0f}° / {d['temperature_2m_max'][i]:.0f}°, rain {d['precipitation_probability_max'][i]}%")
