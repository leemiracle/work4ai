<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_playground · page 8 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mujoco_playground/docs/robots.rst](mujoco_playground/docs/robots.rst)
- [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md](mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md)
- [pyproject.toml](pyproject.toml)
- [third_party/reaf_sim/README.md](third_party/reaf_sim/README.md)
- [third_party/reaf_sim/docs/changelog.rst](third_party/reaf_sim/docs/changelog.rst)
- [third_party/reaf_sim/docs/index.rst](third_party/reaf_sim/docs/index.rst)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout `mujoco_playground`. It serves as a comprehensive technical reference for developers and researchers navigating the architecture, environment suites, simulation backends, hardware drivers, and training pipelines.

---

## Architecture and Framework Core

### REAF
The Robotics Environment Authoring Framework, an overarching conceptual architecture used to design and structure modular robotics simulation environments with clean boundaries between environment setup, sensors, and task logic.
- **Code Reference:** Referenced as the foundational design paradigm in `third_party/reaf_sim/README.md` [third_party/reaf_sim/README.md:8-8]().

### reaf-sim
The vendored PyTorch-based simulation environment framework (`third_party/reaf_sim`) built on MuJoCo and MuJoCo Warp, providing batched execution and hardware-abstracted environment definitions.
- **Code Reference:** Declared as a local editable source dependency in `pyproject.toml` [pyproject.toml:152-152]().

### DeviceLayer
The hardware-abstraction layer (`DeviceLayer`) that wraps simulation mechanisms in an interface mirroring physical sensors and actuators, decoupling hardware I/O from high-level task logic.
- **Code Reference:** Defined via dataclasses in `third_party/reaf_sim/README.md` [third_party/reaf_sim/README.md:10-10]() and configured in `flat_scene.Environment` [third_party/reaf_sim/README.md:32-46]().

### TaskLayer
The task logic component responsible for defining the Markov Decision Process (MDP) terms, including action processing, observation construction, termination conditions, and functional rewards, without direct access to privileged simulation states.
- **Code Reference:** Described in `third_party/reaf_sim/README.md` [third_party/reaf_sim/README.md:10-10]().

### FeatureProducer
An abstract base class or component responsible for extracting raw intermediate features from sensor and device measurements before they are transformed into final policy observations.
- **Code Reference:** Implements lifecycle hooks like `on_step` and `on_begin_stepping` [third_party/reaf_sim/docs/changelog.rst:16-18]().

### ObsGroup
A structured configuration grouping observations into logical dictionaries or vector spaces (such as state, vision, or privileged observations) for policy consumption.
- **Code Reference:** Handled by observation adapters and functional pipelines in `third_party/reaf_sim`.

### nworld
The batch dimension representing the number of parallel simulation worlds executed simultaneously on the CPU or GPU device.
- **Code Reference:** Configured in `flat_scene.Sim` (e.g., `--overrides='{"nworld": 64}'`) [README.md:104-104]() and `third_party/reaf_sim/README.md` [third_party/reaf_sim/README.md:31-31]().

### xpu_device
The target execution compute device specifier (e.g., `"cuda:0"` or `"cpu"`) indicating where PyTorch tensors and MuJoCo Warp simulation buffers reside.
- **Code Reference:** Passed to the simulation configuration in `third_party/reaf_sim/README.md` [third_party/reaf_sim/README.md:31-31]().

### flat_scene
A high-level configuration API used to compose environments, simulation backends (`Sim`), device layers (`DeviceLayer`), and components into a unified build target (`build_env`).
- **Code Reference:** Imported from `reaf.simulation.torch` in `third_party/reaf_sim/README.md` [third_party/reaf_sim/README.md:23-49]().

### AutoResetMode
The execution policy governing how parallel environments reset upon termination (e.g., synchronous resetting vs. partial/asynchronous reset modes like `AutoResetMode.NO_SYNC`).
- **Code Reference:** Referenced in `third_party/reaf_sim/docs/changelog.rst` [third_party/reaf_sim/docs/changelog.rst:34-34]().

