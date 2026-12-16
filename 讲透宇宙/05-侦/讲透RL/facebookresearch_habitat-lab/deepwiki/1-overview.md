<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/habitat-lab · page 1 Overview · fetched 2026-11-13 -->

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

