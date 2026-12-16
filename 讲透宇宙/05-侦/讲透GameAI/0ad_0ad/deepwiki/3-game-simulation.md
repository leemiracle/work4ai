<!-- source: DeepWiki mcp.deepwiki.com · repo 0ad/0ad · page 3 Game Simulation · fetched 2026-11-12 -->

# Game Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- binaries/data/mods/public/globalscripts/AttackEffects.js
- binaries/data/mods/public/globalscripts/Math.js
- binaries/data/mods/public/globalscripts/ModificationTemplates.js
- binaries/data/mods/public/globalscripts/tests/test_AttackEffects.js
- binaries/data/mods/public/gui/reference/civinfo/Sections/Subsection.js
- binaries/data/mods/public/gui/reference/civinfo/Sections/Subsections/BonusesSubsection.js
- binaries/data/mods/public/gui/reference/common/ReferencePage.js
- binaries/data/mods/public/gui/reference/common/TemplateLister.js
- binaries/data/mods/public/gui/reference/common/TemplateLoader.js
- binaries/data/mods/public/gui/reference/common/TemplateParser.js
- binaries/data/mods/public/gui/reference/common/TemplateVariant.js
- binaries/data/mods/public/gui/reference/common/common.js
- binaries/data/mods/public/gui/reference/viewer/ViewerPage.js
- binaries/data/mods/public/maps/random/rmgen-common/wall_builder.js
- binaries/data/mods/public/simulation/components/AttackDetection.js
- binaries/data/mods/public/simulation/components/AutoBuildable.js
- binaries/data/mods/public/simulation/components/BattleDetection.js
- binaries/data/mods/public/simulation/components/BuildRestrictions.js
- binaries/data/mods/public/simulation/components/Builder.js
- binaries/data/mods/public/simulation/components/BuildingAI.js
- binaries/data/mods/public/simulation/components/Formation.js
- binaries/data/mods/public/simulation/components/FormationAttack.js
- binaries/data/mods/public/simulation/components/Foundation.js
- binaries/data/mods/public/simulation/components/GarrisonHolder.js
- binaries/data/mods/public/simulation/components/Garrisonable.js
- binaries/data/mods/public/simulation/components/Gate.js
- binaries/data/mods/public/simulation/components/Health.js
- binaries/data/mods/public/simulation/components/Looter.js
- binaries/data/mods/public/simulation/components/Pack.js
- binaries/data/mods/public/simulation/components/Promotion.js
- binaries/data/mods/public/simulation/components/Repairable.js
- binaries/data/mods/public/simulation/components/SkirmishReplacer.js
- binaries/data/mods/public/simulation/components/TurretHolder.js
- binaries/data/mods/public/simulation/components/Turretable.js
- binaries/data/mods/public/simulation/components/UnitAI.js
- binaries/data/mods/public/simulation/components/UnitMotionFlying.js
- binaries/data/mods/public/simulation/components/Upgrade.js
- binaries/data/mods/public/simulation/components/ValueModificationManager.js
- binaries/data/mods/public/simulation/components/WallPiece.js
- binaries/data/mods/public/simulation/components/WallSet.js
- binaries/data/mods/public/simulation/components/interfaces/AutoBuildable.js
- binaries/data/mods/public/simulation/components/interfaces/SkirmishReplacer.js
- binaries/data/mods/public/simulation/components/interfaces/UnitAI.js
- binaries/data/mods/public/simulation/components/tests/test_AutoBuildable.js
- binaries/data/mods/public/simulation/components/tests/test_Builder.js
- binaries/data/mods/public/simulation/components/tests/test_EntityLimits.js
- binaries/data/mods/public/simulation/components/tests/test_Foundation.js
- binaries/data/mods/public/simulation/components/tests/test_GarrisonHolder.js
- binaries/data/mods/public/simulation/components/tests/test_Garrisonable.js
- binaries/data/mods/public/simulation/components/tests/test_Garrisoning.js
- binaries/data/mods/public/simulation/components/tests/test_Math.js
- binaries/data/mods/public/simulation/components/tests/test_Pack.js
- binaries/data/mods/public/simulation/components/tests/test_Promotion.js
- binaries/data/mods/public/simulation/components/tests/test_TurretHolder.js
- binaries/data/mods/public/simulation/components/tests/test_Turrets.js
- binaries/data/mods/public/simulation/components/tests/test_UnitAI.js
- binaries/data/mods/public/simulation/components/tests/test_UnitMotionFlying.js
- binaries/data/mods/public/simulation/components/tests/test_UpgradeModification.js
- binaries/data/mods/public/simulation/data/attack_effects/applystatus.json
- binaries/data/mods/public/simulation/data/attack_effects/capture.json
- binaries/data/mods/public/simulation/data/attack_effects/damage.json
- binaries/data/mods/public/simulation/helpers/ObstructionSnap.js
- binaries/data/mods/public/simulation/helpers/Setup.js
- binaries/data/mods/public/simulation/helpers/Transform.js
- binaries/data/mods/public/simulation/templates/special/filter/foundation.xml
- binaries/data/mods/public/simulation/templates/special/formations/anti_cavalry.xml
- binaries/data/mods/public/simulation/templates/special/formations/battle_line.xml
- binaries/data/mods/public/simulation/templates/special/formations/box.xml
- binaries/data/mods/public/simulation/templates/special/formations/column_closed.xml
- binaries/data/mods/public/simulation/templates/special/formations/column_open.xml
- binaries/data/mods/public/simulation/templates/special/formations/flank.xml
- binaries/data/mods/public/simulation/templates/special/formations/line_closed.xml
- binaries/data/mods/public/simulation/templates/special/formations/line_open.xml
- binaries/data/mods/public/simulation/templates/special/formations/phalanx.xml
- binaries/data/mods/public/simulation/templates/special/formations/scatter.xml
- binaries/data/mods/public/simulation/templates/special/formations/skirmish.xml
- binaries/data/mods/public/simulation/templates/special/formations/syntagma.xml
- binaries/data/mods/public/simulation/templates/special/formations/testudo.xml
- binaries/data/mods/public/simulation/templates/special/formations/wedge.xml
- binaries/data/mods/public/simulation/templates/template_formation.xml
- source/lib/file/vfs/tests/test_vfs_util.h
- source/lib/file/vfs/vfs_util.cpp
- source/lib/file/vfs/vfs_util.h
- source/simulation2/MessageTypes.h
- source/simulation2/TypeList.h
- source/simulation2/components/CCmpFootprint.cpp
- source/simulation2/components/CCmpObstruction.cpp
- source/simulation2/components/CCmpObstructionManager.cpp
- source/simulation2/components/CCmpPathfinder.cpp
- source/simulation2/components/CCmpPathfinder_Common.h
- source/simulation2/components/CCmpPosition.cpp
- source/simulation2/components/CCmpRangeManager.cpp
- source/simulation2/components/CCmpUnitRenderer.cpp
- source/simulation2/components/ICmpObstruction.cpp
- source/simulation2/components/ICmpObstruction.h
- source/simulation2/components/ICmpObstructionManager.cpp
- source/simulation2/components/ICmpObstructionManager.h
- source/simulation2/components/ICmpPathfinder.h
- source/simulation2/components/ICmpPosition.cpp
- source/simulation2/components/ICmpPosition.h
- source/simulation2/components/ICmpRangeManager.cpp
- source/simulation2/components/ICmpRangeManager.h
- source/simulation2/components/ICmpTerrain.cpp
- source/simulation2/components/ICmpUnitMotion.cpp
- source/simulation2/components/ICmpUnitMotion.h
- source/simulation2/components/ICmpUnitRenderer.h
- source/simulation2/components/tests/test_CommandQueue.h
- source/simulation2/components/tests/test_HierPathfinder.h
- source/simulation2/components/tests/test_ObstructionManager.h
- source/simulation2/components/tests/test_Position.h
- source/simulation2/components/tests/test_RangeManager.h
- source/simulation2/helpers/Grid.h
- source/simulation2/helpers/HierarchicalPathfinder.cpp
- source/simulation2/helpers/HierarchicalPathfinder.h
- source/simulation2/helpers/LongPathfinder.cpp
- source/simulation2/helpers/LongPathfinder.h
- source/simulation2/helpers/Pathfinding.h
- source/simulation2/helpers/PriorityQueue.h
- source/simulation2/helpers/Selection.cpp
- source/simulation2/helpers/Selection.h
- source/simulation2/helpers/Spatial.h
- source/simulation2/helpers/VertexPathfinder.cpp
- source/simulation2/helpers/VertexPathfinder.h
- source/simulation2/scripting/JSInterface_Simulation.cpp
- source/simulation2/scripting/JSInterface_Simulation.h
- source/simulation2/scripting/MessageTypeConversions.cpp
- source/simulation2/serialization/SerializeTemplates.h
- source/simulation2/tests/test_SerializeTemplates.h

