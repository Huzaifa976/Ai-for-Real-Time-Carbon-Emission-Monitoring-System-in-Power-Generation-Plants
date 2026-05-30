"""
XGBoost Model wrapper for Carbon Emission Prediction.

Provides a clean interface for creating, training, saving, and loading
the XGBoost regressor with the project's configuration.
"""
import xgboost as xgb
import numpy as np

import config


def create_model() -> xgb.XGBRegressor:
    """Create an XGBoost regressor with configured hyperparameters."""
    model = xgb.XGBRegressor(**config.XGBOOST_PARAMS)
    return model


def save_model(model: xgb.XGBRegressor, path: str = config.MODEL_SAVE_PATH):
    """Save the trained model to a JSON file."""
    model.save_model(path)
    print(f"[INFO] Model saved to {path}")


def load_model(path: str = config.MODEL_SAVE_PATH) -> xgb.XGBRegressor:
    """Load a trained model from a JSON file."""
    model = xgb.XGBRegressor()
    model.load_model(path)
    print(f"[INFO] Model loaded from {path}")
    return model


def print_model_summary(model: xgb.XGBRegressor):
    """Print a summary of the model configuration."""
    params = model.get_params()
    print("\n  XGBoost Model Configuration:")
    print("  " + "─" * 40)
    for key in ["n_estimators", "max_depth", "learning_rate", "subsample",
                "colsample_bytree", "min_child_weight", "gamma",
                "reg_alpha", "reg_lambda", "objective"]:
        print(f"  {key:25s}: {params.get(key)}")
    print()


if __name__ == "__main__":
    model = create_model()
    print_model_summary(model)
