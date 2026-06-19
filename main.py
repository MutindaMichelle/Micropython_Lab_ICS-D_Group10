import machine
import dht
import time
import network
import ujson
from umqtt.simple import MQTTClient

# 
WIFI_SSID = "PIXELATED_PAL"         
WIFI_PASSWORD = "joan owns this wifi!" 

# --- Lab Configuration ---
MQTT_BROKER = "broker.hivemq.com"     # Public broker requested by lab manual [cite: 21]
MQTT_PORT = 1883
MQTT_TOPIC = b"iot/lab/sensor"        # Topic name must be in bytes format 
CLIENT_ID = "ESP532_TTGO_Sensor_Node"
DHT_PIN = 4                     # Digital Pin connected to DHT22 data line

# Initialize DHT22 Sensor [cite: 4, 10]
sensor = dht.DHT11(machine.Pin(DHT_PIN))

def connect_wifi():
    """Connects the ESP32 to Wi-Fi with an explicit radio hardware reset."""
    wlan = network.WLAN(network.STA_IF)
    
    # --- FORCE RESET WIFI HARDWARE RADIO ---
    print("Resetting Wi-Fi radio state...")
    if wlan.isconnected():
        wlan.disconnect()
    wlan.active(False)
    time.sleep(1.5)  # Crucial: Gives the physical modem time to shut down
    
    wlan.active(True) # Turn it back on cleanly
    # ---------------------------------------
    
    if not wlan.isconnected():
        print("Connecting to Wi-Fi...")
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)
        
        timeout = 15  # Extended timeout
        while not wlan.isconnected() and timeout > 0:
            time.sleep(1)
            print(".", end="") # Visual indicator while connecting
            timeout -= 1
            
    if wlan.isconnected():
        print("\nWi-Fi Connected! IP Info:", wlan.ifconfig())
    else:
        print("\nWi-Fi Connection Failed. Check credentials or signal.")

def connect_mqtt():
    """Initializes and connects the MQTT client."""
    client = MQTTClient(CLIENT_ID, MQTT_BROKER, port=MQTT_PORT)
    print("Connecting to MQTT Broker...")
    client.connect()
    print("Connected successfully!")
    return client

# --- Main Runtime Loop ---
connect_wifi()
try:
    client = connect_mqtt()
except Exception as e:
    print("MQTT connection failed:", e)
    client = None

while True:
    try:
        # 1. State Pre-Check Diagnostic
        print(f"\n[DEBUG] Attempting read on Pin {DHT_PIN}...")
        
        # Trigger sensor reading [cite: 15]
        sensor.measure()
        
        # Format the exact JSON structure required [cite: 15, 27]
        payload = {
            "temperature": sensor.temperature(), 
            "humidity": sensor.humidity()
        }
        json_payload = ujson.dumps(payload)
        print(f"REPL Output: {json_payload}") # Your Deliverable 3 printout [cite: 29]
        
        # Publish to MQTT topic [cite: 4, 15, 27]
        if client:
            client.publish(MQTT_TOPIC, json_payload.encode())
            print("[DEBUG] MQTT Publish Successful!")
            
    except OSError as e:
        print("\n CRITICAL HARDWARE DIAGNOSTIC REPORT ---")
        print(f"Error Type: {type(e).__name__}")
        print(f"Error Message/String: {e}")
        
        # Extract the underlying system error number
        if hasattr(e, 'errno'):
            print(f"System Error Number (errno): {e.errno}")
            if e.errno == 116:
                print("Diagnostic: ETIMEDOUT (The ESP32 sent a start pulse, but received 0 response bits).")
            elif e.errno == 19:
                print("Diagnostic: ENODEV (The specified GPIO pin mapping does not exist on this chip variant).")
        
        print("\n[Hardware Trap Verification Tasks]:")
        print(f" 1. Is your resistor bridging the DHT22 VCC row to the DATA row (Pin 14's row)?")
        print(f" 2. Are you plugged into the physical pin labeled '14' or 'G14'?")
        print("-----------------------------------------------\n")
        
    except Exception as e:
        print(f"\n[ERROR] Unexpected script crash: {type(e).__name__}: {e}")
        
    time.sleep(5) # Wait 5 seconds before sampling data again