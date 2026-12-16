<!-- source: DeepWiki mcp.deepwiki.com · repo openai/retro · page 3 Game Integration System · fetched 2026-11-13 -->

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

