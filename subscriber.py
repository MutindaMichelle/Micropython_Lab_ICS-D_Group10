import sqlite3
import json
from datetime import datetime
import paho.mqtt.client as mqtt

# --- Configuration Constants ---
MQTT_BROKER = "broker.hivemq.com" # Public test broker from your lab manual
MQTT_PORT = 1883
MQTT_TOPIC = "iot/lab/sensor"
DB_FILE = "iot_lab_data.db"

# --- Database Setup ---
def init_database():
    """Creates the SQLite database file and the telemetry table if they don't exist."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sensor_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            temperature REAL NOT NULL,
            humidity REAL NOT NULL
        )
    ''')
    conn.commit()
    conn.close()
    print(f"Database initialized. Data will save to '{DB_FILE}'")

# --- MQTT Callbacks ---
def on_connect(client, userdata, flags, rc, properties=None):
    """Callback triggered upon establishing connection with the MQTT broker."""
    if rc == 0:
        print(f"Connected to Broker! Subscribing to topic: {MQTT_TOPIC}")
        client.subscribe(MQTT_TOPIC)
    else:
        print(f"Connection failed with code {rc}")

def on_message(client, userdata, msg):
    """Callback triggered whenever a new message lands on the subscribed topic."""
    try:
        # Decode bytes payload to string
        payload_str = msg.payload.decode("utf-8")
        print(f"Received Message: {payload_str}")
        
        # Parse JSON payload
        data = json.loads(payload_str)
        temp = data.get("temperature")
        hum = data.get("humidity")
        
        # Get Current Timestamp
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Persist to SQLite Database
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO sensor_readings (timestamp, temperature, humidity) VALUES (?, ?, ?)",
            (current_time, temp, hum)
        )
        conn.commit()
        conn.close()
        print(f"Successfully saved to DB at {current_time} | Temp: {temp}C, Hum: {hum}%")
        
    except Exception as e:
        print(f"Error processing incoming message: {e}")

# --- Main Application Runner ---
if __name__ == "__main__":
    init_database()
    
    # Setup MQTT Client using standard Callback API
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_message = on_message
    
    print(f"Connecting to broker: {MQTT_BROKER}...")
    client.connect(MQTT_BROKER, MQTT_PORT, 60)
    
    try:
        client.loop_forever()
    except KeyboardInterrupt:
        print("\nSubscriber stopped cleanly.")