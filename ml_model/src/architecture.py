"""
╔═══════════════════════════════════════════════════════════════╗
║     XGBoost CO₂ Emission Prediction — Full Architecture      ║
║     Self-contained reference implementation for FYP           ║
╚═══════════════════════════════════════════════════════════════╝

Architecture:
    RAW SENSOR INPUT → FEATURE ENGINEERING → NORMALIZATION
    → XGBoost GRADIENT BOOSTED TREES → PREDICTED CO₂ (ppm)
"""
import os
import numpy as np
import pandas as pd
import joblib
import xgboost as xgb
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ═════════════════════════════════════════════════════════════════
# STAGE 1: CONFIGURATION
# ═════════════════════════════════════════════════════════════════
CONFIG = {
    # Data
    "data_path": os.path.join(os.path.dirname(__file__), "Manipulated_CO2_Data_Mar9-15.csv"),
    "csv_header_row": 1,
    "target_column": "CO2_Emission",

    # Feature engineering
    "num_lags": 10,                # Past N CO₂ values as features
    "rolling_windows": [5, 10],    # Rolling statistic windows

    # Date-based split
    "train_end_date": "2026-03-13",   # Train: Mar 9–13
    "val_end_date": "2026-03-14",     # Val: Mar 14
                                       # Test: Mar 15 (everything after)

    # XGBoost hyperparameters
    "xgb_params": {
        "n_estimators": 300,
        "max_depth": 3,               # Shallow trees → less overfitting
        "learning_rate": 0.05,         # Slow learning → better generalization
        "subsample": 0.7,             # 70% row sampling per tree
        "colsample_bytree": 0.7,      # 70% feature sampling per tree
        "min_child_weight": 5,         # Min samples per leaf
        "gamma": 0.3,                 # Min split gain
        "reg_alpha": 0.5,             # L1 regularization
        "reg_lambda": 2.0,            # L2 regularization
        "objective": "reg:squarederror",
        "eval_metric": "rmse",
        "random_state": 42,
        "early_stopping_rounds": 50,
    },
}


# ═════════════════════════════════════════════════════════════════
# STAGE 2: DATA LOADING & PARSING
# ═════════════════════════════════════════════════════════════════
def load_data(config):
    """
    Load raw sensor CSV with columns:
        Date | Time | CO2_Emission | Humidity | Temperature
    """
    df = pd.read_csv(config["data_path"], header=config["csv_header_row"])

    # Combine Date + Time → single datetime
    df["datetime"] = pd.to_datetime(df["Date"] + " " + df["Time"])
    df.sort_values("datetime", inplace=True)
    df.reset_index(drop=True, inplace=True)

    # Clean: Humidity "60.00%" → 60.0
    df["Humidity"] = df["Humidity"].astype(str).str.replace("%", "", regex=False).astype(float)
    df["CO2_Emission"] = pd.to_numeric(df["CO2_Emission"], errors="coerce")
    df["Temperature"] = pd.to_numeric(df["Temperature"], errors="coerce")

    return df


# ═════════════════════════════════════════════════════════════════
# STAGE 3: FEATURE ENGINEERING (29 Features)
# ═════════════════════════════════════════════════════════════════
def engineer_features(df, config):
    """
    Transform raw 3 sensor values + timestamp into 29 engineered features:

    ┌──────────────────────────────────────────────────────┐
    │  Category          │ Count │ Features                │
    │────────────────────┼───────┼─────────────────────────│
    │  Time Features     │   5   │ hour, minute,           │
    │                    │       │ time_decimal,            │
    │                    │       │ day_of_week, day_of_month│
    │  Raw Features      │   2   │ Humidity, Temperature   │
    │  CO₂ Lag Features  │  10   │ CO2_lag_1 ... lag_10    │
    │  Hum/Temp Lags     │   4   │ lag_1, lag_5 each       │
    │  Rolling Stats     │   4   │ mean_5, std_5,          │
    │                    │       │ mean_10, std_10          │
    │  Rate of Change    │   4   │ CO2_diff_1, diff_5,     │
    │                    │       │ Temp_diff_1, Hum_diff_1 │
    │────────────────────┼───────┼─────────────────────────│
    │  TOTAL             │  29   │                         │
    └──────────────────────────────────────────────────────┘
    """
    # ── Time features (5) ──
    df["hour"] = df["datetime"].dt.hour
    df["minute"] = df["datetime"].dt.minute
    df["time_decimal"] = df["hour"] + df["minute"] / 60.0
    df["day_of_week"] = df["datetime"].dt.dayofweek
    df["day_of_month"] = df["datetime"].dt.day

    # ── CO₂ lag features (10) ──
    # Each lag_i = CO₂ value from i time-steps ago
    for lag in range(1, config["num_lags"] + 1):
        df[f"CO2_lag_{lag}"] = df["CO2_Emission"].shift(lag)

    # ── Humidity & Temperature lags (4) ──
    for lag in [1, 5]:
        df[f"Humidity_lag_{lag}"] = df["Humidity"].shift(lag)
        df[f"Temperature_lag_{lag}"] = df["Temperature"].shift(lag)

    # ── Rolling statistics (4) ──
    for window in config["rolling_windows"]:
        df[f"CO2_rolling_mean_{window}"] = (
            df["CO2_Emission"].rolling(window=window, min_periods=1).mean()
        )
        df[f"CO2_rolling_std_{window}"] = (
            df["CO2_Emission"].rolling(window=window, min_periods=1).std().fillna(0)
        )

    # ── Rate of change (4) ──
    df["CO2_diff_1"] = df["CO2_Emission"].diff(1)     # 1-step change
    df["CO2_diff_5"] = df["CO2_Emission"].diff(5)     # 5-step change
    df["Temp_diff_1"] = df["Temperature"].diff(1)
    df["Humidity_diff_1"] = df["Humidity"].diff(1)

    # Drop NaN rows created by lags/diffs
    df.dropna(inplace=True)
    df.reset_index(drop=True, inplace=True)

    return df


