"""
Training pipeline for the XGBoost Carbon Emission Prediction model.

Steps:
  1. Run preprocessing pipeline
  2. Perform Time Series Cross-Validation to evaluate robustness
  3. Train final XGBoost model using average optimal iterations
  4. Evaluate on test set (MAE, RMSE, R², MAPE)
  5. Feature importance analysis
  6. Generate and save plots
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import TimeSeriesSplit

import config
from preprocessing import run_preprocessing_pipeline
from model import create_model, save_model, print_model_summary


def evaluate(y_true, y_pred):
    """Compute regression metrics."""
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    r2 = r2_score(y_true, y_pred)
    mape = np.mean(np.abs((y_true - y_pred) / np.clip(y_true, 1e-8, None))) * 100
    return mae, rmse, r2, mape


def save_training_curves(results, save_dir):
    """Plot training and validation RMSE curves."""
    plt.figure(figsize=(10, 5))
    plt.plot(results["validation_0"]["rmse"], label="Train RMSE", linewidth=2)
    if "validation_1" in results:
        plt.plot(results["validation_1"]["rmse"], label="Test/Val RMSE", linewidth=2)
    plt.xlabel("Boosting Round")
    plt.ylabel("RMSE")
    plt.title("XGBoost Training Curves")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    path = os.path.join(save_dir, "training_curves.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[INFO] Training curves saved to {path}")


def save_feature_importance(model, feature_cols, save_dir, top_n=25):
    """Plot top N most important features."""
    importances = model.feature_importances_
    indices = np.argsort(importances)[::-1][:top_n]

    plt.figure(figsize=(12, 8))
    plt.barh(range(len(indices)), importances[indices[::-1]], color="#4CAF50", edgecolor="#388E3C")
    plt.yticks(range(len(indices)), [feature_cols[i] for i in indices[::-1]], fontsize=9)
    plt.xlabel("Feature Importance (Gain)")
    plt.title(f"Top {top_n} Feature Importances")
    plt.tight_layout()
    path = os.path.join(save_dir, "feature_importance.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[INFO] Feature importance plot saved to {path}")


def save_predictions_plot(y_true, y_pred, mae, rmse, r2, save_dir):
    """Plot actual vs predicted on test set."""
    fig, axes = plt.subplots(1, 2, figsize=(16, 5))

    # Time series plot
    axes[0].plot(y_true, label="Actual CO₂", linewidth=1.5, alpha=0.8, color="#2196F3")
    axes[0].plot(y_pred, label="Predicted CO₂", linewidth=1.5, alpha=0.8, color="#FF5722")
    axes[0].fill_between(range(len(y_true)), y_true, y_pred,
                         alpha=0.15, color="#FF5722")
    axes[0].set_xlabel("Test Sample Index")
    axes[0].set_ylabel("CO₂ Emission (ppm)")
    axes[0].set_title(f"Actual vs Predicted\nMAE={mae:.2f}  RMSE={rmse:.2f}  R²={r2:.4f}")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    # Scatter plot
    axes[1].scatter(y_true, y_pred, alpha=0.5, s=20, color="#9C27B0", edgecolors="white", linewidth=0.3)
    min_val = min(y_true.min(), y_pred.min())
    max_val = max(y_true.max(), y_pred.max())
    axes[1].plot([min_val, max_val], [min_val, max_val], "r--", linewidth=2, label="Perfect Prediction")
    axes[1].set_xlabel("Actual CO₂ (ppm)")
    axes[1].set_ylabel("Predicted CO₂ (ppm)")
    axes[1].set_title("Prediction Scatter Plot")
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    plt.tight_layout()
    path = os.path.join(save_dir, "predictions.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[INFO] Predictions plot saved to {path}")


def train():
    os.makedirs(config.PLOTS_DIR, exist_ok=True)

    # ── 1. Data ──
    X_train_orig, y_train_orig, X_val_orig, y_val_orig, X_test, y_test, feature_cols, scaler = \
        run_preprocessing_pipeline()
    print()

    # Combine Train and Val for Cross-Validation
    X_cv = np.concatenate((X_train_orig, X_val_orig), axis=0)
    y_cv = np.concatenate((y_train_orig, y_val_orig), axis=0)

    # ── 2. Time Series Cross-Validation ──
    print("=" * 60)
    print("  TIME SERIES CROSS-VALIDATION STARTED")
    print("=" * 60)

    tscv = TimeSeriesSplit(n_splits=5)

    cv_maes = []
    cv_rmses = []
    cv_r2s = []
    cv_mapes = []
    best_iterations = []

    fold = 1
    for train_idx, val_idx in tscv.split(X_cv):
        X_fold_train, X_fold_val = X_cv[train_idx], X_cv[val_idx]
        y_fold_train, y_fold_val = y_cv[train_idx], y_cv[val_idx]

        model = create_model()
        model.set_params(early_stopping_rounds=config.EARLY_STOPPING_ROUNDS)

        model.fit(
            X_fold_train, y_fold_train,
            eval_set=[(X_fold_train, y_fold_train), (X_fold_val, y_fold_val)],
            verbose=False,
        )

        try:
            best_iteration = model.best_iteration
            best_iterations.append(best_iteration)
        except AttributeError:
            best_iterations.append(config.XGBOOST_PARAMS['n_estimators'])

        fold_preds = model.predict(X_fold_val)
        mae, rmse, r2, mape = evaluate(y_fold_val, fold_preds)

        print(f"  Fold {fold}: RMSE = {rmse:.2f}, R² = {r2:.4f}, Best Iter = {best_iterations[-1]}")

        cv_maes.append(mae)
        cv_rmses.append(rmse)
        cv_r2s.append(r2)
        cv_mapes.append(mape)
        fold += 1

    print("\n  CROSS-VALIDATION RESULTS (Average):")
    print(f"  ───────────────────────────────")
    print(f"  Avg MAE  : {np.mean(cv_maes):.2f} ± {np.std(cv_maes):.2f} ppm")
    print(f"  Avg RMSE : {np.mean(cv_rmses):.2f} ± {np.std(cv_rmses):.2f} ppm")
    print(f"  Avg R²   : {np.mean(cv_r2s):.4f} ± {np.std(cv_r2s):.4f}")
    print(f"  Avg MAPE : {np.mean(cv_mapes):.2f} ± {np.std(cv_mapes):.2f}%")

    avg_best_iter = int(np.mean(best_iterations))
    print(f"\n  Average optimal trees: {avg_best_iter}")

    # ── 3. Final Model Training ──
    print("\n=" * 60)
    print("  FINAL MODEL TRAINING")
    print("=" * 60)

    final_model = create_model()
    # Remove early stopping and set n_estimators to the optimal average found during CV
    final_params = config.XGBOOST_PARAMS.copy()
    final_params['n_estimators'] = avg_best_iter
    final_model.set_params(**final_params)

    # Train on all CV data, evaluate on Test purely for logging the learning curves (no early stopping)
    final_model.fit(
        X_cv, y_cv,
        eval_set=[(X_cv, y_cv), (X_test, y_test)],
        verbose=50,
    )

    print_model_summary(final_model)
    save_model(final_model)

    # ── 4. Evaluate ──
    test_preds = final_model.predict(X_test)
    test_mae, test_rmse, test_r2, test_mape = evaluate(y_test, test_preds)
    print(f"\n  FINAL TEST SET RESULTS:")
    print(f"  ─────────────────────")
    print(f"  MAE  : {test_mae:.2f} ppm")
    print(f"  RMSE : {test_rmse:.2f} ppm")
    print(f"  R²   : {test_r2:.4f}")
    print(f"  MAPE : {test_mape:.2f}%")
    print()

    # ── 5. Plots ──
    evals_result = final_model.evals_result()
    save_training_curves(evals_result, config.PLOTS_DIR)
    save_feature_importance(final_model, feature_cols, config.PLOTS_DIR)
    save_predictions_plot(y_test, test_preds, test_mae, test_rmse, test_r2, config.PLOTS_DIR)

    return final_model


if __name__ == "__main__":
    train()
