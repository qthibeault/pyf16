import logging
import math

from numpy import deg2rad

from f16 import simulate
from f16.autopilots import GCAS


def main() -> None:
    logging.basicConfig(level=logging.DEBUG)

    simulate(
        ap=GCAS(init_mode="roll", stdout=True),
        x0={
            "air_speed": 540.,
            "angle_attack": deg2rad(2.1215),
            "angle_sideslip": 0.,
            "angle_roll": -math.pi / 8,
            "angle_pitch": (-math.pi / 2) * 0.3,
            "angle_yaw": 0.,
            "rate_roll": 0.,
            "rate_pitch": 0.,
            "rate_yaw": 0.,
            "position_north": 0.,
            "position_east": 0.,
            "position_altitude": 1000.,
            "power": 9,
        },
        step_size=1 / 30,
        t_max=3.51,
    )


if __name__ == "__main__":
    main()
