<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/Gymnasium-Robotics · page 5 Core Framework Architecture · fetched 2026-12-07 -->

# Core Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gymnasium_robotics/envs/fetch/fetch_env.py](gymnasium_robotics/envs/fetch/fetch_env.py)
- [gymnasium_robotics/envs/robot_env.py](gymnasium_robotics/envs/robot_env.py)
- [tests/test_envs.py](tests/test_envs.py)

</details>



This document covers the fundamental classes, APIs, and architectural patterns that underpin all Gymnasium-Robotics environments. It focuses on the core framework components that enable goal-oriented robotics simulation, MuJoCo integration, and environment lifecycle management.

For information about specific environment implementations, see [Environment Categories](#3). For multi-agent systems architecture, see [Multi-Agent Systems (MaMuJoCo)](#4). For utility functions and helper classes, see [Utilities and Helper Functions](#5.3).

## Class Hierarchy and Inheritance Structure

The framework follows a layered inheritance pattern that separates goal-oriented behavior from physics simulation concerns.

### Core Inheritance Diagram

```mermaid
graph TB
    subgraph "Core Gymnasium API"
        GymEnv["gymnasium.Env"]
    end
    
    subgraph "Goal-Oriented Layer"
        GoalEnv["GoalEnv<br/>(gymnasium_robotics.core)"]
    end
    
    subgraph "Robot Base Layer"
        BaseRobotEnv["BaseRobotEnv<br/>(robot_env.py:31)"]
    end
    
    subgraph "Physics Integration Layer"
        MujocoRobotEnv["MujocoRobotEnv<br/>(robot_env.py:248)"]
        MujocoPyRobotEnv["MujocoPyRobotEnv<br/>(robot_env.py:344)"]
    end
    
    subgraph "Concrete Implementations"
        FetchEnv["BaseFetchEnv<br/>(fetch_env.py:26)"]
        AntMazeEnv["AntMazeEnv<br/>(ant_maze_v5.py:28)"]
        ShadowHandEnv["ShadowHandEnv"]
    end
    
    GymEnv --> GoalEnv
    GoalEnv --> BaseRobotEnv
    BaseRobotEnv --> MujocoRobotEnv
    BaseRobotEnv --> MujocoPyRobotEnv
    MujocoRobotEnv --> FetchEnv
    MujocoRobotEnv --> AntMazeEnv
    MujocoRobotEnv --> ShadowHandEnv
```

Sources: [gymnasium_robotics/envs/robot_env.py:31-449](), [gymnasium_robotics/envs/fetch/fetch_env.py:21-172](), [gymnasium_robotics/envs/maze/ant_maze_v5.py:28]()

### Key Class Responsibilities

| Class | Primary Responsibility | Key Methods |
|-------|----------------------|-------------|
| `GoalEnv` | Goal-oriented learning API | `compute_reward()`, `compute_terminated()`, `compute_truncated()` |
| `BaseRobotEnv` | Robot environment lifecycle | `step()`, `reset()`, `_get_obs()`, `_sample_goal()` |
| `MujocoRobotEnv` | Modern MuJoCo integration | `_initialize_simulation()`, `_mujoco_step()`, `render()` |
| `MujocoPyRobotEnv` | Legacy mujoco-py integration | `_initialize_simulation()`, `_mujoco_step()`, `render()` |

## Environment Lifecycle and Registration

### Environment Registration System

Environments are registered through the Gymnasium registration system with specific entry points that determine which base class to use.

```mermaid
graph LR
    subgraph "Registration Process"
        GymMake["gym.make('FetchReach-v3')"]
        EnvRegistry["Environment Registry"]
        EntryPoint["Entry Point<br/>fetch.reach:FetchReachEnv"]
    end
    
    subgraph "Environment Creation"
        FactoryFunction["get_base_fetch_env()"]
        BaseClass["MujocoRobotEnv"]
        ConcreteEnv["FetchReachEnv Instance"]
    end
    
    subgraph "Initialization Chain"
        InitModel["_initialize_simulation()"]
        LoadXML["MjModel.from_xml_path()"]
        SetupEnv["_env_setup()"]
        InitialState["initial_qpos, initial_qvel"]
    end
    
    GymMake --> EnvRegistry
    EnvRegistry --> EntryPoint
    EntryPoint --> FactoryFunction
    FactoryFunction --> BaseClass
    BaseClass --> ConcreteEnv
    ConcreteEnv --> InitModel
    InitModel --> LoadXML
    LoadXML --> SetupEnv
    SetupEnv --> InitialState
```

Sources: [gymnasium_robotics/envs/robot_env.py:292-304](), [gymnasium_robotics/envs/fetch/fetch_env.py:21-24](), [tests/test_envs.py:15]()

### Environment Lifecycle Methods

The framework defines a consistent lifecycle pattern implemented across all robot environments:

```mermaid
graph TD
    subgraph "Initialization Phase"
        Init["__init__()"]
        InitSim["_initialize_simulation()"]
        EnvSetup["_env_setup(initial_qpos)"]
    end
    
    subgraph "Episode Management"
        Reset["reset(seed, options)"]
        ResetSim["_reset_sim()"]
        SampleGoal["_sample_goal()"]
        GetObs["_get_obs()"]
    end
    
    subgraph "Step Execution"
        Step["step(action)"]
        SetAction["_set_action(action)"]
        MujocoStep["_mujoco_step(action)"]
        StepCallback["_step_callback()"]
        ComputeReward["compute_reward()"]
    end
    
    subgraph "Rendering & Cleanup"
        Render["render()"]
        RenderCallback["_render_callback()"]
        Close["close()"]
    end
    
    Init --> InitSim
    InitSim --> EnvSetup
    Reset --> ResetSim
    ResetSim --> SampleGoal
    SampleGoal --> GetObs
    Step --> SetAction
    SetAction --> MujocoStep
    MujocoStep --> StepCallback
    StepCallback --> ComputeReward
    Render --> RenderCallback
```

Sources: [gymnasium_robotics/envs/robot_env.py:154-186](), [gymnasium_robotics/envs/robot_env.py:114-152]()

## GoalEnv API Implementation

### Goal-Oriented Observation Structure

The `GoalEnv` API enforces a dictionary observation space with three required keys:

```mermaid
graph TB
    subgraph "Observation Dictionary"
        ObsDict["observation_space<br/>spaces.Dict"]
        
        subgraph "Required Keys"
            Observation["'observation'<br/>Current environment state"]
            AchievedGoal["'achieved_goal'<br/>Current achievement"]
            DesiredGoal["'desired_goal'<br/>Target to achieve"]
        end
    end
    
    subgraph "GoalEnv Methods"
        ComputeReward["compute_reward(achieved, desired, info)"]
        ComputeTerminated["compute_terminated(achieved, desired, info)"]
        ComputeTruncated["compute_truncated(achieved, desired, info)"]
    end
    
    ObsDict --> Observation
    ObsDict --> AchievedGoal  
    ObsDict --> DesiredGoal
    AchievedGoal --> ComputeReward
    DesiredGoal --> ComputeReward
    AchievedGoal --> ComputeTerminated
    DesiredGoal --> ComputeTerminated
```

Sources: [gymnasium_robotics/envs/robot_env.py:88-100](), [docs/content/multi-goal_api.md:9-14]()

### Reward Function Architecture

The framework separates reward computation to enable goal substitution for algorithms like HER:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `compute_reward(achieved_goal, desired_goal, info)` | Calculate reward for any goal pair | `float` |
| `compute_terminated(achieved_goal, desired_goal, info)` | Determine episode termination | `bool` |
| `compute_truncated(achieved_goal, desired_goal, info)` | Determine episode truncation | `bool` |

Sources: [gymnasium_robotics/envs/robot_env.py:106-112](), [docs/content/multi-goal_api.md:32-42]()

## MuJoCo Integration Layers

### Dual Physics Backend Support

The framework supports both modern MuJoCo and legacy mujoco-py through parallel implementation paths:

```mermaid
graph TB
    subgraph "Modern MuJoCo Path"
        MujocoImport["import mujoco"]
        MujocoUtils["mujoco_utils"]
        MjModel["mujoco.MjModel.from_xml_path()"]
        MjData["mujoco.MjData(model)"]
        MjStep["mujoco.mj_step(model, data, nstep)"]
        MujocoRenderer["gymnasium MujocoRenderer"]
    end
    
    subgraph "Legacy mujoco-py Path"  
        MujocoPyImport["import mujoco_py"]
        MujocoPyUtils["mujoco_py_utils"]
        MjSim["mujoco_py.MjSim(model, nsubsteps)"]
        SimStep["sim.step()"]
        MjViewer["mujoco_py.MjViewer"]
    end
    
    subgraph "Common Interface"
        BaseRobotEnv["BaseRobotEnv"]
        MujocoStep["_mujoco_step()"]
        InitSim["_initialize_simulation()"]
        RenderMethod["render()"]
    end
    
    BaseRobotEnv --> MujocoStep
    BaseRobotEnv --> InitSim
    BaseRobotEnv --> RenderMethod
    
    MujocoStep --> MjStep
    MujocoStep --> SimStep
    InitSim --> MjModel
    InitSim --> MjSim
    RenderMethod --> MujocoRenderer
    RenderMethod --> MjViewer
```

Sources: [gymnasium_robotics/envs/robot_env.py:248-342](), [gymnasium_robotics/envs/robot_env.py:344-449](), [gymnasium_robotics/envs/robot_env.py:19-26]()

### Physics Simulation Parameters

Key simulation configuration is handled in the base class initialization:

| Parameter | Purpose | Default Handling |
|-----------|---------|------------------|
| `n_substeps` | MuJoCo steps per Gymnasium step | Passed to physics backend |
| `dt` | Timestep calculation | `model.opt.timestep * n_substeps` |
| `initial_qpos` | Joint initial positions | Copied and restored on reset |
| `initial_qvel` | Joint initial velocities | Copied and restored on reset |

Sources: [gymnasium_robotics/envs/robot_env.py:72-85](), [gymnasium_robotics/envs/robot_env.py:336-341]()

## Testing and Validation Framework

### Environment Validation Pipeline

The testing framework ensures all environments conform to expected behaviors and APIs:

```mermaid
graph TD
    subgraph "Test Categories"
        EnvTests["test_env()<br/>(test_envs.py:36)"]
        DeterminismTests["test_env_determinism_rollout()<br/>(test_envs.py:59)"]
        ResetTests["test_mujoco_reset_state_seeding()<br/>(test_envs.py:117)"]
        RenderTests["test_render_modes()<br/>(test_envs.py:138)"]
        PickleTests["test_pickle_env()<br/>(test_envs.py:157)"]
        RobotResetTests["test_robot_env_reset()<br/>(test_envs.py:185)"]
    end
    
    subgraph "Validation Checks"
        GymAPICheck["check_env()<br/>Gymnasium API compliance"]
        StateConsistency["qpos/qvel consistency"]
        ActionSpaceCheck["action_space.contains()"]
        ObsSpaceCheck["observation_space.contains()"]
        Serialization["pickle.dumps/loads"]
    end
    
    subgraph "Test Infrastructure"
        EnvSpecs["all_testing_env_specs"]
        AssertEquals["assert_equals()"]
        DataEquivalence["data_equivalence()"]
    end
    
    EnvTests --> GymAPICheck
    DeterminismTests --> StateConsistency
    DeterminismTests --> ActionSpaceCheck
    DeterminismTests --> ObsSpaceCheck
    ResetTests --> StateConsistency
    PickleTests --> Serialization
    RobotResetTests --> StateConsistency
    
    GymAPICheck --> EnvSpecs
    StateConsistency --> AssertEquals
    Serialization --> DataEquivalence
```

Sources: [tests/test_envs.py:33-48](), [tests/test_envs.py:56-111](), [tests/test_envs.py:185-226]()

### Key Validation Criteria

The testing framework validates several critical properties:

| Test Type | Validation Criteria | Error Conditions |
|-----------|-------------------|------------------|
| API Compliance | Gymnasium `check_env()` passes | Warning messages not in ignore list |
| Determinism | Same actions produce same results | Different observations with same seed |
| State Consistency | Reset produces expected initial state | `qpos != initial_qpos` or `qvel != initial_qvel` |
| Serialization | Environments can be pickled/unpickled | Pickle operation fails or state differs |

Sources: [tests/test_envs.py:17-25](), [tests/test_envs.py:70-79](), [tests/test_envs.py:189-220]()

---

