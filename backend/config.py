"""Application configuration from environment variables."""

from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    demo_mode: bool = True
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000

    prometheus_url: str = "http://localhost:9090"
    kubernetes_namespace: str = "predictive-autoscaling"
    kubernetes_deployment: str = "demo-workload"
    kubernetes_context: str = ""

    min_replicas: int = 1
    max_replicas: int = 10
    requests_per_pod: int = 200
    prediction_horizon: int = 5
    cooldown_seconds: int = 60

    model_path: str = "ml/saved_model/workload_model.joblib"
    data_path: str = "data/workload_history.csv"
    workload_app_url: str = "http://localhost:8080"

    database_path: str = "backend/scaling_history.db"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

    @property
    def project_root(self) -> Path:
        return Path(__file__).resolve().parent.parent

    def resolve_path(self, relative: str) -> Path:
        return self.project_root / relative


settings = Settings()
