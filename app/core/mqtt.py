from __future__ import annotations

import ssl
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Callable, Awaitable

import aiomqtt

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

MessageHandler = Callable[[aiomqtt.Message], Awaitable[None]]


def _build_tls_context() -> ssl.SSLContext | None:
    if not settings.mqtt_tls_enabled:
        return None
    ctx = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
    if settings.mqtt_ca_cert_path:
        ctx.load_verify_locations(settings.mqtt_ca_cert_path)
    if settings.mqtt_client_cert_path and settings.mqtt_client_key_path:
        ctx.load_cert_chain(settings.mqtt_client_cert_path, settings.mqtt_client_key_path)
    return ctx


@asynccontextmanager
async def mqtt_client() -> AsyncGenerator[aiomqtt.Client, None]:
    tls_context = _build_tls_context()
    kwargs: dict = dict(
        hostname=settings.mqtt_broker_host,
        port=settings.mqtt_broker_port,
        identifier=settings.mqtt_client_id,
        keepalive=60,
    )
    if settings.mqtt_username:
        kwargs["username"] = settings.mqtt_username
        kwargs["password"] = settings.mqtt_password
    if tls_context:
        kwargs["tls_context"] = tls_context

    async with aiomqtt.Client(**kwargs) as client:
        logger.info(
            "mqtt.connected",
            host=settings.mqtt_broker_host,
            port=settings.mqtt_broker_port,
        )
        yield client


class MQTTManager:
    """앱 생애주기 동안 MQTT 연결을 유지하고 수신 루프를 실행합니다."""

    def __init__(self) -> None:
        self._client: aiomqtt.Client | None = None
        self._handlers: dict[str, list[MessageHandler]] = {}

    async def start(self, client: aiomqtt.Client) -> None:
        self._client = client

    def subscribe_handler(self, topic_filter: str, handler: MessageHandler) -> None:
        self._handlers.setdefault(topic_filter, []).append(handler)

    async def listen(self, client: aiomqtt.Client) -> None:
        """모든 등록된 토픽을 구독하고 핸들러에 메시지를 라우팅합니다."""
        for topic_filter in self._handlers:
            await client.subscribe(topic_filter, qos=1)
            logger.info("mqtt.subscribed", topic=topic_filter)

        async for message in client.messages:
            topic_str = str(message.topic)
            for pattern, handlers in self._handlers.items():
                if aiomqtt.Topic(topic_str).matches(pattern):
                    for handler in handlers:
                        try:
                            await handler(message)
                        except Exception:
                            logger.exception("mqtt.handler_error", topic=topic_str)

    async def publish(
        self,
        topic: str,
        payload: str | bytes,
        qos: int = 1,
        retain: bool = False,
    ) -> None:
        if self._client is None:
            raise RuntimeError("MQTTManager not started")
        await self._client.publish(topic, payload=payload, qos=qos, retain=retain)
        logger.debug("mqtt.published", topic=topic)


mqtt_manager = MQTTManager()
