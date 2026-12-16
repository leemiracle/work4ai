<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_playground · page 3 Robots and Hardware Integration · fetched 2026-11-22 -->

# Robots and Hardware Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/docs/robots.rst](mujoco_playground/docs/robots.rst)
- [mujoco_playground/robots/yam/sim/constant.py](mujoco_playground/robots/yam/sim/constant.py)
- [mujoco_playground/robots/yam/sim/scene.py](mujoco_playground/robots/yam/sim/scene.py)
- [mujoco_playground/robots/yam/sim/scene_test.py](mujoco_playground/robots/yam/sim/scene_test.py)
- [mujoco_playground/tasks/agentic/tabletop_v0/embodiment.py](mujoco_playground/tasks/agentic/tabletop_v0/embodiment.py)
- [third_party/reaf_sim/README.md](third_party/reaf_sim/README.md)
- [third_party/reaf_sim/docs/index.rst](third_party/reaf_sim/docs/index.rst)

</details>



This page provides an overview of the supported robotic platforms in `mujoco_playground` (including the SO-101, I2RT YAM, Trossen WXAI, and Unitree G1) and details how simulation definitions mirror physical hardware drivers to enable robust sim-to-real transfer. 

For deep technical details, configuration files, and implementation specifics, refer to the child pages:
- [Simulated Robot Definitions](#3.1)
- [Real Hardware Drivers and Calibration](#3.2)
- [Episode Logging and Rerun Visualization](#3.3)

Sources: `mujoco_playground/docs/robots.rst`(), `third_party/reaf_sim/README.md`()

---

## Supported Robots Overview

`mujoco_playground` supports multiple robotic architectures spanning tabletop manipulation arms and full humanoid systems. Each robot package under `mujoco_playground/robots/<robot>/` provides a simulation package (`sim/`) and, where applicable, a hardware driver package (`real/`) that share consistent joint naming conventions, actuator parameters, and control interfaces.

```mermaid
graph TD
    sub5["Robots and Hardware Integration"] --> R1["SO-101 Arm\nmujoco_playground/robots/so101"]
    sub5 --> R2["I2RT YAM Pro\nmujoco_playground/robots/yam"]
    sub5 --> R3["Trossen WXAI\nmujoco_playground/robots/trossen_wxai"]
    sub5 --> R4["Unitree G1\nmujoco_playground/robots/unitree_g1"]

    R1 --> S1["sim/ (SO101Follower)"]
    R1 --> Real1["real/ (Feetech bus)"]

    R2 --> S2["sim/ (YamFollower)"]
    R2 --> Real2["real/ (I2RT/gs_usb CAN)"]

    R3 --> S3["sim/ (WXAI Scene)"]
    R4 --> S4["sim/ (G1 Humanoid)"]
```
Sources: `mujoco_playground/docs/robots.rst`(), `mujoco_playground/tasks/agentic/tabletop_v0/embodiment.py`()

The supported platforms include:
- **SO-101** (`robots/so101`): A 5-DoF plus gripper follower and leader arm setup equipped with a wrist camera, driven via Feetech serial buses.
- **I2RT YAM Pro** (`robots/yam`): A 6-DoF plus gripper industrial tabletop arm communicating over CAN (`gs_usb`) using I2RT SDK protocols.
- **Trossen WXAI** (`robots/trossen_wxai`): A 6-DoF plus gripper tabletop manipulation arm configured for simulation-based policy training.
- **Unitree G1** (`robots/unitree_g1`): A 29-DoF humanoid robot utilized primarily for whole-body motion tracking tasks in simulation.

Sources: `mujoco_playground/docs/robots.rst`(), `mujoco_playground/tasks/agentic/tabletop_v0/embodiment.py`()

---

## Mirroring Simulation and Real Hardware Drivers

To achieve zero-shot sim-to-real deployment, simulation definitions are structured to mirror physical hardware characteristics. The `DeviceLayer` abstraction layer provided by `reaf-sim` wraps the MuJoCo simulation state to match the exact interfaces presented by real physical drivers.

```mermaid
graph LR
    subgraph "Simulation Space"
        SModel["MjSpec / MjModel\nmujoco_playground/robots/yam/sim/scene.py"]
        SimDev["ActuatorDevice\nthird_party/reaf_sim"]
    end

    subgraph "Hardware Abstraction"
        DL["DeviceLayer\nthird_party/reaf_sim"]
    end

    subgraph "Real Hardware"
        Driver["Hardware Driver SDK\nmujoco_playground/robots/yam/real/"]
        Bus["Physical Bus / CAN / USB"]
    end

    SModel --> SimDev
    SimDev --> DL
    Driver --> DL
    Driver --> Bus
```
Sources: `third_party/reaf_sim/README.md`(), `mujoco_playground/robots/yam/sim/scene.py`()

Physical parameters such as reflected rotor inertia (`ARMATURE`), Coulomb friction (`FRICTIONLOSS`), position servo stiffness (`STIFFNESS`), and damping (`DAMPING`) are identified on physical hardware and injected directly into the MuJoCo model definitions. For example, the YAM Pro simulation configuration overrides default Menagerie parameters with values identified from closed-loop hardware tests.

Sources: `mujoco_playground/robots/yam/sim/constant.py`(), `mujoco_playground/robots/yam/sim/scene.py`()

---

## Child Pages

For detailed documentation on specific subsystems, consult the following child pages:

1. **[Simulated Robot Definitions](#3.1)** — Covers `robots/*/sim` packages, scene builders, constants, and device maps for SO-101, YAM, Trossen WXAI, and G1, along with asset loading via `mujoco_playground.asset` and `_src/sim/asset_loader.py`.
2. **[Real Hardware Drivers and Calibration](#3.2)** — Covers `robots/*/real` drivers (Feetech bus for SO-101, I2RT/gs_usb CAN for YAM), hardware discovery utilities (`find_port`, `find_opencv_camera`, `get_ports`), and `.local` JSON calibration files.
3. **[Episode Logging and Rerun Visualization](#3.3)** — Covers MCAP episodic logging via the `safari-sdk`, trajectory replay in Rerun using `mujoco_playground.real.view_log`, and common utilities in `_src/real/common`.

Sources: `mujoco_playground/docs/robots.rst`(), `mujoco_playground/tasks/agentic/tabletop_v0/embodiment.py`()

---

