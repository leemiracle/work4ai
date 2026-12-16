<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/seed_rl · page 5 Environments · fetched 2026-11-24 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atari/env.py](atari/env.py)
- [dmlab/env.py](dmlab/env.py)
- [docker/Dockerfile.atari](docker/Dockerfile.atari)
- [docker/Dockerfile.dmlab](docker/Dockerfile.dmlab)
- [docker/Dockerfile.football](docker/Dockerfile.football)
- [football/env.py](football/env.py)
- [grpc/BUILD.bazel](grpc/BUILD.bazel)

</details>



This document explains how SEED RL integrates with different reinforcement learning environments. It covers the environment abstraction layer, supported environment types, and how these environments interface with the SEED RL actor-learner architecture. For information about the actor and learner systems that use these environments, see [Core Components](#2).

## Environment Integration Architecture

SEED RL provides a common interface for interacting with various simulation environments, enabling the same agent code to work with different environments. Each environment implements a standard gym-compatible interface and is integrated into the actor system for experience collection.

```mermaid
flowchart TD
    subgraph "Environment Integration"
        Actor["Actor Process"] --> |"creates"| EnvFactory["Environment Factory\ncreate_environment()"]
        EnvFactory --> |"instantiates"| Environment["Environment\n(Gym Interface)"]
        Environment --> |"produces"| Observations["Observations"]
        Actor --> |"sends actions"| Environment
        Environment --> |"returns rewards"| Actor
        
        subgraph "Environment Types"
            Environment --> Atari["Atari\natari/env.py"]
            Environment --> DMLab["DeepMind Lab\ndmlab/env.py"]
            Environment --> Football["Football\nfootball/env.py"]
            Environment --> MuJoCo["MuJoCo\nmujoco/env.py"]
        end
    end
```

Sources: [atari/env.py](), [dmlab/env.py](), [football/env.py]()

## Common Environment Interface

All environments in SEED RL follow the OpenAI Gym interface, providing a consistent way for agents to interact with them:

```mermaid
classDiagram
    class EnvironmentInterface {
        +reset() Observation
        +step(action) Tuple~Observation, Reward, Done, Info~
        +observation_space Space
        +action_space Space
        +close() void
    }
    
    EnvironmentInterface <|-- AtariEnv
    EnvironmentInterface <|-- DmLab
    EnvironmentInterface <|-- FootballEnv
    EnvironmentInterface <|-- MuJoCoEnv
    
    class AtariEnv {
        +AtariPreprocessing preprocessing
    }
    
    class DmLab {
        +_action_set Action[]
        +_random_state RandomState
        +_env LabEnvironment
        +_observation() Observation
    }
    
    class FootballEnv {
        +PackedBitsObservation wrapper
    }
    
    class MuJoCoEnv {
        +physics_client PhysicsClient
    }
```

Sources: [atari/env.py](), [dmlab/env.py](), [football/env.py]()

## Environment Creation Process

Each environment module provides a `create_environment` function that instantiates and configures the environment based on task ID and configuration parameters:

| Environment | Factory Function | Configuration Parameters |
|-------------|------------------|--------------------------|
| Atari | `atari/env.py:create_environment` | game, max_random_noops, sticky_actions, num_action_repeats |
| DeepMind Lab | `dmlab/env.py:create_environment` | game, width, height, num_action_repeats, level_cache_dir |
| Football | `football/env.py:create_environment` | game, reward_experiment, smm_size, num_action_repeats |
| MuJoCo | (Not shown in provided files) | - |

Sources: [atari/env.py:42-60](), [dmlab/env.py:135-147](), [football/env.py:35-49]()

## Supported Environment Types

### Atari Games

SEED RL supports Atari games through the OpenAI Gym interface with customized preprocessing to standardize observations.

Key characteristics:
- Uses `AtariPreprocessing` wrapper for frame skipping and observation processing
- Configurable random no-ops for exploration
- Optional sticky actions for adding stochasticity
- Default episode length of 108,000 steps (30 minutes of gameplay)

```python
# Example of Atari environment creation
env = create_environment(task_id, config)  # From atari/env.py
```

Sources: [atari/env.py:42-60](), [docker/Dockerfile.atari:16-32]()

### DeepMind Lab

DeepMind Lab provides 3D navigation and puzzle-solving environments with rich visual observations.

Key characteristics:
- Custom `DmLab` class extending the Gym interface
- Default action set mapping discrete actions to continuous controls
- Level caching system for faster loading
- Support for various DMLab30 tasks and custom levels

```python
# Example of DeepMind Lab environment creation
env = DmLab(
    game="explore_goal_locations_small",
    num_action_repeats=4,
    seed=task+1,
    is_test=False,
    config={'width': 96, 'height': 72}
)
```

Sources: [dmlab/env.py:83-132](), [docker/Dockerfile.dmlab:48-63]()

### Google Research Football

The Football environment provides a realistic football (soccer) simulation with multiple levels of complexity.

Key characteristics:
- Uses the `gfootball` package with Super Mini Map (SMM) observations
- Different game scenarios (e.g., 11_vs_11_easy_stochastic)
- Configurable reward structures (scoring, checkpoints)
- Observation wrapped in `PackedBitsObservation` for efficiency

Sources: [football/env.py:35-49](), [docker/Dockerfile.football:42]()

### MuJoCo Physics Simulation

SEED RL also supports MuJoCo physics environments, though details aren't shown in the provided files.

## Environment Dependencies and Setup

Each environment has specific dependencies which are managed through Docker containers:

```mermaid
flowchart LR
    subgraph "Environment Containers"
        BaseImage["TensorFlow 2.4.1 GPU"] --> AtariContainer["Atari Container\nDockerfile.atari"]
        BaseImage --> DMLContainer["DeepMind Lab Container\nDockerfile.dmlab"]
        BaseImage --> FootballContainer["Football Container\nDockerfile.football"]
        BaseImage --> MuJoCoContainer["MuJoCo Container\n(not shown)"]
        
        AtariContainer --> |"contains"| AtariDeps["- gym[atari]\n- atari-py\n- ROM files"]
        DMLContainer --> |"contains"| DMLDeps["- DeepMind Lab\n- SDL2\n- Lua dependencies\n- Dataset"]
        FootballContainer --> |"contains"| FootballDeps["- gfootball 2.0.4\n- SDL2\n- OpenGL dependencies"]
    end
```

Sources: [docker/Dockerfile.atari](), [docker/Dockerfile.dmlab](), [docker/Dockerfile.football]()

## Custom Environment Integration

To add support for a new environment type to SEED RL, you need to:

1. Create an environment module with a `create_environment(task, config)` function
2. Ensure the environment follows the Gym interface
3. Provide appropriate preprocessing and observation formatting
4. Create a Docker container with necessary dependencies

Each environment module should handle:
- Environment creation with appropriate configuration
- Action space and observation space definition
- Observation preprocessing to match the format expected by agents
- Episode termination and reset logic

Sources: [atari/env.py](), [dmlab/env.py](), [football/env.py]()

---