Sources:
- [pyproject.toml:152-152]()
- [README.md:104-104]()
- [third_party/reaf_sim/README.md:8-49]()
- [third_party/reaf_sim/docs/changelog.rst:16-34]()

---

## Natural Language to Code Entity Mapping (Architecture)

The following diagram associates high-level architecture concepts with their concrete code entities in `reaf-sim` and `mujoco_playground`.

```mermaid
graph TD
    NL_Framework["REAF / reaf-sim Framework"] --> CE_Framework["third_party/reaf_sim"]
    NL_DeviceLayer["Device Layer Abstraction"] --> CE_DeviceLayer["flat_scene.DeviceLayer"]
    NL_TaskLayer["Task MDP Logic"] --> CE_TaskLayer["reaf.simulation.torch.TaskLayer"]
    NL_FlatScene["Flat Scene API"] --> CE_FlatScene["flat_scene.build_env"]

    classDef default stroke:#000,fill:#fff;
```
Sources:
- [pyproject.toml:152-152]()
- [third_party/reaf_sim/README.md:8-49]()

---

## Simulation Backends and Visualization

### MuJoCo Warp
An accelerated physics simulation backend leveraging NVIDIA Warp kernels to run batched MuJoCo simulations efficiently on GPUs.
- **Code Reference:** Specified via `impl="warp"` in `flat_scene.Sim` [third_party/reaf_sim/README.md:31-31]() and declared in `pyproject.toml` [pyproject.toml:22-22]().

### MJX
The legacy JAX-accelerated MuJoCo backend utilized in the frozen `rss2025/` snapshot for JAX/Brax workflows.
- **Code Reference:** Maintained under the `rss2025/` directory [README.md:52-53]().

### OptiX backend
An optional high-performance ray-traced rendering backend using NVIDIA RTX GPU acceleration via `warp-optix` for camera devices.
- **Code Reference:** Enabled via `backend="optix"` in `CameraDevice` configurations [third_party/reaf_sim/docs/changelog.rst:7-9]().

### MuJoCo Studio
An interactive web-based and native viewer integration used for inspecting rollouts, rendering tactile plots, and visualizing active policies.
- **Code Reference:** Referenced in `README.md` [README.md:92-111]() and `third_party/reaf_sim/docs/changelog.rst` [third_party/reaf_sim/docs/changelog.rst:80-81]().

### rss2025
The frozen legacy snapshot containing original JAX/MJX environments and Brax training scripts.
- **Code Reference:** Located at `rss2025/` [README.md:52-53]() and excluded from modern pyproject test paths [pyproject.toml:235-239]().

Sources:
- [pyproject.toml:22-22]()
- [pyproject.toml:235-239]()
- [README.md:52-53]()
- [README.md:92-111]()
- [third_party/reaf_sim/README.md:31-31]()
- [third_party/reaf_sim/docs/changelog.rst:7-9]()
- [third_party/reaf_sim/docs/changelog.rst:80-81]()

---

## Actuators, Sensors, and State Dynamics

### set_const / SetConstLevel
A mechanism for tracking and updating constant simulation parameters or constraints across parallel model instances.
- **Code Reference:** Tracked via `SetConstLevel` handling in `TorchWrapper` and `ActuatorDevice` [README.md:8-10]().

### env_mask
A boolean tensor mask applied during environment steps or resets to distinguish active parallel worlds from those requiring default restoration or masking out.
- **Code Reference:** Used for default restoration and partial reset tracking in `third_party/reaf_sim`.

### MIMO actuator
Multi-Input Multi-Output actuator configurations (such as `<dcmotor>` specs) mapped directly through compiled MuJoCo models.
- **Code Reference:** Supported in `TorchWrapper` and `ActuatorDevice` [third_party/reaf_sim/docs/changelog.rst:83-84]().

### episodic bias
Domain randomization or sensor calibration offsets injected at the beginning of an episode to simulate real-world sensor drift or calibration inaccuracies.
- **Code Reference:** Utilized in tasks like `SO101PickCubeVision` [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md:75-76]().

