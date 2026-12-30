from typing import Literal, override

from aerobench.highlevel.autopilot import Autopilot
from numpy import float64
from numpy.typing import NDArray

class GcasAutopilot(Autopilot):
    def __init__(
        self,
        init_mode: Literal["standby", "roll", "pull", "waiting"] = ...,
        gain_str: Literal["old"] = ...,
        stdout: bool = ...,
    ): ...
    @override
    @property
    def mode(self) -> Literal["standby", "roll", "pull", "waiting"]: ...
    @override
    def get_u_ref(self, t: float, x_f16: NDArray[float64]) -> NDArray[float64]: ...
