# Simulated IoT Temperature & Humidity Monitor

A **100% software-based IoT project** for M.Tech Embedded Systems & IoT coursework.
It re-creates the classic "ESP8266 + DHT22 + ThingSpeak" IoT pattern (cloud-connected
sensor node with a live dashboard) using **only software** — no microcontroller, no
physical sensor, no breadboard.

- A Python script (`sensor_simulator.py`) plays the role of the IoT device: it
  generates realistic, slowly drifting temperature & humidity values and publishes
  them over **MQTT**, exactly as a real ESP8266 would.
- A second component (`mqtt_listener.py`, run inside the Flask app) plays the role of
  the cloud ingestion layer (ThingSpeak equivalent): it subscribes to the MQTT topic
  and stores every reading in **SQLite**.
- A **Flask web dashboard** (`app.py`) shows the live value and historical readings,
  auto-refreshing every 3 seconds, plus a small JSON REST API.

## Architecture

```
sensor_simulator.py  --MQTT publish-->  MQTT Broker (Mosquitto)
                                              |
                                     mqtt_listener.py (subscriber)
                                              |
                                        SQLite (sensor_data.db)
                                              |
                                     Flask app.py  -->  Web Dashboard (browser)
```

## Technologies Used
- Python 3
- Flask (web dashboard + REST API)
- paho-mqtt (MQTT publish/subscribe)
- SQLite (data storage)
- Mosquitto (local MQTT broker)
- HTML/CSS/JavaScript (dashboard frontend)

## Requirements
- Python 3.9+
- An MQTT broker running on `localhost:1883`. The easiest option is Mosquitto:
  - **Ubuntu/Debian:** `sudo apt install mosquitto mosquitto-clients`
  - **Windows/Mac:** download from https://mosquitto.org/download/
  - Start it with: `mosquitto` (or it may already run as a service after install)
  - Alternative: point `BROKER_HOST` in `sensor_simulator.py` and `mqtt_listener.py`
    to any public test broker (e.g. `test.mosquitto.org`) if you cannot run one
    locally.

## Installation

```bash
git clone <this-repo-url>
cd iot-temp-humidity-simulator
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## How to Run

Open **three terminals** (all inside the project folder, virtual env activated):

**Terminal 1 — start the MQTT broker** (skip if Mosquitto already runs as a service):
```bash
mosquitto
```

**Terminal 2 — start the Flask dashboard** (this also starts the MQTT listener):
```bash
python3 app.py
```
Now open your browser at **http://localhost:5000**

**Terminal 3 — start the simulated sensor device:**
```bash
python3 sensor_simulator.py
```

You'll see the simulator printing new readings every 5 seconds, and the dashboard
will update automatically every 3 seconds with the latest temperature, humidity, and
a history table.

## Project Structure

```
iot-temp-humidity-simulator/
├── app.py                 # Flask dashboard + REST API + starts MQTT listener
├── sensor_simulator.py    # Simulated IoT device (MQTT publisher)
├── mqtt_listener.py       # Simulated cloud ingestion layer (MQTT subscriber)
├── db.py                  # SQLite helper functions
├── templates/
│   └── index.html         # Dashboard frontend
├── requirements.txt
├── .gitignore
└── README.md
```

## REST API Endpoints

| Endpoint         | Method | Description                          |
|-------------------|--------|---------------------------------------|
| `/`                | GET    | Web dashboard                        |
| `/api/latest`      | GET    | Latest sensor reading (JSON)         |
| `/api/history`     | GET    | Last 50 readings (JSON)              |

## Expected Output

- Console (simulator): a new JSON reading printed every 5 seconds, e.g.
  `{'device_id': 'SIM-DHT22-01', 'temperature': 26.85, 'humidity': 55.05, 'timestamp': '...'}`
- Console (Flask app): `[LISTENER] Stored: {...}` for every message received.
- Browser dashboard: live temperature/humidity cards updating automatically, and a
  table of recent readings below.

## Viva Notes

- This project demonstrates the full IoT data pipeline — **sensing → publish/subscribe
  messaging (MQTT) → cloud storage → visualization** — using simulated data instead
  of physical hardware, which is functionally identical to how the real ESP8266/DHT22
  version behaves.
- MQTT was chosen because it is the industry-standard lightweight messaging protocol
  for IoT (used by ThingSpeak, AWS IoT, Azure IoT Hub, etc.).
- The occasional random temperature "spike" in the simulator can be used to
  demonstrate anomaly/threshold-alert behaviour if extended.
