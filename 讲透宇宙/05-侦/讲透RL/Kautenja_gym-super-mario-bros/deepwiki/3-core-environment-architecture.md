<!-- source: DeepWiki mcp.deepwiki.com · repo Kautenja/gym-super-mario-bros · page 3 Core Environment Architecture · fetched 2026-12-07 -->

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

