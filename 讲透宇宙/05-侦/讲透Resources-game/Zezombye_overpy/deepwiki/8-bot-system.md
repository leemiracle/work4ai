<!-- source: DeepWiki mcp.deepwiki.com · repo Zezombye/overpy · page 8 Bot System · fetched 2026-11-16 -->

# Bot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/bots/example_gamemode.opy](modules/bots/example_gamemode.opy)
- [modules/bots/pathfinding/compressedPathmaps/lijiang_garden.opy](modules/bots/pathfinding/compressedPathmaps/lijiang_garden.opy)
- [modules/bots/pathfinding/compressedPathmaps/necropolis_no_spawns.opy](modules/bots/pathfinding/compressedPathmaps/necropolis_no_spawns.opy)
- [modules/bots/pathfinding/compressedPathmaps/nepal_shrine.opy](modules/bots/pathfinding/compressedPathmaps/nepal_shrine.opy)
- [modules/bots/pathfinding/generateCompressedPathmap.html](modules/bots/pathfinding/generateCompressedPathmap.html)
- [modules/bots/pathfinding/pathmap_generator.opy](modules/bots/pathfinding/pathmap_generator.opy)
- [modules/bots/pathfinding/pathmaps/lijiang_garden.opy](modules/bots/pathfinding/pathmaps/lijiang_garden.opy)
- [modules/bots/pathfinding/pathmaps/necropolis_no_spawns.opy](modules/bots/pathfinding/pathmaps/necropolis_no_spawns.opy)
- [modules/bots/pathfinding/pathmaps/nepal_shrine.opy](modules/bots/pathfinding/pathmaps/nepal_shrine.opy)

</details>



The Bot System is a component of OverPy that enables developers to create AI-controlled bots in Overwatch custom game modes. It provides pathfinding capabilities and a basic state machine for bot behavior, allowing bots to navigate maps intelligently and interact with players. This system is designed to be easily integrated into custom game modes and can be adapted for various bot types and behaviors.

