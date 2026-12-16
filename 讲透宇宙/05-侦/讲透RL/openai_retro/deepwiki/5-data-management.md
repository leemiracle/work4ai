<!-- source: DeepWiki mcp.deepwiki.com · repo openai/retro · page 5 Data Management · fetched 2026-11-13 -->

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

