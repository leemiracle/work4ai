# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eslint.config.mjs](eslint.config.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This page provides instructions for installing and configuring the w3gjs library, a TypeScript implementation of a Warcraft 3 replay parser. For information about how to use the library after installation, see the [Basic Usage](#1.2) page.

## System Requirements

Before installing w3gjs, ensure your environment meets the following requirements:

- **Node.js:** Version 18.x or higher
- **Package Manager:** npm or yarn

The Node.js version requirement is specified in the package.json:

```
"engines": {
  "node": ">=18.x"
}
```

## Installation Methods

### Using npm

```bash
npm install w3gjs
```

### Using yarn

```bash
yarn add w3gjs
```

The installation will automatically include the required dependency:
- `protobufjs` - Used for binary data processing

## Package Structure

After installation, the w3gjs package includes:

| Component | Path | Description |
|-----------|------|-------------|
| Main entry point (CommonJS) | `dist/lib/index.js` | Used with `require()` |
| ES modules entry point | `dist/W3GReplay.es5.js` | Used with `import` |
| TypeScript definitions | `dist/types/index.d.ts` | Type declarations |

## Basic Setup

After installation, you need to import the library and create a parser instance. The approach varies slightly depending on your module system:

### JavaScript (CommonJS)

```javascript
const W3GReplay = require("w3gjs").default;
const parser = new W3GReplay();
```

### JavaScript (ESM) or TypeScript

```javascript
import W3GReplay from "w3gjs";
const parser = new W3GReplay();
```

## Integration Architecture

The following diagram illustrates how w3gjs integrates with your application:

```mermaid
graph TD
    subgraph "Your Application"
        App["Application Code"]
    end
    
    subgraph "w3gjs Library Components"
        W3GReplay["W3GReplay Class"]
        ReplayParser["ReplayParser"]
        RawParser["RawParser"]
        MetadataParser["MetadataParser"]
        GameDataParser["GameDataParser"]
        ActionParser["ActionParser"]
        PlayerProcessor["Player Processing"]
    end
    
    App -->|"Imports and uses"| W3GReplay
    W3GReplay -->|"Uses"| ReplayParser
    W3GReplay -->|"Uses"| PlayerProcessor
    ReplayParser -->|"Uses"| RawParser
    ReplayParser -->|"Uses"| MetadataParser
    ReplayParser -->|"Uses"| GameDataParser
    GameDataParser -->|"Uses"| ActionParser
```

Sources: [package.json](package.json), [README.md](README.md)

## Setup Process

The following flowchart outlines the complete setup process for w3gjs:

```mermaid
flowchart TD
    Start["Start"] --> CheckNode["Check Node.js Version\n(>= 18.x)"]
    CheckNode -->|"Version OK"| Install["Install w3gjs\nnpm install w3gjs"]
    CheckNode -->|"Version too old"| UpdateNode["Update Node.js"]
    UpdateNode --> Install
    
    Install --> ImportLib["Import Library\nimport W3GReplay from 'w3gjs'"]
    ImportLib --> CreateInstance["Create Parser Instance\nconst parser = new W3GReplay()"]
    CreateInstance --> UseParser["Parse Replay\nawait parser.parse('replay.w3g')"]
    
    UseParser --> AccessData["Access Parsed Data\n(players, chat, etc.)"]
    AccessData --> End["End"]
```

Sources: [package.json:12-14](package.json), [README.md:17-28](README.md)

## Verification

To verify that your installation is working correctly, parse a sample replay file:

```javascript
import W3GReplay from "w3gjs";
const parser = new W3GReplay();

(async () => {
  try {
    const result = await parser.parse("path/to/replay.w3g");
    console.log("Parser is working correctly!");
    console.log(`Game version: ${result.gameVersion}`);
    console.log(`Parsed replay with ${result.players.length} players`);
  } catch (error) {
    console.error("Error parsing replay:", error);
  }
})();
```

## API Access Options

W3GJS provides two API levels depending on your needs:

### High-Level API

Best suited for parsing standard melee replays with minimal configuration:

```javascript
const W3GReplay = require("w3gjs").default;
const parser = new W3GReplay();

(async () => {
  const result = await parser.parse("replay.w3g");
  console.log(result);
})().catch(console.error);
```

### Low-Level API

Provides more granular control and event-based parsing:

```javascript
const ReplayParser = require("w3gjs/dist/lib/parsers/ReplayParser").default;
const fs = require("fs");

(async () => {
  const buffer = fs.readFileSync("./replay.w3g");
  const parser = new ReplayParser();
  parser.on("basic_replay_information", (info) => console.log(info));
  parser.on("gamedatablock", (block) => console.log(block));
  const result = await parser.parse(buffer);
})().catch(console.error);
```

Sources: [README.md:30-67](README.md)

## Known Limitations

- The library does not fully support replays of game version <= 1.14
- Parallel parsing with the same W3GReplay instance is not supported. Use multiple instances or parse sequentially.

## Next Steps

After successfully installing and setting up w3gjs, you can:

