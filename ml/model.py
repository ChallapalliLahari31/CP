"""ML model definitions - designed to be swappable (Random Forest, Prophet, LSTM)."""

from abc import ABC, abstractmethod

import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error


FEATURE_COLUMNS = [
    "hour",
    "minute",
    "day_of_week",
    "cpu_usage",
    "memory_usage",
    "request_rate",
    "replica_count",
    "request_rate_lag_1",
    "request_rate_lag_2",
    "request_rate_lag_3",
    "request_rate_lag_5",
    "cpu_usage_lag_1",
    "request_rate_rolling_mean_5",
    "request_rate_rolling_std_5",
]

TARGET_COLUMN = "request_rate"


class BaseForecastModel(ABC):
    """Abstract base for forecast models - extend for Prophet/LSTM later."""

    @abstractmethod
    def train(self, X, y):
        pass

    @abstractmethod
    def predict(self, X):
        pass

    @abstractmethod
    def save(self, path: str):
        pass

    @abstractmethod
    def load(self, path: str):
        pass


class RandomForestForecastModel(BaseForecastModel):
    """Random Forest regressor for request rate forecasting."""

    def __init__(self, n_estimators: int = 100, random_state: int = 42):
        self.model = RandomForestRegressor(
            n_estimators=n_estimators,
            random_state=random_state,
            n_jobs=-1,
        )
        self.metrics: dict = {}

    def train(self, X, y):
        self.model.fit(X, y)
        predictions = self.model.predict(X)
        self.metrics = {
            "mae": round(mean_absolute_error(y, predictions), 2),
            "rmse": round(float(np.sqrt(mean_squared_error(y, predictions))), 2),
        }
        return self.metrics

    def predict(self, X):
        return self.model.predict(X)

    def save(self, path: str):
        joblib.dump({"model": self.model, "metrics": self.metrics}, path)

    def load(self, path: str):
        data = joblib.load(path)
        self.model = data["model"]
        self.metrics = data.get("metrics", {})


def get_model(model_type: str = "random_forest") -> BaseForecastModel:
    """Factory to create forecast models. Add 'prophet' or 'lstm' here later."""
    if model_type == "random_forest":
        return RandomForestForecastModel()
    raise ValueError(f"Unsupported model type: {model_type}")
