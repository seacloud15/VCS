"""로봇 레지스트리 — 실시간 상태를 메모리(+Redis)에 관리합니다."""
from __future__ import annotations

import json
from datetime import datetime

from app.core.logging import get_logger
from app.core.redis import get_redis
from app.fleet.models import RobotConnectionStatus, RobotIdentity, RobotState
from app.vda5050.state import Connection, ConnectionState, State, Visualization

logger = get_logger(__name__)

_ROBOT_STATE_TTL = 300  # Redis TTL (초) — 연결 끊겨도 5분간 마지막 상태 유지


class RobotRegistry:
    """전체 로봇 함대의 상태를 관리합니다."""

    def __init__(self) -> None:
        self._robots: dict[str, RobotState] = {}  # robot_id → RobotState

    # ── 등록 ──────────────────────────────────────────────────────────

    def get_or_create(self, manufacturer: str, serial: str) -> RobotState:
        identity = RobotIdentity(manufacturer=manufacturer, serial_number=serial)
        robot_id = identity.robot_id
        if robot_id not in self._robots:
            self._robots[robot_id] = RobotState(identity=identity)
            logger.info("robot.registered", robot_id=robot_id)
        return self._robots[robot_id]

    def get(self, manufacturer: str, serial: str) -> RobotState | None:
        return self._robots.get(f"{manufacturer}/{serial}")

    def all(self) -> list[RobotState]:
        return list(self._robots.values())

    # ── State 메시지 처리 ─────────────────────────────────────────────

    async def on_state(self, msg: State) -> None:
        robot = self.get_or_create(msg.manufacturer, msg.serial_number)

        robot.current_order_id = msg.order_id
        robot.current_order_update_id = msg.order_update_id
        robot.last_node_id = msg.last_node_id
        robot.driving = msg.driving
        robot.paused = msg.paused or False
        robot.operating_mode = msg.operating_mode
        robot.battery_state = msg.battery_state
        robot.safety_state = msg.safety_state
        robot.errors = msg.errors
        robot.last_state_at = datetime.utcnow()

        if msg.agv_position:
            robot.x = msg.agv_position.x
            robot.y = msg.agv_position.y
            robot.theta = msg.agv_position.theta
            robot.map_id = msg.agv_position.map_id

        await self._persist_to_redis(robot)

        logger.debug(
            "robot.state_updated",
            robot_id=robot.identity.robot_id,
            driving=robot.driving,
            order_id=robot.current_order_id,
        )

    # ── Visualization 메시지 처리 ─────────────────────────────────────

    async def on_visualization(self, msg: Visualization) -> None:
        robot = self.get_or_create(msg.manufacturer, msg.serial_number)
        if msg.agv_position:
            robot.x = msg.agv_position.x
            robot.y = msg.agv_position.y
            robot.theta = msg.agv_position.theta
        robot.last_visualization_at = datetime.utcnow()

    # ── Connection 메시지 처리 ────────────────────────────────────────

    async def on_connection(self, msg: Connection) -> None:
        robot = self.get_or_create(msg.manufacturer, msg.serial_number)
        match msg.connection_state:
            case ConnectionState.ONLINE:
                robot.connection_status = RobotConnectionStatus.ONLINE
            case ConnectionState.OFFLINE:
                robot.connection_status = RobotConnectionStatus.OFFLINE
            case ConnectionState.CONNECTIONBROKEN:
                robot.connection_status = RobotConnectionStatus.BROKEN

        logger.info(
            "robot.connection_changed",
            robot_id=robot.identity.robot_id,
            status=robot.connection_status,
        )

    # ── Redis 영속 ────────────────────────────────────────────────────

    async def _persist_to_redis(self, robot: RobotState) -> None:
        try:
            redis = await get_redis()
            key = f"robot:state:{robot.identity.robot_id}"
            data = {
                "x": robot.x,
                "y": robot.y,
                "theta": robot.theta,
                "map_id": robot.map_id,
                "driving": robot.driving,
                "order_id": robot.current_order_id,
                "connection": robot.connection_status,
                "updated_at": robot.last_state_at.isoformat() if robot.last_state_at else None,
            }
            await redis.setex(key, _ROBOT_STATE_TTL, json.dumps(data))
        except Exception:
            logger.exception("redis.persist_failed", robot_id=robot.identity.robot_id)


robot_registry = RobotRegistry()
