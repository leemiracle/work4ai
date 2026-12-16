<!-- source: DeepWiki mcp.deepwiki.com · repo praveen-palanisamy/macad-gym · page 5 Scenarios and Maps · fetched 2026-12-07 -->

# Scenarios and Maps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/macad_gym/carla/config.json](src/macad_gym/carla/config.json)
- [src/macad_gym/carla/scenarios.py](src/macad_gym/carla/scenarios.py)
- [src/macad_gym/carla/spawn_control.py](src/macad_gym/carla/spawn_control.py)
- [src/macad_gym/core/controllers/traffic.py](src/macad_gym/core/controllers/traffic.py)
- [src/macad_gym/core/maps/nodeid_coord_map.py](src/macad_gym/core/maps/nodeid_coord_map.py)

</details>



**Purpose**: This page documents the scenario system in MACAD-Gym, which defines driving tasks and environments for multi-agent reinforcement learning. A scenario specifies the map, actor configurations, start/end positions, traffic conditions, and episode parameters.

**Scope**: This page covers scenario structure, the `Scenarios` class, predefined scenarios, position specification formats, node ID coordinate mapping, and CARLA map details. For environment configuration that uses scenarios, see [Environment Configuration](#4.1). For actor-specific settings within scenarios, see [Actor Configuration](#4.2).

## Scenario System Overview

Scenarios in MACAD-Gym are Python dictionaries that define all aspects of a driving task. The `Scenarios` class in [src/macad_gym/carla/scenarios.py:37-370]() provides a collection of predefined scenarios and methods to resolve scenario parameters.

### Scenario Data Structure

```mermaid
graph TB
    subgraph "Scenario Dictionary"
        Map["map: str<br/>Town01/Town02/Town03/Town04"]
        Actors["actors: dict<br/>Per-actor start/end positions"]
        Traffic["num_vehicles: int<br/>num_pedestrians: int"]
        Weather["weather_distribution: list<br/>Weather preset IDs"]
        Steps["max_steps: int<br/>Episode length limit"]
    end
    
    subgraph "Actor Entry (Multi-Agent)"
        ActorID["actor_id: str<br/>e.g., 'car1', 'bike1'"]
        StartPos["start: list or int<br/>[X,Y,Z] or [X,Y,Z,Yaw] or node_id"]
        EndPos["end: list or int<br/>[X,Y,Z] or [X,Y,Z,Yaw] or node_id"]
    end
    
    subgraph "Position Formats (Single-Agent)"
        StartPosOld["start_pos_loc: list<br/>[X,Y,Z] coordinates"]
        EndPosOld["end_pos_loc: list<br/>[X,Y,Z] coordinates"]
        StartID["start_pos_id: int<br/>Node ID from nodeid_coord_map"]
        EndID["end_pos_id: int<br/>Node ID from nodeid_coord_map"]
    end
    
    Map --> Scenario
    Actors --> Scenario
    Traffic --> Scenario
    Weather --> Scenario
    Steps --> Scenario
    
    Actors --> ActorID
    ActorID --> StartPos
    ActorID --> EndPos
    
    Scenario[Scenario Dict]
```

**Sources**: [src/macad_gym/carla/scenarios.py:19-34]()

### Scenario Builder Functions

Two builder functions create scenario dictionaries with consistent structure:

#### build_scenario (Single-Agent)

```python
def build_scenario(map, start, end, vehicles, pedestrians, max_steps, weathers)
```

Creates a single-agent scenario where `start` and `end` are either coordinate lists or node IDs. Used for legacy single-agent scenarios from the CoRL2017 paper.

**Parameters**:
- `map`: CARLA map name (e.g., "Town01")
- `start`: Start position as `[X,Y,Z]` list or integer node ID
- `end`: End position as `[X,Y,Z]` list or integer node ID
- `vehicles`: Number of NPC vehicles
- `pedestrians`: Number of NPC pedestrians
- `max_steps`: Maximum episode steps
- `weathers`: List of weather preset IDs

**Sources**: [src/macad_gym/carla/scenarios.py:19-26]()

#### build_ma_scenario (Multi-Agent)

```python
def build_ma_scenario(map, actors, vehicles=0, pedestrians=0, max_steps=500, weathers=None)
```

Creates a multi-agent scenario with per-actor configuration. This is the primary format used in MACAD-Gym environments.

**Parameters**:
- `map`: CARLA map name
- `actors`: Dictionary mapping actor IDs to their start/end positions
- `vehicles`: Number of NPC vehicles (default: 0)
- `pedestrians`: Number of NPC pedestrians (default: 0)
- `max_steps`: Maximum episode steps (default: 500)
- `weathers`: List of weather preset IDs (default: `[0]`)

**Example**:
```python
scenario = build_ma_scenario(
    map="Town03",
    actors={
        "car1": {"start": [170.5, 80, 0.4], "end": [144, 59, 0]},
        "car2": {"start": 128, "end": 133}  # Using node IDs
    },
    vehicles=10,
    pedestrians=5,
    max_steps=500,
    weathers=[0]
)
```

**Sources**: [src/macad_gym/carla/scenarios.py:29-34]()

## The Scenarios Class

The `Scenarios` class provides a namespace for predefined scenarios and methods to resolve scenario parameters.

```mermaid
graph LR
    subgraph "Scenarios Class"
        ClassVars["Class Variables<br/>SSUI3C_TOWN3<br/>SUI3C_TOWN3<br/>DEFAULT_SCENARIO_TOWN1<br/>TOWN1_ALL<br/>etc."]
        LocalMap["local_map = locals()<br/>Dict of all class attributes"]
    end
    
    subgraph "Class Methods"
        Resolve["resolve_scenarios_parameter<br/>cls, scenarios_parameter"]
        GetParam["get_scenario_parameter<br/>cls, scenario_name"]
    end
    
    subgraph "Input Types"
        DictInput["dict: Direct scenario dict"]
        StrInput["str: Scenario name<br/>e.g., 'SSUI3C_TOWN3'"]
        ListInput["list: List of scenario names"]
    end
    
    subgraph "Output"
        ScenarioDict["Resolved Scenario Dict<br/>or List of Dicts"]
    end
    
    DictInput --> Resolve
    StrInput --> Resolve
    ListInput --> Resolve
    
    Resolve --> GetParam
    GetParam --> LocalMap
    LocalMap --> ClassVars
    
    Resolve --> ScenarioDict
```

**Sources**: [src/macad_gym/carla/scenarios.py:37-370]()

### Key Methods

#### resolve_scenarios_parameter

```python
@classmethod
def resolve_scenarios_parameter(cls, scenarios_parameter)
```

Resolves different input formats to scenario dictionaries:
- If `scenarios_parameter` is a `dict`: Returns it directly
- If `scenarios_parameter` is a `str`: Looks up the scenario by name in `local_map`
- If `scenarios_parameter` is a `list`: Resolves each name and returns a list

**Sources**: [src/macad_gym/carla/scenarios.py:352-362]()

#### get_scenario_parameter

```python
@classmethod
def get_scenario_parameter(cls, scenario_name)
```

Retrieves a scenario from `local_map` by name. If not found, returns the `scenario_name` itself (allowing pass-through of unknown names).

**Sources**: [src/macad_gym/carla/scenarios.py:364-369]()

### Extending the Scenarios Class

New scenarios can be added by subclassing:

```python
class NewScenarios(Scenarios):
    NEW_SCENARIO = build_ma_scenario(...)
    local_map = locals()
```

**Sources**: [src/macad_gym/carla/scenarios.py:371-374]()

## Predefined Scenarios

MACAD-Gym includes 34+ predefined scenarios categorized by type.

### Multi-Agent Intersection Scenarios

#### Stop Sign Urban Intersection (SSUI)

| Scenario | Map | Actors | Description |
|----------|-----|--------|-------------|
| `SSUI3C_TOWN3` | Town03 | 3 cars | Three vehicles navigate a stop sign intersection with conflicting paths |
| `SSUI1B2C1P_TOWN3` | Town03 | 1 bike, 2 cars, 1 pedestrian | Mixed actor types at stop sign intersection |

**SSUI3C_TOWN3 Layout**:
- **car1**: Starts at `[170.5, 80, 0.4]`, ends at `[144, 59, 0]` (straight through)
- **car2**: Starts at `[188, 59, 0.4]`, ends at `[167, 75.7, 0.13]` (right turn to merge)
- **car3**: Starts at `[147.6, 62.6, 0.4]`, ends at `[191.2, 62.7, 0]` (straight through)

**Sources**: [src/macad_gym/carla/scenarios.py:43-84]()

#### Signalized Urban Intersection (SUI)

| Scenario | Map | Actors | Description |
|----------|-----|--------|-------------|
| `SUI3C_TOWN3` | Town03 | 3 cars | Three vehicles navigate a traffic light intersection |
| `SUI1B2C1P_TOWN3` | Town03 | 1 bike, 2 cars, 1 pedestrian | Mixed actor types at signalized intersection |

**SUI3C_TOWN3 Layout**:
- **car1**: Starts at `[70, -132.8, 8]`, ends at `[127, -132, 8]` (near intersection, goes straight)
- **car2**: Starts at `[84.3, -118, 9]`, ends at `[120, -132, 8]` (perpendicular, turns right)
- **car3**: Starts at `[43, -133, 4]`, ends at `[100, -132, 8]` (behind car1, goes straight)

**Sources**: [src/macad_gym/carla/scenarios.py:91-132]()

### Default Single-Agent Scenarios

| Scenario | Map | Start | End | Max Steps | Description |
|----------|-----|-------|-----|-----------|-------------|
| `DEFAULT_SCENARIO_TOWN1` | Town01 | Node 128 | Node 133 | 2000 | Simple straight driving |
| `DEFAULT_SCENARIO_TOWN1_2` | Town01 | Node 133 | Node 65 | 2000 | Longer route |
| `LANE_KEEP_TOWN1` | Town01 | Node 36 | Node 40 | 2000 | Lane keeping task |
| `LANE_KEEP_TOWN2` | Town02 | Node 36 | Node 40 | 2000 | Lane keeping task |

**Sources**: [src/macad_gym/carla/scenarios.py:135-237]()

### CoRL2017 Benchmark Scenarios

The following scenarios replicate the CARLA CoRL2017 benchmark:

| Category | Scenario Variable | Map | Conditions | Count |
|----------|------------------|-----|------------|-------|
| Straight | `TOWN1_STRAIGHT` | Town01 | Static, test weathers | 5 episodes |
| One Curve | `TOWN1_ONE_CURVE` | Town01 | Static, test weathers | 25 episodes |
| Navigation | `TOWN1_NAVIGATION` | Town01 | Static, test weathers | 25 episodes |
| Navigation Dynamic | `TOWN1_NAVIGATION_DYNAMIC` | Town01 | 20 vehicles, 50 pedestrians | 25 episodes |
| Straight | `TOWN2_STRAIGHT` | Town02 | Static, train weathers | 25 episodes |
| Straight Dynamic | `TOWN2_STRAIGHT_DYNAMIC` | Town02 | 20 vehicles, 50 pedestrians | 25 episodes |
| One Curve | `TOWN2_ONE_CURVE` | Town02 | Static, train weathers | 25 episodes |
| Navigation | `TOWN2_NAVIGATION` | Town02 | Static, train weathers | 25 episodes |
| Navigation Dynamic | `TOWN2_NAVIGATION_DYNAMIC` | Town02 | 20 vehicles, 50 pedestrians | 25 episodes |

**Aggregate Scenarios**:
- `TOWN1_ALL`: All Town01 scenarios (100 episodes)
- `TOWN2_ALL`: All Town02 scenarios (100 episodes)

**Weather Distributions**:
- `TEST_WEATHERS = [0, 2, 5, 7, 9, 10, 11, 12, 13]`
- `TRAIN_WEATHERS = [1, 3, 4, 6, 8]`

**Sources**: [src/macad_gym/carla/scenarios.py:11-348]()

## Position Specification Formats

MACAD-Gym supports three formats for specifying actor start/end positions:

```mermaid
graph TB
    subgraph "Position Format Decision"
        Input["Position Specification"]
        CheckType{"Type?"}
        
        Input --> CheckType
    end
    
    subgraph "Format 1: [X, Y, Z]"
        XYZ["Three-element list<br/>[170.5, 80, 0.4]"]
        XYZResult["Use exact coordinates<br/>Default yaw orientation"]
    end
    
    subgraph "Format 2: [X, Y, Z, Yaw]"
        XYZR["Four-element list<br/>[217.5, 198.8, 0.5, -0.16]"]
        XYZRResult["Use exact coordinates<br/>Specify rotation"]
    end
    
    subgraph "Format 3: Node ID"
        NodeID["Integer<br/>128"]
        Lookup["Look up in<br/>nodeid_coord_map"]
        MapCheck{"Map?"}
        Town01Map["TOWN01 dict"]
        Town02Map["TOWN02 dict"]
        Town03Map["TOWN03 dict"]
        Town04Map["TOWN04 dict"]
        Coordinates["Get [X, Y, Z]<br/>coordinates"]
    end
    
    CheckType -->|"list, len=3"| XYZ
    CheckType -->|"list, len=4"| XYZR
    CheckType -->|"int"| NodeID
    
    XYZ --> XYZResult
    XYZR --> XYZRResult
    NodeID --> Lookup
    Lookup --> MapCheck
    MapCheck -->|"Town01"| Town01Map
    MapCheck -->|"Town02"| Town02Map
    MapCheck -->|"Town03"| Town03Map
    MapCheck -->|"Town04"| Town04Map
    Town01Map --> Coordinates
    Town02Map --> Coordinates
    Town03Map --> Coordinates
    Town04Map --> Coordinates
```

**Sources**: [src/macad_gym/carla/scenarios.py:4-7]()

### Format 1: [X, Y, Z] Coordinates

Specify exact world coordinates. The default heading orientation along the road direction is used.

**Example**: `[170.5, 80, 0.4]`

### Format 2: [X, Y, Z, Yaw] Coordinates

Specify exact world coordinates with explicit yaw rotation (in degrees).

**Example**: `[217.5, 198.8, 0.5, -0.16]`

### Format 3: Node ID

Use an integer node ID that maps to predefined coordinates. Node IDs simplify scenario creation and ensure valid spawn points.

**Example**: `128` (in Town01) maps to `[217.50997924804688, 198.75999450683594, 0.50]`

**Sources**: [src/macad_gym/carla/scenarios.py:22-25](), [src/macad_gym/core/maps/nodeid_coord_map.py:1-8]()

## Node ID Coordinate Mapping

The `nodeid_coord_map.py` module provides mappings between integer node IDs and world coordinates for each CARLA map. This enables position specification using easy-to-remember integer IDs instead of precise floating-point coordinates.

### Available Maps

| Map | Dictionary Variable | Node Count | Z-Coordinate Range |
|-----|---------------------|------------|-------------------|
| Town01 | `TOWN01` | 165 nodes (0-164) | 0.50 (flat) |
| Town02 | `TOWN02` | 83 nodes (0-82) | 1.17 - 1.37 |
| Town03 | `TOWN03` | 141 nodes (0-140) | 1.73 - 12.18 |
| Town04 | `TOWN04` | 189 nodes (0-188) | 1.20 - 12.18 |

### Mapping Structure

Each map dictionary maps string node IDs to coordinate lists:

```python
TOWN01 = {
    "0": [271.04, 129.49, 0.50],
    "1": [270.80, 133.43, 0.50],
    "128": [217.51, 198.76, 0.50],
    # ... 165 total nodes
}
```

**Sources**: [src/macad_gym/core/maps/nodeid_coord_map.py:12-588]()

### Node ID Coordinate Map Access

```mermaid
graph LR
    subgraph "Usage Flow"
        ScenarioConfig["Scenario Config<br/>start: 128<br/>end: 133"]
        MapName["map: 'Town01'"]
        MappingDict["MAP_TO_COORDS_MAPPING"]
        SelectMap["Select TOWN01 dict"]
        LookupStart["Lookup '128'<br/>[217.51, 198.76, 0.50]"]
        LookupEnd["Lookup '133'<br/>[299.40, 199.06, 0.50]"]
        SpawnActor["Spawn actor at<br/>start coordinates"]
        SetDestination["Set destination to<br/>end coordinates"]
    end
    
    ScenarioConfig --> MapName
    MapName --> MappingDict
    MappingDict --> SelectMap
    SelectMap --> LookupStart
    SelectMap --> LookupEnd
    LookupStart --> SpawnActor
    LookupEnd --> SetDestination
```

**Sources**: [src/macad_gym/core/maps/nodeid_coord_map.py:589-594]()

### Map Characteristics

**Town01**: Flat urban environment with grid layout. Primary map for benchmarking. All nodes at Z=0.50.

**Town02**: Varied terrain with elevation changes. Suitable for testing robustness. Z-coordinates range from 1.17 to 1.37.

**Town03**: Complex urban environment with more varied intersection types. Z-coordinates range from 1.73 to 12.18 (includes elevated roads).

**Town04**: Largest map with highways and urban areas. Most nodes, complex topology. Z-coordinates range from 1.20 to 12.18.

**Sources**: [src/macad_gym/core/maps/nodeid_coord_map.py:12-588]()

## CARLA Maps in Scenarios

### Map Specification

Scenarios specify the CARLA map using the `map` field with map names:
- `"Town01"`: `/Game/Carla/Maps/Town01`
- `"Town02"`: `/Game/Carla/Maps/Town02`
- `"Town03"`: `/Game/Carla/Maps/Town03`
- `"Town04"`: `/Game/Carla/Maps/Town04`

**Example**:
```python
scenario = {
    "map": "Town03",
    "actors": {...},
    # ...
}
```

**Sources**: [src/macad_gym/carla/scenarios.py:44-62]()

### Map Selection in Configuration

Maps can also be specified via environment configuration:

```json
{
    "scenarios": "DEFAULT_SCENARIO_TOWN1",
    "env": {
        "server_map": "/Game/Carla/Maps/Town01"
    }
}
```

**Sources**: [src/macad_gym/carla/config.json:1-19]()

## Weather Distribution

Scenarios can specify weather conditions via the `weather_distribution` field, which contains a list of CARLA weather preset IDs (0-14).

### Predefined Weather Sets

```python
TEST_WEATHERS = [0, 2, 5, 7, 9, 10, 11, 12, 13]
TRAIN_WEATHERS = [1, 3, 4, 6, 8]
PAPER_TEST_WEATHERS = [1, 8, 5, 3]  # clear day, clear sunset, daytime rain, daytime after rain
PAPER_TRAIN_WEATHERS = [2, 14]  # cloudy daytime, soft rain at sunset
```

During scenario initialization, a weather preset is randomly selected from the distribution. This enables training and testing under varied conditions.

**Sources**: [src/macad_gym/carla/scenarios.py:11-15]()

## NPC Traffic Spawning

Scenarios specify background traffic via `num_vehicles` and `num_pedestrians` fields. The `apply_traffic` function in [src/macad_gym/core/controllers/traffic.py:10-125]() spawns and manages NPC actors.

### Traffic Spawning Process

```mermaid
graph TB
    subgraph "Vehicle Spawning"
        GetBlueprints["Get vehicle blueprints<br/>Filter by 'vehicle.*'"]
        SafeFilter["Optional: Filter unsafe<br/>vehicles if safe=True"]
        GetSpawns["Get spawn points<br/>from map"]
        RandomShuffle["Shuffle spawn points"]
        SpawnLoop["For each spawn point:<br/>Random blueprint<br/>Random color/driver"]
        TrySpawn["world.try_spawn_actor"]
        SetAutopilot["vehicle.set_autopilot<br/>via TrafficManager"]
    end
    
    subgraph "Pedestrian Spawning"
        GetWalkerBP["Get walker blueprints<br/>Filter by 'walker.pedestrian.*'"]
        GetControllerBP["Get controller BP<br/>'controller.ai.walker'"]
        RandomLocs["Get random navigation<br/>locations"]
        SpawnWalker["Spawn walker at location"]
        SpawnController["Spawn controller<br/>attached to walker"]
        StartWalker["controller.start<br/>controller.go_to_location"]
    end
    
    subgraph "Traffic Manager Config"
        SetSpeed["global_percentage_speed_difference<br/>30.0%"]
        SetCrossing["set_pedestrians_cross_factor<br/>percentagePedestriansCrossing"]
    end
    
    GetBlueprints --> SafeFilter
    SafeFilter --> GetSpawns
    GetSpawns --> RandomShuffle
    RandomShuffle --> SpawnLoop
    SpawnLoop --> TrySpawn
    TrySpawn --> SetAutopilot
    
    GetWalkerBP --> GetControllerBP
    GetControllerBP --> RandomLocs
    RandomLocs --> SpawnWalker
    SpawnWalker --> SpawnController
    SpawnController --> StartWalker
    
    SetAutopilot --> SetSpeed
    StartWalker --> SetCrossing
```

### Traffic Parameters

**num_vehicles**: Number of NPC vehicles to spawn. Vehicles are assigned random blueprints, colors, and spawn points. All vehicles use autopilot mode controlled by TrafficManager.

**num_pedestrians**: Number of NPC pedestrians to spawn. Pedestrians are spawned at random navigation-valid locations with AI controllers that make them walk to random destinations.

**safe mode**: When `safe=True`, filters out certain vehicle types:
- Vehicles with ≠ 4 wheels
- Microlino, Carlacola, Cybertruck
- T2, Sprinter, Firetruck, Ambulance

**Sources**: [src/macad_gym/core/controllers/traffic.py:10-125]()

### TrafficManager Configuration

After spawning, the TrafficManager is configured with:
- `global_percentage_speed_difference(30.0)`: NPCs drive 30% slower than speed limit
- `set_pedestrians_cross_factor`: Controls pedestrian crossing behavior

**Sources**: [src/macad_gym/core/controllers/traffic.py:123]()

## Scenario Usage Examples

### Example 1: Using Predefined Scenario by Name

```python
from macad_gym.carla.scenarios import Scenarios

# Resolve scenario by name
scenario = Scenarios.resolve_scenarios_parameter("SSUI3C_TOWN3")
# Returns the SSUI3C_TOWN3 dictionary
```

### Example 2: Using Predefined Scenario in Environment

```json
{
    "scenarios": "DEFAULT_SCENARIO_TOWN1",
    "env": {...},
    "actors": {...}
}
```

### Example 3: Custom Multi-Agent Scenario

```python
from macad_gym.carla.scenarios import build_ma_scenario

custom_scenario = build_ma_scenario(
    map="Town01",
    actors={
        "vehicle1": {"start": 36, "end": 40},  # Node IDs
        "vehicle2": {"start": [100.0, 200.0, 0.5], "end": [200.0, 200.0, 0.5]}  # Coordinates
    },
    vehicles=5,
    pedestrians=10,
    max_steps=1000,
    weathers=[0, 1, 2]
)
```

### Example 4: Direct Scenario Dictionary

```python
scenario = {
    "map": "Town03",
    "actors": {
        "car1": {"start": [170.5, 80, 0.4], "end": [144, 59, 0]},
        "car2": {"start": [188, 59, 0.4], "end": [167, 75.7, 0.13]}
    },
    "num_vehicles": 0,
    "num_pedestrians": 0,
    "weather_distribution": [0],
    "max_steps": 500
}
```

**Sources**: [src/macad_gym/carla/scenarios.py:352-369](), [src/macad_gym/carla/config.json:2]()

## Scenario Resolution Flow

```mermaid
graph TB
    subgraph "Environment Creation"
        EnvConfig["Environment Config<br/>scenarios parameter"]
    end
    
    subgraph "Scenario Resolution"
        Resolve["Scenarios.resolve_scenarios_parameter"]
        CheckType{"Input Type?"}
        
        DictPath["Dict: Return as-is"]
        StrPath["Str: Lookup by name"]
        ListPath["List: Resolve each name"]
        
        GetParam["Scenarios.get_scenario_parameter"]
        LocalMap["Scenarios.local_map"]
        Found{"Found?"}
        ReturnScenario["Return scenario dict"]
        ReturnName["Return original string"]
    end
    
    subgraph "Usage"
        ParseScenario["Parse scenario dict<br/>Extract map, actors, traffic"]
        LoadMap["Load CARLA map"]
        ResolvePositions["Resolve actor positions<br/>Coordinates or Node IDs"]
        SpawnActors["Spawn actors at<br/>start positions"]
        SpawnTraffic["Spawn NPC traffic<br/>apply_traffic"]
    end
    
    EnvConfig --> Resolve
    Resolve --> CheckType
    
    CheckType -->|"dict"| DictPath
    CheckType -->|"str"| StrPath
    CheckType -->|"list"| ListPath
    
    StrPath --> GetParam
    ListPath --> GetParam
    GetParam --> LocalMap
    LocalMap --> Found
    Found -->|"Yes"| ReturnScenario
    Found -->|"No"| ReturnName
    DictPath --> ReturnScenario
    
    ReturnScenario --> ParseScenario
    ParseScenario --> LoadMap
    LoadMap --> ResolvePositions
    ResolvePositions --> SpawnActors
    SpawnActors --> SpawnTraffic
```

**Sources**: [src/macad_gym/carla/scenarios.py:352-369]()

---

**Summary**: Scenarios define complete driving tasks in MACAD-Gym, including map selection, actor placement, traffic conditions, and episode parameters. The flexible position specification system supports both precise coordinates and convenient node IDs. The `Scenarios` class provides 34+ predefined scenarios ranging from simple lane-keeping to complex multi-agent intersections, with easy extensibility for custom scenarios.

---

