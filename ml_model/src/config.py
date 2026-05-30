"""
Configuration file for XGBoost Carbon Emission Prediction Model.
All hyperparameters and settings are centralized here.
"""
import os

# ─── Paths ───────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "../data/processed/Manipulated_CO2_Data_Mar9-15.csv")
MODEL_SAVE_PATH = os.path.join(BASE_DIR, "../models/best_model.json")
SCALER_SAVE_PATH = os.path.join(BASE_DIR, "scaler.pkl")
PLOTS_DIR = os.path.join(BASE_DIR, "plots")

# ─── Data Settings ───────────────────────────────────────────────────────────
CSV_HEADER_ROW = 1  # 0-indexed: skip the title row, use row index 1 as header
TARGET_COLUMN = "CO2_Emission"

# ─── Feature Engineering ─────────────────────────────────────────────────────
NUM_LAGS = 10               # Number of lagged CO2 values (reduced from 30 to prevent overfitting)
ROLLING_WINDOWS = [5, 10]   # Rolling statistic window sizes (reduced)

# ─── Train / Val / Test Split (date-based, chronological) ────────────────────
TRAIN_END_DATE = "2026-03-13"     # Train: March 9 → 13 (inclusive)
VAL_END_DATE = "2026-03-14"       # Val:   March 14
# Test: everything after (March 15)

# ─── XGBoost Hyperparameters ─────────────────────────────────────────────────
XGBOOST_PARAMS = {
    "n_estimators": 300,          # Reduced from 1000 (less capacity → less memorization)
    "max_depth": 3,               # Reduced from 6 (shallower trees → better generalization)
    "learning_rate": 0.05,
    "subsample": 0.7,             # Reduced from 0.8 (more row dropout)
    "colsample_bytree": 0.7,     # Reduced from 0.8 (more feature dropout per tree)
    "min_child_weight": 5,        # Increased from 3 (requires more samples per leaf)
    "gamma": 0.3,                 # Increased from 0.1 (higher min split gain)
    "reg_alpha": 0.5,             # Increased from 0.1 (stronger L1 regularization)
    "reg_lambda": 2.0,            # Increased from 1.0 (stronger L2 regularization)
    "objective": "reg:squarederror",
    "eval_metric": "rmse",
    "random_state": 42,
    "verbosity": 1,
}

EARLY_STOPPING_ROUNDS = 50
RANDOM_SEED = 42
