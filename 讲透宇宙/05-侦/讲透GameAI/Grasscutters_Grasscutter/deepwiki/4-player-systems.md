<!-- source: DeepWiki mcp.deepwiki.com · repo Grasscutters/Grasscutter · page 4 Player Systems · fetched 2026-11-12 -->

# Player Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/main/java/emu/grasscutter/data/GameData.java
- src/main/java/emu/grasscutter/game/player/Player.java
- src/main/java/emu/grasscutter/server/game/GameServer.java
- src/main/java/emu/grasscutter/server/packet/recv/HandlerSetPlayerBornDataReq.java

</details>



This page provides a comprehensive overview of the player-related systems in Grasscutter. It covers the core `Player` class, its associated manager systems, and how player data is structured and managed throughout the server.

## Overview

The player system is at the heart of Grasscutter, acting as the central component that connects all other gameplay systems. Each player instance represents a user in the game and maintains their state, inventory, avatars, quests, and other data.

```mermaid
classDiagram
    direction LR
    class Player {
        -int id
        -String accountId
        -Account account
        -GameSession session
        -String nickname
        -int headImage
        -int sceneId
        -int regionId
        -Position position
        -boolean inGodMode
        -boolean unlimitedStamina
        +getUid()
        +getWorld()
        +getScene()
        +save()
        +onLogin()
        +onLogout()
    }
    
    class BasePlayerManager {
        #Player player
        +Player getPlayer()
    }
    
    Player "1" --> "1" AvatarStorage
    Player "1" --> "1" Inventory
    Player "1" --> "1" TeamManager
    Player "1" --> "1" QuestManager
    Player "1" --> "1" MailHandler
    Player "1" --> "1" FriendsList
    Player "1" --> "many" OtherManagers
    
    BasePlayerManager <|-- AvatarStorage
    BasePlayerManager <|-- Inventory
    BasePlayerManager <|-- TeamManager
    BasePlayerManager <|-- QuestManager
    BasePlayerManager <|-- MailHandler
    BasePlayerManager <|-- FriendsList
    
    AvatarStorage "1" --> "*" Avatar
    Inventory "1" --> "*" GameItem
    TeamManager "1" --> "*" TeamInfo
    QuestManager "1" --> "*" GameMainQuest
    MailHandler "1" --> "*" Mail
    FriendsList "1" --> "*" Friendship
```

Sources: [src/main/java/emu/grasscutter/game/player/Player.java:68-109](), [src/main/java/emu/grasscutter/game/player/Player.java:136-159]()

## Player Data Structure

The `Player` class is the central data structure that represents a player in the Grasscutter server. It is annotated with `@Entity(value = "players")` for persistence via Morphia.

### Core Properties

The `Player` class maintains several key properties:

| Property | Type | Description |
|----------|------|-------------|
| `id` | `int` | The player's unique identifier (UID) |
| `accountId` | `String` | The ID of the account this player belongs to |
| `account` | `Account` | Reference to the account object |
| `session` | `GameSession` | The active game session for the player |
| `nickname` | `String` | The player's display name |
| `signature` | `String` | The player's profile signature |
| `headImage` | `int` | Profile picture ID |
| `nameCardId` | `int` | Currently selected namecard |
| `position` | `Position` | Current player position in world |
| `rotation` | `Position` | Current player rotation |
| `sceneId` | `int` | ID of the current scene |
| `regionId` | `int` | ID of the current region |
| `properties` | `Map<Integer, Integer>` | Various player numeric properties (Level, Exp, etc.) |
| `mainCharacterId` | `int` | ID of the main character (Traveler) |

Sources: [src/main/java/emu/grasscutter/game/player/Player.java:68-120]()

### Player Collections

The `Player` class also maintains several collections of data:

| Collection | Type | Description |
|------------|------|-------------|
| `nameCardList` | `Set<Integer>` | Unlocked namecards |
| `flyCloakList` | `Set<Integer>` | Unlocked gliders |
| `costumeList` | `Set<Integer>` | Unlocked costumes |
| `unlockedRecipies` | `Map<Integer, Integer>` | Unlocked cooking recipes |
| `unlockedForgingBlueprints` | `Set<Integer>` | Unlocked forging blueprints |
| `questGlobalVariables` | `Map<Integer, Integer>` | Quest global variables |
| `openStates` | `Map<Integer, Integer>` | Unlocked open states |
| `sceneTags` | `Map<Integer, Set<Integer>>` | Scene tags for each scene |
| `unlockedSceneAreas` | `Map<Integer, Set<Integer>>` | Unlocked areas in each scene |
| `unlockedScenePoints` | `Map<Integer, Set<Integer>>` | Unlocked teleport points in each scene |

