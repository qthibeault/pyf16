from __future__ import annotations

import numpy as np
import numpy.testing
import numpy.typing
import pytest

from f16.simulation import StateDict, state_to_vec, vec_to_state

type Vec = numpy.typing.NDArray[np.float64]


@pytest.fixture
def vec() -> Vec:
    alpha = np.deg2rad(2.1215) # Trim Angle of Attack (rad)
    beta = 0                # Side slip angle (rad)
    alt = 1000        # altitude (ft)
    vt = 540          # initial velocity (ft/sec)
    phi = -np.pi / 8           # Roll angle from wings level (rad)
    theta = (-np.pi / 2) * 0.3         # Pitch angle from nose level (rad)
    psi = 0   # Yaw angle from North (rad)
    pow = 9 # engine power level (0-10)

    return np.array([vt, alpha, beta, phi, theta, psi, 0, 0, 0, 0, 0, alt, pow], dtype=np.float64)


@pytest.fixture
def state() -> StateDict:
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


def test_convert(vec: Vec, state: StateDict) -> None:
    assert vec_to_state(vec) == state
    assert vec_to_state(state_to_vec(state)) == state

    numpy.testing.assert_equal(state_to_vec(state), vec)
    numpy.testing.assert_equal(state_to_vec(vec_to_state(vec)), vec)