</details>



The Game Simulation system is the core of 0 A.D.'s gameplay mechanics, managing the state of entities in the game world and their interactions. This system handles unit movement, combat, construction, formations, and other gameplay elements that define how the game world evolves over time. For information about the rendering of these entities, see [Rendering System](#4).

## Entity Component System Architecture

0 A.D. uses an Entity Component System (ECS) architecture where game objects (entities) are composed of components that define their behavior and capabilities. This separation allows for flexible entity design and efficient processing of specific game systems.

```mermaid
classDiagram
    class Entity {
        +entity_id_t id
        +GetComponent()
        +HasComponent()
    }
    
    class ICmpPosition {
        +GetPosition()
        +SetPosition()
        +GetRotation()
        +SetRotation()
    }
    
    class ICmpUnitAI {
        +UnitFsmSpec
        +Walk()
        +Attack()
        +Gather()
        +HandleMessage()
    }
    
    class ICmpRangeManager {
        +CreateActiveQuery()
        +ExecuteQuery()
        +GetLosVisibility()
    }
    
    class ICmpPathfinder {
        +ComputePathAsync()
        +ComputeShortPathAsync()
        +CheckMovement()
    }
    
    class ICmpObstructionManager {
        +AddStaticShape()
        +AddUnitShape()
        +TestLine()
        +Rasterize()
    }
    
    Entity *-- ICmpPosition
    Entity *-- ICmpUnitAI
    Entity o-- ICmpPathfinder
    Entity o-- ICmpRangeManager
    Entity o-- ICmpObstructionManager
```

