"""
Data preprocessing module for XGBoost Carbon Emission Prediction.

Handles:
  1. Loading and parsing the CSV
  2. Feature engineering (time features, lag features, rolling statistics)
  3. Handling missing values
  4. Normalization (MinMaxScaler)
  5. Chronological train/val/test split
"""
import numpy as np
import pandas as pd
import joblib
from sklearn.preprocessing import MinMaxScaler

import config


# ─────────────────────────────────────────────────────────────────────────────
# 1. Load & Parse
# ─────────────────────────────────────────────────────────────────────────────
def load_data(filepath: str = config.DATA_PATH) -> pd.DataFrame:
    """Load the CO2 sensor CSV, parse dates, and clean columns."""
    df = pd.read_csv(filepath, header=config.CSV_HEADER_ROW)

    # Combine Date + Time into a single datetime column
    df["datetime"] = pd.to_datetime(df["Date"] + " " + df["Time"])
    df.sort_values("datetime", inplace=True)
    df.reset_index(drop=True, inplace=True)

    # Clean Humidity: remove '%' and convert to float
    df["Humidity"] = df["Humidity"].astype(str).str.replace("%", "", regex=False).astype(float)

    # Ensure numeric types
    df["CO2_Emission"] = pd.to_numeric(df["CO2_Emission"], errors="coerce")
    df["Temperature"] = pd.to_numeric(df["Temperature"], errors="coerce")

    return df


# ─────────────────────────────────────────────────────────────────────────────
# 2. Feature Engineering
# ─────────────────────────────────────────────────────────────────────────────
def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create features suitable for XGBoost:
      - Time features (hour, minute)
      - Lag features (past N CO2 values as separate columns)
      - Rolling statistics (mean, std, min, max over multiple windows)
      - Rate of change features
    """
    # ── Time features ──
    df["hour"] = df["datetime"].dt.hour
    df["minute"] = df["datetime"].dt.minute
    df["time_decimal"] = df["hour"] + df["minute"] / 60.0  # continuous time
    df["day_of_week"] = df["datetime"].dt.dayofweek       # 0=Mon, 6=Sun
    df["day_of_month"] = df["datetime"].dt.day

    # ── Lag features ──
    for lag in range(1, config.NUM_LAGS + 1):
        df[f"CO2_lag_{lag}"] = df["CO2_Emission"].shift(lag)

    # Lag features for Humidity and Temperature (only key lags to avoid bloat)
    for lag in [1, 5]:
        df[f"Humidity_lag_{lag}"] = df["Humidity"].shift(lag)
        df[f"Temperature_lag_{lag}"] = df["Temperature"].shift(lag)

    # ── Rolling statistics ──
    for window in config.ROLLING_WINDOWS:
        df[f"CO2_rolling_mean_{window}"] = df["CO2_Emission"].rolling(window=window, min_periods=1).mean()
        df[f"CO2_rolling_std_{window}"] = df["CO2_Emission"].rolling(window=window, min_periods=1).std().fillna(0)

    # ── Rate of change ──
    df["CO2_diff_1"] = df["CO2_Emission"].diff(1)
    df["CO2_diff_5"] = df["CO2_Emission"].diff(5)
    df["Temp_diff_1"] = df["Temperature"].diff(1)
    df["Humidity_diff_1"] = df["Humidity"].diff(1)

    return df


# ─────────────────────────────────────────────────────────────────────────────
# 3. Handle Missing Values
# ─────────────────────────────────────────────────────────────────────────────
def handle_missing(df: pd.DataFrame) -> pd.DataFrame:
    """Drop rows with NaN created by lag/diff operations, then fill any remaining."""
    df.dropna(inplace=True)
    df.reset_index(drop=True, inplace=True)
    return df


# ─────────────────────────────────────────────────────────────────────────────
# 4. Prepare Features and Target
# ─────────────────────────────────────────────────────────────────────────────
def prepare_features(df: pd.DataFrame):
    """
    Separate feature columns from target.
    Keep datetime for date-based splitting, drop it from features.
    """
    drop_cols = ["Date", "Time", "datetime", config.TARGET_COLUMN]
    feature_cols = [c for c in df.columns if c not in drop_cols]

    X = df[feature_cols].values.astype(np.float32)
    y = df[config.TARGET_COLUMN].values.astype(np.float32)
    dates = df["datetime"].values  # keep for date-based split

    return X, y, feature_cols, dates


# ─────────────────────────────────────────────────────────────────────────────
# 5. Normalization
# ─────────────────────────────────────────────────────────────────────────────
def normalize(X: np.ndarray, fit: bool = True):
    """Apply MinMaxScaler to features."""
    if fit:
        scaler = MinMaxScaler()
        X_scaled = scaler.fit_transform(X)
        joblib.dump(scaler, config.SCALER_SAVE_PATH)
        print(f"[INFO] Scaler saved to {config.SCALER_SAVE_PATH}")
    else:
        scaler = joblib.load(config.SCALER_SAVE_PATH)
        X_scaled = scaler.transform(X)

    return X_scaled, scaler


# ─────────────────────────────────────────────────────────────────────────────
# 6. Train / Val / Test Split (DATE-BASED, chronological)
# ─────────────────────────────────────────────────────────────────────────────
def split_data(X: np.ndarray, y: np.ndarray, dates: np.ndarray):
    """
    Date-based split:
      Train → March 9–13
      Val   → March 14
      Test  → March 15
    """
    train_end = np.datetime64(config.TRAIN_END_DATE + "T23:59:59")
    val_end = np.datetime64(config.VAL_END_DATE + "T23:59:59")

    train_mask = dates <= train_end
    val_mask = (dates > train_end) & (dates <= val_end)
    test_mask = dates > val_end

    X_train, y_train = X[train_mask], y[train_mask]
    X_val, y_val = X[val_mask], y[val_mask]
    X_test, y_test = X[test_mask], y[test_mask]

    print(f"[INFO] Date-based split:")
    print(f"       Train (Mar 9–13) : {len(X_train)} samples")
    print(f"       Val   (Mar 14)   : {len(X_val)} samples")
    print(f"       Test  (Mar 15)   : {len(X_test)} samples")

    return X_train, y_train, X_val, y_val, X_test, y_test


# ─────────────────────────────────────────────────────────────────────────────
# Full Pipeline
# ─────────────────────────────────────────────────────────────────────────────
def run_preprocessing_pipeline():
    """Execute the complete preprocessing pipeline."""
    print("=" * 60)
    print("  DATA PREPROCESSING PIPELINE")
    print("=" * 60)

    # Step 1: Load
    df = load_data()
    print(f"[INFO] Loaded {len(df)} rows from CSV")
    print(f"[INFO] Date range: {df['datetime'].min()} → {df['datetime'].max()}")

    # Step 2: Feature engineering
    df = add_features(df)

    # Step 3: Handle missing values (drop NaN from lags)
    df = handle_missing(df)
    print(f"[INFO] Rows after feature engineering & NaN removal: {len(df)}")

    # Step 4: Separate features and target (keep dates for splitting)
    X, y, feature_cols, dates = prepare_features(df)
    print(f"[INFO] Features: {len(feature_cols)} columns")

    # Step 5: Normalize features (fit scaler on ALL data before split)
    X_scaled, scaler = normalize(X, fit=True)

    # Step 6: Date-based split
    X_train, y_train, X_val, y_val, X_test, y_test = split_data(X_scaled, y, dates)

    print("=" * 60)

    return X_train, y_train, X_val, y_val, X_test, y_test, feature_cols, scaler


if __name__ == "__main__":
    run_preprocessing_pipeline()
