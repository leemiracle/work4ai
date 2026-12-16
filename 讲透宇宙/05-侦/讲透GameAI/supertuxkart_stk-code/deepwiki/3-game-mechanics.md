<!-- source: DeepWiki mcp.deepwiki.com · repo supertuxkart/stk-code · page 3 Game Mechanics · fetched 2026-11-12 -->

# Game Mechanics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/stk_config.xml
- src/config/stk_config.cpp
- src/config/stk_config.hpp
- src/karts/abstract_kart.cpp
- src/karts/abstract_kart.hpp
- src/karts/kart.cpp
- src/karts/kart.hpp
- src/karts/kart_model.cpp
- src/karts/kart_model.hpp
- src/karts/kart_properties.cpp
- src/karts/kart_properties.hpp
- src/modes/follow_the_leader.cpp
- src/modes/follow_the_leader.hpp
- src/modes/linear_world.cpp
- src/modes/linear_world.hpp
- src/modes/standard_race.cpp
- src/modes/standard_race.hpp
- src/modes/three_strikes_battle.cpp
- src/modes/three_strikes_battle.hpp
- src/modes/world.cpp
- src/modes/world.hpp
- src/modes/world_with_rank.cpp
- src/modes/world_with_rank.hpp
- src/race/race_manager.cpp
- src/race/race_manager.hpp
- src/states_screens/race_result_gui.cpp
- src/states_screens/race_result_gui.hpp

</details>



## Overview

This page provides an overview of SuperTuxKart's core gameplay mechanics systems, explaining how karts move, races progress, and game elements interact. Game mechanics form the foundation of the player experience, defining how the game feels to play and behaves during different scenarios.

