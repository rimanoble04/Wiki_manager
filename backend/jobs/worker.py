"""ARQ worker configuration."""

import logging

from arq.connections import RedisSettings

from core.config import settings

logger = logging.getLogger(__name__)


async def startup(ctx: dict) -> None:
    """Log when the worker is ready to accept jobs."""
    logger.info("ARQ worker ready")


async def worker_healthcheck(ctx: dict) -> str:
    """Placeholder job so the worker process can start before real jobs exist."""
    return "ok"


class WorkerSettings:
    """ARQ worker settings — job functions will be registered in later milestones."""

    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    on_startup = startup
    functions = [worker_healthcheck]
