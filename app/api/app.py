"""FastAPI 앱 팩토리 및 생애주기 관리."""
from __future__ import annotations

import asyncio

from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI

from app.core.config import settings
from app.core.logging import configure_logging, get_logger
from app.core.mqtt import mqtt_client, mqtt_manager
from app.core.redis import close_redis
from app.fleet.handler import register_handlers
from app.api.routers import robots

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    configure_logging(settings.vcs_log_level)
    logger.info("vcs.starting")

    # MQTT 핸들러 등록
    register_handlers()

    # MQTT 연결 및 수신 루프를 백그라운드 태스크로 실행
    async with mqtt_client() as client:
        await mqtt_manager.start(client)
        listen_task = asyncio.create_task(mqtt_manager.listen(client))
        logger.info("vcs.ready", host=settings.vcs_host, port=settings.vcs_port)

        yield  # ← 앱 실행 중

        listen_task.cancel()
        try:
            await listen_task
        except asyncio.CancelledError:
            pass

    await close_redis()
    logger.info("vcs.stopped")


def create_app() -> FastAPI:
    app = FastAPI(
        title="VCS — Vehicle Control System",
        description="VDA 5050 v3.0.0 AMR Fleet Manager",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.include_router(robots.router, prefix="/api/v1")
    return app


app = create_app()