For more detailed information on specific subsystems, see:
- [Kart System](#3.1) for detailed kart dynamics and physics
- [Race and Game Modes](#3.2) for specific race types and rules
- [Track System](#3.3) for track design and interactions
- [Items and Power-ups](#3.4) for item collection and usage
- [AI System](#3.5) for computer-controlled opponents

## Core Systems Architecture

SuperTuxKart's game mechanics are built on several integrated systems that work together to create the racing experience.

### World System Architecture

The World class hierarchy provides the framework for all game modes, managing game state, physics, and all entities in the racing environment.

#### World Class Hierarchy

```mermaid
classDiagram
    WorldStatus <|-- World
    World <|-- WorldWithRank
    WorldWithRank <|-- LinearWorld
    LinearWorld <|-- StandardRace
    LinearWorld <|-- FollowTheLeader
    LinearWorld <|-- LapTrial
    World <|-- BattleWorld
    BattleWorld <|-- ThreeStrikesBattle
    BattleWorld <|-- FreeForAll
    BattleWorld <|-- CaptureTheFlag
    BattleWorld <|-- SoccerWorld
    
    class WorldStatus {
        +setPhase()
        +getPhase()
        +getClock()
    }
    
    class World {
        +init()
        +reset()
        +update()
        +createKart()
        +updateGraphics()
        +terminateRace()
    }
    
    class LinearWorld {
        +updateRacePosition()
        +getDistanceDownTrackForKart()
        +newLap()
    }
    
    class BattleWorld {
        +eliminateKart()
        +getKartLife()
    }
```

Sources: [src/modes/world.hpp](), [src/modes/world.cpp](), [src/modes/linear_world.hpp](), [src/modes/three_strikes_battle.hpp]()

### Race Flow and State Management

All race modes follow a common sequence of phases managed by the WorldStatus class:

```mermaid
stateDiagram-v2
    [*] --> SETUP_PHASE: "World created"
    SETUP_PHASE --> READY_PHASE: "Track loaded"
    READY_PHASE --> SET_PHASE: "Countdown starts"
    SET_PHASE --> GO_PHASE: "Start signal"
    GO_PHASE --> RACE_PHASE: "Race begins"
    RACE_PHASE --> FINISH_PHASE: "All finished"
    RACE_PHASE --> DELAY_FINISH_PHASE: "First kart finished"
    DELAY_FINISH_PHASE --> FINISH_PHASE: "Delay complete"
    FINISH_PHASE --> [*]: "Results shown"
```

Sources: [src/modes/world.cpp:699-724](), [src/modes/world.cpp:726-802]()

### System Component Interactions

The following diagram shows how major game systems interact during gameplay:

```mermaid
graph TD
    RaceManager["RaceManager<br>(Race configuration)"] --> World["World<br>(Game state & physics)"]
    
    World --> Karts["Karts<br>(Player & AI vehicles)"]
    World --> Track["Track<br>(Racing environment)"]
    World --> Items["Items & Powerups<br>(Gameplay elements)"]
    
    Karts --> Physics["Physics<br>(Movement & collision)"]
    Karts --> Controllers["Controllers<br>(Input handling)"]
    
    Controllers --> PlayerInput["Player Input"]
    Controllers --> AI["AI Logic"]
    
    Karts --> Items
    Track --> Physics
```

Sources: [src/race/race_manager.hpp](), [src/karts/kart.hpp](), [src/modes/world.hpp]()

## Kart Mechanics

The Kart system is central to gameplay, providing the vehicles that players control on the track.

### Kart Object Structure

```mermaid
graph TD
    Kart["Kart"] --> Controller["Controller<br>(Input handling)"]
    Kart --> PhysicsComponents["Physics Components"]
    Kart --> VisualComponents["Visual Components"]
    Kart --> Properties["Kart Properties"]
    
    PhysicsComponents --> Vehicle["btKart Vehicle"]
    PhysicsComponents --> MaxSpeed["MaxSpeed<br>(Speed management)"]
    PhysicsComponents --> Skidding["Skidding<br>(Drift mechanics)"]
    PhysicsComponents --> Terrain["TerrainInfo"]
    
    VisualComponents --> KartModel["KartModel"]
    VisualComponents --> KartGFX["KartGFX<br>(Visual effects)"]
    
    Properties --> Characteristics["Characteristics<br>(Performance stats)"]
```

Sources: [src/karts/kart.hpp:71-291](), [src/karts/kart.cpp:107-159]()

### Kart Physics System

Karts use a custom implementation based on the Bullet physics engine. Key components include:

1. **Chassis** - A compound collision shape created in `createPhysics()` method
2. **Wheels** - Four wheels with suspension and friction properties
3. **Engine** - Applies force to move the kart forward via `applyEngineForce()`
4. **MaxSpeed** - Manages current maximum speed based on terrain, powerups, etc.
5. **TerrainInfo** - Tracks what surface the kart is driving on
6. **Skidding** - Handles drift mechanics and mini-boosts

Sources: [src/karts/kart.cpp:659-798](), [src/karts/kart.hpp:112-147]()

### Speed Management

Kart speed is managed through a complex system that takes into account various factors:

```mermaid
graph TD
    MaxSpeed["MaxSpeed"] --> BaseSpeed["Base speed<br>(from kart properties)"]
    
    Modifiers["Speed modifiers"] --> Terrain["Terrain effects<br>(e.g., mud, grass)"]
    Modifiers --> Items["Item effects<br>(e.g., zipper, nitro)"]
    Modifiers --> Powerups["Powerup effects<br>(e.g., anchor, parachute)"]
    Modifiers --> Skidding["Skidding bonuses"]
    
    BaseSpeed --> ActualSpeed["Actual maximum speed"]
    Modifiers --> ActualSpeed
    
    ActualSpeed --> Engine["Engine force application"]
    Engine --> Movement["Kart movement"]
```

Sources: [src/karts/kart.cpp:479-494](), [src/karts/max_speed.hpp]()

## Race Management System

The race management system controls race progress, lap counting, and finish conditions.

### Race Manager

The `RaceManager` class serves as the central coordinator for race configuration and state:

```mermaid
graph TD
    RaceManager["RaceManager"] --> MajorModes["Major Modes<br>(GP, Single Race)"]
    RaceManager --> MinorModes["Minor Modes<br>(Race types, Battle modes)"]
    RaceManager --> RaceConfig["Race Configuration<br>(Track, laps, karts)"]
    RaceManager --> KartInfo["Kart Information<br>(Type, properties)"]
    
    MajorModes -- "Configures" --> World
    MinorModes -- "Determines" --> World["World<br>(Actual gameplay)"]
    RaceConfig -- "Sets up" --> World
    KartInfo -- "Creates" --> Karts["Karts"]
    
    World -- "Reports to" --> RaceManager
    Karts -- "Exist in" --> World
```

Sources: [src/race/race_manager.hpp:88-1135](), [src/race/race_manager.cpp:119-214]()

### Linear Race Progression

For standard races, the `LinearWorld` class handles race progression:

1. **Track Sectors** - Divide the track to monitor kart progress
2. **Lap Counting** - Track completion of full circuits
3. **Distance Calculation** - Determine precise race progression for each kart
4. **Race Position** - Calculate kart rankings during the race

Sources: [src/modes/linear_world.cpp:268-296](), [src/modes/linear_world.hpp]()

## Item and Powerup System

The item system provides strategic gameplay elements through collectible powerups.

### Item Mechanics

```mermaid
graph TD
    ItemCollection["Item Collection<br>(Item boxes on track)"] --> PowerupAssignment["Powerup Assignment<br>(Based on position)"]
    
    PowerupAssignment --> KartInventory["Kart's Powerup Inventory"]
    
    KartInventory --> PowerupUsage["Powerup Usage<br>(Player-triggered)"]
    
    PowerupUsage --> OffensiveItems["Offensive Items<br>(Projectiles, traps)"]
    PowerupUsage --> DefensiveItems["Defensive Items<br>(Shields, swappers)"]
    PowerupUsage --> BoostItems["Boost Items<br>(Nitro, zipper)"]
    
    OffensiveItems --> TargetEffects["Effects on Target Karts"]
    DefensiveItems --> SelfEffects["Effects on Using Kart"]
    BoostItems --> SpeedEffects["Speed Modification"]
```

Sources: [src/karts/kart.cpp:558-562](), [src/karts/kart.cpp:315-358]()

### Powerup Types and Effects

| Powerup Type | Effect | Implementation |
|--------------|--------|----------------|
| Bowling Ball | Rolling projectile | `ProjectileManager::fireBowlingBall()` |
| Cake | Flying projectile | `ProjectileManager::fireCake()` |
| Bubblegum | Sticky trap | `bubblegum_ticks` counter in `Kart` |
| Zipper | Speed boost | `handleZipper()` in `Kart` |
| Nitro | Consumable boost | `updateNitro()` in `Kart` |
| Plunger | Vision obstruction | `blockViewWithPlunger()` in `Kart` |

Sources: [src/karts/kart.cpp:606-617](), [src/karts/kart.hpp:207-213]()

## Game Flow Mechanics

The progression of a race follows a standard pattern:

1. **Initialization** - World and karts created (`World::init()`)
2. **Reset** - Karts positioned at start line (`World::reset()`)
3. **Countdown** - Ready, Set, Go sequence
4. **Race** - Main gameplay period (`World::update()` called each frame)
5. **Finish** - Race completion and results (`World::terminateRace()`)

Sources: [src/modes/world.cpp:155-303](), [src/modes/world.cpp:726-802]()

## Battle Mode Mechanics

Battle modes like Three Strikes Battle have unique mechanics:

1. **Lives System** - Each kart has 3 lives (visualized as tires)
2. **Hit Detection** - Collisions with items cause life loss
3. **Elimination** - Karts are removed when all lives are lost
4. **Victory** - Last kart standing wins

Sources: [src/modes/three_strikes_battle.cpp:98-169](), [src/modes/three_strikes_battle.hpp]()

## Game Difficulty and Balancing

SuperTuxKart implements various balancing mechanics to ensure fun gameplay:

### Difficulty Levels

The game features four AI difficulty levels defined in `stk_config.xml`:

| Difficulty | AI Characteristics | Implementation |
|------------|-------------------|----------------|
| EASY | Basic driving, slow speed | Limited item usage, no shortcuts |
| MEDIUM | Better driving, moderate speed | Some item usage, basic shortcuts |
| HARD | Advanced driving, fast speed | Strategic items, most shortcuts |
| BEST | Expert driving, maximum speed | Optimal item usage, all shortcuts |

Sources: [data/stk_config.xml:349-425](), [src/karts/kart_properties.cpp]()

### Rubber-Banding Mechanics

To keep races competitive, rubber-banding provides assistance to trailing karts:

1. **Item Distribution** - Better items for karts further back
2. **AI Speed Adjustment** - Leading AI karts are slowed down
3. **Catchup Boosts** - Enhanced slipstream and nitro efficiency for trailing karts

Sources: [data/stk_config.xml:361-366](), [data/stk_config.xml:380-384](), [data/stk_config.xml:399-401]()

## Configuration and Customization

Game mechanics parameters are centralized in `stk_config.xml`, including:

- Physics settings (friction, gravity, etc.)
- Default kart properties
- AI difficulty behaviors
- Item and powerup properties
- Race scoring parameters

This configuration allows easy adjustment of game mechanics for balancing and modding.

Sources: [data/stk_config.xml](), [src/config/stk_config.cpp]()

## Conclusions

SuperTuxKart's game mechanics form an integrated system where kart physics, race management, item usage, and AI work together to create the racing experience. The modular design supports different game modes while maintaining consistent core mechanics across the game.

---

