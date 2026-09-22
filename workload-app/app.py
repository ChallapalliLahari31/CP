"""Demo Workload Application - simulates a containerized web service for autoscaling demos."""

import os
import random
import time

from flask import Flask, jsonify
from prometheus_client import Counter, Gauge, Histogram, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

REQUEST_COUNT = Counter(
    "workload_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)
REQUEST_LATENCY = Histogram(
    "workload_request_duration_seconds",
    "Request latency in seconds",
    ["endpoint"],
)
CPU_SIMULATION = Gauge("workload_cpu_usage_percent", "Simulated CPU usage percentage")
MEMORY_SIMULATION = Gauge("workload_memory_usage_percent", "Simulated memory usage percentage")
ACTIVE_REQUESTS = Gauge("workload_active_requests", "Currently active requests")

_request_counter = 0


def _simulate_resource_usage():
    """Simulate CPU/memory based on request activity."""
    global _request_counter
    _request_counter += 1
    base_cpu = 15 + (_request_counter % 50) * 0.5
    base_mem = 20 + (_request_counter % 30) * 0.3
    CPU_SIMULATION.set(min(base_cpu + random.uniform(0, 10), 95))
    MEMORY_SIMULATION.set(min(base_mem + random.uniform(0, 8), 90))


@app.route("/")
def index():
    start = time.time()
    ACTIVE_REQUESTS.inc()
    _simulate_resource_usage()
    time.sleep(random.uniform(0.01, 0.05))
    ACTIVE_REQUESTS.dec()
    REQUEST_COUNT.labels(method="GET", endpoint="/", status="200").inc()
    REQUEST_LATENCY.labels(endpoint="/").observe(time.time() - start)
    return jsonify({
        "status": "healthy",
        "message": "Demo workload application is running",
        "service": "demo-workload",
    })


@app.route("/health")
def health():
    REQUEST_COUNT.labels(method="GET", endpoint="/health", status="200").inc()
    return jsonify({"status": "healthy"})


@app.route("/api/work")
def work():
    """Simulate CPU-bound work for load testing."""
    start = time.time()
    ACTIVE_REQUESTS.inc()
    _simulate_resource_usage()
    duration = random.uniform(0.02, 0.15)
    time.sleep(duration)
    ACTIVE_REQUESTS.dec()
    REQUEST_COUNT.labels(method="GET", endpoint="/api/work", status="200").inc()
    REQUEST_LATENCY.labels(endpoint="/api/work").observe(time.time() - start)
    return jsonify({
        "status": "completed",
        "processing_time_ms": round(duration * 1000, 2),
    })


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    app.run(host="0.0.0.0", port=port, debug=False)
