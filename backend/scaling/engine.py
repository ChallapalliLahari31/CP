"""Scaling decision engine - converts predicted workload to replica count."""

import math
from dataclasses import dataclass
from datetime import datetime, timedelta

from backend.config import settings


@dataclass
class ScalingRecommendation:
    current_replicas: int
    recommended_replicas: int
    predicted_load: float
    current_load: float
    reason: str
    should_scale: bool
    requests_per_pod: int


class ScalingEngine:
    """Calculates recommended replica count from predicted workload."""

    def __init__(self):
        self._last_scale_time: datetime | None = None

    def calculate_replicas(self, predicted_load: float) -> int:
        """Calculate required replicas based on predicted request rate."""
        if predicted_load <= 0:
            return settings.min_replicas
        required = math.ceil(predicted_load / settings.requests_per_pod)
        return max(settings.min_replicas, min(settings.max_replicas, required))

    def recommend(
        self,
        current_replicas: int,
        current_load: float,
        predicted_load: float,
    ) -> ScalingRecommendation:
        """Generate scaling recommendation with safety checks."""
        recommended = self.calculate_replicas(predicted_load)
        should_scale = recommended != current_replicas

        if not should_scale:
            reason = "Current replica count is adequate for predicted workload"
        elif recommended > current_replicas:
            reason = f"Predicted workload increase ({predicted_load:.0f} req/min)"
        else:
            reason = f"Predicted workload decrease ({predicted_load:.0f} req/min)"

        if should_scale and not self._cooldown_elapsed():
            should_scale = False
            reason = f"Cooldown active ({settings.cooldown_seconds}s). Recommendation: {recommended} pods"

        return ScalingRecommendation(
            current_replicas=current_replicas,
            recommended_replicas=recommended,
            predicted_load=predicted_load,
            current_load=current_load,
            reason=reason,
            should_scale=should_scale,
            requests_per_pod=settings.requests_per_pod,
        )

    def record_scale_event(self):
        """Record timestamp of applied scaling for cooldown."""
        self._last_scale_time = datetime.utcnow()

    def _cooldown_elapsed(self) -> bool:
        if self._last_scale_time is None:
            return True
        elapsed = datetime.utcnow() - self._last_scale_time
        return elapsed >= timedelta(seconds=settings.cooldown_seconds)

    def cooldown_remaining(self) -> int:
        if self._last_scale_time is None:
            return 0
        elapsed = (datetime.utcnow() - self._last_scale_time).total_seconds()
        remaining = settings.cooldown_seconds - elapsed
        return max(0, int(remaining))
