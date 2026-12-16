<!-- source: DeepWiki mcp.deepwiki.com · repo isaac-sim/IsaacLab · page 6 Environment System · fetched 2026-11-13 -->

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [source/isaaclab/isaaclab/envs/direct_marl_env.py](source/isaaclab/isaaclab/envs/direct_marl_env.py)
- [source/isaaclab/isaaclab/envs/direct_marl_env_cfg.py](source/isaaclab/isaaclab/envs/direct_marl_env_cfg.py)
- [source/isaaclab/isaaclab/envs/direct_rl_env.py](source/isaaclab/isaaclab/envs/direct_rl_env.py)
- [source/isaaclab/isaaclab/envs/direct_rl_env_cfg.py](source/isaaclab/isaaclab/envs/direct_rl_env_cfg.py)
- [source/isaaclab/isaaclab/envs/manager_based_env.py](source/isaaclab/isaaclab/envs/manager_based_env.py)
- [source/isaaclab/isaaclab/envs/manager_based_env_cfg.py](source/isaaclab/isaaclab/envs/manager_based_env_cfg.py)
- [source/isaaclab/isaaclab/envs/manager_based_rl_env.py](source/isaaclab/isaaclab/envs/manager_based_rl_env.py)
- [source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py](source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py)
- [source/isaaclab/isaaclab/envs/mdp/commands/pose_2d_command.py](source/isaaclab/isaaclab/envs/mdp/commands/pose_2d_command.py)
- [source/isaaclab/isaaclab/envs/mdp/commands/pose_command.py](source/isaaclab/isaaclab/envs/mdp/commands/pose_command.py)
- [source/isaaclab/isaaclab/envs/mdp/commands/velocity_command.py](source/isaaclab/isaaclab/envs/mdp/commands/velocity_command.py)

</details>



## Purpose and Scope

The Environment System is the primary interface for constructing robotics simulation tasks in Isaac Lab, abstracting over the complexities of physics simulation, rendering, and asset management. It organises the Markov Decision Process (MDP) components—observations, actions, rewards, terminations, events, and commands—into modular managers or direct environment implementations. This system supports both single-agent and multi-agent paradigms, with varying levels of complexity and performance trade-offs.

This page provides a high-level overview of the environment abstractions, the manager design pattern, and task configuration. For in-depth coverage of each topic, refer to the respective child pages.

---

## Environment Architecture Overview

Isaac Lab supports three primary environment workflows reflecting different design philosophies and use cases:

- **ManagerBasedRLEnv**: The primary, compositional MDP environment that employs a comprehensive manager system for modular control of observations, actions, rewards, terminations, events, commands, and recording [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:25-53]().

- **DirectRLEnv**: A streamlined, performance-optimized single-agent environment that implements MDP logic directly in the environment class, reducing overhead at the cost of manager flexibility [source/isaaclab/isaaclab/envs/direct_rl_env.py:37-60]().

- **DirectMARLEnv**: A multi-agent environment following the PettingZoo Parallel API style for handling multiple interacting agents in vectorized simulations [source/isaaclab/isaaclab/envs/direct_marl_env.py:36-56]().

Each of these environment types supports vectorized execution with multiple parallel sub-environments, catering to scalable training and evaluation.

### System and Code Entity Mapping

