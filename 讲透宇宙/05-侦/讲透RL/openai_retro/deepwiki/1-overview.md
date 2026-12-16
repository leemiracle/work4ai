<!-- source: DeepWiki mcp.deepwiki.com · repo openai/retro · page 1 Overview · fetched 2026-11-13 -->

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

