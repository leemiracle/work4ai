<!-- source: DeepWiki mcp.deepwiki.com · repo markus-wa/demoinfocs-golang · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/protobuf.yml](.github/workflows/protobuf.yml)
- [.golangci.yml](.golangci.yml)
- [README.md](README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/demoinfocs/examples_test.go](pkg/demoinfocs/examples_test.go)
- [pkg/demoinfocs/msg/generate.sh](pkg/demoinfocs/msg/generate.sh)

</details>



## Purpose and Scope

The **demoinfocs-golang** library is a Go package for parsing and analyzing Counter-Strike 2 (CS2) and Counter-Strike: Global Offensive (CS:GO) demo files. Demo files, also called replays, are recordings of matches that contain all game events, player movements, and state changes that occurred during gameplay.

This document provides a high-level overview of the library's architecture, core subsystems, and capabilities. For detailed API usage patterns, see [Getting Started](#2). For in-depth architectural explanations of individual subsystems, see [Core Architecture](#3).

**Sources:** [README.md:1-5]()

---

## What It Does

The library reads binary demo files (`.dem` format) and live CSTV+ broadcasts, decoding the proprietary Source 2 and Source 1 protocols to provide:

- **High-level game events** such as kills, round starts/ends, bomb plants, and player movements
- **Queryable game state** including player positions, equipment, team scores, and ConVars
- **Low-level entity access** to all Source engine entities and their properties
- **Network message interception** for protocol-level analysis

The parser transforms raw binary data into typed Go structs and events that applications can consume through a simple event-handler registration API.

**Sources:** [README.md:1-5](), [README.md:143-154]()

---

## High-Level Architecture

The following diagram maps the library's major subsystems to their implementation files:

```mermaid
graph TB
    subgraph "Entry Points"
        ParseFile["ParseFile()<br/>pkg/demoinfocs/parse_file.go"]
        NewParser["NewParser()<br/>pkg/demoinfocs/parser.go"]
        ParseCSTV["ParseCSTVBroadcast()<br/>pkg/demoinfocs/cstv.go"]
    end
    
    subgraph "Parser Core pkg/demoinfocs/"
        Parser["Parser struct<br/>parser.go:60"]
        S2Commands["handleDemoCommand()<br/>s2_commands.go"]
        NetMessages["handleNetMessage()<br/>net_messages.go"]
        GameEvents["gameEventHandler<br/>game_events.go"]
    end
    
    subgraph "Protocol Layer"
        ProtoMessages["Protocol Buffers<br/>msg/*.pb.go"]
        BitReader["bit.Reader<br/>pkg/demoinfocs/internal/bitread/"]
    end
    
    subgraph "Entity System"
        SendTables["Parser<br/>pkg/demoinfocs/sendtablescs2/"]
        Entity["Entity interface<br/>pkg/demoinfocs/sendtables/entity.go"]
        DataBinding["bindXxx() functions<br/>datatables.go"]
    end
    
    subgraph "State Management"
        GameState["GameState struct<br/>game_state.go:42"]
        Participants["Participants struct<br/>game_state.go:200"]
        TeamState["TeamState struct<br/>pkg/demoinfocs/common/teams.go"]
    end
    
    subgraph "Event Dispatching"
        EventDispatcher["eventDispatcher<br/>pkg/demoinfocs/godispatch/"]
        Events["Event types<br/>pkg/demoinfocs/events/events.go"]
    end
    
    subgraph "User Code"
        EventHandlers["RegisterEventHandler()<br/>User-defined functions"]
        StateQueries["GameState()<br/>Query methods"]
    end
    
    ParseFile --> NewParser
    ParseCSTV --> NewParser
    NewParser --> Parser
    
    Parser --> BitReader
    BitReader --> ProtoMessages
    Parser --> S2Commands
    Parser --> NetMessages
    Parser --> GameEvents
    
    S2Commands --> SendTables
    SendTables --> Entity
    NetMessages --> DataBinding
    DataBinding --> GameState
    
    GameState --> Participants
    GameState --> TeamState
    
    GameEvents --> Events
    Events --> EventDispatcher
    EventDispatcher --> EventHandlers
    
    GameState --> StateQueries
    
    style Parser fill:#f9f9f9,stroke:#333,stroke-width:3px
    style GameState fill:#f9f9f9,stroke:#333,stroke-width:2px
    style EventDispatcher fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [README.md:1-5](), Diagram 1 from high-level diagrams

---

## Core Subsystems

The library is organized into five core subsystems:

| Subsystem | Primary Files | Responsibility |
|-----------|--------------|----------------|
| **Parser System** | [pkg/demoinfocs/parser.go]() | Orchestrates demo file reading, command processing, and parsing lifecycle |
| **Event System** | [pkg/demoinfocs/events/events.go](), [pkg/demoinfocs/game_events.go]() | Generates typed game events from protocol messages and dispatches to user handlers |
| **Entity System** | [pkg/demoinfocs/sendtables/](), [pkg/demoinfocs/sendtablescs2/]() | Decodes entity structures, tracks property changes, provides low-level entity access |
| **State Management** | [pkg/demoinfocs/game_state.go](), [pkg/demoinfocs/datatables.go]() | Maintains high-level game state by binding entities to domain objects (players, teams, weapons) |
| **Protocol Layer** | [pkg/demoinfocs/msg/*.pb.go](), [pkg/demoinfocs/net_messages.go]() | Handles protocol buffer message decoding and network message routing |

For detailed documentation of each subsystem, see [Core Architecture](#3).

**Sources:** [README.md:143-154](), Diagram 1 from high-level diagrams

---

## Data Flow

The following diagram illustrates how data flows from a demo file through the parser to user code:

```mermaid
flowchart TB
    DemoFile["Demo File<br/>.dem binary"]
    
    BitReader["bit.Reader<br/>pkg/demoinfocs/internal/bitread/"]
    
    DemoCmd["Demo Commands<br/>CDemoFileHeader<br/>CDemoPacket<br/>CDemoSendTables"]
    
    ParseCmd["handleDemoCommand()<br/>s2_commands.go:50-500"]
    
    NetMsgQueue["Message Queue<br/>msgQueue<br/>parser.go:150"]
    
    ProcessMsg["processMessages()<br/>parser.go:800"]
    
    subgraph "State Updates"
        EntityUpdate["svc_PacketEntities<br/>Update entity properties"]
        GameEvent["Game Events<br/>CMsgSource1LegacyGameEvent"]
        StrTable["String Tables<br/>Player info, baselines"]
    end
    
    BindState["Data Binding<br/>bindPlayers()<br/>bindBomb()<br/>datatables.go"]
    
    GenEvents["Event Generation<br/>gameEventHandler<br/>game_events.go"]
    
    GameStateObj["GameState struct<br/>Players, Teams,<br/>Grenades, Bomb"]
    
    EventDispatch["eventDispatcher.Dispatch()<br/>godispatch/"]
    
    UserHandlers["User Event Handlers<br/>func(events.Kill)<br/>func(events.RoundEnd)"]
    
    UserQueries["State Queries<br/>GameState().Participants()<br/>GameState().GrenadeProjectiles()"]
    
    DemoFile --> BitReader
    BitReader --> DemoCmd
    DemoCmd --> ParseCmd
    ParseCmd --> NetMsgQueue
    NetMsgQueue --> ProcessMsg
    
    ProcessMsg --> EntityUpdate
    ProcessMsg --> GameEvent
    ProcessMsg --> StrTable
    
    EntityUpdate --> BindState
    StrTable --> BindState
    BindState --> GameStateObj
    
    GameEvent --> GenEvents
    GenEvents --> EventDispatch
    EventDispatch --> UserHandlers
    
    GameStateObj --> UserQueries
    
    style ParseCmd fill:#f9f9f9
    style GameStateObj fill:#f9f9f9
    style EventDispatch fill:#f9f9f9
