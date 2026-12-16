<!-- source: DeepWiki mcp.deepwiki.com · repo Grasscutters/Grasscutter · page 7 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/generated/main/java/emu/grasscutter/net/proto/ForgeQueueDataOuterClass.java
- src/generated/main/java/emu/grasscutter/net/proto/FriendBriefOuterClass.java
- src/generated/main/java/emu/grasscutter/net/proto/GetScenePointRspOuterClass.java
- src/main/java/emu/grasscutter/GameConstants.java
- src/main/java/emu/grasscutter/command/commands/AccountCommand.java
- src/main/java/emu/grasscutter/command/commands/KickCommand.java
- src/main/java/emu/grasscutter/command/commands/KillAllCommand.java
- src/main/java/emu/grasscutter/config/ConfigContainer.java
- src/main/java/emu/grasscutter/config/Configuration.java
- src/main/java/emu/grasscutter/data/GameData.java
- src/main/java/emu/grasscutter/database/DatabaseHelper.java
- src/main/java/emu/grasscutter/database/DatabaseManager.java
- src/main/java/emu/grasscutter/game/Account.java
- src/main/java/emu/grasscutter/game/ability/AbilityManager.java
- src/main/java/emu/grasscutter/game/activity/ActivityManager.java
- src/main/java/emu/grasscutter/game/avatar/Avatar.java
- src/main/java/emu/grasscutter/game/entity/EntityAvatar.java
- src/main/java/emu/grasscutter/game/entity/EntityGadget.java
- src/main/java/emu/grasscutter/game/entity/EntityMonster.java
- src/main/java/emu/grasscutter/game/entity/GameEntity.java
- src/main/java/emu/grasscutter/game/friends/FriendsList.java
- src/main/java/emu/grasscutter/game/friends/Friendship.java
- src/main/java/emu/grasscutter/game/friends/PlayerProfile.java
- src/main/java/emu/grasscutter/game/gacha/GachaBanner.java
- src/main/java/emu/grasscutter/game/gacha/GachaSystem.java
- src/main/java/emu/grasscutter/game/inventory/Inventory.java
- src/main/java/emu/grasscutter/game/player/Player.java
- src/main/java/emu/grasscutter/game/player/TeamManager.java
- src/main/java/emu/grasscutter/game/quest/GameMainQuest.java
- src/main/java/emu/grasscutter/game/quest/GameQuest.java
- src/main/java/emu/grasscutter/game/quest/QuestManager.java
- src/main/java/emu/grasscutter/game/quest/conditions/ConditionItemGivingFinished.java
- src/main/java/emu/grasscutter/game/quest/content/ContentFinishItemGiving.java
- src/main/java/emu/grasscutter/game/world/Scene.java
- src/main/java/emu/grasscutter/scripts/SceneScriptManager.java
- src/main/java/emu/grasscutter/scripts/ScriptLib.java
- src/main/java/emu/grasscutter/server/event/player/PlayerSwitchAvatarEvent.java
- src/main/java/emu/grasscutter/server/event/player/PlayerWishEvent.java
- src/main/java/emu/grasscutter/server/game/GameServer.java
- src/main/java/emu/grasscutter/server/http/dispatch/RegionHandler.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerClientScriptEventNotify.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerGetPlayerAskFriendListReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerItemGivingReq.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerSetPlayerBornDataReq.java
- src/main/java/emu/grasscutter/server/packet/send/PacketGetPlayerFriendListRsp.java
- src/main/java/emu/grasscutter/server/packet/send/PacketSetPlayerHeadImageRsp.java
- src/main/java/emu/grasscutter/utils/TsvUtils.java
- src/main/resources/defaults/data/Banners.tsj
- src/main/resources/languages/en-US.json
- src/main/resources/languages/es-ES.json
- src/main/resources/languages/fr-FR.json
- src/main/resources/languages/it-IT.json
- src/main/resources/languages/ja-JP.json
- src/main/resources/languages/ko-KR.json
- src/main/resources/languages/pl-PL.json
- src/main/resources/languages/ro-RO.json
- src/main/resources/languages/ru-RU.json
- src/main/resources/languages/zh-CN.json
- src/main/resources/languages/zh-TW.json

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Grasscutter project. It serves as a reference for onboarding engineers to understand how game mechanics map to specific Java classes and data structures.

## Core Server Concepts

