<!-- source: DeepWiki mcp.deepwiki.com · repo PBug90/w3gjs · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/algorithms.md](docs/algorithms.md)
- [src/W3GReplay.ts](src/W3GReplay.ts)
- [src/parsers/ReplayParser.ts](src/parsers/ReplayParser.ts)

</details>



This document details the architectural design of the w3gjs library, which is a specialized parser for Warcraft 3 replay files. It explains the core components, their interactions, and the data flow through the system. For information about specific parsers and their implementations, see [Parser Components](#2.2). For details on player data processing, see [Player Data Processing](#3).

## Overview

The w3gjs system is designed with a layered architecture that separates concerns between parsing, processing, and output generation. At its core is an event-driven parsing pipeline that transforms binary replay data into structured information about players, actions, and game events.

```mermaid
graph TD
    subgraph "Client Interface"
        Client["External Application"] --> W3GReplay["W3GReplay"]
    end
    
    subgraph "Parsing System"
        W3GReplay --> ReplayParser["ReplayParser"]
        ReplayParser --> RawParser["RawParser\n(Binary Data)"]
        ReplayParser --> MetadataParser["MetadataParser\n(Game Info)"]
        ReplayParser --> GameDataParser["GameDataParser\n(Actions & Events)"]
    end
    
    subgraph "Processing System"
        W3GReplay --> PlayerProcessing["Player Processing"]
        W3GReplay --> IDGeneration["Replay ID\nGeneration"]
        W3GReplay --> MatchupDetermination["Matchup\nDetermination"]
    end
    
    subgraph "Event System"
        ReplayParser -- "Events" --> W3GReplay
        GameDataParser -- "Events" --> ReplayParser
    end
    
    W3GReplay --> Output["Structured\nOutput"]
```

Sources: [src/W3GReplay.ts:70-483](), [src/parsers/ReplayParser.ts:21-58]()

## Core Components

The system is composed of several key components that work together to parse and process replay data:

### W3GReplay

The central coordinator of the system that:
- Provides the public API for parsing replays
- Orchestrates the parsing process
- Processes game data blocks and player actions
- Generates replay identifiers and determines matchups
- Produces the final structured output

### Parser Components

A hierarchical set of specialized parsers that handle different aspects of the replay file:

1. **ReplayParser**: Coordinates the parsing process and manages other parsers
2. **RawParser**: Handles low-level binary data and decompression
3. **MetadataParser**: Extracts game settings, map information, and player records
4. **GameDataParser**: Processes in-game actions and events
5. **ActionParser**: Decodes specific player actions

```mermaid
graph TD
    subgraph "Parser Hierarchy"
        ReplayParser["ReplayParser"] --> RawParser["RawParser"]
        ReplayParser --> MetadataParser["MetadataParser"]
        ReplayParser --> GameDataParser["GameDataParser"]
        GameDataParser --> ActionParser["ActionParser"]
    end
    
    subgraph "Parser Responsibilities"
        RawParser -- "Extracts" --> BinaryStructure["Binary Structure"]
        RawParser -- "Handles" --> Decompression["Decompression"]
        
        MetadataParser -- "Extracts" --> GameInfo["Game Information"]
        MetadataParser -- "Extracts" --> PlayerRecords["Player Records"]
        MetadataParser -- "Extracts" --> MapInfo["Map Data"]
        
        GameDataParser -- "Processes" --> TimeSlots["Time Slots"]
        GameDataParser -- "Processes" --> Commands["Command Blocks"]
        GameDataParser -- "Emits" --> GameEvents["Game Events"]
        
        ActionParser -- "Decodes" --> PlayerActions["Player Actions"]
    end
```

Sources: [src/parsers/ReplayParser.ts:21-58]()

### Player Processing

The system maintains a collection of Player objects that:
- Track individual player actions and statistics
- Process building and unit production
- Track hero development and item usage
- Calculate APM (Actions Per Minute) and other metrics

### Event System

The system uses an event-driven architecture to communicate between components:
- ReplayParser emits events as it parses blocks of data
- W3GReplay listens for these events and processes them
- Events include 'gamedatablock' and 'basic_replay_information'

Sources: [src/W3GReplay.ts:96-110](), [src/parsers/ReplayParser.ts:25-33]()

## Data Flow

The data flows through the system in a well-defined sequence:

```mermaid
flowchart LR
    subgraph "Input"
        ReplayFile[".w3g File"] --> Buffer["Buffer"]
    end
    
    subgraph "Parsing"
        Buffer --> RawParsing["Raw Parsing"]
        RawParsing --> HeaderData["Header Data"]
        RawParsing --> DecompressedBlocks["Decompressed Blocks"]
        
        DecompressedBlocks --> MetadataParsing["Metadata Parsing"]
        MetadataParsing --> GameMetadata["Game Metadata"]
        
        DecompressedBlocks --> GameDataParsing["Game Data Parsing"]
        GameDataParsing --> TimeSlots["Time Slots"]
        GameDataParsing --> CommandBlocks["Command Blocks"]
        GameDataParsing --> Actions["Player Actions"]
        GameDataParsing --> ChatMessages["Chat Messages"]
        GameDataParsing --> LeaveEvents["Leave Events"]
    end
    
    subgraph "Processing"
        GameMetadata --> BasicInfo["Basic Replay Information"]
        Actions --> PlayerStats["Player Statistics"]
        TimeSlots --> APMCalculation["APM Calculation"]
        CommandBlocks --> UnitTracking["Unit Tracking"]
        CommandBlocks --> BuildingTracking["Building Tracking"]
        CommandBlocks --> HeroTracking["Hero/Ability Tracking"]
        ChatMessages --> ChatLog["Chat Log"]
        
        BasicInfo --> ReplayID["Replay ID"]
        PlayerStats --> Matchup["Matchup Determination"]
        LeaveEvents --> WinnerDetection["Winner Detection"]
    end
    
    subgraph "Output"
        ReplayID --> StructuredOutput["Structured JSON Output"]
        Matchup --> StructuredOutput
        PlayerStats --> StructuredOutput
        ChatLog --> StructuredOutput
        BasicInfo --> StructuredOutput
        WinnerDetection --> StructuredOutput
    end
```

Sources: [src/W3GReplay.ts:113-140](), [src/parsers/ReplayParser.ts:36-57]()

## Parsing Pipeline

The parsing process occurs in several sequential stages:

1. **File Reading**: The replay file is read into a Buffer
2. **Raw Parsing**: The binary data is extracted and decompressed
3. **Metadata Parsing**: Game information, player records, and settings are extracted
4. **Game Data Parsing**: In-game actions and events are processed
5. **Post-Processing**: Additional computations like ID generation and matchup determination
6. **Finalization**: The structured output is assembled

### Stage Details

| Stage | Component | Description |
|-------|-----------|-------------|
| 1. File Reading | W3GReplay | Reads the file into a Buffer |
| 2. Raw Parsing | RawParser | Extracts header and decompresses data blocks |
| 3. Metadata Parsing | MetadataParser | Extracts game metadata and player information |
| 4. Game Data Parsing | GameDataParser | Processes time slots, commands, and actions |
| 5. Post-Processing | W3GReplay | Generates ID, determines matchup, calculates stats |
| 6. Finalization | W3GReplay | Assembles the structured output |

Sources: [src/W3GReplay.ts:113-140](), [src/parsers/ReplayParser.ts:36-57]()

## Event Processing System

The system uses an event-driven approach to process game data:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant W3G as "W3GReplay"
    participant RP as "ReplayParser"
    participant GDP as "GameDataParser"
    
    Client->>W3G: parse(file)
    W3G->>RP: parse(buffer)
    RP->>GDP: parse(gameData)
    
    GDP-->>RP: emit("gamedatablock", block)
    RP-->>W3G: emit("gamedatablock", block)
    
    Note over W3G: processGameDataBlock(block)
    
    alt block.id == 31 or 30 (TimeSlot)
        W3G->>W3G: handleTimeSlot(block)
        W3G->>W3G: processCommandDataBlock(block.commandBlocks[])
    else block.id == 0x20 (ChatMessage)
        W3G->>W3G: handleChatMessage(block)
    else block.id == 23 (LeaveGame)
        W3G->>W3G: recordLeaveEvent(block)
    end
    
    W3G->>W3G: handleActionBlock(action, player)
    W3G-->>Client: return structured data
```

Sources: [src/W3GReplay.ts:211-232](), [src/W3GReplay.ts:262-356]()

## Key Algorithms

### Replay Identifier Generation

The system generates a unique identifier for each replay using a deterministic algorithm:

1. Collect all non-observer players
2. Sort them by player ID
3. Concatenate player names into a single string
4. Combine with the game's random seed and game name
5. Generate a SHA-256 hash of this combined string

```mermaid
flowchart TD
    start["Start ID Generation"] --> collectPlayers["Collect Non-Observer Players"]
    collectPlayers --> sortPlayers["Sort Players by ID"]
    sortPlayers --> concatNames["Concatenate Player Names"]
    concatNames --> combineData["Combine with Game Seed & Name"]
    combineData --> generateHash["Generate SHA-256 Hash"]
    generateHash --> end["Unique Replay ID"]
```

Sources: [src/W3GReplay.ts:382-398](), [docs/algorithms.md:1-30]()

### Matchup Determination

The system determines the game type and matchup with a standardized format:

1. Group players by team
2. Count players per team to determine game type (e.g., "1on1", "2on2")
3. For each team, collect player races
4. Sort races within each team
5. Sort teams and join with "v" to create the matchup string (e.g., "HUvON")

```mermaid
flowchart TD
    start["Start Matchup Determination"] --> groupTeams["Group Players by Team"]
    groupTeams --> countPlayers["Count Players per Team"]
    countPlayers --> gameType["Determine Game Type (e.g., 1on1)"]
    groupTeams --> collectRaces["Collect Player Races by Team"]
    collectRaces --> sortRaces["Sort Races within Teams"]
    sortRaces --> sortTeams["Sort Teams"]
    sortTeams --> joinString["Join with 'v' Separator"]
    joinString --> end["Standardized Matchup String"]
```

Sources: [src/W3GReplay.ts:364-380](), [docs/algorithms.md:34-62]()

## System Output

The final output of the system is a structured JSON object containing:

- Replay identifier
- Game metadata (name, version, duration)
- Map information
- Player data and statistics
- Chat log
- Game settings
- Matchup information
- Processing statistics

Sources: [src/W3GReplay.ts:435-482]()

## Conclusion

The w3gjs architecture is designed to efficiently parse and analyze Warcraft 3 replay files. Its modular design with specialized parsers and event-driven processing allows it to handle the complex binary format of replay files while producing structured, meaningful output for analysis.

The system balances performance with maintainability through clear separation of concerns and encapsulation of specific parsing logic in dedicated components. The event-based architecture enables efficient processing of the sequential nature of replay data.

---