```mermaid
graph TB
    subgraph "Environment Base Classes"
        ManagerBasedRLEnv["ManagerBasedRLEnv<br/>(manager_based_rl_env.py:25-53)"]
        DirectRLEnv["DirectRLEnv<br/>(direct_rl_env.py:37-60)"]
        DirectMARLEnv["DirectMARLEnv<br/>(direct_marl_env.py:36-56)"]
    end
    
    subgraph "Configuration Layer (MDP Term Configs)"
        ManagerBasedRLEnvCfg["ManagerBasedRLEnvCfg<br/>(manager_based_rl_env_cfg.py:15-121)"]
        ActionsCfg["ActionsCfg"]
        ObservationsCfg["ObservationsCfg"]
        RewardsCfg["RewardsCfg"]
        TerminationsCfg["TerminationsCfg"]
        EventsCfg["EventsCfg"]
        CommandsCfg["CommandsCfg"]
        RecorderCfg["RecorderCfg"]
    end
    
    subgraph "Manager System (Runtime Controllers)"
        ActionManager["ActionManager"]
        ObservationManager["ObservationManager"]
        RewardManager["RewardManager"]
        TerminationManager["TerminationManager"]
        EventManager["EventManager"]
        CommandManager["CommandManager"]
        RecorderManager["RecorderManager"]
    end
    
    subgraph "Gymnasium Registration"
        GymRegistry["gym.register()"]
        TaskIDs["'Isaac-Stack-Cube-Franka-v0'<br/>'Isaac-Reach-UR10e-v0'"]
    end
    
    ManagerBasedRLEnvCfg --> ManagerBasedRLEnv
    ActionsCfg --> ActionManager
    ObservationsCfg --> ObservationManager
    RewardsCfg --> RewardManager
    TerminationsCfg --> TerminationManager
    EventsCfg --> EventManager
    CommandsCfg --> CommandManager
    RecorderCfg --> RecorderManager
    
    ActionManager --> ManagerBasedRLEnv
    ObservationManager --> ManagerBasedRLEnv
    RewardManager --> ManagerBasedRLEnv
    TerminationManager --> ManagerBasedRLEnv
    EventManager --> ManagerBasedRLEnv
    CommandManager --> ManagerBasedRLEnv
    RecorderManager --> ManagerBasedRLEnv
    
    ManagerBasedRLEnv --> GymRegistry
    DirectRLEnv --> GymRegistry
    DirectMARLEnv --> GymRegistry
    GymRegistry --> TaskIDs
```

**Sources:**
- [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:25-53]()
- [source/isaaclab/isaaclab/envs/direct_rl_env.py:37-60]()
- [source/isaaclab/isaaclab/envs/direct_marl_env.py:36-56]()
- [source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py:15-120]()

---

## Environment Types and Design Patterns

### ManagerBasedRLEnv: Compositional MDP with Managers

The `ManagerBasedRLEnv` builds atop `ManagerBasedEnv` and integrates the Gymnasium `Env` interface. It leverages specialized managers for each MDP component, allowing modular extension and detailed control [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:25-53]():

| Manager             | Purpose                                                    | Implementation Reference                               |
|---------------------|------------------------------------------------------------|--------------------------------------------------------|
| **ActionManager**    | Converts raw policy actions into executable simulation commands | `ActionManager` [source/isaaclab/isaaclab/envs/manager_based_env.py:36-76]() |
| **ObservationManager**| Collects observations from sensors and state variables     | `ObservationManager` [source/isaaclab/isaaclab/envs/manager_based_env.py:36-76]() |
| **RewardManager**    | Computes scalar reward signals combining weighted terms     | `RewardManager` [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:111-131]() |
| **TerminationManager**| Determines episode end based on term conditions            | `TerminationManager` [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:111-131]() |
| **EventManager**     | Executes domain randomization and other event-triggered behaviors | `EventManager` [source/isaaclab/isaaclab/envs/manager_based_env.py:36-76]() |
| **CommandManager**   | Generates command goals (e.g., velocity or pose targets)    | `CommandManager` [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:111-131]() |
| **RecorderManager**  | Records episode data for off-policy learning or evaluation  | `RecorderManager` [source/isaaclab/isaaclab/envs/manager_based_env.py:36-76]() |

This design promotes flexibility, extensibility, and clear separation of concerns for complex robotic tasks.

