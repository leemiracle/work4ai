<!-- source: DeepWiki mcp.deepwiki.com · repo Kautenja/gym-super-mario-bros · page 5 Environment Registration · fetched 2026-12-07 -->

# Environment Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_super_mario_bros/_registration.py](gym_super_mario_bros/_registration.py)
- [gym_super_mario_bros/tests/test_registration.py](gym_super_mario_bros/tests/test_registration.py)
- [gym_super_mario_bros/tests/test_smv_env.py](gym_super_mario_bros/tests/test_smv_env.py)

</details>



## Purpose and Scope

This document explains how environments in the gym-super-mario-bros package are registered with OpenAI Gym, making them available for reinforcement learning agents. It covers the registration process, available environment types, environment IDs, and how to create these environments programmatically. For detailed information about the specific environment IDs and configurations, see [Environment IDs](#5.1). For information about ROM modes and their visual differences, see [ROM Modes](#5.2).

## Registration System Overview

The environment registration system in gym-super-mario-bros automatically registers all available environments with OpenAI Gym when the package is imported. This registration process makes the environments accessible through the standard `gym.make()` function.

```mermaid
flowchart TD
    A["Package Import"] -->|"triggers"| B["Registration Process"]
    B -->|"calls"| C["_register_mario_env()"]
    B -->|"calls"| D["_register_mario_stage_env()"]
    
    C -->|"registers"| E["Standard Environments"]
    C -->|"registers"| F["Random Stages Environments"]
    C -->|"registers"| G["Lost Levels Environments"]
    
    D -->|"registers"| H["Stage-specific Environments"]
    
    E -->|"registers with"| I["OpenAI Gym Registry"]
    F -->|"registers with"| I
    G -->|"registers with"| I
    H -->|"registers with"| I
    
    J["gym.make() / make()"] -->|"looks up"| I
    I -->|"creates"| K["SuperMarioBrosEnv"]
    I -->|"creates"| L["SuperMarioBrosRandomStagesEnv"]
```

Sources: [gym_super_mario_bros/_registration.py:1-105]()

## Registration Functions

The package uses two helper functions to register environments with OpenAI Gym:

### _register_mario_env

This function registers standard Super Mario Bros environments, random stages environments, and Lost Levels environments.

```mermaid
classDiagram
    class "_register_mario_env" {
        +id: str
        +is_random: bool = False
        +kwargs: dict
        +Registers environment with Gym
    }
    
    "_register_mario_env" --> "gym.envs.registration.register"
    "_register_mario_env" --> "SuperMarioBrosEnv"
    "_register_mario_env" --> "SuperMarioBrosRandomStagesEnv"
    
    note for "_register_mario_env" "Sets entry_point based on is_random flag\nPasses kwargs to environment constructor"
```

Sources: [gym_super_mario_bros/_registration.py:5-33]()

### _register_mario_stage_env

This function registers individual stage environments for Super Mario Bros.

```mermaid
classDiagram
    class "_register_mario_stage_env" {
        +id: str
        +kwargs: dict
        +Registers stage environment with Gym
    }
    
    "_register_mario_stage_env" --> "gym.envs.registration.register"
    "_register_mario_stage_env" --> "SuperMarioBrosEnv"
    
    note for "_register_mario_stage_env" "Always uses SuperMarioBrosEnv\nPasses stage information in kwargs"
```

Sources: [gym_super_mario_bros/_registration.py:55-75]()

## Registered Environment Types

The package registers four main types of environments:

### Standard Super Mario Bros Environments

Basic environments that start at World 1-1 and progress through the game.

| Environment ID | ROM Mode | Description |
|----------------|----------|-------------|
| SuperMarioBros-v0 | vanilla | Original graphics |
| SuperMarioBros-v1 | downsample | Downsampled graphics |
| SuperMarioBros-v2 | pixel | Pixelated graphics |
| SuperMarioBros-v3 | rectangle | Simplified representation |

Sources: [gym_super_mario_bros/_registration.py:36-40]()

### Random Stages Environments

Environments that start at a randomly selected stage when reset.

| Environment ID | ROM Mode | Description |
|----------------|----------|-------------|
| SuperMarioBrosRandomStages-v0 | vanilla | Random stages with original graphics |
| SuperMarioBrosRandomStages-v1 | downsample | Random stages with downsampled graphics |
| SuperMarioBrosRandomStages-v2 | pixel | Random stages with pixelated graphics |
| SuperMarioBrosRandomStages-v3 | rectangle | Random stages with simplified representation |

Sources: [gym_super_mario_bros/_registration.py:43-47]()

### Lost Levels Environments

Environments for Super Mario Bros 2 (Japanese version, known as "Lost Levels" internationally).

| Environment ID | ROM Mode | Description |
|----------------|----------|-------------|
| SuperMarioBros2-v0 | vanilla | Lost Levels with original graphics |
| SuperMarioBros2-v1 | downsample | Lost Levels with downsampled graphics |

Sources: [gym_super_mario_bros/_registration.py:50-52]()

### Stage-Specific Environments

Environments for each individual stage in Super Mario Bros. These environments always start at the specified world and stage.

The environment IDs follow this pattern: `SuperMarioBros-{world}-{stage}-v{version}`

Examples:
- `SuperMarioBros-1-1-v0`: World 1-1 with vanilla ROM mode
- `SuperMarioBros-8-4-v3`: World 8-4 with rectangle ROM mode

These environments are registered programmatically using nested loops that iterate through:
- All ROM modes (vanilla, downsample, pixel, rectangle)
- All worlds (1-8)
- All stages (1-4)

Sources: [gym_super_mario_bros/_registration.py:78-97]()

## Registration Process

The registration process occurs automatically when the package is imported. Here's how it works:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Pkg as "gym_super_mario_bros"
    participant RegFuncs as "Registration Functions"
    participant Gym as "OpenAI Gym Registry"
    
    User->>Pkg: import gym_super_mario_bros
    Pkg->>RegFuncs: Execute _registration.py
    RegFuncs->>Gym: Register SuperMarioBros-v0/v1/v2/v3
    RegFuncs->>Gym: Register SuperMarioBrosRandomStages-v0/v1/v2/v3
    RegFuncs->>Gym: Register SuperMarioBros2-v0/v1
    RegFuncs->>Gym: Register stage-specific environments
    Pkg->>User: Provide make() alias
    User->>Pkg: make("SuperMarioBros-v0")
    Pkg->>Gym: Look up environment
    Gym->>User: Return created environment
```

Sources: [gym_super_mario_bros/_registration.py:36-97]()

## Registration Parameters

When environments are registered, several parameters are set:

| Parameter | Value | Description |
|-----------|-------|-------------|
| max_episode_steps | 9999999 | Very high limit to effectively allow unlimited steps |
| reward_threshold | 9999999 | Very high threshold that's unlikely to be reached |
| nondeterministic | True | Indicates the environment is not deterministic |

These parameters are consistent across all environment registrations.

Sources: [gym_super_mario_bros/_registration.py:26-32](), [gym_super_mario_bros/_registration.py:68-74]()

## Using Registered Environments

The package provides a convenient alias `make` that points to `gym.make` for creating environments:

```python
from gym_super_mario_bros import make

# Create a standard environment
env = make('SuperMarioBros-v0')

# Create a random stages environment
random_env = make('SuperMarioBrosRandomStages-v0')

# Create a specific stage environment
stage_env = make('SuperMarioBros-1-2-v0')

# Create a random stages environment with a subset of stages
subset_env = make('SuperMarioBrosRandomStages-v0', stages=['1-1', '1-2'])
```

The `make` function is an alias for `gym.make`, providing the same functionality while maintaining a consistent API.

Sources: [gym_super_mario_bros/_registration.py:100-105](), [gym_super_mario_bros/tests/test_registration.py:31-46]()

## Testing Registration

The package includes comprehensive tests to verify that all registered environments can be created and function correctly. These tests check:

1. That each environment can be created using `make`
2. That the initial state of each environment matches expectations
3. That the environments can be stepped through

Sources: [gym_super_mario_bros/tests/test_registration.py:1-414]()

---

