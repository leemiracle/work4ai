<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRCT2/OpenRCT2 · page 4 Game Logic · fetched 2026-11-12 -->

# Game Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/openrct2-ui/windows/EditorBottomToolbar.cpp
- src/openrct2/Editor.cpp
- src/openrct2/Game.cpp
- src/openrct2/Game.h
- src/openrct2/GameState.cpp
- src/openrct2/GameState.h
- src/openrct2/GameStateSnapshots.cpp
- src/openrct2/Identifiers.h
- src/openrct2/interface/InteractiveConsole.cpp
- src/openrct2/management/Finance.cpp
- src/openrct2/management/Finance.h
- src/openrct2/network/NetworkAction.cpp
- src/openrct2/network/NetworkAction.h
- src/openrct2/object/RideObject.cpp
- src/openrct2/object/RideObject.h
- src/openrct2/park/Legacy.cpp
- src/openrct2/park/Legacy.h
- src/openrct2/park/ParkFile.cpp
- src/openrct2/park/ParkFile.h
- src/openrct2/peep/GuestPathfinding.cpp
- src/openrct2/rct1/S4Importer.cpp
- src/openrct2/rct2/S6Importer.cpp
- src/openrct2/ride/CableLift.cpp
- src/openrct2/ride/Ride.cpp
- src/openrct2/ride/Ride.h
- src/openrct2/ride/RideEntry.h
- src/openrct2/ride/RideRatings.cpp
- src/openrct2/ride/RideRatings.h
- src/openrct2/ride/RideTypes.h
- src/openrct2/ride/Vehicle.cpp
- src/openrct2/ride/Vehicle.h
- src/openrct2/scenario/Scenario.cpp
- src/openrct2/scenario/Scenario.h
- src/openrct2/scripting/bindings/world/ScPark.cpp
- src/openrct2/world/Footpath.cpp
- src/openrct2/world/Footpath.h
- src/openrct2/world/Map.cpp
- src/openrct2/world/Map.h
- src/openrct2/world/Park.cpp
- src/openrct2/world/Park.h
- src/openrct2/world/Wall.cpp
- test/tests/Pathfinding.cpp
- test/tests/S6ImportExportTests.cpp

</details>



The Game Logic system encompasses the core simulation systems that make OpenRCT2 function as a theme park management game. This includes the central game loop, vehicle physics, ride operations, world state management, entity AI, and park-level simulation.

