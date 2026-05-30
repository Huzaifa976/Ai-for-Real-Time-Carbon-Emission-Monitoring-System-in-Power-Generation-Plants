"""
Prediction / Inference module for the XGBoost Carbon Emission Prediction model.

Usage:
    python3 predict.py

Loads the trained model, preprocesses data, and generates predictions on the test set.
"""
import numpy as np
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import config
from preprocessing import load_data, add_features, handle_missing, prepare_features, normalize, split_data
from model import load_model


def predict():
    # ── 1. Load and preprocess data ──
    df = load_data()
    df = add_features(df)
    df = handle_missing(df)
    X, y, feature_cols, dates = prepare_features(df)
    X_scaled, scaler = normalize(X, fit=False)

    # Get the test split
    _, _, _, _, X_test, y_test = split_data(X_scaled, y, dates)

    print(f"\n[INFO] Predicting on {len(X_test)} test samples...")

    # ── 2. Load trained model ──
    model = load_model()

    # ── 3. Generate predictions ──
    preds = model.predict(X_test)

    # ── 4. Display results ──
    print(f"\n{'='*60}")
    print(f"  PREDICTION RESULTS (Test Set)")
    print(f"{'='*60}")
    print(f"{'Index':>6} │ {'Actual (ppm)':>14} │ {'Predicted (ppm)':>16} │ {'Error':>10}")
    print(f"{'─'*6}─┼─{'─'*14}─┼─{'─'*16}─┼─{'─'*10}")

    for i in range(min(20, len(preds))):
        error = preds[i] - y_test[i]
        print(f"{i:6d} │ {y_test[i]:14.1f} │ {preds[i]:16.1f} │ {error:+10.1f}")

    if len(preds) > 20:
        print(f"  ... (showing 20 of {len(preds)} predictions)")

    # ── 5. Summary statistics ──
    errors = preds - y_test
    print(f"\n  Summary:")
    print(f"  Mean Absolute Error : {np.mean(np.abs(errors)):.2f} ppm")
    print(f"  Mean Error (bias)   : {np.mean(errors):+.2f} ppm")
    print(f"  Max Absolute Error  : {np.max(np.abs(errors)):.2f} ppm")
    print(f"  Std of Error        : {np.std(errors):.2f} ppm")

    # ── 6. Save prediction plot ──
    os.makedirs(config.PLOTS_DIR, exist_ok=True)
    plt.figure(figsize=(14, 6))
    plt.plot(y_test, label="Actual CO₂", linewidth=1.5, alpha=0.8, color="#2196F3")
    plt.plot(preds, label="Predicted CO₂", linewidth=1.5, alpha=0.8, color="#FF5722")
    plt.fill_between(range(len(errors)), y_test, preds,
                     alpha=0.15, color="#FF5722", label="Error band")
    plt.xlabel("Test Sample Index")
    plt.ylabel("CO₂ Emission (ppm)")
    plt.title("XGBoost Prediction — Actual vs Predicted CO₂ Emissions")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()

    plot_path = os.path.join(config.PLOTS_DIR, "prediction_results.png")
    plt.savefig(plot_path, dpi=150)
    plt.close()
    print(f"\n[INFO] Prediction plot saved to {plot_path}")

    return preds, y_test


if __name__ == "__main__":
    predict()
