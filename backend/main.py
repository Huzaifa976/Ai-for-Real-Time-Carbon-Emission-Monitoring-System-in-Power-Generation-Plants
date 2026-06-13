from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from collections import deque
from datetime import datetime
import xgboost as xgb
import joblib
import numpy as np
import pandas as pd
import os

# Import database functions
from database import insert_sensor_log, get_historical_logs, get_alerts, get_total_log_count

# VAE and GAN functions
from vae_anomaly import compute_anomaly_score, load_vae_model
from gan_generator import generate_synthetic_data, load_gan

# Initialize the application
app = FastAPI(title="AI Carbon Emission API")

# CORS setup so the React frontend and ESP32 can connect without issues
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Set model and scaler paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "../ml_model/models/best_model.json")
SCALER_PATH = os.path.join(BASE_DIR, "../ml_model/src/scaler.pkl")

model = None
scaler = None

# Hardware data history buffer — stores the last 20 readings for lag and moving-average features
DATA_BUFFER = deque(maxlen=20)
LATEST_PREDICTION = None

@app.on_event("startup")
def load_ml_assets():
    global model, scaler
    try:
        model = xgb.XGBRegressor()
        model.load_model(MODEL_PATH)
        print("Model loaded successfully.")
        
        scaler = joblib.load(SCALER_PATH)
        print("Scaler loaded successfully.")
        
        # Load PyTorch models at startup to avoid runtime thread issues
        load_vae_model()
        load_gan()
        print("PyTorch models (VAE & GAN) initialized successfully.")
    except Exception as e:
        print(f"Error loading assets: {e}")

# Raw sensor payload structure from the ESP32
class SensorData(BaseModel):
    co2: float
    temperature: float
    humidity: float

# Build 29 model features from raw readings and buffered history
def engineer_features(buffer):
    # Each buffer entry is a dict: {"co2": 400, "temp": 22.5, "hum": 45.0, "time": datetime}
    df = pd.DataFrame(list(buffer))
    
    current_idx = len(df) - 1
    current_time = df.loc[current_idx, "time"]
    
    hour = current_time.hour
    minute = current_time.minute
    time_decimal = hour + minute / 60.0
    day_of_week = current_time.weekday()
    day_of_month = current_time.day
    
    humidity = df.loc[current_idx, "hum"]
    temperature = df.loc[current_idx, "temp"]
    
    co2_lags = [df.loc[current_idx - i, "co2"] for i in range(1, 11)]
    hum_lag_1 = df.loc[current_idx - 1, "hum"]
    hum_lag_5 = df.loc[current_idx - 5, "hum"]
    temp_lag_1 = df.loc[current_idx - 1, "temp"]
    temp_lag_5 = df.loc[current_idx - 5, "temp"]
    
    co2_roll_mean_5 = df["co2"].iloc[current_idx-4:current_idx+1].mean()
    co2_roll_std_5 = df["co2"].iloc[current_idx-4:current_idx+1].std()
    co2_roll_mean_10 = df["co2"].iloc[current_idx-9:current_idx+1].mean()
    co2_roll_std_10 = df["co2"].iloc[current_idx-9:current_idx+1].std()
    
    if pd.isna(co2_roll_std_5): co2_roll_std_5 = 0
    if pd.isna(co2_roll_std_10): co2_roll_std_10 = 0
    
    co2_diff_1 = df.loc[current_idx, "co2"] - df.loc[current_idx - 1, "co2"]
    co2_diff_5 = df.loc[current_idx, "co2"] - df.loc[current_idx - 5, "co2"]
    temp_diff_1 = df.loc[current_idx, "temp"] - df.loc[current_idx - 1, "temp"]
    hum_diff_1 = df.loc[current_idx, "hum"] - df.loc[current_idx - 1, "hum"]
    
    features = [
        hour, minute, time_decimal, day_of_week, day_of_month,
        humidity, temperature
    ] + co2_lags + [
        hum_lag_1, hum_lag_5, temp_lag_1, temp_lag_5,
        co2_roll_mean_5, co2_roll_std_5, co2_roll_mean_10, co2_roll_std_10,
        co2_diff_1, co2_diff_5, temp_diff_1, hum_diff_1
    ]
    return features


@app.get("/")
def read_root():
    return {"status": "success", "message": "Backend server perfectly chal raha hai!"}

# [RESTORED] Endpoint for the standalone Predictions page
class ManualPredictionRequest(BaseModel):
    features: list[float]