- Learn about [Basic Usage](#1.2) for more code examples and patterns
- Explore the [Parsing Pipeline](#2.1) to understand the parsing process
- Study the [Parser Components](#2.2) for details on internal architecture
- See [Player Data Processing](#3) for information on how player data is processed

Sources: [README.md:15-28](README.md)

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [test/replays/200/2.0.2-FloTVSavedByWc3.w3g](test/replays/200/2.0.2-FloTVSavedByWc3.w3g)
- [test/replays/200/replays.test.ts](test/replays/200/replays.test.ts)

</details>



This document explains how to use the w3gjs library for parsing Warcraft 3 replay files. It covers both the high-level and low-level APIs, along with examples of how to access the parsed data. For installation instructions, see [Installation and Setup](#1.1). For details about the system architecture, see [System Architecture](#2).

## Overview of W3GJS APIs

w3gjs provides two main ways to interact with the parser:

1. **High-Level API**: Best suited for standard melee game analysis, providing processed and aggregated data
2. **Low-Level API**: Provides more granular control through events, allowing custom implementations

```mermaid
graph TD
    User["User Application"] -->|"import"| W3GJS["w3gjs Library"]
    W3GJS --> HighLevel["High-Level API\n(W3GReplay class)"]
    W3GJS --> LowLevel["Low-Level API\n(ReplayParser class)"]
    
    HighLevel -->|"parse() method"| ParsedReplay["Complete Parsed Replay\n(processed data)"]
    LowLevel -->|"parse() method\nevents"| RawData["Raw Replay Data\n(events/blocks)"]
    
    ParsedReplay -->|"contains"| Players["Player Data"]
    ParsedReplay -->|"contains"| GameInfo["Game Information"]
    ParsedReplay -->|"contains"| Chat["Chat Messages"]
    
    RawData -->|"emits"| MetadataEvent["basic_replay_information event"]
    RawData -->|"emits"| BlockEvent["gamedatablock event"]
```

Sources: [README.md:30-67]()

## High-Level API Usage

The high-level API provides a simple way to parse replay files and access processed data. This is the recommended approach for most applications.

### Basic Example

```javascript
const W3GReplay = require("w3gjs").default;
const parser = new W3GReplay();

(async () => {
  const result = await parser.parse("replay.w3g");
  console.log(result);
})().catch(console.error);
```

Sources: [README.md:34-42]()

### High-Level API Output Structure

The output from the high-level API contains structured information about the replay, including:

- Game metadata (version, map, duration)
- Player information (names, races, APM)
- Player actions (buildings, units, heroes)
- Chat messages
- Game events and timeline

```mermaid
flowchart TD
    ReplayFile["Replay File (.w3g)"] -->|"input to"| W3GReplay["W3GReplay.parse()"]
    
    W3GReplay -->|"returns"| ParsedData["Parsed Replay Data"]
    
    ParsedData -->|"contains"| Version["version"]
    ParsedData -->|"contains"| Map["map"]
    ParsedData -->|"contains"| GameType["gameType"]
    ParsedData -->|"contains"| Players["players[]"]
    ParsedData -->|"contains"| Chat["chatlog[]"]
    ParsedData -->|"contains"| TimeSegments["timeSegmentData"]
    
    Players -->|"contains"| PlayerObject["Player Object"]
    PlayerObject -->|"contains"| PlayerName["name"]
    PlayerObject -->|"contains"| Race["race"] 
    PlayerObject -->|"contains"| APM["apm"]
    PlayerObject -->|"contains"| Heroes["heroes[]"]
    PlayerObject -->|"contains"| Buildings["buildings"]
    PlayerObject -->|"contains"| Units["units"]
```

Sources: [README.md:30-42](), [test/replays/200/replays.test.ts:9-130]()

## Accessing Player Data

The parser provides detailed information about players, including their actions, units, buildings, and heroes.

### Player Heroes and Abilities

You can access hero data including ability order, levels, and retraining events:

```javascript
// Accessing hero ability order for the second player's first hero
const abilityOrder = result.players[1].heroes[0].abilityOrder;
// Checking hero level
const heroLevel = result.players[1].heroes[0].level;
```

The `abilityOrder` array contains ability selections and retraining events in chronological order:

| Property | Type | Description |
|----------|------|-------------|
| `type` | string | Either "ability" or "retraining" |
| `time` | number | Game time in milliseconds |
| `value` | string | Ability ID (only present for type "ability") |

Sources: [test/replays/200/replays.test.ts:27-96]()

### Player Buildings and Units

You can access buildings constructed by players:

```javascript
// Getting a summary of buildings for the first player
const buildingSummary = result.players[0].buildings.summary;
// Getting the chronological order of building construction
const buildingOrder = result.players[0].buildings.order;
```

The `buildings.order` array contains the chronological construction of buildings:

| Property | Type | Description |
|----------|------|-------------|
| `id` | string | Building ID |
| `ms` | number | Game time in milliseconds when built |

Sources: [test/replays/200/replays.test.ts:9-13]()

## Low-Level API Usage

The low-level API provides more granular control through events, allowing you to process replay data as it's being parsed.

### Setting Up Event Listeners

```javascript
const ReplayParser = require("w3gjs/dist/lib/parsers/ReplayParser").default;
const fs = require("fs");

(async () => {
  const buffer = fs.readFileSync("./replay.w3g");
  const parser = new ReplayParser();
  
  parser.on("basic_replay_information", (info) => {
    console.log("Replay metadata:", info);
  });
  
  parser.on("gamedatablock", (block) => {
    console.log("Game data block:", block.id);
  });
  
  const result = await parser.parse(buffer);
})().catch(console.error);
```

Sources: [README.md:56-67]()

### Low-Level API Events

The low-level API provides two main events:

1. **basic_replay_information**: Emitted when basic metadata about the replay is parsed
2. **gamedatablock**: Emitted for each game data block, containing detailed information about game events

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Parser as "ReplayParser"
    participant RawP as "RawParser"
    participant MetaP as "MetadataParser"
    participant GameP as "GameDataParser"
    
    App->>Parser: new ReplayParser()
    App->>Parser: register event listeners
    App->>Parser: parse(buffer)
    
    Parser->>RawP: parse(buffer)
    RawP-->>Parser: raw parsed data
    
    Parser->>MetaP: parse(blocks)
    MetaP-->>Parser: metadata
    Parser->>App: emit "basic_replay_information"
    
    Parser->>GameP: parse(blocks)
    GameP-->>Parser: game data blocks
    
    loop For each block
        Parser->>App: emit "gamedatablock"
    end
    
    Parser-->>App: return parsed result
```

Sources: [README.md:48-54]()

## Working with Game Chat

W3GJS also provides access to in-game chat messages, which can be useful for analyzing communication patterns or extracting information from custom game modes.

```javascript
// Accessing chat messages
const chatMessages = result.chatlog;

// Example chat message structure
// {
//   playerId: 1,       // ID of the player who sent the message
//   message: "gg wp",  // The message content
//   timeMS: 1200000    // Time in milliseconds when the message was sent
// }
```

Sources: [test/replays/200/replays.test.ts:113-123]()

## Best Practices

### Sequential Parsing

As mentioned in the README, parallel parsing with the same W3GReplay instance is not yet supported. You should either:

1. Instantiate multiple W3GReplay instances for parallel parsing
2. Parse replays sequentially with a single instance

```javascript
// Sequential parsing
const parser = new W3GReplay();
const results = [];

for (const replayFile of replayFiles) {
  try {
    const result = await parser.parse(replayFile);
    results.push(result);
  } catch (error) {
    console.error(`Error parsing ${replayFile}:`, error);
  }
}
```

Sources: [README.md:27-28]()

### Error Handling

It's important to handle potential parsing errors, especially when dealing with replay files that might be corrupted or from unsupported game versions.

```javascript
try {
  const result = await parser.parse(replayFile);
  // Process result
} catch (error) {
  console.error("Parsing error:", error);
  // Handle error appropriately
}
```

Also note that the library does not fully support replays of game version <= 1.14.

Sources: [README.md:15](), [README.md:40-41]()

## Version Compatibility

The parser identifies the game version from the replay file. The parsed result will include a `version` property indicating the detected Warcraft 3 game version.

```javascript
// Checking game version
console.log(`Game version: ${result.version}`);
```

Sources: [test/replays/200/replays.test.ts:15-18]()

---

# Page: System Architecture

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

# Page: Parsing Pipeline

# Parsing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/W3GReplay.ts](src/W3GReplay.ts)
- [src/parsers/RawParser.ts](src/parsers/RawParser.ts)
- [src/parsers/ReplayParser.ts](src/parsers/ReplayParser.ts)

</details>



This document covers the step-by-step process of parsing a Warcraft 3 replay file in the w3gjs library. It details how the raw binary data from a .w3g file is processed through multiple stages to produce a structured replay data object. For information about the individual parser components, see [Parser Components](#2.2).

## Overview

The w3gjs parsing pipeline transforms a binary Warcraft 3 replay file into a structured JavaScript object containing game information, player data, actions, and statistics. The pipeline is organized in sequential stages, with each stage handling a specific aspect of the replay data.

```mermaid
flowchart TB
    subgraph "Parsing Pipeline"
        direction TB
        Input["Input\n(.w3g file/buffer)"] --> RawParsing
        
        subgraph "Stage 1: Raw Parsing"
            RawParsing["RawParser\nExtract header & compressed blocks"]
            Decompression["Decompress data blocks"]
        end
        
        subgraph "Stage 2: Metadata Extraction"
            MetadataParsing["MetadataParser\nExtract game settings & player records"]
        end
        
        subgraph "Stage 3: Game Data Processing"
            GameDataParsing["GameDataParser\nProcess game events"]
            ActionParsing["ActionParser\nProcess player actions"]
        end
        
        subgraph "Stage 4: Post-Processing"
            IdentifierGeneration["Generate replay identifier"]
            MatchupDetermination["Determine matchup"]
            Cleanup["Cleanup & finalize data"]
        end
        
        RawParsing --> Decompression
        Decompression --> MetadataParsing
        MetadataParsing --> GameDataParsing
        GameDataParsing --> ActionParsing
        ActionParsing --> IdentifierGeneration
        IdentifierGeneration --> MatchupDetermination
        MatchupDetermination --> Cleanup
        
        Cleanup --> Output["Output\n(Structured replay data)"]
    end
```

Sources: [src/W3GReplay.ts:113-139](), [src/parsers/ReplayParser.ts:36-57]()

## Parsing Coordination

The parsing process is coordinated by two main classes:

1. `W3GReplay`: The high-level coordinator that initiates parsing and processes the results
2. `ReplayParser`: The mid-level coordinator that manages the specialized parsers

```mermaid
classDiagram
    class "W3GReplay" {
        +parse(buffer: Buffer | string): Promise~ParserOutput~
        -handleBasicReplayInformation()
        -processGameDataBlock()
        -handleTimeSlot()
        -processCommandDataBlock()
        -handleActionBlock()
    }
    
    class "ReplayParser" {
        -rawParser: RawParser
        -metadataParser: MetadataParser
        -gameDataParser: GameDataParser
        +parse(input: Buffer): Promise~ParserOutput~
    }
    
    class "RawParser" {
        +parse(input: Buffer): Promise~RawReplayData~
        -parseHeader()
        -parseSubheader()
        -parseBlocks()
    }
    
    class "MetadataParser" {
        +parse(blocks: DataBlock[]): Promise~ReplayMetadata~
    }
    
    class "GameDataParser" {
        +parse(data: Buffer, isPost202Format: boolean): Promise~void~
        -parseTimeSlotBlock()
        -parseCommandBlock()
    }
    
    W3GReplay --> ReplayParser : uses
    ReplayParser --> RawParser : uses
    ReplayParser --> MetadataParser : uses
    ReplayParser --> GameDataParser : uses
```

Sources: [src/W3GReplay.ts:70-111](), [src/parsers/ReplayParser.ts:21-34]()

## Parsing Process Details

### Stage 1: Raw Parsing

The first stage handles the low-level binary data extraction and decompression:

1. `W3GReplay.parse()` receives a buffer or file path and initializes parsing
2. The input is passed to `ReplayParser.parse()`
3. `ReplayParser` uses `RawParser` to:
   - Extract the file header containing version information
   - Extract the subheader with game metadata
   - Parse and decompress data blocks

```mermaid
flowchart TB
    Input["Buffer or File Path"] --> W3GReplay
    W3GReplay["W3GReplay.parse()"] --> ReplayParser["ReplayParser.parse()"]
    ReplayParser --> RawParser["RawParser.parse()"]
    
    subgraph "RawParser Operations"
        ParseHeader["1. Parse Header\n- Extract compressed size\n- Extract version info"]
        ParseSubheader["2. Parse Subheader\n- Game identifier\n- Version\n- Build number"]
        ParseBlocks["3. Parse Blocks\n- Extract compressed blocks"]
        Decompress["4. Decompress Blocks\n- Inflate compressed data"]
    end
    
    RawParser --> ParseHeader
    ParseHeader --> ParseSubheader
    ParseSubheader --> ParseBlocks
    ParseBlocks --> Decompress
    
    Decompress --> RawData["Raw Decompressed Data"]
```

Sources: [src/parsers/RawParser.ts:55-141](), [src/parsers/ReplayParser.ts:36-40]()

### Stage 2: Metadata Extraction

The second stage extracts metadata from the decompressed data:

1. `ReplayParser` passes the decompressed data blocks to `MetadataParser`
2. `MetadataParser` extracts:
   - Game settings (map, game type, etc.)
   - Player records (names, IDs, etc.)
   - Slot records (team assignments, colors, races)
   - Additional game data

After metadata extraction, `ReplayParser` emits a "basic_replay_information" event that `W3GReplay` listens for. `W3GReplay` then processes this information to initialize player objects and team structures.

Sources: [src/parsers/ReplayParser.ts:41-50](), [src/W3GReplay.ts:167-209]()

### Stage 3: Game Data Processing

The third stage processes the actual game events and player actions:

1. `ReplayParser` passes the game data and format information to `GameDataParser`
2. `GameDataParser` processes:
   - Time slot blocks containing game time information
   - Command blocks containing player actions
   - Chat messages
   - Leave game events
3. As it processes blocks, `GameDataParser` emits "gamedatablock" events
4. `ReplayParser` forwards these events to `W3GReplay`
5. `W3GReplay` processes the blocks based on their type:
   - Time slot blocks (ID 30/31) update game time and trigger action tracking
   - Chat message blocks (ID 0x20) are added to the chat log
   - Leave game blocks (ID 23) are used to determine game outcomes

```mermaid
flowchart TB
    GameData["Game Data Buffer"] --> GameDataParser
    
    GameDataParser["GameDataParser.parse()"] --> EmitBlocks["Emit gamedatablock events"]
    
    EmitBlocks --> ReplayParser["ReplayParser (Event Forwarder)"]
    ReplayParser --> W3GReplay["W3GReplay (Event Handler)"]
    
    W3GReplay --> |"Block ID 30/31"| HandleTimeSlot["processGameDataBlock()\nhandleTimeSlot()\n- Update game time\n- Process command blocks"]
    W3GReplay --> |"Block ID 0x20"| HandleChat["handleChatMessage()\n- Add to chat log"]
    W3GReplay --> |"Block ID 23"| HandleLeave["Store leave events\n- Used for winner detection"]
    
    HandleTimeSlot --> ProcessCommand["processCommandDataBlock()\n- Process player actions"]
    ProcessCommand --> HandleAction["handleActionBlock()\n- Process specific action types"]
    
    HandleAction --> PlayerObject["Update Player object\n- Update statistics\n- Track units/abilities"]
```

Sources: [src/parsers/ReplayParser.ts:51-54](), [src/W3GReplay.ts:211-232](), [src/W3GReplay.ts:284-355]()

### Stage 4: Post-Processing

The final stage performs cleanup and generates derived data:

1. Generate a unique replay identifier using player names and game seed
2. Determine the game matchup based on player races and teams
3. Identify the winning team from leave events
4. Clean up player and team data (remove observers, etc.)
5. Format and finalize the output data structure

```mermaid
flowchart TB
    Parse["W3GReplay.parse()"] --> GenerateID["generateID()\n- Create SHA-256 hash from game seed,\n  player names, and game name"]
    
    GenerateID --> DetermineMatchup["determineMatchup()\n- Calculate game type (1on1, 2on2, etc.)\n- Determine race matchup"]
    
    DetermineMatchup --> DetermineWinner["determineWinningTeam()\n- Analyze leave events\n- Determine winning team"]
    
    DetermineWinner --> Cleanup["cleanup()\n- Move observers to separate list\n- Remove observer teams\n- Finalize player data"]
    
    Cleanup --> Finalize["finalize()\n- Construct final data structure"]
    
    Finalize --> Output["Return structured replay data"]
```

Sources: [src/W3GReplay.ts:134-139](), [src/W3GReplay.ts:382-398](), [src/W3GReplay.ts:364-380](), [src/W3GReplay.ts:142-165](), [src/W3GReplay.ts:400-419](), [src/W3GReplay.ts:435-482]()

## Event-Driven Communication

The parsing pipeline uses an event-driven approach for communication between components:

- `ReplayParser` emits "basic_replay_information" when basic information is parsed
- `GameDataParser` emits "gamedatablock" events for each game data block
- `ReplayParser` forwards these events to `W3GReplay`
- `W3GReplay` processes these events to update player data and game state

This event-driven architecture allows for asynchronous processing and progressive data handling.

```mermaid
sequenceDiagram
    participant W3GReplay
    participant ReplayParser
    participant RawParser
    participant MetadataParser
    participant GameDataParser
    
    W3GReplay->>ReplayParser: parse(buffer)
    ReplayParser->>RawParser: parse(buffer)
    RawParser-->>ReplayParser: return {header, subheader, blocks}
    
    ReplayParser->>MetadataParser: parse(blocks)
    MetadataParser-->>ReplayParser: return metadata
    
    ReplayParser->>W3GReplay: emit "basic_replay_information"
    W3GReplay->>W3GReplay: handleBasicReplayInformation()
    
    ReplayParser->>GameDataParser: parse(gameData, isPost202Format)
    
    loop For each game data block
        GameDataParser->>ReplayParser: emit "gamedatablock"
        ReplayParser->>W3GReplay: emit "gamedatablock"
        W3GReplay->>W3GReplay: processGameDataBlock()
    end
    
    GameDataParser-->>ReplayParser: parsing complete
    ReplayParser-->>W3GReplay: return result
    
    W3GReplay->>W3GReplay: generateID()
    W3GReplay->>W3GReplay: determineMatchup()
    W3GReplay->>W3GReplay: determineWinningTeam()
    W3GReplay->>W3GReplay: cleanup()
    W3GReplay->>W3GReplay: finalize()
```

Sources: [src/W3GReplay.ts:96-110](), [src/parsers/ReplayParser.ts:29-33]()

## Replay Data Structure

The final output of the parsing pipeline is a structured data object containing:

| Section | Description | Source |
|---------|-------------|--------|
| `id` | Unique replay identifier (SHA-256 hash) | [src/W3GReplay.ts:454]() |
| `gamename` | Name of the game | [src/W3GReplay.ts:455]() |
| `randomseed` | Random seed used for the game | [src/W3GReplay.ts:456]() |
| `startSpots` | Number of starting locations | [src/W3GReplay.ts:457]() |
| `observers` | List of observer player names | [src/W3GReplay.ts:458]() |
| `players` | Array of player objects with detailed statistics | [src/W3GReplay.ts:459]() |
| `matchup` | Game matchup (e.g., "HUvOR" for Human vs Orc+Random) | [src/W3GReplay.ts:460]() |
| `creator` | Map creator | [src/W3GReplay.ts:461]() |
| `type` | Game type (e.g., "1on1", "2on2") | [src/W3GReplay.ts:462]() |
| `chat` | Array of chat messages | [src/W3GReplay.ts:463]() |
| `map` | Map information (path, file, checksums) | [src/W3GReplay.ts:467-472]() |
| `version` | Game version | [src/W3GReplay.ts:473]() |
| `buildNumber` | Game build number | [src/W3GReplay.ts:474]() |
| `duration` | Game duration in milliseconds | [src/W3GReplay.ts:475]() |
| `settings` | Game settings (observers, teams, etc.) | [src/W3GReplay.ts:477]() |
| `winningTeamId` | ID of the winning team | [src/W3GReplay.ts:479]() |

Sources: [src/W3GReplay.ts:435-482]()

## Summary

The w3gjs parsing pipeline provides a comprehensive system for extracting and analyzing data from Warcraft 3 replay files. The pipeline uses a multi-stage approach:

1. Extract and decompress raw binary data
2. Parse metadata about the game and players
3. Process game events and player actions
4. Generate derived data and finalize the output

The event-driven architecture enables efficient processing and progressive data handling. The result is a rich, structured representation of the replay that can be used for analysis, statistics, and visualization.

---

# Page: Parser Components

# Parser Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/parsers/ActionParser.ts](src/parsers/ActionParser.ts)
- [src/parsers/GameDataParser.ts](src/parsers/GameDataParser.ts)
- [src/parsers/MetadataParser.ts](src/parsers/MetadataParser.ts)
- [src/parsers/ReplayParser.ts](src/parsers/ReplayParser.ts)

</details>



This page provides a detailed overview of the parser components in the w3gjs system, explaining their roles, relationships, and how they work together to extract structured data from Warcraft 3 replay files. For information about the overall parsing process flow, see [Parsing Pipeline](#2.1).

## Parser Component Hierarchy

The w3gjs parser system is structured as a collection of specialized parser components, each responsible for parsing different aspects of a Warcraft 3 replay file. These components work together in a hierarchical manner to transform the binary replay data into a structured format.

```mermaid
classDiagram
    direction TB
    
    class "StatefulBufferParser" {
        <<Base Class>>
        +initialize(buffer)
        +readUInt8()
        +readUInt16LE()
        +readUInt32LE()
        +readFloatLE()
        +readZeroTermString()
        +skip(bytes)
    }
    
    class "ReplayParser" {
        +parse(input: Buffer)
        -rawParser: RawParser
        -metadataParser: MetadataParser
        -gameDataParser: GameDataParser
    }
    
    class "RawParser" {
        +parse(input: Buffer)
        +getUncompressedData()
    }
    
    class "MetadataParser" {
        +parse(blocks: DataBlock[])
        -parsePlayerList()
        -parseSlotRecords()
        -parseReforgedPlayerMetadata()
    }
    
    class "GameDataParser" {
        +parse(data: Buffer)
        -parseBlock()
        -parseTimeslotBlock()
        -parseChatMessage()
        -parseLeaveGameBlock()
    }
    
    class "ActionParser" {
        +parse(input: Buffer)
        -parseAction(actionId)
        -readSelectionUnits()
        -readFourCC()
    }

    StatefulBufferParser <|-- MetadataParser
    StatefulBufferParser <|-- ActionParser
    ReplayParser ..> RawParser : uses
    ReplayParser ..> MetadataParser : uses
    ReplayParser ..> GameDataParser : uses
    GameDataParser ..> ActionParser : uses
```

Sources: [src/parsers/ReplayParser.ts:1-58](), [src/parsers/MetadataParser.ts:1-291](), [src/parsers/GameDataParser.ts:1-155](), [src/parsers/ActionParser.ts:1-780]()

## Core Parser Components

### StatefulBufferParser (Base Class)

This is the foundation class for most parser components. It provides methods for reading different data types from a buffer while maintaining the current position. While not shown in the provided files, this class likely includes methods for reading integers, strings, and other data types from the buffer.

### ReplayParser

The `ReplayParser` is the main coordinator for the parsing process. It orchestrates the parsing workflow by:

1. Using `RawParser` to extract header information and data blocks
2. Using `MetadataParser` to parse metadata from these blocks
3. Using `GameDataParser` to parse the game data
4. Emitting events for parsed data blocks

```typescript
// Main parsing method
async parse(input: Buffer): Promise<ParserOutput> {
    const rawParserResult = await this.rawParser.parse(input);
    const metadataParserResult = await this.metadataParser.parse(
        rawParserResult.blocks,
    );
    // ... more processing ...
}
```

Sources: [src/parsers/ReplayParser.ts:36-57]()

### RawParser

While not fully shown in the provided files, the `RawParser` handles the initial processing of the binary replay file. It:

1. Extracts the header information
2. Extracts the subheader information
3. Decompresses and extracts the raw data blocks

Sources: References in [src/parsers/ReplayParser.ts:1-4](), [src/parsers/MetadataParser.ts:1-2]()

### MetadataParser

The `MetadataParser` processes the replay metadata, extracting information about:

1. Game settings and properties
2. Map information (name, creator, checksum)
3. Player records (names, IDs)
4. Slot records (team, race, color)
5. Reforged player metadata (Battle.net tags, clans, skins)

```typescript
// Example of metadata parsing method
public async parseData(data: Buffer): Promise<ReplayMetadata> {
    this.initialize(data);
    this.skip(5);
    const playerRecords = [];
    playerRecords.push(this.parseHostRecord());
    const gameName = this.readZeroTermString("utf-8");
    // ... more parsing ...
}
```

Sources: [src/parsers/MetadataParser.ts:93-152]()

### GameDataParser

The `GameDataParser` processes the actual game data, including:

1. Timeslot blocks (containing player actions)
2. Chat messages
3. Leave game events

It uses an event-based architecture to emit parsed blocks as they're processed:

```typescript
async parse(data: Buffer, isPost202ReplayFormat: boolean = false): Promise<void> {
    this.isPost202ReplayFormat = isPost202ReplayFormat;
    this.parser.initialize(data);
    while (this.parser.offset < data.length) {
        const block = this.parseBlock();
        if (block !== null) {
            this.emit("gamedatablock", block);
        }
        await setImmediatePromise();
    }
}
```

Sources: [src/parsers/GameDataParser.ts:50-63]()

### ActionParser

The `ActionParser` is responsible for parsing player actions within command blocks. It handles a wide variety of action types, each with its own structure. Examples include:

1. Unit/building ability actions
2. Selection actions
3. Hotkey assignments and usage
4. Hero ability usage
5. Item transfers and usage

```typescript
parse(input: Buffer, post_202: boolean = false): Action[] {
    this.initialize(input);
    const actions: Action[] = [];
    while (this.getOffset() < input.length) {
        try {
            const actionId = this.readUInt8();
            const action = this.parseAction(actionId, post_202);
            if (action !== null) actions.push(action);
        } catch (ex) {
            console.error(ex);
            break;
        }
    }
    return actions;
}
```

Sources: [src/parsers/ActionParser.ts:315-329]()

## Parser Data Flow

The following diagram illustrates how data flows through the parser components:

```mermaid
flowchart TD
    subgraph "Input"
        W3GFile["W3G Replay File"]
    end
    
    subgraph "RawParser"
        ExtractHeader["Extract Header"]
        DecompressBlocks["Decompress Data Blocks"]
    end
    
    subgraph "MetadataParser"
        ParseGameInfo["Parse Game Info"]
        ParseMapInfo["Parse Map Info"]
        ParsePlayerRecords["Parse Player Records"]
        ParseSlotRecords["Parse Slot Records"]
    end
    
    subgraph "GameDataParser"
        ParseGameBlocks["Parse Game Data Blocks"]
        
        subgraph "Block Types"
            TimeslotBlocks["Timeslot Blocks"]
            ChatBlocks["Chat Message Blocks"]
            LeaveGameBlocks["Leave Game Blocks"]
        end
    end
    
    subgraph "ActionParser"
        ParseActions["Parse Player Actions"]
        
        subgraph "Action Types"
            UnitActions["Unit/Building Actions"]
            SelectionActions["Selection Actions"]
            HotkeyActions["Hotkey Actions"]
            ItemActions["Item Actions"]
            OtherActions["Other Game Actions"]
        end
    end
    
    subgraph "Output"
        StructuredData["Structured Replay Data"]
    end
    
    W3GFile --> ExtractHeader
    W3GFile --> DecompressBlocks
    
    DecompressBlocks --> ParseGameInfo
    ParseGameInfo --> ParseMapInfo
    ParseMapInfo --> ParsePlayerRecords
    ParsePlayerRecords --> ParseSlotRecords
    
    ParseSlotRecords --> ParseGameBlocks
    
    ParseGameBlocks --> TimeslotBlocks
    ParseGameBlocks --> ChatBlocks
    ParseGameBlocks --> LeaveGameBlocks
    
    TimeslotBlocks --> ParseActions
    
    ParseActions --> UnitActions
    ParseActions --> SelectionActions
    ParseActions --> HotkeyActions
    ParseActions --> ItemActions
    ParseActions --> OtherActions
    
    ParseSlotRecords --> StructuredData
    TimeslotBlocks --> StructuredData
    ChatBlocks --> StructuredData
    LeaveGameBlocks --> StructuredData
    UnitActions --> StructuredData
    SelectionActions --> StructuredData
    HotkeyActions --> StructuredData
    ItemActions --> StructuredData
    OtherActions --> StructuredData
```

Sources: [src/parsers/ReplayParser.ts:36-57](), [src/parsers/GameDataParser.ts:50-63](), [src/parsers/ActionParser.ts:315-329]()

## Parser Component Input and Output

This table summarizes what each parser component takes as input and produces as output:

| Parser Component | Input | Output |
|-----------------|-------|--------|
| RawParser | Raw `.w3g` file buffer | Header, SubHeader, decompressed data blocks |
| MetadataParser | Decompressed data blocks | Game metadata, map info, player records, slot records |
| GameDataParser | Game data buffer | Game data blocks (timeslots, chat messages, leave events) |
| ActionParser | Command block buffer | Parsed player actions |
| ReplayParser | Raw `.w3g` file buffer | Complete parsed replay data + emitted events |

Sources: [src/parsers/ReplayParser.ts:6-10](), [src/parsers/MetadataParser.ts:29-43](), [src/parsers/GameDataParser.ts:34-37](), [src/parsers/ActionParser.ts:276-311]()

## Action Types and Parsing

The `ActionParser` handles a diverse set of action types that represent different player interactions in the game. Each action is identified by a unique ID and has a specific data structure.

```mermaid
classDiagram
    direction TB
    
    class "Action" {
        <<Interface>>
        +id: number
    }
    
    class "UnitBuildingAbilityAction" {
        +id: 0x10-0x15
        +abilityFlags: number
        +orderId: number[]
        +target?: Vec2
        +object?: NetTag
    }
    
    class "SelectionAction" {
        +id: 0x16
        +selectMode: number
        +numberUnits: number
        +units: NetTag[]
    }
    
    class "HotkeyAction" {
        +id: 0x17-0x18
        +groupNumber: number
        +units?: NetTag[]
    }
    
    class "ItemAction" {
        +id: 0x19-0x1c
        +item?: NetTag
        +itemId?: number[]
    }
    
    class "ResourceAction" {
        +id: 0x51
        +slot: number
        +gold: number
        +lumber: number
    }
    
    class "ChatAction" {
        +id: 0x20
        +playerId: number
        +mode: number
        +message: string
    }

    Action <|-- UnitBuildingAbilityAction
    Action <|-- SelectionAction
    Action <|-- HotkeyAction
    Action <|-- ItemAction
    Action <|-- ResourceAction
    Action <|-- ChatAction
```

The `ActionParser` identifies the action type based on the action ID and then parses the specific data for that action type. The parsing logic for each action type is contained in the `parseAction` method.

Sources: [src/parsers/ActionParser.ts:6-312](), [src/parsers/ActionParser.ts:332-666]()

## Version Compatibility

The parsers handle different versions of the replay format, particularly to accommodate changes introduced in the Reforged version of Warcraft 3. This is achieved through:

1. Detection of the post-1.32 (patch 2.0.2) replay format
2. Adjustment of action IDs for post-2.0.2 replay files
3. Parsing of Reforged-specific metadata like Battle.net tags and skin data

```typescript
// In GameDataParser
private parseAction(actionId: number, isPost202ReplayFormat: boolean = false): Action | null {
    try {
        if (isPost202ReplayFormat && actionId > 0x77) {
            actionId++;
        }
        // parsing logic...
    }
}
```

Sources: [src/parsers/ActionParser.ts:332-336](), [src/parsers/MetadataParser.ts:172-216]()

## Event-Based Architecture

The parser system utilizes Node.js's EventEmitter for asynchronous parsing and to decouple the parsing process from data consumption. This allows clients to react to parsed data as it becomes available rather than waiting for the entire parsing process to complete.

```typescript
// In ReplayParser
constructor() {
    super();
    this.gameDataParser.on("gamedatablock", (block: GameDataBlock) =>
        this.emit("gamedatablock", block),
    );
}
```

Sources: [src/parsers/ReplayParser.ts:29-34](), [src/parsers/GameDataParser.ts:39-48]()

## Common Parsing Utilities

All parser components inherit from `StatefulBufferParser`, which provides common utilities for reading various data types from a buffer while maintaining state. These utilities include:

- Reading integers of different sizes (8-bit, 16-bit, 32-bit)
- Reading floating-point numbers
- Reading strings (zero-terminated, fixed length)
- Reading specialized game data structures (FourCC, NetTag, Vec2)

Sources: References in [src/parsers/ActionParser.ts:1](), [src/parsers/MetadataParser.ts:2](), [src/parsers/GameDataParser.ts:2]()

---

# Page: Player Data Processing

# Player Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Player.ts](src/Player.ts)
- [src/W3GReplay.ts](src/W3GReplay.ts)
- [test/schema.json](test/schema.json)

</details>



## Purpose and Scope

This document explains how the w3gjs library processes, tracks, and analyzes player data from Warcraft 3 replay files. The Player Data Processing system is responsible for monitoring all player actions, tracking unit and building construction, maintaining hero and ability information, calculating statistics such as APM (Actions Per Minute), and determining player race and behavior patterns.

For information about the parsing pipeline that feeds data to this system, see [Parsing Pipeline](#2.1). For details on how hero abilities are specifically tracked, see [Hero and Ability System](#3.2).

## Player Data Model Architecture

The Player Data Processing system revolves around the `Player` class, which serves as a data container and processor for all information related to a single player in the game. Each instance is created during replay parsing and continuously updated as game events are processed.

```mermaid
classDiagram
    W3GReplay --> "0..*" Player: creates and updates
    Player --> "0..*" HeroInfo: tracks
    
    class Player {
        +number id
        +string name
        +number teamid
        +string color
        +string race
        +string raceDetected
        +Object units
        +Object buildings
        +Object items
        +Object upgrades
        +HeroInfo[] heroes
        +Object actions
        +Object groupHotkeys
        +Object resourceTransfers
        +number apm
        +handle0x10(itemid, gametime)
        +handle0x11(itemid, gametime)
        +handle0x12(itemid, gametime)
        +handleHeroSkill(actionId, gametime)
        +handleRetraining(gametime)
        +newActionTrackingSegment()
        +detectRaceByActionId(actionId)
        +cleanup()
    }
    
    class HeroInfo {
        +number level
        +Object abilities
        +string id
        +Array retrainingHistory
        +Array abilityOrder
    }
    
    class W3GReplay {
        +Object players
        +handleActionBlock(action, player)
        +processCommandDataBlock(block)
        +handleTimeSlot(block)
    }
```

Sources: [src/Player.ts:37-392](), [src/W3GReplay.ts:70-483]()

## Player Data Flow

The Player Data Processing system follows a specific flow as replay data is parsed and analyzed. The diagram below illustrates how actions from the replay file flow through the system and update various player statistics.

```mermaid
flowchart TB
    subgraph "Input"
        ReplayFile["Replay File (.w3g)"]
    end
    
    subgraph "Parsing"
        RawParser["Raw Replay Data"]
        GameDataParser["Game Data Parser"]
        CommandBlocks["Command Blocks"]
        Actions["Player Actions"]
    end
    
    subgraph "Player Processing"
        PlayerInstance["Player Instance"]
        
        ActionHandlers["Action Handlers\nhandle0x10..0x18"]
        
        subgraph "Tracking Systems"
            UnitTracking["Unit Tracking"]
            BuildingTracking["Building Tracking"]
            ItemTracking["Item Tracking"]
            UpgradeTracking["Upgrade Tracking"]
            HeroTracking["Hero Tracking"]
            APMTracking["APM Tracking"]
            RaceDetection["Race Detection"]
            HotkeyTracking["Hotkey Tracking"]
        end
    end
    
    subgraph "Output"
        PlayerData["Processed Player Data"]
    end
    
    ReplayFile --> RawParser
    RawParser --> GameDataParser
    GameDataParser --> CommandBlocks
    CommandBlocks --> Actions
    
    Actions --> PlayerInstance
    PlayerInstance --> ActionHandlers
    
    ActionHandlers --> UnitTracking
    ActionHandlers --> BuildingTracking
    ActionHandlers --> ItemTracking
    ActionHandlers --> UpgradeTracking
    ActionHandlers --> HeroTracking
    ActionHandlers --> APMTracking
    ActionHandlers --> RaceDetection
    ActionHandlers --> HotkeyTracking
    
    UnitTracking --> PlayerData
    BuildingTracking --> PlayerData
    ItemTracking --> PlayerData
    UpgradeTracking --> PlayerData
    HeroTracking --> PlayerData
    APMTracking --> PlayerData
    RaceDetection --> PlayerData
    HotkeyTracking --> PlayerData
```

Sources: [src/W3GReplay.ts:96-140](), [src/W3GReplay.ts:210-232](), [src/W3GReplay.ts:262-283]()

## Player Instance Creation

Player instances are created early in the parsing process, during the basic replay information handling phase. The W3GReplay class is responsible for creating these instances based on slot records from the replay metadata.

```mermaid
sequenceDiagram
    participant ReplayParser
    participant W3GReplay
    participant Player
    
    ReplayParser->>W3GReplay: basic_replay_information event
    activate W3GReplay
    W3GReplay->>W3GReplay: handleBasicReplayInformation()
    
    loop For each slot in slotRecords
        alt If slot.slotStatus > 1
            W3GReplay->>Player: new Player(id, name, teamid, color, race)
            Player-->>W3GReplay: player instance
            W3GReplay->>W3GReplay: players[slot.playerId] = player
        end
    end
    deactivate W3GReplay
    
    Note over W3GReplay,Player: Players are now ready to receive action data
```

Sources: [src/W3GReplay.ts:167-209]()

## Action Processing

The Player class processes various types of player actions from the replay. Each action type is handled by specialized methods that update the relevant player statistics.

### Action Type Handlers

| Action ID | Handler Method | Purpose |
|-----------|---------------|---------|
| 0x10 | `handle0x10` | Unit/building training, hero abilities |
| 0x11 | `handle0x11` | Generic action handling |
| 0x12 | `handle0x12` | Right-click and basic actions |
| 0x13 | `handle0x13` | Item actions |
| 0x14 | `handle0x14` | Another type of ability action |
| 0x16 | `handle0x16` | Unit selection |
| 0x17 | `handleOther` | Assigning control groups |
| 0x18 | `handleOther` | Using control groups |
| 0x51 | `handle0x51` | Resource transfers |
| 0x6b | N/A | W3MMD actions (stored separately) |

Sources: [src/W3GReplay.ts:284-354](), [src/Player.ts:144-338]()

### Action Flow Example

The diagram below illustrates how a typical player action flows through the system:

```mermaid
flowchart TD
    subgraph "W3GReplay"
        GameDataBlock["processGameDataBlock()"]
        HandleTimeSlot["handleTimeSlot()"]
        ProcessCommand["processCommandDataBlock()"]
        HandleAction["handleActionBlock()"]
    end
    
    subgraph "Player"
        ActionHandler["handle0x10/11/12/etc."]
        
        subgraph "Processing Functions"
            HandleHeroSkill["handleHeroSkill()"]
            HandleStringID["handleStringencodedItemID()"]
            DetectRace["detectRaceByActionId()"]
        end
        
        subgraph "Data Stores"
            Units["units.summary & units.order"]
            Buildings["buildings.summary & buildings.order"]
            Items["items.summary & items.order"]
            Upgrades["upgrades.summary & upgrades.order"]
            Heroes["heroCollector"]
            ActionCounts["actions (counts by type)"]
        end
    end
    
    GameDataBlock --> HandleTimeSlot
    HandleTimeSlot --> ProcessCommand
    ProcessCommand --> HandleAction
    
    HandleAction --> ActionHandler
    
    ActionHandler --> HandleHeroSkill
    ActionHandler --> HandleStringID
    ActionHandler --> DetectRace
    ActionHandler --> ActionCounts
    
    HandleHeroSkill --> Heroes
    HandleStringID --> Units
    HandleStringID --> Buildings
    HandleStringID --> Items
    HandleStringID --> Upgrades
    DetectRace --> Player
```

Sources: [src/W3GReplay.ts:210-283](), [src/Player.ts:167-184](), [src/Player.ts:186-218]()

## Entity Tracking

The Player class maintains detailed tracking of all game entities produced or acquired by the player:

### Entity Tracking Structure

| Entity Type | Storage Structure | Description |
|-------------|------------------|-------------|
| Units | `units.summary` and `units.order` | Tracks the count and creation time of each unit type |
| Buildings | `buildings.summary` and `buildings.order` | Tracks the count and construction time of each building type |
| Items | `items.summary` and `items.order` | Tracks the count and acquisition time of each item type |
| Upgrades | `upgrades.summary` and `upgrades.order` | Tracks the count and research time of each upgrade type |
| Heroes | `heroes` and `heroCollector` | Tracks detailed hero information including abilities and levels |
| Actions | `actions` | Counts of different action types performed by the player |
| Hotkeys | `groupHotkeys` | Tracking of control group assignment and usage |

Sources: [src/Player.ts:37-142](), [test/schema.json:44-393]()

## Hero Tracking

Hero tracking is one of the most complex aspects of player data processing. The system records each hero's abilities as they are learned and handles special cases like hero retraining.

### Hero Data Structure

```mermaid
flowchart LR
    subgraph "Player"
        Heroes["heroes[]"]
        HeroCollector["heroCollector{}"]
    end
    
    subgraph "HeroInfo Structure"
        HeroID["id: string"]
        Level["level: number"]
        Abilities["abilities: {[key: string]: number}"]
        RetrainingHistory["retrainingHistory[]"]
        AbilityOrder["abilityOrder[]"]
    end
    
    subgraph "Ability/Retraining Entry"
        AbilityEntry["type: 'ability'\nvalue: string\ntime: number"]
        RetrainingEntry["type: 'retraining'\ntime: number"]
    end
    
    Heroes --> HeroInfo
    HeroCollector --> HeroInfo
    
    HeroInfo --> HeroID
    HeroInfo --> Level
    HeroInfo --> Abilities
    HeroInfo --> RetrainingHistory
    HeroInfo --> AbilityOrder
    
    AbilityOrder --> AbilityEntry
    AbilityOrder --> RetrainingEntry
```

Sources: [src/Player.ts:17-35](), [src/Player.ts:186-217]()

### Hero and Ability Processing

When a hero ability is detected in the replay, it is processed through the `handleHeroSkill` method. This method:

1. Creates a hero entry if one doesn't exist for that hero type
2. Adds the ability to the hero's ability order list
3. Handles any pending retraining events

At the end of processing, the `determineHeroLevelsAndHandleRetrainings` method is called to:

1. Calculate the final hero levels based on ability points spent
2. Process any retraining events to maintain accurate ability history
3. Format the hero data for final output

Sources: [src/Player.ts:186-217](), [src/Player.ts:340-356]()

## APM Calculation

Actions Per Minute (APM) is an important metric for player skill. The system tracks actions in segments and calculates the overall APM:

```mermaid
flowchart TD
    subgraph "Tracking Process"
        Action["Player Action Received"]
        IncrementCounter["Increment _currentlyTrackedAPM counter"]
        TimeSegmentCheck["Is timeSegmentTracker > playerActionTrackInterval?"]
        NewSegment["newActionTrackingSegment()"]
        ResetSegment["Reset timeSegmentTracker to 0"]
    end
    
    subgraph "APM Calculation"
        CleanupMethod["cleanup() method called"]
        SumActions["Sum all actions in actions.timed array"]
        CalculateAPM["Calculate APM = Sum / (gametime / 60)"]
        SetAPM["Set player.apm property"]
    end
    
    Action --> IncrementCounter
    TimeSegmentCheck --> |Yes| NewSegment
    NewSegment --> ResetSegment
    
    NewSegment --> ActionArray["Add current segment to actions.timed array"]
    ActionArray --> ResetCounter["Reset _currentlyTrackedAPM to 0"]
    
    CleanupMethod --> SumActions
    SumActions --> CalculateAPM
    CalculateAPM --> SetAPM
```

Sources: [src/Player.ts:144-149](), [src/Player.ts:359-368](), [src/W3GReplay.ts:213-222]()

## Race Detection

The system determines a player's race based on their in-game actions, specifically the units and buildings they produce:

```mermaid
flowchart LR
    subgraph "Action Processing"
        ActionID["Action with itemid received"]
        CheckFirstChar["Check first character of itemid.value"]
    end
    
    subgraph "Race Detection"
        FirstCharE["'e' character detected"]
        FirstCharO["'o' character detected"]
        FirstCharH["'h' character detected"]
        FirstCharU["'u' character detected"]
        
        SetNightElf["Set raceDetected = 'N'"]
        SetOrc["Set raceDetected = 'O'"]
        SetHuman["Set raceDetected = 'H'"]
        SetUndead["Set raceDetected = 'U'"]
    end
    
    ActionID --> CheckFirstChar
    
    CheckFirstChar --> |'e'| FirstCharE
    CheckFirstChar --> |'o'| FirstCharO
    CheckFirstChar --> |'h'| FirstCharH
    CheckFirstChar --> |'u'| FirstCharU
    
    FirstCharE --> SetNightElf
    FirstCharO --> SetOrc
    FirstCharH --> SetHuman
    FirstCharU --> SetUndead
```

Sources: [src/Player.ts:151-166](), [src/Player.ts:224-242]()

## Integration with the Replay System

The Player Data Processing system is integrated with the main W3GReplay class, which acts as the coordinator:

```mermaid
sequenceDiagram
    participant W3GReplay
    participant Parser as ReplayParser
    participant Player
    
    W3GReplay->>Parser: Create parser
    Parser-->>W3GReplay: Parser instance
    
    W3GReplay->>Parser: parse(buffer)
    
    Parser->>W3GReplay: basic_replay_information event
    W3GReplay->>W3GReplay: handleBasicReplayInformation()
    W3GReplay->>Player: Create Player instances
    
    Parser->>W3GReplay: gamedatablock events
    
    loop For each block
        W3GReplay->>W3GReplay: processGameDataBlock(block)
        
        alt Block type = TimeSlot (30/31)
            W3GReplay->>W3GReplay: handleTimeSlot(block)
            
            loop For each command in block
                W3GReplay->>W3GReplay: processCommandDataBlock(command)
                
                loop For each action in command
                    W3GReplay->>W3GReplay: handleActionBlock(action, player)
                    W3GReplay->>Player: Call appropriate handler method
                    Player-->>W3GReplay: Update player state
                end
            end
            
        else Block type = ChatMessage (0x20)
            W3GReplay->>W3GReplay: handleChatMessage(block)
        else Block type = LeaveGame (23)
            W3GReplay->>W3GReplay: Store leave event
        end
    end
    
    W3GReplay->>W3GReplay: cleanup()
    W3GReplay->>Player: cleanup()
    Player->>Player: determineHeroLevelsAndHandleRetrainings()
    Player->>Player: Calculate final APM
    
    W3GReplay->>W3GReplay: finalize()
```

Sources: [src/W3GReplay.ts:96-111](), [src/W3GReplay.ts:113-140](), [src/W3GReplay.ts:400-419]()

## Data Export Format

When a replay is fully processed, player data is exported in a structured format. The Player class implements a `toJSON` method that returns a subset of its properties:

```mermaid
flowchart LR
    subgraph "Player Instance"
        PlayerData["Full Player Data"]
    end
    
    subgraph "toJSON Method"
        FilterProperties["Select specific properties"]
    end
    
    subgraph "Output JSON Properties"
        Actions["actions"]
        GroupHotkeys["groupHotkeys"]
        Buildings["buildings"]
        Items["items"]
        Units["units"]
        Upgrades["upgrades"]
        Color["color"]
        Heroes["heroes"]
        Name["name"]
        Race["race"]
        RaceDetected["raceDetected"]
        TeamId["teamid"]
        APM["apm"]
        ID["id"]
        ResourceTransfers["resourceTransfers"]
    end
    
    PlayerData --> FilterProperties
    
    FilterProperties --> Actions
    FilterProperties --> GroupHotkeys
    FilterProperties --> Buildings
    FilterProperties --> Items
    FilterProperties --> Units
    FilterProperties --> Upgrades
    FilterProperties --> Color
    FilterProperties --> Heroes
    FilterProperties --> Name
    FilterProperties --> Race
    FilterProperties --> RaceDetected
    FilterProperties --> TeamId
    FilterProperties --> APM
    FilterProperties --> ID
    FilterProperties --> ResourceTransfers
```

Sources: [src/Player.ts:371-389](), [test/schema.json:41-394]()

## Key Challenges and Special Cases

The Player Data Processing system handles several special cases and challenges:

1. **Hero Retraining**: When a player uses a Tome of Retraining, the system must maintain the history of previous ability choices while tracking new ones.

2. **Race Detection**: The player's race might be different from what's specified in the replay header, as players can use the "Random" option for race selection.

3. **Action Deduplication**: Some actions like unit selection generate multiple events in the replay but should only count once for APM calculations.

4. **Observer Detection**: The system needs to identify observer players who should not be included in game statistics.

Sources: [src/Player.ts:186-222](), [src/W3GReplay.ts:357-362](), [src/Player.ts:297-302]()

## Summary

The Player Data Processing system is a central component of the w3gjs library, responsible for tracking and analyzing all aspects of player behavior in Warcraft 3 replays. It maintains detailed information about units, buildings, heroes, abilities, and player actions, calculating important metrics like APM and determining the player's actual race based on their in-game actions.

The system interfaces with the broader replay parsing pipeline through the W3GReplay class, which creates Player instances and feeds them actions from the parsed replay data. The processed player data forms a significant portion of the library's output, providing valuable insights for replay analysis and statistics.

---

# Page: Action Tracking

# Action Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Player.ts](src/Player.ts)
- [src/parsers/ActionParser.ts](src/parsers/ActionParser.ts)
- [test/schema.json](test/schema.json)

</details>



This document details the action tracking system within the w3gjs library, which processes and analyzes player actions from Warcraft 3 replay files. The action tracking system is responsible for identifying, categorizing, and counting different types of player actions, calculating APM (Actions Per Minute), and tracking hotkey usage patterns. This information is essential for player performance analysis and forms the basis for many statistical insights derived from replay files.

For information about the Hero and Ability tracking system, which builds upon action data, see [Hero and Ability System](#3.2).

## Overview of the Action Tracking System

The action tracking system processes raw action data from parsed replay files and maintains detailed statistics about player behavior. Actions in Warcraft 3 include selections, commands, building placement, unit training, ability usage, and more.

```mermaid
flowchart TD
    subgraph "Action Processing Pipeline"
        ActionParser["ActionParser.parse()"] --> |Binary Action Data| ParsedActions["Parsed Action Objects"]
        ParsedActions --> |Feed into| PlayerObject["Player Instance"]
        
        PlayerObject --> |Process by Action Type| ActionHandlers["Action Handler Methods"]
        
        ActionHandlers --> ActionCounters["Action Counters"]
        ActionHandlers --> APMCalculation["APM Calculation"]
        ActionHandlers --> HotkeyTracking["Hotkey Usage Tracking"]
        ActionHandlers --> RaceDetection["Race Detection"]
        ActionHandlers --> EntityTracking["Unit/Building/Item Tracking"]
        ActionHandlers --> HeroTracking["Hero Ability Tracking"]
    end
```

Sources: [src/parsers/ActionParser.ts:314-330](), [src/Player.ts:37-143]()

## Action Types and Classification

Warcraft 3 replay files contain various action types encoded as binary data. The parser identifies these actions by their ID codes and converts them into structured data objects. The primary action categories tracked include:

```mermaid
classDiagram
    class Action {
        <<union type>>
    }
    
    Action <|-- BasicActions
    Action <|-- SelectionActions
    Action <|-- BuildingActions
    Action <|-- HotkeyActions
    Action <|-- ItemActions
    Action <|-- HeroActions
    Action <|-- ResourceActions
    Action <|-- MiscActions
    
    class BasicActions {
        "Right-click (0x03)"
        "Basic commands (<=0x19)"
    }
    
    class SelectionActions {
        "Change Selection (0x16)"
        "Select Subgroup (0x19)"
        "Select Unit (0x1b)"
    }
    
    class BuildingActions {
        "Build/Train/Research (0x10)"
        "Cancel Construction (0x1e/0x1f)"
    }
    
    class HotkeyActions {
        "Assign Group (0x17)"
        "Select Group (0x18)"
    }
    
    class ItemActions {
        "Use Item (0x13)"
        "Drop Item"
        "Give Item"
    }
    
    class HeroActions {
        "Learn Skill (0x66)"
        "Hero Revival"
    }
    
    class ResourceActions {
        "Transfer Resources (0x51)"
    }
    
    class MiscActions {
        "ESC Pressed (0x61)"
        "Enter Submenu (0x67)"
    }
```

Sources: [src/parsers/ActionParser.ts:276-312]()

Each action type has a specific structure in the code. For example, a unit ability action (0x10) includes fields for ability flags and order IDs, while selection actions (0x16) contain information about the units being selected.

## Action Collection Process

The action tracking process involves these primary steps:

1. **Binary Data Parsing**: The `ActionParser` class parses raw binary data from replay blocks into action objects
2. **Action Dispatching**: Action objects are dispatched to appropriate handler methods in the `Player` class
3. **Counter Incrementing**: Action counters are updated based on the action type
4. **APM Tracking**: Each countable action increments the current APM counter
5. **Special Handling**: Some actions trigger additional processing (e.g., hero abilities, unit training)

```mermaid
sequenceDiagram
    participant RP as "ReplayParser"
    participant AP as "ActionParser"
    participant P as "Player"
    
    RP->>AP: parse(binaryActionBlock)
    AP->>RP: return action objects
    
    loop For each action
        RP->>P: handleAction(action, gameTime)
        
        alt Action is 0x10 (Build/Train)
            P->>P: handle0x10(itemid, gametime)
            P->>P: handleStringencodedItemID(actionId, gametime)
            P->>P: detectRaceByActionId(actionId)
            P->>P: increment _currentlyTrackedAPM
        else Action is 0x16 (Selection)
            P->>P: handle0x16(selectMode, isAPM)
            P->>P: increment actions.select
            P->>P: increment _currentlyTrackedAPM
        else Action is 0x17 (Assign Hotkey)
            P->>P: handleOther(action)
            P->>P: increment actions.assigngroup
            P->>P: increment _currentlyTrackedAPM
            P->>P: increment groupHotkeys[key].assigned
        else Action is 0x18 (Use Hotkey)
            P->>P: handleOther(action)
            P->>P: increment actions.selecthotkey
            P->>P: increment _currentlyTrackedAPM
            P->>P: increment groupHotkeys[key].used
        end
    end
    
    RP->>P: newActionTrackingSegment()
```

Sources: [src/Player.ts:144-338](), [src/parsers/ActionParser.ts:315-329]()

## Action Counters and Statistics

The system maintains detailed counters for different types of actions. These are stored in the `actions` object within each `Player` instance:

| Action Type | Counter Property | Description |
|-------------|------------------|-------------|
| Right-click | `rightclick` | Simple movement and basic commands |
| Basic | `basic` | Basic game commands |
| Build/Train | `buildtrain` | Building construction and unit training |
| Ability | `ability` | Use of unit or hero abilities |
| Item | `item` | Using items |
| Select | `select` | Selecting units |
| Remove unit | `removeunit` | Removing units from selection or groups |
| Subgroup | `subgroup` | Selecting a subgroup of units |
| Select hotkey | `selecthotkey` | Using control groups |
| Assign group | `assigngroup` | Creating control groups |
| ESC | `esc` | Pressing the ESC key |
| Timed | `timed` | Array of APM values per time interval |

Sources: [src/Player.ts:64-77]()

## APM Calculation

Actions Per Minute (APM) is a critical metric for player performance. The system tracks APM in two ways:

1. **Real-time Tracking**: The `_currentlyTrackedAPM` property counts actions within the current time interval
2. **Interval-based Recording**: The `newActionTrackingSegment()` method calculates and records APM for each time interval

The final APM value is calculated during the `cleanup()` method by averaging the timed APM values over the total game duration.

```mermaid
flowchart LR
    subgraph "APM Tracking System"
        direction TB
        Action["Player Action"] --> |"Increment counter"| CurrentAPM["_currentlyTrackedAPM"]
        
        IntervalTimer["Time Interval\n(default: 60s)"] --> |"Trigger"| RecordAPM["newActionTrackingSegment()"]
        
        CurrentAPM --> |"Calculate for interval"| RecordAPM
        RecordAPM --> |"Store"| TimedAPM["actions.timed[]"]
        RecordAPM --> |"Reset"| CurrentAPM
        
        GameEnd["End of Game"] --> |"Trigger"| CleanupMethod["cleanup()"]
        TimedAPM --> |"Average values"| CleanupMethod
        GameDuration["Total Game Duration"] --> CleanupMethod
        CleanupMethod --> |"Calculate"| FinalAPM["player.apm"]
    end
```

Sources: [src/Player.ts:144-149](), [src/Player.ts:359-367]()

## Hotkey Usage Analysis

The system tracks control group (hotkey) assignments and usage for each player. This data provides insights into a player's micro-management style and efficiency:

```typescript
groupHotkeys: {
  [key: number]: { assigned: number; used: number };
}
```

For each numeric key (0-9), the system maintains:
- **assigned**: Number of times the key was assigned to a group of units
- **used**: Number of times the key was used to select a group

This information is particularly valuable for analyzing player efficiency and comparing play styles.

Sources: [src/Player.ts:78-135](), [src/Player.ts:312-322]()

## Race Detection

The action tracking system also plays a key role in race detection. Since some replay files may not explicitly identify a player's race, the system analyzes action IDs to infer the race:

```mermaid
flowchart TD
    ActionID["Action ID"] --> RaceDetection["detectRaceByActionId()"]
    
    RaceDetection --> |"First letter 'e'"| NightElf["Night Elf (N)"]
    RaceDetection --> |"First letter 'o'"| Orc["Orc (O)"]
    RaceDetection --> |"First letter 'h'"| Human["Human (H)"]
    RaceDetection --> |"First letter 'u'"| Undead["Undead (U)"]
```

This detection occurs when processing actions like building construction and unit training, which have race-specific IDs.

Sources: [src/Player.ts:151-166]()

## Integration with Other Tracking Systems

The action tracking system integrates with several other tracking systems within the Player class:

1. **Unit/Building Tracking**: When certain actions are detected (e.g., training a unit), they're added to the unit/building tracking system
2. **Hero Ability Tracking**: Hero ability actions trigger updates to the hero tracking system
3. **Resource Transfer Tracking**: Resource transfers between players are recorded with timestamps

These connections ensure that the parser maintains a comprehensive picture of player activities throughout the game.

```mermaid
flowchart TD
    subgraph "Player Processing System"
        ActionTracking["Action Tracking"]
        
        ActionTracking -->|"Unit Actions"| UnitTracking["Unit Tracking\n(units.summary/order)"]
        ActionTracking -->|"Building Actions"| BuildingTracking["Building Tracking\n(buildings.summary/order)"]
        ActionTracking -->|"Research Actions"| UpgradeTracking["Upgrade Tracking\n(upgrades.summary/order)"]
        ActionTracking -->|"Item Actions"| ItemTracking["Item Tracking\n(items.summary/order)"]
        ActionTracking -->|"Hero Skill Actions"| HeroTracking["Hero Tracking\n(heroes[])"]
        ActionTracking -->|"Resource Transfers"| ResourceTracking["Resource Transfer Tracking\n(resourceTransfers[])"]
        ActionTracking -->|"Hotkey Actions"| HotkeyTracking["Hotkey Usage Tracking\n(groupHotkeys{})"]
    end
```

Sources: [src/Player.ts:167-183](), [src/Player.ts:186-222](), [src/Player.ts:297-338]()

## Final Output

After processing all actions, the system produces a structured player object that includes comprehensive action statistics. This data is part of the final replay analysis output and can be used for player performance analysis, skill assessment, and gameplay style characterization.

Key components of the action tracking output include:
- Detailed action counts by category
- Overall and interval-based APM metrics
- Hotkey usage patterns
- Race detection results

Sources: [src/Player.ts:371-389](), [test/schema.json:137-393]()

---

# Page: Hero and Ability System

# Hero and Ability System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Player.ts](src/Player.ts)
- [src/detectRetraining.ts](src/detectRetraining.ts)
- [src/inferHeroAbilityLevelsFromAbilityOrder.ts](src/inferHeroAbilityLevelsFromAbilityOrder.ts)
- [test/getRetrainingIndex.test.ts](test/getRetrainingIndex.test.ts)
- [test/inferHeroAbilityLevelsFromAbilityOrder.test.ts](test/inferHeroAbilityLevelsFromAbilityOrder.test.ts)
- [test/replays/132/706266088.w3g](test/replays/132/706266088.w3g)
- [test/replays/200/retrainingissues.w3g](test/replays/200/retrainingissues.w3g)
- [test/schema.json](test/schema.json)

</details>



This document details the Hero and Ability System within the w3gjs Warcraft 3 replay parser, which tracks hero units, their learned abilities, ability levels, and retraining events. The system provides detailed information about hero progression throughout a game replay, including the order in which abilities were learned and when Tomes of Retraining were used.

For information about the general player data processing, see [Player Data Processing](#3).

## System Overview

The Hero and Ability System maintains a record of each player's heroes, tracking ability learning progress and retraining events. This tracking is crucial for analyzing player strategies and skill development in competitive replay analysis.

```mermaid
flowchart TD
    subgraph "Hero and Ability System"
        Player["Player Class"] --> HeroCollector["heroCollector"]
        HeroCollector --> HeroInfo["HeroInfo Object"]
        HeroInfo --> AbilityOrder["abilityOrder Array"]
        HeroInfo --> AbilityLevels["abilities Object"]
        HeroInfo --> RetrainingHistory["retrainingHistory Array"]
        
        ActionParser["Action Parser"] --> |"Hero Skills"| HandleHeroSkill["handleHeroSkill()"]
        HandleHeroSkill --> |"Records"| AbilityOrder
        
        ItemHandler["Item Handler"] --> |"Tome of Retraining"| HandleRetraining["handleRetraining()"]
        HandleRetraining --> |"Timestamp"| LastRetrainingTime["_lastRetrainingTime"]
        
        Cleanup["cleanup()"] --> DetermineHeroLevels["determineHeroLevelsAndHandleRetrainings()"]
        DetermineHeroLevels --> InferLevels["inferHeroAbilityLevelsFromAbilityOrder()"]
        InferLevels --> AbilityLevels
        InferLevels --> RetrainingHistory
    end
```

Sources: [src/Player.ts:28-35](), [src/Player.ts:186-222](), [src/Player.ts:340-357]()

## Data Structures

The system uses several key data structures to track hero abilities:

### Hero Information Structure

```mermaid
classDiagram
    class HeroInfo {
        +number level
        +Object abilities
        +number order
        +string id
        +Array retrainingHistory
        +Array abilityOrder
    }
    
    class Ability {
        +string type = "ability"
        +number time
        +string value
    }
    
    class Retraining {
        +string type = "retraining"
        +number time
    }
    
    HeroInfo --> "many" Ability: contains
    HeroInfo --> "many" Retraining: contains
    HeroInfo --> "many" RetrainingHistoryEntry: contains
    
    class RetrainingHistoryEntry {
        +number time
        +Object abilities
    }
```

Sources: [src/Player.ts:17-35]()

### Key Structure Components

The hero tracking system uses several interfaces to store hero ability data:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `HeroInfo` | Main hero data container | `level`, `abilities`, `id`, `abilityOrder`, `retrainingHistory` |
| `Ability` | Records when an ability is learned | `type`, `time`, `value` |
| `Retraining` | Records when a Tome of Retraining is used | `type`, `time` |

Within the Player class, heroes are tracked in two forms:
1. `heroes`: The final processed array of hero information
2. `heroCollector`: A temporary object that collects hero data during parsing

Sources: [src/Player.ts:17-35](), [src/Player.ts:61-62](), [src/Player.ts:106-107]()

## Ability Tracking Process

The system tracks hero abilities and retraining through a multi-stage process:

```mermaid
sequenceDiagram
    participant AP as ActionParser
    participant P as Player
    participant HC as heroCollector
    participant RT as Retraining Tracker
    participant HD as Hero Determiner
    
    AP->>P: Action with Hero Ability ID
    P->>HC: handleHeroSkill(abilityId, time)
    Note over HC: Create hero entry if not exists
    HC->>HC: Add ability to abilityOrder[]
    
    AP->>P: Action with Tome of Retraining
    P->>RT: handleRetraining(time)
    RT->>RT: Store _lastRetrainingTime
    
    Note over P: During cleanup phase
    P->>HD: determineHeroLevelsAndHandleRetrainings()
    HD->>HD: Process each hero in heroCollector
    HD->>HD: inferHeroAbilityLevelsFromAbilityOrder()
    HD->>P: Update final heroes array
```

Sources: [src/Player.ts:186-222](), [src/Player.ts:340-357]()

### Handling Hero Abilities

When a hero ability action is detected in a replay, the system:

1. Identifies the hero the ability belongs to using the `abilityToHero` mapping
2. Creates a new hero entry if this is the first ability for this hero
3. Records the ability in the hero's `abilityOrder` array
4. Checks if a retraining event should be inserted before this ability

```javascript
// Example of how ability actions are handled
this.heroCollector[heroId].abilityOrder.push({
  type: "ability",
  time: gametime,
  value: actionId,
});
```

Sources: [src/Player.ts:186-218]()

### Retraining Detection

The system identifies hero retraining events through two mechanisms:

1. **Direct Detection**: When a Tome of Retraining item is purchased, the `handleRetraining` method is called, storing the timestamp in `_lastRetrainingTime`.

2. **Inferential Detection**: The `getRetrainingIndex` function in `detectRetraining.ts` analyzes ability learning patterns to determine if and where a retraining event occurred.

```mermaid
flowchart TD
    Start["Detect Retraining"] --> Check1{"abilityOrder.length < 3?"}
    Check1 -->|"Yes"| ReturnFalse1["Return -1 (no retraining)"]
    Check1 -->|"No"| InitVars["Initialize tracking variables"]
    
    InitVars --> LoopAbilities["Loop through ability sequence"]
    LoopAbilities --> TimeCheck{"Is time between\nconsecutive abilities < 60s?"}
    
    TimeCheck -->|"Yes"| IncCount["Increment abilities\nlearned in time range"]
    TimeCheck -->|"No"| ResetCount["Reset count\nUpdate candidate ability"]
    
    IncCount --> CheckDetection{"Count = 2 AND\ntime since tome purchase < 60s?"}
    ResetCount --> LoopAbilities
    
    CheckDetection -->|"Yes"| ReturnIndex["Return index\n(retraining detected)"]
    CheckDetection -->|"No"| LoopAbilities
    
    LoopAbilities -->|"End of loop"| ReturnFalse2["Return -1\n(no retraining)"]
```

Sources: [src/detectRetraining.ts:5-37]()

The retraining detection algorithm uses a time window of 60 seconds (`RETRAINING_DETECTION_TIME_RANGE`) to identify suspicious patterns of ability learning that indicate a retraining event:

1. It looks for sequences where multiple abilities are learned in quick succession
2. It checks if these sequences occur shortly after a Tome of Retraining was purchased
3. If both conditions are met, it inserts a retraining event at the appropriate position

Sources: [src/detectRetraining.ts:3](), [src/Player.ts:205-217]()

### Determining Final Hero Ability Levels

At the end of replay processing, the `determineHeroLevelsAndHandleRetrainings` method is called, which:

1. For each hero in `heroCollector`, calls `inferHeroAbilityLevelsFromAbilityOrder`
2. Calculates the final ability levels
3. Builds the retraining history
4. Calculates the hero's total level
5. Updates the final `heroes` array

This process converts the chronological ability learning sequence into structured hero data with final ability levels and retraining history.

Sources: [src/Player.ts:340-357](), [src/inferHeroAbilityLevelsFromAbilityOrder.ts:34-58]()

## Special Ability Handling

The system implements special handling for certain types of abilities:

### Ultimate Ability Detection

Ultimate abilities can only be trained to level 1 in Warcraft 3. The system maintains a set of known ultimate ability IDs and applies special rules to prevent counting multiple instances of the same ultimate:

```javascript
if (ultimates.has(ability.value) && abilities[ability.value] === 1) {
  continue;
}
```

This ensures that if a player repeatedly attempts to use an ultimate ability that is already at level 1, these actions are not counted as additional levels.

Sources: [src/inferHeroAbilityLevelsFromAbilityOrder.ts:3-30](), [src/inferHeroAbilityLevelsFromAbilityOrder.ts:44-46]()

## Integration with Player Class

The Hero and Ability System is tightly integrated with the Player class, which serves as the main container for all player-related data:

```mermaid
flowchart TB
    subgraph "Player Class"
        direction TB
        Player["Player"] --> Units["units tracking"]
        Player --> Buildings["buildings tracking"]
        Player --> Items["items tracking"]
        Player --> Heroes["heroes tracking"]
        Player --> Actions["actions tracking"]
        
        Heroes --> Collector["heroCollector object"]
        Heroes --> FinalHeroes["heroes array"]
        
        Collector --> |"During cleanup"| FinalHeroes
    end
    
    subgraph "External Components"
        direction TB
        GameDataParser["GameDataParser"] --> |"Actions"| Player
        Player --> |"JSON output"| W3GReplay["W3GReplay"]
    end
```

Sources: [src/Player.ts:37-389]()

## Example Output Format

The final hero data in the parsed replay appears as follows:

```json
"heroes": [
  {
    "id": "Hamg",           // Hero ID (Archmage)
    "level": 6,             // Total hero level
    "abilities": {          // Final ability levels
      "AHbz": 3,            // Blizzard - Level 3
      "AHab": 2,            // Brilliance Aura - Level 2 
      "AHmt": 1             // Mass Teleport - Level 1 (Ultimate)
    },
    "retrainingHistory": [  // Previous ability configurations
      {
        "time": 1399843,    // Time when retraining occurred
        "abilities": {      // Abilities before retraining
          "AHwe": 3,        // Water Elemental - Level 3
          "AHab": 2,        // Brilliance Aura - Level 2
          "AHmt": 1         // Mass Teleport - Level 1
        }
      }
    ]
  }
]
```

Sources: [test/schema.json:98-135](), [test/inferHeroAbilityLevelsFromAbilityOrder.test.ts:113-196]()

## Usage in Replay Analysis

This system allows replay analysts to:

1. Determine which abilities players prioritized
2. Track how hero builds evolved during a game
3. Identify when players used Tomes of Retraining to change their strategy
4. Calculate the timing of key abilities like ultimates

The information is valuable for understanding player skill, strategic adaptability, and meta-game trends.

Sources: [src/Player.ts:371-387]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/output.json](examples/output.json)
- [src/types.ts](src/types.ts)
- [test/replays/130/__snapshots__/replays.test.ts.snap](test/replays/130/__snapshots__/replays.test.ts.snap)
- [test/replays/132/__snapshots__/replays.test.ts.snap](test/replays/132/__snapshots__/replays.test.ts.snap)

</details>



This document provides a comprehensive overview of the core data structures used in the w3gjs Warcraft 3 replay parser. These structures form the foundation for representing parsed replay data, including player information, actions, game entities, and match statistics. For information about the parsing process itself, see [Parsing Pipeline](#2.1).

## Core Types and Enumerations

The system defines several fundamental types and enumerations that are used throughout the codebase:

### Race Enumeration

```typescript
enum Race {
  Human = "H",
  NightElf = "N",
  Orc = "O",
  Undead = "U",
  Random = "R",
}
```

### Item ID Types

Items in Warcraft 3 can be identified in two different formats, represented by a union type:

```typescript
type ItemID = AlphaNumericItemId | StringEncodedItemId;

interface AlphaNumericItemId {
  type: "alphanumeric";
  value: number[];
}

interface StringEncodedItemId {
  type: "stringencoded";
  value: string;
}
```

Sources: [src/types.ts:4-22]()

## Data Structure Hierarchy

The following diagram illustrates the hierarchical organization of the primary data structures in the w3gjs system:

```mermaid
classDiagram
  class "ParserOutput" {
    id: string
    gamename: string
    randomseed: number
    startSpots: number
    observers: string[]
    players: Player[]
    matchup: string
    creator: string
    type: string
    chat: ChatMessage[]
    map: MapInfo
    buildNumber: number
    version: string
    duration: number
    settings: GameSettings
    winningTeamId: number
  }

  class "Player" {
    id: number
    name: string
    race: Race
    raceDetected: Race
    teamid: number
    color: string
    apm: number
    actions: ActionCount
    units: EntityData
    buildings: EntityData
    items: EntityData
    upgrades: EntityData
    heroes: Hero[]
    groupHotkeys: HotkeyData
    resourceTransfers: ResourceTransfer[]
  }

  class "EntityData" {
    summary: Record~string,number~
    order: EntityOrder[]
  }

  class "EntityOrder" {
    id: string
    ms: number
  }

  class "Hero" {
    id: string
    level: number
    abilities: Record~string,number~
    abilityOrder: AbilityEvent[]
    retrainingHistory: RetrainingEvent[]
  }

  class "GameSettings" {
    observerMode: ObserverMode
    fixedTeams: boolean
    fullSharedUnitControl: boolean
    alwaysVisible: boolean
    hideTerrain: boolean
    mapExplored: boolean
    teamsTogether: boolean
    randomHero: boolean
    randomRaces: boolean
    speed: number
  }

  "ParserOutput" --> "Player" : contains[]
  "ParserOutput" --> "GameSettings" : contains
  "Player" --> "EntityData" : units/buildings/items/upgrades
  "Player" --> "Hero" : contains[]
  "EntityData" --> "EntityOrder" : contains[]
```

Sources: [src/types.ts:23-61](), [examples/output.json]()

## Parser Output Structure

The main result of the parsing process is a `ParserOutput` object, which contains all information extracted from a replay file. This structure is defined in the `ParserOutput` interface:

```typescript
export interface ParserOutput {
  id: string;                   // Unique replay identifier
  gamename: string;             // Game name
  randomseed: number;           // Random seed used for the game
  startSpots: number;           // Number of starting spots on the map
  observers: string[];          // List of observer names
  players: Player[];            // Array of player data
  matchup: string;              // Game matchup (e.g., "HUvNE")
  creator: string;              // Replay creator
  type: string;                 // Game type (e.g., "1on1", "2on2")
  chat: ChatMessage[];          // Array of chat messages
  apm: {
    trackingInterval: number;   // Interval for APM tracking (ms)
  };
  map: {                        // Map information
    path: string;               // Full map path
    file: string;               // Map filename
    checksum: string;           // Map checksum
    checksumSha1: string;       // SHA-1 checksum
  };
  buildNumber: number;          // Game build number
  version: string;              // Game version
  duration: number;             // Game duration in milliseconds
  expansion: boolean;           // Whether the game is from the expansion
  parseTime: number;            // Time taken to parse the replay (ms)
  winningTeamId: number;        // ID of the winning team (-1 if unknown)
  settings: {                   // Game settings
    observerMode: ObserverMode; // Observer mode setting
    fixedTeams: boolean;        // Whether teams are fixed
    fullSharedUnitControl: boolean; // Full shared unit control
    alwaysVisible: boolean;     // Map always visible
    hideTerrain: boolean;       // Hidden terrain
    mapExplored: boolean;       // Map explored
    teamsTogether: boolean;     // Teams together
    randomHero: boolean;        // Random hero
    randomRaces: boolean;       // Random races
    speed: number;              // Game speed
  };
}
```

Here's an example of what a parsed replay looks like:

```json
{
  "id": "d1d3fe001da1f103866ed0730d7a8095d8db5f0fe960ad16d1a39c3e45d6e7e5",
  "gamename": "Laddergame",
  "randomseed": 523333786,
  "startSpots": 4,
  "observers": [],
  "players": [...],  // Array of player objects
  "matchup": "HUvHU",
  "creator": "psl.tft.nl-0",
  "type": "2on2",
  "chat": [...],     // Array of chat messages
  "apm": {
    "trackingInterval": 60000
  },
  "map": {
    "path": "Maps\\w3arena\\w3arena__maelstrom__v2.w3x",
    "file": "w3arena__maelstrom__v2.w3x",
    "checksum": "b4230d1e",
    "checksumSha1": "1f75e2a24fd995a6d7b123bb44d8afae7b5c6222"
  },
  "version": "1.26",
  "buildNumber": 6059,
  "duration": 193850,
  "expansion": true,
  "settings": {
    "referees": false,
    "observerMode": "NONE",
    "fixedTeams": true,
    "fullSharedUnitControl": false,
    "alwaysVisible": false,
    "hideTerrain": false,
    "mapExplored": false,
    "teamsTogether": true,
    "randomHero": false,
    "randomRaces": false,
    "speed": 2
  },
  "parseTime": 148,
  "winningTeamId": -1
}
```

Sources: [src/types.ts:23-61](), [examples/output.json:1-1057]()

## Player Data Structure

The `Player` class stores all information related to a single player in the game. This includes their general information, actions, units, buildings, items, upgrades, and heroes.

```mermaid
classDiagram
  class "Player" {
    id: number
    name: string
    race: Race
    raceDetected: Race
    teamid: number
    color: string
    apm: number
  }

  class "ActionCount" {
    timed: number[]
    assigngroup: number
    rightclick: number
    basic: number
    buildtrain: number
    ability: number
    item: number
    select: number
    removeunit: number
    subgroup: number
    selecthotkey: number
    esc: number
  }

  class "GroupHotkeys" {
    [0-9]: HotkeyData
  }

  class "HotkeyData" {
    assigned: number
    used: number
  }

  class "EntityTracking" {
    summary: Object
    order: EntityOrder[]
  }

  class "ResourceTransfer" {
    gold: number
    lumber: number
    msElapsed: number
    playerId: number
    playerName: string
    slot: number
  }

  "Player" --> "ActionCount" : actions
  "Player" --> "GroupHotkeys" : groupHotkeys
  "Player" --> "EntityTracking" : units
  "Player" --> "EntityTracking" : buildings
  "Player" --> "EntityTracking" : items
  "Player" --> "EntityTracking" : upgrades
  "Player" --> "ResourceTransfer" : resourceTransfers[]
```

Here's an example snippet of a player object from a parsed replay:

```json
{
  "actions": {
    "timed": [216, 338, 259, 42],
    "assigngroup": 14,
    "rightclick": 85,
    "basic": 13,
    "buildtrain": 13,
    "ability": 1,
    "item": 0,
    "select": 58,
    "removeunit": 0,
    "subgroup": 0,
    "selecthotkey": 656,
    "esc": 0
  },
  "groupHotkeys": {
    "0": { "assigned": 0, "used": 0 },
    "1": { "assigned": 4, "used": 62 },
    // ... other hotkeys
  },
  "buildings": {
    "summary": {
      "ugrv": 1,
      "usep": 1,
      "uaod": 1,
      "uzig": 2,
      "utom": 1
    },
    "order": [
      { "id": "ugrv", "ms": 13850 },
      { "id": "usep", "ms": 22100 },
      // ... other buildings
    ]
  },
  "items": {
    "summary": { "rnec": 1 },
    "order": [
      { "id": "rnec", "ms": 169700 }
    ]
  },
  "units": {
    "summary": {
      "uaco": 2,
      "ugho": 1,
      "ucry": 5
    },
    "order": [
      { "id": "uaco", "ms": 4125 },
      // ... other units
    ]
  },
  "color": "#ff0303",
  "heroes": [
    {
      "level": 1,
      "abilities": { "AUdc": 1 },
      "id": "Udea",
      "abilityOrder": [
        { "type": "ability", "time": 169250, "value": "AUdc" }
      ],
      "retrainingHistory": []
    }
  ],
  "name": "Numedynumnum",
  "race": "U",
  "raceDetected": "U",
  "teamid": 0,
  "apm": 265,
  "id": 2,
  "resourceTransfers": []
}
```

Sources: [examples/output.json:7-181](), [test/replays/130/__snapshots__/replays.test.ts.snap:4-598]()

## Entity Tracking Structures

The system uses consistent structures for tracking different types of game entities:

### Entity Summary and Order

All game entities (units, buildings, items, upgrades) use the same tracking pattern:

1. **Summary** - Counts of each entity type using a record/object
2. **Order** - Chronological list of when entities were created or acquired

```typescript
// Example structure for Buildings
buildings: {
  summary: {
    "halt": 1,  // 1 Human Altar
    "hbar": 1,  // 1 Human Barracks
    "hhou": 3   // 3 Human Farms
  },
  order: [
    { id: "halt", ms: 6800 },  // Human Altar at 6.8 seconds
    { id: "hhou", ms: 21950 }, // Human Farm at 21.95 seconds
    { id: "hbar", ms: 23450 }  // Human Barracks at 23.45 seconds
  ]
}
```

Sources: [examples/output.json:65-97](), [test/replays/130/__snapshots__/replays.test.ts.snap:40-135]()

## Hero and Ability Structure

Heroes have a specialized data structure to track their levels, abilities, and retraining history:

```mermaid
classDiagram
  class "Hero" {
    id: string
    level: number
    abilities: Record~string,number~
    abilityOrder: AbilityEvent[]
    retrainingHistory: RetrainingEvent[]
  }

  class "AbilityEvent" {
    time: number
    type: string
    value: string
  }

  class "RetrainingEvent" {
    time: number
    before: Record~string,number~
    after: Record~string,number~
  }

  "Hero" --> "AbilityEvent" : contains[]
  "Hero" --> "RetrainingEvent" : contains[]
```

Example hero structure from a replay:

```json
{
  "level": 4,
  "abilities": {
    "AHad": 2,
    "AHhb": 2
  },
  "id": "Hpal",
  "abilityOrder": [
    {
      "time": 166550,
      "type": "ability",
      "value": "AHhb"
    },
    {
      "time": 226152,
      "type": "ability",
      "value": "AHad"
    },
    {
      "time": 298939,
      "type": "ability",
      "value": "AHhb"
    },
    {
      "time": 592029,
      "type": "ability",
      "value": "AHad"
    }
  ],
  "retrainingHistory": []
}
```

Sources: [test/replays/130/__snapshots__/replays.test.ts.snap:179-236](), [test/replays/132/__snapshots__/replays.test.ts.snap:2217-2242]()

## Action Tracking Structure

The system tracks various types of player actions throughout the game, storing both cumulative counts and a time series:

```mermaid
graph TD
    subgraph "Actions Structure"
        A["actions"] --> B1["timed: number[]"]
        A --> B2["ability: number"]
        A --> B3["assigngroup: number"]
        A --> B4["basic: number"]
        A --> B5["buildtrain: number"]
        A --> B6["esc: number"]
        A --> B7["item: number"]
        A --> B8["removeunit: number"]
        A --> B9["rightclick: number"]
        A --> B10["select: number"]
        A --> B11["selecthotkey: number"]
        A --> B12["subgroup: number"]
    end

    C["Player Object"] --> A
    A --> D["APM Calculation"]
```

Each action type represents different player interactions:
- `rightclick`: Movement commands
- `ability`: Ability usage
- `buildtrain`: Building construction and unit training
- `item`: Item usage
- `select`/`selecthotkey`: Unit selection
- `assigngroup`: Creating control groups
- `timed`: Array of actions per time interval (used for APM calculation)

Sources: [examples/output.json:9-22](), [test/replays/130/__snapshots__/replays.test.ts.snap:5-37]()

## Chat Message Structure

Chat messages in replays are stored with information about the sender, time, and message mode:

```typescript
interface ChatMessage {
  playerName: string;  // Name of the sender
  playerId: number;    // ID of the sender
  message: string;     // Content of the message
  mode: string;        // Message mode (e.g., "All", "Team")
  timeMS: number;      // Time in milliseconds
}
```

Example chat message:

```json
{
  "playerName": "FarFromAnyRoad",
  "playerId": 3,
  "message": "gg",
  "mode": "Team",
  "timeMS": 7700
}
```

Sources: [examples/output.json:719-747]()

## Data Flow Between Structures

This diagram illustrates how data flows between the various structures during the replay parsing process:

```mermaid
flowchart TD
    W3G[".w3g Replay File"] --> Parser["ReplayParser"]
    Parser --> Output["ParserOutput"]
    
    Output --> Meta["Game Metadata\nid, name, version, etc."]
    Output --> MapInfo["Map Information\npath, file, checksums"]
    Output --> Players["Players Array"]
    Output --> GameSettings["Game Settings\nobserverMode, fixedTeams, etc."]
    Output --> Chat["Chat Messages"]
    
    Players --> P1["Player 1"]
    Players --> P2["Player 2"]
    Players --> PN["Player N..."]
    
    P1 --> BasicInfo["Basic Info\nname, race, team, color"]
    P1 --> Actions["Actions\nrightclick, ability, etc."]
    P1 --> Entities["Game Entities\nunits, buildings, items"]
    P1 --> Heroes["Heroes\nlevels, abilities"]
    P1 --> HotKeys["Group Hotkeys\nassigned, used"]
    
    Actions --> APM["APM Calculation"]
    Heroes --> AbilityOrder["Ability Learning Order"]
    Entities --> EntitySummary["Entity Summary\nTotal counts by type"]
    Entities --> EntityOrder["Entity Order\nChronological acquisition"]
```

The complete system provides a comprehensive representation of all meaningful gameplay data from a Warcraft 3 replay, allowing for deep analysis of player performance, strategies, and game statistics.

Sources: [src/types.ts:23-61](), [examples/output.json]()

---

# Page: Replay Data Model

# Replay Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/output.json](examples/output.json)
- [src/types.ts](src/types.ts)
- [test/replays/130/__snapshots__/replays.test.ts.snap](test/replays/130/__snapshots__/replays.test.ts.snap)
- [test/replays/132/__snapshots__/replays.test.ts.snap](test/replays/132/__snapshots__/replays.test.ts.snap)
- [test/replays/200/2.0.2-FloTVSavedByWc3.w3g](test/replays/200/2.0.2-FloTVSavedByWc3.w3g)
- [test/replays/200/replays.test.ts](test/replays/200/replays.test.ts)

</details>



The Replay Data Model documents the structured representation of parsed Warcraft 3 replay (.w3g) files as produced by the w3gjs library. This page focuses on the organization and composition of the output data structure, not the parsing process itself. For information about how the parsing pipeline works, see [Parsing Pipeline](#2.1).

## Data Model Overview

The w3gjs parser transforms binary replay files into a hierarchical JSON structure containing game metadata, player information, action logs, and statistics. This structured format makes replay data accessible for analysis, visualization, and storage.

### Top-Level Structure

```mermaid
classDiagram
    direction TB
    
    class "ParserOutput" {
        id: string
        gamename: string
        randomseed: number
        startSpots: number
        observers: string[]
        players: Player[]
        matchup: string
        creator: string
        type: string
        chat: ChatMessage[]
        apm: Object
        map: Object
        buildNumber: number
        version: string
        duration: number
        expansion: boolean
        parseTime: number
        winningTeamId: number
        settings: Object
    }
    
    "ParserOutput" --> "Player" : contains[]
    "ParserOutput" --> "ChatMessage" : contains[]
    "ParserOutput" --> "MapInfo" : contains
    "ParserOutput" --> "GameSettings" : contains
    
    class "Player" {
        id: number
        name: string
        race: string
        raceDetected: string
        teamid: number
        apm: number
        color: string
        actions: Object
        buildings: Object
        units: Object
        items: Object
        upgrades: Object
        heroes: Hero[]
        resourceTransfers: Object[]
    }
    
    class "ChatMessage" {
        playerName: string
        playerId: number
        message: string
        mode: string
        timeMS: number
    }
    
    class "MapInfo" {
        path: string
        file: string
        checksum: string
        checksumSha1: string
    }
    
    class "GameSettings" {
        observerMode: string
        fixedTeams: boolean
        fullSharedUnitControl: boolean
        alwaysVisible: boolean
        hideTerrain: boolean
        mapExplored: boolean
        teamsTogether: boolean
        randomHero: boolean
        randomRaces: boolean
        speed: number
    }
    
    class "Hero" {
        id: string
        level: number
        abilities: Object
        abilityOrder: Array
        retrainingHistory: Array
    }
    
    "Player" --> "Hero" : contains[]
```

Sources: [src/types.ts:23-61]()

## Root Level Properties

The top level of the `ParserOutput` contains general information about the parsed replay:

| Property | Type | Description |
|----------|------|-------------|
| `id` | string | Unique identifier for the replay (typically a hash) |
| `gamename` | string | Name of the game (e.g., "Laddergame") |
| `randomseed` | number | Random seed used for the game |
| `startSpots` | number | Number of starting positions on the map |
| `observers` | string[] | List of observer names |
| `players` | Player[] | Array of player objects with detailed information |
| `matchup` | string | String representation of the matchup (e.g., "HUvHU") |
| `creator` | string | Creator of the game |
| `type` | string | Game type (e.g., "2on2") |
| `chat` | ChatMessage[] | Array of in-game chat messages |
| `apm` | Object | APM tracking configuration |
| `map` | Object | Map information (path, file, checksums) |
| `buildNumber` | number | Game client build number |
| `version` | string | Game version (e.g., "1.26") |
| `duration` | number | Game duration in milliseconds |
| `expansion` | boolean | Whether the game uses the expansion |
| `parseTime` | number | Time taken to parse the replay in milliseconds |
| `winningTeamId` | number | ID of the winning team (-1 if unknown) |
| `settings` | Object | Game settings |

Sources: [examples/output.json:1-57](), [src/types.ts:23-61]()

## Player Data Structure

Each player in the replay is represented by a detailed object containing their actions, units, buildings, and more:

```mermaid
classDiagram
    direction TB
    
    class "Player" {
        id: number
        name: string
        race: string
        raceDetected: string
        teamid: number
        apm: number
        color: string
    }
    
    "Player" --> "Actions" : contains
    "Player" --> "GroupHotkeys" : contains
    "Player" --> "Buildings" : contains
    "Player" --> "Items" : contains
    "Player" --> "Units" : contains
    "Player" --> "Upgrades" : contains
    "Player" --> "Heroes" : contains
    "Player" --> "ResourceTransfers" : contains
    
    class "Actions" {
        timed: number[]
        ability: number
        assigngroup: number
        rightclick: number
        basic: number
        buildtrain: number
        item: number
        select: number
        selecthotkey: number
        esc: number
        removeunit: number
        subgroup: number
    }
    
    class "GroupHotkeys" {
        "0-9": {assigned: number, used: number}
    }
    
    class "Buildings" {
        summary: Object
        order: {id: string, ms: number}[]
    }
    
    class "Items" {
        summary: Object
        order: {id: string, ms: number}[]
    }
    
    class "Units" {
        summary: Object
        order: {id: string, ms: number}[]
    }
    
    class "Upgrades" {
        summary: Object
        order: {id: string, ms: number}[]
    }
    
    class "Heroes" {
        id: string
        level: number
        abilities: Object
        abilityOrder: Array
        retrainingHistory: Array
    }
    
    class "ResourceTransfers" {
        playerId: number
        playerName: string
        gold: number
        lumber: number
        msElapsed: number
        slot: number
    }
```

Sources: [examples/output.json:8-181](), [test/replays/130/__snapshots__/replays.test.ts.snap:4-598]()

### Player Metadata

Each player object contains basic identity and status information:

| Property | Type | Description |
|----------|------|-------------|
| `id` | number | Player's unique identifier in the game |
| `name` | string | Player's name |
| `race` | string | Selected race (H=Human, O=Orc, U=Undead, N=Night Elf, R=Random) |
| `raceDetected` | string | Actual race played (detected from actions) |
| `teamid` | number | Player's team identifier |
| `apm` | number | Average actions per minute |
| `color` | string | Player's color (hex format) |

Sources: [test/replays/132/__snapshots__/replays.test.ts.snap:3-1034]()

### Action Tracking

The `actions` property tracks different types of player actions:

| Action Type | Description |
|-------------|-------------|
| `ability` | Number of ability usages |
| `assigngroup` | Number of control group assignments |
| `basic` | Number of basic commands |
| `buildtrain` | Number of build/train commands |
| `esc` | Number of escape key presses |
| `item` | Number of item usages |
| `removeunit` | Number of unit removal commands |
| `rightclick` | Number of right-click commands |
| `select` | Number of unit selection commands |
| `selecthotkey` | Number of control group selection commands |
| `subgroup` | Number of subgroup selections |
| `timed` | Array of actions per time interval |

Sources: [test/replays/132/__snapshots__/replays.test.ts.snap:6-38]()

### Entity Tracking Objects

Buildings, units, items, and upgrades all follow a similar tracking structure:

```mermaid
flowchart TD
    "TrackingObject" --> "summary"["summary: Object (counts by ID)"]
    "TrackingObject" --> "order"["order: Array (chronological events)"]
    
    "order" --> "entry1"["Entry: {id: string, ms: number}"]
    "order" --> "entry2"["Entry: {id: string, ms: number}"]
    "order" --> "entryN"["..."]
    
    "summary" --> "id1Count"["id1: count"]
    "summary" --> "id2Count"["id2: count"]
    "summary" --> "idNCount"["..."]
```

For example, the buildings structure from a parsed replay:

```json
"buildings": {
  "summary": {
    "hbar": 1,
    "halt": 1,
    "hhou": 4
  },
  "order": [
    {
      "id": "halt",
      "ms": 10400
    },
    {
      "id": "hbar",
      "ms": 22850
    },
    {
      "id": "hhou",
      "ms": 38000
    },
    // ...more buildings with timestamps
  ]
}
```

Sources: [examples/output.json:65-98](), [examples/output.json:239-270]()

### Heroes and Abilities

The heroes array contains detailed information about each player's heroes:

```mermaid
classDiagram
    direction TB
    
    class "Hero" {
        id: string
        level: number
        abilities: Object
        abilityOrder: Array
        retrainingHistory: Array
    }
    
    "Hero" --> "Ability" : has
    "Hero" --> "AbilityUsage" : tracks
    "Hero" --> "Retraining" : tracks
    
    class "Ability" {
        abilityId: count
    }
    
    class "AbilityUsage" {
        type: string
        time: number
        value: string
    }
    
    class "Retraining" {
        type: string
        time: number
    }
```

Example of a hero object:

```json
{
  "level": 4,
  "abilities": {
    "AHad": 2,
    "AHhb": 2
  },
  "id": "Hpal",
  "abilityOrder": [
    {
      "time": 166550,
      "type": "ability",
      "value": "AHhb"
    },
    {
      "time": 226152,
      "type": "ability",
      "value": "AHad"
    },
    // ...more ability uses
  ],
  "retrainingHistory": []
}
```

Sources: [test/replays/200/replays.test.ts:27-96](), [test/replays/130/__snapshots__/replays.test.ts.snap:179-236]()

## Chat Messages Structure

In-game communications are captured in the `chat` array:

| Property | Type | Description |
|----------|------|-------------|
| `playerName` | string | Name of the player who sent the message |
| `playerId` | number | ID of the player who sent the message |
| `message` | string | Content of the message |
| `mode` | string | Chat mode (e.g., "Team", "All") |
| `timeMS` | number | Timestamp of the message in milliseconds |

Sources: [examples/output.json:719-837](), [test/replays/200/replays.test.ts:117-121]()

## Data Flow in the Parsing System

The following diagram illustrates how raw replay data is processed into the final data model:

```mermaid
flowchart LR
    "W3GReplay"["W3GReplay Class"] --> "ReplayParser"
    "ReplayParser" --> "RawParser"["RawParser (Binary Data)"]
    "ReplayParser" --> "MetadataParser"["MetadataParser (Game Info)"]
    "ReplayParser" --> "GameDataParser"["GameDataParser (Actions)"]
    
    "RawParser" --> "DecompressedData"["Decompressed Blocks"]
    
    "MetadataParser" --> "GameInfo"["Game Settings & Version"]
    "MetadataParser" --> "PlayerRecords"["Basic Player Records"]
    
    "GameDataParser" --> "ActionParser"["Action Parser"]
    "ActionParser" --> "PlayerActions"["Player Actions"]
    
    "PlayerRecords" --> "PlayerProcessor"["Player Processing"]
    "PlayerActions" --> "PlayerProcessor"
    
    "PlayerProcessor" --> "ParserOutput"["Replay Data Model"]
    "GameInfo" --> "ParserOutput"
```

Sources: [test/replays/200/replays.test.ts:1-4]()

## Usage of the Data Model

The Replay Data Model is the final output of the w3gjs parsing system. It can be accessed through the `W3GReplay.parse()` method, as shown in this example:

```javascript
const Parser = new W3GReplay();
const parsedReplay = await Parser.parse('path/to/replay.w3g');

// Access top-level properties
console.log(parsedReplay.version);
console.log(parsedReplay.matchup);

// Access player information
console.log(parsedReplay.players[0].name);
console.log(parsedReplay.players[0].apm);

// Access hero data
console.log(parsedReplay.players[0].heroes[0].level);
```

Sources: [test/replays/200/replays.test.ts:9-13](), [test/replays/200/replays.test.ts:15-17]()

## Implementation Details

The ParserOutput interface is defined in `src/types.ts`, which serves as the TypeScript type definition for the output data structure. The core parsers including RawParser, MetadataParser, and GameDataParser work together to populate this model with data extracted from the replay file.

For details on the parsing algorithms and how the data is extracted, see the [Parser Components](#2.2) page.

Sources: [src/types.ts:23-61]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/convert.ts](src/convert.ts)
- [src/mappings.ts](src/mappings.ts)
- [src/parsers/formatters.ts](src/parsers/formatters.ts)
- [test/convert.test.ts](test/convert.test.ts)

</details>



## Overview

This page documents the utility functions used in the w3gjs library for data conversion, formatting, and lookup operations. These functions provide essential support for transforming raw replay data into meaningful, human-readable information that can be easily consumed by client applications.

For information about the overall data model and structures, see [Replay Data Model](#4.1). For details on analysis algorithms that use these utilities, see [Replay Analysis Algorithms](#5).

Sources: [src/convert.ts:1-82](), [src/parsers/formatters.ts:1-64](), [src/mappings.ts:1-761]()

## Function Categories

```mermaid
flowchart TD
    subgraph "Utility Functions"
        Convert["Convert Module\nsrc/convert.ts"]
        Formatters["Formatters Module\nsrc/parsers/formatters.ts"]
        Mappings["Mappings Module\nsrc/mappings.ts"]
        
        Convert --> |"exports"| PlayerColor["playerColor()"]
        Convert --> |"exports"| GameVersion["gameVersion()"]
        Convert --> |"exports"| MapFilename["mapFilename()"]
        
        Formatters --> |"exports"| ObjectIdFormatter["objectIdFormatter()"]
        Formatters --> |"exports"| RaceFlagFormatter["raceFlagFormatter()"]
        Formatters --> |"exports"| ChatModeFormatter["chatModeFormatter()"]
        
        Mappings --> |"exports"| ItemMap["items mapping"]
        Mappings --> |"exports"| UnitMap["units mapping"]
        Mappings --> |"exports"| BuildingMap["buildings mapping"]
        Mappings --> |"exports"| UpgradeMap["upgrades mapping"]
        Mappings --> |"exports"| HeroAbilityMap["heroAbilities mapping"]
        Mappings --> |"exports"| AbilityToHeroMap["abilityToHero mapping"]
    end
```

Sources: [src/convert.ts:78-82](), [src/parsers/formatters.ts:15-64](), [src/mappings.ts:751-761]()

## Conversion Utilities

The conversion utilities provide functions to transform raw replay values into human-readable formats.

### Player Color Conversion

The `playerColor` function maps numeric color identifiers (0-23) to hexadecimal color codes that represent the in-game player colors.

```javascript
// Example: playerColor(0) returns "#ff0303" (red)
// Example: playerColor(1) returns "#0042ff" (blue)
```

Sources: [src/convert.ts:1-54]()

### Game Version Formatting

The `gameVersion` function converts numeric version identifiers into semantic version strings, handling both Warcraft 3 classic (1.xx) and Reforged (2.xx) versions.

```javascript
// Example: gameVersion(10030) returns "1.30.2+"
// Example: gameVersion(10100) would return a 2.xx version
```

Sources: [src/convert.ts:56-67]()

### Map Filename Extraction

The `mapFilename` function extracts the base filename from a map path using a regular expression pattern, handling both forward slash and backslash path separators.

```javascript
// Example: mapFilename("Maps\\test\\somemap.w3x") returns "somemap.w3x"
```

Sources: [src/convert.ts:69-76](), [test/convert.test.ts:3-31]()

## Data Flow Diagram

```mermaid
flowchart LR
    subgraph "Raw Replay Data"
        RawPlayerColor["Player Color ID\n(0-23)"]
        RawGameVersion["Game Version\n(e.g. 10030)"]
        RawMapPath["Map Path\n(e.g. 'Maps\\somemap.w3x')"]
        RawObjectID["Object ID\n(4-byte array)"]
        RawRaceFlag["Race Flag\n(byte value)"]
        RawChatMode["Chat Mode Flag\n(byte value)"]
        RawItemCode["Item Code\n(e.g. 'ankh')"]
    end
    
    subgraph "Utility Functions"
        PlayerColorFn["playerColor()"]
        GameVersionFn["gameVersion()"]
        MapFilenameFn["mapFilename()"]
        ObjectIdFn["objectIdFormatter()"]
        RaceFlagFn["raceFlagFormatter()"]
        ChatModeFn["chatModeFormatter()"]
        ItemLookup["items[code]"]
    end
    
    subgraph "Formatted Output"
        HexColor["Hex Color Code\n(e.g. '#ff0303')"]
        VersionString["Version String\n(e.g. '1.30.2+')"]
        MapName["Map Filename\n(e.g. 'somemap.w3x')"]
        FormattedObjId["Formatted Object ID\n(string or numeric array)"]
        RaceEnum["Race Enum Value\n(Human, Orc, etc.)"]
        ChatModeString["Chat Mode String\n(ALL, ALLY, etc.)"]
        ItemName["Item Name\n(e.g. 'Ankh of Reincarnation')"]
    end
    
    RawPlayerColor --> PlayerColorFn --> HexColor
    RawGameVersion --> GameVersionFn --> VersionString
    RawMapPath --> MapFilenameFn --> MapName
    RawObjectID --> ObjectIdFn --> FormattedObjId
    RawRaceFlag --> RaceFlagFn --> RaceEnum
    RawChatMode --> ChatModeFn --> ChatModeString
    RawItemCode --> ItemLookup --> ItemName
```

Sources: [src/convert.ts:1-82](), [src/parsers/formatters.ts:15-64](), [src/mappings.ts:1-240]()

## Formatters

Formatters handle more complex transformations of replay data structures.

### Object ID Formatter

The `objectIdFormatter` function converts a 4-byte array into either:
- A string-encoded object ID (when the array represents ASCII characters)
- An alphanumeric object ID (raw array)

This function is critical for handling Warcraft 3's object encoding system, which uses both string and numeric representations.

```typescript
type ObjectIdStringencoded = {
  type: "stringencoded";
  value: string;
};

type ObjectIdAlphanumeric = {
  type: "alphanumeric";
  value: number[];
};

// Example: objectIdFormatter([97, 98, 99, 100]) might return 
// { type: "stringencoded", value: "dcba" }
```

Sources: [src/parsers/formatters.ts:3-26]()

### Race Flag Formatter

The `raceFlagFormatter` function converts numeric race flags to enum values representing the game races (Human, Orc, NightElf, Undead, or Random).

```typescript
// Example: raceFlagFormatter(0x01) returns Race.Human
// Example: raceFlagFormatter(0x20) returns Race.Random
```

Sources: [src/parsers/formatters.ts:28-47]()

### Chat Mode Formatter

The `chatModeFormatter` function converts numeric chat mode flags to string representations of the chat channel type.

```typescript
// Example: chatModeFormatter(0x00) returns "ALL"
// Example: chatModeFormatter(0x01) returns "ALLY"
// Example: chatModeFormatter(0x02) returns "OBS" (Observer)
```

Sources: [src/parsers/formatters.ts:49-64]()

## Game Data Mappings

The codebase includes extensive mappings from internal game codes to human-readable names and descriptions.

### Mapping Types

| Mapping | Description | Example Entry |
|---------|-------------|---------------|
| `items` | Maps item codes to their names | `"ankh": "i_Ankh of Reincarnation"` |
| `units` | Maps unit codes to their names | `"hfoo": "u_Footman"` |
| `buildings` | Maps building codes to their names | `"hhou": "Farm"` |
| `upgrades` | Maps upgrade codes to their names | `"Rhss": "p_Control Magic"` |
| `heroAbilities` | Maps ability codes to hero ability names | `"AHbz": "a_Archmage:Blizzard"` |
| `abilityToHero` | Maps ability codes to hero codes | `"AHbz": "Hamg"` |

Sources: [src/mappings.ts:1-749]()

### Mapping Structure and Usage

```mermaid
flowchart TD
    subgraph "Parser System"
        ActionParser["ActionParser"]
        GameDataParser["GameDataParser"]
        PlayerProcessor["Player Processing"]
    end
    
    subgraph "Utility Functions"
        Convert["Convert Functions"]
        Formatters["Formatters"]
        
        subgraph "Game Data Mappings"
            Items["items\n(240+ entries)"]
            Units["units\n(150+ entries)"]
            Buildings["buildings\n(55+ entries)"]
            Upgrades["upgrades\n(80+ entries)"]
            HeroAbilities["heroAbilities\n(100+ entries)"]
            AbilityToHero["abilityToHero\n(100+ entries)"]
        end
    end
    
    ActionParser --> Formatters
    GameDataParser --> Formatters
    PlayerProcessor --> Formatters
    
    ActionParser --> |"Looks up"| Items
    ActionParser --> |"Looks up"| Units
    ActionParser --> |"Looks up"| Buildings
    ActionParser --> |"Looks up"| Upgrades
    ActionParser --> |"Looks up"| HeroAbilities
    
    PlayerProcessor --> |"Resolves hero abilities"| AbilityToHero
    GameDataParser --> Convert
```

Sources: [src/mappings.ts:1-761]()

## Integration with Parser System

The utility functions serve as supporting components in the larger parsing system. They're primarily used during the transformation phase, where raw binary data is converted into meaningful structured data.

```mermaid
flowchart LR
    subgraph "Data Sources"
        RawReplayData["Raw Replay Binary Data"]
    end
    
    subgraph "Core Parser System"
        RawParser["RawParser"]
        MetadataParser["MetadataParser"]
        GameDataParser["GameDataParser"]
        ActionParser["ActionParser"]
    end
    
    subgraph "Utility Functions"
        ConvertUtils["Conversion Utilities\n- playerColor()\n- gameVersion()\n- mapFilename()"]
        FormatUtils["Formatters\n- objectIdFormatter()\n- raceFlagFormatter()\n- chatModeFormatter()"]
        Mappings["Game Data Mappings\n- items\n- units\n- buildings\n- upgrades\n- heroAbilities\n- abilityToHero"]
    end
    
    subgraph "Output"
        Replay["Structured Replay Data"]
        Players["Player Data"]
        Actions["Action Data"]
        MapInfo["Map Information"]
    end
    
    RawReplayData --> RawParser
    RawParser --> MetadataParser & GameDataParser
    GameDataParser --> ActionParser
    
    MetadataParser --> |"Uses"| ConvertUtils --> MapInfo
    GameDataParser --> |"Uses"| FormatUtils & ConvertUtils --> Actions
    ActionParser --> |"Uses"| FormatUtils & Mappings --> Actions
    
    MapInfo & Actions --> Replay
    Actions --> Players
    Players --> Replay
```

Sources: [src/convert.ts:1-82](), [src/parsers/formatters.ts:1-64](), [src/mappings.ts:1-761]()

## Usage Examples

### Mapping Game Objects to Human-Readable Names

When parsing player actions like unit training, building construction, or ability usage, the system uses mappings to convert internal codes to human-readable strings:

```javascript
// Internal code for a Footman
const unitCode = "hfoo";

// Lookup in the units mapping
const unitName = units[unitCode]; // Returns "u_Footman"
```

### Converting Player Colors

When representing players in UI or analysis, the system converts numeric color IDs to hex values:

```javascript
// Player 0 (red) color conversion
const colorHex = playerColor(0); // Returns "#ff0303"
```

### Processing Game Version

To determine compatibility or feature support, the system formats version numbers:

```javascript
// Convert internal version to semantic version
const version = gameVersion(10030); // Returns "1.30.2+"
```

Sources: [src/convert.ts:1-82](), [src/mappings.ts:1-761]()

---

# Page: Replay Analysis Algorithms

# Replay Analysis Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/algorithms.md](docs/algorithms.md)
- [src/W3GReplay.ts](src/W3GReplay.ts)

</details>



## Overview

This document details the key algorithms used in w3gjs for analyzing Warcraft III replay files (`.w3g`). The algorithms focus on identifying replays, determining matchups, detecting winners, and analyzing other replay-specific data. These algorithms serve as the analytical core of the parsing system, transforming raw replay data into meaningful information.

For information about the overall parsing pipeline, see [Parsing Pipeline](#2.1). For details on the data structures used, see [Data Structures](#4).

## Replay Identification Algorithm

The replay identification algorithm generates a unique identifier for each replay file. This is crucial for detecting duplicate replays across different sources.

### Purpose and Requirements

- Generate consistent identifiers regardless of when a player saved the replay
- Produce the same identifier for all participants of the same game
- Be resilient to minor differences in replay files caused by different save times
- Use only data that is guaranteed to be consistent across all versions of a replay

### Implementation

```mermaid
flowchart TD
    A["Start"] --> B["Filter out observer players"]
    B --> C["Sort players by ID"]
    C --> D["Concatenate player names"]
    D --> E["Combine with game random seed and map name"]
    E --> F["Generate SHA-256 hash"]
    F --> G["Return hash as replay ID"]
```

The algorithm works as follows:

1. Filter out all observer players from the player list
2. Sort the remaining players by their ID
3. Concatenate all player names into a single string
4. Combine this string with the game's random seed and map name
5. Generate a SHA-256 hash of the resulting string
6. Use this hash as the unique identifier for the replay

The algorithm is implemented in the `generateID()` method of the `W3GReplay` class:

[src/W3GReplay.ts:382-398]()

Sources: src/W3GReplay.ts, docs/algorithms.md

## Game Type Determination

The game type determination algorithm identifies the format of the game (e.g., 1v1, 2v2, 3v3, FFA).

### Implementation

```mermaid
flowchart TD
    A["Start"] --> B["Create empty team races object"]
    B --> C["For each player not an observer"]
    C --> D["Add player race to team races object"]
    C -->|"All players processed"| E["Map team sizes to string format"]
    E --> F["Join with 'on' separator"]
    F --> G["Store as game type"]
```

The algorithm:

1. Creates a mapping of team IDs to arrays of player races
2. Populates this mapping with race information for all non-observer players
3. Maps each team's size to create an array of team sizes
4. Sorts this array numerically
5. Joins the sorted array with "on" as separator (e.g., "1on1", "2on2")

This algorithm is implemented in the `determineMatchup()` method, specifically in lines 372-375:

[src/W3GReplay.ts:372-375]()

Sources: src/W3GReplay.ts

## Matchup Determination Algorithm

The matchup determination algorithm creates a standardized representation of the racial composition of teams.

### Purpose

- Create a consistent representation of team matchups regardless of player or team order
- Allow for easy identification of game balance scenarios (e.g., Human vs. Orc, Undead+Human vs. Orc+Night Elf)

### Implementation

```mermaid
flowchart TD
    A["Start"] --> B["Create empty team races object"]
    B --> C["For each player not an observer"]
    C --> D["Add player race to team races object"]
    C -->|"All players processed"| E["For each team, sort races alphabetically"]
    E --> F["Sort teams alphabetically"]
    F --> G["Join teams with 'v' separator"]
    G --> H["Store as matchup string"]
```

The algorithm:

1. Builds a mapping of team IDs to arrays of player races
2. For each team, sorts the race identifiers alphabetically
3. Joins the sorted races for each team (e.g., "HU" for Human+Undead)
4. Sorts the team race strings alphabetically
5. Joins the sorted team strings with "v" as separator (e.g., "HUvON")

This ensures that "HOvHU" and "HUvHO" represent the same matchup. The algorithm is implemented in the `determineMatchup()` method, specifically in lines 376-379:

[src/W3GReplay.ts:376-379]()

Sources: src/W3GReplay.ts, docs/algorithms.md

## Winner Detection Algorithm

The winner detection algorithm attempts to determine the winning team in 1v1 games based on leave events.

### Limitations

- Currently only works for 1v1 games
- Relies on leave events and their reasons to determine the winner

### Implementation

```mermaid
flowchart TD
    A["Start"] --> B{"Is game type 1on1?"}
    B -->|"No"| C["Skip winner detection"]
    B -->|"Yes"| D["Process leave events"]
    D --> E{"Is player an observer?"}
    E -->|"Yes"| D
    E -->|"No"| F{"Leave result is '09000000'?"}
    F -->|"Yes"| G["Set winning team to player's team"]
    F -->|"No"| H{"Leave reason is '0c000000'?"}
    H -->|"Yes"| G
    H -->|"No"| I{"Is this the last leave event?"}
    I -->|"Yes"| G
    I -->|"No"| D
    G --> J["Return winning team ID"]
```

The algorithm:

1. Checks if the game is a 1v1 match
2. If so, processes all leave events in order
3. Skips observer leave events
4. If a leave result is "09000000" (victory), sets the player's team as the winning team
5. If a leave reason is "0c000000", sets the player's team as the winning team
6. If processing the last leave event, sets that player's team as the winning team

This algorithm is implemented in the `determineWinningTeam()` method:

[src/W3GReplay.ts:142-165]()

Sources: src/W3GReplay.ts

## Resource Trading Analysis

The resource trading analysis tracks the exchange of resources between players during a game.

### Implementation

```mermaid
flowchart TD
    A["Action block received"] --> B{"Is action ID 0x51?"}
    B -->|"No"| C["Process other action types"]
    B -->|"Yes"| D["Get player by slot ID"]
    D --> E{"Player found?"}
    E -->|"No"| F["Skip processing"]
    E -->|"Yes"| G["Create transfer resource action with player info"]
    G --> H["Call player.handle0x51 with action"]
```

The resource trading analysis:

1. Identifies action blocks with ID 0x51 (resource transfer actions)
2. Maps the slot ID in the action to a player ID
3. Creates a resource transfer action with player information
4. Passes this action to the player's handler for processing

This algorithm is implemented in the `handleActionBlock()` method, specifically the case for action ID 0x51:

[src/W3GReplay.ts:339-350]()

Sources: src/W3GReplay.ts

## Observer Mode Detection

The observer mode detection algorithm determines the observer mode used in the game.

### Implementation

```mermaid
flowchart TD
    A["Start"] --> B{"Referee flag true AND\n(observerMode is 3 or 0)?"}
    B -->|"Yes"| C["Return REFEREES mode"]
    B -->|"No"| D{"observerMode is 2?"}
    D -->|"Yes"| E["Return ON_DEFEAT mode"]
    D -->|"No"| F{"observerMode is 3?"}
    F -->|"Yes"| G["Return FULL mode"]
    F -->|"No"| H["Return NONE mode"]
```

The algorithm:

1. Checks the referee flag and observer mode number
2. Determines the appropriate observer mode enum value:
   - `REFEREES` if referee flag is true and observer mode is 3 or 0
   - `ON_DEFEAT` if observer mode is 2
   - `FULL` if observer mode is 3
   - `NONE` otherwise

This algorithm is implemented in the `getObserverMode()` method:

[src/W3GReplay.ts:421-433]()

Sources: src/W3GReplay.ts

## Integration of Algorithms in the Replay Analysis Process

This diagram shows how the various algorithms fit together in the overall replay analysis process:

```mermaid
flowchart TD
    A["Parse replay file"] --> B["Process game data blocks"]
    B --> C["Process time slots and commands"]
    C --> D["Track player actions, units, buildings"]
    D --> E["Analyze completed replay"]
    
    E --> F["Generate replay ID\ngenerateID()"]
    E --> G["Determine matchup\ndetermineMatchup()"]
    E --> H["Determine winner\ndetermineWinningTeam()"]
    E --> I["Cleanup and finalize"]
    
    F & G & H --> J["Produce final replay analysis output"]
    I --> J
```

The algorithms are integrated into the W3GReplay class and called during the parse process:

[src/W3GReplay.ts:113-140]()

Sources: src/W3GReplay.ts

## Algorithm Performance Considerations

All the replay analysis algorithms are designed to be fast and efficient, with O(n) complexity where n is the number of players or actions. The most computationally intensive operations are:

1. Parsing the entire replay file - O(m) where m is the size of the file
2. Processing action blocks - O(a) where a is the number of actions
3. Generating the replay ID - O(p) where p is the number of players

The overall performance is tracked during parsing:

```typescript
parseTime: Math.round(performance.now() - this.parseStartTime)
```

This value is included in the final parser output and represents the time taken to parse and analyze the replay file.

Sources: src/W3GReplay.ts

## Summary

The w3gjs library implements several key algorithms for analyzing Warcraft III replay files. These algorithms work together to:

1. Generate unique identifiers for replays
2. Determine game types and matchups
3. Detect winners in 1v1 games
4. Analyze resource trading between players
5. Detect observer modes

These algorithms form the analytical backbone of the replay parsing system, transforming raw binary data into meaningful, structured information about games.

---

# Page: Replay Identification

# Replay Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/algorithms.md](docs/algorithms.md)
- [src/W3GReplay.ts](src/W3GReplay.ts)

</details>



## Purpose and Scope

This document details the replay identification system within w3gjs, which generates a unique identifier for each Warcraft 3 replay file. This identification system allows for reliable detection of duplicate replays, even when the binary content of replay files might differ (for example, when players leave the game at different times). 

For information about determining matchups from replay data, see [Matchup Determination](#5.2).

## Why Standard File Hashing Doesn't Work

Using a standard hash function (like SHA-256) on the raw replay file is insufficient for duplicate detection. Warcraft 3 replays of the same game can have different binary content depending on:

- When the replay was saved by different players
- Players leaving at different times
- Different observer perspectives

This necessitates a specialized algorithm that extracts consistent identifying information from the replays.

Sources: [docs/algorithms.md:3-6]()

## Identifier Algorithm 

The core principle of the replay identification system is to generate a hash based on information that remains consistent across all participants in the same game.

### Algorithm Steps

```mermaid
flowchart TD
    Start["Start Identification Process"] --> Filter["Filter Out Observers"]
    Filter --> Sort["Sort Players by ID"]
    Sort --> Concat["Concatenate Player Names"]
    Concat --> CombineData["Combine with Random Seed & Map Name"]
    CombineData --> GenerateHash["Generate SHA-256 Hash"]
    GenerateHash --> End["Return Unique Identifier"]
```

The algorithm follows these steps:

1. Create a list of all playing players, excluding observers and referees
2. Sort the players by their player ID
3. Concatenate all player names into a single string
4. Combine this string with the game's random seed and game name
5. Generate a SHA-256 hash of the resulting string

The identifier is stored in the `id` property of the W3GReplay class and included in the parser output.

Sources: [docs/algorithms.md:3-13](), [src/W3GReplay.ts:382-398]()

## Implementation Details

The replay identification is implemented in the `generateID()` method of the `W3GReplay` class.

### Code Flow Diagram

```mermaid
sequenceDiagram
    participant Parser as "ReplayParser"
    participant W3GReplay as "W3GReplay"
    participant Crypto as "Node crypto module"
    
    Parser->>W3GReplay: "Parse replay file"
    W3GReplay->>W3GReplay: "parse($buffer)"
    Note over W3GReplay: Process replay data
    W3GReplay->>W3GReplay: "generateID()"
    W3GReplay->>W3GReplay: "Filter non-observer players"
    W3GReplay->>W3GReplay: "Sort players by ID"
    W3GReplay->>W3GReplay: "Concatenate player names"
    W3GReplay->>Crypto: "createHash('sha256').update(idBase)"
    Crypto->>W3GReplay: "Return digest('hex')"
    W3GReplay->>W3GReplay: "Store in this.id"
```

### Key Components

1. **W3GReplay Class**: Orchestrates the parsing process and generates the identifier
2. **Player Filtering**: The `isObserver()` method determines which players to include in the identifier
3. **String Generation**: Player names are concatenated after sorting
4. **Hash Generation**: Node.js crypto module is used to create a SHA-256 hash

Sources: [src/W3GReplay.ts:382-398](), [src/W3GReplay.ts:357-362]()

## Detailed Implementation

The algorithm is implemented in the `generateID()` method of the `W3GReplay` class:

```mermaid
flowchart LR
    subgraph "W3GReplay.generateID()"
        A["Filter non-observer players"] --> B["Sort players by ID"]
        B --> C["Concatenate player names"]
        C --> D["Combine with randomSeed + gameName"]
        D --> E["Generate SHA-256 hash"]
        E --> F["Store in this.id"]
    end
```

The method first filters out observers using the `isObserver()` helper method, then sorts the remaining players by their ID. It then concatenates the player names into a single string and combines this with the game's random seed and map name. Finally, it generates a SHA-256 hash of this combined string using Node.js's crypto module.

Sources: [src/W3GReplay.ts:382-398]()

## System Integration

The replay identifier is a critical component of the w3gjs parsing pipeline. The diagram below shows how the identification system integrates with the broader replay parsing process:

```mermaid
flowchart TD
    Input["Replay File/Buffer"] --> W3GReplay["W3GReplay.parse()"]
    
    subgraph "Parsing Process"
        W3GReplay --> ReplayParser["ReplayParser.parse()"]
        ReplayParser --> BasicInfo["Extract Basic Replay Information"]
        ReplayParser --> GameData["Process Game Data Blocks"]
        
        BasicInfo --> Players["Create Player Objects"]
        GameData --> Actions["Process Player Actions"]
    end
    
    subgraph "Post-Processing"
        Players --> GenerateID["generateID()"]
        Actions --> Matchup["determineMatchup()"]
        GenerateID --> FinalOutput["Finalize Parser Output"]
        Matchup --> FinalOutput
    end
    
    FinalOutput --> Output["Return Structured Replay Data"]
```

The identifier generation happens during the post-processing phase after all players and game data have been processed. This ensures that all necessary information is available for generating a reliable identifier.

Sources: [src/W3GReplay.ts:113-140]()

## Calling Sequence

The `generateID()` method is invoked during the `parse()` method of the `W3GReplay` class, after all replay data has been processed:

```mermaid
sequenceDiagram
    Client->>W3GReplay: "parse(buffer)"
    activate W3GReplay
    
    W3GReplay->>ReplayParser: "parse(buffer)"
    ReplayParser-->>W3GReplay: "emit events for data blocks"
    
    W3GReplay->>W3GReplay: "Process game data"
    
    W3GReplay->>W3GReplay: "generateID()"
    W3GReplay->>W3GReplay: "determineMatchup()"
    W3GReplay->>W3GReplay: "determineWinningTeam()"
    W3GReplay->>W3GReplay: "cleanup()"
    
    W3GReplay->>W3GReplay: "finalize()"
    W3GReplay-->>Client: "Return parsed replay"
    
    deactivate W3GReplay
```

This sequence ensures that the ID is generated after all player information has been processed, but before the final parser output is assembled.

Sources: [src/W3GReplay.ts:113-140]()

## ID Format and Properties

The generated ID is a 64-character hexadecimal string (a SHA-256 hash). This format provides:

1. **Consistency**: The same game will always generate the same ID, regardless of who saved the replay
2. **Uniqueness**: The probability of collision (two different games having the same ID) is extremely low
3. **Determinism**: The algorithm is deterministic, producing the same output for the same input

Example ID: `7f9bcc6db0e394c3ded5479d8d1fdb1a058c7e733b722c90a482146b48f9bd0d`

## Accessing the Replay ID

The replay ID is accessible in two ways:

1. **During Parsing**: As the `id` property of the `W3GReplay` instance
2. **In Parser Output**: As the `id` field of the parser's return value

| Access Method | Code Example |
|---------------|--------------|
| During Parsing | `const id = w3gReplayInstance.id;` |
| From Output | `const { id } = await new W3GReplay().parse(replayBuffer);` |

Sources: [src/W3GReplay.ts:71](), [src/W3GReplay.ts:453-454]()

## Summary

The replay identification system in w3gjs provides a reliable method for uniquely identifying Warcraft 3 replays, even when the binary content may differ. By using consistent information from the replay (player names, random seed, and game name), it generates a SHA-256 hash that can be used to detect duplicate replays with high confidence.

The system is fully integrated into the w3gjs parsing pipeline, ensuring that every parsed replay includes a unique identifier in its output.

---

# Page: Matchup Determination

# Matchup Determination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/algorithms.md](docs/algorithms.md)
- [src/W3GReplay.ts](src/W3GReplay.ts)

</details>



This page documents the matchup determination system in w3gjs. This system analyzes player race data from Warcraft 3 replays to generate a standardized string representation of the game's race matchup. The resulting matchup string is useful for replay classification, statistics gathering, and identifying game types regardless of player ordering.

For information about unique replay identification, see [Replay Identification](#5.1).

## Overview

The matchup determination system is a core component of w3gjs that produces a normalized representation of team compositions in a match. It creates a consistent matchup string by processing player races and team structures from the parsed replay data.

**Matchup Determination Process**

```mermaid
flowchart LR
    subgraph "Input"
        players["Player Objects"]
    end
    
    subgraph "W3GReplay.determineMatchup"
        filterObservers["Filter out Observers"]
        groupByTeam["Group Races by TeamID"]
        extractRaces["Extract Race Information"]
        sortRaces["Sort Race Identifiers"]
        joinTeams["Join Team Strings"]
    end
    
    subgraph "Output"
        matchupString["matchup Property (e.g., 'HOvNE')"]
        gameType["gametype Property (e.g., '1on1')"]
    end
    
    players --> filterObservers
    filterObservers --> groupByTeam
    groupByTeam --> extractRaces
    extractRaces --> sortRaces
    sortRaces --> joinTeams
    joinTeams --> matchupString
    groupByTeam --> gameType
```

Sources: [src/W3GReplay.ts:364-380]()

## Algorithm Details

The matchup determination algorithm follows these steps:

1. Filter out observer players (those not participating in the actual game)
2. Group remaining players by their team IDs
3. Extract race identifiers for each player (using detected race or default race)
4. For each team:
   - Sort race identifiers alphabetically
   - Join them into a single string (e.g., "HO" for Human+Orc)
5. Sort the team strings alphabetically
6. Join all team strings with "v" to form the final matchup string

Additionally, the system determines the game type (e.g., "1on1", "2on2") by counting the number of players on each team.

**Algorithm Implementation**

```mermaid
graph TD
    W3GReplay["W3GReplay Class"] --> determineMatchup["determineMatchup() Method"]
    determineMatchup --> isObserver["isObserver() Method"]
    determineMatchup --> Player["Player.raceDetected/race"]
    
    subgraph "Data Structures"
        teamRaces["teamRaces Object\n{teamid: [races]}"]
        matchupString["matchup String Property"]
        gametypeString["gametype String Property"]
    end
    
    determineMatchup --> teamRaces
    teamRaces --> matchupString
    teamRaces --> gametypeString
```

Sources: [src/W3GReplay.ts:364-380](), [docs/algorithms.md:34-62]()

## Implementation

The matchup determination logic is implemented in the `determineMatchup()` method of the `W3GReplay` class. This method is called during the replay parsing process after all player data has been processed.

The implementation identifies team compositions and creates normalized representations that can be compared across different replays of similar matchups.

```
determineMatchup(): void {
  const teamRaces: { [key: string]: string[] } = {};
  Object.values(this.players).forEach((p) => {
    if (!this.isObserver(p)) {
      teamRaces[p.teamid] = teamRaces[p.teamid] || [];
      teamRaces[p.teamid].push(p.raceDetected || p.race);
    }
  });
  this.gametype = Object.values(teamRaces)
    .map((e) => e.length)
    .sort()
    .join("on");
  this.matchup = Object.values(teamRaces)
    .map((e) => e.sort().join(""))
    .sort()
    .join("v");
}
```

Sources: [src/W3GReplay.ts:364-380]()

## Example Cases

### Example 1: 1v1 Matchup

Consider a 1v1 game between a Human player and an Undead player:

| Player | Team | Race |
|--------|------|------|
| Player1 | 0 | Human |
| Player2 | 1 | Undead |

Processing steps:
1. Group by team: Team 0: ["H"], Team 1: ["U"]
2. Sort each team's races: (already sorted)
3. Sort team strings: ["H", "U"] (in order)
4. Join with "v": "HvU"

Result: `matchup = "HvU"`, `gametype = "1on1"`

### Example 2: 2v2 Matchup

Consider a 2v2 game with the following player configuration:

| Player | Team | Race |
|--------|------|------|
| Player1 | 0 | Human |
| Player2 | 0 | Orc |
| Player3 | 1 | Night Elf |
| Player4 | 1 | Undead |

Processing steps:
1. Group by team: Team 0: ["H", "O"], Team 1: ["N", "U"]
2. Sort each team's races: Team 0: ["H", "O"] → "HO", Team 1: ["N", "U"] → "NU"
3. Sort team strings: ["HO", "NU"] (in order)
4. Join with "v": "HOvNU"

Result: `matchup = "HOvNU"`, `gametype = "2on2"`

Sources: [docs/algorithms.md:34-62]()

## Integration with Replay Processing

The matchup determination system is integrated into the overall replay processing pipeline and is called during the `parse()` method of the `W3GReplay` class.

**Replay Processing Pipeline**

```mermaid
flowchart TB
    bufferInput["Buffer or File Path Input"] --> parse["W3GReplay.parse()"]
    parse --> parserParse["ReplayParser.parse()"]
    parserParse --> handleBasicInfo["handleBasicReplayInformation()"]
    handleBasicInfo --> processGameData["Process Game Data"]
    processGameData --> generateID["generateID()"]
    generateID --> determineMatchup["determineMatchup()"]
    determineMatchup --> determineWinningTeam["determineWinningTeam()"]
    determineWinningTeam --> cleanup["cleanup()"]
    cleanup --> finalize["finalize()"]
    finalize --> output["Structured Replay Data"]
```

The matchup string is included in the final parser output and can be used for filtering, searching, and categorizing replays based on race compositions.

Sources: [src/W3GReplay.ts:113-140]()

## Usage

The matchup determination results are made available in the parser output as properties:

- `matchup`: The normalized race matchup string (e.g., "HOvNU")
- `type`: The game type string (e.g., "1on1", "2on2")

These values are calculated automatically during replay parsing and can be accessed from the parser output object.

```javascript
// Example output
{
  "id": "...",
  "gamename": "...",
  "matchup": "HvU",   // Matchup string
  "type": "1on1",     // Game type
  // ... other properties
}
```

Sources: [src/W3GReplay.ts:453-482]()

---

# Page: Testing and Examples

# Testing and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/replays/126/replays.test.ts](test/replays/126/replays.test.ts)
- [test/replays/129/replays.test.ts](test/replays/129/replays.test.ts)
- [test/replays/130/replays.test.ts](test/replays/130/replays.test.ts)
- [test/replays/132/replays.test.ts](test/replays/132/replays.test.ts)
- [test/replays/200/2.0.2-FloTVSavedByWc3.w3g](test/replays/200/2.0.2-FloTVSavedByWc3.w3g)
- [test/replays/200/replays.test.ts](test/replays/200/replays.test.ts)

</details>



This document provides an overview of the testing structure in the w3gjs library and how example replay files are used throughout the system. It explains the organization of tests, the types of tests employed, and the sample replay files available for validating parser functionality.

For information about the general parsing architecture, see [System Architecture](#2). For details on adding new features and contributing to the project, see [Development and Contribution](#7).

## Test Organization

The w3gjs project employs a comprehensive testing approach to ensure the parser correctly handles various Warcraft 3 replay file formats across different game versions. Tests are organized by Warcraft 3 version number, with dedicated test suites for each major game version.

```mermaid
flowchart TD
    subgraph "Test Structure"
        TestRoot["test/"]
        Replays["test/replays/"]
        Schema["test/schema.json"]
        
        Version126["test/replays/126/"]
        Version129["test/replays/129/"]
        Version130["test/replays/130/"]
        Version132["test/replays/132/"]
        Version200["test/replays/200/"]
        
        TestsFiles126["Test Files + Replay Samples"]
        TestsFiles129["Test Files + Replay Samples"]
        TestsFiles130["Test Files + Replay Samples"]
        TestsFiles132["Test Files + Replay Samples"]
        TestsFiles200["Test Files + Replay Samples"]
    end
    
    TestRoot --> Replays
    TestRoot --> Schema
    
    Replays --> Version126
    Replays --> Version129
    Replays --> Version130
    Replays --> Version132
    Replays --> Version200
    
    Version126 --> TestsFiles126
    Version129 --> TestsFiles129
    Version130 --> TestsFiles130
    Version132 --> TestsFiles132
    Version200 --> TestsFiles200
```

Sources: [test/replays/126/replays.test.ts](), [test/replays/129/replays.test.ts](), [test/replays/130/replays.test.ts](), [test/replays/132/replays.test.ts](), [test/replays/200/replays.test.ts]()

### Test File Organization

The testing system follows a consistent organization pattern:

1. **Version-based Directories**: Tests are organized in folders named after Warcraft 3 version numbers.
2. **Test Suite Files**: Each version folder contains a `replays.test.ts` file with Jest tests.
3. **Sample Replay Files**: Each folder contains sample replay files (.w3g or .nwg) used for testing.

This structure ensures that replay parsing is correctly maintained across all supported Warcraft 3 versions, from older 1.26 versions to the newest 2.00 (Reforged) versions.

Sources: [test/replays/126/replays.test.ts](), [test/replays/132/replays.test.ts]()

## Test Implementation

The w3gjs project uses Jest for its testing framework. Tests typically follow a pattern of loading a replay file, parsing it with the `W3GReplay` parser, and then asserting that the output matches expected values.

```mermaid
flowchart LR
    subgraph "Test Process Flow"
        Init["Initialize W3GReplay"]
        Load["Load Replay File"]
        Parse["Parse Replay"]
        Assert["Assert Expected Results"]
    end
    
    Init --> Load
    Load --> Parse
    Parse --> Assert
```

Basic test pattern:

1. Initialize a `W3GReplay` parser instance
2. Parse a replay file (either by path or as a buffer)
3. Assert that the parsed results match expected values

Sources: [test/replays/200/replays.test.ts:9-13](), [test/replays/130/replays.test.ts:8-13]()

## Types of Tests

The test suite covers various aspects of replay parsing functionality:

### 1. Feature Tests

Tests that verify specific parser functionality:

- **Replay Version Detection**: Ensuring correct game version identification
- **Player Data Extraction**: Verifying player names, races, and team assignments
- **Game Settings Detection**: Testing settings like random heroes, team arrangements
- **Chat Log Parsing**: Validating extraction of in-game chat
- **Hero Abilities**: Tracking hero level progression and ability selection
- **Building/Unit Tracking**: Verifying building construction and unit production

Sources: [test/replays/200/replays.test.ts:15-18](), [test/replays/132/replays.test.ts:138-144]()

### 2. Regression Tests

Tests that ensure previously fixed bugs remain fixed:

- **Issue-specific Tests**: Tests marked with issue numbers (e.g., "#191")
- **Edge Case Handling**: Testing parser behavior with uncommon replay features

Sources: [test/replays/200/replays.test.ts:20-25]()

### 3. Specialized Tests

Tests for specific replay parsing features:

- **APM Calculation**: Verifying Actions Per Minute calculations
- **Hotkey Usage**: Testing detection of control group assignments and usage
- **Winner Detection**: Confirming correct identification of the winning team
- **Retraining Detection**: Testing hero retraining identification
- **Metadata Parsing**: Verifying extraction of game metadata

Sources: [test/replays/129/replays.test.ts:99-113](), [test/replays/132/replays.test.ts:178-184](), [test/replays/132/replays.test.ts:258-323]()

## Example Replay Files

The repository includes a comprehensive collection of example replay files from various Warcraft 3 versions, each demonstrating specific features or edge cases.

### Example Replay Types by Version

| Version | File Format | Special Features | Example Files |
|---------|-------------|------------------|--------------|
| 1.26    | .w3g        | Standard format, 2on2 games | standard_126.w3g, 999.w3g |
| 1.29    | .w3g, .nwg  | NetEase format, observer support | netease_129_obs.nwg, standard_129_obs.w3g |
| 1.30    | .w3g        | Hero level tracking, schema validation | standard_130.w3g, standard_1302.w3g |
| 1.32    | .w3g, .nwg  | Reforged metadata, game settings | reforged1.w3g, reforged2.w3g, netease_132.nwg |
| 2.00    | .w3g        | Reforged data, chat logs, hero retraining | goldmine test.w3g, retrainingissues.w3g |

Sources: [test/replays/126/replays.test.ts:6-51](), [test/replays/129/replays.test.ts:5-113](), [test/replays/130/replays.test.ts:8-87](), [test/replays/132/replays.test.ts:19-322](), [test/replays/200/replays.test.ts:9-129]()

### Notable Example Files

Some example replays demonstrate specific features or test cases:

- **retrainingissues.w3g**: Tests hero retraining detection logic
- **goldmine test.w3g**: Tests building detection for special buildings
- **netease_132.nwg**: Example of NetEase platform replay format
- **reforged_metadata_ghostplayer.w3g**: Tests handling of ghost players in metadata
- **replay_randomhero_randomraces.w3g**: Tests detection of random heroes and random races settings

Sources: [test/replays/200/replays.test.ts:27-96](), [test/replays/132/replays.test.ts:138-169]()

## Parser Testing Workflow

The test suite verifies the entire parsing pipeline, from raw data extraction to the final structured output. Tests cover both lower-level components and high-level integrations.

```mermaid
flowchart TD
    subgraph "Test Components"
        TestInit["Test Initialization"]
        ReplayLoading["Replay File Loading"]
        
        subgraph "Parser Components Testing"
            RawParserTest["RawParser Tests"]
            MetadataParserTest["MetadataParser Tests"]
            GameDataParserTest["GameDataParser Tests"]
            EventTest["Event Emission Tests"]
        end
        
        subgraph "Output Validation"
            PlayerDataTest["Player Data Validation"]
            HeroDataTest["Hero Data Validation"]
            GameSettingsTest["Game Settings Validation"]
            MatchupTest["Matchup Validation"]
            ChatTest["Chat Log Validation"]
            SchemaTest["Schema Validation"]
        end
    end
    
    TestInit --> ReplayLoading
    ReplayLoading --> RawParserTest
    RawParserTest --> MetadataParserTest
    MetadataParserTest --> GameDataParserTest
    GameDataParserTest --> EventTest
    
    EventTest --> PlayerDataTest
    EventTest --> HeroDataTest
    EventTest --> GameSettingsTest
    EventTest --> MatchupTest
    EventTest --> ChatTest
    
    PlayerDataTest & HeroDataTest & GameSettingsTest & MatchupTest & ChatTest --> SchemaTest
```

Sources: [test/replays/130/replays.test.ts:75-79](), [test/replays/200/replays.test.ts:98-111]()

## Adding New Tests

The test suite is designed to be easily extensible. When adding new tests, follow these guidelines:

1. Place new test replay files in the appropriate version directory
2. Add new test cases to the corresponding `replays.test.ts` file
3. Use descriptive test names with issue numbers when applicable
4. Focus on testing specific parser functionality or regression cases

The typical pattern for adding a new test:

```typescript
it("should [describe expected behavior]", async () => {
  const test = await Parser.parse(path.resolve(__dirname, "example_replay.w3g"));
  expect(test.[property]).toBe([expected value]);
});
```

Sources: [test/replays/132/replays.test.ts:19-49](), [test/replays/200/replays.test.ts:9-18]()

## Test Suite and CI Integration

The test suite is integrated with the project's CI/CD pipeline, ensuring that all tests pass before new changes are merged. The testing process includes:

1. Running all replay parsing tests
2. Schema validation
3. Edge case detection
4. Regression testing

For details about the CI/CD pipeline integration, see [CI/CD Pipeline](#7.2).

Sources: [test/replays/130/replays.test.ts:75-79]()

---

# Page: Test Structure

# Test Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/replays/132/replays.test.ts](test/replays/132/replays.test.ts)
- [test/replays/200/2.0.2-FloTVSavedByWc3.w3g](test/replays/200/2.0.2-FloTVSavedByWc3.w3g)
- [test/replays/200/replays.test.ts](test/replays/200/replays.test.ts)

</details>



This document explains the organization and purpose of the w3gjs test suite. The test framework ensures that the replay parser correctly handles various replay file formats and accurately extracts game data across different Warcraft 3 versions.

## Overview of Test Organization

The w3gjs test suite is organized by Warcraft 3 game versions, with separate directories for major version releases. Each version directory contains test files focusing on various parsing aspects specific to that version's replay format.

```mermaid
flowchart TD
    subgraph "w3gjs Test Structure"
        TestRoot["test/"]
        Replays["test/replays/"]
        Version132["test/replays/132/"]
        Version200["test/replays/200/"]
        
        TestFiles132["Version 1.32 Test Files
        - reforged1.w3g
        - netease_132.nwg
        - ced_vs_lyn.w3g
        - etc."]
        
        TestFiles200["Version 2.0 Test Files
        - goldmine test.w3g
        - retrainingissues.w3g
        - 2.0.2-Melee.w3g
        - etc."]
        
        ReplayTests132["replays.test.ts
        (1.32 specific tests)"]
        
        ReplayTests200["replays.test.ts
        (2.0 specific tests)"]
        
        TestRoot --> Replays
        Replays --> Version132
        Replays --> Version200
        
        Version132 --> TestFiles132
        Version132 --> ReplayTests132
        
        Version200 --> TestFiles200
        Version200 --> ReplayTests200
    end
```

Sources: [test/replays/200/replays.test.ts](), [test/replays/132/replays.test.ts]()

## Test Implementation

The test files follow a consistent pattern using Jest as the testing framework. Each test typically:

1. Initializes a parser instance
2. Parses a specific replay file
3. Asserts that the parser correctly extracted and processed the expected data

```mermaid
sequenceDiagram
    participant TestFile as "Test File (replays.test.ts)"
    participant Parser as "W3GReplay Parser"
    participant ReplayFile as "Sample .w3g File"
    participant Assertions as "Jest Expectations"

    TestFile->>Parser: Create instance
    TestFile->>Parser: Set up event listeners (optional)
    TestFile->>Parser: Call parse(replayPath)
    Parser->>ReplayFile: Read file
    ReplayFile-->>Parser: Raw binary data
    
    Parser->>Parser: Parse header
    Parser->>Parser: Parse metadata
    Parser->>Parser: Parse game data
    Parser->>Parser: Process player actions
    
    Parser-->>TestFile: Return structured replay data
    TestFile->>Assertions: Verify expected values
    
    Note over TestFile,Assertions: Examples: version number, player names, <br> hero abilities, building orders, etc.
```

Sources: [test/replays/200/replays.test.ts:1-13](), [test/replays/132/replays.test.ts:1-17]()

## Types of Tests

The test suite covers several key areas of the parser functionality:

### 1. Version and Build Detection

Tests verify that the parser correctly identifies the game version and build number from replay files.

```javascript
// Example: Detecting version 2.00
it("identifies game version 2 and sets the version number to 2.00", async () => {
  const test = await Parser.parse(path.resolve(__dirname, "goldmine test.w3g"));
  expect(test.version).toBe("2.00");
});

// Example: Detecting Reforged version 1.32 with build 6105
it("parses a reforged replay of version 1.32, build 6105 successfully", async () => {
  const test = await Parser.parse(path.resolve(__dirname, "reforged_release.w3g"));
  expect(test.version).toBe("1.32");
  expect(test.buildNumber).toBe(6105);
});
```

Sources: [test/replays/200/replays.test.ts:15-18](), [test/replays/132/replays.test.ts:41-50]()

### 2. Player Data Extraction

Tests verify the accurate extraction of player information, including names, races, and statistics.

```javascript
it("should handle a netease replay with rogue playerId 3 CommandDataBlocks correctly", async () => {
  const test = await Parser.parse(path.resolve(__dirname, "moju_vs_fly.nwg"));
  expect(test.players).toMatchSnapshot();
});
```

Sources: [test/replays/132/replays.test.ts:196-213]()

### 3. Hero and Ability Tracking

Tests ensure that hero information, ability usage, and hero leveling are correctly tracked.

```javascript
it("detects retraining", async () => {
  const test = await Parser.parse(path.resolve(__dirname, "retrainingissues.w3g"));
  expect(test.players[1].heroes[0].abilityOrder).toEqual([
    // Expected ability order including retraining event
  ]);
  expect(test.players[1].heroes[0].level).toBe(6);
});
```

Sources: [test/replays/200/replays.test.ts:27-96](), [test/replays/132/replays.test.ts:253-256]()

### 4. Building and Unit Tracking

Tests verify that building construction and unit production are correctly identified.

```javascript
it("recognizes a 'build haunted gold mine' command correctly and adds it to the player's buildings", async () => {
  const test = await Parser.parse(path.resolve(__dirname, "goldmine test.w3g"));
  expect(test.players[0].buildings.summary).toHaveProperty("ugol", 1);
  expect(test.players[0].buildings.order).toEqual([{ id: "ugol", ms: 28435 }]);
});
```

Sources: [test/replays/200/replays.test.ts:9-13]()

### 5. Game Settings Detection

Tests check that game settings like observer modes, team arrangements, and random options are correctly identified.

```javascript
it("parses 1.32.8 replay with randomhero and randomraces", async () => {
  const test = await Parser.parse(path.resolve(__dirname, "replay_randomhero_randomraces.w3g"));
  expect(test.settings.randomHero).toBe(true);
  expect(test.settings.randomRaces).toBe(true);
});
```

Sources: [test/replays/132/replays.test.ts:138-144](), [test/replays/132/replays.test.ts:146-155](), [test/replays/132/replays.test.ts:157-176]()

### 6. Chat Message Extraction

Tests verify that chat messages and their associated player IDs are correctly extracted.

```javascript
it("parses 2.0.2 melee replay with chat successfully and without logging errors", async () => {
  const parser = new W3GReplay();
  await parser.parse(path.resolve(__dirname, "2.0.2-Melee.w3g"));
  expect(parser.chatlog[0].playerId).toBe(1);
  expect(parser.chatlog[0].message).toBe("don't hurt me");
  expect(parser.chatlog[1].playerId).toBe(2);
  expect(parser.chatlog[1].message).toBe("no more");
});
```

Sources: [test/replays/200/replays.test.ts:113-123](), [test/replays/132/replays.test.ts:191-194]()

### 7. Winner Detection

Tests ensure that the parser correctly identifies the winning team in a game.

```javascript
it("should set winningTeamId to teamId of winner of game wan_vs_trunks.w3g", async () => {
  const test = await Parser.parse(path.resolve(__dirname, "wan_vs_trunks.w3g"));
  expect(test.winningTeamId).toBe(0);
  expect(test.players.find((player) => player.teamid === test.winningTeamId)!.name).toBe("WaN#1734");
});
```

Sources: [test/replays/132/replays.test.ts:258-323]()

### 8. Error Handling and Edge Cases

Tests verify that the parser handles broken or unusual replays gracefully.

```javascript
it("parses 2.0.2 replay Reforged data successfully and without logging errors", async () => {
  const rawParser = new RawParser();
  const file = readFileSync(path.resolve(__dirname, "2.0.2-LAN-bots.w3g"));
  const data = await rawParser.parse(file);
  const metadataParser = new MetadataParser();
  const metadata = await metadataParser.parse(data.blocks);
  expect(metadata.reforgedPlayerMetadata).toBeDefined();
  expect(metadata.reforgedPlayerMetadata.length).toBeGreaterThan(0);
  expect(data.subheader.version).toBe(10100);
  expect(consoleLogSpy).not.toHaveBeenCalled();
});
```

Sources: [test/replays/200/replays.test.ts:98-111]()

## Test Coverage Mapping

The following diagram shows how test cases map to the different components of the w3gjs parser:

```mermaid
graph TD
    subgraph "Test Suite Components"
        Version132Tests["Version 1.32 Tests"]
        Version200Tests["Version 2.0 Tests"]
    end
    
    subgraph "Parser Components"
        W3GReplay["W3GReplay"]
        RawParser["RawParser"]
        MetadataParser["MetadataParser"]
        GameDataParser["GameDataParser"]
        ActionParser["ActionParser"]
        Player["Player"]
    end
    
    Version132Tests --> W3GReplay
    Version132Tests --> RawParser
    Version132Tests --> MetadataParser
    Version132Tests --> GameDataParser
    Version132Tests --> Player
    
    Version200Tests --> W3GReplay
    Version200Tests --> RawParser
    Version200Tests --> MetadataParser
    Version200Tests --> GameDataParser
    Version200Tests --> ActionParser
    Version200Tests --> Player
    
    subgraph "Test Categories"
        VersionTests["Version Detection Tests"]
        PlayerTests["Player Data Tests"]
        HeroTests["Hero & Ability Tests"]
        BuildingTests["Building & Unit Tests"]
        SettingsTests["Game Settings Tests"]
        ChatTests["Chat Message Tests"]
        WinnerTests["Winner Detection Tests"]
        ErrorTests["Error Handling Tests"]
    end
    
    VersionTests --> RawParser
    VersionTests --> MetadataParser
    
    PlayerTests --> MetadataParser
    PlayerTests --> Player
    
    HeroTests --> GameDataParser
    HeroTests --> ActionParser
    HeroTests --> Player
    
    BuildingTests --> GameDataParser
    BuildingTests --> ActionParser
    BuildingTests --> Player
    
    SettingsTests --> MetadataParser
    
    ChatTests --> GameDataParser
    
    WinnerTests --> Player
    WinnerTests --> GameDataParser
    
    ErrorTests --> RawParser
    ErrorTests --> MetadataParser
    ErrorTests --> GameDataParser
```

Sources: [test/replays/200/replays.test.ts](), [test/replays/132/replays.test.ts]()

## Test Replay Files

The test suite includes numerous replay files that represent different game versions, scenarios, and edge cases:

| Version | File Patterns | Purpose |
|---------|---------------|---------|
| 1.32    | `reforged*.w3g` | Testing Reforged replay format |
| 1.32    | `netease*.nwg` | Testing NetEase replay format |
| 1.32    | `*_vs_*.w3g` | Testing player matchups |
| 1.32    | `replay_*.w3g` | Testing specific game settings |
| 2.00    | `2.0.2-*.w3g` | Testing version 2.0.2 replay format |
| 2.00    | `goldmine test.w3g` | Testing specific game mechanics |
| 2.00    | `retrainingissues.w3g` | Testing hero ability retraining |

Sources: [test/replays/200/replays.test.ts](), [test/replays/132/replays.test.ts]()

## Event System Testing

The parser includes an event system that emits events during the parsing process. Tests verify that these events are correctly emitted:

```javascript
it("parse is a promise that resolves with parser output", async () => {
  const Parser = new W3GReplay();
  const timeslotBlocks = [];
  const metadataCallback = jest.fn();
  Parser.on("basic_replay_information", metadataCallback);
  Parser.on("gamedatablock", (block) => {
    if (block.id === 0x1f) {
      timeslotBlocks.push(block);
    }
  });
  // Test continues...
```

Sources: [test/replays/132/replays.test.ts:72-95](), [test/replays/132/replays.test.ts:97-111]()

## Testing Methodology

The w3gjs test suite uses a combination of:

1. **Unit Tests**: Testing specific parser functionality in isolation
2. **Integration Tests**: Testing the complete parsing pipeline
3. **Snapshot Tests**: Verifying complex data structures against stored snapshots
4. **Spy Tests**: Monitoring function calls and logging behavior

```mermaid
graph TD
    subgraph "Testing Methodology"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        SnapshotTests["Snapshot Tests"]
        SpyTests["Spy Tests"]
    end
    
    subgraph "Test Techniques"
        DirectAssertion["Direct Assertions
        expect(value).toBe(expected)"]
        
        StructureAssertion["Structure Assertions
        expect(object).toHaveProperty(key, value)"]
        
        ComplexAssertion["Complex Assertions
        expect(object).toEqual(complexObject)"]
        
        SnapshotMatching["Snapshot Matching
        expect(object).toMatchSnapshot()"]
        
        SpyVerification["Spy Verification
        expect(spy).toHaveBeenCalled()"]
    end
    
    UnitTests --> DirectAssertion
    UnitTests --> StructureAssertion
    
    IntegrationTests --> DirectAssertion
    IntegrationTests --> StructureAssertion
    IntegrationTests --> ComplexAssertion
    
    SnapshotTests --> SnapshotMatching
    
    SpyTests --> SpyVerification
    
    subgraph "Test Coverage Areas"
        VersionParsing["Version Parsing"]
        MetadataParsing["Metadata Parsing"]
        GameDataParsing["Game Data Parsing"]
        PlayerProcessing["Player Processing"]
        ErrorHandling["Error Handling"]
    end
    
    DirectAssertion --> VersionParsing
    DirectAssertion --> MetadataParsing
    
    StructureAssertion --> MetadataParsing
    StructureAssertion --> GameDataParsing
    StructureAssertion --> PlayerProcessing
    
    ComplexAssertion --> GameDataParsing
    ComplexAssertion --> PlayerProcessing
    
    SnapshotMatching --> PlayerProcessing
    
    SpyVerification --> ErrorHandling
```

Sources: [test/replays/200/replays.test.ts:6-7](), [test/replays/132/replays.test.ts:11-17](), [test/replays/132/replays.test.ts:127-129](), [test/replays/132/replays.test.ts:196-213]()

## Integration with Project Structure

The test suite is an integral part of the w3gjs development workflow, as shown in the package and CI/CD system diagram from the main architecture document. Tests are run automatically during continuous integration, ensuring that any changes to the parser maintain compatibility with all supported replay formats.

For more information about the replay example files used in testing, see [Example Replays](#6.2).

---

# Page: Example Replays

# Example Replays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/output.json](examples/output.json)
- [test/replays/130/__snapshots__/replays.test.ts.snap](test/replays/130/__snapshots__/replays.test.ts.snap)
- [test/replays/132/__snapshots__/replays.test.ts.snap](test/replays/132/__snapshots__/replays.test.ts.snap)
- [test/replays/200/2.0.2-FloTVSavedByWc3.w3g](test/replays/200/2.0.2-FloTVSavedByWc3.w3g)
- [test/replays/200/replays.test.ts](test/replays/200/replays.test.ts)

</details>



## Purpose

This document provides details about the example Warcraft 3 replay files (.w3g) included in the w3gjs library and how they're used for testing various parsing capabilities. These replay files serve as valuable test cases that verify the parser's ability to handle different game versions, player actions, and replay features. For information about the overall test structure, see [Test Structure](#6.1).

## Organization of Test Replays

The example replay files are organized by game version in the test directory structure. Each subdirectory corresponds to a specific Warcraft 3 game version or contains replays that test specific features.

```mermaid
flowchart TD
    TestDir["test/replays/"] --> Version200["200/"]
    TestDir --> Version132["132/"]
    TestDir --> Version130["130/"]
    
    Version200 --> GoldmineTest["goldmine test.w3g"]
    Version200 --> TempReplay["TempReplay.w3g"]
    Version200 --> RetrainingIssues["retrainingissues.w3g"]
    Version200 --> LANBots["2.0.2-LAN-bots.w3g"]
    Version200 --> Melee["2.0.2-Melee.w3g"]
    Version200 --> FloTV["2.0.2-FloTVSavedByWc3.w3g"]
    
    Version132 --> TwistedMeadows["twistedmeadows.w3g"]
    Version132 --> OtherReplays["Other version 1.32 replays..."]
    
    Version130 --> TwoonTwoReplays["2on2 replay files"]
```

Sources: [test/replays/200/replays.test.ts:1-131]()

## Replay File Characteristics

The example replays cover a wide range of Warcraft 3 game versions and scenarios to ensure the parser can handle various replay formats and features.

### Version 2.0.0+ Replays

| Replay File | Game Version | Purpose | Key Features |
|-------------|--------------|---------|--------------|
| goldmine test.w3g | 2.00 | Tests building detection | Verifies "build haunted gold mine" command is correctly added to player buildings |
| TempReplay.w3g | 2.00 | Tests custom map parsing | Custom map using UI components encoded in actions |
| retrainingissues.w3g | 2.00 | Tests hero ability retraining | Detects hero retraining and ability ordering |
| 2.0.2-LAN-bots.w3g | 2.0.2 | Tests Reforged metadata | Focuses on parsing Reforged player metadata |
| 2.0.2-Melee.w3g | 2.0.2 | Tests chat functionality | Checks chat message parsing and attribution |
| 2.0.2-FloTVSavedByWc3.w3g | 2.0.2 | Tests saved game | Checks parsing of a game saved with the WC3 client |

Sources: [test/replays/200/replays.test.ts:9-130]()

### Version 1.3x Replays

The repository also includes replays from version 1.30 and 1.32 to test backward compatibility of the parser with older replay formats.

Sources: [test/replays/130/__snapshots__/replays.test.ts.snap:1-599](), [test/replays/132/__snapshots__/replays.test.ts.snap:1-1035]()

## Replay File Format Analysis

The following diagram illustrates the main components present in a typical Warcraft 3 replay file that the parser extracts:

```mermaid
flowchart TD
    W3GFile["Warcraft 3 Replay (.w3g)"]
    
    W3GFile --> Header["Header Information"]
    W3GFile --> GameInfo["Game Information"]
    W3GFile --> PlayerData["Player Records"]
    W3GFile --> GameData["Game Data Blocks"]
    
    Header --> GameVersion["Game Version"]
    Header --> BuildNumber["Build Number"]
    
    GameInfo --> MapInfo["Map Information"]
    GameInfo --> GameSettings["Game Settings"]
    GameInfo --> GameOptions["Game Options"]
    
    PlayerData --> PlayerRecords["Player Information"]
    PlayerData --> SlotRecords["Slot Records"]
    PlayerData --> ReforgedData["Reforged Metadata"]
    
    GameData --> Actions["Player Actions"]
    GameData --> Chat["Chat Messages"]
    GameData --> TimeBlocks["Time Blocks"]
    
    Actions --> UnitCommands["Unit Commands"]
    Actions --> BuildOrders["Building Orders"]
    Actions --> HeroAbilities["Hero Abilities"]
    Actions --> ItemUsage["Item Usage"]
```

Sources: [test/replays/200/replays.test.ts:9-130](), [examples/output.json:1-1057]()

## Key Elements Extracted from Example Replays

The parser extracts and organizes various elements from the replay files, including:

### Player Actions and Statistics

```mermaid
classDiagram
    class "Player" {
        id: number
        name: string
        race: string
        raceDetected: string
        teamid: number
        color: string
        apm: number
        actions: object
        resourceTransfers: array
    }
    
    class "Actions" {
        timed: array
        assigngroup: number
        rightclick: number
        basic: number
        buildtrain: number
        ability: number
        item: number
        select: number
        removeunit: number
        subgroup: number
        selecthotkey: number
        esc: number
    }
    
    class "Buildings" {
        summary: object
        order: array
    }
    
    class "Units" {
        summary: object
        order: array
    }
    
    class "Heroes" {
        id: string
        level: number
        abilities: object
        abilityOrder: array
        retrainingHistory: array
    }
    
    "Player" --> "Actions"
    "Player" --> "Buildings"
    "Player" --> "Units" 
    "Player" --> "Heroes"
```

Sources: [examples/output.json:7-714](), [test/replays/132/__snapshots__/replays.test.ts.snap:3-622]()

### Game Environment Information

```mermaid
classDiagram
    class "ReplayData" {
        id: string
        gamename: string
        randomseed: number
        startSpots: number
        observers: array
        players: array
        matchup: string
        creator: string
        type: string
        chat: array
        map: object
        version: string
        buildNumber: number
        duration: number
        expansion: boolean
        settings: object
        parseTime: number
        winningTeamId: number
    }
    
    class "MapInfo" {
        path: string
        file: string
        checksum: string
        checksumSha1: string
    }
    
    class "GameSettings" {
        referees: boolean
        observerMode: string
        fixedTeams: boolean
        fullSharedUnitControl: boolean
        alwaysVisible: boolean
        hideTerrain: boolean
        mapExplored: boolean
        teamsTogether: boolean
        randomHero: boolean
        randomRaces: boolean
        speed: number
    }
    
    class "ChatMessage" {
        playerName: string
        playerId: number
        message: string
        mode: string
        timeMS: number
    }
    
    "ReplayData" --> "MapInfo": map
    "ReplayData" --> "GameSettings": settings
    "ReplayData" --> "ChatMessage": chat
```

Sources: [examples/output.json:1-1057]()

## Example Replay Features in Detail

### Hero Ability Tracking

The retrainingissues.w3g replay specifically tests the parser's ability to track hero ability learning, including when heroes retrain their abilities. This is essential for analyzing player strategies in competitive games.

```mermaid
sequenceDiagram
    participant Player
    participant Hero
    participant Ability
    
    Note over Player, Ability: Normal ability learning
    Player->>Hero: Learn ability "AHwe" at 125743ms
    Hero->>Ability: Record ability order
    Player->>Hero: Learn ability "AHab" at 167347ms
    Hero->>Ability: Record ability order
    
    Note over Player, Ability: Hero retraining
    Player->>Hero: Learn ability "AHmt" at 1211048ms
    Hero->>Ability: Record ability order
    Player->>Hero: Retrain abilities at 1399843ms
    Hero->>Ability: Record retraining event
    Player->>Hero: Learn new ability "AHbz" at 1443410ms
    Hero->>Ability: Record new ability order
```

Sources: [test/replays/200/replays.test.ts:27-96]()

### Chat Message Parsing

The 2.0.2-Melee.w3g replay tests the parser's ability to correctly extract and attribute chat messages, which can be important for community tools and moderation.

```mermaid
flowchart LR
    ChatBlock["Chat Data Block"] --> Parser["Chat Parser"]
    Parser --> PlayerID["Player ID Lookup"]
    PlayerID --> Message["Message Object Creation"]
    Message --> ChatLog["Chat Log Array"]
    
    subgraph "Chat Message Object"
        PlayerName["playerName: string"]
        ID["playerId: number"]
        Content["message: string"]
        Mode["mode: string (All/Team/Private)"]
        Time["timeMS: number"]
    end
```

Sources: [test/replays/200/replays.test.ts:113-123](), [examples/output.json:719-978]()

## Using Example Replays in Tests

The example replays are used in test cases to verify the parser's functionality. The following pattern is commonly used in tests:

1. Create a W3GReplay instance
2. Parse a specific replay file
3. Make assertions about the parsed data

Each test focuses on a specific feature or potential issue that the parser needs to handle correctly.

### Example: Testing Building Detection

Tests verify that specific buildings constructed during a game are correctly identified and tracked:

```
// Test for building detection
it("recognizes a 'build haunted gold mine' command correctly and adds it to the player's buildings", async () => {
  const test = await Parser.parse(path.resolve(__dirname, "goldmine test.w3g"));
  expect(test.players[0].buildings.summary).toHaveProperty("ugol", 1);
  expect(test.players[0].buildings.order).toEqual([{ id: "ugol", ms: 28435 }]);
});
```

Sources: [test/replays/200/replays.test.ts:9-13]()

### Example: Testing Chat Functionality

Tests ensure that chat messages are correctly parsed and attributed to players:

```
// Test for chat parsing
it("parses 2.0.2 melee replay with chat successfully and without logging errors", async () => {
  const parser = new W3GReplay();
  await parser.parse(path.resolve(__dirname, "2.0.2-Melee.w3g"));

  expect(parser.chatlog[0].playerId).toBe(1);
  expect(parser.chatlog[0].message).toBe("don't hurt me");
  expect(parser.chatlog[1].playerId).toBe(2);
  expect(parser.chatlog[1].message).toBe("no more");

  expect(consoleLogSpy).not.toHaveBeenCalled();
});
```

Sources: [test/replays/200/replays.test.ts:113-123]()

## Example Replay Output Structure

The parser generates a structured JSON output containing all the extracted data from a replay file. Below is a simplified representation of the output structure:

```mermaid
erDiagram
    REPLAY ||--o{ PLAYER : contains
    REPLAY ||--o{ CHAT-MESSAGE : contains
    REPLAY {
        string id
        string gamename
        string version
        number buildNumber
        number duration
        string matchup
        string type
        object map
        object settings
    }
    PLAYER {
        number id
        string name
        string race
        string raceDetected
        number teamid
        string color
        number apm
        object actions
        object buildings
        object units
        object items
        object upgrades
        array heroes
        array resourceTransfers
    }
    CHAT-MESSAGE {
        string playerName
        number playerId
        string message
        string mode
        number timeMS
    }
    PLAYER ||--o{ HERO : has
    PLAYER ||--o{ BUILDING : built
    PLAYER ||--o{ UNIT : trained
    PLAYER ||--o{ ITEM : acquired
    HERO {
        string id
        number level
        object abilities
        array abilityOrder
        array retrainingHistory
    }
    BUILDING {
        string id
        number ms
    }
    UNIT {
        string id
        number ms
    }
    ITEM {
        string id
        number ms
    }
```

Sources: [examples/output.json:1-1057]()

## Conclusion

The example replay files in the w3gjs repository provide comprehensive test cases for the various features of the Warcraft 3 replay parser. They cover different game versions, player actions, and special cases that the parser needs to handle correctly. These example replays are essential for ensuring the reliability and accuracy of the parsing functionality, as well as for demonstrating how to use the library.

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/testandbuild.yml](.github/workflows/testandbuild.yml)
- [.github/workflows/typedoc.yml](.github/workflows/typedoc.yml)
- [.gitignore](.gitignore)
- [.prettierignore](.prettierignore)
- [eslint.config.mjs](eslint.config.mjs)
- [package-lock.json](package-lock.json)
- [tsconfig.json](tsconfig.json)

</details>



This document provides a comprehensive guide for developers who want to contribute to the w3gjs project. It covers the development environment setup, workflow processes, code standards, and CI/CD pipeline configuration. For information about the system architecture and parser components, see [System Architecture](#2).

## Development Environment Setup

### Prerequisites

To contribute to w3gjs, you need the following prerequisites:

- Node.js >= 18.x
- npm (usually comes with Node.js)
- Git

### Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/PBug90/w3gjs.git
   cd w3gjs
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Run tests to verify your setup:
   ```bash
   npm test
   ```

Sources: [package-lock.json:30-32](), [.github/workflows/testandbuild.yml:7-9]()

## Development Workflow

### Standard Development Process

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Create Feature Branch"]
    C --> D["Make Code Changes"]
    D --> E["Run Linting"]
    E --> F["Run Tests"]
    F --> G{"Tests Pass?"}
    G -->|"No"| D
    G -->|"Yes"| H["Build Project"]
    H --> I["Create Pull Request"]
    I --> J["CI Pipeline Runs"]
    J --> K["Code Review"]
    K --> L["Merge to Master"]
```

### Development Commands

| Command | Description |
|---------|-------------|
| `npm run lint` | Run ESLint to check code quality |
| `npm test` | Run Jest tests |
| `npm run test:coverage` | Run tests with coverage report |
| `npm run build` | Build the project for distribution |

Sources: [.github/workflows/testandbuild.yml:15-22](), [.github/workflows/publish.yml:15-18]()

## Project Structure

The project follows a structured organization pattern for TypeScript projects:

```mermaid
graph TD
    subgraph "Project Structure"
        Root["Root Directory"] --- SrcDir["src/"]
        Root --- TestDir["test/"]
        Root --- DistDir["dist/"]
        Root --- ConfigFiles["Configuration Files"]
        
        SrcDir --- ParsersDir["Parser Components"]
        SrcDir --- ModelsDir["Data Models"]
        SrcDir --- UtilsDir["Utilities"]
        
        TestDir --- UnitTests["Unit Tests"]
        TestDir --- Fixtures["Test Fixtures"]
        
        DistDir --- LibDir["dist/lib/"]
        DistDir --- TypesDir["dist/types/"]
        
        ConfigFiles --- TSConfig["tsconfig.json"]
        ConfigFiles --- ESLintConfig["eslint.config.mjs"]
        ConfigFiles --- PackageJSON["package.json"]
    end
```

### Key Directories

- `src/`: Source TypeScript files
- `test/`: Unit tests and test fixtures
- `dist/`: Compiled output (generated during build)
  - `dist/lib/`: JavaScript output files
  - `dist/types/`: TypeScript declaration files

Sources: [tsconfig.json:14-15](), [tsconfig.json:22](), [.gitignore:1-12]()

## Code Standards and Formatting

### TypeScript Configuration

The project uses TypeScript with the following key configurations:

- Module resolution: node16
- Target: ES2022
- Strict type checking enabled
- Declaration files generation
- Source maps for debugging

### Linting and Formatting

Code quality is maintained through ESLint and Prettier:

- ESLint enforces TypeScript best practices
- Prettier ensures consistent code formatting
- Console logging is restricted (`console.log` is not allowed)
- Unused variables are flagged as errors

```mermaid
graph LR
    subgraph "Code Quality Tools"
        Dev["Developer"] -- "Writes Code" --> Code["TypeScript Code"]
        Code -- "Validated By" --> ESLint["ESLint"]
        Code -- "Formatted By" --> Prettier["Prettier"]
        ESLint -- "Rules In" --> ESLintConfig["eslint.config.mjs"]
        Prettier -- "Config In" --> PrettierConfig["package.json"]
        
        ESLint --> TSRules["TypeScript Rules"]
        ESLint --> StyleRules["Style Rules"]
        
        TSRules -- "Enforces" --> TypeSafety["Type Safety"]
        StyleRules -- "Enforces" --> CodeStyle["Code Consistency"]
    end
```

Sources: [tsconfig.json:2-20](), [eslint.config.mjs:18-57](), [.prettierignore:1-4]()

## CI/CD Pipeline

The project uses GitHub Actions for continuous integration and deployment, running on every push and pull request.

### Test and Build Workflow

```mermaid
flowchart TD
    subgraph "Test and Build Workflow"
        Push["Code Push/PR"] --> Checkout["Checkout Code"]
        Checkout --> Setup["Setup Node.js Environment"]
        Setup --> Install["Install Dependencies"]
        Install --> Lint["Run Linting"]
        Lint --> Test["Run Tests with Coverage"]
        Test --> Build["Build Project"]
    end
```

The test and build workflow:
- Runs on multiple Node.js versions (18.x, 19.x, 20.x, 21.x, 22.x)
- Ensures code quality through linting
- Verifies test coverage
- Confirms the project builds successfully

### Publishing Workflow

```mermaid
flowchart TD
    subgraph "Publishing Workflow"
        PushMaster["Push to Master"] --> Checkout["Checkout Code"]
        Checkout --> Setup["Setup Node.js"]
        Setup --> Install["Install Dependencies"]
        Install --> Lint["Run Linting"]
        Lint --> Test["Run Tests"]
        Test --> Build["Build Project"]
        Build --> Publish["Publish to npm"]
    end
```

The publishing workflow:
- Triggers automatically on pushes to the master branch
- Publishes the package to npm after successful tests and build
- Requires an NPM token stored in GitHub secrets

### Documentation Generation

```mermaid
flowchart TD
    subgraph "Documentation Workflow"
        PushMaster["Push to Master"] --> Checkout["Checkout Code"]
        Checkout --> Setup["Setup Node.js"]
        Setup --> InstallTypedoc["Install TypeDoc"]
        InstallTypedoc --> Install["Install Dependencies"]
        Install --> Generate["Generate Documentation"]
        Generate --> Deploy["Deploy to GitHub Pages"]
    end
```

The documentation workflow:
- Generates API documentation using TypeDoc
- Publishes documentation to GitHub Pages
- Makes documentation available at the project's GitHub Pages URL

Sources: [.github/workflows/testandbuild.yml:1-25](), [.github/workflows/publish.yml:1-22](), [.github/workflows/typedoc.yml:1-22]()

## Contributing Guidelines

### Pull Request Process

1. Fork the repository and create a feature branch
2. Make your changes with appropriate tests
3. Ensure all tests pass and linting is clean
4. Submit a pull request with a clear description of changes
5. Address any feedback from code reviews

### Code Requirements

- All new code must have associated tests
- Maintain or improve test coverage
- Follow the established coding style
- Update documentation for new features or changes
- Ensure compatibility with all supported Node.js versions

### Common Development Tasks

| Task | Description | Command |
|------|-------------|---------|
| Adding a new parser component | Create a new parser for a specific replay data type | Add file to `src/` and corresponding test in `test/` |
| Modifying an existing parser | Update parsing logic for existing components | Update parser implementation and corresponding tests |
| Updating game data mappings | Add or modify game entity mappings | Update mapping files and add tests for new entities |
| Fixing bugs | Address reported issues | Add regression test and fix the issue |

## Debugging and Testing

### Running Specific Tests

```bash
npm test -- -t "test name pattern"
```

### Debugging

- Use source maps for debugging
- Add breakpoints in your IDE
- Examine test fixtures for example replay data

### Test Coverage

The project aims to maintain high test coverage, which is verified in the CI pipeline. Coverage reports are generated with:

```bash
npm run test:coverage
```

Sources: [.github/workflows/testandbuild.yml:17]()

## Project Configuration Details

### TypeScript Configuration

The TypeScript configuration in `tsconfig.json` specifies:

- ES2022 as the target runtime
- Node.js module system
- Strict type checking
- Declaration file generation
- Source map generation for debugging

### ESLint Rules

Key ESLint rules include:

- No console logs (except warnings and errors)
- No unused variables
- TypeScript best practices
- Code formatting via Prettier integration

### Dependencies

The project has minimal runtime dependencies:
- `protobufjs`: Used for protocol buffer parsing

Development dependencies include:
- TypeScript toolchain
- Jest testing framework
- ESLint and Prettier for code quality
- CI/CD tooling

Sources: [tsconfig.json:2-20](), [eslint.config.mjs:42-54](), [package-lock.json:11-32]()

## Version Management

The project follows semantic versioning:
- Major version: Breaking changes
- Minor version: New features, no breaking changes
- Patch version: Bug fixes, no new features or breaking changes

When contributing, consider which type of version change your contribution will require.

## Community Resources

- GitHub Issues: For bug reports and feature requests
- Pull Requests: For code contributions
- Documentation: Generated API docs on GitHub Pages

By following these guidelines, you can effectively contribute to the w3gjs project while maintaining its quality and consistency.

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eslint.config.mjs](eslint.config.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document outlines the configuration setup of the w3gjs project - a Warcraft 3 replay parser written in TypeScript. It covers the build system, code quality tools, and project dependencies that form the development environment. For information about the CI/CD pipeline, see [CI/CD Pipeline](#7.2).

## Overview of Configuration Files

The w3gjs project relies on several configuration files that define its build process, code quality standards, and dependency management:

```mermaid
flowchart TD
    subgraph "Project Configuration Files"
        package["package.json\nProject metadata & scripts"]
        tsconfig["tsconfig.json\nTypeScript compilation"]
        eslint["eslint.config.mjs\nCode linting rules"]
        jest["test/jest.config.js\nTest framework"]
        prettier["Prettier settings\n.prettierrc (implicit)"]
    end

    package --> dependencies["Runtime & Dev Dependencies"]
    package --> scripts["Build & Test Scripts"]
    
    tsconfig --> compiler["TypeScript Compiler"]
    eslint --> linter["ESLint Linter"]
    prettier --> formatter["Code Formatter"]
    jest --> testRunner["Jest Test Runner"]
    
    compiler --> output["Generated Output\n- dist/lib/\n- dist/types/"]
    linter --> codeQuality["Code Quality Enforcement"]
    formatter --> codeStyle["Consistent Code Style"]
    testRunner --> testResults["Test Results & Coverage"]
```

Sources: [package.json:1-57](), [tsconfig.json:1-23](), [eslint.config.mjs:1-58]()

## Package and Project Metadata

The core project metadata is defined in `package.json`, which specifies the package name, version, description, and entry points:

| Property | Value | Description |
|----------|-------|-------------|
| Name | w3gjs | Package name on npm |
| Version | 3.0.0 | Current version |
| Description | A native JavaScript WarCraft 3 replay parser implementation | Project purpose |
| Main | dist/lib/index.js | CommonJS entry point |
| Module | dist/W3GReplay.es5.js | ES module entry point |
| Types | dist/types/index.d.ts | TypeScript type definitions |
| Engine Requirement | Node.js >=18.x | Minimum Node.js version |
| License | MIT | Open source license |

Sources: [package.json:1-14](), [package.json:41-56]()

## Build System Configuration

### TypeScript Configuration

The project uses TypeScript for type safety and modern JavaScript features. The TypeScript configuration is defined in `tsconfig.json`:

```mermaid
flowchart LR
    subgraph "TypeScript Configuration"
        direction TB
        tsconfig["tsconfig.json"]
        tsconfig --> compiler["tsc"]

        subgraph "Source Code"
            srcFiles["Source Files\nsrc/"]
        end

        subgraph "Compilation Options"
            target["Target: ES2022"]
            module["Module: Node16"]
            strict["Strict Type Checking"]
            sourceMap["Source Maps"]
            declaration["Type Declarations"]
        end
        
        subgraph "Output"
            lib["JavaScript Files\ndist/lib/"]
            types["Type Definitions\ndist/types/"]
        end
    end

    srcFiles --> compiler
    compiler --> lib
    compiler --> types
    
    target --> compiler
    module --> compiler
    strict --> compiler
    sourceMap --> compiler
    declaration --> compiler
```

Sources: [tsconfig.json:1-23]()

Key TypeScript configuration options:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| moduleResolution | node16 | How modules are resolved |
| target | es2022 | JavaScript version to compile to |
| strict | true | Enables strict type checking |
| sourceMap | true | Generates source maps for debugging |
| declaration | true | Generates TypeScript declaration files |
| declarationDir | dist/types | Output directory for declarations |
| outDir | dist/lib | Output directory for compiled code |
| isolatedModules | true | Ensures each file can be transpiled independently |

Sources: [tsconfig.json:2-20]()

## Code Quality Tools

The project maintains code quality through linting and formatting tools:

### ESLint Configuration

ESLint is configured using the modern flat configuration format in `eslint.config.mjs`:

```mermaid
flowchart TD
    subgraph "ESLint Configuration"
        eslintConfig["eslint.config.mjs"]
        tsPlugin["TypeScript ESLint Plugin"]
        prettierPlugin["Prettier ESLint Plugin"]
        tsParser["TypeScript Parser"]
        
        eslintConfig --> tsPlugin
        eslintConfig --> prettierPlugin
        eslintConfig --> tsParser
        
        subgraph "Rules"
            noConsole["No console.log\n(Only warn/error allowed)"]
            noUnusedVars["No unused variables"]
            typescriptRules["TypeScript recommended rules"]
            prettierRules["Prettier formatting rules"]
        end
        
        tsPlugin --> typescriptRules
        prettierPlugin --> prettierRules
        eslintConfig --> noConsole
        eslintConfig --> noUnusedVars
    end
```

Sources: [eslint.config.mjs:1-58]()

Key ESLint configurations:

- Uses the new ESLint flat config format
- Extends TypeScript ESLint and Prettier recommended configurations
- Custom rules:
  - Disallows `console.log` (only `console.warn` and `console.error` allowed)
  - Strict unused variable checking with rest sibling ignoring

### NPM Scripts

The project defines several scripts in `package.json` to run tests, linting, and build processes:

| Script | Command | Purpose |
|--------|---------|---------|
| test | jest --config test/jest.config.js | Run tests |
| test:coverage | jest --collectCoverage --config test/jest.config.js | Run tests with coverage reporting |
| lint | eslint --ext .ts,.js src/ test/ && prettier --check . | Check code quality and formatting |
| lint:fix | eslint --ext .jsx,.js src/** --fix | Automatically fix linting issues |
| build | tsc | Compile TypeScript to JavaScript |

Sources: [package.json:15-21]()

## Dependencies

### Runtime Dependencies

The project has minimal runtime dependencies:

```mermaid
flowchart LR
    w3gjs["w3gjs\nWarcraft 3 Replay Parser"]
    protobuf["protobufjs\nProtocol Buffers for JavaScript"]
    
    w3gjs --> protobuf
```

Sources: [package.json:22-24]()

The single runtime dependency is:

- **protobufjs** (^7.4.0): Used for Protocol Buffer serialization and deserialization, likely for handling binary data in replay files

### Development Dependencies

The project uses several development dependencies for testing, linting, and type checking:

```mermaid
flowchart TD
    subgraph "Development Dependencies"
        typescript["typescript\nLanguage & Compiler"]
        eslint["eslint\nLinting"]
        prettier["prettier\nFormatting"]
        jest["jest\nTesting"]
        tsJest["ts-jest\nTypeScript Testing"]
        
        subgraph "ESLint Ecosystem"
            eslintTS["@typescript-eslint/*\nTypeScript Rules"]
            eslintPrettier["eslint-config-prettier\nPrettier Integration"]
            eslintPlugin["eslint-plugin-prettier\nPrettier Rules"]
            eslintJs["@eslint/js\nJS Config"]
            eslintRc["@eslint/eslintrc\nConfig Compatibility"]
        end
        
        subgraph "TypeScript Support"
            nodeTypes["@types/node\nNode.js Types"]
            jestTypes["@types/jest\nJest Types"]
        end
    end
    
    eslint --> eslintTS
    eslint --> eslintPrettier
    eslint --> eslintPlugin
    eslint --> eslintJs
    eslint --> eslintRc
    
    jest --> tsJest
    typescript --> nodeTypes
    jest --> jestTypes
```

Sources: [package.json:25-40]()

Key development dependencies include:

- **typescript** (^5.6.3): TypeScript language and compiler
- **eslint** (^9.24.0): Code linting tool with various plugins
- **prettier** (^3.3.3): Code formatting tool
- **jest** (^29.7.0): Testing framework
- **ts-jest** (^29.2.5): TypeScript support for Jest
- Various type definitions (@types/*)

## Build and Test Process

The overall build and test process combines these configuration files:

```mermaid
flowchart TB
    sourceFiles["Source Files\n.ts"]
    
    subgraph "Development Workflow"
        lint["Lint\nESLint + Prettier"]
        test["Test\nJest"]
        build["Build\nTypeScript"]
    end
    
    sourceFiles --> lint
    sourceFiles --> test
    sourceFiles --> build
    
    lint --> |"npm run lint"| lintResults["Linting Results"]
    test --> |"npm run test"| testResults["Test Results"]
    build --> |"npm run build"| distFiles["Distribution Files\ndist/"]
    
    config1["eslint.config.mjs"] --> lint
    config2["test/jest.config.js"] --> test
    config3["tsconfig.json"] --> build
    
    distFiles --> |"Main"| commonJs["CommonJS Module\ndist/lib/index.js"]
    distFiles --> |"Module"| esModule["ES Module\ndist/W3GReplay.es5.js"]
    distFiles --> |"Types"| typeDeclarations["Type Declarations\ndist/types/index.d.ts"]
```

Sources: [package.json:15-21](), [tsconfig.json:1-23](), [eslint.config.mjs:1-58]()

## Node.js Requirements

The project requires Node.js version 18 or higher, as specified in the `engines` field in `package.json`. This ensures compatibility with modern JavaScript features and improved performance.

Sources: [package.json:12-14]()

## Conclusion

The w3gjs project uses a modern TypeScript-based build system with comprehensive code quality tools. The configuration is streamlined to support development, testing, and deployment of the library.

The project's minimal runtime dependencies (only protobufjs) and focused development dependencies demonstrate a lean approach to creating a specialized parser for Warcraft 3 replay files.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/testandbuild.yml](.github/workflows/testandbuild.yml)
- [.github/workflows/typedoc.yml](.github/workflows/typedoc.yml)
- [.gitignore](.gitignore)
- [.prettierignore](.prettierignore)

</details>



This page documents the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the w3gjs project. It covers the GitHub Actions workflows that automate testing, building, documentation generation, and package publishing. For information about project configuration, see [Project Configuration](#7.1).

## Overview

The w3gjs project utilizes GitHub Actions to automate its CI/CD processes. The pipeline consists of three main workflows that handle different aspects of the development lifecycle:

1. Test and Build workflow
2. Package Publishing workflow
3. Documentation Generation workflow

These workflows ensure code quality, facilitate reliable releases, and keep documentation up-to-date.

```mermaid
flowchart TB
    subgraph "CI/CD Pipeline"
        direction TB
        
        subgraph "Triggers"
            push["Push Event"]
            pr["Pull Request"]
        end
        
        subgraph "Workflows"
            test["testandbuild.yml\nTest & Build"]
            publish["publish.yml\nPublish to npm"]
            docs["typedoc.yml\nGenerate Docs"]
        end
        
        subgraph "Outputs"
            npmPackage["npm Package"]
            apiDocs["API Documentation\n(GitHub Pages)"]
            codeCoverage["Code Coverage\nMetrics"]
        end
        
        push --> test
        pr --> test
        
        push -- "to master branch" --> publish
        push -- "to master branch" --> docs
        
        test --> codeCoverage
        publish --> npmPackage
        docs --> apiDocs
    end
```

Sources: [.github/workflows/testandbuild.yml](), [.github/workflows/publish.yml](), [.github/workflows/typedoc.yml]()

## Workflow Details

### Test and Build Workflow

The Test and Build workflow runs on every push and pull request, ensuring code quality and compatibility across multiple Node.js versions.

```mermaid
flowchart TB
    start["Trigger: Push/PR"]
    -->checkout["Checkout Repository"]
    -->setup["Setup Node.js\n(Multiple Versions)"]
    -->install["npm install"]
    -->lint["npm run lint\nESLint + Prettier"]
    -->test["npm run test:coverage\nJest Tests"]
    -->coverage["Submit Coverage\nto QLTY"]
    -->build["npm run build\nTypeScript Compilation"]
    -->end["Pipeline Complete"]
```

#### Key Features:

- **Multi-version Testing**: Tests across multiple Node.js versions (18.x to 22.x) to ensure compatibility
- **Linting**: Ensures code adheres to style guidelines using ESLint and Prettier
- **Test Coverage**: Runs tests with coverage reporting
- **Coverage Reporting**: Submits coverage reports to a third-party service (QLTY)

Sources: [.github/workflows/testandbuild.yml:4-24]()

### Package Publishing Workflow

The Publish workflow automatically publishes the package to npm when changes are pushed to the master branch.

```mermaid
flowchart TB
    start["Trigger: Push to master"]
    -->checkout["Checkout Repository"]
    -->setup["Setup Node.js 18"]
    -->install["npm install"]
    -->lint["npm run lint"]
    -->test["npm test"]
    -->build["npm run build"]
    -->publish["Publish to npm\nusing npm-publish action"]
    -->end["Package Published"]
```

#### Key Features:

- **Automated Publishing**: Automatically publishes to npm when changes are merged to master
- **Quality Gates**: Ensures linting and tests pass before publishing
- **NPM Authentication**: Uses secure token authentication with npm
- **Production Build**: Creates optimized production build before publishing

Sources: [.github/workflows/publish.yml:1-22]()

### Documentation Generation Workflow

The TypeDoc workflow generates API documentation and deploys it to GitHub Pages whenever changes are pushed to the master branch.

```mermaid
flowchart TB
    start["Trigger: Push to master"]
    -->checkout["Checkout Repository"]
    -->setup["Setup Node.js 16"]
    -->install_typedoc["Install TypeDoc & TypeScript"]
    -->install_deps["npm install"]
    -->generate["Generate Documentation\nwith TypeDoc"]
    -->nojekyll["Create .nojekyll file"]
    -->deploy["Deploy to GitHub Pages\n(gh-pages branch)"]
    -->end["Documentation Updated"]
```

#### Key Features:

- **API Documentation**: Automatically generates TypeDoc documentation from source code
- **GitHub Pages Integration**: Deploys documentation to GitHub Pages
- **Jekyll Bypass**: Creates .nojekyll file to prevent Jekyll processing
- **Branch-based Deployment**: Uses the gh-pages branch for documentation hosting

Sources: [.github/workflows/typedoc.yml:1-22]()

## Workflow Artifacts

The CI/CD pipeline produces several important artifacts:

| Artifact | Description | Generated By | Location |
|----------|-------------|--------------|----------|
| npm Package | Published package on npm registry | publish.yml | npm registry (@pbug90/w3gjs) |
| API Documentation | TypeDoc-generated API reference | typedoc.yml | GitHub Pages (gh-pages branch) |
| Code Coverage Reports | Test coverage metrics | testandbuild.yml | QLTY dashboard |
| Build Artifacts | Compiled JavaScript files | testandbuild.yml, publish.yml | dist/ directory |

Sources: [.github/workflows/testandbuild.yml](), [.github/workflows/publish.yml](), [.github/workflows/typedoc.yml](), [.gitignore:8]()

## CI/CD Configuration Components

The following diagram shows how the configuration files relate to different parts of the CI/CD system:

```mermaid
graph LR
    subgraph "GitHub Actions"
        testandbuild["testandbuild.yml"]
        publish["publish.yml"]
        typedoc["typedoc.yml"]
    end
    
    subgraph "Project Configuration"
        gitignore[".gitignore"]
        prettierignore[".prettierignore"]
        packagejson["package.json\n(scripts, dependencies)"]
    end
    
    testandbuild -- "uses" --> packagejson
    publish -- "uses" --> packagejson
    typedoc -- "uses" --> packagejson
    
    gitignore -- "ignores" --> buildOutput["dist/\n(build output)"]
    gitignore -- "ignores" --> coverageOutput["coverage/\n(test coverage)"]
    gitignore -- "ignores" --> docOutput["doc/\n(generated docs)"]
    
    prettierignore -- "excludes" --> coverageOutput
    prettierignore -- "excludes" --> docOutput
```

Sources: [.github/workflows/testandbuild.yml](), [.github/workflows/publish.yml](), [.github/workflows/typedoc.yml](), [.gitignore](), [.prettierignore]()

## Integration with Development Workflow

The CI/CD pipeline integrates with the development workflow in the following way:

1. **Feature Development**:
   - Developer creates a branch
   - Push triggers test and build workflow
   - Feedback on test failures/successes provided

2. **Pull Request Creation**:
   - PR creation triggers test and build workflow
   - Code review can proceed with confidence knowing tests pass

3. **Merge to Master**:
   - Merging PR to master triggers all three workflows
   - Package is automatically published to npm if tests pass
   - Documentation is automatically updated

This integration ensures that code quality is maintained throughout the development lifecycle and that releases and documentation updates happen automatically.

Sources: [.github/workflows/testandbuild.yml:2](), [.github/workflows/publish.yml:1-4](), [.github/workflows/typedoc.yml:1-4]()

## Environment Secrets

The CI/CD pipeline uses several environment secrets to securely authenticate with external services:

| Secret | Purpose | Used In |
|--------|---------|---------|
| `NPM_TOKEN` | Authenticates with npm registry for publishing | publish.yml |
| `QLTY_COVERAGE_TOKEN` | Authenticates with QLTY service for coverage reporting | testandbuild.yml |

These secrets are stored in the GitHub repository settings and are securely passed to the workflows when needed.

Sources: [.github/workflows/publish.yml:21](), [.github/workflows/testandbuild.yml:20]()

## Excluded Files

Certain files and directories are excluded from the CI/CD processes through configuration in `.gitignore` and `.prettierignore`:

- Build outputs (`dist/`)
- Code coverage reports (`coverage/`)
- Generated documentation (`doc/`)
- Node modules (`node_modules/`)
- Various temporary and configuration files

Sources: [.gitignore:1-12](), [.prettierignore:1-4]()

---

# Page: Version History and Changelog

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