"""VDA 5050 v3.0.0 State 메시지 스키마 (Robot → VCS)."""
from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, Field

from app.vda5050.common import AgvPosition, Load, Velocity, Vda5050Header


class OperatingMode(StrEnum):
    AUTOMATIC = "AUTOMATIC"
    SEMIAUTOMATIC = "SEMIAUTOMATIC"
    MANUAL = "MANUAL"
    SERVICE = "SERVICE"
    TEACHIN = "TEACHIN"


class ActionStatus(StrEnum):
    WAITING = "WAITING"
    INITIALIZING = "INITIALIZING"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    FINISHED = "FINISHED"
    FAILED = "FAILED"


class ErrorLevel(StrEnum):
    WARNING = "WARNING"
    FATAL = "FATAL"


class InfoLevel(StrEnum):
    INFO = "INFO"
    DEBUG = "DEBUG"


class NodeState(BaseModel):
    node_id: str = Field(..., alias="nodeId")
    sequence_id: int = Field(..., alias="sequenceId")
    node_description: str | None = Field(None, alias="nodeDescription")
    released: bool

    model_config = {"populate_by_name": True}


class EdgeState(BaseModel):
    edge_id: str = Field(..., alias="edgeId")
    sequence_id: int = Field(..., alias="sequenceId")
    edge_description: str | None = Field(None, alias="edgeDescription")
    released: bool
    trajectory: dict | None = None

    model_config = {"populate_by_name": True}


class ActionState(BaseModel):
    action_id: str = Field(..., alias="actionId")
    action_type: str | None = Field(None, alias="actionType")
    action_description: str | None = Field(None, alias="actionDescription")
    action_status: ActionStatus = Field(..., alias="actionStatus")
    result_description: str | None = Field(None, alias="resultDescription")

    model_config = {"populate_by_name": True}


class BatteryState(BaseModel):
    battery_charge: float = Field(..., alias="batteryCharge", ge=0, le=100)
    battery_voltage: float | None = Field(None, alias="batteryVoltage")
    battery_health: float | None = Field(None, alias="batteryHealth", ge=0, le=100)
    charging: bool
    reach: float | None = None  # 잔여 주행 거리 (m)

    model_config = {"populate_by_name": True}


class ErrorReference(BaseModel):
    reference_key: str = Field(..., alias="referenceKey")
    reference_value: str = Field(..., alias="referenceValue")

    model_config = {"populate_by_name": True}


class Error(BaseModel):
    error_type: str = Field(..., alias="errorType")
    error_references: list[ErrorReference] = Field(
        default_factory=list, alias="errorReferences"
    )
    error_description: str | None = Field(None, alias="errorDescription")
    error_level: ErrorLevel = Field(..., alias="errorLevel")

    model_config = {"populate_by_name": True}


class Info(BaseModel):
    info_type: str = Field(..., alias="infoType")
    info_references: list[dict] = Field(default_factory=list, alias="infoReferences")
    info_description: str | None = Field(None, alias="infoDescription")
    info_level: InfoLevel = Field(..., alias="infoLevel")

    model_config = {"populate_by_name": True}


class SafetyState(BaseModel):
    e_stop: str = Field(..., alias="eStop")  # AUTOACK | MANUAL | REMOTE | NONE
    field_violation: bool = Field(..., alias="fieldViolation")

    model_config = {"populate_by_name": True}


class State(Vda5050Header):
    """Robot → VCS: 로봇 현재 상태."""

    order_id: str = Field("", alias="orderId")
    order_update_id: int = Field(0, alias="orderUpdateId")
    zone_set_id: str | None = Field(None, alias="zoneSetId")
    last_node_id: str = Field("", alias="lastNodeId")
    last_node_sequence_id: int = Field(0, alias="lastNodeSequenceId")
    driving: bool
    paused: bool | None = None
    new_base_request: bool | None = Field(None, alias="newBaseRequest")
    distance_since_last_node: float | None = Field(None, alias="distanceSinceLastNode")
    operating_mode: OperatingMode = Field(..., alias="operatingMode")
    node_states: list[NodeState] = Field(default_factory=list, alias="nodeStates")
    edge_states: list[EdgeState] = Field(default_factory=list, alias="edgeStates")
    agv_position: AgvPosition | None = Field(None, alias="agvPosition")
    velocity: Velocity | None = None
    loads: list[Load] = Field(default_factory=list)
    action_states: list[ActionState] = Field(default_factory=list, alias="actionStates")
    battery_state: BatteryState = Field(..., alias="batteryState")
    errors: list[Error] = Field(default_factory=list)
    informations: list[Info] = Field(default_factory=list)
    safety_state: SafetyState = Field(..., alias="safetyState")

    model_config = {"populate_by_name": True}


class Visualization(Vda5050Header):
    """Robot → VCS: 고빈도 위치 스트림."""

    agv_position: AgvPosition | None = Field(None, alias="agvPosition")
    velocity: Velocity | None = None

    model_config = {"populate_by_name": True}


class ConnectionState(StrEnum):
    ONLINE = "ONLINE"
    OFFLINE = "OFFLINE"
    CONNECTIONBROKEN = "CONNECTIONBROKEN"


class Connection(Vda5050Header):
    """Robot → VCS: 연결 상태."""

    connection_state: ConnectionState = Field(..., alias="connectionState")

    model_config = {"populate_by_name": True}