In this architecture:
- Entities are containers with unique IDs
- Components provide specific functionality (Position, Health, UnitAI, etc.)
- Systems operate on components of specific types through message passing

Sources:
- [source/simulation2/TypeList.h]()
- [source/simulation2/MessageTypes.h]()
- [source/simulation2/components/ICmpRangeManager.h]()
- [source/simulation2/components/ICmpObstructionManager.h]()
- [source/simulation2/components/ICmpUnitMotion.h]()

## Spatial Management

### Range Manager

The Range Manager (`CCmpRangeManager`) is a critical system component responsible for spatial queries, visibility determination, and entity interaction ranges.

```mermaid
flowchart TD
    subgraph "Range Manager Components"
        RQ["Range Queries"]
        LOS["Line of Sight"]
        Visibility["Visibility Tracking"]
        SpatialIndex["Spatial Subdivision"]
    end
    
    Position["Entity Positions"] --> SpatialIndex
    SpatialIndex --> FastSpatial["FastSpatialSubdivision"]
    RQ --> |"CreateActiveQuery"| QuerySystem["Active Query System"]
    LOS --> |"Updates"| FogOfWar["Player Visibility"]
    
    QuerySystem --> |"FindEntitiesInRange"| UnitAI["Unit AI Decision-Making"]
    QuerySystem --> |"FindAttackableTargets"| Combat["Combat System"]
    
    Visibility --> |"GetLosVisibility"| Rendering["Scene Rendering"]
```

