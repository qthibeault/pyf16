from collections.abc import Callable, Iterable
from typing import Literal, TypedDict, overload

from numpy import float64
from numpy.typing import NDArray

from .highlevel.autopilot import Autopilot

class _ResultDict(TypedDict):
    runtime: float
    status: Literal["failed", "finished", "autopilot finished"]
    times: list[float]
    states: NDArray[float64]
    modes: list[str]
    u_list: list[NDArray[float64]]

class _ExtResultDict(_ResultDict):
    xd_list: list[NDArray[float64]]
    ps_list: list[float]
    Nz_list: list[float]
    Ny_r_list: list[float]

type _StopFunc = Callable[[float, NDArray[float64]], bool]

@overload
def run_f16_sim(
    initial_state: Iterable[float],
    tmax: float,
    ap: Autopilot,
    *,
    step: float = ...,
    extended_states: Literal[True],
    integrator_str: Literal["euler", "rk45"] = ...,
    v2_integrators: bool = ...,
    print_errors: bool = ...,
    custom_stop_func: _StopFunc | None = ...,
) -> _ExtResultDict:
    ...

@overload
def run_f16_sim(
    initial_state: Iterable[float],
    tmax: float,
    ap: Autopilot,
    *,
    step: float = ...,
    extended_states: Literal[False] = ...,
    integrator_str: Literal["euler", "rk45"] = ...,
    v2_integrators: bool = ...,
    print_errors: bool = ...,
    custom_stop_func: _StopFunc | None = ...,
) -> _ResultDict:
    ...
