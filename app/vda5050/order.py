"""VDA 5050 v3.0.0 Order 메시지 스키마."""
from __future__ import annotations

from pydantic import BaseModel, Field

from app.vda5050.common import Action, Vda5050Header


class NodePosition(BaseModel):
    x: float
    y: float
    theta: float | None = None
    map_id: str = Field(..., alias="mapId")
    allowed_deviation_xy: float | None = Field(None, alias="allowedDeviationXY")
    allowed_deviation_theta: float | None = Field(None, alias="allowedDeviationTheta")

    model_config = {"populate_by_name": True}


class Node(BaseModel):
    node_id: str = Field(..., alias="nodeId")
    sequence_id: int = Field(..., alias="sequenceId", ge=0)
    node_description: str | None = Field(None, alias="nodeDescription")
    released: bool = True
    node_position: NodePosition | None = Field(None, alias="nodePosition")
    actions: list[Action] = Field(default_factory=list)

    model_config = {"populate_by_name": True}


class ControlPoint(BaseModel):
    x: float
    y: float
    weight: float | None = None


class Trajectory(BaseModel):
    degree: int
    knot_vector: list[float] = Field(..., alias="knotVector")
    control_points: list[ControlPoint] = Field(..., alias="controlPoints")

    model_config = {"populate_by_name": True}


class Edge(BaseModel):
    edge_id: str = Field(..., alias="edgeId")
    sequence_id: int = Field(..., alias="sequenceId", ge=0)
    edge_description: str | None = Field(None, alias="edgeDescription")
    released: bool = True
    start_node_id: str = Field(..., alias="startNodeId")
    end_node_id: str = Field(..., alias="endNodeId")
    max_speed: float | None = Field(None, alias="maxSpeed")
    max_height: float | None = Field(None, alias="maxHeight")
    min_height: float | None = Field(None, alias="minHeight")
    orientation: float | None = None
    direction: str | None = None
    rotation_allowed: bool | None = Field(None, alias="rotationAllowed")
    max_rotation_speed: float | None = Field(None, alias="maxRotationSpeed")
    trajectory: Trajectory | None = None
    corridor: dict | None = None
    actions: list[Action] = Field(default_factory=list)

    model_config = {"populate_by_name": True}


class Order(Vda5050Header):
    """VCS → Robot: 이동 명령."""

    order_id: str = Field(..., alias="orderId")
    order_update_id: int = Field(0, alias="orderUpdateId", ge=0)
    zone_set_id: str | None = Field(None, alias="zoneSetId")
    nodes: list[Node] = Field(default_factory=list)
    edges: list[Edge] = Field(default_factory=list)

    model_config = {"populate_by_name": True}


class InstantActions(Vda5050Header):
    """VCS → Robot: 즉시 실행 액션."""

    instant_actions: list[Action] = Field(..., alias="instantActions")

    model_config = {"populate_by_name": True}
