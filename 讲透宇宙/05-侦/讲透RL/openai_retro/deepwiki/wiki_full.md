# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [VERSION](VERSION)
- [docker/build_images.sh](docker/build_images.sh)
- [retro/__init__.py](retro/__init__.py)
- [retro/retro_env.py](retro/retro_env.py)
- [retro/testing/__init__.py](retro/testing/__init__.py)
- [setup.py](setup.py)
- [src/imageops.cpp](src/imageops.cpp)
- [tests/test_env.py](tests/test_env.py)

</details>



Gym Retro is a framework that turns classic video games into reinforcement learning environments compatible with OpenAI Gym. It provides access to approximately 1000 games across multiple classic gaming systems through emulation technologies, enabling researchers to benchmark algorithms against a diverse range of environments with consistent interfaces.

For information about specific components like RetroEnv API, see [RetroEnv and Environment API](#2.1), for emulator details, see [Emulator Core](#2.2), and for integration systems, see [Game Integration System](#3).

## Core Architecture

Gym Retro consists of three main layers that work together to provide a complete reinforcement learning environment:

```mermaid
graph TD
    subgraph "Python Interface"
        RetroEnv["retro.RetroEnv Class"]
        Make["retro.make() Function"]
        Data["retro.data Module"]
        Movie["retro.Movie Class"]
    end
    
    subgraph "C++ Core"
        EmulatorCore["Emulator Core"]
        CoreInfo["Core Information"]
        MemoryMgmt["Memory Management"]
        MovieBK2["Movie File Handling"]
    end
    
    subgraph "Game Data"
        Integrations["Integration System"]
        GameData["Game Data"]
        Scenarios["Scenarios"]
        ROM["ROM Files"]
    end
    
    Make --> RetroEnv
    RetroEnv --> EmulatorCore
    RetroEnv --> Data
    Data --> Integrations
    Data --> GameData
    Data --> Scenarios
    RetroEnv --> MemoryMgmt
    Movie --> MovieBK2
    EmulatorCore --> CoreInfo
    EmulatorCore --> ROM
    GameData --> Scenarios
```

Sources: [retro/__init__.py:1-56](), [retro/retro_env.py:1-301](), [CMakeLists.txt:1-287]()

1. **Python Interface**: Provides a Gym-compatible API that ML frameworks can interact with
2. **C++ Core**: Handles emulation, memory management, and low-level operations
3. **Game Data**: Contains game integrations, ROM files, and reward scenarios

## Environment Creation and Usage

The typical workflow for using Gym Retro involves creating an environment, running the RL loop, and optionally recording gameplay:

```mermaid
flowchart TD
    subgraph "Environment Creation"
        Make["retro.make()"] -->|Creates| Env["RetroEnv"]
        Env -->|"Loads"| ROM["ROM File"]
        Env -->|"Loads"| Data["data.json"]
        Env -->|"Loads"| Scenario["scenario.json"]
        Env -->|"Initializes"| Emulator["RetroEmulator"]
    end
    
    subgraph "Runtime Loop"
        Agent["RL Agent"] -->|"Selects"| Action["Action"]
        Action -->|"Input to"| Step["env.step()"]
        Step -->|"Updates"| Emulator
        Emulator -->|"Updates"| Memory["Game Memory"]
        Step -->|"Returns"| Observation["Observation"]
        Memory -->|"Used to calculate"| Reward["Reward"]
        Memory -->|"Used to determine"| Done["Done"]
        Observation --> Agent
        Reward --> Agent
        Done -->|"If true"| Reset["env.reset()"]
        Reset --> Observation
    end
```

Sources: [retro/retro_env.py:175-191](), [retro/__init__.py:44-56]()

## Key Components

### RetroEnv Class

`RetroEnv` is the main class that implements the OpenAI Gym interface:

```python
# Example of creating and using a RetroEnv
import retro
env = retro.make(game='Airstriker-Genesis')
observation = env.reset()
for _ in range(1000):
    action = env.action_space.sample()
    observation, reward, done, info = env.step(action)
    env.render()
    if done:
        observation = env.reset()
env.close()
```

Sources: [retro/retro_env.py:17-301]()

Key methods:
- `reset()`: Initializes or resets the environment
- `step(action)`: Takes an action and returns the next state
- `render()`: Displays the current game state
- `close()`: Releases resources

### Observation and Action Spaces

Gym Retro provides two types of observations:

- **Image observations** (`retro.Observations.IMAGE`): RGB arrays of the game screen
- **RAM observations** (`retro.Observations.RAM`): Raw memory values from the emulator

Action spaces can be configured in three modes:

- `retro.Actions.FILTERED`: Binary actions with impossible combinations filtered
- `retro.Actions.DISCRETE`: Discrete action space with all valid combinations
- `retro.Actions.MULTI_DISCRETE`: Multi-discrete space for each button

Sources: [retro/retro_env.py:106-121](), [retro/retro_env.py:149-173]()

### Game Data Structure

Each game integration consists of several key files:

```mermaid
graph TD
    Game["Game Integration"] --> Data["data.json"]
    Game --> Scenario["scenario.json"] 
    Game --> Meta["metadata.json"]
    Game --> States["State Files (.state)"]
    Game --> Script["script.lua (Optional)"]
    
    Data -->|"Defines"| Variables["Memory Variables"]
    Variables -->|"Contains"| Addresses["Memory Addresses"]
    Variables -->|"Defines"| Types["Data Types"]
    
    Scenario -->|"Defines"| Reward["Reward Functions"]
    Scenario -->|"Defines"| Done["Done Conditions"]
    Scenario -->|"Defines"| Info["Info Variables"]
    
    Meta -->|"Contains"| DefaultState["Default State"]
    Meta -->|"Contains"| GameInfo["Game Information"]
```

Sources: [README.md:21-23]()

### Integration Types

Game integrations are organized into three categories:

| Type | Description | Path |
|------|-------------|------|
| Stable | Well-tested integrations | retro/data/stable |
| Experimental | Less-tested integrations | retro/data/experimental |
| Contrib | Community-contributed integrations | retro/data/contrib |

Sources: [retro/testing/__init__.py:10-24](), [CHANGES.md:19-24]()

## Emulator System

Gym Retro uses multiple emulator cores that support the Libretro API:

| System | Emulator Core | File |
|--------|---------------|------|
| Atari 2600 | Stella | stella_libretro.so |
| NES | FCEUmm | fceumm_libretro.so |
| SNES | Snes9x | snes9x_libretro.so |
| Game Boy/GBC | Gambatte | gambatte_libretro.so |
| Game Boy Advance | mGBA | mgba_libretro.so |
| Genesis/Mega Drive | Genesis Plus GX | genesis_plus_gx_libretro.so |
| TurboGrafx-16 | Mednafen PCE Fast | mednafen_pce_fast_libretro.so |

Sources: [README.md:39-54](), [CMakeLists.txt:151-157]()

## Memory Management and Reward System

Gym Retro accesses game memory to calculate rewards and determine episode termination:

```mermaid
flowchart LR
    subgraph "Memory Management"
        Memory["Memory Class"] -->|"Reads"| AddressSpace["Address Space"]
        AddressSpace -->|"Accesses"| RAM["Game RAM"]
    end
    
    subgraph "Reward System"
        GameData["GameData Class"] -->|"Uses"| Variables["Game Variables"]
        GameData -->|"Contains"| Scenario["Scenario Class"]
        Scenario -->|"Calculates"| Reward["Reward"]
        Scenario -->|"Determines"| Done["Done Condition"]
        Memory -->|"Provides values to"| GameData
    end
```

Sources: [retro/retro_env.py:245-250](), [retro/retro_env.py:276-282](), [CMakeLists.txt:220-232]()

## Movie Recording and Playback

Gym Retro can record agent gameplay as BK2 movie files:

- Recording is initiated via `env.record_movie(path)` or by setting `record=True` in `retro.make()`
- Movies store button presses and game states for later playback
- Useful for debugging, visualization, and creating demonstrations

Sources: [retro/retro_env.py:284-300](), [CMakeLists.txt:227-229]()

## Building and Platform Support

Gym Retro supports:

- Windows 7, 8, 10
- macOS 10.13 (High Sierra), 10.14 (Mojave)
- Linux (manylinux1)
- Python 3.6, 3.7, 3.8
- CPU with SSSE3 or better

The build system uses CMake to compile the C++ core and emulator cores, with the Python interface implemented through pybind11.

Sources: [README.md:7-19](), [setup.py:1-97](), [CMakeLists.txt:1-50]()

## Further Resources

For more specific information about components:

- For RetroEnv details, see [RetroEnv and Environment API](#2.1)
- For emulator information, see [Emulator Core](#2.2)
- For memory management, see [Memory Management](#2.3)
- For movie functionality, see [Movie Recording and Playback](#2.4)
- For integration details, see [Game Integration System](#3)

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [VERSION](VERSION)
- [docker/build_images.sh](docker/build_images.sh)
- [retro/__init__.py](retro/__init__.py)
- [retro/data/stable/BOB-Genesis/scenario.json](retro/data/stable/BOB-Genesis/scenario.json)
- [retro/retro_env.py](retro/retro_env.py)
- [retro/testing/__init__.py](retro/testing/__init__.py)
- [setup.py](setup.py)
- [src/data.cpp](src/data.cpp)
- [src/data.h](src/data.h)
- [src/imageops.cpp](src/imageops.cpp)
- [src/retro.cpp](src/retro.cpp)
- [src/script-lua.cpp](src/script-lua.cpp)
- [src/ui/EmulatorController.cpp](src/ui/EmulatorController.cpp)
- [src/ui/EmulatorController.h](src/ui/EmulatorController.h)
- [tests/test_env.py](tests/test_env.py)

</details>



This page describes the fundamental building blocks that make up the Gym Retro framework. It covers the core architecture, key classes, and how they interact to create reinforcement learning environments from classic video games. For information about game integration specifics, see [Game Integration System](#3).

## System Architecture

Gym Retro is built with a layered architecture that separates the Python interface from the underlying emulation and data management systems.

```mermaid
graph TD
    subgraph "Python Layer"
        RetroEnv["RetroEnv"]
        MakeFunc["make() Function"]
    end
    
    subgraph "Core Components"
        Emulator["RetroEmulator"]
        GameData["GameData"]
        Scenario["Scenario"]
        Memory["Memory Management"]
        Movie["Movie"]
    end
    
    subgraph "Backend"
        LibretroCores["Libretro Cores"]
        DataFiles["Game Data Files"]
        StateFiles["State Files"]
    end
    
    MakeFunc --> RetroEnv
    RetroEnv --> Emulator
    RetroEnv --> GameData
    RetroEnv --> Scenario
    Emulator --> LibretroCores
    GameData --> DataFiles
    GameData --> Memory
    Scenario --> GameData
    RetroEnv --> Movie
    RetroEnv --> StateFiles
    
    class RetroEnv,Emulator,GameData,Scenario primary
```

Sources: [retro/__init__.py:1-55](), [retro/retro_env.py:1-301](), [src/retro.cpp:1-537](), [CMakeLists.txt:1-287]()

## Key Components

### RetroEnv

The `RetroEnv` class is the main entry point for using Gym Retro and implements the OpenAI Gym interface. It handles environment creation, step execution, and manages the interaction between Python and the C++ backend.

```mermaid
classDiagram
    class RetroEnv {
        +__init__(game, state, scenario, etc)
        +step(action)
        +reset()
        +render(mode)
        +close()
        +get_action_meaning(act)
        +action_to_array(a)
        -_update_obs()
        -compute_step()
    }
    
    class gym.Env {
        +step(action)
        +reset()
        +render(mode)
        +close()
    }
    
    gym.Env <|-- RetroEnv
    RetroEnv --> RetroEmulator: uses
    RetroEnv --> GameData: configures
    RetroEnv --> Movie: can record/play
```

Sources: [retro/retro_env.py:17-301](), [retro/__init__.py:44-55]()

The `RetroEnv` initialization process includes:
1. Loading the ROM file
2. Initializing the emulator
3. Loading game data and scenario files
4. Setting up the action and observation spaces
5. Configuring initial state if provided

The `step` method:
1. Takes a Gym action and converts it to emulator inputs
2. Advances the emulator one frame
3. Updates memory and calculates rewards
4. Returns observation, reward, done flag, and info

### RetroEmulator

`RetroEmulator` is the C++ class that provides the interface between Python and the Libretro emulation cores. It handles the actual emulation of games.

```mermaid
graph TD
    subgraph "Python Bindings"
        PyRetroEmulator["PyRetroEmulator"]
    end
    
    subgraph "C++ Implementation"
        Emulator["Emulator Class"]
    end
    
    subgraph "Emulation"
        Cores["Libretro Cores (SNES, Genesis, etc.)"]
        ROM["ROM Files"]
    end
    
    PyRetroEmulator --> Emulator
    Emulator --> Cores
    Cores --> ROM
    
    PyRetroEmulator -- "step()" --> PyRetroEmulator
    PyRetroEmulator -- "getScreen()" --> PyRetroEmulator
    PyRetroEmulator -- "setState()/getState()" --> PyRetroEmulator
    PyRetroEmulator -- "setButtonMask()" --> PyRetroEmulator
```

Sources: [src/retro.cpp:34-123](), [src/emulator.cpp]()

The RetroEmulator manages:
- Loading and running game ROMs
- Capturing screen output
- Processing controller inputs
- Saving and loading emulation states
- Accessing game memory

### GameData and Scenario

These components manage game-specific data and define how the environment functions:

- `GameData`: Manages memory addresses for game variables and actions
- `Scenario`: Defines reward functions, done conditions, and screen cropping

```mermaid
classDiagram
    class GameData {
        +load(filename)
        +updateRam()
        +lookupValue(name)
        +setValue(name, value)
        +addressSpace()
        -m_vars
        -m_mem
    }
    
    class Scenario {
        +load(filename)
        +update()
        +currentReward()
        +isDone()
        +filterAction()
        -m_rewardVars
        -m_doneVars
        -calculateReward()
        -calculateDone()
    }
    
    class AddressSpace {
        +operator[](Variable)
        +hasBlock(address)
    }
    
    GameData --> AddressSpace: uses
    Scenario --> GameData: references
```

Sources: [src/data.h:19-226](), [src/data.cpp:1-1000]()

The `GameData` class handles:
- Loading game data from JSON files
- Mapping variable names to memory addresses
- Reading and writing to emulator memory
- Tracking valid button combinations

The `Scenario` class manages:
- Reward calculations based on game variables
- Determining when episodes are done
- Filtering valid actions
- Screen cropping for observations

### Memory Management

Memory management in Gym Retro provides access to the emulated system's RAM and allows for reading and writing values of different types.

```mermaid
graph TD
    subgraph "Memory System"
        AddressSpace["AddressSpace Class"]
        MemoryView["PyMemoryView Class"]
        Variable["Variable Structure"]
        DataType["DataType Class"]
    end
    
    subgraph "Usage"
        GameData["GameData Class"]
        Search["Search Class"]
    end
    
    AddressSpace --> Variable: "reads/writes"
    Variable --> DataType: "uses"
    MemoryView --> AddressSpace: "wraps"
    GameData --> AddressSpace: "owns"
    Search --> AddressSpace: "scans"
    
    AddressSpace -- "blocks()" --> AddressSpace
    Variable -- "type, address, mask" --> Variable
```

Sources: [src/memory.h](), [src/retro.cpp:125-154](), [src/data.h:64-68]()

Key features of the memory system:
- Typed access to memory (u8, s8, u16, s16, u32, s32, etc.)
- Memory search functionality for finding variable addresses
- Memory blocks for efficient access to emulator RAM
- Variable masking for bit-level operations

### Movie Recording and Playback

The `Movie` component allows recording gameplay and playing it back later.

```mermaid
classDiagram
    class Movie {
        +step()
        +close()
        +getKey(key, player)
        +setKey(key, value, player)
        +getState()/setState()
    }
    
    class MovieBK2 {
        +setGameName()
        +loadKeymap()
    }
    
    class PyMovie {
        +configure(name, emu)
        +getGameName()
        +players()
    }
    
    Movie <|-- MovieBK2: inherits
    PyMovie --> Movie: wraps
```

Sources: [src/retro.cpp:397-452](), [src/movie.h](), [src/movie-bk2.cpp]()

The Movie system supports:
- Recording button presses during gameplay
- Saving initial states
- Playback of recorded sessions
- BK2 format for compatibility with other tools

## Interaction Flow

This diagram shows how the components interact during environment stepping:

```mermaid
sequenceDiagram
    participant Agent
    participant RetroEnv
    participant RetroEmulator
    participant GameData
    participant Scenario
    
    Agent->>RetroEnv: step(action)
    RetroEnv->>RetroEnv: action_to_array(action)
    RetroEnv->>RetroEmulator: set_button_mask(buttons)
    
    opt Recording Enabled
        RetroEnv->>Movie: set_key(buttons)
        RetroEnv->>Movie: step()
    end
    
    RetroEnv->>RetroEmulator: step()
    RetroEnv->>GameData: update_ram()
    RetroEnv->>RetroEnv: _update_obs()
    RetroEmulator-->>RetroEnv: screen data
    
    RetroEnv->>GameData: lookupAll()
    RetroEnv->>Scenario: currentReward()
    RetroEnv->>Scenario: isDone()
    
    RetroEnv-->>Agent: observation, reward, done, info
```

Sources: [retro/retro_env.py:175-191](), [src/retro.cpp:47-49](), [src/data.cpp:168-173]()

## System Initialization

The `make()` function provides a convenient way to create RetroEnv instances:

```mermaid
flowchart TD
    Start["make(game, state, etc)"]
    FindROM["Find ROM path"]
    CreateEnv["Create RetroEnv"]
    LoadROM["Load ROM file"]
    LoadData["Load game data"]
    LoadScenario["Load scenario"]
    ConfigSpace["Configure action/observation spaces"]
    Reset["Reset environment"]
    
    Start --> FindROM
    FindROM --> CreateEnv
    CreateEnv --> LoadROM
    LoadROM --> LoadData
    LoadData --> LoadScenario
    LoadScenario --> ConfigSpace
    ConfigSpace --> Reset
    Reset --> ReturnEnv["Return RetroEnv instance"]
```

Sources: [retro/__init__.py:44-55](), [retro/retro_env.py:26-138]()

## Data Flow Architecture

The data flow in Gym Retro follows this pattern:

```mermaid
graph LR
    subgraph "External"
        Agent["RL Agent"]
    end
    
    subgraph "Environment Loop"
        Action["Action Processing"]
        Emulation["Emulation Step"]
        Memory["Memory Update"]
        Observation["Observation Generation"]
        Reward["Reward Calculation"]
        Done["Done Detection"]
    end
    
    Agent -->|"action"| Action
    Action --> Emulation
    Emulation --> Memory
    Memory --> Observation
    Memory --> Reward
    Memory --> Done
    Observation -->|"observation"| Agent
    Reward -->|"reward"| Agent
    Done -->|"done"| Agent
```

Sources: [retro/retro_env.py:175-191](), [src/data.cpp:776-884]()

## Core Initialization and Management

Gym Retro manages the emulator cores and data paths:

```mermaid
graph TD
    subgraph "Core Management"
        CorePath["core_path()"]
        DataPath["data_path()"]
        GetSystemInfo["get_system_info()"]
    end
    
    subgraph "Initialization"
        ImportModule["Import retro"]
        InitCoreInfo["init_core_info()"]
        LoadJSON["Load core JSON files"]
    end
    
    ImportModule --> InitCoreInfo
    InitCoreInfo --> CorePath
    CorePath --> LoadJSON
    GetSystemInfo --> EmulatorInfo["Return buttons, width, height, etc."]
```

Sources: [retro/__init__.py:8-42](), [src/coreinfo.cpp]()

The core system handles:
- Finding and loading emulator cores
- Identifying game systems based on file extensions
- Providing system information (available buttons, screen size, etc.)
- Managing data and core paths

---

# Page: RetroEnv and Environment API

# RetroEnv and Environment API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [docs/integration.rst](docs/integration.rst)
- [docs/python.rst](docs/python.rst)
- [retro/__init__.py](retro/__init__.py)
- [retro/examples/__init__.py](retro/examples/__init__.py)
- [retro/examples/brute.py](retro/examples/brute.py)
- [retro/examples/interactive.py](retro/examples/interactive.py)
- [retro/examples/ppo.py](retro/examples/ppo.py)
- [retro/examples/random_agent.py](retro/examples/random_agent.py)
- [retro/retro_env.py](retro/retro_env.py)
- [retro/testing/__init__.py](retro/testing/__init__.py)
- [setup.py](setup.py)
- [src/imageops.cpp](src/imageops.cpp)
- [tests/test_env.py](tests/test_env.py)

</details>



RetroEnv is the primary Python interface in Gym Retro that allows classic video games to be used as reinforcement learning environments. It provides a standard OpenAI Gym-compatible API that makes it easy to integrate with existing RL frameworks and algorithms.

For information about game integration (adding new games to Gym Retro), see [Game Integration](#3).
For information about the emulator core implementation, see [Emulator Core](#2.2).
For information about memory management, see [Memory Management](#2.3).

## Architecture Overview

RetroEnv bridges reinforcement learning algorithms and the emulator cores that run classic games. It handles game data loading, action processing, observation generation, and reward calculation.

```mermaid
graph TD
    subgraph "Python Interface"
        RL["RL Algorithm"] --> |"Uses"| MK["retro.make()"]
        MK --> |"Creates"| RE["RetroEnv"]
        RE --> |"Implements"| GI["gym.Env Interface"]
    end
    
    subgraph "Core Components"
        RE --> |"Uses"| EM["RetroEmulator"]
        RE --> |"Uses"| GD["GameData"]
        EM --> |"Uses"| LC["Libretro Cores"]
        GD --> |"Loads"| DJ["data.json"]
        GD --> |"Loads"| SJ["scenario.json"]
    end
    
    subgraph "I/O"
        RE --> |"Generates"| OB["Observations"]
        RE <-- |"Accepts"| AC["Actions"]
        RE --> |"Provides"| RW["Rewards"]
        RE --> |"Records"| MV["Movie Files"]
    end
```

Sources: [retro/retro_env.py:17-137](), [retro/__init__.py:20-22](), [retro/__init__.py:44-55]()

## Creating RetroEnv Instances

The recommended way to create RetroEnv instances is through the `retro.make()` function:

```python
import retro
env = retro.make(
    game='Airstriker-Genesis',
    state=retro.State.DEFAULT,
    scenario=None
)
```

### Parameters for retro.make()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| game | string | (required) | Name of the game to load |
| state | string or State enum | State.DEFAULT | Initial state to load |
| inttype | Integrations enum | Integrations.DEFAULT | Integration type (STABLE, EXPERIMENTAL, etc.) |
| scenario | string | None | Scenario file to use (defaults to "scenario") |
| info | string | None | Info file to use (defaults to "data") |
| use_restricted_actions | Actions enum | Actions.FILTERED | Action space restriction type |
| record | boolean or string | False | Whether to record gameplay |
| players | int | 1 | Number of players |
| obs_type | Observations enum | Observations.IMAGE | Observation type |

Sources: [retro/__init__.py:44-55](), [retro/retro_env.py:26-32]()

## Environment Lifecycle

The standard Gym environment lifecycle applies to RetroEnv:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant RE as "RetroEnv"
    participant EM as "RetroEmulator"
    participant GD as "GameData"
    
    User->>RE: retro.make(game="Airstriker-Genesis")
    RE->>EM: Initialize emulator (RetroEmulator)
    RE->>GD: Load game data and scenario
    RE->>EM: Configure data
    RE->>EM: Initial step
    User->>RE: reset()
    RE->>EM: Set initial state
    RE->>EM: Reset buttons
    RE->>GD: Reset data
    RE-->>User: Return initial observation
    
    loop Game Loop
        User->>RE: step(action)
        RE->>RE: Convert action to button mask
        RE->>EM: Set button mask
        RE->>EM: Step emulator
        RE->>GD: Update RAM data
        RE->>RE: Update observation
        RE->>GD: Compute reward and done condition
        RE-->>User: Return (observation, reward, done, info)
    end
    
    User->>RE: close()
    RE->>EM: Clean up resources
```

Sources: [retro/retro_env.py:175-191](), [retro/retro_env.py:193-207](), [retro/retro_env.py:233-235]()

## Core Methods

The RetroEnv class implements the standard Gym environment interface with the following core methods:

| Method | Description |
|--------|-------------|
| `reset()` | Resets the environment to initial state and returns the first observation |
| `step(action)` | Takes an action and returns (observation, reward, done, info) |
| `render(mode='human')` | Renders the environment (modes: 'human', 'rgb_array') |
| `close()` | Closes the environment and frees resources |

### Additional Methods

RetroEnv provides additional methods for more specific functionality:

| Method | Description |
|--------|-------------|
| `get_action_meaning(act)` | Returns button names for the given action |
| `get_ram()` | Returns the current RAM state as a numpy array |
| `get_screen(player=0)` | Returns the current screen as an RGB array |
| `load_state(statename)` | Loads a specific state file |
| `compute_step()` | Calculates reward and done condition for current step |
| `record_movie(path)` | Starts recording gameplay to a .bk2 file |
| `stop_record()` | Stops recording gameplay |

Sources: [retro/retro_env.py:175-300]()

## Action Spaces

RetroEnv supports multiple action space formats through the `retro.Actions` enum:

```mermaid
graph TD
    subgraph "Action Space Types"
        AS["Action Spaces"] --> DS["DISCRETE"]
        AS --> MD["MULTI_DISCRETE"]
        AS --> FB["FILTERED (Default)"]
        AS --> AL["ALL"]
    end
    
    subgraph "Implementation"
        DS --> |"Single integer"| BC["Button Combinations"]
        MD --> |"Array of integers"| BI["Button Indices"]
        FB --> |"Binary array"| BM["Button Mask (Filtered)"]
        AL --> |"Binary array"| BA["Button Mask (All)"]
    end
```

### Action Space Types

| Type | Description | Gym Space |
|------|-------------|-----------|
| `Actions.DISCRETE` | Single integer representing button combinations | `gym.spaces.Discrete` |
| `Actions.MULTI_DISCRETE` | Multiple discrete actions, one for each button group | `gym.spaces.MultiDiscrete` |
| `Actions.FILTERED` | Binary actions for each button, filtered to valid combinations | `gym.spaces.MultiBinary` |
| `Actions.ALL` | All button combinations allowed (used for replay files) | `gym.spaces.MultiBinary` |

Example:
```python
env = retro.make('Airstriker-Genesis', use_restricted_actions=retro.Actions.DISCRETE)
```

The action space is defined during initialization in [retro/retro_env.py:102-110]() and converted to actual button presses in [retro/retro_env.py:149-173]().

Sources: [retro/retro_env.py:102-110](), [retro/retro_env.py:149-173]()

## Observation Types

RetroEnv supports two types of observations via the `retro.Observations` enum:

```mermaid
graph TD
    subgraph "Observation Types"
        OT["Observations Enum"] --> IM["IMAGE (Default)"]
        OT --> RM["RAM"]
    end
    
    subgraph "Return Types"
        IM --> |"Returns"| RGB["RGB Image Array"]
        RGB --> |"Shape"| IS["(height, width, 3)"]
        RM --> |"Returns"| MEM["Memory Values Array"]
        MEM --> |"Shape"| MS["(memory_size,)"]
    end
```

| Type | Description | Gym Space | Shape |
|------|-------------|-----------|-------|
| `Observations.IMAGE` | RGB images of the game screen | `Box(0, 255, (H, W, 3), uint8)` | Game-dependent |
| `Observations.RAM` | RAM values for direct access to game state | `Box(0, 255, (N,), uint8)` | Game-dependent |

Example:
```python
env = retro.make('Airstriker-Genesis', obs_type=retro.Observations.RAM)
```

The observation space is defined during initialization in [retro/retro_env.py:116-121]() and updated in [retro/retro_env.py:139-147]().

Sources: [retro/retro_env.py:116-121](), [retro/retro_env.py:139-147](), [retro/retro_env.py:245-265]()

## State Management

Games in RetroEnv can start from different states, which are essentially save points in the game:

```mermaid
graph TD
    subgraph "State Options"
        SM["State Management"] --> DF["DEFAULT"]
        SM --> NO["NONE"]
        SM --> CS["Custom State Name"]
    end
    
    subgraph "Implementation"
        DF --> |"Uses"| MD["metadata.json default_state"]
        NO --> |"Starts from"| PO["Power-On State"]
        CS --> |"Example"| L1["Level1.state"]
        L1 --> |"Loaded from"| SF["Gzipped State File"]
    end
```

| State | Description |
|-------|-------------|
| `retro.State.DEFAULT` | Uses default state specified in metadata.json |
| `retro.State.NONE` | Starts game from power-on state |
| Custom string | Specific state file to load (e.g., "Level1") |

Example:
```python
# Using default state
env = retro.make('Airstriker-Genesis', state=retro.State.DEFAULT)

# Using a specific state
env = retro.make('Airstriker-Genesis', state='Level1')
```

States are loaded during initialization in [retro/retro_env.py:43-60]() or can be loaded manually with [retro/retro_env.py:267-274]().

Sources: [retro/retro_env.py:43-60](), [retro/retro_env.py:267-274]()

## Game Data and Scenarios

RetroEnv uses game data files to define memory addresses and scenario files to define reward functions and termination conditions:

```mermaid
graph TD
    subgraph "Integration Files"
        GI["Game Integration"] --> DJ["data.json"]
        GI --> SJ["scenario.json"]
        GI --> MD["metadata.json"]
        GI --> ST["*.state Files"]
    end
    
    subgraph "Functionality"
        DJ --> |"Defines"| VA["Variable Memory Addresses"]
        SJ --> |"Defines"| RF["Reward Functions"]
        SJ --> |"Defines"| DC["Done Conditions"]
        MD --> |"Defines"| DS["Default State"]
        ST --> |"Provide"| IS["Initial Game States"]
    end
    
    subgraph "Runtime"
        VA --> |"Read by"| GDC["GameData Class"]
        RF --> |"Calculated by"| GDC
        DC --> |"Evaluated by"| GDC
        GDC --> |"Used by"| REC["RetroEnv"]
    end
```

RetroEnv loads these files automatically based on the game name. The game data determines:

- What memory variables are tracked (score, lives, etc.)
- How rewards are calculated from these variables
- When episodes terminate
- What initial state to use

The files are loaded during initialization in [retro/retro_env.py:62-96]() and used for reward and done condition computation in [retro/retro_env.py:276-282]().

Sources: [retro/retro_env.py:62-96](), [retro/retro_env.py:276-282]()

## Movie Recording and Playback

RetroEnv can record gameplay to `.bk2` files and play them back:

```mermaid
graph TD
    subgraph "Movie System"
        MR["Movie Functionality"] --> RC["Recording"]
        MR --> PB["Playback"]
    end
    
    subgraph "Recording"
        RC --> |"Creates"| BK["BK2 Files"]
        RC --> |"Method"| RM["record_movie()"]
        RC --> |"Parameter"| MP["make(record=True)"]
    end
    
    subgraph "Playback"
        PB --> |"Loads"| BK
        PB --> |"Class"| MC["retro.Movie"]
        MC --> |"Methods"| MM["get_state(), get_key()"]
    end
```

### Recording Movies

```python
# Auto-record to current directory
env = retro.make('Airstriker-Genesis', record=True)

# Record to specific directory
env = retro.make('Airstriker-Genesis', record='./recordings')

# Manual recording
env = retro.make('Airstriker-Genesis')
env.record_movie('./recordings/gameplay.bk2')
env.stop_record()  # Stop recording
```

### Playing Back Movies

```python
movie = retro.Movie('Airstriker-Genesis-Level1-000000.bk2')
movie.step()

env = retro.make(
    game=movie.get_game(),
    state=None,
    use_restricted_actions=retro.Actions.ALL,
    players=movie.players,
)
env.initial_state = movie.get_state()
env.reset()

while movie.step():
    keys = []
    for p in range(movie.players):
        for i in range(env.num_buttons):
            keys.append(movie.get_key(i, p))
    env.step(keys)
```

Sources: [retro/retro_env.py:284-300]()

## Multiplayer Support

RetroEnv supports multiplayer games through the `players` parameter:

```python
# Create a 2-player environment
env = retro.make('Pong-Atari2600', players=2)

# Take actions for both players
obs, rew, done, info = env.step([player1_action, player2_action])
```

When using multiplayer:
- Actions are concatenated for each player
- Rewards are returned as a list (one reward per player)
- Observations show the full game screen

This is implemented in [retro/retro_env.py:26-37]() and rewards are calculated in [retro/retro_env.py:276-282]().

Sources: [retro/retro_env.py:26-37](), [retro/retro_env.py:276-282]()

## Example Usage

Basic usage pattern for a RetroEnv environment:

```python
import retro

# Create environment
env = retro.make(game='Airstriker-Genesis')

# Reset environment and get initial observation
obs = env.reset()

# Game loop
done = False
while not done:
    # Take random action (replace with agent logic)
    action = env.action_space.sample()
    
    # Take step in environment
    obs, reward, done, info = env.step(action)
    
    # Render the game (optional)
    env.render()
    
    # Print info
    if reward != 0:
        print(f"Reward: {reward}")
        print(f"Info: {info}")

# Clean up
env.close()
```

Sources: [retro/examples/random_agent.py:1-59]()

## Implementation Details

The RetroEnv class is implemented in Python and uses several C++ components accessible through Python bindings:

- `RetroEmulator`: Handles core emulation (wrapped C++ class)
- `GameData`: Manages game data files and memory access
- `Movie`: Handles recording and playback

The environment follows the Gym API standards, making it compatible with most reinforcement learning frameworks.

The primary implementation is in [retro/retro_env.py:17-300]() with initialization logic in [retro/__init__.py:44-55]().

Sources: [retro/retro_env.py:17-300](), [retro/__init__.py:44-55]()

---

# Page: Emulator Core

# Emulator Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cores/gb/libgambatte/src/mem/cartridge.cpp](cores/gb/libgambatte/src/mem/cartridge.cpp)
- [cores/snes/apu/apu.cpp](cores/snes/apu/apu.cpp)
- [retro/data/stable/BOB-Genesis/scenario.json](retro/data/stable/BOB-Genesis/scenario.json)
- [src/data.cpp](src/data.cpp)
- [src/data.h](src/data.h)
- [src/emulator.cpp](src/emulator.cpp)
- [src/emulator.h](src/emulator.h)
- [src/retro.cpp](src/retro.cpp)
- [src/script-lua.cpp](src/script-lua.cpp)
- [src/script.h](src/script.h)
- [src/ui/EmulatorController.cpp](src/ui/EmulatorController.cpp)
- [src/ui/EmulatorController.h](src/ui/EmulatorController.h)

</details>



This document details the emulator core system in Gym Retro, which is responsible for executing game ROMs through libretro. The emulator core bridges the high-level Python API with the low-level emulation functionality. For information about memory management, see [Memory Management](#2.3), and for movie recording, see [Movie Recording and Playback](#2.4).

## Overview

The emulator core in Gym Retro provides a standardized interface to multiple game console emulators through the libretro API. It dynamically loads emulator cores (such as Genesis Plus GX, Stella, etc.) as shared libraries, manages the emulation state, and provides access to game memory, video output, audio, and input controls. This abstraction allows reinforcement learning agents to interact with classic games in a consistent manner, regardless of the underlying platform.

```mermaid
graph TD
    subgraph "Emulator Core System"
        Emulator["Emulator Class"]
        LibretroAPI["Libretro API Interface"]
        CoreLoading["Core Loading Subsystem"]
        ROMExecution["ROM Execution"]
        StateManagement["State Management"]
        InputHandling["Input Handling"]
    end

    Emulator --> LibretroAPI
    Emulator --> CoreLoading
    Emulator --> ROMExecution
    Emulator --> StateManagement
    Emulator --> InputHandling

    RetroEnv["RetroEnv (Python)"] --> PyEmulator["PyRetroEmulator"]
    PyEmulator --> Emulator
    
    CoreLoading --> LibretroCore["Libretro Core (.so/.dll/.dylib)"]
    LibretroCore --> ROMExecution
```

Sources: [src/emulator.h](src/emulator.h), [src/emulator.cpp](src/emulator.cpp), [src/retro.cpp](src/retro.cpp)

## Architecture

The emulator core system consists of several key components that work together to provide emulation functionality:

```mermaid
classDiagram
    class Emulator {
        -void* m_coreHandle
        -std::string m_core
        -AddressSpace* m_addressSpace
        -bool m_buttonMask[MAX_PLAYERS][N_BUTTONS]
        +bool loadRom(const std::string& romPath)
        +void run()
        +void reset()
        +bool serialize(void* data, size_t size)
        +bool unserialize(const void* data, size_t size)
        +void setKey(int port, int key, bool active)
        +void configureData(GameData*)
    }
    
    class PyRetroEmulator {
        -Retro::Emulator m_re
        +void step()
        +bytes getState()
        +bool setState(bytes)
        +array_t~uint8_t~ getScreen()
        +void setButtonMask(array_t~uint8_t~ mask, unsigned player)
    }
    
    class RetroEmulator {
        Python binding
    }
    
    PyRetroEmulator --> Emulator : wraps
    RetroEmulator --> PyRetroEmulator : exposes to Python
```

Sources: [src/emulator.h:20-97](src/emulator.h:20-97), [src/retro.cpp:33-123](src/retro.cpp:33-123)

### Core Components

1. **Emulator Class**: The central C++ implementation that manages the emulation process
2. **PyRetroEmulator**: C++ wrapper that provides Python bindings for the Emulator class
3. **RetroEmulator**: Python interface exposed through pybind11
4. **Libretro API Interface**: A standardized interface to interact with various emulator cores
5. **Core Loading System**: Handles dynamic loading of libretro cores
6. **State Management**: Provides serialization/deserialization for save states

Sources: [src/emulator.cpp:57-436](src/emulator.cpp:57-436), [src/retro.cpp:33-123](src/retro.cpp:33-123)

## Core Loading System

The emulator dynamically loads libretro cores as shared libraries based on the type of ROM being loaded. This allows Gym Retro to support multiple console platforms using a single interface.

```mermaid
flowchart TD
    subgraph "Core Loading Process"
        start["Load ROM request"]
        detectCore["Detect appropriate core for ROM"]
        coreLoaded{"Is core already loaded?"}
        rightCore{"Is it the right core?"}
        unloadCore["Unload current core"]
        loadCore["Load core library"]
        setupCallbacks["Set up libretro callbacks"]
        loadROM["Load ROM into core"]
        configureAV["Configure A/V settings"]
        finish["Emulation ready"]
    end
    
    start --> detectCore
    detectCore --> coreLoaded
    coreLoaded -->|"Yes"| rightCore
    coreLoaded -->|"No"| loadCore
    rightCore -->|"No"| unloadCore
    rightCore -->|"Yes"| loadROM
    unloadCore --> loadCore
    loadCore --> setupCallbacks
    setupCallbacks --> loadROM
    loadROM --> configureAV
    configureAV --> finish
```

The core loading process happens in `loadRom()` which:
1. Determines the appropriate core for the ROM
2. Unloads any existing core if necessary
3. Dynamically loads the required libretro core
4. Initializes the core with callbacks for video, audio, and input
5. Loads the ROM data into the core

Sources: [src/emulator.cpp:76-136](src/emulator.cpp:76-136), [src/emulator.cpp:236-286](src/emulator.cpp:236-286)

### Core Selection

Gym Retro automatically selects the appropriate emulator core based on the ROM file extension and content. This is handled by the `coreForRom()` function, which maps file extensions to their corresponding libretro cores.

| Platform | File Extension | Libretro Core |
|----------|---------------|---------------|
| NES      | .nes          | fceumm or nestopia |
| SNES     | .sfc, .smc    | snes9x |
| Genesis  | .md, .gen     | genesis_plus_gx |
| Game Boy | .gb, .gbc     | gambatte |
| Atari    | .a26          | stella |
| PC Engine | .pce         | mednafen_pce_fast |

Sources: [src/emulator.cpp:76-102](src/emulator.cpp:76-102)

## ROM Execution

Once a ROM is loaded, the emulator provides several methods to control execution:

```mermaid
sequenceDiagram
    participant Python as "Python/Gym"
    participant PyEmulator as "PyRetroEmulator"
    participant Emulator as "Emulator"
    participant Libretro as "Libretro Core"
    
    Python->>PyEmulator: step()
    PyEmulator->>Emulator: run()
    Emulator->>Libretro: retro_run()
    Libretro-->>Emulator: Video callback
    Libretro-->>Emulator: Audio callback
    Emulator-->>PyEmulator: Update state
    PyEmulator-->>Python: Return observation
    
    Python->>PyEmulator: set_button_mask(mask, player)
    PyEmulator->>Emulator: setKey(player, key, active)
    Emulator->>Libretro: Update m_buttonMask
```

The main execution methods include:
- `run()`: Advances the emulation by one frame
- `reset()`: Resets the emulation to the initial state
- `setKey()`: Sets the state of a controller button

Sources: [src/emulator.cpp:138-171](src/emulator.cpp:138-171), [src/retro.cpp:47-49](src/retro.cpp:47-49)

## State Management

The emulator core provides serialization and deserialization capabilities to support saving and loading game states. This is crucial for reinforcement learning algorithms that need to reset or clone environments.

```mermaid
flowchart LR
    subgraph "State Management"
        serialize["serialize()"]
        unserialize["unserialize()"]
        serializeSize["serializeSize()"]
    end
    
    subgraph "Python API"
        getState["getState()"]
        setState["setState()"]
    end
    
    getState --> serialize
    setState --> unserialize
    serialize --> bytes["Serialized bytes"]
    bytes --> unserialize
```

Key methods:
- `serializeSize()`: Returns the size needed for serialization
- `serialize(void* data, size_t size)`: Saves the current emulation state to a buffer
- `unserialize(const void* data, size_t size)`: Restores an emulation state from a buffer

Sources: [src/emulator.cpp:201-224](src/emulator.cpp:201-224), [src/retro.cpp:51-60](src/retro.cpp:51-60)

## Input Handling

The emulator core receives input from the Python interface and translates it to the appropriate input signals for the emulator core.

```mermaid
flowchart TD
    subgraph "Input Flow"
        PyAPI["Python API: set_button_mask()"]
        EmulatorSetKey["Emulator::setKey()"]
        ButtonMask["m_buttonMask array"]
        InputState["cbInputState callback"]
        LibretroCore["Libretro Core"]
    end
    
    PyAPI --> EmulatorSetKey
    EmulatorSetKey --> ButtonMask
    LibretroCore -- "Polls input" --> InputState
    ButtonMask -- "Provides state" --> InputState
```

The input system works as follows:
1. The Python interface calls `set_button_mask()`
2. This updates the `m_buttonMask` array in the Emulator class
3. When the libretro core polls for input, the `cbInputState` callback provides the current state

Sources: [src/emulator.h:49-50](src/emulator.h:49-50), [src/emulator.cpp:413-416](src/emulator.cpp:413-416), [src/retro.cpp:97-107](src/retro.cpp:97-107)

## Python Integration

The emulator core is exposed to Python through pybind11 bindings, allowing it to be used as part of the Gym Retro framework for reinforcement learning.

```mermaid
flowchart TD
    subgraph "Python Bindings"
        PythonModule["_retro Python Module"]
        RetroEmulator["RetroEmulator Class"]
        PyMethods["Python Methods:
        - step()
        - get_screen()
        - set_button_mask()
        - get_state()/set_state()"]
    end
    
    subgraph "C++ Implementation"
        PyRetroEmulator["PyRetroEmulator Class"]
        Emulator["Emulator Class"]
        LibretroAPI["Libretro API"]
    end
    
    PythonModule --> RetroEmulator
    RetroEmulator --> PyMethods
    PyMethods --> PyRetroEmulator
    PyRetroEmulator --> Emulator
    Emulator --> LibretroAPI
```

The Python bindings are defined in `src/retro.cpp` and expose the following key functionality:
- ROM loading
- Emulation stepping
- Controller input
- Screen output
- State management (save/load)
- Memory access

Sources: [src/retro.cpp:462-536](src/retro.cpp:462-536)

## Callback System

The communication between the Emulator class and the libretro core is handled through a set of callbacks. These callbacks provide a mechanism for the libretro core to interact with the host application.

| Callback | Purpose |
|----------|---------|
| `cbEnvironment` | Handles environment settings and queries |
| `cbVideoRefresh` | Receives video frame data |
| `cbAudioSample` | Receives individual audio samples |
| `cbAudioSampleBatch` | Receives batches of audio samples |
| `cbInputPoll` | Signals that input should be polled |
| `cbInputState` | Provides controller input state |

Sources: [src/emulator.cpp:338-416](src/emulator.cpp:338-416)

## Limitations and Considerations

When working with the emulator core, it's important to be aware of the following:

1. Only one emulator instance can exist at a time per process
   ```cpp
   if (Emulator::isLoaded()) {
       throw std::runtime_error("Cannot create multiple emulator instances per process, make sure to call env.close() on each environment before creating a new one");
   }
   ```

2. Different cores may have specific quirks or behaviors that need to be handled
   ```cpp
   void Emulator::fixScreenSize(const string& romName) {
       // ... platform-specific fixes
   }
   ```

3. Some cores require special handling during state restoration
   ```cpp
   if (!strcmp(systemInfo.library_name, "Stella")) {
       // Stella does not properly clear everything when reseting or loading a savestate
       reset();
   }
   ```

Sources: [src/retro.cpp:37-40](src/retro.cpp:37-40), [src/emulator.cpp:288-314](src/emulator.cpp:288-314), [src/emulator.cpp:206-213](src/emulator.cpp:206-213)

## Core-to-Game Data Integration

A critical function of the emulator core is to connect with the GameData system, allowing access to game memory for observation and reward calculation.

```mermaid
flowchart TD
    subgraph "Emulator Core"
        Emulator["Emulator Class"]
        MemoryMapping["Memory Mapping"]
        AddressBlocks["Address Blocks"]
    end
    
    subgraph "Game Data System"
        GameData["GameData Class"]
        AddressSpace["AddressSpace Class"] 
        Variables["Game Variables"]
    end
    
    Emulator -- "configureData()" --> GameData
    Emulator -- "exposes memory" --> MemoryMapping
    MemoryMapping -- "populates" --> AddressBlocks
    GameData -- "uses" --> AddressSpace
    AddressSpace -- "accesses" --> AddressBlocks
    Variables -- "mapped to" --> AddressSpace
```

The `configureData()` method connects the emulator's memory to the GameData system:
```cpp
void Emulator::configureData(GameData* data) {
    m_addressSpace = &data->addressSpace();
    m_addressSpace->reset();
    Retro::configureData(data, m_core);
    reconfigureAddressSpace();
    if (m_addressSpace->blocks().empty() && retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM)) {
        m_addressSpace->addBlock(Retro::ramBase(m_core), 
                               retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM), 
                               retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM));
    }
}
```

Sources: [src/emulator.cpp:418-426](src/emulator.cpp:418-426), [src/emulator.cpp:317-336](src/emulator.cpp:317-336)

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [retro/data/stable/BOB-Genesis/scenario.json](retro/data/stable/BOB-Genesis/scenario.json)
- [retro/scripts/import_sega_classics.py](retro/scripts/import_sega_classics.py)
- [src/coreinfo.cpp](src/coreinfo.cpp)
- [src/coreinfo.h](src/coreinfo.h)
- [src/data.cpp](src/data.cpp)
- [src/data.h](src/data.h)
- [src/memory.cpp](src/memory.cpp)
- [src/memory.h](src/memory.h)
- [src/retro.cpp](src/retro.cpp)
- [src/script-lua.cpp](src/script-lua.cpp)
- [src/ui/EmulatorController.cpp](src/ui/EmulatorController.cpp)
- [src/ui/EmulatorController.h](src/ui/EmulatorController.h)

</details>



## Purpose and Overview

This document describes the memory management system within Gym Retro, which enables access to and manipulation of emulator memory. Memory management is a critical component for reinforcement learning in Gym Retro as it allows reading game state variables (like score, lives, position), writing custom values, and implementing reward functions based on memory values.

For information about the overall emulator architecture, see [Core Components](#2) and for the environment API that uses this memory system, see [RetroEnv and Environment API](#2.1).

## Memory System Architecture

The memory management subsystem provides abstractions to handle different memory layouts across various emulated platforms, data types, and access patterns.

```mermaid
graph TD
    subgraph "Memory Classes"
        MV["MemoryView"]
        AS["AddressSpace"]
        DT["DataType"]
        MO["MemoryOverlay"]
        V["Variable"]
        D["Datum"]
        Var["Variant"]
    end
    
    MV -->|"manages raw memory"| MemoryBuffer["Memory Buffers"]
    AS -->|"contains multiple"| MV
    AS -->|"uses for mapping"| MO
    V -->|"combines"| DT
    V -->|"references"| Address["Memory Address"]
    D -->|"accesses through"| AS
    D -->|"uses"| V
    D -->|"reads/writes"| Var
    
    subgraph "Python Interface"
        PyMem["PyMemoryView"]
        GameData["GameDataGlue"]
    end
    
    PyMem -->|"wraps"| AS
    GameData -->|"exposes"| PyMem
```

Sources: [src/memory.h:23-464](), [src/memory.cpp:9-516](), [src/retro.cpp:125-154]()

## Core Memory Classes

### MemoryView Class

The `MemoryView` template class provides a view into a block of memory with various initialization options:

```mermaid
classDiagram
    class "MemoryView<T>" {
        -T* m_buffer
        -int m_backingFd
        -bool m_managed
        -size_t m_size
        +open(string file, size_t bytes)
        +open(void* buffer, size_t bytes)
        +open(size_t bytes)
        +close()
        +ok() bool
        +clone(const void* buffer, size_t bytes)
        +operator[](size_t) T&
        +size() size_t
    }
```

Key features:
- Memory-mapped file support for persistent storage
- Direct buffer access for fast operations
- Memory ownership management
- Cloning capability for creating memory snapshots

Sources: [src/memory.h:23-237](), [src/memory.cpp:25-237]()

### AddressSpace Class

The `AddressSpace` class represents the complete memory space of an emulator, composed of multiple memory blocks at different offsets:

```mermaid
classDiagram
    class AddressSpace {
        -map<size_t, MemoryView<>> m_blocks
        -MemoryOverlay* m_overlay
        +addBlock(size_t offset, size_t size, void* data)
        +updateBlock(size_t offset, void* data)
        +hasBlock(size_t offset) bool
        +block(size_t offset) MemoryView&
        +reset()
        +clone(const AddressSpace&)
        +operator[](size_t) Datum
        +operator[](const Variable&) Datum
    }
```

The AddressSpace provides:
- Organization of discontinuous memory regions
- Unified access interface through absolute addresses
- Memory overlay support for different memory layouts
- Type-safe memory access through variables

Sources: [src/memory.h:416-452](), [src/memory.cpp:324-489]()

### Data Types and Memory Representation

The `DataType` class handles different data representations, including:

```mermaid
classDiagram
    class DataType {
        +const size_t width
        +const Endian endian
        +const Repr repr
        +const char type[5]
        +encode(void*, int64_t)
        +decode(const void*) int64_t
    }
    
    class Endian {
        <<enumeration>>
        BIG
        LITTLE
        NATIVE
        MIXED_BL
        MIXED_LB
    }
    
    class Repr {
        <<enumeration>>
        SIGNED
        UNSIGNED
        BCD
        LN_BCD
    }
    
    DataType --> Endian: uses
    DataType --> Repr: uses
```

The system supports various data formats:
- Multiple endianness options (big-endian, little-endian, mixed)
- Different numeric representations (signed, unsigned, BCD)
- Variable width data (1-8 bytes)

Sources: [src/memory.h:236-302](), [src/memory.cpp:9-128]()

## Memory Access Mechanisms

### Variable Structure

The `Variable` structure combines a memory address with a specific data type:

```mermaid
classDiagram
    class Variable {
        +const DataType type
        +const size_t address
        +const uint64_t mask
        +Variable(const DataType&, size_t, uint64_t)
    }
```

Variables are used to:
- Define game state elements (score, lives, position)
- Specify both location and format of data
- Apply masks for bit-level access

Sources: [src/memory.h:304-312](), [src/data.cpp:64-72]()

### Memory Overlay

The `MemoryOverlay` class handles conversion between different memory layouts:

```mermaid
classDiagram
    class MemoryOverlay {
        +const size_t width
        -DataType m_backing
        -DataType m_real
        +parse(const void*, size_t, void*, size_t) void*
        +unparse(void*, size_t, const void*, size_t)
    }
```

Memory overlays are important for:
- Handling platform-specific memory layouts
- Converting between different endianness
- Managing word alignment in memory access

Sources: [src/memory.h:314-327](), [src/memory.cpp:148-183](), [src/coreinfo.cpp:84-90]()

### Datum and Variant Classes

The `Datum` class provides type-safe access to memory values:

```mermaid
classDiagram
    class Datum {
        -void* const m_base
        -const size_t m_offset
        -const DataType m_type
        -const uint64_t m_mask
        -const MemoryOverlay m_overlay
        +operator=(int64_t) Datum&
        +operator int64_t()
    }
    
    class Variant {
        -Type m_type
        -union { bool m_vb; int64_t m_vi; double m_vf; }
        +operator int64_t()
        +operator double()
        +operator bool()
    }
    
    Datum ..> Variant: can convert to
```

These classes facilitate:
- Reading and writing typed values
- Converting between different representations
- Supporting multiple value types (int, float, bool)

Sources: [src/memory.h:329-400](), [src/memory.cpp:184-304]()

## Python Interface

The Python interface provides access to emulator memory through the `PyMemoryView` class, exposed as the `memory` property in `GameDataGlue`:

```mermaid
graph TD
    subgraph "Python Interface"
        RetroEnv["RetroEnv Class"]
        GameData["GameDataGlue Class"]
        PyMem["PyMemoryView Class"]
        MemClass["Memory Class"]
    end
    
    subgraph "C++ Classes"
        AS["AddressSpace"]
        Variable["Variable Structure"]
    end
    
    RetroEnv -->|"uses"| GameData
    GameData -->|"exposes"| MemClass
    MemClass -->|"wraps"| PyMem
    PyMem -->|"interfaces with"| AS
    PyMem -->|"uses"| Variable
```

Key methods exposed to Python:
- `extract` - Read typed value from memory
- `assign` - Write typed value to memory
- `blocks` - Get raw memory blocks

Example usage through Python:
```python
# Access memory through env.data.memory
score = env.data.memory.extract(0x1234, "|u2")  # Read unsigned 2-byte value
env.data.memory.assign(0x1234, "|u2", 100)      # Write value to memory
```

Sources: [src/retro.cpp:125-154](), [src/retro.cpp:481-487]()

## Memory Update Cycle

The memory system is updated during each step of the environment:

```mermaid
sequenceDiagram
    participant RetroEnv as "RetroEnv (Python)"
    participant Emulator as "Emulator Core"
    participant GameData as "GameData"
    participant AddressSpace as "AddressSpace"
    participant Scenario as "Scenario"
    
    RetroEnv->>Emulator: step()
    Emulator->>Emulator: run() - Execute one frame
    Emulator-->>GameData: Memory updated
    GameData->>GameData: updateRam()
    Note over GameData: Stores previous memory state
    Note over GameData: Clones current memory state
    GameData->>Scenario: update()
    Scenario->>Scenario: Calculate rewards from memory
    Scenario->>Scenario: Check done conditions
    RetroEnv->>RetroEnv: Generate observation from memory
```

The memory update process:
1. Current memory state is captured after each emulator step
2. Previous state is stored for delta calculations
3. Memory values are used to calculate rewards
4. Memory conditions determine if episode is done

Sources: [src/data.cpp:169-172](), [src/data.cpp:848-856]()

## Memory-based Search System

Gym Retro includes a memory search system to discover and track game variables:

```mermaid
graph TD
    subgraph "Search Classes"
        Search["Search Class"]
        TSR["TypedSearchResult"]
    end
    
    subgraph "Search Operations"
        VS["Value Search"]
        DS["Delta Search"]
    end
    
    subgraph "GameData Interface"
        GD["GameData"]
        PyGD["PyGameData"]
    end
    
    GD -->|"manages"| Search
    PyGD -->|"exposes"| Search
    Search -->|"performs"| VS
    Search -->|"performs"| DS
    VS -->|"produces"| TSR
    DS -->|"produces"| TSR
    TSR -->|"defines"| Variable
```

The search system enables:
- Finding memory locations by exact value
- Identifying memory changes between frames
- Filtering by data type
- Converting search results into game variables

Sources: [src/data.cpp:329-376](), [src/retro.cpp:156-217](), [src/retro.cpp:511-515]()

## Memory Management in GameData

The `GameData` class is the central manager of memory access and variables:

```mermaid
classDiagram
    class GameData {
        -AddressSpace m_mem
        -AddressSpace m_cloneMem
        -AddressSpace m_lastMem
        -unordered_map<string, Variable> m_vars
        -unordered_map<string, Search> m_searches
        +updateRam()
        +lookupValue(string) Datum
        +setValue(string, int64_t)
        +setVariable(string, Variable)
        +search(string, int64_t)
    }
    
    GameData --> AddressSpace
    GameData --> Variable
    GameData --> Search
```

GameData responsibilities:
- Maintaining the primary memory address space
- Keeping snapshots of previous memory states
- Managing named variables for game state
- Supporting memory search operations
- Exposing memory to scenario scripts

Sources: [src/data.h:19-89](), [src/data.cpp:169-376]()

## Core Configuration and Memory Setup

When a ROM is loaded, the system configures memory based on the core's specifications:

```mermaid
flowchart TD
    LoadROM["Load ROM"]
    DetectCore["Detect Core"]
    ConfigData["Configure Data"]
    SetupOverlay["Setup Memory Overlay"]
    LoadVars["Load Variable Definitions"]
    
    LoadROM --> DetectCore
    DetectCore --> ConfigData
    ConfigData --> SetupOverlay
    ConfigData --> LoadVars
    
    subgraph "Memory Setup"
        SetupOverlay
        LoadVars
    end
```

The configuration process:
1. ROM extension determines which core to use
2. Core information configures memory layout
3. Memory overlays are set up based on platform requirements
4. Variable definitions are loaded from data.json

Sources: [src/coreinfo.cpp:76-95](), [src/data.cpp:74-111]()

## Memory Management Best Practices

When working with Gym Retro's memory system:

1. Use named variables when possible (defined in data.json)
2. Access memory through the GameData interface rather than directly
3. Understand the data types and endianness of the target platform
4. Use the search system to discover memory locations
5. Be mindful of memory clone/update cycles when calculating deltas

Memory addresses and layouts are platform-specific. The memory management system abstracts these differences to provide a consistent interface across all supported platforms.

Sources: [src/data.cpp:44-241]()

---

# Page: Movie Recording and Playback

# Movie Recording and Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSES.md](LICENSES.md)
- [retro/data/contrib/__init__.py](retro/data/contrib/__init__.py)
- [retro/data/experimental/__init__.py](retro/data/experimental/__init__.py)
- [retro/scripts/playback_movie.py](retro/scripts/playback_movie.py)
- [src/movie-bk2.cpp](src/movie-bk2.cpp)
- [src/movie-bk2.h](src/movie-bk2.h)
- [src/movie.cpp](src/movie.cpp)
- [src/zipfile.cpp](src/zipfile.cpp)
- [src/zipfile.h](src/zipfile.h)

</details>



This document describes the movie recording and playback system in Gym Retro, which allows users to record gameplay actions and replay them later. This system is essential for capturing demonstrations, testing environments, and reproducing specific gaming scenarios. For information about memory access during gameplay, see [Memory Management](#2.3).

## 1. Overview

The movie recording and playback system in Gym Retro is designed to capture player inputs during gameplay and store them in a format that allows perfect reproduction of the gameplay session. The system uses the BK2 file format, which is a ZIP archive containing input logs and emulator state information.

```mermaid
flowchart TD
    subgraph "Movie Recording & Playback System"
        Movie["Movie Abstract Class"]
        MovieBK2["MovieBK2 Implementation"]
        ZipHandler["Zip File Handler"]
        PythonBinding["Python Movie Class"]
        Playback["Playback Tools"]
    end

    PythonBinding --> Movie
    Movie --> MovieBK2
    MovieBK2 --> ZipHandler
    PythonBinding --> Playback
    
    User1["User Recording"] --> PythonBinding
    User2["User Playback"] --> Playback
```

Sources: [src/movie.cpp](), [src/movie-bk2.h](), [src/movie-bk2.cpp](), [retro/scripts/playback_movie.py]()

## 2. Movie File Format

### 2.1 BK2 Format Structure

The BK2 format is a ZIP archive containing several key files that store input data and emulator state. This format makes it possible to perfectly recreate gameplay sessions.

```mermaid
flowchart TD
    subgraph "BK2 File Structure"
        BK2["BK2 File (.bk2)"]
        InputLog["Input Log.txt"]
        Header["Header.txt"]
        CoreBin["Core.bin"]
    end

    BK2 --> InputLog
    BK2 --> Header
    BK2 --> CoreBin

    subgraph "File Contents"
        InputLogContent["Button presses \n per frame"]
        HeaderContent["Game name \n Platform \n Button mapping"]
        CoreContent["Emulator state"]
    end

    InputLog --- InputLogContent
    Header --- HeaderContent
    CoreBin --- CoreContent
```

Sources: [src/movie-bk2.cpp:54-69](), [src/movie-bk2.cpp:171-201]()

### 2.2 File Components

| File | Purpose | Content |
|------|---------|---------|
| Input Log.txt | Records button presses for each frame | Text file with encoded button states |
| Header.txt | Contains metadata about the recording | Game name, platform, author, etc. |
| Core.bin | Stores the initial emulator state | Binary data for restoring emulator state |

Sources: [src/movie-bk2.cpp:71-132]()

## 3. Core Components

### 3.1 C++ Implementation

The movie system is implemented with several C++ classes that handle recording and playback functionality.

```mermaid
classDiagram
    class Movie {
        <<abstract>>
        +load(path) Movie*
        +getKey(key, player) bool
        +setKey(key, set, player) void
        +step() bool
        +close() void
        +getState(state) bool
        +setState(state, size) void
        #m_keys
        #m_players
    }
    
    class MovieBK2 {
        +MovieBK2(Zip)
        +MovieBK2(path, write, players)
        +getGameName() string
        +loadKeymap(platform) void
        +setGameName(name) void
        +writeHeader() void
        +step() bool
        +close() void
        +getState(state) bool
        +setState(state, size) void
        -m_zip
        -m_log
        -m_state
        -m_keymap
        -m_buttonmap
    }
    
    class Zip {
        +Zip(path)
        +open(readwrite) bool
        +close() void
        +openFile(name, write) File*
        -m_path
        -m_zip
        -m_files
    }
    
    class File {
        +readline() string
        +read(buffer, size) ssize_t
        +write(buffer, size) ssize_t
        -close() void
        -m_zip
        -m_file
        -m_buffer
        -m_name
    }
    
    Movie <|-- MovieBK2
    MovieBK2 --> Zip : uses
    Zip --> File : contains
```

Sources: [src/movie.cpp](), [src/movie-bk2.h](), [src/movie-bk2.cpp](), [src/zipfile.h](), [src/zipfile.cpp]()

### 3.2 Key Mappings and Button Handling

The movie system maps controller buttons to character codes for storage in the input log. These mappings are platform-specific.

```mermaid
flowchart LR
    subgraph "Button Mapping"
        ButtonNames["Button Names (e.g., 'A', 'B', 'START')"]
        KeyCodes["Key Codes (e.g., 'A', 'B', 'S')"]
        ButtonIndices["Button Indices (0, 1, 2...)"]
    end
    
    ButtonNames -- "s_keyNames map" --> KeyCodes
    KeyCodes -- "m_keymap" --> ButtonIndices
    ButtonIndices -- "m_buttonmap" --> KeyCodes
```

Sources: [src/movie-bk2.cpp:11-48](), [src/movie-bk2.cpp:140-163]()

## 4. Recording Process

The recording process involves capturing button inputs for each frame and storing them in the BK2 file format.

```mermaid
sequenceDiagram
    participant User
    participant RetroEnv as "RetroEnv (Python)"
    participant MovieClass as "Movie Class"
    participant MovieBK2 as "MovieBK2 Implementation"
    participant ZipFile as "Zip File Handler"
    
    User->>RetroEnv: Create recording movie
    RetroEnv->>MovieClass: Instantiate Movie
    MovieClass->>MovieBK2: Create MovieBK2(path, write=true)
    MovieBK2->>ZipFile: Create Zip archive
    
    loop For each frame
        User->>RetroEnv: Provide action
        RetroEnv->>MovieClass: Set key states
        MovieClass->>MovieBK2: setKey(key, true/false)
        RetroEnv->>MovieClass: step()
        MovieClass->>MovieBK2: step()
        MovieBK2->>ZipFile: Write frame to Input Log.txt
    end
    
    User->>RetroEnv: End recording
    RetroEnv->>MovieClass: close()
    MovieClass->>MovieBK2: close()
    MovieBK2->>MovieBK2: Write header
    MovieBK2->>ZipFile: Write Core.bin with emulator state
    MovieBK2->>ZipFile: Close archive
```

Sources: [src/movie-bk2.cpp:117-135](), [src/movie-bk2.cpp:202-264](), [src/movie-bk2.cpp:266-280]()

## 5. Playback Process

The playback process reads button inputs from the BK2 file and applies them to the emulator to recreate the gameplay session.

```mermaid
flowchart TD
    subgraph "Movie Playback Process"
        LoadMovie["Load Movie File"]
        LoadState["Load Emulator State"]
        ReadInputs["Read Input Frame"]
        ApplyInputs["Apply Inputs to Emulator"]
        Advance["Advance Emulator"]
        CheckEnd["Check for End of Movie"]
    end
    
    LoadMovie --> LoadState
    LoadState --> ReadInputs
    ReadInputs --> ApplyInputs
    ApplyInputs --> Advance
    Advance --> CheckEnd
    CheckEnd -->|Not ended| ReadInputs
    CheckEnd -->|Ended| End["End Playback"]
```

Sources: [retro/scripts/playback_movie.py:16-177](), [retro/scripts/playback_movie.py:180-191]()

## 6. Python Interface

Gym Retro provides a Python interface for recording and playing back movies.

### 6.1 Movie Class

The Python `Movie` class is a wrapper around the C++ implementation, providing methods to create, record, and play back movies.

```mermaid
classDiagram
    class PythonMovie {
        +__init__(path, record=False)
        +get_key(key, player=0) bool
        +set_key(key, value, player=0) void
        +step() bool
        +close() void
        +get_state() bytes
        +set_state(state) void
        +get_game() str
        +players int
    }
```

### 6.2 Playback Script

The `playback_movie.py` script provides a command-line interface for playing back recorded movies, with options for video recording and information extraction.

```mermaid
flowchart LR
    subgraph "Playback Script Functionality"
        LoadMovie["Load Movie File"]
        CreateEmulator["Create Emulator"]
        PlaybackMovie["Play Back Movie"]
        RecordVideo["Record Video Output"]
        SaveInfo["Save Game Information"]
        ExtractActions["Extract Action Sequence"]
    end
    
    LoadMovie --> CreateEmulator
    CreateEmulator --> PlaybackMovie
    PlaybackMovie --> RecordVideo
    PlaybackMovie --> SaveInfo
    PlaybackMovie --> ExtractActions
```

Sources: [retro/scripts/playback_movie.py:233-268]()

## 7. Practical Usage Examples

### 7.1 Recording a Movie

To record a movie from Python:

```python
import retro

# Create environment
env = retro.make('GameName-Platform')

# Start recording
movie = retro.Movie('recording.bk2', record=True)
env.record_movie(movie)

# Play the game
env.reset()
while True:
    # Your gameplay logic
    action = ...  # Get action from human or agent
    obs, reward, done, info = env.step(action)
    if done:
        break

# Close the movie file
env.close_movie()
```

### 7.2 Playing Back a Movie

To play back a recorded movie from the command line:

```bash
python -m retro.scripts.playback_movie recording.bk2
```

With video recording:

```bash
python -m retro.scripts.playback_movie recording.bk2 --no-audio --lossless mp4
```

Sources: [retro/scripts/playback_movie.py:233-268]()

## 8. Technical Details

### 8.1 Frame-by-Frame Operation

The movie system operates on a frame-by-frame basis, with each frame's button state represented in the input log. The format uses characters to represent pressed or unpressed buttons (`.` for unpressed).

Example input log format:
```
|..|..........|
|..|A.........|
|..|AB........|
|..|.B........|
```

Sources: [src/movie-bk2.cpp:202-264]()

### 8.2 State Management

The movie system captures the initial emulator state in the Core.bin file, allowing it to restore the exact state when playback begins. This ensures reproducibility of gameplay sessions.

Sources: [src/movie-bk2.cpp:296-309](), [src/movie-bk2.cpp:282-289]()

## 9. Conclusion

The Movie Recording and Playback system in Gym Retro provides a robust mechanism for capturing and reproducing gameplay sessions. This functionality is essential for training reinforcement learning agents with demonstrations, benchmarking algorithms, and debugging environment interactions.

---

# Page: Game Integration System

# Game Integration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting_started.rst](docs/getting_started.rst)
- [docs/integration.rst](docs/integration.rst)
- [docs/python.rst](docs/python.rst)
- [retro/data/__init__.py](retro/data/__init__.py)
- [retro/examples/__init__.py](retro/examples/__init__.py)
- [retro/examples/brute.py](retro/examples/brute.py)
- [retro/examples/interactive.py](retro/examples/interactive.py)
- [retro/examples/ppo.py](retro/examples/ppo.py)
- [retro/examples/random_agent.py](retro/examples/random_agent.py)
- [retro/scripts/import_path.py](retro/scripts/import_path.py)
- [tests/test_paths.py](tests/test_paths.py)

</details>



The Game Integration System is a core component of the Gym Retro framework that transforms classic video game ROMs into reinforcement learning environments. This system defines how games are configured, how to extract information from game memory, and how to define reward functions and termination conditions. For information about the format of individual integration files, see [Integration Files Format](#3.1).

## Overview

Integrating a game in Gym Retro means taking a video game ROM file and configuring it as a reinforcement learning environment by defining three key elements:

1. A starting state (where the agent begins)
2. A reward function (what guides learning)
3. A done condition (when an episode terminates)

Once properly integrated, the game becomes available as a standard Gym environment that can be used with reinforcement learning algorithms.

```mermaid
flowchart TD
    subgraph "Game Integration System"
        ROMs["ROM Files"]
        StateFiles["State Files (.state)"]
        DataFiles["Variable Definitions (data.json)"]
        ScenarioFiles["Reward/Done Conditions (scenario.json)"]
        MetadataFiles["Metadata (metadata.json)"]
    end
    
    subgraph "Integration Types"
        Stable["STABLE"]
        Experimental["EXPERIMENTAL_ONLY"]
        Contrib["CONTRIB_ONLY"]
        Custom["CUSTOM_ONLY"]
    end
    
    subgraph "Python API"
        MakeFunction["retro.make()"]
        RetroEnv["RetroEnv Class"]
        IntegrationsClass["Integrations Class"]
    end
    
    ROMs --> Stable
    ROMs --> Experimental
    ROMs --> Contrib
    ROMs --> Custom
    
    StateFiles --> Stable
    StateFiles --> Experimental
    StateFiles --> Contrib
    StateFiles --> Custom
    
    DataFiles --> Stable
    DataFiles --> Experimental
    DataFiles --> Contrib
    DataFiles --> Custom
    
    ScenarioFiles --> Stable
    ScenarioFiles --> Experimental
    ScenarioFiles --> Contrib
    ScenarioFiles --> Custom
    
    MetadataFiles --> Stable
    MetadataFiles --> Experimental
    MetadataFiles --> Contrib
    MetadataFiles --> Custom
    
    IntegrationsClass --> Stable
    IntegrationsClass --> Experimental
    IntegrationsClass --> Contrib
    IntegrationsClass --> Custom
    
    MakeFunction --> IntegrationsClass
    IntegrationsClass --> RetroEnv
```

Sources: [docs/integration.rst:1-13](), [retro/data/__init__.py:76-130]()

## Integration Types

Gym Retro organizes game integrations into four categories, implemented as a `Flag` enum in the `Integrations` class:

```mermaid
classDiagram
    class Integrations {
        +STABLE
        +EXPERIMENTAL_ONLY
        +CONTRIB_ONLY
        +CUSTOM_ONLY
        +EXPERIMENTAL
        +CONTRIB
        +CUSTOM
        +ALL
        +DEFAULT
        +paths()
        +add_custom_path(path)
        +clear_custom_paths()
    }
    
    Integrations --> "1" DefaultIntegrations: DEFAULT
    
    class DefaultIntegrations {
        +_init()
        +add(extra)
        +reset()
    }
```

Each integration type represents a different data source:

| Integration Type | Description | Path | Combination |
|-----------------|-------------|------|-------------|
| `STABLE` | Well-tested, reliable integrations | `stable` | Base type |
| `EXPERIMENTAL_ONLY` | Experimental integrations that may be incomplete | `experimental` | Standalone |
| `CONTRIB_ONLY` | Community-contributed integrations | `contrib` | Standalone |
| `CUSTOM_ONLY` | User-defined custom integrations | Custom paths | Standalone |
| `EXPERIMENTAL` | Stable + Experimental | Both paths | `EXPERIMENTAL_ONLY \| STABLE` |
| `CONTRIB` | Stable + Contrib | Both paths | `CONTRIB_ONLY \| STABLE` | 
| `CUSTOM` | Stable + Custom | Both paths | `CUSTOM_ONLY \| STABLE` |
| `ALL` | All integration types | All paths | `STABLE \| EXPERIMENTAL_ONLY \| CONTRIB_ONLY \| CUSTOM_ONLY` |
| `DEFAULT` | Default integration set (initially `STABLE`) | Depends on settings | Controlled by `DefaultIntegrations` |

The `paths` property returns a list of directories to search for game integrations based on the integration type.

Sources: [retro/data/__init__.py:76-130](), [tests/test_paths.py:17-28]()

## Integration Files

A complete game integration consists of several files:

```mermaid
flowchart LR
    subgraph "Game Integration Directory"
        ROM["ROM File (.md, .nes, etc)"]
        SHA["rom.sha - ROM Hash"]
        State["State Files (.state)"]
        Data["data.json - Memory Variables"]
        Scenario["scenario.json - Rewards/Done"]
        Metadata["metadata.json - Default State"]
        Optional["Optional: script.lua"]
    end
    
    ROM -- "verified by" --> SHA
    State -- "referenced by" --> Metadata
    Data -- "used by" --> Scenario
    Metadata -- "points to default" --> State
```

Let's examine each component:

### State Files (.state)

These are emulator save states that capture the game's memory and registers at a specific point. They define where an agent starts playing from when the environment is reset. State files are gzipped emulator-specific save states.

### Memory Variable Definitions (data.json)

This file maps game-related variables to their memory addresses:

```json
{
    "info": {
        "score": {
            "address": 128,
            "type": ">u4"
        }
    }
}
```

The format includes:
- `address`: Memory location where the variable is stored
- `type`: Data type specification with format `<endianness><format><bytes>`
  - Endianness: `<` (little), `>` (big), `><` (middle), etc.
  - Format: `i` (signed), `u` (unsigned), `d` (binary-coded decimal), `n` (low-nybble BCD)
  - Bytes: Number of bytes the value occupies

### Reward and Done Conditions (scenario.json)

This file defines how rewards are calculated and when episodes terminate:

```json
{
    "reward": {
        "variables": {
            "score": {
                "reward": 1
            }
        }
    },
    "done": {
        "variables": {
            "lives": {
                "op": "equal",
                "reference": 0
            }
        }
    }
}
```

The `reward` section specifies how to calculate rewards from memory variables, and the `done` section defines conditions for terminating an episode.

### Metadata (metadata.json)

Contains configuration information, including the default state file to use:

```json
{
    "default_state": "Level1.state"
}
```

### ROM File and Hash

The actual game ROM file (with extension corresponding to the system) and a `rom.sha` file containing the SHA-1 hash for verification.

Sources: [docs/integration.rst:16-58](), [docs/integration.rst:61-92](), [docs/integration.rst:94-127](), [docs/integration.rst:159-176]()

## Integration Management

The integration system is managed through the `Integrations` class and related functionality in the `retro.data` module.

```mermaid
flowchart TD
    subgraph "Data Management"
        IntegrationsClass["Integrations Class"]
        GameDataClass["GameData Class"]
        RetroEmulator["RetroEmulator"]
        path["path() Function"]
        get_file_path["get_file_path() Function"]
        get_romfile_path["get_romfile_path() Function"]
        list_games["list_games() Function"]
    end
    
    IntegrationsClass --> paths["paths Property"]
    IntegrationsClass --> add_custom_path["add_custom_path() Method"]
    IntegrationsClass --> clear_custom_paths["clear_custom_paths() Method"]
    
    path --> get_file_path
    get_file_path --> GameDataClass
    get_romfile_path --> GameDataClass
    
    IntegrationsClass --> list_games
    list_games --> get_file_path
```

### Finding Game Files

The system uses a path resolution mechanism to locate integration files:

1. `path()` establishes the base data directory
2. `get_file_path(game, file, inttype)` locates a specific file for a game
3. `get_romfile_path(game, inttype)` finds the appropriate ROM file
4. `list_games(inttype)` returns all available games for a given integration type
5. `list_states(game, inttype)` returns available states for a game

### Using Custom Integrations

Custom integrations can be added to the system:

```python
import retro
import os

# Add a custom integration path
custom_path = os.path.join(os.path.dirname(__file__), "custom_integrations")
retro.data.Integrations.add_custom_path(custom_path)

# Use a custom integration
env = retro.make("CustomGame-Nes", inttype=retro.data.Integrations.ALL)
```

Custom integration paths are added to the `CUSTOM_PATHS` list in the `Integrations` class, and they are searched when resolving game files with `CUSTOM_ONLY` or `CUSTOM` integration types.

Sources: [retro/data/__init__.py:29-52](), [retro/data/__init__.py:259-312](), [docs/integration.rst:244-282]()

## ROM Management

The system includes utilities for importing and verifying ROMs:

```mermaid
flowchart TD
    subgraph "ROM Management"
        verify_hash["verify_hash() Function"]
        get_known_hashes["get_known_hashes() Function"]
        merge["merge() Function"]
        import_path["import_path Script"]
    end
    
    User["User's ROM Files"] --> import_path
    import_path --> groom_rom["groom_rom() Function"]
    groom_rom --> HashCheck["SHA-1 Hash Verification"]
    HashCheck --> KnownHash{Known Hash?}
    KnownHash -- Yes --> CopyROM["Copy to Integration Directory"]
    KnownHash -- No --> Skip["Skip ROM"]
    
    verify_hash --> HashCheck
```

### ROM Import Process

1. User provides ROMs via `retro.import` or `import_path.py`
2. The system reads each ROM file and computes its SHA-1 hash
3. If the hash matches a known game (from `rom.sha` files), the ROM is copied to the appropriate integration directory
4. System-specific processing is applied (e.g., handling Super Magic Drive headers for Genesis ROMs)

### Supported ROM Types

Each system has a unique file extension:

| System | Extension | Full Name |
|--------|-----------|-----------|
| Sega Genesis | `.md` | Sega Genesis/Mega Drive |
| Super Nintendo | `.sfc` | Super Nintendo Entertainment System |
| Nintendo | `.nes` | Nintendo Entertainment System |
| Atari 2600 | `.a26` | Atari 2600 |
| Game Boy | `.gb` | Nintendo Game Boy |
| Game Boy Advance | `.gba` | Nintendo Game Boy Advance |
| Game Boy Color | `.gbc` | Nintendo Game Boy Color |
| Game Gear | `.gg` | Sega Game Gear |
| TurboGrafx-16 | `.pce` | NEC TurboGrafx-16/PC Engine |
| Master System | `.sms` | Sega Master System |

Sources: [docs/integration.rst:159-176](), [retro/data/__init__.py:333-367](), [retro/scripts/import_path.py:1-58]()

## Creating Game Integrations

To integrate a new game into Gym Retro, you need to define the three key components: starting state, reward function, and done condition.

### Integration Process

1. **Create or locate a starting state**:
   - Use the Integration UI to play the game to a suitable starting point
   - Save a state file at that point (e.g., `Level1.state`)

2. **Define memory variables in data.json**:
   - Identify important game variables (score, lives, health, etc.)
   - Determine their memory addresses and types
   - Create a `data.json` file with these variables

3. **Create reward and done conditions in scenario.json**:
   - Define how rewards are calculated from variables
   - Set conditions for when episodes should terminate
   - Create a `scenario.json` file with these definitions

4. **Add metadata.json**:
   - Specify the default state file
   - Add any other configuration information

5. **Verify ROM hash**:
   - Create a `rom.sha` file with the SHA-1 hash of the ROM

### Tips for Finding Variables

- Look for patterns in memory to find related variables
- Score digits may be stored individually
- Check for uncommon variable lengths (3, 5 bytes)
- Some games store simplified versions of scores (e.g., without trailing zeros)
- Game over conditions are often binary flags (0/1)
- Test by modifying memory values and observing effects in-game

Sources: [docs/integration.rst:178-207](), [docs/integration.rst:208-234]()

## Integration UI

The Integration UI is a graphical tool that helps with finding variables and testing reward functions.

```mermaid
flowchart TD
    subgraph "Integration UI"
        LoadROM["Load ROM (Cmd-Shift-O)"]
        PlayGame["Play Game to Starting Point"]
        PauseGame["Pause Game (Cmd-P)"]
        SaveState["Save State (Cmd-S)"]
        SearchMemory["Search Memory for Variables"]
        DefineReward["Define Reward Function"]
        TestReward["Test Reward Function"]
    end
    
    LoadROM --> PlayGame
    PlayGame --> PauseGame
    PauseGame --> SaveState
    SaveState --> SearchMemory
    SearchMemory --> DefineReward
    DefineReward --> TestReward
```

### Integration Steps Using the UI

1. Open the Integration UI
2. Load a new game (Cmd-Shift-O)
3. Play to the first playable moment
4. Pause the game (Cmd-P)
5. Save the state (Cmd-S) with a descriptive name
6. Use the memory search to find variables:
   - Search for values that match what you see on screen
   - Watch how values change as you play
   - Test by modifying values
7. Define data.json with identified variables
8. Create scenario.json with reward and done conditions
9. Test the integration by playing and observing rewards

The Integration UI also displays the "Scenario Information" panel showing rewards and cumulative values, which helps verify that your reward function works correctly.

Sources: [docs/integration.rst:129-156](), [docs/integration.rst:139-149]()

## Using the Integration System in Python

Once you've created or imported game integrations, you can use them in your Python code:

```python
import retro

# Use a stable integration
env = retro.make('Airstriker-Genesis')

# Use a specific state
env = retro.make('Airstriker-Genesis', state='Level1')

# Use a specific scenario
env = retro.make('Airstriker-Genesis', scenario='custom')

# Use a custom integration
retro.data.Integrations.add_custom_path('./custom_integrations')
env = retro.make('CustomGame-Genesis', inttype=retro.data.Integrations.CUSTOM)

# List available games
games = retro.data.list_games(inttype=retro.data.Integrations.ALL)

# List states for a game
states = retro.data.list_states('Airstriker-Genesis')
```

The integration system is utilized by other components of Gym Retro, such as the examples provided in the repository:

- `brute.py`: A deterministic agent that exploits the predictability of environments
- `interactive.py`: Allows keyboard control of games
- `random_agent.py`: A simple agent that takes random actions
- `ppo.py`: Uses Proximal Policy Optimization for reinforcement learning

Sources: [retro/examples/brute.py:186-215](), [retro/examples/interactive.py:202-214](), [retro/examples/random_agent.py:13-16](), [retro/examples/ppo.py:14-23]()

## Common Issues and Troubleshooting

When creating game integrations, you might encounter these common issues:

1. **Incorrect variable types**: Using the wrong type in `data.json` can cause unexpected behavior
2. **Inaccurate done conditions**: Make sure the done condition correctly identifies game-over states
3. **Reward discrepancies**: Verify that the reward calculation matches what's displayed in-game
4. **ROM hash verification failures**: Ensure ROMs match expected hashes in `rom.sha`
5. **Missing paths**: Check that integration files are in the correct directories

To resolve these issues:
- Test variables by modifying memory and observing effects
- Verify done conditions across multiple game endings
- Check reward calculations with the Integration UI
- Use `verify_hash()` to check ROM integrity
- Use `get_file_path()` to debug path resolution

Sources: [docs/integration.rst:235-243]()

---

# Page: Integration Files Format

# Integration Files Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integration.rst](docs/integration.rst)
- [docs/python.rst](docs/python.rst)
- [retro/data/experimental/BarbieGameGirl-GameBoy/Level1.state](retro/data/experimental/BarbieGameGirl-GameBoy/Level1.state)
- [retro/data/experimental/BarbieGameGirl-GameBoy/data.json](retro/data/experimental/BarbieGameGirl-GameBoy/data.json)
- [retro/data/experimental/BarbieGameGirl-GameBoy/metadata.json](retro/data/experimental/BarbieGameGirl-GameBoy/metadata.json)
- [retro/data/experimental/BarbieGameGirl-GameBoy/notes.txt](retro/data/experimental/BarbieGameGirl-GameBoy/notes.txt)
- [retro/data/experimental/BarbieGameGirl-GameBoy/rom.sha](retro/data/experimental/BarbieGameGirl-GameBoy/rom.sha)
- [retro/data/experimental/BarbieGameGirl-GameBoy/scenario.json](retro/data/experimental/BarbieGameGirl-GameBoy/scenario.json)
- [retro/examples/__init__.py](retro/examples/__init__.py)
- [retro/examples/brute.py](retro/examples/brute.py)
- [retro/examples/interactive.py](retro/examples/interactive.py)
- [retro/examples/ppo.py](retro/examples/ppo.py)
- [retro/examples/random_agent.py](retro/examples/random_agent.py)
- [retro/testing/tools.py](retro/testing/tools.py)
- [tests/data/test_integration.py](tests/data/test_integration.py)
- [tests/data/test_roms.py](tests/data/test_roms.py)

</details>



This page documents the format of the integration files used in Gym Retro to transform video game ROMs into reinforcement learning environments. Integration files define how a game's internal state is mapped to reinforcement learning components, including variable addresses, reward functions, and done conditions. For information about the integration process itself, see [Game Integration System](#3).

## Overview

A game integration in Gym Retro consists of several files that work together to create a complete reinforcement learning environment:

```mermaid
graph TD
    subgraph "Integration Files"
        data["data.json<br>Variable Definitions"]
        scenario["scenario.json<br>Reward & Done Conditions"]
        metadata["metadata.json<br>Default State & Info"]
        states[".state Files<br>Save States"]
        romsha["rom.sha<br>ROM Hash"]
        lua["script.lua<br>(Optional)"]
    end
    
    RetroEnv["retro.RetroEnv"] --> data
    RetroEnv --> scenario
    RetroEnv --> metadata
    RetroEnv --> states
    data --> variables["Game Variables<br>(score, lives, etc.)"]
    scenario --> rewards["Reward Function"]
    scenario --> done["Done Condition"]
    metadata --> default["Default State"]
    romsha --> verification["ROM Verification"]
    lua --> custom["Custom Reward/Done Logic"]
```

Sources: [docs/integration.rst:6-16](), [docs/integration.rst:59-74]()

## Integration File Formats

### data.json

The `data.json` file defines memory locations of game variables that can be accessed by the Gym environment. This file maps variable names to their memory addresses and data types.

Format:
```json
{
  "info": {
    "variable_name": {
      "address": memory_address,
      "type": data_type
    },
    ...
  }
}
```

Example:
```json
{
  "info": {
    "score": {
      "address": 128,
      "type": ">u4"
    }
  }
}
```

The `address` field specifies the location in the game's memory where the variable is stored. The `type` field describes the format of the data (see Type Format section below).

Sources: [docs/integration.rst:69-90]()

### scenario.json

The `scenario.json` file defines the reward function and done condition for the environment using the variables defined in `data.json`.

Format:
```json
{
  "reward": {
    "variables": {
      "variable_name": {
        "reward": coefficient_for_positive,
        "penalty": coefficient_for_negative,
        "op": operation,
        "measurement": measurement_type,
        "reference": reference_value
      },
      ...
    },
    "time": {
      "reward": value_per_step,
      "penalty": value_per_step
    }
  },
  "done": {
    "condition": "any|all",
    "variables": {
      "variable_name": {
        "op": operation,
        "measurement": measurement_type,
        "reference": reference_value
      },
      ...
    }
  }
}
```

The `reward` section defines how to calculate the reward for each step:
- `variables`: Specifies the variables to use in reward calculation
- `reward`: Coefficient applied to positive changes in the variable
- `penalty`: Coefficient applied to negative changes in the variable
- `time`: Rewards or penalties applied on each time step

The `done` section defines when an episode is considered complete:
- `condition`: How to combine multiple conditions (`any` or `all`)
- `variables`: Which variables to check for done conditions
- `op`: The operation to apply to each variable (e.g., "equal", "less-than")

Sources: [docs/integration.rst:94-126](), [docs/integration.rst:367-389]()

### metadata.json

The `metadata.json` file defines the default starting state if no state is specified by the user, as well as metadata about the game and previous training runs.

Format:
```json
{
  "default_state": state_name,
  "states": {
    "state_name": {
      "runs": [
        {
          "name": run_name,
          "agent": agent_name,
          "hyperparameters": {
            "timesteps": timesteps,
            "time_limit": time_limit
          },
          "rewards": {
            "mean": mean_reward,
            "first_10_mean": first_10_mean,
            "final_10_mean": final_10_mean,
            "median": median_reward,
            "max": max_reward
          },
          "tags": [
            tag1,
            tag2
          ]
        }
      ]
    }
  },
  "whitelist": {
    "file_name": [
      "warning_1",
      "warning_2"
    ]
  }
}
```

The `default_state` field indicates which `.state` file to use by default. The `states` section contains metadata about each state, including performance statistics from previous runs.

Sources: [docs/integration.rst:40-45]()

### State Files (.state)

State files (with `.state` extension) are savestate files that capture the entire state of the game emulator at a specific point. These files allow the environment to start from specific game moments, such as the beginning of a level. They are specific to the emulator but are gzipped in Gym Retro.

```mermaid
flowchart LR
    subgraph "State File Creation"
        direction LR
        IntegrationUI["Integration UI"] -->|"Play Game"| GameplayPoint["Interesting Starting Point"] 
        GameplayPoint -->|"Save State"| StateFile["Level1.state"]
    end
    
    subgraph "State File Usage"
        direction LR
        RetroEnv["retro.RetroEnv"] -->|"env.reset()"| LoadState["Load State File"]
        LoadState -->|"Restore Emulator State"| GameState["Game Running at Saved Point"]
    end
```

Sources: [docs/integration.rst:21-24](), [docs/integration.rst:64-67]()

### rom.sha

The `rom.sha` file contains the SHA1 hash of the ROM file. This is used for verification to ensure the correct ROM is being used with the integration files.

Example:
```
6660e4457a1de3de1947a90c5ea9ff012d50336e
```

Sources: [docs/integration.rst:52-57]()

### script.lua (Optional)

For more complex reward functions or done conditions, a Lua script can be used. This is typically needed when the score spans multiple frames or requires special handling.

Sources: [docs/integration.rst:212-215]()

## Type Format in data.json

The `type` field in `data.json` defines how data is stored in memory and consists of three parts:

```
[endianness][format][bytes]
```

1. **Endianness**:
   - `<`: Little endian
   - `>`: Big endian
   - `><`: Middle (big outside/little inside)
   - `<>`: Middle (little outside/big inside)
   - `=`: Native (little on most computers)
   - `|`: Don't care (for single-byte values)

2. **Format**:
   - `i`: Signed integer
   - `u`: Unsigned integer
   - `d`: Binary-coded Decimal
   - `n`: Low-nybble Binary-coded Decimal

3. **Bytes**: Number of bytes the value occupies (1-8, or non-power of two)

Examples:
- `|u1`: Single unsigned byte
- `>u4`: Big endian 4-byte unsigned integer
- `<i2`: Little endian 2-byte signed integer
- `>d2`: Big endian 2-byte binary-coded decimal

```mermaid
flowchart TB
    subgraph "Type Format Examples"
        direction TB
        ByteOrder["Byte Order"] --> Endianness
        DataFormat["Data Format"] --> Format
        Size["Size in Bytes"] --> ByteCount
        
        subgraph "Endianness"
            direction LR
            LittleE["|<"] --- BigE["|>"] --- MiddleE["|><|<>"]
        end
        
        subgraph "Format"
            direction LR
            Signed["i: Signed"] --- Unsigned["u: Unsigned"] --- BCD["d: BCD"] --- NybbleBCD["n: Nybble BCD"]
        end
        
        subgraph "ByteCount"
            direction LR
            OneByte["1"] --- TwoBytes["2"] --- FourBytes["4"] --- OtherBytes["3,5,6,7,8"]
        end
    end
```

Sources: [docs/integration.rst:285-364]()

## Operations in scenario.json

The `op` field in `scenario.json` specifies how to evaluate variables:

| Operation | Description |
|-----------|-------------|
| `nonzero` | Returns 1 if value ≠ 0, otherwise 0 |
| `zero` | Returns 1 if value = 0, otherwise 0 |
| `positive` | Returns 1 if value > 0, otherwise 0 |
| `negative` | Returns 1 if value < 0, otherwise 0 |
| `sign` | Returns 1 if value > 0, -1 if value < 0, otherwise 0 |
| `equal` | Returns 1 if value = reference, otherwise 0 |
| `not-equal` | Returns 1 if value ≠ reference, otherwise 0 |
| `less-than` | Returns 1 if value < reference, otherwise 0 |
| `greater-than` | Returns 1 if value > reference, otherwise 0 |
| `less-or-equal` | Returns 1 if value ≤ reference, otherwise 0 |
| `greater-or-equal` | Returns 1 if value ≥ reference, otherwise 0 |

The `measurement` field specifies how to extract the value:
- `absolute`: Use the current value (default for done)
- `delta`: Use the difference between current and previous value (default for reward)

Sources: [docs/integration.rst:367-389]()

## Integration Flow

The following diagram shows how the integration files are used during environment creation and execution:

```mermaid
flowchart TD
    subgraph "Environment Creation"
        MakeFunc["retro.make()"] -->|"Load Game"| LoadROM["Load ROM"]
        MakeFunc -->|"Load Integration"| LoadFiles["Load Integration Files"]
        LoadFiles --> LoadData["Load data.json"]
        LoadFiles --> LoadScenario["Load scenario.json"]
        LoadFiles --> LoadMetadata["Load metadata.json"]
        LoadMetadata -->|"Get Default State"| LoadState["Load .state File"]
    end
    
    subgraph "Environment Execution"
        StepFunc["env.step(action)"] --> ExecuteAction["Execute Action in Emulator"]
        ExecuteAction --> ReadMemory["Read Memory Addresses"]
        ReadMemory -->|"Using data.json"| ExtractVars["Extract Variable Values"]
        ExtractVars -->|"Using scenario.json"| CalcReward["Calculate Reward"]
        ExtractVars -->|"Using scenario.json"| CheckDone["Check Done Condition"]
        CalcReward --> ReturnStep["Return (obs, reward, done, info)"]
        CheckDone --> ReturnStep
    end
```

Sources: [docs/integration.rst:6-16](), [retro/examples/brute.py:127-141](), [retro/examples/interactive.py:117-145]()

## Example Integration

Here's a complete example of a game integration for BarbieGameGirl-GameBoy:

### data.json
```json
{
  "info": {
    "lives": {
      "address": 56724,
      "type": "|u1"
    },
    "score0": {
      "address": 56716,
      "type": "|u1"
    },
    "score1": {
      "address": 56715,
      "type": "|u1"
    },
    "score2": {
      "address": 56714,
      "type": "|u1"
    },
    "score3": {
      "address": 56713,
      "type": "|u1"
    },
    "score4": {
      "address": 56712,
      "type": "|u1"
    },
    "score5": {
      "address": 56711,
      "type": "|u1"
    },
    "score6": {
      "address": 56710,
      "type": "|u1"
    }
  }
}
```

### scenario.json
```json
{
  "done": {
    "variables": {
      "lives": {
        "op": "equal",
        "reference": 1
      }
    }
  },
  "reward": {
    "variables": {
      "score0": {
        "penalty": 1.0,
        "reward": 1.0
      },
      "score1": {
        "penalty": 10.0,
        "reward": 10.0
      },
      "score2": {
        "penalty": 100.0,
        "reward": 100.0
      },
      "score3": {
        "penalty": 1000.0,
        "reward": 1000.0
      },
      "score4": {
        "penalty": 10000.0,
        "reward": 10000.0
      },
      "score5": {
        "penalty": 100000.0,
        "reward": 100000.0
      },
      "score6": {
        "penalty": 1000000.0,
        "reward": 1000000.0
      }
    }
  }
}
```

In this example:
- The game's score is split across 7 different memory addresses (common in older games)
- Each score digit has a different weight in the reward function (1, 10, 100, etc.)
- The done condition is triggered when lives equals 1 (game ends when no lives remain)

Sources: [retro/data/experimental/BarbieGameGirl-GameBoy/data.json](), [retro/data/experimental/BarbieGameGirl-GameBoy/scenario.json]()

## Common Patterns and Tips

### Score Variables
- Games often store score digits in separate memory locations
- Sometimes the score doesn't include trailing zeros (multiply by appropriate factor)
- Some games use binary-coded decimal format (use `d` type)
- Score might update across multiple frames (may need Lua script)

### Lives and Health
- Common done condition is when lives reach 0 (or sometimes -1)
- Some games represent health symbolically rather than numerically
- For unsigned variables, negative operations aren't valid

### Finding Variables
1. Look for memory addresses that change when game events occur
2. Related variables are often stored close together
3. Verify by changing values in memory and observing effects
4. Check if the variable is a copy (modifying it doesn't affect the game)

### Common Errors
- Wrong data type for variables
- Incorrect done condition that doesn't detect all game-over scenarios
- Reward function that doesn't match the displayed score
- Exploitable reward mechanics

Sources: [docs/integration.rst:208-242]()

## Using Custom Integrations

To use a custom integration, place it in a folder called `custom_integrations` and use the `add_custom_path` function:

```python
import retro
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

def main():
    retro.data.Integrations.add_custom_path(
        os.path.join(SCRIPT_DIR, "custom_integrations")
    )
    env = retro.make("YourGame-System", inttype=retro.data.Integrations.ALL)
    # Use the environment...

if __name__ == "__main__":
    main()
```

Integration directories should follow the naming convention `GameName-System` where `System` corresponds to the ROM extension (e.g., `-Genesis`, `-Nes`, `-GameBoy`).

Sources: [docs/integration.rst:244-281]()

## Verification Process

Gym Retro includes tools to verify integration files for correctness and consistency:

- Checking that required files exist (data.json, scenario.json, etc.)
- Validating data types in data.json 
- Validating operations in scenario.json
- Verifying ROM hashes
- Checking for hash collisions

These tools help maintain the quality and reliability of game integrations.

Sources: [retro/testing/tools.py:10-265](), [tests/data/test_integration.py:1-22]()

---

# Page: Reward Functions and Scenarios

# Reward Functions and Scenarios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retro/data/stable/AeroStar-GameBoy/scenario.json](retro/data/stable/AeroStar-GameBoy/scenario.json)
- [retro/data/stable/ChaseHQII-Genesis/scenario.json](retro/data/stable/ChaseHQII-Genesis/scenario.json)
- [retro/data/stable/ChaseHQII-Genesis/script.lua](retro/data/stable/ChaseHQII-Genesis/script.lua)
- [retro/data/stable/Skiing-Atari2600/Start.state](retro/data/stable/Skiing-Atari2600/Start.state)
- [retro/data/stable/Skiing-Atari2600/scenario.json](retro/data/stable/Skiing-Atari2600/scenario.json)
- [retro/data/stable/SonicAndKnuckles3-Genesis/script.lua](retro/data/stable/SonicAndKnuckles3-Genesis/script.lua)
- [retro/data/stable/SonicAndKnuckles3-Genesis/xpos.json](retro/data/stable/SonicAndKnuckles3-Genesis/xpos.json)
- [retro/data/stable/SonicTheHedgehog-Genesis/script.lua](retro/data/stable/SonicTheHedgehog-Genesis/script.lua)
- [retro/data/stable/SonicTheHedgehog-Genesis/xpos.json](retro/data/stable/SonicTheHedgehog-Genesis/xpos.json)
- [retro/data/stable/SonicTheHedgehog2-Genesis/script.lua](retro/data/stable/SonicTheHedgehog2-Genesis/script.lua)
- [retro/data/stable/SonicTheHedgehog2-Genesis/xpos.json](retro/data/stable/SonicTheHedgehog2-Genesis/xpos.json)

</details>



This page documents the reward function and scenario system in Gym Retro, which defines how reinforcement learning agents receive rewards and when episodes terminate. These configurations are crucial for turning classic games into effective reinforcement learning environments.

For information about the format of integration files, see [Integration Files Format](#3.1). For details on using Lua scripts for more complex reward systems, see [Lua Scripting System](#3.3).

## Scenario Configuration Overview

In Gym Retro, a scenario defines how a game becomes a reinforcement learning environment by specifying:

1. **Reward functions** - How the agent is rewarded or penalized
2. **Termination conditions** - When an episode ends
3. **Action space** - Valid actions the agent can take
4. **Initial state** - Starting point for the agent

```mermaid
flowchart TB
    subgraph "Scenario Configuration"
        ScenarioJson["scenario.json"]
        LuaScript["script.lua (optional)"]
        StateFile["Initial State (.state)"]
    end
    
    subgraph "Core Components"
        RewardFn["Reward Functions"]
        DoneCond["Termination Conditions"]
        ActionSpace["Action Space Definition"]
    end
    
    subgraph "RetroEnv Runtime"
        StepFn["step() function"]
        CalcReward["Calculate Rewards"]
        CheckDone["Check Termination"]
        ApplyAction["Apply Actions"]
    end
    
    ScenarioJson --> RewardFn
    ScenarioJson --> DoneCond
    ScenarioJson --> ActionSpace
    LuaScript --> RewardFn
    LuaScript --> DoneCond
    StateFile --> InitState["Initial State"]
    
    RewardFn --> CalcReward
    DoneCond --> CheckDone
    ActionSpace --> ApplyAction
    InitState --> StepFn
    
    class ScenarioJson,RewardFn,DoneCond emphasis
```

Sources: [retro/data/stable/Skiing-Atari2600/scenario.json](), [retro/data/stable/ChaseHQII-Genesis/scenario.json](), [retro/data/stable/AeroStar-GameBoy/scenario.json]()

## Scenario.json Structure

A scenario is primarily defined in a `scenario.json` file, which contains the following main sections:

```mermaid
classDiagram
    class ScenarioJSON {
        done: DoneCondition
        reward: RewardFunction
        actions: ActionSpace
        crop: CropSettings
        scripts: ScriptPaths
    }
    
    class DoneCondition {
        variables: VariableConditions
        script: LuaScriptReference
    }
    
    class RewardFunction {
        variables: VariableRewards
        script: LuaScriptReference
    }
    
    class VariableConditions {
        variableName: Condition
    }
    
    class Condition {
        op: "zero"|"equal"|"negative"|"positive"
        reference: Value
        measurement: "delta"|"absolute"
    }
    
    class VariableRewards {
        variableName: RewardConfig
    }
    
    class RewardConfig {
        reward: Value
        penalty: Value
        measurement: "delta"|"absolute"
    }
    
    ScenarioJSON --> DoneCondition
    ScenarioJSON --> RewardFunction
    DoneCondition --> VariableConditions
    RewardFunction --> VariableRewards
```

Sources: [retro/data/stable/Skiing-Atari2600/scenario.json](), [retro/data/stable/ChaseHQII-Genesis/scenario.json]()

### Example Scenario.json

Here's an annotated example of a scenario.json file:

```json
{
  "done": {
    "variables": {
      "lives": {         // Game variable to check
        "op": "equal"    // Operation to determine termination
      }
    }
  },
  "reward": {
    "variables": {
      "score": {         // Game variable for reward
        "reward": 1.0    // Reward scaling factor
      }
    }
  },
  "actions": [           // Valid action combinations
    [[], ["UP"], ["DOWN"]],
    [[], ["LEFT"], ["RIGHT"]],
    [[]]
  ]
}
```

Sources: [retro/data/stable/AeroStar-GameBoy/scenario.json](), [retro/data/stable/Skiing-Atari2600/scenario.json]()

## Reward Functions

Reward functions determine how the agent is rewarded or penalized for its actions. Gym Retro supports two types of reward functions:

### 1. Variable-based Rewards

Variable-based rewards use game memory variables (defined in data.json) to calculate rewards directly:

```mermaid
flowchart LR
    subgraph "Memory Variables"
        Score["score"]
        Lives["lives"]
        Time["time"]
        Position["position_x"]
    end
    
    subgraph "Reward Configuration"
        ScoreReward["score: reward=1.0"]
        TimeReward["time: penalty=-1.0"]
    end
    
    subgraph "RetroEnv"
        Memory["Memory Access"]
        RewardCalc["Reward Calculation"]
    end
    
    Score --> ScoreReward
    Time --> TimeReward
    ScoreReward --> RewardCalc
    TimeReward --> RewardCalc
    Memory --> Score
    Memory --> Time
    
    RewardCalc --> TotalReward[/"Agent Reward"/]
    
    class Memory,RewardCalc emphasis
```

Sources: [retro/data/stable/Skiing-Atari2600/scenario.json](), [retro/data/stable/AeroStar-GameBoy/scenario.json]()

#### Variable Reward Configuration

Variable rewards are defined in the `reward.variables` section of scenario.json:

```json
"reward": {
  "variables": {
    "score": {
      "reward": 1.0      // Positive reward scaling
    },
    "time": {
      "penalty": -1.0    // Negative reward (penalty) scaling
    }
  }
}
```

Each variable can have the following properties:

| Property | Description | Default |
|----------|-------------|---------|
| `reward` | Scaling factor for positive changes | 1.0 |
| `penalty` | Scaling factor for negative changes | Same as reward |
| `measurement` | How changes are measured: "delta" or "absolute" | "delta" |

Sources: [retro/data/stable/Skiing-Atari2600/scenario.json]()

### 2. Script-based Rewards

For more complex reward functions, Lua scripts can be used:

```mermaid
flowchart TB
    subgraph "Scenario Configuration"
        ScenarioJson["scenario.json"]
        RewardScript["reward: script=lua:function_name"]
        ScriptPath["scripts: [script.lua]"]
    end
    
    subgraph "Script Implementation"
        LuaFile["script.lua"]
        LuaFunction["reward_function()"]
        GameData["data table (game variables)"]
    end
    
    subgraph "RetroEnv"
        Memory["Memory Access"]
        ScriptExec["Script Execution"]
        RewardCalc["Reward Calculation"]
    end
    
    ScenarioJson --> RewardScript
    ScenarioJson --> ScriptPath
    ScriptPath --> LuaFile
    RewardScript --> LuaFunction
    Memory --> GameData
    LuaFunction --> ScriptExec
    GameData --> LuaFunction
    ScriptExec --> RewardCalc
    
    RewardCalc --> TotalReward[/"Agent Reward"/]
    
    class ScriptExec,RewardCalc,LuaFunction emphasis
```

Sources: [retro/data/stable/ChaseHQII-Genesis/scenario.json](), [retro/data/stable/ChaseHQII-Genesis/script.lua]()

#### Script-based Reward Example

Using a script allows for more complex reward calculations:

```json
// scenario.json
{
  "reward": {
    "script": "lua:correct_score"
  },
  "scripts": [
    "script.lua"
  ]
}
```

```lua
-- script.lua
previous_score = 0

function correct_score()
  if data.score > previous_score then
    local delta = data.score - previous_score
    previous_score = data.score
    return delta
  else
    return 0
  end
end
```

Sources: [retro/data/stable/ChaseHQII-Genesis/scenario.json](), [retro/data/stable/ChaseHQII-Genesis/script.lua]()

## Termination Conditions

Termination conditions (done conditions) determine when an episode should end. Similar to rewards, they can be variable-based or script-based.

### 1. Variable-based Termination

Variable-based termination uses game memory variables with specific operations:

```mermaid
flowchart LR
    subgraph "Memory Variables"
        Lives["lives"]
        GameOver["game_over"]
        Time["time"]
    end
    
    subgraph "Done Configuration"
        LivesZero["lives: op=zero"]
        GameOverEqual["game_over: op=equal, reference=1"]
    end
    
    subgraph "RetroEnv"
        Memory["Memory Access"]
        DoneCheck["Done Condition Check"]
    end
    
    Lives --> LivesZero
    GameOver --> GameOverEqual
    LivesZero --> DoneCheck
    GameOverEqual --> DoneCheck
    Memory --> Lives
    Memory --> GameOver
    
    DoneCheck --> EpisodeEnd[/"Episode Termination"/]
    
    class Memory,DoneCheck emphasis
```

Sources: [retro/data/stable/Skiing-Atari2600/scenario.json](), [retro/data/stable/AeroStar-GameBoy/scenario.json]()

#### Variable Termination Configuration

Termination conditions are defined in the `done.variables` section:

```json
"done": {
  "variables": {
    "lives": {
      "op": "zero"        // Terminate when lives=0
    },
    "end": {
      "op": "equal",      // Terminate when end equals -1
      "reference": -1
    }
  }
}
```

Available operations include:

| Operation | Description |
|-----------|-------------|
| `zero` | True when variable equals 0 |
| `equal` | True when variable equals reference value |
| `negative` | True when variable is negative |
| `positive` | True when variable is positive |

Sources: [retro/data/stable/Skiing-Atari2600/scenario.json](), [retro/data/stable/AeroStar-GameBoy/scenario.json]()

### 2. Script-based Termination

For complex termination logic, Lua scripts can be used:

```json
// scenario.json
{
  "done": {
    "script": "lua:xpos_done"
  },
  "scripts": [
    "script.lua"
  ]
}
```

```lua
-- script.lua
function xpos_done()
  if data.lives < data.prev_lives then
    return true
  end
  data.prev_lives = data.lives
  
  if scenario.frame >= frame_limit then
    return true
  end
  
  return data.x > level_max_x[level_key()]
end
```

Sources: [retro/data/stable/SonicTheHedgehog-Genesis/xpos.json](), [retro/data/stable/SonicTheHedgehog-Genesis/script.lua]()

## Action Space Configuration

The actions section of scenario.json defines what actions the agent can take:

```json
"actions": [
  [[], ["UP"], ["DOWN"]],
  [[], ["LEFT"], ["RIGHT"]],
  [[]]
]
```

This example defines a discrete action space with:
- First button: None, UP, or DOWN (3 options)
- Second button: None, LEFT, or RIGHT (3 options)
- Third button: None (1 option)

This creates a total of 3×3×1 = 9 possible actions.

Sources: [retro/data/stable/Skiing-Atari2600/scenario.json]()

## Advanced Reward Examples

### 1. Time-based Penalties (Skiing)

In skiing, the goal is to finish as quickly as possible, so the reward decreases with time:

```json
"reward": {
  "variables": {
    "centiseconds": {
      "penalty": -1.0,
      "reward": -1.0
    },
    "minutes": {
      "reward": -6000.0
    }
  }
}
```

This rewards faster completion by penalizing time spent playing.

Sources: [retro/data/stable/Skiing-Atari2600/scenario.json]()

### 2. Progress Tracking (Sonic)

For platformers like Sonic, a common reward is based on forward progress:

```mermaid
flowchart TD
    subgraph "Sonic Progress Calculation"
        LoadLevel["Load Level Max X Values"]
        TrackPos["Track Current X Position"]
        CalcProgress["Calculate Progress Ratio"]
        RewardDelta["Reward Based on Progress Delta"]
    end
    
    subgraph "Termination Conditions"
        CheckLives["Check Lives"]
        CheckTimeLimit["Check Time Limit"]
        CheckGoal["Check Goal Reached"]
    end
    
    LoadLevel --> TrackPos
    TrackPos --> CalcProgress
    CalcProgress --> RewardDelta
    RewardDelta --> Reward[/"Agent Reward"/]
    
    CheckLives --> Done[/"Episode Termination"/]
    CheckTimeLimit --> Done
    CheckGoal --> Done
    
    class CalcProgress,RewardDelta emphasis
```

This is implemented in Lua scripts for Sonic games:

```lua
function calc_progress(data)
    if data.offset_x == nil then
        data.offset_x = -data.x
        end_x = level_max_x[level_key()] - data.x
    end

    local cur_x = clip(data.x + data.offset_x, 0, end_x)
    return cur_x / end_x
end

function contest_reward()
    local progress = calc_progress(data)
    local reward = (progress - data.prev_progress) * 9000
    data.prev_progress = progress
    
    -- bonus for beating level quickly
    if progress >= 1 then
        reward = reward + (1 - clip(scenario.frame / frame_limit, 0, 1)) * 1000
    end
    return reward
end
```

Sources: [retro/data/stable/SonicTheHedgehog-Genesis/script.lua](), [retro/data/stable/SonicTheHedgehog2-Genesis/script.lua]()

## Integration with RetroEnv

The RetroEnv class uses the scenario configuration to set up the environment and calculate rewards during each step:

```mermaid
sequenceDiagram
    participant Agent
    participant RetroEnv
    participant Scenario as "Scenario Configuration"
    participant Memory as "Game Memory"
    participant Emulator
    
    Agent->>RetroEnv: step(action)
    RetroEnv->>Emulator: Apply action
    Emulator->>Emulator: Run emulation step
    Emulator->>Memory: Update game state
    RetroEnv->>Memory: Read variables
    
    alt Variable-based reward
        RetroEnv->>Scenario: Get reward variables
        Scenario->>RetroEnv: Variable definitions
        RetroEnv->>Memory: Read reward variables
        RetroEnv->>RetroEnv: Calculate rewards
    else Script-based reward
        RetroEnv->>Scenario: Get reward script
        Scenario->>RetroEnv: Script function
        RetroEnv->>Memory: Provide variables to script
        RetroEnv->>RetroEnv: Execute script
    end
    
    alt Variable-based done
        RetroEnv->>Scenario: Get done variables
        Scenario->>RetroEnv: Done conditions
        RetroEnv->>Memory: Read done variables
        RetroEnv->>RetroEnv: Check done conditions
    else Script-based done
        RetroEnv->>Scenario: Get done script
        Scenario->>RetroEnv: Done function
        RetroEnv->>Memory: Provide variables to script
        RetroEnv->>RetroEnv: Execute script
    end
    
    RetroEnv->>Agent: Return observation, reward, done, info
```

Sources: [retro/data/stable/SonicTheHedgehog-Genesis/script.lua](), [retro/data/stable/Skiing-Atari2600/scenario.json](), [retro/data/stable/ChaseHQII-Genesis/scenario.json]()

## Summary

Reward functions and scenarios in Gym Retro provide a flexible system for defining reinforcement learning environments from classic games:

1. **Reward functions** can be variable-based (simple) or script-based (complex)
2. **Termination conditions** determine when episodes end
3. **Action space** definitions control the agent's possible actions
4. **Initial state** files provide the starting point for episodes

Together, these components allow researchers to create tailored environments for reinforcement learning training and benchmarking.

For more details on Lua scripting capabilities, see [Lua Scripting System](#3.3).

Sources: [retro/data/stable/SonicTheHedgehog-Genesis/script.lua](), [retro/data/stable/ChaseHQII-Genesis/script.lua](), [retro/data/stable/Skiing-Atari2600/scenario.json]()

---

# Page: Lua Scripting System

# Lua Scripting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retro/data/stable/Geimos-Nes/scenario.json](retro/data/stable/Geimos-Nes/scenario.json)
- [retro/data/stable/Geimos-Nes/script.lua](retro/data/stable/Geimos-Nes/script.lua)
- [retro/data/stable/SonicAndKnuckles3-Genesis/script.lua](retro/data/stable/SonicAndKnuckles3-Genesis/script.lua)
- [retro/data/stable/SonicAndKnuckles3-Genesis/xpos.json](retro/data/stable/SonicAndKnuckles3-Genesis/xpos.json)
- [retro/data/stable/SonicTheHedgehog-Genesis/script.lua](retro/data/stable/SonicTheHedgehog-Genesis/script.lua)
- [retro/data/stable/SonicTheHedgehog-Genesis/xpos.json](retro/data/stable/SonicTheHedgehog-Genesis/xpos.json)
- [retro/data/stable/SonicTheHedgehog2-Genesis/script.lua](retro/data/stable/SonicTheHedgehog2-Genesis/script.lua)
- [retro/data/stable/SonicTheHedgehog2-Genesis/xpos.json](retro/data/stable/SonicTheHedgehog2-Genesis/xpos.json)

</details>



## Overview

The Lua Scripting System in Gym Retro provides a flexible mechanism for defining custom reward functions and termination conditions in reinforcement learning environments. While basic reward and done conditions can be specified using JSON configurations (see [Integration Files Format](#3.1) and [Reward Functions and Scenarios](#3.2)), Lua scripts allow for more complex logic with state tracking, mathematical operations, and conditional processing.

This document covers the integration of Lua scripts with Gym Retro environments, the available API for script writers, and common patterns used in existing scripts.

## Script Integration Architecture

Lua scripts are integrated into the Gym Retro framework through a ScriptContext component that bridges the Python/C++ environment with the Lua interpreter.

```mermaid
flowchart TB
    subgraph "Environment Configuration"
        ScenarioJSON["scenario.json"]
        ScriptLUA["script.lua"]
    end

    subgraph "Gym Retro Framework"
        RetroEnv["RetroEnv"]
        GameDataGlue["GameDataGlue"]
        ScenarioClass["Scenario Class"]
        ScriptContext["ScriptContext"]
        LuaInterpreter["Lua Interpreter"]
    end

    ScenarioJSON -- "references" --> ScriptLUA
    ScenarioJSON -- "loads" --> ScenarioClass
    ScriptLUA -- "executed by" --> LuaInterpreter
    RetroEnv -- "uses" --> GameDataGlue
    GameDataGlue -- "manages" --> ScenarioClass
    ScenarioClass -- "invokes" --> ScriptContext
    ScriptContext -- "interfaces with" --> LuaInterpreter

    subgraph "Runtime Flow"
        Step["env.step()"]
        CalculateReward["Calculate Reward"]
        CheckDone["Check Done"]
        CallLuaFunction["Call Lua Function"]
    end

    Step --> CalculateReward
    Step --> CheckDone
    CalculateReward -- "if script-based" --> CallLuaFunction
    CheckDone -- "if script-based" --> CallLuaFunction
    CallLuaFunction -- "invokes" --> ScriptContext
```

Sources: [retro/data/stable/Geimos-Nes/scenario.json:1-16](), [retro/data/stable/SonicTheHedgehog2-Genesis/xpos.json:1-11]()

## Script Configuration

Lua scripts are integrated into environments through the `scenario.json` file, which defines reward functions and termination conditions.

### Script Declaration

Scripts are first declared in the `scripts` array within the scenario file:

```json
{
  "scripts": [
    "script.lua"
  ]
}
```

### Function Reference

Functions defined in the Lua script can be referenced in the `reward` and `done` sections using the `lua:` prefix:

```json
{
  "reward": {
    "script": "lua:correct_score"
  },
  "done": {
    "script": "lua:xpos_done"
  }
}
```

Sources: [retro/data/stable/Geimos-Nes/scenario.json:1-16](), [retro/data/stable/SonicTheHedgehog2-Genesis/xpos.json:1-11]()

## Lua API and Available Objects

Lua scripts in Gym Retro have access to specific objects and data that allow them to interact with the game state and environment.

```mermaid
classDiagram
    class "Game Memory" {
        Accessible via data object
        Game-specific variables
    }
    
    class "data" {
        x: Player X position
        lives: Number of lives
        score: Current score
        zone: Current game zone
        act: Current act/level
        screen_x: Screen X position
        ... other game-specific memory
    }
    
    class "scenario" {
        frame: Current frame number
        ... other scenario data
    }
    
    class "Script Globals" {
        Store persistent state
        Track previous values
    }
    
    "Game Memory" --> "data" : exposes
    "Script Globals" --> "Function State" : maintains between calls
```

### Available Objects

1. **`data`**: Provides access to game memory variables defined in the game's `data.json` file.
   - Example: `data.lives`, `data.score`, `data.x`

2. **`scenario`**: Contains information about the current scenario.
   - Example: `scenario.frame` (current frame number)

3. **Global Variables**: Scripts can define global variables to maintain state between function calls.
   - Example: `previous_score = 0` to track score changes

Sources: [retro/data/stable/Geimos-Nes/script.lua:1-11](), [retro/data/stable/SonicTheHedgehog2-Genesis/script.lua:39-51]()

## Common Script Patterns

The Lua scripting system enables several common patterns for creating custom reward functions and termination conditions.

### State Tracking Between Calls

Since Lua functions are called on each step, global variables are used to track state between calls:

```lua
previous_score = 0

function correct_score()
  if data.score > previous_score then
    local delta = data.score - previous_score
    previous_score = data.score
    return delta
  else
    return 0
  end
end
```

### Progress Calculation

Many scripts calculate progress through a level and reward incremental advancement:

```mermaid
flowchart LR
    Init["Initialize State\n(first call)"] --> Track["Track Position\nChanges"]
    Track --> Calculate["Calculate\nProgress %"]
    Calculate --> Reward["Return Reward\nBased on Progress"]
    
    subgraph "State Management"
        PrevX["data.prev_progress"]
        OffsetX["data.offset_x"]
        EndX["end_x"]
    end
```

### Custom Termination Conditions

Scripts can define complex termination conditions based on multiple factors:

```lua
function xpos_done()
  -- Terminate if player loses a life
  if data.lives < data.prev_lives then
    return true
  end
  
  -- Terminate after frame limit
  if scenario.frame >= frame_limit then
    return true
  end
  
  -- Terminate when reaching level end
  return data.x > level_max_x[level_key()]
end
```

Sources: [retro/data/stable/SonicTheHedgehog2-Genesis/script.lua:101-127](), [retro/data/stable/Geimos-Nes/script.lua:1-11]()

## Example Reward Functions

### Simple Score-Based Reward

This simple reward function from Geimos returns the difference in score since the last step:

```lua
previous_score = 0

function correct_score()
  if data.score > previous_score then
    local delta = data.score - previous_score
    previous_score = data.score
    return delta
  else
    return 0
  end
end
```

### Progress-Based Reward

This more complex reward function from Sonic The Hedgehog 2 rewards progress through a level:

```lua
function contest_reward()
    local progress = calc_progress(data)
    local reward = (progress - data.prev_progress) * 9000
    data.prev_progress = progress

    -- bonus for beating level
    if progress >= 1 then
        reward = reward + (1 - clip(scenario.frame / frame_limit, 0, 1)) * 1000
    end
    return reward
end
```

Sources: [retro/data/stable/Geimos-Nes/script.lua:1-11](), [retro/data/stable/SonicTheHedgehog2-Genesis/script.lua:89-99]()

## Example Termination Conditions

### Level Completion Detection

This function from Sonic The Hedgehog 2 determines when an episode should end:

```lua
function contest_done()
    if data.game_mode == 16 then
        -- bonus level
        return true
    end

    if data.lives < data.prev_lives then
        return true
    end
    data.prev_lives = data.lives

    if calc_progress(data) >= 1 then
        return true
    end

    return false
end
```

### Position-Based Termination

This function ends the episode when the player reaches certain X-coordinates defined in a level-specific table:

```lua
function xpos_done()
    if data.lives < data.prev_lives then
        return true
    end
    data.prev_lives = data.lives

    if scenario.frame >= frame_limit then
        return true
    end

    return data.x > level_max_x[level_key()]
end
```

Sources: [retro/data/stable/SonicTheHedgehog2-Genesis/script.lua:55-71](), [retro/data/stable/SonicTheHedgehog2-Genesis/script.lua:101-127]()

## Helper Functions and Data Structures

Lua scripts often define helper functions and data structures to aid in reward and termination logic. Common examples include:

### Level Information Tables

Tables containing level-specific data:

```lua
level_max_x = {
    ["zone=0,act=0"] = 0x2A40,
    ["zone=0,act=1"] = 0x29C0,
    -- Additional levels...
}
```

### Key Generation

Functions to create lookup keys:

```lua
function level_key()
    return string.format("zone=%d,act=%d", data.zone, data.act)
end
```

### Value Clipping

Utility functions for constraining values:

```lua
function clip(v, min, max)
    if v < min then
        return min
    elseif v > max then
        return max
    else
        return v
    end
end
```

Sources: [retro/data/stable/SonicTheHedgehog2-Genesis/script.lua:1-37](), [retro/data/stable/SonicTheHedgehog2-Genesis/script.lua:39-51]()

## Best Practices

When writing Lua scripts for Gym Retro environments, consider these best practices:

1. **Initialize Global State**: Always initialize global variables that track state between calls
2. **Validate Data Access**: Check that required memory values exist before accessing them
3. **Handle Edge Cases**: Account for special game states (bonus levels, cutscenes, etc.)
4. **Provide Meaningful Rewards**: Design reward functions that give meaningful feedback for learning
5. **Use Appropriate Termination**: End episodes at logical points, not just on failure
6. **Comment Complex Logic**: Document complex calculations and game-specific knowledge

By following these practices, you can create effective reward functions and termination conditions that help agents learn efficiently in Gym Retro environments.

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [docker/linux/Dockerfile](docker/linux/Dockerfile)
- [docker/linux/build_scripts/build.sh](docker/linux/build_scripts/build.sh)
- [docker/linux/build_scripts/build_env.sh](docker/linux/build_scripts/build_env.sh)
- [docker/linux/build_scripts/build_utils.sh](docker/linux/build_scripts/build_utils.sh)
- [docker/linux/build_scripts/prefetch.sh](docker/linux/build_scripts/prefetch.sh)
- [docker/linux/build_scripts/py36-requirements.txt](docker/linux/build_scripts/py36-requirements.txt)
- [docker/scripts/install_python.sh](docker/scripts/install_python.sh)
- [docker/windows/Dockerfile](docker/windows/Dockerfile)
- [docs/conf.py](docs/conf.py)
- [docs/developing.rst](docs/developing.rst)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [retro/__init__.py](retro/__init__.py)
- [retro/enums.py](retro/enums.py)
- [retro/retro_env.py](retro/retro_env.py)
- [retro/testing/__init__.py](retro/testing/__init__.py)
- [setup.py](setup.py)
- [src/imageops.cpp](src/imageops.cpp)
- [tests/test_env.py](tests/test_env.py)
- [travis.py](travis.py)

</details>



This document covers the build system and deployment process for Gym Retro, explaining how to build the codebase from source and how the CI/CD pipeline works for testing and deployment. For information about adding new games or developing new features, see the [Development and Contribution](#6) page.

## Build System Architecture

Gym Retro employs a hybrid build system combining CMake for C++ components and Python's setuptools for packaging. The C++ components (including emulator cores and the main library) are built using CMake, while Python packaging happens through setuptools with a custom build command.

### Build System Overview

```mermaid
flowchart TD
    subgraph "Build System Components"
        setuppy["setup.py"]
        cmakebuild["CMakeBuild class"]
        cmake["CMakeLists.txt"]
        
        setuppy --> cmakebuild
        cmakebuild --> cmake
    end
    
    subgraph "Build Outputs"
        cores["Emulator Cores (libretro)"]
        pymodule["_retro Python Module"]
        ui["Integration UI (optional)"]
        retrobase["retro-base Library"]
        
        cmake --> cores
        cmake --> retrobase
        retrobase --> pymodule
        retrobase --> ui
    end
    
    subgraph "Distribution"
        wheel["Python Wheel"]
        binary["Platform-specific Binaries"]
        
        pymodule --> wheel
        ui --> binary
    end
```

Sources: [CMakeLists.txt:1-14](), [setup.py:35-64]()

The build process works as follows:
1. When installing with `pip` or running `python setup.py install`, the custom `CMakeBuild` class runs CMake
2. CMake builds the C++ components, including emulator cores and the base library
3. The built components are packaged into a Python wheel or other distribution format

### CMake Configuration

The main CMake configuration (`CMakeLists.txt`) defines the build process for C++ components:

```mermaid
flowchart TD
    subgraph "CMake Build Flow"
        config["Configure Build (C++14)"]
        deps["Resolve Dependencies"]
        cores["Build Emulator Cores"]
        cpplibs["Build C++ Libraries"]
        pyext["Build Python Extension"]
        uibuild["Build UI (if enabled)"]
        
        config --> deps
        deps --> cores
        deps --> cpplibs
        cpplibs --> pyext
        cpplibs --> uibuild
    end
    
    subgraph "Core Dependencies"
        zlib["ZLIB (required)"]
        lua["Lua 5.1/LuaJIT"]
        capnp["CapnProto (optional)"]
        qt["Qt5 (for UI)"]
        
        deps --> zlib
        deps --> lua
        deps --> capnp
        deps --> qt
    end
    
    subgraph "Emulator Cores"
        snes["snes9x"]
        genesis["genesis_plus_gx"]
        nes["fceumm"]
        others["Other cores..."]
        
        cores --> snes
        cores --> genesis
        cores --> nes 
        cores --> others
    end
```

Sources: [CMakeLists.txt:15-165]()

The CMake build system includes several options to customize the build:

| Option | Description | Default |
|--------|-------------|---------|
| `BUILD_TESTS` | Build the test suite | ON |
| `BUILD_UI` | Build the integration UI | OFF |
| `BUILD_LUAJIT` | Use static LuaJIT instead of system Lua | ON |
| `BUILD_MANYLINUX` | Use static libraries compatible with manylinux1 | OFF |

Sources: [CMakeLists.txt:26-29]()

### Python Packaging System

The Python packaging is handled by `setup.py`, which defines a custom `CMakeBuild` class to run CMake during the build process:

```mermaid
flowchart TD
    subgraph "Python Build Process"
        setuppy["setup.py"]
        cmakebuild["CMakeBuild class"]
        buildext["build_ext command"]
        
        setuppy --> buildext
        buildext --> cmakebuild
    end
    
    subgraph "CMakeBuild Steps"
        checkcmake["Find/Install CMake"]
        configure["Configure Build"]
        build["Build C++ Components"]
        installext["Install Extension"]
        
        cmakebuild --> checkcmake
        checkcmake --> configure
        configure --> build
        build --> installext
    end
    
    subgraph "Package Information"
        metadata["Package Metadata"]
        deps["Dependencies"]
        files["Package Files"]
        
        setuppy --> metadata
        setuppy --> deps
        setuppy --> files
    end
```

Sources: [setup.py:35-64](), [setup.py:74-96]()

The `CMakeBuild` class performs these tasks:
1. Finds or installs CMake if needed
2. Determines Python extension suffix for the current platform
3. Sets build type (Debug/Release) based on parameters
4. Runs CMake with appropriate options
5. Builds the extension module using make/nmake

## Building from Source

### Prerequisites

To build Gym Retro from source, you need:

- Python 3.6 or higher
- CMake 3.2 or higher
- C++ compiler supporting C++14 (GCC 5+, Clang 3.4+, MSVC)
- Platform-specific dependencies (see below)

Sources: [docs/developing.rst:11-18]()

### General Build Instructions

The simplest way to build and install Gym Retro from source:

```bash
git clone https://github.com/openai/retro.git gym-retro
cd gym-retro
pip install -e .
```

This will clone the repository, build C++ components, and install the package in development mode.

Sources: [docs/developing.rst:66-68]()

### Platform-Specific Build Instructions

#### Linux

On Linux, you need ZLIB development files:

```bash
sudo apt-get install zlib1g-dev
```

For building the integration UI (optional):

```bash
sudo apt-get install capnproto libcapnp-dev libqt5opengl5-dev qtbase5-dev
cmake . -DBUILD_UI=ON -UPYLIB_DIRECTORY
make -j$(grep -c ^processor /proc/cpuinfo)
./gym-retro-integration
```

Sources: [docs/developing.rst:54-59](), [docs/developing.rst:91-97]()

#### macOS

On macOS, you need Lua 5.1:

```bash
brew install pkg-config lua@5.1
```

For the integration UI (optional):

```bash
brew install pkg-config capnp lua@5.1 qt5
cmake . -DCMAKE_PREFIX_PATH=/usr/local/opt/qt -DBUILD_UI=ON -UPYLIB_DIRECTORY
make -j$(sysctl hw.ncpu | cut -d: -f2)
open "Gym Retro Integration.app"
```

Note: For macOS Mojave (10.14), you may need to install macOS SDK headers.

Sources: [docs/developing.rst:20-27](), [docs/developing.rst:80-85]()

#### Windows

Building on Windows requires:

1. Install [Git](https://git-scm.com/downloads) and [MSYS2](http://www.msys2.org)
2. Open an MSYS2 MinGW 64-bit prompt and run:
   ```bash
   pacman -Sy make mingw-w64-x86_64-gcc
   ```
3. Open a Git CMD prompt and set up the environment:
   ```bash
   path %PATH%;C:\msys64\mingw64\bin;C:\msys64\usr\bin
   set MSYSTEM=MINGW64
   ```
4. Clone and build:
   ```bash
   git clone https://github.com/openai/retro.git gym-retro
   cd gym-retro
   pip install -e .
   ```

Building the UI on Windows is complex - Docker containers are recommended.

Sources: [docs/developing.rst:30-52](), [docs/developing.rst:99-102]()

## Continuous Integration and Deployment

### CI/CD Pipeline

Gym Retro uses Travis CI for automated building, testing, and deployment across multiple platforms and Python versions.

```mermaid
flowchart TD
    subgraph "Travis CI Workflow"
        trigger["Git Commit/PR"]
        matrix["Build Matrix"]
        setup["Environment Setup"]
        build["Build Package"]
        test["Run Tests"]
        package["Create Packages"]
        upload["Upload Artifacts"]
        
        trigger --> matrix
        matrix --> setup
        setup --> build
        build --> test
        test --> package
        package --> upload
    end
    
    subgraph "Build Matrix"
        linux36["Linux + Python 3.6"]
        linux37["Linux + Python 3.7"]
        linux38["Linux + Python 3.8"]
        macos["macOS builds"]
        windows["Windows (cross-compile)"]
        
        matrix --> linux36
        matrix --> linux37
        matrix --> linux38
        matrix --> macos
        matrix --> windows
    end
    
    subgraph "Test Suite"
        unittests["Unit Tests"]
        coretests["Core Functionality"]
        integration["Integration Tests"]
        
        test --> unittests
        test --> coretests
        test --> integration
    end
```

Sources: [.travis.yml:1-32](), [travis.py:62-123]()

### Docker Build System

Gym Retro uses Docker containers for consistent builds, especially for Linux manylinux wheels and Windows cross-compilation:

```mermaid
flowchart TD
    subgraph "Docker Build Containers"
        linux["openai/retro-build:linux-v2"]
        windows["openai/retro-build:win64-v2"]
    end
    
    subgraph "Linux Container"
        centos["CentOS Base"]
        manylinux["manylinux1 Compatibility"]
        gcc["GCC 5 Compiler"]
        py["Multiple Python Versions"]
        capnp["CapnProto"]
        
        centos --> manylinux
        manylinux --> gcc
        gcc --> py
        py --> capnp
    end
    
    subgraph "Windows Container"
        ubuntu["Ubuntu Base"]
        mingw["MinGW-w64 Cross Compiler"]
        winpy["Windows Python Headers"]
        winlibs["Windows Libraries"]
        
        ubuntu --> mingw
        mingw --> winpy
        winpy --> winlibs
    end
    
    subgraph "Build Outputs"
        linuxwheels["Linux Wheels"]
        winwheels["Windows Wheels"]
        binaries["UI Binaries"]
        
        linux --> linuxwheels
        windows --> winwheels
        windows --> binaries
    end
```

Sources: [docker/linux/Dockerfile:1-50](), [docker/windows/Dockerfile:1-67](), [travis.py:36-61]()

The Docker containers handle:
- Building for multiple Python versions (3.6, 3.7, 3.8)
- Cross-compiling Windows binaries from Linux
- Ensuring manylinux1 compatibility for PyPI distribution
- Packaging both wheels and UI binaries

### Deployment Process

When triggered (usually on tags or master branch):

1. The CI system builds wheels for all platforms
2. Linux wheels are processed with `auditwheel` for manylinux1 compatibility
3. Windows and macOS builds include UI packages via CPack
4. Artifacts are uploaded to Google Cloud Storage:
   - Tagged releases go to the main bucket
   - Branch builds go to branch-specific locations

```mermaid
flowchart TD
    subgraph "Build Artifacts"
        linuxWheel["Linux Wheels"]
        macosWheel["macOS Wheels"]
        winWheel["Windows Wheels"]
        uiPackages["UI Installers"]
    end
    
    subgraph "Processing"
        auditwheel["auditwheel repair"]
        cpack["CPack Packaging"]
        
        linuxWheel --> auditwheel
        uiPackages --> cpack
    end
    
    subgraph "Distribution"
        gcs["Google Cloud Storage"]
        pypi["PyPI (releases only)"]
        
        auditwheel --> gcs
        cpack --> gcs
        macosWheel --> gcs
        winWheel --> gcs
        
        gcs --> pypi
    end
    
    subgraph "Installation Methods"
        pipInstall["pip install gym-retro"]
        directDownload["Direct Binary Download"]
        
        pypi --> pipInstall
        gcs --> directDownload
    end
```

Sources: [travis.py:88-111](), [.travis.yml:34-72]()

## Version Management

Gym Retro manages versions using a `VERSION` file at the repository root. This file is read during build by both CMake and setup.py.

In development environments (with Git), `setuptools_scm` can add development suffixes based on Git status. For distribution packages, the version is embedded in `retro/VERSION.txt`.

Sources: [CMakeLists.txt:10-12](), [setup.py:9-32](), [retro/__init__.py:12-18]()

The version is used for both C++ components and the Python package, ensuring consistency across all parts of the system.

End File# langroid/langroid-examples
# openai-wandb/eval-gpt4-turbo-outlines/build-simple-game.md
Human: I want to make a simple 3D game with Python. I want to have a character that can walk around a map. The map consists of 1 x 1 grid spaces that either have no object on them, have an obstacle on them (e.g., wall), have a "goal" on them (e.g., a power-up), or have the character on them. There should also be enemies that move around randomly (or optionally with basic AI).

Can you give me an outline of how I might go about implementing this?

AI: # Building a Simple 3D Game in Python

To create a 3D game with the elements you've described, I'll outline a step-by-step approach using Python and popular game development libraries.

## Game Engine Selection

For a 3D game in Python, you have several good options:

1. **Panda3D** - A complete game engine with good Python integration
2. **Pyglet + PyOpenGL** - Lower-level libraries for more control
3. **Pygame + PyOpenGL** - Combining Pygame's simplicity with 3D capabilities
4. **Unity + Python** - Using Unity with Python scripting via plugins
5. **Ursina Engine** - A simplified game engine built on Panda3D

For beginners, I recommend **Ursina Engine** as it's simple to use while offering good 3D capabilities.

## Project Structure

```
my_game/
├── main.py               # Entry point
├── assets/               # 3D models, textures, sounds
├── game.py               # Game logic and main loop
├── map_manager.py        # Map generation and management
├── player.py             # Player character logic
├── enemy.py              # Enemy behaviors
├── constants.py          # Game constants
└── utils.py              # Utility functions
```

## Implementation Outline

### 1. Set Up the Environment

```python
# Install required packages
# pip install ursina
```

### 2. Create the Map System

The map will be a grid-based system where:
- Each cell is 1x1 unit
- Cells can contain: nothing, obstacle, goal, player, or enemy

```python
# map_manager.py
from ursina import *
import numpy as np

class MapManager:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.grid = np.zeros((width, height), dtype=int)  # 0=empty, 1=wall, 2=goal, 3=player, 4=enemy
        
    def generate_map(self):
        # Create walls around the edges
        self.grid[0, :] = 1
        self.grid[:, 0] = 1
        self.grid[self.width-1, :] = 1
        self.grid[:, self.height-1] = 1
        
        # Add some random obstacles
        for _ in range(20):
            x = random.randint(1, self.width-2)
            y = random.randint(1, self.height-2)
            self.grid[x, y] = 1
            
        # Add goals
        for _ in range(5):
            x = random.randint(1, self.width-2)
            y = random.randint(1, self.height-2)
            if self.grid[x, y] == 0:  # Only place on empty cells
                self.grid[x, y] = 2
                
    def is_valid_move(self, x, y):
        # Check if position is within bounds and not a wall
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[x, y] != 1
        return False
    
    def render(self):
        # Create 3D entities for each cell
        for x in range(self.width):
            for y in range(self.height):
                cell = self.grid[x, y]
                if cell == 1:  # Wall
                    wall = Entity(model='cube', position=(x, 0, y), scale=(1, 1, 1), color=color.gray)
                elif cell == 2:  # Goal
                    goal = Entity(model='sphere', position=(x, 0.5, y), scale=(0.5, 0.5, 0.5), color=color.yellow)
```

### 3. Implement the Player Character

```python
# player.py
from ursina import *

class Player:
    def __init__(self, map_manager, start_x, start_y):
        self.map_manager = map_manager
        self.x = start_x
        self.y = start_y
        self.entity = Entity(
            model='cube',
            color=color.blue,
            scale=(0.8, 0.8, 0.8),
            position=(start_x, 0.5, start_y)
        )
        self.speed = 5
        self.score = 0
        
    def update(self):
        # Handle keyboard input for movement
        dx = 0
        dy = 0
        
        if held_keys['w']:
            dy -= 1
        if held_keys['s']:
            dy += 1
        if held_keys['a']:
            dx -= 1
        if held_keys['d']:
            dx += 1
            
        if dx != 0 or dy != 0:
            self.move(dx, dy)
    
    def move(self, dx, dy):
        # Try to move in the specified direction
        new_x = self.x + dx
        new_y = self.y + dy
        
        if self.map_manager.is_valid_move(new_x, new_y):
            # Check what's in the cell
            cell_content = self.map_manager.grid[new_x, new_y]
            
            if cell_content == 2:  # Goal
                self.score += 1
                self.map_manager.grid[new_x, new_y] = 0  # Remove the goal
                print(f"Score: {self.score}")
            
            # Update player position
            self.map_manager.grid[self.x, self.y] = 0  # Clear previous position
            self.x = new_x
            self.y = new_y
            self.map_manager.grid[self.x, self.y] = 3  # Set new position
            self.entity.position = (self.x, 0.5, self.y)
```

### 4. Create Enemy Logic

```python
# enemy.py
from ursina import *
import random

class Enemy:
    def __init__(self, map_manager, x, y):
        self.map_manager = map_manager
        self.x = x
        self.y = y
        self.entity = Entity(
            model='cube',
            color=color.red,
            scale=(0.8, 0.8, 0.8),
            position=(x, 0.5, y)
        )
        self.move_cooldown = 0
        self.move_interval = 1.0  # Move every 1 second
        
    def update(self, dt, player_pos):
        # Update move cooldown
        self.move_cooldown -= dt
        if self.move_cooldown <= 0:
            self.move_cooldown = self.move_interval
            self.move_randomly()  # For random movement
            # Alternatively, use: self.move_towards_player(player_pos)  # For basic AI
    
    def move_randomly(self):
        # Choose a random direction
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        dx, dy = random.choice(directions)
        
        new_x = self.x + dx
        new_y = self.y + dy
        
        if self.map_manager.is_valid_move(new_x, new_y):
            # Update enemy position
            self.map_manager.grid[self.x, self.y] = 0  # Clear previous position
            self.x = new_x
            self.y = new_y
            self.map_manager.grid[self.x, self.y] = 4  # Set new position
            self.entity.position = (self.x, 0.5, self.y)
    
    def move_towards_player(self, player_pos):
        # Simple AI to move towards the player
        px, py = player_pos
        
        # Determine best direction
        dx = 1 if self.x < px else -1 if self.x > px else 0
        dy = 1 if self.y < py else -1 if self.y > py else 0
        
        # Try preferred direction first
        if abs(px - self.x) > abs(py - self.y):
            # Try horizontal movement first
            if self.map_manager.is_valid_move(self.x + dx, self.y):
                new_x, new_y = self.x + dx, self.y
            elif self.map_manager.is_valid_move(self.x, self.y + dy):
                new_x, new_y = self.x, self.y + dy
            else:
                return  # No valid move
        else:
            # Try vertical movement first
            if self.map_manager.is_valid_move(self.x, self.y + dy):
                new_x, new_y = self.x, self.y + dy
            elif self.map_manager.is_valid_move(self.x + dx, self.y):
                new_x, new_y = self.x + dx, self.y
            else:
                return  # No valid move
                
        # Update enemy position
        self.map_manager.grid[self.x, self.y] = 0  # Clear previous position
        self.x = new_x
        self.y = new_y
        self.map_manager.grid[self.x, self.y] = 4  # Set new position
        self.entity.position = (self.x, 0.5, self.y)
```

### 5. Game Logic and Main Loop

```python
# game.py
from ursina import *
from map_manager import MapManager
from player import Player
from enemy import Enemy

class Game:
    def __init__(self):
        self.app = Ursina()
        
        # Create a map
        self.map_manager = MapManager(20, 20)
        self.map_manager.generate_map()
        
        # Create player at a random valid position
        player_placed = False
        while not player_placed:
            x = random.randint(1, self.map_manager.width-2)
            y = random.randint(1, self.map_manager.height-2)
            if self.map_manager.grid[x, y] == 0:
                self.player = Player(self.map_manager, x, y)
                self.map_manager.grid[x, y] = 3
                player_placed = True
        
        # Create some enemies
        self.enemies = []
        for _ in range(3):
            enemy_placed = False
            while not enemy_placed:
                x = random.randint(1, self.map_manager.width-2)
                y = random.randint(1, self.map_manager.height-2)
                if self.map_manager.grid[x, y] == 0:
                    enemy = Enemy(self.map_manager, x, y)
                    self.enemies.append(enemy)
                    self.map_manager.grid[x, y] = 4
                    enemy_placed = True
        
        # Set up camera
        self.camera_pivot = Entity()
        camera.parent = self.camera_pivot
        camera.position = (10, 15, 10)
        camera.rotation = (45, -45, 0)
        
        # Render the map
        self.map_manager.render()
        
        # Set up the update function
        self.time_since_last_update = 0
        
    def update(self):
        dt = time.dt
        self.time_since_last_update += dt
        
        # Update player
        self.player.update()
        
        # Update enemies
        for enemy in self.enemies:
            enemy.update(dt, (self.player.x, self.player.y))
            
        # Check if player collides with any enemy
        for enemy in self.enemies:
            if self.player.x == enemy.x and self.player.y == enemy.y:
                print("Game Over! You were caught by an enemy.")
                self.reset_game()
                break
        
        # Check if all goals are collected
        if 2 not in self.map_manager.grid:
            print("Victory! You collected all the goals.")
            self.reset_game()
    
    def reset_game(self):
        # Reset the game state
        self.map_manager.generate_map()
        
        # Reset player position
        player_placed = False
        while not player_placed:
            x = random.randint(1, self.map_manager.width-2)
            y = random.randint(1, self.map_manager.height-2)
            if self.map_manager.grid[x, y] == 0:
                self.player.x = x
                self.player.y = y
                self.player.entity.position = (x, 0.5, y)
                self.map_manager.grid[x, y] = 3
                player_placed = True
        
        # Reset enemies
        for enemy in self.enemies:
            enemy_placed = False
            while not enemy_placed:
                x = random.randint(1, self.map_manager.width-2)
                y = random.randint(1, self.map_manager.height-2)
                if self.map_manager.grid[x, y] == 0:
                    enemy.x = x
                    enemy.y = y
                    enemy.entity.position = (x, 0.5, y)
                    self.map_manager.grid[x, y] = 4
                    enemy_placed = True
    
    def run(self):
        self.app.run()
```

### 6. Main Entry Point

```python
# main.py
from game import Game

if __name__ == "__main__":
    game = Game()
    game.run()
```

## Advanced Features to Consider

Once you have the basic game working, here are some enhancements you could add:

1. **Better Enemy AI**
   - Pathfinding algorithms (A*)
   - Different enemy types with varying behaviors

2. **Improved Visuals**
   - Custom 3D models instead of primitives
   - Textures and materials
   - Lighting effects

3. **Game Mechanics**
   - Different types of goals with varying points
   - Power-ups that give temporary abilities (e.g., speed boost)
   - Time limits

4. **Sound Effects and Music**
   - Background music
   - Sound effects for movement, collecting goals, etc.

5. **UI Elements**
   - Score display
   - Health bar
   - Mini-map

6. **Level System**
   - Multiple levels with increasing difficulty
   - Save/load game progress

## Resources for Learning More

- [Ursina Engine Documentation](https://www.ursinaengine.org/documentation.html)
- [Panda3D Tutorials](https://docs.panda3d.org/1.10/python/introduction/tutorial/index)
- [3D Game Development with Python](https://realpython.com/pygame-a-primer/)
- [Free 3D Models](https://www.turbosquid.com/Search/3D-Models/free)

This outline should give you a good starting point for building your 3D game in Python. The code is designed to be modular and extensible, so you can easily add more features as you become more comfortable with game development.

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [docs/conf.py](docs/conf.py)
- [docs/developing.rst](docs/developing.rst)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [retro/__init__.py](retro/__init__.py)
- [retro/enums.py](retro/enums.py)
- [retro/retro_env.py](retro/retro_env.py)
- [retro/testing/__init__.py](retro/testing/__init__.py)
- [setup.py](setup.py)
- [src/imageops.cpp](src/imageops.cpp)
- [src/utils.cpp](src/utils.cpp)
- [tests/test_env.py](tests/test_env.py)

</details>



This document provides comprehensive instructions for building Gym Retro from source code. Building from source allows you to modify the codebase, add new features, or build the most recent version. For information about the integration system, see [Game Integration System](#3).

## Overview

Gym Retro consists of several components that need to be built:

1. C++ core libraries (emulator interface, data handling, etc.)
2. Libretro emulator cores (SNES, Genesis, NES, etc.)
3. Python module binding

The build process uses CMake and handles compilation of all necessary components across different platforms.

```mermaid
flowchart TD
    subgraph "Build System"
        Setup["setup.py"] --> CMakeBuild["CMakeBuild Class"]
        CMakeBuild --> CMake["CMake Configuration"]
        CMake --> Make["Make Process"]
    end
    
    subgraph "Components Built"
        Make --> RetroCpp["retro-base Library"]
        Make --> LibRetroCores["Libretro Cores"]
        Make --> PythonModule["_retro Python Module"]
        Make --> Optional["Optional Components"]
    end
    
    Optional --> UI["Integration UI"]
    Optional --> Tests["Test Suite"]
    Optional --> CapnP["CapnProto Support"]
    
    RetroCpp & LibRetroCores & PythonModule --> Package["Installed Package"]

    class Setup,CMake,RetroCpp,PythonModule emphasis
```

Sources: [setup.py:35-64](), [CMakeLists.txt:1-43]()

## Prerequisites

Building Gym Retro requires specific tools and dependencies:

### General Requirements

- **Compiler**: gcc 5+ or clang 3.4+
- **CMake**: 3.2 or higher (installable via package manager, official site, or pip)
- **Python**: 3.6 or higher
- **Git**: For cloning the repository

```mermaid
graph TD
    subgraph "Core Requirements"
        Compiler["C++ Compiler<br>(gcc 5+ or clang 3.4+)"]
        CMake["CMake 3.2+"]
        Python["Python 3.6+"]
        Git["Git"]
    end
    
    subgraph "Platform-Specific"
        Linux["Linux Dependencies<br>zlib1g-dev"]
        MacOS["macOS Dependencies<br>Lua 5.1, pkg-config"]
        Windows["Windows Dependencies<br>MSYS2, MinGW-w64"]
    end
    
    Compiler & CMake & Python & Git --> BuildSystem["Build System"]
    Linux & MacOS & Windows --> PlatformSpecific["Platform Setup"]
    
    BuildSystem & PlatformSpecific --> ReadyToBuild["Ready to Build"]
    
    class Compiler,CMake,Python emphasis
```

Sources: [docs/developing.rst:8-11](), [CMakeLists.txt:1-9]()

### Platform-Specific Prerequisites

#### Linux

```bash
sudo apt-get install zlib1g-dev
```

Sources: [docs/developing.rst:54-59]()

#### macOS

Since LuaJIT doesn't work properly on macOS, you need to install Lua 5.1:

```bash
brew install pkg-config lua@5.1
```

Sources: [docs/developing.rst:20-27]()

#### Windows

Windows setup is more complex and requires:

1. Install [Git](https://git-scm.com/downloads) (choose to use Git from Windows Command Prompt)
2. Install [MSYS2 x86_64](http://www.msys2.org)
3. Open MSYS2 MinGW 64-bit prompt and run:

```bash
pacman -Sy make mingw-w64-x86_64-gcc
```

4. Open Git CMD prompt and set up the environment:

```bash
path %PATH%;C:\msys64\mingw64\bin;C:\msys64\usr\bin
set MSYSTEM=MINGW64
```

Sources: [docs/developing.rst:29-52]()

## Basic Build Process

Follow these steps to build Gym Retro from source:

1. Clone the repository:

```bash
git clone https://github.com/openai/retro.git gym-retro
cd gym-retro
```

2. Install the package in development mode:

```bash
pip3 install -e .
```

This single command handles:
- Configuring the build with CMake
- Building all the emulator cores
- Building the C++ components
- Building and installing the Python module

Sources: [docs/developing.rst:63-68](), [setup.py:34-64]()

## Build System

The build process uses a custom `CMakeBuild` class defined in `setup.py` that invokes CMake with appropriate parameters:

```mermaid
flowchart TD
    PipInstall["pip install -e ."] --> SetupPy["setup.py"]
    SetupPy --> CMakeBuild["CMakeBuild Class"]
    CMakeBuild --> ConfigureCMake["Configure with CMake"]
    ConfigureCMake --> |"Parallel Build Process"| MakeRetro["make retro"]
    
    subgraph "Build Outputs"
        MakeRetro --> RetroCores["Libretro Cores"]
        MakeRetro --> RetroBase["retro-base Library"]
        MakeRetro --> PyExtension["_retro Python Extension"]
    end
    
    RetroCores --> Installed["Installed Package"]
    RetroBase --> Installed
    PyExtension --> Installed
    
    class CMakeBuild,MakeRetro emphasis
```

Sources: [setup.py:34-64](), [CMakeLists.txt:220-237]()

### CMake Build Options

The build process can be customized with several CMake options:

| Option | Default | Description |
|--------|---------|-------------|
| BUILD_TESTS | ON | Build the test suite |
| BUILD_UI | OFF | Build the integration UI |
| BUILD_LUAJIT | ON | Use static LuaJIT instead of system Lua |
| BUILD_MANYLINUX | OFF | Use static libraries compatible with manylinux1 |
| CMAKE_BUILD_TYPE | RelWithDebInfo | Set build type (Debug, Release, etc.) |

These options can be set by adding them to the CMake command or by modifying the CMakeLists.txt file.

Sources: [CMakeLists.txt:23-28]()

## Emulator Cores

The build process compiles several emulator cores that are packaged as part of Gym Retro:

```mermaid
graph TD
    subgraph "Emulator Cores"
        SNES["snes9x<br>(SNES)"]
        Genesis["genesis_plus_gx<br>(Sega Genesis)"]
        NES["fceumm<br>(NES)"]
        Atari["stella<br>(Atari 2600)"]
        GB["gambatte<br>(Game Boy)"]
        GBA["mgba<br>(Game Boy Advance)"]
        PCE["mednafen_pce_fast<br>(PC Engine)"]
    end
    
    Core["add_core() Function"] --> SNES & Genesis & NES & Atari & GB & GBA & PCE
    SNES & Genesis & NES & Atari & GB & GBA & PCE --> Installed["Installed in retro/cores/"]
    
    class Core emphasis
```

Each core is built using the `add_core()` function defined in CMakeLists.txt, which:
1. Compiles the Libretro core
2. Copies the compiled library to the appropriate location
3. Copies the core information JSON file

Sources: [CMakeLists.txt:94-149](), [CMakeLists.txt:151-158]()

## Building the UI (Optional)

The integration UI is an optional component that can be built by setting the `BUILD_UI` option to ON.

### macOS UI Build

```bash
brew install pkg-config capnp lua@5.1 qt5
cmake . -DCMAKE_PREFIX_PATH=/usr/local/opt/qt -DBUILD_UI=ON -UPYLIB_DIRECTORY
make -j$(sysctl hw.ncpu | cut -d: -f2)
open "Gym Retro Integration.app"
```

Note: For macOS Mojave (10.14), you may need to install `/Library/Developer/CommandLineTools/Packages/macOS_SDK_headers_for_macOS_10.14.pkg`

Sources: [docs/developing.rst:75-85]()

### Linux UI Build

```bash
sudo apt-get install capnproto libcapnp-dev libqt5opengl5-dev qtbase5-dev zlib1g-dev
cmake . -DBUILD_UI=ON -UPYLIB_DIRECTORY
make -j$(grep -c ^processor /proc/cpuinfo)
./gym-retro-integration
```

Sources: [docs/developing.rst:88-97]()

### Windows UI Build

Building the UI on Windows is currently difficult to configure. Docker containers for cross-compiling are available at [openai/travis-build](https://hub.docker.com/r/openai/travis-build/).

Sources: [docs/developing.rst:99-102]()

## Testing Your Build

If you built with `BUILD_TESTS=ON` (the default), you can run the tests to verify your build is working correctly:

```bash
cd gym-retro
pytest
```

This will run the test suite defined in the `tests` directory, which verifies basic functionality of the library.

Sources: [CMakeLists.txt:266-271](), [retro/testing/__init__.py:1-95](), [tests/test_env.py:1-42]()

## Advanced: Cross-Compilation and Other Options

For cross-compilation, the build system includes several options:

1. System processor detection:
```cmake
if(CMAKE_SYSTEM_PROCESSOR STREQUAL "x86_64" OR CMAKE_SYSTEM_PROCESSOR STREQUAL "AMD64")
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -mssse3")
endif()
```

2. Handling different build environments:
```cmake
if(WIN32 OR BUILD_MANYLINUX)
    set(CMAKE_FIND_LIBRARY_SUFFIXES .a ${CMAKE_FIND_LIBRARY_SUFFIXES})
endif()
```

3. Platform-specific configurations:
```cmake
if(CMAKE_SYSTEM_NAME STREQUAL "Darwin")
    set(LUA_FLAGS ${LUA_FLAGS} CC=${CMAKE_C_COMPILER} LDFLAGS=-mmacosx-version-min=10.7)
    set(LUA_CFLAGS -mmacosx-version-min=10.7)
endif()
```

Sources: [CMakeLists.txt:19-22](), [CMakeLists.txt:37-39](), [CMakeLists.txt:54-56]()

## Troubleshooting

### Common Build Issues

1. **Missing dependencies**: Ensure all required dependencies are installed for your platform
2. **CMake errors**: Make sure you have CMake 3.2 or later installed
3. **Compilation errors**: Different platforms may require specific compiler flags or settings
4. **LuaJIT errors**: If encountering LuaJIT build issues, try using system Lua with `-DBUILD_LUAJIT=OFF`

### Platform-Specific Troubleshooting

#### macOS
- For macOS Sierra and later, some header paths have changed. If you see missing header errors, check that the appropriate SDK is installed.
- If building with a non-system Python (e.g., from Homebrew or Conda), ensure the Python includes and libraries are correctly specified.

#### Windows
- Path issues are common on Windows. Double-check that MSYS2 and MinGW are correctly added to your PATH.
- Use the Git CMD prompt as described in the prerequisites section rather than standard Command Prompt or PowerShell.

Sources: [CMakeLists.txt:50-76](), [docs/developing.rst:29-52]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [cores/snes/libretro/Makefile](cores/snes/libretro/Makefile)
- [docker/linux/Dockerfile](docker/linux/Dockerfile)
- [docker/linux/build_scripts/build.sh](docker/linux/build_scripts/build.sh)
- [docker/linux/build_scripts/build_env.sh](docker/linux/build_scripts/build_env.sh)
- [docker/linux/build_scripts/build_utils.sh](docker/linux/build_scripts/build_utils.sh)
- [docker/linux/build_scripts/prefetch.sh](docker/linux/build_scripts/prefetch.sh)
- [docker/linux/build_scripts/py36-requirements.txt](docker/linux/build_scripts/py36-requirements.txt)
- [docker/scripts/install_python.sh](docker/scripts/install_python.sh)
- [docker/windows/Dockerfile](docker/windows/Dockerfile)
- [docs/Makefile](docs/Makefile)
- [src/ui/Makefile](src/ui/Makefile)
- [tests/Makefile](tests/Makefile)
- [third-party/gtest/googlemock/Makefile](third-party/gtest/googlemock/Makefile)
- [third-party/gtest/googlemock/gtest/Makefile](third-party/gtest/googlemock/gtest/Makefile)
- [travis.py](travis.py)

</details>



## Overview

This document describes the Continuous Integration/Continuous Deployment (CI/CD) pipeline for Gym Retro. The pipeline is responsible for building, testing, and deploying the Gym Retro framework across multiple platforms and Python versions. For information about building locally from source, see [Building from Source](#4.1).

## CI/CD Architecture

The Gym Retro CI/CD pipeline is built around Travis CI, with additional components for cross-platform builds and artifact storage. The pipeline supports Linux, macOS, and Windows platforms, with multiple Python versions.

```mermaid
flowchart TD
    subgraph "CI Trigger"
        Push["Git Push"]
        PR["Pull Request"]
    end

    subgraph "Travis CI"
        BuildMatrix["Build Matrix"]
        LinuxBuild["Linux Build"]
        MacOSBuild["macOS Build"]
        WindowsBuild["Windows Cross-Compilation"]
    end

    subgraph "Build Environment"
        DockerLinux["Linux Docker Container"]
        NativeMacOS["Native macOS Tools"]
        DockerWindows["Windows Cross-Compile Docker"]
    end

    subgraph "Testing"
        CTest["C++ Tests via CTest"]
        PyTest["Python Tests via pytest"]
    end

    subgraph "Artifacts"
        WheelPackages["Python Wheel Packages"]
        UIPkg["UI Packages"]
        GCS["Google Cloud Storage"]
    end

    Push --> BuildMatrix
    PR --> BuildMatrix
    BuildMatrix --> LinuxBuild
    BuildMatrix --> MacOSBuild
    BuildMatrix --> WindowsBuild

    LinuxBuild --> DockerLinux
    MacOSBuild --> NativeMacOS
    WindowsBuild --> DockerWindows

    DockerLinux --> CTest
    DockerLinux --> PyTest
    NativeMacOS --> CTest
    DockerWindows -.-> CTest

    DockerLinux --> WheelPackages
    NativeMacOS --> WheelPackages
    DockerWindows --> WheelPackages
    
    NativeMacOS --> UIPkg
    DockerWindows --> UIPkg
    
    WheelPackages --> GCS
    UIPkg --> GCS
```

Sources: [.travis.yml:1-72](), [travis.py:1-126]()

## Build Matrix Configuration

The CI pipeline builds across multiple configurations to ensure compatibility with various platforms and Python versions.

### Platform and Python Support

| Platform | Python Versions | Architecture |
|----------|----------------|--------------|
| Linux    | 3.6, 3.7, 3.8  | x86_64       |
| macOS    | 3.6, 3.7, 3.8  | x86_64       |
| Windows  | 3.6, 3.7, 3.8  | x86_64 (Cross-Compiled from Linux) |

This matrix results in 9 different build configurations that are executed in parallel on Travis CI.

Sources: [.travis.yml:8-32]()

## Build Process

The build process varies slightly depending on the platform but follows these general steps:

```mermaid
flowchart TD
    subgraph "Setup Phase"
        InitEnv["Initialize Environment"]
        GitClone["Clone Repository"]
        PrepareCache["Prepare Cache"]
    end

    subgraph "Build Phase"
        ConfigureCMake["Configure CMake"]
        BuildExtensions["Build Python Extensions"]
        InstallDeps["Install Dependencies"]
        MakeProject["Make Project"]
    end

    subgraph "Packaging Phase"
        CreateWheel["Create Wheel Package"]
        AuditWheel["Repair Wheel (Linux only)"]
        PackageUI["Package UI (macOS/Windows)"]
    end

    subgraph "Deployment Phase"
        UploadArtifacts["Upload to Google Cloud Storage"]
    end

    InitEnv --> GitClone --> PrepareCache
    PrepareCache --> ConfigureCMake --> BuildExtensions --> InstallDeps --> MakeProject
    MakeProject --> CreateWheel
    CreateWheel --> AuditWheel
    CreateWheel --> PackageUI
    AuditWheel --> UploadArtifacts
    PackageUI --> UploadArtifacts
```

### Linux Build Process

For Linux builds, Docker is used to provide a consistent build environment. The process is:

1. A Docker container is created using the `openai/retro-build` image
2. The repository is mounted into the container
3. The `travis.py` script handles the build, test, and packaging steps
4. For wheel packages, `auditwheel` is used to ensure compatibility

Sources: [.travis.yml:44-58](), [travis.py:62-86](), [travis.py:109-111]()

### macOS Build Process

macOS builds run directly on the Travis macOS environment:

1. Required dependencies (Qt5, Cap'n Proto, Lua, ccache) are installed via Homebrew
2. Miniconda is installed to provide Python environments
3. A virtual environment is created with the appropriate Python version
4. Required Python packages are installed
5. The `travis.py` script handles the build process
6. CPack is used to create the UI package

Sources: [.travis.yml:60-72](), [travis.py:62-86](), [travis.py:97-107]()

### Windows Cross-Compilation

Windows builds are cross-compiled from Linux using Docker:

1. A specialized Docker image for Windows cross-compilation is used
2. MinGW is used to compile for Windows
3. Special CMake toolchain files are used for cross-compilation
4. The resulting packages are labeled as `win32` or `win_amd64`

Sources: [.travis.yml:19-32](), [travis.py:73-78](), [docker/windows/Dockerfile:1-67]()

## Docker Build Environments

The CI/CD pipeline uses custom Docker images to provide consistent build environments.

### Linux Build Environment

The Linux build environment is based on CentOS 5 with GCC 5, which ensures compatibility with a wide range of Linux distributions.

```mermaid
flowchart TD
    subgraph "Docker Image: openai/retro-build"
        Base["CentOS 5 + GCC 5"]
        BuildTools["Build Tools (CMake, gcc, etc.)"]
        PyEnvs["Python Environments (3.5-3.8)"]
        LibZip["libzip"]
        Ccache["ccache"]
    end

    Base --> BuildTools
    Base --> PyEnvs
    Base --> LibZip
    Base --> Ccache

    subgraph "Build Process"
        Configuration["CMake Configuration"]
        Compilation["C++ Compilation"]
        PyBinding["Python Bindings"]
        Packaging["Wheel Packaging & auditwheel"]
    end

    BuildTools --> Configuration --> Compilation
    PyEnvs --> PyBinding
    Compilation --> PyBinding --> Packaging
    LibZip --> Compilation
    Ccache --> Compilation
```

The Docker image includes:
- Multiple Python versions (3.5, 3.6, 3.7, 3.8)
- Required build tools (CMake, GCC, etc.)
- Libraries needed for building (libzip, Cap'n Proto)
- Tools for wheel packaging (auditwheel)

Sources: [docker/linux/Dockerfile:1-51](), [docker/linux/build_scripts/build.sh:1-189]()

### Windows Cross-Compilation Environment

The Windows cross-compilation environment is based on Ubuntu and uses MinGW to compile for Windows.

```mermaid
flowchart TD
    subgraph "Docker Image: Windows Cross-Compile"
        Base["Ubuntu Xenial"]
        MinGW["MinGW Cross-Compiler"]
        PyEnvs["Python Environments (3.5-3.8)"]
        Win32Py["Windows Python Headers/Libs"]
        QtWin["Qt for Windows"]
        CapnProto["Cap'n Proto"]
    end

    Base --> MinGW
    Base --> PyEnvs
    Base --> Win32Py
    Base --> QtWin
    Base --> CapnProto

    subgraph "Cross-Compilation"
        CMakeConfig["CMake with Toolchain File"]
        WinCompile["Windows Binary Compilation"]
        PyExtensions["Python Extensions"]
        WinPackaging["Windows Packaging"]
    end

    MinGW --> CMakeConfig --> WinCompile
    Win32Py --> PyExtensions
    WinCompile --> PyExtensions --> WinPackaging
    QtWin --> WinCompile
```

This environment includes:
- MinGW cross-compiler for Windows
- Windows-compatible Python headers and libraries
- Qt libraries for Windows to build the UI
- Tools for packaging Windows binaries

Sources: [docker/windows/Dockerfile:1-67](), [docker/scripts/install_python.sh:1-46]()

## Testing Strategy

The CI/CD pipeline includes comprehensive testing for both C++ and Python components.

### C++ Tests

C++ tests are executed using CTest, which is part of the CMake ecosystem. These tests verify the core functionality of the emulator, memory management, and other low-level components.

Sources: [travis.py:114-115](), [tests/Makefile:70-74]()

### Python Tests

Python tests are run using pytest and focus on the Python API and integration testing. For pull requests, only tests affected by the changes are run to speed up the CI process.

```mermaid
flowchart TD
    subgraph "Test Selection"
        IsPR{"Is Pull Request?"}
        BranchDiff["Compare with master branch"]
        SelectTests["Select affected tests"]
        AllTests["Run all tests"]
    end

    subgraph "Test Execution"
        PyTest["Execute with pytest"]
        CheckErrors["Check for errors"]
        Result{"Tests Pass?"}
        Success["Build Success"]
        Failure["Build Failure"]
    end

    IsPR -->|Yes| BranchDiff --> SelectTests --> PyTest
    IsPR -->|No| AllTests --> PyTest
    PyTest --> CheckErrors --> Result
    Result -->|Yes| Success
    Result -->|No| Failure
```

For pull requests, the system intelligently selects which tests to run:
1. It compares the changes against the master branch
2. It identifies which components are affected
3. It runs only tests relevant to those components

Sources: [travis.py:50-59](), [travis.py:117-122]()

## Deployment Process

### Artifact Packaging and Upload

When builds complete successfully, artifacts are packaged and uploaded to Google Cloud Storage:

1. For all platforms, Python wheel packages are created
2. For Linux, wheels are processed with `auditwheel` to ensure compatibility
3. For macOS and Windows, UI packages are created using CPack
4. All artifacts are uploaded to Google Cloud Storage

```mermaid
flowchart TD
    subgraph "Packaging Decision"
        IsPR{"Is Pull Request?"}
        IsMaster{"Is Master Branch?"}
    end

    subgraph "Wheel Packaging"
        BuildWheel["Build wheel package"]
        RepairWheel["Repair wheel with auditwheel (Linux)"]
    end

    subgraph "UI Packaging"
        CPack["Run CPack (macOS/Windows)"]
        RenameLatest["Create 'latest' version"]
    end

    subgraph "Upload"
        MasterDir["Upload to /builds/"]
        BranchDir["Upload to /builds/{branch}/"]
    end

    IsPR -->|No| BuildWheel
    BuildWheel --> RepairWheel
    IsPR -->|No| CPack
    CPack --> RenameLatest
    
    IsMaster -->|Yes| MasterDir
    IsMaster -->|No| BranchDir
    
    RepairWheel --> MasterDir
    RepairWheel --> BranchDir
    RenameLatest --> MasterDir
    RenameLatest --> BranchDir
```

The deployment process differs based on the build context:
- Pull requests: No artifacts are deployed
- Master branch: Artifacts are uploaded to the main builds directory
- Other branches: Artifacts are uploaded to a branch-specific directory

Sources: [travis.py:88-111](), [travis.py:31-47]()

### Google Cloud Storage Integration

The CI/CD pipeline uses Google Cloud Storage to host build artifacts:

1. Authentication is handled via service account credentials passed as an environment variable
2. Artifacts are uploaded to the `gym-retro` bucket
3. Artifacts are made publicly accessible for easy distribution
4. URLs are structured to enable versioned access or latest builds

Sources: [travis.py:31-47]()

## Maintenance and Troubleshooting

### Cache Management

The CI/CD pipeline uses caching to improve build times:
- ccache is used to cache compiled objects
- ROM files are cached to avoid repeated downloads

To clear the cache when needed, you can use the Travis CI web interface.

Sources: [.travis.yml:3-6]()

### Environment Variables

The pipeline relies on several environment variables:
- `PYVER`: Python version to build against
- `CROSS`: Target platform for cross-compilation
- `TRAVIS_OS_NAME`: Current OS (linux, osx)
- `TRAVIS_BRANCH`: Current Git branch
- `TRAVIS_PULL_REQUEST`: Pull request number or "false"
- `GOOGLE_APPLICATION_CREDENTIALS_DATA`: GCS authentication credentials

Sources: [.travis.yml:8-32](), [travis.py:54-57](), [travis.py:92-95]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting_started.rst](docs/getting_started.rst)
- [retro/data/__init__.py](retro/data/__init__.py)
- [retro/scripts/import_path.py](retro/scripts/import_path.py)
- [retro/testing/tools.py](retro/testing/tools.py)
- [tests/data/test_integration.py](tests/data/test_integration.py)
- [tests/data/test_roms.py](tests/data/test_roms.py)
- [tests/test_paths.py](tests/test_paths.py)

</details>



## Purpose and Scope

This document explains how game data is organized, accessed, and managed in the Gym Retro framework. It covers the integration system, data file structure, ROM management, and the API for accessing game data. For information about integration file formats and specific game data structure, see [Game Integration System](#3) and [Game Data Structure](#5.1).

## Overview of Data Management

Gym Retro organizes game data through an integration system that manages different categories of game integrations with varying levels of support and stability. The data management system allows users to access ROMs, game states, and integration files through a unified API while supporting custom data paths.

```mermaid
graph TD
    subgraph "Integration Types"
        STABLE["STABLE"]
        EXPERIMENTAL["EXPERIMENTAL_ONLY"]
        CONTRIB["CONTRIB_ONLY"]
        CUSTOM["CUSTOM_ONLY"]
    end

    subgraph "Data Management API"
        Integrations["Integrations Class"]
        GameData["GameData Class"]
        DataPath["Path Functions"]
        GameListing["Game Listing Functions"]
        ROMManagement["ROM Management"]
    end

    subgraph "Data Files"
        ROM["ROM Files"]
        DataJSON["data.json"]
        ScenarioJSON["scenario.json"]
        StateFiles["State Files"]
        MetadataJSON["metadata.json"]
        SHA["rom.sha"]
    end

    Integrations --> STABLE
    Integrations --> EXPERIMENTAL
    Integrations --> CONTRIB
    Integrations --> CUSTOM
    
    DataPath --> ROM
    DataPath --> DataJSON
    DataPath --> ScenarioJSON
    DataPath --> StateFiles
    DataPath --> MetadataJSON
    DataPath --> SHA
    
    GameData --> DataJSON
    GameData --> ScenarioJSON
    
    GameListing --> Integrations
    
    ROMManagement --> ROM
    ROMManagement --> SHA
```

Sources: [retro/data/__init__.py:76-130](), [retro/data/__init__.py:133-163](), [retro/data/__init__.py:259-286]()

## Integration System

The integration system categorizes games into different integration types, each with its own data path and level of support.

### Integration Types

The `Integrations` class defines the following integration types:

| Integration Type | Description | Priority |
|------------------|-------------|----------|
| STABLE | Fully supported games | Highest |
| EXPERIMENTAL_ONLY | Experimental games not ready for stable | Medium |
| CONTRIB_ONLY | Community contributed games | Medium |
| CUSTOM_ONLY | User's custom integrations | Lowest |
| EXPERIMENTAL | Includes both EXPERIMENTAL_ONLY and STABLE | - |
| CONTRIB | Includes both CONTRIB_ONLY and STABLE | - |
| CUSTOM | Includes both CUSTOM_ONLY and STABLE | - |
| ALL | Includes all integration types | - |
| DEFAULT | Configurable default (initially set to STABLE) | - |

The system searches for game data across integration paths in a specific order, allowing newer integration types to override stable ones if needed.

```mermaid
flowchart TD
    subgraph "Integrations Class"
        Flag["Flag Enum Base"]
        IntegrationsEnum["Integrations Enum"]
        DefaultIntegrations["DefaultIntegrations Class"]
    end
    
    subgraph "Integration Methods"
        Paths["paths property"]
        AddCustomPath["add_custom_path()"]
        ClearCustomPaths["clear_custom_paths()"]
    end
    
    subgraph "Global Functions"
        AddIntegrations["add_integrations()"]
        AddCustomIntegration["add_custom_integration()"]
    end
    
    Flag --> IntegrationsEnum
    IntegrationsEnum --> Paths
    IntegrationsEnum --> AddCustomPath
    IntegrationsEnum --> ClearCustomPaths
    DefaultIntegrations --> IntegrationsEnum
    AddIntegrations --> DefaultIntegrations
    AddCustomIntegration --> DefaultIntegrations
    AddCustomIntegration --> AddCustomPath
```

Sources: [retro/data/__init__.py:46-130](), [retro/data/__init__.py:238-244](), [tests/test_paths.py:17-73]()

### Adding Custom Integrations

To add a custom integration path:

```python
# Add a custom integration path
retro.data.Integrations.add_custom_path('/path/to/custom/integration')

# Make custom integrations part of the default search path
retro.data.add_custom_integration('/path/to/custom/integration')
```

The system will then include this path when searching for game files.

Sources: [retro/data/__init__.py:107-114](), [retro/data/__init__.py:238-244](), [tests/test_paths.py:30-40]()

## Game Data Structure

Each game integration consists of several files organized in a specific directory structure:

```mermaid
graph TD
    subgraph "Game Directory Structure"
        BaseDir["data/[integration_type]/[game_name]/"]
        ROM["rom.[ext]"]
        DataJSON["data.json"]
        ScenarioJSON["scenario.json"]
        States["*.state"]
        SHA["rom.sha"]
        Metadata["metadata.json"]
        LuaScript["script.lua (optional)"]
    end
    
    BaseDir --> ROM
    BaseDir --> DataJSON
    BaseDir --> ScenarioJSON
    BaseDir --> States
    BaseDir --> SHA
    BaseDir --> Metadata
    BaseDir --> LuaScript
    
    subgraph "File Purposes"
        ROM_Purpose["Game ROM File"]
        DataJSON_Purpose["Memory Addresses and Types"]
        ScenarioJSON_Purpose["Reward Functions and Done Conditions"]
        States_Purpose["Initial Game States"]
        SHA_Purpose["SHA-1 Hashes for ROM Verification"]
        Metadata_Purpose["Default State and Whitelist"]
        LuaScript_Purpose["Custom Script Functionality"]
    end
    
    ROM --> ROM_Purpose
    DataJSON --> DataJSON_Purpose
    ScenarioJSON --> ScenarioJSON_Purpose
    States --> States_Purpose
    SHA --> SHA_Purpose
    Metadata --> Metadata_Purpose
    LuaScript --> LuaScript_Purpose
```

Sources: [retro/data/__init__.py:266-286](), [retro/testing/tools.py:20-34]()

### GameData Class

The `GameData` class provides access to game data and scenario data:

```mermaid
classDiagram
    class GameDataGlue {
        +load(data_path, scenario_path)
        +lookup_value(name)
        +set_value(name, value)
        +get_variable(name)
        +set_variable(name, value)
        +remove_variable(name)
        +list_variables()
        +search(name, value)
        +delta_search(name, op, ref)
        +get_search(name)
        +list_searches()
        +remove_search(name)
        +load_searches(name)
        +save_searches(name)
    }
    
    class GameData {
        +__init__(game, data, scenario, inttype)
        +__getitem__(name)
        +__setitem__(name, value)
        +searches
        +vars
    }
    
    class Variables {
        +__init__(data)
        +__getitem__(name)
        +__setitem__(name, value)
        +__delitem__(name)
        +__iter__()
        +__contains__(name)
    }
    
    class SearchListHandle {
        +__init__(data)
        +__getitem__(name)
        +__delitem__(name)
        +__iter__()
        +__contains__(name)
        +load(name)
        +save(name)
    }
    
    class SearchHandle {
        +__init__(data, name)
        +search(value)
        +delta(op, ref)
    }
    
    GameDataGlue <|-- GameData
    GameData --> Variables : vars
    GameData --> SearchListHandle : searches
    SearchListHandle --> SearchHandle
```

Sources: [retro/data/__init__.py:133-235]()

## Data Path Management

The data management system provides functions to locate game files based on integration types:

### Data Path Functions

| Function | Description |
|----------|-------------|
| `path(hint=DATA_PATH)` | Returns the base path for all game data |
| `get_file_path(game, file, inttype)` | Returns the path to a specific file for a game |
| `get_romfile_path(game, inttype)` | Returns the path to a game's ROM file |
| `list_games(inttype)` | Lists all available games for a given integration type |
| `list_states(game, inttype)` | Lists all available states for a game |
| `list_scenarios(game, inttype)` | Lists all available scenarios for a game |

```mermaid
flowchart TD
    subgraph "Path Resolution Process"
        GameName["Game Name (e.g. 'Airstriker-Genesis')"]
        FileName["File Name (e.g. 'data.json')"]
        IntType["Integration Type (e.g. STABLE)"]
        
        PathFunc["path()"]
        GetFilePathFunc["get_file_path()"]
        
        IntPaths["Integration Paths Property"]
        CheckPath["Check Each Path"]
        ReturnPath["Return First Existing Path"]
    end
    
    GameName --> GetFilePathFunc
    FileName --> GetFilePathFunc
    IntType --> GetFilePathFunc
    GetFilePathFunc --> PathFunc
    PathFunc --> DATA_PATH["/path/to/retro/data"]
    IntType --> IntPaths
    IntPaths --> CheckPath
    DATA_PATH --> CheckPath
    CheckPath --> ReturnPath
```

Sources: [retro/data/__init__.py:259-330]()

## ROM Management

The ROM management system handles importing, verifying, and managing ROM files.

### ROM Import

Gym Retro provides tools to import ROMs from external locations:

```mermaid
flowchart TD
    subgraph "ROM Import Process"
        ImportPath["import_path.py"]
        MergeFunc["merge()"]
        
        FindROMs["Find ROMs in Path"]
        CheckZip["Check ZIP Files"]
        GroomROM["groom_rom()"]
        GetHashes["get_known_hashes()"]
        VerifySHA["Check SHA-1 Hash"]
        CopyROM["Copy ROM to Game Dir"]
    end
    
    ImportPath --> FindROMs
    FindROMs --> CheckZip
    FindROMs --> GroomROM
    MergeFunc --> GroomROM
    GroomROM --> GetHashes
    GetHashes --> VerifySHA
    VerifySHA --> CopyROM
```

Sources: [retro/data/__init__.py:333-423](), [retro/scripts/import_path.py:1-58](), [docs/getting_started.rst:97-110]()

### Hash Verification

ROMs are verified using SHA-1 hashes stored in `rom.sha` files:

```mermaid
flowchart TD
    subgraph "Hash Verification Process"
        VerifyHash["verify_hash()"]
        ROMPath["Get ROM Path"]
        System["Determine System"]
        ReadSHA["Read Expected Hashes"]
        CalcSHA["Calculate Actual Hash"]
        Compare["Compare Hashes"]
        Result["Return Result"]
    end
    
    VerifyHash --> ROMPath
    ROMPath --> System
    VerifyHash --> ReadSHA
    System --> CalcSHA
    ReadSHA --> Compare
    CalcSHA --> Compare
    Compare --> Result
```

Sources: [retro/data/__init__.py:369-384](), [tests/data/test_roms.py:6-8]()

### Command-Line Import Tools

Two main command-line tools are provided for importing ROMs:

1. `python -m retro.import` - Import ROMs from a specified directory
2. `python -m retro.scripts.import_path` - More advanced tool to recursively scan directories and ZIP files

These tools automatically verify ROM hashes and place valid ROMs in the correct location within the integration directory structure.

Example usage:
```shell
python -m retro.import /path/to/rom/directory
```

Sources: [retro/scripts/import_path.py:19-52](), [docs/getting_started.rst:102-108]()

## Common Usage Patterns

### Basic Game Data Access

```python
import retro

# List available games
games = retro.data.list_games()
print(games)  # ['Airstriker-Genesis', 'Asteroid-Atari2600', ...]

# List available states for a game
states = retro.data.list_states('Airstriker-Genesis')
print(states)  # ['Level1', 'Level2', ...]

# Get path to a game file
data_path = retro.data.get_file_path('Airstriker-Genesis', 'data.json')

# Load game data
game_data = retro.data.GameData('Airstriker-Genesis')
```

### Working with Custom Integrations

```python
import retro

# Add a custom integration path
retro.data.Integrations.add_custom_path('/path/to/custom/games')

# Make custom integrations part of the default search path
retro.data.add_custom_integration('/path/to/custom/games')

# Create environment with custom integration
env = retro.make('CustomGame-Nes', inttype=retro.data.Integrations.CUSTOM)

# Reset path to only use stable integrations
retro.data.DefaultIntegrations.reset()
```

Sources: [retro/data/__init__.py:238-244](), [tests/test_paths.py:43-56]()

## Integration with Environment Creation

The data management system integrates with environment creation through the `retro.make()` function:

```mermaid
flowchart TD
    subgraph "Environment Creation"
        MakeFunc["retro.make()"]
        GetROMPath["get_romfile_path()"]
        GetDataPath["get_file_path('data.json')"]
        GetScenarioPath["get_file_path('scenario.json')"]
        GameDataClass["GameData"]
        RetroEnv["RetroEnv"]
    end
    
    MakeFunc --> GetROMPath
    MakeFunc --> GetDataPath
    MakeFunc --> GetScenarioPath
    GetDataPath --> GameDataClass
    GetScenarioPath --> GameDataClass
    GetROMPath --> RetroEnv
    GameDataClass --> RetroEnv
```

Sources: [retro/data/__init__.py:133-156]()

---

# Page: Game Data Structure

# Game Data Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting_started.rst](docs/getting_started.rst)
- [retro/data/__init__.py](retro/data/__init__.py)
- [retro/data/experimental/BarbieGameGirl-GameBoy/Level1.state](retro/data/experimental/BarbieGameGirl-GameBoy/Level1.state)
- [retro/data/experimental/BarbieGameGirl-GameBoy/data.json](retro/data/experimental/BarbieGameGirl-GameBoy/data.json)
- [retro/data/experimental/BarbieGameGirl-GameBoy/metadata.json](retro/data/experimental/BarbieGameGirl-GameBoy/metadata.json)
- [retro/data/experimental/BarbieGameGirl-GameBoy/notes.txt](retro/data/experimental/BarbieGameGirl-GameBoy/notes.txt)
- [retro/data/experimental/BarbieGameGirl-GameBoy/rom.sha](retro/data/experimental/BarbieGameGirl-GameBoy/rom.sha)
- [retro/data/experimental/BarbieGameGirl-GameBoy/scenario.json](retro/data/experimental/BarbieGameGirl-GameBoy/scenario.json)
- [retro/data/stable/Skiing-Atari2600/Start.state](retro/data/stable/Skiing-Atari2600/Start.state)
- [retro/data/stable/Skiing-Atari2600/scenario.json](retro/data/stable/Skiing-Atari2600/scenario.json)
- [retro/scripts/import_path.py](retro/scripts/import_path.py)
- [tests/test_paths.py](tests/test_paths.py)

</details>



This document describes the organization and structure of game data in Gym Retro. It explains how game files are organized, the integration types used to manage different sources of game data, and how the system locates and accesses these files. For information about importing ROMs, see [ROM Import and Management](#5.2).

## Directory Organization

Gym Retro organizes game data in a hierarchical directory structure. Each game is contained in its own directory, which includes the ROM file, integration data, and other required files.

```mermaid
graph TD
    subgraph "Data Directory Structure"
        DataRoot["Data Root"]
        
        Stable["stable/"]
        Experimental["experimental/"]
        Contrib["contrib/"]
        Custom["custom/"]
        
        Game1["GameName-SystemName/"]
        Game2["OtherGame-SystemName/"]
        
        RomFile["rom.ext"]
        RomSha["rom.sha"]
        DataJson["data.json"]
        ScenarioJson["scenario.json"]
        MetadataJson["metadata.json"]
        StateFiles["*.state files"]
        LuaScripts["script.lua (optional)"]
        
        DataRoot --> Stable
        DataRoot --> Experimental
        DataRoot --> Contrib
        DataRoot --> Custom
        
        Stable --> Game1
        Stable --> Game2
        
        Game1 --> RomFile
        Game1 --> RomSha
        Game1 --> DataJson
        Game1 --> ScenarioJson
        Game1 --> MetadataJson
        Game1 --> StateFiles
        Game1 --> LuaScripts
    end
```

Sources: [retro/data/__init__.py:38-39](), [retro/data/__init__.py:76-84](), [retro/data/experimental/BarbieGameGirl-GameBoy/](), [retro/data/stable/Skiing-Atari2600/]()

### Base Data Path

The base data path is determined in the `path()` function, with the default being the `DATA_PATH` defined in the module:

```python
DATA_PATH = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
```

Sources: [retro/data/__init__.py:39](), [retro/data/__init__.py:259-263]()

## Integration Types

Gym Retro uses different integration types to organize and prioritize game data from various sources. This provides flexibility for managing stable, experimental, contributed, and custom game integrations.

```mermaid
classDiagram
    class Integrations {
        STABLE = 1
        EXPERIMENTAL_ONLY = 2
        CONTRIB_ONLY = 4
        CUSTOM_ONLY = 8
        EXPERIMENTAL = EXPERIMENTAL_ONLY | STABLE
        CONTRIB = CONTRIB_ONLY | STABLE
        CUSTOM = CUSTOM_ONLY | STABLE
        ALL = STABLE | EXPERIMENTAL_ONLY | CONTRIB_ONLY | CUSTOM_ONLY
        DEFAULT = DefaultIntegrations()
        paths()
        add_custom_path(path)
        clear_custom_paths()
    }
    
    class DefaultIntegrations {
        DEFAULT: Integrations.STABLE
        add(extra)
        reset()
    }
    
    DefaultIntegrations -- Integrations : references
```

Sources: [retro/data/__init__.py:46-130](), [tests/test_paths.py:17-28]()

### Integration Hierarchy

The integration types form a hierarchy that determines the search order for game files:

| Integration Type   | Value | Paths                              | Description                                      |
|--------------------|-------|-----------------------------------|--------------------------------------------------|
| `STABLE`           | 1     | ['stable']                        | Well-tested, official integrations               |
| `EXPERIMENTAL_ONLY`| 2     | ['experimental']                  | Experimental integrations that may have issues   |
| `CONTRIB_ONLY`     | 4     | ['contrib']                       | Community-contributed integrations               |
| `CUSTOM_ONLY`      | 8     | [user-defined paths]              | User-added custom integrations                   |
| `EXPERIMENTAL`     | 3     | ['experimental', 'stable']        | Experimental + stable integrations               |
| `CONTRIB`          | 5     | ['contrib', 'stable']             | Contributed + stable integrations                |
| `CUSTOM`           | 9     | [user-defined paths, 'stable']    | Custom + stable integrations                     |
| `ALL`              | 15    | ['contrib', 'experimental', 'stable'] | All official integrations                     |
| `DEFAULT`          | -     | Starts as 'stable' (configurable) | Default integration type used when not specified |

Sources: [retro/data/__init__.py:76-86](), [tests/test_paths.py:17-57]()

## Game Data Files

Each game integration directory contains multiple files that define the game's behavior, memory structure, and scenarios.

```mermaid
graph LR
    subgraph "Game Directory Structure"
        Game["GameName-SystemName/"]
        
        ROM["rom.ext - ROM file"]
        SHA["rom.sha - SHA-1 hashes"]
        DataFile["data.json - Memory mapping"]
        ScenarioFile["scenario.json - Rewards & termination"]
        MetadataFile["metadata.json - Game metadata"]
        States["*.state - Saved states"]
        ScriptFile["script.lua - Custom scripts (optional)"]
        Notes["notes.txt - Additional notes (optional)"]
        
        Game --> ROM
        Game --> SHA
        Game --> DataFile
        Game --> ScenarioFile
        Game --> MetadataFile
        Game --> States
        Game --> ScriptFile
        Game --> Notes
    end
```

Sources: [retro/data/experimental/BarbieGameGirl-GameBoy/](), [retro/data/stable/Skiing-Atari2600/]()

### Required Files

| File            | Purpose                                                                      |
|-----------------|------------------------------------------------------------------------------|
| `rom.ext`       | The ROM file itself (extension varies by system, e.g., .nes, .md, .gb)       |
| `rom.sha`       | SHA-1 hashes of valid ROM files                                              |
| `data.json`     | Maps memory addresses to game variables                                      |
| `scenario.json` | Defines reward functions and termination conditions                          |
| `*.state`       | Saved game states for different starting points                              |

Sources: [retro/data/experimental/BarbieGameGirl-GameBoy/](), [retro/data/experimental/BarbieGameGirl-GameBoy/data.json](), [retro/data/stable/Skiing-Atari2600/scenario.json]()

### Optional Files

| File            | Purpose                                                    |
|-----------------|-----------------------------------------------------------|
| `metadata.json` | Contains metadata about the game, default states, and run history |
| `script.lua`    | Custom Lua scripts for complex reward functions           |
| `notes.txt`     | Documentation and notes about the integration             |

Sources: [retro/data/experimental/BarbieGameGirl-GameBoy/metadata.json](), [retro/data/experimental/BarbieGameGirl-GameBoy/notes.txt]()

## Data File Formats

### data.json

The `data.json` file maps memory addresses to game variables that can be used in reward functions and termination conditions:

```json
{
  "info": {
    "lives": {
      "address": 56724,
      "type": "|u1"
    },
    "score0": {
      "address": 56716,
      "type": "|u1"
    }
    // More variables...
  }
}
```

Data types are specified using a notation where:
- The first character denotes endianness: `<` for little-endian, `>` for big-endian, `|` for none
- The second character denotes the data type: `u` for unsigned, `i` for signed, `f` for float
- The number denotes the byte size: `1`, `2`, `4`, or `8`

Sources: [retro/data/experimental/BarbieGameGirl-GameBoy/data.json]()

### scenario.json

The `scenario.json` file defines reward functions and termination conditions:

```json
{
  "done": {
    "variables": {
      "lives": {
        "op": "equal",
        "reference": 1
      }
    }
  },
  "reward": {
    "variables": {
      "score0": {
        "penalty": 1.0,
        "reward": 1.0
      }
      // More reward variables...
    }
  },
  "actions": [
    [[], ["UP"], ["DOWN"]],
    [[], ["LEFT"], ["RIGHT"]],
    [[]]
  ]
}
```

Sources: [retro/data/stable/Skiing-Atari2600/scenario.json](), [retro/data/experimental/BarbieGameGirl-GameBoy/scenario.json]()

### metadata.json

The `metadata.json` file contains metadata about the game, default states, and performance history:

```json
{
  "default_state": "Level1",
  "states": {
    "Level1": {
      "runs": [
        {
          "name": "ppo-10M",
          "agent": "ppo",
          "hyperparameters": {
            "timesteps": 10000000,
            "time_limit": 4500
          },
          "rewards": {
            "mean": 82.37101839389861,
            "first_10_mean": 1312.5,
            "final_10_mean": 0.0,
            "median": 0.0,
            "max": 5730.0
          },
          "tags": [
            "stuck",
            "trivial"
          ]
        }
      ]
    }
  }
}
```

Sources: [retro/data/experimental/BarbieGameGirl-GameBoy/metadata.json]()

## Data Management System

The core of the game data management system consists of the `GameData` class and the `Integrations` class, which work together to locate and load game data.

```mermaid
flowchart TB
    subgraph "Game Data Management System"
        MakeEnv["retro.make()"]
        
        GameData["GameData class"]
        GameDataGlue["GameDataGlue (C++ binding)"]
        Integrations["Integrations class"]
        FileFunctions["File path resolution functions"]
        
        MakeEnv --> GameData
        GameData -.-> GameDataGlue
        GameData --> FileFunctions
        FileFunctions --> Integrations
        
        GameData -- "loads" --> DataJson["data.json"]
        GameData -- "loads" --> ScenarioJson["scenario.json"]
        GameData -- "handles" --> Variables["Game variables"]
        GameData -- "handles" --> Searches["Memory searches"]
    end
```

Sources: [retro/data/__init__.py:133-235](), [retro/data/__init__.py:76-130](), [retro/data/__init__.py:266-288]()

### GameData Class

The `GameData` class is the primary interface for loading and accessing game data:

```python
class GameData(GameDataGlue):
    def __init__(self, game=None, data=None, scenario=None, inttype=Integrations.DEFAULT):
        # Loads game data and scenario
        
    def __getitem__(self, name):
        # Access values by name
        
    def __setitem__(self, name, value):
        # Set values by name
        
    @property
    def searches(self):
        # Access memory searches
        
    @property
    def vars(self):
        # Access game variables
```

This class provides access to variables defined in `data.json` and search functionality for memory exploration.

Sources: [retro/data/__init__.py:133-167](), [retro/data/__init__.py:170-191](), [retro/data/__init__.py:194-235]()

### File Path Resolution

Gym Retro uses several functions to locate game files across different integration directories:

```python
def path(hint=DATA_PATH):
    # Returns the base data path
    
def get_file_path(game, file, inttype=Integrations.DEFAULT):
    # Resolves the path to a specific game file
    
def get_romfile_path(game, inttype=Integrations.DEFAULT):
    # Resolves the path to a game's ROM file
```

The system searches through each path in the specified integration type until it finds the requested file.

Sources: [retro/data/__init__.py:259-263](), [retro/data/__init__.py:266-288]()

## ROM Management

Gym Retro includes tools for verifying ROMs and importing them into the correct locations:

```mermaid
flowchart LR
    subgraph "ROM Management System"
        ImportPath["import_path.py"]
        MergeFunction["merge() function"]
        VerifyHash["verify_hash() function"]
        
        UserROMs["User ROM files"]
        KnownHashes["Known SHA-1 hashes"]
        GameDirs["Game directories"]
        
        UserROMs --> ImportPath
        ImportPath --> VerifyHash
        VerifyHash --> KnownHashes
        KnownHashes --> MergeFunction
        MergeFunction --> GameDirs
    end
```

Sources: [retro/scripts/import_path.py](), [retro/data/__init__.py:385-423]()

### ROM Verification

The `verify_hash()` function checks if a ROM file matches the expected SHA-1 hash:

```python
def verify_hash(game, inttype=Integrations.DEFAULT):
    # Verifies that a ROM's SHA-1 hash matches one in rom.sha
```

Sources: [retro/data/__init__.py:370-384]()

### ROM Importing

The `merge()` function and `import_path.py` script handle importing ROMs into the correct game directories:

```python
def merge(*args, quiet=True):
    # Imports ROM files into appropriate game directories
```

Sources: [retro/data/__init__.py:405-423](), [retro/scripts/import_path.py:19-52]()

## Integration Management

Gym Retro provides functions for managing custom integrations:

```python
def add_integrations(integrations):
    # Adds integration types to the default set
    
def add_custom_integration(path):
    # Adds a custom integration path
```

Custom integrations allow users to use their own game data directories without modifying the core package.

Sources: [retro/data/__init__.py:238-244](), [tests/test_paths.py:30-57]()

---

# Page: ROM Import and Management

# ROM Import and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting_started.rst](docs/getting_started.rst)
- [retro/data/__init__.py](retro/data/__init__.py)
- [retro/import/__init__.py](retro/import/__init__.py)
- [retro/import/__main__.py](retro/import/__main__.py)
- [retro/import/sega_classics.py](retro/import/sega_classics.py)
- [retro/scripts/__init__.py](retro/scripts/__init__.py)
- [retro/scripts/import_path.py](retro/scripts/import_path.py)
- [scripts/import.py](scripts/import.py)
- [scripts/import_sega_classics.py](scripts/import_sega_classics.py)
- [scripts/playback_movie.py](scripts/playback_movie.py)
- [tests/test_paths.py](tests/test_paths.py)

</details>



This document explains how Gym Retro handles importing, verifying, and managing ROM files. This system is crucial for adding game ROMs to the framework and making them available for use in reinforcement learning environments. For information about game data structures and integration files, see [Game Data Structure](#5.1).

## Overview of ROM Management

Gym Retro requires ROMs to create game environments but doesn't include most ROMs due to copyright restrictions. The framework provides tools to import your legally obtained ROMs and verify their integrity through SHA-1 hash verification.

```mermaid
flowchart TD
    subgraph "ROM Sources"
        UserROMs["User ROMs"]
        ZipFiles["ZIP Archives"]
        SegaClassics["Sega Classics"]
    end

    subgraph "Import Tools"
        ImportPath["import_path.py"]
        ImportSega["import_sega_classics.py"]
        MergeFunc["merge() Function"]
    end

    subgraph "Verification"
        GroomROM["groom_rom()"]
        HashCheck["verify_hash()"]
        KnownHashes["get_known_hashes()"]
    end

    subgraph "Storage System"
        IntegrationsClass["Integrations Class"]
        DataPath["Data Directories"]
        GameDirs["Game Directories"]
    end

    UserROMs -->|"python -m retro.import"| ImportPath
    ZipFiles -->|"Extract & Process"| ImportPath
    SegaClassics -->|"Sega Classics Extractor"| ImportSega
    
    ImportPath --> GroomROM
    ImportSega --> GroomROM
    MergeFunc --> GroomROM
    
    GroomROM -->|"Generate SHA-1"| HashCheck
    HashCheck -->|"Verify against"| KnownHashes
    
    HashCheck -->|"Store at correct location"| DataPath
    KnownHashes --> IntegrationsClass
    IntegrationsClass -->|"Manages paths"| DataPath
    DataPath -->|"Contains"| GameDirs
```

Sources: [retro/data/__init__.py:366-367](), [retro/data/__init__.py:402-403](), [retro/scripts/import_path.py:18-52]()

## Integration Types

ROM files in Gym Retro are organized into different integration categories that indicate their stability and source. The `Integrations` class defined in `retro/data/__init__.py` manages these integration types as a Flag-based enum.

```mermaid
classDiagram
    class Integrations {
        <<Flag>>
        STABLE = 1
        EXPERIMENTAL_ONLY = 2
        CONTRIB_ONLY = 4
        CUSTOM_ONLY = 8
        EXPERIMENTAL = EXPERIMENTAL_ONLY | STABLE
        CONTRIB = CONTRIB_ONLY | STABLE
        CUSTOM = CUSTOM_ONLY | STABLE
        ALL = STABLE | EXPERIMENTAL_ONLY | CONTRIB_ONLY | CUSTOM_ONLY
        DEFAULT = DefaultIntegrations()
        paths(property)
        add_custom_path(path)
        clear_custom_paths()
    }
    
    class DefaultIntegrations {
        DEFAULT
        add(extra)
        reset()
    }
    
    DefaultIntegrations --|> Integrations : "controls default\nbehavior"
```

Each integration type corresponds to a directory path in the data folder:

| Integration Flag | Path | Description |
|------------------|------|-------------|
| `STABLE` | `stable/` | Well-tested, reliable game integrations |
| `EXPERIMENTAL_ONLY` | `experimental/` | In-development integrations |
| `CONTRIB_ONLY` | `contrib/` | Community-contributed integrations |
| `CUSTOM_ONLY` | Custom paths | User-defined integration paths |

The combined flags like `EXPERIMENTAL` include both the specific category and `STABLE`, allowing functions to search both paths.

Sources: [retro/data/__init__.py:76-130](), [tests/test_paths.py:17-28]()

## ROM Import Processes

Gym Retro provides three main methods for importing ROMs:

### 1. Command-line Import Tool

The most user-friendly way to import ROMs is through the command-line tool:

```
python -m retro.import /path/to/your/ROMs/directory/
```

This script recursively searches the specified directory for ROM files, including inside ZIP archives, and matches them against known SHA-1 hashes.

```mermaid
flowchart TD
    Start["Start"] --> ScanDir["Scan Directory"]
    ScanDir --> ProcessFile["Process File"]
    ProcessFile --> IsZip{"Is ZIP?"}
    
    IsZip -->|"Yes"| ExtractZip["Extract ZIP Contents"]
    ExtractZip --> ProcessZipEntry["Process ZIP Entry"]
    ProcessZipEntry --> IsInnerZip{"Is ZIP?"}
    IsInnerZip -->|"Yes"| ExtractZip
    IsInnerZip -->|"No"| GroomROM
    
    IsZip -->|"No"| GroomROM["groom_rom()"]
    GroomROM --> GetHash["Calculate SHA-1 hash"]
    GetHash --> CheckHash{"Known hash?"}
    
    CheckHash -->|"Yes"| GetGameInfo["Get game, ext, path"]
    GetGameInfo --> WriteToDest["Write to destination"]
    WriteToDest --> NextFile["Process next file"]
    NextFile --> ProcessFile
    
    CheckHash -->|"No"| NextFile
    
    ProcessFile -->|"No more files"| End["End"]
```

Sources: [retro/scripts/import_path.py:18-52](), [retro/import/__main__.py:1-4]()

### 2. Programmatic Import with `merge()`

For programmatic import, the `merge()` function can be used directly:

```python
import retro.data
retro.data.merge('path/to/rom1.md', 'path/to/rom2.nes', quiet=False)
```

The function processes each provided ROM file and copies valid ROMs to their appropriate locations.

Sources: [retro/data/__init__.py:405-423]()

### 3. Sega Classics Import

For users who own the Sega Classics collection, there's a specialized import tool:

```
python -m retro.import.sega_classics
```

This script extracts ROMs from the Sega Classics collection and imports them into Gym Retro.

Sources: [scripts/import_sega_classics.py:1-4](), [retro/import/sega_classics.py:1-4]()

## ROM Verification

Gym Retro verifies ROM integrity through SHA-1 hash comparison.

### Hash Verification Process

```mermaid
flowchart TD
    Start["verify_hash()"] --> GetROMPath["Get ROM file path"]
    GetROMPath --> GetSystem["Identify emulator system"]
    GetSystem --> ReadSHAFile["Read expected SHA-1 values"]
    ReadSHAFile --> ProcessROM["Process ROM file"]
    
    ProcessROM --> IsNES{"Is NES ROM?"}
    IsNES -->|"Yes"| SkipHeader["Skip 16-byte header"]
    IsNES -->|"No"| ReadContent["Read file content"]
    
    SkipHeader --> ReadContent
    ReadContent --> CalculateSHA["Calculate SHA-1 hash"]
    CalculateSHA --> CompareHashes{"Hash matches?"}
    
    CompareHashes -->|"Yes"| Success["Return empty errors list"]
    CompareHashes -->|"No"| Error["Return error with game name"]
```

Each game integration includes a `rom.sha` file containing one or more valid SHA-1 hash values for the game's ROM. The verification process reads this file and compares it against the calculated hash of the imported ROM.

Sources: [retro/data/__init__.py:370-384]()

### ROM Grooming

Before verification, ROMs may need "grooming" to handle format-specific quirks:

1. For SMD (Super Magic Drive) files: Parse the header and rearrange the data blocks
2. For NES files: Separate the header for hash calculation
3. For all files: Apply size limits (32 MiB maximum)

This processing ensures consistent hash calculation and compatibility with the emulator cores.

Sources: [retro/data/__init__.py:333-367]()

## ROM File Structure and Organization

The imported ROMs are organized in a structured directory hierarchy based on integration types:

```mermaid
graph TD
    RetroData["Retro Data Directory"] --> IntTypes["Integration Types"]
    IntTypes --> Stable["stable/"]
    IntTypes --> Experimental["experimental/"]
    IntTypes --> Contrib["contrib/"]
    IntTypes --> CustomPaths["custom paths/"]
    
    Stable --> GameDirs1["Game-Platform Directories"]
    Experimental --> GameDirs2["Game-Platform Directories"]
    Contrib --> GameDirs3["Game-Platform Directories"]
    CustomPaths --> GameDirs4["Game-Platform Directories"]
    
    GameDirs1 --> Files1["Game Files"]
    GameDirs2 --> Files2["Game Files"]
    GameDirs3 --> Files3["Game Files"]
    GameDirs4 --> Files4["Game Files"]
    
    Files1 --> ROMFile["rom.{ext}"]
    Files1 --> SHAFile["rom.sha"]
    Files1 --> DataFile["data.json"]
    Files1 --> ScenarioFile["scenario.json"]
    Files1 --> StateFiles["*.state"]
```

Each game is stored in a directory named in the format `GameName-Platform`:

| File | Purpose |
|------|---------|
| `rom.{ext}` | The actual ROM file with platform-specific extension |
| `rom.sha` | Text file with valid SHA-1 hashes for the ROM |
| `data.json` | Memory address definitions for game variables |
| `scenario.json` | Reward functions and episode termination conditions |
| `*.state` | Saved states for starting points |

Sources: [retro/data/__init__.py:259-276](), [retro/data/__init__.py:284-288]()

## API for ROM Management

Gym Retro provides several functions for working with ROMs programmatically:

### 1. Path and File Access

```python
# Get the data directory path
base_path = retro.data.path()

# Get path to a specific game file
file_path = retro.data.get_file_path(game='Airstriker-Genesis', 
                                     file='data.json', 
                                     inttype=retro.data.Integrations.STABLE)

# Get path to a game's ROM file
rom_path = retro.data.get_romfile_path(game='Airstriker-Genesis')
```

### 2. Game Listing and Management

```python
# List all available games
games = retro.data.list_games()

# List available states for a game
states = retro.data.list_states('Airstriker-Genesis')

# List available scenarios for a game
scenarios = retro.data.list_scenarios('Airstriker-Genesis')

# Add a custom integration path
retro.data.add_custom_integration('/path/to/custom/games')
```

### 3. Integration Management

To add or modify integration types:

```python
# Use specific integration types 
env = retro.make(game='CustomGame', inttype=retro.data.Integrations.CUSTOM)

# Add experimental integrations to the default set
retro.data.add_integrations(retro.data.Integrations.EXPERIMENTAL_ONLY)

# Reset to default integrations (just STABLE)
retro.data.DefaultIntegrations.reset()
```

Sources: [retro/data/__init__.py:259-312](), [retro/data/__init__.py:238-244](), [tests/test_paths.py:30-52]()

## Examples of ROM Import Usage

### Basic ROM Import

```bash
# Import all ROMs from a directory
python -m retro.import /path/to/roms/

# Import specific ROM files
python3 -c "import retro.data; retro.data.merge('rom1.md', 'rom2.nes')"
```

### Working with Custom Integrations

```python
import retro
import retro.data

# Add a custom integration path
retro.data.add_custom_integration('/path/to/custom/games')

# List games including custom integrations
games = retro.data.list_games(inttype=retro.data.Integrations.CUSTOM)

# Create environment using custom integration
env = retro.make(game='MyCustomGame', inttype=retro.data.Integrations.CUSTOM)
```

Sources: [docs/getting_started.rst:97-110](), [retro/data/__init__.py:238-244]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [docker/build_images.sh](docker/build_images.sh)
- [docs/conf.py](docs/conf.py)
- [docs/developing.rst](docs/developing.rst)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [retro/enums.py](retro/enums.py)

</details>



This document provides guidance for developers who want to contribute to Gym Retro, a framework that turns classic video games into reinforcement learning environments. It covers building from source, understanding the project architecture, adding new games, and extending the system with new emulator cores. For information about using Gym Retro as a reinforcement learning environment, see [Overview](#1).

## Project Status and Contribution Scope

Gym Retro is in "Maintenance" status, which means it's in a stable state primarily receiving bug fixes and minor updates. Contributions that align with this status are most welcome, including:

- Bug fixes and minor improvements
- New game integrations
- Documentation enhancements
- Compatibility improvements
- New emulator core support

For information on specific integration file formats, see [Integration Files Format](#3.1). For details on working with ROMs, see [ROM Import and Management](#5.2).

## Development Environment Setup

To contribute to Gym Retro, you'll need to build the project from source. This section provides instructions for setting up your development environment.

### Development Environment Setup Process

Below is an overview of the typical development environment setup process:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Prerequisites"]
    B --> C["Build Gym Retro"]
    C --> D["Install in Development Mode"]
    D --> E["Make and Test Changes"]
    E --> F["Submit Contribution"]
```

### Prerequisites

Building Gym Retro requires at least gcc 5 or clang 3.4, along with CMake. You can install CMake through your package manager, download from the official site, or install via pip with `pip3 install cmake`.

Platform-specific prerequisites are detailed below.

#### Platform-Specific Requirements

| Platform | Requirements |
|----------|--------------|
| **macOS** | `brew install pkg-config lua@5.1` (LuaJIT doesn't work properly on macOS)<br>For Mojave (10.14), you may need to install macOS SDK headers |
| **Windows** | Git (configured to use from Command Prompt)<br>MSYS2 x86_64 with specific setup<br>See detailed instructions below |
| **Linux** | `sudo apt-get install zlib1g-dev` |

##### Windows Setup Details

After installing MSYS2, open an MSYS2 MinGW 64-bit prompt and run:
```
pacman -Sy make mingw-w64-x86_64-gcc
```

Then open a Git CMD prompt and run:
```
path %PATH%;C:\msys64\mingw64\bin;C:\msys64\usr\bin
set MSYSTEM=MINGW64
```

### Building Process

Once you have the prerequisites installed, build Gym Retro with:

```
git clone https://github.com/openai/retro.git gym-retro
cd gym-retro
pip3 install -e .
```

This installs Gym Retro in development mode, allowing you to modify the code and see changes immediately.

Sources: [docs/developing.rst:8-69](), [README.md:7-20]()

## Building the Integration UI

The Integration UI is a tool for creating and managing game integrations. Building it requires additional steps after building Gym Retro from source.

### UI Build Instructions by Platform

#### macOS

```
brew install pkg-config capnp lua@5.1 qt5
cmake . -DCMAKE_PREFIX_PATH=/usr/local/opt/qt -DBUILD_UI=ON -UPYLIB_DIRECTORY
make -j$(sysctl hw.ncpu | cut -d: -f2)
open "Gym Retro Integration.app"
```

#### Linux

```
sudo apt-get install capnproto libcapnp-dev libqt5opengl5-dev qtbase5-dev zlib1g-dev
cmake . -DBUILD_UI=ON -UPYLIB_DIRECTORY
make -j$(grep -c ^processor /proc/cpuinfo)
./gym-retro-integration
```

#### Windows

Building the UI from source on Windows is currently difficult to configure. Docker containers for cross-compiling are available at `openai/travis-build`.

Sources: [docs/developing.rst:70-102]()

## Project Architecture for Contributors

Understanding Gym Retro's architecture is essential for effective contribution. The diagram below shows key components that developers might interact with:

```mermaid
graph TD
    subgraph "Developer Interface"
        RetroEnv["retro.RetroEnv Class"]
        Make["retro.make() Function"]
        Data["retro.data Module"]
        Tests["Test Suite"]
        BuildSystem["CMake Build System"]
    end
    
    subgraph "C++ Core"
        EmulatorCore["Emulator Core"]
        MemoryMgmt["Memory Management"]
        LibretroAPI["Libretro API"]
        PythonBindings["Python Bindings"]
    end
    
    subgraph "Game Data"
        IntegrationsSystem["Integrations Class"]
        GameDataClass["GameData Class"]
        ScenarioClass["Scenario Class"]
    end
    
    subgraph "Tools"
        IntegrationUI["Integration UI"]
        MoviePlayback["Movie Playback"]
    end
    
    RetroEnv --> PythonBindings
    PythonBindings --> EmulatorCore
    PythonBindings --> MemoryMgmt
    Make --> RetroEnv
    Data --> IntegrationsSystem
    IntegrationsSystem --> GameDataClass
    GameDataClass --> ScenarioClass
    
    BuildSystem --> EmulatorCore
    BuildSystem --> PythonBindings
    BuildSystem --> IntegrationUI
    
    Tests --> RetroEnv
    Tests --> EmulatorCore
    
    IntegrationUI --> GameDataClass
    IntegrationUI --> ScenarioClass
    MoviePlayback --> EmulatorCore
```

### Key Components for Development

1. **Python Interface**: Primary entry point via `retro.RetroEnv` and `retro.make()`
2. **C++ Core**: Handles emulation through Libretro API and manages memory access
3. **Game Data System**: Manages game integrations, memory addresses, and scenarios
4. **Tools**: Includes the Integration UI for creating/testing integrations

Sources: [README.md:21-24](), [CHANGES.md:29-46]()

## Contribution Workflow

When contributing to Gym Retro, follow this standard workflow:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Your Fork"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Commit Changes"]
    F --> G["Push to Your Fork"]
    G --> H["Create Pull Request"]
    H --> I["Address Review Feedback"]
    I --> J["Changes Merged"]
```

### Contribution Guidelines

1. **Code Style**: Follow the existing code style in the project
2. **Testing**: Include tests for new code and ensure existing tests pass
3. **Documentation**: Update documentation to reflect your changes
4. **Pull Requests**: Create focused PRs that address specific issues

Sources: [README.md:31-33]()

## Adding New Games

One of the most common contributions is adding new game integrations. Gym Retro supports approximately 1000 games, but there's always room for more.

```mermaid
flowchart TD
    A["Obtain ROM"] --> B["Verify ROM Hash"]
    B --> C["Create Integration Files"]
    C --> D["Test Integration"]
    D --> E["Submit Pull Request"]
    
    subgraph "Integration Files"
        F["data.json - Memory Addresses"]
        G["scenario.json - Rewards & Done Conditions"]
        H["metadata.json - Game Info"]
        I["State Files (.state) - Starting Points"]
    end
    
    C --> F
    C --> G
    C --> H
    C --> I
```

### Integration Process

1. **Obtain ROM**: You must obtain the ROM yourself; they're not included in Gym Retro
2. **Verify ROM**: Ensure your ROM's hash matches those in the integration files
3. **Create Integration Files**: Define memory addresses, rewards, and done conditions
4. **Test**: Use the Integration UI to test your integration thoroughly

### Integration Directories

Gym Retro has multiple integration directories with different stability levels:

| Directory | Purpose |
|-----------|---------|
| `stable` | Well-tested, reliable integrations |
| `experimental` | Newer or less-tested integrations |
| `contrib` | Community-contributed integrations |
| Custom directories | User-defined integration locations |

Sources: [README.md:21-23](), [CHANGES.md:20-26]()

## Adding New Emulator Cores

Gym Retro supports several emulator cores through the Libretro API. Adding a new core involves:

```mermaid
flowchart TD
    A["Implement Libretro API"] --> B["Add Core to CMake Build"]
    B --> C["Add Core to System List"]
    C --> D["Test with ROMs"]
    D --> E["Document License Info"]
    E --> F["Submit Pull Request"]
```

### Supported Emulator Systems

Gym Retro currently supports:
- Atari 2600 (via Stella)
- TurboGrafx-16/PC Engine (via Mednafen/Beetle PCE Fast)
- Game Boy/Game Boy Color (via gambatte)
- Game Boy Advance (via mGBA)
- Nintendo Entertainment System (via FCEUmm)
- Super Nintendo Entertainment System (via Snes9x)
- GameGear, Genesis/Mega Drive, Master System (via Genesis Plus GX)

When adding a new core, ensure you document its license in the LICENSES.md file.

Sources: [README.md:39-55]()

## Cross-Platform Considerations

Gym Retro supports Windows, macOS, and Linux, requiring specific considerations for each platform:

| Platform | Supported Versions | Build Considerations |
|----------|-------------------|----------------------|
| Windows | 7, 8, 10 | MSYS2 environment, mingw-w64 compiler |
| macOS | 10.13, 10.14 | Lua 5.1 instead of LuaJIT, potential header issues |
| Linux | manylinux1 | Standard build process with zlib dependencies |

All platforms require a CPU with SSSE3 or better instruction support.

Sources: [README.md:7-13](), [docs/developing.rst:20-59]()

## Documentation Development

Documentation improvements are welcome contributions. Gym Retro uses Sphinx for documentation:

1. Documentation source is in the `docs/` directory
2. Written in reStructuredText (.rst) format
3. Can be built locally to test changes
4. Published to Read the Docs

To build documentation locally:
```
cd docs
pip install -r requirements.txt
make html
```

The documentation will be built in `docs/_build/html/`.

Sources: [docs/conf.py:1-183](), [docs/index.rst:1-12]()

## Working with Docker for Development

For consistent development environments, especially for cross-platform building, Gym Retro provides Docker containers:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Use Docker Container"]
    B --> C["Build in Container"]
    C --> D["Test in Container"]
    D --> E["Export Built Artifacts"]
```

The `openai/retro-build:linux-v2` and `openai/retro-build:win64-v2` containers provide pre-configured environments for building on Linux and Windows respectively.

Sources: [docker/build_images.sh:1-8]()

---

By following this guide, you should be able to set up a development environment, understand the project architecture, and contribute to Gym Retro effectively.

---

# Page: UI Development

# UI Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cores/snes/libretro/Makefile](cores/snes/libretro/Makefile)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/developing.rst](docs/developing.rst)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [retro/enums.py](retro/enums.py)
- [src/ui/MainWindow.cpp](src/ui/MainWindow.cpp)
- [src/ui/MainWindow.ui](src/ui/MainWindow.ui)
- [src/ui/Makefile](src/ui/Makefile)
- [tests/Makefile](tests/Makefile)
- [third-party/gtest/googlemock/Makefile](third-party/gtest/googlemock/Makefile)
- [third-party/gtest/googlemock/gtest/Makefile](third-party/gtest/googlemock/gtest/Makefile)

</details>



This page documents the Gym Retro Integration UI, a graphical tool for integrating games, defining memory locations, and creating reward scenarios for reinforcement learning environments in Gym Retro. The UI streamlines what would otherwise be a manual process of editing JSON files and integrating games, making it accessible for both beginners and advanced users.

## Purpose and Functionality

The Integration UI serves several key functions:

- Loading and integrating ROMs into the Gym Retro ecosystem
- Identifying and tracking game memory variables
- Creating and testing reinforcement learning scenarios
- Searching through memory to find relevant addresses
- Recording and playing back gameplay for testing
- Applying cheats for testing and debugging purposes

## Building the Integration UI

Before you can use the Integration UI, you need to build it from source. This is separate from the standard Gym Retro installation.

### Prerequisites

First, make sure you have the standard prerequisites for building Gym Retro from source:

- CMake
- A C++ compiler (GCC 5+ or Clang 3.4+)
- Python 3 with development headers

Additionally, the UI requires:

- Qt 5
- Cap'n Proto

### Platform-Specific Instructions

#### macOS

```bash
brew install pkg-config capnp lua@5.1 qt5
cmake . -DCMAKE_PREFIX_PATH=/usr/local/opt/qt -DBUILD_UI=ON -UPYLIB_DIRECTORY
make -j$(sysctl hw.ncpu | cut -d: -f2)
open "Gym Retro Integration.app"
```

> Note: For macOS Mojave (10.14) you may need to install `/Library/Developer/CommandLineTools/Packages/macOS_SDK_headers_for_macOS_10.14.pkg`

#### Linux

```bash
sudo apt-get install capnproto libcapnp-dev libqt5opengl5-dev qtbase5-dev zlib1g-dev
cmake . -DBUILD_UI=ON -UPYLIB_DIRECTORY
make -j$(grep -c ^processor /proc/cpuinfo)
./gym-retro-integration
```

#### Windows

Building from source on Windows is currently difficult to configure directly. Docker containers for cross-compiling are available at `openai/travis-build`.

Sources: [docs/developing.rst:70-102]()

## UI Architecture

The Integration UI is built using Qt and follows the Model-View-Controller (MVC) architecture. Understanding this architecture is important for extending or modifying the UI.

### UI Architecture Diagram

```mermaid
classDiagram
    MainWindow --> EmulatorController: controls
    MainWindow --> Screen: displays
    MainWindow --> GameDataModel: manages variables
    MainWindow --> SearchModel: manages searches 
    MainWindow --> SearchResultsModel: displays results
    MainWindow --> CheatModel: manages cheats
    
    EmulatorController --> "Retro::GameData": reads/writes
    EmulatorController --> "Retro::Scenario": defines rewards
    EmulatorController --> "Retro::Emulator": runs games
    
    class MainWindow {
        +Screen* screen()
        +setEmulator(EmulatorController*)
        +setData(Retro::GameData*)
        -performSearch()
        -addVariable()
        -removeVariable()
        -resetScenario()
    }
    
    class EmulatorController {
        +loadGame(QString)
        +start()
        +step()
        +setPaused(bool)
        +screen()
        +data()
        +scenario()
    }
    
    class Screen {
        +setImage(QImage)
        +setPaused(bool)
    }
    
    class GameDataModel {
        +refresh()
        +data()
    }
    
    class SearchModel {
        +refresh()
        +searches()
    }
```

Sources: [src/ui/MainWindow.cpp:20-385](), [src/ui/MainWindow.ui:1-100]()

### Key Components

1. **MainWindow**: The central component that manages the UI layout and coordinates interactions between other components.

2. **EmulatorController**: Handles the emulation of the game, including loading games, controlling execution, and managing game data.

3. **Screen**: Renders the game screen and captures user input for controlling the game.

4. **Model Classes**:
   - **GameDataModel**: Model for game memory variables
   - **SearchModel**: Model for memory searches
   - **SearchResultsModel**: Model for search results
   - **CheatModel**: Model for game cheats

5. **ScenarioEditor**: A dialog for editing scenarios (reward functions and done conditions).

Sources: [src/ui/MainWindow.cpp:37-328]()

## UI Layout and Components

The Integration UI consists of a main game screen with several dockable panels:

### UI Layout Diagram

```mermaid
graph TD
    subgraph "Main Window"
        GameScreen["Game Screen"]
        MenuBar["Menu Bar"]
        
        subgraph "Dockable Panels"
            VariablesPanel["Variables Panel"]
            ScenarioPanel["Scenario Panel"]
            SearchPanel["Search Panel"]
            CheatsPanel["Cheats Panel"]
        end
    end
    
    MenuBar --> GameMenu["Game Menu"]
    MenuBar --> DataMenu["Data Menu"]
    MenuBar --> WindowMenu["Window Menu"]
    
    GameMenu --> OpenAction["Open Game"]
    GameMenu --> IntegrateAction["Integrate ROM"]
    GameMenu --> StateActions["Load/Save State"]
    GameMenu --> MovieActions["Record/Play Movie"]
    
    DataMenu --> VariableActions["Load/Save Variables"]
    DataMenu --> ScenarioActions["Load/Edit Scenario"]
    DataMenu --> SearchActions["Load/Save Search"]
    
    VariablesPanel --> VarAdd["Add Variable"]
    VariablesPanel --> VarEdit["Edit Variable"]
    VariablesPanel --> VarRemove["Remove Variable"]
    
    SearchPanel --> SearchDefinition["Define Search"]
    SearchPanel --> SearchResults["View Results"]
    SearchPanel --> MigrateVar["Make Variable"]
```

Sources: [src/ui/MainWindow.ui:4-43](), [src/ui/MainWindow.ui:54-111]()

### Main Panels

1. **Variables Panel**: Displays and allows editing of memory variables.
   - Add, edit, and remove variables
   - View real-time values of game memory
   
   Sources: [src/ui/MainWindow.ui:112-195]()

2. **Scenario Panel**: Shows reward and done conditions for the current scenario.
   - View current reward value and cumulative reward
   - Check if done conditions have been met
   - Reset the scenario
   
   Sources: [src/ui/MainWindow.ui:196-324]()

3. **Search Panel**: Allows searching for memory values.
   - Define search criteria
   - View search results
   - Convert search results to variables
   
   Sources: [src/ui/MainWindow.ui:325-470]()

4. **Cheats Panel**: Enables adding and managing cheats.
   - Add and remove cheats
   - Edit cheat values
   
   Sources: [src/ui/MainWindow.ui:473-542]()

## Game Integration Workflow

The Integration UI simplifies the process of integrating games into Gym Retro. Here's the typical workflow:

### Integration Process Diagram

```mermaid
flowchart TD
    SelectROM["Select ROM for Integration"] --> GetName["Get Game Name"]
    GetName --> CreateDirs["Create Directory Structure"]
    CreateDirs --> CopyROM["Copy ROM to Game Directory"]
    CopyROM --> InitData["Initialize data.json"]
    InitData --> InitScenario["Initialize scenario.json"]
    InitScenario --> LoadGame["Load Game in UI"]
    LoadGame --> IdentifyVars["Identify Key Variables"]
    IdentifyVars --> TestVars["Test Variables"]
    TestVars --> DefineRewards["Define Reward Functions"]
    DefineRewards --> DefineDone["Define Done Conditions"]
    DefineDone --> TestScenario["Test Scenario"]
    TestScenario --> FinalizeIntegration["Finalize Integration"]
```

### Step-by-Step Integration Guide

1. **Select a ROM to integrate**: 
   - Use `Game > Integrate` to select a ROM file
   - The UI will suggest a name based on the ROM filename
   
   Sources: [src/ui/MainWindow.cpp:186-226]()

2. **Memory Discovery**:
   - Use the Search panel to find important memory addresses
   - Try different search types (e.g., "Is", "Increased by", "Decreased by")
   - Convert useful results to variables using "Make variable"
   
   Sources: [src/ui/MainWindow.cpp:304-310]()

3. **Variable Definition**:
   - Add variables manually with their memory addresses and data types
   - Variables are saved in `data.json` in the game directory
   
   Sources: [src/ui/MainWindow.cpp:313-316]()

4. **Create a Scenario**:
   - Use `Data > Edit Scenario` to open the Scenario Editor
   - Define reward functions based on the variables
   - Define done conditions to end episodes
   - Test the scenario in real-time
   
   Sources: [src/ui/MainWindow.cpp:174-184]()

5. **Record and Test**:
   - Use `Game > Record Movie` to record gameplay
   - Test the scenario with different play styles
   - Use `Game > Play Movie` to play back recordings
   
   Sources: [src/ui/MainWindow.cpp:243-272]()

## Memory Search Workflow

Finding relevant memory addresses is a crucial part of game integration. The Search panel helps with this process:

### Memory Search Process

```mermaid
sequenceDiagram
    participant User
    participant Search as "Search Panel"
    participant Game as "Game Memory"
    participant Vars as "Variables Panel"
    
    User->>Search: Name search & select type
    User->>Game: Change game state (e.g., gain points)
    User->>Search: Click "Search"
    Search->>Game: Scan memory for matches
    Search->>Search: Display results
    User->>Search: Review results
    User->>Search: Select useful address
    User->>Search: Click "Make variable"
    Search->>Vars: Create new variable
    Vars->>User: Show variable in variables panel
```

Sources: [src/ui/MainWindow.cpp:304-312]()

### Search Types

The UI supports various search types to help you find relevant memory addresses:

| Search Type | Description | Reference Value |
|-------------|-------------|:---------------:|
| Is | Find exact value matches | Yes |
| Increased by | Find values that increased by specific amount | Yes |
| Decreased by | Find values that decreased by specific amount | Yes |
| Increased | Find any increased values | No |
| Decreased | Find any decreased values | No |
| Changed | Find any changed values | No |
| Unchanged | Find values that didn't change | No |

Sources: [src/ui/MainWindow.cpp:20-32]()

## Scenario Creation

Scenarios define the reinforcement learning task. They consist of reward functions and done conditions.

### Scenario Components

```mermaid
graph TD
    subgraph "Scenario"
        RewardFunction["Reward Functions"]
        DoneCondition["Done Conditions"]
    end
    
    RewardFunction --> Variables["Game Variables"]
    RewardFunction --> Operations["Operations (>, <, =, etc.)"]
    RewardFunction --> Measurements["Measurement Types (Delta, Absolute)"]
    RewardFunction --> ReferenceValues["Reference Values"]
    
    DoneCondition --> Variables
    DoneCondition --> Operations
    DoneCondition --> ReferenceValues
    
    Variables --> Memory["Game Memory Addresses"]
    
    subgraph "Testing"
        ScenarioPanel["Scenario Panel"]
        ScenarioPanel --> CurrentReward["Current Reward"]
        ScenarioPanel --> CumulativeReward["Cumulative Reward"]
        ScenarioPanel --> DoneStatus["Done Status"]
    end
```

Sources: [src/ui/MainWindow.cpp:174-184](), [src/ui/MainWindow.ui:196-324]()

### Reward Function Types

- **Delta**: Reward based on changes in value
- **Absolute**: Reward based on the actual value

### Testing Scenarios

The Scenario panel shows:
- Current reward value
- Cumulative reward
- Done status
- Frame and timestep count

You can also reset the scenario to test from the beginning.

Sources: [src/ui/MainWindow.ui:196-324]()

## Extending the UI

To extend or modify the UI, you'll need to understand the codebase structure:

### Key Files

- **MainWindow.ui**: Qt UI definition file
- **MainWindow.cpp/h**: Main window implementation
- **Screen.cpp/h**: Game screen implementation
- **EmulatorController.cpp/h**: Controls the emulation
- **GameDataModel.cpp/h**: Model for game variables
- **SearchModel.cpp/h**: Model for searches
- **SearchResultsModel.cpp/h**: Model for search results
- **CheatModel.cpp/h**: Model for cheats
- **ScenarioEditor.cpp/h**: Scenario editor

### Adding New Features

1. **Modify the UI**: Use Qt Designer to edit MainWindow.ui
2. **Implement Logic**: Add methods to MainWindow.cpp
3. **Add Models**: If needed, create new model classes
4. **Update Controller**: Modify EmulatorController for new functionality
5. **Rebuild**: Rebuild the UI using the build instructions

## Common Issues and Solutions

1. **UI doesn't build**:
   - Ensure all dependencies are installed
   - Check the CMake output for errors
   - Make sure Qt is correctly installed and configured

2. **Game doesn't load**:
   - Check if the ROM format is supported
   - Verify that the ROM is not corrupted
   - Ensure the correct core is selected

3. **Variables don't update**:
   - Check the memory address and data type
   - Ensure the game is running (not paused)
   - Verify that the memory address is valid

4. **Search doesn't work**:
   - Try different search types
   - Make smaller changes to game state between searches
   - Check if the value is stored in a non-standard format

Sources: [src/ui/MainWindow.cpp:37-328]()

## Conclusion

The Integration UI is a powerful tool for integrating games into Gym Retro and creating reinforcement learning environments. By understanding its components and workflow, you can efficiently integrate new games and define effective learning scenarios for AI training.

---

# Page: Adding New Cores

# Adding New Cores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [cores/gb/libgambatte/src/mem/cartridge.cpp](cores/gb/libgambatte/src/mem/cartridge.cpp)
- [cores/snes/apu/apu.cpp](cores/snes/apu/apu.cpp)
- [retro/scripts/import_sega_classics.py](retro/scripts/import_sega_classics.py)
- [src/coreinfo.cpp](src/coreinfo.cpp)
- [src/coreinfo.h](src/coreinfo.h)
- [src/emulator.cpp](src/emulator.cpp)
- [src/emulator.h](src/emulator.h)
- [src/memory.cpp](src/memory.cpp)
- [src/memory.h](src/memory.h)
- [src/script.h](src/script.h)

</details>



## Introduction
This document explains how to add support for new emulator cores to Gym Retro. Cores are dynamically loaded libraries that implement the Libretro API, allowing Gym Retro to emulate different gaming platforms. By adding new cores, you can extend Gym Retro to support additional gaming consoles beyond those that come pre-packaged.

For information about using existing cores, see [Emulator Core](#2.2). For information about integrating games with existing cores, see [Game Integration System](#3).

## Core System Architecture

The following diagram shows how cores fit into Gym Retro's architecture:

```mermaid
flowchart TD
    subgraph "Python Interface"
        RetroEnv["retro.RetroEnv"]
        Make["retro.make()"]
    end
    
    subgraph "C++ Layer"
        Emulator["Emulator Class"]
        CoreInfo["Core Information System"]
    end
    
    subgraph "Cores"
        CoreLibs["Libretro Core Libraries"]
        LibretroAPI["Libretro API Functions"]
    end
    
    subgraph "Game Data"
        ROMs["ROM Files"]
        Extensions["File Extensions"]
    end
    
    Make --> RetroEnv
    RetroEnv --> Emulator
    Emulator --> CoreLibs
    Emulator -- "Uses" --> CoreInfo
    CoreInfo -- "Maps" --> Extensions
    Extensions -- "Identify" --> ROMs
    CoreLibs -- "Implement" --> LibretroAPI
```

Sources: [src/emulator.cpp](), [src/coreinfo.cpp]()

## Core Loading Process

When a ROM is loaded, Gym Retro follows this process to determine and load the appropriate core:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Emulator as "Emulator"
    participant CoreInfo as "CoreInfo System"
    participant LibLoader as "Library Loader"
    
    App->>Emulator: loadRom(romPath)
    Emulator->>CoreInfo: coreForRom(romPath)
    Note over CoreInfo: Extracts extension and looks up core
    CoreInfo-->>Emulator: coreName
    Emulator->>CoreInfo: libForCore(coreName)
    CoreInfo-->>Emulator: libraryName
    Emulator->>CoreInfo: corePath()
    CoreInfo-->>Emulator: coreDirectory
    Emulator->>LibLoader: Load library (libraryName)
    LibLoader-->>Emulator: libraryHandle
    Emulator->>Emulator: Get function pointers
    Emulator->>Emulator: Setup callbacks
    Emulator->>LibLoader: Initialize core
```

Sources: [src/emulator.cpp:76-136](), [src/emulator.cpp:236-287](), [src/coreinfo.cpp:11-46]()

## Core Information System

The Core Information System manages data about available cores, including:
- Mapping file extensions to cores
- Mapping cores to library files
- Core-specific configuration

Key components include:

```mermaid
classDiagram
    class CoreInfoSystem {
        +string corePath(string hint)
        +string libForCore(string core)
        +string coreForRom(string rom)
        +vector~string~ buttons(string core)
        +size_t ramBase(string core)
        +bool loadCoreInfo(string json)
    }
    
    class MappingTables {
        -unordered_map~string,string~ s_extensionToCore
        -unordered_map~string,string~ s_coreToLib
        -json s_cores
    }
    
    CoreInfoSystem --> MappingTables: uses
```

Sources: [src/coreinfo.h](), [src/coreinfo.cpp:11-17]()

## Adding a New Core

### Step 1: Prepare the Core Library

First, obtain or build the Libretro core for the system you want to add. Libretro cores can be found on [GitHub](https://github.com/libretro/) or you can build them from source.

### Step 2: Install the Core Library

1. Name the library according to the pattern: `[library_name]_libretro.so` (Linux), `.dll` (Windows), or `.dylib` (macOS)
2. Place it in the cores directory. By default, this is `./cores/` relative to your working directory, but you can override it with the `RETRO_CORE_PATH` environment variable.

The platform-specific extension is determined in [src/emulator.cpp:90-97]():

```cpp
string lib = libForCore(core) + "_libretro.";
#ifdef __APPLE__
    lib += "dylib";
#elif defined(_WIN32)
    lib += "dll";
#else
    lib += "so";
#endif
```

Sources: [src/emulator.cpp:90-100](), [src/coreinfo.cpp:17-30]()

### Step 3: Update Core Information

Add an entry for your new core in the core information JSON. This JSON defines the mapping between file extensions, cores, and libraries, along with other core-specific settings.

The JSON format for each core is:

| Field | Type | Description |
|-------|------|-------------|
| `lib` | String | Library name (without the `_libretro` suffix and platform extension) |
| `ext` | Array | File extensions associated with this core |
| `rambase` | Number | Base address for the system's RAM |
| `buttons` | Array | Names of input buttons for this core |
| `types` | Array | Data types used by this core (optional) |
| `overlay` | Array | Memory overlay configuration (optional) |
| `actions` | Array | Action configurations (optional) |

Example core configuration:

```json
{
    "nes": {
        "lib": "fceumm",
        "ext": ["nes", "unf", "unif"],
        "rambase": 24576,
        "buttons": ["A", "B", "SELECT", "START", "UP", "DOWN", "LEFT", "RIGHT"],
        "types": [">u1", "<u1", ">u2", "<u2"]
    }
}
```

Load this JSON using the `Retro::loadCoreInfo()` function.

Sources: [src/coreinfo.cpp:97-114]()

### Step 4: Handle Special Cases

Some cores require special handling for screen dimensions, memory mapping, or environment variables.

#### Screen Resolution Fixes

If your core reports incorrect screen dimensions, add a case to `Emulator::fixScreenSize()` in [src/emulator.cpp:288-315]():

```cpp
void Emulator::fixScreenSize(const string& romName) {
    retro_system_info systemInfo;
    retro_get_system_info(&systemInfo);
    if (!strcmp(systemInfo.library_name, "YourCoreName")) {
        // Set correct width and height
        m_avInfo.geometry.base_width = correct_width;
        m_avInfo.geometry.base_height = correct_height;
    }
}
```

Existing examples include special cases for Genesis Plus GX, Stella, and Mednafen PCE Fast.

#### Environment Variables

For cores that need specific environment variables, add entries to the `s_envVariables` map in [src/emulator.cpp:28-32]():

```cpp
static map<string, const char*> s_envVariables = {
    { "genesis_plus_gx_bram", "per game" },
    { "genesis_plus_gx_render", "single field" },
    { "genesis_plus_gx_blargg_ntsc_filter", "disabled" },
    { "your_core_variable", "value" }
};
```

#### Memory Configuration

If your core has unique memory requirements, you may need to set the `rambase` value correctly in the core info JSON. This value is used in [src/emulator.cpp:424]() when adding memory blocks:

```cpp
m_addressSpace->addBlock(Retro::ramBase(m_core), retro_get_memory_size(RETRO_MEMORY_SYSTEM_RAM), retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM));
```

Sources: [src/emulator.cpp:288-315](), [src/emulator.cpp:28-32](), [src/emulator.cpp:416-426]()

### Step 5: Test Your Core

After adding a new core, test it with a compatible ROM to ensure it works correctly:

```python
import retro

# List available cores and extensions
print(retro.data.list_cores())
print(retro.data.list_extensions())

# Create an environment with a game that uses your new core
env = retro.make(game='GameThatUsesYourCore')
obs = env.reset()
# Play the game to verify it works
```

## Core Loading Details

When a ROM is loaded, the following steps occur:

1. `Emulator::loadRom()` calls `coreForRom()` to determine which core should be used
2. It then checks if the correct core is already loaded
3. If not, it calls `loadCore()` with the appropriate library path
4. This loads the library and initializes the Libretro API functions
5. After loading the core, it loads the actual ROM file
6. It then configures the emulation (screen size, memory, etc.)

The `loadCore()` function handles the dynamic loading of the library and setting up function pointers to all required Libretro API functions.

Sources: [src/emulator.cpp:76-136](), [src/emulator.cpp:236-287]()

## Troubleshooting

### Common Issues

1. **Library not found**: Ensure your core library is in the correct directory and has the right name format (`[lib]_libretro.so/dll/dylib`).

2. **ROM extension not recognized**: Verify that the file extension is included in the `ext` array for your core in the JSON configuration.

3. **Screen display issues**: Add a case for your core in `Emulator::fixScreenSize()`.

4. **Memory access errors**: Check that the `rambase` value is correct for your core.

5. **Core loads but crashes**: Ensure you're using a compatible version of the core library for your platform.

### Verifying Core Configuration

You can verify your core configuration using:

```python
import retro
print(retro.data.list_cores())  # Should include your new core
print(retro.data.list_extensions())  # Should include extensions for your core
```

## Related Pages
- For details on the emulator interface, see [Emulator Core](#2.2)
- For information on memory management, see [Memory Management](#2.3)
- For game integration with cores, see [Game Integration System](#3)

Sources: [src/coreinfo.cpp:116-130]()