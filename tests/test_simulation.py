import inspect
import typing

import numpy as np
import pytest

from f16.autopilots import FixedSpeed
from f16.simulation import (
    DynamicsModel,
    ExtendedSimulator,
    Integrator,
    Result,
    Simulator,
    StateDict,
    TimedState,
    TimedStateExt,
    simulate,
)

TIMED_STATE_KEYS: typing.Final[set[str]] = set(inspect.get_annotations(TimedState).keys())
TIMED_EXT_STATE_KEYS: typing.Final[set[str]] = set(inspect.get_annotations(TimedStateExt).keys())


@pytest.fixture
def x0() -> StateDict:
    return {
        "air_speed": 540,
        "angle_attack": np.deg2rad(2.1215),
        "angle_sideslip": 0.,
        "angle_roll": -np.pi / 8,
        "angle_pitch": (-np.pi / 2) * 0.3,
        "angle_yaw": 0.,
        "rate_roll": 0.,
        "rate_pitch": 0.,
        "rate_yaw": 0.,
        "position_north": 0.,
        "position_east": 0.,
        "position_altitude": 1000,
        "power": 9,
    }


def test_simulator(x0: StateDict) -> None:
    sim = Simulator()

    assert sim.dynamics == DynamicsModel.MORELLI
    assert sim.integrator == Integrator.RK45
    assert sim.step_size == 1 / 30

    ap = FixedSpeed(setpoint=540.0, p_gain=0.5)
    result = sim.simulate(ap, x0, t_max=5.0)

    assert isinstance(result, Result)

    for state in result.states:
        assert set(state.keys()) == TIMED_STATE_KEYS
        assert state["time"] < 5.0


def test_simulator_ext(x0: StateDict) -> None:
    sim = ExtendedSimulator()

    assert sim.dynamics == DynamicsModel.MORELLI
    assert sim.integrator == Integrator.RK45
    assert sim.step_size == 1 / 30

    ap = FixedSpeed(setpoint=540.0, p_gain=0.5)
    result = sim.simulate(ap, x0, t_max=5.0)

    assert isinstance(result, Result)

    for state in result.states:
        assert set(state.keys()) == TIMED_EXT_STATE_KEYS
        assert state["time"] < 5.0


def test_simulate(x0: StateDict) -> None:
    ap = FixedSpeed(setpoint=540.0, p_gain=0.5)
    result = simulate(ap, x0, t_max=5.0)

    assert isinstance(result, Result)

    for state in result.states:
        assert set(state.keys()) == TIMED_STATE_KEYS
        assert state["time"] < 5.0


def test_simulate_ext(x0: StateDict) -> None:
    ap = FixedSpeed(setpoint=540.0, p_gain=0.5)
    result = simulate(ap, x0, t_max=5.0, extended=True)

    assert isinstance(result, Result)

    for state in result.states:
        assert set(state.keys()) == TIMED_EXT_STATE_KEYS
        assert state["time"] < 5.0


def test_stop_func() -> None:
    pass
