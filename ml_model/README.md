# XGBoost Carbon Emission Prediction Model

An XGBoost-based model that predicts future CO₂ emission levels from time-series sensor data (temperature, humidity, and CO₂ readings).

## Project Structure

```
FYP Model Training/
├── Updated_CO2_Sensor_Data_2026-03-09.csv   # Input sensor data
├── config.py              # Hyperparameters & settings
├── preprocessing.py       # Data loading, lag features, rolling stats
├── model.py               # XGBoost model wrapper
├── train.py               # Training pipeline with early stopping
├── predict.py             # Inference & prediction visualization
├── requirements.txt       # Python dependencies
├── plots/                 # Generated plots
│   ├── training_curves.png
│   ├── predictions.png
│   ├── prediction_results.png
│   └── feature_importance.png
├── best_model.json        # Saved XGBoost model (after training)
└── scaler.pkl             # Saved MinMaxScaler (after training)
```

## Setup

```bash
pip3 install -r requirements.txt
```

## Usage

### 1. Train the model
```bash
python3 train.py
```

### 2. Run predictions
```bash
python3 predict.py
```

## Feature Engineering

For time-series prediction with XGBoost, temporal patterns are captured via:

| Feature Type | Details |
|-------------|---------|
| **Lag features** | Past 30 CO₂ values, past 1/2/3/5/10 humidity & temp values |
| **Rolling stats** | Mean, std, min, max over windows of 5, 10, 20 |
| **Rate of change** | CO₂ diff(1), diff(5), temp diff(1), humidity diff(1) |
| **Time features** | Hour, minute, decimal time |

## XGBoost Parameters

- `n_estimators`: 1000 (with early stopping at 50 rounds)
- `max_depth`: 6
- `learning_rate`: 0.05
- `subsample`: 0.8
- `reg_alpha/lambda`: 0.1 / 1.0