Key functionalities:
- **Range Queries**: Efficiently find entities within a specified range
- **Line of Sight (LOS)**: Calculate what entities can see
- **Visibility Tracking**: Manage fog of war and explored areas
- **Spatial Subdivision**: Optimize spatial queries through grid-based partitioning

Sources:
- [source/simulation2/components/CCmpRangeManager.cpp:352-853]()
- [source/simulation2/components/ICmpRangeManager.h:32-143]()
- [source/simulation2/components/ICmpRangeManager.cpp]()

### Obstruction Manager

The Obstruction Manager (`CCmpObstructionManager`) handles physical collisions between entities, determining where units can move and where structures can be placed.

```mermaid
flowchart TD
    subgraph "Obstruction Manager"
        USh["Unit Shapes"]
        SSh["Static Shapes"]
        Spatial["Spatial Subdivision"]
        CollisionCheck["Collision Detection"]
    end
    
    UnitMotion["Unit Motion"] --> |"TestMovement"| CollisionCheck
    BuildPlacement["Building Placement"] --> |"TestPlacement"| CollisionCheck
    
    USh --> |"AddUnitShape"| Spatial
    SSh --> |"AddStaticShape"| Spatial
    Spatial --> CollisionCheck
    
    CollisionCheck --> |"BlockMovement"| Pathfinder["Pathfinder"]
    CollisionCheck --> |"ValidateBuilding"| Foundation["Foundation"]
```

The system maintains:
- **Unit Shapes**: Typically circular collision shapes for moving units
- **Static Shapes**: Rectangular shapes for buildings and other immobile entities
- **Spatial Query**: Fast collision detection using spatial subdivision

Sources:
- [source/simulation2/components/CCmpObstructionManager.cpp:126-183]()
- [source/simulation2/components/ICmpObstructionManager.h:25-160]()
- [source/simulation2/components/CCmpObstruction.cpp]()

## Unit Behavior System

The Unit AI system (`UnitAI.js`) defines how units respond to player commands and interact with the game world through a sophisticated Finite State Machine (FSM).

```mermaid
stateDiagram-v2
    [*] --> INDIVIDUAL.IDLE
    
    INDIVIDUAL.IDLE --> INDIVIDUAL.WALKING: Order.Walk
    INDIVIDUAL.IDLE --> INDIVIDUAL.COMBAT.ATTACKING: Order.Attack
    INDIVIDUAL.IDLE --> INDIVIDUAL.GATHER: Order.Gather
    INDIVIDUAL.IDLE --> INDIVIDUAL.GARRISON.APPROACHING: Order.Garrison
    INDIVIDUAL.IDLE --> INDIVIDUAL.REPAIR.APPROACHING: Order.Repair
    INDIVIDUAL.IDLE --> INDIVIDUAL.FLEEING: Order.Flee
    INDIVIDUAL.IDLE --> FORMATIONMEMBER.IDLE: Join Formation
    
    INDIVIDUAL.WALKING --> INDIVIDUAL.IDLE: Reached destination
    INDIVIDUAL.WALKINGANDFIGHTING --> INDIVIDUAL.COMBAT.ATTACKING: Enemy in range
    
    INDIVIDUAL.COMBAT.ATTACKING --> INDIVIDUAL.IDLE: Enemy defeated
    INDIVIDUAL.COMBAT.ATTACKING --> INDIVIDUAL.COMBAT.APPROACHING: Enemy out of range
    
    INDIVIDUAL.GATHER --> INDIVIDUAL.GATHER.APPROACHING: Resource not in range
    INDIVIDUAL.GATHER.GATHERING --> INDIVIDUAL.GATHER.RETURNINGRESOURCE: Resource gathered
    
    INDIVIDUAL.GARRISON.APPROACHING --> INDIVIDUAL.GARRISON.GARRISONING: Reached garrison building
    INDIVIDUAL.GARRISON.GARRISONING --> INDIVIDUAL.IDLE: Garrisoned
    
    FORMATIONMEMBER.IDLE --> FORMATIONMEMBER.WALKING: Formation moves
    FORMATIONMEMBER.WALKING --> FORMATIONMEMBER.IDLE: Formation stops
    FORMATIONMEMBER.IDLE --> INDIVIDUAL.IDLE: Leave formation
```

