"""VDA5050 메시지 스키마 파싱 단위 테스트."""
import json
import pytest
from app.vda5050.state import State, Connection, ConnectionState, OperatingMode
from app.vda5050.order import Order


STATE_PAYLOAD = {
    "headerId": 1,
    "timestamp": "2026-04-06T00:00:00Z",
    "version": "3.0.0",
    "manufacturer": "TestMaker",
    "serialNumber": "AMR-001",
    "orderId": "order-abc",
    "orderUpdateId": 0,
    "lastNodeId": "node-1",
    "lastNodeSequenceId": 0,
    "driving": True,
    "operatingMode": "AUTOMATIC",
    "nodeStates": [],
    "edgeStates": [],
    "actionStates": [],
    "batteryState": {
        "batteryCharge": 80.0,
        "charging": False,
    },
    "errors": [],
    "safetyState": {
        "eStop": "NONE",
        "fieldViolation": False,
    },
}


def test_state_parse():
    state = State.model_validate(STATE_PAYLOAD)
    assert state.manufacturer == "TestMaker"
    assert state.serial_number == "AMR-001"
    assert state.driving is True
    assert state.operating_mode == OperatingMode.AUTOMATIC
    assert state.battery_state.battery_charge == 80.0


def test_state_no_fatal_error():
    state = State.model_validate(STATE_PAYLOAD)
    assert state.has_fatal_error is False


def test_connection_parse():
    payload = {
        "headerId": 1,
        "timestamp": "2026-04-06T00:00:00Z",
        "version": "3.0.0",
        "manufacturer": "TestMaker",
        "serialNumber": "AMR-001",
        "connectionState": "ONLINE",
    }
    conn = Connection.model_validate(payload)
    assert conn.connection_state == ConnectionState.ONLINE


ORDER_PAYLOAD = {
    "headerId": 0,
    "timestamp": "2026-04-06T00:00:00Z",
    "version": "3.0.0",
    "manufacturer": "TestMaker",
    "serialNumber": "AMR-001",
    "orderId": "order-xyz",
    "orderUpdateId": 0,
    "nodes": [
        {
            "nodeId": "n1",
            "sequenceId": 0,
            "released": True,
            "nodePosition": {"x": 1.0, "y": 2.0, "mapId": "map-1"},
            "actions": [],
        }
    ],
    "edges": [],
}


def test_order_parse():
    order = Order.model_validate(ORDER_PAYLOAD)
    assert order.order_id == "order-xyz"
    assert len(order.nodes) == 1
    assert order.nodes[0].node_id == "n1"


def test_order_serialise_roundtrip():
    order = Order.model_validate(ORDER_PAYLOAD)
    dumped = json.loads(order.model_dump_json(by_alias=True, exclude_none=True))
    assert dumped["orderId"] == "order-xyz"
    assert dumped["nodes"][0]["nodeId"] == "n1"
