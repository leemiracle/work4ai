<!-- source: DeepWiki mcp.deepwiki.com · repo openai/retro · page 2 Core Components · fetched 2026-11-13 -->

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