Key features:
- **State Machine**: Complex hierarchical FSM with main states like INDIVIDUAL and FORMATIONMEMBER
- **Order Processing**: Handles player commands (Walk, Attack, Gather, etc.)
- **Reactivity**: Responds to environmental changes and enemy presence
- **Message System**: Communicates with other components through messages

Sources:
- [binaries/data/mods/public/simulation/components/UnitAI.js:1-170]()
- [binaries/data/mods/public/simulation/components/UnitAI.js:194-246]()
- [binaries/data/mods/public/simulation/components/tests/test_UnitAI.js:23-107]()

## Formation System

The Formation system (`Formation.js`) manages how groups of units move and position themselves collectively, maintaining specific shapes and coordinated movement.

```mermaid
flowchart TD
    subgraph "Formation System"
        FC["Formation Controller Entity"]
        FCmp["Formation Component"]
        Members["Member Units"]
        FormOffsets["Unit Position Offsets"]
    end
    
    subgraph "Formation Types"
        Box["Box"]
        Line["Line"]
        Column["Column"]
        Wedge["Wedge"]
        Testudo["Testudo"]
    end
    
    Player["Player Command"] --> |"CreateFormation"| FC
    FC --> |"SetMembers"| FCmp
    FCmp --> |"GetMembers"| Members
    FCmp --> |"ComputeFormationOffsets"| FormOffsets
    
    FormOffsets --> |"AssignPositions"| Members
    FormOffsets --> |"SpeedMultiplier"| Movement["Synchronized Movement"]
    
    FCmp --> FormTypes["Formation Shapes"]
    FormTypes --> Box
    FormTypes --> Line
    FormTypes --> Column
    FormTypes --> Wedge
    FormTypes --> Testudo
```

Formation mechanics:
- **Controller Entity**: A special entity manages the formation
- **Member Management**: Add/remove units from formation
- **Position Calculation**: Determine optimal positions for each unit
- **Speed Control**: Adjust formation speed based on slowest member
- **Shape Configuration**: Different formation types for different situations
- **Coordinated Movement**: Members move as a cohesive unit

Sources:
- [binaries/data/mods/public/simulation/components/Formation.js:1-68]()
- [binaries/data/mods/public/simulation/components/Formation.js:94-160]()
- [binaries/data/mods/public/simulation/templates/template_formation.xml]()

## Pathfinding System

The Pathfinding system (`CCmpPathfinder`) calculates paths for unit movement, handling terrain features, obstacles, and unit sizes.

```mermaid
flowchart TD
    subgraph "Pathfinding Hierarchy"
        PathReq["Path Request"]
        CCmpPF["CCmpPathfinder"]
        LongPF["LongPathfinder"]
        HierPF["HierarchicalPathfinder"]
        VertexPF["VertexPathfinder"]
        NavGrid["Navigation Grid"]
    end
    
    UnitAI["Unit AI"] --> |"ComputePathAsync"| PathReq
    PathReq --> CCmpPF
    
    CCmpPF --> |"Long Distance"| LongPF
    CCmpPF --> |"Hierarchical"| HierPF
    CCmpPF --> |"Short Distance"| VertexPF
    
    Terrain["Terrain Data"] --> NavGrid
    Obstruction["Obstruction Data"] --> NavGrid
    NavGrid --> LongPF
    NavGrid --> HierPF
    NavGrid --> VertexPF
    
    LongPF --> |"Returns"| PathResult["Path Result"]
    VertexPF --> |"Returns"| PathResult
    PathResult --> |"MoveTo"| UnitMotion["Unit Motion"]
```