# ═════════════════════════════════════════════════════════════════
# STAGE 4: NORMALIZATION (MinMax Scaling)
# ═════════════════════════════════════════════════════════════════
def normalize_features(X, fit=True, scaler=None):
    """
    Scale all features to [0, 1] range using MinMaxScaler.
    Prevents features with large ranges from dominating the model.
    """
    if fit:
        scaler = MinMaxScaler()
        X_scaled = scaler.fit_transform(X)
    else:
        X_scaled = scaler.transform(X)
    return X_scaled, scaler


# ═════════════════════════════════════════════════════════════════
# STAGE 5: DATE-BASED TRAIN / VAL / TEST SPLIT
# ═════════════════════════════════════════════════════════════════
def split_by_date(X, y, dates, config):
    """
    Chronological, date-based split (NO random shuffling):

    ┌─────────────┬─────────────┬─────────────┐
    │   TRAIN     │     VAL     │    TEST     │
    │  Mar 9–13   │   Mar 14    │   Mar 15    │
    │  (past)     │  (recent)   │  (future)   │
    └─────────────┴─────────────┴─────────────┘
         ◄──── model learns ────►  ◄─ unseen ─►
    """
    train_end = np.datetime64(config["train_end_date"] + "T23:59:59")
    val_end = np.datetime64(config["val_end_date"] + "T23:59:59")

    train_mask = dates <= train_end
    val_mask = (dates > train_end) & (dates <= val_end)
    test_mask = dates > val_end

    return (
        X[train_mask], y[train_mask],   # Train
        X[val_mask], y[val_mask],       # Validation
        X[test_mask], y[test_mask],     # Test
    )


# ═════════════════════════════════════════════════════════════════
# STAGE 6: XGBOOST MODEL (Gradient Boosted Trees)
# ═════════════════════════════════════════════════════════════════
def build_xgboost_model(config):
    """
    XGBoost architecture:

    Tree₁ ──► Tree₂ ──► Tree₃ ──► ... ──► Tree₃₀₀
     │          │          │                  │
     ▼          ▼          ▼                  ▼
    pred₁   + pred₂   + pred₃   + ...   + pred₃₀₀
     │          │          │                  │
     └──────────┴──────────┴────── Σ ─────────┘
                                   │
                          Final Prediction

    Each tree:
    - Depth 3 (max 8 leaf nodes)
    - Trains on the RESIDUAL ERRORS of all previous trees
    - Uses random 70% of rows and 70% of features

    Regularization:
    - L1 (alpha=0.5): Pushes unimportant feature weights to zero
    - L2 (lambda=2.0): Penalizes large weights
    - gamma=0.3: Minimum loss reduction to make a split
    - min_child_weight=5: Minimum samples per leaf node
    """
    model = xgb.XGBRegressor(**config["xgb_params"])
    return model


# ═════════════════════════════════════════════════════════════════
# STAGE 7: TRAINING WITH EARLY STOPPING
# ═════════════════════════════════════════════════════════════════
def train_model(model, X_train, y_train, X_val, y_val):
    """
    Training process:

    For each round (1 to 300):
        1. Build a new shallow tree on the current residual errors
        2. Add tree's prediction (weighted by learning_rate=0.05)
        3. Compute validation RMSE
        4. If no improvement for 50 rounds → STOP (early stopping)
        5. Save the best model
    """
    model.fit(
        X_train, y_train,
        eval_set=[(X_train, y_train), (X_val, y_val)],
        verbose=50,
    )
    return model


