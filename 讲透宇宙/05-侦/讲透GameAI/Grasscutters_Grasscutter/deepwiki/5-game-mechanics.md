<!-- source: DeepWiki mcp.deepwiki.com · repo Grasscutters/Grasscutter · page 5 Game Mechanics · fetched 2026-11-12 -->

# Game Mechanics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/main/java/emu/grasscutter/data/excels/tower/TowerLevelData.java
- src/main/java/emu/grasscutter/game/ability/AbilityManager.java
- src/main/java/emu/grasscutter/game/avatar/Avatar.java
- src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java
- src/main/java/emu/grasscutter/game/dungeons/TowerDungeonSettleListener.java
- src/main/java/emu/grasscutter/game/dungeons/challenge/WorldChallenge.java
- src/main/java/emu/grasscutter/game/dungeons/challenge/factory/KillAndGuardChallengeFactoryHandler.java
- src/main/java/emu/grasscutter/game/dungeons/challenge/trigger/GuardTrigger.java
- src/main/java/emu/grasscutter/game/dungeons/challenge/trigger/InTimeTrigger.java
- src/main/java/emu/grasscutter/game/dungeons/dungeon_results/TowerResult.java
- src/main/java/emu/grasscutter/game/entity/EntityAvatar.java
- src/main/java/emu/grasscutter/game/entity/GameEntity.java
- src/main/java/emu/grasscutter/game/player/TeamManager.java
- src/main/java/emu/grasscutter/game/tower/TowerLevelRecord.java
- src/main/java/emu/grasscutter/game/tower/TowerManager.java
- src/main/java/emu/grasscutter/server/packet/send/PacketTowerLevelStarCondNotify.java

</details>



This page provides an overview of the core gameplay mechanics implemented in Grasscutter. It explains the fundamental systems that drive the gameplay experience, including entity management, combat, team management, and specialized systems like dungeons and the Spiral Abyss.

