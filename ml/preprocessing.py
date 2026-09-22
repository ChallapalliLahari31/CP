"""Data preprocessing utilities for workload forecasting."""

from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = ["timestamp", "cpu_usage", "memory_usage", "request_rate", "replica_count"]


def normalize_timestamps(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with a validated, datetime-typed timestamp column.

    History is read from CSV and can contain timestamp strings in more than one
    valid format.  ``format='mixed'`` handles those values row by row instead
    of leaving the column as an object dtype, which would make ``.dt`` fail.
    """
    normalized = df.copy()
    normalized["timestamp"] = pd.to_datetime(
        normalized["timestamp"], errors="coerce", format="mixed"
    )

    invalid_count = int(normalized["timestamp"].isna().sum())
    if invalid_count:
        raise ValueError(
            f"Historical workload data contains {invalid_count} invalid timestamp value(s)."
        )

    return normalized


def load_data(path: str) -> pd.DataFrame:
    """Load and validate historical workload CSV."""
    df = pd.read_csv(path)
    missing = set(REQUIRED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns in dataset: {missing}")
    return normalize_timestamps(df).sort_values("timestamp").reset_index(drop=True)


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean missing values and outliers."""
    cleaned = df.copy()
    cleaned = cleaned.dropna(subset=REQUIRED_COLUMNS)
    for col in ["cpu_usage", "memory_usage", "request_rate"]:
        q1 = cleaned[col].quantile(0.01)
        q99 = cleaned[col].quantile(0.99)
        cleaned[col] = cleaned[col].clip(q1, q99)
    return cleaned


def create_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create time-based and lag features for forecasting."""
    featured = normalize_timestamps(df)
    featured["hour"] = featured["timestamp"].dt.hour
    featured["minute"] = featured["timestamp"].dt.minute
    featured["day_of_week"] = featured["timestamp"].dt.dayofweek

    for lag in [1, 2, 3, 5]:
        featured[f"request_rate_lag_{lag}"] = featured["request_rate"].shift(lag)
        featured[f"cpu_usage_lag_{lag}"] = featured["cpu_usage"].shift(lag)

    featured["request_rate_rolling_mean_5"] = (
        featured["request_rate"].rolling(window=5, min_periods=1).mean()
    )
    featured["request_rate_rolling_std_5"] = (
        featured["request_rate"].rolling(window=5, min_periods=1).std().fillna(0)
    )
    featured = featured.dropna().reset_index(drop=True)
    return featured


def generate_synthetic_data(
    output_path: str,
    num_points: int = 720,
    interval_minutes: int = 1,
) -> pd.DataFrame:
    """Generate realistic synthetic workload history for demo mode."""
    start = datetime.now().replace(second=0, microsecond=0) - timedelta(minutes=num_points)
    timestamps = [start + timedelta(minutes=i * interval_minutes) for i in range(num_points)]

    rows = []
    base_rate = 100
    replica_count = 3

    for i, ts in enumerate(timestamps):
        hour_factor = 1 + 0.5 * np.sin(2 * np.pi * ts.hour / 24)
        trend = (i / num_points) * 200
        noise = np.random.normal(0, 15)

        if 200 < i < 250:
            spike = 400
        elif 400 < i < 450:
            spike = 600
        elif 550 < i < 600:
            spike = 800
        else:
            spike = 0

        request_rate = max(50, base_rate + trend * hour_factor + spike + noise)
        cpu_usage = min(95, 20 + request_rate / 25 + np.random.normal(0, 3))
        memory_usage = min(90, 25 + request_rate / 30 + np.random.normal(0, 2))

        if request_rate > 500 and replica_count < 6:
            replica_count += 1
        elif request_rate < 200 and replica_count > 2:
            replica_count -= 1

        rows.append({
            "timestamp": ts.strftime("%Y-%m-%d %H:%M"),
            "cpu_usage": round(cpu_usage, 2),
            "memory_usage": round(memory_usage, 2),
            "request_rate": round(request_rate, 2),
            "replica_count": replica_count,
        })

    df = pd.DataFrame(rows)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return df
