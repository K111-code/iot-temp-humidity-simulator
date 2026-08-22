"""
mqtt_listener.py
-----------------
Subscribes to the MQTT topic the simulator publishes to, and stores every
incoming reading in SQLite. This plays the role of the "cloud ingestion"
layer (what ThingSpeak does for the real hardware project).
"""

import json
import threading

import paho.mqtt.client as mqtt

import db

BROKER_HOST = "localhost"
BROKER_PORT = 1883
MQTT_TOPIC = "iot/glowlogics/dht22"

# In-memory cache of the latest reading so the dashboard can show it instantly
latest_reading = {}
_lock = threading.Lock()


def on_connect(client, userdata, flags, rc, properties=None):
    print(f"[LISTENER] Connected to MQTT broker (rc={rc}). Subscribing to {MQTT_TOPIC}")
    client.subscribe(MQTT_TOPIC, qos=1)


def on_message(client, userdata, msg):
    global latest_reading
    try:
        payload = json.loads(msg.payload.decode())
        db.insert_reading(
            payload["device_id"],
            payload["temperature"],
            payload["humidity"],
            payload["timestamp"],
        )
        with _lock:
            latest_reading = payload
        print(f"[LISTENER] Stored: {payload}")
    except Exception as e:
        print(f"[LISTENER] Failed to process message: {e}")


def start_listener_thread():
    """Starts the MQTT listener on a background thread so Flask can run
    normally in the foreground."""
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, client_id="glowlogics-listener")
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)

    thread = threading.Thread(target=client.loop_forever, daemon=True)
    thread.start()
    return client


def get_latest():
    with _lock:
        return dict(latest_reading)