# ═════════════════════════════════════════════════════════════════
# STAGE 8: EVALUATION & OUTPUT
# ═════════════════════════════════════════════════════════════════
def evaluate_model(model, X_test, y_test):
    """
    Predict on unseen future data (March 15) and compute:
    - MAE:  Average absolute error
    - RMSE: Root mean squared error (penalizes large errors)
    - R²:   How much variance is explained (1.0 = perfect)
    - MAPE: Mean absolute percentage error
    """
    preds = model.predict(X_test)

    mae = mean_absolute_error(y_test, preds)
    rmse = np.sqrt(mean_squared_error(y_test, preds))
    r2 = r2_score(y_test, preds)
    mape = np.mean(np.abs((y_test - preds) / np.clip(y_test, 1e-8, None))) * 100

    return preds, {"MAE": mae, "RMSE": rmse, "R²": r2, "MAPE": mape}


# ═════════════════════════════════════════════════════════════════
# FULL PIPELINE: Run everything end-to-end
# ═════════════════════════════════════════════════════════════════
def run_full_pipeline():
    """
    Complete pipeline:

    Raw CSV → Load → Engineer 29 Features → Normalize
            → Split by Date → Train XGBoost → Evaluate
            → Output Predictions + Metrics + Plots
    """
    print("=" * 60)
    print("  XGBoost CO₂ PREDICTION — FULL ARCHITECTURE")
    print("=" * 60)

    # ── Stage 2: Load ──
    df = load_data(CONFIG)
    print(f"\n[STAGE 2] Loaded {len(df)} raw sensor readings")
    print(f"          Range: {df['datetime'].min()} → {df['datetime'].max()}")

    # ── Stage 3: Feature Engineering ──
    df = engineer_features(df, CONFIG)
    drop_cols = ["Date", "Time", "datetime", CONFIG["target_column"]]
    feature_cols = [c for c in df.columns if c not in drop_cols]
    X = df[feature_cols].values.astype(np.float32)
    y = df[CONFIG["target_column"]].values.astype(np.float32)
    dates = df["datetime"].values
    print(f"\n[STAGE 3] Engineered {len(feature_cols)} features from 3 raw inputs")
    print(f"          Features: {feature_cols}")

    # ── Stage 4: Normalize ──
    X_scaled, scaler = normalize_features(X, fit=True)
    print(f"\n[STAGE 4] MinMax normalized all features to [0, 1]")

    # ── Stage 5: Date-based Split ──
    X_train, y_train, X_val, y_val, X_test, y_test = split_by_date(
        X_scaled, y, dates, CONFIG
    )
    print(f"\n[STAGE 5] Date-based split:")
    print(f"          Train (Mar 9–13) : {len(X_train)} samples")
    print(f"          Val   (Mar 14)   : {len(X_val)} samples")
    print(f"          Test  (Mar 15)   : {len(X_test)} samples")

    # ── Stage 6: Build Model ──
    model = build_xgboost_model(CONFIG)
    print(f"\n[STAGE 6] XGBoost model created:")
    print(f"          Trees: {CONFIG['xgb_params']['n_estimators']}")
    print(f"          Max depth: {CONFIG['xgb_params']['max_depth']}")
    print(f"          Learning rate: {CONFIG['xgb_params']['learning_rate']}")

    # ── Stage 7: Train ──
    print(f"\n[STAGE 7] Training...")
    model = train_model(model, X_train, y_train, X_val, y_val)

    # ── Stage 8: Evaluate ──
    preds, metrics = evaluate_model(model, X_test, y_test)
    print(f"\n[STAGE 8] Test Results (March 15 — unseen future):")
    print(f"          MAE  = {metrics['MAE']:.2f} ppm")
    print(f"          RMSE = {metrics['RMSE']:.2f} ppm")
    print(f"          R²   = {metrics['R²']:.4f}")
    print(f"          MAPE = {metrics['MAPE']:.2f}%")

    # ── Save outputs ──
    base_dir = os.path.dirname(CONFIG["data_path"])
    model.save_model(os.path.join(base_dir, "best_model.json"))
    joblib.dump(scaler, os.path.join(base_dir, "scaler.pkl"))

    print(f"\n{'=' * 60}")
    print(f"  PIPELINE COMPLETE")
    print(f"{'=' * 60}")

    return model, scaler, preds, metrics


if __name__ == "__main__":
    run_full_pipeline()