```

**Sources:** Diagram 2 from high-level diagrams, [pkg/demoinfocs/parser.go]()

---

## Key Features

| Feature | Description | Primary API |
|---------|-------------|-------------|
| **Game Events** | 70+ typed events (kills, round starts, bomb events, etc.) | `RegisterEventHandler(func(events.Kill))` |
| **Game State Tracking** | Real-time state of players, teams, equipment, grenades | `GameState()` → `Participants()`, `GrenadeProjectiles()` |
| **Grenade Trajectories** | Full position history of all grenade throws | `GrenadeProjectile.Trajectory` |
| **Entity Access** | Low-level access to all Source engine entities | `ServerClasses().FindByName()`, `Entity.PropertyValue()` |
| **Network Messages** | Intercept and handle protocol-level messages | `RegisterNetMessageHandler()` |
| **Live Parsing** | Parse CSTV+ broadcasts in real-time | `ParseCSTVBroadcast()` |
| **Frame Control** | Parse frame-by-frame or all at once | `ParseNextFrame()` vs `ParseToEnd()` |
| **WebAssembly** | JavaScript support via WASM compilation | Standard API, compile with `GOOS=js GOARCH=wasm` |
| **Chat Messages** | Player chat and console output | `events.ChatMessage` |
| **Matchmaking Ranks** | Rank updates from official MM demos | `events.RankUpdate` |

**Sources:** [README.md:143-154]()

---

## Use Cases and Applications

The library is used in production by numerous services and applications:

### Analytics and Statistics Platforms
Services like **noesis.gg**, **fastcup.net**, **hltv.org**, and **scope.gg** use the library to extract match statistics, calculate player performance metrics, and provide post-game analysis.

### Training and Coaching Tools
Tools like **refrag.gg**, **PureSkill.gg**, and **cs2lens.com** leverage the parser to analyze player behavior, identify mistakes, and provide automated coaching feedback.

### Visualization Tools
The library enables creation of heatmaps, trajectory visualizations, and 2D replay systems. See [examples/heatmap]() and [examples/nade-trajectories]() for reference implementations.

### Research and Machine Learning
Academic projects use the parser for player skill prediction models and spray pattern analysis by accessing raw entity data and event streams.

### Custom Data Extraction
Applications extract specific data types like voice communications ([CS2VoiceData](https://github.com/DandrewsDev/CS2VoiceData)) or convert demos to other formats ([cs-demo-minifier](https://github.com/markus-wa/cs-demo-minifier)).

**Sources:** [README.md:193-217]()

---

## Architecture Overview

The library follows a **layered architecture**:

```mermaid
graph TB
    subgraph "Layer 1: Input"
        Input["Binary Demo File<br/>or CSTV+ Stream"]
    end
    
    subgraph "Layer 2: Protocol Decoding"
        BitDecode["Bitstream Decoding<br/>bit.Reader"]
        ProtoDecode["Protobuf Decoding<br/>msg/*.pb.go"]
    end
    
    subgraph "Layer 3: Message Processing"
        DemoCmds["Demo Command Handlers<br/>s2_commands.go"]
        NetMsgs["Net Message Handlers<br/>net_messages.go"]
    end
    
    subgraph "Layer 4: Entity & State"
        EntitySys["Entity System<br/>sendtables/, sendtablescs2/"]
        StateMgmt["State Management<br/>game_state.go, datatables.go"]
    end
    
    subgraph "Layer 5: Event Generation"
        EventGen["Event Generation<br/>game_events.go"]
        EventDisp["Event Dispatching<br/>godispatch/"]
    end
    
    subgraph "Layer 6: User Interface"
        API["Public API<br/>Parser interface<br/>GameState interface"]
    end
    
    Input --> BitDecode
    BitDecode --> ProtoDecode
    ProtoDecode --> DemoCmds
    ProtoDecode --> NetMsgs
    DemoCmds --> EntitySys
    NetMsgs --> EntitySys
    EntitySys --> StateMgmt
    NetMsgs --> EventGen
    EventGen --> EventDisp
    StateMgmt --> API
    EventDisp --> API
