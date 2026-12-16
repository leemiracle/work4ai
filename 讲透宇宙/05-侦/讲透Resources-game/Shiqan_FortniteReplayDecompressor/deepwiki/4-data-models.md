<!-- source: DeepWiki mcp.deepwiki.com · repo Shiqan/FortniteReplayDecompressor · page 4 Data Models · fetched 2026-11-16 -->

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/FortniteReplayReader/Models/Enums/PlayerTypes.cs](src/FortniteReplayReader/Models/Enums/PlayerTypes.cs)
- [src/FortniteReplayReader/Models/FortniteReplay.cs](src/FortniteReplayReader/Models/FortniteReplay.cs)
- [src/FortniteReplayReader/Models/GameData.cs](src/FortniteReplayReader/Models/GameData.cs)
- [src/FortniteReplayReader/Models/KillFeedEntry.cs](src/FortniteReplayReader/Models/KillFeedEntry.cs)
- [src/FortniteReplayReader/Models/MapData.cs](src/FortniteReplayReader/Models/MapData.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/FortTeamPrivateInfo.cs](src/FortniteReplayReader/Models/NetFieldExports/FortTeamPrivateInfo.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/GameState.cs](src/FortniteReplayReader/Models/NetFieldExports/GameState.cs)
- [src/FortniteReplayReader/Models/NetFieldExports/SafeZoneIndicator.cs](src/FortniteReplayReader/Models/NetFieldExports/SafeZoneIndicator.cs)
- [src/FortniteReplayReader/Models/PlayerData.cs](src/FortniteReplayReader/Models/PlayerData.cs)
- [src/FortniteReplayReader/Models/TeamData.cs](src/FortniteReplayReader/Models/TeamData.cs)

</details>



## Purpose and Scope

This page provides an overview of the data structures used to represent parsed Fortnite replay data. These models serve as the final output of the replay processing pipeline, containing structured information about matches, players, events, and map state.

