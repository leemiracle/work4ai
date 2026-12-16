# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/docker_entrypoint](bin/docker_entrypoint)
- [gym/version.py](gym/version.py)
- [py.Dockerfile](py.Dockerfile)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test_requirements.txt](test_requirements.txt)

</details>



This page provides comprehensive instructions for installing OpenAI Gym and setting up your environment for reinforcement learning. For information on how to use Gym after installation, see [Quickstart Guide](#1.2).

## System Requirements

Before installing Gym, ensure your system meets these requirements:

- Python 3.6 or later (Python 3.7+ recommended)
- pip package manager
- (Optional) Virtual environment tool (venv, conda, etc.)

```mermaid
flowchart LR
    subgraph "System Requirements"
        python["Python >= 3.6"]
        pip["pip package manager"]
        venv["Virtual Environment\n(recommended)"]
    end
    
    python --> install["Installation"]
    pip --> install
    venv -.-> install
```

Sources: [setup.py:62-60](), [setup.py:85]()

## Installation Options

Gym offers several installation methods depending on your needs:

```mermaid
flowchart TD
    subgraph "Installation Methods"
        pip["Basic pip install\n(Minimal dependencies)"]
        env["Environment-specific install\n(e.g., MuJoCo, Atari)"]
        source["Source installation\n(Development)"]
        docker["Docker installation\n(Isolated environment)"]
    end
    
    user["User"] --> pip
    user --> env
    user --> source
    user --> docker
```

Sources: [setup.py](), [py.Dockerfile]()

## Basic Installation

The simplest way to install the core Gym functionality is using pip:

```bash
pip install gym
```

This installs the base Gym package with minimal dependencies:

```mermaid
graph TD
    subgraph "Core Dependencies"
        numpy["numpy >= 1.18.0"]
        cloudpickle["cloudpickle >= 1.2.0"]
        importlib["importlib_metadata >= 4.8.0\n(for Python < 3.10)"]
        notices["gym_notices >= 0.0.4"]
        dataclasses["dataclasses == 0.8\n(for Python 3.6)"]
    end
    
    gym["gym package"] --> numpy
    gym --> cloudpickle
    gym --> importlib
    gym --> notices
    gym --> dataclasses
```

Sources: [setup.py:64-70](), [requirements.txt:1-5]()

## Environment-Specific Installations

Gym supports various environment types, each with additional dependencies. To install Gym with specific environment support:

```bash
pip install "gym[environment_type]"
```

Where `environment_type` can be one of the following:

| Environment Type | Description | Required Dependencies |
|------------------|-------------|------------------------|
| `atari` | Atari 2600 game environments | ale-py ~= 0.8.0 |
| `accept-rom-license` | Atari ROM license acceptance | autorom[accept-rom-license] ~= 0.4.2 |
| `box2d` | Physical simulation environments | box2d-py == 2.3.5, pygame == 2.1.0, swig == 4.* |
| `classic_control` | Classic control theory tasks | pygame == 2.1.0 |
| `mujoco_py` | MuJoCo physics environments (old) | mujoco_py < 2.2, >= 2.1 |
| `mujoco` | MuJoCo physics environments (new) | mujoco == 2.2, imageio >= 2.14.1 |
| `toy_text` | Simple text-based environments | pygame == 2.1.0 |
| `other` | Additional utilities | lz4 >= 3.1.0, opencv-python >= 3.0, matplotlib >= 3.0, moviepy >= 1.0.0 |
| `testing` | Testing dependencies | (combination of above + pytest) |
| `all` | All environments (except ROM license) | (all above dependencies) |

Sources: [setup.py:15-24](), [setup.py:26-36]()

### Examples of Environment-Specific Installation

```bash
# Install with classic control and Box2D environments
pip install "gym[classic_control,box2d]"

# Install with MuJoCo support
pip install "gym[mujoco]"

# Install with all environments
pip install "gym[all]"

# Install Atari with ROM license acceptance
pip install "gym[atari,accept-rom-license]"
```

```mermaid
graph TD
    subgraph "Environment Categories"
        direction LR
        core["gym core\n(Base installation)"]
        
        subgraph "Physical Simulation"
            classic["classic_control\n(CartPole, Pendulum)"]
            box2d["box2d\n(LunarLander, CarRacing)"]
            mujoco["mujoco/mujoco_py\n(HalfCheetah, Humanoid)"]
        end
        
        subgraph "Game Environments"
            atari["atari\n(Breakout, Pong)"]
            toy["toy_text\n(FrozenLake, Taxi)"]
        end
        
        subgraph "Utilities"
            other["other\n(Recording, visualization)"]
        end
    end
    
    core --> classic & box2d & mujoco
    core --> atari & toy
    core --> other
```

Sources: [setup.py:15-36]()

## Installing from Source

For development or to access the latest features, install Gym directly from source:

```bash
git clone https://github.com/openai/gym.git
cd gym
pip install -e .  # Install in editable mode

# With specific environments
pip install -e ".[all]"  # Install with all environments
```

Sources: [setup.py]()

## Docker Installation

Gym provides a Dockerfile for setting up a complete environment with all dependencies:

```bash
# Clone the repository
git clone https://github.com/openai/gym.git
cd gym

# Build the Docker image (specify Python version)
docker build -f py.Dockerfile -t gym:latest --build-arg PYTHON_VERSION=3.9 .

# Run the container
docker run -it gym:latest python -c "import gym; env = gym.make('CartPole-v1'); env.reset()"
```

The Docker setup includes system dependencies, MuJoCo, and display configuration for rendering:

```mermaid
flowchart TD
    subgraph "Docker Container Setup"
        base["Python Base Image"]
        deps["System Dependencies\n(libgl1-mesa-dev, xvfb, etc.)"]
        mujoco["MuJoCo 2.1.0 Installation"]
        gym["Gym with Environment Dependencies"]
        display["X Virtual Framebuffer Setup\n(for Rendering)"]
    end
    
    base --> deps
    deps --> mujoco
    mujoco --> gym
    gym --> display
```

Sources: [py.Dockerfile](), [bin/docker_entrypoint]()

## Dependency Structure

The following diagram shows how Gym's package dependencies are organized in the codebase:

```mermaid
flowchart TD
    subgraph "setup.py dependency structure"
        version["gym/version.py\nVERSION = 0.26.2"]
        
        subgraph "Core Dependencies"
            core_deps["setup.py:64-70\nRequired packages"]
        end
        
        subgraph "Optional Dependencies (extras)"
            env_deps["setup.py:15-24\nEnvironment-specific"]
            testing["setup.py:26-30\nTesting dependencies"]
            all_deps["setup.py:33-36\nAll dependencies"]
        end
    end
    
    version --> setup["setup() function"]
    core_deps --> setup
    env_deps --> testing
    env_deps --> all_deps
    testing --> setup
    all_deps --> setup
```

Sources: [setup.py](), [gym/version.py]()

## Verifying Installation

After installation, verify that Gym is working correctly:

```python
import gym

# Create a simple environment
env = gym.make("CartPole-v1")

# Reset the environment
observation, info = env.reset(seed=42)

# Run a few steps
for _ in range(10):
    action = env.action_space.sample()  # Take random action
    observation, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        observation, info = env.reset()

env.close()
```

To test rendering (if you installed the required dependencies):

```python
import gym

env = gym.make("CartPole-v1", render_mode="human")
env.reset()
for _ in range(100):
    env.step(env.action_space.sample())
env.close()
```

## Common Installation Issues

### MuJoCo Installation

MuJoCo environments require additional setup:

1. For `mujoco_py` (older version):
   - Requires MuJoCo physics engine version 2.1
   - You may need to set environment variables:
     ```bash
     export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:~/.mujoco/mujoco210/bin
     ```
   - Requires system dependencies for rendering (varies by platform)

2. For newer `mujoco`:
   - Uses MuJoCo version 2.2 or newer
   - Easier to install but has a different API

### Rendering Issues

If you encounter rendering problems:

1. For screen-based rendering, make sure you have the required system packages:
   - On Ubuntu/Debian:
     ```bash
     apt-get install -y libgl1-mesa-dev libgl1-mesa-glx libosmesa6-dev xvfb
     ```

2. For headless servers, use a virtual framebuffer:
   ```bash
   xvfb-run -s "-screen 0 1400x900x24" python your_script.py
   ```

Sources: [py.Dockerfile:7-18](), [bin/docker_entrypoint:6-24]()

## Checking Version

Verify your installed Gym version with:

```python
import gym
print(gym.__version__)  # Should print the current version
```

The current version of Gym is 0.26.2.

Sources: [gym/version.py:1]()

---

# Page: Quickstart Guide

# Quickstart Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/__init__.py](gym/__init__.py)
- [gym/core.py](gym/core.py)
- [gym/envs/__init__.py](gym/envs/__init__.py)
- [gym/envs/registration.py](gym/envs/registration.py)
- [tests/test_core.py](tests/test_core.py)

</details>



This guide provides a quick introduction to OpenAI Gym, a toolkit for developing and comparing reinforcement learning algorithms. It covers the essential steps to get started: creating environments, understanding the core API, and implementing basic interaction loops.

For more detailed information about specific components, refer to the [Core API](#2) documentation.

## Basic Concepts

Gym revolves around the concept of environments that agents can interact with through a standardized interface. The fundamental interaction pattern in reinforcement learning looks like this:

```mermaid
graph LR
    A["Agent"] -->|"action"| E["Environment"]
    E -->|"observation, reward, terminated, truncated, info"| A
```

An agent selects actions based on observations from the environment, and the environment returns new observations and rewards after each action.

Sources: [gym/core.py:35-115]()

## Installation

You can install Gym using pip:

```bash
pip install gym
```

## Creating an Environment

The main entry point for using Gym is the `gym.make()` function, which creates environment instances:

```python
import gym
env = gym.make('CartPole-v1')
```

This creates a standard CartPole environment. You can also specify parameters:

```python
# Create with rendering enabled
env = gym.make('CartPole-v1', render_mode='human')
```

The `make` function handles environment registration lookup, instantiation, and applying default wrappers:

```mermaid
flowchart TD
    A["User Code"] -->|"gym.make('CartPole-v1')"| B["make()"]
    B -->|"Lookup EnvSpec"| C["registry"]
    C -->|"Return EnvSpec"| B
    B -->|"Create Environment Instance"| D["CartPoleEnv"]
    D -->|"Apply Wrappers"| E["Wrapped Environment"]
    E -->|"Return to User"| A
    
    subgraph "Default Wrappers"
        W1["PassiveEnvChecker"]
        W2["OrderEnforcing"]
        W3["TimeLimit"]
    end
    
    D --> W1 --> W2 --> W3 --> E
```

Sources: [gym/envs/registration.py:502-691](), [gym/__init__.py:15]()

## Core Environment Interface

All Gym environments implement the following interface:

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
```

The interface consists of:

- `step(action)`: Advances the environment by taking an action
- `reset(seed=None, options=None)`: Resets to an initial state
- `render()`: Visualizes the environment
- `close()`: Cleans up resources

Sources: [gym/core.py:35-184]()

## Basic Interaction Loop

Here's a simple example showing the standard interaction pattern:

```python
import gym

# Create environment
env = gym.make('CartPole-v1')

# Reset to get initial observation
observation, info = env.reset(seed=42)

# Episode loop
done = False
while not done:
    # Choose an action (here we're using random actions)
    action = env.action_space.sample()
    
    # Take action and get results
    observation, reward, terminated, truncated, info = env.step(action)
    
    # Episode ends if either flag is True
    done = terminated or truncated

# Clean up
env.close()
```

This pattern forms the foundation of most code using Gym:
1. Create an environment with `gym.make()`
2. Reset to get initial observation
3. In a loop: take actions, observe results
4. Handle episode termination and cleanup

Sources: [gym/core.py:86-115](), [gym/core.py:117-152]()

## Understanding Action and Observation Spaces

Gym environments have two key attributes that define the structure of valid actions and observations:

- `action_space`: Defines the format and ranges of valid actions
- `observation_space`: Defines the format and ranges of observations

You can inspect these spaces:

```python
print("Observation space:", env.observation_space)
print("Action space:", env.action_space)
```

And sample random values:

```python
random_action = env.action_space.sample()
```

Common space types include:

```mermaid
classDiagram
    class Space {
        +shape: Optional[Tuple]
        +dtype: np.dtype
        +sample()
        +contains(x): bool
    }
    
    class Box {
        +low: np.ndarray
        +high: np.ndarray
    }
    
    class Discrete {
        +n: int
    }
    
    class Dict {
        +spaces: Dict[str, Space]
    }
    
    class Tuple {
        +spaces: List[Space]
    }
    
    Space <|-- Box
    Space <|-- Discrete
    Space <|-- Dict
    Space <|-- Tuple
```

- `Box`: Continuous values within bounds (e.g., `Box(-1.0, 1.0, shape=(4,))`)
- `Discrete`: Integer values from 0 to n-1 (e.g., `Discrete(2)`)
- `Dict`: Dictionary of simpler spaces
- `Tuple`: Tuple of simpler spaces

Sources: [gym/core.py:69-70]()

## Available Environments

Gym includes several categories of environments:

```mermaid
graph TD
    subgraph "Environment Categories"
        Classic["Classic Control<br>(CartPole, Pendulum, MountainCar)"]
        Box2D["Box2D<br>(LunarLander, CarRacing, BipedalWalker)"]
        MuJoCo["MuJoCo<br>(HalfCheetah, Humanoid, Ant)"]
        ToyText["Toy Text<br>(FrozenLake, Taxi, Blackjack)"]
    end
```

You can list all available environments:

```python
from gym import envs
print(list(envs.registry.keys()))
```

Sources: [gym/envs/__init__.py:8-320]()

## Complete Example with Rendering

Here's a complete example that runs multiple episodes with visualization:

```python
import gym

# Create environment with rendering
env = gym.make('CartPole-v1', render_mode='human')

# Run for 3 episodes
for episode in range(3):
    observation, info = env.reset(seed=episode)
    total_reward = 0
    
    # Run single episode
    done = False
    while not done:
        # Choose action (random in this example)
        action = env.action_space.sample()
        
        # Take action
        observation, reward, terminated, truncated, info = env.step(action)
        total_reward += reward
        
        # Check if episode is done
        done = terminated or truncated
    
    print(f"Episode {episode+1} finished with reward {total_reward}")

# Clean up
env.close()
```

This example:
1. Creates a CartPole environment with human rendering
2. Runs 3 episodes with different random seeds
3. Uses random actions (in practice, you would use a learning algorithm)
4. Keeps track of total reward per episode

Sources: [gym/core.py:153-176]()

## Wrappers

Gym provides a wrapper system to modify environment behavior without changing the underlying implementation:

```mermaid
graph LR
    Env["Base Environment"] --> W1["TimeLimit<br>Wrapper"]
    W1 --> W2["ObservationWrapper"]
    W2 --> W3["ActionWrapper"]
    W3 --> Agent["Agent"]
```

Common wrappers are applied automatically by `gym.make()`, but you can add your own:

```python
from gym.wrappers import TimeLimit
env = gym.make('CartPole-v1')
env = TimeLimit(env, max_episode_steps=200)
```

Sources: [gym/core.py:213-346](), [gym/envs/registration.py:674-689]()

## Next Steps

After mastering these basics, you can:

1. Implement learning algorithms (like Q-learning or policy gradients)
2. Explore different environments
3. Create custom environments by extending the `Env` class
4. Use more advanced wrappers to modify environment behavior

For more details on these topics, see the [Core API](#2) and [Advanced Features](#4) documentation.

---

# Page: Core API

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/core.py](gym/core.py)
- [gym/envs/registration.py](gym/envs/registration.py)
- [tests/test_core.py](tests/test_core.py)

</details>



The Core API provides the fundamental components and interfaces that form the backbone of the OpenAI Gym architecture. It defines how environments are structured, how they interact with agents, and how they can be modified through wrappers. This page documents the core classes and interfaces that all Gym environments and wrappers are built upon.

For detailed documentation on specific components, see [Env Class](#2.1), [Wrapper System](#2.2), and [Spaces](#2.3).

## Overview

The Core API consists of several key components:

1. **Environment Interface** (`Env` class) - The base class that all environments must implement
2. **Wrapper System** - Allows modifying environment behavior through composition
3. **Environment Registration and Creation** - Mechanism for registering and instantiating environments

```mermaid
classDiagram
    class "Env[ObsType, ActType]" {
        +observation_space: Space
        +action_space: Space
        +metadata: dict
        +reward_range: tuple
        +render_mode: str
        +step(action) → obs, reward, terminated, truncated, info
        +reset(seed, options) → obs, info
        +render() → Optional[RenderFrame]
        +close()
        +unwrapped: Env
    }
    
    class "Wrapper" {
        +env: Env
        +step(action)
        +reset(seed, options)
        +render()
        +close()
        +unwrapped: Env
    }
    
    class "ObservationWrapper" {
        +observation(obs)
    }
    
    class "ActionWrapper" {
        +action(action)
        +reverse_action(action)
    }
    
    class "RewardWrapper" {
        +reward(reward)
    }
    
    "Env[ObsType, ActType]" <|-- "Wrapper"
    "Wrapper" <|-- "ObservationWrapper"
    "Wrapper" <|-- "ActionWrapper"
    "Wrapper" <|-- "RewardWrapper"
```

Sources: [gym/core.py:35-209](), [gym/core.py:213-347](), [gym/core.py:349-389](), [gym/core.py:392-423](), [gym/core.py:426-468]()

## Environment Interface

The `Env` class is the foundational interface that all Gym environments must implement. It encapsulates an environment with arbitrary dynamics, which can be partially or fully observed.

### Key Methods

- **`step(action)`** - Takes an action and returns the next state, reward, termination and truncation flags, and additional info
- **`reset(seed=None, options=None)`** - Resets the environment to an initial state
- **`render()`** - Renders the environment (if applicable)
- **`close()`** - Performs cleanup when the environment is no longer needed

### Key Attributes

- **`action_space`** - Defines the structure of valid actions
- **`observation_space`** - Defines the structure of valid observations
- **`reward_range`** - Specifies the minimum and maximum possible rewards
- **`metadata`** - Contains environment metadata (e.g., render modes)

```mermaid
sequenceDiagram
    participant "Agent" as agent
    participant "Env" as env
    
    agent->>env: reset(seed=42)
    env-->>agent: observation, info
    
    loop Until terminated or truncated
        agent->>env: step(action)
        env-->>agent: observation, reward, terminated, truncated, info
    end
    
    agent->>env: close()
```

Sources: [gym/core.py:35-209]()

## Wrapper System

The Wrapper System allows for modifying environment behavior through composition rather than inheritance. All wrappers inherit from the base `Wrapper` class, which acts as a transparent proxy to the wrapped environment.

### Key Wrapper Types

1. **`ObservationWrapper`** - Modifies observations returned by the environment
2. **`ActionWrapper`** - Modifies actions before they're passed to the environment
3. **`RewardWrapper`** - Modifies rewards returned by the environment

```mermaid
flowchart TD
    subgraph "Wrapper Architecture"
        Agent["Agent"] --> Wrapper1["ActionWrapper"]
        Wrapper1 --> Wrapper2["ObservationWrapper"]
        Wrapper2 --> Wrapper3["RewardWrapper"]
        Wrapper3 --> BaseEnv["Base Environment"]
        
        BaseEnv -- "obs, reward, terminated, truncated, info" --> Wrapper3
        Wrapper3 -- "modified reward" --> Wrapper2
        Wrapper2 -- "modified observation" --> Wrapper1
        Wrapper1 --> Agent
        
        Agent -- "action" --> Wrapper1
        Wrapper1 -- "modified action" --> Wrapper2
        Wrapper2 --> Wrapper3
        Wrapper3 --> BaseEnv
    end
```

Sources: [gym/core.py:213-468]()

## Environment Registration and Creation

Gym uses a registry system to manage environment specifications and create environment instances. This allows environments to be created using a simple string identifier.

### Registration Process

Environments are registered with a unique ID using `gym.register()`, which creates an `EnvSpec` entry in the global registry. This specification includes details like the environment entry point, default parameters, and wrapper configurations.

### Environment Creation Flow

The `gym.make()` function creates environment instances based on registered specifications. It applies default wrappers, handles versioning, and ensures proper initialization.

```mermaid
flowchart TD
    subgraph "Environment Creation"
        Make["gym.make('EnvID')"] --> Registry["registry lookup"]
        Registry --> EnvSpec["EnvSpec"]
        EnvSpec --> Creator["env_creator"]
        Creator --> BaseEnv["base environment"]
        
        BaseEnv --> Wrappers["apply wrappers"]
        Wrappers --> Final["final wrapped environment"]
        
        subgraph "Applied Wrappers"
            W1["PassiveEnvChecker"]
            W2["OrderEnforcing"]
            W3["TimeLimit"]
            W4["AutoReset"]
            W5["HumanRendering"]
        end
        
        Wrappers --- W1
        Wrappers --- W2
        Wrappers --- W3
        Wrappers --- W4
        Wrappers --- W5
    end
```

Sources: [gym/envs/registration.py:117-161](), [gym/envs/registration.py:434-499](), [gym/envs/registration.py:502-691]()

## Example Usage

Here's a simple example showing how to use the Core API to create and interact with an environment:

```python
import gym

# Create an environment
env = gym.make('CartPole-v1')

# Initialize the environment
observation, info = env.reset(seed=42)

# Run one episode
terminated = truncated = False
while not (terminated or truncated):
    # Take a random action
    action = env.action_space.sample()
    
    # Step the environment
    observation, reward, terminated, truncated, info = env.step(action)

# Clean up
env.close()
```

Sources: [gym/core.py:86-115](), [gym/core.py:117-152](), [gym/envs/registration.py:502-691]()

## Type Variables

The Core API uses generic type variables to provide type hints for observations and actions:

- **`ObsType`** - Type of observations returned by the environment
- **`ActType`** - Type of actions accepted by the environment
- **`RenderFrame`** - Type of frames returned by render method

This allows for type checking when using specific environments with known observation and action types.

Sources: [gym/core.py:30-32]()

## Environment Properties

Environments and wrappers define several properties that provide access to important attributes:

- **`unwrapped`** - Returns the base non-wrapped environment
- **`np_random`** - Provides access to the environment's random number generator
- **`observation_space`** - Defines the structure of valid observations
- **`action_space`** - Defines the structure of valid actions
- **`reward_range`** - Specifies the minimum and maximum possible rewards
- **`metadata`** - Contains environment metadata

```mermaid
flowchart LR
    subgraph "Environment Property Delegation"
        Agent["Agent Code"] --> Wrapper["Wrapped Environment"]
        Wrapper --> BaseEnv["Base Environment"]
        
        Agent -- "env.action_space" --> Wrapper
        Wrapper -- "delegated if not overridden" --> BaseEnv
        BaseEnv -- "action_space" --> Agent
        
        Agent -- "env.unwrapped" --> Wrapper
        Wrapper -- "env.unwrapped" --> BaseEnv
        BaseEnv -- "returns self" --> Agent
    end
```

Sources: [gym/core.py:186-193](), [gym/core.py:253-277](), [gym/core.py:287-315](), [gym/core.py:344-346]()

## Common Implementation Patterns

When implementing a custom environment using the Core API, certain patterns should be followed:

1. **Defining Spaces**: All environments must define `observation_space` and `action_space`
2. **Implementing Core Methods**: Must implement `step()`, `reset()`, and should override `render()` and `close()` if needed
3. **Reset Seeding**: `reset()` should handle seeding the environment's random number generator
4. **Proper Termination**: `step()` should return appropriate termination and truncation signals

Sources: [gym/core.py:35-209](), [tests/test_core.py:9-64]()

---

# Page: Env Class

# Env Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/__init__.py](gym/__init__.py)
- [gym/core.py](gym/core.py)
- [gym/envs/registration.py](gym/envs/registration.py)
- [tests/test_core.py](tests/test_core.py)

</details>



The `Env` class is the fundamental base class for all environments in OpenAI Gym. It defines the core API that all environments must implement, establishing a standardized interface for reinforcement learning algorithms to interact with diverse environments. This page documents the `Env` class's purpose, attributes, methods, and implementation patterns.

For information about extending environment functionality using wrappers, see [Wrapper System](#2.2). For details about observation and action spaces, see [Spaces](#2.3).

## Overview

The `Env` class provides an abstraction that encapsulates an environment with arbitrary dynamics, which can be partially or fully observed. It defines a consistent interface that allows reinforcement learning agents to interact with environments through standardized methods, regardless of the environment's underlying implementation.

```mermaid
classDiagram
    class "Env[ObsType, ActType]" {
        +observation_space: Space
        +action_space: Space
        +metadata: Dict
        +render_mode: Optional[str]
        +reward_range: Tuple
        +spec: EnvSpec
        +np_random: Generator
        +step(action) → obs, reward, terminated, truncated, info
        +reset(seed, options) → obs, info
        +render() → RenderFrame
        +close()
        +unwrapped: Env
    }
    
    "Env[ObsType, ActType]" <|-- "ClassicControlEnv"
    "Env[ObsType, ActType]" <|-- "Box2DEnv"
    "Env[ObsType, ActType]" <|-- "MuJoCoEnv"
    "Env[ObsType, ActType]" <|-- "ToyTextEnv"
    "Env[ObsType, ActType]" <|-- "Wrapper"
    
    "Wrapper" <|-- "ObservationWrapper"
    "Wrapper" <|-- "ActionWrapper"
    "Wrapper" <|-- "RewardWrapper"
```

**Diagram: Env Class Inheritance Hierarchy**

Sources: [gym/core.py:35-210](gym/core.py), [gym/core.py:213-347](gym/core.py)

## Core Attributes

The `Env` class defines several essential attributes that must be set by all environment implementations:

| Attribute | Type | Description |
|-----------|------|-------------|
| `action_space` | `spaces.Space[ActType]` | Defines the structure and valid values for actions |
| `observation_space` | `spaces.Space[ObsType]` | Defines the structure and valid values for observations |
| `reward_range` | `Tuple[float, float]` | Specifies min and max possible rewards (default: `-inf` to `+inf`) |
| `metadata` | `Dict[str, Any]` | Contains environment metadata, including render modes |
| `render_mode` | `Optional[str]` | Specifies the current rendering mode |
| `spec` | `EnvSpec` | Contains information used to initialize the environment |

Sources: [gym/core.py:60-74](gym/core.py)

## Random Number Generation

The `Env` class includes a property for random number generation that is used for stochastic environments:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment as "Env instance"
    participant "np_random" as "np_random property"
    
    Agent->>Environment: reset(seed=42)
    Environment->>Environment: Initialize random generator
    Environment->>Environment: Set internal state
    Environment->>Agent: initial observation, info
    
    Agent->>Environment: step(action)
    Environment->>>"np_random": Generate random values
    "np_random"->>>Environment: Random values
    Environment->>Environment: Update state
    Environment->>Agent: observation, reward, terminated, truncated, info
```

**Diagram: Random Number Generation Flow**

Sources: [gym/core.py:75-84](gym/core.py)

## Core Methods

The `Env` class defines four primary methods that all environments must implement:

### step(action)

The `step` method advances the environment one timestep, taking an action and returning the next state.

```python
def step(self, action: ActType) -> Tuple[ObsType, float, bool, bool, dict]:
    """Run one timestep of the environment's dynamics."""
    raise NotImplementedError
```

**Return Values:**
- `observation`: The environment state (conforms to `observation_space`)
- `reward`: The amount of reward from the previous action (float)
- `terminated`: Whether a terminal state is reached (boolean)
- `truncated`: Whether the episode is truncated due to external factors like time limits (boolean)
- `info`: Additional information for debugging or monitoring (dictionary)

Sources: [gym/core.py:86-115](gym/core.py)

### reset(seed=None, options=None)

The `reset` method reinitializes the environment to a starting state.

```python
def reset(self, *, seed: Optional[int] = None, options: Optional[dict] = None) -> Tuple[ObsType, dict]:
    """Resets the environment to an initial state."""
    # Initialize RNG if seed is provided
    if seed is not None:
        self._np_random, seed = seeding.np_random(seed)
```

**Parameters:**
- `seed`: Optional integer to seed the RNG
- `options`: Optional dictionary with additional reset options

**Return Values:**
- `observation`: Initial observation (conforms to `observation_space`)
- `info`: Additional information dictionary

Sources: [gym/core.py:117-152](gym/core.py)

### render()

The `render` method visualizes the current environment state.

```python
def render(self) -> Optional[Union[RenderFrame, List[RenderFrame]]]:
    """Compute the render frames as specified by render_mode attribute."""
    raise NotImplementedError
```

**Supported Render Modes:**
- `None`: No rendering (default)
- `human`: Display for human viewing (returns None)
- `rgb_array`: Return a single frame as an RGB array
- `rgb_array_list`: Return a list of frames
- `ansi`: Return terminal-compatible text representation

Sources: [gym/core.py:153-176](gym/core.py)

### close()

The `close` method performs cleanup when the environment is no longer needed.

```python
def close(self):
    """Override close in your subclass to perform any necessary cleanup."""
    pass
```

Sources: [gym/core.py:178-184](gym/core.py)

## Additional Methods

### unwrapped

The `unwrapped` property returns the base non-wrapped environment.

```python
@property
def unwrapped(self) -> "Env":
    """Returns the base non-wrapped gym.Env instance."""
    return self
```

Sources: [gym/core.py:186-193](gym/core.py)

## Type Parameters

The `Env` class uses Python's generic typing to provide type hints for observations and actions:

```python
ObsType = TypeVar("ObsType")  # Observation type
ActType = TypeVar("ActType")   # Action type
RenderFrame = TypeVar("RenderFrame")  # Render frame type

class Env(Generic[ObsType, ActType]):
    # ...
```

This allows for type checking and better IDE integration when developing environments and agents.

Sources: [gym/core.py:30-35](gym/core.py)

## Environment Creation Flow

The `Env` class is part of a larger environment creation flow through the `gym.make()` function:

```mermaid
flowchart TD
    A["User Code"] -->|"gym.make('EnvID')"| B["make()"]
    B -->|"Lookup EnvSpec"| C["registry"]
    C -->|"Return EnvSpec"| B
    B -->|"Create Environment"| D["Env Constructor"]
    D -->|"Return Env Instance"| E["Apply Wrappers"]
    E -->|"Return Wrapped Env"| A
    
    F["Environment Developers"] -->|"register(id, entry_point)"| G["register()"]
    G -->|"Store EnvSpec"| C
    
    subgraph "Applied Wrappers"
        W1["TimeLimit"]
        W2["OrderEnforcing"]
        W3["PassiveEnvChecker"]
        W4["AutoReset"]
        W5["HumanRendering"]
    end
    
    E --> W1 --> W2 --> W3 --> W4 --> W5 --> A
```

**Diagram: Environment Creation Flow**

Sources: [gym/envs/registration.py:502-690](gym/envs/registration.py)

## Implementing a Custom Environment

When implementing a custom environment, you must:

1. Subclass `Env`
2. Define `observation_space` and `action_space`
3. Implement `step`, `reset`, and optionally `render` and `close`

Minimal example structure:

```python
class CustomEnv(gym.Env):
    metadata = {'render_modes': ['human', 'rgb_array'], 'render_fps': 30}
    
    def __init__(self, render_mode=None):
        self.observation_space = spaces.Box(low=0, high=255, shape=(64, 64, 3), dtype=np.uint8)
        self.action_space = spaces.Discrete(4)
        self.render_mode = render_mode
        
    def step(self, action):
        # Implement environment dynamics
        observation = ...
        reward = ...
        terminated = ...
        truncated = ...
        info = {}
        return observation, reward, terminated, truncated, info
        
    def reset(self, seed=None, options=None):
        # Reset environment state
        super().reset(seed=seed)  # Important: Reset RNG
        observation = ...
        info = {}
        return observation, info
        
    def render(self):
        # Implement rendering based on render_mode
        if self.render_mode == 'rgb_array':
            return np.array(...)
        elif self.render_mode == 'human':
            # Display to screen
            ...
            
    def close(self):
        # Clean up resources
        if hasattr(self, 'screen'):
            # Close display, etc.
            ...
```

## Best Practices

When working with the `Env` class:

1. **Always call `super().reset(seed=seed)` in your `reset` method** to properly initialize the random number generator
2. **Set appropriate values for `observation_space` and `action_space`** to enable compatibility with RL algorithms
3. **Use proper termination conditions** - `terminated` for episode completion and `truncated` for external truncation
4. **Return informative `info` dictionaries** to aid debugging and evaluation
5. **Document supported render modes** in the `metadata` dictionary
6. **Implement proper cleanup** in the `close` method to prevent resource leaks

## Environment Spec and Registration

Environments are registered with the Gym registry through the `register` function, which creates an `EnvSpec` object containing environment metadata:

```python
register(
    id='CustomEnv-v0',
    entry_point='my_module:CustomEnv',
    max_episode_steps=1000,
    reward_threshold=100.0,
)
```

The `EnvSpec` is then attached to the environment instance during creation via `gym.make()`.

Sources: [gym/envs/registration.py:434-499](gym/envs/registration.py), [gym/envs/registration.py:117-156](gym/envs/registration.py)

## Environment Wrappers

The `Env` class can be extended using wrappers that modify its behavior:

| Wrapper Type | Purpose |
|--------------|---------|
| `ObservationWrapper` | Modify observations returned by the environment |
| `ActionWrapper` | Modify actions before they're passed to the environment |
| `RewardWrapper` | Modify rewards returned by the environment |

See [Wrapper System](#2.2) for more details on wrappers.

Sources: [gym/core.py:213-469](gym/core.py)

## Conclusion

The `Env` class is the foundation of OpenAI Gym's design, providing a consistent interface for reinforcement learning environments. By standardizing environment interactions, it enables algorithm development that works across a wide range of problems without modification. Understanding the `Env` class is essential for using existing environments, creating custom environments, and developing wrappers to extend environment functionality.

---

# Page: Wrapper System

# Wrapper System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/core.py](gym/core.py)
- [gym/envs/registration.py](gym/envs/registration.py)
- [gym/wrappers/README.md](gym/wrappers/README.md)
- [gym/wrappers/__init__.py](gym/wrappers/__init__.py)
- [gym/wrappers/clip_action.py](gym/wrappers/clip_action.py)
- [gym/wrappers/filter_observation.py](gym/wrappers/filter_observation.py)
- [gym/wrappers/flatten_observation.py](gym/wrappers/flatten_observation.py)
- [gym/wrappers/frame_stack.py](gym/wrappers/frame_stack.py)
- [gym/wrappers/gray_scale_observation.py](gym/wrappers/gray_scale_observation.py)
- [gym/wrappers/monitoring/video_recorder.py](gym/wrappers/monitoring/video_recorder.py)
- [gym/wrappers/pixel_observation.py](gym/wrappers/pixel_observation.py)
- [gym/wrappers/record_episode_statistics.py](gym/wrappers/record_episode_statistics.py)
- [gym/wrappers/record_video.py](gym/wrappers/record_video.py)
- [gym/wrappers/rescale_action.py](gym/wrappers/rescale_action.py)
- [gym/wrappers/resize_observation.py](gym/wrappers/resize_observation.py)
- [gym/wrappers/time_aware_observation.py](gym/wrappers/time_aware_observation.py)
- [gym/wrappers/time_limit.py](gym/wrappers/time_limit.py)
- [tests/test_core.py](tests/test_core.py)

</details>



The Wrapper System in OpenAI Gym provides a modular way to modify environment behavior through composition rather than inheritance. Wrappers enable functionality like preprocessing observations, transforming actions, recording videos, and more without modifying the underlying environment code. This page documents the core wrapper architecture and how to use it effectively.

For information about specific space types used in observations and actions, see [Spaces](#2.3).

## Core Wrapper Architecture

The wrapper system is built around the concept of encapsulating an environment and intercepting method calls while preserving the environment interface. This allows for stacking multiple wrappers to add different modifications.

```mermaid
classDiagram
    class Env {
        +observation_space
        +action_space
        +step(action)
        +reset(seed, options)
        +render()
        +close()
    }
    
    class Wrapper {
        +env: Env
        +step(action)
        +reset(seed, options)
        +render()
        +unwrapped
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
    
    Env <|-- Wrapper
    Wrapper <|-- ObservationWrapper
    Wrapper <|-- ActionWrapper
    Wrapper <|-- RewardWrapper
```

**Base Wrapper Classes Hierarchy**

Sources: [gym/core.py:213-465]()

### Wrapper Base Class

The `Wrapper` class serves as the foundation for all wrappers. It:

1. Contains a reference to the wrapped environment (`self.env`)
2. Delegates all method calls to the wrapped environment
3. Provides access to the underlying, non-wrapped environment via `unwrapped`
4. Forwards properties like `action_space`, `observation_space`, etc.

```python
# Example of using a wrapper
env = gym.make('CartPole-v1')
env = SomeWrapper(env)
```

Sources: [gym/core.py:213-347]()

### Specialized Wrapper Types

OpenAI Gym provides three specialized wrapper types for common modifications:

1. **ObservationWrapper**: Modifies observations returned by the environment
   ```python
   def observation(self, observation):
       # Transform the observation here
       return modified_observation
   ```

2. **ActionWrapper**: Transforms actions before passing them to the environment
   ```python
   def action(self, action):
       # Transform the action here
       return modified_action
   ```

3. **RewardWrapper**: Alters the reward signal
   ```python
   def reward(self, reward):
       # Transform the reward here
       return modified_reward
   ```

These specialized wrappers handle the method interception and delegation patterns for you, so you only need to implement the specific transformation function.

Sources: [gym/core.py:349-423](), [gym/core.py:426-468](), [gym/core.py:392-423]()

## Wrapper Stack Flow

Wrappers can be stacked to apply multiple modifications. Understanding the flow of method calls through the wrapper stack is essential.

```mermaid
sequenceDiagram
    participant Client
    participant Wrapper1
    participant Wrapper2
    participant BaseEnv
    
    Client->>Wrapper1: step(action)
    Wrapper1->>Wrapper2: step(modified_action)
    Wrapper2->>BaseEnv: step(further_modified_action)
    BaseEnv-->>Wrapper2: observation, reward, terminated, truncated, info
    Wrapper2-->>Wrapper1: modified_observation, modified_reward, terminated, truncated, info
    Wrapper1-->>Client: further_modified_observation, further_modified_reward, terminated, truncated, info
```

**Method Call Flow Through Wrapper Stack**

The wrapper stack operates with these key principles:

1. **Order matters**: Wrappers are applied inside-out - the last wrapper you apply is the first to process the action and the last to process the observation/reward.
2. **Delegation chain**: Each wrapper delegates to the next wrapper or eventually to the base environment.
3. **Transparent API**: The wrapped environment exposes the same interface as the base environment.

Sources: [gym/core.py:317-319](), [gym/core.py:321-323](), [gym/core.py:377-385](), [gym/core.py:416-419](), [gym/core.py:458-460]()

## Common Wrappers

Gym provides many built-in wrappers for common use cases:

| Wrapper | Purpose |
|---------|---------|
| `TimeLimit` | Limits maximum steps per episode |
| `RecordVideo` | Records videos of agent interactions |
| `FrameStack` | Stacks consecutive frames as a single observation |
| `ClipAction` | Clips actions to valid ranges |
| `RescaleAction` | Rescales action space to a new range |
| `ResizeObservation` | Resizes image observations |
| `GrayScaleObservation` | Converts RGB observations to grayscale |
| `FlattenObservation` | Flattens structured observations |
| `NormalizeObservation` | Normalizes observations to mean 0, std 1 |
| `FilterObservation` | Filters observations in dictionary spaces |
| `PixelObservation` | Augments observations with rendered pixels |
| `TransformObservation` | Applies arbitrary transformations |
| `RecordEpisodeStatistics` | Records episode rewards and lengths |

Sources: [gym/wrappers/__init__.py:1-23](), [gym/wrappers/time_limit.py:7-68](), [gym/wrappers/record_video.py:27-211](), [gym/wrappers/frame_stack.py:100-190]()

### Automatic Wrappers in gym.make()

When creating environments with `gym.make()`, Gym automatically applies certain wrappers:

```mermaid
flowchart LR
    A["gym.make('EnvId')"] --> B["Environment Class"]
    B --> C["TimeLimit"]
    C --> D["OrderEnforcing"]
    D --> E["PassiveEnvChecker"]
    E --> F["AutoReset"]
    F --> G["HumanRendering"]
    G --> H["Final Wrapped Environment"]
```

**Automatic Wrapper Application in gym.make()**

These wrappers are applied conditionally based on the environment specification and parameters passed to `gym.make()`.

Sources: [gym/envs/registration.py:502-691](), [gym/envs/registration.py:675-689]()

## Using Wrappers

Wrappers are applied by instantiating the wrapper with the environment as an argument:

```python
import gym
from gym.wrappers import TimeLimit, RecordVideo

# Create base environment
env = gym.make('CartPole-v1')

# Apply wrappers
env = TimeLimit(env, max_episode_steps=500)  # Override default episode length
env = RecordVideo(env, video_folder='videos')  # Record videos
```

The environment API remains unchanged after applying wrappers:

```python
# Use the wrapped environment normally
observation, info = env.reset()
while True:
    action = policy(observation)  # Your agent here
    observation, reward, terminated, truncated, info = env.step(action)
    if terminated or truncated:
        observation, info = env.reset()
```

Sources: [gym/wrappers/README.md:1-26]()

### Wrapper Stacking Patterns

Multiple wrappers can be stacked to achieve complex modifications:

```mermaid
graph TD
    subgraph "Wrapper Stack"
        BaseEnv["Base Environment"]
        PreprocessWrapper["Preprocessing\n(ResizeObservation, GrayScale)"]
        FrameStackWrapper["FrameStack"]
        RewardWrapper["ClipReward"]
        MonitorWrapper["RecordEpisodeStatistics"]
    end
    
    BaseEnv --> PreprocessWrapper
    PreprocessWrapper --> FrameStackWrapper
    FrameStackWrapper --> RewardWrapper
    RewardWrapper --> MonitorWrapper
    MonitorWrapper --> Agent["Agent"]
    
    style BaseEnv fill:#f9f9f9,stroke:#333
    style PreprocessWrapper fill:#f9f9f9,stroke:#333
    style FrameStackWrapper fill:#f9f9f9,stroke:#333
    style RewardWrapper fill:#f9f9f9,stroke:#333
    style MonitorWrapper fill:#f9f9f9,stroke:#333
    style Agent fill:#f9f9f9,stroke:#333
```

**Common Wrapper Stacking Pattern**

The order of wrapper application is important:
- Observation preprocessing wrappers should generally be applied first
- Frame stacking (if used) typically comes after preprocessing
- Monitoring wrappers are usually applied last

Sources: [gym/wrappers/__init__.py:1-23](), [gym/wrappers/README.md:1-26]()

## Creating Custom Wrappers

To create a custom wrapper, subclass one of the wrapper base classes and implement the relevant methods:

```python
class MyObservationWrapper(gym.ObservationWrapper):
    def __init__(self, env):
        super().__init__(env)
        # Potentially update self.observation_space if needed
    
    def observation(self, observation):
        # Transform the observation
        return modified_observation
```

Best practices for creating wrappers:
1. Always call `super().__init__(env)` in your constructor
2. Update observation/action spaces if your wrapper changes the format
3. Ensure your wrapper preserves the environment API
4. Access inner environment with `self.env` or `self.unwrapped` when needed
5. Implement `close()` if your wrapper allocates resources

Sources: [gym/core.py:213-347](), [gym/wrappers/README.md:18-26]()

## Example Wrappers In Detail

### TimeLimit Wrapper

The `TimeLimit` wrapper enforces a maximum number of steps per episode:

```python
class TimeLimit(gym.Wrapper):
    def __init__(self, env, max_episode_steps=None):
        super().__init__(env)
        self._max_episode_steps = max_episode_steps
        self._elapsed_steps = None
        
    def step(self, action):
        observation, reward, terminated, truncated, info = self.env.step(action)
        self._elapsed_steps += 1
        if self._elapsed_steps >= self._max_episode_steps:
            truncated = True
        return observation, reward, terminated, truncated, info
        
    def reset(self, **kwargs):
        self._elapsed_steps = 0
        return self.env.reset(**kwargs)
```

This wrapper is automatically applied when environments have a `max_episode_steps` in their specification.

Sources: [gym/wrappers/time_limit.py:7-68]()

### RecordVideo Wrapper

The `RecordVideo` wrapper captures videos of episodes:

```python
# Usage example
env = gym.make('CartPole-v1', render_mode="rgb_array")
env = RecordVideo(
    env, 
    video_folder="/path/to/videos",
    episode_trigger=lambda episode_id: episode_id % 10 == 0  # Record every 10th episode
)
```

The wrapper uses triggers to determine when to start recording and automatically closes video files when episodes end.

Sources: [gym/wrappers/record_video.py:27-211](), [gym/wrappers/monitoring/video_recorder.py:11-178]()

### FrameStack Wrapper

The `FrameStack` wrapper combines consecutive observations:

```python
# Stack 4 frames for games where motion is important
env = gym.make('Breakout-v0')
env = FrameStack(env, 4)

# The observation becomes a "stack" of 4 frames
observation, info = env.reset()
print(observation.shape)  # (4, 210, 160, 3) - 4 frames stacked
```

This is particularly useful for environments where a single observation doesn't contain information about motion or velocity.

Sources: [gym/wrappers/frame_stack.py:100-190]()

## Performance Considerations

1. **Memory Usage**: Some wrappers like `FrameStack` can increase memory usage significantly. The `LazyFrames` implementation helps mitigate this by only storing frames once.

2. **Computational Overhead**: Image processing wrappers like `ResizeObservation` or `GrayScaleObservation` add computational overhead. Consider the performance requirements of your application.

3. **Wrapper Order**: The order of wrappers can affect performance. Apply computationally expensive transformations after dimensionality reduction when possible.

Sources: [gym/wrappers/frame_stack.py:12-97](), [gym/wrappers/resize_observation.py:11-72]()

## Advanced Topics

### Accessing the Unwrapped Environment

Sometimes you need to access the original environment without the wrappers:

```python
wrapped_env = gym.make('CartPole-v1')
# wrapped_env might have multiple wrappers applied

# Access the original environment
original_env = wrapped_env.unwrapped
```

The `unwrapped` property traverses the entire wrapper stack to get the base environment.

Sources: [gym/core.py:186-193](), [gym/core.py:343-346]()

### Wrapper Method Forwarding

Wrappers forward property access to the wrapped environment using Python's `__getattr__` mechanism:

```python
def __getattr__(self, name):
    if name.startswith("_"):
        raise AttributeError(f"accessing private attribute '{name}' is prohibited")
    return getattr(self.env, name)
```

This allows wrappers to be transparent, giving access to the wrapped environment's properties and methods unless explicitly overridden.

Sources: [gym/core.py:237-241]()

### Automatic Wrappers in `gym.make()`

The `gym.make()` function automatically applies several wrappers based on environment configuration:

1. `PassiveEnvChecker`: Validates environment implementation
2. `OrderEnforcing`: Ensures methods are called in the correct order
3. `TimeLimit`: Applies step limits if specified in the environment
4. `AutoResetWrapper`: Optional wrapper to automatically reset at episode end
5. `HumanRendering`: Applies human rendering if needed

These wrappers ensure that environments behave consistently, following the Gym API contract.

Sources: [gym/envs/registration.py:502-691](), [gym/envs/registration.py:675-689]()

## Summary

The Wrapper System is a powerful feature of OpenAI Gym that enables modular, composable modifications to environments. By understanding the wrapper architecture and the available built-in wrappers, you can efficiently preprocess environments for your reinforcement learning tasks without modifying the underlying environment code.

---

# Page: Spaces

# Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/envs/toy_text/utils.py](gym/envs/toy_text/utils.py)
- [gym/spaces/__init__.py](gym/spaces/__init__.py)
- [gym/spaces/box.py](gym/spaces/box.py)
- [gym/spaces/dict.py](gym/spaces/dict.py)
- [gym/spaces/discrete.py](gym/spaces/discrete.py)
- [gym/spaces/graph.py](gym/spaces/graph.py)
- [gym/spaces/multi_binary.py](gym/spaces/multi_binary.py)
- [gym/spaces/multi_discrete.py](gym/spaces/multi_discrete.py)
- [gym/spaces/space.py](gym/spaces/space.py)
- [gym/spaces/tuple.py](gym/spaces/tuple.py)
- [gym/spaces/utils.py](gym/spaces/utils.py)
- [gym/utils/seeding.py](gym/utils/seeding.py)
- [tests/spaces/test_spaces.py](tests/spaces/test_spaces.py)
- [tests/spaces/test_utils.py](tests/spaces/test_utils.py)

</details>



Spaces in OpenAI Gym define the format and structure of valid observations and actions in environments. They are a fundamental component of the Gym architecture, serving as the interface contract between environments and agents. This document covers the various space types, their properties, and common operations.

For information about the overall Gym system, see [Overview](#1). For details on implementing custom environments with specific spaces, see [Creating Custom Environments](#5.1).

## Core Concepts

Spaces serve multiple important purposes in Gym:

1. They clearly define the environment interface, specifying action and observation formats
2. They provide structured data handling for complex information (like images, dictionaries, etc.)
3. They offer sampling methods for exploration and debugging
4. They support serialization/deserialization for saving and loading
5. They enforce type and range constraints on interactions

## Space Hierarchy

The `Space` class is an abstract base class that all specific space implementations inherit from. This establishes a common interface while allowing specialized behavior.

```mermaid
classDiagram
    class Space {
        +shape: Optional[Tuple[int]]
        +dtype: np.dtype
        +sample()
        +contains(x): bool
        +seed(seed)
        +is_np_flattenable
    }
    
    class Box {
        +low: np.ndarray
        +high: np.ndarray
    }
    
    class Discrete {
        +n: int
        +start: int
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
    
    class Graph {
        +node_space: Space
        +edge_space: Space
    }
    
    class Text {
        +character_set: str
        +min_length: int
        +max_length: int
    }
    
    Space <|-- Box
    Space <|-- Discrete
    Space <|-- MultiDiscrete
    Space <|-- MultiBinary
    Space <|-- Tuple
    Space <|-- Dict
    Space <|-- Graph
    Space <|-- Text
```

Sources: [gym/spaces/space.py:24-150](), [gym/spaces/__init__.py:1-39]()

## Basic Space Types

### Box

Box represents a continuous space of real values with specified bounds. It's typically used for continuous observations or actions, such as joint positions, velocities, or sensor readings.

```python
# Example usages
observation_space = Box(low=-1.0, high=1.0, shape=(3,), dtype=np.float32)  # 3D vector with values between -1 and 1
action_space = Box(low=np.array([-1.0, 0.0]), high=np.array([1.0, 1.0]))  # 2D vector with different bounds per dimension
```

Key properties:
- `low`: Lower bounds for each dimension
- `high`: Upper bounds for each dimension
- `shape`: Dimensions of the space
- `dtype`: Data type (usually float32 for continuous spaces)

Box spaces can have any number of dimensions, and each dimension can have its own bounds.

Sources: [gym/spaces/box.py:33-339]()

### Discrete

Discrete represents a finite set of possible values, typically integers. This is often used for environments with a fixed number of distinct actions.

```python
# Example usages
action_space = Discrete(4)  # Represents values {0, 1, 2, 3}
action_space = Discrete(3, start=1)  # Represents values {1, 2, 3}
```

Key properties:
- `n`: Number of possible values
- `start`: Starting value (default is 0)

Sources: [gym/spaces/discrete.py:9-127]()

### MultiDiscrete

MultiDiscrete represents the cartesian product of multiple discrete spaces, useful for representing controllers or other systems with multiple independent components.

```python
# Example usage
action_space = MultiDiscrete([3, 2, 2])  # {0,1,2} × {0,1} × {0,1}
```

Key properties:
- `nvec`: An array where each value specifies the number of categories in each subspace

Common applications include game controllers where different buttons/axes can be represented individually:
1. Direction pad: Discrete 5 - NOOP[0], UP[1], RIGHT[2], DOWN[3], LEFT[4]
2. Button A: Discrete 2 - NOOP[0], Pressed[1]
3. Button B: Discrete 2 - NOOP[0], Pressed[1]

Sources: [gym/spaces/multi_discrete.py:11-176]()

### MultiBinary

MultiBinary is a specialized space for binary arrays, representing collections of binary (0/1) values.

```python
# Example usages
obs_space = MultiBinary(8)  # 8 binary values in a 1D array
obs_space = MultiBinary([2, 3])  # 2×3 binary matrix
```

Key properties:
- `n`: Shape of the binary array (can be an integer for 1D arrays or a tuple for multi-dimensional arrays)

Sources: [gym/spaces/multi_binary.py:9-119]()

## Composite Space Types

### Dict

Dict represents a dictionary of spaces, allowing for structured, named access to subspaces. This is useful for complex observations with distinct components.

```python
# Example usages
obs_space = Dict({
    "position": Box(-1, 1, shape=(2,)),
    "velocity": Box(-10, 10, shape=(2,)),
    "sensor_data": MultiBinary(10)
})
```

Key properties:
- `spaces`: A dictionary mapping names to Space instances

Dict spaces can include any combination of space types, including other Dict spaces for hierarchical structures.

Sources: [gym/spaces/dict.py:15-246]()

### Tuple

Tuple represents an ordered collection of spaces, where each element can have a different space type.

```python
# Example usage
obs_space = Tuple((Discrete(3), Box(-1, 1, shape=(2,))))
```

Key properties:
- `spaces`: A list/tuple of Space instances

Sources: [gym/spaces/tuple.py:13-163]()

### Graph

Graph represents structural data with nodes and edges, useful for environments where relationships between entities are important.

```python
# Example usage
obs_space = Graph(
    node_space=Box(-1, 1, shape=(3,)),
    edge_space=Discrete(5)
)
```

Key properties:
- `node_space`: Space describing node features
- `edge_space`: Space describing edge features (optional)

Samples from Graph spaces are `GraphInstance` objects with attributes:
- `nodes`: Feature vectors for each node
- `edges`: Feature vectors for each edge (if edge_space is not None)
- `edge_links`: Pairs of node indices indicating connections

Sources: [gym/spaces/graph.py:13-239]()

## How Spaces Define Environment Interfaces

Spaces are used in Gym environments to define the structure of both observations and actions, forming a clear contract between the environment and agents.

```mermaid
flowchart TD
    subgraph "Environment API"
        A[Environment] -->|"has"| O["observation_space: Space"]
        A -->|"has"| C["action_space: Space"]
        A -->|"returns observations matching"| O
        A -->|"accepts actions matching"| C
    end
    
    subgraph "Agent"
        P["Policy/Algorithm"]
    end
    
    P -->|"inputs"| O
    P -->|"outputs"| C
    
    subgraph "Sample Space Types"
        B1["Box\n(continuous values)"]
        D1["Discrete\n(categorical values)"]
        M1["MultiBinary\n(binary values)"]
        DC1["Dict\n(structured data)"]
    end
    
    O -.->|"examples"| B1
    O -.->|"examples"| DC1
    C -.->|"examples"| B1
    C -.->|"examples"| D1
```

Sources: [gym/spaces/space.py:24-48]()

## Space Operations

### Sampling

All spaces provide a `sample()` method that generates random valid members of the space. This is useful for exploration, testing, and initialization.

```mermaid
graph TD
    subgraph "Space.sample() Implementation"
        Box["Box.sample()"] -->|"Sampling Strategy"| BoxSample["Uniform sampling if bounded\nExponential sampling for semi-bounded\nNormal sampling if unbounded"]
        
        Discrete["Discrete.sample()"] -->|"Sampling Strategy"| DiscreteSample["Uniform selection from {start, start+1, ..., start+n-1}"]
        
        MultiD["MultiDiscrete.sample()"] -->|"Sampling Strategy"| MultiDSample["Independent uniform sampling for each dimension"]
        
        MultiB["MultiBinary.sample()"] -->|"Sampling Strategy"| MultiBSample["Independent fair coin toss (0/1) for each element"]
        
        DictS["Dict.sample()"] -->|"Sampling Strategy"| DictSample["Sample each subspace independently"]
        
        TupleS["Tuple.sample()"] -->|"Sampling Strategy"| TupleSample["Sample each subspace independently"]
        
        GraphS["Graph.sample()"] -->|"Sampling Strategy"| GraphSample["1. Sample num_nodes\n2. Sample node features\n3. Sample edge features and connections"]
    end
```

Each space implements sampling differently based on its structure:
- Box: Samples from uniform, exponential, or normal distributions depending on boundaries
- Discrete: Samples an integer uniformly from the range
- MultiDiscrete: Samples from each dimension independently
- MultiBinary: Sets each bit randomly with 50% probability
- Dict & Tuple: Samples each component space independently
- Graph: Samples nodes, edges, and connections to form a valid graph

Many spaces also support masked sampling, allowing you to restrict which values can be sampled.

Sources: [gym/spaces/box.py:171-222](), [gym/spaces/discrete.py:47-81](), [gym/spaces/multi_discrete.py:69-123](), [gym/spaces/multi_binary.py:58-91]()

### Checking Membership

The `contains()` method (or the `in` operator) checks if a value is a valid member of the space.

```python
# Example usage
action = env.action_space.sample()
if action in env.action_space:  # Uses the __contains__ method which calls contains()
    print("Valid action")
```

This is used internally by Gym to validate actions before passing them to environments.

Sources: [gym/spaces/space.py:108-114](), [gym/spaces/box.py:224-238](), [gym/spaces/discrete.py:83-94]()

## Space Utilities

Gym provides several utility functions to work with spaces:

### Flattening and Unflattening

The `flatten()` and `unflatten()` utilities convert between structured space elements and flat arrays, which is useful for neural network inputs.

```mermaid
graph TD
    subgraph "Flattening Process"
        StructuredData["Structured Data\n(Dict, Tuple, etc.)"] -->|"flatten()"| FlatArray["Flat Vector"]
        FlatArray -->|"unflatten()"| StructuredData
    end
    
    subgraph "Example"
        DictExample["Dict Space Sample\n{'position': [0.5, 1.0], 'velocity': [2.0], 'active': 1}"] 
        -->|"flatten()"| FlatExample["Flattened Array\n[0.5, 1.0, 2.0, 1]"]
        
        FlatExample -->|"unflatten()"| DictExample
    end
```

The `flatdim()` function returns the dimensionality of a flattened space, and `flatten_space()` converts a space to its flattened equivalent (usually a Box).

Sources: [gym/spaces/utils.py:29-450]()

### JSON Conversion

For storage or transmission, spaces provide `to_jsonable()` and `from_jsonable()` methods to convert samples to/from JSON-compatible data structures.

Sources: [gym/spaces/space.py:142-150](), [gym/spaces/box.py:240-246]()

## Common Space Usage Patterns

Here are typical usage patterns for spaces in Gym:

1. **Environment Definition**:
```python
# In your environment's __init__ method
self.observation_space = Box(low=0, high=255, shape=(64, 64, 3), dtype=np.uint8)
self.action_space = Discrete(4)
```

2. **Checking Action Validity**:
```python
def step(self, action):
    assert action in self.action_space, f"Invalid action: {action}"
    # Process action...
```

3. **Random Exploration**:
```python
for _ in range(episodes):
    obs = env.reset()
    done = False
    while not done:
        action = env.action_space.sample()  # Random exploration
        obs, reward, done, info = env.step(action)
```

4. **Working with Neural Networks**:
```python
# Flatten observation for a neural network
obs = env.reset()
flat_obs = flatten(env.observation_space, obs)

# Use in your neural network
action_logits = policy_network(flat_obs)

# Convert back to structured action if needed
structured_action = unflatten(env.action_space, action_logits)
```

5. **Serialization**:
```python
# Store experience
experiences = [env.observation_space.sample() for _ in range(10)]
json_data = env.observation_space.to_jsonable(experiences)

# Load experience
loaded_experiences = env.observation_space.from_jsonable(json_data)
```

Sources: [gym/spaces/space.py:24-48]()

## Space Implementation Details

Each space has specific configuration parameters and sampling behaviors. Here's a summary of key implementation details:

| Space Type | Key Parameters | Sample Distribution | Notes |
|------------|---------------|---------------------|-------|
| Box | low, high, shape, dtype | Uniform (bounded), Exponential (semi-bounded), Normal (unbounded) | Most flexible for continuous values |
| Discrete | n, start | Uniform integer selection | Simple integer values |
| MultiDiscrete | nvec | Independent uniform selection per dimension | Cartesian product of discrete spaces |
| MultiBinary | n | Independent 50/50 binary choice | Specialized for binary features |
| Dict | spaces (dict) | Independent sample of each subspace | Useful for structured observations |
| Tuple | spaces (list) | Independent sample of each subspace | Ordered collection of spaces |
| Graph | node_space, edge_space | Variable-sized graph structure | For relational/structural data |
| Text | character_set, min/max_length | Random strings from character set | For text/language environments |

Sources: [gym/spaces/box.py:33-68](), [gym/spaces/discrete.py:20-34](), [gym/spaces/multi_discrete.py:38-53](), [gym/spaces/multi_binary.py:26-46]()

## Example Space Configurations

This table provides common space configurations for different environment types:

| Environment Type | Observation Space | Action Space | Example |
|------------------|------------------|--------------|---------|
| Grid World | Discrete(n) or Dict | Discrete(4) | FrozenLake |
| Continuous Control | Box(low, high, shape) | Box(low, high, shape) | Pendulum |
| Robotic | Dict with Box components | Box or Dict | FetchReach |
| Atari | Box(0, 255, (210, 160, 3)) | Discrete(n) | Breakout |
| Text-based | Text | Discrete or Text | TextWorld |
| Multi-agent | Tuple or Dict | Tuple or Dict | MultiAgentParticleEnv |

Sources: [gym/spaces/__init__.py:1-11]()

---

# Page: Environment Types

# Environment Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/envs/__init__.py](gym/envs/__init__.py)
- [gym/wrappers/atari_preprocessing.py](gym/wrappers/atari_preprocessing.py)

</details>



## Purpose and Scope

This document provides an overview of the different categories of environments available in OpenAI Gym. It covers the core environment types included in the Gym library: Classic Control, Box2D, Toy Text, and MuJoCo. For each type, we explain its purpose, key characteristics, and the specific environments included in each category.

For detailed information about the base `Env` class that all environments inherit from, see [Env Class](#2.1). For information about how to create custom environments, see [Creating Custom Environments](#5.1).

## Environment Categories Overview

Gym provides several categories of pre-built environments, each serving different purposes and complexity levels. These environments are registered in the system and can be instantiated using the `gym.make()` function with the appropriate environment ID.

```mermaid
graph TD
    subgraph "Base Environment API"
        Env["gym.Env\n(Base Environment Class)"]
    end

    subgraph "Environment Types"
        ClassicControl["Classic Control\nEnvironments"]
        Box2D["Box2D\nEnvironments"]
        ToyText["Toy Text\nEnvironments"]
        MuJoCo["MuJoCo\nEnvironments"]
    end

    Env --> ClassicControl
    Env --> Box2D
    Env --> ToyText
    Env --> MuJoCo

    subgraph "Classic Control Examples"
        CartPole["CartPole-v1"]
        Pendulum["Pendulum-v1"]
        MountainCar["MountainCar-v0"]
        Acrobot["Acrobot-v1"]
    end

    subgraph "Box2D Examples"
        LunarLander["LunarLander-v2"]
        BipedalWalker["BipedalWalker-v3"]
        CarRacing["CarRacing-v2"]
    end

    subgraph "Toy Text Examples"
        FrozenLake["FrozenLake-v1"]
        Taxi["Taxi-v3"]
        Blackjack["Blackjack-v1"]
    end

    subgraph "MuJoCo Examples"
        Humanoid["Humanoid-v4"]
        HalfCheetah["HalfCheetah-v4"]
        Ant["Ant-v4"]
    end

    ClassicControl --> CartPole & Pendulum & MountainCar & Acrobot
    Box2D --> LunarLander & BipedalWalker & CarRacing
    ToyText --> FrozenLake & Taxi & Blackjack
    MuJoCo --> Humanoid & HalfCheetah & Ant
```

Sources: [gym/envs/__init__.py:1-320]()

## Environment Registration System

All environments in Gym are registered with the registration system, which maps environment IDs to their implementation classes. The registration system allows users to create any registered environment using `gym.make(env_id)`.

```mermaid
flowchart LR
    subgraph "Registration Process"
        register["register(id, entry_point, ...)"]
        registry["registry\n(Dictionary of EnvSpecs)"]
        make["gym.make(env_id)"]
        env["Instantiated Environment"]
    end

    register -->|"Adds EnvSpec"| registry
    make -->|"Looks up EnvSpec by ID"| registry
    registry -->|"Returns EnvSpec"| make
    make -->|"Instantiates environment class"| env
```

Sources: [gym/envs/__init__.py:1-5]()

## Classic Control Environments

Classic Control environments implement fundamental control problems from the control theory literature. These environments are relatively simple with low-dimensional observation spaces, making them ideal for testing and benchmarking reinforcement learning algorithms.

| Environment ID | Description | Max Steps | Reward Threshold |
|---------------|-------------|-----------|------------------|
| CartPole-v1 | Balance a pole on a cart | 500 | 475.0 |
| MountainCar-v0 | Drive a car up a mountain | 200 | -110.0 |
| MountainCarContinuous-v0 | Continuous version of MountainCar | 999 | 90.0 |
| Pendulum-v1 | Swing a pendulum upright | 200 | N/A |
| Acrobot-v1 | Swing the end of a two-link robot | 500 | -100.0 |

### CartPole Environment

The CartPole environment is one of the most iconic control problems in reinforcement learning. It features a pole balanced on a cart that moves left or right.

```mermaid
graph TD
    subgraph "CartPole-v1"
        cart["Cart"]
        pole["Pole"]
        obs["Observation Space\n(Position, Velocity, Angle, Angular Velocity)"]
        act["Action Space\n(Left, Right)"]
    end

    cart --- pole
    cart --- obs
    cart --- act
```

Sources: [gym/envs/__init__.py:11-23]()

## Box2D Environments

Box2D environments use the Box2D physics engine to simulate more complex physical interactions. These environments feature continuous control problems with 2D physics simulation.

| Environment ID | Description | Max Steps | Reward Threshold |
|---------------|-------------|-----------|------------------|
| LunarLander-v2 | Land a lunar module on a landing pad | 1000 | 200 |
| LunarLanderContinuous-v2 | Continuous version of LunarLander | 1000 | 200 |
| BipedalWalker-v3 | Make a 2D biped robot walk | 1600 | 300 |
| BipedalWalkerHardcore-v3 | Hardcore version with obstacles | 2000 | 300 |
| CarRacing-v2 | Race a car around a track | 1000 | 900 |

### LunarLander Environment

The LunarLander environment challenges an agent to land a lunar module on a landing pad without crashing.

```mermaid
graph TD
    subgraph "LunarLander-v2"
        lander["Lander"]
        terrain["Terrain with Landing Pad"]
        legs["Two Legs"]
        obs["Observation Space\n(Position, Velocity, Angle, Contact Points)"]
        act["Action Space\n(Discrete: Main Engine, Left/Right Engines)"]
    end

    lander --- legs
    lander --- obs
    lander --- act
    terrain --- obs
```

Sources: [gym/envs/__init__.py:55-68]()

## Toy Text Environments

Toy Text environments are simple environments with discrete state and action spaces, often represented as text-based or grid-based problems. These are useful for testing tabular reinforcement learning algorithms.

| Environment ID | Description | Max Steps | Reward Threshold |
|---------------|-------------|-----------|------------------|
| Blackjack-v1 | Play blackjack against a dealer | N/A | N/A |
| FrozenLake-v1 | Navigate a frozen lake without falling | 100 | 0.70 |
| FrozenLake8x8-v1 | Larger version of FrozenLake | 200 | 0.85 |
| CliffWalking-v0 | Navigate from start to goal avoiding a cliff | N/A | N/A |
| Taxi-v3 | Pick up and drop off passengers | 200 | 8 |

### FrozenLake Environment

The FrozenLake environment requires navigating an agent on a grid to reach a goal while avoiding holes.

```mermaid
graph TD
    subgraph "FrozenLake-v1"
        grid["Grid World\n(4x4 or 8x8)"]
        agent["Agent"]
        goal["Goal"]
        holes["Holes"]
        obs["Observation Space\n(Current Position)"]
        act["Action Space\n(Left, Down, Right, Up)"]
    end

    grid --- agent
    grid --- goal
    grid --- holes
    grid --- obs
    grid --- act
```

Sources: [gym/envs/__init__.py:101-115]()

## MuJoCo Environments

MuJoCo (Multi-Joint dynamics with Contact) environments use the MuJoCo physics engine to simulate complex robotic control tasks. These environments feature continuous control with realistic physics.

| Environment Category | Examples | Typical Features |
|---------------------|----------|------------------|
| 2D Robots | Reacher, Pusher, InvertedPendulum | Simpler physics, lower-dimensional |
| Locomotion | HalfCheetah, Hopper, Walker2d, Ant | Learning to move efficiently |
| Humanoid | Humanoid, HumanoidStandup | Complex, high-dimensional control |

### MuJoCo Version Variations

MuJoCo environments have different versions (v2, v3, v4) that reflect improvements to the environments over time:

```mermaid
graph LR
    subgraph "MuJoCo Environment Versions"
        v2["v2\n(Original versions)"]
        v3["v3\n(Updated reward functions)"]
        v4["v4\n(Latest versions)"]
    end

    v2 -->|"Evolved to"| v3
    v3 -->|"Evolved to"| v4
```

Sources: [gym/envs/__init__.py:129-320]()

### HalfCheetah Environment

The HalfCheetah environment features a 2D cheetah-like robot that must learn to run forward as fast as possible.

```mermaid
graph TD
    subgraph "HalfCheetah-v4"
        body["Body Segments"]
        joints["Motors at Joints"]
        obs["Observation Space\n(Positions, Velocities)"]
        act["Action Space\n(Joint Torques)"]
    end

    body --- joints
    body --- obs
    joints --- act
```

Sources: [gym/envs/__init__.py:190-209]()

## Special Environment Types

In addition to the core environment types, Gym supports special environments like Atari games which require additional preprocessing.

### Atari Environments

Atari environments are based on the Arcade Learning Environment (ALE) and typically use the `AtariPreprocessing` wrapper for standardized preprocessing.

```mermaid
graph TD
    subgraph "Atari Environment System"
        atari["Atari Environment"]
        ale["Arcade Learning Environment (ALE)"]
        wrapper["AtariPreprocessing Wrapper"]
        processed["Processed Environment"]
    end

    atari --- ale
    atari -->|"Wrapped by"| wrapper
    wrapper --> processed

    subgraph "Preprocessing Features"
        noop["Noop Reset"]
        skip["Frame Skipping"]
        pool["Max-pooling"]
        resize["Resize (84x84)"]
        gray["Grayscale Conversion"]
        scale["Optional Scaling"]
    end

    wrapper --- noop
    wrapper --- skip
    wrapper --- pool
    wrapper --- resize
    wrapper --- gray
    wrapper --- scale
```

Sources: [gym/wrappers/atari_preprocessing.py:1-191]()

## Environment Selection Guide

When choosing an environment for your reinforcement learning tasks, consider these guidelines:

| Environment Type | Recommended For | Observation Space | Action Space | Physics Engine |
|-----------------|-----------------|-------------------|--------------|---------------|
| Classic Control | Beginners, Quick testing | Low-dimensional | Discrete/Continuous | Simple custom physics |
| Box2D | 2D physical control problems | Moderate-dimensional | Discrete/Continuous | Box2D |
| Toy Text | Tabular methods, Discrete problems | Discrete | Discrete | N/A |
| MuJoCo | Complex continuous control | High-dimensional | Continuous | MuJoCo |
| Atari | Deep RL, Visual learning | Image-based | Discrete | ALE |

Sources: [gym/envs/__init__.py:1-320]()

---

# Page: Classic Control

# Classic Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/envs/box2d/bipedal_walker.py](gym/envs/box2d/bipedal_walker.py)
- [gym/envs/box2d/car_racing.py](gym/envs/box2d/car_racing.py)
- [gym/envs/box2d/lunar_lander.py](gym/envs/box2d/lunar_lander.py)
- [gym/envs/classic_control/acrobot.py](gym/envs/classic_control/acrobot.py)
- [gym/envs/classic_control/cartpole.py](gym/envs/classic_control/cartpole.py)
- [gym/envs/classic_control/continuous_mountain_car.py](gym/envs/classic_control/continuous_mountain_car.py)
- [gym/envs/classic_control/mountain_car.py](gym/envs/classic_control/mountain_car.py)
- [gym/envs/classic_control/pendulum.py](gym/envs/classic_control/pendulum.py)
- [gym/envs/mujoco/mujoco_env.py](gym/envs/mujoco/mujoco_env.py)
- [gym/envs/toy_text/blackjack.py](gym/envs/toy_text/blackjack.py)
- [gym/envs/toy_text/cliffwalking.py](gym/envs/toy_text/cliffwalking.py)
- [gym/envs/toy_text/frozen_lake.py](gym/envs/toy_text/frozen_lake.py)
- [gym/envs/toy_text/taxi.py](gym/envs/toy_text/taxi.py)

</details>



Classic Control environments in OpenAI Gym implement fundamental control problems from the reinforcement learning literature. These environments are characterized by relatively simple dynamics, low-dimensional state spaces, and are often used as benchmarks for testing reinforcement learning algorithms.

For information about Box2D environments like LunarLander and CarRacing, see [Box2D Environments](#3.2). For MuJoCo-based continuous control tasks, see [MuJoCo Environments](#3.3).

## Overview

Classic Control includes five environments that represent traditional control problems:

1. **CartPole** - Balance a pole on a moving cart
2. **Acrobot** - Swing a two-link pendulum to a target height
3. **MountainCar** - Drive an underpowered car up a steep hill
4. **Continuous MountainCar** - Same as MountainCar but with continuous action space
5. **Pendulum** - Swing up and balance an inverted pendulum

These environments share several common characteristics:
- Low-dimensional state spaces (typically 2-6 dimensions)
- Simple dynamics based on physical principles
- Discrete or continuous action spaces
- Rendered with Pygame for visualization

```mermaid
graph TD
    subgraph "Classic Control Environments"
        CartPole["CartPoleEnv
        - Balance pole on cart
        - Discrete actions"]
        
        Acrobot["AcrobotEnv
        - Swing two-link robot up
        - Discrete actions"]
        
        MountainCar["MountainCarEnv
        - Drive car up hill
        - Discrete actions"]
        
        ContMountainCar["Continuous_MountainCarEnv
        - Drive car up hill
        - Continuous actions"]
        
        Pendulum["PendulumEnv
        - Swing up inverted pendulum
        - Continuous actions"]
    end
    
    GymEnv[("gym.Env Base Class")]
    
    GymEnv --> CartPole
    GymEnv --> Acrobot
    GymEnv --> MountainCar
    GymEnv --> ContMountainCar
    GymEnv --> Pendulum
```

Sources:
- [gym/envs/classic_control/cartpole.py](gym/envs/classic_control/cartpole.py)
- [gym/envs/classic_control/acrobot.py](gym/envs/classic_control/acrobot.py)
- [gym/envs/classic_control/mountain_car.py](gym/envs/classic_control/mountain_car.py)
- [gym/envs/classic_control/continuous_mountain_car.py](gym/envs/classic_control/continuous_mountain_car.py)
- [gym/envs/classic_control/pendulum.py](gym/envs/classic_control/pendulum.py)

## Common Interface

All Classic Control environments follow the standard Gym interface:

```mermaid
classDiagram
    class "gym.Env" {
        +observation_space
        +action_space
        +reset(seed, options) → obs, info
        +step(action) → obs, reward, terminated, truncated, info
        +render()
        +close()
    }
    
    class "ClassicControlEnv" {
        +screen
        +clock
        +isopen
        +_physics_step()
    }
    
    "gym.Env" <|-- "ClassicControlEnv"
    "ClassicControlEnv" <|-- "CartPoleEnv"
    "ClassicControlEnv" <|-- "AcrobotEnv"
    "ClassicControlEnv" <|-- "MountainCarEnv"
    "ClassicControlEnv" <|-- "Continuous_MountainCarEnv"
    "ClassicControlEnv" <|-- "PendulumEnv"
```

Note: While `ClassicControlEnv` is not an actual class in the codebase, the diagram represents the common interface and functionality shared by all Classic Control environments.

Sources:
- [gym/envs/classic_control/cartpole.py:16-132](gym/envs/classic_control/cartpole.py)
- [gym/envs/classic_control/acrobot.py:26-137](gym/envs/classic_control/acrobot.py)

## Environment Details

### CartPole

In CartPole, a pole is attached to a cart that moves along a frictionless track. The system is controlled by applying forces in the left and right direction. The goal is to prevent the pole from falling over.

**State Space:**
- Cart Position (-4.8 to 4.8)
- Cart Velocity (-∞ to ∞)
- Pole Angle (-.418 to .418 radians)
- Pole Angular Velocity (-∞ to ∞)

**Action Space:**
- Discrete(2): 0 (push left), 1 (push right)

**Reward:**
- +1 for each timestep the pole remains upright
- Episode ends if:
  - Pole Angle exceeds ±12°
  - Cart Position exceeds ±2.4
  - Episode length exceeds 500

```python
# Key physics calculations
thetaacc = (gravity * sintheta - costheta * temp) / (
    self.length * (4.0 / 3.0 - self.masspole * costheta**2 / self.total_mass)
)
xacc = temp - self.polemass_length * thetaacc * costheta / self.total_mass
```

Sources:
- [gym/envs/classic_control/cartpole.py:17-99](gym/envs/classic_control/cartpole.py)
- [gym/envs/classic_control/cartpole.py:130-167](gym/envs/classic_control/cartpole.py)

### Acrobot

The Acrobot consists of two links connected linearly with the first link fixed to a point and the second link free. The joint between the two links is actuated. The goal is to swing the end of the lower link up to a target height.

**State Space:**
- cos(theta1), sin(theta1)
- cos(theta2), sin(theta2)
- Angular velocity of theta1 (±4π)
- Angular velocity of theta2 (±9π)

**Action Space:**
- Discrete(3): -1, 0, +1 (torque applied to joint)

**Reward:**
- -1 for each timestep until goal is reached
- Goal: -cos(theta1) - cos(theta1 + theta2) > 1.0

```python
# Key physics implemented in _dsdt method
def _dsdt(self, s_augmented):
    # Compute dynamics
    d1 = (m1 * lc1**2 + m2 * (l1**2 + lc2**2 + 2 * l1 * lc2 * cos(theta2)) + I1 + I2)
    d2 = m2 * (lc2**2 + l1 * lc2 * cos(theta2)) + I2
    # ... [complex dynamics calculation]
    return dtheta1, dtheta2, ddtheta1, ddtheta2, 0.0
```

Sources:
- [gym/envs/classic_control/acrobot.py:26-136](gym/envs/classic_control/acrobot.py)
- [gym/envs/classic_control/acrobot.py:237-277](gym/envs/classic_control/acrobot.py)

### MountainCar

The MountainCar involves a car positioned in a valley between two mountains. The goal is to drive up the mountain on the right, but the car's engine is not powerful enough to climb the hill directly, so momentum must be built by driving back and forth.

**State Space:**
- Car Position (-1.2 to 0.6)
- Car Velocity (-0.07 to 0.07)

**Action Space:**
- Discrete(3): 0 (left), 1 (no push), 2 (right)

**Reward:**
- -1 for each timestep until goal is reached
- Goal: Car Position ≥ 0.5

```python
# Key physics calculation
velocity += (action - 1) * self.force + math.cos(3 * position) * (-self.gravity)
position += velocity
```

Sources:
- [gym/envs/classic_control/mountain_car.py:16-97](gym/envs/classic_control/mountain_car.py)
- [gym/envs/classic_control/mountain_car.py:127-142](gym/envs/classic_control/mountain_car.py)

### Continuous MountainCar

Same as MountainCar but with a continuous action space, allowing for more fine-grained control.

**State Space:**
- Same as discrete MountainCar

**Action Space:**
- Box(-1.0, 1.0, (1,)): Continuous force in range [-1, 1]

**Reward:**
- -0.1 * action² for each timestep
- +100 upon reaching the goal

```python
# Key physics similar to discrete version but with continuous force
force = min(max(action[0], self.min_action), self.max_action)
velocity += force * self.power - 0.0025 * math.cos(3 * position)
```

Sources:
- [gym/envs/classic_control/continuous_mountain_car.py:27-101](gym/envs/classic_control/continuous_mountain_car.py)
- [gym/envs/classic_control/continuous_mountain_car.py:142-169](gym/envs/classic_control/continuous_mountain_car.py)

### Pendulum

The Pendulum environment simulates an inverted pendulum that starts in a random position. The goal is to apply torques to swing it up and keep it in an upright position.

**State Space:**
- cos(theta)
- sin(theta)
- Angular Velocity (±8)

**Action Space:**
- Box(-2.0, 2.0, (1,)): Torque applied to the pendulum

**Reward:**
- -(theta² + 0.1 * theta_dot² + 0.001 * torque²)
- Maximum at upright position with zero velocity and zero torque

```python
# Key physics calculation
newthdot = thdot + (3 * g / (2 * l) * np.sin(th) + 3.0 / (m * l**2) * u) * dt
newth = th + newthdot * dt
```

Sources:
- [gym/envs/classic_control/pendulum.py:17-87](gym/envs/classic_control/pendulum.py)
- [gym/envs/classic_control/pendulum.py:119-139](gym/envs/classic_control/pendulum.py)

## Environment Initialization and Structure

```mermaid
flowchart TD
    A["gym.make('CartPole-v1')"] --> B["CartPoleEnv.__init__()"]
    B --> C["Define physics parameters
    (gravity, mass, length, etc.)"]
    C --> D["Define spaces
    (observation_space, action_space)"]
    D --> E["Initialize rendering variables
    (screen, clock, etc.)"]
    
    F["env.reset()"] --> G["Initialize state variables
    with random values"]
    G --> H["Return initial observation"]
    
    I["env.step(action)"] --> J["Compute physics
    (forces, accelerations)"]
    J --> K["Update state"]
    K --> L["Calculate reward"]
    L --> M["Check termination conditions"]
    M --> N["Return (obs, reward, terminated, truncated, info)"]
    
    O["env.render()"] --> P["Initialize pygame
    if not already done"]
    P --> Q["Draw environment
    state visualization"]
    Q --> R["Update display"]
```

Sources:
- [gym/envs/classic_control/cartpole.py:89-127](gym/envs/classic_control/cartpole.py)
- [gym/envs/classic_control/cartpole.py:130-188](gym/envs/classic_control/cartpole.py)
- [gym/envs/classic_control/cartpole.py:209-304](gym/envs/classic_control/cartpole.py)

## Observation and Action Spaces

The following table summarizes the observation and action spaces for each Classic Control environment:

| Environment | Observation Space | Action Space | Observation Type | Action Type |
|-------------|------------------|--------------|------------------|-------------|
| CartPole | Box(4) | Discrete(2) | (position, velocity, angle, angular_velocity) | Push left/right |
| Acrobot | Box(6) | Discrete(3) | (cos θ₁, sin θ₁, cos θ₂, sin θ₂, θ̇₁, θ̇₂) | Torque (-1, 0, 1) |
| MountainCar | Box(2) | Discrete(3) | (position, velocity) | Left/none/right |
| Continuous MountainCar | Box(2) | Box(1) | (position, velocity) | Continuous force |
| Pendulum | Box(3) | Box(1) | (cos θ, sin θ, θ̇) | Continuous torque |

Sources:
- [gym/envs/classic_control/cartpole.py:106-117](gym/envs/classic_control/cartpole.py)
- [gym/envs/classic_control/acrobot.py:173-178](gym/envs/classic_control/acrobot.py)
- [gym/envs/classic_control/mountain_car.py:124-125](gym/envs/classic_control/mountain_car.py)
- [gym/envs/classic_control/continuous_mountain_car.py:135-140](gym/envs/classic_control/continuous_mountain_car.py)
- [gym/envs/classic_control/pendulum.py:110-117](gym/envs/classic_control/pendulum.py)

## Rendering System

All Classic Control environments use Pygame for rendering. The rendering system follows this common pattern:

```mermaid
flowchart TD
    A["env.render()"] --> B{"Check render_mode"}
    B -->|"None"| C["Log warning"]
    B -->|"human"| D["Initialize pygame display"]
    B -->|"rgb_array"| E["Initialize pygame surface"]
    
    D --> F["Draw environment state"]
    E --> F
    
    F --> G{"render_mode?"}
    G -->|"human"| H["Update display with pygame.display.flip()"]
    G -->|"rgb_array"| I["Return numpy array of pixels"]
```

Key components of the rendering system:
- Each environment maintains screen, clock, and rendering resources
- Rendering modes include "human" (window display) and "rgb_array" (numpy array)
- Environments use Pygame's drawing functions to visualize state
- Resources are created on first render call

Sources:
- [gym/envs/classic_control/cartpole.py:209-304](gym/envs/classic_control/cartpole.py)
- [gym/envs/classic_control/acrobot.py:279-367](gym/envs/classic_control/acrobot.py)
- [gym/envs/classic_control/mountain_car.py:169-270](gym/envs/classic_control/mountain_car.py)

## Physics Implementation

The physics in Classic Control environments is implemented through numerical integration methods:

```mermaid
flowchart TD
    A["env.step(action)"] --> B["Calculate forces/torques from action"]
    B --> C["Compute accelerations using physics equations"]
    C --> D{"Integration method?"}
    D -->|"Euler"| E["state += derivative * dt"]
    D -->|"Semi-implicit Euler"| F["velocity += acceleration * dt
    position += velocity * dt"]
    D -->|"RK4 (Acrobot)"| G["Use Runge-Kutta 4th order method"]
    
    E & F & G --> H["Apply constraints
    (clipping position/velocity)"]
    H --> I["Return new state"]
```

Each environment implements simplified physics models appropriate for the specific control problem:

- **CartPole**: Newton's equations for cart and inverted pendulum system
- **Acrobot**: Lagrangian dynamics for double pendulum with one actuated joint
- **MountainCar**: Basic position-velocity dynamics with gravity and engine force
- **Pendulum**: Rotational dynamics of a pendulum with applied torque

Sources:
- [gym/envs/classic_control/cartpole.py:139-153](gym/envs/classic_control/cartpole.py)
- [gym/envs/classic_control/acrobot.py:237-277](gym/envs/classic_control/acrobot.py)
- [gym/envs/classic_control/acrobot.py:418-465](gym/envs/classic_control/acrobot.py)
- [gym/envs/classic_control/pendulum.py:119-135](gym/envs/classic_control/pendulum.py)

## Using Classic Control Environments

Here's a basic example of how to use a Classic Control environment:

```python
import gym
import numpy as np

# Create the environment
env = gym.make('CartPole-v1', render_mode="human")

# Reset the environment
observation, info = env.reset(seed=42)

for _ in range(1000):
    # Take a random action
    action = env.action_space.sample()
    
    # Step the environment
    observation, reward, terminated, truncated, info = env.step(action)
    
    # Check if episode is done
    if terminated or truncated:
        observation, info = env.reset()

# Close the environment
env.close()
```

For implementing a reinforcement learning algorithm, you would typically:
1. Create the environment
2. Define a policy (mapping from observations to actions)
3. Collect trajectories by stepping through the environment
4. Update the policy based on rewards
5. Repeat steps 3-4 until performance is satisfactory

Sources:
- [gym/envs/classic_control/cartpole.py:130-188](gym/envs/classic_control/cartpole.py)
- [gym/envs/classic_control/cartpole.py:190-207](gym/envs/classic_control/cartpole.py)

## Summary

Classic Control environments in OpenAI Gym provide simple, low-dimensional control problems that are ideal for testing and benchmarking reinforcement learning algorithms. These environments share common interfaces and patterns, making them easy to use and compare.

Each environment presents a unique control challenge:
- **CartPole**: Balance a pole on a moving cart
- **Acrobot**: Swing a two-link robot arm to reach a height
- **MountainCar**: Build momentum to drive up a steep hill
- **Continuous MountainCar**: Same with continuous control
- **Pendulum**: Swing up and balance an inverted pendulum

These environments serve as a foundation for understanding more complex control problems and are extensively used in reinforcement learning research and education.

---

# Page: Box2D Environments

# Box2D Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/envs/box2d/bipedal_walker.py](gym/envs/box2d/bipedal_walker.py)
- [gym/envs/box2d/car_racing.py](gym/envs/box2d/car_racing.py)
- [gym/envs/box2d/lunar_lander.py](gym/envs/box2d/lunar_lander.py)
- [gym/envs/classic_control/acrobot.py](gym/envs/classic_control/acrobot.py)
- [gym/envs/classic_control/cartpole.py](gym/envs/classic_control/cartpole.py)
- [gym/envs/classic_control/continuous_mountain_car.py](gym/envs/classic_control/continuous_mountain_car.py)
- [gym/envs/classic_control/mountain_car.py](gym/envs/classic_control/mountain_car.py)
- [gym/envs/classic_control/pendulum.py](gym/envs/classic_control/pendulum.py)
- [gym/envs/mujoco/mujoco_env.py](gym/envs/mujoco/mujoco_env.py)
- [gym/envs/toy_text/blackjack.py](gym/envs/toy_text/blackjack.py)
- [gym/envs/toy_text/cliffwalking.py](gym/envs/toy_text/cliffwalking.py)
- [gym/envs/toy_text/frozen_lake.py](gym/envs/toy_text/frozen_lake.py)
- [gym/envs/toy_text/taxi.py](gym/envs/toy_text/taxi.py)

</details>



This document provides detailed information about the Box2D-based environments in OpenAI Gym. Box2D environments use the Box2D physics engine to create physically realistic simulation environments for reinforcement learning. For information about other environment types like Classic Control or MuJoCo, see [Classic Control](#3.1) or [MuJoCo Environments](#3.3) respectively.

## Overview of Box2D in Gym

Box2D is a 2D physics engine for simulating rigid bodies. In the context of OpenAI Gym, it provides realistic physics simulations for several environments including vehicular control, landing spacecraft, and robotic locomotion tasks. These environments are ideal for testing control algorithms that need to handle continuous state and action spaces in physically realistic scenarios.

The Box2D environments in Gym include:
- **CarRacing**: A top-down racing environment with procedurally generated tracks
- **LunarLander**: A spacecraft landing simulation
- **BipedalWalker**: A walking robot that needs to navigate terrain

These environments share common dependencies and design patterns while providing unique challenges.

```mermaid
graph TD
    subgraph "OpenAI Gym Box2D Environments"
        B2D["Box2D Physics Engine"]
        PG["Pygame\nRendering System"]
        
        CR["CarRacing Environment"]
        LL["LunarLander Environment"]
        BW["BipedalWalker Environment"]
        
        B2D --> CR
        B2D --> LL
        B2D --> BW
        
        PG --> CR
        PG --> LL 
        PG --> BW
    end

    subgraph "Key Components"
        PWD["Physics World"]
        BDS["Bodies\n(Hull, Wheels, Legs, etc.)"]
        CL["Contact Listeners\n(Collision Detection)"]
        FS["Fixtures and Shapes"]
        JNT["Joints\n(Connecting Bodies)"]
    end
    
    B2D --> PWD
    B2D --> BDS
    B2D --> CL
    B2D --> FS
    B2D --> JNT
```

Sources: [gym/envs/box2d/car_racing.py:105-113](). [gym/envs/box2d/lunar_lander.py:75-85](). [gym/envs/box2d/bipedal_walker.py:101-162]().

## Common Architecture

All Box2D environments in Gym follow a similar architecture pattern, inheriting from `gym.Env` and implementing the standard environment interface while incorporating Box2D physics:

```mermaid
classDiagram
    class gym_Env {
        +observation_space
        +action_space
        +step(action)
        +reset()
        +render()
        +close()
    }
    
    class Box2D_Base {
        +world: b2World
        +bodies: List~b2Body~
        +contactListener
        +_destroy()
        +_reset_simulation()
    }
    
    class CarRacing {
        +reward
        +car: Car
        +track: List
        +road_poly: List
        +step(action)
        +reset()
        +render()
        +_create_track()
    }
    
    class LunarLander {
        +lander: b2Body
        +legs: List~b2Body~
        +moon: b2Body
        +particles: List~b2Body~
        +step(action)
        +reset()
        +render()
        +_create_particle()
    }
    
    class BipedalWalker {
        +hull: b2Body
        +legs: List~b2Body~
        +terrain: List~b2Body~
        +joints: List
        +step(action)
        +reset()
        +render()
        +_generate_terrain()
    }
    
    gym_Env <|-- Box2D_Base
    Box2D_Base <|-- CarRacing
    Box2D_Base <|-- LunarLander
    Box2D_Base <|-- BipedalWalker
```

Sources: [gym/envs/box2d/car_racing.py:105-181](). [gym/envs/box2d/lunar_lander.py:75-185](). [gym/envs/box2d/bipedal_walker.py:101-162]().

### Dependencies

Box2D environments have the following key dependencies:

1. **Box2D**: The physics engine used to simulate rigid body dynamics
2. **Pygame**: Used for rendering the environment visually 

These are separate packages that need to be installed. Gym provides a convenient installation command:

```
pip install gym[box2d]
```

All Box2D environments check for these dependencies and raise appropriate errors when they're missing:

```python
try:
    import Box2D
    from Box2D.b2 import contactListener, fixtureDef, polygonShape
except ImportError:
    raise DependencyNotInstalled("box2D is not installed, run `pip install gym[box2d]`")
```

Sources: [gym/envs/box2d/car_racing.py:14-18](). [gym/envs/box2d/lunar_lander.py:15-26](). [gym/envs/box2d/bipedal_walker.py:13-24]().

## Environment Lifecycle

Box2D environments follow a common lifecycle pattern:

```mermaid
sequenceDiagram
    participant Agent
    participant Env as "Box2D Environment"
    participant Physics as "Box2D Physics World"
    participant Renderer as "Pygame Renderer"
    
    Agent->>Env: make("EnvName-v#")
    Env->>Physics: init physics world
    Env->>Renderer: init renderer
    
    Agent->>Env: reset()
    Env->>Physics: _destroy() (if needed)
    Env->>Physics: create bodies, fixtures, etc.
    Env->>Agent: initial observation
    
    loop Environment Execution
        Agent->>Env: step(action)
        Env->>Physics: apply forces/torques to bodies
        Env->>Physics: step physics simulation
        Env->>Env: calculate reward and terminated status
        Env->>Renderer: render (if human mode)
        Env->>Agent: observation, reward, terminated, truncated, info
    end
    
    Agent->>Env: close()
    Env->>Renderer: shutdown
    Env->>Physics: cleanup
```

Sources: [gym/envs/box2d/car_racing.py:478-517, 520-564](). [gym/envs/box2d/lunar_lander.py:308-420, 444-600](). [gym/envs/box2d/bipedal_walker.py:263-339, 463-688]().

## CarRacing Environment

The CarRacing environment is a top-down racing environment with procedurally generated tracks. The agent controls a car and must complete a track as quickly as possible.

### Environment Description

| Aspect | Details |
|--------|---------|
| **Description** | A top-down racing environment with procedurally generated tracks. The objective is to drive the car around the track visiting all tiles while using minimal fuel. |
| **Observation Space** | RGB image of size 96x96x3 representing the current view |
| **Action Space** | Continuous: [steering, gas, brake] with ranges [-1,+1], [0,1], [0,1] <br>Discrete: 5 actions - do nothing, steer left, steer right, gas, brake |
| **Reward** | -0.1 every frame + 1000/N for every track tile visited (where N is total tiles). Reward is 1000 - 0.1*steps_taken if the track is completed. -100 reward if the car goes too far off the track. |
| **Episode Termination** | All track tiles visited or car goes too far off track |
| **Success Criteria** | Maximize reward (approximately 900+ for good performance) |

Sources: [gym/envs/box2d/car_racing.py:106-181]().

### Key Components

```mermaid
graph TD
    CR["CarRacing Environment"]
    
    subgraph "Physics Components"
        World["b2World\nPhysics World"]
        Car["Car Class\nVehicle Dynamics"]
        Road["Road Tiles\nTrack Construction"]
        FD["FrictionDetector\nContact Listener"]
    end
    
    subgraph "Environment Management"
        CTT["_create_track()\nProcedural Track Generation"]
        Rendering["render()\nPygame Visualization"]
        Stepping["step(action)\nSimulation Update"]
    end
    
    CR --> World
    CR --> Car
    CR --> Road
    CR --> FD
    
    CR --> CTT
    CR --> Rendering
    CR --> Stepping
    
    FD --> Road
    CTT --> Road
```

Sources: [gym/envs/box2d/car_racing.py:57-103, 288-476, 520-566, 577-635]().

### Track Generation

The CarRacing environment procedurally generates a new track for each episode. The track generation algorithm:

1. Creates a set of checkpoints in a circular pattern with random perturbations
2. Connects these checkpoints to form a continuous track
3. Creates tiles along the track with physics properties for collision detection
4. Adds visual elements like grass and borders

The track is represented as a collection of tiles (Box2D bodies) that the car can interact with. When the car drives over a tile, it's marked as visited and contributes to the reward.

Sources: [gym/envs/box2d/car_racing.py:288-476]().

## LunarLander Environment

The LunarLander environment simulates landing a spacecraft on a lunar surface. The agent must control the main engine and side thrusters to land safely on the designated landing pad.

### Environment Description

| Aspect | Details |
|--------|---------|
| **Description** | A spacecraft landing simulation where the agent must land a module on a landing pad. The objective is to land softly without crashing. |
| **Observation Space** | 8-element vector: [x position, y position, x velocity, y velocity, angle, angular velocity, left_leg_contact, right_leg_contact] |
| **Action Space** | Discrete: 4 actions - do nothing, fire left engine, fire main engine, fire right engine <br>Continuous (if enabled): 2-element vector for main engine and side thrusters |
| **Reward** | Shaping rewards based on distance to landing pad, velocity, angle, and leg contact. +100 for successful landing, -100 for crashing. Small penalties for fuel usage. |
| **Episode Termination** | Lander crashes, flies out of bounds, or successfully lands (stops moving) |
| **Success Criteria** | Score of 200+ is considered solving the environment |

Sources: [gym/envs/box2d/lunar_lander.py:76-182]().

### Key Components

```mermaid
graph TD
    LL["LunarLander Environment"]
    
    subgraph "Physics Components"
        World["b2World\nPhysics World"]
        Lander["Lander Body\nMain Spacecraft"]
        Legs["Legs\nLanding Gear"]
        Moon["Moon\nLanding Surface"]
        Particles["Particles\nEngine Effects"]
        CD["ContactDetector\nCollision Detection"]
    end
    
    subgraph "Environment Management"
        Reset["reset()\nEnvironment Setup"]
        Step["step(action)\nSimulation Update"]
        Render["render()\nPygame Visualization"]
        CreateParticle["_create_particle()\nEngine Effects"]
    end
    
    LL --> World
    LL --> Lander
    LL --> Legs
    LL --> Moon
    LL --> Particles
    LL --> CD
    
    LL --> Reset
    LL --> Step
    LL --> Render
    LL --> CreateParticle
    
    CD --> Lander
    CD --> Legs
```

Sources: [gym/envs/box2d/lunar_lander.py:54-74, 308-416, 444-600, 422-442]().

### Physics Simulation

The LunarLander environment includes detailed physics:

1. **Lander Dynamics**: The lander is modeled as a polygonal rigid body with a specific center of mass
2. **Engine Physics**: Main and side engines apply forces and generate particle effects
3. **Gravity**: Constant downward force affects the lander
4. **Collision Detection**: ContactDetector class monitors collisions between the lander, its legs, and the ground
5. **Terrain Generation**: Procedurally generated terrain with a flat landing pad in the center

The lander's state is defined by its position, velocity, angle, and whether legs are in contact with the ground. This information forms the observation provided to the agent.

Sources: [gym/envs/box2d/lunar_lander.py:240-332, 422-442, 487-527]().

## BipedalWalker Environment

The BipedalWalker environment involves a bipedal robot that must learn to walk efficiently across varying terrain. It presents a complex control problem requiring coordination of multiple joints.

### Environment Description

| Aspect | Details |
|--------|---------|
| **Description** | A 4-joint walking robot that must learn to walk across terrain without falling. Available in normal and hardcore (more difficult terrain) modes. |
| **Observation Space** | 24-element vector including hull angle, angular velocity, horizontal speed, vertical speed, position of joints and their angular speeds, leg contact with ground, and 10 lidar rangefinder measurements. |
| **Action Space** | 4-element vector [-1,1] controlling the torque applied to the 4 joints (2 hip joints, 2 knee joints) |
| **Reward** | Reward for moving forward, penalties for torque usage and falling. +300 for reaching the far end. -100 for falling. Small penalty for motor torque usage. |
| **Episode Termination** | The walker reaches the far end of the terrain, the hull touches the ground, or exceeds maximum episode length |
| **Success Criteria** | Score of 300+ is considered solving the environment |

Sources: [gym/envs/box2d/bipedal_walker.py:101-163]().

### Key Components and Terrain Generation

In the BipedalWalker environment, terrain generation is particularly important as it creates the challenges the agent must navigate:

```mermaid
graph TD
    BW["BipedalWalker Environment"]
    
    subgraph "Physics Components"
        World["b2World\nPhysics World"]
        Hull["Hull\nMain Body"]
        Legs["Legs\nMultiple Joints"]
        Terrain["Terrain\nVarying Landscape"]
        CD["ContactDetector\nFall Detection"]
    end
    
    subgraph "Environment Management"
        GenTerrain["_generate_terrain()\nTerrain Creation"]
        Stepping["step(action)\nSimulation Update"]
        Rendering["render()\nPygame Visualization"]
    end
    
    subgraph "Terrain Types"
        Flat["Flat Ground"]
        Stumps["Stumps\nFixed Obstacles"]
        Stairs["Stairs\nHeight Changes"]
        Pits["Pits\nGaps to Jump"]
    end
    
    BW --> World
    BW --> Hull
    BW --> Legs
    BW --> Terrain
    BW --> CD
    
    BW --> GenTerrain
    BW --> Stepping
    BW --> Rendering
    
    GenTerrain --> Terrain
    
    GenTerrain --> Flat
    GenTerrain --> Stumps
    GenTerrain --> Stairs
    GenTerrain --> Pits
    
    CD --> Hull
    CD --> Legs
```

Sources: [gym/envs/box2d/bipedal_walker.py:80-99, 277-386, 463-564]().

The terrain generation in BipedalWalker creates different challenges:
1. **Normal Mode**: Slightly uneven terrain, requiring basic balancing and coordination
2. **Hardcore Mode**: Includes obstacles like stumps, gaps, and stairs, requiring more advanced strategies

The environment includes LIDAR sensors that provide distance measurements to help the agent perceive the upcoming terrain, which is essential for planning ahead, especially in hardcore mode.

Sources: [gym/envs/box2d/bipedal_walker.py:277-386]().

## Common Implementation Patterns

### Contact Listeners

All Box2D environments use contact listeners to detect collisions between physics bodies:

```python
class ContactDetector(contactListener):
    def __init__(self, env):
        contactListener.__init__(self)
        self.env = env

    def BeginContact(self, contact):
        # Handle collision start
        pass

    def EndContact(self, contact):
        # Handle collision end
        pass
```

These listeners are critical for:
- Detecting when a car is on a track tile in CarRacing
- Detecting leg contact with the ground in LunarLander and BipedalWalker
- Detecting crashes or goal achievements

Sources: [gym/envs/box2d/car_racing.py:57-103](). [gym/envs/box2d/lunar_lander.py:54-74](). [gym/envs/box2d/bipedal_walker.py:80-99]().

### Rendering System

Box2D environments use Pygame for rendering. The rendering system follows this general pattern:

1. Initialize Pygame when first rendering
2. Convert Box2D coordinates to screen coordinates
3. Render the physics objects using Pygame drawing functions
4. For human mode, update the display; for rgb_array mode, return the rendered image

The rendering system handles different rendering modes:
- `human`: Display the environment on screen
- `rgb_array`: Return an RGB array of the rendered environment
- Some environments also support additional modes like `state_pixels`

Sources: [gym/envs/box2d/car_racing.py:567-636](). [gym/envs/box2d/lunar_lander.py:602-716](). [gym/envs/box2d/bipedal_walker.py:781-908]().

## Usage Examples

### Basic Usage

```python
import gym
import numpy as np

# Create the environment
env = gym.make('CarRacing-v2', render_mode="human")

# Reset the environment
observation, info = env.reset()

for _ in range(1000):
    # Random action
    action = env.action_space.sample()
    
    # Step the environment
    observation, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        observation, info = env.reset()

env.close()
```

### Continuous vs Discrete Actions

Some Box2D environments like CarRacing and LunarLander support both continuous and discrete action spaces:

```python
# Continuous action space
env = gym.make('LunarLander-v2', continuous=True)
print(env.action_space)  # Box(-1.0, 1.0, (2,), float32)

# Discrete action space
env = gym.make('LunarLander-v2', continuous=False)
print(env.action_space)  # Discrete(4)
```

### Environment Variants

BipedalWalker has a hardcore variant with more challenging terrain:

```python
# Normal version
env = gym.make('BipedalWalker-v3')

# Hardcore version with obstacles
env = gym.make('BipedalWalker-v3', hardcore=True)
```

## Conclusion

Box2D environments in OpenAI Gym provide physically realistic simulations for reinforcement learning tasks. They share common implementation patterns through the Box2D physics engine and Pygame rendering system, while each environment presents unique challenges requiring different control strategies.

These environments are particularly valuable for:
- Testing continuous control algorithms
- Developing agents that can handle physics-based interactions
- Benchmarking performance on tasks that require planning and precise control

For more advanced physically realistic environments with 3D dynamics, see the [MuJoCo Environments](#3.3) page.

---

# Page: MuJoCo Environments

# MuJoCo Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/envs/mujoco/ant.py](gym/envs/mujoco/ant.py)
- [gym/envs/mujoco/ant_v3.py](gym/envs/mujoco/ant_v3.py)
- [gym/envs/mujoco/ant_v4.py](gym/envs/mujoco/ant_v4.py)
- [gym/envs/mujoco/half_cheetah.py](gym/envs/mujoco/half_cheetah.py)
- [gym/envs/mujoco/half_cheetah_v3.py](gym/envs/mujoco/half_cheetah_v3.py)
- [gym/envs/mujoco/half_cheetah_v4.py](gym/envs/mujoco/half_cheetah_v4.py)
- [gym/envs/mujoco/hopper.py](gym/envs/mujoco/hopper.py)
- [gym/envs/mujoco/hopper_v3.py](gym/envs/mujoco/hopper_v3.py)
- [gym/envs/mujoco/hopper_v4.py](gym/envs/mujoco/hopper_v4.py)
- [gym/envs/mujoco/humanoid.py](gym/envs/mujoco/humanoid.py)
- [gym/envs/mujoco/humanoid_v3.py](gym/envs/mujoco/humanoid_v3.py)
- [gym/envs/mujoco/humanoid_v4.py](gym/envs/mujoco/humanoid_v4.py)
- [gym/envs/mujoco/humanoidstandup.py](gym/envs/mujoco/humanoidstandup.py)
- [gym/envs/mujoco/humanoidstandup_v4.py](gym/envs/mujoco/humanoidstandup_v4.py)
- [gym/envs/mujoco/inverted_double_pendulum.py](gym/envs/mujoco/inverted_double_pendulum.py)
- [gym/envs/mujoco/inverted_double_pendulum_v4.py](gym/envs/mujoco/inverted_double_pendulum_v4.py)
- [gym/envs/mujoco/inverted_pendulum.py](gym/envs/mujoco/inverted_pendulum.py)
- [gym/envs/mujoco/inverted_pendulum_v4.py](gym/envs/mujoco/inverted_pendulum_v4.py)
- [gym/envs/mujoco/pusher_v4.py](gym/envs/mujoco/pusher_v4.py)
- [gym/envs/mujoco/reacher.py](gym/envs/mujoco/reacher.py)
- [gym/envs/mujoco/reacher_v4.py](gym/envs/mujoco/reacher_v4.py)
- [gym/envs/mujoco/swimmer.py](gym/envs/mujoco/swimmer.py)
- [gym/envs/mujoco/swimmer_v3.py](gym/envs/mujoco/swimmer_v3.py)
- [gym/envs/mujoco/swimmer_v4.py](gym/envs/mujoco/swimmer_v4.py)
- [gym/envs/mujoco/walker2d.py](gym/envs/mujoco/walker2d.py)
- [gym/envs/mujoco/walker2d_v3.py](gym/envs/mujoco/walker2d_v3.py)
- [gym/envs/mujoco/walker2d_v4.py](gym/envs/mujoco/walker2d_v4.py)

</details>



MuJoCo (Multi-Joint dynamics with Contact) environments in OpenAI Gym provide physics-based simulations for continuous control tasks. These environments leverage the MuJoCo physics engine to create challenging control problems ranging from simple pendulum balancing to complex humanoid locomotion. For information about the general Gym API, see [Core API](#2).

## Base Architecture

MuJoCo environments in Gym follow a structured inheritance pattern, with environments inheriting from either `MujocoEnv` (newer versions v4+) or `MuJocoPyEnv` (older versions v3 and below).

```mermaid
classDiagram
    class MujocoEnv {
        +observation_space: Box
        +action_space: Box
        +data: MjData
        +model: MjModel
        +step(action)
        +reset()
        +render()
        +do_simulation(action, frame_skip)
        +set_state(qpos, qvel)
    }
    
    class MuJocoPyEnv {
        +observation_space: Box
        +action_space: Box
        +sim: MjSim
        +step(action)
        +reset()
        +render()
        +do_simulation(action, frame_skip)
        +set_state(qpos, qvel)
    }
    
    class EzPickle {
        +__init__(*args, **kwargs)
    }
    
    class LocomotionEnvs {
        +_get_obs()
        +reset_model()
        +viewer_setup()
    }
    
    class ControlEnvs {
        +_get_obs()
        +reset_model()
        +viewer_setup()
    }
    
    class ManipulationEnvs {
        +_get_obs()
        +reset_model()
        +viewer_setup()
    }
    
    MujocoEnv <|-- LocomotionEnvs
    MujocoEnv <|-- ControlEnvs
    MujocoEnv <|-- ManipulationEnvs
    
    MuJocoPyEnv <|-- LocomotionEnvs
    MuJocoPyEnv <|-- ControlEnvs
    MuJocoPyEnv <|-- ManipulationEnvs
    
    EzPickle <|-- LocomotionEnvs
    EzPickle <|-- ControlEnvs
    EzPickle <|-- ManipulationEnvs
    
    LocomotionEnvs <|-- HalfCheetah
    LocomotionEnvs <|-- Hopper
    LocomotionEnvs <|-- Walker2d
    LocomotionEnvs <|-- Ant
    LocomotionEnvs <|-- Swimmer
    LocomotionEnvs <|-- Humanoid
    LocomotionEnvs <|-- HumanoidStandup
    
    ControlEnvs <|-- InvertedPendulum
    ControlEnvs <|-- InvertedDoublePendulum
    
    ManipulationEnvs <|-- Reacher
    ManipulationEnvs <|-- Pusher
```

Sources: [gym/envs/mujoco/half_cheetah_v4.py:132-171](). [gym/envs/mujoco/ant_v4.py:240-242](). [gym/envs/mujoco/reacher_v4.py:132-135]().

### Environment Components

Each MuJoCo environment consists of several key components:

```mermaid
graph TD
    subgraph "MuJoCo Environment Structure"
        XML["XML Model File\n(physical model definition)"]
        ObsSpace["Observation Space\n(state representation)"]
        ActSpace["Action Space\n(control inputs)"]
        Step["step() Method\n(simulation & rewards)"]
        Reset["reset_model() Method\n(initial conditions)"]
        GetObs["_get_obs() Method\n(state extraction)"]
        ViewerSetup["viewer_setup() Method\n(rendering config)"]
    end
    
    XML --> Reset
    Reset --> GetObs
    GetObs --> ObsSpace
    Step --> GetObs
    ActSpace --> Step
```

Sources: [gym/envs/mujoco/half_cheetah_v4.py:188-207](). [gym/envs/mujoco/ant_v4.py:281-318](). [gym/envs/mujoco/reacher_v4.py:137-154]().

## Environment Types

MuJoCo environments in Gym can be categorized into three main groups:

### 1. Locomotion Environments

Focus on making articulated bodies move efficiently through space.

| Environment    | Description                               | Action Dims | Observation Dims | XML File         |
|----------------|-------------------------------------------|-------------|------------------|------------------|
| HalfCheetah    | 2D cheetah running forward                | 6           | 17-18            | half_cheetah.xml |
| Hopper         | One-legged robot hopping forward          | 3           | 11-12            | hopper.xml       |
| Walker2d       | 2D biped walking forward                  | 6           | 17-18            | walker2d.xml     |
| Ant            | 3D quadruped moving forward               | 8           | 27-113           | ant.xml          |
| Swimmer        | Swimming robot moving forward             | 2           | 8-10             | swimmer.xml      |
| Humanoid       | 3D humanoid walking forward               | 17          | 376-378          | humanoid.xml     |
| HumanoidStandup| 3D humanoid standing up from prone        | 17          | 376              | humanoidstandup.xml |

Sources: [gym/envs/mujoco/half_cheetah_v4.py:132-171](). [gym/envs/mujoco/ant_v4.py:184-242](). [gym/envs/mujoco/humanoid_v4.py:224-270]().

### 2. Control Environments

Focus on stabilizing systems in physically unstable states.

| Environment          | Description                         | Action Dims | Observation Dims | XML File                  |
|----------------------|-------------------------------------|-------------|------------------|---------------------------|
| InvertedPendulum     | Balance pole on cart                | 1           | 4                | inverted_pendulum.xml     |
| InvertedDoublePendulum| Balance two-link pole on cart      | 1           | 11               | inverted_double_pendulum.xml |

Sources: [gym/envs/mujoco/inverted_pendulum_v4.py:95-104](). [gym/envs/mujoco/inverted_double_pendulum_v4.py:124-133]().

### 3. Manipulation Environments

Focus on controlling robot arms to manipulate objects.

| Environment | Description                           | Action Dims | Observation Dims | XML File    |
|-------------|---------------------------------------|-------------|------------------|-------------|
| Reacher     | 2D arm reaching target                | 2           | 11               | reacher.xml |
| Pusher      | Robot arm pushing object to target    | 7           | 23               | pusher.xml  |

Sources: [gym/envs/mujoco/reacher_v4.py:130-135](). [gym/envs/mujoco/pusher_v4.py:140-145]().

## Environment Implementation

### Action and Observation Spaces

The observation and action spaces in MuJoCo environments are continuous and represented by `Box` spaces:

```mermaid
graph TD
    subgraph "Observation Space Components"
        JointPos["Joint Positions"]
        JointVel["Joint Velocities"]
        COM["Center of Mass Info\n(some environments)"]
        Contact["Contact Forces\n(some environments)"]
        Task["Task-specific Info\n(e.g., target position)"]
    end
    
    subgraph "Action Space"
        Torques["Joint Torques\n[-1, 1] range"]
    end
    
    JointPos --> ObsVector["Observation Vector"]
    JointVel --> ObsVector
    COM --> ObsVector
    Contact --> ObsVector
    Task --> ObsVector
    
    Torques --> ActionVector["Action Vector"]
    
    ObsVector --> Policy["Agent Policy"]
    Policy --> ActionVector
```

Sources: [gym/envs/mujoco/half_cheetah_v4.py:172-178](). [gym/envs/mujoco/humanoid_v4.py:259-266](). [gym/envs/mujoco/ant_v4.py:236-238]().

### Typical Control Flow

When using a MuJoCo environment, the interaction follows this pattern:

```mermaid
sequenceDiagram
    participant Agent
    participant Env as MuJoCo Environment
    participant Physics as MuJoCo Physics Engine
    
    Agent->>Env: observation, info = env.reset()
    Env->>Physics: reset_model()
    Physics-->>Env: initial state
    Env->>Env: _get_obs()
    Env-->>Agent: observation, info
    
    loop Environment Interaction
        Agent->>Env: observation, reward, terminated, truncated, info = env.step(action)
        Env->>Physics: do_simulation(action, frame_skip)
        Physics-->>Env: updated state
        Env->>Env: calculate rewards
        Env->>Env: check termination conditions
        Env->>Env: _get_obs()
        Env-->>Agent: observation, reward, terminated, truncated, info
    end
```

Sources: [gym/envs/mujoco/half_cheetah_v4.py:188-210](). [gym/envs/mujoco/humanoid_v4.py:294-314](). [gym/envs/mujoco/ant_v4.py:281-318]().

## Reward Structure

MuJoCo environments typically compose rewards from multiple components:

### Locomotion Environment Rewards

```mermaid
graph TD
    subgraph "Typical Locomotion Reward Structure"
        Forward["Forward Reward\nMovement in desired direction"]
        Control["Control Cost\nPenalty for large actions"]
        Alive["Alive Bonus\nReward for not failing"]
        Contact["Contact Cost\nPenalty for high contact forces"]
        Task["Task-specific Rewards"]
    end
    
    Forward --> TotalReward["Total Reward"]
    Control --> TotalReward
    Alive --> TotalReward
    Contact --> TotalReward
    Task --> TotalReward
```

For example, in HalfCheetah:

```
reward = forward_reward - ctrl_cost

where:
forward_reward = forward_reward_weight * x_velocity
ctrl_cost = ctrl_cost_weight * sum(action^2)
```

Sources: [gym/envs/mujoco/half_cheetah_v4.py:188-206](). [gym/envs/mujoco/ant_v4.py:281-318](). [gym/envs/mujoco/humanoid_v4.py:294-315]().

## Customization Options

MuJoCo environments (v3 and higher) support various customization parameters:

| Parameter | Description | Example Environments |
|-----------|-------------|---------------------|
| `xml_file` | Custom XML model file path | All |
| `ctrl_cost_weight` | Weight for control cost | HalfCheetah, Ant, Humanoid, etc. |
| `forward_reward_weight` | Weight for forward movement reward | HalfCheetah, Ant, Humanoid, etc. |
| `reset_noise_scale` | Noise scale for initial state randomization | All |
| `exclude_current_positions_from_observation` | Whether to include absolute position in observation | HalfCheetah, Ant, Humanoid, etc. |
| `healthy_reward` | Reward for staying in a healthy state | Hopper, Walker2d, Ant, Humanoid |
| `terminate_when_unhealthy` | Whether to end episode when unhealthy | Hopper, Walker2d, Ant, Humanoid |
| `healthy_z_range` | Z-coordinate range for being considered healthy | Hopper, Walker2d, Ant, Humanoid |

Example customization:

```python
env = gym.make(
    'HalfCheetah-v4',
    ctrl_cost_weight=0.05,                        # Reduce control cost
    forward_reward_weight=2.0,                    # Increase forward reward
    exclude_current_positions_from_observation=False  # Include position in obs
)
```

Sources: [gym/envs/mujoco/half_cheetah_v4.py:144-168](). [gym/envs/mujoco/ant_v4.py:184-228](). [gym/envs/mujoco/humanoid_v4.py:224-257]().

## Implementation Details

### Environment Initialization

All MuJoCo environments follow a similar initialization pattern:

```python
def __init__(self, **kwargs):
    # Parse environment-specific parameters
    utils.EzPickle.__init__(self, **kwargs)
    
    # Define observation space
    observation_space = Box(low=-np.inf, high=np.inf, shape=(n,), dtype=np.float64)
    
    # Initialize the MuJoCo environment with the XML model
    MujocoEnv.__init__(
        self, xml_file, frame_skip, observation_space=observation_space, **kwargs
    )
```

Sources: [gym/envs/mujoco/half_cheetah_v4.py:144-182](). [gym/envs/mujoco/reacher_v4.py:130-135]().

### Reset Method

The `reset_model` method initializes or resets the environment state:

```python
def reset_model(self):
    # Set random initial state with noise
    qpos = self.init_qpos + self.np_random.uniform(
        low=-self.reset_noise_scale, 
        high=self.reset_noise_scale, 
        size=self.model.nq
    )
    qvel = self.init_qvel + noise_on_velocity
    
    # Set the physical state
    self.set_state(qpos, qvel)
    
    # Return observation
    return self._get_obs()
```

Sources: [gym/envs/mujoco/half_cheetah_v4.py:222-237](). [gym/envs/mujoco/ant_v4.py:333-348](). [gym/envs/mujoco/reacher_v4.py:160-175]().

### Step Method

The `step` method advances the simulation and calculates rewards:

```python
def step(self, action):
    # Store state before action
    state_before = get_relevant_state()
    
    # Perform physics simulation
    self.do_simulation(action, self.frame_skip)
    
    # Get state after action
    state_after = get_relevant_state()
    
    # Calculate rewards
    reward_components = calculate_reward_components(state_before, state_after, action)
    reward = combine_reward_components(reward_components)
    
    # Check termination conditions
    terminated = check_termination_conditions()
    
    # Get observation
    observation = self._get_obs()
    
    # Return step results
    return observation, reward, terminated, False, info
```

Sources: [gym/envs/mujoco/half_cheetah_v4.py:188-210](). [gym/envs/mujoco/ant_v4.py:281-318](). [gym/envs/mujoco/reacher_v4.py:137-154]().

## Version Differences

MuJoCo environments have evolved across versions:

- **v2 and lower**: Fixed parameters, using MuJoCo-py
- **v3**: Added customization through `gym.make` kwargs, improved rendering
- **v4**: Switched from MuJoCo-py to direct MuJoCo bindings (mujoco>=2.1.3)

The key differences between `MuJocoPyEnv` (v3 and below) and `MujocoEnv` (v4):

1. `MuJocoPyEnv` uses the `mujoco_py` package and has a `sim` attribute
2. `MujocoEnv` uses direct MuJoCo bindings and has `model` and `data` attributes
3. Rendering implementation details differ between the two

Sources: [gym/envs/mujoco/half_cheetah_v3.py:24-63](). [gym/envs/mujoco/half_cheetah_v4.py:132-182](). [gym/envs/mujoco/humanoid_v4.py:172-179]().

## Further Resources

- XML model files are located in the Gym package's asset directory
- Environments can be extended by creating custom XML models
- For additional details on specific environments, see their docstrings

---

# Page: Toy Text Environments

# Toy Text Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/envs/box2d/bipedal_walker.py](gym/envs/box2d/bipedal_walker.py)
- [gym/envs/box2d/car_racing.py](gym/envs/box2d/car_racing.py)
- [gym/envs/box2d/lunar_lander.py](gym/envs/box2d/lunar_lander.py)
- [gym/envs/classic_control/acrobot.py](gym/envs/classic_control/acrobot.py)
- [gym/envs/classic_control/cartpole.py](gym/envs/classic_control/cartpole.py)
- [gym/envs/classic_control/continuous_mountain_car.py](gym/envs/classic_control/continuous_mountain_car.py)
- [gym/envs/classic_control/mountain_car.py](gym/envs/classic_control/mountain_car.py)
- [gym/envs/classic_control/pendulum.py](gym/envs/classic_control/pendulum.py)
- [gym/envs/mujoco/mujoco_env.py](gym/envs/mujoco/mujoco_env.py)
- [gym/envs/toy_text/__init__.py](gym/envs/toy_text/__init__.py)
- [gym/envs/toy_text/blackjack.py](gym/envs/toy_text/blackjack.py)
- [gym/envs/toy_text/cliffwalking.py](gym/envs/toy_text/cliffwalking.py)
- [gym/envs/toy_text/frozen_lake.py](gym/envs/toy_text/frozen_lake.py)
- [gym/envs/toy_text/taxi.py](gym/envs/toy_text/taxi.py)

</details>



Toy Text environments are simple, tabular reinforcement learning environments in OpenAI Gym that provide clean, minimalistic implementations for educational purposes. These environments serve as fundamental building blocks for learning reinforcement learning algorithms without the complexity of high-dimensional state spaces or continuous action spaces. For more complex environments, see [Classic Control Environments](#3.1), [Box2D Environments](#3.2), and [MuJoCo Environments](#3.3).

## Overview

The Toy Text environments typically feature:
- Small, discrete state and action spaces
- Deterministic or stochastic transition dynamics
- Clear reward structures
- Multiple rendering options (text-based and graphical)
- Educational value for reinforcement learning concepts

```mermaid
classDiagram
    class "Env" {
        +step(action)
        +reset()
        +render()
        +close()
        +observation_space
        +action_space
    }
    
    class "TaxiEnv" {
        +MAP: List[str]
        +locs: List[Tuple]
        +encode(taxi_row, taxi_col, pass_loc, dest_idx)
        +decode(i)
        +action_mask(state)
    }
    
    class "FrozenLakeEnv" {
        +desc: List[List[str]]
        +nrow: int
        +ncol: int
        +P: Dict[state][action]
    }
    
    class "BlackjackEnv" {
        +natural: bool
        +sab: bool
    }
    
    class "CliffWalkingEnv" {
        +shape: Tuple[int, int]
        +_cliff: np.ndarray
        +P: Dict[state][action]
    }
    
    Env <|-- TaxiEnv
    Env <|-- FrozenLakeEnv
    Env <|-- BlackjackEnv
    Env <|-- CliffWalkingEnv
```

Sources: [gym/envs/toy_text/__init__.py:1-5](), [gym/envs/toy_text/frozen_lake.py:75-156](), [gym/envs/toy_text/taxi.py:24-121](), [gym/envs/toy_text/blackjack.py:49-121](), [gym/envs/toy_text/cliffwalking.py:18-63]()

## Environment Implementations

### FrozenLake

FrozenLake is a grid-world environment where the agent must navigate from a starting position to a goal while avoiding holes in the ice. The surface is slippery, introducing stochasticity to the agent's movements.

#### Environment Description

- **Observation Space**: Discrete space with size = rows × columns
- **Action Space**: 4 discrete actions (LEFT, DOWN, RIGHT, UP)
- **Rewards**:
  - Reach goal (G): +1
  - Reach hole (H): 0
  - Reach frozen (F): 0
- **Dynamics**: When `is_slippery=True`, the agent moves in the intended direction with probability 1/3, and in each perpendicular direction with probability 1/3

```mermaid
graph TD
    subgraph "FrozenLake State Encoding"
        Start["Initial State (S)"] --> Action["Agent Takes Action"]
        Action --> SlipperyCheck{"is_slippery?"}
        SlipperyCheck -- "No" --> IntendedMove["Move in Intended Direction"]
        SlipperyCheck -- "Yes" --> ProbMove["Move According to Probabilities:
        - P(intended) = 1/3
        - P(perpendicular1) = 1/3
        - P(perpendicular2) = 1/3"]
        
        IntendedMove --> NewState["New State"]
        ProbMove --> NewState
        
        NewState --> CheckState{"State Type?"}
        CheckState -- "Frozen (F)" --> Continue["Continue Episode"]
        CheckState -- "Hole (H)" --> Terminate1["Terminate Episode (R=0)"]
        CheckState -- "Goal (G)" --> Terminate2["Terminate Episode (R=1)"]
        
        Continue --> Action
    end
```

#### Maps and Configuration

FrozenLake provides predefined maps (4×4 and 8×8) and supports custom maps:

```
4x4 Map:
SFFF  (S=Start, F=Frozen, H=Hole, G=Goal)
FHFH
FFFH
HFFG

8x8 Map:
SFFFFFFF
FFFFFFFF
FFFHFFFF
FFFFFHFF
FFFHFFFF
FHHFFFHF
FHFFHFHF
FFFHFFFG
```

The environment can also generate random valid maps with a configurable 'slipperiness' parameter.

Sources: [gym/envs/toy_text/frozen_lake.py:1-155](), [gym/envs/toy_text/frozen_lake.py:156-403]()

### Taxi

Taxi is a grid-world environment where the agent controls a taxi that must pick up a passenger from one location and drop them off at another location.

#### Environment Description

- **Observation Space**: Discrete space with 500 states (25 taxi positions × 5 passenger locations × 4 destinations)
- **Action Space**: 6 discrete actions (south, north, east, west, pickup, dropoff)
- **Rewards**:
  - Successfully deliver passenger: +20
  - Illegal pickup/dropoff: -10
  - Per timestep: -1

```mermaid
graph TD
    subgraph "Taxi State Representation"
        TE["Taxi Environment"] --> TS["Taxi State = (taxi_row, taxi_col, passenger_location, destination)"]
        TS --> Encode["encode(): Convert to Integer State"]
        TS <-- Decode["decode(): Convert from Integer State"]
    end
    
    subgraph "Taxi Episode Flow"
        Start["Initial State (Random)"] --> Action["Agent Takes Action"]
        Action --> CheckAction{"Action Type?"}
        
        CheckAction -- "Movement" --> Move["Move Taxi"]
        CheckAction -- "Pickup" --> PickupCheck{"Valid Pickup?"}
        CheckAction -- "Dropoff" --> DropoffCheck{"Valid Dropoff?"}
        
        PickupCheck -- "Yes" --> Pickup["Passenger enters taxi (loc=4)"]
        PickupCheck -- "No" --> BadPickup["Penalty (-10)"]
        
        DropoffCheck -- "At destination & passenger in taxi" --> Success["Success! (R=+20)"]
        DropoffCheck -- "At valid location & passenger in taxi" --> ValidDrop["Passenger exits at location"]
        DropoffCheck -- "Invalid location" --> BadDrop["Penalty (-10)"]
        
        Move --> NewState["New State (R=-1)"]
        Pickup --> NewState
        ValidDrop --> NewState
        BadPickup --> NewState
        BadDrop --> NewState
        
        NewState --> Action
        Success --> End["End Episode"]
    end
```

#### Map Layout

```
+---------+
|R: | : :G|  (R,G,Y,B = passenger locations)
| : | : : |  (:) = navigable space
| : : : : |  (|) = wall
| | : | : |
|Y| : |B: |
+---------+
```

Sources: [gym/envs/toy_text/taxi.py:12-121](), [gym/envs/toy_text/taxi.py:128-263]()

### Blackjack

Blackjack simulates the card game of Blackjack (also known as 21), where the player competes against a dealer.

#### Environment Description

- **Observation Space**: Tuple of (player sum, dealer showing card, usable ace)
- **Action Space**: 2 discrete actions (stick, hit)
- **Rewards**:
  - Win: +1
  - Draw: 0
  - Lose: -1
  - Win with natural blackjack: +1.5 (if `natural=True`)

```mermaid
graph TD
    subgraph "Blackjack Game Flow"
        Start["Initial State: 
        - Player: 2 cards
        - Dealer: 1 card shown, 1 hidden"] --> PlayerAction["Player's Action"]
        
        PlayerAction -- "Hit" --> DrawCard["Player Draws Card"]
        DrawCard --> CheckBust{"Player Sum > 21?"}
        CheckBust -- "Yes" --> PlayerBust["Player Busts (R=-1)"]
        CheckBust -- "No" --> PlayerAction
        
        PlayerAction -- "Stick" --> DealerTurn["Dealer's Turn"]
        DealerTurn --> DealerRule["Dealer Hits Until Sum ≥ 17"]
        DealerRule --> CheckDealerBust{"Dealer Sum > 21?"}
        
        CheckDealerBust -- "Yes" --> PlayerWin["Player Wins (R=+1)"]
        CheckDealerBust -- "No" --> CompareHands{"Compare Hands"}
        
        CompareHands -- "Player > Dealer" --> PlayerWin
        CompareHands -- "Player = Dealer" --> Draw["Draw (R=0)"]
        CompareHands -- "Player < Dealer" --> DealerWin["Dealer Wins (R=-1)"]
        
        PlayerBust --> End["End Episode"]
        PlayerWin --> End
        Draw --> End
        DealerWin --> End
    end
```

The implementation includes rules for "usable aces" (counting as 11 when beneficial) and natural blackjacks.

Sources: [gym/envs/toy_text/blackjack.py:11-47](), [gym/envs/toy_text/blackjack.py:49-108](), [gym/envs/toy_text/blackjack.py:118-163]()

### CliffWalking

CliffWalking implements the classic grid-world cliff example from reinforcement learning literature, where the agent must navigate from a starting position to a goal while avoiding falling off a cliff.

#### Environment Description

- **Observation Space**: Discrete space with size = rows × columns
- **Action Space**: 4 discrete actions (UP, RIGHT, DOWN, LEFT)
- **Rewards**:
  - Each step: -1
  - Falling off cliff: -100
- **Dynamics**: Deterministic movements in grid world

```mermaid
graph TD
    subgraph "CliffWalking Layout"
        Start["Start (3,0)"] --> Goal["Goal (3,11)"]
        
        subgraph "Grid"
            S["S - Start"]
            C["C - Cliff"]
            G["G - Goal"]
            O["o - Safe"]
        end
        
        layout["
        o o o o o o o o o o o o
        o o o o o o o o o o o o
        o o o o o o o o o o o o
        S C C C C C C C C C C G
        "]
    end
    
    subgraph "Episode Flow"
        StartState["Start at (3,0)"] --> Action["Take Action"]
        Action --> CheckPos{"Check New Position"}
        CheckPos -- "Cliff" --> Penalty["Return to Start (R=-100)"]
        CheckPos -- "Goal" --> Success["Reach Goal, End Episode"]
        CheckPos -- "Valid Position" --> Continue["Continue (R=-1)"]
        
        Penalty --> StartState
        Continue --> Action
    end
```

Sources: [gym/envs/toy_text/cliffwalking.py:18-64](), [gym/envs/toy_text/cliffwalking.py:117-145]()

## Implementation Patterns

The Toy Text environments share several implementation patterns that make them consistent and easy to understand.

### State Representation

```mermaid
graph TD
    subgraph "State Representation Approaches"
        DR["Discrete Representation"] --> IL["Integer Encoding (0 to n-1)"]
        IL --> MID["Mapping Index to Domain Meaning"]
        
        MID --> FLM["FrozenLake: Row & Column"]
        MID --> TM["Taxi: (taxi_row, taxi_col, passenger_loc, destination)"]
        MID --> CM["CliffWalking: Row & Column"]
        
        DR --> TLR["Tuple-based Representation"]
        TLR --> BM["Blackjack: (player_sum, dealer_card, usable_ace)"]
    end
```

### Transition Dynamics

All Toy Text environments use a probability transition matrix `P` that defines:
- Next state
- Reward
- Whether the episode is terminated

The structure is:
```
P[state][action] = [(probability, next_state, reward, terminated), ...]
```

For example, in the FrozenLake environment:
```python
# Structure of transition probabilities
self.P[s][a] = [(p, s', r, done), ...] 
```

Sources: [gym/envs/toy_text/frozen_lake.py:183-222](), [gym/envs/toy_text/taxi.py:141-188](), [gym/envs/toy_text/cliffwalking.py:82-143]()

## Common Functions and Methods

All Toy Text environments implement these core methods from the Gym interface:

| Method | Purpose |
|--------|---------|
| `reset()` | Reset the environment to an initial state |
| `step(action)` | Take an action and return new state, reward, terminated, truncated, and info |
| `render()` | Render the current state as text, rgb_array, or human display |
| `close()` | Clean up resources |

### Rendering Modes

Toy Text environments support multiple rendering modes:

| Mode | Description |
|------|-------------|
| `"human"` | Display in a window using pygame |
| `"rgb_array"` | Return a numpy array representing the rendered image |
| `"ansi"` | Return a text-based representation (not available in all environments) |

Sources: [gym/envs/toy_text/frozen_lake.py:270-292](), [gym/envs/toy_text/taxi.py:280-293](), [gym/envs/toy_text/blackjack.py:193-308](), [gym/envs/toy_text/cliffwalking.py:165-178]()

## Usage Example

Here's a basic example of using a Toy Text environment:

```python
import gym

# Create the FrozenLake environment
env = gym.make('FrozenLake-v1', is_slippery=True)

# Reset the environment
obs, info = env.reset()

# Run one episode
done = False
while not done:
    # Take a random action
    action = env.action_space.sample()
    
    # Execute the action
    obs, reward, terminated, truncated, info = env.step(action)
    
    # Check if the episode is done
    done = terminated or truncated
    
    # Print the current state
    env.render()

# Close the environment
env.close()
```

## Custom Configurations

Toy Text environments offer various configuration options:

### FrozenLake
- `desc`: Custom map layout
- `map_name`: Use predefined maps ("4x4" or "8x8")
- `is_slippery`: Enable/disable stochastic dynamics

### Taxi
- No specific configuration options beyond rendering mode

### Blackjack
- `natural`: Whether natural blackjack gives 1.5× reward
- `sab`: Use Sutton & Barto rules (overrides `natural`)

### CliffWalking
- No specific configuration options beyond rendering mode

Sources: [gym/envs/toy_text/frozen_lake.py:162-168](), [gym/envs/toy_text/blackjack.py:118-129]()

## Implementation Notes

### Categorical Sampling

Toy Text environments use the `categorical_sample` utility function to sample from categorical distributions:

```python
# Sample from categorical distribution [p1, p2, ..., pn]
i = categorical_sample([t[0] for t in transitions], self.np_random)
p, s, r, t = transitions[i]
```

This function is used to:
- Select initial states in `reset()`
- Sample transitions in stochastic environments

Sources: [gym/envs/toy_text/frozen_lake.py:246](), [gym/envs/toy_text/taxi.py:256](), [gym/envs/toy_text/cliffwalking.py:147]()

### Rendering Implementations

Rendering implementations use:
- Text-based rendering with `StringIO` for "ansi" mode
- Pygame for graphical rendering in "human" and "rgb_array" modes
- Images and assets stored in the `img` directory

The rendering implementations gracefully handle missing dependencies (e.g., pygame) by raising informative error messages.

Sources: [gym/envs/toy_text/frozen_lake.py:281-377](), [gym/envs/toy_text/taxi.py:292-513]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/vector/async_vector_env.py](gym/vector/async_vector_env.py)
- [gym/vector/sync_vector_env.py](gym/vector/sync_vector_env.py)
- [gym/vector/vector_env.py](gym/vector/vector_env.py)
- [gym/wrappers/README.md](gym/wrappers/README.md)
- [gym/wrappers/__init__.py](gym/wrappers/__init__.py)
- [gym/wrappers/monitoring/video_recorder.py](gym/wrappers/monitoring/video_recorder.py)
- [gym/wrappers/record_video.py](gym/wrappers/record_video.py)
- [gym/wrappers/vector_list_info.py](gym/wrappers/vector_list_info.py)
- [tests/vector/test_async_vector_env.py](tests/vector/test_async_vector_env.py)
- [tests/vector/test_sync_vector_env.py](tests/vector/test_sync_vector_env.py)
- [tests/vector/test_vector_env.py](tests/vector/test_vector_env.py)
- [tests/vector/test_vector_env_info.py](tests/vector/test_vector_env_info.py)
- [tests/wrappers/test_record_episode_statistics.py](tests/wrappers/test_record_episode_statistics.py)
- [tests/wrappers/test_record_video.py](tests/wrappers/test_record_video.py)
- [tests/wrappers/test_vector_list_info.py](tests/wrappers/test_vector_list_info.py)

</details>



This page documents advanced features in OpenAI Gym that extend its functionality for specialized use cases. These features provide additional capabilities beyond the basic environment interface, enabling more complex experimental setups and enhancing research workflows. We'll cover parallel environment execution with vector environments, video recording, environment checking, and other utilities for advanced usage patterns.

For basic usage of environments, see [Core API](#2). For information about creating custom environments, see [Development Guide](#5).

## Vector Environments

Vector environments allow running multiple environment instances in parallel, either synchronously or asynchronously. This is particularly useful for:

1. Training agents on multiple environments simultaneously, improving sample efficiency
2. Running multiple environment configurations for hyperparameter tuning
3. Collecting diverse experience from parallel environments

```mermaid
classDiagram
    class VectorEnv {
        +num_envs: int
        +single_observation_space: Space
        +single_action_space: Space
        +observation_space: BatchedSpace
        +action_space: BatchedSpace
        +reset() → batch_obs, infos
        +step(batch_actions) → batch_obs, batch_rewards, batch_terminateds, batch_truncateds, infos
        +reset_async()
        +reset_wait()
        +step_async(batch_actions)
        +step_wait()
    }
    
    class SyncVectorEnv {
        +envs: List[Env]
        +reset()
        +step(batch_actions)
        +call(name, *args, **kwargs)
    }
    
    class AsyncVectorEnv {
        +parent_pipes: List[Pipe]
        +processes: List[Process]
        +shared_memory: bool
        +reset_async()
        +reset_wait()
        +step_async(batch_actions)
        +step_wait()
    }
    
    VectorEnv <|-- SyncVectorEnv
    VectorEnv <|-- AsyncVectorEnv
```

Sources: [gym/vector/vector_env.py:12-276](), [gym/vector/sync_vector_env.py:15-236](), [gym/vector/async_vector_env.py:42-684]()

### VectorEnv Base Class

The `VectorEnv` is the abstract base class for all vector environments. It provides the interface for batched operations across multiple environments.

Key components of the `VectorEnv` class:
- **Batched spaces**: Both observation and action spaces are batched versions of the single environment spaces
- **Asynchronous API**: Provides both synchronous methods (`reset()`, `step()`) and asynchronous methods (`reset_async()`, `reset_wait()`, `step_async()`, `step_wait()`)
- **Utility methods**: `call()`, `set_attr()`, and `get_attr()` for interacting with underlying environments

Sources: [gym/vector/vector_env.py:12-276]()

### SyncVectorEnv

`SyncVectorEnv` runs multiple environments serially (one after another) within a single process.

```python
env = gym.vector.SyncVectorEnv([
    lambda: gym.make("CartPole-v1", g=9.81),
    lambda: gym.make("CartPole-v1", g=1.62)
])
observations, infos = env.reset()
```

Characteristics:
- Simpler implementation, easier to debug
- No concurrency or inter-process communication
- Lower performance for computationally expensive environments
- No shared memory overhead

Sources: [gym/vector/sync_vector_env.py:15-236]()

### AsyncVectorEnv

`AsyncVectorEnv` runs multiple environments in parallel using Python's multiprocessing, improving performance for CPU-bound environments.

```python
env = gym.vector.AsyncVectorEnv([
    lambda: gym.make("CartPole-v1", g=9.81),
    lambda: gym.make("CartPole-v1", g=1.62)
])
observations, infos = env.reset()
```

```mermaid
flowchart TD
    subgraph "Main Process"
        MainEnv["AsyncVectorEnv"]
        AsyncReset["reset_async()"]
        AsyncStep["step_async()"]
        SyncReset["reset()"]
        SyncStep["step()"]
        ResetWait["reset_wait()"]
        StepWait["step_wait()"]
    end
    
    subgraph "Worker Processes"
        Worker1["Worker Process 1"]
        Worker2["Worker Process 2"]
        Worker3["Worker Process 3"]
        Env1["Environment 1"]
        Env2["Environment 2"]
        Env3["Environment 3"]
    end
    
    subgraph "Communication"
        Pipes["Parent/Child Pipes"]
        SharedMem["Shared Memory\n(for observations)"]
    end
    
    SyncReset --> AsyncReset
    SyncReset --> ResetWait
    SyncStep --> AsyncStep
    SyncStep --> StepWait
    
    AsyncReset --> Pipes
    AsyncStep --> Pipes
    Pipes --> Worker1
    Pipes --> Worker2
    Pipes --> Worker3
    
    Worker1 --> Env1
    Worker2 --> Env2
    Worker3 --> Env3
    
    Worker1 -.-> SharedMem
    Worker2 -.-> SharedMem
    Worker3 -.-> SharedMem
    
    SharedMem -.-> ResetWait
    SharedMem -.-> StepWait
    Pipes --> ResetWait
    Pipes --> StepWait
```

Characteristics:
- Improved performance through parallelism
- Optional shared memory for efficient observation handling
- More complex implementation with process communication
- Requires careful error handling across processes

Key parameters:
- `shared_memory`: When `True`, uses shared memory for observations instead of pipes (more efficient for large observations)
- `daemon`: Controls whether worker processes are daemonic (quit when main process quits)
- `context`: Multiprocessing context to use (e.g., 'spawn', 'fork', 'forkserver')

Sources: [gym/vector/async_vector_env.py:42-684]()

### Vector Environment Info Format

Vector environments use a special format for the `info` dictionaries to handle batched environments:

```
{
    "key": np.array([val1, val2, val3, ...]),
    "_key": np.array([True, False, True, ...])  # Boolean mask indicating which environments provided this info
}
```

This format allows for efficient batching of heterogeneous information. The `VectorListInfo` wrapper can convert this to a more familiar list format if needed:

```python
env = gym.vector.make("CartPole-v1", num_envs=3)
env = gym.wrappers.VectorListInfo(env)  # Converts to list format: [{}, {}, {}]
```

Sources: [gym/vector/vector_env.py:208-258](), [gym/wrappers/vector_list_info.py:1-112]()

## Video Recording

Gym includes a video recording framework that allows capturing videos of environment renderings, useful for analysis, debugging, and visualization of agent behavior.

```mermaid
flowchart TD
    subgraph "RecordVideo Wrapper"
        RecordVideo["RecordVideo Wrapper"]
        VideoTrigger["Episode/Step Trigger"]
        Configure["Configure Recording Settings"]
        Start["start_video_recorder()"]
        CaptureFrame["capture_frame()"]
        Close["close_video_recorder()"]
    end
    
    subgraph "VideoRecorder"
        VideoRecorder["VideoRecorder"]
        Frames["recorded_frames: List"]
        WriteVideo["write_videofile()"]
        MoviePy["MoviePy Library"]
    end
    
    subgraph "Environment"
        EnvRender["env.render()"]
        RGBArray["RGB Array Output"]
    end
    
    RecordVideo --> Configure
    VideoTrigger --> Start
    Start --> VideoRecorder
    EnvRender --> RGBArray
    RGBArray --> CaptureFrame
    CaptureFrame --> Frames
    Close --> WriteVideo
    WriteVideo --> MoviePy
```

Sources: [gym/wrappers/record_video.py:1-212](), [gym/wrappers/monitoring/video_recorder.py:1-179]()

### RecordVideo Wrapper

The `RecordVideo` wrapper allows automatic recording of episodes based on triggers:

```python
env = gym.make("CartPole-v1", render_mode="rgb_array")
env = gym.wrappers.RecordVideo(
    env,
    video_folder="videos",
    episode_trigger=lambda episode_id: episode_id % 10 == 0  # Record every 10th episode
)
```

Key features:
- Can trigger recording based on episode number or step number
- Configurable video length
- Automatically adds metadata to recordings

Sources: [gym/wrappers/record_video.py:27-212]()

### Recording Triggers

Two types of triggers are supported:

1. **Episode Trigger**: Function that takes episode ID and returns True when recording should start
2. **Step Trigger**: Function that takes step ID and returns True when recording should start

The default trigger uses a capped cubic schedule that captures episodes 0, 1, 8, 27, ..., k³, ..., 1000, 2000, 3000, etc.

```python
def capped_cubic_video_schedule(episode_id):
    if episode_id < 1000:
        return int(round(episode_id ** (1.0 / 3))) ** 3 == episode_id
    else:
        return episode_id % 1000 == 0
```

Sources: [gym/wrappers/record_video.py:10-24]()

### Technical Implementation

The implementation uses:

1. `RecordVideo` wrapper that handles when to start/stop recording
2. `VideoRecorder` class that handles the actual frame capture and video writing
3. MoviePy as the backend for encoding frames into video files

Requirements:
- Environment must use a render mode of `"rgb_array"` or `"rgb_array_list"`
- MoviePy must be installed (`pip install moviepy`)

Sources: [gym/wrappers/monitoring/video_recorder.py:11-179]()

## Environment Checking

Environment checkers validate environment implementations to ensure they conform to the Gym API specifications. These are valuable for both environment developers and users to catch common mistakes.

The `PassiveEnvChecker` wrapper is automatically applied by `gym.make()` and performs runtime checks on:
- Observation and action space adherence
- Return value formats
- Action space sampling
- Reset and step API compliance

This can be disabled by passing `disable_env_checker=True` to `gym.make()`.

Sources: None provided in the excerpts, but referenced in the documentation

## Composing Advanced Features

Advanced features can be composed to create sophisticated experimental setups. Here's a visualization of how these components can be combined:

```mermaid
flowchart TD
    subgraph "Environment Creation"
        Make["gym.make()"]
        Env["Base Environment"]
    end
    
    subgraph "Vector Environment Layer"
        VecMake["gym.vector.make()"]
        AsyncVec["AsyncVectorEnv"]
        SyncVec["SyncVectorEnv"]
    end
    
    subgraph "Recording Layer"
        RecordVideo["RecordVideo"]
        RecordStats["RecordEpisodeStatistics"]
    end
    
    subgraph "Info Formatting Layer"
        VectorListInfo["VectorListInfo"]
    end
    
    Make --> Env
    VecMake --> AsyncVec
    VecMake --> SyncVec
    AsyncVec --> RecordStats
    SyncVec --> RecordStats
    RecordStats --> RecordVideo
    RecordVideo --> VectorListInfo
    
    classDef important fill:#f9f,stroke:#333,stroke-width:2px;
    class VectorListInfo,RecordVideo,AsyncVec important
```

Sources: [gym/wrappers/__init__.py:1-24](), [tests/wrappers/test_record_video.py:57-87](), [tests/wrappers/test_vector_list_info.py:1-59]()

### Wrapper Ordering Considerations

When composing multiple wrappers, the order matters:

1. `VectorListInfo` should be the outermost wrapper if used with other wrappers that operate on info dictionaries
2. `RecordEpisodeStatistics` should be applied before `VectorListInfo` but after vector environment creation
3. `RecordVideo` can be applied at various levels depending on recording needs

Incorrect wrapper order can lead to errors or unexpected behavior:

```python
# Correct order
env = gym.vector.make("CartPole-v1", num_envs=3)
env = gym.wrappers.RecordEpisodeStatistics(env)
env = gym.wrappers.VectorListInfo(env)

# Incorrect order - will raise an error
env = gym.vector.make("CartPole-v1", num_envs=3)
env = gym.wrappers.VectorListInfo(env)
env = gym.wrappers.RecordEpisodeStatistics(env)  # Error!
```

Sources: [tests/wrappers/test_record_episode_statistics.py:69-76](), [tests/wrappers/test_vector_list_info.py:40-58]()

## Advanced Monitoring and Metrics

The `RecordEpisodeStatistics` wrapper tracks episode statistics (returns, lengths, times) and is especially useful with vector environments:

```python
env = gym.vector.make("CartPole-v1", num_envs=4)
env = gym.wrappers.RecordEpisodeStatistics(env)
```

This provides metrics in the info dictionary with episode returns, lengths, and times:

```
{
    "episode": {
        "r": np.array([100.0, 0.0, 42.5, 0.0]),  # episode returns
        "l": np.array([45.0, 0.0, 12.0, 0.0]),   # episode lengths
        "t": np.array([12.3, 0.0, 3.2, 0.0])     # episode times
    },
    "_episode": np.array([True, False, True, False])  # mask
}
```

When using `VectorListInfo`, this becomes:
```
[
    {"episode": {"r": 100.0, "l": 45.0, "t": 12.3}},
    {},
    {"episode": {"r": 42.5, "l": 12.0, "t": 3.2}},
    {}
]
```

Sources: [tests/wrappers/test_record_episode_statistics.py:1-103](), [gym/wrappers/vector_list_info.py:80-111]()

## Summary of Advanced Features

The table below summarizes the key advanced features available in Gym:

| Feature | Purpose | Key Classes | Common Use Cases |
|---------|---------|-------------|------------------|
| Vector Environments | Run multiple environments in parallel | `AsyncVectorEnv`, `SyncVectorEnv` | Distributed training, sample efficiency |
| Video Recording | Capture environment visualizations | `RecordVideo`, `VideoRecorder` | Visualization, debugging, demonstrations |
| Vector Info Handling | Format information from vector environments | `VectorListInfo` | Simplify info processing, compatibility |
| Episode Statistics | Track performance metrics | `RecordEpisodeStatistics` | Monitoring, evaluation, logging |
| Environment Checking | Validate environment implementations | `PassiveEnvChecker` | Development, debugging |

These advanced features can dramatically simplify complex reinforcement learning workflows and provide powerful tools for research and development.

---

# Page: Vector Environments

# Vector Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/vector/async_vector_env.py](gym/vector/async_vector_env.py)
- [gym/vector/sync_vector_env.py](gym/vector/sync_vector_env.py)
- [gym/vector/vector_env.py](gym/vector/vector_env.py)
- [gym/wrappers/vector_list_info.py](gym/wrappers/vector_list_info.py)
- [tests/vector/test_async_vector_env.py](tests/vector/test_async_vector_env.py)
- [tests/vector/test_sync_vector_env.py](tests/vector/test_sync_vector_env.py)
- [tests/vector/test_vector_env.py](tests/vector/test_vector_env.py)
- [tests/vector/test_vector_env_info.py](tests/vector/test_vector_env_info.py)
- [tests/wrappers/test_record_episode_statistics.py](tests/wrappers/test_record_episode_statistics.py)
- [tests/wrappers/test_record_video.py](tests/wrappers/test_record_video.py)
- [tests/wrappers/test_vector_list_info.py](tests/wrappers/test_vector_list_info.py)

</details>



Vector environments allow running multiple environments in parallel, enabling efficient collection of experiences from multiple environments at once. This is particularly useful for training reinforcement learning algorithms that benefit from collecting data from multiple independent environment instances simultaneously.

Vector environments are part of OpenAI Gym's advanced features and provide a standardized way to batch environment interactions. For information about other advanced features like video recording, see [Video Recording](#4.3), or for environment validation, see [Environment Checking](#4.4).

## Overview

Vector environments manage multiple copies of an environment that run either in sequence (synchronously) or in parallel (asynchronously). They present a unified interface that makes interacting with multiple environments as simple as interacting with a single environment, but with batched inputs and outputs.

```mermaid
flowchart TD
    subgraph "Vector Environment API"
        VectorEnv["VectorEnv\n(Abstract Base Class)"]
        SyncVectorEnv["SyncVectorEnv\n(Serial Execution)"]
        AsyncVectorEnv["AsyncVectorEnv\n(Parallel Execution)"]
        
        VectorEnv --> SyncVectorEnv
        VectorEnv --> AsyncVectorEnv
    end
    
    subgraph "Single Environment"
        Env["gym.Env"]
    end
    
    subgraph "Client Code"
        Agent["Reinforcement Learning Agent"]
    end
    
    Agent -- "Batched actions" --> VectorEnv
    VectorEnv -- "Batched observations,\nrewards, terminateds,\ntruncateds, infos" --> Agent
    SyncVectorEnv -- "Creates multiple" --> Env
    AsyncVectorEnv -- "Creates multiple\nin separate processes" --> Env
```

Sources: [gym/vector/vector_env.py:12-28](), [gym/vector/sync_vector_env.py:15-28](), [gym/vector/async_vector_env.py:42-57]()

## Core Components

### VectorEnv Base Class

`VectorEnv` is the abstract base class that defines the common interface for all vector environments. It inherits from `gym.Env` and adds vector-specific functionality.

Key characteristics:
- Manages multiple environments with the same observation and action spaces
- Provides batched observations and expects batched actions
- Defines both synchronous and asynchronous methods for environment interaction
- Maintains consistent API with regular Gym environments

```mermaid
classDiagram
    class Env {
        +observation_space
        +action_space
        +reset()
        +step(action)
        +render()
        +close()
    }
    
    class VectorEnv {
        +num_envs: int
        +is_vector_env: bool
        +observation_space
        +action_space
        +single_observation_space
        +single_action_space
        +reset(seed, options)
        +step(actions)
        +reset_async(seed, options)
        +reset_wait()
        +step_async(actions)
        +step_wait()
        +call(name, *args, **kwargs)
        +get_attr(name)
        +set_attr(name, values)
        +close()
    }
    
    class SyncVectorEnv {
        +envs: List[Env]
        +observations: np.ndarray
    }
    
    class AsyncVectorEnv {
        +shared_memory: bool
        +parent_pipes: List
        +processes: List
        +observations: np.ndarray
    }
    
    Env <|-- VectorEnv
    VectorEnv <|-- SyncVectorEnv
    VectorEnv <|-- AsyncVectorEnv
```

Sources: [gym/vector/vector_env.py:12-207]()

### SyncVectorEnv

`SyncVectorEnv` runs environments serially (one after another) within the same process. While it doesn't provide the performance benefits of parallelism, it's simpler, more predictable, and useful for debugging.

Key features:
- Simpler implementation with no multiprocessing
- Runs environments sequentially in the same process
- Easier to debug and reason about
- Useful for small numbers of environments or when multiprocessing is problematic

Sources: [gym/vector/sync_vector_env.py:15-28](), [gym/vector/sync_vector_env.py:30-69]()

### AsyncVectorEnv

`AsyncVectorEnv` runs environments in parallel using multiple processes. This provides better performance for CPU-bound environments but adds complexity due to inter-process communication.

Key features:
- Parallel execution using multiprocessing
- Support for shared memory to efficiently handle large observations
- Asynchronous communication via pipes
- Better performance for CPU-bound environments

```mermaid
flowchart TD
    subgraph "AsyncVectorEnv Architecture"
        MainProcess["Main Process\n(AsyncVectorEnv)"]
        
        subgraph "Worker Processes"
            Worker1["Worker Process 1\n(Environment 1)"]
            Worker2["Worker Process 2\n(Environment 2)"]
            WorkerN["Worker Process N\n(Environment N)"]
        end
        
        subgraph "Communication"
            Pipes["Parent/Child Pipes"]
            SharedMem["Shared Memory\n(for observations)"]
        end
        
        MainProcess -- "Commands\n(reset, step, etc.)" --> Pipes
        Pipes --> Worker1 & Worker2 & WorkerN
        Worker1 & Worker2 & WorkerN -- "Results" --> Pipes
        Pipes --> MainProcess
        
        Worker1 & Worker2 & WorkerN -- "Write observations" --> SharedMem
        MainProcess -- "Read observations" --> SharedMem
    end
```

Sources: [gym/vector/async_vector_env.py:42-57](), [gym/vector/async_vector_env.py:59-115]()

## Key Concepts

### Interface and Workflow

Vector environments provide both synchronous and asynchronous interfaces:

1. **Synchronous Interface**:
   - `reset()`: Reset all environments and return initial observations
   - `step(actions)`: Send actions to all environments and return results

2. **Asynchronous Interface**:
   - `reset_async()`: Start the reset process for all environments
   - `reset_wait()`: Wait for all environments to complete reset and return results
   - `step_async(actions)`: Start the step process for all environments 
   - `step_wait()`: Wait for all environments to complete step and return results

The synchronous methods are implemented by calling the asynchronous ones in sequence.

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant VecEnv as "Vector Environment"
    participant Envs as "Sub-Environments"
    
    Agent->>VecEnv: reset()
    VecEnv->>Envs: reset all environments
    Envs-->>VecEnv: initial observations
    VecEnv-->>Agent: batched observations
    
    loop Until done
        Agent->>VecEnv: step(batched_actions)
        VecEnv->>Envs: distribute actions to environments
        Envs-->>VecEnv: observations, rewards, terminateds, truncateds, infos
        VecEnv-->>Agent: batched results
    end
```

Sources: [gym/vector/vector_env.py:51-105](), [gym/vector/vector_env.py:106-138]()

### Batched Observations and Actions

Vector environments handle batching automatically:

- Observation space: The vector environment's observation space is a batched version of the single environment's observation space
- Action space: Similarly, the action space is a batched version of the single environment's action space
- When stepping or resetting, all operations return batched results:
  - Observations: Batch of observations from all environments
  - Rewards: Array of rewards from each environment
  - Terminateds/Truncateds: Boolean arrays indicating which environments have terminated/truncated
  - Infos: Dictionary with batched information

Sources: [gym/vector/vector_env.py:25-50](), [gym/vector/vector_env.py:208-258]()

### Automatic Environment Resetting

Vector environments automatically reset sub-environments that terminate or truncate during a step. This ensures that agents can continue interacting with all environments without having to handle resets manually.

When an environment terminates or truncates:
1. The terminated/truncated flag is returned to indicate the episode ended
2. The environment is automatically reset
3. The observation from the reset is returned
4. The original final observation and info are stored in the info dictionary under 'final_observation' and 'final_info' keys

Sources: [gym/vector/async_vector_env.py:568-573](), [gym/vector/sync_vector_env.py:152-156]()

## Usage Guide

### Creating Vector Environments

There are several ways to create vector environments:

1. **Using the vector.make function**:
```python
import gym
env = gym.vector.make('CartPole-v1', num_envs=4, asynchronous=True)
```

2. **Creating directly with environment factories**:
```python
from gym.vector import AsyncVectorEnv, SyncVectorEnv

# Creating environment factories
env_fns = [lambda: gym.make('CartPole-v1') for _ in range(4)]

# Asynchronous version
async_env = AsyncVectorEnv(env_fns)

# Synchronous version
sync_env = SyncVectorEnv(env_fns)
```

Sources: [gym/vector/async_vector_env.py:47-57](), [gym/vector/sync_vector_env.py:18-28]()

### Basic Interaction Example

```python
import gym
import numpy as np

# Create a vector environment with 4 environments
env = gym.vector.make('CartPole-v1', num_envs=4)

# Reset all environments
observations, infos = env.reset(seed=42)

total_reward = 0
while True:
    # Sample random actions
    actions = np.array([env.single_action_space.sample() for _ in range(4)])
    
    # Step all environments
    observations, rewards, terminateds, truncateds, infos = env.step(actions)
    
    total_reward += rewards.sum()
    
    # If all environments are done, break
    if terminateds.all() or truncateds.all():
        break

print(f"Total reward: {total_reward}")
env.close()
```

Sources: [gym/vector/async_vector_env.py:47-57](), [gym/vector/vector_env.py:88-104](), [gym/vector/vector_env.py:127-137]()

### Handling Info Dictionaries

Vector environments use a special format for info dictionaries that enables efficient batching:

- Each key in the info dictionary has a corresponding `_key` that contains a boolean mask indicating which environments have that info
- The values for each key are batched arrays
- Any environment that doesn't provide a specific info key will have None or default values in the array

For easier handling, you can convert to a list of dictionaries using the `VectorListInfo` wrapper:

```python
import gym
from gym.wrappers import VectorListInfo

env = gym.vector.make('CartPole-v1', num_envs=4)
env = VectorListInfo(env)

observations, infos = env.reset()
# infos is now a list of dictionaries, one for each environment
```

Sources: [gym/vector/vector_env.py:208-258](), [gym/wrappers/vector_list_info.py:8-111]()

## Advanced Features

### Shared Memory in AsyncVectorEnv

For environments with large observations (like images), AsyncVectorEnv provides a shared memory option to improve performance:

```python
import gym
from gym.vector import AsyncVectorEnv

env_fns = [lambda: gym.make('CarRacing-v2', render_mode='rgb_array') for _ in range(4)]
env = AsyncVectorEnv(env_fns, shared_memory=True)
```

Shared memory avoids copying large arrays between processes, but has limitations:
- Only works with standard Gym spaces (Box, Discrete, etc.)
- Cannot be used with custom observation spaces

Sources: [gym/vector/async_vector_env.py:78-98](), [gym/vector/async_vector_env.py:117-133]()

### Custom Worker Functions

`AsyncVectorEnv` allows specifying a custom worker function to customize how worker processes handle environments:

```python
import gym
from gym.vector import AsyncVectorEnv

def custom_worker(index, env_fn, pipe, parent_pipe, shared_memory, error_queue):
    # Custom worker implementation...
    pass

env_fns = [lambda: gym.make('CartPole-v1') for _ in range(4)]
env = AsyncVectorEnv(env_fns, worker=custom_worker)
```

This advanced feature allows customizing:
- How environments are created and managed
- How steps and resets are processed
- How errors are handled

Sources: [gym/vector/async_vector_env.py:86-92](), [gym/vector/async_vector_env.py:549-614]()

### Method Calls and Property Access

Vector environments provide methods to call functions or access properties on all sub-environments:

```python
import gym
env = gym.vector.make('Pendulum-v1', num_envs=4)

# Call a method on all environments
gravity_values = env.call('gravity')

# Set an attribute on all environments
env.set_attr('gravity', [9.81, 3.72, 8.87, 1.62])

# Get an attribute from all environments
gravity_values = env.get_attr('gravity')
```

Sources: [gym/vector/vector_env.py:139-178](), [gym/vector/async_vector_env.py:348-438]()

## Practical Considerations

### Choosing Between Sync and Async

Guidelines for choosing the appropriate vector environment:

| Feature | SyncVectorEnv | AsyncVectorEnv |
|---------|---------------|----------------|
| Performance with many envs | Slower (sequential) | Faster (parallel) |
| Memory usage | Lower | Higher (multiple processes) |
| Debugging | Easier | More complex |
| Determinism | Fully deterministic | Process ordering can vary |
| Large observations | Works fine | Better with shared_memory=True |
| Custom spaces | Fully supported | Requires shared_memory=False |

Sources: [gym/vector/sync_vector_env.py:15-28](), [gym/vector/async_vector_env.py:42-57]()

### Common Pitfalls

1. **Resource Leaks**: Always call `close()` to properly clean up resources, especially important with `AsyncVectorEnv` to terminate worker processes.

2. **Custom Spaces**: When using custom observation spaces with `AsyncVectorEnv`, you must set `shared_memory=False`.

3. **Wrapper Order**: When using Vector environments with wrappers, the order matters. For example, when using `VectorListInfo` and `RecordEpisodeStatistics`, `VectorListInfo` should be the outermost wrapper.

4. **Termination Handling**: Vector environments automatically reset environments that terminate. If you need the final observation, access it from the info dictionary using the 'final_observation' key.

Sources: [gym/vector/async_vector_env.py:440-482](), [gym/vector/async_vector_env.py:125-133](), [gym/wrappers/vector_list_info.py:8-17]()

### Integration with Wrappers

Vector environments can be combined with Gym wrappers, but some wrappers require special handling:

```python
import gym
from gym.wrappers import RecordEpisodeStatistics, VectorListInfo

# Create vector environment
env = gym.vector.make('CartPole-v1', num_envs=4)

# Apply wrappers (order matters)
env = RecordEpisodeStatistics(env)
env = VectorListInfo(env)  # VectorListInfo should be outermost
```

When using wrappers with vector environments, these wrappers are particularly useful:
- `RecordEpisodeStatistics`: Tracks episode statistics (rewards, lengths, etc.)
- `VectorListInfo`: Converts the vector info format to a list of dictionaries
- `RecordVideo`: Records videos of environment episodes

Sources: [tests/wrappers/test_record_episode_statistics.py:39-67](), [tests/wrappers/test_record_video.py:70-86](), [gym/wrappers/vector_list_info.py:8-17]()

## Summary

Vector environments provide a powerful abstraction for running multiple environments in parallel, enabling more efficient data collection for reinforcement learning algorithms. By handling the complexities of batched interactions and automatic environment resetting, they simplify the implementation of algorithms that benefit from parallelism.

The two main implementations, `SyncVectorEnv` and `AsyncVectorEnv`, offer different trade-offs between simplicity and performance, allowing you to choose the best approach for your specific needs.

---

# Page: Atari Preprocessing

# Atari Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/wrappers/atari_preprocessing.py](gym/wrappers/atari_preprocessing.py)

</details>



This document details the `AtariPreprocessing` wrapper in OpenAI Gym, which standardizes observations from Atari 2600 environments for reinforcement learning algorithms. The wrapper implements the preprocessing recommendations from Machado et al. (2018) to ensure reproducibility in RL research with Atari environments.

For information about running multiple Atari environments in parallel, see [Vector Environments](#4.1).

## Overview

Atari environments present several challenges for reinforcement learning algorithms, including high-dimensional pixel observations, flickering sprites, and varied frame rates. The `AtariPreprocessing` wrapper addresses these issues by applying standardized transformations to raw Atari game frames.

```mermaid
flowchart TD
    A["Raw Atari Frame"] --> B["NoopReset"]
    B --> C["Frame Skipping"]
    C --> D["Max-Pooling"]
    D --> E["Resize to Square"]
    E --> F["Grayscale Conversion"]
    F --> G["Optional Scaling"]
    G --> H["Preprocessed Observation"]

    subgraph "Input"
        A
    end
    subgraph "Preprocessing Steps"
        B
        C
        D
        E
        F
        G
    end
    subgraph "Output"
        H
    end
```

**Title: Atari Preprocessing Pipeline**

Sources: [gym/wrappers/atari_preprocessing.py:13-28]()

## Preprocessing Stages

The `AtariPreprocessing` wrapper applies the following transformations:

1. **Noop Reset**: Executes a random number of no-operation actions (up to `noop_max`) at the beginning of each episode to introduce stochasticity in initial states.

2. **Frame Skipping**: Executes the same action for multiple consecutive frames and returns only the final observation, effectively reducing the frame rate.

3. **Max-Pooling**: Takes the element-wise maximum between the current and previous frame to address the flickering sprite problem in Atari games.

4. **Resizing**: Downsamples the observation from the original 210×160 pixels to a smaller square image (default 84×84).

5. **Grayscale Conversion**: Converts RGB observations to grayscale to reduce dimensionality.

6. **Observation Scaling**: Optionally scales pixel values from [0, 255] to [0, 1] for neural network processing.

7. **Terminal on Life Loss**: Optionally treats loss of life as a terminal state, which can help with exploration in some environments (disabled by default).

| Preprocessing Step | Default Setting | Configurable? | Purpose |
|-------------------|-----------------|--------------|---------|
| Noop Reset | Max 30 no-ops | Yes | Randomize initial state |
| Frame Skipping | 4 frames | Yes | Reduce frame rate |
| Max-Pooling | Enabled | No | Handle flickering sprites |
| Resize | 84×84 pixels | Yes | Standardize observation size |
| Grayscale | Enabled | Yes | Reduce observation dimensions |
| Scaling | Disabled | Yes | Normalize pixel values |
| Terminal on Life Loss | Disabled | Yes | Modify reward structure |

Sources: [gym/wrappers/atari_preprocessing.py:19-27]()

## Class Structure

The `AtariPreprocessing` class is a wrapper that inherits from `gym.Wrapper` and modifies the environment's step and reset methods.

```mermaid
classDiagram
    class Env {
        +observation_space: Space
        +action_space: Space
        +step(action) → obs, reward, terminated, truncated, info
        +reset(seed, options) → obs, info
    }
    
    class Wrapper {
        +env: Env
        +step(action)
        +reset(seed, options)
    }
    
    class AtariPreprocessing {
        +noop_max: int
        +frame_skip: int
        +screen_size: int
        +terminal_on_life_loss: bool
        +grayscale_obs: bool
        +grayscale_newaxis: bool
        +scale_obs: bool
        +obs_buffer: List[ndarray]
        +step(action)
        +reset(**kwargs)
        -_get_obs()
    }
    
    Env <|-- Wrapper
    Wrapper <|-- AtariPreprocessing
```

**Title: AtariPreprocessing Class Hierarchy**

Sources: [gym/wrappers/atari_preprocessing.py:13-112]()

## Configuration Parameters

The `AtariPreprocessing` wrapper accepts several parameters to customize the preprocessing:

```python
AtariPreprocessing(
    env,
    noop_max=30,
    frame_skip=4,
    screen_size=84,
    terminal_on_life_loss=False,
    grayscale_obs=True,
    grayscale_newaxis=False,
    scale_obs=False
)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `env` | gym.Env | (Required) | The Atari environment to preprocess |
| `noop_max` | int | 30 | Maximum number of no-ops at reset (0 to disable) |
| `frame_skip` | int | 4 | Number of frames to skip between observations |
| `screen_size` | int | 84 | Size of the resized square image |
| `terminal_on_life_loss` | bool | False | Whether to treat life loss as a terminal state |
| `grayscale_obs` | bool | True | Whether to convert observations to grayscale |
| `grayscale_newaxis` | bool | False | Whether to add a channel dimension to grayscale observations |
| `scale_obs` | bool | False | Whether to scale pixel values to [0,1] range |

Sources: [gym/wrappers/atari_preprocessing.py:30-56]()

## Implementation Details

### Initialization

During initialization, the wrapper:

1. Verifies that OpenCV (`cv2`) is installed
2. Checks that the environment uses "NoFrameskip" variants or has `_frameskip=1`
3. Verifies that "NOOP" is a valid action
4. Creates observation buffers for max-pooling
5. Modifies the observation space to match the preprocessed output shape

Sources: [gym/wrappers/atari_preprocessing.py:62-112]()

### Step Method

The `step` method applies preprocessing by:

1. Executing the same action for `frame_skip` frames
2. Accumulating rewards across skipped frames
3. Capturing the last two frames for max-pooling
4. Handling termination conditions (including life loss if enabled)
5. Processing the observation with `_get_obs`

```mermaid
flowchart TD
    A["step(action)"] --> B["Loop for frame_skip iterations"]
    B --> C["Execute action in environment"]
    C --> D["Accumulate reward"]
    D --> E["Check for termination"]
    E --> F["Capture frames for max-pooling"]
    F --> G["Process observation with _get_obs()"]
    G --> H["Return processed observation, reward, termination flags, info"]
```

**Title: AtariPreprocessing Step Method Flow**

Sources: [gym/wrappers/atari_preprocessing.py:119-146]()

### Reset Method

The `reset` method:

1. Resets the underlying environment
2. Performs random no-op actions for stochasticity
3. Captures the initial observation
4. Processes it through `_get_obs`

Sources: [gym/wrappers/atari_preprocessing.py:148-171]()

### Observation Processing

The `_get_obs` method:

1. Performs max-pooling between the two most recent frames
2. Resizes the observation to `screen_size × screen_size`
3. Applies grayscale conversion if enabled
4. Scales pixel values if enabled
5. Adds a channel dimension if needed

Sources: [gym/wrappers/atari_preprocessing.py:173-190]()

## Usage Example

Here's how to apply the `AtariPreprocessing` wrapper to an Atari environment:

```python
import gym
from gym.wrappers import AtariPreprocessing

# Create the raw Atari environment (using NoFrameskip version)
env = gym.make('BreakoutNoFrameskip-v4')

# Apply preprocessing
env = AtariPreprocessing(
    env,
    noop_max=30,
    frame_skip=4,
    screen_size=84,
    terminal_on_life_loss=False,
    grayscale_obs=True
)

# Use the environment
observation, info = env.reset()
for _ in range(1000):
    action = env.action_space.sample()  # Replace with your agent's policy
    observation, reward, terminated, truncated, info = env.step(action)
    if terminated or truncated:
        observation, info = env.reset()
```

## Best Practices and Considerations

1. **Always use "NoFrameskip" variants**: Apply the wrapper to "NoFrameskip" versions of Atari environments to avoid double frame skipping.

2. **Terminal on life loss**: Setting `terminal_on_life_loss=True` changes the MDP definition by making life loss a terminal state. While this can improve exploration in some games, it deviates from the original game dynamics and is not recommended by Machado et al. (2018).

3. **Memory efficiency**: If using a frame stacking wrapper, consider setting `scale_obs=False` for memory efficiency, as uint8 observations use less memory than float32.

4. **Dependencies**: The wrapper requires OpenCV (`opencv-python`) for resizing operations. If not installed, it will raise a `DependencyNotInstalled` error.

5. **Observation shape**: The shape of preprocessed observations depends on your settings:
   - With `grayscale_obs=True, grayscale_newaxis=False`: Shape is `(screen_size, screen_size)`
   - With `grayscale_obs=True, grayscale_newaxis=True`: Shape is `(screen_size, screen_size, 1)`
   - With `grayscale_obs=False`: Shape is `(screen_size, screen_size, 3)`

Sources: [gym/wrappers/atari_preprocessing.py:13-190]()

## Common Combinations

The `AtariPreprocessing` wrapper is often used in combination with:

1. **FrameStack**: To create a history of frames as a single observation
2. **ClipRewardWrapper**: To clip rewards to {-1, 0, 1}
3. **EpisodicLifeWrapper**: An alternative to `terminal_on_life_loss=True`

Together, these wrappers implement the full preprocessing pipeline used in many DeepRL papers, including the DQN paper by Mnih et al. (2015).

---

# Page: Video Recording

# Video Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/wrappers/README.md](gym/wrappers/README.md)
- [gym/wrappers/__init__.py](gym/wrappers/__init__.py)
- [gym/wrappers/monitoring/video_recorder.py](gym/wrappers/monitoring/video_recorder.py)
- [gym/wrappers/record_video.py](gym/wrappers/record_video.py)

</details>



## Purpose and Overview

The video recording system in OpenAI Gym provides functionality to automatically record videos of environment episodes or specific steps during reinforcement learning experiments. This allows researchers and developers to visualize agent behavior, create demonstrations, debug problems, and document results without manually capturing screenshots or video.

This page covers the technical details of the video recording system in OpenAI Gym, including the core components, configuration options, and usage patterns. For information about other monitoring capabilities such as statistics recording, see [Record Episode Statistics](#4.4).

Sources: [gym/wrappers/record_video.py:1-10](), [gym/wrappers/monitoring/video_recorder.py:1-10]()

## Architecture

The video recording system consists of two primary components:

1. `RecordVideo` - A high-level wrapper that determines when to start and stop recording
2. `VideoRecorder` - A low-level component that handles capturing frames and converting them to video

### Components and Workflow

```mermaid
graph TD
    subgraph "User Code"
        UC["User Code"]
    end

    subgraph "RecordVideo Wrapper"
        RV["RecordVideo"]
        ET["Episode Trigger"]
        ST["Step Trigger"]
        VM["Video Management"]
    end

    subgraph "Video Recorder"
        VR["VideoRecorder"]
        FC["Frame Capture"]
        ME["MoviePy Encoder"]
    end

    subgraph "Environment"
        ENV["Gym Environment"]
        RM["Render Method"]
    end

    UC -->|"gym.make() + wrap"| RV
    RV -->|"check trigger"| ET
    RV -->|"check trigger"| ST
    RV -->|"start/stop recording"| VM
    VM -->|"create/close"| VR
    VR -->|"capture_frame()"| FC
    FC -->|"render()"| RM
    ENV -->|"rgb_array/rgb_array_list"| FC
    VR -->|"write video"| ME
```

Sources: [gym/wrappers/record_video.py:27-39](), [gym/wrappers/monitoring/video_recorder.py:11-18]()

### Recording Flow Sequence

```mermaid
sequenceDiagram
    participant UC as User Code
    participant RV as RecordVideo
    participant ENV as Environment
    participant VR as VideoRecorder
    
    UC->>RV: create wrapper(env, video_folder, triggers)
    UC->>RV: reset()
    RV->>ENV: reset()
    RV->>RV: check trigger
    alt if recording should start
        RV->>VR: create VideoRecorder
        RV->>VR: capture_frame()
    end
    
    loop For each step
        UC->>RV: step(action)
        RV->>ENV: step(action)
        ENV-->>RV: obs, reward, terminated, truncated, info
        
        alt if recording
            RV->>VR: capture_frame()
            RV->>RV: check if should stop recording
            alt if episode ended or max length reached
                RV->>VR: close()
            end
        else if trigger condition met
            RV->>VR: create VideoRecorder
            RV->>VR: capture_frame()
        end
        
        RV-->>UC: obs, reward, terminated, truncated, info
    end
    
    UC->>RV: close()
    RV->>VR: close()
    VR->>VR: write video to disk
```

Sources: [gym/wrappers/record_video.py:92-211]()

## Core Components

### RecordVideo Wrapper

The `RecordVideo` wrapper is the primary interface for users. It wraps a Gym environment and handles the logic of when to start and stop recording based on specified triggers.

```mermaid
classDiagram
    class "RecordVideo" {
        +env: gym.Env
        +video_folder: str
        +episode_trigger: Callable
        +step_trigger: Callable
        +video_length: int
        +name_prefix: str
        +video_recorder: VideoRecorder
        +recording: bool
        +reset()
        +step(action)
        +start_video_recorder()
        +close_video_recorder()
        +_video_enabled()
    }
```

Key attributes and methods:
- `video_folder`: Directory where videos are saved
- `episode_trigger`: Function that decides if recording should start based on episode number
- `step_trigger`: Function that decides if recording should start based on step number
- `video_length`: Maximum number of frames to record (0 means entire episodes)
- `start_video_recorder()`: Initializes recording
- `close_video_recorder()`: Finalizes recording and saves video

Sources: [gym/wrappers/record_video.py:27-212]()

### VideoRecorder

The `VideoRecorder` class handles the technical aspects of capturing frames and saving them as videos.

```mermaid
classDiagram
    class "VideoRecorder" {
        +env: gym.Env
        +path: str
        +metadata_path: str
        +enabled: bool
        +frames_per_sec: int
        +recorded_frames: list
        +capture_frame()
        +close()
        +write_metadata()
    }
```

Key attributes and methods:
- `env`: The environment being recorded
- `path`: File path where the video will be saved
- `enabled`: Whether recording is active
- `recorded_frames`: List of captured frames
- `capture_frame()`: Adds the current rendered frame to the recording
- `close()`: Writes the collected frames to a video file

Sources: [gym/wrappers/monitoring/video_recorder.py:11-178]()

## Recording Triggers

The `RecordVideo` wrapper supports two types of triggers to determine when to start recording:

1. **Episode Triggers**: Based on the episode number
2. **Step Triggers**: Based on the step number

### Default Trigger: Capped Cubic Schedule

If no trigger is specified, a default episode trigger called `capped_cubic_video_schedule` is used. This function schedules recordings at specific episode indices:

```
0, 1, 4, 8, 27, 64, 125, 216, 343, 512, 729, 1000, 2000, 3000, ...
```

The pattern is:
- For episodes < 1000: Record at each perfect cube (n³)
- For episodes ≥ 1000: Record at each multiple of 1000

Sources: [gym/wrappers/record_video.py:10-24]()

## Usage Examples

### Basic Usage

To wrap an environment with the video recorder:

```python
import gym
from gym.wrappers import RecordVideo

# Create environment
env = gym.make("CartPole-v1", render_mode="rgb_array")

# Wrap with RecordVideo
env = RecordVideo(env, video_folder="videos")

# Use environment normally - videos will be recorded automatically
observation, info = env.reset()
for _ in range(1000):
    action = env.action_space.sample()
    observation, reward, terminated, truncated, info = env.step(action)
    if terminated or truncated:
        observation, info = env.reset()
env.close()
```

### Custom Recording Trigger

You can specify custom triggers:

```python
# Record every 10th episode
def custom_episode_trigger(episode_id):
    return episode_id % 10 == 0

env = RecordVideo(
    env, 
    video_folder="videos",
    episode_trigger=custom_episode_trigger
)

# Or trigger based on steps
def custom_step_trigger(step_id):
    return step_id % 1000 == 0

env = RecordVideo(
    env, 
    video_folder="videos",
    step_trigger=custom_step_trigger
)
```

### Fixed-Length Recording

By default, videos record until an episode ends. To record fixed-length snippets:

```python
env = RecordVideo(
    env, 
    video_folder="videos",
    video_length=200  # Record 200 frames at most
)
```

Sources: [gym/wrappers/record_video.py:40-60]()

## Technical Details

### Dependencies

The video recording system requires:
- `moviepy` for encoding frames into video
- Environment must support `rgb_array` or `rgb_array_list` render modes

If these requirements are not met, the recorder will automatically disable itself and print a warning.

Sources: [gym/wrappers/monitoring/video_recorder.py:41-47](), [gym/wrappers/monitoring/video_recorder.py:56-64]()

### Render Modes

The video recorder works with environments that support either:
- `rgb_array`: Returns a single frame as a NumPy array
- `rgb_array_list`: Returns a list of frames as NumPy arrays

If the environment doesn't support either of these render modes, the recorder will be disabled.

Sources: [gym/wrappers/monitoring/video_recorder.py:56-64]()

### Video Format and Metadata

Videos are saved in MP4 format. Each video also has an associated metadata JSON file that contains:
- `content_type`: Always "video/mp4"
- `episode_id`: The episode number when recording started
- `step_id`: The step number when recording started
- `empty`: Set to `true` if no frames were captured

Sources: [gym/wrappers/monitoring/video_recorder.py:96-99](), [gym/wrappers/monitoring/video_recorder.py:159-164]()

## File Structure and Naming

Videos are saved in the specified `video_folder` with names based on:
- `name_prefix`: Default is "rl-video"
- Episode ID (when using episode triggers): `{name_prefix}-episode-{episode_id}.mp4`
- Step ID (when using step triggers): `{name_prefix}-step-{step_id}.mp4`

Metadata files use the same name with a `.meta.json` extension.

Sources: [gym/wrappers/record_video.py:113-117](), [gym/wrappers/monitoring/video_recorder.py:96-99]()

## Internal Implementation Details

### Video Creation Process

```mermaid
flowchart TD
    A["Wrapper decides to record"] --> B["Create VideoRecorder instance"]
    B --> C["For each step:"]
    C --> D["Render environment"]
    D --> E["Append frame to recorded_frames"]
    E --> F["Check if recording should end"]
    F --> G{{"Should end?"}}
    G -- Yes --> H["Close VideoRecorder"]
    G -- No --> C
    H --> I["Use MoviePy to encode frames"]
    I --> J["Write MP4 file"]
    J --> K["Write metadata JSON file"]
```

Sources: [gym/wrappers/monitoring/video_recorder.py:134-173]()

### Interaction with Environment API

The `RecordVideo` wrapper carefully integrates with the Gym environment API by:

1. During `reset()`:
   - Calls the environment's reset method
   - Starts recording if triggered
   - Captures the initial frame

2. During `step()`:
   - Calls the environment's step method
   - Updates episode/step counters
   - Captures a frame if recording
   - Checks if recording should be stopped
   - Starts recording if newly triggered

3. During `close()`:
   - Ensures any active recording is properly finalized
   - Closes the underlying environment

Sources: [gym/wrappers/record_video.py:92-107](), [gym/wrappers/record_video.py:134-173](), [gym/wrappers/record_video.py:204-211]()

This integration ensures videos are properly captured without interfering with the environment's normal operation.

---

# Page: Environment Checking

# Environment Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/utils/env_checker.py](gym/utils/env_checker.py)
- [gym/utils/passive_env_checker.py](gym/utils/passive_env_checker.py)
- [gym/vector/__init__.py](gym/vector/__init__.py)
- [gym/wrappers/env_checker.py](gym/wrappers/env_checker.py)
- [gym/wrappers/normalize.py](gym/wrappers/normalize.py)
- [gym/wrappers/order_enforcing.py](gym/wrappers/order_enforcing.py)
- [tests/wrappers/test_normalize.py](tests/wrappers/test_normalize.py)

</details>



The Environment Checking system in OpenAI Gym provides mechanisms to validate that environments correctly implement the Gym API. It helps environment developers identify issues in their implementations and ensures compatibility with learning algorithms. The system consists of both active (invasive) and passive checking approaches.

For information about creating custom environments, see [Creating Custom Environments](#5.1). For testing environments beyond just validation, see [Testing Environments](#5.2).

## Overview of Environment Checking

Environment checking in Gym serves two main purposes:
1. **Development validation**: Helps environment creators ensure their environments follow the Gym specifications
2. **Runtime safety**: Catches potential issues during environment operation that could lead to bugs

The system is split into two primary components:
- **Invasive checking**: Explicitly tests environments by calling their methods
- **Passive checking**: Monitors environment behavior during normal usage

```mermaid
flowchart TD
    subgraph "Environment Checking System"
        direction TB
        A["Invasive Checking\n(check_env function)"] -->|"Tests API compliance"| C["Environment Implementation"]
        C -->|"Used by"| B["Passive Checking\n(PassiveEnvChecker wrapper)"]
        B -->|"Monitors at runtime"| D["Environment Usage"]
    end
    
    subgraph "Checked Components"
        E["Observation Space"]
        F["Action Space"]
        G["Reset Method"]
        H["Step Method"]
        I["Render Method"]
    end
    
    A --> E & F & G & H & I
    B --> E & F & G & H & I
```

Sources: [gym/utils/env_checker.py:255-310](), [gym/wrappers/env_checker.py:1-56](), [gym/utils/passive_env_checker.py:1-321]()

## Invasive Environment Checking

The invasive environment checking system actively tests environments by calling their methods with test inputs. This is primarily implemented through the `check_env()` function, which performs a comprehensive validation of an environment's API implementation.

### The `check_env()` Function

The `check_env()` function is the main entry point for invasive environment checking:

```mermaid
flowchart TD
    start["check_env(env)"] --> check_inherit["Check env inherits from gym.Env"]
    check_inherit --> check_spaces["Check action and observation spaces"]
    check_spaces --> check_reset["Test reset method"]
    check_reset --> check_step["Test step method"]
    check_step --> check_render["Test render method"]
    check_render --> end["Return (success or warnings)"]

    subgraph "Space Checking"
        s1["Validate space types"]
        s2["Check Box space limits"]
        s3["Check space shapes"]
    end

    subgraph "Reset Checking"
        r1["Verify reset accepts seed"]
        r2["Check reset accepts options"]
        r3["Verify return format (obs, info)"]
        r4["Check obs is in observation_space"]
    end

    subgraph "Step Checking"
        st1["Call step with sampled action"]
        st2["Verify return format"]
        st3["Check obs is in observation_space"]
        st4["Validate reward type"]
        st5["Verify terminated/truncated are boolean"]
    end

    check_spaces --> s1 & s2 & s3
    check_reset --> r1 & r2 & r3 & r4
    check_step --> st1 & st2 & st3 & st4 & st5
```

Sources: [gym/utils/env_checker.py:255-310]()

### Space Checking in Invasive Mode

The invasive checker validates both action and observation spaces:

1. **Type validation**: Ensures spaces are valid Gym space types (Box, Discrete, etc.)
2. **Limit validation**: For Box spaces, checks that limits are reasonable (not infinite)
3. **Shape validation**: Validates that space shapes match declared dimensions
4. **Normalization checks**: For action spaces, recommends using normalized ranges [-1,1] or [0,1]

Sources: [gym/utils/env_checker.py:217-252]()

### Reset Method Checking

The reset method validation ensures:

1. **Seed support**: Verifies that reset accepts a seed parameter for reproducibility
2. **Options support**: Checks that reset accepts an options parameter
3. **Return format**: Validates that reset returns (observation, info)
4. **Determinism**: With same seed, checks that reset produces same observations
5. **Random state**: Validates that the environment's RNG state changes with different seeds

Sources: [gym/utils/env_checker.py:62-128](), [gym/utils/env_checker.py:192-215]()

### Step Method Checking

Step method validation ensures:

1. **Input handling**: Verifies that step accepts actions from the action space
2. **Output format**: Ensures step returns (obs, reward, terminated, truncated, info)
3. **Observation validation**: Checks that observations are within the observation space
4. **Reward validation**: Verifies rewards are numeric values (not NaN or inf)
5. **Termination signals**: Ensures terminated and truncated are boolean values

Sources: [gym/utils/env_checker.py:303-304]()

## Passive Environment Checking

Passive environment checking monitors environment behavior during normal operation. It's implemented through the `PassiveEnvChecker` wrapper and supporting functions in `passive_env_checker.py`.

### The PassiveEnvChecker Wrapper

```mermaid
classDiagram
    class Wrapper {
        +env: Env
        +step(action)
        +reset(seed, options)
        +render()
    }
    
    class PassiveEnvChecker {
        -checked_reset: bool
        -checked_step: bool
        -checked_render: bool
        +step(action)
        +reset(**kwargs)
        +render(*args, **kwargs)
    }
    
    Wrapper <|-- PassiveEnvChecker
    
    class env_reset_passive_checker {
        <<function>>
    }
    
    class env_step_passive_checker {
        <<function>>
    }
    
    class env_render_passive_checker {
        <<function>>
    }
    
    PassiveEnvChecker --> env_reset_passive_checker: uses
    PassiveEnvChecker --> env_step_passive_checker: uses
    PassiveEnvChecker --> env_render_passive_checker: uses
```

Sources: [gym/wrappers/env_checker.py:13-56](), [gym/utils/passive_env_checker.py:170-320]()

The `PassiveEnvChecker` wrapper:
1. Performs initial validation of action and observation spaces
2. Intercepts the first call to each of `reset()`, `step()`, and `render()` to check them
3. Logs warnings for potential issues rather than raising exceptions
4. Only checks each method once to minimize overhead during runtime

### Integration with Environment Creation

The passive checker is automatically applied as a wrapper during environment creation through `gym.make()`, unless explicitly disabled:

```mermaid
flowchart TD
    A["gym.make('EnvID')"] --> B["Look up environment in registry"]
    B --> C["Create environment instance"]
    C --> D["Apply default wrappers"]
    D --> |"Unless disabled"| E["Apply PassiveEnvChecker"]
    E --> F["Return wrapped environment"]
    
    subgraph "Environment Checking"
        E --> G["Check spaces\non first access"]
        E --> H["Check reset\non first call"]
        E --> I["Check step\non first call"]
        E --> J["Check render\non first call"]
    end
```

Sources: [gym/vector/__init__.py:12-73]()

## Common Checks Across Both Systems

Both the invasive and passive checking systems perform similar validations on environment components:

### Observation Space Checks

1. **Type validation**: Ensures observations match declared space types
2. **Shape checking**: Validates observation dimensions match space shapes
3. **Bound checking**: Verifies observations are within declared bounds
4. **Special cases**:
   - For images: Recommends uint8 dtype and [0, 255] range
   - For vectors: Recommends 1D shape

Sources: [gym/utils/passive_env_checker.py:11-46](), [gym/utils/passive_env_checker.py:122-167]()

### Action Space Checks

1. **Type validation**: Ensures actions match declared space types
2. **Shape checking**: Validates action dimensions match space shapes
3. **Bound checking**: Verifies actions are within declared bounds
4. **Normalization**: Recommends normalized ranges for continuous actions

Sources: [gym/utils/passive_env_checker.py:50-66](), [gym/utils/env_checker.py:217-252]()

### Step Method Checks

Both systems validate the step method by:
1. Checking return format (observation, reward, terminated, truncated, info)
2. Validating each component's type and value constraints
3. Verifying observations are within the observation space
4. Ensuring rewards are numeric and finite
5. Checking that terminated and truncated are boolean values

Sources: [gym/utils/passive_env_checker.py:211-265]()

### Reset Method Checks

Both systems validate the reset method by:
1. Checking return format (observation, info)
2. Verifying the observation is within the observation space
3. Ensuring info is a dictionary
4. Validating seed handling for reproducibility

Sources: [gym/utils/passive_env_checker.py:170-208]()

## Usage Examples

### Using Invasive Checking

To explicitly validate a custom environment:

```python
import gym
from gym.utils.env_checker import check_env

# Create your custom environment
env = MyCustomEnv()

# Validate the environment (will raise assertions on failure)
check_env(env)

# Optional: Skip render checks if rendering is not important
check_env(env, skip_render_check=True)
```

### Disabling Passive Checking

When creating environments with `gym.make()`, passive checking is enabled by default. To disable it:

```python
# Create environment with passive checking disabled
env = gym.make('CartPole-v1', disable_env_checker=True)

# For vector environments
vec_env = gym.vector.make('CartPole-v1', num_envs=4, disable_env_checker=True)
```

## Implementation Details

The environment checking system is built on several key components:

1. **Space Checking Functions**:
   - `check_observation_space()` and `check_action_space()` in passive_env_checker.py
   - Custom validation for Box, Discrete, MultiDiscrete, MultiBinary, Tuple, and Dict spaces

2. **Data Equivalence Checking**:
   - `data_equivalence()` function compares observations for equality
   - Handles nested structures like dictionaries, tuples, and numpy arrays

3. **Seed Validation**:
   - `check_reset_seed()` ensures proper RNG state management
   - Validates deterministic behavior with identical seeds

4. **API Deprecation Checks**:
   - `check_seed_deprecation()` warns about using deprecated seed function
   - `check_reset_return_info_deprecation()` checks for outdated reset API usage

Sources: [gym/utils/env_checker.py:33-190](), [gym/utils/passive_env_checker.py:69-119]()

## Integration with Vector Environments

The environment checking system also works with vector environments:

1. For `AsyncVectorEnv` and `SyncVectorEnv`, the checker is only applied to the first sub-environment
2. This reduces overhead while still catching common API issues
3. The `gym.vector.make()` function handles this optimization automatically

Sources: [gym/vector/__init__.py:45-72]()

## Common Issues Detected

The environment checking system helps identify several common issues:

| Issue | Description | Checker Type |
|-------|-------------|--------------|
| Incorrect space type | Observation or action space has wrong type | Both |
| Infinite bounds | Box space has -inf or inf bounds | Both |
| Incorrect reset returns | Reset doesn't return (obs, info) tuple | Both |
| Non-deterministic reset | Reset with same seed gives different results | Invasive |
| Incorrect step returns | Step doesn't return (obs, reward, terminated, truncated, info) | Both |
| Non-numeric reward | Reward is not a numeric value | Both |
| Non-boolean termination | Terminated or truncated is not a boolean | Both |
| Missing render modes | No render_modes in environment metadata | Both |
| Missing render_fps | No render_fps in environment metadata | Both |
| Observation out of bounds | Observation not within declared space | Both |

## Conclusion

The Environment Checking system in OpenAI Gym ensures that environments correctly implement the Gym API and exhibit expected behavior. By providing both invasive and passive checking mechanisms, it supports both development-time validation and runtime safety. Proper environment validation is essential for ensuring that reinforcement learning algorithms work correctly with custom environments.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [gym/error.py](gym/error.py)
- [gym/logger.py](gym/logger.py)
- [gym/version.py](gym/version.py)
- [py.Dockerfile](py.Dockerfile)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test_requirements.txt](test_requirements.txt)

</details>



This guide provides information for developers who want to contribute to the OpenAI Gym codebase or create custom environments. It covers development setup, contribution guidelines, code quality standards, testing procedures, and common development workflows.

For details on creating custom environments, see [Creating Custom Environments](#5.1).
For testing environments, see [Testing Environments](#5.2).
For example agents that interact with Gym environments, see [Example Agents](#5.3).

## Development Setup

### Dependencies

Gym has several dependency groups depending on what you're working with:

- **Core dependencies**: Required for basic functionality
- **Environment-specific dependencies**: Required for specific environment types
- **Testing dependencies**: Required for running tests

The core dependencies are defined in [requirements.txt:1-6]():

```
numpy>=1.18.0
cloudpickle>=1.2.0
importlib_metadata>=4.8.0; python_version < '3.10'
gym_notices>=0.0.4
dataclasses==0.8; python_version == '3.6'
```

Environment-specific dependencies are organized in extras in [setup.py:15-23]():

| Environment Type | Dependencies |
|-----------------|--------------|
| `atari` | `ale-py~=0.8.0` |
| `box2d` | `box2d-py==2.3.5`, `pygame==2.1.0`, `swig==4.*` |
| `classic_control` | `pygame==2.1.0` |
| `mujoco_py` | `mujoco_py<2.2,>=2.1` |
| `mujoco` | `mujoco==2.2`, `imageio>=2.14.1` |
| `toy_text` | `pygame==2.1.0` |
| `other` | `lz4>=3.1.0`, `opencv-python>=3.0`, `matplotlib>=3.0`, `moviepy>=1.0.0` |

Sources: [setup.py:15-23](), [requirements.txt:1-15]()

### Installation for Development

To install Gym for development:

```bash
git clone https://github.com/openai/gym.git
cd gym
pip install -e .
```

For development with all dependencies:

```bash
pip install -e .[all]
```

For testing:

```bash
pip install -e .[testing]
```

Sources: [setup.py:50-90]()

## Contribution Guidelines

According to [CONTRIBUTING.md:3-14](), Gym is currently accepting:

- Bug reports (with the caveat that changing environment behavior should be minimized)
- Pull requests for bug fixes
- Documentation improvements

Notably, Gym is **NOT** accepting:

- New environments
- New features

If you wish to create a Gym environment, follow the instructions in [Creating Custom Environments](#5.1). You can add it to the list of third-party environments rather than to the core codebase.

Sources: [CONTRIBUTING.md:3-19]()

## Development Workflow

The following diagram illustrates the typical development workflow for contributing to Gym:

```mermaid
graph TD
    DevA["Developer"] --> LocalDev["Local Development"]
    LocalDev --> GitClone["git clone openai/gym"]
    GitClone --> GitCheckout["git checkout -b feature"]
    GitCheckout --> CodeMod["Code Modifications"]
    CodeMod --> QualityChecks["Run Quality Checks"]
    QualityChecks --> PreCommit["pre-commit run --all-files"]
    PreCommit --> PyTest["pytest"]
    PyTest --> SubmitPR["Submit PR"]
    SubmitPR --> GitHubCI["GitHub CI"]
    GitHubCI --> PreCommitYML[".github/workflows/pre-commit.yml"]
    GitHubCI --> BuildYML[".github/workflows/build.yml"]
    BuildYML --> Dockerfile["py.Dockerfile"]
    Dockerfile --> DockerTests["Tests in Docker"]
    DockerTests --> PRReview["PR Review & Merge"]
```

Sources: [.github/workflows/build.yml:1-21](), [.github/workflows/pre-commit.yml:1-20](), [py.Dockerfile:1-32](), [CONTRIBUTING.md:20-46]()

## Code Quality Standards

### Pre-commit Hooks

Gym uses Git hooks to run code quality checks automatically before each commit. The hooks are defined in [.pre-commit-config.yaml:2-56]() and include formatters, linters, and type checkers.

To set up pre-commit hooks:

```bash
pip install pre-commit
pre-commit install
```

To run the hooks manually:

```bash
pre-commit run --all-files
```

The following diagram shows the code quality tools used in Gym:

```mermaid
graph TD
    PreCommit["pre-commit"] --> ToolConfig["Tool Configuration"]
    ToolConfig --> PreCommitConfig[".pre-commit-config.yaml"]
    PreCommit --> CodeFmt["Code Formatters"]
    CodeFmt --> Black["black (PEP 8)"]
    CodeFmt --> Isort["isort (import sorting)"]
    PreCommit --> CodeLint["Code Linters"]
    CodeLint --> Flake8["flake8 (syntax errors)"]
    CodeLint --> Codespell["codespell (spelling)"]
    PreCommit --> TypeCheck["Type Checking"]
    TypeCheck --> Pyright["pyright"]
    Pyright --> PyprojectToml["pyproject.toml"]
    PreCommit --> DocCheck["Documentation"]
    DocCheck --> Pydocstyle["pydocstyle (Google style)"]
```

Sources: [.pre-commit-config.yaml:3-56](), [CONTRIBUTING.md:36-42]()

### Type Checking

Gym uses `pyright` for type checking, configured in [pyproject.toml:1-40](). Type checking is part of the pre-commit process.

To add typing to more modules:

1. Update the `include` list in [pyproject.toml:3-6]()
2. Run `pyright --project=pyproject.toml` to check

Sources: [pyproject.toml:1-40](), [CONTRIBUTING.md:23-34]()

### Documentation Standards

According to [CONTRIBUTING.md:47-55](), Gym uses Google docstring style. All new functions require either:

- A short docstring (a single line explaining the purpose)
- A multiline docstring documenting each argument and return type

Example of a proper Google-style docstring:

```python
def function_with_types_in_docstring(param1, param2):
    """Example function with docstring.
    
    Args:
        param1: The first parameter.
        param2: The second parameter.
        
    Returns:
        The return value.
    """
    return param1 + param2
```

To check docstrings:

```bash
pydocstyle --source --explain --convention=google
```

Sources: [CONTRIBUTING.md:47-55](), [.pre-commit-config.yaml:29-38]()

## Testing

### Running Tests Locally

To run tests locally:

```bash
pip install -e .[testing]
pytest
```

The testing dependencies are defined in [setup.py:26-30]() and include all environment dependencies plus pytest.

### CI Pipeline

The CI pipeline is defined in [.github/workflows/build.yml:1-21]() and [.github/workflows/pre-commit.yml:1-20](). It runs:

- Pre-commit hooks on all files
- Tests on multiple Python versions (3.6, 3.7, 3.8, 3.9, 3.10) in Docker containers

Tests run in Docker containers defined in [py.Dockerfile:1-32]() to ensure consistent environments across different Python versions.

Sources: [.github/workflows/build.yml:1-21](), [.github/workflows/pre-commit.yml:1-20](), [py.Dockerfile:1-32](), [test_requirements.txt:1-9]()

## Error Handling System

Gym defines a hierarchy of custom exceptions in [gym/error.py:1-194]() for various error cases:

```mermaid
graph TD
    BaseError["Error"] --> Unreg["Unregistered"]
    Unreg --> UnregEnv["UnregisteredEnv"]
    UnregEnv --> NamespaceNotFound["NamespaceNotFound"]
    UnregEnv --> NameNotFound["NameNotFound"]
    UnregEnv --> VersionNotFound["VersionNotFound"]
    
    BaseError --> DeprecatedEnv["DeprecatedEnv"]
    BaseError --> RegError["RegistrationError"]
    BaseError --> UnseedableEnv["UnseedableEnv"]
    BaseError --> DependencyNotInstalled["DependencyNotInstalled"]
    BaseError --> UnsupportedMode["UnsupportedMode"]
    BaseError --> ResetNeeded["ResetNeeded"]
    BaseError --> ResetNotAllowed["ResetNotAllowed"]
    BaseError --> InvalidAction["InvalidAction"]
```

This error hierarchy handles various situations:
- Environment registration issues (`UnregisteredEnv`, `NamespaceNotFound`, etc.)
- API usage errors (`ResetNeeded`, `ResetNotAllowed`, `InvalidAction`)
- Dependency issues (`DependencyNotInstalled`)
- Compatibility issues (`DeprecatedEnv`)

Sources: [gym/error.py:1-194]()

## Logging System

Gym provides a logging system in [gym/logger.py:1-73]() with different levels:

```mermaid
graph TD
    LoggerModule["gym/logger.py"] --> LogLevels["Logging Levels"]
    LogLevels --> DebugLevel["DEBUG (10)"]
    LogLevels --> InfoLevel["INFO (20)"]
    LogLevels --> WarnLevel["WARN (30)"]
    LogLevels --> ErrorLevel["ERROR (40)"]
    LogLevels --> DisabledLevel["DISABLED (50)"]
    
    LoggerModule --> LogFunctions["Logging Functions"]
    LogFunctions --> DebugFunc["debug()"]
    LogFunctions --> InfoFunc["info()"]
    LogFunctions --> WarnFunc["warn()"]
    LogFunctions --> ErrorFunc["error()"]
    LogFunctions --> SetLevelFunc["set_level()"]
```

Usage example:

```python
import gym.logger as logger

# Set logging level
logger.set_level(logger.DEBUG)  # Show all messages
logger.set_level(logger.INFO)   # Show info, warn, error
logger.set_level(logger.WARN)   # Show warn, error (default)
logger.set_level(logger.ERROR)  # Show only error
logger.set_level(logger.DISABLED)  # Disable all messages

# Log messages
logger.debug("Debug message")
logger.info("Info message")
logger.warn("Warning message")
logger.error("Error message")
logger.deprecation("Deprecation warning")  # Special case for deprecation warnings
```

Sources: [gym/logger.py:1-73]()

## Version Management

The Gym version is defined in [gym/version.py:1]() as `VERSION = "0.26.2"` and follows semantic versioning (MAJOR.MINOR.PATCH).

This version is referenced in [setup.py:7-12]() during the package build process to ensure consistency.

Sources: [gym/version.py:1](), [setup.py:7-12]()

## Conclusion

This Development Guide provides the essential information needed to contribute to Gym effectively. Remember to follow the established code quality standards, run tests, and adhere to the contribution guidelines. For more specific tasks, refer to the related pages on creating and testing environments.

If you encounter any issues during development, please refer to the [Core API](#2) documentation for more details on the fundamental classes and interfaces that form the backbone of the Gym architecture.

---

# Page: Creating Custom Environments

# Creating Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/core.py](gym/core.py)
- [gym/envs/__init__.py](gym/envs/__init__.py)
- [gym/envs/registration.py](gym/envs/registration.py)
- [tests/test_core.py](tests/test_core.py)

</details>



This page explains how to build your own custom environments for OpenAI Gym. The Gym library provides a standardized interface for reinforcement learning environments, and creating custom environments allows you to apply reinforcement learning algorithms to new problems. This guide covers the essential steps: implementing the core Env interface, defining observation and action spaces, and registering your environment with Gym's registry system.

For information about how to test your custom environments, see [Testing Environments](#5.2).

## Understanding the Env Interface

All Gym environments inherit from the `Env` class which defines a standard interface. Custom environments must implement this interface to be compatible with the Gym ecosystem.

```mermaid
classDiagram
    class Env {
        +observation_space: Space
        +action_space: Space
        +metadata: dict
        +reward_range: tuple
        +render_mode: Optional[str]
        +step(action) → observation, reward, terminated, truncated, info
        +reset(seed, options) → observation, info
        +render() → Optional[RenderFrame]
        +close()
    }
    
    class CustomEnv {
        +observation_space: Space
        +action_space: Space
        +step(action)
        +reset(seed, options)
        +render()
        +close()
    }
    
    Env <|-- CustomEnv
```

**Environment Lifecycle Diagram:**

```mermaid
flowchart TD
    A["Initialize Environment"] --> B["Define Spaces"]
    B --> C["Implement reset()"]
    C --> D["Implement step()"]
    D --> E["Implement render()"]
    E --> F["Implement close()"]
    F --> G["Register Environment"]
    
    H["User Code"] -->|"gym.make('YourEnv-v0')"| I["Environment Instance"]
    I -->|"env.reset()"| J["Initial State"]
    J -->|"env.step(action)"| K["Next State"]
    K -->|"Loop"| J
    K -->|"Terminal State"| L["Episode End"]
    L -->|"env.close()"| M["Cleanup"]
```

Sources: [gym/core.py:35-194]()

## Basic Structure of a Custom Environment

To create a custom environment, you need to subclass `gym.Env` and implement four key methods: `reset()`, `step()`, `render()`, and `close()`. You also need to define the observation and action spaces.

### Required Properties

Every environment must define:

| Property | Description | Example |
|----------|-------------|---------|
| `observation_space` | Defines valid observations | `spaces.Box(low=0, high=255, shape=(64, 64, 3), dtype=np.uint8)` |
| `action_space` | Defines valid actions | `spaces.Discrete(4)` |
| `metadata` | Contains rendering modes and other info | `{"render_modes": ["human", "rgb_array"]}` |

### Required Methods

| Method | Purpose | Return Value |
|--------|---------|--------------|
| `reset(seed=None, options=None)` | Initialize environment state | `(observation, info)` |
| `step(action)` | Transition to next state | `(observation, reward, terminated, truncated, info)` |
| `render()` | Generate visualization | Render frame (based on render_mode) |
| `close()` | Clean up resources | None |

### Minimal Template

Here's a basic template for implementing a custom environment:

```python
import gym
from gym import spaces
import numpy as np

class CustomEnv(gym.Env):
    metadata = {'render_modes': ['human', 'rgb_array'], 'render_fps': 30}
    
    def __init__(self, render_mode=None):
        self.observation_space = spaces.Box(low=0, high=255, 
                                          shape=(HEIGHT, WIDTH, 3), dtype=np.uint8)
        self.action_space = spaces.Discrete(4)
        self.render_mode = render_mode
        
    def reset(self, seed=None, options=None):
        # Initialize state
        super().reset(seed=seed)
        # ... initialization code ...
        observation = self._get_obs()
        info = {}
        return observation, info
        
    def step(self, action):
        # Execute action and determine new state
        # ... state transition code ...
        observation = self._get_obs()
        reward = self._get_reward()
        terminated = self._is_terminated()
        truncated = self._is_truncated()
        info = {}
        return observation, reward, terminated, truncated, info
    
    def render(self):
        if self.render_mode == 'human':
            # Render to a window
            pass
        elif self.render_mode == 'rgb_array':
            # Return an RGB array
            return np.array(...)
        return None
        
    def close(self):
        # Clean up resources
        pass
```

Sources: [gym/core.py:35-194](), [tests/test_core.py:10-31]()

## Defining Spaces

Spaces define the format of valid observations and actions in your environment. Gym provides various space types to represent different kinds of values.

```mermaid
classDiagram
    class Space {
        +shape: Optional[Tuple[int]]
        +dtype: np.dtype
        +sample()
        +contains(x): bool
    }
    
    Space <|-- Box
    Space <|-- Discrete
    Space <|-- MultiDiscrete
    Space <|-- MultiBinary
    Space <|-- Dict
    Space <|-- Tuple
    
    class Box {
        +low: np.ndarray
        +high: np.ndarray
    }
    
    class Discrete {
        +n: int
    }
    
    class Dict {
        +spaces: Dict[str, Space]
    }
    
    class Tuple {
        +spaces: List[Space]
    }
```

### Common Space Types

| Space Type | Description | Use Case |
|------------|-------------|----------|
| `spaces.Box(low, high, shape, dtype)` | Continuous values within bounds | Position, velocity, images |
| `spaces.Discrete(n)` | Integers from 0 to n-1 | Categorical choices |
| `spaces.MultiDiscrete([n1, n2, ...])` | Product of Discrete spaces | Multi-axis discrete controls |
| `spaces.MultiBinary(n)` | Vector of binary values | On/off switches |
| `spaces.Dict({"key1": space1, ...})` | Dictionary of spaces | Structured observations |
| `spaces.Tuple((space1, space2, ...))` | Tuple of spaces | Compound observations |

Sources: [gym/core.py:61-70]()

## Implementing Core Methods

### The `reset()` Method

The `reset()` method initializes the environment to its starting state. It should:

1. Accept a random seed to enable reproducibility
2. Reset all environment state variables
3. Return the initial observation and an info dictionary

```python
def reset(self, seed=None, options=None):
    # Set the random seed if provided
    super().reset(seed=seed)
    
    # Reset environment state
    self.state = self._initial_state()
    
    # Return observation and info
    observation = self._get_obs()
    info = {}
    return observation, info
```

Sources: [gym/core.py:117-152]()

### The `step()` Method

The `step()` method advances the environment based on the provided action. It should:

1. Apply the action to change the environment state
2. Calculate the reward for the transition
3. Determine if the episode is terminated (reached a goal or failure state)
4. Determine if the episode is truncated (e.g., reached time limit)
5. Return observation, reward, terminated, truncated, and info

```python
def step(self, action):
    # Validate action (optional)
    assert self.action_space.contains(action), f"Invalid action: {action}"
    
    # Update state based on action
    self._update_state(action)
    
    # Get new observation
    observation = self._get_obs()
    
    # Calculate reward
    reward = self._calculate_reward()
    
    # Check if episode is done
    terminated = self._is_terminal_state()  # Natural terminal state
    truncated = self._is_truncated()        # E.g., time limit reached
    
    # Additional info
    info = {}
    
    return observation, reward, terminated, truncated, info
```

Sources: [gym/core.py:86-115]()

### The `render()` Method

The `render()` method provides a visualization of the environment. Different render modes can be supported:

```python
def render(self):
    if self.render_mode is None:
        return None
        
    if self.render_mode == "human":
        # Display the environment in a window
        self._render_to_window()
        return None
        
    elif self.render_mode == "rgb_array":
        # Return an RGB image as a numpy array
        return self._render_frame()
```

Sources: [gym/core.py:153-176]()

## Registering Your Environment

To make your environment available through `gym.make()`, you need to register it with Gym's registry system.

```mermaid
flowchart TD
    A["Custom Environment Implementation"] --> B["Register with gym.register()"]
    B --> C["Store in Registry"]
    D["User Code"] -->|"gym.make('YourEnv-v0')"| E["Look up in Registry"]
    E --> F["Create Environment Instance"]
    
    subgraph "Registration Process"
        B
        C
    end
    
    subgraph "Usage Process"
        E
        F
    end
```

### Basic Registration

```python
from gym.envs.registration import register

register(
    id="YourEnv-v0",
    entry_point="yourmodule.envs:YourEnv",
    max_episode_steps=1000,
    reward_threshold=200.0,
)
```

### Registration Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `id` | Unique identifier for the environment | `"CartPole-v1"` |
| `entry_point` | Module path to environment class | `"gym.envs.classic_control.cartpole:CartPoleEnv"` |
| `max_episode_steps` | Episode termination after N steps | `500` |
| `reward_threshold` | Score threshold to consider solved | `475.0` |
| `nondeterministic` | If environment has inherent randomness | `False` |
| `order_enforce` | If to enforce order of reset/step calls | `True` |
| `autoreset` | If to automatically reset at episode end | `False` |
| `kwargs` | Arguments passed to environment constructor | `{"map_name": "8x8"}` |

Sources: [gym/envs/registration.py:434-468](), [gym/envs/__init__.py:10-50]()

### Registration Locations

You can register your environment in two ways:

1. **Directly in your code**: Call `register()` before using `gym.make()`.

2. **Via entry points**: For installable packages, use setuptools entry points:
   ```python
   # in setup.py
   setup(
       # ...
       entry_points={
           'gym.envs': [
               'yourenvs=yourpackage.envs:register_envs',
           ],
       }
   )
   ```

Sources: [gym/envs/registration.py:266-310]()

## Complete Example: Creating a Custom Grid World Environment

Let's build a simple grid world environment as a complete example.

```python
import gym
from gym import spaces
import numpy as np

class GridWorldEnv(gym.Env):
    metadata = {"render_modes": ["human", "rgb_array"], "render_fps": 4}

    def __init__(self, render_mode=None, size=5):
        self.size = size  # The size of the square grid
        self.window_size = 512  # The size of the PyGame window
        
        # Observations are dictionaries with the agent's and the target's location.
        # Each location is encoded as an element of {0, ..., `size`}^2, i.e. MultiDiscrete([size, size]).
        self.observation_space = spaces.Dict(
            {
                "agent": spaces.Box(0, size - 1, shape=(2,), dtype=int),
                "target": spaces.Box(0, size - 1, shape=(2,), dtype=int),
            }
        )

        # We have 4 actions, corresponding to "right", "up", "left", "down"
        self.action_space = spaces.Discrete(4)

        """
        The following dictionary maps abstract actions from `self.action_space` to 
        the direction we will walk in if that action is taken.
        I.e. 0 corresponds to "right", 1 to "up" etc.
        """
        self._action_to_direction = {
            0: np.array([1, 0]),
            1: np.array([0, 1]),
            2: np.array([-1, 0]),
            3: np.array([0, -1]),
        }

        self.render_mode = render_mode

        # PyGame specific variables
        self.window = None
        self.clock = None
        
    def _get_obs(self):
        return {"agent": self._agent_location, "target": self._target_location}
        
    def _get_info(self):
        return {
            "distance": np.linalg.norm(
                self._agent_location - self._target_location, ord=1
            )
        }
        
    def reset(self, seed=None, options=None):
        # We need the following line to seed self.np_random
        super().reset(seed=seed)

        # Choose the agent's location uniformly at random
        self._agent_location = self.np_random.integers(0, self.size, size=2)

        # We will sample the target's location randomly until it does not coincide with the agent's location
        self._target_location = self._agent_location
        while np.array_equal(self._target_location, self._agent_location):
            self._target_location = self.np_random.integers(0, self.size, size=2)

        observation = self._get_obs()
        info = self._get_info()

        if self.render_mode == "human":
            self._render_frame()

        return observation, info
        
    def step(self, action):
        # Map the action (element of {0,1,2,3}) to the direction we walk in
        direction = self._action_to_direction[action]
        
        # We use `np.clip` to make sure we don't leave the grid
        self._agent_location = np.clip(
            self._agent_location + direction, 0, self.size - 1
        )
        
        # An episode is done if the agent has reached the target
        terminated = np.array_equal(self._agent_location, self._target_location)
        truncated = False
        reward = 1 if terminated else 0  # Binary sparse rewards
        observation = self._get_obs()
        info = self._get_info()

        if self.render_mode == "human":
            self._render_frame()

        return observation, reward, terminated, truncated, info
```

### Registering the example environment

```python
from gym.envs.registration import register

register(
    id="GridWorld-v0",
    entry_point="your_module:GridWorldEnv",
    max_episode_steps=100,
)
```

### Using the environment

```python
import gym
env = gym.make("GridWorld-v0", render_mode="human")
observation, info = env.reset(seed=42)

for _ in range(1000):
    action = env.action_space.sample()  # agent policy that uses the observation and info
    observation, reward, terminated, truncated, info = env.step(action)

    if terminated or truncated:
        observation, info = env.reset()

env.close()
```

Sources: [gym/core.py:35-194](), [gym/envs/registration.py:434-468]()

## Best Practices

When creating custom environments, follow these best practices:

1. **Clearly define the problem**: Make sure your environment has well-defined states, actions, and rewards.

2. **Validate action and observation spaces**: Ensure your environment provides observations that match the specified observation space, and properly handles all actions in the action space.

3. **Handle random seeds**: Always use the environment's random number generator (`self.np_random`) for reproducibility.

4. **Provide informative info dictionaries**: Use the info dictionary to return useful debugging information or metrics.

5. **Document the environment**: Include clear descriptions of the observation space, action space, reward function, and termination conditions.

6. **Follow the Gym API conventions**: Implement all required methods and adhere to their expected return values.

7. **Test the environment**: Verify that your environment works correctly by running test episodes.

Sources: [gym/core.py:35-194](), [tests/test_core.py:10-31]()

## Common Pitfalls

1. **Not using `super().reset(seed=seed)`**: This is crucial for proper random seed handling.

2. **Confusing terminated vs truncated**: 
   - `terminated`: The episode reached a natural end (goal achieved or failure state)
   - `truncated`: The episode ended due to external constraints (e.g., time limit)

3. **Observation space mismatch**: Ensure observations returned by `step()` and `reset()` match the observation space.

4. **Forgetting to implement `close()`**: Important for cleaning up resources, especially for rendering.

5. **Not handling the render mode properly**: Check the render mode before attempting to render.

6. **Modifying observations outside the environment**: Return observations that can be safely modified by the agent.

Sources: [gym/core.py:86-115](), [gym/core.py:117-152]()

## Summary

Creating custom environments in Gym involves:

1. Subclassing `gym.Env`
2. Defining observation and action spaces
3. Implementing `reset()`, `step()`, `render()`, and `close()` methods
4. Registering the environment with `gym.register()`

By following this guide, you can create your own environments that work seamlessly with the Gym ecosystem and reinforcement learning algorithms.

---

# Page: Testing Environments

# Testing Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/envs/mujoco/__init__.py](gym/envs/mujoco/__init__.py)
- [gym/wrappers/autoreset.py](gym/wrappers/autoreset.py)
- [gym/wrappers/human_rendering.py](gym/wrappers/human_rendering.py)
- [tests/envs/test_env_implementation.py](tests/envs/test_env_implementation.py)
- [tests/envs/test_envs.py](tests/envs/test_envs.py)
- [tests/envs/test_make.py](tests/envs/test_make.py)
- [tests/envs/test_register.py](tests/envs/test_register.py)
- [tests/envs/test_spec.py](tests/envs/test_spec.py)
- [tests/envs/utils.py](tests/envs/utils.py)
- [tests/envs/utils_envs.py](tests/envs/utils_envs.py)
- [tests/testing_env.py](tests/testing_env.py)
- [tests/utils/test_env_checker.py](tests/utils/test_env_checker.py)
- [tests/utils/test_passive_env_checker.py](tests/utils/test_passive_env_checker.py)
- [tests/wrappers/test_autoreset.py](tests/wrappers/test_autoreset.py)
- [tests/wrappers/test_human_rendering.py](tests/wrappers/test_human_rendering.py)
- [tests/wrappers/test_passive_env_checker.py](tests/wrappers/test_passive_env_checker.py)
- [tests/wrappers/test_pixel_observation.py](tests/wrappers/test_pixel_observation.py)
- [tests/wrappers/test_video_recorder.py](tests/wrappers/test_video_recorder.py)

</details>



This page provides guidance on how to test your custom Gym environments to ensure they conform to the Gym API and behave correctly. Properly testing environments is essential for ensuring reliable behavior when used with learning algorithms. For information about creating custom environments, see [Creating Custom Environments](#5.1).

## Overview of Environment Testing

Testing Gym environments involves validating several aspects:

1. **API Conformity**: Ensuring your environment correctly implements the Gym interface
2. **Determinism**: Verifying that seeded environments produce reproducible results
3. **Space Validation**: Checking that observations and actions conform to their defined spaces
4. **Rendering**: Testing that render modes work as expected
5. **Edge Cases**: Handling of terminal states, invalid actions, etc.

Gym provides built-in utilities to help with these tests, including the environment checker and test helper functions.

```mermaid
flowchart TD
    subgraph "Testing Workflow"
        A["Create Environment"] --> B["Basic API Validation\n(check_env)"]
        B --> C["Determinism Testing"]
        B --> D["Space Validation"]
        B --> E["Rendering Tests"]
        B --> F["Edge Case Testing"]
        C & D & E & F --> G["Integration with\nReinforcement Learning Algorithms"]
    end
```

Sources: [tests/envs/test_envs.py:1-50](), [tests/utils/test_env_checker.py:1-50]()

## The Environment Checker

The primary tool for validating environments is the `check_env` function from `gym.utils.env_checker`. This function performs a comprehensive set of checks on your environment to ensure it conforms to the Gym API.

```mermaid
classDiagram
    class "check_env()" {
        +Validates environment API
        +Tests action/observation spaces
        +Verifies reset/step methods
        +Runs a few test episodes
    }
    
    class "Environment" {
        +observation_space
        +action_space
        +reset()
        +step()
        +render()
        +close()
    }
    
    class "Validation Steps" {
        1. Check Env inherits from gym.Env
        2. Verify spaces are valid
        3. Test reset method signature
        4. Check reset return format
        5. Validate step method
        6. Run test episodes
    }
    
    "check_env()" --> "Environment": validates
    "check_env()" --> "Validation Steps": performs
```

Sources: [tests/utils/test_env_checker.py:1-262](), [tests/envs/test_envs.py:38-51]()

### Using the Environment Checker

To use the environment checker on your custom environment:

```python
import gym
from gym.utils.env_checker import check_env

# Create your environment
env = YourCustomEnv()

# Run the environment checker
check_env(env)
```

If your environment passes all checks, no exceptions will be raised. If issues are found, the checker will raise an assertion error or warning with details about the problem.

### Common Checks Performed

The environment checker validates:

| Check | Description | Potential Issues |
|-------|-------------|------------------|
| Inheritance | Environment inherits from gym.Env | Not following the Gym interface |
| Action Space | Validates the action space structure | Invalid Box bounds, empty spaces |
| Observation Space | Checks observation space structure | Invalid shapes, wrong dtypes |
| Reset Method | Verifies reset signature and return | Missing seed/options parameters |
| Step Method | Tests step function and return format | Wrong return tuple format |
| Observation Values | Checks observations are within space | Out-of-bounds observations |
| Reward Type | Validates reward is a numeric value | Non-numeric rewards, NaN, or inf values |
| Info Dictionary | Verifies info is a dictionary | Non-dict info returns |

Sources: [tests/utils/test_env_checker.py:242-262](), [tests/envs/test_envs.py:38-51]()

## Passive Environment Checker

The `PassiveEnvChecker` wrapper provides ongoing validation during environment use. Unlike `check_env`, which performs validation once, this wrapper monitors the environment's behavior during actual use.

```mermaid
graph TD
    subgraph "Environment Interaction Flow"
        A["Agent"] -->|"action"| B["PassiveEnvChecker"]
        B -->|"action"| C["Environment"]
        C -->|"obs, reward, terminated, truncated, info"| B
        B -->|"validates return values"| D["Validation Checks"]
        B -->|"obs, reward, terminated, truncated, info"| A
    end
    
    subgraph "Validation Checks"
        D1["Check observation is in space"]
        D2["Verify reward is numeric"]
        D3["Ensure terminated/truncated are boolean"]
        D4["Validate info is a dictionary"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
```

Sources: [tests/wrappers/test_passive_env_checker.py:1-104]()

### Using the Passive Environment Checker

The `PassiveEnvChecker` is automatically applied when creating environments with `gym.make()`, unless disabled:

```python
# With passive checking (default)
env = gym.make("YourEnv-v0")

# Without passive checking
env = gym.make("YourEnv-v0", disable_env_checker=True)
```

To manually apply the wrapper:

```python
from gym.wrappers.env_checker import PassiveEnvChecker

env = YourCustomEnv()
checked_env = PassiveEnvChecker(env)
```

Sources: [tests/envs/test_make.py:106-132]()

## Testing Environment Determinism

Deterministic environments are crucial for reproducible research. Gym provides tools for testing environment determinism by running multiple instances with the same seed and comparing their behavior.

### Example Determinism Test

The following example shows how to test if your environment behaves deterministically:

```python
def test_environment_determinism(env_fn, seed=42, num_steps=100):
    """Test that an environment is deterministic when seeded."""
    env1 = env_fn()
    env2 = env_fn()
    
    # Reset with the same seed
    obs1, _ = env1.reset(seed=seed)
    obs2, _ = env2.reset(seed=seed)
    
    # Check observations are the same
    assert np.array_equal(obs1, obs2)
    
    # Run the same actions and check for the same results
    for _ in range(num_steps):
        action = env1.action_space.sample()
        obs1, reward1, terminated1, truncated1, info1 = env1.step(action)
        obs2, reward2, terminated2, truncated2, info2 = env2.step(action)
        
        assert np.array_equal(obs1, obs2)
        assert reward1 == reward2
        assert terminated1 == terminated2
        assert truncated1 == truncated2
        
        if terminated1 or truncated1:
            obs1, _ = env1.reset(seed=seed)
            obs2, _ = env2.reset(seed=seed)
```

Sources: [tests/envs/test_envs.py:60-115]()

## Testing Rendering

Proper rendering is important for visualization and debugging. Tests should verify that your environment supports all claimed render modes and produces correct output formats.

```mermaid
flowchart LR
    subgraph "Render Mode Testing Flow"
        A["Environment"] --> B["Test each render mode"]
        B --> C{"Check render\noutput format"}
        C --> D["rgb_array: numpy array (H,W,3)"]
        C --> E["rgb_array_list: list of arrays"]
        C --> F["human: window display"]
        C --> G["ansi: string output"]
    end
```

Sources: [tests/envs/test_envs.py:118-149](), [tests/wrappers/test_human_rendering.py:1-32](), [tests/wrappers/test_video_recorder.py:1-120]()

### Render Mode Validation

Gym environments should properly define their render modes in their metadata:

```python
class YourEnv(gym.Env):
    metadata = {
        "render_modes": ["human", "rgb_array", "rgb_array_list"],
        "render_fps": 30
    }
```

The testing code should verify:
1. Each render mode produces correctly formatted output
2. The render method handles different modes properly
3. Resources are correctly cleaned up after rendering

The following table shows the expected output format for each render mode:

| Render Mode | Expected Output Type | Notes |
|-------------|----------------------|-------|
| `rgb_array` | numpy array (H,W,3) | RGB image as uint8 array |
| `rgb_array_list` | list of arrays | List of RGB images |
| `human` | None | Displays in a window |
| `ansi` | string | Text representation |
| `state_pixels` | numpy array | Similar to rgb_array |
| `depth_array` | numpy array (H,W) | 2D depth information |

Sources: [tests/envs/test_envs.py:118-184]()

## Generic Test Environment

Gym provides a `GenericTestEnv` class for creating test environments with customizable behavior. This is useful for testing environment wrappers and other functionality that interacts with environments.

```mermaid
classDiagram
    class "gym.Env" {
        +observation_space
        +action_space
        +reset()
        +step()
        +render()
        +close()
    }
    
    class "GenericTestEnv" {
        +observation_space
        +action_space
        +reset_fn: callable
        +step_fn: callable
        +render_fn: callable
        +metadata: dict
        +render_mode: str
        +spec: EnvSpec
    }
    
    class "CustomizableComponents" {
        basic_reset_fn()
        new_step_fn()
        old_step_fn()
        basic_render_fn()
    }
    
    "gym.Env" <|-- "GenericTestEnv": inherits
    "GenericTestEnv" --> "CustomizableComponents": uses
```

Sources: [tests/testing_env.py:1-82]()

### Using the Generic Test Environment

The `GenericTestEnv` allows you to create environments with specific behaviors for testing:

```python
from tests.testing_env import GenericTestEnv, basic_reset_fn, new_step_fn

# Create a test environment with custom spaces
test_env = GenericTestEnv(
    action_space=gym.spaces.Discrete(4),
    observation_space=gym.spaces.Box(low=0, high=1, shape=(3,)),
    reset_fn=basic_reset_fn,
    step_fn=new_step_fn
)
```

This is particularly useful for testing environment wrappers or validating specific edge cases.

Sources: [tests/testing_env.py:39-66]()

## Testing Your Custom Environments

When developing your own environments, it's important to create comprehensive tests. Here's a checklist of tests you should implement:

- [ ] **Basic API compliance** using `check_env`
- [ ] **Determinism** with the same seed
- [ ] **Space validation** for actions and observations
- [ ] **Rendering** in all supported modes
- [ ] **Edge cases** like terminal states
- [ ] **Serialization** with pickle or similar
- [ ] **Performance** for computationally intensive environments

### Example Test Suite

Here's an example of a basic test suite for a custom environment:

```python
import unittest
import numpy as np
import gym
from gym.utils.env_checker import check_env
from your_module import YourEnv

class TestYourEnv(unittest.TestCase):
    def setUp(self):
        self.env = YourEnv()
        
    def test_api_compliance(self):
        check_env(self.env)
        
    def test_determinism(self):
        obs1, _ = self.env.reset(seed=42)
        self.env.action_space.seed(42)
        actions = [self.env.action_space.sample() for _ in range(10)]
        
        transitions1 = []
        for action in actions:
            obs, reward, terminated, truncated, info = self.env.step(action)
            transitions1.append((obs, reward, terminated, truncated))
            if terminated or truncated:
                self.env.reset(seed=42)
        
        # Reset and try again - should get the same results
        self.env.reset(seed=42)
        transitions2 = []
        for action in actions:
            obs, reward, terminated, truncated, info = self.env.step(action)
            transitions2.append((obs, reward, terminated, truncated))
            if terminated or truncated:
                self.env.reset(seed=42)
                
        for (o1, r1, t1, tr1), (o2, r2, t2, tr2) in zip(transitions1, transitions2):
            np.testing.assert_array_equal(o1, o2)
            self.assertEqual(r1, r2)
            self.assertEqual(t1, t2)
            self.assertEqual(tr1, tr2)
    
    def test_render_modes(self):
        for mode in self.env.metadata["render_modes"]:
            env = YourEnv(render_mode=mode)
            env.reset()
            render_output = env.render()
            
            if mode == "rgb_array":
                self.assertIsInstance(render_output, np.ndarray)
                self.assertEqual(len(render_output.shape), 3)
                self.assertEqual(render_output.shape[2], 3)
            elif mode == "human":
                self.assertIsNone(render_output)
            
            env.close()
```

Sources: [tests/envs/test_envs.py:1-200](), [tests/envs/test_env_implementation.py:1-215]()

## Common Testing Issues and Solutions

Here are some common issues encountered when testing environments and their solutions:

| Issue | Description | Solution |
|-------|-------------|----------|
| Non-deterministic behavior | Environment behaves differently with the same seed | Check for random number generation not using the seeded RNG |
| Observations outside space | Returned observations don't fit in defined space | Ensure observations are clipped or normalized to fit the space |
| Memory leaks | Resources not properly cleaned up | Implement proper cleanup in `close()` method |
| Incorrect render modes | Render method fails or returns wrong format | Verify each render mode implementation matches expected format |
| Inconsistent reset | Reset doesn't properly initialize environment | Ensure all state variables are reset to initial values |
| Step API mismatch | Old vs new step API confusion | Use new API with 5 return values (obs, reward, terminated, truncated, info) |
| Wrapper compatibility | Custom environments break with wrappers | Test with common wrappers like TimeLimit |
| Pickle serialization | Environment can't be serialized | Implement `__getstate__` and `__setstate__` if needed |

Sources: [tests/envs/test_envs.py:1-200](), [tests/utils/test_env_checker.py:1-262]()

## Testing Environment Registration

If your environment is registered with Gym, you should also test the registration and creation process:

```python
def test_registration():
    env_id = "YourEnv-v0"
    
    # Register the environment
    gym.register(
        id=env_id,
        entry_point="your_module:YourEnv",
        max_episode_steps=1000
    )
    
    # Create the environment
    env = gym.make(env_id)
    
    # Verify it's the correct type
    assert isinstance(env.unwrapped, YourEnv)
    
    # Verify max_episode_steps is applied correctly
    assert env._max_episode_steps == 1000
```

Sources: [tests/envs/test_register.py:1-199](), [tests/envs/test_spec.py:1-93]()

## Conclusion

Thoroughly testing your Gym environments is essential for ensuring they work correctly with reinforcement learning algorithms. By using the built-in testing utilities and following the practices outlined in this guide, you can create robust, compliant environments that integrate seamlessly with the Gym ecosystem.

Remember that many bugs in reinforcement learning can be traced back to environment implementation issues, so investing time in good environment tests will save time debugging algorithm problems later.

For examples of test implementations, see the Gym source code's test directory, which contains comprehensive tests for all the built-in environments.

---

# Page: Example Agents

# Example Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.rst](CODE_OF_CONDUCT.rst)
- [gym/utils/play.py](gym/utils/play.py)
- [tests/utils/test_play.py](tests/utils/test_play.py)
- [tests/wrappers/test_order_enforcing.py](tests/wrappers/test_order_enforcing.py)
- [tests/wrappers/utils.py](tests/wrappers/utils.py)

</details>



This page provides documentation on example agents for interacting with OpenAI Gym environments. It covers utilities for human-controlled agents, visualizing agent performance, and implementing basic agents. The focus is on demonstrating how agents can interact with Gym environments through the standard environment interface.

For information about creating custom environments, see [Creating Custom Environments](#5.1).

## 1. Human-Controlled Agents

OpenAI Gym provides utilities that allow humans to interact with environments using keyboard inputs. This is useful for:
- Manually testing environments
- Demonstrating how environments work
- Collecting human demonstrations
- Verifying that preprocessing wrappers don't make games unplayable

### 1.1 The `play` Utility

The `play` utility allows humans to control an agent in a Gym environment using keyboard inputs. It handles rendering, keyboard input processing, and executing actions based on key presses.

```mermaid
flowchart TD
    subgraph "Human Control Flow"
        A["User Input (Keyboard)"] -->|"key presses"| B["PlayableGame"]
        B -->|"process_event()"| C["Pressed Keys"]
        C -->|"keys_to_action mapping"| D["Action"]
        D -->|"env.step(action)"| E["Environment"]
        E -->|"render()"| F["Display"]
        F -->|"pygame display"| G["User Sees Result"]
    end
```

Sources: [gym/utils/play.py:37-117](), [gym/utils/play.py:137-275]()

#### Basic Usage

To use the `play` utility:

```python
import gym
from gym.utils.play import play

env = gym.make("CartPole-v1", render_mode="rgb_array")
play(env, keys_to_action={
    "a": 0,  # Push cart left
    "d": 1   # Push cart right
})
```

The `play` function wraps the environment with `PlayableGame` which handles keyboard inputs and renders the environment.

Sources: [gym/utils/play.py:137-275]()

### 1.2 Mapping Keys to Actions

The `keys_to_action` parameter defines how keyboard inputs map to environment actions. It can be provided in several formats:

```mermaid
classDiagram
    class keys_to_action {
        +tuple(int) -> action
        +tuple(str) -> action
        +str -> action
    }
    
    class Example {
        +{(97, 32): 2}
        +{("w", " "): 2}
        +{"w ": 2}
    }
    
    keys_to_action <|-- Example
```

#### Examples of Key Mappings

For simple discrete action spaces:

```python
# Integer key codes
keys_to_action = {
    (ord('a'),): 0,  # Left
    (ord('d'),): 1   # Right
}

# Character representation
keys_to_action = {
    "a": 0,  # Left
    "d": 1   # Right
}

# Combination keys
keys_to_action = {
    "w": 0,      # Forward
    "a": 1,      # Left
    "d": 2,      # Right
    "wa": 3,     # Forward-Left
    "wd": 4      # Forward-Right
}
```

For continuous action spaces (like CarRacing-v1):

```python
import numpy as np

keys_to_action = {
    "w": np.array([0, 0.7, 0]),     # Gas
    "a": np.array([-1, 0, 0]),      # Left
    "s": np.array([0, 0, 1]),       # Brake
    "d": np.array([1, 0, 0]),       # Right
    "wa": np.array([-1, 0.7, 0]),   # Left + Gas
    "wd": np.array([1, 0.7, 0]),    # Right + Gas
}
```

If the environment already has a `get_keys_to_action` method, the `play` function will use it by default.

Sources: [gym/utils/play.py:217-239](), [tests/utils/test_play.py:27-34](), [tests/utils/test_play.py:50-56]()

### 1.3 Visualizing Agent Performance

The `PlayPlot` class allows real-time visualization of metrics during play. It creates plots that update as the agent interacts with the environment.

```mermaid
sequenceDiagram
    participant User
    participant play as "play()"
    participant Agent as "PlayPlot"
    participant Environment
    participant Plot as "matplotlib"
    
    User->>play: Call with callback=plotter.callback
    loop For each step
        play->>Environment: step(action)
        Environment->>play: observation, reward, terminated, truncated, info
        play->>Agent: callback(obs_t, obs_tp1, action, rew, terminated, truncated, info)
        Agent->>Agent: compute_metrics()
        Agent->>Plot: update plots
    end
```

#### Usage Example

```python
from gym.utils.play import play, PlayPlot

def callback(obs_t, obs_tp1, action, rew, terminated, truncated, info):
    return [rew, info.get("score", 0)]

plotter = PlayPlot(callback, 150, ["Reward", "Score"])
play(gym.make("CartPole-v1", render_mode="rgb_array"), callback=plotter.callback)
```

**Note**: The `PlayPlot` class is marked as deprecated and will be removed in the future.

Sources: [gym/utils/play.py:278-386]()

## 2. Implementing Custom Agents

While OpenAI Gym doesn't provide a standard agent API, implementing a basic agent follows a common pattern:

```mermaid
classDiagram
    class Agent {
        +act(observation) --> action
        +learn(obs, action, reward, next_obs, done)
    }
    
    class RandomAgent {
        +action_space
        +act(observation) --> sample from action_space
    }
    
    class FixedPolicyAgent {
        +policy: observation -> action
        +act(observation) --> policy(observation)
    }
    
    Agent <|-- RandomAgent
    Agent <|-- FixedPolicyAgent
```

### 2.1 Basic Agent Template

Here's a basic template for implementing a simple agent:

```python
class RandomAgent:
    def __init__(self, action_space):
        self.action_space = action_space
        
    def act(self, observation):
        return self.action_space.sample()
        
    def learn(self, obs, action, reward, next_obs, done):
        # For random agent, no learning is performed
        pass
```

### 2.2 Agent-Environment Interaction Loop

The standard interaction loop between an agent and an environment follows this pattern:

```mermaid
flowchart TD
    A["Initialize Environment\nenv = gym.make(...)"] --> B["Initialize Agent\nagent = Agent(env.action_space)"]
    B --> C["Reset Environment\nobs = env.reset()"]
    C --> D["Get Action\naction = agent.act(obs)"]
    D --> E["Take Step\nnext_obs, reward, terminated, truncated, info = env.step(action)"]
    E --> F["Agent Learn\nagent.learn(obs, action, reward, next_obs, terminated or truncated)"]
    F --> G{"terminated or\ntruncated?"}
    G -->|"No"| H["obs = next_obs"]
    H --> D
    G -->|"Yes"| I["End Episode"]
    I --> C
```

#### Example Implementation

```python
import gym

# Create environment
env = gym.make("CartPole-v1")

# Create agent
agent = RandomAgent(env.action_space)

# Run episodes
for episode in range(10):
    obs, info = env.reset()
    episode_reward = 0
    
    while True:
        # Agent selects action
        action = agent.act(obs)
        
        # Environment takes step
        next_obs, reward, terminated, truncated, info = env.step(action)
        
        # Agent learns
        agent.learn(obs, action, reward, next_obs, terminated or truncated)
        
        episode_reward += reward
        obs = next_obs
        
        # Episode ends when environment is terminated or truncated
        if terminated or truncated:
            break
            
    print(f"Episode {episode+1}: Reward = {episode_reward}")

env.close()
```

### 2.3 Wrappers as Agents

In some cases, wrappers can function as agents by modifying the action before it's passed to the environment:

```mermaid
flowchart LR
    A["User Code"] -->|"action"| B["ActionWrapper (Agent)"]
    B -->|"modified action"| C["Environment"]
    C -->|"observation"| A
```

For example, a wrapper that implements a simple policy:

```python
class SimpleAgent(gym.ActionWrapper):
    def __init__(self, env):
        super().__init__(env)
        
    def action(self, obs):
        # Implement a simple policy based on the observation
        if obs[2] > 0:  # For CartPole, if pole is tilting right
            return 1     # Move right
        else:
            return 0     # Move left
```

This approach works well when you want to insert an agent between a human player and the environment.

Sources: [tests/utils/test_play.py:27-34](), [tests/wrappers/utils.py:4-9]()

## 3. Order Enforcement in Agent Interaction

When implementing agents, it's important to follow the correct order of environment API calls. Gym enforces this through the `OrderEnforcing` wrapper:

1. First call `env.reset()` to initialize the environment
2. Then call `env.step(action)` to take actions
3. Call `env.render()` as needed to visualize

```mermaid
stateDiagram-v2
    [*] --> "Not Reset"
    "Not Reset" --> "Reset" : reset()
    "Reset" --> "Reset" : step(action)
    "Reset" --> "Reset" : render()
    "Reset" --> "Not Reset" : when terminated/truncated
    "Not Reset" --> [*] : close()
    "Reset" --> [*] : close()
    
    note right of "Not Reset"
        Cannot call step() or render()
        before reset()
    end note
```

The `OrderEnforcing` wrapper raises an error if `step()` or `render()` is called before `reset()`:

```
ResetNeeded: Cannot step environment before calling reset()
```

This order enforcement ensures that agents interact with environments correctly.

Sources: [tests/wrappers/test_order_enforcing.py:1-46]()

## Summary

This page covered example agents for OpenAI Gym, focusing on:

1. Human-controlled agents using the `play` utility
2. Visualizing agent performance with `PlayPlot`
3. Implementing custom agents
4. The correct order of environment interactions

These examples demonstrate how agents can interact with Gym environments through the standard environment interface (reset, step, render). Understanding these patterns is essential for implementing effective agents for reinforcement learning tasks.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym/__init__.py](gym/__init__.py)
- [gym/core.py](gym/core.py)
- [gym/envs/__init__.py](gym/envs/__init__.py)
- [gym/envs/registration.py](gym/envs/registration.py)
- [gym/envs/toy_text/utils.py](gym/envs/toy_text/utils.py)
- [gym/spaces/__init__.py](gym/spaces/__init__.py)
- [gym/spaces/box.py](gym/spaces/box.py)
- [gym/spaces/dict.py](gym/spaces/dict.py)
- [gym/spaces/discrete.py](gym/spaces/discrete.py)
- [gym/spaces/graph.py](gym/spaces/graph.py)
- [gym/spaces/multi_binary.py](gym/spaces/multi_binary.py)
- [gym/spaces/multi_discrete.py](gym/spaces/multi_discrete.py)
- [gym/spaces/space.py](gym/spaces/space.py)
- [gym/spaces/tuple.py](gym/spaces/tuple.py)
- [gym/spaces/utils.py](gym/spaces/utils.py)
- [gym/utils/seeding.py](gym/utils/seeding.py)
- [tests/spaces/test_spaces.py](tests/spaces/test_spaces.py)
- [tests/spaces/test_utils.py](tests/spaces/test_utils.py)
- [tests/test_core.py](tests/test_core.py)

</details>



This document provides a comprehensive technical reference for the OpenAI Gym library API. It covers the core classes, interfaces, and functions that are essential for developing with Gym. For information about creating custom environments, see [Creating Custom Environments](#5.1), and for basic usage examples, see [Quickstart Guide](#1.2).

## Core API Classes

Gym's architecture is built around a few key classes that define the reinforcement learning interface. The following diagram shows the inheritance hierarchy of these classes:

```mermaid
classDiagram
    class Space {
        +shape: Optional[Tuple[int, ...]]
        +dtype: np.dtype
        +sample(mask: Optional[Any]): T_cov
        +contains(x): bool
        +seed(seed: Optional[int]): list
        +is_np_flattenable: bool
    }

    class Env {
        +observation_space: Space
        +action_space: Space
        +reward_range: Tuple
        +metadata: Dict
        +render_mode: Optional[str]
        +step(action: ActType) → Tuple[ObsType, float, bool, bool, dict]
        +reset(seed: Optional[int], options: Optional[dict]) → Tuple[ObsType, dict]
        +render() → Optional[Union[RenderFrame, List[RenderFrame]]]
        +close()
        +unwrapped: Env
    }

    class Wrapper {
        +env: Env
        +step(action: ActType) → Tuple[ObsType, float, bool, bool, dict]
        +reset(seed: Optional[int], options: Optional[dict]) → Tuple[ObsType, dict]
        +render() → Optional[Union[RenderFrame, List[RenderFrame]]]
        +close()
        +unwrapped: Env
    }

    class ObservationWrapper {
        +observation(observation): ObsType
    }

    class ActionWrapper {
        +action(action): ActType
    }

    class RewardWrapper {
        +reward(reward): float
    }

    Env <|-- Wrapper
    Wrapper <|-- ObservationWrapper
    Wrapper <|-- ActionWrapper
    Wrapper <|-- RewardWrapper
```

Sources: [gym/core.py:35-469](https://github.com/openai/gym/blob/main/gym/core.py)

### Env Class

The `Env` class is the core interface of the library. It defines the standard API that all environments must implement.

```python
class Env(Generic[ObsType, ActType]):
    """The main OpenAI Gym class."""
    
    # Key methods that must be implemented by subclasses
    def step(self, action: ActType) -> Tuple[ObsType, float, bool, bool, dict]:
        """Run one timestep of the environment's dynamics."""
        
    def reset(self, *, seed: Optional[int] = None, options: Optional[dict] = None) -> Tuple[ObsType, dict]:
        """Reset the environment to an initial state."""
        
    def render(self) -> Optional[Union[RenderFrame, List[RenderFrame]]]:
        """Render the environment."""
        
    def close(self):
        """Clean up the environment."""
```

**Key Properties:**
- `action_space`: Defines the format and range of valid actions
- `observation_space`: Defines the format and range of observations
- `reward_range`: A tuple of `(min_reward, max_reward)`
- `metadata`: Contains information about the environment like render modes
- `spec`: Environment specification from registration
- `np_random`: Random number generator for the environment

**About `step()` method:**
The `step()` method takes an action and returns a tuple of five elements:
- `observation`: The new state observation
- `reward`: Scalar reward value
- `terminated`: Whether the episode is terminated (terminal state reached)
- `truncated`: Whether the episode is truncated (time limit or other constraint)
- `info`: Additional information useful for debugging or analysis

**About `reset()` method:**
The `reset()` method initializes a new episode and returns:
- `observation`: The initial state observation
- `info`: Additional information for the initial state

Sources: [gym/core.py:35-210](https://github.com/openai/gym/blob/main/gym/core.py)

### Wrapper Classes

Wrappers allow for modifying environment behavior through composition rather than inheritance.

```python
class Wrapper(Env[ObsType, ActType]):
    """Base wrapper class for modifying environment behavior."""
    
    def __init__(self, env: Env):
        """Initialize with an environment to wrap."""
        self.env = env
```

**Specialized Wrappers:**

1. **ObservationWrapper**: Modifies observations
   ```python
   def observation(self, observation):
       """Transform the observation returned by the environment."""
       raise NotImplementedError
   ```

2. **ActionWrapper**: Modifies actions before they are passed to the environment
   ```python
   def action(self, action):
       """Transform the action before it is passed to the environment."""
       raise NotImplementedError
   ```

3. **RewardWrapper**: Modifies rewards
   ```python
   def reward(self, reward):
       """Transform the reward returned by the environment."""
       raise NotImplementedError
   ```

Sources: [gym/core.py:213-469](https://github.com/openai/gym/blob/main/gym/core.py)

## Spaces

Spaces define the format of valid observations and actions in Gym. All space types inherit from the abstract `Space` class.

```mermaid
classDiagram
    class Space {
        +shape: Optional[Tuple[int, ...]]
        +dtype: np.dtype
        +sample(mask: Optional[Any]): T_cov
        +contains(x): bool
        +seed(seed: Optional[int]): list
        +is_np_flattenable: bool
    }
    
    class Box {
        +low: np.ndarray
        +high: np.ndarray
        +shape: Tuple[int, ...]
        +is_bounded(manner): bool
    }
    
    class Discrete {
        +n: int
        +start: int
    }
    
    class MultiDiscrete {
        +nvec: np.ndarray
    }
    
    class MultiBinary {
        +n: Union[int, Tuple]
    }
    
    class Dict {
        +spaces: Dict[str, Space]
    }
    
    class Tuple {
        +spaces: List[Space]
    }
    
    class Graph {
        +node_space: Space
        +edge_space: Space
    }
    
    class Text {
        +min_length: int
        +max_length: int
        +character_set: str
    }
    
    Space <|-- Box
    Space <|-- Discrete
    Space <|-- MultiDiscrete
    Space <|-- MultiBinary
    Space <|-- Dict
    Space <|-- Tuple
    Space <|-- Graph
    Space <|-- Text
```

Sources: [gym/spaces/space.py:24-150](https://github.com/openai/gym/blob/main/gym/spaces/space.py), [gym/spaces/__init__.py:1-39](https://github.com/openai/gym/blob/main/gym/spaces/__init__.py)

### Space Base Class

The abstract base class for all spaces:

```python
class Space(Generic[T_cov]):
    """Superclass that is used to define observation and action spaces."""
    
    def sample(self, mask: Optional[Any] = None) -> T_cov:
        """Randomly sample a value from this space."""
        raise NotImplementedError
        
    def contains(self, x) -> bool:
        """Return boolean specifying if x is a valid member of this space."""
        raise NotImplementedError
        
    def seed(self, seed: Optional[int] = None) -> list:
        """Seed the PRNG of this space."""
        self._np_random, seed = seeding.np_random(seed)
        return [seed]
```

Sources: [gym/spaces/space.py:24-150](https://github.com/openai/gym/blob/main/gym/spaces/space.py)

### Box

Represents a continuous space with specified lower and upper bounds:

```python
class Box(Space[np.ndarray]):
    """A (possibly unbounded) box in R^n."""
    
    def __init__(
        self,
        low: Union[SupportsFloat, np.ndarray],
        high: Union[SupportsFloat, np.ndarray],
        shape: Optional[Sequence[int]] = None,
        dtype: Type = np.float32,
        seed: Optional[Union[int, np.random.Generator]] = None,
    ):
        """Initialize a Box space."""
```

Examples:
- `Box(low=-1.0, high=1.0, shape=(3,))` - 3D space with same bounds for each dimension
- `Box(low=np.array([-1.0, 0.0]), high=np.array([1.0, 2.0]))` - 2D space with different bounds for each dimension

Sources: [gym/spaces/box.py:33-338](https://github.com/openai/gym/blob/main/gym/spaces/box.py)

### Discrete

Represents a discrete space with a finite number of possible values:

```python
class Discrete(Space[int]):
    """A discrete space with values {start, start+1, ..., start+n-1}."""
    
    def __init__(
        self,
        n: int,
        seed: Optional[Union[int, np.random.Generator]] = None,
        start: int = 0,
    ):
        """Initialize a Discrete space."""
```

Examples:
- `Discrete(3)` - Space with values {0, 1, 2}
- `Discrete(5, start=1)` - Space with values {1, 2, 3, 4, 5}

Sources: [gym/spaces/discrete.py:9-126](https://github.com/openai/gym/blob/main/gym/spaces/discrete.py)

### MultiDiscrete

Represents a multi-dimensional discrete space:

```python
class MultiDiscrete(Space[np.ndarray]):
    """A multi-dimensional discrete space."""
    
    def __init__(
        self,
        nvec: Union[np.ndarray, list],
        dtype=np.int64,
        seed: Optional[Union[int, np.random.Generator]] = None,
    ):
        """Initialize a MultiDiscrete space."""
```

Example:
- `MultiDiscrete([3, 2, 2])` - 3D space where the first dimension has 3 possible values and the other two have 2 possible values

Sources: [gym/spaces/multi_discrete.py:11-175](https://github.com/openai/gym/blob/main/gym/spaces/multi_discrete.py)

### MultiBinary

Represents a space of binary arrays:

```python
class MultiBinary(Space[np.ndarray]):
    """An n-shape binary space."""
    
    def __init__(
        self,
        n: Union[np.ndarray, Sequence[int], int],
        seed: Optional[Union[int, np.random.Generator]] = None,
    ):
        """Initialize a MultiBinary space."""
```

Examples:
- `MultiBinary(5)` - Space of 1D binary arrays of length 5
- `MultiBinary([2, 3])` - Space of 2×3 binary arrays

Sources: [gym/spaces/multi_binary.py:9-119](https://github.com/openai/gym/blob/main/gym/spaces/multi_binary.py)

### Dict

Represents a dictionary of spaces:

```python
class Dict(Space[TypingDict[str, Space]], Mapping):
    """A dictionary of spaces."""
    
    def __init__(
        self,
        spaces: Optional[Union[TypingDict[str, Space], TypingSequence[Tuple[str, Space]]]] = None,
        seed: Optional[Union[dict, int, np.random.Generator]] = None,
        **spaces_kwargs: Space,
    ):
        """Initialize a Dict space."""
```

Example:
```python
Dict({
    "position": Box(-1, 1, shape=(2,)),
    "velocity": Box(-2, 2, shape=(2,)),
    "is_valid": MultiBinary(1)
})
```

Sources: [gym/spaces/dict.py:15-245](https://github.com/openai/gym/blob/main/gym/spaces/dict.py)

### Tuple

Represents a tuple of spaces:

```python
class Tuple(Space[tuple], CollectionSequence):
    """A tuple of spaces."""
    
    def __init__(
        self,
        spaces: Iterable[Space],
        seed: Optional[Union[int, TypingSequence[int], np.random.Generator]] = None,
    ):
        """Initialize a Tuple space."""
```

Example:
```python
Tuple((Discrete(3), Box(-1, 1, shape=(2,))))
```

Sources: [gym/spaces/tuple.py:13-162](https://github.com/openai/gym/blob/main/gym/spaces/tuple.py)

### Graph

Represents a graph structure with nodes and edges:

```python
class Graph(Space):
    """A space representing graph information."""
    
    def __init__(
        self,
        node_space: Union[Box, Discrete],
        edge_space: Union[None, Box, Discrete],
        seed: Optional[Union[int, np.random.Generator]] = None,
    ):
        """Initialize a Graph space."""
```

Example:
```python
Graph(
    node_space=Box(low=0, high=1, shape=(3,)),
    edge_space=Discrete(5)
)
```

Sources: [gym/spaces/graph.py:26-238](https://github.com/openai/gym/blob/main/gym/spaces/graph.py)

### Text

Represents a space of text strings:

```python
class Text(Space):
    """A space of text strings."""
```

Sources: [gym/spaces/__init__.py:18](https://github.com/openai/gym/blob/main/gym/spaces/__init__.py)

### Space Utilities

Gym provides utility functions for working with spaces:

```python
def flatdim(space: Space) -> int:
    """Return the number of dimensions a flattened equivalent of this space would have."""
    
def flatten(space: Space[T], x: T) -> FlatType:
    """Flatten a data point from a space."""
    
def unflatten(space: Space[T], x: FlatType) -> T:
    """Unflatten a data point from a space."""
    
def flatten_space(space: Space) -> Union[Dict, Sequence, Tuple, Graph]:
    """Flatten a space into a space that is as flat as possible."""
```

Sources: [gym/spaces/utils.py:29-450](https://github.com/openai/gym/blob/main/gym/spaces/utils.py)

## Environment Registration and Creation

Gym provides a registry system that allows environments to be registered and created using string identifiers.

```mermaid
flowchart TD
    subgraph "Environment Registration"
        A["register()"] -->|"Creates"| B["EnvSpec"]
        B -->|"Stored in"| C["registry"]
    end
    
    subgraph "Environment Creation"
        D["make()"] -->|"Looks up"| C
        C -->|"Returns"| E["EnvSpec"]
        E -->|"Creates"| F["Environment"]
        F -->|"Applies wrappers"| G["Wrapped Environment"]
    end
    
    subgraph "Applied Wrappers"
        W1["TimeLimit"]
        W2["OrderEnforcing"]
        W3["PassiveEnvChecker"]
        W4["AutoReset"]
        W5["HumanRendering"]
    end
    
    F --> W1 --> W2 --> W3 --> W4 --> W5 --> G
```

Sources: [gym/envs/registration.py:51-703](https://github.com/openai/gym/blob/main/gym/envs/registration.py)

### EnvSpec

```python
@dataclass
class EnvSpec:
    """A specification for creating environments with gym.make."""
    id: str
    entry_point: Union[Callable, str]
    reward_threshold: Optional[float] = field(default=None)
    nondeterministic: bool = field(default=False)
    max_episode_steps: Optional[int] = field(default=None)
    order_enforce: bool = field(default=True)
    autoreset: bool = field(default=False)
    disable_env_checker: bool = field(default=False)
    apply_api_compatibility: bool = field(default=False)
    kwargs: dict = field(default_factory=dict)
```

The `EnvSpec` class holds the specification for an environment, including:
- `id`: The string ID used with `gym.make()`
- `entry_point`: The environment class or import path
- `reward_threshold`: The reward threshold for solving the environment
- `max_episode_steps`: Maximum number of steps before truncation
- Various wrapper configuration options

Sources: [gym/envs/registration.py:117-160](https://github.com/openai/gym/blob/main/gym/envs/registration.py)

### Environment Registration

```python
def register(
    id: str,
    entry_point: Union[Callable, str],
    reward_threshold: Optional[float] = None,
    nondeterministic: bool = False,
    max_episode_steps: Optional[int] = None,
    order_enforce: bool = True,
    autoreset: bool = False,
    disable_env_checker: bool = False,
    apply_api_compatibility: bool = False,
    **kwargs,
):
    """Register an environment with gym."""
```

The `register()` function adds an environment to the global registry. The environment ID should follow the pattern `namespace/name-vVersion` (namespace is optional).

Example:
```python
register(
    id="CustomEnv-v0",
    entry_point="my_module:CustomEnv",
    max_episode_steps=1000,
    reward_threshold=100.0,
)
```

Sources: [gym/envs/registration.py:434-499](https://github.com/openai/gym/blob/main/gym/envs/registration.py)

### Environment Creation

```python
def make(
    id: Union[str, EnvSpec],
    max_episode_steps: Optional[int] = None,
    autoreset: bool = False,
    apply_api_compatibility: Optional[bool] = None,
    disable_env_checker: Optional[bool] = None,
    **kwargs,
) -> Env:
    """Create an environment according to the given ID."""
```

The `make()` function creates an environment instance from an ID or spec. It handles:
1. Looking up the environment in the registry
2. Creating the environment instance
3. Applying standard wrappers (TimeLimit, OrderEnforcing, etc.)
4. Passing additional kwargs to the environment constructor

Example:
```python
env = gym.make("CartPole-v1", render_mode="human")
```

Sources: [gym/envs/registration.py:502-690](https://github.com/openai/gym/blob/main/gym/envs/registration.py)

### Environment Spec Retrieval

```python
def spec(env_id: str) -> EnvSpec:
    """Retrieve the spec for the given environment from the global registry."""
```

The `spec()` function returns the specification for an environment without creating it.

Example:
```python
spec = gym.spec("CartPole-v1")
print(spec.max_episode_steps)  # 500
```

Sources: [gym/envs/registration.py:694-703](https://github.com/openai/gym/blob/main/gym/envs/registration.py)

## Registration Format and Available Environments

### Environment ID Format

The Gym environment ID follows the format: `[namespace/]name-v{version}`

- `namespace` (optional): Identifies the provider/package of the environment
- `name`: The environment name
- `version`: An integer version number

Example IDs:
- `CartPole-v1` (no namespace)
- `ALE/Breakout-v5` (with namespace)

### Built-in Environments

Below is a table of some of the built-in environments in Gym:

| ID | Description | Action Space | Observation Space |
|----|-------------|--------------|------------------|
| `CartPole-v1` | A pole balanced on a cart | `Discrete(2)` | `Box(4,)` |
| `MountainCar-v0` | A car climbing a mountain | `Discrete(3)` | `Box(2,)` |
| `Pendulum-v1` | A swinging pendulum | `Box(1,)` | `Box(3,)` |
| `Acrobot-v1` | A double pendulum | `Discrete(3)` | `Box(6,)` |
| `LunarLander-v2` | A spacecraft landing on the moon | `Discrete(4)` | `Box(8,)` |
| `BipedalWalker-v3` | A 2D biped walker | `Box(4,)` | `Box(24,)` |
| `HalfCheetah-v4` | A 2D cheetah robot | `Box(6,)` | `Box(17,)` |
| `Ant-v4` | A 3D ant robot | `Box(8,)` | `Box(27,)` |
| `Humanoid-v4` | A 3D humanoid robot | `Box(17,)` | `Box(376,)` |

Sources: [gym/envs/__init__.py:11-320](https://github.com/openai/gym/blob/main/gym/envs/__init__.py)

## Utility Functions

### Random Number Generation

```python
def np_random(seed: Optional[int] = None) -> Tuple[np.random.Generator, Any]:
    """Generates a random number generator from the seed and returns the Generator and seed."""
```

The `np_random()` function creates a random number generator with the given seed. This is used internally by environments and spaces to ensure reproducible random behavior.

Example:
```python
from gym.utils import seeding
rng, seed = seeding.np_random(42)
```

Sources: [gym/utils/seeding.py:9-30](https://github.com/openai/gym/blob/main/gym/utils/seeding.py)

### Categorical Sampling

```python
def categorical_sample(prob_n, np_random: np.random.Generator):
    """Sample from categorical distribution where each row specifies class probabilities."""
```

The `categorical_sample()` function samples from a categorical distribution. This is commonly used in stochastic environments.

Sources: [gym/envs/toy_text/utils.py:4-8](https://github.com/openai/gym/blob/main/gym/envs/toy_text/utils.py)

## Typical Usage Pattern

The following diagram illustrates the typical usage pattern for Gym:

```mermaid
sequenceDiagram
    participant A as Agent
    participant E as Environment
    
    Note over A,E: Environment Creation
    A->>E: gym.make("EnvID")
    
    Note over A,E: Episode Loop
    loop Until done
        A->>E: env.reset() (first iteration)
        E->>A: observation, info
        
        loop Until terminated or truncated
            A->>A: Select action
            A->>E: env.step(action)
            E->>A: observation, reward, terminated, truncated, info
        end
    end
    
    A->>E: env.close()
```

This diagram shows:
1. Creating an environment using `gym.make()`
2. Starting an episode with `env.reset()`
3. Running the agent-environment loop with `env.step()`
4. Cleaning up with `env.close()`

Sources: [gym/__init__.py:1-43](https://github.com/openai/gym/blob/main/gym/__init__.py), [gym/core.py:35-210](https://github.com/openai/gym/blob/main/gym/core.py)

---

# Page: License and Credits

# License and Credits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [gym/version.py](gym/version.py)
- [py.Dockerfile](py.Dockerfile)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test_requirements.txt](test_requirements.txt)

</details>



This document provides comprehensive information about the licensing, attributions, and credits for the OpenAI Gym library. For information about creating custom environments or contributing to the project, see [Development Guide](#5).

## License Information

OpenAI Gym is released under the MIT License, which provides users with significant freedom to use, modify, and distribute the software. Below are the key details of the license and special considerations for specific components.

### MIT License

The core OpenAI Gym library is licensed under the MIT License, which grants permission to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the software, provided that the original copyright notice and permission notice are included in all copies.

The MIT License is a permissive license that places minimal restrictions on reuse, making it ideal for both academic and commercial purposes.

```
The MIT License

Copyright (c) 2016 OpenAI (https://openai.com)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
```

Sources: [LICENSE.md:1-21]()

### MuJoCo Models License

The MuJoCo models included in the Gym library are derived from MuJoCo models developed by Roboti LLC and are subject to a separate license:

```
This file is part of MuJoCo.     
Copyright 2009-2015 Roboti LLC.	
Mujoco		:: Advanced physics simulation engine
Source		: www.roboti.us
Version		: 1.31
Released 	: 23Apr16
Author		:: Vikash Kumar
Contacts 	: kumar@roboti.us
```

Users should be aware that while the Gym code is MIT licensed, the MuJoCo models have their own licensing terms that may impose additional restrictions.

Sources: [LICENSE.md:23-34]()

## Project Ownership and Maintenance

```mermaid
flowchart LR
    subgraph "Timeline"
        direction LR
        OpenAI["OpenAI\n(Original Creator)"] --> Community["Gym Community\n(Current Maintainer)"]
    end

    subgraph "Maintainers"
        direction TB
        Primary["Primary Contact:\njkterry@umd.edu"] 
        Contributors["Community\nContributors"]
    end

    Community --> Primary
    Community --> Contributors
```

OpenAI Gym was originally created by OpenAI in 2016. Over time, the library has transitioned to being maintained by the broader "Gym Community" rather than solely by OpenAI. The current primary contact for the project is listed as "jkterry@umd.edu" in the setup configuration.

Sources: [setup.py:51-52](), [LICENSE.md:3]()

## Version Information

The current version of OpenAI Gym at the time of this documentation is **0.26.2**. Version information is stored in the `gym/version.py` file and is used during the setup process.

To check the version of your installed Gym package, you can use:

```python
import gym
print(gym.__version__)
```

Sources: [gym/version.py:1](), [setup.py:7-12]()

## Dependencies and Requirements

OpenAI Gym has both core dependencies required for basic functionality and optional dependencies for specific environment types. Below is a detailed breakdown of these dependencies.

### Core Dependencies

These packages are required for all Gym installations:

| Dependency | Required Version | Purpose |
|------------|------------------|---------|
| numpy | >= 1.18.0 | Numerical computations |
| cloudpickle | >= 1.2.0 | Serialization |
| importlib_metadata | >= 4.8.0 (Python < 3.10) | Metadata handling |
| gym_notices | >= 0.0.4 | Notices and warnings |
| dataclasses | == 0.8 (Python 3.6 only) | Data class functionality |

Sources: [setup.py:64-69](), [requirements.txt:1-5]()

### Environment-Specific Dependencies

The following dependencies are required only for specific environment types:

```mermaid
graph TD
    Gym["OpenAI Gym\nCore Package"]
    
    subgraph "Environment Types"
        Atari["Atari\nEnvironments"]
        Box2D["Box2D\nEnvironments"]
        ClassicControl["Classic Control\nEnvironments"]
        MuJoCo["MuJoCo\nEnvironments"]
        ToyText["Toy Text\nEnvironments"]
        Other["Other\nUtilities"]
    end
    
    Gym --> Atari
    Gym --> Box2D
    Gym --> ClassicControl
    Gym --> MuJoCo
    Gym --> ToyText
    Gym --> Other
    
    Atari -->|"requires"| ALEPy["ale-py~=0.8.0"]
    Atari -->|"optional"| AutoROM["autorom[accept-rom-license]~=0.4.2"]
    
    Box2D -->|"requires"| Box2DPy["box2d-py==2.3.5"]
    Box2D -->|"requires"| PyGame1["pygame==2.1.0"]
    Box2D -->|"requires"| Swig["swig==4.*"]
    
    ClassicControl -->|"requires"| PyGame2["pygame==2.1.0"]
    
    MuJoCo -->|"option 1"| MuJoCoPy["mujoco_py<2.2,>=2.1"]
    MuJoCo -->|"option 2"| MuJoCoLib["mujoco==2.2"]
    MuJoCo -->|"requires"| Imageio["imageio>=2.14.1"]
    
    ToyText -->|"requires"| PyGame3["pygame==2.1.0"]
    
    Other -->|"requires"| LZ4["lz4>=3.1.0"]
    Other -->|"requires"| OpenCV["opencv-python>=3.0"]
    Other -->|"requires"| Matplotlib["matplotlib>=3.0"]
    Other -->|"requires"| MoviePy["moviepy>=1.0.0"]
```

Table of optional dependencies by environment type:

| Environment Type | Dependencies |
|------------------|-------------|
| Atari | ale-py ~= 0.8.0 |
| Atari (ROM license) | autorom[accept-rom-license] ~= 0.4.2 |
| Box2D | box2d-py == 2.3.5, pygame == 2.1.0, swig == 4.* |
| Classic Control | pygame == 2.1.0 |
| MuJoCo (option 1) | mujoco_py < 2.2, >= 2.1 |
| MuJoCo (option 2) | mujoco == 2.2, imageio >= 2.14.1 |
| Toy Text | pygame == 2.1.0 |
| Other Utilities | lz4 >= 3.1.0, opencv-python >= 3.0, matplotlib >= 3.0, moviepy >= 1.0.0 |

Sources: [setup.py:14-23](), [requirements.txt:7-15](), [test_requirements.txt:1-8]()

### Installation Options

Gym's setup allows for installing specific dependency groups using pip extras. For example:
- Basic installation: `pip install gym`
- With Atari support: `pip install gym[atari]`
- With all environments: `pip install gym[all]`
- For testing: `pip install gym[testing]`

Sources: [setup.py:15-36]()

## Python Compatibility

OpenAI Gym is compatible with Python 3.6 and later versions. The setup classifiers indicate support for:
- Python 3.6
- Python 3.7
- Python 3.8
- Python 3.9
- Python 3.10

Sources: [setup.py:53-61](), [setup.py:85]()

## How to Cite

While not explicitly mentioned in the provided files, academic work that uses OpenAI Gym should typically cite the original paper:

```
Brockman, G., Cheung, V., Pettersson, L., Schneider, J., Schulman, J., Tang, J., & Zaremba, W. (2016). 
OpenAI Gym. arXiv preprint arXiv:1606.01540.
```

## Project Resources

- Official website: https://www.gymlibrary.dev/
- GitHub repository: https://github.com/openai/gym

Sources: [setup.py:87]()