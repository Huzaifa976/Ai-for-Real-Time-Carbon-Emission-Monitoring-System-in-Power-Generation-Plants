from pymongo import MongoClient
import os
from datetime import datetime
from dotenv import load_dotenv

# .env file load karein
load_dotenv()

# MongoDB Connection String
# Agar .env mein MONGO_URI diya gaya ho toh usay use karega, warna by default Localhost use karega
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")

# Connect to MongoDB
try:
    client = MongoClient(MONGO_URI, tlsAllowInvalidCertificates=True)
    # Database ka naam 'fyp_carbon_db'
    db = client["fyp_carbon_db"]
    # Table (Collection) ka naam 'sensor_logs'
    collection = db["sensor_logs"]
    print(f"MongoDB se successfully connect ho gaya! URI: {MONGO_URI}")
except Exception as e:
    print(f" MongoDB connection error: {e}")

def insert_sensor_log(co2, temperature, humidity, prediction):
    """
    ESP32 se aane wala data aur AI ki prediction ko database mein save karta hai.
    """
    try:
        log_data = {
            "timestamp": datetime.now(),
            "co2": float(co2),
            "temperature": float(temperature),
            "humidity": float(humidity),
            "predicted_co2": float(prediction) if prediction else None
        }
        collection.insert_one(log_data)
    except Exception as e:
        print(f"Database Insert Error: {e}")

def get_historical_logs(limit=100):
    """
    Pichla save shuda data utha kar lata hai.
    """
    try:
        # Aakhri (latest) records pehle layega
        cursor = collection.find({}, {"_id": 0}).sort("timestamp", -1).limit(limit)
        return list(cursor)
    except Exception as e:
        print(f"Database Fetch Error: {e}")
        return []

def get_alerts(limit=50):
    """
    Wo records lata hai jahan CO2 ya AI Prediction 400 PPM cross kar jaye (Danger Status).
    """
    try:
        query = {
            "$or": [
                {"co2": {"$gte": 500}},
                {"predicted_co2": {"$gte": 500}}
            ]
        }
        cursor = collection.find(query, {"_id": 0}).sort("timestamp", -1).limit(limit)
        return list(cursor)
    except Exception as e:
        print(f"Alerts Fetch Error: {e}")
        return []
