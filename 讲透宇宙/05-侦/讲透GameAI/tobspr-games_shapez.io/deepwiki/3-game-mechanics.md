<!-- source: DeepWiki mcp.deepwiki.com · repo tobspr-games/shapez.io · page 3 Game Mechanics · fetched 2026-11-12 -->

# Game Mechanics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- res/ui/icons/blueprint_marker_inverted.png
- res/ui/icons/current_goal_marker_inverted.png
- src/css/ingame_hud/unlock_notification.scss
- src/js/game/belt_path.js
- src/js/game/buildings/rotater.js
- src/js/game/components/belt.js
- src/js/game/components/item_ejector.js
- src/js/game/components/item_processor.js
- src/js/game/components/underground_belt.js
- src/js/game/hub_goals.js
- src/js/game/hud/parts/unlock_notification.js
- src/js/game/shape_definition.js
- src/js/game/shape_definition_manager.js
- src/js/game/systems/belt.js
- src/js/game/systems/item_acceptor.js
- src/js/game/systems/item_ejector.js
- src/js/game/systems/item_processor.js
- src/js/game/systems/item_processor_overlays.js
- src/js/game/systems/underground_belt.js
- src/js/game/tutorial_goals.js
- src/js/game/tutorial_goals_mappings.js

</details>