For detailed design comparisons, see [Environment Types and Design Patterns](#6.1).

**Sources:**
- [source/isaaclab/isaaclab/envs/manager_based_env.py:36-76]()
- [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:25-53,111-131]()

### DirectRLEnv: Performance-Optimized Single Agent

`DirectRLEnv` eschews the manager system in favor of embedding MDP logic directly inside its class implementation [source/isaaclab/isaaclab/envs/direct_rl_env.py:37-60](). This reduces abstraction overhead and can improve performance for simpler or highly specialized tasks. It supports vectorized environments and integrates an `EventManager` for domain randomization and event handling when configured [source/isaaclab/isaaclab/envs/direct_rl_env.py:150-160]().

For more on this pattern, see [Environment Types and Design Patterns](#6.1).

**Sources:**
- [source/isaaclab/isaaclab/envs/direct_rl_env.py:37-60,150-160]()

### DirectMARLEnv: Multi-Agent RL Environments

`DirectMARLEnv` extends the direct workflow for multi-agent reinforcement learning, inspired by the PettingZoo Parallel API [source/isaaclab/isaaclab/envs/direct_marl_env.py:36-56](). It handles multiple agents in vectorized environments, with per-agent observation and action spaces and step semantics suitable for cooperative or competitive multi-agent tasks [source/isaaclab/isaaclab/envs/direct_marl_env.py:110-140]().

See [Environment Types and Design Patterns](#6.1) for detailed coverage.

**Sources:**
- [source/isaaclab/isaaclab/envs/direct_marl_env.py:36-56,110-140]()

---

## Manager System Architecture

The core idea behind the manager-based workflow is to represent each part of the MDP as a manager class, each of which handles a collection of "terms" that compute specific quantities. This approach allows for modular assembling of behaviors and easy customization.

### Manager Initialization and Configuration

`ManagerBasedRLEnv` invokes `load_managers()` during initialization to set up:
- `CommandManager` [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:114-116]()
- `ActionManager` and `ObservationManager` via parent setup [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:118-119]()
- `TerminationManager` [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:122-124]()
- `RewardManager` [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:125-127]()
- `CurriculumManager` [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:128-130]()
- `EventManager` [source/isaaclab/isaaclab/envs/manager_based_env.py:156-159]()

Each manager receives a configuration object describing which terms to load and how to parameterize them.

### Associating Config Classes to Managers

```mermaid
graph LR
    subgraph "MDP Term Configurations (isaaclab.managers)"
        ActionTermCfg["ActionTermCfg"]
        ObservationTermCfg["ObservationTermCfg"]
        RewardTermCfg["RewardTermCfg"]
        TerminationTermCfg["TerminationTermCfg"]
        EventTermCfg["EventTermCfg"]
        RecorderTermCfg["RecorderTermCfg"]
    end

    subgraph "Runtime Managers (isaaclab.managers)"
        ActionManager["ActionManager"]
        ObservationManager["ObservationManager"]
        RewardManager["RewardManager"]
        TerminationManager["TerminationManager"]
        EventManager["EventManager"]
        RecorderManager["RecorderManager"]
    end

    ActionTermCfg -.-> ActionManager
    ObservationTermCfg -.-> ObservationManager
    RewardTermCfg -.-> RewardManager
    TerminationTermCfg -.-> TerminationManager
    EventTermCfg -.-> EventManager
    RecorderTermCfg -.-> RecorderManager
```

This design enables multiple specialized terms (e.g., a reward term for distance penalty, a termination term for collision detection) to coexist under a single manager, enhancing modularity and reusability.

For in-depth details, see the [Manager System Architecture](#6.2) page.

**Sources:**
- [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:111-131]()
- [source/isaaclab/isaaclab/envs/manager_based_env.py:156-159]()

---

## Domain Randomization and Event Handling

The `EventManager` facilitates the application of environmental changes and perturbations triggered by events, such as:
- Resetting the scene at episode boundaries [source/isaaclab/isaaclab/envs/manager_based_env_cfg.py:32-40]().
- Introducing stochastic domain randomization like randomizing masses, friction, or visual properties.
- Applying random pushes or forces at intervals during simulation.

Events are organized into modes like `"prestartup"`, `"startup"`, `"reset"`, and `"interval"`, allowing fine-grained control over when randomization and other events occur [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:135-138]().

```mermaid
flowchart LR
    EventManager["EventManager"]
    Simulation["Simulation"]
    Modes["Event Modes"]
    
    Simulation -->|calls| EventManager
    EventManager -->|applies| Modes
    
    Modes -->|prestartup| USD_Scaling["USD Random Scaling"]
    Modes -->|startup| Initialization["Simulation Initialization"]
    Modes -->|reset| Environment_Reset["Environment Reset"]
    Modes -->|interval| Perturbations["Random Perturbations"]
```

This important feature supports robustness and generalization by exposing policies to a diverse range of environmental conditions.

See [Event Manager and Domain Randomization](#6.3) for full details.

**Sources:**
- [source/isaaclab/isaaclab/envs/manager_based_env_cfg.py:32-40]()
- [source/isaaclab/isaaclab/envs/manager_based_rl_env.py:135-138]()

---

## Observation, Action, and Reward Configuration

The environment’s interaction with learning algorithms is mediated via the specification and management of:
- **Observation Terms and Groups**: Observations are grouped (e.g., policy observations, critic observations). Each group concatenates or structures its corresponding terms into gym-compatible spaces [source/isaaclab/isaaclab/envs/manager_based_env_cfg.py:94-98]().
- **Action Terms**: Actions can vary from low-level joint torques to high-level task space commands, all managed by the `ActionManager` which translates policy outputs into simulation commands [source/isaaclab/isaaclab/envs/manager_based_env_cfg.py:100-104]().
- **Reward and Termination Terms**: Various terms define rewards and conditions for episode termination combined within their managers [source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py:77-87]().
- **Goal Commands**: The `CommandManager` generates control commands or goals, such as velocity commands in `UniformVelocityCommand` [source/isaaclab/isaaclab/envs/mdp/commands/velocity_command.py:29-45]() or pose commands in `UniformPoseCommand` [source/isaaclab/isaaclab/envs/mdp/commands/pose_command.py:27-44]().

These components are central to defining task semantics for reinforcement learning.

See [Observations, Actions and Rewards](#6.4) for a thorough walkthrough.

**Sources:**
- [source/isaaclab/isaaclab/envs/manager_based_env_cfg.py:94-104]()
- [source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py:77-87]()
- [source/isaaclab/isaaclab/envs/mdp/commands/velocity_command.py:29-45]()
- [source/isaaclab/isaaclab/envs/mdp/commands/pose_command.py:27-44]()

---

## Task Creation and Terrain Generation

### Task Configuration

Tasks are constructed by writing config classes inheriting from environment base configs like `ManagerBasedRLEnvCfg` or `DirectRLEnvCfg` [source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py:15-20](), [source/isaaclab/isaaclab/envs/direct_rl_env_cfg.py:21-26](). Such configs specify scenes, asset loading, simulation parameters, and the manager terms to create the desired MDP. Registered with Gymnasium’s API using `gym.register()`, these allow seamless integration into RL pipelines.

### Terrain Generation

Locomotion and manipulation tasks leverage the `TerrainImporter` utility that supports procedural heightfields, mesh terrains, and subterrain composition. Terrain randomization and curriculum strategies integrate tightly with environment reset and event management.

Further details are found in the [Terrain Generation](#6.7) page.

**Sources:**
- [source/isaaclab/isaaclab/envs/manager_based_rl_env_cfg.py:15-20]()
- [source/isaaclab/isaaclab/envs/direct_rl_env_cfg.py:21-26]()

---

## Pre-built Task Environments

Isaac Lab provides a rich ecosystem of pre-built tasks across multiple domains:
- Classic control: cartpole, ant, humanoid.
- Robotics manipulation: pushing, picking, stacking, reorienting, cabinet opening.
- Locomotion: velocity commands, quadrupeds, multi-contact locomotion.
- Multi-agent and imitation learning tasks: handover, locomanipulation.

These tasks reside primarily in the `isaaclab_tasks` core and contrib packages and are integrated with Isaac Lab's environment system and Gymnasium registry.

For a comprehensive survey, see [Pre-built Task Environments](#6.5).

---

## Further Documentation and Child Pages

This page provides a high-level overview of the Environment System in Isaac Lab. The following child pages delve into each topic with implementation details, design rationale, and usage examples:

- [Environment Types and Design Patterns](#6.1) — Detailed comparison of ManagerBasedRLEnv, DirectRLEnv, and DirectMARLEnv including Gymnasium registration and stepping logic.
- [Manager System Architecture](#6.2) — Explanation of the ManagerBase super-class, configuration of manager terms, and the interplay among all specialized managers.
- [Event Manager and Domain Randomization](#6.3) — How event modes coordinate domain randomization of physical properties across Isaac Lab’s backends.
- [Observations, Actions and Rewards](#6.4) — Deep dive into the structure of observation groups, action terms, reward and termination terms, and sensor noise modeling.
- [Pre-built Task Environments](#6.5) — Survey and categorization of core and contributed task suites with example tasks.
- [Creating Custom Environments](#6.6) — A guide for writing config classes, task registration, Hydra overriding, and leveraging project templates.
- [Terrain Generation](#6.7) — Comprehensive documentation on terrain creation via TerrainImporter and procedural approaches.

---

# End of Environment System

---