For information about custom game settings, see [Custom Game Settings](#10.2).

## System Overview

The Bot System consists of two main components:

1. **Pathfinding System**: A node-based navigation system that allows bots to find paths through the map.
2. **Bot AI**: A state machine that controls bot behavior based on predefined conditions.

```mermaid
flowchart TD
    subgraph "Bot System"
        Pathmaps["Pathmap Data"] --> PathfindingEngine["Pathfinding Engine"]
        PathfindingEngine --> BotStateMachine["Bot State Machine"]
        BotStateMachine --> BotBehavior["Bot Behaviors"]
    end
    
    subgraph "Tools"
        PathmapGenerator["Pathmap Generator\nFNTOS"] --> RawPathmap["Raw Pathmap Data"]
        RawPathmap --> CompressedPathmap["Compressed Pathmap\nGenerator"]
        CompressedPathmap --> Pathmaps
    end
    
    subgraph "Game Integration"
        BotBehavior --> Walking["Walking Logic"]
        BotBehavior --> Fighting["Fighting Logic"]
        BotBehavior --> IdlingLogic["Idling Logic"]
        Walking --> TargetSelection["Target Node Selection"]
        Walking --> MovementExecution["Movement Execution"]
        Fighting --> AbilityUsage["Ability Usage"]
        Fighting --> CombatMovement["Combat Movement"]
    end
```

Sources: [modules/bots/example_gamemode.opy:58-71](), [modules/bots/example_gamemode.opy:72-75]()

## Bot State Machine

The Bot AI is built on a simple state machine with three primary states that control bot behavior. Each state has specific rules for transitioning to other states and defines how the bot should behave.

```mermaid
stateDiagram-v2
    [*] --> IDLING
    
    IDLING --> WALKING: "Enemy found"
    WALKING --> FIGHTING: "Enemy in range\n(≤7m, <1.2m vertical, LoS)"
    FIGHTING --> IDLING: "Enemy dies"
    FIGHTING --> WALKING: "Enemy out of range\nfor 5 seconds"
    WALKING --> IDLING: "Enemy dies"
    
    state IDLING {
        [*] --> StopMovement
        StopMovement --> FindEnemy
        FindEnemy --> [*]
    }
    
    state WALKING {
        [*] --> SelectTargetNode
        SelectTargetNode --> MoveTowardNode
        MoveTowardNode --> CheckReachedNode
        CheckReachedNode --> SelectNextNode: "Node reached"
        SelectNextNode --> MoveTowardNode
        CheckReachedNode --> [*]: "Enemy in range"
    }
    
    state FIGHTING {
        [*] --> MoveTowardEnemy
        MoveTowardEnemy --> UseAbilities
        UseAbilities --> CheckEnemyInRange
        CheckEnemyInRange --> [*]: "Enemy out of range"
        CheckEnemyInRange --> MoveTowardEnemy
    }
```

The state machine implementation in the example gamemode defines:

- **IDLING state**: The bot has no enemy to target or is dead and is not doing anything.
- **WALKING state**: The bot has found a suitable enemy and will walk towards them, following the node graph. The bot constantly faces the targeted player and will use abilities if in line of sight.
- **FIGHTING state**: Entered when the bot is within 7 meters, less than 1.2 meters vertical difference, and has line of sight to the player. In this state, the bot moves directly toward the player without pathfinding and attacks with its primary weapon.

Sources: [modules/bots/example_gamemode.opy:58-71](), [modules/bots/example_gamemode.opy:72-75](), [modules/bots/example_gamemode.opy:208-307]()

## Pathfinding System

The pathfinding system uses a node graph to navigate bots through the map. Each node represents a navigable position, and connections between nodes represent paths a bot can follow.

```mermaid
flowchart TD
    subgraph "Pathfinding Components"
        NodePositions["nodePositions\n(Array of positions)"]
        NodeGraph["uncompressedData\n(Node connection graph)"]
        CurrentNode["targetNode\n(Current target node)"]
        DestinationNode["destNode\n(Ultimate destination)"]
    end
    
    subgraph "Pathfinding Process"
        FindClosestNode["Find closest visible node\nto bot"]
        FindClosestNode --> CurrentNode
        FindTargetNode["Find closest node to\ntarget player with LoS"]
        FindTargetNode --> DestinationNode
        CurrentNode --> MoveToCurrent["Move toward current node"]
        MoveToCurrent --> NodeReached{"Node reached?"}
        NodeReached -- "Yes" --> LookupNextNode["Look up next node\nin path using\nuncompressedData"]
        NodeReached -- "No" --> MoveToCurrent
        LookupNextNode --> UpdateCurrentNode["Update targetNode"]
        UpdateCurrentNode --> MoveToCurrent
    end
    
    subgraph "Data Flow"
        CompressedData["compressedData\n(Compressed pathmap)"]
        CompressedData --> Decompress["Decompress on game start"]
        Decompress --> NodeGraph
    end
    
    NodeGraph --> LookupNextNode
```

The pathfinding system works as follows:

1. When a bot targets an enemy, it finds the closest node to itself that is visible and accessible
2. It also finds the closest node to the target player that has line of sight
3. The bot moves toward its current target node
4. When a node is reached, the next node in the path to the destination is determined using the uncompressed pathmap data
5. This process continues until the bot reaches a node close enough to directly engage the enemy

Sources: [modules/bots/example_gamemode.opy:254-266](), [modules/bots/example_gamemode.opy:336-356](), [modules/bots/example_gamemode.opy:151-186]()

## Pathmap Generation and Compression

Creating pathmaps for maps is a two-step process:

1. **Generating the raw pathmap** using the pathmap_generator tool
2. **Compressing the pathmap** using the generateCompressedPathmap tool

```mermaid
flowchart LR
    subgraph "Pathmap Generation Process"
        direction LR
        Start["Start pathmap_generator\nin game (FNTOS)"] --> PlaceNodes["Place nodes in map"]
        PlaceNodes --> GenerateConnections["Generate connections\nbetween nodes"]
        GenerateConnections --> TestConnections["Test connections\nwith dummy bot"]
        TestConnections --> ExportWorkshop["Export as\nWorkshop actions"]
        ExportWorkshop --> ImportToCompressor["Import to\ncompressed pathmap\ngenerator"]
        ImportToCompressor --> GeneratePathData["Generate optimal\npaths between all nodes"]
        GeneratePathData --> CompressData["Compress data with\nrun-length encoding"]
        CompressData --> ExportData["Export as OverPy code\nor game mode"]
    end
```

### Pathmap Generator (FNTOS)

The pathmap generator is an in-game tool that allows you to:

1. Place nodes throughout a map
2. Generate connections between nearby nodes
3. Test these connections using a dummy bot to ensure they are navigable
4. Export the resulting node graph as Workshop actions

Key features:
- Nodes are placed where the player is standing
- Connections are tested for accessibility using a Reinhardt bot
- The tool visualizes nodes and their connections to help with debugging

Sources: [modules/bots/pathfinding/pathmap_generator.opy:3-7](), [modules/bots/pathfinding/pathmap_generator.opy:96-102](), [modules/bots/pathfinding/pathmap_generator.opy:256-326]()

### Compressed Pathmap Generator

The compressed pathmap generator is a web-based tool that:

1. Takes the Workshop actions from the pathmap generator as input
2. Generates the optimal path from each node to every other node
3. Compresses this data using run-length encoding
4. Outputs compressed data that can be included in a game mode

The compression significantly reduces the size of the pathmap data, making it more efficient to include in game modes.

Sources: [modules/bots/pathfinding/generateCompressedPathmap.html:185-329](), [modules/bots/example_gamemode.opy:151-186]()

## Pathmap Data Structure

The pathfinding system relies on three key data structures:

```mermaid
classDiagram
    class NodePositions {
        Array~Vector3~
        Stores 3D positions of all nodes
    }
    
    class CompressedData {
        Array~String~
        Run-length encoded path data
    }
    
    class UncompressedData {
        Array~Array~Int~~
        For each node, stores next node in path to each destination
    }
    
    class Alphabet {
        String
        Character set used for encoding
    }
    
    CompressedData --> UncompressedData: Decompressed on game start
    Alphabet --> CompressedData: Used for encoding/decoding
    NodePositions --> UncompressedData: References positions by index
```

The system uses:

1. **nodePositions**: An array of 3D vectors representing node positions in the map
2. **compressedData**: Compressed representation of the path data
3. **uncompressedData**: A 2D array where `uncompressedData[currentNode][destinationNode]` gives the next node in the optimal path

When a game starts:
1. The compressed data is decompressed into the uncompressedData structure
2. Bots use this data to find paths between nodes
3. When a bot reaches a node, it looks up the next node to move to based on its destination

Sources: [modules/bots/example_gamemode.opy:79-84](), [modules/bots/example_gamemode.opy:151-186](), [modules/bots/example_gamemode.opy:336-356]()

## Bot Behaviors

The example gamemode implements a Reinhardt bot with the following behaviors:

### Walking Behavior

When in the WALKING state, the bot:
- Finds the nearest node to itself that is in line of sight
- Moves toward that node
- When it reaches a node, it looks up the next node in the path to the destination
- Faces the targeted player at all times
- Uses Firestrike ability when the player is in line of sight
- Automatically jumps over obstacles and cliffs

Sources: [modules/bots/example_gamemode.opy:244-266](), [modules/bots/example_gamemode.opy:297-305](), [modules/bots/example_gamemode.opy:314-333]()

### Fighting Behavior

When in the FIGHTING state, the bot:
- Moves directly toward the targeted player
- Continuously attacks with its hammer (primary fire)
- Returns to WALKING state if the player moves out of range for 5 seconds

Sources: [modules/bots/example_gamemode.opy:268-295]()

### Idle Behavior

When in the IDLING state, the bot:
- Stops all movement and button presses
- Periodically searches for the closest enemy player
- Transitions to WALKING state when an enemy is found

Sources: [modules/bots/example_gamemode.opy:208-223](), [modules/bots/example_gamemode.opy:307-312]()

## Using Bots in Custom Gamemodes

To use the Bot System in your custom game mode:

1. **Include pathmap data** for the maps you want to support:
   ```
   #!include "pathfinding/compressedPathmaps/map_name.opy"
   ```

2. **Initialize the pathfinding system** by decompressing the pathmap data

3. **Create dummy bots** using the `createDummy()` function

4. **Implement bot behavior rules** using the state machine pattern

The example gamemode provides a complete implementation that can be used as a starting point.

Table of available pre-made pathmaps:

| Map | Compressed Pathmap File | Node Count |
|-----|-------------------------|------------|
| Ecopoint Antarctica | ecopoint_antarctica.opy | Varies |
| Necropolis | necropolis_no_spawns.opy | Varies |
| Lijiang Garden | lijiang_garden.opy | 128+ |
| Black Forest | black_forest.opy | Varies |
| Nepal Shrine | nepal_shrine.opy | 190+ |

Sources: [modules/bots/example_gamemode.opy:46-55](), [modules/bots/example_gamemode.opy:109-133](), [modules/bots/example_gamemode.opy:151-186](), [modules/bots/example_gamemode.opy:189-191]()

## System Limitations and Considerations

When using the Bot System, be aware of the following limitations:

1. **Performance impact**: The pathfinding system requires significant computational resources, especially with many bots. Consider reducing the node count for better performance.

2. **Map-specific pathmaps**: Each map requires its own pathmap. Currently, only a few maps have pre-made pathmaps.

3. **Vertical navigation**: The system has limitations with vertical navigation. Bots may struggle with complex vertical structures.

4. **Line of sight checks**: The system relies heavily on line of sight checks, which can be computationally expensive.

5. **State transitions**: The conditions for state transitions might need adjustment for different bot types and game modes.

Sources: [modules/bots/example_gamemode.opy:58-71](), [modules/bots/example_gamemode.opy:186](), [modules/bots/pathfinding/pathmap_generator.opy:41-42]()

## Creating Custom Pathmaps

If you need to create pathmaps for maps not included in the pre-made collection:

1. Use the pathmap generator tool (`FNTOS`) in-game
2. Place nodes strategically throughout the map:
   - Place nodes at key positions and junctions
   - Ensure nodes have clear lines of sight to connected nodes
   - Use more nodes in complex areas
3. Generate and test connections
4. Export as Workshop actions
5. Use the compressed pathmap generator tool to create the final pathmap
6. Include the compressed pathmap in your game mode

Sources: [modules/bots/pathfinding/pathmap_generator.opy:3-7](), [modules/bots/pathfinding/generateCompressedPathmap.html:332-333](), [modules/bots/pathfinding/generateCompressedPathmap.html:351-372]()

---

