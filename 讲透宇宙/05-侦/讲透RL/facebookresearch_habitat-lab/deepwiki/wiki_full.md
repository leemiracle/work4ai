# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/example.py](examples/example.py)
- [habitat-baselines/MANIFEST.in](habitat-baselines/MANIFEST.in)
- [habitat-baselines/habitat_baselines/version.py](habitat-baselines/habitat_baselines/version.py)
- [habitat-baselines/setup.py](habitat-baselines/setup.py)
- [habitat-hitl/habitat_hitl/version.py](habitat-hitl/habitat_hitl/version.py)
- [habitat-lab/MANIFEST.in](habitat-lab/MANIFEST.in)
- [habitat-lab/habitat/version.py](habitat-lab/habitat/version.py)
- [habitat-lab/setup.py](habitat-lab/setup.py)

</details>



Habitat-Lab is a modular high-level library designed for end-to-end development in embodied AI [README.md:14-17](). It provides a comprehensive framework for training agents to perform a wide variety of embodied AI tasks in indoor environments and developing agents that can interact with humans in performing these tasks [README.md:14-17]().

This document provides a high-level overview of the Habitat repository structure, core packages (`habitat-lab`, `habitat-baselines`, `habitat-hitl`), and key concepts. For more detailed information, please refer to the child pages:
- Architecture: [Architecture](#1.1)
- Key Concepts: [Key Concepts](#1.2)
- Installation and Setup: [Installation and Setup](#1.3)

Sources: [README.md:14-17](), [habitat-lab/setup.py:56-88]()

## Architecture Overview

```mermaid
graph TD
    subgraph "Habitat Platform"
        HabitatLab["habitat-lab"]
        HabitatSim["habitat-sim"]
        HabitatEnv["habitat.Env"]
        HabitatTask["EmbodiedTask"]
        HabitatBaselines["habitat_baselines"]
        HabitatHITL["habitat_hitl"]
    end

    HabitatLab --> HabitatSim
    HabitatLab --> HabitatEnv
    HabitatEnv --> HabitatTask
    HabitatLab --> HabitatBaselines
    HabitatLab --> HabitatHITL
```

Habitat-Lab is built on the Habitat platform, combining high-level task definitions and RL pipelines with high-performance physics and rendering [README.md:14-26](). For high-level architecture details, see [Architecture](#1.1).

- **habitat-lab**: The high-level library that provides the API for training and evaluating embodied AI agents [README.md:14-17]()
- **habitat-sim**: The core simulation engine that handles physics and rendering [README.md:26]()
- **habitat.Env**: The environment interface that manages the interaction between agents and the simulated world
- **EmbodiedTask**: The task definitions that specify goals, success criteria, and metrics
- **habitat_baselines**: Implementations of reinforcement learning algorithms for training agents [README.md:23]()
- **habitat_hitl**: Components for human-in-the-loop interaction [README.md:24]()

Sources: [README.md:14-26](), [habitat-lab/habitat/version.py:7](), [habitat-baselines/habitat_baselines/version.py:7](), [habitat-hitl/habitat_hitl/version.py:7]()

## Core Components

```mermaid
graph TD
    subgraph "Core Environment System"
        Env["habitat.Env"]
        VectorEnv["VectorEnv"]
        ThreadedVectorEnv["ThreadedVectorEnv"]
        Simulator["Simulator"]
        SensorSuite["SensorSuite"]
        Dataset["Dataset"]
    end

    subgraph "Task System"
        EmbodiedTask["EmbodiedTask"]
        Measure["Measure"]
        Sensor["Sensor"]
        Action["Action"]
    end

    subgraph "Agent System"
        Agent["Agent"]
        PolicyAgent["PolicyAgent"]
    end

    Env --> Simulator
    Env --> EmbodiedTask
    VectorEnv --> Env
    ThreadedVectorEnv --> VectorEnv
    EmbodiedTask --> Measure
    EmbodiedTask --> Sensor
    EmbodiedTask --> Action
    EmbodiedTask --> Dataset
    Agent --> Action
    PolicyAgent --> Agent
    Env --> SensorSuite
    SensorSuite --> Sensor
```

The core components span environments, task structures, and agent interfaces. For in-depth concept definitions, see [Key Concepts](#1.2).

1. **Environment System**: Manages simulation states and execution parallelism (`habitat.Env`, `VectorEnv`, `ThreadedVectorEnv`)
2. **Task System**: Defines goals, observations, measures, and actions (`EmbodiedTask`, `Measure`, `Sensor`, `Action`)
3. **Agent System**: Houses decision-making entities (`Agent`, `PolicyAgent`)

Sources: [README.md:17-25]()

## Key Capabilities

Habitat-Lab supports several key capabilities for embodied AI research:

| Capability | Description | Key Components |
|------------|-------------|----------------|
| **Flexible task definitions** | Define various single and multi-agent tasks including navigation and rearrangement | `EmbodiedTask`, `NavigationTask`, `RearrangeTask` [README.md:21-23]() |
| **Diverse embodied agents** | Configure and instantiate various robots and humanoids | `Agent`, `ArticulatedAgentManager` [README.md:22]() |
| **Training and evaluation** | Train agents via imitation or reinforcement learning and benchmark performance | `habitat_baselines`, `Measure` [README.md:23]() |
| **Human-in-the-loop interaction** | Enable humans to interact with the simulator for data collection or evaluation | `habitat_hitl` [README.md:24]() |

Sources: [README.md:21-24]()

## Task Types

```mermaid
graph TD
    subgraph "Task Types"
        EmbodiedTask["EmbodiedTask"]
        NavTask["NavigationTask"]
        RearrangeTask["RearrangeTask"]
        InstructTask["InstructTask"]
        SocialTask["SocialTask"]
    end

    EmbodiedTask --> NavTask
    EmbodiedTask --> RearrangeTask
    EmbodiedTask --> InstructTask
    EmbodiedTask --> SocialTask
```

Habitat-Lab natively accommodates navigation, rearrangement, instruction following, and multi-agent social tasks [README.md:21]().

Sources: [README.md:21]()

## Installation and Setup

Habitat-Lab requires `habitat-sim` alongside `habitat-lab`, `habitat-baselines`, and `habitat-hitl` packages. For step-by-step instructions, troubleshooting, and Docker configuration, see [Installation and Setup](#1.3).

Sources: [README.md:80-112]()

## Usage Example

The following is a minimal example using the OpenAI Gym wrapper interface:

```python
import gym
import habitat.gym  # noqa: F401

with gym.make("HabitatRenderPick-v0") as env:
    observations = env.reset()
    terminal = False
    while not terminal:
        observations, reward, terminal, info = env.step(env.action_space.sample())
```

Sources: [examples/example.py:7-31]()

## Version Information

- **Current Version**: `0.3.3` [habitat-lab/habitat/version.py:7](), [habitat-baselines/habitat_baselines/version.py:7](), [habitat-hitl/habitat_hitl/version.py:7]()

Sources: [habitat-lab/habitat/version.py:7](), [habitat-baselines/habitat_baselines/version.py:7](), [habitat-hitl/habitat_hitl/version.py:7]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/example.py](examples/example.py)
- [habitat-baselines/MANIFEST.in](habitat-baselines/MANIFEST.in)
- [habitat-baselines/setup.py](habitat-baselines/setup.py)
- [habitat-lab/MANIFEST.in](habitat-lab/MANIFEST.in)
- [habitat-lab/habitat/config/default_structured_configs.py](habitat-lab/habitat/config/default_structured_configs.py)
- [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py](habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py)
- [habitat-lab/habitat/tasks/nav/instance_image_nav_task.py](habitat-lab/habitat/tasks/nav/instance_image_nav_task.py)
- [habitat-lab/habitat/tasks/nav/nav.py](habitat-lab/habitat/tasks/nav/nav.py)
- [habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py](habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py](habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py](habitat-lab/habitat/tasks/rearrange/rearrange_sim.py)
- [habitat-lab/setup.py](habitat-lab/setup.py)

</details>



This document details the architectural components of Habitat-Lab and how they interact to create a modular framework for embodied AI research. It provides a technical overview of the system design, core abstractions, and component relationships.

For information about key concepts and terminology used in Habitat, see [Key Concepts](#1.2).

Sources: [README.md:14-25]()

## Overview

Habitat-Lab is a modular high-level library for embodied AI that works in conjunction with Habitat-Sim, a physics-based 3D simulator [README.md:14-26](). The architecture follows a layered design with clean abstractions between the environment interface, task definitions, agent embodiments, and simulator backend.

Title: High-Level Architecture
```mermaid
graph TD
    subgraph "High-Level Architecture"
        User["User Code/Applications"]
        HabitatLab["habitat (Habitat-Lab)"]
        HabitatSim["habitat_sim (Habitat-Sim)"]
        User --> HabitatLab
        HabitatLab --> HabitatSim
    end
```

Sources: [README.md:14-26]()

## Core Components and Abstractions

Habitat-Lab's architecture is built around several key abstractions that define the interfaces between different components of the system.

Title: Core Abstraction Architecture
```mermaid
graph TD
    subgraph "Core Abstractions"
        Env["habitat.core.env.Env<br>Environment interface"]
        RLEnv["habitat.core.env.RLEnv<br>RL environment with rewards"]
        Dataset["habitat.core.dataset.Dataset<br>Episode data"]
        Task["habitat.core.embodied_task.EmbodiedTask<br>Task definitions"]
        Measure["habitat.core.embodied_task.Measure<br>Performance metrics"]
        Simulator["habitat.sims.habitat_simulator.HabitatSim<br>Simulator interface"]
        
        Env --> Task
        Env --> Simulator
        Env --> Dataset
        RLEnv --> Env
        Task --> Measure
    end
```

Sources: [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:65-83](), [habitat-lab/habitat/tasks/nav/nav.py:81-105]()

### Environment (`Env`)

The `habitat.core.env.Env` class provides the central abstraction for the environment, connecting the simulator, task, and dataset components. It implements standardized interfaces for initialization, stepping through episodes, and resetting state.

Key responsibilities:
- Managing the lifecycle of episodes
- Coordinating interaction between tasks and the simulator
- Providing observation data from sensors
- Processing action requests

Sources: [examples/example.py:12-28]()

### Task System

Tasks in Habitat-Lab define the objectives, success criteria, and metrics for agents via `EmbodiedTask` [habitat-lab/habitat/tasks/nav/nav.py:20-24](). Specialized task suites include navigation (`NavigationTask`) and rearrangement (`RearrangeSim`) [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:65-66]().

Title: Task System Class Relationships
```mermaid
graph TD
    subgraph "Task System Code Entities"
        EmbodiedTask["habitat.core.embodied_task.EmbodiedTask"]
        NavigationEpisode["habitat.tasks.nav.nav.NavigationEpisode"]
        RearrangeSim["habitat.tasks.rearrange.rearrange_sim.RearrangeSim"]
        Measure["habitat.core.embodied_task.Measure"]
        OracleNavAction["habitat.tasks.rearrange.actions.oracle_nav_action.OracleNavAction"]
        
        EmbodiedTask --> NavigationEpisode
        EmbodiedTask --> RearrangeSim
        EmbodiedTask --> Measure
        EmbodiedTask --> OracleNavAction
    end
```

Sources: [habitat-lab/habitat/tasks/nav/nav.py:20-24](), [habitat-lab/habitat/tasks/nav/nav.py:81-105](), [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:65-66](), [habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py:22-31]()

### Sensor System

Sensors in Habitat-Lab provide observations to the agent. The sensor suite aggregates standard modalities like RGB (`HabitatSimRGBSensor`), Depth (`HabitatSimDepthSensor`), Semantic (`HabitatSimSemanticSensor`), and task-specific sensors such as `PointGoalSensor` and `InstanceImageGoalSensor` [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:107-205](), [habitat-lab/habitat/tasks/nav/nav.py:107-110](), [habitat-lab/habitat/tasks/nav/instance_image_nav_task.py:91-105]().

Title: Sensor System Code Entity Mapping
```mermaid
graph TD
    subgraph "Sensor System Code Entities"
        SensorSuite["habitat.core.simulator.SensorSuite"]
        Sensor["habitat.core.simulator.Sensor"]
        RGBSensor["habitat.sims.habitat_simulator.habitat_simulator.HabitatSimRGBSensor"]
        DepthSensor["habitat.sims.habitat_simulator.habitat_simulator.HabitatSimDepthSensor"]
        PointGoalSensor["habitat.tasks.nav.nav.PointGoalSensor"]
        InstanceImageGoalSensor["habitat.tasks.nav.instance_image_nav_task.InstanceImageGoalSensor"]
        
        SensorSuite --> Sensor
        Sensor --> RGBSensor
        Sensor --> DepthSensor
        Sensor --> PointGoalSensor
        Sensor --> InstanceImageGoalSensor
    end
```

Sources: [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:107-205](), [habitat-lab/habitat/tasks/nav/nav.py:107-110](), [habitat-lab/habitat/tasks/nav/instance_image_nav_task.py:91-105]()

### Action System

Actions define how agents interact with the environment through discrete movement actions (`MoveForwardAction`, `TurnLeftAction`), continuous velocity controls (`BaseVelAction`), or high-level procedural skills (`OracleNavAction`) [habitat-lab/habitat/config/default_structured_configs.py:166-198](), [habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py:22-47]().

Sources: [habitat-lab/habitat/config/default_structured_configs.py:166-198](), [habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py:22-47]()

## Core System Integration

The integration pipeline connects user applications, environment wrappers, task managers, and backend simulator engines.

Title: Core System Data Flow
```mermaid
graph TD
    subgraph "Integration Architecture"
        UserCode["examples.example.example"]
        Env["habitat.core.env.Env"]
        Task["EmbodiedTask"]
        Simulator["habitat.sims.habitat_simulator.HabitatSim"]
        Dataset["habitat.core.dataset.Dataset"]
        SensorSuite["habitat.core.simulator.SensorSuite"]
        ActionSpace["habitat.core.spaces.ActionSpace"]
        
        UserCode -- "reset(), step()" --> Env
        Env -- "get_observations()" --> Simulator
        Env -- "apply_action()" --> Simulator
        Env -- "get_current_episode()" --> Dataset
        Env -- "step()" --> Task
        Task -- "get_observation()" --> SensorSuite
        Task -- "step_action()" --> ActionSpace
        Simulator -- "render()" --> SensorSuite
    end
```

Sources: [examples/example.py:12-28](), [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:107-136]()

## Vector Environments for Parallel Execution

To support efficient training and evaluation, Habitat-Lab implements parallel environment execution through `VectorEnv` and `ThreadedVectorEnv` abstractions.

Sources: [README.md:14-25]()

## Configuration System

Habitat-Lab uses a structured configuration system based on Hydra and OmegaConf (`HabitatConfig`, `EnvironmentConfig`, `SimulatorConfig`) [habitat-lab/habitat/config/default_structured_configs.py:17-127]().

Sources: [habitat-lab/habitat/config/default_structured_configs.py:17-127]()

## Extensibility Points

Habitat-Lab's architecture is extensible via the global registry pattern (`habitat.core.registry.registry`) [habitat-lab/habitat/core/registry.py](). Users can register custom sensors, tasks, measures, and simulator backends without altering core source files [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:65](), [habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py:22]().

Sources: [habitat-lab/habitat/core/registry.py](), [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:65](), [habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py:22]()

## Implementation Details

Habitat-Lab is implemented in Python and interfaces with Habitat-Sim in C++ [README.md:14-26](). Key implementation patterns include:
- Registry pattern for dynamic component loading
- Typed structured configurations with OmegaConf
- Separation of concerns between observation collection (`SensorSuite`), kinematics (`RearrangeGraspManager`), and task evaluation (`Measure`)

Sources: [README.md:14-26](), [habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py:27-56]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-baselines/habitat_baselines/common/obs_transformers.py](habitat-baselines/habitat_baselines/common/obs_transformers.py)
- [habitat-baselines/habitat_baselines/rl/ddppo/data_generation/create_gibson_large_dataset.py](habitat-baselines/habitat_baselines/rl/ddppo/data_generation/create_gibson_large_dataset.py)
- [habitat-hitl/habitat_hitl/environment/episode_helper.py](habitat-hitl/habitat_hitl/environment/episode_helper.py)
- [habitat-lab/habitat/articulated_agent_controllers/humanoid_rearrange_controller.py](habitat-lab/habitat/articulated_agent_controllers/humanoid_rearrange_controller.py)
- [habitat-lab/habitat/config/default.py](habitat-lab/habitat/config/default.py)
- [habitat-lab/habitat/config/read_write.py](habitat-lab/habitat/config/read_write.py)
- [habitat-lab/habitat/core/dataset.py](habitat-lab/habitat/core/dataset.py)
- [habitat-lab/habitat/core/simulator.py](habitat-lab/habitat/core/simulator.py)
- [habitat-lab/habitat/tasks/nav/shortest_path_follower.py](habitat-lab/habitat/tasks/nav/shortest_path_follower.py)
- [test/test_baseline_trainers.py](test/test_baseline_trainers.py)

</details>



This document provides an overview of the fundamental concepts and structures used throughout the Habitat-Lab codebase. Habitat-Lab is a modular high-level library for developing embodied AI agents that can interact with 3D environments. Understanding these key concepts is essential for effective development with the platform.

For information about the high-level architecture, see [Architecture](#1.1). For specific environment details, see [Core Environment System](#2).

## Basic Terminology

Habitat-Lab consists of several core components that work together to enable embodied AI research:

| Term | Description |
|------|-------------|
| **Simulator** | The physics and rendering engine that powers the virtual environments (Habitat-Sim) |
| **Environment** | Wrapper around the simulator that provides a standard interface for RL tasks |
| **Episode** | A single instance of a task with specific starting conditions and goals |
| **Task** | A specific objective for the agent to accomplish (e.g., navigation, rearrangement) |
| **Sensor** | Component that provides observations from the environment to the agent |
| **Action** | Command sent by the agent to interact with the environment |
| **Measure** | Metric that evaluates agent performance on a task |

Sources: [habitat-lab/habitat/core/simulator.py:6-6](), [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:1-6](), [README.md:14-22]()

## Environment System Components

The environment system in Habitat-Lab follows a hierarchical design:

```mermaid
flowchart TD
    subgraph "Environment Hierarchy"
        Env["habitat.Env<br>Main environment interface"]
        RLEnv["habitat.RLEnv<br>Environment for RL tasks"]
        VecEnv["habitat.VectorEnv<br>Parallel environments"]
        ThreadedVecEnv["habitat.ThreadedVectorEnv<br>Threaded execution"]
    
        Sim["habitat_sim.Simulator<br>Physics and rendering"]
        HabitatSim["HabitatSim<br>Simulator wrapper"]
        RearrangeSim["RearrangeSim<br>Simulator for rearrangement tasks"]
    
        Env --> HabitatSim
        RLEnv --> Env
        VecEnv --> Env
        ThreadedVecEnv --> Env
        
        HabitatSim --> Sim
        RearrangeSim --> HabitatSim
    end
```

### Environments

- **`habitat.Env`**: The primary environment class that serves as an interface between the agent, task, and simulator. It manages the episode lifecycle and provides a standardized interface for environment interaction.

- **`habitat.RLEnv`**: Extends `Env` with specific interfaces for reinforcement learning, such as reward computation and episode termination conditions.

- **`habitat.VectorEnv`**: Handles multiple environments running in parallel processes for more efficient training. It's designed to improve sample efficiency during reinforcement learning.

- **`habitat.ThreadedVectorEnv`**: A variant of `VectorEnv` that uses threads instead of processes, improving debugging capabilities but potentially less efficient than `VectorEnv`.

Sources: [habitat-lab/habitat/core/vector_env.py:17-20](), [habitat-lab/habitat/core/vector_env.py:100-103]()

### Simulators

- **`HabitatSim`**: A wrapper around the Habitat-Sim engine that provides seamless integration with the experimentation framework. It manages scene loading, agent state, and sensor observations.

- **`RearrangeSim`**: An extension of `HabitatSim` with additional functionality for rearrangement tasks, including articulated object manipulation and robot control.

Sources: [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:270-275](), [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:65-67]()

## Task Structure

Tasks in Habitat-Lab define objectives for agents to complete within the environment:

```mermaid
flowchart TD
    subgraph "Task and Episode Structure"
        EmbodiedTask["EmbodiedTask<br>Base task class"]
        NavTask["NavigationTask<br>Navigation-based tasks"]
        RearrangeTask["RearrangeTask<br>Rearrangement tasks"]
        
        Episode["Episode<br>Task instance data"]
        NavEpisode["NavigationEpisode<br>Navigation specific data"]
        RearrangeEpisode["RearrangeEpisode<br>Rearrangement specific data"]
        
        Measure["Measure<br>Task evaluation metrics"]
        
        EmbodiedTask --> NavTask
        EmbodiedTask --> RearrangeTask
        
        Episode --> NavEpisode
        Episode --> RearrangeEpisode
        
        EmbodiedTask --> Episode
        EmbodiedTask --> Measure
    end
```

- **`EmbodiedTask`**: The base class for all tasks in Habitat-Lab. It defines the observation space, action space, measures, and the interface with the simulator.

- **Task Types**: Different tasks like `NavigationTask` and `RearrangeTask` extend the base task class to implement specific objectives and logic.

- **`Episode`**: Contains the necessary information to define a specific episode instance, including scene ID, starting position, and goals. It is defined by the `habitat.core.dataset.Episode` class [habitat-lab/habitat/core/dataset.py:58-82]().

- **`Measure`**: Metrics for evaluating agent performance on tasks, such as success rate, SPL (Success weighted by Path Length), or task-specific measures.

Sources: [examples/tutorials/nb_python/Habitat_Lab.py:217-246](), [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-50](), [habitat-lab/habitat/core/dataset.py:58-82]()

## Observations and Sensors

Agents perceive the environment through sensors that provide observations:

```mermaid
flowchart TD
    subgraph "Sensor and Observation Flow"
        SensorSuite["SensorSuite<br>Collection of sensors"]
        
        Sensor["Sensor<br>Base sensor class"]
        RGBSensor["RGBSensor<br>Visual RGB data"]
        DepthSensor["DepthSensor<br>Depth information"]
        SemanticSensor["SemanticSensor<br>Semantic annotations"]
        PositionSensor["PositionSensor<br>Agent position"]
        
        Observations["Observations<br>Sensor data dictionary"]
        
        SensorSuite --> Sensor
        Sensor --> RGBSensor
        Sensor --> DepthSensor
        Sensor --> SemanticSensor
        Sensor --> PositionSensor
        
        SensorSuite --> Observations
    end
```

- **`Sensor`**: Base class for all sensors. Sensors define their observation space and provide methods to get observations from the environment. The `habitat.core.simulator.Sensor` class [habitat-lab/habitat/core/simulator.py:73-87]() defines the core interface.

- **Sensor Types**: Various sensors inherit from the base class:
  - **`RGBSensor`**: Provides RGB images from the agent's perspective [habitat-lab/habitat/core/simulator.py:139-156]()
  - **`DepthSensor`**: Provides depth information [habitat-lab/habitat/core/simulator.py:159-175]()
  - **`SemanticSensor`**: Provides semantic annotations [habitat-lab/habitat/core/simulator.py:178-194]()
  - Task-specific sensors: For example, `TargetGoalSensor` for navigation tasks

- **`SensorSuite`**: A collection of sensors that are used by an agent. It aggregates observations from all sensors into a single dictionary.

- **`Observations`**: A dictionary that maps sensor names to their respective observations. This is represented by the `habitat.core.simulator.Observations` class [habitat-lab/habitat/core/simulator.py:113-138]().

Sources: [habitat-lab/habitat/core/simulator.py:73-113](), [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:100-228](), [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:30-82](), [habitat-lab/habitat/core/simulator.py:73-87](), [habitat-lab/habitat/core/simulator.py:139-156](), [habitat-lab/habitat/core/simulator.py:159-175](), [habitat-lab/habitat/core/simulator.py:178-194](), [habitat-lab/habitat/core/simulator.py:113-138]()

## Agent Interface

Agents interact with the environment through a standardized interface:

```mermaid
flowchart TD
    subgraph "Agent-Environment Interaction"
        Agent["Agent<br>Base agent interface"]
        env["habitat.Env<br>Environment"]
        action["Action<br>Agent commands"]
        obs["Observations<br>Sensor data"]
        reward["Reward<br>Task feedback"]
        
        Agent --"step(action)"--> env
        env --"observations"--> Agent
        env --"reward"--> Agent
        
        action --"input"--> env
        env --"output"--> obs
        env --"output"--> reward
    end
```

- **`Agent`**: Base class for all agents. Agents implement policies that map observations to actions.

- **Articulated Agents**: Special type of agents with articulated bodies, such as robots or humanoids.
  - **`MobileManipulator`**: Base class for mobile robot agents like `FetchRobot` or `SpotRobot`
  - **`KinematicHumanoid`**: Base class for humanoid agents, for example, `HumanoidRearrangeController` [habitat-lab/habitat/articulated_agent_controllers/humanoid_rearrange_controller.py:51-54]()

- **`ArticulatedAgentManager`**: Manages the creation, updating, and coordination of articulated agent instances in the environment.

Sources: [habitat-lab/habitat/tasks/rearrange/articulated_agent_manager.py:71-265](), [examples/tutorials/nb_python/Habitat_Lab.py:404-414](), [habitat-lab/habitat/articulated_agent_controllers/humanoid_rearrange_controller.py:51-54]()

## Action System

Actions define how agents interact with the environment:

```mermaid
flowchart TD
    subgraph "Action System"
        ActionSpace["ActionSpace<br>Possible actions"]
        
        subgraph "Navigation Actions"
            MoveForward["MoveForwardAction"]
            TurnLeft["TurnLeftAction"]
            TurnRight["TurnRightAction"]
            Stop["StopAction"]
        end
        
        subgraph "Rearrangement Actions"
            ArmAction["ArmAction<br>Manipulator control"]
            BaseVelocity["BaseVelocityAction<br>Robot movement"]
            GripAction["GripAction<br>Object grasping"]
        end
        
        ActionSpace --> MoveForward
        ActionSpace --> TurnLeft
        ActionSpace --> TurnRight
        ActionSpace --> Stop
        
        ActionSpace --> ArmAction
        ActionSpace --> BaseVelocity
        ActionSpace --> GripAction
    end
```

- **`ActionSpace`**: Defines the set of possible actions an agent can take in the environment. This is represented by the `habitat.core.simulator.ActionSpaceConfiguration` class [habitat-lab/habitat/core/simulator.py:41-53]().

- **Navigation Actions**: Simple discrete actions for navigation tasks:
  - **`MoveForwardAction`**: Move the agent forward
  - **`TurnLeftAction`/`TurnRightAction`**: Rotate the agent
  - **`StopAction`**: End the episode

- **Rearrangement Actions**: More complex actions for manipulation tasks:
  - **`ArmAction`**: Control an articulated robot arm
  - **`BaseVelocityAction`**: Control robot base movement
  - **`GripAction`**: Grasp and release objects

Sources: [habitat-lab/habitat/config/default_structured_configs.py:130-365](), [habitat-lab/habitat/core/simulator.py:41-53]()

## Object Interaction System

For rearrangement tasks, Habitat-Lab provides a comprehensive system for object interaction:

```mermaid
flowchart TD
    subgraph "Object Interaction"
        RearrangeSim["RearrangeSim<br>Rearrangement simulator"]
        GraspManager["RearrangeGraspManager<br>Object grasping"]
        ArticulatedObj["ArticulatedObject<br>Objects with joints"]
        RigidObj["RigidObject<br>Static objects"]
        
        RearrangeSim --> GraspManager
        RearrangeSim --> ArticulatedObj
        RearrangeSim --> RigidObj
        
        GraspManager --"grasps"--> RigidObj
        GraspManager --"manipulates"--> ArticulatedObj
    end
```

- **`RearrangeGraspManager`**: Manages the agent grasping onto rigid objects and the links of articulated objects.

- **Object Types**:
  - **Rigid Objects**: Static objects that can be picked up and placed
  - **Articulated Objects**: Objects with joints that can be manipulated (e.g., doors, drawers)

- **Collision System**: Detects and handles collisions between the agent, objects, and the environment.

Sources: [habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py:27-102](), [habitat-lab/habitat/tasks/rearrange/utils.py:86-200]()

## Evaluation System

Habitat-Lab provides a variety of metrics to evaluate agent performance:

```mermaid
flowchart TD
    subgraph "Evaluation System"
        Measure["Measure<br>Base metric class"]
        
        subgraph "Navigation Measures"
            Success["SuccessMeasure<br>Task completion"]
            SPL["SPLMeasure<br>Success weighted by Path Length"]
            Distance["DistanceToGoalMeasure<br>Distance tracking"]
        end
        
        subgraph "Rearrangement Measures"
            PickSuccess["RearrangePickSuccessMeasure"]
            PlaceSuccess["PlaceSuccessMeasure"]
            ForceMetric["RobotForceMeasurement"]
            ObjectDistance["ObjectToGoalDistance"]
        end
        
        Measure --> Success
        Measure --> SPL
        Measure --> Distance
        
        Measure --> PickSuccess
        Measure --> PlaceSuccess
        Measure --> ForceMetric
        Measure --> ObjectDistance
    end
```

- **`Measure`**: Base class for all metrics. Measures track and compute statistics about agent performance.

- **Navigation Measures**:
  - **`SuccessMeasure`**: Binary measure of task completion
  - **`SPLMeasure`**: Success weighted by Path Length, balancing task completion with efficiency
  - **`DistanceToGoalMeasure`**: Tracks agent's distance to the goal

- **Rearrangement Measures**:
  - **`RearrangePickSuccessMeasure`**: Measures if the agent successfully picked the correct object
  - **`PlaceSuccessMeasure`**: Measures if the agent placed the object at the correct location
  - **`RobotForceMeasurement`**: Measures the force applied by the robot during manipulation
  - **`ObjectToGoalDistance`**: Tracks the distance between objects and their goal positions

Sources: [habitat-lab/habitat/config/default_structured_configs.py:726-848](), [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:27-145]()

## Registration System

Habitat-Lab uses a registry pattern to manage and discover components:

```mermaid
flowchart TD
    subgraph "Registry System"
        Registry["baseline_registry<br>Component registration"]
        
        TaskRegistry["@registry.register_task<br>Task registration"]
        SensorRegistry["@registry.register_sensor<br>Sensor registration"]
        MeasureRegistry["@registry.register_measure<br>Measure registration"]
        SimRegistry["@registry.register_simulator<br>Simulator registration"]
        ObsTransformerRegistry["@baseline_registry.register_obs_transformer<br>Observation Transformer registration"]
        
        Registry --> TaskRegistry
        Registry --> SensorRegistry
        Registry --> MeasureRegistry
        Registry --> SimRegistry
        Registry --> ObsTransformerRegistry
    end
```

- **`registry`**: Central registry that manages component registration and discovery. The `baseline_registry` [test/test_baseline_trainers.py:24]() is an example of such a registry.

- **Registration Decorators**:
  - **`@registry.register_task`**: Register a new task type
  - **`@registry.register_sensor`**: Register a new sensor type
  - **`@registry.register_measure`**: Register a new measure type
  - **`@registry.register_simulator`**: Register a new simulator type
  - **`@baseline_registry.register_obs_transformer`**: Register an observation transformer, as seen in `ResizeShortestEdge` [habitat-baselines/habitat_baselines/common/obs_transformers.py:69]() and `CenterCropper` [habitat-baselines/habitat_baselines/common/obs_transformers.py:155]().

- This system allows for easy extension of Habitat-Lab with custom components.

Sources: [examples/tutorials/nb_python/Habitat_Lab.py:265-269](), [examples/tutorials/nb_python/Habitat_Lab.py:324-349](), [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:270-270](), [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:65-65](), [test/test_baseline_trainers.py:24](), [habitat-baselines/habitat_baselines/common/obs_transformers.py:69](), [habitat-baselines/habitat_baselines/common/obs_transformers.py:155]()

## Configuration System

Habitat-Lab uses a hierarchical configuration system based on OmegaConf:

```mermaid
flowchart TD
    subgraph "Configuration System"
        Config["habitat.get_config()<br>Load configuration"]
        
        SimConfig["SimulatorConfig<br>Simulator settings"]
        TaskConfig["TaskConfig<br>Task definition"]
        DatasetConfig["DatasetConfig<br>Dataset settings"]
        
        read_write["habitat.config.read_write<br>Modify config"]
        
        Config --> SimConfig
        Config --> TaskConfig
        Config --> DatasetConfig
        
        read_write --> Config
    end
```

- **Configuration Loading**: Configurations are loaded using `habitat.get_config()` [habitat-lab/habitat/config/default.py:115-119]().

- **Configuration Types**:
  - **`SimulatorConfig`**: Settings for the simulator [habitat-lab/habitat/config/default_structured_configs.py:19]()
  - **`TaskConfig`**: Definition of tasks and their parameters
  - **`DatasetConfig`**: Dataset path, split, and other settings

- **`habitat.config.read_write`**: Context manager for safely modifying configuration objects [habitat-lab/habitat/config/read_write.py:12-29]().

Sources: [habitat-lab/habitat/config/read_write.py:12-29](), [examples/tutorials/nb_python/Habitat_Lab.py:118-126](), [habitat-lab/habitat/config/default.py:115-119](), [habitat-lab/habitat/config/default_structured_configs.py:19]()

## Dataset System

Habitat-Lab provides a unified interface for working with datasets:

```mermaid
flowchart TD
    subgraph "Dataset System"
        Dataset["Dataset<br>Episode collection"]
        Episode["Episode<br>Task instance"]
        
        Dataset --"contains"--> Episode
        
        EpisodeIterator["get_episode_iterator()<br>Episode iteration"]
        SceneDataset["get_scene_episodes()<br>Scene-specific episodes"]
        
        Dataset --> EpisodeIterator
        Dataset --> SceneDataset
    end
```

- **`Dataset`**: Collection of episodes for a specific task. The base class is `habitat.core.dataset.Dataset` [habitat-lab/habitat/core/dataset.py:111-114]().

- **`Episode`**: Contains all the information needed for a single task instance, including scene ID, starting position, and goal. The base class is `habitat.core.dataset.Episode` [habitat-lab/habitat/core/dataset.py:58-82]().

- **Dataset Operations**:
  - **`get_episode_iterator()`**: Iterate through episodes [habitat-lab/habitat/core/dataset.py:181-192]()
  - **`get_scene_episodes()`**: Get episodes for a specific scene [habitat-lab/habitat/core/dataset.py:163-171]()
  - **`get_splits()`**: Split dataset for training, validation, etc.

Sources: [test/test_dataset.py:15-27](), [test/test_dataset.py:207-241](), [habitat-lab/habitat/core/dataset.py:111-114](), [habitat-lab/habitat/core/dataset.py:58-82](), [habitat-lab/habitat/core/dataset.py:181-192](), [habitat-lab/habitat/core/dataset.py:163-171]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [DATASETS.md](DATASETS.md)
- [DETAILS.md](DETAILS.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- [examples/example.py](examples/example.py)
- [examples/vln_benchmark.py](examples/vln_benchmark.py)
- [examples/vln_reference_path_follower_example.py](examples/vln_reference_path_follower_example.py)
- [habitat-baselines/MANIFEST.in](habitat-baselines/MANIFEST.in)
- [habitat-baselines/setup.py](habitat-baselines/setup.py)
- [habitat-lab/MANIFEST.in](habitat-lab/MANIFEST.in)
- [habitat-lab/setup.py](habitat-lab/setup.py)
- [mypy.ini](mypy.ini)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)
- [test/test_object_nav_task.py](test/test_object_nav_task.py)

</details>



## Purpose and Scope
This document covers the installation, environment configuration, dataset setup, Docker image deployment, and troubleshooting procedures for `habitat-lab`, `habitat-baselines`, and associated frameworks. It details the technical prerequisites, dependency management, package installation workflows, and environment verification pipelines.

Sources: `README.md:1-228`, `habitat-lab/setup.py:1-89`

---

## 1. Conda Environment and Core Prerequisites
Habitat-Lab requires specific versions of Python and CMake to compile and run simulation components and machine learning backends [README.md:86-89](). 

The core requirements include:
* **Python**: `>=3.9` (up to `3.11`) [`habitat-lab/setup.py:79-81]()
* **CMake**: `>=3.14.0` [README.md:86]()
* **Physics engine**: Bullet physics integrated via `habitat-sim` [README.md:92-95]()

To provision the base environment using Conda:
```bash
conda create -n habitat python=3.9 cmake=3.14.0
conda activate habitat
```
[README.md:86-89]()

Sources: `README.md:80-112`, `habitat-lab/setup.py:55-88`

---

## 2. Package Installation Workflow
Habitat-Lab installation is partitioned into independent packages (`habitat-sim`, `habitat-lab`, `habitat-baselines`, and HITL extensions). 

```mermaid
graph TD
    sub5[""Conda Env Setup""] --> sub6[""habitat.Env / make_dataset""]
    sub6 --> sub7[""habitat-lab Core Setup""]
    sub7 --> sub8[""habitat-baselines RL Pipeline""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Package installation hierarchy bridging installation commands to core runtime components.*

The installation sequence proceeds as follows:
1. **Habitat-Sim Installation**: Install the core simulation engine with Bullet physics support [README.md:92-95]():
   ```bash
   conda install habitat-sim withbullet -c conda-forge -c aihabitat
   ```
2. **Habitat-Lab Installation**: Clone the repository and install the core library in editable mode [README.md:100-104]():
   ```bash
   git clone --branch stable https://github.com/facebookresearch/habitat-lab.git
   cd habitat-lab
   pip install -e habitat-lab
   ```
3. **Habitat-Baselines Installation**: Install reinforcement learning and imitation learning modules [README.md:105-111]():
   ```bash
   pip install -e habitat-baselines
   ```

Sources: `README.md:80-112`, `habitat-lab/setup.py:55-88`, `Dockerfile:40-54`

---

## 3. Dataset Setup and Management
Habitat expects a structured `data/` directory layout containing scene geometries and task episode files [DATASETS.md:1-2]() (`ObjectNav`, `PointNav`, `Rearrange`, etc.).

```mermaid
graph TD
    sub9[""Download Archive .zip""] --> sub10[""DATASETS.md Extraction""]
    sub10 --> sub11[""ObjectNavDatasetV1.check_config_paths_exist""]
    sub11 --> sub12[""habitat.datasets.make_dataset""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Dataset pipeline mapping raw archives to `ObjectNavDatasetV1` validation and loading via `make_dataset`.*

### Directory Layout and Archives
| Task / Asset Type | Dataset Class | Extract Path | Archive Size |
| :--- | :--- | :--- | :--- |
| **ReplicaCAD Rearrange** | `RearrangeDatasetV0` [DATASETS.md:21]() | `data/datasets/rearrange_pick/replica_cad/v0/` [DATASETS.md:21]() | 11 MB [DATASETS.md:21]() |
| **PointNav (Gibson)** | `PointNavDatasetV1` [DATASETS.md:22]() | `data/datasets/pointnav/gibson/v1/` [DATASETS.md:22]() | 385 MB [DATASETS.md:22]() |
| **ObjectNav (MP3D)** | `ObjectNavDatasetV1` [DATASETS.md:27, test/test_object_nav_task.py:17]() | `data/datasets/objectnav/mp3d/v1/` [DATASETS.md:27]() | 170 MB [DATASETS.md:27]() |
| **HM3D Semantics v0.2** | `ObjectNavDatasetV1` [DATASETS.md:29]() | `data/datasets/objectnav/hm3d/v2/` [DATASETS.md:29]() | 245 MB [DATASETS.md:29]() |

Verification of dataset path existence is executed programmatically prior to environment instantiation using `ObjectNavDatasetV1.check_config_paths_exist()` [test/test_object_nav_task.py:53]().

Sources: `DATASETS.md:1-34`, `test/test_object_nav_task.py:51-68`

---

## 4. Docker Container Image Configuration
For reproducible containerized deployments, Habitat provides a multi-stage `Dockerfile` based on NVIDIA CUDA images [Dockerfile:1-53]().

Key configuration steps in the container build:
* **Base Image**: `nvidia/cudagl:10.1-devel-ubuntu16.04` (or modern equivalents) [Dockerfile:2]()
* **System Packages**: Installs build essentials, git, cmake 3.14.0, and graphics library headers (`libglfw3-dev`, `libglm-dev`, `libegl1-mesa-dev`) [Dockerfile:5-38]()
* **Conda Environment**: Creates a dedicated `habitat` environment running Python [Dockerfile:41]()
* **Habitat-Sim & Lab**: Clones stable branches recursively, compiles `habitat-sim` with GUI viewers disabled (`HABITAT_BUILD_GUI_VIEWERS=OFF`), and installs `habitat-lab` in editable mode [Dockerfile:44-49]()
* **Logging Controls**: Suppresses verbose Magnum and GLOG warnings via environment variables:
  ```dockerfile
  ENV GLOG_minloglevel=2
  ENV MAGNUM_LOG="quiet"
  ```
  [Dockerfile:51-53]()

Sources: `Dockerfile:1-54`

---

## 5. Verification, Testing, and Troubleshooting
Once installation is complete, the environment and installed packages can be verified using the test suite and verification scripts.

### Running Verification Scripts
To test basic environment initialization and stepping via the Gym API, run `examples/example.py` [examples/example.py:15-27]():
```python
with gym.make("HabitatRenderPick-v0") as env:
    observations = env.reset()
    terminal = False
    while not terminal:
        observations, reward, terminal, info = env.step(env.action_space.sample())
```
[examples/example.py:15-25]()

### Automated Testing Suite
Pytest is used to validate task logic and dataset serialization [test/test_object_nav_task.py:24-40](). To run the test suite for ObjectNav datasets and tasks:
```bash
pytest test/test_object_nav_task.py
```
[test/test_object_nav_task.py:51-160]()

### Troubleshooting Common Issues
* **Missing Dataset Errors**: If `ObjectNavDatasetV1.check_config_paths_exist()` returns `False`, verify that dataset symlinks or physical folders are correctly unpacked under `data/datasets/` [test/test_object_nav_task.py:53-54]() [DATASETS.md:1-2]().
* **Headless Rendering Failures**: Ensure EGL is correctly exposed when running inside Docker containers by checking `libegl1-mesa-dev` installation [Dockerfile:17]() and setting `EGL_DEVICE_ID`.
* **Conda/CMake Version Conflicts**: Ensure CMake is `>=3.14.0` [README.md:86]() and Python matches `3.9+` [README.md:86]() to prevent compilation errors during `habitat-sim` native bindings setup.

Sources: `examples/example.py:7-31`, `test/test_object_nav_task.py:24-68`, `setup.cfg:1-36`, `mypy.ini:1-42`

---

# Page: Core Environment System

# Core Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-baselines/habitat_baselines/common/obs_transformers.py](habitat-baselines/habitat_baselines/common/obs_transformers.py)
- [habitat-baselines/habitat_baselines/rl/ddppo/data_generation/create_gibson_large_dataset.py](habitat-baselines/habitat_baselines/rl/ddppo/data_generation/create_gibson_large_dataset.py)
- [habitat-lab/habitat/articulated_agent_controllers/humanoid_rearrange_controller.py](habitat-lab/habitat/articulated_agent_controllers/humanoid_rearrange_controller.py)
- [habitat-lab/habitat/config/default.py](habitat-lab/habitat/config/default.py)
- [habitat-lab/habitat/config/read_write.py](habitat-lab/habitat/config/read_write.py)
- [habitat-lab/habitat/core/batch_rendering/env_batch_renderer.py](habitat-lab/habitat/core/batch_rendering/env_batch_renderer.py)
- [habitat-lab/habitat/core/simulator.py](habitat-lab/habitat/core/simulator.py)
- [habitat-lab/habitat/tasks/nav/shortest_path_follower.py](habitat-lab/habitat/tasks/nav/shortest_path_follower.py)
- [test/test_baseline_trainers.py](test/test_baseline_trainers.py)
- [test/test_habitat_env.py](test/test_habitat_env.py)

</details>



The Core Environment System provides the foundational architecture for running, managing, and interacting with simulations in Habitat-Lab. It coordinates the simulator backend, task definitions, observation suites, parallel execution loops, and configuration management to offer a unified interface for embodied AI research.

This page serves as a high-level overview. For deep technical details, refer to the child pages:
- [Habitat Env](#2.1) — Detailed explanation of `habitat.Env`, `RLEnv`, `EmbodiedTask`, episode iteration and the Gym wrapper.
- [Vector Environments](#2.2) — Parallel environments (`VectorEnv`, `ThreadedVectorEnv`) and batch rendering (`EnvBatchRenderer`) for efficient training.
- [Sensors and Observations](#2.3) — The sensor system, `SensorSuite`, observation spaces, noise models and lab sensors.
- [Configuration System](#2.4) — Hydra/OmegaConf structured configs, `get_config`, `read_write`, config directory layout and `CONFIG_KEYS`.

---

## Architecture Overview

The environment system acts as the core orchestrator binding simulation states, agent actions, observation spaces, and experiment configurations together.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Env["habitat.core.env.Env"]
        RLEnv["habitat.core.env.RLEnv"]
        VectorEnv["habitat.core.vector_env.VectorEnv"]
        Simulator["habitat.core.simulator.Simulator"]
        SensorSuite["habitat.core.simulator.SensorSuite"]
    end

    subgraph "Natural Language Space"
        CoreEnv["Core Environment"]
        RLInterface["Reinforcement Learning Wrapper"]
        ParallelExec["Parallel Vector Environment"]
        SimBackend["Simulation Backend"]
        ObsManager["Observation Suite"]
    end

    CoreEnv --> Env
    RLInterface --> RLEnv
    ParallelExec --> VectorEnv
    SimBackend --> Simulator
    ObsManager --> SensorSuite

    Env --> Simulator
    Env --> SensorSuite
    RLEnv --> Env
    VectorEnv --> Env

    style Env fill:#ddd,stroke:#333,stroke-width:2px
    style RLEnv fill:#ddd,stroke:#333,stroke-width:2px
    style VectorEnv fill:#ddd,stroke:#333,stroke-width:2px
```
Sources: [test/test_habitat_env.py:35-52](), [habitat-lab/habitat/core/simulator.py:74-112]()

---

## 2.1 Habitat Env

The core environment abstraction is embodied by `habitat.Env` and its reinforcement learning extension `habitat.RLEnv`. These classes manage the lifecycle of episodes loaded from a dataset, interact with the underlying simulator backend, process actions through `EmbodiedTask`, and expose standard step and reset interfaces [test/test_habitat_env.py:35-52](). Additionally, Gymnasium wrappers (`HabGymWrapper`) allow seamless integration with standard RL libraries [test/test_habitat_env.py:23-24]().

For detailed information on environment initialization, episode iteration, task execution, and Gym wrappers, see [Habitat Env](#2.1).

Sources: [test/test_habitat_env.py:23-52](), [test/test_habitat_env.py:206-242]()

---

## 2.2 Vector Environments

To accelerate reinforcement learning training, Habitat-Lab supports parallel environment execution through `VectorEnv` (process-based) and `ThreadedVectorEnv` (thread-based) [test/test_habitat_env.py:98-187](). These classes execute multiple environment instances concurrently and aggregate their observations, rewards, and termination flags. Furthermore, `EnvBatchRenderer` optimizes rendering across multiple environments by pre-loading composite assets and batching rendering commands [habitat-lab/habitat/core/batch_rendering/env_batch_renderer.py:37-49]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        VecEnv["habitat.core.vector_env.VectorEnv"]
        ThreadEnv["habitat.core.vector_env.ThreadedVectorEnv"]
        BatchRend["habitat.core.batch_rendering.env_batch_renderer.EnvBatchRenderer"]
    end

    subgraph "Natural Language Space"
        ProcessParallel["Process-Based Vectorized Environment"]
        ThreadParallel["Thread-Based Vectorized Environment"]
        OptimizedBatchRenderer["Optimized Batch Renderer"]
    end

    ProcessParallel --> VecEnv
    ThreadParallel --> ThreadEnv
    OptimizedBatchRenderer --> BatchRend

    VecEnv --> BatchRend

    style VecEnv fill:#ddd,stroke:#333,stroke-width:2px
    style ThreadEnv fill:#ddd,stroke:#333,stroke-width:2px
    style BatchRend fill:#ddd,stroke:#333,stroke-width:2px
```
Sources: [test/test_habitat_env.py:98-187](), [habitat-lab/habitat/core/batch_rendering/env_batch_renderer.py:37-49]()

For comprehensive details on parallel execution methods, start start methods (`forkserver`, `spawn`), and batch rendering pipelines, see [Vector Environments](#2.2).

---

## 2.3 Sensors and Observations

Observations are collected via the sensor framework centered around `Sensor`, `SensorSuite`, and specialized classes like `RGBSensor`, `DepthSensor`, and `SemanticSensor` [habitat-lab/habitat/core/simulator.py:74-194](). The `SensorSuite` aggregates outputs from multiple sensors into a unified observation dictionary conforming to defined `gym.Space` observation spaces.

For details on custom lab sensors, observation spaces, and noise models, see [Sensors and Observations](#2.3).

Sources: [habitat-lab/habitat/core/simulator.py:74-194]()

---

## 2.4 Configuration System

Habitat-Lab utilizes Hydra and OmegaConf structured configurations to manage hierarchical experiment setups [habitat-lab/habitat/config/default.py:13-21](). The configuration entry point `get_config()` combines YAML files and runtime overrides, while `read_write()` provides temporary context managers to modify frozen configuration nodes [habitat-lab/habitat/config/default.py:115-140](), [habitat-lab/habitat/config/read_write.py:12-29]().

For detailed documentation on configuration keys, structured config classes, and directory layouts, see [Configuration System](#2.4).

Sources: [habitat-lab/habitat/config/default.py:115-140](), [habitat-lab/habitat/config/read_write.py:12-29]()

---

# Page: Habitat Env

# Habitat Env

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-lab/habitat/core/batch_rendering/env_batch_renderer.py](habitat-lab/habitat/core/batch_rendering/env_batch_renderer.py)
- [habitat-lab/habitat/core/env.py](habitat-lab/habitat/core/env.py)
- [habitat-lab/habitat/gym/gym_definitions.py](habitat-lab/habitat/gym/gym_definitions.py)
- [habitat-lab/habitat/gym/gym_wrapper.py](habitat-lab/habitat/gym/gym_wrapper.py)
- [habitat-lab/habitat/tasks/__init__.py](habitat-lab/habitat/tasks/__init__.py)
- [habitat-lab/habitat/utils/env_utils.py](habitat-lab/habitat/utils/env_utils.py)
- [test/test_gym_wrapper.py](test/test_gym_wrapper.py)
- [test/test_habitat_env.py](test/test_habitat_env.py)

</details>



## Purpose and Scope

This document provides a detailed technical explanation of the core environment system in Habitat Lab, specifically focusing on `habitat.Env`, `RLEnv`, `EmbodiedTask`, episode iteration mechanisms, and the OpenAI Gym wrapper (`HabGymWrapper`). It outlines how datasets, task definitions, and physical simulators are coupled into a unified training and evaluation loop.

Sources: 
- [habitat-lab/habitat/core/env.py:39-138]()
- [habitat-lab/habitat/gym/gym_wrapper.py:164-182]()

---

## Architecture and Component Data Flow

The Habitat environment infrastructure bridges natural language task descriptions and high-level agent policies with underlying concrete Python code entities. The diagram below maps conceptual system roles to their corresponding codebase classes and functions.

```mermaid
graph TD
    subgraph "Natural Language & Policy Space"
        Agent["Agent Policy"]
        TaskDesc["Task Definition<br>('Pick', 'PointNav')"]
    end

    subgraph "Code Entity Space"
        GymWrapper["habitat.gym.gym_wrapper.HabGymWrapper"]
        EnvClass["habitat.core.env.Env"]
        RLEnvClass["habitat.core.env.RLEnv"]
        DatasetClass["habitat.core.dataset.Dataset"]
        SimClass["habitat.core.simulator.Simulator"]
        TaskClass["habitat.core.embodied_task.EmbodiedTask"]
    end

    Agent -->|"actions"| GymWrapper
    GymWrapper -->|"continuous_vector_action_to_hab_dict"| RLEnvClass
    RLEnvClass -->|"wraps"| EnvClass
    EnvClass -->|"_sim = make_sim()"| SimClass
    EnvClass -->|"_task = make_task()"| TaskClass
    EnvClass -->|"_dataset = make_dataset()"| DatasetClass
```

Sources:
- [habitat-lab/habitat/core/env.py:70-138]()
- [habitat-lab/habitat/gym/gym_wrapper.py:126-182]()
- [habitat-lab/habitat/gym/gym_definitions.py:49-61]()

---

## `habitat.Env` and `RLEnv` Implementation

The fundamental environment class is `habitat.Env` [habitat-lab/habitat/core/env.py:39](). It integrates three primary entities: a `dataset` of episodes, a `simulator` (`_sim`), and an `EmbodiedTask` (`_task`).

### Core Class Structure and Initialization
During initialization (`Env.__init__`), the environment parses the configuration (`DictConfig`), loads the dataset via `make_dataset()`, sets up the first episode, initializes the simulator via `make_sim()`, and instantiates the task via `make_task()` [habitat-lab/habitat/core/env.py:70-123]().

```mermaid
graph TD
    Init["Env.__init__(config, dataset)"] --> CheckDataset["Dataset Provided?"]
    CheckDataset -->|Yes| SetupIter["_setup_episode_iterator()"]
    CheckDataset -->|No| LoadDataset["make_dataset()"]
    SetupIter --> MakeSim["_sim = make_sim()"]
    LoadDataset --> MakeSim
    MakeSim --> MakeTask["_task = make_task()"]
    MakeTask --> SetupSpaces["Build observation_space & action_space"]
```

Sources:
- [habitat-lab/habitat/core/env.py:70-135]()

### `RLEnv` Extension
For reinforcement learning workflows, `habitat.RLEnv` provides an abstract base class that subclasses or wraps `Env`, requiring the implementation of task-specific reward functions, termination conditions, and auxiliary information dictionaries [test/test_habitat_env.py:35-53]().

```python
class DummyRLEnv(habitat.RLEnv):
    def __init__(self, config, dataset=None):
        super(DummyRLEnv, self).__init__(config, dataset)

    def get_reward_range(self):
        return -1.0, 1.0

    def get_reward(self, observations):
        return 0.0

    def get_done(self, observations):
        return self._env.episode_over

    def get_info(self, observations):
        return {}
```

Sources:
- [test/test_habitat_env.py:35-53]()

---

## Episode Iteration and Dataset Management

Episodes represent discrete task instances with specific scene IDs, initial agent states, and targets. The `Env` class manages episode progression via an `EpisodeIterator` supplied by the dataset [habitat-lab/habitat/core/env.py:27-149]().

### Episode Lifecycle Properties
- `current_episode`: Retrieves or explicitly overrides the active `Episode` object [habitat-lab/habitat/core/env.py:152-163]().
- `episode_iterator`: Manages iteration through dataset episodes according to sorting, cycling, and seeding options [habitat-lab/habitat/core/env.py:139-173]().
- `episodes`: Provides direct access to the underlying list of dataset episodes [habitat-lab/habitat/core/env.py:175-195]().

Sources:
- [habitat-lab/habitat/core/env.py:139-195]()

---

## OpenAI Gym Wrapper (`HabGymWrapper`)

To interface Habitat with standard reinforcement learning frameworks, `HabGymWrapper` converts `RLEnv` environments into standard OpenAI Gym compatible environments [habitat-lab/habitat/gym/gym_wrapper.py:164-182]().

### Action Space and Observation Conversion
- **Action Spaces**: `create_action_space()` inspects the original task action space and maps complex mappings into either flat `gym.spaces.Box` (for continuous control) or `gym.spaces.Discrete` spaces [habitat-lab/habitat/gym/gym_wrapper.py:102-124]().
- **Action Translation**: `continuous_vector_action_to_hab_dict()` unpacks flat NumPy action vectors into structured dictionaries accepted by Habitat task action controllers [habitat-lab/habitat/gym/gym_wrapper.py:126-161]().

```mermaid
graph TD
    GymInput["gym.Env.step(action: np.ndarray)"] --> ConvertAction["continuous_vector_action_to_hab_dict()"]
    ConvertAction --> HabStep["Env.step(action_dict)"]
    HabStep --> SimStep["Simulator & EmbodiedTask step"]
    SimStep --> GetObs["Collect Observations & Metrics"]
    GetObs --> GymReturn["Return (obs, reward, done, info)"]
```

Sources:
- [habitat-lab/habitat/gym/gym_wrapper.py:102-161]()
- [test/test_gym_wrapper.py:49-76]()

### Pre-Registered Gym Tasks
Habitat automatically registers standard tasks into the Gym registry using identifiers defined in `PRE_REGISTERED_GYM_TASKS` [habitat-lab/habitat/gym/gym_definitions.py:26-40](). Examples include `HabitatPick-v0`, `HabitatNavToObj-v0`, and `HabitatTidyHouse-v0` [test/test_gym_wrapper.py:189-214]().

Sources:
- [habitat-lab/habitat/gym/gym_definitions.py:26-40]()
- [test/test_gym_wrapper.py:189-214]()

---

# Page: Vector Environments

# Vector Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-baselines/habitat_baselines/common/tensor_dict.py](habitat-baselines/habitat_baselines/common/tensor_dict.py)
- [habitat-baselines/habitat_baselines/il/data/nav_data.py](habitat-baselines/habitat_baselines/il/data/nav_data.py)
- [habitat-baselines/habitat_baselines/il/trainers/pacman_trainer.py](habitat-baselines/habitat_baselines/il/trainers/pacman_trainer.py)
- [habitat-baselines/habitat_baselines/utils/common.py](habitat-baselines/habitat_baselines/utils/common.py)
- [habitat-baselines/habitat_baselines/utils/visualizations/utils.py](habitat-baselines/habitat_baselines/utils/visualizations/utils.py)
- [habitat-lab/habitat/core/batch_rendering/README.md](habitat-lab/habitat/core/batch_rendering/README.md)
- [habitat-lab/habitat/core/batch_rendering/__init__.py](habitat-lab/habitat/core/batch_rendering/__init__.py)
- [habitat-lab/habitat/core/batch_rendering/env_batch_renderer_constants.py](habitat-lab/habitat/core/batch_rendering/env_batch_renderer_constants.py)
- [habitat-lab/habitat/core/utils.py](habitat-lab/habitat/core/utils.py)
- [habitat-lab/habitat/core/vector_env.py](habitat-lab/habitat/core/vector_env.py)
- [habitat-lab/habitat/utils/visualizations/maps.py](habitat-lab/habitat/utils/visualizations/maps.py)
- [habitat-lab/habitat/utils/visualizations/utils.py](habitat-lab/habitat/utils/visualizations/utils.py)

</details>



Vector Environments in Habitat-Lab provide an interface for running multiple simulation environments in parallel. This mechanism is crucial for efficiently collecting training data in reinforcement learning systems, allowing agents to gather experience across multiple environments simultaneously. For information about individual environments, see [Habitat Env](#2.1).

## Purpose and Overview

The `VectorEnv` and `ThreadedVectorEnv` classes enable parallel environment execution by running multiple environments either in separate processes or threads. This parallelization provides several key benefits:

1.  **Training Efficiency**: Significantly speeds up data collection for reinforcement learning algorithms
2.  **Resource Utilization**: Makes better use of multicore CPUs and GPU resources
3.  **Batch Operations**: Enables optimized batch rendering of visual observations across environments
4.  **Environment Diversity**: Allows agents to train on diverse scenarios concurrently

```mermaid
graph TD
    subgraph "Vector Environment System"
        VectorEnv["VectorEnv<br>Process-based parallel environments"]
        ThreadedVectorEnv["ThreadedVectorEnv<br>Thread-based parallel environments"]
        EnvBatchRenderer["EnvBatchRenderer<br>Optimized batch rendering"]
        EnvQueue["Environment Queues<br>Inter-process communication"]
    end

    subgraph "Base Environment"
        HabitatEnv["habitat.Env<br>Individual environment"]
        Simulator["habitat_sim.Simulator<br>Physics and rendering"]
        Dataset["Dataset<br>Episodes and scenes"]
    end

    subgraph "Client Code"
        RLAlgo["RL Algorithm<br>Trainer/Policy"]
        ObsProcessor["Observation Processor"]
    end

    RLAlgo -->|"step(actions)"| VectorEnv
    VectorEnv -->|"run N environments"| HabitatEnv
    ThreadedVectorEnv -->|"run N environments"| HabitatEnv
    HabitatEnv --> Simulator
    HabitatEnv --> Dataset
    VectorEnv --> EnvBatchRenderer
    EnvBatchRenderer -->|"optimize rendering"| Simulator
    VectorEnv -->|"manage communication"| EnvQueue
    VectorEnv -->|"return observations"| ObsProcessor
    ObsProcessor -->|"processed observations"| RLAlgo
```

Sources:
- [habitat-lab/habitat/core/vector_env.py:135-142]()
- [habitat-lab/habitat/core/batch_rendering/env_batch_renderer.py:37-48]()

## Creating Vector Environments

Vector environments can be created by providing a function to make individual environments and arguments for each environment instance:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant VecEnv as "VectorEnv"
    participant Processes as "Environment Processes"
    participant BatchRenderer as "Batch Renderer"
    
    Client->>VecEnv: Create with make_env_fn, env_fn_args
    VecEnv->>Processes: Spawn N environment processes
    VecEnv->>BatchRenderer: Initialize (optional)
    Processes-->>VecEnv: Return spaces information
    VecEnv-->>Client: Ready for interaction
```

The constructor for `VectorEnv` [habitat-lab/habitat/core/vector_env.py:155-179]() takes several important arguments:

-   `make_env_fn`: A function which creates a single environment. An environment can be of type `habitat.Env` or `habitat.RLEnv`.
-   `env_fn_args`: A tuple of tuples of arguments to pass to the `make_env_fn`.
-   `auto_reset_done`: If `True`, environments automatically reset when an episode is done.
-   `multiprocessing_start_method`: The multiprocessing method used to spawn worker processes. Valid methods are `{'spawn', 'forkserver', 'fork'}`. `forkserver` is the recommended method as it works well with CUDA.
-   `workers_ignore_signals`: Whether workers will ignore `SIGINT` and `SIGTERM` and only exit when `close()` is called.

Example usage:

```python
env_fn_args = tuple(zip(configs, datasets, range(num_envs)))
with habitat.VectorEnv(
    make_env_fn=make_dummy_env_func,
    env_fn_args=env_fn_args,
    multiprocessing_start_method="forkserver",
) as envs:
    observations = envs.reset()
    # Use the environments...
```

Sources:
- [habitat-lab/habitat/core/vector_env.py:155-179]()

## Core Interface

Vector environments provide a synchronous interface to interact with multiple environments simultaneously:

| Method | Description |
|:-------|:------------|
| `reset()` | Reset all environments and return initial observations. [habitat-lab/habitat/core/vector_env.py:300-310]() |
| `step(actions)` | Execute actions in all environments and return (observations, rewards, dones, infos). [habitat-lab/habitat/core/vector_env.py:312-340]() |
| `render(mode="rgb_array")` | Render all environments and return as a tiled image. [habitat-lab/habitat/core/vector_env.py:342-359]() |
| `call(method_names)` | Call methods on all environments. [habitat-lab/habitat/core/vector_env.py:361-374]() |
| `call_at(index, method_name, args)` | Call a method on a specific environment. [habitat-lab/habitat/core/vector_env.py:376-387]() |
| `pause_at(index)` | Pause a specific environment. [habitat-lab/habitat/core/vector_env.py:389-397]() |
| `resume_all()` | Resume all paused environments. [habitat-lab/habitat/core/vector_env.py:399-407]() |
| `close()` | Close all environments and release resources. [habitat-lab/habitat/core/vector_env.py:409-426]() |

The environments run in separate processes (or threads) and communicate through a queue system. When using with the context manager, environments are automatically closed when exiting the context.

Sources:
- [habitat-lab/habitat/core/vector_env.py:300-426]()

## Process vs. Thread Based Implementations

Habitat provides two main implementations for vector environments:

1.  **`VectorEnv`**: Uses separate processes for each environment, providing true parallelism but with higher communication overhead. [habitat-lab/habitat/core/vector_env.py:135-142]()
2.  **`ThreadedVectorEnv`**: Uses threads for each environment, which is lighter weight but subject to Python's Global Interpreter Lock (GIL).

```mermaid
graph TD
    subgraph "VectorEnv Implementation"
        VE["VectorEnv"]
        EQ["Environment Queues"]
        E1["Process 1"]
        E2["Process 2"]
        E3["Process 3"]
        E4["Process N"]
    end

    VE -->|"commands"| EQ
    EQ -->|"distribute"| E1
    EQ -->|"distribute"| E2
    EQ -->|"distribute"| E3
    EQ -->|"distribute"| E4
    E1 -->|"results"| VE 
    E2 -->|"results"| VE
    E3 -->|"results"| VE
    E4 -->|"results"| VE
    
    subgraph "ThreadedVectorEnv Implementation"
        TVE["ThreadedVectorEnv"]
        T1["Thread 1"]
        T2["Thread 2"]
        T3["Thread 3"]
        T4["Thread N"]
    end

    TVE -->|"direct calls"| T1
    TVE -->|"direct calls"| T2
    TVE -->|"direct calls"| T3
    TVE -->|"direct calls"| T4
    T1 -->|"direct returns"| TVE
    T2 -->|"direct returns"| TVE
    T3 -->|"direct returns"| TVE
    T4 -->|"direct returns"| TVE
```

The process-based implementation provides better isolation and can make better use of multiple CPU cores, while the threaded implementation has lower overhead for environments that aren't CPU-bound.

Sources:
- [habitat-lab/habitat/core/vector_env.py:135-142]()

## Batch Rendering for Visual Observations

One of the key optimizations in Vector Environments is the batch rendering system. When enabled, this system allows multiple environments to be rendered more efficiently by:

1.  Sharing graphics assets and contexts between environments
2.  Batching render operations to minimize CPU-GPU transfers
3.  Optimizing memory usage through keyframe-based rendering

The `EnvBatchRenderer` class [habitat-lab/habitat/core/batch_rendering/env_batch_renderer.py:37-48]() handles this optimization by rendering all environments' visual sensors simultaneously.

```mermaid
graph TD
    subgraph "Batch Rendering Process"
        VE["VectorEnv"]
        BR["EnvBatchRenderer"]
        KF1["Keyframe Env 1"]
        KF2["Keyframe Env 2"]
        KF3["Keyframe Env N"]
        RR["ReplayRenderer"]
        IM1["RGB/Depth Images Env 1"]
        IM2["RGB/Depth Images Env 2"]
        IM3["RGB/Depth Images Env N"]
    end

    VE -->|"collect keyframes"| KF1
    VE -->|"collect keyframes"| KF2
    VE -->|"collect keyframes"| KF3
    KF1 -->|"pass to"| BR
    KF2 -->|"pass to"| BR
    KF3 -->|"pass to"| BR
    BR -->|"batch render"| RR
    RR -->|"render output"| IM1
    RR -->|"render output"| IM2
    RR -->|"render output"| IM3
    IM1 -->|"returns to"| VE
    IM2 -->|"returns to"| VE
    IM3 -->|"returns to"| VE
```

To enable batch rendering, you must set the following configuration options:

1.  `habitat.simulator.renderer.enable_batch_renderer = True`
2.  `habitat.simulator.habitat_sim_v0.enable_gfx_replay_save = True`
3.  `habitat.simulator.create_renderer = False`

Batch rendering works by having simulators output keyframes (compact representations of the scene state) that are then rendered in batches by the batch renderer. The `KEYFRAME_OBSERVATION_KEY` [habitat-lab/habitat/core/batch_rendering/env_batch_renderer_constants.py:10]() is used to store these keyframes in the observations.

Sources:
- [habitat-lab/habitat/core/batch_rendering/README.md:56-66]()
- [habitat-lab/habitat/core/batch_rendering/env_batch_renderer.py:37-48]()
- [habitat-lab/habitat/core/batch_rendering/env_batch_renderer_constants.py:10]()

## Advanced Usage

### Managing Individual Environments

Vector environments provide methods for controlling individual environments:

```python
# Call a method on all environments
env_ids = envs.call(["get_env_ind"] * num_envs) # [habitat-lab/habitat/core/vector_env.py:361-374]()

# Call a method on a specific environment
env_id = envs.call_at(1, "get_env_ind") # [habitat-lab/habitat/core/vector_env.py:376-387]()

# Call a method with arguments on a specific environment
envs.call_at(2, "set_env_ind", {"new_env_ind": 20}) # [habitat-lab/habitat/core/vector_env.py:376-387]()

# Pause a specific environment
envs.pause_at(0) # [habitat-lab/habitat/core/vector_env.py:389-397]()

# Resume all environments
envs.resume_all() # [habitat-lab/habitat/core/vector_env.py:399-407]()
```

This allows for fine-grained control over environment execution, which is useful for complex training regimes.

Sources:
- [habitat-lab/habitat/core/vector_env.py:361-407]()

### Episode and Scene Management

Vector environments provide access to episode information, allowing you to:

1.  Get the number of episodes in each environment using `number_of_episodes` property. [habitat-lab/habitat/core/vector_env.py:260-262]()
2.  Access the current episode in each environment using `current_episodes()` method. [habitat-lab/habitat/core/vector_env.py:264-266]()
3.  Set the episodes for environments using `set_episodes()` method. [habitat-lab/habitat/core/vector_env.py:268-279]()

This is useful for curriculum learning, evaluation on specific episodes, or tracking training progress.

```python
# Get the number of episodes across all environments
assert envs.number_of_episodes == [10000, 10000, 10000, 10000]
```

Sources:
- [habitat-lab/habitat/core/vector_env.py:260-279]()

## Integration with Training Pipelines

Vector environments are often used in reinforcement learning training loops. Here's a typical integration pattern:

```mermaid
graph TD
    subgraph "RL Training Loop"
        TR["Trainer"]
        POL["Policy"]
        VE["VectorEnv"]
        PPO["PPO Algorithm"]
    end

    TR -->|"initialize"| VE
    VE -->|"observations"| POL
    POL -->|"actions"| VE
    VE -->|"rewards, next_obs"| TR
    TR -->|"experiences"| PPO
    PPO -->|"update"| POL
```

In training pipelines, the vector environments execute in the background, collecting experience that is then used to update policies. For example, in `PACMANTrainer` [habitat-baselines/habitat_baselines/il/trainers/pacman_trainer.py:34-42](), a `NavDataset` [habitat-baselines/habitat_baselines/il/data/nav_data.py:44-47]() is used to provide data to the model.

1.  The trainer creates vector environments.
2.  Environments generate observations.
3.  The policy selects actions based on observations.
4.  Environments execute actions and return rewards and next observations.
5.  The training algorithm uses these experiences to update the policy.

The parallel nature of vector environments allows this process to happen much more efficiently than with a single environment.

Sources:
- [habitat-baselines/habitat_baselines/il/trainers/pacman_trainer.py:34-42]()
- [habitat-baselines/habitat_baselines/il/data/nav_data.py:44-47]()

## Practical Considerations

### Multiprocessing Start Methods

Vector environments support different multiprocessing start methods, each with trade-offs:

| Method | Description | Advantages | Disadvantages |
|:-------|:------------|:-----------|:-------------|
| `forkserver` | Creates a server that forks new processes | Good for GPU environments | Slightly higher startup overhead |
| `spawn` | Starts a fresh Python process | Clean environment isolation | Slower startup |
| `fork` | Forks the current process | Fast startup | Can cause issues with CUDA and multithreaded code |

The recommended method for GPU-enabled environments is `forkserver`. [habitat-lab/habitat/core/vector_env.py:172-177]()

```python
with habitat.VectorEnv(
    make_env_fn=make_gym_from_config, 
    env_fn_args=env_fn_args,
    multiprocessing_start_method="forkserver"
) as envs:
    # Use environments...
```

Note: GPU-to-GPU transfer is not compatible with the `fork` start method.

Sources:
- [habitat-lab/habitat/core/vector_env.py:172-177]()

### GPU Optimizations

Vector environments support GPU-to-GPU optimizations for improved performance with visual observations:

1.  `gpu_gpu=True` allows direct GPU memory transfers, avoiding CPU-GPU bottlenecks.
2.  Batch rendering further optimizes GPU usage by sharing contexts and assets.

These optimizations are particularly important for environments with complex visual observations. The `_ObservationBatchingCache` [habitat-baselines/habitat_baselines/utils/common.py:191-196]() is a helper for batching observations that maintains a CPU-side tensor pinned to CUDA memory.

Sources:
- [habitat-baselines/habitat_baselines/utils/common.py:191-196]()

## Conclusion

Vector Environments are a core component of Habitat-Lab's infrastructure for efficient reinforcement learning. They enable parallel execution of multiple simulation environments, which is crucial for gathering experience efficiently. With support for process-based and thread-based implementations, batch rendering optimizations, and fine-grained control of individual environments, they provide a powerful and flexible system for training embodied AI agents.

---

# Page: Sensors and Observations

# Sensors and Observations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/shortest_path_follower_example.py](examples/shortest_path_follower_example.py)
- [habitat-lab/habitat/config/default_structured_configs.py](habitat-lab/habitat/config/default_structured_configs.py)
- [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py](habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py)
- [habitat-lab/habitat/tasks/nav/instance_image_nav_task.py](habitat-lab/habitat/tasks/nav/instance_image_nav_task.py)
- [habitat-lab/habitat/tasks/nav/nav.py](habitat-lab/habitat/tasks/nav/nav.py)
- [habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py](habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py](habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py](habitat-lab/habitat/tasks/rearrange/rearrange_sim.py)
- [test/test_baseline_agents.py](test/test_baseline_agents.py)
- [test/test_mp3d_eqa.py](test/test_mp3d_eqa.py)
- [test/test_pointnav_dataset.py](test/test_pointnav_dataset.py)
- [test/test_r2r_vln.py](test/test_r2r_vln.py)
- [test/test_sensors.py](test/test_sensors.py)

</details>



This document explains the sensor system in Habitat-Lab and how observations are generated, processed, and accessed by agents. Sensors are the primary means by which agents perceive the environment, providing data about the virtual world that can be used for decision-making in various embodied AI tasks.

For information about configuring tasks that use these sensors, see [Tasks](#4). For details on observation transformers used in training pipelines, see [Observation Transformers](#7.3).

## Sensor System Architecture

Title: Sensor System Architecture Overview
```mermaid
graph TD
    subgraph "Habitat Sensor System"
        Config["SensorConfig"]
        SensorSuite["SensorSuite"]
        SimSensors["HabitatSimSensor"]
        LabSensors["Sensor"]
        TaskSensors["EmbodiedTask"]
        ObsDict["Observations"]
    end

    Config --> SensorSuite
    SensorSuite --> SimSensors
    SensorSuite --> LabSensors
    SensorSuite --> TaskSensors
    SimSensors --> ObsDict
    LabSensors --> ObsDict
    TaskSensors --> ObsDict

    Simulator["HabitatSim"]
    Agent["Env"]
    
    Simulator --> SimSensors
    ObsDict --> Agent
```

Sources: [test/test_sensors.py:44-48](), [test/test_sensors.py:78-83](), [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:40-41]()

The sensor system follows a modular architecture where different types of sensors are configured, initialized, and used to collect observations from the environment. The `SensorSuite` class manages a collection of sensors, and the observations from these sensors are combined into a dictionary that's returned to the agent via `Env`.

## Sensor Types

Habitat-Lab provides three main categories of sensors:

### Simulator Sensors

Simulator sensors directly interface with the Habitat-Sim backend (`HabitatSim`) to capture raw sensory data from the 3D environment:

Title: Simulator Sensor Hierarchy
```mermaid
graph TD
    subgraph "Simulator Sensors"
        RGB["HabitatSimRGBSensor"]
        Depth["HabitatSimDepthSensor"]
        Semantic["HabitatSimSemanticSensor"]
        
        subgraph "Camera Models"
            Pinhole["CameraSensorSpec"]
            Fisheye["FisheyeCamera"]
            Equirect["EquirectangularCamera"]
        end
        
        RGB --> Pinhole
        Depth --> Pinhole
        Semantic --> Pinhole
        
        FisheyeRGB["HabitatSimFisheyeRGBSensor"]
        FisheyeDepth["SimulatorFisheyeDepthSensor"]
        FisheyeSemantic["HabitatSimFisheyeSemanticSensor"]
        
        EquirectRGB["HabitatSimEquirectangularRGBSensor"]
        EquirectDepth["HabitatSimEquirectangularDepthSensor"]
        EquirectSemantic["HabitatSimEquirectangularSemanticSensor"]
        
        Fisheye --> FisheyeRGB
        Fisheye --> FisheyeDepth
        Fisheye --> FisheyeSemantic
        
        Equirect --> EquirectRGB
        Equirect --> EquirectDepth
        Equirect --> EquirectSemantic
    end
```

Sources: [test/test_sensors.py:20-27](), [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:100-110]()

The simulator sensors include:
1. `HabitatSimRGBSensor`: Provides color images from the agent's perspective [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:107-110]()
2. `HabitatSimDepthSensor`: Provides depth maps indicating distance from the agent [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:140-148]()
3. `HabitatSimSemanticSensor`: Provides semantic segmentation maps [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:202-205]()

### Lab Sensors

Lab sensors provide higher-level information about the agent's state and relationship to the environment:

Title: Lab Sensors Hierarchy
```mermaid
graph TD
    subgraph "Lab Sensors"
        Heading["HeadingSensorConfig"]
        Compass["CompassSensorConfig"]
        GPS["GPSSensorConfig"]
        Proximity["ProximitySensorConfig"]
        PointGoal["PointGoalSensor"]
        PointGoalGPSCompass["PointGoalWithGPSCompassSensorConfig"]
        ImageGoal["ImageGoalSensorConfig"]
    end
```

Sources: [test/test_sensors.py:16-34](), [test/test_sensors.py:78-83]()

The lab sensors include:
1. **Heading Sensor**: Provides the agent's heading direction [test/test_sensors.py:80-80]()
2. **Compass Sensor**: Provides the agent's orientation relative to a fixed reference [test/test_sensors.py:81-81]()
3. **GPS Sensor**: Provides the agent's global position coordinates [test/test_sensors.py:82-82]()
4. **Proximity Sensor**: Detects the distance to nearby obstacles [test/test_sensors.py:121-123]()
5. **Point Goal Sensor**: Provides direction and distance to a specified goal point [habitat-lab/habitat/tasks/nav/nav.py:107-110]()
6. **Point Goal with GPS/Compass Sensor**: Combines point goal with GPS and compass data [test/test_sensors.py:31-31]()
7. **Image Goal Sensor**: Provides an image of the goal location [test/test_sensors.py:29-29]()

### Task-specific Sensors

Task-specific sensors provide information relevant to particular tasks, such as instruction sensors (`VLNEpisode`) for vision-and-language navigation and collision trackers (`CollisionsMeasurementConfig`) [test/test_r2r_vln.py:142-149]().

Sources: [test/test_sensors.py:139-180](), [test/test_r2r_vln.py:142-149]()

## Observation Data Types

Different sensors produce different types of observation data:

| Sensor Type | Data Type | Shape | Value Range |
|-------------|-----------|-------|-------------|
| RGB Sensor | numpy.ndarray (uint8) | (height, width, 3) | 0-255 |
| Depth Sensor | numpy.ndarray (float32) | (height, width, 1) | 0.0-1.0 (normalized) or [min, max] |
| Semantic Sensor | numpy.ndarray (int32) | (height, width) | Instance IDs |
| Heading Sensor | numpy.ndarray (float32) | (1,) | -π to π |
| Compass Sensor | numpy.ndarray (float32) | (1,) | -π to π |
| GPS Sensor | numpy.ndarray (float32) | (2,) or (3,) | World coordinates |
| Point Goal Sensor | numpy.ndarray (float32) | (2,) or (3,) | Vector to goal |
| Image Goal Sensor | numpy.ndarray (uint8) | (height, width, 3) | 0-255 |

Sources: [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:116-126](), [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:157-169](), [test/test_sensors.py:109-113](), [habitat-lab/habitat/tasks/nav/nav.py:150-158]()

## Sensor Configuration

Sensors are configured through the Habitat configuration system using structured configs (`habitat/config/default_structured_configs.py`). 

Title: Sensor Configuration Flow
```mermaid
graph TD
    subgraph "Configuration"
        HabitatConfig["HabitatConfig"]
        TaskConfig["TaskConfig"]
        LabSensorsConfig["LabSensorsConfig"]
        SimulatorConfig["SimulatorConfig"]
        AgentConfig["AgentConfig"]
        SimSensorsConfig["SimSensorsConfig"]
        
        HabitatConfig --> TaskConfig
        HabitatConfig --> SimulatorConfig
        TaskConfig --> LabSensorsConfig
        SimulatorConfig --> AgentConfig
        AgentConfig --> SimSensorsConfig
        
        HeadingConfig["HeadingSensorConfig"]
        CompassConfig["CompassSensorConfig"]
        GPSConfig["GPSSensorConfig"]
        
        RGBConfig["HabitatSimRGBSensorConfig"]
        DepthConfig["HabitatSimDepthSensorConfig"]
        
        LabSensorsConfig --> HeadingConfig
        LabSensorsConfig --> CompassConfig
        LabSensorsConfig --> GPSConfig
        
        SimSensorsConfig --> RGBConfig
        SimSensorsConfig --> DepthConfig
    end
```

Sources: [habitat-lab/habitat/config/default_structured_configs.py:40-48](), [test/test_sensors.py:78-83]()

### Example Configuration

```python
# Configure lab sensors
config.habitat.task.lab_sensors = {
    "heading_sensor": HeadingSensorConfig(),
    "compass_sensor": CompassSensorConfig(),
    "gps_sensor": GPSSensorConfig(),
    "pointgoal_sensor": PointGoalSensorConfig(dimensionality=3, goal_format="CARTESIAN"),
}

# Configure simulator sensors
agent_config = get_agent_config(config.habitat.simulator)
agent_config.sim_sensors = {
    "rgb_sensor": HabitatSimRGBSensorConfig(height=256, width=256, hfov=90),
    "depth_sensor": HabitatSimDepthSensorConfig(height=256, width=256, hfov=90),
}
```

Sources: [test/test_sensors.py:78-83](), [test/test_sensors.py:188-192]()

## Working with Observations

Observations are provided as a dictionary where each key corresponds to a sensor uuid and each value is the observation data. They are returned by `Env.reset()` and `Env.step()`.

```python
# Get initial observations
obs = env.reset()
rgb_image = obs["rgb"]
depth_map = obs["depth"]
heading = obs["heading"]

# Take action and get new observations
action = {"action": "move_forward"}
new_obs = env.step(action)
```

Sources: [test/test_sensors.py:109-113](), [test/test_sensors.py:133-135]()

## Noise Models

Simulator sensors support configurable noise models (e.g., Gaussian noise for RGB or Redwood noise for depth) via sensor configurations (`noise_model` and `noise_model_kwargs`).

Sources: [test/test_sensors.py:576-604]()

## Relationship to Environment System

Title: Environment and Sensor Integration
```mermaid
graph TD
    subgraph "Habitat Environment System"
        Env["Env"]
        SensorSuite["SensorSuite"]
        ObsDict["Observations"]
        
        Env --> SensorSuite
        SensorSuite --> ObsDict
        Env -- "returns" --> ObsDict
    end
    
    subgraph "Agent Interaction"
        Agent["Agent"]
        Action["Action"]
        
        ObsDict --> Agent
        Agent --> Action
        Action --> Env
    end
```

Sources: [test/test_sensors.py:84-114](), [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:40-45]()

The `Env` class delegates observation aggregation to `SensorSuite`, which polls each registered sensor during environment steps and packages the resulting data into an observation dictionary.

Sources: [test/test_sensors.py:74-113](), [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:40-45]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-baselines/habitat_baselines/config/default_structured_configs.py](habitat-baselines/habitat_baselines/config/default_structured_configs.py)
- [habitat-baselines/habitat_baselines/il/README.md](habitat-baselines/habitat_baselines/il/README.md)
- [habitat-baselines/habitat_baselines/rl/ver/README.md](habitat-baselines/habitat_baselines/rl/ver/README.md)
- [habitat-baselines/habitat_baselines/run.py](habitat-baselines/habitat_baselines/run.py)
- [habitat-baselines/habitat_baselines/utils/__init__.py](habitat-baselines/habitat_baselines/utils/__init__.py)
- [habitat-hitl/habitat_hitl/core/user_mask.py](habitat-hitl/habitat_hitl/core/user_mask.py)
- [habitat-hitl/test/test_user_mask.py](habitat-hitl/test/test_user_mask.py)
- [habitat-lab/habitat/__init__.py](habitat-lab/habitat/__init__.py)
- [habitat-lab/habitat/config/CONFIG_KEYS.md](habitat-lab/habitat/config/CONFIG_KEYS.md)
- [habitat-lab/habitat/config/README.md](habitat-lab/habitat/config/README.md)
- [habitat-lab/habitat/config/__init__.py](habitat-lab/habitat/config/__init__.py)
- [habitat-lab/habitat/utils/profiling_wrapper.py](habitat-lab/habitat/utils/profiling_wrapper.py)

</details>



The Habitat-Lab configuration system is built upon Hydra and OmegaConf, providing a structured and flexible way to manage experiment and environment settings. This page details the core concepts, directory layout, and key functionalities for interacting with configurations in Habitat-Lab.

## Hydra/OmegaConf Structured Configs

Habitat-Lab leverages Hydra's structured configs to define default values and types for configuration parameters. These structured configs act as validation schemas, ensuring that all required fields are set and match the expected types. They also serve as a programmatic way to define configurations, replacing traditional YAML files for default settings.

All structured configs are registered in Hydra's `ConfigStore` [habitat-baselines/habitat_baselines/config/default_structured_configs.py:10-10](). For example, `HabitatBaselinesBaseConfig` is a base class for various baseline-related configurations [habitat-baselines/habitat_baselines/config/default_structured_configs.py:19-20](). Specific configurations like `WBConfig` for Weights and Biases [habitat-baselines/habitat_baselines/config/default_structured_configs.py:23-35]() or `EvalConfig` for evaluation settings [habitat-baselines/habitat_baselines/config/default_structured_configs.py:39-54]() inherit from this base.

A key aspect of structured configs is the use of `@dataclass` decorators to define the structure and default values. For instance, `CenterCropperConfig` defines parameters for an observation transformation [habitat-baselines/habitat_baselines/config/default_structured_configs.py:94-104](). These dataclasses are then registered with the `ConfigStore` using `cs.store()` [habitat-baselines/habitat_baselines/config/default_structured_configs.py:106-110]().

### Diagram: Structured Config Registration

```mermaid
graph TD
    A[Dataclass Definition: CenterCropperConfig] --> B{ConfigStore.instance().store()};
    B --> C[Registered Structured Config];
    C -- "Group: habitat_baselines/rl/policy/obs_transforms" --> D[Hydra Config Group];
    C -- "Name: center_cropper_base" --> E[Config Group Option];

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [habitat-baselines/habitat_baselines/config/default_structured_configs.py:7-110]()

## `get_config` Function

The `get_config` function [habitat-lab/habitat/__init__.py:7-7]() is the primary entry point for loading and composing configurations in Habitat-Lab. Unlike typical Hydra applications that use the `@hydra.main` decorator, Habitat-Lab uses Hydra's Compose API within `get_config` because it lacks a single entry point and configurations are created in various contexts (e.g., Jupyter notebooks, example scripts, tests) [habitat-lab/habitat/config/README.md:41-47]().

The `get_config` function is responsible for:
1.  Initializing Hydra's `ConfigStore`.
2.  Registering Habitat-Lab's structured configs.
3.  Adding the `habitat/config` path to Hydra's Config Search Path via `HabitatConfigPlugin` [habitat-lab/habitat/config/README.md:37-40]().
4.  Composing the final configuration based on default lists and command-line overrides.

### Diagram: Configuration Loading Flow

```mermaid
graph TD
    A[User Calls get_config()] --> B{Hydra Compose API};
    B --> C[ConfigStore Initialization];
    C --> D[Register Structured Configs (e.g., CenterCropperConfig)];
    C --> E[Register HabitatConfigPlugin];
    E --> F[Add habitat/config to Search Path];
    B --> G[Load Defaults List from YAML];
    B --> H[Apply Command Line Overrides];
    G & H --> I[Compose Final Output Config];
    I --> J[Return DictConfig Object];

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [habitat-lab/habitat/config/README.md:41-47](), [habitat-lab/habitat/__init__.py:7-7]()

## `read_write` Context Manager

The `read_write` context manager [habitat-lab/habitat/__init__.py:8-8]() is provided to allow modification of OmegaConf `DictConfig` objects. By default, OmegaConf configs are read-only to prevent accidental modifications. The `read_write` context temporarily enables write access, ensuring that modifications are explicit and contained.

```python
from habitat.config import get_config, read_write

cfg = get_config("path/to/config.yaml")

# Attempting to modify directly will raise an error
# cfg.habitat.environment.max_episode_steps = 1000 # This would fail

with read_write(cfg):
    cfg.habitat.environment.max_episode_steps = 1000
    cfg.habitat.simulator.agents.rgbd_agent.sim_sensors.rgb_sensor.width = 512

print(cfg.habitat.environment.max_episode_steps)
```
Sources: [habitat-lab/habitat/__init__.py:8-8]()

## Config Directory Layout

The configuration files in Habitat-Lab are organized into a hierarchical directory structure within `habitat-lab/habitat/config/` [habitat-lab/habitat/config/README.md:51-52](). This structure facilitates the grouping of similar configurations and allows Hydra to discover them efficiently.

```
habitat-lab/habitat/config/
|
|_benchmark  # benchmark configs (primary configs to be used in habitat.get_config)
| |_nav
| |_rearrange
|
|_habitat    # habitat configs (habitat config groups options)
| |_dataset
| |_simulator
| |_task
|
|_test       # test configs
```

-   **`_benchmark`**: Contains primary configuration files for various benchmarks, such as navigation (`nav`) and rearrangement (`rearrange`) tasks. These are typically the top-level configs used with `get_config`.
-   **`_habitat`**: Houses configuration group options for core Habitat components like `dataset`, `simulator`, and `task`. These are often included in the `defaults` list of benchmark configs.
-   **`_test`**: Contains configurations specifically used for testing purposes.

This structure aligns with Hydra's concept of Config Groups, where similar configs are placed in the same directories [habitat-lab/habitat/config/README.md:32-36](). For example, task specifications are found in the `habitat/task` Config Group. To use a specific task, like `pointnav`, you would add `habitat/task: pointnav` to your config's Defaults List [habitat-lab/habitat/config/README.md:34-36]().

Sources: [habitat-lab/habitat/config/README.md:51-62]()

## `CONFIG_KEYS.md`

The `CONFIG_KEYS.md` file [habitat-lab/habitat/config/CONFIG_KEYS.md:1-1]() provides a detailed description of some of the most important configuration keys used in Habitat-Lab benchmarks. It serves as a reference for understanding the purpose and usage of various configuration parameters across different modules.

The document is organized by major configuration categories:

-   **Dataset**: Describes keys related to dataset configuration, including `habitat.dataset.type`, `habitat.dataset.scene_dir`, `habitat.dataset.data_path`, and `habitat.dataset.split` [habitat-lab/habitat/config/CONFIG_KEYS.md:3-16]().
-   **Task**: Details keys for defining tasks, such as `habitat.task.type` (e.g., `PointNav-v1`, `ObjectNav-v1`), `habitat.task.reward_measure`, `habitat.task.success_measure`, and various rearrangement task-specific parameters [habitat-lab/habitat/config/CONFIG_KEYS.md:18-48]().
-   **Visual Agents**: Explains how to configure visual agents, which are bundles of simulator sensors. It lists common agents like `depth_head_agent`, `rgb_head_agent`, and `rgbd_head_rgbd_arm_agent` [habitat-lab/habitat/config/CONFIG_KEYS.md:50-62]().
-   **Environment**: Covers general environment settings like `habitat.environment.max_episode_steps` and `habitat.environment.max_episode_seconds` [habitat-lab/habitat/config/CONFIG_KEYS.md:64-70]().
-   **Discrete Navigation Actions**: Describes how to include discrete navigation actions (e.g., `move_forward`, `turn_left`) in the configuration [habitat-lab/habitat/config/CONFIG_KEYS.md:72-81]().

This document is crucial for users to understand and customize the behavior of Habitat-Lab environments and tasks through configuration.

Sources: [habitat-lab/habitat/config/CONFIG_KEYS.md:1-81]()

---

# Page: Simulation

# Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-lab/habitat/config/default_structured_configs.py](habitat-lab/habitat/config/default_structured_configs.py)
- [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py](habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py)
- [habitat-lab/habitat/tasks/nav/instance_image_nav_task.py](habitat-lab/habitat/tasks/nav/instance_image_nav_task.py)
- [habitat-lab/habitat/tasks/nav/nav.py](habitat-lab/habitat/tasks/nav/nav.py)
- [habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py](habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py](habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py](habitat-lab/habitat/tasks/rearrange/rearrange_sim.py)

</details>



The Simulation system in Habitat-Lab serves as the bridge between high-level task specifications and the underlying `HabitatSim` physics and rendering engine [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:100-205](). It handles physical interactions, robot kinematics, agent navigation, object manipulation, and visual debugging. 

This page provides a high-level overview of simulation capabilities. For detailed information, refer to the child pages:
- [Object Manipulation](#3.1) — Placing, grasping, receptacles, snapping, kinematic relationships and object state machines
- [Navigation and Pathfinding](#3.2) — Navmesh utilities, pathfinder, ShortestPathFollower, oracle navigation actions
- [Articulated Agents and Controllers](#3.3) — Robots (Fetch, Spot, Stretch), humanoids, manipulators, and humanoid controllers
- [Debug Visualization](#3.4) — DebugVisualizer, debug line rendering, top-down maps and visualization utilities

## Simulation Architecture and RearrangeSim

At the core of Habitat-Lab's extended simulation capabilities is `RearrangeSim`, which subclasses `HabitatSim` to support complex household rearrangement tasks, physics updates, grasp management, and multi-agent coordination [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:65-83]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        HabitatSim["HabitatSim<br>habitat_simulator.py"]
        RearrangeSim["RearrangeSim<br>rearrange_sim.py"]
        RearrangeGraspManager["RearrangeGraspManager<br>rearrange_grasp_manager.py"]
        KinematicRelationshipManager["KinematicRelationshipManager<br>rearrange_sim.py"]
        ArticulatedAgentManager["ArticulatedAgentManager<br>rearrange_sim.py"]
    end

    RearrangeSim -->|inherits| HabitatSim
    RearrangeSim -->|uses| RearrangeGraspManager
    RearrangeSim -->|uses| KinematicRelationshipManager
    RearrangeSim -->|uses| ArticulatedAgentManager

    classDef primary fill:#ddd,stroke:#333,stroke-width:2px;
    class HabitatSim,RearrangeSim primary;
```
**Diagram: Simulation Class Hierarchy**

Sources: [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:35-117](), [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:1-46]()

## Overview of Simulation Sub-Systems

### 3.1 Object Manipulation
Object manipulation covers grasping, releasing, snapping, and managing kinematic relationships between articulated objects and robots. The `RearrangeGraspManager` handles attachment constraints and hold violations [habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py:27-103](). For details, see [Object Manipulation](#3.1).

### 3.2 Navigation and Pathfinding
Navigation relies on the built-in navmesh utilities, `PathFinder`, and high-level oracle actions such as `OracleNavAction` which computes paths to entities using shortest-path queries [habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py:23-156](). For details, see [Navigation and Pathfinding](#3.2).

### 3.3 Articulated Agents and Controllers
Embodied agents include wheeled robots (Fetch, Stretch), quadrupeds (Spot), and humanoids controlled via specialized controllers like `HumanoidRearrangeController` [habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py:11-78](). For details, see [Articulated Agents and Controllers](#3.3).

### 3.4 Debug Visualization
Debugging facilities include `DebugVisualizer`, line rendering, and specialized camera inspection tools to visualize observations, bounding boxes, and agent states during runtime. For details, see [Debug Visualization](#3.4).

Sources: [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:65-142](), [habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py:23-156](), [habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py:27-103]()

---

# Page: Object Manipulation

# Object Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-hitl/habitat_hitl/__init__.py](habitat-hitl/habitat_hitl/__init__.py)
- [habitat-hitl/test/config/base_test_cfg.yaml](habitat-hitl/test/config/base_test_cfg.yaml)
- [habitat-hitl/test/config/experiment/smoke_test.yaml](habitat-hitl/test/config/experiment/smoke_test.yaml)
- [habitat-hitl/test/test_example_apps.py](habitat-hitl/test/test_example_apps.py)
- [habitat-hitl/test/test_main.py](habitat-hitl/test/test_main.py)
- [habitat-lab/habitat/datasets/pointnav/pointnav_dataset.py](habitat-lab/habitat/datasets/pointnav/pointnav_dataset.py)
- [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py](habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py)
- [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py](habitat-lab/habitat/datasets/rearrange/rearrange_generator.py)
- [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py](habitat-lab/habitat/datasets/rearrange/run_episode_generator.py)
- [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py](habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py)
- [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py](habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py)
- [habitat-lab/habitat/sims/habitat_simulator/__init__.py](habitat-lab/habitat/sims/habitat_simulator/__init__.py)
- [habitat-lab/habitat/sims/habitat_simulator/actions.py](habitat-lab/habitat/sims/habitat_simulator/actions.py)
- [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py](habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py)
- [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py](habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py)
- [habitat-lab/habitat/sims/habitat_simulator/object_state_machine.py](habitat-lab/habitat/sims/habitat_simulator/object_state_machine.py)
- [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py](habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py)
- [test/test_debug_visualizer.py](test/test_debug_visualizer.py)
- [test/test_kinematic_relationship_manager.py](test/test_kinematic_relationship_manager.py)
- [test/test_object_state_machine.py](test/test_object_state_machine.py)
- [test/test_rearrange_task.py](test/test_rearrange_task.py)
- [test/test_sim_utils.py](test/test_sim_utils.py)

</details>



This document provides a technical overview of the object manipulation capabilities within Habitat-Lab. It explains the core utilities, systems, and workflows for placing, interacting with, and manipulating objects in the simulated environments. For information on navigation and pathfinding, see [Navigation and Pathfinding](#3.2).

## Core Concepts

Habitat's object manipulation system provides a comprehensive framework for working with objects in simulated environments. The system integrates several components:

1.  **Utilities for object operations**: Functions for placement, collision detection, and physics interactions
2.  **Receptacles**: Surfaces or volumes where objects can be placed
3.  **Object samplers**: Tools for procedurally placing objects in valid configurations
4.  **Manipulation actions**: Agent-based actions for interacting with objects
5.  **Kinematic Relationships**: Managing parent-child transformations between objects.
6.  **Object State Machines**: Tracking and manipulating non-geometric object states.

### System Architecture

```mermaid
graph TD
    subgraph "Object Manipulation System"
        SimUtilities["sim_utilities.py<br/>Core manipulation utilities"]
        ObjectSampler["ObjectSampler<br/>Sample object placements"]
        ReceptacleSystem["Receptacle<br/>Surfaces for object placement"]
        GraspManager["RearrangeGraspManager<br/>Object grasping"]
        Actions["Manipulation Actions<br/>arm_action, grip_action"]
        KinematicRelationshipManager["KinematicRelationshipManager<br/>Kinematic relationships"]
        ObjectStateMachine["ObjectStateMachine<br/>Non-geometric states"]
    end

    SimUtilities --> |"provides"| SnapDown["snap_down()<br/>Place objects on surfaces"]
    SimUtilities --> |"provides"| ObjectRelations["above(), within(), ontop()<br/>Spatial relationship utilities"]
    SimUtilities --> |"provides"| ObjectGetters["get_obj_from_id()<br/>Object access utilities"]
    
    ReceptacleSystem --> AABBReceptacle["AABBReceptacle<br/>Box-shaped placement areas"]
    ReceptacleSystem --> TriMeshReceptacle["TriangleMeshReceptacle<br/>Complex surface placements"]
    ReceptacleSystem --> AnyObjReceptacle["AnyObjectReceptacle<br/>Dynamic receptacles"]
    ReceptacleSystem --> OnTopOfReceptacle["OnTopOfReceptacle<br/>Specialized placement"]

    ObjectSampler --> |"uses"| ReceptacleSystem
    ObjectSampler --> |"uses"| SimUtilities
    
    GraspManager --> |"uses"| SimUtilities
    Actions --> |"uses"| GraspManager
    
    KinematicRelationshipManager --> |"manages"| SimUtilities
    ObjectStateMachine --> |"manages"| SimUtilities
    
    RearrangeTask["RearrangeTask<br/>Task definitions"] --> |"uses"| ObjectSampler
    RearrangeTask --> |"uses"| Actions
    RearrangeTask --> |"uses"| KinematicRelationshipManager
    RearrangeTask --> |"uses"| ObjectStateMachine
    
    EpisodeGenerator["RearrangeEpisodeGenerator<br/>Generate episodes"] --> |"uses"| ObjectSampler
    EpisodeGenerator --> |"uses"| ReceptacleSystem
    EpisodeGenerator --> |"uses"| KinematicRelationshipManager
```

Sources: [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:1-170](), [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:30-159](), [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:31-87](), [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:1-164](), [habitat-lab/habitat/sims/habitat_simulator/object_state_machine.py:1-180](), [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:53-116]().

## Object Placement and Manipulation Utilities

The core utilities for object manipulation are found in `sim_utilities.py`, which provides functions for working with objects in a physics-based environment.

### Object Access and Information

These utilities help retrieve object information and handle different object types consistently:

```mermaid
graph LR
    subgraph "Object Access Utilities"
        getObjFromId["get_obj_from_id()<br/>Get object from ID"]
        getObjFromHandle["get_obj_from_handle()<br/>Get object from handle"]
        getObjTransform["get_bb_for_object_id()<br/>Get bounding box and transform"]
        getAllObjs["get_all_objects()<br/>Get all scene objects"]
        getObjSizeAlong["get_obj_size_along()<br/>Estimate object size along vector"]
    end

    UserCode["User Code"] --> getObjFromId
    UserCode --> getObjFromHandle
    UserCode --> getObjTransform
    UserCode --> getAllObjs
    UserCode --> getObjSizeAlong
    
    getObjFromId --> |"returns"| ManagedObject["ManagedRigidObject or<br/>ManagedArticulatedObject"]
    getObjFromHandle --> |"returns"| ManagedObject
    getObjTransform --> |"returns"| Tuple["(mn.Range3D, mn.Matrix4)<br/>(local_aabb, global_transform)"]
    getAllObjs --> |"returns"| ObjectList["List of all objects"]
    getObjSizeAlong --> |"returns"| Tuple["(float, mn.Vector3)<br/>(distance, center)"]
```

Sources: [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:72-87](), [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:90-111]().

Key functions include:

-   `object_shortname_from_handle(object_handle: str) -> str`: Splits path and instance increment from an object handle [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:21-29]().
-   `get_bb_corners(range3d: mn.Range3D) -> List[mn.Vector3]`: Gets corner points for an Axis-aligned bounding box (AABB) [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:32-48]().
-   `get_bb_for_object_id(sim, obj_id, ao_link_map) -> Tuple[mn.Range3D, mn.Matrix4]`: Wrapper to get a bounding box and global transform directly from an object ID, handling `RigidObject` and `ArticulatedLink` IDs [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:51-87]().
-   `get_obj_size_along(sim, object_id, global_vec, ao_link_map) -> Tuple[float, mn.Vector3]`: Estimates object size in a particular global direction using bounding box ellipsoid scale [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:90-111]().

### Object Placement

The `snap_down()` function provides a robust method for placing objects on surfaces:

```python
success = snap_down(
    sim,                    # The Simulator instance
    obj,                    # The RigidObject to place
    support_obj_ids=None,   # Optional list of object IDs that are valid support surfaces
    ignore_obj_ids=None,    # Optional list of object IDs to ignore in collision checks
    max_collision_depth=0.01 # Maximum allowed penetration depth
)
```

This function:
1.  Projects the object in the gravity direction onto the surface below
2.  Rejects invalid placements by checking for penetration with other objects
3.  Returns a boolean indicating placement success
4.  If successful, updates the object state to the snapped location

The `test_snap_down` function in `test/test_sim_utils.py` demonstrates its usage, testing various `MotionType` combinations and scenarios where the object is initially above or inside the support surface [test/test_sim_utils.py:33-164]().

Sources: [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:310-413](), [test/test_sim_utils.py:33-164]().

### Object Relationships

The library provides utilities to query spatial relationships between objects:

| Function | Description |
| :------- | :---------- |
| `size_regularized_bb_distance(bb_a, bb_b, transform_a, transform_b, flatten_axis)` | Get heuristic surface-to-surface distance between two bounding boxes, regularized by their sizes [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:114-160](). |
| `size_regularized_object_distance(sim, object_id_a, object_id_b, ao_link_map)` | Get heuristic surface-to-surface distance between two objects [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:164-170](). |
| `above(sim, object_a)` | Returns list of object IDs that object_a is above |
| `within(sim, object_a, max_distance)` | Returns list of object IDs that contain object_a |
| `ontop(sim, object_a, do_collision_detection)` | Returns list of object IDs that are on top of object_a |
| `on_floor(sim, object_a, distance_threshold)` | Checks if the object is on the floor (using navmesh) |

Sources: [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:114-170](), [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:724-918]().

## Receptacles

Receptacles define surfaces or volumes where objects can be placed. They are a crucial component of the object placement system.

### Receptacle Types

```mermaid
classDiagram
    class Receptacle {
        +String name
        +String parent_object_handle
        +Optional~int~ parent_link
        +bounds() mn.Range3D
        +sample_uniform_local()
        +sample_uniform_global()
        +get_global_transform()
        +debug_draw()
        +get_support_object_ids()
    }
    
    Receptacle <|-- AABBReceptacle
    Receptacle <|-- TriangleMeshReceptacle
    Receptacle <|-- AnyObjectReceptacle
    Receptacle <|-- OnTopOfReceptacle
    
    class AABBReceptacle {
        +mn.Range3D _bounds
        +mn.Quaternion rotation
    }
    
    class TriangleMeshReceptacle {
        +mn.trade.MeshData mesh_data
        +float total_area
        +List triangles
    }
    
    class AnyObjectReceptacle {
        +_get_global_bb()
    }
    
    class OnTopOfReceptacle {
        +List~String~ places
        +is_on_top_of_sampler: bool
    }
```

Sources: [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:30-159](), [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:219-632]().

The base `Receptacle` class defines the interface for all receptacle types:
-   `name`: The name of the Receptacle [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:40]().
-   `parent_object_handle`: The rigid or articulated object instance handle for the parent object [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:41]().
-   `parent_link`: Index of the link if the parent is an `ArticulatedObject` [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:42]().
-   `up`: The "up" direction of the receptacle in local AABB space [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:43]().
-   `is_parent_object_articulated`: Convenience query for articulated vs. rigid object check [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:73-77]().
-   `bounds`: AABB of the Receptacle in local space [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:80-84]().
-   `sample_uniform_local()`: Sample a uniform random point within Receptacle in local space [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:87-95]().
-   `get_global_transform()`: Isolates boilerplate necessary to extract receptacle global transform [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:97-118]().
-   `sample_uniform_global()`: Sample a uniform random point in the local Receptacle volume and then transform it into global space [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:120-127]().
-   `debug_draw()`: Render the Receptacle with `DebugLineRender` utility [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:131-141]().
-   `get_support_object_ids()`: Get a list of object IDs representing acceptable support surfaces for this receptacle [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:144-159]().

Specific receptacle types include:

1.  **AABBReceptacle**: Defines a box-shaped receptacle volume [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:219-307]().
2.  **TriangleMeshReceptacle**: Defines a receptacle as a triangle mesh surface [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:334-513]().
3.  **AnyObjectReceptacle**: Uses the top surface of an object as a receptacle [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:516-632]().
4.  **OnTopOfReceptacle**: Special receptacle for placing objects on top of others, used when `is_on_top_of_sampler` is true [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:132-137]().

Sources: [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:30-159](), [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:219-632](), [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:132-137]().

### Finding Receptacles

The `find_receptacles()` function scans the scene for available receptacles:

```python
receptacles = find_receptacles(
    sim,                       # The Simulator instance
    exclude_filter_strings=[], # Optional: strings to filter out receptacles
    include_filter_strings=[], # Optional: strings to filter in receptacles
)
```

This returns a list of `Receptacle` objects that can be used for object placement [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:634-683]().

Sources: [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:634-683]().

## Object Samplers

Object samplers provide a systematic way to place objects in valid configurations within a scene.

### ObjectSampler

The `ObjectSampler` class samples objects from a set and places them on receptacles:

```mermaid
graph TD
    subgraph "Object Sampling Process"
        Init["Initialize ObjectSampler<br/>with object_set & receptacle_sets"]
        Reset["reset()<br/>Clear per-scene variables"]
        SampleObj["sample_object()<br/>Select object from set"]
        SampleRecep["sample_receptacle()<br/>Select receptacle from set"]
        SamplePlacement["sample_placement()<br/>Try placement on receptacle"]
        SnapDown["sutils.snap_down()<br/>Physics-based placement"]
        CollisionCheck["check_collision()<br/>Validate placement"]
    end
    
    Init --> Reset
    Reset --> SampleObj
    SampleObj --> SampleRecep
    SampleRecep --> SamplePlacement
    SamplePlacement --> SnapDown
    SnapDown --> CollisionCheck
    CollisionCheck -->|"Success"| ValidPlacement["Valid Object Placement"]
    CollisionCheck -->|"Failure"| SamplePlacement
```

Sources: [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:31-98](), [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:221-404](), [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:310-413]().

Key methods:
-   `__init__()`: Initializes the sampler with object and receptacle sets, number of objects, orientation sampling, and other parameters [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:31-87]().
-   `reset()`: Resets per-scene variables like receptacle instances and candidates [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:89-98]().
-   `sample_receptacle()`: Selects a receptacle from the `receptacle_set` [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:99-154]().
-   `sample_object()`: Selects an object from the `object_set` [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:156-164]().
-   `sample_placement()`: Attempts to place the object on the receptacle, using `sutils.snap_down` for physics-based placement [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:221-404]().
-   `sample_object_in_receptacle()`: High-level function to sample and place an object [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:406-515]().

Object placement uses the following workflow:
1.  Sample an object from the object set
2.  Sample a receptacle from the receptacle set
3.  Sample a position on the receptacle
4.  Try to snap the object to the surface using `sutils.snap_down` [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:290]().
5.  Check for collisions and physics stability
6.  Accept or reject the placement

Sources: [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:31-515](), [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:310-413]().

### Placement Constraints

Object samplers support various constraints:
-   `nav_to_min_distance`: Ensures objects are placed within a navigable distance [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:45]().
-   `constrain_to_largest_nav_island`: Ensures objects are on the main navigable island [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:46]().
-   `sample_region_ratio`: Controls the distribution of placements on receptacles [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:43]().
-   `orientation_sample`: Controls how object orientations are sampled ("up", "all", "none") [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:42]().

Sources: [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:36-87]().

## Kinematic Relationships

The `KinematicRelationshipManager` tracks and applies kinematic relationships between objects, ensuring that child objects move correctly relative to their parents.

### RelationshipGraph

The `RelationshipGraph` class uses bi-directional dictionaries to simulate a tree relationship between objects [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:29-36]().

```mermaid
classDiagram
    class RelationshipGraph {
        +obj_to_children: Dict~int, List~int~~
        +obj_to_parents: Dict~int, int~
        +relation_types: Dict~Tuple~int, int~, str~
        +add_relation(parent, child, rel_type)
        +remove_relation(parent, child)
        +remove_obj_relations(obj, parents_only)
        +get_root_parents()
        +get_human_readable_relationship_forest(sim, do_print)
    }
```

Sources: [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:29-156]().

Key methods:
-   `add_relation(parent: int, child: int, rel_type: str)`: Adds a relationship connection [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:38-62]().
-   `remove_relation(parent: int, child: int)`: Removes a relationship between a pair of objects [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:63-81]().
-   `remove_obj_relations(obj: int, parents_only: bool = False)`: Removes all relationships for a given object [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:83-100]().
-   `get_root_parents() -> List[int]`: Gets a list of root objects (parents with no parents) [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:102-112]().
-   `get_human_readable_relationship_forest(sim, do_print: bool = False) -> Dict[str, List[Tuple[str, str]]]`: Returns a human-readable version of the relationship forest [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:114-156]().

### KinematicRelationshipManager Class

The `KinematicRelationshipManager` class manages the kinematic relationships between objects. It is initialized with a `habitat_sim.Simulator` instance [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:157-164]().

The `test_kinematic_relationship_manager` in `test/test_kinematic_relationship_manager.py` demonstrates how to initialize the manager, add relationships, apply transformations, and remove relationships [test/test_kinematic_relationship_manager.py:25-171]().

Sources: [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:157-164](), [test/test_kinematic_relationship_manager.py:25-171]().

## Object State Machines

The `object_state_machine.py` module implements a state-machine architecture for representing and managing non-geometric object states (e.g., "powered on", "clean vs dirty") via metadata manipulation.

### Core Utilities

-   `get_state_of_obj(obj, state_name: str) -> Any`: Tries to get the specified state from an object's "object_states" user-defined metadata [habitat-lab/habitat/sims/habitat_simulator/object_state_machine.py:28-44]().
-   `set_state_of_obj(obj, state_name: str, state_val: Any)`: Sets the specified state in an object's "object_states" user-defined metadata [habitat-lab/habitat/sims/habitat_simulator/object_state_machine.py:46-64]().

Sources: [habitat-lab/habitat/sims/habitat_simulator/object_state_machine.py:28-64]().

### ObjectStateSpec

This is an abstract base class for object states specifications, defining the API for inherited and extended states [habitat-lab/habitat/sims/habitat_simulator/object_state_machine.py:70-87]().

```mermaid
classDiagram
    class ObjectStateSpec {
        +name: str
        +type: Any
        +display_name: str
        +accepted_semantic_classes: List~str~
        +is_affordance_of_obj(obj)
        +update_state_context(sim)
        +update_state(sim, obj, dt)
        +default_value()
        +draw_context(debug_line_render, camera_transform)
        +draw_state(obj, debug_line_render, camera_transform)
    }

    ObjectStateSpec <|-- BooleanObjectState

    class BooleanObjectState {
        +display_name_true: str
        +display_name_false: str
    }
```

Sources: [habitat-lab/habitat/sims/habitat_simulator/object_state_machine.py:70-180]().

Key methods:
-   `is_affordance_of_obj(obj) -> bool`: Determines if an object instance can have this state by checking its semantic class [habitat-lab/habitat/sims/habitat_simulator/object_state_machine.py:89-107]().
-   `update_state_context(sim)`: Updates internal state context independent of individual objects' states [habitat-lab/habitat/sims/habitat_simulator/object_state_machine.py:109-114]().
-   `update_state(sim, obj, dt)`: Adds state machine logic to modify the state of an object [habitat-lab/habitat/sims/habitat_simulator/object_state_machine.py:116-129]().
-   `default_value() -> Any`: Returns a default value if an object does not have a value for this state defined [habitat-lab/habitat/sims/habitat_simulator/object_state_machine.py:131-134]().
-   `draw_context(debug_line_render, camera_transform)`: Draws context cues independent of individual objects' state [habitat-lab/habitat/sims/habitat_simulator/object_state_machine.py:136-147]().
-   `draw_state(obj, debug_line_render, camera_transform)`: Draws debug lines visualizing this state for the object [habitat-lab/habitat/sims/habitat_simulator/object_state_machine.py:149-160]().

`BooleanObjectState` is an abstract base class for boolean type states, defining standard handling for them [habitat-lab/habitat/sims/habitat_simulator/object_state_machine.py:163-180]().

Sources: [habitat-lab/habitat/sims/habitat_simulator/object_state_machine.py:70-180]().

## Object Manipulation Actions

Habitat-Lab provides a set of actions for agents to manipulate objects in the environment.

### Action Hierarchy

```mermaid
classDiagram
    class SimulatorTaskAction {
        +action_space
        +step()
        +reset()
    }
    
    class ArticulatedAgentAction {
        #_action_arg_prefix
        #_sim
        #cur_articulated_agent
        #cur_grasp_mgr
    }
    
    SimulatorTaskAction <|-- ArticulatedAgentAction
    ArticulatedAgentAction <|-- ArmAction
    ArticulatedAgentAction <|-- ArmRelPosAction
    ArticulatedAgentAction <|-- ArmRelPosMaskAction
    ArticulatedAgentAction <|-- ArmAbsPosAction
    ArticulatedAgentAction <|-- BaseVelAction
    
    class ArmAction {
        +arm_ctrlr
        +grip_ctrlr
        +disable_grip
    }
    
    class GripSimulatorTaskAction {
        +requires_action
    }
    
    SimulatorTaskAction <|-- GripSimulatorTaskAction
    GripSimulatorTaskAction <|-- MagicGraspAction
    GripSimulatorTaskAction <|-- SuctionGraspAction
    GripSimulatorTaskAction <|-- GazeGraspAction
```

Sources: [habitat-lab/habitat/sims/habitat_simulator/actions.py](), [habitat-lab/habitat/tasks/rearrange/actions/actions.py:38-440](), [habitat-lab/habitat/tasks/rearrange/actions/grip_actions.py:28-301]().

### Arm Actions

Arm actions control the articulated agent's arm movements:

| Action Class | Description |
| :----------- | :---------- |
| `ArmAction` | Combined arm control and grip control |
| `ArmRelPosAction` | Offset arm joint positions by delta values |
| `ArmRelPosMaskAction` | Offset arm joints with a mask for selective control |
| `ArmAbsPosAction` | Set absolute arm joint positions |
| `ArmRelPosKinematicAction` | Kinematic control of arm joints |

Sources: [habitat-lab/habitat/tasks/rearrange/actions/actions.py:102-362]().

### Grip Actions

Grip actions control how agents grasp and release objects:

| Action Class | Description |
| :----------- | :---------- |
| `MagicGraspAction` | Simplified grasping based on proximity |
| `SuctionGraspAction` | Suction-based grasping using contact points |
| `GazeGraspAction` | Grasping based on the agent's gaze direction |

Sources: [habitat-lab/habitat/tasks/rearrange/actions/grip_actions.py:38-301]().

#### Grip Workflow

```mermaid
graph TD
    subgraph "Object Grasping Workflow"
        CheckGrasp["Check if already grasping"]
        FindObjects["Find nearby objects"]
        SelectObject["Select closest object"]
        DistanceCheck["Check distance to object"]
        SnapToObject["snap_to_obj()<br/>Attach object to gripper"]
        UpdatePhysics["Update physics constraints"]
    end
    
    CheckGrasp -->|"Not grasping"| FindObjects
    FindObjects --> SelectObject
    SelectObject --> DistanceCheck
    DistanceCheck -->|"Within threshold"| SnapToObject
    DistanceCheck -->|"Too far"| Fail["Grasp fails"]
    SnapToObject --> UpdatePhysics
    UpdatePhysics --> Success["Object grasped"]
    
    CheckGrasp -->|"Already grasping"| AlreadyGrasping["Maintain current grasp"]
```

Sources: [habitat-lab/habitat/tasks/rearrange/actions/grip_actions.py:44-96](), [habitat-lab/habitat/tasks/rearrange/actions/grip_actions.py:104-158]().

## Episode Generation

The `RearrangeEpisodeGenerator` class creates episodes with procedurally placed objects:

### Episode Generation Workflow

```mermaid
graph TD
    subgraph "Episode Generation"
        InitSim["Initialize simulator (self.initialize_sim)"]
        LoadScene["Load scene"]
        GetResourceSets["_get_resource_sets()<br/>Extract scene, object, receptacle sets"]
        GetSamplers["_get_scene_sampler(), _get_obj_samplers(), _get_ao_state_samplers()<br/>Setup samplers"]
        FindRecep["find_receptacles()<br/>Find receptacles in scene"]
        SampleObjs["ObjectSampler.sample_object_in_receptacle()<br/>Sample objects and place in receptacles"]
        SampleTargets["Sample target positions"]
        ValidateEpisode["validate_episode()<br/>Validate episode stability"]
        SaveEpisode["Save episode"]
    end
    
    InitSim --> LoadScene
    LoadScene --> GetResourceSets
    GetResourceSets --> GetSamplers
    GetSamplers --> FindRecep
    FindRecep --> SampleObjs
    SampleObjs --> SampleTargets
    SampleTargets --> ValidateEpisode
    ValidateEpisode -->|"Valid"| SaveEpisode
    ValidateEpisode -->|"Invalid"| InitSim
```

Sources: [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:53-116](), [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:1117](), [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:116-173](), [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:634-683](), [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:406-515]().

The generator:
1.  Initializes the simulator (`self.initialize_sim`) [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:100-101]().
2.  Loads the scene.
3.  Extracts and validates scene, object, and receptacle sets from the config (`_get_resource_sets`) [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:116-173]().
4.  Sets up object, scene, and articulated object state samplers (`_get_scene_sampler`, `_get_obj_samplers`, `_get_ao_state_samplers`) [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:105-107]().
5.  Finds available receptacles in the scene using `find_receptacles` [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:634-683]().
6.  Samples objects from the object sets and places them on receptacles using `ObjectSampler.sample_object_in_receptacle` [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:406-515]().
7.  Optionally samples target locations for objects.
8.  Validates the episode for stability (`validate_episode`) [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:1117]().
9.  Saves the episode.

Sources: [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:53-173](), [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:1117](), [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:634-683](), [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:406-515]().

## Debugging and Visualization

The `DebugVisualizer` provides tools for visualizing object manipulation:

```python
# Create a debug visualizer
dbv = DebugVisualizer(sim)

# Visualize object placement
dbv.get_observation().show()

# Visualize a specific object
dbv.peek(object_handle).show()

# Render debug lines for receptacles
receptacle.debug_draw(sim)

# Draw object highlight
draw_object_highlight(obj, debug_line_render, camera_transform)
```

Sources: [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:227-686](), [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:173-195]().

Key functions:
-   `DebugObservation`: A wrapper class for accessing, saving, showing, and manipulating numpy image matrices with PIL [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:82-170]().
-   `project_point(render_camera, point)`: Projects a 3D point into the render\_camera's 2D screen space [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:24-45]().
-   `stitch_image_matrix(images, num_col)`: Stitches together a set of images into a single image matrix [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:48-79]().
-   `draw_object_highlight(obj, debug_line_render, camera_transform, color)`: Draws a circle around an object to highlight it [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:173-195]().

Sources: [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:24-195]().

## Conclusion

The object manipulation system in Habitat-Lab provides a comprehensive framework for placing, interacting with, and manipulating objects in simulated environments. It combines physics-based placement, receptacle definitions, and articulated agent actions to enable realistic object interactions for embodied AI research.

---

# Page: Navigation and Pathfinding

# Navigation and Pathfinding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-lab/habitat/articulated_agents/robots/spot_robot.py](habitat-lab/habitat/articulated_agents/robots/spot_robot.py)
- [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human_social_nav.yaml](habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human_social_nav.yaml)
- [habitat-lab/habitat/config/benchmark/rearrange/play/play_spot.yaml](habitat-lab/habitat/config/benchmark/rearrange/play/play_spot.yaml)
- [habitat-lab/habitat/config/habitat/simulator/sensor_setups/spot_agent.yaml](habitat-lab/habitat/config/habitat/simulator/sensor_setups/spot_agent.yaml)
- [habitat-lab/habitat/config/habitat/task/rearrange/actions/spot_base_arm_empty.yaml](habitat-lab/habitat/config/habitat/task/rearrange/actions/spot_base_arm_empty.yaml)
- [habitat-lab/habitat/datasets/rearrange/configs/hssd_ycb_multi_goal.yaml](habitat-lab/habitat/datasets/rearrange/configs/hssd_ycb_multi_goal.yaml)
- [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py](habitat-lab/habitat/datasets/rearrange/navmesh_utils.py)
- [habitat-lab/habitat/datasets/rearrange/samplers/__init__.py](habitat-lab/habitat/datasets/rearrange/samplers/__init__.py)
- [habitat-lab/habitat/datasets/rearrange/samplers/scene_sampler.py](habitat-lab/habitat/datasets/rearrange/samplers/scene_sampler.py)
- [habitat-lab/habitat/tasks/rearrange/actions/actions.py](habitat-lab/habitat/tasks/rearrange/actions/actions.py)
- [habitat-lab/habitat/tasks/rearrange/social_nav/oracle_social_nav_actions.py](habitat-lab/habitat/tasks/rearrange/social_nav/oracle_social_nav_actions.py)
- [scripts/hab2_bench/assert_bench.py](scripts/hab2_bench/assert_bench.py)
- [test/test_navmesh_utils.py](test/test_navmesh_utils.py)

</details>



This document explains the navigation and pathfinding systems in Habitat-Lab that enable agents to find paths and navigate through virtual environments. These systems are fundamental components for embodied AI tasks like point navigation, object navigation, and rearrangement.

## Overview

The navigation system in Habitat-Lab provides infrastructure for:
- Finding paths between locations using NavMesh-based pathfinding
- Following paths using actions like move forward and turn
- Checking visibility and occlusion between points
- Placing agents at navigable positions
- Controlling agent movement through velocity-based utilities

```mermaid
graph TD
    subgraph "Navigation and Pathfinding System"
        NavMesh["Navigation Mesh (NavMesh)"]
        PathFinder["habitat_sim.nav.PathFinder"]
        PathFollower["ShortestPathFollower"]
        NavUtils["Navigation Utilities"]
        OracleNav["Oracle Navigation Actions"]
        VelControl["Velocity Control"]
    end

    NavMesh --> PathFinder
    PathFinder --> PathFollower
    PathFinder --> NavUtils
    NavUtils --> OracleNav
    VelControl --> OracleNav
```

Sources:
- [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py]()
- [habitat-lab/habitat/tasks/rearrange/social_nav/oracle_social_nav_actions.py]()

## Navigation Mesh (NavMesh)

The Navigation Mesh (NavMesh) is a data structure that represents the walkable surfaces in an environment. It forms the foundation of all pathfinding operations in Habitat.

### Key NavMesh Concepts:

- **Islands**: Disconnected regions of navigable space (e.g., different floors in a building)
- **Agent parameters**: Physical dimensions that affect NavMesh generation (radius, height, climb height)
- **Snap points**: Projecting arbitrary positions onto the nearest navigable point on the NavMesh

```mermaid
graph TD
    subgraph "NavMesh Structure"
        NavMesh["Navigation Mesh"]
        Islands["NavMesh Islands"]
        Config["NavMesh Configuration"]
        
        NavMesh --> Islands
        NavMesh --> Config
        
        Islands --> Island0["Island 0"]
        Islands --> Island1["Island 1"]
        Islands --> IslandN["Island n"]
        
        Config --> AgentRadius["agent_radius"]
        Config --> AgentHeight["agent_height"]
        Config --> MaxClimb["agent_max_climb"]
    end
```

Sources:
- [habitat-lab/habitat/datasets/rearrange/configs/hssd_ycb_multi_goal.yaml:145-149]()
- [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py]()

## PathFinder and ShortestPath

The core pathfinding functionality is provided through the `habitat_sim.nav.PathFinder` class, which interfaces with the NavMesh to find paths between points and perform navigability checks.

```mermaid
graph TD
    subgraph "PathFinder System"
        PF["PathFinder"]
        SP["ShortestPath"]
        Operations["Key Operations"]
        
        PF --> SP
        PF --> Operations
        
        SP --> Start["requested_start"]
        SP --> End["requested_end"]
        SP --> Points["points"]
        SP --> Found["path_found"]
        
        Operations --> SnapPoint["snap_point()"]
        Operations --> IsNavigable["is_navigable()"]
        Operations --> RandomPoint["get_random_navigable_point()"]
        Operations --> FindPath["find_path()"]
    end
```

### Key PathFinder Methods:

- `find_path(path)`: Computes the shortest path between two points
- `snap_point(point, island_id)`: Projects a point onto the NavMesh
- `is_navigable(point)`: Checks if a point is on the NavMesh
- `get_random_navigable_point()`: Returns a random point on the NavMesh

### ShortestPath Object:

The `ShortestPath` object contains the path data:
- `requested_start`: Starting point for the path
- `requested_end`: Destination point for the path
- `points`: List of waypoints forming the path

### Example Path Finding:

```python
# Creating a path object
path = habitat_sim.ShortestPath()
path.requested_start = agent_pos
path.requested_end = target_pos

# Finding the path using PathFinder
found_path = sim.pathfinder.find_path(path)
if found_path:
    path_points = path.points  # List of 3D points forming the path
```

Sources:
- [habitat-lab/habitat/tasks/rearrange/social_nav/oracle_social_nav_actions.py:89-90]()

## ShortestPathFollower

The `ShortestPathFollower` provides a high-level API for agents to follow paths by calculating the next action to take at each step.

```mermaid
graph TD
    subgraph "ShortestPathFollower System"
        SPF["ShortestPathFollower"]
        GetNextAction["get_next_action()"]
        Params["Parameters"]
        
        SPF --> GetNextAction
        SPF --> Params
        
        GetNextAction --> Actions["Actions"]
        Actions --> Forward["MOVE_FORWARD"]
        Actions --> TurnLeft["TURN_LEFT"]
        Actions --> TurnRight["TURN_RIGHT"]
        
        Params --> Radius["goal_radius"]
        Params --> FwdStep["forward_step_size"]
        Params --> TurnStep["turn_step_size"]
    end
```

### Example Usage:

```python
# Initialize follower with simulator and goal parameters
follower = ShortestPathFollower(env.habitat_env.sim, goal_radius, False)

# In episode loop
while not env.habitat_env.episode_over:
    # Get next action to reach goal
    best_action = follower.get_next_action(
        env.habitat_env.current_episode.goals[0].position
    )
    if best_action is None:
        break
    
    # Take the action
    observations, reward, done, info = env.step(best_action)
```

Sources:
- [habitat-lab/habitat/tasks/rearrange/social_nav/oracle_social_nav_actions.py:89-90]()

## NavMesh Utilities

Habitat-Lab provides various utilities for working with NavMeshes, including visibility checking, agent placement, and navigability testing.

```mermaid
graph TD
    subgraph "NavMesh Utilities"
        Occlusion["Occlusion Utilities"]
        Placement["Placement Utilities"]
        Navigation["Navigation Utilities"]
        
        Occlusion --> SnapPointOccluded["snap_point_is_occluded()"]
        
        Placement --> UnoccludedSnap["unoccluded_navmesh_snap()"]
        Placement --> EmbodiedSnap["embodied_unoccluded_navmesh_snap()"]
        
        Navigation --> IsCollision["is_collision()"]
        Navigation --> PathNavigable["path_is_navigable_given_robot()"]
        Navigation --> IsAccessible["is_accessible()"]
        Navigation --> IsOutdoor["is_outdoor()"]
    end
```

### Key NavMesh Utilities:

1.  **Occlusion Checking**:
    -   `snap_point_is_occluded(target, snap_point, height, sim, granularity, target_object_ids, ignore_object_ids)`: Uses raycasting to check if a target is visible from a NavMesh point, considering agent height and object IDs to ignore or target. [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py:31-92]()

2.  **Placement Utilities**:
    -   `unoccluded_navmesh_snap(pos, height, pathfinder, sim, target_object_ids, ignore_object_ids, island_id, search_offset, test_batch_size, max_samples, min_sample_dist)`: Finds an approximation of the closest unoccluded snap point to a given position on the NavMesh, considering visibility via raycasting. [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py:95-149]()
    -   `embodied_unoccluded_navmesh_snap()`: (Not shown in provided code, but implied by `test_unoccluded_snapping_utils`) Places an embodied agent (like a robot) at a position where it can see a target, ensuring no collisions and unoccluded view. [test/test_navmesh_utils.py:79-87]()

3.  **Navigability Checking**:
    -   `general_sim_collision(sim, agent)`: Checks for collisions between an agent and the simulation environment. [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py:15-18]()
    -   `path_is_navigable_given_robot()`: (Not shown in provided code) Checks if a robot can navigate along a path without collisions.
    -   `is_accessible()`: (Not shown in provided code) Determines if a point is accessible from the NavMesh.
    -   `is_outdoor()`: (Not shown in provided code) Checks if a point is in an outdoor area.

Sources:
- [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py:31-92]()
- [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py:95-149]()
- [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py:15-18]()
- [test/test_navmesh_utils.py:79-87]()

## Velocity Control and Movement

For fine-grained control of agent movement, Habitat provides velocity-based movement utilities.

```mermaid
graph TD
    subgraph "Velocity Control System"
        SVCE["SimpleVelocityControlEnv"]
        VelocityControl["habitat_sim.physics.VelocityControl"]
        Act["act()"]
        ComputeTurn["compute_turn()"]
        
        SVCE --> VelocityControl
        SVCE --> Act
        
        Act --> Inputs["Transform & Velocity"]
        Act --> Output["New Transform"]
        
        ComputeTurn --> TurnVelocity["Angular Velocity"]
    end
```

### SimpleVelocityControlEnv:

The `SimpleVelocityControlEnv` class provides a simplified interface for velocity-based agent control:

-   Accepts current transformation matrix and velocity values
-   Translates these into linear and angular velocities
-   Integrates the velocities over time to produce smooth movement
-   Returns the updated transformation matrix

### Movement Utilities:

-   `compute_turn(rel_targ, turn_velocity, robot_forward)`: Calculates the appropriate angular velocity to turn toward a target. [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py:517-530]()

### Example:

```python
# Initialize velocity control
velocity_control = SimpleVelocityControlEnv()

# Get new transform based on current transform and velocities
new_transform = velocity_control.act(
    current_transform, 
    [linear_velocity, angular_velocity]
)
```

Sources:
- [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py:517-530]()
- [habitat-lab/habitat/tasks/rearrange/social_nav/oracle_social_nav_actions.py:10-15]()

## Oracle Navigation Actions

Habitat provides "oracle" navigation actions that automatically navigate an agent to a target position. These are high-level actions that use the pathfinding system internally.

```mermaid
graph TD
    subgraph "Oracle Navigation Actions"
        BaseClasses["Base Classes"]
        NavActions["Navigation Actions"]
        MotionTypes["Motion Types"]
        
        BaseClasses --> BaseVelAction["BaseVelAction"]
        BaseClasses --> HumanoidJointAction["HumanoidJointAction"]
        
        NavActions --> OracleNavAction["OracleNavAction"]
        NavActions --> OracleNavCoordinateAction["OracleNavCoordAction"]
        NavActions --> OracleNavRandCoordAction["OracleNavRandCoordAction"]
        
        MotionTypes --> BaseVelocity["base_velocity"]
        MotionTypes --> HumanJoints["human_joints"]
        
        OracleNavAction --> PathFinder["habitat_sim.nav.PathFinder"]
        OracleNavAction --> MotionTypes
    end
```

### Oracle Navigation Action Types:

1.  **OracleNavAction**:
    -   Navigates to a specific entity (object) in the environment.
    -   Gets the entity position and finds a valid position near it.
    -   Computes a path to that position.
    -   Controls either base velocity or humanoid joints.

2.  **OracleNavCoordAction**:
    -   An action that commands the agent to navigate to a sequence of random navigation targets (or (x,y) coordinates). [habitat-lab/habitat/tasks/rearrange/social_nav/oracle_social_nav_actions.py:29-34]()
    -   It uses `_get_target_for_coord` to determine the target position and then computes a path to it. [habitat-lab/habitat/tasks/rearrange/social_nav/oracle_social_nav_actions.py:53-75]()

3.  **OracleNavRandCoordAction**:
    -   This action is registered as `OracleNavRandCoordAction` in the configuration. [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human_social_nav.yaml:131-135]() It extends `OracleNavCoordAction` to navigate to random navigable points.

### Motion Control Types:

Oracle navigation actions support two types of motion control:
-   `base_velocity`: Controls the linear and angular velocity of the agent's base (for robots). [habitat-lab/habitat/tasks/rearrange/social_nav/oracle_social_nav_actions.py:119-163]()
-   `human_joints`: Controls joint positions for humanoid agents. [habitat-lab/habitat/tasks/rearrange/social_nav/oracle_social_nav_actions.py:165-168]()

Sources:
- [habitat-lab/habitat/tasks/rearrange/social_nav/oracle_social_nav_actions.py:29-34]()
- [habitat-lab/habitat/tasks/rearrange/social_nav/oracle_social_nav_actions.py:53-75]()
- [habitat-lab/habitat/tasks/rearrange/social_nav/oracle_social_nav_actions.py:119-163]()
- [habitat-lab/habitat/tasks/rearrange/social_nav/oracle_social_nav_actions.py:165-168]()
- [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human_social_nav.yaml:131-135]()

## Integration with Tasks and Benchmarks

Navigation and pathfinding are core components of many Habitat tasks and benchmarks.

```mermaid
graph TD
    subgraph "Navigation in Tasks & Benchmarks"
        NavSystem["Navigation System"]
        Tasks["Navigation Tasks"]
        Benchmarks["Benchmarks"]
        Metrics["Metrics"]
        
        NavSystem --> Tasks
        NavSystem --> Benchmarks
        Benchmarks --> Metrics
        
        Tasks --> PointNav["PointNav"]
        Tasks --> ObjectNav["ObjectNav"]
        Tasks --> SocialNav["Social Navigation"]
        
        Metrics --> Success["Success Rate"]
        Metrics --> SPL["Success weighted by Path Length"]
        Metrics --> Distance["Distance to Goal"]
        Metrics --> Collision["Collision Rate"]
    end
```

### Common Navigation Tasks:

-   **PointNav**: Navigate to a specified point.
-   **ObjectNav**: Navigate to an object of a specified category.
-   **Social Navigation**: Navigate while considering social constraints with humans. This is exemplified by the `RearrangePddlSocialNavTask-v0` task type. [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human_social_nav.yaml:76]()

### Navigation Metrics:

-   **Success**: Whether the agent reached the goal. For social navigation, this is measured by `social_nav_seek_success`. [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human_social_nav.yaml:78]()
-   **SPL (Success weighted by Path Length)**: Success considering path efficiency.
-   **Distance to Goal**: Remaining distance to target, e.g., `dist_to_goal` and `object_to_goal_distance`. [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human_social_nav.yaml:30-31]()
-   **Collision Rate**: Rate of collisions during navigation, measured by `did_agents_collide` and `num_agents_collide`. [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human_social_nav.yaml:26-27]()

### Configuration Example:

Navigation parameters are typically configured in YAML files. For instance, `hssd_ycb_multi_goal.yaml` defines `agent_radius`, `agent_height`, `agent_max_climb` for NavMesh generation, and `check_navigable` with `navmesh_offset` for collision checking. [habitat-lab/habitat/datasets/rearrange/configs/hssd_ycb_multi_goal.yaml:146-156]() The `spot_agent.yaml` configures sensor setups for the Spot robot, which are relevant for navigation tasks. [habitat-lab/habitat/config/habitat/simulator/sensor_setups/spot_agent.yaml:1-13]()

```yaml
# Navigation parameters example
check_navigable: True
navmesh_offset: [[0.0, 0.0], [0.25, 0.0], [-0.25, 0.0]]
max_collision_rate_for_navigable: 0.3
angle_threshold: 0.05
angular_velocity: 1.0
distance_threshold: 0.25
linear_velocity: 1.0
```

Sources:
- [scripts/hab2_bench/assert_bench.py:13-40]()
- [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human_social_nav.yaml:26-31]()
- [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human_social_nav.yaml:76]()
- [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human_social_nav.yaml:78]()
- [habitat-lab/habitat/datasets/rearrange/configs/hssd_ycb_multi_goal.yaml:146-156]()
- [habitat-lab/habitat/config/habitat/simulator/sensor_setups/spot_agent.yaml:1-13]()

## Summary

Habitat-Lab's navigation and pathfinding systems provide a comprehensive set of tools for enabling agent movement in virtual environments. From low-level NavMesh operations to high-level oracle navigation actions, the system offers flexibility for different navigation needs in embodied AI tasks.

The key components covered in this document include:
1.  Navigation Mesh fundamentals
2.  PathFinder and ShortestPath for planning routes
3.  ShortestPathFollower for step-by-step navigation
4.  NavMesh utilities for visibility and agent placement
5.  Velocity-based movement control
6.  Oracle Navigation Actions for automated navigation
7.  Integration with tasks and benchmarks

These navigation capabilities form the foundation for embodied AI agents to explore and interact with virtual environments in Habitat.

---

# Page: Articulated Agents and Controllers

# Articulated Agents and Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/interactive_play.py](examples/interactive_play.py)
- [examples/tutorials/articulated_agents_tutorial.ipynb](examples/tutorials/articulated_agents_tutorial.ipynb)
- [examples/tutorials/humanoids_tutorial.ipynb](examples/tutorials/humanoids_tutorial.ipynb)
- [habitat-lab/habitat/articulated_agent_controllers/__init__.py](habitat-lab/habitat/articulated_agent_controllers/__init__.py)
- [habitat-lab/habitat/articulated_agent_controllers/humanoid_base_controller.py](habitat-lab/habitat/articulated_agent_controllers/humanoid_base_controller.py)
- [habitat-lab/habitat/articulated_agent_controllers/humanoid_seq_pose_controller.py](habitat-lab/habitat/articulated_agent_controllers/humanoid_seq_pose_controller.py)
- [habitat-lab/habitat/articulated_agents/__init__.py](habitat-lab/habitat/articulated_agents/__init__.py)
- [habitat-lab/habitat/articulated_agents/articulated_agent_base.py](habitat-lab/habitat/articulated_agents/articulated_agent_base.py)
- [habitat-lab/habitat/articulated_agents/humanoids/README.md](habitat-lab/habitat/articulated_agents/humanoids/README.md)
- [habitat-lab/habitat/articulated_agents/humanoids/kinematic_humanoid.py](habitat-lab/habitat/articulated_agents/humanoids/kinematic_humanoid.py)
- [habitat-lab/habitat/articulated_agents/manipulator.py](habitat-lab/habitat/articulated_agents/manipulator.py)
- [habitat-lab/habitat/articulated_agents/mobile_manipulator.py](habitat-lab/habitat/articulated_agents/mobile_manipulator.py)
- [habitat-lab/habitat/articulated_agents/robots/__init__.py](habitat-lab/habitat/articulated_agents/robots/__init__.py)
- [habitat-lab/habitat/articulated_agents/robots/fetch_robot.py](habitat-lab/habitat/articulated_agents/robots/fetch_robot.py)
- [habitat-lab/habitat/articulated_agents/robots/stretch_robot.py](habitat-lab/habitat/articulated_agents/robots/stretch_robot.py)
- [habitat-lab/habitat/articulated_agents/static_manipulator.py](habitat-lab/habitat/articulated_agents/static_manipulator.py)
- [habitat-lab/habitat/datasets/rearrange/samplers/object_target_sampler.py](habitat-lab/habitat/datasets/rearrange/samplers/object_target_sampler.py)
- [habitat-lab/habitat/tasks/rearrange/actions/humanoid_actions.py](habitat-lab/habitat/tasks/rearrange/actions/humanoid_actions.py)
- [habitat-lab/habitat/tasks/rearrange/articulated_agent_manager.py](habitat-lab/habitat/tasks/rearrange/articulated_agent_manager.py)
- [habitat-lab/habitat/utils/humanoid_utils.py](habitat-lab/habitat/utils/humanoid_utils.py)
- [scripts/export_smplx_bodies.py](scripts/export_smplx_bodies.py)

</details>



This page details the implementation of articulated agents (robots and humanoids) and their controllers within Habitat-Lab. It covers the core classes, data structures, and mechanisms that enable simulating and controlling complex agents capable of interaction with the environment.

## Articulated Agent Hierarchy

Habitat-Lab defines a class hierarchy for articulated agents, starting from a generic interface and specializing into mobile manipulators and humanoids. This structure allows for modularity and reuse of common functionalities.

```mermaid
graph TD
    A[ArticulatedAgentInterface] --> B[ArticulatedAgentBase]
    A --> C[Manipulator]
    B --> D[MobileManipulator]
    C --> D
    D --> E[KinematicHumanoid]
    D --> F[FetchRobot]
    D --> G[StretchRobot]
    D --> H[SpotRobot]
    C --> I[StaticManipulator]
```

**Diagram: Articulated Agent Class Hierarchy**

Sources:
- [habitat-lab/habitat/articulated_agents/articulated_agent_base.py:1-17]()
- [habitat-lab/habitat/articulated_agents/manipulator.py:1-19]()
- [habitat-lab/habitat/articulated_agents/mobile_manipulator.py:112-113]()
- [habitat-lab/habitat/articulated_agents/humanoids/kinematic_humanoid.py:22-22]()
- [habitat-lab/habitat/articulated_agents/robots/fetch_robot.py]()
- [habitat-lab/habitat/articulated_agents/robots/stretch_robot.py]()
- [habitat-lab/habitat/articulated_agents/robots/__init__.py]()
- [habitat-lab/habitat/articulated_agents/static_manipulator.py:57-57]()

### `ArticulatedAgentInterface`

This is the base interface for all articulated agents, defining common properties and methods.

### `ArticulatedAgentBase`

The `ArticulatedAgentBase` class [habitat-lab/habitat/articulated_agents/articulated_agent_base.py:18-299]() provides the foundational implementation for robots with a controllable base. It handles the loading of URDF files, managing joint motors, and defining properties like `base_pos` and `base_rot`.

Key attributes and methods:
- `params`: Stores parameters specific to the articulated agent [habitat-lab/habitat/articulated_agents/articulated_agent_base.py:35-35]().
- `urdf_path`: Path to the agent's URDF file [habitat-lab/habitat/articulated_agents/articulated_agent_base.py:36-36]().
- `_sim`: Reference to the Habitat-Sim simulator instance [habitat-lab/habitat/articulated_agents/articulated_agent_base.py:37-37]().
- `reconfigure()`: Instantiates the robot in the scene, loads the URDF, and sets up initial joint and motor states [habitat-lab/habitat/articulated_agents/articulated_agent_base.py:84-128]().
- `reset()`: Resets joint positions and motors to their initial configuration [habitat-lab/habitat/articulated_agents/articulated_agent_base.py:132-144]().
- `base_pos` and `base_rot`: Properties to get and set the agent's base position and rotation [habitat-lab/habitat/articulated_agents/articulated_agent_base.py:146-177]().

Sources:
- [habitat-lab/habitat/articulated_agents/articulated_agent_base.py]()

### `Manipulator`

The `Manipulator` class [habitat-lab/habitat/articulated_agents/manipulator.py:19-476]() extends `ArticulatedAgentInterface` for robots with a controllable arm. It manages arm and gripper joints, end-effectors, and camera parameters.

Key attributes and methods:
- `params`: Stores `StaticManipulatorParams` or `MobileManipulatorParams` [habitat-lab/habitat/articulated_agents/manipulator.py:37-37]().
- `arm_joints`, `gripper_joints`: Lists of joint IDs for the arm and gripper [habitat-lab/habitat/articulated_agents/manipulator.py:61-62]().
- `ee_offset`, `ee_links`, `ee_constraint`: Define end-effector properties [habitat-lab/habitat/articulated_agents/manipulator.py:63-64]().
- `cameras`: Dictionary mapping camera prefixes to `ArticulatedAgentCameraParams` [habitat-lab/habitat/articulated_agents/manipulator.py:71-77]().
- `reconfigure()`: Sets up arm and gripper joint motors with appropriate gains [habitat-lab/habitat/articulated_agents/manipulator.py:78-140]().
- `update()`: Updates camera transformations and performs checks on joint limits [habitat-lab/habitat/articulated_agents/manipulator.py:141-159]().

Sources:
- [habitat-lab/habitat/articulated_agents/manipulator.py]()
- [habitat-lab/habitat/articulated_agents/static_manipulator.py:15-53]()
- [habitat-lab/habitat/articulated_agents/mobile_manipulator.py:37-110]()

### `MobileManipulator`

The `MobileManipulator` class [habitat-lab/habitat/articulated_agents/mobile_manipulator.py:112-178]() combines the functionalities of `Manipulator` and `ArticulatedAgentBase`, representing robots with both a controllable base and arm. This class is the parent for most robotic agents like Fetch, Spot, and Stretch.

It uses `MobileManipulatorParams` [habitat-lab/habitat/articulated_agents/mobile_manipulator.py:37-110]() to configure its properties, including wheel and leg joints if applicable.

Sources:
- [habitat-lab/habitat/articulated_agents/mobile_manipulator.py]()

### Specific Articulated Agents

Habitat-Lab includes implementations for several common articulated agents:

- **Fetch Robot**: `FetchRobot` [habitat-lab/habitat/articulated_agents/robots/fetch_robot.py]() and `FetchSuctionRobot` [habitat-lab/habitat/articulated_agents/robots/fetch_suction.py]() are mobile manipulators designed for rearrangement tasks.
- **Spot Robot**: `SpotRobot` [habitat-lab/habitat/articulated_agents/robots/spot_robot.py]() represents the Boston Dynamics Spot quadruped robot.
- **Stretch Robot**: `StretchRobot` [habitat-lab/habitat/articulated_agents/robots/stretch_robot.py]() implements the Hello Robot Stretch mobile manipulator.
- **Kinematic Humanoid**: `KinematicHumanoid` [habitat-lab/habitat/articulated_agents/humanoids/kinematic_humanoid.py:22-281]() is a humanoid avatar built upon `MobileManipulator`. It can be controlled by specifying joint rotations and object transformations. It uses a `_get_humanoid_params` method to define its specific parameters [habitat-lab/habitat/articulated_agents/humanoids/kinematic_humanoid.py:23-63]().

Sources:
- [habitat-lab/habitat/articulated_agents/robots/fetch_robot.py]()
- [habitat-lab/habitat/articulated_agents/robots/fetch_suction.py]()
- [habitat-lab/habitat/articulated_agents/robots/spot_robot.py]()
- [habitat-lab/habitat/articulated_agents/robots/stretch_robot.py]()
- [habitat-lab/habitat/articulated_agents/humanoids/kinematic_humanoid.py]()
- [habitat-lab/habitat/articulated_agents/humanoids/README.md:1-26]()

## Articulated Agent Manager

The `ArticulatedAgentManager` class [habitat-lab/habitat/tasks/rearrange/articulated_agent_manager.py:75-265]() is responsible for creating, updating, and managing all articulated agent instances within a simulation.

```mermaid
graph TD
    A[SimulatorConfig] --> B{ArticulatedAgentManager}
    B --> C[ArticulatedAgentData]
    C --> D[MobileManipulator]
    C --> E[RearrangeGraspManager]
    B -- "on_new_scene()" --> D
    B -- "pre_obj_clear()" --> E
    B -- "post_obj_load_reconfigure()" --> D
```

**Diagram: Articulated Agent Manager Overview**

Key functionalities:
- **Initialization**: Iterates through agent configurations (`cfg.agents_order`) and creates instances of `MobileManipulator` (or its subclasses) and `RearrangeGraspManager` for each agent [habitat-lab/habitat/tasks/rearrange/articulated_agent_manager.py:84-122]().
- **`ArticulatedAgentData`**: Stores an agent's `MobileManipulator` instance, `RearrangeGraspManager`s, configuration, and initial joint states [habitat-lab/habitat/tasks/rearrange/articulated_agent_manager.py:44-54]().
- **`on_new_scene()`**: Called when a new scene is loaded. It reconfigures grasp managers and re-creates the articulated agent simulator objects [habitat-lab/habitat/tasks/rearrange/articulated_agent_manager.py:140-157]().
- **`pre_obj_clear()`**: Resets grasp constraints and object references before objects are removed from the scene [habitat-lab/habitat/tasks/rearrange/articulated_agent_manager.py:159-169]().
- **`post_obj_load_reconfigure()`**: Sets the starting configurations of robots, potentially adding noise to joint parameters [habitat-lab/habitat/tasks/rearrange/articulated_agent_manager.py:171-187]().

Sources:
- [habitat-lab/habitat/tasks/rearrange/articulated_agent_manager.py]()

## Humanoid Controllers

Habitat-Lab provides specialized controllers for humanoids to generate realistic motion from high-level commands.

### `HumanoidBaseController`

The `HumanoidBaseController` [habitat-lab/habitat/articulated_agent_controllers/humanoid_base_controller.py:74-118]() is a generic class for replaying SMPL-X motions. It defines the `Pose` [habitat-lab/habitat/articulated_agent_controllers/humanoid_base_controller.py:20-39]() and `Motion` [habitat-lab/habitat/articulated_agent_controllers/humanoid_base_controller.py:40-73]() data structures to represent humanoid poses and sequences of poses.

Key attributes and methods:
- `motion_fps`: The frames per second at which the motion should be played [habitat-lab/habitat/articulated_agent_controllers/humanoid_base_controller.py:81-81]().
- `base_offset`: Offset between the character's root and feet [habitat-lab/habitat/articulated_agent_controllers/humanoid_base_controller.py:82-82]().
- `reset()`: Resets the controller's internal state and sets the base transformation [habitat-lab/habitat/articulated_agent_controllers/humanoid_base_controller.py:99-105]().
- `get_pose()`: Obtains the controller joints, offset, and base transform in a vectorized form for `HumanoidJointAction` [habitat-lab/habitat/articulated_agent_controllers/humanoid_base_controller.py:107-118]().

Sources:
- [habitat-lab/habitat/articulated_agent_controllers/humanoid_base_controller.py]()

### `HumanoidRearrangeController`

The `HumanoidRearrangeController` [habitat-lab/habitat/articulated_agent_controllers/humanoid_rearrange_controller.py]() (not fully shown in provided content, but referenced) is designed for navigation and pick-and-place tasks. It generates walk cycle animations and reaching motions.

It is instantiated in actions like `HumanoidPickAction` [habitat-lab/habitat/tasks/rearrange/actions/humanoid_actions.py:59-70]() and used to calculate poses for the humanoid.

Sources:
- [habitat-lab/habitat/articulated_agent_controllers/humanoid_rearrange_controller.py]()
- [habitat-lab/habitat/tasks/rearrange/actions/humanoid_actions.py:59-70]()
- [habitat-lab/habitat/articulated_agents/humanoids/README.md:38-47]()

### `HumanoidSeqPoseController`

The `HumanoidSeqPoseController` [habitat-lab/habitat/articulated_agent_controllers/humanoid_seq_pose_controller.py:18-127]() replays pre-computed motion data files feed-forward. This is useful for playing back motion capture data or animation sequences.

Key attributes and methods:
- `motion_pose_path`: Path to the file containing motion poses [habitat-lab/habitat/articulated_agent_controllers/humanoid_seq_pose_controller.py:29-29]().
- `humanoid_motion`: An instance of `Motion` loaded from the `motion_pose_path` [habitat-lab/habitat/articulated_agent_controllers/humanoid_seq_pose_controller.py:42-47]().
- `next_pose()`: Advances to the next pose in the motion sequence [habitat-lab/habitat/articulated_agent_controllers/humanoid_seq_pose_controller.py:77-91]().
- `prev_pose()`: Moves to the previous pose in the motion sequence [habitat-lab/habitat/articulated_agent_controllers/humanoid_seq_pose_controller.py:93-105]().
- `calculate_pose()`: Sets the joint transforms according to the current frame [habitat-lab/habitat/articulated_agent_controllers/humanoid_seq_pose_controller.py:107-127]().

Sources:
- [habitat-lab/habitat/articulated_agent_controllers/humanoid_seq_pose_controller.py]()
- [habitat-lab/habitat/articulated_agents/humanoids/README.md:49-56]()

### Motion Conversion (`MotionConverterSMPLX`)

The `MotionConverterSMPLX` class [habitat-lab/habitat/utils/humanoid_utils.py:186-349]() provides utilities to convert motion data from SMPL-X format to a format compatible with Habitat's humanoid controllers.

Key functionalities:
- **`convert_pose_to_rotation()`**: Converts a single pose from SMPL-X (where character faces +X and Z is up) to Habitat format (character faces -Z and +Y is up) [habitat-lab/habitat/utils/humanoid_utils.py:210-239]().
- It uses PyBullet internally to handle joint information and transformations [habitat-lab/habitat/utils/humanoid_utils.py:197-204]().

Sources:
- [habitat-lab/habitat/utils/humanoid_utils.py]()
- [habitat-lab/habitat/articulated_agents/humanoids/README.md:58-68]()

## Example Usage: Interactive Play

The `examples/interactive_play.py` script [examples/interactive_play.py:1-803]() demonstrates how to manually control articulated agents in Habitat. It supports both velocity and Inverse Kinematics (IK) control for robots, and direct joint control or controller-driven motion for humanoids.

```mermaid
graph TD
    A[User Input (Pygame)] --> B{get_input_vel_ctlr}
    B -- "Velocity Control" --> C[Arm/Base Actions]
    B -- "IK Control" --> D[IK Helper]
    B -- "Humanoid Control" --> E[HumanoidRearrangeController]
    E --> F[HumanoidJointAction]
    C --> G[env.step()]
    D --> G
    F --> G
    G --> H[Observations]
```

**Diagram: Interactive Play Data Flow**

Key aspects:
- **Input Handling**: Uses Pygame to capture keyboard inputs for controlling agent movement and arm/gripper actions [examples/interactive_play.py:149-205]().
- **Agent Selection**: Allows switching between multiple articulated agents if present in the scene [examples/interactive_play.py:31-31]().
- **Control Modes**:
    - **Velocity Control**: Directly sets joint velocities for arm and base movements [examples/interactive_play.py:173-205]().
    - **IK Control**: (Enabled with `--add-ik`) Uses an `IkHelper` to compute joint configurations for desired end-effector poses [examples/interactive_play.py:210-229]().
    - **Humanoid Control**: (Enabled with `--control-humanoid`) Utilizes `HumanoidRearrangeController` to generate joint poses for walking and reaching [examples/interactive_play.py:100-101]().
- **Action Mapping**: Maps keyboard inputs to specific action arguments for the `env.step()` function [examples/interactive_play.py:161-205]().
- **Visualization**: Can record observations to video (`--save-obs`) [examples/interactive_play.py:38-38]().

Sources:
- [examples/interactive_play.py]()
- [habitat-lab/habitat/articulated_agent_controllers/humanoid_rearrange_controller.py]()
- [habitat-lab/habitat/tasks/rearrange/actions/humanoid_actions.py]()

## Humanoid Pick Action

The `HumanoidPickAction` [habitat-lab/habitat/tasks/rearrange/actions/humanoid_actions.py:25-185]() is an example of a high-level action for humanoids, built on top of `HumanoidJointAction`. It enables the humanoid to approach and pick up objects.

Key functionalities:
- **`lazy_inst_humanoid_controller()`**: Instantiates `HumanoidRearrangeController` if not already present in the task [habitat-lab/habitat/tasks/rearrange/actions/humanoid_actions.py:49-70]().
- **`step()`**:
    - Determines the target object's coordinate [habitat-lab/habitat/tasks/rearrange/actions/humanoid_actions.py:111-112]().
    - Calculates a vector from the humanoid's initial hand coordinate to the object [habitat-lab/habitat/tasks/rearrange/actions/humanoid_actions.py:118-121]().
    - Iteratively moves the hand towards the object (`HandState.APPROACHING`) or retracts it (`HandState.RETRACTING`) [habitat-lab/habitat/tasks/rearrange/actions/humanoid_actions.py:127-173]().
    - Snaps to the object when close enough [habitat-lab/habitat/tasks/rearrange/actions/humanoid_actions.py:140-151]().
    - Calls `humanoid_controller.calculate_reach_pose()` or `humanoid_controller.calculate_stop_pose()` to update the humanoid's joint configuration [habitat-lab/habitat/tasks/rearrange/actions/humanoid_actions.py:175-177]().
    - Passes the calculated joint pose to the `HumanoidJointAction` for execution [habitat-lab/habitat/tasks/rearrange/actions/humanoid_actions.py:179-181]().

Sources:
- [habitat-lab/habitat/tasks/rearrange/actions/humanoid_actions.py]()

---

# Page: Debug Visualization

# Debug Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-baselines/habitat_baselines/il/data/nav_data.py](habitat-baselines/habitat_baselines/il/data/nav_data.py)
- [habitat-baselines/habitat_baselines/il/trainers/pacman_trainer.py](habitat-baselines/habitat_baselines/il/trainers/pacman_trainer.py)
- [habitat-baselines/habitat_baselines/utils/common.py](habitat-baselines/habitat_baselines/utils/common.py)
- [habitat-baselines/habitat_baselines/utils/visualizations/utils.py](habitat-baselines/habitat_baselines/utils/visualizations/utils.py)
- [habitat-lab/habitat/core/utils.py](habitat-lab/habitat/core/utils.py)
- [habitat-lab/habitat/core/vector_env.py](habitat-lab/habitat/core/vector_env.py)
- [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py](habitat-lab/habitat/datasets/rearrange/rearrange_generator.py)
- [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py](habitat-lab/habitat/datasets/rearrange/run_episode_generator.py)
- [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py](habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py)
- [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py](habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py)
- [habitat-lab/habitat/sims/habitat_simulator/actions.py](habitat-lab/habitat/sims/habitat_simulator/actions.py)
- [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py](habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py)
- [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py](habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py)
- [habitat-lab/habitat/utils/visualizations/maps.py](habitat-lab/habitat/utils/visualizations/maps.py)
- [habitat-lab/habitat/utils/visualizations/utils.py](habitat-lab/habitat/utils/visualizations/utils.py)
- [test/test_debug_visualizer.py](test/test_debug_visualizer.py)
- [test/test_rearrange_task.py](test/test_rearrange_task.py)
- [test/test_sim_utils.py](test/test_sim_utils.py)

</details>



This page details the debug visualization utilities available in Habitat-Lab, focusing on the `DebugVisualizer` class, debug line rendering, top-down map generation, and other visualization tools. These tools are crucial for understanding the state of the simulation, debugging agent behavior, and visualizing task-specific information.

## DebugVisualizer

The `DebugVisualizer` class [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:42-43]() provides a singleton interface for generating custom debug RGB images from an already instantiated `habitat_sim.Simulator` instance. It allows for dynamic creation and removal of a dedicated debug agent and sensor, enabling "peeking" into the scene from arbitrary camera poses without interfering with the primary agent's observations.

### Key Features

*   **Dedicated Debug Agent and Sensor**: The `DebugVisualizer` creates its own `habitat_sim.Agent` and `habitat_sim.CameraSensor` (or `habitat_sim.EquirectangularSensorSpec`) [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:49-50]() to capture debug observations. This ensures that debug visualizations do not affect the main simulation state or agent observations.
*   **Flexible Camera Control**: The debug agent's camera can be positioned and oriented programmatically to view any part of the scene.
*   **Observation Retrieval**: The `peek()` method [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:59-60]() allows capturing an observation from the debug camera's current pose.
*   **Equirectangular Projection**: The `equirect` property [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:71-77]() allows switching the debug sensor between a standard camera and an equirectangular camera, useful for wide-angle views.
*   **DebugObservation Wrapper**: Observations are returned wrapped in a `DebugObservation` object [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:88-89](), which provides convenient methods for displaying (`show()`) [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:121-122]() and saving (`save()`) [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:151-152]() the images.

### Usage Example

```python
import habitat_sim
from habitat.sims.habitat_simulator.debug_visualizer import DebugVisualizer
import numpy as np

# Assume 'sim' is an initialized habitat_sim.Simulator instance
# sim_settings = default_sim_settings.copy()
# sim_settings["scene_dataset_config_file"] = "data/replica_cad/replicaCAD.scene_dataset_config.json"
# sim_settings["scene"] = "apt_0"
# hab_cfg = make_cfg(sim_settings)
# sim = habitat_sim.Simulator(hab_cfg)

# Initialize the DebugVisualizer
dbv = DebugVisualizer(sim) # [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:42-43]()

# Create and register the debug agent/sensor
dbv.create_dbv_agent() # [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:49-50]()

# Set the debug camera's pose
debug_pos = np.array([0.0, 1.5, 0.0])
debug_rot = np.array([0.0, 0.0, 0.0, 1.0]) # Quaternion (x, y, z, w)
dbv.set_pose(debug_pos, debug_rot) # [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:62-63]()

# Peek into the scene
debug_obs = dbv.peek("scene") # [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:59-60]()

# Display the observation
debug_obs.show() # [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:121-122]()

# Save the observation
debug_obs.save("debug_output", prefix="my_debug_view_") # [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:151-152]()

# Switch to equirectangular projection
dbv.equirect = True # [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:71-77]()
equirect_obs = dbv.peek("scene")
equirect_obs.show()

# Clean up the debug agent/sensor
dbv.remove_dbv_agent() # [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:52-53]()

# The DebugVisualizer can also be used as a context manager
# with DebugVisualizer(sim) as dbv_ctx:
#     dbv_ctx.create_dbv_agent()
#     # ... use dbv_ctx ...
```
Sources: [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:7-171](), [test/test_debug_visualizer.py:24-81]()

### DebugVisualizer Class Diagram

```mermaid
classDiagram
    class DebugVisualizer {
        -habitat_sim.Simulator _sim
        -habitat_sim.Agent _agent
        -habitat_sim.Sensor _sensor
        -bool _equirect
        +__init__(sim: habitat_sim.Simulator, resolution: Tuple[int, int])
        +create_dbv_agent()
        +remove_dbv_agent()
        +set_pose(pos: mn.Vector3, rot: mn.Quaternion)
        +peek(mode: str) DebugObservation
        +get_observation(pos: mn.Vector3, rot: mn.Quaternion) DebugObservation
        +equirect: bool
        +agent: habitat_sim.Agent
        +sensor: habitat_sim.Sensor
    }
    class DebugObservation {
        -np.ndarray obs_data
        -PIL.Image.Image image
        +__init__(obs_data: np.ndarray)
        +create_image()
        +get_image() PIL.Image.Image
        +show()
        +show_point(p_2d: np.ndarray)
        +save(output_path: str, prefix: str) str
    }
    DebugVisualizer --> DebugObservation : creates
    DebugVisualizer ..> habitat_sim.Simulator : uses
    DebugVisualizer ..> habitat_sim.Agent : manages
    DebugVisualizer ..> habitat_sim.Sensor : manages
```
Sources: [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:42-171]()

## Debug Line Rendering

Habitat-Sim provides a `DebugLineRender` utility for drawing lines, circles, and bounding boxes directly into the simulation view. The `DebugVisualizer` module includes helper functions to leverage this for common debugging tasks.

### Drawing Bounding Boxes

The `dblr_draw_bb` function [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:200-201]() draws the bounding box of a `ManagedRigidObject` or `ManagedArticulatedObject` using the `DebugLineRender` utility. This is particularly useful for visualizing object extents and collision geometries.

```python
import magnum as mn
import habitat_sim
from habitat.sims.habitat_simulator.debug_visualizer import dblr_draw_bb

# Assume 'sim' is an initialized habitat_sim.Simulator instance
# Assume 'obj' is a ManagedRigidObject or ManagedArticulatedObject

# Get the DebugLineRender instance from the simulator
debug_line_render = sim.get_debug_line_render()

# Draw the bounding box of the object in magenta
dblr_draw_bb(obj, debug_line_render, mn.Color4.magenta()) # [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:200-201]()

# After drawing, you need to render a frame to see the lines
# obs = sim.get_sensor_observations()
```
Sources: [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:200-201]()

### Drawing Object Highlights

The `draw_object_highlight` function [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:173-178]() draws a circle around an object, oriented towards a specified camera. This is useful for visually emphasizing a particular object in the scene.

```python
import magnum as mn
import habitat_sim
from habitat.sims.habitat_simulator.debug_visualizer import draw_object_highlight

# Assume 'sim' is an initialized habitat_sim.Simulator instance
# Assume 'obj' is a ManagedRigidObject or ManagedArticulatedObject
# Assume 'camera_transform' is the mn.Matrix4 transform of the camera

debug_line_render = sim.get_debug_line_render()
draw_object_highlight(obj, debug_line_render, camera_transform, mn.Color4.blue()) # [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:173-178]()
```
Sources: [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:173-178]()

### Receptacle Debug Drawing

The `Receptacle` class [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:30-31]() provides an abstract `debug_draw` method [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:133-134]() that concrete `Receptacle` implementations must implement to visualize their sampling regions. For example, `OnTopOfReceptacle` uses `dblr_draw_bb` to visualize its bounding box [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:133-134](). This is used by the `RearrangeEpisodeGenerator` for debugging object placement [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:94-96]().

```python
import habitat_sim
from habitat.datasets.rearrange.samplers.receptacle import OnTopOfReceptacle
import magnum as mn

# Assume 'sim' is an initialized habitat_sim.Simulator instance
# Create an OnTopOfReceptacle instance (example)
receptacle = OnTopOfReceptacle(
    name="test_receptacle",
    parent_object_handle="some_object_handle",
    parent_link=0,
    up=mn.Vector3.y_axis(1.0)
)

# Draw the receptacle
receptacle.debug_draw(sim, mn.Color4.green()) # [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:133-134]()
```
Sources: [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:30-31](), [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:133-134](), [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:94-96]()

## Top-Down Maps and Visualization Utilities

The `habitat.utils.visualizations.maps` module provides functionalities for generating top-down maps of the environment, which are invaluable for navigation tasks and understanding agent trajectories.

### Key Functions

*   `get_topdown_map_pointcloud`: Generates a top-down map from a point cloud.
*   `get_topdown_map`: Generates a top-down map of the environment, optionally including agent and object positions.
*   `draw_agent`: Draws the agent's position and orientation on a top-down map.
*   `draw_path`: Draws a path on a top-down map.

### Example Usage (Conceptual)

```python
import habitat
from habitat.utils.visualizations import maps
import numpy as np

# Assume 'env' is an initialized habitat.Env instance
# config = habitat.get_config("benchmark/nav/pointnav/pointnav_habitat_test.yaml")
# env = habitat.Env(config=config)
# env.reset()

# Get a top-down map
top_down_map = maps.get_topdown_map(
    env.sim,
    map_resolution=(500, 500),
    num_samples=2000,
    map_padding=10,
    map_default_id=1,
    map_color_palette=maps.COCO_CATEGORIES + [0, 0, 0],
)

# Draw the agent's current position on the map
agent_pos = env.sim.get_agent_state().position
agent_rot = env.sim.get_agent_state().rotation
top_down_map = maps.draw_agent(
    top_down_map,
    agent_pos,
    agent_rot,
    agent_radius_px=10,
    agent_color=(0, 255, 0),
)

# Display or save the map
# Image.fromarray(top_down_map).show()
```
Sources: [habitat-lab/habitat/utils/visualizations/maps.py]()

## Image Stitching

The `stitch_image_matrix` function [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:48-49]() in `DebugVisualizer` allows combining multiple PIL images into a single matrix image. This is useful for displaying several debug observations side-by-side.

```python
from PIL import Image
import numpy as np
from habitat.sims.habitat_simulator.debug_visualizer import stitch_image_matrix

# Create some dummy images
img1 = Image.fromarray(np.zeros((100, 100, 3), dtype=np.uint8))
img2 = Image.fromarray(np.ones((100, 100, 3), dtype=np.uint8) * 255)
img3 = Image.fromarray(np.zeros((100, 100, 3), dtype=np.uint8) + [255, 0, 0])

images = [img1, img2, img3]

# Stitch them into a 2-column matrix
stitched_image_wrapper = stitch_image_matrix(images, num_col=2) # [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:48-49]()
stitched_image_wrapper.show()
```
Sources: [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:48-49](), [test/test_debug_visualizer.py:86-115]()

## Other Visualization Utilities

The `habitat.utils.visualizations.utils` module provides additional general-purpose image manipulation and video generation utilities.

*   `paste_overlapping_image`: Composites a foreground image onto a background image, handling edge boundaries and optional alpha blending [habitat-lab/habitat/utils/visualizations/utils.py:21-26]().
*   `images_to_video`: Converts a list of images (NumPy arrays) into a video file using `imageio` [habitat-lab/habitat/utils/visualizations/utils.py:99-107]().
*   `draw_collision`: Adds a translucent red border to an image to indicate a collision event [habitat-lab/habitat/utils/visualizations/utils.py:149-152]().
*   `tile_images`: Tiles multiple images of non-equal size into a single image, arranging them in columns [habitat-lab/habitat/utils/visualizations/utils.py:166-171]().

```python
import numpy as np
from habitat.utils.visualizations.utils import images_to_video, draw_collision

# Example: Create a dummy video
dummy_images = [np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8) for _ in range(10)]
images_to_video(dummy_images, "output_videos", "my_dummy_video.mp4", fps=5) # [habitat-lab/habitat/utils/visualizations/utils.py:99-107]()

# Example: Draw collision effect
collision_view = np.zeros((200, 300, 3), dtype=np.uint8) + [0, 0, 255] # Blue image
collision_view_with_effect = draw_collision(collision_view) # [habitat-lab/habitat/utils/visualizations/utils.py:149-152]()
# Image.fromarray(collision_view_with_effect).show()
```
Sources: [habitat-lab/habitat/utils/visualizations/utils.py:21-189]()

---

# Page: Tasks

# Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-baselines/habitat_baselines/rl/hrl/skills/nn_skill.py](habitat-baselines/habitat_baselines/rl/hrl/skills/nn_skill.py)
- [habitat-baselines/habitat_baselines/rl/hrl/skills/skill.py](habitat-baselines/habitat_baselines/rl/hrl/skills/skill.py)
- [habitat-lab/habitat/config/benchmark/rearrange/skills/pick_spot.yaml](habitat-lab/habitat/config/benchmark/rearrange/skills/pick_spot.yaml)
- [habitat-lab/habitat/core/embodied_task.py](habitat-lab/habitat/core/embodied_task.py)
- [habitat-lab/habitat/tasks/rearrange/actions/articulated_agent_action.py](habitat-lab/habitat/tasks/rearrange/actions/articulated_agent_action.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py](habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py](habitat-lab/habitat/tasks/rearrange/rearrange_task.py)
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py](habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py)
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py](habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py)
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py](habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py)
- [habitat-lab/habitat/tasks/rearrange/utils.py](habitat-lab/habitat/tasks/rearrange/utils.py)

</details>



This document provides an overview of the task system in Habitat-Lab, which defines the goals and evaluation metrics for embodied AI agents. Tasks establish what agents need to accomplish within simulated environments and how their performance is measured. For information about creating episodes for tasks, see [Simulation](#3). For information about implementing agents to solve tasks, see [Human-in-the-Loop (HITL) System](#6).

## Task Architecture

In Habitat-Lab, tasks define the goals, success criteria, measurements, and rewards for agent interactions within environments. The task system follows a hierarchical structure where specialized tasks inherit from base classes.

```mermaid
classDiagram
    class "Task" {
        +reset()
        +step()
        +get_observations()
        +get_metrics()
    }
    
    class "NavigationTask" {
        +measurements
        +sensors
        +reset()
        +step()
        +get_action()
    }
    
    class "RearrangeTask" {
        +desired_resting
        +is_gripper_closed
        +reset()
        +step()
        +_check_episode_is_active()
    }
    
    class "RearrangePickTaskV1" {
        +targ_idx
        +reset()
        +step()
    }
    
    class "DynNavRLEnv" {
        +nav_goal_pos
        +reset()
        +step()
    }
    
    Task <|-- NavigationTask
    NavigationTask <|-- RearrangeTask
    RearrangeTask <|-- RearrangePickTaskV1
    RearrangeTask <|-- DynNavRLEnv
```

The task architecture consists of the following primary components:

1.  **Base Task** - Defines the fundamental interface for all tasks, represented by `habitat.core.embodied_task.Task` [habitat-lab/habitat/core/embodied_task.py:210-212]().
2.  **NavigationTask** - Extends the base task with navigation-specific functionality, defined in `habitat.tasks.nav.nav.NavigationTask`.
3.  **RearrangeTask** - Builds on `NavigationTask` to add object manipulation capabilities, defined in `habitat.tasks.rearrange.rearrange_task.RearrangeTask` [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-34]().
4.  **Specialized Tasks** - Task implementations for specific scenarios, such as `RearrangePickTaskV1` [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py:21-22]() and `DynNavRLEnv` [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py:33-34]().

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-390]()
- [habitat-lab/habitat/core/embodied_task.py:210-212]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py:21-22]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py:33-34]()

## Task Lifecycle

Tasks follow a specific lifecycle for initialization, execution, and completion:

```mermaid
flowchart TD
    A["Task Initialization"] --> B["Episode Selection"]
    B --> C["Environment Reset"]
    C --> D["Agent Placement"]
    D --> E["Task Reset (e.g., RearrangeTask.reset)"]
    E --> F["Step Loop"]
    F --> G{{"Is Episode\nActive?"}}
    G -- "Yes" --> H["Process Action (e.g., RearrangeTask.step)"]
    H --> I["Update Measurements"]
    I --> J["Return Observations"]
    J --> F
    G -- "No" --> K["Episode Complete"]
    K --> L{{"New Episode?"}}
    L -- "Yes" --> B
    L -- "No" --> M["Task Complete"]
```

When a task is executed:

1.  The task is initialized with its configuration.
2.  An episode is selected from the dataset.
3.  The environment is reset for the new episode.
4.  The agent is placed in its starting position. For `RearrangeTask`, this involves calling `_set_articulated_agent_start` [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:182-183]().
5.  Task-specific reset operations are performed, such as `RearrangeTask.reset` [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:234-294]().
6.  The agent performs steps until the episode is complete.
7.  Each step updates measurements and returns observations.
8.  When the episode completes, either a new episode begins or the task concludes.

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:234-294]()
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:182-183]()

## Task Components

Tasks are composed of several key components that define their behavior and evaluation criteria:

```mermaid
graph TD
    subgraph "Task Framework"
        Task["Task (habitat.core.embodied_task.Task)"] --- Actions["Actions"]
        Task --- Sensors["Sensors"]
        Task --- Measurements["Measurements"]
        Task --- Episodes["Episodes"]
        
        Actions --> ActionSpace["ActionSpace (habitat.core.spaces.ActionSpace)"]
        Actions --> ArticulatedAgentAction["ArticulatedAgentAction (habitat.tasks.rearrange.actions.articulated_agent_action.ArticulatedAgentAction)"]
        
        Sensors --> SensorSuite["SensorSuite (habitat.core.simulator.SensorSuite)"]
        Sensors --> Observations["Observations (habitat.core.simulator.Observations)"]
        Sensors --> TargetCurrentSensor["TargetCurrentSensor (habitat.tasks.rearrange.rearrange_sensors.TargetCurrentSensor)"]
        
        Measurements --> Metrics["Metrics (habitat.core.embodied_task.Metrics)"]
        Measurements --> RearrangePickReward["RearrangePickReward (habitat.tasks.rearrange.sub_tasks.pick_sensors.RearrangePickReward)"]
        
        Episodes --> Dataset["Dataset (habitat.core.dataset.Dataset)"]
        Episodes --> RearrangeEpisode["RearrangeEpisode (habitat.datasets.rearrange.rearrange_dataset.RearrangeEpisode)"]
    end
```

### Actions

Actions define the operations an agent can perform in the environment. Different tasks support different action types. `ArticulatedAgentAction` [habitat-lab/habitat/tasks/rearrange/actions/articulated_agent_action.py:9-10]() is a base class for actions that apply to articulated agents, handling multi-agent scenarios.

| Task Type | Example Actions | Description |
|-----------|-----------------|-------------|
| Navigation | MoveForward, TurnLeft, TurnRight | Basic movement actions for navigating environments |
| Rearrangement | `ArmAction`, `BaseVelocityAction` | Actions for controlling articulated agents and their manipulators |
| Humanoid | `HumanoidJointAction`, `HumanoidPickAction` | Actions for controlling humanoid agents |

Sources:
- [habitat-lab/habitat/tasks/rearrange/actions/articulated_agent_action.py:9-10]()
- [habitat-lab/habitat/core/embodied_task.py:60-61]()

### Sensors

Sensors provide observations to agents, allowing them to perceive the environment. `TargetCurrentSensor` [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:52-53]() is an example of a task-specific sensor for rearrangement tasks.

| Sensor Type | Examples | Description |
|-------------|----------|-------------|
| Visual | RGB, Depth, Semantic | Camera-based sensors providing visual observations |
| Position | GPS, Compass | Sensors providing positional information |
| Task-specific | `TargetCurrentSensor`, `JointSensor` | Sensors specific to certain tasks, like `TargetCurrentSensor` [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:52-53]() which provides the ground truth object position relative to the robot end-effector. |

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:52-53]()
- [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:206-207]()

### Measurements

Measurements evaluate agent performance during task execution. `RearrangePickReward` [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:49-50]() is a specific reward measure for the pick task.

| Measurement | Description |
|-------------|-------------|
| Success | Binary indicator of task completion |
| SPL | Success weighted by Path Length - efficiency metric |
| Distance to Goal | Distance between agent and goal position |
| Force/Collision | Metrics for physical interactions, e.g., `CollisionDetails` [habitat-lab/habitat/tasks/rearrange/utils.py:61-62]() |
| Task-Specific | Measurements designed for specific tasks, e.g., `RearrangePickReward` [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:49-50]() |

Sources:
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:49-50]()
- [habitat-lab/habitat/tasks/rearrange/utils.py:61-62]()
- [habitat-lab/habitat/core/embodied_task.py:99-100]()

## Task Types

Habitat-Lab includes several built-in task types for different embodied AI challenges:

### Navigation Tasks

Navigation tasks involve moving an agent to a specified goal location. For details, see [Navigation Tasks](#4.1).

```mermaid
graph TD
    subgraph "Navigation Tasks"
        PointNav["PointNav\nNavigate to coordinates"]
        ObjectNav["ObjectNav\nFind specific object category"]
        ImageNav["ImageNav\nNavigate to image goal"]
        VLN["Vision-Language Navigation\nFollow natural language instructions"]
    end
    
    subgraph "Task Evaluation"
        Success["Success\nReached goal?"]
        SPL["SPL\nPath efficiency"]
        SoftSPL["SoftSPL\nPartial credit for proximity"]
        Distance["Distance to Goal"]
    end
    
    PointNav --> Success
    PointNav --> SPL
    PointNav --> Distance
    
    ObjectNav --> Success
    ObjectNav --> SPL
    ObjectNav --> SoftSPL
```

Navigation tasks typically use:
-   **Actions**: MoveForward, TurnLeft, TurnRight, Stop
-   **Sensors**: RGB, Depth, GPS, Compass
-   **Measurements**: Success, SPL, Distance to Goal

A navigation task is considered successful when the agent calls the Stop action within a threshold distance of the goal.

Sources:
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py:33-34]()

### Rearrangement Tasks

Rearrangement tasks involve manipulating objects to achieve specific configurations. The `RearrangeTask` [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-34]() class provides the base for these tasks, with specific implementations like `RearrangePickTaskV1` [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py:21-22]() for picking objects. For details, see [Rearrangement Tasks](#4.2).

```mermaid
graph TD
    subgraph "Rearrangement Tasks"
        Pick["RearrangePickTaskV1\nGrasp specific object"]
        Place["Place\nPosition object at goal"]
        ArtObj["Articulated Object\nOpen/close containers"]
        NavPick["DynNavRLEnv+Pick\nNavigate to and pick object"]
        Composite["Composite\nCombination of subtasks"]
    end
    
    subgraph "Task Evaluation"
        DidPickObjectMeasure["DidPickObjectMeasure\nObject grasped correctly?"]
        PlaceSuccess["Place Success\nObject at goal position?"]
        EndEffectorToObjectDistance["EndEffectorToObjectDistance\nTo object/goal"]
        ArtObjSuccess["Articulated Object Success\nDesired state achieved?"]
    end
    
    Pick --> DidPickObjectMeasure
    Pick --> EndEffectorToObjectDistance
    
    Place --> PlaceSuccess
    Place --> EndEffectorToObjectDistance
    
    ArtObj --> ArtObjSuccess
    
    NavPick --> DidPickObjectMeasure
    NavPick --> EndEffectorToObjectDistance
```

Rearrangement tasks typically use:
-   **Actions**: `ArmAction`, `BaseVelocityAction`, `GripAction`
-   **Sensors**: RGB, Depth, `JointSensor` [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:206-207](), `EEPositionSensor`
-   **Measurements**: Object to Goal Distance, `EndEffectorToObjectDistance` [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:15-16](), `DidPickObjectMeasure` [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:28-29]()

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-134]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:28-29]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:15-16]()
- [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:206-207]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py:21-22]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py:33-34]()

### PDDL Multi-Task System

The PDDL (Planning Domain Definition Language) multi-task system allows for defining complex, compositional rearrangement tasks. It uses PDDL domains, predicates, actions, and logical expressions to specify task goals and transitions between sub-tasks. This system is often used in conjunction with hierarchical reinforcement learning (HRL) policies, where high-level policies select PDDL actions and low-level skills execute them. For details, see [PDDL Multi-Task System](#4.3).

Sources:
- [habitat-baselines/habitat_baselines/rl/hrl/skills/skill.py:119-154]()

### Social Navigation and Multi-Agent Tasks

Habitat-Lab supports tasks involving multiple agents and social interactions, such as the social navigation task. This includes multi-agent sensors and benchmarks like Spot-Human configurations. For details, see [Social Navigation and Multi-Agent Tasks](#4.4).

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:130-133]()
- [habitat-lab/habitat/tasks/rearrange/actions/articulated_agent_action.py:19-33]()

### Custom Task Creation

Habitat-Lab is designed to be extensible, allowing users to define and register their own custom tasks, actions, sensors, and measures. This enables researchers to tailor tasks to specific research questions or create novel embodied AI challenges. For details, see [Custom Task Creation](#4.5).

Sources:
- [habitat-lab/habitat/core/registry.py:23-24]() (General registry mechanism)
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-34]() (Example of task registration)
- [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:52-53]() (Example of sensor registration)
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:28-29]() (Example of measure registration)

## Task Registration and Configuration

Tasks are registered using the registry pattern and configured through YAML files:

```mermaid
graph TD
    subgraph "Task Registration and Configuration"
        TaskYAML["YAML Configuration (e.g., pick_spot.yaml)"]
        TaskConfig["TaskConfig Object (OmegaConf)"]
        Registry["Task Registry (@registry.register_task)"]
        TaskClass["Task Class Implementation (e.g., RearrangeTask)"]
        
        TaskYAML --> TaskConfig
        TaskConfig --> Registry
        Registry --> TaskClass
    end
```

1.  **Task Registration**: Tasks are registered with the `@registry.register_task` decorator, as seen with `RearrangeTask` [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-34]().
2.  **Configuration**: Tasks are configured through structured configs and YAML files, such as `pick_spot.yaml` [habitat-lab/habitat/config/benchmark/rearrange/skills/pick_spot.yaml:1-84](). The `OmegaConf` library is used for managing these configurations.
3.  **Instantiation**: Task instances are created through the registry using their config.

Example of a task registration:

```python
@registry.register_task(name="RearrangeEmptyTask-v0")
class RearrangeTask(NavigationTask):
    # Task implementation
```

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-34]()
- [habitat-lab/habitat/config/benchmark/rearrange/skills/pick_spot.yaml:1-84]()
- [habitat-lab/habitat/core/embodied_task.py:16-17]()

## Working with the Task System

### Task Execution Process

The task execution process involves:

1.  **Initialization**: Creating a task instance with configuration.
2.  **Episode Selection**: Choosing an episode from the dataset.
3.  **Reset**: Preparing the environment for the episode, calling `env.reset()` which in turn calls `task.reset()` [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:107-108]().
4.  **Step Loop**: Processing agent actions and returning observations, via `env.step()` which calls `task.step()` [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py:103-105]().
5.  **Evaluation**: Measuring agent performance on the task using `env.get_metrics()`.

Example task execution flow:

```python
# Initialize environment with task
env = habitat.Env(config=config)

# Reset for a new episode
observations = env.reset()

# Step loop
while not env.episode_over:
    action = agent.act(observations)
    observations = env.step(action)
    metrics = env.get_metrics()
```

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:107-108]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py:103-105]()

### Creating Custom Tasks

To create a custom task:

1.  Define a new task class inheriting from an appropriate base task, such as `RearrangeTask` [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-34]().
2.  Implement required methods (`reset`, `step`, etc.).
3.  Define task-specific measurements (e.g., `Measure` [habitat-lab/habitat/core/embodied_task.py:98-100]()) and sensors (e.g., `Sensor` [habitat-lab/habitat/core/simulator.py:100-102]()).
4.  Register the task with the registry using `@registry.register_task`.
5.  Create configuration files for the task.

Custom tasks should follow the existing patterns in the codebase to maintain consistency and compatibility with the broader Habitat ecosystem.

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-85]()
- [habitat-lab/habitat/core/embodied_task.py:98-100]()
- [habitat-lab/habitat/core/simulator.py:100-102]()

## Integration with Simulator

Tasks integrate closely with the simulator to create complete environments:

```mermaid
graph TD
    subgraph "Task-Simulator Integration"
        Task["Task (habitat.core.embodied_task.Task)"]
        Simulator["Simulator (habitat.core.simulator.Simulator)"]
        RearrangeSim["RearrangeSim (habitat.tasks.rearrange.rearrange_sim.RearrangeSim)"]
        
        Task --> Simulator
        RearrangeSim -.-> Simulator
        
        Task -- "1. Reset (task.reset)" --> Simulator
        Simulator -- "2. Initial Observations" --> Task
        Task -- "3. Process Action (task.step)" --> Simulator
        Simulator -- "4. Updated State" --> Task
        Task -- "5. Evaluate Metrics" --> Measurements
    end
```

The task system works with simulators by:
1.  Defining what should happen in the environment.
2.  Processing agent actions.
3.  Computing relevant metrics.
4.  Determining episode termination conditions.

The simulator handles:
1.  Physics simulation.
2.  Rendering observations.
3.  Applying actions to the simulated environment.

`RearrangeSim` [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:18-19]() is a specialized simulator for rearrangement tasks, providing additional functionalities like collision detection (`rearrange_collision` [habitat-lab/habitat/tasks/rearrange/utils.py:121-129]()).

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:18-19]()
- [habitat-lab/habitat/tasks/rearrange/utils.py:121-129]()
- [habitat-lab/habitat/core/simulator.py:100-102]()

## Summary

Tasks are a central component in Habitat-Lab that define what agents need to accomplish and how their performance is measured. The task system provides a flexible framework for creating a wide range of embodied AI challenges, from simple navigation to complex object manipulation.

By understanding the task architecture, components, and lifecycle, researchers can effectively use existing tasks and create new ones to advance embodied AI research.

---

# Page: Navigation Tasks

# Navigation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DATASETS.md](DATASETS.md)
- [DETAILS.md](DETAILS.md)
- [examples/shortest_path_follower_example.py](examples/shortest_path_follower_example.py)
- [examples/vln_benchmark.py](examples/vln_benchmark.py)
- [examples/vln_reference_path_follower_example.py](examples/vln_reference_path_follower_example.py)
- [habitat-lab/habitat/config/benchmark/nav/eqa_mp3d.yaml](habitat-lab/habitat/config/benchmark/nav/eqa_mp3d.yaml)
- [habitat-lab/habitat/config/benchmark/nav/eqa_rgbonly_mp3d.yaml](habitat-lab/habitat/config/benchmark/nav/eqa_rgbonly_mp3d.yaml)
- [habitat-lab/habitat/config/benchmark/nav/imagenav/imagenav_base.yaml](habitat-lab/habitat/config/benchmark/nav/imagenav/imagenav_base.yaml)
- [habitat-lab/habitat/config/benchmark/nav/imagenav/imagenav_gibson.yaml](habitat-lab/habitat/config/benchmark/nav/imagenav/imagenav_gibson.yaml)
- [habitat-lab/habitat/config/benchmark/nav/imagenav/imagenav_mp3d.yaml](habitat-lab/habitat/config/benchmark/nav/imagenav/imagenav_mp3d.yaml)
- [habitat-lab/habitat/config/benchmark/nav/imagenav/imagenav_test.yaml](habitat-lab/habitat/config/benchmark/nav/imagenav/imagenav_test.yaml)
- [habitat-lab/habitat/config/benchmark/nav/instance_imagenav/instance_imagenav_hm3d_v1.yaml](habitat-lab/habitat/config/benchmark/nav/instance_imagenav/instance_imagenav_hm3d_v1.yaml)
- [habitat-lab/habitat/config/benchmark/nav/instance_imagenav/instance_imagenav_hm3d_v2.yaml](habitat-lab/habitat/config/benchmark/nav/instance_imagenav/instance_imagenav_hm3d_v2.yaml)
- [habitat-lab/habitat/config/benchmark/nav/pointnav/pointnav_base.yaml](habitat-lab/habitat/config/benchmark/nav/pointnav/pointnav_base.yaml)
- [habitat-lab/habitat/config/benchmark/nav/pointnav/pointnav_gibson.yaml](habitat-lab/habitat/config/benchmark/nav/pointnav/pointnav_gibson.yaml)
- [habitat-lab/habitat/config/benchmark/nav/pointnav/pointnav_habitat_test.yaml](habitat-lab/habitat/config/benchmark/nav/pointnav/pointnav_habitat_test.yaml)
- [habitat-lab/habitat/config/benchmark/nav/pointnav/pointnav_hm3d.yaml](habitat-lab/habitat/config/benchmark/nav/pointnav/pointnav_hm3d.yaml)
- [habitat-lab/habitat/config/habitat/dataset/instance_imagenav/hm3d_v1.yaml](habitat-lab/habitat/config/habitat/dataset/instance_imagenav/hm3d_v1.yaml)
- [habitat-lab/habitat/config/habitat/dataset/instance_imagenav/hm3d_v2.yaml](habitat-lab/habitat/config/habitat/dataset/instance_imagenav/hm3d_v2.yaml)
- [test/test_baseline_agents.py](test/test_baseline_agents.py)
- [test/test_mp3d_eqa.py](test/test_mp3d_eqa.py)
- [test/test_object_nav_task.py](test/test_object_nav_task.py)
- [test/test_pointnav_dataset.py](test/test_pointnav_dataset.py)
- [test/test_r2r_vln.py](test/test_r2r_vln.py)
- [test/test_sensors.py](test/test_sensors.py)

</details>



This document provides a comprehensive overview of the navigation tasks framework in Habitat-Lab. Navigation tasks involve agents navigating through environments to reach specific goals using various sensors and actions. For information about rearrangement tasks, see [Rearrangement Tasks](#4.2).

## Navigation Task Overview

Navigation tasks in Habitat-Lab form a core component of embodied AI research, providing standardized environments and metrics for training and evaluating agents that move through 3D environments to accomplish goals.

```mermaid
graph TD
    subgraph "Navigation Task Framework"
        NavTask["NavigationTask<br>Base task class"]
        Episodes["NavigationEpisode<br>Task instance configuration"]
        Goals["NavigationGoal<br>Target locations"]
        PathFollower["ShortestPathFollower<br>Path planning utility"]
    end

    subgraph "Task Types"
        PointNav["PointNav<br>Navigate to coordinates"]
        VLN["VLN<br>Follow language instructions"]
        EQA["EQA<br>Embodied Question Answering"]
        ImageNav["ImageNav/InstanceImageNav<br>Navigate to image location"]
    end

    subgraph "Observations & Actions"
        Sensors["Sensors<br>Environment observations"]
        Actions["Navigation Actions<br>Agent movements"]
        Metrics["Metrics<br>Task evaluation"]
    end

    NavTask --> PointNav
    NavTask --> VLN
    NavTask --> EQA
    NavTask --> ImageNav
    
    NavTask --> Episodes
    NavTask --> Goals
    NavTask --> Sensors
    NavTask --> Actions
    NavTask --> Metrics
    
    PathFollower --> Goals
```

Sources:
- test/test_sensors.py
- test/test_pointnav_dataset.py
- test/test_r2r_vln.py
- examples/shortest_path_follower_example.py

## Navigation Task Types

Habitat-Lab supports multiple navigation task types, each with specific goals and evaluation criteria:

### PointNav (Point Navigation)

The agent must navigate to a target location specified by coordinates. The agent typically has access to a GPS+Compass sensor that provides the relative position and heading to the goal.

```mermaid
graph LR
    subgraph "PointNav Task Flow"
        Start["Start Position"] --> GPS["GPSSensorConfig<br>Relative Position"]
        GPS --> Agent["Navigation Agent"]
        Compass["CompassSensorConfig<br>Relative Heading"] --> Agent
        RGB["HabitatSimRGBSensorConfig<br>Visual Input"] --> Agent
        Depth["HabitatSimDepthSensorConfig<br>Distance Input"] --> Agent
        Agent --> Action["MoveForwardAction/TurnAction"]
        Action --> NewPos["New Position"]
        NewPos --> |"Update Sensors"| GPS
        NewPos --> Check["Is Goal Reached?"]
        Check --> |"No"| Agent
        Check --> |"Yes"| Success["Episode Complete"]
    end
```

Sources:
- test/test_pointnav_dataset.py
- test/test_sensors.py:19-20, 28, 30, 35-37

### ObjectNav (Object Navigation)

The agent must navigate to an instance of a specified object category. The task involves identifying the target object and planning a path to reach it.

```mermaid
graph TD
    subgraph "ObjectNav Task Flow"
        StartPos["Start Position"] --> Agent["Navigation Agent"]
        ObjectGoal["ObjectGoalSensorConfig<br>Target Object Category"] --> Agent
        RGB["HabitatSimRGBSensorConfig<br>Visual Input"] --> Agent
        Semantic["HabitatSimSemanticSensorConfig<br>Semantic Segmentation"] --> Agent
        Agent --> Action["Move/Turn Action"]
        Action --> NewPos["New Position"]
        NewPos --> |"Update Sensors"| ObjectGoal
        NewPos --> Check["Is Target Object Visible and Close?"]
        Check --> |"No"| Agent
        Check --> |"Yes"| Success["Episode Complete"]
    end
```

Sources:
- test/test_object_nav_task.py:13-18, 141-155

### ImageNav / InstanceImageNav (Image Goal Navigation)

The agent must navigate to the location where a target image was captured, using only visual observations. `InstanceImageNav` extends this by requiring navigation to a specific instance of an object shown in the target image.

```mermaid
graph TD
    subgraph "ImageNav Task Flow"
        Start["Start Position"] --> ImageGoal["ImageGoalSensorConfig<br>Target Image"]
        ImageGoal --> Agent["Navigation Agent"]
        RGB["HabitatSimRGBSensorConfig<br>Visual Input"] --> Agent
        Agent --> Action["Move/Turn Action"]
        Action --> NewPos["New Position"]
        NewPos --> |"Update Sensors"| ImageGoal
        NewPos --> Check["Is Current View Similar to Target Image?"]
        Check --> |"No"| Agent
        Check --> |"Yes"| Success["Episode Complete"]
    end
```

Sources:
- test/test_sensors.py:29
- habitat-lab/habitat/config/benchmark/nav/instance_imagenav/instance_imagenav_hm3d_v2.yaml:1-35

### VLN (Vision-Language Navigation)

The agent follows natural language instructions to navigate to a destination. This involves understanding language instructions and mapping them to navigation actions.

```mermaid
graph TD
    subgraph "VLN Task Components"
        Instruction["VLNEpisode.instruction<br>Natural language directions"]
        Episode["VLNEpisode<br>Task configuration"]
        RefPath["VLNEpisode.reference_path<br>Ground truth route"]
        Sensors["Observation Sensors"]
        Success["Success Metrics<br>Path following accuracy"]
    end
    
    Episode --> Instruction
    Episode --> RefPath
    Episode --> Sensors
    Episode --> Success
```

Sources:
- test/test_r2r_vln.py:33, 134-136, 144-149
- examples/vln_reference_path_follower_example.py:39

### EQA (Embodied Question Answering)

The agent navigates to gather information needed to answer a natural language question about the environment.

```mermaid
graph TD
    subgraph "EQA Task Flow"
        Start["Start Position"] --> Question["EQAEpisode.question<br>Natural Language Question"]
        Question --> Agent["Navigation Agent"]
        RGB["HabitatSimRGBSensorConfig<br>Visual Input"] --> Agent
        Agent --> Action["Move/Turn Action"]
        Action --> NewPos["New Position"]
        NewPos --> |"Update Sensors"| Question
        NewPos --> Answer["AnswerAction<br>Provide Answer"]
        Answer --> Success["Episode Complete"]
    end
```

Sources:
- test/test_mp3d_eqa.py:18

## Navigation Episodes and Goals

### NavigationEpisode

The `NavigationEpisode` class represents a single instance of a navigation task with the following components:

- `episode_id`: Unique identifier for the episode
- `scene_id`: Identifier for the 3D scene
- `start_position`: Agent's initial position coordinates
- `start_rotation`: Agent's initial rotation quaternion
- `goals`: List of `NavigationGoal` objects defining task targets
- `shortest_paths`: Optional pre-computed shortest paths to goals

```mermaid
graph TD
    subgraph "Navigation Episode Structure"
        Episode["NavigationEpisode"]
        Scene["scene_id<br>Environment reference"]
        StartPos["start_position<br>[x,y,z] coordinates"]
        StartRot["start_rotation<br>Quaternion"]
        Goals["goals<br>List of NavigationGoal"]
        ShortestPaths["shortest_paths<br>List of ShortestPath"]
    end
    
    Episode --> Scene
    Episode --> StartPos
    Episode --> StartRot
    Episode --> Goals
    Episode --> ShortestPaths
```

Sources:
- test/test_sensors.py:35-39
- test/test_pointnav_dataset.py:163-190

### NavigationGoal

The `NavigationGoal` class defines a target location for navigation:

- `position`: 3D coordinates of the goal location
- `radius`: Distance threshold for considering the goal reached

Sources:
- test/test_sensors.py:38-39
- examples/shortest_path_follower_example.py:52

## Sensors and Observations

Navigation tasks use various sensors to provide observations to the agent. These are configured using structured configs.

| Sensor Type | Description | Configuration Class |
|-------------|-------------|---------------------|
| RGB Sensor | Visual observations as RGB images | `HabitatSimRGBSensorConfig` [test/test_sensors.py:26]() |
| Depth Sensor | Depth map observations | `HabitatSimDepthSensorConfig` [test/test_sensors.py:18]() |
| Semantic Sensor | Semantic segmentation | `HabitatSimSemanticSensorConfig` [test/test_sensors.py:27]() |
| GPS Sensor | Relative position to goal | `GPSSensorConfig` [test/test_sensors.py:19]() |
| Compass Sensor | Relative heading to goal | `CompassSensorConfig` [test/test_sensors.py:18]() |
| Proximity Sensor | Distance to obstacles | `ProximitySensorConfig` [test/test_sensors.py:32]() |
| PointGoal Sensor | Vector to goal in agent's reference frame | `PointGoalSensorConfig` [test/test_sensors.py:29]() |
| ImageGoal Sensor | Target image to navigate towards | `ImageGoalSensorConfig` [test/test_sensors.py:29]() |
| Heading Sensor | Agent's current heading | `HeadingSensorConfig` [test/test_sensors.py:28]() |

Sensor configurations define parameters like resolution, noise models, and position on the agent.

Sources:
- test/test_sensors.py:17-33

## Navigation Actions

The following actions are available for navigation tasks:

| Action | Description |
|--------|-------------|
| `MoveForwardAction` | Move agent forward by a fixed step size |
| `TurnLeftAction` | Rotate agent left by a fixed angle |
| `TurnRightAction` | Rotate agent right by a fixed angle |
| `StopAction` | End the current episode |
| `AnswerAction` | Provide an answer for EQA tasks |

Custom action spaces can be defined for specific tasks.

Sources:
- test/test_sensors.py:35-37
- test/test_mp3d_eqa.py:18-19
- examples/vln_reference_path_follower_example.py:98

## ShortestPathFollower Utility

The `ShortestPathFollower` is a utility class that helps agents navigate along the shortest path to a goal. It uses the simulator's pathfinding capabilities.

```python
follower = ShortestPathFollower(
    env.habitat_env.sim,               # Simulator instance 
    goal_radius=0.5,       # Success threshold distance
    return_one_hot=False     # Whether to return one-hot action encoding
)

# Get next action to reach goal
best_action = follower.get_next_action(env.habitat_env.current_episode.goals[0].position)
```

The `ShortestPathFollower` can operate in different modes, such as `"geodesic_path"` for following a pre-defined reference path or a greedy approach.

Sources:
- examples/shortest_path_follower_example.py:54-56
- examples/shortest_path_follower_example.py:70-74
- test/test_r2r_vln.py:128-130
- examples/vln_reference_path_follower_example.py:69-70

## Navigation Metrics

Habitat-Lab provides several metrics to evaluate navigation performance. These are typically configured in the task's YAML configuration under `habitat.task.measurements`.

| Metric | Description |
|--------|-------------|
| Success | Binary indicator of whether the agent reached the goal |
| SPL (Success weighted by Path Length) | Success normalized by path optimality |
| Distance to Goal | Final geodesic distance to the goal |
| SoftSPL | Continuous version of SPL based on distance to goal |
| Number of Steps | Total steps taken to complete the episode |
| Collisions | Count of collisions with obstacles |
| Top-Down Map | Generates a top-down map of the agent's trajectory and environment |

Sources:
- test/test_sensors.py:144-146
- examples/shortest_path_follower_example.py:46-47

## Creating Navigation Episodes

Navigation episodes can be created programmatically using episode generators, such as `pointnav_generator.generate_pointnav_episode`.

```python
generator = pointnav_generator.generate_pointnav_episode(
    sim=simulator,
    shortest_path_success_distance=success_distance,
    shortest_path_max_steps=max_steps,
    geodesic_to_euclid_min_ratio=0.1  # Ensures non-trivial paths
)

# Generate a single episode
episode = next(generator)

# Or generate multiple episodes
episodes = list(pointnav_generator.generate_pointnav_episode(
    sim=simulator,
    num_episodes=10,
    shortest_path_success_distance=success_distance,
    shortest_path_max_steps=max_steps
))
```

Sources:
- test/test_pointnav_dataset.py:19-20, 202-226

## Baseline Navigation Agents

Habitat-Lab provides several baseline navigation agents, primarily found in `habitat_baselines.agents`.

| Agent Type | Description |
|------------|-------------|
| `ForwardOnlyAgent` | Always moves forward |
| `RandomAgent` | Takes random actions |
| `RandomForwardAgent` | Randomly moves forward or turns |
| `GoalFollower` | Simple agent that turns towards goal and moves forward |
| `PPOAgent` | Reinforcement learning agent trained with PPO |

Sources:
- test/test_baseline_agents.py:16-19, 86-96

## Benchmarking Navigation Tasks

Navigation tasks can be benchmarked using the `habitat.Benchmark` class. This class evaluates an agent on a set of episodes and returns metrics like success rate, SPL, etc.

```python
config = habitat.get_config(config_path="benchmark/nav/pointnav/pointnav_habitat_test.yaml")
benchmark = habitat.Benchmark(config_paths="benchmark/nav/pointnav/pointnav_habitat_test.yaml")
# Assuming 'agent' is an instance of a navigation agent
metrics = benchmark.evaluate(agent, num_episodes=100)
```

For VLN tasks, a custom benchmark function `reference_path_benchmark` is provided in `examples/vln_benchmark.py` to handle the specific requirements of following a reference path.

Sources:
- test/test_baseline_agents.py:48-49, 70-71
- examples/vln_benchmark.py:17-25, 35-58

---

# Page: Rearrangement Tasks

# Rearrangement Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-baselines/habitat_baselines/config/habitat_baselines/rl/policy/hierarchical_policy/defined_skills/oracle_skills.yaml](habitat-baselines/habitat_baselines/config/habitat_baselines/rl/policy/hierarchical_policy/defined_skills/oracle_skills.yaml)
- [habitat-baselines/habitat_baselines/config/rearrange/rl_hierarchical_oracle_nav_human.yaml](habitat-baselines/habitat_baselines/config/rearrange/rl_hierarchical_oracle_nav_human.yaml)
- [habitat-baselines/habitat_baselines/rl/hrl/skills/__init__.py](habitat-baselines/habitat_baselines/rl/hrl/skills/__init__.py)
- [habitat-baselines/habitat_baselines/rl/hrl/skills/humanoid_pick.py](habitat-baselines/habitat_baselines/rl/hrl/skills/humanoid_pick.py)
- [habitat-baselines/habitat_baselines/rl/hrl/skills/ll_nav.py](habitat-baselines/habitat_baselines/rl/hrl/skills/ll_nav.py)
- [habitat-baselines/habitat_baselines/rl/hrl/skills/nn_skill.py](habitat-baselines/habitat_baselines/rl/hrl/skills/nn_skill.py)
- [habitat-baselines/habitat_baselines/rl/hrl/skills/skill.py](habitat-baselines/habitat_baselines/rl/hrl/skills/skill.py)
- [habitat-lab/habitat/config/benchmark/rearrange/skills/pick_spot.yaml](habitat-lab/habitat/config/benchmark/rearrange/skills/pick_spot.yaml)
- [habitat-lab/habitat/tasks/rearrange/__init__.py](habitat-lab/habitat/tasks/rearrange/__init__.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py](habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py](habitat-lab/habitat/tasks/rearrange/rearrange_task.py)
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_sensors.py](habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_sensors.py)
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py](habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py)
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py](habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py)
- [habitat-lab/habitat/tasks/rearrange/utils.py](habitat-lab/habitat/tasks/rearrange/utils.py)

</details>



Rearrangement Tasks in Habitat-Lab provide a framework for embodied AI agents to interact with objects in simulated environments. These tasks involve manipulating objects—picking them up, moving them, and placing them in target locations—using articulated agents like robots. This document explains the architecture, components, and usage of the rearrangement task system.

For information about navigation tasks, see [Navigation Tasks](#4.1).

## Overview

Rearrangement tasks simulate real-world object manipulation scenarios by providing:

1. Physics-based simulation of objects and articulated agents
2. Grasping and manipulation mechanics
3. Specialized sensors and observations for manipulation tasks
4. Success metrics for task evaluation
5. Multiple robot platforms including Fetch, Spot, Stretch, and humanoid agents

```mermaid
graph TD
    subgraph "Rearrangement Task System"
        RT["RearrangeTask"] --> RS["RearrangeSim"]
        RS --> AAM["ArticulatedAgentManager"]
        RS --> RGM["RearrangeGraspManager"]
        AAM --> RGM
        
        subgraph "Tasks"
            RT --> PT["Pick Task"]
            RT --> PLT["Place Task"]
            RT --> CT["Composite Tasks"]
        end
        
        subgraph "Actions"
            AA["ArmAction"]
            BVA["BaseVelAction"]
            RSA["RearrangeStopAction"]
            GAction["GripAction"]
        end
        
        subgraph "Sensors"
            TS["TargetStartSensor"]
            GS["GoalSensor"]
            JS["JointSensor"]
            HoldS["IsHoldingSensor"]
        end
    end
```

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py]()
- [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py]()
- [habitat-lab/habitat/tasks/rearrange/actions/actions.py]()
- [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py]()

## Architecture

The rearrangement task system extends the core Habitat simulation architecture with specialized components for object manipulation.

```mermaid
graph TD
    subgraph "Core Habitat Components"
        HabitatSim["HabitatSim<br>Base simulator"]
        NavTask["NavigationTask<br>Base task"]
        Sim["Simulator<br>Abstract interface"]
    end
    
    subgraph "Rearrangement Extension"
        RearrangeSim["RearrangeSim<br>Extends HabitatSim"]
        RearrangeTask["RearrangeTask<br>Extends NavigationTask"]
        ArticulatedAgentManager["ArticulatedAgentManager<br>Manages robots"]
        GraspManager["RearrangeGraspManager<br>Handles object grasping"]
        Actions["ArmAction, BaseVelAction, etc.<br>Robot controls"]
        Sensors["TargetStartSensor, GoalSensor, etc.<br>Task observations"]
    end
    
    Sim --> HabitatSim
    HabitatSim --> RearrangeSim
    NavTask --> RearrangeTask
    
    RearrangeSim --> ArticulatedAgentManager
    RearrangeSim --> GraspManager
    RearrangeTask --> RearrangeSim
    RearrangeTask --> Actions
    RearrangeTask --> Sensors
```

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py]()
- [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py]()
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py]()
- [habitat-lab/habitat/core/simulator.py]()

## Core Components

### RearrangeSim

`RearrangeSim` extends `HabitatSim` to provide object manipulation capabilities. It's responsible for:

1. Managing articulated agents (robots)
2. Tracking objects in the scene
3. Handling physics interactions
4. Supporting grasping mechanics

```python
@registry.register_simulator(name="RearrangeSim-v0")
class RearrangeSim(HabitatSim):
    # Extends HabitatSim with specialized functionality for rearrangement tasks
```

Key methods in `RearrangeSim`:

| Method | Purpose |
|--------|---------|
| `reconfigure` | Sets up the simulation for a new episode |
| `_add_objs` | Adds objects to the scene |
| `_clear_objects` | Removes objects from the scene |
| `get_targets` | Gets target object indices and positions |
| `step` | Advances the simulation by one timestep |
| `_update_markers` | Updates marker positions for articulated objects |

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:65-1087]()
- [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:270-723]()

### ArticulatedAgentManager

The `ArticulatedAgentManager` handles the creation, configuration, and management of robots in the simulation:

```python
class ArticulatedAgentManager:
    # Handles creating, updating and managing all agent instances
```

Key responsibilities:
- Initializing robot agents from configuration
- Managing robot state and joint positions
- Providing access to grasp managers
- Updating robot positions and configurations

Sources:
- [habitat-lab/habitat/tasks/rearrange/articulated_agent_manager.py:71-265]()

### RearrangeGraspManager

The `RearrangeGraspManager` handles object grasping mechanics:

```python
class RearrangeGraspManager:
    # Manages the agent grasping onto rigid objects and the links of articulated objects
```

Key methods:

| Method | Purpose |
|--------|---------|
| `snap_to_obj` | Grasps an object |
| `snap_to_marker` | Grasps a marker on an articulated object |
| `desnap` | Releases the currently grasped object |
| `update` | Updates the grasped object state |
| `update_object_to_grasp` | Updates the position of the grasped object |

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py:27-392]()

### RearrangeTask

`RearrangeTask` extends `NavigationTask` to provide the base task implementation for rearrangement:

```python
@registry.register_task(name="RearrangeEmptyTask-v0")
class RearrangeTask(NavigationTask):
    # Defines additional logic for valid collisions and gripping shared between
    # all rearrangement tasks.
```

The `RearrangeTask` class [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-415]() provides common logic for rearrangement tasks, including collision handling and agent placement. It also manages the duplication of articulated agent-specific sensors for multi-agent scenarios via `_duplicate_sensor_suite` [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:42-64]().

Key methods:

| Method | Purpose |
|--------|---------|
| `reset` | Initializes the task for a new episode |
| `step` | Processes an action and updates the task state |
| `get_n_targets` | Gets the number of target objects |
| `_check_episode_is_active` | Checks if the episode should continue |
| `rearrange_collision` | Determines if a collision has occurred, considering agent and object interactions [habitat-lab/habitat/tasks/rearrange/utils.py:121-200]() |

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py:32-415]()
- [habitat-lab/habitat/tasks/rearrange/utils.py:121-200]()

## Actions

Rearrangement tasks use specialized actions for controlling articulated agents and manipulating objects.

```mermaid
graph LR
    subgraph "Action Hierarchy"
        SimAction["SimulatorTaskAction<br>Base action class"]
        AAAction["ArticulatedAgentAction<br>Robot action base class"]
        
        SimAction --> AAAction
        SimAction --> RSA["RearrangeStopAction<br>Ends episode"]
        
        AAAction --> AA["ArmAction<br>Controls arm"]
        AAAction --> BVA["BaseVelAction<br>Controls base movement"]
        
        AA --> ArmCtrlr["Arm Controllers"]
        AA --> GripCtrlr["Grip Controllers"]
        
        ArmCtrlr --> ArmRelPos["ArmRelPosAction"]
        ArmCtrlr --> ArmAbsPos["ArmAbsPosAction"]
        ArmCtrlr --> ArmEE["ArmEEAction"]
        
        GripCtrlr --> MagicGrasp["MagicGraspAction"]
        GripCtrlr --> SuctionGrasp["SuctionGraspAction"]
    end
```

### Key Action Types

| Action Class | Description | Configuration |
|--------------|-------------|--------------|
| `ArmAction` | Combined arm and grip control | `arm_controller`, `grip_controller` parameters |
| `BaseVelAction` | Base movement using velocity control | `lin_speed`, `ang_speed` parameters |
| `RearrangeStopAction` | Signals task completion | No parameters |
| `MagicGraspAction` | Distance-based grasping | `grasp_thresh_dist` parameter |
| `SuctionGraspAction` | Contact-based grasping | Uses contact points |

### Action Controllers

Different controller types can be configured:

| Controller | Description | Use Case |
|------------|-------------|----------|
| `ArmRelPosAction` | Relative joint position control | Standard arm control |
| `ArmAbsPosAction` | Absolute joint position control | Predefined poses |
| `ArmEEAction` | End effector position control | Task-space control |

Example arm action code:
```python
@registry.register_task_action
class ArmAction(ArticulatedAgentAction):
    """An arm control and grip control into one action space."""
    
    def __init__(self, *args, config, sim: RearrangeSim, **kwargs):
        # Initialize arm and grip controllers based on config
```

Sources:
- [habitat-lab/habitat/tasks/rearrange/actions/actions.py:38-540]()
- [habitat-lab/habitat/tasks/rearrange/actions/grip_actions.py:28-301]()

## Observations and Sensors

Rearrangement tasks use specialized sensors to provide observations about the environment, agent state, and task progress. The `UsesArticulatedAgentInterface` mixin [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:21]() is used by sensors that require access to articulated agent data.

```mermaid
graph TD
    subgraph "Sensor Hierarchy"
        BaseSensor["Sensor<br>Core sensor class"]
        
        BaseSensor --> PositionSensors["Position Sensors"]
        BaseSensor --> StateSensors["State Sensors"]
        BaseSensor --> TargetSensors["Target Sensors"]
        
        PositionSensors --> EEPos["EEPositionSensor<br>End effector position"]
        PositionSensors --> JointPos["JointSensor<br>Joint angles"]
        
        StateSensors --> IsHolding["IsHoldingSensor<br>Grasp state"]
        StateSensors --> RelRest["RelativeRestingPositionSensor"]
        
        TargetSensors --> TargetStart["TargetStartSensor<br>Object start positions"]
        TargetSensors --> GoalPos["GoalSensor<br>Target positions"]
        TargetSensors --> TargetCurrent["TargetCurrentSensor<br>Current positions"]
        TargetSensors --> TargetStartGpsCompass["TargetStartGpsCompassSensor<br>Polar coords to start"]
        TargetSensors --> TargetGoalGpsCompass["TargetGoalGpsCompassSensor<br>Polar coords to goal"]
        TargetSensors --> NavGoalPointGoal["NavGoalPointGoalSensor<br>Polar coords to nav goal"]
    end
```

### Key Sensors

| Sensor Class | Description | Observation Space |
|--------------|-------------|-------------------|
| `EEPositionSensor` | End effector position relative to base | 3D vector |
| `JointSensor` | Joint positions of articulated agent | N-dimensional vector |
| `IsHoldingSensor` | Whether agent is grasping an object | Binary (0 or 1) |
| `TargetStartSensor` | Start positions of target objects relative to end-effector [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:85-101]() | 3D vectors per object |
| `GoalSensor` | Goal positions for target objects relative to end-effector [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:179-194]() | 3D vectors per object |
| `TargetCurrentSensor` | Current positions of target objects relative to end-effector [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:52-82]() | 3D vectors per object |
| `TargetStartGpsCompassSensor` | Polar coordinates (rho, phi) from agent base to target object start position [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:143-151]() | 2D vector per object |
| `TargetGoalGpsCompassSensor` | Polar coordinates (rho, phi) from agent base to target object goal position [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:154-162]() | 2D vector per object |
| `NavGoalPointGoalSensor` | Polar coordinates (rho, phi) from agent base to navigation goal [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_sensors.py:26-71]() | 2D vector |

### Measurements

Measurements track task progress and success criteria:

| Measurement Class | Description | Use |
|-------------------|-------------|-----|
| `ObjectToGoalDistance` | Distance from object to goal | Progress tracking |
| `EndEffectorToObjectDistance` | Distance from end effector to object | Grasp proximity |
| `RearrangePickReward` | Reward for picking an object, including penalties for wrong picks or drops [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:49-148]() | Reward function for pick tasks |
| `DidPickObjectMeasure` | Binary measure indicating if an object was picked [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:27-46]() | Success metric for pick tasks |
| `PlaceSuccess` | Whether object was successfully placed | Success metric |
| `ForceTerminate` | Whether excessive force was applied | Safety constraint |
| `NavToObjReward` | Reward for navigating to an object, considering distance and rotation to goal [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_sensors.py:113-167]() | Reward function for navigation sub-tasks |
| `DistToGoal` | Distance from agent base to navigation goal [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_sensors.py:170-205]() | Progress tracking for navigation |
| `RotDistToGoal` | Rotational distance from agent to navigation goal [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_sensors.py:208-212]() | Progress tracking for navigation |

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py:30-631]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:27-249]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_sensors.py:26-311]()
- [habitat-lab/habitat/core/simulator.py:74-107]()

## Configuration

Rearrangement tasks are configured through YAML configuration files using Habitat's structured config system. The core configuration components include:

### Simulator Configuration

```yaml
habitat:
  simulator:
    type: RearrangeSim-v0
    # Whether to use kinematic or dynamic simulation
    kinematic_mode: False  
    # Action frequency ratio (physics steps per action)
    ac_freq_ratio: 4  
    # Whether to step physics simulation
    step_physics: True  
    # Enable markers for articulated objects
    needs_markers: True  
    agents:
      main_agent:  
        # Robot type (FetchRobot, SpotRobot, etc.)
        articulated_agent_type: FetchRobot  
        # Joint position noise
        joint_start_noise: 0.0  
        # Number of grasp managers
        grasp_managers: 1
```

### Task Configuration

```yaml
habitat:
  task:
    # Task type
    type: RearrangePickTask-v0
    # Primary reward measure
    reward_measure: pick_reward  
    # Success criterion
    success_measure: pick_success  
    # Reward for success
    success_reward: 10.0  
    # Step penalty
    slack_reward: -0.01  
    actions:
      arm_action:
        # Grasp controller type
        grip_controller: MagicGraspAction
        # Arm controller type
        arm_controller: ArmRelPosAction
        # Distance threshold for grasping
        grasp_thresh_dist: 0.15
```

### Sensor Configuration

```yaml
habitat:
  task:
    lab_sensors:
      joint_sensor:
        type: JointSensor
        dimensionality: 7
      is_holding_sensor:
        type: IsHoldingSensor
      end_effector_sensor:
        type: EEPositionSensor
      target_start_sensor:
        type: TargetStartSensor
      goal_sensor:
        type: GoalSensor
```

Sources:
- [habitat-lab/habitat/config/default_structured_configs.py:97-2741]()
- [habitat-lab/habitat/config/benchmark/rearrange/skills/pick_spot.yaml:1-84]()

## Rearrangement Task Types

The framework supports several common task types for object manipulation:

```mermaid
graph TD
    subgraph "Task Types"
        BaseTask["RearrangeTask<br>Base task class"]
        
        BaseTask --> PickTask["RearrangePickTaskV1<br>Grasp specific object"]
        BaseTask --> PlaceTask["Place Task<br>Place object at target"]
        BaseTask --> NavToObjTask["NavToObjTask<br>Navigate to object"]
        BaseTask --> ArticulatedObjectTask["ArticulatedObjectTask<br>Interact with articulated objects"]
        BaseTask --> CompositeTask["Composite Tasks<br>Multiple subtasks"]
        
        CompositeTask --> SetTable["Set Table<br>Arrange objects"]
        CompositeTask --> TidyHouse["Tidy House<br>Clean environment"]
    end
```

### Task Implementations

1.  **Pick Task**: Agent must grasp a specific object.
    *   Implemented by `RearrangePickTaskV1` [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py:21-130]().
    *   Success: Object is grasped.
    *   Rewards: Distance-based rewards for approaching and grasping, handled by `RearrangePickReward` [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:49-148]().
    *   The `_sample_idx` method [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py:54-62]() selects the target object, and `_gen_start_pos` [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py:64-89]() determines the agent's starting position relative to the target.

2.  **Place Task**: Agent must place a held object at a target location.
    *   Success: Object is placed at the goal position.
    *   Rewards: Distance-based rewards for approaching target position.

3.  **Navigate to Object Task**: Agent must navigate to a specific object or location.
    *   Implemented by `NavToObjTask` (not shown in provided files, but implied by `nav_to_obj_sensors.py`).
    *   Success: Agent reaches the target location.
    *   Rewards: Handled by `NavToObjReward` [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_sensors.py:113-167]().

4.  **Articulated Object Task**: Agent must interact with articulated objects (e.g., opening/closing cabinets).
    *   Implemented by `ArticulatedObjectTask` (not shown in provided files, but implied by `articulated_object_sensors.py` and `articulated_object_task.py` in `habitat.tasks.rearrange.__init__.py` [habitat-lab/habitat/tasks/rearrange/__init__.py:27-28]()).

5.  **Composite Tasks**: Combine multiple subtasks like pick and place.
    *   Success: All subtasks completed.
    *   Rewards: Combination of subtask rewards.

Sources:
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_sensors.py:27-249]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/pick_task.py:21-130]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_sensors.py:113-167]()
- [habitat-lab/habitat/tasks/rearrange/__init__.py:27-28]()
- [examples/hitl/rearrange_v2/config/language_rearrange.yaml:1-75]()
- [examples/hitl/rearrange_v2/config/lang_rearrange_spot_humanoid.yaml:1-39]()

## Hierarchical Reinforcement Learning (HRL) Skills

Habitat-Baselines provides a hierarchical reinforcement learning framework with predefined skills for rearrangement tasks. These skills can be low-level (e.g., `MoveSkillPolicy` for base movement) or high-level (e.g., `PickSkillPolicy`, `PlaceSkillPolicy`, `NavSkillPolicy`).

```mermaid
graph TD
    SkillPolicy["SkillPolicy<br>Base class for HRL skills"]
    
    SkillPolicy --> MoveSkillPolicy["MoveSkillPolicy<br>Base velocity control"]
    SkillPolicy --> NavSkillPolicy["NavSkillPolicy<br>Learned navigation"]
    SkillPolicy --> OracleNavPolicy["OracleNavPolicy<br>Teleport to nav goal"]
    SkillPolicy --> PickSkillPolicy["PickSkillPolicy<br>Learned pick skill"]
    SkillPolicy --> PlaceSkillPolicy["PlaceSkillPolicy<br>Learned place skill"]
    SkillPolicy --> ResetArmSkill["ResetArmSkill<br>Resets arm to default"]
    SkillPolicy --> NoopSkillPolicy["NoopSkillPolicy<br>No operation, used for oracle PDDL actions"]
    SkillPolicy --> WaitSkillPolicy["WaitSkillPolicy<br>Waits for a duration"]

    MoveSkillPolicy -- "turn_power_x, turn_power_y" --> BaseVelocityAction["base_velocity action"]
    NoopSkillPolicy -- "apply_postconds" --> PDDLApplyAction["pddl_apply_action"]
```

The `SkillPolicy` [habitat-baselines/habitat_baselines/rl/hrl/skills/skill.py:19-176]() class serves as the base for all HRL skills. It handles common functionalities like managing skill steps, applying post-conditions, and determining skill termination.

### Key HRL Skills

| Skill Class | Description | Configuration Example |
|-------------|-------------|-----------------------|
| `MoveSkillPolicy` | Controls the agent's base velocity for simple movements. [habitat-baselines/habitat_baselines/rl/hrl/skills/ll_nav.py:12-43]() | `turn_left`, `turn_right`, `move_forward`, `move_backward` in `oracle_skills.yaml` [habitat-baselines/habitat_baselines/config/habitat_baselines/rl/policy/hierarchical_policy/defined_skills/oracle_skills.yaml:72-98]() |
| `NavSkillPolicy` | A learned policy for navigation. | `nav_to_obj` in `oracle_skills.yaml` [habitat-baselines/habitat_baselines/config/habitat_baselines/rl/policy/hierarchical_policy/defined_skills/oracle_skills.yaml:56-63]() |
| `OracleNavPolicy` | An oracle skill that teleports the agent to the navigation goal. | `nav_to_obj` in `oracle_skills.yaml` [habitat-baselines/habitat_baselines/config/habitat_baselines/rl/policy/hierarchical_policy/defined_skills/oracle_skills.yaml:56-63]() |
| `PickSkillPolicy` | A learned policy for picking up objects. | `pick` in `oracle_skills.yaml` [habitat-baselines/habitat_baselines/config/habitat_baselines/rl/policy/hierarchical_policy/defined_skills/oracle_skills.yaml:38-43]() |
| `PlaceSkillPolicy` | A learned policy for placing objects. | `place` in `oracle_skills.yaml` [habitat-baselines/habitat_baselines/config/habitat_baselines/rl/policy/hierarchical_policy/defined_skills/oracle_skills.yaml:45-50]() |
| `ResetArmSkill` | Resets the robot arm to a predefined joint state. [habitat-baselines/habitat_baselines/rl/hrl/skills/reset.py]() | `reset_arm` in `oracle_skills.yaml` [habitat-baselines/habitat_baselines/config/habitat_baselines/rl/policy/hierarchical_policy/defined_skills/oracle_skills.yaml:65-70]() |
| `NoopSkillPolicy` | A no-operation skill, often used with `apply_postconds` for oracle PDDL actions. [habitat-baselines/habitat_baselines/rl/hrl/skills/noop.py]() | `open_cab`, `open_fridge`, `close_cab`, `close_fridge`, `pick`, `place` in `oracle_skills.yaml` [habitat-baselines/habitat_baselines/config/habitat_baselines/rl/policy/hierarchical_policy/defined_skills/oracle_skills.yaml:8-50]() |
| `WaitSkillPolicy` | A skill that simply waits for a specified duration. [habitat-baselines/habitat_baselines/rl/hrl/skills/wait.py]() | `wait` in `oracle_skills.yaml` [habitat-baselines/habitat_baselines/config/habitat_baselines/rl/policy/hierarchical_policy/defined_skills/oracle_skills.yaml:52-54]() |

The `_internal_act` method in `MoveSkillPolicy` [habitat-baselines/habitat_baselines/rl/hrl/skills/ll_nav.py:35-43]() demonstrates how a skill can directly set action values, in this case, `base_velocity` for forward/backward and turning.

The `_apply_postconds` flag in skill configurations [habitat-baselines/habitat_baselines/config/habitat_baselines/rl/policy/hierarchical_policy/defined_skills/oracle_skills.yaml:11]() allows skills to automatically apply the post-conditions of a PDDL action, effectively teleporting the environment to the state after the action. This is particularly useful for oracle skills.

Sources:
- [habitat-baselines/habitat_baselines/rl/hrl/skills/skill.py:19-176]()
- [habitat-baselines/habitat_baselines/rl/hrl/skills/ll_nav.py:12-43]()
- [habitat-baselines/habitat_baselines/rl/hrl/skills/__init__.py:24-39]()
- [habitat-baselines/habitat_baselines/config/habitat_baselines/rl/policy/hierarchical_policy/defined_skills/oracle_skills.yaml:8-98]()
- [habitat-baselines/habitat_baselines/config/rearrange/rl_hierarchical_oracle_nav_human.yaml:58-112]()

## Human-in-the-Loop Interaction

The framework supports human-in-the-loop (HITL) interaction for debugging, demonstration, or collaborative tasks:

### Interactive Control

The `interactive_play.py` script allows direct control of robots via keyboard:

```python
python examples/interactive_play.py --cfg benchmark/rearrange/pick.yaml
```

Control mappings:
- **Arm Movement**: 1-7/Q-U keys or W/A/S/D/Q/E for IK control
- **Base Movement**: I/J/K/L keys
- **Grasping**: O to grasp, P to release
- **Camera**: Z to toggle free camera mode

### Multi-Agent Interaction

Multiple agents (robot and humanoid) can be controlled in the same environment:

```yaml
habitat:
  simulator:
    agents_order:
      - agent_0  # Humanoid agent
      - agent_1  # Robot agent

  task:
    actions:
      agent_0_base_velocity: {}
      agent_0_humanoidjoint_action: {}
      agent_1_arm_action: {}
      agent_1_base_velocity: {}
```

Sources:
- [examples/interactive_play.py:1-645]()
- [examples/hitl/rearrange_v2/config/lang_rearrange_humanoid_only.yaml:1-36]()
- [habitat-hitl/habitat_hitl/environment/controllers/controller_helper.py:32-137]()

## Conclusion

The Rearrangement Tasks system in Habitat-Lab provides a comprehensive framework for simulating object manipulation tasks with embodied agents. It supports various robots, sensors, and task types, enabling research across robotics, reinforcement learning, and human-robot interaction. The system's modular design allows for easy extension to new robots, task types, and interaction modalities.

Sources:
- [habitat-lab/habitat/tasks/rearrange/rearrange_task.py]()
- [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py]()
- [habitat-lab/habitat/tasks/rearrange/actions/actions.py]()
- [habitat-lab/habitat/tasks/rearrange/rearrange_sensors.py]()

---

# Page: PDDL Multi-Task System

# PDDL Multi-Task System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-lab/habitat/config/habitat/task/rearrange/pddl/prepare_groceries.yaml](habitat-lab/habitat/config/habitat/task/rearrange/pddl/prepare_groceries.yaml)
- [habitat-lab/habitat/config/habitat/task/rearrange/pddl/rearrange.yaml](habitat-lab/habitat/config/habitat/task/rearrange/pddl/rearrange.yaml)
- [habitat-lab/habitat/config/habitat/task/rearrange/pddl/rearrange_easy.yaml](habitat-lab/habitat/config/habitat/task/rearrange/pddl/rearrange_easy.yaml)
- [habitat-lab/habitat/config/habitat/task/rearrange/pddl/set_table.yaml](habitat-lab/habitat/config/habitat/task/rearrange/pddl/set_table.yaml)
- [habitat-lab/habitat/config/habitat/task/rearrange/pddl/tidy_house.yaml](habitat-lab/habitat/config/habitat/task/rearrange/pddl/tidy_house.yaml)
- [habitat-lab/habitat/tasks/rearrange/multi_task/domain_configs/replica_cad.yaml](habitat-lab/habitat/tasks/rearrange/multi_task/domain_configs/replica_cad.yaml)
- [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_action.py](habitat-lab/habitat/tasks/rearrange/multi_task/pddl_action.py)
- [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_defined_predicates.py](habitat-lab/habitat/tasks/rearrange/multi_task/pddl_defined_predicates.py)
- [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_domain.py](habitat-lab/habitat/tasks/rearrange/multi_task/pddl_domain.py)
- [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_logical_expr.py](habitat-lab/habitat/tasks/rearrange/multi_task/pddl_logical_expr.py)
- [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_predicate.py](habitat-lab/habitat/tasks/rearrange/multi_task/pddl_predicate.py)
- [habitat-lab/habitat/tasks/rearrange/multi_task/rearrange_pddl.py](habitat-lab/habitat/tasks/rearrange/multi_task/rearrange_pddl.py)

</details>



This page details the PDDL (Planning Domain Definition Language) multi-task system implemented in Habitat-Lab, specifically for compositional rearrangement tasks. It covers the PDDL domain definition, predicates, actions, and logical expressions used to define and solve complex manipulation tasks. The system allows for defining tasks in a high-level, human-readable format, which can then be translated into executable actions within the Habitat simulator.

## Core PDDL Components

The PDDL system in Habitat-Lab is built around several core components: `PddlDomain`, `PddlEntity`, `ExprType`, `Predicate`, `PddlAction`, and `LogicalExpr`. These components work together to define the task space, the state of the world, and the available actions.

### PddlDomain

The `PddlDomain` class [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_domain.py:48-49]() is the central manager for all PDDL-related information. It parses the PDDL domain definition from a YAML file, extracting types, constants, predicates, and actions.

```mermaid
graph TD
    A[PDDL Domain YAML File] --> B{PddlDomain.init()};
    B -- "Parses 'types'" --> C[ExprType instances];
    B -- "Parses 'constants'" --> D[PddlEntity instances];
    B -- "Parses 'predicates'" --> E[Predicate instances];
    B -- "Parses 'actions'" --> F[PddlAction instances];
    E -- "Uses _parse_callable()" --> G[Python Callables (is_valid_fn, set_state_fn)];
    F -- "Uses parse_only_logical_expr()" --> H[LogicalExpr instances for preconditions];
    F -- "Uses parse_predicate()" --> I[Predicate instances for postconditions];
```
**Diagram: PddlDomain Initialization Flow**

Sources:
* [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_domain.py:48-49]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_domain.py:84-87]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_domain.py:97-127]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_domain.py:129-159]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_domain.py:161-172]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_domain.py:188-204]()

The `PddlDomain` class also manages the `PddlSimInfo` object, which bridges the abstract PDDL entities to concrete simulator objects.

### PddlEntity and ExprType

`PddlEntity` [habitat-lab/habitat/tasks/rearrange/multi_task/rearrange_pddl.py:86-94]() represents an abstract entity in the PDDL domain, such as an object, a receptacle, or a robot. Each `PddlEntity` has a `name` and an `expr_type`.

`ExprType` [habitat-lab/habitat/tasks/rearrange/multi_task/rearrange_pddl.py:55-62]() defines a hierarchical type system for PDDL entities. This allows for defining relationships between types (e.g., a `movable_entity_type` is a subtype of `base_entity`). The `is_subtype_of` method [habitat-lab/habitat/tasks/rearrange/multi_task/rearrange_pddl.py:68-79]() checks if one type is a subtype of another.

The system predefines several `SimulatorObjectType` enums [habitat-lab/habitat/tasks/rearrange/multi_task/rearrange_pddl.py:22-34]() like `MOVABLE_ENTITY`, `STATIC_RECEPTACLE_ENTITY`, and `ROBOT_ENTITY`, which are automatically registered as `ExprType` instances.

```mermaid
graph TD
    A[ExprType "BASE_ENTITY"]
    B[ExprType "MOVABLE_ENTITY"]
    C[ExprType "STATIC_RECEPTACLE_ENTITY"]
    D[ExprType "ARTICULATED_RECEPTACLE_ENTITY"]
    E[ExprType "GOAL_ENTITY"]
    F[ExprType "ROBOT_ENTITY"]

    A -- "parent of" --> B
    A -- "parent of" --> C
    A -- "parent of" --> D
    A -- "parent of" --> E
    A -- "parent of" --> F

    G[PddlEntity "obj0"] --> B
    H[PddlEntity "fridge_push_point"] --> D
    I[PddlEntity "robot_0"] --> F
```
**Diagram: PddlEntity and ExprType Hierarchy**

Sources:
* [habitat-lab/habitat/tasks/rearrange/multi_task/rearrange_pddl.py:22-34]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/rearrange_pddl.py:55-62]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/rearrange_pddl.py:68-79]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/rearrange_pddl.py:86-94]()

### PddlSimInfo

The `PddlSimInfo` class [habitat-lab/habitat/tasks/rearrange/multi_task/rearrange_pddl.py:141-176]() is crucial for connecting the abstract PDDL domain to the concrete simulator state. It holds mappings from PDDL entity names to their corresponding simulator IDs (e.g., `obj_ids`, `target_ids`, `art_handles`, `robot_ids`). It also provides helper methods like `get_entity_pos` [habitat-lab/habitat/tasks/rearrange/multi_task/rearrange_pddl.py:198-205]() to retrieve the 3D position of a PDDL entity in the simulator.

```mermaid
graph TD
    subgraph "PDDL Domain"
        PddlEntity_obj["PddlEntity 'obj'"]
        PddlEntity_robot["PddlEntity 'robot'"]
    end

    subgraph "Simulator"
        RearrangeSim_sim["RearrangeSim 'sim'"]
        ObjMgr_obj_ids["sim.scene_obj_ids"]
        AgentData_grasp_mgr["sim.get_agent_data().grasp_mgr"]
        ArticulatedAgent_base_pos["sim.get_agent_data().articulated_agent.base_pos"]
    end

    subgraph "PddlSimInfo"
        PddlSimInfo_obj_ids["obj_ids: Dict[str, int]"]
        PddlSimInfo_robot_ids["robot_ids: Dict[str, int]"]
        PddlSimInfo_sim["sim: RearrangeSim"]
        PddlSimInfo_get_entity_pos["get_entity_pos(entity)"]
        PddlSimInfo_search_for_entity["search_for_entity(entity)"]
    end

    PddlEntity_obj --> PddlSimInfo_get_entity_pos;
    PddlEntity_robot --> PddlSimInfo_get_entity_pos;

    PddlSimInfo_get_entity_pos --> RearrangeSim_sim;
    PddlSimInfo_get_entity_pos --> PddlSimInfo_obj_ids;
    PddlSimInfo_get_entity_pos --> PddlSimInfo_robot_ids;

    PddlSimInfo_obj_ids -- "Maps to" --> ObjMgr_obj_ids;
    PddlSimInfo_robot_ids -- "Maps to" --> AgentData_grasp_mgr;
    PddlSimInfo_robot_ids -- "Maps to" --> ArticulatedAgent_base_pos;

    PddlSimInfo_search_for_entity --> PddlSimInfo_obj_ids;
    PddlSimInfo_search_for_entity --> PddlSimInfo_robot_ids;
```
**Diagram: PddlSimInfo Bridging PDDL and Simulator**

Sources:
* [habitat-lab/habitat/tasks/rearrange/multi_task/rearrange_pddl.py:141-176]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/rearrange_pddl.py:198-205]()

### Predicate

A `Predicate` [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_predicate.py:16-40]() represents a boolean statement about the state of the world. It has a `name`, a list of `args` (placeholders for `PddlEntity` instances), an optional `is_valid_fn` to check if the predicate is true, and an optional `set_state_fn` to make the predicate true in the simulator.

The `is_valid_fn` and `set_state_fn` are Python callables defined in `pddl_defined_predicates.py`. Examples include `is_robot_hold_match` [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_defined_predicates.py:32-56]() for checking if the robot is holding an object, `is_inside` [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_defined_predicates.py:86-114]() for checking if an object is inside a receptacle, and `is_robot_at_position` [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_defined_predicates.py:117-159]() for checking the robot's proximity to an entity.

The `is_true` method [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_predicate.py:93-117]() evaluates the predicate's truth value, potentially using a cache (`sim_info.pred_truth_cache`) for efficiency. The `set_state` method [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_predicate.py:119-124]() modifies the simulator state to satisfy the predicate.

```mermaid
graph TD
    A[Predicate "holding"] --> B{is_valid_fn: is_robot_hold_match};
    A --> C{set_state_fn: set_robot_holding};
    A --> D[args: obj, robot];

    B -- "Calls" --> E[PddlSimInfo.search_for_entity()];
    B -- "Calls" --> F[sim.get_agent_data().grasp_mgr];

    C -- "Calls" --> E;
    C -- "Calls" --> F;
    C -- "Calls" --> G[sim.internal_step()];

    D -- "Bound to" --> H[PddlEntity "obj0"];
    D -- "Bound to" --> I[PddlEntity "robot_0"];
```
**Diagram: Predicate Evaluation and State Setting**

Sources:
* [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_predicate.py:16-40]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_predicate.py:93-117]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_predicate.py:119-124]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_defined_predicates.py:32-56]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_defined_predicates.py:86-114]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_defined_predicates.py:117-159]()

### LogicalExpr

`LogicalExpr` [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_logical_expr.py:31-44]() represents a combination of predicates or other logical expressions using logical operators like AND, OR, NAND, NOR, and quantifiers (FORALL, EXISTS). It is used to define complex preconditions and goals.

The `is_true` method [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_logical_expr.py:83-84]() recursively evaluates the truth value of the expression based on the truth values of its sub-expressions. It supports short-circuiting for efficiency.

```mermaid
graph TD
    A[LogicalExpr "AND"] --> B[Predicate "holding(obj, robot)"];
    A --> C[LogicalExpr "NAND"];
    C --> D[Predicate "in(obj, recep)"];
    C --> E[Predicate "closed_cab(recep)"];
```
**Diagram: LogicalExpr Structure**

Sources:
* [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_logical_expr.py:31-44]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_logical_expr.py:83-84]()

### PddlAction

A `PddlAction` [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_action.py:19-37]() defines an action that can be performed in the environment. It consists of:
*   `name`: The action's identifier.
*   `parameters`: A list of `PddlEntity` placeholders for the action's arguments.
*   `pre_cond`: A `LogicalExpr` representing the conditions that must be true before the action can be executed.
*   `post_cond`: A list of `Predicate` instances that become true after the action is executed.

The `apply_if_true` method [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_action.py:58-69]() checks the precondition and, if satisfied, applies the postconditions to the simulator state using the `set_state` methods of the predicates.

```mermaid
graph TD
    A[PddlAction "pick"] --> B[parameters: obj, robot];
    A --> C[pre_cond: LogicalExpr (AND)];
    A --> D[post_cond: List[Predicate] (holding(obj, robot))];

    C -- "Contains" --> C1[Predicate "robot_at(obj, robot)"];
    C -- "Contains" --> C2[LogicalExpr (FORALL, NAND)];
    C2 -- "Contains" --> C3[Predicate "in(obj, recep)"];
    C2 -- "Contains" --> C4[Predicate "closed_cab(recep)"];

    A -- "Calls apply_if_true(sim_info)" --> E{Is pre_cond true?};
    E -- "Yes" --> F[Apply post_cond to sim_info];
    F -- "Calls" --> G[Predicate.set_state(sim_info)];
```
**Diagram: PddlAction Structure and Execution**

Sources:
* [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_action.py:19-37]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/pddl_action.py:58-69]()

## PDDL Domain Definition Example

PDDL domains are defined in YAML files, typically located in `habitat-lab/habitat/tasks/rearrange/multi_task/domain_configs/`. An example is `replica_cad.yaml` [habitat-lab/habitat/tasks/rearrange/multi_task/domain_configs/replica_cad.yaml]().

### Types

The `types` section defines the hierarchical type system.
```yaml
types:
  static_obj_type:
    - art_receptacle_entity_type
    - obj_type
  obj_type:
    - movable_entity_type
    - goal_entity_type
  art_receptacle_entity_type:
    - cab_type
    - fridge_type
```
This snippet from `replica_cad.yaml` [habitat-lab/habitat/tasks/rearrange/multi_task/domain_configs/replica_cad.yaml:1-11]() shows that `cab_type` and `fridge_type` are subtypes of `art_receptacle_entity_type`, which in turn is a subtype of `static_obj_type`.

### Constants

The `constants` section defines fixed entities in the environment.
```yaml
constants:
  - name: cab_push_point_7
    expr_type: cab_type
  - name: fridge_push_point
    expr_type: fridge_type
```
This defines specific cabinets and a fridge as constants of their respective types [habitat-lab/habitat/tasks/rearrange/multi_task/domain_configs/replica_cad.yaml:13-23]().

### Predicates

The `predicates` section defines the boolean conditions. Each predicate specifies its `name`, `args`, and optional `is_valid_fn` and `set_state_fn`.
```yaml
predicates:
  - name: holding
    args:
      - name: obj
        expr_type: movable_entity_type
      - name: robot
        expr_type: robot_entity_type
    is_valid_fn:
      _target_: habitat.tasks.rearrange.multi_task.pddl_defined_predicates.is_robot_hold_match
      hold_state: True
    set_state_fn:
      _target_: habitat.tasks.rearrange.multi_task.pddl_defined_predicates.set_robot_holding
      hold_state: True
```
This `holding` predicate [habitat-lab/habitat/tasks/rearrange/multi_task/domain_configs/replica_cad.yaml:25-41]() checks if a `robot` is `holding` an `obj`. The `_target_` field points to the Python function that implements the logic.

### Actions

The `actions` section defines the available actions, their `parameters`, `precondition`, and `postcondition`.
```yaml
actions:
  - name: pick
    parameters:
      - name: obj
        expr_type: movable_entity_type
      - name: robot
        expr_type: robot_entity_type
    precondition:
      expr_type: AND
      sub_exprs:
        - robot_at(obj, robot)
        - quantifier: FORALL
          inputs:
            - name: recep
              expr_type: cab_type
          expr_type: NAND
          sub_exprs:
            - in(obj, recep)
            - closed_cab(recep)
    postcondition:
      - holding(obj, robot)
```
The `pick` action [habitat-lab/habitat/tasks/rearrange/multi_task/domain_configs/replica_cad.yaml:162-182]() requires the `robot` to be `robot_at` the `obj`, and for the `obj` not to be inside any `closed_cab`. If these preconditions are met, the `postcondition` `holding(obj, robot)` becomes true.

Sources:
* [habitat-lab/habitat/tasks/rearrange/multi_task/domain_configs/replica_cad.yaml]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/domain_configs/replica_cad.yaml:1-11]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/domain_configs/replica_cad.yaml:13-23]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/domain_configs/replica_cad.yaml:25-41]()
* [habitat-lab/habitat/tasks/rearrange/multi_task/domain_configs/replica_cad.yaml:162-182]()

## PDDL Task Definition Examples

PDDL tasks are defined in YAML files, typically located in `habitat-lab/habitat/config/habitat/task/rearrange/pddl/`. These files specify the initial state, the goal state, and the objects involved in a particular task.

### Prepare Groceries Task

The `prepare_groceries.yaml` [habitat-lab/habitat/config/habitat/task/rearrange/pddl/prepare_groceries.yaml]() task involves picking up multiple objects and placing them at their respective target locations.

```yaml
init:
  - closed_cab(cab_push_point_4)
  - opened_fridge(fridge_push_point)

goal:
  expr_type: AND
  sub_exprs:
    - object_at(obj0_target|0,TARGET_obj0_target|0)
    - object_at(obj1_target|1,TARGET_obj1_target|1)
    - object_at(obj2_target|2,TARGET_obj2_target|2)
    - not_holding(robot_0)

objects:
  - name: obj0_target|0
    expr_type: movable_entity_type
  - name: TARGET_obj0_target|0
    expr_type: goal_entity_type
  # ... other objects ...

solution:
  - nav(obj0_target|0, robot_0)
  - pick(obj0_target|0, robot_0)
  - nav(TARGET_obj0_target|0, robot_0)
  - place(obj0_target|0,TARGET_obj0_target|0, robot_0)
  # ... other actions ...
```
This task [habitat-lab/habitat/config/habitat/task/rearrange/pddl/prepare_groceries.yaml:1-83]() defines an initial state where some cabinets are closed and the fridge is open. The goal is to have three specific objects (`obj0_target|0`, `obj1_target|1`, `obj2_target|2`) at their respective target locations, and the robot not holding anything. A `solution` sequence of actions is also provided, which can be used for planning or as a reference.

### Set Table Task

The `set_table.yaml` [habitat-lab/habitat/config/habitat/task/rearrange/pddl/set_table.yaml]() task demonstrates interaction with articulated objects like cabinets and fridges.

```yaml
init:
  - closed_fridge(fridge_push_point)
  - closed_cab(cab_push_point_4)
  # ... other closed cabs ...

goal:
  expr_type: AND
  sub_exprs:
    - object_at(bowl_target|0,TARGET_bowl_target|0)
    - object_at(fruit_target|1,TARGET_fruit_target|1)
    - not_holding(robot_0)

solution:
    - nav_to_receptacle(cab_push_point_5,bowl_target|0, robot_0)
    - open_cab(cab_push_point_5,bowl_target|0, robot_0)
    - pick(bowl_target|0, robot_0)
    - nav(TARGET_bowl_target|0, robot_0)
    - place(bowl_target|0,TARGET_bowl_target|0, robot_0)

    - nav_to_receptacle(fridge_push_point,fruit_target|1, robot_0)
    - open_fridge(fridge_push_point, fruit_target|1, robot_0)
    - nav(fruit_target|1, robot_0)
    - pick(fruit_target|1, robot_0)
    - nav(TARGET_fruit_target|1, robot_0)
    - place(fruit_target|1,TARGET_fruit_target|1, robot_0)
```
This task [habitat-lab/habitat/config/habitat/task/rearrange/pddl/set_table.yaml:1-59]() requires opening a cabinet to retrieve a bowl and opening a fridge to retrieve fruit, then placing them at their target locations. It showcases the use of `open_cab` and `open_fridge` actions, which manipulate articulated objects.

Sources:
* [habitat-lab/habitat/config/habitat/task/rearrange/pddl/prepare_groceries.yaml]()
* [habitat-lab/habitat/config/habitat/task/rearrange/pddl/prepare_groceries.yaml:1-83]()
* [habitat-lab/habitat/config/habitat/task/rearrange/pddl/set_table.yaml]()
* [habitat-lab/habitat/config/habitat/task/rearrange/pddl/set_table.yaml:1-59]()
* [habitat-lab/habitat/config/habitat/task/rearrange/pddl/tidy_house.yaml]()
* [habitat-lab/habitat/config/habitat/task/rearrange/pddl/rearrange_easy.yaml]()
* [habitat-lab/habitat/config/habitat/task/rearrange/pddl/rearrange.yaml]()

---

# Page: Social Navigation and Multi-Agent Tasks

# Social Navigation and Multi-Agent Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-baselines/habitat_baselines/config/habitat_baselines/rl/policy/hl_planner.yaml](habitat-baselines/habitat_baselines/config/habitat_baselines/rl/policy/hl_planner.yaml)
- [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml](habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml)
- [habitat-baselines/habitat_baselines/rl/hrl/hl/__init__.py](habitat-baselines/habitat_baselines/rl/hrl/hl/__init__.py)
- [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py](habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py)
- [habitat-baselines/habitat_baselines/rl/hrl/hl/planner_policy.py](habitat-baselines/habitat_baselines/rl/hrl/hl/planner_policy.py)
- [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py](habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py)
- [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py](habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py)
- [habitat-baselines/habitat_baselines/rl/multi_agent/self_play_wrappers.py](habitat-baselines/habitat_baselines/rl/multi_agent/self_play_wrappers.py)
- [habitat-baselines/habitat_baselines/rl/multi_agent/utils.py](habitat-baselines/habitat_baselines/rl/multi_agent/utils.py)
- [habitat-baselines/habitat_baselines/rl/ppo/evaluator.py](habitat-baselines/habitat_baselines/rl/ppo/evaluator.py)
- [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py](habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py)
- [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human.yaml](habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human.yaml)
- [habitat-lab/habitat/config/benchmark/multi_agent/pddl/multi_agent_social_nav.yaml](habitat-lab/habitat/config/benchmark/multi_agent/pddl/multi_agent_social_nav.yaml)
- [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py](habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py)
- [habitat-lab/habitat/tasks/rearrange/robot_specific_sensors.py](habitat-lab/habitat/tasks/rearrange/robot_specific_sensors.py)
- [habitat-lab/habitat/tasks/rearrange/social_nav/social_nav_sensors.py](habitat-lab/habitat/tasks/rearrange/social_nav/social_nav_sensors.py)
- [habitat-lab/habitat/tasks/rearrange/social_nav/social_nav_task.py](habitat-lab/habitat/tasks/rearrange/social_nav/social_nav_task.py)

</details>



This page details the implementation of social navigation and multi-agent tasks within Habitat-Lab, focusing on the "Spot-Human" benchmark configuration. It covers the multi-agent sensor system, the task definition, and how multi-agent policies are managed and evaluated.

## Social Navigation Task

The core social navigation task is built upon the existing PDDL task framework, specifically `RearrangePddlSocialNavTask-v0` [habitat-lab/habitat/tasks/rearrange/social_nav/social_nav_task.py:21-22](). This task extends `PddlTask` [habitat-lab/habitat/tasks/rearrange/social_nav/social_nav_task.py:22]() to incorporate multi-agent specific functionalities, particularly for training low-level policies in a multi-agent setting.

The task involves two agents, typically a Spot robot and a human, collaborating or navigating in proximity. Key aspects of the task include:

*   **Navigation Goal Generation**: The `_generate_nav_start_goal` method [habitat-lab/habitat/tasks/rearrange/social_nav/social_nav_task.py:45-85]() determines the starting positions and navigation goals for the agents. It can optionally snap a target object to an articulated agent's hand [habitat-lab/habitat/tasks/rearrange/social_nav/social_nav_task.py:38-42]().
*   **Agent Initialization**: During `reset`, the base transformation (position and rotation) of each articulated agent is set based on the generated navigation information [habitat-lab/habitat/tasks/rearrange/social_nav/social_nav_task.py:103-119]().
*   **PDDL Integration**: The task leverages the PDDL problem definition for high-level planning, binding the PDDL problem to the simulation instance [habitat-lab/habitat/tasks/rearrange/social_nav/social_nav_task.py:123]().

### Social Navigation Task Configuration

The `hssd_spot_human_social_nav` benchmark configuration [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human.yaml]() defines a multi-agent setup with a Spot robot (`agent_0`) and a human (`agent_1`).

```yaml
# @package _global_

defaults:
  - /habitat: habitat_config_base
  - /habitat/task: task_config_base

  - /habitat/simulator/sensor_setups@habitat.simulator.agents.agent_0: rgbd_head_rgbd_arm_agent
  - /habitat/simulator/agents@habitat.simulator.agents.agent_0: spot

  - /habitat/simulator/sensor_setups@habitat.simulator.agents.agent_1: rgbd_head_agent
  - /habitat/simulator/agents@habitat.simulator.agents.agent_1: human

  - /habitat/dataset/rearrangement: hssd

  - /habitat/task/actions@habitat.task.actions.agent_0_arm_action: arm_action
  - /habitat/task/actions@habitat.task.actions.agent_0_base_velocity: base_velocity
  - /habitat/task/actions@habitat.task.actions.agent_0_rearrange_stop: rearrange_stop
  - /habitat/task/actions@habitat.task.actions.agent_0_pddl_apply_action: pddl_apply_action
  - /habitat/task/actions@habitat.task.actions.agent_0_oracle_nav_action: oracle_nav_action

  - /habitat/task/actions@habitat.task.actions.agent_1_base_velocity: base_velocity
  - /habitat/task/actions@habitat.task.actions.agent_1_rearrange_stop: rearrange_stop
  - /habitat/task/actions@habitat.task.actions.agent_1_pddl_apply_action: pddl_apply_action
  - /habitat/task/actions@habitat.task.actions.agent_1_oracle_nav_action: oracle_nav_action

  - /habitat/task/measurements:
    - pddl_success
    - num_steps
    - did_agents_collide
    - num_agents_collide
    - composite_stage_goals
    - pddl_subgoal_reward
    - rearrange_cooperate_reward
  - /habitat/task/lab_sensors:
    - relative_resting_pos_sensor
    - target_start_sensor
    - goal_sensor
    - joint_sensor
    - is_holding_sensor
    - end_effector_sensor
    - target_start_gps_compass_sensor
    - target_goal_gps_compass_sensor
    - localization_sensor
    - other_agent_gps
  - /habitat/task/lab_sensors@habitat.task.lab_sensors.agent_0_agents_within_threshold: agents_within_threshold
  - /habitat/task/lab_sensors@habitat.task.lab_sensors.agent_1_agents_within_threshold: agents_within_threshold
  - _self_
```
[habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human.yaml:1-47]()

This configuration sets up:
*   **Agents**: `agent_0` is a `spot` with `rgbd_head_rgbd_arm_agent` sensors, and `agent_1` is a `human` with `rgbd_head_agent` sensors [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human.yaml:7-11]().
*   **Actions**: Both agents have `base_velocity`, `rearrange_stop`, `pddl_apply_action`, and `oracle_nav_action`. `agent_0` (Spot) also has `arm_action` [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human.yaml:15-24]().
*   **Measurements**: Includes `did_agents_collide` and `num_agents_collide` to track inter-agent collisions, and `rearrange_cooperate_reward` for cooperative task rewards [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human.yaml:26-33]().
*   **Sensors**: `other_agent_gps` and `agents_within_threshold` are crucial for social navigation, providing information about the relative positions of agents [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human.yaml:44-47]().

Sources:
*   [habitat-lab/habitat/tasks/rearrange/social_nav/social_nav_task.py:21-22]()
*   [habitat-lab/habitat/tasks/rearrange/social_nav/social_nav_task.py:45-85]()
*   [habitat-lab/habitat/tasks/rearrange/social_nav/social_nav_task.py:38-42]()
*   [habitat-lab/habitat/tasks/rearrange/social_nav/social_nav_task.py:103-119]()
*   [habitat-lab/habitat/tasks/rearrange/social_nav/social_nav_task.py:123]()
*   [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human.yaml:1-47]()
*   [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human.yaml:7-11]()
*   [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human.yaml:15-24]()
*   [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human.yaml:26-33]()
*   [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human.yaml:44-47]()

## Multi-Agent Sensors and Measurements

Several specialized sensors and measurements are introduced to support multi-agent interactions and social navigation.

### `DidAgentsCollide` Measure

The `DidAgentsCollide` measure [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:19-57]() detects if two agents are currently in collision. It iterates through physics contact points and checks if contacts involve both agents [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:38-53](). This measure is specifically designed for two-agent setups [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:45-48]().

### `NumAgentsCollide` Measure

The `NumAgentsCollide` measure [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:60-86]() accumulates the number of steps during an episode where agents are in collision. It depends on the `DidAgentsCollide` measure [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:70-72]().

### `OtherAgentGps` Sensor

The `OtherAgentGps` sensor [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:88-117]() provides the relative GPS coordinates of the other agent in a two-agent scenario. It calculates the difference between the current agent's base position and the other agent's base position [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:111-117]().

### `AreAgentsWithinThreshold` Sensor

The `AreAgentsWithinThreshold` sensor [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:160-205]() determines if agents are within a specified elliptical threshold of each other, indicating potential collision or proximity requiring replanning. The threshold is defined by `x_len` and `y_len` parameters [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:168-169]().

### `MultiAgentGlobalPredicatesSensor`

This sensor [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:120-156]() provides the PDDL predicates specifically for the agent it is configured for, unlike the general `GlobalPredicatesSensor` which returns predicates for all agents. It queries the PDDL problem's `sim_info` to get truth values for predicates [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:154-156]().

Sources:
*   [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:19-57]()
*   [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:38-53]()
*   [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:45-48]()
*   [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:60-86]()
*   [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:70-72]()
*   [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:88-117]()
*   [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:111-117]()
*   [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:160-205]()
*   [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:168-169]()
*   [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:120-156]()
*   [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:154-156]()

## Multi-Agent Policy Management

The `MultiAgentAccessMgr` [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py:35-42]() is responsible for managing a population of agents, selecting active agents, and wrapping their policies, updaters, and storage for multi-agent environments.

### `MultiAgentAccessMgr` Overview

The `MultiAgentAccessMgr` [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py:34]() handles the complexities of multi-agent training, including:
*   **Agent Population**: It maintains a pool of agents, from which a subset is designated as "active" to participate in the environment [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py:35-42]().
*   **Dynamic Sampling**: The active agent population can be re-sampled at fixed intervals [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py:41-42]().
*   **Action Space Handling**: It expects agent-specific action spaces, prefixed with `agent_X_` [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py:64-68]().
*   **Component Creation**: It creates `MultiPolicy`, `MultiUpdater`, and `MultiStorage` instances to wrap the individual agent components [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py:87-90]().

### `MultiPolicy`

The `MultiPolicy` class [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:108]() wraps multiple individual policies. It splits observations and concatenates outputs from these policies.

#### `MultiAgentPolicyActionData`

This dataclass [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:24-53]() extends `PolicyActionData` to store actions, values, and hidden states for multiple agents. It includes methods like `_unpack` [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:55-69]() and `unpack` [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:71-89]() to separate the combined data back into individual agent components.

#### `act` Method

The `act` method of `MultiPolicy` [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:170-175]() takes observations, recurrent hidden states, previous actions, and masks, and returns `MultiAgentPolicyActionData`. It internally calls the `act` method of each active policy and combines their outputs.

#### `update_hidden_state` Method

This method [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:150-169]() updates the recurrent hidden states and previous actions for each agent based on the `should_inserts` flag in `MultiAgentPolicyActionData`.

### `FixedHighLevelPolicy`

For multi-agent scenarios, especially in hierarchical reinforcement learning (HRL), a `FixedHighLevelPolicy` [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:15]() can be used. This policy executes a predefined sequence of high-level actions, typically derived from the `solution` field of a PDDL problem file [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:17-18]().

*   **Solution Actions**: The policy stores a list of action names and arguments for each environment [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:25-27]().
*   **`_parse_solution_actions`**: This method [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:44-67]() extracts the high-level actions from the PDDL solution and can optionally add `reset_arm` actions between steps [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:60-61]().
*   **`get_next_skill`**: This method [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:107-141]() determines the next skill to execute based on the predefined plan and updates the internal index.

### Multi-Agent Evaluation

The `HabitatEvaluator` [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py:34]() handles the evaluation loop for Habitat environments. In a multi-agent context, it needs to correctly manage the observations, actions, and hidden states for all agents.

*   **Hidden State and Action Shapes**: The evaluator retrieves the combined hidden state and action space lengths from the agent's actor-critic network [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py:71-72]().
*   **`act` Call**: The `agent.actor_critic.act` method is called with the batched observations and combined hidden states. If `action_data.should_inserts` is present (indicating multi-agent data), the `update_hidden_state` method is used to update individual agent states [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py:143-159]().
*   **Environment Step**: The `envs.step` method receives the combined actions, and the observations, rewards, dones, and infos are processed for all agents [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py:176-183]().

### Diagram: Multi-Agent Policy Data Flow

```mermaid
graph TD
    subgraph "Habitat-Baselines"
        MAAM[MultiAgentAccessMgr] --> MP[MultiPolicy]
        MAAM --> MU[MultiUpdater]
        MAAM --> MS[MultiStorage]
    end

    subgraph "Policy Execution"
        Obs[Observations] --> MP
        RHS[RNN Hidden States] --> MP
        PrevAct[Previous Actions] --> MP
        Masks[Masks] --> MP
        MP -- "Calls individual policies" --> P1[Policy 1]
        MP -- "Calls individual policies" --> P2[Policy 2]
        P1 -- "PolicyActionData" --> MAPAD[MultiAgentPolicyActionData]
        P2 -- "PolicyActionData" --> MAPAD
        MAPAD -- "Combined actions, values, hidden states" --> Env[VectorEnv]
        Env -- "New Observations, Rewards, Dones, Infos" --> Obs
        MAPAD -- "Unpack for individual agent updates" --> RHS
        MAPAD -- "Unpack for individual agent updates" --> PrevAct
    end

    subgraph "Multi-Agent PolicyActionData Structure"
        MAPAD_Node[MultiAgentPolicyActionData]
        MAPAD_Node -- "rnn_hidden_states (concatenated)" --> RHS_Tensor[torch.Tensor]
        MAPAD_Node -- "actions (concatenated)" --> Actions_Tensor[torch.Tensor]
        MAPAD_Node -- "values (concatenated)" --> Values_Tensor[torch.Tensor]
        MAPAD_Node -- "action_log_probs (concatenated)" --> LogProbs_Tensor[torch.Tensor]
        MAPAD_Node -- "take_actions (concatenated)" --> TakeActions_Tensor[torch.Tensor]
        MAPAD_Node -- "should_inserts (numpy array)" --> ShouldInserts_Numpy[np.ndarray]
        MAPAD_Node -- "length_rnn_hidden_states" --> LenRHS[torch.Tensor]
        MAPAD_Node -- "length_actions" --> LenActions[torch.Tensor]
        MAPAD_Node -- "length_take_actions" --> LenTakeActions[torch.Tensor]
        MAPAD_Node -- "num_agents" --> NumAgents[int]
    end

    style MAAM fill:#f9f,stroke:#333,stroke-width:2px
    style MP fill:#bbf,stroke:#333,stroke-width:2px
    style MU fill:#bbf,stroke:#333,stroke-width:2px
    style MS fill:#bbf,stroke:#333,stroke-width:2px
    style MAPAD fill:#ccf,stroke:#333,stroke-width:2px
    style P1 fill:#cfc,stroke:#333,stroke-width:1px
    style P2 fill:#cfc,stroke:#333,stroke-width:1px
    style Env fill:#ffc,stroke:#333,stroke-width:1px
```
Title: Multi-Agent Policy Data Flow

Sources:
*   [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py:35-42]()
*   [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py:34]()
*   [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py:35-42]()
*   [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py:41-42]()
*   [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py:64-68]()
*   [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py:87-90]()
*   [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:108]()
*   [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:24-53]()
*   [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:55-69]()
*   [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:71-89]()
*   [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:170-175]()
*   [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:150-169]()
*   [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:15]()
*   [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:17-18]()
*   [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:25-27]()
*   [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:44-67]()
*   [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:60-61]()
*   [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:107-141]()
*   [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py:34]()
*   [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py:71-72]()
*   [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py:143-159]()
*   [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py:176-183]()

## Spot-Human Benchmark Configuration

The `social_nav.yaml` configuration [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml]() in `habitat-baselines` defines the training and evaluation setup for the Spot-Human social navigation benchmark.

```yaml
# @package _global_

defaults:
  - /benchmark/multi_agent: hssd_spot_human_social_nav
  - /habitat_baselines: habitat_baselines_rl_config_base
  - /habitat/simulator/sim_sensors@habitat_baselines.eval.extra_sim_sensors.third_rgb_sensor: third_rgb_sensor
  - /habitat_baselines/rl/policy/obs_transforms@habitat_baselines.rl.policy.agent_0.obs_transforms.add_virtual_keys:
    - add_virtual_keys_base
  - /habitat_baselines/rl/policy/obs_transforms@habitat_baselines.rl.policy.agent_1.obs_transforms.add_virtual_keys:
    - add_virtual_keys_base
  - /habitat_baselines/rl/policy@habitat_baselines.rl.policy.agent_0: monolithic
  - /habitat_baselines/rl/policy@habitat_baselines.rl.policy.agent_1: hl_fixed
  - /habitat_baselines/rl/policy/hierarchical_policy/defined_skills@habitat_baselines.rl.policy.agent_1.hierarchical_policy.defined_skills: oracle_skills_human_multi_agent
  - _self_

hydra:
  job:
    name: 'social_nav'

habitat_baselines:
  verbose: False
  trainer_name: "ddppo"
  updater_name: "HRLPPO"
  distrib_updater_name: "HRLDDPPO"
  torch_gpu_id: 0
  video_fps: 30
  eval_ckpt_path_dir: "data/checkpoints"
  num_environments: 18
  num_updates: -1
  total_num_steps: 5.0e7
  log_interval: 10
  num_checkpoints: 100
  force_torch_single_threaded: True
  eval_keys_to_include_in_name: ['pddl_success']
  load_resume_state_config: False
  rollout_storage_name: "HrlRolloutStorage"

  evaluate: False

  eval:
    extra_sim_sensors:
      third_rgb_sensor:
        height: 224
        width: 171

    should_load_ckpt: True
    video_option: ["disk"]

  rl:
    agent:
      type: "MultiAgentAccessMgr"
      num_agent_types: 2
      num_active_agents_per_type: [1, 1]
      num_pool_agents_per_type: [1, 1]
      agent_sample_interval: 20
      force_partner_sample_idx: -1
    policy:
      # Modify the action distribution
      agent_0:
        name: "PointNavResNetPolicy"
        action_distribution_type: "gaussian"
        action_dist:
          use_log_std: True
          clamp_std: True
          std_init: -1.0
          use_std_param: True
      agent_1:
        hierarchical_policy:
          high_level_policy:
            add_arm_rest: False
            policy_input_keys:
              - "head_depth"
              - "is_holding"
              - "obj_start_gps_compass"
              - "obj_goal_gps_compass"
              - "other_agent_gps"
              - "obj_start_sensor"
              - "obj_goal_sensor"
            allowed_actions:
              - nav_to_goal
              - nav_to_obj
              - pick
              - place
              - nav_to_receptacle_by_name
          # Override to use the oracle navigation skill (which will actually execute navigation).
          defined_skills:
            nav_to_randcoord:
              skill_name: "OracleNavCoordPolicy"
              obs_skill_inputs: ["obj_start_sensor", "abs_obj_start_sensor", "obj_goal_sensor", "abs_obj_goal_sensor"]
              max_skill_steps: 1500
              ignore_grip: True
    ppo:
      # ppo params
      clip_param: 0.2
      ppo_epoch: 1
      num_mini_batch: 2
      value_loss_coef: 0.5
      entropy_coef: 0.0001
      lr: 2.5e-4
      eps: 1e-5
      max_grad_norm: 0.2
      num_steps: 128
      use_gae: True
      gamma: 0.99
      tau: 0.95

    ddppo:
      sync_frac: 0.6
      # The PyTorch distributed backend to use
      distrib_backend: NCCL
      # Visual encoder backbone
      pretrained_weights: data/ddppo-models/gibson-2plus-resnet50.pth
      # Initialize with pretrained weights
      pretrained: False
      # Initialize just the visual encoder backbone with pretrained weights
      pretrained_encoder: False
      # Whether the visual encoder backbone will be trained.
      train_encoder: True
      # Whether to reset the critic linear layer
      reset_critic: False
      # Model parameters
      backbone: resnet18
      rnn_type: LSTM
      num_recurrent_layers: 2
```
[habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:1-124]()

Key aspects of this configuration:
*   **Benchmark Default**: It defaults to the `hssd_spot_human_social_nav` benchmark [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:3]().
*   **Multi-Agent Manager**: Uses `MultiAgentAccessMgr` [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:50]() with two agent types, each having one active and one pool agent [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:52-53]().
*   **Agent Policies**:
    *   `agent_0` (Spot) uses a `monolithic` policy, specifically `PointNavResNetPolicy` [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:58-62]().
    *   `agent_1` (Human) uses an `hl_fixed` policy, which is a `FixedHighLevelPolicy` [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:6-11](). This policy is configured with `oracle_skills_human_multi_agent` [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:13]() and defines allowed actions like `nav_to_goal`, `pick`, `place`, etc. [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:79-84](). It also overrides `nav_to_randcoord` to use `OracleNavCoordPolicy` [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:87-88]().
*   **Training**: Configured for DDPPO training (`trainer_name: "ddppo"`) [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:22]() with `HRLPPO` updater [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:23]().
*   **Evaluation**: Includes options for video recording and loading checkpoints [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:46-47]().

### Diagram: Spot-Human Social Nav Configuration Flow

```mermaid
graph TD
    A[social_nav.yaml] --> B{Defaults}
    B --> C[/benchmark/multi_agent: hssd_spot_human_social_nav]
    B --> D[/habitat_baselines: habitat_baselines_rl_config_base]
    B --> E[/habitat/simulator/sim_sensors@...third_rgb_sensor]
    B --> F[/habitat_baselines/rl/policy@...agent_0: monolithic]
    B --> G[/habitat_baselines/rl/policy@...agent_1: hl_fixed]
    B --> H[/habitat_baselines/rl/policy/hierarchical_policy/defined_skills@...oracle_skills_human_multi_agent]

    C --> C1[habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human.yaml]
    C1 --> C2[Agent 0: Spot, RGBD Head + Arm]
    C1 --> C3[Agent 1: Human, RGBD Head]
    C1 --> C4[Multi-Agent Actions: arm_action, base_velocity, rearrange_stop, pddl_apply_action, oracle_nav_action]
    C1 --> C5[Multi-Agent Measurements: did_agents_collide, num_agents_collide, rearrange_cooperate_reward]
    C1 --> C6[Multi-Agent Sensors: other_agent_gps, agents_within_threshold]
    C1 --> C7[Task Type: RearrangePddlTask-v0]

    A --> I[habitat_baselines]
    I --> I1[trainer_name: "ddppo"]
    I --> I2[updater_name: "HRLPPO"]
    I --> I3[rl.agent.type: "MultiAgentAccessMgr"]
    I3 --> I3a[num_agent_types: 2]
    I3 --> I3b[num_active_agents_per_type: [1, 1]]
    I3 --> I3c[agent_sample_interval: 20]

    I --> J[rl.policy.agent_0]
    J --> J1[name: "PointNavResNetPolicy"]
    J --> J2[action_distribution_type: "gaussian"]

    I --> K[rl.policy.agent_1]
    K --> K1[hierarchical_policy.high_level_policy]
    K1 --> K1a[policy_input_keys: head_depth, is_holding, other_agent_gps, etc.]
    K1 --> K1b[allowed_actions: nav_to_goal, nav_to_obj, pick, place, nav_to_receptacle_by_name]
    K --> K2[hierarchical_policy.defined_skills.nav_to_randcoord]
    K2 --> K2a[skill_name: "OracleNavCoordPolicy"]
    K2 --> K2b[max_skill_steps: 1500]

    I --> L[ppo parameters]
    I --> M[ddppo parameters]
```
Title: Spot-Human Social Navigation Configuration

Sources:
*   [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:1-124]()
*   [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:3]()
*   [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:50]()
*   [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:52-53]()
*   [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:58-62]()
*   [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:6-11]()
*   [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:13]()
*   [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:79-84]()
*   [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:87-88]()
*   [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:22]()
*   [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:23]()
*   [habitat-baselines/habitat_baselines/config/social_nav/social_nav.yaml:46-47]()

---

# Page: Custom Task Creation

# Custom Task Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/new_actions.py](examples/new_actions.py)
- [examples/register_new_sensors_and_measures.py](examples/register_new_sensors_and_measures.py)
- [habitat-lab/habitat/core/embodied_task.py](habitat-lab/habitat/core/embodied_task.py)
- [habitat-lab/habitat/tasks/rearrange/actions/articulated_agent_action.py](habitat-lab/habitat/tasks/rearrange/actions/articulated_agent_action.py)
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py](habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py)
- [test/data/test-sim-geodesic-distance-test-golden.json](test/data/test-sim-geodesic-distance-test-golden.json)
- [test/test_habitat_sim.py](test/test_habitat_sim.py)

</details>



This page provides a comprehensive guide to creating custom tasks in Habitat-Lab. Tasks define the objectives, success criteria, observations, and reward functions for embodied agents in simulated environments. While Habitat-Lab includes pre-built tasks such as navigation and rearrangement, you can create your own custom tasks to address specific research questions or applications.

For information about using existing tasks, see [Tasks](#4).

## Task Architecture Overview

Tasks in Habitat-Lab are constructed from several key components that work together to define the agent's objective and provide feedback:

```mermaid
graph TD
    subgraph "Task Architecture"
        Task["Task Class<br>(Defines objective & logic)"]
        Measurements["Measurements<br>(Compute metrics & rewards)"]
        Sensors["Sensors<br>(Provide observations)"]
        Actions["Actions<br>(Agent capabilities)"]
        Config["Configuration<br>(Connects components & parameters)"]
        Registry["Registry<br>(Component registration)"]
        
        Task --> |"inherits from"| BaseTask["EmbodiedTask"]
        Task --> |"uses"| Measurements
        Task --> |"uses"| Sensors
        Task --> |"uses"| Actions
        Task --> |"configured by"| Config
        
        Measurements --> |"inherits from"| BaseMeasure["Measure"]
        Measurements --> |"registered with"| Registry
        Sensors --> |"inherits from"| BaseSensor["Sensor"]
        Sensors --> |"registered with"| Registry
        Actions --> |"inherits from"| BaseAction["Action"]
        Actions --> |"registered with"| Registry
        
        Config --> |"specifies"| Task
        Config --> |"specifies"| Measurements
        Config --> |"specifies"| Sensors
        Config --> |"specifies"| Actions
    end
```

Sources:
- [habitat-lab/habitat/core/embodied_task.py:25-60]()
- [habitat-lab/habitat/core/embodied_task.py:83-127]()
- [habitat-lab/habitat/core/embodied_task.py:144-179]()
- [examples/new_actions.py:69-70]()
- [examples/register_new_sensors_and_measures.py:23-24]()
- [examples/register_new_sensors_and_measures.py:58-59]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py:32-33]()

## Key Components of a Custom Task

### 1. Task Class

The task class inherits from `EmbodiedTask` and defines the core logic of the task. It typically implements:

- A `reset` method that initializes the task state
- Task-specific properties and methods
- Logic for interacting with the simulator

```mermaid
classDiagram
    class EmbodiedTask {
        +reset(episode): observations
        +step(action): observations
        +get_reward(): float
        +get_done(): bool
    }
    
    class RearrangeTask {
        +reset(episode): observations
        +targ_idx: int
        +desired_resting: np.ndarray
        -_get_cached_articulated_agent_start()
        -_cache_articulated_agent_start()
    }
    
    class CustomTask {
        +reset(episode): observations
        +custom_property: Any
        +custom_method(): Any
    }
    
    EmbodiedTask <|-- RearrangeTask
    RearrangeTask <|-- CustomTask
```

Sources:
- [habitat-lab/habitat/core/embodied_task.py:25-60]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py:32-33]()

### 2. Measurements

Measurements compute metrics that track the agent's progress, determine success/failure conditions, and calculate rewards. Each measurement:

- Inherits from the `Measure` class [habitat-lab/habitat/core/embodied_task.py:96-100]()
- Has a unique ID (`uuid`) [habitat-lab/habitat/core/embodied_task.py:100]()
- Implements methods to initialize, reset, and update its metric [habitat-lab/habitat/core/embodied_task.py:109-119]()
- Can depend on other measurements [habitat-lab/habitat/core/embodied_task.py:184-196]()

```mermaid
classDiagram
    class Measure {
        +uuid: str
        +_metric: Any
        +_get_uuid(): str
        +reset_metric()
        +update_metric()
        +get_metric(): Any
    }
    
    class EpisodeInfoExample {
        +uuid: str = "episode_info"
        -_config: Any
        +reset_metric()
        +update_metric()
    }
    
    Measure <|-- EpisodeInfoExample
```

Sources:
- [habitat-lab/habitat/core/embodied_task.py:96-127]()
- [examples/register_new_sensors_and_measures.py:23-47]()

### 3. Sensors

Sensors provide observations to the agent from the environment. Each sensor:

- Inherits from the `Sensor` class
- Has a unique ID
- Defines an observation space
- Implements a method to get observations from the simulator

```mermaid
classDiagram
    class Sensor {
        +uuid: str
        +sensor_type: SensorTypes
        +observation_space: Space
        +get_observation(): Any
    }
    
    class AgentPositionSensor {
        +uuid: str = "agent_position"
        -_sim: Simulator
        +get_observation(): np.ndarray
    }
    
    Sensor <|-- AgentPositionSensor
```

Sources:
- [examples/register_new_sensors_and_measures.py:58-88]()

### 4. Actions

Actions define the capabilities of the agent within the environment. Each action:

- Inherits from the `Action` class [habitat-lab/habitat/core/embodied_task.py:25-60]() or `SimulatorTaskAction` [habitat-lab/habitat/core/embodied_task.py:61-81]()
- Has a unique ID (`_get_uuid`) [examples/new_actions.py:78-79]()
- Implements a `step` method to apply changes to the simulation [examples/new_actions.py:80-86]()

```mermaid
classDiagram
    class Action {
        +reset()
        +step(): Observations
        +action_space: Space
    }

    class SimulatorTaskAction {
        -_config: DictConfig
        -_sim: Simulator
        +action_space: EmptySpace
    }
    
    class StrafeLeft {
        -_sim: Simulator
        -_move_amount: float
        -_noise_amount: float
        +_get_uuid(): str
        +step()
    }

    class StrafeRight {
        -_sim: Simulator
        -_move_amount: float
        -_noise_amount: float
        +_get_uuid(): str
        +step()
    }
    
    Action <|-- SimulatorTaskAction
    SimulatorTaskAction <|-- StrafeLeft
    SimulatorTaskAction <|-- StrafeRight
```

Sources:
- [habitat-lab/habitat/core/embodied_task.py:25-81]()
- [examples/new_actions.py:69-86]()
- [examples/new_actions.py:89-105]()
- [habitat-lab/habitat/tasks/rearrange/actions/articulated_agent_action.py:9-32]()

### 5. Configuration

The configuration ties all components together and specifies the parameters for the task. It's typically defined in a YAML file or through structured configs:

```mermaid
graph TD
    subgraph "Configuration Hierarchy"
        ConfigRoot["Config Root"]
        SimulatorConfig["Simulator Config"]
        TaskConfig["Task Config"]
        MeasurementsConfig["Measurements Config"]
        SensorsConfig["Sensors Config"]
        ActionsConfig["Actions Config"]
        
        ConfigRoot --> SimulatorConfig
        ConfigRoot --> TaskConfig
        TaskConfig --> MeasurementsConfig
        TaskConfig --> SensorsConfig
        TaskConfig --> ActionsConfig
    end
```

Sources:
- [examples/new_actions.py:108-133]()
- [examples/register_new_sensors_and_measures.py:101-116]()
- [habitat-lab/habitat/config/default_structured_configs.py:95-740]()

## Step-by-Step Guide to Creating a Custom Task

### 1. Define the Task Class

Create a new class that inherits from `EmbodiedTask`. Register it with the registry using the `@habitat.registry.register_task` decorator:

```python
@habitat.registry.register_task(name="NavToObjTask-v0")
class DynNavRLEnv(RearrangeTask):
    """
    :property _nav_to_info: Information about the next skill we are navigating to.
    """

    _nav_to_info: Optional[NavToInfo]

    def __init__(self, *args, config, dataset=None, **kwargs):
        super().__init__(
            config=config,
            *args,
            dataset=dataset,
            should_place_articulated_agent=False,
            **kwargs,
        )
        self.force_obj_to_idx = None
        self.force_recep_to_name = None

        # Set config options
        self._object_in_hand_sample_prob = (
            self._config.object_in_hand_sample_prob
        )
        self._min_start_distance = self._config.min_start_distance

        self._nav_to_info = None

    def reset(self, episode: Episode):
        super().reset(episode, fetch_observations=False)

        self._nav_to_info = self._generate_nav_start_goal(
            episode, force_idx=self.force_obj_to_idx
        )

        self._sim.articulated_agent.base_pos = (
            self._nav_to_info.articulated_agent_start_pos
        )
        self._sim.articulated_agent.base_rot = (
            self._nav_to_info.articulated_agent_start_angle
        )

        if self._nav_to_info.start_hold_obj_idx is not None:
            if self._sim.grasp_mgr.is_grasped:
                raise ValueError(
                    f"Attempting to grasp {self._nav_to_info.start_hold_obj_idx} even though object is already grasped"
                )
            rearrange_logger.debug(
                f"Forcing to grasp object {self._nav_to_info.start_hold_obj_idx}"
            )
            self._sim.grasp_mgr.snap_to_obj(
                self._nav_to_info.start_hold_obj_idx, force=True
            )

        if self._sim.habitat_config.debug_render:
            # Visualize the position the agent is navigating to.
            self._sim.viz_ids["nav_targ_pos"] = self._sim.visualize_position(
                self._nav_to_info.nav_goal_pos,
                self._sim.viz_ids["nav_targ_pos"],
                r=0.2,
            )
        self._sim.maybe_update_articulated_agent()
        return self._get_observations(episode)
```

The task class defines the core logic of your task, including how to initialize episodes and any custom functionality required.

Sources:
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py:32-154]()

### 2. Define Custom Measurements

Create measurement classes that inherit from `habitat.Measure`. Each measurement should:
- Have a unique ID (`_get_uuid`) [examples/register_new_sensors_and_measures.py:32-33]()
- Implement `reset_metric` and `update_metric` methods [examples/register_new_sensors_and_measures.py:36-46]()
- Be registered with the registry using the `@habitat.registry.register_measure` decorator [examples/register_new_sensors_and_measures.py:23-24]()

Here's an example of a measurement that captures episode information:

```python
@habitat.registry.register_measure
class EpisodeInfoExample(habitat.Measure):
    def __init__(self, sim, config, **kwargs: Any):
        # This measure only needs the config
        self._config = config

        super().__init__()

    # Defines the name of the measure in the measurements dictionary
    def _get_uuid(self, *args: Any, **kwargs: Any) -> str:
        return "episode_info"

    # This is called whenever the environment is reset
    def reset_metric(self, *args: Any, episode, **kwargs: Any):
        # Our measure always contains all the attributes of the episode
        self._metric = vars(episode).copy()
        # But only on reset, it has an additional field of my_value
        self._metric["my_value"] = self._config.VALUE

    # This is called whenever an action is taken in the environment
    def update_metric(self, *args: Any, episode, action, **kwargs: Any):
        # Now the measure will just have all the attributes of the episode
        self._metric = vars(episode).copy()
```

Sources:
- [examples/register_new_sensors_and_measures.py:23-47]()

### 3. Define Measurement Configurations

Create dataclasses that define the configuration for your measurements. These classes should inherit from `MeasurementConfig` and include any parameters needed for your measurements:

```python
@dataclass
class EpisodeInfoExampleConfig(MeasurementConfig):
    # Note that typing is required on all fields
    type: str = "EpisodeInfoExample"
    VALUE: int = -1
```

Sources:
- [examples/register_new_sensors_and_measures.py:49-54]()

### 4. Define Custom Sensors

Create sensor classes that inherit from `habitat.Sensor`. Each sensor should:
- Have a unique ID (`_get_uuid`) [examples/register_new_sensors_and_measures.py:68-69]()
- Define its type (`_get_sensor_type`) [examples/register_new_sensors_and_measures.py:72-73]()
- Define its observation space (`_get_observation_space`) [examples/register_new_sensors_and_measures.py:76-82]()
- Implement `get_observation` to retrieve data from the simulator [examples/register_new_sensors_and_measures.py:85-88]()
- Be registered with the registry using the `@habitat.registry.register_sensor` decorator [examples/register_new_sensors_and_measures.py:58-59]()

Here's an example of a sensor that provides the agent's position:

```python
@habitat.registry.register_sensor(name="my_supercool_sensor")
class AgentPositionSensor(habitat.Sensor):
    def __init__(self, sim, config, **kwargs: Any):
        super().__init__(config=config)

        self._sim = sim
        # Prints out the answer to life on init
        print("The answer to life is", self.config.answer_to_life)

    # Defines the name of the sensor in the sensor suite dictionary
    def _get_uuid(self, *args: Any, **kwargs: Any) -> str:
        return "agent_position"

    # Defines the type of the sensor
    def _get_sensor_type(self, *args: Any, **kwargs: Any):
        return habitat.SensorTypes.POSITION

    # Defines the size and range of the observations of the sensor
    def _get_observation_space(self, *args: Any, **kwargs: Any):
        return spaces.Box(
            low=np.finfo(np.float32).min,
            high=np.finfo(np.float32).max,
            shape=(3,),
            dtype=np.float32,
        )

    # This is called whenever reset is called or an action is taken
    def get_observation(
        self, observations, *args: Any, episode, **kwargs: Any
    ):
        return self._sim.get_agent_state().position
```

Sources:
- [examples/register_new_sensors_and_measures.py:58-88]()

### 5. Define Sensor Configurations

Create dataclasses that define the configuration for your sensors. These classes should inherit from `LabSensorConfig` and include any parameters needed for your sensors:

```python
@dataclass
class AgentPositionSensorConfig(LabSensorConfig):
    # Note that typing is required on all fields
    type: str = "my_supercool_sensor"
    # MISSING makes this field have no defaults
    answer_to_life: int = MISSING
```

Sources:
- [examples/register_new_sensors_and_measures.py:92-98]()

### 6. Define Custom Actions

Create action classes that inherit from `habitat.core.embodied_task.SimulatorTaskAction`. Each action should:
- Have a unique ID (`_get_uuid`) [examples/new_actions.py:78-79]()
- Implement a `step` method to apply changes to the simulation [examples/new_actions.py:80-86]()
- Be registered with the registry using the `@habitat.registry.register_task_action` decorator [examples/new_actions.py:69-70]()

Here's an example of a `StrafeLeft` action:

```python
@habitat.registry.register_task_action
class StrafeLeft(SimulatorTaskAction):
    def __init__(self, *args, config, sim, **kwargs):
        super().__init__(*args, config=config, sim=sim, **kwargs)
        self._sim = sim
        self._move_amount = config.move_amount
        self._noise_amount = config.noise_amount

    def _get_uuid(self, *args, **kwargs) -> str:
        return "strafe_left"

    def step(self, *args, **kwargs):
        print(
            f"Calling {self._get_uuid()} d={self._move_amount}m noise={self._noise_amount}"
        )
        # This is where the code for the new action goes. Here we use a
        # helper method but you could directly modify the simulation here.
        _strafe_body(self._sim, self._move_amount, 90, self._noise_amount)
```

Sources:
- [examples/new_actions.py:69-86]()
- [habitat-lab/habitat/core/embodied_task.py:61-81]()

### 7. Define Action Configurations

Create dataclasses that define the configuration for your actions. These classes should inherit from `ActionConfig` and include any parameters needed for your actions:

```python
@dataclass
class StrafeActionConfig(ActionConfig):
    move_amount: float = 0.0
    noise_amount: float = 0.0
```

Sources:
- [examples/new_actions.py:21-29]()

### 8. Create the Configuration File (or configure programmatically)

You can either create a YAML configuration file or configure your task components programmatically. The following example shows programmatic configuration:

```python
def main():
    config = habitat.get_config(
        config_path="benchmark/nav/pointnav/pointnav_habitat_test.yaml"
    )
    with habitat.config.read_write(config):
        my_value = 5
        # Add things to the config to for the measure
        config.habitat.task.measurements[
            "episode_info_example"
        ] = EpisodeInfoExampleConfig(VALUE=my_value)

        # Now define the config for the sensor
        config.habitat.task.lab_sensors[
            "agent_position_sensor"
        ] = AgentPositionSensorConfig(answer_to_life=42)

        # Add custom actions
        config.habitat.task.actions["STRAFE_LEFT"] = StrafeActionConfig(
            type="StrafeLeft",
            move_amount=0.25,
            noise_amount=0.0,
        )
        config.habitat.task.actions["STRAFE_RIGHT"] = StrafeActionConfig(
            type="StrafeRight",
            move_amount=0.25,
            noise_amount=0.0,
        )
        config.habitat.task.actions["NOISY_STRAFE_LEFT"] = StrafeActionConfig(
            type="StrafeLeft",
            move_amount=0.25,
            noise_amount=0.05,
        )
        config.habitat.task.actions["NOISY_STRAFE_RIGHT"] = StrafeActionConfig(
            type="StrafeRight",
            move_amount=0.25,
            noise_amount=0.05,
        )

    with habitat.Env(config=config) as env:
        print(env.reset()["agent_position"])
        print(env.get_metrics()["episode_info"])
        assert env.get_metrics()["episode_info"]["my_value"] == my_value
        print(env.step("STRAFE_LEFT")["agent_position"])
        print(env.get_metrics()["episode_info"])
        assert "my_value" not in env.get_metrics()["episode_info"]
        env.step("STRAFE_RIGHT")
        env.step("NOISY_STRAFE_LEFT")
        env.step("NOISY_STRAFE_RIGHT")
```

Sources:
- [examples/new_actions.py:108-140]()
- [examples/register_new_sensors_and_measures.py:101-127]()

### 9. Use the Custom Task

Now you can use your custom task in an environment:

```python
    with habitat.Env(config=config) as env:
        print(env.reset()["agent_position"])
        print(env.get_metrics()["episode_info"])
        # After reset my_value should be set
        assert env.get_metrics()["episode_info"]["my_value"] == my_value
        print(env.step("move_forward")["agent_position"])
        print(env.get_metrics()["episode_info"])
        # my_value should only be present at reset, not after step
        assert "my_value" not in env.get_metrics()["episode_info"]
```

Sources:
- [examples/register_new_sensors_and_measures.py:118-127]()
- [examples/new_actions.py:135-140]()

## Custom Task Design Pattern

This sequence diagram shows how the components interact during task execution:

```mermaid
sequenceDiagram
    participant Agent
    participant Env as Habitat Environment
    participant Task as Custom Task
    participant Measurements
    participant Sensors
    participant Actions
    participant Simulator
    
    Agent->>Env: reset()
    Env->>Task: reset(episode)
    Task->>Simulator: Set initial state
    Task->>Measurements: reset_metric()
    Measurements->>Simulator: Get state info
    Task->>Sensors: get_observation()
    Sensors->>Simulator: Get state info
    Sensors-->>Task: Observations
    Task-->>Env: Observations
    Env-->>Agent: Observations
    
    loop Until episode ends
        Agent->>Env: step(action_name)
        Env->>Actions: get_action(action_name)
        Actions->>Actions: step(action_args)
        Actions->>Simulator: Apply action
        Simulator-->>Actions: New state
        Actions-->>Env: Observations
        Env->>Task: step(action_name)
        Task->>Measurements: update_metric()
        Measurements->>Simulator: Get state info
        Measurements-->>Task: Updated metrics
        Task->>Sensors: get_observation()
        Sensors->>Simulator: Get state info
        Sensors-->>Task: New observations
        Task-->>Env: Observations, metrics
        Env-->>Agent: Observations, reward, done, info
    end
```

Sources:
- [habitat-lab/habitat/core/embodied_task.py:165-174]()
- [examples/new_actions.py:80-86]()
- [examples/register_new_sensors_and_measures.py:44-46]()
- [examples/register_new_sensors_and_measures.py:85-88]()

## Advanced Customization

### Using the Registry for Component Management

The registry allows you to register and retrieve task components by name. This is crucial for connecting your YAML configuration to the actual Python classes:

```mermaid
graph TD
    subgraph "Registry System"
        Registry["habitat.registry"]
        TaskReg["Task Registry"]
        MeasureReg["Measure Registry"]
        SensorReg["Sensor Registry"]
        ActionReg["Action Registry"]
        
        Registry --> TaskReg
        Registry --> MeasureReg
        Registry --> SensorReg
        Registry --> ActionReg
        
        TaskReg --> |"@habitat.registry.register_task"| TaskEntry["Task Entry<br>name -> Task class"]
        MeasureReg --> |"@habitat.registry.register_measure"| MeasureEntry["Measure Entry<br>name -> Measure class"]
        SensorReg --> |"@habitat.registry.register_sensor"| SensorEntry["Sensor Entry<br>name -> Sensor class"]
        ActionReg --> |"@habitat.registry.register_task_action"| ActionEntry["Action Entry<br>name -> Action class"]
    end
```

The registry uses decorators to register components:
- `@habitat.registry.register_task(name="TaskName-v0")` for tasks [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py:32-33]()
- `@habitat.registry.register_measure` for measurements [examples/register_new_sensors_and_measures.py:23-24]()
- `@habitat.registry.register_sensor` for sensors [examples/register_new_sensors_and_measures.py:58-59]()
- `@habitat.registry.register_task_action` for actions [examples/new_actions.py:69-70]()

Sources:
- [examples/new_actions.py:69-70]()
- [examples/register_new_sensors_and_measures.py:23-24]()
- [examples/register_new_sensors_and_measures.py:58-59]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py:32-33]()

### Interacting with the Simulator

Custom tasks often need to interact with the simulator directly to:
- Get and set agent states [examples/new_actions.py:40-41]()
- Get object positions and properties
- Detect collisions
- Perform physics simulations

The simulator instance (`self._sim`) is accessible within task, measure, and sensor classes:

```python
# Get the state of the agent
agent_state = sim.get_agent_state() # From _strafe_body helper [examples/new_actions.py:40-41]()

# Set the agent state
sim.set_agent_state(
    final_position,
    [*rotation.vector, rotation.scalar],
    reset_sensors=False,
) # From _strafe_body helper [examples/new_actions.py:60-64]()

# Get the agent's position from a sensor
return self._sim.get_agent_state().position # [examples/register_new_sensors_and_measures.py:88]()

# Set articulated agent base position
self._sim.articulated_agent.base_pos = (
    self._nav_to_info.articulated_agent_start_pos
) # [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py:127-129]()
```

Sources:
- [examples/new_actions.py:40-64]()
- [examples/register_new_sensors_and_measures.py:88]()
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py:127-129]()

## Example: Complete Custom Task

Here's a complete example of a custom task that combines navigation and object picking:

1. Define the task class:
```python
@habitat.registry.register_task(name="NavToObjTask-v0")
class DynNavRLEnv(RearrangeTask):
    _nav_to_info: Optional[NavToInfo]

    def __init__(self, *args, config, dataset=None, **kwargs):
        super().__init__(
            config=config,
            *args,
            dataset=dataset,
            should_place_articulated_agent=False,
            **kwargs,
        )
        self.force_obj_to_idx = None
        self.force_recep_to_name = None
        self._object_in_hand_sample_prob = (
            self._config.object_in_hand_sample_prob
        )
        self._min_start_distance = self._config.min_start_distance
        self._nav_to_info = None

    def reset(self, episode: Episode):
        super().reset(episode, fetch_observations=False)
        self._nav_to_info = self._generate_nav_start_goal(
            episode, force_idx=self.force_obj_to_idx
        )
        self._sim.articulated_agent.base_pos = (
            self._nav_to_info.articulated_agent_start_pos
        )
        self._sim.articulated_agent.base_rot = (
            self._nav_to_info.articulated_agent_start_angle
        )
        if self._nav_to_info.start_hold_obj_idx is not None:
            if self._sim.grasp_mgr.is_grasped:
                raise ValueError(
                    f"Attempting to grasp {self._nav_to_info.start_hold_obj_idx} even though object is already grasped"
                )
            rearrange_logger.debug(
                f"Forcing to grasp object {self._nav_to_info.start_hold_obj_idx}"
            )
            self._sim.grasp_mgr.snap_to_obj(
                self._nav_to_info.start_hold_obj_idx, force=True
            )
        if self._sim.habitat_config.debug_render:
            self._sim.viz_ids["nav_targ_pos"] = self._sim.visualize_position(
                self._nav_to_info.nav_goal_pos,
                self._sim.viz_ids["nav_targ_pos"],
                r=0.2,
            )
        self._sim.maybe_update_articulated_agent()
        return self._get_observations(episode)
```

2. Define measurements:
```python
@habitat.registry.register_measure
class EpisodeInfoExample(habitat.Measure):
    def __init__(self, sim, config, **kwargs: Any):
        self._config = config
        super().__init__()

    def _get_uuid(self, *args: Any, **kwargs: Any) -> str:
        return "episode_info"

    def reset_metric(self, *args: Any, episode, **kwargs: Any):
        self._metric = vars(episode).copy()
        self._metric["my_value"] = self._config.VALUE

    def update_metric(self, *args: Any, episode, action, **kwargs: Any):
        self._metric = vars(episode).copy()
```

3. Define sensors:
```python
@habitat.registry.register_sensor(name="my_supercool_sensor")
class AgentPositionSensor(habitat.Sensor):
    def __init__(self, sim, config, **kwargs: Any):
        super().__init__(config=config)
        self._sim = sim
        print("The answer to life is", self.config.answer_to_life)

    def _get_uuid(self, *args: Any, **kwargs: Any) -> str:
        return "agent_position"

    def _get_sensor_type(self, *args: Any, **kwargs: Any):
        return habitat.SensorTypes.POSITION

    def _get_observation_space(self, *args: Any, **kwargs: Any):
        return spaces.Box(
            low=np.finfo(np.float32).min,
            high=np.finfo(np.float32).max,
            shape=(3,),
            dtype=np.float32,
        )

    def get_observation(
        self, observations, *args: Any, episode, **kwargs: Any
    ):
        return self._sim.get_agent_state().position
```

4. Define actions:
```python
@habitat.registry.register_task_action
class StrafeLeft(SimulatorTaskAction):
    def __init__(self, *args, config, sim, **kwargs):
        super().__init__(*args, config=config, sim=sim, **kwargs)
        self._sim = sim
        self._move_amount = config.move_amount
        self._noise_amount = config.noise_amount

    def _get_uuid(self, *args, **kwargs) -> str:
        return "strafe_left"

    def step(self, *args, **kwargs):
        print(
            f"Calling {self._get_uuid()} d={self._move_amount}m noise={self._noise_amount}"
        )
        _strafe_body(self._sim, self._move_amount, 90, self._noise_amount)
```

5. Define configurations:
```python
@dataclass
class EpisodeInfoExampleConfig(MeasurementConfig):
    type: str = "EpisodeInfoExample"
    VALUE: int = -1

@dataclass
class AgentPositionSensorConfig(LabSensorConfig):
    type: str = "my_supercool_sensor"
    answer_to_life: int = MISSING

@dataclass
class StrafeActionConfig(ActionConfig):
    move_amount: float = 0.0
    noise_amount: float = 0.0
```

6. Use the task:
```python
def main():
    config = habitat.get_config(
        config_path="benchmark/nav/pointnav/pointnav_habitat_test.yaml"
    )
    with habitat.config.read_write(config):
        my_value = 5
        config.habitat.task.measurements[
            "episode_info_example"
        ] = EpisodeInfoExampleConfig(VALUE=my_value)
        config.habitat.task.lab_sensors[
            "agent_position_sensor"
        ] = AgentPositionSensorConfig(answer_to_life=42)
        config.habitat.task.actions["STRAFE_LEFT"] = StrafeActionConfig(
            type="StrafeLeft",
            move_amount=0.25,
            noise_amount=0.0,
        )
        config.habitat.task.actions["STRAFE_RIGHT"] = StrafeActionConfig(
            type="StrafeRight",
            move_amount=0.25,
            noise_amount=0.0,
        )
        config.habitat.task.actions["NOISY_STRAFE_LEFT"] = StrafeActionConfig(
            type="StrafeLeft",
            move_amount=0.25,
            noise_amount=0.05,
        )
        config.habitat.task.actions["NOISY_STRAFE_RIGHT"] = StrafeActionConfig(
            type="StrafeRight",
            move_amount=0.25,
            noise_amount=0.05,
        )

    with habitat.Env(config=config) as env:
        print(env.reset()["agent_position"])
        print(env.get_metrics()["episode_info"])
        assert env.get_metrics()["episode_info"]["my_value"] == my_value
        print(env.step("STRAFE_LEFT")["agent_position"])
        print(env.get_metrics()["episode_info"])
        assert "my_value" not in env.get_metrics()["episode_info"]
        env.step("STRAFE_RIGHT")
        env.step("NOISY_STRAFE_LEFT")
        env.step("NOISY_STRAFE_RIGHT")
```

Sources:
- [habitat-lab/habitat/tasks/rearrange/sub_tasks/nav_to_obj_task.py:32-154]()
- [examples/register_new_sensors_and_measures.py:23-47]()
- [examples/register_new_sensors_and_measures.py:58-88]()
- [examples/new_actions.py:69-86]()
- [examples/register_new_sensors_and_measures.py:49-54]()
- [examples/register_new_sensors_and_measures.py:92-98]()
- [examples/new_actions.py:21-29]()
- [examples/new_actions.py:108-140]()
- [examples/register_new_sensors_and_measures.py:101-127]()

## Tips for Creating Effective Custom Tasks

1. **Start with a similar existing task**: Modify an existing task that's close to what you need before creating one from scratch.
2. **Define clear success criteria**: Ensure your `Success` measurement properly updates its metric and the environment's `max_episode_steps` is set appropriately.
3. **Design informative rewards**: Create reward functions that provide meaningful feedback to guide learning algorithms.
4. **Use appropriate sensors**: Choose sensors that provide the information your agent needs to solve the task.
5. **Test incrementally**: Test each component (task, measurements, sensors, actions) individually before integrating them.
6. **Manage dependencies**: Specify dependencies between measurements using `check_measure_dependencies` [habitat-lab/habitat/core/embodied_task.py:184-196]().
7. **Consider performance**: Optimization is important, especially for physics-based simulations and complex sensors.

Sources:
- [habitat-lab/habitat/core/embodied_task.py:184-196]()

## Common Pitfalls and Solutions

| Pitfall | Solution |
|---------|----------|
| Task doesn't terminate | Ensure your success measurement properly updates its metric and the environment's `max_episode_steps` is set appropriately. |
| Incorrect rewards | Check that your reward measurement correctly depends on other measurements and updates properly. |
| Missing observations | Verify that all sensors are correctly registered and specified in the configuration. |
| Component not found | Ensure all components are properly registered with the registry and have matching names in the configuration. |
| Simulator crashes | Start with simple interactions and gradually add complexity. Check for invalid actions or states. |
| Task initialization issues | Make sure `reset` method initializes all necessary state variables and calls the parent class's `reset`. |

Sources:
- [examples/new_actions.py:108-140]()
- [examples/register_new_sensors_and_measures.py:101-127]()

## Conclusion

Creating custom tasks in Habitat-Lab involves defining a task class, measurements, sensors, actions, and configurations. By following the patterns and examples in this guide, you can create tasks tailored to your specific research needs. Remember to leverage the registry system for component management and use the simulator API for accessing the state of the environment.

---

# Page: Datasets and Episode Generation

# Datasets and Episode Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DATASETS.md](DATASETS.md)
- [DETAILS.md](DETAILS.md)
- [examples/vln_benchmark.py](examples/vln_benchmark.py)
- [examples/vln_reference_path_follower_example.py](examples/vln_reference_path_follower_example.py)
- [habitat-hitl/habitat_hitl/environment/episode_helper.py](habitat-hitl/habitat_hitl/environment/episode_helper.py)
- [habitat-lab/habitat/core/dataset.py](habitat-lab/habitat/core/dataset.py)
- [test/test_object_nav_task.py](test/test_object_nav_task.py)

</details>



This page provides a high-level overview of how Habitat-Lab handles datasets and episode generation. It covers the fundamental dataset formats, how they are loaded, and the mechanisms for procedurally generating episodes, particularly for rearrangement tasks. Detailed explanations and specific implementations are delegated to child pages.

## Dataset Classes and Loaders

Habitat-Lab defines core abstractions for datasets and episodes to facilitate various embodied agent tasks. The `habitat.core.dataset.Dataset` class [habitat-lab/habitat/core/dataset.py:111-112]() serves as the base for dataset specifications, managing a collection of `habitat.core.dataset.Episode` objects [habitat-lab/habitat/core/dataset.py:58-62](). An `Episode` encapsulates a single task instance, including the agent's initial position and rotation, the scene ID, and task-specific information like goal positions or reference paths [habitat-lab/habitat/core/dataset.py:58-82]().

The `Dataset` class provides utilities for filtering episodes by scene, retrieving specific episodes by index, and iterating through them [habitat-lab/habitat/core/dataset.py:163-192](). It also includes methods for extracting scene names from paths and building content scene filters [habitat-lab/habitat/core/dataset.py:117-151]().

Habitat-Lab supports various scene datasets like ReplicaCAD, HM3D, Gibson, and MatterPort3D, as well as task-specific datasets for PointNav, ObjectNav, Rearrange Pick, EQA, and VLN [DATASETS.md:4-34](). These datasets are typically stored in a `data/` folder with a specific structure [DATASETS.md:1-1]().

For details on the core abstractions and how different dataset types are serialized and loaded, see [Dataset Classes and Loaders](#5.1).

### Dataset Class Hierarchy

```mermaid
graph TD
    A[habitat.core.dataset.Dataset] --> B[habitat.datasets.pointnav.pointnav_dataset.PointNavDatasetV1]
    A --> C[habitat.datasets.object_nav.object_nav_dataset.ObjectNavDatasetV1]
    A --> D[habitat.datasets.rearrange.rearrange_dataset.RearrangeDatasetV0]
    A --> E[habitat.datasets.vln.vln_dataset.VLNDatasetV1]
    A --> F[habitat.datasets.eqa.eqa_dataset.EQADatasetV1]

    subgraph Core Abstractions
        A
        G[habitat.core.dataset.Episode]
        H[habitat.core.dataset.BaseEpisode]
    end

    G --> H
    A -- "manages" --> G
```
Sources:
- [habitat-lab/habitat/core/dataset.py:111-112]()
- [habitat-lab/habitat/core/dataset.py:58-62]()
- [habitat-lab/habitat/core/dataset.py:58-82]()
- [habitat-lab/habitat/core/dataset.py:163-192]()
- [habitat-lab/habitat/core/dataset.py:117-151]()

### Dataset Loading and Configuration

Datasets are loaded using `habitat.make_dataset` [test/test_object_nav_task.py:56-57](), which takes a dataset ID and a configuration object. The configuration specifies parameters such as the dataset type, split (e.g., "train", "val"), and `content_scenes` for partial loading [test/test_object_nav_task.py:80-82](). This allows for efficient loading of subsets of scenes, which is useful for distributed training or specific evaluation scenarios [test/test_object_nav_task.py:86-91]().

The `EpisodeHelper` class [habitat-hitl/habitat_hitl/environment/episode_helper.py:13-14]() provides utilities for managing episode iteration within an environment, allowing users to set the next episode by index or ID [habitat-hitl/habitat_hitl/environment/episode_helper.py:36-48]().

```mermaid
graph TD
    User["User/Training Script"] --> GetConfig["get_config(config_file)"]
    GetConfig --> DatasetConfig["habitat.dataset.config"]
    DatasetConfig --> MakeDataset["habitat.make_dataset(id_dataset, config)"]
    MakeDataset --> HabitatDataset["habitat.Dataset"]
    HabitatDataset -- "contains" --> Episodes["List<habitat.core.dataset.Episode>"]
    HabitatDataset -- "provides" --> SceneIDs["scene_ids"]
    HabitatDataset -- "provides" --> GetSceneEpisodes["get_scene_episodes(scene_id)"]
    HabitatDataset -- "provides" --> GetEpisodeIterator["get_episode_iterator()"]

    subgraph Episode Management
        Env["habitat.Env"]
        Env -- "uses" --> EpisodeHelper["habitat_hitl.environment.episode_helper.EpisodeHelper"]
        EpisodeHelper -- "manages" --> EpisodeIterator["habitat.core.dataset.EpisodeIterator"]
        EpisodeIterator -- "provides" --> CurrentEpisode["current_episode"]
        EpisodeHelper -- "set_next_episode_by_index(idx)" --> EpisodeIterator
        EpisodeHelper -- "set_next_episode_by_id(id)" --> EpisodeIterator
    end

    HabitatDataset --> Env
```
Sources:
- [test/test_object_nav_task.py:56-57]()
- [test/test_object_nav_task.py:80-82]()
- [test/test_object_nav_task.py:86-91]()
- [habitat-hitl/habitat_hitl/environment/episode_helper.py:13-14]()
- [habitat-hitl/habitat_hitl/environment/episode_helper.py:36-48]()

## Rearrange Episode Generator

The `RearrangeEpisodeGenerator` is a key component for creating episodes for rearrangement tasks. Instead of relying on pre-recorded episodes, this generator procedurally creates new task instances by sampling objects, target locations, and scene configurations. This allows for a vast and diverse set of training and evaluation scenarios without the need for manually authored datasets.

The generator leverages various samplers for objects, targets, and scenes, and uses configuration files to define the rules and constraints for episode generation. This includes specifying valid receptacles for objects, object categories, and other task-specific parameters.

For a detailed understanding of the `RearrangeEpisodeGenerator`, its samplers, and configuration options, see [Rearrange Episode Generator](#5.2).

## Asset Processing Scripts

Habitat-Lab provides a suite of scripts under `scripts/habitat_dataset_processing` to prepare 3D assets for use within the simulation environment. This pipeline handles tasks such as decimating high-polygon models to optimize performance, packaging assets into efficient formats, and generating necessary metadata. These scripts are crucial for converting raw 3D data into a format that Habitat-Sim can efficiently render and interact with.

Beyond the main processing pipeline, other scripts in the repository assist with various data-related tasks, ensuring that assets are correctly integrated and optimized for different tasks and simulations.

For more information on the asset processing pipeline and other utility scripts, see [Asset Processing Scripts](#5.3).

Sources:
- [DATASETS.md:1-34]()

---

# Page: Dataset Classes and Loaders

# Dataset Classes and Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-hitl/habitat_hitl/__init__.py](habitat-hitl/habitat_hitl/__init__.py)
- [habitat-hitl/habitat_hitl/environment/episode_helper.py](habitat-hitl/habitat_hitl/environment/episode_helper.py)
- [habitat-hitl/test/config/base_test_cfg.yaml](habitat-hitl/test/config/base_test_cfg.yaml)
- [habitat-hitl/test/config/experiment/smoke_test.yaml](habitat-hitl/test/config/experiment/smoke_test.yaml)
- [habitat-hitl/test/test_example_apps.py](habitat-hitl/test/test_example_apps.py)
- [habitat-hitl/test/test_main.py](habitat-hitl/test/test_main.py)
- [habitat-lab/habitat/core/dataset.py](habitat-lab/habitat/core/dataset.py)
- [habitat-lab/habitat/datasets/pointnav/pointnav_dataset.py](habitat-lab/habitat/datasets/pointnav/pointnav_dataset.py)
- [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py](habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py)
- [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py](habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py)
- [test/test_dataset.py](test/test_dataset.py)
- [test/test_kinematic_relationship_manager.py](test/test_kinematic_relationship_manager.py)

</details>



This page details the core abstractions for datasets and episodes within Habitat-Lab, focusing on how PointNav and Rearrangement datasets are structured and loaded. It covers the `Dataset` and `Episode` base classes, their specialized implementations for different tasks, and the serialization/deserialization mechanisms.

## Core Dataset and Episode Abstractions

At the heart of Habitat's data management are the `Dataset` and `Episode` classes, defined in `habitat-lab/habitat/core/dataset.py` [habitat-lab/habitat/core/dataset.py:111-114](). These classes provide a generic framework for defining and loading task-specific data.

### `BaseEpisode` and `Episode`

The `BaseEpisode` class [habitat-lab/habitat/core/dataset.py:42-54]() serves as a minimal representation of an episode, containing only an `episode_id` and `scene_id`. This is useful for scenarios where only identification is needed, saving memory and processing time.

The `Episode` class [habitat-lab/habitat/core/dataset.py:57-83]() extends `BaseEpisode` with crucial information required to initialize an agent within a scene. This includes:
*   `episode_id`: A unique identifier for the episode.
*   `scene_id`: The identifier of the scene in which the episode takes place.
*   `scene_dataset_config`: Path to the scene dataset configuration file.
*   `additional_obj_config_paths`: A list of paths to additional object configuration files.
*   `start_position`: The agent's initial Cartesian coordinates `(x, y, z)`.
*   `start_rotation`: The agent's initial orientation as a unit quaternion `(x, y, z, w)`.
*   `info`: An optional dictionary for additional episode-specific information.
*   `_shortest_path_cache`: A transient attribute used for caching shortest path computations, which is not serialized [habitat-lab/habitat/core/dataset.py:84-106]().

### `Dataset` Class

The `Dataset` class [habitat-lab/habitat/core/dataset.py:111-114]() is a generic container for a list of `Episode` objects. It provides several utility methods for managing and querying episodes:
*   `scene_from_scene_path(scene_path: str)`: Extracts the scene name from a given path [habitat-lab/habitat/core/dataset.py:116-123]().
*   `get_scenes_to_load(config: "DictConfig")`: Returns a list of scene names that would be loaded based on the provided configuration [habitat-lab/habitat/core/dataset.py:125-136]().
*   `build_content_scenes_filter(config)`: Creates a filter function to select episodes based on the `content_scenes` field in the configuration [habitat-lab/habitat/core/dataset.py:138-151]().
*   `num_episodes`: Returns the total number of episodes in the dataset [habitat-lab/habitat/core/dataset.py:154-157]().
*   `scene_ids`: Returns a sorted list of unique scene IDs present in the dataset [habitat-lab/habitat/core/dataset.py:159-162]().
*   `get_scene_episodes(scene_id: str)`: Retrieves all episodes associated with a specific `scene_id` [habitat-lab/habitat/core/dataset.py:164-171]().
*   `get_episodes(indexes: List[int])`: Retrieves episodes by their indices [habitat-lab/habitat/core/dataset.py:173-178]().
*   `get_episode_iterator(*args: Any, **kwargs: Any)`: Returns an iterator over the episodes, with options for cycling and sampling [habitat-lab/habitat/core/dataset.py:180-192](). The `test_dataset.py` file contains various tests for these methods, including `test_scene_ids` [test/test_dataset.py:30-33](), `test_get_scene_episodes` [test/test_dataset.py:36-43](), `test_filter_episodes` [test/test_dataset.py:46-54](), `test_get_splits_even_split_possible` [test/test_dataset.py:57-62](), and `test_sample_episodes` [test/test_dataset.py:183-201]().

```mermaid
graph TD
    A[BaseEpisode] --> B[Episode]
    B --> C[Dataset]
    C -- "contains 0 to N" --> B
    C -- "manages" --> D[EpisodeIterator]

    subgraph "Episode Attributes"
        B -- "episode_id: str" --> E[Unique Identifier]
        B -- "scene_id: str" --> F[Scene Identifier]
        B -- "start_position: List[float]" --> G[Agent Start Position]
        B -- "start_rotation: List[float]" --> H[Agent Start Rotation]
        B -- "scene_dataset_config: str" --> I[Scene Config Path]
        B -- "additional_obj_config_paths: List[str]" --> J[Extra Object Configs]
        B -- "info: Optional[Dict[str, Any]]" --> K[Additional Info]
    end

    subgraph "Dataset Methods"
        C -- "get_scenes_to_load()" --> L[List Scene Names]
        C -- "build_content_scenes_filter()" --> M[Filter Function]
        C -- "get_scene_episodes(scene_id)" --> N[Episodes for Scene]
        C -- "get_episode_iterator()" --> D
    end
```
**Diagram 1: Core Dataset and Episode Abstractions**
Sources: [habitat-lab/habitat/core/dataset.py:42-192]()

## PointNav Dataset (`PointNavDatasetV1`)

The `PointNavDatasetV1` class [habitat-lab/habitat/datasets/pointnav/pointnav_dataset.py:30-34]() is a specialized implementation of `Dataset` for Point Navigation tasks. It primarily deals with `NavigationEpisode` objects, which extend the base `Episode` with navigation-specific information like goals and shortest paths.

Key features of `PointNavDatasetV1`:
*   **Episode Type**: It uses `NavigationEpisode` [habitat-lab/habitat/datasets/pointnav/pointnav_dataset.py:34](), which includes `NavigationGoal` and `ShortestPathPoint` objects [habitat-lab/habitat/datasets/pointnav/pointnav_dataset.py:161-177]().
*   **File Loading**: It supports loading episodes from `.json.gz` files [habitat-lab/habitat/datasets/pointnav/pointnav_dataset.py:105-106]().
*   **Scene-specific Files**: It can load episodes from a main dataset file and then augment them with episodes from individual scene-specific files, if they exist [habitat-lab/habitat/datasets/pointnav/pointnav_dataset.py:118-139]().
*   **Path Prefix Handling**: It handles `DEFAULT_SCENE_PATH_PREFIX` to correctly resolve scene IDs [habitat-lab/habitat/datasets/pointnav/pointnav_dataset.py:164-169]().

```mermaid
graph TD
    A[Dataset] <|-- B[PointNavDatasetV1]
    B -- "loads" --> C[NavigationEpisode]
    C -- "contains" --> D[NavigationGoal]
    C -- "contains" --> E[ShortestPathPoint]

    subgraph "PointNavDatasetV1 Methods"
        B -- "check_config_paths_exist(config)" --> F[Verify Paths]
        B -- "get_scenes_to_load(config)" --> G[List Scenes]
        B -- "_load_from_file(fname, scenes_dir)" --> H[Load JSON.GZ]
        B -- "from_json(json_str, scenes_dir)" --> I[Deserialize JSON]
    end
```
**Diagram 2: PointNav Dataset Structure**
Sources: [habitat-lab/habitat/datasets/pointnav/pointnav_dataset.py:30-177]()

## Rearrangement Dataset (`RearrangeDatasetV0`)

The `RearrangeDatasetV0` class [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py:46-47]() is designed for object rearrangement tasks. It extends `PointNavDatasetV1` and uses `RearrangeEpisode` objects, which contain extensive information about objects, their states, and relationships within the scene.

### `RearrangeEpisode`

The `RearrangeEpisode` class [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py:23-43]() adds several key properties to the base `Episode` to support complex rearrangement tasks:
*   `ao_states`: A dictionary mapping `ArticulatedObject` instance handles to their link states (`{instance_handle -> {link_index, state}}`) [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py:36]().
*   `rigid_objs`: A list of rigid objects to be added to the scene, each specified by its handle and initial transform (`(handle, transform)`) [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py:37]().
*   `targets`: A dictionary mapping object instance names to their target transforms for placement (`{instance_name -> target_transform}`) [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py:38]().
*   `markers`: A list of dictionaries describing points of interest (e.g., grasp points), including their name, type, parameters, and associated object/link [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py:39]().
*   `target_receptacles`: A list of tuples `(receptacle_name, link_index)` indicating where target objects should be placed [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py:40]().
*   `goal_receptacles`: Similar to `target_receptacles`, but for goal objects [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py:41]().
*   `name_to_receptacle`: A mapping from managed object instance handles to the unique names of the receptacles containing them [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py:42]().

### Serialization and Deserialization

`RearrangeDatasetV0` implements custom serialization (`to_binary` [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py:78-156]()) and deserialization (`from_binary` [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py:158-176]()) methods to efficiently store and retrieve complex episode data. These methods convert string-based identifiers (like object names) into integer indices for compact storage and then back to strings upon loading. This process involves:
1.  **`to_binary()`**:
    *   Iterates through all episodes.
    *   Converts object names, receptacle names, and marker names/types into integer indices using a `name_to_idx` mapping [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py:97-143]().
    *   Stores all unique transforms in a single `all_transforms` array [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py:104-107]().
    *   Returns a dictionary containing `all_transforms`, `idx_to_name` (the reverse mapping for deserialization), and a list of processed episode data (`all_eps`) [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py:153-156]().
2.  **`from_binary()`**:
    *   Reconstructs episode data using the `all_transforms` and `idx_to_name` mappings [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py:164-176]().

This binary serialization is crucial for performance, especially with large datasets containing many objects and complex relationships.

```mermaid
graph TD
    A[PointNavDatasetV1] <|-- B[RearrangeDatasetV0]
    B -- "loads" --> C[RearrangeEpisode]

    subgraph "RearrangeEpisode Attributes"
        C -- "ao_states: Dict[str, Dict[int, float]]" --> D[Articulated Object States]
        C -- "rigid_objs: List[Tuple[str, np.ndarray]]" --> E[Rigid Objects (handle, transform)]
        C -- "targets: Dict[str, np.ndarray]" --> F[Object Target Locations]
        C -- "markers: List[Dict[str, Any]]" --> G[Points of Interest]
        C -- "target_receptacles: List[Tuple[str, int]]" --> H[Target Receptacle Info]
        C -- "goal_receptacles: List[Tuple[str, int]]" --> I[Goal Receptacle Info]
        C -- "name_to_receptacle: Dict[str, str]" --> J[Object to Receptacle Mapping]
    end

    subgraph "RearrangeDatasetV0 Methods"
        B -- "to_binary()" --> K[Serialize to Dict]
        B -- "from_binary(data_dict)" --> L[Deserialize from Dict]
        K -- "uses" --> M[name_to_idx mapping]
        L -- "uses" --> N[idx_to_name mapping]
    end
```
**Diagram 3: Rearrangement Dataset Structure and Serialization**
Sources: [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py:23-176]()

## Kinematic Relationship Manager

The `KinematicRelationshipManager` [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:157-162]() is a singleton class instantiated with the simulator. It tracks and applies kinematic relationships between objects, ensuring that when a parent object moves, its children move accordingly. This is particularly relevant for rearrangement tasks where objects might be placed on or inside other objects (e.g., a cup on a table).

The core component of the manager is the `RelationshipGraph` [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:29-36](), which uses bi-directional dictionaries to represent parent-child relationships:
*   `obj_to_children`: Maps a parent object ID to a list of its children object IDs [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:31]().
*   `obj_to_parents`: Maps a child object ID to its single parent object ID [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:33]().
*   `relation_types`: Stores the type of relationship (e.g., "on", "in") between a parent-child pair [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:35]().

Key methods of `RelationshipGraph`:
*   `add_relation(parent: int, child: int, rel_type: str)`: Establishes a new parent-child relationship [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:38-62](). It handles cases where a child already has a parent, logging warnings and updating the relationship.
*   `remove_relation(parent: int, child: int)`: Removes a specific parent-child relationship [habitat-lab/habitat/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:64-80]().
*   `remove_obj_relations(obj: int, parents_only: bool = False)`: Removes all relationships involving a given object, either as a parent or a child [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:82-99]().
*   `get_root_parents()`: Identifies objects that are parents but have no parents themselves [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:101-112]().
*   `get_human_readable_relationship_forest(sim: habitat_sim.Simulator, do_print: bool = False)`: Provides a human-readable representation of the relationship graph, using object names instead of IDs [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:114-154]().

The `KinematicRelationshipManager` uses this graph to:
*   `initialize_from_obj_to_rec_pairs()`: Populates the graph based on initial object-to-receptacle mappings [test/test_kinematic_relationship_manager.py:75]().
*   `apply_relations()`: Propagates transformations from parent objects to their children, ensuring kinematic consistency [test/test_kinematic_relationship_manager.py:105]().
*   `update_snapshots()`: Updates the stored state of objects after transformations [test/test_kinematic_relationship_manager.py:145]().

The `test_kinematic_relationship_manager` [test/test_kinematic_relationship_manager.py:25-171]() demonstrates the functionality of this manager, including adding and removing relationships and verifying that transformations are correctly applied.

```mermaid
graph TD
    A[KinematicRelationshipManager] -- "manages" --> B[RelationshipGraph]
    B -- "stores" --> C[obj_to_children: Dict[int, List[int]]]
    B -- "stores" --> D[obj_to_parents: Dict[int, int]]
    B -- "stores" --> E[relation_types: Dict[Tuple[int, int], str]]

    subgraph "RelationshipGraph Methods"
        B -- "add_relation(parent, child, type)" --> F[Add Relationship]
        B -- "remove_relation(parent, child)" --> G[Remove Relationship]
        B -- "remove_obj_relations(obj, parents_only)" --> H[Remove All Object Relations]
        B -- "get_root_parents()" --> I[Identify Root Objects]
        B -- "get_human_readable_relationship_forest(sim)" --> J[Human-Readable Graph]
    end

    subgraph "KinematicRelationshipManager Actions"
        A -- "initialize_from_obj_to_rec_pairs()" --> B
        A -- "apply_relations()" --> K[Propagate Transforms]
        A -- "update_snapshots()" --> L[Update Object States]
    end
```
**Diagram 4: Kinematic Relationship Manager**
Sources: [habitat-lab/habitat/sims/habitat_simulator/kinematic_relationship_manager.py:29-162](), [test/test_kinematic_relationship_manager.py:75-145]()

---

# Page: Rearrange Episode Generator

# Rearrange Episode Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-lab/habitat/datasets/rearrange/configs/hssd_ycb_multi_goal.yaml](habitat-lab/habitat/datasets/rearrange/configs/hssd_ycb_multi_goal.yaml)
- [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py](habitat-lab/habitat/datasets/rearrange/navmesh_utils.py)
- [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py](habitat-lab/habitat/datasets/rearrange/rearrange_generator.py)
- [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py](habitat-lab/habitat/datasets/rearrange/run_episode_generator.py)
- [habitat-lab/habitat/datasets/rearrange/samplers/__init__.py](habitat-lab/habitat/datasets/rearrange/samplers/__init__.py)
- [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py](habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py)
- [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py](habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py)
- [habitat-lab/habitat/datasets/rearrange/samplers/scene_sampler.py](habitat-lab/habitat/datasets/rearrange/samplers/scene_sampler.py)
- [habitat-lab/habitat/sims/habitat_simulator/actions.py](habitat-lab/habitat/sims/habitat_simulator/actions.py)
- [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py](habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py)
- [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py](habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py)
- [habitat-lab/habitat/tasks/rearrange/social_nav/oracle_social_nav_actions.py](habitat-lab/habitat/tasks/rearrange/social_nav/oracle_social_nav_actions.py)
- [scripts/hab2_bench/assert_bench.py](scripts/hab2_bench/assert_bench.py)
- [test/test_debug_visualizer.py](test/test_debug_visualizer.py)
- [test/test_rearrange_task.py](test/test_rearrange_task.py)
- [test/test_sim_utils.py](test/test_sim_utils.py)

</details>



The `RearrangeEpisodeGenerator` is a core component in Habitat-Lab responsible for procedurally generating episodes for rearrangement tasks. It allows researchers to define complex task setups by specifying scenes, objects, and target receptacles, and then automatically generates a large number of diverse episodes based on these specifications. This page details its implementation, data flow, key classes, and configuration options.

## Purpose and Scope

The primary purpose of the `RearrangeEpisodeGenerator` is to create `RearrangeEpisode` instances [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py](), which are then used by the `RearrangeDatasetV0` [habitat-lab/habitat/datasets/rearrange/rearrange_dataset.py]() to define the initial state and goals of rearrangement tasks. This generator provides a flexible and configurable way to:
*   Select scenes from a dataset.
*   Sample objects to be placed in the scene.
*   Determine valid placement locations (receptacles) for these objects.
*   Define target locations for objects, enabling pick-and-place tasks.
*   Ensure navigability and reachability for the agent within the generated episode.

The generator leverages Habitat-Sim's physics and navigation capabilities to ensure physically plausible and solvable episodes.

## Core Components and Data Flow

The `RearrangeEpisodeGenerator` [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:53-114]() orchestrates several samplers and utilities to construct an episode.

### Initialization

Upon initialization, the generator performs the following steps:
1.  **Configuration Loading**: It loads a `RearrangeEpisodeGeneratorConfig` [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py:45-156]() which defines the various sets of scenes, objects, and receptacles, as well as parameters for the samplers.
2.  **Simulator Initialization**: A `habitat_sim.Simulator` instance is created with an empty scene and the specified `SceneDataset` [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:99-101](). This simulator is reused across episode generations for efficiency.
3.  **Resource Set Extraction**: It extracts and validates scene, object, and receptacle sets from the configuration [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:115-173](). These sets are lists of handles (e.g., scene IDs, object template handles) that match inclusion/exclusion criteria defined in the config.
4.  **Sampler Setup**: It initializes various samplers:
    *   `SceneSampler` [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:106]()
    *   `ObjectSampler` [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:106]()
    *   `ArticulatedObjectStateSampler` [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:107]()

### Episode Generation Process

The `generate_episodes` method [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:200-200]() is the main entry point for creating episodes. For each episode, it follows these steps:

1.  **Scene Sampling**: A scene is sampled using the configured `SceneSampler` [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:210-210](). The simulator is then updated to load this scene.
2.  **Articulated Object State Sampling**: If the scene contains articulated objects (e.g., cabinets, doors), their initial joint states are sampled by the `ArticulatedObjectStateSampler` [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:213-213]().
3.  **Receptacle Discovery**: All potential `Receptacle` instances within the current scene are discovered and tracked [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:216-216]().
4.  **Object Placement**: For each `ObjectSampler` defined in the configuration:
    *   It determines the number of objects to sample for the current episode [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:223-223]().
    *   It iteratively attempts to place objects:
        *   An object template is sampled from the `ObjectSampler`'s object set [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:170-170]().
        *   A `Receptacle` is sampled from the `ObjectSampler`'s allowed receptacle sets [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:99-114]().
        *   A valid placement pose (position and orientation) is sampled within the chosen receptacle [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:200-200](). This involves checking for collisions and navigability.
        *   The object is added to the simulator at the sampled pose [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:209-209]().
5.  **Target Object Selection and Placement**: One of the placed objects is designated as the "target object" [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:240-240](). A target receptacle is then sampled, and a target pose for the object is determined within it [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:242-242]().
6.  **Agent Start Position Sampling**: A valid starting position for the agent is sampled, ensuring it's navigable and can reach the initial object and target locations [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:245-245]().
7.  **Episode Construction**: A `RearrangeEpisode` object is constructed with all the sampled information (scene, initial object states, target object, target location, agent start state) [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:250-250]().
8.  **Debug Visualization (Optional)**: If enabled, debug images or videos are generated to visualize the episode setup [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:253-253]().

### Data Flow Diagram

```mermaid
graph TD
    A[RearrangeEpisodeGeneratorConfig] --> B{RearrangeEpisodeGenerator.init()};
    B --> C[Initialize Simulator];
    B --> D[Extract Scene, Object, Receptacle Sets];
    B --> E[Initialize Samplers];

    E -- SceneSampler --> F[Sample Scene];
    F --> G[Load Scene in Simulator];
    G --> H[ArticulatedObjectStateSampler.sample_states()];
    H --> I[Find Receptacles in Scene];

    I --> J{For each ObjectSampler};
    J --> K[Determine num_objects];
    K --> L{For each object to place};
    L --> M[ObjectSampler.sample_object_and_receptacle()];
    M --> N[ObjectSampler.sample_placement()];
    N --> O[Add Object to Simulator];
    L --> L;
    J --> J;

    O --> P[Select Target Object];
    P --> Q[Sample Target Receptacle and Pose];
    Q --> R[Sample Agent Start Position];
    R --> S[Construct RearrangeEpisode];
    S --> T[Debug Visualization (Optional)];
    T --> U[Return Episode];
```

Sources:
*   [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:53-114]()
*   [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:200-253]()
*   [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py:45-156]()
*   [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:99-114]()
*   [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:170-170]()
*   [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:200-200]()
*   [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:209-209]()

## Key Classes and Functions

### `RearrangeEpisodeGenerator`

The main class for episode generation [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:53-114]().

*   `__init__(self, cfg, debug_visualization, limit_scene_set, num_episodes)`: Initializes the generator, sets up the simulator, and configures samplers based on the provided `cfg` [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:71-114]().
*   `_get_resource_sets()`: Populates internal dictionaries (`_scene_sets`, `_obj_sets`, `_receptacle_sets`) by culling available resources from the `SceneDataset` based on inclusion/exclusion substrings defined in the config [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:115-173]().
*   `_get_scene_sampler(num_episodes)`: Initializes the `SceneSampler` based on the `cfg.scene_sampler` type (e.g., "single", "subset", "scene_balanced") [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:175-198]().
*   `_get_obj_samplers()`: Initializes a list of `ObjectSampler` instances based on `cfg.object_samplers` [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:300-300]().
*   `_get_ao_state_samplers()`: Initializes `ArticulatedObjectStateSampler` instances for sampling joint states of articulated objects [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:319-319]().
*   `generate_episodes(num_episodes)`: The primary method to generate a specified number of `RearrangeEpisode` objects [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:200-200]().

Sources:
*   [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:53-114]()
*   [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:115-173]()
*   [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:175-198]()
*   [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:200-200]()
*   [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:300-300]()
*   [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:319-319]()

### Samplers

The generator relies on several specialized sampler classes:

#### `SceneSampler`

Responsible for selecting a scene for an episode.
*   `SingleSceneSampler` [habitat-lab/habitat/datasets/rearrange/samplers/scene_sampler.py:19-19](): Always returns the same specified scene.
*   `SubsetSceneSampler` [habitat-lab/habitat/datasets/rearrange/samplers/scene_sampler.py:39-39](): Samples a scene uniformly from a predefined subset of scenes.
*   `BalancedSceneSampler` [habitat-lab/habitat/datasets/rearrange/samplers/scene_sampler.py:59-59](): Distributes episodes evenly across a set of scenes, generating all episodes for one scene consecutively.

Sources:
*   [habitat-lab/habitat/datasets/rearrange/samplers/scene_sampler.py:19-19]()
*   [habitat-lab/habitat/datasets/rearrange/samplers/scene_sampler.py:39-39]()
*   [habitat-lab/habitat/datasets/rearrange/samplers/scene_sampler.py:59-59]()

#### `ObjectSampler`

Handles the selection of objects and their placement within receptacles.
*   `__init__(self, object_set, allowed_recep_set_names, ...)`: Configures the sampler with a list of object handles, allowed receptacle set names, and various placement parameters like orientation sampling, navigability constraints, and translation offsets [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:36-87]().
*   `sample_object_and_receptacle(self, sim, recep_tracker, ...)`: Selects an object from `object_set` and a `Receptacle` from `allowed_recep_set_names` [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:168-168]().
*   `sample_placement(self, sim, obj_template, receptacle, ...)`: Attempts to find a valid pose for the sampled object within the chosen receptacle. This involves:
    *   Sampling a local point within the receptacle [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:88-90]().
    *   Transforming it to global coordinates [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:121-129]().
    *   Applying an upward offset (`_translation_up_offset`) [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:200-200]().
    *   Snapping the object down to a stable surface using `sutils.snap_down` [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:33-33]().
    *   Checking for collisions with other objects [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:212-212]().
    *   Optionally checking for navigability to the placed object using `is_accessible` [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py:150-150]() and `unoccluded_navmesh_snap` [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py:95-95]().

Sources:
*   [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:36-87]()
*   [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:168-168]()
*   [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:200-200]()
*   [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py:212-212]()
*   [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py:95-95]()
*   [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py:150-150]()
*   [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:33-33]()
*   [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:88-90]()
*   [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:121-129]()

#### `ArticulatedObjectStateSampler`

Samples joint states for articulated objects in the scene.
*   `__init__(self, ao_set_names, ao_state_sets)`: Configures the sampler with articulated object set names and state sets [habitat-lab/habitat/datasets/rearrange/samplers/ao_state_sampler.py:20-20]().
*   `sample_states(self, sim)`: Iterates through articulated objects in the scene and applies sampled joint states based on the configuration [habitat-lab/habitat/datasets/rearrange/samplers/ao_state_sampler.py:40-40]().

Sources:
*   [habitat-lab/habitat/datasets/rearrange/samplers/ao_state_sampler.py:20-20]()
*   [habitat-lab/habitat/datasets/rearrange/samplers/ao_state_sampler.py:40-40]()

### Receptacles

`Receptacle` [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:30-72]() objects define volumes or surfaces where objects can be placed. They are typically defined in `SceneDataset` metadata (e.g., `object_config.json`, `ao_config.json`, `stage_config.json`).

*   `Receptacle(name, parent_object_handle, parent_link, up)`: Base class for receptacles, storing its name, parent object/link, and local "up" direction [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:30-72]().
*   `sample_uniform_local(sample_region_scale)`: Abstract method to sample a point within the receptacle's local space [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:88-90]().
*   `get_global_transform(sim)`: Returns the global transformation matrix of the receptacle based on its parent object/link [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:97-119]().
*   `sample_uniform_global(sim, sample_region_scale)`: Samples a point in local space and transforms it to global space [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:121-129]().
*   `ReceptacleTracker`: Manages and filters `Receptacle` instances in a scene based on `ReceptacleSet` definitions [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:1000-1000]().
*   `find_receptacles(sim)`: Utility function to discover all receptacles in the current simulator scene [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:980-980]().

Sources:
*   [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:30-72]()
*   [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:88-90]()
*   [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:97-119]()
*   [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:121-129]()
*   [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:980-980]()
*   [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:1000-1000]()

### Utilities

*   `sim_utilities.py`: Provides various helper functions for interacting with the simulator, such as `sutils.snap_down` for placing objects on surfaces [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:33-33](), `sutils.get_bb_for_object_id` for bounding box information [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:55-88](), and `sutils.size_regularized_object_distance` for calculating surface-to-surface distances [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:164-170]().
*   `navmesh_utils.py`: Contains functions for navmesh interaction, including `is_accessible` [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py:150-150]() to check if a point is reachable by the agent, and `unoccluded_navmesh_snap` [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py:95-95]() for finding unoccluded navmesh points.
*   `debug_visualizer.py`: Used for rendering debug information (e.g., object bounding boxes, sampled points) during episode generation [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:1-778]().

Sources:
*   [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:33-33]()
*   [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:55-88]()
*   [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:164-170]()
*   [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py:95-95]()
*   [habitat-lab/habitat/datasets/rearrange/navmesh_utils.py:150-150]()
*   [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:1-778]()

## Configuration

The behavior of the `RearrangeEpisodeGenerator` is controlled by the `RearrangeEpisodeGeneratorConfig` [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py:45-156](). This `DictConfig` defines various parameters for scene, object, and receptacle sampling.

### `RearrangeEpisodeGeneratorConfig` Structure

```yaml
# habitat-lab/habitat/datasets/rearrange/configs/hssd_ycb_multi_goal.yaml
min_dist_from_start_to_goal: 0.5
gpu_device_id: 0
dataset_path: "data/replica_cad/replicaCAD.scene_dataset_config.json"
additional_object_paths: ["data/objects/ycb/"]
correct_unstable_results: True

scene_sets:
  - name: "any"
    included_substrings: [""]
    excluded_substrings: []
    comment: "The empty substring acts like a wildcard, selecting all scenes."

object_sets:
  - name: "any"
    included_substrings: [""]
    excluded_substrings: []
    comment: "The empty substring acts like a wildcard, selecting all objects."

receptacle_sets:
  - name: "any"
    included_object_substrings: [""]
    excluded_object_substrings: []
    included_receptacle_substrings: [""]
    excluded_receptacle_substrings: []
    comment: "The empty substrings act like wildcards, selecting all receptacles for all objects."

scene_sampler:
  type: "single" # or "subset", "scene_balanced"
  params:
    scene: "v3_sc1_staging_00" # if type "single"
    # scene_sets: ["set_name"] # if type "subset" or "scene_balanced"

max_objects_per_receptacle: [] # e.g., ["receptacle_aabb_Chr1_Top1_frl_apartment_chair_01", 2]

object_samplers:
  - name: "any_one"
    type: "uniform"
    params:
      object_sets: ["any"]
      receptacle_sets: ["any"]
      num_samples: [1, 1] # [min, max]
      orientation_sampling: "up" # "none", "up", "all"
      nav_to_min_distance: -1.0 # if not -1, valid placements must snap to navmesh
      constrain_to_largest_nav_island: False # if True, valid placements must snap to largest navmesh island

# ... other samplers and parameters
```

Sources:
*   [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py:45-156]()
*   [habitat-lab/habitat/datasets/rearrange/configs/hssd_ycb_multi_goal.yaml]()

### Key Configuration Parameters

*   `dataset_path`: Path to the `SceneDataset` config file (e.g., `replicaCAD.scene_dataset_config.json`) [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py:50-50]().
*   `additional_object_paths`: List of paths to directories containing additional object assets [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py:52-52]().
*   `scene_sets`, `object_sets`, `receptacle_sets`: Define named collections of scenes, objects, and receptacles using inclusion/exclusion substrings. These sets are used by the samplers [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py:63-102]().
*   `scene_sampler`: Specifies the type and parameters for scene selection (e.g., `single`, `subset`, `scene_balanced`) [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py:117-120]().
*   `object_samplers`: A list of configurations for `ObjectSampler` instances. Each sampler defines:
    *   `name`: Unique identifier for the sampler.
    *   `type`: Currently "uniform" is the primary type.
    *   `params`:
        *   `object_sets`: List of names from `object_sets` to draw objects from.
        *   `receptacle_sets`: List of names from `receptacle_sets` to place objects into.
        *   `num_samples`: `[min, max]` number of objects to sample for this sampler [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py:134-134]().
        *   `orientation_sampling`: How object orientation is sampled ("none", "up", "all") [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py:135-135]().
        *   `nav_to_min_distance`: Minimum distance from the placed object to a navigable point for the agent [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py:136-136]().
        *   `constrain_to_largest_nav_island`: If true, placement must be on the largest navmesh island [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py:137-137]().
*   `max_objects_per_receptacle`: Allows limiting the number of objects placed in specific receptacles [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py:124-125]().

## Debug Visualization

The `RearrangeEpisodeGenerator` supports debug visualization to help understand and verify the generated episodes. If `debug_visualization` is set to `True` during initialization [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:73-73](), the generator will use a `DebugVisualizer` [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:1-778]() to render images or videos of the scene setup. This can include:
*   Rendering the scene from a debug camera.
*   Highlighting object bounding boxes.
*   Visualizing sampled points and paths.

The `DebugVisualizer` [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:1-778]() creates an additional agent and sensor in the simulator to capture debug observations without interfering with the primary agent's sensors.

```mermaid
graph TD
    A[RearrangeEpisodeGenerator] -- "debug_visualization=True" --> B[DebugVisualizer.init(sim)];
    B --> C[DebugVisualizer.create_dbv_agent()];
    C --> D[DebugVisualizer.get_observation(pose)];
    D --> E[DebugVisualizer.draw_object_highlight(obj, dblr, camera_transform)];
    E --> F[DebugVisualizer.render_debug_image()];
    F --> G[Save/Show Debug Image];
```

Sources:
*   [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:73-73]()
*   [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:1-778]()
*   [test/test_debug_visualizer.py:20-20]()

## Example Usage

A unit test demonstrating the `RearrangeEpisodeGenerator` can be found in `test/test_rearrange_task.py` [test/test_rearrange_task.py:18-21](). The `run_episode_generator.py` script [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py:1-28]() also serves as an executable example for generating datasets.

---

# Page: Asset Processing Scripts

# Asset Processing Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [habitat-lab/habitat/articulated_agents/humanoids/README.md](habitat-lab/habitat/articulated_agents/humanoids/README.md)
- [habitat-lab/habitat/utils/humanoid_utils.py](habitat-lab/habitat/utils/humanoid_utils.py)
- [scripts/export_smplx_bodies.py](scripts/export_smplx_bodies.py)
- [scripts/habitat_dataset_processing/README.md](scripts/habitat_dataset_processing/README.md)
- [scripts/habitat_dataset_processing/examples/rearrange_spot.py](scripts/habitat_dataset_processing/examples/rearrange_spot.py)
- [scripts/habitat_dataset_processing/habitat_dataset_processing/__init__.py](scripts/habitat_dataset_processing/habitat_dataset_processing/__init__.py)
- [scripts/habitat_dataset_processing/habitat_dataset_processing/asset_pipeline.py](scripts/habitat_dataset_processing/habitat_dataset_processing/asset_pipeline.py)
- [scripts/habitat_dataset_processing/habitat_dataset_processing/asset_processor.py](scripts/habitat_dataset_processing/habitat_dataset_processing/asset_processor.py)
- [scripts/habitat_dataset_processing/habitat_dataset_processing/configs.py](scripts/habitat_dataset_processing/habitat_dataset_processing/configs.py)
- [scripts/habitat_dataset_processing/habitat_dataset_processing/job.py](scripts/habitat_dataset_processing/habitat_dataset_processing/job.py)
- [scripts/habitat_dataset_processing/habitat_dataset_processing/magnum_decimation.py](scripts/habitat_dataset_processing/habitat_dataset_processing/magnum_decimation.py)
- [scripts/habitat_dataset_processing/habitat_dataset_processing/util.py](scripts/habitat_dataset_processing/habitat_dataset_processing/util.py)
- [scripts/habitat_dataset_processing/requirements.txt](scripts/habitat_dataset_processing/requirements.txt)
- [scripts/habitat_dataset_processing/setup.py](scripts/habitat_dataset_processing/setup.py)

</details>



This page details the `scripts/habitat_dataset_processing` pipeline, which is designed to process Habitat assets for use in external engines like Unity. The pipeline handles tasks such as decimation, format conversion, and packaging of 3D models and their dependencies. It also covers other utility scripts within the Habitat repository related to asset generation and manipulation.

The primary goal of this processing pipeline is to enable replay rendering of Habitat sessions in other engines by maintaining the original directory structure of the `data/` folder. This allows external applications to locate assets using the same relative paths as Habitat.

## `habitat_dataset_processing` Pipeline

The `habitat_dataset_processing` pipeline is a Python-based tool that takes a set of Habitat datasets and additional assets, processes them according to specified settings, and outputs them to a designated directory. It supports operations like copying, processing (e.g., decimation), and ignoring assets.

### Installation

To use the `habitat_dataset_processing` pipeline, follow these steps:

1.  **Create a Conda environment**:
    ```bash
    conda create -n datasets python=3.10
    conda activate datasets
    ```
    Sources: [scripts/habitat_dataset_processing/README.md:27-29]()

2.  **Install the project**:
    ```bash
    cd scripts/habitat_dataset_processing
    pip install -e .
    ```
    Sources: [scripts/habitat_dataset_processing/README.md:32-34]()

3.  **Install Magnum**: Magnum Python bindings are required for asset decimation and processing. The Habitat-Sim Magnum version is not suitable, so a separate installation is needed.
    *   **MacOS**: Follow the [magnum-bindings installation instructions](https://doc.magnum.graphics/python/building/#homebrew-formulas-for-macos). Ensure `corrade`, `magnum`, `magnum-bindings`, and potentially `magnum-plugins` are installed. Verify with `python -c "from magnum import math, meshtools, scenetools, trade"`.
        Sources: [scripts/habitat_dataset_processing/README.md:44-50]()
    *   **Linux**:
        1.  Download Magnum binaries from the [Magnum CI](https://github.com/mosra/magnum-ci/actions/workflows/magnum-tools.yml) artifacts (e.g., `magnum-tools-v2020.06-...-linux-x64`).
        2.  Extract the binaries to a convenient location.
        3.  Navigate to your Conda environment's `site-packages` directory (e.g., `~/anaconda/envs/datasets/lib/python3.10/site-packages/`).
        4.  Create a `magnum.pth` file in this directory.
        5.  Add the absolute path to the `magnum-tools`'s `python` folder to this file (e.g., `/home/USER/Documents/magnum-tools/linux-x64/python/`).
        6.  Activate the environment and verify the installation:
            ```bash
            conda activate magnum
            python -c "from magnum import math, meshtools, scenetools, trade"
            ```
        Sources: [scripts/habitat_dataset_processing/README.md:53-71]()

### Usage

The pipeline is configured via Python scripts that define the processing jobs. An example script is `scripts/habitat_dataset_processing/examples/rearrange_spot.py`().

To run a processing script:
```bash
python processing_script.py --input path/to/data --output path/to/output_dir
```
Sources: [scripts/habitat_dataset_processing/README.md:83-84]()

**Command-line Parameters**:

| Parameter | Description |
| :-------- | :---------- |
| `--input` | Path of the `data/` directory to process. |
| `--output` | Output directory. Will be created if it doesn't exist. Default: `_data_processing_output`. |
| `--verbose` | Increase logging verbosity. |
| `--debug` | Disable multiprocessing to allow for debugging. |
Sources: [scripts/habitat_dataset_processing/README.md:90-95](), [scripts/habitat_dataset_processing/asset_pipeline.py:179-201]()

### Core Components and Data Flow

The `habitat_dataset_processing` pipeline revolves around the `AssetPipeline` class [scripts/habitat_dataset_processing/asset_pipeline.py:166-172]() which orchestrates the asset processing.

#### AssetPipeline Initialization and Configuration

The `AssetPipeline` is initialized with a list of `HabitatDatasetSource` and `AssetSource` objects, along with an optional `output_subdir`.
Sources: [scripts/habitat_dataset_processing/asset_pipeline.py:167-172]()

```mermaid
graph TD
    A[User Script] --> B{AssetPipeline(datasets, additional_assets, output_subdir)};
    B --> C[Parse CLI Arguments];
    C --> D[Config Object];
    D --> E[Collect Assets];
    E --> F[Process Assets];
    F --> G[Create Metadata File];
```
**Diagram: Asset Processing Pipeline High-Level Flow**

Sources: [scripts/habitat_dataset_processing/asset_pipeline.py:166-208]()

The `Config` object [scripts/habitat_dataset_processing/configs.py:149-166]() stores global settings like input/output directories, verbosity, and multiprocessing flags.

#### Data Sources

The pipeline supports two main types of data sources:

1.  **`AssetSource`**: Used for loose collections of assets specified by glob patterns.
    *   **Definition**: `AssetSource(name: str, assets: list[str], settings: ProcessingSettings)` [scripts/habitat_dataset_processing/configs.py:125-146]()
    *   **Example**:
        ```python
        AssetSource(
           name="humanoids",
           assets=["humanoids/humanoid_**/*.glb"],
           settings=ProcessingSettings(
                 operation=Operation.COPY,
                 decimate=False,
                 group=GroupType.LOCAL,
           ),
        )
        ```
        Sources: [scripts/habitat_dataset_processing/README.md:109-119](), [scripts/habitat_dataset_processing/examples/rearrange_spot.py:98-106]()

2.  **`HabitatDatasetSource`**: Used to process Habitat datasets defined by a `scene_dataset_config.json` file. These datasets can contain stages, objects, and articulated objects.
    *   **Definition**: `HabitatDatasetSource(name: str, dataset_config: str, objects: Optional[ProcessingSettings], articulated_objects: Optional[ProcessingSettings], stages: Optional[ProcessingSettings], scene_whitelist: Optional[list[str]], scene_blacklist: Optional[list[str]], include_orphan_assets: bool)` [scripts/habitat_dataset_processing/configs.py:80-123]()
    *   **Example (Object Dataset)**:
        ```python
        HabitatDatasetSource(
           name="ai2thor_object_dataset",
           dataset_config="objects/ovmm_objects/train_val/ai2thorhab/ai2thor_object_dataset.scene_dataset_config.json",
           objects=ProcessingSettings(
              operation=Operation.PROCESS,
              decimate=False,
           ),
        )
        ```
        Sources: [scripts/habitat_dataset_processing/README.md:136-144](), [scripts/habitat_dataset_processing/examples/rearrange_spot.py:60-64]()
    *   **Example (Scene Dataset)**:
        ```python
        HabitatDatasetSource(
           name="hssd-hab-articulated",
           dataset_config="hssd-hab/hssd-hab-articulated.scene_dataset_config.json",
           stages=ProcessingSettings(
                 operation=Operation.PROCESS,
                 decimate=False,
                 group=GroupType.GROUP_BY_SCENE,
           ),
           objects=ProcessingSettings(
                 operation=Operation.PROCESS,
                 decimate=True,
                 group=GroupType.GROUP_BY_SCENE,
           ),
           articulated_objects=ProcessingSettings(
                 operation=Operation.PROCESS,
                 decimate=False,
                 group=GroupType.GROUP_BY_SCENE,
           ),
           scene_whitelist=["102344250"],
           include_orphan_assets=False,
        )
        ```
        Sources: [scripts/habitat_dataset_processing/README.md:153-174](), [scripts/habitat_dataset_processing/examples/rearrange_spot.py:40-59]()

#### Processing Settings

The `ProcessingSettings` dataclass [scripts/habitat_dataset_processing/configs.py:55-77]() defines how assets should be handled:

*   **`operation`**:
    *   `Operation.IGNORE`: Skip the asset.
    *   `Operation.COPY`: Copy the asset as-is without processing.
    *   `Operation.PROCESS`: Process the asset (e.g., decimation).
    Sources: [scripts/habitat_dataset_processing/configs.py:44-52]()
*   **`decimate`**: Boolean indicating whether to perform decimation.
*   **`group`**: `GroupType` enum, providing hints on how assets should be packaged for external engines.
    *   `GroupType.LOCAL`: Assets included with the build.
    *   `GroupType.GROUP_BY_DATASET`: All assets in a data source grouped together.
    *   `GroupType.GROUP_BY_CHUNK`: Assets grouped into arbitrary chunks.
    *   `GroupType.GROUP_BY_SCENE`: Assets grouped by scene.
    Sources: [scripts/habitat_dataset_processing/configs.py:12-41](), [scripts/habitat_dataset_processing/README.md:185-187]()

#### Asset Collection and Job Creation

The `AssetPipeline` collects assets from the specified sources and creates `Job` objects. An `AssetDatabase` [scripts/habitat_dataset_processing/asset_pipeline.py:99-109]() tracks assets, their paths, settings, and associated scenes. It can register assets from config files (`.object_config.json`, `.ao_config.json`, `.stage_config.json`) [scripts/habitat_dataset_processing/asset_pipeline.py:34-41]() and resolve their render asset paths and dependencies.

The `get_dependencies` function [scripts/habitat_dataset_processing/util.py:141-164]() recursively finds all dependencies for a given asset (e.g., `.urdf` referring to `.obj`, `.obj` to `.mtl`, `.mtl` to textures, `.dae` to images).

```mermaid
graph TD
    A[HabitatDatasetSource] --> B{AssetDatabase.register_asset_from_config};
    B --> C[Load JSON Config];
    C --> D{Extract render_asset/urdf_filepath};
    D --> E[AssetDatabase.register_asset];
    E --> F[Asset(path, settings)];
    F --> G{get_dependencies(path)};
    G --> H[Dependencies (e.g., .obj, .mtl, .dae, textures)];
    H --> I[AssetDatabase._template_name_to_asset];

    J[AssetSource] --> K{AssetDatabase.register_asset};
    K --> F;
```
**Diagram: Asset Collection and Dependency Resolution**

Sources: [scripts/habitat_dataset_processing/asset_pipeline.py:126-141](), [scripts/habitat_dataset_processing/asset_pipeline.py:87-96](), [scripts/habitat_dataset_processing/util.py:141-164]()

#### Asset Processing (`process_model`)

The `process_model` function [scripts/habitat_dataset_processing/asset_processor.py:109-207]() is responsible for handling individual asset processing jobs. It takes an `AssetProcessorArgs` object [scripts/habitat_dataset_processing/asset_processor.py:73-80]() which encapsulates the `Job` [scripts/habitat_dataset_processing/job.py:12-26](), a counter, a lock for multiprocessing, total model count, and verbosity flag.

The processing logic:
1.  **Check for existing file**: If the destination file already exists, it's skipped.
    Sources: [scripts/habitat_dataset_processing/asset_processor.py:119-123]()
2.  **Determine operation**: `get_preferred_operation` [scripts/habitat_dataset_processing/asset_processor.py:83-95]() decides whether to `IGNORE`, `COPY`, or `PROCESS` based on the asset's extension and desired operation.
3.  **Execute operation**:
    *   `Operation.COPY`: The file is copied directly. If it's a Collada (`.dae`) file, `transform_collada` [scripts/habitat_dataset_processing/asset_processor.py:98-106]() is called to set the up-axis to Y_UP.
        Sources: [scripts/habitat_dataset_processing/asset_processor.py:137-143]()
    *   `Operation.PROCESS`: The `magnum_decimation.decimate` function [scripts/habitat_dataset_processing/magnum_decimation.py:71-170]() is called. This function uses Magnum bindings to simplify the mesh. If decimation fails, it attempts to copy the file as-is.
        Sources: [scripts/habitat_dataset_processing/asset_processor.py:145-186]()
4.  **Black/Gray Listing**: Based on the decimation results (simplified triangle count vs. target), assets might be categorized as "black" or "gray" list, and optionally omitted.
    Sources: [scripts/habitat_dataset_processing/asset_processor.py:196-206]()

```mermaid
graph TD
    A[Job] --> B{process_model(Job)};
    B -- "File exists?" --> C{Skip};
    B -- "File does not exist" --> D{get_preferred_operation};
    D -- "Operation.IGNORE" --> E[Ignored];
    D -- "Operation.COPY" --> F[shutil.copyfile];
    F -- "Is Collada?" --> G[transform_collada];
    D -- "Operation.PROCESS" --> H[magnum_decimation.decimate];
    H -- "Decimation fails" --> I[shutil.copyfile (as-is)];
    H -- "Decimation succeeds" --> J[Check simplified_tris];
    J -- "Black/Gray List" --> K[Optionally os.remove];
    K --> L[Result: "ok", "copied", "error", "ignored"];
```
**Diagram: `process_model` Function Logic**

Sources: [scripts/habitat_dataset_processing/asset_processor.py:109-207]()

#### Magnum Decimation

The `magnum_decimation.py` script [scripts/habitat_dataset_processing/magnum_decimation.py:1-242]() provides the core functionality for mesh decimation using Magnum bindings. It initializes `ImporterManager`, `ImageConverterManager`, and `SceneConverterManager` to handle various asset formats and conversions.

The `decimate` function [scripts/habitat_dataset_processing/magnum_decimation.py:71-170]() performs the following:
1.  Opens the input file using `AnySceneImporter`.
2.  Calculates a `max_mesh_scaling` for each mesh to ensure decimation reflects the actual size in the scene.
3.  Iterates through each mesh:
    *   Transforms the mesh based on its scaling.
    *   Calculates `triangle_count`.
    *   Determines a `target_count` based on the mesh's bounding box dimensions, aiming for a balance between detail and simplification.
    *   If `simplify` is enabled and `target` is less than 1.0, it uses `MeshOptimizerSceneConverter` to simplify the mesh.
4.  Writes the processed meshes to the output file using `AnySceneConverter`.

The `requirements.txt` [scripts/habitat_dataset_processing/requirements.txt:1]() for this module specifies `pycollada`, which is used by `asset_processor.py` for `transform_collada` [scripts/habitat_dataset_processing/asset_processor.py:98-106]() and `is_file_collada` [scripts/habitat_dataset_processing/util.py:44-48]().

#### Metadata File Generation

After all assets are processed, `create_metadata_file` [scripts/habitat_dataset_processing/asset_processor.py:33-70]() generates a `metadata.json` file in the output directory. This file contains:
*   `version`: Version of the file format.
*   `local_group_name`: Name of the local group (`"local"`).
*   `groups`: A dictionary mapping group names (derived from `GroupType`) to lists of processed asset paths. This helps external engines understand how to package and load assets.
Sources: [scripts/habitat_dataset_processing/asset_processor.py:33-48]()

Assets that failed processing or were omitted due to black/gray listing are removed from this metadata.
Sources: [scripts/habitat_dataset_processing/asset_processor.py:52-65]()

### Utility Functions

*   `resolve_relative_path(path: str)` [scripts/habitat_dataset_processing/util.py:13-30](): Removes `.` and `..` from a path.
*   `resolve_relative_path_with_wildcard(path: str)` [scripts/habitat_dataset_processing/util.py:33-42](): Removes trailing wildcards and then resolves the path.
*   `is_file_collada(path: str)` [scripts/habitat_dataset_processing/util.py:44-48](): Checks if a file has a `.dae` extension.
*   `get_dependencies_urdf(urdf_file_path: str)` [scripts/habitat_dataset_processing/util.py:51-63](): Extracts render asset paths from a `.urdf` file.
*   `get_dependencies_obj(obj_file_path: str)` [scripts/habitat_dataset_processing/util.py:66-93](): Extracts material (`.mtl`) and texture paths from an `.obj` file.
*   `get_dependencies_mtl(mtl_file_path: str)` [scripts/habitat_dataset_processing/util.py:96-115](): Extracts texture paths from an `.mtl` file.
*   `get_dependencies_dae(dae_file_path: str)` [scripts/habitat_dataset_processing/util.py:118-138](): Extracts image paths from a `.dae` file.

## Other Repository Scripts

### Humanoid Generation and Motion Conversion

The Habitat repository includes scripts for generating and controlling humanoid assets.

*   **`scripts/export_smplx_bodies.py`**: This script is used to generate new humanoid models with custom beta parameters or textures. It requires Blender and the SMPL-X Blender add-on.
    *   **Usage**:
        ```bash
        path_to_blender -b -P 'scripts/export_smplx_bodies.py'
        ```
        This generates a single body with random gender and parameters.
        Sources: [habitat-lab/habitat/articulated_agents/humanoids/README.md:78-80]()
    *   **Customization**: You can specify an output directory and a JSON file with body parameters (name, betas, gender, texture) for multiple avatars.
        Sources: [habitat-lab/habitat/articulated_agents/humanoids/README.md:81-99]()

*   **`habitat/utils/humanoid_utils.py`**: This utility provides tools for converting motion data from SMPL-X format (e.g., from AMASS or Motion Diffusion Models) into a `.pkl` file compatible with Habitat's `SequentialPoseController`.
    *   **Usage**:
        ```python
        from habitat.utils.humanoid_utils import MotionConverterSMPLX
        PATH_TO_URDF = "data/humanoids/humanoid_data/female_2/female_2.urdf"
        PATH_TO_MOTION_NPZ = "data/humanoids/humanoid_data/walk_motion/CMU_10_04_stageii.npz"
        convert_helper = MotionConverterSMPLX(urdf_path=PATH_TO_URDF)
        convert_helper.convert_motion_file(
            motion_path=PATH_TO_MOTION_NPZ,
            output_path=PATH_TO_MOTION_NPZ.replace(".npz", ""),
        )
        ```
        Sources: [habitat-lab/habitat/articulated_agents/humanoids/README.md:60-68]()

These scripts are crucial for extending Habitat's capabilities with custom humanoid models and realistic motion data, particularly for tasks involving social navigation and rearrangement.

Sources:
- [scripts/habitat_dataset_processing/habitat_dataset_processing/asset_processor.py:1-207]()
- [scripts/habitat_dataset_processing/habitat_dataset_processing/asset_pipeline.py:1-208]()
- [scripts/habitat_dataset_processing/habitat_dataset_processing/configs.py:1-165]()
- [scripts/habitat_dataset_processing/habitat_dataset_processing/job.py:1-26]()
- [scripts/habitat_dataset_processing/habitat_dataset_processing/magnum_decimation.py:1-170]()
- [scripts/habitat_dataset_processing/habitat_dataset_processing/util.py:1-164]()
- [scripts/habitat_dataset_processing/README.md:1-187]()
- [scripts/habitat_dataset_processing/requirements.txt:1]()
- [scripts/habitat_dataset_processing/examples/rearrange_spot.py:1-114]()
- [habitat-lab/habitat/articulated_agents/humanoids/README.md:1-99]()

---

# Page: Human-in-the-Loop (HITL) System

# Human-in-the-Loop (HITL) System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hitl/basic_viewer/README.md](examples/hitl/basic_viewer/README.md)
- [examples/hitl/basic_viewer/config/basic_viewer.yaml](examples/hitl/basic_viewer/config/basic_viewer.yaml)
- [examples/hitl/minimal/README.md](examples/hitl/minimal/README.md)
- [examples/hitl/pick_throw_vr/README.md](examples/hitl/pick_throw_vr/README.md)
- [examples/hitl/rearrange/README.md](examples/hitl/rearrange/README.md)
- [examples/hitl/rearrange_v2/README.md](examples/hitl/rearrange_v2/README.md)
- [examples/hitl/rearrange_v2/app_data/demo.json.gz](examples/hitl/rearrange_v2/app_data/demo.json.gz)
- [examples/hitl/sim_viewer/README.md](examples/hitl/sim_viewer/README.md)
- [examples/hitl/sim_viewer/config/sim_viewer.yaml](examples/hitl/sim_viewer/config/sim_viewer.yaml)
- [examples/hitl/sim_viewer/sim_viewer.py](examples/hitl/sim_viewer/sim_viewer.py)
- [habitat-hitl/INTERNALS.md](habitat-hitl/INTERNALS.md)
- [habitat-hitl/habitat_hitl/_internal/app_driver.py](habitat-hitl/habitat_hitl/_internal/app_driver.py)
- [habitat-hitl/habitat_hitl/_internal/image_framebuffer_drawer.py](habitat-hitl/habitat_hitl/_internal/image_framebuffer_drawer.py)
- [habitat-hitl/habitat_hitl/_internal/lab_driver.py](habitat-hitl/habitat_hitl/_internal/lab_driver.py)
- [habitat-hitl/habitat_hitl/_internal/sim_driver.py](habitat-hitl/habitat_hitl/_internal/sim_driver.py)
- [habitat-hitl/habitat_hitl/app_states/app_service.py](habitat-hitl/habitat_hitl/app_states/app_service.py)
- [habitat-hitl/habitat_hitl/core/debug_video_writer.py](habitat-hitl/habitat_hitl/core/debug_video_writer.py)
- [habitat-hitl/habitat_hitl/core/hitl_main.py](habitat-hitl/habitat_hitl/core/hitl_main.py)

</details>



This document provides a technical overview of the Human-in-the-Loop (HITL) system within Habitat-Lab. The HITL system enables real-time human interaction with Habitat simulations, allowing users to directly control agents, manipulate objects, and participate in collaborative tasks within simulated environments. The system is designed to be modular, supporting various applications and interaction modalities, including VR.

For more detailed information about specific aspects of the HITL system, refer to the companion pages:
- [HITL Architecture](#6.1)
- [Networking and Remote Clients](#6.2)
- [UI and Interaction](#6.3)
- [Session Management](#6.4)
- [RearrangeV2 Application](#6.5)

## System Overview

The HITL system bridges human input with the Habitat simulation environment, providing mechanisms for user interaction, networking for remote client connections, and interfaces for object and environment manipulation. The system supports both single-user scenarios and multiplayer collaborative tasks.

### HITL System Architecture

The core of the HITL system revolves around the `AppService` [habitat-hitl/habitat_hitl/app_states/app_service.py:29-163]() which acts as a central hub, providing various utilities and interfaces to application-specific states. Applications like `pick_throw_vr` [examples/hitl/pick_throw_vr/README.md]() or `rearrange_v2` [examples/hitl/rearrange_v2/README.md]() build upon this architecture.

```mermaid
graph TD
    subgraph "Habitat Core"
        HabitatLab["Habitat-Lab"]
        HabitatSim["Habitat-Sim"]
        Env["habitat.Env"]
    end
    
    subgraph "HITL System"
        AppService["AppService\n(habitat_hitl/app_states/app_service.py)\nCentral service hub"]
        AppState_ABC["AppState (habitat_hitl/app_states/app_state_abc.py)\nAbstract Base Class for App States"]
        AppStates["Concrete App States\n(e.g., AppStateRearrangeV2)"]
        ClientMsgManager["ClientMessageManager\n(habitat_hitl/core/client_message_manager.py)\nServer-client messaging"]
        RemoteClientState["RemoteClientState\n(habitat_hitl/core/remote_client_state.py)\nTracking remote clients"]
        NetworkManager["NetworkManager\n(habitat_hitl/_internal/networking/networking_process.py)\nWebSocket server"]
        GuiApplication["GuiApplication\n(habitat_hitl/_internal/gui_application.py)\nGUI application loop"]
        ReplayGuiAppRenderer["ReplayGuiAppRenderer\n(habitat_hitl/_internal/replay_gui_app_renderer.py)\nRendering and UI"]
        LabDriver["LabDriver\n(habitat_hitl/_internal/lab_driver.py)\nHabitat-Lab environment driver"]
        SimDriver["SimDriver\n(habitat-hitl/habitat_hitl/_internal/sim_driver.py)\nHabitat-Sim environment driver"]
    end
    
    HabitatLab --> Env
    HabitatSim --> LabDriver
    Env --> LabDriver
    
    LabDriver --> AppService
    SimDriver --> AppService
    
    AppService --> AppState_ABC
    AppState_ABC <|-- AppStates
    AppService --> ClientMsgManager
    AppService --> RemoteClientState
    RemoteClientState --> NetworkManager
    
    GuiApplication --> LabDriver
    GuiApplication --> ReplayGuiAppRenderer
    
    LabDriver --> GuiApplication
    SimDriver --> GuiApplication
    
    GuiApplication -- "Manages" --> GuiInput["GuiInput\n(habitat_hitl/core/gui_input.py)"]
    ReplayGuiAppRenderer -- "Uses" --> GuiDrawer["GuiDrawer\n(habitat_hitl/core/gui_drawer.py)"]
    ReplayGuiAppRenderer -- "Uses" --> TextDrawer["AbstractTextDrawer\n(habitat_hitl/core/text_drawer.py)"]
    ReplayGuiAppRenderer -- "Uses" --> UIManager["UIManager\n(habitat_hitl/core/ui_elements.py)"]
    
    AppService -- "Provides access to" --> GuiInput
    AppService -- "Provides access to" --> GuiDrawer
    AppService -- "Provides access to" --> TextDrawer
    AppService -- "Provides access to" --> UIManager
```

Sources:
- [habitat-hitl/habitat_hitl/app_states/app_service.py:29-163]()
- [habitat-hitl/habitat_hitl/_internal/lab_driver.py:58-94]()
- [habitat-hitl/habitat_hitl/_internal/sim_driver.py]()
- [habitat-hitl/habitat_hitl/_internal/gui_application.py]()
- [habitat-hitl/habitat_hitl/_internal/replay_gui_app_renderer.py]()
- [habitat-hitl/habitat_hitl/core/gui_input.py]()
- [habitat-hitl/habitat_hitl/core/gui_drawer.py]()
- [habitat-hitl/habitat_hitl/core/text_drawer.py]()
- [habitat-hitl/habitat_hitl/core/ui_elements.py]()
- [habitat-hitl/habitat_hitl/core/client_message_manager.py]()
- [habitat-hitl/habitat_hitl/core/remote_client_state.py]()
- [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py]()

## Core Components

The HITL system consists of several interconnected components:

1.  **`AppService`**: A central service hub (`AppService` [habitat-hitl/habitat_hitl/app_states/app_service.py:29-163]()) that provides application states with access to simulation, configuration, GUI input, networking, and other HITL components.
2.  **Application States**: Classes inheriting from `AppState` [habitat-hitl/habitat_hitl/app_states/app_state_abc.py]() that encapsulate application-specific logic, such as `AppStateRearrangeV2` for the rearrangement task.
3.  **Drivers**: `LabDriver` [habitat-hitl/habitat_hitl/_internal/lab_driver.py:58-94]() for `habitat-lab` environments and `SimDriver` [habitat-hitl/habitat_hitl/_internal/sim_driver.py]() for `habitat-sim` only environments, responsible for initializing and stepping the simulation.
4.  **GUI Application Loop**: The `GuiApplication` [habitat-hitl/habitat_hitl/_internal/gui_application.py]() manages the OS window, input handling, and rendering loop for headed applications.
5.  **Networking**: Components like `ClientMessageManager` [habitat-hitl/habitat_hitl/core/client_message_manager.py]() and `NetworkManager` [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py]() handle communication with remote clients, particularly for VR applications.
6.  **UI and Interaction**: Modules for GUI drawing (`GuiDrawer` [habitat-hitl/habitat_hitl/core/gui_drawer.py]()), text rendering (`AbstractTextDrawer` [habitat-hitl/habitat_hitl/core/text_drawer.py]()), and managing UI elements (`UIManager` [habitat-hitl/habitat_hitl/core/ui_elements.py]()).

For details on these components, see [HITL Architecture](#6.1).

### Component Relationship Diagram

This diagram illustrates how the `AppService` connects various core HITL components, enabling application-specific logic within `AppState` implementations.

```mermaid
graph TD
    subgraph "HITL Application Entry Point"
        hitl_main["hitl_main()\n(habitat_hitl/core/hitl_main.py)"]
    end

    subgraph "Core Drivers"
        GuiApplication["GuiApplication\n(habitat_hitl/_internal/gui_application.py)\nManages GLFW window & input"]
        LabDriver["LabDriver\n(habitat_hitl/_internal/lab_driver.py)\nHabitat-Lab Env Driver"]
        SimDriver["SimDriver\n(habitat_hitl/_internal/sim_driver.py)\nHabitat-Sim Only Driver"]
    end

    subgraph "App State & Services"
        AppState_ABC["AppState\n(habitat_hitl/app_states/app_state_abc.py)\nAbstract Base Class"]
        AppService["AppService\n(habitat_hitl/app_states/app_service.py)\nProvides core utilities to AppState"]
        GuiInput["GuiInput\n(habitat_hitl/core/gui_input.py)\nOS input abstraction"]
        GuiDrawer["GuiDrawer\n(habitat_hitl/core/gui_drawer.py)\n2D GUI drawing"]
        TextDrawer["AbstractTextDrawer\n(habitat_hitl/core/text_drawer.py)\nText rendering"]
        UIManager["UIManager\n(habitat_hitl/core/ui_elements.py)\nManages UI elements"]
        ClientMessageManager["ClientMessageManager\n(habitat_hitl/core/client_message_manager.py)\nManages client messages"]
        RemoteClientState["RemoteClientState\n(habitat_hitl/core/remote_client_state.py)\nTracks remote client data"]
        EpisodeHelper["EpisodeHelper\n(habitat_hitl/environment/episode_helper.py)\nEpisode management"]
        BaseRecorder["BaseRecorder\n(habitat_hitl/core/serialize_utils.py)\nSession recording interface"]
    end

    subgraph "Rendering"
        ReplayGuiAppRenderer["ReplayGuiAppRenderer\n(habitat_hitl/_internal/replay_gui_app_renderer.py)\nScene & UI rendering"]
    end

    hitl_main --> GuiApplication
    hitl_main --> LabDriver
    hitl_main --> SimDriver

    GuiApplication -- "Instantiates & runs" --> LabDriver
    GuiApplication -- "Instantiates & runs" --> SimDriver
    GuiApplication -- "Uses" --> ReplayGuiAppRenderer

    LabDriver -- "Initializes with" --> AppService
    SimDriver -- "Initializes with" --> AppService

    AppService -- "Provides" --> GuiInput
    AppService -- "Provides" --> GuiDrawer
    AppService -- "Provides" --> TextDrawer
    AppService -- "Provides" --> UIManager
    AppService -- "Provides" --> ClientMessageManager
    AppService -- "Provides" --> RemoteClientState
    AppService -- "Provides" --> EpisodeHelper
    AppService -- "Provides" --> BaseRecorder
    AppService -- "Provides" --> Env["habitat.Env"]
    AppService -- "Provides" --> Sim["RearrangeSim"]

    LabDriver -- "Creates" --> Env
    LabDriver -- "Creates" --> Sim
    SimDriver -- "Creates" --> Sim

    LabDriver -- "Passes to AppService" --> Env
    LabDriver -- "Passes to AppService" --> Sim
    SimDriver -- "Passes to AppService" --> Sim

    LabDriver -- "Creates" --> AppState_ABC
    SimDriver -- "Creates" --> AppState_ABC

    AppState_ABC -- "Accesses services via" --> AppService
```

Sources:
- [habitat-hitl/habitat_hitl/app_states/app_service.py:29-163]()
- [habitat-hitl/habitat_hitl/_internal/lab_driver.py:58-94]()
- [habitat-hitl/habitat_hitl/_internal/sim_driver.py]()
- [habitat-hitl/habitat_hitl/_internal/gui_application.py]()
- [habitat-hitl/habitat_hitl/_internal/replay_gui_app_renderer.py]()
- [habitat-hitl/habitat_hitl/core/hitl_main.py:49-64]()
- [habitat-hitl/habitat_hitl/app_states/app_state_abc.py]()

## Networking System

The HITL networking system enables remote clients, such as VR headsets, to connect to a Habitat server, creating a distributed system for collaborative interaction. This is particularly relevant for applications like `pick_throw_vr` [examples/hitl/pick_throw_vr/README.md]().

For a detailed explanation of the networking process, keyframes, interprocess records, and client helpers, see [Networking and Remote Clients](#6.2).

## UI and Interaction

The HITL system provides a comprehensive UI for user interaction with the simulated environment. This includes GUI drawing primitives, text rendering, and a manager for UI elements. It also offers helpers for camera control, navigation, object picking, and throwing, along with robust input handling.

For more information on GUI drawing, text rendering, UI elements, selection, and input handling, see [UI and Interaction](#6.3).

## Session Management and Data Recording

The HITL system includes capabilities for recording user sessions, capturing agent and object states, and managing episode progression. This is crucial for data collection and analysis, as seen in applications like `rearrange` [examples/hitl/rearrange/README.md]().

For details on the `rearrange_v2` app state machine, session recording, metrics, S3 upload, and episode lifecycle, see [Session Management](#6.4).

## Flagship Applications

Habitat-HITL provides several example applications demonstrating its capabilities:

*   **`rearrange_v2`**: An experimental application for evaluating rearrangement experiments, supporting single-user, multi-user, and user-agent settings [examples/hitl/rearrange_v2/README.md](). This is the flagship multi-user application.
*   **`pick_throw_vr`**: An example application allowing a user to interact with a scene, controlling a human avatar with mouse/keyboard or a VR headset [examples/hitl/pick_throw_vr/README.md]().
*   **`rearrange`**: A collaborative rearrangement task where a user-controlled human and a policy-controlled robot work together in HSSD scenes [examples/hitl/rearrange/README.md]().
*   **`basic_viewer`**: Allows inspection of Habitat environments, episodes, and agent policy evaluation in real time with a user-controlled free camera [examples/hitl/basic_viewer/README.md]().
*   **`sim_viewer`**: A basic viewer application using only the `habitat-sim` Simulator, without a `habitat-lab` environment [examples/hitl/sim_viewer/README.md]().
*   **`minimal`**: A minimal application that loads and steps a Habitat environment with a fixed overhead camera [examples/hitl/minimal/README.md]().

For a deep dive into the `rearrange_v2` application, including its world model, UI, object state manipulation, and configurations, see [RearrangeV2 Application](#6.5).

## Configuration

The HITL system is configured through Hydra/OmegaConf YAML files, allowing flexible setup of various parameters. The `hitl_main` function [habitat-hitl/habitat_hitl/core/hitl_main.py:49-64]() handles the initialization based on these configurations, supporting both headed and headless modes. Headless mode can be used for automated data collection or server-side processing, optionally saving debug videos using `DebugVideoWriter` [habitat-hitl/habitat_hitl/core/debug_video_writer.py:8-49]().

### Core HITL Configuration

The base configuration for HITL applications is defined in `habitat_hitl/config/hitl_defaults.yaml`.

```yaml
habitat_hitl:
  # Driver type: LabDriver or SimDriver
  driver: "LabDriver" # [habitat-hitl/habitat_hitl/core/hitl_main.py:130-134]()
  # Window settings for headed applications
  window:
    title: "Habitat HITL Application"
    width: 1280
    height: 720
    display_font_size: 24 # [habitat-hitl/habitat_hitl/core/hitl_main.py:108]()
    display_font_path: "data/fonts/DejaVuSansMono.ttf" # [habitat-hitl/habitat_hitl/core/hitl_main.py:109]()
  # Networking settings for remote clients
  networking:
    enable: False
    max_client_count: 1
    port: 18000
  # Target simulation steps per second
  target_sps: 30 # [habitat-hitl/habitat_hitl/core/hitl_main.py:80]()
  # Experimental features, e.g., headless mode
  experimental:
    headless:
      do_headless: False # [habitat-hitl/habitat_hitl/core/hitl_main.py:61]()
      debug_video_writer:
        num_frames_to_save: 0 # [habitat-hitl/habitat_hitl/core/hitl_main.py:160]()
        filepath_base: "debug_video"
```

Sources:
- [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml]()
- [habitat-hitl/habitat_hitl/core/hitl_main.py:49-64]()
- [habitat-hitl/habitat_hitl/core/debug_video_writer.py:8-49]()

### Application-Specific Configuration

Each HITL application can define its own configuration, often extending `hitl_defaults`. For example, `sim_viewer` [examples/hitl/sim_viewer/README.md]() uses `SimDriver` and specifies a dataset and scene:

```yaml
# @package _global_

defaults:
  - hitl_defaults
  - _self_

habitat_hitl:
  driver: "SimDriver" # [examples/hitl/sim_viewer/config/sim_viewer.yaml:8]()
  disable_policies_and_stepping: True
  window:
    title: "Sim Viewer"

sim_viewer:
  dataset: "data/hssd-hab/hssd-hab-articulated.scene_dataset_config.json" # [examples/hitl/sim_viewer/config/sim_viewer.yaml:14]()
  scene: "102817140.scene_instance.json" # [examples/hitl/sim_viewer/config/sim_viewer.yaml:15]()
```

Sources:
- [examples/hitl/sim_viewer/config/sim_viewer.yaml]()
- [examples/hitl/rearrange_v2/rearrange_v2.py:529-570]() - `RearrangeV2Config` class
- [examples/hitl/pick_throw_vr/config/pick_throw_vr.yaml]() - Example app config

## Integration with Habitat Core

The HITL system integrates with Habitat's core components through the `AppService` [habitat-hitl/habitat_hitl/app_states/app_service.py:29-163](), which provides access to:

1.  **Habitat Environment**: The `habitat.Env` instance [habitat-hitl/habitat_hitl/app_states/app_service.py:116]().
2.  **Simulator**: The `habitat.tasks.rearrange.rearrange_sim.RearrangeSim` instance [habitat-hitl/habitat_hitl/app_states/app_service.py:120]().
3.  **Episode Information**: Access to episode data via `EpisodeHelper` [habitat-hitl/habitat_hitl/app_states/app_service.py:145]().
4.  **Agent Controllers**: Controllers for agents in the simulation, including `GuiController` [habitat-hitl/habitat_hitl/app_states/app_service.py:152]() and `Controller` [habitat-hitl/habitat_hitl/app_states/app_service.py:156]() instances.

Sources:
- [habitat-hitl/habitat_hitl/app_states/app_service.py:29-163]()

---

# Page: HITL Architecture

# HITL Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hitl/sim_viewer/README.md](examples/hitl/sim_viewer/README.md)
- [examples/hitl/sim_viewer/config/sim_viewer.yaml](examples/hitl/sim_viewer/config/sim_viewer.yaml)
- [examples/hitl/sim_viewer/sim_viewer.py](examples/hitl/sim_viewer/sim_viewer.py)
- [habitat-hitl/INTERNALS.md](habitat-hitl/INTERNALS.md)
- [habitat-hitl/habitat_hitl/_internal/app_driver.py](habitat-hitl/habitat_hitl/_internal/app_driver.py)
- [habitat-hitl/habitat_hitl/_internal/gui_application.py](habitat-hitl/habitat_hitl/_internal/gui_application.py)
- [habitat-hitl/habitat_hitl/_internal/lab_driver.py](habitat-hitl/habitat_hitl/_internal/lab_driver.py)
- [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py](habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py)
- [habitat-hitl/habitat_hitl/_internal/networking/keyframe_utils.py](habitat-hitl/habitat_hitl/_internal/networking/keyframe_utils.py)
- [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py](habitat-hitl/habitat_hitl/_internal/networking/networking_process.py)
- [habitat-hitl/habitat_hitl/_internal/sim_driver.py](habitat-hitl/habitat_hitl/_internal/sim_driver.py)
- [habitat-hitl/habitat_hitl/app_states/app_service.py](habitat-hitl/habitat_hitl/app_states/app_service.py)
- [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml](habitat-hitl/habitat_hitl/config/hitl_defaults.yaml)
- [habitat-hitl/habitat_hitl/core/client_helper.py](habitat-hitl/habitat_hitl/core/client_helper.py)
- [habitat-hitl/habitat_hitl/core/debug_video_writer.py](habitat-hitl/habitat_hitl/core/debug_video_writer.py)
- [habitat-hitl/habitat_hitl/core/gui_input.py](habitat-hitl/habitat_hitl/core/gui_input.py)
- [habitat-hitl/habitat_hitl/core/hitl_main.py](habitat-hitl/habitat_hitl/core/hitl_main.py)
- [habitat-hitl/habitat_hitl/core/key_mapping.py](habitat-hitl/habitat_hitl/core/key_mapping.py)
- [habitat-hitl/habitat_hitl/core/remote_client_state.py](habitat-hitl/habitat_hitl/core/remote_client_state.py)
- [habitat-hitl/habitat_hitl/core/types.py](habitat-hitl/habitat_hitl/core/types.py)
- [habitat-hitl/habitat_hitl/core/xr_input.py](habitat-hitl/habitat_hitl/core/xr_input.py)
- [habitat-hitl/habitat_hitl/scripts/stub_client.html](habitat-hitl/habitat_hitl/scripts/stub_client.html)

</details>



## Purpose and Scope

This document describes the architecture of the Human-in-the-Loop (HITL) system in Habitat, which enables real human users to interact with Habitat virtual environments through desktop and VR interfaces. The HITL architecture bridges the gap between simulated environments and human control, providing a foundation for interactive applications, user studies, and data collection.

This page focuses on the core architecture components and their relationships. For information about implementing UI components and interaction, see [UI and Interaction]().

## System Overview

The HITL architecture is designed to enable both local (desktop) and remote (networked) human interaction with Habitat environments. It integrates with Habitat-Lab and Habitat-Sim while adding infrastructure for human control, networking, application state management, and user interfaces.

```mermaid
flowchart TB
    subgraph "HITL Architecture"
        AppService["AppService
        Central service hub"]
        AppState["AppState
        Application logic"]
        ClientMsgMgr["ClientMessageManager
        Client-server messaging"]
        RemoteClientState["RemoteClientState
        Tracks remote users"]
        NetworkManager["NetworkManager
        WebSocket server"]
        UIManager["UI Manager
        User interfaces"]
        
        AppService --> AppState
        AppService --> ClientMsgMgr
        AppService --> RemoteClientState
        RemoteClientState --> NetworkManager
        ClientMsgMgr --> NetworkManager
        AppService --> UIManager
    end
    
    subgraph "Habitat Core"
        HabitatEnv["habitat.Env
        Environment interface"]
        HabitatSim["habitat.RearrangeSim
        Physics & rendering"]
        Controllers["Agent Controllers
        Human & AI control"]
    end
    
    subgraph "External Clients"
        RemoteClient["Remote Clients
        (VR, Desktop)"]
    end
    
    AppService --> HabitatEnv
    AppService --> HabitatSim
    AppService --> Controllers
    NetworkManager <--> RemoteClient
```

Sources:
- [habitat-hitl/habitat_hitl/app_states/app_service.py]()
- [examples/hitl/rearrange_v2/rearrange_v2.py]()
- [habitat-hitl/habitat_hitl/core/client_message_manager.py]()
- [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py]()

## Core Components

### AppService

The `AppService` is the central hub that provides access to all HITL systems. It holds references to the Habitat environment, simulation, user interfaces, networking components, and other essential services. Application states access these services through the AppService.

```mermaid
classDiagram
    class AppService {
        +config
        +hitl_config
        +users: Users
        +gui_input: GuiInput
        +remote_client_state: RemoteClientState
        +gui_drawer: GuiDrawer
        +text_drawer: TextDrawer
        +ui_manager: UIManager
        +env: Env
        +sim: RearrangeSim
        +compute_action_and_step_env(): void
        +episode_helper: EpisodeHelper
        +client_message_manager: ClientMessageManager
        +gui_agent_controllers: List[GuiController]
        +all_agent_controllers: List[Controller]
    }
```

Sources:
- [habitat-hitl/habitat_hitl/app_states/app_service.py:29-163]()

### AppState

The `AppState` interface defines the structure for different application states. The concrete implementation `AppStateRearrangeV2` handles the multiplayer rearrangement application, including agent control, UI rendering, and network synchronization.

```mermaid
classDiagram
    class AppState {
        +sim_update(dt, post_sim_update_dict): void
        +on_environment_reset(episode_recorder_dict): void
    }
    
    class AppStateRearrangeV2 {
        -_app_service: AppService
        -_session: Session
        -_world: World
        -_metrics: Metrics
        -_agent_data: List[AgentData]
        -_user_data: List[UserData]
        -_frame_recorder: FrameRecorder
        +sim_update(dt, post_sim_update_dict): void
        +on_environment_reset(episode_recorder_dict): void
        +get_next_state(): AppStateBase
        -_update_grasping_and_set_act_hints(): void
        -_update_ui_overlay(): void
        -_is_episode_finished(): bool
    }
    
    AppState <|-- AppStateRearrangeV2
```

Sources:
- [examples/hitl/rearrange_v2/rearrange_v2.py:573-968]()
- [examples/hitl/basic_viewer/basic_viewer.py:19-195]()
- [examples/hitl/minimal/minimal.py:16-43]()

### Agent Data and User Data

The HITL architecture distinguishes between agent data (state of simulated agents) and user data (state of human users). This separation enables flexible mapping between users and agents, allowing scenarios where multiple users control different agents or AI policies control some agents.

```mermaid
classDiagram
    class AgentData {
        +app_service: AppService
        +world: World
        +agent_controller: Controller
        +agent_index: int
        +can_change_object_states: bool
        +render_cameras: List[Camera]
        +cam_transform: Matrix4
        +episode_completion_status: EpisodeCompletionStatus
        +update_camera_from_sensor(): void
        +update_camera_transform(global_cam_transform): void
    }
    
    class UserData {
        +app_service: AppService
        +user_index: int
        +agent_data: AgentData
        +ui: UI
        +camera_helper: CameraHelper
        +end_episode_form: EndEpisodeForm
        +update(dt): void
        +draw_pip_viewport(pip_agent_data): void
        +pop_ui_events(): List[Dict]
        -_update_camera(): void
        -_is_user_idle_this_frame(): bool
    }
    
    UserData --> AgentData: controls
```

Sources:
- [examples/hitl/rearrange_v2/rearrange_v2.py:158-228]()
- [examples/hitl/rearrange_v2/rearrange_v2.py:233-527]()

## Networking Architecture

The HITL system uses a client-server architecture for networked applications. The server runs the Habitat simulation, while clients connect via WebSockets to send input and receive updates.

```mermaid
sequenceDiagram
    participant Client
    participant NetworkManager
    participant InterprocessRecord
    participant ClientMessageManager
    participant MainThread as "Main Thread (AppState)"
    
    Client->>NetworkManager: Connect (WebSocket)
    NetworkManager->>InterprocessRecord: send_connection_record_to_main_thread()
    InterprocessRecord->>MainThread: get_queued_connection_records()
    
    loop Every Frame
        MainThread->>ClientMessageManager: update_camera_transform(), add_highlight(), etc.
        ClientMessageManager->>InterprocessRecord: send_keyframe_to_networking_thread()
        InterprocessRecord->>NetworkManager: get_queued_keyframes()
        NetworkManager->>Client: Send keyframes and messages
        
        Client->>NetworkManager: Send client state (input)
        NetworkManager->>InterprocessRecord: send_client_state_to_main_thread()
        InterprocessRecord->>MainThread: get_queued_client_states()
    end
    
    Client->>NetworkManager: Disconnect
    NetworkManager->>InterprocessRecord: send_disconnection_record_to_main_thread()
    InterprocessRecord->>MainThread: get_queued_disconnection_records()
```

Sources:
- [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:182-503]()
- [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py:18-103]()
- [habitat-hitl/habitat_hitl/core/client_message_manager.py:48-456]()

### Client Message Manager

The `ClientMessageManager` manages messages between the server and clients. It extends gfx-replay keyframes to include server messages to be interpreted by the clients, such as UI updates, camera transforms, and object highlights.

```mermaid
classDiagram
    class ClientMessageManager {
        -_messages: List[Message]
        -_users: Users
        +add_highlight(pos, radius, normal, billboard, color): void
        +add_line(a, b, from_color, to_color): void
        +add_text(text, pos): void
        +show_modal_dialogue_box(title, text, buttons, textbox): void
        +update_camera_transform(cam_transform, viewport_id): void
        +set_viewport_properties(viewport_id, viewport_rect_xywh, visible_layer_ids): void
        +set_object_visibility_layer(object_id, layer_id): void
        +update_ui_canvas(canvas_uid, canvas_update): void
    }
```

Sources:
- [habitat-hitl/habitat_hitl/core/client_message_manager.py:48-456]()

### Multi-User and Multi-Agent Support

The HITL system supports multiple users controlling different agents. It includes tools for user management, viewport configuration for different user perspectives, and mask-based message routing.

```mermaid
classDiagram
    class Users {
        +max_user_count: int
        +activate_user(user_index): void
        +deactivate_user(user_index): void
        +is_user_active(user_index): bool
        +indices(mask): List[int]
    }
    
    class Mask {
        +NONE: int
        +ALL: int
        +from_index(index): Mask
        +all_except_index(index): Mask
    }
    
    Users --> Mask: uses
```

Sources:
- [habitat-hitl/habitat_hitl/core/client_message_manager.py:302-346]()
- [examples/hitl/rearrange_v2/rearrange_v2.py:592-603]()

## Application Life Cycle

The HITL application follows a specific lifecycle, managed by the AppState implementation:

```mermaid
stateDiagram-v2
    [*] --> Initialize: App starts
    Initialize --> OnEnter: AppState created
    OnEnter --> SimUpdate: Environment reset
    state SimUpdate {
        HandleInput --> UpdateWorld
        UpdateWorld --> UpdateAgents
        UpdateAgents --> UpdateUI
        UpdateUI --> RecordState
    }
    SimUpdate --> SimUpdate: Loop every frame
    SimUpdate --> OnExit: Episode completes/fails
    OnExit --> OnEnter: New episode
    OnExit --> [*]: App ends
```

Sources:
- [examples/hitl/rearrange_v2/rearrange_v2.py:678-745]()
- [examples/hitl/rearrange_v2/rearrange_v2.py:816-898]()

### User Interaction Flow

User interaction in the HITL system follows a flow from input capturing to agent control:

```mermaid
flowchart LR
    subgraph "Input Handling"
        UserInput["User Input
        (Mouse/Keyboard/VR)"]
        GuiInput["GuiInput
        Input abstraction"]
        RemoteState["RemoteClientState
        Remote input"]
        XRInput["XRInput
        XR input abstraction"]
    end
    
    subgraph "Interaction Processing"
        Selection["Selection
        Object selection"]
        CameraHelper["CameraHelper
        Camera control"]
        UI["UI
        User interface"]
    end
    
    subgraph "Agent Control"
        GuiController["GuiController
        Agent control interface"]
        ActHints["set_act_hints
        Action parameters"]
        Agents["Articulated Agents
        Agent movement"]
    end
    
    UserInput --> GuiInput
    UserInput --> RemoteState
    UserInput --> XRInput
    GuiInput --> Selection
    GuiInput --> CameraHelper
    GuiInput --> UI
    RemoteState --> CameraHelper
    RemoteState --> GuiInput
    RemoteState --> XRInput
    Selection --> UI
    UI --> GuiController
    CameraHelper --> GuiController
    GuiController --> ActHints
    ActHints --> Agents
```

Sources:
- [examples/hitl/rearrange_v2/ui.py:85-527]()
- [habitat-hitl/habitat_hitl/environment/camera_helper.py:16-193]()
- [habitat-hitl/habitat_hitl/core/selection.py:18-105]()
- [habitat-hitl/habitat_hitl/environment/controllers/gui_controller.py:21-104]()
- [habitat-hitl/habitat_hitl/core/gui_input.py:17-123]()
- [habitat-hitl/habitat_hitl/core/remote_client_state.py:34-596]()
- [habitat-hitl/habitat_hitl/core/xr_input.py:18-117]()

## Object and UI Interaction System

The HITL architecture includes systems for object selection, manipulation, and UI interaction:

```mermaid
classDiagram
    class UI {
        -_user_index: int
        -_world: World
        -_gui_controller: GuiController
        -_sim: RearrangeSim
        -_gui_input: GuiInput
        -_ui_settings: UISettings
        -_held_object_id: Optional[int]
        -_hover_selection: Selection
        -_click_selection: Selection
        -_place_selection: Selection
        -_ui_overlay: UIOverlay
        +on_pick: Event
        +on_place: Event
        +on_open: Event
        +on_close: Event
        +on_state_change: Event
        +update(): void
        +draw_ui(): void
        +reset(): void
        -_pick_object(object_id): void
        -_place_object(): void
        -_interact_with_object(object_id): void
        -_is_object_pickable(object_id): bool
        -_is_object_interactable(object_id): bool
    }
    
    class Selection {
        -_sim: HabitatSim
        -_gui_input: GuiInput
        -_selection_fn: Callable
        -_discriminator: Callable
        -_selected: bool
        -_object_id: Optional[int]
        -_point: Optional[Vector3]
        -_normal: Optional[Vector3]
        +selected: bool
        +object_id: Optional[int]
        +point: Optional[Vector3]
        +normal: Optional[Vector3]
        +update(): void
        +deselect(): void
    }
    
    class GuiDrawer {
        -_sim_debug_line_render: DebugLineRender
        -_client_message_manager: ClientMessageManager
        +draw_box(min_extent, max_extent, color): void
        +draw_circle(translation, radius, color): void
        +draw_transformed_line(from_pos, to_pos, from_color): void
        +draw_path_with_endpoint_circles(points, radius, color): void
    }
    
    UI --> Selection: uses
    UI --> GuiDrawer: uses
```

Sources:
- [examples/hitl/rearrange_v2/ui.py:79-524]()
- [habitat-hitl/habitat_hitl/core/selection.py:18-105]()
- [habitat-hitl/habitat_hitl/core/gui_drawer.py:16-269]()

## Configuration and Extension

The HITL system is highly configurable and extensible. Configuration is handled through YAML files, and the architecture supports creating custom applications.

| Configuration Area | Description | Example YAML Keys |
|-------------------|-------------|-------------------|
| Window Settings | Control window size, title, font | `window.width`, `window.height`, `window.title` |
| Networking | Enable/disable networking, configure ports | `networking.enable`, `networking.port` |
| Camera | First-person vs. third-person, angle limits | `camera.first_person_mode`, `camera.max_look_up_angle` |
| GUI Agents | Configure agent behavior and control | `gui_controlled_agents[].agent_index`, `gui_controlled_agents[].lin_speed` |
| Data Collection | Configure session recording | `data_collection.save_filepath_base`, `data_collection.save_episode_record` |

Sources:
- [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:1-133]()
- [examples/hitl/sim_viewer/config/sim_viewer.yaml]()

### Drivers

The `driver` configuration in `habitat_hitl.yaml` specifies which driver to use for the HITL application.
- `"LabDriver"`: Creates a full Habitat-Lab environment, including an `Env` object. This is suitable for applications that require the full Habitat-Lab task and episode management. [habitat-hitl/habitat_hitl/_internal/lab_driver.py]()
- `"SimDriver"`: Only creates a Habitat-Sim simulator. This is useful for applications that need direct simulation control without the overhead of the Habitat-Lab environment. [habitat-hitl/habitat_hitl/_internal/sim_driver.py]()

The `hitl_main` function in `habitat_hitl/core/hitl_main.py` is responsible for initializing the appropriate driver based on this configuration. [habitat-hitl/habitat_hitl/core/hitl_main.py:130-135]()

### GUI Application Loop

The `GuiApplication` class, inheriting from `magnum.platform.glfw.Application`, manages the main GUI application loop for headed HITL applications. [habitat-hitl/habitat_hitl/_internal/gui_application.py:114-115]() It handles input events, updates the simulation, and renders the scene.

The `draw_event` method is the core of the application loop, responsible for:
1. Calculating the number of simulation updates (`num_sim_updates`) based on the target steps per second (`target_sps`). [habitat-hitl/habitat_hitl/_internal/gui_application.py:145-162]()
2. Calling `_driver.sim_update(sim_dt)` for each simulation step. [habitat-hitl/habitat_hitl/_internal/gui_application.py:181]()
3. Resetting `GuiInput` after each simulation update. [habitat-hitl/habitat_hitl/_internal/gui_application.py:182]()
4. Handling application exit signals. [habitat-hitl/habitat_hitl/_internal/gui_application.py:184]()

For headless applications, the `_headless_app_loop` function in `habitat_hitl/core/hitl_main.py` provides a similar loop without GUI rendering. [habitat-hitl/habitat_hitl/core/hitl_main.py:151-194]()

### Configuration Defaults

The default configuration for HITL applications is defined in `habitat-hitl/habitat_hitl/config/hitl_defaults.yaml`. This file specifies various parameters, including:
- **`habitat_baselines`**: Defaults for evaluation and number of environments. [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:1-5]()
- **`habitat_hitl.driver`**: Specifies whether to use `LabDriver` or `SimDriver`. [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:8]()
- **`habitat_hitl.window`**: Settings for the GUI window, such as title, width, height, and font. [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:9-20]()
- **`habitat_hitl.networking`**: Configuration for the WebSocket server, including enabling/disabling, port, max client count, and discovery server settings. [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:21-63]()
- **`habitat_hitl.target_sps`**: Target steps per second for the simulation. [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:66]()
- **`habitat_hitl.experimental.headless`**: Settings for running the application without a GUI, including debug video writing and forced exit after a certain number of steps. [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:77-85]()
- **`habitat_hitl.camera`**: Camera mode (first-person or third-person) and look angle limits. [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:110-115]()
- **`habitat_hitl.gui_controlled_agents`**: A list to define which agents are controlled by the GUI. [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:118-119]()

These defaults can be overridden by application-specific configurations.

### Creating Custom HITL Applications

Creating a custom HITL application involves implementing an `AppState` class and configuring the HITL parameters. A minimal example is shown below:

```mermaid
flowchart TB
    subgraph "Custom Application Components"
        CustomAppState["Custom AppState
        Application logic"]
        AppConfig["Configuration
        YAML config"]
    end
    
    subgraph "HITL Framework"
        hitl_main["hitl_main()
        Framework entry point"]
        AppStateBase["AppState
        Base class"]
        AppService["AppService
        Service provider"]
    end
    
    CustomAppState --|implements| AppStateBase
    CustomAppState -->|uses| AppService
    AppConfig -->|configures| hitl_main
    hitl_main -->|creates| AppService
    hitl_main -->|instantiates| CustomAppState
```

Sources:
- [examples/hitl/minimal/minimal.py:16-53]()
- [habitat-hitl/README.md:1-40]()

## Conclusion

The HITL architecture provides a flexible and powerful framework for integrating human users into Habitat simulations. By separating concerns between application state, networking, user interface, and agent control, it enables a wide range of interactive applications and research scenarios.

The key strengths of the architecture include:
1. Separation of agent and user concepts
2. Flexible networking for remote interaction
3. Support for multiple viewports and perspectives
4. Integration with Habitat-Lab and Habitat-Sim
5. Extensible application state framework

These capabilities make the HITL system suitable for a variety of use cases, from user studies and data collection to interactive demonstrations and VR applications.

---

# Page: Networking and Remote Clients

# Networking and Remote Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-baselines/habitat_baselines/config/default_structured_configs.py](habitat-baselines/habitat_baselines/config/default_structured_configs.py)
- [habitat-hitl/habitat_hitl/_internal/gui_application.py](habitat-hitl/habitat_hitl/_internal/gui_application.py)
- [habitat-hitl/habitat_hitl/_internal/networking/average_rate_tracker.py](habitat-hitl/habitat_hitl/_internal/networking/average_rate_tracker.py)
- [habitat-hitl/habitat_hitl/_internal/networking/frequency_limiter.py](habitat-hitl/habitat_hitl/_internal/networking/frequency_limiter.py)
- [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py](habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py)
- [habitat-hitl/habitat_hitl/_internal/networking/keyframe_utils.py](habitat-hitl/habitat_hitl/_internal/networking/keyframe_utils.py)
- [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py](habitat-hitl/habitat_hitl/_internal/networking/networking_process.py)
- [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml](habitat-hitl/habitat_hitl/config/hitl_defaults.yaml)
- [habitat-hitl/habitat_hitl/core/client_helper.py](habitat-hitl/habitat_hitl/core/client_helper.py)
- [habitat-hitl/habitat_hitl/core/gui_input.py](habitat-hitl/habitat_hitl/core/gui_input.py)
- [habitat-hitl/habitat_hitl/core/key_mapping.py](habitat-hitl/habitat_hitl/core/key_mapping.py)
- [habitat-hitl/habitat_hitl/core/remote_client_state.py](habitat-hitl/habitat_hitl/core/remote_client_state.py)
- [habitat-hitl/habitat_hitl/core/types.py](habitat-hitl/habitat_hitl/core/types.py)
- [habitat-hitl/habitat_hitl/core/user_mask.py](habitat-hitl/habitat_hitl/core/user_mask.py)
- [habitat-hitl/habitat_hitl/core/xr_input.py](habitat-hitl/habitat_hitl/core/xr_input.py)
- [habitat-hitl/habitat_hitl/scripts/stub_client.html](habitat-hitl/habitat_hitl/scripts/stub_client.html)
- [habitat-hitl/test/test_user_mask.py](habitat-hitl/test/test_user_mask.py)

</details>



This page documents the networking system in Habitat-Lab that enables remote clients to connect to a Habitat simulation server. The system supports multi-user scenarios, VR interactions, and provides mechanisms for transferring simulation state to clients and processing remote user input.

For information on the overall HITL system architecture, see [HITL Architecture](). For UI and interaction details, see [UI and Interaction](). For session management, see [Session Management]().

## System Architecture

The networking system in Habitat-Lab employs a multi-process design to separate network operations from simulation processing, ensuring optimal performance for both.

```mermaid
graph TD
    subgraph "Main Process"
        App["Application"]
        RCS["RemoteClientState<br>Client tracking & input processing"]
        CMM["ClientMessageManager<br>Application messages"]
        IPR["InterprocessRecord<br>Inter-process communication"]
    end
    
    subgraph "Networking Process"
        NetMgr["NetworkManager<br>Connection management"]
        WSServer["WebSocket Server<br>Client connections"]
        DiscoveryServer["Discovery Server<br>UDP auto-discovery"]
        HTTPServer["HTTP Availability Server<br>Load balancer health"]
    end
    
    subgraph "Clients"
        Client1["Remote Client 1<br>Browser/Native app"]
        Client2["Remote Client 2<br>Browser/Native app"]
    end
    
    App --> RCS
    App --> CMM
    RCS --> IPR
    CMM --> IPR
    IPR <--> NetMgr
    NetMgr --> WSServer
    NetMgr --> DiscoveryServer
    NetMgr --> HTTPServer
    
    WSServer <--> Client1
    WSServer <--> Client2
```

Key components:

1.  **Main Process**:
    *   `RemoteClientState` [habitat-hitl/habitat_hitl/core/remote_client_state.py](): Tracks client state and processes input
    *   `ClientMessageManager`: Manages application-specific messages
    *   `InterprocessRecord` [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py](): Handles communication with networking process

2.  **Networking Process**:
    *   `NetworkManager` [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:99-134](): Manages client connections and message flow
    *   `WebSocket Server`: Provides client connection endpoint
    *   `Discovery Server`: Allows clients to auto-discover servers
    *   `HTTP Availability Server`: Provides status for load balancers

Sources:
- [habitat-hitl/_internal/networking/networking_process.py]()
- [habitat-hitl/_internal/networking/interprocess_record.py]()
- [habitat-hitl/habitat_hitl/core/remote_client_state.py]()

## Configuration

The networking system is configured in the YAML configuration under `habitat_hitl.networking`:

```yaml
habitat_hitl:
  networking:
    # When enabled, we run a websocket server that connects to remote clients. A HITL app with networking enabled is an "HITL server". See pick_throw_vr example app.
    enable: False
    # Number of accepted concurrent clients (multiplayer if higher than one). All connections beyond this count will be rejected. Beware that this can be different from the agent count.
    max_client_count: 1
    # Accept incoming connections by default. If disabled, connections must be activated using InterprocessRecord.enable_new_connections().
    enable_connections_by_default: True
    # We'll listen for incoming client connections at this port.
    port: 18000
    # If True, NetworkManager will wait until the application issues ClientMessageManager.signal_app_ready before sending the first gfx-replay keyframe to the client. This gives the application an opportunity to e.g. change scenes when a client connects. If False, NetworkManager will start sending keyframes immediately upon connect.
    wait_for_app_ready_signal: False
    # Used with AWS elastic load balancer (ELB) health checks. If enabled, we run a separate HTTP server that returns a code based on whether the HITL server is available to accept new client connections. Note this HTTP server doesn't serve any files or other content. Note the current HITL server implementation only handles one client at a time, so the expected behavior is that it becomes "unavailable" once it has a connected client. The HTTP server can be tested locally with e.g. curl -i 0.0.0.0:18100.
    http_availability_server:
      enable: False
      port: 18100
      # HTTP codes
      code_available: 200  # "Ok"
      code_unavailable: 503  # "Service Unavailable"
    # HITL clients may emit UDP broadcasts to auto-discover an available HITL server on the local network. If the discovery server is enabled, the HITL port will be given as a response to these broadcasts allowing for a simplified connection flow.
    discovery_server:
      enable: True
      port: 18200
    # Optionally kick an idle client after n seconds.
    client_max_idle_duration: ~
    # Override incoming client connection parameters for testing purposes.
    mock_connection_params_dict: None
    client_sync:
      # If enabled, the server main camera transform will be sent to the client. Disable if the client should control its own camera (e.g. VR), or if clients must use different camera transforms (e.g. multiplayer).
      server_camera: True
      # If enabled, the first client input is relayed to the server's GuiInput. Disable if clients have independent controls from the server.
      server_input: True
      # Enable transmission of skinned mesh poses. If 'camera.first_person_mode' is enabled, you should generally disable this as well as enable `hide_humanoid_in_gui` because the humanoid will occlude the camera.
      skinning: True
```

For VR applications, you'll typically modify these settings:

```yaml
habitat_hitl:
  networking:
    client_sync:
      # Client controls its own camera (VR headset)
      server_camera: False
      # Disable skinning for first-person VR
      skinning: False
```

Sources:
- [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:21-63]()
- [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:56-62]()

## Core Data Types

The system uses several key data structures for communication between client and server:

```mermaid
classDiagram
    class Keyframe {
        loads: Array
        creations: Array
        rigCreations: Array
        stateUpdates: Array
        metadata: Array
        rigUpdates: Array
        deletions: Array
        lightsChanged: Boolean
        lights: Array
        message: Message
    }
    
    class Message {
        uiUpdates: Object
        serverKeyframeId: Number
        isAppReady: Boolean
        ...application-specific data
    }
    
    class ClientState {
        userIndex: Number
        connectionId: Number
        input: Object
        mouse: Object
        xr: Object
        avatar: Object
        recentServerKeyframeId: Number
    }
    
    class KeyframeAndMessages {
        keyframe: Keyframe
        messages: Array~Message~
    }
    
    class ConnectionRecord {
        connectionId: Number
        userIndex: Number
        timestamp: String
        isClientReady: Boolean
    }
    
    class DisconnectionRecord {
        connectionId: Number
        userIndex: Number
        timestamp: String
    }
    
    KeyframeAndMessages "1" -- "1" Keyframe
    KeyframeAndMessages "1" -- "*" Message
    Keyframe "1" -- "1" Message
```

These types define the communication protocol between client and server:

-   `Keyframe`: Simulation state changes (server → client) [habitat-hitl/habitat_hitl/core/types.py]()
-   `Message`: Client-specific application messages [habitat-hitl/habitat_hitl/core/types.py]()
-   `ClientState`: Client input and state (client → server) [habitat-hitl/habitat_hitl/core/types.py]()
-   `KeyframeAndMessages`: Combines keyframe with per-user messages [habitat-hitl/habitat_hitl/core/types.py]()
-   `ConnectionRecord`: Information about new client connections [habitat-hitl/habitat_hitl/core/types.py]()
-   `DisconnectionRecord`: Information about terminated connections [habitat-hitl/habitat_hitl/core/types.py]()

Sources:
- [habitat-hitl/habitat_hitl/core/types.py]()
- [habitat-hitl/habitat_hitl/_internal/networking/keyframe_utils.py]()

## Client Connection Process

The connection process follows a specific sequence to establish and maintain client connections:

```mermaid
sequenceDiagram
    participant Client
    participant NetProc as Networking Process
    participant MainProc as Main Process
    
    Client->>NetProc: WebSocket Connect
    NetProc->>Client: Connection Accepted
    Client->>NetProc: Connection Record {isClientReady: true}
    NetProc->>MainProc: ConnectionRecord
    MainProc->>NetProc: Signal App Ready
    
    loop Communication
        Client->>NetProc: ClientState (input, recentServerKeyframeId)
        NetProc->>MainProc: ClientState
        MainProc->>NetProc: KeyframeAndMessages
        NetProc->>Client: Keyframes JSON
    end
    
    Client-->>NetProc: WebSocket Disconnect
    NetProc->>MainProc: DisconnectionRecord
```

1.  **Connection**:
    *   Client establishes WebSocket connection to server
    *   Server assigns user index if below `max_client_count` [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:135-154]()

2.  **Initialization**:
    *   Client sends connection record with `isClientReady: true` [habitat-hitl/habitat_hitl/scripts/stub_client.html:88-92]()
    *   Server processes connection record and notifies main process [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:418-502]()
    *   Main process may wait to send content until app is ready [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:34-35]()

3.  **Communication**:
    *   Client sends regular `ClientState` updates (input, frame acknowledgment) [habitat-hitl/habitat_hitl/scripts/stub_client.html:97-106]()
    *   Server sends `Keyframe` updates (scene changes, messages) [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:230-340]()

4.  **Disconnection**:
    *   Client disconnects or is kicked due to inactivity
    *   Server cleans up client state and notifies main process [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:504-517]()

Sources:
- [habitat-hitl/_internal/networking/networking_process.py:418-502]()
- [habitat-hitl/habitat_hitl/core/remote_client_state.py:34-164]()

## InterProcess Communication

The `InterprocessRecord` class facilitates communication between the main process and networking process through synchronized queues:

```mermaid
graph TD
    subgraph "Main Process"
        AppCode["Application Code"]
        SendKeyframe["send_keyframe_to_networking_thread()"]
        ReceiveClient["get_queued_client_states()"]
        ReceiveConn["get_queued_connection_records()"]
        ReceiveDisconn["get_queued_disconnection_records()"]
    end
    
    subgraph "Queues"
        KeyframeQueue["_keyframe_queue"]
        ClientStateQueue["_client_state_queue"]
        ConnectionQueue["_connection_record_queue"]
        DisconnectionQueue["_disconnection_record_queue"]
        KickSignalQueue["_kick_signal_queue"]
    end
    
    subgraph "Networking Process"
        NetCode["NetworkManager"]
        ReceiveKeyframe["get_queued_keyframes()"]
        SendClient["send_client_state_to_main_thread()"]
        SendConn["send_connection_record_to_main_thread()"]
        SendDisconn["send_disconnection_record_to_main_thread()"]
        ReceiveKick["get_queued_kick_signals()"]
    end
    
    AppCode --> SendKeyframe
    SendKeyframe --> KeyframeQueue
    KeyframeQueue --> ReceiveKeyframe
    ReceiveKeyframe --> NetCode
    
    NetCode --> SendClient
    SendClient --> ClientStateQueue
    ClientStateQueue --> ReceiveClient
    ReceiveClient --> AppCode
    
    NetCode --> SendConn
    SendConn --> ConnectionQueue
    ConnectionQueue --> ReceiveConn
    ReceiveConn --> AppCode
    
    NetCode --> SendDisconn
    SendDisconn --> DisconnectionQueue
    DisconnectionQueue --> ReceiveDisconn
    ReceiveDisconn --> AppCode
    
    AppCode --> KickSignalQueue
    KickSignalQueue --> ReceiveKick
    ReceiveKick --> NetCode
```

The queues are used to pass different types of data:

1.  **Keyframe Queue**: Main process sends simulation updates to networking process via `send_keyframe_to_networking_thread()` [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py:43-47]()
2.  **Client State Queue**: Networking process sends client input to main process via `send_client_state_to_main_thread()` [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py:54-57]()
3.  **Connection/Disconnection Queues**: Notify main process of client connections/disconnections via `send_connection_record_to_main_thread()` [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py:59-64]() and `send_disconnection_record_to_main_thread()` [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py:67-71]()
4.  **Kick Signal Queue**: Main process can tell networking process to disconnect specific clients via `send_kick_signal_to_networking_thread()` [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py:50-51]()

Sources:
- [habitat-hitl/_internal/networking/interprocess_record.py:18-103]()

## Input Processing

The system processes input from remote clients and makes it available to the simulation:

```mermaid
graph TD
    subgraph "Client JSON Input"
        KeyboardInput["Keyboard: buttonDown, buttonUp, buttonHeld"]
        MouseInput["Mouse: position, buttons, scrollDelta, ray"]
        XRInput["XR: controllers, origin"]
    end
    
    subgraph "RemoteClientState"
        UpdateInputState["_update_input_state()"]
        UpdateXRInputState["_update_xr_input_state()"]
        
        GuiInputs["_gui_inputs[]"]
        XRInputs["_xr_inputs[]"]
    end
    
    subgraph "Application Access"
        GetGuiInput["get_gui_input(user_index)"]
        GetXRInput["get_xr_input(user_index)"]
    end
    
    KeyboardInput --> UpdateInputState
    MouseInput --> UpdateInputState
    XRInput --> UpdateXRInputState
    
    UpdateInputState --> GuiInputs
    UpdateXRInputState --> XRInputs
    
    GuiInputs --> GetGuiInput
    XRInputs --> GetXRInput
```

The input processing workflow:

1.  **JSON Input Parsing**:
    *   `_update_input_state()` [habitat-hitl/habitat_hitl/core/remote_client_state.py:243-340]() processes keyboard and mouse input.
    *   `_update_xr_input_state()` [habitat-hitl/habitat_hitl/core/remote_client_state.py:342-439]() processes XR controller input.

2.  **Input Storage**:
    *   `GuiInput` [habitat-hitl/habitat_hitl/core/gui_input.py]() stores keyboard and mouse state.
    *   `XRInput` [habitat-hitl/habitat_hitl/core/xr_input.py]() stores XR controller and headset state.

3.  **Application Access**:
    *   `get_gui_input(user_index)` [habitat-hitl/habitat_hitl/core/remote_client_state.py:97-99]() retrieves keyboard/mouse input for a user.
    *   `get_xr_input(user_index)` [habitat-hitl/habitat_hitl/core/remote_client_state.py:105-107]() retrieves XR input for a user.

Sources:
- [habitat-hitl/habitat_hitl/core/remote_client_state.py:243-439]()
- [habitat-hitl/habitat_hitl/core/gui_input.py]()
- [habitat-hitl/habitat_hitl/core/xr_input.py]()

## Keyframe Processing

Keyframes are the primary mechanism for sending simulation state updates to clients:

```mermaid
graph TD
    subgraph "Main Process - KeyframeAndMessages Generation"
        AppGenerate["App Generates Keyframe"]
        AddMessages["Add User-specific Messages"]
        SendToNetwork["Send to Networking Thread"]
    end
    
    subgraph "Networking Process - Keyframe Processing"
        DequeueKeyframes["get_queued_keyframes()"]
        ConsolidateKeyframes["update_consolidated_keyframe()"]
        CreateUserKeyframe["get_user_keyframe() - Add user messages"]
        SendToClient["Send to Client"]
    end
    
    subgraph "Client Connection Handling"
        CheckFirstConnection["Is first keyframe for client?"]
        SendConsolidated["Send Consolidated Keyframe<br>(full state)"]
        SendIncremental["Send Incremental Keyframe<br>(changes only)"]
    end
    
    AppGenerate --> AddMessages
    AddMessages --> SendToNetwork
    SendToNetwork --> DequeueKeyframes
    DequeueKeyframes --> ConsolidateKeyframes
    ConsolidateKeyframes --> CreateUserKeyframe
    CreateUserKeyframe --> CheckFirstConnection
    
    CheckFirstConnection -->|Yes| SendConsolidated
    CheckFirstConnection -->|No| SendIncremental
    
    SendConsolidated --> SendToClient
    SendIncremental --> SendToClient
```

Key aspects of keyframe processing:

1.  **Generation**: Application creates keyframes with scene updates.
2.  **Consolidation**:
    *   Incremental keyframes are consolidated to build a complete state using `update_consolidated_keyframe()` [habitat-hitl/habitat_hitl/_internal/networking/keyframe_utils.py:12-131]().
    *   New clients receive a consolidated keyframe representing current state.
3.  **User-specific Processing**:
    *   User-specific messages are added to keyframes using `update_consolidated_messages()` [habitat-hitl/habitat_hitl/_internal/networking/keyframe_utils.py:155-164]().
4.  **Transmission**:
    *   Keyframes are sent to clients as JSON.
    *   Incremental keyframes are sent for ongoing updates.

Sources:
- [habitat-hitl/_internal/networking/keyframe_utils.py:12-190]()
- [habitat-hitl/_internal/networking/networking_process.py:230-340]()

## Multi-client Support

The system supports multiple concurrent clients through user indexing and state isolation:

```mermaid
graph TD
    subgraph "NetworkManager - Client Tracking"
        UserSlots["_user_slots Dictionary<br>Maps user_index to Client"]
        AssignUserIndex["_occupy_user_slot()"]
        FreeUserIndex["_free_user_slot()"]
    end
    
    subgraph "RemoteClientState - Per-User State"
        ClientStateHistory["_client_state_history[]"]
        GuiInputArray["_gui_inputs[]"]
        XRInputArray["_xr_inputs[]"]
        PressedUIButtons["_pressed_ui_buttons[]"]
        Textboxes["_textboxes[]"]
    end
    
    subgraph "User Mask System"
        UserMask["Mask class<br>Bitmap representation of users"]
        UserIndices["users.indices(mask)<br>Iterate over users in mask"]
    end
    
    Client1["Client 1"] --> AssignUserIndex
    Client2["Client 2"] --> AssignUserIndex
    
    AssignUserIndex --> UserSlots
    UserSlots --> FreeUserIndex
    
    UserSlots --> ClientStateHistory
    UserSlots --> GuiInputArray
    UserSlots --> XRInputArray
    UserSlots --> PressedUIButtons
    UserSlots --> Textboxes
    
    ClientStateHistory --> UserMask
    GuiInputArray --> UserMask
    XRInputArray --> UserMask
    UserMask --> UserIndices
```

Key aspects of multi-client support:

1.  **User Management**:
    *   `_occupy_user_slot()` [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:135-154]() assigns the lowest available user index.
    *   `_free_user_slot()` [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:156-166]() releases user index on disconnection.

2.  **Per-User State**:
    *   Each user has their own input state, history, and preferences.
    *   Arrays indexed by user\_index store per-user state, e.g., `_gui_inputs` [habitat-hitl/habitat_hitl/core/remote_client_state.py:61-62](), `_xr_inputs` [habitat-hitl/habitat_hitl/core/remote_client_state.py:63](), `_client_state_history` [habitat-hitl/habitat_hitl/core/remote_client_state.py:64](), `_pressed_ui_buttons` [habitat-hitl/habitat_hitl/core/remote_client_state.py:58](), and `_textboxes` [habitat-hitl/habitat_hitl/core/remote_client_state.py:59]().

3.  **User Masking**:
    *   The `Mask` class [habitat-hitl/habitat_hitl/core/user_mask.py:14-60]() provides a bitmap representation for efficient operations on user sets.
    *   `Users.indices(mask)` [habitat-hitl/habitat_hitl/core/user_mask.py:87-100]() provides iteration over users in a mask.

Sources:
- [habitat-hitl/_internal/networking/networking_process.py:135-166]()
- [habitat-hitl/habitat_hitl/core/remote_client_state.py:58-85]()
- [habitat-hitl/habitat_hitl/core/user_mask.py]()

## Discovery and Availability

The system includes mechanisms for client discovery and server availability:

```mermaid
graph TD
    subgraph "Client Discovery Flow"
        Client["Client"]
        UDPBroadcast["UDP Broadcast: Who's available?"]
        UDPResponse["UDP Response: Port 18000"]
        ConnectWS["Connect to WebSocket"]
    end
    
    subgraph "Server Components"
        DiscoveryServer["DiscoveryProtocol<br>UDP Port 18200"]
        WebSocketServer["WebSocketServer<br>Port 18000"]
        HTTPServer["HTTP Availability Server<br>Port 18100"]
    end
    
    subgraph "Load Balancer Integration"
        LB["Load Balancer"]
        HealthCheck["GET /"]
        StatusCheck["GET /status"]
    end
    
    Client --> UDPBroadcast
    UDPBroadcast --> DiscoveryServer
    DiscoveryServer --> UDPResponse
    UDPResponse --> Client
    Client --> ConnectWS
    ConnectWS --> WebSocketServer
    
    LB --> HealthCheck
    HealthCheck --> HTTPServer
    LB --> StatusCheck
    StatusCheck --> HTTPServer
```

Server discovery and availability features:

1.  **Discovery Server**:
    *   Listens for UDP broadcasts on port 18200 [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:49]().
    *   Responds with the WebSocket server port [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:520-552]().
    *   Enables auto-discovery on local networks.

2.  **HTTP Availability Server**:
    *   Provides HTTP endpoint for load balancers [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:37-44]().
    *   Reports server status (available/unavailable) [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:555-598]().
    *   Returns detailed state via `/status` endpoint.

3.  **Availability Control**:
    *   `enable_new_connections()` [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py:35-38]() programmatically controls connection acceptance.
    *   `new_connections_allowed()` [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py:40-41]() checks if the server can accept new clients.

Sources:
- [habitat-hitl/_internal/networking/networking_process.py:520-552]()
- [habitat-hitl/_internal/networking/networking_process.py:555-598]()
- [habitat-hitl/_internal/networking/interprocess_record.py:35-41]()

## Client Implementation Guide

To connect to a Habitat-HITL server, clients must implement:

```mermaid
graph TD
    subgraph "Required Client Implementation"
        Connect["1. WebSocket Connection"]
        SendReady["2. Send Connection Record"]
        ClientLoop["3. Client Loop"]
    end
    
    subgraph "Client Loop Details"
        ReceiveKeyframes["Receive & Parse Keyframes"]
        ProcessKeyframes["Process Scene Updates"]
        GatherInput["Gather User Input"]
        SendClientState["Send Client State"]
    end
    
    Connect --> SendReady
    SendReady --> ClientLoop
    
    ClientLoop --> ReceiveKeyframes
    ReceiveKeyframes --> ProcessKeyframes
    ProcessKeyframes --> GatherInput
    GatherInput --> SendClientState
    SendClientState --> ReceiveKeyframes
```

Minimal client implementation requires:

1.  **WebSocket Connection**:
    ```javascript
    const ws = new WebSocket('ws://server-ip:18000');
    ```
    [habitat-hitl/habitat_hitl/scripts/stub_client.html:75]()

2.  **Connection Record**:
    ```javascript
    ws.onopen = function() {
      let connectionParams = {
        isClientReady: true
      };
      ws.send(JSON.stringify(connectionParams));
    };
    ```
    [habitat-hitl/habitat_hitl/scripts/stub_client.html:81-92]()

3.  **Keyframe Processing**:
    ```javascript
    ws.onmessage = function(event) {
      const data = JSON.parse(event.data);
      if (data.keyframes) {
        for (const keyframe of data.keyframes) {
          // Process keyframe (render scene updates)
          if (keyframe.message && keyframe.message.serverKeyframeId) {
            recentServerKeyframeId = keyframe.message.serverKeyframeId;
          }
        }
      }
    };
    ```
    [habitat-hitl/habitat_hitl/scripts/stub_client.html:123-137]()

4.  **Client State Updates**:
    ```javascript
    // Send regularly (e.g., every 100ms)
    function sendClientState() {
      const clientState = {
        input: {
          buttonDown: [],
          buttonUp: [],
          buttonHeld: []
        },
        mouse: {
          buttons: {
            buttonDown: [],
            buttonUp: [],
            buttonHeld: []
          }
        },
        recentServerKeyframeId: recentServerKeyframeId
      };
      ws.send(JSON.stringify(clientState));
    }
    ```
    [habitat-hitl/habitat_hitl/scripts/stub_client.html:97-106]()

A reference implementation is provided in `habitat-hitl/habitat_hitl/scripts/stub_client.html` [habitat-hitl/habitat_hitl/scripts/stub_client.html]().

Sources:
- [habitat-hitl/habitat_hitl/scripts/stub_client.html]()

## Advanced Features

The networking system includes several advanced features for specific use cases:

### Idle Client Management

```mermaid
graph TD
    subgraph "Client Helper"
        ClientActivity["Track Client Activity"]
        CheckIdle["Check Idle Time"]
        WarnClient["Show Warning"]
        KickClient["Kick Idle Client"]
    end
    
    subgraph "RemoteClientState"
        KickMethod["kick(user_mask)"]
        SendKickSignal["_interprocess_record.send_kick_signal_to_networking_thread()"]
    end
    
    subgraph "NetworkManager"
        ReceiveKick["get_queued_kick_signals()"]
        CloseSocket["Close WebSocket"]
    end
    
    ClientActivity --> CheckIdle
    CheckIdle -->|Idle > threshold/2| WarnClient
    CheckIdle -->|Idle > threshold| KickClient
    
    KickClient --> KickMethod
    KickMethod --> SendKickSignal
    SendKickSignal --> ReceiveKick
    ReceiveKick --> CloseSocket
```

The system can automatically kick idle clients:
-   `client_max_idle_duration` [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:51]() config parameter sets the timeout.
-   Warning shown when idle time exceeds half the timeout.
-   `ClientHelper` [habitat-hitl/habitat_hitl/core/client_helper.py]() tracks activity and handles warnings/kicks. The `kick()` method in `RemoteClientState` [habitat-hitl/habitat_hitl/core/remote_client_state.py:589-596]() sends a kick signal to the networking process.

Sources:
- [habitat-hitl/habitat_hitl/core/client_helper.py]()
- [habitat-hitl/habitat_hitl/core/remote_client_state.py:589-596]()

### Application Ready Signal

Applications can delay sending keyframes to clients until the application is ready:
-   `wait_for_app_ready_signal` [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:34-35]() config parameter enables this feature.
-   `ClientMessageManager.signal_app_ready()` indicates application is ready.
-   Useful for ensuring the application has loaded necessary resources.

Sources:
- [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:34-35]()
- [habitat-hitl/_internal/networking/networking_process.py:434-436]()

### Client-Server Synchronization Options

The system provides options for controlling synchronization between client and server:
-   `server_camera` [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:57](): If enabled, the server main camera transform will be sent to the client.
-   `server_input` [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:59](): If enabled, the first client input is relayed to the server's `GuiInput`.
-   `skinning` [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:61](): Enables transmission of skinned mesh poses.

These options can be configured based on the application requirements, such as disabling server camera for VR applications where the client controls its own camera.

Sources:
- [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:56-62]()

## Summary

The Habitat-HITL networking system provides a comprehensive framework for connecting remote clients to a Habitat simulation. Key features include:

-   WebSocket-based client-server communication
-   Multi-process architecture for optimal performance
-   Support for multiple concurrent clients
-   Efficient state synchronization through keyframes
-   Flexible input handling for keyboard, mouse, and VR
-   Discovery and availability mechanisms for easy deployment

This system enables multiplayer and VR applications built on top of the Habitat simulation platform.

Sources:
- [habitat-hitl/_internal/networking/networking_process.py]()
- [habitat-hitl/habitat_hitl/core/remote_client_state.py]()
- [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py]()
- [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml]()

---

# Page: UI and Interaction

# UI and Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hitl/basic_viewer/basic_viewer.py](examples/hitl/basic_viewer/basic_viewer.py)
- [examples/hitl/experimental/xr_reader/README.md](examples/hitl/experimental/xr_reader/README.md)
- [examples/hitl/experimental/xr_reader/config/xr_reader.yaml](examples/hitl/experimental/xr_reader/config/xr_reader.yaml)
- [examples/hitl/experimental/xr_reader/xr_reader.py](examples/hitl/experimental/xr_reader/xr_reader.py)
- [examples/hitl/minimal/minimal.py](examples/hitl/minimal/minimal.py)
- [examples/hitl/pick_throw_vr/pick_throw_vr.py](examples/hitl/pick_throw_vr/pick_throw_vr.py)
- [examples/hitl/rearrange/rearrange.py](examples/hitl/rearrange/rearrange.py)
- [examples/hitl/rearrange_v2/config/dataset.yaml](examples/hitl/rearrange_v2/config/dataset.yaml)
- [examples/hitl/rearrange_v2/config/experiment/habitat_llm_base.yaml](examples/hitl/rearrange_v2/config/experiment/habitat_llm_base.yaml)
- [examples/hitl/rearrange_v2/config/experiment/habitat_llm_multi.yaml](examples/hitl/rearrange_v2/config/experiment/habitat_llm_multi.yaml)
- [examples/hitl/rearrange_v2/config/hitl_multi.yaml](examples/hitl/rearrange_v2/config/hitl_multi.yaml)
- [examples/hitl/rearrange_v2/config/hitl_single.yaml](examples/hitl/rearrange_v2/config/hitl_single.yaml)
- [examples/hitl/rearrange_v2/ui_overlay.py](examples/hitl/rearrange_v2/ui_overlay.py)
- [habitat-hitl/habitat_hitl/app_states/app_state_tutorial.py](habitat-hitl/habitat_hitl/app_states/app_state_tutorial.py)
- [habitat-hitl/habitat_hitl/core/gui_drawer.py](habitat-hitl/habitat_hitl/core/gui_drawer.py)
- [habitat-hitl/habitat_hitl/core/text_drawer.py](habitat-hitl/habitat_hitl/core/text_drawer.py)
- [habitat-hitl/habitat_hitl/environment/camera_helper.py](habitat-hitl/habitat_hitl/environment/camera_helper.py)
- [habitat-hitl/habitat_hitl/environment/controllers/gui_controller.py](habitat-hitl/habitat_hitl/environment/controllers/gui_controller.py)
- [habitat-hitl/habitat_hitl/environment/gui_navigation_helper.py](habitat-hitl/habitat_hitl/environment/gui_navigation_helper.py)
- [habitat-hitl/habitat_hitl/environment/gui_pick_helper.py](habitat-hitl/habitat_hitl/environment/gui_pick_helper.py)
- [habitat-hitl/habitat_hitl/environment/gui_throw_helper.py](habitat-hitl/habitat_hitl/environment/gui_throw_helper.py)

</details>



This page documents the user interface and interaction systems in Habitat-Lab, focusing specifically on how users interact with simulated environments through input controls, object manipulation, and visual feedback. For information about HITL (Human-in-the-Loop) architecture, see [HITL Architecture](), and for networking details, see [Networking and Remote Clients]().

## UI and Interaction Overview

The Habitat-Lab UI and Interaction system provides components for interacting with simulated environments. It enables users to select objects, move through environments, manipulate objects, and receive visual feedback. The system is designed to support both desktop (keyboard/mouse) and VR interfaces.

```mermaid
graph TD
    subgraph "User Interface Components"
        UI["UI Class"]
        Selection["Selection System"]
        UIOverlay["UIOverlay"]
        GuiDrawer["GuiDrawer"]
        TextDrawer["TextDrawer"]
    end

    subgraph "Input Management"
        GuiInput["GuiInput"]
        KeyMapping["Key Mapping"]
    end

    subgraph "Agent Control"
        GUIControllers["GUI Controllers"]
        CameraHelper["CameraHelper"]
        GUINavHelper["GuiNavigationHelper"]
        GuiThrowHelper["GuiThrowHelper"]
    end

    subgraph "Object Interaction"
        ObjStateMani["Object State Manipulator"]
        PickPlace["Pick/Place System"]
    end

    GUI["User Input (Mouse/Keyboard/VR)"] --> GuiInput
    GuiInput --> UI
    GuiInput --> CameraHelper
    GuiInput --> Selection
    UI --> Selection
    UI --> UIOverlay
    UI --> PickPlace
    UI --> ObjStateMani
    CameraHelper --> GUIControllers
    UI --> GUIControllers
    GUINavHelper --> GuiDrawer
    GuiThrowHelper --> GuiDrawer
    GuiDrawer --> ClientMsgMgr["ClientMessageManager"]
    TextDrawer --> ClientMsgMgr
    KeyMapping --> GuiInput
```

Sources: [examples/hitl/rearrange_v2/ui_overlay.py:49-73](), [habitat-hitl/habitat_hitl/core/selection.py](), [habitat-hitl/habitat_hitl/core/gui_drawer.py:16-272](), [habitat-hitl/habitat_hitl/core/text_drawer.py:96-145](), [habitat-hitl/habitat_hitl/environment/camera_helper.py:16-193](), [habitat-hitl/habitat_hitl/environment/gui_navigation_helper.py:20-317](), [habitat-hitl/habitat_hitl/environment/gui_throw_helper.py](), [habitat-hitl/habitat_hitl/environment/controllers/gui_controller.py:21-471]()

## Core UI Components

### UI Class

The `UI` class is the central component for user interaction in the HITL system. It handles object selection, picking/placing objects, and modifying object states.

```mermaid
classDiagram
    class UI {
        +UISettings ui_settings
        +update()
        +draw_ui()
        +reset()
        +on_pick Event
        +on_place Event
        +on_open Event
        +on_close Event
        +on_state_change Event
        -_pick_object(object_id)
        -_place_object()
        -_interact_with_object(object_id)
        -_is_object_pickable(object_id)
    }

    class Selection {
        +selected bool
        +object_id int
        +point Vector3
        +normal Vector3
        +update()
        +deselect()
    }

    class UISettings {
        +can_change_object_states bool
        +highlight_default_receptacles bool
    }

    UI o-- Selection : Uses
    UI --> UISettings : Configured by
    UI --> World : Queries
```

Sources: [examples/hitl/rearrange_v2/ui_overlay.py:30-47]()

### Selection System

The `Selection` class handles object selection via raycasting, allowing users to interact with objects in the environment.

```mermaid
sequenceDiagram
    participant GUI as GUI Input
    participant Sel as Selection
    participant Sim as Simulator
    
    GUI->>Sel: Mouse position/click
    Sel->>Sim: Cast ray
    Sim->>Sel: Return hit information
    Sel->>Sel: Apply discriminator function
    Note right of Sel: Filter out non-selectable objects
    Sel->>GUI: Selection result (object_id, point, normal)
```

Sources: [habitat-hitl/habitat_hitl/core/selection.py:17-125]()

### Camera Helper

The `CameraHelper` manages camera control, enabling users to navigate the environment from different perspectives. It handles both first-person and third-person camera modes, adjusting yaw, pitch, and zoom based on user input.
The `_camera_pitch_and_yaw_wasd_control()` method updates camera pitch and yaw based on `KeyCode.I`, `KeyCode.K`, `KeyCode.A`, and `KeyCode.D` inputs [habitat-hitl/habitat_hitl/environment/camera_helper.py:61-77](). The `_camera_pitch_and_yaw_mouse_control()` method updates pitch and yaw based on mouse movement when `KeyCode.R` or `MouseButton.MIDDLE` is pressed [habitat-hitl/habitat_hitl/environment/camera_helper.py:79-98](). Zoom is controlled by mouse scroll offset [habitat-hitl/habitat_hitl/environment/camera_helper.py:115-134]().

```mermaid
classDiagram
    class CameraHelper {
        -_first_person_mode bool
        -_lookat_offset_yaw float
        -_lookat_offset_pitch float
        -_cam_zoom_dist float
        +update(base_pos, dt)
        +get_cam_transform() mn.Matrix4
        +get_eye_pos() mn.Vector3
        +get_lookat_pos() mn.Vector3
        +get_cam_forward_vector() mn.Vector3
        +get_xz_forward() mn.Vector3
        -_camera_pitch_and_yaw_wasd_control()
        -_camera_pitch_and_yaw_mouse_control()
    }
```

Sources: [habitat-hitl/habitat_hitl/environment/camera_helper.py:16-193]()

## Object Interaction

### Picking and Placing Objects

The system enables users to pick up objects and place them at valid locations in the environment. In `AppStateRearrange` and `AppStatePickThrowVr`, the `_held_target_obj_idx` variable tracks the currently held object [examples/hitl/rearrange/rearrange.py:67](), [examples/hitl/pick_throw_vr/pick_throw_vr.py:66](). Pressing `KeyCode.SPACE` can trigger a grasp or drop action [examples/hitl/rearrange/rearrange.py:145-166](). The `GuiThrowHelper` assists in throwing objects by calculating a throw velocity [habitat-hitl/habitat_hitl/environment/gui_throw_helper.py]().

```mermaid
flowchart TD
    Start["User input (double-click/Spacebar)"] --> CheckPickable["Check if object is pickable"]
    CheckPickable -- Yes --> CheckReach["Check if within reach"]
    CheckReach -- Yes --> PickObject["Pick object"]
    PickObject --> UpdateUI["Update UI state"]
    
    Start2["User input (right-click/Spacebar)"] --> HoldingObject{"Is holding object?"}
    HoldingObject -- Yes --> CheckPlacement["Check if valid placement location"]
    CheckPlacement -- Yes --> PlaceObject["Place object"]
    PlaceObject --> UpdateRelationships["Update kinematic relationships"]
    
    CheckPickable -- No --> End["End"]
    CheckReach -- No --> End
    HoldingObject -- No --> End
    CheckPlacement -- No --> End
```

Sources: [examples/hitl/rearrange_v2/ui_overlay.py:30-47](), [examples/hitl/rearrange/rearrange.py:145-166](), [examples/hitl/pick_throw_vr/pick_throw_vr.py:159-177]()

### Object State Manipulation

The system allows interaction with object states (opening/closing containers, toggling power, etc.). The `ObjectStateControl` dataclass holds information for displaying and manipulating object states [examples/hitl/rearrange_v2/ui_overlay.py:30-47](). The `UIOverlay` class provides methods to update panels displaying object information and controls [examples/hitl/rearrange_v2/ui_overlay.py:171-209]().

```mermaid
flowchart TD
    Start["User input (double-click)"] --> CheckInteractable["Check if object is interactable"]
    CheckInteractable -- Yes --> CheckReach["Check if within reach"]
    CheckReach -- Yes --> CheckState["Check current state"]
    
    CheckState -- "Open" --> CloseObject["Close object"]
    CheckState -- "Closed" --> OpenObject["Open object"]
    
    CloseObject --> UpdateKinematic["Update kinematic relationships"]
    OpenObject --> UpdateKinematic
    
    CheckInteractable -- No --> End["End"]
    CheckReach -- No --> End
```

Sources: [examples/hitl/rearrange_v2/ui_overlay.py:30-47]()

## User Input Handling

### GUI Input

The `GuiInput` class processes raw input from mouse, keyboard, or VR controllers, providing a unified interface for all input sources.

| Input Type | Handling Method | Description |
|------------|----------------|-------------|
| Mouse Movement | `get_mouse_position()` | Current mouse position |
| Mouse Clicks | `get_mouse_button()`, `get_mouse_button_down()`, `get_mouse_button_up()` | Mouse button states |
| Keyboard | `get_key()`, `get_key_down()`, `get_key_up()` | Keyboard key states |
| Mouse Ray | `mouse_ray` | Ray cast from camera through mouse position |
| VR Input | Remote client state | Processed through networking layer |

Sources: [examples/hitl/rearrange_v2/rearrange_v2.py:232-313](), [habitat-hitl/habitat_hitl/core/key_mapping.py]()

## Navigation System

The navigation system allows users to move around the environment. The `GuiNavigationHelper` class provides utilities for drawing navigation hints and calculating paths for humanoid agents [habitat-hitl/habitat_hitl/environment/gui_navigation_helper.py:20-317](). It uses the `PathFinder` to snap target positions to the navmesh and find shortest paths [habitat-hitl/habitat_hitl/environment/gui_navigation_helper.py:76-90]().

```mermaid
graph TD
    subgraph "Navigation Components"
        NavHelper["GuiNavigationHelper"]
        CamHelper["CameraHelper"]
        PathFinder["PathFinder"]
    end

    subgraph "User Input"
        MouseInput["Mouse Input"]
        KeyboardInput["Keyboard Input"]
        VRInput["VR Input"]
    end

    subgraph "Navigation Logic"
        WalkHints["Walk Hints"]
        PathViz["Path Visualization"]
    end

    MouseInput --> NavHelper
    KeyboardInput --> NavHelper
    VRInput --> NavHelper
    NavHelper --> PathFinder
    PathFinder --> WalkHints
    NavHelper --> PathViz
    CamHelper --> NavHelper
    WalkHints --> GUIController["GUI Controller"]
```

Sources: [habitat-hitl/habitat_hitl/environment/gui_navigation_helper.py:20-317]()

## Visual Feedback System

The system provides visual feedback to users through highlights, outlines, and UI elements:

### GuiDrawer

The `GuiDrawer` renders visual elements like circles, boxes, and lines to indicate interaction possibilities. It can render directly to the simulator's debug line renderer or send messages to remote clients [habitat-hitl/habitat_hitl/core/gui_drawer.py:29-35](). For example, `draw_circle()` can highlight a target object [examples/hitl/rearrange/rearrange.py:125-127]() or a camera look-at point [examples/hitl/basic_viewer/basic_viewer.py:71-76]().

```mermaid
classDiagram
    class GuiDrawer {
        +draw_circle(translation, radius, color, num_segments, normal, billboard)
        +draw_box(min_extent, max_extent, color)
        +draw_transformed_line(from_pos, to_pos, from_color, to_color)
        +draw_path_with_endpoint_circles(points, radius, color)
        +push_transform(transform)
        +pop_transform()
    }
```

Sources: [habitat-hitl/habitat_hitl/core/gui_drawer.py:16-272]()

### TextDrawer

The `TextDrawer` is responsible for rendering text on the screen. It supports different alignments (`TextOnScreenAlignment`) and can send text messages to remote clients via the `ClientMessageManager` [habitat-hitl/habitat_hitl/core/text_drawer.py:87-91](). The `HeadlessTextDrawer` is a stub for environments without a graphical display [habitat-hitl/habitat_hitl/core/text_drawer.py:72-91]().

```mermaid
classDiagram
    class AbstractTextDrawer {
        <<abstract>>
        -_client_message_manager ClientMessageManager
        +add_text(text_to_add, alignment, text_delta_x, text_delta_y, destination_mask)
    }

    class HeadlessTextDrawer {
        +add_text(...)
    }

    class TextDrawer {
        -_text_transform_pairs List~Tuple~
        -_framebuffer_size mn.Vector2i
        -_display_font text.Font
        -_glyph_cache text.GlyphCacheGL
        -_shader shaders.VectorGL2D
        -_window_text text.Renderer2D
        +add_text(...)
    }

    AbstractTextDrawer <|-- HeadlessTextDrawer
    AbstractTextDrawer <|-- TextDrawer
```

Sources: [habitat-hitl/habitat_hitl/core/text_drawer.py:54-175]()

### UIOverlay

The `UIOverlay` class manages the display of various UI panels for a specific user, such as instructions, controls, and hovered object information [examples/hitl/rearrange_v2/ui_overlay.py:49-73](). It uses the `UIManager` to draw elements on canvases [examples/hitl/rearrange_v2/ui_overlay.py:86-131]().

```mermaid
classDiagram
    class UIOverlay {
        -_ui_manager UIManager
        -_buttons Dict~str, Callable~
        -_user_index int
        -_dest_mask Mask
        +update()
        +reset()
        +update_instructions_panel(instructions, warning_text, is_help_shown)
        +update_controls_panel(controls)
        +update_hovered_object_info_panel(object_category_name, object_states, primary_region_name)
    }
```

Sources: [examples/hitl/rearrange_v2/ui_overlay.py:49-73]()

### ClientMessageManager

For networked applications, the `ClientMessageManager` handles sending visual updates to clients:

```mermaid
classDiagram
    class ClientMessageManager {
        +add_highlight(pos, radius, normal, billboard, color)
        +add_line(a, b, from_color, to_color)
        +add_text(text, pos)
        +draw_object_outline(priority, color, line_width, object_ids)
        +set_viewport_properties(viewport_id, viewport_rect_xywh, visible_layer_ids)
        +update_camera_transform(cam_transform, viewport_id)
    }
```

Sources: [habitat-hitl/habitat_hitl/core/client_message_manager.py:48-456]()

## Agent Control

The system provides controllers for different agent types (robots, humanoids). `GuiRobotController` handles robot movement and turning based on GUI input and camera yaw [habitat-hitl/habitat_hitl/environment/controllers/gui_controller.py:121-135](). `GuiHumanoidController` manages humanoid animations for walking, picking, and placing objects [habitat-hitl/habitat_hitl/environment/controllers/gui_controller.py:164-185]().

```mermaid
classDiagram
    class GuiController {
        <<abstract>>
        +is_grasped
        +on_environment_reset()
        +set_act_hints(walk_dir, distance_multiplier, grasp_obj_idx, do_drop, cam_yaw, throw_vel, reach_pos)
    }
    
    class GuiRobotController {
        +act(obs, env)
    }
    
    class GuiHumanoidController {
        +get_base_translation()
        +get_articulated_agent()
        +_get_grasp_mgr()
    }
    
    GuiController <|-- GuiRobotController
    GuiController <|-- GuiHumanoidController
```

Sources: [habitat-hitl/habitat_hitl/environment/controllers/gui_controller.py:21-471]()

## Data Flow Between UI Components

```mermaid
graph TD
    subgraph "User Input Layer"
        UserInput["User Input"]
        GuiInput["GuiInput"]
    end

    subgraph "UI Processing Layer"
        UI["UI Class"]
        Selection["Selection"]
        UIOverlay["UIOverlay"]
        TextDrawer["TextDrawer"]
    end

    subgraph "Agent Control Layer"
        GUIController["GUI Controller"]
        CameraHelper["CameraHelper"]
        GuiNavigationHelper["GuiNavigationHelper"]
        GuiThrowHelper["GuiThrowHelper"]
    end

    subgraph "Visual Feedback Layer"
        GuiDrawer["GUI Drawer"]
        ClientMessageManager["Client Message Manager"]
    end

    subgraph "Simulation Layer"
        Simulator["Habitat Simulator"]
        World["World"]
    end

    UserInput --> GuiInput
    GuiInput --> UI
    GuiInput --> Selection
    GuiInput --> CameraHelper
    UI --> Selection
    UI --> UIOverlay
    UI --> TextDrawer
    UI --> GUIController
    UI --> GuiDrawer
    Selection --> Simulator
    CameraHelper --> GUIController
    GUIController --> Simulator
    GuiNavigationHelper --> GUIController
    GuiThrowHelper --> GUIController
    GuiDrawer --> ClientMessageManager
    TextDrawer --> ClientMessageManager
    UI --> World
    World --> Simulator
```

Sources: [examples/hitl/rearrange_v2/rearrange_v2.py:573-968](), [examples/hitl/rearrange_v2/ui_overlay.py:49-73](), [habitat-hitl/habitat_hitl/core/text_drawer.py:54-175](), [habitat-hitl/habitat_hitl/environment/gui_navigation_helper.py:20-317](), [habitat-hitl/habitat_hitl/environment/gui_throw_helper.py]()

## Application State Management

The `AppStateRearrangeV2` class coordinates user interaction with the environment. It manages `UserData` and `AgentData` for each user, handling their UI, camera, and controller states [examples/hitl/rearrange_v2/rearrange_v2.py:573-968]().

```mermaid
classDiagram
    class AppStateRearrangeV2 {
        -_user_data List~UserData~
        -_agent_data List~AgentData~
        +sim_update(dt, post_sim_update_dict)
        +on_environment_reset(episode_recorder_dict)
        -_update_grasping_and_set_act_hints(user_index)
        -_update_ui_overlay(user_index)
        -_is_episode_finished()
    }
    
    class UserData {
        +agent_data AgentData
        +ui UI
        +camera_helper CameraHelper
        +end_episode_form EndEpisodeForm
        +update(dt)
    }
    
    class AgentData {
        +agent_controller Controller
        +agent_index int
        +task_instruction str
        +episode_completion_status EpisodeCompletionStatus
        +update_camera_transform(global_cam_transform)
    }
    
    AppStateRearrangeV2 "1" --> "*" UserData : manages
    AppStateRearrangeV2 "1" --> "*" AgentData : manages
    UserData "1" --> "1" AgentData : references
    UserData "1" --> "1" UI : owns
```

Sources: [examples/hitl/rearrange_v2/rearrange_v2.py:573-968]()

## Integration with Other Systems

The UI and Interaction system integrates with other Habitat-Lab components:

| Component | Integration |
|-----------|------------|
| Habitat Env | Provides the environment to interact with |
| Sensors | Provides observations of the environment |
| Agents | Controls articulated agents in the environment |
| Task | Provides goals and success metrics |
| HITL Networking | Enables remote client interaction |

Sources: [habitat-hitl/README.md:1-137]()

## Example Use Cases

### Desktop Applications

1.  **Rearrange**: Interactive object rearrangement task. The `AppStateRearrange` class manages the interaction logic, including grasping and placing objects, and displaying navigation hints [examples/hitl/rearrange/rearrange.py:31-530]().
2.  **Basic Viewer**: Simple environment viewer. `AppStateBasicViewer` allows camera movement and pausing/stepping the simulation [examples/hitl/basic_viewer/basic_viewer.py:19-215]().
3.  **Minimal**: Minimal example application. `AppStateMinimal` demonstrates basic environment stepping and camera setup [examples/hitl/minimal/minimal.py:16-53]().

Sources: [examples/hitl/rearrange/rearrange.py:31-530](), [examples/hitl/basic_viewer/basic_viewer.py:19-215](), [examples/hitl/minimal/minimal.py:16-53]()

### VR Applications

1.  **Pick Throw VR**: Object picking and throwing with VR support. `AppStatePickThrowVr` handles remote client input for grasping and throwing objects, and visualizes grasp previews [examples/hitl/pick_throw_vr/pick_throw_vr.py:44-674]().
2.  **XR Reader**: Experimental application for XR input handling. This application demonstrates how to read and process XR input data [examples/hitl/experimental/xr_reader/xr_reader.py]().

Sources: [examples/hitl/pick_throw_vr/pick_throw_vr.py:44-674](), [examples/hitl/experimental/xr_reader/xr_reader.py]()

## Implementing Custom Interactions

To implement custom interactions, you can extend existing UI components or create new ones. For example, to add new UI elements, you would interact with the `UIManager` through an `UIOverlay` instance [examples/hitl/rearrange_v2/ui_overlay.py:59](). Custom input handling can be integrated by checking `GuiInput` states [habitat-hitl/habitat_hitl/core/gui_input.py]().

```mermaid
flowchart TD
    Step1["Create a custom UI class extending UI"] --> Step2["Define new interaction methods"]
    Step2 --> Step3["Register callbacks for events"]
    Step3 --> Step4["Implement visual feedback"]
    Step4 --> Step5["Connect to agent controllers"]
```

Sources: [examples/hitl/rearrange_v2/ui_overlay.py:49-73]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hitl/rearrange_v2/app_data.py](examples/hitl/rearrange_v2/app_data.py)
- [examples/hitl/rearrange_v2/app_state_base.py](examples/hitl/rearrange_v2/app_state_base.py)
- [examples/hitl/rearrange_v2/app_state_end_session.py](examples/hitl/rearrange_v2/app_state_end_session.py)
- [examples/hitl/rearrange_v2/app_state_feedback.py](examples/hitl/rearrange_v2/app_state_feedback.py)
- [examples/hitl/rearrange_v2/app_state_load_episode.py](examples/hitl/rearrange_v2/app_state_load_episode.py)
- [examples/hitl/rearrange_v2/app_state_lobby.py](examples/hitl/rearrange_v2/app_state_lobby.py)
- [examples/hitl/rearrange_v2/app_state_reset.py](examples/hitl/rearrange_v2/app_state_reset.py)
- [examples/hitl/rearrange_v2/app_state_start_screen.py](examples/hitl/rearrange_v2/app_state_start_screen.py)
- [examples/hitl/rearrange_v2/app_state_start_session.py](examples/hitl/rearrange_v2/app_state_start_session.py)
- [examples/hitl/rearrange_v2/app_states.py](examples/hitl/rearrange_v2/app_states.py)
- [examples/hitl/rearrange_v2/habitat_llm_loader.py](examples/hitl/rearrange_v2/habitat_llm_loader.py)
- [examples/hitl/rearrange_v2/main.py](examples/hitl/rearrange_v2/main.py)
- [examples/hitl/rearrange_v2/metrics.py](examples/hitl/rearrange_v2/metrics.py)
- [examples/hitl/rearrange_v2/s3_upload.py](examples/hitl/rearrange_v2/s3_upload.py)
- [examples/hitl/rearrange_v2/session.py](examples/hitl/rearrange_v2/session.py)
- [examples/hitl/rearrange_v2/session_recorder.py](examples/hitl/rearrange_v2/session_recorder.py)
- [examples/hitl/rearrange_v2/state_machine.py](examples/hitl/rearrange_v2/state_machine.py)
- [examples/hitl/rearrange_v2/util.py](examples/hitl/rearrange_v2/util.py)
- [habitat-hitl/habitat_hitl/core/serialize_utils.py](habitat-hitl/habitat_hitl/core/serialize_utils.py)
- [habitat-hitl/habitat_hitl/core/ui_elements.py](habitat-hitl/habitat_hitl/core/ui_elements.py)
- [habitat-hitl/test/rearrange_v2/conftest.py](habitat-hitl/test/rearrange_v2/conftest.py)
- [habitat-hitl/test/rearrange_v2/test_app_state_start_session.py](habitat-hitl/test/rearrange_v2/test_app_state_start_session.py)
- [habitat-hitl/test/rearrange_v2/test_s3_upload.py](habitat-hitl/test/rearrange_v2/test_s3_upload.py)

</details>



This document describes the session management system within Habitat-Lab's Human-in-the-Loop (HITL) framework. It focuses on how user sessions are created, tracked, recorded, and persisted for interactive rearrangement tasks. For information about networking and remote clients, see [Networking and Remote Clients](#6.2), and for UI interactions, see [UI and Interaction](#6.3).

## Overview

The session management system handles the lifecycle of HITL sessions from initialization to completion, recording detailed data about user interactions, environment states, and task performance. It provides mechanisms for tracking episode progress, capturing frame-by-frame information, and persisting data for later analysis.

### Key Components Diagram

```mermaid
graph TD
    subgraph "Session Management Core"
        Session["Session<br>Main session container"]
        SessionRecorder["SessionRecorder<br>Records session data"]
    end

    subgraph "Data Structures"
        SessionRecord["SessionRecord<br>Session metadata"]
        EpisodeRecord["EpisodeRecord<br>Episode metadata"]
        UserRecord["UserRecord<br>User metadata"]
        FrameData["Frame Data<br>Per-frame state"]
        MetricsData["Metrics Data<br>Task performance"]
    end

    subgraph "State Management"
        AppStateStartSession["AppStateStartSession<br>Initialize session"]
        AppStateLoadEpisode["AppStateLoadEpisode<br>Load next episode"]
        AppStateRearrangeV2["AppStateRearrangeV2<br>Main interaction state"]
        AppStateEndSession["AppStateEndSession<br>Finalize & save session"]
    end

    subgraph "Data Persistence"
        FileStorage["File Storage<br>Local JSON files"]
        S3Upload["S3 Upload<br>Remote storage"]
    end

    Session --> SessionRecorder
    
    SessionRecorder --> SessionRecord
    SessionRecorder --> EpisodeRecord
    SessionRecorder --> UserRecord
    SessionRecorder --> FrameData
    SessionRecorder --> MetricsData

    AppStateStartSession --> Session
    AppStateLoadEpisode --> Session
    AppStateRearrangeV2 --> Session
    AppStateEndSession --> Session

    SessionRecorder --> FileStorage
    FileStorage --> S3Upload
```

Sources:
- [examples/hitl/rearrange_v2/session.py]()
- [examples/hitl/rearrange_v2/session_recorder.py]()
- [examples/hitl/rearrange_v2/app_state_end_session.py]()

## Session Lifecycle

A session in the HITL framework follows a well-defined lifecycle managed through application states. Each session encompasses multiple episodes and involves one or more users interacting with the environment.

### Session State Transitions

```mermaid
stateDiagram-v2
    [*] --> AppStateReset: Initial state
    AppStateReset --> AppStateLobby: Reset complete

    AppStateLobby --> AppStateStartSession: Users connected & ready
    AppStateStartSession --> AppStateLoadEpisode: Valid episodes
    AppStateStartSession --> AppStateEndSession: Invalid session

    AppStateLoadEpisode --> AppStateStartScreen: Episode loaded
    AppStateStartScreen --> AppStateRearrangeV2: User ready

    AppStateRearrangeV2 --> AppStateFeedback: Episode completed
    AppStateFeedback --> AppStateLoadEpisode: Next episode

    AppStateLoadEpisode --> AppStateEndSession: All episodes complete

    AppStateRearrangeV2 --> AppStateCancelSession: User disconnected
    AppStateStartScreen --> AppStateCancelSession: User disconnected
    AppStateLoadEpisode --> AppStateCancelSession: User disconnected
    AppStateLobby --> AppStateCancelSession: User disconnected

    AppStateCancelSession --> AppStateEndSession
    AppStateEndSession --> [*]: Upload data
```

Sources:
- [examples/hitl/rearrange_v2/state_machine.py:18-32]()
- [examples/hitl/rearrange_v2/app_states.py:18-92]()
- [examples/hitl/rearrange_v2/app_state_start_session.py]()
- [examples/hitl/rearrange_v2/app_state_load_episode.py]()
- [examples/hitl/rearrange_v2/app_state_feedback.py]()
- [examples/hitl/rearrange_v2/app_state_end_session.py]()

### Session Initialization

Sessions are initialized in `AppStateStartSession` based on the episode indices requested by connected users:

1. Episode indices are validated to ensure:
   - All users request the same episodes
   - Episode indices are within valid range
   - Format is correct (comma-separated integers)

2. A `Session` object is created with:
   - The validated episode indices
   - User connection records
   - A new `SessionRecorder` instance

Sources:
- [examples/hitl/rearrange_v2/app_state_start_session.py:19-140]()
- [examples/hitl/rearrange_v2/session.py:14-55]()

## Data Recording Architecture

The session management system employs a hierarchical approach to data recording, with different components responsible for different aspects of the data collection process.

### Data Recording Components

```mermaid
graph TD
    subgraph "Session Layer"
        Session["Session<br>Main container"]
        SessionRecorder["SessionRecorder<br>Data recording coordinator"]
    end

    subgraph "Episode Layer"
        EpisodeRecords["Episode Records<br>Per-episode metadata"]
        FrameCollections["Frame Collections<br>Per-episode frames"]
        MetricsCollections["Metrics Collections<br>Per-episode metrics"]
    end

    subgraph "Frame Layer"
        StepRecorder["StepRecorder<br>Per-frame state collector"]
        StateTrackers["State Trackers<br>Agent/Object states"]
        EventCollectors["Event Collectors<br>User interactions"]
    end

    subgraph "Output Layer"
        SessionOutput["SessionOutput<br>session.json.gz"]
        EpisodeOutputs["EpisodeOutput<br>{episode_index}.json.gz"]
    end

    Session --> SessionRecorder
    SessionRecorder --> EpisodeRecords
    SessionRecorder --> FrameCollections
    SessionRecorder --> MetricsCollections
    
    AppStateRearrangeV2 --> StepRecorder
    StepRecorder --> StateTrackers
    StepRecorder --> EventCollectors
    
    StepRecorder --> FrameCollections
    
    SessionRecorder --> SessionOutput
    SessionRecorder --> EpisodeOutputs
```

Sources:
- [examples/hitl/rearrange_v2/session_recorder.py:87-221]()
- [habitat-hitl/habitat_hitl/core/serialize_utils.py:140-155]()

### Key Recording Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Session` | Main session container | Tracks episode progression, stores connection records |
| `SessionRecorder` | Records all session data | `start_episode()`, `end_episode()`, `record_frame()`, `get_session_output()` |
| `StepRecorder` | Captures per-frame state | `record()`, `finish_step()` |
| `Metrics` | Accesses task metrics | `get_task_percent_complete()`, `get_all_metrics()` |

Sources:
- [examples/hitl/rearrange_v2/session.py:14-55]()
- [examples/hitl/rearrange_v2/session_recorder.py:87-221]()
- [habitat-hitl/habitat_hitl/core/serialize_utils.py:140-155]()
- [examples/hitl/rearrange_v2/metrics.py:7-36]()

## Data Structures

The session management system uses several data structures to organize recorded data. These structures form a hierarchy from session-level metadata down to individual frames.

### Data Structure Relationships

```mermaid
classDiagram
    class SessionOutput {
        +SessionRecord session
        +List~UserRecord~ users
        +List~EpisodeRecord~ episodes
    }

    class EpisodeOutput {
        +SessionRecord session
        +List~UserRecord~ users
        +EpisodeRecord episode
        +List~Dict~ frames
        +Dict metrics
    }

    class SessionRecord {
        +List~int~ episode_indices
        +String session_error
        +int start_timestamp
        +int end_timestamp
        +Dict config
        +int frame_count
        +Dict~int, ConnectionRecord~ connection_records
    }

    class EpisodeRecord {
        +int episode_index
        +String episode_id
        +String scene_id
        +String dataset
        +Dict~int, int~ user_index_to_agent_index_map
        +Dict episode_info
        +int start_timestamp
        +int end_timestamp
        +bool finished
        +float task_percent_complete
        +int frame_count
    }

    class UserRecord {
        +int user_index
        +ConnectionRecord connection_record
    }

    SessionOutput --> SessionRecord
    SessionOutput --> UserRecord
    SessionOutput --> EpisodeRecord
    
    EpisodeOutput --> SessionRecord
    EpisodeOutput --> UserRecord
    EpisodeOutput --> EpisodeRecord
```

Sources:
- [examples/hitl/rearrange_v2/session_recorder.py:18-84]()

### Frame Data Structure

Each frame captures a complete snapshot of the environment state and user interactions. The `StepRecorder` in [habitat-hitl/habitat_hitl/core/serialize_utils.py:140-155]() is used to record arbitrary key-value pairs for each frame.

```python
# Example of frame data recorded by StepRecorder
frame_data = {
    "t": elapsed_time,                  # Time since episode start
    "users": [                          # Per-user data
        {
            "finished_episode": bool,   # Whether user completed episode
            "camera_transform": Matrix4,# User camera position/rotation
            "held_object": object_id,   # ID of object held (if any)
            "hovered_object": object_id,# ID of hovered object (if any)
            "selected_object": object_id,# ID of selected object (if any)
            "events": [                 # User interaction events
                event_data,             # Pick, place, state changes, etc.
            ]
        }
    ],
    "object_states": [                  # All object states
        {
            "position": [x, y, z],
            "rotation": [w, x, y, z],
            "object_handle": handle,
            "object_id": id,
            "states": {                 # Object-specific states
                state_name: value
            }
        }
    ],
    "agent_states": [                   # All agent states
        {
            "position": [x, y, z],
            "rotation": [w, x, y, z],
            "grasp_mgr_snap_idx": snap_idx
        }
    ],
    "task_percent_complete": float      # Task completion percentage
}
```

Sources:
- [habitat-hitl/habitat_hitl/core/serialize_utils.py:140-155]()

## Event Recording

The system records various user interaction events during a session. These events are collected from the UI system and stored in the frame data.

### User Event Types

| Event Type | Description | Data Captured |
|------------|-------------|--------------|
| `pick` | User picks up an object | Object ID, Object handle |
| `place` | User places an object | Object ID, Object handle, Receptacle ID |
| `open` | User opens a container | Object ID, Object handle |
| `close` | User closes a container | Object ID, Object handle |
| `state_change` | User changes object state | Object handle, State name, New value |
| `end_episode_form_cancelled` | User cancels end form | None |
| `episode_finished` | User signals episode completion | None |
| `error_reported` | User reports an error | Error message |

Sources:
- [examples/hitl/rearrange_v2/app_state_feedback.py]()

Events are captured via UI callbacks and stored in a per-user event queue which is collected during frame recording:

```python
def pop_ui_events(self) -> List[Dict[str, Any]]:
    events = list(self.ui_events)
    self.ui_events.clear()
    return events
```

Sources:
- [habitat-hitl/habitat_hitl/core/ui_elements.py:400-402]()

## Session Persistence

At the end of a session, all recorded data is persisted to disk and optionally uploaded to a remote storage location.

### Persistence Process

```mermaid
graph TD
    subgraph "Session End"
        AppStateEndSession["AppStateEndSession<br>Finalize session"]
        RecorderEnd["SessionRecorder.end_session()<br>Set final timestamp"]
    end

    subgraph "Data Preparation"
        SessionOutput["SessionOutput<br>Metadata about all episodes"]
        EpisodeOutputs["EpisodeOutput<br>Detailed per-episode data"]
    end

    subgraph "Local Storage"
        JsonGzip["save_as_json_gzip()<br>Compression"]
        LocalFiles["Local Files<br>.json.gz files"]
    end

    subgraph "Remote Storage"
        S3Upload["upload_file_to_s3()<br>S3 transfer"]
        S3Bucket["S3 Bucket<br>Remote storage"]
    end

    AppStateEndSession --> RecorderEnd
    RecorderEnd --> SessionOutput
    RecorderEnd --> EpisodeOutputs
    
    SessionOutput --> JsonGzip
    EpisodeOutputs --> JsonGzip
    JsonGzip --> LocalFiles
    
    LocalFiles --> S3Upload
    S3Upload --> S3Bucket
```

Sources:
- [examples/hitl/rearrange_v2/app_state_end_session.py:66-138]()
- [examples/hitl/rearrange_v2/s3_upload.py:25-60]()
- [habitat-hitl/habitat_hitl/core/serialize_utils.py:79-83]()

### Files Generated

For each session, the system generates the following files:

1. **session.json.gz**: Contains session metadata and summary information
2. **{episode_index}.json.gz**: One file per episode with detailed frame-by-frame data

The files are organized with a unique session ID based on:
- Episode indices
- User IDs
- Timestamp

Sources:
- [examples/hitl/rearrange_v2/app_state_end_session.py:109-124]()
- [examples/hitl/rearrange_v2/s3_upload.py:62-87]()

## S3 Upload Configuration

When enabled, the system can automatically upload session data to an S3 bucket:

1. The session ID is determined by `generate_unique_session_id()` [examples/hitl/rearrange_v2/s3_upload.py:62-87]()
2. Files are prepared for upload with valid S3 filenames [examples/hitl/rearrange_v2/s3_upload.py:90-111]()
3. The upload destination is determined by experiment name and session ID [examples/hitl/rearrange_v2/app_state_end_session.py:81-95]()
4. Each file is uploaded using the AWS SDK [examples/hitl/rearrange_v2/s3_upload.py:25-60]()

The upload functionality requires:
- The `boto3` package installed [examples/hitl/rearrange_v2/s3_upload.py:15-22]()
- AWS credentials configured on the host machine
- The `S3_BUCKET` environment variable set to the target bucket [examples/hitl/rearrange_v2/s3_upload.py:45-50]()

Sources:
- [examples/hitl/rearrange_v2/s3_upload.py:25-60]()
- [examples/hitl/rearrange_v2/s3_upload.py:114-128]()

## Episode Completion and Metrics

The system collects task completion metrics and tracks episode status throughout the session.

### Episode Completion Statuses

```python
class EpisodeCompletionStatus(Enum):
    PENDING = (0,)  # Episode in progress
    SUCCESS = (1,)  # Episode completed successfully
    FAILURE = (2,)  # Episode failed due to error
```

Sources:
- [examples/hitl/rearrange_v2/app_state_feedback.py]()

Episode completion is determined by:
1. User feedback via the end episode form
2. Task metrics reported by the environment

The system checks both user-reported status and task metrics to determine overall success:

```python
def _is_episode_successful(self) -> bool:
    task_percent_complete = self._metrics.get_task_percent_complete()
    task_successful = (
        task_percent_complete > 0.99
        if task_percent_complete is not None
        else True
    )

    all_agents_reported_success = all(
        self._agent_data[agent_index].episode_completion_status
        == EpisodeCompletionStatus.SUCCESS
        for agent_index in range(self._num_agents)
    )

    return task_successful and all_agents_reported_success
```

Sources:
- [examples/hitl/rearrange_v2/metrics.py:7-36]()

## Integration with Other HITL Components

The session management system integrates with other HITL components to provide a complete framework for human-computer interaction.

### Client Message Manager Integration

The session management system uses `ClientMessageManager` to:
- Update camera transforms for remote clients [examples/hitl/rearrange_v2/app_state_end_session.py:59-61]()
- Set viewport properties for visual feedback [examples/hitl/rearrange_v2/app_state_load_episode.py:141-145]()
- Configure object visibility layers [examples/hitl/rearrange_v2/app_state_load_episode.py:136-140]()

```python
def _update_camera(self) -> None:
    self.camera_helper.update(self._get_camera_lookat_pos(), dt=0)
    cam_transform = self.camera_helper.get_cam_transform()
    self.agent_data.update_camera_transform(cam_transform)

    if self._app_service.hitl_config.networking.enable:
        self._app_service._client_message_manager.update_camera_transform(
            self.agent_data.cam_transform,
            destination_mask=Mask.from_index(self.user_index),
        )
```

Sources:
- [examples/hitl/rearrange_v2/app_state_end_session.py:59-61]()
- [examples/hitl/rearrange_v2/app_state_load_episode.py:141-145]()
- [examples/hitl/rearrange_v2/app_state_load_episode.py:136-140]()

### User Interface Integration

The session management system captures UI events via callbacks:

```python
def __init__(self, ...):
    # Register UI callbacks
    self.ui.on_pick.registerCallback(self._on_pick)
    self.ui.on_place.registerCallback(self._on_place)
    self.ui.on_open.registerCallback(self._on_open)
    self.ui.on_close.registerCallback(self._on_close)
    self.ui.on_state_change.registerCallback(self._on_state_change)
```

Sources:
- [habitat-hitl/habitat_hitl/core/ui_elements.py:207-226]()

## Conclusion

The session management system in Habitat-Lab's HITL framework provides a comprehensive solution for:
- Tracking user sessions across multiple episodes
- Recording detailed environment and interaction data
- Persisting data for later analysis
- Integrating with networking and UI components

This system enables researchers to collect rich datasets from human-in-the-loop interactions that can be used for training AI agents, analyzing human behavior, and developing more effective embodied AI systems.

---

# Page: RearrangeV2 Application

# RearrangeV2 Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hitl/rearrange_v2/config/lang_rearrange_humanoid_only.yaml](examples/hitl/rearrange_v2/config/lang_rearrange_humanoid_only.yaml)
- [examples/hitl/rearrange_v2/config/lang_rearrange_spot_humanoid.yaml](examples/hitl/rearrange_v2/config/lang_rearrange_spot_humanoid.yaml)
- [examples/hitl/rearrange_v2/config/language_rearrange.yaml](examples/hitl/rearrange_v2/config/language_rearrange.yaml)
- [examples/hitl/rearrange_v2/config/language_rearrange_multi_agent.yaml](examples/hitl/rearrange_v2/config/language_rearrange_multi_agent.yaml)
- [examples/hitl/rearrange_v2/end_episode_form.py](examples/hitl/rearrange_v2/end_episode_form.py)
- [examples/hitl/rearrange_v2/object_state_manipulator.py](examples/hitl/rearrange_v2/object_state_manipulator.py)
- [examples/hitl/rearrange_v2/rearrange_v2.py](examples/hitl/rearrange_v2/rearrange_v2.py)
- [examples/hitl/rearrange_v2/ui.py](examples/hitl/rearrange_v2/ui.py)
- [examples/hitl/rearrange_v2/world.py](examples/hitl/rearrange_v2/world.py)
- [habitat-hitl/habitat_hitl/core/client_message_manager.py](habitat-hitl/habitat_hitl/core/client_message_manager.py)
- [habitat-hitl/habitat_hitl/core/selection.py](habitat-hitl/habitat_hitl/core/selection.py)
- [habitat-hitl/habitat_hitl/environment/controllers/controller_helper.py](habitat-hitl/habitat_hitl/environment/controllers/controller_helper.py)
- [habitat-hitl/habitat_hitl/environment/gui_placement_helper.py](habitat-hitl/habitat_hitl/environment/gui_placement_helper.py)
- [habitat-hitl/habitat_hitl/environment/hablab_utils.py](habitat-hitl/habitat_hitl/environment/hablab_utils.py)

</details>



This page provides a detailed technical overview of the `rearrange_v2` Human-in-the-Loop (HITL) application, a flagship multi-user application within Habitat-Lab. We will explore its core components, including the world model, user interface (UI), object state manipulation, and configuration system. The goal is to provide a deep dive into its implementation, data flow, and key classes, enabling developers to understand and extend its functionality.

## World Model

The `rearrange_v2` application utilizes a `World` class [examples/hitl/rearrange_v2/world.py:36-40]() to manage the global state of the simulation, shared across all users. This class encapsulates all information available in the scene, including object states, agent information, and scene metadata.

### Initialization and Reset

The `World` is initialized with a `RearrangeSim` instance and a configuration object [examples/hitl/rearrange_v2/world.py:43-46](). Upon initialization or when the scene changes, the `reset()` method [examples/hitl/rearrange_v2/world.py:77-78]() is called. This method performs several crucial setup steps:
- Clears caches of held objects and opened articulated object links.
- Populates `_link_id_to_ao_map` using `sim_utilities.get_ao_link_id_map()` [examples/hitl/rearrange_v2/world.py:84-84]().
- Identifies and caches pickable objects, ensuring they are collidable [examples/hitl/rearrange_v2/world.py:87-91]().
- Discovers and caches semantic regions in the scene [examples/hitl/rearrange_v2/world.py:94-96]().
- Determines interactable articulated object links, excluding agents, and ensures they are initially in a "closed" state [examples/hitl/rearrange_v2/world.py:99-126]().
- Establishes a mapping between object IDs and their handles [examples/hitl/rearrange_v2/world.py:128-133]().
- Initializes the `ObjectStateMachine` for managing object states [examples/hitl/rearrange_v2/world.py:136-136]().

### Object State Management

The `World` class integrates with Habitat's `ObjectStateMachine` [habitat/sims/habitat_simulator/object_state_machine.py]() to track and manage the states of objects in the simulation.
- The `update()` method [examples/hitl/rearrange_v2/world.py:138-142]() is called every frame to update the object states and capture a snapshot of the current states.
- `get_state_snapshot_dict()` [examples/hitl/rearrange_v2/world.py:149-150]() provides a dictionary representing the current state of all objects, organized by state name and object handle.
- `get_all_states()` [examples/hitl/rearrange_v2/world.py:169-170]() returns a map of all active object states and their specifications.
- `get_states_for_object_handle()` [examples/hitl/rearrange_v2/world.py:177-178]() retrieves all states associated with a specific object handle.

#### World Model Data Flow
```mermaid
graph TD
    A[RearrangeSim] --> B{World.reset()};
    B --> C[sim_utilities.get_ao_link_id_map];
    B --> D[Identify Pickable Objects];
    B --> E[Identify Semantic Regions];
    B --> F[Identify Interactable Articulated Objects];
    B --> G[Object ID <-> Handle Mapping];
    B --> H[ObjectStateMachine Initialization];
    H --> I[World.update()];
    I --> J[ObjectStateMachine.update_states()];
    J --> K[ObjectStateMachine.get_snapshot_dict()];
    K --> L[World._state_snapshot_dict];
    L --> M[World.get_state_snapshot_dict()];
    L --> N[World.get_states_for_object_handle()];
    subgraph "World Class"
        B
        D
        E
        F
        G
        H
        I
        J
        K
        L
        M
        N
    end
```
Sources: [examples/hitl/rearrange_v2/world.py:36-186](), [habitat/sims/habitat_simulator/object_state_machine.py]()

## User Interface (UI)

The `rearrange_v2` application provides a dedicated `UI` class [examples/hitl/rearrange_v2/ui.py:79-83]() for each user, managing their interactions and visual feedback.

### UI Initialization and Settings

The `UI` is initialized with various components, including an `AppService`, `World`, `GuiController`, `GuiInput`, `GuiDrawer`, `CameraHelper`, and `UISettings` [examples/hitl/rearrange_v2/ui.py:85-97]().
The `UISettings` dataclass [examples/hitl/rearrange_v2/ui.py:70-77]() configures UI behavior, such as whether object states can be changed and if default receptacles should be highlighted.

### Object Selection and Interaction

The UI handles object selection and interaction through `Selection` objects [habitat-hitl/habitat_hitl/core/selection.py:18-20]():
- `_hover_selection`: Tracks the object currently under the cursor [examples/hitl/rearrange_v2/ui.py:120-124]().
- `_click_selection`: Tracks the object left-clicked by the user [examples/hitl/rearrange_v2/ui.py:127-133]().
- `_place_selection`: Manages the selection for object placement, triggered by right-click or spacebar [examples/hitl/rearrange_v2/ui.py:136-152]().

The `Selection` class uses a `selection_fn` to determine when a selection event occurs and an `object_id_discriminator` to filter selectable objects [habitat-hitl/habitat_hitl/core/selection.py:40-45](). The `UI` uses `selection_discriminator_ignore_agents` [examples/hitl/rearrange_v2/ui.py:211-219]() to prevent agents from being selected.

### Grasping and Placement

The UI facilitates grasping and placing objects:
- `_held_object_id`: Stores the ID of the object currently held by the user [examples/hitl/rearrange_v2/ui.py:111-111]().
- `_get_grasp_manager()`: Retrieves the `RearrangeGraspManager` for the current agent [examples/hitl/rearrange_v2/ui.py:169-169]().
- The `_get_grasp_manager()._automatically_update_snapped_object` is set to `False` [examples/hitl/rearrange_v2/ui.py:169-169]() to allow manual control over object placement.
- `_try_pick_object()`: Attempts to pick up an object, checking if it's already held by another user [examples/hitl/rearrange_v2/ui.py:221-222]().
- `_try_drop_object()`: Attempts to drop a held object, using `GuiPlacementHelper` [habitat-hitl/habitat_hitl/environment/gui_placement_helper.py:30-32]() to determine a valid placement location [examples/hitl/rearrange_v2/ui.py:240-241]().
- `GuiPlacementHelper` [habitat-hitl/habitat_hitl/environment/gui_placement_helper.py:30-32]() assists in finding valid placement positions by raycasting and checking for collisions [habitat-hitl/habitat_hitl/environment/gui_placement_helper.py:42-100](). It also provides visual feedback (circles) for valid/invalid placement locations [habitat-hitl/habitat_hitl/environment/gui_placement_helper.py:118-133]().

### Object State Manipulation UI

The UI provides an interface for manipulating object states:
- `_object_state_manipulator`: An instance of `ObjectStateManipulator` [examples/hitl/rearrange_v2/object_state_manipulator.py:54-55]() for changing object states [examples/hitl/rearrange_v2/ui.py:175-176]().
- `_ui_overlay`: An instance of `UIOverlay` [examples/hitl/rearrange_v2/ui_overlay.py]() for drawing UI elements related to object states [examples/hitl/rearrange_v2/ui.py:155-155]().
- `_draw_object_state_controls()`: Renders UI controls for boolean object states, allowing users to toggle them [examples/hitl/rearrange_v2/ui.py:490-491](). It uses `ObjectStateManipulator.get_all_available_boolean_actions()` [examples/hitl/rearrange_v2/object_state_manipulator.py:167-169]() to determine which actions are available and enabled.

### UI Events

The `UI` class exposes several events for external components to subscribe to:
- `on_pick`: Triggered when an object is picked [examples/hitl/rearrange_v2/ui.py:194-196]().
- `on_place`: Triggered when an object is placed [examples/hitl/rearrange_v2/ui.py:203-205]().
- `on_open`: Triggered when an articulated object link is opened [examples/hitl/rearrange_v2/ui.py:212-214]().
- `on_close`: Triggered when an articulated object link is closed [examples/hitl/rearrange_v2/ui.py:218-220]().
- `on_object_state_change`: Triggered when an object's state is changed [examples/hitl/rearrange_v2/ui.py:224-226]().

#### UI Interaction Flow
```mermaid
graph TD
    A[GuiInput] --> B{UI.update()};
    B --> C{Selection.update()};
    C -- Hover --> D[UI._hover_selection];
    C -- Left Click --> E[UI._click_selection];
    C -- Right Click/Space --> F[UI._place_selection];
    E -- Object Selected --> G{UI._try_pick_object()};
    G -- Success --> H[UI._held_object_id = object_id];
    H --> I[UI.on_pick.fire()];
    F -- Object Selected --> J{UI._try_drop_object()};
    J -- Success --> K[UI._held_object_id = None];
    K --> L[UI.on_place.fire()];
    B --> M{UI._draw_object_state_controls()};
    M --> N[ObjectStateManipulator.get_all_available_boolean_actions()];
    N --> O[UIOverlay.draw_object_state_control()];
    O -- User Interaction --> P{ObjectStateManipulator.try_execute_action()};
    P -- Success --> Q[UI.on_object_state_change.fire()];
    subgraph "UI Class"
        B
        C
        D
        E
        F
        G
        H
        I
        J
        K
        L
        M
        N
        O
        P
        Q
    end
    subgraph "External"
        A
    end
```
Sources: [examples/hitl/rearrange_v2/ui.py:79-500](), [habitat-hitl/habitat_hitl/core/selection.py:18-45](), [habitat-hitl/habitat_hitl/environment/gui_placement_helper.py:30-135](), [examples/hitl/rearrange_v2/object_state_manipulator.py:167-169]()

## Object State Manipulation

The `ObjectStateManipulator` class [examples/hitl/rearrange_v2/object_state_manipulator.py:54-55]() is responsible for reading and writing object states within the `rearrange_v2` application. It acts as an interface between the UI and the underlying simulation's object state machine.

### Initialization

The `ObjectStateManipulator` is initialized with a `CollaborationSim` instance, the agent's index, the `World` object, and a `maximum_distance` for interaction [examples/hitl/rearrange_v2/object_state_manipulator.py:62-66](). It also defines a `_boolean_state_action_map` [examples/hitl/rearrange_v2/object_state_manipulator.py:72-93]() that links boolean state names (e.g., "is_clean", "is_filled", "is_powered_on") to specific `OracleObjectStateInPlaceSkill` classes from `habitat_llm`. These skills represent the actions required to change an object's state.

### Setting Object States

The `set_object_state()` method [examples/hitl/rearrange_v2/object_state_manipulator.py:95-98]() directly sets an object's state in the simulation, bypassing any constraints. This is primarily used internally after an action has been validated.

### Action Availability and Execution

The core functionality revolves around determining if an action is possible and then executing it:
- `get_boolean_action()` [examples/hitl/rearrange_v2/object_state_manipulator.py:104-114]() and `get_action()` [examples/hitl/rearrange_v2/object_state_manipulator.py:116-127]() retrieve the appropriate `OracleObjectStateInPlaceSkill` based on the state name and target value.
- `can_execute_action()` [examples/hitl/rearrange_v2/object_state_manipulator.py:129-151]() checks if a given action can be executed on a specified object. It leverages the `can_modify_state_impl()` method of the associated `OracleObjectStateInPlaceSkill` to determine feasibility and retrieve any error messages.
- `try_execute_action()` [examples/hitl/rearrange_v2/object_state_manipulator.py:153-165]() attempts to execute an action. It first calls `can_execute_action()` and, if successful, then calls `set_object_state()` to apply the change.
- `get_all_available_boolean_actions()` [examples/hitl/rearrange_v2/object_state_manipulator.py:167-195]() returns a list of all boolean actions available for a given object, including their current value, target value, availability, and whether they are currently enabled (i.e., can be executed).

#### Object State Manipulation Flow
```mermaid
graph TD
    A[UI Interaction] --> B{ObjectStateManipulator.get_all_available_boolean_actions()};
    B --> C[World.get_states_for_object_handle()];
    C --> D{Iterate through object states};
    D -- For each boolean state --> E{ObjectStateManipulator.get_boolean_action()};
    E -- Action found --> F{ObjectStateManipulator.can_execute_action()};
    F -- Result --> G[BooleanAction (available, enabled, error)];
    G --> H[UIOverlay.draw_object_state_control()];
    H -- User clicks control --> I{ObjectStateManipulator.try_execute_action()};
    I --> J{ObjectStateManipulator.can_execute_action()};
    J -- Success --> K{ObjectStateManipulator.set_object_state()};
    K --> L[Object State Changed in Sim];
    L --> M[UI.on_object_state_change.fire()];
    subgraph "ObjectStateManipulator"
        B
        D
        E
        F
        G
        I
        J
        K
    end
    subgraph "World"
        C
    end
    subgraph "UI"
        A
        H
        M
    end
```
Sources: [examples/hitl/rearrange_v2/object_state_manipulator.py:54-195](), [habitat/sims/habitat_simulator/object_state_machine.py]()

## Configuration

The `rearrange_v2` application uses Hydra/OmegaConf for its configuration system. Key configurations are defined in YAML files, allowing for flexible and modular setup.

### Core Configuration Files

- `language_rearrange.yaml` [examples/hitl/rearrange_v2/config/language_rearrange.yaml:1-52](): This is a base configuration that defines the core `RearrangeEmptyTask-v0` task, agent actions (e.g., `base_velocity`, `rearrange_stop`, `humanoidjoint_action`), measurements, and lab sensors. It also sets up the `CollaborationSim-v0` simulator with physics enabled.
- `lang_rearrange_humanoid_only.yaml` [examples/hitl/rearrange_v2/config/lang_rearrange_humanoid_only.yaml:1-36](): This configuration extends `language_rearrange.yaml` and `hitl_defaults`. It specifies a single GUI-controlled humanoid agent (`agent_index: 0`) and sets HITL-specific parameters like window dimensions, `can_grasp_place_threshold`, and camera mode.
- `language_rearrange_multi_agent.yaml` [examples/hitl/rearrange_v2/config/language_rearrange_multi_agent.yaml:1-32](): This configuration extends `language_rearrange.yaml` to support multiple agents. It adds a second agent (`agent_1`) of type `spot` with its own actions and sensor setups. It also updates the `agents_order` for the simulator.
- `lang_rearrange_spot_humanoid.yaml` [examples/hitl/rearrange_v2/config/lang_rearrange_spot_humanoid.yaml:1-39](): This configuration extends `language_rearrange_multi_agent.yaml` and `hitl_defaults`. It defines two GUI-controlled agents: a humanoid (`agent_index: 0`) and a Spot robot (`agent_index: 1`), each with their own linear and angular speeds.

### Key Configuration Parameters

- `habitat.task.type`: Specifies the task type, typically `RearrangeEmptyTask-v0` for rearrangement scenarios [examples/hitl/rearrange_v2/config/language_rearrange.yaml:33-33]().
- `habitat.simulator.type`: Defines the simulator type, often `CollaborationSim-v0` for multi-agent interactions [examples/hitl/rearrange_v2/config/language_rearrange.yaml:58-58]().
- `habitat.simulator.agents_order`: Determines the order in which agents are processed in the simulator [examples/hitl/rearrange_v2/config/language_rearrange.yaml:62-64](), [examples/hitl/rearrange_v2/config/language_rearrange_multi_agent.yaml:28-30]().
- `habitat_hitl.gui_controlled_agents`: A list of dictionaries, where each dictionary specifies an `agent_index` and its `lin_speed` and `ang_speed` if it's GUI-controlled [examples/hitl/rearrange_v2/config/lang_rearrange_humanoid_only.yaml:23-26](), [examples/hitl/rearrange_v2/config/lang_rearrange_spot_humanoid.yaml:23-29]().
- `habitat_hitl.can_grasp_place_threshold`: The maximum distance an agent can be from an object to grasp or place it [examples/hitl/rearrange_v2/config/lang_rearrange_humanoid_only.yaml:28-28]().
- `habitat_hitl.camera.first_person_mode`: Boolean indicating if the camera should be in first-person mode [examples/hitl/rearrange_v2/config/lang_rearrange_humanoid_only.yaml:30-30]().

### Agent Controllers

The `ControllerHelper` class [habitat-hitl/habitat_hitl/environment/controllers/controller_helper.py:31-32]() is responsible for managing different types of agent controllers based on the configuration:
- It determines the number of user-controlled and policy-controlled agents [habitat-hitl/habitat_hitl/environment/controllers/controller_helper.py:46-52]().
- For GUI-controlled agents, it instantiates either `GuiHumanoidController` [habitat-hitl/habitat_hitl/environment/controllers/gui_controller.py:19-21]() or `GuiRobotController` [habitat-hitl/habitat_hitl/environment/controllers/gui_controller.py:22-24]() based on the `articulated_agent_type` specified in the `habitat.simulator.agents` configuration [habitat-hitl/habitat_hitl/environment/controllers/controller_helper.py:91-152]().
- For policy-controlled agents, it uses `SingleAgentBaselinesController` or `MultiAgentBaselinesController` [habitat-hitl/habitat_hitl/environment/controllers/controller_helper.py:64-78]().

#### Configuration and Controller Flow
```mermaid
graph TD
    A[Hydra Config (e.g., lang_rearrange_humanoid_only.yaml)] --> B{ControllerHelper Initialization};
    B --> C[habitat_hitl.gui_controlled_agents];
    C -- For each gui_controlled_agent --> D{Determine articulated_agent_type};
    D -- "KinematicHumanoid" --> E[GuiHumanoidController];
    D -- "SpotRobot" --> F[GuiRobotController];
    D -- Other --> G[Error: Unsupported agent type];
    B -- Policy-controlled agents --> H[SingleAgentBaselinesController/MultiAgentBaselinesController];
    E --> I[ControllerHelper.controllers];
    F --> I;
    H --> I;
    subgraph "Configuration Files"
        A
    end
    subgraph "ControllerHelper"
        B
        C
        D
        E
        F
        G
        H
        I
    end
```
Sources: [examples/hitl/rearrange_v2/config/language_rearrange.yaml:1-75](), [examples/hitl/rearrange_v2/config/lang_rearrange_humanoid_only.yaml:1-36](), [examples/hitl/rearrange_v2/config/language_rearrange_multi_agent.yaml:1-32](), [examples/hitl/rearrange_v2/config/lang_rearrange_spot_humanoid.yaml:1-39](), [habitat-hitl/habitat_hitl/environment/controllers/controller_helper.py:31-165]()

## Frame Recording

The `FrameRecorder` class [examples/hitl/rearrange_v2/rearrange_v2.py:66-67]() is responsible for capturing the state of the simulation at each frame, including agent and object states, and user interactions. This data is crucial for session recording and analysis.

### Initialization

The `FrameRecorder` is initialized with an `AppService`, `AppData`, and `World` instance [examples/hitl/rearrange_v2/rearrange_v2.py:68-71](). It holds references to the simulation and world to access their current states.

### Capturing States

The `record_state()` method [examples/hitl/rearrange_v2/rearrange_v2.py:128-133]() is the primary function for capturing frame data. It collects:
- `elapsed_time`: The time elapsed since the start of the episode.
- `user_data`: A list of `UserData` objects, each containing agent-specific information and UI events for a particular user.
- `task_percent_complete`: An optional float indicating the progress of the task.

Within `record_state()`, it calls:
- `get_objects_state()` [examples/hitl/rearrange_v2/rearrange_v2.py:98-98](): Iterates through all rigid objects in the simulation, recording their position, rotation, handle, ID, and all associated object states from the `World` [examples/hitl/rearrange_v2/rearrange_v2.py:100-124]().
- `get_agents_state()` [examples/hitl/rearrange_v2/rearrange_v2.py:78-78](): Iterates through all agents, recording their root position, rotation, and the `snap_idx` of their grasp manager [examples/hitl/rearrange_v2/rearrange_v2.py:79-95]().

For each user, it also records:
- `finished_episode`: Whether the user's agent has completed the episode [examples/hitl/rearrange_v2/rearrange_v2.py:145-147]().
- `camera_transform`: The camera transform of the user's agent [examples/hitl/rearrange_v2/rearrange_v2.py:147-147]().
- `held_object`: The ID of the object currently held by the user [examples/hitl/rearrange_v2/rearrange_v2.py:148-148]().
- `hovered_object`: The ID of the object hovered by the user [examples/hitl/rearrange_v2/rearrange_v2.py:149-149]().
- `selected_object`: The ID of the object selected by the user [examples/hitl/rearrange_v2/rearrange_v2.py:150-150]().
- `events`: A list of UI events generated by the user [examples/hitl/rearrange_v2/rearrange_v2.py:151-151]().

The collected data is returned as a dictionary, which can then be serialized for recording.

#### Frame Recording Data Flow
```mermaid
graph TD
    A[AppService] --> B[FrameRecorder.init()];
    C[AppData] --> B;
    D[World] --> B;
    E[Simulation Loop] --> F{FrameRecorder.record_state()};
    F -- elapsed_time, user_data, task_percent_complete --> G[FrameRecorder.get_objects_state()];
    G --> H[Sim.get_rigid_object_manager()];
    H --> I[Object Position, Rotation, Handle, ID, States];
    F --> J[FrameRecorder.get_agents_state()];
    J --> K[Sim.agents_mgr];
    K --> L[Agent Position, Rotation, Grasp Manager Snap Index];
    F -- For each UserData --> M[User Agent Data (episode_completion_status, cam_transform)];
    M --> N[User UI Data (held_object, hovered_object, selected_object, events)];
    I --> O[Combined Frame Data Dictionary];
    L --> O;
    N --> O;
    O --> P[Session Recording/Analysis];
    subgraph "FrameRecorder"
        B
        F
        G
        J
        M
        N
        O
    end
    subgraph "Simulation"
        H
        K
    end
```
Sources: [examples/hitl/rearrange_v2/rearrange_v2.py:66-155]()

## Client Message Manager

The `ClientMessageManager` [habitat-hitl/habitat_hitl/core/client_message_manager.py:48-52]() is a crucial component for communicating server-side messages to individual clients in the HITL system. It extends the concept of gfx-replay keyframes to include client-specific messages.

### Message Structure and Management

- `_messages`: A list of dictionaries, where each dictionary represents messages for a specific user, indexed by user ID [habitat-hitl/habitat_hitl/core/client_message_manager.py:53-54]().
- `clear_messages()`: Resets all messages for all users [habitat-hitl/habitat_hitl/core/client_message_manager.py:74-77]().
- `any_message()`: Returns `True` if there are any messages pending for any user [habitat-hitl/habitat_hitl/core/client_message_manager.py:60-63]().
- `get_messages()`: Retrieves the list of messages to be sent to each client [habitat-hitl/habitat_hitl/core/client_message_manager.py:66-71]().

### Adding Messages

The manager provides methods to add various types of messages, each targeting specific users via a `destination_mask`:
- `add_highlight()`: Draws a highlight circle at a specified position [habitat-hitl/habitat_hitl/core/client_message_manager.py:79-119]().
- `add_line()`: Draws a line between two world positions [habitat-hitl/habitat_hitl/core/client_message_manager.py:121-159]().
- `add_text()`: Draws text at screen coordinates [habitat-hitl/habitat_hitl/core/client_message_manager.py:161-176]().
- `show_modal_dialogue_box()`: Displays a modal dialog box with buttons and an optional textbox [habitat-hitl/habitat_hitl/core/client_message_manager.py:178-209](). This is used for user feedback and episode completion forms.

The `MAIN_VIEWPORT` constant [habitat-hitl/habitat_hitl/core/client_message_manager.py:17-17]() is used to identify the primary viewport for rendering.

#### Client Message Manager Flow
```mermaid
graph TD
    A[Server-side Logic] --> B{ClientMessageManager.add_X_message()};
    B -- Message Data, destination_mask --> C[ClientMessageManager._messages];
    C -- For each user in destination_mask --> D[Append message to user's message list];
    E[Networking System] --> F{ClientMessageManager.get_messages()};
    F --> G[Serialize messages for each client];
    G --> H[Send messages to clients];
    I[Client Application] --> J[Process received messages];
    J -- Render UI elements --> K[Client UI];
    subgraph "ClientMessageManager"
        B
        C
        D
        F
    end
```
Sources: [habitat-hitl/habitat_hitl/core/client_message_manager.py:48-209]()

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-baselines/README.md](habitat-baselines/README.md)
- [habitat-baselines/habitat_baselines/config/social_rearrange/plan_pop.yaml](habitat-baselines/habitat_baselines/config/social_rearrange/plan_pop.yaml)
- [habitat-baselines/habitat_baselines/config/social_rearrange/pop_play.yaml](habitat-baselines/habitat_baselines/config/social_rearrange/pop_play.yaml)
- [habitat-lab/habitat/config/habitat/dataset/rearrangement/hssd.yaml](habitat-lab/habitat/config/habitat/dataset/rearrangement/hssd.yaml)
- [res/img/habitat3_social_nav_training_fps.png](res/img/habitat3_social_nav_training_fps.png)
- [res/img/habitat3_social_nav_training_reward.png](res/img/habitat3_social_nav_training_reward.png)
- [res/img/habitat3_social_nav_training_reward_time.png](res/img/habitat3_social_nav_training_reward_time.png)

</details>



This document describes the training and evaluation components of Habitat-Lab, which provide a framework for training embodied AI agents using reinforcement learning and benchmarking their performance. For information about the task definitions themselves, see [Tasks](#4), and for details about environment representation, see [Core Environment System](#2).

## Overview of the Training and Evaluation System

Habitat-Lab offers a complete training pipeline for reinforcement learning with support for various algorithms, observation transformations, and distributed training. The system handles everything from environment configuration to metrics collection, with modular components that can be customized or extended.

```mermaid
graph TD
    subgraph "Training and Evaluation System"
        Config["Configuration"]
        Env["Environment <br> habitat.Env / VectorEnv"]
        ObsTrans["Observation Transformers"]
        Trainers["Trainers <br> (DDPPO, VER)"]
        Policies["Policies <br> (ResNet, etc.)"]
        Benchmark["Benchmarking"]

        Config --> Env
        Config --> Trainers
        Config --> Policies
        Config --> ObsTrans
        Env --> Trainers
        ObsTrans --> Trainers
        Policies --> Trainers
        Trainers --> Benchmark
    end
```

Sources:
- [test/test_baseline_trainers.py:67-113]()
- [habitat-baselines/habitat_baselines/common/obs_transformers.py:8-21]()
- [habitat-lab/habitat/core/environments.py:1-12]()

## Training Pipeline

The training pipeline consists of several components that work together to train policies for embodied AI tasks. For detailed information on the training pipeline, including PPO/DDPPO/VER trainers, rollout storage, agent access managers, and policies, see [Training Pipeline](#7.1).

```mermaid
graph TD
    subgraph "Training Pipeline Flow"
        Config["Configuration<br>get_config()"]
        Dataset["Dataset Creation<br>make_dataset()"]
        EnvSetup["Vector Environment<br>VectorEnv"]
        Trainer["RL Trainer<br>BaseRLTrainer"]
        ObsTrans["Observation Transformers"]
        Policy["Policy<br>PointNavResNetPolicy"]
        TrainLoop["Training Loop<br>train()"]
        Eval["Evaluation<br>eval()"]
        Checkpoint["Checkpointing"]
    end

    Config --> Dataset
    Config --> EnvSetup
    Dataset --> EnvSetup
    Config --> Trainer
    EnvSetup --> Trainer
    ObsTrans --> Trainer
    Policy --> Trainer
    Trainer --> TrainLoop
    TrainLoop --> Eval
    TrainLoop --> Checkpoint
    Eval --> TrainLoop
```

Sources:
- [test/test_baseline_training.py:119-143]()
- [test/test_baseline_trainers.py:94-103]()
- [habitat-lab/habitat/config/default.py:115-140]()

### Configuration

The training process begins with configuration using the `get_config()` function, which loads YAML configuration files and applies overrides. This configures everything from environment settings to training hyperparameters. For more details on the configuration layout for RL experiments, see [Baselines Configurations](#7.5).

```python
# Example of configuration loading
config = get_config(
    "config/path.yaml",
    ["habitat_baselines.num_updates=100", "habitat_baselines.total_num_steps=-1.0"]
)
```

Sources:
- [habitat-lab/habitat/config/default.py:115-140]()
- [test/test_baseline_training.py:140-143]()

### Reinforcement Learning Trainers

Habitat-Lab provides several trainer implementations:

1.  **PPO (Proximal Policy Optimization)**: A standard reinforcement learning algorithm [habitat-baselines/README.md:15-20]().
2.  **DDPPO (Decentralized Distributed PPO)**: A distributed implementation of PPO for multi-GPU training [habitat-baselines/README.md:15-20]().
3.  **VER (Variable Experience Rollout)**: Supports overlapping rollout collection and learning for improved throughput [habitat-baselines/README.md:32-39]().

The trainer is responsible for:
- Setting up environments
- Creating policies
- Executing the training loop
- Collecting rollouts
- Updating policy parameters
- Evaluating performance
- Saving checkpoints

For more in-depth information, see [Training Pipeline](#7.1).

Sources:
- [test/test_baseline_trainers.py:120-152]()
- [test/test_baseline_training.py:336-343]()
- [habitat-baselines/habitat_baselines/rl/ver/environment_worker.py:244-378]()
- [habitat-baselines/README.md:15-20]()
- [habitat-baselines/README.md:32-39]()

### Observation Transformers

Observation transformers preprocess environment observations before they're fed to the policy. They run as `nn.modules` and can be used for preprocessing steps. For a detailed explanation of the observation transformation system, including resizing, cropping, and various projections, see [Observation Transformers](#7.3).

```mermaid
graph LR
    subgraph "Observation Processing Pipeline"
        RawObs["Raw Observations"]

        subgraph "Observation Transformers"
            Resize["ResizeShortestEdge"]
            Crop["CenterCropper"]
            Projection["Projection Converter<br>Cube2Eq, Cube2Fish"]
        end

        TransformedObs["Transformed Observations"]
        Policy["Policy Network"]
    end

    RawObs --> Resize
    Resize --> Crop
    Crop --> Projection
    Projection --> TransformedObs
    TransformedObs --> Policy
```

Common transformers include:
- **ResizeShortestEdge**: Resizes images while maintaining aspect ratio [habitat-baselines/habitat_baselines/common/obs_transformers.py:47-67]().
- **CenterCropper**: Center crops inputs to a specified size [habitat-baselines/habitat_baselines/common/obs_transformers.py:70-153]().
- **Projection transformers**: Convert between different camera projections (equirectangular, fisheye, cubemap) [habitat-baselines/habitat_baselines/common/obs_transformers.py:156-231]().

Sources:
- [habitat-baselines/habitat_baselines/common/obs_transformers.py:47-67]()
- [habitat-baselines/habitat_baselines/common/obs_transformers.py:70-153]()
- [habitat-baselines/habitat_baselines/common/obs_transformers.py:156-231]()
- [test/test_baseline_trainers.py:168-294]()

### Policies

Policies map observations to actions. The default policy architecture in Habitat-Lab is `PointNavResNetPolicy`, which uses ResNet encoders for visual observations. For more information on hierarchical and multi-agent policies, including HRL skills and population play, see [Hierarchical and Multi-Agent Policies](#7.2).

```mermaid
graph TD
    subgraph "PointNavResNetPolicy Architecture"
        Obs["Observation Dict"]
        VisEnc["Visual Encoder<br>ResNetEncoder"]
        SensorProc["Sensor Processing"]
        StateEnc["State Encoder<br>RNN"]
        ActionDist["Action Distribution"]
        Value["Value Head"]
    end

    Obs --> VisEnc
    Obs --> SensorProc
    VisEnc --> StateEnc
    SensorProc --> StateEnc
    StateEnc --> ActionDist
    StateEnc --> Value
```

Sources:
- [habitat-baselines/habitat_baselines/rl/ddppo/policy/resnet_policy.py:50-113]()
- [habitat-baselines/habitat_baselines/rl/ddppo/policy/resnet_policy.py:165-245]()
- [habitat-baselines/habitat_baselines/rl/ddppo/policy/resnet_policy.py:394-429]()

### Vector Environments

For efficient training, Habitat-Lab uses vector environments to run multiple environment instances in parallel:

-   **VectorEnv**: Base class for parallel environments [test/test_baseline_trainers.py:17]().
-   **ThreadedVectorEnv**: Multi-threaded implementation for improved performance.
-   **Environment Workers**: In VER, separate processes handle environment simulation [habitat-baselines/habitat_baselines/rl/ver/environment_worker.py:94-243]().

Sources:
- [test/test_baseline_trainers.py:17]()
- [habitat-baselines/habitat_baselines/rl/ver/environment_worker.py:94-243]()

## Evaluation System

The evaluation system benchmarks trained policies on specified tasks and environments. For detailed information on benchmarking and challenge APIs, see [Performance Benchmarking](#7.4).

```mermaid
graph TD
    subgraph "Evaluation Process"
        Config["Evaluation Config"]
        Checkpoint["Load Checkpoint"]
        Agent["Agent/Policy"]
        Env["Test Environments"]
        Metrics["Collect Metrics"]
        Results["Process Results"]
        Visualize["Generate Visualizations"]
    end

    Config --> Checkpoint
    Checkpoint --> Agent
    Config --> Env
    Agent --> Env
    Env --> Metrics
    Metrics --> Results
    Results --> Visualize
```

Sources:
- [test/test_baseline_trainers.py:300-335]()
- [test/test_visual_utils.py:12-59]()

### Performance Metrics

The evaluation system extracts scalar metrics from environment info dictionaries:

```python
# Extract scalar metrics from info dictionaries
results = extract_scalars_from_infos(episode_infos)
```

Common metrics include:
- Success rate
- Episode length
- Cumulative reward
- SPL (Success weighted by Path Length)
- Other task-specific metrics

Sources:
- [habitat-baselines/habitat_baselines/utils/info_dict.py:11-70]()
- [test/test_baseline_training.py:485-503]()

### ShortestPathFollower

For navigation tasks, the `ShortestPathFollower` utility provides optimal actions towards goals, which can be used as an oracle or for comparison:

```python
follower = ShortestPathFollower(sim, goal_radius, stop_on_error=True)
action = follower.get_next_action(goal_position)
```

Sources:
- [habitat-lab/habitat/tasks/nav/shortest_path_follower.py:25-95]()

### Visual Evaluation

Habitat-Lab provides tools for visualizing observations and maps:

```python
image = observations_to_image(observations, info)
```

This converts sensor observations and environment info into visualization images.

Sources:
- [test/test_visual_utils.py:12-59]()

## Training Environment Wrappers

Habitat-Lab provides environment wrappers for reinforcement learning:

-   **RLTaskEnv**: Base environment for RL tasks with reward and success measures [habitat-lab/habitat/core/environments.py:42-128]().
-   **GymRegistryEnv**: Allows using standard Gym environments with Habitat-Lab.
-   **GymHabitatEnv**: Wraps RLTaskEnv with Gym API compatibility.

Sources:
- [habitat-lab/habitat/core/environments.py:42-128]()

## Practical Training Example

Below is a simplified training workflow:

1.  Load configuration
2.  Initialize trainer
3.  Run training
4.  Evaluate performance

```python
# 1. Create configuration
config = get_config("path/to/config.yaml", ["habitat_baselines.num_updates=10000"])

# 2. Initialize trainer
trainer = baseline_registry.get_trainer(config.habitat_baselines.trainer_name)(config)

# 3. Run training
trainer.train()

# 4. Evaluate
metrics = trainer.eval()
```

Sources:
- [test/test_baseline_training.py:336-347]()
- [test/test_baseline_training.py:483-503]()

## Training Requirements

The training system requires:

-   PyTorch (>=1.3.1) [habitat-baselines/README.md:22-23]()
-   TensorBoard (>=2.8.0)
-   MoviePy (>=1.0.1)
-   TorchVision

Sources:
- [habitat-baselines/habitat_baselines/rl/requirements.txt:1-4]()
- [habitat-baselines/README.md:22-23]()

## Data Generation

For training navigation tasks, Habitat provides utilities to generate datasets:

```python
# Generate PointNav episodes
episodes = list(generate_pointnav_episode(sim, NUM_EPISODES_PER_SCENE))
```

Sources:
- [habitat-baselines/habitat_baselines/rl/ddppo/data_generation/create_gibson_large_dataset.py:23-104]()

## Social Navigation Training Example

Habitat-Lab supports training for multi-agent tasks like social navigation. This involves configuring observations for multiple agents and defining their policies.

```mermaid
graph TD
    subgraph "Social Navigation Training"
        Dataset["HSSD-Hab Dataset"]
        Config["hssd_spot_human_social_nav.yaml"]
        Agent0Obs["Agent 0 Observations<br>(Spot's arm depth, humanoid detector, stereo depth)"]
        Agent1Obs["Agent 1 Observations<br>(Humanoid's head depth, etc.)"]
        Agent0Policy["Agent 0 Policy<br>(e.g., hl_neural_multi_agent)"]
        Agent1Policy["Agent 1 Policy<br>(e.g., hl_planner or hl_neural_multi_agent)"]
        MultiAgentAccessMgr["MultiAgentAccessMgr"]
        DDPPOTrainer["DDPPO Trainer"]
        TrainingLoop["Training Loop"]
        Evaluation["Evaluation"]

        Dataset --> Config
        Config --> Agent0Obs
        Config --> Agent1Obs
        Config --> Agent0Policy
        Config --> Agent1Policy
        Agent0Obs --> MultiAgentAccessMgr
        Agent1Obs --> MultiAgentAccessMgr
        Agent0Policy --> MultiAgentAccessMgr
        Agent1Policy --> MultiAgentAccessMgr
        MultiAgentAccessMgr --> DDPPOTrainer
        DDPPOTrainer --> TrainingLoop
        TrainingLoop --> Evaluation
    end
```

The social navigation task involves a robot (e.g., Spot) finding and following a human. The policy takes observations such as Spot's arm depth image, humanoid detector sensor output, and Spot's depth stereo cameras, and outputs linear and angular velocities [habitat-baselines/README.md:81-86]().

Observations for each agent are defined under `habitat.gym.obs_keys` with prefixes like `agent_0_` and `agent_1_` [habitat-baselines/README.md:87-88](). For example, `agent_0_articulated_agent_arm_depth` refers to the robot's arm depth camera [habitat-baselines/README.md:88-89](). Custom sensors can be defined by creating a new sensor config class, registering the sensor, and then including it in the task configuration [habitat-baselines/README.md:90-93]().

For multi-agent scenarios, the `MultiAgentAccessMgr` is used to manage policies for different agents [habitat-baselines/habitat_baselines/config/social_rearrange/plan_pop.yaml:74-80](). Policies can be hierarchical, combining high-level policies with defined skills [habitat-baselines/habitat_baselines/config/social_rearrange/plan_pop.yaml:82-126]().

Sources:
- [habitat-baselines/README.md:78-93]()
- [habitat-baselines/habitat_baselines/config/social_rearrange/plan_pop.yaml:21-48]()
- [habitat-baselines/habitat_baselines/config/social_rearrange/plan_pop.yaml:74-80]()
- [habitat-baselines/habitat_baselines/config/social_rearrange/plan_pop.yaml:82-126]()
- [habitat-baselines/habitat_baselines/config/social_rearrange/pop_play.yaml:47-52]()
- [habitat-lab/habitat/config/benchmark/multi_agent/hssd_spot_human_social_nav.yaml]()
- [habitat-lab/habitat/config/habitat/dataset/rearrangement/hssd.yaml:10]()

## Conclusion

The training and evaluation system in Habitat-Lab provides a comprehensive framework for developing embodied AI agents. Its modular design allows for customization and extension, while the built-in components handle common reinforcement learning workflows efficiently.

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-baselines/habitat_baselines/common/env_factory.py](habitat-baselines/habitat_baselines/common/env_factory.py)
- [habitat-baselines/habitat_baselines/common/env_spec.py](habitat-baselines/habitat_baselines/common/env_spec.py)
- [habitat-baselines/habitat_baselines/common/rollout_storage.py](habitat-baselines/habitat_baselines/common/rollout_storage.py)
- [habitat-baselines/habitat_baselines/common/storage.py](habitat-baselines/habitat_baselines/common/storage.py)
- [habitat-baselines/habitat_baselines/rl/ddppo/multi_node_slurm.sh](habitat-baselines/habitat_baselines/rl/ddppo/multi_node_slurm.sh)
- [habitat-baselines/habitat_baselines/rl/ddppo/policy/resnet_policy.py](habitat-baselines/habitat_baselines/rl/ddppo/policy/resnet_policy.py)
- [habitat-baselines/habitat_baselines/rl/ddppo/single_node.sh](habitat-baselines/habitat_baselines/rl/ddppo/single_node.sh)
- [habitat-baselines/habitat_baselines/rl/hrl/hierarchical_policy.py](habitat-baselines/habitat_baselines/rl/hrl/hierarchical_policy.py)
- [habitat-baselines/habitat_baselines/rl/hrl/hl/high_level_policy.py](habitat-baselines/habitat_baselines/rl/hrl/hl/high_level_policy.py)
- [habitat-baselines/habitat_baselines/rl/hrl/hl/neural_policy.py](habitat-baselines/habitat_baselines/rl/hrl/hl/neural_policy.py)
- [habitat-baselines/habitat_baselines/rl/ppo/agent_access_mgr.py](habitat-baselines/habitat_baselines/rl/ppo/agent_access_mgr.py)
- [habitat-baselines/habitat_baselines/rl/ppo/policy.py](habitat-baselines/habitat_baselines/rl/ppo/policy.py)
- [habitat-baselines/habitat_baselines/rl/ppo/ppo.py](habitat-baselines/habitat_baselines/rl/ppo/ppo.py)
- [habitat-baselines/habitat_baselines/rl/ppo/ppo_trainer.py](habitat-baselines/habitat_baselines/rl/ppo/ppo_trainer.py)
- [habitat-baselines/habitat_baselines/rl/ppo/single_agent_access_mgr.py](habitat-baselines/habitat_baselines/rl/ppo/single_agent_access_mgr.py)
- [habitat-baselines/habitat_baselines/rl/ppo/updater.py](habitat-baselines/habitat_baselines/rl/ppo/updater.py)
- [habitat-baselines/habitat_baselines/rl/requirements.txt](habitat-baselines/habitat_baselines/rl/requirements.txt)
- [habitat-baselines/habitat_baselines/rl/ver/environment_worker.py](habitat-baselines/habitat_baselines/rl/ver/environment_worker.py)
- [habitat-baselines/habitat_baselines/rl/ver/inference_worker.py](habitat-baselines/habitat_baselines/rl/ver/inference_worker.py)
- [habitat-baselines/habitat_baselines/rl/ver/ver_trainer.py](habitat-baselines/habitat_baselines/rl/ver/ver_trainer.py)
- [habitat-baselines/habitat_baselines/utils/info_dict.py](habitat-baselines/habitat_baselines/utils/info_dict.py)
- [habitat-lab/habitat/core/environments.py](habitat-lab/habitat/core/environments.py)
- [test/test_baseline_training.py](test/test_baseline_training.py)
- [test/test_visual_utils.py](test/test_visual_utils.py)

</details>



The Training Pipeline in Habitat-Lab provides a structured framework for training reinforcement learning (RL) agents on embodied AI tasks. This document explains the core components, workflow, and customization options of the Habitat training system. For specific information about observation transformers, refer to [Observation Transformers](7.3_Observation_Transformers.md).

## Overview

The Habitat training pipeline enables researchers to train RL policies using algorithms like Proximal Policy Optimization (PPO), Decentralized Distributed PPO (DDPPO), and Variable Experience Rollout (VER). The system handles environment interaction, observation processing, policy updates, distributed training, evaluation, and checkpointing.

```mermaid
graph TD
    subgraph "Training Pipeline Architecture"
        Config["Configuration Files"] --> TrainerInit["Trainer Initialization"]
        TrainerInit --> EnvSetup["Environment Setup"]
        EnvSetup --> VectorEnv["Vector Environments"]
        TrainerInit --> ObsTransform["Observation Transformers"]
        TrainerInit --> PolicyInit["Policy Network"]
        
        VectorEnv --> TrainLoop["Training Loop"]
        ObsTransform --> TrainLoop
        PolicyInit --> TrainLoop
        
        TrainLoop --> Rollouts["Collect Rollouts"]
        Rollouts --> PolicyUpdate["Policy Update"]
        PolicyUpdate --> Evaluation["Evaluation"]
        Evaluation --> Checkpoint["Checkpointing"]
        
        Checkpoint --> TrainLoop
    end
```

Sources: 
- [test/test_baseline_training.py:114-146]()

## Core Components

### Trainer Registry and Base Trainer

All trainers are registered with the `baseline_registry` and extend the `BaseRLTrainer` class, which implements common training functionality. The most common trainers are:

1.  **DDPPO Trainer**: Implements Decentralized Distributed PPO for efficient multi-GPU training.
2.  **VER Trainer**: Implements Variable Experience Rollout, allowing variable-length rollouts and overlapping collection/learning.

```mermaid
classDiagram
    class BaseRLTrainer {
        +__init__(config)
        +train()
        +eval()
        +_setup_actor_critic_agent()
        +_collect_rollout_step()
        +_update_agent()
        +save_checkpoint()
        +load_checkpoint()
    }
    
    class PPOTrainer {
        +__init__(config)
        +_is_distributed
        +envs
        +_env_spec
        +_all_reduce(t: torch.Tensor)
        +_create_obs_transforms()
        +_create_agent(resume_state) AgentAccessMgr
        +_init_envs(config, is_eval)
        +_init_train(resume_state)
        +train()
        +eval()
        +save_checkpoint()
        +load_checkpoint()
        +get_resume_state_filepath()
        +get_agent_state_filepath()
        +get_config_filepath()
        +get_metrics_filepath()
        +get_writer()
        +get_num_updates()
        +get_num_steps_done()
        +get_num_frames_done()
        +percent_done()
        +should_end_early()
        +set_envs(envs)
        +get_env_spec()
        +get_agent()
        +get_obs_transforms()
        +get_writer()
        +get_metrics()
        +get_config()
        +get_device()
        +get_checkpoint_folder()
        +get_eval_ckpt_path()
        +get_eval_video_dir()
        +get_eval_metrics_path()
        +get_eval_json_path()
        +get_eval_log_path()
        +get_eval_tensorboard_dir()
        +get_eval_writer()
        +get_eval_metrics()
        +get_eval_config()
        +get_eval_device()
        +get_eval_checkpoint_folder()
        +get_eval_eval_ckpt_path()
        +get_eval_eval_video_dir()
        +get_eval_eval_metrics_path()
        +get_eval_eval_json_path()
        +get_eval_eval_log_path()
        +get_eval_eval_tensorboard_dir()
        +get_eval_eval_writer()
        +get_eval_eval_metrics()
        +get_eval_eval_config()
        +get_eval_eval_device()
        +get_eval_eval_checkpoint_folder()
    }
    
    class VERTrainer {
        +__init__(config)
        +_create_agent(resume_state, **kwargs)
        +_init_train(resume_state)
        +train()
        +eval()
        +save_checkpoint()
        +load_checkpoint()
        +get_resume_state_filepath()
        +get_agent_state_filepath()
        +get_config_filepath()
        +get_metrics_filepath()
        +get_writer()
        +get_num_updates()
        +get_num_steps_done()
        +get_num_frames_done()
        +percent_done()
        +should_end_early()
        +set_envs(envs)
        +get_env_spec()
        +get_agent()
        +get_obs_transforms()
        +get_writer()
        +get_metrics()
        +get_config()
        +get_device()
        +get_checkpoint_folder()
        +get_eval_ckpt_path()
        +get_eval_video_dir()
        +get_eval_metrics_path()
        +get_eval_json_path()
        +get_eval_log_path()
        +get_eval_tensorboard_dir()
        +get_eval_writer()
        +get_eval_metrics()
        +get_eval_config()
        +get_eval_device()
        +get_eval_checkpoint_folder()
        +get_eval_eval_ckpt_path()
        +get_eval_eval_video_dir()
        +get_eval_eval_metrics_path()
        +get_eval_eval_json_path()
        +get_eval_eval_log_path()
        +get_eval_eval_tensorboard_dir()
        +get_eval_eval_writer()
        +get_eval_eval_metrics()
        +get_eval_eval_config()
        +get_eval_eval_device()
        +get_eval_eval_checkpoint_folder()
    }
    
    BaseRLTrainer <|-- PPOTrainer : "extends"
    PPOTrainer <|-- VERTrainer : "extends"
```

The `PPOTrainer` class is registered under both "ddppo" and "ppo" names, indicating its use for both single-node PPO and distributed DDPPO. The `VERTrainer` extends `PPOTrainer` to leverage common functionalities while implementing its specific distributed and experience collection mechanisms.

Sources:
- [habitat-baselines/habitat_baselines/rl/ppo/ppo_trainer.py:70-72]()
- [habitat-baselines/habitat_baselines/rl/ver/ver_trainer.py:66-67]()

### Vector Environments

The training pipeline uses `VectorEnv` to run multiple environments in parallel, significantly improving data collection efficiency. Two main implementations are available:

1.  `VectorEnv`: Standard implementation using subprocesses.
2.  `ThreadedVectorEnv`: Implementation using threads for potentially better performance on certain workloads.

The `_init_envs` method in `PPOTrainer` is responsible for constructing these environments using a `VectorEnvFactory`.

```mermaid
graph TD
    PPOTrainer -- "_init_envs()" --> VectorEnvFactory["VectorEnvFactory (hydra.utils.instantiate)"]
    VectorEnvFactory -- "construct_envs()" --> VectorEnv["habitat.VectorEnv"]
    VectorEnv --> EnvironmentSpec["EnvironmentSpec (observation_space, action_space)"]
```

Sources:
- [habitat-baselines/habitat_baselines/rl/ppo/ppo_trainer.py:137-157]()
- [habitat-baselines/habitat_baselines/common/env_factory.py:1-38]()
- [habitat-lab/habitat/core/environments.py:1-97]()

### Observation Transformers

Observation transformers preprocess environment observations before they're fed into neural network policies. Common transformers include:

1.  `ResizeShortestEdge`: Resizes the shortest edge of an image while maintaining aspect ratio.
2.  `CenterCropper`: Crops the center of an image to a specified size.

Transformers are applied in the order they are specified in the configuration. The `_create_obs_transforms` method in `PPOTrainer` applies these transformations to the observation space.

Sources:
- [habitat-baselines/habitat_baselines/rl/ppo/ppo_trainer.py:110-114]()
- [habitat-baselines/habitat_baselines/common/obs_transformers.py:28-32]()

### Agent Access Managers

The `AgentAccessMgr` (and its concrete implementation `SingleAgentAccessMgr`) is responsible for managing the policy, optimizer, and rollout storage for an agent. It abstracts away whether the training is single-agent or multi-agent.

```mermaid
classDiagram
    class AgentAccessMgr {
        <<abstract>>
        +post_init(create_rollouts_fn)
        +get_policy()
        +get_updater()
        +get_rollouts()
        +get_lr_scheduler()
        +get_static_encoder()
        +get_nbuffers()
        +get_masks_shape()
        +init_distributed()
        +load_state_dict(state_dict)
        +state_dict()
        +eval()
        +train()
        +to(device)
    }

    class SingleAgentAccessMgr {
        - _env_spec
        - _config
        - _num_envs
        - _device
        - _ppo_cfg
        - _is_distributed
        - _is_static_encoder
        - agent_name
        - _nbuffers
        - _percent_done_fn
        - _actor_critic
        - _updater
        - _lr_scheduler
        - _rollouts
        +__init__(config, env_spec, is_distrib, device, num_envs, percent_done_fn, resume_state, lr_schedule_fn, agent_name)
        +_init_policy_and_updater(lr_schedule_fn, resume_state)
        +masks_shape
        +nbuffers
        +_create_storage(num_envs, env_spec, actor_critic, policy_action_space, config, device) Storage
        +post_init(create_rollouts_fn)
        +_create_updater(actor_critic) PPO
        +init_distributed(find_unused_params)
        +_create_policy() NetPolicy
        +get_policy() NetPolicy
        +get_updater() PPO
        +get_rollouts() Storage
        +get_lr_scheduler() LambdaLR
        +get_static_encoder() bool
        +load_state_dict(state_dict)
        +state_dict()
        +eval()
        +train()
        +to(device)
    }

    AgentAccessMgr <|-- SingleAgentAccessMgr
```

The `PPOTrainer` uses `_create_agent` to instantiate an `AgentAccessMgr`. The `SingleAgentAccessMgr` then creates the `NetPolicy` (actor-critic), `PPO` updater, and `RolloutStorage`.

Sources:
- [habitat-baselines/habitat_baselines/rl/ppo/ppo_trainer.py:116-134]()
- [habitat-baselines/habitat_baselines/rl/ppo/single_agent_access_mgr.py:40-87]()
- [habitat-baselines/habitat_baselines/rl/ppo/single_agent_access_mgr.py:117-145]()

### Policies

The pipeline includes various policy implementations. A common example is `PointNavResNetPolicy`, which uses a ResNet backbone to process visual observations. For hierarchical policies, `HierarchicalPolicy` combines high-level planning with low-level skills.

```mermaid
graph TD
    subgraph "PointNavResNetPolicy"
        Observations["Observations (spaces.Dict)"] --> ResNetEncoder["ResNetEncoder"]
        ResNetEncoder --> VisualFC["nn.Flatten, nn.Linear, nn.ReLU"]
        VisualFC --> RNNStateEncoder["RNN State Encoder"]
        
        PrevActions["Previous Actions"] --> RNNStateEncoder
        
        SensorInputs["Sensor Inputs (e.g., PointGoalSensor)"] --> RNNStateEncoder
        
        RNNStateEncoder --> PolicyHead["Policy Head (CategoricalNet)"]
        RNNStateEncoder --> ValueHead["Value Head (CriticHead)"]
        
        PolicyHead --> Actions["Actions Distribution"]
        ValueHead --> Values["Value Estimates"]
    end

    subgraph "HierarchicalPolicy"
        HL_Policy["HighLevelPolicy (e.g., NeuralHighLevelPolicy)"] -- "selects skill" --> Skills["SkillPolicy (e.g., NavSkillPolicy, PickSkillPolicy)"]
        Skills -- "executes actions" --> Env["Environment"]
        HL_Policy -- "receives observations" --> Env
    end

    PointNavResNetPolicy -- "is a type of" --> NetPolicy["NetPolicy"]
    HierarchicalPolicy -- "is a type of" --> Policy["Policy"]
```

The `PointNavResNetPolicy` is a `NetPolicy` that uses a `ResNetEncoder` for visual features and an RNN for state encoding. The `HierarchicalPolicy` is a more complex `Policy` that orchestrates multiple `SkillPolicy` instances based on a `HighLevelPolicy`.

Sources:
- [habitat-baselines/habitat_baselines/rl/ddppo/policy/resnet_policy.py:50-113]()
- [habitat-baselines/habitat_baselines/rl/ddppo/policy/resnet_policy.py:165-195]()
- [habitat-baselines/habitat_baselines/rl/hrl/hierarchical_policy.py:30-122]()
- [habitat-baselines/habitat_baselines/rl/hrl/hl/neural_policy.py:29-112]()

### Rollout Storage

`RolloutStorage` (or `VERRolloutStorage` for VER) is responsible for storing the experiences collected from the environments. It holds observations, actions, rewards, value predictions, and other data necessary for policy updates.

```mermaid
classDiagram
    class Storage {
        <<abstract>>
        +__init__(num_steps, num_envs, observation_space, action_space, actor_critic, is_double_buffered)
        +to(device)
        +insert(obs, rnn_hxs, actions, action_log_probs, value_preds, rewards, masks, bad_masks, prev_actions, infos)
        +after_update()
        +clear()
        +compute_returns(next_value, use_gae, gamma, tau)
        +feed_forward_generator(advantages, num_mini_batch)
        +recurrent_generator(advantages, num_mini_batch)
    }

    class RolloutStorage {
        +__init__(num_steps, num_envs, observation_space, action_space, actor_critic, is_double_buffered)
        +buffers
        +recurrent_hidden_states
        +rewards
        +value_preds
        +returns
        +action_log_probs
        +actions
        +masks
        +bad_masks
        +prev_actions
        +step
        +to(device)
        +insert(obs, rnn_hxs, actions, action_log_probs, value_preds, rewards, masks, bad_masks, prev_actions, infos)
        +after_update()
        +compute_returns(next_value, use_gae, gamma, tau)
        +feed_forward_generator(advantages, num_mini_batch)
        +recurrent_generator(advantages, num_mini_batch)
    }

    class VERRolloutStorage {
        +__init__(num_steps, num_envs, observation_space, action_space, actor_critic, is_double_buffered)
        +buffers
        +recurrent_hidden_states
        +rewards
        +value_preds
        +returns
        +action_log_probs
        +actions
        +masks
        +bad_masks
        +prev_actions
        +step
        +to(device)
        +insert(obs, rnn_hxs, actions, action_log_probs, value_preds, rewards, masks, bad_masks, prev_actions, infos)
        +after_update()
        +compute_returns(next_value, use_gae, gamma, tau)
        +feed_forward_generator(advantages, num_mini_batch)
        +recurrent_generator(advantages, num_mini_batch)
        +get_next_insert_idx()
        +get_next_insert_idx_and_policy_version()
        +get_policy_version_for_insert_idx(idx)
        +get_policy_version_for_step(step)
        +get_policy_version_for_env(env_idx)
        +get_policy_version_for_env_step(env_idx, step)
        +get_policy_version_for_env_step_range(env_idx, start_step, end_step)
        +get_policy_version_for_env_step_range_and_idx(env_idx, start_step, end_step, idx)
        +get_policy_version_for_env_step_range_and_idx_and_policy_version(env_idx, start_step, end_step, idx, policy_version)
        +get_policy_version_for_env_step_range_and_idx_and_policy_version_and_policy_version_idx(env_idx, start_step, end_step, idx, policy_version, policy_version_idx)
        +get_policy_version_for_env_step_range_and_idx_and_policy_version_and_policy_version_idx_and_policy_version_idx_and_policy_version_idx(env_idx, start_step, end_step, idx, policy_version, policy_version_idx, policy_version_idx_and_policy_version_idx)
    }

    Storage <|-- RolloutStorage
    RolloutStorage <|-- VERRolloutStorage
```

The `_create_storage` method in `SingleAgentAccessMgr` is responsible for instantiating the correct `Storage` implementation based on the configuration.

Sources:
- [habitat-baselines/habitat_baselines/rl/ppo/single_agent_access_mgr.py:117-145]()
- [habitat-baselines/habitat_baselines/common/storage.py:1-56]()
- [habitat-baselines/habitat_baselines/common/rollout_storage.py:1-100]()
- [habitat-baselines/habitat_baselines/rl/ver/ver_rollout_storage.py:1-100]()

## Training Workflow

### Configuration

Training is configured through YAML configuration files, which can be loaded using `get_config()` and modified with command-line overrides:

```python
# Load config with overrides
config = get_config(
    "rearrange/rl_skill.yaml",
    [
        "habitat_baselines.num_updates=3",
        "habitat_baselines.total_num_steps=-1.0",
        "habitat_baselines.checkpoint_folder=data/test_checkpoints/test_training",
        "habitat_baselines.trainer_name=ddppo",
        "benchmark/rearrange/skills=place",
    ],
)
```

Sources:
- [test/test_baseline_training.py:141-150]()

### Training Execution

Training is executed through the `execute_exp` function, which takes a configuration and a mode (`train` or `eval`):

```python
from habitat_baselines.run import execute_exp
execute_exp(config, "train")
```

The typical training pipeline flow is:

1.  Load configuration.
2.  Initialize trainer based on config.
3.  Setup environments and policies.
4.  Enter training loop:
    *   Collect rollout data.
    *   Update policy.
    *   Evaluate periodically.
    *   Save checkpoints.

Sources:
- [test/test_baseline_training.py:199-200]()

### Checkpointing and Resuming

The pipeline supports saving and loading checkpoints, enabling resumed training from previous states. The `PPOTrainer` handles the logic for loading and saving resume states, including the configuration and agent state.

```python
# Example of loading a resume state in PPOTrainer
if resume_state is None:
    resume_state = load_resume_state(self.config)

if resume_state is not None:
    if not self.config.habitat_baselines.load_resume_state_config:
        raise FileExistsError(...)
    self.config = self._get_resume_state_config_or_new_config(
        resume_state["config"]
    )
```

Sources:
- [habitat-baselines/habitat_baselines/rl/ppo/ppo_trainer.py:173-184]()

### Evaluation

The pipeline includes comprehensive evaluation capabilities, with configurable metrics and video recording options. Evaluation metrics are gathered from environment info dictionaries and stored for analysis. Common metrics include success rate, SPL (Success weighted by Path Length), and distance to goal. The `extract_scalars_from_infos` utility function helps in processing these metrics.

```python
# Example of extracting scalar metrics from environment infos
from habitat_baselines.utils.info_dict import extract_scalars_from_infos

infos = [{"reward": 1.0, "distance_to_goal": 0.5}, {"reward": 0.0, "distance_to_goal": 1.2}]
scalar_metrics = extract_scalars_from_infos(infos)
# scalar_metrics will be {'reward': [1.0, 0.0], 'distance_to_goal': [0.5, 1.2]}
```

Sources:
- [habitat-baselines/habitat_baselines/utils/info_dict.py:54-70]()
- [test/test_visual_utils.py:17-27]()

## Customization

### Creating Custom Trainers

Custom trainers can be created by extending `BaseRLTrainer` (or `PPOTrainer` for PPO-like trainers) and implementing required methods. They must be registered with the `baseline_registry`.

```python
from habitat_baselines.common.baseline_registry import baseline_registry
from habitat_baselines.rl.ppo.ppo_trainer import PPOTrainer

@baseline_registry.register_trainer("my_custom_trainer")
class MyCustomTrainer(PPOTrainer):
    def __init__(self, config=None):
        super().__init__(config)
        # Custom initialization

    def train(self):
        # Implement custom training loop logic
        pass
```

Sources:
- [habitat-baselines/habitat_baselines/rl/ppo/ppo_trainer.py:70-72]()
- [habitat-baselines/habitat_baselines/rl/ver/ver_trainer.py:66-67]()

### Custom Policies

Custom policies can be created by extending `NetPolicy` (for standard actor-critic policies) or `Policy` (for more general policies like `HierarchicalPolicy`) and registering it with the baseline registry.

```python
from gym import spaces
from habitat_baselines.common.baseline_registry import baseline_registry
from habitat_baselines.rl.ppo.policy import NetPolicy, Net

class MyCustomNet(Net):
    def __init__(self, observation_space: spaces.Dict, action_space: spaces.Space, hidden_size: int):
        super().__init__()
        # Define network layers

    def forward(self, observations, rnn_hidden_states, prev_actions, masks):
        # Implement forward pass
        pass

@baseline_registry.register_policy
class MyCustomPolicy(NetPolicy):
    def __init__(
        self,
        observation_space: spaces.Dict,
        action_space: spaces.Space,
        hidden_size: int = 512,
        # ... other args
    ):
        super().__init__(
            MyCustomNet(observation_space, action_space, hidden_size),
            action_space,
        )

    @classmethod
    def from_config(
        cls,
        config: "DictConfig",
        observation_space: spaces.Dict,
        action_space: spaces.Space,
        **kwargs,
    ):
        # Extract config parameters and instantiate
        return cls(
            observation_space=observation_space,
            action_space=action_space,
            hidden_size=config.habitat_baselines.rl.ppo.hidden_size,
            **kwargs,
        )
```

Sources:
- [habitat-baselines/habitat_baselines/rl/ddppo/policy/resnet_policy.py:50-113]()
- [habitat-baselines/habitat_baselines/rl/hrl/hierarchical_policy.py:30-122]()

### Environment Integration

The training pipeline seamlessly integrates with Habitat environments, handling different observation spaces and action spaces. It uses `VectorEnv` or `ThreadedVectorEnv` for parallel execution. The `EnvironmentSpec` class captures the observation and action spaces of the environment.

```python
# In PPOTrainer._init_envs
self.envs = env_factory.construct_envs(
    config,
    workers_ignore_signals=is_slurm_batch_job(),
    enforce_scenes_greater_eq_environments=is_eval,
    is_first_rank=(
        not torch.distributed.is_initialized()
        or torch.distributed.get_rank() == 0
    ),
)

self._env_spec = EnvironmentSpec(
    observation_space=self.envs.observation_spaces[0],
    action_space=self.envs.action_spaces[0],
    orig_action_space=self.envs.orig_action_spaces[0],
)
```

Sources:
- [habitat-baselines/habitat_baselines/rl/ppo/ppo_trainer.py:140-157]()
- [habitat-baselines/habitat_baselines/common/env_spec.py:1-21]()

## Advanced Features

### Distributed Training

The DDPPO trainer supports distributed training across multiple GPUs or machines using PyTorch's distributed communication package. The `_all_reduce` helper method in `PPOTrainer` demonstrates how tensors are synchronized across distributed processes.

```python
# In PPOTrainer._all_reduce
if not self._is_distributed:
    return t

orig_device = t.device
t = t.to(device=self.device)
torch.distributed.all_reduce(t)

return t.to(device=orig_device)
```

Sources:
- [habitat-baselines/habitat_baselines/rl/ppo/ppo_trainer.py:97-108]()
- [habitat-baselines/habitat_baselines/rl/ddppo/ddp_utils.py:1-100]()

### Variable Experience Rollout (VER)

The VER trainer provides enhanced training efficiency by allowing:
-   Variable-length experience collection.
-   Overlapping rollouts and learning.

The `VERTrainer` uses `InferenceWorker` processes to collect experience in parallel with the main training loop, and `VERRolloutStorage` to manage these variable-length rollouts.

```mermaid
graph TD
    VERTrainer["VERTrainer"] -- "manages" --> InferenceWorkerProcess["InferenceWorkerProcess (multiprocessing.Process)"]
    InferenceWorkerProcess -- "collects experience" --> VERRolloutStorage["VERRolloutStorage"]
    VERTrainer -- "updates policy from" --> VERRolloutStorage
    VERTrainer -- "communicates with" --> EnvironmentWorker["EnvironmentWorker"]
```

Sources:
- [habitat-baselines/habitat_baselines/rl/ver/ver_trainer.py:105-114]()
- [habitat-baselines/habitat_baselines/rl/ver/inference_worker.py:53-132]()
- [habitat-baselines/habitat_baselines/rl/ver/ver_rollout_storage.py:1-100]()

## Common Training Configurations

The training pipeline supports various embodied AI tasks, including:

1.  **PointNav**: Navigation to a point goal.
2.  **ObjectNav**: Navigation to an object category.
3.  **Rearrangement**: Manipulating objects in the environment.

Each task has specific configuration files and can be trained with different trainers (DDPPO, VER). The `test_trainers` pytest function demonstrates how various task configurations are tested with both DDPPO and VER trainers.

Sources:
- [test/test_baseline_training.py:46-113]()

---

# Page: Hierarchical and Multi-Agent Policies

# Hierarchical and Multi-Agent Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py](habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py)
- [habitat-baselines/habitat_baselines/rl/hrl/hrl_ppo.py](habitat-baselines/habitat_baselines/rl/hrl/hrl_ppo.py)
- [habitat-baselines/habitat_baselines/rl/hrl/skills/art_obj.py](habitat-baselines/habitat_baselines/rl/hrl/skills/art_obj.py)
- [habitat-baselines/habitat_baselines/rl/hrl/skills/nav.py](habitat-baselines/habitat_baselines/rl/hrl/skills/nav.py)
- [habitat-baselines/habitat_baselines/rl/hrl/skills/noop.py](habitat-baselines/habitat_baselines/rl/hrl/skills/noop.py)
- [habitat-baselines/habitat_baselines/rl/hrl/skills/pick.py](habitat-baselines/habitat_baselines/rl/hrl/skills/pick.py)
- [habitat-baselines/habitat_baselines/rl/hrl/skills/place.py](habitat-baselines/habitat_baselines/rl/hrl/skills/place.py)
- [habitat-baselines/habitat_baselines/rl/hrl/skills/reset.py](habitat-baselines/habitat_baselines/rl/hrl/skills/reset.py)
- [habitat-baselines/habitat_baselines/rl/hrl/utils.py](habitat-baselines/habitat_baselines/rl/hrl/utils.py)
- [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py](habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py)
- [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py](habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py)
- [habitat-baselines/habitat_baselines/rl/multi_agent/self_play_wrappers.py](habitat-baselines/habitat_baselines/rl/multi_agent/self_play_wrappers.py)
- [habitat-baselines/habitat_baselines/rl/multi_agent/utils.py](habitat-baselines/habitat_baselines/rl/multi_agent/utils.py)
- [habitat-baselines/habitat_baselines/rl/ppo/evaluator.py](habitat-baselines/habitat_baselines/rl/ppo/evaluator.py)
- [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py](habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py)
- [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py](habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py)
- [test/test_rnn_state_encoder.py](test/test_rnn_state_encoder.py)

</details>



This page details the implementation of Hierarchical Reinforcement Learning (HRL) skills, high-level policies, population play, and multi-agent access managers within Habitat-Baselines. It covers how these components enable complex behaviors and multi-agent interactions in simulated environments.

## Hierarchical Reinforcement Learning (HRL) Skills

Habitat-Baselines supports Hierarchical Reinforcement Learning (HRL) by decomposing complex tasks into a set of simpler, learned "skills" and a high-level policy that orchestrates these skills.

### Skill Policies

Skills are essentially low-level policies designed to achieve specific sub-goals. They inherit from `NnSkillPolicy` [habitat-baselines/habitat_baselines/rl/hrl/skills/nn_skill.py](). Each skill defines its own termination conditions and how it processes observations and actions.

#### `ArtObjSkillPolicy`
The `ArtObjSkillPolicy` [habitat-baselines/habitat_baselines/rl/hrl/skills/art_obj.py]() is an example of a skill designed for interacting with articulated objects. It tracks whether the agent has left a "start zone" and terminates when the end-effector is at a resting position and not holding an object.

- `on_enter()` [habitat-baselines/habitat_baselines/rl/hrl/skills/art_obj.py:17-40]() initializes internal state variables like `_did_leave_start_zone` and `_episode_start_resting_pos`.
- `_is_skill_done()` [habitat-baselines/habitat_baselines/rl/hrl/skills/art_obj.py:42-67]() determines skill termination based on the agent's relative resting position and whether it's holding an object, considering a `start_zone_radius` and `at_resting_threshold`.

#### `PickSkillPolicy`
The `PickSkillPolicy` [habitat-baselines/habitat_baselines/rl/hrl/skills/pick.py]() (and its subclass `PlaceSkillPolicy` [habitat-baselines/habitat_baselines/rl/hrl/skills/place.py]()) are fundamental for manipulation tasks.

- `PlaceSkillPolicy` [habitat-baselines/habitat_baselines/rl/hrl/skills/place.py]() extends `PickSkillPolicy` to handle placing objects. It defines `PlaceSkillArgs` [habitat-baselines/habitat_baselines/rl/hrl/skills/place.py:18-20]() to specify the object and target for placement.
- `_mask_pick()` [habitat-baselines/habitat_baselines/rl/hrl/skills/place.py:25-31]() in `PlaceSkillPolicy` ensures that the grasp action is masked out if the object is already released, preventing regrabbing.
- `_is_skill_done()` [habitat-baselines/habitat_baselines/rl/hrl/skills/place.py:33-50]() for `PlaceSkillPolicy` terminates when the agent is not holding an object and its end-effector is at the resting position within a threshold.

#### Other Skills
Other skills include:
- `NoopSkillPolicy` [habitat-baselines/habitat_baselines/rl/hrl/skills/noop.py]() for doing nothing.
- `ResetSkillPolicy` [habitat-baselines/habitat_baselines/rl/hrl/skills/reset.py]() for resetting the agent's arm.
- `NavSkillPolicy` [habitat-baselines/habitat_baselines/rl/hrl/skills/nav.py]() for navigation.

### High-Level Policies

High-level policies are responsible for selecting and sequencing low-level skills.

#### `FixedHighLevelPolicy`
The `FixedHighLevelPolicy` [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py]() executes a predefined sequence of high-level actions, typically parsed from the `solution` field of a PDDL problem file.

- It stores the plan as `_solution_actions` [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:20-21](), a list of tuples containing action names and arguments.
- `_parse_solution_actions()` [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:45-66]() extracts the action sequence from the PDDL solution.
- `get_next_skill()` [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:107-141]() retrieves the next skill from the plan based on `_next_sol_idxs` [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:33]().
- `apply_mask()` [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:68-76]() and `filter_envs()` [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py:143-158]() handle environment pausing and filtering for active environments.

### HRL Training (`HRLPPO`)
The `HRLPPO` [habitat-baselines/habitat_baselines/rl/hrl/hrl_ppo.py]() class extends the standard PPO algorithm to support HRL. It's registered as an updater and handles the specific loss calculations for hierarchical policies. `HRLDDPPO` [habitat-baselines/habitat_baselines/rl/hrl/hrl_ppo.py:135-136]() is its distributed counterpart.

- `_update_from_batch()` [habitat-baselines/habitat_baselines/rl/hrl/hrl_ppo.py:19-132]() computes the policy and value losses, incorporating auxiliary losses from skills.

## Multi-Agent Access Managers

The `MultiAgentAccessMgr` [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py]() is a key component for managing multiple agents, whether in cooperative or competitive settings. It maintains a population of agents and selects a subset to be active in the environment.

### Architecture
The `MultiAgentAccessMgr` wraps individual agent components (policies, updaters, storage) into multi-agent versions (`MultiPolicy`, `MultiUpdater`, `MultiStorage`) to handle batched operations across agents.

#### `MultiAgentAccessMgr` Initialization
During initialization, `MultiAgentAccessMgr` [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py:45-98]() performs the following:
1. **Agent Creation**: It iterates through `num_agent_types` and `num_pool_agents_per_type` to create a pool of `SingleAgentAccessMgr` instances [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py:173-188]().
2. **Checkpoint Loading**: Optionally loads checkpoints for specific agent types using `_load_type1_ckpts()` [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py:99-114]().
3. **Multi-Component Creation**: Calls `_create_multi_components()` [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py:119-160]() to instantiate `MultiPolicy`, `MultiUpdater`, and `MultiStorage`. These wrappers handle the aggregation and distribution of data for multiple agents.
4. **Self-Play Support**: If `self_play_batched` is enabled in the configuration, it uses `SelfBatchedPolicy`, `SelfBatchedUpdater`, and `SelfBatchedStorage` [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py:126-128]() for self-play scenarios.

### Multi-Agent Policy (`MultiPolicy`)
The `MultiPolicy` [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:108]() class wraps a set of individual `Policy` instances. It's responsible for splitting observations and concatenating outputs for multiple agents.

- `set_active()` [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:119-120]() sets the currently active policies from the agent pool.
- `hidden_state_shape` [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:137-149]() and `hidden_state_shape_lens` [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:127-134]() provide aggregated hidden state information.
- `update_hidden_state()` [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:151-169]() updates the hidden states of individual policies based on the `should_inserts` flag in `MultiAgentPolicyActionData`.
- `act()` [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:171-209]() takes batched observations and hidden states, splits them for each active policy, calls `act()` on each, and then concatenates the results into a `MultiAgentPolicyActionData` object.
- `get_value()` [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:211-224]() similarly aggregates value predictions.

#### `MultiAgentPolicyActionData`
This dataclass [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:24-53]() extends `PolicyActionData` to store actions and other policy outputs for multiple agents.
- `_unpack()` [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:55-69]() and `unpack()` [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py:71-89]() methods are crucial for distributing the combined policy outputs back to individual agents.

### Multi-Agent Storage (`MultiStorage`) and Updater (`MultiUpdater`)
Similar to `MultiPolicy`, `MultiStorage` and `MultiUpdater` (defined in `pop_play_wrappers.py`) wrap the individual `Storage` and `Updater` instances for each agent, allowing for batched operations during training.

### Self-Play Wrappers
For self-play scenarios, `SelfBatchedPolicy` [habitat-baselines/habitat_baselines/rl/multi_agent/self_play_wrappers.py:15-48](), `SelfBatchedStorage` [habitat-baselines/habitat_baselines/rl/multi_agent/self_play_wrappers.py:51-98](), and `SelfBatchedUpdater` [habitat-baselines/habitat_baselines/rl/multi_agent/self_play_wrappers.py:101-118]() are used. These are currently placeholders (`NotImplementedError`) but indicate the design for future self-play implementations where a single policy might control multiple agents.

### Data Flow in Multi-Agent Systems

The following diagram illustrates the data flow when `MultiAgentAccessMgr` is used with `MultiPolicy` during evaluation. A similar flow applies during training with `MultiUpdater` and `MultiStorage`.

```mermaid
graph TD
    subgraph "Environment"
        E[VectorEnv] -- "Observations, Rewards, Dones, Infos" --> MAAM
    end

    subgraph "MultiAgentAccessMgr"
        MAAM[MultiAgentAccessMgr] -- "Batch Observations" --> MP
        MP[MultiPolicy] -- "Actions, RNN States, Values, Log Probs" --> MAAD[MultiAgentPolicyActionData]
        MAAD -- "Unpack per Agent" --> A1_ACT[Agent 1 Actions]
        MAAD -- "Unpack per Agent" --> A2_ACT[Agent 2 Actions]
        MAAD -- "Unpack per Agent" --> AN_ACT[Agent N Actions]
        A1_ACT & A2_ACT & AN_ACT -- "Concatenate for Env Step" --> E
        MAAM -- "Update Hidden States" --> MP
    end

    subgraph "Individual Agent Policies (within MultiPolicy)"
        MP -- "Split Observations" --> P1[Policy 1]
        MP -- "Split Observations" --> P2[Policy 2]
        MP -- "Split Observations" --> PN[Policy N]
        P1 -- "Agent 1 Outputs" --> MAAD
        P2 -- "Agent 2 Outputs" --> MAAD
        PN -- "Agent N Outputs" --> MAAD
    end

    style MAAM fill:#f9f,stroke:#333,stroke-width:2px
    style MP fill:#bbf,stroke:#333,stroke-width:2px
    style MAAD fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#cfc,stroke:#333,stroke-width:2px
```
**Diagram: Multi-Agent Data Flow during Evaluation**
Sources:
- [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py]()
- [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py]()
- [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py:135-160]()

### Multi-Agent Sensors and Measures
Habitat provides specific sensors and measures for multi-agent environments, particularly useful in rearrangement tasks.

- `DidAgentsCollide` [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:19-57]() is a `Measure` that detects if two agents are currently colliding. It only supports two-agent setups.
- `NumAgentsCollide` [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:60-85]() is a `Measure` that accumulates the number of steps agents are in collision during an episode.
- `OtherAgentGps` [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:88-117]() is a `Sensor` that provides the relative GPS coordinates of the other agent.
- `MultiAgentGlobalPredicatesSensor` [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:120-157]() provides PDDL predicates specific to the agent the sensor is configured for.
- `AreAgentsWithinThreshold` [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py:160-206]() is a `Sensor` that indicates if agents are within a specified elliptical threshold of each other, suggesting a potential collision or need for replanning.

### Utility Functions
- `add_agent_prefix()` [habitat-baselines/habitat_baselines/rl/multi_agent/utils.py:37-38]() and `update_dict_with_agent_prefix()` [habitat-baselines/habitat_baselines/rl/multi_agent/utils.py:17-34]() are used to manage observation and action dictionary keys by adding or removing agent-specific prefixes (e.g., `agent_0_rgb`).
- `find_action_range()` [habitat-baselines/habitat_baselines/rl/hrl/utils.py:11-29]() helps in identifying the start and end indices of an action key within a flattened action tensor, which is useful for multi-agent or HRL policies where actions might be concatenated.

### Multi-Agent Evaluation

The `HabitatEvaluator` [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py]() handles the evaluation loop for agents, including multi-agent scenarios.

```mermaid
graph TD
    subgraph "Evaluation Loop"
        HE[HabitatEvaluator.evaluate_agent] --> Reset[envs.reset()]
        Reset --> BatchObs[batch_obs]
        BatchObs --> ApplyTransforms[apply_obs_transforms_batch]
        ApplyTransforms --> GetAction[agent.actor_critic.act]
        GetAction -- "MultiAgentPolicyActionData" --> UpdateHidden[agent.actor_critic.update_hidden_state]
        GetAction -- "Env Actions" --> Step[envs.step()]
        Step --> ProcessOutputs[Process observations, rewards, dones, infos]
        ProcessOutputs -- "Episode Done" --> LogStats[Log episode stats]
        ProcessOutputs -- "Not Done" --> GetAction
        HE --> PauseEnvs[pause_envs]
    end

    subgraph "Multi-Agent Specifics"
        GetAction -- "space_lengths (hidden_state_lens, action_space_lens)" --> MultiAgentPolicy[MultiPolicy.act]
        UpdateHidden -- "test_recurrent_hidden_states, prev_actions, action_data" --> MultiAgentPolicy[MultiPolicy.update_hidden_state]
    end

    style HE fill:#f9f,stroke:#333,stroke-width:2px
    style MultiAgentPolicy fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: Multi-Agent Evaluation Flow**
Sources:
- [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py:39-177]()
- [habitat-baselines/habitat_baselines/rl/ppo/evaluator.py:57-105]()

The `evaluate_agent` method [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py:39-51]() in `HabitatEvaluator` manages the evaluation process. For multi-agent setups, it specifically handles:
- **Hidden State and Action Space Lengths**: It retrieves `hidden_state_lens` [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py:71]() and `action_space_lens` [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py:72]() from the agent's actor-critic, which are crucial for `MultiPolicy` to correctly split and concatenate data for individual agents [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py:139-141]().
- **Hidden State Updates**: It calls `agent.actor_critic.update_hidden_state()` [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py:157-159]() to update the recurrent hidden states and previous actions for each agent based on the `should_inserts` flag from the `MultiAgentPolicyActionData`.
- **Environment Pausing**: The `pause_envs` utility function [habitat-baselines/habitat_baselines/rl/ppo/evaluator.py:57-105]() is used to manage active environments, ensuring that only relevant data is processed when some environments are paused (e.g., due to episode completion).

Sources:
- [habitat-baselines/habitat_baselines/rl/multi_agent/pop_play_wrappers.py]()
- [habitat-baselines/habitat_baselines/rl/multi_agent/multi_agent_access_mgr.py]()
- [habitat-baselines/habitat_baselines/rl/multi_agent/self_play_wrappers.py]()
- [habitat-baselines/habitat_baselines/rl/multi_agent/utils.py]()
- [habitat-baselines/habitat_baselines/rl/hrl/hl/fixed_policy.py]()
- [habitat-baselines/habitat_baselines/rl/hrl/hrl_ppo.py]()
- [habitat-baselines/habitat_baselines/rl/hrl/skills/art_obj.py]()
- [habitat-baselines/habitat_baselines/rl/hrl/skills/noop.py]()
- [habitat-baselines/habitat_baselines/rl/hrl/skills/pick.py]()
- [habitat-baselines/habitat_baselines/rl/hrl/skills/place.py]()
- [habitat-baselines/habitat_baselines/rl/hrl/skills/reset.py]()
- [habitat-baselines/habitat_baselines/rl/hrl/skills/nav.py]()
- [habitat-baselines/habitat_baselines/rl/hrl/utils.py]()
- [habitat-lab/habitat/tasks/rearrange/multi_agent_sensors.py]()
- [habitat-baselines/habitat_baselines/rl/ppo/habitat_evaluator.py]()
- [habitat-baselines/habitat_baselines/rl/ppo/evaluator.py]()

---

# Page: Observation Transformers

# Observation Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-baselines/habitat_baselines/common/obs_transformers.py](habitat-baselines/habitat_baselines/common/obs_transformers.py)
- [habitat-baselines/habitat_baselines/rl/ddppo/data_generation/create_gibson_large_dataset.py](habitat-baselines/habitat_baselines/rl/ddppo/data_generation/create_gibson_large_dataset.py)
- [habitat-lab/habitat/articulated_agent_controllers/humanoid_rearrange_controller.py](habitat-lab/habitat/articulated_agent_controllers/humanoid_rearrange_controller.py)
- [habitat-lab/habitat/config/default.py](habitat-lab/habitat/config/default.py)
- [habitat-lab/habitat/config/read_write.py](habitat-lab/habitat/config/read_write.py)
- [habitat-lab/habitat/core/simulator.py](habitat-lab/habitat/core/simulator.py)
- [habitat-lab/habitat/tasks/nav/shortest_path_follower.py](habitat-lab/habitat/tasks/nav/shortest_path_follower.py)
- [test/test_baseline_trainers.py](test/test_baseline_trainers.py)
- [test/test_obs_transformers.py](test/test_obs_transformers.py)

</details>



## Purpose and Scope

Observation Transformers are a system in Habitat-Lab that allows pre-processing of sensor observations before they are fed into neural network policies or other components. This document describes the transformer infrastructure, common transformers, and how to use them to modify observations from sensors such as RGB cameras, depth sensors, and semantic sensors.

For information about sensors themselves and how they generate observations, see [Sensors and Observations](). For details about the training pipeline that commonly uses these transformers, see [Training Pipeline]().

## Overview

Observation Transformers act as configurable modules in the Habitat training and evaluation pipeline. They transform the raw sensor outputs into suitable formats for neural network consumption. Common transformations include resizing, cropping, and converting between different camera projection models.

```mermaid
flowchart LR
    subgraph "Simulation"
        Env["habitat.Env"]
        Sensors["Sensor Suite<br>Raw observations"]
    end
    
    subgraph "Observation Processing"
        ObsTransformers["Observation Transformers<br>Process raw observations"]
        ResizeCrop["Resize & Crop<br>Modify observation dimensions"]
        ProjConvert["Projection Converters<br>Change camera projections"]
    end
    
    subgraph "Training System"
        Policy["Neural Network Policy"]
        Encoder["Observation Encoders"]
    end
    
    Env --> Sensors
    Sensors --> ObsTransformers
    ObsTransformers --> ResizeCrop
    ObsTransformers --> ProjConvert
    ResizeCrop --> Encoder
    ProjConvert --> Encoder
    Encoder --> Policy
```

Sources: [habitat-baselines/habitat_baselines/common/obs_transformers.py:8-22](), [test/test_baseline_trainers.py:59-62]()

## Core Architecture

The Observation Transformer system is built around a base class that defines the interface for all transformers. Each transformer is a PyTorch module that can efficiently process batches of observations.

```mermaid
classDiagram
    class ObservationTransformer {
        +transform_observation_space(observation_space)
        +from_config(config)*
        +forward(observations)
    }
    
    class ResizeShortestEdge {
        +size: int
        +channels_last: bool
        +trans_keys: Tuple[str]
        +transform_observation_space()
        +forward()
    }
    
    class CenterCropper {
        +size: Tuple[int, int]
        +channels_last: bool
        +trans_keys: Tuple[str]
        +transform_observation_space()
        +forward()
    }
    
    class ProjectionTransformer {
        +converter: ProjectionConverter
        +sensor_uuids: List[str]
        +image_shape: Tuple[int, int]
        +transform_observation_space()
        +forward()
    }
    
    class Cube2Equirect {
        +equ_h: int
        +equ_w: int
    }
    
    ObservationTransformer <|-- ResizeShortestEdge
    ObservationTransformer <|-- CenterCropper
    ObservationTransformer <|-- ProjectionTransformer
    ProjectionConverter <|-- Cube2Equirect
```

Sources: [habitat-baselines/habitat_baselines/common/obs_transformers.py:47-67](), [habitat-baselines/habitat_baselines/common/obs_transformers.py:70-152](), [habitat-baselines/habitat_baselines/common/obs_transformers.py:156-231](), [habitat-baselines/habitat_baselines/common/obs_transformers.py:864-915](), [habitat-baselines/habitat_baselines/common/obs_transformers.py:843-861]()

### Base Transformer Class

The `ObservationTransformer` class is the foundation for all transformers in the system. It defines two key methods:

1.  `transform_observation_space()`: Modifies the observation space to match the transformations being applied.
2.  `forward()`: The actual transformation function that processes the observations.

```python
class ObservationTransformer(nn.Module, metaclass=abc.ABCMeta):
    """Base class that all observation transformers should extend."""
    
    def transform_observation_space(self, observation_space: spaces.Dict, **kwargs):
        return observation_space
    
    @classmethod
    @abc.abstractmethod
    def from_config(cls, config: "DictConfig"):
        pass
    
    def forward(self, observations: Dict[str, torch.Tensor]) -> Dict[str, torch.Tensor]:
        return observations
```

Sources: [habitat-baselines/habitat_baselines/common/obs_transformers.py:47-67]()

## Common Transformers

### ResizeShortestEdge

The `ResizeShortestEdge` transformer resizes the input observations so that their shortest edge matches a specified size while maintaining the aspect ratio.

```python
@baseline_registry.register_obs_transformer()
class ResizeShortestEdge(ObservationTransformer):
    def __init__(self, size: int, channels_last: bool = True, 
                 trans_keys: Tuple[str, ...] = ("rgb", "depth", "semantic"),
                 semantic_key: str = "semantic"):
        """
        Args:
            size: The size to resize the shortest edge to
            channels_last: Indicates if channels is the last dimension
            trans_keys: Which observation keys to transform
            semantic_key: Key identifier for semantic observations
        """
```

Sources: [habitat-baselines/habitat_baselines/common/obs_transformers.py:70-152]()

### CenterCropper

The `CenterCropper` transformer performs center cropping on the input observations to make them a fixed size.

```python
@baseline_registry.register_obs_transformer()
class CenterCropper(ObservationTransformer):
    """An observation transformer is a simple nn module that center crops your input."""
    def __init__(
        self,
        size: Union[numbers.Integral, Tuple[int, int]],
        channels_last: bool = True,
        trans_keys: Tuple[str, ...] = ("rgb", "depth", "semantic"),
    ):
        """Args:
        size: A sequence (h, w) or int of the size you wish to resize/center_crop.
                If int, assumes square crop
        channels_list: indicates if channels is the last dimension
        trans_keys: The list of sensors it will try to centercrop.
        """
```

Sources: [habitat-baselines/habitat_baselines/common/obs_transformers.py:156-178]()

## Camera Projection System

A significant part of the Observation Transformers system is devoted to handling different camera projection models. This system allows conversion between various camera models such as perspective, equirectangular, and fisheye projections.

```mermaid
flowchart TD
    subgraph "Camera Projection System"
        CameraProj["CameraProjection<br>Base Class"]
        Perspective["PerspectiveProjection<br>Standard pinhole camera"]
        Equirect["EquirectProjection<br>360° panoramic view"]
        Fisheye["FisheyeProjection<br>Wide-angle lens view"]
        
        ProjConverter["ProjectionConverter<br>Converts between projections"]
        Cube2Eq["Cube2Equirect<br>Converts cubemap to equirectangular"]
    end
    
    CameraProj --> Perspective
    CameraProj --> Equirect
    CameraProj --> Fisheye
    
    Perspective --"input"--> ProjConverter
    Equirect --"input/output"--> ProjConverter
    Fisheye --"input/output"--> ProjConverter
    
    ProjConverter --> Cube2Eq
```

Sources: [habitat-baselines/habitat_baselines/common/obs_transformers.py:239-302](), [habitat-baselines/habitat_baselines/common/obs_transformers.py:345-411](), [habitat-baselines/habitat_baselines/common/obs_transformers.py:414-481](), [habitat-baselines/habitat_baselines/common/obs_transformers.py:484-598](), [habitat-baselines/habitat_baselines/common/obs_transformers.py:602-803](), [habitat-baselines/habitat_baselines/common/obs_transformers.py:843-861]()

### Camera Projection Base Classes

The camera projection system begins with a base `CameraProjection` class that defines the interface for different projection models:

```python
class CameraProjection(metaclass=abc.ABCMeta):
    """Base class for camera projection models"""
    
    @abc.abstractmethod
    def projection(self, world_pts: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """Project 3D points onto image plane"""
        
    @abc.abstractmethod
    def unprojection(self, with_rotation: bool = True) -> Tuple[torch.Tensor, torch.Tensor]:
        """Unproject 2D image points onto unit sphere"""
```

The system implements several common camera projection types:

1.  **PerspectiveProjection**: Standard pinhole camera model
2.  **EquirectProjection**: 360° equirectangular (panoramic) projection
3.  **FisheyeProjection**: Wide-angle lens model based on the Double Sphere Camera Model

Sources: [habitat-baselines/habitat_baselines/common/obs_transformers.py:239-302](), [habitat-baselines/habitat_baselines/common/obs_transformers.py:345-411](), [habitat-baselines/habitat_baselines/common/obs_transformers.py:414-481](), [habitat-baselines/habitat_baselines/common/obs_transformers.py:484-598]()

### Projection Conversion

The `ProjectionConverter` class handles the conversion between different camera projection models:

```python
class ProjectionConverter(nn.Module):
    """Converts images between different projection models"""
    
    def __init__(self, input_projections: Union[List[CameraProjection], CameraProjection],
                 output_projections: Union[List[CameraProjection], CameraProjection]):
        """
        Args:
            input_projections: Input projection models
            output_projections: Output projection models to convert to
        """
```

A common use case is `Cube2Equirect`, which converts cubemap images to equirectangular projection:

```python
class Cube2Equirect(ProjectionConverter):
    """Converts cubemap images to equirectangular projection"""
    
    def __init__(self, equ_h: int, equ_w: int):
        """
        Args:
            equ_h: Height of the output equirectangular image
            equ_w: Width of the output equirectangular image
        """
```

Sources: [habitat-baselines/habitat_baselines/common/obs_transformers.py:602-803](), [habitat-baselines/habitat_baselines/common/obs_transformers.py:843-861]()

## Using Observation Transformers

Observation transformers can be configured in the Habitat configuration files. Here's an example of how to set up transformers:

```yaml
habitat_baselines:
  rl:
    policy:
      main_agent:
        obs_transforms:
          center_cropper:
            height: 256
            width: 256
            channels_last: True
            trans_keys: ["rgb", "depth", "semantic"]
          
          resize_shortest_edge:
            size: 256
            channels_last: True
            trans_keys: ["rgb", "depth"]
            semantic_key: "semantic"
```

The transformers are applied in the order they are defined in the configuration.

Sources: [test/test_baseline_trainers.py:58-63](), [test/test_baseline_trainers.py:137-139]()

### Conversion Between Camera Models

For camera projection conversions, you can use the `Cube2Eq` or `Cube2Fish` transformers. These are defined by `Cube2EqConfig` and `Cube2FishConfig` respectively [habitat_baselines/config/default_structured_configs.py:42-44]().

```yaml
habitat_baselines:
  rl:
    policy:
      main_agent:
        obs_transforms:
          cube2eq:
            sensor_uuids: ["rgb_0", "rgb_1", "rgb_2", "rgb_3", "rgb_4", "rgb_5"]
            width: 256
            height: 256
```

This would convert cubemap images from six camera sensors into a single equirectangular image. The `test_cubemap_stitching` function in `test_baseline_trainers.py` demonstrates how to configure and test these transformations for RGB and depth sensors [test/test_baseline_trainers.py:177-181](). It dynamically creates multiple sensors (e.g., 6 for cubemap) and then applies the transformation [test/test_baseline_trainers.py:185-232]().

Sources: [test/test_baseline_trainers.py:222-226](), [test/test_baseline_trainers.py:228-232](), [habitat_baselines/config/default_structured_configs.py:42-44](), [test/test_baseline_trainers.py:177-181](), [test/test_baseline_trainers.py:185-232]()

## Implementation Details

### Registration System

Observation transformers are registered with the `baseline_registry` to make them accessible through configuration:

```python
@baseline_registry.register_obs_transformer()
class ResizeShortestEdge(ObservationTransformer):
    # ...
```

When creating a new transformer, you should register it with this decorator.

Sources: [habitat-baselines/habitat_baselines/common/obs_transformers.py:69](), [habitat-baselines/habitat_baselines/common/obs_transformers.py:155]()

### Transformation of Observation Spaces

An important aspect of observation transformers is that they need to modify not just the observations themselves but also the observation space definition to match:

```python
def transform_observation_space(
    self,
    observation_space: spaces.Dict,
) -> spaces.Dict:
    """Updates the observation space to reflect the transformed observations"""
    # ...
    return modified_observation_space
```

This ensures that any components expecting observations to be of a particular shape can properly validate them. The `test_transforms` function in `test_obs_transformers.py` explicitly verifies that the `modified_obs_space` matches the output of `apply_obs_transforms_obs_space` and that the transformed observations are contained within this space [test/test_obs_transformers.py:50-64]().

Sources: [habitat-baselines/habitat_baselines/common/obs_transformers.py:92-118](), [habitat-baselines/habitat_baselines/common/obs_transformers.py:179-202](), [test/test_obs_transformers.py:50-64]()

## Conclusion

Observation Transformers provide a flexible way to process sensor observations in Habitat-Lab. They can resize, crop, and convert between different camera projection models, making them essential for preparing inputs for neural network policies. By configuring the appropriate transformers, you can ensure that your observations are in the right format for your specific task and model architecture.

---

# Page: Performance Benchmarking

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/benchmark.py](examples/benchmark.py)
- [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/humanoid_oracle.yaml](habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/humanoid_oracle.yaml)
- [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/multi_agent_bench.yaml](habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/multi_agent_bench.yaml)
- [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/single_agent_bench.yaml](habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/single_agent_bench.yaml)
- [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/spot_humanoid_oracle.yaml](habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/spot_humanoid_oracle.yaml)
- [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/spot_oracle.yaml](habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/spot_oracle.yaml)
- [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/spot_spot_oracle.yaml](habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/spot_spot_oracle.yaml)
- [habitat-lab/habitat/config/habitat/task/rearrange/pddl/tidy_house_2obj.yaml](habitat-lab/habitat/config/habitat/task/rearrange/pddl/tidy_house_2obj.yaml)
- [habitat-lab/habitat/core/benchmark.py](habitat-lab/habitat/core/benchmark.py)
- [habitat-lab/habitat/core/challenge.py](habitat-lab/habitat/core/challenge.py)
- [scripts/generate_profile_shell_scripts.py](scripts/generate_profile_shell_scripts.py)
- [scripts/hab3_bench/README.md](scripts/hab3_bench/README.md)

</details>



This page documents the performance benchmarking system in Habitat, which enables users to evaluate and compare agent performance across different tasks, environments, and metrics. For information about training agents, see [Training Pipeline](#7.1), and for details on observation transformations, see [Observation Transformers](#7.3).

## Overview

The performance benchmarking system in Habitat provides tools to:

1. Evaluate trained policies on standard benchmarks
2. Compare agent performance across different metrics
3. Run evaluations in parallel for efficient testing
4. Visualize and analyze agent behavior

```mermaid
flowchart TD
    subgraph "Benchmarking System"
        A["Benchmark Class<br>Main evaluation interface"] --> B["Agent<br>Policy implementation"]
        A --> C["Environment<br>Task simulation"]
        A --> D["Metrics<br>Performance measurement"]
        A --> E["Visualization<br>Agent behavior analysis"]

        C --> F["Episodes<br>Test scenarios"]
        D --> G["Success metrics<br>Task completion"]
        D --> H["Efficiency metrics<br>Path optimality"]
        D --> I["Custom metrics<br>Task-specific evaluation"]
    end
```

Sources: [examples/benchmark.py:30-37]()

## Benchmark Class

The primary interface for benchmarking is the `habitat.Benchmark` class, which provides a standardized way to evaluate agents on specific tasks.

### Basic Usage

```python
# Initialize a simple agent
agent = MyAgent()

# Create a benchmark with a task configuration
benchmark = habitat.Benchmark("path/to/task/config.yaml")

# Evaluate the agent on multiple episodes
metrics = benchmark.evaluate(agent, num_episodes=100)

# Display the results
for k, v in metrics.items():
    print(f"{k}: {v:.3f}")
```

The `evaluate` method runs the agent through the specified number of episodes and returns a dictionary of performance metrics. The `habitat.Benchmark` class [habitat-lab/habitat/core/benchmark.py:25-27]() can perform both local and remote evaluations. For local evaluation, it initializes a `habitat.Env` [habitat-lab/habitat/core/benchmark.py:42]() and iterates through episodes, collecting metrics [habitat-lab/habitat/core/benchmark.py:124-172](). For remote evaluation, it uses gRPC to communicate with an evaluation server [habitat-lab/habitat/core/benchmark.py:44-122]().

The `habitat.Challenge` class [habitat-lab/habitat/core/challenge.py:13-14]() extends `habitat.Benchmark` to specifically handle challenge configurations and submit results to a remote evaluation server.

Sources: [examples/benchmark.py:22-36](), [habitat-lab/habitat/core/benchmark.py:25-186](), [habitat-lab/habitat/core/challenge.py:13-25]()

## Metrics System

Habitat's benchmarking system collects and processes various metrics to evaluate agent performance.

### Standard Metrics

| Metric | Description | Typical Tasks |
| :--------------------- | :------------------------------------------ | :-------------------- |
| Success Rate | Percentage of episodes where agent completes the task | All |
| SPL (Success weighted by Path Length) | Success rate weighted by path optimality | Navigation |
| Episode Length | Number of steps to complete episode | All |
| Total Reward | Cumulative reward over the episode | All |
| Distance To Goal | Final distance to target | Navigation, PointNav |
| Collisions | Number of collisions with obstacles | Navigation, Rearrangement |
| Task-specific metrics | Custom metrics for specific tasks | Varies |

### Metric Collection

Habitat environments return an `info` dictionary after each step, which contains all tracked metrics:

```mermaid
flowchart TD
    A["Environment Step<br>env.step(action)"] --> B["Return Tuple<br>(observation, reward, done, info)"]
    B --> C["Info Dictionary<br>Contains all metrics"]
    C --> D["Scalar Metrics<br>Numeric performance values"]
    C --> E["Non-Scalar Metrics<br>Maps, collision data, etc."]

    F["extract_scalars_from_info()<br>Processes metrics"] --> D
    G["extract_scalars_from_infos()<br>Processes metrics across episodes"] --> F
```

The utility functions `extract_scalars_from_info()` and `extract_scalars_from_infos()` automatically extract and process scalar metrics from the info dictionaries.

Sources: [habitat-lab/habitat/core/benchmark.py:158-166]()

## Creating Custom Benchmarks

### Defining Evaluation Environments

To benchmark on a custom task, you first need to define the environment configuration:

```python
# Load a configuration
config = habitat.get_config(config_path="path/to/config.yaml")

# Create an RLEnv for reinforcement learning tasks
env = habitat.RLEnv(config=config)

# Create a benchmark
benchmark = habitat.Benchmark(config)
```

### Implementing a Custom Agent

Agents must implement the `habitat.Agent` interface:

```python
class MyAgent(habitat.Agent):
    def reset(self):
        # Initialize agent state
        pass

    def act(self, observations):
        # Process observations and return an action
        return {"action": chosen_action}
```

An example of a simple `ForwardOnlyAgent` is provided in `examples/benchmark.py` [examples/benchmark.py:13-19](). This agent always takes the `HabitatSimActions.move_forward` action.

Sources: [examples/benchmark.py:13-19]()

## Parallel Benchmarking

For efficient evaluation, especially with large models or many episodes, Habitat provides parallel benchmarking capabilities using VectorEnv.

```mermaid
flowchart TD
    A["Benchmark"] --> B["VectorEnv<br>Parallel environment execution"]
    B --> C1["Environment 1"]
    B --> C2["Environment 2"]
    B --> C3["Environment 3"]
    B --> CN["Environment N"]

    D["Policy"] --> E["Batched Inference<br>Process multiple observations"]
    E --> F["Batched Actions<br>Return actions for all envs"]

    B --> G["Collect Metrics<br>Across all environments"]
    G --> H["Aggregate Results<br>Final performance statistics"]
```

The parallel benchmarking system manages:
- Running multiple environments simultaneously
- Batching observations for efficient processing
- Collecting and aggregating metrics across environments
- Tracking timing information for performance analysis

Sources: [habitat-lab/habitat/core/vector_env.py]()

## Performance Testing System

Habitat includes a comprehensive testing system that can be used to benchmark different configurations and algorithms.

### Test Configuration

The testing system allows specifying:
- Task configuration
- Number of update steps
- Target performance thresholds
- Trainer types (e.g., DDPPO, VER)
- Environment configuration overrides

```python
# Example test configuration
config = get_config(
    "rearrange/rl_skill.yaml",
    [
        "habitat_baselines.num_updates=3",
        "habitat.dataset.split=minival",
        "benchmark/rearrange/skills=place",
    ],
)
```

Sources: [habitat-lab/habitat/config/default.py:100-101]()

### Performance Visualization

For visual analysis of agent performance, Habitat provides utilities to visualize agent behavior:

```python
# Render agent observation and trajectory
images = []
while not env.habitat_env.episode_over:
    action = agent.act(observations)
    observations, reward, done, info = env.step(action)

    # Create visualization
    rgb_image = observations["rgb"]
    top_down_map = draw_top_down_map(info, rgb_image.shape[0])
    output_image = np.concatenate((rgb_image, top_down_map), axis=1)
    images.append(output_image)

# Create video of the agent trajectory
images_to_video(images, output_dir, "trajectory")
```

Sources: [examples/shortest_path_follower_example.py:35-90]()

## Benchmarking Performance Progress

To evaluate improvement over training, the benchmark system can track performance metrics against target thresholds:

```mermaid
flowchart LR
    A["Training Checkpoints"] --> B["Benchmark Evaluation"]
    B --> C["Performance Metrics"]
    C --> D["Compare to Targets"]

    D --> E["Success Rate >= Target?"]
    D --> F["Reward >= Target?"]
    D --> G["SPL >= Target?"]

    E --> H["Pass/Fail<br>Performance Test"]
    F --> H
    G --> H
```

The testing framework compares performance metrics to target thresholds to determine whether models are improving adequately during training.

## Timing and Efficiency Analysis

The benchmarking system also tracks timing information to analyze computational efficiency. The `scripts/generate_profile_shell_scripts.py` script [scripts/generate_profile_shell_scripts.py:1-255]() is a reference for profiling DDPPO PointNav using NVIDIA Nsight Systems. It generates shell scripts to capture performance profiles, either for a specific step range or time duration.

### Profiling with Nsight Systems

The script allows configuring various profiling options:
- `program_str`: The Habitat-Lab program to profile (e.g., `python -u -m habitat_baselines.run --config-name=pointnav/ddppo_pointnav.yaml`) [scripts/generate_profile_shell_scripts.py:25]().
- `nsys_path`: Path to the Nsight Systems `nsys` command-line tool [scripts/generate_profile_shell_scripts.py:29]().
- `do_capture_step_range`: Whether to capture a range of training steps or a time range [scripts/generate_profile_shell_scripts.py:36]().
    - If `True`, `capture_start_step` and `num_steps_to_capture` define the profiling window [scripts/generate_profile_shell_scripts.py:49-59]().
    - If `False`, `nsys_capture_delay_seconds` and `nsys_capture_duration_seconds` define the profiling window [scripts/generate_profile_shell_scripts.py:61-62]().
- `do_slurm`: Whether to launch the program distributed using Slurm [scripts/generate_profile_shell_scripts.py:66]().
- `profile_output_folder`: Directory to save profile outputs [scripts/generate_profile_shell_scripts.py:71]().
- `capture_all_tasks`: For distributed runs, whether to profile all tasks or just one [scripts/generate_profile_shell_scripts.py:110]().
- `capture_cuda`: Whether to capture CUDA usage [scripts/generate_profile_shell_scripts.py:114]().
- `capture_opengl`: Whether to capture OpenGL usage (with caveats for older drivers) [scripts/generate_profile_shell_scripts.py:118-121]().
- `export_sqlite`: Whether to export a `.sqlite` database file in addition to the `.qdrep` trace file [scripts/generate_profile_shell_scripts.py:125-126]().

The script generates a shell script that executes the specified program with `nsys` commands, allowing for detailed performance analysis of CPU, GPU, and I/O operations.

```mermaid
graph TD
    A[scripts/generate_profile_shell_scripts.py] --> B{User Configuration}
    B -- "program_str" --> C[Habitat-Lab Program]
    B -- "nsys_path" --> D[Nsight Systems CLI]
    B -- "do_capture_step_range" --> E{Capture Mode}
    E -- "True" --> F[Capture Step Range]
    E -- "False" --> G[Capture Time Range]
    B -- "do_slurm" --> H{Distributed Execution}
    H -- "True" --> I[Slurm Job Submission]
    H -- "False" --> J[Local Execution]
    B -- "profile_output_folder" --> K[Profile Output Directory]
    B -- "capture_cuda" --> L[CUDA Profiling]
    B -- "capture_opengl" --> M[OpenGL Profiling]
    B -- "export_sqlite" --> N[SQLite Export]
    A --> O[Generated Shell Script]
    O --> P[Execute Habitat-Lab Program with Nsys]
    P --> Q[Generate .qdrep Profile]
    N -- "If enabled" --> R[Generate .sqlite Profile]
```

This enables analysis of:
- Environment stepping time
- Agent inference time
- Rendering overhead
- Total evaluation throughput

Sources: [scripts/generate_profile_shell_scripts.py:1-255]()

## Habitat 3.0 Benchmarking

The `scripts/hab3_bench` directory contains utilities for benchmarking user systems against results reported with the release of Habitat 3.0 [scripts/hab3_bench/README.md:1-5]().

### Running the Benchmark

1.  **Install Habitat-Sim and Habitat-Lab**: Ensure both are installed with Bullet physics support [scripts/hab3_bench/README.md:10]().
2.  **Download Benchmark Assets**: Use `habitat_sim.utils.datasets_download` with `hab3_bench_assets` UID, or manually clone from Hugging Face and symlink to `data/hab3_bench_assets` [scripts/hab3_bench/README.md:12-28]().
3.  **Run the Benchmark**: Execute `bash scripts/hab3_bench/bench_runner.sh` [scripts/hab3_bench/README.md:30]().
4.  **Plot Results**: Use `python scripts/hab3_bench/h3_plot_bench.py` [scripts/hab3_bench/README.md:31]().

Customized benchmarks can be run with `scripts/hab3_bench/hab3_benchmark.py` [scripts/hab3_bench/README.md:33]().

### Benchmark Configurations

The Habitat 3.0 benchmarks use specific configurations for single-agent and multi-agent tasks, often involving the `RearrangePddlTask-v0` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/single_agent_bench.yaml:35]().

#### Single-Agent Benchmarks

Configurations like `humanoid_oracle.yaml` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/humanoid_oracle.yaml:1-44]() and `spot_oracle.yaml` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/spot_oracle.yaml:1-20]() define single-agent scenarios. These typically inherit from `single_agent_bench.yaml` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/single_agent_bench.yaml:1-87]() and specify:
-   **Task Type**: `RearrangePddlTask-v0` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/single_agent_bench.yaml:35]()
-   **Task Spec**: e.g., `tidy_house_2obj` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/single_agent_bench.yaml:36]() (defined in [habitat-lab/habitat/config/habitat/task/rearrange/pddl/tidy_house_2obj.yaml:1-45]())
-   **Agent Type**: `SpotRobot` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/single_agent_bench.yaml:72]() or `KinematicHumanoid` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/humanoid_oracle.yaml:39]()
-   **Sensors**: A variety of `lab_sensors` such as `relative_resting_pos_sensor`, `goal_sensor`, `joint_sensor`, `is_holding_sensor`, `end_effector_sensor`, and `localization_sensor` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/single_agent_bench.yaml:14-24]().
-   **Actions**: Often include `oracle_nav_action` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/humanoid_oracle.yaml:18]().

#### Multi-Agent Benchmarks

Configurations like `spot_humanoid_oracle.yaml` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/spot_humanoid_oracle.yaml:1-63]() and `spot_spot_oracle.yaml` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/spot_spot_oracle.yaml:1-50]() define multi-agent scenarios. These inherit from `multi_agent_bench.yaml` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/multi_agent_bench.yaml:1-112]() and specify:
-   **Task Type**: `RearrangePddlTask-v0` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/multi_agent_bench.yaml:43]()
-   **Task Spec**: e.g., `pddl/multi_agent_tidy_house` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/multi_agent_bench.yaml:51]()
-   **Agents**: Multiple agents (e.g., `agent_0`, `agent_1`) with their own configurations, such as `SpotRobot` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/multi_agent_bench.yaml:96]() or `KinematicHumanoid` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/spot_humanoid_oracle.yaml:61]().
-   **Sensors**: Similar to single-agent, but often prefixed with agent IDs (e.g., `agent_0_head_depth`, `agent_1_humanoid_joint_sensor`) [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/multi_agent_bench.yaml:55-78]().
-   **Measurements**: Include multi-agent specific metrics like `did_agents_collide` and `num_agents_collide` [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/multi_agent_bench.yaml:11-12]().

### Interpreting Results

The `README.md` provides guidance on interpreting results, noting that user systems may not exactly match reported benchmarks due to varying settings [scripts/hab3_bench/README.md:36-37]().

Sources: [scripts/hab3_bench/README.md:1-37](), [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/humanoid_oracle.yaml:1-44](), [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/spot_humanoid_oracle.yaml:1-63](), [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/spot_spot_oracle.yaml:1-50](), [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/spot_oracle.yaml:1-20](), [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/single_agent_bench.yaml:1-87](), [habitat-lab/habitat/config/benchmark/rearrange/hab3_bench/multi_agent_bench.yaml:1-112](), [habitat-lab/habitat/config/habitat/task/rearrange/pddl/tidy_house_2obj.yaml:1-45]()

## Conclusion

The performance benchmarking system in Habitat provides a comprehensive framework for evaluating agent performance across a wide range of tasks and metrics. By using standard benchmarks, researchers can fairly compare different approaches and track progress in the field. The profiling tools further enable detailed analysis of computational efficiency.

For examples of specific task benchmarks, see [Navigation Tasks](#4.1) and [Rearrangement Tasks](#4.2). For information about creating custom tasks for benchmarking, see [Custom Task Creation](#4.5).

---

# Page: Baselines Configurations

# Baselines Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-baselines/habitat_baselines/config/instance_imagenav/ddppo_instance_imagenav.yaml](habitat-baselines/habitat_baselines/config/instance_imagenav/ddppo_instance_imagenav.yaml)
- [habitat-baselines/habitat_baselines/config/objectnav/ddppo_objectnav_hm3d.yaml](habitat-baselines/habitat_baselines/config/objectnav/ddppo_objectnav_hm3d.yaml)
- [habitat-baselines/habitat_baselines/config/objectnav/ddppo_objectnav_hssd-hab.yaml](habitat-baselines/habitat_baselines/config/objectnav/ddppo_objectnav_hssd-hab.yaml)
- [habitat-baselines/habitat_baselines/config/objectnav/ddppo_objectnav_procthor-hab.yaml](habitat-baselines/habitat_baselines/config/objectnav/ddppo_objectnav_procthor-hab.yaml)
- [habitat-baselines/habitat_baselines/config/rearrange/rl_rearrange.yaml](habitat-baselines/habitat_baselines/config/rearrange/rl_rearrange.yaml)
- [habitat-baselines/habitat_baselines/config/rearrange/rl_rearrange_easy.yaml](habitat-baselines/habitat_baselines/config/rearrange/rl_rearrange_easy.yaml)
- [habitat-baselines/habitat_baselines/config/rearrange/rl_skill.yaml](habitat-baselines/habitat_baselines/config/rearrange/rl_skill.yaml)
- [habitat-lab/habitat/config/benchmark/nav/objectnav/objectnav_hssd-hab.yaml](habitat-lab/habitat/config/benchmark/nav/objectnav/objectnav_hssd-hab.yaml)
- [habitat-lab/habitat/config/benchmark/nav/objectnav/objectnav_hssd-hab_with_semantic.yaml](habitat-lab/habitat/config/benchmark/nav/objectnav/objectnav_hssd-hab_with_semantic.yaml)
- [habitat-lab/habitat/config/benchmark/nav/objectnav/objectnav_procthor-hab.yaml](habitat-lab/habitat/config/benchmark/nav/objectnav/objectnav_procthor-hab.yaml)
- [habitat-lab/habitat/config/benchmark/nav/objectnav/objectnav_procthor-hab_with_semantic.yaml](habitat-lab/habitat/config/benchmark/nav/objectnav/objectnav_procthor-hab_with_semantic.yaml)
- [habitat-lab/habitat/config/habitat/dataset/objectnav/hssd-hab.yaml](habitat-lab/habitat/config/habitat/dataset/objectnav/hssd-hab.yaml)
- [habitat-lab/habitat/config/habitat/dataset/objectnav/procthor-hab.yaml](habitat-lab/habitat/config/habitat/dataset/objectnav/procthor-hab.yaml)
- [test/config/habitat/habitat_hssd-hab_object_nav_test.yaml](test/config/habitat/habitat_hssd-hab_object_nav_test.yaml)
- [test/config/habitat/habitat_procthor-hab_object_nav_test.yaml](test/config/habitat/habitat_procthor-hab_object_nav_test.yaml)
- [test/config/habitat_baselines/ddppo_imagenav_test.yaml](test/config/habitat_baselines/ddppo_imagenav_test.yaml)
- [test/config/habitat_baselines/ddppo_instance_imagenav_test.yaml](test/config/habitat_baselines/ddppo_instance_imagenav_test.yaml)
- [test/config/habitat_baselines/ddppo_pointnav_test.yaml](test/config/habitat_baselines/ddppo_pointnav_test.yaml)

</details>



This page details the configuration layouts used for various Reinforcement Learning (RL) experiments within `habitat-baselines`. It covers configurations for Object Navigation (ObjectNav), Instance Image Navigation (ImageNav), Rearrangement skills, and Social Rearrangement tasks. The configurations are built using Hydra and OmegaConf, allowing for modularity and easy overriding of parameters.

## Configuration Structure

The `habitat-baselines` configurations leverage Hydra's `defaults` system to compose a full configuration from smaller, specialized YAML files. This allows for a clear separation of concerns, where different aspects of an experiment (e.g., task definition, trainer parameters, policy details) are defined in their own files and then combined.

A typical `habitat-baselines` configuration file starts with a `defaults` block, specifying which base configurations to inherit from. For example, a configuration for Instance Image Navigation might include:
```yaml
# @package _global_

defaults:
  - /habitat_baselines: habitat_baselines_rl_config_base
  - /benchmark/nav/instance_imagenav: instance_imagenav_hm3d_v2
  - /habitat_baselines/rl/policy/obs_transforms@habitat_baselines.rl.policy.main_agent.obs_transforms.resize_shortest_edge: resize_shortest_edge_base
  - /habitat_baselines/rl/policy/obs_transforms@habitat_baselines.rl.policy.main_agent.obs_transforms.center_cropper: center_cropper_base
  - _self_
```
[habitat-baselines/habitat_baselines/config/instance_imagenav/ddppo_instance_imagenav.yaml:3-8]()

This `defaults` block indicates that the current configuration inherits from:
*   `habitat_baselines_rl_config_base`: A base configuration for `habitat_baselines` RL experiments.
*   `instance_imagenav_hm3d_v2`: A benchmark-specific configuration for Instance Image Navigation on the HM3D dataset.
*   `resize_shortest_edge_base` and `center_cropper_base`: Configurations for observation transformations applied to the main agent's policy.
*   `_self_`: Includes the parameters defined directly within the current file.

The configuration is then organized into top-level keys such as `habitat` and `habitat_baselines`, which correspond to the `habitat-lab` environment/task settings and `habitat-baselines` training parameters, respectively.

### Configuration Hierarchy Diagram

```mermaid
graph TD
    A[Root Config] --> B[habitat_baselines_rl_config_base]
    A --> C[Benchmark Config]
    A --> D[Observation Transform Configs]
    A --> E[Self-defined Parameters]

    subgraph "Benchmark Configs"
        C --> C1[instance_imagenav_hm3d_v2]
        C --> C2[objectnav_hm3d]
        C --> C3[objectnav_procthor-hab]
        C --> C4[objectnav_hssd-hab]
        C --> C5[rearrange_easy]
        C --> C6[rearrange]
        C --> C7[pick (skill)]
    end

    subgraph "Observation Transform Configs"
        D --> D1[resize_shortest_edge_base]
        D --> D2[center_cropper_base]
    end

    subgraph "habitat_baselines Section"
        E1[habitat_baselines]
        E1 --> E1a[trainer_name]
        E1 --> E1b[num_environments]
        E1 --> E1c[total_num_steps]
        E1 --> E1d[checkpoint_folder]
        E1 --> E1e[eval]
        E1 --> E1f[rl]
    end

    subgraph "habitat Section"
        E2[habitat]
        E2 --> E2a[environment]
        E2 --> E2b[task]
        E2 --> E2c[dataset]
        E2 --> E2d[simulator]
    end

    subgraph "RL Policy Details"
        E1f --> F1[policy]
        F1 --> F1a[main_agent]
        F1a --> F1b[name]
        F1a --> F1c[obs_transforms]
    end

    subgraph "PPO Parameters"
        E1f --> G1[ppo]
        G1 --> G1a[clip_param]
        G1 --> G1b[ppo_epoch]
        G1 --> G1c[lr]
        G1 --> G1d[num_steps]
    end

    subgraph "DDPPO Parameters"
        E1f --> H1[ddppo]
        H1 --> H1a[sync_frac]
        H1 --> H1b[distrib_backend]
        H1 --> H1c[pretrained_weights]
        H1 --> H1d[backbone]
        H1 --> H1e[rnn_type]
    end
```
**Diagram: Configuration Hierarchy**
Sources:
[habitat-baselines/habitat_baselines/config/instance_imagenav/ddppo_instance_imagenav.yaml:3-8]()
[habitat-baselines/habitat_baselines/config/objectnav/ddppo_objectnav_hm3d.yaml:3-8]()
[habitat-baselines/habitat_baselines/config/objectnav/ddppo_objectnav_procthor-hab.yaml:3-8]()
[habitat-baselines/habitat_baselines/config/objectnav/ddppo_objectnav_hssd-hab.yaml:3-8]()
[habitat-baselines/habitat_baselines/config/rearrange/rl_rearrange_easy.yaml:3-8]()
[habitat-baselines/habitat_baselines/config/rearrange/rl_rearrange.yaml:3-8]()
[habitat-baselines/habitat_baselines/config/rearrange/rl_skill.yaml:3-8]()

## Common Configuration Sections

### `habitat_baselines` Section

This section defines parameters specific to the `habitat-baselines` training and evaluation pipeline.

| Parameter                 | Description                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      ```mermaid
graph TD
    A[Habitat Baselines Config] --> B[habitat_baselines_rl_config_base]
    A --> C[Benchmark Specific Config]
    A --> D[Observation Transforms]
    A --> E[Self-Defined Parameters]

    subgraph "Benchmark Specific Configs"
        C --> C1["ObjectNav (objectnav_hm3d, objectnav_procthor-hab, objectnav_hssd-hab)"]
        C --> C2["Instance ImageNav (instance_imagenav_hm3d_v2)"]
        C --> C3["Rearrange (rearrange, rearrange_easy, pick)"]
    end

    subgraph "Observation Transforms"
        D --> D1["resize_shortest_edge_base"]
        D --> D2["center_cropper_base"]
    end

    subgraph "Self-Defined Parameters"
        E --> E1["habitat_baselines: Trainer, Env Count, Checkpoints, etc."]
        E --> E2["habitat: Environment, Task, Dataset, Simulator settings"]
        E --> E3["rl: Policy, PPO, DDPPO parameters"]
    end

    E1 --> E1a["trainer_name (ddppo, ver)"]
    E1 --> E1b["num_environments"]
    E1 --> E1c["total_num_steps"]
    E1 --> E1d["checkpoint_folder"]
    E1 --> E1e["eval: split, video_option"]

    E2 --> E2a["environment: max_episode_steps, iterator_options"]
    E2 --> E2b["task: success_reward, slack_reward"]
    E2 --> E2c["dataset: type, split, data_path, scenes_dir"]
    E2 --> E2d["simulator: scene_dataset, navmesh_include_static_objects, agents"]

    E3 --> E3a["policy: main_agent (name, obs_transforms)"]
    E3 --> E3b["ppo: clip_param, ppo_epoch, lr, num_steps, use_gae, gamma, hidden_size"]
    E3 --> E3c["ddppo: sync_frac, distrib_backend, pretrained_weights, backbone, rnn_type"]
```
**Diagram: `habitat-baselines` Configuration Flow**
Sources:
[habitat-baselines/habitat_baselines/config/instance_imagenav/ddppo_instance_imagenav.yaml]()
[habitat-baselines/habitat_baselines/config/objectnav/ddppo_objectnav_hm3d.yaml]()
[habitat-baselines/habitat_baselines/config/objectnav/ddppo_objectnav_procthor-hab.yaml]()
[habitat-baselines/habitat_baselines/config/objectnav/ddppo_objectnav_hssd-hab.yaml]()
[habitat-baselines/habitat_baselines/config/rearrange/rl_rearrange_easy.yaml]()
[habitat-baselines/habitat_baselines/config/rearrange/rl_rearrange.yaml]()
[habitat-baselines/habitat_baselines/config/rearrange/rl_skill.yaml]()
[test/config/habitat_baselines/ddppo_instance_imagenav_test.yaml]()

### `habitat` Section

This section configures the `habitat-lab` environment, task, dataset, and simulator.

| Parameter                 | Description

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/display_utils.py](examples/display_utils.py)
- [examples/franka_example.py](examples/franka_example.py)
- [examples/tutorials/nb_python/Habitat2_Quickstart.py](examples/tutorials/nb_python/Habitat2_Quickstart.py)
- [examples/tutorials/nb_python/Habitat_Lab.py](examples/tutorials/nb_python/Habitat_Lab.py)
- [examples/tutorials/nb_python/Habitat_Lab_TopdownMap_Visualization.py](examples/tutorials/nb_python/Habitat_Lab_TopdownMap_Visualization.py)
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py](examples/tutorials/nb_python/habitat2_gym_tutorial.py)
- [examples/tutorials/notebooks/Habitat2_Quickstart.ipynb](examples/tutorials/notebooks/Habitat2_Quickstart.ipynb)
- [examples/tutorials/notebooks/Habitat_Lab.ipynb](examples/tutorials/notebooks/Habitat_Lab.ipynb)
- [examples/tutorials/notebooks/Habitat_Lab_TopdownMap_Visualization.ipynb](examples/tutorials/notebooks/Habitat_Lab_TopdownMap_Visualization.ipynb)
- [examples/tutorials/notebooks/habitat2_gym_tutorial.ipynb](examples/tutorials/notebooks/habitat2_gym_tutorial.ipynb)
- [test/test_examples.py](test/test_examples.py)

</details>



This page provides a comprehensive guide to getting started with the Habitat-Lab framework through tutorials and examples. It outlines the available learning resources and demonstrates how to run simulations, set up custom environments, use the Gym API, and create new tasks. For more advanced topics like training and evaluation, see [Human-in-the-Loop (HITL) System](#6).

## Overview of Available Tutorials

Habitat-Lab offers several tutorials to help users get started with the framework. These tutorials are available in both Python script (.py) and Jupyter notebook (.ipynb) formats, allowing you to work with the format that best suits your needs.

```mermaid
flowchart LR
    subgraph "Tutorial Formats"
        PY["Python Scripts (.py)"]
        NB["Jupyter Notebooks (.ipynb)"]
    end

    subgraph "Tutorial Types"
        QUICK["Quickstart\nBasic environment setup"]
        GYM["Gym API\nStandard RL interface"]
        VIS["Visualization\nTopdown maps"]
        CUSTOM["Custom Tasks\nDefining new environments"]
    end

    subgraph "Learning Path"
        BEGINNER["🔰 Beginner\nInitial setup"]
        INTER["🔄 Intermediate\nUsing existing tasks"]
        ADV["⚙️ Advanced\nCreating custom tasks"]
    end

    PY --- NB
    QUICK --> GYM
    GYM --> VIS
    VIS --> CUSTOM
    
    QUICK -.-> BEGINNER
    GYM -.-> BEGINNER
    VIS -.-> INTER
    CUSTOM -.-> ADV
```

Sources:
- [examples/tutorials/nb_python/Habitat2_Quickstart.py:33-37]()
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py:33-36]()
- [examples/tutorials/nb_python/Habitat_Lab_TopdownMap_Visualization.py:32-36]()

## Getting Started

This section provides a high-level overview of the quickstart tutorials and basic environment interaction. For detailed instructions and runnable code, refer to the [Getting Started](#8.1) child page.

The quickstart tutorials introduce the basics of setting up and interacting with Habitat environments. They cover environment initialization, running episodes, and visualizing the results.

```mermaid
sequenceDiagram
    participant User
    participant Env as "habitat.Env"
    participant Config as "habitat.get_config()"
    participant Episode as "Environment Episode"
    participant Rendering as "Visualization Tools"
    
    User->>Config: Load configuration file
    Note over Config: "pick.yaml" or custom config
    Config->>Env: Initialize environment
    User->>Env: Reset environment
    Env->>Episode: Initialize new episode
    
    loop Until Episode Over
        User->>Env: Step(action)
        Env->>Episode: Update state
        Env-->>User: Return observations
        User->>Rendering: Visualize state
    end
    
    User->>Rendering: Save video of episode
```

### Basic Environment Setup

To create and interact with a Habitat environment, you need to:

1. Load a configuration file using `habitat.get_config()` [examples/tutorials/nb_python/Habitat_Lab.py:105-114]().
2. Create an environment instance using `habitat.Env()` [examples/tutorials/nb_python/Habitat_Lab.py:120]().
3. Reset the environment to start a new episode using `env.reset()` [examples/tutorials/nb_python/Habitat_Lab.py:124]().
4. Step through the environment using `env.step()` until the episode is over [examples/tutorials/nb_python/Habitat_Lab.py:150-154]().

Here's a simple example of an interaction loop:

```python
# Create and initialize environment
with habitat.Env(config=habitat.get_config("path/to/config.yaml")) as env:
    observations = env.reset()
    
    while not env.episode_over:
        # Take random actions
        observations = env.step(env.action_space.sample())
        info = env.get_metrics()
```

You can visualize the environment state and save videos of episodes using the provided visualization tools, such as `observations_to_image()` and `overlay_frame()` [examples/tutorials/nb_python/Habitat2_Quickstart.py:141-142]():

```python
# Visualize and save video
render_obs = observations_to_image(observations, info)
video_writer.append_data(render_obs)
```

For a complete quickstart guide, see [Getting Started](#8.1).

Sources:
- [examples/tutorials/nb_python/Habitat2_Quickstart.py:132-164]()
- [examples/tutorials/notebooks/Habitat2_Quickstart.ipynb:134-167]()
- [examples/tutorials/nb_python/Habitat_Lab.py:105-156]()

## Using the Gym API

Habitat provides a standard OpenAI Gym interface, allowing you to use Habitat environments with reinforcement learning algorithms designed for the Gym API. For more details, refer to the [Getting Started](#8.1) child page.

```mermaid
flowchart TD
    subgraph "Gym Environment Setup"
        IMPORT["Import Gym and Habitat Gym"]
        MAKE["gym.make('HabitatTaskName-v0')"]
        RESET["env.reset()"]
        STEP["env.step(action)"]
        RENDER["env.render()"]
        CLOSE["env.close()"]
    end
    
    subgraph "Available Environment Types"
        BASIC["Basic Environments\n- HabitatPick-v0\n- HabitatPlace-v0\n- HabitatNavToObj-v0\n..."]
        RENDER_ENV["Render Environments\n- HabitatRenderPick-v0\n- HabitatRenderPlace-v0\n..."]
    end
    
    IMPORT --> MAKE
    MAKE --> RESET
    RESET --> STEP
    STEP -->|Loop until done| STEP
    STEP --> RENDER
    RENDER --> CLOSE
    
    BASIC -.-> MAKE
    RENDER_ENV -.-> MAKE
```

### Creating a Gym Environment

To use Habitat with the Gym API, you only need to import `gym` and `habitat.gym` [examples/tutorials/nb_python/habitat2_gym_tutorial.py:60-63]() and then create the environment using `gym.make()` [examples/tutorials/nb_python/habitat2_gym_tutorial.py:70]():

```python
import gym
import habitat.gym

# Create environment (with rendering capability)
env = gym.make("HabitatRenderPick-v0")

# Standard Gym loop
obs = env.reset()
done = False
while not done:
    action = env.action_space.sample()  # Replace with your agent's policy
    obs, reward, done, info = env.step(action)
    
    # Render if using a render environment
    frame = env.render("rgb_array")
    
env.close()
```

### Available Gym Environments

Habitat provides various pre-registered Gym environments for different tasks. These environments are automatically registered from the RL training configurations located under `habitat-lab/habitat/config/benchmark/rearrange` [examples/tutorials/nb_python/habitat2_gym_tutorial.py:105]().

| Environment Type | Description | Examples |
|-----------------|-------------|----------|
| Basic Skills | Individual manipulation skills | `HabitatPick-v0`, `HabitatPlace-v0`, `HabitatOpenCab-v0` |
| Rendering Skills | Skills with additional rendering | `HabitatRenderPick-v0`, `HabitatRenderPlace-v0` |
| Composite Tasks | Multi-step, complex tasks | `HabitatTidyHouse-v0`, `HabitatSetTable-v0` |

Each environment can be customized using the `override_options` parameter in `gym.make()` [examples/tutorials/nb_python/habitat2_gym_tutorial.py:129-134]():

```python
env = gym.make(
    "HabitatPick-v0",
    override_options=[
        "habitat.task.actions.arm_action.grip_controller=SuctionGraspAction",
    ],
)
```

For a detailed tutorial on the Gym API, see [Getting Started](#8.1).

Sources:
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py:72-98]()
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py:100-119]()
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py:121-136]()
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py:60-63]()
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py:70]()
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py:105]()
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py:129-134]()

## Interactive and Rearrangement Examples

This section provides an overview of examples demonstrating interactive play and rearrangement tasks. For detailed usage and code, refer to the [Interactive and Rearrangement Examples](#8.2) child page.

Habitat-Lab includes several examples that showcase interactive control and complex rearrangement tasks. These examples are crucial for understanding how to build agents that can manipulate objects and interact with the environment in a human-like manner.

```mermaid
graph TD
    A[Interactive and Rearrangement Examples] --> B{Core Components}
    B --> C[interactive_play.py]
    B --> D[Rearrange HITL Examples]
    B --> E[Basic Viewer]
    B --> F[Sim Viewer]
    B --> G[Minimal App]

    C --> C1[Direct Agent Control]
    C --> C2[Keyboard/Mouse Input]

    D --> D1[Human-in-the-Loop (HITL) Interaction]
    D --> D2[Collaborative Tasks]

    E --> E1[Simple Scene Visualization]
    F --> F1[Advanced Simulation Debugging]
    G --> G1[Custom Application Development]
```

### `interactive_play.py`

The `interactive_play.py` example [test/test_examples.py:67-70]() demonstrates how to control an agent directly within a Habitat environment using keyboard and mouse inputs. This is useful for debugging agent behaviors, testing environment setups, and understanding the physics interactions. It often includes options to disable inverse kinematics for direct joint control.

### Rearrangement HITL Examples

These examples showcase Human-in-the-Loop (HITL) capabilities for rearrangement tasks. They allow human operators to interact with the simulated environment, guide agents, or perform tasks collaboratively. This is particularly relevant for data collection and training agents with human demonstrations.

### Viewers and Minimal Apps

Habitat provides various viewers and minimal applications:
- **Basic Viewer**: A simple tool for visualizing scenes and agent observations.
- **Sim Viewer**: A more advanced viewer for debugging the simulation state, including object properties and physics.
- **Minimal App**: A template for building custom interactive applications on top of Habitat.

For detailed examples and how to run them, see [Interactive and Rearrangement Examples](#8.2).

Sources:
- [test/test_examples.py:67-70]()

## VR and XR Examples

This section provides an overview of examples demonstrating Virtual Reality (VR) and Extended Reality (XR) capabilities within Habitat. For detailed usage and code, refer to the [VR and XR Examples](#8.3) child page.

Habitat-Lab supports VR and XR interactions, enabling immersive experiences and human-in-the-loop data collection in simulated environments. These examples highlight how to integrate VR hardware and handle XR inputs for tasks like object manipulation.

```mermaid
graph TD
    A[VR and XR Examples] --> B{Core Components}
    B --> C[pick_throw_vr app]
    B --> D[xr_reader experimental app]
    B --> E[XR Input Handling]

    C --> C1[VR-controlled Object Manipulation]
    C --> C2[Pick and Throw Actions]

    D --> D1[Experimental XR Data Reading]
    D --> D2[Device Tracking]

    E --> E1[Controller Input Processing]
    E --> E2[Headset Tracking]
    E --> E3[Custom XR Interactions]
```

### `pick_throw_vr` App

The `pick_throw_vr` application demonstrates fundamental VR interactions within Habitat. It allows users to pick up and throw objects in the simulated environment using VR controllers. This example is crucial for understanding how to implement physics-based object manipulation with VR input.

### `xr_reader` Experimental App

The `xr_reader` is an experimental application designed to read and process data from XR devices. It serves as a foundation for integrating various XR hardware and capturing real-time tracking and input data for research and development.

### XR Input Handling

Habitat provides mechanisms for handling XR inputs, including:
- **Controller Input**: Processing button presses, joystick movements, and trigger pulls from VR controllers.
- **Headset Tracking**: Utilizing head position and orientation data for viewpoint control and immersive navigation.
- **Custom Interactions**: Building bespoke XR interactions tailored to specific task requirements.

For detailed examples and how to set up VR/XR environments, see [VR and XR Examples](#8.3).

## Resources and Help

If you encounter issues or have questions while working with Habitat tutorials and examples, several resources are available to help you:

1. **Documentation**: Comprehensive documentation is available at https://aihabitat.org/docs/habitat-lab/
2. **Tutorials**: Additional tutorials are available at https://aihabitat.org/tutorial/2020/
3. **GitHub Issues**: For bug reports or feature requests, use the GitHub issue templates

When reporting issues, make sure to:
- Specify the Habitat-Lab and Habitat-Sim versions you are using
- Provide steps to reproduce the issue
- Include error messages and stack traces

Sources:
- [.github/ISSUE_TEMPLATE/questions-help-support.md:16-19]()
- [.github/ISSUE_TEMPLATE/bug-report.md:7-41]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [docs/pages/habitat-lab-demo.rst](docs/pages/habitat-lab-demo.rst)
- [docs/pages/habitat-lab-tdmap-viz.rst](docs/pages/habitat-lab-tdmap-viz.rst)
- [docs/pages/habitat2.rst](docs/pages/habitat2.rst)
- [docs/pages/index.rst](docs/pages/index.rst)
- [docs/pages/quickstart.rst](docs/pages/quickstart.rst)
- [examples/tutorials/nb_python/Habitat2_Quickstart.py](examples/tutorials/nb_python/Habitat2_Quickstart.py)
- [examples/tutorials/nb_python/Habitat_Lab.py](examples/tutorials/nb_python/Habitat_Lab.py)
- [examples/tutorials/nb_python/Habitat_Lab_TopdownMap_Visualization.py](examples/tutorials/nb_python/Habitat_Lab_TopdownMap_Visualization.py)
- [examples/tutorials/nb_python/habitat2_gym_tutorial.py](examples/tutorials/nb_python/habitat2_gym_tutorial.py)
- [examples/tutorials/notebooks/Habitat2_Quickstart.ipynb](examples/tutorials/notebooks/Habitat2_Quickstart.ipynb)
- [examples/tutorials/notebooks/Habitat_Lab.ipynb](examples/tutorials/notebooks/Habitat_Lab.ipynb)
- [examples/tutorials/notebooks/Habitat_Lab_TopdownMap_Visualization.ipynb](examples/tutorials/notebooks/Habitat_Lab_TopdownMap_Visualization.ipynb)
- [examples/tutorials/notebooks/habitat2_gym_tutorial.ipynb](examples/tutorials/notebooks/habitat2_gym_tutorial.ipynb)

</details>



This page provides a quick introduction to Habitat-Lab, helping you set up and run your first embodied AI environments. For more advanced topics, see [Training and Evaluation](#7) or [Core Environment System](#2).

## What is Habitat-Lab?

Habitat-Lab is a modular high-level library for end-to-end development in embodied AI. It allows you to create simulated 3D environments where AI agents can learn to perform tasks such as navigation, object manipulation, and interaction with other agents or humans.

```mermaid
graph TD
    subgraph "Key Components"
        HL["Habitat-Lab"] --> HS["Habitat-Sim"]
        HL --> ENV["Environment Interface"]
        HL --> TASKS["Tasks"]

        ENV --> OBS["Observations"]
        ENV --> ACT["Actions"]
        ENV --> METRICS["Metrics"]

        TASKS --> NAV["Navigation"]
        TASKS --> REARR["Rearrangement"]
        TASKS --> CUSTOM["Custom Tasks"]
    end

    subgraph "User Workflow"
        INSTALL["Installation"] --> CONFIG["Configuration"]
        CONFIG --> DATASET["Download Datasets"]
        DATASET --> ENV_CREATE["Create Environment"]
        ENV_CREATE --> AGENT["Create Agent"]
        AGENT --> TRAIN["Train/Evaluate"]
    end
```
Sources: [docs/pages/quickstart.rst:10-29]()

## Installation

Follow these steps to install Habitat-Lab:

1.  **Prepare a conda environment**:

    ```bash
    conda create -n habitat python=3.9 cmake=3.14.0
    conda activate habitat
    ```

2.  **Install habitat-sim with bullet physics**:

    ```bash
    conda install habitat-sim withbullet -c conda-forge -c aihabitat
    ```

3.  **Install habitat-lab**:

    ```bash
    git clone --branch stable https://github.com/facebookresearch/habitat-lab.git
    cd habitat-lab
    pip install -e habitat-lab  # install habitat_lab
    ```

4.  **Optional: Install habitat-baselines** (for reinforcement learning):

    ```bash
    pip install -e habitat-baselines  # install habitat_baselines
    ```
Sources: [docs/pages/habitat2.rst:11-13]()

## Testing Your Installation

After installation, download test assets and run a simple example:

1.  **Download test 3D scenes**:

    ```bash
    python -m habitat_sim.utils.datasets_download --uids habitat_test_scenes --data-path data/
    ```
    Sources: [examples/tutorials/nb_python/Habitat_Lab_TopdownMap_Visualization.py:74-74]()

2.  **Download point-goal navigation episodes**:

    ```bash
    python -m habitat_sim.utils.datasets_download --uids habitat_test_pointnav_dataset --data-path data/
    ```
    Sources: [examples/tutorials/nb_python/Habitat_Lab_TopdownMap_Visualization.py:79-79]()

3.  **Run the example pick task script**:

    ```bash
    python examples/example.py
    ```

The example script creates a simple rearrangement environment and runs a random agent in it:

```mermaid
sequenceDiagram
    participant User
    participant Gym
    participant Environment
    participant Agent

    User->>Gym: gym.make("HabitatRenderPick-v0")
    Gym->>Environment: create environment
    User->>Environment: reset()

    loop Until episode ends
        User->>Agent: action_space.sample()
        Agent->>Environment: step(action)
        Environment->>User: observations, reward, terminal, info
    end
```
Sources: [examples/tutorials/nb_python/Habitat2_Quickstart.py:159-178]()

## Using the Gym API

Habitat-Lab provides a standard Gym API for interacting with environments. This is the simplest way to get started:

```python
import gym
import habitat.gym  # This registers Habitat environments

# Create a Pick task environment with rendering
env = gym.make("HabitatRenderPick-v0")

# Reset the environment
observations = env.reset()

# Step through environment with random actions
terminal = False
while not terminal:
    action = env.action_space.sample()  # Take random action
    observations, reward, terminal, info = env.step(action)
```
Sources: [examples/tutorials/nb_python/habitat2_gym_tutorial.py:60-70]()

The Gym API provides numerous pre-registered environments:

| Environment ID | Description |
|----------------|-------------|
| `HabitatPick-v0` | Pick up an object |
| `HabitatPlace-v0` | Place an object |
| `HabitatNavToObj-v0` | Navigate to an object |
| `HabitatOpenCab-v0` | Open a cabinet |
| `HabitatCloseCab-v0` | Close a cabinet |
| `HabitatOpenFridge-v0` | Open a refrigerator |
| `HabitatCloseFridge-v0` | Close a refrigerator |
| `HabitatRenderX-v0` | Any of the above with rendering |

You can add `Render` to any environment ID to include a high-resolution third-person camera.
Sources: [examples/tutorials/nb_python/habitat2_gym_tutorial.py:91-99]()

## Environment Structure

Understanding the basic environment structure helps when building custom solutions:

```mermaid
classDiagram
    class habitat.Env {
        +config: DictConfig
        +dataset: Dataset
        +reset() Observations
        +step(action) Observations
        +close()
    }

    class VectorEnv {
        +num_envs: int
        +reset() List[Observations]
        +async_reset()
        +step(actions) Tuple[Observations, Rewards, Dones, Infos]
        +close()
    }

    class SensorSuite {
        +sensors: Dict[str, Sensor]
        +get_observations() Dict[str, Any]
    }

    class Task {
        +measurements: Measurements
        +sensor_suite: SensorSuite
        +reset(episode)
        +step(action)
    }

    habitat.Env --> Task
    habitat.Env --> SensorSuite
    VectorEnv --> habitat.Env
    Task --> SensorSuite
```
The `habitat.Env` class [habitat/core/env.py:26]() is the core abstraction for the universe of agent, task, and simulator. It orchestrates the interaction between the agent, the task, and the underlying simulator.

The environment provides:
-   **Observations**: What the agent perceives (RGB, depth, position, etc.)
-   **Action Space**: What actions the agent can take
-   **Rewards**: Feedback for reinforcement learning
-   **Info**: Additional metrics about the current state
Sources: [examples/tutorials/nb_python/Habitat_Lab.py:218-246]()

## Interactive Testing

For a more interactive experience, you can control a Fetch robot in a ReplicaCAD environment:

```bash
python examples/interactive_play.py --never-end
```

Controls:
-   **I/J/K/L**: Move robot base forward/left/backward/right
-   **W/A/S/D**: Move arm end-effector forward/left/backward/right
-   **E/Q**: Move arm up/down
Sources: [docs/pages/habitat2.rst:17-22]()

## Common Environment Types

There are several environment types you can use, depending on your tasks:

### Navigation Environments

Navigation tasks involve moving an agent from a starting position to a goal position. The `pointnav_habitat_test.yaml` configuration [habitat-lab/habitat/config/benchmark/nav/pointnav/pointnav_habitat_test.yaml]() is used to set up a PointNav task.

```python
import habitat
import os

# Assuming dir_path is set to the habitat-lab root
dir_path = os.getcwd() # Or your actual habitat-lab root path

config = habitat.get_config(
    config_path=os.path.join(
        dir_path,
        "habitat-lab/habitat/config/benchmark/nav/pointnav/pointnav_habitat_test.yaml",
    ),
    overrides=[
        "habitat.environment.max_episode_steps=10",
        "habitat.environment.iterator_options.shuffle=False",
    ],
)

env = habitat.Env(config=config)
observations = env.reset()

while not env.episode_over:
    # Example: take a random action or a specific navigation action
    action = env.action_space.sample() # Replace with actual navigation action
    observations = env.step(action)

env.close()
```
Sources: [examples/tutorials/nb_python/Habitat_Lab.py:105-120]()

### Rearrangement Environments

Rearrangement tasks involve manipulating objects. The `pick.yaml` configuration [habitat-lab/habitat/config/benchmark/rearrange/skills/pick.yaml]() sets up a pick task.

```python
import habitat
import os
import imageio
from habitat.utils.visualizations.utils import observations_to_image, overlay_frame
from habitat.config.default import get_agent_config
from habitat.config.default_structured_configs import ThirdRGBSensorConfig
from habitat_sim.utils import viz_utils as vut

# Assuming dir_path and output_path are set
repo = git.Repo(".", search_parent_directories=True)
dir_path = repo.working_tree_dir
output_path = os.path.join(dir_path, "examples/tutorials/habitat_lab_visualization/")
os.makedirs(output_path, exist_ok=True)

def insert_render_options(config):
    with habitat.config.read_write(config):
        config.habitat.simulator.concur_render = False
        agent_config = get_agent_config(sim_config=config.habitat.simulator)
        agent_config.sim_sensors.update(
            {"third_rgb_sensor": ThirdRGBSensorConfig(height=512, width=512)}
        )
    return config

with habitat.Env(
    config=insert_render_options(
        habitat.get_config(
            os.path.join(
                dir_path,
                "habitat-lab/habitat/config/benchmark/rearrange/skills/pick.yaml",
            ),
        )
    )
) as env:
    observations = env.reset()

    video_file_path = os.path.join(output_path, "example_interact.mp4")
    video_writer = imageio.get_writer(video_file_path, fps=30)

    while not env.episode_over:
        observations = env.step(env.action_space.sample())
        info = env.get_metrics()

        render_obs = observations_to_image(observations, info)
        render_obs = overlay_frame(render_obs, info)
        video_writer.append_data(render_obs)

    video_writer.close()
    if vut.is_notebook():
        vut.display_video(video_file_path)
```
Sources: [examples/tutorials/nb_python/Habitat2_Quickstart.py:76-153]()

## Customizing Configurations

You can customize environment configurations using `override_options` or directly with the config system:

```python
import gym
import habitat
import os

# Using override_options with gym.make
env = gym.make(
    "HabitatPick-v0",
    override_options=[
        "habitat.task.actions.arm_action.grip_controller=SuctionGraspAction",
    ],
)
print("Action space with suction grip", env.action_space)
env.close()

# Using the config system
# Assuming dir_path is set to the habitat-lab root
dir_path = os.getcwd() # Or your actual habitat-lab root path

config = habitat.get_config(
    config_path=os.path.join(
        dir_path,
        "habitat-lab/habitat/config/benchmark/rearrange/skills/pick.yaml",
    ),
    overrides=["habitat.environment.max_episode_steps=20"]
)
# For gym environments, you would typically use gym.make with overrides
# or register a custom environment with this config.
# If you want to use the Habitat API directly:
# env = habitat.Env(config=config)
# print(env.config)
# env.close()
```
Sources: [examples/tutorials/nb_python/habitat2_gym_tutorial.py:129-136]()

## Debugging Tips

When troubleshooting environment issues:

1.  **Enable verbose mode**: Set the environment variable `HABITAT_ENV_DEBUG=1` to use the more verbose `ThreadedVectorEnv` instead of `VectorEnv`.
2.  **Inspect observations**: Print the available observation keys with `print(observations.keys())`.
3.  **Check configuration**: Verify your configuration with `print(config)`.
4.  **Reset environment variable** when done debugging: `unset HABITAT_ENV_DEBUG`

## Next Steps

After getting comfortable with the basics, consider:

1.  Exploring the [Habitat Env](#2.1) in depth
2.  Learning about [Sensors and Observations](#2.3)
3.  Working with [Tasks](#4) and [Custom Task Creation](#4.5)
4.  Setting up [Training and Evaluation](#7) systems

The [Examples](https://github.com/facebookresearch/habitat-lab/tree/main/examples)() directory contains many sample applications to help you get started with specific use cases.
Sources: [docs/pages/quickstart.rst:133-134]()

---

# Page: Interactive and Rearrangement Examples

# Interactive and Rearrangement Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hitl/basic_viewer/README.md](examples/hitl/basic_viewer/README.md)
- [examples/hitl/basic_viewer/config/basic_viewer.yaml](examples/hitl/basic_viewer/config/basic_viewer.yaml)
- [examples/hitl/minimal/README.md](examples/hitl/minimal/README.md)
- [examples/hitl/pick_throw_vr/README.md](examples/hitl/pick_throw_vr/README.md)
- [examples/hitl/pick_throw_vr/config/pick_throw_vr.yaml](examples/hitl/pick_throw_vr/config/pick_throw_vr.yaml)
- [examples/hitl/rearrange/README.md](examples/hitl/rearrange/README.md)
- [examples/hitl/rearrange/config/hitl_rearrange.yaml](examples/hitl/rearrange/config/hitl_rearrange.yaml)
- [examples/hitl/rearrange_v2/README.md](examples/hitl/rearrange_v2/README.md)
- [examples/hitl/rearrange_v2/app_data/demo.json.gz](examples/hitl/rearrange_v2/app_data/demo.json.gz)
- [examples/interactive_play.py](examples/interactive_play.py)
- [habitat-hitl/habitat_hitl/_internal/config_helper.py](habitat-hitl/habitat_hitl/_internal/config_helper.py)
- [habitat-hitl/habitat_hitl/_internal/image_framebuffer_drawer.py](habitat-hitl/habitat_hitl/_internal/image_framebuffer_drawer.py)
- [habitat-hitl/habitat_hitl/environment/avatar_switcher.py](habitat-hitl/habitat_hitl/environment/avatar_switcher.py)
- [habitat-lab/habitat/articulated_agents/articulated_agent_base.py](habitat-lab/habitat/articulated_agents/articulated_agent_base.py)
- [habitat-lab/habitat/articulated_agents/humanoids/kinematic_humanoid.py](habitat-lab/habitat/articulated_agents/humanoids/kinematic_humanoid.py)
- [habitat-lab/habitat/articulated_agents/manipulator.py](habitat-lab/habitat/articulated_agents/manipulator.py)
- [habitat-lab/habitat/tasks/rearrange/articulated_agent_manager.py](habitat-lab/habitat/tasks/rearrange/articulated_agent_manager.py)

</details>



This document provides a technical overview of various interactive and rearrangement examples available in Habitat-Lab. These examples demonstrate how to set up and run object rearrangement tasks with both human-controlled and AI-controlled agents in the Habitat environment, as well as basic interactive viewers.

## Overview

Interactive and rearrangement examples in Habitat-Lab allow users to experiment with human-in-the-loop (HITL) scenarios, where agents can pick up, place, and manipulate objects in virtual environments. These examples support both single-agent and multi-agent configurations with various agent types (humanoids and robots). Additionally, basic viewers are provided for inspecting environments and simulations.

```mermaid
graph TD
    subgraph "Interactive and Rearrangement Examples"
        A[interactive_play.py] --> B{Control Articulated Agent}
        C[rearrange HITL examples] --> D{Multi-Agent Rearrangement}
        E[basic_viewer.py] --> F{Inspect Environments}
        G[sim_viewer.py] --> H{Visualize Simulations}
        I[minimal.py] --> J{Minimal HITL App}
    end

    subgraph "Agent Control"
        B -- "Velocity Control" --> B1[Keyboard Input]
        B -- "IK Control" --> B2[Keyboard Input]
        D -- "Human-in-the-Loop" --> D1[User Interaction]
        D -- "Policy-Controlled" --> D2[AI Policy]
    end

    subgraph "Viewing"
        F -- "Free Camera" --> F1[Environment Inspection]
        H -- "Debug Visualizations" --> H1[Simulation Details]
        J -- "Fixed Overhead Camera" --> J1[Basic Environment View]
    end

    A -- "Controls: 1-7, Q-U, W,S,A,D,E,Q,I,J,K,L,PERIOD,Z,X" --> B
    C -- "Examples: pick_throw_vr, rearrange, rearrange_v2" --> D
    E -- "Config: basic_viewer.yaml" --> F
    G -- "Habitat-Sim Viewer" --> H
    I -- "Config: minimal.yaml" --> J
```

Sources:
- [examples/interactive_play.py:1-45]()
- [examples/hitl/pick_throw_vr/README.md:1-8]()
- [examples/hitl/rearrange/README.md:1-7]()
- [examples/hitl/rearrange_v2/README.md:1-5]()
- [examples/hitl/basic_viewer/README.md:1-5]()
- [examples/hitl/minimal/README.md:1-3]()

## `interactive_play.py`

The `interactive_play.py` script allows manual control of an articulated agent within a Habitat environment. It supports both velocity and Inverse Kinematics (IK) control modes for the agent's arm, and base movement. This script is useful for debugging agent interactions and testing different task configurations.

To run, PyGame is required (`pip install pygame==2.0.1`).

### Usage

```bash
python examples/interactive_play.py
```

To use IK control for the arm, add `--add-ik`.
To change the task, use `--cfg benchmark/rearrange/close_cab.yaml` (or any task under `habitat-lab/habitat/config/task/rearrange/`).
To change the grip type, use `task.actions.arm_action.grip_controller "SuctionGraspAction"`.
To record a video, use `--save-obs`.
To record and playback trajectories, use `--save-actions` and `--load-actions`.

### Controls

The script provides a comprehensive set of keyboard controls:

| Key(s) | Action (Velocity Control) | Action (IK Control) | General Action |
|---|---|---|---|
| `1-7` | Increase arm motor target | | |
| `Q-U` | Decrease arm motor target | | |
| `W,S,A,D` | | Move end-effector side to side | Translate camera (free mode) |
| `E,Q` | | Move end-effector up and down | Translate camera (free mode) |
| `I,J,K,L` | | | Move articulated agent base |
| `PERIOD` | | | Print agent base world coordinates |
| `Z` | | | Toggle free camera mode |
| `I,J,K,L,U,O` | | | Rotate camera (free mode) |
| `B` | | | Reset camera position (free mode) |
| `X` | | | Change controlled articulated agent |
| `ESCAPE` | | | Exit |
| `M` | | | End episode |
| `N` | | | Toggle navmesh visualization |

### Implementation Details

The core logic resides in the `get_input_vel_ctlr` function, which processes PyGame keyboard events and translates them into agent actions.

```python
def get_input_vel_ctlr(...):
    # ...
    keys = pygame.key.get_pressed()
    # ...
    if keys[pygame.K_ESCAPE]:
        return None, None, False
    elif keys[pygame.K_m]:
        end_ep = True
    # ...
    if not_block_input:
        # Base control
        if keys[pygame.K_j]:
            base_action = [0, 1]
        # ...
        if arm_action_space.shape[0] == 7:
            # Velocity control
            if keys[pygame.K_q]:
                arm_action[0] = 1.0
            # ...
```
[examples/interactive_play.py:93-205]()

The script supports controlling multiple articulated agents by switching with the `X` key. The `agent_to_control` variable determines which agent's actions are processed [examples/interactive_play.py:99]().

For humanoid agents, the `HumanoidRearrangeController` is used [examples/interactive_play.py:59](). The `KinematicHumanoid` class [habitat-lab/habitat/articulated_agents/humanoids/kinematic_humanoid.py:22-63]() defines the parameters and cameras for humanoid agents. The `ArticulatedAgentManager` [habitat-lab/habitat/tasks/rearrange/articulated_agent_manager.py:71-123]() handles the creation and management of all articulated agents in the simulation.

#### Diagram: `interactive_play.py` Control Flow

```mermaid
graph TD
    User[User Input (Keyboard)] --> Pygame[Pygame Event Loop]
    Pygame --> GetInputVelCtlr[get_input_vel_ctlr()]
    GetInputVelCtlr --> ProcessKeys[Process Keyboard Presses]
    ProcessKeys -- "Base Movement Keys (I,J,K,L)" --> BaseAction[Determine Base Action]
    ProcessKeys -- "Arm Control Keys (1-7, Q-U)" --> ArmAction[Determine Arm Action]
    ProcessKeys -- "Special Keys (Z, X, PERIOD, M, N)" --> SpecialActions[Handle Special Actions]

    BaseAction --> EnvStep[env.step()]
    ArmAction --> EnvStep
    SpecialActions -- "Camera Toggle/Reset" --> CameraControl[Update Camera]
    SpecialActions -- "Agent Switch" --> AgentControl[Update Controlled Agent]
    SpecialActions -- "Print Base Pos" --> PrintOutput[Print to Console]
    SpecialActions -- "End Episode" --> EpisodeManagement[Manage Episode State]
    SpecialActions -- "Toggle Navmesh" --> SimVisualization[Toggle Sim Navmesh Vis]

    EnvStep --> HabitatEnv[Habitat Environment]
    HabitatEnv --> Sim[Habitat-Sim]
    Sim --> ArticulatedAgent[Articulated Agent (e.g., Fetch, Spot, Humanoid)]
    ArticulatedAgent -- "Arm Controller" --> ArmController[ArmEEAction or IK Controller]
    ArticulatedAgent -- "Base Controller" --> BaseController[BaseVelocityAction or HumanoidJointAction]

    ArmController --> Sim
    BaseController --> Sim
    CameraControl --> Sim
    AgentControl --> GetInputVelCtlr
    SimVisualization --> Sim

    style GetInputVelCtlr fill:#f9f,stroke:#333,stroke-width:2px
    style EnvStep fill:#f9f,stroke:#333,stroke-width:2px
```

Sources:
- [examples/interactive_play.py:89-205]()
- [examples/interactive_play.py:59]()
- [habitat-lab/habitat/articulated_agents/humanoids/kinematic_humanoid.py:22-63]()
- [habitat-lab/habitat/tasks/rearrange/articulated_agent_manager.py:71-123]()
- [habitat-lab/habitat/articulated_agents/articulated_agent_base.py:18-60]()
- [habitat-lab/habitat/articulated_agents/manipulator.py:19-77]()

## Rearrangement HITL Examples

Habitat-Lab provides several Human-in-the-Loop (HITL) applications focused on rearrangement tasks. These applications allow human users to interact with the environment and collaborate with AI agents.

### `pick_throw_vr`

The `pick_throw_vr` application is an example HITL app that allows a user to interact with a scene, controlling a human avatar with mouse/keyboard or a VR headset. A policy-driven Spot robot also interacts with the scene.

#### Usage

```bash
python examples/hitl/pick_throw_vr/pick_throw_vr.py
```

To enable VR client connection:
```bash
python examples/hitl/pick_throw_vr/pick_throw_vr.py habitat_hitl.networking.enable=True
```

An experimental headless server is also available:
```bash
python examples/hitl/pick_throw_vr/pick_throw_vr.py +experiment=headless_server
```

#### Configuration

The application's configuration is defined in `examples/hitl/pick_throw_vr/config/pick_throw_vr.yaml`. Key settings include:
- `habitat.environment.max_episode_steps`: Set to 0 for continuous interaction.
- `habitat_hitl.window.title`: "Pick_throw_vr".
- `habitat_hitl.gui_controlled_agents`: Specifies agent 1 as GUI-controlled with defined linear and angular speeds.
- `habitat_hitl.networking.client_sync`: Disables server camera control and skinning for first-person VR experience.

```yaml
# @package _global_

defaults:
  - social_rearrange: pop_play
  - hitl_defaults
  - _self_

habitat:
  environment:
    max_episode_steps: 0
  task:
    measurements:
      rearrange_cooperate_reward:
        end_on_collide: False
      pddl_success:
        must_call_stop: False

habitat_hitl:
  window:
    title: "Pick_throw_vr"
    width: 1300
    height: 1000
  gui_controlled_agents:
    - agent_index: 1
      lin_speed: 10.0
      ang_speed: 15
  networking:
    client_sync:
      server_camera: False
      skinning: False

pick_throw_vr:
```
[examples/hitl/pick_throw_vr/config/pick_throw_vr.yaml:1-35]()

#### VR Integration

The `pick_throw_vr` app can act as a server for a Unity-based VR client. This allows a VR user to control the human avatar. This requires specific installation steps for both the server (Habitat-Sim with Bullet, datasets) and the client (Unity app deployed to a VR headset). Dataset processing is necessary to convert Habitat's 3D models for Unity compatibility.

Sources:
- [examples/hitl/pick_throw_vr/README.md:1-75]()
- [examples/hitl/pick_throw_vr/config/pick_throw_vr.yaml:1-35]()

### `rearrange`

The `rearrange` HITL application focuses on collaborative rearrangement tasks between a user-controlled human and a policy-controlled robot in HSSD scenes. It saves session data (e.g., `json.gz` files) for later analysis. This app is similar to the tool used in the Habitat 3.0 paper for evaluating policies against human collaborators.

#### Usage

```bash
python examples/hitl/rearrange/rearrange.py
```

#### Configuration

The configuration for this app is in `examples/hitl/rearrange/config/hitl_rearrange.yaml`.

Sources:
- [examples/hitl/rearrange/README.md:1-19]()

### `rearrange_v2`

The `rearrange_v2` application is an experimental HITL app for evaluating rearrangement experiments using `partnr-planner`. It supports single-user, multi-user, and user-agent settings. This is a work-in-progress.

Sources:
- [examples/hitl/rearrange_v2/README.md:1-5]()

## Basic Viewers

Habitat-Lab also provides simpler viewer applications for inspecting environments and simulations.

### `basic_viewer`

The `basic_viewer` HITL application allows users to inspect Habitat environments, episodes, and agent policy evaluation in real-time using a user-controlled free camera.

#### Usage

```bash
python examples/hitl/basic_viewer/basic_viewer.py habitat_hitl.episodes_filter='0 2 4 10:15 1000:4000:500'
```

#### Configuration

The configuration for `basic_viewer` is in `examples/hitl/basic_viewer/config/basic_viewer.yaml`. It's configured to inspect the `pop_play` Habitat baseline on the `hssd_spot_human` multi-agent benchmark. Key settings include:
- `habitat.environment.iterator_options.shuffle: False` for manual inspection.
- `habitat_baselines.eval.should_load_ckpt: False`.
- `habitat_baselines.rl.agent.num_pool_agents_per_type: [1,1]`.
- `habitat_hitl.window.title: "Basic_viewer"`.
- `habitat_hitl.debug_third_person_viewport`: Configures a small debug viewport.
- `habitat_hitl.debug_images: ["agent_1_head_depth"]`: Specifies which debug images to display.

```yaml
# @package _global_

defaults:
  - social_rearrange: pop_play
  - hitl_defaults
  - _self_

habitat:
  environment:
    iterator_options:
      # for manual inspection of episodes by a user, it makes sense to disable shuffle
      shuffle: False

habitat_baselines:
  eval:
    should_load_ckpt: False
  rl:
    agent:
      num_pool_agents_per_type: [1,1]

habitat_hitl:
  window:
    title: "Basic_viewer"
  debug_third_person_viewport:
    width: 256
  debug_images: ["agent_1_head_depth"]
```
[examples/hitl/basic_viewer/config/basic_viewer.yaml:1-27]()

Sources:
- [examples/hitl/basic_viewer/README.md:1-18]()
- [examples/hitl/basic_viewer/config/basic_viewer.yaml:1-27]()

### `minimal`

The `minimal` HITL application is a basic example that loads and steps a Habitat environment with a fixed overhead camera. It serves as a starting point for understanding the HITL framework.

#### Usage

```bash
python examples/hitl/minimal/minimal.py
```

Sources:
- [examples/hitl/minimal/README.md:1-11]()

## Core Components

### AppStateRearrangeV2

`AppStateRearrangeV2` serves as the central control class for rearrangement HITL applications. It manages:
- Agent and user state tracking
- Environment updates
- Task progression
- Episode completion

This class bridges between the Habitat simulation environment and the user interface, coordinating the interaction between users, agents, and the virtual world.

```mermaid
classDiagram
    class AppStateRearrangeV2 {
        +__init__(app_service, app_data, session)
        +get_next_state()
        +on_enter()
        +on_exit()
        +on_environment_reset(episode_recorder_dict)
        +sim_update(dt, post_sim_update_dict)
        -_is_episode_finished()
        -_is_episode_successful()
    }

    class UserData {
        +user_index: int
        +agent_data: AgentData
        +ui: UI
        +camera_helper: CameraHelper
        +update(dt)
        +draw_pip_viewport(pip_agent_data)
    }

    class AgentData {
        +agent_index: int
        +agent_controller: Controller
        +render_cameras: List[Camera]
        +task_instruction: str
        +episode_completion_status: EpisodeCompletionStatus
        +update_camera_transform(global_cam_transform)
    }

    AppStateRearrangeV2 --> UserData : manages
    AppStateRearrangeV2 --> AgentData : tracks
```

Sources:
- [examples/hitl/rearrange_v2/rearrange_v2.py:573-968]()

### User Interface System

The UI system provides an interface for users to interact with the environment:

```mermaid
graph TD
    subgraph "UI System"
        UI["UI<br>Main UI class"]
        UIOverlay["UIOverlay<br>Screen overlay elements"]
        Selection["Selection<br>Object selection via raycast"]
    end

    subgraph "Object Operations"
        Pick["pick_object()<br>Grab an object"]
        Place["place_object()<br>Release an object"]
        Interact["interact_with_object()<br>Open/close links"]
        StateChange["ObjectStateManipulator<br>Change object states"]
    end

    subgraph "Input Sources"
        MouseInput["Mouse interaction"]
        KeyboardInput["Keyboard controls"]
    end

    UI --> Pick
    UI --> Place
    UI --> Interact
    UI --> StateChange
    UI --> UIOverlay
    UI --> Selection

    MouseInput --> Selection
    KeyboardInput --> UI

    Selection -- "Hover" --> UIOverlay
    Selection -- "Click" --> Pick
    Selection -- "Place" --> Place
```

The UI handles object selection, manipulation, and user feedback:
- Object selection via raycasting
- Object picking and placing
- Opening and closing articulated objects
- Modifying object states (e.g., powering on/off)
- Displaying task instructions and contextual help

Sources:
- [examples/hitl/rearrange_v2/ui.py:79-839]()
- [habitat-hitl/habitat_hitl/core/selection.py:18-125]()

### Multi-Agent Communication

For multi-agent scenarios, the `ClientMessageManager` handles communication between agents:

```mermaid
graph TD
    subgraph "Server Components"
        AppStateRearrangeV2["AppStateRearrangeV2"]
        ClientMessageManager["ClientMessageManager<br>Message routing"]
    end

    subgraph "Agent 1 View"
        AgentData1["AgentData for Agent 1"]
        Camera1["Agent 1 Camera"]
        MainViewport1["Main Viewport"]
    end

    subgraph "Agent 2 View"
        AgentData2["AgentData for Agent 2"]
        Camera2["Agent 2 Camera"]
        MainViewport2["Main Viewport"]
        PIPViewport["Picture-in-Picture<br>Shows Agent 1's view"]
    end

    AppStateRearrangeV2 --> ClientMessageManager
    ClientMessageManager -- "update_camera_transform()" --> MainViewport1
    ClientMessageManager -- "update_camera_transform()" --> MainViewport2
    ClientMessageManager -- "update_camera_transform()" --> PIPViewport

    AgentData1 -- "cam_transform" --> ClientMessageManager
    AgentData2 -- "cam_transform" --> ClientMessageManager
```

Key features:
- Each agent can see the other agent's perspective through picture-in-picture (PIP) viewports
- Communication is managed through the `ClientMessageManager`
- Camera transforms are synchronized between agents

Sources:
- [examples/hitl/rearrange_v2/rearrange_v2.py:360-396]()
- [habitat-hitl/habitat_hitl/core/client_message_manager.py:48-456]()

## Interaction Workflow

This flowchart illustrates the typical user interaction workflow in rearrangement examples:

```mermaid
flowchart TD
    Start["Start Episode"] --> Initialize["Initialize Environment"]
    Initialize --> MainLoop["Main Simulation Loop"]

    subgraph "Main Simulation Loop"
        UpdateUI["Update UI"] --> ProcessInput["Process User Input"]
        ProcessInput --> SelectObject{"Object Selected?"}
        SelectObject -- "Yes" --> ActionType{"Action Type?"}
        SelectObject -- "No" --> UpdateUI

        ActionType -- "Double-Click" --> PickOrInteract{"Pick or Interact?"}
        ActionType -- "Right-Click/Space" --> PlaceObject["Place Object"]

        PickOrInteract -- "Pick" --> PickObject["Pick Up Object"]
        PickOrInteract -- "Interact" --> InteractObject["Open/Close Object"]

        PickObject --> UpdateWorldState["Update World State"]
        PlaceObject --> UpdateWorldState
        InteractObject --> UpdateWorldState

        UpdateWorldState --> CheckCompletion{"Task Complete?"}
        CheckCompletion -- "No" --> UpdateUI
        CheckCompletion -- "Yes" --> EndEpisode["End Episode"]
    end

    MainLoop --> EndEpisode
    EndEpisode --> Feedback["Show Task Feedback"]
```

Sources:
- [examples/hitl/rearrange_v2/rearrange_v2.py:816-897]()
- [examples/hitl/rearrange_v2/ui.py:248-319]()

## Agent Controllers

The rearrangement examples support two types of agent controllers:

1.  **GuiHumanoidController** - Controls humanoid agents with walking, looking, and interaction capabilities. This is used in `interactive_play.py` for humanoid control [examples/interactive_play.py:59]().
2.  **GuiRobotController** - Controls robot agents (like Spot) with driving and arm manipulation capabilities.

```mermaid
graph TD
    subgraph "Controller System"
        ControllerHelper["ControllerHelper<br>Agent controller management"]
        ControllerABC["Controller Abstract Base Class"]
        GuiController["GuiController<br>User-controlled agents"]
    end

    subgraph "Agent Types"
        GuiHumanoidController["GuiHumanoidController<br>Humanoid agent control"]
        GuiRobotController["GuiRobotController<br>Robot agent control"]
    end

    ControllerHelper --> ControllerABC
    ControllerABC --> GuiController
    GuiController --> GuiHumanoidController
    GuiController --> GuiRobotController
```

The controller system provides:
- Common interface for different agent types
- Translation of user input to agent actions
- Agent-specific motion and interaction characteristics

Sources:
- [habitat-hitl/habitat_hitl/environment/controllers/controller_helper.py:31-224]()
- [examples/interactive_play.py:59]()

## Object State Manipulation

Objects in rearrangement examples can have various state properties that can be changed:

| State | Description | Possible Actions |
|-------|-------------|-----------------|
| is_powered_on | Whether an object is powered on | Power on/off |
| is_filled | Whether a container has contents | Fill/pour |
| is_clean | Whether an object is clean | Clean |

The `ObjectStateManipulator` class provides an interface to modify object states:

```mermaid
graph TD
    subgraph "Object State System"
        ObjectStateManipulator["ObjectStateManipulator<br>Manages object states"]
        BooleanAction["BooleanAction<br>Boolean state change"]
        OracleObjectStateSkill["OracleObjectStateInPlaceSkill<br>Base skill class"]
    end

    subgraph "State Change Skills"
        PowerOnSkill["OraclePowerOnInPlaceSkill"]
        PowerOffSkill["OraclePowerOffInPlaceSkill"]
        FillSkill["OracleFillInPlaceSkill"]
        PourSkill["OraclePourInPlaceSkill"]
        CleanSkill["OracleCleanInPlaceSkill"]
    end

    ObjectStateManipulator --> BooleanAction
    ObjectStateManipulator --> OracleObjectStateSkill
    OracleObjectStateSkill --> PowerOnSkill
    OracleObjectStateSkill --> PowerOffSkill
    OracleObjectStateSkill --> FillSkill
    OracleObjectStateSkill --> PourSkill
    OracleObjectStateSkill --> CleanSkill
```

Sources:
- [examples/hitl/rearrange_v2/object_state_manipulator.py:1-202]()

## Conclusion

The interactive and rearrangement examples showcase the capabilities of Habitat-Lab for interactive object manipulation tasks and environment inspection. They provide a framework for experimenting with different agent types, object interactions, and multi-agent collaboration in rearrangement scenarios, as well as basic tools for visualizing simulations.

---

# Page: VR and XR Examples

# VR and XR Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hitl/basic_viewer/basic_viewer.py](examples/hitl/basic_viewer/basic_viewer.py)
- [examples/hitl/experimental/xr_reader/README.md](examples/hitl/experimental/xr_reader/README.md)
- [examples/hitl/experimental/xr_reader/config/xr_reader.yaml](examples/hitl/experimental/xr_reader/config/xr_reader.yaml)
- [examples/hitl/experimental/xr_reader/xr_reader.py](examples/hitl/experimental/xr_reader/xr_reader.py)
- [examples/hitl/minimal/minimal.py](examples/hitl/minimal/minimal.py)
- [examples/hitl/pick_throw_vr/config/experiment/headless_server.yaml](examples/hitl/pick_throw_vr/config/experiment/headless_server.yaml)
- [examples/hitl/pick_throw_vr/pick_throw_vr.py](examples/hitl/pick_throw_vr/pick_throw_vr.py)
- [examples/hitl/rearrange/rearrange.py](examples/hitl/rearrange/rearrange.py)
- [habitat-hitl/habitat_hitl/app_states/app_state_tutorial.py](habitat-hitl/habitat_hitl/app_states/app_state_tutorial.py)
- [habitat-hitl/habitat_hitl/core/gui_drawer.py](habitat-hitl/habitat_hitl/core/gui_drawer.py)
- [habitat-hitl/habitat_hitl/core/text_drawer.py](habitat-hitl/habitat_hitl/core/text_drawer.py)
- [habitat-hitl/habitat_hitl/environment/camera_helper.py](habitat-hitl/habitat_hitl/environment/camera_helper.py)
- [habitat-hitl/habitat_hitl/environment/controllers/gui_controller.py](habitat-hitl/habitat_hitl/environment/controllers/gui_controller.py)
- [habitat-hitl/habitat_hitl/environment/gui_navigation_helper.py](habitat-hitl/habitat_hitl/environment/gui_navigation_helper.py)
- [habitat-hitl/habitat_hitl/environment/gui_pick_helper.py](habitat-hitl/habitat_hitl/environment/gui_pick_helper.py)
- [habitat-hitl/requirements.txt](habitat-hitl/requirements.txt)

</details>



This page documents the virtual reality (VR) and extended reality (XR) integration capabilities in Habitat, allowing users to interact with simulated environments using VR headsets and controllers. The framework provides a client-server architecture that bridges VR/XR input devices with Habitat simulations, enabling embodied AI research with human-in-the-loop VR/XR interactions.

For information about general Human-in-the-Loop (HITL) systems not specific to VR/XR, see [Human-in-the-Loop (HITL) System]().

## System Architecture

The VR/XR integration in Habitat follows a client-server model where VR/XR input is captured by a client application (typically running on the VR/XR headset or a connected PC), transmitted over a network connection, and processed by the Habitat server which runs the simulation.

```mermaid
graph TB
    subgraph "VR/XR Client"
        VRHeadset["VR/XR Headset"]
        VRControllers["VR/XR Controllers"]
        ClientApp["Unity Client App"]
    end

    subgraph "Habitat Server"
        NetworkManager["NetworkManager"]
        RemoteClientState["RemoteClientState"]
        XRInput["XRInput System"]
        HabitatSim["Habitat Simulation"]
        GuiControllers["GUI Controllers"]
    end

    VRHeadset --> ClientApp
    VRControllers --> ClientApp
    ClientApp --> |"Network Messages"| NetworkManager
    NetworkManager --> RemoteClientState
    RemoteClientState --> XRInput
    XRInput --> |"Processed Input"| GuiControllers
    GuiControllers --> HabitatSim

    classDef component font-weight:bold;
    class RemoteClientState,XRInput,GuiControllers component;
```

Sources:
- [habitat-hitl/habitat_hitl/core/remote_client_state.py:34-596]()
- [habitat-hitl/habitat_hitl/core/xr_input.py:74-117]()
- [habitat-hitl/habitat_hitl/_internal/gui_application.py:32-203]()

## Core VR/XR Input Components

The VR/XR input system consists of several key components that process and translate VR/XR controller inputs into actions in the Habitat environment.

```mermaid
classDiagram
    class RemoteClientState {
        +get_xr_input(user_index) XRInput
        +get_head_pose(user_index) Tuple[mn.Vector3, mn.Quaternion]
        +get_hand_pose(user_index, hand_idx) Tuple[mn.Vector3, mn.Quaternion]
        +update()
        +on_frame_end()
    }
    
    class XRInput {
        +controllers: List[XRController]
        +left_controller: XRController
        +right_controller: XRController
        +origin_position: list[float]
        +origin_rotation: list[float] 
        +reset(reset_continuous_input)
    }
    
    class XRController {
        +get_button(button) bool
        +get_button_down(button) bool
        +get_button_up(button) bool
        +get_button_touched(button) bool
        +get_thumbstick() mn.Vector2
        +get_index_trigger() float
        +get_hand_trigger() float
        +get_is_controller_in_hand() bool
        +reset()
    }
    
    class GuiHumanoidController {
        +set_act_hints(...)
        +act(...)
        +update_pick_pose()
    }
    
    RemoteClientState --> XRInput : creates and maintains
    XRInput --> "2" XRController : contains
    RemoteClientState --> GuiHumanoidController : provides input to
```

Sources:
- [habitat-hitl/habitat_hitl/core/remote_client_state.py:97-108]()
- [habitat-hitl/habitat_hitl/core/xr_input.py:74-117]()
- [habitat-hitl/habitat_hitl/core/xr_input.py:18-73]()
- [habitat-hitl/habitat_hitl/environment/controllers/gui_controller.py:146-369]()

## VR/XR Button Mapping

VR/XR controllers provide various inputs that are mapped to actions in the Habitat environment. The `XRButton` enumeration defines these buttons, which are then used to control interactions.

| Button Type | Enum Value | Description |
|-------------|------------|-------------|
| START | 0x01 | Start/menu button |
| ONE | 0x02 | Button 1 (typically A/X on Oculus) |
| TWO | 0x03 | Button 2 (typically B/Y on Oculus) |
| PRIMARY_HAND_TRIGGER | 0x04 | Side/grip trigger |
| PRIMARY_INDEX_TRIGGER | 0x05 | Front/index finger trigger |
| PRIMARY_THUMBSTICK | 0x06 | Thumbstick button (pressed) |

Controllers also provide continuous inputs:
- Thumbstick axis (2D vector)
- Hand trigger value (0.0-1.0)
- Index trigger value (0.0-1.0)

Sources:
- [habitat-hitl/habitat_hitl/core/key_mapping.py:104-116]()
- [habitat-hitl/habitat_hitl/core/xr_input.py:18-73]()

## VR/XR Input Processing Flow

The following diagram illustrates how VR/XR input flows through the system, from the client to the server and ultimately affecting the simulation.

```mermaid
sequenceDiagram
    participant VRC as VR/XR Client
    participant NET as NetworkManager
    participant RCS as RemoteClientState
    participant XRI as XRInput
    participant APP as AppState
    participant CTRL as GuiHumanoidController
    participant SIM as Simulation

    VRC->>NET: Send client state updates
    NET->>RCS: Queue client states
    RCS->>RCS: update()
    RCS->>RCS: _update_xr_input_state()
    RCS->>XRI: Update controllers state
    
    APP->>RCS: get_xr_input()
    APP->>RCS: get_head_pose()
    APP->>RCS: get_hand_pose()
    
    APP->>CTRL: set_act_hints()
    CTRL->>SIM: act()
```

Sources:
- [habitat-hitl/habitat_hitl/core/remote_client_state.py:527-570]()
- [habitat-hitl/habitat_hitl/core/remote_client_state.py:370-439]()
- [examples/hitl/pick_throw_vr/pick_throw_vr.py:284-343]()

## Example VR Application: `pick_throw_vr`

The `pick_throw_vr` example demonstrates how to create a VR-enabled application in Habitat. This application allows users to control a humanoid agent, pick up objects, and throw them, all using VR controllers. The `AppStatePickThrowVr` class [examples/hitl/pick_throw_vr/pick_throw_vr.py:44-44]() manages the application logic.

```mermaid
graph TD
    subgraph "AppStatePickThrowVr"
        INIT["__init__(app_service)"]
        RESET["on_environment_reset(episode_recorder_dict)"]
        UPDATE["sim_update(dt, post_sim_update_dict)"]
        GRASP_REMOTE["_try_grasp_remote()"]
        THROW_REMOTE["_update_held_and_try_throw_remote()"]
        VIZ_OBJECTS["_viz_objects()"]
    end
    
    subgraph "VR Input Handling"
        GET_HAND_POSE["RemoteClientState.get_hand_pose()"]
        GET_XR_INPUT["RemoteClientState.get_xr_input()"]
        GET_BUTTON["XRController.get_button()"]
    end
    
    subgraph "Agent Control"
        GUI_NAV_HELPER["GuiNavigationHelper"]
        GUI_THROW_HELPER["GuiThrowHelper"]
        GUI_AGENT_CTRL["GuiHumanoidController.set_act_hints()"]
    end
    
    INIT --> RESET
    RESET --> UPDATE
    UPDATE --> GRASP_REMOTE
    UPDATE --> THROW_REMOTE
    UPDATE --> VIZ_OBJECTS
    UPDATE --> GUI_NAV_HELPER
    
    GRASP_REMOTE --> GET_HAND_POSE
    GRASP_REMOTE --> GET_XR_INPUT
    GRASP_REMOTE --> GET_BUTTON
    GRASP_REMOTE --> GUI_AGENT_CTRL
    
    THROW_REMOTE --> GET_HAND_POSE
    THROW_REMOTE --> GUI_THROW_HELPER
    THROW_REMOTE --> GUI_AGENT_CTRL
    
    GUI_NAV_HELPER --> GUI_AGENT_CTRL
```

The `AppStatePickThrowVr` class initializes `GuiNavigationHelper` [examples/hitl/pick_throw_vr/pick_throw_vr.py:83-86]() and `GuiThrowHelper` [examples/hitl/pick_throw_vr/pick_throw_vr.py:88-90]() to assist with agent movement and object throwing, respectively.

During `on_environment_reset()` [examples/hitl/pick_throw_vr/pick_throw_vr.py:124-148](), the application signals a scene change and updates the navmesh triangles to the client.

In `sim_update()` [examples/hitl/pick_throw_vr/pick_throw_vr.py:345-707](), the application continuously checks for VR input to:
- Grasp objects using `_try_grasp_remote()` [examples/hitl/pick_throw_vr/pick_throw_vr.py:159-214](). This function checks for hand positions and button presses to determine if an object should be grasped.
- Throw objects using `_update_held_and_try_throw_remote()` [examples/hitl/pick_throw_vr/pick_throw_vr.py:234-290](). This function handles releasing a grasped object and applying a throwing velocity.
- Visualize graspable objects and grasp previews using `_viz_objects()` [examples/hitl/pick_throw_vr/pick_throw_vr.py:292-343]().

Sources:
- [examples/hitl/pick_throw_vr/pick_throw_vr.py:44-707]()
- [examples/hitl/pick_throw_vr/pick_throw_vr.py:159-214]()
- [examples/hitl/pick_throw_vr/pick_throw_vr.py:234-290]()
- [examples/hitl/pick_throw_vr/pick_throw_vr.py:292-343]()
- [examples/hitl/pick_throw_vr/pick_throw_vr.py:83-86]()
- [examples/hitl/pick_throw_vr/pick_throw_vr.py:88-90]()
- [examples/hitl/pick_throw_vr/pick_throw_vr.py:124-148]()
- [examples/hitl/pick_throw_vr/pick_throw_vr.py:345-707]()

## Hand Tracking and Object Interaction

A key feature of VR/XR integration is hand tracking and object interaction. The system maps VR/XR controller positions to virtual hands in the simulation and enables picking up and manipulating objects.

```mermaid
graph TD
    subgraph "VR/XR Controller Tracking"
        ControllerPos["Controller Positions (RemoteClientState.get_hand_pose)"]
        HandTracking["Hand Pose Tracking"]
        ButtonInput["Button Input Detection (XRController.get_button)"]
    end

    subgraph "Object Interaction"
        ObjectDetection["Nearby Object Detection (GuiPickHelper)"]
        GraspObject["Object Grasping (GuiHumanoidController.set_act_hints)"]
        ThrowObject["Object Throwing (GuiThrowHelper)"]
    end

    subgraph "Physics Simulation"
        HandPos["Update Hand Positions"]
        ObjectAttach["Attach Object to Hand (MotionType.KINEMATIC)"]
        ApplyVelocity["Apply Velocity on Release"]
    end

    ControllerPos --> HandTracking
    ButtonInput --> GraspObject
    ButtonInput --> ThrowObject
    
    HandTracking --> HandPos
    HandTracking --> ObjectDetection
    
    ObjectDetection --> GraspObject
    GraspObject --> ObjectAttach
    
    ThrowObject --> ApplyVelocity
```

Key implementation details:
- Hand positions are tracked using `RemoteClientState.get_hand_pose()` [examples/hitl/pick_throw_vr/pick_throw_vr.py:167-170]().
- Objects are detected based on proximity to hands (using distance thresholds) by `GuiPickHelper` [habitat-hitl/habitat_hitl/environment/gui_pick_helper.py:71-77]().
- Grasping changes object motion type to `MotionType.KINEMATIC` [habitat_sim/physics.py:31-31]() and attaches it to the hand via `GuiHumanoidController.set_act_hints()` [habitat-hitl/habitat_hitl/environment/controllers/gui_controller.py:171-179]().
- Throwing calculates velocity based on hand movement history and applies it to the object using `GuiThrowHelper` [habitat-hitl/habitat_hitl/environment/gui_throw_helper.py:10-10]().

Sources:
- [examples/hitl/pick_throw_vr/pick_throw_vr.py:159-184]()
- [examples/hitl/pick_throw_vr/pick_throw_vr.py:234-282]()
- [habitat-hitl/habitat_hitl/core/remote_client_state.py:193-225]()
- [habitat-hitl/habitat_hitl/environment/gui_pick_helper.py:71-77]()
- [habitat-hitl/habitat_hitl/environment/controllers/gui_controller.py:171-179]()
- [habitat-hitl/habitat_hitl/environment/gui_throw_helper.py:10-10]()
- [habitat_sim/physics.py:31-31]()

## Experimental XR Application: `xr_reader`

The `xr_reader` example [examples/hitl/experimental/xr_reader/xr_reader.py:20-20]() is an experimental application designed to display raw XR input data from a connected client. This app is useful for debugging XR device connectivity and understanding the data format received from XR controllers and headsets.

The `AppStateXRReader` class [examples/hitl/experimental/xr_reader/xr_reader.py:20-20]() retrieves XR input using `self._app_service.remote_client_state.get_xr_input()` [examples/hitl/experimental/xr_reader/xr_reader.py:27-27]() and then formats and displays this information on the screen using `TextDrawer.add_text()` [habitat-hitl/habitat_hitl/core/text_drawer.py:79-91]().

The configuration for `xr_reader` [examples/hitl/experimental/xr_reader/config/xr_reader.yaml:1-23]() explicitly disables policies and stepping (`disable_policies_and_stepping: True`) and configures networking for a single client, with the client controlling its own camera (`server_camera: False`).

```mermaid
graph TD
    subgraph "AppStateXRReader"
        INIT_XR["__init__(app_service)"]
        SIM_UPDATE_XR["sim_update(dt, post_sim_update_dict)"]
    end

    subgraph "XR Data Retrieval"
        GET_XR_INPUT["RemoteClientState.get_xr_input()"]
        GET_HEAD_POSE["RemoteClientState.get_head_pose()"]
        GET_HAND_POSE["RemoteClientState.get_hand_pose()"]
    end

    subgraph "Display"
        TEXT_DRAWER["TextDrawer.add_text()"]
    end

    INIT_XR --> SIM_UPDATE_XR
    SIM_UPDATE_XR --> GET_XR_INPUT
    SIM_UPDATE_XR --> GET_HEAD_POSE
    SIM_UPDATE_XR --> GET_HAND_POSE
    GET_XR_INPUT --> TEXT_DRAWER
    GET_HEAD_POSE --> TEXT_DRAWER
    GET_HAND_POSE --> TEXT_DRAWER
```

Sources:
- [examples/hitl/experimental/xr_reader/xr_reader.py:20-20]()
- [examples/hitl/experimental/xr_reader/xr_reader.py:27-27]()
- [habitat-hitl/habitat_hitl/core/text_drawer.py:79-91]()
- [examples/hitl/experimental/xr_reader/config/xr_reader.yaml:1-23]()

## Setting Up a VR/XR Application

To create a VR/XR-enabled Habitat application, you need to:

1. Configure networking in your Hydra config
2. Create a client application (typically Unity-based)
3. Implement VR/XR input handling in your AppState class

### Required Configuration

The following Hydra configuration settings are needed for VR/XR integration. For `pick_throw_vr`, the configuration is found in `examples/hitl/pick_throw_vr/config/experiment/headless_server.yaml` [examples/hitl/pick_throw_vr/config/experiment/headless_server.yaml:1-1]().

```yaml
habitat_hitl:
  networking:
    enable: true
    host: "0.0.0.0"  # Listen on all interfaces
    port: 7777       # Port for VR client connection
```

### AppState Implementation

Your AppState needs to:
- Check for VR/XR client connections
- Process VR/XR input from `RemoteClientState`
- Map VR/XR inputs to agent actions
- Provide visual feedback for VR/XR interactions

Key functions to implement:
- Handling remote client connection/disconnection
- Processing positional data from headset and controllers (e.g., `RemoteClientState.get_head_pose()` [examples/hitl/experimental/xr_reader/xr_reader.py:99-100]() and `RemoteClientState.get_hand_pose()` [examples/hitl/experimental/xr_reader/xr_reader.py:66-67]())
- Mapping button presses to simulation actions (e.g., `XRController.get_button_down()` [habitat-hitl/habitat_hitl/core/xr_input.py:34-34]())
- Providing visual feedback for VR/XR interactions (e.g., `GuiDrawer.draw_circle()` [habitat-hitl/habitat_hitl/core/gui_drawer.py:152-161]())

Sources:
- [habitat-hitl/README.md:59-61]()
- [examples/hitl/pick_throw_vr/pick_throw_vr.py:44-707]()
- [examples/hitl/pick_throw_vr/config/experiment/headless_server.yaml:1-1]()
- [examples/hitl/experimental/xr_reader/xr_reader.py:99-100]()
- [examples/hitl/experimental/xr_reader/xr_reader.py:66-67]()
- [habitat-hitl/habitat_hitl/core/xr_input.py:34-34]()
- [habitat-hitl/habitat_hitl/core/gui_drawer.py:152-161]()

## Debugging and Visualization

The framework provides visualization tools to debug VR/XR input:

1. VR/XR controller poses are visualized as rays in the simulation
2. Head position and orientation are displayed
3. Interactive elements are highlighted for VR/XR users

These visualizations are handled by the `_debug_visualize_client()` method in `RemoteClientState` [habitat-hitl/habitat_hitl/core/remote_client_state.py:440-514]() and are useful for understanding how VR/XR input maps to the simulation.

```
RemoteClientState._debug_visualize_client()
├── Draw head frustum
│   └── Shows where the user is looking
├── Draw controller rays
│   └── Shows hand positions and orientations
└── Apply colors to distinguish users
```

Sources:
- [habitat-hitl/habitat_hitl/core/remote_client_state.py:440-514]()
- [habitat-hitl/habitat_hitl/core/gui_drawer.py:152-193]()

## Limitations and Considerations

When developing VR/XR applications in Habitat, consider:

1.  **Performance**: VR/XR applications require high framerates (ideally 90+ FPS)
2.  **Network Latency**: Client-server architecture introduces latency
3.  **Input Mapping**: VR/XR controllers have different inputs than keyboard/mouse
4.  **Simulation Constraints**: Physical interactions may be limited by the simulation capabilities

## Example Usage

To run the `pick_throw_vr` example:

1.  Start the server:
    ```bash
    python examples/hitl/pick_throw_vr/pick_throw_vr.py
    ```

2.  Connect with a VR client (see detailed instructions in the example's README)

3.  Use VR controllers to:
    -   Move around by using the thumbstick
    -   Grasp objects by pressing buttons near them
    -   Throw objects by releasing the button while moving your hand

Sources:
- [examples/hitl/pick_throw_vr/pick_throw_vr.py:710-722]()
- [habitat-hitl/README.md:59-61]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [habitat-baselines/habitat_baselines/config/rearrange/rl_hierarchical.yaml](habitat-baselines/habitat_baselines/config/rearrange/rl_hierarchical.yaml)
- [habitat-baselines/habitat_baselines/rl/hrl/hrl_rollout_storage.py](habitat-baselines/habitat_baselines/rl/hrl/hrl_rollout_storage.py)
- [habitat-baselines/habitat_baselines/rl/hrl/skills/oracle_nav.py](habitat-baselines/habitat_baselines/rl/hrl/skills/oracle_nav.py)
- [habitat-lab/habitat/tasks/rearrange/actions/pddl_actions.py](habitat-lab/habitat/tasks/rearrange/actions/pddl_actions.py)

</details>



This page outlines the development workflow, tooling, testing procedures, and documentation generation for the Habitat codebase. It serves as a high-level guide for contributors, with detailed information provided in linked child pages.

## Development Workflow

The development workflow for Habitat-Lab emphasizes clear communication, code quality, and thorough testing. Contributions are typically made via Pull Requests (PRs) to the `main` branch.

### Pull Request Types

Contributions are categorized into different types to streamline the review process [CONTRIBUTING.md:19-33]():
- **Docs change**: Updates or additions to documentation.
- **Refactoring**: Code changes to improve functionality or performance without altering external behavior.
- **Dependency Upgrade**: Updates to project dependencies.
- **Bug Fix**: Non-breaking changes that resolve an issue.
- **Development Pull Requests**: New features for the `habitat-lab` task and environment codebase. These should be small, well-tested, and extensively documented.
- **Experiments Pull Requests**: New features for the `habitat-baselines` training codebase. These can be larger but must include smoke/integration tests and be isolated. Contributors are expected to maintain this code.

### General PR Guidelines

When submitting a PR, ensure the following [CONTRIBUTING.md:7-17]():
1. Fork the repository and create your branch from `main`.
2. Add tests for any new or changed code.
3. Update documentation if APIs have changed.
4. Ensure the test suite passes.
5. Make sure your code adheres to linting standards.
6. Complete the Contributor License Agreement (CLA) [CONTRIBUTING.md:36-40]().
7. Smaller, self-contained PRs are preferred for easier review.

### Pull Request Template

A template is provided to guide PR submissions, ensuring all necessary information is included, such as motivation, testing details, type of changes, and a checklist [.github/PULL_REQUEST_TEMPLATE.md:1-29]().

Sources: [CONTRIBUTING.md:7-33](), [.github/PULL_REQUEST_TEMPLATE.md:1-29]()

## Code Quality and Continuous Integration

Maintaining high code quality is crucial for the Habitat project. This is enforced through various tools and CI workflows.

### Pre-commit Hooks

Pre-commit hooks are used to automatically check and format code before commits, ensuring consistency and adherence to style guidelines [CONTRIBUTING.md:62-62](). These hooks typically include `black` for code formatting and `mypy` for type checking.

### Linting and Formatting

- **PEP8**: The project follows PEP8 style guidelines [CONTRIBUTING.md:59-59]().
- **Black**: `black` is used for automatic code formatting and style enforcement [CONTRIBUTING.md:60-60]().
- **Mypy**: `mypy` is used for static type checking to guard API consistency [CONTRIBUTING.md:52-53]().

### GitHub Actions

GitHub Actions are configured to run automated checks on every pull request, including linting, type checking, and running tests. This ensures that changes integrate smoothly and do not introduce regressions.

For detailed information on pre-commit hooks, `mypy`/`flake8`/`black` configuration, Dockerfile, GitHub Actions workflows, and issue templates, see [Code Quality and CI](#9.1).

Sources: [CONTRIBUTING.md:52-62]()

## Testing

Robust testing is a cornerstone of the Habitat development process. The project uses `pytest` as its testing framework [CONTRIBUTING.md:47-47]().

### Test Suite Structure

The `pytest` suite is organized to cover different aspects of the codebase, including unit tests, integration tests, and smoke tests. Testing data needs to be downloaded separately to run the tests [CONTRIBUTING.md:47-48]().

### Running Tests

To run the test suite, execute the following command from the root directory [CONTRIBUTING.md:49-50]():
```bash
python -m pytest
```

For a detailed breakdown of the `pytest` suite layout, test configurations, and what each major test module covers, see [Testing](#9.2).

Sources: [CONTRIBUTING.md:47-50]()

## Documentation

Comprehensive documentation is vital for users and contributors alike. The Habitat project maintains extensive documentation.

### Documentation Style and Build System

The documentation style is based on Magnum/Corrade and uses a similar build system [CONTRIBUTING.md:64-65](). Documentation is required for all Pull Requests [CONTRIBUTING.md:66-66]().

### Documentation Structure

The `docs/` directory contains the source files for the documentation. This includes reStructuredText (`.rst`) files, configuration for Sphinx, and other assets.

For a detailed explanation of the `docs/` structure, `conf.py` configuration, build scripts, and the process for publishing the public documentation site, see [Documentation Build](#9.3).

Sources: [CONTRIBUTING.md:64-66]()

## Code of Conduct

All participants in the Habitat project are expected to adhere to the Code of Conduct [CODE_OF_CONDUCT.md:1-5](). This ensures a welcoming and inclusive environment for everyone.

Sources: [CODE_OF_CONDUCT.md:1-5]()

## License

By contributing to `habitat-lab`, you agree that your contributions will be licensed under the MIT License, as specified in the `LICENSE` file in the root directory [CONTRIBUTING.md:69-70]().

Sources: [CONTRIBUTING.md:69-70](), [LICENSE:1-21]()

---

# Page: Code Quality and CI

# Code Quality and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/ISSUE_TEMPLATE/questions-help-support.md](.github/ISSUE_TEMPLATE/questions-help-support.md)
- [.github/actions/install_ubuntu_deps/action.yml](.github/actions/install_ubuntu_deps/action.yml)
- [.github/actions/install_ubuntu_gpu_deps/action.yml](.github/actions/install_ubuntu_gpu_deps/action.yml)
- [.github/workflows/deploy_pypi.yml](.github/workflows/deploy_pypi.yml)
- [.github/workflows/install_and_test.yml](.github/workflows/install_and_test.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [habitat-hitl/README.md](habitat-hitl/README.md)
- [mypy.ini](mypy.ini)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)

</details>



This page details the code quality standards, continuous integration (CI) processes, and development tooling used within the Habitat-Lab codebase. It covers pre-commit hooks, static analysis configurations (mypy, flake8, black), Dockerfile for environment setup, GitHub Actions workflows for automated testing and deployment, and issue templates for structured feedback. The goal is to ensure code consistency, catch errors early, and streamline the development workflow.

## Pre-commit Hooks

The Habitat-Lab project utilizes `pre-commit` hooks to automatically check and fix code style and common issues before commits are made. This helps maintain a consistent codebase and reduces the burden on developers to manually adhere to style guidelines. The configuration for these hooks is defined in `.pre-commit-config.yaml` [`.pre-commit-config.yaml:1-109`]().

### Configuration Overview

The `.pre-commit-config.yaml` file specifies a series of repositories and their associated hooks. When `pre-commit` is run, it executes these hooks against the staged files.

```yaml
# .pre-commit-config.yaml
exclude: 'build|src/deps|src/obsolete'

default_language_version:
    python: python3

repos:
-   repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.2.0
    hooks:
    -   id: trailing-whitespace
    -   id: check-added-large-files
        args: ['--maxkb=2000']
    -   id: end-of-file-fixer
    -   id: debug-statements
    -   id: check-case-conflict
    -   id: check-docstring-first
    -   id: check-executables-have-shebangs
    -   id: check-merge-conflict
    -   id: check-toml
    -   id: check-yaml
    -   id: mixed-line-ending
        args: ['--fix=lf']
# ... other repos
```

The `exclude` field [`.pre-commit-config.yaml:1`]() prevents certain directories from being checked by the hooks. The `default_language_version` [`.pre-commit-config.yaml:3-4`]() specifies the Python version to use for Python-based hooks.

### Common Hooks

The `pre-commit-hooks` repository [`.pre-commit-config.yaml:7-22`]() provides general-purpose hooks:
*   `trailing-whitespace`: Removes superfluous whitespace at the end of lines.
*   `check-added-large-files`: Prevents committing excessively large files (over 2000KB in this configuration) [`.pre-commit-config.yaml:11-12`]().
*   `end-of-file-fixer`: Ensures a newline at the end of files.
*   `debug-statements`: Catches common debug statements like `import pdb`.
*   `check-case-conflict`: Detects files that would conflict on case-insensitive file systems.
*   `check-docstring-first`: Ensures docstrings are the first statement in modules/functions.
*   `check-executables-have-shebangs`: Verifies executable scripts have a shebang.
*   `check-merge-conflict`: Identifies unresolved merge conflict markers.
*   `check-toml`, `check-yaml`: Validates TOML and YAML file syntax.
*   `mixed-line-ending`: Standardizes line endings to `LF` [`.pre-commit-config.yaml:21-22`]().

### Language-Specific Formatters and Linters

The configuration also includes hooks for specific language formatting and linting:

*   **`language-formatters-pre-commit-hooks`**: Used for `ini` and `toml` file formatting [`.pre-commit-config.yaml:24-33`]().
*   **`pygrep-hooks`**: Includes `python-check-blanket-noqa` to prevent broad `noqa` comments [`.pre-commit-config.yaml:34-38`]().
*   **`isort`**: Sorts Python imports alphabetically and separates them into sections [`.pre-commit-config.yaml:40-46`](). It excludes `docs/` and tutorial notebooks [`.pre-commit-config.yaml:44`]().
*   **`black`**: An opinionated Python code formatter that ensures consistent code style [`.pre-commit-config.yaml:47-52`](). It also excludes tutorial notebooks [`.pre-commit-config.yaml:51`]().
*   **`autoflake`**: Removes unused imports and unused variables from Python code [`.pre-commit-config.yaml:53-59`]().
*   **`flake8`**: A Python linter that checks for style guide enforcement (PEP8), programming errors, and complexity [`.pre-commit-config.yaml:60-71`](). It uses additional plugins like `flake8-bugbear`, `flake8-builtins`, `flake8-comprehensions`, `flake8-return`, and `flake8-simplify` [`.pre-commit-config.yaml:66-70`]().
*   **`mypy`**: A static type checker for Python [`.pre-commit-config.yaml:72-87`](). It excludes `docs/` and `setup.py` [`.pre-commit-config.yaml:76`]().
*   **`nbstripout`**: Strips output from Jupyter notebooks [`.pre-commit-config.yaml:88-93`]().
*   **`jupytext`**: Manages Jupyter notebooks as plain text files, syncing them with Python scripts and applying formatting [`.pre-commit-config.yaml:94-104`]().
*   **`shellcheck`**: A static analysis tool for shell scripts [`.pre-commit-config.yaml:105-109`]().

Sources:
- `.pre-commit-config.yaml`

## Static Analysis Configuration

Beyond `pre-commit` hooks, specific configurations for `flake8`, `black`, and `mypy` are defined to fine-tune their behavior.

### Flake8 Configuration

The `flake8` configuration is located in `setup.cfg` [`.setup.cfg:4-32`]().
It specifies:
*   `select`: Which error codes to enable (e.g., `A` for `autoflake`, `B` for `bugbear`, `F` for `pyflakes`, `R` for `flake8-return`, `W` for `pep8`, `SIM` for `flake8-simplify`) [`.setup.cfg:5`]().
*   `exclude`: Directories to ignore during checks (e.g., `.git`, `__pycache__`, `build`, `data`, `dist`, `docs`, `src/deps`) [`.setup.cfg:6-13`]().
*   `max-line-length`: Sets the maximum line length to 88 characters [`.setup.cfg:14`]().
*   `ignore`: Specific error codes to ignore, along with comments explaining the rationale (e.g., `A003` for built-in name conflicts, `W503` which conflicts with Black) [`.setup.cfg:15-28`]().
*   `per-file-ignores`: Allows ignoring specific errors for certain file patterns, such as `F401` (unused import) in `__init__.py` files [`.setup.cfg:29-31`]().

Sources:
- `setup.cfg`

### Black Configuration

`black` is configured in `pyproject.toml` [`.pyproject.toml:1-22`]().
*   `exclude`: Defines a regular expression for directories and files to exclude from formatting. This includes common build artifacts, version control directories, and specifically `examples/tutorials/notebooks` and `examples/tutorials/nb_python` [`.pyproject.toml:2-20`]().
*   `line_length`: Sets the maximum line length for `black` to 79 characters [`.pyproject.toml:21`]().

Sources:
- `pyproject.toml`

### Mypy Configuration

`mypy` is configured in `mypy.ini` [`.mypy.ini:1-42`]().
Key settings include:
*   `disable_error_code = override`: Disables the `override` error code [`.mypy.ini:2`]().
*   `ignore_missing_imports = True`: Ignores missing imports for third-party libraries [`.mypy.ini:5`]().
*   `follow_imports = silent`: Silently ignores imports that cannot be resolved [`.mypy.ini:8`]().
*   `strict_optional = False`: Treats `Optional` types per PEP 484 [`.mypy.ini:11`]().
*   `warn_unused_configs`, `warn_redundant_casts`, `warn_no_return`, `warn_unreachable`: Enable various warnings for code quality [`.mypy.ini:13-17`]().
*   `check_untyped_defs = True`: Checks untyped function definitions [`.mypy.ini:21`]().
*   `files`: Specifies the directories to be checked by `mypy`: `habitat-lab/habitat`, `habitat-baselines/habitat_baselines`, and `test` [`.mypy.ini:23-25`]().
*   `python_version = 3.9`: Specifies the Python version for type checking [`.mypy.ini:26`]().
*   Specific `[mypy-*]` sections allow overriding `ignore_errors` for certain modules, ensuring stricter checks for Habitat-Lab, Habitat-Sim, and Habitat-Baselines modules [`.mypy.ini:30-42`]().

Sources:
- `mypy.ini`

## Dockerfile

The `Dockerfile` [Dockerfile:1-53]() provides a reproducible environment for building and running Habitat-Lab. It's based on `nvidia/cudagl:10.1-devel-ubuntu16.04` [Dockerfile:2]() to leverage NVIDIA GPUs and CUDA.

### Build Steps

1.  **Base Image**: Starts from `nvidia/cudagl:10.1-devel-ubuntu16.04` [Dockerfile:2]().
2.  **Basic Packages**: Installs essential build tools, `git`, `curl`, `vim`, image libraries (`libjpeg-dev`, `libpng-dev`), OpenGL/EGL development libraries (`libglfw3-dev`, `libglm-dev`, `libx11-dev`, `libegl1-mesa-dev`), `libomp-dev`, `pkg-config`, `wget`, `zip`, and `unzip` [Dockerfile:5-22]().
3.  **Conda Installation**: Downloads and installs Miniconda, then uses it to install `numpy`, `pyyaml`, `scipy`, `ipython`, `mkl`, and `mkl-include` [Dockerfile:24-31](). The `PATH` is updated to include Conda binaries [Dockerfile:32]().
4.  **CMake Installation**: Downloads and installs CMake 3.14.0, creating a symbolic link to make it globally accessible [Dockerfile:34-38]().
5.  **Conda Environment**: Creates a new Conda environment named `habitat` with Python 3.12 and CMake 3.28 [Dockerfile:41]().
6.  **Habitat-Sim Setup**: Clones the `habitat-sim` repository (stable branch) and installs it using `pip` within the `habitat` Conda environment, disabling GUI viewers during the build [Dockerfile:44-45]().
7.  **Habitat-Lab Installation**: Clones the `habitat-lab` repository (stable branch) and installs it in editable mode (`-e`) within the `habitat` Conda environment [Dockerfile:48-49]().
8.  **Log Silencing**: Sets environment variables `GLOG_minloglevel` and `MAGNUM_LOG` to `quiet` to reduce verbose logging from Habitat-Sim [Dockerfile:52-53]().

Sources:
- `Dockerfile`

## GitHub Actions Workflows

Habitat-Lab uses GitHub Actions for continuous integration, ensuring code quality and functionality.

### Workflow Overview

The main CI workflow is defined in `.github/workflows/install_and_test.yml` [`.github/workflows/install_and_test.yml:1-242`](). It triggers on pull requests, pushes to `main`, tags starting with `v`, and a daily schedule [`.github/workflows/install_and_test.yml:3-9`]().

The workflow consists of several jobs:

#### 1. `pre-commit` Job

This job runs `pre-commit` hooks to check for code style and common issues [`.github/workflows/install_and_test.yml:13-29`]().
*   **Setup**: Checks out the code and sets up Python 3.9.16 [`.github/workflows/install_and_test.yml:15-20`]().
*   **Install Dependencies**: Installs `pip`, `setuptools`, and `pre-commit`, then installs the pre-commit hooks [`.github/workflows/install_and_test.yml:21-25`]().
*   **Run Pre-commit**: Executes `pre-commit run --show-diff-on-failure --all-files`, skipping `eslint` [`.github/workflows/install_and_test.yml:26-28`]().

#### 2. `python_lint` Job

This job performs more in-depth Python linting using `black`, `isort`, and `mypy` [`.github/workflows/install_and_test.yml:31-58`]().
*   **Setup**: Checks out the code and sets up Python 3.9.16 [`.github/workflows/install_and_test.yml:33-38`]().
*   **Install Linters**: Installs `black`, `isort`, `mypy`, and other necessary type-checking dependencies, along with `habitat-lab/requirements.txt` [`.github/workflows/install_and_test.yml:39-43`]().
*   **Run Black**: Checks code formatting with `black --check` and shows differences with `black --diff` [`.github/workflows/install_and_test.yml:44-48`]().
*   **Run Isort**: Checks import sorting with `isort --check-only` and shows differences with `isort --diff` [`.github/workflows/install_and_test.yml:49-53`]().
*   **Run Mypy**: Performs static type checking using `mypy` [`.github/workflows/install_and_test.yml:54-57`]().

#### 3. `install_and_test_lab_ubuntu` Job

This comprehensive job builds, installs, and tests Habitat-Lab, Habitat-Baselines, and Habitat-HITL on an Ubuntu GPU runner [`.github/workflows/install_and_test.yml:59-242`]().
*   **Runner**: Uses a `4-core-ubuntu-gpu-t4` runner [`.github/workflows/install_and_test.yml:60`]().
*   **Dependencies**:
    *   Uses a composite action `install_ubuntu_deps` [`.github/actions/install_ubuntu_deps/action.yml`]() to install system dependencies like CMake, `git-lfs`, `build-essential`, `libjpeg-dev`, `libglm-dev`, `libegl1-mesa-dev`, `ninja-build`, `xorg-dev`, `freeglut3-dev`, `libhdf5-dev`, `libomp-dev`, and documentation build dependencies [`.github/actions/install_ubuntu_deps/action.yml:5-45`](). It also sets up Miniconda with Python 3.11 and installs PyTorch with CUDA, `ninja`, `numpy`, `pytest`, `ccache`, `hypothesis`, and other Python testing libraries [`.github/actions/install_ubuntu_deps/action.yml:47-58`]().
    *   Uses `install_ubuntu_gpu_deps` [`.github/actions/install_ubuntu_gpu_deps/action.yml`]() to install CUDA Toolkit and configure EGL for NVIDIA headless rendering [`.github/actions/install_ubuntu_gpu_deps/action.yml:6-115`]().
*   **Habitat-Sim**: Installs `habitat-sim` from nightly Conda packages and clones the repository for test data [`.github/workflows/install_and_test.yml:72-85`]().
*   **Download Test Data**: Downloads various Habitat-Sim datasets using `habitat_sim.utils.datasets_download.py` [`.github/workflows/install_and_test.yml:86-101`]().
*   **Run Sim Benchmark**: Executes a basic `habitat-sim` example to verify functionality [`.github/workflows/install_and_test.yml:102-111`]().
*   **Install Habitat Packages**: Installs `habitat-lab`, `habitat-baselines`, and `habitat-hitl` in editable mode [`.github/workflows/install_and_test.yml:112-119`]().
*   **Run Lab Tests**: Executes `pytest` for `habitat-lab` tests, generates coverage reports, and uploads them to Codecov [`.github/workflows/install_and_test.yml:120-133`]().
*   **Run HITL Tests**: Downloads HITL-specific datasets and runs `pytest` for `habitat-hitl` tests [`.github/workflows/install_and_test.yml:134-143`]().
*   **Run Baselines Tests**: Runs `pytest` for `habitat-baselines` tests, specifically `test_baseline_training.py` [`.github/workflows/install_and_test.yml:144-153`]().
*   **Run Habitat 2.0 Benchmark**: Executes the Habitat 2.0 benchmark script, plots results, and asserts performance metrics [`.github/workflows/install_and_test.yml:154-165`]().
*   **Test API Documentation Build**: Verifies that the API documentation can be built successfully [`.github/workflows/install_and_test.yml:166-170`]().

#### 4. `deploy_pypi` Job

This job is responsible for building and deploying Python packages to PyPI. It's triggered on pushes to `main` or tags matching `v*` [`.github/workflows/deploy_pypi.yml`]() (not fully shown in provided content).

### Diagram: GitHub Actions Workflow

```mermaid
graph TD
    A[On: PR, Push to main, Tag v*, Schedule] --> B{pre-commit}
    A --> C{python_lint}
    A --> D{install_and_test_lab_ubuntu}
    A --> E{deploy_pypi}

    B --> B1[Checkout Code]
    B1 --> B2[Setup Python]
    B2 --> B3[Install pre-commit]
    B3 --> B4[Run pre-commit hooks]

    C --> C1[Checkout Code]
    C1 --> C2[Setup Python]
    C2 --> C3[Install Black, Isort, Mypy]
    C3 --> C4[Run Black --check]
    C4 --> C5[Run Isort --check-only]
    C5 --> C6[Run Mypy]

    D --> D1[Checkout habitat-lab]
    D1 --> D2[Install Ubuntu Deps (install_ubuntu_deps)]
    D2 --> D3[Install GPU Deps (install_ubuntu_gpu_deps)]
    D3 --> D4[Build & Install habitat-sim]
    D4 --> D5[Download Test Data]
    D5 --> D6[Run sim benchmark]
    D6 --> D7[Install habitat-lab, -baselines, -hitl]
    D7 --> D8[Run habitat-lab tests]
    D8 --> D9[Run habitat-hitl tests]
    D9 --> D10[Run habitat-baselines tests]
    D10 --> D11[Run Habitat 2.0 Benchmark]
    D11 --> D12[Test API Doc Build]

    E --> E1[Build & Deploy to PyPI]
```
Sources:
- `.github/workflows/install_and_test.yml`
- `.github/actions/install_ubuntu_deps/action.yml`
- `.github/actions/install_ubuntu_gpu_deps/action.yml`
- `.github/workflows/deploy_pypi.yml`

## Issue Templates

Habitat-Lab provides structured issue templates to guide users and contributors when reporting bugs, requesting features, or asking for support. These templates ensure that necessary information is collected upfront, facilitating quicker resolution.

### Bug Report Template

The bug report template, `.github/ISSUE_TEMPLATE/bug-report.md` [`.github/ISSUE_TEMPLATE/bug-report.md:1-42`](), prompts users for:
*   **Habitat-Lab and Habitat-Sim versions**: Crucial for reproducing issues [`.github/ISSUE_TEMPLATE/bug-report.md:8-10`]().
*   **Bug description**: A clear and concise summary [`.github/ISSUE_TEMPLATE/bug-report.md:17-19`]().
*   **Steps to Reproduce**: Detailed steps, including exact commands if applicable [`.github/ISSUE_TEMPLATE/bug-report.md:21-31`]().
*   **Expected behavior**: What was expected to happen [`.github/ISSUE_TEMPLATE/bug-report.md:35-37`]().
*   **Additional context**: Any other relevant information, error messages, or stack traces [`.github/ISSUE_TEMPLATE/bug-report.md:39-41`]().

### Questions/Help/Support Template

The support template, `.github/ISSUE_TEMPLATE/questions-help-support.md` [`.github/ISSUE_TEMPLATE/questions-help-support.md:1-23`](), guides users seeking help:
*   **Habitat-Lab and Habitat-Sim versions**: Again, important for context [`.github/ISSUE_TEMPLATE/questions-help-support.md:8-10`]().
*   **Docs and Tutorials**: Encourages users to check existing documentation before asking [`.github/ISSUE_TEMPLATE/questions-help-support.md:17-20`]().
*   **Questions and Help**: A section for the user to elaborate on their query [`.github/ISSUE_TEMPLATE/questions-help-support.md:22-23`]().

### Feature Request Template

A feature request template, `.github/ISSUE_TEMPLATE/feature-request.md` (not fully shown in provided content), is also available to structure suggestions for new features.

Sources:
- `.github/ISSUE_TEMPLATE/bug-report.md`
- `.github/ISSUE_TEMPLATE/questions-help-support.md`
- `.github/ISSUE_TEMPLATE/feature-request.md`

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-hitl/habitat_hitl/_internal/replay_gui_app_renderer.py](habitat-hitl/habitat_hitl/_internal/replay_gui_app_renderer.py)
- [test/test_config.py](test/test_config.py)
- [test/test_ddppo_reduce.py](test/test_ddppo_reduce.py)
- [test/test_demo_notebook.py](test/test_demo_notebook.py)
- [test/test_habitat_task.py](test/test_habitat_task.py)
- [test/test_humanoid.py](test/test_humanoid.py)
- [test/test_robot_wrapper.py](test/test_robot_wrapper.py)
- [test/test_spaces.py](test/test_spaces.py)

</details>



This page details the testing infrastructure within the Habitat-Lab codebase, focusing on the `pytest` suite layout, test configurations, and the coverage of major test modules. Understanding the testing framework is crucial for developers to ensure code quality, verify new features, and prevent regressions.

## Pytest Suite Layout

The Habitat-Lab project utilizes `pytest` for its testing framework. Tests are organized into modules, typically mirroring the directory structure of the codebase they are testing. This organization helps in quickly locating relevant tests for specific functionalities.

The primary test directory is `test/`. Within this directory, individual test files (`test_*.py`) are created to cover different aspects of the Habitat-Lab functionality.

### Key Test Modules and Their Coverage

The following table outlines some of the major test modules and the functionalities they cover:

| Test Module | Description | Covered Functionality |
| :---------- | :---------- | :-------------------- |
| `test_habitat_task.py` | Tests related to Habitat environment tasks and actions. | Action space sampling, `teleport` action, episode progression. |
| `test_robot_wrapper.py` | Tests for articulated agents (robots) within the simulator. | Robot initialization, physics interactions, agent state. |
| `test_humanoid.py` | Tests for humanoid agents and their controllers. | Humanoid initialization, sequence pose control, physics. |
| `test_config.py` | Tests for the configuration system. | Overriding configuration options. |
| `test_ddppo_reduce.py` | Tests for distributed training with DDPPO. | Gradient reduction, distributed process group initialization. |
| `test_demo_notebook.py` | Tests for the example Jupyter notebooks. | Notebook execution and validation. |
| `test_spaces.py` | Tests for custom Gym spaces used in Habitat. | `ActionSpace`, `EmptySpace`, `ListSpace` functionality. |

Sources: [test/test_habitat_task.py:1-102](), [test/test_robot_wrapper.py:1-939](), [test/test_humanoid.py:1-533](), [test/test_config.py:1-21](), [test/test_ddppo_reduce.py:1-132](), [test/test_demo_notebook.py:1-29](), [test/test_spaces.py:1-54]()

## Test Configurations

Many tests in Habitat-Lab rely on specific configuration files to set up the environment, tasks, and agents. These configurations are typically located in the `test/config/habitat/` directory or within `benchmark/` directories.

For example, `test_habitat_task.py` uses `test/config/habitat/habitat_all_sensors_test.yaml` and `benchmark/nav/pointnav/pointnav_habitat_test.yaml` to configure the environment for testing various actions and task behaviors [test/test_habitat_task.py:16, 74-75]().

The `habitat.get_config()` function is used to load these YAML configuration files [test/test_habitat_task.py:24, 79](). The `habitat.config.read_write` context manager allows for programmatic modification of configuration parameters during tests [test/test_habitat_task.py:25-26]().

### Configuration Overrides

Tests often need to modify specific configuration parameters dynamically. This is achieved using the `overrides` argument in `habitat.get_config()`. For instance, `test_config.py` demonstrates overriding `habitat.environment.max_episode_steps` to verify the configuration system's flexibility [test/test_config.py:14-18]().

### Diagram: Test Configuration Flow

```mermaid
graph TD
    A[Test Script] --> B{habitat.get_config()}
    B -- config_path --> C[YAML Config File]
    B -- overrides --> D[Runtime Overrides]
    C -- e.g., "test/config/habitat/habitat_all_sensors_test.yaml" --> E[Base Configuration]
    D -- e.g., "habitat.environment.max_episode_steps=X" --> F[Modified Configuration]
    E & F --> G[Final Config Object]
    G --> H{habitat.Env(config=G)}
    H --> I[Environment Initialization]
```
Sources: [test/test_habitat_task.py:24-26](), [test/test_config.py:14-18]()

## Major Test Modules in Detail

### `test_habitat_task.py`

This module focuses on verifying the core functionality of Habitat tasks and the actions available to agents.

#### `test_task_actions()`

This test specifically checks the `teleport` action. It loads a configuration, enables the `teleport` action, and then performs a teleport operation. It asserts that the agent's position and rotation match the target `teleport_position` and `teleport_ROTATION` after the action [test/test_habitat_task.py:23-48]().

#### `test_task_actions_sampling_for_teleport()` and `test_task_actions_sampling()`

These tests verify that actions can be sampled from the environment's action space and executed without errors. `test_task_actions_sampling_for_teleport()` specifically includes the `teleport` action, while `test_task_actions_sampling()` is parameterized to run with different configuration files, ensuring broad coverage of various task setups [test/test_habitat_task.py:50-69,70-102](). The `sample_non_stop_action` utility is used to get valid actions from the action space [test/test_habitat_task.py:58, 92]().

Sources: [test/test_habitat_task.py:23-48](), [test/test_habitat_task.py:50-69](), [test/test_habitat_task.py:70-102]()

### `test_robot_wrapper.py`

This module contains tests for the various articulated robots supported in Habitat, such as Fetch, Franka, Spot, and Stretch. It uses `habitat_sim` directly to set up and simulate robot interactions.

The `make_cfg` function is a helper to create a `habitat_sim.SimulatorConfiguration` based on provided settings, including sensor specifications and physics enablement [test/test_robot_wrapper.py:63-142](). The `simulate` function advances the physics simulation for a given duration [test/test_robot_wrapper.py:145-153]().

Tests in this module would typically involve:
1.  Initializing a `habitat_sim.Simulator` with physics enabled.
2.  Loading a specific robot model (e.g., `fetch_robot.FetchRobot`).
3.  Applying actions or forces to the robot.
4.  Asserting the robot's state (position, joint states, etc.) after simulation steps.

Sources: [test/test_robot_wrapper.py:63-142](), [test/test_robot_wrapper.py:145-153]()

### `test_humanoid.py`

Similar to `test_robot_wrapper.py`, this module focuses on testing humanoid agents and their controllers. It also uses `habitat_sim` for simulation.

#### `test_humanoid_controller()`

This test initializes a simulator with physics enabled and adds a ground plane. It then loads a humanoid model (e.g., "female_2") and tests its controller functionality [test/test_humanoid.py:156-185](). The test verifies that the humanoid can be controlled and interacts correctly within the simulated environment.

Sources: [test/test_humanoid.py:156-185]()

### `test_config.py`

This module specifically tests the configuration system.

#### `test_overwrite_options()`

This test verifies that configuration options can be successfully overridden at runtime using the `overrides` argument in `habitat.get_config()` [test/test_config.py:13-21](). It iterates through different values for `max_episode_steps` and asserts that the loaded configuration reflects these overrides.

Sources: [test/test_config.py:13-21]()

### `test_ddppo_reduce.py`

This module tests the distributed data-parallel PPO (DDPPO) implementation, which is crucial for scalable reinforcement learning training.

#### `_worker_fn()`

This function is designed to be run by multiple processes in a distributed setting. It initializes a `torch.distributed` process group, creates a `DDPPO` agent, and performs a forward and backward pass. The key assertion is that gradients across different processes are very similar, indicating correct gradient reduction [test/test_ddppo_reduce.py:28-123](). It also tests the `find_unused_params` functionality of DDPPO.

#### `test_ddppo_reduce()`

This test uses `torch.multiprocessing.spawn` to launch multiple `_worker_fn` processes, simulating a distributed training setup [test/test_ddppo_reduce.py:126-132]().

Sources: [test/test_ddppo_reduce.py:28-123](), [test/test_ddppo_reduce.py:126-132]()

### `test_demo_notebook.py`

This module ensures that the provided Jupyter notebooks, which serve as tutorials and examples, remain functional.

#### `test_demo_notebook()`

This test loads a configuration for the PointNav task and checks if the necessary dataset paths exist. If they do, it uses `pytest.main(["--nbval-lax", "notebooks/habitat-lab-demo.ipynb"])` to execute the `habitat-lab-demo.ipynb` notebook and validate its output [test/test_demo_notebook.py:14-25](). This helps prevent regressions in the examples provided to users.

Sources: [test/test_demo_notebook.py:14-25]()

### `test_spaces.py`

This module tests the custom Gym spaces defined in Habitat-Lab.

#### `test_empty_space()`, `test_action_space()`, `test_list_space()`

These tests verify the `contains()` and `sample()` methods of `EmptySpace`, `ActionSpace`, and `ListSpace` respectively [test/test_spaces.py:12-16,19-45,48-54](). They ensure that these custom spaces behave as expected, correctly validating whether an observation or action belongs to the defined space.

Sources: [test/test_spaces.py:12-16](), [test/test_spaces.py:19-45](), [test/test_spaces.py:48-54]()

### Diagram: High-Level Test Execution Flow

```mermaid
graph TD
    A[Developer Runs Pytest] --> B{pytest}
    B -- Discovers --> C[test/test_habitat_task.py]
    B -- Discovers --> D[test/test_robot_wrapper.py]
    B -- Discovers --> E[test/test_humanoid.py]
    B -- Discovers --> F[test/test_config.py]
    B -- Discovers --> G[test/test_ddppo_reduce.py]
    B -- Discovers --> H[test/test_demo_notebook.py]
    B -- Discovers --> I[test/test_spaces.py]

    C --> C1[Loads Configs]
    C --> C2[Initializes habitat.Env]
    C --> C3[Executes Actions]
    C --> C4[Asserts Agent State]

    D --> D1[Loads Sim Configs]
    D --> D2[Initializes habitat_sim.Simulator]
    D --> D3[Loads Robot Models]
    D --> D4[Applies Robot Actions]
    D --> D5[Asserts Robot State]

    E --> E1[Loads Sim Configs]
    E --> E2[Initializes habitat_sim.Simulator]
    E --> E3[Loads Humanoid Models]
    E --> E4[Applies Humanoid Actions]
    E --> E5[Asserts Humanoid State]

    F --> F1[Loads Configs]
    F --> F2[Applies Overrides]
    F --> F3[Asserts Config Values]

    G --> G1[Spawns Worker Processes]
    G --> G2[Initializes DDPPO Agents]
    G --> G3[Performs Distributed Training Step]
    G --> G4[Asserts Gradient Similarity]

    H --> H1[Loads Notebook Configs]
    H --> H2[Executes Notebook via nbval]
    H --> H3[Asserts Notebook Output]

    I --> I1[Instantiates Custom Spaces]
    I --> I2[Tests .contains() and .sample()]
    I --> I3[Asserts Space Behavior]
```
Sources: [test/test_habitat_task.py](), [test/test_robot_wrapper.py](), [test/test_humanoid.py](), [test/test_config.py](), [test/test_ddppo_reduce.py](), [test/test_demo_notebook.py](), [test/test_spaces.py]()

---

# Page: Documentation Build

# Documentation Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/build-public.sh](docs/build-public.sh)
- [docs/build.sh](docs/build.sh)
- [docs/conf-public.py](docs/conf-public.py)
- [docs/conf.py](docs/conf.py)
- [docs/pages/habitat-lab-demo.rst](docs/pages/habitat-lab-demo.rst)
- [docs/pages/habitat-lab-tdmap-viz.rst](docs/pages/habitat-lab-tdmap-viz.rst)
- [docs/pages/habitat2.rst](docs/pages/habitat2.rst)
- [docs/pages/index.rst](docs/pages/index.rst)
- [docs/pages/quickstart.rst](docs/pages/quickstart.rst)
- [habitat-baselines/habitat_baselines/common/base_il_trainer.py](habitat-baselines/habitat_baselines/common/base_il_trainer.py)
- [habitat-baselines/habitat_baselines/config/__init__.py](habitat-baselines/habitat_baselines/config/__init__.py)

</details>



This page details the structure, configuration, and build process for the Habitat-Lab documentation. It covers the `docs/` directory layout, the `conf.py` configuration file, and the scripts used to build and publish the public documentation site.

## Documentation Structure

The Habitat-Lab documentation is organized within the `docs/` directory. This directory contains reStructuredText (`.rst`) files for content, configuration files for the documentation generator, and build scripts.

The main content files are:
*   `docs/index.rst`: The main entry point for the documentation, providing an overview and links to tutorials and package references. [docs/pages/index.rst:1-22]()
*   `docs/pages/`: This directory holds individual documentation pages, such as quickstarts, demos, and overviews of specific Habitat features. Examples include `quickstart.rst` [docs/pages/quickstart.rst:1-152](), `habitat-lab-demo.rst` [docs/pages/habitat-lab-demo.rst:1-158](), and `habitat2.rst` [docs/pages/habitat2.rst:1-91]().

The documentation uses `m.css` as its static site generator.

Sources:
*   [docs/pages/index.rst:1-22]()
*   [docs/pages/quickstart.rst:1-152]()
*   [docs/pages/habitat-lab-demo.rst:1-158]()
*   [docs/pages/habitat2.rst:1-91]()

## Configuration (`conf.py`)

The `docs/conf.py` file is the primary configuration file for the documentation build process. It defines various settings for the `m.css` Python documentation generator.

### Key Configuration Parameters

*   **`sys.path` modification**: The script modifies `sys.path` to include the parent directory, allowing `habitat` and `gym` modules to be imported for introspection. [docs/conf.py:9-14]()
*   **`gym.Env` annotation override**: It overrides the `_np_random` annotation of `gym.Env` to ensure compatibility with Python versions older than 3.10. [docs/conf.py:19-21]()
*   **`__all__` overrides**: The `__all__` attribute for `habitat` and its submodules (e.g., `habitat.core`, `habitat.datasets`, `habitat.sims`, `habitat.utils.visualizations`) is explicitly set. This is crucial for controlling which modules and submodules are exposed and documented by the generator. [docs/conf.py:26-88]()
*   **Project Metadata**: `PROJECT_TITLE`, `PROJECT_SUBTITLE`, `PROJECT_LOGO`, `FAVICON`, and `MAIN_PROJECT_URL` define the branding and basic navigation for the documentation site. [docs/conf.py:91-95]()
*   **Input Files**:
    *   `INPUT_MODULES`: Specifies the Python modules to be documented, primarily `habitat`. [docs/conf.py:96]()
    *   `INPUT_DOCS`: Lists the main reStructuredText files that serve as entry points for documentation generation, such as `docs.rst`. [docs/conf.py:97]()
    *   `INPUT_PAGES`: Defines additional reStructuredText pages to be included in the documentation, like `index.rst` and various tutorial pages. [docs/conf.py:98-106]()
*   **Plugins**: `PLUGINS` lists the `m.css` plugins used for various functionalities like abbreviations, code highlighting, components, Doxygen integration, GitHub links, HTML sanity checks, images, links, math rendering, and Sphinx compatibility. [docs/conf.py:109-119]()
*   **Compatibility Settings**: `PYBIND11_COMPATIBILITY` and `ATTRS_COMPATIBILITY` are set to `True` to ensure proper documentation generation for modules using these libraries. [docs/conf.py:124-125]()
*   **Output Directory**: `OUTPUT` specifies where the generated documentation HTML files will be placed. It's configured to output into the `habitat-sim` build directory to maintain consistent relative linking. [docs/conf.py:128]()
*   **Navigation Links**: `LINKS_NAVBAR1` and `LINKS_NAVBAR2` define the structure and content of the navigation bars, including links to pages and external documentation (e.g., Habitat-Sim docs). [docs/conf.py:130-147]()
*   **Fine Print**: `FINE_PRINT` contains copyright and legal information displayed in the footer. [docs/conf.py:149-152]()
*   **Stylesheets**: `STYLESHEETS` lists the CSS files used for styling the documentation, including Google Fonts and a custom compiled theme. [docs/conf.py:154-157]()
*   **Sphinx Inventories**: `M_SPHINX_INVENTORIES` configures cross-referencing with other documentation sets (Python, NumPy, Habitat-Sim) using Sphinx inventories. `M_SPHINX_INVENTORY_OUTPUT` specifies the output file for the generated inventory. [docs/conf.py:159-179]()

### `conf-public.py`

The `docs/conf-public.py` file extends `docs/conf.py` and is used specifically for building the public documentation site. It inherits all settings from `conf.py` and then overrides or adds public-specific configurations. [docs/conf-public.py:11]()

Key differences in `conf-public.py`:
*   **Output Directory**: The `OUTPUT` path is changed to `../../habitat-sim/build/docs-public/habitat-lab/` for public builds. [docs/conf-public.py:13]()
*   **Search Configuration**: It defines `SEARCH_DOWNLOAD_BINARY`, `SEARCH_BASE_URL`, and `SEARCH_EXTERNAL_URL` for the public documentation's search functionality. [docs/conf-public.py:15-17]()
*   **Sphinx Inventories for Public Docs**: The `M_SPHINX_INVENTORIES` are updated to point to the public Habitat-Sim documentation inventory. [docs/conf-public.py:19-37]()

Sources:
*   [docs/conf.py:9-14]()
*   [docs/conf.py:19-21]()
*   [docs/conf.py:26-88]()
*   [docs/conf.py:91-95]()
*   [docs/conf.py:96]()
*   [docs/conf.py:97]()
*   [docs/conf.py:98-106]()
*   [docs/conf.py:109-119]()
*   [docs/conf.py:124-125]()
*   [docs/conf.py:128]()
*   [docs/conf.py:130-147]()
*   [docs/conf.py:149-152]()
*   [docs/conf.py:154-157]()
*   [docs/conf.py:159-179]()
*   [docs/conf-public.py:11]()
*   [docs/conf-public.py:13]()
*   [docs/conf-public.py:15-17]()
*   [docs/conf-public.py:19-37]()

### Diagram: Documentation Configuration Flow

```mermaid
graph TD
    A[docs/conf.py] --> B{Base Configuration}
    B --> C[Project Metadata]
    B --> D[Input Files]
    B --> E[Plugins]
    B --> F[Compatibility Settings]
    B --> G[Output Directory]
    B --> H[Navigation Links]
    B --> I[Fine Print]
    B --> J[Stylesheets]
    B --> K[Sphinx Inventories]
    B --> L[Python Path Setup]
    B --> M[Gym Env Annotation Override]
    B --> N[Habitat __all__ Overrides]

    A_public[docs/conf-public.py] --> O{Public Configuration}
    O -- "inherits from" --> B
    O --> P[Public Output Directory]
    O --> Q[Search Configuration]
    O --> R[Public Sphinx Inventories]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style A_public fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
*   [docs/conf.py:9-14]()
*   [docs/conf.py:19-21]()
*   [docs/conf.py:26-88]()
*   [docs/conf.py:91-95]()
*   [docs/conf.py:96]()
*   [docs/conf.py:97]()
*   [docs/conf.py:98-106]()
*   [docs/conf.py:109-119]()
*   [docs/conf.py:124-125]()
*   [docs/conf.py:128]()
*   [docs/conf.py:130-147]()
*   [docs/conf.py:149-152]()
*   [docs/conf.py:154-157]()
*   [docs/conf.py:159-179]()
*   [docs/conf-public.py:11]()
*   [docs/conf-public.py:13]()
*   [docs/conf-public.py:15-17]()
*   [docs/conf-public.py:19-37]()

## Build Scripts

The documentation is built using shell scripts that leverage the `m.css` Python documentation generator.

### `docs/build.sh`

This script is used for local documentation builds.
1.  **`m.css` path determination**: It first determines the path to the `m.css` framework, either from a command-line argument or by checking the `habitat-sim` submodule. [docs/build.sh:10-21]()
2.  **CSS Regeneration**: It regenerates the `theme.compiled.css` file by post-processing several CSS files from `m.css` and custom theme files. This ensures the styling is up-to-date. [docs/build.sh:25-33]()
3.  **Documentation Generation**: It then invokes the `m.css` Python documentation generator (`python.py`) with `conf.py` as the configuration file. [docs/build.sh:35]()
4.  **Output Notification**: Finally, it prints the local file URL to the generated `index.html` for easy access. [docs/build.sh:39-42]()

### `docs/build-public.sh`

This script is used for building the public documentation site.
1.  **`m.css` path determination**: Similar to `build.sh`, it determines the `m.css` path. [docs/build-public.sh:10]()
2.  **CSS Regeneration**: It regenerates the `theme.compiled.css` file, identical to the local build process. [docs/build-public.sh:14-22]()
3.  **Documentation Generation**: It invokes the `m.css` Python documentation generator with `conf-public.py` as the configuration file. This uses the public-specific settings. [docs/build-public.sh:24]()
4.  **Output Notification**: It prints the local file URL to the generated `index.html` in the public build directory. [docs/build-public.sh:28-31]()

Sources:
*   [docs/build.sh:10-21]()
*   [docs/build.sh:25-33]()
*   [docs/build.sh:35]()
*   [docs/build.sh:39-42]()
*   [docs/build-public.sh:10]()
*   [docs/build-public.sh:14-22]()
*   [docs/build-public.sh:24]()
*   [docs/build-public.sh:28-31]()

### Diagram: Documentation Build Process

```mermaid
graph TD
    A[Start Build Process] --> B{Determine m.css Path};
    B -- "Local Build" --> C[docs/build.sh];
    B -- "Public Build" --> D[docs/build-public.sh];

    C --> E[Regenerate theme.compiled.css];
    E --> F[Run m.css python.py with docs/conf.py];
    F --> G[Output Local Docs URL];

    D --> H[Regenerate theme.compiled.css];
    H --> I[Run m.css python.py with docs/conf-public.py];
    I --> J[Output Public Docs URL];

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
*   [docs/build.sh:10-21]()
*   [docs/build.sh:25-33]()
*   [docs/build.sh:35]()
*   [docs/build.sh:39-42]()
*   [docs/build-public.sh:10]()
*   [docs/build-public.sh:14-22]()
*   [docs/build-public.sh:24]()
*   [docs/build-public.sh:28-31]()

## Publishing the Public Docs Site

The `build-public.sh` script generates the documentation into a specific directory (`../../habitat-sim/build/docs-public/habitat-lab/`). This output directory is designed to be compatible with the Habitat-Sim documentation structure, allowing for consistent relative linking between the two documentation sets on the `aihabitat.org` website. The `SEARCH_BASE_URL` in `conf-public.py` is set to `https://aihabitat.org/docs/habitat-lab/`, indicating the intended deployment location for the public documentation. [docs/conf-public.py:16]()

Sources:
*   [docs/conf-public.py:16]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/example.py](examples/example.py)
- [habitat-baselines/MANIFEST.in](habitat-baselines/MANIFEST.in)
- [habitat-baselines/setup.py](habitat-baselines/setup.py)
- [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py](habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py)
- [habitat-hitl/habitat_hitl/_internal/networking/keyframe_utils.py](habitat-hitl/habitat_hitl/_internal/networking/keyframe_utils.py)
- [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py](habitat-hitl/habitat_hitl/_internal/networking/networking_process.py)
- [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml](habitat-hitl/habitat_hitl/config/hitl_defaults.yaml)
- [habitat-hitl/habitat_hitl/core/client_helper.py](habitat-hitl/habitat_hitl/core/client_helper.py)
- [habitat-hitl/habitat_hitl/core/types.py](habitat-hitl/habitat_hitl/core/types.py)
- [habitat-hitl/habitat_hitl/scripts/stub_client.html](habitat-hitl/habitat_hitl/scripts/stub_client.html)
- [habitat-lab/MANIFEST.in](habitat-lab/MANIFEST.in)
- [habitat-lab/habitat/config/default_structured_configs.py](habitat-lab/habitat/config/default_structured_configs.py)
- [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py](habitat-lab/habitat/datasets/rearrange/rearrange_generator.py)
- [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py](habitat-lab/habitat/datasets/rearrange/run_episode_generator.py)
- [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py](habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py)
- [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py](habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py)
- [habitat-lab/habitat/sims/habitat_simulator/actions.py](habitat-lab/habitat/sims/habitat_simulator/actions.py)
- [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py](habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py)
- [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py](habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py)
- [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py](habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py)
- [habitat-lab/habitat/tasks/nav/instance_image_nav_task.py](habitat-lab/habitat/tasks/nav/instance_image_nav_task.py)
- [habitat-lab/habitat/tasks/nav/nav.py](habitat-lab/habitat/tasks/nav/nav.py)
- [habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py](habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py](habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py](habitat-lab/habitat/tasks/rearrange/rearrange_sim.py)
- [habitat-lab/setup.py](habitat-lab/setup.py)
- [test/test_debug_visualizer.py](test/test_debug_visualizer.py)
- [test/test_rearrange_task.py](test/test_rearrange_task.py)
- [test/test_sim_utils.py](test/test_sim_utils.py)

</details>



This page provides definitions for Habitat-specific terms, jargon, and abbreviations, along with pointers to relevant code. It aims to clarify concepts for developers working with the Habitat codebase.

## Core Concepts

### Habitat-Lab
A modular, high-level library for end-to-end development in embodied AI. It supports flexible task definitions, diverse embodied agents, training and evaluation, and human-in-the-loop interaction. Habitat-Lab uses Habitat-Sim as its core simulator.
Sources: [README.md:14-26]()

### Habitat-Sim
The core simulator used by Habitat-Lab. It provides the physics and rendering engine for embodied AI environments.
Sources: [README.md:26]()

### RearrangeSim
A specialized simulator class built on top of `HabitatSim` for rearrangement tasks. It manages articulated agents, objects, receptacles, and kinematic relationships.
Sources: [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:65-66]()

### Receptacle
A defined volume or surface within a scene used for sampling object placements. Receptacles can be attached to rigid objects, articulated objects, or exist in global scene space. They are defined in scene metadata files (e.g., `object_config.json`, `ao_config.json`, `stage_config.json`).
Sources: [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:30-35](), [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:38-50]()

#### Receptacle Types
*   **`OnTopOfReceptacle`**: A specific type of receptacle that defines a surface on top of an object where other objects can be placed.
Sources: [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:33-34]()

### Episode
A single instance of a task within the Habitat environment. It defines the initial state of the agent, objects, and the goal.
Sources: [habitat-lab/habitat/core/dataset.py:10-11]()

### RearrangeEpisodeGenerator
A class responsible for procedurally sampling and generating `RearrangeEpisode` instances based on a configuration. It uses various samplers for scenes, objects, and articulated object states.
Sources: [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:53-56]()

### ArticulatedAgentManager
Manages multiple articulated agents within the `RearrangeSim`. It handles their configurations, states, and interactions.
Sources: [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:117-117]()

### RearrangeGraspManager
Manages the grasping logic for articulated agents in rearrangement tasks.
Sources: [habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py:10-11]()

### KinematicRelationshipManager (KRM)
Manages parent-child relationships between objects in kinematic mode, particularly relevant for rearrangement tasks where objects might be attached or constrained.
Sources: [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:138-141]()

## Configuration and Data Structures

### `HabitatConfig`
The top-level configuration object for Habitat-Lab, typically loaded via Hydra/OmegaConf. It encompasses various sub-configurations for the environment, simulator, tasks, and datasets.
Sources: [habitat-lab/habitat/config/default_structured_configs.py:16]()

### `SimulatorConfig`
A structured configuration for the Habitat simulator, defining properties like agent settings, physics parameters, and rendering options.
Sources: [habitat-lab/habitat/config/default_structured_configs.py:241-242]()

### `ActionConfig`
Base class for defining actions that an agent can perform in the environment. Specific actions like `MoveForwardActionConfig` or `ArmActionConfig` inherit from this.
Sources: [habitat-lab/habitat/config/default_structured_configs.py:133-135]()

### `SensorConfig`
Base class for defining sensors attached to an agent or the environment. Specific sensors like `RGBSensorConfig` or `DepthSensorConfig` inherit from this.
Sources: [habitat-lab/habitat/config/default_structured_configs.py:290-292]()

### `MeasurementConfig`
Base class for defining measurements collected during an episode, used for evaluation and reward calculation. Examples include `DistanceToGoalMeasurementConfig` or `RobotForceMeasurementConfig`.
Sources: [habitat-lab/habitat/config/default_structured_configs.py:347-349]()

### `InterprocessRecord`
A data structure used in the Human-in-the-Loop (HITL) system for communication between the main application process and the networking process. It holds keyframes, client states, and other synchronization data.
Sources: [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py:10-11]()

### `Keyframe`
A snapshot of the simulation state at a particular point in time, used for transmitting updates to remote clients in the HITL system.
Sources: [habitat-hitl/habitat_hitl/_internal/networking/keyframe_utils.py:10-11]()

## Utilities and Tools

### `DebugVisualizer` (DBV)
A singleton class for generating custom debug RGB images from a `Simulator` instance. It provides utilities for highlighting objects, drawing bounding boxes, and projecting 3D points to 2D screen space.
Sources: [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:7-7](), [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:94-95]()

#### `DebugObservation`
A wrapper class for managing debug observations, caching images, and providing methods to show or save them.
Sources: [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:82-84]()

### `object_shortname_from_handle`
A utility function that extracts a shortened, human-readable name from an object's handle by removing path directories and instance increments.
Sources: [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:21-29]()

### `get_bb_for_object_id`
Retrieves the axis-aligned bounding box (AABB) and global transform for a given object ID, handling both `RigidObject` and `ArticulatedLink` IDs.
Sources: [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:51-55]()

### `snap_down`
A utility function that attempts to snap an object downwards onto a support surface (another object or the stage) using raycasting.
Sources: [test/test_sim_utils.py:121-123]()

### `stitch_image_matrix`
A utility function to combine multiple PIL images into a single image matrix, useful for visualizing multiple sensor outputs or debug views.
Sources: [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:48-51]()

## Human-in-the-Loop (HITL)

### `NetworkingProcess`
A separate process responsible for handling client connections, sending keyframes, and receiving client states in the HITL system.
Sources: [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:49-54]()

### `NetworkManager`
Manages client connections, sends keyframes, and processes incoming client states within the `NetworkingProcess`.
Sources: [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:109-111]()

### `Client`
Represents a connected client in the HITL system, storing its websocket connection, ID, and state.
Sources: [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:89-97]()

### `LabDriver`
A driver type in HITL that creates a full Habitat-Lab environment, including the simulator and task.
Sources: [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:8]()

### `SimDriver`
A driver type in HITL that creates only a Habitat-Sim simulator, without the full Habitat-Lab environment.
Sources: [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:8]()

### `GuiInput`
Handles input from the GUI, which can be relayed from a remote client in networked HITL applications.
Sources: [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:59]()

### `ClientMessageManager`
A component within the HITL system responsible for managing messages sent to and from clients.
Sources: [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:34]()

## Diagrams

### Diagram: Habitat-Lab Core Components

```mermaid
graph TD
    subgraph "Habitat-Lab"
        A[Habitat-Lab Library] --> B(Habitat-Sim Core Simulator)
        B --> C{Environment System}
        C --> D[Task Definitions]
        C --> E[Agent Configurations]
        C --> F[Sensor System]
        C --> G[Measurement System]
        D --> H[Navigation Tasks]
        D --> I[Rearrangement Tasks]
        D --> J[PDDL Multi-Task System]
        E --> K[Articulated Agents]
        E --> L[Humanoids]
        F --> M[RGBSensor]
        F --> N[DepthSensor]
        G --> O[SPLMeasurement]
        G --> P[ObjectToGoalDistanceMeasurement]
        A --> Q[Habitat-Baselines (Training/Evaluation)]
        A --> R[Habitat-HITL (Human-in-the-Loop)]
    end
    subgraph "Habitat-Sim"
        B --> B1[Physics Engine]
        B --> B2[Rendering Engine]
        B --> B3[Scene Graph]
    end
    subgraph "Habitat-HITL"
        R --> R1[NetworkingProcess]
        R1 --> R2[NetworkManager]
        R2 --> R3[Client]
        R2 --> R4[InterprocessRecord]
        R4 --> R5[Keyframe]
    end
```
Sources: [README.md:14-26](), [README.md:26](), [habitat-lab/habitat/config/default_structured_configs.py:16-94](), [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:34-45](), [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:49-54](), [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:109-111](), [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:89-97](), [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py:10-11](), [habitat-hitl/habitat_hitl/_internal/networking/keyframe_utils.py:10-11]()

### Diagram: Rearrangement Task Components

```mermaid
graph TD
    subgraph "Rearrangement Task"
        A[RearrangeSim] --> B(ArticulatedAgentManager)
        A --> C(RearrangeGraspManager)
        A --> D(KinematicRelationshipManager)
        A --> E(Receptacle System)
        A --> F(RearrangeEpisodeGenerator)
        E --> E1[Receptacle Class]
        E1 --> E2[OnTopOfReceptacle]
        F --> F1[Scene Samplers]
        F --> F2[Object Samplers]
        F --> F3[Articulated Object State Samplers]
        F --> F4[RearrangeEpisode]
        A --> G[DebugVisualizer]
        G --> G1[DebugObservation]
        G1 --> G2[stitch_image_matrix]
        G --> G3[draw_object_highlight]
    end
    subgraph "Habitat-Sim Utilities"
        H[sim_utilities.py] --> I[object_shortname_from_handle]
        H --> J[get_bb_for_object_id]
        H --> K[snap_down]
    end
    A -- "Extends" --> L(HabitatSim)
    F -- "Generates" --> F4
    E -- "Uses" --> H
```
Sources: [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:65-66](), [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:117-117](), [habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py:10-11](), [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:138-141](), [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:30-35](), [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:38-50](), [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:33-34](), [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:53-56](), [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:7-7](), [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:82-84](), [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:48-51](), [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:173-177](), [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:21-29](), [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:51-55](), [test/test_sim_utils.py:121-123]()