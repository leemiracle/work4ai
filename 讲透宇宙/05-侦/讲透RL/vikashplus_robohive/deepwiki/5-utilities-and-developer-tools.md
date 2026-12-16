<!-- source: DeepWiki mcp.deepwiki.com · repo vikashplus/robohive · page 5 Utilities and Developer Tools · fetched 2026-11-13 -->

# Utilities and Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/utils/examine_sim.py](robohive/utils/examine_sim.py)
- [robohive/utils/quat_math.py](robohive/utils/quat_math.py)

</details>



RoboHive provides a comprehensive suite of utility modules and developer-facing tools designed to simplify robot simulation, environment inspection, and mathematical modeling. These tools range from low-level kinematics solvers to high-level interactive visualization scripts.

This page serves as a high-level entry point for the utility ecosystem. For detailed technical specifications, refer to the child pages linked in each section.

## System Overview

The following diagram illustrates how the developer tools bridge the gap between high-level user commands and the underlying code entities.

### Developer Tooling Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Visualize Model"
        "Calculate IK"
        "Rotate Vector"
        "Record Rollout"
    end

    subgraph "Code Entity Space"
        "examine_sim.py"["examine_sim.py"]
        "quat_math.py"["quat_math.py"]
        "inverse_kinematics"["inverse_kinematics.py"]
        "examine_env.py"["examine_env.py"]
    end

    "Visualize Model" --> "examine_sim.py"
    "Calculate IK" --> "inverse_kinematics"
    "Rotate Vector" --> "quat_math.py"
    "Record Rollout" --> "examine_env.py"

    "examine_sim.py" --> "MjModel"["mujoco.MjModel"]
    "examine_sim.py" --> "MjData"["mujoco.MjData"]
    "quat_math.py" --> "euler2quat"["euler2quat()"]
    "quat_math.py" --> "mat2quat"["mat2quat()"]
```
**Sources:** [robohive/utils/examine_sim.py:11-25](), [robohive/utils/quat_math.py:71-144]()

---

## Math and Kinematics Utilities
The mathematical backbone of RoboHive resides in `quat_math.py` and associated kinematics modules. These utilities handle coordinate transformations, orientation representations, and trajectory generation.

*   **Quaternion Operations:** Robust implementations for converting between Euler angles, rotation matrices, and quaternions (e.g., `euler2quat` [robohive/utils/quat_math.py:71](), `mat2quat` [robohive/utils/quat_math.py:110]()).
*   **Kinematics:** Tools for computing velocities from quaternion differences (`quatDiff2Vel` [robohive/utils/quat_math.py:37]()) and inverse kinematics solvers to find joint positions (`qpos`) from site poses.
*   **Trajectory Generation:** Support for minimum-jerk trajectories and tensor-based operations for batch processing.

For details, see [Math and Kinematics Utilities (#5.1)].

**Sources:** [robohive/utils/quat_math.py:1-175]()

---

## Environment Inspection and Simulation Utilities
RoboHive includes several CLI tools to inspect models and verify environment behavior without writing custom scripts.

*   **`examine_sim.py`**: A standalone MuJoCo model viewer. It allows developers to load an XML model and either render forward kinematics by providing `qpos` or simulate dynamics by providing `ctrl` [robohive/utils/examine_sim.py:2-9](). It utilizes the native `mujoco.viewer` for interactive visualization [robohive/utils/examine_sim.py:25]().
*   **`examine_env.py`**: A powerful utility for rolling out policies in registered environments, checking observation spaces, and recording videos.
*   **XML Utilities**: Helpers for runtime MJCF manipulation, such as `reassign_parent` and parsing XML with comments preserved.

For details, see [Environment Inspection and Simulation Utilities (#5.2)].

**Sources:** [robohive/utils/examine_sim.py:1-37]()

---

## Tutorials and Interactive Examples
To facilitate rapid onboarding, RoboHive provides interactive notebooks and teleoperation scripts.

*   **Jupyter Tutorials:** Step-by-step guides covering environment registration, interaction loops, and the difference between proprioceptive and exteroceptive observations.
*   **Teleoperation:** Scripts for end-effector control (`ee_teleop`) using keyboard inputs or VR hardware like the Oculus Quest.
*   **Camera Rendering:** Utilities for debugging multi-camera setups and rendering specific views (`render_cams`).

For details, see [Tutorials and Interactive Examples (#5.3)].

---

## Utility Integration Flow
The following diagram demonstrates how utilities interact with the MuJoCo simulation lifecycle.

### Simulation and Utility Interaction
```mermaid
sequenceDiagram
    participant D as Developer (CLI)
    participant ES as examine_sim.py
    participant QM as quat_math.py
    participant MJ as MuJoCo Engine

    D->>ES: Provide XML + qpos/ctrl
    ES->>MJ: MjModel.from_xml_path()
    ES->>MJ: mj_forward() / mj_step()
    Note over ES, QM: Transformations
    ES->>QM: euler2quat(initial_pose)
    QM-->>ES: quat
    ES->>MJ: data.qpos[:] = quat
    MJ-->>ES: Rendered Frame
    ES->>D: Visual Feedback (Viewer)
```
**Sources:** [robohive/utils/examine_sim.py:21-35](), [robohive/utils/quat_math.py:71-87]()

---