This document provides a detailed overview of the core gameplay mechanics in shapez.io, explaining how the different systems work together to create the factory automation gameplay. For information about the general codebase structure, see [Overview](#1). For specific details about individual buildings, see [Building System](#3.1).

## Core Game Systems Overview

The game mechanics are built around several interconnected systems that handle item movement, processing, and progression.

```mermaid
graph TD
    subgraph "Core Game Loop"
        GameRoot --> BeltSystem
        GameRoot --> ItemProcessorSystem
        GameRoot --> UndergroundBeltSystem
        GameRoot --> ItemEjectorSystem
        GameRoot --> ItemAcceptorSystem
        GameRoot --> HubGoals
    end
    
    BeltSystem -->|"moves items on"| BeltPath
    
    ItemEjectorSystem -->|"outputs to"| BeltSystem
    ItemProcessorSystem -->|"processes items for"| ItemEjectorSystem
    ItemAcceptorSystem -->|"accepts items for"| ItemProcessorSystem
    
    UndergroundBeltSystem -->|"tunnels items between"| BeltPath
    
    ShapeDefinitionManager -->|"defines"| ShapeDefinition
    ShapeDefinition -->|"transported as"| BeltPath
    
    HubGoals -->|"tracks delivery of"| ShapeDefinition
    HubGoals -->|"unlocks"| Buildings
    HubGoals -->|"manages"| Upgrades
```

Sources: [src/js/game/hub_goals.js:12-576](). [src/js/game/systems/belt.js:19-564](). [src/js/game/systems/item_processor.js:30-642]().

## Item Transport System

The item transport system is responsible for moving items around the factory. It consists of two main components: belts and belt paths.

### Belt System

Belts are the primary means of moving items in the game. They form connected paths that transport items from one building to another.

```mermaid
graph TD
    subgraph "Belt System Components"
        BeltSystem -->|"manages"| BeltPath
        BeltPath -->|"contains"| BeltComponent["Belt Components"]
        BeltSystem -->|"finds connections using"| FindFollowUpEntity["findFollowUpEntity()"]
        BeltSystem -->|"finds inputs using"| FindSupplyingEntity["findSupplyingEntity()"]
    end
    
    subgraph "Item Flow"
        BuildingA["Source Building"] -->|"ejects items"| ItemEjectorComponent
        ItemEjectorComponent -->|"places on"| BeltPath
        BeltPath -->|"transfers to"| ItemAcceptorComponent
        ItemAcceptorComponent -->|"inputs to"| BuildingB["Destination Building"]
    end
    
    BeltPath -->|"maintains"| SpacingToFirstItem["spacingToFirstItem"]
    BeltPath -->|"stores"| Items["items array [distance, item]"]
```

Sources: [src/js/game/systems/belt.js:19-564](). [src/js/game/belt_path.js:24-594]().

The `BeltSystem` handles the creation, management, and updating of belt paths. When belts are placed or removed, the system recalculates the paths to ensure items flow correctly. Each belt is represented by a `BeltComponent` which contains its direction and references to its assigned path.

Key aspects of the belt system:

- **Belt Paths**: A belt path is a sequence of connected belts that form a single logical unit for optimized item transport
- **Item Spacing**: Items maintain proper spacing on belts (controlled by `globalConfig.itemSpacingOnBelts`)
- **Automatic path merging/splitting**: When belts are added or removed, paths are automatically recalculated

Belt paths are represented by the `BeltPath` class, which handles the logic for adding, moving, and removing items on the path. Each path maintains its list of entities (the belts that make up the path) and a list of items on the path with their positions.

### Underground Belts

Underground belts extend the transport system by allowing items to pass beneath other buildings. They work in pairs - an entrance (sender) and an exit (receiver).

```mermaid
graph LR
    subgraph "Underground Belt Mechanics"
        EntranceBelt["Sender (Entrance)"] -->|"tunnelItems"| ExitBelt["Receiver (Exit)"]
        UndergroundBeltSystem -->|"manages"| UndergroundBeltComponent
        UndergroundBeltComponent -->|"stores"| PendingItems["pendingItems [item, time]"]
    end
    
    EntranceBelt -->|"tryAcceptExternalItem()"| ItemEnters["Item enters tunnel"]
    ItemEnters -->|"added to pendingItems"| ItemTravels["Item travels underground"]
    ItemTravels -->|"after travel duration"| ItemEmerges["Item emerges"]
    ItemEmerges -->|"through"| ExitBelt
    
    Tier["Belt Tier"] -->|"determines"| MaxDistance["Maximum Tunnel Distance"]
```

Sources: [src/js/game/systems/underground_belt.js:20-353](). [src/js/game/components/underground_belt.js:9-116]().

The `UndergroundBeltSystem` manages the movement of items through underground belts. Key features include:

- **Tiered distances**: Higher tier underground belts can span greater distances
- **Smart placement**: Can automatically remove regular belts and redundant tunnels when placing new tunnels
- **Limited capacity**: Tunnels have a maximum capacity based on their length

## Item Processing System

The item processing system handles the transformation of items through various processors like cutters, rotaters, stackers, and painters.

```mermaid
graph TD
    subgraph "Item Processor System"
        ItemProcessorSystem -->|"manages"| ItemProcessorComponent
        ItemProcessorComponent -->|"has"| ProcessorType["Processor Type (enumItemProcessorTypes)"]
        ItemProcessorComponent -->|"maintains"| InputSlots["Input Slots Map"]
        ItemProcessorComponent -->|"tracks"| OngoingCharges["ongoingCharges array"]
        ItemProcessorComponent -->|"queues"| QueuedEjects["queuedEjects array"]
    end
    
    subgraph "Processing Flow"
        ItemInput["Item Input"] -->|"stored in"| InputSlots
        InputSlots -->|"when sufficient inputs"| StartCharge["Start Processing (startNewCharge())"]
        StartCharge -->|"type-specific handler"| ItemProcessed["Item Processing"]
        ItemProcessed -->|"after remainingTime=0"| QueuedEjects
        QueuedEjects -->|"when ejector available"| ItemOutput["Item Output"]
    end
    
    ProcessorType -->|"determines"| ProcessingHandler["Processing Handler"]
    ProcessingSpeed["Processing Speed"] -->|"affects"| ProcessingTime["Time per Charge"]
```

Sources: [src/js/game/systems/item_processor.js:65-642](). [src/js/game/components/item_processor.js:5-144]().

The `ItemProcessorSystem` handles all item processing in the game. Each processor has a specific type that determines how it transforms items. The processing flow typically follows these steps:

1. Items enter the processor and are stored in input slots
2. When sufficient inputs are available, a processing charge begins
3. After the processing time completes, the charge produces output items
4. Output items are queued for ejection
5. Items are ejected when space is available

The system supports many processor types, including:

- **Cutters**: Split shapes in half or quarters
- **Rotaters**: Rotate shapes clockwise, counter-clockwise, or 180 degrees
- **Stackers**: Combine two shapes by stacking them
- **Painters**: Apply colors to shapes
- **Mixers**: Combine colors to create new ones
- **Balancers**: Distribute items across multiple outputs

## Item Ejection and Acceptance

Items move between buildings through the ejector and acceptor systems.

```mermaid
graph TD
    subgraph "Item Transfer Between Buildings"
        ItemEjectorSystem -->|"manages"| ItemEjectorComponent
        ItemAcceptorSystem -->|"manages"| ItemAcceptorComponent
        
        ItemEjectorComponent -->|"contains"| EjectorSlots["Ejector Slots [pos, direction, item]"]
        ItemAcceptorComponent -->|"contains"| AcceptorSlots["Acceptor Slots [pos, direction, filter]"]
        
        Building1["Source Building"] -->|"ejects through"| EjectorSlots
        EjectorSlots -->|"transfers to"| AcceptorSlots
        AcceptorSlots -->|"accepts into"| Building2["Destination Building"]
    end
    
    TryEject["tryEject()"] -->|"puts item in"| EjectorSlot["Ejector Slot"]
    EjectorSlot -->|"animates transfer"| Progress["item progress"]
    Progress -->|"when complete"| TryPassOver["tryPassOverItem()"]
    TryPassOver -->|"if compatible"| AcceptorSlot["Acceptor Slot"]
```

Sources: [src/js/game/systems/item_ejector.js:17-417](). [src/js/game/systems/item_acceptor.js:9-106](). [src/js/game/components/item_ejector.js:9-154]().

The item transfer system consists of two main components:

1. **Item Ejectors**: Handle outputting items from buildings
2. **Item Acceptors**: Handle receiving items into buildings

Each building can have multiple ejector and acceptor slots, each with specific positions and directions. The ejector system updates item progress as they move out of the building, and when an item reaches the end of its ejection animation, it attempts to hand it over to the next building or belt.

## Shape System

Shapes are the main items processed in the game. They consist of layers of colored quadrants that can be manipulated by various processors.

```mermaid
graph TD
    subgraph "Shape Definition Structure"
        ShapeDefinition -->|"contains"| Layers["Layers Array"]
        Layers -->|"contains"| ShapeLayer["Shape Layer [4 quadrants]"]
        ShapeLayer -->|"contains"| ShapeLayerItem["ShapeLayerItem [subShape, color]"]
        
        ShapeLayerItem -->|"has"| SubShape["SubShape (rect, circle, star, windmill)"]
        ShapeLayerItem -->|"has"| Color["Color (red, green, blue, etc.)"]
    end
    
    subgraph "Shape Operations"
        ShapeDefinitionManager -->|"provides"| ShapeOperations["Shape Operations"]
        ShapeOperations -->|"includes"| CutOperation["shapeActionCut*()"]
        ShapeOperations -->|"includes"| RotateOperation["shapeActionRotate*()"]
        ShapeOperations -->|"includes"| StackOperation["shapeActionStack()"]
        ShapeOperations -->|"includes"| PaintOperation["shapeActionPaint*()"]
    end
    
    ShapeDefinition -->|"serializes as"| ShapeHash["Shape Hash (short key)"]
    ShapeDefinition -->|"rendered as"| ShapeVisual["Visual Representation"]
```

Sources: [src/js/game/shape_definition.js:10-532](). [src/js/game/shape_definition_manager.js:11-256]().

The shape system is built around the `ShapeDefinition` class, which defines the structure and appearance of shapes. Each shape consists of:

- Up to 4 layers stacked vertically
- Each layer has 4 quadrants (top-right, bottom-right, bottom-left, top-left)
- Each quadrant can have a shape type (rectangle, circle, star, windmill) and a color

The `ShapeDefinitionManager` provides operations for manipulating shapes:

- **Cutting**: Split shapes horizontally, vertically, or into quadrants
- **Rotating**: Rotate shapes clockwise, counter-clockwise, or 180 degrees
- **Stacking**: Combine two shapes by placing one on top of the other
- **Painting**: Apply colors to shapes

Shapes are uniquely identified by a hash string (short key) which encodes their complete structure and can be used for serialization and comparison.

## Progression System

The progression system is centered around the Hub, which accepts shape deliveries and rewards the player with new buildings and upgrades.

```mermaid
graph TD
    subgraph "Hub Goals System"
        HubGoals -->|"manages"| Level["Current Level"]
        HubGoals -->|"tracks"| StoredShapes["Stored Shapes"]
        HubGoals -->|"manages"| UpgradeLevels["Upgrade Levels"]
        HubGoals -->|"stores"| GainedRewards["Gained Rewards"]
        
        Level -->|"determines"| CurrentGoal["Current Goal"]
        CurrentGoal -->|"defines"| RequiredShape["Required Shape"]
        CurrentGoal -->|"defines"| RequiredAmount["Required Amount"]
        CurrentGoal -->|"provides"| Reward["Unlock Reward"]
        
        DeliverShape["handleDefinitionDelivered()"] -->|"updates"| StoredShapes
        StoredShapes -->|"compared to"| RequiredAmount
        RequiredAmount -->|"when met"| LevelUp["onGoalCompleted()"]
        LevelUp -->|"increments"| Level
        LevelUp -->|"adds to"| GainedRewards
        LevelUp -->|"triggers"| UnlockNotification["Unlock Notification"]
    end
    
    HubGoals -->|"provides"| UpgradeImprovements["Upgrade Improvements"]
    UpgradeImprovements -->|"affects"| GameSpeeds["Belt/Miner/Processor Speeds"]
```

Sources: [src/js/game/hub_goals.js:14-576](). [src/js/game/hud/parts/unlock_notification.js:14-188](). [src/js/game/tutorial_goals.js:5-38]().

The progression system is managed by the `HubGoals` class, which tracks the player's current level, delivered shapes, and unlocked content. The progression works as follows:

1. Each level has a goal requiring delivery of a specific shape in a specific quantity
2. When the player delivers the required shapes, the level is completed
3. Completing a level unlocks a reward (new building or technology)
4. Higher levels introduce more complex shape requirements

The game also includes an upgrade system where players can spend shapes to improve various aspects of their factory:

- Belt speed
- Mining speed
- Processor speeds
- Underground belt distance

For later levels, the game transitions to "freeplay mode" where goals are procedurally generated with increasing complexity.

## System Interactions

The game's systems interact in complex ways to create the complete gameplay experience:

```mermaid
graph TD
    subgraph "System Interactions"
        Player["Player Actions"] -->|"places"| Buildings["Buildings"]
        Buildings -->|"connect via"| BeltSystem
        Buildings -->|"process items using"| ItemProcessorSystem
        
        ItemEjectorSystem -->|"outputs to"| BeltSystem
        BeltSystem -->|"delivers to"| ItemAcceptorSystem
        ItemAcceptorSystem -->|"inputs to"| ItemProcessorSystem
        ItemProcessorSystem -->|"creates outputs for"| ItemEjectorSystem
        
        UndergroundBeltSystem -->|"extends"| BeltSystem
        
        HubGoals -->|"accepts"| Shapes["Shapes"]
        HubGoals -->|"unlocks"| Buildings
        HubGoals -->|"improves"| GameSpeeds["Game Speeds (belts, miners, etc.)"]
        
        ShapeDefinitionManager -->|"defines"| Shapes
        ItemProcessorSystem -->|"transforms"| Shapes
    end
```

Sources: [src/js/game/hub_goals.js:14-576](). [src/js/game/systems/belt.js:19-564](). [src/js/game/systems/item_processor.js:65-642](). [src/js/game/systems/item_ejector.js:17-417]().

The integration between these systems creates the core gameplay loop:

1. Players build factories using buildings unlocked through progression
2. Buildings process shapes through cutting, rotating, painting, and stacking
3. Belts transport shapes between buildings
4. Completed shapes are delivered to the Hub to unlock new content
5. Upgrades improve the efficiency of the factory

Each system operates independently but in coordination with others, creating an interconnected factory automation experience.

## Performance Optimizations

The game implements several performance optimizations to handle large factories efficiently:

1. **Belt Paths**: Connected belts form single "path" entities for efficient updates
2. **Cached Connections**: Building connections are cached to avoid recalculations
3. **Stale Area Detection**: Only recalculate changed areas of the factory
4. **Shape Caching**: Shape definitions and their visual representations are cached
5. **Item Compression**: Items on belts can be compressed for performance

Sources: [src/js/game/belt_path.js:24-594](). [src/js/game/systems/belt.js:19-564](). [src/js/game/systems/item_ejector.js:17-417]().

---

