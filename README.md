# Swarm Robotics Framework

This repository is a modular swarm robotics framework built to support three stages with one shared control core:

- 2D simulation today
- 3D simulation later
- real robot deployment later

The current working frontend is a pygame-based 2D simulator, but the repository is now organized so the swarm logic is reusable outside pygame.

**High-Level Architecture**

The design separates the system into layers:

- `core/`: engine-agnostic boid state, force computation, swarm management, config, and vector math
- `behaviors/`: higher-level steering and coordination behaviors such as arrival, target follow, formation, and obstacle avoidance
- `shapes/`: formation target generators such as circle, line, and custom freehand shapes
- `sim_2d/`: pygame-only runtime, rendering, and input handling
- `sim_3d/`: placeholder seam for a future PyBullet or Webots backend
- `hardware/`: placeholder seam for Raspberry Pi and Arduino deployment
- `vision/`: placeholder seam for camera-based localization
- `communication/`: shared protocol/message definitions

This keeps the control logic portable. Rendering, input, robot I/O, and future 3D backends can change without rewriting the swarm rules.

**Repository Layout**

```text
swarm_system/
|-- core/
|   |-- boid.py
|   |-- forces.py
|   |-- swarm.py
|   |-- config.py
|   `-- utils.py
|-- behaviors/
|   |-- target_follow.py
|   |-- formation.py
|   |-- arrival.py
|   `-- obstacle_avoidance.py
|-- shapes/
|   |-- circle.py
|   |-- line.py
|   `-- custom_shape.py
|-- sim_2d/
|   |-- main.py
|   |-- renderer.py
|   `-- input_handler.py
|-- sim_3d/
|   |-- main.py
|   `-- renderer.py
|-- hardware/
|   |-- pi_controller/
|   |   |-- main.py
|   |   |-- communication.py
|   |   `-- swarm_controller.py
|   `-- arduino/
|       |-- motor_control.ino
|       `-- communication.ino
|-- vision/
|   |-- tracker.py
|   `-- calibration.py
|-- communication/
|   `-- protocol.py
`-- tests/
tests/
main.py
requirements.txt
README.md
```

**Current Functionality**

The 2D simulator currently supports:

- boid agents with position, velocity, acceleration, and target state
- force-based swarm behavior using separation, alignment, cohesion, target seeking, obstacle avoidance, and wall avoidance
- arrival logic so boids slow down and stop near assigned targets
- formation modes including single target, circle, line, and drawn/freehand shapes
- cursor follow and click-to-target interaction
- obstacle creation and erasing in the 2D scene
- hardware-ready control export through `Swarm.compute_control_commands()`

**Core Design Rules**

- `swarm_system/core` does not depend on `pygame`, `pybullet`, Webots, or robot libraries
- vector math uses a shared `Vector` abstraction so 2D code can extend to 3D with minimal structural change
- swarm outputs are exposed as speed, heading, and velocity tuples for future robot control
- all primary parameters are centralized in [swarm_system/core/config.py](d:/Machine_Learning_projects/RL_Projects/BOIDS/swarm_system/core/config.py)
- rendering is pluggable and isolated from swarm logic

**How The Swarm Works**

Each boid applies local steering rules:

- separation: move away from close neighbors
- alignment: steer toward the average local velocity
- cohesion: steer toward the local group center
- target steering: move toward assigned targets or formation points
- obstacle avoidance: steer away from nearby circular obstacles
- wall avoidance: steer away from boundaries before contact

Each frame:

1. neighbors are queried using a spatial hash
2. forces are computed and weighted
3. acceleration updates velocity
4. damping and speed limits are applied
5. position is integrated
6. wall bounce constraints are enforced

This keeps the logic close to the existing behavior while making the code reusable for future backends.

**Run**

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the 2D simulator from the repo root:

```bash
python main.py
```

Equivalent module entry point:

```bash
python -m swarm_system.sim_2d.main
```

**Controls**

- `Left click`: assign target, draw a freehand shape, or edit an obstacle depending on mode
- `M`: follow cursor mode
- `D`: toggle target debug lines
- `Space`: pause or resume
- `R`: reset the swarm
- `0`: single target mode
- `1`: circle formation
- `2`: line formation
- `3`: drawn formation mode
- `O`: add obstacle mode
- `E`: erase obstacle mode
- `N`: return to normal input mode
- `Esc`: quit

**Where To Extend Next**

- add a 3D renderer/runtime behind `swarm_system/sim_3d/`
- connect visual localization in `swarm_system/vision/`
- translate `compute_control_commands()` into motor commands on Raspberry Pi and Arduino
- add tests around formation assignment, force behavior, and command generation