Pathfinding involves:
- **Multiple Algorithms**: Different approaches for short and long distances
- **Hierarchical Approach**: Optimize path computation for large distances
- **Passability Classes**: Different unit types have different movement capabilities
- **Obstacle Avoidance**: Routes around buildings, units, and terrain features
- **Asynchronous Computation**: Calculate paths without blocking the main game thread

Sources:
- [source/simulation2/components/CCmpPathfinder.cpp:50-225]()
- [source/simulation2/components/CCmpPathfinder_Common.h:29-130]()
- [source/simulation2/helpers/HierarchicalPathfinder.cpp:37-136]()

## Construction System

The Construction system handles building placement, foundations, and the construction process.

```mermaid
flowchart TD
    subgraph "Construction Process"
        BP["Building Placement"]
        Found["Foundation Creation"]
        BR["Build Restrictions"]
        Build["Building Construction"]
        Completion["Building Completion"]
    end
    
    Player["Player Command"] --> |"Build"| BP
    BP --> |"CheckPlacement"| BR
    BR --> |"ValidLocation"| Found
    
    subgraph "Foundation Component"
        Builders["Builder Units"]
        Progress["Construction Progress"]
        Resources["Resource Cost"]
    end
    
    Found --> Foundation["Foundation Entity"]
    Foundation --> Builders
    Builders --> |"Build()"| Progress
    Progress --> |"IsFinished()"| Completion
    Completion --> |"ChangeEntityTemplate()"| FinalBuilding["Final Building"]
    
    TerrainCheck["Terrain Type"] --> BR
    TerritoryCheck["Territory Control"] --> BR
    DistanceCheck["Distance Rules"] --> BR
```

Key components:
- **Build Restrictions**: Rules for valid building placement
- **Foundation**: Temporary entity representing a building under construction
- **Builder Units**: Workers that contribute to construction progress
- **Construction Progress**: Tracks completion percentage
- **Transformation**: Foundation converts to the final building when complete

Sources:
- [binaries/data/mods/public/simulation/components/Foundation.js:1-64]()
- [binaries/data/mods/public/simulation/components/Foundation.js:296-326]()
- [binaries/data/mods/public/simulation/components/BuildRestrictions.js:1-53]()
- [binaries/data/mods/public/simulation/helpers/Transform.js:4-34]()

## Health and Combat System

The Health and Combat system handles unit hitpoints, damage, and death mechanics.

```mermaid
flowchart TD
    subgraph "Combat System"
        Attack["Attack Component"]
        Health["Health Component"]
        Damage["Damage Calculation"]
        Death["Death Handling"]
    end
    
    UnitAI["Unit AI"] --> |"OrderAttack"| Attack
    Attack --> |"TakeDamage()"| Damage
    Damage --> |"Reduce()"| Health
    Health --> |"GetHitpoints() == 0"| Death
    
    RangeCheck["Range Check"] --> Attack
    LineOfSight["Line of Sight"] --> Attack
    
    Death --> |"HandleDeath()"| DeathEffects["Death Effects"]
    Death --> |"DestroyEntity()"| EntityRemoval["Entity Removal"]
    
    subgraph "Health Features"
        Regen["Health Regeneration"]
        DamageStates["Damage Visual States"]
        Healing["Healing Capability"]
    end
    
    Health --> Regen
    Health --> DamageStates
    Health --> Healing
```

Key aspects:
- **Health Management**: Track unit hitpoints and maximum health
- **Damage System**: Calculate and apply damage to units
- **Death Handling**: Process unit death, spawn corpses or effects
- **Health Regeneration**: Some units can recover health over time
- **Visual Feedback**: Update unit visuals based on health state

Sources:
- [binaries/data/mods/public/simulation/components/Health.js:1-52]()
- [binaries/data/mods/public/simulation/components/Health.js:187-234]()
- [binaries/data/mods/public/simulation/components/BuildingAI.js:172-199]()

## Position Management

The Position component (`CCmpPosition`) tracks entity locations and orientations in the world.

