"""RobotRegistry 단위 테스트."""
import pytest
from app.fleet.registry import RobotRegistry
from app.fleet.models import RobotConnectionStatus
from app.vda5050.state import Connection, ConnectionState, State, OperatingMode


MANUFACTURER = "TestMaker"
SERIAL = "AMR-001"

BASE_STATE = {
    "headerId": 1,
    "timestamp": "2026-04-06T00:00:00Z",
    "version": "3.0.0",
    "manufacturer": MANUFACTURER,
    "serialNumber": SERIAL,
    "orderId": "",
    "orderUpdateId": 0,
    "lastNodeId": "",
    "lastNodeSequenceId": 0,
    "driving": False,
    "operatingMode": "AUTOMATIC",
    "nodeStates": [],
    "edgeStates": [],
    "actionStates": [],
    "batteryState": {"batteryCharge": 90.0, "charging": False},
    "errors": [],
    "safetyState": {"eStop": "NONE", "fieldViolation": False},
}


@pytest.fixture
def registry():
    return RobotRegistry()


@pytest.mark.asyncio
async def test_on_state_registers_robot(registry, monkeypatch):
    # Redis 호출 모킹
    async def _noop(robot):
        pass
    monkeypatch.setattr(registry, "_persist_to_redis", _noop)

    state = State.model_validate(BASE_STATE)
    await registry.on_state(state)

    robot = registry.get(MANUFACTURER, SERIAL)
    assert robot is not None
    assert robot.battery_state.battery_charge == 90.0
    assert robot.driving is False


@pytest.mark.asyncio
async def test_on_connection_updates_status(registry):
    conn = Connection.model_validate({
        "headerId": 1,
        "timestamp": "2026-04-06T00:00:00Z",
        "version": "3.0.0",
        "manufacturer": MANUFACTURER,
        "serialNumber": SERIAL,
        "connectionState": "ONLINE",
    })
    await registry.on_connection(conn)

    robot = registry.get(MANUFACTURER, SERIAL)
    assert robot.connection_status == RobotConnectionStatus.ONLINE


def test_all_returns_registered_robots(registry):
    registry.get_or_create(MANUFACTURER, SERIAL)
    registry.get_or_create(MANUFACTURER, "AMR-002")
    assert len(registry.all()) == 2
