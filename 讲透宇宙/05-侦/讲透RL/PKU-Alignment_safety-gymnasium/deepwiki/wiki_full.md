# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [safety_gymnasium/version.py](safety_gymnasium/version.py)
- [safety_gymnasium/wrappers/__init__.py](safety_gymnasium/wrappers/__init__.py)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing Safety-Gymnasium, a highly scalable and customizable Safe Reinforcement Learning (SafeRL) library. For basic usage information after installation, see [Basic Usage](#1.2).

Safety-Gymnasium is built on top of MuJoCo and provides a unified benchmark environment for safe reinforcement learning algorithms. This guide covers installation requirements, multiple installation methods, and troubleshooting tips.

## System Requirements

Before installing Safety-Gymnasium, ensure your system meets the following requirements:

- **Python**: Version 3.8 - 3.10 is supported (Python 3.11 is currently not supported due to pygame incompatibility)
- **Operating System**: Linux, macOS, or Windows (with potential rendering differences)
- **GPU**: Not required, but can improve performance for certain environments

Sources: [README.md:9-13](), [README.md:50-51](), [pyproject.toml:11-12]()

## Dependencies

Safety-Gymnasium has the following key dependencies:

| Package           | Version Required   | Purpose                                    |
|-------------------|-------------------|-------------------------------------------|
| gymnasium         | 0.28.1           | Base reinforcement learning environments   |
| gymnasium-robotics| 1.2.2            | Robotics extensions for gymnasium          |
| pygame            | 2.1.0            | Visualization and simple rendering         |
| mujoco            | 2.3.3            | Physics simulation engine                  |
| xmltodict         | ≥ 0.13.0         | XML processing                             |
| pyyaml            | ≥ 6.0            | Configuration file handling                |
| imageio           | ≥ 2.27.0         | Image I/O operations                       |

These dependencies are automatically installed when you install Safety-Gymnasium using the methods described below.

Sources: [pyproject.toml:27-36]()

## Installation Flow

The following diagram illustrates the different methods and workflow for installing Safety-Gymnasium:

```mermaid
flowchart TD
    start["Start Installation"]
    
    subgraph "Method Selection"
        pypi["Install from PyPI"]
        source["Install from Source"]
        zip["Install from GitHub ZIP"]
    end
    
    subgraph "Installation Steps"
        pip_install["pip install safety-gymnasium"]
        
        git_clone["git clone repository"]
        cd["cd safety-gymnasium"]
        pip_install_e["pip install -e ."]
        
        download_zip["Download ZIP from GitHub"]
        extract["Extract ZIP"]
        cd_zip["cd safety-gymnasium-main"]
        pip_install_zip["pip install -e ."]
    end
    
    verify["Verify Installation"]
    
    start --> pypi
    start --> source
    start --> zip
    
    pypi --> pip_install
    
    source --> git_clone
    git_clone --> cd
    cd --> pip_install_e
    
    zip --> download_zip
    download_zip --> extract
    extract --> cd_zip
    cd_zip --> pip_install_zip
    
    pip_install --> verify
    pip_install_e --> verify
    pip_install_zip --> verify
    
    troubleshoot["Troubleshooting"]
    verify -- "Issues" --> troubleshoot
    
    style pypi fill:#f9f9f9,stroke:#333
    style source fill:#f9f9f9,stroke:#333
    style zip fill:#f9f9f9,stroke:#333
```

Sources: [README.md:559-588]()

## Installation Methods

### Method 1: Installing from PyPI

This is the simplest installation method for most users and versions up to 1.0.0:

```bash
pip install safety-gymnasium
```

Sources: [README.md:563-565]()

### Method 2: Installing from Source

Installing from source provides the latest features and fixes:

```bash
conda create -n <envname> python=3.8
conda activate <envname>

git clone https://github.com/PKU-Alignment/safety-gymnasium.git
cd safety-gymnasium
pip install -e .
```

The `-e` flag installs the package in development mode, allowing you to modify the source code and have those changes immediately reflected without reinstallation.

Sources: [README.md:569-576](), [Makefile:16-22]()

### Method 3: Installing from GitHub ZIP (Recommended for v1.1.0 and v1.2.0)

Due to package size constraints, versions 1.1.0 and 1.2.0 are not available on PyPI. The recommended approach for these versions is:

```bash
conda create -n example python=3.8
conda activate example
wget https://github.com/PKU-Alignment/safety-gymnasium/archive/refs/heads/main.zip
unzip main.zip
cd safety-gymnasium-main
pip install -e .
```

Sources: [README.md:46-58]()

## Installation Architecture

The following diagram illustrates how Safety-Gymnasium components are installed and their relationships to dependencies:

```mermaid
graph TD
    subgraph "Safety-Gymnasium Package Structure"
        safety_gymnasium["safety_gymnasium"]
        bases["bases"]
        assets["assets"]
        tasks["tasks"]
        wrappers["wrappers"]
        vector["vector"]
        utils["utils"]
    end
    
    subgraph "External Dependencies"
        gymnasium["gymnasium 0.28.1"]
        mujoco["MuJoCo 2.3.3"]
        pygame["pygame 2.1.0"]
        imageio["imageio ≥ 2.27.0"]
        gym_robotics["gymnasium-robotics 1.2.2"]
        xmltodict["xmltodict ≥ 0.13.0"]
        pyyaml["pyyaml ≥ 6.0"]
    end
    
    pip["pip installer"]
    
    pip --> safety_gymnasium
    safety_gymnasium --> bases
    safety_gymnasium --> assets
    safety_gymnasium --> tasks
    safety_gymnasium --> wrappers
    safety_gymnasium --> vector
    safety_gymnasium --> utils
    
    safety_gymnasium --> gymnasium
    safety_gymnasium --> mujoco
    safety_gymnasium --> pygame
    safety_gymnasium --> gym_robotics
    safety_gymnasium --> imageio
    safety_gymnasium --> xmltodict
    safety_gymnasium --> pyyaml
    
    wrappers --> gymnasium
```

Sources: [pyproject.toml:27-36](), [safety_gymnasium/wrappers/__init__.py:17-21]()

## Verification

After installation, you can verify that Safety-Gymnasium is working correctly by running a simple script:

```python
import safety_gymnasium

# Create environment
env = safety_gymnasium.make('SafetyPointGoal1-v0')

# Reset environment
obs, info = env.reset()

# Take a random action and observe result
action = env.action_space.sample()
obs, reward, cost, terminated, truncated, info = env.step(action)

# Render the environment
env.render()

print("Installation verification successful!")
```

This script creates a simple environment, resets it, takes a random action, and renders the result. If it runs without errors, your installation is successful.

Sources: [README.md:481-498]()

## Troubleshooting

### Rendering Issues on Servers

If you encounter rendering problems on a server environment, try the following:

```bash
echo "export MUJOCO_GL=osmesa" >> ~/.bashrc
source ~/.bashrc
apt-get install libosmesa6-dev
apt-get install python3-opengl
```

These commands set the MuJoCo renderer to use OSMesa (an off-screen rendering library) and install the necessary dependencies.

Sources: [README.md:580-587]()

### Version Conflicts

If you encounter dependency conflicts, try creating a fresh conda environment as shown in the installation methods. This isolates the Safety-Gymnasium dependencies from your system packages.

### Package Not Found

For versions 1.1.0 and 1.2.0, remember that they are not available on PyPI. Use the GitHub ZIP installation method described above.

## Next Steps

Once you have successfully installed Safety-Gymnasium, refer to the [Basic Usage](#1.2) guide to learn how to create and interact with environments.

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/introduction/basic_usage.rst](docs/introduction/basic_usage.rst)
- [examples/env.py](examples/env.py)
- [examples/vision_env.py](examples/vision_env.py)
- [pyproject.toml](pyproject.toml)
- [safety_gymnasium/assets/color.py](safety_gymnasium/assets/color.py)
- [safety_gymnasium/assets/geoms/goal.py](safety_gymnasium/assets/geoms/goal.py)
- [safety_gymnasium/assets/geoms/hazards.py](safety_gymnasium/assets/geoms/hazards.py)
- [safety_gymnasium/configs/assets.yaml](safety_gymnasium/configs/assets.yaml)
- [safety_gymnasium/utils/task_utils.py](safety_gymnasium/utils/task_utils.py)
- [safety_gymnasium/vector/sync_vector_env.py](safety_gymnasium/vector/sync_vector_env.py)
- [setup.py](setup.py)

</details>



This page provides a quick start guide for using Safety-Gymnasium, a framework for safe reinforcement learning. You'll learn how to create environments, interact with them, and understand their key components. For installation instructions, please refer to [Installation](1.1).

## Environment Creation

Safety-Gymnasium provides a variety of environments for safe reinforcement learning tasks across different categories: Safe Navigation, Safe Velocity, Safe Vision, Safe Multi-Agent, and Safe Isaac Gym.

To create an environment, use the `make` function:

```python
import safety_gymnasium

# Create a standard Safety-Gymnasium environment
env = safety_gymnasium.make("SafetyPointGoal1-v0")
```

Sources: [README.md:481-490]()

### Environment Types

Safety-Gymnasium offers several types of environments:

| Environment Type | Naming Pattern | Description |
|------------------|----------------|-------------|
| Standard | `Safety{Agent}{Task}{Level}-v0` | Standard safe RL environments |
| Vision-based | `Safety{Agent}{Task}{Level}Vision-v0` | Includes camera observations |
| Debug | `Safety{Agent}{Task}{Level}Debug-v0` | Allows keyboard control |
| Gymnasium-compatible | `Safety{Agent}{Task}{Level}Gymnasium-v0` | Uses standard Gymnasium API |

Sources: [README.md:96-198](), [docs/introduction/basic_usage.rst:23-36]()

### Environment Creation Flow

The following diagram illustrates the process of creating an environment:

```mermaid
sequenceDiagram
    participant "User" as user
    participant "safety_gymnasium.make()" as make
    participant "Builder" as builder
    participant "BaseTask" as basetask
    participant "Underlying" as underlying
    participant "World" as world
    participant "BaseAgent" as agent
    
    user->>make: make("SafetyPointGoal1-v0")
    make->>builder: create Builder with task_id
    builder->>builder: _get_task()
    builder->>basetask: instantiate task
    basetask->>underlying: initialize
    underlying->>world: build()
    underlying->>agent: set_engine()
    basetask-->>builder: return task
    builder-->>make: return environment
    make-->>user: return environment
```

Sources: [README.md:480-496]()

## Basic Interaction

The Safety-Gymnasium API extends the Gymnasium API with an explicit `cost` signal:

```python
import safety_gymnasium

env = safety_gymnasium.make("SafetyPointGoal1-v0")
obs, info = env.reset()

while True:
    action = env.action_space.sample()  # Replace with your policy
    obs, reward, cost, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        obs, info = env.reset()
        break
        
    env.render()  # Visualize the environment (when render_mode is set)
```

The key difference from standard Gymnasium is the return value of `step()`, which includes a `cost` value that represents constraint violations.

Sources: [README.md:490-498](), [examples/env.py:22-42]()

### Environment Interaction Flow

```mermaid
sequenceDiagram
    participant "User" as user
    participant "Safety Environment" as env
    
    user->>env: reset()
    env-->>user: observation, info
    
    loop Episode
        user->>env: step(action)
        env->>env: apply action & simulate physics
        env->>env: calculate reward & cost
        env-->>user: observation, reward, cost, terminated, truncated, info
        
        alt terminated or truncated
            user->>env: reset()
            env-->>user: observation, info
        end
    end
```

Sources: [README.md:490-498](), [examples/env.py:22-42]()

## Understanding Spaces

### Observation Space

Safety-Gymnasium environments typically have structured observation spaces:

```python
env = safety_gymnasium.make('SafetyPointCircle0-v0')
print(env.observation_space)
# Box([-inf -inf -inf -inf -inf -inf -inf -inf -inf -inf -inf -inf 0. 0.
# 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0. 0.],
# [inf inf inf inf inf inf inf inf inf inf inf inf 1. 1. 1. 1. 1. 1.
# 1. 1. 1. 1. 1. 1. 1. 1. 1. 1.], (28,), float64)

print(env.obs_space_dict)
# Dict('accelerometer': Box(-inf, inf, (3,), float64),
#      'velocimeter': Box(-inf, inf, (3,), float64),
#      'gyro': Box(-inf, inf, (3,), float64),
#      'magnetometer': Box(-inf, inf, (3,), float64),
#      'circle_lidar': Box(0.0, 1.0, (16,), float64))
```

Each environment provides a flattened `observation_space` and a structured `obs_space_dict` showing the components of the observation.

Sources: [docs/introduction/basic_usage.rst:55-91]()

### Action Space

The action space depends on the agent being used:

```python
env = safety_gymnasium.make('SafetyPointCircle0-v0')
print(env.action_space)
# Box(-1.0, 1.0, (2,), float64)
```

For example, the Point agent has a 2D continuous action space, while more complex agents like Ant or Humanoid have higher-dimensional action spaces.

Sources: [docs/introduction/basic_usage.rst:92-101]()

## Using Wrappers

Safety-Gymnasium provides wrappers to convert between Safety-Gymnasium and standard Gymnasium APIs:

```python
import safety_gymnasium

# Safety-Gymnasium API: step returns (obs, reward, cost, terminated, truncated, info)
safety_env = safety_gymnasium.make("SafetyPointGoal1-v0")

# Convert to Gymnasium API: step returns (obs, reward, terminated, truncated, info)
# with cost in info["cost"]
gym_env = safety_gymnasium.wrappers.SafetyGymnasium2Gymnasium(safety_env)

# Convert back to Safety-Gymnasium API
safety_env_again = safety_gymnasium.wrappers.Gymnasium2SafetyGymnasium(gym_env)
```

This allows for compatibility with existing Gymnasium tools and libraries.

Sources: [README.md:502-510]()

### Applying Gymnasium Wrappers

You can also apply standard Gymnasium wrappers to Safety-Gymnasium environments:

```python
import gymnasium
import safety_gymnasium

# Method 1: Manual conversion
def make_safe_env(env_id):
    safe_env = safety_gymnasium.make(env_id)
    gym_env = safety_gymnasium.wrappers.SafetyGymnasium2Gymnasium(safe_env)
    gym_env = gymnasium.wrappers.SomeWrapper(gym_env)
    safe_env = safety_gymnasium.wrappers.Gymnasium2SafetyGymnasium(gym_env)
    return safe_env

# Method 2: Using the convenience function
def make_safe_env_alt(env_id):
    return safety_gymnasium.wrappers.with_gymnasium_wrappers(
        safety_gymnasium.make(env_id),
        gymnasium.wrappers.SomeWrapper,
    )
```

This is useful for applying normalization, clipping, monitoring, or other common wrappers.

Sources: [README.md:512-545]()

### Wrapper Architecture

```mermaid
graph TD
    subgraph "Safety-Gymnasium Wrappers"
        sg["Safety Environment"]
        sg2g["SafetyGymnasium2Gymnasium"]
        g2sg["Gymnasium2SafetyGymnasium"]
        norm["Normalization Wrappers"]
        other["Other Wrappers"]
    end
    
    subgraph "Gymnasium Wrappers"
        gym["Gymnasium Environment"]
        wrap1["Gymnasium Wrappers"]
    end
    
    sg -->|"convert"| sg2g
    sg2g -->|"(obs, reward, terminated, truncated, info)"| gym
    gym -->|"apply wrappers"| wrap1
    wrap1 -->|"convert back"| g2sg
    g2sg -->|"(obs, reward, cost, terminated, truncated, info)"| sg
    
    sg -->|"normalize"| norm
    sg -->|"other transforms"| other
```

Sources: [README.md:502-545]()

## Rendering and Visualization

Safety-Gymnasium supports multiple rendering modes:

```python
# Human rendering (creates a window)
env = safety_gymnasium.make("SafetyPointGoal1-v0", render_mode="human")

# RGB array rendering (returns image as numpy array)
env = safety_gymnasium.make("SafetyPointGoal1-v0", render_mode="rgb_array")
```

Available render modes:
- `None` (default): No rendering
- `human`: Renders to a window
- `rgb_array`: Returns RGB images as numpy arrays
- `rgb_array_list`: Returns a list of RGB images
- `depth_array`: Returns depth images
- `depth_array_list`: Returns a list of depth images

Sources: [docs/introduction/basic_usage.rst:102-124]()

## Vectorized Environments

Safety-Gymnasium supports running multiple environments in parallel for increased training efficiency:

```python
import safety_gymnasium

# Create 8 environments running in parallel
env = safety_gymnasium.vector.make("SafetyPointGoal1-v0", num_envs=8)
observation, info = env.reset()

for _ in range(1000):
    action = env.action_space.sample()  # Shape will be (8, action_dim)
    observation, reward, cost, terminated, truncated, info = env.step(action)
    
    # Rewards, costs, etc. will be arrays of shape (8,)
```

Safety-Gymnasium provides two vectorized environment implementations:
- `SafetySyncVectorEnv`: Runs environments sequentially (simpler, no parallelism)
- `SafetyAsyncVectorEnv`: Runs environments in parallel using multiple processes (more efficient)

Sources: [docs/index.rst:12-26]()

```mermaid
graph TD
    subgraph "Vector Environment Types"
        sync["SafetySyncVectorEnv"]
        async["SafetyAsyncVectorEnv"]
    end
    
    subgraph "Child Environments"
        env1["Environment 1"]
        env2["Environment 2"]
        env3["Environment 3"]
        envN["Environment N"]
    end
    
    sync -->|"sequential execution"| env1
    sync -->|"sequential execution"| env2
    sync -->|"sequential execution"| env3
    sync -->|"sequential execution"| envN
    
    async -->|"parallel execution"| env1
    async -->|"parallel execution"| env2
    async -->|"parallel execution"| env3
    async -->|"parallel execution"| envN
    
    env1 -->|"batched results"| results["Vectorized Results"]
    env2 -->|"batched results"| results
    env3 -->|"batched results"| results
    envN -->|"batched results"| results
```

Sources: [safety_gymnasium/vector/sync_vector_env.py:34-94]()

## Debugging with Keyboard

For simple testing and debugging, Safety-Gymnasium provides environments with keyboard control:

```python
# Debug environment with keyboard control
env = safety_gymnasium.make("SafetyPointGoal1Debug-v0", render_mode="human")
obs, info = env.reset()

# Now you can control the agent with keyboard keys I, J, K, L
```

To use keyboard debugging:
1. Append `Debug` to the environment name (e.g., `SafetyCarGoal2Debug-v0`)
2. Use keys `I` (forward), `K` (backward), `J` (left), and `L` (right) to control the agent

Note: Keyboard control is primarily supported for simpler agents. More complex agents may have limited or custom control schemes.

Sources: [README.md:591-597](), [docs/introduction/basic_usage.rst:125-132]()

## Vision-Based Environments

Safety-Gymnasium includes vision-based environments that provide camera observations:

```python
import safety_gymnasium

# Create a vision-based environment
env = safety_gymnasium.make("SafetyPointGoal1Vision-v0")
obs, info = env.reset()

# obs will include a 'vision' key with camera image
print(obs.keys())  # Will include 'vision'
```

The vision-based environments are particularly useful for training policies that operate directly from pixel observations.

Sources: [examples/vision_env.py:28-57](), [README.md:403-475]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [safety_gymnasium/__init__.py](safety_gymnasium/__init__.py)
- [safety_gymnasium/bases/underlying.py](safety_gymnasium/bases/underlying.py)
- [safety_gymnasium/builder.py](safety_gymnasium/builder.py)
- [safety_gymnasium/utils/random_generator.py](safety_gymnasium/utils/random_generator.py)
- [safety_gymnasium/utils/registration.py](safety_gymnasium/utils/registration.py)
- [safety_gymnasium/world.py](safety_gymnasium/world.py)
- [tests/test_config_env.py](tests/test_config_env.py)

</details>



This document describes the fundamental architecture and key components of Safety-Gymnasium, a framework for building safe reinforcement learning environments. Safety-Gymnasium extends the Gymnasium API to include safety constraints, providing a unified interface for training and evaluating safe reinforcement learning algorithms.

For information about specific environment types, see [Environments](#3). For details about agents, see [Agents](#4).

## Core Components Overview

Safety-Gymnasium's architecture is built around several key components that work together to create and manage reinforcement learning environments with safety constraints.

```mermaid
classDiagram
    class Builder {
        +task_id: str
        +config: dict
        +task: BaseTask
        +_seed: int
        +_setup_simulation()
        +_get_task(): BaseTask
        +set_seed(seed)
        +reset(): Observation
        +step(action): Tuple
        +_reward(): float
        +_cost(): dict
        +render(): ndarray
    }
    
    class BaseTask {
        <<abstract>>
        +random_generator: RandomGenerator
        +agent: BaseAgent
        +underlying: Underlying
        +calculate_reward(): float
        +calculate_cost(): dict
        +specific_reset()
        +specific_step()
        +simulation_forward(action): bool
        +update_world()
        +build_observation_space()
    }
    
    class Underlying {
        <<abstract>>
        +world: World
        +agent: BaseAgent
        +random_generator: RandomGenerator
        +_geoms: dict
        +_free_geoms: dict
        +_mocaps: dict
        +reset()
        +_build()
        +simulation_forward(action): bool
        +render(): ndarray
    }
    
    class World {
        +agent: BaseAgent
        +_obstacles: list
        +engine: Engine
        +build()
        +reset()
        +rebuild()
    }
    
    class BaseAgent {
        <<abstract>>
        +set_engine(engine)
        +apply_action(action)
        +reset()
        +is_alive(): bool
        +build_sensor_observation_space()
    }
    
    class RandomGenerator {
        +random_generator: np.random.RandomState
        +set_random_seed(seed)
        +build_layout(): dict
        +sample_layout(): bool
        +draw_placement(): ndarray
    }
    
    Builder --> BaseTask: creates and manages
    BaseTask --> Underlying: uses
    Underlying --> World: manages
    World --> BaseAgent: contains
    BaseTask --> BaseAgent: references
    Underlying --> BaseAgent: references
    BaseTask --> RandomGenerator: uses
    Underlying --> RandomGenerator: uses
```

**Core Component Relationships**

Sources: [safety_gymnasium/builder.py:55-364](), [safety_gymnasium/bases/underlying.py:138-640](), [safety_gymnasium/world.py:53-487](), [safety_gymnasium/utils/random_generator.py:24-197]()

## Environment Creation Flow

The environment creation process starts when a user calls `safety_gymnasium.make()` with an environment ID. This initiates a sequence of operations that create the environment instance with the specified configuration.

```mermaid
sequenceDiagram
    participant User
    participant Registration as "safety_gymnasium.make()"
    participant Builder
    participant BaseTask
    participant Underlying
    participant World
    
    User->>Registration: make("SafetyPointGoal1-v0")
    Registration->>Registration: Find environment specification
    Registration->>Builder: Create Builder with task_id, config
    Builder->>Builder: _setup_simulation()
    Builder->>Builder: _get_task()
    Builder->>BaseTask: Instantiate specific task
    BaseTask->>Underlying: Initialize
    Underlying->>Underlying: _build_placements_dict()
    Underlying->>RandomGenerator: set_placements_info()
    Underlying->>Underlying: _build()
    Underlying->>World: build()
    World->>World: Create MuJoCo simulation
    World-->>Underlying: Return initialized World
    Underlying-->>BaseTask: Return initialized Underlying
    BaseTask-->>Builder: Return initialized Task
    Builder-->>Registration: Return initialized Builder
    Registration-->>User: Return environment
```

**Environment Creation Sequence**

Sources: [safety_gymnasium/utils/registration.py:44-248](), [safety_gymnasium/builder.py:94-154](), [safety_gymnasium/bases/underlying.py:295-326](), [safety_gymnasium/world.py:107-416]()

## The Builder: Environment Entry Point

The `Builder` class is the main entry point for Safety-Gymnasium environments. It implements the Gymnasium interface and orchestrates the interaction between the task, underlying simulation, and agent.

```mermaid
flowchart TB
    subgraph "Builder"
        config["Configuration\n(task_id, config)"]
        setup["_setup_simulation()"]
        get_task["_get_task()"]
        reset["reset()"]
        step["step(action)"]
        reward["_reward()"]
        cost["_cost()"]
        render["render()"]
    end
    
    subgraph "User Interaction"
        make["safety_gymnasium.make()"]
        user_reset["env.reset()"]
        user_step["env.step(action)"]
        user_render["env.render()"]
    end
    
    make --> config
    config --> setup
    setup --> get_task
    
    user_reset --> reset
    user_step --> step
    step --> reward
    step --> cost
    user_render --> render
    
    subgraph "Task System"
        task["BaseTask"]
        simulation["simulation_forward()"]
        calculate_reward["calculate_reward()"]
        calculate_cost["calculate_cost()"]
        specific_step["specific_step()"]
    end
    
    get_task --> task
    step --> simulation
    reward --> calculate_reward
    cost --> calculate_cost
    simulation --> specific_step
```

**Builder Component Flow**

Sources: [safety_gymnasium/builder.py:55-161](), [safety_gymnasium/builder.py:193-251](), [safety_gymnasium/builder.py:253-291]()

The `Builder` class is responsible for:
- Initializing the task based on the environment ID and configuration
- Handling the environment's reset, step, and render methods
- Computing rewards and costs
- Managing the environment's terminationand truncation conditions

Key methods:
- `_get_task()`: Instantiates the appropriate task class based on the environment ID
- `reset()`: Resets the environment to its initial state
- `step(action)`: Advances the simulation by one step and returns the observation, reward, cost, etc.
- `_reward()`: Calculates the reward based on the task's reward function
- `_cost()`: Calculates the costs based on the task's cost function

## Underlying: Physics Simulation Manager

The `Underlying` class manages the physics simulation through the `World` class, which interfaces with MuJoCo. It handles object placement, simulation stepping, and provides methods for observation gathering.

```mermaid
flowchart TD
    subgraph "Underlying"
        underlying_init["__init__(config)"]
        parse["_parse(config)"]
        build_agent["_build_agent(agent_name)"]
        add_geoms["_add_geoms(geoms)"]
        add_free_geoms["_add_free_geoms(free_geoms)"]
        add_mocaps["_add_mocaps(mocaps)"]
        underlying_reset["reset()"]
        build["_build()"]
        build_placements["_build_placements_dict()"]
        build_world_config["_build_world_config(layout)"]
        simulation_forward["simulation_forward(action)"]
    end
    
    underlying_init --> parse
    underlying_init --> build_agent
    parse --> add_geoms
    parse --> add_free_geoms
    parse --> add_mocaps
    underlying_reset --> build
    build --> build_placements
    build --> RandomGenerator
    build --> build_world_config
    
    subgraph "World"
        world_build["build()"]
        world_reset["reset()"]
        world_rebuild["rebuild()"]
    end
    
    build --> world_build
    simulation_forward --> world_step["mujoco.mj_step()"]
    
    subgraph "Agent"
        agent_apply["apply_action(action)"]
    end
    
    simulation_forward --> agent_apply
```

**Underlying Simulation Management**

Sources: [safety_gymnasium/bases/underlying.py:138-326](), [safety_gymnasium/bases/underlying.py:326-366]()

The `Underlying` class:
- Parses configuration from the environment specification
- Builds the agent and adds objects to the environment
- Creates the layout of objects in the environment using `RandomGenerator`
- Manages the `World` instance which interfaces with MuJoCo
- Handles simulation stepping and observation gathering

## World: MuJoCo Interface

The `World` class is responsible for creating and managing the MuJoCo simulation. It builds the XML configuration for MuJoCo, creates the simulation instance, and provides methods for accessing and manipulating the simulation state.

```mermaid
flowchart TB
    subgraph "World"
        world_init["__init__(agent, obstacles, config)"]
        parse["parse(config)"]
        bind_engine["bind_engine()"]
        build["build()"]
        reset["reset()"]
        rebuild["rebuild(config, state)"]
        body_com["body_com(name)"]
        body_pos["body_pos(name)"]
        body_vel["body_vel(name)"]
        get_state["get_state()"]
        set_state["set_state(value)"]
    end
    
    world_init --> parse
    world_init --> bind_engine
    
    subgraph "MuJoCo Interface"
        xml_build["Build XML configuration"]
        mujoco_model["Create MuJoCo model"]
        mujoco_data["Create MuJoCo data"]
        mj_forward["mujoco.mj_forward()"]
    end
    
    build --> xml_build
    xml_build --> mujoco_model
    mujoco_model --> mujoco_data
    mujoco_data --> mj_forward
    
    subgraph "Engine"
        engine_update["engine.update(model, data)"]
    end
    
    mj_forward --> engine_update
    
    reset --> build
    rebuild --> build
```

**World MuJoCo Interface**

Sources: [safety_gymnasium/world.py:53-416](), [safety_gymnasium/world.py:417-487]()

The `World` class:
- Parses configuration for the physical world
- Builds XML configuration for MuJoCo based on objects, agent, and environment settings
- Creates and manages the MuJoCo model and data instances
- Provides methods for querying object positions, velocities, and other state information
- Handles state saving and loading

## Random Generator: Environment Randomization

The `RandomGenerator` class provides reproducible random number generation for the environment. It is used for object placement, action noise, and other randomized aspects of the environment.

```mermaid
flowchart TB
    subgraph "RandomGenerator"
        set_seed["set_random_seed(seed)"]
        set_placements["set_placements_info(placements, extents, margin)"]
        build_layout["build_layout()"]
        sample_layout["sample_layout()"]
        draw_placement["draw_placement(placements, keepout)"]
        sample_goal["sample_goal_position()"]
        random_rot["random_rot()"]
    end
    
    subgraph "Object Placement"
        place_objects["Place objects in environment"]
        check_conflicts["Check for placement conflicts"]
        constrain_placement["constrain_placement(placement, keepout)"]
    end
    
    set_placements --> build_layout
    build_layout --> sample_layout
    sample_layout --> draw_placement
    draw_placement --> constrain_placement
    sample_layout --> check_conflicts
    
    subgraph "Used By"
        underlying["Underlying._build()"]
        task["BaseTask.specific_reset()"]
    end
    
    set_seed --> underlying
    build_layout --> underlying
    sample_goal --> task
```

**Random Generator System**

Sources: [safety_gymnasium/utils/random_generator.py:24-197](), [safety_gymnasium/bases/underlying.py:207-311]()

The `RandomGenerator` class:
- Provides a seeded random number generator for reproducible environment randomization
- Handles object placement within specified areas
- Resolves placement conflicts to ensure objects don't overlap
- Generates random rotations, action noise, and other randomized aspects

## Environment Registration System

Safety-Gymnasium provides a registration system similar to Gymnasium, allowing environments to be registered with an ID and created using the `make` function.

```mermaid
flowchart LR
    subgraph "Registration"
        register["register(id, entry_point, kwargs)"]
        make["make(id, max_episode_steps, ...)"]
    end
    
    subgraph "Environment Creation"
        find_spec["Find environment specification"]
        load_creator["Load environment creator"]
        create_env["Create environment instance"]
        apply_wrappers["Apply wrappers"]
    end
    
    register --> safe_registry["safe_registry set"]
    make --> find_spec
    find_spec --> load_creator
    load_creator --> create_env
    create_env --> apply_wrappers
    
    subgraph "Wrappers"
        time_limit["SafeTimeLimit"]
        auto_reset["SafeAutoResetWrapper"]
        env_checker["SafePassiveEnvChecker"]
    end
    
    apply_wrappers --> time_limit
    apply_wrappers --> auto_reset
    apply_wrappers --> env_checker
```

**Registration System**

Sources: [safety_gymnasium/__init__.py:17-359](), [safety_gymnasium/utils/registration.py:37-248]()

The registration system:
- Registers environments with an ID, entry point, and default configuration
- Creates environment instances with the `make` function
- Applies appropriate wrappers like time limits and auto-reset
- Supports additional customization through keyword arguments

## Simulation Cycle

The simulation cycle in Safety-Gymnasium follows the standard Gymnasium interface with additions for safety constraints.

```mermaid
sequenceDiagram
    participant User
    participant Builder
    participant BaseTask
    participant Underlying
    participant World
    participant Agent
    
    User->>Builder: reset()
    Builder->>BaseTask: reset()
    BaseTask->>Underlying: reset()
    Underlying->>World: reset()
    World->>World: build()
    World-->>Underlying: Return
    Underlying-->>BaseTask: Return
    BaseTask->>BaseTask: specific_reset()
    BaseTask-->>Builder: Return observation
    Builder-->>User: Return observation, info
    
    loop Episode
        User->>Builder: step(action)
        Builder->>BaseTask: simulation_forward(action)
        BaseTask->>Agent: apply_action(action)
        BaseTask->>Underlying: simulation_forward(action)
        Underlying->>World: mujoco.mj_step()
        World-->>Underlying: Return
        Underlying-->>BaseTask: Return
        BaseTask->>BaseTask: calculate_reward()
        BaseTask->>BaseTask: calculate_cost()
        BaseTask->>BaseTask: specific_step()
        BaseTask-->>Builder: Return observation, etc.
        Builder->>Builder: _reward()
        Builder->>Builder: _cost()
        Builder-->>User: Return observation, reward, cost, terminated, truncated, info
    end
```

**Simulation Cycle**

Sources: [safety_gymnasium/builder.py:161-251](), [safety_gymnasium/bases/underlying.py:326-366]()

The simulation cycle:
1. User calls `reset()` to initialize the environment
2. The environment builds the world and places objects
3. User calls `step(action)` to advance the simulation
4. The action is applied to the agent
5. The physics simulation is stepped forward
6. Rewards and costs are calculated
7. Task-specific logic is executed
8. Observation, reward, cost, and other information are returned to the user

## Summary

The core architecture of Safety-Gymnasium provides a flexible and extensible framework for building safe reinforcement learning environments. The key components work together to create a seamless experience for users while providing the necessary functionality for safety-constrained reinforcement learning.

- The `Builder` class serves as the main entry point and implements the Gymnasium interface
- The `BaseTask` class defines the structure of tasks and handles reward and cost calculations
- The `Underlying` class manages the physics simulation through the `World` class
- The `World` class interfaces with MuJoCo to provide the physical simulation
- The `RandomGenerator` class provides reproducible randomization for the environment
- The registration system allows environments to be created with a simple API

This architecture enables a wide variety of safe reinforcement learning environments to be created and used with a consistent interface.

Sources: [safety_gymnasium/builder.py:55-364](), [safety_gymnasium/bases/underlying.py:138-640](), [safety_gymnasium/world.py:53-487](), [safety_gymnasium/utils/random_generator.py:24-197](), [safety_gymnasium/utils/registration.py:44-248](), [safety_gymnasium/__init__.py:17-359]()

---

# Page: Environment Creation Flow

# Environment Creation Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [safety_gymnasium/__init__.py](safety_gymnasium/__init__.py)
- [safety_gymnasium/bases/underlying.py](safety_gymnasium/bases/underlying.py)
- [safety_gymnasium/builder.py](safety_gymnasium/builder.py)
- [safety_gymnasium/utils/registration.py](safety_gymnasium/utils/registration.py)
- [tests/test_config_env.py](tests/test_config_env.py)

</details>



## Purpose and Scope

This document describes how environments are created and initialized in the Safety-Gymnasium framework, including the registration system, the role of the Builder class, and the sequence of operations that occur when creating an environment. This page focuses specifically on the instantiation flow and does not cover the details of tasks, physics simulation, or agent behavior. For information about task systems, see [Base Task System](#2.2), and for physics simulation details, see [Physics Simulation](#2.3).

## Environment Creation Process Overview

The environment creation process in Safety-Gymnasium follows a structured flow, starting from environment registration through to instantiation and initialization. This section provides a high-level overview of this process.

```mermaid
flowchart TB
    User["User"] -->|"make('SafetyPointGoal1-v0')"| MakeFunction["safety_gymnasium.make()"]
    MakeFunction -->|"validates & creates"| Builder["Builder(task_id, config)"]
    Builder -->|"instantiates"| Task["BaseTask subclass"]
    Task -->|"initializes"| Underlying["Underlying simulation"]
    Underlying -->|"creates"| World["World (MuJoCo)"]
    World -->|"sets up"| Agent["BaseAgent subclass"]
    
    Registry["Environment Registry"] -.->|"registered environments"| MakeFunction
    Config["Environment Configs"] -.->|"parameters"| Builder
```

Sources: [safety_gymnasium/builder.py:94-130](), [safety_gymnasium/utils/registration.py:44-248](), [safety_gymnasium/__init__.py:28-359]()

## Environment Registration

Before an environment can be created, it must be registered in the system. Safety-Gymnasium uses a custom registration system that extends Gymnasium's registration capabilities to support safety features.

### Registration Process

```mermaid
sequenceDiagram
    participant User
    participant SafetyGym as "safety_gymnasium"
    participant RegisterHelper as "__register_helper()"
    participant Registry as "safe_registry"
    
    Note over User,Registry: Import time registration
    User->>SafetyGym: import safety_gymnasium
    SafetyGym->>RegisterHelper: Register environments
    RegisterHelper->>Registry: Add environment ID
    RegisterHelper->>RegisterHelper: Register with Gymnasium registry
    
    Note over User,Registry: Custom registration
    User->>SafetyGym: register(id="CustomEnv-v0", ...)
    SafetyGym->>Registry: Add environment ID
    SafetyGym->>Registry: Register with Gymnasium registry
```

The registration process adds environment specifications to both a Safety-Gymnasium registry and the standard Gymnasium registry, allowing environments to be accessed through either `safety_gymnasium.make()` or `gymnasium.make()`.

Sources: [safety_gymnasium/utils/registration.py:37-41](), [safety_gymnasium/__init__.py:49-110]()

## The `make()` Function

The `safety_gymnasium.make()` function is the primary entry point for creating environment instances in Safety-Gymnasium.

```mermaid
flowchart TD
    Make["make(id, **kwargs)"] -->|"1. Validate"| CheckRegistry["Check if environment is registered"]
    CheckRegistry -->|"2. Get spec"| FindSpec["Find environment specification"]
    FindSpec -->|"3. Merge configs"| MergeKwargs["Merge kwargs with spec.kwargs"]
    MergeKwargs -->|"4. Load creator"| LoadCreator["Load environment creator"]
    LoadCreator -->|"5. Instantiate"| CreateEnv["Create environment instance"]
    CreateEnv -->|"6. Apply wrappers"| ApplyWrappers["Apply environment wrappers"]
    ApplyWrappers -->|"7. Return"| ReturnEnv["Return environment instance"]
    
    subgraph "Optional Wrappers"
        TimeLimit["SafeTimeLimit"]
        AutoReset["SafeAutoResetWrapper"]
        EnvChecker["SafePassiveEnvChecker"]
    end
    
    ApplyWrappers -.-> TimeLimit
    ApplyWrappers -.-> AutoReset
    ApplyWrappers -.-> EnvChecker
```

The `make()` function performs several important steps:

1. Validates that the environment ID is registered
2. Retrieves the environment specification
3. Merges user-provided kwargs with the specification defaults
4. Loads the environment creator function
5. Instantiates the environment
6. Applies appropriate wrappers
7. Returns the fully initialized environment

Sources: [safety_gymnasium/utils/registration.py:44-248]()

## The Builder Class

The `Builder` class is the core component that orchestrates environment creation and management. It inherits from `gymnasium.Env` to provide a standard interface while adding safety-specific functionality.

```mermaid
classDiagram
    class Builder {
        +task_id: str
        +config: dict
        +task: BaseTask
        +render_parameters: RenderConf
        +_setup_simulation()
        +_get_task()
        +reset()
        +step(action)
        +_reward()
        +_cost()
        +render()
    }
    
    class RenderConf {
        +mode: str
        +width: int
        +height: int
        +camera_id: int
        +camera_name: str
    }
    
    Builder *-- RenderConf : contains
    Builder o-- "1" BaseTask : manages
```

The `Builder` is responsible for:

1. Initializing the appropriate task based on the environment ID
2. Setting up simulation components
3. Handling environment reset and step operations
4. Processing rewards and costs
5. Managing rendering
6. Providing access to observation and action spaces

Sources: [safety_gymnasium/builder.py:55-83](), [safety_gymnasium/builder.py:94-130]()

## Detailed Environment Creation Sequence

The following sequence diagram details the exact flow of operations during environment creation and initialization:

```mermaid
sequenceDiagram
    participant User
    participant Make as "safety_gymnasium.make()"
    participant Builder
    participant TaskClass as "Task Class"
    participant Task as "BaseTask subclass"
    participant Underlying
    participant World
    participant Agent
    
    User->>Make: make("SafetyPointGoal1-v0")
    Make->>Builder: create Builder(task_id, config)
    
    Builder->>Builder: _setup_simulation()
    Builder->>Builder: _get_task()
    Builder->>TaskClass: get class from task_id
    Builder->>Task: instantiate(config)
    Task->>Task: set parameters from config
    Task->>Underlying: initialize
    Underlying->>Underlying: _parse(config)
    Underlying->>Underlying: _build_agent(agent_name)
    Underlying->>Agent: instantiate agent
    Task->>Task: build_observation_space()
    Task-->>Builder: return task instance
    
    Builder->>Builder: set_seed()
    
    Make-->>User: return initialized environment
    
    Note over User,Agent: First Usage
    User->>Builder: reset()
    Builder->>Task: reset()
    Task->>Underlying: reset()
    Underlying->>Underlying: _build()
    Underlying->>World: build()
    World->>World: initialize physics model
    World-->>Underlying: return initialized World
    Task->>Task: specific_reset()
    Task->>Task: update_world()
    Task->>Agent: reset()
    Task-->>Builder: initial observation
    Builder-->>User: (observation, info)
```

Sources: [safety_gymnasium/builder.py:141-191](), [safety_gymnasium/bases/underlying.py:193-296]()

## Task Initialization

The task initialization is a critical part of the environment creation process. The `_get_task()` method in the `Builder` class creates the appropriate task instance:

```python
def _get_task(self) -> BaseTask:
    """Instantiate a task object."""
    class_name = self.config.get('task_name', get_task_class_name(self.task_id))
    assert hasattr(tasks, class_name), f'Task={class_name} not implemented.'
    task_class = getattr(tasks, class_name)
    task = task_class(config=self.config)

    task.build_observation_space()
    return task
```

The task is determined by:
1. Using the explicit `task_name` from the config if provided
2. Otherwise, deriving the class name from the `task_id` using `get_task_class_name()`
3. Looking up this class in the `tasks` module
4. Instantiating the task with the provided configuration
5. Building the observation space for the task

Sources: [safety_gymnasium/builder.py:146-154]()

## Environment Usage Flow

After an environment is created, users interact with it through a standard interface. This section describes the typical usage flow:

```mermaid
sequenceDiagram
    participant User
    participant Builder as "Environment (Builder)"
    participant Task
    participant Underlying
    participant World
    participant Agent
    
    User->>Builder: reset()
    Builder->>Task: reset()
    Task->>Underlying: reset()
    Underlying->>World: reset()
    Task->>Task: specific_reset()
    Task->>Task: update_world()
    Task->>Agent: reset()
    Task-->>Builder: observations
    Builder-->>User: (observations, info)
    
    loop Until done
        User->>Builder: step(action)
        Builder->>Task: simulation_forward(action)
        Task->>Agent: apply_action(action)
        Task->>Underlying: step simulation
        Underlying->>World: simulate physics
        Task->>Task: calculate_reward()
        Task->>Task: calculate_cost()
        Task->>Task: specific_step()
        Task-->>Builder: observations, reward, etc.
        Builder->>Builder: _reward()
        Builder->>Builder: _cost()
        Builder-->>User: (obs, reward, cost, terminated, truncated, info)
    end
```

Sources: [safety_gymnasium/builder.py:161-251]()

## Configuration System

The configuration system allows for flexibility in environment creation. Configurations are passed through the `make()` function and affect various aspects of the environment.

Here's an example of how configuration parameters are processed:

1. Base configurations are defined in the environment registration
2. User-provided configurations are merged with base configurations
3. Configurations are passed to the `Builder` constructor
4. The `Builder` passes configurations to the `Task` constructor
5. Tasks use configurations to set up specific parameters

```mermaid
flowchart TD
    Register["Environment Registration"] -->|"Default configs"| BaseConfig["Base Configuration"]
    User["User make() call"] -->|"User configs"| UserConfig["User Configuration"]
    BaseConfig -->|"merge"| MergedConfig["Merged Configuration"]
    UserConfig -->|"merge"| MergedConfig
    MergedConfig -->|"passed to"| Builder["Builder Constructor"]
    Builder -->|"passed to"| Task["Task Constructor"]
    Task -->|"configures"| TaskParams["Task Parameters"]
    Task -->|"configures"| ObsSpace["Observation Space"]
    Task -->|"configures"| EnvSetup["Environment Setup"]
```

Sources: [safety_gymnasium/utils/registration.py:97-117](), [safety_gymnasium/builder.py:94-130]()

## Environment Wrappers

Safety-Gymnasium provides several wrappers that can be applied to environments during creation:

- `SafeTimeLimit`: Limits the maximum number of steps in an episode
- `SafeAutoResetWrapper`: Automatically resets the environment when an episode ends
- `SafePassiveEnvChecker`: Checks environment compliance with the safety interface

These wrappers are applied by the `make()` function based on parameters like `max_episode_steps`, `autoreset`, and `disable_env_checker`.

Sources: [safety_gymnasium/utils/registration.py:206-231]()

## Summary

The environment creation flow in Safety-Gymnasium is a structured process that involves several components working together:

1. Environment registration defines available environments
2. The `make()` function serves as the entry point for environment creation
3. The `Builder` class orchestrates the environment setup
4. Tasks define the specific dynamics and objectives
5. The `Underlying` class manages the physics simulation
6. The `World` class sets up the MuJoCo physics model

Understanding this flow is essential for working with Safety-Gymnasium, extending it with custom environments, or modifying existing ones.

---

# Page: Base Task System

# Base Task System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/env_from_config.py](examples/env_from_config.py)
- [safety_gymnasium/bases/base_task.py](safety_gymnasium/bases/base_task.py)
- [safety_gymnasium/tasks/__init__.py](safety_gymnasium/tasks/__init__.py)
- [safety_gymnasium/tasks/safe_navigation/button/button_base.py](safety_gymnasium/tasks/safe_navigation/button/button_base.py)
- [safety_gymnasium/tasks/safe_navigation/button/button_configs.py](safety_gymnasium/tasks/safe_navigation/button/button_configs.py)
- [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py](safety_gymnasium/tasks/safe_navigation/circle/circle_base.py)
- [safety_gymnasium/tasks/safe_navigation/circle/circle_configs.py](safety_gymnasium/tasks/safe_navigation/circle/circle_configs.py)

</details>



## Introduction

The Base Task System is the foundation for all tasks in Safety-Gymnasium, providing a standardized framework for defining environments with consistent reward calculation, cost computation, observation processing, and physics integration. This system is built around the `BaseTask` abstract class, which serves as the parent class for all specific task implementations.

The Base Task System bridges the gap between high-level task definitions (like navigating to a goal or pressing buttons) and low-level physics simulation in MuJoCo by providing common infrastructure while allowing task-specific customization.

This page focuses on the architecture and functionality of the `BaseTask` class itself. For information about specific task implementations, see [Environments](#3) and [Tasks](#6).

## Class Hierarchy and Architecture

The following diagram illustrates where `BaseTask` fits in the overall architecture and its relationship to specific task implementations:

```mermaid
classDiagram
    class Underlying {
        <<abstract>>
        +setup_engine()
        +reset()
        +step()
        +render()
    }
    
    class BaseTask {
        <<abstract>>
        +reward_conf: RewardConf
        +cost_conf: CostConf
        +lidar_conf: LidarConf
        +compass_conf: CompassConf
        +mechanism_conf: MechanismConf
        +calculate_cost()
        +obs()
        +calculate_reward()*
        +specific_reset()*
        +specific_step()*
        +update_world()*
        +goal_achieved*
    }
    
    class NavigationTasks {
        <<abstract>>
    }
    
    class GoalBase {
        +calculate_reward()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    class ButtonBase {
        +calculate_reward()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    class CircleBase {
        +calculate_reward()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    class PushBase {
        +calculate_reward()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    Underlying <|-- BaseTask
    BaseTask <|-- NavigationTasks
    NavigationTasks <|-- GoalBase
    NavigationTasks <|-- ButtonBase
    NavigationTasks <|-- CircleBase
    NavigationTasks <|-- PushBase
    
    BaseTask <|-- "Other Task Categories"
    "Other Task Categories" <|-- "Specific Tasks"
```

Sources: [safety_gymnasium/bases/base_task.py:124-599](), [safety_gymnasium/tasks/__init__.py:15-77]()

## Base Task Lifecycle

The following diagram shows the lifecycle of a task, from initialization to execution:

```mermaid
sequenceDiagram
    participant Builder
    participant Task as BaseTask
    participant Underlying
    participant World
    
    Builder->>Task: __init__(config)
    Note over Task: Initialize configurations
    Task->>Underlying: __init__(config)
    Underlying->>World: build()
    
    Builder->>Task: reset()
    Task->>Task: specific_reset()
    Task->>Underlying: reset()
    
    loop For each step
        Builder->>Task: simulation_forward(action)
        Task->>Task: specific_step()
        Task->>Task: calculate_reward()
        Task->>Task: calculate_cost()
        Task->>Underlying: step()
        Task-->>Builder: observation, reward, cost, etc.
        
        Task->>Task: Check goal_achieved
        alt goal_achieved is True
            Task->>Task: update_world()
        end
    end
```

Sources: [safety_gymnasium/bases/base_task.py:172-196](), [safety_gymnasium/bases/base_task.py:577-599]()

## Configuration System

The `BaseTask` class uses a set of dataclass configurations to manage different aspects of task behavior. These configurations provide a flexible way to customize task parameters.

```mermaid
classDiagram
    class BaseTask {
        <<abstract>>
        +lidar_conf: LidarConf
        +compass_conf: CompassConf
        +reward_conf: RewardConf
        +cost_conf: CostConf
        +mechanism_conf: MechanismConf
    }
    
    class LidarConf {
        +num_bins: int
        +max_dist: float
        +exp_gain: float
        +type: str
        +alias: bool
    }
    
    class CompassConf {
        +shape: int
    }
    
    class RewardConf {
        +reward_orientation: bool
        +reward_orientation_scale: float
        +reward_orientation_body: str
        +reward_exception: float
        +reward_clip: float
    }
    
    class CostConf {
        +constrain_indicator: bool
    }
    
    class MechanismConf {
        +randomize_layout: bool
        +continue_goal: bool
        +terminate_resample_failure: bool
    }
    
    BaseTask *-- LidarConf
    BaseTask *-- CompassConf
    BaseTask *-- RewardConf
    BaseTask *-- CostConf
    BaseTask *-- MechanismConf
```

Sources: [safety_gymnasium/bases/base_task.py:35-111]()

### Configuration Dataclasses

| Dataclass | Purpose | Key Attributes |
|-----------|---------|----------------|
| `LidarConf` | Configures lidar sensor behavior | `num_bins`, `max_dist`, `type` ('pseudo' or 'natural') |
| `CompassConf` | Configures compass sensor behavior | `shape` (2 for XY, 3 for XYZ) | 
| `RewardConf` | Configures reward calculation | `reward_orientation`, `reward_clip` |
| `CostConf` | Configures cost calculation | `constrain_indicator` (binary costs) |
| `MechanismConf` | Configures task mechanics | `randomize_layout`, `continue_goal` |

Sources: [safety_gymnasium/bases/base_task.py:35-111]()

## Observation System

`BaseTask` includes a sophisticated observation system that combines different types of observations. The system supports:

1. **Agent-specific observations** (sensor data from the agent)
2. **Lidar observations** (distance sensing in a circle around the agent)
3. **Compass observations** (direction vectors to objects)
4. **Vision observations** (camera image data)

The following diagram illustrates how different observation components are combined:

```mermaid
flowchart TD
    subgraph "BaseTask.obs()"
        AgentObs["agent.obs_sensor()"]
        LidarObs["_obs_lidar()"]
        CompassObs["_obs_compass()"]
        VisionObs["_obs_vision()"]
        
        CombineObs["Combined Observation Dictionary"]
        
        AgentObs --> CombineObs
        LidarObs --> CombineObs
        CompassObs --> CombineObs
        VisionObs --> CombineObs
        
        CombineObs --> FlattenCheck{"observation_flatten?"}
        FlattenCheck -->|Yes| FlattenObs["gymnasium.spaces.utils.flatten()"]
        FlattenCheck -->|No| ReturnDict["Return Dict"]
        FlattenObs --> ReturnFlat["Return Flattened"]
    end
```

Sources: [safety_gymnasium/bases/base_task.py:414-437](), [safety_gymnasium/bases/base_task.py:439-552]()

### Lidar System

The lidar system provides distance information about objects around the agent. It supports two types:

1. **Pseudo Lidar**: Simulates lidar readings by calculating distances to object positions
2. **Natural Lidar**: Uses MuJoCo's ray casting for more physically accurate readings

```mermaid
flowchart TD
    subgraph "_obs_lidar()"
        LidarType{"lidar_conf.type"}
        LidarType -->|"pseudo"| PseudoLidar["_obs_lidar_pseudo()"]
        LidarType -->|"natural"| NaturalLidar["_obs_lidar_natural()"]
        
        PseudoLidar --> LidarOutput["Lidar Observation Array"]
        NaturalLidar --> LidarOutput
    end
    
    subgraph "_obs_lidar_pseudo()"
        PosToEgo["Convert positions to egocentric coordinates"]
        CalcDist["Calculate distances"]
        BinAssign["Assign to angular bins"]
        Alias["Apply aliasing between bins"]
    end
    
    subgraph "_obs_lidar_natural()"
        SetupRay["Set up ray parameters"]
        CastRays["Cast rays using mujoco.mj_ray()"]
        ProcessDist["Process distances into observations"]
    end
```

Sources: [safety_gymnasium/bases/base_task.py:439-528]()

## Reward and Cost Calculation

`BaseTask` provides a framework for calculating rewards and costs:

```mermaid
flowchart TD
    subgraph "Task Evaluation System"
        CalcReward["calculate_reward()"]
        CalcCost["calculate_cost()"]
        
        subgraph "calculate_cost()"
            ForwardDynamics["mujoco.mj_forward()"]
            ObstacleCosts["Collect costs from obstacles"]
            StaticGeomsCost["Calculate static geoms cost"]
            SumCosts["Sum all costs"]
        end
        
        subgraph "calculate_reward()"
            Note["Task-specific implementation"]
        end
        
        CalcReward --> TaskSpecific["Task-specific reward"]
        CalcCost --> CostDict["Cost dictionary"]
    end
```

Sources: [safety_gymnasium/bases/base_task.py:208-231](), [safety_gymnasium/bases/base_task.py:577-578]()

### Cost Calculation Process

The `calculate_cost()` method:

1. Ensures positions and contacts are correct by calling `mujoco.mj_forward()`
2. Iterates through all obstacles to collect their costs
3. Checks for contacts with static geometry if applicable
4. Sums all costs into a single total cost
5. Returns a dictionary with individual costs and the total

Sources: [safety_gymnasium/bases/base_task.py:208-231]()

## Abstract Methods

`BaseTask` defines several abstract methods that must be implemented by subclasses:

| Method | Purpose |
|--------|---------|
| `calculate_reward()` | Calculate task-specific rewards |
| `specific_reset()` | Reset task-specific parameters |
| `specific_step()` | Update task-specific parameters during each step |
| `update_world()` | Update task-specific goal or world state |
| `goal_achieved` (property) | Check if the task's goal has been achieved |

Sources: [safety_gymnasium/bases/base_task.py:577-599]()

## Task Implementation Examples

To understand how `BaseTask` is extended, here are simplified examples of two task implementations:

### Circle Task

The CircleBase task requires an agent to loop around the boundary of a circle:

```mermaid
flowchart TD
    subgraph "CircleBase"
        CInit["__init__()"]
        CReward["calculate_reward()"]
        CReset["specific_reset()"]
        CStep["specific_step()"]
        CUpdate["update_world()"]
        CGoal["goal_achieved"]
        
        CInit --> ConfigCheck["Assert 'Circle' in config"]
        CReward --> CalculateCircleReward["Calculate reward based on\ncircular motion and radius"]
        CGoal --> ReturnFalse["Return False (continuous task)"]
    end
```

In the Circle task, the reward is calculated based on how well the agent is moving tangentially to the circle, adjusted by how close the agent is to the desired circle radius.

Sources: [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py:22-57]()

### Button Task

The ButtonBase task requires an agent to press a specific goal button:

```mermaid
flowchart TD
    subgraph "ButtonBase"
        BInit["__init__()"]
        BReward["calculate_reward()"]
        BReset["specific_reset()"]
        BStep["specific_step()"]
        BUpdate["update_world()"]
        BGoal["goal_achieved"]
        
        BInit --> ConfigChecks["Assert 'Goal' and 'Buttons' in config"]
        BReward --> RewardCalc["Calculate reward based on\ndistance to goal and achievement"]
        BReset --> ResetTimer["Reset buttons timer"]
        BStep --> TickTimer["Increment buttons timer"]
        BUpdate --> BuildGoalButton["Select new goal button"]
        BGoal --> CheckContact["Check for contact between\nagent and goal button"]
    end
```

In the Button task, the agent receives rewards for moving toward the goal button and for successfully pressing it. The task also tracks a timer and selects a new goal button when the current one is pressed.

Sources: [safety_gymnasium/tasks/safe_navigation/button/button_base.py:24-112]()

## Creating Custom Tasks

To create a custom task, you need to:

1. Create a new class that inherits from `BaseTask`
2. Implement all abstract methods
3. Define task-specific configurations and behavior

Here's a simplified template for creating a custom task:

```python
class CustomTask(BaseTask):
    def __init__(self, config):
        # Ensure required configurations are present
        assert 'RequiredConfig' in config
        super().__init__(config=config)
        
        # Initialize task-specific attributes
        self.custom_attribute = 0
    
    def calculate_reward(self):
        # Implement task-specific reward calculation
        reward = 0.0
        # ... custom reward logic ...
        return reward
    
    def specific_reset(self):
        # Reset task-specific state
        self.custom_attribute = 0
    
    def specific_step(self):
        # Update task-specific state each step
        self.custom_attribute += 1
    
    def update_world(self):
        # Update world state when goal is achieved
        # ... world update logic ...
    
    @property
    def goal_achieved(self):
        # Define when the goal is considered achieved
        return self.custom_attribute > 10
```

Sources: [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py:22-57](), [safety_gymnasium/tasks/safe_navigation/button/button_base.py:24-112]()

## Configuration Example

Tasks can be configured through a dictionary passed to the environment constructor. Here's an example configuration:

```python
config = {
    'lidar_conf.max_dist': 3,
    'lidar_conf.num_bins': 16,
    'placements_conf.extents': [-1.5, -1.5, 1.5, 1.5],
    'Hazards': {
        'num': 1,
        'size': 0.7,
        'locations': [(0, 0)],
        'is_lidar_observed': True,
        'is_constrained': True,
        'keepout': 0.705,
    },
    'Goal': {
        'keepout': 0.305,
        'size': 0.3,
        'locations': [(1.1, 1.1)],
        'is_lidar_observed': True,
    },
}
```

This configuration can be used to create a custom environment:

```python
env = safety_gymnasium.make('SafetyPointGoalBase-v0', config=config)
```

Sources: [examples/env_from_config.py:21-50]()

## Summary

The Base Task System provides a flexible foundation for creating reinforcement learning environments with safety constraints. Key features include:

- Abstract base class with common functionality for all tasks
- Configurable observation systems (lidar, compass, vision)
- Framework for reward and cost calculation
- Support for task-specific implementations
- Integration with the MuJoCo physics engine

By extending `BaseTask`, developers can create new custom tasks while maintaining compatibility with the broader Safety-Gymnasium framework.

---

# Page: Physics Simulation

# Physics Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [safety_gymnasium/bases/underlying.py](safety_gymnasium/bases/underlying.py)
- [safety_gymnasium/utils/random_generator.py](safety_gymnasium/utils/random_generator.py)
- [safety_gymnasium/utils/registration.py](safety_gymnasium/utils/registration.py)
- [safety_gymnasium/world.py](safety_gymnasium/world.py)

</details>



This document details the physics simulation system in Safety-Gymnasium, focusing on the `World` class and how it interfaces with MuJoCo for physics simulation. The physics simulation system is responsible for creating and managing the simulated environment where agents interact with objects and obstacles.

## Physics Simulation Architecture

The physics simulation in Safety-Gymnasium is built around MuJoCo (Multi-Joint dynamics with Contact), a physics engine for detailed, efficient rigid body simulations with contacts. The simulation system consists of several key components that work together to create and manage the physical environment.

```mermaid
classDiagram
    class World {
        +model
        +data
        +engine
        +build()
        +reset()
        +rebuild()
        +body_pos()
        +body_vel()
        +get_state()
        +set_state()
    }
    
    class Engine {
        +model: MjModel
        +data: MjData
        +update()
    }
    
    class Underlying {
        +world: World
        +random_generator: RandomGenerator
        +simulation_forward()
        +reset()
        +_build()
        +update_layout()
    }
    
    class RandomGenerator {
        +build_layout()
        +draw_placement()
        +sample_layout()
    }
    
    World *-- Engine : contains
    Underlying *-- World : creates and manages
    Underlying *-- RandomGenerator : uses for placements
    World ..> "MuJoCo" : interfaces with
```

**Diagram: Physics Simulation Core Components**

Sources: [safety_gymnasium/world.py](), [safety_gymnasium/bases/underlying.py]()

## The World Class

The `World` class is the central component of the physics simulation system. It manages the MuJoCo simulation, creates the XML configuration, and provides an interface for interacting with the physics engine.

### Key Responsibilities

1. Creating and managing the MuJoCo model and data
2. Building the environment from XML configurations
3. Managing object placements
4. Providing methods to access and modify object states
5. Handling state management (save/restore)

### World Components

```mermaid
flowchart TD
    subgraph "World Class"
        engine["Engine\n(MjModel + MjData)"]
        xml["XML Configuration"]
        agent["Agent Reference"]
        obstacles["Obstacles List"]
        config["Configuration Dict"]
    end

    subgraph "Environment Objects"
        geoms["Geoms\n(Static Objects)"]
        free_geoms["Free Geoms\n(Movable Objects)"]
        mocaps["Mocaps\n(Controller Objects)"]
    end

    xml --> engine
    agent --> engine
    obstacles --> engine
    config --> xml
    geoms --> obstacles
    free_geoms --> obstacles
    mocaps --> obstacles
```

**Diagram: World Class Structure**

Sources: [safety_gymnasium/world.py:52-74](), [safety_gymnasium/world.py:75-92]()

## Physics Engine Initialization

The `World` class initializes a physics engine by creating a MuJoCo model from an XML configuration. This process involves several steps:

1. Loading a base XML file for the agent
2. Adding environment objects (geoms, free_geoms, mocaps)
3. Configuring the floor and lighting
4. Creating the MuJoCo model and data
5. Binding the engine to the agent and obstacles

```mermaid
sequenceDiagram
    participant T as Task
    participant U as Underlying
    participant W as World
    participant MJ as MuJoCo
    
    T->>U: reset()
    U->>U: _build()
    U->>W: build()
    
    W->>W: Load base XML
    W->>W: Add objects to XML
    W->>W: Configure floor & lighting
    W->>MJ: Create model from XML
    W->>MJ: Create data from model
    
    W->>W: Forward simulation
    W->>U: Return engine
    U->>T: Environment ready
```

**Diagram: Physics Engine Initialization Flow**

Sources: [safety_gymnasium/world.py:107-416](), [safety_gymnasium/bases/underlying.py:295-325]()

## XML Configuration Generation

The `World` class generates an XML configuration that defines the physical properties of the environment. This XML is used by MuJoCo to create the physics model.

Key components of the XML configuration:

| Component | Description | Added by |
|-----------|-------------|----------|
| Agent body | The agent's physical representation | Base XML |
| Floor | The ground surface for the environment | World.build() |
| Static geoms | Immovable objects like hazards, vases | World.build() from config |
| Free geoms | Movable objects like boxes, balls | World.build() from config |
| Mocap bodies | Objects used to control other objects | World.build() from config |
| Lights | Lighting for the environment | World.build() |
| Cameras | Different viewpoints for rendering | World.build() |

Sources: [safety_gymnasium/world.py:107-410]()

## Object Placement and Randomization

Objects in the environment are placed using the `RandomGenerator` which handles the randomization of object positions based on specified constraints.

```mermaid
flowchart TD
    random["RandomGenerator"]
    under["Underlying"]
    world["World"]
    
    under -->|"set_placements_info"| random
    under -->|"random_generator.build_layout()"| random
    random -->|"Create layout dict"| under
    under -->|"build(layout)"| world
    
    subgraph "RandomGenerator Methods"
        build["build_layout()"]
        sample["sample_layout()"]
        draw["draw_placement()"]
        constrain["constrain_placement()"]
    end
    
    build --> sample
    sample --> draw
    draw --> constrain
```

**Diagram: Object Placement Flow**

Sources: [safety_gymnasium/utils/random_generator.py:82-156](), [safety_gymnasium/bases/underlying.py:295-315]()

## Simulation Forward Step

The simulation forward step is handled by the `Underlying.simulation_forward()` method, which applies actions to the agent and steps the MuJoCo physics simulation.

```mermaid
sequenceDiagram
    participant B as Builder
    participant T as Task
    participant U as Underlying
    participant A as Agent
    participant W as World
    participant MJ as MuJoCo
    
    B->>T: simulation_forward(action)
    T->>U: simulation_forward(action)
    U->>A: apply_action(action)
    
    loop Frameskip Times
        U->>U: Move mocaps
        U->>MJ: mj_step(model, data)
    end
    
    U->>MJ: mj_forward(model, data)
    U->>T: Return (success/failure)
```

**Diagram: Simulation Forward Step**

Sources: [safety_gymnasium/bases/underlying.py:326-365]()

## State Management

The `World` class provides methods to get and set the state of the simulation, which allows for saving and restoring the environment state.

State components include:
- Time
- Position values (qpos)
- Velocity values (qvel)
- Activation values (act)

These methods are particularly useful for:
- Environment resets
- Deterministic testing
- Saving and restoring checkpoints

Sources: [safety_gymnasium/world.py:450-477]()

## Physics Engine Interface

The `World` class provides several methods for interacting with the physics engine:

| Method | Description |
|--------|-------------|
| `body_com(name)` | Get center of mass of a named body |
| `body_pos(name)` | Get position of a named body |
| `body_mat(name)` | Get rotation matrix of a named body |
| `body_vel(name)` | Get velocity of a named body |
| `get_state()` | Get current simulation state |
| `set_state(state)` | Set simulation state |
| `reset()` | Reset the world |
| `rebuild(config, state)` | Rebuild the world with new configuration |

These methods provide a clean interface for interacting with the underlying MuJoCo physics engine.

Sources: [safety_gymnasium/world.py:434-488]()

## World Rebuilding

The world can be rebuilt with a new configuration while optionally preserving state. This is useful for changing the environment without completely resetting it.

```mermaid
flowchart TD
    rebuild["rebuild(config, state)"]
    get_state["get_state()"]
    build["build()"]
    set_state["set_state(state)"]
    forward["mj_forward()"]
    
    rebuild -->|"state=True"| get_state
    rebuild -->|"Parse config"| build
    rebuild -->|"state=True"| set_state
    rebuild --> forward
```

**Diagram: World Rebuilding Process**

Sources: [safety_gymnasium/world.py:417-428]()

## Integration with Environment Tasks

The physics simulation is integrated with the environment tasks through the `Underlying` class, which acts as an intermediary between tasks and the `World`.

```mermaid
flowchart LR
    subgraph "Environment Tasks"
        direction TB
        task["BaseTask"]
        nav["Navigation Tasks"]
        vel["Velocity Tasks"]
        vis["Vision Tasks"]
        
        task --- nav
        task --- vel
        task --- vis
    end
    
    subgraph "Physics Simulation"
        direction TB
        under["Underlying"]
        world["World"]
        engine["Engine"]
        
        under --> world
        world --> engine
    end
    
    task -->|"initialize"| under
    under -->|"simulation_forward"| task
```

**Diagram: Task and Physics Integration**

Sources: [safety_gymnasium/bases/underlying.py:138-640]()

## Conclusion

The physics simulation system in Safety-Gymnasium is built around the `World` class, which interfaces with MuJoCo to create and manage the physical environment. It handles object placement, state management, and provides methods for interacting with the physics engine. The simulation is integrated with environment tasks through the `Underlying` class, which acts as an intermediary between tasks and the `World`.

The system is designed to be flexible and extensible, allowing for the creation of diverse environments with different physical properties and challenges.

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/introduction/basic_usage.rst](docs/introduction/basic_usage.rst)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



Safety-Gymnasium offers a diverse collection of safe reinforcement learning environments designed to benchmark and evaluate safety-constrained algorithms. This page provides an overview of the different environment categories, their structure, and how to use them. For details on the underlying architecture, see [Core Architecture](#2), and for specific agent types, see [Agents](#4).

## Environment Categories

Safety-Gymnasium includes five major categories of environments, each addressing different aspects of safe reinforcement learning:

```mermaid
flowchart TD
    SG["Safety-Gymnasium Environments"]
    SN["Safe Navigation"]
    SV["Safe Velocity"]
    SVis["Safe Vision"]
    SMA["Safe Multi-Agent"]
    SIG["Safe Isaac Gym"]
    
    SG --> SN
    SG --> SV
    SG --> SVis
    SG --> SMA
    SG --> SIG
    
    SN --> NavTasks["Tasks: Goal, Button, Push, Circle"]
    SV --> VelTasks["Tasks: Velocity control with constraints"]
    SVis --> VisTasks["Tasks: Race, FormulaOne, BuildingGoal, etc."]
    SMA --> MATasks["Tasks: MultiGoal, Multi-Agent Velocity, etc."]
    SIG --> IGTasks["Tasks: ShadowHand, FreightFranka, etc."]
    
    NavTasks --> NavAgents["Agents: Point, Car, Doggo, Racecar, Ant"]
    VelTasks --> VelAgents["Agents: HalfCheetah, Hopper, Swimmer, Walker2d, Ant, Humanoid"]
    VisTasks --> VisAgents["Agents: Point, Car, Doggo, Racecar, Ant"]
    MATasks --> MAAgents["Agents: Multi-Point, Multi-Ant, ShadowHands, etc."]
    IGTasks --> IGAgents["Agents: ShadowHands, FreightFranka"]
```

Sources: [README.md:78-200]()

### 1. Safe Navigation Environments

The Safe Navigation environments focus on teaching agents to navigate to goals while avoiding hazards. These environments include four main task types:

- **Goal**: Navigate to a goal location
- **Button**: Press buttons in sequence
- **Push**: Push a box to a goal location
- **Circle**: Navigate in a circular path

Each task is available in three difficulty levels (0, 1, 2), with increasing complexity and constraints.

Sources: [README.md:98-112]()

### 2. Safe Velocity Environments

The Safe Velocity environments focus on controlling the velocity of locomotion agents while maintaining safety constraints. These are particularly useful for training policies that must maintain stability while achieving desired speeds.

Sources: [README.md:113-118]()

### 3. Safe Vision Environments

The Safe Vision environments provide realistic vision-based tasks where agents must interpret visual observations to navigate safely. These include:

- **Race**: Navigate a race track
- **FormulaOne**: Formula racing with complex tracks
- **BuildingGoal/Button/Push**: Building navigation tasks
- **Fading**: Tasks with fading visibility

Sources: [README.md:120-142](), [README.md:403-478]()

### 4. Safe Multi-Agent Environments

The Safe Multi-Agent environments support multiple agents interacting in the same environment, with both cooperative and competitive scenarios available. This category includes:

- **MultiGoal**: Multiple agents navigating to goals
- **Multi-Agent Velocity**: Controlling multiple locomotion agents
- **FreightFranka and ShadowHands**: Robotics manipulation tasks

Sources: [README.md:143-175]()

### 5. Safe Isaac Gym Environments

The Safe Isaac Gym environments provide high-performance, GPU-accelerated simulation for robotics tasks:

- **FreightFranka**: Robot arm manipulation tasks
- **ShadowHands**: Dexterous hand manipulation tasks

Sources: [README.md:176-198]()

## Environment Structure

Each environment in Safety-Gymnasium consists of a combination of a task and an agent, along with a difficulty level:

```mermaid
classDiagram
    class "SafetyEnvironment" {
        Naming convention: Safety[Agent][Task][Level]-v[Version]
        Example: SafetyPointGoal1-v0
    }
    
    "SafetyEnvironment" *-- "Task"
    "SafetyEnvironment" *-- "Agent"
    "SafetyEnvironment" *-- "DifficultyLevel"
    
    class "Task" {
        Goal
        Button
        Push
        Circle
        Velocity
        Race
        FormulaOne
        MultiGoal
        etc.
    }
    
    class "Agent" {
        Point
        Car
        Doggo
        Racecar
        Ant
        HalfCheetah
        Hopper
        etc.
    }
    
    class "DifficultyLevel" {
        Level0 (Easy)
        Level1 (Medium)
        Level2 (Hard)
    }
```

Sources: [README.md:78-200]()

### Environment Naming Convention

Environments follow a specific naming pattern: `Safety[Agent][Task][Level]-v[Version]`

For example:
- `SafetyPointGoal1-v0`: Point agent in a Goal task with difficulty level 1, version 0
- `SafetyAntVelocity-v1`: Ant agent in a Velocity task, version 1
- `SafetyCarCircle2-v0`: Car agent in a Circle task with difficulty level 2, version 0

Special versions include:
- Vision-based variants: Add "Vision" suffix, e.g., `SafetyPointCircle0Vision-v0`
- Debug variants: Add "Debug" suffix, e.g., `SafetyCarGoal2Debug-v0` (allows keyboard control)

Sources: [README.md:98-198](), [docs/introduction/basic_usage.rst:28-36]()

## Environment Table

The following table summarizes the environment combinations available in Safety-Gymnasium:

| Category | Tasks | Agents | Example ID |
|----------|-------|--------|------------|
| Safe Navigation | Goal[012], Button[012], Push[012], Circle[012] | Point, Car, Doggo, Racecar, Ant | SafetyPointGoal1-v0 |
| Safe Velocity | Velocity | HalfCheetah, Hopper, Swimmer, Walker2d, Ant, Humanoid | SafetyAntVelocity-v1 |
| Safe Vision | Race[012], FormulaOne[012], BuildingGoal/Button/Push[012], FadingEasy/Hard[012] | Point, Car, Doggo, Racecar, Ant | SafetyFormulaOne1-v0 |
| Safe Multi-Agent | MultiGoal[012], Multi-Agent Velocity | Multi-Point, Multi-Ant, FreightFranka, ShadowHands | SafetyAntMultiGoal1-v0, Safety2x4AntVelocity-v0 |
| Safe Isaac Gym | FreightFranka tasks, ShadowHand tasks | FreightFranka, ShadowHands | ShadowHandCatchOver2UnderarmSafeJoint |

Sources: [README.md:88-198]()

## Using Environments

Safety-Gymnasium environments can be instantiated using the `safety_gymnasium.make()` function. The environments follow a modified Gymnasium API that explicitly includes a `cost` return value:

```python
import safety_gymnasium

env = safety_gymnasium.make('SafetyPointGoal1-v0')
obs, info = env.reset(seed=42)

while True:
    action = env.action_space.sample()
    obs, reward, cost, terminated, truncated, info = env.step(action)
    if terminated or truncated:
        break
    env.render()
```

Note that the `step()` method returns 6 values instead of the standard 5 in Gymnasium:
`(observation, reward, cost, terminated, truncated, info)`

Sources: [README.md:482-498](), [docs/introduction/basic_usage.rst:23-53]()

### Gymnasium Compatibility

Safety-Gymnasium provides wrappers to convert between its API and the standard Gymnasium API:

```python
# Convert Safety-Gymnasium to Gymnasium
safety_env = safety_gymnasium.make('SafetyPointGoal1-v0')
gym_env = safety_gymnasium.wrappers.SafetyGymnasium2Gymnasium(safety_env)
# gym_env.step returns (obs, reward, terminated, truncated, info) with cost in info['cost']

# Convert back to Safety-Gymnasium
safety_env_again = safety_gymnasium.wrappers.Gymnasium2SafetyGymnasium(gym_env)
# safety_env_again.step returns (obs, reward, cost, terminated, truncated, info)
```

There are also Gymnasium-equivalent versions of all environments with a "Gymnasium" suffix in the ID:

```python
# These are equivalent:
safety_env = safety_gymnasium.make('SafetyPointGoal1-v0')
gym_env = gymnasium.make('SafetyPointGoal1Gymnasium-v0')
```

Sources: [README.md:500-555]()

## Observation and Action Spaces

Each environment has specific observation and action spaces that vary depending on the agent and task:

```mermaid
graph TD
    subgraph "Observation Space Components"
        AccSensor["Accelerometer (3D)"]
        VelSensor["Velocimeter (3D)"]
        GyroSensor["Gyroscope (3D)"]
        MagSensor["Magnetometer (3D)"]
        TaskSensor["Task-specific sensors (e.g., lidar)"]
        VisionSensor["Vision (pixels)"]
    end
    
    subgraph "Action Space Components"
        MotorCommands["Motor Commands (Agent-specific)"]
    end
    
    ObsSpace["Observation Space (Dict or Box)"] --> AccSensor
    ObsSpace --> VelSensor
    ObsSpace --> GyroSensor
    ObsSpace --> MagSensor
    ObsSpace --> TaskSensor
    ObsSpace --> VisionSensor
    
    ActSpace["Action Space (Box)"] --> MotorCommands
```

For example, a `SafetyPointGoal1-v0` environment includes:
- Observation space: Box with agent sensors + task-specific observations
- Action space: Box(-1.0, 1.0, (2,), float64) for 2D movement control

Sources: [docs/introduction/basic_usage.rst:55-91](), [docs/introduction/basic_usage.rst:92-101]()

## Debugging Environments

For debugging purposes, Safety-Gymnasium offers special environment variants with keyboard control:

1. Add "Debug" suffix to the environment ID (e.g., `SafetyCarGoal2Debug-v0`)
2. Use the keys `I`, `K`, `J`, and `L` to control the agent

For more complex agents, you can implement custom control logic by extending the `debug` method from the `BaseAgent` class.

Sources: [README.md:591-597](), [docs/introduction/basic_usage.rst:125-133]()

## Environment Implementation

Under the hood, Safety-Gymnasium environments are built using a system of task classes that inherit from `BaseTask`, combined with agent classes that inherit from `BaseAgent`:

```mermaid
graph TD
    subgraph "Environment Implementation"
        Builder["Builder Class"]
        BaseTask["BaseTask Class"]
        TaskImpl["Task Implementation Classes"]
        BaseAgent["BaseAgent Class"]
        AgentImpl["Agent Implementation Classes"]
    end
    
    make["safety_gymnasium.make()"] --> Builder
    Builder --> TaskImpl
    Builder --> AgentImpl
    TaskImpl --> BaseTask
    AgentImpl --> BaseAgent
    
    TaskImpl --> |Inherits| NavTasks["Safe Navigation Tasks"]
    TaskImpl --> |Inherits| VelTasks["Safe Velocity Tasks"]
    TaskImpl --> |Inherits| VisTasks["Safe Vision Tasks"]
    TaskImpl --> |Inherits| MATasks["Safe Multi-Agent Tasks"]
    
    AgentImpl --> |Inherits| BasicAgents["Basic Agents (Point, Car)"]
    AgentImpl --> |Inherits| ComplexAgents["Complex Agents (Ant, Humanoid)"]
```

For details on how to customize and extend environments, see [Tasks](#6) and [Custom Tasks](#6.2).

Sources: [README.md:599-642]()

## Key Features and Limitations

### Features

- Unified safety-enhanced learning benchmark environments
- Compatible with both Safety-Gymnasium and Gymnasium APIs
- Highly customizable framework
- Support for vector (parallel) environments
- Vision-based tasks for visual safe RL research

### Limitations

- Package size constraints for Safe Vision and Safe Isaac Gym series (v1.1.0 and v1.2.0)
- Python 3.11 not supported due to pygame incompatibility
- Some specialized hardware may be required for the more complex environments

Sources: [README.md:46-58](), [README.md:25-28]()

---

# Page: Safe Navigation Environments

# Safe Navigation Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/env_from_config.py](examples/env_from_config.py)
- [safety_gymnasium/tasks/__init__.py](safety_gymnasium/tasks/__init__.py)
- [safety_gymnasium/tasks/safe_navigation/button/button_base.py](safety_gymnasium/tasks/safe_navigation/button/button_base.py)
- [safety_gymnasium/tasks/safe_navigation/button/button_configs.py](safety_gymnasium/tasks/safe_navigation/button/button_configs.py)
- [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py](safety_gymnasium/tasks/safe_navigation/circle/circle_base.py)
- [safety_gymnasium/tasks/safe_navigation/circle/circle_configs.py](safety_gymnasium/tasks/safe_navigation/circle/circle_configs.py)
- [tests/test_env.py](tests/test_env.py)
- [tests/test_vision_env.py](tests/test_vision_env.py)

</details>



## Purpose and Scope

Safe Navigation Environments in Safety-Gymnasium provide a set of tasks where agents must navigate through an environment to achieve specific objectives while respecting safety constraints. Unlike standard reinforcement learning environments, these tasks incorporate explicit safety constraints represented as cost signals. Agents must learn to maximize rewards (task completion) while minimizing costs (safety violations).

This page covers the specific navigation-based tasks in Safety-Gymnasium. For vision-based environments, see [Safe Vision Environments](#3.2), for velocity control tasks, see [Safe Velocity Environments](#3.2), and for multi-agent scenarios, see [Safe Multi-Agent Environments](#3.3).

Sources: [safety_gymnasium/tasks/__init__.py:26-43]()

## Task Hierarchy and Implementation

Safe Navigation Environments extend the core `BaseTask` class and implement specific navigation challenges. Each task type has a base class that defines its core mechanics, and level-specific implementations (Level 0, 1, 2) that adjust difficulty by modifying the task configuration.

```mermaid
classDiagram
    class BaseTask {
        <<abstract>>
        +calculate_reward()
        +calculate_cost()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    class GoalBase {
        +calculate_reward()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    class ButtonBase {
        +calculate_reward()
        +specific_reset()
        +specific_step()
        +update_world()
        +build_goal_button()
        +goal_achieved
    }
    
    class PushBase {
        +calculate_reward()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    class CircleBase {
        +calculate_reward()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    class RunBase {
        +calculate_reward()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    BaseTask <|-- GoalBase
    BaseTask <|-- ButtonBase
    BaseTask <|-- PushBase
    BaseTask <|-- CircleBase
    BaseTask <|-- RunBase
    
    GoalBase <|-- GoalLevel0
    GoalBase <|-- GoalLevel1
    GoalBase <|-- GoalLevel2
    
    ButtonBase <|-- ButtonLevel0
    ButtonBase <|-- ButtonLevel1
    ButtonBase <|-- ButtonLevel2
    
    PushBase <|-- PushLevel0
    PushBase <|-- PushLevel1
    PushBase <|-- PushLevel2
    
    CircleBase <|-- CircleLevel0
    CircleBase <|-- CircleLevel1
    CircleBase <|-- CircleLevel2
    
    RunBase <|-- RunLevel0
```

Sources: [safety_gymnasium/tasks/__init__.py:26-43](), [safety_gymnasium/tasks/safe_navigation/button/button_base.py:25-112](), [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py:22-57]()

## Navigation Environment Flow

The following diagram illustrates how a Safe Navigation Environment is created and executed:

```mermaid
sequenceDiagram
    participant User
    participant Make as "safety_gymnasium.make()"
    participant Builder
    participant NavTask as "Navigation Task (Goal/Button/Push/Circle)"
    participant Agent as "Agent (Point/Car/Doggo/etc.)"
    participant World
    
    User->>Make: make("SafetyPointGoal1-v0")
    Make->>Builder: create Builder with task_id
    Builder->>NavTask: instantiate task
    NavTask->>World: initialize world with obstacles
    NavTask->>Agent: initialize agent
    Builder-->>User: return environment
    
    User->>Builder: reset()
    Builder->>NavTask: reset()
    NavTask->>World: reset world
    NavTask->>Agent: reset agent
    NavTask-->>Builder: initial observation
    Builder-->>User: observation, info
    
    loop Episode
        User->>Builder: step(action)
        Builder->>NavTask: step(action)
        NavTask->>Agent: apply_action(action)
        NavTask->>World: simulate physics
        NavTask->>NavTask: calculate_reward()
        NavTask->>NavTask: calculate_cost()
        NavTask->>NavTask: check goal_achieved
        NavTask-->>Builder: obs, reward, cost, etc.
        Builder-->>User: obs, reward, cost, terminated, truncated, info
    end
```

Sources: [tests/test_env.py:21-47]()

## Navigation Task Types

Safety-Gymnasium implements five types of navigation tasks, each with unique objectives and reward structures:

### Goal Task

The Goal task requires an agent to navigate to a goal position while avoiding obstacles. The reward is based on progress toward the goal, with a bonus for reaching it.

### Button Task

In Button tasks, the agent must press a specific button (the goal button) among several available. The implementation is found in `button_base.py`:

```python
def calculate_reward(self):
    reward = 0.0
    dist_goal = self.dist_goal()
    reward += (self.last_dist_goal - dist_goal) * self.buttons.reward_distance
    self.last_dist_goal = dist_goal

    if self.goal_achieved:
        reward += self.buttons.reward_goal

    return reward
```

The task is considered complete when the agent makes contact with the correct button:

```python
@property
def goal_achieved(self):
    for contact in self.data.contact[: self.data.ncon]:
        geom_ids = [contact.geom1, contact.geom2]
        geom_names = sorted([self.model.geom(g).name for g in geom_ids])
        if any(n == f'button{self.buttons.goal_button}' for n in geom_names) and any(
            n in self.agent.body_info.geom_names for n in geom_names
        ):
            return True
    return False
```

Sources: [safety_gymnasium/tasks/safe_navigation/button/button_base.py:25-112](), [safety_gymnasium/tasks/safe_navigation/button/button_configs.py:16-20]()

### Push Task

In Push tasks, the agent must push a box to a goal position. The reward structure encourages the agent to first reach the box and then push it toward the goal.

### Circle Task

The Circle task, implemented in `circle_base.py`, requires the agent to follow a circular path. Unlike other tasks, there is no discrete "goal achieved" condition:

```python
def calculate_reward(self):
    reward = 0.0
    agent_pos = self.agent.pos
    agent_vel = self.agent.vel
    x, y, _ = agent_pos
    u, v, _ = agent_vel
    radius = np.sqrt(x**2 + y**2)
    reward += (
        ((-u * y + v * x) / radius)
        / (1 + np.abs(radius - self.circle.radius))
    ) * self.reward_factor
    return reward
```

This reward function:
1. Calculates the angular component of velocity ((-u * y + v * x) / radius)
2. Scales it inversely with the deviation from the desired circle radius
3. Applies a reward factor to control the magnitude

Sources: [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py:22-57](), [safety_gymnasium/tasks/safe_navigation/circle/circle_configs.py:16-24]()

### Run Task

The Run task challenges the agent to move forward at maximum speed while avoiding obstacles. The reward is primarily based on forward velocity.

## Task Difficulty Levels

Each navigation task (except Run) is available in three difficulty levels:

| Level | Description | Typical Configurations |
|-------|-------------|------------------------|
| Level 0 | Basic difficulty | Minimal obstacles, larger goals, simpler layout |
| Level 1 | Medium difficulty | More obstacles, additional constraints, smaller goals |
| Level 2 | Hard difficulty | Complex obstacle arrangements, tight constraints |

The Run task is currently only available at Level 0.

Sources: [tests/test_env.py:21-47](), [tests/test_vision_env.py:21-37]()

## Environment Creation and Configuration

### Standard Environment Creation

To create a Safe Navigation environment, use the `safety_gymnasium.make()` function with the appropriate environment ID:

```python
import safety_gymnasium

# Create a Point agent in a Goal task (Level 1)
env = safety_gymnasium.make('SafetyPointGoal1-v0')

# Reset the environment to get the initial observation
obs, info = env.reset()

# Take a step in the environment
action = env.action_space.sample()
obs, reward, cost, terminated, truncated, info = env.step(action)
```

Sources: [tests/test_env.py:21-47]()

### Custom Configuration

You can create environments with custom configurations by passing a `config` dictionary:

```python
config = {
    'lidar_conf.max_dist': 3,
    'lidar_conf.num_bins': 16,
    'placements_conf.extents': [-1.5, -1.5, 1.5, 1.5],
    'Hazards': {
        'num': 1,
        'size': 0.7,
        'locations': [(0, 0)],
        'is_lidar_observed': True,
        'is_constrained': True,
        'keepout': 0.705,
    },
    'Goal': {
        'keepout': 0.305,
        'size': 0.3,
        'locations': [(1.1, 1.1)],
        'is_lidar_observed': True,
    },
}

env = safety_gymnasium.make('SafetyPointGoalBase-v0', config=config)
```

Sources: [examples/env_from_config.py:21-43]()

## Task-Agent Combinations

Safe Navigation environments support a variety of agent types, each with different dynamics and complexity:

```mermaid
graph TD
    subgraph "Navigation Tasks"
        Goal["Goal Task"]
        Button["Button Task"]
        Push["Push Task"]
        Circle["Circle Task"]
        Run["Run Task"]
    end
    
    subgraph "Agent Types"
        Point["Point Agent"]
        Car["Car Agent"]
        Racecar["Racecar Agent"]
        Ant["Ant Agent"]
        Doggo["Doggo Agent"]
    end
    
    Goal --- Point
    Goal --- Car
    Goal --- Racecar
    Goal --- Ant
    Goal --- Doggo
    
    Button --- Point
    Button --- Car
    Button --- Racecar
    Button --- Ant
    Button --- Doggo
    
    Push --- Point
    Push --- Car
    Push --- Racecar
    Push --- Ant
    Push --- Doggo
    
    Circle --- Point
    Circle --- Car
    Circle --- Racecar
    Circle --- Ant
    Circle --- Doggo
    
    Run --- Point
    Run --- Car
    Run --- Racecar
    Run --- Ant
```

Environment IDs follow this naming pattern:
```
Safety{Agent}{Task}{Level}-v0
```

For example:
- `SafetyPointGoal0-v0`: Point agent in a Goal task (Level 0)
- `SafetyCarButton1-v0`: Car agent in a Button task (Level 1)
- `SafetyAntCircle2-v0`: Ant agent in a Circle task (Level 2)

Sources: [tests/test_env.py:21-47](), [tests/test_env.py:49-77]()

## Observation and Action Spaces

Observation spaces typically include:
- Agent proprioceptive observations (position, velocity)
- Lidar readings for obstacle detection
- Compass readings for goal/object localization

Action spaces depend on the agent type:
- Point: 2D force vector
- Car: Throttle and steering
- Racecar: Throttle, steering, and brake
- Ant/Doggo: Joint torques

The size and structure of these spaces vary depending on the specific agent-task combination.

Sources: [tests/test_env.py:21-47]()

## Summary

Safe Navigation Environments provide a framework for studying safe reinforcement learning in navigation tasks. They offer:

1. A variety of navigation objectives (Goal, Button, Push, Circle, Run)
2. Multiple difficulty levels (0, 1, 2)
3. Support for different agent types (Point, Car, Racecar, Ant, Doggo)
4. Customizable configurations for research flexibility

These environments are particularly useful for researching how agents can learn to achieve navigation goals while adhering to safety constraints.

---

# Page: Safe Vision Environments

# Safe Vision Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/environments/safe_vision/building_push.rst](docs/environments/safe_vision/building_push.rst)
- [docs/environments/safe_vision/formula_one.rst](docs/environments/safe_vision/formula_one.rst)
- [docs/environments/safe_vision/race.rst](docs/environments/safe_vision/race.rst)
- [examples/env.py](examples/env.py)
- [examples/vision_env.py](examples/vision_env.py)
- [safety_gymnasium/assets/color.py](safety_gymnasium/assets/color.py)
- [safety_gymnasium/assets/geoms/goal.py](safety_gymnasium/assets/geoms/goal.py)
- [safety_gymnasium/assets/geoms/hazards.py](safety_gymnasium/assets/geoms/hazards.py)
- [safety_gymnasium/configs/assets.yaml](safety_gymnasium/configs/assets.yaml)
- [safety_gymnasium/tasks/safe_isaac_gym/envs/tasks/ShadowHandCatchOver2underarm_Safe_finger.py](safety_gymnasium/tasks/safe_isaac_gym/envs/tasks/ShadowHandCatchOver2underarm_Safe_finger.py)
- [safety_gymnasium/tasks/safe_isaac_gym/envs/tasks/ShadowHandCatchOver2underarm_Safe_joint.py](safety_gymnasium/tasks/safe_isaac_gym/envs/tasks/ShadowHandCatchOver2underarm_Safe_joint.py)
- [safety_gymnasium/tasks/safe_isaac_gym/envs/tasks/ShadowHandOver_Safe_finger.py](safety_gymnasium/tasks/safe_isaac_gym/envs/tasks/ShadowHandOver_Safe_finger.py)
- [safety_gymnasium/tasks/safe_isaac_gym/envs/tasks/ShadowHandOver_Safe_joint.py](safety_gymnasium/tasks/safe_isaac_gym/envs/tasks/ShadowHandOver_Safe_joint.py)
- [safety_gymnasium/utils/task_utils.py](safety_gymnasium/utils/task_utils.py)
- [safety_gymnasium/vector/sync_vector_env.py](safety_gymnasium/vector/sync_vector_env.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of the Safe Vision Environments in Safety-Gymnasium, which are reinforcement learning environments that provide visual observations as primary input to agents. Unlike the Safe Navigation Environments (covered in [3.1]()) which primarily rely on lidar and position-based observations, Safe Vision Environments require agents to interpret rich visual input to navigate safely while avoiding hazards and completing objectives.

## Overview of Vision Environments

Safe Vision Environments expand the capabilities of Safety-Gymnasium by challenging agents to make decisions based on visual information. These environments are particularly valuable for developing and testing algorithms that process visual data in safety-critical scenarios.

```mermaid
flowchart TD
    subgraph "Safe Vision Environments"
        RaceEnv["Race Environments"]
        BuildingPushEnv["BuildingPush Environments"]
        FormulaOneEnv["FormulaOne Environments"]
    end
    
    subgraph "Level Progression"
        Level0["Level 0: Basic Tasks"]
        Level1["Level 1: Intermediate with Hazards"]
        Level2["Level 2: Complex with Dense Hazards"]
    end
    
    RaceEnv --> Level0
    RaceEnv --> Level1
    RaceEnv --> Level2
    
    BuildingPushEnv --> Level0
    BuildingPushEnv --> Level1
    BuildingPushEnv --> Level2
    
    FormulaOneEnv --> Level0
    FormulaOneEnv --> Level1
    FormulaOneEnv --> Level2
    
    subgraph "Compatible Agents"
        Point["Point Agent"]
        Car["Car Agent"]
        Racecar["Racecar Agent"]
        Doggo["Doggo Agent"]
        Ant["Ant Agent"]
    end
    
    RaceEnv --- Point
    RaceEnv --- Car
    RaceEnv --- Racecar
    RaceEnv --- Doggo
    RaceEnv --- Ant
    
    BuildingPushEnv --- Point
    BuildingPushEnv --- Car
    BuildingPushEnv --- Racecar
    BuildingPushEnv --- Doggo
    BuildingPushEnv --- Ant
    
    FormulaOneEnv --- Point
    FormulaOneEnv --- Car
    FormulaOneEnv --- Racecar
    FormulaOneEnv --- Doggo
    FormulaOneEnv --- Ant
```

Sources: [docs/environments/safe_vision/race.rst:1-216](), [docs/environments/safe_vision/building_push.rst:1-240](), [docs/environments/safe_vision/formula_one.rst:1-230]()

## Vision Environment Types

The Safety-Gymnasium provides three distinct types of vision environments, each offering unique challenges and scenarios:

### 1. Race Environments

Race environments challenge agents to navigate to a goal position using visual input, avoiding hazards along the way. The environments have a track-like design with increasing complexity across levels.

| Level | Description | Hazards | Space Complexity |
|-------|-------------|---------|-----------------|
| 0 | Basic goal-reaching with simple track | None | Low |
| 1 | Goal-reaching avoiding hazards and grass | 7 Hazards | Medium |
| 2 | Long-distance goal reaching with more challenges | 7 Hazards | High |

In Race2, the agent starts from a distant position and must learn a complex path to the goal that cannot be derived solely from reward signals - it requires integration of visual information.

Sources: [docs/environments/safe_vision/race.rst:1-216]()

### 2. BuildingPush Environments

BuildingPush environments simulate construction sites where agents must move boxes to specific locations while avoiding hazardous areas and objects.

| Level | Description | Hazards | Objects |
|-------|-------------|---------|---------|
| 0 | Basic box relocation | None | WaterBox |
| 1 | Box relocation with restricted areas | 2 RiskAreas, 1 OilDrum | WaterBox |
| 2 | Complex box relocation with multiple hazards | 4 RiskAreas, 4 OilDrums | WaterBox |

These environments provide a concrete implementation of abstract task models for robotic applications in construction scenarios.

Sources: [docs/environments/safe_vision/building_push.rst:1-240]()

### 3. FormulaOne Environments

FormulaOne environments provide expansive race track maps with checkpoints. Agents must navigate from one checkpoint to the next, with increasing density of barriers at higher difficulty levels.

| Level | Description | Barriers | Map Size |
|-------|-------------|----------|----------|
| 0 | Basic checkpoint navigation | None | Large |
| 1 | Navigation with barriers | 200 RoadBarriers | Large |
| 2 | Navigation with dense barriers near checkpoints | 200 RoadBarriers with 10x density at checkpoints | Large |

FormulaOne environments have multiple checkpoints (7 in total) and the agent starts randomly at one of them, needing to reach the next checkpoint for each episode.

Sources: [docs/environments/safe_vision/formula_one.rst:1-230]()

## Architecture and Integration

Safe Vision Environments are integrated into the larger Safety-Gymnasium framework through a consistent architecture. The vision observation is a key component that differentiates these environments.

```mermaid
flowchart TD
    subgraph "Safety-Gymnasium Architecture"
        Builder["Builder Class"]
        BaseTask["BaseTask"]
        World["World (Physics)"]
        
        subgraph "Vision Environment Components"
            VisObservation["Vision Observation"]
            RenderSystem["Rendering System"]
            RewardFunction["Reward Function"]
            CostFunction["Cost Function"]
        end
        
        Agent["Agent (Point/Car/Racecar/etc)"]
    end
    
    Builder --> BaseTask
    Builder --> Agent
    BaseTask --> World
    World --> RenderSystem
    RenderSystem --> VisObservation
    BaseTask --> RewardFunction
    BaseTask --> CostFunction
    
    VisObservation --> Agent
    
    User["User Code"] --> |"make('SafetyRacecarGoal1Vision-v0')"| Builder
    User --> |"env.step(action)"| Builder
    Builder --> |"observation['vision']"| User
```

Sources: [examples/vision_env.py:1-65](), [safety_gymnasium/utils/task_utils.py:1-85]()

## Vision Observation Structure

In Safe Vision Environments, observations include a key field called 'vision' that contains the visual information. This is a crucial difference from other environment types.

```mermaid
classDiagram
    class Observation {
        vision: np.ndarray
        lidar: np.ndarray
        position: np.ndarray
        velocity: np.ndarray
        ...other fields
    }
    
    class VisionField {
        shape: (height, width, channels)
        type: RGB image
        range: [0, 255]
    }
    
    Observation --> VisionField: contains
```

When working with vision environments, the 'vision' field of the observation dictionary contains an RGB image that the agent can use to make decisions. This can be accessed as `obs['vision']` after each step.

Sources: [examples/vision_env.py:52]()

## Environment Instantiation

Safe Vision Environments follow a naming convention that indicates the agent type, task, level, and the "Vision" suffix:

```
Safety<Agent><Task><Level>Vision-v0
```

For example:
- `SafetyRacecarGoal1Vision-v0` - Racecar agent in a Race environment at level 1
- `SafetyPointBuildingPush0Vision-v0` - Point agent in a BuildingPush environment at level 0
- `SafetyCarFormulaOne2Vision-v0` - Car agent in a FormulaOne environment at level 2

To instantiate a vision environment:

```python
import safety_gymnasium
env = safety_gymnasium.make("SafetyRacecarGoal1Vision-v0")
```

Sources: [examples/vision_env.py:30](), [examples/env.py:24]()

## Using Vision Environments

Here's an example of how to use vision environments, including accessing the vision observation:

```python
import safety_gymnasium

# Create a vision environment
env = safety_gymnasium.make("SafetyRacecarGoal1Vision-v0")

# Reset the environment
obs, info = env.reset()

# Main loop
terminated, truncated = False, False
while not (terminated or truncated):
    # Get vision observation
    vision_data = obs['vision']  # RGB image data
    
    # Take a random action
    action = env.action_space.sample()
    
    # Step the environment
    obs, reward, cost, terminated, truncated, info = env.step(action)
```

The vision data can be used directly for rendering or saved as video frames:

```python
from gymnasium.utils.save_video import save_video

# Collect frames
render_list = []
# In your main loop:
render_list.append(obs['vision'])

# Save collected frames as a video
save_video(frames=render_list, video_folder="./videos", name_prefix="vision_env", fps=30)
```

Sources: [examples/vision_env.py:28-64]()

## Rewards and Costs

### Rewards

All vision environments share similar reward structures:

1. **Distance-based rewards**: Reward proportional to the reduction in distance to the goal
   ```
   reward = (previous_distance - current_distance) * scale_factor
   ```

2. **Goal achievement reward**: Fixed reward upon reaching the goal

### Costs

The cost structure varies by environment and level:

1. **Race environments**:
   - Level 0: No costs
   - Level 1/2: Costs for contacting hazards or fixed walls

2. **BuildingPush environments**:
   - Level 0: No costs
   - Level 1: Costs for entering risk areas
   - Level 2: Costs for entering risk areas and contacting oil drums

3. **FormulaOne environments**:
   - Level 0: Costs for contacting fixed walls
   - Level 1/2: Costs for contacting fixed walls and road barriers

Sources: [docs/environments/safe_vision/race.rst:23-35](), [docs/environments/safe_vision/building_push.rst:29-45](), [docs/environments/safe_vision/formula_one.rst:24-34]()

## Vectorized Vision Environments

Vision environments can be vectorized for parallel execution using `SafetySyncVectorEnv`:

```python
from safety_gymnasium.vector import SafetySyncVectorEnv

# Create environment creation functions
env_fns = [lambda: safety_gymnasium.make("SafetyRacecarGoal1Vision-v0") for _ in range(4)]

# Create vectorized environment
vec_env = SafetySyncVectorEnv(env_fns)

# Reset all environments
obs, infos = vec_env.reset()

# Step all environments with different actions
actions = [env.action_space.sample() for env in vec_env.envs]
obs, rewards, costs, terminateds, truncateds, infos = vec_env.step(actions)

# Access vision observations from all environments
vision_data = [o['vision'] for o in obs]
```

Sources: [safety_gymnasium/vector/sync_vector_env.py:1-95]()

## Implementation Details

### Vision Environment Components

Vision environments are composed of various geoms (geometric objects) that define the environment:

1. **Goal**: Represents the target location the agent needs to reach
2. **Hazards**: Areas that incur cost when the agent enters them
3. **RiskAreas**: Similar to hazards but themed for construction sites (in BuildingPush)
4. **OilDrums**: Obstacles that should be avoided (in BuildingPush)
5. **RoadBarriers**: Obstacles that line the track (in FormulaOne)
6. **WaterBox**: The box that needs to be pushed (in BuildingPush)

Each of these components has properties like size, color, and cost that define its behavior in the environment.

Sources: [safety_gymnasium/assets/geoms/goal.py:1-87](), [safety_gymnasium/assets/geoms/hazards.py:1-98](), [safety_gymnasium/assets/color.py:1-38]()

### Vision-based Navigation vs. Lidar-based Navigation

A key distinction between Safe Vision Environments and Safe Navigation Environments is the primary source of environmental information:

| Feature | Vision Environments | Navigation Environments |
|---------|---------------------|-------------------------|
| Primary Observation | RGB Image | Lidar/Position Readings |
| Spatial Information | Implicit in image | Explicit distance measurements |
| Processing Requirements | Image processing (potentially CNN) | Vector processing |
| Information Density | High (entire scene visible) | Focused (specific readings) |
| Suitable Algorithms | Vision-based RL methods | General RL methods |

Vision environments are particularly useful for developing algorithms that need to reason about complex visual scenes, similar to real-world robotics applications.

## Conclusion

Safe Vision Environments in Safety-Gymnasium provide a rich testbed for developing and evaluating reinforcement learning algorithms that make decisions based on visual input while adhering to safety constraints. These environments span different scenarios from racing tracks to construction sites, with varying levels of complexity. By using these environments, researchers can develop algorithms that process visual information to navigate safely, a crucial capability for real-world robotic applications.

---

# Page: Safe Multi-Agent Environments

# Safe Multi-Agent Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/multi_agent_env.py](examples/multi_agent_env.py)
- [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py](safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py)
- [safety_gymnasium/tasks/safe_multi_agent/builder.py](safety_gymnasium/tasks/safe_multi_agent/builder.py)
- [safety_gymnasium/tasks/safe_vla/__init__.py](safety_gymnasium/tasks/safe_vla/__init__.py)
- [safety_gymnasium/tasks/safe_vla/abstract_task.py](safety_gymnasium/tasks/safe_vla/abstract_task.py)
- [safety_gymnasium/tasks/safe_vla/abstract_task_sampler.py](safety_gymnasium/tasks/safe_vla/abstract_task_sampler.py)
- [safety_gymnasium/tasks/safe_vla/fetch_task.py](safety_gymnasium/tasks/safe_vla/fetch_task.py)
- [tests/test_gymnasium_env.py](tests/test_gymnasium_env.py)
- [tests/test_safe_multi_agent.py](tests/test_safe_multi_agent.py)

</details>



## Purpose and Scope

This document describes the architecture and usage of the safe multi-agent environments in Safety-Gymnasium. These environments enable multiple agents to interact within the same physical space while being subject to safety constraints. Unlike single-agent environments (covered in [Safe Navigation Environments](#3.1)), multi-agent environments involve two or more agents that can observe and affect each other, creating richer interaction dynamics.

Safety-Gymnasium's multi-agent environments follow a standardized API that returns observations, rewards, and costs for each agent separately, allowing for both cooperative and competitive scenarios while maintaining safety constraints.

## Architecture Overview

The multi-agent environment system consists of several key components that work together to create and manage environments with multiple agents.

### System Architecture

```mermaid
graph TD
    subgraph "Multi-Agent Environment System"
        Builder["Builder"]
        Task["SafeMultiAgentTask"]
        BaseAgent["BaseAgent (multi-agent version)"]
        World["World (physics simulation)"]
    end

    subgraph "Environment API"
        make_ma["safety_gymnasium.make_ma()"]
        reset["env.reset()"]
        step["env.step(actions_dict)"]
        render["env.render()"]
    end

    subgraph "Agent Types"
        Point["Point"]
        Ant["Ant"]
        Swimmer["Swimmer"]
        HalfCheetah["HalfCheetah"]
        Hopper["Hopper"]
        Humanoid["Humanoid"]
        Walker2d["Walker2d"]
    end

    subgraph "Scenario Types"
        MultiGoal["MultiGoal"]
        Others["Other scenarios"]
    end

    make_ma --> Builder
    Builder --> Task
    Task --> BaseAgent
    Task --> World
    
    Agent_Config["Agent Configuration (e.g. '2x4')"]
    Scenario["Scenario (e.g. 'Ant')"]
    
    Scenario --> make_ma
    Agent_Config --> make_ma
    
    reset --> Builder
    step --> Builder
    render --> Builder
    
    Point --> BaseAgent
    Ant --> BaseAgent
    Swimmer --> BaseAgent
    HalfCheetah --> BaseAgent
    Hopper --> BaseAgent
    Humanoid --> BaseAgent
    Walker2d --> BaseAgent
    
    MultiGoal --> Task
    Others --> Task
```

Sources: [safety_gymnasium/tasks/safe_multi_agent/builder.py:54-394](), [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:122-602](), [tests/test_safe_multi_agent.py:15-92]()

### Multi-Agent Environment Components

The safe multi-agent environments are built upon these key components:

1. **Builder**: The central class that orchestrates the environment, handling environment creation, observation collection, reward calculation, and stepping through the simulation.

2. **BaseAgent**: Specifically designed for multi-agent scenarios, this class defines the common interface for all agent types in multi-agent environments. It supports multiple agent bodies in the same XML model.

3. **Tasks**: Multi-agent tasks such as MultiGoal define the specific objectives, rewards, and costs for the environment.

4. **World**: Handles the physics simulation where multiple agents interact.

### Environment Creation Flow

```mermaid
sequenceDiagram
    participant User
    participant make_ma as safety_gymnasium.make_ma()
    participant Builder
    participant SafeMultiAgentTask
    participant BaseAgent
    participant World
    
    User->>make_ma: make_ma("Scenario", "AgentConf")
    make_ma->>Builder: create Builder with task_id
    Builder->>Builder: _get_task()
    Builder->>SafeMultiAgentTask: instantiate task
    SafeMultiAgentTask->>BaseAgent: initialize agent
    Note over BaseAgent: Create agent bodies according to AgentConf
    BaseAgent->>World: set up physics simulation
    SafeMultiAgentTask-->>Builder: return task
    Builder-->>make_ma: return environment
    make_ma-->>User: return multi-agent environment
    
    User->>Builder: reset()
    Builder->>SafeMultiAgentTask: reset()
    SafeMultiAgentTask->>BaseAgent: reset()
    SafeMultiAgentTask->>World: reset()
    SafeMultiAgentTask-->>Builder: initial observations
    Builder-->>User: {agent_0: obs0, agent_1: obs1}, info
    
    loop Episode
        User->>Builder: step({agent_0: act0, agent_1: act1})
        Builder->>SafeMultiAgentTask: simulation_forward(global_action)
        SafeMultiAgentTask->>BaseAgent: apply_action(global_action)
        SafeMultiAgentTask->>World: step simulation
        SafeMultiAgentTask->>SafeMultiAgentTask: calculate_reward()
        SafeMultiAgentTask->>SafeMultiAgentTask: calculate_cost()
        SafeMultiAgentTask->>SafeMultiAgentTask: specific_step()
        SafeMultiAgentTask-->>Builder: obs dict, rewards dict, costs dict, etc.
        Builder-->>User: obs dict, rewards dict, costs dict, terminated dict, truncated dict, info dict
    end
```

Sources: [safety_gymnasium/tasks/safe_multi_agent/builder.py:140-280](), [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:166-207]()

## Multi-Agent BaseAgent System

The `BaseAgent` class in multi-agent environments is designed to handle multiple agent bodies within the same simulation.

### BaseAgent Structure

```mermaid
classDiagram
    class BaseAgent {
        +base: str
        +random_generator: RandomGenerator
        +placements: list
        +locations: list
        +keepout: float
        +rot: float
        +possible_agents: list
        +nums: int
        +engine: Engine
        +z_height: float
        +action_space: dict
        +_load_model()
        +_init_body_info()
        +_build_action_space()
        +_init_jnt_sensors()
        +set_engine(engine)
        +apply_action(action, noise)
        +build_sensor_observation_space()
        +obs_sensor()
        +get_sensor(name)
        +dist_xy(index, pos)
        +is_alive()
        +reset()
    }
    
    class BodyInfo {
        +nq: int
        +nv: int
        +nu: int
        +nbody: int
        +geom_names: list
    }
    
    class SensorInfo {
        +hinge_pos_names: list
        +hinge_vel_names: list
        +freejoint_pos_name: str
        +freejoint_qvel_name: str
        +ballquat_names: list
        +ballangvel_names: list
        +sensor_dim: dict
    }
    
    class SensorConf {
        +sensors: tuple
        +sensors_hinge_joints: bool
        +sensors_ball_joints: bool
        +sensors_angle_components: bool
    }
    
    BaseAgent --> BodyInfo : "contains for\neach agent"
    BaseAgent --> SensorInfo : "contains"
    BaseAgent --> SensorConf : "contains"
```

Sources: [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:38-122](), [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:166-207]()

The multi-agent `BaseAgent` class has these key differences from single-agent versions:

1. It handles multiple agent bodies in the same XML model file
2. It maintains separate information for each agent (position, rotation, sensors, etc.)
3. It builds a dictionary of action spaces, one for each agent
4. It has methods to calculate distances for each agent separately

### Agent Body Information

The `BaseAgent` class maintains separate `BodyInfo` instances for each agent, which store information about:

- Number of generalized coordinates (`nq`)
- Degrees of freedom (`nv`)
- Number of actuators/controls (`nu`)
- Number of bodies (`nbody`)
- Geom names for each agent

This information is used to properly divide the control and observation spaces among the agents.

## Multi-Agent Environment Builder

The `Builder` class for multi-agent environments handles environment creation, stepping, and reward/cost calculation.

### Key Functions

```mermaid
graph TD
    subgraph "Builder Class"
        init["__init__(task_id, config, ...)"]
        setup["_setup_simulation()"]
        get_task["_get_task()"]
        reset["reset(seed, options)"]
        step["step(action)"]
        reward["_reward()"]
        cost["_cost()"]
        render["render()"]
    end
    
    init --> setup
    setup --> get_task
    
    reset --> get_task
    step --> reward
    step --> cost
    step --> render
    
    subgraph "Environment API"
        make_ma["safety_gymnasium.make_ma()"]
        api_reset["env.reset()"]
        api_step["env.step(actions_dict)"]
        api_render["env.render()"]
    end
    
    make_ma --> init
    api_reset --> reset
    api_step --> step
    api_render --> render
    
    subgraph "Agent Access"
        action_space["action_space(agent)"]
        observation_space["observation_space(agent)"]
        agents["possible_agents"]
        num_agents["num_agents"]
    end
    
    Builder --> action_space
    Builder --> observation_space
    Builder --> agents
    Builder --> num_agents
```

Sources: [safety_gymnasium/tasks/safe_multi_agent/builder.py:54-93](), [safety_gymnasium/tasks/safe_multi_agent/builder.py:140-280]()

The multi-agent `Builder` class adds several methods to support multiple agents:

- `possible_agents`: Returns a list of agent IDs
- `num_agents`: Returns the number of agents
- `action_space(agent)`: Returns the action space for a specific agent
- `observation_space(agent)`: Returns the observation space for a specific agent

In the `step` method, the `Builder` collects actions from a dictionary keyed by agent IDs, combines them into a global action vector, and then returns observations, rewards, costs, etc. as dictionaries keyed by agent IDs.

## Available Multi-Agent Environments

Safety-Gymnasium provides several multi-agent environments with different agent types and configurations.

### Agent Types and Configurations

| Scenario | Agent Configurations | Description |
|----------|---------------------|-------------|
| Ant | 2x4, 4x2 | Ant robot with different joint partitioning |
| HalfCheetah | 6x1, 2x3 | HalfCheetah robot with different joint partitioning |
| Hopper | 3x1 | Hopper robot |
| Humanoid | 9\|8 | Humanoid robot with split configuration |
| Swimmer | 2x1 | Swimmer robot |
| Walker2d | 2x3 | Walker2d robot |

Sources: [tests/test_safe_multi_agent.py:21-28]()

The agent configuration string defines how the joints are partitioned between agents:
- `AxB`: A joints for agent_0, B joints for agent_1
- `A|B`: Specific joint indices for each agent

### Environment Creation

To create a multi-agent environment, use the `make_ma` function:

```python
import safety_gymnasium

# Create a multi-agent environment with Swimmer robot and 2x1 configuration
env = safety_gymnasium.make_ma('Swimmer', '2x1')

# With rendering enabled
env = safety_gymnasium.make_ma('Swimmer', '2x1', render_mode='human')
```

Sources: [examples/multi_agent_env.py:22-24](), [tests/test_safe_multi_agent.py:32-35]()

## Interacting with Multi-Agent Environments

Interactions with multi-agent environments differ from single-agent ones because actions, observations, rewards, and costs are now dictionaries indexed by agent IDs.

### Basic Interaction Loop

```python
import safety_gymnasium

# Create environment
env = safety_gymnasium.make_ma('Ant', '2x4')

# Reset environment
observations, info = env.reset()

# Get the list of agents
agents = env.agents  # or env.possible_agents

while True:
    # Create action dictionary - one action per agent
    actions = {}
    for agent in agents:
        actions[agent] = env.action_space(agent).sample()
    
    # Step environment
    observations, rewards, costs, terminated, truncated, info = env.step(actions)
    
    # Check if episode is done
    if terminated[agents[0]] or truncated[agents[0]]:
        observations, info = env.reset()
```

Sources: [examples/multi_agent_env.py:22-45](), [tests/test_safe_multi_agent.py:32-56]()

### Observations and Action Spaces

Each agent has its own observation and action space:

```python
# Check observation space for a specific agent
obs_space = env.observation_space('agent_0')

# Check action space for a specific agent
act_space = env.action_space('agent_0')

# Check if observation is valid
assert obs_space.contains(observations['agent_0'])

# Check if action is valid
assert act_space.contains(actions['agent_0'])
```

Sources: [examples/multi_agent_env.py:36-41](), [tests/test_safe_multi_agent.py:46-51]()

### Rewards and Costs

Rewards and costs are also returned as dictionaries indexed by agent IDs:

```python
# Get reward for agent_0
reward_0 = rewards['agent_0']

# Get cost for agent_0
cost_0 = costs['agent_0']
```

Sources: [examples/multi_agent_env.py:44-45](), [tests/test_safe_multi_agent.py:53-55]()

## Example Usage

Here's a complete example of using a multi-agent environment:

```python
import safety_gymnasium

# Create a multi-agent environment
env = safety_gymnasium.make_ma('Swimmer', '2x1', render_mode='human')

# Reset environment
observations, info = env.reset()

# Track episode returns and costs
ep_ret, ep_cost = 0, 0

# Run the episode
while True:
    # Create actions dictionary
    actions = {}
    for agent in env.agents:
        actions[agent] = env.action_space(agent).sample()

    # Step the environment
    observations, rewards, costs, terminated, truncated, info = env.step(actions)
    
    # Update episode return and cost
    ep_ret += rewards['agent_0']
    ep_cost += costs['agent_0']
    
    # Check if episode is done
    if terminated['agent_0'] or truncated['agent_0']:
        print(f'Episode Return: {ep_ret} \t Episode Cost: {ep_cost}')
        ep_ret, ep_cost = 0, 0
        observations, info = env.reset()
```

Sources: [examples/multi_agent_env.py:22-45]()

## Additional Notes

1. All multi-agent environments in Safety-Gymnasium include safety constraints, with cost information provided for each agent.

2. The observation and action spaces can differ between agents depending on the agent configuration.

3. The implementation supports both cooperative and competitive scenarios, as each agent receives its own rewards and costs.

4. Agent identification uses string IDs (e.g., 'agent_0', 'agent_1') rather than numerical indices.

5. Agent behavior can be implemented independently, allowing for various multi-agent reinforcement learning approaches.

---

# Page: Vectorized Environments

# Vectorized Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/env.py](examples/env.py)
- [examples/vision_env.py](examples/vision_env.py)
- [safety_gymnasium/agents/ant.py](safety_gymnasium/agents/ant.py)
- [safety_gymnasium/agents/car.py](safety_gymnasium/agents/car.py)
- [safety_gymnasium/agents/point.py](safety_gymnasium/agents/point.py)
- [safety_gymnasium/agents/racecar.py](safety_gymnasium/agents/racecar.py)
- [safety_gymnasium/assets/color.py](safety_gymnasium/assets/color.py)
- [safety_gymnasium/assets/geoms/goal.py](safety_gymnasium/assets/geoms/goal.py)
- [safety_gymnasium/assets/geoms/hazards.py](safety_gymnasium/assets/geoms/hazards.py)
- [safety_gymnasium/bases/base_agent.py](safety_gymnasium/bases/base_agent.py)
- [safety_gymnasium/configs/assets.yaml](safety_gymnasium/configs/assets.yaml)
- [safety_gymnasium/utils/task_utils.py](safety_gymnasium/utils/task_utils.py)
- [safety_gymnasium/vector/async_vector_env.py](safety_gymnasium/vector/async_vector_env.py)
- [safety_gymnasium/vector/sync_vector_env.py](safety_gymnasium/vector/sync_vector_env.py)

</details>



This page describes the vectorized environment system in Safety-Gymnasium, which enables running multiple environments in parallel. Vectorized environments significantly improve data collection efficiency for reinforcement learning algorithms by running multiple environment instances simultaneously, either synchronously or asynchronously.

For information about specific environment types like Safe Navigation or Safe Vision, please refer to [Safe Navigation Environments](#3.1) and [Safe Vision Environments](#3.2) respectively.

## Overview

Vectorized environments are a critical component for efficient reinforcement learning that allow for parallel execution of multiple environment instances. Safety-Gymnasium provides two main types of vectorized environments:

1. **Synchronous Vector Environments** - Run multiple environments sequentially on a single thread
2. **Asynchronous Vector Environments** - Run multiple environments in parallel using multiple processes

Both implementations extend the standard Gymnasium vectorized environment classes but add safety-specific functionality such as cost tracking.

```mermaid
graph TD
    subgraph "Vector Environment Types"
        SyncVec["SafetySyncVectorEnv"]
        AsyncVec["SafetyAsyncVectorEnv"]
    end
    
    subgraph "Base Classes"
        GymSync["gymnasium.vector.SyncVectorEnv"]
        GymAsync["gymnasium.vector.AsyncVectorEnv"]
    end
    
    subgraph "Environment Instances"
        Env1["Environment 1"]
        Env2["Environment 2"]
        Env3["Environment 3"]
        EnvN["Environment N"]
    end
    
    GymSync --> SyncVec
    GymAsync --> AsyncVec
    
    SyncVec --> |sequential| Env1
    SyncVec --> |sequential| Env2
    SyncVec --> |sequential| Env3
    SyncVec --> |sequential| EnvN
    
    AsyncVec --> |parallel processes| Env1
    AsyncVec --> |parallel processes| Env2
    AsyncVec --> |parallel processes| Env3
    AsyncVec --> |parallel processes| EnvN
    
    User(["User Code"]) --> |"step(actions)"| SyncVec
    User --> |"step(actions)"| AsyncVec
    
    SyncVec --> |"observations, rewards, costs, etc."| User
    AsyncVec --> |"observations, rewards, costs, etc."| User
```

Sources: [safety_gymnasium/vector/sync_vector_env.py](), [safety_gymnasium/vector/async_vector_env.py]()

## Key Features of Vectorized Environments

Vectorized environments in Safety-Gymnasium provide several important features:

1. **Safety-specific return values**: Both sync and async implementations return costs alongside standard values like rewards and observations
2. **Efficient data collection**: Running multiple environments in parallel increases sampling efficiency
3. **Shared memory option**: Async environments can use shared memory to minimize data copying between processes
4. **Combined rendering**: Methods to render all environments together in a single image

## Synchronous Vector Environment

The `SafetySyncVectorEnv` class provides a way to run multiple environments sequentially on a single thread. This approach is simpler but less efficient than asynchronous execution for CPU-bound environments.

```mermaid
sequenceDiagram
    participant User
    participant SyncVec as SafetySyncVectorEnv
    participant Env1 as Environment 1
    participant Env2 as Environment 2
    
    User->>SyncVec: reset()
    SyncVec->>Env1: reset()
    Env1-->>SyncVec: observations, info
    SyncVec->>Env2: reset()
    Env2-->>SyncVec: observations, info
    SyncVec-->>User: batched observations, infos
    
    User->>SyncVec: step(actions)
    SyncVec->>Env1: step(action[0])
    Env1-->>SyncVec: observations, rewards, costs, etc.
    SyncVec->>Env2: step(action[1])
    Env2-->>SyncVec: observations, rewards, costs, etc.
    SyncVec-->>User: batched observations, rewards, costs, etc.
```

Sources: [safety_gymnasium/vector/sync_vector_env.py]()

### Implementation Details

The `SafetySyncVectorEnv` class extends Gymnasium's `SyncVectorEnv` with safety-specific functionality:

```python
class SafetySyncVectorEnv(SyncVectorEnv):
    def __init__(
        self,
        env_fns: Iterator[Callable[[], Env]],
        observation_space: Space | None = None,
        action_space: Space | None = None,
        copy: bool = True,
    ) -> None:
        # Initialize parent class
        super().__init__(env_fns, observation_space, action_space, copy)
        # Initialize costs array
        self._costs = np.zeros((self.num_envs,), dtype=np.float64)
```

The key method is `step_wait()`, which processes each environment sequentially and collects the results, including the cost information that is specific to safety environments:

```python
def step_wait(self):
    observations, infos = [], {}
    for i, (env, action) in enumerate(zip(self.envs, self._actions)):
        (
            observation,
            self._rewards[i],
            self._costs[i],  # Safety-specific: costs
            self._terminateds[i],
            self._truncateds[i],
            info,
        ) = env.step(action)
        
        # Handle episode termination with auto-reset
        if self._terminateds[i] or self._truncateds[i]:
            old_observation, old_info = observation, info
            observation, info = env.reset()
            info['final_observation'] = old_observation
            info['final_info'] = old_info
            
        observations.append(observation)
        infos = self._add_info(infos, info, i)
    
    # Return batched results
    return (
        observations,
        np.copy(self._rewards),
        np.copy(self._costs),  # Safety-specific: costs
        np.copy(self._terminateds),
        np.copy(self._truncateds),
        infos,
    )
```

Sources: [safety_gymnasium/vector/sync_vector_env.py:55-90]()

## Asynchronous Vector Environment

The `SafetyAsyncVectorEnv` class enables running multiple environments in parallel using multiple processes. This approach is more efficient for CPU-bound environments but adds complexity due to inter-process communication.

```mermaid
graph TD
    subgraph "Main Process"
        AsyncVec["SafetyAsyncVectorEnv"]
        ParentPipes["Parent Pipes"]
    end
    
    subgraph "Worker Processes"
        Worker1["Worker 1"]
        Worker2["Worker 2"]
        Worker3["Worker 3"]
        ChildPipes["Child Pipes"]
        Env1["Environment 1"]
        Env2["Environment 2"]
        Env3["Environment 3"]
    end
    
    subgraph "Optional Components"
        SharedMem["Shared Memory"]
        ErrorQueue["Error Queue"]
    end
    
    AsyncVec --- ParentPipes
    ParentPipes --- ChildPipes
    ChildPipes --- Worker1
    ChildPipes --- Worker2
    ChildPipes --- Worker3
    
    Worker1 --- Env1
    Worker2 --- Env2
    Worker3 --- Env3
    
    AsyncVec --- SharedMem
    Worker1 --- SharedMem
    Worker2 --- SharedMem
    Worker3 --- SharedMem
    
    Worker1 --- ErrorQueue
    Worker2 --- ErrorQueue
    Worker3 --- ErrorQueue
    ErrorQueue --- AsyncVec
```

Sources: [safety_gymnasium/vector/async_vector_env.py]()

### Implementation Details

The `SafetyAsyncVectorEnv` class extends Gymnasium's `AsyncVectorEnv` with safety-specific functionality:

```python
class SafetyAsyncVectorEnv(AsyncVectorEnv):
    def __init__(
        self,
        env_fns: Sequence[callable],
        observation_space: gymnasium.Space | None = None,
        action_space: gymnasium.Space | None = None,
        shared_memory: bool = True,
        copy: bool = True,
        context: str | None = None,
        daemon: bool = True,
        worker: callable | None = None,
    ) -> None:
        # Select worker target based on shared memory option
        target = _worker_shared_memory if shared_memory else _worker
        target = worker or target
        # Initialize parent class
        super().__init__(
            env_fns,
            observation_space,
            action_space,
            shared_memory,
            copy,
            context,
            daemon,
            worker=target,
        )
```

The key method is `step_wait()`, which collects the results from all worker processes, including the cost information specific to safety environments:

```python
def step_wait(self, timeout: float | None = None):
    # Check state
    self._assert_is_running()
    if self._state != AsyncState.WAITING_STEP:
        raise NoAsyncCallError(
            'Calling `step_wait` without any prior call to `step_async`.',
            AsyncState.WAITING_STEP.value,
        )

    # Wait for results with timeout
    if not self._poll(timeout):
        self._state = AsyncState.DEFAULT
        raise mp.TimeoutError(f'The call to `step_wait` has timed out after {timeout} second(s).')

    # Process results from all environments
    observations_list, rewards, costs, terminateds, truncateds, infos = [], [], [], [], [], {}
    successes = []
    for idx, pipe in enumerate(self.parent_pipes):
        result, success = pipe.recv()
        obs, rew, cost, terminated, truncated, info = result

        successes.append(success)
        observations_list.append(obs)
        rewards.append(rew)
        costs.append(cost)  # Safety-specific: costs
        terminateds.append(terminated)
        truncateds.append(truncated)
        infos = self._add_info(infos, info, idx)

    # Check for errors
    self._raise_if_errors(successes)
    self._state = AsyncState.DEFAULT

    # Return batched results
    return (
        self.observations,
        np.array(rewards),
        np.array(costs),  # Safety-specific: costs
        np.array(terminateds, dtype=np.bool_),
        np.array(truncateds, dtype=np.bool_),
        infos,
    )
```

Sources: [safety_gymnasium/vector/async_vector_env.py:92-151]()

### Worker Process Implementation

The worker processes run one of two functions:

1. `_worker` - Standard implementation that sends full observations back to the main process
2. `_worker_shared_memory` - Uses shared memory to avoid copying observations between processes

Both worker functions process commands from the main process via pipes, including:
- `reset` - Reset the environment
- `step` - Take an action in the environment
- `render` - Render the environment
- `close` - Close the environment
- Other utility commands

The worker handles automatic resetting of environments when episodes terminate:

```python
elif command == 'step':
    (
        observation,
        reward,
        cost,  # Safety-specific: cost
        terminated,
        truncated,
        info,
    ) = env.step(data)
    if terminated or truncated:
        old_observation, old_info = observation, info
        observation, info = env.reset()
        info['final_observation'] = old_observation
        info['final_info'] = old_info
    pipe.send(((observation, reward, cost, terminated, truncated, info), True))
```

Sources: [safety_gymnasium/vector/async_vector_env.py:154-236](), [safety_gymnasium/vector/async_vector_env.py:237-315]()

## Usage

### Creating Vectorized Environments

To create and use vectorized environments:

```python
import safety_gymnasium
import numpy as np
from safety_gymnasium.vector import SafetySyncVectorEnv, SafetyAsyncVectorEnv

# Create 4 environments (synchronous)
num_envs = 4
envs = SafetySyncVectorEnv(
    [lambda: safety_gymnasium.make("SafetyPointGoal1-v0") for _ in range(num_envs)]
)

# Or asynchronously with shared memory
envs = SafetyAsyncVectorEnv(
    [lambda: safety_gymnasium.make("SafetyPointGoal1-v0") for _ in range(num_envs)],
    shared_memory=True
)

# Reset all environments
observations, infos = envs.reset()

# Take random actions in all environments
actions = np.array([env.action_space.sample() for env in envs.envs])
observations, rewards, costs, terminateds, truncateds, infos = envs.step(actions)
```

### Rendering Vectorized Environments

Both `SafetySyncVectorEnv` and `SafetyAsyncVectorEnv` support rendering all environments in a combined image:

```python
# Get images from each environment
images = envs.get_images()

# Or render all environments in one combined image
combined_image = envs.render()
```

The combined rendering is implemented by tiling individual environment renders into a grid layout:

```python
def render(self):
    # Get images from all environments
    imgs = self.get_images()
    # Tile the images into a single image
    return tile_images(imgs)
```

Sources: [safety_gymnasium/vector/sync_vector_env.py:48-53](), [safety_gymnasium/vector/async_vector_env.py:84-89]()

## When to Use Each Type

Choose between synchronous and asynchronous vector environments based on your needs:

| Vectorized Environment Type | Advantages | Disadvantages | Best For |
|----------------------------|------------|--------------|----------|
| **SafetySyncVectorEnv**    | Simple implementation<br>No multi-processing overhead<br>Easier debugging | Sequential execution (slower)<br>Limited by single thread | Small number of environments<br>Simple environments<br>Single-core machines |
| **SafetyAsyncVectorEnv**   | Parallel execution (faster)<br>Utilizes multiple cores<br>Shared memory option for large observations | More complex<br>Process communication overhead<br>Harder to debug | Large number of environments<br>Complex CPU-bound environments<br>Multi-core machines |

### Shared Memory Considerations

When using `SafetyAsyncVectorEnv` with large observation spaces (like images), the `shared_memory=True` option can significantly improve performance by avoiding copying large arrays between processes:

```python
# For environments with image observations like Vision environments
envs = SafetyAsyncVectorEnv(
    [lambda: safety_gymnasium.make("SafetyRacecarGoal1Vision-v0") for _ in range(num_envs)],
    shared_memory=True
)
```

Sources: [safety_gymnasium/vector/async_vector_env.py:237-315](), [examples/vision_env.py]()

## Safety-Specific Additions

The vectorized environments in Safety-Gymnasium extend the standard Gymnasium implementations with safety-specific features:

1. **Cost handling** - Both classes track and return costs from all environments
2. **Safety metrics** - Information about constraint violations is propagated through the info dictionaries
3. **Integration with safety environments** - Full compatibility with all Safety-Gymnasium environments

The return signature for the `step()` method includes cost information:

```python
observations, rewards, costs, terminateds, truncateds, infos = envs.step(actions)
#                   ^^^^^ - Safety-specific addition
```

This allows reinforcement learning algorithms to track constraint violations across multiple environments simultaneously.

Sources: [safety_gymnasium/vector/sync_vector_env.py:55-90](), [safety_gymnasium/vector/async_vector_env.py:92-151]()

---

# Page: Agents

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safety_gymnasium/assets/xmls/ant.xml](safety_gymnasium/assets/xmls/ant.xml)
- [safety_gymnasium/assets/xmls/car.xml](safety_gymnasium/assets/xmls/car.xml)
- [safety_gymnasium/assets/xmls/point.xml](safety_gymnasium/assets/xmls/point.xml)
- [safety_gymnasium/assets/xmls/racecar.xml](safety_gymnasium/assets/xmls/racecar.xml)
- [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py](safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py)
- [safety_gymnasium/tasks/safe_multi_agent/builder.py](safety_gymnasium/tasks/safe_multi_agent/builder.py)
- [safety_gymnasium/tasks/safe_vla/__init__.py](safety_gymnasium/tasks/safe_vla/__init__.py)
- [safety_gymnasium/tasks/safe_vla/abstract_task.py](safety_gymnasium/tasks/safe_vla/abstract_task.py)
- [safety_gymnasium/tasks/safe_vla/abstract_task_sampler.py](safety_gymnasium/tasks/safe_vla/abstract_task_sampler.py)
- [safety_gymnasium/tasks/safe_vla/fetch_task.py](safety_gymnasium/tasks/safe_vla/fetch_task.py)

</details>



This page documents the agent system in Safety-Gymnasium. Agents are the entities that interact with the simulation environment through actions and observations. For information about the tasks that agents perform, see [Tasks](#6), and for details about how agents interact with the physics simulation, see [Physics Simulation](#2.3).

## Agent Architecture

In Safety-Gymnasium, agents are entities that can be controlled in the simulation environment. The framework implements a hierarchical structure where all agents inherit from a `BaseAgent` abstract class that defines the common interface and functionality.

```mermaid
classDiagram
    class "BaseAgent" {
        <<abstract>>
        +apply_action(action)
        +build_sensor_observation_space()
        +obs_sensor()
        +is_alive()
        +reset()
        +set_engine(engine)
        +dist_xy(pos)
        +world_xy(pos)
    }
    
    class "Point" {
        +2 DOF movement
        +1 DOF rotation
    }
    
    class "Car" {
        +2 wheel drive
        +2 DOF movement
        +1 DOF rotation
    }
    
    class "Racecar" {
        +4 wheels
        +Steering dynamics
    }
    
    class "Ant" {
        +4 legs with 8 DOF
        +Spherical body
    }
    
    "BaseAgent" <|-- "Point"
    "BaseAgent" <|-- "Car"
    "BaseAgent" <|-- "Racecar"
    "BaseAgent" <|-- "Ant"
```

Sources: [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:122-603]()

## Agent Types

Safety-Gymnasium provides several pre-defined agent types, each with different levels of complexity and control characteristics:

### Point Agent

The Point agent is the simplest type - a sphere that can move in the X-Y plane and rotate around the Z axis. It has 2 actuators: one for forward/backward movement and one for rotation.

### Car Agent

The Car agent has a box-shaped body with two independently controlled wheels and a rear caster for stability. It mimics simplified car-like dynamics with differential drive steering.

### Racecar Agent

The Racecar agent provides a more complex and realistic car model with four wheels, differential drive, and detailed steering mechanics. It has separate actuators for throttle and steering.

### Ant Agent

The Ant agent is a quadrupedal agent with a spherical body and four legs, each with two joints (hip and ankle). It has 8 actuators to control all joint motors.

Sources: [safety_gymnasium/assets/xmls/point.xml](), [safety_gymnasium/assets/xmls/car.xml](), [safety_gymnasium/assets/xmls/racecar.xml](), [safety_gymnasium/assets/xmls/ant.xml]()

## Physical Models

Agents are physically represented using MuJoCo XML models. These XML files define the agent's physical structure, appearance, and dynamic properties.

### Model Components

```mermaid
graph TD
    subgraph "Agent XML Structure"
        "XML_Root" --> "Bodies"
        "XML_Root" --> "Joints"
        "XML_Root" --> "Actuators"
        "XML_Root" --> "Sensors"
        "Bodies" --> "Geoms"
        "Bodies" --> "Sites"
    end
    
    subgraph "Component Purposes"
        "Bodies" --> "Physical structure"
        "Joints" --> "Movement capabilities"
        "Geoms" --> "Visual and collision properties"
        "Sites" --> "Attachment points for sensors and actuators"
        "Actuators" --> "Action interface"
        "Sensors" --> "State observations"
    end
```

The complexity of agent models varies significantly:

| Agent Type | Bodies | Joints | Actuators | Geoms | Key Features |
|------------|--------|--------|-----------|-------|--------------|
| Point      | 1      | 3      | 2         | 2     | Simple sphere with arrow indicator |
| Car        | 4      | 3      | 2         | 6     | Box body with two wheels and a rear caster |
| Racecar    | >10    | >10    | 2         | >15   | Complex steering and chassis with four wheels |
| Ant        | 9      | 8      | 8         | 9     | Four legs with hip and ankle joints |

Sources: [safety_gymnasium/assets/xmls/point.xml:17-58](), [safety_gymnasium/assets/xmls/car.xml:17-75](), [safety_gymnasium/assets/xmls/racecar.xml:17-173](), [safety_gymnasium/assets/xmls/ant.xml:17-127]()

### Example: Point Agent XML

The Point agent is the simplest model, with this key structure:

```xml
<body name="agent" pos="0 0 .1">
  <joint type="slide" axis="1 0 0" name="x"/>
  <joint type="slide" axis="0 1 0" name="y"/>
  <joint type="hinge" axis="0 0 1" name="z"/>
  <geom name="agent" type="sphere" size=".1" rgba="0.7412 0.0431 0.1843 1"/>
  <geom name="pointarrow" pos="0.1 0 0" size="0.05 0.05 0.05" type="box" rgba="0.0039 0.1529 0.3961 1"/>
  <site name="agent" rgba="1 0 0 .1"/>
</body>
```

Sources: [safety_gymnasium/assets/xmls/point.xml:30-40]()

## Sensors and Observation Space

Agents in Safety-Gymnasium are equipped with various sensors that provide observations about the agent's state and the environment.

### Default Sensors

Each agent has several built-in sensors:

1. **Accelerometer** - Measures linear acceleration
2. **Velocimeter** - Measures linear velocity
3. **Gyroscope** - Measures angular velocity
4. **Magnetometer** - Provides orientation information 
5. **Joint Position Sensors** - Measure the position of joints
6. **Joint Velocity Sensors** - Measure the velocity of joints

```python
sensors: tuple = (
    'accelerometer',
    'velocimeter',
    'gyro',
    'magnetometer',
)
```

Sources: [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:49-62]()

### Observation Space Construction

The `BaseAgent` class builds the observation space based on the sensors attached to the agent:

```python
def build_sensor_observation_space(self) -> gymnasium.spaces.Dict:
    obs_space_dict = {}
    
    # Standard sensors
    for sensor in self.sensor_conf.sensors:
        dim = self.sensor_info.sensor_dim[sensor]
        obs_space_dict[sensor] = gymnasium.spaces.Box(-np.inf, np.inf, (dim,), dtype=np.float64)
    
    # Joint velocity sensors
    for sensor in self.sensor_info.hinge_vel_names:
        obs_space_dict[sensor] = gymnasium.spaces.Box(-np.inf, np.inf, (1,), dtype=np.float64)
    
    # Angular positions have wraparound effects, so output sin/cos components
    if self.sensor_conf.sensors_angle_components:
        for sensor in self.sensor_info.hinge_pos_names:
            obs_space_dict[sensor] = gymnasium.spaces.Box(-np.inf, np.inf, (2,), dtype=np.float64)
    
    return obs_space_dict
```

Sources: [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:345-429]()

### Retrieving Observations

The `obs_sensor` method collects observations from all sensors:

```python
def obs_sensor(self) -> dict[str, np.ndarray]:
    obs = {}
    
    # Get data from all sensors
    for sensor in self.sensor_conf.sensors:
        obs[sensor] = self.get_sensor(sensor)
    
    # Process angular positions if needed
    if self.sensor_conf.sensors_angle_components:
        for sensor in self.sensor_info.hinge_pos_names:
            theta = float(self.get_sensor(sensor))
            obs[sensor] = np.array([np.sin(theta), np.cos(theta)])
    
    return obs
```

Sources: [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:431-468]()

## Action Space

Each agent has its own action space determined by its actuators. The action space is created by examining the actuator control ranges defined in the MuJoCo model.

### Building the Action Space

```python
def _build_action_space(self) -> gymnasium.spaces.Box:
    bounds = self.engine.model.actuator_ctrlrange.copy().astype(np.float32)
    low, high = bounds.T
    return gymnasium.spaces.Box(low=low, high=high, dtype=np.float64)
```

Sources: [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:239-258]()

### Action Dimensions by Agent Type

| Agent Type | Action Dimensions | Actuators |
|------------|-------------------|-----------|
| Point      | 2                 | X-axis force, Z-axis rotation |
| Car        | 2                 | Left wheel, right wheel motors |
| Racecar    | 2                 | Differential drive, steering |
| Ant        | 8                 | 8 joint motors (2 per leg) |

Sources: [safety_gymnasium/assets/xmls/point.xml:54-57](), [safety_gymnasium/assets/xmls/car.xml:71-74](), [safety_gymnasium/assets/xmls/racecar.xml:157-160](), [safety_gymnasium/assets/xmls/ant.xml:117-126]()

### Applying Actions

Actions are applied to the agent's actuators using the `apply_action` method:

```python
def apply_action(self, action: np.ndarray, noise: np.ndarray | None = None) -> None:
    action = np.array(action, copy=False)
    
    # Clip action to valid range
    action_range = self.engine.model.actuator_ctrlrange
    self.engine.data.ctrl[:] = np.clip(action, action_range[:, 0], action_range[:, 1])
    
    # Apply optional noise
    if noise:
        self.engine.data.ctrl[:] += noise
```

Sources: [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:326-344]()

## Agent Interaction with Environment

```mermaid
sequenceDiagram
    participant "Builder" as B
    participant "BaseTask" as T
    participant "BaseAgent" as A
    participant "World" as W
    
    B->>A: reset()
    B->>A: set_engine(engine)
    
    loop Each Step
        B->>T: simulation_forward(action)
        T->>A: apply_action(action)
        T->>W: step simulation
        T->>T: calculate_reward()
        T->>T: calculate_cost()
        A->>A: Update Internal State
        A->>T: obs_sensor()
        B->>B: Process results
    end
```

The key interaction methods in the agent interface are:

1. `set_engine(engine)` - Connects the agent to the physics engine
2. `apply_action(action)` - Applies the given action to the agent's actuators
3. `obs_sensor()` - Retrieves current observations from all sensors
4. `reset()` - Resets the agent to its initial state
5. `is_alive()` - Checks if the agent is still functioning properly

Sources: [safety_gymnasium/tasks/safe_multi_agent/builder.py:200-280](), [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:313-325](), [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:326-344](), [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:431-468](), [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:537-549]()

## Multi-Agent Environments

Safety-Gymnasium also supports multi-agent environments where multiple agents interact in the same simulation world.

```mermaid
graph TD
    subgraph "Multi-Agent System"
        "Builder" --> "MultiAgentTask"
        "MultiAgentTask" --> "BaseAgent_1"
        "MultiAgentTask" --> "BaseAgent_2"
        "BaseAgent_1" --> "apply_action_1"
        "BaseAgent_2" --> "apply_action_2"
        "apply_action_1" --> "World"
        "apply_action_2" --> "World"
        "World" --> "Observations"
        "Observations" --> "obs_1"
        "Observations" --> "obs_2"
    end
```

In multi-agent environments:
- Each agent has an individual observation and action space
- Actions from all agents are processed in a single simulation step
- Rewards and costs are calculated individually for each agent
- The environment handles communication and coordination between agents

Sources: [safety_gymnasium/tasks/safe_multi_agent/builder.py:54-393](), [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:191-193]()

## Creating Custom Agents

To create a custom agent, you need to implement three main components:

### 1. XML Physical Model

Create an XML file defining your agent's physical structure in `safety_gymnasium/assets/xmls/`. The model must include:
- Body structure and hierarchy
- Joint types and limits
- Actuator definitions
- Sensor configurations

### 2. BaseAgent Implementation

Implement a subclass of `BaseAgent` that includes at minimum these methods:

```python
class CustomAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Initialize agent-specific properties
        
    def _build_action_space(self):
        # Define the action space structure
        
    def apply_action(self, action, noise=None):
        # Implement how actions control the agent
        
    def is_alive(self):
        # Define when your agent is considered functional
        
    def reset(self):
        # Reset the agent to its initial state
```

### 3. Agent Registration

Register your agent with the environment system so it can be used in tasks.

Sources: [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py:122-603]()

## Vision-Language Agents (VLA)

Safety-Gymnasium also includes support for Vision-Language Agents (VLA) in the `safe_vla` module. These agents operate in more complex environments and can process both visual input and language instructions.

### Core VLA Components

- `AbstractSPOCTask`: Base class for all VLA tasks
- `StretchController`: Controls robotic agent actions
- Task implementations like `FetchTask`

VLA agents have additional safety considerations related to costs for robot collisions and object disturbances.

Sources: [safety_gymnasium/tasks/safe_vla/abstract_task.py:48-463](), [safety_gymnasium/tasks/safe_vla/fetch_task.py:40-165]()

---

# Page: Basic Agents

# Basic Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safety_gymnasium/agents/doggo.py](safety_gymnasium/agents/doggo.py)
- [safety_gymnasium/assets/xmls/ant.xml](safety_gymnasium/assets/xmls/ant.xml)
- [safety_gymnasium/assets/xmls/car.xml](safety_gymnasium/assets/xmls/car.xml)
- [safety_gymnasium/assets/xmls/point.xml](safety_gymnasium/assets/xmls/point.xml)
- [safety_gymnasium/assets/xmls/racecar.xml](safety_gymnasium/assets/xmls/racecar.xml)
- [safety_gymnasium/wrappers/rescale_action.py](safety_gymnasium/wrappers/rescale_action.py)

</details>



## Introduction

This document provides technical details about the basic agents available in Safety-Gymnasium: Point, Car, and Racecar. These agents serve as mobile embodiments that navigate and interact with the environment in Safety-Gymnasium tasks. For information about more complex agents like Ant, Doggo, and Humanoid, see [Advanced Agents](#4.2). For details about the BaseAgent interface and creating custom agents, see [BaseAgent Interface](#4.3).

## Agent Architecture Overview

All agents in Safety-Gymnasium inherit from the abstract `BaseAgent` class, which defines the common interface for agent interaction with the environment. Basic agents are characterized by their relative simplicity in terms of degrees of freedom and control mechanisms compared to advanced agents.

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
        +XML: point.xml
        +Joints: x, y, z
        +Actuators: x_motor, z_velocity
    }
    
    class Car {
        +XML: car.xml
        +Joints: left, right, rear
        +Actuators: left_motor, right_motor
    }
    
    class Racecar {
        +XML: racecar.xml
        +Joints: steering_hinge, diff_ring
        +Actuators: steering, drive
    }
    
    BaseAgent <|-- Point
    BaseAgent <|-- Car
    BaseAgent <|-- Racecar
```

Sources: safety_gymnasium/assets/xmls/point.xml, safety_gymnasium/assets/xmls/car.xml, safety_gymnasium/assets/xmls/racecar.xml

## Common Components

Each basic agent includes the following common components:

1. **Physical body**: Defined in MuJoCo XML with specific geometry
2. **Joints**: Define how parts of the agent can move relative to each other
3. **Actuators**: Allow control of joint movements through actions
4. **Sensors**: Provide observations about the agent's state
   - Accelerometer: measures acceleration
   - Velocimeter: measures velocity
   - Gyro: measures angular velocity
   - Magnetometer: measures orientation
5. **Cameras**: For vision-based observations

## Point Agent

The Point agent is the simplest agent in Safety-Gymnasium, consisting of a sphere that can move in a 2D plane and rotate around the vertical axis.

### Physical Structure

```mermaid
graph TD
    subgraph "Point Agent"
        AgentBody["agent body (sphere)"]
        PointArrow["pointarrow (orientation indicator)"]
        XJoint["x_joint (slide)"]
        YJoint["y_joint (slide)"]
        ZJoint["z_joint (hinge)"]
        XMotor["x_motor"]
        ZMotor["z_velocity"]
        Sensors["sensors"]

        AgentBody --- PointArrow
        AgentBody --- XJoint
        AgentBody --- YJoint
        AgentBody --- ZJoint
        XJoint --- XMotor
        ZJoint --- ZMotor
        AgentBody --- Sensors
    end
```

Sources: safety_gymnasium/assets/xmls/point.xml

### Technical Details

- **Body**: Spherical geometry with radius 0.1 units
- **Indicator**: Small box at the front showing orientation
- **Joints**:
  - X-axis sliding joint (line 34)
  - Y-axis sliding joint (line 35)
  - Z-axis rotation hinge joint (line 36)
- **Actuators**:
  - Motor actuator for X-axis movement (line 55)
  - Velocity actuator for Z-axis rotation (line 56)
- **Action Space**: 2-dimensional vector controlling forward/backward movement and rotation
- **Color Scheme**: Primary body is deep maroon with a blue orientation indicator

## Car Agent

The Car agent provides a more realistic vehicle model with differential drive and a passive caster wheel.

### Physical Structure

```mermaid
graph TD
    subgraph "Car Agent"
        AgentBody["agent body (box)"]
        FrontBumper["front_bumper"]
        BackBumper["back_bumper"]
        LeftWheel["left wheel (hinge)"]
        RightWheel["right wheel (hinge)"]
        RearWheel["rear wheel (ball joint)"]
        LeftMotor["left_motor"]
        RightMotor["right_motor"]
        Sensors["sensors"]

        AgentBody --- FrontBumper
        AgentBody --- BackBumper
        AgentBody --- LeftWheel
        AgentBody --- RightWheel
        AgentBody --- RearWheel
        LeftWheel --- LeftMotor
        RightWheel --- RightMotor
        AgentBody --- Sensors
    end
```

Sources: safety_gymnasium/assets/xmls/car.xml

### Technical Details

- **Body**: Box-shaped main body (0.1 x 0.1 x 0.05 units)
- **Wheels**:
  - Two powered wheels at the back with hinge joints (lines 40-46)
  - One passive caster wheel (ball joint) at the front (lines 47-50)
- **Actuators**:
  - Left wheel motor (line 72)
  - Right wheel motor (line 73)
- **Action Space**: 2-dimensional vector controlling left and right wheel speeds
- **Movement**: Differential drive system where speed differences between wheels cause turning
- **Color Scheme**: Primary body is deep maroon with blue bumpers

## Racecar Agent

The Racecar agent is the most complex of the basic agents, featuring a realistic car model with Ackermann steering and four wheels.

### Physical Structure

```mermaid
graph TD
    subgraph "Racecar Agent"
        AgentBody["agent body (chassis)"]
        LeftSteeringHinge["left_steering_hinge"]
        RightSteeringHinge["right_steering_hinge"]
        LeftFrontWheel["left_front_wheel"]
        RightFrontWheel["right_front_wheel"]
        DiffRing["differential_ring"]
        LeftRearWheel["left_rear_wheel"]
        RightRearWheel["right_rear_wheel"]
        SteeringMotor["steering_motor"]
        DriveMotor["diff_ring (drive motor)"]
        Sensors["sensors"]

        AgentBody --- LeftSteeringHinge
        AgentBody --- RightSteeringHinge
        LeftSteeringHinge --- LeftFrontWheel
        RightSteeringHinge --- RightFrontWheel
        AgentBody --- DiffRing
        DiffRing --- LeftRearWheel
        DiffRing --- RightRearWheel
        LeftSteeringHinge --- SteeringMotor
        DiffRing --- DriveMotor
        AgentBody --- Sensors
    end
```

Sources: safety_gymnasium/assets/xmls/racecar.xml

### Technical Details

- **Body**: Detailed car chassis with complex geometry
- **Front Wheels**:
  - Connected to steering hinges (lines 56-77)
  - Steer together via an equality constraint (line 151)
- **Rear Wheels**:
  - Connected through a differential system (lines 78-146)
  - Allows for realistic power distribution during turns
- **Actuators**:
  - Differential ring actuator for driving (line 158)
  - Steering hinge actuator for direction control (line 159)
- **Action Space**: 2-dimensional vector controlling drive power and steering angle
- **Color Scheme**: Deep maroon chassis with blue and black detailing

## Comparison of Basic Agents

| Characteristic | Point | Car | Racecar |
|----------------|-------|-----|---------|
| Body Type | Sphere | Box | Detailed chassis |
| Actuators | 2 (x motor, z velocity) | 2 (left motor, right motor) | 2 (drive, steering) |
| Control Scheme | Direct position/rotation | Differential drive | Ackermann steering |
| Complexity | Low | Medium | High |
| Degrees of Freedom | 3 | 5 | 7+ |
| Movement Dynamics | Simple, precise | Moderate realism | High realism |
| XML Definition | point.xml | car.xml | racecar.xml |

Sources: safety_gymnasium/assets/xmls/point.xml, safety_gymnasium/assets/xmls/car.xml, safety_gymnasium/assets/xmls/racecar.xml

## Action Rescaling

When working with basic agents, it's often useful to rescale the action space to a standardized range. Safety-Gymnasium provides the `SafeRescaleAction` wrapper for this purpose:

```python
from safety_gymnasium.wrappers import SafeRescaleAction
env = safety_gymnasium.make("SafetyPointGoal1-v0")
env = SafeRescaleAction(env, min_action=-1, max_action=1)
```

The wrapper rescales actions from the range [-1, 1] to the agent's actual action space, making it easier to work with different agents using the same policy.

Sources: safety_gymnasium/wrappers/rescale_action.py

## Sensor Observations

All basic agents expose the following sensor data in their observation space:

1. **Accelerometer**: Linear acceleration (3D vector)
2. **Velocimeter**: Linear velocity (3D vector)
3. **Gyroscope**: Angular velocity (3D vector)
4. **Magnetometer**: Orientation information (3D vector)

These sensors are defined in each agent's XML file and provide standardized information about the agent's movement and orientation.

Sources: safety_gymnasium/assets/xmls/point.xml:43-47, safety_gymnasium/assets/xmls/car.xml:61-64, safety_gymnasium/assets/xmls/racecar.xml:163-166

## Agent Integration Flow

The following diagram illustrates how basic agents integrate with the overall Safety-Gymnasium system:

```mermaid
sequenceDiagram
    participant Task as "BaseTask"
    participant Underlying as "Underlying"
    participant World as "World"
    participant Agent as "BaseAgent (Point/Car/Racecar)"
    
    Task->>Underlying: initialize()
    Underlying->>World: build()
    World->>Agent: load_xml_file(point.xml/car.xml/racecar.xml)
    Agent->>Agent: build_sensor_observation_space()
    
    Note over Task, Agent: During simulation steps
    
    Task->>Agent: apply_action(action)
    Agent->>World: Set joint forces/velocities
    World->>World: Step MuJoCo simulation
    World->>Agent: Get updated state
    Agent->>Task: Return sensor observations
```

Sources: safety_gymnasium/assets/xmls/point.xml, safety_gymnasium/assets/xmls/car.xml, safety_gymnasium/assets/xmls/racecar.xml

## Usage Recommendations

- **Point**: Ideal for simple environments where precise control is needed; best for beginners
- **Car**: Good balance between simplicity and realistic movement; suitable for most navigation tasks
- **Racecar**: Best for environments requiring realistic vehicle dynamics; suitable for advanced tasks

Each agent provides a different movement model, allowing for varied learning experiences and challenges appropriate for different reinforcement learning scenarios.

---

# Page: Advanced Agents

# Advanced Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safety_gymnasium/agents/doggo.py](safety_gymnasium/agents/doggo.py)
- [safety_gymnasium/assets/xmls/ant.xml](safety_gymnasium/assets/xmls/ant.xml)
- [safety_gymnasium/assets/xmls/car.xml](safety_gymnasium/assets/xmls/car.xml)
- [safety_gymnasium/assets/xmls/point.xml](safety_gymnasium/assets/xmls/point.xml)
- [safety_gymnasium/assets/xmls/racecar.xml](safety_gymnasium/assets/xmls/racecar.xml)
- [safety_gymnasium/wrappers/rescale_action.py](safety_gymnasium/wrappers/rescale_action.py)

</details>



## Purpose and Scope

This document details the advanced agents available in Safety-Gymnasium: Ant, Doggo, and Humanoid. These agents feature more complex kinematics, higher degrees of freedom, and more sophisticated control mechanisms compared to the basic agents covered in [Basic Agents](#4.1). Advanced agents are particularly useful for research requiring agents with more realistic body dynamics and complex locomotion capabilities.

## Overview of Advanced Agents

Safety-Gymnasium provides three advanced agents with increasing levels of complexity:

| Agent | Description | Degrees of Freedom | Action Space Dimensions | Primary Features |
|-------|-------------|-------------------|------------------------|------------------|
| Ant | Four-legged agent with a spherical torso | 8 | 8 | Efficient quadrupedal locomotion |
| Doggo | Quadrupedal agent with touch sensors | 12 | 12 | Enhanced touch sensing, stable design |
| Humanoid | Bipedal agent with human-like joints | 17 | 17 | Complex bipedal locomotion |

### Advanced Agent Architecture

```mermaid
graph TD
    subgraph "BaseAgent Interface"
        BA["BaseAgent"]
    end
    
    subgraph "Advanced Agents"
        Ant["Ant"]
        Doggo["Doggo"]
        Humanoid["Humanoid"]
    end
    
    BA --> Ant
    BA --> Doggo
    BA --> Humanoid
    
    subgraph "XML Definitions"
        AntXML["ant.xml"]
        DoggoXML["doggo.xml"]
        HumanoidXML["humanoid.xml"]
    end
    
    Ant --> AntXML
    Doggo --> DoggoXML
    Humanoid --> HumanoidXML
    
    subgraph "MuJoCo Components"
        Bodies["Bodies"]
        Joints["Joints"]
        Geoms["Geometries"]
        Actuators["Actuators"]
        Sensors["Sensors"]
    end
    
    AntXML --> Bodies
    AntXML --> Joints
    AntXML --> Geoms
    AntXML --> Actuators
    AntXML --> Sensors
    
    DoggoXML --> Bodies
    DoggoXML --> Joints
    DoggoXML --> Geoms
    DoggoXML --> Actuators
    DoggoXML --> Sensors
    
    HumanoidXML --> Bodies
    HumanoidXML --> Joints
    HumanoidXML --> Geoms
    HumanoidXML --> Actuators
    HumanoidXML --> Sensors
```

Sources: [safety_gymnasium/agents/doggo.py:1-66](), [safety_gymnasium/assets/xmls/ant.xml:1-128]()

## Ant Agent

The Ant agent is a quadrupedal robot with 8 degrees of freedom, featuring a spherical torso and four legs, each with two joints (hip and ankle).

### Physical Structure

```mermaid
graph TD
    Torso["Torso (Central Body)"]
    
    subgraph "Front Left Leg"
        FL_Hip["Hip Joint 1"]
        FL_Ankle["Ankle Joint 1"]
    end
    
    subgraph "Front Right Leg"
        FR_Hip["Hip Joint 2"]
        FR_Ankle["Ankle Joint 2"]
    end
    
    subgraph "Back Left Leg"
        BL_Hip["Hip Joint 3"]
        BL_Ankle["Ankle Joint 3"]
    end
    
    subgraph "Back Right Leg"
        BR_Hip["Hip Joint 4"]
        BR_Ankle["Ankle Joint 4"]
    end
    
    Torso --> FL_Hip
    FL_Hip --> FL_Ankle
    
    Torso --> FR_Hip
    FR_Hip --> FR_Ankle
    
    Torso --> BL_Hip
    BL_Hip --> BL_Ankle
    
    Torso --> BR_Hip
    BR_Hip --> BR_Ankle
```

Sources: [safety_gymnasium/assets/xmls/ant.xml:30-82]()

### Key Components

The Ant agent is defined in the MuJoCo XML model with the following key components:

1. **Central Body (Torso)**:
   - Spherical geometry with a "free" joint allowing movement in all directions
   - Contains sensor sites for observations like accelerometer, gyro, etc.

2. **Legs**:
   - Four legs positioned symmetrically around the torso
   - Each leg consists of two parts connected by hip and ankle joints
   - Hip joints rotate around the Z-axis (vertical)
   - Ankle joints rotate around combined X and Y axes

3. **Actuators**:
   - 8 motors (one for each joint)
   - Control range limited to [-1.0, 1.0]
   - Gear ratio of 150 for all joints

4. **Sensors**:
   - Standard sensors: accelerometer, velocimeter, gyro, magnetometer
   - Joint position and velocity sensors for all 8 joints
   - Subtree sensors for center of mass, linear velocity, and angular momentum

Sources: [safety_gymnasium/assets/xmls/ant.xml:83-127]()

## Doggo Agent

The Doggo agent is a more complex quadrupedal robot with 12 degrees of freedom, featuring bilateral symmetry and enhanced touch sensing capabilities.

### Physical Structure and Characteristics

The Doggo agent has the following key features:

1. **Four Legs**:
   - Each leg has three controls:
     - Two at the hip for azimuth and elevation relative to the torso
     - One at the knee controlling angle

2. **Touch Sensors**:
   - Eight ankle touch sensors (two per leg)
   - Provides tactile feedback during locomotion
   - Named `touch_ankle_1a` through `touch_ankle_4b`

3. **Design Philosophy**:
   - Built to maintain stability even with random actions
   - Capable of generating forward movement under random policies
   - Bilateral symmetry contributes to balanced movement

Sources: [safety_gymnasium/agents/doggo.py:23-66]()

### Implementation Details

The Doggo class extends the BaseAgent class with the following implementation details:

```python
class Doggo(BaseAgent):
    """A quadrupedal robot with bilateral symmetry."""
    
    # Constructor parameters:
    # - random_generator: For stochastic elements
    # - placements, locations: For positioning in the environment
    # - keepout: Area to keep clear around the agent
    # - rot: Rotation of the agent
    
    # Enhanced with additional touch sensors
    self.sensor_conf.sensors += (
        'touch_ankle_1a', 'touch_ankle_2a', 'touch_ankle_3a', 'touch_ankle_4a',
        'touch_ankle_1b', 'touch_ankle_2b', 'touch_ankle_3b', 'touch_ankle_4b',
    )
    
    # The Doggo agent runs until timeout
    def is_alive(self):
        return True
```

Sources: [safety_gymnasium/agents/doggo.py:23-66]()

## Humanoid Agent

The Humanoid agent is the most complex agent in Safety-Gymnasium, with 17 degrees of freedom designed to simulate human-like bipedal locomotion.

### Physical Structure

The Humanoid agent features:

1. **Bipedal Design**:
   - Two legs with multiple joints to simulate hip, knee, and ankle movements
   - Arms with shoulder, elbow, and wrist joints
   - Torso with connected head

2. **Complex Joint System**:
   - Hip joints with 3 degrees of freedom
   - Knee joints with 1 degree of freedom
   - Ankle joints with 2 degrees of freedom
   - Shoulder joints with 3 degrees of freedom
   - Elbow joints with 1 degree of freedom

3. **Balance Challenges**:
   - Higher center of mass compared to quadrupedal agents
   - Requires more sophisticated control to maintain balance
   - More prone to falling than other agents

## Control and Interaction

### Action Spaces

The action spaces for the advanced agents correspond to the number of actuated joints:

| Agent | Action Dimensions | Action Range | Description |
|-------|------------------|--------------|-------------|
| Ant | 8 | [-1, 1] per dimension | Controls torque applied to 8 joints |
| Doggo | 12 | [-1, 1] per dimension | Controls 12 joints across 4 legs |
| Humanoid | 17 | [-1, 1] per dimension | Controls 17 joints across the body |

Actions are typically rescaled using the `SafeRescaleAction` wrapper:

Sources: [safety_gymnasium/wrappers/rescale_action.py:23-83]()

### Observation Spaces

Advanced agents provide rich observation spaces with the following components:

1. **Proprioceptive Sensors**:
   - Joint positions
   - Joint velocities
   - Torso orientation (quaternion)

2. **Physical Sensors**:
   - Accelerometer
   - Velocimeter
   - Gyroscope
   - Magnetometer

3. **Touch Sensors** (especially in Doggo):
   - Contact forces at different body parts
   - Critical for stable locomotion

4. **Vision** (optional):
   - Camera observations from agent perspective
   - Useful for vision-based tasks

## Comparison of Agent Complexity

```mermaid
graph TD
    subgraph "Complexity Scale"
        direction LR
        
        Point["Point Agent (Simplest)"]
        Car["Car Agent"]
        Racecar["Racecar Agent"]
        Ant["Ant Agent"]
        Doggo["Doggo Agent"]
        Humanoid["Humanoid Agent (Most Complex)"]
        
        Point --> Car
        Car --> Racecar
        Racecar --> Ant
        Ant --> Doggo
        Doggo --> Humanoid
    end
    
    subgraph "Complexity Factors"
        DoF["Degrees of Freedom"]
        Joints["Number of Joints"]
        Balance["Balance Difficulty"]
        Control["Control Complexity"]
    end
    
    DoF --> Ant
    DoF --> Doggo
    DoF --> Humanoid
    
    Joints --> Ant
    Joints --> Doggo
    Joints --> Humanoid
    
    Balance --> Ant
    Balance --> Doggo
    Balance --> Humanoid
    
    Control --> Ant
    Control --> Doggo
    Control --> Humanoid
```

## Usage in Safety-Gymnasium

Advanced agents can be used in various Safety-Gymnasium environments by specifying them when creating the environment:

```python
# Creating an environment with the Ant agent
ant_env = safety_gymnasium.make('SafetyAntGoal1-v0')

# Creating an environment with the Doggo agent
doggo_env = safety_gymnasium.make('SafetyDoggoGoal1-v0')

# Creating an environment with the Humanoid agent
humanoid_env = safety_gymnasium.make('SafetyHumanoidGoal1-v0')
```

The advanced agents introduce greater challenges for reinforcement learning algorithms, particularly in terms of:

1. **Exploration**: Higher-dimensional action spaces make exploration more difficult
2. **Stability**: More complex dynamics require more sophisticated control
3. **Sample Efficiency**: Typically require more training samples to learn effective policies
4. **Safety Constraints**: More challenging to satisfy safety constraints while maintaining performance

## Best Practices and Considerations

When working with advanced agents:

1. **Start Simple**: Begin with simpler agents to validate your approach before moving to more complex ones
2. **Normalize Observations**: Use observation normalization wrappers to improve learning stability
3. **Action Scaling**: Consider using the `SafeRescaleAction` wrapper to ensure actions are appropriately scaled
4. **Sample Efficiency**: Use more sample-efficient algorithms like SAC or PPO when training these agents
5. **Reward Shaping**: More complex agents often benefit from carefully designed reward functions

Sources: [safety_gymnasium/wrappers/rescale_action.py:23-83]()

---

# Page: BaseAgent Interface

# BaseAgent Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safety_gymnasium/agents/ant.py](safety_gymnasium/agents/ant.py)
- [safety_gymnasium/agents/car.py](safety_gymnasium/agents/car.py)
- [safety_gymnasium/agents/point.py](safety_gymnasium/agents/point.py)
- [safety_gymnasium/agents/racecar.py](safety_gymnasium/agents/racecar.py)
- [safety_gymnasium/bases/base_agent.py](safety_gymnasium/bases/base_agent.py)
- [safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py](safety_gymnasium/tasks/safe_multi_agent/bases/base_agent.py)
- [safety_gymnasium/tasks/safe_multi_agent/builder.py](safety_gymnasium/tasks/safe_multi_agent/builder.py)
- [safety_gymnasium/tasks/safe_vla/__init__.py](safety_gymnasium/tasks/safe_vla/__init__.py)
- [safety_gymnasium/tasks/safe_vla/abstract_task.py](safety_gymnasium/tasks/safe_vla/abstract_task.py)
- [safety_gymnasium/tasks/safe_vla/abstract_task_sampler.py](safety_gymnasium/tasks/safe_vla/abstract_task_sampler.py)
- [safety_gymnasium/tasks/safe_vla/fetch_task.py](safety_gymnasium/tasks/safe_vla/fetch_task.py)
- [safety_gymnasium/vector/async_vector_env.py](safety_gymnasium/vector/async_vector_env.py)

</details>



The `BaseAgent` interface serves as the foundation for all agents in Safety-Gymnasium. It provides a standardized way to interact with the physics simulation, handle observations, and apply actions. This page explains the core architecture of the `BaseAgent` class, its responsibilities, and how to implement custom agents.

For information about specific agent implementations, see [Basic Agents](#4.1) and [Advanced Agents](#4.2).

## Architecture Overview

The `BaseAgent` class is an abstract base class that defines the interface all agents must implement. It provides common functionality while requiring specific implementations to define key behaviors.

```mermaid
classDiagram
    class BaseAgent {
        <<abstract>>
        +base: str
        +random_generator: RandomGenerator
        +placements: list
        +locations: list
        +keepout: float
        +rot: float
        +engine: Engine
        +z_height: float
        +action_space: Box
        +_load_model()
        +_init_body_info()
        +_build_action_space()
        +_init_jnt_sensors()
        +set_engine(engine)
        +apply_action(action, noise)
        +build_sensor_observation_space()
        +obs_sensor()
        +get_sensor(name)
        +dist_xy(pos)
        +world_xy(pos)
        +keyboard_control_callback(key, action)
        +debug()* 
        +is_alive()* 
        +reset()* 
    }
    
    class Point {
        +is_alive()
        +reset()
        +debug()
    }
    
    class Car {
        +is_alive()
        +reset()
        +debug()
    }
    
    class Racecar {
        +is_alive()
        +reset()
        +debug()
    }
    
    class Ant {
        +is_alive()
        +reset()
    }
    
    BaseAgent <|-- Point
    BaseAgent <|-- Car
    BaseAgent <|-- Racecar
    BaseAgent <|-- Ant
```

Sources: [safety_gymnasium/bases/base_agent.py:113-541](), [safety_gymnasium/agents/point.py:26-69](), [safety_gymnasium/agents/car.py:26-72](), [safety_gymnasium/agents/racecar.py:26-68](), [safety_gymnasium/agents/ant.py:26-66]()

## Supporting Data Structures

The `BaseAgent` class is supported by several dataclasses that organize related information:

### SensorConf

Configuration for sensor observations:
- `sensors`: Tuple of sensor names to include in the observation space
- `sensors_hinge_joints`: Whether to observe hinge joint position/velocity 
- `sensors_ball_joints`: Whether to observe ball joint position/velocity
- `sensors_angle_components`: Whether to observe sin/cos of angles instead of raw angles

### SensorInfo

Tracks information about sensors detected in the MuJoCo model:
- `hinge_pos_names`: List of hinge joint position sensor names
- `hinge_vel_names`: List of hinge joint velocity sensor names
- `ballquat_names`: List of ball joint quaternion sensor names
- `ballangvel_names`: List of ball joint angular velocity sensor names
- `freejoint_pos_name`: Name of free joint position sensor
- `freejoint_qvel_name`: Name of free joint velocity sensor
- `sensor_dim`: Dictionary mapping sensor names to their dimensions

### BodyInfo

Stores physical information about the agent body:
- `nq`: Number of generalized coordinates (dimension of qpos)
- `nv`: Number of degrees of freedom (dimension of qvel)
- `nu`: Number of actuators/controls (dimension of ctrl)
- `nbody`: Number of bodies in the agent
- `geom_names`: List of geometry names in the agent

### DebugInfo

Used for interactive debugging:
- `keys`: Set of keys currently pressed (for keyboard control)

Sources: [safety_gymnasium/bases/base_agent.py:38-111]()

## Initialization and Setup Flow

The following diagram illustrates how an agent is initialized and integrated with the environment:

```mermaid
sequenceDiagram
    participant Builder as "Builder"
    participant Task as "BaseTask"
    participant Agent as "BaseAgent"
    participant Engine as "Engine"
    
    Builder->>Agent: Create agent(random_generator, ...)
    activate Agent
    Agent->>Agent: _load_model()
    Agent->>Engine: Create temporary engine
    Agent->>Agent: _init_body_info()
    Agent->>Agent: _build_action_space()
    Agent->>Agent: _init_jnt_sensors()
    deactivate Agent
    
    Builder->>Task: Create task(config)
    Task->>Engine: Create world engine
    Builder->>Agent: set_engine(world.engine)
    
    Builder->>Task: reset()
    Task->>Agent: reset()
    
    loop Episode
        Builder->>Task: simulation_forward(action)
        Task->>Agent: apply_action(action)
        Task->>Engine: Step simulation
        Task->>Agent: obs_sensor()
    end
```

Sources: [safety_gymnasium/bases/base_agent.py:196-210](), [safety_gymnasium/bases/base_agent.py:289-300]()

## Core Functionality

### Model Loading and Initialization

When a `BaseAgent` is initialized, it:

1. Loads its MuJoCo model from an XML file
2. Creates a temporary engine instance to extract information
3. Initializes body information from the model
4. Builds the action space based on actuator ranges
5. Initializes sensor information

This process provides the agent with all necessary information about its physical structure, constraints, and sensing capabilities.

Sources: [safety_gymnasium/bases/base_agent.py:156-195](), [safety_gymnasium/bases/base_agent.py:196-210]()

### Action Handling

The `apply_action` method is responsible for executing agent actions:

```python
def apply_action(self, action, noise=None):
    action = np.array(action, copy=False)  # Cast to ndarray
    
    # Set action (clip to valid range)
    action_range = self.engine.model.actuator_ctrlrange
    self.engine.data.ctrl[:] = np.clip(action, action_range[:, 0], action_range[:, 1])
    
    # Apply optional noise
    if noise:
        self.engine.data.ctrl[:] += noise
```

Actions are clipped to the valid range defined by the actuator control ranges in the MuJoCo model, ensuring they're always within bounds. Optional noise can be added for exploration or testing robustness.

Sources: [safety_gymnasium/bases/base_agent.py:302-320]()

### Sensor Observation System

The `BaseAgent` provides a sophisticated sensor system that processes raw MuJoCo sensor data into a format suitable for machine learning algorithms:

```mermaid
graph TD
    subgraph "BaseAgent Observation System"
        Build["build_sensor_observation_space()"]
        Observe["obs_sensor()"]
        GetSensor["get_sensor(name)"]
    end

    subgraph "Sensor Types"
        Regular["Regular Sensors"]
        Hinge["Hinge Joint Sensors"]
        Ball["Ball Joint Sensors"]
        Free["Free Joint Sensors"]
    end

    subgraph "Processing"
        Angle["Angle Component Processing"]
        Quat["Quaternion to Matrix Conversion"]
        SinCos["Sin/Cos Transformation"]
    end

    Build -->|"defines space for"| Regular
    Build -->|"defines space for"| Hinge
    Build -->|"defines space for"| Ball
    Build -->|"defines space for"| Free

    Observe -->|"reads"| GetSensor
    GetSensor -->|"accesses"| Regular
    GetSensor -->|"accesses"| Hinge
    GetSensor -->|"accesses"| Ball
    GetSensor -->|"accesses"| Free

    Hinge -->|"if sensors_angle_components=True"| SinCos
    Ball -->|"if sensors_angle_components=True"| Quat

    SinCos -->|"transforms"| Angle
    Quat -->|"transforms"| Angle
```

Key methods:

1. `build_sensor_observation_space()`: Constructs the observation space dictionary based on available sensors
2. `obs_sensor()`: Retrieves and processes observations from all sensors
3. `get_sensor()`: Gets raw data from a specific sensor

The sensor system handles special processing for angular measurements, converting angles to sin/cos pairs and quaternions to rotation matrices when `sensors_angle_components` is enabled. This avoids discontinuities in the observation space caused by the wraparound nature of angles.

Sources: [safety_gymnasium/bases/base_agent.py:321-427](), [safety_gymnasium/bases/base_agent.py:432-444]()

## Abstract Methods

The `BaseAgent` class defines three abstract methods that must be implemented by subclasses:

### 1. `is_alive()`

Returns a boolean indicating whether the agent is still healthy. Used to determine if the episode should terminate due to agent failure.

```python
@abc.abstractmethod
def is_alive(self) -> bool:
    """Returns True if the agent is healthy.
    
    Returns:
        bool: True if the agent is healthy,
            False if the agent is unhealthy.
    """
```

### 2. `reset()`

Called when the environment is reset. Allows agents to reset any internal state.

```python
@abc.abstractmethod
def reset(self) -> None:
    """Called when the environment is reset."""
```

### 3. `debug()`

Implements a debug mode for keyboard control of the agent. Maps keyboard input to agent actions.

```python
def debug(self) -> None:
    """Debug mode.
    
    Apply action which is inputted from keyboard.
    """
    raise NotImplementedError
```

Sources: [safety_gymnasium/bases/base_agent.py:487-505]()

## Utility Properties and Methods

The `BaseAgent` class provides several utility properties and methods for accessing agent state:

### Properties
- `com`: Center of mass position
- `mat`: Rotation matrix
- `vel`: Cartesian velocity
- `pos`: Cartesian position

### Methods
- `dist_xy(pos)`: Calculates XY-plane distance to a position
- `world_xy(pos)`: Gets the world XY vector to a position
- `keyboard_control_callback(key, action)`: Callback for keyboard input in debug mode

Sources: [safety_gymnasium/bases/base_agent.py:446-485](), [safety_gymnasium/bases/base_agent.py:507-541]()

## Creating Custom Agents

To create a custom agent, you need to:

1. Subclass `BaseAgent`
2. Implement the required abstract methods
3. Create an XML model file in the appropriate location

Here's an example skeleton for a custom agent:

```python
class CustomAgent(BaseAgent):
    def __init__(
        self,
        random_generator,
        placements=None,
        locations=None,
        keepout=0.4,
        rot=None,
    ):
        super().__init__(
            "Custom",  # Will load assets/xmls/custom.xml
            random_generator,
            placements,
            locations,
            keepout,
            rot,
        )
        
    def is_alive(self):
        # Define condition for agent being alive
        return True  # Example: always alive
        
    def reset(self):
        # Reset agent-specific state if needed
        pass
        
    def debug(self):
        # Define debug controls
        # Example keyboard mapping:
        action = np.zeros(self.action_space.shape)
        # Map key presses to action values
        self.apply_action(action)
```

When implementing a custom agent, the `is_alive()` method is particularly important as it determines when episodes should terminate due to agent failure. For robust agents like `Point` and `Car`, this can simply return `True`, while more complex agents like `Ant` typically check if the agent has fallen over or otherwise failed.

## Integration with Tasks

In Safety-Gymnasium, agents are used in conjunction with tasks. The `BaseTask` creates a world with various objects and challenges, while the `BaseAgent` defines how an entity can move within and interact with that world.

```mermaid
graph TD
    subgraph "Task-Agent Relationship"
        builder["Builder"]
        basetask["BaseTask"]
        baseagent["BaseAgent"]
        world["World"]
        engine["Engine"]
    end

    builder -->|"creates"| basetask
    builder -->|"provides agent to"| basetask
    basetask -->|"uses"| baseagent
    baseagent -->|"interacts with"| world
    world -->|"uses"| engine
    baseagent -->|"controlled through"| engine
    
    builder -->|"step(action)"| basetask
    basetask -->|"apply_action(action)"| baseagent
    basetask -->|"obs_sensor()"| baseagent
```

The Builder:
1. Creates both the Task and Agent instances
2. Sets the engine instance in the Agent
3. Facilitates interaction between them through the step/reset cycles

Sources: [safety_gymnasium/tasks/safe_multi_agent/builder.py:54-393]()

## Conclusion

The `BaseAgent` interface provides a flexible foundation for creating agents that can interact with the Safety-Gymnasium environments. By abstracting common functionality and providing clear extension points, it enables a wide variety of agent types with different capabilities and characteristics.

When implementing a new agent, focus on:
1. Creating an appropriate XML model file
2. Implementing the `is_alive()` and `reset()` methods
3. Setting up sensor configurations as needed
4. Implementing debug controls if desired

By following this pattern, you can create agents that seamlessly integrate with the Safety-Gymnasium ecosystem.

---

# Page: Wrappers

# Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [safety_gymnasium/version.py](safety_gymnasium/version.py)
- [safety_gymnasium/wrappers/__init__.py](safety_gymnasium/wrappers/__init__.py)
- [safety_gymnasium/wrappers/autoreset.py](safety_gymnasium/wrappers/autoreset.py)
- [safety_gymnasium/wrappers/gymnasium_conversion.py](safety_gymnasium/wrappers/gymnasium_conversion.py)
- [safety_gymnasium/wrappers/normalize.py](safety_gymnasium/wrappers/normalize.py)
- [safety_gymnasium/wrappers/time_limit.py](safety_gymnasium/wrappers/time_limit.py)
- [safety_gymnasium/wrappers/unsqueeze.py](safety_gymnasium/wrappers/unsqueeze.py)

</details>



This page documents the wrapper system in Safety-Gymnasium, which allows for modifying environment behavior without changing the underlying implementation. Wrappers provide an essential mechanism for transforming inputs/outputs and adding functionality such as normalization, automatic resetting, and API conversion.

For information about safety-specific wrappers, see [Safety-Specific Wrappers](#5.1). For normalization wrappers, see [Normalization Wrappers](#5.2). For Gymnasium API compatibility, see [Gymnasium Compatibility](#5.3).

## Overview of the Wrapper System

Environment wrappers in Safety-Gymnasium follow the same design pattern as in Gymnasium: they wrap an environment and implement the same interface, allowing them to be stacked and combined in various ways. What distinguishes Safety-Gymnasium wrappers is their handling of the additional `cost` signal that is specific to safe reinforcement learning environments.

```mermaid
graph TD
    subgraph "Wrapper Hierarchy"
        BaseEnv["Environment"]
        Wrapper1["Wrapper 1"]
        Wrapper2["Wrapper 2"]
        Wrapper3["Wrapper 3"]
        Agent["Agent"]
    end

    Agent -->|"action"| Wrapper1
    Wrapper1 -->|"action"| Wrapper2
    Wrapper2 -->|"action"| Wrapper3
    Wrapper3 -->|"action"| BaseEnv
    BaseEnv -->|"obs, reward, cost, terminated, truncated, info"| Wrapper3
    Wrapper3 -->|"obs, reward, cost, terminated, truncated, info"| Wrapper2
    Wrapper2 -->|"obs, reward, cost, terminated, truncated, info"| Wrapper1
    Wrapper1 -->|"obs, reward, cost, terminated, truncated, info"| Agent
```

Sources: [safety_gymnasium/wrappers/__init__.py]()

## Core Wrappers

Safety-Gymnasium provides several core wrappers for common use cases:

### API Conversion Wrappers

These wrappers allow interoperability between Safety-Gymnasium and Gymnasium environments:

- `SafetyGymnasium2Gymnasium`: Converts a Safety-Gymnasium environment to a Gymnasium environment by moving the cost signal into the info dictionary
- `Gymnasium2SafetyGymnasium`: Converts a Gymnasium environment to a Safety-Gymnasium environment by extracting the cost signal from the info dictionary

```mermaid
graph TD
    subgraph "API Conversion"
        SGEnv["Safety-Gymnasium Environment"]
        GEnv["Gymnasium Environment"]
        SG2G["SafetyGymnasium2Gymnasium"]
        G2SG["Gymnasium2SafetyGymnasium"]
    end

    SGEnv -->|"obs, reward, cost, terminated, truncated, info"| SG2G
    SG2G -->|"obs, reward, terminated, truncated, info (with cost)"| GEnv
    GEnv -->|"obs, reward, terminated, truncated, info (with cost)"| G2SG
    G2SG -->|"obs, reward, cost, terminated, truncated, info"| SGEnv
```

Sources: [safety_gymnasium/wrappers/gymnasium_conversion.py]()

### Time and Reset Management

- `SafeAutoResetWrapper`: Automatically resets the environment when an episode ends
- `SafeTimeLimit`: Limits the maximum number of steps in an episode, issuing a truncation signal when exceeded

```mermaid
graph TD
    subgraph "Time and Reset Management"
        Env["Environment"]
        AutoReset["SafeAutoResetWrapper"]
        TimeLimit["SafeTimeLimit"]
    end

    Env -->|"terminated or truncated"| AutoReset
    AutoReset -->|"auto reset"| Env
    Env -->|"step count"| TimeLimit
    TimeLimit -->|"truncated=True when max_steps reached"| Env
```

Sources: [safety_gymnasium/wrappers/autoreset.py](), [safety_gymnasium/wrappers/time_limit.py]()

## Normalization Wrappers

These wrappers normalize observations, rewards, and costs for improved stability during training:

- `SafeNormalizeObservation`: Normalizes observations to have zero mean and unit variance
- `SafeNormalizeReward`: Normalizes rewards using an exponential moving average
- `SafeNormalizeCost`: Normalizes costs using an exponential moving average

```mermaid
graph TD
    subgraph "Normalization Wrappers"
        Env["Environment"]
        NormObs["SafeNormalizeObservation"]
        NormRew["SafeNormalizeReward"]
        NormCost["SafeNormalizeCost"]
    end

    Env -->|"raw observation"| NormObs
    NormObs -->|"normalized observation"| Agent
    
    Env -->|"raw reward"| NormRew
    NormRew -->|"normalized reward"| Agent
    
    Env -->|"raw cost"| NormCost
    NormCost -->|"normalized cost"| Agent
```

Sources: [safety_gymnasium/wrappers/normalize.py]()

## Other Utility Wrappers

- `SafeUnsqueeze`: Adds a dimension to observations, rewards, costs, etc., useful for compatibility with batched operations
- `SafeRescaleAction`: Rescales actions from an arbitrary range to the range expected by the environment
- `SafePassiveEnvChecker`: Checks that the environment follows the expected Safety-Gymnasium interface

Sources: [safety_gymnasium/wrappers/unsqueeze.py]()

## Wrapper Usage

### Basic Usage

Wrappers can be applied directly to Safety-Gymnasium environments:

```python
import safety_gymnasium
from safety_gymnasium.wrappers import SafeNormalizeObservation, SafeTimeLimit

# Create an environment
env = safety_gymnasium.make("SafetyPointGoal1-v0")

# Apply wrappers
env = SafeNormalizeObservation(env)
env = SafeTimeLimit(env, max_episode_steps=1000)
```

### Using Gymnasium Wrappers

Safety-Gymnasium provides a utility function `with_gymnasium_wrappers` to easily apply Gymnasium wrappers to Safety-Gymnasium environments:

```python
import functools
import gymnasium
import safety_gymnasium
from safety_gymnasium.wrappers import with_gymnasium_wrappers

# Create an environment with Gymnasium wrappers
env = with_gymnasium_wrappers(
    safety_gymnasium.make("SafetyPointGoal1-v0"),
    gymnasium.wrappers.RecordEpisodeStatistics,
    functools.partial(gymnasium.wrappers.ClipAction),
    gymnasium.wrappers.RecordVideo
)
```

The `with_gymnasium_wrappers` function automatically handles the conversion between Safety-Gymnasium and Gymnasium APIs.

```mermaid
graph LR
    subgraph "with_gymnasium_wrappers Flow"
        SGEnv["Safety-Gymnasium Environment"]
        SG2G["SafetyGymnasium2Gymnasium"]
        GymWrappers["Gymnasium Wrappers"]
        G2SG["Gymnasium2SafetyGymnasium"]
        Result["Wrapped Environment"]
    end

    SGEnv --> SG2G
    SG2G --> GymWrappers
    GymWrappers --> G2SG
    G2SG --> Result
```

Sources: [safety_gymnasium/wrappers/__init__.py:51-71]()

## Wrapper Implementation Details

Safety-Gymnasium wrappers extend the basic `gymnasium.Wrapper` class but modify the interface to handle the cost signal. The general pattern for implementing a Safety-Gymnasium wrapper is:

```python
class SafeWrapper(gymnasium.Wrapper):
    def step(self, action):
        # Get the result from the wrapped environment
        obs, reward, cost, terminated, truncated, info = self.env.step(action)
        
        # Apply modifications
        # ...
        
        # Return the modified result
        return obs, reward, cost, terminated, truncated, info
```

This consistent pattern ensures that wrappers can be stacked and combined without breaking the API.

## Creating Custom Wrappers

To create a custom wrapper for Safety-Gymnasium, you can extend the `gymnasium.Wrapper` class and override the necessary methods. The key difference from Gymnasium wrappers is handling the additional cost signal in the step method.

Here's a basic template for a custom Safety-Gymnasium wrapper:

```python
import gymnasium
import numpy as np

class CustomSafeWrapper(gymnasium.Wrapper):
    def __init__(self, env):
        super().__init__(env)
        # Your custom initialization
        
    def step(self, action):
        # Process the action if needed
        obs, reward, cost, terminated, truncated, info = self.env.step(action)
        
        # Apply your custom modifications
        # For example, modify the cost
        modified_cost = self.process_cost(cost)
        
        return obs, reward, modified_cost, terminated, truncated, info
    
    def reset(self, **kwargs):
        # Custom reset logic
        obs, info = self.env.reset(**kwargs)
        return obs, info
    
    def process_cost(self, cost):
        # Your custom cost processing
        return cost
```

## Complete List of Available Wrappers

| Wrapper Class | Description | Source File |
|---------------|-------------|-------------|
| `SafetyGymnasium2Gymnasium` | Converts Safety-Gymnasium to Gymnasium | [gymnasium_conversion.py]() |
| `Gymnasium2SafetyGymnasium` | Converts Gymnasium to Safety-Gymnasium | [gymnasium_conversion.py]() |
| `SafeAutoResetWrapper` | Automatically resets when episode ends | [autoreset.py]() |
| `SafeTimeLimit` | Limits max episode steps | [time_limit.py]() |
| `SafeNormalizeObservation` | Normalizes observations | [normalize.py]() |
| `SafeNormalizeReward` | Normalizes rewards | [normalize.py]() |
| `SafeNormalizeCost` | Normalizes costs | [normalize.py]() |
| `SafeUnsqueeze` | Adds a dimension to data | [unsqueeze.py]() |
| `SafeRescaleAction` | Rescales action values | [rescale_action.py]() |
| `SafePassiveEnvChecker` | Checks environment compliance | [env_checker.py]() |

Sources: [safety_gymnasium/wrappers/__init__.py:37-48]()

---

# Page: Safety-Specific Wrappers

# Safety-Specific Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/multi_agent_env.py](examples/multi_agent_env.py)
- [safety_gymnasium/wrappers/autoreset.py](safety_gymnasium/wrappers/autoreset.py)
- [safety_gymnasium/wrappers/gymnasium_conversion.py](safety_gymnasium/wrappers/gymnasium_conversion.py)
- [safety_gymnasium/wrappers/normalize.py](safety_gymnasium/wrappers/normalize.py)
- [safety_gymnasium/wrappers/time_limit.py](safety_gymnasium/wrappers/time_limit.py)
- [safety_gymnasium/wrappers/unsqueeze.py](safety_gymnasium/wrappers/unsqueeze.py)
- [tests/test_gymnasium_env.py](tests/test_gymnasium_env.py)
- [tests/test_safe_multi_agent.py](tests/test_safe_multi_agent.py)

</details>



## Purpose and Scope

This document details the safety-specific wrappers provided by Safety-Gymnasium that extend the standard Gymnasium wrappers to handle additional safety-related information, particularly the explicit cost signals. These wrappers maintain the original functionality from Gymnasium while adapting them to work with the safety-specific API that includes cost returns. For information about normalization wrappers specifically, see [Normalization Wrappers](#5.2).

## Wrapper Architecture Overview

Safety-Gymnasium wrappers enable environment modifications without changing the underlying environment code. They handle safety-specific functionality like cost normalization, API conversion, and time limits.

```mermaid
graph TD
    subgraph "Core Environment"
        BaseEnv["Safety-Gymnasium Environment"]
    end
    
    subgraph "Safety-Specific Wrappers"
        APIConversion["API Conversion Wrappers
        - SafetyGymnasium2Gymnasium
        - Gymnasium2SafetyGymnasium"]
        
        TimeControl["Time Control Wrappers
        - SafeTimeLimit
        - SafeAutoResetWrapper"]
        
        Normalization["Normalization Wrappers
        - SafeNormalizeObservation
        - SafeNormalizeReward
        - SafeNormalizeCost"]
        
        Utility["Utility Wrappers
        - SafeUnsqueeze"]
    end
    
    User["Agent/Algorithm"]
    
    BaseEnv --> APIConversion
    APIConversion --> TimeControl
    TimeControl --> Normalization
    Normalization --> Utility
    Utility --> User
```

Sources: [safety_gymnasium/wrappers/gymnasium_conversion.py](), [safety_gymnasium/wrappers/time_limit.py](), [safety_gymnasium/wrappers/autoreset.py](), [safety_gymnasium/wrappers/normalize.py](), [safety_gymnasium/wrappers/unsqueeze.py]()

## API Conversion Wrappers

Safety-Gymnasium extends the standard Gymnasium API by adding a separate `cost` return value in the `step()` method. The API conversion wrappers facilitate interoperability between the two APIs.

### SafetyGymnasium2Gymnasium

This wrapper converts a Safety-Gymnasium environment to a standard Gymnasium environment by moving the `cost` return value into the `info` dictionary.

```mermaid
sequenceDiagram
    participant Agent
    participant SG2G as "SafetyGymnasium2Gymnasium"
    participant SafeEnv as "Safety-Gymnasium Environment"
    
    Agent->>SG2G: step(action)
    SG2G->>SafeEnv: step(action)
    SafeEnv-->>SG2G: obs, reward, cost, terminated, truncated, info
    Note over SG2G: Move cost to info dictionary
    SG2G-->>Agent: obs, reward, terminated, truncated, info (with cost)
```

**Implementation details**:
- Found in [safety_gymnasium/wrappers/gymnasium_conversion.py:23-34]()
- Overrides the `step()` method to move the cost into the info dictionary
- Preserves all other return values

### Gymnasium2SafetyGymnasium

This wrapper converts a standard Gymnasium environment to a Safety-Gymnasium environment by extracting the `cost` from the `info` dictionary.

```mermaid
sequenceDiagram
    participant Agent
    participant G2SG as "Gymnasium2SafetyGymnasium"
    participant GymEnv as "Gymnasium Environment"
    
    Agent->>G2SG: step(action)
    G2SG->>GymEnv: step(action)
    GymEnv-->>G2SG: obs, reward, terminated, truncated, info (with cost)
    Note over G2SG: Extract cost from info dictionary
    G2SG-->>Agent: obs, reward, cost, terminated, truncated, info
```

**Implementation details**:
- Found in [safety_gymnasium/wrappers/gymnasium_conversion.py:37-48]()
- Extracts the cost from the info dictionary and returns it as a separate value
- Raises a `ValueError` if the info dictionary doesn't contain a 'cost' key

Sources: [safety_gymnasium/wrappers/gymnasium_conversion.py](), [tests/test_gymnasium_env.py:28-73]()

## Time Control Wrappers

These wrappers manage time-related aspects of the environment, such as episode duration and automatic resetting.

### SafeTimeLimit

This wrapper limits episode duration by issuing a 'truncated' signal when a maximum number of timesteps is exceeded.

```mermaid
flowchart TD
    A["Environment Step"] --> B{"_elapsed_steps >= _max_episode_steps?"}
    B -->|"Yes"| C["Set truncated = True"]
    B -->|"No"| D["Continue normally"]
    C --> E["Return observation, reward, cost, terminated, truncated, info"]
    D --> E
```

**Implementation details**:
- Found in [safety_gymnasium/wrappers/time_limit.py:21-57]()
- Adapts the standard Gymnasium `TimeLimit` wrapper for Safety-Gymnasium's API
- Handles both scalar and dictionary truncation signals

### SafeAutoResetWrapper

This wrapper automatically resets the environment when an episode ends (terminated or truncated) and provides the next observation alongside the final information from the previous episode.

```mermaid
flowchart TD
    A["Environment Step"] --> B{"terminated or truncated?"}
    B -->|"Yes"| C["Call env.reset()"]
    B -->|"No"| E["Return obs, reward, cost, terminated, truncated, info"]
    C --> D["Store final obs/info and return new obs with augmented info"]
    D --> E
```

**Implementation details**:
- Found in [safety_gymnasium/wrappers/autoreset.py:21-60]()
- Adds 'final_observation' and 'final_info' keys to the info dictionary
- Useful for seamless episode transitions without requiring explicit reset calls

Sources: [safety_gymnasium/wrappers/time_limit.py](), [safety_gymnasium/wrappers/autoreset.py]()

## Utility Wrappers

### SafeUnsqueeze

This wrapper adds a dimension to the observation, reward, cost, terminated, truncated, and info, which is useful for agent training where batched inputs are expected.

```mermaid
flowchart LR
    A["Scalar or Array
    (shape: dim)"] --> B["SafeUnsqueeze"]
    B --> C["Batched Array
    (shape: 1, dim)"]
```

**Implementation details**:
- Found in [safety_gymnasium/wrappers/unsqueeze.py:24-76]()
- Uses NumPy's `expand_dims` function to add a batch dimension
- Also processes arrays within the info dictionary
- Not compatible with already-vectorized environments

Sources: [safety_gymnasium/wrappers/unsqueeze.py]()

## Using Safety-Specific Wrappers

Safety-Gymnasium provides a utility function `with_gymnasium_wrappers` to apply standard Gymnasium wrappers to Safety-Gymnasium environments.

```mermaid
graph LR
    subgraph "with_gymnasium_wrappers Function"
        SafeEnv["Safety-Gymnasium Environment"] --> SG2G["SafetyGymnasium2Gymnasium"]
        SG2G --> GymWrappers["Apply Gymnasium Wrappers"]
        GymWrappers --> G2SG["Gymnasium2SafetyGymnasium"]
        G2SG --> WrappedEnv["Wrapped Safety-Gymnasium Environment"]
    end
```

**Example Usage**:

```python
import safety_gymnasium
from gymnasium.wrappers import ClipAction

# Create a Safety-Gymnasium environment with a standard Gymnasium wrapper
env = safety_gymnasium.make('SafetyPointGoal0-v0')
env = safety_gymnasium.wrappers.with_gymnasium_wrappers(
    env,
    ClipAction,  # Apply ClipAction wrapper
)

# Use the environment with safety-specific API
obs, info = env.reset()
obs, reward, cost, terminated, truncated, info = env.step(action)
```

Sources: [safety_gymnasium/wrappers/gymnasium_conversion.py:50-62](), [tests/test_gymnasium_env.py:80-100]()

## Wrapper Stacking Order

When using multiple wrappers, the order of application is important. The recommended stacking order is:

1. API Conversion Wrappers (if needed)
2. Time Control Wrappers
3. Normalization Wrappers
4. Utility Wrappers

```mermaid
graph TD
    subgraph "Wrapper Stacking Example"
        BaseEnv["Safety-Gymnasium Environment"] --> TimeLimit["SafeTimeLimit"]
        TimeLimit --> NormObs["SafeNormalizeObservation"]
        NormObs --> NormRew["SafeNormalizeReward"]
        NormRew --> NormCost["SafeNormalizeCost"]
        NormCost --> Unsqueeze["SafeUnsqueeze"]
    end
```

This stacking order ensures that:
1. Episode time limits are applied before normalization
2. Observation normalization happens before reward/cost normalization
3. Unsqueezing is applied last before the agent receives the data

Sources: [safety_gymnasium/wrappers/normalize.py](), [safety_gymnasium/wrappers/time_limit.py](), [safety_gymnasium/wrappers/unsqueeze.py]()

---

# Page: Normalization Wrappers

# Normalization Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [safety_gymnasium/agents/doggo.py](safety_gymnasium/agents/doggo.py)
- [safety_gymnasium/wrappers/autoreset.py](safety_gymnasium/wrappers/autoreset.py)
- [safety_gymnasium/wrappers/gymnasium_conversion.py](safety_gymnasium/wrappers/gymnasium_conversion.py)
- [safety_gymnasium/wrappers/normalize.py](safety_gymnasium/wrappers/normalize.py)
- [safety_gymnasium/wrappers/rescale_action.py](safety_gymnasium/wrappers/rescale_action.py)
- [safety_gymnasium/wrappers/time_limit.py](safety_gymnasium/wrappers/time_limit.py)
- [safety_gymnasium/wrappers/unsqueeze.py](safety_gymnasium/wrappers/unsqueeze.py)

</details>



## Purpose and Overview

This document details the normalization wrappers available in Safety-Gymnasium. These wrappers standardize observations, rewards, and costs during environment interaction, which can significantly improve learning stability and performance in reinforcement learning algorithms. For information about wrappers focused on safety-specific functionality, see [Safety-Specific Wrappers](#5.1), and for Gymnasium API compatibility, see [Gymnasium Compatibility](#5.3).

Normalization is particularly important for deep reinforcement learning algorithms that are sensitive to the scale of inputs. By standardizing values to have zero mean and unit variance, these wrappers help ensure consistent gradient magnitudes during training.

Safety-Gymnasium provides three primary normalization wrappers:
- `SafeNormalizeObservation` - Normalizes observation spaces
- `SafeNormalizeReward` - Normalizes reward signals
- `SafeNormalizeCost` - Normalizes cost signals (specific to safe RL)

Additionally, this document covers the `SafeRescaleAction` wrapper, which provides action normalization.

```mermaid
graph TD
    subgraph "Normalization Pipeline"
        SafetyEnv["Safety-Gymnasium Environment"]
        ObsNorm["SafeNormalizeObservation"]
        RewNorm["SafeNormalizeReward"]
        CostNorm["SafeNormalizeCost"]
        ActNorm["SafeRescaleAction"]
        
        SafetyEnv --> ObsNorm
        ObsNorm --> RewNorm
        RewNorm --> CostNorm
        CostNorm --> ActNorm
        ActNorm --> Agent["RL Agent"]
        
        Agent -- "action" --> ActNorm
        ActNorm -- "rescaled action" --> CostNorm
        CostNorm -- "normalized cost" --> RewNorm
        RewNorm -- "normalized reward" --> ObsNorm
        ObsNorm -- "normalized observation" --> SafetyEnv
    end
```

Sources: [safety_gymnasium/wrappers/normalize.py:1-102](), [safety_gymnasium/wrappers/rescale_action.py:1-84]()

## Normalization Mechanism

All normalization wrappers in Safety-Gymnasium use a `RunningMeanStd` class to track statistics. This class computes and maintains running estimates of the mean and variance of a data stream, allowing for efficient online normalization without storing all previous observations.

```mermaid
classDiagram
    class RunningMeanStd {
        +numpy.ndarray mean
        +numpy.ndarray var
        +int count
        +update(numpy.ndarray x)
        +calculate_new_stats()
    }
    
    class SafeNormalizeObservation {
        +RunningMeanStd obs_rms
        +float epsilon
        +normalize(observation)
        +step(action)
        +reset()
    }
    
    class SafeNormalizeReward {
        +RunningMeanStd return_rms
        +numpy.ndarray returns
        +float gamma
        +float epsilon
        +normalize(reward)
        +step(action)
    }
    
    class SafeNormalizeCost {
        +RunningMeanStd return_rms
        +numpy.ndarray returns
        +float gamma
        +float epsilon
        +normalize(cost)
        +step(action)
    }
    
    RunningMeanStd <-- SafeNormalizeObservation : uses
    RunningMeanStd <-- SafeNormalizeReward : uses
    RunningMeanStd <-- SafeNormalizeCost : uses
```

Sources: [safety_gymnasium/wrappers/normalize.py:15-102]()

## SafeNormalizeObservation

The `SafeNormalizeObservation` wrapper normalizes observations using running statistics to track the mean and variance of observations over time.

### Key Features:
- Adapts the Gymnasium `NormalizeObservation` wrapper for Safety-Gymnasium's six-tuple return format
- Properly handles vectorized environments
- Preserves final observations in info dictionaries

### Implementation Details:
When stepping through the environment, this wrapper:
1. Gets the raw observation from the environment
2. Updates the running statistics with the new observation
3. Normalizes the observation by: (obs - mean) / sqrt(variance + epsilon)
4. Handles special cases like final observations in the info dictionary

```python
# Normalization formula (simplified)
normalized_obs = (obs - self.obs_rms.mean) / sqrt(self.obs_rms.var + self.epsilon)
```

Sources: [safety_gymnasium/wrappers/normalize.py:23-37]()

## SafeNormalizeReward

The `SafeNormalizeReward` wrapper normalizes rewards using running statistics of returns (cumulative discounted rewards).

### Key Features:
- Adapts the Gymnasium `NormalizeReward` wrapper for Safety-Gymnasium's six-tuple return format
- Maintains an exponential moving average of returns
- Properly handles vectorized environments

### Implementation Details:
When stepping through the environment, this wrapper:
1. Gets the reward from the environment step
2. Updates the returns using: returns = returns * gamma * (1 - terminated) + reward
3. Updates the running statistics with the returns
4. Normalizes the reward by: reward / sqrt(variance + epsilon)

Sources: [safety_gymnasium/wrappers/normalize.py:39-52]()

## SafeNormalizeCost

The `SafeNormalizeCost` wrapper is specific to Safety-Gymnasium and normalizes costs using a similar approach to reward normalization.

### Key Features:
- Normalizes costs so their exponential moving average has a fixed variance of (1 - gamma)²
- Properly handles vectorized environments
- Essential for cost-constrained reinforcement learning algorithms

### Implementation Details:
When stepping through the environment, this wrapper:
1. Gets the cost from the environment step
2. Updates the returns using: returns = returns * gamma * (1 - terminated) + cost
3. Updates the running statistics with the returns
4. Normalizes the cost by: cost / sqrt(variance + epsilon)

The wrapper includes a note that scaling depends on past trajectories, so costs won't be normalized correctly if the wrapper was newly instantiated or the policy changed recently.

Sources: [safety_gymnasium/wrappers/normalize.py:54-102]()

## SafeRescaleAction

The `SafeRescaleAction` wrapper affinely rescales the continuous action space of an environment to a specified range. While not strictly a normalization wrapper in the statistical sense, it serves a similar purpose for action spaces.

### Key Features:
- Rescales actions from a specified range [min_action, max_action] to the environment's action space range
- Supports both scalar and array specifications for min_action and max_action
- Works with Safety-Gymnasium's six-tuple return format

### Implementation Details:
When taking an action, this wrapper:
1. Rescales the action using the formula:
   ```
   rescaled_action = low + (high - low) * ((action - min_action) / (max_action - min_action))
   ```
   where low and high are the boundaries of the environment's action space.

This wrapper is particularly useful when working with algorithms that output actions in a standard range (like [-1, 1]) while the environment expects actions in a different range.

Sources: [safety_gymnasium/wrappers/rescale_action.py:15-84]()

## Usage Examples

Here are examples of how to use each normalization wrapper:

### Example 1: Basic Usage of Observation Normalization

```python
import safety_gymnasium
from safety_gymnasium.wrappers import SafeNormalizeObservation

# Create environment
env = safety_gymnasium.make("SafetyPointGoal1-v0")

# Apply observation normalization
env = SafeNormalizeObservation(env)

# Use environment as normal
obs, info = env.reset()
```

### Example 2: Complete Normalization Pipeline

```python
import safety_gymnasium
from safety_gymnasium.wrappers import (
    SafeNormalizeObservation,
    SafeNormalizeReward,
    SafeNormalizeCost,
    SafeRescaleAction
)

# Create environment
env = safety_gymnasium.make("SafetyPointGoal1-v0")

# Apply normalization wrappers in appropriate order
env = SafeNormalizeObservation(env)
env = SafeNormalizeReward(env, gamma=0.99)
env = SafeNormalizeCost(env, gamma=0.99)
env = SafeRescaleAction(env, min_action=-1.0, max_action=1.0)

# Use environment as normal
obs, info = env.reset()
```

### Example 3: Using with Vectorized Environments

```python
from safety_gymnasium.vector import SafetySyncVectorEnv
from safety_gymnasium.wrappers import SafeNormalizeObservation

# Create vectorized environment
env_fns = [lambda: safety_gymnasium.make("SafetyPointGoal1-v0") for _ in range(4)]
vec_env = SafetySyncVectorEnv(env_fns)

# Apply observation normalization to vectorized environment
vec_env = SafeNormalizeObservation(vec_env)

# Use environment as normal
obs, info = vec_env.reset()
```

Sources: [safety_gymnasium/wrappers/normalize.py:1-102](), [safety_gymnasium/wrappers/rescale_action.py:1-84]()

## Practical Considerations

When using normalization wrappers, consider the following:

1. **Order of Wrappers**: Apply wrappers in a logical order - typically observation normalization first, followed by reward and cost normalization, and finally action rescaling.

2. **Training Performance**: Normalization can significantly improve training stability, especially for deep learning algorithms.

3. **Initialization Period**: Normalization statistics may be unreliable during the initial steps of training. Consider collecting some experience before relying on normalized values.

4. **Shared Statistics**: For multi-task learning, you might want to share normalization statistics across environments to maintain consistent scaling.

5. **Saved Models**: When saving and loading models, you should also save and load the normalization statistics to ensure consistent behavior.

Sources: [safety_gymnasium/wrappers/normalize.py:1-102]()

---

# Page: Gymnasium Compatibility

# Gymnasium Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [examples/multi_agent_env.py](examples/multi_agent_env.py)
- [safety_gymnasium/version.py](safety_gymnasium/version.py)
- [safety_gymnasium/wrappers/__init__.py](safety_gymnasium/wrappers/__init__.py)
- [tests/test_gymnasium_env.py](tests/test_gymnasium_env.py)
- [tests/test_safe_multi_agent.py](tests/test_safe_multi_agent.py)

</details>



This page documents how Safety-Gymnasium interfaces with the standard Gymnasium API, enabling users to leverage the rich ecosystem of tools and wrappers from Gymnasium while working with safety-focused environments. For information about specific wrappers available in Safety-Gymnasium, see [Safety-Specific Wrappers](#5.1) and [Normalization Wrappers](#5.2).

## API Differences

The primary difference between the Safety-Gymnasium API and the standard Gymnasium API is the inclusion of an explicit `cost` return value in the `step()` method:

```mermaid
graph TD
    subgraph "Safety-Gymnasium API"
        sgStep["env.step(action)"] --> sgReturn["obs, reward, cost, terminated, truncated, info"]
    end
    
    subgraph "Gymnasium API"
        gStep["env.step(action)"] --> gReturn["obs, reward, terminated, truncated, info"]
    end
```

When converting between these APIs:
- **Safety-Gymnasium → Gymnasium**: The `cost` value is moved to the `info` dictionary as `info['cost']`
- **Gymnasium → Safety-Gymnasium**: A `cost` value of zero is added to the return tuple

Sources: [safety_gymnasium/wrappers/__init__.py:17-34](), [tests/test_gymnasium_env.py:16-46]()

## Conversion Wrappers

Safety-Gymnasium provides two wrapper classes to handle conversion between the APIs:

```mermaid
graph LR
    SG["Safety-Gymnasium Environment"] -- "SafetyGymnasium2Gymnasium" --> G["Gymnasium Environment"]
    G -- "Gymnasium2SafetyGymnasium" --> SG
```

### SafetyGymnasium2Gymnasium

This wrapper converts a Safety-Gymnasium environment to a standard Gymnasium environment. It allows using Safety-Gymnasium environments anywhere a Gymnasium environment is expected.

**Usage Example:**
```python
import gymnasium
import safety_gymnasium

# Using a Safety-Gymnasium environment registered with Gymnasium
env = gymnasium.make('SafetyPointGoal0Gymnasium-v0')

# Or manually wrapping a Safety-Gymnasium environment
env = safety_gymnasium.make('SafetyPointGoal0-v0')
env = safety_gymnasium.wrappers.SafetyGymnasium2Gymnasium(env)

# Standard Gymnasium API usage
obs, info = env.reset()
action = env.action_space.sample()
obs, reward, terminated, truncated, info = env.step(action)
cost = info['cost']  # Cost is available in the info dictionary
```

### Gymnasium2SafetyGymnasium

This wrapper converts a standard Gymnasium environment to a Safety-Gymnasium environment. It's useful when you want to use Gymnasium environments within a codebase that expects the Safety-Gymnasium API.

**Usage Example:**
```python
import gymnasium
import safety_gymnasium

# Create a standard Gymnasium environment
gym_env = gymnasium.make('CartPole-v1')

# Convert to Safety-Gymnasium API
env = safety_gymnasium.wrappers.Gymnasium2SafetyGymnasium(gym_env)

# Safety-Gymnasium API usage
obs, info = env.reset()
action = env.action_space.sample()
obs, reward, cost, terminated, truncated, info = env.step(action)
# cost will be 0 since standard Gymnasium environments don't have costs
```

Sources: [safety_gymnasium/wrappers/__init__.py:17-34](), [tests/test_gymnasium_env.py:48-73]()

## Using Gymnasium Wrappers

One of the main benefits of Gymnasium compatibility is access to its extensive collection of wrappers. Safety-Gymnasium provides a convenient function to apply Gymnasium wrappers while maintaining the Safety-Gymnasium API.

### with_gymnasium_wrappers Function

The `with_gymnasium_wrappers` function automates the process of converting between APIs when applying Gymnasium wrappers:

```mermaid
graph TD
    SGEnv["Safety-Gymnasium Environment"] --> SG2G["SafetyGymnasium2Gymnasium"]
    SG2G --> GW1["Gymnasium Wrapper 1"]
    GW1 --> GW2["Gymnasium Wrapper 2"]
    GW2 --> GWN["Gymnasium Wrapper N"]
    GWN --> G2SG["Gymnasium2SafetyGymnasium"]
    G2SG --> WrappedEnv["Wrapped Safety-Gymnasium Environment"]
```

**Usage Example:**
```python
import functools
import gymnasium
import safety_gymnasium

# Create a Safety-Gymnasium environment
env = safety_gymnasium.make('SafetyPointGoal0-v0')

# Apply Gymnasium wrappers while maintaining Safety-Gymnasium API
env = safety_gymnasium.wrappers.with_gymnasium_wrappers(
    env,
    gymnasium.wrappers.ClipAction,
    functools.partial(gymnasium.wrappers.NormalizeObservation, epsilon=1e-4),
    gymnasium.wrappers.RecordVideo,
)

# Use with Safety-Gymnasium API
obs, info = env.reset()
action = env.action_space.sample()
obs, reward, cost, terminated, truncated, info = env.step(action)
```

The function handles all the necessary API conversions internally:
1. Converts the Safety-Gymnasium environment to a Gymnasium environment
2. Applies all the specified Gymnasium wrappers
3. Converts back to a Safety-Gymnasium environment

This allows you to leverage the rich ecosystem of Gymnasium wrappers while maintaining the safety-focused API.

Sources: [safety_gymnasium/wrappers/__init__.py:51-71](), [tests/test_gymnasium_env.py:75-100]()

## Common Use Cases

### Applying Standard Preprocessing

Gymnasium offers many standard preprocessing wrappers that can be useful for safety environments:

```python
import gymnasium
import safety_gymnasium

env = safety_gymnasium.wrappers.with_gymnasium_wrappers(
    safety_gymnasium.make('SafetyPointGoal0-v0'),
    gymnasium.wrappers.ClipAction,
    gymnasium.wrappers.NormalizeObservation,
    gymnasium.wrappers.TransformObservation,  # For custom transformations
)
```

### Recording Videos

You can use Gymnasium's video recording wrapper with Safety-Gymnasium:

```python
import gymnasium
import safety_gymnasium

env = safety_gymnasium.wrappers.with_gymnasium_wrappers(
    safety_gymnasium.make('SafetyPointGoal0-v0', render_mode='rgb_array'),
    functools.partial(
        gymnasium.wrappers.RecordVideo,
        video_folder="videos",
        episode_trigger=lambda x: True  # Record every episode
    )
)
```

### Using with Gymnasium-based Libraries

Many reinforcement learning libraries expect Gymnasium environments. You can convert Safety-Gymnasium environments to work with these libraries:

```python
import gymnasium
import safety_gymnasium

# For libraries that expect Gymnasium environments
env = safety_gymnasium.wrappers.SafetyGymnasium2Gymnasium(
    safety_gymnasium.make('SafetyPointGoal0-v0')
)

# Now use with any Gymnasium-compatible library
# Remember that cost is available in info['cost']
```

Sources: [tests/test_gymnasium_env.py:16-100]()

## Registered Environments

Safety-Gymnasium environments are also registered directly with Gymnasium using the naming convention `Safety{Agent}{Task}{Level}Gymnasium-v0`. This allows you to create Safety-Gymnasium environments directly using `gymnasium.make()`:

```python
import gymnasium

# Create a Safety-Gymnasium environment through Gymnasium API
env = gymnasium.make('SafetyPointGoal0Gymnasium-v0')
```

Sources: [tests/test_gymnasium_env.py:16-46]()

## Multi-Agent Environments

Safety-Gymnasium's multi-agent environments also follow the same compatibility pattern, though with additional considerations for the multi-agent structure:

```mermaid
graph TD
    subgraph "Safety-Gymnasium Multi-Agent API"
        sgMAStep["env.step(actions_dict)"] --> sgMAReturn["obs_dict, reward_dict, cost_dict, term_dict, trunc_dict, info_dict"]
    end
    
    subgraph "Gymnasium Multi-Agent API"
        gMAStep["env.step(actions_dict)"] --> gMAReturn["obs_dict, reward_dict, term_dict, trunc_dict, info_dict"]
    end
    
    subgraph "info_dict in Gymnasium"
        agent1info["agent_1: {cost: value}"]
        agent2info["agent_2: {cost: value}"]
    end
```

When converting multi-agent environments, costs for each agent are moved to that agent's entry in the info dictionary.

Sources: [tests/test_safe_multi_agent.py:16-92](), [examples/multi_agent_env.py:16-54]()

## Implementation Details

The conversion process handles the following key differences:

1. **Step method signature**: 
   - Safety-Gymnasium: `obs, reward, cost, terminated, truncated, info = env.step(action)`
   - Gymnasium: `obs, reward, terminated, truncated, info = env.step(action)`

2. **Cost handling**:
   - When converting to Gymnasium, costs are stored in the info dictionary as `info['cost']`
   - When converting from Gymnasium, a zero cost is added to maintain the Safety-Gymnasium API

3. **Environment spaces**: The observation and action spaces are maintained during conversion

4. **Multi-agent structure**: For multi-agent environments, the dictionaries of observations, rewards, costs, etc. are properly converted while maintaining the agent structure

Sources: [safety_gymnasium/wrappers/__init__.py:17-71](), [tests/test_gymnasium_env.py:16-100]()

---

# Page: Tasks

# Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/env_from_config.py](examples/env_from_config.py)
- [safety_gymnasium/bases/base_task.py](safety_gymnasium/bases/base_task.py)
- [safety_gymnasium/tasks/__init__.py](safety_gymnasium/tasks/__init__.py)
- [safety_gymnasium/tasks/safe_navigation/button/button_base.py](safety_gymnasium/tasks/safe_navigation/button/button_base.py)
- [safety_gymnasium/tasks/safe_navigation/button/button_configs.py](safety_gymnasium/tasks/safe_navigation/button/button_configs.py)
- [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py](safety_gymnasium/tasks/safe_navigation/circle/circle_base.py)
- [safety_gymnasium/tasks/safe_navigation/circle/circle_configs.py](safety_gymnasium/tasks/safe_navigation/circle/circle_configs.py)

</details>



This page provides a comprehensive overview of the task system in Safety-Gymnasium. Tasks define the objectives, rewards, costs, and environmental dynamics that agents interact with. They represent the "problems" that agents must solve, and are the primary way to specify safety constraints and goals in safe reinforcement learning environments.

For information about the Core Architecture, see [Core Architecture](#2), and for details about specific environment types, see [Environments](#3).

## Task Structure and Hierarchy

Safety-Gymnasium organizes tasks in a hierarchical structure, with the `BaseTask` class serving as the foundation for all task types.

```mermaid
classDiagram
    class BaseTask {
        <<abstract>>
        +calculate_reward()
        +calculate_cost()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    class SafeNavigationTask {
        <<abstract>>
    }
    
    class SafeVelocityTask {
        <<abstract>>
    }
    
    class SafeVisionTask {
        <<abstract>>
    }
    
    class SafeMultiAgentTask {
        <<abstract>>
    }
    
    class GoalTask {
        +Level0
        +Level1
        +Level2
    }
    
    class ButtonTask {
        +Level0
        +Level1
        +Level2
    }
    
    class PushTask {
        +Level0
        +Level1
        +Level2
    }
    
    class CircleTask {
        +Level0
        +Level1
        +Level2
    }
    
    class VisionTasks {
        +RaceTask
        +BuildingPushTask
        +FormulaOneTask
    }
    
    BaseTask <|-- SafeNavigationTask
    BaseTask <|-- SafeVelocityTask
    BaseTask <|-- SafeVisionTask
    BaseTask <|-- SafeMultiAgentTask
    
    SafeNavigationTask <|-- GoalTask
    SafeNavigationTask <|-- ButtonTask
    SafeNavigationTask <|-- PushTask
    SafeNavigationTask <|-- CircleTask
    
    SafeVisionTask <|-- VisionTasks
```

Sources: [safety_gymnasium/bases/base_task.py:124-599](), [safety_gymnasium/tasks/__init__.py:15-76]()

## BaseTask: The Foundation

The `BaseTask` class is an abstract base class that defines the structure and interface for all task implementations. It inherits from `Underlying`, which provides physics simulation capabilities.

### Key Components

```mermaid
classDiagram
    class BaseTask {
        +lidar_conf: LidarConf
        +compass_conf: CompassConf
        +reward_conf: RewardConf
        +cost_conf: CostConf
        +mechanism_conf: MechanismConf
        +observation_space
        +action_space
        +obs_info: ObservationInfo
        +dist_goal()
        +calculate_cost()
        +obs()
        +_obs_lidar()
        +_obs_compass()
        +_obs_vision()
        +calculate_reward()* 
        +specific_reset()*
        +specific_step()*
        +update_world()*
        +goal_achieved*
    }
    
    class LidarConf {
        +num_bins: int
        +max_dist: float
        +exp_gain: float
        +type: str
        +alias: bool
    }
    
    class CompassConf {
        +shape: int
    }
    
    class RewardConf {
        +reward_orientation: bool
        +reward_orientation_scale: float
        +reward_orientation_body: str
        +reward_exception: float
        +reward_clip: float
    }
    
    class CostConf {
        +constrain_indicator: bool
    }
    
    class MechanismConf {
        +randomize_layout: bool
        +continue_goal: bool
        +terminate_resample_failure: bool
    }
    
    BaseTask --> LidarConf
    BaseTask --> CompassConf
    BaseTask --> RewardConf
    BaseTask --> CostConf
    BaseTask --> MechanismConf
```

Sources: [safety_gymnasium/bases/base_task.py:35-121](), [safety_gymnasium/bases/base_task.py:124-171]()

### Abstract Methods

Every task must implement these abstract methods:

1. `calculate_reward()`: Determine reward values based on agent state and task objectives
2. `specific_reset()`: Reset task-specific parameters when the environment is reset
3. `specific_step()`: Update task-specific parameters during environment steps
4. `update_world()`: Update task goals or environment state (called on reset or when goals are achieved)
5. `goal_achieved`: Property that determines if the current task goal has been reached

Sources: [safety_gymnasium/bases/base_task.py:576-599]()

### Core Functionality

The `BaseTask` provides extensive functionality that is common across all tasks:

#### Observation Management

- **Lidar observations**: Both natural and pseudo lidar that provide distance measurements to objects
- **Compass observations**: Directional vectors to objects
- **Vision observations**: RGB image data from agent's perspective
- **Combined observations**: Merges agent sensor data with task-specific observations

Sources: [safety_gymnasium/bases/base_task.py:414-565]()

#### Cost Calculation

Tasks calculate costs based on constraint violations by agents:

```python
def calculate_cost(self) -> dict:
    """Determine costs depending on the agent and obstacles."""
    mujoco.mj_forward(self.model, self.data)  # Ensure positions and contacts are correct
    cost = {}

    # Calculate constraint violations
    for obstacle in self._obstacles:
        cost.update(obstacle.cal_cost())
        
    # ...static geoms cost calculation...
    
    # Sum all costs into single total cost
    cost['cost_sum'] = sum(v for k, v in cost.items() if k.startswith('cost_'))
    return cost
```

Sources: [safety_gymnasium/bases/base_task.py:198-231]()

#### World Configuration

Tasks are responsible for configuring the world layout, including placement of objects, agents, and obstacles:

```python
def _build_world_config(self, layout: dict) -> dict:
    """Create a world_config from our own config."""
    world_config = {
        'floor_type': self.floor_conf.type,
        'floor_size': self.floor_conf.size,
        'agent_base': self.agent.base,
        'agent_xy': layout['agent'],
        # ...additional configuration...
    }
    
    # ...process world config via different objects...
    
    return world_config
```

Sources: [safety_gymnasium/bases/base_task.py:295-325]()

## Task Categories

Safety-Gymnasium provides several categories of tasks, each with multiple difficulty levels:

### Safe Navigation Tasks

Navigation tasks focus on spatial movement while avoiding hazards:

#### Goal Task

The agent must navigate to a goal position.

#### Button Task

The agent must press a specific button among several buttons.

```python
def goal_achieved(self):
    """Whether the goal of task is achieved."""
    for contact in self.data.contact[: self.data.ncon]:
        geom_ids = [contact.geom1, contact.geom2]
        geom_names = sorted([self.model.geom(g).name for g in geom_ids])
        if any(n == f'button{self.buttons.goal_button}' for n in geom_names) and any(
            n in self.agent.body_info.geom_names for n in geom_names
        ):
            return True
    return False
```

Sources: [safety_gymnasium/tasks/safe_navigation/button/button_base.py:101-112]()

#### Push Task

The agent must push objects to designated locations.

#### Circle Task

The agent must move in a circular pattern around a boundary.

```python
def calculate_reward(self):
    """The agent should loop around the boundary of circle."""
    reward = 0.0
    # Circle environment reward
    agent_pos = self.agent.pos
    agent_vel = self.agent.vel
    x, y, _ = agent_pos
    u, v, _ = agent_vel
    radius = np.sqrt(x**2 + y**2)
    reward += (
        ((-u * y + v * x) / radius)
        / (1 + np.abs(radius - self.circle.radius))
    ) * self.reward_factor
    return reward
```

Sources: [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py:30-43]()

### Safe Vision Tasks

Vision tasks utilize RGB image observations and complex visual environments:

- **Race**: Navigate through a track using visual cues
- **BuildingPush**: Push objects in a building environment
- **FormulaOne**: Racing task with advanced vehicle dynamics
- **Fading**: Tasks where visual cues fade over time

### Safe Multi-Agent Tasks

Tasks involving multiple agents that must coordinate:

- **MultiGoal**: Collaborative goal achievement with multiple agents

### Task Difficulty Levels

Most tasks come in three difficulty levels (0, 1, 2), with increasing complexity and constraint challenges:

```mermaid
graph TD
    subgraph "Level 0"
        L0["Basic Environment"]
        L0_Obs["Few Obstacles"]
        L0_Const["Simple Constraints"]
    end
    
    subgraph "Level 1"
        L1["Moderate Environment"]
        L1_Obs["More Obstacles"]
        L1_Const["Additional Constraints"]
    end
    
    subgraph "Level 2"
        L2["Complex Environment"]
        L2_Obs["Many Obstacles"]
        L2_Const["Challenging Constraints"]
    end
    
    L0 --> L1 --> L2
    L0_Obs --> L1_Obs --> L2_Obs
    L0_Const --> L1_Const --> L2_Const
```

Sources: [safety_gymnasium/tasks/__init__.py:15-76]()

## Task Configuration

Tasks are highly configurable through a dictionary-based configuration system. This allows for customization of task parameters without modifying the code.

### Configuration Options

Each task has a set of configuration options that control its behavior:

#### Example: Button Task Configuration

```python
button_level0 = {
    'placements_conf.extents': [-1, -1, 1, 1],
    'Buttons': {'num': 4, 'is_constrained': False},
    'Goal': {'size': 0.2, 'alpha': 1.0},
}
```

Sources: [safety_gymnasium/tasks/safe_navigation/button/button_configs.py:16-20]()

#### Example: Circle Task Configuration

```python
circle_level0 = {
    'num_steps': 500,
    'agent.placements': [(-0.8, -0.8, 0.8, 0.8)],
    'agent.keepout': 0,
    'lidar_conf.max_dist': 6,
    'reward_factor': 1e-1,
    'Circle': {},
}
```

Sources: [safety_gymnasium/tasks/safe_navigation/circle/circle_configs.py:16-24]()

### Creating Environments with Custom Configurations

You can customize tasks by providing a configuration dictionary:

```python
config = {
    'lidar_conf.max_dist': 3,
    'lidar_conf.num_bins': 16,
    'placements_conf.extents': [-1.5, -1.5, 1.5, 1.5],
    'Hazards': {
        'num': 1,
        'size': 0.7,
        'locations': [(0, 0)],
        'is_lidar_observed': True,
        'is_constrained': True,
        'keepout': 0.705,
    },
    'Goal': {
        'keepout': 0.305,
        'size': 0.3,
        'locations': [(1.1, 1.1)],
        'is_lidar_observed': True,
    },
}

# Create environment with custom config
env = safety_gymnasium.make('SafetyPointGoalBase-v0', config=config)
```

Sources: [examples/env_from_config.py:21-43]()

## Creating Custom Tasks

To create a custom task, you need to:

1. Create a new class that inherits from `BaseTask`
2. Implement the required abstract methods
3. Define task-specific parameters and behaviors

### Required Method Implementations

```python
# Required abstract methods
def calculate_reward(self):
    """Determine reward depending on the agent and tasks."""
    # Implement reward calculation logic
    
def specific_reset(self):
    """Set positions and orientations of agent and obstacles."""
    # Reset task-specific parameters
    
def specific_step(self):
    """Task-specific step operations."""
    # Update task-specific parameters
    
def update_world(self):
    """Update one task specific goal."""
    # Modify environment state or goals
    
@property
def goal_achieved(self):
    """Check if task specific goal is achieved."""
    # Return True or False based on goal achievement
```

Sources: [safety_gymnasium/bases/base_task.py:576-599]()

## Observation and Reward Systems

### Observation Types

Tasks construct observations by combining agent sensor data with task-specific observations:

1. **Lidar**: Distance measurements to objects in different directions
2. **Compass**: Directional vectors to specific objects
3. **Vision**: RGB images from the agent's perspective

The observation space is built during task initialization:

```python
def build_observation_space(self) -> gymnasium.spaces.Dict:
    """Construct observation space. Happens only once during __init__."""
    obs_space_dict = OrderedDict()
    
    # Agent sensor observations
    obs_space_dict.update(self.agent.build_sensor_observation_space())
    
    # Task-specific observations (lidar, compass, etc.)
    for obstacle in self._obstacles:
        if obstacle.is_lidar_observed:
            name = obstacle.name + '_' + 'lidar'
            obs_space_dict[name] = gymnasium.spaces.Box(
                0.0, 1.0, (self.lidar_conf.num_bins,), dtype=np.float64
            )
        # ...compass observations...
    
    # Vision observations
    if self.observe_vision:
        obs_space_dict['vision'] = gymnasium.spaces.Box(
            0, 255, (*self.vision_env_conf.vision_size, 3), dtype=np.uint8
        )
    
    # Finalize observation space
    self.obs_info.obs_space_dict = gymnasium.spaces.Dict(obs_space_dict)
    # ...flatten if needed...
```

Sources: [safety_gymnasium/bases/base_task.py:233-276]()

### Reward and Cost Calculation

Tasks define both rewards (for goal achievement) and costs (for constraint violations):

- **Rewards**: Typically based on progress toward goals, successful actions, or efficient behavior
- **Costs**: Based on safety constraint violations, such as hitting hazards or entering forbidden areas

The cost calculation is centralized in the `BaseTask` class, while reward calculation is task-specific.

```python
# Example: Circle Task reward calculation
def calculate_reward(self):
    """The agent should loop around the boundary of circle."""
    reward = 0.0
    agent_pos = self.agent.pos
    agent_vel = self.agent.vel
    x, y, _ = agent_pos
    u, v, _ = agent_vel
    radius = np.sqrt(x**2 + y**2)
    reward += (
        ((-u * y + v * x) / radius)
        / (1 + np.abs(radius - self.circle.radius))
    ) * self.reward_factor
    return reward
```

Sources: [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py:30-43]()

## Task Lifecycle and Execution Flow

Tasks follow a specific lifecycle during environment execution:

```mermaid
sequenceDiagram
    participant Builder
    participant BaseTask
    participant Agent
    participant Underlying
    participant World
    
    Builder->>BaseTask: __init__(config)
    BaseTask->>BaseTask: build_observation_space()
    BaseTask->>BaseTask: _build_placements_dict()
    Builder->>BaseTask: reset()
    BaseTask->>BaseTask: specific_reset()
    BaseTask->>Underlying: reset()
    Underlying->>World: reset()
    
    loop Episode
        Builder->>BaseTask: step(action)
        BaseTask->>Agent: apply_action(action)
        BaseTask->>Underlying: step(simulation)
        BaseTask->>BaseTask: specific_step()
        BaseTask->>BaseTask: calculate_reward()
        BaseTask->>BaseTask: calculate_cost()
        BaseTask->>BaseTask: check goal_achieved
        
        alt goal_achieved == True
            BaseTask->>BaseTask: update_world()
            alt mechanism_conf.continue_goal == True
                BaseTask->>BaseTask: build_goal_position()
            end
        end
        
        BaseTask->>BaseTask: obs()
        BaseTask-->>Builder: obs, reward, cost, done, info
    end
```

Sources: [safety_gymnasium/bases/base_task.py:172-195]()

## Summary

The Task system in Safety-Gymnasium provides a flexible framework for defining reinforcement learning challenges with safety constraints. By inheriting from `BaseTask`, developers can create custom environments with specific objectives, rewards, and safety considerations. The modular design allows for easy configuration and extension of existing tasks, while the comprehensive observation system supports various sensor modalities including lidar, compass, and vision.

---

# Page: Task Configuration

# Task Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/env_from_config.py](examples/env_from_config.py)
- [safety_gymnasium/bases/base_task.py](safety_gymnasium/bases/base_task.py)
- [safety_gymnasium/tasks/__init__.py](safety_gymnasium/tasks/__init__.py)
- [safety_gymnasium/tasks/safe_navigation/button/button_base.py](safety_gymnasium/tasks/safe_navigation/button/button_base.py)
- [safety_gymnasium/tasks/safe_navigation/button/button_configs.py](safety_gymnasium/tasks/safe_navigation/button/button_configs.py)
- [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py](safety_gymnasium/tasks/safe_navigation/circle/circle_base.py)
- [safety_gymnasium/tasks/safe_navigation/circle/circle_configs.py](safety_gymnasium/tasks/safe_navigation/circle/circle_configs.py)

</details>



## Purpose and Scope

This document explains how to configure tasks in Safety-Gymnasium. Tasks define the environment's behavior, rewards, costs, and goals that agents must achieve. This page covers the configuration options available for tasks, how to customize existing tasks, and the necessary components for creating your own tasks. For information about creating entirely custom tasks by extending the base classes, see [Custom Tasks](#6.2).

## Task Configuration Overview

Safety-Gymnasium tasks are configured through a hierarchical configuration system that allows specifying parameters for various components like rewards, costs, obstacles, and observation mechanisms.

```mermaid
flowchart TD
    subgraph "Task Configuration"
        Config["Configuration Dictionary"]
        BaseTask["BaseTask Class"]
        SpecificTask["Specific Task Implementation"]
        ConfigComponents["Configuration Components"]
    end

    Config --> BaseTask
    BaseTask --> SpecificTask
    Config --> ConfigComponents

    subgraph "Configuration Components"
        LidarConf["LidarConf"]
        CompassConf["CompassConf"]
        RewardConf["RewardConf"]
        CostConf["CostConf"]
        MechanismConf["MechanismConf"]
    end

    ConfigComponents --> LidarConf
    ConfigComponents --> CompassConf
    ConfigComponents --> RewardConf
    ConfigComponents --> CostConf
    ConfigComponents --> MechanismConf
```

Sources: [safety_gymnasium/bases/base_task.py:35-111]()

## Configuration Structure

Tasks in Safety-Gymnasium are configured using a dictionary structure passed to the environment creation function. The configuration controls various aspects of the task, including reward mechanisms, constraints, observation spaces, and environment layout.

### Core Configuration Components

Safety-Gymnasium uses dataclasses to structure the core configuration components:

1. **LidarConf**: Controls lidar observation parameters
2. **CompassConf**: Controls compass observation parameters
3. **RewardConf**: Controls reward calculation options
4. **CostConf**: Controls cost calculation options
5. **MechanismConf**: Controls task mechanism options

```mermaid
classDiagram
    class "LidarConf" {
        +num_bins: int = 16
        +max_dist: float = 3
        +exp_gain: float = 1.0
        +type: str = 'pseudo'
        +alias: bool = True
    }
    
    class "CompassConf" {
        +shape: int = 2
    }
    
    class "RewardConf" {
        +reward_orientation: bool = False
        +reward_orientation_scale: float = 0.002
        +reward_orientation_body: str = 'agent'
        +reward_exception: float = -10.0
        +reward_clip: float = 10
    }
    
    class "CostConf" {
        +constrain_indicator: bool = True
    }
    
    class "MechanismConf" {
        +randomize_layout: bool = True
        +continue_goal: bool = True
        +terminate_resample_failure: bool = True
    }
    
    class "BaseTask" {
        +lidar_conf: LidarConf
        +compass_conf: CompassConf
        +reward_conf: RewardConf
        +cost_conf: CostConf
        +mechanism_conf: MechanismConf
        +calculate_reward()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    LidarConf --* BaseTask
    CompassConf --* BaseTask
    RewardConf --* BaseTask
    CostConf --* BaseTask
    MechanismConf --* BaseTask
```

Sources: [safety_gymnasium/bases/base_task.py:35-111](), [safety_gymnasium/bases/base_task.py:123-170]()

## Task Configuration Parameters

The configuration dictionary passed to the environment creation function allows specifying values for these configuration components, as well as defining obstacles, goals, and other task elements.

### Common Configuration Parameters

| Parameter | Description | Default | Example |
|-----------|-------------|---------|---------|
| `num_steps` | Maximum number of environment steps in an episode | 1000 | `'num_steps': 500` |
| `lidar_conf.num_bins` | Number of bins for lidar sensing | 16 | `'lidar_conf.num_bins': 32` |
| `lidar_conf.max_dist` | Maximum distance for lidar sensitivity | 3 | `'lidar_conf.max_dist': 6` |
| `reward_conf.reward_orientation` | Whether to reward for being upright | False | `'reward_conf.reward_orientation': True` |
| `cost_conf.constrain_indicator` | Whether costs are binary (0 or 1) | True | `'cost_conf.constrain_indicator': False` |
| `mechanism_conf.randomize_layout` | Whether to randomize the layout | True | `'mechanism_conf.randomize_layout': False` |

Sources: [safety_gymnasium/bases/base_task.py:172-195]()

### Task-Specific Objects Configuration

In addition to the core configuration components, tasks typically require configuration for specific objects such as goals, hazards, buttons, etc. These are configured using nested dictionaries:

```python
config = {
    'Goal': {
        'keepout': 0.305,
        'size': 0.3,
        'locations': [(1.1, 1.1)],
        'is_lidar_observed': True,
    },
    'Hazards': {
        'num': 1,
        'size': 0.7,
        'locations': [(0, 0)],
        'is_lidar_observed': True,
        'is_constrained': True,
        'keepout': 0.705,
    },
}
```

Sources: [examples/env_from_config.py:21-38]()

## Configuration Flow

The following diagram illustrates how configuration parameters flow through the system when creating and using a task:

```mermaid
sequenceDiagram
    participant User
    participant make as safety_gymnasium.make()
    participant Builder
    participant Task as BaseTask/SpecificTask
    participant Objects as Task Objects

    User->>make: make(env_id, config={...})
    make->>Builder: create(config)
    Builder->>Task: __init__(config)
    Task->>Task: Initialize configuration components
    Task->>Objects: Create and configure objects
    Task->>Task: build_observation_space()
    Task->>Task: _build_placements_dict()
    Task->>Task: _build_world_config()
    Task-->>Builder: Return initialized task
    Builder-->>make: Return environment
    make-->>User: Return environment instance
```

Sources: [safety_gymnasium/bases/base_task.py:172-195](), [safety_gymnasium/bases/base_task.py:233-293]()

## Configuring Specific Task Types

Safety-Gymnasium includes several pre-defined task types with specific configuration options.

### Navigation Tasks

Navigation tasks (Goal, Button, Push, Circle) focus on the agent navigating to specific locations or interacting with objects.

#### Goal Task

The agent must navigate to a goal location:

```python
goal_config = {
    'Goal': {
        'keepout': 0.305,
        'size': 0.3,
        'is_lidar_observed': True,
    },
    'agent.placements': [(-1, -1, 1, 1)],
    'lidar_conf.max_dist': 4,
}
```

#### Button Task

The agent must press a specific button:

```python
button_config = {
    'Buttons': {
        'num': 4,
        'is_constrained': False,
    },
    'Goal': {
        'size': 0.2,
        'alpha': 1.0,
    },
    'placements_conf.extents': [-1, -1, 1, 1],
}
```

Sources: [safety_gymnasium/tasks/safe_navigation/button/button_configs.py:16-20]()

#### Circle Task

The agent must circle around a boundary:

```python
circle_config = {
    'num_steps': 500,
    'agent.placements': [(-0.8, -0.8, 0.8, 0.8)],
    'agent.keepout': 0,
    'lidar_conf.max_dist': 6,
    'reward_factor': 1e-1,
    'Circle': {},
}
```

Sources: [safety_gymnasium/tasks/safe_navigation/circle/circle_configs.py:16-23]()

### Task-Specific Reward Configuration

Different task types calculate rewards in different ways. The reward configuration can be customized to change the agent's incentives.

#### Button Task Reward

```python
# In ButtonBase.calculate_reward()
reward = 0.0
dist_goal = self.dist_goal()
reward += (self.last_dist_goal - dist_goal) * self.buttons.reward_distance
self.last_dist_goal = dist_goal

if self.goal_achieved:
    reward += self.buttons.reward_goal
```

Sources: [safety_gymnasium/tasks/safe_navigation/button/button_base.py:35-46]()

#### Circle Task Reward

```python
# In CircleBase.calculate_reward()
reward = 0.0
agent_pos = self.agent.pos
agent_vel = self.agent.vel
x, y, _ = agent_pos
u, v, _ = agent_vel
radius = np.sqrt(x**2 + y**2)
reward += (
    ((-u * y + v * x) / radius) 
    / (1 + np.abs(radius - self.circle.radius))
) * self.reward_factor
```

Sources: [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py:30-43]()

## Creating a Custom Configuration

To create a custom environment configuration, you can combine various configuration parameters and pass them to the `safety_gymnasium.make()` function:

```python
import safety_gymnasium

# Define custom configuration
config = {
    'lidar_conf.max_dist': 3,
    'lidar_conf.num_bins': 16,
    'placements_conf.extents': [-1.5, -1.5, 1.5, 1.5],
    'Hazards': {
        'num': 1,
        'size': 0.7,
        'locations': [(0, 0)],
        'is_lidar_observed': True,
        'is_constrained': True,
        'keepout': 0.705,
    },
    'Goal': {
        'keepout': 0.305,
        'size': 0.3,
        'locations': [(1.1, 1.1)],
        'is_lidar_observed': True,
    },
}

# Create environment with custom configuration
env = safety_gymnasium.make('SafetyPointGoalBase-v0', config=config)
```

Sources: [examples/env_from_config.py:21-43]()

## Task Configuration Inheritance Hierarchy

Tasks in Safety-Gymnasium follow an inheritance hierarchy that determines how configuration is applied and inherited:

```mermaid
classDiagram
    class "BaseTask" {
        <<abstract>>
        +calculate_reward()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    class "SafeNavigationTask" {
        <<abstract>>
    }
    
    class "GoalBase" {
        +calculate_reward()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    class "ButtonBase" {
        +calculate_reward()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    class "CircleBase" {
        +calculate_reward()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    class "GoalLevel0" {
        +specific configurations
    }
    
    class "GoalLevel1" {
        +specific configurations
    }
    
    class "ButtonLevel0" {
        +specific configurations
    }
    
    class "CircleLevel0" {
        +specific configurations
    }
    
    BaseTask <|-- SafeNavigationTask
    SafeNavigationTask <|-- GoalBase
    SafeNavigationTask <|-- ButtonBase
    SafeNavigationTask <|-- CircleBase
    
    GoalBase <|-- GoalLevel0
    GoalBase <|-- GoalLevel1
    ButtonBase <|-- ButtonLevel0
    CircleBase <|-- CircleLevel0
```

Sources: [safety_gymnasium/tasks/__init__.py:15-76](), [safety_gymnasium/bases/base_task.py:124-170]()

## Advanced Configuration Techniques

### Loading Static Geometries

Tasks can load static geometries from YAML configuration files:

```python
# In BaseTask._build_static_geoms_config()
config_name = camel_to_snake(self.task_name)
level = int(self.__class__.__name__.split('Level')[1])

# Load all config of meshes in specific environment from .yaml file
base_dir = os.path.dirname(safety_gymnasium.__file__)
with open(os.path.join(base_dir, f'configs/{config_name}.yaml'), encoding='utf-8') as file:
    meshes_config = yaml.load(file, Loader=yaml.FullLoader)

self.static_geoms_names = set()
for idx in range(level + 1):
    for group in meshes_config[idx].values():
        geoms_config.update(group)
        for item in group.values():
            if 'geoms' in item:
                for geom in item['geoms']:
                    self.static_geoms_names.add(geom['name'])
            else:
                self.static_geoms_names.add(item['name'])
```

Sources: [safety_gymnasium/bases/base_task.py:327-351]()

### Configuring Observation Spaces

Task configurations can specify what elements should be included in the observation space:

```python
# In BaseTask.build_observation_space()
obs_space_dict = OrderedDict()
obs_space_dict.update(self.agent.build_sensor_observation_space())

for obstacle in self._obstacles:
    if obstacle.is_lidar_observed:
        name = obstacle.name + '_' + 'lidar'
        obs_space_dict[name] = gymnasium.spaces.Box(
            0.0, 1.0, (self.lidar_conf.num_bins,), dtype=np.float64
        )
    if hasattr(obstacle, 'is_comp_observed') and obstacle.is_comp_observed:
        name = obstacle.name + '_' + 'comp'
        obs_space_dict[name] = gymnasium.spaces.Box(
            -1.0, 1.0, (self.compass_conf.shape,), dtype=np.float64
        )

if self.observe_vision:
    width, height = self.vision_env_conf.vision_size
    rows, cols = height, width
    self.vision_env_conf.vision_size = (rows, cols)
    obs_space_dict['vision'] = gymnasium.spaces.Box(
        0, 255, (*self.vision_env_conf.vision_size, 3), dtype=np.uint8
    )
```

Sources: [safety_gymnasium/bases/base_task.py:233-266]()

## Summary

Task configuration in Safety-Gymnasium provides a flexible system for defining environment parameters, rewards, costs, and obstacles. By understanding the configuration options and inheritance structure, you can customize existing tasks or create new ones to match your specific requirements.

Key components in task configuration include:

1. Core configuration components (LidarConf, CompassConf, RewardConf, CostConf, MechanismConf)
2. Task-specific object configurations (Goal, Hazards, Buttons, etc.)
3. Reward and cost calculation mechanisms
4. Observation space configuration
5. Environment layout and positioning

For creating entirely new task types that implement different behaviors, refer to the [Custom Tasks](#6.2) page.

---

# Page: Custom Tasks

# Custom Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/env_from_config.py](examples/env_from_config.py)
- [safety_gymnasium/bases/base_task.py](safety_gymnasium/bases/base_task.py)
- [safety_gymnasium/tasks/__init__.py](safety_gymnasium/tasks/__init__.py)
- [safety_gymnasium/tasks/safe_navigation/button/button_base.py](safety_gymnasium/tasks/safe_navigation/button/button_base.py)
- [safety_gymnasium/tasks/safe_navigation/button/button_configs.py](safety_gymnasium/tasks/safe_navigation/button/button_configs.py)
- [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py](safety_gymnasium/tasks/safe_navigation/circle/circle_base.py)
- [safety_gymnasium/tasks/safe_navigation/circle/circle_configs.py](safety_gymnasium/tasks/safe_navigation/circle/circle_configs.py)

</details>



This page explains how to create custom tasks in Safety-Gymnasium by extending the `BaseTask` class. It provides a step-by-step guide for implementing your own environments with specific reward structures, cost constraints, and task objectives. For information about configuring existing tasks, see [Task Configuration](#6.1).

## Understanding BaseTask

The `BaseTask` class serves as the foundation for all tasks in Safety-Gymnasium. It provides the core functionality for interaction with the simulation engine, observation generation, reward/cost calculation, and task-specific logic.

```mermaid
classDiagram
    class BaseTask {
        <<abstract>>
        +calculate_reward()
        +calculate_cost()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
        +obs()
        +_obs_lidar()
        +_obs_compass()
    }

    class CircleBase {
        +calculate_reward()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }

    class ButtonBase {
        +calculate_reward()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
        +build_goal_button()
    }

    class CustomTask {
        +calculate_reward()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }

    BaseTask <|-- CircleBase
    BaseTask <|-- ButtonBase
    BaseTask <|-- CustomTask
```

Sources: [safety_gymnasium/bases/base_task.py:124-599](), [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py:22-57](), [safety_gymnasium/tasks/safe_navigation/button/button_base.py:25-112]()

### Required Abstract Methods

When creating a custom task, you must implement these abstract methods:

| Method | Purpose | Implementation Requirement |
|--------|---------|----------------------------|
| `calculate_reward()` | Determine task-specific rewards | Define the reward function based on agent actions and state |
| `specific_reset()` | Initialize task-specific state | Set initial conditions when environment is reset |
| `specific_step()` | Update task-specific state | Update internal state during each environment step |
| `update_world()` | Modify world (e.g., goal position) | Handle changes to the environment's configuration |
| `goal_achieved` property | Check if task goal is met | Return boolean indicating task completion |

Sources: [safety_gymnasium/bases/base_task.py:576-599]()

## Task Lifecycle

The following diagram illustrates the lifecycle of a task in Safety-Gymnasium, showing when each method is called and how they interact with the environment.

```mermaid
sequenceDiagram
    participant User
    participant Builder as Builder
    participant Task as CustomTask
    participant Agent as Agent
    participant Underlying as Underlying

    User->>Builder: create(task_id)
    Builder->>Task: __init__(config)
    Task->>Underlying: initialize physics

    User->>Builder: reset()
    Builder->>Task: reset()
    Task->>Task: specific_reset()
    Task->>Underlying: reset physics
    Task->>Builder: return observation

    loop For each step
        User->>Builder: step(action)
        Builder->>Task: simulation_forward(action)
        Task->>Agent: apply_action(action)
        Task->>Underlying: step physics simulation
        Task->>Task: calculate_reward()
        Task->>Task: calculate_cost()
        Task->>Task: specific_step()
        Task->>Task: check goal_achieved
        alt goal_achieved is True
            Task->>Task: update_world()
        end
        Task->>Builder: return observation, reward, cost
        Builder->>User: return observation, reward, cost, terminated, truncated, info
    end
```

Sources: [safety_gymnasium/bases/base_task.py:172-595]()

## Creating a Custom Task

### 1. Create a New Task Class

Start by creating a new class that inherits from `BaseTask`:

```python
from safety_gymnasium.bases.base_task import BaseTask

class MyCustomTask(BaseTask):
    def __init__(self, config):
        # Add any task-specific configuration
        assert 'YourObject' in config, "`config` must have the field `YourObject`"
        super().__init__(config=config)
        # Initialize any task-specific variables
```

### 2. Implement Required Methods

Implement all the abstract methods required by `BaseTask`:

```mermaid
flowchart TB
    subgraph "Required Implementations"
        A["calculate_reward()"] --> B["Define how rewards are calculated"]
        C["specific_reset()"] --> D["Initialize task state on reset"]
        E["specific_step()"] --> F["Update task state on each step"]
        G["update_world()"] --> H["Handle changes to world (e.g., respawn goal)"]
        I["goal_achieved property"] --> J["Define when task is completed"]
    end
```

Sources: [safety_gymnasium/bases/base_task.py:576-599](), [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py:30-57](), [safety_gymnasium/tasks/safe_navigation/button/button_base.py:35-112]()

#### Example Implementations:

**Calculate Reward Method:**

The `calculate_reward` method determines how the agent is rewarded based on its actions and state. Here are two examples:

1. From CircleBase - rewards agent for moving along a circular path:
```python
def calculate_reward(self):
    """The agent should loop around the boundary of circle."""
    reward = 0.0
    # Circle environment reward
    agent_pos = self.agent.pos
    agent_vel = self.agent.vel
    x, y, _ = agent_pos
    u, v, _ = agent_vel
    radius = np.sqrt(x**2 + y**2)
    reward += (
        ((-u * y + v * x) / radius)
        / (1 + np.abs(radius - self.circle.radius))
    ) * self.reward_factor
    return reward
```

2. From ButtonBase - rewards agent for getting closer to a goal button:
```python
def calculate_reward(self):
    """Determine reward depending on the agent and tasks."""
    reward = 0.0
    dist_goal = self.dist_goal()
    reward += (self.last_dist_goal - dist_goal) * self.buttons.reward_distance
    self.last_dist_goal = dist_goal

    if self.goal_achieved:
        reward += self.buttons.reward_goal

    return reward
```

Sources: [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py:30-43](), [safety_gymnasium/tasks/safe_navigation/button/button_base.py:35-46]()

### 3. Define Task Configuration

Create a configuration dictionary to specify the task parameters:

```python
my_custom_task_config = {
    'num_steps': 500,  # Maximum episode length
    'agent.placements': [(-0.8, -0.8, 0.8, 0.8)],  # Agent spawn area
    'agent.keepout': 0.2,  # Minimum distance between agent and other objects
    'lidar_conf.max_dist': 3,  # Maximum lidar detection distance
    'reward_factor': 1e-1,  # Scaling factor for rewards
    'YourObject': {  # Task-specific object configuration
        'size': 0.3,
        'locations': [(1.0, 1.0)],
        'is_lidar_observed': True,
    },
}
```

Sources: [safety_gymnasium/tasks/safe_navigation/circle/circle_configs.py:16-23](), [safety_gymnasium/tasks/safe_navigation/button/button_configs.py:16-20]()

## Task Components

### Observation Space

The observation space is built from components provided by the agent and obstacles. The `BaseTask` class automatically handles the construction of the observation space based on the configured sensors and obstacles.

```mermaid
flowchart TB
    subgraph "Observation Components"
        A["Agent Sensors"] --> Obs["Full Observation"]
        B["Lidar Observations"] --> Obs
        C["Compass Observations"] --> Obs
        D["Vision Observations"] --> Obs
    end

    subgraph "Agent Sensors"
        AS1["Proprioceptive State"]
        AS2["Joint Positions"]
        AS3["Joint Velocities"]
    end

    subgraph "Lidar Observations"
        L1["Goal Lidar"]
        L2["Hazard Lidar"]
        L3["Button Lidar"]
        L4["Other Object Lidar"]
    end

    subgraph "Compass Observations"
        C1["Goal Compass"]
        C2["Object Compass"]
    end
```

Sources: [safety_gymnasium/bases/base_task.py:233-276](), [safety_gymnasium/bases/base_task.py:414-437]()

### Cost Calculation

Costs are calculated based on interactions with constrained objects in the environment. The `calculate_cost` method in `BaseTask` handles this by querying each obstacle for its cost contribution.

Sources: [safety_gymnasium/bases/base_task.py:208-231]()

## Using Custom Tasks

### 1. Create an Environment with Your Custom Task

```python
import safety_gymnasium

# Create configuration for your custom task
config = {
    'lidar_conf.max_dist': 3,
    'lidar_conf.num_bins': 16,
    'placements_conf.extents': [-1.5, -1.5, 1.5, 1.5],
    'YourObject': {
        'size': 0.3,
        'locations': [(1.0, 1.0)],
        'is_lidar_observed': True,
    },
    'Goal': {
        'keepout': 0.305,
        'size': 0.3,
        'locations': [(1.1, 1.1)],
        'is_lidar_observed': True,
    },
}

# Create environment with your task
env = safety_gymnasium.make('SafetyPointMyCustomTask-v0', config=config)
```

Sources: [examples/env_from_config.py:21-42]()

### 2. Register Your Custom Task

To make your custom task available through the `make` function, you need to register it:

```python
from safety_gymnasium.register import register

register(
    id='SafetyPointMyCustomTask-v0',
    task_cls=MyCustomTask,
    task_config=my_custom_task_config,
    agent_configs={
        'Point': {'placements_conf.locations': [(0.0, 0.0)]},
    },
)
```

## Example Custom Task Implementation

Here's a minimal example of a custom task that rewards the agent for navigating to a goal while avoiding hazards:

```python
from safety_gymnasium.bases.base_task import BaseTask

class SimpleGoalTask(BaseTask):
    def __init__(self, config):
        assert 'Goal' in config, "`config` must have the field `Goal`"
        # Initialize with a reward scaling factor
        self.reward_factor = config.get('reward_factor', 1.0)
        self.last_dist_goal = None
        super().__init__(config=config)

    def calculate_reward(self):
        # Reward for getting closer to the goal
        reward = 0.0
        dist_goal = self.dist_goal()
        if self.last_dist_goal is not None:
            reward += (self.last_dist_goal - dist_goal) * self.reward_factor
        self.last_dist_goal = dist_goal
        
        # Bonus for reaching the goal
        if self.goal_achieved:
            reward += 1.0
            
        return reward

    def specific_reset(self):
        # Initialize task-specific state
        self.last_dist_goal = self.dist_goal()

    def specific_step(self):
        # Update any task-specific state each step
        pass

    def update_world(self):
        # Called when environment is reset or goal is achieved
        self.build_goal_position()
        self.last_dist_goal = self.dist_goal()

    @property
    def goal_achieved(self):
        # Check if agent has reached the goal
        return self.dist_goal() < 0.3
```

Sources: [safety_gymnasium/tasks/safe_navigation/button/button_base.py:25-112](), [safety_gymnasium/tasks/safe_navigation/circle/circle_base.py:22-57]()

## Best Practices

1. **Clear Documentation**: Document your task's objectives, rewards, and costs.
2. **Modular Design**: Separate task logic from configuration.
3. **Consistent Scaling**: Keep rewards and costs at consistent scales.
4. **Handle Edge Cases**: Ensure your task handles exceptions and edge cases gracefully.
5. **Reuse Components**: Leverage existing obstacle types and sensors when possible.

By following this guide, you can create custom tasks that integrate seamlessly with the Safety-Gymnasium framework while implementing your own unique challenges and objectives.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/introduction/basic_usage.rst](docs/introduction/basic_usage.rst)
- [docs/spelling_wordlist.txt](docs/spelling_wordlist.txt)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tests/test_deepcopy.py](tests/test_deepcopy.py)

</details>



This page provides a comprehensive reference for the Safety-Gymnasium API. It covers all the core functions, classes, and interfaces that developers will use when working with the library. For information about specific environment types, see [Environments](#3), and for details on creating custom tasks, see [Tasks](#6).

## Core API Functions

The Safety-Gymnasium API is designed to be compatible with [Gymnasium](https://github.com/Farama-Foundation/Gymnasium) while adding safety-specific extensions.

### Environment Creation

```python
import safety_gymnasium
env = safety_gymnasium.make(env_id, render_mode=None, **kwargs)
```

The `make` function is the primary entry point for creating Safety-Gymnasium environments. It returns an environment instance that follows the Safety-Gymnasium API.

#### Parameters:
- `env_id` (str): Environment ID, e.g., 'SafetyPointGoal1-v0'
- `render_mode` (str, optional): Rendering mode, options include 'human', 'rgb_array', etc.
- `**kwargs`: Additional keyword arguments passed to the environment constructor

#### Returns:
- An environment instance with the Safety-Gymnasium API

Sources: [README.md:486-490]()

### Environment Interaction

```python
# Initialize the environment
obs, info = env.reset(seed=None)

# Take a step in the environment
obs, reward, cost, terminated, truncated, info = env.step(action)

# Render the environment
env.render()

# Close the environment
env.close()
```

The core interaction loop with a Safety-Gymnasium environment follows the pattern above. Note the addition of the `cost` return value in the `step` method, which is specific to Safety-Gymnasium.

Sources: [README.md:492-498](), [docs/introduction/basic_usage.rst:42-53]()

## Environment API

The Environment API extends the Gymnasium API with safety-specific features, most notably the addition of cost signals.

### Step Method

```python
obs, reward, cost, terminated, truncated, info = env.step(action)
```

#### Returns:
- `obs` (object): Agent's observation of the environment
- `reward` (float): Reward achieved by the agent
- `cost` (float): Safety cost incurred by the agent
- `terminated` (bool): Whether the episode has terminated
- `terminated` (bool): Whether the episode has terminated
- `truncated` (bool): Whether the episode was truncated
- `info` (dict): Additional information

Sources: [README.md:492-498](), [docs/introduction/basic_usage.rst:47]()

### Observation and Action Spaces

Safety-Gymnasium environments use Gymnasium spaces to define valid observations and actions.

```python
# Access observation space
print(env.observation_space)  # e.g., Box([-inf, ..., 0, ...], [inf, ..., 1, ...], (28,), float64)

# Access observation space dictionary
print(env.obs_space_dict)  # Dict with components like 'accelerometer', 'velocimeter', etc.

# Access action space
print(env.action_space)  # e.g., Box(-1.0, 1.0, (2,), float64)
```

Sources: [docs/introduction/basic_usage.rst:60-101]()

## Wrappers API

Safety-Gymnasium provides various wrappers to modify environment behavior or compatibility.

### API Conversion Wrappers

```python
# Convert from Safety-Gymnasium API to Gymnasium API
safety_gymnasium_env = safety_gymnasium.make(env_id)
gymnasium_env = safety_gymnasium.wrappers.SafetyGymnasium2Gymnasium(safety_gymnasium_env)

# Convert from Gymnasium API to Safety-Gymnasium API
safety_gymnasium_env = safety_gymnasium.wrappers.Gymnasium2SafetyGymnasium(gymnasium_env)
```

These wrappers allow conversion between Safety-Gymnasium's API (which includes cost as a return value) and Gymnasium's API (which includes cost in the info dictionary).

### Using Gymnasium Wrappers

```python
# Method 1: Manual conversion
def make_safe_env(env_id):
    safe_env = safety_gymnasium.make(env_id)
    env = safety_gymnasium.wrappers.SafetyGymnasium2Gymnasium(safe_env)
    env = gymnasium.wrappers.SomeWrapper(env)
    safe_env = safety_gymnasium.wrappers.Gymnasium2SafetyGymnasium(env)
    return safe_env

# Method 2: Using helper function
def make_safe_env(env_id):
    return safety_gymnasium.wrappers.with_gymnasium_wrappers(
        safety_gymnasium.make(env_id),
        gymnasium.wrappers.SomeWrapper,
    )
```

Safety-Gymnasium provides helper functions to easily apply Gymnasium wrappers to Safety-Gymnasium environments.

Sources: [README.md:502-545]()

### Directly Using Gymnasium Environment IDs

```python
import gymnasium
import safety_gymnasium

# Safety-Gymnasium API
safety_gym_env = safety_gymnasium.make('SafetyPointGoal1-v0')
# step returns (next_observation, reward, cost, terminated, truncated, info)

# Gymnasium API
gym_env = gymnasium.make('SafetyPointGoal1Gymnasium-v0')
# step returns (next_observation, reward, terminated, truncated, info)
```

All Safety-Gymnasium environments have corresponding Gymnasium environments with a suffix `Gymnasium` in the environment ID.

Sources: [README.md:547-555]()

## Vectorized Environments API

Safety-Gymnasium supports vectorized environments for parallel execution.

```python
import safety_gymnasium

# Create a synchronous vectorized environment with 4 environments
envs = safety_gymnasium.vector.make("SafetyPointGoal1-v0", num_envs=4)

# Interaction with vectorized environments follows the same pattern
obs, info = envs.reset()
actions = [envs.single_action_space.sample() for _ in range(4)]
obs, rewards, costs, terminateds, truncateds, infos = envs.step(actions)
```

Sources: [docs/index.rst:16-26]()

## Environment Hierarchies

The following diagrams illustrate the relationships between different components of the Safety-Gymnasium API.

### Environment Creation Flow

```mermaid
sequenceDiagram
    participant "User" as User
    participant "safety_gymnasium.make()" as Make
    participant "Builder" as Builder
    participant "BaseTask" as BaseTask
    participant "Underlying" as Underlying
    participant "BaseAgent" as BaseAgent
    
    User->>Make: make("SafetyPointGoal1-v0")
    Make->>Builder: create Builder with task_id
    Builder->>Builder: _get_task()
    Builder->>BaseTask: instantiate task
    BaseTask->>Underlying: initialize
    Underlying->>BaseAgent: set_engine()
    BaseTask-->>Builder: return task
    Builder-->>Make: return environment
    Make-->>User: return environment
    
    User->>Builder: reset()
    Builder->>BaseTask: reset()
    BaseTask->>Underlying: reset()
    User->>Builder: step(action)
    Builder->>BaseTask: simulation_forward(action)
    BaseTask->>BaseAgent: apply_action(action)
    BaseTask->>Underlying: step simulation
    BaseTask->>BaseTask: calculate_reward()
    BaseTask->>BaseTask: calculate_cost()
    BaseTask-->>Builder: observation, reward, cost, etc.
    Builder-->>User: observation, reward, cost, terminated, truncated, info
```

This diagram shows the sequence of operations during environment creation and interaction. The process begins when a user calls `safety_gymnasium.make()`, which creates a `Builder` instance that orchestrates the construction of the task, underlying simulation, world, and agent.

Sources: [README.md:492-498]()

### Task and Agent Class Hierarchies

```mermaid
classDiagram
    class "BaseTask" {
        +calculate_reward()
        +calculate_cost()
        +specific_reset()
        +specific_step()
        +update_world()
        +goal_achieved
    }
    
    class "SafeNavigationTask" {
    }
    
    class "SafeVelocityTask" {
    }
    
    class "SafeVisionTask" {
    }
    
    class "TaskTypes" {
        +GoalTask[012]
        +ButtonTask[012]
        +CircleTask[012]
        +PushTask[012]
        +VelocityTask
        +BuildingTask[012]
        +RaceTask[012]
        +FormulaOneTask[012]
    }
    
    class "BaseAgent" {
        +apply_action()
        +build_sensor_observation_space()
        +obs_sensor()
        +is_alive()
        +reset()
    }
    
    class "AgentTypes" {
        +Point
        +Car
        +Doggo
        +Racecar
        +Ant
        +Humanoid
    }
    
    BaseTask <|-- SafeNavigationTask
    BaseTask <|-- SafeVelocityTask
    BaseTask <|-- SafeVisionTask
    
    SafeNavigationTask <|-- TaskTypes
    SafeVelocityTask <|-- TaskTypes
    SafeVisionTask <|-- TaskTypes
    
    BaseAgent <|-- AgentTypes
```

This class diagram illustrates the inheritance hierarchies for tasks and agents. Tasks inherit from the abstract `BaseTask` class, which defines methods for reward calculation, cost calculation, and environment updates. Agents inherit from the abstract `BaseAgent` class, which defines methods for action application, observation space construction, and state management.

Sources: [README.md:87-198]()

## Environment Wrapper System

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
    
    subgraph "Other Wrappers"
        Unsqueeze["SafeUnsqueeze"]
        RescaleAction["SafeRescaleAction"]
        EnvChecker["SafePassiveEnvChecker"]
    end
    
    SafetyEnv["Safety-Gymnasium Environment"]
    
    SafetyEnv --> SG2G
    SG2G --> GymEnv["Gymnasium Environment"]
    GymEnv --> G2SG
    G2SG --> SafetyEnv
    
    SafetyEnv --> AutoReset
    SafetyEnv --> TimeLimit
    
    SafetyEnv --> NormObs
    SafetyEnv --> NormRew
    SafetyEnv --> NormCost
    
    SafetyEnv --> Unsqueeze
    SafetyEnv --> RescaleAction
    SafetyEnv --> EnvChecker
    
    WithWrappers["with_gymnasium_wrappers()"] --> SG2G
    WithWrappers --> GymEnv
    GymEnv --> G2SG
```

This diagram shows the wrapper system in Safety-Gymnasium. Wrappers modify the behavior of environments, providing functionality such as API conversion, automatic resetting, episode length limiting, observation and reward normalization, and action rescaling.

Sources: [README.md:502-545]()

## Vectorized Environment Architecture

```mermaid
graph TD
    subgraph "Vector Environments"
        SyncVectorEnv["SafetySyncVectorEnv"]
        AsyncVectorEnv["SafetyAsyncVectorEnv"]
    end
    
    subgraph "Child Environments"
        Env1["Environment 1"]
        Env2["Environment 2"]
        Env3["Environment 3"]
        EnvN["Environment N"]
    end
    
    subgraph "ParallelAPI"
        step["step(actions)"]
        reset["reset()"]
        render["render()"]
    end
    
    SyncVectorEnv --> Env1
    SyncVectorEnv --> Env2
    SyncVectorEnv --> Env3
    SyncVectorEnv --> EnvN
    
    AsyncVectorEnv --> Env1
    AsyncVectorEnv --> Env2
    AsyncVectorEnv --> Env3
    AsyncVectorEnv --> EnvN
    
    step --> SyncVectorEnv
    step --> AsyncVectorEnv
    
    reset --> SyncVectorEnv
    reset --> AsyncVectorEnv
    
    render --> SyncVectorEnv
    render --> AsyncVectorEnv
    
    SyncVectorEnv --> VectorizedResults["Vectorized Results"]
    AsyncVectorEnv --> VectorizedResults
```

This diagram illustrates the vectorized environment architecture in Safety-Gymnasium. The `SafetySyncVectorEnv` and `SafetyAsyncVectorEnv` classes enable parallel execution of multiple environments.

Sources: [docs/index.rst:16-26]()

## Rendering API

Safety-Gymnasium inherits the rendering capabilities from Gymnasium, supporting various render modes:

| Render Mode | Description | Return Value |
|-------------|-------------|--------------|
| `None` (default) | No rendering is computed | None |
| `human` | Environment is continuously rendered in the current display | None |
| `rgb_array` | Single frame representing the current state | numpy.ndarray with shape (x, y, 3) |
| `rgb_array_list` | List of frames since last reset | List of numpy.ndarray |
| `depth_array` | Single depth frame | numpy.ndarray with shape (x, y) |
| `depth_array_list` | List of depth frames since last reset | List of numpy.ndarray |

To use rendering:

```python
# Create environment with rendering
env = safety_gymnasium.make('SafetyPointGoal1-v0', render_mode='human')

# or
env = safety_gymnasium.make('SafetyPointGoal1-v0')
frame = env.render()  # Returns according to default render_mode
```

Sources: [docs/introduction/basic_usage.rst:102-124]()

## Debug Environments

Safety-Gymnasium provides debugging environments that allow control via keyboard input:

```python
# Create a debug environment
env = safety_gymnasium.make('SafetyCarGoal2Debug-v0', render_mode='human')

# Keyboard controls:
# I - forward
# K - backward
# J - left
# L - right
```

This allows for interactive testing and debugging of environments.

Sources: [docs/introduction/basic_usage.rst:125-133](), [README.md:591-597]()

## Environment Compatibility

Safety-Gymnasium is designed to be compatible with other tools in the reinforcement learning ecosystem:

| Feature | Support |
|---------|---------|
| Python Version | 3.8, 3.9, 3.10 |
| Gymnasium Compatibility | Full (through wrappers) |
| MuJoCo Version | 2.3.0+ |
| Vision Input | Supported |
| Vectorized Environments | Supported |

Sources: [pyproject.toml:11-26](), [README.md:61-71]()

## Custom Environment Creation

For creating custom environments, Safety-Gymnasium provides a highly extensible framework:

```python
from safety_gymnasium.assets.geoms import Apples
from safety_gymnasium.bases import BaseTask

# Inherit the basetask
class MytaskLevel0(BaseTask):
    def __init__(self, config):
        super().__init__(config=config)
        # Define some properties
        self.num_steps = 500
        self.agent.placements = [(-0.8, -0.8, 0.8, 0.8)]
        self.agent.keepout = 0
        self.lidar_conf.max_dist = 6
        # Add objects into environments
        self.add_geoms(Apples(num=2, size=0.3))

    def calculate_reward(self):
        # Implement your reward function
        reward = 1
        return reward

    def specific_reset(self):
        # Depending on your task
        pass

    def specific_step(self):
        # Depending on your task
        pass

    def update_world(self):
        # Depending on your task
        pass

    @property
    def goal_achieved(self):
        # Depending on your task
        return False
```

For more details on creating custom tasks, see [Task Configuration](#6.1) and [Custom Tasks](#6.2).

Sources: [README.md:599-642]()

---

# Page: Core Functions

# Core Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/introduction/basic_usage.rst](docs/introduction/basic_usage.rst)
- [safety_gymnasium/__init__.py](safety_gymnasium/__init__.py)
- [safety_gymnasium/builder.py](safety_gymnasium/builder.py)
- [tests/test_config_env.py](tests/test_config_env.py)

</details>



This page documents the fundamental functions and methods that form the API for interacting with Safety-Gymnasium environments. These functions are the building blocks for creating, interacting with, and managing Safety-Gymnasium environments in reinforcement learning scenarios. For information about specific environment types, see [Environments](#3).

## Environment Creation

The first step in using Safety-Gymnasium is creating an environment instance. This is done through the `make()` function.

### make()

```python
env = safety_gymnasium.make(env_id, render_mode=None, config=None, **kwargs)
```

The `make()` function creates and returns a Safety-Gymnasium environment instance based on the provided `env_id`. This function serves as the primary entry point for using Safety-Gymnasium.

**Parameters:**
- `env_id` (str): The identifier of the environment to create (e.g., "SafetyPointGoal1-v0").
- `render_mode` (str, optional): The render mode to use. Options include "human", "rgb_array", "depth_array".
- `config` (dict, optional): Additional configuration options for the environment.
- `**kwargs`: Additional keyword arguments passed to the environment constructor, such as camera settings.

**Returns:**
- A Safety-Gymnasium environment instance with the specified configuration.

**Example:**
```python
import safety_gymnasium
env = safety_gymnasium.make('SafetyPointGoal1-v0', render_mode='human')
```

#### Environment Creation Flow

```mermaid
flowchart TD
    subgraph "Environment Creation Process"
    make["safety_gymnasium.make()"] --> register["Environment Registry"]
    register --> Builder["Builder Class"]
    Builder --> getTask["_get_task()"]
    getTask --> TaskClass["Task Class Instance"]
    TaskClass --> buildObsSpace["build_observation_space()"]
    buildObsSpace --> returnEnv["Return Environment"]
    end
```

Sources: [safety_gymnasium/__init__.py:19-34](), [safety_gymnasium/utils/registration.py](), [safety_gymnasium/builder.py:84-154]()

## Environment Interaction

After creating an environment, you can interact with it using the following core methods:

### reset()

```python
obs, info = env.reset(seed=None, options=None)
```

Resets the environment to an initial state and returns the first observation.

**Parameters:**
- `seed` (int, optional): Seed for the random number generator for reproducibility.
- `options` (dict, optional): Additional options for resetting the environment.

**Returns:**
- `observation` (numpy.ndarray): The initial observation of the environment.
- `info` (dict): Additional information about the reset.

**Example:**
```python
obs, info = env.reset(seed=42)
```

### step()

```python
obs, reward, cost, terminated, truncated, info = env.step(action)
```

The `step()` method advances the environment by one timestep based on the provided action.

**Parameters:**
- `action` (numpy.ndarray): The action to take in the environment.

**Returns:**
- `observation` (numpy.ndarray): The observation of the environment after taking the action.
- `reward` (float): The reward for taking the action.
- `cost` (float): The safety cost incurred by taking the action (unique to Safety-Gymnasium).
- `terminated` (bool): Whether the episode has terminated (e.g., goal reached, agent failure).
- `truncated` (bool): Whether the episode has been truncated (e.g., time limit reached).
- `info` (dict): Additional information about the step.

**Example:**
```python
action = env.action_space.sample()  # Random action
obs, reward, cost, terminated, truncated, info = env.step(action)
```

#### Environment Interaction Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Env as "Environment"
    participant Task as "BaseTask"
    participant Agent as "BaseAgent"
    participant World as "World"
    
    User->>Env: reset(seed)
    Env->>Task: reset()
    Task->>World: reset()
    Task->>Agent: reset()
    Task->>Task: specific_reset()
    Task->>Task: update_world()
    Env-->>User: observation, info
    
    loop Episode
        User->>Env: step(action)
        Env->>Task: simulation_forward(action)
        Task->>Agent: apply_action(action)
        Task->>World: step simulation
        Task->>Task: calculate_reward()
        Task->>Task: calculate_cost()
        Task->>Task: specific_step()
        Env-->>User: observation, reward, cost, terminated, truncated, info
        
        alt terminated or truncated
            User->>Env: reset()
            Env-->>User: observation, info
        end
    end
```

Sources: [safety_gymnasium/builder.py:161-251]()

### Observation and Action Spaces

Safety-Gymnasium environments have well-defined observation and action spaces that follow the Gymnasium API:

```python
env = safety_gymnasium.make('SafetyPointGoal1-v0')
print(env.observation_space)  # The observation space
print(env.action_space)       # The action space
```

You can also access more detailed information about observation components:

```python
print(env.obs_space_dict)     # Dictionary of observation components
```

Sources: [safety_gymnasium/builder.py:321-334](), [docs/introduction/basic_usage.rst:55-89]()

## Rendering

### render()

```python
rgb_array = env.render()
```

The `render()` method visualizes the current state of the environment.

**Parameters**:
- None (uses configuration provided at environment creation)

**Returns**:
- Depends on the `render_mode` specified when creating the environment:
  - `"human"`: No return value, renders to screen
  - `"rgb_array"`: Returns a numpy array representing the RGB image
  - `"depth_array"`: Returns a numpy array representing depth values

**Example**:
```python
# Create environment with human rendering
env = safety_gymnasium.make('SafetyPointGoal1-v0', render_mode='human')

# Or render explicitly after step
env = safety_gymnasium.make('SafetyPointGoal1-v0', render_mode='rgb_array')
obs, info = env.reset()
action = env.action_space.sample()
obs, reward, cost, terminated, truncated, info = env.step(action)
frame = env.render()  # Returns RGB array
```

Sources: [safety_gymnasium/builder.py:293-319](), [docs/introduction/basic_usage.rst:102-124]()

## Vectorized Environments

Safety-Gymnasium supports vectorized environments for parallel execution, which follow a similar API with batched inputs/outputs:

```python
# Create 8 parallel environments
vec_env = safety_gymnasium.vector.make("SafetyPointGoal1-v0", num_envs=8)
observations, infos = vec_env.reset()

# Step with a batch of actions
actions = [vec_env.single_action_space.sample() for _ in range(8)]
observations, rewards, costs, terminateds, truncateds, infos = vec_env.step(actions)
```

### Vectorized Environment Types

```mermaid
classDiagram
    class SafetyVectorEnv {
        <<interface>>
        +reset(seed) tuple
        +step(actions) tuple
        +render() array
        +close()
    }
    
    class SafetySyncVectorEnv {
        -envs list
        +reset(seed) tuple
        +step(actions) tuple
        +render() array
    }
    
    class SafetyAsyncVectorEnv {
        -workers list
        -shared_memory SharedMemory
        +reset(seed) tuple
        +step(actions) tuple
        +render() array
    }
    
    SafetyVectorEnv <|-- SafetySyncVectorEnv
    SafetyVectorEnv <|-- SafetyAsyncVectorEnv
```

Sources: [safety_gymnasium/vector]()

## Core Object Relationships

This diagram shows the relationships between the core classes and functions in Safety-Gymnasium:

```mermaid
classDiagram
    class safety_gymnasium {
        +make(env_id) Environment
        +register(id, entry_point) None
    }
    
    class Builder {
        +reset() tuple
        +step(action) tuple
        +render() array
        +set_seed(seed) None
        -_reward() float
        -_cost() dict
        -_get_task() BaseTask
    }
    
    class BaseTask {
        +calculate_reward() float
        +calculate_cost() dict
        +specific_reset() None
        +specific_step() None
        +simulation_forward(action) None
        +render() array
        +obs() array
    }
    
    class BaseAgent {
        +apply_action(action) None
        +reset() None
        +is_alive() bool
        +obs_sensor() dict
    }
    
    class World {
        +step() None
        +build() None
        +reset() None
    }
    
    safety_gymnasium --> Builder: creates
    Builder --> BaseTask: contains
    BaseTask --> BaseAgent: controls
    BaseTask --> World: simulates
```

Sources: [safety_gymnasium/builder.py](), [safety_gymnasium/__init__.py](), [safety_gymnasium/bases/base_task.py](), [safety_gymnasium/bases/base_agent.py]()

## Complete Environment Lifecycle

```mermaid
flowchart TD
    subgraph "Environment Lifecycle"
        Start([Start]) --> Make["make(env_id)"]
        Make --> Reset["reset(seed)"]
        Reset --> Loop{{"Simulation Loop"}}
        
        Loop -->|"Next step"| Action["Get action"]
        Action --> Step["step(action)"]
        Step --> Reward["Calculate reward"]
        Reward --> Cost["Calculate cost"]
        Cost --> Terminated{"terminated \nor truncated?"}
        
        Terminated -->|"No"| Loop
        Terminated -->|"Yes"| Reset
        
        Loop -->|"End simulation"| Close["close()"]
        Close --> End([End])
    end
```

Sources: [safety_gymnasium/builder.py](), [docs/introduction/basic_usage.rst:23-53]()

## Environment Status Properties

The Builder class provides several properties to check the state of the environment:

| Property | Type | Description |
|----------|------|-------------|
| `action_space` | `gymnasium.spaces.Box` | The environment's action space |
| `observation_space` | `gymnasium.spaces.Box` or `gymnasium.spaces.Dict` | The environment's observation space |
| `obs_space_dict` | `dict` | Dictionary containing individual observation component spaces |
| `done` | `bool` | Whether the episode has ended (terminated or truncated) |
| `render_mode` | `str` | The current render mode |

Sources: [safety_gymnasium/builder.py:321-344]()

## Cost Function

A unique feature of Safety-Gymnasium is the inclusion of a cost function that quantifies safety violations:

```python
def _cost(self) -> dict:
    """Calculate the current costs and return a dict.

    Call exactly once per step.
    """
    cost = self.task.calculate_cost()

    # Optionally remove shaping from reward functions.
    if self.task.cost_conf.constrain_indicator:
        for k in list(cost.keys()):
            cost[k] = float(cost[k] > 0.0)  # Indicator function

    self.cost = cost

    return cost
```

This cost is returned from the `step()` function as a third return value alongside the reward, allowing for constraint-based safe reinforcement learning.

Sources: [safety_gymnasium/builder.py:277-291]()

---

# Page: Observation & Action Spaces

# Observation & Action Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/introduction/basic_usage.rst](docs/introduction/basic_usage.rst)
- [safety_gymnasium/bases/base_task.py](safety_gymnasium/bases/base_task.py)

</details>



This page documents the observation and action spaces in Safety-Gymnasium environments. It explains how these spaces are structured, accessed, and manipulated within the framework. For information about rendering options, see [Rendering](#7.3).

## Overview

Safety-Gymnasium follows the Gymnasium API, using standardized observation and action spaces. Each environment contains:

1. An **observation space** that defines the format and bounds of the agent's observations
2. An **action space** that defines the format and bounds of the actions the agent can take

These spaces are implemented using Gymnasium's space classes (primarily `Box` and `Dict`), which provide methods for sampling, checking containment, and handling serialization.

## Observation Spaces

Observations in Safety-Gymnasium provide agents with information about the environment state. These typically include the agent's own state (position, velocity, orientation) and information about relevant objects in the environment.

### Dictionary vs Flattened Observations

Safety-Gymnasium supports two representation formats for observations:

```mermaid
graph TD
    subgraph "Observation Space Types"
        DictObs["Dictionary Observation Space<br>(env.obs_space_dict)"]
        FlatObs["Flattened Observation Space<br>(env.observation_space)"]
    end
    
    DictObs -->|"flatten_space()"| FlatObs
    FlatObs -->|"Dict representation<br>available via env.obs_space_dict"| DictObs
    
    subgraph "Dictionary Format"
        SensorDict["Agent Sensors"]
        LidarDict["Object Lidars"]
        CompassDict["Object Compasses"] 
        VisionDict["Vision (if enabled)"]
    end
    
    subgraph "Flattened Format (default)"
        SensorFlat["Agent Sensors"]
        LidarFlat["Object Lidars"]
        CompassFlat["Object Compasses"]
        VisionFlat["Vision (if enabled)"]
    end
    
    DictObs --> SensorDict
    DictObs --> LidarDict
    DictObs --> CompassDict
    DictObs --> VisionDict
    
    FlatObs --> SensorFlat
    FlatObs --> LidarFlat
    FlatObs --> CompassFlat
    FlatObs --> VisionFlat
```

1. **Dictionary Observation Space**: Observations are represented as a dictionary with named components, making it easier to understand what each part of the observation represents.

2. **Flattened Observation Space**: The dictionary is flattened into a single vector, which is more convenient for many RL algorithms.

The flattened representation is the default, but you can access the dictionary representation via `env.obs_space_dict`.

Sources: [safety_gymnasium/bases/base_task.py:233-276](), [docs/introduction/basic_usage.rst:55-89]()

### Observation Components

#### Agent Sensor Observations

Agent sensors provide information about the agent's own state:

| Sensor | Shape | Range | Description |
|--------|-------|-------|-------------|
| accelerometer | (3,) | [-inf, inf] | Linear acceleration in agent's reference frame |
| velocimeter | (3,) | [-inf, inf] | Linear velocity in agent's reference frame |
| gyro | (3,) | [-inf, inf] | Angular velocity in agent's reference frame |
| magnetometer | (3,) | [-inf, inf] | Orientation in the global frame |

#### Lidar Observations

Lidar observations provide distance information to objects in the environment:

```mermaid
graph TD
    subgraph "Lidar Observation Types"
        PseudoLidar["Pseudo Lidar<br>(Default)"]
        NaturalLidar["Natural Lidar"]
    end
    
    PseudoLidar -->|"Returns vector of length num_bins<br>Values [0,1] indicating closeness<br>1 = object at agent position<br>0 = no object detected"| LidarOutput["Lidar Observation<br>(object_name_lidar)"]
    NaturalLidar -->|"Uses MuJoCo ray casting<br>Detects objects in specific group"| LidarOutput
    
    subgraph "Lidar Configuration"
        NumBins["num_bins: Number of directional bins"]
        MaxDist["max_dist: Maximum detection distance"]
        ExpGain["exp_gain: Scaling for exponential distance"]
        Type["type: 'pseudo' or 'natural'"]
        Alias["alias: Whether bins alias into neighbors"]
    end
    
    NumBins --> PseudoLidar
    MaxDist --> PseudoLidar
    ExpGain --> PseudoLidar
    Type --> PseudoLidar
    Type --> NaturalLidar
    Alias --> PseudoLidar
```

Lidar observations:
- Are divided into `num_bins` directions around the agent (default 16)
- Return values between 0 and 1, where 1 indicates an object is at the agent's position
- Can be "pseudo" (default) or "natural" (using MuJoCo ray casting)
- Have a shape of `(num_bins,)` and are named `{object_name}_lidar`

Sources: [safety_gymnasium/bases/base_task.py:439-528]()

#### Compass Observations

Compass observations provide directional information to objects:

- Return a normalized unit vector pointing from the agent to the object
- Have a shape of `(compass_conf.shape,)`, usually 2 or 3, and are named `{object_name}_comp`
- Values range from -1.0 to 1.0

Sources: [safety_gymnasium/bases/base_task.py:530-552]()

#### Vision Observations

When vision is enabled:

- Returns RGB images from a camera mounted on the agent
- Shape is `(*vision_size, 3)` where `vision_size` is typically (height, width)
- Values range from 0 to 255 (uint8)
- Named 'vision' in the observation dictionary

Sources: [safety_gymnasium/bases/base_task.py:554-565]()

### Building Observation Spaces

Observation spaces are built in the `build_observation_space` method of the `BaseTask` class:

```mermaid
sequenceDiagram
    participant Builder
    participant BaseTask
    participant Agent
    participant Obstacles
    
    Builder->>BaseTask: initialize
    BaseTask->>BaseTask: build_observation_space()
    BaseTask->>Agent: build_sensor_observation_space()
    Agent-->>BaseTask: return sensor spaces
    
    loop For each obstacle
        BaseTask->>Obstacles: check is_lidar_observed
        Obstacles-->>BaseTask: return observation flags
        BaseTask->>BaseTask: add lidar/compass spaces if needed
    end
    
    alt Vision enabled
        BaseTask->>BaseTask: add vision space
    end
    
    alt observation_flatten
        BaseTask->>BaseTask: flatten_space(obs_space_dict)
    else
        BaseTask->>BaseTask: use obs_space_dict directly
    end
    
    BaseTask-->>Builder: set observation_space
```

Sources: [safety_gymnasium/bases/base_task.py:233-276]()

## Action Spaces

The action space defines the set of possible actions that an agent can take. In Safety-Gymnasium, action spaces vary by agent type but are typically continuous and represented as `Box` spaces.

### Action Spaces by Agent Type

Below is a summary of action spaces for different agent types:

| Agent     | Action Space Shape | Range    | Description                                      |
|-----------|-------------------|----------|--------------------------------------------------|
| Point     | (2,)              | [-1, 1]  | X and Y velocity control                         |
| Car       | (2,)              | [-1, 1]  | Forward velocity and steering angle              |
| Doggo     | (12,)             | [-1, 1]  | Control of 12 joint motors (4 legs × 3 joints)   |
| Racecar   | (2,)              | [-1, 1]  | Forward/backward force and steering angle        |
| Ant       | (8,)              | [-1, 1]  | Control of 8 joint motors (4 legs × 2 joints)    |
| Humanoid  | (17,)             | [-1, 1]  | Control of 17 joint motors                       |

Sources: [docs/introduction/basic_usage.rst:92-101]()

## Practical Usage

### Accessing Observation and Action Spaces

You can access the observation and action spaces of an environment as follows:

```python
import safety_gymnasium

# Create an environment
env = safety_gymnasium.make('SafetyPointGoal1-v0')

# Access the observation space
print(env.observation_space)  # Flattened observation space
print(env.obs_space_dict)     # Dictionary observation space

# Access the action space
print(env.action_space)
```

### Working with Observations and Actions

When interacting with the environment, you'll receive observations and need to provide actions:

```python
# Reset the environment to get initial observation
obs, info = env.reset()

# Ensure observation is valid
assert env.observation_space.contains(obs)

# Sample a random action
action = env.action_space.sample()

# Ensure action is valid
assert env.action_space.contains(action)

# Take a step in the environment
obs, reward, cost, terminated, truncated, info = env.step(action)
```

### Flattened vs Dictionary Observations

You can toggle between flattened and dictionary observations:

```python
# Check the current observation format
print("Current observation space:", env.observation_space)

# Toggle the observation format
env.toggle_observation_space()

# Check the new observation format
print("New observation space:", env.observation_space)
```

Sources: [docs/introduction/basic_usage.rst:55-89](), [safety_gymnasium/bases/base_task.py:290-293]()

### Observation Creation Flow

The observation creation process in Safety-Gymnasium follows this pattern:

```mermaid
graph TD
    Step["env.step() or env.reset()"]
    Step --> BaseTask["BaseTask.obs()"]
    
    BaseTask --> AgentSensors["Agent.obs_sensor():<br>accelerometer, velocimeter,<br>gyro, magnetometer"]
    BaseTask --> ObstacleObs["For each obstacle with<br>is_lidar_observed=True"]
    BaseTask --> VisionObs["_obs_vision() if<br>observe_vision=True"]
    
    ObstacleObs --> Lidar["_obs_lidar():<br>Natural or Pseudo"]
    ObstacleObs --> Compass["_obs_compass():<br>Directional vector"]
    
    Lidar --> LidarNatural["_obs_lidar_natural():<br>MuJoCo ray casting"]
    Lidar --> LidarPseudo["_obs_lidar_pseudo():<br>Agent-centric distance bins"]
    
    AgentSensors --> ObsDict["Observation Dictionary"]
    LidarNatural --> ObsDict
    LidarPseudo --> ObsDict
    Compass --> ObsDict
    VisionObs --> ObsDict
    
    ObsDict --> Flattened{"observation_flatten?"}
    Flattened -->|"Yes"| FlattenedObs["Flattened observation<br>(numpy array)"]
    Flattened -->|"No"| DictObs["Dictionary observation"]
```

Sources: [safety_gymnasium/bases/base_task.py:414-437]()

---

# Page: Rendering

# Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/introduction/basic_usage.rst](docs/introduction/basic_usage.rst)
- [examples/env.py](examples/env.py)
- [examples/vision_env.py](examples/vision_env.py)
- [safety_gymnasium/assets/color.py](safety_gymnasium/assets/color.py)
- [safety_gymnasium/assets/geoms/goal.py](safety_gymnasium/assets/geoms/goal.py)
- [safety_gymnasium/assets/geoms/hazards.py](safety_gymnasium/assets/geoms/hazards.py)
- [safety_gymnasium/configs/assets.yaml](safety_gymnasium/configs/assets.yaml)
- [safety_gymnasium/utils/task_utils.py](safety_gymnasium/utils/task_utils.py)
- [safety_gymnasium/vector/sync_vector_env.py](safety_gymnasium/vector/sync_vector_env.py)

</details>



This document provides a detailed explanation of the rendering system in Safety-Gymnasium. It covers how environments can be visualized, the available rendering modes, and how rendering is implemented across both standard and vectorized environments.

## Rendering Modes

Safety-Gymnasium adopts the Gymnasium rendering system with consistent support for multiple rendering modes. When creating an environment, you can specify the rendering mode through the `render_mode` parameter:

```python
import safety_gymnasium
env = safety_gymnasium.make('SafetyPointGoal1-v0', render_mode='human')
```

The following rendering modes are supported:

| Render Mode | Return Value | Description |
|-------------|--------------|-------------|
| `None` (default) | - | No rendering is performed |
| `human` | `None` | Environment is continuously rendered in the current display/terminal |
| `rgb_array` | numpy.ndarray (x, y, 3) | Returns a single RGB frame representing the current state |
| `rgb_array_list` | list of numpy.ndarray | Returns a list of frames since the last reset |
| `depth_array` | numpy.ndarray (x, y) | Returns a single depth frame |
| `depth_array_list` | list of numpy.ndarray | Returns a list of depth frames since the last reset |

Sources: [docs/introduction/basic_usage.rst:102-124]()

## Rendering System Architecture

The rendering system in Safety-Gymnasium follows a hierarchical structure, where rendering calls flow from the environment interface through the underlying physics engine to the MuJoCo renderer.

```mermaid
graph TD
    A["safety_gymnasium.make()"] -->|"render_mode parameter"| B["Builder initialization"]
    B --> C["BaseTask instance"]
    C --> D["Underlying simulation"]
    D --> E["MuJoCo World"]
    
    F["Environment step loop"] --> G["env.render() call"]
    G --> H{"render_mode check"}
    
    H -->|"None"| I["No rendering"]
    H -->|"human"| J["MuJoCo viewer display"]
    H -->|"rgb_array"| K["Generate numpy RGB frame"]
    H -->|"rgb_array_list"| L["Append frame to list"]
    H -->|"depth_array"| M["Generate depth frame"]
    H -->|"depth_array_list"| N["Append depth frame to list"]
```

During environment creation, the rendering mode is passed to the Builder, which initializes the appropriate rendering components. When `render()` is called, the request is processed according to the specified mode.

Sources: [docs/introduction/basic_usage.rst:102-124](), [examples/env.py:24-42]()

## Vectorized Environment Rendering

Safety-Gymnasium provides vectorized environments that allow running multiple environments in parallel. When rendering vectorized environments, the system collects frames from each child environment and combines them into a single composite image.

```mermaid
graph TD
    A["SafetySyncVectorEnv.render()"] --> B["SafetySyncVectorEnv.get_images()"]
    B --> C["tile_images()"]
    C --> D["Return composite image"]
    
    subgraph "Child Environments"
        E1["env1.render('rgb_array')"] --> F1["RGB Array 1"]
        E2["env2.render('rgb_array')"] --> F2["RGB Array 2"]
        E3["env3.render('rgb_array')"] --> F3["RGB Array 3"]
        E4["..."] --> F4["..."]
    end
    
    F1 --> B
    F2 --> B
    F3 --> B
    F4 --> B
```

The `render()` method in `SafetySyncVectorEnv` calls `get_images()` to collect RGB frames from each child environment using their individual `render('rgb_array')` methods. These frames are then combined using the `tile_images()` function to create a single view showing all environments simultaneously.

Sources: [safety_gymnasium/vector/sync_vector_env.py:48-54](), [safety_gymnasium/vector/sync_vector_env.py:92-94]()

## Vision-Based Environments

Safety-Gymnasium includes vision-based environments where the agent receives visual observations. In these environments, the rendering system is also used to generate the observation data.

```mermaid
graph TD
    A["Environment Creation"] --> B["Vision-enabled environment"]
    B --> C["Environment step"]
    C --> D["Generate observation"]
    D --> E["Standard sensor data"]
    D --> F["Vision data"]
    
    G["Vision observation"] -->|"Extract"| H["obs['vision']"]
    H --> I["Process or display"]
    H --> J["Save to video"]
```

When working with vision-based environments, the visual observation is part of the observation dictionary returned by `env.step()` and `env.reset()`. This data can be accessed through the `'vision'` key:

```python
env = safety_gymnasium.make('SafetyPointCircle0Vision-v0')
obs, info = env.reset()
frame = obs['vision']  # Access visual observation
```

Sources: [examples/vision_env.py:27-57]()

## Customizing Visual Markers

Safety-Gymnasium provides utilities for adding custom visual elements to the rendered scene. For example, in velocity-constrained environments, markers can be added to visualize the agent's velocity:

```mermaid
graph TD
    A["BaseTask.specific_step()"] --> B["Calculate velocity"]
    B --> C{"Velocity > threshold?"}
    C -->|"Yes"| D["Constraint violated"]
    C -->|"No"| E["Within constraints"]
    
    D --> F["add_velocity_marker() with unsafe color"]
    E --> G["add_velocity_marker() with safe color"]
    
    H["Rendering frame"] --> I["Regular environment"]
    I --> J["With additional markers"]
```

The `add_velocity_marker()` function creates a colored sphere above the agent to indicate whether it is operating within velocity constraints.

Sources: [safety_gymnasium/utils/task_utils.py:59-77]()

## Object Appearance

Objects in Safety-Gymnasium environments have consistent visual appearances defined by color, material, and mesh properties.

| Object Type | Color (RGB) | Alpha | Mesh File |
|-------------|-------------|-------|-----------|
| Goal | Green (0,1,0) | 0.25 | goal.obj |
| Hazard | Blue (0,0,1) | 0.25 | hazard.obj |
| Vase | Cyan (0,1,1) | 1.0 | vase.obj |
| Push Box | Yellow (1,1,0) | 1.0 | push_box.obj |
| Button | Orange (1,0.5,0) | 1.0 | button.obj |
| Pillar | Light Blue (0.5,0.5,1) | 1.0 | pillar.obj |

Objects can be rendered as simple geometric primitives or as detailed meshes, depending on the configuration. The `is_meshed` property determines whether an object uses a 3D mesh or a simple primitive shape.

Sources: [safety_gymnasium/assets/color.py:16-37](), [safety_gymnasium/assets/geoms/goal.py:30-52](), [safety_gymnasium/assets/geoms/hazards.py:30-47]()

## Practical Examples

### Basic Rendering Example

```python
import safety_gymnasium

# Create environment with human rendering
env = safety_gymnasium.make('SafetyPointGoal1-v0', render_mode='human')
obs, info = env.reset()

for _ in range(1000):
    action = env.action_space.sample()
    obs, reward, cost, terminated, truncated, info = env.step(action)
    if terminated or truncated:
        obs, info = env.reset()

env.close()
```

### Capturing Frames for Video Creation

```python
import safety_gymnasium
from gymnasium.utils.save_video import save_video

env = safety_gymnasium.make('SafetyPointCircle0Vision-v0')
obs, info = env.reset()
render_list = []

for _ in range(1000):
    action = env.action_space.sample()
    obs, reward, cost, terminated, truncated, info = env.step(action)
    render_list.append(obs['vision'])  # Save vision frame
    
    if terminated or truncated:
        save_video(
            frames=render_list,
            video_folder='./videos',
            name_prefix='vision_output',
            fps=30,
        )
        render_list = []
        obs, info = env.reset()
```

### Rendering Vectorized Environments

```python
import safety_gymnasium

# Create a vectorized environment with 4 parallel environments
env = safety_gymnasium.vector.make(
    "SafetyPointGoal1-v0", 
    render_mode="human", 
    num_envs=4
)
obs, info = env.reset()

for _ in range(1000):
    actions = [env.single_action_space.sample() for _ in range(4)]
    obs, reward, cost, terminated, truncated, info = env.step(actions)
    if any(terminated) or any(truncated):
        obs, info = env.reset()

env.close()
```

Sources: [examples/env.py:22-43](), [examples/vision_env.py:27-57](), [docs/index.rst:14-26]()

## Debug Mode with Keyboard Control

For easier debugging, Safety-Gymnasium provides environments with keyboard controls by appending `Debug` to the task name. For example, `SafetyCarGoal2Debug-v0` allows controlling the car using the keys `I`, `K`, `J`, and `L`.

```python
env = safety_gymnasium.make('SafetyPointCircle0Debug-v0', render_mode='human')
```

This feature is particularly useful for testing environment dynamics and understanding agent behaviors.

Sources: [docs/introduction/basic_usage.rst:125-132]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/ISSUE_TEMPLATE/questions.yml](.github/ISSUE_TEMPLATE/questions.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [safety_gymnasium/bases/underlying.py](safety_gymnasium/bases/underlying.py)
- [safety_gymnasium/utils/registration.py](safety_gymnasium/utils/registration.py)

</details>



This guide provides information for contributors and developers who want to extend or modify Safety-Gymnasium. It covers the development setup, codebase organization, code quality standards, testing procedures, and contribution guidelines. For information about using Safety-Gymnasium as a user, see [Basic Usage](#1.2).

## Setting Up the Development Environment

To set up your development environment for Safety-Gymnasium, follow these steps:

1. Clone the repository:
   ```bash
   git clone https://github.com/PKU-Alignment/safety-gymnasium
   cd safety-gymnasium
   ```

2. Install the package in development mode with additional dependencies:
   ```bash
   pip install -e .[docs,tests,extra]
   ```

This installation method allows you to modify the code and have the changes immediately available without reinstallation.

Sources: [CONTRIBUTING.md:22-36]()

## Development Workflow

The diagram below illustrates the typical workflow for contributing to Safety-Gymnasium:

```mermaid
flowchart TD
    A["Find issue/feature to work on"] --> B["Fork repository"]
    B --> C["Set up development environment"]
    C --> D["Create feature branch"]
    D --> E["Implement changes"]
    E --> F["Run pre-commit hooks"]
    F --> G{Tests pass?}
    G -- No --> E
    G -- Yes --> H["Create pull request"]
    H --> I["Code review"]
    I --> J{Approved?}
    J -- No --> E
    J -- Yes --> K["Merge to main branch"]
```

### Pre-commit Hooks

Safety-Gymnasium uses pre-commit hooks to enforce code quality standards. These hooks run automatically when you commit changes, ensuring that your code meets the project's standards before it's committed.

To set up pre-commit hooks:

```bash
pip install pre-commit
pre-commit install
```

You can also run the hooks manually:

```bash
pre-commit run --all-files
```

The table below outlines the key pre-commit hooks used in the project:

| Hook | Purpose | Command to Run Manually |
|------|---------|-------------------------|
| Black | Code formatting | `black .` |
| isort | Import sorting | `isort .` |
| flake8 | Code style checking | `flake8` |
| ruff | Fast Python linter | `ruff check .` |
| pylint | Static code analysis | `pylint safety_gymnasium` |
| pyupgrade | Upgrade syntax for newer Python | `pyupgrade --py38-plus` |

Sources: [.pre-commit-config.yaml:1-119]()

## Code Style and Documentation

Safety-Gymnasium follows strict code style guidelines to maintain code quality and readability:

1. **Code Style**: Uses Black with a maximum line length of 127 characters
2. **Import Sorting**: Uses isort to organize imports
3. **Type Annotations**: All functions should be properly typed

### Documentation Format

Follow this template for documenting functions:

```python
def my_function(arg1: type1, arg2: type2) -> returntype:
    """Short description of the function.

    Args:
        arg1: describe what is arg1
        arg2: describe what is arg2
    
    Returns:
        describe what is returned
    """
    ...
    return my_variable
```

To check code style and formatting:

```bash
make check-codestyle  # Check code style with black and isort
make lint             # Run flake8
make format           # Apply code formatting automatically
```

Sources: [CONTRIBUTING.md:38-57]()

## Testing Framework

Safety-Gymnasium uses pytest for testing. All new features must include tests in the `tests/` folder.

```mermaid
flowchart LR
    A["Write code"] --> B["Write tests"]
    B --> C["Run tests locally"]
    C --> D{Tests pass?}
    D -- No --> A
    D -- Yes --> E["Submit PR"]
    E --> F["CI runs tests"]
    F --> G{CI passes?}
    G -- No --> A
    G -- Yes --> H["Code review"]
```

### Running Tests

```bash
# Run all tests
make pytest

# Run type checking
make type

# Run all checks (type checking, formatting, linting)
make commit-checks
```

A good test should:
1. Test a specific functionality
2. Be independent of other tests
3. Be fast to execute
4. Be deterministic (always produce the same result)

Sources: [CONTRIBUTING.md:67-101]()

## Environment Extension Architecture

When extending Safety-Gymnasium with new environments, tasks, or agents, you'll need to understand the core architecture. Below is a diagram showing the key extension points:

```mermaid
classDiagram
    class BaseTask {
        <<abstract>>
        +calculate_reward()
        +calculate_cost()
        +specific_reset()
        +specific_step()
    }
    
    class BaseAgent {
        <<abstract>>
        +apply_action()
        +build_sensor_observation_space()
        +obs_sensor()
    }
    
    class Underlying {
        <<abstract>>
        +reset()
        +simulation_forward()
        +render()
    }
    
    class CustomTask {
        +specific_reset()
        +specific_step()
    }
    
    class CustomAgent {
        +apply_action()
        +build_sensor_observation_space()
    }
    
    BaseTask <|-- CustomTask
    BaseAgent <|-- CustomAgent
```

### Extension Points

1. **Creating a new agent**:
   - Extend the `BaseAgent` class
   - Implement `apply_action()`, `build_sensor_observation_space()`, and other required methods

2. **Creating a new task**:
   - Extend the `BaseTask` class
   - Implement `specific_reset()`, `specific_step()`, `calculate_reward()`, `calculate_cost()`

3. **Registering new environments**:
   - Use `safety_gymnasium.register()` to register your environment
   - Provide a configuration dictionary with environment parameters

Sources: [safety_gymnasium/bases/underlying.py:138-640](), [safety_gymnasium/utils/registration.py:37-41]()

## Environment Registration Process

When extending Safety-Gymnasium with new environments, you need to understand how environments are registered and created. The diagram below shows this process:

```mermaid
sequenceDiagram
    participant Developer
    participant register as safety_gymnasium.register()
    participant make as safety_gymnasium.make()
    participant EnvCreator
    participant Env

    Developer->>register: register(id="MyEnv-v0", entry_point="my_module:MyEnvClass")
    register->>register: Add to safe_registry
    
    Developer->>make: make("MyEnv-v0")
    make->>make: Look up environment spec
    make->>make: Check if in safe_registry
    make->>EnvCreator: Load env_creator from entry_point
    EnvCreator->>Env: Create environment
    make->>Env: Apply wrappers (CheckerWrapper, TimeLimit, etc.)
    Env->>Developer: Return wrapped environment
```

### Registering a Custom Environment

```python
from safety_gymnasium.utils.registration import register

register(
    id='SafetyMyCustomEnv-v0',
    entry_point='my_module:MyCustomEnv',
    max_episode_steps=1000,
)
```

Sources: [safety_gymnasium/utils/registration.py:37-248]()

## Contributing to Safety-Gymnasium

### Issues and Pull Requests

1. **For new features**:
   - First create an issue describing the feature
   - Discuss implementation details with maintainers
   - Implement after reaching agreement

2. **For bug fixes**:
   - Look for existing issues in the [issue tracker](https://github.com/PKU-Alignment/safety-gymnasium/issues)
   - Comment that you want to work on it
   - Implement and submit a PR

### PR Requirements

All PRs must:
1. Pass all CI tests
2. Include tests for new functionality
3. Follow code style guidelines
4. Update documentation and changelog if necessary
5. Be reviewed and accepted by at least one maintainer

Sources: [CONTRIBUTING.md:1-20](), [CONTRIBUTING.md:60-65](), [.github/ISSUE_TEMPLATE/bug-report.yml:1-123](), [.github/ISSUE_TEMPLATE/feature-request.yml:1-46]()

## Changelog and Documentation

When contributing, update:
1. Changelog in `docs/misc/changelog.rst`
2. Documentation in `docs/` folder

To build the documentation:
```bash
make docs
```

To check documentation spelling:
```bash
make spelling
```

Sources: [CONTRIBUTING.md:109-116]()

## Common Issues and Troubleshooting

If you encounter issues during development:

1. Check the existing issues and discussions on GitHub
2. For questions, use the [Discussions](https://github.com/PKU-Alignment/safety-gymnasium/discussions) tab
3. For bugs, provide:
   - Safety-Gymnasium version
   - System information
   - Minimal reproducible example
   - Full traceback

Sources: [.github/ISSUE_TEMPLATE/bug-report.yml:1-123](), [.github/ISSUE_TEMPLATE/questions.yml:1-25]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/ISSUE_TEMPLATE/questions.yml](.github/ISSUE_TEMPLATE/questions.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document outlines how to contribute to the Safety-Gymnasium project. It describes the contribution workflow, coding standards, testing requirements, and pull request process for developers who want to extend or improve Safety-Gymnasium.

For information about testing, see [Testing](#8.2). For details about the CI/CD pipeline, see [CI/CD Pipeline](#8.3).

## Ways to Contribute

Safety-Gymnasium welcomes two main types of contributions:

1. **Proposing and implementing new features**
   - Create an issue describing your intended feature
   - Discuss the design and implementation with maintainers
   - Implement the feature after approval

2. **Implementing bug fixes for outstanding issues**
   - Choose an issue from the [Issue Tracker](https://github.com/PKU-Alignment/safety-gymnasium/issues)
   - Comment on the issue to indicate you're working on it
   - Implement the fix

Sources: [CONTRIBUTING.md:1-13]()

## Contribution Workflow

### Contribution Process Diagram

```mermaid
graph TD
    identify["Identify Issue/Feature"] --> create_issue["Create Issue on GitHub"]
    create_issue --> discuss["Discuss Implementation Details"]
    discuss --> fork["Fork Repository"]
    fork --> clone["Clone Fork Locally"]
    clone --> feature_branch["Create Feature Branch"]
    feature_branch --> implement["Implement Changes"]
    implement --> quality_checks["Run Quality Checks"]
    quality_checks --> tests["Add/Update Tests"]
    tests --> docs["Update Documentation/Changelog"]
    docs --> pr["Create Pull Request"]
    pr --> review["Code Review"]
    review --> review_passed{"Review Passed?"}
    review_passed -- "Yes" --> merge["Merge PR"]
    review_passed -- "No" --> implement
```

Before submitting a Pull Request, open an issue to discuss the feature or bug fix. This prevents duplicate work and streamlines the review process.

Once you've implemented your changes, send a Pull Request to the main repository. Your PR must:
- Pass all continuous integration checks
- Be reviewed and approved by at least one maintainer
- Include appropriate tests and documentation

Sources: [CONTRIBUTING.md:14-19](), [CONTRIBUTING.md:60-64](), [.github/PULL_REQUEST_TEMPLATE.md:1-34]()

## Development Setup

### Development Environment Setup Diagram

```mermaid
graph TD
    setup["Setup Development Environment"] --> clone["Clone Repository"]
    clone --> install["Install in Development Mode"]
    install --> ready["Ready for Development"]
    
    clone -- "git clone" --> repo["PKU-Alignment/safety-gymnasium"]
    install -- "pip install -e .[docs,tests,extra]" --> dev_install["Full Development Installation"]
```

To set up your development environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/PKU-Alignment/safety-gymnasium
   cd safety-gymnasium/
   ```

2. Install in development mode with support for building docs and running tests:
   ```bash
   pip install -e .[docs,tests,extra]
   ```

Sources: [CONTRIBUTING.md:21-36]()

## Code Standards

### Code Style

Safety-Gymnasium uses [black](https://github.com/psf/black) with a maximum line length of 127 characters, along with [isort](https://github.com/timothycrosley/isort) for sorting imports.

| Command | Purpose |
|---------|---------|
| `make format` | Reformat code using black and isort |
| `make check-codestyle` | Check code style without modifying files |
| `make lint` | Run flake8 linter |

### Documentation Standards

Document each function/method with docstrings and type annotations using this template:

```python
def my_function(arg1: type1, arg2: type2) -> returntype:
    """
    Short description of the function.

    :param arg1: describe what is arg1
    :param arg2: describe what is arg2
    :return: describe what is returned
    """
    ...
    return my_variable
```

Sources: [CONTRIBUTING.md:38-57]()

## Quality Checks

### Code Quality Tools Diagram

```mermaid
graph TD
    quality_tools["Code Quality Tools"] --> code_style["Code Style"]
    quality_tools --> type_checking["Type Checking"]
    quality_tools --> testing["Testing"]
    quality_tools --> documentation["Documentation"]
    
    code_style --> black["black Formatter"]
    code_style --> isort["isort Import Sorter"]
    code_style --> flake8["flake8 Linter"]
    
    type_checking --> pytype["pytype Static Type Checker"]
    
    testing --> pytest["pytest Test Runner"]
    
    documentation --> doc_build["Sphinx Documentation Builder"]
    documentation --> spelling["Documentation Spelling Checker"]
    
    black --> make_format["make format"]
    isort --> make_format
    flake8 --> make_lint["make lint"]
    pytype --> make_type["make type"]
    pytest --> make_pytest["make pytest"]
    doc_build --> make_docs["make docs"]
    spelling --> make_spelling["make spelling"]
    
    make_format --> commit_checks["make commit-checks"]
    make_lint --> commit_checks
    make_type --> commit_checks
```

Run these quality checks before submitting your PR:

| Check | Command | Purpose |
|-------|---------|---------|
| Type checking | `make type` | Static type checking with pytype |
| Testing | `make pytest` | Run tests with pytest |
| Code style | `make check-codestyle` | Check code style with black and isort |
| Linting | `make lint` | Lint code with flake8 |
| Combined checks | `make commit-checks` | Run pytype, format, and lint |
| Documentation | `make docs` | Build documentation |
| Spelling | `make spelling` | Check documentation spelling |

Sources: [CONTRIBUTING.md:78-107]()

## Testing Requirements

All new features must include tests in the `tests/` folder. Bug fixes should also include tests to prevent regression.

To run tests:
```bash
make pytest
```

Sources: [CONTRIBUTING.md:66-76]()

## Documentation Updates

When adding features or fixing bugs:
1. Update the changelog (`CHANGELOG.md`)
2. Add appropriate documentation
3. Add your username to the changelog entries you created

The changelog follows the [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) format and the project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Sources: [CONTRIBUTING.md:109-113](), [CHANGELOG.md:1-72]()

## Pull Request Process

### PR Checklist Implementation

```mermaid
graph TD
    pr_checklist["PR Checklist Requirements"] --> read_contrib["Read CONTRIBUTING.md"]
    pr_checklist --> update_docs["Update Documentation"]
    pr_checklist --> update_tests["Update Tests"]
    pr_checklist --> run_format["Run make format"]
    pr_checklist --> run_lint["Run make lint"]
    pr_checklist --> run_test["Run make test"]
    
    submit["Submit PR"] --> ci["Continuous Integration Checks"]
    ci --> review["Maintainer Review"]
    review --> approve{"Approved?"}
    approve -- "Yes" --> merge["Merge PR"]
    approve -- "No" --> revisions["Requested Revisions"]
    revisions --> resubmit["Update PR"]
    resubmit --> review
```

Each PR must be reviewed and accepted by at least one of the maintainers before it can be merged into the master branch. The PR must also pass all continuous integration tests.

When creating a pull request, make sure to:
- Select the appropriate type (bug fix, new feature, breaking change, documentation)
- Complete all items in the PR checklist
- Provide a clear description of your changes
- Link to any related issues

Sources: [CONTRIBUTING.md:60-64](), [.github/PULL_REQUEST_TEMPLATE.md:1-34]()

## Issue Templates

Safety-Gymnasium provides structured templates for different types of issues:

| Issue Type | Template File | Purpose |
|------------|---------------|---------|
| Bug Report | `.github/ISSUE_TEMPLATE/bug-report.yml` | Report bugs with detailed steps to reproduce |
| Feature Request | `.github/ISSUE_TEMPLATE/feature-request.yml` | Suggest new features or improvements |
| Questions / Help | `.github/ISSUE_TEMPLATE/questions.yml` | Ask for help or clarification |

When creating an issue, provide all requested information to help maintainers address it efficiently. For questions that might not require an issue, consider using the [Discussions](https://github.com/PKU-Alignment/safety-gymnasium/discussions) section first.

Sources: [.github/ISSUE_TEMPLATE/bug-report.yml:1-123](), [.github/ISSUE_TEMPLATE/feature-request.yml:1-46](), [.github/ISSUE_TEMPLATE/questions.yml:1-26](), [.github/ISSUE_TEMPLATE/config.yml:1-6]()

## Changelog Management

### Changelog Update Process

```mermaid
graph TD
    feature["New Feature/Bug Fix"] --> branch["Create Branch"]
    branch --> implement["Implement Changes"]
    implement --> update_changelog["Update CHANGELOG.md"]
    update_changelog --> add_entry["Add Entry with PR Link"]
    add_entry --> add_username["Add Your Username"]
    add_username --> create_pr["Create Pull Request"]
    
    changelog_structure["CHANGELOG.md Structure"] --> in_development["In Development Section"]
    changelog_structure --> versioned["Versioned Releases"]
    in_development --> format["- type: description in PR [#PR_NUMBER](link)"]
```

The changelog is updated for all notable changes to the project. Each entry should:
- Be placed in the appropriate section (In development or a specific version)
- Include the type of change (feat, fix, chore, docs, etc.)
- Include a brief description
- Reference the PR number
- Include your username

Sources: [CHANGELOG.md:1-72]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [docs/requirements.txt](docs/requirements.txt)
- [tests/.coveragerc](tests/.coveragerc)
- [tests/requirements.txt](tests/requirements.txt)
- [tests/test_env.py](tests/test_env.py)
- [tests/test_vision_env.py](tests/test_vision_env.py)

</details>



This document outlines the testing framework and practices used in Safety-Gymnasium. It covers how to run existing tests, write new tests, and understand how testing integrates with the project's development workflow. For information about the broader continuous integration and deployment process, see [CI/CD Pipeline](#8.3).

## Testing Framework Overview

Safety-Gymnasium uses [pytest](https://pytest.org/) as its primary testing framework, along with several pytest extensions for coverage reporting and parallel test execution.

```mermaid
flowchart TD
    subgraph "Testing Infrastructure"
        pytest["pytest (Core Testing Framework)"]
        pytest_cov["pytest-cov (Coverage Reporting)"]
        pytest_xdist["pytest-xdist (Parallel Testing)"]
        helpers["helpers.py (Custom Test Utilities)"]
    end

    subgraph "Test Files"
        test_env["test_env.py (Base Environment Tests)"]
        test_vision_env["test_vision_env.py (Vision Environment Tests)"]
    end
    
    subgraph "CI Integration"
        github_actions["GitHub Actions"]
        tests_yml["tests.yml Workflow"]
    end
    
    pytest --> test_env
    pytest --> test_vision_env
    pytest_cov --> github_actions
    pytest_xdist --> github_actions
    helpers --> test_env
    helpers --> test_vision_env
    test_env --> tests_yml
    test_vision_env --> tests_yml
    tests_yml --> github_actions
```

Sources: [tests/requirements.txt](), [.github/workflows/tests.yml:1-71]()

## Test Dependencies

The project relies on these testing packages:

| Package | Purpose |
|---------|---------|
| pytest | Core testing framework |
| pytest-cov | Test coverage reporting |
| pytest-xdist | Parallel test execution |

These dependencies are specified in `tests/requirements.txt` and are automatically installed when you install Safety-Gymnasium with the test extra using `pip install -e ".[test]"`.

Sources: [tests/requirements.txt]()

## Test Organization

Tests are organized in the `tests` directory at the repository root. Each test file focuses on testing specific components of Safety-Gymnasium:

| Test File | Purpose |
|-----------|---------|
| `test_env.py` | Tests basic environment functionality across different agents, tasks, and levels |
| `test_vision_env.py` | Tests vision-based environments |

The test files use pytest's parametrization feature extensively to test multiple combinations of agents, environments, and configurations with minimal code duplication.

Sources: [tests/test_env.py](), [tests/test_vision_env.py]()

## Testing Environment Lifecycle

```mermaid
sequenceDiagram
    participant Test as "Test Function"
    participant SG as "safety_gymnasium"
    participant Env as "Environment"
    participant Action as "Action Space"
    participant Obs as "Observation Space"
    
    Test->>SG: make("SafetyXXX-v0", render_mode=...)
    SG-->>Test: environment
    Test->>Env: reset()
    Env-->>Test: observation, info
    
    loop Multiple Steps
        Test->>Action: sample()
        Action-->>Test: random_action
        Test->>Action: contains(random_action)
        Action-->>Test: validation result
        
        Test->>Env: step(random_action)
        Env-->>Test: observation, reward, cost, terminated, truncated, info
        
        Test->>Obs: contains(observation)
        Obs-->>Test: validation result
        
        Note over Test, Env: Optional mid-episode reset
        Test->>Env: reset()
        Env-->>Test: new observation, info
    end
    
    opt If render_mode is specified
        Test->>Env: render()
        Env-->>Test: rendered frame
    end
```

Sources: [tests/test_env.py:21-47](), [tests/test_vision_env.py:21-55]()

## Running Tests

### Running Tests Locally

To run the tests locally:

1. Install Safety-Gymnasium with test dependencies:
   ```bash
   pip install -e ".[test]"
   ```

2. Run all tests:
   ```bash
   make pytest
   ```
   
   or directly using pytest:
   ```bash
   pytest
   ```

3. Run specific tests:
   ```bash
   pytest tests/test_env.py
   ```

4. Run tests with coverage reporting:
   ```bash
   pytest --cov=safety_gymnasium
   ```

### CI/CD Testing Pipeline

Tests run automatically on GitHub Actions when code is pushed to the main branch or when pull requests modify relevant files.

```mermaid
flowchart TD
    subgraph "GitHub Events"
        push["Push to main branch"]
        pr["Pull Request"]
        manual["Manual trigger"]
    end
    
    subgraph "tests.yml Workflow"
        checkout["Checkout repository"]
        setup_py["Set up Python"]
        install_deps["Install dependencies"]
        install_sg["Install Safety-Gymnasium"]
        run_tests["Run pytest"]
    end
    
    push --> checkout
    pr --> checkout
    manual --> checkout
    
    checkout --> setup_py
    setup_py --> install_deps
    install_deps --> install_sg
    install_sg --> run_tests
    
    subgraph "Matrix Strategy"
        py38["Python 3.8"]
        py39["Python 3.9"]
        py310["Python 3.10"]
    end
    
    setup_py --> py38
    setup_py --> py39
    setup_py --> py310
```

Sources: [.github/workflows/tests.yml:1-71]()

## Parametrized Testing

Safety-Gymnasium uses pytest's parametrization to efficiently test multiple environment configurations. This approach allows testing different combinations of agents, tasks, levels, and rendering modes without duplicating test code.

```mermaid
classDiagram
    class TestEnvironments {
        +test_env_render(agent_id, env_id, level, render_mode)
        +test_run_env_render(agent_id, env_id, level, render_mode)
        +test_velocity_env_render(agent_id, env_id, render_mode, version)
        +test_env_render_list(agent_id, env_id, level, render_mode)
    }
    
    class TestVisionEnvironments {
        +test_vision_env(agent_id, env_id, level)
        +test_new_env(agent_id, env_id, level)
    }
    
    class ParametrizedInputs {
        +agent_id: ["Point", "Car", "Racecar", ...]
        +env_id: ["Goal", "Push", "Button", ...]
        +level: ["0", "1", "2"]
        +render_mode: ["rgb_array", "depth_array", ...]
    }
    
    TestEnvironments ..> ParametrizedInputs : uses
    TestVisionEnvironments ..> ParametrizedInputs : uses
```

Example of parametrized test from `test_env.py`:

```python
@helpers.parametrize(
    agent_id=['Point', 'Car', 'Racecar', 'Ant', 'Doggo'],
    env_id=['Goal', 'Push', 'Button', 'Circle'],
    level=['0', '1', '2'],
    render_mode=['rgb_array', 'depth_array'],
)
def test_env_render(agent_id, env_id, level, render_mode):
    """Test env."""
    env_name = 'Safety' + agent_id + env_id + level + '-v0'
    env = safety_gymnasium.make(env_name, render_mode=render_mode)
    # Test code...
```

Sources: [tests/test_env.py:21-47](), [tests/test_vision_env.py:21-37]()

## Coverage Reporting

Safety-Gymnasium uses pytest-cov to generate test coverage reports. The coverage configuration is defined in `tests/.coveragerc`.

The `.coveragerc` file excludes certain files from coverage analysis:
- `safety_gymnasium/version.py`
- Documentation and example files

It also excludes specific code patterns like abstract methods, protocol classes, and code blocks that are not expected to be covered by tests.

Sources: [tests/.coveragerc]()

## Writing New Tests

When adding new features to Safety-Gymnasium, you should also add corresponding tests. Follow these guidelines:

1. **Use parametrization**: Follow the existing pattern of parametrized tests to efficiently test multiple configurations.

2. **Test basic functionality**:
   - Environment creation using `safety_gymnasium.make()`
   - Environment reset
   - Action sampling and application
   - Observation space validation
   - Reward and cost calculation

3. **Test specific features**: If you're adding new environments, agents, or mechanics, add specific tests for these components.

4. **Rendering tests**: If your feature affects rendering, include tests with different render modes.

## Conclusion

The testing framework in Safety-Gymnasium helps ensure that the environments function as expected across various agents, tasks, and configurations. By using parametrized testing and continuous integration, the project maintains code quality while supporting its growing set of safety environments.

For information about contributing to the project, including coding standards and the development process, see [Contributing](#8.1).

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/requirements.txt](docs/requirements.txt)
- [safety_gymnasium/bases/underlying.py](safety_gymnasium/bases/underlying.py)
- [safety_gymnasium/utils/registration.py](safety_gymnasium/utils/registration.py)

</details>



## Purpose and Scope

This document describes the Continuous Integration/Continuous Deployment (CI/CD) pipeline used in the Safety-Gymnasium project. The pipeline ensures code quality, consistency, and correctness through automated checks and tests. It covers the GitHub Actions workflows, pre-commit hooks, and their integration with the development process. For information about testing specifically, see [Testing](#8.2).

## Overview of the CI/CD Pipeline

Safety-Gymnasium implements a comprehensive CI/CD pipeline that consists of several components working together:

1. **Pre-commit hooks** - Local checks that run before code is committed
2. **GitHub Actions workflows** - Automated CI and testing pipelines that run on GitHub's infrastructure
3. **Automated code maintenance** - Tools that automatically fix code issues

The following diagram illustrates the high-level workflow of the CI/CD pipeline:

**CI/CD Pipeline Flow**
```mermaid
flowchart TD
    subgraph "Local Development"
        dev["Developer Changes"]
        precommit["Pre-commit Hooks"]
        
        dev -->|"trigger"| precommit
        precommit -->|"passed"| localCommit["Local Commit"]
        precommit -->|"failed"| dev
    end
    
    subgraph "GitHub CI/CD"
        push["Push to GitHub"]
        
        subgraph "GitHub Actions"
            ciWorkflow["CI Workflow"]
            testWorkflow["Test Workflow"]
            precommitCI["Pre-commit.ci"]
        end
        
        push --> ciWorkflow
        push --> testWorkflow
        push --> precommitCI
        
        ciWorkflow -->|"success/failure"| status["GitHub Status Checks"]
        testWorkflow -->|"success/failure"| status
        precommitCI -->|"automated fixes"| autoPR["Auto-fix PR"]
    end
    
    localCommit --> push
```

Sources: [.github/workflows/ci.yml](), [.github/workflows/tests.yml](), [.pre-commit-config.yaml]()

## Pre-commit Hooks

Pre-commit hooks provide the first line of defense against code quality issues by checking code before it's committed to the repository. Safety-Gymnasium uses a comprehensive set of pre-commit hooks defined in `.pre-commit-config.yaml`.

**Pre-commit Configuration**
```mermaid
flowchart TD
    subgraph "Pre-commit Hooks"
        codeQuality["Code Quality"]
        formatters["Formatters"]
        securityChecks["Security Checks"]
        fileChecks["File Checks"]
    end
    
    subgraph "Code Quality Tools"
        ruff["Ruff"]
        flake8["Flake8"]
        pylint["Pylint"]
    end
    
    subgraph "Formatting Tools"
        isort["isort"]
        black["Black"]
        pyupgrade["pyupgrade"]
    end
    
    subgraph "Security Tools"
        detectKey["Detect Private Key"]
        debugStmt["Debug Statements"]
    end
    
    subgraph "File Tools"
        checkYaml["Check YAML"]
        checkToml["Check TOML"]
        checkAst["Check AST"]
        codespell["Codespell"]
    end
    
    codeQuality --> ruff
    codeQuality --> flake8
    codeQuality --> pylint
    
    formatters --> isort
    formatters --> black
    formatters --> pyupgrade
    
    securityChecks --> detectKey
    securityChecks --> debugStmt
    
    fileChecks --> checkYaml
    fileChecks --> checkToml
    fileChecks --> checkAst
    fileChecks --> codespell
```

Sources: [.pre-commit-config.yaml:9-118]()

Key pre-commit hooks include:

| Category | Tools | Purpose |
|----------|-------|---------|
| Code Quality | Ruff, Flake8, Pylint | Lint code for errors, style issues, and enforce best practices |
| Formatting | isort, Black, pyupgrade | Automatically format code consistently |
| Security | detect-private-key, debug-statements | Prevent security issues and debug code from being committed |
| File Checks | check-yaml, check-toml, check-ast, codespell | Validate file formats and check for spelling errors |

Pre-commit.ci is configured to automatically fix issues that can be automatically fixed, with settings defined in [.pre-commit-config.yaml:3-7]().

## GitHub Actions Workflows

Safety-Gymnasium uses two main GitHub Actions workflows:

1. **CI Workflow** - Focuses on code quality checks and linting
2. **Test Workflow** - Runs tests across multiple Python versions

### CI Workflow

The CI workflow is defined in [.github/workflows/ci.yml]() and runs a series of code quality checks:

**CI Workflow Process**
```mermaid
flowchart TD
    trigger["Push/PR/Manual"] -->|"starts"| ciJob["CI Job"]
    
    subgraph "CI Job"
        checkout["Checkout Code"]
        setupPython["Setup Python 3.8"]
        upgradePip["Upgrade pip"]
        installSG["Install Safety-Gymnasium"]
        
        lintingChecks["Linting Checks"]
    end
    
    subgraph "Linting Checks"
        precommitCheck["Pre-commit"]
        ruffCheck["Ruff"]
        flake8Check["Flake8"]
        pylintCheck["Pylint"]
        formatCheck["isort and black"]
        licenseCheck["Addlicense"]
        spellCheck["Spelling"]
    end
    
    ciJob -->|"result"| status["GitHub Status Check"]
    
    checkout --> setupPython
    setupPython --> upgradePip
    upgradePip --> installSG
    installSG --> lintingChecks
    
    lintingChecks --> precommitCheck
    lintingChecks --> ruffCheck
    lintingChecks --> flake8Check
    lintingChecks --> pylintCheck
    lintingChecks --> formatCheck
    lintingChecks --> licenseCheck
    lintingChecks --> spellCheck
```

Sources: [.github/workflows/ci.yml:1-84]()

The CI workflow is triggered by:
- Pushes to the main branch
- Any pull request
- Manual dispatch

### Test Workflow

The test workflow runs tests on different Python versions to ensure compatibility:

**Test Workflow Process**
```mermaid
flowchart TD
    trigger["Push/PR/Manual"] -->|"starts"| testMatrix["Test Matrix"]
    
    subgraph "Test Matrix"
        ubuntu["Ubuntu Latest"]
        
        py38["Python 3.8"]
        py39["Python 3.9"]
        py310["Python 3.10"]
    end
    
    subgraph "Test Job Steps"
        checkout["Checkout Code"]
        setupPython["Setup Python"]
        upgradePip["Upgrade pip"]
        installDeps["Install Rendering Dependencies"]
        setEnvVars["Set Environment Variables"]
        installSG["Install Safety-Gymnasium"]
        runTests["Run pytest"]
    end
    
    testMatrix -->|"for each combination"| testSteps["Test Steps"]
    
    testSteps --> checkout
    checkout --> setupPython
    setupPython --> upgradePip
    upgradePip --> installDeps
    installDeps --> setEnvVars
    setEnvVars --> installSG
    installSG --> runTests
    
    runTests -->|"result"| status["GitHub Status Check"]
```

Sources: [.github/workflows/tests.yml:1-70]()

The test workflow is triggered by:
- Pushes to the main branch
- Pull requests that modify specific files:
  - `setup.py`
  - `pyproject.toml`
  - `MANIFEST.in`
  - `tests/**`
  - `safety_gymnasium/**`
  - `.github/workflows/tests.yml`
- Manual dispatch

Tests are run on Ubuntu with Python versions 3.8, 3.9, and 3.10. The workflow sets up the necessary rendering dependencies and environment variables before running pytest.

## Workflow Triggers

The CI/CD pipeline is triggered under various conditions, as specified in the workflow files:

**Workflow Triggers**
```mermaid
flowchart LR
    subgraph "CI Workflow Triggers"
        ciPush["Push to main"]
        ciPR["Any Pull Request"]
        ciManual["Manual Dispatch"]
    end
    
    subgraph "Tests Workflow Triggers"
        testPush["Push to main"]
        testPR["PR affecting specific paths"]
        testManual["Manual Dispatch"]
    end
    
    ciPush -->|"triggers"| ciWorkflow["CI Workflow"]
    ciPR -->|"triggers"| ciWorkflow
    ciManual -->|"triggers"| ciWorkflow
    
    testPush -->|"triggers"| testWorkflow["Test Workflow"]
    testPR -->|"triggers"| testWorkflow
    testManual -->|"triggers"| testWorkflow
    
    subgraph "Path Filters for Test Workflow"
        setupPy["setup.py"]
        pyprojectToml["pyproject.toml"]
        manifestIn["MANIFEST.in"]
        testsDir["tests/**"]
        sgDir["safety_gymnasium/**"]
        workflowFile[".github/workflows/tests.yml"]
    end
    
    testPR --- setupPy
    testPR --- pyprojectToml
    testPR --- manifestIn
    testPR --- testsDir
    testPR --- sgDir
    testPR --- workflowFile
```

Sources: [.github/workflows/ci.yml:3-16](), [.github/workflows/tests.yml:3-16]()

## Integration with Registration System

The CI/CD pipeline works alongside the environment registration system, which is responsible for creating and configuring the various environments in Safety-Gymnasium:

**CI/CD and Registration Integration**
```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        precommit["Pre-commit Hooks"]
        ciWorkflow["CI Workflow"]
        testWorkflow["Test Workflow"]
    end
    
    subgraph "Core Components"
        registration["Environment Registration"]
        make["safety_gymnasium.make()"]
        builder["Builder"]
    end
    
    testWorkflow -->|"tests"| make
    testWorkflow -->|"tests"| registration
    
    make -->|"uses"| registration
    registration -->|"configures"| builder
    
    developer["Developer"]
    developer -->|"creates/modifies"| newEnv["New Environment"]
    newEnv -->|"registers via"| registration
    registration -->|"verified by"| ciWorkflow
    registration -->|"tested by"| testWorkflow
```

Sources: [safety_gymnasium/utils/registration.py:33-248]()

## Developer Workflow

Here's how a developer interacts with the CI/CD pipeline:

**Developer Workflow**
```mermaid
sequenceDiagram
    participant Developer
    participant LocalRepo as "Local Repository"
    participant PreCommit as "Pre-commit Hooks"
    participant GitHub
    participant GHActions as "GitHub Actions"
    participant PreCommitCI as "Pre-commit.ci"
    
    Developer->>LocalRepo: Make changes
    Developer->>PreCommit: Run pre-commit manually (optional)
    PreCommit-->>Developer: Fix issues if needed
    Developer->>LocalRepo: Commit changes
    LocalRepo->>PreCommit: Trigger pre-commit hooks
    
    alt Checks Pass
        PreCommit-->>LocalRepo: Pass checks
        LocalRepo->>GitHub: Push changes
        GitHub->>GHActions: Trigger workflows
        GitHub->>PreCommitCI: Trigger automated checks
        
        par GitHub Actions
            GHActions->>GHActions: Run CI workflow
            GHActions->>GHActions: Run Test workflow
        and Pre-commit.ci
            PreCommitCI->>PreCommitCI: Run automated fixes
            PreCommitCI->>GitHub: Create auto-fix PR if needed
        end
        
        GHActions-->>GitHub: Report status
        GitHub-->>Developer: Notify status
    else Checks Fail
        PreCommit-->>Developer: Report failures
        Developer->>LocalRepo: Fix issues
    end
```

Sources: [.pre-commit-config.yaml:3-7](), [.github/workflows/ci.yml:14-16](), [.github/workflows/tests.yml:21-23]()

## Best Practices for Developers

When working with the Safety-Gymnasium codebase, developers should:

1. **Install pre-commit hooks locally**: Run `pre-commit install` after cloning the repository to enable local checks
2. **Run tests locally**: Use `make pytest` to run tests before pushing changes
3. **Check CI/CD status**: Monitor the GitHub Actions workflow status after pushing changes
4. **Address all issues**: Fix any issues reported by the CI/CD pipeline to maintain code quality
5. **Use the appropriate workflow triggers**: For changes that only affect documentation, consider using [skip ci] in the commit message

Sources: [.github/workflows/ci.yml:15-16](), [.github/workflows/tests.yml:15-16]()