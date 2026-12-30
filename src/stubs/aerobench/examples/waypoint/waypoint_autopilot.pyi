from typing import Literal, override

from aerobench.highlevel.autopilot import Autopilot
from numpy import float64
from numpy.typing import NDArray

class WaypointAutopilot(Autopilot):
    def __init__(
        self,
        waypoints: list[tuple[float, float, float]],
        gain_str: Literal["old"] = ...,
        stdout: bool = ...,
    ): ...
    @override
    def get_u_ref(self, t: float, x_f16: NDArray[float64]) -> NDArray[float64]: ...
