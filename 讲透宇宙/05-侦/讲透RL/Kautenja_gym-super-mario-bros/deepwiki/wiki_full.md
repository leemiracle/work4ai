# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_super_mario_bros/actions.py](gym_super_mario_bros/actions.py)
- [gym_super_mario_bros/smb_random_stages_env.py](gym_super_mario_bros/smb_random_stages_env.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document covers the installation process for the gym-super-mario-bros package and its initial setup for reinforcement learning environments. For information about using the environments after installation, see [Core Environment Architecture](#3) and [Action Spaces](#4).

## System Requirements

Before installing, ensure your system meets the following requirements:

```mermaid
graph TD
    A["System Requirements"] --> B["Operating System"]
    A --> C["Python Version"]
    A --> D["Dependencies"]
    
    B --> B1["Linux"]
    B --> B2["macOS"]
    B --> B3["Windows"]
    
    C --> C1["Python 3.5+"]
    C --> C2["Python 3.6+"]
    C --> C3["Python 3.7+"]
    C --> C4["Python 3.8+"]
    
    D --> D1["nes-py >= 8.1.4"]
    D --> D2["OpenAI Gym >= 0.10.9"]
```

Sources: [setup.py:24-37](), [setup.py:45]()

## Installation Methods

### Pip Installation (Recommended)

The simplest way to install gym-super-mario-bros is via pip:

```bash
pip install gym-super-mario-bros
```

This command installs the package and its dependencies automatically.

### Installation from Source

For the latest development version or if you need to modify the code:

```bash
git clone https://github.com/Kautenja/gym-super-mario-bros.git
cd gym-super-mario-bros
pip install -e .
```

The `-e` flag installs in development mode, allowing you to modify the source code without reinstalling.

Sources: [README.md:27-33](), [setup.py:10-51]()

## Package Architecture

The following diagram shows the main components installed with the package:

```mermaid
classDiagram
    class gym_super_mario_bros {
        Package entry point
        +make(env_id) Environment
    }
    
    class SuperMarioBrosEnv {
        Core environment class
        +reset() observation
        +step(action) observation, reward, done, info
        +render(mode) image
    }
    
    class SuperMarioBrosRandomStagesEnv {
        Random stage environment
        +reset(seed, options) observation
        +step(action) observation, reward, done, info
    }
    
    class ActionSpaces {
        +RIGHT_ONLY
        +SIMPLE_MOVEMENT
        +COMPLEX_MOVEMENT
    }
    
    class JoypadSpace {
        Action space wrapper
        +step(action) translates discrete to binary
    }
    
    gym_super_mario_bros --> SuperMarioBrosEnv : registers
    gym_super_mario_bros --> SuperMarioBrosRandomStagesEnv : registers
    gym_super_mario_bros --> ActionSpaces : provides
    ActionSpaces --> JoypadSpace : used with
    JoypadSpace --> SuperMarioBrosEnv : wraps
    JoypadSpace --> SuperMarioBrosRandomStagesEnv : wraps
```

Sources: [gym_super_mario_bros/actions.py:1-40](), [gym_super_mario_bros/smb_random_stages_env.py:1-181]()

## Basic Setup

After installation, you must import the package before using any environments:

```python
import gym_super_mario_bros
```

This import registers all the environments with OpenAI Gym, making them available through the `gym.make()` function.

### Environment Creation

To create a Super Mario Bros environment:

```python
env = gym_super_mario_bros.make('SuperMarioBros-v0')
```

Note that `gym_super_mario_bros.make` is just an alias for `gym.make` provided for convenience.

Sources: [README.md:39-66]()

### Action Space Configuration

By default, environments use the full NES action space (256 discrete actions). To create a more manageable action space, use the `JoypadSpace` wrapper with one of the predefined action sets:

```python
from nes_py.wrappers import JoypadSpace
from gym_super_mario_bros.actions import SIMPLE_MOVEMENT

env = gym_super_mario_bros.make('SuperMarioBros-v0')
env = JoypadSpace(env, SIMPLE_MOVEMENT)
```

Available action spaces:

| Action Space | Description | Actions |
|--------------|-------------|---------|
| `RIGHT_ONLY` | Only movement to the right | NOOP, right, right+A, right+B, right+A+B |
| `SIMPLE_MOVEMENT` | Basic movement | NOOP, right, right+A, right+B, right+A+B, A, left |
| `COMPLEX_MOVEMENT` | Advanced movement | NOOP, right, right+A, right+B, right+A+B, A, left, left+A, left+B, left+A+B, down, up |

Sources: [gym_super_mario_bros/actions.py:5-40](), [README.md:42-46]()

## Verification

To verify that the installation works correctly, run this simple example:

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

This creates a Super Mario Bros environment, applies the `SIMPLE_MOVEMENT` action space, and runs random actions while rendering the game.

Sources: [README.md:48-63]()

## Command Line Interface

The package includes a command-line interface for playing environments directly:

```mermaid
flowchart TD
    A["Command Line Interface"] --> B["Human Play Mode"]
    A --> C["Random Play Mode"]
    
    B --> D["gym_super_mario_bros -e SuperMarioBros-v0 -m human"]
    C --> E["gym_super_mario_bros -e SuperMarioBros-v0 -m random"]
    
    A --> F["Options"]
    F --> G["-e: environment ID"]
    F --> H["-m: mode (human or random)"]
    F --> I["-S: stages to sample from"]
```

Usage:

```bash
gym_super_mario_bros -e <environment ID> -m <mode>
```

Where:
- `-e, --env-id`: Environment ID (default: `SuperMarioBros-v0`)
- `-m, --mode`: Mode (`human` or `random`, default: `human`)
- `-S, --stages`: For random stage environments, specify which stages to include (e.g., `-S 1-4 2-4 3-4 4-4`)

Sources: [README.md:71-84](), [setup.py:46-50]()

## Troubleshooting

### Common Installation Issues

1. **Missing Dependencies**: If you encounter errors about missing dependencies, install them manually:
   ```bash
   pip install nes-py>=8.1.4 gym>=0.10.9
   ```

2. **Import Errors**: If you see `ModuleNotFoundError: No module named 'gym_super_mario_bros'`, verify the installation:
   ```bash
   pip list | grep gym-super-mario-bros
   ```

3. **Rendering Issues**: If rendering doesn't work, ensure you have the appropriate display libraries for your OS.

Sources: [setup.py:45](), [requirements.txt:1-11]()

## Next Steps

After successful installation and setup:
- Learn about the available environments in [Environment IDs](#5.1)
- Explore action spaces in more detail in [Action Spaces](#4)
- Understand the reward structure in [Reward Structure](#3.3)
- Learn about game state information in [Game State Information](#3.4)

---

# Page: Core Environment Architecture

# Core Environment Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_super_mario_bros/__init__.py](gym_super_mario_bros/__init__.py)
- [gym_super_mario_bros/smb_env.py](gym_super_mario_bros/smb_env.py)
- [gym_super_mario_bros/smb_random_stages_env.py](gym_super_mario_bros/smb_random_stages_env.py)

</details>



## Purpose and Scope

This document provides a technical overview of the core environment architecture in the gym-super-mario-bros package. It covers the main environment classes, their inheritance hierarchy, initialization processes, and how they interact with the NES emulator to provide a reinforcement learning interface for Super Mario Bros games.

For specific information about the `SuperMarioBrosEnv` class, see [SuperMarioBrosEnv](#3.1). For details on the random stages environment, see [SuperMarioBrosRandomStagesEnv](#3.2). For information about action spaces, see [Action Spaces](#4).

## Environment Class Hierarchy

The environment system is built on a hierarchy of classes that handle different aspects of the environment functionality:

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
    
    class "NESEnv" {
        <<from nes-py>>
        +ram
        +_frame_advance(action)
        +reset()
        +step(action)
        +render()
    }
    
    class "SuperMarioBrosEnv" {
        +reward_range: (-15, 15)
        +rom_mode: str
        +lost_levels: bool
        +target: tuple
        +is_single_stage_env: bool
        +_get_reward()
        +_get_done()
        +_get_info()
        +_did_step(done)
        +_will_reset()
        +_read_mem_range()
    }
    
    class "SuperMarioBrosRandomStagesEnv" {
        +envs: list
        +env: SuperMarioBrosEnv
        +np_random
        +stages
        +reset(seed, options)
        +step(action)
        +render(mode)
        +close()
    }
    
    "gym.Env" <|-- "NESEnv"
    "NESEnv" <|-- "SuperMarioBrosEnv"
    "gym.Env" <|-- "SuperMarioBrosRandomStagesEnv"
    "SuperMarioBrosRandomStagesEnv" o-- "SuperMarioBrosEnv" : contains
```

Sources: [gym_super_mario_bros/smb_env.py:28-422](), [gym_super_mario_bros/smb_random_stages_env.py:7-21]()

### Core Classes and Their Roles

- **gym.Env**: The OpenAI Gym environment interface that defines the standard methods required for reinforcement learning environments.
- **NESEnv**: Provided by the nes-py package, this class implements the gym.Env interface for NES games, handling the emulation of the NES console.
- **SuperMarioBrosEnv**: The main environment class for Super Mario Bros., extending NESEnv to handle Super Mario Bros.-specific logic such as reward calculation, game state tracking, and stage progression.
- **SuperMarioBrosRandomStagesEnv**: An environment that randomly selects levels, implementing the gym.Env interface directly and using SuperMarioBrosEnv instances internally.

Sources: [gym_super_mario_bros/__init__.py:1-12](), [gym_super_mario_bros/smb_env.py:28-33](), [gym_super_mario_bros/smb_random_stages_env.py:7-10]()

## Environment Component Relationships

The following diagram illustrates the relationships between the various components of the environment system:

```mermaid
graph TD
    A["User/RL Agent"] -->|"env.step(action)"| B["gym_super_mario_bros Environment"]
    B -->|"instantiates"| C["SuperMarioBrosEnv"]
    B -->|"or instantiates"| D["SuperMarioBrosRandomStagesEnv"]
    
    C -->|"extends"| E["NESEnv"]
    E -->|"implements"| F["gym.Env interface"]
    D -->|"implements"| F
    
    C -->|"rom_path(lost_levels, rom_mode)"| G["SMB ROM file"]
    E -->|"_frame_advance(action)"| H["NES Emulator"]
    
    D -->|"self.envs[world-1][stage-1]"| C
    
    C -->|"return value from step()[0]"| I["Observation: Game Frame"]
    C -->|"_get_reward()"| J["Reward Calculation"]
    C -->|"_frame_advance(action)"| K["Action Processing"]
    C -->|"_get_info()"| L["Game State Information"]
    
    J -->|"uses"| M["_x_reward"]
    J -->|"uses"| N["_time_penalty"]
    J -->|"uses"| O["_death_penalty"]
    
    L -->|"includes"| P["_world, _stage, _area"]
    L -->|"includes"| Q["_x_position, _y_position"]
    L -->|"includes"| R["_score, _time, _coins"]
    L -->|"includes"| S["_player_status"]
```

Sources: [gym_super_mario_bros/smb_env.py:31-418](), [gym_super_mario_bros/smb_random_stages_env.py:7-169]()

## Environment Initialization

### SuperMarioBrosEnv Initialization

The `SuperMarioBrosEnv` initialization process involves several key steps:

1. **ROM Selection**: Based on the `rom_mode` and `lost_levels` parameters, the appropriate ROM file is selected
2. **NESEnv Initialization**: The selected ROM is passed to the NESEnv constructor, which sets up the NES emulator
3. **Target Configuration**: If a target world and stage are provided, they are decoded and stored
4. **Start Screen Skipping**: The start screen is automatically skipped
5. **State Backup**: A backup of the initial state is created to allow for consistent resets

```mermaid
sequenceDiagram
    participant "Client Code" as Client
    participant "SuperMarioBrosEnv.__init__" as Init
    participant "rom_path()" as RomPath
    participant "NESEnv.__init__" as NESInit
    participant "decode_target()" as DecodeTarget
    participant "_skip_start_screen()" as SkipStart
    participant "_backup()" as Backup
    
    Client->>Init: SuperMarioBrosEnv(rom_mode, lost_levels, target)
    Init->>RomPath: rom_path(lost_levels, rom_mode)
    RomPath-->>Init: rom
    Init->>NESInit: super().__init__(rom)
    Init->>DecodeTarget: decode_target(target, lost_levels)
    DecodeTarget-->>Init: target
    Init->>Init: Store _target_world, _stage, _area
    Init->>Init: Initialize tracking variables
    Init->>Init: self.reset()
    Init->>SkipStart: _skip_start_screen()
    Init->>Backup: _backup()
```

Sources: [gym_super_mario_bros/smb_env.py:34-66]()

### SuperMarioBrosRandomStagesEnv Initialization

The `SuperMarioBrosRandomStagesEnv` initialization creates a 2D array of `SuperMarioBrosEnv` instances, one for each possible world and stage combination:

```mermaid
sequenceDiagram
    participant "Client Code" as Client
    participant "SuperMarioBrosRandomStagesEnv.__init__" as Init
    participant "SuperMarioBrosEnv" as SMBEnv
    
    Client->>Init: SuperMarioBrosRandomStagesEnv(rom_mode, stages)
    Init->>Init: self.np_random = np.random.RandomState()
    Init->>Init: self.envs = []
    
    loop For world in range(1, 9)
        Init->>Init: self.envs.append([])
        loop For stage in range(1, 5)
            Init->>Init: target = (world, stage)
            Init->>SMBEnv: env = SuperMarioBrosEnv(rom_mode, target=target)
            Init->>Init: self.envs[-1].append(env)
        end
    end
    
    Init->>Init: self.env = self.envs[0][0]
    Init->>Init: self.viewer = None
    Init->>Init: self.stages = stages
```

Sources: [gym_super_mario_bros/smb_random_stages_env.py:22-56]()

## Environment Lifecycle

The environment follows the standard OpenAI Gym lifecycle:

```mermaid
sequenceDiagram
    participant "Agent" as Agent
    participant "Environment" as Env
    participant "NES Emulator" as NES
    
    Agent->>Env: reset()
    Env->>Env: _will_reset()
    Env->>NES: Restore backup state
    Env->>Env: _did_reset()
    Env-->>Agent: Initial observation
    
    loop Until done
        Agent->>Env: step(action)
        Env->>NES: _frame_advance(action)
        NES-->>Env: New state
        Env->>Env: _get_reward()
        Env->>Env: _get_done()
        Env->>Env: _get_info()
        Env->>Env: _did_step(done)
        Env-->>Agent: observation, reward, done, info
    end
    
    Agent->>Env: close()
    Env->>NES: Close emulator
```

Sources: [gym_super_mario_bros/smb_env.py:359-418](), [gym_super_mario_bros/smb_random_stages_env.py:82-169]()

### Reset Process

For `SuperMarioBrosEnv`, the reset process involves:

1. Calling `_will_reset()` to reset tracking variables
2. Restoring the backup state
3. Calling `_did_reset()` to update tracking variables
4. Returning the initial observation

For `SuperMarioBrosRandomStagesEnv`, the reset process involves:

1. Setting the random seed if provided
2. Randomly selecting a world and stage (or from the provided subset of stages)
3. Setting the current environment to the selected world and stage
4. Resetting that environment
5. Returning the initial observation

Sources: [gym_super_mario_bros/smb_env.py:359-368](), [gym_super_mario_bros/smb_random_stages_env.py:82-119]()

### Step Process

For `SuperMarioBrosEnv`, the step process involves:

1. Passing the action to the NES emulator via `_frame_advance(action)`
2. Calculating the reward using `_get_reward()`
3. Determining if the episode is done using `_get_done()`
4. Gathering game state information using `_get_info()`
5. Handling post-step operations via `_did_step(done)` (skipping cutscenes, handling death, etc.)
6. Returning the observation, reward, done flag, and info dictionary

For `SuperMarioBrosRandomStagesEnv`, the step process simply delegates to the current `SuperMarioBrosEnv` instance.

Sources: [gym_super_mario_bros/smb_env.py:369-418](), [gym_super_mario_bros/smb_random_stages_env.py:121-136]()

## Game State Management

`SuperMarioBrosEnv` includes methods for reading and managing the game state via the NES emulator's RAM:

### RAM Reading Methods

| Method | Description | RAM Addresses |
|--------|-------------|---------------|
| `_level` | Current level value | 0x075f, 0x075c |
| `_world` | Current world (1-8) | 0x075f |
| `_stage` | Current stage (1-4) | 0x075c |
| `_area` | Current area (1-5) | 0x0760 |
| `_score` | Player score | 0x07de-0x07e3 |
| `_time` | Time left | 0x07f8-0x07fa |
| `_coins` | Collected coins | 0x07ed-0x07ee |
| `_life` | Remaining lives | 0x075a |
| `_x_position` | Horizontal position | 0x6d, 0x86 |
| `_y_position` | Vertical position | 0x03b8, 0x00b5 |
| `_player_status` | Mario's status (small, tall, fireball) | 0x0756 |
| `_player_state` | Mario's state (normal, dying, etc.) | 0x000e |

Sources: [gym_super_mario_bros/smb_env.py:72-238]()

### Game State Helpers

The environment includes several helper methods to manage game state and provide a clean interface for RL agents:

| Method | Purpose |
|--------|---------|
| `_is_dying` | Check if Mario is in dying animation |
| `_is_dead` | Check if Mario is dead |
| `_is_game_over` | Check if the game has ended |
| `_is_busy` | Check if Mario is busy with in-game transitions |
| `_is_world_over` | Check if the world is over |
| `_is_stage_over` | Check if the stage is over |
| `_flag_get` | Check if Mario reached a flag |
| `_write_stage` | Write stage data to RAM |
| `_runout_prelevel_timer` | Force the pre-level timer to 0 |
| `_skip_change_area` | Skip change area animations |
| `_skip_occupied_states` | Skip occupied states |
| `_skip_start_screen` | Skip the start screen |
| `_skip_end_of_world` | Skip end of world cutscenes |
| `_kill_mario` | Skip death animation |

Sources: [gym_super_mario_bros/smb_env.py:209-322]()

## Reward Calculation

The reward function in `SuperMarioBrosEnv` aims to encourage the agent to move right through levels as quickly as possible without dying:

```mermaid
graph TD
    A["_get_reward()"] -->|"returns sum of"| B["_x_reward"]
    A -->|"returns sum of"| C["_time_penalty"]
    A -->|"returns sum of"| D["_death_penalty"]
    
    B -->|"calculates"| E["self._x_position - self._x_position_last"]
    C -->|"calculates"| F["self._time - self._time_last"]
    D -->|"returns"| G["-25 if dying/dead, 0 otherwise"]
    
    E -->|"updates"| H["self._x_position_last"]
    F -->|"updates"| I["self._time_last"]
    
    A -->|"rewards range"| J["(-15, 15)"]
```

Sources: [gym_super_mario_bros/smb_env.py:324-357](), [gym_super_mario_bros/smb_env.py:395-397]()

## Key Components of Reward Function

1. **X-Position Reward** (`_x_reward`): 
   - Rewards forward progress (positive value when moving right)
   - Penalizes backward movement (negative value when moving left)
   - Returns 0 if the change is too large (typically happens after death)

2. **Time Penalty** (`_time_penalty`):
   - Penalizes the agent as the in-game timer counts down
   - Encourages completing levels quickly
   - Returns 0 if time increases (typically happens after reset)

3. **Death Penalty** (`_death_penalty`):
   - Returns -25 if Mario is dying or dead
   - Returns 0 otherwise
   - Discourages actions that lead to death

Sources: [gym_super_mario_bros/smb_env.py:324-348](), [README.md:166-194]()

## Summary

The core environment architecture of gym-super-mario-bros provides a clean interface for reinforcement learning agents to interact with Super Mario Bros games. The system is built around two main environment classes:

1. `SuperMarioBrosEnv`: Handles the core functionality of interacting with the NES emulator, tracking game state, calculating rewards, and managing the environment lifecycle.

2. `SuperMarioBrosRandomStagesEnv`: Provides a wrapper around multiple `SuperMarioBrosEnv` instances to support random stage selection.

Both environments implement the OpenAI Gym interface, allowing them to be used with standard reinforcement learning algorithms and frameworks. The system handles many game-specific details automatically, such as skipping cutscenes and non-interactive sections, providing a streamlined experience for RL agents.

Sources: [gym_super_mario_bros/smb_env.py:1-422](), [gym_super_mario_bros/smb_random_stages_env.py:1-181]()

---

# Page: SuperMarioBrosEnv

# SuperMarioBrosEnv

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_super_mario_bros/__init__.py](gym_super_mario_bros/__init__.py)
- [gym_super_mario_bros/smb_env.py](gym_super_mario_bros/smb_env.py)

</details>



`SuperMarioBrosEnv` is the core environment class in the gym-super-mario-bros package. It implements the OpenAI Gym interface for Super Mario Bros (and Super Mario Bros: The Lost Levels), allowing reinforcement learning agents to interact with the game. This document provides detailed information about the environment's implementation, internal mechanics, and interface.

For information about the random stage selection environment, see [SuperMarioBrosRandomStagesEnv](#3.2).

## Class Overview

`SuperMarioBrosEnv` extends the `NESEnv` class from the nes-py package, which provides the base functionality for Nintendo Entertainment System (NES) emulation. The class implements the standard OpenAI Gym interface methods (`reset()`, `step()`, etc.) and provides additional methods for accessing the game state and managing the game flow.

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
    
    class "NESEnv" {
        <<from nes-py>>
        +ram
        +_frame_advance(action)
        +reset()
        +step(action)
        +render()
    }
    
    class "SuperMarioBrosEnv" {
        +reward_range: (-15, 15)
        +__init__(rom_mode, lost_levels, target)
        +is_single_stage_env
        +_get_reward()
        +_get_done()
        +_get_info()
        +_did_step(done)
        +_will_reset()
        +_read_mem_range()
    }
    
    "gym.Env" <|-- "NESEnv"
    "NESEnv" <|-- "SuperMarioBrosEnv"
```

Sources: [gym_super_mario_bros/smb_env.py:28-421]()

## Initialization and Configuration

The `SuperMarioBrosEnv` constructor accepts three parameters:

- `rom_mode`: Determines the visual mode of the ROM (vanilla, pixel, downsample, rectangle)
- `lost_levels`: Boolean flag indicating whether to load the original Super Mario Bros. or Super Mario Bros.: The Lost Levels
- `target`: Optional tuple of (world, stage, area) to play as a specific level

```mermaid
flowchart TD
    A["__init__(rom_mode, lost_levels, target)"] --> B["Load ROM based on mode and lost_levels"]
    B --> C["Initialize NESEnv with ROM path"]
    C --> D["Set target world, stage, and area"]
    D --> E["Initialize tracking variables"]
    E --> F["Reset environment"]
    F --> G["Skip start screen"]
    G --> H["Create backup state"]
```

Sources: [gym_super_mario_bros/smb_env.py:34-66]()

The initialization process loads the appropriate ROM based on the `rom_mode` and `lost_levels` parameters, sets up the target world and stage, initializes tracking variables for rewards calculation, skips the start screen, and creates a backup state for future resets.

## Game State Representation

The `SuperMarioBrosEnv` class provides numerous properties to access the game state through the NES RAM. These properties can be categorized as follows:

### Level and Position Information

| Property | Description | RAM Addresses |
|----------|-------------|---------------|
| `_level` | Current level number | 0x075f, 0x075c |
| `_world` | Current world (1-8) | 0x075f |
| `_stage` | Current stage (1-4) | 0x075c |
| `_area` | Current area (1-5) | 0x0760 |
| `_x_position` | Horizontal position in the level | 0x6d, 0x86 |
| `_left_x_position` | Pixels from left of screen | 0x86, 0x071c |
| `_y_position` | Vertical position | 0x03b8, 0x00b5 |
| `_y_pixel` | Raw vertical pixel coordinate | 0x03b8 |
| `_y_viewport` | Vertical viewport status | 0x00b5 |

Sources: [gym_super_mario_bros/smb_env.py:96-179]()

### Game Status Information

| Property | Description | RAM Addresses |
|----------|-------------|---------------|
| `_score` | Current score (0-999990) | 0x07de-0x07e3 |
| `_time` | Time left (0-999) | 0x07f8-0x07fa |
| `_coins` | Coins collected (0-99) | 0x07ed-0x07ee |
| `_life` | Remaining lives | 0x075a |
| `_player_status` | Mario's power-up status | 0x0756 |
| `_player_state` | Mario's state (normal, climbing, etc.) | 0x000e |

Sources: [gym_super_mario_bros/smb_env.py:117-136](), [gym_super_mario_bros/smb_env.py:182-206]()

### Game State Detection

| Property | Description |
|----------|-------------|
| `_is_dying` | Whether Mario is in dying animation |
| `_is_dead` | Whether Mario is dead |
| `_is_game_over` | Whether the game has ended |
| `_is_busy` | Whether Mario is in a busy state |
| `_is_world_over` | Whether the current world is completed |
| `_is_stage_over` | Whether the current stage is completed |
| `_flag_get` | Whether Mario has reached a flag |

Sources: [gym_super_mario_bros/smb_env.py:208-256]()

## Reward Structure

The reward function in `SuperMarioBrosEnv` combines three components:

1. **X Position Reward**: Reward for right/left movement between steps
2. **Time Penalty**: Penalty for the game timer ticking down
3. **Death Penalty**: Large negative reward for dying

```mermaid
flowchart TB
    A["_get_reward()"] --> B["_x_reward"]
    A --> C["_time_penalty"]
    A --> D["_death_penalty"]
    
    B --> E["Calculate x_position - x_position_last"]
    E --> F["Update x_position_last"]
    E --> G["Validate reward magnitude"]
    
    C --> H["Calculate time - time_last"]
    H --> I["Update time_last"]
    H --> J["Validate time difference"]
    
    D --> K{"is_dying or is_dead?"}
    K -->|"Yes"| L["-25 penalty"]
    K -->|"No"| M["0 penalty"]
    
    G --> N["Sum all reward components"]
    J --> N
    L --> N
    M --> N
```

Sources: [gym_super_mario_bros/smb_env.py:324-397]()

The reward range is defined as (-15, 15), though the death penalty alone can cause rewards below this range.

## Game Flow Management

The `SuperMarioBrosEnv` class includes several methods to manage the game flow and handle special cases:

### 1. RAM Hacking Methods

```mermaid
flowchart LR
    A["RAM Hacking Methods"] --> B["_write_stage()"]
    A --> C["_runout_prelevel_timer()"]
    A --> D["_skip_change_area()"]
    A --> E["_skip_occupied_states()"]
    A --> F["_skip_start_screen()"]
    A --> G["_skip_end_of_world()"]
    A --> H["_kill_mario()"]
    
    B --> I["Write world/stage/area to RAM"]
    C --> J["Force pre-level timer to 0"]
    D --> K["Skip area change animations"]
    E --> L["Skip busy states"]
    F --> M["Skip title screen"]
    G --> N["Skip end-of-world cutscenes"]
    H --> O["Force Mario's state to dead"]
```

Sources: [gym_super_mario_bros/smb_env.py:260-321]()

### 2. OpenAI Gym Interface Implementation

The `SuperMarioBrosEnv` implements the core methods required by the OpenAI Gym interface:

| Method | Description |
|--------|-------------|
| `_will_reset()` | Reset state tracking variables before environment reset |
| `_did_reset()` | Update tracking variables after environment reset |
| `_did_step(done)` | Handle RAM hacking after each step |
| `_get_reward()` | Calculate reward after each step |
| `_get_done()` | Determine if the episode is over |
| `_get_info()` | Return additional information dictionary |

Sources: [gym_super_mario_bros/smb_env.py:359-418]()

## Game Information Dictionary

The `_get_info()` method returns a dictionary with detailed game state information that can be used for debugging or more advanced reward shaping:

```python
{
    'coins': Current coin count,
    'flag_get': Whether Mario reached the flag,
    'life': Remaining lives,
    'score': Current score,
    'stage': Current stage number,
    'status': Mario's power-up status,
    'time': Time remaining,
    'world': Current world number,
    'x_pos': Mario's x position,
    'y_pos': Mario's y position
}
```

Sources: [gym_super_mario_bros/smb_env.py:405-418]()

## Episode Termination

The `_get_done()` method determines when an episode is considered complete:

- In single-stage mode: returns `True` when Mario dies or reaches the flag
- In normal mode: returns `True` only when the game is over (all lives lost)

Sources: [gym_super_mario_bros/smb_env.py:399-403]()

## Usage Example

The `SuperMarioBrosEnv` class implements the standard OpenAI Gym interface, making it easy to use with reinforcement learning algorithms:

```python
import gym_super_mario_bros
from gym_super_mario_bros.smb_env import SuperMarioBrosEnv

# Create the environment
env = SuperMarioBrosEnv(rom_mode='vanilla', lost_levels=False, target=(1, 1, 1))

# Reset the environment
obs = env.reset()

# Take action and observe result
action = 0  # NOOP
obs, reward, done, info = env.step(action)

# Render the environment
env.render()

# Close the environment
env.close()
```

Note that while this example shows direct instantiation, it's generally recommended to use the `make()` function to create environments with properly configured wrappers. See [Environment Registration](#5) for more details.

---

# Page: SuperMarioBrosRandomStagesEnv

# SuperMarioBrosRandomStagesEnv

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_super_mario_bros/smb_random_stages_env.py](gym_super_mario_bros/smb_random_stages_env.py)

</details>



## Purpose

This document provides a technical reference for the `SuperMarioBrosRandomStagesEnv` class, which creates an OpenAI Gym environment that randomly selects Super Mario Bros levels (stages) for reinforcement learning agents. The environment selects a new random stage upon each reset, offering a way to train agents against diverse level layouts. For information about the base environment implementation, see [SuperMarioBrosEnv](#3.1).

## Class Overview

`SuperMarioBrosRandomStagesEnv` is a specialized environment that wraps multiple instances of `SuperMarioBrosEnv`, each configured for a specific world and stage combination. It inherits directly from `gym.Env` rather than extending `SuperMarioBrosEnv`, instead containing instances of the latter as internal components.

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
    
    class "SuperMarioBrosRandomStagesEnv" {
        +metadata
        +reward_range
        +observation_space
        +action_space
        +envs[][]
        +env
        +np_random
        +stages
        +__init__(rom_mode, stages)
        +reset(seed, options)
        +step(action)
        +render(mode)
        +close()
    }
    
    class "SuperMarioBrosEnv" {
        +reward_range
        +rom_mode
        +target
        +is_single_stage_env
        +reset()
        +step(action)
        +_get_reward()
    }
    
    "gym.Env" <|-- "SuperMarioBrosRandomStagesEnv" : implements
    "SuperMarioBrosRandomStagesEnv" o-- "SuperMarioBrosEnv" : contains
```

Sources: [gym_super_mario_bros/smb_random_stages_env.py:7-21]()

## Core Properties

`SuperMarioBrosRandomStagesEnv` directly adopts several properties from `SuperMarioBrosEnv`:

| Property | Description |
|----------|-------------|
| `metadata` | Contains rendering information like frame speed |
| `reward_range` | The range of possible rewards: (-15, 15) |
| `observation_space` | The shape and data type of the game screen observation |
| `action_space` | The available button combinations (inherited from NES controller) |

Sources: [gym_super_mario_bros/smb_random_stages_env.py:11-20]()

## Initialization and Structure

When initialized, `SuperMarioBrosRandomStagesEnv` creates a 2D array of environments—one for each stage in each world of Super Mario Bros:

```mermaid
graph TD
    subgraph "SuperMarioBrosRandomStagesEnv"
        RS["self"] --- NP["np_random\nRandom number generator"]
        RS --- ENVS["envs[][]\nMatrix of environments"]
        RS --- ENV["env\nCurrently selected environment"]
        RS --- STAGES["stages\nOptional subset of stages"]
        
        ENVS --- W1["World 1"]
        ENVS --- W2["World 2"]
        ENVS --- W3["..."]
        ENVS --- W8["World 8"]
        
        W1 --- W1S1["Stage 1-1"]
        W1 --- W1S2["Stage 1-2"]
        W1 --- W1S3["Stage 1-3"]
        W1 --- W1S4["Stage 1-4"]
        
        W8 --- W8S1["Stage 8-1"]
        W8 --- W8S2["Stage 8-2"]
        W8 --- W8S3["Stage 8-3"]
        W8 --- W8S4["Stage 8-4"]
    end
    
    ENV -.-> W1S1
```

Sources: [gym_super_mario_bros/smb_random_stages_env.py:22-55]()

The initialization process:
1. Creates a dedicated random number generator (`np_random`)
2. Initializes a 2D list structure (`envs`) to store environment instances
3. Creates 32 separate `SuperMarioBrosEnv` instances (8 worlds × 4 stages)
4. Stores an optional subset of stages to sample from (`stages`)
5. Sets the initial environment reference to the first stage (world 1-1)

Sources: [gym_super_mario_bros/smb_random_stages_env.py:22-55]()

## Random Stage Selection Process

The core functionality of this environment is the random stage selection that occurs during the `reset()` method:

```mermaid
flowchart TD
    R["reset(seed, options)"] --> S1{"Seed provided?"}
    S1 -->|"Yes"| S2["Seed random number generator"]
    S1 -->|"No"| S3["Use existing RNG state"]
    
    S2 --> S4{"Custom stages in\noptions or self.stages?"}
    S3 --> S4
    
    S4 -->|"Yes"| S5["Select random stage from\ncustom stage list"]
    S4 -->|"No"| S6["Select random world (1-8)\nand stage (1-4)"]
    
    S5 --> S7["Parse world-stage format\n(e.g., '1-1' to world=0, stage=0)"]
    S6 --> S8["Convert to zero-indexed\n(world-1, stage-1)"]
    
    S7 --> S9["Set self.env to the selected\nSuperMarioBrosEnv instance"]
    S8 --> S9
    
    S9 --> S10["Call reset() on the\nselected environment"]
    
    S10 --> S11["Return initial observation"]
```

Sources: [gym_super_mario_bros/smb_random_stages_env.py:82-119]()

The stage selection supports two modes:
1. **Full randomization**: Selects any of the 32 stages (default)
2. **Subset randomization**: Selects only from a user-specified subset of stages

The subset specification uses a format like `'1-4'` to indicate world 1, stage 4.

Sources: [gym_super_mario_bros/smb_random_stages_env.py:97-113](), [README.md:133-160]()

## Method Delegation Pattern

The class uses a delegation pattern—most methods forward calls to the currently selected `SuperMarioBrosEnv` instance:

```mermaid
sequenceDiagram
    participant Agent
    participant RandomStagesEnv as "SuperMarioBrosRandomStagesEnv"
    participant CurrentEnv as "self.env (current SuperMarioBrosEnv)"
    
    Agent->>RandomStagesEnv: reset(seed, options)
    RandomStagesEnv->>RandomStagesEnv: Select random stage
    RandomStagesEnv->>CurrentEnv: reset(seed, options)
    CurrentEnv-->>RandomStagesEnv: initial observation
    RandomStagesEnv-->>Agent: initial observation
    
    Agent->>RandomStagesEnv: step(action)
    RandomStagesEnv->>CurrentEnv: step(action)
    CurrentEnv-->>RandomStagesEnv: observation, reward, done, info
    RandomStagesEnv-->>Agent: observation, reward, done, info
    
    Agent->>RandomStagesEnv: render(mode)
    RandomStagesEnv->>CurrentEnv: render(mode)
    CurrentEnv-->>RandomStagesEnv: rendered frame
    RandomStagesEnv-->>Agent: rendered frame
```

Sources: [gym_super_mario_bros/smb_random_stages_env.py:121-177]()

## API Reference

### Constructor

```python
SuperMarioBrosRandomStagesEnv(rom_mode='vanilla', stages=None)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `rom_mode` | str | The ROM mode to use: 'vanilla', 'pixel', 'downsample', or 'rectangle' |
| `stages` | list | Optional list of stages to sample from (e.g., ['1-1', '2-4']) |

Sources: [gym_super_mario_bros/smb_random_stages_env.py:22-55]()

### Methods

| Method | Description |
|--------|-------------|
| `seed(seed=None)` | Seeds the random number generator for stage selection |
| `reset(seed=None, options=None, return_info=None)` | Selects a random stage and resets it |
| `step(action)` | Executes the action on the current environment |
| `render(mode='human')` | Renders the current environment |
| `close()` | Closes all environments and releases resources |
| `get_keys_to_action()` | Returns keyboard mapping for human play |
| `get_action_meanings()` | Returns human-readable action descriptions |

Sources: [gym_super_mario_bros/smb_random_stages_env.py:57-177]()

## Usage Examples

### Basic Usage

```python
# Import required modules
import gym
import gym_super_mario_bros
from nes_py.wrappers import JoypadSpace
from gym_super_mario_bros.actions import SIMPLE_MOVEMENT

# Create random stages environment
env = gym.make('SuperMarioBrosRandomStages-v0')

# Apply action space simplification
env = JoypadSpace(env, SIMPLE_MOVEMENT)

# Set a seed for reproducibility
env.seed(42)

# Training loop
for episode in range(10):
    obs = env.reset()  # Random stage selected here
    done = False
    total_reward = 0
    
    while not done:
        action = env.action_space.sample()  # Random action
        obs, reward, done, info = env.step(action)
        total_reward += reward
        
    print(f"Episode {episode}, Total Reward: {total_reward}")
```

Sources: [README.md:48-63](), [README.md:133-142]()

### Specifying a Custom Stage Subset

```python
# Only sample from castle levels (stages ending with -4)
castle_env = gym.make('SuperMarioBrosRandomStages-v0', 
                      stages=['1-4', '2-4', '3-4', '4-4', '5-4', '6-4', '7-4', '8-4'])

# Or specify stages during reset
obs = env.reset(options={'stages': ['1-2', '4-2']})  # Only underground levels
```

Sources: [README.md:143-160](), [gym_super_mario_bros/smb_random_stages_env.py:82-119]()

## Resource Management

The class properly manages resources by closing all 32 environment instances when `close()` is called. This is important to prevent memory leaks, especially when multiple environments are created during training experiments.

```mermaid
flowchart TD
    C["close()"] --> C1{"Is env None?"}
    C1 -->|"Yes"| C2["Raise ValueError\n'env already closed'"]
    C1 -->|"No"| C3["Iterate through all\nworld-stage environments"]
    C3 --> C4["Close each environment"]
    C4 --> C5["Set self.env = None"]
    C5 --> C6{"Is viewer None?"}
    C6 -->|"No"| C7["Close viewer"]
    C6 -->|"Yes"| C8["Done"]
    C7 --> C8
```

Sources: [gym_super_mario_bros/smb_random_stages_env.py:138-154]()

## Related Environment Variants

For information about other environment variants:
- For the base environment implementation, see [SuperMarioBrosEnv](#3.1)
- For details on the reward structure, see [Reward Structure](#3.3)
- For available action spaces, see [Action Spaces](#4)
- For all available environment IDs, see [Environment IDs](#5.1)

Sources: [README.md:85-132]()

---

# Page: Reward Structure

# Reward Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_super_mario_bros/__init__.py](gym_super_mario_bros/__init__.py)
- [gym_super_mario_bros/smb_env.py](gym_super_mario_bros/smb_env.py)
- [gym_super_mario_bros/smb_random_stages_env.py](gym_super_mario_bros/smb_random_stages_env.py)

</details>



This document explains the reward calculation system in the gym-super-mario-bros environment. The reward structure is designed to incentivize agents to move Mario as far right as possible, as quickly as possible, without dying. For information about other aspects of game state information returned during play, see [Game State Information](#3.4).

## Reward Range

The reward for each step is clipped to the range of -15 to 15, as defined in the `SuperMarioBrosEnv` class:

```mermaid
graph LR
    A["reward_range = (-15, 15)"]
```

Sources: [gym_super_mario_bros/smb_env.py:32]()

## Reward Components

The reward function comprises three main components:

```mermaid
flowchart TD
    A["_get_reward()"] --> B["_x_reward"]
    A --> C["_time_penalty"]
    A --> D["_death_penalty"]
    B --> E["Total Reward"]
    C --> E
    D --> E
    
    subgraph "SuperMarioBrosEnv Reward Calculation"
    A
    B
    C
    D
    E
    end
```

Sources: [gym_super_mario_bros/smb_env.py:395-397]()

### X-Position Reward

The x-position reward encourages rightward movement through the level:

```mermaid
flowchart TD
    A["_x_reward property"] --> B["Calculate difference:\n_x_position - _x_position_last"]
    B --> C{"Is difference\ntoo large?"}
    C -->|"Yes (< -5 or > 5)"| D["Return 0\n(likely position reset)"]
    C -->|"No"| E["Return difference"]
    
    subgraph "X-Position Reward Calculation"
    A
    B
    C
    D
    E
    end
```

- The reward is the difference between the current and previous x-position
- If the difference is too large (< -5 or > 5), it returns 0 to handle position resets (e.g., after death)
- Positive values indicate rightward movement
- Negative values indicate leftward movement
- Zero indicates no horizontal movement

Sources: [gym_super_mario_bros/smb_env.py:324-336]()

### Time Penalty

The time penalty discourages the agent from standing still:

```mermaid
flowchart TD
    A["_time_penalty property"] --> B["Calculate difference:\n_time - _time_last"]
    B --> C{"Is difference\npositive?"}
    C -->|"Yes"| D["Return 0\n(likely game reset)"]
    C -->|"No"| E["Return difference\n(negative value)"]
    
    subgraph "Time Penalty Calculation"
    A
    B
    C
    D
    E
    end
```

- The penalty is the difference between the current and previous game clock values
- Since time always decreases, a positive difference indicates a game reset, resulting in a 0 penalty
- The penalty is typically negative or zero
- This component encourages the agent to complete levels quickly

Sources: [gym_super_mario_bros/smb_env.py:338-347]()

### Death Penalty

The death penalty discourages agent deaths:

```mermaid
flowchart TD
    A["_death_penalty property"] --> B{"Is Mario\ndying or dead?"}
    B -->|"Yes"| C["Return -25"]
    B -->|"No"| D["Return 0"]
    
    subgraph "Death Penalty Calculation"
    A
    B
    C
    D
    end
```

- Returns -25 if Mario is dying or dead
- Returns 0 otherwise
- This significant penalty encourages the agent to avoid death

Sources: [gym_super_mario_bros/smb_env.py:349-355]()

## Reward Calculation in Environment Step

The reward calculation is part of the environment's step method, which processes an action and returns the new state, reward, done flag, and info dictionary:

```mermaid
sequenceDiagram
    participant Agent
    participant Step as "env.step(action)"
    participant GetReward as "_get_reward()"
    participant XReward as "_x_reward"
    participant TimePenalty as "_time_penalty"
    participant DeathPenalty as "_death_penalty"
    
    Agent->>Step: action
    Step->>GetReward: Calculate reward
    GetReward->>XReward: Get movement reward
    GetReward->>TimePenalty: Get time penalty
    GetReward->>DeathPenalty: Get death penalty
    GetReward-->>Step: Return sum of components
    Step-->>Agent: state, reward, done, info
```

Sources: [gym_super_mario_bros/smb_env.py:395-397]()

## Integration with Environment Classes

Both environment types in the system use the same reward structure:

```mermaid
classDiagram
    class SuperMarioBrosEnv {
        +reward_range: (-15, 15)
        +_x_reward()
        +_time_penalty()
        +_death_penalty()
        +_get_reward()
    }
    
    class SuperMarioBrosRandomStagesEnv {
        +reward_range: (-15, 15)
        +step(action)
    }
    
    SuperMarioBrosRandomStagesEnv --> SuperMarioBrosEnv: delegates reward calculation
```

The `SuperMarioBrosRandomStagesEnv` class delegates the reward calculation to the underlying `SuperMarioBrosEnv` instance through its `step` method.

Sources: [gym_super_mario_bros/smb_random_stages_env.py:121-136](), [gym_super_mario_bros/smb_env.py:395-397]()

## Reward Structure Comparison

| Component | Formula | Purpose | Range |
|-----------|---------|---------|-------|
| X-Position Reward | `x₁ - x₀` | Encourage rightward movement | Variable (typically small integers) |
| Time Penalty | `time₁ - time₀` | Discourage standing still | ≤ 0 (typically small negative integers) |
| Death Penalty | `-25` if dying/dead, `0` otherwise | Discourage deaths | {-25, 0} |
| Total Reward | Sum of all components | Overall incentive structure | Clipped to (-15, 15) |

Sources: [gym_super_mario_bros/smb_env.py:324-355](), [gym_super_mario_bros/smb_env.py:395-397]()

## Design Rationale

The reward structure is designed to align with the objective of Super Mario Bros - completing levels by moving right while avoiding hazards. The components create a balanced incentive system:

1. The x-position reward encourages exploration and progress
2. The time penalty creates urgency and prevents stalling
3. The death penalty strongly discourages risky behavior

Together, these components create a sparse but informative reward signal that guides reinforcement learning agents toward successful gameplay strategies.

Sources: [gym_super_mario_bros/smb_env.py:324-355](), [README.md:166-194]()

---

# Page: Game State Information

# Game State Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_super_mario_bros/__init__.py](gym_super_mario_bros/__init__.py)
- [gym_super_mario_bros/smb_env.py](gym_super_mario_bros/smb_env.py)
- [gym_super_mario_bros/smb_random_stages_env.py](gym_super_mario_bros/smb_random_stages_env.py)

</details>



This document describes the game state information provided by the gym-super-mario-bros environment through the `info` dictionary returned by the `step` method. This information enables reinforcement learning agents to make informed decisions based on Mario's status, position, and other game metrics. For information about how rewards are calculated using this state information, see [Reward Structure](#3.3).

## Info Dictionary Overview

When an agent interacts with the Super Mario Bros environment by calling the `step` method, it receives an `info` dictionary containing key game state information. This dictionary provides a snapshot of the current game state beyond what is visible in the screen observation.

```mermaid
graph TD
    A["Agent calls env.step(action)"] --> B["Environment advances game state"]
    B --> C["Return tuple (observation, reward, done, info)"]
    C --> D["info dictionary containing game state metrics"]
    
    D --> E["coins"]
    D --> F["flag_get"]
    D --> G["life"]
    D --> H["score"]
    D --> I["stage"]
    D --> J["status"]
    D --> K["time"]
    D --> L["world"]
    D --> M["x_pos"]
    D --> N["y_pos"]
```

The `info` dictionary contains the following keys:

| Key | Type | Description |
|:----|:-----|:------------|
| `coins` | `int` | The number of collected coins |
| `flag_get` | `bool` | True if Mario reached a flag or ax |
| `life` | `int` | The number of lives left, i.e., {3, 2, 1} |
| `score` | `int` | The cumulative in-game score |
| `stage` | `int` | The current stage, i.e., {1, ..., 4} |
| `status` | `str` | Mario's status, i.e., {'small', 'tall', 'fireball'} |
| `time` | `int` | The time left on the clock |
| `world` | `int` | The current world, i.e., {1, ..., 8} |
| `x_pos` | `int` | Mario's x position in the stage (from the left) |
| `y_pos` | `int` | Mario's y position in the stage (from the bottom) |

Sources: [README.md:196-212](), [gym_super_mario_bros/smb_env.py:405-418]()

## Internal State Tracking

The `SuperMarioBrosEnv` class tracks the game state by reading specific memory addresses from the NES emulator's RAM. Each piece of information in the `info` dictionary is derived from one or more memory addresses.

```mermaid
graph TD
    subgraph "NES_Emulator"
        RAM["NES RAM"]
    end
    
    subgraph "SuperMarioBrosEnv"
        RAM --> |"Read Memory"| STATE["Internal State Properties"]
        STATE --> |"_get_info()"| INFO["info dictionary"]
    end
    
    STATE --> SCORE["_score: 0x07de-0x07e3"]
    STATE --> TIME["_time: 0x07f8-0x07fa"]
    STATE --> COINS["_coins: 0x07ed-0x07ee"]
    STATE --> LIFE["_life: 0x075a"]
    STATE --> WORLD["_world: 0x075f"]
    STATE --> STAGE["_stage: 0x075c"]
    STATE --> AREA["_area: 0x0760"]
    STATE --> XPOS["_x_position: 0x6d, 0x86"]
    STATE --> YPOS["_y_position: 0x03b8, 0x00b5"]
    STATE --> STATUS["_player_status: 0x0756"]
    STATE --> STATE_VAL["_player_state: 0x000e"]
    STATE --> IS_DYING["_is_dying"]
    STATE --> IS_DEAD["_is_dead"]
    STATE --> FLAG_GET["_flag_get"]
```

Sources: [gym_super_mario_bros/smb_env.py:72-256]()

### Key State Properties

The environment maintains numerous internal properties that track different aspects of the game state. Below are some of the most important ones:

#### Position Tracking

- `_x_position`: Tracks Mario's horizontal position in the level
  - Calculated from page number (RAM address 0x6d) and x-position within the page (0x86)
  - Used for reward calculation and determining progress

- `_y_position`: Tracks Mario's vertical position
  - Calculated from y-pixel (RAM address 0x03b8) and y-viewport (0x00b5)
  - Inverted so that higher values mean Mario is higher in the level

Sources: [gym_super_mario_bros/smb_env.py:139-179]()

#### Game Progress Tracking

- `_world`, `_stage`, `_area`: Track which level Mario is in
- `_time`: Remaining time on the clock
- `_score`: Current game score
- `_coins`: Number of collected coins

Sources: [gym_super_mario_bros/smb_env.py:96-131]()

#### Mario's Status

- `_player_status`: Mario's power-up state ('small', 'tall', 'fireball')
- `_player_state`: Detailed state of Mario (normal, climbing, entering pipe, dead, etc.)
- `_is_dying`: Whether Mario is in the dying animation
- `_is_dead`: Whether Mario is dead
- `_is_game_over`: Whether the game is over (no lives left)
- `_flag_get`: Whether Mario has reached the end-of-level flag or ax

Sources: [gym_super_mario_bros/smb_env.py:182-256]()

## How Game State Information is Generated

The `_get_info` method constructs the `info` dictionary by gathering data from the internal state properties. Each call to `step` generates a fresh info dictionary with the current game state.

```mermaid
graph LR
    subgraph "SuperMarioBrosEnv.step(action)"
        STEP["step(action)"] --> ADVANCE["_frame_advance(action)"]
        ADVANCE --> GET_REWARD["_get_reward()"]
        ADVANCE --> GET_DONE["_get_done()"]
        ADVANCE --> GET_INFO["_get_info()"]
        GET_INFO --> INFO["info dictionary"]
    end
    
    INFO --> COINS["coins: _coins property"]
    INFO --> FLAG_GET["flag_get: _flag_get property"]
    INFO --> LIFE["life: _life property"]
    INFO --> SCORE["score: _score property"]
    INFO --> STAGE["stage: _stage property"]
    INFO --> STATUS["status: _player_status property"]
    INFO --> TIME["time: _time property"]
    INFO --> WORLD["world: _world property"]
    INFO --> XPOS["x_pos: _x_position property"]
    INFO --> YPOS["y_pos: _y_position property"]
```

Sources: [gym_super_mario_bros/smb_env.py:405-418]()

## Using Game State Information

The `info` dictionary provides valuable information that can be used by reinforcement learning agents in various ways:

1. **Feature Engineering**: Agents can use position, status, and other metrics as additional input features
2. **Reward Shaping**: Custom reward functions can be created using information like coins collected or time remaining
3. **Progress Monitoring**: The `x_pos` value can be used to track how far Mario has progressed in a level
4. **End Condition Detection**: The `flag_get` boolean indicates when Mario has successfully completed a level

Example of accessing the info dictionary:

```python
observation, reward, done, info = env.step(action)

# Access Mario's position
x_position = info['x_pos']
y_position = info['y_pos']

# Check if Mario has reached a flag
if info['flag_get']:
    print("Level completed!")

# Check Mario's power-up status
if info['status'] == 'fireball':
    print("Mario has fireball power!")
```

## Relationship to Reward Calculation

The game state information is also used internally to calculate the reward returned by the `step` method. The reward function uses three components from the game state:

1. **x-position change**: The difference in Mario's x-position between steps (`_x_reward`)
2. **Time penalty**: The difference in the game clock between steps (`_time_penalty`)
3. **Death penalty**: A penalty applied when Mario dies (`_death_penalty`)

```mermaid
graph TD
    subgraph "Game_State_Properties"
        X0["_x_position (before step)"]
        X1["_x_position (after step)"]
        T0["_time (before step)"]
        T1["_time (after step)"]
        IS_DYING["_is_dying"]
        IS_DEAD["_is_dead"]
    end
    
    subgraph "Reward_Calculation"
        X0 --> |"Difference"| X_REWARD["_x_reward"]
        X1 --> |"Difference"| X_REWARD
        T0 --> |"Difference"| TIME_PENALTY["_time_penalty"]
        T1 --> |"Difference"| TIME_PENALTY
        IS_DYING --> DEATH_PENALTY["_death_penalty"]
        IS_DEAD --> DEATH_PENALTY
        
        X_REWARD --> |"+"| REWARD["reward"]
        TIME_PENALTY --> |"+"| REWARD
        DEATH_PENALTY --> |"+"| REWARD
    end
```

Sources: [gym_super_mario_bros/smb_env.py:324-397]()

## Random Stages Environment

The `SuperMarioBrosRandomStagesEnv` class uses the same game state information but selects random stages for Mario to play. It passes through the info dictionary from the underlying `SuperMarioBrosEnv` instance.

```mermaid
graph TD
    subgraph "SuperMarioBrosRandomStagesEnv"
        RANDOM_ENV["reset() selects random stage"]
        RANDOM_ENV --> |"Uses"| UNDERLYING["Underlying SuperMarioBrosEnv"]
        STEP["step(action)"] --> |"Delegates to"| UNDERLYING_STEP["env.step(action)"]
        UNDERLYING_STEP --> INFO["Pass through info dictionary"]
    end
```

Sources: [gym_super_mario_bros/smb_random_stages_env.py:121-136]()

## Conclusion

The game state information provided by the gym-super-mario-bros environment gives reinforcement learning agents rich contextual data about the current game state. This information can be used to develop more sophisticated agents that understand Mario's position, status, and progress through the level.

Sources: [gym_super_mario_bros/smb_env.py:405-418](), [README.md:196-212]()

---

# Page: Action Spaces

# Action Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_super_mario_bros/actions.py](gym_super_mario_bros/actions.py)
- [gym_super_mario_bros/smb_random_stages_env.py](gym_super_mario_bros/smb_random_stages_env.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope
This document explains the action spaces available in gym-super-mario-bros and how to use them. Action spaces define the set of possible button combinations (actions) that an agent can take when interacting with Super Mario Bros environments. Understanding these action spaces is essential for developing effective reinforcement learning agents.

For information about the environments themselves, see [Core Environment Architecture](#3).

## NES Controller and Default Action Space

The NES controller has 8 buttons: A, B, SELECT, START, UP, DOWN, LEFT, RIGHT. By default, the environment uses the full NES action space of 2^8 = 256 discrete actions (all possible button combinations).

However, many of these combinations are either not useful or counterproductive for playing Super Mario Bros (like pressing LEFT and RIGHT simultaneously). To address this, gym-super-mario-bros provides predefined action sets that constrain the full action space to more manageable subsets.

Title: NES Controller Button Layout
```mermaid
graph TD
    Controller["NES Controller"]
    Controller --> A["A Button (Jump)"]
    Controller --> B["B Button (Run/Fire)"]
    Controller --> SELECT["SELECT Button"]
    Controller --> START["START Button"]
    Controller --> DPad["Directional Pad"]
    DPad --> UP["UP"]
    DPad --> DOWN["DOWN"]
    DPad --> LEFT["LEFT"]
    DPad --> RIGHT["RIGHT"]
```

Sources: [gym_super_mario_bros/actions.py]()

## Predefined Action Sets

The module `gym_super_mario_bros.actions` defines three predefined action sets with increasing complexity:

### RIGHT_ONLY

This most basic action set allows only movement to the right, jumping, and running. It's ideal for basic tasks where the agent only needs to move right:

| Action Index | Button Combination | Description |
|--------------|-------------------|-------------|
| 0 | NOOP | No buttons pressed |
| 1 | RIGHT | Move right |
| 2 | RIGHT + A | Jump right |
| 3 | RIGHT + B | Run right |
| 4 | RIGHT + A + B | Jump while running right |

Sources: [gym_super_mario_bros/actions.py:5-11]()

### SIMPLE_MOVEMENT

Extends RIGHT_ONLY by adding the ability to move left and jump in place:

| Action Index | Button Combination | Description |
|--------------|-------------------|-------------|
| 0 | NOOP | No buttons pressed |
| 1 | RIGHT | Move right |
| 2 | RIGHT + A | Jump right |
| 3 | RIGHT + B | Run right |
| 4 | RIGHT + A + B | Jump while running right |
| 5 | A | Jump in place |
| 6 | LEFT | Move left |

Sources: [gym_super_mario_bros/actions.py:15-23]()

### COMPLEX_MOVEMENT

The most comprehensive action set, adding the ability to move left while jumping/running, and adding up/down movements:

| Action Index | Button Combination | Description |
|--------------|-------------------|-------------|
| 0 | NOOP | No buttons pressed |
| 1 | RIGHT | Move right |
| 2 | RIGHT + A | Jump right |
| 3 | RIGHT + B | Run right |
| 4 | RIGHT + A + B | Jump while running right |
| 5 | A | Jump in place |
| 6 | LEFT | Move left |
| 7 | LEFT + A | Jump left |
| 8 | LEFT + B | Run left |
| 9 | LEFT + A + B | Jump while running left |
| 10 | DOWN | Duck |
| 11 | UP | Look up |

Sources: [gym_super_mario_bros/actions.py:27-40]()

Title: Action Space Hierarchy
```mermaid
graph TD
    FullSpace["Full NES Action Space (256 actions)"]
    FullSpace --> RightOnly["RIGHT_ONLY (5 actions)"]
    FullSpace --> SimpleMovement["SIMPLE_MOVEMENT (7 actions)"]
    FullSpace --> ComplexMovement["COMPLEX_MOVEMENT (12 actions)"]
    
    RightOnly --> |"subset of"| SimpleMovement
    SimpleMovement --> |"subset of"| ComplexMovement
    
    subgraph "RightOnlyActions"
        RO1["0: NOOP"]
        RO2["1: RIGHT"]
        RO3["2: RIGHT+A"]
        RO4["3: RIGHT+B"]
        RO5["4: RIGHT+A+B"]
    end
    
    RightOnly --- RO1
    RightOnly --- RO2
    RightOnly --- RO3
    RightOnly --- RO4
    RightOnly --- RO5
    
    subgraph "AddedInSimpleMovement"
        SM1["5: A"]
        SM2["6: LEFT"]
    end
    
    SimpleMovement --- SM1
    SimpleMovement --- SM2
    
    subgraph "AddedInComplexMovement"
        CM1["7: LEFT+A"]
        CM2["8: LEFT+B"]
        CM3["9: LEFT+A+B"]
        CM4["10: DOWN"]
        CM5["11: UP"]
    end
    
    ComplexMovement --- CM1
    ComplexMovement --- CM2
    ComplexMovement --- CM3
    ComplexMovement --- CM4
    ComplexMovement --- CM5
```

Sources: [gym_super_mario_bros/actions.py]()

## Using Action Spaces with JoypadSpace

To use one of these predefined action sets, you need to wrap your environment with the `JoypadSpace` wrapper from the nes-py package. This wrapper converts discrete action indices to the corresponding NES controller button combinations.

```python
from nes_py.wrappers import JoypadSpace
import gym_super_mario_bros
from gym_super_mario_bros.actions import SIMPLE_MOVEMENT

# Create the environment
env = gym_super_mario_bros.make('SuperMarioBros-v0')
# Apply the JoypadSpace wrapper with the chosen action set
env = JoypadSpace(env, SIMPLE_MOVEMENT)

# Now env.action_space is a Discrete space with 7 actions
done = True
for step in range(5000):
    if done:
        state = env.reset()
    # Take a random action from the wrapped action space
    state, reward, done, info = env.step(env.action_space.sample())
    env.render()
env.close()
```

After wrapping, the environment's `action_space` becomes a `gym.spaces.Discrete` space with `n` equal to the length of the chosen action set. When you call `env.step(action_index)`, the wrapper converts the index to the corresponding button combination.

Title: Action Spaces System Architecture
```mermaid
graph TD
    Agent["RL Agent"]
    Agent -->|"calls step(action_index)"| JoypadWrapper["JoypadSpace Wrapper"]
    
    JoypadWrapper -->|"wraps"| Env["SuperMarioBrosEnv"]
    
    ActionModule["gym_super_mario_bros.actions"]
    ActionModule -->|"provides"| RIGHT_ONLY["RIGHT_ONLY[]"]
    ActionModule -->|"provides"| SIMPLE_MOVEMENT["SIMPLE_MOVEMENT[]"]
    ActionModule -->|"provides"| COMPLEX_MOVEMENT["COMPLEX_MOVEMENT[]"]
    
    JoypadWrapper -->|"uses"| ActionSet["Selected Action Set\n(e.g., SIMPLE_MOVEMENT)"]
    RIGHT_ONLY -->|"can be selected as"| ActionSet
    SIMPLE_MOVEMENT -->|"can be selected as"| ActionSet
    COMPLEX_MOVEMENT -->|"can be selected as"| ActionSet
    
    JoypadWrapper -->|"converts action_index to\nbutton combination"| Buttons["NES Controller Buttons"]
    Buttons -->|"sent to"| Emulator["nes-py Emulator"]
    Emulator -->|"processes game state"| Env
    Env -->|"returns state, reward, done, info"| Agent
```

Sources: [README.md:42-50](), [gym_super_mario_bros/smb_random_stages_env.py:18-20]()

## Action Space Flow During Execution

When using a wrapped environment, the action flow works as follows:

1. The agent selects an `action_index` (e.g., 2 for "RIGHT + A" in SIMPLE_MOVEMENT)
2. The agent calls `env.step(action_index)`
3. The `JoypadSpace` wrapper converts the index to the corresponding button combination
4. The button combination is sent to the underlying NES emulator
5. The emulator processes the input and advances the game state
6. The new state, reward, done flag, and info dictionary are returned to the agent

Title: Action Space Execution Flow
```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant JoypadSpace as "JoypadSpace Wrapper"
    participant Actions as "gym_super_mario_bros.actions"
    participant Env as "SuperMarioBrosEnv"
    participant Emulator as "nes-py Emulator"

    Agent->>JoypadSpace: env.step(action_index)
    JoypadSpace->>Actions: Look up button combination
    Actions-->>JoypadSpace: Return button combination
    JoypadSpace->>Env: Forward button combination
    Env->>Emulator: Pass input to emulator
    Emulator->>Emulator: Process game frame
    Emulator-->>Env: Return updated game state
    Env->>Env: Calculate reward
    Env-->>JoypadSpace: Return state, reward, done, info
    JoypadSpace-->>Agent: Return state, reward, done, info
```

Sources: [README.md:42-63]()

## Choosing an Action Space

When developing a reinforcement learning agent for Super Mario Bros, the choice of action space impacts both learning efficiency and the agent's capabilities:

- **RIGHT_ONLY**: Best for simple tasks where the agent only needs to move right, like basic level completion. Provides fastest learning due to the smallest action space.

- **SIMPLE_MOVEMENT**: Good for most standard Mario levels where some backtracking might be needed. This is a good default choice that balances simplicity with capability.

- **COMPLEX_MOVEMENT**: Necessary for advanced techniques and complex levels. Provides the most flexibility but may require longer training times due to the larger action space.

Most research papers using this environment opt for either SIMPLE_MOVEMENT or COMPLEX_MOVEMENT, as they provide a good balance between action space size and agent capabilities.

Sources: [README.md:42-46](), [gym_super_mario_bros/actions.py]()

---

# Page: Environment Registration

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

# Page: Environment IDs

# Environment IDs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_super_mario_bros/_registration.py](gym_super_mario_bros/_registration.py)
- [gym_super_mario_bros/smb_random_stages_env.py](gym_super_mario_bros/smb_random_stages_env.py)

</details>



This page documents all the environment IDs available in the gym-super-mario-bros package and explains their naming conventions and configurations. For detailed information about the different ROM modes mentioned in this documentation, see [ROM Modes](#5.2).

## Overview of Environment Types

The gym-super-mario-bros package provides three main types of environments:

1. **Base Game Environments**: Complete game environments for Super Mario Bros and Super Mario Bros 2 (Lost Levels)
2. **Individual Stage Environments**: Environments for specific world-stage combinations
3. **Random Stage Selection Environments**: Environments that randomly select stages

```mermaid
graph TD
    A["Environment IDs"] --> B["Base Game Environments"]
    A --> C["Individual Stage Environments"]
    A --> D["Random Stage Selection Environments"]
    
    B --> E["Super Mario Bros\n(SuperMarioBros-v0/v1/v2/v3)"]
    B --> F["Super Mario Bros 2\n(SuperMarioBros2-v0/v1)"]
    
    C --> G["World-Stage Specific\n(SuperMarioBros-W-S-vX)"]
    
    D --> H["Random Stages\n(SuperMarioBrosRandomStages-v0/v1/v2/v3)"]
```

Sources: [README.md:87-109](), [gym_super_mario_bros/_registration.py:36-53]()

## Environment ID Structure

Environment IDs in gym-super-mario-bros follow specific patterns depending on the type of environment:

```mermaid
classDiagram
    class "Environment ID Structure" {
        Base Game: SuperMarioBros-vX
        Lost Levels: SuperMarioBros2-vX
        Individual Stage: SuperMarioBros-W-S-vX
        Random Stages: SuperMarioBrosRandomStages-vX
    }
    
    class "Components" {
        W: World number (1-8)
        S: Stage number (1-4)
        X: ROM mode version (0-3)
    }
    
    "Environment ID Structure" --> "Components"
```

Sources: [gym_super_mario_bros/_registration.py:78-97](), [README.md:117-131]()

## Base Game Environments

### Super Mario Bros

These environments allow 3 attempts (lives) to make it through all 32 stages of the original Super Mario Bros game.

| Environment ID | ROM Mode | Description |
|----------------|----------|-------------|
| `SuperMarioBros-v0` | vanilla | Standard ROM with original graphics |
| `SuperMarioBros-v1` | downsample | Downsampled ROM with simplified graphics |
| `SuperMarioBros-v2` | pixel | Pixel ROM with block-style graphics |
| `SuperMarioBros-v3` | rectangle | Rectangle ROM with shape-based graphics |

Sources: [gym_super_mario_bros/_registration.py:36-40](), [README.md:95-100]()

### Super Mario Bros 2 (Lost Levels)

These environments allow 3 attempts (lives) to play through Super Mario Bros 2, also known as "Lost Levels" in Western regions.

| Environment ID | ROM Mode | Description |
|----------------|----------|-------------|
| `SuperMarioBros2-v0` | vanilla | Standard ROM with original graphics |
| `SuperMarioBros2-v1` | downsample | Downsampled ROM with simplified graphics |

Sources: [gym_super_mario_bros/_registration.py:50-52](), [README.md:101-102]()

## Individual Stage Environments

These environments allow a single attempt (life) to complete a specific stage. They follow the format:

```
SuperMarioBros-<world>-<stage>-v<version>
```

Where:
- `<world>` is a number in {1, 2, 3, 4, 5, 6, 7, 8} indicating the world
- `<stage>` is a number in {1, 2, 3, 4} indicating the stage within a world
- `<version>` is a number in {0, 1, 2, 3} specifying the ROM mode

Examples:
- `SuperMarioBros-1-1-v0`: World 1-1 with standard ROM
- `SuperMarioBros-8-4-v2`: World 8-4 with pixel ROM
- `SuperMarioBros-4-2-v1`: World 4-2 with downsampled ROM

In total, there are 128 individual stage environments (8 worlds × 4 stages × 4 ROM modes).

Sources: [gym_super_mario_bros/_registration.py:55-97](), [README.md:112-131]()

## Random Stage Selection Environments

These environments randomly select a stage upon each reset, allowing a single attempt to clear it. They are only available for the standard Super Mario Bros game (not Lost Levels).

| Environment ID | ROM Mode | Description |
|----------------|----------|-------------|
| `SuperMarioBrosRandomStages-v0` | vanilla | Standard ROM with original graphics |
| `SuperMarioBrosRandomStages-v1` | downsample | Downsampled ROM with simplified graphics |
| `SuperMarioBrosRandomStages-v2` | pixel | Pixel ROM with block-style graphics |
| `SuperMarioBrosRandomStages-v3` | rectangle | Rectangle ROM with shape-based graphics |

Sources: [gym_super_mario_bros/_registration.py:43-47](), [README.md:134-145]()

### Customizing Random Stage Selection

You can specify a subset of stages to randomly sample from using the `stages` parameter when creating the environment:

```python
gym.make('SuperMarioBrosRandomStages-v0', stages=['1-4', '2-4', '3-4', '4-4'])
```

The example above will randomly select from castle stages (X-4) upon each reset.

Sources: [gym_super_mario_bros/smb_random_stages_env.py:22-55](), [gym_super_mario_bros/smb_random_stages_env.py:82-119](), [README.md:146-160]()

## Technical Implementation

The environment registration system uses two main functions to register environments with OpenAI Gym:

```mermaid
flowchart TD
    A["_register_mario_env()"] -->|"Registers base game and\nrandom stage environments"| C["gym.envs.registration.register"]
    B["_register_mario_stage_env()"] -->|"Registers individual\nstage environments"| C
    
    C --> D["OpenAI Gym Registry"]
    
    E["SuperMarioBrosEnv"] <--"Entry point for most environments"--> C
    F["SuperMarioBrosRandomStagesEnv"] <--"Entry point for random stage environments"--> C
    
    G["make() function\n(alias for gym.make)"] --> D
```

The environment creation process involves:

1. Importing the gym-super-mario-bros package
2. Using `gym.make()` or `gym_super_mario_bros.make()` with the desired environment ID
3. Optionally wrapping the environment with action space wrappers from `nes_py.wrappers.JoypadSpace`

Sources: [gym_super_mario_bros/_registration.py:5-97](), [README.md:49-54]()

## ROM Mode Visual Differences

Each ROM mode provides a different visual representation of the game:

| ROM Mode | Description |
|----------|-------------|
| vanilla (v0) | Original graphics with full detail |
| downsample (v1) | Simplified graphics with reduced detail |
| pixel (v2) | Block-style graphics with distinct color shapes |
| rectangle (v3) | Geometric shape-based representation |

For detailed visual examples of each ROM mode, see [ROM Modes](#5.2).

Sources: [README.md:95-109](), [gym_super_mario_bros/_registration.py:80-86]()

---

# Page: ROM Modes

# ROM Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gym_super_mario_bros/_registration.py](gym_super_mario_bros/_registration.py)
- [gym_super_mario_bros/smb_random_stages_env.py](gym_super_mario_bros/smb_random_stages_env.py)

</details>



## Purpose and Overview

This document describes the different ROM modes available in the `gym-super-mario-bros` package. ROM modes determine the visual representation of the game environment, which can affect both how the game appears to humans and the observation space structure that reinforcement learning agents receive. For information about environment IDs and how they relate to ROM modes, see [Environment IDs](#5.1).

## Available ROM Modes

The package provides four distinct ROM modes for Super Mario Bros environments:

| ROM Mode | Version | Description | Used In |
|----------|---------|-------------|---------|
| `vanilla` | v0 | Standard unmodified ROM with original graphics | All games |
| `downsample` | v1 | Downsampled graphics for reduced complexity | All games |
| `pixel` | v2 | Simplified pixel-based representation | SMB only |
| `rectangle` | v3 | Rectangle-based abstract representation | SMB only |

Note that while all four modes are available for the original Super Mario Bros game, only `vanilla` and `downsample` modes are implemented for Super Mario Bros 2 (Lost Levels).

Sources: [README.md:95-105](), [_registration.py:37-40](), [_registration.py:51-52]()

## Visual Representation of ROM Modes

Below are visual comparisons of how the different ROM modes represent the same game environment:

| ROM Mode | Visual Representation |
|----------|------------------------|
| `vanilla` (v0) | Original NES graphics with full detail |
| `downsample` (v1) | Lower resolution version with simplified details |
| `pixel` (v2) | Highly pixelated representation with color-coded objects |
| `rectangle` (v3) | Abstract representation where game objects are rendered as rectangles |

The README includes screenshot references for each mode, which show these visual differences.

Sources: [README.md:95-105]()

## ROM Mode Selection Flow

```mermaid
flowchart TD
    A["User"] -->|"Creates environment"| B["gym.make()"]
    B -->|"Passes environment ID"| C["Environment Selection"]
    
    C -->|"SuperMarioBros-v0"| D["rom_mode='vanilla'"]
    C -->|"SuperMarioBros-v1"| E["rom_mode='downsample'"]
    C -->|"SuperMarioBros-v2"| F["rom_mode='pixel'"]
    C -->|"SuperMarioBros-v3"| G["rom_mode='rectangle'"]
    
    D --> H["SuperMarioBrosEnv"]
    E --> H
    F --> H
    G --> H
    
    H -->|"Renders observation space"| I["Agent receives observations"]
```

Sources: [_registration.py:37-40](), [_registration.py:80-86]()

## Environment ID Structure

For individual stages, the environment ID follows this pattern:

```
SuperMarioBros-<world>-<stage>-v<version>
```

Where `<version>` corresponds to the ROM mode:
- v0: vanilla (standard ROM)
- v1: downsample
- v2: pixel
- v3: rectangle

Sources: [README.md:116-131](), [_registration.py:79-86]()

## ROM Mode Registration System

```mermaid
classDiagram
    class "_register_mario_env" {
        <<function>>
        +register(id, is_random, rom_mode)
    }
    
    class "SuperMarioBrosEnv" {
        <<class>>
        +rom_mode: str
    }
    
    class "SuperMarioBrosRandomStagesEnv" {
        <<class>>
        +rom_mode: str
    }
    
    class "Environment_Registry" {
        <<gym.envs.registry>>
        +register(id, entry_point, kwargs)
    }
    
    class "_ROM_MODES" {
        <<list>>
        +vanilla
        +downsample
        +pixel
        +rectangle
    }
    
    "_register_mario_env" --> "Environment_Registry" : registers with
    "_register_mario_env" --> "SuperMarioBrosEnv" : creates with rom_mode
    "_register_mario_env" --> "SuperMarioBrosRandomStagesEnv" : creates with rom_mode
    "_ROM_MODES" --> "_register_mario_env" : provides modes for
```

Sources: [_registration.py:5-33](), [_registration.py:80-86]()

## Implementation Details

ROM modes are implemented as a parameter (`rom_mode`) that is passed to the environment constructors. This parameter determines how the game is rendered visually when the environment is created.

For standard environments:
```python
_register_mario_env('SuperMarioBros-v0', rom_mode='vanilla')
_register_mario_env('SuperMarioBros-v1', rom_mode='downsample')
```

For random stage environments:
```python
_register_mario_env('SuperMarioBrosRandomStages-v0', is_random=True, rom_mode='vanilla')
```

For individual stage environments, the ROM mode is determined by the version number:
```python
for version, rom_mode in enumerate(_ROM_MODES):
    # ... environment registration code
```

Sources: [_registration.py:37-40](), [_registration.py:44-47](), [_registration.py:90-97]()

## Using ROM Modes in Your Code

When creating an environment, you can specify the ROM mode by selecting the appropriate environment ID:

```python
# Standard vanilla ROM
env = gym.make('SuperMarioBros-v0')

# Downsampled ROM
env = gym.make('SuperMarioBros-v1')

# Pixel ROM
env = gym.make('SuperMarioBros-v2')

# Rectangle ROM
env = gym.make('SuperMarioBros-v3')

# For specific stages with specific ROM modes
env = gym.make('SuperMarioBros-1-1-v2')  # World 1-1 with pixel ROM mode
```

For the `SuperMarioBrosRandomStagesEnv` class, you can also specify the ROM mode directly when initializing:

```python
env = SuperMarioBrosRandomStagesEnv(rom_mode='vanilla')
```

Sources: [smb_random_stages_env.py:22-33](), [README.md:52-53]()

## Technical Considerations

Different ROM modes can be useful for different research purposes:

1. **`vanilla`**: Provides the most realistic game experience, closest to what a human player would see.
2. **`downsample`**: Reduces visual complexity while maintaining recognizable game elements.
3. **`pixel`**: Further simplifies the visual representation to highlight game objects.
4. **`rectangle`**: Provides abstract representations of game objects, potentially making it easier for agents to identify key game elements.

Choosing the appropriate ROM mode depends on your specific research needs and the type of agent you're developing.

Sources: [README.md:95-105]()

---

# Page: ROM Management

# ROM Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_super_mario_bros/_roms/__init__.py](gym_super_mario_bros/_roms/__init__.py)
- [gym_super_mario_bros/_roms/decode_target.py](gym_super_mario_bros/_roms/decode_target.py)
- [gym_super_mario_bros/_roms/rom_path.py](gym_super_mario_bros/_roms/rom_path.py)
- [gym_super_mario_bros/_roms/super-mario-bros-2-downsample.nes](gym_super_mario_bros/_roms/super-mario-bros-2-downsample.nes)
- [gym_super_mario_bros/_roms/super-mario-bros-2.nes](gym_super_mario_bros/_roms/super-mario-bros-2.nes)
- [gym_super_mario_bros/_roms/super-mario-bros-downsample.nes](gym_super_mario_bros/_roms/super-mario-bros-downsample.nes)
- [gym_super_mario_bros/_roms/super-mario-bros-pixel.nes](gym_super_mario_bros/_roms/super-mario-bros-pixel.nes)
- [gym_super_mario_bros/_roms/super-mario-bros-rectangle.nes](gym_super_mario_bros/_roms/super-mario-bros-rectangle.nes)
- [gym_super_mario_bros/_roms/super-mario-bros.nes](gym_super_mario_bros/_roms/super-mario-bros.nes)

</details>



This document describes how the gym-super-mario-bros package manages Nintendo Entertainment System (NES) ROM files. This includes selecting the appropriate ROM file based on game type and visual mode, as well as translating world-stage specifications to internal game representations. For information about visual differences between ROM modes, see [ROM Modes](#5.2).

## ROM Files and Modes

The package includes several ROM files with different visual characteristics:

| ROM File | Description |
|----------|-------------|
| super-mario-bros.nes | Original Super Mario Bros game |
| super-mario-bros-pixel.nes | Modified version with pixelated graphics |
| super-mario-bros-rectangle.nes | Modified version with rectangular elements |
| super-mario-bros-downsample.nes | Downsampled version of the original |
| super-mario-bros-2.nes | Super Mario Bros 2: The Lost Levels |
| super-mario-bros-2-downsample.nes | Downsampled version of Lost Levels |

The available ROM modes differ between the original game and The Lost Levels:

| Mode | Description | Original SMB | Lost Levels |
|------|-------------|--------------|-------------|
| vanilla | Original graphics | ✓ | ✓ |
| pixel | Pixelated graphics | ✓ | ✗ |
| rectangle | Rectangular graphics | ✓ | ✗ |
| downsample | Reduced resolution | ✓ | ✓ |

Sources: [gym_super_mario_bros/_roms/rom_path.py]()

## ROM Path Resolution

### ROM Path Dictionary Structure

The system uses a dictionary mapping in `rom_path.py` to associate game type and visual mode with specific ROM files:

```python
_ROM_PATHS = {
    # the dictionary of lost level ROM paths
    True: {
        'vanilla': 'super-mario-bros-2.nes',
        'downsample': 'super-mario-bros-2-downsample.nes',
    },
    # the dictionary of Super Mario Bros. 1 ROM paths
    False: {
        'vanilla': 'super-mario-bros.nes',
        'pixel': 'super-mario-bros-pixel.nes',
        'rectangle': 'super-mario-bros-rectangle.nes',
        'downsample': 'super-mario-bros-downsample.nes',
    }
}
```

### ROM Path Selection Process

The `rom_path` function determines the absolute path to the appropriate ROM file:

```mermaid
flowchart TD
    A["rom_path(lost_levels, rom_mode)"] --> B{"lost_levels type check"}
    B -->|"not bool"| C["TypeError: 'lost_levels must be of type: bool'"]
    B -->|"is bool"| D{"ROM lookup"}
    
    D -->|"Try _ROM_PATHS[lost_levels][rom_mode]"| E{"Lookup result"}
    E -->|"KeyError"| F["ValueError: 'rom_mode not supported!'"]
    E -->|"Success"| G["Get ROM filename"]
    
    G --> H["Build absolute path with os.path.join"]
    H --> I["Return ROM path"]
```

Sources: [gym_super_mario_bros/_roms/rom_path.py:22-49]()

## Level Targeting System

The `decode_target` function translates world-stage specifications (e.g., World 1-1) to the internal area representation used by the game.

### Target Decoding Process

```mermaid
flowchart TD
    A["decode_target(target, lost_levels)"] --> B{"Parameter validation"}
    B -->|"target is None"| C["Return None, None, None"]
    B -->|"target not tuple"| D["TypeError"]
    B -->|"target is tuple"| E["Extract target_world, target_stage"]
    
    E --> F{"Validate world and stage"}
    F -->|"Invalid type/value"| G["Raise TypeError/ValueError"]
    F -->|"Valid parameters"| H["target_area = target_stage"]
    
    H --> I{"Game-specific adjustments"}
    I -->|"Original SMB"| J{"World in {1,2,4,7} and stage ≥ 2?"}
    I -->|"Lost Levels"| K{"World in {1,3} and stage ≥ 2?"}
    
    J -->|"Yes"| L["target_area += 1"]
    J -->|"No"| M["No adjustment"]
    
    K -->|"Yes"| N["target_area += 1"]
    K -->|"No"| O["No adjustment"]
    K -->|"World ≥ 5"| P["ValueError - not supported"]
    
    L --> Q["Return world, stage, area"]
    M --> Q
    N --> Q
    O --> Q
```

### Area Mapping Rules

The mapping from world-stage to area follows specific rules:

**For the original Super Mario Bros:**
- If the world is 1, 2, 4, or 7 and the stage is ≥ 2, then area = stage + 1
- Otherwise, area = stage

**For The Lost Levels:**
- If the world is 1 or 3 and the stage is ≥ 2, then area = stage + 1
- Otherwise, area = stage
- Note: Worlds 5 and above are currently not supported

Sources: [gym_super_mario_bros/_roms/decode_target.py:4-67]()

## ROM Integration with Environment

The ROM management system integrates with the environment creation process as follows:

```mermaid
flowchart TD
    A["Environment Creation"] --> B["SuperMarioBrosEnv.__init__"]
    B -->|"lost_levels, rom_mode"| C["rom_path()"]
    C -->|"ROM Path"| D["NES-py Emulator"]
    
    B -->|"target (world, stage)"| E["decode_target()"]
    E -->|"world, stage, area"| F["Environment State"]
    
    D --> G["Load ROM"]
    G --> H["Environment Ready"]
```

When a Super Mario Bros environment is created:
1. The `rom_path` function determines which ROM file to load based on the `lost_levels` and `rom_mode` parameters
2. The `decode_target` function determines which level to start at if a specific target is provided
3. The ROM file is loaded into the NES emulator from the nes-py package
4. The environment is initialized at the appropriate level

Sources: [gym_super_mario_bros/_roms/__init__.py](), [gym_super_mario_bros/_roms/rom_path.py](), [gym_super_mario_bros/_roms/decode_target.py]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__main__.py](__main__.py)
- [gym_super_mario_bros/_app/__init__.py](gym_super_mario_bros/_app/__init__.py)
- [gym_super_mario_bros/_app/cli.py](gym_super_mario_bros/_app/cli.py)

</details>



This document provides a comprehensive overview of the command-line interface (CLI) tools available in the gym-super-mario-bros package. The CLI allows users to interact with the Super Mario Bros environments directly from the terminal, without writing Python code. It provides options for both human play and random agent testing.

For information about the environments themselves, see [Core Environment Architecture](#3), and for details about available action spaces, see [Action Spaces](#4).

## CLI Architecture

The command-line interface is structured to allow easy access to the gym environments, with support for different modes of interaction and configuration options.

```mermaid
flowchart TB
    subgraph "CLI Entry Point"
        A["__main__.py"]
    end
    
    subgraph "Command Processing"
        B["gym_super_mario_bros._app.cli.main()"]
        C["_get_args()"]
        D["gym.make()"]
        E["JoypadSpace"]
    end
    
    subgraph "Execution Modes"
        F["play_human()"]
        G["play_random()"]
    end
    
    subgraph "Action Spaces"
        H["RIGHT_ONLY"]
        I["SIMPLE_MOVEMENT"]
        J["COMPLEX_MOVEMENT"]
    end
    
    A -->|"calls"| B
    B -->|"parses args with"| C
    B -->|"creates environment"| D
    B -->|"wraps if needed"| E
    
    E -->|"uses"| H
    E -->|"uses"| I
    E -->|"uses"| J
    
    B -->|"mode=human"| F
    B -->|"mode=random"| G
```

Sources: [__main__.py:1-6](), [gym_super_mario_bros/_app/cli.py:53-73]()

## Command Line Options

The CLI provides several command line arguments to customize the environment and interaction mode:

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--env` | `-e` | `SuperMarioBros-v0` | The name of the environment to play |
| `--mode` | `-m` | `human` | Execution mode (`human` or `random`) |
| `--actionspace` | `-a` | `nes` | Action space wrapper (`nes`, `right`, `simple`, `complex`) |
| `--steps` | `-s` | `500` | Number of random steps to take (for random mode) |
| `--stages` | `-S` | None | Random stages to sample from (for RandomStages environments) |

Sources: [gym_super_mario_bros/_app/cli.py:19-50]()

## Action Space Options

The CLI allows wrapping the environment with different action spaces to modify the available actions:

```mermaid
flowchart LR
    A["CLI Input"] -->|"--actionspace nes"| B["Native NES Controls\n(All 256 Button Combinations)"]
    A -->|"--actionspace right"| C["RIGHT_ONLY\n(Only Right Movement)"]
    A -->|"--actionspace simple"| D["SIMPLE_MOVEMENT\n(Basic Movement)"]
    A -->|"--actionspace complex"| E["COMPLEX_MOVEMENT\n(Advanced Movement)"]
    
    subgraph "JoypadSpace Wrapper"
        B
        C
        D
        E
    end
```

Action spaces are defined in the `_ACTION_SPACES` dictionary and are mapped as follows:
- `right`: Uses the `RIGHT_ONLY` action space
- `simple`: Uses the `SIMPLE_MOVEMENT` action space
- `complex`: Uses the `COMPLEX_MOVEMENT` action space

Sources: [gym_super_mario_bros/_app/cli.py:12-16](), [gym_super_mario_bros/_app/cli.py:63-68]()

## Execution Flow

The main function processes the command line arguments and sets up the environment accordingly:

```mermaid
sequenceDiagram
    participant User as "User/Terminal"
    participant Main as "__main__.py"
    participant CLI as "cli.main()"
    participant ArgParser as "_get_args()"
    participant Gym as "gym.make()"
    participant Wrapper as "JoypadSpace"
    participant Play as "play_human/play_random"
    
    User->>Main: Run command
    Main->>CLI: Call main()
    CLI->>ArgParser: Get command line arguments
    ArgParser-->>CLI: Return parsed arguments
    CLI->>CLI: Validate arguments
    
    alt Invalid arguments
        CLI->>User: Display error and exit
    else Valid arguments
        CLI->>Gym: Create environment
        Gym-->>CLI: Return environment
        
        alt actionspace != 'nes'
            CLI->>Wrapper: Wrap environment with action space
            Wrapper-->>CLI: Return wrapped environment
        end
        
        alt mode == 'human'
            CLI->>Play: Call play_human(env)
        else mode == 'random'
            CLI->>Play: Call play_random(env, steps)
        end
        
        Play->>User: Display game and handle input/output
    end
```

Sources: [gym_super_mario_bros/_app/cli.py:53-73]()

## Usage Examples

### Playing as a Human

To play Super Mario Bros with human controls using the default environment:

```
python -m gym_super_mario_bros
```

To play with a simplified action space:

```
python -m gym_super_mario_bros --actionspace simple
```

To play a specific environment:

```
python -m gym_super_mario_bros --env SuperMarioBros-2-1-v0
```

### Running with Random Actions

To watch the environment with random actions:

```
python -m gym_super_mario_bros --mode random
```

To run 1000 random steps instead of the default 500:

```
python -m gym_super_mario_bros --mode random --steps 1000
```

### Random Stages Environment

To play with a random stages environment:

```
python -m gym_super_mario_bros --env SuperMarioBrosRandomStages-v0
```

To specify which stages to randomly sample from:

```
python -m gym_super_mario_bros --env SuperMarioBrosRandomStages-v0 --stages 1-1 2-1 3-1
```

Sources: [gym_super_mario_bros/_app/cli.py:53-73]()

## CLI Integration with Package Components

The CLI integrates with various components of the gym-super-mario-bros package:

```mermaid
flowchart TD
    subgraph "CLI System"
        A["Command Line Interface"]
        B["ArgumentParser"]
        C["Environment Creation"]
        D["Action Space Wrapping"]
        E["Play Modes"]
    end
    
    subgraph "Environment System"
        F["SuperMarioBrosEnv"]
        G["SuperMarioBrosRandomStagesEnv"]
        H["NES-Py Emulator"]
    end
    
    subgraph "Action Spaces"
        I["RIGHT_ONLY"]
        J["SIMPLE_MOVEMENT"]
        K["COMPLEX_MOVEMENT"]
    end
    
    subgraph "Player Interface"
        L["play_human()"]
        M["play_random()"]
    end
    
    A -->|"processes args with"| B
    A -->|"initializes"| C
    A -->|"configures"| D
    A -->|"selects"| E
    
    C -->|"creates"| F
    C -->|"creates"| G
    
    F -->|"uses"| H
    G -->|"uses"| F
    
    D -->|"applies"| I
    D -->|"applies"| J
    D -->|"applies"| K
    
    E -->|"human mode"| L
    E -->|"random mode"| M
    
    L -->|"interacts with"| F
    L -->|"interacts with"| G
    M -->|"interacts with"| F
    M -->|"interacts with"| G
```

Sources: [gym_super_mario_bros/_app/cli.py:1-77]()

## Key CLI Implementation Details

The CLI implementation is contained primarily in the `gym_super_mario_bros/_app/cli.py` file, which defines the argument parser and main execution function. The CLI is accessible when the package is run as a module via `python -m gym_super_mario_bros`.

The main entry point is defined in `__main__.py`, which simply imports and calls the `main()` function from the CLI module.

Important implementation details:
- The CLI validates that the `--stages` argument is only provided for RandomStages environments
- When an action space wrapper is specified, the environment is wrapped with `JoypadSpace` using the appropriate action set
- The CLI leverages the `play_human` and `play_random` functions from the nes-py package to handle the actual gameplay

Sources: [__main__.py:1-6](), [gym_super_mario_bros/_app/cli.py:53-73]()

## Troubleshooting

Common issues when using the CLI:

1. **Invalid Environment Name**: If the specified environment doesn't exist, an error will be raised. Check the available environments in [Environment IDs](#5.1).

2. **Stages Argument with Non-Random Environment**: If you provide the `--stages` argument with a non-RandomStages environment, the CLI will display an error and exit.

3. **Missing ROM Files**: If the required ROM files are not found, an error will be raised. See [ROM Management](#6) for details on managing ROM files.

Sources: [gym_super_mario_bros/_app/cli.py:57-59]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_super_mario_bros/tests/test_registration.py](gym_super_mario_bros/tests/test_registration.py)
- [gym_super_mario_bros/tests/test_smv_env.py](gym_super_mario_bros/tests/test_smv_env.py)

</details>



This page documents the testing methodology and available tests in the gym-super-mario-bros package. The package employs a systematic approach to ensure all registered environments work correctly and behave as expected.

## Overview

The gym-super-mario-bros package uses Python's built-in `unittest` framework to test its functionality. The tests focus on two main areas:

1. **Environment Registration Tests** - Verify that all registered environments can be created and function correctly
2. **Environment Input Validation Tests** - Ensure the environment classes properly validate constructor arguments

```mermaid
flowchart TD
    A["Testing System"] --> B["Environment Registration Tests"]
    A --> C["Environment Input Validation Tests"]
    
    B --> D["Base Environment Tests"]
    B --> E["Specific Level Tests"]
    B --> F["Random Stage Tests"]
    
    C --> G["ROM Mode Validation"]
    C --> H["World/Stage Bounds Validation"]
    C --> I["Type Validation"]
    
    D --> J["SuperMarioBros-v*"]
    D --> K["SuperMarioBros2-v*"]
    
    E --> L["SuperMarioBros-W-S-v*"]
    
    F --> M["SuperMarioBrosRandomStages-v*"]
    F --> N["Subset Selection Tests"]
```

Sources: [gym_super_mario_bros/tests/test_registration.py:1-414](), [gym_super_mario_bros/tests/test_smv_env.py:1-91]()

## Test Structure

The tests are organized into test cases that inherit from Python's `unittest.TestCase` class. The project uses a hierarchical approach to test organization:

```mermaid
classDiagram
    class TestCase {
        <<unittest>>
        +setUp()
        +tearDown()
        +assertEqual()
        +assertRaises()
        +...()
    }
    
    class ShouldMakeEnv {
        +coins: int
        +flag_get: bool
        +life: int
        +world: int
        +score: int
        +stage: int
        +time: int
        +x_pos: int
        +env_id: str|list
        +seed: int
        +stages: list
        +_test_env(env_id, stages)
        +test()
    }
    
    class ShouldMakeSuperMarioBros {
        +env_id: list
    }
    
    class ShouldMakeSuperMarioBrosRandomStages {
        +seed: int
        +time: int
        +world: int
        +stage: int
        +env_id: list
    }
    
    class ShouldStepGameEnv {
        +test()
    }
    
    class ShouldStepStageEnv {
        +test()
    }
    
    TestCase <|-- ShouldMakeEnv
    TestCase <|-- ShouldStepGameEnv
    TestCase <|-- ShouldStepStageEnv
    ShouldMakeEnv <|-- ShouldMakeSuperMarioBros
    ShouldMakeEnv <|-- ShouldMakeSuperMarioBrosRandomStages
    ShouldMakeEnv <|-- ShouldMakeSuperMarioBros_W_S
    
    class ShouldMakeSuperMarioBros_W_S {
        +world: int
        +stage: int
        +env_id: list
    }
    
    class ValidationTests {
        +test()
    }
    
    TestCase <|-- ValidationTests
```

Sources: [gym_super_mario_bros/tests/test_registration.py:6-54](), [gym_super_mario_bros/tests/test_smv_env.py:6-48]()

## Environment Registration Tests

The environment registration tests verify that all registered environments can be created and function correctly. These tests are based on a common base class `ShouldMakeEnv` that defines expected initial state values and a method to test environment creation and basic functionality.

### Base Test Class

The `ShouldMakeEnv` class serves as a template for testing environment creation and basic functionality:

```python
class ShouldMakeEnv:
    # Expected initial state values
    coins = 0
    flag_get = False
    life = 2
    world = 1
    score = 0
    stage = 1
    time = 400
    x_pos = 40
    env_id = None
    seed = None
    stages = None

    def _test_env(self, env_id, stages):
        # Create environment, reset it, take a step, and verify the state
        ...
```

Sources: [gym_super_mario_bros/tests/test_registration.py:6-54]()

### Test Coverage

The registration tests cover all available environment variants:

| Test Class | Environment IDs | Description |
|------------|----------------|-------------|
| `ShouldMakeSuperMarioBros` | `SuperMarioBros-v0` through `v3` | Tests all versions of the standard game environment |
| `ShouldMakeSuperMarioBrosRandomStages` | `SuperMarioBrosRandomStages-v0` through `v3` | Tests the random stages environment |
| `ShouldMakeSuperMarioBrosLostLevels` | `SuperMarioBros2-v0` and `v1` | Tests the Lost Levels environments |
| `ShouldMakeSuperMarioBros_W_S` | `SuperMarioBros-W-S-v0` through `v3` | Tests stage-specific environments (W=world, S=stage) |
| `ShouldMakeSuperMarioBrosRandomStagesSubset` | `SuperMarioBrosRandomStages-v0` through `v3` | Tests random stages with subset selection |

Each test verifies:
1. Environment creation via the `make` function
2. Environment initialization via `reset`
3. State correctness after taking the first action
4. Proper cleanup via `close`

Sources: [gym_super_mario_bros/tests/test_registration.py:56-414]()

### Common Test Pattern

The test classes follow a common pattern:

```mermaid
sequenceDiagram
    participant TC as "Test Case"
    participant MF as "make()"
    participant Env as "Environment"
    
    TC->>MF: make(env_id, stages)
    MF-->>TC: env
    TC->>Env: reset(seed)
    Env-->>TC: initial observation
    TC->>Env: step(0)
    Env-->>TC: (observation, reward, done, info)
    TC->>TC: assert state values
    TC->>Env: close()
```

Sources: [gym_super_mario_bros/tests/test_registration.py:31-46]()

## Environment Input Validation Tests

The input validation tests ensure that the environment classes properly validate their constructor arguments and raise appropriate exceptions for invalid inputs.

### ROM Mode Validation

Tests that verify the environment raises a `ValueError` when an invalid ROM mode is provided:

```python
class ShouldRaiseErrorOnInvalidRomMode(TestCase):
    def test(self):
        self.assertRaises(ValueError, SuperMarioBrosEnv, rom_mode=-1)
        self.assertRaises(ValueError, SuperMarioBrosEnv, rom_mode=5)
        # Also test with lost_levels=True
        ...
```

Sources: [gym_super_mario_bros/tests/test_smv_env.py:6-12]()

### World and Stage Validation

Tests that verify the environment validates world and stage parameters:

1. **Type Validation** - Ensures parameters are of the correct type
2. **Bounds Validation** - Ensures parameters are within valid ranges

```python
class ShouldRaiseErrorOnInvalidTypeWorld(TestCase):
    def test(self):
        self.assertRaises(TypeError, SuperMarioBrosEnv, target=('foo', 1))

class ShouldRaiseErrorOnBelowBoundsWorld(TestCase):
    def test(self):
        self.assertRaises(ValueError, SuperMarioBrosEnv, target=(0, 1))
        ...
```

Sources: [gym_super_mario_bros/tests/test_smv_env.py:19-50]()

## Environment Functionality Tests

These tests verify that the environments behave as expected when stepping through them:

```python
class ShouldStepGameEnv(TestCase):
    def test(self):
        env = SuperMarioBrosEnv()
        self.assertFalse(env.unwrapped.is_single_stage_env)
        env.reset()
        s, r, d, i = env.step(0)
        # Assert state values
        ...
```

Sources: [gym_super_mario_bros/tests/test_smv_env.py:53-90]()

## Test Execution

Tests can be run using Python's unittest framework. From the project root directory:

```bash
# Run all tests
python -m unittest discover

# Run specific test file
python -m unittest gym_super_mario_bros.tests.test_registration
python -m unittest gym_super_mario_bros.tests.test_smv_env
```

## Test Coverage Analysis

The testing system provides comprehensive coverage for:

```mermaid
graph TD
    subgraph "Test Coverage Areas"
        A["Environment Creation"]
        B["Parameter Validation"]
        C["Initial State Verification"]
        D["Basic Functionality"]
    end
    
    subgraph "Environment Types"
        E["Standard Game Environments"]
        F["Stage-specific Environments"]
        G["Random Stage Environments"]
        H["Lost Levels Environments"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    
    B --> I["ROM Mode"]
    B --> J["World/Stage"]
    B --> K["Parameter Types"]
    
    C --> L["Initial State Values"]
    
    D --> M["Reset Behavior"]
    D --> N["Step Function"]
    D --> O["Info Dictionary"]
```

Sources: [gym_super_mario_bros/tests/test_registration.py:1-414](), [gym_super_mario_bros/tests/test_smv_env.py:1-91]()

## Conclusion

The testing system for gym-super-mario-bros ensures that:

1. All registered environments can be created successfully
2. Environment parameters are properly validated
3. Game state information is correctly initialized and updated
4. Basic environment functionality (reset, step, close) works as expected

These tests help maintain the reliability and stability of the environments, ensuring they provide a consistent interface for reinforcement learning agents.

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.gitignore](.gitignore)

</details>



This document provides guidelines for contributing to the gym-super-mario-bros project. Whether you're reporting bugs, suggesting features, or submitting code changes, this guide will help you navigate the contribution process effectively.

## Overview of Contribution Process

The gym-super-mario-bros project welcomes contributions from the community. Before contributing, it's important to understand the overall process and the repository structure.

```mermaid
flowchart TD
    A["Identify Contribution Type"] --> B["Bug Report"]
    A --> C["Feature Request"]
    A --> D["Code Contribution"]
    
    B --> E["Create Issue using Bug Template"]
    C --> F["Create Issue using Feature Template"]
    D --> G["Fork Repository"]
    
    E --> H["Issue Discussion"]
    F --> H
    G --> I["Create Branch"]
    
    H --> J["Fix Approved"]
    I --> K["Implement Changes"]
    
    J --> L["Implement Fix"]
    K --> M["Run Tests"]
    L --> M
    
    M --> N["Create Pull Request"]
    N --> O["Code Review"]
    O --> P["Merge"]
```

The diagram above illustrates the typical contribution workflow, from identifying the type of contribution to the final merge of approved changes.

Sources: `.github/ISSUE_TEMPLATE/bug_report.md`, `.github/ISSUE_TEMPLATE/feature_request.md`

## Setting Up Development Environment

To contribute code to the project, you'll need to set up a local development environment.

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Setup Virtual Environment"]
    C --> D["Install Dependencies"]
    D --> E["Install Package in Development Mode"]
    E --> F["Ready to Contribute"]
```

### Installation Steps

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/gym-super-mario-bros.git
   cd gym-super-mario-bros
   ```
3. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
4. Install dependencies and the package in development mode:
   ```bash
   pip install -e .
   pip install -e ".[test]"  # Installs test dependencies
   ```

## Reporting Issues

The project uses GitHub Issues for tracking bugs and feature requests. When reporting issues, please use the appropriate issue template.

### Bug Reports

When reporting a bug, follow these guidelines to help maintainers reproduce and fix the issue:

1. Use the Bug Report template
2. Provide a clear description of the bug
3. Include a reproduction script with environment details
4. Describe the expected behavior
5. Add screenshots if applicable

Here's the recommended structure for a bug report script:

```python
import sys
import pkg_resources
import platform
print(platform.platform())
print(sys.version_info)
print(pkg_resources.get_distribution("nes-py").version)
print(pkg_resources.get_distribution("gym-super-mario-bros").version)
# Your reproduction code here
```

### Feature Requests

For suggesting new features:

1. Use the Feature Request template
2. Clearly describe the problem your feature would solve
3. Explain your proposed solution
4. List any alternative solutions you've considered
5. Add any context that might help (code snippets, diagrams)

Sources: `.github/ISSUE_TEMPLATE/bug_report.md`, `.github/ISSUE_TEMPLATE/feature_request.md`

## Pull Request Process

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Create Branch"]
    B --> C["Implement Changes"]
    C --> D["Run Tests"]
    D -->|"Tests Pass"| E["Submit Pull Request"]
    D -->|"Tests Fail"| C
    E --> F["Code Review"]
    F -->|"Changes Requested"| C
    F -->|"Approved"| G["Merge"]
```

### Pull Request Guidelines

1. **Create a Branch**: Create a branch with a descriptive name related to the issue or feature you're working on.

2. **Write Quality Code**:
   - Follow the project's coding style
   - Add appropriate documentation
   - Include tests for new functionality
   - Ensure all tests pass

3. **Submit a Pull Request**:
   - Provide a clear description of the changes
   - Reference any related issues
   - Explain how to test your changes
   - Highlight any notable implementation details

4. **Code Review Process**:
   - Address any feedback from reviewers
   - Make requested changes
   - Ensure tests continue to pass

5. **Merge**: Once approved, your changes will be merged into the main codebase.

## Code Style Guidelines

The gym-super-mario-bros project follows standard Python conventions:

| Aspect | Guideline |
|--------|-----------|
| Style | Follow PEP 8 |
| Docstrings | Use Google-style docstrings |
| Import Order | Standard library, third-party, local modules |
| Line Length | Limit to 79 characters |
| Naming | Snake case for functions and variables, CamelCase for classes |

Example of proper docstring format:

```python
def function_name(param1, param2):
    """Short description of function.
    
    Longer description explaining details if necessary.
    
    Args:
        param1: Description of first parameter
        param2: Description of second parameter
        
    Returns:
        Description of return value
        
    Raises:
        ExceptionType: When and why this exception is raised
    """
    # Function implementation
```

## Testing Guidelines

The project uses pytest for testing. When contributing code:

1. **Run Existing Tests**: Ensure your changes don't break existing functionality
   ```bash
   pytest
   ```

2. **Add New Tests**: Write tests for any new functionality

3. **Test Different Configurations**: If applicable, test with different ROM modes, action spaces, etc.

## Repository Structure

Understanding the repository structure will help you contribute more effectively:

```mermaid
graph TB
    A["gym_super_mario_bros/"] --> B["__init__.py"]
    A --> C["actions.py"]
    A --> D["envs/"]
    A --> E["roms/"]
    A --> F["wrappers/"]
    
    D --> G["smb_env.py"]
    D --> H["smb_random_stages_env.py"]
    
    F --> I["joypad_space.py"]
    
    J[".github/"] --> K["ISSUE_TEMPLATE/"]
    K --> L["bug_report.md"]
    K --> M["feature_request.md"]
    
    N["tests/"] --> O["Test Modules"]
```

This diagram shows the main components of the repository, helping you locate relevant files for your contribution.

## Contribution Types to Environment Registration System

```mermaid
graph LR
    A["Contribution Types"] --> B["New Environment Type"]
    A --> C["ROM Mode Extension"]
    A --> D["Action Space Modification"]
    A --> E["Reward Structure Enhancement"]
    
    B --> F["_register_mario_env()"]
    C --> G["ROM Class Implementation"]
    D --> H["JoypadSpace Class"]
    E --> I["_get_reward() Method"]
```

This diagram maps contribution types to specific code components, helping you understand where different types of changes should be made.

Sources: `.github/ISSUE_TEMPLATE/bug_report.md`, `.github/ISSUE_TEMPLATE/feature_request.md`

## Additional Resources

For more information about the gym-super-mario-bros project, refer to these wiki pages:

- For testing details, see [Testing](#8)
- For environment architecture, see [Core Environment Architecture](#3)
- For action spaces, see [Action Spaces](#4)

## Conclusion

Contributions to gym-super-mario-bros are greatly appreciated. By following these guidelines, you help maintain the quality and consistency of the project. If you have any questions about contributing that aren't addressed here, please open an issue for clarification.