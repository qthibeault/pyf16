"""Initialize and execute F16 simulations."""

from __future__ import annotations

import abc
import enum
import logging
import typing

if typing.TYPE_CHECKING:
    from collections.abc import Callable

import aerobench.run_f16_sim as f16sim
import attrs
import numpy as np
import pandas as pd
import typing_extensions

if typing.TYPE_CHECKING:
    from numpy.typing import NDArray

from .autopilots import Autopilot
from .logging import streams_to_logger

DEFAULT_TMAX: typing.Final[float] = 3.5
DEFAULT_STEP: typing.Final[float] = 1 / 30

_logger = logging.getLogger("pyf16.simulation")


class Integrator(enum.StrEnum):
    """F16 simulation integration method.

    `EULER` is a 1st-order integration method that does not consider any higher-order derivatives.
    `RK45` is the [Runge-Kutta] 5(4) integration method, which used 4th and 5th order derivatives to
    improve performance at the cost of additional computation.

    This enum implements the `<` (less-than) operator to define a total ordering based on the
    computational precision. Thus, `EULER` < `RK45`.

    [Runge-Kutta]: https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.RK45.html
    """

    EULER = "euler"
    RK45 = "rk45"

    @typing.override
    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Integrator):
            return NotImplemented

        return self is Integrator.EULER and other is Integrator.RK45

    @typing.override
    def __gt__(self, other: object) -> bool:
        if not isinstance(other, Integrator):
            return NotImplemented

        return self is Integrator.RK45 and other is Integrator.EULER


class DynamicsModel(enum.StrEnum):
    """F16 simulation dynamics model.

    `STEVENS` is a lookup-table based method, which has less precision but evaluates quickly.
    `MORELLI` is a differential-equation based method which has more precision but requires
    additional computation.

    This enum implements the `<` (less-than) operator to define a total ordering based on the
    precision of the model. Thus, `STEVENS` < `MORELLI`.
    """

    STEVENS = "stevens"
    MORELLI = "morelli"

    @typing.override
    def __lt__(self, other: object) -> bool:
        if not isinstance(other, DynamicsModel):
            return NotImplemented

        return self is DynamicsModel.STEVENS and other is DynamicsModel.MORELLI

    @typing.override
    def __gt__(self, other: object) -> bool:
        if not isinstance(other, DynamicsModel):
            return NotImplemented

        return self is DynamicsModel.MORELLI and other is DynamicsModel.STEVENS


class _StateDict(typing_extensions.TypedDict):
    air_speed: float
    angle_attack: float
    angle_sideslip: float
    angle_roll: float
    angle_pitch: float
    angle_yaw: float
    rate_roll: float
    rate_pitch: float
    rate_yaw: float
    position_north: float
    position_east: float
    position_altitude: float
    power: float


class StateDict(_StateDict, closed=True):
    pass


class _TimedState(_StateDict):
    time: float
    mode: str


class TimedState(_TimedState, closed=True):
    pass


class _TimedStateExt(_TimedState):
    throttle: float
    elevator: float
    aileron: float
    rudder: float


class TimedStateExt(_TimedStateExt, closed=True):
    pass


StateType = typing.TypeVar("StateType", TimedState, TimedStateExt)


@attrs.define()
class Result[StateType]:
    """F16 simulation output.

    Simulation states can either be a `TimedState` or `TimedStateExt`.

    Properties:
        states: Sequence of simulation states containing the sim time and system information
        runtime: Total execution time for the simulation
    """

    states: list[StateType]
    runtime: float

    def as_dataframe(self) -> pd.DataFrame:
        """Convert result to a [Pandas] dataframe.

        [Pandas]: https://pandas.pydata.org/docs/user_guide/dsintro.html#dataframe
        """
        return pd.DataFrame(self.states)


class StopFunc(typing.Protocol):
    def __call__(self, time: float, state: StateDict, /) -> bool: ...


def _wrap_stop_func(func: StopFunc | None) -> Callable[[float, NDArray[np.float64]], bool] | None:
    if func is None:
        return None

    return lambda t, s: func(t, vec_to_state(s))


