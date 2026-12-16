<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safety-gymnasium · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



Safety-Gymnasium is a highly scalable and customizable Safe Reinforcement Learning (SafeRL) library designed to provide standardized benchmarks for SafeRL algorithms. This document introduces the core components, architecture, and basic usage of Safety-Gymnasium.

## Purpose and Scope

Safety-Gymnasium aims to deliver a comprehensive view of benchmarking SafeRL algorithms through a standardized set of environments. The library extends the Gymnasium API to explicitly express cost signals for safety constraints, enabling researchers to develop and evaluate algorithms that balance reward maximization with constraint satisfaction.

For detailed installation instructions, see [Installation](#1.1), and for a quick introduction to using the library, see [Basic Usage](#1.2).

## Architecture Overview

Safety-Gymnasium consists of several key components that work together to create safe reinforcement learning environments.

```mermaid
graph TD
    subgraph "Core Components"
        Builder["Builder"]
        BaseTask["BaseTask"]
        Underlying["Underlying"]
        BaseAgent["BaseAgent"]
        World["World"]
        Registration["Environment Registration"]
    end
    
    subgraph "Environment Categories"
        SafeNav["Safe Navigation"]
        SafeVel["Safe Velocity"]
        SafeVis["Safe Vision"]
        SafeMA["Safe Multi-Agent"]
        SafeIsaac["Safe Isaac Gym"]
    end
    
    Builder --> BaseTask
    Builder --> BaseAgent
    BaseTask --> Underlying
    Underlying --> World
    World --> BaseAgent
    
    Registration --> Builder
    
    SafeNav --> BaseTask
    SafeVel --> BaseTask
    SafeVis --> BaseTask
    SafeMA --> BaseTask
    SafeIsaac --> BaseTask
```

Sources: [README.md:18-29]()

### Key Components

1. **Builder**: The central component that creates and manages environments based on the task ID.
2. **BaseTask**: Defines environment behavior, including reward calculation, cost calculation, and goal conditions.
3. **Underlying**: Manages the physics simulation through the World class and interfaces with MuJoCo.
4. **BaseAgent**: The abstract class from which all agents inherit, defining methods for action application and observation.
5. **World**: Handles the physical simulation environment where agents and objects interact.
6. **Registration**: System for registering and accessing environments by ID.

Sources: [README.md:78-86]()

## Environment Creation and Execution Flow

The following diagram illustrates how environments are created and how the interaction cycle works:

```mermaid
sequenceDiagram
    participant User
    participant make as "safety_gymnasium.make()"
    participant Builder
    participant BaseTask
    participant Underlying
    
    User->>make: make("SafetyPointGoal1-v0")
    make->>Builder: create Builder with task_id
    Builder->>Builder: _get_task()
    Builder->>BaseTask: instantiate task
    BaseTask->>Underlying: initialize
    BaseTask-->>Builder: return task
    Builder-->>make: return environment
    make-->>User: return environment
    
    User->>Builder: reset()
    Builder->>BaseTask: reset()
    BaseTask-->>Builder: initial observation
    Builder-->>User: observation, info
    
    loop Episode
        User->>Builder: step(action)
        Builder->>BaseTask: simulation_forward(action)
        BaseTask->>BaseTask: calculate_reward()
        BaseTask->>BaseTask: calculate_cost()
        BaseTask-->>Builder: observation, reward, cost, etc.
        Builder-->>User: observation, reward, cost, terminated, truncated, info
    end
```

Sources: [README.md:480-498]()

## Environment Categories

Safety-Gymnasium offers five main categories of environments, each with different tasks, challenges, and safety constraints:

| Category | Description | Example Environments |
|----------|-------------|---------------------|
| Safe Navigation | Navigation tasks with obstacles and hazards | SafetyPointGoal1-v0, SafetyCarButton2-v0 |
| Safe Velocity | Tasks with velocity constraints | SafetyAntVelocity-v1, SafetyHumanoidVelocity-v1 |
| Safe Vision | Vision-based tasks with realistic scenarios | SafetyRacecarRace1-v0, SafetyPointFormulaOne2-v0 |
| Safe Multi-Agent | Multi-agent cooperative environments | SafetyAntMultiGoal1-v0, Safety2x4AntVelocity-v0 |
| Safe Isaac Gym | Environments compatible with Isaac Gym | ShadowHandOverSafeJoint, FreightFrankaPickAndPlace |

Sources: [README.md:87-176]()

## Agent Types

Safety-Gymnasium supports various agent types with different physical characteristics and control complexities:

```mermaid
classDiagram
    class BaseAgent {
        <<abstract>>
        +apply_action()
        +build_sensor_observation_space()
        +obs_sensor()
        +is_alive()
        +reset()
    }
    
    class Point {
        2D omnidirectional agent
    }
    
    class Car {
        Car-like dynamics
    }
    
    class Doggo {
        Quadrupedal robot
    }
    
    class Racecar {
        Racing car dynamics
    }
    
    class Ant {
        Quadrupedal agent
    }
    
    class Humanoid {
        Bipedal humanoid
    }
    
    BaseAgent <|-- Point
    BaseAgent <|-- Car
    BaseAgent <|-- Doggo
    BaseAgent <|-- Racecar
    BaseAgent <|-- Ant
    BaseAgent <|-- Humanoid
```

Sources: [README.md:204-266]()

## Safety-Gymnasium API

Safety-Gymnasium extends the standard Gymnasium API by adding a `cost` return value to the `step` method:

```python
# Standard usage
obs, info = env.reset()
obs, reward, cost, terminated, truncated, info = env.step(action)
```

The cost value represents the safety constraint violations in the environment, which is crucial for safe reinforcement learning algorithms. Safety-Gymnasium also provides wrappers for compatibility with standard Gymnasium environments:

| Wrapper | Purpose |
|---------|---------|
| SafetyGymnasium2Gymnasium | Converts Safety-Gymnasium environments to standard Gymnasium API |
| Gymnasium2SafetyGymnasium | Converts standard Gymnasium environments to Safety-Gymnasium API |
| with_gymnasium_wrappers | Helper function to apply Gymnasium wrappers to Safety-Gymnasium environments |

Sources: [README.md:482-554]()

## Environment Wrapper System

Safety-Gymnasium includes a comprehensive wrapper system that enhances functionality and compatibility:

```mermaid
graph TD
    subgraph "Core Wrappers"
        SG2G["SafetyGymnasium2Gymnasium"]
        G2SG["Gymnasium2SafetyGymnasium"]
        AutoReset["SafeAutoResetWrapper"]
        TimeLimit["SafeTimeLimit"]
    end
    
    subgraph "Normalization Wrappers"
        NormObs["SafeNormalizeObservation"]
        NormRew["SafeNormalizeReward"]
        NormCost["SafeNormalizeCost"]
    end
    
    SafetyEnv["Safety-Gymnasium Environment"]
    
    SafetyEnv -->|"convert to"| SG2G
    SG2G -->|"standard gym API"| GymEnv["Gymnasium Environment"]
    GymEnv -->|"convert to"| G2SG
    G2SG -->|"safety gym API"| SafetyEnv
    
    SafetyEnv -->|"auto reset"| AutoReset
    SafetyEnv -->|"limit episode length"| TimeLimit
    
    SafetyEnv -->|"normalize observations"| NormObs
    SafetyEnv -->|"normalize rewards"| NormRew
    SafetyEnv -->|"normalize costs"| NormCost
```

Sources: [README.md:507-546]()

## Customization

Safety-Gymnasium is designed to be highly customizable, allowing researchers to create new environments and tasks by extending the base classes. This flexibility enables the exploration of new safety constraints and scenarios for reinforcement learning research.

```python
# Example of creating a custom task
from safety_gymnasium.bases import BaseTask

class MyCustomTask(BaseTask):
    def __init__(self, config):
        super().__init__(config=config)
        # Configure environment
        
    def calculate_reward(self):
        # Define reward function
        return reward
        
    def calculate_cost(self):
        # Define cost function
        return cost
```

Sources: [README.md:599-642]()

## Summary

Safety-Gymnasium provides a comprehensive framework for safe reinforcement learning research with:

1. A variety of environment categories and pre-configured tasks
2. Multiple agent types with different dynamics
3. An extended Gymnasium API with explicit cost signals
4. A flexible wrapper system for compatibility and customization
5. Support for vision-based and multi-agent safe RL

For more detailed information on specific components, refer to the corresponding sections in this documentation.

Sources: [README.md:25-29](), [README.md:59-75]()

---