Sources: [src/main/java/emu/grasscutter/game/player/Player.java:101-122]()

## Player Management

### Player Registration and Retrieval

Players are managed by the `GameServer` class, which maintains a `Map<Integer, Player> players` of active sessions.

```mermaid
flowchart TB
    subgraph "GameServer [GameServer.java]"
        players["players: Map<Integer, Player>"]
        getOnlinePlayer["getPlayerByUid(int)"]
    end

    subgraph "Database [DatabaseHelper.java]"
        db["MongoDB"]
        loadPlayer["getPlayerByUid(int)"]
    end

    Client --"Login"--> players
    getOnlinePlayer --"Check Map"--> players
    getOnlinePlayer --"If not online"--> loadPlayer
```

Sources: [src/main/java/emu/grasscutter/server/game/GameServer.java:59-62](), [src/main/java/emu/grasscutter/server/game/GameServer.java:213-286]()

### Player Lifecycle

When a player first joins, they must provide "born data" (nickname and choice of twin). This is handled by `HandlerSetPlayerBornDataReq`, which initializes the main character and sends a welcome mail.

```mermaid
sequenceDiagram
    participant Client
    participant Handler [HandlerSetPlayerBornDataReq]
    participant Player
    participant Mail [MailBuilder]
    
    Client->>Handler: SetPlayerBornDataReq (Nickname, AvatarId)
    Handler->>Player: setNickname()
    Handler->>Player: addAvatar (Main Character)
    Handler->>Player: onLogin()
    Handler->>Mail: Construct Welcome Mail
    Mail->>Player: sendMail()
    Handler->>Client: SetPlayerBornDataRsp
```

Sources: [src/main/java/emu/grasscutter/server/packet/recv/HandlerSetPlayerBornDataReq.java:20-89]()

## Player Managers

The `Player` class contains numerous manager instances that handle specific gameplay systems. These managers are initialized when the player is created.

| Manager | Description | Details Link |
|---------|-------------|--------------|
| `AvatarStorage` | Manages the player's avatar collection | [Team Management](#4.1) |
| `Inventory` | Handles items, equipment, and virtual currencies | [Inventory System](#4.2) |
| `TeamManager` | Manages avatar teams and party setup | [Team Management](#4.1) |
| `QuestManager` | Tracks and updates quest progress | [Quest System](#4.3) |
| `MailHandler` | Manages the player's mailbox and attachments | [Mail System](#4.4) |
| `AbilityManager` | Manages character abilities and combat state | [Ability System](#5.1) |
| `StaminaManager` | Handles stamina consumption and recovery | N/A |
| `EnergyManager` | Manages elemental energy for character bursts | N/A |
| `ResinManager` | Handles original resin refresh and usage | N/A |

Sources: [src/main/java/emu/grasscutter/game/player/Player.java:136-159]()

## Experience and Level System

The player level system manages progression through experience points. `GameData` provides the thresholds for each level.

```mermaid
flowchart TB
    earnExp["Player.earnExp(int)"] --"Add"--> totalExp["PlayerProperty.PROP_PLAYER_EXP"]
    totalExp --> checkLevel{"Exp >= Required?"}
    checkLevel --"Yes"--> levelUp["level++"]
    levelUp --> updateWorld["updateWorldLevel()"]
    
    subgraph "GameData [GameData.java]"
        playerLevelDataMap["playerLevelDataMap"]
    end
    
    checkLevel --"Lookup"--> playerLevelDataMap
```

Sources: [src/main/java/emu/grasscutter/game/player/Player.java:653-710](), [src/main/java/emu/grasscutter/data/GameData.java:149-150]()

## Child Pages

For detailed technical documentation on each subsystem, please see:

- **[Team Management](#4.1)**: Explain how player teams, characters (Avatars), and abilities are managed.
- **[Inventory System](#4.2)**: Detail the inventory system, item management, and virtual items.
- **[Quest System](#4.3)**: Explain how quests are structured and managed.
- **[Mail System](#4.4)**: Detail the mail system implementation and packet flow.
- **[Gacha System](#4.5)**: Explain the gacha (wish) system and pity tracking.

---

