"""
Predict on new real-time CSV using the trained XGBoost model.
Handles the different column names in the real-time data CSV.
"""
import os
import numpy as np
import pandas as pd
import joblib
import xgboost as xgb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import config

# ── Paths ──
NEW_CSV = os.path.join(config.BASE_DIR, "Carbon Emission (CO2) Real-Time Data__ - Sheet1.csv")
MODEL_PATH = config.MODEL_SAVE_PATH
SCALER_PATH = config.SCALER_SAVE_PATH
PLOTS_DIR = config.PLOTS_DIR


def predict_new_data():
    # ── 1. Load new CSV ──
    df = pd.read_csv(NEW_CSV, header=1)  # header row 1

    # Map column names to match training data format
    df.rename(columns={
        "CO2 Emission Value": "CO2_Emission",
        "Humidity Value": "Humidity",
        "Temperature Value": "Temperature",
    }, inplace=True)

    # Drop extra empty columns
    df = df[["Date", "Time", "CO2_Emission", "Humidity", "Temperature"]].copy()

    # Parse datetime
    df["datetime"] = pd.to_datetime(df["Date"] + " " + df["Time"])
    df.sort_values("datetime", inplace=True)
    df.reset_index(drop=True, inplace=True)

    # Clean
    df["Humidity"] = df["Humidity"].astype(str).str.replace("%", "", regex=False).astype(float)
    df["CO2_Emission"] = pd.to_numeric(df["CO2_Emission"], errors="coerce")
    df["Temperature"] = pd.to_numeric(df["Temperature"], errors="coerce")

    print(f"[INFO] Loaded {len(df)} rows from new CSV")
    print(f"[INFO] Date range: {df['datetime'].min()} → {df['datetime'].max()}")

    # ── 2. Engineer features (same as training) ──
    df["hour"] = df["datetime"].dt.hour
    df["minute"] = df["datetime"].dt.minute
    df["time_decimal"] = df["hour"] + df["minute"] / 60.0
    df["day_of_week"] = df["datetime"].dt.dayofweek
    df["day_of_month"] = df["datetime"].dt.day

    for lag in range(1, config.NUM_LAGS + 1):
        df[f"CO2_lag_{lag}"] = df["CO2_Emission"].shift(lag)

    for lag in [1, 5]:
        df[f"Humidity_lag_{lag}"] = df["Humidity"].shift(lag)
        df[f"Temperature_lag_{lag}"] = df["Temperature"].shift(lag)

    for window in config.ROLLING_WINDOWS:
        df[f"CO2_rolling_mean_{window}"] = df["CO2_Emission"].rolling(window=window, min_periods=1).mean()
        df[f"CO2_rolling_std_{window}"] = df["CO2_Emission"].rolling(window=window, min_periods=1).std().fillna(0)

    df["CO2_diff_1"] = df["CO2_Emission"].diff(1)
    df["CO2_diff_5"] = df["CO2_Emission"].diff(5)
    df["Temp_diff_1"] = df["Temperature"].diff(1)
    df["Humidity_diff_1"] = df["Humidity"].diff(1)

    # Drop NaN rows
    df.dropna(inplace=True)
    df.reset_index(drop=True, inplace=True)

    # ── 3. Prepare features ──
    drop_cols = ["Date", "Time", "datetime", "CO2_Emission"]
    feature_cols = [c for c in df.columns if c not in drop_cols]
    X = df[feature_cols].values.astype(np.float32)
    y_actual = df["CO2_Emission"].values.astype(np.float32)
    times = df["datetime"].values

    print(f"[INFO] {len(X)} samples after feature engineering")
    print(f"[INFO] {len(feature_cols)} features")

    # ── 4. Normalize using saved scaler ──
    scaler = joblib.load(SCALER_PATH)
    X_scaled = scaler.transform(X)

    # ── 5. Load model & predict ──
    model = xgb.XGBRegressor()
    model.load_model(MODEL_PATH)

    predictions = model.predict(X_scaled)

    # ── 6. Results ──
    errors = predictions - y_actual
    mae = np.mean(np.abs(errors))
    rmse = np.sqrt(np.mean(errors**2))
    mape = np.mean(np.abs(errors / np.clip(y_actual, 1e-8, None))) * 100
    ss_res = np.sum(errors**2)
    ss_tot = np.sum((y_actual - np.mean(y_actual))**2)
    r2 = 1 - ss_res / ss_tot

    print(f"\n{'='*60}")
    print(f"  PREDICTION RESULTS — New Real-Time Data (March 8)")
    print(f"{'='*60}")
    print(f"  MAE  : {mae:.2f} ppm")
    print(f"  RMSE : {rmse:.2f} ppm")
    print(f"  R²   : {r2:.4f}")
    print(f"  MAPE : {mape:.2f}%")

    # Show sample predictions
    print(f"\n{'Index':>6} │ {'Time':>10} │ {'Actual':>10} │ {'Predicted':>10} │ {'Error':>8}")
    print(f"{'─'*6}─┼─{'─'*10}─┼─{'─'*10}─┼─{'─'*10}─┼─{'─'*8}")
    step = max(1, len(predictions) // 20)
    for i in range(0, len(predictions), step):
        t = pd.Timestamp(times[i]).strftime("%H:%M:%S")
        print(f"{i:6d} │ {t:>10} │ {y_actual[i]:10.0f} │ {predictions[i]:10.1f} │ {errors[i]:+8.1f}")

    # ── 7. Plot ──
    os.makedirs(PLOTS_DIR, exist_ok=True)
    fig, axes = plt.subplots(2, 1, figsize=(14, 8))

    # Time series comparison
    axes[0].plot(y_actual, label="Actual CO₂", linewidth=1.2, alpha=0.8, color="#2196F3")
    axes[0].plot(predictions, label="Predicted CO₂", linewidth=1.2, alpha=0.8, color="#FF5722")
    axes[0].fill_between(range(len(errors)), y_actual, predictions, alpha=0.15, color="#FF5722")
    axes[0].set_ylabel("CO₂ (ppm)")
    axes[0].set_title(f"Predictions on New Data (March 8)\nMAE={mae:.2f} ppm | R²={r2:.4f}")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    # Error distribution
    axes[1].hist(errors, bins=40, color="#9C27B0", edgecolor="white", alpha=0.8)
    axes[1].axvline(0, color="red", linestyle="--", linewidth=2)
    axes[1].set_xlabel("Prediction Error (ppm)")
    axes[1].set_ylabel("Count")
    axes[1].set_title(f"Error Distribution — Mean={np.mean(errors):+.1f} ppm, Std={np.std(errors):.1f} ppm")
    axes[1].grid(True, alpha=0.3)

    plt.tight_layout()
    plot_path = os.path.join(PLOTS_DIR, "new_data_predictions.png")
    plt.savefig(plot_path, dpi=150)
    plt.close()
    print(f"\n[INFO] Plot saved to {plot_path}")

    return predictions, y_actual


if __name__ == "__main__":
    predict_new_data()
