<!-- source: DeepWiki mcp.deepwiki.com · repo Grasscutters/Grasscutter · page 3 World System · fetched 2026-11-12 -->

# World System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/main/java/emu/grasscutter/data/excels/HomeWorldModuleData.java
- src/main/java/emu/grasscutter/game/entity/EntityGadget.java
- src/main/java/emu/grasscutter/game/entity/EntityMonster.java
- src/main/java/emu/grasscutter/game/home/GameHome.java
- src/main/java/emu/grasscutter/game/home/HomeFurnitureItem.java
- src/main/java/emu/grasscutter/game/home/HomeModuleManager.java
- src/main/java/emu/grasscutter/game/home/HomeSceneItem.java
- src/main/java/emu/grasscutter/game/home/HomeWorld.java
- src/main/java/emu/grasscutter/game/home/HomeWorldMPSystem.java
- src/main/java/emu/grasscutter/game/world/Scene.java
- src/main/java/emu/grasscutter/game/world/World.java
- src/main/java/emu/grasscutter/scripts/SceneScriptManager.java
- src/main/java/emu/grasscutter/scripts/ScriptLib.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerClientScriptEventNotify.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerHomeChangeModuleReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerHomeSceneJumpReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerHomeUpdateArrangementInfoReq.java
- src/main/java/emu/grasscutter/server/packet/send/PacketHomeChangeModuleRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketHomeComfortInfoNotify.java
- src/main/java/emu/grasscutter/server/packet/send/PacketHomeMarkPointNotify.java

</details>



The World System in Grasscutter serves as the foundation for managing game worlds, scenes, and entities. It handles player presence, scene loading, entity spawning, world time, and integration with other systems like dungeons and player housing. This page provides a high-level overview of the world architecture.

## Core Architecture

The World System is structured hierarchically with `World` objects containing multiple `Scene` instances, which in turn contain entities and spatial management structures.

```mermaid
classDiagram
    direction TB
    class World["World"] {
        -GameServer server
        -Player host
        -List~Player~ players
        -Int2ObjectMap~Scene~ scenes
        -EntityWorld entity
        +getSceneById(sceneId)
        +addPlayer(player)
        +removePlayer(player)
    }
    
    class Scene["Scene"] {
        -World world
        -SceneData sceneData
        -Map~Integer, GameEntity~ entities
        -Set~SceneBlock~ loadedBlocks
        -Set~SceneGroup~ loadedGroups
        -SceneScriptManager scriptManager
        +addEntity(entity)
        +removeEntity(entity)
    }
    
    class SceneScriptManager["SceneScriptManager"] {
        -Scene scene
        -Map~Integer, SceneGroup~ sceneGroups
        -Map~Integer, SceneGroupInstance~ sceneGroupsInstances
        +registerTrigger(trigger)
        +init()
    }
    
    class GameEntity["GameEntity"] {
        -Scene scene
        -Position position
        -int id
        -int groupId
        -int configId
        +onTick(sceneTime)
    }
    
    World "1" --> "*" Scene : contains
    Scene "1" --> "1" SceneScriptManager : has
    Scene "1" --> "*" GameEntity : contains
    
    class HomeWorld["HomeWorld"] {
        -GameHome home
        -HomeModuleManager moduleManager
        +getActiveOutdoorSceneId()
    }
    
    HomeWorld --|> World : extends
```

Sources: [src/main/java/emu/grasscutter/game/world/World.java:45-51](), [src/main/java/emu/grasscutter/game/world/Scene.java:51-82](), [src/main/java/emu/grasscutter/scripts/SceneScriptManager.java:37-55]()

## World Management

`World` is the top-level container for game environments. Each world has a host player and can contain multiple players in multiplayer mode. It manages the lifecycle of scenes and coordinates time synchronization.

### Player Management in Worlds
The `World` class controls player entry and exit, maintaining the list of active players and assigning peer IDs. When a player enters a world, they are registered and assigned to a specific `Scene`.

```mermaid
sequenceDiagram
    participant P as Player
    participant W as World
    participant S as Scene
    participant SM as SceneScriptManager
    
    P->>W: addPlayer(player)
    W->>P: setWorld(this)
    W->>W: getNextPeerId()
    W->>S: getSceneById(player.getSceneId())
    S->>SM: init()
    S->>P: addPlayer(player)
```

Sources: [src/main/java/emu/grasscutter/game/world/World.java:174-210](), [src/main/java/emu/grasscutter/game/world/Scene.java:125-159]()

## Scene Management

Scenes represent specific map areas (e.g., Teyvat, Dungeons). They manage the spatial partitioning of entities using Blocks and Groups and interface with the Lua scripting engine.

- **Spatial Partitioning**: Scenes are divided into `SceneBlock` and `SceneGroup` objects defined in game data. Entities like `EntityMonster` and `EntityGadget` are spawned based on the player's proximity to these groups.
- **Scripting**: Every scene has a `SceneScriptManager` that handles triggers and events via the `ScriptLib` API.

For detailed information on spatial partitioning, entity lifecycles, and Lua scripting, see [Scene Management](#3.1).

Sources: [src/main/java/emu/grasscutter/game/world/Scene.java:59-60](), [src/main/java/emu/grasscutter/scripts/SceneScriptManager.java:103-144](), [src/main/java/emu/grasscutter/game/entity/EntityMonster.java:62-106]()

## Housing System (Serenitea Pot)

The housing system uses a specialized `HomeWorld` which extends the standard `World` class. It manages the `GameHome` data, which persists player arrangements of furniture and NPCs.

- **Hierarchy**: A `HomeWorld` contains `HomeScene` instances (Indoor/Outdoor).
- **Management**: The `HomeModuleManager` handles home-specific logic like furniture comfort calculations and avatar reward events.

For details on realm management, furniture arrangement, and the Serenitea Pot mechanics, see [Housing System](#3.2).

Sources: [src/main/java/emu/grasscutter/game/home/HomeWorld.java:19-28](), [src/main/java/emu/grasscutter/game/home/GameHome.java:31-64](), [src/main/java/emu/grasscutter/game/home/HomeModuleManager.java:24-43]()

## Entity Management

Entities are the interactive objects within a scene. The system uses `GameEntity` as a base class for all world objects.

| Entity Class | Purpose |
| :--- | :--- |
| `EntityAvatar` | Represents a player's character in the world. |
| `EntityMonster` | Represents combatants spawned from scripts or world data. |
| `EntityGadget` | Represents interactive objects (chests, switches, gatherables). |
| `EntityNPC` | Represents non-player characters for quests and world flavor. |

Sources: [src/main/java/emu/grasscutter/game/world/Scene.java:129-158](), [src/main/java/emu/grasscutter/game/entity/EntityMonster.java:38-49](), [src/main/java/emu/grasscutter/game/entity/EntityGadget.java:39-59]()

## World Time and Ticking

The `World` maintains a `currentWorldTime` and propagates ticks to all active scenes. 

- **Ticking**: `World.onTick()` is called by the `GameServer`. It iterates through all `Scene` objects to process entity logic, AI, and script timers.
- **Synchronization**: Time updates are synchronized to clients via `PacketPlayerGameTimeNotify`.

Sources: [src/main/java/emu/grasscutter/game/world/World.java:569-591](), [src/main/java/emu/grasscutter/game/home/HomeWorld.java:31-47]()

---

