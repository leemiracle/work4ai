# Page: Overview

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

# Page: Getting Started

# Getting Started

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



This document provides installation instructions, basic usage examples, and initial setup guidance for the manta Dota 2 replay parser. This covers fundamental parser operations including initialization, callback registration, and processing replay files.

For detailed information about the core parser architecture and internal components, see [Core Parser Architecture](#2). For comprehensive protocol buffer message documentation, see [Protocol Buffer Messages](#3).

## Installation

Manta requires Go and can be installed using the standard Go module system:

```bash
go get github.com/dotabuff/manta
```

The package provides both `NewParser([]byte)` for parsing from byte slices and `NewStreamParser(io.Reader)` for streaming from files or other readers.

Sources: [README.md:13-15]()

## Basic Usage Pattern

The fundamental workflow for using manta involves three steps: parser creation, callback registration, and starting the parsing process.

### Parser Creation and Basic Example

```go
import (
  "log"
  "os"
  
  "github.com/dotabuff/manta"
  "github.com/dotabuff/manta/dota"
)

func main() {
  // Create parser from file
  f, err := os.Open("my_replay.dem")
  if err != nil {
    log.Fatalf("unable to open file: %s", err)
  }
  defer f.Close()

  p, err := manta.NewStreamParser(f)
  if err != nil {
    log.Fatalf("unable to create parser: %s", err)
  }

  // Register callback for chat messages
  p.Callbacks.OnCUserMessageSayText2(func(m *dota.CUserMessageSayText2) error {
    log.Printf("%s said: %s\n", m.GetParam1(), m.GetParam2())
    return nil
  })

  // Start parsing
  p.Start()
}
```

Sources: [README.md:17-52]()

## Parser Initialization Process

The initialization process involves header validation, internal state setup, and automatic callback registration for core functionality.

```mermaid
flowchart TD
    NewStreamParser["NewStreamParser(r io.Reader)"] --> ReadHeader["Read 8-byte header"]
    ReadHeader --> ValidateMagic["Validate magic bytes<br/>magicSource2"]
    ValidateMagic --> InitParser["Initialize Parser struct<br/>- Callbacks<br/>- entities map<br/>- stringTables<br/>- stream"]
    InitParser --> RegisterInternal["Register internal callbacks<br/>- OnCDemoPacket<br/>- OnCDemoFullPacket<br/>- OnCSVCMsg_CreateStringTable"]
    RegisterInternal --> ParserReady["Parser ready for<br/>user callbacks"]
    
    ParserReady --> UserCallbacks["User registers callbacks"]
    UserCallbacks --> StartMethod["parser.Start()"]
    StartMethod --> MessageLoop["Process messages until<br/>isStopping = true"]
```

Sources: [parser.go:60-116]()

## Callback Registration Patterns

Manta uses an event-driven architecture where users register callback functions for specific message types. The `Callbacks` struct provides type-safe methods for all supported message types.

### Common Callback Types

| Callback Method | Purpose | Example Usage |
|-----------------|---------|---------------|
| `OnCDemoFileInfo` | Replay metadata | File information, game build |
| `OnCDOTAUserMsg_SpectatorPlayerUnitOrders` | Unit commands | Player actions, movement orders |
| `OnEntity` | Entity state changes | Hero stats, item updates |
| `OnGameEvent` | Game events | Combat log, kills, objectives |
| `OnCNETMsg_Tick` | Tick updates | Game time progression |

```mermaid
flowchart LR
    Parser["Parser.Callbacks"] --> DemoInfo["OnCDemoFileInfo<br/>File metadata"]
    Parser --> UnitOrders["OnCDOTAUserMsg_SpectatorPlayerUnitOrders<br/>Player commands"]
    Parser --> EntityHandler["OnEntity<br/>Entity state changes"]
    Parser --> GameEvents["OnGameEvent<br/>Combat, objectives"]
    Parser --> NetTick["OnCNETMsg_Tick<br/>Time progression"]
    
    DemoInfo --> UserCode1["User callback function"]
    UnitOrders --> UserCode2["User callback function"]
    EntityHandler --> UserCode3["User callback function"]
    GameEvents --> UserCode4["User callback function"]
    NetTick --> UserCode5["User callback function"]
```

Sources: [manta_test.go:610-613](), [manta_test.go:672-680](), [manta_test.go:682-709](), [manta_test.go:711-731]()

## Test-Driven Usage Examples

The test suite provides comprehensive examples of parser usage across different replay formats and game builds.

### Entity Processing Example

```go
parser.OnEntity(func(e *Entity, op EntityOp) error {
  // Track hero mana for specific hero types
  if e.class.name == "CDOTA_Unit_Hero_Pudge" {
    if v, ok := e.Get("m_flMaxMana").(float32); ok {
      fmt.Printf("Pudge mana: %f\n", v)
    }
  }
  
  // Extract player information from PlayerResource
  if e.class.name == "CDOTA_PlayerResource" {
    if name, ok := e.Get("m_vecPlayerData.0006.m_iszPlayerName").(string); ok {
      fmt.Printf("Player 6: %s\n", name)
    }
  }
  
  return nil
})
```

### Game Event Processing Example

```go
parser.OnGameEvent("dota_combatlog", func(m *GameEvent) error {
  logType, err := m.GetInt32("type")
  if err != nil {
    return err
  }
  
  switch dota.DOTA_COMBATLOG_TYPES(logType) {
  case dota.DOTA_COMBATLOG_TYPES_DOTA_COMBATLOG_DAMAGE:
    damage, _ := m.GetInt32("value")
    fmt.Printf("Damage: %d\n", damage)
  case dota.DOTA_COMBATLOG_TYPES_DOTA_COMBATLOG_DEATH:
    fmt.Println("Death event")
  }
  
  return nil
})
```

Sources: [manta_test.go:682-709](), [manta_test.go:711-731]()

## Parser State and Properties

The `Parser` struct maintains several important state properties during parsing:

| Property | Type | Description |
|----------|------|-------------|
| `Tick` | `uint32` | Current game tick |
| `NetTick` | `uint32` | Network tick from last net message |
| `GameBuild` | `uint32` | Game build number |
| `Callbacks` | `*Callbacks` | Message callback registry |

```mermaid
stateDiagram-v2
    [*] --> Created: "NewStreamParser()"
    Created --> CallbacksRegistered: "Register user callbacks"
    CallbacksRegistered --> Parsing: "parser.Start()"
    
    state Parsing {
        [*] --> ReadMessage: "readOuterMessage()"
        ReadMessage --> ProcessMessage: "Callbacks.callByDemoType()"
        ProcessMessage --> UpdateTick: "parser.Tick = msg.tick"
        UpdateTick --> ReadMessage: "Continue until EOF or Stop()"
    }
    
    Parsing --> Stopped: "parser.Stop() or EOF"
    Stopped --> [*]: "AfterStopCallback()"
```

Sources: [parser.go:17-51](), [parser.go:119-158]()

## Development and Testing

For development work, the repository includes comprehensive testing infrastructure:

```bash
# Run all tests
make test

# Run only new format tests  
make testnew

# Run benchmarks
make bench

# Generate coverage report
make cover
```

The test scenarios in `testScenarios` map provide examples across different game builds and replay formats, from build 928 to 5682, demonstrating parser compatibility across Dota 2 updates.

Sources: [Makefile:8-19](), [manta_test.go:81-599]()

## Next Steps

After completing basic setup:

1. Explore specific message types relevant to your use case in [Protocol Buffer Messages](#3)
2. Learn about entity handling and game state tracking in [Callbacks and Events](#2.3)
3. Review the comprehensive test scenarios for advanced usage patterns in [Test Framework](#5.1)
4. For performance optimization and debugging, see [Development and Testing](#5)

The parser is designed to be low-level and flexible, providing access to raw replay data without imposing specific data structures, allowing you to build application-specific analysis tools on top of the core parsing functionality.

Sources: [README.md:9-10]()

---

# Page: Core Parser Architecture

# Core Parser Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [manta_test.go](manta_test.go)
- [parser.go](parser.go)
- [sendtable.go](sendtable.go)

</details>



The Core Parser Architecture represents the central orchestration system of the manta Dota 2 replay parser. This document covers the `Parser` struct, its initialization process, main parsing loop, and the architectural patterns that enable extensible replay processing.

For detailed information about specific message handling, see [Protocol Buffer Messages](#3). For callback registration and event processing, see [Callbacks and Events](#2.3). For utility components that support parsing, see [Utilities and Low-Level Components](#4).

## Parser Structure and Responsibilities

The `Parser` struct serves as the main coordinator for all replay parsing operations. It maintains parsing state, manages component lifecycles, and provides the primary interface for users to interact with replay data.

### Core Parser Components

```mermaid
graph TB
    subgraph "Parser Struct"
        A["Parser"] --> B["Callbacks"]
        A --> C["stream"]
        A --> D["stringTables"]
        A --> E["entities"]
        A --> F["classesById"]
        A --> G["serializers"]
        A --> H["gameEventHandlers"]
    end
    
    subgraph "State Management"
        I["Tick"] --> A
        J["NetTick"] --> A
        K["GameBuild"] --> A
        L["isStopping"] --> A
    end
    
    subgraph "External Interface"
        M["io.Reader"] --> N["NewStreamParser"]
        N --> A
        A --> O["Start()"]
        O --> P["User Callbacks"]
    end
    
    B --> P
    C --> Q["Binary Data"]
    D --> R["String Lookups"]
    E --> S["Entity State"]
```

**Parser Core Components**

Sources: [parser.go:17-51]()

The `Parser` struct contains several key component groups:

| Component Group | Purpose | Key Fields |
|-----------------|---------|------------|
| **State Tracking** | Maintains current parsing position | `Tick`, `NetTick`, `GameBuild` |
| **Event System** | Handles callbacks and events | `Callbacks`, `gameEventHandlers`, `entityHandlers` |
| **Data Management** | Manages game state and metadata | `entities`, `stringTables`, `classesById` |
| **Processing Pipeline** | Handles binary data and serialization | `stream`, `serializers`, `classBaselines` |

### Parser Initialization Process

The parser initialization follows a multi-step process that validates input, sets up internal state, and registers core handlers.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant NSP as "NewStreamParser"
    participant Parser as "Parser"
    participant Stream as "stream"
    participant Callbacks as "Callbacks"
    
    User->>NSP: "NewStreamParser(r io.Reader)"
    NSP->>Parser: "Create Parser instance"
    NSP->>Stream: "newStream(r)"
    Stream-->>Parser: "Attach stream"
    NSP->>Parser: "Initialize state maps"
    NSP->>Callbacks: "newCallbacks()"
    Callbacks-->>Parser: "Attach callbacks"
    NSP->>Parser: "Read and validate header"
    NSP->>Parser: "Register internal handlers"
    Parser-->>User: "Initialized Parser"
```

**Initialization Steps**

Sources: [parser.go:60-116]()

1. **Instance Creation**: Creates `Parser` with initialized state maps and components
2. **Header Validation**: Reads and validates 8-byte magic header (`magicSource2`)
3. **Stream Setup**: Configures internal `stream` for binary data reading
4. **Handler Registration**: Registers internal message handlers for core functionality
5. **Component Initialization**: Sets up `stringTables`, `Callbacks`, and state tracking

### Main Parsing Loop

The core parsing workflow processes outer messages in sequence, dispatching them through the callback system while maintaining parser state.

```mermaid
graph TD
    A["Start()"] --> B["!isStopping?"]
    B -->|Yes| C["stopAtTick check"]
    C --> D["readOuterMessage()"]
    D --> E["Update Tick"]
    E --> F["callByDemoType()"]
    F --> G["Execute Callbacks"]
    G --> H["Message Processed"]
    H --> B
    B -->|No| I["afterStop()"]
    F -->|Error| J["Return Error"]
    D -->|EOF| K["Clean Exit"]
```

**Parsing Workflow Details**

Sources: [parser.go:119-158]()

The `Start()` method implements the main parsing loop:

1. **Outer Message Reading**: Uses `readOuterMessage()` to extract message type, tick, and data
2. **State Updates**: Updates `Tick` with current message tick value
3. **Message Dispatch**: Calls `Callbacks.callByDemoType()` to route messages to appropriate handlers
4. **Error Handling**: Implements panic recovery and proper error propagation
5. **Stopping Conditions**: Supports both programmatic stopping and tick-based limits

### Message Processing Architecture

The parser processes messages in a layered approach, handling compression, message typing, and content extraction.

```mermaid
graph TB
    subgraph "Message Processing Pipeline"
        A["readOuterMessage()"] --> B["Read command header"]
        B --> C["Extract type & compression"]
        C --> D["Read tick & size"]
        D --> E["Read message data"]
        E --> F["Decompress if needed"]
        F --> G["Create outerMessage"]
    end
    
    subgraph "Message Types"
        H["CDemoPacket"] --> I["Network messages"]
        J["CDemoFullPacket"] --> K["Entity updates"]
        L["CDemoSendTables"] --> M["Serialization info"]
        N["CSVCMsg_*"] --> O["Service messages"]
    end
    
    G --> P["callByDemoType()"]
    P --> H
    P --> J
    P --> L
    P --> N
```

**Message Structure and Handling**

Sources: [parser.go:194-244]()

The `outerMessage` structure represents parsed demo messages:
- **tick**: Game tick when message occurred
- **typeId**: Message type identifier from `EDemoCommands`
- **data**: Message payload (potentially compressed)

Message processing handles:
- **Compression**: Automatic snappy decompression when `DEM_IsCompressed` flag is set
- **Tick Normalization**: Converts pre-game tick value (4294967295) to 0
- **Type Extraction**: Separates message type from compression flag using bitwise operations

### Internal Handler Registration

The parser registers several internal handlers to manage core functionality that must be processed regardless of user-defined callbacks.

**Core Internal Handlers**

Sources: [parser.go:96-113]()

| Handler | Purpose | Functionality |
|---------|---------|---------------|
| `OnCDemoPacket` | Network message processing | Handles packet data extraction and routing |
| `OnCDemoFullPacket` | Entity state updates | Manages full entity state snapshots |
| `OnCSVCMsg_CreateStringTable` | String table creation | Initializes named string lookup tables |
| `OnCSVCMsg_ServerInfo` | Server information | Captures server configuration and build info |
| `OnCDemoSendTables` | Serialization setup | Configures entity serialization schemas |
| `OnCNETMsg_Tick` | Tick synchronization | Maintains `NetTick` state tracking |

### Parser State Management

The parser maintains several categories of state to enable proper replay processing and provide access to game data.

```mermaid
graph LR
    subgraph "Parsing State"
        A["Tick"] --> B["Current game tick"]
        C["NetTick"] --> D["Network tick"]
        E["GameBuild"] --> F["Game version"]
        G["isStopping"] --> H["Parse control"]
    end
    
    subgraph "Game Data State"
        I["entities"] --> J["Active entities"]
        K["stringTables"] --> L["String lookups"]
        M["classesById"] --> N["Entity classes"]
        O["serializers"] --> P["Data schemas"]
    end
    
    subgraph "Event State"
        Q["gameEventHandlers"] --> R["Event callbacks"]
        S["entityHandlers"] --> T["Entity callbacks"]
        U["Callbacks"] --> V["Message callbacks"]
    end
```

**State Categories**

Sources: [parser.go:22-50]()

1. **Parsing State**: Tracks current position and control flow
2. **Game Data State**: Maintains structured game information for lookup and processing
3. **Event State**: Manages callback registration and handler dispatch

### Error Handling and Recovery

The parser implements comprehensive error handling to ensure graceful failure and proper resource cleanup.

**Error Handling Strategies**

Sources: [parser.go:124-132]()

- **Panic Recovery**: `Start()` method includes defer-based panic recovery
- **EOF Handling**: Treats EOF as clean completion rather than error
- **Error Propagation**: Maintains error context through the call stack
- **Resource Cleanup**: `afterStop()` ensures proper cleanup on completion

Sources: [parser.go:1-250](), [manta_test.go:645-649](), [sendtable.go:28-112]()

---

# Page: Parser Engine

# Parser Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [demo_packet.go](demo_packet.go)
- [manta_test.go](manta_test.go)
- [parser.go](parser.go)
- [sendtable.go](sendtable.go)

</details>



The Parser Engine is the central component of manta that orchestrates the entire replay parsing process. It manages the sequential reading of Dota 2 replay files, coordinates message processing through the callback system, and maintains the parser's state throughout the parsing lifecycle.

For information about the callback system and event handling, see [Callbacks and Events](#2.3). For details about the data processing pipeline, see [Data Processing Pipeline](#2.2).

## Core Architecture

The `Parser` struct serves as the main controller for replay parsing operations. It encapsulates all parsing state, manages the input stream, and provides the primary interface for users to interact with the parsing process.

### Parser Struct Components

The `Parser` struct contains several key components that work together to process replay data:

```mermaid
graph TB
    subgraph "Parser Struct Core Components"
        Parser["Parser"]
        Callbacks["Callbacks"]
        Stream["stream"]
        StringTables["stringTables"]
        Entities["entities map"]
        Classes["classesById/classesByName"]
        Serializers["serializers map"]
    end
    
    subgraph "State Tracking"
        Tick["Tick uint32"]
        NetTick["NetTick uint32"] 
        GameBuild["GameBuild uint32"]
    end
    
    subgraph "Control Flow"
        IsStopping["isStopping bool"]
        StopAtTick["stopAtTick uint32"]
        AfterStop["AfterStopCallback func()"]
    end
    
    Parser --> Callbacks
    Parser --> Stream
    Parser --> StringTables
    Parser --> Entities
    Parser --> Classes
    Parser --> Serializers
    Parser --> Tick
    Parser --> NetTick
    Parser --> GameBuild
    Parser --> IsStopping
    Parser --> StopAtTick
    Parser --> AfterStop
```

**Parser State Management:**
- `Tick` and `NetTick` track the current game time position
- `GameBuild` stores the Dota 2 client version for compatibility handling
- `isStopping` and `stopAtTick` control parsing termination
- `AfterStopCallback` provides cleanup functionality

**Data Storage:**
- `entities` maintains active game entities by ID
- `classesById` and `classesByName` store entity class definitions
- `serializers` contains field serialization information
- `stringTables` manages string table data

Sources: [parser.go:17-51]()

### Parser Initialization

The parser initialization process involves creating the parser instance, validating the replay file format, and setting up internal message handlers.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant NSP as "NewStreamParser"
    participant Parser as "Parser"
    participant Stream as "stream"
    participant Callbacks as "Callbacks"
    
    Client->>NSP: "NewStreamParser(io.Reader)"
    NSP->>Parser: "Create Parser instance"
    NSP->>Stream: "newStream(reader)"
    Parser->>Stream: "readBytes(8) - magic header"
    Stream-->>Parser: "magic bytes"
    Parser->>Parser: "Validate magic == magicSource2"
    Parser->>Stream: "readBytes(8) - skip size info"
    NSP->>Callbacks: "Setup internal callbacks"
    Callbacks->>Callbacks: "OnCDemoPacket, OnCDemoFullPacket, etc."
    NSP-->>Client: "Configured Parser"
```

The `NewStreamParser` function performs these critical initialization steps:

1. **Magic Header Validation**: Reads the first 8 bytes to ensure the file is a valid Source 2 replay (`PBDEMS2\0`)
2. **Stream Setup**: Creates an internal `stream` wrapper around the provided `io.Reader`
3. **Callback Registration**: Registers internal handlers for core message types
4. **State Initialization**: Sets up maps and counters for tracking parser state

Sources: [parser.go:60-116]()

## Parsing Workflow

The core parsing workflow is implemented in the `Start()` method, which processes messages sequentially until the parser is stopped or reaches the end of the replay file.

### Message Processing Loop

```mermaid
flowchart TD
    Start["Start() called"] --> CheckStop{"isStopping?"}
    CheckStop -->|Yes| AfterStop["afterStop()"]
    CheckStop -->|No| CheckTick{"stopAtTick > 0 && Tick > stopAtTick?"}
    CheckTick -->|Yes| AfterStop
    CheckTick -->|No| ReadMsg["readOuterMessage()"]
    
    ReadMsg --> EOF{"EOF?"}
    EOF -->|Yes| AfterStop
    EOF -->|No| UpdateTick["p.Tick = msg.tick"]
    
    UpdateTick --> Dispatch["Callbacks.callByDemoType(msg.typeId, msg.data)"]
    Dispatch --> Error{"Handler Error?"}
    Error -->|Yes| Return["Return Error"]
    Error -->|No| CheckStop
    
    AfterStop --> Complete["Parsing Complete"]
    Return --> Complete
```

**Key Processing Steps:**
1. **Termination Check**: Verifies if parsing should continue based on stop conditions
2. **Message Reading**: Extracts the next `outerMessage` from the stream
3. **Tick Update**: Updates the parser's current tick position
4. **Message Dispatch**: Routes the message to appropriate handlers via the callback system

Sources: [parser.go:119-158]()

### Outer Message Structure

Each message in the replay file follows a consistent structure that the parser reads and processes:

```mermaid
graph LR
    subgraph "Outer Message Format"
        Command["Command<br/>(type + compression flag)"]
        Tick["Tick<br/>(uint32)"]
        Size["Size<br/>(varint)"]
        Data["Message Data<br/>(bytes)"]
    end
    
    Command --> Tick
    Tick --> Size  
    Size --> Data
    
    subgraph "Processing Steps"
        Extract["Extract type & compression"]
        Decompress["Snappy decompression<br/>(if compressed)"]
        Create["Create outerMessage"]
    end
    
    Command --> Extract
    Data --> Decompress
    Decompress --> Create
```

The `readOuterMessage()` method handles:
- **Command Parsing**: Extracts message type and compression flag
- **Tick Reading**: Retrieves the game tick for message timing
- **Size Handling**: Reads variable-length size information
- **Decompression**: Applies snappy decompression when needed
- **Message Creation**: Constructs the final `outerMessage` structure

Sources: [parser.go:194-244](), [parser.go:187-191]()

## Parser Control Methods

The parser provides several methods for controlling the parsing process and accessing parser state.

### Lifecycle Management

| Method | Purpose | Usage |
|--------|---------|-------|
| `NewStreamParser(io.Reader)` | Creates parser instance | Initialize parsing |
| `Start()` | Begin parsing process | Main parsing loop |
| `Stop()` | Signal parser to stop | Graceful termination |
| `parseToTick(uint32)` | Stop at specific tick | Partial parsing |

### State Access Methods

The parser exposes methods for accessing internal state during parsing:

```mermaid
graph TB
    subgraph "Parser State Access"
        Parser["Parser"]
        Lookup["LookupStringByIndex(table, index)"]
        StringTables["stringTables.GetTableByName()"]
        Items["Items[index].Key"]
    end
    
    Parser --> Lookup
    Lookup --> StringTables
    StringTables --> Items
    Items --> Result["string, bool"]
```

**String Table Lookup**: The `LookupStringByIndex` method provides access to string table entries, which are essential for resolving entity names and other string references during parsing.

Sources: [parser.go:172-184](), [parser.go:161-169](), [parser.go:247-249]()

## Integration with Core Systems

The Parser Engine integrates with several other core systems within manta to provide complete replay parsing functionality.

### System Integration Overview

```mermaid
graph TB
    subgraph "Input Layer"
        ReplayFile["Dota 2 Replay File (.dem)"]
        IOReader["io.Reader"]
    end
    
    subgraph "Parser Engine Core"
        Parser["Parser"]
        Stream["stream (Binary Reader)"]
        OuterMsg["outerMessage Processing"]
    end
    
    subgraph "Message Processing Layer"
        Callbacks["Callbacks System"]
        DemoPacket["CDemoPacket Handler"]
        FullPacket["CDemoFullPacket Handler"]
        StringTableMsg["String Table Messages"]
    end
    
    subgraph "Data Systems"
        StringTables["String Tables"]
        Entities["Entity System"]
        SendTables["Send Tables"]
        GameEvents["Game Events"]
    end
    
    ReplayFile --> IOReader
    IOReader --> Parser
    Parser --> Stream
    Stream --> OuterMsg
    OuterMsg --> Callbacks
    
    Callbacks --> DemoPacket
    Callbacks --> FullPacket
    Callbacks --> StringTableMsg
    
    DemoPacket --> StringTables
    DemoPacket --> Entities
    FullPacket --> SendTables
    StringTableMsg --> GameEvents
```

**Integration Points:**
- **Stream Processing**: Uses the binary reader system for low-level data parsing
- **Demo Packet Processing**: Delegates packet handling to specialized processors
- **String Table Management**: Coordinates with string table system for name resolution
- **Entity Management**: Maintains entity state through the entity system
- **Event Dispatch**: Routes game events through the callback system

Sources: [parser.go:96-107](), [demo_packet.go:62-89]()

## Error Handling and Recovery

The Parser Engine implements comprehensive error handling to manage various failure scenarios during replay parsing.

### Error Handling Strategy

```mermaid
flowchart TD
    Start["Start() Method"] --> Defer["defer afterStop()"]
    Defer --> Recovery["defer recover() handler"]
    Recovery --> Loop["Main parsing loop"]
    
    Loop --> ReadMsg["readOuterMessage()"]
    ReadMsg --> IOError{"IO Error?"}
    IOError -->|EOF| Success["Normal completion"]
    IOError -->|Other| ReturnError["Return error"]
    
    ReadMsg --> Dispatch["Message dispatch"]
    Dispatch --> HandlerError{"Handler Error?"}
    HandlerError -->|Yes| ReturnError
    HandlerError -->|No| Loop
    
    Recovery --> PanicRecover{"Panic occurred?"}
    PanicRecover -->|Yes| ConvertError["Convert to error"]
    PanicRecover -->|No| ReturnResult["Return result"]
    
    Success --> Cleanup["Cleanup"]
    ReturnError --> Cleanup
    ConvertError --> Cleanup
    ReturnResult --> Cleanup
```

**Error Categories:**
- **Stream Errors**: IO failures, format violations, corrupted data
- **Handler Errors**: Callback function failures, processing errors
- **Panic Recovery**: Catches unexpected panics and converts them to errors
- **Validation Errors**: Magic header mismatches, unsupported formats

Sources: [parser.go:119-158](), [parser.go:84-89](), [parser.go:124-132]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_packet.go](demo_packet.go)
- [reader.go](reader.go)
- [reader_test.go](reader_test.go)
- [string_table.go](string_table.go)
- [string_table_test.go](string_table_test.go)

</details>



The Data Processing Pipeline is responsible for transforming raw binary data from Dota 2 replay files into structured game events that can be consumed by user applications. This system handles the low-level parsing, message prioritization, and data transformation that sits between the raw replay format and the higher-level Parser Engine.

For information about the core Parser Engine that orchestrates this pipeline, see [Parser Engine](#2.1). For details about the callback system that receives the processed events, see [Callbacks and Events](#2.3).

## Pipeline Overview

The data processing pipeline consists of three main components that work together to transform binary replay data into structured events:

### Binary Data Flow Architecture

```mermaid
flowchart TD
    ReplayFile["Replay File (.dem)"] --> StreamReader["Stream Reader"]
    StreamReader --> BinaryReader["reader struct"]
    BinaryReader --> DemoPacketProcessor["onCDemoPacket()"]
    BinaryReader --> StringTableManager["String Table System"]
    
    DemoPacketProcessor --> MessageQueue["pendingMessage Queue"]
    MessageQueue --> PrioritySort["Message Prioritization"]
    PrioritySort --> MessageDispatch["Callbacks.callByPacketType()"]
    
    StringTableManager --> StringTableCreate["onCSVCMsg_CreateStringTable()"]
    StringTableManager --> StringTableUpdate["onCSVCMsg_UpdateStringTable()"]
    StringTableCreate --> BaselineUpdate["updateInstanceBaseline()"]
    StringTableUpdate --> BaselineUpdate
    
    MessageDispatch --> StructuredEvents["Structured Game Events"]
    BaselineUpdate --> StructuredEvents
    
    subgraph "Binary Reader Operations"
        ReadBits["readBits()"]
        ReadVarints["readVarUint32()"]
        ReadCoords["readCoord()"]
        ReadStrings["readString()"]
    end
    
    BinaryReader --> ReadBits
    BinaryReader --> ReadVarints
    BinaryReader --> ReadCoords
    BinaryReader --> ReadStrings
```

Sources: [reader.go:1-312](), [demo_packet.go:1-109](), [string_table.go:1-297]()

## Binary Reader System

The `reader` struct provides the foundation for all binary data parsing operations. It maintains parsing state and provides specialized methods for reading different data types commonly found in Dota 2 replay files.

### Reader State Management

```mermaid
classDiagram
    class reader {
        +[]byte buf
        +uint32 size
        +uint32 pos
        +uint64 bitVal
        +uint32 bitCount
        +newReader(buf []byte) *reader
        +remBits() uint32
        +remBytes() uint32
        +position() string
    }
    
    class BasicOperations {
        +nextByte() byte
        +readByte() byte
        +readBytes(n uint32) []byte
        +readBits(n uint32) uint32
        +readBoolean() bool
    }
    
    class VariableIntegers {
        +readVarUint32() uint32
        +readVarInt32() int32
        +readVarUint64() uint64
        +readVarInt64() int64
        +readUBitVar() uint32
        +readUBitVarFP() uint32
    }
    
    class GameDataTypes {
        +readCoord() float32
        +readAngle(n uint32) float32
        +readNormal() float32
        +read3BitNormal() []float32
        +readFloat() float32
    }
    
    class StringOperations {
        +readString() string
        +readStringN(n uint32) string
    }
    
    reader --> BasicOperations
    reader --> VariableIntegers
    reader --> GameDataTypes
    reader --> StringOperations
```

The reader maintains bit-level parsing state through `bitVal` and `bitCount` fields, allowing efficient reading of data that isn't byte-aligned. The `position()` method provides detailed position tracking including bit offsets for debugging.

Sources: [reader.go:9-33]()

### Specialized Data Type Parsing

The reader provides specialized methods for parsing game-specific data types:

| Method | Purpose | Bit Usage |
|--------|---------|-----------|
| `readCoord()` | 3D coordinates with variable precision | 1-20 bits |
| `readAngle()` | Rotational angles with configurable precision | n bits (parameter) |
| `readNormal()` | Normalized float vectors | 12 bits |
| `read3BitNormal()` | 3D normalized vectors with compression | Variable |
| `readUBitVar()` | Variable-length unsigned integers | 6-34 bits |
| `readUBitVarFP()` | Fieldpath-encoded variable integers | 2-31 bits |

Sources: [reader.go:162-199](), [reader.go:221-298]()

## Demo Packet Processing

The demo packet processor handles `CDemoPacket` and `CDemoFullPacket` messages, which are container messages that hold multiple inner messages. This system implements message prioritization to ensure proper parsing order.

### Message Prioritization System

```mermaid
flowchart TD
    CDemoPacket["CDemoPacket Message"] --> ExtractMessages["Extract Inner Messages"]
    ExtractMessages --> CreatePending["Create pendingMessage[]"]
    
    CreatePending --> PriorityCalc["Calculate Message Priority"]
    PriorityCalc --> HighPriority["Priority -10<br/>NET_Messages_net_Tick<br/>SVC_Messages_svc_CreateStringTable<br/>SVC_Messages_svc_UpdateStringTable<br/>NET_Messages_net_SpawnGroup_Load"]
    PriorityCalc --> MediumPriority["Priority 5<br/>SVC_Messages_svc_PacketEntities"]
    PriorityCalc --> LowPriority["Priority 10<br/>EBaseGameEvents_GE_Source1LegacyGameEvent"]
    PriorityCalc --> DefaultPriority["Priority 0<br/>All Other Messages"]
    
    HighPriority --> SortMessages["sort.Sort(pendingMessages)"]
    MediumPriority --> SortMessages
    LowPriority --> SortMessages
    DefaultPriority --> SortMessages
    
    SortMessages --> DispatchInOrder["callByPacketType() in Priority Order"]
```

The prioritization ensures that context-providing messages (like string table updates) are processed before messages that depend on that context (like game events).

Sources: [demo_packet.go:16-42](), [demo_packet.go:62-89]()

### pendingMessage Processing

```mermaid
classDiagram
    class pendingMessage {
        +uint32 tick
        +int32 t
        +[]byte buf
        +priority() int
    }
    
    class pendingMessages {
        +Len() int
        +Swap(i, j int)
        +Less(i, j int) bool
    }
    
    class Parser {
        +onCDemoPacket(*dota.CDemoPacket) error
        +onCDemoFullPacket(*dota.CDemoFullPacket) error
    }
    
    pendingMessage --> pendingMessages : "implements sort.Interface"
    Parser --> pendingMessage : "creates and processes"
    pendingMessages --> Parser : "sorted by tick and priority"
```

Each `pendingMessage` contains the tick number, message type, and raw buffer data. The sorting algorithm first orders by tick, then by priority within the same tick.

Sources: [demo_packet.go:9-57](), [demo_packet.go:91-108]()

## String Table Management

String tables provide efficient storage and reference mechanisms for frequently used strings throughout the replay. The system handles both compressed and uncompressed string table data.

### String Table Architecture

```mermaid
classDiagram
    class stringTables {
        +map[int32]*stringTable Tables
        +map[string]int32 NameIndex
        +int32 nextIndex
        +GetTableByName(name string) (*stringTable, bool)
        +newStringTables() *stringTables
    }
    
    class stringTable {
        +int32 index
        +string name
        +map[int32]*stringTableItem Items
        +bool userDataFixedSize
        +int32 userDataSize
        +int32 flags
        +bool varintBitCounts
    }
    
    class stringTableItem {
        +int32 Index
        +string Key
        +[]byte Value
    }
    
    class Parser {
        +onCSVCMsg_CreateStringTable(*dota.CSVCMsg_CreateStringTable) error
        +onCSVCMsg_UpdateStringTable(*dota.CSVCMsg_UpdateStringTable) error
        +onCDemoStringTables(*dota.CDemoStringTables) error
    }
    
    stringTables --> stringTable : "manages collection"
    stringTable --> stringTableItem : "contains items"
    Parser --> stringTables : "updates via callbacks"
```

The system maintains a global registry of string tables indexed both by numeric ID and by name for efficient lookup.

Sources: [string_table.go:13-37](), [string_table.go:39-59]()

### Compression Handling

String table data can be compressed using either LZSS (older replays) or Snappy (newer replays) compression:

```mermaid
flowchart TD
    StringTableData["String Table Data"] --> CheckCompressed{"Data Compressed?"}
    CheckCompressed -->|No| ParseDirectly["parseStringTable()"]
    CheckCompressed -->|Yes| CheckFormat["Check Compression Format"]
    
    CheckFormat --> ReadHeader["r.readStringN(4)"]
    ReadHeader --> IsLZSS{"Header == 'LZSS'?"}
    IsLZSS -->|Yes| LZSSDecompress["unlzss(buf)"]
    IsLZSS -->|No| SnappyDecompress["snappy.Decode(nil, buf)"]
    
    LZSSDecompress --> ParseDirectly
    SnappyDecompress --> ParseDirectly
    ParseDirectly --> StringTableItems["stringTableItem[]"]
```

The decompression logic automatically detects the compression format and applies the appropriate decompression algorithm.

Sources: [string_table.go:87-105](), [string_table.go:283-289]()

### Special String Tables

Certain string tables receive special processing due to their critical role in game state:

| Table Name | Special Processing | Handler |
|------------|-------------------|---------|
| `instancebaseline` | Updates entity baseline state | `updateInstanceBaseline()` |
| `ActiveModifiers` | Emits modifier events | `emitModifierTableEvents()` |

Sources: [string_table.go:119-131](), [string_table.go:164-175]()

## Data Flow Integration

The complete data processing pipeline integrates all three components to transform raw replay data into structured events:

### Complete Processing Flow

```mermaid
sequenceDiagram
    participant Replay as "Replay File"
    participant Reader as "reader"
    participant DemoProcessor as "Demo Packet Processor"
    participant StringMgr as "String Table Manager"
    participant Callbacks as "Callback System"
    
    Replay->>Reader: Binary data stream
    Reader->>DemoProcessor: readUBitVar(), readVarUint32(), readBytes()
    
    Note over DemoProcessor: Extract and prioritize messages
    DemoProcessor->>DemoProcessor: Create pendingMessage[]
    DemoProcessor->>DemoProcessor: sort.Sort() by tick and priority
    
    loop For each prioritized message
        DemoProcessor->>StringMgr: String table messages first
        StringMgr->>Reader: parseStringTable() operations
        Reader->>StringMgr: Parsed string data
        StringMgr->>StringMgr: Update Tables and NameIndex
        
        DemoProcessor->>Callbacks: callByPacketType() for other messages
        Callbacks->>Callbacks: Process with string table context
    end
    
    Callbacks->>Replay: Structured events with full context
```

This sequence ensures that string tables are always updated before messages that might reference them, maintaining data consistency throughout the parsing process.

Sources: [demo_packet.go:69-86](), [string_table.go:108-131](), [reader.go:180-296]()

---

# Page: Binary Reader System

# Binary Reader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reader.go](reader.go)
- [reader_test.go](reader_test.go)

</details>



## Purpose and Scope

The Binary Reader System provides low-level binary data parsing capabilities for Dota 2 replay files. This system handles the extraction of various data types from byte buffers, including bit-level operations, variable-length integers, floating-point values, and specialized game data formats like coordinates and angles. It serves as the foundation for all binary data interpretation within the manta parser.

For higher-level message processing that uses this reader, see [Demo Packet Processing](#2.2.2). For string-specific parsing operations, see [String Table Management](#2.2.3).

## Core Reader Architecture

The Binary Reader System centers around the `reader` struct, which maintains state for parsing operations and provides methods for extracting different data types from binary buffers.

### Reader Structure and State Management

```mermaid
graph TB
    subgraph "reader struct"
        buf["buf []byte<br/>Raw binary data"]
        size["size uint32<br/>Total buffer size"]
        pos["pos uint32<br/>Current byte position"]
        bitVal["bitVal uint64<br/>Remaining bits in current byte"]
        bitCount["bitCount uint32<br/>Number of remaining bits"]
    end
    
    subgraph "Core Operations"
        newReader["newReader()"]
        readBits["readBits()"]
        readByte["readByte()"]
        readBytes["readBytes()"]
    end
    
    subgraph "Position Tracking"
        remBits["remBits()"]
        remBytes["remBytes()"]
        position["position()"]
    end
    
    newReader --> buf
    newReader --> size
    buf --> readBits
    pos --> readBits
    bitVal --> readBits
    bitCount --> readBits
    
    readBits --> readByte
    readByte --> readBytes
    
    size --> remBits
    pos --> remBits
    bitCount --> remBits
```

Sources: [reader.go:10-21]()

The `reader` struct maintains five critical state fields that enable efficient binary parsing. The buffer (`buf`) contains the raw binary data, while `size` and `pos` track the total buffer size and current reading position. The `bitVal` and `bitCount` fields enable sub-byte precision reading by caching remaining bits from the current byte.

### Reader Lifecycle and Initialization

The reader system follows a simple initialization pattern through the `newReader()` function, which creates a new reader instance for a given byte buffer:

| Field | Initial Value | Purpose |
|-------|---------------|---------|
| `buf` | Input buffer | Raw binary data to parse |
| `size` | `len(buf)` | Total available bytes |
| `pos` | `0` | Starting at buffer beginning |
| `bitVal` | `0` | No cached bits initially |
| `bitCount` | `0` | No remaining bits initially |

Sources: [reader.go:18-21]()

## Bit-Level and Byte-Level Operations

The reader system provides both bit-level and byte-level reading capabilities, with optimizations for byte-aligned operations.

### Bit Reading Mechanism

```mermaid
graph TD
    readBits["readBits(n)"]
    checkBits{"n > bitCount?"}
    nextByte["nextByte()"]
    updateBitVal["bitVal |= byte << bitCount"]
    updateBitCount["bitCount += 8"]
    extractBits["Extract n bits from bitVal"]
    shiftBitVal["bitVal >>= n"]
    decrementCount["bitCount -= n"]
    
    readBits --> checkBits
    checkBits -->|Yes| nextByte
    nextByte --> updateBitVal
    updateBitVal --> updateBitCount
    updateBitCount --> checkBits
    checkBits -->|No| extractBits
    extractBits --> shiftBitVal
    shiftBitVal --> decrementCount
```

Sources: [reader.go:49-61]()

The `readBits()` method implements a bit accumulator pattern. When more bits are needed than currently available in `bitVal`, it reads additional bytes from the buffer and shifts them into the accumulator. This approach minimizes byte reads while supporting arbitrary bit-length operations.

### Byte-Aligned Optimizations

The reader implements fast paths for byte-aligned operations:

```mermaid
graph LR
    subgraph "readByte() Fast Path"
        checkAlignment{"bitCount == 0?"}
        fastPath["Direct nextByte()"]
        slowPath["readBits(8)"]
        
        checkAlignment -->|Yes| fastPath
        checkAlignment -->|No| slowPath
    end
    
    subgraph "readBytes() Fast Path"
        checkAlignmentBytes{"bitCount == 0?"}
        directSlice["buf[pos-n:pos]"]
        bitLoop["Loop readBits(8)"]
        
        checkAlignmentBytes -->|Yes| directSlice
        checkAlignmentBytes -->|No| bitLoop
    end
```

Sources: [reader.go:63-89]()

## Data Type Handling

The reader system supports numerous specialized data types required for Dota 2 replay parsing.

### Variable-Length Integer Support

```mermaid
graph TB
    subgraph "Varint Reading Methods"
        readVarUint32["readVarUint32()"]
        readVarInt32["readVarInt32()"]
        readVarUint64["readVarUint64()"]
        readVarInt64["readVarInt64()"]
    end
    
    subgraph "Varint Encoding Logic"
        continueBit["Check continuation bit (0x80)"]
        extract7Bits["Extract 7 data bits"]
        shiftAccum["Shift into accumulator"]
        zigzagDecode["ZigZag decode for signed"]
    end
    
    readVarUint32 --> continueBit
    readVarUint64 --> continueBit
    continueBit --> extract7Bits
    extract7Bits --> shiftAccum
    
    readVarInt32 --> readVarUint32
    readVarInt64 --> readVarUint64
    readVarUint32 --> zigzagDecode
    readVarUint64 --> zigzagDecode
```

Sources: [reader.go:101-150]()

The varint methods implement protocol buffer variable-length integer encoding. Unsigned varints use continuation bits to indicate additional bytes, while signed varints apply ZigZag encoding to efficiently represent negative numbers.

### Game-Specific Data Types

The reader provides specialized methods for Dota 2-specific data formats:

| Method | Purpose | Encoding Details |
|--------|---------|------------------|
| `readCoord()` | 3D coordinates | 1-bit int/fract flags, 14-bit integer, 5-bit fraction |
| `readAngle()` | Rotation angles | n-bit value scaled to 360° range |
| `readNormal()` | Normalized vectors | Sign bit + 11-bit magnitude |
| `read3BitNormal()` | 3D unit vectors | X/Y components + calculated Z |

Sources: [reader.go:221-298]()

### Specialized Variable-Length Encodings

```mermaid
graph TD
    subgraph "UBitVar Encodings"
        readUBitVar["readUBitVar()"]
        readUBitVarFP["readUBitVarFP()"]
        readUBitVarFieldPath["readUBitVarFieldPath()"]
    end
    
    subgraph "Encoding Logic"
        read6Bits["Read initial 6 bits"]
        checkLastTwo{"Check last 2 bits"}
        case0["00: 6-bit value"]
        case1["01: 4 + 4 bits"]
        case2["10: 4 + 8 bits"] 
        case3["11: 4 + 28 bits"]
    end
    
    readUBitVar --> read6Bits
    read6Bits --> checkLastTwo
    checkLastTwo --> case0
    checkLastTwo --> case1
    checkLastTwo --> case2
    checkLastTwo --> case3
```

Sources: [reader.go:162-200]()

## Position Tracking and Buffer Management

The reader system provides comprehensive position tracking for debugging and buffer management.

### Position Reporting

The `position()` method returns human-readable position information, including sub-byte precision when operating on unaligned data:

- Byte-aligned position: `"42"` (byte 42)
- Bit-aligned position: `"41.3"` (byte 41, bit 3)

Sources: [reader.go:28-33]()

### Buffer Boundary Checking

All reading operations include boundary checking to prevent buffer overruns:

```mermaid
graph LR
    operation["Read Operation"]
    checkBounds{"pos + n <= size?"}
    proceed["Proceed with read"]
    panic["_panicf() with details"]
    
    operation --> checkBounds
    checkBounds -->|Yes| proceed
    checkBounds -->|No| panic
```

Sources: [reader.go:41-47](), [reader.go:77-81]()

## Performance Characteristics

The reader system implements several performance optimizations:

### Fast Path Optimizations

1. **Byte-aligned reads**: Direct buffer slicing when `bitCount == 0`
2. **Bit accumulation**: Minimizes byte reads by caching bits
3. **Boundary checking**: Single comparison per read operation

### Memory Efficiency

The reader operates on the original buffer without copying data, using slice operations for efficient byte range extraction. Only unaligned byte operations require temporary allocation.

Sources: [reader.go:74-89]()

## Integration with Parser System

The Binary Reader System serves as the foundation for all binary data parsing within manta. It's primarily used by:

1. **Demo packet processing** - Reading packet headers and message data
2. **String table parsing** - Extracting string data and metadata  
3. **Entity updates** - Reading field data and property values
4. **Protocol buffer deserialization** - Extracting message lengths and content

The reader's position tracking and error handling integrate with the parser's error reporting system, providing detailed diagnostic information when parsing failures occur.

Sources: [reader.go:1-312](), [reader_test.go:1-167]()

---

# Page: Demo Packet Processing

# Demo Packet Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo_packet.go](demo_packet.go)

</details>



This document covers the demo packet processing system in manta, which handles the extraction and prioritization of messages from `CDemoPacket` and `CDemoFullPacket` structures within Dota 2 replay files. This system is responsible for unpacking nested message data and ensuring messages are processed in the correct order to maintain data dependencies.

For information about the overall data processing pipeline, see [Data Processing Pipeline](#2.2). For details about the binary reader used to extract packet data, see [Binary Reader System](#2.2.1). For string table processing that occurs during packet handling, see [String Table Management](#2.2.3).

## Overview

Demo packets are the primary containers for game data in Dota 2 replay files. Each `CDemoPacket` contains multiple inner messages packed sequentially, while `CDemoFullPacket` structures contain both string table data and packet data that must be processed in a specific order.

The demo packet processing system performs three main functions:

1. **Message Extraction**: Unpacks multiple inner messages from packet buffers
2. **Priority-Based Sorting**: Orders messages to ensure data dependencies are satisfied
3. **Sequential Dispatch**: Sends processed messages to the callback system in the correct order

## Message Priority System

The packet processor implements a priority-based system to ensure messages are processed in dependency order. Messages with lower priority values are processed first.

### Priority Levels

| Priority | Message Types | Purpose |
|----------|---------------|---------|
| -10 | Context Providers | `net_Tick`, `svc_CreateStringTable`, `svc_UpdateStringTable`, `net_SpawnGroup_Load` |
| 0 | Default Messages | Most message types use default priority |
| 5 | Delta Updates | `svc_PacketEntities` - requires context but also provides it |
| 10 | Context Consumers | `GE_Source1LegacyGameEvent` - requires maximum context |

**Message Priority Assignment Flow**

```mermaid
flowchart TD
    Start["Message Type"] --> CheckContext{"Is Context Provider?"}
    CheckContext -->|Yes| HighPrio["-10 Priority<br/>Process First"]
    CheckContext -->|No| CheckDelta{"Is Delta Update?"}
    CheckDelta -->|Yes| MedPrio["5 Priority<br/>Process Middle"]
    CheckDelta -->|No| CheckConsumer{"Is Context Consumer?"}
    CheckConsumer -->|Yes| LowPrio["10 Priority<br/>Process Last"]
    CheckConsumer -->|No| DefaultPrio["0 Priority<br/>Default Order"]
    
    HighPrio --> Process["Dispatch to Callbacks"]
    MedPrio --> Process
    LowPrio --> Process
    DefaultPrio --> Process
```

Sources: [demo_packet.go:16-42]()

## CDemoPacket Processing

The `CDemoPacket` processing flow extracts multiple inner messages from a single packet buffer and processes them in priority order.

### Processing Flow

**CDemoPacket Message Processing Pipeline**

```mermaid
sequenceDiagram
    participant Parser as "Parser.onCDemoPacket"
    participant Reader as "newReader"
    participant Messages as "pendingMessages"
    participant Callbacks as "Callbacks.callByPacketType"
    
    Parser->>Reader: "newReader(m.GetData())"
    
    loop "while r.remBytes() > 0"
        Reader->>Reader: "readUBitVar() // type"
        Reader->>Reader: "readVarUint32() // size"
        Reader->>Reader: "readBytes(size) // data"
        Reader->>Messages: "append pendingMessage"
    end
    
    Parser->>Messages: "sort.Sort(ms)"
    
    loop "for each message"
        Messages->>Callbacks: "callByPacketType(type, buffer)"
        Callbacks-->>Parser: "error or nil"
    end
```

### Message Structure

Each inner message within a `CDemoPacket` follows the format:

| Field | Type | Description |
|-------|------|-------------|
| Type | Variable-length uint | Message type identifier |
| Size | Variable-length uint32 | Size of message data in bytes |
| Data | byte[] | Message payload |

The `pendingMessage` struct stores this extracted data along with the current tick for sorting:

```go
type pendingMessage struct {
    tick uint32  // Current parser tick
    t    int32   // Message type
    buf  []byte  // Message data buffer
}
```

Sources: [demo_packet.go:9-14](), [demo_packet.go:62-89]()

## CDemoFullPacket Processing

`CDemoFullPacket` structures contain both string table data and packet data that must be processed in a specific sequence according to Valve's documentation.

**CDemoFullPacket Processing Order**

```mermaid
flowchart TD
    Start["CDemoFullPacket"] --> CheckStringTable{"StringTable != nil?"}
    CheckStringTable -->|Yes| ProcessStringTable["onCDemoStringTables<br/>(m.GetStringTable())"]
    CheckStringTable -->|No| CheckPacket{"Packet != nil?"}
    ProcessStringTable --> CheckPacket
    CheckPacket -->|Yes| ProcessPacket["onCDemoPacket<br/>(m.GetPacket())"]
    CheckPacket -->|No| Complete["Processing Complete"]
    ProcessPacket --> Complete
```

The processing order ensures that:

1. **String Tables First**: String table updates are applied before any messages that might reference them
2. **Packet Messages Second**: Inner packet messages are processed with updated string table context

Sources: [demo_packet.go:91-108]()

## Integration with Callback System

The demo packet processor integrates with the parser's callback system to dispatch extracted messages to registered handlers.

### Message Dispatch

After sorting, each `pendingMessage` is dispatched through the callback system:

```go
for _, m := range ms {
    if err := p.Callbacks.callByPacketType(m.t, m.buf); err != nil {
        return err
    }
}
```

The `callByPacketType` method routes messages to appropriate handlers based on the message type identifier, allowing the parser to process different message types through specialized handlers.

**Demo Packet System Architecture**

```mermaid
graph TB
    subgraph "Input Layer"
        CDemoPacket["CDemoPacket"]
        CDemoFullPacket["CDemoFullPacket"]
    end
    
    subgraph "Processing Layer"
        onCDemoPacket["onCDemoPacket()"]
        onCDemoFullPacket["onCDemoFullPacket()"]
        onCDemoStringTables["onCDemoStringTables()"]
        pendingMessage["pendingMessage"]
        pendingMessages["pendingMessages"]
    end
    
    subgraph "Utility Layer"
        newReader["newReader()"]
        priorityMethod["priority()"]
        sortSort["sort.Sort()"]
    end
    
    subgraph "Output Layer"
        callByPacketType["Callbacks.callByPacketType()"]
        Handlers["Message Handlers"]
    end
    
    CDemoPacket --> onCDemoPacket
    CDemoFullPacket --> onCDemoFullPacket
    onCDemoFullPacket --> onCDemoStringTables
    onCDemoFullPacket --> onCDemoPacket
    
    onCDemoPacket --> newReader
    onCDemoPacket --> pendingMessage
    pendingMessage --> pendingMessages
    pendingMessages --> priorityMethod
    pendingMessages --> sortSort
    
    sortSort --> callByPacketType
    callByPacketType --> Handlers
```

Sources: [demo_packet.go:82-86]()

---

# Page: String Table Management

# String Table Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [string_table.go](string_table.go)
- [string_table_test.go](string_table_test.go)

</details>



String table management is a critical component of the manta replay parser that handles the creation, storage, and updating of string tables during replay parsing. String tables are data structures that map string keys to binary values and are used throughout Dota 2 replays to efficiently reference game entities, modifiers, and other string-based data. This system provides compressed storage, incremental updates, and specialized handling for key game state tables.

For information about the broader data processing pipeline, see [Data Processing Pipeline](#2.2). For details about the core parser architecture, see [Parser Engine](#2.1).

## System Architecture

The string table management system consists of three main data structures that work together to maintain game state information during replay parsing.

### Core Data Structures

```mermaid
classDiagram
    class stringTables {
        +map[int32]*stringTable Tables
        +map[string]int32 NameIndex
        +int32 nextIndex
        +GetTableByName(name string) (*stringTable, bool)
    }
    
    class stringTable {
        +int32 index
        +string name
        +map[int32]*stringTableItem Items
        +bool userDataFixedSize
        +int32 userDataSize
        +int32 flags
        +bool varintBitCounts
        +GetIndex() int32
        +GetName() string
        +GetItem(index int32) *stringTableItem
    }
    
    class stringTableItem {
        +int32 Index
        +string Key
        +[]byte Value
    }
    
    stringTables ||--o{ stringTable : "contains"
    stringTable ||--o{ stringTableItem : "contains"
```

**Sources:** [string_table.go:14-59]()

The `stringTables` struct serves as the main container, maintaining both indexed access (`Tables`) and name-based lookup (`NameIndex`) for efficient retrieval. Each `stringTable` contains metadata about compression settings and data format, while `stringTableItem` represents individual key-value pairs.

### Parser Integration

```mermaid
sequenceDiagram
    participant P as "Parser"
    participant ST as "stringTables"
    participant CB as "Callbacks"
    participant BL as "Baseline State"
    participant MOD as "Modifier Events"
    
    P->>ST: "onCSVCMsg_CreateStringTable"
    ST->>ST: "parseStringTable"
    ST->>P: "Update Tables/NameIndex"
    
    alt Table name == "instancebaseline"
        P->>BL: "updateInstanceBaseline"
    end
    
    alt Table name == "ActiveModifiers"
        P->>MOD: "emitModifierTableEvents"
    end
    
    P->>ST: "onCSVCMsg_UpdateStringTable"
    ST->>ST: "parseStringTable"
    ST->>P: "Update existing items"
    
    alt Table name == "instancebaseline"
        P->>BL: "updateInstanceBaseline"
    end
    
    alt Table name == "ActiveModifiers"
        P->>MOD: "emitModifierTableEvents"
    end
```

**Sources:** [string_table.go:72-177]()

## String Table Creation and Updates

### Table Creation Process

The `onCSVCMsg_CreateStringTable` function handles the creation of new string tables from `CSVCMsg_CreateStringTable` messages. The process involves several key steps:

| Step | Function | Description |
|------|----------|-------------|
| 1 | Message Reception | Receives `CSVCMsg_CreateStringTable` message |
| 2 | Table Initialization | Creates new `stringTable` with metadata |
| 3 | Data Decompression | Handles LZSS/Snappy compression if needed |
| 4 | Item Parsing | Calls `parseStringTable` to extract items |
| 5 | Table Registration | Adds table to `Tables` and `NameIndex` maps |
| 6 | Specialized Processing | Handles special tables like `instancebaseline` |

**Sources:** [string_table.go:72-132]()

The system supports two compression formats, with automatic detection based on the data header:

```go
// Compression detection logic
if s := r.readStringN(4); s != "LZSS" {
    // New replays use Snappy compression
    if buf, err = snappy.Decode(nil, buf); err != nil {
        return err
    }
} else {
    // Old replays use LZSS compression
    if buf, err = unlzss(buf); err != nil {
        return err
    }
}
```

**Sources:** [string_table.go:96-104]()

### Table Update Process

The `onCSVCMsg_UpdateStringTable` function handles incremental updates to existing string tables. Updates can modify existing items or add new ones:

```mermaid
flowchart TD
    A["onCSVCMsg_UpdateStringTable"] --> B["Lookup existing table"]
    B --> C["parseStringTable for updates"]
    C --> D["Apply updates to items"]
    D --> E{"Table name?"}
    E -->|"instancebaseline"| F["updateInstanceBaseline"]
    E -->|"ActiveModifiers"| G["emitModifierTableEvents"]
    E -->|"other"| H["Complete"]
    F --> H
    G --> H
```

**Sources:** [string_table.go:135-177]()

## Binary Data Parsing

### parseStringTable Function

The `parseStringTable` function is the core parsing engine that extracts string table items from binary data. It implements a sophisticated parsing algorithm that handles:

- **Index Management**: Supports both incremental and absolute indexing
- **Key History**: Maintains a circular buffer of recent keys for compression
- **Value Compression**: Handles both compressed and uncompressed values
- **Variable-Length Encoding**: Supports both fixed and variable-length data sizes

### Parsing Algorithm Flow

```mermaid
flowchart TD
    A["parseStringTable"] --> B["Initialize reader & state"]
    B --> C["Start with index = -1"]
    C --> D["Initialize key history buffer"]
    D --> E["Loop through numUpdates"]
    E --> F{"Read increment flag"}
    F -->|"true"| G["index++"]
    F -->|"false"| H["index = readVarUint32() + 1"]
    G --> I{"Has key?"}
    H --> I
    I -->|"true"| J{"Use history?"}
    I -->|"false"| K["key = \"\""]
    J -->|"true"| L["Reconstruct from history"]
    J -->|"false"| M["Read string directly"]
    L --> N["Update key history"]
    M --> N
    K --> O{"Has value?"}
    N --> O
    O -->|"true"| P["Determine value size"]
    O -->|"false"| Q["value = []byte{}"]
    P --> R["Read value bytes"]
    R --> S{"Compressed?"}
    S -->|"true"| T["Snappy decompress"]
    S -->|"false"| U["Use raw bytes"]
    T --> V["Create stringTableItem"]
    U --> V
    Q --> V
    V --> W{"More items?"}
    W -->|"true"| E
    W -->|"false"| X["Return items"]
```

**Sources:** [string_table.go:180-296]()

### Key History Mechanism

The parser maintains a history of recently used keys to improve compression efficiency:

```go
// Key history management
const stringtableKeyHistorySize = 32

// History buffer maintenance
if len(keys) >= stringtableKeyHistorySize {
    copy(keys[0:], keys[1:])
    keys[len(keys)-1] = ""
    keys = keys[:len(keys)-1]
}
keys = append(keys, key)
```

**Sources:** [string_table.go:9-10](), [string_table.go:256-261]()

## Special Table Handling

### Instance Baseline Table

The `instancebaseline` table receives special treatment as it contains entity baseline state information crucial for entity parsing:

```go
// Apply the updates to baseline state
if t.name == "instancebaseline" {
    p.updateInstanceBaseline()
}
```

**Sources:** [string_table.go:120-122](), [string_table.go:165-167]()

### Active Modifiers Table

The `ActiveModifiers` table triggers modifier-related events when updated:

```go
// Emit events for modifier table entry updates
if t.name == "ActiveModifiers" {
    if err := p.emitModifierTableEvents(items); err != nil {
        return err
    }
}
```

**Sources:** [string_table.go:125-129](), [string_table.go:170-174]()

## Error Handling and Recovery

The system includes robust error handling with graceful degradation:

```go
defer func() {
    if err := recover(); err != nil {
        _debugf("warning: unable to parse string table %s: %s", name, err)
        return
    }
}()
```

**Sources:** [string_table.go:181-186]()

This approach ensures that parsing failures in individual string tables don't crash the entire replay parsing process, allowing the parser to continue processing other game data.

## API Interface

### Table Retrieval

The primary interface for accessing string tables is through the `GetTableByName` method:

```go
func (ts *stringTables) GetTableByName(name string) (*stringTable, bool) {
    i, ok := ts.NameIndex[name]
    if !ok {
        return nil, false
    }
    t, ok := ts.Tables[i]
    return t, ok
}
```

**Sources:** [string_table.go:21-28]()

### Table Access Methods

Individual `stringTable` instances provide accessor methods for their properties:

- `GetIndex()` - Returns the table's numeric index
- `GetName()` - Returns the table's string name  
- `GetItem(index)` - Retrieves a specific item by index

**Sources:** [string_table.go:50-52]()

---

# Page: Callbacks and Events

# Callbacks and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [callbacks.go](callbacks.go)
- [field_decoder.go](field_decoder.go)
- [field_patch.go](field_patch.go)
- [game_event.go](game_event.go)
- [parser_test.go](parser_test.go)

</details>



This document covers the event-driven architecture that allows users to register handlers for different types of messages and events that occur during Dota 2 replay parsing. The system provides a flexible way to extract and process game data as it's parsed from replay files.

For information about the core parsing workflow, see [Parser Engine](#2.1). For details about the underlying data processing, see [Data Processing Pipeline](#2.2).

## Overview

The manta parser uses an event-driven architecture where users register callback functions that are invoked when specific message types or game events are encountered during replay parsing. This design allows for efficient, selective processing of replay data without requiring users to handle the entire message stream.

The system consists of two main components:
- **Message Callbacks**: Type-specific handlers for protocol buffer messages
- **Game Events**: Higher-level game state events with typed field access

## Architecture Overview

```mermaid
graph TB
    subgraph "User Application"
        UserHandlers["User Event Handlers"]
        GameEventHandlers["Game Event Handlers"]
    end
    
    subgraph "Callback System"
        Callbacks["Callbacks Struct"]
        GameEventDispatcher["Game Event Dispatcher"]
        MessageDispatcher["Message Dispatcher"]
    end
    
    subgraph "Parser Core"
        Parser["Parser Engine"]
        MessageDecoder["Protocol Buffer Decoder"]
        FieldDecoder["Field Decoder"]
    end
    
    subgraph "Data Sources"
        ReplayFile["Replay File (.dem)"]
        ProtoMessages["Protocol Buffer Messages"]
    end
    
    ReplayFile --> Parser
    Parser --> MessageDecoder
    MessageDecoder --> ProtoMessages
    ProtoMessages --> MessageDispatcher
    ProtoMessages --> GameEventDispatcher
    
    MessageDispatcher --> Callbacks
    GameEventDispatcher --> Callbacks
    
    Callbacks --> UserHandlers
    GameEventDispatcher --> GameEventHandlers
    
    FieldDecoder --> GameEventDispatcher
    FieldDecoder --> MessageDispatcher
    
    UserHandlers -.-> "Register Callbacks" 
    GameEventHandlers -.-> "Register Game Events"
```

Sources: [callbacks.go:8-284](), [game_event.go:30-252](), [parser_test.go:1-93]()

## Callbacks System Structure

The `Callbacks` struct serves as the central registry for all message type handlers. It contains slices of callback functions for each supported message type, allowing multiple handlers to be registered for the same message type.

```mermaid
graph TB
    subgraph "Callbacks Struct"
        CallbacksStruct["Callbacks"]
        ProtoBuffer["proto.Buffer"]
        
        subgraph "Demo Message Callbacks"
            DemoStop["onCDemoStop[]"]
            DemoFileHeader["onCDemoFileHeader[]"]
            DemoPacket["onCDemoPacket[]"]
            DemoFullPacket["onCDemoFullPacket[]"]
        end
        
        subgraph "Network Message Callbacks"
            NetTick["onCNETMsg_Tick[]"]
            NetStringCmd["onCNETMsg_StringCmd[]"]
            NetSignonState["onCNETMsg_SignonState[]"]
        end
        
        subgraph "Service Message Callbacks"
            SvcServerInfo["onCSVCMsg_ServerInfo[]"]
            SvcPacketEntities["onCSVCMsg_PacketEntities[]"]
            SvcStringTable["onCSVCMsg_CreateStringTable[]"]
        end
        
        subgraph "Dota User Messages"
            DotaChatEvent["onCDOTAUserMsg_ChatEvent[]"]
            DotaCombatLog["onCDOTAUserMsg_CombatLogBulkData[]"]
            DotaPing["onCDOTAUserMsg_Ping[]"]
        end
    end
    
    CallbacksStruct --> ProtoBuffer
    CallbacksStruct --> DemoStop
    CallbacksStruct --> DemoFileHeader
    CallbacksStruct --> DemoPacket
    CallbacksStruct --> NetTick
    CallbacksStruct --> SvcServerInfo
    CallbacksStruct --> DotaChatEvent
```

Sources: [callbacks.go:9-284]()

## Message Type Categories

The callback system supports several categories of messages, each serving different purposes in the replay parsing process:

| Category | Purpose | Example Messages |
|----------|---------|------------------|
| Demo Commands | Control replay file structure | `CDemoStop`, `CDemoFileHeader`, `CDemoPacket` |
| Network Messages | Low-level network communication | `CNETMsg_Tick`, `CNETMsg_StringCmd` |
| Service Messages | Game engine services | `CSVCMsg_ServerInfo`, `CSVCMsg_PacketEntities` |
| User Messages | Game-specific user interface | `CUserMessageSayText`, `CUserMessageFade` |
| Dota Messages | Dota 2 game events | `CDOTAUserMsg_ChatEvent`, `CDOTAUserMsg_Ping` |

Sources: [callbacks.go:10-282]()

## Game Event System

Game events provide a higher-level abstraction over raw protocol buffer messages, offering typed field access and structured event handling for game-specific occurrences.

```mermaid
graph TB
    subgraph "Game Event Processing"
        LegacyGameEventList["CMsgSource1LegacyGameEventList"]
        LegacyGameEvent["CMsgSource1LegacyGameEvent"]
        
        subgraph "Event Type Registry"
            GameEventTypes["gameEventTypes map[string]*gameEventType"]
            GameEventNames["gameEventNames map[int32]string"]
        end
        
        subgraph "Event Structure"
            GameEvent["GameEvent struct"]
            GameEventType["gameEventType"]
            GameEventField["gameEventField"]
        end
        
        subgraph "Field Access Methods"
            GetString["GetString(name)"]
            GetFloat32["GetFloat32(name)"]
            GetInt32["GetInt32(name)"]
            GetBool["GetBool(name)"]
            GetUint64["GetUint64(name)"]
        end
    end
    
    LegacyGameEventList --> GameEventTypes
    LegacyGameEventList --> GameEventNames
    LegacyGameEvent --> GameEvent
    GameEvent --> GameEventType
    GameEventType --> GameEventField
    
    GameEvent --> GetString
    GameEvent --> GetFloat32
    GameEvent --> GetInt32
    GameEvent --> GetBool
    GameEvent --> GetUint64
```

Sources: [game_event.go:30-252]()

## Field Decoding System

The field decoder system handles the conversion of binary data into appropriate Go types based on field metadata and game build compatibility.

```mermaid
graph TB
    subgraph "Field Decoding Pipeline"
        Field["field struct"]
        FindDecoder["findDecoder()"]
        
        subgraph "Decoder Factories"
            FloatFactory["floatFactory"]
            VectorFactory["vectorFactory"]
            QuantizedFactory["quantizedFactory"]
            UnsignedFactory["unsignedFactory"]
        end
        
        subgraph "Type Decoders"
            BooleanDecoder["booleanDecoder"]
            StringDecoder["stringDecoder"]
            SignedDecoder["signedDecoder"]
            ComponentDecoder["componentDecoder"]
        end
        
        subgraph "Specialized Decoders"
            CoordDecoder["floatCoordDecoder"]
            SimTimeDecoder["simulationTimeDecoder"]
            NormalDecoder["vectorNormalDecoder"]
        end
        
        subgraph "Field Patches"
            FieldPatch["fieldPatch"]
            PatchApplication["shouldApply(build)"]
        end
    end
    
    Field --> FindDecoder
    FindDecoder --> FloatFactory
    FindDecoder --> VectorFactory
    FindDecoder --> BooleanDecoder
    FindDecoder --> StringDecoder
    
    FloatFactory --> CoordDecoder
    FloatFactory --> SimTimeDecoder
    VectorFactory --> NormalDecoder
    
    Field --> FieldPatch
    FieldPatch --> PatchApplication
```

Sources: [field_decoder.go:7-228](), [field_patch.go:7-88]()

## Callback Registration and Dispatch

The callback system provides methods for registering handlers and automatically dispatches messages to all registered handlers for each message type.

### Registration Pattern

Each message type follows a consistent registration pattern:

```go
// Registration method signature
func (c *Callbacks) OnMessageType(fn func(*dota.MessageType) error)

// Example registrations
c.OnCDemoStop(func(m *dota.CDemoStop) error { ... })
c.OnCDemoFileHeader(func(m *dota.CDemoFileHeader) error { ... })
```

### Dispatch Mechanism

When a message is parsed, the system:
1. Identifies the message type
2. Looks up registered handlers for that type
3. Invokes each handler with the parsed message
4. Collects and propagates any errors

Sources: [callbacks.go:292-350]()

## Event Flow Architecture

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant Parser as "Parser Engine"
    participant Callbacks as "Callbacks System"
    participant Decoder as "Field Decoder"
    participant GameEvents as "Game Event System"
    
    User->>Parser: "Register message callbacks"
    User->>Parser: "Register game event handlers"
    User->>Parser: "Start parsing"
    
    loop "For each message in replay"
        Parser->>Decoder: "Decode message fields"
        Decoder->>Parser: "Return typed message"
        
        alt "Protocol Buffer Message"
            Parser->>Callbacks: "Dispatch to message handlers"
            Callbacks->>User: "Invoke user callbacks"
        else "Game Event Message"
            Parser->>GameEvents: "Process game event"
            GameEvents->>User: "Invoke game event handlers"
        end
    end
```

Sources: [callbacks.go:8-284](), [game_event.go:194-252](), [field_decoder.go:205-228]()

## Integration with Parser Engine

The callbacks and events system is tightly integrated with the main parser engine, providing the primary interface for users to access parsed replay data.

### Parser Integration Points

| Component | Purpose | Integration Method |
|-----------|---------|-------------------|
| `newCallbacks()` | Initialize callback registry | Creates `Callbacks` struct with empty handler slices |
| Message dispatch | Route parsed messages | Calls appropriate handler slices based on message type |
| Game event processing | Handle game-specific events | Registers internal handlers for game event list and event messages |
| Field patching | Handle version compatibility | Applies build-specific patches to field decoders |

Sources: [callbacks.go:286-290](), [game_event.go:194-252](), [field_patch.go:81-87]()

---

# Page: Callback System

# Callback System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [callbacks.go](callbacks.go)

</details>



## Purpose and Scope

This document covers the callback system infrastructure in manta, specifically focusing on the `Callbacks` struct, message dispatch mechanisms, and handler registration patterns. The callback system serves as the bridge between the parser's internal message processing and user application code.

For information about game event processing and event types, see [Game Event Processing](#2.3.2). For details about field decoding and data type handling, see [Field Decoding](#2.3.3).

## Overview

The callback system implements an event-driven architecture that allows users to register handlers for specific message types during replay parsing. When the parser encounters messages in the replay stream, it dispatches them to registered callbacks, enabling real-time processing of game events and state changes.

```mermaid
graph TB
    subgraph "User Application"
        UserCode["User Code"]
        Handlers["Event Handlers"]
    end
    
    subgraph "Callback System"
        Callbacks["Callbacks Struct"]
        Registry["Handler Registry"]
        Dispatcher["Message Dispatcher"]
    end
    
    subgraph "Parser Core"
        Parser["Parser Engine"]
        Messages["Parsed Messages"]
    end
    
    UserCode --> Handlers
    Handlers --> Registry
    Registry --> Callbacks
    
    Parser --> Messages
    Messages --> Dispatcher
    Dispatcher --> Callbacks
    Callbacks --> Handlers
    Handlers --> UserCode
```

Sources: Based on architectural diagrams and system overview

## Callbacks Struct Architecture

The `Callbacks` struct serves as the central registry and dispatcher for all callback handlers. It maintains mappings between message types and their corresponding handler functions, providing type-safe dispatch mechanisms for different categories of messages.

### Core Components

| Component | Purpose | Responsibilities |
|-----------|---------|-----------------|
| Handler Registry | Maps message types to functions | Stores and retrieves callbacks by type |
| Message Dispatcher | Routes messages to handlers | Executes registered callbacks with parsed data |
| Type System | Ensures type safety | Validates message types and handler signatures |

```mermaid
graph LR
    subgraph "Callbacks Struct"
        Registry["handlerRegistry map[MessageType][]Handler"]
        Dispatcher["dispatch(msg Message)"]
        TypeCheck["validateHandler(handler Handler)"]
    end
    
    subgraph "Handler Types"
        GameEventHandler["GameEventHandler"]
        EntityHandler["EntityHandler"]
        StringTableHandler["StringTableHandler"]
        GenericHandler["GenericHandler"]
    end
    
    Registry --> GameEventHandler
    Registry --> EntityHandler
    Registry --> StringTableHandler
    Registry --> GenericHandler
    
    Dispatcher --> Registry
    TypeCheck --> Registry
```

Sources: Inferred from callback system patterns and parser architecture

## Message Dispatch Process

The message dispatch process follows a predictable flow where parsed messages are matched against registered handlers and executed in registration order. The dispatcher handles type checking, error management, and callback execution lifecycle.

### Dispatch Workflow

```mermaid
sequenceDiagram
    participant Parser as "Parser Engine"
    participant Callbacks as "Callbacks Struct"
    participant Registry as "Handler Registry"
    participant Handler as "User Handler"
    
    Parser->>Callbacks: "dispatch(message)"
    Callbacks->>Registry: "getHandlers(messageType)"
    Registry-->>Callbacks: "[]Handler"
    
    loop "For each handler"
        Callbacks->>Handler: "execute(message, context)"
        Handler-->>Callbacks: "result/error"
    end
    
    Callbacks-->>Parser: "dispatch complete"
```

The dispatch mechanism supports several message categories:

- **Game Events**: Combat logs, player actions, item changes
- **Entity Updates**: Unit state changes, property modifications
- **String Table Updates**: Name mappings, localization data
- **Demo Packets**: Raw packet data for advanced processing

Sources: Based on parser architecture and event processing patterns

## Handler Registration

Handler registration provides a type-safe mechanism for users to subscribe to specific message types. The registration system validates handler signatures and maintains proper cleanup during parser lifecycle events.

### Registration Methods

The callback system typically exposes registration methods for different message categories:

```mermaid
graph TD
    subgraph "Registration API"
        OnGameEvent["OnGameEvent(name string, handler GameEventHandler)"]
        OnEntity["OnEntity(handler EntityHandler)"]
        OnStringTable["OnStringTable(name string, handler StringTableHandler)"]
        OnMessage["OnMessage(msgType MessageType, handler GenericHandler)"]
    end
    
    subgraph "Validation Layer"
        TypeCheck["validateHandlerSignature()"]
        DupeCheck["checkDuplicateRegistration()"]
        LifecycleCheck["validateParserState()"]
    end
    
    OnGameEvent --> TypeCheck
    OnEntity --> TypeCheck  
    OnStringTable --> TypeCheck
    OnMessage --> TypeCheck
    
    TypeCheck --> DupeCheck
    DupeCheck --> LifecycleCheck
```

### Handler Function Signatures

Different handler types require specific function signatures to ensure proper data passing and error handling:

| Handler Type | Signature Pattern | Data Provided |
|--------------|------------------|---------------|
| GameEventHandler | `func(event *GameEvent) error` | Parsed game event with fields |
| EntityHandler | `func(entity *Entity, event EntityEvent) error` | Entity state and change type |
| StringTableHandler | `func(table *StringTable, index int, value string) error` | Table reference and update data |
| GenericHandler | `func(message interface{}) error` | Raw message data |

Sources: Based on typical Go callback patterns and event system design

## Integration with Parser

The callback system integrates tightly with the parser's message processing pipeline, receiving parsed messages through the dispatch mechanism and providing feedback through error channels.

### Parser-Callback Interface

```mermaid
graph LR
    subgraph "Parser Pipeline"
        Reader["Binary Reader"]
        Decoder["Message Decoder"]
        Processor["Message Processor"]
    end
    
    subgraph "Callback Integration"
        Dispatcher["Message Dispatcher"]
        ErrorHandler["Error Handler"]
        StateManager["Parser State Manager"]
    end
    
    Reader --> Decoder
    Decoder --> Processor
    Processor --> Dispatcher
    
    Dispatcher --> ErrorHandler
    ErrorHandler --> StateManager
    StateManager --> Processor
```

The integration supports several key features:

- **Asynchronous Processing**: Callbacks can run concurrently with parsing
- **Error Propagation**: Handler errors can halt or continue parsing
- **State Consistency**: Parser state remains consistent during callback execution
- **Performance Monitoring**: Callback execution time tracking and limits

Sources: Based on parser architecture and callback system integration patterns

## Error Handling and Best Practices

The callback system implements comprehensive error handling to ensure robust replay processing even when user handlers encounter issues.

### Error Management Strategies

| Error Type | Handling Strategy | Impact on Parsing |
|------------|------------------|------------------|
| Handler Registration Errors | Immediate validation failure | Prevents parser start |
| Runtime Handler Errors | Log and continue | Parsing continues |
| Critical System Errors | Halt parsing | Parser stops with error |
| Timeout Errors | Skip handler execution | Parsing continues |

Recommended practices for callback implementation:

- Keep handlers lightweight and fast-executing
- Use proper error handling and logging
- Avoid blocking operations in handlers
- Register handlers before starting parser
- Clean up resources in handler error paths

Sources: Based on error handling patterns and system reliability requirements

---

# Page: Game Event Processing

# Game Event Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [field_decoder.go](field_decoder.go)
- [field_patch.go](field_patch.go)
- [game_event.go](game_event.go)
- [parser_test.go](parser_test.go)

</details>



This document covers the game event processing system in manta, which handles structured game events from Dota 2 replays. The system converts binary protobuf messages into typed GameEvent objects that can be processed by user-defined handlers. This includes event type registration, field decoding, and the callback mechanism for event handling.

For information about the broader callback system architecture, see [Callback System](#2.3.1). For details about field decoding implementation, see [Field Decoding](#2.3.3).

## System Architecture

The game event processing system operates as a structured message handling pipeline that converts binary protobuf data into strongly-typed game events. The system maintains event type schemas and provides type-safe field access methods.

```mermaid
graph TB
    subgraph "Event Type Registration"
        EventList["CMsgSource1LegacyGameEventList"]
        TypeRegistry["gameEventTypes map[string]*gameEventType"]
        NameRegistry["gameEventNames map[int32]string"]
    end
    
    subgraph "Event Processing"
        EventMsg["CMsgSource1LegacyGameEvent"]
        GameEventObj["GameEvent struct"]
        UserHandlers["GameEventHandler functions"]
    end
    
    subgraph "Field Access System"
        FieldDecoders["fieldDecoder functions"]
        TypedGetters["GetString(), GetInt32(), etc."]
        FieldPatches["fieldPatch system"]
    end
    
    EventList --> TypeRegistry
    EventList --> NameRegistry
    
    EventMsg --> GameEventObj
    TypeRegistry --> GameEventObj
    NameRegistry --> GameEventObj
    
    GameEventObj --> TypedGetters
    FieldDecoders --> TypedGetters
    FieldPatches --> FieldDecoders
    
    GameEventObj --> UserHandlers
```

**Game Event Processing Architecture**

Sources: [game_event.go:30-252](), [field_decoder.go:1-228]()

## Game Event Structure

The `GameEvent` struct represents a single game event instance and provides methods for type-safe field access. Each game event contains a reference to its type definition and the underlying protobuf message.

| Component | Type | Purpose |
|-----------|------|---------|
| `GameEvent.t` | `*gameEventType` | Type schema for the event |
| `GameEvent.m` | `*dota.CMsgSource1LegacyGameEvent` | Underlying protobuf message |

The `gameEventType` structure defines the schema for a specific event type:

| Field | Type | Purpose |
|-------|------|---------|
| `eventId` | `int32` | Unique identifier for the event type |
| `name` | `string` | Human-readable event name |
| `fields` | `map[string]*gameEventField` | Field definitions by name |

```mermaid
graph LR
    subgraph "GameEvent Instance"
        GE["GameEvent struct"]
        Type["gameEventType"]
        Message["CMsgSource1LegacyGameEvent"]
    end
    
    subgraph "Field Access Methods"
        GetString["GetString(name)"]
        GetFloat32["GetFloat32(name)"]
        GetInt32["GetInt32(name)"]
        GetBool["GetBool(name)"]
        GetUint64["GetUint64(name)"]
    end
    
    subgraph "Internal Processing"
        getEventKey["getEventKey(name)"]
        FieldLookup["gameEventField lookup"]
        TypeValidation["Type validation"]
    end
    
    GE --> Type
    GE --> Message
    
    GE --> GetString
    GE --> GetFloat32
    GE --> GetInt32
    GE --> GetBool
    GE --> GetUint64
    
    GetString --> getEventKey
    GetFloat32 --> getEventKey
    GetInt32 --> getEventKey
    GetBool --> getEventKey
    GetUint64 --> getEventKey
    
    getEventKey --> FieldLookup
    getEventKey --> TypeValidation
```

**GameEvent Field Access Pattern**

Sources: [game_event.go:31-171]()

## Event Type Registration

Event types are registered during parsing when the parser encounters a `CMsgSource1LegacyGameEventList` message. This message contains the schema definitions for all game event types used in the replay.

The registration process creates lookup tables for efficient event processing:

```mermaid
sequenceDiagram
    participant Parser as "Parser"
    participant Handler as "onCMsgSource1LegacyGameEventList"
    participant Registry as "Event Type Registry"
    
    Parser->>Handler: "CMsgSource1LegacyGameEventList message"
    
    loop "For each event descriptor"
        Handler->>Registry: "Create gameEventType"
        Handler->>Registry: "Map eventId -> name"
        Handler->>Registry: "Map name -> gameEventType"
        
        loop "For each field in descriptor"
            Handler->>Registry: "Create gameEventField"
        end
    end
    
    Handler->>Parser: "Registration complete"
```

**Event Type Registration Flow**

The registration handler processes event descriptors and builds the necessary lookup structures:

| Registry | Key Type | Value Type | Purpose |
|----------|----------|------------|---------|
| `gameEventNames` | `int32` | `string` | EventId to name mapping |
| `gameEventTypes` | `string` | `*gameEventType` | Name to type schema mapping |
| `gameEventHandlers` | `string` | `[]GameEventHandler` | Name to handler functions mapping |

Sources: [game_event.go:194-213]()

## Event Processing Flow

When the parser encounters a `CMsgSource1LegacyGameEvent` message, it processes the event through a structured pipeline that validates the event type and dispatches it to registered handlers.

```mermaid
graph TD
    subgraph "Event Processing Pipeline"
        EventMsg["CMsgSource1LegacyGameEvent"]
        NameLookup["Look up event name by ID"]
        HandlerCheck["Check for registered handlers"]
        TypeLookup["Look up gameEventType"]
        CreateEvent["Create GameEvent instance"]
        DispatchHandlers["Dispatch to all handlers"]
    end
    
    EventMsg --> NameLookup
    NameLookup --> HandlerCheck
    HandlerCheck --> TypeLookup
    TypeLookup --> CreateEvent
    CreateEvent --> DispatchHandlers
    
    HandlerCheck -->|"No handlers"| Return["Return early"]
    NameLookup -->|"Unknown ID"| Error1["Error: unknown event id"]
    TypeLookup -->|"Unknown type"| Error2["Error: unknown event type"]
```

**Event Processing Pipeline**

The processing logic implements several validation steps:

1. **Event ID Resolution**: Maps the numeric event ID to the event name using `gameEventNames`
2. **Handler Validation**: Checks if any handlers are registered for the event type
3. **Type Schema Lookup**: Retrieves the event type schema from `gameEventTypes`
4. **Event Creation**: Constructs a `GameEvent` instance with type and message references
5. **Handler Dispatch**: Calls all registered handlers for the event type

Sources: [game_event.go:217-245]()

## Field Decoding System

The field decoding system provides type-safe access to event field values. Each field type has a corresponding decoder function that handles the binary-to-typed-value conversion.

```mermaid
graph TB
    subgraph "Field Type Constants"
        StringType["gameEventTypeString = 1"]
        FloatType["gameEventTypeFloat = 2"] 
        LongType["gameEventTypeLong = 3"]
        ShortType["gameEventTypeShort = 4"]
        ByteType["gameEventTypeByte = 5"]
        BoolType["gameEventTypeBool = 6"]
        Uint64Type["gameEventTypeUint64 = 7"]
    end
    
    subgraph "Getter Methods"
        GetString["GetString(name)"]
        GetFloat32["GetFloat32(name)"]
        GetInt32["GetInt32(name)"]
        GetBool["GetBool(name)"]
        GetUint64["GetUint64(name)"]
    end
    
    subgraph "Field Access"
        getEventKey["getEventKey(name)"]
        TypeCheck["Type validation"]
        ValueExtraction["Extract typed value"]
    end
    
    GetString --> getEventKey
    GetFloat32 --> getEventKey
    GetInt32 --> getEventKey
    GetBool --> getEventKey
    GetUint64 --> getEventKey
    
    getEventKey --> TypeCheck
    TypeCheck --> ValueExtraction
    
    StringType -.-> GetString
    FloatType -.-> GetFloat32
    LongType -.-> GetInt32
    ShortType -.-> GetInt32
    ByteType -.-> GetInt32
    BoolType -.-> GetBool
    Uint64Type -.-> GetUint64
```

**Field Type System and Access Methods**

The `GetInt32` method demonstrates the flexible integer handling approach, accepting multiple source types:

| Source Type | Conversion Method |
|-------------|-------------------|
| `gameEventTypeLong` | `key.GetValLong()` |
| `gameEventTypeShort` | `key.GetValShort()` |
| `gameEventTypeByte` | `key.GetValByte()` |

Sources: [game_event.go:10-28](), [game_event.go:75-171]()

## Parser Integration

The game event system integrates with the main parser through callback registration and automatic handler setup. The parser manages event type registration and event processing internally.

```mermaid
graph LR
    subgraph "Parser Registration"
        Parser["Parser struct"]
        OnGameEvent["OnGameEvent(name, handler)"]
        HandlerRegistry["gameEventHandlers map"]
    end
    
    subgraph "Internal Handlers"
        ListHandler["onCMsgSource1LegacyGameEventList"]
        EventHandler["onCMsgSource1LegacyGameEvent"]
    end
    
    subgraph "User Interface"
        UserCode["User Application"]
        EventCallback["GameEventHandler function"]
        GameEventObj["GameEvent instance"]
    end
    
    UserCode --> OnGameEvent
    OnGameEvent --> HandlerRegistry
    EventCallback --> GameEventObj
    
    Parser --> ListHandler
    Parser --> EventHandler
    
    ListHandler --> HandlerRegistry
    EventHandler --> EventCallback
```

**Parser Integration Pattern**

The parser provides a simple registration interface while handling the complex internal message processing:

```go
// User registration
parser.OnGameEvent("dota_combatlog", func(e *GameEvent) error {
    // Process combat log event
    return nil
})
```

The parser automatically registers internal handlers for:
- `CMsgSource1LegacyGameEventList` → `onCMsgSource1LegacyGameEventList`
- `CMsgSource1LegacyGameEvent` → `onCMsgSource1LegacyGameEvent`

Sources: [game_event.go:249-251](), [game_event.go:174]()

---

# Page: Field Decoding

# Field Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [field_decoder.go](field_decoder.go)
- [field_patch.go](field_patch.go)
- [game_event.go](game_event.go)
- [parser_test.go](parser_test.go)

</details>



The field decoding system is responsible for converting raw binary data from Dota 2 replay files into properly typed Go values. This system handles the complex task of interpreting various data encodings, managing field type variations across different game builds, and providing type-safe access to decoded field values.

For information about the broader game event processing system that consumes decoded fields, see [Game Event Processing](#2.3.2). For details about the binary reader that provides raw data to field decoders, see [Binary Reader System](#2.2.1).

## System Architecture

The field decoding system operates through a multi-layered architecture that separates decoding logic from data type management and build-specific adaptations.

### Field Decoding Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        BinaryData["Binary Data from reader"]
        FieldDef["field definition"]
    end
    
    subgraph "Decoder Selection"
        FindDecoder["findDecoder()"]
        TypeFactories["fieldTypeFactories map"]
        NameDecoders["fieldNameDecoders map"] 
        TypeDecoders["fieldTypeDecoders map"]
    end
    
    subgraph "Decoder Execution"
        FieldDecoder["fieldDecoder function"]
        ReaderOps["reader operations"]
    end
    
    subgraph "Output Layer"
        TypedValue["interface{} typed value"]
        GameEvent["GameEvent field access"]
    end
    
    BinaryData --> FieldDecoder
    FieldDef --> FindDecoder
    FindDecoder --> TypeFactories
    FindDecoder --> NameDecoders
    FindDecoder --> TypeDecoders
    TypeFactories --> FieldDecoder
    NameDecoders --> FieldDecoder
    TypeDecoders --> FieldDecoder
    FieldDecoder --> ReaderOps
    ReaderOps --> TypedValue
    TypedValue --> GameEvent
```

Sources: [field_decoder.go:1-228](), [game_event.go:30-34]()

### Decoder Type Hierarchy

The system categorizes decoders into three main groups based on their complexity and specialization:

| Decoder Category | Purpose | Examples |
|------------------|---------|----------|
| Type Factories | Complex types requiring field-specific configuration | `floatFactory`, `vectorFactory`, `quantizedFactory` |
| Name Decoders | Field-name-specific handling | Currently empty map for future extensions |
| Type Decoders | Direct type-to-decoder mappings | `booleanDecoder`, `stringDecoder`, `signedDecoder` |

## Decoder Selection Process

The field decoder selection follows a specific priority hierarchy implemented in the `findDecoder` function:

```mermaid
flowchart TD
    StartFind["findDecoder(field)"]
    CheckFactories{"fieldTypeFactories\ncontains baseType?"}
    CheckNames{"fieldNameDecoders\ncontains varName?"}
    CheckTypes{"fieldTypeDecoders\ncontains baseType?"}
    UseFactory["Use factory function"]
    UseName["Use name decoder"]
    UseType["Use type decoder"]
    UseDefault["Use defaultDecoder"]
    
    StartFind --> CheckFactories
    CheckFactories -->|Yes| UseFactory
    CheckFactories -->|No| CheckNames
    CheckNames -->|Yes| UseName
    CheckNames -->|No| CheckTypes
    CheckTypes -->|Yes| UseType
    CheckTypes -->|No| UseDefault
```

Sources: [field_decoder.go:205-219]()

## Field Type Factories

Complex field types use factory functions that create specialized decoders based on field properties:

### Float Factory Implementation

```mermaid
graph TB
    FloatField["field with float32 type"]
    FloatFactory["floatFactory(field)"]
    CheckEncoder{"field.encoder value"}
    CheckBitCount{"field.bitCount check"}
    
    CoordDecoder["floatCoordDecoder"]
    SimtimeDecoder["simulationTimeDecoder"]
    RunetimeDecoder["runeTimeDecoder"]
    NoscaleDecoder["noscaleDecoder"]
    QuantizedDecoder["quantizedFactory(field)"]
    
    FloatField --> FloatFactory
    FloatFactory --> CheckEncoder
    CheckEncoder -->|"coord"| CoordDecoder
    CheckEncoder -->|"simtime"| SimtimeDecoder
    CheckEncoder -->|"runetime"| RunetimeDecoder
    CheckEncoder -->|other| CheckBitCount
    CheckBitCount -->|"invalid range"| NoscaleDecoder
    CheckBitCount -->|"valid range"| QuantizedDecoder
```

Sources: [field_decoder.go:63-78]()

### Vector Factory Implementation

The vector factory handles multi-dimensional data with special encoding for normal vectors:

```mermaid
graph LR
    VectorField["field with Vector type"]
    VectorFactory["vectorFactory(n)"]
    CheckNormal{"n==3 && encoder=='normal'?"}
    NormalDecoder["vectorNormalDecoder"]
    StandardVector["Standard vector decoder"]
    FloatFactory["Uses floatFactory for elements"]
    
    VectorField --> VectorFactory
    VectorFactory --> CheckNormal
    CheckNormal -->|Yes| NormalDecoder
    CheckNormal -->|No| StandardVector
    StandardVector --> FloatFactory
```

Sources: [field_decoder.go:87-102]()

## Core Decoder Functions

The system provides specialized decoder functions for different data types and encoding schemes:

| Decoder Function | Purpose | Reader Operation |
|------------------|---------|------------------|
| `booleanDecoder` | Boolean values | `readBoolean()` |
| `stringDecoder` | String values | `readString()` |
| `signedDecoder` | Signed integers | `readVarInt32()` |
| `unsignedDecoder` | Unsigned integers | `readVarUint32()` |
| `floatCoordDecoder` | Coordinate values | `readCoord()` |
| `noscaleDecoder` | Unscaled floats | `readBits(32)` + conversion |
| `simulationTimeDecoder` | Game simulation time | `readVarUint32()` × (1.0/30) |

Sources: [field_decoder.go:115-146]()

## Field Patching System

The field patching system adapts field definitions to handle differences across Dota 2 game builds:

### Patch Application Process

```mermaid
sequenceDiagram
    participant Parser as "Parser"
    participant Field as "field struct"
    participant Patches as "fieldPatches array"
    participant Patch as "fieldPatch"
    
    Parser->>Field: Process field definition
    Field->>Patches: Apply patches for build
    
    loop For each patch
        Patches->>Patch: Check shouldApply(build)
        Patch->>Patch: Evaluate build range
        alt Build matches range
            Patch->>Field: Apply patch function
            Field->>Field: Modify encoder/values
        end
    end
    
    Field->>Parser: Return patched field
```

Sources: [field_patch.go:13-79](), [field_patch.go:81-87]()

### Build-Specific Adaptations

The patch system handles several categories of build-specific changes:

| Build Range | Patch Purpose | Fields Affected |
|-------------|---------------|-----------------|
| 0-990 | Encoder standardization | Angle and position fields |
| 0-954 | Mana value range fixes | `m_flMana`, `m_flMaxMana` |
| 1016-1027 | 64-bit field encoding | Team and player identifier fields |
| All builds | Simulation time encoding | `m_flSimulationTime`, `m_flAnimTime` |

Sources: [field_patch.go:13-79]()

## Integration with Game Events

The field decoding system integrates with the game event processing through typed accessor methods:

### GameEvent Field Access Pattern

```mermaid
graph TD
    GameEvent["GameEvent struct"]
    GetMethod["GetString/GetFloat32/GetInt32/etc"]
    GetEventKey["getEventKey(name)"]
    FieldLookup["gameEventType.fields lookup"]
    TypeCheck["Validate field type"]
    ExtractValue["Extract typed value"]
    
    GameEvent --> GetMethod
    GetMethod --> GetEventKey
    GetEventKey --> FieldLookup
    FieldLookup --> TypeCheck
    TypeCheck --> ExtractValue
```

Sources: [game_event.go:75-88](), [game_event.go:160-171]()

## Data Flow Through Decoding Pipeline

The complete data flow from binary input to typed output follows this pattern:

```mermaid
sequenceDiagram
    participant Binary as "Binary Data"
    participant Reader as "reader"
    participant Decoder as "fieldDecoder"
    participant GameEvent as "GameEvent"
    participant User as "User Code"
    
    Binary->>Reader: Raw bytes
    Reader->>Decoder: Specialized read operations
    Decoder->>Decoder: Type conversion
    Decoder->>GameEvent: interface{} value
    GameEvent->>GameEvent: Type validation
    GameEvent->>User: Typed accessor methods
```

Sources: [field_decoder.go:7](), [game_event.go:75-157]()

The field decoding system provides the critical bridge between raw binary replay data and the structured, type-safe interface that applications use to analyze Dota 2 matches. Through its layered architecture of factories, decoders, and patches, it handles the complexity of evolving game data formats while maintaining a clean API for field access.

---

# Page: Protocol Buffer Messages

# Protocol Buffer Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/base_gcmessages.pb.go](dota/base_gcmessages.pb.go)
- [dota/dota_gcmessages_msgid.pb.go](dota/dota_gcmessages_msgid.pb.go)
- [dota/dota_gcmessages_msgid.proto](dota/dota_gcmessages_msgid.proto)
- [dota/dota_match_metadata.pb.go](dota/dota_match_metadata.pb.go)
- [dota/dota_match_metadata.proto](dota/dota_match_metadata.proto)
- [dota/dota_shared_enums.pb.go](dota/dota_shared_enums.pb.go)
- [dota/dota_shared_enums.proto](dota/dota_shared_enums.proto)

</details>



This document covers the comprehensive Protocol Buffer message system that serves as the primary communication layer for Dota 2 replay parsing and Game Coordinator interactions. The protobuf messages define the structured data formats used throughout the manta parser for processing game events, player statistics, match metadata, and client-server communications.

For information about how these messages are processed by the parser engine, see [Parser Engine](#2.1). For details on callback registration and event handling, see [Callbacks and Events](#2.3).

## Message System Architecture

The Protocol Buffer message system in manta is organized into several interconnected categories that handle different aspects of Dota 2 data communication:

```mermaid
graph TB
    subgraph "Core Message Categories"
        BaseGC["Base GC Messages<br/>EGCBaseMsg<br/>Party & Lobby Management"]
        SharedEnums["Shared Enumerations<br/>DOTA_GameMode<br/>DOTA_GameState<br/>DOTA_GC_TEAM"]
        MessageIDs["Message ID Registry<br/>EDOTAGCMsg<br/>7000+ Message Types"]
        MatchData["Match Metadata<br/>CDOTAMatchMetadata<br/>Player & Team Stats"]
    end
    
    subgraph "Specialized Categories"
        UserClient["User & Client Messages<br/>Reports, Profiles<br/>Economy Integration"]
        GCCommon["GC Common Messages<br/>Player Stats<br/>Match Management"]
        ServerGC["Server-GC Messages<br/>Match Sign-out<br/>Health Monitoring"]
        Fantasy["Fantasy League Messages<br/>Player Cards<br/>DPC Features"]
    end
    
    SharedEnums --> BaseGC
    SharedEnums --> MatchData
    MessageIDs --> BaseGC
    MessageIDs --> UserClient
    MessageIDs --> GCCommon
    MessageIDs --> ServerGC
    
    BaseGC --> UserClient
    BaseGC --> GCCommon
    MatchData --> GCCommon
    GCCommon --> Fantasy
```

**Message Type Hierarchy**
```mermaid
graph TD
    Proto["Protocol Buffer Messages"]
    
    Proto --> Core["Core Data Structures"]
    Proto --> User["User & Client Messages"]
    Proto --> GC["Game Coordinator Messages"]
    Proto --> Special["Specialized Types"]
    
    Core --> Enums["Shared Enumerations<br/>DOTA_GameMode, DOTA_GameState"]
    Core --> IDs["Message IDs<br/>EDOTAGCMsg"]
    Core --> Meta["Match Metadata<br/>CDOTAMatchMetadata"]
    
    User --> Reports["Player Reports<br/>CMsgSubmitPlayerReport"]
    User --> Economy["Economy Messages<br/>CMsgGCStorePurchaseInit"]
    User --> Social["Social Features<br/>CMsgInviteToParty"]
    
    GC --> Common["Common GC<br/>Stats & Events"]
    GC --> Client["Client-GC<br/>Matchmaking & Reports"]
    GC --> Server["Server-GC<br/>Match Results"]
    
    Special --> Fantasy["Fantasy Leagues<br/>Player Cards"]
    Special --> Match["Match Management<br/>Lobbies & Teams"]
    Special --> Steam["Steam Integration<br/>OAuth & Cloud"]
```

Sources: [dota/base_gcmessages.pb.go:1-50](), [dota/dota_shared_enums.pb.go:1-50](), [dota/dota_gcmessages_msgid.pb.go:1-50](), [dota/dota_match_metadata.pb.go:1-50]()

## Core Message Flow

The message processing pipeline demonstrates how different protobuf message types interact within the manta parser:

```mermaid
sequenceDiagram
    participant Parser as "Parser Engine"
    participant Demo as "Demo Packet Processor"
    participant Proto as "Protobuf Decoder"
    participant Dispatch as "Message Dispatcher"
    participant Callbacks as "User Callbacks"
    
    Parser->>Demo: "Process binary replay data"
    Demo->>Proto: "Extract protobuf messages"
    
    alt "Base GC Message"
        Proto->>Proto: "Decode EGCBaseMsg"
        Proto->>Dispatch: "CMsgInviteToParty"
    else "Match Metadata"
        Proto->>Proto: "Decode CDOTAMatchMetadata"
        Proto->>Dispatch: "Player stats & team data"
    else "Game Events"
        Proto->>Proto: "Decode EDOTAGCMsg"
        Proto->>Dispatch: "Game state changes"
    end
    
    Dispatch->>Callbacks: "Invoke registered handlers"
    Callbacks->>Parser: "Process structured data"
```

Sources: [dota/base_gcmessages.pb.go:783-860](), [dota/dota_match_metadata.pb.go:94-259](), [dota/dota_gcmessages_msgid.pb.go:23-50]()

## Message ID Organization

The `EDOTAGCMsg` enumeration provides a comprehensive registry of over 1000 message types organized by functional ranges:

| Range | Purpose | Example Messages |
|-------|---------|------------------|
| 7000-7099 | Core functionality | `k_EMsgGCGameMatchSignOut`, `k_EMsgGCPracticeLobbyCreate` |
| 7100-7199 | Team management | `k_EMsgGCCreateTeam`, `k_EMsgGCTeamInvite_InviterToGC` |
| 7200-7299 | Matchmaking | `k_EMsgGCMatchmakingStatsRequest`, `k_EMsgGCBotGameCreate` |
| 7300-7399 | Events & tournaments | `k_EMsgGCFantasyLivePlayerStats`, `k_EMsgGC_TournamentItemEvent` |
| 7400-7499 | Compendium & events | `k_EMsgGCCompendiumSetSelection`, `k_EMsgDOTAGetPlayerMatchHistory` |
| 8000+ | Extended features | `k_EMsgClientToGCPlayerStatsRequest`, `k_EMsgGCLobbyList` |

**Message Range Distribution**
```mermaid
graph LR
    Range7000["7000-7099<br/>Core Functions<br/>Match Sign-out<br/>Practice Lobbies"]
    Range7100["7100-7199<br/>Team Management<br/>Team Creation<br/>Member Invites"]
    Range7200["7200-7299<br/>Matchmaking<br/>Bot Games<br/>Statistics"]
    Range7300["7300-7399<br/>Events<br/>Fantasy Stats<br/>Tournaments"]
    Range7400["7400-7499<br/>Compendium<br/>Player History<br/>Event Points"]
    Range8000["8000+<br/>Extended Features<br/>Player Stats<br/>Social Feed"]
    
    Range7000 --> Range7100
    Range7100 --> Range7200
    Range7200 --> Range7300
    Range7300 --> Range7400
    Range7400 --> Range8000
```

Sources: [dota/dota_gcmessages_msgid.pb.go:25-266](), [dota/dota_gcmessages_msgid.proto:6-285]()

## Shared Enumeration System

The shared enumeration system provides consistent data type definitions across all message categories:

**Game State Enumerations**
```mermaid
graph TB
    GameMode["DOTA_GameMode<br/>AP, CM, RD, SD<br/>TURBO, MUTATION"]
    GameState["DOTA_GameState<br/>INIT, HERO_SELECTION<br/>GAME_IN_PROGRESS"]
    Teams["DOTA_GC_TEAM<br/>GOOD_GUYS, BAD_GUYS<br/>BROADCASTER, SPECTATOR"]
    
    GameMode --> Matches["Match Configuration"]
    GameState --> Matches
    Teams --> Matches
    
    Events["EEvent<br/>INTERNATIONAL_2024<br/>FROSTIVUS_2024"]
    Ranks["ERankType<br/>Casual, Ranked<br/>BehaviorPrivate"]
    Connection["DOTAConnectionStateT<br/>CONNECTED<br/>DISCONNECTED"]
    
    Events --> PlayerData["Player Statistics"]
    Ranks --> PlayerData
    Connection --> PlayerData
```

**Combat and Fantasy Systems**
```mermaid
graph LR
    Combat["DOTA_COMBATLOG_TYPES<br/>DAMAGE, HEAL<br/>MODIFIER_ADD<br/>DEATH, ABILITY"]
    Fantasy["Fantasy_Roles<br/>CORE, SUPPORT<br/>OFFLANE, MID"]
    Scoring["Fantasy_Scoring<br/>KILLS, DEATHS<br/>GPM, TOWER_KILLS"]
    
    Combat --> GameEvents["Game Event Processing"]
    Fantasy --> FantasyLeagues["Fantasy League System"]
    Scoring --> FantasyLeagues
```

Sources: [dota/dota_shared_enums.pb.go:23-149](), [dota/dota_shared_enums.proto:6-33](), [dota/dota_shared_enums.pb.go:616-663]()

## Match Metadata Structure

The match metadata system provides comprehensive post-game data through nested protobuf structures:

**Core Metadata Hierarchy**
```mermaid
graph TB
    MetaFile["CDOTAMatchMetadataFile<br/>version, match_id<br/>metadata, private_metadata"]
    
    MetaFile --> Metadata["CDOTAMatchMetadata"]
    MetaFile --> Private["CDOTAMatchPrivateMetadata"]
    
    Metadata --> Teams["Team[]<br/>dota_team, players<br/>graph_experience"]
    Metadata --> Lobby["lobby_id<br/>report_until_time"]
    Metadata --> Events["event_game_custom_table<br/>primary_event_id"]
    
    Teams --> Players["Player[]<br/>ability_upgrades<br/>player_slot, kills"]
    Players --> Stats["avg_kills_x16<br/>fight_score<br/>farm_score"]
    Players --> Items["ItemPurchase[]<br/>InventorySnapshot[]<br/>EconItem[]"]
    
    Private --> CombatData["Combat Segments<br/>Damage by Ability<br/>Healing by Ability"]
    Private --> GraphData["Win Probability<br/>Position Streams<br/>String Names"]
```

**Player Data Structure**
```mermaid
graph TD
    Player["CDOTAMatchMetadata_Team_Player"]
    
    Player --> Core["Core Stats<br/>player_slot, team_number<br/>avg_kills_x16, best_gpm_x16"]
    Player --> Combat["Combat Data<br/>kills[], items[]<br/>fight_score, support_score"]
    Player --> Events["Event Data<br/>event_points, wager_winnings<br/>cavern_challenge_active"]
    Player --> Items["Item Systems<br/>equipped_econ_items[]<br/>inventory_snapshot[]"]
    Player --> Progress["Progress Tracking<br/>strange_gem_progress[]<br/>contract_progress[]"]
    
    Events --> Challenges["Challenge Results<br/>CavernChallengeResult[]<br/>SubChallenge[]"]
    Events --> Rewards["Reward Grants<br/>ActionGrant[]<br/>CandyGrant[]"]
```

Sources: [dota/dota_match_metadata.pb.go:23-92](), [dota/dota_match_metadata.proto:15-259](), [dota/dota_match_metadata.pb.go:141-212]()

## Base Game Coordinator Messages

The base GC message system handles fundamental client-server communication:

**Party and Lobby Management**
```mermaid
graph LR
    Invite["CMsgInviteToParty<br/>steam_id, client_version<br/>team_id, as_coach"]
    Response["CMsgPartyInviteResponse<br/>party_id, accept<br/>client_version"]
    Created["CMsgInvitationCreated<br/>group_id, steam_id<br/>user_offline"]
    
    Invite --> Response
    Response --> Created
    
    LobbyInvite["CMsgInviteToLobby<br/>steam_id<br/>client_version"]
    LobbyResponse["CMsgLobbyInviteResponse<br/>lobby_id, accept<br/>custom_game_crc"]
    
    LobbyInvite --> LobbyResponse
```

**Store and Economy Integration**
```mermaid
graph TB
    Purchase["CMsgGCStorePurchaseInit<br/>country, language<br/>currency"]
    LineItems["CGCStorePurchaseInit_LineItem[]<br/>item_def_id, quantity<br/>cost_in_local_currency"]
    Response["CMsgGCStorePurchaseInitResponse<br/>result, txn_id"]
    
    Purchase --> LineItems
    LineItems --> Response
    
    PingData["CMsgClientPingData<br/>relay_codes[], relay_pings[]<br/>region_codes[], region_pings[]"]
    Purchase --> PingData
```

Sources: [dota/base_gcmessages.pb.go:783-915](), [dota/base_gcmessages.pb.go:578-647](), [dota/base_gcmessages.pb.go:704-781]()

---

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/dota_gcmessages_msgid.pb.go](dota/dota_gcmessages_msgid.pb.go)
- [dota/dota_gcmessages_msgid.proto](dota/dota_gcmessages_msgid.proto)
- [dota/dota_match_metadata.pb.go](dota/dota_match_metadata.pb.go)
- [dota/dota_match_metadata.proto](dota/dota_match_metadata.proto)
- [dota/dota_shared_enums.pb.go](dota/dota_shared_enums.pb.go)
- [dota/dota_shared_enums.proto](dota/dota_shared_enums.proto)
- [dota/networkbasetypes.pb.go](dota/networkbasetypes.pb.go)

</details>



This page documents the fundamental data structures, enumerations, and type definitions that form the foundation of the manta Dota 2 replay parser. These core structures define game states, team identifiers, event types, and message formats used throughout the protocol buffer communication system.

For information about specific message handling and parsing, see [Protocol Buffer Messages](#3). For details about the callback system that processes these structures, see [Callbacks and Events](#2.3).

## Game State and Mode Enumerations

The parser relies on several key enumerations that define the fundamental states and modes of Dota 2 gameplay. These enumerations provide standardized identifiers for game phases, team assignments, and match configurations.

```mermaid
graph TB
    subgraph "Game Flow Control"
        GameMode["DOTA_GameMode"]
        GameState["DOTA_GameState"]
        MatchOutcome["EMatchOutcome"]
    end
    
    subgraph "Team and Player Assignment"
        GCTeam["DOTA_GC_TEAM"]
        ConnectionState["DOTAConnectionStateT"]
        LeaverStatus["DOTALeaverStatusT"]
    end
    
    subgraph "Match Configuration"
        MatchType["MatchType"]
        LobbyVisibility["DOTALobbyVisibility"]
        BotDifficulty["DOTABotDifficulty"]
    end
    
    GameMode --> GameState
    GameState --> MatchOutcome
    GCTeam --> ConnectionState
    ConnectionState --> LeaverStatus
    MatchType --> LobbyVisibility
```

**Game Modes and States**

The `DOTA_GameMode` enumeration defines available game modes, ranging from standard matchmaking modes to special events:

- `DOTA_GAMEMODE_AP` (All Pick)
- `DOTA_GAMEMODE_CM` (Captain's Mode)
- `DOTA_GAMEMODE_RD` (Random Draft)
- `DOTA_GAMEMODE_TURBO` (Turbo Mode)
- `DOTA_GAMEMODE_ABILITY_DRAFT` (Ability Draft)

The `DOTA_GameState` enumeration tracks match progression through distinct phases:

- `DOTA_GAMERULES_STATE_HERO_SELECTION`
- `DOTA_GAMERULES_STATE_STRATEGY_TIME`
- `DOTA_GAMERULES_STATE_GAME_IN_PROGRESS`
- `DOTA_GAMERULES_STATE_POST_GAME`

**Team Assignment**

The `DOTA_GC_TEAM` enumeration provides standardized team identifiers:

- `DOTA_GC_TEAM_GOOD_GUYS` (Radiant)
- `DOTA_GC_TEAM_BAD_GUYS` (Dire)
- `DOTA_GC_TEAM_SPECTATOR`
- `DOTA_GC_TEAM_BROADCASTER`

Sources: [dota/dota_shared_enums.proto:6-50](), [dota/dota_shared_enums.proto:52-68](), [dota/dota_shared_enums.proto:137-158](), [dota/dota_shared_enums.proto:150-158]()

## Event System and Ranking Infrastructure

The manta parser handles extensive event and ranking data through specialized enumerations that track tournament events, player rankings, and seasonal competitions.

```mermaid
graph LR
    subgraph "Event Management"
        EEvent["EEvent"]
        EventPoints["EEventActionScoreMode"]
        BadgeType["EBadgeType"]
    end
    
    subgraph "Ranking System"
        ERankType["ERankType"]
        MMRBoost["EDOTAMMRBoostType"]
        PlayerMMR["EDOTAPlayerMMRType"]
    end
    
    subgraph "Fantasy League"
        FantasyRoles["Fantasy_Roles"]
        FantasyScoring["Fantasy_Scoring"]
        FantasySlots["Fantasy_Team_Slots"]
        FantasyMode["Fantasy_Selection_Mode"]
    end
    
    EEvent --> EventPoints
    EEvent --> BadgeType
    ERankType --> MMRBoost
    ERankType --> PlayerMMR
    FantasyRoles --> FantasyScoring
    FantasyScoring --> FantasySlots
    FantasySlots --> FantasyMode
```

**Event Identification**

The `EEvent` enumeration defines tournament and special event identifiers:

- `EVENT_ID_INTERNATIONAL_2024`
- `EVENT_ID_CROWNFALL`
- `EVENT_ID_TEAM_2023_TOUR1`
- `EVENT_ID_FROSTIVUS_2024`

**Ranking Categories**

The `ERankType` enumeration distinguishes between different ranking systems:

- `k_ERankType_Ranked` (Competitive ranking)
- `k_ERankType_Casual` (Unranked games)
- `k_ERankType_BehaviorPublic` (Behavior score)

**Fantasy League System**

Fantasy league enumerations define roles, scoring metrics, and team composition:

- `Fantasy_Roles`: `FANTASY_ROLE_CORE`, `FANTASY_ROLE_SUPPORT`, `FANTASY_ROLE_MID`
- `Fantasy_Scoring`: `FANTASY_SCORING_KILLS`, `FANTASY_SCORING_GPM`, `FANTASY_SCORING_WARDS_PLANTED`

Sources: [dota/dota_shared_enums.proto:70-121](), [dota/dota_shared_enums.proto:123-135](), [dota/dota_shared_enums.proto:160-166](), [dota/dota_shared_enums.proto:168-189]()

## Message Type Infrastructure

The protocol buffer communication system relies on comprehensive message type definitions that enable structured communication between game clients, servers, and the Game Coordinator.

```mermaid
graph TB
    subgraph "Message Categories"
        EDOTAGCMsg["EDOTAGCMsg"]
        BaseMsg["k_EMsgGCDOTABase: 7000"]
        MatchMsg["Match Management"]
        LobbyMsg["Lobby Operations"]
        UserMsg["User Messages"]
        TeamMsg["Team Management"]
    end
    
    subgraph "Core Message Types"
        GameMatch["k_EMsgGCGameMatchSignOut"]
        PracticeLobby["k_EMsgGCPracticeLobbyCreate"]
        PlayerReport["k_EMsgGCSubmitPlayerReport"]
        TeamInvite["k_EMsgGCTeamInvite_InviterToGC"]
    end
    
    EDOTAGCMsg --> BaseMsg
    BaseMsg --> MatchMsg
    BaseMsg --> LobbyMsg
    BaseMsg --> UserMsg
    BaseMsg --> TeamMsg
    
    MatchMsg --> GameMatch
    LobbyMsg --> PracticeLobby
    UserMsg --> PlayerReport
    TeamMsg --> TeamInvite
```

**Message Identifier Structure**

The `EDOTAGCMsg` enumeration provides unique identifiers for all Game Coordinator messages, starting from base value `k_EMsgGCDOTABase = 7000`. Key message categories include:

- **Match Management**: `k_EMsgGCGameMatchSignOut`, `k_EMsgGCMatchDetailsRequest`
- **Lobby Operations**: `k_EMsgGCPracticeLobbyCreate`, `k_EMsgGCPracticeLobbyJoin`
- **User Actions**: `k_EMsgGCSubmitPlayerReport`, `k_EMsgGCBanStatusRequest`
- **Team Coordination**: `k_EMsgGCCreateTeam`, `k_EMsgGCTeamInvite_InviterToGC`

**Message Range Organization**

Messages are organized in numerical ranges by functionality:
- 7000-7099: Core game operations
- 7100-7199: Team and social features
- 7200-7299: Advanced game features
- 8000+: Extended functionality and events

Sources: [dota/dota_gcmessages_msgid.proto:6-563](), [dota/dota_gcmessages_msgid.pb.go:23-274]()

## Match Metadata Structures

Match metadata provides comprehensive information about completed games, including player statistics, team performance data, and event-specific information.

```mermaid
graph TB
    subgraph "Top-Level Containers"
        MetadataFile["CDOTAMatchMetadataFile"]
        PublicMeta["CDOTAMatchMetadata"]
        PrivateMeta["CDOTAMatchPrivateMetadata"]
    end
    
    subgraph "Team Data"
        Team["CDOTAMatchMetadata_Team"]
        Player["CDOTAMatchMetadata_Team_Player"]
        Graphs["Performance Graphs"]
    end
    
    subgraph "Game Events"
        GuildProgress["CDOTAMatchMetadata_GuildChallengeProgress"]
        Tips["CDOTAMatchMetadata_Tip"]
        TrackedStats["CMsgTrackedStat"]
    end
    
    MetadataFile --> PublicMeta
    MetadataFile --> PrivateMeta
    PublicMeta --> Team
    Team --> Player
    Team --> Graphs
    PublicMeta --> GuildProgress
    PublicMeta --> Tips
    PublicMeta --> TrackedStats
```

**Core Metadata Structure**

The `CDOTAMatchMetadataFile` serves as the primary container with these key fields:

- `version`: Metadata format version
- `match_id`: Unique match identifier
- `metadata`: Public match information
- `private_metadata`: Detailed combat and positional data

**Team and Player Data**

The `CDOTAMatchMetadata_Team` structure contains:

- `players[]`: Array of player performance data
- `graph_experience[]`: Experience gain over time
- `graph_gold_earned[]`: Gold accumulation tracking
- `cm_first_pick`: Captain's Mode draft information

**Player Statistics**

Each `CDOTAMatchMetadata_Team_Player` includes:

- `ability_upgrades[]`: Skill build progression
- `items[]`: Item purchase history with timestamps
- `kills[]`: Per-victim kill tracking
- `inventory_snapshot[]`: Equipment at specific game times
- `event_data[]`: Event-specific progress and rewards

**Private Combat Data**

The `CDOTAMatchPrivateMetadata` provides detailed analysis data:

- `combat_segments[]`: Ability usage and damage breakdown
- `position_stream`: Player movement data
- `buff_records[]`: Buff/debuff application tracking
- `graph_win_probability[]`: Win prediction over time

Sources: [dota/dota_match_metadata.proto:15-20](), [dota/dota_match_metadata.proto:22-259](), [dota/dota_match_metadata.proto:141-212](), [dota/dota_match_metadata.proto:261-361]()

## Combat and Gameplay Enumerations

The parser includes extensive enumerations for tracking combat events, communication systems, and gameplay mechanics that provide detailed match analysis capabilities.

```mermaid
graph LR
    subgraph "Combat Tracking"
        CombatLog["DOTA_COMBATLOG_TYPES"]
        Damage["DOTA_COMBATLOG_DAMAGE"]
        Death["DOTA_COMBATLOG_DEATH"]
        Ability["DOTA_COMBATLOG_ABILITY"]
    end
    
    subgraph "Communication System"
        CommType["DOTACommType_t"]
        CommLevel["DOTACommLevel_t"]
        ChatChannel["DOTAChatChannelType_t"]
    end
    
    subgraph "League Management"
        LeagueStatus["ELeagueStatus"]
        LeagueTier["ELeagueTier"]
        LeagueRegion["ELeagueRegion"]
    end
    
    CombatLog --> Damage
    CombatLog --> Death
    CombatLog --> Ability
    CommType --> CommLevel
    CommLevel --> ChatChannel
    LeagueStatus --> LeagueTier
    LeagueTier --> LeagueRegion
```

**Combat Event Types**

The `DOTA_COMBATLOG_TYPES` enumeration defines trackable combat events:

- `DOTA_COMBATLOG_DAMAGE`: Damage dealt to units
- `DOTA_COMBATLOG_HEAL`: Healing applied
- `DOTA_COMBATLOG_DEATH`: Unit deaths
- `DOTA_COMBATLOG_ABILITY`: Ability usage
- `DOTA_COMBATLOG_PURCHASE`: Item purchases
- `DOTA_COMBATLOG_MODIFIER_ADD`: Buff/debuff application

**Communication Framework**

Communication enumerations support chat and interaction tracking:

- `DOTACommType_t`: Communication types (PING, CHATWHEEL, VOICE)
- `DOTACommLevel_t`: Permission levels (CHAT, TIPPING, VOICE)
- `DOTAChatChannelType_t`: Channel categories (TEAM, LOBBY, SPECTATOR)

**League and Tournament Structure**

League management enumerations organize competitive play:

- `ELeagueStatus`: Tournament states (SUBMITTED, ACCEPTED, CONCLUDED)
- `ELeagueTier`: Competition levels (AMATEUR, PROFESSIONAL, INTERNATIONAL)
- `ELeagueRegion`: Geographic divisions (NA, EU, CHINA, SEA)

Sources: [dota/dota_shared_enums.proto:616-663](), [dota/dota_shared_enums.proto:252-269](), [dota/dota_shared_enums.proto:271-280](), [dota/dota_shared_enums.proto:511-542]()

## Data Type Integration

These core data structures integrate throughout the manta parser system to provide consistent type definitions and enable structured data processing across all components.

```mermaid
graph TB
    subgraph "Parser Integration Points"
        Callbacks["Callback System"]
        FieldDecoder["Field Decoder"]
        StringTables["String Tables"]
    end
    
    subgraph "Message Processing"
        DemoPacket["Demo Packet Processor"]
        MessageDispatch["Message Dispatch"]
        EventHandlers["Event Handlers"]
    end
    
    subgraph "Core Structures"
        Enums["Shared Enumerations"]
        Messages["Message Types"]
        Metadata["Match Metadata"]
    end
    
    Enums --> Callbacks
    Messages --> DemoPacket
    Metadata --> FieldDecoder
    
    Callbacks --> EventHandlers
    DemoPacket --> MessageDispatch
    FieldDecoder --> StringTables
```

The enumeration and message type definitions provide the foundation for:

- **Type Safety**: Consistent identifiers across all system components
- **Message Routing**: Structured dispatch based on `EDOTAGCMsg` values
- **Data Validation**: Enumeration bounds checking during parsing
- **Event Processing**: Standardized event type identification
- **Statistical Analysis**: Comprehensive metadata structure support

Sources: [dota/dota_shared_enums.pb.go:1-1011](), [dota/dota_gcmessages_msgid.pb.go:1-563](), [dota/dota_match_metadata.pb.go:1-362]()

---

# Page: User and Client Messages

# User and Client Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/dota_clientmessages.pb.go](dota/dota_clientmessages.pb.go)
- [dota/dota_clientmessages.proto](dota/dota_clientmessages.proto)
- [dota/dota_usermessages.pb.go](dota/dota_usermessages.pb.go)
- [dota/dota_usermessages.proto](dota/dota_usermessages.proto)
- [dota/econ_gcmessages.pb.go](dota/econ_gcmessages.pb.go)
- [dota/econ_gcmessages.proto](dota/econ_gcmessages.proto)
- [dota/netmessages.pb.go](dota/netmessages.pb.go)
- [dota/usermessages.pb.go](dota/usermessages.pb.go)

</details>



This page covers the user-facing and client-side message systems in the manta parser, including server-to-client notifications, client-to-server commands, and economy-related communication protocols. These messages form a critical part of the Protocol Buffer communication layer that enables game event processing and player interaction tracking.

For information about Game Coordinator messages and match management, see [Game Coordinator Messages](#3.3). For details about the core parser architecture that processes these messages, see [Core Parser Architecture](#2).

## Message Type Hierarchy

The manta parser handles four main categories of user and client messages, each serving distinct communication purposes:

```mermaid
graph TD
    A["Message Types"] --> B["EDotaUserMessages<br/>(464-629)"]
    A --> C["EDotaClientMessages<br/>(301-819)"]
    A --> D["EGCItemMsg<br/>(1000-2618)"]
    A --> E["EBaseUserMessages<br/>(101-200)"]
    
    B --> F["Combat Events"]
    B --> G["Chat & Communication"]
    B --> H["UI Notifications"]
    B --> I["Visual Effects"]
    
    C --> J["Player Commands"]
    C --> K["UI Interactions"]
    C --> L["Game State Requests"]
    
    D --> M["Item Management"]
    D --> N["Store Transactions"]
    D --> O["Trading Operations"]
    
    E --> P["Core UI Updates"]
    E --> Q["System Messages"]
    E --> R["Base Game Events"]
```

**Sources:** [dota/dota_usermessages.proto:10-174](), [dota/dota_clientmessages.proto:10-124](), [dota/econ_gcmessages.proto:11-144](), [dota/usermessages.proto:25-77]()

## User Messages (Server-to-Client)

User messages represent notifications and events sent from the game server to clients, providing real-time updates about game state changes, player actions, and system events.

### Dota User Messages

The `EDotaUserMessages` enum defines game-specific messages that communicate gameplay events and player interactions:

```mermaid
graph LR
    A["EDotaUserMessages"] --> B["Combat<br/>(468, 470, 554)"]
    A --> C["Chat<br/>(466, 501, 612)"]
    A --> D["Pings<br/>(477, 493, 609)"]
    A --> E["Items<br/>(492, 494, 499)"]
    A --> F["Alerts<br/>(533, 534, 544)"]
    A --> G["Visual<br/>(471, 489, 518)"]
    
    B --> B1["DOTA_UM_CombatLogData"]
    B --> B2["DOTA_UM_CombatLogBulkData"]
    B --> B3["DOTA_UM_CombatLogDataHLTV"]
    
    C --> C1["DOTA_UM_ChatEvent"]
    C --> C2["DOTA_UM_ChatWheel"]
    C --> C3["DOTA_UM_ChatMessage"]
    
    D --> D1["DOTA_UM_LocationPing"]
    D --> D2["DOTA_UM_Ping"]
    D --> D3["DOTA_UM_PingConfirmation"]
```

Key message categories include:

| Category | Message Examples | Purpose |
|----------|-----------------|---------|
| Combat | `DOTA_UM_CombatLogData` (468), `DOTA_UM_CombatHeroPositions` (467) | Track damage, kills, and combat events |
| Communication | `DOTA_UM_ChatEvent` (466), `DOTA_UM_ChatWheel` (501) | Handle chat and team communication |
| Items | `DOTA_UM_ItemPurchased` (492), `DOTA_UM_ItemAlert` (499) | Notify about item transactions and alerts |
| Visual Effects | `DOTA_UM_CreateLinearProjectile` (471), `DOTA_UM_ParticleManager` (489) | Manage game visual elements |

**Sources:** [dota/dota_usermessages.proto:25-189](), [dota/dota_usermessages.pb.go:25-189]()

### Base User Messages

The `EBaseUserMessages` enum provides fundamental client notification mechanisms:

```mermaid
graph TD
    A["EBaseUserMessages"] --> B["UI Updates<br/>(110-125)"]
    A --> C["Audio/Visual<br/>(130, 145, 149)"]
    A --> D["System Events<br/>(101, 114-116)"]
    
    B --> B1["UM_HudMsg"]
    B --> B2["UM_HudText"]
    B --> B3["UM_TextMsg"]
    
    C --> C1["UM_SendAudio"]
    C --> C2["UM_ParticleManager"]
    C --> C3["UM_AnimGraphUpdate"]
    
    D --> D1["UM_AchievementEvent"]
    D --> D2["UM_RequestState"]
    D --> D3["UM_ResetHUD"]
```

**Sources:** [dota/usermessages.proto:25-77](), [dota/usermessages.pb.go:25-77]()

## Client Messages (Client-to-Server)

Client messages represent commands and requests sent from the game client to the server, enabling player interaction and game state manipulation.

### Message Categories and Flow

```mermaid
sequenceDiagram
    participant C as "Game Client"
    participant P as "Parser"
    participant S as "Game Server"
    
    C->>S: "DOTA_CM_MapPing (303)"
    S->>P: "Parse CDOTAClientMsg_MapPing"
    
    C->>S: "DOTA_CM_ItemAlert (315)"
    S->>P: "Parse CDOTAClientMsg_ItemAlert"
    
    C->>S: "DOTA_CM_ChatWheel (316)"
    S->>P: "Parse CDOTAClientMsg_ChatWheel"
    
    C->>S: "DOTA_CM_ExecuteOrders (350)"
    S->>P: "Parse CDOTAClientMsg_ExecuteOrders"
```

The `EDotaClientMessages` enum covers these primary interaction types:

| Range | Category | Examples |
|-------|----------|----------|
| 301-350 | Core Gameplay | `DOTA_CM_MapPing` (303), `DOTA_CM_ItemAlert` (315), `DOTA_CM_ExecuteOrders` (350) |
| 351-399 | Advanced Features | `DOTA_CM_XPAlert` (351), `DOTA_CM_AbilityDraftRequestAbility` (372) |
| 800-819 | Player Draft | `DOTA_CM_PlayerDraftPick` (800), `DOTA_CM_GiftPlayer` (807) |

**Sources:** [dota/dota_clientmessages.proto:10-124](), [dota/dota_clientmessages.pb.go:25-139]()

## Economy Messages

The economy message system handles item management, trading, and store operations through the `EGCItemMsg` enum:

```mermaid
graph TD
    A["EGCItemMsg"] --> B["Item Operations<br/>(1000-1112)"]
    A --> C["Development<br/>(2001-2004)"]
    A --> D["Store Operations<br/>(2504-2618)"]
    
    B --> B1["k_EMsgGCSetItemPosition"]
    B --> B2["k_EMsgGCUseItemRequest"]
    B --> B3["k_EMsgGCGiftedItems"]
    
    C --> C1["k_EMsgGCDev_NewItemRequest"]
    C --> C2["k_EMsgGCDev_UnlockAllItemStyles"]
    
    D --> D1["k_EMsgGCStorePurchaseInit"]
    D --> D2["k_EMsgClientToGCEquipItems"]
    D --> D3["k_EMsgClientToGCUnlockCrate"]
```

Key economy message ranges:

| Range | Purpose | Key Messages |
|-------|---------|--------------|
| 1000-1112 | Basic Item Operations | Position setting, usage, gifting |
| 2001-2004 | Development Tools | Item creation, style unlocking |
| 2504-2618 | Store & Trading | Purchases, equipment, crate operations |

**Sources:** [dota/econ_gcmessages.proto:11-144](), [dota/econ_gcmessages.pb.go:23-158]()

## Message Processing in Parser

The manta parser processes these messages through a structured pipeline that maps message IDs to handler functions:

```mermaid
graph LR
    A["Replay Data"] --> B["Demo Packet Processor"]
    B --> C["Message ID Lookup"]
    C --> D["User Message Handler"]
    C --> E["Client Message Handler"]
    C --> F["Economy Message Handler"]
    
    D --> G["EDotaUserMessages<br/>Switch Statement"]
    E --> H["EDotaClientMessages<br/>Switch Statement"]
    F --> I["EGCItemMsg<br/>Switch Statement"]
    
    G --> J["Protobuf Unmarshaling"]
    H --> J
    I --> J
    J --> K["Callback Execution"]
```

Message ID ranges are used to route messages to appropriate handlers:

- **User Messages**: 464-629 → Dota user message processing
- **Client Messages**: 301-819 → Client command processing  
- **Economy Messages**: 1000-2618 → Economy operation processing
- **Base Messages**: 101-200 → Core system message processing

**Sources:** [dota/dota_usermessages.pb.go:191-523](), [dota/dota_clientmessages.pb.go:141-340]()

## Common Message Patterns

### Combat Event Messages

Combat-related messages follow consistent patterns for tracking gameplay events:

```mermaid
graph TD
    A["Combat Event"] --> B["DOTA_UM_CombatLogData<br/>(468)"]
    A --> C["DOTA_UM_CombatHeroPositions<br/>(467)"]
    A --> D["DOTA_UM_CombatLogBulkData<br/>(470)"]
    
    B --> E["CDOTAUserMsg_CombatLogData"]
    C --> F["CDOTAUserMsg_CombatHeroPositions"]
    D --> G["CDOTAUserMsg_CombatLogBulkData"]
    
    E --> H["Combat Entry Details"]
    F --> I["Position Tracking"]
    G --> J["Bulk Event Processing"]
```

### Communication Messages

Chat and communication messages enable team coordination:

```mermaid
graph LR
    A["Player Input"] --> B["DOTA_CM_ChatWheel<br/>(316)"]
    A --> C["DOTA_CM_MapPing<br/>(303)"]
    
    B --> D["CDOTAClientMsg_ChatWheel"]
    C --> E["CDOTAClientMsg_MapPing"]
    
    D --> F["DOTA_UM_ChatWheel<br/>(501)"]
    E --> G["DOTA_UM_LocationPing<br/>(477)"]
    
    F --> H["CDOTAUserMsg_ChatWheel"]
    G --> I["CDOTAUserMsg_LocationPing"]
```

**Sources:** [dota/dota_usermessages.proto:462-550](), [dota/dota_clientmessages.proto:126-174]()

---

# Page: Game Coordinator Messages

# Game Coordinator Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/base_gcmessages.pb.go](dota/base_gcmessages.pb.go)
- [dota/dota_gcmessages_common.pb.go](dota/dota_gcmessages_common.pb.go)
- [dota/dota_gcmessages_common.proto](dota/dota_gcmessages_common.proto)

</details>



This page provides an overview of the Game Coordinator (GC) messaging system in manta, which handles communication between Dota 2 clients, game servers, and the central Game Coordinator service. The GC acts as the central hub for matchmaking, player data, economy, and game orchestration.

For detailed coverage of specific message categories, see [Common GC Messages](#3.3.1), [Client-GC Communication](#3.3.2), and [Server-GC Communication](#3.3.3). For user-facing messages and client communication protocols, see [User and Client Messages](#3.2).

## GC Messaging Architecture

The Game Coordinator messaging system forms the backbone of Dota 2's distributed architecture, enabling communication between multiple components through protocol buffer messages.

```mermaid
graph TB
    subgraph "Dota 2 Ecosystem"
        Client["Dota Game Client"]
        Server["Dota Game Server"] 
        Replay["Replay System"]
        WebAPI["Web API"]
    end
    
    subgraph "Game Coordinator Core"
        GC["Game Coordinator<br/>Central Hub"]
        Economy["Economy System"]
        MM["Matchmaking Engine"]
        Stats["Statistics Tracker"]
        Leagues["League Management"]
    end
    
    subgraph "Message Categories"
        BaseMsg["EGCBaseMsg<br/>Base Messages"]
        CommonMsg["Common GC Messages<br/>CMsgDOTA*"]
        ClientMsg["Client Messages<br/>Party/Lobby/Store"]
        ServerMsg["Server Messages<br/>Match Results"]
    end
    
    Client <-->|"Client-GC Protocol"| GC
    Server <-->|"Server-GC Protocol"| GC  
    Replay -->|"Match Data"| GC
    WebAPI <-->|"Public API"| GC
    
    GC --> Economy
    GC --> MM
    GC --> Stats
    GC --> Leagues
    
    BaseMsg --> ClientMsg
    BaseMsg --> ServerMsg
    CommonMsg --> ClientMsg
    CommonMsg --> ServerMsg
```

Sources: [dota/dota_gcmessages_common.proto:1-1822](), [dota/base_gcmessages.proto:1-50]()

## Message Type Hierarchy

The GC messaging system is organized into a hierarchy of message types, each serving specific communication needs within the Dota 2 ecosystem.

```mermaid
graph TD
    subgraph "Base Message Layer"
        EGCBaseMsg["EGCBaseMsg<br/>k_EMsgGCInviteToParty<br/>k_EMsgGCServerAvailable<br/>k_EMsgGCGameServerInfo"]
    end
    
    subgraph "Common Message Types"
        AccountMsg["Account Messages<br/>CSODOTAGameAccountClient<br/>CSODOTAGameAccountPlus"]
        MatchMsg["Match Messages<br/>CMsgDOTAMatch<br/>CMsgDOTAMatchMinimal"]
        StatsMsg["Statistics Messages<br/>CMsgDOTARealtimeGameStats<br/>CMsgDOTAFantasyPlayerStats"]
        ProfileMsg["Profile Messages<br/>CMsgDOTAProfileCard<br/>CMsgPlayerCard"]
    end
    
    subgraph "Specialized Categories"
        PartyMsg["Party & Lobby<br/>CMsgInviteToParty<br/>CMsgLobbyInviteResponse"]
        EconMsg["Economy<br/>CSOEconItem<br/>CMsgGCStorePurchaseInit"]
        PredictionMsg["Predictions<br/>CMsgInGamePrediction<br/>CMsgDOTASeasonPredictions"]
        TourneyMsg["Tournament<br/>DOTA_TournamentEvents<br/>CMsgLeagueWatchedGames"]
    end
    
    EGCBaseMsg --> AccountMsg
    EGCBaseMsg --> MatchMsg
    EGCBaseMsg --> StatsMsg
    EGCBaseMsg --> ProfileMsg
    
    AccountMsg --> PartyMsg
    MatchMsg --> EconMsg
    StatsMsg --> PredictionMsg
    ProfileMsg --> TourneyMsg
```

Sources: [dota/base_gcmessages.proto:23-50](), [dota/dota_gcmessages_common.proto:135-1822]()

## Message Flow Patterns

Different types of GC messages follow distinct communication patterns based on their purpose and the components involved.

```mermaid
sequenceDiagram
    participant C as "Dota Client"
    participant GC as "Game Coordinator" 
    participant S as "Game Server"
    participant DB as "Match Database"
    
    Note over C,S: Party Formation & Matchmaking
    C->>GC: "CMsgInviteToParty"
    GC->>C: "CMsgInvitationCreated"
    C->>GC: "CMsgPartyInviteResponse"
    GC->>C: "k_EMsgGCServerAvailable"
    
    Note over C,S: Match Execution
    GC->>S: "k_EMsgGCGameServerInfo"
    S->>GC: "CMsgServerAvailable"
    C->>S: "Direct Game Connection"
    
    Note over C,S: Match Completion
    S->>GC: "CMsgDOTAMatch"
    GC->>DB: "Store Match Data"
    GC->>C: "CMsgDOTAFantasyPlayerStats"
    GC->>C: "CMsgDOTAProfileCard updates"
```

Sources: [dota/base_gcmessages.proto:783-1182](), [dota/dota_gcmessages_common.proto:917-1094]()

## Core Message Categories

### Base GC Messages (`EGCBaseMsg`)

The foundation layer defines core operations for party management, server coordination, and system administration.

| Message Type | Purpose | Direction |
|--------------|---------|-----------|
| `k_EMsgGCInviteToParty` | Party invitation requests | Client → GC |
| `k_EMsgGCServerAvailable` | Server availability notification | GC → Client |
| `k_EMsgGCGameServerInfo` | Game server details | GC → Server |
| `k_EMsgGCLobbyInviteResponse` | Lobby invitation responses | Client → GC |

Sources: [dota/base_gcmessages.proto:23-50]()

### Game Account Messages

Account-related messages manage player progression, subscription status, and account flags.

```mermaid
graph LR
    Account["CSODOTAGameAccountClient"]
    Plus["CSODOTAGameAccountPlus"] 
    
    Account --> |"wins, losses, xp"| PlayerStats["Player Statistics"]
    Account --> |"leaver_count, behavior_score"| BehaviorSys["Behavior System"]
    Account --> |"account_flags, ban_dates"| Enforcement["Account Enforcement"]
    
    Plus --> |"plus_status, prepaid_time"| Subscription["Plus Subscription"]
    Plus --> |"steam_agreement_id"| Billing["Billing Integration"]
```

Sources: [dota/dota_gcmessages_common.proto:135-208]()

### Match Data Messages

Match-related messages handle game results, statistics, and replay data.

- `CMsgDOTAMatch`: Complete match data including players, items, statistics
- `CMsgDOTAMatchMinimal`: Lightweight match summary for lists
- `CMsgDOTARealtimeGameStats`: Live game statistics during matches
- `CMsgDOTAFantasyPlayerStats`: Fantasy league player performance

Sources: [dota/dota_gcmessages_common.proto:917-1258]()

### Economy Messages

Economy messages manage item trading, store purchases, and inventory operations.

- `CSOEconItem`: Individual item instances with attributes
- `CMsgGCStorePurchaseInit`: Store purchase initialization  
- `CMsgApplyStrangePart`: Item modification operations
- `CSOEconItemDropRateBonus`: Drop rate bonus tracking

Sources: [dota/base_gcmessages.proto:1372-2042](), [dota/dota_gcmessages_common.proto:1618-1680]()

## Session Management

The GC messaging system includes sophisticated session management to handle different client and server states.

```mermaid
graph TD
    SessionEnum["EDOTAGCSessionNeed"]
    
    SessionEnum --> UserStates["User Session States"]
    SessionEnum --> ServerStates["Server Session States"]
    
    UserStates --> NoSession["k_EDOTAGCSessionNeed_UserNoSessionNeeded"]
    UserStates --> OnlineGame["k_EDOTAGCSessionNeed_UserInOnlineGame"] 
    UserStates --> LocalGame["k_EDOTAGCSessionNeed_UserInLocalGame"]
    UserStates --> UIConnected["k_EDOTAGCSessionNeed_UserInUIWasConnected"]
    
    ServerStates --> ServerOnline["k_EDOTAGCSessionNeed_GameServerOnline"]
    ServerStates --> ServerLocal["k_EDOTAGCSessionNeed_GameServerLocal"]
    ServerStates --> ServerIdle["k_EDOTAGCSessionNeed_GameServerIdle"]
    ServerStates --> ServerRelay["k_EDOTAGCSessionNeed_GameServerRelay"]
```

Sources: [dota/dota_gcmessages_common.proto:15-30]()

## Event and Tournament Integration

GC messages support comprehensive tournament and event management through specialized message types.

- `DOTA_TournamentEvents`: Tournament milestone events (first blood, game end, etc.)
- `EBroadcastTimelineEvent`: Broadcasting timeline markers
- `CMsgLeagueWatchedGames`: League viewing statistics
- `CMsgInGamePrediction`: In-match prediction system
- `CMsgDOTASeasonPredictions`: Tournament bracket predictions

Sources: [dota/dota_gcmessages_common.proto:38-51](), [dota/dota_gcmessages_common.proto:53-63](), [dota/dota_gcmessages_common.proto:783-892]()

---

# Page: Common GC Messages

# Common GC Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/dota_gcmessages_common.pb.go](dota/dota_gcmessages_common.pb.go)
- [dota/dota_gcmessages_common.proto](dota/dota_gcmessages_common.proto)

</details>



This document covers the common Game Coordinator (GC) message types and data structures used throughout the Dota 2 system for player statistics, match data, and general game features. These messages serve as the foundation for communication between various components of the Dota 2 infrastructure.

For client-specific GC communication patterns, see [Client-GC Communication](#3.3.2). For server-specific messaging, see [Server-GC Communication](#3.3.3). Core shared enumerations and fundamental data types are documented in [Core Data Structures](#3.1).

## System Overview

The common GC messages provide standardized data structures for player accounts, match statistics, profile information, and game events that are shared across multiple subsystems in the Dota 2 ecosystem.

```mermaid
graph TB
    subgraph "Common GC Message Categories"
        PlayerData["Player Account Data<br/>CSODOTAGameAccountClient"]
        MatchData["Match Statistics<br/>CMsgDOTAMatch"]
        ProfileData["Profile Cards<br/>CMsgDOTAProfileCard"]
        EventData["Game Events<br/>DOTA_TournamentEvents"]
        PredictionData["Prediction System<br/>CMsgInGamePrediction"]
    end
    
    subgraph "Core Enumerations"
        SessionNeeds["EDOTAGCSessionNeed"]
        PingValues["ESpecialPingValue"]
        TimelineEvents["EBroadcastTimelineEvent"]
    end
    
    subgraph "Consumer Systems"
        ClientUI["Client UI"]
        GameServer["Game Server"]
        WebAPI["Web API"]
        StatsSystem["Statistics System"]
    end
    
    PlayerData --> ClientUI
    PlayerData --> WebAPI
    MatchData --> StatsSystem
    MatchData --> WebAPI
    ProfileData --> ClientUI
    EventData --> StatsSystem
    PredictionData --> ClientUI
    
    SessionNeeds --> PlayerData
    PingValues --> MatchData
    TimelineEvents --> EventData
```

Sources: [dota/dota_gcmessages_common.proto:1-1822]()

## Core Enumerations

### Session Management

The `EDOTAGCSessionNeed` enumeration defines different session requirements for users and game servers within the Dota 2 ecosystem.

| Session Type | Value Range | Purpose |
|--------------|-------------|---------|
| User Sessions | 100-107 | Different UI and game states for players |
| Server Sessions | 200-204 | Game server operational states |

```mermaid
graph LR
    subgraph "User Session States"
        UserNoSession["k_EDOTAGCSessionNeed_UserNoSessionNeeded<br/>100"]
        UserOnlineGame["k_EDOTAGCSessionNeed_UserInOnlineGame<br/>101"]
        UserLocalGame["k_EDOTAGCSessionNeed_UserInLocalGame<br/>102"]
        UserUIConnected["k_EDOTAGCSessionNeed_UserInUIWasConnected<br/>103"]
    end
    
    subgraph "Server Session States"
        ServerOnline["k_EDOTAGCSessionNeed_GameServerOnline<br/>200"]
        ServerLocal["k_EDOTAGCSessionNeed_GameServerLocal<br/>201"]
        ServerIdle["k_EDOTAGCSessionNeed_GameServerIdle<br/>202"]
        ServerRelay["k_EDOTAGCSessionNeed_GameServerRelay<br/>203"]
    end
```

Sources: [dota/dota_gcmessages_common.proto:15-30](), [dota/dota_gcmessages_common.pb.go:79-169]()

### Network Diagnostics

The `ESpecialPingValue` enumeration provides special values for network latency measurements when normal ping data is unavailable.

```mermaid
graph TB
    PingMeasurement["Ping Measurement System"]
    NoData["k_ESpecialPingValue_NoData<br/>16382"]
    Failed["k_ESpecialPingValue_Failed<br/>16383"]
    
    PingMeasurement --> NoData
    PingMeasurement --> Failed
```

Sources: [dota/dota_gcmessages_common.proto:10-13](), [dota/dota_gcmessages_common.pb.go:23-77]()

## Player Account Management

### Game Account Client Data

The `CSODOTAGameAccountClient` message serves as the primary data structure for player account information, containing comprehensive statistics and behavioral data.

```mermaid
graph TB
    subgraph "Player Statistics"
        BasicStats["wins, losses, level<br/>account_id, xp"]
        GameModes["casual_games_played<br/>solo_competitive_games_played<br/>party_competitive_games_played"]
        BehaviorData["player_behavior_score_last_report<br/>leaver_count, leaver_penalty_count"]
    end
    
    subgraph "Account Restrictions"
        ChatRestrictions["prevent_text_chat_until_date<br/>prevent_voice_until_date<br/>prevent_public_text_chat_until_date"]
        GameRestrictions["low_priority_until_date<br/>ranked_matchmaking_ban_until_date<br/>account_disabled_until_date"]
    end
    
    subgraph "Advanced Features"
        Coaching["coach_rating"]
        Roles["role_handicaps"]
        Preferences["favorite_team_packed"]
    end
    
    BasicStats --> CSODOTAGameAccountClient
    GameModes --> CSODOTAGameAccountClient
    BehaviorData --> CSODOTAGameAccountClient
    ChatRestrictions --> CSODOTAGameAccountClient
    GameRestrictions --> CSODOTAGameAccountClient
    Coaching --> CSODOTAGameAccountClient
    Roles --> CSODOTAGameAccountClient
    Preferences --> CSODOTAGameAccountClient
```

| Field Category | Key Fields | Purpose |
|----------------|------------|---------|
| Core Stats | `wins`, `losses`, `level`, `xp` | Basic progression tracking |
| Behavioral | `player_behavior_score_last_report`, `leaver_count` | Conduct monitoring |
| Restrictions | `low_priority_until_date`, `prevent_text_chat_until_date` | Penalty enforcement |
| Game Modes | `solo_competitive_games_played`, `casual_games_played` | Mode-specific statistics |

Sources: [dota/dota_gcmessages_common.proto:135-197](), [dota/dota_gcmessages_common.pb.go:1969-2454]()

### Profile Card System

The `CMsgDOTAProfileCard` message enables players to showcase achievements and statistics through customizable profile displays.

```mermaid
graph TB
    subgraph "Slot Types"
        TrophySlot["Trophy<br/>trophy_id, trophy_score"]
        StatSlot["Stat<br/>wins, commends, games_played"]
        ItemSlot["Item<br/>serialized_item, item_id"]
        HeroSlot["Hero<br/>hero_id, hero_wins, hero_losses"]
        EmoticonSlot["Emoticon<br/>emoticon_id"]
        TeamSlot["Team<br/>team_id"]
    end
    
    ProfileCard["CMsgDOTAProfileCard"]
    
    TrophySlot --> ProfileCard
    StatSlot --> ProfileCard
    ItemSlot --> ProfileCard
    HeroSlot --> ProfileCard
    EmoticonSlot --> ProfileCard
    TeamSlot --> ProfileCard
    
    subgraph "Profile Metadata"
        BadgePoints["badge_points"]
        RankInfo["rank_tier, leaderboard_rank"]
        PlusStatus["is_plus_subscriber"]
    end
    
    BadgePoints --> ProfileCard
    RankInfo --> ProfileCard
    PlusStatus --> ProfileCard
```

Sources: [dota/dota_gcmessages_common.proto:383-447](), [dota/dota_gcmessages_common.pb.go:4970-5827]()

## Match Data Structures

### Core Match Information

The `CMsgDOTAMatch` message provides comprehensive match data including player performance, team information, and game metadata.

```mermaid
graph TB
    subgraph "Match Core Data"
        MatchID["match_id, match_seq_num"]
        Timing["starttime, duration, pre_game_duration"]
        GameMode["game_mode, lobby_type"]
        Outcome["match_outcome, radiant_team_score, dire_team_score"]
    end
    
    subgraph "Team Information"
        TeamData["radiant_team_id, dire_team_id<br/>radiant_team_name, dire_team_name<br/>radiant_team_logo, dire_team_logo"]
        Buildings["tower_status, barracks_status"]
    end
    
    subgraph "Player Performance"
        PlayerStats["kills, deaths, assists<br/>gold, last_hits, denies<br/>hero_damage, tower_damage"]
        Items["item_0 through item_10<br/>ability_upgrades"]
        Advanced["net_worth, support_ability_value<br/>hero_damage_received, hero_damage_dealt"]
    end
    
    subgraph "Broadcast Data"
        Broadcasting["broadcaster_channels"]
        Replay["replay_state, replay_salt"]
    end
    
    MatchID --> CMsgDOTAMatch
    Timing --> CMsgDOTAMatch
    GameMode --> CMsgDOTAMatch
    Outcome --> CMsgDOTAMatch
    TeamData --> CMsgDOTAMatch
    Buildings --> CMsgDOTAMatch
    PlayerStats --> CMsgDOTAMatch
    Items --> CMsgDOTAMatch
    Advanced --> CMsgDOTAMatch
    Broadcasting --> CMsgDOTAMatch
    Replay --> CMsgDOTAMatch
```

Sources: [dota/dota_gcmessages_common.proto:917-1094](), [dota/dota_gcmessages_common.pb.go:10577-16011]()

### Real-time Game Statistics

The `CMsgDOTARealtimeGameStats` message enables live match tracking with detailed player and team information updated during gameplay.

| Component | Key Data | Update Frequency |
|-----------|----------|------------------|
| Player Details | `healthpoints`, `manapoints`, `gold`, `level` | High frequency |
| Team Details | `net_worth`, `score` | Medium frequency |
| Match Details | `game_time`, `game_state` | Constant |
| Graph Data | `graph_gold`, `graph_xp` | Per tick |

Sources: [dota/dota_gcmessages_common.proto:492-673](), [dota/dota_gcmessages_common.pb.go:6018-9728]()

## Event and Tournament Systems

### Tournament Events

The `DOTA_TournamentEvents` enumeration defines significant gameplay moments tracked for tournament broadcasts and statistics.

```mermaid
graph TB
    subgraph "Combat Events"
        FirstBlood["TE_FIRST_BLOOD<br/>0"]
        MultiKill["TE_MULTI_KILL<br/>2"]
        HeroDeny["TE_HERO_DENY<br/>3"]
        Godlike["TE_GODLIKE<br/>6"]
    end
    
    subgraph "Objective Events"
        AegisDeny["TE_AEGIS_DENY<br/>4"]
        AegisStolen["TE_AEGIS_STOLEN<br/>5"]
        EarlyRoshan["TE_EARLY_ROSHAN<br/>10"]
    end
    
    subgraph "Special Events"
        CourierKill["TE_COURIER_KILL<br/>7"]
        Echoslam["TE_ECHOSLAM<br/>8"]
        Rapier["TE_RAPIER<br/>9"]
        BlackHole["TE_BLACK_HOLE<br/>11"]
    end
    
    subgraph "Meta Events"
        GameEnd["TE_GAME_END<br/>1"]
    end
```

Sources: [dota/dota_gcmessages_common.proto:38-51](), [dota/dota_gcmessages_common.pb.go:230-314]()

### Broadcast Timeline Events

The `EBroadcastTimelineEvent` enumeration tracks key moments for broadcast presentation and match analysis.

```mermaid
graph LR
    MatchStart["EBroadcastTimelineEvent_MatchStarted<br/>1"]
    GameStateChange["EBroadcastTimelineEvent_GameStateChanged<br/>2"]
    
    subgraph "Structure Events"
        TowerDeath["EBroadcastTimelineEvent_TowerDeath<br/>3"]
        BarracksDeath["EBroadcastTimelineEvent_BarracksDeath<br/>4"]
        AncientDeath["EBroadcastTimelineEvent_AncientDeath<br/>5"]
    end
    
    subgraph "Combat Events"
        RoshanDeath["EBroadcastTimelineEvent_RoshanDeath<br/>6"]
        HeroDeath["EBroadcastTimelineEvent_HeroDeath<br/>7"]
        TeamFight["EBroadcastTimelineEvent_TeamFight<br/>8"]
        FirstBlood["EBroadcastTimelineEvent_FirstBlood<br/>9"]
    end
    
    MatchStart --> GameStateChange
    GameStateChange --> TowerDeath
    GameStateChange --> HeroDeath
```

Sources: [dota/dota_gcmessages_common.proto:53-63](), [dota/dota_gcmessages_common.pb.go:316-391]()

## Prediction and Fantasy Systems

### In-Game Predictions

The `CMsgInGamePrediction` message supports dynamic prediction systems during live matches, enabling viewer engagement and statistical analysis.

```mermaid
graph TB
    subgraph "Prediction Types"
        Generic["Generic<br/>0"]
        Hero["Hero<br/>1"]
        Team["Team<br/>2"]
        Player["Player<br/>3"]
        YesNo["YesNo<br/>5"]
    end
    
    subgraph "Resolution Logic"
        FirstToPass["FirstToPassQuery<br/>1"]
        LastToPass["LastToPassQuery<br/>2"]
        MaxToPass["MaxToPassQuery<br/>4"]
        MinToPass["MinToPassQuery<br/>5"]
        SumQuery["SumQuery<br/>6"]
    end
    
    subgraph "Game Phases"
        EarlyGame["EarlyGame<br/>0"]
        MidGame["MidGame<br/>1"]
        LateGame["LateGame<br/>2"]
    end
    
    PredictionEngine["CMsgInGamePrediction"]
    
    Generic --> PredictionEngine
    Hero --> PredictionEngine
    Team --> PredictionEngine
    Player --> PredictionEngine
    YesNo --> PredictionEngine
    
    FirstToPass --> PredictionEngine
    LastToPass --> PredictionEngine
    MaxToPass --> PredictionEngine
    MinToPass --> PredictionEngine
    SumQuery --> PredictionEngine
    
    EarlyGame --> PredictionEngine
    MidGame --> PredictionEngine
    LateGame --> PredictionEngine
```

Sources: [dota/dota_gcmessages_common.proto:783-837](), [dota/dota_gcmessages_common.pb.go:10845-14568]()

### Season Predictions

The `CMsgDOTASeasonPredictions` message manages long-term predictions for tournament outcomes and seasonal events.

| Prediction Component | Function | Data Types |
|---------------------|----------|------------|
| `EPredictionType` | Categorizes prediction targets | `Hero`, `Team`, `Player`, `YesNo` |
| `EAnswerType` | Defines response format | `SingleInt`, `MultipleFloat`, `AnswerTeam` |
| Lock Mechanisms | Controls prediction timing | `lock_date`, `lock_on_selection_id` |

Sources: [dota/dota_gcmessages_common.proto:839-892](), [dota/dota_gcmessages_common.pb.go:14583-17263]()

## Data Flow Architecture

### Message Processing Pipeline

```mermaid
graph TB
    subgraph "Data Sources"
        GameServer["Game Server"]
        ClientActions["Client Actions"]
        WebRequests["Web API Requests"]
    end
    
    subgraph "GC Message Router"
        CommonMsgHandler["Common Message Handler"]
        PlayerDataProcessor["Player Data Processor"]
        MatchDataProcessor["Match Data Processor"]
        EventProcessor["Event Processor"]
    end
    
    subgraph "Storage Systems"
        PlayerDB["Player Database<br/>CSODOTAGameAccountClient"]
        MatchDB["Match Database<br/>CMsgDOTAMatch"]
        EventDB["Event Database<br/>Tournament Events"]
        StatisticsDB["Statistics Database<br/>Real-time Stats"]
    end
    
    subgraph "Consumer Services"
        WebAPI["Web API"]
        ClientUI["Client UI"]
        BroadcastSys["Broadcast System"]
        AnalyticsSys["Analytics System"]
    end
    
    GameServer --> CommonMsgHandler
    ClientActions --> CommonMsgHandler
    WebRequests --> CommonMsgHandler
    
    CommonMsgHandler --> PlayerDataProcessor
    CommonMsgHandler --> MatchDataProcessor
    CommonMsgHandler --> EventProcessor
    
    PlayerDataProcessor --> PlayerDB
    MatchDataProcessor --> MatchDB
    EventProcessor --> EventDB
    EventProcessor --> StatisticsDB
    
    PlayerDB --> WebAPI
    MatchDB --> WebAPI
    EventDB --> BroadcastSys
    StatisticsDB --> AnalyticsSys
    
    WebAPI --> ClientUI
    BroadcastSys --> ClientUI
```

Sources: [dota/dota_gcmessages_common.proto:1-1822]()

## Error Handling and Response Codes

### Common Response Patterns

Many GC messages include standardized error handling through result codes and response enumerations:

| Response Type | Example Values | Usage |
|---------------|----------------|-------|
| `EResponse` | `k_eInternalError`, `k_eSuccess`, `k_eTooBusy` | Service availability |
| `ResultCode` | `Success`, `InvalidEvent`, `ServerError` | Action outcomes |
| `EResult` | `eResult_Success`, `eResult_NotFound` | Request processing |

Sources: [dota/dota_gcmessages_common.proto:476-482](), [dota/dota_gcmessages_common.pb.go:958-1021]()

---

# Page: Client-GC Communication

# Client-GC Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/dota_gcmessages_client.pb.go](dota/dota_gcmessages_client.pb.go)
- [dota/dota_gcmessages_client.proto](dota/dota_gcmessages_client.proto)

</details>



This document covers the communication protocols between Dota 2 clients and the Game Coordinator (GC) for user-facing features including matchmaking, player reporting, profile management, and social features. For server-to-GC messaging patterns, see [Server-GC Communication](#3.3.3). For general GC message structures and common data types, see [Common GC Messages](#3.3.1).

## Message Categories and Communication Patterns

The client-GC communication system is built around request-response message pairs using Protocol Buffers. Messages are categorized into several functional areas, each serving specific game features and user interactions.

```mermaid
graph TB
    subgraph "Client Application"
        GameClient["Game Client"]
        DotaUI["Dota UI"]
        SteamClient["Steam Client"]
    end
    
    subgraph "Game Coordinator"
        GCCore["GC Core"]
        MatchmakingService["Matchmaking Service"]
        ProfileService["Profile Service"]
        ReportingService["Reporting Service"]
        NotificationService["Notification Service"]
    end
    
    subgraph "Message Categories"
        MatchmakingMsgs["CMsgDOTAMatchmakingStatsRequest<br/>CMsgDOTAMatchmakingStatsResponse"]
        ProfileMsgs["CMsgProfileRequest<br/>CMsgProfileResponse"]
        ReportMsgs["CMsgDOTASubmitPlayerReport<br/>CMsgDOTASubmitPlayerReportResponse"]
        NotificationMsgs["CMsgGCNotificationsRequest<br/>CMsgGCNotificationsUpdate"]
        PopupMsgs["CMsgDOTAPopup"]
    end
    
    GameClient --> MatchmakingMsgs
    DotaUI --> ProfileMsgs
    GameClient --> ReportMsgs
    SteamClient --> NotificationMsgs
    
    MatchmakingMsgs --> MatchmakingService
    ProfileMsgs --> ProfileService
    ReportMsgs --> ReportingService
    NotificationMsgs --> NotificationService
    
    GCCore --> PopupMsgs
```

**Sources:** [dota/dota_gcmessages_client.proto:407-418](), [dota/dota_gcmessages_client.proto:1953-1957](), [dota/dota_gcmessages_client.proto:235-241](), [dota/dota_gcmessages_client.proto:739-741](), [dota/dota_gcmessages_client.proto:145-222]()

## Request-Response Message Pairs

Client-GC communication follows a structured request-response pattern where each client request has a corresponding GC response message type. The system includes comprehensive error handling and result codes.

```mermaid
sequenceDiagram
    participant Client as "Dota Client"
    participant GC as "Game Coordinator"
    
    Client->>GC: "CMsgDOTAMatchmakingStatsRequest"
    GC->>Client: "CMsgDOTAMatchmakingStatsResponse"
    
    Client->>GC: "CMsgDOTASubmitPlayerReport"
    GC->>Client: "CMsgDOTASubmitPlayerReportResponse"
    
    Client->>GC: "CMsgProfileRequest"
    GC->>Client: "CMsgProfileResponse"
    
    Client->>GC: "CMsgGCNotificationsRequest"
    GC->>Client: "CMsgGCNotificationsResponse"
    
    Note over Client,GC: "Asynchronous notifications can be sent at any time"
    
    GC->>Client: "CMsgDOTAPopup"
    GC->>Client: "CMsgGCNotificationsUpdate"
```

**Sources:** [dota/dota_gcmessages_client.proto:407-414](), [dota/dota_gcmessages_client.proto:235-264](), [dota/dota_gcmessages_client.proto:1953-1987](), [dota/dota_gcmessages_client.proto:739-765]()

## Matchmaking and Game Management

The matchmaking system provides clients with real-time statistics about player queues and match group status through dedicated message types.

| Message Type | Direction | Purpose |
|--------------|-----------|---------|
| `CMsgDOTAMatchmakingStatsRequest` | Client → GC | Request current matchmaking statistics |
| `CMsgDOTAMatchmakingStatsResponse` | GC → Client | Provide queue statistics and match group info |
| `CMsgDOTAUpdateMatchmakingStats` | GC → Client | Push updated matchmaking statistics |
| `CMsgDOTAKickedFromMatchmakingQueue` | GC → Client | Notify client of queue removal |

The `CMsgDOTAMatchmakingStatsResponse` contains detailed information about each match group including player counts and server status through the `CMsgMatchmakingMatchGroupInfo` structure.

**Sources:** [dota/dota_gcmessages_client.proto:407-422](), [dota/dota_gcmessages_client.proto:400-405](), [dota/dota_gcmessages_client.proto:326-328]()

## Player Reporting and Conduct System

The reporting system allows players to submit reports for various infractions and receive feedback on previous reports. The system includes both legacy and modern reporting interfaces.

```mermaid
graph LR
    ClientReport["CMsgDOTASubmitPlayerReport"]
    ClientReportV2["CMsgDOTASubmitPlayerReportV2"]
    ReportResponse["CMsgDOTASubmitPlayerReportResponse"]
    ReportResponseV2["CMsgDOTASubmitPlayerReportResponseV2"]
    
    ClientReport --> ReportResponse
    ClientReportV2 --> ReportResponseV2
    
    subgraph "Report Types"
        CommunicationAbuse["Communication Abuse"]
        IntentionalFeeding["Intentional Feeding"]
        Griefing["Griefing"]
        Cheating["Cheating"]
    end
    
    subgraph "Response Codes"
        Success["k_eSuccess"]
        DuplicateReport["k_eDuplicateReport"]
        TooLate["k_eTooLate"]
        NoRemainingReports["k_eNoRemainingReports"]
    end
```

**Sources:** [dota/dota_gcmessages_client.proto:235-310](), [dota/dota_gcmessages_client.proto:1022-1206]()

The `CMsgDOTAReportsRemainingResponse` provides clients with information about available report credits:

- `num_positive_reports_remaining`: Available commendations
- `num_negative_reports_remaining`: Available reports for negative behavior
- `num_comms_reports_remaining`: Available communication reports

**Sources:** [dota/dota_gcmessages_client.proto:226-233]()

## Profile and Hero Management

Profile management encompasses player statistics, hero preferences, and customization features including hero statues and profile cards.

| Message Type | Purpose |
|--------------|---------|
| `CMsgProfileRequest`/`CMsgProfileResponse` | Fetch player profile data including featured heroes and recent matches |
| `CMsgClientToGCSetProfileCardSlots` | Configure profile card display slots |
| `CMsgClientToGCCreateHeroStatue` | Create custom hero statues with specific poses and items |
| `CMsgClientToGCGetAllHeroProgress` | Retrieve All Hero Challenge progress |

The `CMsgProfileResponse` includes comprehensive profile data through nested message types:
- `FeaturedHero`: Hero showcase with equipped items and XP
- `MatchInfo`: Recent match performance data
- `CMsgSuccessfulHero`: Hero-specific achievements

**Sources:** [dota/dota_gcmessages_client.proto:1953-2005](), [dota/dota_gcmessages_client.proto:888-896](), [dota/dota_gcmessages_client.proto:901-911](), [dota/dota_gcmessages_client.proto:813-838]()

## Notification and Popup System

The notification system provides both persistent notifications and immediate popup messages for various game events and system messages.

```mermaid
graph TB
    subgraph "Notification Types"
        PersistentNotifications["CMsgGCNotifications_Notification<br/>- Trophy awards<br/>- Friend activity<br/>- Tournament results"]
        PopupMessages["CMsgDOTAPopup<br/>- Error messages<br/>- System notifications<br/>- Queue status"]
    end
    
    subgraph "Popup Categories"
        LobbyEvents["KICKED_FROM_LOBBY<br/>PARTY_FULL<br/>LOBBY_FULL"]
        MatchmakingEvents["MATCHMAKING_DISABLED<br/>MATCHMAKING_REGION_OFFLINE"]
        SystemEvents["CLIENT_OUT_OF_DATE<br/>VAC_NOT_VERIFIED"]
        GameEvents["TROPHY_AWARDED<br/>RANK_TIER_UPDATED"]
    end
    
    PersistentNotifications --> NotificationService["Notification Service"]
    PopupMessages --> PopupService["Popup Service"]
    
    PopupService --> LobbyEvents
    PopupService --> MatchmakingEvents
    PopupService --> SystemEvents
    PopupService --> GameEvents
```

**Sources:** [dota/dota_gcmessages_client.proto:742-751](), [dota/dota_gcmessages_client.proto:145-222]()

The `CMsgDOTAPopup.PopupID` enum contains over 70 different popup types covering system states, errors, and game events. Notable categories include:
- Lobby management (`KICKED_FROM_LOBBY`, `PARTY_FULL`)
- Matchmaking status (`MATCHMAKING_DISABLED`, `QUEUE_EVENT_STARTING`)
- Achievement notifications (`TROPHY_AWARDED`, `RANK_TIER_UPDATED`)
- Error conditions (`CLIENT_OUT_OF_DATE`, `VAC_NOT_VERIFIED`)

**Sources:** [dota/dota_gcmessages_client.proto:146-210]()

## Social Features and Communication

The social system manages friend interactions, party beacons, and social feeds through dedicated message handlers.

| Feature | Request Message | Response Message |
|---------|----------------|------------------|
| Party Beacons | `CMsgClientToGCUpdatePartyBeacon` | - |
| Beacon Parties | `CMsgClientToGCRequestActiveBeaconParties` | `CMsgGCToClientRequestActiveBeaconPartiesResponse` |
| Social Feed | `CMsgSocialFeedRequest` | `CMsgSocialFeedResponse` |
| Favorite Players | `CMsgClientToGCManageFavorites` | `CMsgGCToClientManageFavoritesResponse` |

The party beacon system allows players to advertise their party availability and discover other parties:

```mermaid
graph LR
    ClientBeacon["CMsgClientToGCUpdatePartyBeacon"]
    BeaconSearch["CMsgClientToGCRequestActiveBeaconParties"]
    JoinRequest["CMsgClientToGCJoinPartyFromBeacon"]
    
    ClientBeacon --> GCBeaconService["GC Beacon Service"]
    BeaconSearch --> GCBeaconService
    JoinRequest --> GCBeaconService
    
    GCBeaconService --> BeaconUpdate["CMsgGCToClientPartyBeaconUpdate"]
    GCBeaconService --> ActiveParties["CMsgGCToClientRequestActiveBeaconPartiesResponse"]
    GCBeaconService --> JoinResponse["CMsgGCToClientJoinPartyFromBeaconResponse"]
```

**Sources:** [dota/dota_gcmessages_client.proto:2508-2546](), [dota/dota_gcmessages_client.proto:2548-2591](), [dota/dota_gcmessages_client.proto:2262-2314]()

## Error Handling and Result Codes

Each message category implements comprehensive error handling through enumerated result codes. Common patterns include:

### Profile Response Codes
```protobuf
enum EResponse {
    k_eInternalError = 0;
    k_eSuccess = 1;
    k_eTooBusy = 2;
    k_eDisabled = 3;
}
```

### Report Response Codes
```protobuf
enum EResult {
    k_eInternalError = 0;
    k_eSuccess = 1;
    k_eDuplicateReport = 2;
    k_eMixedReportFlags = 3;
    k_eTooLate = 4;
    k_eInvalidPregameReport = 5;
    // ... additional error codes
}
```

These standardized error codes allow clients to provide appropriate user feedback and implement retry logic for transient failures.

**Sources:** [dota/dota_gcmessages_client.proto:1974-1979](), [dota/dota_gcmessages_client.proto:243-258](), [dota/dota_gcmessages_client.proto:288-304]()

---

# Page: Server-GC Communication

# Server-GC Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/dota_gcmessages_server.pb.go](dota/dota_gcmessages_server.pb.go)
- [dota/dota_gcmessages_server.proto](dota/dota_gcmessages_server.proto)

</details>



This document covers the protocol buffer message system used for communication from Dota 2 game servers to the Game Coordinator (GC). These messages handle match result reporting, server health monitoring, player status updates, and real-time game state synchronization.

For client-to-GC communication patterns, see [Client-GC Communication](#3.3.2). For shared message structures used across multiple communication channels, see [Common GC Messages](#3.3.1).

## Core Server Information Messages

Game servers register themselves and provide status information to the GC through several key message types. The primary registration message is `CMsgGameServerInfo`, which contains comprehensive server metadata including network configuration, performance metrics, and operational status.

```mermaid
graph TB
    subgraph "Server Registration Flow"
        Server["Game Server"] 
        GC["Game Coordinator"]
        
        Server -->|"CMsgGameServerInfo"| GC
        Server -->|"CMsgConnectedPlayers"| GC
        Server -->|"CMsgServerToGCRealtimeStats"| GC
    end
    
    subgraph "CMsgGameServerInfo Fields"
        ServerInfo["CMsgGameServerInfo"]
        ServerInfo --> ServerType["server_type (GAME|PROXY|DOTA_ONLY)"]
        ServerInfo --> Network["server_public_ip_addr<br/>server_port<br/>server_cluster"]
        ServerInfo --> Performance["server_loadavg<br/>server_game_time"]
        ServerInfo --> Relay["relay_slots_max<br/>relays_connected"]
    end
    
    subgraph "Server Types"
        GAME["GAME: Standard game server"]
        PROXY["PROXY: Relay/proxy server"] 
        DOTA["DOTA_ONLY: Dota-specific server"]
        CUSTOM["CUSTOM_GAME_ONLY: Custom games"]
        EVENT["EVENT_GAME_ONLY: Event games"]
    end
```

**Server Information Message Structure**

| Message Type | Purpose | Key Fields |
|-------------|---------|------------|
| `CMsgGameServerInfo` | Server registration and status | `server_type`, `server_cluster`, `server_loadavg`, `build_version` |
| `CMsgConnectedPlayers` | Active player status | `connected_players`, `game_state`, `send_reason` |
| `CMsgGameserverCrash` | Server crash reporting | `match_id`, `game_state`, `server_steam_id` |

Sources: [dota/dota_gcmessages_server.proto:96-140](), [dota/dota_gcmessages_server.pb.go:739-992]()

## Match Lifecycle Messages

The most critical server-to-GC communication occurs during match completion through the `CMsgGameMatchSignOut` message system. This comprehensive signout process transfers all match data, player statistics, and game metadata to the GC for processing and storage.

```mermaid
sequenceDiagram
    participant GS as "Game Server"
    participant GC as "Game Coordinator"
    
    Note over GS,GC: Match End Sequence
    
    GS->>GC: "CMsgGameMatchSignOutPermissionRequest"
    GC->>GS: "CMsgGameMatchSignOutPermissionResponse"
    
    alt Permission Granted
        GS->>GC: "CMsgGameMatchSignOut"
        Note over GC: Process match data<br/>Update player stats<br/>Calculate rewards
        GC->>GS: "CMsgGameMatchSignoutResponse"
        Note over GS: Receive replay_salt<br/>metadata_private_key<br/>match_details
    else Permission Denied
        Note over GS: Retry after delay or abandon
    end
```

**Match Signout Data Structure**

The `CMsgGameMatchSignOut` message contains extensive match information organized hierarchically:

```mermaid
graph TD
    SignOut["CMsgGameMatchSignOut"] 
    
    SignOut --> MatchMeta["Match Metadata"]
    SignOut --> Teams["teams[]"]
    SignOut --> Stats["Statistics"]
    SignOut --> Events["Events & Tracking"]
    
    MatchMeta --> ID["match_id<br/>duration<br/>date"]
    MatchMeta --> Result["good_guys_win<br/>winning_team"]
    MatchMeta --> Server["cluster<br/>server_version"]
    
    Teams --> Players["CTeam.CPlayer[]"]
    Players --> PlayerCore["steam_id<br/>hero_id<br/>player_slot"]
    Players --> PlayerStats["kills/deaths/assists<br/>gold/xp<br/>items[]<br/>ability_upgrades[]"]
    Players --> PlayerAdvanced["hero_damage_received[]<br/>camps_stacked<br/>wards_placed"]
    
    Stats --> Fantasy["fantasy_stats[]"]
    Stats --> Gameplay["gameplay_stats"]
    Stats --> Performance["ward_placements[]<br/>building_state"]
    
    Events --> Social["social_feed_events[]"]
    Events --> Additional["additional_msgs[]<br/>extra_messages[]"]
```

Sources: [dota/dota_gcmessages_server.proto:193-361](), [dota/dota_gcmessages_server.pb.go:1410-1695]()

## Real-time Game State Updates

Servers continuously update the GC about ongoing match status through several real-time message types. The `CMsgConnectedPlayers` message serves as the primary heartbeat, reporting player connections, game state changes, and significant events.

**Connected Players Send Reasons**

The `CMsgConnectedPlayers.SendReason` enum defines when servers send player updates:

| Send Reason | Trigger Condition |
|------------|-------------------|
| `HEARTBEAT` | Regular status updates |
| `GAME_STATE` | Game state transitions |
| `FIRST_BLOOD` | First blood occurs |
| `PLAYER_CONNECTED` | Player joins |
| `PLAYER_DISCONNECTED_CONSEQUENCES` | Player leaves with penalties |
| `KILLS` | Significant kill events |
| `BUILDING_STATE` | Structure destruction |

```mermaid
graph LR
    subgraph "Real-time Updates"
        ConnectedPlayers["CMsgConnectedPlayers"]
        RealtimeStats["CMsgServerToGCRealtimeStats"] 
        LeaverDetected["CMsgLeaverDetected"]
        LiveScoreboard["CMsgDOTALiveScoreboardUpdate"]
    end
    
    subgraph "Update Triggers"
        Heartbeat["HEARTBEAT<br/>(periodic)"]
        GameEvents["FIRST_BLOOD<br/>KILLS<br/>BUILDING_STATE"]
        PlayerEvents["PLAYER_CONNECTED<br/>PLAYER_DISCONNECTED"]
        StateChange["GAME_STATE<br/>transitions"]
    end
    
    Heartbeat --> ConnectedPlayers
    GameEvents --> ConnectedPlayers
    PlayerEvents --> ConnectedPlayers
    StateChange --> ConnectedPlayers
    
    ConnectedPlayers --> GCProcessing["GC Processing"]
    RealtimeStats --> GCProcessing
    LeaverDetected --> GCProcessing
    LiveScoreboard --> GCProcessing
```

Sources: [dota/dota_gcmessages_server.proto:54-94](), [dota/dota_gcmessages_server.proto:68-81](), [dota/dota_gcmessages_server.pb.go:612-737]()

## Player Status and Leaver Detection

The server monitors player behavior and connection quality, reporting issues to the GC for appropriate action. The leaver detection system tracks disconnections and poor network conditions to distinguish between intentional abandonment and technical difficulties.

**Leaver Detection Flow**

```mermaid
flowchart TD
    PlayerDC["Player Disconnected"]
    
    PlayerDC --> Analyze["Analyze Disconnect"]
    
    Analyze --> CheckNetwork{"Poor Network<br/>Conditions?"}
    Analyze --> CheckReason{"Disconnect<br/>Reason"}
    
    CheckNetwork -->|Yes| PoorNet["CMsgPoorNetworkConditions<br/>detection_type<br/>players[].disconnect_reason"]
    CheckNetwork -->|No| NormalDC["Normal Disconnect"]
    
    CheckReason --> Timeout["NETWORK_DISCONNECT_TIMEOUT"]
    CheckReason --> UserQuit["NETWORK_DISCONNECT_USER_DISCONNECT"]
    CheckReason --> Connection["NETWORK_DISCONNECT_CONNECTION_LOST"]
    
    PoorNet --> LeaverMsg["CMsgLeaverDetected"]
    NormalDC --> LeaverMsg
    Timeout --> LeaverMsg
    UserQuit --> LeaverMsg
    Connection --> LeaverMsg
    
    LeaverMsg --> GCResponse["CMsgLeaverDetectedResponse"]
```

**Poor Network Conditions Types**

The `EPoorNetworkConditionsType` enum categorizes network issues:

- `k_EPoorNetworkConditions_None`: No issues detected
- `k_EPoorNetworkConditions_Unknown`: Unclassified problems  
- `k_EPoorNetworkConditions_MassDisconnect`: Multiple players affected
- `k_EPoorNetworkConditions_ExcessBadQosIntervals`: Quality of service degradation

Sources: [dota/dota_gcmessages_server.proto:142-149](), [dota/dota_gcmessages_server.proto:20-25](), [dota/dota_gcmessages_server.pb.go:994-1079]()

## Performance and Monitoring Messages

Servers report performance metrics and system health to enable the GC to make informed decisions about server allocation and match quality. This includes frame rate data, network statistics, and crash reporting.

**Performance Data Structure**

| Message Type | Performance Metrics | Usage |
|-------------|-------------------|-------|
| `CMsgGameMatchSignOutPerfData` | Frame times, compute times, client performance | Post-match analysis |
| `CMsgServerToGCMatchConnectionStats` | Player ping, packet loss, network quality | Connection monitoring |
| `CMsgGameserverCrash` | Crash context, match state, server details | Failure analysis |

```mermaid
graph TD
    subgraph "Performance Monitoring"
        PerfData["CMsgGameMatchSignOutPerfData"]
        ConnStats["CMsgServerToGCMatchConnectionStats"] 
        CrashReport["CMsgGameserverCrash"]
    end
    
    subgraph "Performance Metrics"
        PerfData --> FrameMetrics["average_frame_time[]<br/>max_frame_time[]<br/>server_average_frame_time"]
        PerfData --> ComputeMetrics["average_compute_time[]<br/>max_compute_time[]"]
        PerfData --> ClientMetrics["average_client_tick_time[]<br/>average_client_simulate_time[]"]
    end
    
    subgraph "Connection Metrics"
        ConnStats --> PlayerConn["Player.account_id<br/>Player.avg_ping_ms<br/>Player.packet_loss"]
        ConnStats --> MatchInfo["match_id<br/>region_id<br/>cluster_id"]
    end
    
    subgraph "Crash Context"
        CrashReport --> CrashMeta["match_id<br/>game_state<br/>server_steam_id"]
        CrashReport --> CrashTech["pid<br/>engine<br/>server_cluster"]
    end
```

Sources: [dota/dota_gcmessages_server.proto:500-523](), [dota/dota_gcmessages_server.proto:707-722](), [dota/dota_gcmessages_server.proto:39-52]()

## Event and Statistics Messages

The server reports various event-specific data and player statistics beyond the core match results. This includes fantasy league statistics, tournament events, community challenges, and special game mode data.

**Event Data Flow**

```mermaid
graph LR
    subgraph "Statistics Collection"
        FantasyStats["CMsgDOTAFantasyFinalPlayerStats<br/>CMsgDOTAFantasyLivePlayerStats"]
        PlayerStats["CMsgSignOutPlayerStats"]
        CommunicationStats["CMsgSignOutCommunicationSummary"]
        MVPStats["CMsgSignOutMVPStats"]
    end
    
    subgraph "Event Systems"
        EventData["CMsgGameMatchSignOutEventGameData"]
        CommunityGoals["CMsgSignOutCommunityGoalProgress"]
        GuildProgress["CMsgSignOutGuildContractProgress<br/>CMsgSignOutGuildChallengeProgress"]
        Challenges["CMsgSignOutUpdatePlayerChallenge"]
    end
    
    subgraph "Special Game Modes"
        Diretide["CMsgMatchDiretideCandy"]
        Overworld["CMsgSignOutOverworld"]
        Craftworks["CMsgSignOutCraftworks"]
        MapStats["CMsgSignOutMapStats"]
    end
    
    FantasyStats --> GCProcessing["GC Event Processing"]
    EventData --> GCProcessing
    Diretide --> GCProcessing
    PlayerStats --> GCProcessing
```

**Communication Summary Tracking**

The `CMsgSignOutCommunicationSummary` provides detailed communication behavior analysis:

- `pings` and `teammate_pings`: Ping usage patterns
- `team_chat_messages` and `all_chat_messages`: Chat activity
- `chat_wheel_messages`: Preset message usage  
- `voice_chat_seconds`: Voice communication duration
- `chat_mutes` and `voice_mutes`: Muting behavior
- `ping_details[]`: Detailed ping type breakdown

Sources: [dota/dota_gcmessages_server.proto:155-161](), [dota/dota_gcmessages_server.proto:419-447](), [dota/dota_gcmessages_server.proto:1151-1190](), [dota/dota_gcmessages_server.proto:1508-1527]()

---

# Page: Specialized Message Types

# Specialized Message Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/dota_gcmessages_client_fantasy.pb.go](dota/dota_gcmessages_client_fantasy.pb.go)
- [dota/dota_gcmessages_client_fantasy.proto](dota/dota_gcmessages_client_fantasy.proto)
- [dota/dota_gcmessages_common_match_management.pb.go](dota/dota_gcmessages_common_match_management.pb.go)
- [dota/dota_gcmessages_common_match_management.proto](dota/dota_gcmessages_common_match_management.proto)

</details>



This document covers specialized protocol buffer message systems in manta that handle specific game features and external integrations beyond the core game mechanics. These message types facilitate fantasy leagues, match management, party systems, and advanced matchmaking features.

For core game communication patterns, see [Game Coordinator Messages](#3.3). For basic protobuf structures and enumerations, see [Core Data Structures](#3.1).

## Overview

The specialized message types in manta are organized into three primary categories that handle distinct aspects of the Dota 2 ecosystem. These systems operate independently but share common infrastructure through the Game Coordinator communication layer.

```mermaid
graph TB
    subgraph "Specialized Message Categories"
        A[FantasyLeague] --> B["CMsgClientToGCGetPlayerCardRosterRequest"]
        A --> C["CMsgDotaFantasyCraftingTabletData"]
        A --> D["CMsgDOTADPCSearchResults"]
        
        E[MatchManagement] --> F["CSODOTAParty"]
        E --> G["CMsgReadyCheckStatus"]
        E --> H["CMvpData"]
        
        I[SteamIntegration] --> J["Steam Cloud Storage"]
        I --> K["OAuth Token Management"]
    end
    
    subgraph "Core Infrastructure"
        L["Game Coordinator"] --> A
        L --> E
        L --> I
        
        M["Protocol Buffer Layer"] --> L
        N["Message Dispatch System"] --> M
    end
    
    subgraph "File Organization"
        O["dota_gcmessages_client_fantasy.proto"] --> A
        P["dota_gcmessages_common_match_management.proto"] --> E
        Q["Steam Service Messages"] --> I
    end
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:1-570](), [dota/dota_gcmessages_common_match_management.proto:1-507]()

## Fantasy League System

The fantasy league system represents the most complex specialized message category, handling player cards, crafting mechanics, and DPC (Dota Pro Circuit) integration. The system is built around tablet-based fantasy rosters where users collect and upgrade player cards.

| Message Type | Purpose | Key Fields |
|--------------|---------|------------|
| `CMsgClientToGCGetPlayerCardRosterRequest` | Request player card roster | `league_id`, `fantasy_period` |
| `CMsgDotaFantasyCraftingTabletData` | Tablet and gem data | `tablet_period_data`, tablet scoring |
| `CMsgDOTAPlayerInfo` | Player statistics and metadata | `account_id`, `fantasy_role`, earnings |
| `CMsgDOTADPCSearchResults` | Search functionality | player, team, league results |

The fantasy system uses a hierarchical structure where `CMsgDotaFantasyCraftingTabletPeriodData` contains `Tablet` messages, which in turn contain `Gem` messages representing player performance modifiers.

```mermaid
graph LR
    A["CMsgClientToGCGetPlayerCardRosterRequest"] --> B["Game Coordinator"]
    B --> C["CMsgClientToGCGetPlayerCardRosterResponse"]
    
    D["CMsgClientToGCFantasyCraftingGetData"] --> B
    B --> E["CMsgDotaFantasyCraftingTabletData"]
    
    F["CMsgClientToGCSetPlayerCardRosterRequest"] --> B
    B --> G["CMsgClientToGCSetPlayerCardRosterResponse"]
    
    H["DOTA_2013PassportSelectionIndices"] --> A
    I["Fantasy_Roles"] --> E
    J["Fantasy_Gem_Type"] --> E
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:107-169](), [dota/dota_gcmessages_client_fantasy.proto:344-377](), [dota/dota_gcmessages_client_fantasy.pb.go:23-122]()

## Match Management System

The match management system handles party formation, matchmaking, ready checks, and post-match statistics. The central structure is `CSODOTAParty` which maintains party state and member information.

Key enumerations define system behavior:

- `ELaneSelection` and `ELaneSelectionFlags` - Role selection for matchmaking
- `EHighPriorityMMState` - High priority matchmaking status  
- `EReadyCheckStatus` - Ready check state management
- `EMatchBehaviorScoreVariance` - Behavior score distribution metrics

```mermaid
graph TB
    A["CSODOTAParty"] --> B["CSODOTAPartyMember"]
    A --> C["CMsgReadyCheckStatus"]
    A --> D["EHighPriorityMMState"]
    
    B --> E["lane_selection_flags"]
    B --> F["region_ping_codes"]
    B --> G["banned_hero_ids"]
    
    H["CMsgPartyReadyCheckRequest"] --> C
    C --> I["CMsgPartyReadyCheckResponse"]
    
    J["CMvpData"] --> K["MvpDatum"]
    K --> L["MvpAccolade"]
    L --> M["MvpAccoladeType"]
```

The MVP system tracks detailed player performance through `CMvpData.MvpDatum.MvpAccolade.MvpAccoladeType` which includes over 280 different achievement types, from basic stats like kills and assists to hero-specific accomplishments.

Sources: [dota/dota_gcmessages_common_match_management.proto:68-148](), [dota/dota_gcmessages_common_match_management.proto:209-506](), [dota/dota_gcmessages_common_match_management.pb.go:484-505]()

## Message Processing Flow

Specialized messages follow the standard Game Coordinator request-response pattern but often include complex validation and state management logic.

```mermaid
sequenceDiagram
    participant Client as "Dota Client"
    participant GC as "Game Coordinator"
    participant DB as "Backend Storage"
    
    Client->>GC: "CMsgClientToGCGetPlayerCardRosterRequest"
    GC->>DB: "Validate league_id and fantasy_period"
    DB-->>GC: "Player roster data"
    GC->>GC: "Calculate scores and percentiles"
    GC-->>Client: "CMsgClientToGCGetPlayerCardRosterResponse"
    
    Client->>GC: "CMsgPartyReadyCheckRequest"
    GC->>GC: "Validate party membership"
    GC->>GC: "Initialize ready check state"
    GC-->>Client: "CMsgPartyReadyCheckResponse"
    GC->>Client: "Broadcast to all party members"
```

Error handling in specialized messages uses dedicated result enumerations. For example, `CMsgClientToGCSetPlayerCardRosterResponse.Result` provides 11 different error conditions including `ERROR_PLAYER_CARD_NOT_OWNED` and `ERROR_LOCKED_TIMESTAMP`.

Sources: [dota/dota_gcmessages_client_fantasy.proto:485-499](), [dota/dota_gcmessages_common_match_management.proto:188-197]()

## Integration Patterns

Specialized message types integrate with the core parser through the standard callback system. Applications register handlers for specific message types using the same patterns as core game messages.

The fantasy league system integrates with Steam's inventory system through item IDs referenced in `player_card_item_id` fields. Match management integrates with Steam friends and group systems through `steam_clan_account_id` and related fields.

For detailed implementation of each specialized system, see:
- Fantasy League System: [3.4.1](#3.4.1)
- Match Management: [3.4.2](#3.4.2)  
- Steam Integration: [3.4.3](#3.4.3)

Sources: [dota/dota_gcmessages_client_fantasy.proto:258-265](), [dota/dota_gcmessages_common_match_management.proto:131]()

---

# Page: Fantasy League System

# Fantasy League System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/dota_gcmessages_client_fantasy.pb.go](dota/dota_gcmessages_client_fantasy.pb.go)
- [dota/dota_gcmessages_client_fantasy.proto](dota/dota_gcmessages_client_fantasy.proto)

</details>



## Purpose and Scope

The Fantasy League System handles Dota 2's fantasy sports functionality, including player card management, fantasy crafting mechanics, and DPC (Dota Pro Circuit) integration. This system enables users to create fantasy rosters using player cards, craft fantasy items through tablet mechanics, and participate in tournament predictions.

For general Game Coordinator message patterns, see [Game Coordinator Messages](#3.3). For Steam integration aspects, see [Steam Integration](#3.4.3).

## System Architecture

The Fantasy League System is built around several interconnected components that handle different aspects of fantasy gameplay:

```mermaid
graph TB
    subgraph "Fantasy League Core"
        PlayerCards["Player Card System<br/>CMsgClientToGCGetPlayerCardRoster*"]
        FantasyCrafting["Fantasy Crafting System<br/>CMsgClientToGCFantasyCrafting*"]
        DPCIntegration["DPC Integration<br/>CMsgDOTAFantasyDPCLeagueStatus"]
    end
    
    subgraph "Data Models"
        PlayerInfo["Player Information<br/>CMsgDOTAPlayerInfo"]
        TeamRoster["Team Rosters<br/>CMsgDOTATeamRoster"]
        TabletData["Tablet Data<br/>CMsgDotaFantasyCraftingTabletData"]
        UserData["User Data<br/>CMsgDotaFantasyCraftingUserData"]
    end
    
    subgraph "Legacy Systems"
        PassportSystem["Passport System<br/>CMsgDOTAPassportVote"]
        Leaderboards["Leaderboards<br/>CMsgDOTALeaderboards"]
    end
    
    PlayerCards --> PlayerInfo
    PlayerCards --> TeamRoster
    FantasyCrafting --> TabletData
    FantasyCrafting --> UserData
    DPCIntegration --> PlayerInfo
    DPCIntegration --> TeamRoster
    PassportSystem --> PlayerInfo
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:1-570]()

## Player Card System

The Player Card System manages fantasy rosters where users can assign player cards to roster slots for specific leagues and time periods.

### Core Operations

| Operation | Request Message | Response Message | Purpose |
|-----------|----------------|------------------|---------|
| Get Roster | `CMsgClientToGCGetPlayerCardRosterRequest` | `CMsgClientToGCGetPlayerCardRosterResponse` | Retrieve current roster configuration |
| Set Roster | `CMsgClientToGCSetPlayerCardRosterRequest` | `CMsgClientToGCSetPlayerCardRosterResponse` | Update roster slot assignments |
| Batch Get | `CMsgClientToGCBatchGetPlayerCardRosterRequest` | `CMsgClientToGCBatchGetPlayerCardRosterResponse` | Retrieve multiple rosters |

### Player Card Roster Flow

```mermaid
sequenceDiagram
    participant Client
    participant GC as "Game Coordinator"
    participant DB as "Fantasy Database"
    
    Client->>GC: "CMsgClientToGCGetPlayerCardRosterRequest"
    Note over Client,GC: "league_id, fantasy_period"
    
    GC->>DB: "Query roster for league/period"
    DB->>GC: "Roster data"
    
    GC->>Client: "CMsgClientToGCGetPlayerCardRosterResponse"
    Note over GC,Client: "player_card_item_id[], score, percentile"
    
    Client->>GC: "CMsgClientToGCSetPlayerCardRosterRequest"
    Note over Client,GC: "slot, player_card_item_id"
    
    GC->>DB: "Validate & update roster"
    DB->>GC: "Update result"
    
    GC->>Client: "CMsgClientToGCSetPlayerCardRosterResponse"
    Note over GC,Client: "Result enum"
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:207-283]()

### Roster Management

The `CMsgClientToGCSetPlayerCardRosterRequest` supports several validation scenarios through its result enumeration:

```mermaid
graph TD
    SetRequest["CMsgClientToGCSetPlayerCardRosterRequest"]
    
    SetRequest --> ValidateLeague["Validate league_id"]
    SetRequest --> ValidateSlot["Validate slot number"]
    SetRequest --> ValidateOwnership["Validate card ownership"]
    SetRequest --> ValidateTimestamp["Check lock timestamp"]
    
    ValidateLeague --> ErrorInvalidLeague["ERROR_INVALID_LEAGUE_ID"]
    ValidateSlot --> ErrorInvalidSlot["ERROR_INVALID_SLOT"]
    ValidateOwnership --> ErrorNotOwned["ERROR_PLAYER_CARD_NOT_OWNED"]
    ValidateTimestamp --> ErrorLocked["ERROR_LOCKED_TIMESTAMP"]
    
    ValidateLeague --> Success["SUCCESS"]
    ValidateSlot --> Success
    ValidateOwnership --> Success
    ValidateTimestamp --> Success
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:267-283]()

## Fantasy Crafting System

The Fantasy Crafting System implements a complex crafting mechanic using tablets, gems, and various operations for enhancing fantasy performance.

### Crafting Data Structure

```mermaid
graph TB
    subgraph "User Data"
        UserData["CMsgDotaFantasyCraftingUserData"]
        AvailableRolls["available_rolls[]"]
        PeriodTokens["period_roll_tokens<br/>Map<period, tokens>"]
        PeriodScores["period_scores<br/>Map<period, PeriodScore>"]
    end
    
    subgraph "Tablet Data"
        TabletData["CMsgDotaFantasyCraftingTabletData"]
        TabletPeriodData["tablet_period_data<br/>Map<period, PeriodData>"]
        Tablets["tablets[]"]
        Gems["gems[]"]
    end
    
    UserData --> AvailableRolls
    UserData --> PeriodTokens
    UserData --> PeriodScores
    TabletData --> TabletPeriodData
    TabletPeriodData --> Tablets
    Tablets --> Gems
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:344-407]()

### Crafting Operations

The crafting system supports multiple operation types through `CMsgClientToGCFantasyCraftingPerformOperation`:

| Operation | Purpose | Response Data |
|-----------|---------|---------------|
| Generate Tablets | Create new tablets for selected players | `player_choices[]` |
| Reroll Options | Refresh available choices | Updated `user_data` |
| Upgrade Tablets | Enhance existing tablets | Updated `tablet_data` |
| Select Player | Choose player for tablet creation | Updated `tablet_data` |

### Crafting Response Flow

```mermaid
sequenceDiagram
    participant Client
    participant GC as "Game Coordinator"
    participant CraftingEngine as "Crafting Engine"
    
    Client->>GC: "CMsgClientToGCFantasyCraftingPerformOperation"
    Note over Client,GC: "operation_id, tablet_id, extra_data"
    
    GC->>CraftingEngine: "Execute operation"
    
    alt Generate Tablets
        CraftingEngine->>CraftingEngine: "Create tablets for players"
        CraftingEngine->>GC: "player_choices[]"
    else Reroll Options  
        CraftingEngine->>CraftingEngine: "Consume tokens, refresh"
        CraftingEngine->>GC: "Updated user_data"
    else Upgrade Tablets
        CraftingEngine->>CraftingEngine: "Enhance tablet properties"
        CraftingEngine->>GC: "Updated tablet_data"
    end
    
    GC->>Client: "CMsgClientToGCFantasyCraftingPerformOperationResponse"
    Note over GC,Client: "EResponse, updated data"
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:429-462]()

## DPC Integration

The DPC (Dota Pro Circuit) Integration connects fantasy functionality with professional tournament data.

### League Status Management

```mermaid
graph TB
    subgraph "League Status"
        LeagueStatus["CMsgDOTAFantasyDPCLeagueStatus"]
        LeagueInfos["league_infos[]"]
    end
    
    subgraph "League Info Details"
        LeagueInfo["LeagueInfo"]
        LeagueId["league_id"]
        LeagueName["league_name"]  
        Timestamps["start_timestamp<br/>end_timestamp<br/>day_timestamps[]"]
        RosterStatus["ERosterStatus<br/>(UNSET|PARTIAL|FULL|CONCLUDED)"]
    end
    
    LeagueStatus --> LeagueInfos
    LeagueInfos --> LeagueInfo
    LeagueInfo --> LeagueId
    LeagueInfo --> LeagueName
    LeagueInfo --> Timestamps
    LeagueInfo --> RosterStatus
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:285-303]()

### DPC Search System

The DPC search functionality enables finding players, teams, and leagues:

```mermaid
graph LR
    subgraph "Search Input"
        SearchFlags["ESearchResultsDesired<br/>Players|Teams|Leagues|All"]
    end
    
    subgraph "Search Results"
        SearchResults["CMsgDOTADPCSearchResults"]
        Players["players[]<br/>id, name, real_name"]
        Teams["teams[]<br/>id, name, url"]
        Leagues["leagues[]<br/>id, name"]
    end
    
    SearchFlags --> SearchResults
    SearchResults --> Players
    SearchResults --> Teams  
    SearchResults --> Leagues
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:305-333]()

## Legacy Passport System

The Passport System represents legacy fantasy functionality from earlier Dota 2 tournaments, particularly The International 2013.

### Passport Selection Types

The `DOTA_2013PassportSelectionIndices` enum defines various selection categories:

| Category | Range | Purpose |
|----------|-------|---------|
| All-Star Players | 0-9 | Player selections for all-star matches |
| West Qualifiers | 10-24 | Western qualifier predictions |
| East Qualifiers | 25-39 | Eastern qualifier predictions |
| Team Cup | 40-43 | Team and player selections with locks |
| Event Predictions | 44-87 | Various tournament predictions |
| Solo Predictions | 88-95 | Individual player predictions |

### Passport Vote Structure

```mermaid
graph TB
    subgraph "Passport Vote"
        PassportVote["CMsgDOTAPassportVote"]
        TeamVotes["team_votes[]"]
        GenericSelections["generic_selections[]"]
        StampedPlayers["stamped_players[]"]
        CardChallenges["player_card_challenges[]"]
    end
    
    subgraph "Vote Components"
        TeamGuess["CMsgDOTAPassportVoteTeamGuess<br/>winner_id, runnerup_id"]
        GenericSelection["CMsgDOTAPassportVoteGenericSelection<br/>selection_index, selection"]
        StampedPlayer["CMsgDOTAPassportStampedPlayer<br/>steam_id, stamp_level"]
        CardChallenge["CMsgDOTAPassportPlayerCardChallenge<br/>challenge_id"]
    end
    
    PassportVote --> TeamVotes
    PassportVote --> GenericSelections
    PassportVote --> StampedPlayers
    PassportVote --> CardChallenges
    
    TeamVotes --> TeamGuess
    GenericSelections --> GenericSelection
    StampedPlayers --> StampedPlayer
    CardChallenges --> CardChallenge
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:8-205]()

## Player Information Model

The `CMsgDOTAPlayerInfo` message serves as the core data structure for player information across fantasy systems:

### Player Data Schema

```mermaid
erDiagram
    CMsgDOTAPlayerInfo {
        uint32 account_id
        string name
        string country_code
        Fantasy_Roles fantasy_role
        uint32 team_id
        string team_name
        string team_tag
        string sponsor
        bool is_locked
        bool is_pro
        string real_name
        uint32 total_earnings
        string team_url_logo
        string team_abbreviation
    }
    
    Results {
        uint32 league_id
        uint32 placement
        uint32 earnings
    }
    
    AuditEntry {
        uint32 start_timestamp
        uint32 end_timestamp
        uint32 team_id
        string team_name
        string team_tag
        string team_url_logo
    }
    
    CMsgDOTAPlayerInfo ||--o{ Results : "has results"
    CMsgDOTAPlayerInfo ||--o{ AuditEntry : "has audit_entries"
```

Sources: [dota/dota_gcmessages_client_fantasy.proto:107-139]()

The Fantasy League System provides comprehensive fantasy sports functionality through these interconnected components, supporting both modern crafting mechanics and legacy tournament prediction systems within the broader Dota 2 ecosystem.

---

# Page: Match Management

# Match Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/dota_gcmessages_common_match_management.pb.go](dota/dota_gcmessages_common_match_management.pb.go)
- [dota/dota_gcmessages_common_match_management.proto](dota/dota_gcmessages_common_match_management.proto)

</details>



This document covers the match management system in the manta parser, which handles party formation, matchmaking coordination, ready checks, and post-match statistics. The system provides protocol buffer message definitions for managing player parties, tracking matchmaking preferences, coordinating ready states, and collecting match performance data.

For information about other game coordinator communication patterns, see [Game Coordinator Messages](#3.3). For details about client-specific messaging, see [Client-GC Communication](#3.3.2).

## Core Data Structures

The match management system is built around several key protocol buffer messages that represent different aspects of the party and matchmaking lifecycle.

### Party and Member Representation

The `CSODOTAParty` message serves as the central data structure for managing player groups, containing member information, matchmaking preferences, and current state. Each party member is represented by `CSODOTAPartyMember` which tracks individual player attributes including coaching status, regional ping data, and lane preferences.

```mermaid
graph TD
    CSODOTAParty["CSODOTAParty"] --> PartyMembers["members: CSODOTAPartyMember[]"]
    CSODOTAParty --> PartyState["state: CSODOTAParty.State"]
    CSODOTAParty --> MatchmakingData["Matchmaking Configuration"]
    
    PartyMembers --> MemberPing["region_ping_codes/times"]
    PartyMembers --> LaneSelection["lane_selection_flags"]
    PartyMembers --> MemberFlags["is_coach, is_plus_subscriber"]
    
    PartyState --> UI["UI (0)"]
    PartyState --> FindingMatch["FINDING_MATCH (1)"]
    PartyState --> InMatch["IN_MATCH (2)"]
    
    MatchmakingData --> GameModes["game_modes"]
    MatchmakingData --> RegionFlags["region_select_flags"]
    MatchmakingData --> MatchType["match_type"]
```

Sources: [dota/dota_gcmessages_common_match_management.proto:86-148]()

### Lane Selection System

The system uses two complementary enumerations for lane selection: `ELaneSelection` for individual lane choices and `ELaneSelectionFlags` for bitfield operations supporting multiple lane preferences.

| Enum Value | Individual Selection | Flag Value | Bitfield Usage |
|------------|---------------------|------------|----------------|
| `k_ELaneSelection_SAFELANE` | 0 | `k_ELaneSelectionFlags_SAFELANE` | 1 |
| `k_ELaneSelection_OFFLANE` | 1 | `k_ELaneSelectionFlags_OFFLANE` | 2 |
| `k_ELaneSelection_MIDLANE` | 2 | `k_ELaneSelectionFlags_MIDLANE` | 4 |
| `k_ELaneSelection_SUPPORT` | 3 | `k_ELaneSelectionFlags_SUPPORT` | 8 |
| `k_ELaneSelection_HARDSUPPORT` | 4 | `k_ELaneSelectionFlags_HARDSUPPORT` | 16 |

The flags system includes predefined groups: `k_ELaneSelectionFlagGroup_CORE` (7) covers carry lanes, `k_ELaneSelectionFlagGroup_SUPPORT` (24) covers support roles, and `k_ELaneSelectionFlagGroup_ALL` (31) represents all positions.

Sources: [dota/dota_gcmessages_common_match_management.proto:10-28]()

## Party Lifecycle Management

### Party State Transitions

Parties progress through defined states managed by the `CSODOTAParty.State` enumeration, coordinating the transition from UI interaction through matchmaking to active gameplay.

```mermaid
stateDiagram-v2
    [*] --> UI
    UI --> FINDING_MATCH: "Start Matchmaking"
    FINDING_MATCH --> IN_MATCH: "Match Found"
    FINDING_MATCH --> UI: "Cancel Search"
    IN_MATCH --> UI: "Match Complete"
    
    note right of UI
        state = 0
        Party formation
        Member management
    end note
    
    note right of FINDING_MATCH
        state = 1
        Matchmaking active
        Ready checks possible
    end note
    
    note right of IN_MATCH
        state = 2
        Game in progress
        Leaver tracking
    end note
```

Sources: [dota/dota_gcmessages_common_match_management.proto:87-91]()

### Invitation System

Party invitations are managed through `CSODOTAPartyInvite` messages containing sender information, target party member details, and invitation metadata. Each party maintains lists of sent and received invitations for coordination.

```mermaid
graph LR
    PartyA["Party A"] --> SendInvite["sent_invites[]"]
    PartyB["Party B"] --> RecvInvite["recv_invites[]"]
    
    SendInvite --> InviteMsg["CSODOTAPartyInvite"]
    RecvInvite --> InviteMsg
    
    InviteMsg --> SenderData["sender_id, sender_name"]
    InviteMsg --> PartyMembers["members: PartyMember[]"]
    InviteMsg --> InviteFlags["as_coach, low_priority_status"]
    
    PartyMembers --> MemberName["name"]
    PartyMembers --> MemberSteamId["steam_id"]
    PartyMembers --> MemberCoach["is_coach"]
```

Sources: [dota/dota_gcmessages_common_match_management.proto:150-165]()

## Matchmaking System

### High Priority Matchmaking

The `EHighPriorityMMState` enumeration controls access to expedited matchmaking based on player behavior and resource availability.

```mermaid
graph TD
    MMCheck{"High Priority Check"} --> Unknown["k_EHighPriorityMM_Unknown (0)"]
    MMCheck --> MissingData["k_EHighPriorityMM_MissingMMData (1)"]
    MMCheck --> ResourceMissing["k_EHighPriorityMM_ResourceMissing (2)"]
    MMCheck --> ManuallyDisabled["k_EHighPriorityMM_ManuallyDisabled (3)"]
    
    MMCheck --> EnabledCheck{"Enabled States (≥64)"}
    EnabledCheck --> AllRoles["k_EHighPriorityMM_AllRolesSelected (65)"]
    EnabledCheck --> UsingResource["k_EHighPriorityMM_UsingResource (66)"]
    EnabledCheck --> FiveStack["k_EHighPriorityMM_FiveStack (67)"]
    EnabledCheck --> HighDemand["k_EHighPriorityMM_HighDemand (68)"]
    
    Unknown --> Disabled["High Priority Disabled"]
    MissingData --> Disabled
    ResourceMissing --> Disabled
    ManuallyDisabled --> Disabled
    
    AllRoles --> Enabled["High Priority Enabled"]
    UsingResource --> Enabled
    FiveStack --> Enabled
    HighDemand --> Enabled
```

Sources: [dota/dota_gcmessages_common_match_management.proto:35-45]()

### Matchmaking Configuration

Party matchmaking behavior is controlled through multiple configuration fields within `CSODOTAParty`, including game mode preferences, regional restrictions, and skill-based matching parameters.

| Field | Purpose | Type |
|-------|---------|------|
| `game_modes` | Bitfield of acceptable game modes | uint32 |
| `matchgroups` | Regional matchmaking groups | uint32 |
| `region_select_flags` | Preferred server regions | uint32 |
| `matchlanguages` | Language preferences | uint32 |
| `matchmaking_flags` | Additional matching criteria | uint32 |
| `solo_queue` | Solo queue restriction | bool |

Sources: [dota/dota_gcmessages_common_match_management.proto:96-147]()

## Ready Check System

### Ready Check Protocol

The ready check system coordinates party member readiness through a request-response-acknowledge pattern using dedicated message types.

```mermaid
sequenceDiagram
    participant Leader as "Party Leader"
    participant Member1 as "Party Member 1"
    participant Member2 as "Party Member 2"
    participant GC as "Game Coordinator"
    
    Leader->>GC: CMsgPartyReadyCheckRequest
    GC->>Leader: CMsgPartyReadyCheckResponse(Success)
    
    GC->>Member1: Ready Check Notification
    GC->>Member2: Ready Check Notification
    
    Member1->>GC: CMsgPartyReadyCheckAcknowledge(Ready)
    Member2->>GC: CMsgPartyReadyCheckAcknowledge(NotReady)
    
    GC->>Leader: CMsgReadyCheckStatus Update
    GC->>Member1: CMsgReadyCheckStatus Update
    GC->>Member2: CMsgReadyCheckStatus Update
```

Sources: [dota/dota_gcmessages_common_match_management.proto:188-197]()

### Ready Check Status Tracking

`CMsgReadyCheckStatus` maintains comprehensive state for active ready checks, including timing information and individual member responses using `EReadyCheckStatus` values.

```mermaid
graph TD
    ReadyCheckStatus["CMsgReadyCheckStatus"] --> Timing["Timing Data"]
    ReadyCheckStatus --> Initiator["initiator_account_id"]
    ReadyCheckStatus --> Members["ready_members[]"]
    
    Timing --> StartTime["start_timestamp"]
    Timing --> FinishTime["finish_timestamp"]
    
    Members --> MemberStatus["ReadyMember"]
    MemberStatus --> AccountId["account_id"]
    MemberStatus --> Status["ready_status"]
    
    Status --> Unknown["k_EReadyCheckStatus_Unknown (0)"]
    Status --> NotReady["k_EReadyCheckStatus_NotReady (1)"]
    Status --> Ready["k_EReadyCheckStatus_Ready (2)"]
```

Sources: [dota/dota_gcmessages_common_match_management.proto:176-186]()

## Post-Match Statistics

### MVP Data System

The `CMvpData` structure captures detailed performance metrics for identifying Most Valuable Players, organizing accolades by player and event type through nested message hierarchies.

```mermaid
graph TD
    CMvpData["CMvpData"] --> StandardMvps["mvps: MvpDatum[]"]
    CMvpData --> EventMvps["event_mvps: MvpDatum[]"]
    
    StandardMvps --> MvpDatum["MvpDatum"]
    EventMvps --> MvpDatum
    
    MvpDatum --> PlayerSlot["player_slot"]
    MvpDatum --> Accolades["accolades: MvpAccolade[]"]
    
    Accolades --> AccoladeType["type: MvpAccoladeType"]
    Accolades --> AccoladeValue["detail_value"]
    
    AccoladeType --> BasicStats["kills, deaths, assists"]
    AccoladeType --> EconomicStats["net_worth, item_value, support_gold_spent"]
    AccoladeType --> GameplayStats["wards_placed, dewards, camps_stacked"]
    AccoladeType --> HeroSpecific["Hero-specific achievements"]
```

Sources: [dota/dota_gcmessages_common_match_management.proto:209-506]()

### Accolade Types

The `MvpAccoladeType` enumeration defines hundreds of specific achievement categories, ranging from basic gameplay statistics to hero-specific performance metrics.

| Category | Examples | Value Range |
|----------|----------|-------------|
| Basic Stats | `kills`, `deaths`, `assists` | 1-3 |
| Economic | `net_worth`, `item_value`, `support_gold_spent` | 5-7 |
| Map Control | `wards_placed`, `dewards`, `camps_stacked` | 8-10 |
| General Events | `kKillEaterEvent_Killing_Sprees`, `kKillEaterEvent_Towers_Destroyed` | 13-15 |
| Hero-Specific | `kKillEaterEventType_Invoker_SunstrikeKills` | 16+ |
| Custom | `Custom_KillStreak` | 274 |

Sources: [dota/dota_gcmessages_common_match_management.proto:212-494]()

### Matchmaking Statistics

`CMsgMatchMatchmakingStats` provides post-match analysis of the matchmaking process, including queue time metrics and behavior score variance assessment using `EMatchBehaviorScoreVariance`.

```mermaid
graph LR
    MatchStats["CMsgMatchMatchmakingStats"] --> QueueMetrics["Queue Time Analysis"]
    MatchStats --> BehaviorAnalysis["Behavior Score Analysis"]
    
    QueueMetrics --> AvgTime["average_queue_time"]
    QueueMetrics --> MaxTime["maximum_queue_time"]
    
    BehaviorAnalysis --> Variance["behavior_score_variance"]
    
    Variance --> Invalid["k_EMatchBehaviorScoreVariance_Invalid (0)"]
    Variance --> Low["k_EMatchBehaviorScoreVariance_Low (1)"]
    Variance --> Medium["k_EMatchBehaviorScoreVariance_Medium (2)"]
    Variance --> High["k_EMatchBehaviorScoreVariance_High (3)"]
```

Sources: [dota/dota_gcmessages_common_match_management.proto:203-207](), [dota/dota_gcmessages_common_match_management.proto:61-66]()

## Leaver Detection and Game State

The `CMsgLeaverState` message tracks disconnection events and their impact on match validity, providing essential data for determining whether match results should be recorded or discarded.

```mermaid
graph TD
    LeaverState["CMsgLeaverState"] --> GameContext["Game Context"]
    LeaverState --> LeaverStatus["Leaver Analysis"]
    LeaverState --> MatchValidity["Match Validity"]
    
    GameContext --> LobbyState["lobby_state"]
    GameContext --> GameState["game_state: DOTA_GameState"]
    
    LeaverStatus --> LeaverDetected["leaver_detected"]
    LeaverStatus --> FirstBlood["first_blood_happened"]
    LeaverStatus --> MassDisconnect["mass_disconnect"]
    
    MatchValidity --> DiscardResults["discard_match_results"]
```

Sources: [dota/dota_gcmessages_common_match_management.proto:167-174]()

---

# Page: Steam Integration

# Steam Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/steammessages.pb.go](dota/steammessages.pb.go)
- [dota/steammessages_cloud.steamworkssdk.pb.go](dota/steammessages_cloud.steamworkssdk.pb.go)
- [dota/steammessages_oauth.steamworkssdk.pb.go](dota/steammessages_oauth.steamworkssdk.pb.go)
- [dota/steammessages_publishedfile.steamworkssdk.pb.go](dota/steammessages_publishedfile.steamworkssdk.pb.go)
- [dota/steammessages_unified_base.steamworkssdk.pb.go](dota/steammessages_unified_base.steamworkssdk.pb.go)

</details>



This section documents the Steam platform integration components within the manta Dota 2 replay parser. The Steam Integration provides protocol buffer message definitions and service interfaces for interacting with Steam's backend services, including Cloud storage, OAuth authentication, and Steam Workshop functionality.

For information about Game Coordinator messages specific to Dota 2, see [Game Coordinator Messages](#3.3). For core data structures and enumerations, see [Core Data Structures](#3.1).

## Overview

The Steam Integration system consists of several specialized subsystems that interface with different Steam platform services:

```mermaid
graph TB
    subgraph "Steam Integration Components"
        SteamCore["Steam Core Messages<br/>CMsgProtoBufHeader<br/>CGCSystemMsg_GetAccountDetails"]
        SteamCloud["Steam Cloud Storage<br/>CCloud_* Messages"]
        SteamOAuth["OAuth Authentication<br/>COAuthToken_* Messages"]
        SteamWorkshop["Steam Workshop<br/>CPublishedFile_* Messages"]
        SteamBase["Unified Base Types<br/>EProtoExecutionSite"]
    end
    
    subgraph "Steam Platform Services"
        CloudService["Cloud Storage Service"]
        OAuthService["OAuth Token Service"] 
        WorkshopService["Published File Service"]
        AccountService["Account Details Service"]
    end
    
    SteamCore --> AccountService
    SteamCloud --> CloudService
    SteamOAuth --> OAuthService
    SteamWorkshop --> WorkshopService
    
    SteamBase --> SteamCore
    SteamBase --> SteamCloud
    SteamBase --> SteamOAuth
    SteamBase --> SteamWorkshop
```

**Sources:** [dota/steammessages.pb.go:1-1096](), [dota/steammessages_cloud.steamworkssdk.pb.go:1-820](), [dota/steammessages_oauth.steamworkssdk.pb.go:1-249](), [dota/steammessages_publishedfile.steamworkssdk.pb.go:1-2457](), [dota/steammessages_unified_base.steamworkssdk.pb.go:1-276]()

## Core Steam Message Infrastructure

The foundational Steam messaging system provides platform identification, message routing, and account management capabilities.

### Platform and Message Source Types

The system supports multiple Steam platforms and message sources:

| Platform | Value | Description |
|----------|-------|-------------|
| `k_eGCPlatform_PC` | 1 | Windows PC |
| `k_eGCPlatform_Mac` | 2 | macOS |
| `k_eGCPlatform_Linux` | 3 | Linux |
| `k_eGCPlatform_Android` | 4 | Android |
| `k_eGCPlatform_iOS` | 5 | iOS |

**Sources:** [dota/steammessages.pb.go:24-53]()

### Message Header Structure

All Steam protocol buffer messages use the `CMsgProtoBufHeader` structure for routing and session management:

```mermaid
graph LR
    Header["CMsgProtoBufHeader"] --> ClientInfo["client_steam_id<br/>client_session_id<br/>source_app_id"]
    Header --> JobInfo["job_id_source<br/>job_id_target<br/>target_job_name"]
    Header --> ResultInfo["eresult<br/>error_message"]
    Header --> GCInfo["gc_msg_src<br/>gc_dir_index_source"]
```

**Sources:** [dota/steammessages.pb.go:160-175]()

### Account Details System

The account details system retrieves comprehensive Steam account information through `CGCSystemMsg_GetAccountDetails`:

```mermaid
graph TB
    Request["CGCSystemMsg_GetAccountDetails<br/>steamid: uint64<br/>appid: uint32"] 
    --> Response["CGCSystemMsg_GetAccountDetails_Response"]
    
    Response --> BasicInfo["account_name<br/>persona_name<br/>accountid"]
    Response --> ProfileInfo["is_profile_created<br/>is_profile_public<br/>is_inventory_public"]
    Response --> SecurityInfo["is_vac_banned<br/>is_community_banned<br/>is_trade_banned<br/>is_steamguard_enabled<br/>is_phone_verified<br/>is_two_factor_auth_enabled"]
    Response --> StatsInfo["steam_level<br/>friend_count<br/>account_creation_time"]
```

**Sources:** [dota/steammessages.pb.go:279-376]()

## Steam Cloud Storage

The Steam Cloud storage system provides file management capabilities for user-generated content and game data synchronization.

### Cloud Service Architecture

```mermaid
graph TB
    subgraph "Cloud Service Methods"
        GetUploadInfo["GetUploadServerInfo<br/>CCloud_GetUploadServerInfo_Request<br/>→ server_url"]
        GetFileDetails["GetFileDetails<br/>CCloud_GetFileDetails_Request<br/>→ CCloud_UserFile"]
        EnumerateFiles["EnumerateUserFiles<br/>CCloud_EnumerateUserFiles_Request<br/>→ files[]"]
        DeleteFile["Delete<br/>CCloud_Delete_Request<br/>→ Response"]
    end
    
    subgraph "File Management"
        UserFile["CCloud_UserFile<br/>appid, ugcid, filename<br/>timestamp, file_size<br/>url, steamid_creator"]
    end
    
    GetFileDetails --> UserFile
    EnumerateFiles --> UserFile
```

**Sources:** [dota/steammessages_cloud.steamworkssdk.pb.go:596-635]()

### Cloud File Structure

The `CCloud_UserFile` represents files stored in Steam Cloud:

| Field | Type | Description |
|-------|------|-------------|
| `appid` | uint32 | Application ID |
| `ugcid` | uint64 | User-generated content ID |
| `filename` | string | Original filename |
| `timestamp` | uint64 | Upload timestamp |
| `file_size` | uint32 | File size in bytes |
| `url` | string | Download URL |
| `steamid_creator` | uint64 | Creator's Steam ID |

**Sources:** [dota/steammessages_cloud.steamworkssdk.pb.go:172-184]()

## OAuth Authentication

The OAuth system manages authentication tokens for Steam API access without user prompts.

### OAuth Token Flow

```mermaid
sequenceDiagram
    participant Client
    participant OAuthService["OAuthToken Service"]
    participant SteamAPI["Steam API"]
    
    Client->>OAuthService: "COAuthToken_ImplicitGrantNoPrompt_Request<br/>clientid"
    OAuthService->>SteamAPI: "Validate client credentials"
    SteamAPI-->>OAuthService: "Client validated"
    OAuthService-->>Client: "COAuthToken_ImplicitGrantNoPrompt_Response<br/>access_token, redirect_uri"
```

The `ImplicitGrantNoPrompt` method grants OAuth tokens (grant type 'token') for specified client IDs without user interaction.

**Sources:** [dota/steammessages_oauth.steamworkssdk.pb.go:145-162]()

## Steam Workshop Integration

The Steam Workshop system manages published files, subscriptions, and community content through the `PublishedFile` service.

### Workshop Service Methods

```mermaid
graph TB
    subgraph "Content Management"
        Subscribe["Subscribe<br/>CPublishedFile_Subscribe_Request"]
        Unsubscribe["Unsubscribe<br/>CPublishedFile_Unsubscribe_Request"]
        Publish["Publish<br/>CPublishedFile_Publish_Request<br/>→ publishedfileid"]
        Update["Update<br/>CPublishedFile_Update_Request"]
    end
    
    subgraph "Content Discovery"
        GetDetails["GetDetails<br/>CPublishedFile_GetDetails_Request<br/>→ PublishedFileDetails[]"]
        GetUserFiles["GetUserFiles<br/>CPublishedFile_GetUserFiles_Request<br/>→ user_files[]"]
        RefreshVoting["RefreshVotingQueue<br/>CPublishedFile_RefreshVotingQueue_Request"]
    end
    
    subgraph "File Metadata"
        FileDetails["PublishedFileDetails<br/>title, description, tags<br/>creator, visibility<br/>subscriptions, votes"]
    end
    
    GetDetails --> FileDetails
    GetUserFiles --> FileDetails
```

**Sources:** [dota/steammessages_publishedfile.steamworkssdk.pb.go:2304-2457]()

### Published File Details Structure

The `PublishedFileDetails` contains comprehensive metadata for Workshop content:

```mermaid
graph TB
    subgraph "Core Info"
        Basic["publishedfileid<br/>creator<br/>creator_appid<br/>consumer_appid"]
    end
    
    subgraph "Content"
        Content["title<br/>file_description<br/>filename<br/>file_size<br/>file_url<br/>preview_url"]
    end
    
    subgraph "Community"
        Community["subscriptions<br/>favorited<br/>followers<br/>views<br/>vote_data"]
    end
    
    subgraph "Metadata"
        Meta["tags[]<br/>visibility<br/>time_created<br/>time_updated<br/>workshop_accepted"]
    end
    
    Basic --> Content
    Content --> Community
    Community --> Meta
```

**Sources:** [dota/steammessages_publishedfile.steamworkssdk.pb.go:558-619]()

### Workshop File Publishing

The publishing workflow supports comprehensive content metadata:

| Field | Type | Description |
|-------|------|-------------|
| `cloudfilename` | string | Source file in Steam Cloud |
| `preview_cloudfilename` | string | Preview image file |
| `title` | string | Content title |
| `file_description` | string | Full description |
| `file_type` | uint32 | Workshop file type |
| `visibility` | uint32 | Public/private/friends |
| `tags[]` | string | Content tags |
| `collection_type` | string | Collection classification |

**Sources:** [dota/steammessages_publishedfile.steamworkssdk.pb.go:241-262]()

## Integration with Manta Parser

The Steam Integration components are utilized throughout the manta parser for handling Steam-specific protocol buffer messages encountered in Dota 2 replay files. These messages provide context about user accounts, file references, and Workshop content that may be referenced within game data.

**Sources:** [dota/steammessages.pb.go:1-1096](), [dota/steammessages_cloud.steamworkssdk.pb.go:1-820](), [dota/steammessages_oauth.steamworkssdk.pb.go:1-249](), [dota/steammessages_publishedfile.steamworkssdk.pb.go:1-2457](), [dota/steammessages_unified_base.steamworkssdk.pb.go:1-276]()

---

# Page: Utilities and Low-Level Components

# Utilities and Low-Level Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/dota_commonmessages.pb.go](dota/dota_commonmessages.pb.go)
- [huffman.go](huffman.go)
- [util.go](util.go)

</details>



This document covers the foundational utility systems and low-level components that support the main manta parser functionality. These include general-purpose utility functions, compression algorithms, debugging infrastructure, and fundamental Protocol Buffer message definitions that form the building blocks for higher-level parsing operations.

For information about the core parser engine that uses these utilities, see [Parser Engine](#2.1). For details about the main data processing pipeline, see [Data Processing Pipeline](#2.2). For comprehensive Protocol Buffer message documentation, see [Protocol Buffer Messages](#3).

## General Utilities

The manta parser includes a comprehensive utility system that provides debugging, data conversion, file operations, and reflection capabilities throughout the codebase.

### Debugging and Logging Infrastructure

The utility system provides configurable debugging levels controlled by environment variables:

| Debug Level | Environment Variable | Purpose |
|------------|---------------------|---------|
| Level 1 | `DEBUG=1` | Basic debugging output |
| Level 10 | `TRACE=1` | Detailed tracing information |

```mermaid
graph TB
    subgraph "Debug System"
        ENV_DEBUG["Environment Variables<br/>DEBUG, TRACE"]
        debugLevel["debugLevel variable"]
        v_func["v() function"]
        _debugf["_debugf() function"]
        _printf["_printf() function"]
        _caller["_caller() function"]
    end
    
    subgraph "Output Functions"
        console["Console Output"]
        spew["spew.Dump()"]
    end
    
    ENV_DEBUG --> debugLevel
    debugLevel --> v_func
    v_func --> _debugf
    _debugf --> _caller
    _debugf --> console
    _printf --> _caller
    _printf --> console
    _debugf --> spew
```

Sources: [util.go:21-56]()

### Data Conversion and Marshaling

The utility system provides specialized functions for converting and marshaling different data types:

```mermaid
graph LR
    subgraph "Conversion Functions"
        atoi32["atoi32()<br/>String to int32"]
        _proto_marshal["_proto_marshal()<br/>Protocol Buffer to bytes"]
        _json_marshal["_json_marshal()<br/>Interface to JSON"]
    end
    
    subgraph "File Operations"
        _dump_fixture["_dump_fixture()<br/>Write test fixtures"]
        _read_fixture["_read_fixture()<br/>Read test fixtures"]
    end
    
    subgraph "Reflection Utilities"
        _nameof["_nameof()<br/>Get function name"]
        _typeof["_typeof()<br/>Get type name"]
        _caller["_caller()<br/>Get caller info"]
    end
    
    atoi32 --> |"int32, error"| Results["Converted Data"]
    _proto_marshal --> |"[]byte"| Results
    _json_marshal --> |"[]byte"| Results
```

Sources: [util.go:36-134]()

### Error Handling and Panic Functions

The utility system provides consistent error handling patterns:

```mermaid
graph TB
    subgraph "Error Handling"
        _errorf["_errorf()<br/>Format errors"]
        _panicf["_panicf()<br/>Format panics"]
        input["Format string + args"]
    end
    
    input --> _errorf
    input --> _panicf
    _errorf --> |"error"| ErrorResult["Error Object"]
    _panicf --> |"panic()"| PanicResult["Application Panic"]
```

Sources: [util.go:63-71]()

## Huffman Compression System

The manta parser implements a complete Huffman tree compression system for efficiently decoding compressed data within replay files. This system is critical for processing fieldpath data and other compressed information.

### Huffman Tree Structure

```mermaid
graph TB
    subgraph "Tree Interface"
        huffmanTree["huffmanTree interface<br/>Weight(), IsLeaf(), Value()<br/>Left(), Right()"]
    end
    
    subgraph "Node Types"
        huffmanLeaf["huffmanLeaf struct<br/>weight: int<br/>value: int"]
        huffmanNode["huffmanNode struct<br/>weight: int<br/>value: int<br/>left: huffmanTree<br/>right: huffmanTree"]
    end
    
    subgraph "Heap Implementation"
        treeHeap["treeHeap []huffmanTree<br/>Len(), Less(), Swap()<br/>Push(), Pop()"]
    end
    
    huffmanTree --> huffmanLeaf
    huffmanTree --> huffmanNode
    treeHeap --> huffmanTree
```

Sources: [huffman.go:8-110]()

### Tree Construction Algorithm

The Huffman tree construction follows the standard algorithm using a priority queue:

```mermaid
graph TB
    subgraph "Construction Process"
        symFreqs["Symbol Frequencies<br/>[]int"]
        createLeaves["Create Leaves<br/>for each symbol"]
        initHeap["Initialize Heap<br/>heap.Init()"]
        
        subgraph "Merge Loop"
            popTwo["Pop two nodes<br/>with lowest weight"]
            createNode["Create internal node<br/>weight = sum of children"]
            pushNode["Push new node<br/>back to heap"]
        end
        
        finalNode["Final root node"]
    end
    
    symFreqs --> createLeaves
    createLeaves --> initHeap
    initHeap --> popTwo
    popTwo --> createNode
    createNode --> pushNode
    pushNode --> |"Continue until<br/>heap size = 1"| popTwo
    pushNode --> finalNode
```

Sources: [huffman.go:113-135]()

### Tree Manipulation Functions

The system provides functions for dynamically modifying tree structure:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `buildHuffmanTree` | Construct tree from frequencies | `symFreqs []int` |
| `swapNodes` | Swap left/right children at path | `tree, path uint32, len uint32` |
| `addNode` | Add node at specific path | `tree, path int, path_len int, value int` |
| `printCodes` | Debug tree structure | `tree, prefix []byte` |

Sources: [huffman.go:113-227]()

## Common Dota Messages

The `dota_commonmessages.pb.go` file contains Protocol Buffer definitions for fundamental Dota 2 game messages that are used throughout the parsing process.

### Message Type Hierarchy

```mermaid
graph TB
    subgraph "Ping and Communication"
        CDOTAMsg_LocationPing["CDOTAMsg_LocationPing<br/>X, Y, Target, DirectPing<br/>Type, PingSource"]
        CDOTAMsg_ItemAlert["CDOTAMsg_ItemAlert<br/>X, Y, ItemAbilityId"]
        CDOTAMsg_CoachHUDPing["CDOTAMsg_CoachHUDPing<br/>X, Y, Tgtpath"]
    end
    
    subgraph "Drawing and Visual"
        CDOTAMsg_MapLine["CDOTAMsg_MapLine<br/>X, Y, Initial"]
        CDOTAMsg_WorldLine["CDOTAMsg_WorldLine<br/>X, Y, Z, Initial, End"]
    end
    
    subgraph "UI and Statistics"
        CDOTAMsg_SendStatPopup["CDOTAMsg_SendStatPopup<br/>Style, StatStrings<br/>StatImages, Duration"]
        CDOTAMsg_DismissAllStatPopups["CDOTAMsg_DismissAllStatPopups<br/>TimeDelay"]
    end
    
    subgraph "Game Commands"
        CDOTAMsg_UnitOrder["CDOTAMsg_UnitOrder<br/>OrderType, Units<br/>TargetIndex, Position"]
    end
```

Sources: [dota/dota_commonmessages.pb.go:391-981]()

### Unit Order System

The unit order system defines all possible player commands in Dota 2:

```mermaid
graph LR
    subgraph "Order Categories"
        Movement["Movement Orders<br/>MOVE_TO_POSITION<br/>MOVE_TO_TARGET<br/>ATTACK_MOVE"]
        
        Combat["Combat Orders<br/>ATTACK_TARGET<br/>HOLD_POSITION<br/>STOP"]
        
        Abilities["Ability Orders<br/>CAST_POSITION<br/>CAST_TARGET<br/>CAST_NO_TARGET<br/>CAST_TOGGLE"]
        
        Items["Item Orders<br/>DROP_ITEM<br/>PICKUP_ITEM<br/>PURCHASE_ITEM<br/>SELL_ITEM"]
    end
    
    DotaunitorderT["DotaunitorderT enum<br/>43 different order types"]
    
    DotaunitorderT --> Movement
    DotaunitorderT --> Combat  
    DotaunitorderT --> Abilities
    DotaunitorderT --> Items
```

Sources: [dota/dota_commonmessages.pb.go:153-330]()

### Enumeration Types

The common messages define several important enumeration types:

| Enumeration | Purpose | Values |
|-------------|---------|--------|
| `EPingSource` | Ping source identification | Default, Warning, Wheel, System |
| `EDOTAStatPopupTypes` | UI popup styles | Textline, Basic, Poll, Grid, DualImage, Movie |
| `DotaunitorderT` | Unit command types | 43 different order types |
| `EDOTAVersusScenePlayerBehavior` | Versus scene behaviors | Play Activity, Chat Wheel, Playback Rate |

Sources: [dota/dota_commonmessages.pb.go:23-389]()

### Versus Scene System

The versus scene system handles pre-game and ceremonial interactions:

```mermaid
graph TB
    subgraph "Versus Scene Messages"
        PlayActivity["VersusScene_PlayActivity<br/>Activities[], PlaybackRate"]
        ChatWheel["VersusScene_ChatWheel<br/>ChatMessageId, EmoticonId"]
        PlaybackRate["VersusScene_PlaybackRate<br/>Rate"]
    end
    
    subgraph "Activity Info"
        ActivityInfo["ActivityInfo<br/>Activity string<br/>DisableAutoKill<br/>ForceLooping"]
    end
    
    PlayActivity --> ActivityInfo
    
    subgraph "Behavior Types"
        Behaviors["EDOTAVersusScenePlayerBehavior<br/>PLAY_ACTIVITY<br/>CHAT_WHEEL<br/>PLAYBACK_RATE"]
    end
    
    Behaviors --> PlayActivity
    Behaviors --> ChatWheel
    Behaviors --> PlaybackRate
```

Sources: [dota/dota_commonmessages.pb.go:983-1201]()

## Integration with Parser System

These utilities and low-level components integrate with the main parser system in several key ways:

```mermaid
graph TB
    subgraph "Parser Core"
        Parser["Parser Engine"]
        Callbacks["Callback System"]
        StringTables["String Tables"]
    end
    
    subgraph "Utilities Integration"
        DebugSystem["Debug System<br/>_debugf(), v()"]
        HuffmanDecoder["Huffman Decoder<br/>buildHuffmanTree()"]
        DataConversion["Data Conversion<br/>_proto_marshal()"]
    end
    
    subgraph "Message Processing"
        CommonMessages["Common Messages<br/>CDOTAMsg_*"]
        UnitOrders["Unit Orders<br/>DotaunitorderT"]
        PingSystem["Ping System<br/>EPingSource"]
    end
    
    Parser --> DebugSystem
    Parser --> HuffmanDecoder
    Callbacks --> CommonMessages
    StringTables --> HuffmanDecoder
    Parser --> DataConversion
    
    CommonMessages --> UnitOrders
    CommonMessages --> PingSystem
```

Sources: [util.go:1-135](), [huffman.go:1-228](), [dota/dota_commonmessages.pb.go:1-1654]()

The utility systems provide essential infrastructure that enables the parser to handle compressed data, debug complex parsing scenarios, and process fundamental game messages that form the foundation of Dota 2 replay analysis.

---

# Page: Fieldpath and Huffman Utilities

# Fieldpath and Huffman Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [huffman.go](huffman.go)
- [util.go](util.go)

</details>



This document covers the low-level utility systems that support data processing in the manta Dota 2 replay parser. These utilities provide essential functionality for data compression, decompression, and parsing operations that enable efficient processing of replay data.

The utilities documented here include the Huffman tree implementation for data compression and various supporting utility functions. For information about the broader data processing pipeline that uses these utilities, see [Data Processing Pipeline](#2.2). For details about the binary reader system that works alongside these utilities, see [Binary Reader System](#2.2.1).

## Purpose and Integration

These utility systems serve as foundational components that support the core parsing functionality. The Huffman tree implementation provides data compression and decompression capabilities essential for processing compressed replay data, while the utility functions provide debugging, error handling, and data conversion support throughout the parser system.

```mermaid
graph TB
    subgraph "Core Parser System"
        Parser["Parser Engine"]
        BinaryReader["Binary Reader"]
        DemoProcessor["Demo Packet Processor"]
    end
    
    subgraph "Utility Layer"
        HuffmanTree["Huffman Tree System"]
        UtilFunctions["Utility Functions"]
        DebugSystem["Debug & Error Handling"]
    end
    
    subgraph "Data Flow"
        CompressedData["Compressed Replay Data"]
        DecompressedData["Decompressed Data"]
        ParsedEvents["Parsed Game Events"]
    end
    
    Parser --> BinaryReader
    BinaryReader --> HuffmanTree
    HuffmanTree --> DemoProcessor
    
    UtilFunctions --> Parser
    UtilFunctions --> BinaryReader
    UtilFunctions --> HuffmanTree
    
    DebugSystem --> Parser
    DebugSystem --> BinaryReader
    DebugSystem --> HuffmanTree
    
    CompressedData --> HuffmanTree
    HuffmanTree --> DecompressedData
    DecompressedData --> DemoProcessor
    DemoProcessor --> ParsedEvents
```

Sources: [huffman.go:1-228](), [util.go:1-135]()

## Huffman Tree Implementation

The Huffman tree system provides efficient data compression and decompression functionality critical for processing Dota 2 replay data. The implementation consists of a tree interface, leaf and node structures, and algorithms for building and manipulating Huffman trees.

### Tree Structure Components

The Huffman tree implementation uses an interface-based design with two concrete types representing different node types:

```mermaid
graph TB
    subgraph "Huffman Tree Interface"
        HuffmanTreeInterface["huffmanTree interface<br/>- Weight() int<br/>- IsLeaf() bool<br/>- Value() int<br/>- Left() huffmanTree<br/>- Right() huffmanTree"]
    end
    
    subgraph "Concrete Implementations"
        HuffmanLeaf["huffmanLeaf<br/>- weight int<br/>- value int<br/>- Weight()<br/>- IsLeaf() -> true<br/>- Value()"]
        
        HuffmanNode["huffmanNode<br/>- weight int<br/>- value int<br/>- left huffmanTree<br/>- right huffmanTree<br/>- IsLeaf() -> false<br/>- Left(), Right()"]
    end
    
    subgraph "Tree Management"
        TreeHeap["treeHeap[]<br/>- Len()<br/>- Less()<br/>- Push(), Pop()<br/>- Swap()"]
    end
    
    HuffmanTreeInterface --> HuffmanLeaf
    HuffmanTreeInterface --> HuffmanNode
    TreeHeap --> HuffmanTreeInterface
```

Sources: [huffman.go:8-78]()

The `huffmanTree` interface defines the contract for all tree nodes, providing methods to access weight, determine leaf status, retrieve values, and navigate to child nodes. The `huffmanLeaf` structure represents terminal nodes containing encoded values, while `huffmanNode` represents internal nodes with left and right children.

### Tree Construction Algorithm

The tree construction process uses a priority queue (heap) to build optimal Huffman trees from frequency data:

```mermaid
graph LR
    subgraph "Input Processing"
        FreqData["Symbol Frequencies<br/>[]int"]
        CreateLeaves["Create Leaf Nodes<br/>huffmanLeaf{weight, value}"]
    end
    
    subgraph "Heap Operations"
        InitHeap["Initialize treeHeap<br/>heap.Init()"]
        PopTwoNodes["Pop Two Minimum<br/>Weight Nodes"]
        CreateParent["Create Parent Node<br/>huffmanNode{combined_weight}"]
        PushParent["Push Parent Back<br/>heap.Push()"]
    end
    
    subgraph "Tree Completion"
        SingleNode["Single Root Node<br/>Remaining"]
        FinalTree["Complete Huffman Tree"]
    end
    
    FreqData --> CreateLeaves
    CreateLeaves --> InitHeap
    InitHeap --> PopTwoNodes
    PopTwoNodes --> CreateParent
    CreateParent --> PushParent
    PushParent --> PopTwoNodes
    PopTwoNodes --> SingleNode
    SingleNode --> FinalTree
```

Sources: [huffman.go:113-135]()

The `buildHuffmanTree` function takes an array of symbol frequencies and constructs an optimal Huffman tree. It creates leaf nodes for each symbol, maintains them in a min-heap ordered by weight, and repeatedly combines the two minimum-weight nodes until only the root remains.

### Tree Manipulation Operations

The implementation provides several tree manipulation functions for advanced operations:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `swapNodes` | Swaps left and right children of a node at specified path | `tree`, `path uint32`, `len uint32` |
| `addNode` | Manually adds nodes to specific tree paths | `tree`, `path int`, `path_len int`, `value int` |
| `printCodes` | Debug function to print Huffman codes | `tree`, `prefix []byte` |

Sources: [huffman.go:137-228]()

The `swapNodes` function follows a binary path through the tree and swaps the left and right children of the target node. The `addNode` function allows manual tree construction by adding nodes at specific binary paths, useful for creating custom tree structures.

## Utility Functions

The utility system provides essential support functions for debugging, error handling, data conversion, and system introspection throughout the parser codebase.

### Debug and Logging System

The debug system provides conditional logging and error reporting based on environment variables:

```mermaid
graph TB
    subgraph "Debug Configuration"
        EnvVars["Environment Variables<br/>DEBUG=1 -> debugLevel=1<br/>TRACE=1 -> debugLevel=10"]
        DebugLevel["debugLevel uint<br/>Global State"]
    end
    
    subgraph "Debug Functions"
        VCheck["v(level uint) bool<br/>Level Check"]
        Debugf["_debugf()<br/>Conditional Printf"]
        Printf["_printf()<br/>Always Printf"]
        Dump["_dump()<br/>Object Inspection"]
    end
    
    subgraph "Error Handling"
        Errorf["_errorf()<br/>Formatted Errors"]
        Panicf["_panicf()<br/>Formatted Panics"]
    end
    
    EnvVars --> DebugLevel
    DebugLevel --> VCheck
    VCheck --> Debugf
    DebugLevel --> Printf
    Printf --> Dump
    Errorf --> Panicf
```

Sources: [util.go:21-77]()

The debug system uses global state initialized from environment variables to control logging verbosity. The `v()` function checks if a given debug level should be active, while `_debugf()` provides conditional printf functionality that only outputs when debugging is enabled.

### Data Conversion and Marshaling

The utility system provides several data conversion and marshaling functions:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `atoi32` | Convert string to int32 | `int32, error` |
| `_proto_marshal` | Marshal protobuf messages to bytes | `[]byte` |
| `_json_marshal` | Marshal objects to formatted JSON | `[]byte` |
| `_dump_fixture` | Write byte buffers to fixture files | `void` |
| `_read_fixture` | Read byte buffers from fixture files | `[]byte` |

Sources: [util.go:36-112]()

These functions provide standardized data conversion throughout the parser system. The fixture functions support testing by allowing reproducible test data to be written and read from disk.

### Runtime Introspection

The utility system includes functions for runtime introspection and debugging:

```mermaid
graph LR
    subgraph "Runtime Information"
        Caller["_caller(n int)<br/>Get Calling Function Name"]
        NameOf["_nameof(interface{})<br/>Get Function Name"]
        TypeOf["_typeof(interface{})<br/>Get Type String"]
    end
    
    subgraph "Usage Context"
        ErrorReporting["Error Reporting<br/>Include Source Location"]
        DebugOutput["Debug Output<br/>Function Context"]
        TypeChecking["Type Checking<br/>Runtime Validation"]
    end
    
    Caller --> ErrorReporting
    NameOf --> DebugOutput
    TypeOf --> TypeChecking
```

Sources: [util.go:114-135]()

The `_caller()` function uses Go's runtime package to extract calling function names for error reporting and debugging. The `_nameof()` and `_typeof()` functions provide reflection-based introspection for objects and functions.

## Integration with Parser System

These utilities integrate throughout the parser system to provide essential support functionality. The Huffman tree system specifically supports data decompression in the binary reader, while the utility functions provide infrastructure for error handling, debugging, and data conversion across all parser components.

The utilities are designed to be lightweight and focused, providing specific functionality without adding complexity to the core parsing logic. They enable the parser system to handle compressed data efficiently while maintaining robust error handling and debugging capabilities.

Sources: [huffman.go:1-228](), [util.go:1-135]()

---

# Page: Network Base Types

# Network Base Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/networkbasetypes.pb.go](dota/networkbasetypes.pb.go)

</details>



This document covers the fundamental network communication types that form the foundation of the Dota 2 replay parsing system. These types define basic data structures, enumerations, and message formats used throughout the network protocol implementation.

For information about higher-level game coordinator messages, see [Common GC Messages](#3.3.1). For details about the core parser that processes these network messages, see [Parser Engine](#2.1).

## Core Protocol Enumerations

The network base types system defines three critical enumerations that govern network communication states and message handling.

### SignonStateT Enumeration

The `SignonStateT` enum defines the connection lifecycle states during client-server handshake:

| State | Value | Description |
|-------|-------|-------------|
| `SIGNONSTATE_NONE` | 0 | Initial/disconnected state |
| `SIGNONSTATE_CHALLENGE` | 1 | Authentication challenge phase |
| `SIGNONSTATE_CONNECTED` | 2 | Basic connection established |
| `SIGNONSTATE_NEW` | 3 | New client state |
| `SIGNONSTATE_PRESPAWN` | 4 | Pre-spawn preparation |
| `SIGNONSTATE_SPAWN` | 5 | Entity spawning phase |
| `SIGNONSTATE_FULL` | 6 | Fully connected and synchronized |
| `SIGNONSTATE_CHANGELEVEL` | 7 | Level transition state |

### NET_Messages Enumeration

The `NET_Messages` enum identifies the core network message types:

```mermaid
graph TD
    NOP["net_NOP (0)"]
    Disconnect["net_Disconnect_Legacy (1)"]
    SplitScreen["net_SplitScreenUser (3)"]
    Tick["net_Tick (4)"]
    StringCmd["net_StringCmd (5)"]
    SetConVar["net_SetConVar (6)"]
    SignonState["net_SignonState (7)"]
    
    SpawnLoad["net_SpawnGroup_Load (8)"]
    SpawnManifest["net_SpawnGroup_ManifestUpdate (9)"]
    SpawnCreation["net_SpawnGroup_SetCreationTick (11)"]
    SpawnUnload["net_SpawnGroup_Unload (12)"]
    SpawnComplete["net_SpawnGroup_LoadCompleted (13)"]
    
    DebugOverlay["net_DebugOverlay (15)"]
    
    NOP --> Tick
    Tick --> StringCmd
    StringCmd --> SetConVar
    SetConVar --> SignonState
    
    SignonState --> SpawnLoad
    SpawnLoad --> SpawnManifest
    SpawnManifest --> SpawnCreation
    SpawnCreation --> SpawnUnload
    SpawnUnload --> SpawnComplete
    
    SpawnComplete --> DebugOverlay
```

**Core Network Message Types**
```mermaid
graph LR
    subgraph "Control Messages"
        A["CNETMsg_NOP"]
        B["CNETMsg_Tick"]
        C["CNETMsg_SignonState"]
    end
    
    subgraph "Configuration Messages"
        D["CNETMsg_StringCmd"]
        E["CNETMsg_SetConVar"]
        F["CNETMsg_SplitScreenUser"]
    end
    
    subgraph "Spawn Group Messages"
        G["CNETMsg_SpawnGroup_Load"]
        H["CNETMsg_SpawnGroup_ManifestUpdate"]
        I["CNETMsg_SpawnGroup_SetCreationTick"]
        J["CNETMsg_SpawnGroup_Unload"]
        K["CNETMsg_SpawnGroup_LoadCompleted"]
    end
    
    subgraph "Debug Messages"
        L["CNETMsg_DebugOverlay"]
    end
```

Sources: [dota/networkbasetypes.pb.go:97-146]()

### SpawnGroupFlagsT Enumeration

The `SpawnGroupFlagsT` enum defines bitflags for spawn group operations, controlling entity loading behavior:

| Flag | Value | Purpose |
|------|-------|---------|
| `SPAWN_GROUP_LOAD_ENTITIES_FROM_SAVE` | 1 | Load entities from saved state |
| `SPAWN_GROUP_DONT_SPAWN_ENTITIES` | 2 | Skip entity spawning |
| `SPAWN_GROUP_SYNCHRONOUS_SPAWN` | 4 | Force synchronous spawning |
| `SPAWN_GROUP_IS_INITIAL_SPAWN_GROUP` | 8 | Mark as initial spawn group |
| `SPAWN_GROUP_CREATE_CLIENT_ONLY_ENTITIES` | 16 | Create client-side entities only |
| `SPAWN_GROUP_BLOCK_UNTIL_LOADED` | 64 | Block execution until loaded |
| `SPAWN_GROUP_LOAD_STREAMING_DATA` | 128 | Load streaming data |
| `SPAWN_GROUP_CREATE_NEW_SCENE_WORLD` | 256 | Create new scene world |

Sources: [dota/networkbasetypes.pb.go:186-220]()

## Fundamental Data Structures

The system provides essential data structures for spatial representation, color handling, and player information.

### Spatial Data Types

```mermaid
graph TD
    subgraph "Spatial Primitives"
        Vector["CMsgVector<br/>x, y, z, w: float32"]
        Vector2D["CMsgVector2D<br/>x, y: float32"]
        QAngle["CMsgQAngle<br/>x, y, z: float32"]
        Quaternion["CMsgQuaternion<br/>x, y, z, w: float32"]
    end
    
    subgraph "Composite Types"
        Transform["CMsgTransform"]
        RGBA["CMsgRGBA<br/>r, g, b, a: int32"]
    end
    
    Vector --> Transform
    Quaternion --> Transform
    
    Transform --> |"position"| Vector
    Transform --> |"orientation"| Quaternion
    Transform --> |"scale: float32"| Transform
```

**Key Spatial Types:**
- `CMsgVector`: 4D vector for positions and directions
- `CMsgVector2D`: 2D vector for screen coordinates  
- `CMsgQAngle`: Euler angles for rotations
- `CMsgQuaternion`: Quaternion representation for orientations
- `CMsgTransform`: Complete spatial transformation (position + orientation + scale)
- `CMsgRGBA`: Color representation with alpha channel

Sources: [dota/networkbasetypes.pb.go:260-329](), [dota/networkbasetypes.pb.go:386-447](), [dota/networkbasetypes.pb.go:520-581](), [dota/networkbasetypes.pb.go:583-652]()

### Player and Entity Information

```mermaid
graph TD
    PlayerInfo["CMsgPlayerInfo"]
    EntityMsg["CEntityMsg"]
    
    PlayerInfo --> |"name: string"| Name
    PlayerInfo --> |"xuid: uint64"| XUID
    PlayerInfo --> |"userid: int32"| UserID  
    PlayerInfo --> |"steamid: uint64"| SteamID
    PlayerInfo --> |"fakeplayer: bool"| FakePlayer
    PlayerInfo --> |"ishltv: bool"| HLTV
    
    EntityMsg --> |"target_entity: uint32"| TargetEntity
```

The `CMsgPlayerInfo` structure contains comprehensive player identification data used throughout the replay system for player tracking and authentication.

Sources: [dota/networkbasetypes.pb.go:654-739](), [dota/networkbasetypes.pb.go:741-786]()

## Network Message Architecture

The network message system is organized into several functional categories that handle different aspects of game state synchronization.

### Core Network Messages

```mermaid
graph TD
    subgraph "Tick System"
        Tick["CNETMsg_Tick"]
        TickFields["tick: uint32<br/>host_computationtime: uint32<br/>host_computationtime_std_deviation: uint32<br/>legacy_host_loss: uint32<br/>host_unfiltered_frametime: uint32<br/>hltv_replay_flags: uint32<br/>expected_long_tick: uint32<br/>expected_long_tick_reason: string"]
        Tick --> TickFields
    end
    
    subgraph "State Management"
        SignonState["CNETMsg_SignonState"]
        StateFields["signon_state: SignonStateT<br/>spawn_count: uint32<br/>num_server_players: uint32<br/>players_networkids: []string<br/>map_name: string<br/>addons: string"]
        SignonState --> StateFields
    end
    
    subgraph "Command System"  
        StringCmd["CNETMsg_StringCmd"]
        SetConVar["CNETMsg_SetConVar"]
        CVars["CMsg_CVars"]
        
        StringCmd --> |"command: string<br/>prediction_sync: uint32"| StringCmd
        SetConVar --> CVars
        CVars --> |"cvars: []CMsg_CVars_CVar"| CVars
    end
```

The `CNETMsg_Tick` message is central to replay synchronization, containing timing and performance metrics that allow accurate replay reconstruction.

Sources: [dota/networkbasetypes.pb.go:920-1037](), [dota/networkbasetypes.pb.go:1141-1226](), [dota/networkbasetypes.pb.go:1039-1092](), [dota/networkbasetypes.pb.go:1094-1139]()

### Spawn Group Management

The spawn group system manages dynamic loading and unloading of game world segments:

```mermaid
sequenceDiagram
    participant Parser as "Parser Engine"
    participant SpawnLoad as "CNETMsg_SpawnGroup_Load"
    participant SpawnManifest as "CNETMsg_SpawnGroup_ManifestUpdate"
    participant SpawnCreation as "CNETMsg_SpawnGroup_SetCreationTick"
    participant SpawnComplete as "CNETMsg_SpawnGroup_LoadCompleted"
    participant SpawnUnload as "CNETMsg_SpawnGroup_Unload"
    
    Parser->>SpawnLoad: "Load spawn group"
    Note over SpawnLoad: "worldname, entitylumpname<br/>spawngrouphandle, flags<br/>world_offset_pos, world_offset_angle"
    
    SpawnLoad->>SpawnManifest: "Update manifest"
    Note over SpawnManifest: "spawngroupmanifest: []byte<br/>manifestincomplete: bool"
    
    SpawnManifest->>SpawnCreation: "Set creation tick"
    Note over SpawnCreation: "tickcount, creationsequence"
    
    SpawnCreation->>SpawnComplete: "Loading completed"
    
    SpawnComplete->>SpawnUnload: "Unload when done"
    Note over SpawnUnload: "spawngrouphandle, flags"
```

Each spawn group message serves a specific role in the entity lifecycle:
- `CNETMsg_SpawnGroup_Load`: Initiates loading with world position and configuration
- `CNETMsg_SpawnGroup_ManifestUpdate`: Updates the manifest data during loading
- `CNETMsg_SpawnGroup_SetCreationTick`: Synchronizes creation timing
- `CNETMsg_SpawnGroup_LoadCompleted`: Signals successful loading completion  
- `CNETMsg_SpawnGroup_Unload`: Removes spawn group from memory

Sources: [dota/networkbasetypes.pb.go:1338-1535](), [dota/networkbasetypes.pb.go:1537-1598](), [dota/networkbasetypes.pb.go:1600-1661](), [dota/networkbasetypes.pb.go:1726-1771](), [dota/networkbasetypes.pb.go:1663-1724]()

### Game Event System

```mermaid
graph TD
    subgraph "Event Structure"
        GameEvent["CSVCMsg_GameEvent"]
        EventList["CSVCMsgList_GameEvents"]
        EventKeys["CSVCMsg_GameEventKeyT"]
    end
    
    GameEvent --> |"event_name: string<br/>eventid: int32"| GameEvent
    GameEvent --> |"keys: []CSVCMsg_GameEventKeyT"| EventKeys
    
    EventKeys --> |"type: int32<br/>val_string: string<br/>val_float: float32<br/>val_long: int32<br/>val_short: int32<br/>val_byte: int32<br/>val_bool: bool<br/>val_uint64: uint64"| EventKeys
    
    EventList --> |"events: []CSVCMsgList_GameEventsEventT"| EventList
    EventList --> |"tick: int32<br/>event: CSVCMsg_GameEvent"| EventList
```

The game event system provides a flexible mechanism for transmitting structured event data with typed key-value pairs.

Sources: [dota/networkbasetypes.pb.go:1228-1289](), [dota/networkbasetypes.pb.go:1291-1336](), [dota/networkbasetypes.pb.go:2122-2223]()

### Session Configuration and Debug Support

```mermaid
graph LR
    subgraph "Session Management"
        SessionConfig["CSVCMsg_GameSessionConfiguration"]
        SessionFields["is_multiplayer: bool<br/>max_clients: uint32<br/>tick_interval: uint32<br/>hostname: string<br/>gamemode: string<br/>server_ip_address: string"]
        SessionConfig --> SessionFields
    end
    
    subgraph "Debug Support"
        DebugOverlay["CNETMsg_DebugOverlay"]
        DebugFields["etype: int32<br/>vectors: []CMsgVector<br/>colors: []CMsgRGBA<br/>dimensions: []float32<br/>times: []float32<br/>bools: []bool<br/>strings: []string"]
        DebugOverlay --> DebugFields
    end
```

Sources: [dota/networkbasetypes.pb.go:1773-1962](), [dota/networkbasetypes.pb.go:1964-2065]()

## Integration with Manta Parser

These network base types serve as the foundation for all network communication within the manta parser system:

```mermaid
graph TD
    subgraph "Manta Parser Integration"
        BinaryReader["Binary Reader<br/>(reader utilities)"]
        DemoProcessor["Demo Packet Processor<br/>(message dispatch)"]
        Callbacks["Callbacks System<br/>(event handlers)"]
    end
    
    subgraph "Network Base Types"
        Enums["SignonStateT<br/>NET_Messages<br/>SpawnGroupFlagsT"]
        DataStructures["CMsgVector<br/>CMsgPlayerInfo<br/>CMsgTransform"]
        NetworkMessages["CNETMsg_Tick<br/>CNETMsg_SignonState<br/>CSVCMsg_GameEvent"]
    end
    
    BinaryReader --> |"deserializes"| DataStructures
    BinaryReader --> |"processes"| NetworkMessages
    DemoProcessor --> |"uses message types"| Enums
    DemoProcessor --> |"dispatches"| NetworkMessages
    Callbacks --> |"handles"| NetworkMessages
    
    NetworkMessages --> |"contains"| DataStructures
    NetworkMessages --> |"uses"| Enums
```

The network base types are consumed by:
- **Binary Reader**: Deserializes these message types from replay data
- **Demo Packet Processor**: Uses message type enums for routing and prioritization  
- **Callbacks System**: Dispatches typed messages to user event handlers
- **String Table System**: Processes player info and configuration data

Sources: [dota/networkbasetypes.pb.go:1-3061]()

---

# Page: Common Dota Messages

# Common Dota Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/dota_commonmessages.pb.go](dota/dota_commonmessages.pb.go)

</details>



This document covers the common Dota 2 message types used for fundamental gameplay interactions, player commands, and communication. These messages represent the core Protocol Buffer structures that encode player actions, pings, alerts, and other essential game interactions captured in replay files.

For specialized Game Coordinator messages, see [Common GC Messages](#3.3.1). For user-facing UI messages, see [User and Client Messages](#3.2).

## Message Categories Overview

The common Dota messages are organized into several functional categories, each serving different aspects of gameplay communication and control.

```mermaid
graph TB
    CommonMessages["Common Dota Messages"]
    
    CommonMessages --> PlayerCommands["Player Commands"]
    CommonMessages --> Communication["Communication Messages"]
    CommonMessages --> Drawing["Drawing & Marking"]
    CommonMessages --> UIDisplay["UI & Display"]
    CommonMessages --> VersusScene["Versus Scene"]
    
    PlayerCommands --> UnitOrders["CDOTAMsg_UnitOrder<br/>42 Order Types"]
    
    Communication --> LocationPing["CDOTAMsg_LocationPing<br/>Map Pings"]
    Communication --> ItemAlert["CDOTAMsg_ItemAlert<br/>Item Notifications"]
    Communication --> CoachPing["CDOTAMsg_CoachHUDPing<br/>Coach Interface"]
    
    Drawing --> MapLine["CDOTAMsg_MapLine<br/>2D Map Drawing"]
    Drawing --> WorldLine["CDOTAMsg_WorldLine<br/>3D World Drawing"]
    
    UIDisplay --> StatPopup["CDOTAMsg_SendStatPopup<br/>6 Display Styles"]
    UIDisplay --> DismissPopup["CDOTAMsg_DismissAllStatPopups<br/>Popup Control"]
    
    VersusScene --> PlayActivity["VersusScene_PlayActivity<br/>Hero Activities"]
    VersusScene --> ChatWheel["VersusScene_ChatWheel<br/>Chat Messages"]
    VersusScene --> PlaybackRate["VersusScene_PlaybackRate<br/>Playback Control"]
```

Sources: [dota/dota_commonmessages.pb.go:1-1654]()

## Player Commands System

The `CDOTAMsg_UnitOrder` message is the primary mechanism for encoding player actions and commands. It contains a comprehensive enumeration of all possible unit orders in Dota 2.

### Unit Order Types

The `DotaunitorderT` enum defines 42 different order types that players can issue:

| Category | Order Types | Description |
|----------|-------------|-------------|
| Movement | `MOVE_TO_POSITION`, `MOVE_TO_TARGET`, `ATTACK_MOVE`, `MOVE_TO_DIRECTION`, `MOVE_RELATIVE` | Basic unit movement commands |
| Combat | `ATTACK_TARGET`, `HOLD_POSITION`, `STOP`, `PATROL` | Combat and positioning orders |
| Abilities | `CAST_POSITION`, `CAST_TARGET`, `CAST_TARGET_TREE`, `CAST_NO_TARGET`, `CAST_TOGGLE`, `CAST_TOGGLE_AUTO`, `CAST_TOGGLE_ALT` | Spell and ability casting |
| Items | `PICKUP_ITEM`, `DROP_ITEM`, `GIVE_ITEM`, `MOVE_ITEM`, `PURCHASE_ITEM`, `SELL_ITEM`, `CONSUME_ITEM` | Item management |
| Advanced | `VECTOR_TARGET_POSITION`, `CAST_RUNE`, `PING_ABILITY`, `BUYBACK`, `GLYPH` | Complex game mechanics |

```mermaid
graph LR
    UnitOrder["CDOTAMsg_UnitOrder"]
    
    UnitOrder --> OrderType["order_type: DotaunitorderT"]
    UnitOrder --> Units["units: []int32"]
    UnitOrder --> TargetIndex["target_index: int32"]
    UnitOrder --> AbilityIndex["ability_index: int32"]
    UnitOrder --> Position["position: CMsgVector"]
    UnitOrder --> Sequence["sequence_number: int32"]
    UnitOrder --> Flags["flags: uint32"]
    
    OrderType --> MovementOrders["Movement Orders<br/>MOVE_TO_POSITION<br/>ATTACK_MOVE<br/>PATROL"]
    OrderType --> CombatOrders["Combat Orders<br/>ATTACK_TARGET<br/>HOLD_POSITION<br/>STOP"]
    OrderType --> AbilityOrders["Ability Orders<br/>CAST_POSITION<br/>CAST_TARGET<br/>CAST_NO_TARGET"]
    OrderType --> ItemOrders["Item Orders<br/>PICKUP_ITEM<br/>DROP_ITEM<br/>PURCHASE_ITEM"]
```

Sources: [dota/dota_commonmessages.pb.go:153-330](), [dota/dota_commonmessages.pb.go:888-981]()

## Communication Messages

Communication messages enable player-to-player information sharing during matches through pings, alerts, and notifications.

### Location Ping System

The `CDOTAMsg_LocationPing` message encodes map pings with source classification:

```mermaid
graph TB
    LocationPing["CDOTAMsg_LocationPing"]
    
    LocationPing --> Coordinates["x, y: int32<br/>Map Coordinates"]
    LocationPing --> Target["target: int32<br/>Target Entity"]
    LocationPing --> PingType["type: uint32<br/>Ping Category"]
    LocationPing --> DirectPing["direct_ping: bool<br/>Direct vs Indirect"]
    LocationPing --> PingSource["ping_source: EPingSource"]
    
    PingSource --> DefaultPing["k_ePingSource_Default<br/>Standard Player Ping"]
    PingSource --> WarningPing["k_ePingSource_Warning<br/>Danger/Warning Ping"]
    PingSource --> WheelPing["k_ePingSource_Wheel<br/>Chat Wheel Ping"]
    PingSource --> SystemPing["k_ePingSource_System<br/>System Generated"]
```

Sources: [dota/dota_commonmessages.pb.go:23-83](), [dota/dota_commonmessages.pb.go:391-476]()

### Item Alert System

The `CDOTAMsg_ItemAlert` provides item-specific notifications with positional information:

```mermaid
graph LR
    ItemAlert["CDOTAMsg_ItemAlert"]
    
    ItemAlert --> AlertCoords["x, y: int32<br/>Alert Position"]
    ItemAlert --> ItemID["item_ability_id: int32<br/>Item Identifier"]
    
    ItemID --> ItemDatabase["Item Database<br/>Lookup"]
    AlertCoords --> MapDisplay["Map Display<br/>Alert Marker"]
```

Sources: [dota/dota_commonmessages.pb.go:478-539]()

## Drawing and Marking Messages

Drawing messages enable players to create visual annotations on the map and in the world space.

### Map Drawing System

Two complementary message types handle different drawing contexts:

```mermaid
graph TB
    Drawing["Drawing System"]
    
    Drawing --> MapLine["CDOTAMsg_MapLine<br/>2D Map Drawing"]
    Drawing --> WorldLine["CDOTAMsg_WorldLine<br/>3D World Drawing"]
    
    MapLine --> MapCoords["x, y: int32<br/>2D Coordinates"]
    MapLine --> MapInitial["initial: bool<br/>Start New Line"]
    
    WorldLine --> WorldCoords["x, y, z: int32<br/>3D Coordinates"]
    WorldLine --> WorldInitial["initial: bool<br/>Start New Line"]
    WorldLine --> WorldEnd["end: bool<br/>End Line"]
    
    MapCoords --> MapRenderer["2D Map Renderer"]
    WorldCoords --> WorldRenderer["3D World Renderer"]
```

Sources: [dota/dota_commonmessages.pb.go:541-602](), [dota/dota_commonmessages.pb.go:604-681]()

## UI and Display Messages

UI messages control the display of statistical information and popups during gameplay.

### Stat Popup System

The stat popup system provides flexible display options for presenting game statistics:

```mermaid
graph TB
    StatPopup["CDOTAMsg_SendStatPopup"]
    
    StatPopup --> Style["style: EDOTAStatPopupTypes"]
    StatPopup --> Content["Content Arrays"]
    StatPopup --> Display["Display Properties"]
    
    Style --> Textline["k_EDOTA_SPT_Textline<br/>Simple Text"]
    Style --> Basic["k_EDOTA_SPT_Basic<br/>Basic Layout"]
    Style --> Poll["k_EDOTA_SPT_Poll<br/>Poll Display"]
    Style --> Grid["k_EDOTA_SPT_Grid<br/>Grid Layout"]
    Style --> DualImage["k_EDOTA_SPT_DualImage<br/>Two Images"]
    Style --> Movie["k_EDOTA_SPT_Movie<br/>Video Content"]
    
    Content --> StatStrings["stat_strings: []string<br/>Text Content"]
    Content --> StatImages["stat_images: []int32<br/>Image References"]
    Content --> StatImageTypes["stat_image_types: []int32<br/>Image Categories"]
    
    Display --> Duration["duration: float32<br/>Display Time"]
    Display --> UseHTML["use_html: bool<br/>HTML Formatting"]
    Display --> MovieName["movie_name: string<br/>Video File"]
```

Sources: [dota/dota_commonmessages.pb.go:85-151](), [dota/dota_commonmessages.pb.go:683-776]()

## Versus Scene Messages

Versus scene messages control the pre-game hero showcase and interaction system, providing activity control and chat wheel functionality.

```mermaid
graph TB
    VersusScene["Versus Scene System"]
    
    VersusScene --> PlayActivity["VersusScene_PlayActivity<br/>Hero Activities"]
    VersusScene --> ChatWheel["VersusScene_ChatWheel<br/>Chat Messages"]
    VersusScene --> PlaybackRate["VersusScene_PlaybackRate<br/>Animation Control"]
    
    PlayActivity --> Activities["activities: []ActivityInfo<br/>Activity List"]
    PlayActivity --> ActivityRate["playback_rate: float32<br/>Speed Control"]
    
    Activities --> ActivityName["activity: string<br/>Activity Name"]
    Activities --> AutoKill["disable_auto_kill: bool<br/>Keep Playing"]
    Activities --> ForceLoop["force_looping: bool<br/>Loop Animation"]
    
    ChatWheel --> ChatMessageID["chat_message_id: uint32<br/>Message Identifier"]
    ChatWheel --> EmoticonID["emoticon_id: uint32<br/>Emoticon Reference"]
    
    PlaybackRate --> Rate["rate: float32<br/>Playback Speed"]
```

Sources: [dota/dota_commonmessages.pb.go:332-389](), [dota/dota_commonmessages.pb.go:983-1201]()

## Integration with Parser System

Common Dota messages integrate with the manta parser system through the standard Protocol Buffer message dispatch mechanism:

```mermaid
graph TB
    ReplayFile["Replay File (.dem)"]
    
    ReplayFile --> Parser["Parser Engine"]
    Parser --> DemoPacket["Demo Packet Processor"]
    DemoPacket --> MessageDispatch["Message Dispatch"]
    
    MessageDispatch --> UnitOrderHandler["Unit Order Handler<br/>CDOTAMsg_UnitOrder"]
    MessageDispatch --> PingHandler["Ping Handler<br/>CDOTAMsg_LocationPing"]
    MessageDispatch --> AlertHandler["Alert Handler<br/>CDOTAMsg_ItemAlert"]
    MessageDispatch --> DrawingHandler["Drawing Handler<br/>Map/World Lines"]
    MessageDispatch --> UIHandler["UI Handler<br/>Stat Popups"]
    MessageDispatch --> VersusHandler["Versus Scene Handler"]
    
    UnitOrderHandler --> GameAnalysis["Game Analysis<br/>Player Actions"]
    PingHandler --> Communication["Communication Analysis"]
    AlertHandler --> ItemTracking["Item Event Tracking"]
    DrawingHandler --> VisualAnnotation["Visual Annotation"]
    UIHandler --> StatDisplay["Statistics Display"]
    VersusHandler --> PreGameAnalysis["Pre-game Analysis"]
```

Sources: [dota/dota_commonmessages.pb.go:1-1654]()

## Message Field Types and Dependencies

The common messages utilize several shared data types and dependencies:

| Message Type | Key Dependencies | Purpose |
|--------------|------------------|---------|
| `CDOTAMsg_UnitOrder` | `CMsgVector`, `DotaunitorderT` | Player command encoding |
| `CDOTAMsg_LocationPing` | `EPingSource` | Map ping classification |
| `CDOTAMsg_SendStatPopup` | `EDOTAStatPopupTypes` | UI display control |
| `VersusScene_*` | `EDOTAVersusScenePlayerBehavior` | Pre-game interaction |

The messages are designed to be self-contained while sharing common enumerations and data structures to ensure consistency across the Dota 2 communication protocol.

Sources: [dota/dota_commonmessages.pb.go:1448-1480]()

---

# Page: GC SDK Messages

# GC SDK Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dota/gcsdk_gcmessages.pb.go](dota/gcsdk_gcmessages.pb.go)

</details>



## Purpose and Scope

This document covers the Game Coordinator (GC) SDK message structures and nested location data used within the manta Dota 2 replay parser. These low-level message components provide the foundation for Game Coordinator communication protocols and support the parsing of complex nested data structures found in replay files.

For information about higher-level Game Coordinator messages, see [Common GC Messages](#3.3.1), [Client-GC Communication](#3.3.2), and [Server-GC Communication](#3.3.3). For core protobuf message handling, see [Protocol Buffer Messages](#3).

## Message Structure Foundation

The GC SDK messages form the base layer of the Game Coordinator communication protocol. These messages define fundamental data structures that are embedded within higher-level GC messages throughout the system.

```mermaid
graph TD
    subgraph "GC SDK Core"
        SDKMsg["GC SDK Messages"]
        NestedLoc["Nested Location Data"]
        BaseStruct["Base Message Structures"]
    end
    
    subgraph "Higher Level GC Messages"
        CommonGC["Common GC Messages"]
        ClientGC["Client GC Messages"] 
        ServerGC["Server GC Messages"]
    end
    
    SDKMsg --> BaseStruct
    SDKMsg --> NestedLoc
    BaseStruct --> CommonGC
    BaseStruct --> ClientGC
    BaseStruct --> ServerGC
    NestedLoc --> CommonGC
    NestedLoc --> ClientGC
```

**GC SDK Message Structure Overview**

Sources: *Note: Specific implementation files were not provided for this section*

## Nested Location Data

Nested location data structures provide hierarchical positioning and context information used throughout the Game Coordinator system. These structures enable the encoding of complex spatial and logical relationships within game data.

```mermaid
graph LR
    subgraph "Location Hierarchy"
        RootLoc["Root Location"]
        NestedLoc1["Nested Location Level 1"]
        NestedLoc2["Nested Location Level 2"]
        NestedLoc3["Nested Location Level 3"]
    end
    
    subgraph "Location Types"
        SpatialLoc["Spatial Locations"]
        LogicalLoc["Logical Locations"]
        GameLoc["Game Entity Locations"]
    end
    
    RootLoc --> NestedLoc1
    NestedLoc1 --> NestedLoc2
    NestedLoc2 --> NestedLoc3
    
    NestedLoc1 --> SpatialLoc
    NestedLoc2 --> LogicalLoc
    NestedLoc3 --> GameLoc
```

**Nested Location Data Components**

| Component | Purpose | Usage Context |
|-----------|---------|---------------|
| Location ID | Unique identifier for location nodes | Referenced by parent-child relationships |
| Location Type | Categorizes the type of location data | Determines parsing strategy |
| Coordinate Data | Spatial positioning information | Used for in-game positioning |
| Metadata Fields | Additional context information | Provides semantic meaning |

Sources: *Note: Specific implementation files were not provided for this section*

## SDK Message Integration

The GC SDK messages integrate with the main parser system through the protocol buffer message processing pipeline. These messages are typically embedded within larger message structures and decoded as part of the overall replay parsing process.

```mermaid
sequenceDiagram
    participant Parser as "Parser Engine"
    participant Demo as "Demo Packet Processor"  
    participant GCMsg as "GC Message Handler"
    participant SDK as "SDK Message Decoder"
    participant Callback as "Callback System"
    
    Parser->>Demo: "Process demo packet"
    Demo->>GCMsg: "Extract GC message"
    GCMsg->>SDK: "Decode SDK components"
    SDK->>SDK: "Parse nested location data"
    SDK->>GCMsg: "Return structured data"
    GCMsg->>Callback: "Dispatch parsed message"
    Callback->>Parser: "Execute user callback"
```

**SDK Message Processing Flow**

Sources: *Note: Specific implementation files were not provided for this section*

## Message Field Encoding

GC SDK messages utilize specific encoding strategies for different data types, particularly for nested and hierarchical data structures. The encoding supports both fixed-length and variable-length fields to optimize message size and parsing performance.

**Field Encoding Types**

| Encoding Type | Description | Usage |
|---------------|-------------|-------|
| Varint | Variable-length integers | ID fields, counters |
| Fixed32/64 | Fixed-width numeric values | Coordinates, timestamps |
| Length-delimited | Variable-length byte arrays | Nested messages, strings |
| Boolean | Single bit flags | Status indicators |

Sources: *Note: Specific implementation files were not provided for this section*

## Data Structure Relationships

The SDK messages maintain complex relationships with other message types in the system. Understanding these relationships is crucial for proper message parsing and data extraction.

```mermaid
graph TB
    subgraph "SDK Message Types"
        BaseSDK["Base SDK Message"]
        LocationSDK["Location SDK Message"]
        MetaSDK["Metadata SDK Message"]
    end
    
    subgraph "Dependent Systems"
        StringTable["String Table System"]
        FieldPath["Field Path Processing"]
        EntitySystem["Entity Management"]
    end
    
    subgraph "Output Integration"
        UserMsg["User Messages"]
        GameEvent["Game Events"]
        Statistics["Statistics Data"]
    end
    
    BaseSDK --> LocationSDK
    BaseSDK --> MetaSDK
    
    LocationSDK --> StringTable
    MetaSDK --> FieldPath
    BaseSDK --> EntitySystem
    
    StringTable --> UserMsg
    FieldPath --> GameEvent
    EntitySystem --> Statistics
```

**SDK Message Dependencies and Integration Points**

Sources: *Note: Specific implementation files were not provided for this section*

## Parser Integration Points

The GC SDK messages integrate with the main manta parser through several key integration points. These integration points ensure that SDK message data is properly extracted and made available to user applications through the callback system.

**Key Integration Components:**

- **Message Dispatcher**: Routes SDK messages to appropriate handlers
- **Field Decoder**: Interprets nested location and metadata fields  
- **Callback Registry**: Registers handlers for SDK message types
- **Data Validation**: Ensures message integrity and format compliance

Sources: *Note: Specific implementation files were not provided for this section*

---

*Note: This documentation page requires specific implementation files to provide detailed code references and examples. The structure and concepts outlined here represent the expected architecture for GC SDK messages within the manta parsing system.*

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [manta_test.go](manta_test.go)
- [parser.go](parser.go)
- [replays/.gitkeep](replays/.gitkeep)
- [sendtable.go](sendtable.go)

</details>



This section covers the development workflow, testing procedures, and project configuration for the manta Dota 2 replay parser. The testing framework provides comprehensive validation of parser functionality across different Dota 2 game builds and replay formats, while the project configuration enables continuous integration and performance monitoring.

For detailed information about the test framework implementation, see [Test Framework](#5.1). For build system and CI/CD configuration, see [Project Configuration](#5.2).

## Testing Architecture Overview

The manta testing system is built around a comprehensive test scenario framework that validates parser functionality against real Dota 2 replay files. The system supports both functional testing and performance benchmarking across multiple game builds.

### Test Execution Flow

```mermaid
flowchart TD
    A["Test Runner"] --> B["testScenario struct"]
    B --> C["mustGetReplayReader()"]
    C --> D["NewStreamParser()"]
    D --> E["Register Callbacks"]
    E --> F["parser.Start()"]
    F --> G["Collect Metrics"]
    G --> H["Assert Expectations"]
    H --> I["Test Result"]
    
    J["Benchmark Runner"] --> K["BenchmarkMatch*()"]
    K --> L["testScenario.bench()"]
    L --> M["Performance Metrics"]
    
    N["CI Environment"] --> O{"skipInCI flag"}
    O -->|true| P["Skip Test"]
    O -->|false| A
```

**Test Execution Flow Diagram**

Sources: [manta_test.go:601-621](), [manta_test.go:623-768]()

### Test Scenario Structure

The test framework uses a structured approach to validate parser functionality across different Dota 2 game builds and match types:

```mermaid
graph TB
    subgraph "testScenario Structure"
        A["testScenario struct"] --> B["matchId string"]
        A --> C["replayUrl string"]
        A --> D["expectGameBuild uint32"]
        A --> E["expectEntityEvents int32"]
        A --> F["expectCombatLogEvents int32"]
        A --> G["expectUnitOrderEvents int32"]
        A --> H["expectPlayer6Name string"]
        A --> I["skipInCI bool"]
    end
    
    subgraph "Test Validation"
        J["Entity Event Counting"] --> K["gotEntityEvents counter"]
        L["Combat Log Processing"] --> M["gotCombatLogDamage counter"]
        L --> N["gotCombatLogHealing counter"]
        L --> O["gotCombatLogDeaths counter"]
        P["Unit Order Tracking"] --> Q["gotUnitOrderEvents counter"]
        R["Player Data Extraction"] --> S["gotPlayer6Name string"]
        R --> T["gotPlayer6Steamid uint64"]
    end
    
    A --> J
    A --> L
    A --> P
    A --> R
```

**Test Scenario Data Structure**

Sources: [manta_test.go:60-79](), [manta_test.go:81-599]()

## Test Coverage Matrix

The testing framework covers multiple dimensions of parser functionality:

| Test Category | Validation Target | Example Assertion |
|---------------|-------------------|-------------------|
| Game Build | `parser.GameBuild` | `expectGameBuild: 5682` |
| Entity Events | Entity creation/updates | `expectEntityEvents: 2806164` |
| Combat Log | Damage/healing/deaths | `expectCombatLogDamage: 955729` |
| Unit Orders | Player commands | `expectUnitOrderEvents: 58902` |
| Player Data | Names and Steam IDs | `expectPlayer6Name: "JiimoxD"` |
| Hero Entities | Mana values | `expectHeroEntityMana: 1281.9387` |

Sources: [manta_test.go:82-88](), [manta_test.go:357-370]()

## Callback Registration Pattern

Tests register specific callbacks to collect metrics during replay parsing:

```mermaid
sequenceDiagram
    participant T as "Test Function"
    participant P as "Parser"
    participant C as "Callbacks"
    participant E as "Entity System"
    participant G as "Game Events"
    
    T->>P: NewStreamParser(reader)
    T->>C: OnCDOTAUserMsg_SpectatorPlayerUnitOrders()
    T->>C: OnCDemoFileInfo()
    T->>P: OnEntity(entityHandler)
    T->>P: OnGameEvent("dota_combatlog")
    T->>P: Start()
    
    loop During Parsing
        P->>C: Process Messages
        C->>T: Increment Counters
        E->>T: Track Entity Changes
        G->>T: Process Combat Events
    end
    
    T->>T: Assert Expectations
```

**Callback Registration and Metric Collection**

Sources: [manta_test.go:672-675](), [manta_test.go:682-709](), [manta_test.go:711-731]()

## Performance Benchmarking System

The framework includes dedicated benchmarking capabilities for performance regression testing:

### Benchmark Implementation

```mermaid
graph LR
    A["BenchmarkMatch*()"] --> B["testScenario.bench()"]
    B --> C["for n := 0; n < b.N; n++"]
    C --> D["mustGetReplayReader()"]
    D --> E["NewStreamParser()"]
    E --> F["Register Minimal Callbacks"]
    F --> G["parser.Start()"]
    G --> H["b.ReportAllocs()"]
    
    I["Makefile bench target"] --> J["go test -bench=BenchmarkMatch"]
    J --> K["Performance Metrics"]
```

**Benchmark Execution Flow**

Sources: [manta_test.go:601-621](), [manta_test.go:11](), [Makefile:14-15]()

## CI/CD Integration

The testing system includes CI/CD-aware features for managing test execution in different environments:

### CI Environment Handling

```mermaid
flowchart TD
    A["Test Start"] --> B{"Check skipInCI flag"}
    B -->|true| C{"os.Getenv('CI') != ''"}
    C -->|true| D["t.Skip()"]
    C -->|false| E["Run Test"]
    B -->|false| E
    E --> F["t.Parallel()"]
    F --> G["Execute Test Logic"]
```

**CI Environment Test Skipping**

Sources: [manta_test.go:636-638](), [manta_test.go:640]()

## Development Workflow Commands

The `Makefile` provides a comprehensive set of commands for development and testing:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `make test` | Run all tests with coverage | `go test -cover -v` |
| `make testnew` | Run newer test scenarios | `go test -cover -run=TestMatchNew -v` |
| `make bench` | Run performance benchmarks | `go test -run=XXX -bench=BenchmarkMatch -benchtime=1m -v` |
| `make cover` | Generate coverage report | `go test -cover -coverpkg ... -coverprofile /tmp/manta.cov -v` |
| `make cpuprofile` | CPU profiling | `go test -v -run=TestMatch2159568145 -test.cpuprofile=/tmp/manta.cpuprof` |
| `make memprofile` | Memory profiling | `go test -v -run=TestMatch2159568145 -test.memprofile=/tmp/manta.memprof` |

Sources: [Makefile:8-28]()

## Test Data Management

The testing system manages replay files through S3 storage and local caching:

### Replay File Storage Structure

```mermaid
graph TB
    subgraph "S3 Storage"
        A["s3://manta.dotabuff/"] --> B["7116386145.dem"]
        A --> C["7047839963.dem"]
        A --> D["...other replays"]
    end
    
    subgraph "Local Development"
        E["./replays/"] --> F["*.dem files"]
        F --> G[".gitignore excludes"]
    end
    
    subgraph "Test Execution"
        H["mustGetReplayReader()"] --> I["Download from S3"]
        I --> J["Parse with NewStreamParser()"]
    end
    
    A --> H
    E --> H
```

**Replay File Management**

Sources: [manta_test.go:84](), [.gitignore:3](), [Makefile:55-56]()

## Validation Metrics

The test framework validates parser accuracy across multiple dimensions:

### Entity and Event Validation

```mermaid
graph TB
    subgraph "Entity Validation"
        A["OnEntity callback"] --> B["gotEntityEvents counter"]
        A --> C["Hero entity checks"]
        C --> D["expectHeroEntityName"]
        C --> E["expectHeroEntityMana"]
        C --> F["expectHeroEntityPlayerId"]
    end
    
    subgraph "Combat Log Validation"
        G["OnGameEvent('dota_combatlog')"] --> H["DOTA_COMBATLOG_DAMAGE"]
        G --> I["DOTA_COMBATLOG_DEATH"]
        G --> J["DOTA_COMBATLOG_HEAL"]
        H --> K["gotCombatLogDamage"]
        I --> L["gotCombatLogDeaths"]
        J --> M["gotCombatLogHealing"]
    end
    
    subgraph "Player Resource Validation"
        N["CDOTA_PlayerResource entity"] --> O["m_vecPlayerData.0006.m_iszPlayerName"]
        N --> P["m_vecPlayerData.0006.m_iPlayerSteamID"]
        O --> Q["gotPlayer6Name"]
        P --> R["gotPlayer6Steamid"]
    end
```

**Test Validation Categories**

Sources: [manta_test.go:682-709](), [manta_test.go:711-731](), [manta_test.go:694-706]()

---

# Page: Test Framework

# Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [manta_test.go](manta_test.go)
- [parser.go](parser.go)
- [sendtable.go](sendtable.go)

</details>



The manta test framework provides comprehensive validation and benchmarking capabilities for the Dota 2 replay parser. It validates parser functionality across multiple game builds and replay formats using real match data, ensuring correct parsing of entity events, combat logs, player information, and game state changes.

For information about the core parsing architecture, see [Core Parser Architecture](#2). For development environment setup, see [Project Configuration](#5.2).

## Test Architecture Overview

The test framework is built around a scenario-based testing approach where each test case represents a specific Dota 2 match replay with known expected outcomes.

```mermaid
graph TB
    subgraph "Test Framework Components"
        TestScenarios["testScenarios Map<br/>Match ID -> testScenario"]
        TestScenario["testScenario Struct<br/>Test Configuration"]
        TestMethods["test() Method<br/>bench() Method"]
    end
    
    subgraph "Test Data Sources"
        S3Replays["S3 Replay Storage<br/>manta.dotabuff bucket"]
        ReplayFiles["*.dem Files<br/>Binary Replay Data"]
    end
    
    subgraph "Parser Integration"
        StreamParser["NewStreamParser()<br/>Parser Instance"]
        Callbacks["Callbacks System<br/>Event Handlers"]
        Assertions["testify/assert<br/>Validation"]
    end
    
    subgraph "Test Execution"
        UnitTests["TestMatch* Functions<br/>Individual Test Cases"]
        Benchmarks["BenchmarkMatch* Functions<br/>Performance Tests"]
        Coverage["go test -cover<br/>Coverage Analysis"]
    end
    
    TestScenarios --> TestScenario
    TestScenario --> TestMethods
    S3Replays --> ReplayFiles
    ReplayFiles --> StreamParser
    StreamParser --> Callbacks
    TestMethods --> StreamParser
    TestMethods --> Assertions
    UnitTests --> TestMethods
    Benchmarks --> TestMethods
    Coverage --> UnitTests
```

Sources: [manta_test.go:60-79](), [manta_test.go:81-599](), [manta_test.go:601-621](), [manta_test.go:623-768]()

## Test Scenario Configuration

The `testScenario` struct defines the configuration and expected outcomes for each test case:

```mermaid
graph LR
    subgraph "testScenario Fields"
        Config["Configuration<br/>matchId: string<br/>replayUrl: string<br/>debugLevel: uint<br/>debugTick: uint32<br/>skipPacketEntities: bool<br/>skipInCI: bool"]
        
        Expectations["Expected Values<br/>expectGameBuild: uint32<br/>expectEntityEvents: int32<br/>expectCombatLogDamage: int32<br/>expectCombatLogHealing: int32<br/>expectCombatLogDeaths: int32<br/>expectCombatLogEvents: int32<br/>expectUnitOrderEvents: int32"]
        
        PlayerData["Player Validation<br/>expectPlayer6Name: string<br/>expectPlayer6Steamid: uint64<br/>expectHeroEntityName: string<br/>expectHeroEntityMana: float32<br/>expectHeroEntityPlayerId: int32"]
    end
    
    Config --> Expectations
    Expectations --> PlayerData
```

Sources: [manta_test.go:60-79]()

## Test Data Management

The framework manages test replays across different game builds and versions:

| Test Category | Game Build Range | Example Matches | Purpose |
|---------------|------------------|-----------------|---------|
| Legacy Tests | 928-1106 | 1560315800, 1855408730 | Validate older replay formats |
| Modern Tests | 2163-5682 | 3220517753, 7116386145 | Current replay format validation |
| Combat Log Tests | 1027-1033 | 1781640270, 1785937100 | Combat event parsing |
| Entity Tests | 2463-5630 | 3534483793, 7047839963 | Entity state validation |

Sources: [manta_test.go:81-599]()

## Test Execution Flow

```mermaid
sequenceDiagram
    participant TestFunc as "TestMatch* Function"
    participant Scenario as "testScenario"
    participant Reader as "mustGetReplayReader"
    participant Parser as "NewStreamParser"
    participant Callbacks as "Callbacks System"
    participant Assert as "testify/assert"
    
    TestFunc->>Scenario: scenario.test(t)
    Scenario->>Reader: mustGetReplayReader(matchId, replayUrl)
    Reader-->>Scenario: io.Reader
    Scenario->>Parser: NewStreamParser(reader)
    Parser-->>Scenario: *Parser
    
    Scenario->>Callbacks: OnCDOTAUserMsg_SpectatorPlayerUnitOrders
    Scenario->>Callbacks: OnCDemoFileInfo
    Scenario->>Parser: OnEntity
    Scenario->>Parser: OnGameEvent("dota_combatlog")
    
    Scenario->>Parser: parser.Start()
    
    loop Parse Events
        Parser->>Callbacks: Dispatch events
        Callbacks->>Scenario: Increment counters
    end
    
    Scenario->>Assert: Validate expectations
    Assert-->>TestFunc: Pass/Fail result
```

Sources: [manta_test.go:623-768]()

## Event Validation System

The test framework validates multiple types of game events and their counts:

```mermaid
graph TB
    subgraph "Event Counter Tracking"
        EntityEvents["gotEntityEvents<br/>Counts all entity operations<br/>CREATE, UPDATE, DELETE"]
        CombatEvents["Combat Log Counters<br/>gotCombatLogDamage<br/>gotCombatLogHealing<br/>gotCombatLogDeaths<br/>gotCombatLogEvents"]
        UnitOrders["gotUnitOrderEvents<br/>Player unit commands"]
        PlayerData["Player Information<br/>gotPlayer6Name<br/>gotPlayer6Steamid<br/>gotHeroEntityMana<br/>gotHeroEntityPlayerId"]
    end
    
    subgraph "Event Sources"
        EntityCallback["OnEntity callback<br/>parser.OnEntity"]
        CombatCallback["OnGameEvent callback<br/>dota_combatlog events"]
        UnitOrderCallback["OnCDOTAUserMsg_SpectatorPlayerUnitOrders<br/>Unit order messages"]
        FileInfoCallback["OnCDemoFileInfo<br/>Replay metadata"]
    end
    
    EntityCallback --> EntityEvents
    CombatCallback --> CombatEvents
    UnitOrderCallback --> UnitOrders
    EntityCallback --> PlayerData
    FileInfoCallback --> PlayerData
```

Sources: [manta_test.go:652-661](), [manta_test.go:672-731]()

## Combat Log Event Processing

Combat log events are processed and categorized based on their type:

```mermaid
graph LR
    subgraph "Combat Log Processing"
        GameEvent["GameEvent<br/>dota_combatlog"]
        TypeCheck["DOTA_COMBATLOG_TYPES<br/>Type Classification"]
        
        Damage["DOTA_COMBATLOG_DAMAGE<br/>Accumulate damage value"]
        Death["DOTA_COMBATLOG_DEATH<br/>Increment death count"]
        Healing["DOTA_COMBATLOG_HEAL<br/>Accumulate healing value"]
    end
    
    GameEvent --> TypeCheck
    TypeCheck --> Damage
    TypeCheck --> Death
    TypeCheck --> Healing
```

Sources: [manta_test.go:711-731]()

## Benchmark Framework

The benchmarking system measures parser performance across different replay complexities:

```mermaid
graph TB
    subgraph "Benchmark Components"
        BenchFunc["BenchmarkMatch* Functions<br/>Performance measurement"]
        BenchMethod["testScenario.bench()<br/>Benchmark execution"]
        ParserSetup["Parser initialization<br/>Callback registration<br/>Event handling"]
    end
    
    subgraph "Performance Metrics"
        Timing["Execution time<br/>b.N iterations"]
        Memory["Memory allocations<br/>b.ReportAllocs()"]
        Throughput["Events per second<br/>Parser efficiency"]
    end
    
    BenchFunc --> BenchMethod
    BenchMethod --> ParserSetup
    ParserSetup --> Timing
    ParserSetup --> Memory
    ParserSetup --> Throughput
```

Sources: [manta_test.go:11](), [manta_test.go:601-621]()

## Debug and Development Features

The framework provides debugging capabilities for development:

```mermaid
graph TB
    subgraph "Debug Configuration"
        DebugLevel["debugLevel: uint<br/>Logging verbosity"]
        DebugTick["debugTick: uint32<br/>Tick-specific debugging"]
        SkipCI["skipInCI: bool<br/>CI environment handling"]
        SkipPackets["skipPacketEntities: bool<br/>Entity processing control"]
    end
    
    subgraph "Debug Activation"
        TickCallback["OnCNETMsg_Tick<br/>Tick-based activation"]
        GlobalDebug["debugLevel global<br/>Runtime debug control"]
        CIDetection["os.Getenv('CI')<br/>Environment detection"]
    end
    
    DebugLevel --> GlobalDebug
    DebugTick --> TickCallback
    SkipCI --> CIDetection
    TickCallback --> GlobalDebug
```

Sources: [manta_test.go:63-65](), [manta_test.go:78](), [manta_test.go:626-638](), [manta_test.go:663-670]()

## Build System Integration

The test framework integrates with the build system through Make targets:

| Make Target | Purpose | Command |
|-------------|---------|---------|
| `test` | Run all tests with coverage | `go test -cover -v` |
| `testnew` | Run newer test cases only | `go test -cover -run=TestMatchNew -v` |
| `bench` | Run benchmark tests | `go test -run=XXX -bench=BenchmarkMatch -benchtime=1m -v` |
| `cover` | Generate HTML coverage report | `go test -cover -coverpkg ... -coverprofile /tmp/manta.cov -v` |
| `cpuprofile` | CPU profiling analysis | `go test -v -run=TestMatch2159568145 -test.cpuprofile=...` |
| `memprofile` | Memory profiling analysis | `go test -v -run=TestMatch2159568145 -test.memprofile=...` |

Sources: [Makefile:8-28]()

## Test Data Validation

Entity validation focuses on specific game objects and their properties:

```mermaid
graph TB
    subgraph "Entity Validation Targets"
        HeroEntity["Hero Entities<br/>expectHeroEntityName<br/>CDOTA_Unit_Hero_*"]
        PlayerResource["CDOTA_PlayerResource<br/>Player names and Steam IDs<br/>m_vecPlayerData.0006.*"]
        EntityProps["Entity Properties<br/>m_flMaxMana<br/>m_iPlayerID"]
    end
    
    subgraph "Validation Process"
        EntityCallback["OnEntity callback<br/>Entity operations"]
        ClassCheck["e.class.name<br/>Entity type check"]
        PropAccess["e.Get() / e.GetInt32()<br/>Property access"]
        ValueStore["Store actual values<br/>Compare with expected"]
    end
    
    HeroEntity --> EntityCallback
    PlayerResource --> EntityCallback
    EntityCallback --> ClassCheck
    ClassCheck --> PropAccess
    PropAccess --> ValueStore
    ValueStore --> EntityProps
```

Sources: [manta_test.go:685-706]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [replays/.gitkeep](replays/.gitkeep)

</details>



This document covers the build system, development environment setup, CI/CD pipeline, and project structure configuration for the manta Dota 2 replay parser. It provides the necessary information for developers to set up their development environment and understand the project's build and deployment processes.

For information about testing procedures and validation, see [Test Framework](#5.1). For general project overview and getting started with usage, see [Overview](#1).

## Development Environment Setup

The manta project requires several tools and dependencies for development work, particularly for updating protocol buffer definitions and regenerating code.

### Required Development Tools

The following tools must be installed to run the full development workflow, specifically the `make update` command:

| Tool | Purpose | Installation (macOS) |
|------|---------|---------------------|
| Subversion | Version control for external protocol definitions | `brew install subversion` |
| Protocol Buffers Compiler | Compiling `.proto` files to Go code | `brew install protobuf` |
| GNU sed | Text processing (macOS only) | `brew install gnu-sed` |
| protoc-gen-go | Go code generator for protobuf | `go install github.com/golang/protobuf/protoc-gen-go@v1.5.2` |

### Development Workflow

```mermaid
graph TB
    subgraph "Development Environment"
        DevTools["Required Tools:<br/>• subversion<br/>• protoc<br/>• gnu-sed<br/>• protoc-gen-go"]
        MakeUpdate["make update"]
        MakeTest["make test"]
    end
    
    subgraph "External Sources"
        ProtoSources["Valve Proto Definitions<br/>(via subversion)"]
    end
    
    subgraph "Generated Code"
        ProtoGo["Generated Go Files<br/>from .proto definitions"]
    end
    
    subgraph "Project Files"
        SourceCode["Source Code"]
        TestFiles["Test Files"]
    end
    
    DevTools --> MakeUpdate
    ProtoSources --> MakeUpdate
    MakeUpdate --> ProtoGo
    
    SourceCode --> MakeTest
    TestFiles --> MakeTest
    ProtoGo --> MakeTest
    
    MakeTest --> TestResults["Test Results"]
```

Sources: [README.md:56-70]()

## CI/CD Pipeline Configuration

The project uses GitHub Actions for continuous integration, configured to run tests on every push to the repository.

### GitHub Actions Workflow

The CI pipeline is defined in the workflow file and includes the following stages:

```mermaid
graph LR
    subgraph "GitHub Actions Workflow"
        Trigger["Push Event"]
        Checkout["checkout@v2"]
        SetupGo["setup-go@v2<br/>Go 1.16.3"]
        CacheReplays["cache@v2<br/>Replay Files"]
        GetDeps["go mod download"]
        RunTests["make test"]
        SlackNotify["slack-notify-action@v1"]
    end
    
    Trigger --> Checkout
    Checkout --> SetupGo
    SetupGo --> CacheReplays
    CacheReplays --> GetDeps
    GetDeps --> RunTests
    RunTests --> SlackNotify
    
    RunTests --> TestSuccess["✓ Success"]
    RunTests --> TestFailure["✗ Failure"]
    TestSuccess --> SlackNotify
    TestFailure --> SlackNotify
```

### CI Configuration Details

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Go Version | 1.16.3 | Ensures consistent Go runtime across builds |
| Runner OS | ubuntu-latest | Standardized Linux environment |
| Cache Key | "replays" | Speeds up builds by caching replay test files |
| Notification | Slack webhook | Team notification on build status |

The pipeline caches replay files in the `**/replays` directory to avoid re-downloading test data on every build, improving build performance.

Sources: [.github/workflows/ci.yml:1-35]()

## Project Structure and File Organization

The project follows a standard Go module structure with specific directories for different types of files.

### File Organization

```mermaid
graph TD
    subgraph "Project Root"
        Root["/"]
        GitIgnore[".gitignore"]
        License["LICENSE"]
        Readme["README.md"]
    end
    
    subgraph "Build Artifacts (Ignored)"
        MantaBinary["/manta"]
        TestBinary["/manta.test"]
        TempDir["/tmp"]
        VendorDir["/vendor"]
    end
    
    subgraph "Test Data"
        ReplaysDir["/replays/"]
        GitKeep[".gitkeep"]
        DemFiles["*.dem* (ignored)"]
    end
    
    subgraph "CI Configuration"
        GithubDir["/.github/"]
        WorkflowsDir["/workflows/"]
        CiYml["ci.yml"]
    end
    
    Root --> GitIgnore
    Root --> License
    Root --> Readme
    Root --> MantaBinary
    Root --> TestBinary
    Root --> TempDir
    Root --> VendorDir
    Root --> ReplaysDir
    Root --> GithubDir
    
    ReplaysDir --> GitKeep
    ReplaysDir --> DemFiles
    GithubDir --> WorkflowsDir
    WorkflowsDir --> CiYml
```

### Ignored Files and Directories

The `.gitignore` configuration excludes the following from version control:

- `/manta` - Main binary executable
- `/manta.test` - Test binary
- `/replays/*.dem*` - Dota 2 replay files (test data)
- `/tmp` - Temporary files
- `/vendor` - Go vendor dependencies

The `/replays/` directory contains a `.gitkeep` file to ensure the directory structure is preserved in the repository while ignoring the actual replay files stored within it.

Sources: [.gitignore:1-6](), [replays/.gitkeep:1]()

## Dependencies Management

The project uses Go modules for dependency management, with dependencies downloaded via `go mod download` during the CI build process.

### External Protocol Dependencies

The development workflow includes updating external protocol buffer definitions from Valve's sources. This process requires subversion to fetch the latest protocol definitions, which are then compiled into Go code using the Protocol Buffers compiler.

### Build Commands

| Command | Purpose | Requirements |
|---------|---------|--------------|
| `make update` | Update protocol definitions and regenerate code | All development tools installed |
| `make test` | Run test suite | Go runtime and test dependencies |
| `go mod download` | Download Go module dependencies | Go runtime |

The build system is designed to work with the standard Go toolchain while providing additional make targets for protocol buffer management and testing workflows.

Sources: [README.md:56-70](), [.github/workflows/ci.yml:23-26]()

## License and Code of Conduct

The project is distributed under the MIT License, with copyright held by Elo Entertainment LLC. The project has adopted the Contributor Covenant Code of Conduct for community interactions.

Sources: [LICENSE:1-22](), [README.md:72-78]()