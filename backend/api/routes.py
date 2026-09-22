"""FastAPI route handlers."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter()

_service = None


def get_service():
    global _service
    if _service is None:
        from backend.services.prediction_service import PredictionService
        _service = PredictionService()
    return _service


class ApplyScalingRequest(BaseModel):
    target_replicas: int | None = Field(None, ge=1, le=10)


@router.get("/health")
async def health():
    return {"status": "healthy", "service": "predictive-autoscaling-backend"}


@router.get("/metrics")
async def get_metrics():
    try:
        return get_service().get_metrics()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/prediction")
async def get_prediction():
    try:
        return get_service().get_prediction()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/scaling/recommendation")
async def get_scaling_recommendation():
    try:
        return get_service().get_scaling_recommendation()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/scaling/apply")
async def apply_scaling(body: ApplyScalingRequest | None = None):
    try:
        target = body.target_replicas if body else None
        return get_service().apply_scaling(target_replicas=target)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/scaling/history")
async def get_scaling_history(limit: int = 50):
    try:
        history = get_service().history_db.get_history(limit=limit)
        return {"events": history, "count": len(history)}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/model/status")
async def get_model_status():
    try:
        service = get_service()
        return {
            "loaded": service.predictor.is_loaded,
            "metrics": service.predictor.metrics,
            "model_path": str(service.predictor.model_path),
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/system/status")
async def get_system_status():
    try:
        return get_service().get_system_status()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/charts/data")
async def get_chart_data():
    try:
        return get_service().get_chart_data()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/comparison/hpa")
async def get_hpa_comparison():
    try:
        return get_service().get_hpa_comparison()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/demo/simulate-spike")
async def simulate_spike(factor: float = 2.0):
    """Demo endpoint to simulate traffic spike for presentation."""
    try:
        service = get_service()
        service.metrics_collector.simulate_load_increase(factor)
        return {"message": f"Simulated load increase (factor={factor})", "metrics": service.get_metrics()}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
