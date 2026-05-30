import requests
import time
import random

API_URL = "http://localhost:8000/sensor-data"

print("ESP32 Simulation Start Ho Gayi Hai...")
print("Har 5 seconds baad data backend ko bheja jaye ga.\n")

# Initial realistic values
co2 = 400.0
temp = 25.0
hum = 45.0

while True:
    # Random walk for realistic fluctuation
    co2 += random.uniform(-2, 2)
    temp += random.uniform(-0.1, 0.1)
    hum += random.uniform(-0.5, 0.5)
    
    payload = {
        "co2": round(co2, 2),
        "temperature": round(temp, 2),
        "humidity": round(hum, 2)
    }
    
    try:
        response = requests.post(API_URL, json=payload)
        print(f"[SENT] {payload} -> [RESPONSE] {response.json()}")
    except requests.exceptions.RequestException as e:
        print(f"[ERROR] Backend se connect nahi ho saka. Kiya backend chal raha hai? ({e})")
        
    time.sleep(5)
