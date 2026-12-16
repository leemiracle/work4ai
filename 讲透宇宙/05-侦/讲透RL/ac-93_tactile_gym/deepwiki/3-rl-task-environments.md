<!-- source: DeepWiki mcp.deepwiki.com · repo ac-93/tactile_gym · page 3 RL Task Environments · fetched 2026-12-07 -->

# RL Task Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/readme_videos/sim_ur5_digit_surf.gif](docs/readme_videos/sim_ur5_digit_surf.gif)
- [docs/readme_videos/sim_ur5_digitac_balance.gif](docs/readme_videos/sim_ur5_digitac_balance.gif)
- [tactile_gym/rl_envs/__init__.py](tactile_gym/rl_envs/__init__.py)
- [tactile_gym/sb3_helpers/params/__init__.py](tactile_gym/sb3_helpers/params/__init__.py)

</details>



The `tactile_gym` suite provides a collection of [OpenAI Gym](https://github.com/openai/gym) environments designed for Reinforcement Learning (RL) with high-resolution tactile sensors. These environments are categorized into two primary task families: **Exploration** (following edges or surfaces) and **Nonprehensile Manipulation** (interacting with objects without grasping).

All environments are registered via `gym.make()` and support various observation modes, including oracle (state-based), tactile (image-based), and visual.

### Registered Environments and Versioning

Environments are registered in `tactile_gym/rl_envs/__init__.py` [tactile_gym/rl_envs/__init__.py:1-42](). Each environment is mapped to a specific entry point and follows a versioning convention (e.g., `-v0`, `-v1`, `-v2`) to distinguish between task complexities or robot-specific configurations.

| Task Family | Env ID | Entry Point Class |
| :--- | :--- | :--- |
| **Exploration** | `edge_follow-v0` | `EdgeFollowEnv` |
| **Exploration** | `surface_follow-v0` | `SurfaceFollowAutoEnv` |
| **Exploration** | `surface_follow-v1` | `SurfaceFollowGoalEnv` |
| **Exploration** | `surface_follow-v2` | `SurfaceFollowVertEnv` |
| **Manipulation** | `object_push-v0` | `ObjectPushEnv` |
| **Manipulation** | `object_roll-v0` | `ObjectRollEnv` |
| **Manipulation** | `object_balance-v0` | `ObjectBalanceEnv` |

**Sources:** [tactile_gym/rl_envs/__init__.py:1-42](), [README.md:79-105]()

---

### Task Family: Exploration

Exploration environments focus on the robot's ability to navigate unknown geometries using tactile feedback. These tasks often involve procedurally generated surfaces or edges.

*   **Edge Follow:** The agent must traverse a randomly oriented edge while keeping it centered on the sensor [README.md:101-101]().
*   **Surface Follow:** The agent maintains a specific penetration depth and normal orientation against a complex terrain generated via OpenSimplex noise [README.md:102-104]().

For implementation details on heightfield generation and surface normal calculations, see **[Exploration Environments: Edge Follow and Surface Follow](#3.1)**.

**Sources:** [README.md:101-104](), [tactile_gym/rl_envs/__init__.py:3-21]()

---

### Task Family: Nonprehensile Manipulation

Manipulation environments involve interacting with dynamic objects. These tasks require the agent to manage the physics of the object (friction, rolling, balancing) using tactile observations to infer state.

*   **Object Push:** Pushing an object to a sequence of goal locations [README.md:106-106]().
*   **Object Roll:** Rolling a spherical object to a target on the sensor surface [README.md:104-104]().
*   **Object Balance:** Maintaining a ball's position on a tray or sensor while moving [README.md:105-105]().

For details on the sequential-goal system and coordinate frame transformations, see **[Nonprehensile Manipulation Environments](#3.2)**.

**Sources:** [README.md:104-106](), [tactile_gym/rl_envs/__init__.py:24-36]()

---

### Task Mapping and Configuration

The system uses a centralized parameter management system to load RL hyperparameters (PPO/SAC) and data augmentations based on the environment ID.

#### Environment-to-Code Mapping
This diagram shows how a `gym.make()` call resolves to specific environment implementations and their corresponding parameter files.

```mermaid
graph TD
    subgraph "Gym Registration Space"
        ID1["edge_follow-v0"]
        ID2["surface_follow-v0"]
        ID3["object_push-v0"]
    end

    subgraph "Code Entity Space (tactile_gym/rl_envs/)"
        EF["EdgeFollowEnv (exploration/edge_follow/)"]
        SFA["SurfaceFollowAutoEnv (exploration/surface_follow/)"]
        OP["ObjectPushEnv (nonprehensile_manipulation/object_push/)"]
    end

    subgraph "Parameter Space (sb3_helpers/params/)"
        P1["edge_follow_params.py"]
        P2["surface_follow_auto_params.py"]
        P3["object_push_params.py"]
    end

    ID1 --> EF
    ID2 --> SFA
    ID3 --> OP

    EF -.-> P1
    SFA -.-> P2
    OP -.-> P3
```
**Sources:** [tactile_gym/rl_envs/__init__.py:3-42](), [tactile_gym/sb3_helpers/params/__init__.py:4-68]()

---

### Development and Debugging

The codebase includes an `ExampleArmEnv` located in `example_arm_env.py` which serves as a boilerplate for creating new tasks. Additionally, the `demo_rl_env_base.py` provides a standard control loop used by all demo scripts to visualize environment behavior.

#### Demo Control Flow
This diagram illustrates how `demo_rl_env_base.py` interacts with the environment classes to provide a user-controllable interface.

```mermaid
graph LR
    subgraph "User Interface"
        GUI["PyBullet GUI Sliders"]
    end

    subgraph "Demo Logic"
        DRB["demo_rl_env_base.py"]
    end

    subgraph "Environment Instance"
        ENV["BaseTactileEnv Subclass"]
        ROB["Robot Class"]
    end

    GUI -->|"Read Sliders"| DRB
    DRB -->|"env.step(action)"| ENV
    ENV -->|"robot.apply_action()"| ROB
    ROB -->|"Update Sim"| GUI
```

For a guide on building new environments using the `ExampleArmEnv` template, see **[Example and Demo Environments](#3.3)**.

**Sources:** [README.md:65-69](), [tactile_gym/rl_envs/__init__.py:1-42]()

---

