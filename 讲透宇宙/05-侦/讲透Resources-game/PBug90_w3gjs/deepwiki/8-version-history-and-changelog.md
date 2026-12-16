<!-- source: DeepWiki mcp.deepwiki.com · repo PBug90/w3gjs · page 8 Version History and Changelog · fetched 2026-11-16 -->

# Version History and Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/algorithms.md](docs/algorithms.md)
- [package.json](package.json)

</details>



## Purpose and Scope

This document tracks the evolution of the w3gjs library through its various releases, documenting major version changes, feature additions, bug fixes, and breaking changes. It serves as a reference for understanding how the library has evolved over time and what capabilities are available in each version. The document focuses specifically on version history rather than implementation details - for information about system architecture, see [System Architecture](#2).

## Version Timeline

The following timeline shows the major and significant minor releases of w3gjs:

```mermaid
timeline
    title "W3GJS Version Timeline"
    section "Major Releases"
      1.0.0 : "January 2019" : "Initial stable release"
      2.0.0 : "August 2020" : "Async interface"
      3.0.0 : "April 2025" : "New action types support"
    section "Key Minor Releases"
      1.6.0 : "January 2020" : "Reforged support"
      1.7.0 : "March 2020" : "Netease support"
      2.5.0 : "April 2022" : "Winner detection"
```

Sources: [CHANGELOG.md:5-400](), [package.json:1-57]()

## Major Version Changes

### Version 3.0.0 (Current)

Version 3.0.0 introduces support for new Blizzard action types and improves error handling throughout the parser. This version requires Node.js 18.x or higher.

```mermaid
graph TD
    subgraph "Version 3.0.0 Architecture Changes"
        W3GReplay["W3GReplay"]
        ReplayParser["ReplayParser"]
        GameDataParser["GameDataParser"]
        ActionParser["ActionParser"]
    end
    
    W3GReplay -->|"uses"| ReplayParser
    ReplayParser -->|"includes"| GameDataParser
    GameDataParser -->|"contains"| ActionParser
    ActionParser -->|"handles"| NewActions["New Blizzard Actions"]
    ActionParser -->|"parses"| UpdatedPayloads["Updated Action Payloads"]
```

**Breaking Changes:**
- Updated existing action payloads based on reverse engineering of Warcraft 3 version 2.0.1
- Added support for parsing new action types

**Key Features Added:**
- Support for new Blizzard action types
- Improved error logging (console.error instead of console.log)

Sources: [CHANGELOG.md:5-15](), [package.json:2-3](), [package.json:12-14]()

### Version 2.0.0 (August 2020)

Version 2.0.0 represented a major architectural overhaul, introducing an asynchronous interface and refactoring the codebase to use composition over inheritance.

```mermaid
graph TD
    subgraph "Parser Architecture Changes"
        W3GReplay["W3GReplay (Async Interface)"]
        ReplayParser["ReplayParser (Composition Pattern)"]
        RawParser["RawParser"]
        MetadataParser["MetadataParser"]
        GameDataParser["GameDataParser"]
    end
    
    W3GReplay -->|"composes"| ReplayParser
    ReplayParser -->|"uses"| RawParser
    ReplayParser -->|"uses"| MetadataParser
    ReplayParser -->|"uses"| GameDataParser
    
    MetadataParser -->|"extracts"| MapInfo["Map Information"]
    MetadataParser -->|"extracts"| PlayerRecords["Player Records"]
    
    GameDataParser -->|"processes"| ActionData["Player Actions"]
    GameDataParser -->|"processes"| GameEvents["Game Events"]
    
    RawParser -->|"handles"| BinaryData["Binary Replay Data"]
```

**Breaking Changes:**
- Introduced asynchronous replay parser interface
- Refactored to use composition over inheritance
- Removed platform parameter requirement
- Changed parser class structure

**Key Improvements:**
- Better TypeScript typings
- Enhanced action parsing
- Improved parser modularity
- Player class JSON serialization

Sources: [CHANGELOG.md:152-226](), [package.json:7]()

### Version 1.0.0 (January 2019)

The initial stable release established core functionality for parsing Warcraft 3 replay files.

```mermaid
graph TD
    subgraph "Core Functionality"
        Parser["Parser"]
        PlayerTracker["Player Tracking"]
        ActionTracker["Action Tracking"]
        MatchupDetector["Matchup Detection"]
    end
    
    Parser -->|"extracts"| ReplayData["Replay Data"]
    ReplayData -->|"populates"| PlayerTracker
    ReplayData -->|"feeds"| ActionTracker
    PlayerTracker -->|"informs"| MatchupDetector
    
    PlayerTracker -->|"calculates"| APM["APM"]
    PlayerTracker -->|"tracks"| Units["Units & Buildings"]
    PlayerTracker -->|"monitors"| Items["Items"]
    
    MatchupDetector -->|"determines"| GameType["Game Type"]
```

**Features:**
- Action tracking compliant with PHP parser APM standard
- Player color conversion
- Support for single player games
- Average player APM calculation
- Matchup detection
- Parsing of player items, units, buildings, upgrades

Sources: [CHANGELOG.md:380-401]()

## Feature Evolution

The following table shows how key features have evolved across versions:

| Feature | Introduced In | Enhanced In | Implementation Details |
|---------|---------------|-------------|------------------------|
| Replay Parsing | 1.0.0 | 2.0.0 (async) | Refactored from synchronous to asynchronous architecture |
| Action Tracking | 1.0.0 | 3.0.0 | Extended to support additional Blizzard action types |
| APM Calculation | 1.0.0 | 1.5.2 | Improved calculation accuracy |
| Hero & Ability | 1.0.0 | 2.4.3 | Better hero ability & level calculation |
| Matchup Detection | 1.0.0 | 2.5.0 | Added winner detection for 1v1 games |
| Platform Support | 1.6.0 (Reforged) | 1.7.0 (Netease), 2.5.2 (2.00+) | Extended parser compatibility |
| Identifier Algorithm | 1.0.0 | - | SHA-256 based unique replay identification |
| Hotkey Tracking | 2.2.0 | - | Group hotkey calculation and tracking |

Sources: [CHANGELOG.md:5-401](), [docs/algorithms.md:1-32]()

## Algorithm Implementation History

### Replay Identifier Algorithm

The identifier algorithm generates a unique hash for each replay to detect duplicate replays. It creates a consistent identifier regardless of when players leave the game.

```mermaid
flowchart TD
    subgraph "Identifier Generation Process"
        CollectPlayers["Collect non-observer players"]
        SortPlayers["Sort players by ID"]
        CreatePlayerStrings["Create player info strings"]
        ConcatStrings["Concatenate with map & seed"]
        GenerateHash["Generate SHA-256 hash"]
    end
    
    CollectPlayers -->|"filter"| SortPlayers
    SortPlayers -->|"forEach"| CreatePlayerStrings
    CreatePlayerStrings -->|"reduce"| ConcatStrings
    ConcatStrings -->|"createHash"| GenerateHash
    
    subgraph "Player String Format"
        Format["playername_playerid_teamid"]
    end
    
    CreatePlayerStrings -.->|"uses"| Format
```

The algorithm was introduced in version 1.0.0 and has remained consistent across versions.

Sources: [docs/algorithms.md:1-30]()

### Matchup Algorithm

The matchup algorithm determines the game type (e.g., HUvNE for Human vs Night Elf) in a way that produces the same result regardless of player or team order.

```mermaid
flowchart TD
    subgraph "Matchup Determination Process"
        GroupByTeam["Group players by team"]
        GetRaces["Get race for each player"]
        SortTeamRaces["Sort races within teams"]
        SortTeams["Sort team combinations"]
        JoinWithV["Join with 'v' separator"]
    end
    
    GroupByTeam -->|"forEach"| GetRaces
    GetRaces -->|"push"| SortTeamRaces
    SortTeamRaces -->|"map"| SortTeams
    SortTeams -->|"join"| JoinWithV
    
    subgraph "Example"
        Input["Team1: Undead+Human, Team0: Orc+Human"]
        Output["HOvHU"]
    end
    
    JoinWithV -.->|"produces"| Output
```

This algorithm was introduced in version 1.0.0 and enhanced in version 2.5.0 with winner detection for 1v1 games.

Sources: [docs/algorithms.md:34-62]()

## Breaking Changes and Migration

### 1.x to 2.0 Migration

Version 2.0.0 introduced a completely redesigned architecture with an asynchronous interface. This major update required significant changes to how developers interact with the library.

```mermaid
flowchart LR
    subgraph "Version 1.x Usage"
        OldInit["new W3GReplay(filepath)"]
        OldParse["parser.parse()"]
        OldResult["synchronous result"]
    end
    
    subgraph "Version 2.x Usage"
        NewInit["new W3GReplay()"]
        NewParse["await parser.parse(filepath)"]
        NewResult["Promise<result>"]
    end
    
    OldInit -->|"changed to"| NewInit
    OldParse -->|"changed to"| NewParse
    OldResult -->|"changed to"| NewResult
    
    subgraph "Internal Changes"
        Inheritance["Inheritance Model"]
        Composition["Composition Model"]
        SyncParsers["Synchronous Parsers"]
        AsyncParsers["Asynchronous Parsers"]
    end
    
    Inheritance -->|"refactored to"| Composition
    SyncParsers -->|"rewritten as"| AsyncParsers
```

**Migration Steps:**
1. Update code to use async/await with the parser
2. Remove platform parameter from parser instantiation
3. Adapt to new JSON serialization format for player data
4. Adjust action handling for new parser structure

Sources: [CHANGELOG.md:152-226]()

### 2.x to 3.0 Migration

Version 3.0.0 focuses on enhancing action parsing capabilities, with breaking changes to action payloads.

```mermaid
flowchart LR
    subgraph "Version 2.x Actions"
        LimitedActions["Limited Action Types"]
        OldPayloads["Action Payloads"]
        ConsoleLog["console.log for Errors"]
    end
    
    subgraph "Version 3.x Actions"
        NewActions["Extended Action Types"]
        UpdatedPayloads["Updated Payloads"]
        ConsoleError["console.error for Errors"]
    end
    
    LimitedActions -->|"expanded to"| NewActions
    OldPayloads -->|"restructured as"| UpdatedPayloads
    ConsoleLog -->|"changed to"| ConsoleError
```

**Migration Steps:**
1. Update action handling code to support new action types
2. Verify compatibility with updated action payloads
3. Review error handling code that may rely on console output

Sources: [CHANGELOG.md:5-26](), [CHANGELOG.md:15-15]()

## Platform Support Evolution

The w3gjs library has expanded its replay parsing capabilities across different Warcraft 3 versions and platforms.

```mermaid
flowchart TD
    subgraph "Platform Timeline"
        Classic["Classic WC3 (1.0.0)"]
        Reforged["Reforged (1.6.0)"]
        Netease["Netease 1.32 (1.7.0)"]
        Version200["Version 2.00+ (2.5.2)"]
        Version201["Version 2.0.1 (3.0.0)"]
    end
    
    Classic --> Reforged
    Classic --> Netease
    
    Reforged --> Version200
    Netease --> Version200
    
    Version200 --> Version201
    
    subgraph "Parser Capabilities"
        MetadataParsing["Enhanced Metadata"]
        ActionFormatting["Action Formatting"]
        NewActionTypes["New Action Types"]
    end
    
    Reforged -.->|"added"| MetadataParsing
    Version200 -.->|"improved"| ActionFormatting
    Version201 -.->|"introduced"| NewActionTypes
```

Sources: [CHANGELOG.md:245-278](), [CHANGELOG.md:52-54](), [CHANGELOG.md:5-26]()

## Minor Version Highlights

### Version 2.5.x

| Version | Key Features/Fixes | Release Date |
|---------|-------------------|-------------|
| 2.5.5 | Parse BlzSyncAction (0x78) and provide buffers for unknown actions | April 2025 |
| 2.5.4 | Parse UI actions successfully | April 2025 |
| 2.5.2 | Parse game version for >= 2.00 correctly | February 2025 |
| 2.5.1 | Track haunted gold mine build commands | February 2025 |
| 2.5.0 | Basic winner detection for 1on1 games | April 2022 |

Sources: [CHANGELOG.md:28-69]()

### Version 2.4.x - 2.2.x

| Version | Key Features/Fixes | Release Date |
|---------|-------------------|-------------|
| 2.4.3 | Better hero ability & level calculation | December 2021 |
| 2.4.2 | Less restrictive map file name extraction regex | May 2021 |
| 2.4.1 | Chat messages include correctly mapped chat mode | May 2021 |
| 2.4.0 | Include 0x1A actions in CommandBlocks | May 2021 |
| 2.3.0 | Read and add checksumSha1 of map to parser output | December 2020 |
| 2.2.x | Group hotkeys calculation, protobuf metadata handling | December 2020 |

Sources: [CHANGELOG.md:70-136]()

### Version 2.1.x - 2.0.x

| Version | Key Features/Fixes | Release Date |
|---------|-------------------|-------------|
| 2.1.0 | Parse player resource trading actions, fixed map settings bit positions | August 2020 |
| 2.0.0 | Async interface, composition over inheritance, TypeScript improvements | August 2020 |

Sources: [CHANGELOG.md:137-226]()

### Version 1.7.x - 1.5.x

| Version | Key Features/Fixes | Release Date |
|---------|-------------------|-------------|
| 1.7.x | Netease 1.32 support, Reforged metadata handling | March-June 2020 |
| 1.6.x | Reforged replay support, string handling fixes | January-February 2020 |
| 1.5.x | Improved APM calculation accuracy, player color corrections | December 2019-January 2020 |

Sources: [CHANGELOG.md:227-302]()

### Version 1.4.x - 1.0.x

| Version | Key Features/Fixes | Release Date |
|---------|-------------------|-------------|
| 1.4.x | Allow buffer as input | November 2019 |
| 1.3.0 | Track parse time, fix map path conversion | August 2019 |
| 1.2.0 | Detect tome of retraining uses | August 2019 |
| 1.1.x | EventEmitter API, fix for 0x22 block length | March-April 2019 |
| 1.0.x | Initial stable release with core functionality | January 2019 |

Sources: [CHANGELOG.md:303-401]()

## Node.js Compatibility

The Node.js version requirements have evolved across releases:

| Version Range | Node.js Requirement | Notes |
|---------------|---------------------|-------|
| 3.0.0+        | >=18.x              | Current requirement |
| Earlier versions | Various requirements | Check specific version documentation |

Sources: [package.json:12-14]()

## Versioning Pattern

W3GJS follows semantic versioning (SemVer) with the format MAJOR.MINOR.PATCH:

1. **MAJOR** version increments indicate incompatible API changes
2. **MINOR** version increments add functionality in a backward-compatible manner  
3. **PATCH** version increments make backward-compatible bug fixes

The complete and detailed changelog is maintained in the [CHANGELOG.md](https://github.com/PBug90/w3gjs/blob/master/CHANGELOG.md) file in the repository.

Sources: [CHANGELOG.md:1-4]()