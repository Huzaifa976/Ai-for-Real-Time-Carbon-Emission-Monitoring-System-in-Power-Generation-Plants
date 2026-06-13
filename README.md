# AI-Driven Carbon Footprint Management for Power Plants Using Generative Models


A premium, production-ready AI-driven IoT monitoring system designed to track, forecast, and optimize carbon footprints in industrial power generation environments. The platform integrates physical hardware telemetry (ESP32 IoT Node) with deep learning architectures (XGBoost forecasting, PyTorch VAE anomaly detection, and PyTorch GAN synthetic data generation) and visualizes them on a state-of-the-art React dashboard.

---

## 🏗️ System Architecture

```mermaid
graph TD
    %% Hardware Layer
    ESP[ESP32 IoT Node] -->|JSON POST via Wi-Fi| API[FastAPI Backend]

    %% Backend/Database Layer
    subgraph AI & Data Core
        API -->|Insert Logs| DB[(MongoDB Atlas)]
        API -->|Live Buffer| BUFFER[DATA_BUFFER Deque]
        BUFFER -->|29 Lag/Roll Features| XGB[XGBoost Forecasting Model]
        BUFFER -->|Raw Sensor Readings| VAE[PyTorch VAE Anomaly Guard]
        DB -->|Adversarial Training| GAN[PyTorch GAN Synthetic Generator]
    end

    %% Frontend Layer
    subgraph React Dashboard
        WEB[Vite / React SPA] -->|GET /live-data| API
        WEB -->|GET /suggestions| API
        WEB -->|GET /generate-synthetic| API
    end

    XGB -->|Future Predictions| API
    VAE -->|Reconstruction Loss MSE| API
    GAN -->|Synthetic Dataset CSV| API
```

---

## 🌟 Key Features

### 1. Real-Time Telemetry & Hardware Stream
* Integrates directly with a physical **ESP32 IoT Node** equipped with CO₂, temperature, and humidity sensors.
* Continuously captures air quality parameters over local Wi-Fi and streams them to the central backend.
* Handles transient connection drops gracefully using an in-memory sliding buffer.

### 2. Machine Learning Predictive Pipeline
* Uses a custom-trained **XGBoost Regressor** to forecast future carbon emission concentrations.
* Dynamically extracts **29 temporal and historical features** on the fly (e.g., rolling means, standard deviations, time lags, rate of change) from incoming hardware logs.

### 3. VAE-Based Anomaly Detection Guard (PyTorch)
* Implements a **Variational Autoencoder (VAE)** mapping sensor streams into a 2D latent space.
* Calculates real-time reconstruction error (Mean Squared Error).
* Automatically raises a **high-priority AI Anomaly alert** if the reconstruction loss exceeds `0.1500` or registers extreme sensor outliers (indicative of sensor degradation or environmental hazards).

### 4. GAN-Based Synthetic Data Generator (PyTorch)
* Implements a **Generative Adversarial Network (GAN)** with Generator and Discriminator Multi-Layer Perceptrons.
* Learns underlying sensor trends and generates high-fidelity, realistic synthetic telemetry datasets for data augmentation.
* Features a built-in UI plotting comparison curves (CO₂ vs Temp vs Hum) and exports generated data directly to **CSV** format.

### 5. Smart AI Suggestion Engine
* Evaluates live telemetry values against environmental safety thresholds (e.g., CO₂ PPM, humidity limits).
* Displays dynamic suggestion cards for air quality optimization, ventilation triggers, and carbon footprint reduction.

---

## 🛠️ Technology Stack

* **Frontend:** React 18, Vite, Tailwind CSS, Recharts (visualizations), Lucide Icons
* **Backend:** FastAPI (Python 3.9+), Uvicorn (async server), PyMongo
* **Database:** MongoDB Atlas (Cloud NoSQL Repository)
* **AI/ML:** PyTorch, XGBoost, Scikit-Learn, Pandas, NumPy, Joblib

---

## 🚀 Quick Setup & Run Guide

### Prerequisite
Ensure you have **Python 3.9+**, **Node.js 16+**, and a running **MongoDB** instance (local or Atlas cloud connection).

---

### 1. Database Setup
Create a `.env` file in the `backend/` directory and add your connection string:
```env
MONGO_URI=mongodb+srv://YOUR_USER:YOUR_PASSWORD@cluster.mongodb.net/
```

---

### 2. Backend Installation & Run
1. Navigate to the backend folder:
   ```bash
   cd backend
   ```
2. Activate your virtual environment and install dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Start the FastAPI development server:
   ```bash
   python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```
   *(On startup, the backend automatically initializes and pre-loads the PyTorch models).*

---

### 3. Frontend Installation & Run
1. Navigate to the frontend folder:
   ```bash
   cd ../frontend
   ```
2. Install npm dependencies:
   ```bash
   npm install
   ```
3. Start the Vite React development server:
   ```bash
   npm run dev
   ```
4. Access the web app at `http://localhost:5173`.

---

### 4. Hardware Connection (ESP32)
Ensure your ESP32 IoT Node is configured to make HTTP POST requests to the backend server:
* **Endpoint:** `http://<YOUR_BACKEND_IP>:8000/sensor-data`
* **JSON Payload Schema:**
  ```json
  {
    "co2": 415.2,
    "temperature": 28.5,
    "humidity": 55.0
  }
  ```

---

## 📄 License
This project is developed for Final Year Project (FYP) Model Training and Carbon Monitoring systems. All rights reserved.