@attrs.define()
class _Simulator[StateType]:
    integrator: Integrator = attrs.field(default=Integrator.RK45)
    dynamics: DynamicsModel = attrs.field(default=DynamicsModel.MORELLI)
    step_size: float = attrs.field(default=DEFAULT_STEP, kw_only=True)

    @abc.abstractmethod
    def simulate(
        self,
        ap: Autopilot,
        x0: StateDict,
        *,
        t_max: float = DEFAULT_TMAX,
        stop_func: StopFunc | None = None,
    ) -> Result[StateType]:
        raise NotImplementedError()


@attrs.define()
class Simulator(_Simulator[TimedState]):
    """Basic F16 simulator that produces simple state information.

    Args:
        integrator: The integration method to use for evaluating the system dynamics.
        dynamics: The dynamics model to use for the flight model.
        step_size: The size of the integration step to use during integration.
    """

    @typing.override
    def simulate(
        self,
        ap: Autopilot,
        x0: StateDict,
        *,
        t_max: float = DEFAULT_TMAX,
        stop_func: StopFunc | None = None,
    ) -> Result[TimedState]:
        _logger.debug("F16 extended states disabled")
        _logger.debug("F16 integrator: %s", self.integrator.value)
        _logger.debug("F16 dynamics model: %s", self.dynamics.value)
        _logger.debug("F16 Initial State: %s", x0)

        ap.llc.model_str = self.dynamics.value

        with streams_to_logger(_logger, stdout=True, stderr=False):
            result = f16sim.run_f16_sim(
                initial_state=state_to_vec(x0),
                tmax=t_max,
                ap=ap,
                step=self.step_size,
                integrator_str=self.integrator.value,
                extended_states=False,
                custom_stop_func=_wrap_stop_func(stop_func),
            )

        states = (vec_to_state(row) for row in result["states"])
        rows = zip(result["times"], states, result["modes"], strict=True)
        timed_states = [
            TimedState(time=time, mode=mode, **state) for time, state, mode in rows
        ]

        return Result(timed_states, result["runtime"])


@attrs.define()
class ExtendedSimulator(_Simulator[TimedStateExt]):
    """F16 simulator that produces extended state information.

    Args:
        integrator: The integration method to use for evaluating the system dynamics.
        dynamics: The dynamics model to use for the flight model.
        step_size: The size of the integration step to use during integration.
    """

    @typing.override
    def simulate(
        self,
        ap: Autopilot,
        x0: StateDict,
        *,
        t_max: float = DEFAULT_TMAX,
        stop_func: StopFunc | None = None,
    ) -> Result[TimedStateExt]:
        _logger.debug("F16 extended states enabled")
        _logger.debug("F16 integrator: %s", self.integrator.value)
        _logger.debug("F16 dynamics model: %s", self.dynamics.value)
        _logger.debug("F16 Initial State: %s", x0)

        ap.llc.model_str = self.dynamics.value

        with streams_to_logger(_logger, stdout=True, stderr=False):
            result = f16sim.run_f16_sim(
                initial_state=state_to_vec(x0),
                tmax=t_max,
                ap=ap,
                step=self.step_size,
                integrator_str=self.integrator.value,
                extended_states=True,
                custom_stop_func=_wrap_stop_func(stop_func),
            )

        states = (vec_to_state(row) for row in result["states"])
        rows = zip(result["times"], states, result["modes"], result['u_list'], strict=True)
        timed_states = [
            TimedStateExt(
                time=time,
                mode=mode,
                throttle=signals[0],
                elevator=signals[1],
                aileron=signals[2],
                rudder=signals[3],
                **state,
             )
            for time, state, mode, signals in rows
        ]

        return Result(timed_states, result["runtime"])


