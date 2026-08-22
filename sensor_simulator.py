"""
sensor_simulator.py
--------------------
Simulates an IoT Temperature & Humidity sensor node (software equivalent of a
DHT22 + ESP8266 device). Generates realistic, slowly-varying temperature and
humidity readings and publishes them as JSON over MQTT, exactly like a real
device would push data to a broker such as ThingSpeak / Mosquitto.

No hardware required — this file IS the "device".
"""

import json
import random
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

BROKER_HOST = "localhost"
BROKER_PORT = 1883
MQTT_TOPIC = "iot/glowlogics/dht22"
DEVICE_ID = "SIM-DHT22-01"
PUBLISH_INTERVAL_SEC = 5

# Starting baseline values — the simulator "drifts" around these to look real
temperature = 26.5   # deg C
humidity = 55.0       # %


def simulate_step():
    """Advance temperature/humidity by a small random walk, like a real room."""
    global temperature, humidity

    temperature += random.uniform(-0.4, 0.4)
    humidity += random.uniform(-1.0, 1.0)

    # Keep values in a believable indoor range
    temperature = max(18.0, min(38.0, temperature))
    humidity = max(20.0, min(90.0, humidity))

    # Occasionally simulate a sensor spike/anomaly, useful for viva demo
    if random.random() < 0.03:
        temperature += random.uniform(3, 6)

    return round(temperature, 2), round(humidity, 2)


def build_payload():
    temp, hum = simulate_step()
    return {
        "device_id": DEVICE_ID,
        "temperature": temp,
        "humidity": hum,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def main():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, client_id=DEVICE_ID)
    client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)
    client.loop_start()

    print(f"[SIMULATOR] Publishing simulated DHT22 data to '{MQTT_TOPIC}' "
          f"every {PUBLISH_INTERVAL_SEC}s. Press Ctrl+C to stop.")

    try:
        while True:
            payload = build_payload()
            client.publish(MQTT_TOPIC, json.dumps(payload), qos=1)
            print(f"[SIMULATOR] Sent: {payload}")
            time.sleep(PUBLISH_INTERVAL_SEC)
    except KeyboardInterrupt:
        print("\n[SIMULATOR] Stopped by user.")
    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
