<!-- source: DeepWiki mcp.deepwiki.com · repo dotabuff/manta · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [manta_test.go](manta_test.go)
- [parser.go](parser.go)
- [sendtable.go](sendtable.go)

</details>



## Purpose and Scope

Manta is a comprehensive Dota 2 replay parser written in Go, designed to extract structured data from Source 2 (Dota 2 Reborn) replay files. This parser provides low-level access to game events, entity states, combat logs, and protocol buffer messages contained within `.dem` replay files. The system is built around an event-driven callback architecture that allows users to register handlers for specific message types and game events.

This document covers the overall architecture and system design of the manta parser. For detailed information about individual components, see [Core Parser Architecture](#2), [Protocol Buffer Messages](#3), and [Utilities and Low-Level Components](#4). For development and testing procedures, see [Development and Testing](#5).

## System Architecture Overview

Manta implements a multi-layered parsing architecture that transforms binary replay data into structured game events through a series of processing stages.

### Core System Components

```mermaid
graph TB
    subgraph "External Interface"
        ReplayFile["Replay File (.dem)"]
        UserApp["User Application"]
    end
    
    subgraph "Core Parser Layer"
        Parser["Parser struct<br/>(parser.go)"]
        Callbacks["Callbacks struct<br/>(callback system)"]
        StreamParser["NewStreamParser()<br/>Start()"]
    end
    
    subgraph "Data Processing Pipeline"
        BinaryReader["Binary Reader<br/>(stream processing)"]
        DemoPacket["Demo Packet Processing<br/>(message extraction)"]
        StringTables["String Table Management<br/>(stringTables)"]
    end
    
    subgraph "Protocol Buffer Layer"
        ProtoMessages["Protocol Buffer Messages<br/>(dota package)"]
        MessageTypes["CDemoPacket<br/>CSVCMsg_*<br/>CDOTAUserMsg_*"]
    end
    
    subgraph "Game State Management"
        Entities["Entity System<br/>(entities map)"]
        GameEvents["Game Events<br/>(gameEventHandlers)"]
        Serializers["Send Tables<br/>(serializers map)"]
    end
    
    ReplayFile --> StreamParser
    StreamParser --> Parser
    Parser --> Callbacks
    Parser --> BinaryReader
    BinaryReader --> DemoPacket
    DemoPacket --> ProtoMessages
    ProtoMessages --> MessageTypes
    Parser --> StringTables
    Parser --> Entities
    Parser --> GameEvents
    Parser --> Serializers
    Callbacks --> UserApp
    Entities --> UserApp
    GameEvents --> UserApp
```

Sources: [parser.go:1-250](), [manta_test.go:1-769](), [README.md:1-94]()

### Data Flow Architecture

The parsing process follows a structured pipeline from raw binary data to structured game events:

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Parser as "Parser.Start()"
    participant Stream as "stream.readOuterMessage()"
    participant Callbacks as "Callbacks.callByDemoType()"
    participant Handlers as "Message Handlers"
    participant Events as "Game Events"
    
    App->>Parser: "NewStreamParser(reader)"
    App->>Parser: "Register callbacks"
    App->>Parser: "Start()"
    
    loop "For each message in replay"
        Parser->>Stream: "readOuterMessage()"
        Stream-->>Parser: "outerMessage{tick, typeId, data}"
        Parser->>Callbacks: "callByDemoType(typeId, data)"
        Callbacks->>Handlers: "Execute registered handlers"
        Handlers->>Events: "Process entities/game events"
        Events-->>App: "Callback execution"
    end
    
    Parser-->>App: "Parsing complete"
```

Sources: [parser.go:118-158](), [parser.go:194-244]()

## Core Parser Components

### Parser Struct

The `Parser` struct serves as the central orchestrator for replay parsing, maintaining game state and coordinating message processing:

| Component | Type | Purpose |
|-----------|------|---------|
| `Callbacks` | `*Callbacks` | Message handler registration and dispatch |
| `Tick` | `uint32` | Current game tick |
| `NetTick` | `uint32` | Current network tick |
| `GameBuild` | `uint32` | Game build version |
| `entities` | `map[int32]*Entity` | Active game entities |
| `stringTables` | `*stringTables` | String table storage |
| `serializers` | `map[string]*serializer` | Entity serialization schemas |

Sources: [parser.go:16-51]()

### Message Processing System

```mermaid
graph LR
    subgraph "Message Types"
        DemoPacket["CDemoPacket<br/>CDemoSignonPacket"]
        FullPacket["CDemoFullPacket"]
        StringTable["CSVCMsg_CreateStringTable<br/>CSVCMsg_UpdateStringTable"]
        ServerInfo["CSVCMsg_ServerInfo"]
        GameEvents["CMsgSource1LegacyGameEvent"]
    end
    
    subgraph "Internal Handlers"
        onCDemoPacket["onCDemoPacket()"]
        onCDemoFullPacket["onCDemoFullPacket()"]
        onStringTable["onCSVCMsg_CreateStringTable()<br/>onCSVCMsg_UpdateStringTable()"]
        onServerInfo["onCSVCMsg_ServerInfo()"]
        onGameEvent["onCMsgSource1LegacyGameEvent()"]
    end
    
    subgraph "Processing Results"
        NetMessages["Network Messages"]
        EntityUpdates["Entity Updates"]
        StringTableUpdates["String Table Updates"]
        GameEventDispatch["Game Event Dispatch"]
    end
    
    DemoPacket --> onCDemoPacket
    FullPacket --> onCDemoFullPacket
    StringTable --> onStringTable
    ServerInfo --> onServerInfo
    GameEvents --> onGameEvent
    
    onCDemoPacket --> NetMessages
    onCDemoFullPacket --> EntityUpdates
    onStringTable --> StringTableUpdates
    onGameEvent --> GameEventDispatch
```

Sources: [parser.go:96-107]()

## Protocol Buffer Integration

Manta processes protocol buffer messages from the `dota` package, which contains auto-generated message definitions for Dota 2's communication protocol:

### Message Category Distribution

| Category | Key Message Types | Usage |
|----------|------------------|--------|
| Demo Messages | `CDemoPacket`, `CDemoFullPacket`, `CDemoFileInfo` | Core replay structure |
| Network Messages | `CNETMsg_Tick`, `CSVCMsg_*` | Network communication |
| User Messages | `CDOTAUserMsg_*` | Game-specific events |
| Entity Messages | `CSVCMsg_PacketEntities` | Entity state updates |

Sources: [parser.go:8](), [manta_test.go:7]()

## Testing and Validation Framework

The parser includes comprehensive test coverage with real replay scenarios:

### Test Scenario Structure

```mermaid
graph TD
    subgraph "Test Scenarios"
        TestStruct["testScenario struct"]
        MatchData["Match ID + Replay URL"]
        Expectations["Expected Values"]
    end
    
    subgraph "Validation Metrics"
        EntityEvents["expectEntityEvents"]
        CombatLog["expectCombatLogDamage<br/>expectCombatLogHealing<br/>expectCombatLogDeaths"]
        UnitOrders["expectUnitOrderEvents"]
        PlayerData["expectPlayer6Name<br/>expectPlayer6Steamid"]
        HeroData["expectHeroEntityName<br/>expectHeroEntityMana"]
    end
    
    subgraph "Test Execution"
        BenchTests["BenchmarkMatch*"]
        UnitTests["TestMatch*"]
        ParallelExec["t.Parallel()"]
    end
    
    TestStruct --> MatchData
    TestStruct --> Expectations
    Expectations --> EntityEvents
    Expectations --> CombatLog
    Expectations --> UnitOrders
    Expectations --> PlayerData
    Expectations --> HeroData
    
    TestStruct --> BenchTests
    TestStruct --> UnitTests
    UnitTests --> ParallelExec
```

Sources: [manta_test.go:60-79](), [manta_test.go:601-768]()

## Usage Patterns

### Basic Parser Initialization

The typical usage pattern follows these steps:

1. **Parser Creation**: Use `NewStreamParser(io.Reader)` to create a parser instance
2. **Callback Registration**: Register handlers for specific message types using `parser.Callbacks.On*()` methods
3. **Entity Handlers**: Register entity and game event handlers using `parser.OnEntity()` and `parser.OnGameEvent()`
4. **Parsing Execution**: Call `parser.Start()` to begin processing the replay

### Message Handler Registration

The callback system supports registration for various message types:

```go
// Example callback registrations from test scenarios
parser.Callbacks.OnCDOTAUserMsg_SpectatorPlayerUnitOrders(handler)
parser.Callbacks.OnCDemoFileInfo(handler)
parser.OnEntity(entityHandler)
parser.OnGameEvent("dota_combatlog", gameEventHandler)
```

Sources: [manta_test.go:610-613](), [manta_test.go:672-731](), [README.md:28-51]()

## Build and Development Integration

The parser integrates with protocol buffer generation and continuous integration:

### Build System Components

| Component | Purpose | Command |
|-----------|---------|---------|
| Protocol Buffer Updates | Download and process Dota 2 proto files | `make update-protobufs` |
| Code Generation | Generate callback handlers | `make generate` |
| Testing | Run comprehensive test suite | `make test` |
| Benchmarking | Performance testing | `make bench` |

Sources: [Makefile:30-53](), [.github/workflows/ci.yml:1-35]()

---

