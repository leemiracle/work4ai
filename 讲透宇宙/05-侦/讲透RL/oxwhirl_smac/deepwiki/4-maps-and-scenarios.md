<!-- source: DeepWiki mcp.deepwiki.com · repo oxwhirl/smac · page 4 Maps and Scenarios · fetched 2026-11-13 -->

# Maps and Scenarios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/smac.md](docs/smac.md)
- [smac/bin/map_list.py](smac/bin/map_list.py)
- [smac/env/starcraft2/maps/SMAC_Maps/1c3s5z.SC2Map](smac/env/starcraft2/maps/SMAC_Maps/1c3s5z.SC2Map)
- [smac/env/starcraft2/maps/smac_maps.py](smac/env/starcraft2/maps/smac_maps.py)

</details>



This page provides an overview of the maps and scenarios available in the StarCraft Multi-Agent Challenge (SMAC) environment. It covers the architecture of the map system, explains the different types of scenarios, and details their parameters and configurations. For information about creating custom maps, see [Creating Custom Maps](#4.2).

## Map System Architecture

The SMAC map system consists of several components that work together to define and configure the different battle scenarios available in the environment.

```mermaid
flowchart TD
    subgraph "Map Registry System"
        MapParamRegistry["map_param_registry"]
        SMACMapClass["SMACMap Class"]
        SC2MapFiles["SC2Map Files (.SC2Map)"]
        
        MapParamRegistry -->|"configures"| SMACMapClass
        SMACMapClass -->|"loads"| SC2MapFiles
    end
    
    subgraph "Map Parameters"
        Params["Parameters:
        - n_agents
        - n_enemies
        - limit
        - races
        - unit_type_bits
        - map_type"]
        
        MapParamRegistry -->|"contains"| Params
    end
    
    subgraph "Environment Integration"
        StarCraft2Env["StarCraft2Env"]
        
        StarCraft2Env -->|"uses"| MapParamRegistry
        StarCraft2Env -->|"loads map by name"| SC2MapFiles
    end
    
    subgraph "Map Utilities"
        MapList["map_list.py"]
        
        MapList -->|"reads"| MapParamRegistry
    end
```

The map system is built around the `SMACMap` class, which extends PySC2's `lib.Map` class. Each map is registered with parameters that define the number of agents, enemies, time limit, and other configuration details.

Sources: [smac/env/starcraft2/maps/smac_maps.py:8-13](), [smac/env/starcraft2/maps/smac_maps.py:16-224]()

## Scenario Types

SMAC consists of various carefully designed StarCraft II micro scenarios that evaluate how well independent agents can learn coordination to solve complex tasks. These scenarios are categorized into three main types:

```mermaid
graph TD
    subgraph "SMAC Scenario Types"
        SymmetricScenarios["Symmetric Scenarios"]
        AsymmetricScenarios["Asymmetric Scenarios"]
        MicroTrickScenarios["Micro-trick Scenarios"]
        
        SymmetricScenarios -->|"includes"| Homogeneous["Homogeneous (e.g., 3m, 8m)"]
        SymmetricScenarios -->|"includes"| Heterogeneous["Heterogeneous (e.g., 2s3z, MMM)"]
        
        AsymmetricScenarios -->|"examples"| Easy["Easy (e.g., 5m_vs_6m)"]
        AsymmetricScenarios -->|"examples"| Hard["Hard (e.g., MMM2)"]
        
        MicroTrickScenarios -->|"includes"| AlternatingFire["Alternating Fire (e.g., 2m_vs_1z)"]
        MicroTrickScenarios -->|"includes"| Kiting["Kiting (e.g., 3s_vs_5z)"]
        MicroTrickScenarios -->|"includes"| Positioning["Positioning (e.g., corridor)"]
        MicroTrickScenarios -->|"includes"| FocusFire["Focus Fire (e.g., 6h_vs_8z)"]
    end
```

### Symmetric Scenarios

Symmetric scenarios feature balanced armies on both sides with equal or similar units:

- **Homogeneous**: Each army consists of only a single unit type (e.g., Marines vs Marines)
- **Heterogeneous**: Each army has multiple unit types (e.g., Stalkers and Zealots vs Stalkers and Zealots)

These scenarios test basic coordination strategies like focus fire.

### Asymmetric Scenarios

Asymmetric scenarios present a more challenging environment where the enemy army outnumbers or has a stronger composition than the allied army:

- The allied agents must employ more sophisticated strategies to overcome the numerical disadvantage
- Examples include "5m_vs_6m" (5 Marines vs 6 Marines) and "MMM2" (varied unit types with enemy advantage)

### Micro-trick Scenarios

Micro-trick scenarios require specific micromanagement techniques to defeat the enemy:

- **Alternating Fire**: Agents must take turns attacking to avoid cooldown periods (e.g., "2m_vs_1z")
- **Kiting**: Agents must maintain distance while attacking (e.g., "3s_vs_5z")
- **Positioning**: Agents must strategically position themselves (e.g., "corridor")
- **Focus Fire**: Agents must coordinate attacks on specific enemies (e.g., "6h_vs_8z")

Sources: [docs/smac.md:42-97]()

## Available Maps

SMAC provides a diverse range of maps with different unit compositions and challenges. The following table lists all available maps along with their key parameters:

| Map Name | Allied Units | Enemy Units | Time Limit | Type |
|:---------|:-------------|:------------|:-----------|:-----|
| 3m | 3 Marines | 3 Marines | 60 | Symmetric Homogeneous |
| 8m | 8 Marines | 8 Marines | 120 | Symmetric Homogeneous |
| 25m | 25 Marines | 25 Marines | 150 | Symmetric Homogeneous |
| 5m_vs_6m | 5 Marines | 6 Marines | 70 | Asymmetric Homogeneous |
| 8m_vs_9m | 8 Marines | 9 Marines | 120 | Asymmetric Homogeneous |
| 10m_vs_11m | 10 Marines | 11 Marines | 150 | Asymmetric Homogeneous |
| 27m_vs_30m | 27 Marines | 30 Marines | 180 | Asymmetric Homogeneous |
| MMM | 1 Medivac, 2 Marauders, 7 Marines | 1 Medivac, 2 Marauders, 7 Marines | 150 | Symmetric Heterogeneous |
| MMM2 | 1 Medivac, 2 Marauders, 7 Marines | 1 Medivac, 3 Marauders, 8 Marines | 180 | Asymmetric Heterogeneous |
| 2s3z | 2 Stalkers, 3 Zealots | 2 Stalkers, 3 Zealots | 120 | Symmetric Heterogeneous |
| 3s5z | 3 Stalkers, 5 Zealots | 3 Stalkers, 5 Zealots | 150 | Symmetric Heterogeneous |
| 3s5z_vs_3s6z | 3 Stalkers, 5 Zealots | 3 Stalkers, 6 Zealots | 170 | Asymmetric Heterogeneous |
| 1c3s5z | 1 Colossus, 3 Stalkers, 5 Zealots | 1 Colossus, 3 Stalkers, 5 Zealots | 180 | Symmetric Heterogeneous |
| 2m_vs_1z | 2 Marines | 1 Zealot | 150 | Micro-trick (Alternating Fire) |
| 2s_vs_1sc | 2 Stalkers | 1 Spine Crawler | 300 | Micro-trick (Alternating Fire) |
| 3s_vs_3z | 3 Stalkers | 3 Zealots | 150 | Micro-trick (Kiting) |
| 3s_vs_4z | 3 Stalkers | 4 Zealots | 200 | Micro-trick (Kiting) |
| 3s_vs_5z | 3 Stalkers | 5 Zealots | 250 | Micro-trick (Kiting) |
| 6h_vs_8z | 6 Hydralisks | 8 Zealots | 150 | Micro-trick (Focus Fire) |
| corridor | 6 Zealots | 24 Zerglings | 400 | Micro-trick (Positioning) |
| so_many_baneling | 7 Zealots | 32 Banelings | 100 | Micro-trick (Positioning) |
| bane_vs_bane | 24 Zerglings & Banelings | 24 Zerglings & Banelings | 200 | Micro-trick (Positioning) |
| 2c_vs_64zg | 2 Colossi | 64 Zerglings | 400 | Micro-trick (Positioning) |

Sources: [smac/env/starcraft2/maps/smac_maps.py:16-224](), [docs/smac.md:70-97]()

## Map Parameters

Each map in SMAC is configured with several parameters that define its characteristics and gameplay. These parameters are stored in the `map_param_registry` dictionary in the SMAC maps module.

```mermaid
classDiagram
    class MapParams {
        +int n_agents
        +int n_enemies
        +int limit
        +string a_race
        +string b_race
        +int unit_type_bits
        +string map_type
    }
    
    class MapRegistry {
        +dict map_params
        +get_smac_map_registry()
    }
    
    class SMACMap {
        +string directory
        +string download
        +int players
        +int step_mul
        +int game_steps_per_episode
    }
    
    MapRegistry --> MapParams: contains
    SMACMap --> MapParams: uses
```

The key parameters include:

- **n_agents**: Number of allied units controlled by learning agents
- **n_enemies**: Number of enemy units controlled by the built-in AI
- **limit**: Time limit for the episode in game steps
- **a_race**: Race of the allied units (T: Terran, P: Protoss, Z: Zerg)
- **b_race**: Race of the enemy units
- **unit_type_bits**: Number of bits used to represent unit type in the observation
- **map_type**: Type of map layout and units (e.g., "marines", "stalkers_and_zealots")

Example map configuration:

```python
"3m": {
    "n_agents": 3,
    "n_enemies": 3,
    "limit": 60,
    "a_race": "T",
    "b_race": "T",
    "unit_type_bits": 0,
    "map_type": "marines",
}
```

Sources: [smac/env/starcraft2/maps/smac_maps.py:16-224]()

## Map Loading and Usage

SMAC maps are loaded and used by the environment through a series of steps that connect the map configuration with the StarCraft II game engine.

```mermaid
sequenceDiagram
    participant Env as StarCraft2Env
    participant Registry as map_param_registry
    participant MapClass as SMACMap
    participant SC2 as StarCraft II Engine
    
    Env->>Env: initialize(map_name)
    Env->>Registry: get map parameters
    Registry-->>Env: return parameters
    Env->>MapClass: load map
    MapClass->>SC2: load .SC2Map file
    SC2-->>MapClass: map loaded
    MapClass-->>Env: map ready
    
    Note over Env,SC2: During each episode
    
    Env->>SC2: reset map
    SC2-->>Env: initial state
    
    loop Until episode ends
        Env->>SC2: execute actions
        SC2-->>Env: new state
        Env->>Env: calculate rewards
    end
    
    Env->>SC2: restart map using debug commands
```

The map loading process makes use of the PySC2 library to interface with StarCraft II. When the environment is initialized with a map name, it retrieves the corresponding parameters from the registry and loads the appropriate .SC2Map file.

In the `StarCraft2Env` class, the map name is used to establish the configuration for the environment, including the number of agents, enemies, and episode time limit.

Sources: [smac/env/starcraft2/maps/smac_maps.py:231-232](), [docs/smac.md:127-138]()

## Map Utilities

SMAC provides utility functions for listing and accessing map information. The `map_list.py` script can be used to display all available maps along with their key parameters:

```python
# Example output from map_list.py
Name            Agents  Enemies Limit  
3m              3       3       60     
8m              8       8       120    
25m             25      25      150    
5m_vs_6m        5       6       70     
...
```

To run this utility:
```
python -m smac.bin.map_list
```

This can be useful for quickly checking which maps are available and understanding their basic parameters.

Sources: [smac/bin/map_list.py:1-28]()

## Map Challenges and Strategies

Each map scenario in SMAC presents unique challenges that require specific strategies to overcome:

1. **Symmetric scenarios** (e.g., 3m, 8m): Focus on basic coordination like focusing fire while avoiding overkill.

2. **Asymmetric scenarios** (e.g., 5m_vs_6m): Require more sophisticated targeting strategies and positioning to overcome the numerical disadvantage.

3. **Micro-trick scenarios**:
   - **Alternating Fire** (e.g., 2m_vs_1z): Agents must coordinate attack timing to maximize damage while managing cooldowns.
   - **Kiting** (e.g., 3s_vs_5z): Stalkers must maintain distance from Zealots while attacking to avoid being overrun.
   - **Positioning** (e.g., corridor): Units must use terrain features strategically, such as walling off choke points.
   - **Focus Fire** (e.g., 6h_vs_8z): Units must coordinate to eliminate enemies efficiently.

These scenarios are designed to test different aspects of multi-agent coordination and learning.

Sources: [docs/smac.md:56-68]()

---

