"""MQTT 수신 메시지를 파싱하여 레지스트리에 전달하는 핸들러."""
from __future__ import annotations

import json

import aiomqtt

from app.core.config import settings
from app.core.logging import get_logger
from app.core.mqtt import mqtt_manager
from app.fleet.registry import robot_registry
from app.vda5050.state import Connection, State, Visualization

logger = get_logger(__name__)

# 토픽 필터: vda5050/v3/+/+/{state|visualization|connection}
_PREFIX = settings.mqtt_topic_prefix


def _parse_topic(topic: str) -> tuple[str, str, str] | None:
    """토픽에서 (manufacturer, serial, message_type)을 추출."""
    parts = topic.split("/")
    # 예: vda5050/v3/MakerX/AMR-001/state → 5 parts
    if len(parts) == 5 and parts[0] == settings.vda5050_interface_name:
        return parts[2], parts[3], parts[4]
    return None


async def _handle_state(message: aiomqtt.Message) -> None:
    parsed = _parse_topic(str(message.topic))
    if not parsed:
        return
    manufacturer, serial, msg_type = parsed
    if msg_type != "state":
        return
    try:
        data = json.loads(message.payload)
        state = State.model_validate(data)
        await robot_registry.on_state(state)
    except Exception:
        logger.exception("handler.state_parse_error", topic=str(message.topic))


async def _handle_visualization(message: aiomqtt.Message) -> None:
    parsed = _parse_topic(str(message.topic))
    if not parsed or parsed[2] != "visualization":
        return
    try:
        data = json.loads(message.payload)
        viz = Visualization.model_validate(data)
        await robot_registry.on_visualization(viz)
    except Exception:
        logger.exception("handler.viz_parse_error", topic=str(message.topic))


async def _handle_connection(message: aiomqtt.Message) -> None:
    parsed = _parse_topic(str(message.topic))
    if not parsed or parsed[2] != "connection":
        return
    try:
        data = json.loads(message.payload)
        conn = Connection.model_validate(data)
        await robot_registry.on_connection(conn)
    except Exception:
        logger.exception("handler.connection_parse_error", topic=str(message.topic))


def register_handlers() -> None:
    """MQTT 매니저에 핸들러를 등록합니다. 앱 시작 시 1회 호출."""
    prefix = _PREFIX
    mqtt_manager.subscribe_handler(f"{prefix}/+/+/state", _handle_state)
    mqtt_manager.subscribe_handler(f"{prefix}/+/+/visualization", _handle_visualization)
    mqtt_manager.subscribe_handler(f"{prefix}/+/+/connection", _handle_connection)
    logger.info("fleet.handlers_registered")
