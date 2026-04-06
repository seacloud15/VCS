"""Order 디스패처 — Order를 직렬화하여 MQTT로 로봇에 발행합니다."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from app.core.config import settings
from app.core.logging import get_logger
from app.core.mqtt import mqtt_manager
from app.vda5050.order import Edge, InstantActions, Node, Order
from app.vda5050.common import Action

logger = get_logger(__name__)


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class OrderDispatcher:
    """Order / InstantActions 메시지를 생성하고 로봇에 발행합니다."""

    def __init__(self) -> None:
        self._header_counters: dict[str, int] = {}  # robot_id → headerId 카운터

    def _next_header_id(self, robot_id: str) -> int:
        count = self._header_counters.get(robot_id, 0)
        self._header_counters[robot_id] = count + 1
        return count

    async def send_order(
        self,
        manufacturer: str,
        serial: str,
        nodes: list[Node],
        edges: list[Edge],
        order_id: str | None = None,
        order_update_id: int = 0,
    ) -> str:
        """Order를 생성하고 로봇에 발행합니다. 생성된 orderId를 반환합니다."""
        robot_id = f"{manufacturer}/{serial}"
        oid = order_id or str(uuid.uuid4())

        order = Order(
            headerId=self._next_header_id(robot_id),
            timestamp=_now_iso(),
            version="3.0.0",
            manufacturer=manufacturer,
            serialNumber=serial,
            orderId=oid,
            orderUpdateId=order_update_id,
            nodes=nodes,
            edges=edges,
        )

        topic = settings.robot_topic(manufacturer, serial, "order")
        payload = order.model_dump_json(by_alias=True, exclude_none=True)
        await mqtt_manager.publish(topic, payload)

        logger.info(
            "order.dispatched",
            robot_id=robot_id,
            order_id=oid,
            nodes=len(nodes),
            edges=len(edges),
        )
        return oid

    async def send_instant_action(
        self,
        manufacturer: str,
        serial: str,
        actions: list[Action],
    ) -> None:
        """InstantActions를 로봇에 발행합니다."""
        robot_id = f"{manufacturer}/{serial}"

        instant = InstantActions(
            headerId=self._next_header_id(robot_id),
            timestamp=_now_iso(),
            version="3.0.0",
            manufacturer=manufacturer,
            serialNumber=serial,
            instantActions=actions,
        )

        topic = settings.robot_topic(manufacturer, serial, "instantActions")
        payload = instant.model_dump_json(by_alias=True, exclude_none=True)
        await mqtt_manager.publish(topic, payload)

        logger.info(
            "instant_action.dispatched",
            robot_id=robot_id,
            actions=[a.action_type for a in actions],
        )


order_dispatcher = OrderDispatcher()
