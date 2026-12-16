<!-- source: DeepWiki mcp.deepwiki.com · repo PBug90/w3gjs · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



## Purpose and Scope

w3gjs is a native TypeScript implementation of a parser for Warcraft 3 replay files (.w3g). It provides both high-level and low-level APIs for extracting and analyzing data from replay files, making it suitable for various applications from simple replay analysis to complex game statistics platforms. This document provides an overview of the w3gjs system architecture, components, and usage patterns.

For installation and setup information, see [Installation and Setup](#1.1). For examples of basic usage, see [Basic Usage](#1.2).

Sources: [package.json:1-57](), [README.md:1-79]()

## System Overview

w3gjs is organized as a pipeline of specialized parsers and processors that extract, decompress, and analyze data from Warcraft 3 replay files. The system provides two primary interfaces:

1. **High-Level API**: Centered around the `W3GReplay` class, providing complete replay analysis with minimal configuration.
2. **Low-Level API**: Based on the `ReplayParser` class, allowing for custom processing of replay data through event listeners.

The parser processes binary replay data to extract game information, player actions, and produces structured data including player statistics, timeline events, and matchup information.

Sources: [README.md:8-14](), [README.md:30-42](), [README.md:44-67]()

## System Architecture

```mermaid
graph TD
    subgraph "Client Interface"
        W3GReplay["W3GReplay (High-Level API)"]
        ReplayParser["ReplayParser (Low-Level API)"]
    end
    
    subgraph "Parser Components"
        RawParser["RawParser (Binary Parsing)"]
        MetadataParser["MetadataParser (Game Info)"]
        GameDataParser["GameDataParser (Game Events)"]
        ActionParser["ActionParser (Player Actions)"]
    end
    
    subgraph "Processing Components"
        PlayerProcessor["Player (Statistics Tracking)"]
        IdentifierEngine["Replay Identifier Generator"]
        MatchupDeterminer["Matchup Determination"]
    end
    
    W3GReplay --> ReplayParser
    ReplayParser --> RawParser
    ReplayParser --> MetadataParser
    ReplayParser --> GameDataParser
    GameDataParser --> ActionParser
    
    MetadataParser --> PlayerProcessor
    GameDataParser --> PlayerProcessor
    ActionParser --> PlayerProcessor
    
    MetadataParser --> IdentifierEngine
    PlayerProcessor --> IdentifierEngine
    PlayerProcessor --> MatchupDeterminer
    
    PlayerProcessor --> "Structured Output"
    IdentifierEngine --> "Structured Output"
    MatchupDeterminer --> "Structured Output"
```

**Architecture Diagram: Main Components of w3gjs**

Sources: [README.md:8-14](), [README.md:30-67]()

## Data Flow

```mermaid
flowchart LR
    ReplayFile[".w3g File"] --> RawParsing["Raw Binary Parsing"]
    RawParsing --> Decompression["Data Decompression"]
    Decompression --> HeaderParsing["Header Parsing"]
    Decompression --> BlockParsing["Game Data Block Parsing"]
    
    HeaderParsing --> MetadataExtraction["Metadata Extraction\n(Game Info, Player Records)"]
    BlockParsing --> ActionExtraction["Action Extraction\n(Commands, Unit Production)"]
    
    MetadataExtraction --> PlayerProcessing["Player Processing"]
    ActionExtraction --> PlayerProcessing
    
    PlayerProcessing --> StatsCalculation["Statistics Calculation\n(APM, Unit Counts, etc.)"]
    PlayerProcessing --> HeroTracking["Hero & Ability Tracking"]
    PlayerProcessing --> MatchupDetection["Matchup Detection"]
    
    MetadataExtraction --> IDGeneration["Replay ID Generation"]
    PlayerProcessing --> IDGeneration
    
    StatsCalculation & HeroTracking & MatchupDetection & IDGeneration --> StructuredOutput["Structured JSON Output"]
```

**Data Flow Diagram: Processing Pipeline**

Sources: [README.md:8-14]()

## Key Components

### W3GReplay

The primary entry point for high-level parsing. This class orchestrates the parsing process and provides a simplified interface for extracting structured replay data.

### ReplayParser

The core parsing engine that processes binary replay data. It emits events during parsing that can be used to implement custom processing logic.

### Parser Components

| Component | Purpose |
|-----------|---------|
| RawParser | Handles binary data structures, decompression, and header parsing |
| MetadataParser | Extracts game settings, map info, and player records |
| GameDataParser | Processes game events and actions |
| ActionParser | Analyzes player actions (unit commands, building construction, etc.) |

### Processing Components

| Component | Purpose |
|-----------|---------|
| Player | Tracks player statistics, units, buildings, and heroes |
| Hero/Ability Processor | Tracks hero levels and ability usage |
| Replay Identifier | Generates unique identifiers for replays |
| Matchup Determiner | Analyzes player matchups (e.g., Orc vs Human) |

Sources: [README.md:8-14](), [README.md:30-67]()

## Usage Patterns

### High-Level API

The high-level API provides a simple interface for parsing replays and getting comprehensive analysis results. It's best suited for standard melee game replays.

```javascript
const W3GReplay = require("w3gjs").default;
const parser = new W3GReplay();

(async () => {
  const result = await parser.parse("replay.w3g");
  console.log(result);
})();
```

### Low-Level API

The low-level API allows for custom processing by listening to parser events. It gives more control over the parsing process.

```javascript
const ReplayParser = require("w3gjs/dist/lib/parsers/ReplayParser").default;
const parser = new ReplayParser();

parser.on("basic_replay_information", (info) => console.log(info));
parser.on("gamedatablock", (block) => console.log(block));

(async () => {
  const result = await parser.parse(buffer);
  console.log(result);
})();
```

Sources: [README.md:30-67]()

## Limitations and Requirements

- Requires Node.js version 18.x or higher
- Does not fully support replays from Warcraft 3 game versions ≤ 1.14
- Not designed for parallel parsing with the same `W3GReplay` instance

Sources: [package.json:12-14](), [README.md:15-15](), [README.md:27-28]()

## Output Data Structure

The parser produces structured data that includes:

1. Game metadata (map, version, settings)
2. Player information and statistics
3. Action data and APM calculations
4. Hero progression and ability usage
5. Unit and building production
6. Unique replay identifiers
7. Game matchup information

For details on the output data structures, see [Replay Data Model](#4.1).

Sources: [README.md:30-67]()

---