def vec_to_state(vec: NDArray[np.float64]) -> StateDict:
    """Convert a state vector into a fixed-key dictionary.

    The state vector must be 1-dimensional and must contain at least 13 elements.

    Args:
        vec: The system state as a 1-D NumPy array

    Returns:
        A dictionary with the state values assigned to their corresponding keys

    Raises:
        ValueError: If the state vector is improperly constructed
    """

    if vec.ndim != 1:
        raise ValueError("State vector must be 1-dimensional")

    if vec.shape[0] < 13:
        raise ValueError(
            f"State vector must contain at least 13 elements. Got {vec.shape[0]}."
        )

    converted: list[float] = vec.astype(np.float64).tolist()

    # x[0] = air speed, VT    (ft/sec)
    # x[1] = angle of attack, alpha  (rad)
    # x[2] = angle of sideslip, beta (rad)
    # x[3] = roll angle, phi  (rad)
    # x[4] = pitch angle, theta  (rad)
    # x[5] = yaw angle, psi  (rad)
    # x[6] = roll rate, P  (rad/sec)
    # x[7] = pitch rate, Q  (rad/sec)
    # x[8] = yaw rate, R  (rad/sec)
    # x[9] = northward horizontal displacement, pn  (feet)
    # x[10] = eastward horizontal displacement, pe  (feet)
    # x[11] = altitude, h  (feet)
    # x[12] = engine thrust dynamics lag state, pow
    return {
        "air_speed": converted[0],
        "angle_attack": converted[1],
        "angle_sideslip": converted[2],
        "angle_roll": converted[3],
        "angle_pitch": converted[4],
        "angle_yaw": converted[5],
        "rate_roll": converted[6],
        "rate_pitch": converted[7],
        "rate_yaw": converted[8],
        "position_north": converted[9],
        "position_east": converted[10],
        "position_altitude": converted[11],
        "power": converted[12],
    }


def state_to_vec(state: StateDict) -> NDArray[np.float64]:
    """Convert a dictionary of state values into a 1-D NumPy array."""

    elements = [
        state["air_speed"],
        state["angle_attack"],
        state["angle_sideslip"],
        state["angle_roll"],
        state["angle_pitch"],
        state["angle_yaw"],
        state["rate_roll"],
        state["rate_pitch"],
        state["rate_yaw"],
        state["position_north"],
        state["position_east"],
        state["position_altitude"],
        state["power"],
    ]

    return np.array(elements, dtype=np.float64)


@typing_extensions.overload
def simulate(
    ap: Autopilot,
    x0: StateDict,
    integrator: Integrator = ...,
    dynamics: DynamicsModel = ...,
    *,
    extended: typing.Literal[True],
    step_size: float = ...,
    t_max: float = ...,
    stop_func: StopFunc | None = ...,
) -> Result[TimedStateExt]: ...


@typing_extensions.overload
def simulate(
    ap: Autopilot,
    x0: StateDict,
    integrator: Integrator = ...,
    dynamics: DynamicsModel = ...,
    *,
    extended: typing.Literal[False] = ...,
    step_size: float = ...,
    t_max: float = ...,
    stop_func: StopFunc | None = ...,
) -> Result[TimedState]: ...


def simulate(
    ap: Autopilot,
    x0: StateDict,
    integrator: Integrator = Integrator.RK45,
    dynamics: DynamicsModel = DynamicsModel.MORELLI,
    *,
    extended: bool = False,
    step_size: float = DEFAULT_STEP,
    t_max: float = DEFAULT_TMAX,
    stop_func: StopFunc | None = None,
) -> Result[TimedStateExt] | Result[TimedState]:
    """Run a F16 simulation using the system and simulator configurations.

    Args:
        ap: The autopilot to use for aircraft control
        x0: The initial state of the aircraft
        integrator: The integration method to use for simulation
        dynamics: The dynamics model to use for simulation
        extended: Return additional state information after simulation
        step_size: The size of the integration step to use for simulation
        t_max: Time limit of the simulation
        stop_func: Optional stopping criteria to use instead of autopilot

    Returns:
        A result object containing a sequence of `TimedState` values if extended is `False`, or
        `TimedStateExt` values if extended is `True`.
    """

    if not extended:
        sys = Simulator(integrator, dynamics, step_size=step_size)
    else:
        sys = ExtendedSimulator(integrator, dynamics, step_size=step_size)

    return sys.simulate(ap, x0, t_max=t_max, stop_func=stop_func)
