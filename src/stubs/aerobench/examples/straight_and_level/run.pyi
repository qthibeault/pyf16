from typing import override

from aerobench.highlevel.autopilot import Autopilot
from numpy import float64
from numpy.typing import NDArray

class StraightAndLevelAutopilot(Autopilot):
    def __init__(self, init: NDArray[float64]): ...
    @override
    def get_u_ref(self, t: float, x_f16: NDArray[float64]) -> NDArray[float64]: ...
