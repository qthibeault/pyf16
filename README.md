# PyF16

This library is a wrapper around the [AeroBench] library written by Stanley Bak. The purpose of
this wrapper is to simplify/unify the simulation API and provide type annotations to help improve
the developer experience.

[AeroBench]: https://github.com/stanleybak/aerobenchvvpython

## Usage

This library exposes two APIs for creating and executing simulations. The class-oriented API allows
for the creation of `Simulator` instances, which can then be used to run simulations. The benefit of
this approach is to allow the separation of simulator and system configuration options. The
following is an example using this API:

```python
from f16.autopilots import FixedSpeed
from f16.simulation import DynamicsModel, Integrator, Simulator

sim = Simulator(Integrator.RK64, DynamicsModel.MORELLI, step_size=1/50)
res = sim.simulate(
    ap=FixedSpeed(set_point=580., p_gain=0.5),
    x0={
        "air_speed": 540.,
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
    },
    t_max=3.5,
)
```

The other API provided by this library is a functional interface that allows simulator and system
to be specified together. The benefit of this approach is that it is easier to setup and execute
simulations quickly. This API is used like so:

```python
import f16
import f16.autopilots as ap

res = f16.simulate(
    ap=ap.FixedSpeed(set_point=580., p_gain=0.5),
    x0={
        "air_speed": 540.,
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
    },
    integrator=f16.Integrator.RK45,
    dynamics=f16.Dynamics.MORELLI,
    step_size=1/50,
    t_max=3.5,
)
```

## Simulator Options

There are two simulator configuration options with discrete values. The first is the simulation
integration setting, which can be either `RK45` or `EULER`. This option configures the amount of
computation used in each integration step, with `RK45` doing more computation (and thus having more
precision) than `EULER`.

The second discrete simulator option is the dynamics model, which can be either `MORELLI` or
`STEVENS`. This option configures the amount of precision in the dynamics model when computing the
state of the aircraft. The `MORELLI` model is represented using differential equations, while the
`STEVENS` model is implemented using lookup tables. While the `MORELLI` model is more precise than
the `STEVENS` model, evaluating the differential equations requires more computational resources
than the lookup table.

There is a single real-valued simulator configuration option called `step_size` which controls the
size of the integration step used during simulation. A larger step size is less precise than a
smaller step size since larger step sizes fail to capture small, rapid state changes, but will incur
less computational cost since fewer steps will be evaluated in a given interval.

## System Options

The first of two primary system configuration options is the autopilot implementation which is used
to control the aircraft. Autopilot implementations must satisfy the `Autopilot` protocol, which
has a single required method `get_u_ref` which returns the signal reference values for the a given
time and state. The *AeroBench* library provided the following autopilot implementations:

- `FixedSpeed(set_point: float, p_gain: float)`
- `StraightAndLevel(init: StateVec)`
- `Waypoint(waypoints: list[tuple[float, float, float]])`
- `GCAS(init_mode: str)`

The second primary system configuration option is the initial system state, which is specified as
a dictionary with the following keys:

```python
x0 = {
    "air_speed": 540.,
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
```

The simulation time horizon can be specified as a floating point value, and will terminate the
simulation when the simulation clock time exceeded the given value.

Finally, the stopping criteria for a simulation can be customized by provided a function of the form
`def stop_func(t: float, x: StateDict) -> bool: ...`, which will be evaluated every integration
step. If the function returns true, the simulation will be terminated. If no function is supplied,
then the stopping criteria is specified by the autopilot implementation.
