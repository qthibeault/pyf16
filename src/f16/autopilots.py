"""F16 autopilot implementations."""

from aerobench.examples.gcas.gcas_autopilot import GcasAutopilot as GCAS
from aerobench.examples.straight_and_level.run import StraightAndLevelAutopilot as StraightLevel
from aerobench.examples.waypoint.waypoint_autopilot import WaypointAutopilot as Waypoint
from aerobench.highlevel.autopilot import Autopilot
from aerobench.highlevel.autopilot import FixedSpeedAutopilot as FixedSpeed

__all__ = [
    "GCAS",
    "Autopilot",
    "FixedSpeed",
    "StraightLevel",
    "Waypoint",
]
