<!-- source: DeepWiki mcp.deepwiki.com · repo Anuken/Mindustry · extra page Unit AI and Control Systems · fetched 2026-11-12 -->

# Unit AI and Control Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/src/mindustry/ai/BlockIndexer.java
- core/src/mindustry/ai/ControlPathfinder.java
- core/src/mindustry/ai/Pathfinder.java
- core/src/mindustry/ai/UnitCommand.java
- core/src/mindustry/ai/UnitStance.java
- core/src/mindustry/ai/WaveSpawner.java
- core/src/mindustry/ai/types/BuilderAI.java
- core/src/mindustry/ai/types/CommandAI.java
- core/src/mindustry/ai/types/FlyingAI.java
- core/src/mindustry/ai/types/GroundAI.java
- core/src/mindustry/ai/types/MinerAI.java
- core/src/mindustry/ai/types/RepairAI.java
- core/src/mindustry/ai/types/SuicideAI.java
- core/src/mindustry/editor/DrawOperation.java
- core/src/mindustry/editor/EditorRenderer.java
- core/src/mindustry/editor/EditorTile.java
- core/src/mindustry/editor/EditorTool.java
- core/src/mindustry/editor/MapEditor.java
- core/src/mindustry/editor/MapEditorDialog.java
- core/src/mindustry/editor/MapView.java
- core/src/mindustry/editor/WaveGraph.java
- core/src/mindustry/editor/WaveInfoDialog.java
- core/src/mindustry/entities/Units.java
- core/src/mindustry/entities/comp/BuilderComp.java
- core/src/mindustry/entities/comp/MinerComp.java
- core/src/mindustry/entities/units/AIController.java
- core/src/mindustry/game/SpawnGroup.java
- core/src/mindustry/game/Team.java
- core/src/mindustry/game/Teams.java
- core/src/mindustry/graphics/CacheLayer.java
- core/src/mindustry/graphics/FloorRenderer.java
- core/src/mindustry/graphics/LightRenderer.java
- core/src/mindustry/graphics/Pixelator.java
- core/src/mindustry/input/Binding.java
- core/src/mindustry/world/Build.java
- core/src/mindustry/world/Tile.java
- core/src/mindustry/world/blocks/ConstructBlock.java
- core/src/mindustry/world/blocks/power/SolarGenerator.java

</details>



## Purpose and Scope

This page documents the AI and control systems that govern unit behavior in Mindustry. It covers the `UnitController` interface hierarchy, autonomous AI types (`GroundAI`, `FlyingAI`, `CommandAI`), targeting mechanisms, and the RTS command infrastructure. It also details the pathfinding integration used by these controllers to navigate the game world.

---

## Controller Architecture Overview

Every unit entity has a `UnitController` that determines its behavior each frame. Controllers form a hierarchy where different implementations provide autonomous AI, player commands, or logic processor control.

**Controller Assignment Diagram**

```mermaid
graph TB
    Unit["Unit Entity<br/>(UnitComp.controller)"]
    
    Assignment["Controller Assignment<br/>UnitType.controller function"]
    
    PlayerCheck{"playerControllable<br/>AND<br/>(player OR RTS AI)"}
    
    AICheck{"Team AI<br/>AND<br/>NOT RTS"}
    
    CommandAI["CommandAI<br/>(Player/RTS Control)"]
    DefaultAI["Default AI Provider<br/>UnitType.aiController"]
    
    FlyingCheck{"UnitType.flying"}
    
    FlyingAI["FlyingAI<br/>(Autonomous Air)"]
    GroundAI["GroundAI<br/>(Autonomous Ground)"]
    
    LogicOverride["LogicAI Override<br/>When processor controls unit"]
    
    Unit -->|"assigns via<br/>UnitType.controller"| Assignment
    Assignment --> PlayerCheck
    
    PlayerCheck -->|"Yes"| CommandAI
    PlayerCheck -->|"No"| AICheck
    
    AICheck -->|"Yes"| DefaultAI
    AICheck -->|"No"| CommandAI
    
    DefaultAI --> FlyingCheck
    FlyingCheck -->|"true"| FlyingAI
    FlyingCheck -->|"false"| GroundAI
    
    CommandAI -.->|"replaced by<br/>logic processor"| LogicOverride
    FlyingAI -.->|"replaced by<br/>logic processor"| LogicOverride
    GroundAI -.->|"replaced by<br/>logic processor"| LogicOverride
```

**Sources:** [core/src/mindustry/entities/units/AIController.java:20-20](), [core/src/mindustry/ai/types/CommandAI.java:18-18]()

---

## UnitController Base Interface

The `UnitController` interface defines the contract for all unit control implementations. Each controller updates the unit's movement, targeting, and actions every frame. The primary implementation base is `AIController`.

| Method | Purpose |
|--------|---------|
| `unit()` | Returns the controlled unit |
| `unit(Unit)` | Sets the controlled unit |
| `isLogicControllable()` | Whether logic processors can override this controller. Returns `true` by default in `AIController` but `false` in `CommandAI` if a command is active. |
| `updateUnit()` | Called each frame to control the unit. Manages visuals, targeting, and movement. |

**Sources:** [core/src/mindustry/entities/units/AIController.java:20-119](), [core/src/mindustry/ai/types/CommandAI.java:107-109]()

---

## Autonomous AI Controllers

### GroundAI and FlyingAI

These controllers provide autonomous behavior for units. `AIController` provides the foundation for weapon handling and basic movement, while subclasses implement specific navigation.

