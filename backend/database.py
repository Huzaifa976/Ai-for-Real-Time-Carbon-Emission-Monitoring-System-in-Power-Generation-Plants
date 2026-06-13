from pymongo import MongoClient
import os
from datetime import datetime
from dotenv import load_dotenv

# Load the .env file
load_dotenv()

# MongoDB Connection String
# Uses MONGO_URI from .env if set; otherwise defaults to localhost
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")

# Connect to MongoDB
try:
    client = MongoClient(MONGO_URI, tlsAllowInvalidCertificates=True)
    # Database ka naam 'fyp_carbon_db'
    db = client["fyp_carbon_db"]
    # Collection name: 'sensor_logs'
    collection = db["sensor_logs"]
    print(f"MongoDB se successfully connect ho gaya! URI: {MONGO_URI}")
except Exception as e:
    print(f" MongoDB connection error: {e}")

def insert_sensor_log(co2, temperature, humidity, prediction):
    """
    Save incoming ESP32 sensor data and the AI prediction to the database.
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
    Fetch previously saved sensor logs from the database.
    """
    try:
        # Return the latest records first
        cursor = collection.find({}, {"_id": 0}).sort("timestamp", -1).limit(limit)
        return list(cursor)
    except Exception as e:
        print(f"Database Fetch Error: {e}")
        return []

def get_total_log_count():
    """
    Return total number of sensor logs stored in the database.
    """
    try:
        return collection.count_documents({})
    except Exception as e:
        print(f"Database Count Error: {e}")
        return 0

def get_alerts(limit=50):
    """
    Fetch records where CO2 or the AI prediction exceeds 400 PPM (danger status).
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