```

Each layer depends only on layers below it, ensuring clean separation of concerns. The **Protocol Decoding** layer handles binary formats, **Message Processing** interprets protocol semantics, **Entity & State** maintains game state, **Event Generation** produces typed events, and the **User Interface** provides the public API.

**Sources:** Diagram 1 from high-level diagrams, [pkg/demoinfocs/parser.go]()

---

## Supported Game Versions

| Game | Version | Go Module |
|------|---------|-----------|
| **Counter-Strike 2** | Current | `github.com/markus-wa/demoinfocs-golang/v5` |
| **CS:GO** | Legacy | `github.com/markus-wa/demoinfocs-golang/v3` |

The library automatically detects demo format (Source 1 vs Source 2) and uses appropriate parsers. CS2 demos use the Source 2 engine with a completely different entity system ([sendtablescs2/]()) while CS:GO demos use Source 1 ([sendtables/]()). The high-level API remains consistent across both versions.

**Sources:** [README.md:22-30]()

---

## Parser Lifecycle

A typical parsing session follows this lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Created: NewParser() / ParseFile()
    
    Created --> HeaderParsed: Parse demo header
    
    HeaderParsed --> SendTablesParsed: Parse entity definitions
    
    SendTablesParsed --> Processing: ParseToEnd() / ParseNextFrame()
    
    Processing --> Processing: Process demo commands<br/>Update game state<br/>Dispatch events
    
    Processing --> Complete: End of demo / Cancel()
    
    Complete --> [*]
    
    note right of Processing
        User handlers invoked here:
        - Event handlers
        - Net message handlers
        - Property update callbacks
    end note
```

During the **Processing** state, the parser continuously:
1. Reads demo commands from the bitstream
2. Decodes protocol buffer messages
3. Updates entity properties
4. Binds entities to game state
5. Generates and dispatches events
6. Invokes user-registered handlers

**Sources:** [pkg/demoinfocs/parser.go](), Diagram 2 from high-level diagrams

---

## Performance Characteristics

The library is designed for high-throughput parsing:

| Metric | Value |
|--------|-------|
| **Single demo parsing** | ~25 minutes of gameplay per second |
| **Concurrent parsing (8 demos)** | ~85 minutes of gameplay per second |
| **Memory per demo** | ~250 MB |
| **Allocations per demo** | ~900,000 |

Performance is achieved through:
- Zero-copy bitstream reading where possible
- Efficient protocol buffer decoding
- Minimal allocations in hot paths
- Concurrent parsing support (demos are independent)
- Optional entity system optimizations

See [README.md:156-185]() for detailed benchmark results.

**Sources:** [README.md:156-185]()

---

## Integration Points

Applications interact with the library through three primary interfaces:

### 1. Event Handlers
Register callbacks for typed game events:
```go
p.RegisterEventHandler(func(e events.Kill) {
    // Handle kill event
})
```

### 2. Game State Queries
Access current game state at any point:
```go
state := p.GameState()
players := state.Participants().Playing()
grenades := state.GrenadeProjectiles()
```

### 3. Entity Property Bindings
Subscribe to low-level entity property changes:
```go
entity.Property("m_iHealth").OnUpdate(func(val st.PropertyValue) {
    // Handle health change
})
```

For complete API documentation, see [API Reference](#4).

**Sources:** [README.md:74-115](), [examples/print-events/print_events.go]()

---

## Next Steps

- **New users**: Start with [Getting Started](#2) for installation and basic usage
- **API reference**: See [API Reference](#4) for detailed method documentation  
- **Advanced usage**: Explore [Advanced Topics](#5) for protocol details and custom message handling
- **Examples**: Review [Examples and Use Cases](#6) for practical implementations
- **Contributors**: See [Development Guide](#7) for testing and contribution guidelines

---

