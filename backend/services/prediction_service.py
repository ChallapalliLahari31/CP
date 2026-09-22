"""Core prediction and scaling service."""

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.config import settings
from backend.kubernetes.client import KubernetesClient
from backend.monitoring.collector import MetricsCollector
from backend.scaling.engine import ScalingEngine
from backend.scaling.history import ScalingHistoryDB
from ml.predict import WorkloadPredictor
from ml.preprocessing import generate_synthetic_data

logger = logging.getLogger(__name__)


class PredictionService:
    """Orchestrates metrics, ML prediction, and scaling decisions."""

    def __init__(self):
        self.metrics_collector = MetricsCollector()
        self.scaling_engine = ScalingEngine()
        self.k8s_client = KubernetesClient()
        self.history_db = ScalingHistoryDB()
        self.predictor = WorkloadPredictor(
            model_path=str(settings.resolve_path(settings.model_path))
        )
        self._ensure_data_and_model()

    def _ensure_data_and_model(self):
        data_path = settings.resolve_path(settings.data_path)
        model_path = settings.resolve_path(settings.model_path)

        if not data_path.exists():
            logger.info("Generating synthetic historical data...")
            generate_synthetic_data(str(data_path))

        if not model_path.exists():
            logger.info("Training initial ML model...")
            from ml.train import train
            train(str(data_path), str(model_path))
            self.predictor = WorkloadPredictor(str(model_path))

    def get_metrics(self) -> dict:
        metrics = self.metrics_collector.get_current_metrics()
        if settings.demo_mode:
            try:
                metrics["replica_count"] = self.k8s_client.get_deployment_replicas()
            except Exception:
                pass
        self.metrics_collector.append_metric_point(metrics)
        return metrics

    def get_prediction(self) -> dict:
        historical = self.metrics_collector.get_historical_metrics(limit=120)
        if historical.empty:
            raise ValueError("No historical data available")

        result = self.predictor.predict_next(
            historical,
            horizon=settings.prediction_horizon,
        )
        result["model_loaded"] = self.predictor.is_loaded
        result["model_metrics"] = self.predictor.metrics
        return result

    def get_scaling_recommendation(self) -> dict:
        metrics = self.get_metrics()
        prediction = self.get_prediction()

        current_replicas = int(metrics.get("replica_count", 3))
        if not settings.demo_mode:
            try:
                current_replicas = self.k8s_client.get_deployment_replicas()
            except Exception:
                pass

        recommendation = self.scaling_engine.recommend(
            current_replicas=current_replicas,
            current_load=prediction["current_load"],
            predicted_load=prediction["predicted_load"],
        )

        return {
            "current_replicas": recommendation.current_replicas,
            "recommended_replicas": recommendation.recommended_replicas,
            "current_load": recommendation.current_load,
            "predicted_load": recommendation.predicted_load,
            "reason": recommendation.reason,
            "should_scale": recommendation.should_scale,
            "requests_per_pod": recommendation.requests_per_pod,
            "cooldown_remaining": self.scaling_engine.cooldown_remaining(),
        }

    def apply_scaling(self, target_replicas: int | None = None) -> dict:
        recommendation = self.get_scaling_recommendation()
        new_replicas = target_replicas or recommendation["recommended_replicas"]
        current_replicas = recommendation["current_replicas"]

        new_replicas = max(settings.min_replicas, min(settings.max_replicas, new_replicas))

        if new_replicas == current_replicas:
            return {
                "success": True,
                "message": "No scaling needed",
                "previous_replicas": current_replicas,
                "new_replicas": current_replicas,
                "applied": False,
            }

        result = self.k8s_client.scale_deployment(new_replicas)

        if result.get("success"):
            self.scaling_engine.record_scale_event()
            if settings.demo_mode:
                self.metrics_collector.set_demo_replicas(new_replicas)

            self.history_db.add_event(
                previous_replicas=current_replicas,
                new_replicas=new_replicas,
                predicted_load=recommendation["predicted_load"],
                current_load=recommendation["current_load"],
                reason=recommendation["reason"],
                applied=True,
            )

        return {
            "success": result.get("success", False),
            "message": result.get("message", result.get("error", "")),
            "previous_replicas": current_replicas,
            "new_replicas": new_replicas,
            "applied": result.get("success", False),
            "mode": result.get("mode", "unknown"),
        }

    def get_system_status(self) -> dict:
        k8s_status = self.k8s_client.check_connection()
        return {
            "status": "healthy",
            "demo_mode": settings.demo_mode,
            "kubernetes": k8s_status,
            "model_loaded": self.predictor.is_loaded,
            "model_metrics": self.predictor.metrics,
            "config": {
                "min_replicas": settings.min_replicas,
                "max_replicas": settings.max_replicas,
                "requests_per_pod": settings.requests_per_pod,
                "prediction_horizon": settings.prediction_horizon,
                "cooldown_seconds": settings.cooldown_seconds,
            },
        }

    def get_chart_data(self) -> dict:
        historical = self.metrics_collector.get_historical_metrics(limit=60)
        prediction = self.get_prediction()

        timestamps = []
        request_rates = []
        cpu_usage = []
        replica_counts = []

        for _, row in historical.iterrows():
            ts = row["timestamp"]
            if hasattr(ts, "strftime"):
                timestamps.append(ts.strftime("%H:%M"))
            else:
                timestamps.append(str(ts))
            request_rates.append(float(row["request_rate"]))
            cpu_usage.append(float(row["cpu_usage"]))
            replica_counts.append(int(row["replica_count"]))

        # Extend with predictions
        pred_timestamps = []
        last_ts = historical["timestamp"].iloc[-1]
        if not hasattr(last_ts, "strftime"):
            last_ts = __import__("pandas").to_datetime(last_ts)

        import pandas as pd
        for i, pred in enumerate(prediction.get("predictions", []), 1):
            next_ts = last_ts + pd.Timedelta(minutes=i)
            pred_timestamps.append(next_ts.strftime("%H:%M"))

        return {
            "timestamps": timestamps,
            "request_rates": request_rates,
            "cpu_usage": cpu_usage,
            "replica_counts": replica_counts,
            "predicted_timestamps": pred_timestamps,
            "predicted_request_rates": prediction.get("predictions", []),
        }

    def get_hpa_comparison(self) -> dict:
        metrics = self.get_metrics()
        recommendation = self.get_scaling_recommendation()

        cpu = metrics.get("cpu_usage", 0)
        hpa_threshold = 70
        hpa_would_scale = cpu > hpa_threshold

        return {
            "hpa": {
                "approach": "Reactive",
                "current_cpu": cpu,
                "threshold": hpa_threshold,
                "would_scale": hpa_would_scale,
                "current_replicas": recommendation["current_replicas"],
                "scaling_delay": "Reacts after CPU exceeds threshold (~30-60s)",
                "description": "Scales based on current CPU utilization",
            },
            "predictive": {
                "approach": "Proactive",
                "current_load": recommendation["current_load"],
                "predicted_load": recommendation["predicted_load"],
                "recommended_replicas": recommendation["recommended_replicas"],
                "current_replicas": recommendation["current_replicas"],
                "scaling_delay": "Scales before expected demand arrives",
                "description": "Uses ML forecast to scale ahead of traffic spikes",
            },
            "note": "Comparison shows approach differences. Run experiments for quantitative results.",
        }
