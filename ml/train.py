"""Train the workload forecasting model."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ml.model import FEATURE_COLUMNS, TARGET_COLUMN, get_model
from ml.preprocessing import clean_data, create_features, generate_synthetic_data, load_data


def train(data_path: str, model_path: str, model_type: str = "random_forest") -> dict:
    """Train and save the forecasting model."""
    data_file = Path(data_path)
    if not data_file.exists():
        print(f"Data not found at {data_path}. Generating synthetic data...")
        generate_synthetic_data(data_path)

    df = load_data(data_path)
    df = clean_data(df)
    df = create_features(df)

    X = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN]

    model = get_model(model_type)
    metrics = model.train(X, y)

    Path(model_path).parent.mkdir(parents=True, exist_ok=True)
    model.save(model_path)

    print(f"Model trained and saved to {model_path}")
    print(f"Training metrics: {metrics}")
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train workload forecasting model")
    parser.add_argument("--data", default="data/workload_history.csv")
    parser.add_argument("--output", default="ml/saved_model/workload_model.joblib")
    parser.add_argument("--model-type", default="random_forest")
    args = parser.parse_args()
    train(args.data, args.output, args.model_type)
