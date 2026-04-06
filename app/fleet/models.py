"""로봇 도메인 모델."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum

from app.vda5050.state import BatteryState, Error, OperatingMode, SafetyState


class RobotConnectionStatus(StrEnum):
    ONLINE = "ONLINE"
    OFFLINE = "OFFLINE"
    BROKEN = "BROKEN"
    UNKNOWN = "UNKNOWN"


@dataclass
class RobotIdentity:
    manufacturer: str
    serial_number: str

    @property
    def robot_id(self) -> str:
        return f"{self.manufacturer}/{self.serial_number}"


@dataclass
class RobotState:
    identity: RobotIdentity
    connection_status: RobotConnectionStatus = RobotConnectionStatus.UNKNOWN

    # 현재 Order 정보
    current_order_id: str = ""
    current_order_update_id: int = 0
    last_node_id: str = ""

    # 위치
    x: float | None = None
    y: float | None = None
    theta: float | None = None
    map_id: str = ""

    # 운영 상태
    driving: bool = False
    paused: bool = False
    operating_mode: OperatingMode = OperatingMode.AUTOMATIC

    # 배터리 / 안전
    battery_state: BatteryState | None = None
    safety_state: SafetyState | None = None

    # 에러
    errors: list[Error] = field(default_factory=list)

    # 메타
    last_state_at: datetime | None = None
    last_visualization_at: datetime | None = None

    @property
    def has_fatal_error(self) -> bool:
        from app.vda5050.state import ErrorLevel
        return any(e.error_level == ErrorLevel.FATAL for e in self.errors)

    @property
    def is_idle(self) -> bool:
        return not self.driving and not self.current_order_id