| Term | Definition | Key Code Entities |
| :--- | :--- | :--- |
| **Dispatch** | The HTTP server responsible for account authentication, region list distribution, and directing clients to a Game Server. | `emu.grasscutter.server.dispatch.DispatchServer` |
| **GameServer** | The KCP-based server that handles real-time game logic, world simulation, and player interaction. | [src/main/java/emu/grasscutter/server/game/GameServer.java:55-82]() |
| **Session** | An active network connection between a client and the Game Server, managing packet encryption and state. | `emu.grasscutter.server.game.GameSession` |
| **Packet** | The unit of communication between client and server, typically wrapping a Protobuf message. | [src/main/java/emu/grasscutter/net/packet/BasePacket.java:1-20]() |
| **ExcelData** | Static game data parsed from JSON files (originally converted from game Excel binaries). | [src/main/java/emu/grasscutter/data/GameData.java:83-163]() |
| **BinOutput** | Configuration data for complex systems like abilities, gadgets, and world levels. | [src/main/java/emu/grasscutter/data/GameData.java:64-81]() |

**Sources:** [src/main/java/emu/grasscutter/server/game/GameServer.java:55-131](), [src/main/java/emu/grasscutter/data/GameData.java:1-163]()

---

## World & Entity System

The world is a hierarchical structure managing spatial simulation and game objects.

### Hierarchy Definitions
*   **World**: A container for a group of players in a session (Host + Guests). It manages the "Level Entity" and overall time. [src/main/java/emu/grasscutter/game/world/World.java:1-50]()
*   **Scene**: A specific map instance (e.g., Teyvat, a Domain, or the Serenitea Pot). [src/main/java/emu/grasscutter/game/world/Scene.java:51-84]()
*   **Block**: A large spatial partition within a scene containing multiple Groups. [src/main/java/emu/grasscutter/scripts/data/SceneBlock.java:1-20]()
*   **Group**: The primary unit of script execution. Contains suites of monsters, gadgets, and triggers. [src/main/java/emu/grasscutter/scripts/data/SceneGroup.java:1-30]()
*   **Suite**: A sub-set of entities within a Group that can be loaded or unloaded together via Lua. [src/main/java/emu/grasscutter/game/quest/QuestGroupSuite.java:1-15]()

### Entity Mapping
Entities are objects with a position and ID in a Scene.

| Code Entity | Game Concept | Implementation |
| :--- | :--- | :--- |
| `EntityAvatar` | A player-controlled character. | [src/main/java/emu/grasscutter/game/entity/EntityAvatar.java:1-25]() |
| `EntityMonster` | An NPC enemy. | [src/main/java/emu/grasscutter/game/entity/EntityMonster.java:1-25]() |
| `EntityGadget` | Interactive objects (chests, switches, resource nodes). | [src/main/java/emu/grasscutter/game/entity/EntityGadget.java:1-30]() |
| `EntityNPC` | Non-combat characters. | `emu.grasscutter.game.entity.EntityNPC` |

### Code Entity Space: World Hierarchy
This diagram maps the natural language concept of "The Map" to the specific classes managing it.

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["The World"]
    B["Map Instance"]
    C["Map Region"]
    D["Interactive Object"]
    end

    subgraph "Code Entity Space"
    World["World Class"]
    Scene["Scene Class"]
    Block["SceneBlock (Data)"]
    Group["SceneGroup (Data)"]
    Entity["GameEntity (Base)"]
    
    World -->|"manages"| Scene
    Scene -->|"loads"| Block
    Block -->|"contains"| Group
    Group -->|"spawns"| Entity
    end

    A -.-> World
    B -.-> Scene
    C -.-> Block
    D -.-> Entity
