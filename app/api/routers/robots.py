"""로봇 상태 조회 및 Order 발행 API."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.fleet.models import RobotState
from app.fleet.registry import robot_registry
from app.order.dispatcher import order_dispatcher
from app.vda5050.common import Action, ActionParameter
from app.vda5050.order import Edge, Node, NodePosition

router = APIRouter(prefix="/robots", tags=["robots"])


# ── Response 스키마 ───────────────────────────────────────────────────

class RobotSummary(BaseModel):
    robot_id: str
    connection_status: str
    driving: bool
    current_order_id: str
    x: float | None
    y: float | None
    theta: float | None
    map_id: str
    battery_charge: float | None
    has_fatal_error: bool

    @classmethod
    def from_state(cls, r: RobotState) -> "RobotSummary":
        return cls(
            robot_id=r.identity.robot_id,
            connection_status=r.connection_status,
            driving=r.driving,
            current_order_id=r.current_order_id,
            x=r.x,
            y=r.y,
            theta=r.theta,
            map_id=r.map_id,
            battery_charge=r.battery_state.battery_charge if r.battery_state else None,
            has_fatal_error=r.has_fatal_error,
        )


# ── Request 스키마 ────────────────────────────────────────────────────

class NodeRequest(BaseModel):
    node_id: str
    sequence_id: int
    x: float
    y: float
    map_id: str
    released: bool = True


class EdgeRequest(BaseModel):
    edge_id: str
    sequence_id: int
    start_node_id: str
    end_node_id: str
    released: bool = True
    max_speed: float | None = None


class SendOrderRequest(BaseModel):
    nodes: list[NodeRequest]
    edges: list[EdgeRequest]
    order_id: str | None = None


class SendInstantActionRequest(BaseModel):
    action_type: str
    action_id: str
    blocking_type: str = "NONE"
    parameters: list[dict] = []


# ── 엔드포인트 ────────────────────────────────────────────────────────

@router.get("/", response_model=list[RobotSummary])
async def list_robots() -> list[RobotSummary]:
    """전체 로봇 목록과 요약 상태를 반환합니다."""
    return [RobotSummary.from_state(r) for r in robot_registry.all()]


@router.get("/{manufacturer}/{serial}", response_model=RobotSummary)
async def get_robot(manufacturer: str, serial: str) -> RobotSummary:
    """특정 로봇의 상태를 반환합니다."""
    robot = robot_registry.get(manufacturer, serial)
    if not robot:
        raise HTTPException(status_code=404, detail="Robot not found")
    return RobotSummary.from_state(robot)


@router.post("/{manufacturer}/{serial}/order")
async def send_order(
    manufacturer: str, serial: str, body: SendOrderRequest
) -> dict:
    """로봇에 Order를 발행합니다."""
    nodes = [
        Node(
            nodeId=n.node_id,
            sequenceId=n.sequence_id,
            released=n.released,
            nodePosition=NodePosition(
                x=n.x, y=n.y, mapId=n.map_id
            ),
            actions=[],
        )
        for n in body.nodes
    ]
    edges = [
        Edge(
            edgeId=e.edge_id,
            sequenceId=e.sequence_id,
            startNodeId=e.start_node_id,
            endNodeId=e.end_node_id,
            released=e.released,
            maxSpeed=e.max_speed,
            actions=[],
        )
        for e in body.edges
    ]
    order_id = await order_dispatcher.send_order(
        manufacturer, serial, nodes, edges, order_id=body.order_id
    )
    return {"order_id": order_id}


@router.post("/{manufacturer}/{serial}/instant-action")
async def send_instant_action(
    manufacturer: str, serial: str, body: SendInstantActionRequest
) -> dict:
    """로봇에 InstantAction을 발행합니다."""
    action = Action(
        actionType=body.action_type,
        actionId=body.action_id,
        blockingType=body.blocking_type,
        actionParameters=[
            ActionParameter(key=p["key"], value=p["value"]) for p in body.parameters
        ],
    )
    await order_dispatcher.send_instant_action(manufacturer, serial, [action])
    return {"status": "sent"}
