"""VDA 5050 v3.0.0 공통 기반 타입."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class Vda5050Header(BaseModel):
    """모든 VDA5050 메시지에 공통으로 포함되는 헤더."""

    header_id: int = Field(..., alias="headerId", ge=0)
    timestamp: datetime
    version: str = "3.0.0"
    manufacturer: str
    serial_number: str = Field(..., alias="serialNumber")

    model_config = {"populate_by_name": True}


class AgvPosition(BaseModel):
    x: float
    y: float
    theta: float | None = None
    map_id: str = Field(..., alias="mapId")
    map_description: str | None = Field(None, alias="mapDescription")
    position_initialized: bool = Field(True, alias="positionInitialized")
    deviation_range: float | None = Field(None, alias="deviationRange")

    model_config = {"populate_by_name": True}


class Velocity(BaseModel):
    vx: float | None = None
    vy: float | None = None
    omega: float | None = None


class BoundingBoxReference(BaseModel):
    x: float
    y: float
    theta: float
    layer_height: float | None = Field(None, alias="layerHeight")

    model_config = {"populate_by_name": True}


class LoadDimensions(BaseModel):
    length: float
    width: float
    height: float | None = None


class Load(BaseModel):
    load_id: str | None = Field(None, alias="loadId")
    load_type: str | None = Field(None, alias="loadType")
    load_position: str | None = Field(None, alias="loadPosition")
    bounding_box_reference: BoundingBoxReference | None = Field(
        None, alias="boundingBoxReference"
    )
    load_dimensions: LoadDimensions | None = Field(None, alias="loadDimensions")
    weight: float | None = None

    model_config = {"populate_by_name": True}


class ActionParameter(BaseModel):
    key: str
    value: Any


class Action(BaseModel):
    action_type: str = Field(..., alias="actionType")
    action_id: str = Field(..., alias="actionId")
    action_description: str | None = Field(None, alias="actionDescription")
    blocking_type: str = Field(..., alias="blockingType")  # NONE | SOFT | HARD
    action_parameters: list[ActionParameter] = Field(
        default_factory=list, alias="actionParameters"
    )

    model_config = {"populate_by_name": True}