For detailed information about how these models are populated during processing, see [FortniteReplayBuilder](#3.4). For information about network-level data structures and parsing, see [Network Field Parsing](#3.3).

## Data Model Hierarchy

The `FortniteReplayDecompressor` uses a hierarchical data model structure where `FortniteReplay` serves as the root container for all parsed replay information.

### Core Data Structure

```mermaid
classDiagram
    class FortniteReplay {
        +Eliminations: IList~PlayerElimination~
        +Stats: Stats
        +TeamStats: TeamStats
        +GameData: GameData
        +TeamData: IEnumerable~TeamData~
        +PlayerData: IEnumerable~PlayerData~
        +KillFeed: IList~KillFeedEntry~
        +MapData: MapData
    }
    
    class GameData {
        +GameSessionId: string
        +UtcTimeStartedMatch: DateTime?
        +CurrentPlaylist: string
        +WinningTeam: uint?
        +RecorderId: uint?
        +MaxPlayers: int?
        +ActiveGameplayModifiers: IList~string~
    }
    
    class MapData {
        +BattleBusFlightPaths: IEnumerable~BattleBus~
        +SafeZones: IList~SafeZone~
        +Llamas: IList~Llama~
        +SupplyDrops: IList~SupplyDrop~
        +RebootVans: IList~RebootVan~
        +WorldGridStart: FVector2D
        +GridCountX: int?
    }
    
    class KillFeedEntry {
        +PlayerId: int?
        +PlayerName: string?
        +FinisherOrDowner: int?
        +ReplicatedWorldTimeSeconds: float?
        +Distance: float?
        +DeathLocation: FVector
        +IsDowned: bool
    }
    
    FortniteReplay --> GameData
    FortniteReplay --> MapData
    FortniteReplay --> KillFeedEntry
```

**Sources:** [src/FortniteReplayReader/Models/FortniteReplay.cs:7-48](), [src/FortniteReplayReader/Models/GameData.cs:6-36](), [src/FortniteReplayReader/Models/MapData.cs:6-21](), [src/FortniteReplayReader/Models/KillFeedEntry.cs:6-26]()

## Detailed Data Categories

The data models are organized into several child pages based on their role in the replay ecosystem:

### [Game Data Models](#4.1)
Covers the top-level `FortniteReplay` container and the `GameData` model which stores match metadata like `GameSessionId`, `MatchEndTime`, and `ActiveGameplayModifiers`. It also details `MapData` which tracks the world grid and interactable actors like `Llama`, `SupplyDrop`, and `RebootVan`.
**Sources:** [src/FortniteReplayReader/Models/GameData.cs:6-36](), [src/FortniteReplayReader/Models/MapData.cs:6-21]()

### [Player and Team Data](#4.2)
Focuses on the `PlayerData` and `TeamData` structures. `PlayerData` aggregates information from `FortPlayerState` and `PlayerPawn`, including cosmetics, platform info, and a history of `PlayerMovement` snapshots. `TeamData` groups players by `TeamIndex` and tracks collective stats like `TeamKills` and `Placement`.
**Sources:** [src/FortniteReplayReader/Models/PlayerData.cs:7-134](), [src/FortniteReplayReader/Models/TeamData.cs:5-13]()

### [Event Models](#4.3)
Describes data structures derived from replay "events" (binary chunks outside the network stream). This includes `PlayerElimination` (versioned binary parsing), `Stats`, `TeamStats`, and the `KillFeedEntry` which provides a detailed network-based view of downs and finishes.
**Sources:** [src/FortniteReplayReader/Models/KillFeedEntry.cs:6-26](), [src/FortniteReplayReader/Models/FortniteReplay.cs:12-22]()

### [Network Export Attributes](#4.4)
Explains the attribute-driven system used to map Unreal Engine network properties to C# classes. This includes `NetFieldExportGroupAttribute` for class mapping and `NetFieldExportAttribute` for property mapping, used extensively in classes like `GameState` and `SafeZoneIndicator`.
**Sources:** [src/FortniteReplayReader/Models/NetFieldExports/GameState.cs:24-172](), [src/FortniteReplayReader/Models/NetFieldExports/SafeZoneIndicator.cs:8-67]()

## Model Relationships

The following diagram illustrates how raw network exports (like `GameState` or `FortPlayerState`) are transformed into the clean, consumer-facing models (like `GameData` or `PlayerData`).

```mermaid
graph LR
    subgraph "Network Export Space (Raw Data)"
        GE["GameState.cs"]
        PS["FortPlayerState.cs"]
        SZ["SafeZoneIndicator.cs"]
    end

    subgraph "Logic (Builder)"
        RB["FortniteReplayBuilder.cs"]
    end

    subgraph "Code Entity Space (Output Models)"
        GD["GameData.cs"]
        PD["PlayerData.cs"]
        MD["MapData.cs"]
    end

    GE -- "Populates" --> RB
    PS -- "Populates" --> RB
    SZ -- "Populates" --> RB

    RB -- "Produces" --> GD
    RB -- "Produces" --> PD
    RB -- "Produces" --> MD
```

**Sources:** [src/FortniteReplayReader/Models/NetFieldExports/GameState.cs:25-172](), [src/FortniteReplayReader/Models/PlayerData.cs:9-36](), [src/FortniteReplayReader/Models/GameData.cs:6-36]()

## Summary Table of Key Models

| Category | Primary Model | Purpose |
| :--- | :--- | :--- |
| **Root** | `FortniteReplay` | The main container for all parsed data. |
| **Match** | `GameData` | Global match state: playlist, session ID, winner. |
| **Players** | `PlayerData` | Individual stats, movement history, and cosmetics. |
| **Teams** | `TeamData` | Team-wide statistics and member lists. |
| **Environment** | `MapData` | Safe zones, bus paths, and interactable world objects. |
| **Combat** | `KillFeedEntry` | Real-time combat events (downs, revives, elims). |

**Sources:** [src/FortniteReplayReader/Models/FortniteReplay.cs:7-48](), [src/FortniteReplayReader/Models/PlayerData.cs:7-79](), [src/FortniteReplayReader/Models/TeamData.cs:5-13]()

---

