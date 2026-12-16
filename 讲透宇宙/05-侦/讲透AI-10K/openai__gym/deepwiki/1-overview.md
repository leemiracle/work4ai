<!-- source: DeepWiki mcp.deepwiki.com · repo openai/gym · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [gym/__init__.py](gym/__init__.py)
- [gym/error.py](gym/error.py)
- [gym/logger.py](gym/logger.py)
- [gym/version.py](gym/version.py)
- [gym/wrappers/atari_preprocessing.py](gym/wrappers/atari_preprocessing.py)
- [py.Dockerfile](py.Dockerfile)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test_requirements.txt](test_requirements.txt)

</details>



OpenAI Gym is a toolkit for developing and comparing reinforcement learning algorithms. It provides a standardized interface for environments, allowing researchers and developers to train agents across a diverse range of tasks without having to adapt to different APIs. This document introduces the core components and architecture of the OpenAI Gym library.

For detailed installation instructions, see [Installation and Setup](#1.1). For a quick introduction to using the library, refer to the [Quickstart Guide](#1.2).

## Purpose and Design Philosophy

Gym was designed with the following goals:

- Provide a common interface for reinforcement learning environments
- Enable easy comparison of different reinforcement learning algorithms
- Offer a diverse suite of environments with varying complexity
- Support extensibility through a modular design

The library implements several key design patterns:

- **Composition over Inheritance**: The Wrapper system allows modifying environment behavior without subclassing
- **Interface Consistency**: All environments implement the same core API (`step`, `reset`, `render`, `close`)
- **Registry Pattern**: Environments are registered with unique IDs for creation via string identifiers

Sources: [gym/__init__.py:6-22](), [setup.py:62-63]()

## Core Architecture

The following diagram illustrates the high-level architecture of OpenAI Gym:

```mermaid
graph TD
    subgraph "Core Components"
        Env["Env Class"]
        Spaces["Spaces System"]
        Wrappers["Wrapper System"]
        Registry["Environment Registry"]
    end
    
    subgraph "Environment Categories"
        Classic["Classic Control"]
        Box2D["Box2D Environments"]
        MuJoCo["MuJoCo Environments"]
        ToyText["Toy Text Environments"]
    end
    
    subgraph "Extensions"
        Vector["Vector Environments"]
        Recording["Video Recording"]
        Checking["Environment Checking"]
    end
    
    Make["gym.make()"]
    
    Env --> Spaces
    Env --> Wrappers
    Registry --> Env
    Make --> Registry
    Classic & Box2D & MuJoCo & ToyText --> Env
    Wrappers --> Vector & Recording & Checking
```

Sources: [gym/__init__.py:6-22](), [setup.py:14-23]()

## Environment Interface

The core of Gym is the `Env` class, which defines the standard interface for all environments. The class diagram below shows the main methods and relationships:

```mermaid
classDiagram
    class Env {
        +observation_space: Space
        +action_space: Space
        +step(action) → obs, reward, terminated, truncated, info
        +reset(seed, options) → obs, info
        +render()
        +close()
    }
    
    class Wrapper {
        +env: Env
        +step(action)
        +reset(seed, options)
        +render()
    }
    
    class ObservationWrapper {
        +observation(obs)
    }
    
    class ActionWrapper {
        +action(action)
    }
    
    class RewardWrapper {
        +reward(reward)
    }
    
    Env <|-- ClassicControlEnv
    Env <|-- Box2DEnv
    Env <|-- MuJoCoEnv
    Env <|-- ToyTextEnv
    Env <|-- Wrapper
    
    Wrapper <|-- ObservationWrapper
    Wrapper <|-- ActionWrapper
    Wrapper <|-- RewardWrapper
```

The `step()` method is the core of the environment interface, taking an action and returning a tuple of:
- Observation: The environment state
- Reward: The reward for the action
- Terminated: Whether the episode has terminated
- Truncated: Whether the episode was truncated by a time limit
- Info: Additional information for debugging or learning

Sources: [gym/__init__.py:6-13]()

## Spaces System

The Spaces system defines the structure of valid observations and actions in Gym environments:

```mermaid
classDiagram
    class Space {
        +shape: Optional[Tuple[int]]
        +dtype: np.dtype
        +sample()
        +contains(x): bool
        +seed(seed)
    }
    
    class Box {
        +low: np.ndarray
        +high: np.ndarray
    }
    
    class Discrete {
        +n: int
    }
    
    class MultiDiscrete {
        +nvec: np.ndarray
    }
    
    class MultiBinary {
        +n: int
    }
    
    class Tuple {
        +spaces: List[Space]
    }
    
    class Dict {
        +spaces: Dict[str, Space]
    }
    
    Space <|-- Box
    Space <|-- Discrete
    Space <|-- MultiDiscrete
    Space <|-- MultiBinary
    Space <|-- Tuple
    Space <|-- Dict
```

Each space type provides:
- `sample()`: Generates a random valid value
- `contains(x)`: Checks if a value is valid for the space

Common space types include:
- `Box`: Continuous values within a range (e.g., joint positions)
- `Discrete`: Integer values (e.g., action choices)
- `Dict` and `Tuple`: Composite spaces for structured data

Sources: [gym/__init__.py:14]()

## Environment Registration and Creation

Gym uses a registry pattern to manage environments, allowing creation via string identifiers:

```mermaid
flowchart TD
    User["User Code"] -->|"gym.make('EnvID')"| Make["make()"]
    Make -->|"Lookup EnvSpec"| Registry["Environment Registry"]
    Registry -->|"Return EnvSpec"| Make
    Make -->|"Create Environment"| EnvClass["Environment Class"]
    Make -->|"Apply Wrappers"| FinalEnv["Final Environment"]
    
    Developer["Environment Developer"] -->|"register(id, entry_point)"| Register["register()"]
    Register -->|"Store EnvSpec"| Registry
```

The registration system allows:
- Versioning of environments
- Discovery of available environments
- Configuration of default parameters

Sources: [gym/__init__.py:15](), [gym/error.py:10-29]()

## Environment Types

Gym includes several categories of environments with varying complexity:

| Category | Description | Dependencies | Examples |
|----------|-------------|--------------|----------|
| Classic Control | Simple physics-based control tasks | pygame | CartPole, Pendulum |
| Box2D | 2D physics environments | box2d-py, pygame, swig | LunarLander, CarRacing |
| MuJoCo | 3D continuous control tasks | mujoco, mujoco_py | Humanoid, HalfCheetah |
| Toy Text | Simple text-based environments | pygame | FrozenLake, Taxi |
| Atari | Arcade game environments | ale-py, autorom | Breakout, Pong |

Sources: [setup.py:14-23](), [requirements.txt:1-15]()

## Wrapper System

The wrapper system allows modifying environment behavior without subclassing. Wrappers follow a stack pattern:

```mermaid
graph LR
    Agent["Agent"] --> W1["TimeLimit Wrapper"]
    W1 --> W2["OrderEnforcing Wrapper"]
    W2 --> W3["Video Recording Wrapper"]
    W3 --> Env["Base Environment"]
```

Common wrapper types:
- `ObservationWrapper`: Modifies observations
- `ActionWrapper`: Modifies actions
- `RewardWrapper`: Modifies rewards

The Atari preprocessing wrapper demonstrates the pattern:

```python
# Example of stacking wrappers
env = gym.make("Breakout-v0")
env = AtariPreprocessing(env, screen_size=84, grayscale_obs=True)
env = FrameStack(env, 4)
```

Sources: [gym/__init__.py:8-13](), [gym/wrappers/atari_preprocessing.py:13-190]()

## Installation and Dependencies

Gym can be installed with different levels of dependencies depending on the environments you need:

```bash
# Minimal installation
pip install gym

# Full installation with all environments
pip install gym[all]

# Install specific environment groups
pip install gym[atari,box2d,classic_control]
```

Core dependencies:
- numpy: For numerical operations
- cloudpickle: For serialization

Environment-specific dependencies are organized in groups:

| Group | Dependencies |
|-------|--------------|
| classic_control | pygame |
| box2d | box2d-py, pygame, swig |
| mujoco | mujoco, imageio |
| atari | ale-py |
| toy_text | pygame |

Sources: [setup.py:14-36](), [setup.py:64-69](), [requirements.txt:1-15]()

## Version Information

The current stable version of Gym is 0.26.2. Gym supports Python 3.6 and above, with specific features for different Python versions.

Sources: [gym/version.py:1](), [setup.py:53-60]()

---

