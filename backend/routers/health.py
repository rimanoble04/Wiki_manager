"""Health check endpoint."""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check() -> dict[str, str]:
    """Return a simple liveness indicator for orchestration and monitoring."""
    return {"status": "ok"}


@router.get("/healthcheck")
def healthcheck() -> dict[str, str]:
    """Lightweight liveness probe for Docker, load balancers, and uptime checks."""
    return {"status": "ok"}