For more detailed information about specific subsystems, see the following child pages:
- [Ability System](#5.1) — Detailed documentation on character skills, modifiers, and energy.
- [Dungeon and Challenge System](#5.2) — Overview of dungeon logic, world challenges, and the Spiral Abyss.
- [Common Commands](#5.3) — Administrative and gameplay commands for server management.

## Entity System

The entity system forms the foundation of all gameplay. Every object in the game world is represented as an entity inheriting from `GameEntity`.

### Entity Hierarchy

```mermaid
classDiagram
    class GameEntity["GameEntity (Base)"] {
        +int id
        +Scene scene
        +Position position
        +boolean isDead
        +damage(float amount)
        +heal(float amount)
    }
    class EntityAvatar["EntityAvatar (Player)"] {
        +Avatar avatar
        +addEnergy(float amount)
        +clearEnergy(ChangeEnergyReason)
    }
    class EntityMonster["EntityMonster (Enemy)"] {
        +MonsterData monsterData
    }
    class EntityGadget["EntityGadget (Object)"] {
        +int configId
    }

    GameEntity <|-- EntityAvatar
    GameEntity <|-- EntityMonster
    GameEntity <|-- EntityGadget
```

All entities maintain "Fight Properties" (e.g., HP, ATK, DEF) stored in a map. These properties are updated dynamically during combat and ability execution.

Sources: [src/main/java/emu/grasscutter/game/entity/GameEntity.java:22-58](), [src/main/java/emu/grasscutter/game/entity/EntityAvatar.java:36-54]()

## Team and Character Management

The `TeamManager` handles character rotation, team composition, and elemental resonances.

### Team Selection Logic
Players can maintain multiple teams. The server tracks the `currentTeamIndex` and `currentCharacterIndex` to manage which `EntityAvatar` is currently active in the `Scene`.

```mermaid
flowchart TD
    A["TeamManager.changeAvatar(guid)"] --> B{"Is already active?"}
    B -- No --> C["Find Avatar by GUID"]
    C --> D["Trigger PlayerSwitchAvatarEvent"]
    D --> E["Update currentCharacterIndex"]
    E --> F["Broadcast SceneTeamUpdateNotify"]
```

### Elemental Resonances
Resonances are calculated in `updateTeamResonances()` based on the elements of the characters in the active team. If a team has 4 different elements, it gains the "Protective Canopy" resonance; otherwise, it checks for pairs of the same element (e.g., Fervent Flames for 2 Pyro).

Sources: [src/main/java/emu/grasscutter/game/player/TeamManager.java:30-43](), [src/main/java/emu/grasscutter/game/player/TeamManager.java:312-347](), [src/main/java/emu/grasscutter/game/player/TeamManager.java:774-809]()

## Combat and Energy

Combat is processed via the `damage()` and `heal()` methods in `GameEntity`.

- **Damage**: Invokes an `EntityDamageEvent` which can be cancelled or modified by the [Ability System](#5.1).
- **Energy**: Managed within `EntityAvatar`. When a burst is cast, `clearEnergy()` is called. Energy is gained via particles or flat bonuses processed through `addEnergy()`.

Sources: [src/main/java/emu/grasscutter/game/entity/GameEntity.java:166-187](), [src/main/java/emu/grasscutter/game/entity/EntityAvatar.java:174-239]()

## Dungeon and Challenge Systems

Dungeons are managed by the `DungeonManager`, which tracks completion conditions and rewards.

### Dungeon Lifecycle
1. **Entry**: Handled by `DungeonSystem.handoffDungeon()`.
2. **Challenges**: Many dungeons use `WorldChallenge` to track objectives (e.g., kill X monsters in Y time).
3. **Settlement**: Triggered when `DungeonPassConditionType` is met. The `DungeonSettleListener` (like `TowerDungeonSettleListener`) determines the result and rewards.

### Spiral Abyss (Tower)
The `TowerManager` handles the specific logic for the Spiral Abyss, including floor/level tracking, star calculations, and temporary team selection for the Abyss.

```mermaid
sequenceDiagram
    participant P as Player
    participant TM as TowerManager
    participant DS as DungeonSystem
    participant WC as WorldChallenge

    P->>TM: teamSelect(floor, teams)
    TM->>P: setupTemporaryTeam()
    P->>TM: enterLevel(pointId)
    TM->>DS: handoffDungeon(dungeonId)
    DS->>WC: start()
    WC->>TM: onBegin()
    Note over WC,TM: Challenge Progressing...
    WC->>TM: done()
    TM->>TM: notifyCurLevelRecordChange()
```

Sources: [src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java:30-77](), [src/main/java/emu/grasscutter/game/tower/TowerManager.java:12-45](), [src/main/java/emu/grasscutter/game/dungeons/challenge/WorldChallenge.java:80-96](), [src/main/java/emu/grasscutter/game/dungeons/TowerDungeonSettleListener.java:8-48]()

## System Integration Map

The following diagram maps high-level gameplay concepts to their primary implementing classes in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Combat["Combat & Stats"]
        Skills["Skills & Bursts"]
        Teams["Party Management"]
        Abyss["Spiral Abyss"]
        Instances["Dungeons"]
    end

    subgraph "Code Entity Space"
        GE["GameEntity.java"]
        AM["AbilityManager.java"]
        TMan["TeamManager.java"]
        Tower["TowerManager.java"]
        DMan["DungeonManager.java"]
    end

    Combat --- GE
    Skills --- AM
    Teams --- TMan
    Abyss --- Tower
    Instances --- DMan
```

Sources: [src/main/java/emu/grasscutter/game/entity/GameEntity.java](), [src/main/java/emu/grasscutter/game/ability/AbilityManager.java](), [src/main/java/emu/grasscutter/game/player/TeamManager.java](), [src/main/java/emu/grasscutter/game/tower/TowerManager.java](), [src/main/java/emu/grasscutter/game/dungeons/DungeonManager.java]()

---

