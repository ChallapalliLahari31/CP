"""Metrics collection from Prometheus or demo/simulated sources."""

import logging
import random
from datetime import datetime, timedelta

import pandas as pd
import requests

from backend.config import settings

logger = logging.getLogger(__name__)

# Demo state for simulating live metrics
_demo_state = {
    "replica_count": 3,
    "request_rate": 150.0,
    "cpu_usage": 35.0,
    "memory_usage": 42.0,
}


class MetricsCollector:
    """Collects workload metrics from Prometheus or generates demo data."""

    def __init__(self):
        self.prometheus_url = settings.prometheus_url.rstrip("/")

    def get_current_metrics(self) -> dict:
        if settings.demo_mode:
            return self._get_demo_metrics()
        return self._get_prometheus_metrics()

    def get_historical_metrics(self, limit: int = 60) -> pd.DataFrame:
        data_path = settings.resolve_path(settings.data_path)
        if data_path.exists():
            df = pd.read_csv(data_path)
            df["timestamp"] = pd.to_datetime(df["timestamp"])
            return df.tail(limit)
        return self._generate_live_history(limit)

    def append_metric_point(self, metrics: dict):
        """Append a live metric point to the history CSV (for demo/real mode)."""
        data_path = settings.resolve_path(settings.data_path)
        data_path.parent.mkdir(parents=True, exist_ok=True)

        row = {
            "timestamp": datetime.now().replace(second=0, microsecond=0).strftime("%Y-%m-%d %H:%M"),
            "cpu_usage": metrics.get("cpu_usage", 0),
            "memory_usage": metrics.get("memory_usage", 0),
            "request_rate": metrics.get("request_rate", 0),
            "replica_count": metrics.get("replica_count", 3),
        }

        if data_path.exists():
            df = pd.read_csv(data_path)
            df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
        else:
            df = pd.DataFrame([row])

        # Keep last 2000 rows
        df = df.tail(2000)
        df.to_csv(data_path, index=False)

    def set_demo_replicas(self, count: int):
        _demo_state["replica_count"] = count

    def simulate_load_increase(self, factor: float = 1.5):
        """Increase demo metrics to simulate traffic spike."""
        _demo_state["request_rate"] = min(2000, _demo_state["request_rate"] * factor)
        _demo_state["cpu_usage"] = min(95, _demo_state["cpu_usage"] * factor * 0.8)
        _demo_state["memory_usage"] = min(90, _demo_state["memory_usage"] * factor * 0.7)

    def _get_demo_metrics(self) -> dict:
        # Add slight random variation
        rate = _demo_state["request_rate"] + random.uniform(-10, 10)
        cpu = _demo_state["cpu_usage"] + random.uniform(-3, 3)
        mem = _demo_state["memory_usage"] + random.uniform(-2, 2)

        metrics = {
            "timestamp": datetime.utcnow().isoformat(),
            "cpu_usage": round(max(5, min(95, cpu)), 2),
            "memory_usage": round(max(10, min(90, mem)), 2),
            "request_rate": round(max(50, rate), 2),
            "replica_count": _demo_state["replica_count"],
            "source": "demo",
        }
        return metrics

    def _get_prometheus_metrics(self) -> dict:
        try:
            cpu = self._query_prometheus(
                'avg(rate(container_cpu_usage_seconds_total{pod=~"demo-workload.*"}[1m])) * 100'
            )
            memory = self._query_prometheus(
                'avg(container_memory_working_set_bytes{pod=~"demo-workload.*"}) / 1024 / 1024'
            )
            request_rate = self._query_prometheus(
                'sum(rate(workload_requests_total[1m])) * 60'
            )
            replicas = self._query_prometheus(
                'kube_deployment_status_replicas{deployment="demo-workload"}'
            )

            return {
                "timestamp": datetime.utcnow().isoformat(),
                "cpu_usage": round(cpu or 0, 2),
                "memory_usage": round(memory or 0, 2),
                "request_rate": round(request_rate or 0, 2),
                "replica_count": int(replicas or 3),
                "source": "prometheus",
            }
        except Exception as exc:
            logger.warning("Prometheus query failed, falling back to demo: %s", exc)
            return self._get_demo_metrics()

    def _query_prometheus(self, query: str) -> float | None:
        url = f"{self.prometheus_url}/api/v1/query"
        response = requests.get(url, params={"query": query}, timeout=5)
        response.raise_for_status()
        data = response.json()
        results = data.get("data", {}).get("result", [])
        if not results:
            return None
        return float(results[0]["value"][1])

    def _generate_live_history(self, limit: int) -> pd.DataFrame:
        now = datetime.now()
        rows = []
        for i in range(limit):
            ts = now - timedelta(minutes=limit - i)
            rows.append({
                "timestamp": ts,
                "cpu_usage": 30 + random.uniform(0, 20),
                "memory_usage": 35 + random.uniform(0, 15),
                "request_rate": 100 + random.uniform(0, 100),
                "replica_count": 3,
            })
        return pd.DataFrame(rows)
