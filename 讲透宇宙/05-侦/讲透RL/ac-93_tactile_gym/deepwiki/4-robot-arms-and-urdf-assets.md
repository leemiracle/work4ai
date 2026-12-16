<!-- source: DeepWiki mcp.deepwiki.com · repo ac-93/tactile_gym · page 4 Robot Arms and URDF Assets · fetched 2026-12-07 -->

# Robot Arms and URDF Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/demo_push_env.py](examples/demo_push_env.py)
- [tactile_gym/assets/robot_assets/mg400/digit/mg400_with_forward_digit.urdf](tactile_gym/assets/robot_assets/mg400/digit/mg400_with_forward_digit.urdf)
- [tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_right_angle_tactip.urdf](tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_right_angle_tactip.urdf)
- [tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_standard_tactip.urdf](tactile_gym/assets/robot_assets/mg400/tactip/mg400_with_standard_tactip.urdf)
- [tactile_gym/assets/robot_assets/ur5/digit/ur5_with_right_angle_digit.urdf](tactile_gym/assets/robot_assets/ur5/digit/ur5_with_right_angle_digit.urdf)
- [tactile_gym/assets/robot_assets/ur5/digitac/ur5_with_right_angle_digitac.urdf](tactile_gym/assets/robot_assets/ur5/digitac/ur5_with_right_angle_digitac.urdf)
- [tactile_gym/rl_envs/exploration/surface_follow/rest_poses.py](tactile_gym/rl_envs/exploration/surface_follow/rest_poses.py)
- [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py](tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py)

</details>



This section provides an overview of the robot arm implementations and the URDF asset library within Tactile-Gym 2.0. The framework supports multiple industrial and collaborative robots, each integrated with tactile sensors through a modular URDF composition system.

### Supported Robot Arms

Tactile-Gym 2.0 supports four primary robot arms, selected for their relevance in research and industrial tactile applications. These arms are configured in the environment via the `arm_type` key in the `env_modes` dictionary [examples/demo_push_env.py:26-28]().

| Robot Arm | Implementation File | Key Features |
| :--- | :--- | :--- |
| **UR5** | `ur5.py` | 6-DOF industrial cobot; standard benchmark for manipulation. |
| **MG400** | `mg400.py` | Desktop robot with a parallel-linkage mechanism and mimic joints [tactile_gym/rl_envs/exploration/surface_follow/rest_poses.py:153-156](). |
| **Franka Panda** | `franka_panda.py` | 7-DOF torque-controlled arm commonly used in RL. |
| **Kuka iiwa** | `kuka_iiwa.py` | 7-DOF redundant manipulator. |

Each arm utilizes a `rest_poses_dict` to define task-specific initial joint configurations based on the attached sensor and its orientation [tactile_gym/rl_envs/exploration/surface_follow/rest_poses.py:3-4]().

For detailed implementation specifics, including IK solvers and the MG400 Jacobian pipeline, see **[Supported Robot Arms: UR5, MG400, Franka Panda, Kuka iiwa](#4.1)**.

**Sources:** [examples/demo_push_env.py:25-28](), [tactile_gym/rl_envs/exploration/surface_follow/rest_poses.py:3-149]().

### URDF Composition and Sensor Attachment

Sensors are not treated as separate entities in the physics engine but are composed into a single unified URDF for each robot-sensor combination. This ensures kinematic consistency and simplifies collision handling. The system supports multiple attachment configurations: `standard`, `forward`, `right_angle`, and `mini_right_angle` [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py:6-80]().

#### Kinematic Chain Diagram
The following diagram illustrates how the `ee_link` (End Effector) of a robot is extended to the `tcp_link` (Tool Center Point) where the tactile sensor resides.

```mermaid
graph TD
    subgraph "Robot URDF Structure"
        A["base_link"] --> B["..."]
        B --> C["wrist_3_link / link4_1"]
        C --> D["ee_link"]
    end
    
    subgraph "Sensor Attachment"
        D --> E["sensor_adapter_link"]
        E --> F["sensor_body_link"]
        F --> G["tcp_link (Tactile Surface)"]
    end

    style G stroke-width:4px
```

For details on mesh choices and naming conventions, see **[URDF Composition: Robot-Sensor Assemblies](#4.2)**.

**Sources:** [tactile_gym/assets/robot_assets/ur5/digit/ur5_with_right_angle_digit.urdf:213-220](), [tactile_gym/rl_envs/nonprehensile_manipulation/object_push/rest_poses.py:6-19]().

### Simulation Assets Library

The repository contains a diverse library of URDF and STL assets used to construct training environments. These are loaded dynamically using `add_assets_path()`.

*   **Shared Assets:** Common environmental components like the `plane`, `table`, and `tray`.
*   **Edge Stimuli:** Procedural and static objects for exploration tasks, including `long_edge_flat`, `saddle`, and `clover`.
*   **Manipulation Objects:** Specifically for the `ObjectPushEnv`, including the `doraemon_bowl`, `green_cup`, and `pink_tea_box`.

#### Asset-to-Code Mapping
This diagram maps the physical asset categories to the environment configurations that utilize them.

```mermaid
graph LR
    subgraph "Asset Categories"
        OBJ["Object Assets"]
        EDGE["Edge/Surface Assets"]
        ROB["Robot URDFs"]
    end

    subgraph "Code Entities"
        PUSH["ObjectPushEnv"]
        FOLLOW["EdgeFollowEnv"]
        ARM["BaseRobotArm"]
    end

    OBJ -- "loaded by" --> PUSH
    EDGE -- "loaded by" --> FOLLOW
    ROB -- "instantiated by" --> ARM
```

For a full list of available objects and stimuli, see **[Simulation Assets: Environment Objects and Edge Stimuli](#4.3)**.

**Sources:** [examples/demo_push_env.py:57-63](), [tactile_gym/assets/robot_assets/mg400/digit/mg400_with_forward_digit.urdf:48-101]().

---

