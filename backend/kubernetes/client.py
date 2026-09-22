"""Kubernetes API client for deployment scaling."""

import logging

from backend.config import settings

logger = logging.getLogger(__name__)


class KubernetesClient:
    """Wrapper around Kubernetes Python client for deployment operations."""

    def __init__(self):
        self._apps_v1 = None
        self._connected = False
        self._init_client()

    def _init_client(self):
        if settings.demo_mode:
            self._connected = False
            return
        try:
            from kubernetes import client, config

            if settings.kubernetes_context:
                config.load_kube_config(context=settings.kubernetes_context)
            else:
                try:
                    config.load_incluster_config()
                except config.ConfigException:
                    config.load_kube_config()

            self._apps_v1 = client.AppsV1Api()
            self._connected = True
            logger.info("Kubernetes client connected")
        except Exception as exc:
            logger.warning("Kubernetes connection failed: %s", exc)
            self._connected = False

    @property
    def is_connected(self) -> bool:
        return self._connected and self._apps_v1 is not None

    def get_deployment_replicas(self) -> int:
        if settings.demo_mode or not self.is_connected:
            return 3  # Demo default

        try:
            deployment = self._apps_v1.read_namespaced_deployment(
                name=settings.kubernetes_deployment,
                namespace=settings.kubernetes_namespace,
            )
            return deployment.spec.replicas or settings.min_replicas
        except Exception as exc:
            logger.error("Failed to get deployment replicas: %s", exc)
            raise

    def get_deployment_info(self) -> dict:
        if settings.demo_mode or not self.is_connected:
            return {
                "name": settings.kubernetes_deployment,
                "namespace": settings.kubernetes_namespace,
                "replicas": 3,
                "ready_replicas": 3,
                "mode": "demo",
            }

        try:
            deployment = self._apps_v1.read_namespaced_deployment(
                name=settings.kubernetes_deployment,
                namespace=settings.kubernetes_namespace,
            )
            return {
                "name": deployment.metadata.name,
                "namespace": deployment.metadata.namespace,
                "replicas": deployment.spec.replicas,
                "ready_replicas": deployment.status.ready_replicas or 0,
                "mode": "kubernetes",
            }
        except Exception as exc:
            logger.error("Failed to get deployment info: %s", exc)
            raise

    def scale_deployment(self, replicas: int) -> dict:
        replicas = max(settings.min_replicas, min(settings.max_replicas, replicas))

        if settings.demo_mode or not self.is_connected:
            return {
                "success": True,
                "replicas": replicas,
                "mode": "demo",
                "message": f"Demo mode: simulated scale to {replicas} replicas",
            }

        try:
            body = {"spec": {"replicas": replicas}}
            self._apps_v1.patch_namespaced_deployment_scale(
                name=settings.kubernetes_deployment,
                namespace=settings.kubernetes_namespace,
                body=body,
            )
            return {
                "success": True,
                "replicas": replicas,
                "mode": "kubernetes",
                "message": f"Scaled deployment to {replicas} replicas",
            }
        except Exception as exc:
            logger.error("Failed to scale deployment: %s", exc)
            return {"success": False, "error": str(exc), "replicas": replicas}

    def check_connection(self) -> dict:
        if settings.demo_mode:
            return {"connected": True, "mode": "demo", "message": "Running in demo mode"}
        return {
            "connected": self.is_connected,
            "mode": "kubernetes",
            "namespace": settings.kubernetes_namespace,
            "deployment": settings.kubernetes_deployment,
        }