### delay buffer
A temporal buffering mechanism in sensor processors that delays measurements to replicate hardware communication latencies.
- **Code Reference:** Implemented in stochastic substep measurement processors [third_party/reaf_sim/docs/changelog.rst:89-91]().

Sources:
- [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md:75-76]()
- [third_party/reaf_sim/docs/changelog.rst:83-91]()

---

## Robots and Hardware Integration

### SO-101
A 5-DoF plus gripper follower and leader arm robotic system equipped with a wrist camera, supported in both simulation and real hardware modes.
- **Code Reference:** Defined under `mujoco_playground/robots/so101` and documented in `mujoco_playground/docs/robots.rst` [mujoco_playground/docs/robots.rst:18-21]().

### YAM
The I2RT YAM Pro robotic arm, a 6-DoF plus gripper system operating over a SocketCAN / `gs_usb` bus with a RealSense wrist camera.
- **Code Reference:** Defined under `mujoco_playground/robots/yam` and documented in `mujoco_playground/docs/robots.rst` [mujoco_playground/docs/robots.rst:22-25]().

### Feetech
The servo bus driver stack and communication protocol used for controlling Feetech smart servos on robots like the SO-101.
- **Code Reference:** Declared as an optional dependency extra `feetech` in `pyproject.toml` [pyproject.toml:55-58]().

### I2RT
The hardware SDK provided by I2RT Robotics for communicating with high-performance DM-motor arms over CAN bus interfaces.
- **Code Reference:** Declared as an optional dependency extra `i2rt` in `pyproject.toml` [pyproject.toml:62-68]().

### sysid
System identification tooling that fits simulated joint dynamics and physical parameters to logged real-hardware trajectories using `mujoco.sysid`.
- **Code Reference:** Documented in `README.md` [README.md:15-15]() and located under `mujoco_playground/tasks/sysid` [README.md:36-39]().

Sources:
- [pyproject.toml:55-68]()
- [README.md:15-15]()
- [README.md:36-39]()
- [mujoco_playground/docs/robots.rst:18-25]()

---

## Natural Language to Code Entity Mapping (Hardware and Training)

The following diagram maps high-level hardware, logging, and training concepts to their corresponding package paths and modules.

```mermaid
graph TD
    NL_RSLRL["RSL-RL Training Stack"] --> CE_RSLRL["mujoco_playground.rl.rsl_rl"]
    NL_SO101["SO-101 Sim & Real Driver"] --> CE_SO101["mujoco_playground.robots.so101"]
    NL_YAM["YAM Hardware Driver"] --> CE_YAM["mujoco_playground.robots.yam"]
    NL_Sysid["System Identification"] --> CE_Sysid["mujoco_playground.tasks.sysid"]

    classDef default stroke:#000,fill:#fff;
```
Sources:
- [README.md:13-17]()
- [mujoco_playground/docs/robots.rst:18-25]()

---

## Training and Logging Stacks

### RSL-RL
The Robotics Systems Lab Reinforcement Learning library, providing PyTorch-based On-Policy PPO training and playback runners.
- **Code Reference:** Declared in `pyproject.toml` optional dependencies `rl` [pyproject.toml:31-36]() and invoked via training entrypoints [README.md:101-110]().

### MCAP
A modular container format for multimodal robotics data logging, used to store episodic telemetry from simulation and real-hardware deployments.
- **Code Reference:** Declared under the `real` optional dependencies extra via `safari-sdk` [pyproject.toml:39-42]() and logged during deployment [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md:82-84]().

### Rerun
An interactive visualization SDK used for replaying logged episodic MCAP files and inspecting spatial trajectory data locally.
- **Code Reference:** Included in the `real` optional dependency extra [pyproject.toml:39-42]() and invoked via `mujoco_playground.real.view_log` [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md:86-90]().

Sources:
- [pyproject.toml:31-42]()
- [README.md:101-110]()
- [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md:82-90]()