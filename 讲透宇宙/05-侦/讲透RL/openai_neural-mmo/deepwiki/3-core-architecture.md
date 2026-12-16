<!-- source: DeepWiki mcp.deepwiki.com · repo openai/neural-mmo · page 3 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [forge/blade/core/__init__.py](forge/blade/core/__init__.py)
- [forge/blade/core/config.py](forge/blade/core/config.py)
- [forge/blade/core/env.py](forge/blade/core/env.py)

</details>



This document covers the fundamental simulation engine components that power Neural MMO. The core architecture consists of four primary systems: configuration management (`Config`), world representation (`Map` and `Tile`), environment state management (`Env`), and simulation orchestration (`Realm`). 

For detailed information about specific components, see [Environment System](#3.1), [World Representation](#3.2), and [Simulation Orchestration](#3.3). For entity management and behavior, see [Entity System](#4). For action processing, see [Action System](#5).

## Core Component Overview

Neural MMO's core architecture follows a modular design where each component has clearly defined responsibilities. The simulation engine is built around a tile-based world representation with centralized environment state management.

### Primary Components

| Component | Class | Purpose | Location |
|-----------|-------|---------|----------|
| Configuration | `Config` | Game parameters and constants | `forge/blade/core/config.py` |
| World Representation | `Map`, `Tile` | Spatial world structure | `forge/blade/core/map.py`, `forge/blade/core/tile.py` |
| Environment State | `Env` | Game state and systems management | `forge/blade/core/env.py` |
| Simulation Control | `VecEnvRealm`, `NativeRealm` | Orchestration and execution modes | `forge/blade/core/realm.py` |

**Core Architecture Diagram**

```mermaid
graph TD
    Config["Config<br/>Game Parameters"] --> Env["Env<br/>Environment Manager"]
    Config --> Map["Map<br/>World Structure"]
    
    Map --> Tile["Tile<br/>Individual Cells"]
    Map --> Env
    
    Env --> VecEnvRealm["VecEnvRealm<br/>External API Mode"]
    Env --> NativeRealm["NativeRealm<br/>AI Research Mode"]
    
    Env --> Exchange["systems.Exchange<br/>Market System"]
    Env --> StatTracker["lib.StatTracker<br/>Statistics"]
    
    subgraph "Core Module"
        Config
        Map
        Tile
        Env
    end
    
    subgraph "Orchestration"
        VecEnvRealm
        NativeRealm
    end
    
    subgraph "Supporting Systems"
        Exchange
        StatTracker
    end
```

Sources: [forge/blade/core/__init__.py:1-4](), [forge/blade/core/env.py:16-46]()

## Configuration System

The `Config` class serves as the central configuration hub for all simulation parameters. It provides default values for world dimensions, entity statistics, and game mechanics while supporting runtime customization.

### Key Configuration Parameters

**World Configuration**
- Map size: 62x62 tiles with 9-tile border (`SZ = 62`, `BORDER = 9`)
- Total dimensions: 71x71 (`R = C = SZ + BORDER`)
- Entity capacity: 256 entities (`NENT = 256`)

**Entity Statistics**
- Base health: 10 points (`HEALTH = 10`)
- Food/Water: 32 points each (`FOOD = WATER = 32`)
- Combat ranges: Melee (1), Range/Mage (4) tiles

**Configuration Architecture**

```mermaid
graph LR
    Config["Config.__init__()"] --> defaults["defaults()<br/>Set base parameters"]
    Config --> kwargs["kwargs<br/>Runtime overrides"]
    Config --> remote["remote flag<br/>Path adjustment"]
    
    defaults --> world_params["World Parameters<br/>SZ=62, BORDER=9<br/>R=C=71"]
    defaults --> entity_params["Entity Parameters<br/>HEALTH=10<br/>FOOD=WATER=32"]
    defaults --> combat_params["Combat Parameters<br/>MELEERANGE=1<br/>RANGERANGE=4"]
    
    Config --> SPAWN["SPAWN()<br/>Border spawn points"]
    Config --> damage_funcs["Damage Functions<br/>MELEEDAMAGE<br/>RANGEDAMAGE<br/>MAGEDAMAGE"]
```

Sources: [forge/blade/core/config.py:4-48]()

## Environment State Management

The `Env` class acts as the central environment manager, coordinating between the world representation, market systems, and statistics tracking. It provides the primary interface for world state queries and updates.

### Environment Components

**Core Systems Integration**
- World management through `core.Map` instance
- Market simulation via `systems.Exchange`
- Performance monitoring with benchmark timers
- Statistics collection through `lib.StatTracker`

**Environment Lifecycle**

```mermaid
graph TD
    init["Env.__init__(config, idx)"] --> load_map["core.Map(config, idx)<br/>Load world representation"]
    init --> setup_market["systems.Exchange()<br/>Initialize market"]
    init --> setup_stats["lib.StatTracker()<br/>Statistics tracking"]
    init --> setup_timers["Benchmark Timers<br/>Performance monitoring"]
    
    load_map --> world_state["World State<br/>self.env.shape<br/>self.spawn"]
    setup_market --> market_items["Market Setup<br/>rawfish.Sardine<br/>knife.Iron<br/>armor.Iron"]
    
    step_method["step(pcs, npcs)"] --> update_stats["stats.update()"]
    step_method --> increment_tick["self.tick += 1"]
    
    stim_method["stim(pos)"] --> get_padded["env.getPadded()<br/>Local stimulus"]
    graphics_method["graphicsData()"] --> return_state["return env, stats"]
```

Sources: [forge/blade/core/env.py:16-58]()

## Architectural Patterns

The core architecture employs several key design patterns that enable modularity and extensibility:

### Dependency Injection Pattern
Configuration is injected into all major components, allowing runtime customization without code modification. The `Config` object flows from initialization through the entire system hierarchy.

### Observer Pattern
The `Env` class coordinates multiple subsystems (market, statistics, timers) without tight coupling. Each subsystem can be updated independently through the central `step()` method.

### Factory Pattern
The core module acts as a factory through its `__init__.py` exports, providing clean access to primary components (`Env`, `Map`, `VecEnvRealm`, `NativeRealm`, `Tile`).

### Layered Architecture
- **Configuration Layer**: `Config` provides parameter management
- **World Layer**: `Map` and `Tile` handle spatial representation  
- **State Layer**: `Env` manages game state and systems
- **Orchestration Layer**: `Realm` classes control execution flow

**Component Dependencies**

```mermaid
graph BT
    Tile --> Map
    Config --> Map
    Config --> Env
    Map --> Env
    Env --> VecEnvRealm
    Env --> NativeRealm
    
    subgraph "Layer 1: Configuration"
        Config
    end
    
    subgraph "Layer 2: World Representation"
        Map
        Tile
    end
    
    subgraph "Layer 3: State Management"
        Env
    end
    
    subgraph "Layer 4: Orchestration"
        VecEnvRealm
        NativeRealm
    end
```

Sources: [forge/blade/core/__init__.py:1-4](), [forge/blade/core/env.py:17-22]()

This modular architecture enables Neural MMO to support both research-focused AI development and standard reinforcement learning interfaces while maintaining clear separation of concerns between world simulation, entity management, and orchestration systems.

---

