# ============================================================
#  مشروع الطقس - نسخة بايثون
#  بياخد اسم مدينة، بينادي 3 APIs، ويرجع JSON واحد
#  التشغيل:  python app.py  وبعدها افتح http://127.0.0.1:5000
# ============================================================
import os
import sqlite3
from datetime import datetime

import requestshttps://github.com/aboda4u/city-weather-dashboard.git
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

DB_FILE = "searches.db"      # ملف الداتابيز، بيتعمل لوحده أول تشغيل

# ---------- عناوين الـ 3 APIs ----------
GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"   # 1) الاسم -> إحداثيات
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"       # 2) الطقس الحالي
PRAYER_URL = "https://api.aladhan.com/v1/timings/"           # 3) مواقيت الصلاة

TIMEOUT = 8   # مهلة كل طلب خارجي بالثواني


# ---------- دالة مساعدة: بتنادي أي API وترجع JSON أو None ----------
def get_json(url, params):
    try:
        r = requests.get(url, params=params, timeout=TIMEOUT,
                         headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        return r.json()
    except Exception:
        return None       # أي مشكلة (شبكة / رد غلط) بترجع None


# ---------- تحويل كود الطقس لوصف عربي ----------
def weather_desc(code):
    if code == 0:
        return "صافي"
    if code <= 2:
        return "غائم جزئياً"
    if code == 3:
        return "غائم"
    if code in (45, 48):
        return "ضباب"
    if 51 <= code <= 57:
        return "رذاذ"
    if 61 <= code <= 67:
        return "مطر"
    if 71 <= code <= 77:
        return "ثلج"
    if 80 <= code <= 82:
        return "زخات مطر"
    if code >= 95:
        return "عاصفة رعدية"
    return "غير معروف"


# ---------- الداتابيز (sqlite جوه بايثون، مش محتاجة أي برنامج تاني) ----------
def db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS searches (
                          id INTEGER PRIMARY KEY AUTOINCREMENT,
                          city TEXT NOT NULL,
                          country TEXT,
                          created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")


def save_search(city, country):
    try:
        with db() as conn:
            conn.execute("INSERT INTO searches (city, country) VALUES (?, ?)",
                         (city, country))
    except Exception:
        pass              # لو الداتابيز فشلت، الصفحة تفضل شغالة


def recent_searches():
    try:
        with db() as conn:
            rows = conn.execute(
                "SELECT city, country, created_at FROM searches ORDER BY id DESC LIMIT 5"
            ).fetchall()
        return [dict(row) for row in rows]
    except Exception:
        return []


# ---------- الصفحة الرئيسية ----------
@app.route("/")
def home():
    return render_template("index.html")


# ---------- الـ endpoint اللي الصفحة بتناديه ----------
@app.route("/api/weather")
def api_weather():
    city = (request.args.get("city") or "").strip()
    if not city:
        return jsonify(ok=False, error="اكتب اسم المدينة الأول"), 400

    # 1) Geocoding: بنحول اسم المدينة لإحداثيات
    geo = get_json(GEO_URL, {"name": city, "count": 1,
                             "language": "ar", "format": "json"})
    if geo is None:
        return jsonify(ok=False, error="تعذر الاتصال بخدمة تحديد المدن، جرب تاني"), 502
    if not geo.get("results"):
        return jsonify(ok=False, error="المدينة دي مش موجودة، تأكد من الاسم"), 404

    place = geo["results"][0]
    lat, lon = place["latitude"], place["longitude"]
    name = place["name"]
    country = place.get("country", "")

    # 2) الطقس الحالي
    w = get_json(WEATHER_URL, {
        "latitude": lat, "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,"
                   "weather_code,wind_speed_10m"})
    if not w or "current" not in w:
        return jsonify(ok=False, error="تعذر جلب بيانات الطقس، جرب تاني"), 502
    cur = w["current"]

    # 3) مواقيت الصلاة
    today = datetime.now().strftime("%d-%m-%Y")
    p = get_json(PRAYER_URL + today,
                 {"latitude": lat, "longitude": lon, "method": 5})
    if not p or "data" not in p or "timings" not in p["data"]:
        return jsonify(ok=False, error="تعذر جلب مواقيت الصلاة، جرب تاني"), 502
    t = p["data"]["timings"]

    # 4) نحفظ البحث ونجيب آخر 5 بحثنا فيهم
    save_search(name, country)
    recent = recent_searches()

    # 5) الرد النهائي
    return jsonify(
        ok=True,
        city=name,
        country=country,
        weather={
            "temp": cur["temperature_2m"],
            "feels": cur["apparent_temperature"],
            "humidity": cur["relative_humidity_2m"],
            "wind": cur["wind_speed_10m"],
            "code": cur["weather_code"],
            "desc": weather_desc(cur["weather_code"]),
        },
        prayers={k: t[k] for k in
                 ["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"]},
        recent=recent,
    )


init_db()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
