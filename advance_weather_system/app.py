import os
print("CURRENT WORKING DIRECTORY:", os.getcwd())

from flask import Flask, render_template, request
import requests
from database import get_db
from setting import API_KEY

app = Flask(__name__)

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

def get_alert(temp, wind, weather):
    if temp > 40:
        return "Extreme Heat"
    elif wind > 60:
        return "Severe Storm"
    elif "rain" in weather.lower():
        return "Flood Risk"
    elif temp > 35:
        return "Heat Warning"
    return "Normal"

@app.route("/", methods=["GET", "POST"])
def index():
    data = None

    if request.method == "POST":
        city = request.form["city"]
        state = request.form["state"]

        params = {
            "q": city,
            "appid": API_KEY,
            "units": "metric"
        }

        r = requests.get(BASE_URL, params=params).json()

        if r["cod"] == 200:
            temp = r["main"]["temp"]
            hum = r["main"]["humidity"]
            wind = r["wind"]["speed"] * 3.6
            weather = r["weather"][0]["description"]

            alert = get_alert(temp, wind, weather)

            data = {
                "city": city,
                "state": state,
                "temp": temp,
                "humidity": hum,
                "wind": round(wind, 2),
                "weather": weather,
                "alert": alert
            }

            db = get_db()
            cur = db.cursor()
            cur.execute(
                """INSERT INTO weather_logs 
                (state, city, temperature, humidity, wind_speed, weather, alert_level)
                VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                (state, city, temp, hum, wind, weather, alert)
            )
            db.commit()
            db.close()

    return render_template("index.html", data=data)

@app.route("/history")
def history():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM weather_logs ORDER BY recorded_at DESC LIMIT 20")
    rows = cur.fetchall()
    db.close()
    return render_template("history.html", rows=rows)

if __name__ == "__main__":
    app.run(debug=True)