```mermaid
flowchart TD
    subgraph "Position Component"
        Coords["Coordinates (x,y,z)"]
        Rotation["Rotation"]
        InWorld["In World Flag"]
        TurretParent["Turret Parent"]
    end
    
    UnitMotion["Unit Motion"] --> |"SetPosition"| Coords
    UnitMotion --> |"SetRotation"| Rotation
    
    Coords --> |"GetPosition"| RangeManager["Range Manager"]
    Coords --> |"GetPosition"| ObstructionManager["Obstruction Manager"]
    Coords --> |"GetPosition"| Rendering["Visual Rendering"]
    
    InWorld --> |"IsInWorld"| GameLogic["Game Logic"]
    TurretParent --> |"GetTurretParent"| GarrisonSystem["Garrison System"]
```

Position features:
- **World Coordinates**: Track entity location in 3D space
- **Rotation**: Entity orientation (including pitch and roll for some entities)
- **World Status**: Whether entity is currently in the world
- **Height Handling**: Entity height relative to terrain
- **Turret Attachment**: Support for entities attached to others (like turrets)

Sources:
- [source/simulation2/components/CCmpPosition.cpp:42-140]()
- [source/simulation2/components/CCmpPosition.cpp:174-220]()

## Garrison System

The Garrison system allows units to enter and occupy buildings or other entities.

```mermaid
flowchart TD
    subgraph "Garrison System"
        GHolder["GarrisonHolder Component"]
        Garrisonable["Garrisonable Component"]
        GarrisonList["Garrisoned Entities List"]
        LoadRange["Loading Range"]
    end
    
    UnitAI["Unit AI"] --> |"Garrison()"| Garrisonable
    Garrisonable --> |"Garrison()"| GHolder
    GHolder --> |"AddEntity"| GarrisonList
    
    GHolder --> |"GetHealRate()"| Healing["Healing Effect"]
    GHolder --> |"GetBuffs"| Buffs["Unit Buffs"]
    UnitAI --> |"CheckLoadingRange()"| LoadRange
    
    GHolder --> |"Eject()"| Ejection["Unit Ejection"]
    GHolder --> |"UnloadAll()"| MassEjection["Mass Ejection"]
```

Garrison features:
- **Entity Container**: Buildings can contain multiple units
- **Capacity Limits**: Buildings have maximum garrison capacity
- **Class Restrictions**: Only specific unit types can garrison
- **Loading Range**: Units must be close to garrison
- **Healing**: Garrisoned units can regenerate health
- **Ejection**: Units can leave garrison on command

Sources:
- [binaries/data/mods/public/simulation/components/GarrisonHolder.js:1-34]()
- [binaries/data/mods/public/simulation/components/GarrisonHolder.js:182-209]()

## Messages and Communication

The simulation system uses a message-passing architecture for communication between components.

```mermaid
flowchart TD
    subgraph "Message System"
        MT["Message Types"]
        MQ["Message Queue"]
        MH["Message Handlers"]
    end
    
    Entity1["Entity Component"] --> |"PostMessage()"| MT
    MT --> MQ
    MQ --> |"HandleMessage()"| MH
    MH --> |"Process"| Entity2["Target Component"]
    
    subgraph "Common Messages"
        Created["MT_Create"]
        Destroyed["MT_Destroy"]
        PositionChanged["MT_PositionChanged"]
        OwnershipChanged["MT_OwnershipChanged"]
        Attacked["MT_Attacked"]
    end
    
    MT --> Created
    MT --> Destroyed
    MT --> PositionChanged
    MT --> OwnershipChanged
    MT --> Attacked
```

Message system features:
- **Typed Messages**: Different message types for different events
- **Global vs Local**: Some messages are entity-specific, others global
- **Subscription Model**: Components subscribe to message types they care about
- **Asynchronous Processing**: Messages processed in update loops, not immediately
- **State Change Notification**: Used to notify about entity state changes

Sources:
- [source/simulation2/MessageTypes.h]()
- [source/simulation2/scripting/MessageTypeConversions.cpp]()

---