@app.post("/predict")
def predict_emission(request: ManualPredictionRequest):
    if len(request.features) != 29:
        raise HTTPException(status_code=400, detail="Features ki tadaad 29 honi chahiye.")
    try:
        input_data = np.array(request.features).reshape(1, -1)
        scaled_data = scaler.transform(input_data)
        prediction = model.predict(scaled_data)
        return {
            "status": "success",
            "predicted_co2": float(prediction[0])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


# [NEW] Endpoint to get a manual prediction using the LIVE hardware data
@app.get("/predict-live")
def predict_live_emission():
    if len(DATA_BUFFER) <= 10:
        raise HTTPException(status_code=400, detail="Hardware data abhi poora nahi aya. Kam az kam 10-15 seconds intezar karein.")
    
    try:
        features = engineer_features(DATA_BUFFER)
        input_data = np.array(features).reshape(1, -1)
        scaled_data = scaler.transform(input_data)
        prediction = model.predict(scaled_data)
        
        return {
            "status": "success",
            "predicted_co2": float(prediction[0]),
            "features": features
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Live Prediction error: {str(e)}")


# [NEW] Endpoint for incoming ESP32 sensor data
@app.post("/sensor-data")
def receive_sensor_data(data: SensorData):
    global LATEST_PREDICTION
    
    current_time = datetime.now()
    DATA_BUFFER.append({
        "co2": data.co2,
        "temp": data.temperature,
        "hum": data.humidity,
        "time": current_time,
        "time_str": current_time.strftime("%H:%M:%S")
    })
    
    # AI Prediction
    if len(DATA_BUFFER) > 10:
        try:
            features = engineer_features(DATA_BUFFER)
            input_data = np.array(features).reshape(1, -1)
            scaled_data = scaler.transform(input_data)
            prediction = model.predict(scaled_data)
            LATEST_PREDICTION = float(prediction[0])
        except Exception as e:
            print(f"Prediction Error: {e}")
            
    # Always persist readings to MongoDB
    insert_sensor_log(data.co2, data.temperature, data.humidity, LATEST_PREDICTION)
            
    return {"status": "success", "message": "Data received & saved to DB"}


def _parse_log_timestamp(timestamp):
    if isinstance(timestamp, datetime):
        return timestamp
    if isinstance(timestamp, str):
        try:
            return datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        except ValueError:
            return None
    return None


# [NEW] Endpoint for the frontend dashboard
@app.get("/live-data")
def get_live_data():
    data_list = []
    is_active = False
    latest_prediction = LATEST_PREDICTION

    if len(DATA_BUFFER) > 0:
        last_reading_time = DATA_BUFFER[-1]["time"]
        time_diff = (datetime.now() - last_reading_time).total_seconds()
        if time_diff <= 15:
            is_active = True

        for item in DATA_BUFFER:
            data_list.append({
                "co2": item["co2"],
                "temperature": item["temp"],
                "humidity": item["hum"],
                "time": item["time_str"]
            })
    else:
        # Fall back to MongoDB when ESP32 is not streaming (e.g. after server restart)
        logs = get_historical_logs(20)
        if logs:
            latest_log = logs[0]
            latest_prediction = latest_log.get("predicted_co2")

            log_time = _parse_log_timestamp(latest_log.get("timestamp"))
            if log_time and (datetime.now() - log_time).total_seconds() <= 30:
                is_active = True

            for item in reversed(logs):
                ts = _parse_log_timestamp(item.get("timestamp"))
                data_list.append({
                    "co2": item["co2"],
                    "temperature": item["temperature"],
                    "humidity": item["humidity"],
                    "time": ts.strftime("%H:%M:%S") if ts else ""
                })

    return {
        "status": "success",
        "history": data_list,
        "latest_prediction": latest_prediction,
        "is_active": is_active
    }

# [NEW] Endpoint for the frontend reports page
@app.get("/history")
def get_history(limit: int = 100):
    """
    Fetch historical sensor logs from the database for the reports page.
    """
    logs = get_historical_logs(limit)
    return {
        "status": "success",
        "count": len(logs),
        "total": get_total_log_count(),
        "data": logs
    }

# [NEW] Endpoint for the frontend alerts page
@app.get("/alerts")
def fetch_alerts(limit: int = 50):
    """
    Fetch logs where CO2 or the predicted CO2 exceeded 400 PPM (danger threshold).
    """
    alerts = get_alerts(limit)
    return {
        "status": "success",
        "count": len(alerts),
        "data": alerts
    }


# [NEW] Endpoint for the frontend suggestions page
@app.get("/suggestions")
async def get_suggestions():
    # Fetch the latest log directly from the live MongoDB database
    logs = get_historical_logs(1)
    
    if not logs:
        return {
            "status": "success",
            "is_active": False,
            "metrics": {
                "co2": 0.0,
                "temperature": 0.0,
                "humidity": 0.0,
                "predicted_co2": None
            },
            "analysis": {
                "trend": "Stable",
                "trend_desc": "No data available in database.",
                "risk_level": "Low",
                "risk_desc": "No data available."
            },
            "suggestions": []
        }

    latest_log = logs[0]
    co2 = latest_log.get("co2", 0.0)
    temperature = latest_log.get("temperature", 0.0)
    humidity = latest_log.get("humidity", 0.0)
    predicted_co2 = latest_log.get("predicted_co2")
    
    # Calculate live activity based on latest database entry timestamp
    is_active = False
    log_time = latest_log.get("timestamp")
    
    if log_time:
        if isinstance(log_time, str):
            try:
                log_time = datetime.fromisoformat(log_time.replace("Z", "+00:00"))
            except ValueError:
                pass
        
        if isinstance(log_time, datetime):
            time_diff = (datetime.now() - log_time).total_seconds()
            if time_diff <= 30: # If data was received in the last 30 seconds, it's live
                is_active = True

    # Compare current CO2 with prediction to determine trend
    trend = "Stable"
    trend_desc = "CO₂ levels are expected to remain steady."
    
    if predicted_co2 is not None and co2 > 0:
        diff_pct = ((predicted_co2 - co2) / co2) * 100
        if diff_pct >= 5:
            trend = "Rising"
            trend_desc = f"AI model predicts CO₂ will rise by {diff_pct:.1f}% in the next few minutes. Immediate precautions advised."
        elif diff_pct <= -5:
            trend = "Falling"
            trend_desc = f"AI model predicts CO₂ will drop by {abs(diff_pct):.1f}% soon. Current controls are working."
        else:
            trend = "Stable"
            trend_desc = "AI model predicts stable CO₂ levels with less than 5% fluctuation."

    # Determine risk level based on current CO2 (aligned with project's 400 PPM danger threshold)
    risk_level = "Low"
    risk_desc = "Air quality is within normal parameters."
    if co2 >= 450:
        risk_level = "High"
        risk_desc = f"CO₂ levels are critical ({co2:.1f} ppm). Urgent ventilation or emission reduction is required."
    elif co2 >= 400:
        risk_level = "Medium"
        risk_desc = f"CO₂ levels are elevated ({co2:.1f} ppm). Consider increasing fresh airflow."

    # Calculate anomaly score using PyTorch VAE
    try:
        anomaly_res = compute_anomaly_score(co2, temperature, humidity)
        anomaly_score = anomaly_res["anomaly_score"]
        is_anomaly = anomaly_res["is_anomaly"]
    except Exception as e:
        print(f"VAE Anomaly Detection Error: {e}")
        anomaly_score = 0.0
        is_anomaly = False

    suggestions_list = []

    # 0. VAE Anomaly Alert (High Priority)
    if is_anomaly:
        suggestions_list.append({
            "category": "AI Anomaly Alert",
            "icon": "AlertTriangle",
            "priority": "High",
            "title": "Anomaly Detected by VAE",
            "desc": f"Our Variational Autoencoder detected an anomalous data pattern (Score: {anomaly_score:.3f}). Check for sensor calibration errors or potential fire/leak hazard."
        })

    # 1. Ventilation & Airflow Suggestions
    if co2 >= 450:
        suggestions_list.append({
            "category": "Wind",
            "icon": "Wind",
            "priority": "High",
            "title": "Maximize Fresh Air Intake",
            "desc": f"Critical carbon levels detected ({co2:.1f} ppm). Open all windows and doors immediately. Switch HVAC to 100% outdoor bypass and exhaust fans to maximum."
        })
    elif co2 >= 400:
        suggestions_list.append({
            "category": "Wind",
            "icon": "Wind",
            "priority": "Medium",
            "title": "Increase Air Circulation",
            "desc": f"Carbon emissions are elevated ({co2:.1f} ppm). Open windows slightly for cross-ventilation and keep indoor fans active."
        })
    else:
        suggestions_list.append({
            "category": "Wind",
            "icon": "Wind",
            "priority": "Low",
            "title": "Maintain Ventilation",
            "desc": "Current fresh air supply is sufficient. Keep standard ventilation systems active to maintain this baseline."
        })

    # 2. Climate & Thermal Suggestions (Temp & Humidity interaction)
    if temperature > 28:
        if co2 >= 400:
            suggestions_list.append({
                "category": "Climate Control",
                "icon": "Thermometer",
                "priority": "Medium",
                "title": "Optimize Cooling Load",
                "desc": f"Warm temperature ({temperature:.1f}°C) paired with elevated CO₂ ({co2:.1f} ppm) increases fatigue. Cool room to 23-25°C."
            })
        else:
            suggestions_list.append({
                "category": "Climate Control",
                "icon": "Thermometer",
                "priority": "Low",
                "title": "Adjust Room Temp",
                "desc": f"Room temperature is warm ({temperature:.1f}°C). Consider enabling fan-only mode or cooling to improve physical comfort."
            })
    elif temperature < 18:
        suggestions_list.append({
            "category": "Climate Control",
            "icon": "Thermometer",
            "priority": "Low",
            "title": "Monitor Heating Source",
            "desc": "If using combustion-based heaters (gas or wood), ensure they are properly vented. These are heavy CO₂ emitters."
        })

    # Humidity checks
    if humidity >= 60:
        suggestions_list.append({
            "category": "Humidity",
            "icon": "CloudRain",
            "priority": "Medium",
            "title": "Enable Dehumidification",
            "desc": "High humidity traps indoor pollutants. Activate dehumidifiers or AC dry mode to reduce moisture levels and prevent stale air buildup."
        })

    # 3. AI Predictive & Proactive Suggestions
    if trend == "Rising":
        suggestions_list.append({
            "category": "AI Prediction Alert",
            "icon": "TrendingUp",
            "priority": "High",
            "title": "Proactive Venting Required",
            "desc": f"Our XGBoost AI model forecasts a rise in CO₂ (predicted: {predicted_co2:.1f} ppm). Pre-cool the room or pre-ventilate to prevent a carbon spike."
        })
        suggestions_list.append({
            "category": "Emission Source Check",
            "icon": "Zap",
            "priority": "Medium",
            "title": "Audit Emission Sources",
            "desc": "A rising trend indicates active emission buildup. Check for high-occupancy clusters, gas stoves, heaters, or heavy power-consuming machinery."
        })
    elif trend == "Falling" and co2 >= 400:
        suggestions_list.append({
            "category": "AI Prediction Alert",
            "icon": "TrendingDown",
            "priority": "Low",
            "title": "Monitoring Decline",
            "desc": "AI predicts emissions are heading down. No new actions needed; let the current ventilation cycle complete."
        })
    elif predicted_co2 is not None and predicted_co2 >= 450:
        suggestions_list.append({
            "category": "AI Prediction Alert",
            "icon": "TrendingUp",
            "priority": "High",
            "title": "Severe Spike Projected",
            "desc": f"The ML model predicts that CO₂ will reach {predicted_co2:.1f} ppm shortly. Schedule high-emission operations or heavy occupancy meetings to be held later."
        })

    # 4. Long-term Carbon control
    suggestions_list.append({
        "category": "Carbon Reduction",
        "icon": "Leaf",
        "priority": "Low",
        "title": "Introduce CO₂ Absorbers",
        "desc": "Consider adding indoor plants (like Snake Plant, Spider Plant, or Peace Lily) which naturally absorb CO₂ and release oxygen over time."
    })

    return {
        "status": "success",
        "is_active": is_active,
        "metrics": {
            "co2": co2,
            "temperature": temperature,
            "humidity": humidity,
            "predicted_co2": predicted_co2
        },
        "analysis": {
            "trend": trend,
            "trend_desc": trend_desc,
            "risk_level": risk_level,
            "risk_desc": risk_desc,
            "anomaly_score": anomaly_score,
            "is_anomaly": is_anomaly
        },
        "suggestions": suggestions_list
    }


@app.get("/generate-synthetic")
async def generate_synthetic(samples: int = 100):
    """
    FastAPI endpoint that triggers the trained GAN to generate synthetic sensor readings.
    """
    try:
        data = generate_synthetic_data(samples)
        return {
            "status": "success",
            "count": len(data),
            "data": data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"GAN Synthesis Error: {str(e)}")