For user interface aspects, see [UI System](#3). For data persistence and file formats, see [Data Management](#5). For multiplayer synchronization, see [Multiplayer](#6).

## Core Architecture

The game logic is built around a central `GameState_t` structure that contains all simulation state, updated through a main simulation loop that orchestrates updates across multiple subsystems.

### Game State Structure

```mermaid
graph TB
    subgraph "GameState_t"
        GS[GameState_t]
        DATE[date]
        TICKS[currentTicks]
        TILES[tileElements]
        RIDES[rides]
        PARK[park]
        GUESTS[numGuestsInPark]
        FINANCE[expenditureTable]
    end
    
    subgraph "Core Update Functions"
        UPDATE[gameStateUpdateLogic]
        VEHICLE_UPDATE[VehicleUpdateAll]
        RIDE_UPDATE[Ride::updateAll]
        PARK_UPDATE[Park::Update]
        MAP_UPDATE[MapUpdateTiles]
    end
    
    GS --> DATE
    GS --> TICKS
    GS --> TILES
    GS --> RIDES
    GS --> PARK
    
    UPDATE --> VEHICLE_UPDATE
    UPDATE --> RIDE_UPDATE
    UPDATE --> PARK_UPDATE
    UPDATE --> MAP_UPDATE
```

Sources: [src/openrct2/GameState.h:29-139](), [src/openrct2/Game.cpp:500-650]()

## Simulation Loop

The main game simulation operates through a tick-based system where `gameStateUpdateLogic` coordinates updates across all major subsystems.

### Update Flow

```mermaid
flowchart TD
    TICK[Game Tick] --> GAME_UPDATE[gameStateUpdateLogic]
    
    GAME_UPDATE --> DATE_UPDATE[DateUpdate]
    GAME_UPDATE --> SCENARIO_UPDATE[ScenarioUpdate]
    GAME_UPDATE --> CLIMATE_UPDATE[ClimateUpdate]
    GAME_UPDATE --> MAP_TILES[MapUpdateTiles]
    GAME_UPDATE --> PEEP_UPDATE[PeepUpdateAll]
    GAME_UPDATE --> VEHICLE_UPDATE[VehicleUpdateAll]
    GAME_UPDATE --> RIDE_UPDATE[Ride::updateAll]
    GAME_UPDATE --> PARK_UPDATE[Park::Update]
    GAME_UPDATE --> RESEARCH_UPDATE[ResearchUpdate]
    
    VEHICLE_UPDATE --> PHYSICS[Vehicle::UpdateTrackMotion]
    VEHICLE_UPDATE --> STATUS[Vehicle::SetState]
    VEHICLE_UPDATE --> SOUND[Vehicle::UpdateSound]
    
    RIDE_UPDATE --> OPERATIONS[Ride Operations]
    RIDE_UPDATE --> BREAKDOWN[Breakdown Management]
    RIDE_UPDATE --> RATINGS[Rating Calculations]
    
    PARK_UPDATE --> GUEST_GEN[generateGuests]
    PARK_UPDATE --> FINANCE_CALC[Financial Calculations]
    PARK_UPDATE --> RATING_CALC[Park Rating Update]
```

Sources: [src/openrct2/Game.cpp:500-650](), [src/openrct2/ride/Vehicle.cpp:619-633](), [src/openrct2/ride/Ride.cpp:1000-1200]()

## Vehicle and Physics System

The vehicle system handles complex physics simulation, state management, and ride operations through the `Vehicle` class hierarchy.

### Vehicle State Management

```mermaid
stateDiagram-v2
    [*] --> MovingToEndOfStation
    MovingToEndOfStation --> WaitingForPassengers
    WaitingForPassengers --> WaitingToDepart
    WaitingToDepart --> Departing
    Departing --> Travelling
    Travelling --> Arriving
    Arriving --> UnloadingPassengers
    UnloadingPassengers --> MovingToEndOfStation
    
    Travelling --> Crashing
    Crashing --> Crashed
    Crashed --> [*]
    
    Travelling --> TravellingBoat
    TravellingBoat --> Travelling
```

The `Vehicle::Update()` method coordinates physics, state transitions, and collision detection:

| Vehicle Status | Update Function | Purpose |
|----------------|-----------------|---------|
| `Travelling` | `UpdateTravelling()` | Physics simulation via `UpdateTrackMotion()` |
| `WaitingForPassengers` | `UpdateWaitingForPassengers()` | Load/unload peeps, restraint control |
| `Departing` | `UpdateDeparting()` | Launch sequence and state transition |
| `Crashing` | `UpdateCrash()` | Crash physics and passenger management |

Sources: [src/openrct2/ride/Vehicle.h:74-107](), [src/openrct2/ride/Vehicle.cpp:1000-2000]()

## Map and Tile System

The world is represented as a grid of `TileElement` objects managed through the map system, providing spatial organization for all game objects.

### Tile Element Architecture

```mermaid
graph TB
    subgraph "Map Management"
        TILE_INDEX[TilePointerIndex]
        TILE_ELEMENTS[tileElements vector]
        MAP_FIRST[MapGetFirstElementAt]
        MAP_SET[MapSetTileElement]
    end
    
    subgraph "TileElement Types"
        SURFACE[SurfaceElement]
        PATH[PathElement]
        TRACK[TrackElement]
        SCENERY[SmallSceneryElement]
        ENTRANCE[EntranceElement]
        WALL[WallElement]
    end
    
    subgraph "Spatial Operations"
        PATHFINDING[FootpathGetConnectedEdges]
        COLLISION[vehicle_update_track_motion]
        VISIBILITY[paint_session_generate]
    end
    
    TILE_INDEX --> TILE_ELEMENTS
    MAP_FIRST --> SURFACE
    MAP_FIRST --> PATH
    MAP_FIRST --> TRACK
    MAP_FIRST --> SCENERY
    
    PATH --> PATHFINDING
    TRACK --> COLLISION
    TILE_ELEMENTS --> VISIBILITY
```

Sources: [src/openrct2/world/Map.h:146-160](), [src/openrct2/world/Map.cpp:353-366](), [src/openrct2/world/tile_element/TileElement.h]()

## Entity Management System

Entities represent dynamic objects in the world including guests, staff, vehicles, and effects. The entity system manages lifecycle, AI behaviors, and spatial indexing.

### Entity Hierarchy

```mermaid
graph TB
    subgraph "EntityBase Hierarchy"
        ENTITY_BASE[EntityBase]
        PEEP[Peep]
        GUEST[Guest]
        STAFF[Staff]
        VEHICLE[Vehicle]
        MISC[Misc Entities]
    end
    
    subgraph "Entity Management"
        ENTITY_REGISTRY[EntityRegistry]
        ENTITY_LIST[EntityList]
        ENTITY_UPDATE[Entity Update Loop]
        SPATIAL_INDEX[EntityTileList]
    end
    
    subgraph "AI Systems"
        GUEST_AI[Guest::Update]
        STAFF_AI[Staff::Update]
        PATHFINDING[GuestPathfinding]
        DECISIONS[PeepThoughtProcess]
    end
    
    ENTITY_BASE --> PEEP
    PEEP --> GUEST
    PEEP --> STAFF
    ENTITY_BASE --> VEHICLE
    ENTITY_BASE --> MISC
    
    ENTITY_REGISTRY --> ENTITY_LIST
    ENTITY_LIST --> ENTITY_UPDATE
    ENTITY_UPDATE --> GUEST_AI
    ENTITY_UPDATE --> STAFF_AI
    GUEST_AI --> PATHFINDING
    GUEST_AI --> DECISIONS
```

Sources: [src/openrct2/entity/EntityBase.h](), [src/openrct2/entity/EntityRegistry.h](), [src/openrct2/entity/Guest.cpp](), [src/openrct2/peep/GuestPathfinding.cpp:30-50]()

## Park Management System

The park system handles high-level simulation including finances, guest generation, objectives, and overall park state.

### Park Simulation Components

```mermaid
graph LR
    subgraph "Park::Update Flow"
        PARK_UPDATE[Park::Update]
        GUEST_GEN[generateGuests]
        FINANCE_UPDATE[Financial Updates]
        RATING_UPDATE[Park Rating Calculation]
        OBJECTIVE_CHECK[Objective Progress]
    end
    
    subgraph "Financial System"
        EXPENDITURE[expenditureTable]
        RIDE_INCOME[Ride::calculateIncomePerHour]
        SHOP_SALES[Shop Revenue]
        UPKEEP[Ride Upkeep Costs]
    end
    
    subgraph "Guest Management"
        SPAWN_CALC[calculateGuestGenerationProbability]
        PEEP_SPAWN[GetRandomPeepSpawn]
        GUEST_CREATE[Guest::Generate]
        MARKETING[Marketing Effects]
    end
    
    PARK_UPDATE --> GUEST_GEN
    PARK_UPDATE --> FINANCE_UPDATE
    PARK_UPDATE --> RATING_UPDATE
    PARK_UPDATE --> OBJECTIVE_CHECK
    
    GUEST_GEN --> SPAWN_CALC
    SPAWN_CALC --> PEEP_SPAWN
    PEEP_SPAWN --> GUEST_CREATE
    MARKETING --> GUEST_GEN
    
    FINANCE_UPDATE --> EXPENDITURE
    FINANCE_UPDATE --> RIDE_INCOME
    FINANCE_UPDATE --> SHOP_SALES
    FINANCE_UPDATE --> UPKEEP
```

Sources: [src/openrct2/world/Park.cpp:400-600](), [src/openrct2/ride/Ride.cpp:391-436](), [src/openrct2/management/Finance.cpp]()

## Integration Patterns

The game logic systems integrate through several key patterns:

### State Synchronization
- `GameState_t` serves as the single source of truth
- Each subsystem reads from and writes to specific portions of game state
- Update order ensures consistency (e.g., vehicles update before collision detection)

### Event Propagation
- Vehicle crashes trigger news items and financial impacts
- Ride breakdowns affect guest satisfaction and park rating
- Guest actions influence ride popularity and queue lengths

### Spatial Queries
- Entities use `EntityTileList<T>` for efficient spatial lookups
- Pathfinding queries tile elements for navigation
- Collision detection uses map coordinates for vehicle-world interaction

Sources: [src/openrct2/GameState.h:29-139](), [src/openrct2/entity/EntityList.h](), [src/openrct2/world/Map.cpp:353-400]()

---

