# City Weather Dashboard

Type a city name, get the current weather and today's prayer times, and see your last 5 searches. Built with Flask.

The page is in Arabic and reads right to left. The code and this README are in English.

## What it does

You type a city name in Arabic or English. The server looks up the city's coordinates, fetches the current weather for those coordinates, and fetches today's prayer times for the same place. Every search is saved in a small SQLite database and the page shows the last 5 searches. If the name is wrong or a service is down, the page shows a readable error message in Arabic instead of breaking.

The whole project is one Python file and one HTML page. No server to set up, no database to install.

## Files

| File | What it does |
|---|---|
| `app.py` | The whole server: serves the page, calls the three APIs, handles the database, returns one JSON response. |
| `templates/index.html` | The page you see: search box, weather card, prayer times card, recent searches list. HTML, CSS and JavaScript in one file. |
| `requirements.txt` | The two libraries to install: `flask` and `requests`. |
| `searches.db` | The database file. Created automatically on the first run. |
| `README.md` | This file. |

## Run it on Windows

1. Install Python from https://www.python.org/downloads/ and run the installer. Tick **Add python.exe to PATH** before you click Install.
2. Download the project and open its folder.
3. In the folder's address bar, type `cmd` and press Enter. This opens a command prompt in that folder.
4. Run `python -m pip install -r requirements.txt`
5. Run `python app.py`
6. Open http://127.0.0.1:5000 in your browser.

The app starts in debug mode on port 5000.

## Quick test

- Type `القاهرة` and click اعرض. The temperature and the prayer times should appear.
- Type `xzxzxz`. You should get the message المدينة دي مش موجودة.
- Stop the server with Ctrl+C and start it again. The last searches are still there.

## The three APIs

1. Open-Meteo Geocoding, `https://geocoding-api.open-meteo.com/v1/search`: turns the city name into coordinates, a country and a timezone.
2. Open-Meteo Forecast, `https://api.open-meteo.com/v1/forecast`: current temperature, feels-like, humidity, wind and weather code.
3. Aladhan, `https://api.aladhan.com/v1/timings/DD-MM-YYYY`: today's prayer times for those coordinates. `method=5` is the Egyptian General Authority of Survey calculation.

All three are free and need no API key.

## One thing to know about the city search

The geocoding service returns its first match for the name, and well-known names exist in more than one country, so a search can land on the wrong place. "المنصورة" comes back as a town in Yemen rather than the Egyptian city, because the Egyptian one is not in the service's database. That comes from the service, not from the code. Use a name the service knows, such as `القاهرة`, `طلخا` or `ميت غمر`, or type the English name.
