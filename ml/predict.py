"""Generate predictions from the trained forecasting model."""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ml.model import FEATURE_COLUMNS, get_model
from ml.preprocessing import clean_data, create_features, load_data


class WorkloadPredictor:
    """Loads model and generates future workload predictions."""

    def __init__(self, model_path: str, model_type: str = "random_forest"):
        self.model = get_model(model_type)
        self.model_path = model_path
        if Path(model_path).exists():
            self.model.load(model_path)

    @property
    def is_loaded(self) -> bool:
        return hasattr(self.model, "model") and self.model.model is not None

    @property
    def metrics(self) -> dict:
        return getattr(self.model, "metrics", {})

    def predict_next(self, historical_df: pd.DataFrame, horizon: int = 5) -> dict:
        """Predict request rate for the next `horizon` minutes."""
        if not self.is_loaded:
            raise RuntimeError("Model not loaded. Run ml/train.py first.")

        working = historical_df.copy()
        working["timestamp"] = pd.to_datetime(working["timestamp"])
        df = clean_data(working)
        df = create_features(df)

        if df.empty:
            raise ValueError("Insufficient historical data for prediction")

        latest = df.iloc[-1]
        current_load = float(latest["request_rate"])

        predictions = []
        working_df = historical_df.copy()
        working_df["timestamp"] = pd.to_datetime(working_df["timestamp"])

        for step in range(1, horizon + 1):
            temp_df = clean_data(working_df.copy())
            temp_df["timestamp"] = pd.to_datetime(temp_df["timestamp"])
            temp_df = create_features(temp_df)
            if temp_df.empty:
                break
            row = temp_df.iloc[-1]
            X = pd.DataFrame([row[FEATURE_COLUMNS]])
            pred = float(self.model.predict(X)[0])
            predictions.append(max(0, pred))

            next_ts = pd.to_datetime(working_df["timestamp"].iloc[-1]) + pd.Timedelta(minutes=1)
            new_row = {
                "timestamp": next_ts,
                "cpu_usage": float(row["cpu_usage"]),
                "memory_usage": float(row["memory_usage"]),
                "request_rate": pred,
                "replica_count": int(row["replica_count"]),
            }
            working_df = pd.concat([working_df, pd.DataFrame([new_row])], ignore_index=True)

        predicted_load = predictions[-1] if predictions else current_load

        return {
            "current_load": round(current_load, 2),
            "predicted_load": round(predicted_load, 2),
            "prediction_horizon": f"{horizon} minutes",
            "predictions": [round(p, 2) for p in predictions],
        }

    def predict_from_file(self, data_path: str, horizon: int = 5) -> dict:
        df = load_data(data_path)
        return self.predict_next(df, horizon)