```

**Sources:** [src/main/java/emu/grasscutter/game/world/Scene.java:51-108](), [src/main/java/emu/grasscutter/game/world/World.java:1-30](), [src/main/java/emu/grasscutter/scripts/SceneScriptManager.java:37-60]()

---

## Player Systems

### Player
The central object representing an online user. It acts as a facade for various "Managers" that handle specific logic.
[src/main/java/emu/grasscutter/game/player/Player.java:69-150]()

### Avatar vs. Character
*   **Avatar**: The data representation of a character owned by a player (levels, talents, equipment). [src/main/java/emu/grasscutter/game/avatar/Avatar.java:1-30]()
*   **EntityAvatar**: The physical manifestation of an Avatar in a `Scene`. [src/main/java/emu/grasscutter/game/entity/EntityAvatar.java:1-25]()

### Inventory & Items
*   **Inventory**: Manages all items (materials, weapons, relics). Uses `InventoryTab` to categorize storage. [src/main/java/emu/grasscutter/game/inventory/Inventory.java:25-42]()
*   **GameItem**: An instance of an item in the inventory, linking to `ItemData`. [src/main/java/emu/grasscutter/game/inventory/GameItem.java:1-20]()
*   **ActionReason**: An enum identifying why an item was added or removed (e.g., Gacha, Quest, Shop). [src/main/java/emu/grasscutter/game/props/ActionReason.java:1-10]()

### Team Management
*   **TeamManager**: Handles team compositions, character switching, and "Team Resonances". [src/main/java/emu/grasscutter/game/player/TeamManager.java:31-63]()
*   **EntityTeam**: A virtual entity that exists in the scene to represent the player's active party for ability synchronization. [src/main/java/emu/grasscutter/game/entity/EntityTeam.java:1-15]()

### Code Entity Space: Player Data Flow
Mapping player actions to the manager classes responsible for them.

```mermaid
graph LR
    subgraph "Action Space"
    Action1["Login / Auth"]
    Action2["Switch Character"]
    Action3["Pick up Item"]
    Action4["Cast Skill"]
    end

    subgraph "Code Entity Space"
    Account["Account Class"]
    TeamMgr["TeamManager"]
    Inv["Inventory"]
    AbilMgr["AbilityManager"]
    Player["Player Class"]

    Player --> TeamMgr
    Player --> Inv
    Player --> AbilMgr
    Account -->|"links to"| Player
    end

    Action1 -.-> Account
    Action2 -.-> TeamMgr
    Action3 -.-> Inv
    Action4 -.-> AbilMgr
```

**Sources:** [src/main/java/emu/grasscutter/game/player/Player.java:136-150](), [src/main/java/emu/grasscutter/game/player/TeamManager.java:143-163](), [src/main/java/emu/grasscutter/game/inventory/Inventory.java:134-153]()

---

## Scripting & Automation

### Lua Integration
Grasscutter uses `LuaJ` to execute original game scripts.
*   **SceneScriptManager**: Manages the Lua state for a specific scene, handling triggers and variables. [src/main/java/emu/grasscutter/scripts/SceneScriptManager.java:37-75]()
*   **ScriptLib**: The "Bridge" class. It contains the Java implementations of functions called from Lua (e.g., `ScriptLib.spawnMonster`). [src/main/java/emu/grasscutter/scripts/ScriptLib.java:33-110]()
*   **Trigger**: A script-defined condition (e.g., `EVENT_ENTER_REGION`) that executes a Lua callback. [src/main/java/emu/grasscutter/scripts/data/SceneTrigger.java:1-20]()

### Quest System
*   **MainQuest**: The top-level quest container (e.g., Archon Quest Chapter 1). [src/main/java/emu/grasscutter/game/quest/GameMainQuest.java:1-30]()
*   **GameQuest**: An individual sub-quest step with specific finish conditions. [src/main/java/emu/grasscutter/game/quest/GameQuest.java:1-30]()
*   **QuestCond**: Conditions required to accept or progress a quest. [src/main/java/emu/grasscutter/game/quest/enums/QuestCond.java:1-15]()
*   **QuestContent**: The actual task to perform (e.g., kill X monsters, talk to NPC). [src/main/java/emu/grasscutter/game/quest/enums/QuestContent.java:1-15]()

**Sources:** [src/main/java/emu/grasscutter/scripts/SceneScriptManager.java:134-157](), [src/main/java/emu/grasscutter/scripts/ScriptLib.java:193-200](), [src/main/java/emu/grasscutter/game/player/Player.java:141-142]()

---

## Technical Jargon & Abbreviations

| Abbreviation | Meaning | Context |
| :--- | :--- | :--- |
| **UID** | User ID | The unique integer identifying a player in the database and game. |
| **GUID** | Global Unique ID | A unique `long` used to identify a specific instance of an item or entity. |
| **ConfigID** | Configuration ID | The ID assigned to an entity in the Lua scripts/Excel data (not unique across the whole world). |
| **KCP** | KCP Protocol | The reliable UDP protocol used for game traffic. |
| **Proto / Protobuf** | Protocol Buffers | The serialization format used for network packets. |
| **Sots** | SotSManager | System of the Stars (often related to constellation or progression systems). [src/main/java/emu/grasscutter/game/player/Player.java:143]() |
| **Gacha / Wish** | GachaSystem | The "Wish" system for acquiring characters and weapons. [src/main/java/emu/grasscutter/game/gacha/GachaSystem.java:1-40]() |

**Sources:** [src/main/java/emu/grasscutter/game/player/Player.java:70-75](), [src/main/java/emu/grasscutter/server/game/GameServer.java:134-143](), [src/main/java/emu/grasscutter/game/inventory/Inventory.java:77-80]()