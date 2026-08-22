"""
app.py — Flask web dashboard for the Simulated IoT Temperature & Humidity
Monitor. Displays live readings (via MQTT) and historical data (via SQLite)
in a simple auto-refreshing web page, plus a small JSON REST API.
"""

from flask import Flask, jsonify, render_template

import db
import mqtt_listener

app = Flask(__name__)


@app.route("/")
def dashboard():
    return render_template("index.html")


@app.route("/api/latest")
def api_latest():
    return jsonify(mqtt_listener.get_latest())


@app.route("/api/history")
def api_history():
    return jsonify(db.get_latest(limit=50))


if __name__ == "__main__":
    db.init_db()
    mqtt_listener.start_listener_thread()
    app.run(host="0.0.0.0", port=5000, debug=False)
