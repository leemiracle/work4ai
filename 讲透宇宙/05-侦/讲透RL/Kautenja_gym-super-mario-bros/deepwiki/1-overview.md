<!-- source: DeepWiki mcp.deepwiki.com · repo Kautenja/gym-super-mario-bros · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_super_mario_bros/actions.py](gym_super_mario_bros/actions.py)
- [gym_super_mario_bros/smb_random_stages_env.py](gym_super_mario_bros/smb_random_stages_env.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides an introduction to the `gym-super-mario-bros` repository, a reinforcement learning environment that integrates Super Mario Bros. and Super Mario Bros. 2 (Lost Levels) games into the OpenAI Gym framework. The package allows researchers and practitioners to train reinforcement learning agents on these classic Nintendo Entertainment System (NES) games through a standardized interface.

For detailed installation instructions, see [Installation and Setup](#2). For in-depth information about the environment architecture, refer to [Core Environment Architecture](#3).

## Purpose and Scope

`gym-super-mario-bros` provides:

1. A collection of OpenAI Gym environments for Super Mario Bros. games
2. Multiple environment variations with different rendering modes
3. Configurable action spaces to simplify the control problem
4. The ability to train on specific game stages or randomly selected stages
5. Command-line tools for human play and random agent testing

The package leverages the [nes-py](https://github.com/Kautenja/nes-py) emulator for low-level NES emulation, focusing on providing a standardized interface for reinforcement learning.

Sources: [setup.py:10-51](), [README.md:1-25]()

## System Architecture

The following diagram illustrates the high-level architecture of the `gym-super-mario-bros` package:

```mermaid
graph TD
    A["User/RL Agent"] -->|"interacts with"| B["gym_super_mario_bros.make()"]
    B -->|"creates"| C["Environment"]
    
    C -->|"is one of"| D["SuperMarioBrosEnv"]
    C -->|"is one of"| E["SuperMarioBrosRandomStagesEnv"]
    
    D -->|"uses"| F["nes_py.NESEnv"]
    E -->|"contains"| D
    
    G["JoypadSpace Wrapper"] -->|"wraps"| C
    H["Action Spaces"] -->|"used by"| G
    
    H -->|"defines"| I["RIGHT_ONLY"]
    H -->|"defines"| J["SIMPLE_MOVEMENT"]
    H -->|"defines"| K["COMPLEX_MOVEMENT"]
```

The architecture follows the OpenAI Gym pattern where agents interact with environments through a standard interface. The package provides two main environment classes, with `SuperMarioBrosEnv` being the core implementation and `SuperMarioBrosRandomStagesEnv` building on top of it to provide dynamic level selection.

Sources: [gym_super_mario_bros/smb_random_stages_env.py:1-181](), [README.md:38-63]()

## Core Components

### Environment Classes

```mermaid
classDiagram
    class "gym.Env" {
        <<interface>>
        +observation_space
        +action_space
        +reset()
        +step(action)
        +render()
        +close()
    }
    
    class "nes_py.NESEnv" {
        +ram
        +screen
        +step(action)
        +reset()
        +render()
    }
    
    class "SuperMarioBrosEnv" {
        +reward_range: (-15, 15)
        +rom_mode: str
        +lost_levels: bool
        +target: tuple
        +_get_reward()
        +_get_done()
        +_get_info()
    }
    
    class "SuperMarioBrosRandomStagesEnv" {
        +envs: list
        +stages: list
        +seed(seed)
        +reset(seed, options)
    }
    
    "gym.Env" <|-- "nes_py.NESEnv"
    "nes_py.NESEnv" <|-- "SuperMarioBrosEnv"
    "gym.Env" <|-- "SuperMarioBrosRandomStagesEnv"
    "SuperMarioBrosRandomStagesEnv" o-- "SuperMarioBrosEnv"
```

The diagram shows the inheritance and composition relationships between the environment classes. `SuperMarioBrosEnv` extends the `NESEnv` from nes-py, while `SuperMarioBrosRandomStagesEnv` implements the Gym interface directly and contains multiple `SuperMarioBrosEnv` instances.

Sources: [gym_super_mario_bros/smb_random_stages_env.py:7-181]()

### Action Spaces

The package provides three pre-defined action spaces to simplify the control problem:

| Action Space | Description | Number of Actions |
|--------------|-------------|-------------------|
| `RIGHT_ONLY` | Only actions that move right | 5 |
| `SIMPLE_MOVEMENT` | Basic movement with jump and left/right | 7 |
| `COMPLEX_MOVEMENT` | Advanced movement including up/down | 12 |

These action spaces are meant to be used with the `JoypadSpace` wrapper from the nes-py package, which constrains the full NES action space (256 discrete actions) to a smaller, more manageable subset.

Sources: [gym_super_mario_bros/actions.py:1-40](), [README.md:41-46]()

## Environment Variations

`gym-super-mario-bros` includes several environment variations:

1. **Full game environments** - Allow playing through all 32 stages with 3 lives
2. **Individual stage environments** - Focus on a specific stage with a single life
3. **Random stage environments** - Randomly select stages upon reset

### ROM Modes

Each environment is available in multiple ROM modes:

| Version | ROM Mode | Description |
|---------|----------|-------------|
| v0 | standard | Original game graphics |
| v1 | downsample | Downsampled graphics for simpler visual processing |
| v2 | pixel | Pixelated graphics highlighting game objects |
| v3 | rectangle | Simplified rectangle-based representation |

Sources: [README.md:86-109](), [README.md:124-128]()

## Usage Example

The typical usage pattern involves:

1. Importing the package
2. Creating an environment
3. (Optionally) Wrapping it with a `JoypadSpace` wrapper
4. Interacting with it using the standard Gym interface

Basic example:

```python
from nes_py.wrappers import JoypadSpace
import gym_super_mario_bros
from gym_super_mario_bros.actions import SIMPLE_MOVEMENT

env = gym_super_mario_bros.make('SuperMarioBros-v0')
env = JoypadSpace(env, SIMPLE_MOVEMENT)

done = True
for step in range(5000):
    if done:
        state = env.reset()
    state, reward, done, info = env.step(env.action_space.sample())
    env.render()

env.close()
```

For random stage selection:

```python
env = gym_super_mario_bros.make('SuperMarioBrosRandomStages-v0', stages=['1-4', '2-4', '3-4', '4-4'])
```

Sources: [README.md:48-63](), [README.md:154-160]()

## Integration with Reinforcement Learning Ecosystem

`gym-super-mario-bros` integrates with the broader reinforcement learning ecosystem through its OpenAI Gym compatibility. This allows it to be used with popular RL frameworks such as:

- Stable Baselines
- RLlib
- OpenAI Baselines
- Custom RL implementations

The standardized interface means that agents developed for other Gym environments can be applied to Super Mario Bros. with minimal modifications.

Sources: [setup.py:16-22](), [README.md:22-25]()

## Reward Structure

The environment uses a reward function designed to encourage the agent to:
1. Move right as quickly as possible
2. Avoid standing still
3. Avoid dying

The reward is calculated as:
```
r = v + c + d
```
where:
- `v`: Change in x-position (velocity)
- `c`: Change in game clock (penalty for standing still)
- `d`: Death penalty (-15 if Mario dies, 0 otherwise)

The final reward is clipped to the range (-15, 15).

Sources: [README.md:167-194]()

## State Information

After each step, the environment returns an info dictionary with game state information:

| Key | Type | Description |
|-----|------|-------------|
| `coins` | int | Collected coins |
| `flag_get` | bool | Whether Mario reached a flag or ax |
| `life` | int | Remaining lives (3, 2, or 1) |
| `score` | int | In-game score |
| `stage` | int | Current stage (1-4) |
| `status` | str | Mario's status ('small', 'tall', 'fireball') |
| `time` | int | Time left on the clock |
| `world` | int | Current world (1-8) |
| `x_pos` | int | Mario's x position |
| `y_pos` | int | Mario's y position |

Sources: [README.md:196-212]()

---