**AI Update Cycle:**
1. **Fallback Check**: If `useFallback()` is true, it delegates to a `fallback` controller.
2. **Visuals**: Updates unit rotation and "wobble" effects for flying units.
3. **Targeting**: Calls `updateTargeting()` to find enemies and `updateWeapons()` to aim and fire.
4. **Movement**: `updateMovement()` (implemented by subclasses) handles navigation towards targets.

**Sources:** [core/src/mindustry/entities/units/AIController.java:45-56](), [core/src/mindustry/entities/units/AIController.java:102-108]()

### Pathfinding Integration

AI units navigate using the `Pathfinder` and `ControlPathfinder` systems. Ground units typically follow flowfields to reach objectives like the enemy core.

| Path Type | Implementation | Description |
|-----------|----------------|-------------|
| `costGround` | `Pathfinder` | Standard ground navigation, avoiding deep water and solid blocks. |
| `costLegs` | `Pathfinder` | Navigation for legged units, allowing movement over most terrain but avoiding deep water. |
| `costNaval` | `Pathfinder` | Navigation for water-based units, requiring liquid tiles. |

**Sources:** [core/src/mindustry/ai/Pathfinder.java:44-92](), [core/src/mindustry/ai/ControlPathfinder.java:31-80]()

---

## CommandAI - Player and RTS Control

`CommandAI` allows players to issue direct orders to units. It maintains a `commandQueue` and handles complex state transitions between commanding, mining, and building.

### Command and Stance System

`CommandAI` operates based on `UnitCommand` and `UnitStance`. 

- **UnitCommand**: Defines the high-level objective (e.g., `moveCommand`, `mineCommand`, `attackCommand`).
- **UnitStance**: Modifies behavior within a command (e.g., `pursueTarget`, `patrol`, `boost`). Stances are stored as a `Bits` set.

**Stance Logic:**
- Stances can be incompatible with each other; setting one may clear others via `incompatibleStanceBits`.
- The `stanceChanged()` method propagates changes to sub-controllers.

**Sources:** [core/src/mindustry/ai/types/CommandAI.java:43-53](), [core/src/mindustry/ai/types/CommandAI.java:66-96]()

### Update Logic Flow

```mermaid
graph TD
    Start["updateUnit()"]
    
    StanceCheck["Check Auto-Stances<br/>(e.g. Auto-Mine)"]
    
    TargetPursuit["Pursue Target?<br/>(pursueTarget stance)"]
    
    QueueCleanup["Remove Invalid Targets<br/>from commandQueue"]
    
    ControllerCheck{"Has commandController?"}
    
    UseSubController["Update sub-controller<br/>(e.g. BuilderAI, MinerAI)"]
    
    DefaultBehavior["Execute defaultBehavior()<br/>Move to targetPos / attackTarget"]
    
    BoostCheck["Check Boost Stance"]
    
    Start --> StanceCheck
    StanceCheck --> TargetPursuit
    TargetPursuit --> QueueCleanup
    QueueCleanup --> ControllerCheck
    
    ControllerCheck -->|"Yes"| UseSubController
    ControllerCheck -->|"No"| DefaultBehavior
    
    DefaultBehavior --> BoostCheck
```

**Sources:** [core/src/mindustry/ai/types/CommandAI.java:116-171]()

---

## Targeting System

Targeting is handled by `AIController` using utility methods in `Units` and `BlockIndexer`.

### Target Selection Pipeline

AI units periodically search for targets based on timers (`timerTarget`).

1. **Main Target**: Found using `findMainTarget()`, which prioritizes units over buildings.
2. **Weapon Mounts**: Each weapon mount on a unit can have its own `mount.target` if the unit is not `singleTarget`.
3. **Validation**: `Units.invalidateTarget()` checks if a target is still valid (exists, in range, correct team).

**Sources:** [core/src/mindustry/entities/units/AIController.java:172-225](), [core/src/mindustry/entities/Units.java:151-167]()

### Block Indexing

The `BlockIndexer` optimizes targeting by maintaining spatial quadrants of specific block types and damaged buildings.

- **Damaged Buildings**: Tracked in `damagedTiles` sequences per team.
- **Flagged Blocks**: AI can search for blocks with specific `BlockFlag` (e.g., `core`, `turret`, `generator`).
- **Ores**: Floor and wall ores are indexed in quadrants to allow miners to find resources efficiently.

**Sources:** [core/src/mindustry/ai/BlockIndexer.java:36-51](), [core/src/mindustry/ai/BlockIndexer.java:94-116]()

---

## Construction and Repair AI

Units with building capabilities (controlled by `BuilderComp`) use specialized logic to execute `BuildPlan` queues.

### Construction Logic

1. **Validation**: `validatePlans()` removes plans that are already complete or impossible.
2. **Selection**: The unit finds the closest valid plan within `buildRange`.
3. **Execution**:
    - **Placement**: Calls `Call.beginPlace()` to start a `ConstructBlock`.
    - **Deconstruction**: Calls `Call.beginBreak()` to remove blocks.
4. **Progress**: The unit increments `buildCounter` and applies progress to the `ConstructBuild` entity at the tile.

**Sources:** [core/src/mindustry/entities/comp/BuilderComp.java:57-74](), [core/src/mindustry/entities/comp/BuilderComp.java:110-174](), [core/src/mindustry/world/Build.java:71-160]()

### ConstructBlock Lifecycle

When a unit builds, the target tile is replaced with a `ConstructBlock`. Once progress reaches 100%, `constructFinish` is called to place the final `Block` and its associated `Building`.

**Sources:** [core/src/mindustry/world/blocks/ConstructBlock.java:72-121](), [core/src/mindustry/world/blocks/ConstructBlock.java:163-205]()

---

