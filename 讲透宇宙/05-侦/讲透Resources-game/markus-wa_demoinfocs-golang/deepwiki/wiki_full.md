# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [README.md](README.md)
- [examples/README.md](examples/README.md)
- [examples/common.go](examples/common.go)
- [examples/entities/README.md](examples/entities/README.md)
- [examples/entities/entities.go](examples/entities/entities.go)
- [examples/net-messages/README.md](examples/net-messages/README.md)
- [examples/net-messages/netmessages.go](examples/net-messages/netmessages.go)
- [examples/print-events/print_events.go](examples/print-events/print_events.go)
- [examples/voice-capture/README.md](examples/voice-capture/README.md)
- [examples/web-assembly/README.md](examples/web-assembly/README.md)
- [pkg/demoinfocs/examples_test.go](pkg/demoinfocs/examples_test.go)

</details>



This page guides you through installing demoinfocs-golang and writing your first demo parser. It covers basic project setup, a simple event handler example, and introduces core concepts for parsing CS2 and CS:GO demo files. For details on the library's architecture and advanced features, see [Core Architecture](#3).

## Prerequisites

The library requires **Go 1.24 or later**. Download the latest version from [golang.org](https://golang.org/).

Sources: [README.md:52-55]()

## Installation

Install the library for Counter-Strike 2 demos:

```bash
go get -u github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs
```

For CS:GO demos, use version 3:

```bash
go get -u github.com/markus-wa/demoinfocs-golang/v3/pkg/demoinfocs
```

The library also supports parsing live CSTV+ broadcasts. See the [broadcast example](https://github.com/markus-wa/demoinfocs-golang/tree/master/examples/broadcasts) for details.

Sources: [README.md:20-31]()

## Project Setup

Create a new Go module project:

```bash
mkdir my-project
cd my-project
go mod init my-project
go get -u github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs
```

Sources: [README.md:59-68]()

## Basic Parsing Workflow

The following diagram shows the typical flow from user code to parsed demo data:

**Diagram: Basic Parsing Workflow — Key Code Entities**

```mermaid
flowchart TD
    DemoFile["demo.dem"]
    UserCode["main.go"]

    CreateParser["demoinfocs.NewParser(f)\nor demoinfocs.ParseFile(path, setupFn)"]
    RegisterHandlers["p.RegisterEventHandler(handler)\npkg/demoinfocs/parser_interface.go"]
    ParseMethod["p.ParseToEnd()\nor p.ParseNextFrame()"]

    Parser["Parser\npkg/demoinfocs/parser.go"]
    EventDispatch["EventDispatcher\n(github.com/markus-wa/godispatch)"]
    UserHandlers["User Handler\nfunc(e events.Kill)"]
    GameState["GameState\np.GameState()\npkg/demoinfocs/game_state.go"]

    UserCode --> DemoFile
    DemoFile --> CreateParser
    CreateParser --> Parser
    UserCode --> RegisterHandlers
    RegisterHandlers --> Parser
    UserCode --> ParseMethod
    ParseMethod --> Parser
    Parser --> EventDispatch
    EventDispatch --> UserHandlers
    Parser --> GameState
    GameState -.->|"p.GameState() in handler"| UserHandlers
```

Sources: [README.md:74-115](), [examples/print-events/print_events.go:1-90]()

## Your First Parser

### Example: Tracking Kills

The following example demonstrates basic event handling by printing all kills from a demo. This example is based on [examples/print-events/print_events.go:1-90]().

**Code Structure:**

1. Open the demo file using `os.Open`
2. Create a `Parser` instance with `demoinfocs.NewParser`
3. Register event handlers with `p.RegisterEventHandler`
4. Parse the demo with `p.ParseToEnd`

The complete example at [examples/print-events/print_events.go:15-68]() shows:

```go
p := demoinfocs.NewParser(f)
defer p.Close()

p.RegisterEventHandler(func(e events.Kill) {
    var hs string
    if e.IsHeadshot {
        hs = " (HS)"
    }
    var wallBang string
    if e.PenetratedObjects > 0 {
        wallBang = " (WB)"
    }
    fmt.Printf("%s <%v%s%s> %s\n", formatPlayer(e.Killer), e.Weapon, hs, wallBang, formatPlayer(e.Victim))
})

err = p.ParseToEnd()
```

**Output Example:**

```
xms <AK-47 (HS)> crisby
tiziaN <USP-S (HS)> Ex6TenZ
keev <AWP (HS) (WB)> to1nou
```

Sources: [README.md:74-131](), [examples/print-events/print_events.go:15-68](), [pkg/demoinfocs/examples_test.go:15-38]()

### Simplified Parsing with ParseFile

For simple use cases, `demoinfocs.ParseFile` provides a convenient wrapper:

```go
err := demoinfocs.ParseFile("/path/to/demo.dem", func(p demoinfocs.Parser) error {
    p.RegisterEventHandler(onKill)
    return nil
})
```

This function handles file opening, closing, and parsing automatically.

Sources: [README.md:106-114](), [pkg/demoinfocs/examples_test.go:30-37]()

## Event Registration

### Available Event Types

The library provides typed events for game actions. Common event types include:

| Event Category | Event Types | Purpose |
|---------------|-------------|---------|
| Combat | `events.Kill`, `events.WeaponFire`, `events.PlayerHurt` | Track combat actions |
| Round | `events.RoundStart`, `events.RoundEnd`, `events.RoundMVP` | Monitor round flow |
| Bomb | `events.BombPlanted`, `events.BombDefused`, `events.BombExplode` | Track bomb events |
| Chat | `events.ChatMessage` | Capture player communications |
| Player | `events.PlayerFlashed`, `events.PlayerDisconnected` | Monitor player state changes |
| Grenades | `events.GrenadeProjectileThrow`, `events.FlashExplode`, `events.InfernoStart` | Track grenade usage |

See the [godoc of the events package](https://pkg.go.dev/github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs/events) for the complete list.

Sources: [README.md:77-79](), [README.md:144-150]()

### Multiple Event Handlers

Register multiple handlers for different event types:

**Diagram: Event Handler Registration — Function and Type Names**

```mermaid
flowchart LR
    Parser["Parser\npkg/demoinfocs/parser.go"]

    KillHandler["func(e events.Kill)"]
    RoundHandler["func(e events.RoundEnd)"]
    ChatHandler["func(e events.ChatMessage)"]

    KillEvent["events.Kill\npkg/demoinfocs/events/events.go"]
    RoundEvent["events.RoundEnd\npkg/demoinfocs/events/events.go"]
    ChatEvent["events.ChatMessage\npkg/demoinfocs/events/events.go"]

    Parser -->|"p.RegisterEventHandler"| KillHandler
    Parser -->|"p.RegisterEventHandler"| RoundHandler
    Parser -->|"p.RegisterEventHandler"| ChatHandler

    KillEvent -.->|"dispatched"| KillHandler
    RoundEvent -.->|"dispatched"| RoundHandler
    ChatEvent -.->|"dispatched"| ChatHandler
```

The example at [examples/print-events/print_events.go:24-63]() demonstrates registering handlers for multiple event types:

- `CSVCMsg_ServerInfo` net message for map name
- `events.Kill` for kill events
- `events.RoundEnd` for round completion
- `events.ChatMessage` for chat messages
- `events.RankUpdate` for rank changes

Sources: [examples/print-events/print_events.go:24-63]()

## Parsing Control

### ParseToEnd vs ParseNextFrame

The library provides two parsing modes:

| Method | Description | Use Case |
|--------|-------------|----------|
| `ParseToEnd()` | Parses the entire demo in one call | Most common use case, simplest approach |
| `ParseNextFrame()` | Parses one frame at a time | Granular control, custom processing logic |

**ParseToEnd Example:**

[examples/print-events/print_events.go:66-67]() shows the standard approach:

```go
err = p.ParseToEnd()
checkError(err)
```

**ParseNextFrame Usage:**

For frame-by-frame control, repeatedly call `ParseNextFrame()` until parsing is complete. This is useful when you need synchronous processing or want to control parsing flow.

Sources: [examples/print-events/print_events.go:66-67]()

## Accessing Game State

### GameState Query API

The `Parser.GameState()` method provides access to the current game state at any point during parsing. This includes players, teams, equipment, grenades, and other game objects.

**Diagram: GameState Access Pattern — API Methods**

```mermaid
flowchart TD
    EventHandler["func(e events.RoundEnd)"]
    GetState["p.GameState()\nreturns GameState interface"]
    GameState["GameState\npkg/demoinfocs/game_state.go"]

    Teams["gs.TeamTerrorists()\ngs.TeamCounterTerrorists()\nreturns TeamState"]
    Players["gs.Participants()\nreturns Participants"]
    Grenades["gs.GrenadeProjectiles()\nreturns map[int]*common.GrenadeProjectile"]
    Bomb["gs.Bomb()\nreturns *common.Bomb"]

    EventHandler --> GetState
    GetState --> GameState
    GameState --> Teams
    GameState --> Players
    GameState --> Grenades
    GameState --> Bomb
```

**Example: Accessing Team Scores**

[examples/print-events/print_events.go:42-54]() demonstrates querying game state within an event handler:

```go
p.RegisterEventHandler(func(e events.RoundEnd) {
    gs := p.GameState()
    switch e.Winner {
    case common.TeamTerrorists:
        fmt.Printf("Round finished: winnerSide=T  ; score=%d:%d\n", 
            gs.TeamTerrorists().Score(), gs.TeamCounterTerrorists().Score())
    case common.TeamCounterTerrorists:
        fmt.Printf("Round finished: winnerSide=CT ; score=%d:%d\n", 
            gs.TeamCounterTerrorists().Score(), gs.TeamTerrorists().Score())
    }
})
```

Sources: [examples/print-events/print_events.go:42-54](), [README.md:145]()

### Key GameState Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `IngameTick()` | `int` | Current game tick |
| `TeamTerrorists()` / `TeamCounterTerrorists()` | `TeamState` | Team-specific state and statistics |
| `Participants()` | `Participants` | All players in the match |
| `GrenadeProjectiles()` | `map` | Active grenade projectiles |
| `Infernos()` | `map` | Active molotov/incendiary fires |
| `Bomb()` | `Bomb` | C4 bomb state |
| `Weapons()` | `map` | All weapons in the game |

For complete API details, see [GameState API](#4.2).

Sources: [README.md:145]()

## Configuration Options

### ParserConfig

For advanced use cases, `NewParserWithConfig` accepts a `ParserConfig` struct. Key configuration options include:

| Option | Type | Purpose |
|--------|------|---------|
| `MsgQueueBufferSize` | `int` | Size of message processing queue |
| `AdditionalNetMessageCreators` | `map[int]NetMessageCreator` | Register handlers for unhandled net messages |
| `DisableMimicSource1Events` | `bool` | Disable Source 1 compatibility events |

**Example: Custom Net Message Handling**

[examples/net-messages/netmessages.go:21-28]() demonstrates configuring a parser to handle `BSPDecal` messages:

```go
cfg := demoinfocs.DefaultParserConfig
cfg.AdditionalNetMessageCreators = map[int]demoinfocs.NetMessageCreator{
    int(msg.SVC_Messages_svc_BSPDecal): func() proto.Message {
        return new(msg.CSVCMsg_BSPDecal)
    },
}

p := demoinfocs.NewParserWithConfig(f, cfg)
```

For details on custom message handling, see [Custom Message Handling](#5.5).

Sources: [examples/net-messages/netmessages.go:21-28](), [examples/net-messages/README.md:27-51]()

## Example Projects

The library includes several complete examples demonstrating different use cases:

| Example | Location | Description |
|---------|----------|-------------|
| **print-events** | [examples/print-events]() | Basic event printing (kills, rounds, chat) |
| **heatmap** | [examples/heatmap]() | Generate heatmaps from player positions |
| **nade-trajectories** | [examples/nade-trajectories]() | Visualize grenade trajectories |
| **entities** | [examples/entities]() | Access unhandled entity data |
| **net-messages** | [examples/net-messages]() | Handle custom network messages |
| **mocking** | [examples/mocking]() | Unit testing with fake implementations |
| **web-assembly** | [examples/web-assembly]() | Use library in browser/Node.js |

Sources: [examples/README.md:1-17]()

## Common Patterns

### Pattern: Print All Events

[examples/print-events/print_events.go]() demonstrates the most common pattern - registering handlers for multiple event types and parsing to completion.

### Pattern: Custom Net Messages

[examples/net-messages/netmessages.go]() shows how to parse network messages not handled by default, such as bullet decals. This requires:

1. Configure `AdditionalNetMessageCreators` in `ParserConfig`
2. Register a typed handler with `RegisterNetMessageHandler`
3. Parse normally with `ParseToEnd` or `ParseNextFrame`

### Pattern: Entity Property Access

[examples/entities/entities.go:23-44]() demonstrates low-level entity access:

1. Wait for `events.DataTablesParsed`
2. Use `p.ServerClasses().FindByName()` to locate entity class
3. Register creation handlers with `OnEntityCreated`
4. Register property update handlers with `Property().OnUpdate`

For details on the entity system, see [Entity and Property System](#3.3).

Sources: [examples/print-events/print_events.go](), [examples/net-messages/netmessages.go](), [examples/entities/entities.go:23-44]()

## Error Handling

All parsing operations return errors that should be checked. Common error sources include:

- Invalid demo file format
- Corrupted demo data
- Unsupported demo version
- File I/O errors

Example error handling pattern from [examples/print-events/print_events.go:85-89]():

```go
func checkError(err error) {
    if err != nil {
        panic(err)
    }
}
```

For production code, handle errors more gracefully than panicking.

Sources: [examples/print-events/print_events.go:85-89](), [examples/common.go:26-30]()

## Next Steps

After completing this guide, explore:

- [Core Architecture](#3) - Understand the library's internal structure
- [Event System](#3.2) - Learn about event generation and dispatching
- [Game State Management](#3.4) - Deep dive into state tracking
- [Advanced Topics](#5) - Protocol details and low-level access
- [Examples and Use Cases](#6) - More complex usage patterns

For API documentation, see [Parser Interface](#4.1) and [Game State API](#4.2).

Sources: [README.md:134-156]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [README.md](README.md)
- [pkg/demoinfocs/datatables.go](pkg/demoinfocs/datatables.go)
- [pkg/demoinfocs/debug_on.go](pkg/demoinfocs/debug_on.go)
- [pkg/demoinfocs/demoinfocs_test.go](pkg/demoinfocs/demoinfocs_test.go)
- [pkg/demoinfocs/events/events.go](pkg/demoinfocs/events/events.go)
- [pkg/demoinfocs/examples_test.go](pkg/demoinfocs/examples_test.go)
- [pkg/demoinfocs/game_events.go](pkg/demoinfocs/game_events.go)
- [pkg/demoinfocs/game_events_test.go](pkg/demoinfocs/game_events_test.go)
- [pkg/demoinfocs/game_state.go](pkg/demoinfocs/game_state.go)
- [pkg/demoinfocs/net_messages.go](pkg/demoinfocs/net_messages.go)
- [pkg/demoinfocs/parser.go](pkg/demoinfocs/parser.go)
- [pkg/demoinfocs/parsing.go](pkg/demoinfocs/parsing.go)
- [pkg/demoinfocs/s2_commands.go](pkg/demoinfocs/s2_commands.go)
- [pkg/demoinfocs/stringtables.go](pkg/demoinfocs/stringtables.go)
- [test/default.golden](test/default.golden)

</details>



This document provides a comprehensive overview of the demoinfocs-golang library's core architecture, including the parsing pipeline, data flow, and major system components. It covers how CS:GO/CS2 demo files are processed from raw binary data into structured game state and events.

For detailed documentation of each subsystem, see the child pages: Parser System (3.1), Event System (3.2), Entity and Property System (3.3), and Game State Management (3.4). For complete API reference, see page 4. For advanced topics like custom message handling and the Source 2 demo format, see page 5.

## Architectural Overview

The demoinfocs-golang library follows a layered architecture designed to parse CS:GO/CS2 demo files and CSTV broadcasts into structured game data. The system is built around the `parser` struct which orchestrates all subsystems to transform low-level binary demo data through multiple processing stages into high-level game events and state information.

### Core Components and Data Flow

```mermaid
graph TB
    subgraph "Input Sources"
        DemoFile["io.Reader<br/>(Demo File)"]
        CSTVReader["cstv.Reader<br/>(Live Broadcast)"]
    end
    
    subgraph "Parser Core"
        parser["parser struct"]
        bitReader["bit.BitReader"]
        msgQueue["msgQueue chan any"]
        msgDispatcher["dp.Dispatcher"]
        eventDispatcher["dp.Dispatcher"]
    end
    
    subgraph "Protocol Processing"
        demoCommandMsgsCreators["demoCommandMsgsCreators map"]
        stParser["sendTableParser interface"]
        stringTables["[]*CSVCMsg_CreateStringTable"]
        gameEventDescs["map[int32]*CMsgSource1LegacyGameEventListDescriptorT"]
    end
    
    subgraph "State & Event Processing"
        gameState["*gameState"]
        gameEventHandler["gameEventHandler"]
        bindEntities["bindEntities()"]
        delayedEventHandlers["[]func()"]
    end
    
    subgraph "Data Models"
        PlayersByEntityID["playersByEntityID map[int]*Player"]
        PlayersByUserID["playersByUserID map[int]*Player"]
        weapons["weapons map[int]*Equipment"]
        grenadeProjectiles["grenadeProjectiles map[int]*GrenadeProjectile"]
        entities["entities map[int]st.Entity"]
    end
    
    DemoFile --> bitReader
    CSTVReader --> bitReader
    bitReader --> parser
    
    parser --> msgQueue
    msgQueue --> msgDispatcher
    
    msgDispatcher --> stParser
    msgDispatcher --> gameEventHandler
    msgDispatcher --> stringTables
    
    stParser --> bindEntities
    stringTables --> bindEntities
    gameEventHandler --> eventDispatcher
    
    bindEntities --> gameState
    gameState --> PlayersByEntityID
    gameState --> PlayersByUserID
    gameState --> weapons
    gameState --> grenadeProjectiles
    gameState --> entities
    
    parser --> delayedEventHandlers
    delayedEventHandlers --> eventDispatcher
```

The `parser` struct serves as the central coordinator, containing all major subsystems as fields. Key architectural components:

| Component | Type | Purpose |
|-----------|------|---------|
| `parser.bitReader` | `*bit.BitReader` | Low-level binary data reader |
| `parser.msgQueue` | `chan any` | Message queue for concurrent processing |
| `parser.msgDispatcher` | `*dp.Dispatcher` | Routes net messages to handlers |
| `parser.eventDispatcher` | `*dp.Dispatcher` | Routes game events to user handlers |
| `parser.stParser` | `sendTableParser` | Parses entity definitions and updates |
| `parser.gameState` | `*gameState` | Central repository of game state |
| `parser.gameEventHandler` | `gameEventHandler` | Processes game events from protobuf messages |

**Sources:** [pkg/demoinfocs/parser.go:96-137](), [pkg/demoinfocs/parser.go:525-582](), [pkg/demoinfocs/game_state.go:18-66]()

## Parsing Pipeline

The parsing pipeline processes demo data through well-defined stages, transforming binary data into structured game information. The core parsing loop is implemented in `parseFrame()` and orchestrated by `ParseToEnd()` or `ParseNextFrame()`.

### Frame Processing Sequence

```mermaid
sequenceDiagram
    participant User
    participant parser
    participant bitReader
    participant msgQueue
    participant msgDispatcher
    participant stParser
    participant gameEventHandler
    participant gameState
    participant eventDispatcher
    
    User->>parser: ParseToEnd()
    
    loop For each frame
        parser->>parser: parseFrame()
        parser->>bitReader: ReadVarInt32()
        bitReader-->>parser: EDemoCommands
        parser->>bitReader: ReadVarInt32() [tick]
        parser->>bitReader: ReadVarInt32() [size]
        parser->>bitReader: ReadBytes(size)
        bitReader-->>parser: message bytes
        
        parser->>parser: proto.Unmarshal()
        parser->>msgQueue: message
        parser->>msgQueue: frameParsedToken
        
        msgDispatcher->>msgQueue: Dequeue messages
        
        alt CDemoPacket
            msgDispatcher->>parser: handleDemoPacket()
            parser->>msgQueue: net messages
        end
        
        alt CSVCMsg_PacketEntities
            msgDispatcher->>stParser: OnPacketEntities()
            stParser->>gameState: Update entity properties
            stParser->>parser: Property callbacks
            parser->>eventDispatcher: Property-based events
        end
        
        alt CMsgSource1LegacyGameEvent
            msgDispatcher->>parser: handleGameEvent()
            parser->>gameEventHandler: dispatch()
            gameEventHandler->>eventDispatcher: Game events
        end
        
        alt frameParsedToken
            msgDispatcher->>parser: handleFrameParsed()
            parser->>parser: processFrameGameEvents()
            parser->>eventDispatcher: Delayed events
            parser->>eventDispatcher: FrameDone{}
        end
    end
    
    parser->>msgDispatcher: SyncAllQueues()
    parser-->>User: nil or error
```

**Demo Command Processing:**

The `parseFrame()` function reads demo commands from the binary stream and dispatches them based on type:

| Demo Command | Enum Value | Creator Function | Processing |
|--------------|------------|------------------|------------|
| `DEM_Stop` | `0` | N/A | Signals end of demo |
| `DEM_FileHeader` | `1` | `CDemoFileHeader` | Demo metadata |
| `DEM_FileInfo` | `2` | `CDemoFileInfo` | Playback info |
| `DEM_SendTables` | `7` | `CDemoSendTables` | Entity class definitions |
| `DEM_ClassInfo` | `8` | `CDemoClassInfo` | Server class info |
| `DEM_StringTables` | `9` | `CDemoStringTables` | String table data |
| `DEM_Packet` | `26` | `CDemoPacket` | Contains net messages |
| `DEM_SignonPacket` | `27` | `CDemoPacket` | Initial state packet |
| `DEM_FullPacket` | `13` | `CDemoFullPacket` | Full snapshot |

Each command is read with compression detection and queued to `msgQueue` for asynchronous processing.

**Message Queue Architecture:**

The parser uses a buffered channel `msgQueue` for asynchronous message processing:

```go
type parser struct {
    msgQueue chan any  // Queue of net-messages
    msgDispatcher *dp.Dispatcher  // Routes to handlers
    // ...
}
```

Buffer sizing strategy:
- **Auto-size**: When `MsgQueueBufferSize = -1`, queue size = demo tick count
- **Manual**: Explicit buffer size (0 = sequential processing)
- **Range**: Typically 50,000 to 500,000 for optimal performance

**Sources:** [pkg/demoinfocs/parsing.go:239-357](), [pkg/demoinfocs/parsing.go:111-152](), [pkg/demoinfocs/parsing.go:95-105](), [pkg/demoinfocs/parsing.go:218-237](), [pkg/demoinfocs/parser.go:96-137](), [pkg/demoinfocs/parser.go:584-587]()

### Message Processing Architecture

The system processes different message types through a registration-based dispatch system. During initialization in `NewParserWithConfig()`, handlers are registered via `msgDispatcher.RegisterHandler()`.

| Message Type | Handler Function | Registered At | Purpose |
|--------------|------------------|---------------|---------|
| `*msg.CMsgSource1LegacyGameEventList` | `handleGameEventList()` | [parser.go:558]() | Maps event IDs to descriptors |
| `*msg.CMsgSource1LegacyGameEvent` | `handleGameEvent()` | [parser.go:559]() | Game events (kills, rounds, etc.) |
| `*msg.CSVCMsg_ServerInfo` | `handleServerInfo()` | [parser.go:560]() | Tick rate and server metadata |
| `*msg.CSVCMsg_CreateStringTable` | `handleCreateStringTable()` | [parser.go:561]() | String table creation |
| `*msg.CSVCMsg_UpdateStringTable` | `handleUpdateStringTable()` | [parser.go:562]() | Player info and baseline updates |
| `*msg.CSVCMsg_SetConVar` | `handleSetConVar()` | [parser.go:563]() | Console variable changes |
| `*msg.CSVCMsg_ServerRankUpdate` | `handleServerRankUpdate()` | [parser.go:564]() | Player rank updates |
| `*msg.CUserMessageSayText` | `handleMessageSayText()` | [parser.go:565]() | Chat messages |
| `*msg.CUserMessageSayText2` | `handleMessageSayText2()` | [parser.go:566]() | Player chat messages |
| `*msg.CDemoSendTables` | `handleSendTables()` | [parser.go:567]() | Entity class definitions |
| `*msg.CDemoFileInfo` | `handleFileInfo()` | [parser.go:568]() | Demo metadata |
| `*msg.CDemoFileHeader` | `handleDemoFileHeader()` | [parser.go:569]() | Demo file header |
| `*msg.CDemoClassInfo` | `handleClassInfo()` | [parser.go:570]() | Entity class info |
| `*msg.CDemoStringTables` | `handleStringTables()` | [parser.go:571]() | String table data |
| `frameParsedToken` | `handleFrameParsed()` | [parser.go:572]() | Frame completion processing |
| `ingameTickNumber` | `gameState.handleIngameTickNumber()` | [parser.go:573]() | Tick number updates |

Additionally, the `stParser` interface handles entity-specific messages:
- `stParser.OnServerInfo()` - Registered at [parser.go:77]()
- `stParser.OnPacketEntities()` - Registered at [parser.go:78]()

**Sources:** [pkg/demoinfocs/parser.go:558-574](), [pkg/demoinfocs/parser.go:77-78](), [pkg/demoinfocs/game_events.go:18-24]()

## Entity Management System

The entity management system tracks all game objects and their properties through the SendTables protocol. This system bridges low-level entity data with high-level game objects.

### Entity Binding Architecture

The `bindEntities()` function establishes connections between low-level entity data and high-level game objects. It registers callbacks on `ServerClass` entities via the `OnEntityCreated()` method.

`bindEntities()` is called from `handleClassInfo()` in [pkg/demoinfocs/s2_commands.go:25-36]() after the `CDemoClassInfo` message has been processed by `stParser.OnDemoClassInfo()`. Immediately after `bindEntities()` returns, `events.DataTablesParsed` is dispatched, signaling that entity bindings are ready for use.

```
CDemoClassInfo received
    → stParser.OnDemoClassInfo()   (registers entity classes)
    → parser.bindEntities()        (registers OnEntityCreated callbacks)
    → eventDispatcher.Dispatch(events.DataTablesParsed{})
```

```mermaid
graph TB
    subgraph "bindEntities() Setup"
        bindEntities["bindEntities()"]
        bindTeamStates["bindTeamStates()"]
        bindBombSites["bindBombSites()"]
        bindPlayers["bindPlayers()"]
        bindWeapons["bindWeapons()"]
        bindBomb["bindBomb()"]
        bindGameRules["bindGameRules()"]
        bindHostages["bindHostages()"]
    end
    
    subgraph "ServerClass Registration"
        FindByName["stParser.ServerClasses().FindByName()"]
        OnEntityCreated["serverClass.OnEntityCreated(callback)"]
        PropertyOnUpdate["entity.Property().OnUpdate(callback)"]
        BindProperty["entity.BindProperty()"]
    end
    
    subgraph "Entity Classes to Game Objects"
        CCSPlayerController["'CCSPlayerController'<br/>→ bindNewPlayerController()"]
        CCSPlayerPawn["'CCSPlayerPawn'<br/>→ bindNewPlayerPawn()"]
        CC4["'CC4'<br/>→ bomb tracking"]
        CPlantedC4["'CPlantedC4'<br/>→ bomb events"]
        CCSTeam["'CCSTeam'<br/>→ tState/ctState"]
        WeaponClasses["Weapon classes<br/>→ bindWeaponS2()"]
        CInferno["'CInferno'<br/>→ bindNewInferno()"]
        CCSGameRulesProxy["'CCSGameRulesProxy'<br/>→ gameRules"]
    end
    
    subgraph "Game State Population"
        playersByEntityID["gameState.playersByEntityID"]
        weapons["gameState.weapons"]
        grenadeProjectiles["gameState.grenadeProjectiles"]
        infernos["gameState.infernos"]
        tState["gameState.tState"]
        ctState["gameState.ctState"]
        bomb["gameState.bomb"]
    end
    
    bindEntities --> bindTeamStates
    bindEntities --> bindPlayers
    bindEntities --> bindWeapons
    bindEntities --> bindBomb
    bindEntities --> bindGameRules
    
    bindTeamStates --> FindByName
    bindPlayers --> FindByName
    bindWeapons --> FindByName
    
    FindByName --> OnEntityCreated
    OnEntityCreated --> PropertyOnUpdate
    OnEntityCreated --> BindProperty
    
    OnEntityCreated --> CCSPlayerController
    OnEntityCreated --> CCSPlayerPawn
    OnEntityCreated --> CC4
    OnEntityCreated --> CPlantedC4
    OnEntityCreated --> CCSTeam
    OnEntityCreated --> WeaponClasses
    OnEntityCreated --> CInferno
    OnEntityCreated --> CCSGameRulesProxy
    
    CCSPlayerController --> playersByEntityID
    CCSPlayerPawn --> playersByEntityID
    WeaponClasses --> weapons
    CInferno --> infernos
    CCSTeam --> tState
    CCSTeam --> ctState
    CC4 --> bomb
    CPlantedC4 --> bomb
```

**Key Binding Functions:**

| Function | Purpose | Key Server Classes |
|----------|---------|-------------------|
| `bindTeamStates()` | Links team entities to `TeamState` | `"CCSTeam"` |
| `bindPlayers()` | Creates `Player` objects from controller/pawn entities | `"CCSPlayerController"`, `"CCSPlayerPawn"` |
| `bindWeapons()` | Tracks weapon entities | Classes with `m_iItemDefinitionIndex` |
| `bindBomb()` | Monitors bomb state and events | `"CC4"`, `"CPlantedC4"` |
| `bindGameRules()` | Tracks match rules and phase | `"CCSGameRulesProxy"` |
| `bindNewInferno()` | Tracks fire grenades | `"CInferno"` |
| `bindGrenadeProjectiles()` | Tracks grenade projectiles | Classes with `m_hThrower` property |

**Sources:** [pkg/demoinfocs/datatables.go:19-27](), [pkg/demoinfocs/datatables.go:237-294](), [pkg/demoinfocs/datatables.go:320-438](), [pkg/demoinfocs/datatables.go:625-657](), [pkg/demoinfocs/datatables.go:998-1023](), [pkg/demoinfocs/datatables.go:1043-1249]()

### Property Update System

Entity properties are continuously updated through property callbacks that maintain game state synchronization:

```mermaid
graph LR
    PropertyUpdate["Property Update"] --> PropertyCallback["OnUpdate Callback"]
    PropertyCallback --> StateUpdate["Update Game State"]
    PropertyCallback --> EventGeneration["Generate Events"]
    StateUpdate --> GameState["gameState"]
    EventGeneration --> EventDispatcher["eventDispatcher"]
```

Key property bindings from `datatables.go`:

| Property | Bound In | Effect |
|----------|----------|--------|
| `m_hOwnerEntity` (on CC4) | `bindBomb()` | Dispatches `BombPickup` / `BombDropped` |
| `m_bStartedArming` | `bindBomb()` | Dispatches `BombPlantBegin` / `BombPlantAborted` |
| `m_bBombTicking` | `bindBomb()` | Dispatches `BombExplode` |
| `m_hBombDefuser` | `bindBomb()` | Dispatches `BombDefuseStart` / `BombDefuseAborted` |
| `m_bBombDefused` | `bindBomb()` | Dispatches `BombDefused` |
| `m_iScore` | `bindTeamStates()` | Dispatches `ScoreUpdated` |
| `m_bFreezePeriod` | `bindGameRules()` | Dispatches `RoundFreezetimeChanged` |
| `m_gamePhase` | `bindGameRules()` | Dispatches `GamePhaseChanged` |
| `m_flFlashDuration` | `bindNewPlayerPawn()` | Tracks flash state; populates `flyingFlashbangs` |
| `m_pWeaponServices.m_hActiveWeapon` | `bindNewPlayerPawn()` | Resets `pl.IsReloading` |
| `m_bIsDefusing` | `bindNewPlayerPawn()` | Updates `pl.IsDefusing` |
| `m_nButtonDownMaskPrev` | `bindNewPlayerPawn()` | Dispatches `PlayerButtonsStateUpdate` |
| `m_hController` (on pawn) | `bindNewPlayerPawn()` | Links pawn entity to controller/player |

Position updates for bomb tracking use `entity.OnPositionUpdate()` rather than a named property binding.

**Sources:** [pkg/demoinfocs/datatables.go:466-518](), [pkg/demoinfocs/datatables.go:269-293](), [pkg/demoinfocs/datatables.go:58-91]()

## Event System Architecture

The event system provides a type-safe, decoupled mechanism for distributing game events using the `godispatch` library. Events originate from three sources: protobuf game event messages, entity property changes, and entity lifecycle events.

### Event Generation and Dispatching

```mermaid
graph TD
    subgraph "Event Sources"
        CMsgSource1LegacyGameEvent["CMsgSource1LegacyGameEvent<br/>protobuf messages"]
        PropertyOnUpdate["entity.Property().OnUpdate()"]
        OnEntityCreated["serverClass.OnEntityCreated()"]
        OnDestroy["entity.OnDestroy()"]
    end
    
    subgraph "gameEventHandler Processing"
        handleGameEvent["handleGameEvent()"]
        gameEventNameToHandler["gameEventNameToHandler<br/>map[string]gameEventHandlerFunc"]
        playerDeath["playerDeath() → events.Kill"]
        weaponFire["weaponFire() → events.WeaponFire"]
        roundEnd["roundEnd() → events.RoundEnd"]
        bombPlanted["bombPlanted() → events.BombPlanted"]
    end
    
    subgraph "Property-Based Events"
        BombCarrierChange["m_hOwnerEntity<br/>→ BombPickup/BombDropped"]
        FlashDuration["m_flFlashDuration<br/>→ PlayerFlashed"]
        TeamScore["m_iScore<br/>→ ScoreUpdated"]
        IsPlanting["m_bStartedArming<br/>→ BombPlantBegin"]
    end
    
    subgraph "Delayed Event Processing"
        delayedEventHandlers["delayedEventHandlers []func()"]
        handleFrameParsed["handleFrameParsed()"]
        processFrameGameEvents["processFrameGameEvents()"]
    end
    
    subgraph "Event Dispatcher"
        eventDispatcher["parser.eventDispatcher.Dispatch()"]
        RegisteredHandlers["User-registered handlers"]
    end
    
    CMsgSource1LegacyGameEvent --> handleGameEvent
    handleGameEvent --> gameEventNameToHandler
    gameEventNameToHandler --> playerDeath
    gameEventNameToHandler --> weaponFire
    gameEventNameToHandler --> roundEnd
    gameEventNameToHandler --> bombPlanted
    
    PropertyOnUpdate --> BombCarrierChange
    PropertyOnUpdate --> FlashDuration
    PropertyOnUpdate --> TeamScore
    PropertyOnUpdate --> IsPlanting
    
    playerDeath --> eventDispatcher
    weaponFire --> eventDispatcher
    roundEnd --> eventDispatcher
    bombPlanted --> eventDispatcher
    BombCarrierChange --> eventDispatcher
    FlashDuration --> delayedEventHandlers
    TeamScore --> eventDispatcher
    IsPlanting --> eventDispatcher
    
    delayedEventHandlers --> handleFrameParsed
    handleFrameParsed --> processFrameGameEvents
    processFrameGameEvents --> eventDispatcher
    
    eventDispatcher --> RegisteredHandlers
```

**Event Handler Registration:**

The `gameEventHandler` maintains a map of 70+ event type names to handler functions, created in `newGameEventHandler()`:

| Event Name | Handler | Resulting Event Type |
|------------|---------|---------------------|
| `"player_death"` | `playerDeath()` | `events.Kill` |
| `"weapon_fire"` | `weaponFire()` | `events.WeaponFire` |
| `"round_end"` | `roundEnd()` | `events.RoundEnd` |
| `"bomb_planted"` | `bombPlanted()` | `events.BombPlanted` |
| `"player_hurt"` | `playerHurt()` | `events.PlayerHurt` |
| `"player_blind"` | `playerBlind()` | `events.PlayerFlashed` |
| `"flashbang_detonate"` | `flashBangDetonate()` | `events.FlashExplode` |
| `"smokegrenade_detonate"` | `smokeGrenadeDetonate()` | `events.SmokeStart` |

**Delayed Event Mechanism:**

Some events must be delayed until the end of the tick to ensure all property updates are complete. These are queued in `delayedEventHandlers` and processed by `processFrameGameEvents()`. Two delay strategies exist in `newGameEventHandler()` [pkg/demoinfocs/game_events.go:108-136]():

- `delay(f)` — always delays the handler to end-of-tick
- `delayIfNoPlayers(f)` — delays only at the start of the demo before players are connected; otherwise processes immediately

Examples of delayed handlers: `bombBeginDefuse`, `bombPlanted`, `playerBlind`, `infernoStartBurn`, `decoyStarted`.

**CS2 Source 1 Event Mimic:**

CS2 (Source 2) demos may not include certain Source 1 game events (such as `round_start`, `round_end`, `bomb_*`). When `DisableMimicSource1Events` is `false` (the default), the parser generates these events by watching entity property changes in `datatables.go`. The `disableMimicSource1GameEvents` flag in the `parser` struct controls this behavior; when `true`, the parser relies exclusively on raw game event messages. This flag is checked throughout `datatables.go` and `game_events.go` before dispatching events.

**Sources:** [pkg/demoinfocs/game_events.go:67-249](), [pkg/demoinfocs/game_events.go:108-136](), [pkg/demoinfocs/parser.go:558-559](), [pkg/demoinfocs/parsing.go:363-368](), [pkg/demoinfocs/datatables.go:39-55](), [pkg/demoinfocs/datatables.go:269-293](), [pkg/demoinfocs/parser.go:121]()

## State Management

The `gameState` struct serves as the central repository for all current game information, maintaining synchronized state across all game objects. It is embedded in the `parser` and updated through entity bindings and event handlers.

### GameState Structure and Access

```mermaid
graph TB
    subgraph "gameState struct Fields"
        ingameTick["ingameTick int"]
        tState["tState common.TeamState"]
        ctState["ctState common.TeamState"]
        playersByUserID["playersByUserID<br/>map[int]*common.Player"]
        playersByEntityID["playersByEntityID<br/>map[int]*common.Player"]
        playersBySteamID32["playersBySteamID32<br/>map[uint32]*common.Player"]
        grenadeProjectiles["grenadeProjectiles<br/>map[int]*common.GrenadeProjectile"]
        infernos["infernos<br/>map[int]*common.Inferno"]
        weapons["weapons<br/>map[int]*common.Equipment"]
        entities["entities<br/>map[int]st.Entity"]
        bomb["bomb common.Bomb"]
        rules["rules gameRules"]
    end
    
    subgraph "GameState Interface Methods"
        IngameTick["IngameTick() int"]
        Team["Team(team) *TeamState"]
        Participants["Participants() Participants"]
        GrenadeProjectiles["GrenadeProjectiles() map"]
        Infernos["Infernos() map"]
        Weapons["Weapons() map"]
        Entities["Entities() map"]
        Bomb["Bomb() *Bomb"]
        Rules["Rules() GameRules"]
        TotalRoundsPlayed["TotalRoundsPlayed() int"]
        GamePhase["GamePhase() GamePhase"]
    end
    
    subgraph "Participants Interface"
        ByUserID["ByUserID() map[int]*Player"]
        ByEntityID["ByEntityID() map[int]*Player"]
        All["All() []*Player"]
        Playing["Playing() []*Player"]
        TeamMembers["TeamMembers(team) []*Player"]
        FindByHandle["FindByHandle64() *Player"]
    end
    
    ingameTick --> IngameTick
    tState --> Team
    ctState --> Team
    playersByUserID --> Participants
    playersByEntityID --> Participants
    grenadeProjectiles --> GrenadeProjectiles
    infernos --> Infernos
    weapons --> Weapons
    entities --> Entities
    bomb --> Bomb
    rules --> Rules
    
    Participants --> ByUserID
    Participants --> ByEntityID
    Participants --> All
    Participants --> Playing
    Participants --> TeamMembers
    Participants --> FindByHandle
```

**Key State Components:**

| Field | Type | Purpose |
|-------|------|---------|
| `ingameTick` | `int` | Current server tick number |
| `tState` / `ctState` | `common.TeamState` | Terrorist and CT team state |
| `playersByEntityID` | `map[int]*common.Player` | Players indexed by entity ID |
| `playersByUserID` | `map[int]*common.Player` | Players indexed by user ID |
| `playersBySteamID32` | `map[uint32]*common.Player` | Players indexed by SteamID32 |
| `grenadeProjectiles` | `map[int]*common.GrenadeProjectile` | Active grenade projectiles |
| `infernos` | `map[int]*common.Inferno` | Active fire grenades |
| `weapons` | `map[int]*common.Equipment` | All weapon entities |
| `entities` | `map[int]st.Entity` | All entities in the game |
| `bomb` | `common.Bomb` | Bomb state |
| `currentDefuser` | `*common.Player` | Player currently defusing |
| `currentPlanter` | `*common.Player` | Player currently planting |
| `rules` | `gameRules` | Game rules and ConVars |

**Initialization and Updates:**

The `gameState` is created in `newGameState()` and populated through four mechanisms:

| Mechanism | Entry Point | What It Updates |
|-----------|-------------|-----------------|
| Entity Binding | `bindEntities()` (via `handleClassInfo`) | Players, weapons, bomb, teams, grenades |
| String Tables | `handleCreateStringTable()` / `handleUpdateStringTable()` | Player name/SteamID via `rawPlayers` map |
| Game Events | `gameEventHandler` methods | Round state, planting/defusing flags |
| Property Callbacks | `entity.Property().OnUpdate()` | Bomb carrier, freeze time, game phase, flash state |

The `entities` map in `gameState` is maintained directly by `onEntity()` in [pkg/demoinfocs/net_messages.go:13-21](), which adds or removes entities as they are created or destroyed by `CSVCMsg_PacketEntities` updates.

**Sources:** [pkg/demoinfocs/game_state.go:18-66](), [pkg/demoinfocs/game_state.go:92-209](), [pkg/demoinfocs/game_state.go:225-253](), [pkg/demoinfocs/game_state.go:311-447]()

## Parser Configuration and Extension

The parser supports extensive configuration and extension through dependency injection and callback registration.

### Extension Points

```mermaid
graph LR
    subgraph "Parser Creation"
        ParserConfig["ParserConfig"]
        NewParser["NewParserWithConfig()"]
    end
    
    subgraph "Extension Mechanisms"
        EventHandlers["RegisterEventHandler()"]
        NetMsgHandlers["RegisterNetMessageHandler()"]
        AdditionalCreators["AdditionalNetMessageCreators"]
    end
    
    subgraph "Configuration Options"
        MsgQueueSize["MsgQueueBufferSize"]
        DisableMimic["DisableMimicSource1Events"]
        IgnorePanics["IgnorePacketEntitiesPanic"]
        Timeout["CSTVTimeout"]
    end
    
    ParserConfig --> NewParser
    NewParser --> EventHandlers
    NewParser --> NetMsgHandlers
    ParserConfig --> AdditionalCreators
    ParserConfig --> MsgQueueSize
    ParserConfig --> DisableMimic
    ParserConfig --> IgnorePanics
    ParserConfig --> Timeout
```

**Sources:** [pkg/demoinfocs/parser.go:471-521](), [pkg/demoinfocs/parser.go:525-582](), [pkg/demoinfocs/parser.go:260-268](), [pkg/demoinfocs/parser.go:282-291]()

The architecture provides multiple extension points for custom processing:
- **Event Handlers**: Custom functions for processing game events
- **Net Message Handlers**: Custom protobuf message processors  
- **Additional Message Creators**: Support for parsing unknown message types
- **Configuration Options**: Performance and behavior tuning

This layered architecture ensures separation of concerns while providing flexibility for different use cases, from simple event processing to complex game analysis applications.

---

# Page: Parser System

# Parser System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [README.md](README.md)
- [pkg/demoinfocs/debug_on.go](pkg/demoinfocs/debug_on.go)
- [pkg/demoinfocs/demoinfocs_test.go](pkg/demoinfocs/demoinfocs_test.go)
- [pkg/demoinfocs/examples_test.go](pkg/demoinfocs/examples_test.go)
- [pkg/demoinfocs/fake/parser.go](pkg/demoinfocs/fake/parser.go)
- [pkg/demoinfocs/fake/parser_test.go](pkg/demoinfocs/fake/parser_test.go)
- [pkg/demoinfocs/net_messages.go](pkg/demoinfocs/net_messages.go)
- [pkg/demoinfocs/parser.go](pkg/demoinfocs/parser.go)
- [pkg/demoinfocs/parser_interface.go](pkg/demoinfocs/parser_interface.go)
- [pkg/demoinfocs/parser_test.go](pkg/demoinfocs/parser_test.go)
- [pkg/demoinfocs/parsing.go](pkg/demoinfocs/parsing.go)
- [pkg/demoinfocs/stringtables.go](pkg/demoinfocs/stringtables.go)

</details>



The Parser System is the core component responsible for reading and interpreting CS:GO and CS2 demo files, converting binary demo data into structured events and game state updates. It handles frame-by-frame processing, network message parsing, and entity state management across both Source 1 (CS:GO) and Source 2 (CS2) demo formats.

For information about the events produced by the parser, see [Event System](#3.2). For details about entity management and SendTables, see [Entity Management](#3.3). For working with the parser's public API, see [Parser Interface](#4.1).

## Core Architecture

The parser system is built around several key components that work together to process demo files:

```mermaid
graph TD
    subgraph "Parser Core"
        parser["parser struct<br/>pkg/demoinfocs/parser.go<br/>Main implementation"]
        Parser["Parser interface<br/>Auto-generated from parser struct<br/>Public API contract"]
    end
    
    subgraph "Data Processing"
        bitReader["*bit.BitReader<br/>internal/bitread<br/>Low-level bit manipulation"]
        parseFrame["parseFrame()<br/>pkg/demoinfocs/parsing.go<br/>Frame parsing logic"]
        handleDemoPacket["handleDemoPacket()<br/>pkg/demoinfocs/s2_commands.go<br/>Network message extraction"]
    end
    
    subgraph "Message System"
        msgDispatcher["msgDispatcher<br/>*dp.Dispatcher<br/>Network message routing"]
        eventDispatcher["eventDispatcher<br/>*dp.Dispatcher<br/>Game event routing"]
        msgQueue["msgQueue<br/>chan any<br/>Message buffering"]
    end
    
    subgraph "Entity & State"
        stParser["stParser<br/>sendTableParser interface<br/>Entity definition parsing"]
        gameState["gameState<br/>*gameState struct<br/>Central state management"]
    end
    
    parser --> bitReader
    parser --> parseFrame
    parser --> msgDispatcher
    parser --> eventDispatcher
    parser --> stParser
    parser --> gameState
    
    parseFrame --> handleDemoPacket
    handleDemoPacket --> msgQueue
    msgQueue --> msgDispatcher
    
    Parser --> parser
```

Sources: [pkg/demoinfocs/parser.go:96-137](), [pkg/demoinfocs/parsing.go:242-354](), [pkg/demoinfocs/s2_commands.go:299-358]()

## Parser Lifecycle

The parser follows a structured lifecycle from initialization through demo processing:

```mermaid
sequenceDiagram
    participant User
    participant NewParser as "NewParser()<br/>NewParserWithConfig()"
    participant Parser as "parser struct"
    participant ParseHeader as "ParseHeader()"
    participant ParseToEnd as "ParseToEnd()<br/>ParseNextFrame()"
    participant Cleanup as "Close()"
    
    User->>NewParser: Create parser instance
    NewParser->>Parser: Initialize parser struct
    NewParser->>Parser: Setup msgDispatcher
    NewParser->>Parser: Setup eventDispatcher
    NewParser->>Parser: Register message handlers
    NewParser-->>User: Return Parser interface
    
    User->>ParseHeader: Parse demo header
    ParseHeader->>Parser: Read filestamp (HL2DEMO/PBDEMS2)
    ParseHeader->>Parser: Initialize sendTableParser
    ParseHeader->>Parser: Setup msgQueue buffer
    ParseHeader-->>User: Return DemoHeader
    
    User->>ParseToEnd: Parse entire demo
    loop Frame Processing
        ParseToEnd->>Parser: parseFrameS1() or parseFrameS2()
        Parser->>Parser: Read demo commands
        Parser->>Parser: Process network messages
        Parser->>Parser: Dispatch to handlers
    end
    ParseToEnd-->>User: Return error (if any)
    
    User->>Cleanup: Close resources
    Cleanup->>Parser: Close BitReader
    Cleanup->>Parser: Remove message queues
    Cleanup-->>User: Return error (if any)
```

Sources: [pkg/demoinfocs/parser.go:322-445](), [pkg/demoinfocs/parsing.go:48-105](), [pkg/demoinfocs/parsing.go:119-166]()

## Frame Processing Pipeline

Each demo frame is processed through a specific pipeline that varies based on the demo format:

```mermaid
graph TD
    FrameStart["Frame Start<br/>Read demo command"]
    
    subgraph "Source 1 Processing"
        S1Command["parseFrameS1()<br/>Read demoCommand byte"]
        S1Switch{Demo Command Type}
        S1Packet["dcPacket/dcSignon<br/>parsePacket()"]
        S1DataTables["dcDataTables<br/>Parse SendTables"]
        S1StringTables["dcStringTables<br/>Parse string tables"]
        S1Stop["dcStop<br/>End parsing"]
    end
    
    subgraph "Source 2 Processing"
        S2Command["parseFrameS2()<br/>Read EDemoCommands"]
        S2Switch{Demo Command Type}
        S2Packet["DEM_Packet<br/>handleDemoPacket()"]
        S2SendTables["DEM_SendTables<br/>handleSendTables()"]
        S2ClassInfo["DEM_ClassInfo<br/>handleClassInfo()"]
        S2Stop["DEM_Stop<br/>End parsing"]
    end
    
    subgraph "Common Processing"
        MsgProcessing["Message Processing<br/>Network message parsing"]
        EntityUpdates["Entity Updates<br/>SendTable processing"]
        EventDispatch["Event Dispatch<br/>Game events & net messages"]
        FrameEnd["Frame End<br/>handleFrameParsed()"]
    end
    
    FrameStart --> S1Command
    FrameStart --> S2Command
    
    S1Command --> S1Switch
    S1Switch --> S1Packet
    S1Switch --> S1DataTables
    S1Switch --> S1StringTables
    S1Switch --> S1Stop
    
    S2Command --> S2Switch
    S2Switch --> S2Packet
    S2Switch --> S2SendTables
    S2Switch --> S2ClassInfo
    S2Switch --> S2Stop
    
    S1Packet --> MsgProcessing
    S2Packet --> MsgProcessing
    S1DataTables --> EntityUpdates
    S2SendTables --> EntityUpdates
    S2ClassInfo --> EntityUpdates
    
    MsgProcessing --> EventDispatch
    EntityUpdates --> EventDispatch
    EventDispatch --> FrameEnd
```

Sources: [pkg/demoinfocs/parsing.go:248-315](), [pkg/demoinfocs/parsing.go:338-412](), [pkg/demoinfocs/parsing.go:536-545]()

## Message Dispatching System

The parser uses a dual-dispatcher architecture for handling different types of messages:

| Component | Purpose | Queue Type | Handler Registration |
|-----------|---------|------------|---------------------|
| `msgDispatcher` | Network messages (CSVCMsg_*, CNETMsg_*) | `msgQueue chan any` | `RegisterNetMessageHandler()` |
| `eventDispatcher` | Game events (events.*) | Direct dispatch | `RegisterEventHandler()` |

```mermaid
graph LR
    subgraph "Message Sources"
        NetMsgs["Network Messages<br/>parsePacket()<br/>handleDemoPacket()"]
        GameEvents["Game Events<br/>handleGameEvent()<br/>handleGameEventS2()"]
    end
    
    subgraph "Dispatching Layer"
        MsgQueue["msgQueue<br/>chan any<br/>Buffered channel"]
        MsgDispatcher["msgDispatcher<br/>*dp.Dispatcher<br/>Async processing"]
        EventDispatcher["eventDispatcher<br/>*dp.Dispatcher<br/>Sync processing"]
    end
    
    subgraph "Handler Layer"
        NetHandlers["Net Message Handlers<br/>RegisterNetMessageHandler()"]
        EventHandlers["Event Handlers<br/>RegisterEventHandler()"]
        InternalHandlers["Internal Handlers<br/>Pre-registered handlers"]
    end
    
    NetMsgs --> MsgQueue
    MsgQueue --> MsgDispatcher
    GameEvents --> EventDispatcher
    
    MsgDispatcher --> NetHandlers
    MsgDispatcher --> InternalHandlers
    EventDispatcher --> EventHandlers
```

The parser pre-registers internal handlers for essential message types:

- `handleGameEventList` - Game event definitions
- `handleGameEvent` - Individual game events  
- `handleServerInfo` - Server configuration
- `handleCreateStringTable` / `handleUpdateStringTable` - String table management
- `handleSendTables` - Entity class definitions
- `handleClassInfo` - Entity class mapping
- `handleFileInfo` - Demo file metadata
- `stParser.OnServerInfo` / `stParser.OnPacketEntities` - Entity state updates

Sources: [pkg/demoinfocs/parser.go:558-574](), [pkg/demoinfocs/s2_commands.go:18-36](), [pkg/demoinfocs/stringtables.go:172-189]()

## Source Format Handling

The parser automatically detects and handles both Source 1 (CS:GO) and Source 2 (CS2) demo formats:

```mermaid
graph TD
    ParseHeader["ParseHeader()<br/>Read first 8 bytes"]
    FormatCheck{Filestamp Check}
    
    subgraph "Source 1 (CS:GO)"
        S1Init["HL2DEMO detected<br/>Initialize Source 1 parser"]
        S1Parser["st.NewSendTableParser()<br/>Source 1 SendTables"]
        S1Frames["parseFrameS1()<br/>demoCommand processing"]
        S1NetMsgs["defaultNetMessageCreators<br/>Source 1 message types"]
    end
    
    subgraph "Source 2 (CS2)"
        S2Init["PBDEMS2 detected<br/>Initialize Source 2 parser"]
        S2Parser["sendtables2.NewParser()<br/>Source 2 SendTables"]
        S2Frames["parseFrameS2()<br/>EDemoCommands processing"]
        S2NetMsgs["netMsgCreators, svcMsgCreators<br/>Source 2 message types"]
    end
    
    InvalidFormat["ErrInvalidFileType<br/>Return error"]
    
    ParseHeader --> FormatCheck
    FormatCheck -->|"HL2DEMO"| S1Init
    FormatCheck -->|"PBDEMS2"| S2Init
    FormatCheck -->|Other| InvalidFormat
    
    S1Init --> S1Parser
    S1Init --> S1Frames
    S1Init --> S1NetMsgs
    
    S2Init --> S2Parser
    S2Init --> S2Frames
    S2Init --> S2NetMsgs
```

Key differences between Source 1 and Source 2 processing:

| Aspect | Source 1 (HL2DEMO) | Source 2 (PBDEMS2) |
|--------|---------------------|---------------------|
| **Frame parsing** | `parseFrameS1()` with `demoCommand` enum | `parseFrameS2()` with `EDemoCommands` protobuf |
| **SendTables** | `st.NewSendTableParser()` | `sendtables2.NewParser()` |
| **Compression** | No frame compression | Snappy compression support |
| **Message creators** | `defaultNetMessageCreators` map | Multiple creator maps by message type |
| **Entity handling** | Direct entity manipulation | Entity callbacks via `OnEntity()` |

Sources: [pkg/demoinfocs/parsing.go:52-95](), [pkg/demoinfocs/parsing.go:415-426](), [pkg/demoinfocs/s2_commands.go:39-271]()

## Configuration and Extensibility

The parser supports extensive configuration through `ParserConfig`:

```mermaid
graph TD
    subgraph "Core Configuration"
        MsgBuffer["MsgQueueBufferSize<br/>int - Message queue capacity<br/>-1 = auto-size"]
        AdditionalCreators["AdditionalNetMessageCreators<br/>map[int]NetMessageCreator<br/>Custom message parsing"]
        Format["Format<br/>DemoFormat - File vs CSTV"]
    end
    
    subgraph "Error Handling"
        BombsiteError["IgnoreErrBombsiteIndexNotFound<br/>bool - Bombsite error tolerance"]
        PacketPanic["IgnorePacketEntitiesPanic<br/>bool - POV demo workaround"]
    end
    
    subgraph "Source 2 Specific"
        MimicEvents["DisableMimicSource1Events<br/>bool - Disable S1 event mimicking"]
        FallbackEvents["Source2FallbackGameEventListBin<br/>[]byte - sv_hibernate_when_empty fix"]
        CSTVTimeout["CSTVTimeout<br/>time.Duration - Stream timeout"]
    end
    
    subgraph "Parser Creation"
        NewParser["NewParser(io.Reader)<br/>Uses DefaultParserConfig"]
        NewParserWithConfig["NewParserWithConfig()<br/>Custom configuration"]
        NewCSTVParser["NewCSTVBroadcastParser()<br/>CSTV-specific creation"]
    end
    
    subgraph "Runtime Behavior"
        AutoSizing["msgQueueSize()<br/>Auto-size: 50k-500k based on ticks"]
        initMsgQueue["initMsgQueue(int)<br/>Create buffered channel"]
        PanicHandler["dispatcherCfg.PanicHandler<br/>Error recovery mechanism"]
    end
    
    NewParser --> MsgBuffer
    NewParserWithConfig --> MsgBuffer
    NewParserWithConfig --> AdditionalCreators
    NewParserWithConfig --> BombsiteError
    NewParserWithConfig --> PacketPanic
    NewParserWithConfig --> MimicEvents
    NewParserWithConfig --> FallbackEvents
    
    NewCSTVParser --> Format
    NewCSTVParser --> CSTVTimeout
    
    MsgBuffer --> AutoSizing
    AutoSizing --> initMsgQueue
    NewParserWithConfig --> PanicHandler
```

Configuration details:

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `MsgQueueBufferSize` | `int` | `-1` | Queue capacity; -1 = auto-size |
| `AdditionalNetMessageCreators` | `map[int]NetMessageCreator` | `nil` | Custom message type parsing |
| `IgnoreErrBombsiteIndexNotFound` | `bool` | `false` | Tolerate missing bombsite indices |
| `DisableMimicSource1Events` | `bool` | `false` | Disable S1 event compatibility |
| `IgnorePacketEntitiesPanic` | `bool` | `false` | POV demo error recovery |
| `Format` | `DemoFormat` | `DemoFormatFile` | Input source type |
| `CSTVTimeout` | `time.Duration` | `10s` | CSTV broadcast timeout |

Sources: [pkg/demoinfocs/parser.go:471-521](), [pkg/demoinfocs/parsing.go:98-108](), [pkg/demoinfocs/parser.go:584-587]()

# Parser System

The Parser System is the core component responsible for reading and interpreting CS:GO and CS2 demo files, converting binary demo data into structured events and game state updates. It handles frame-by-frame processing, network message parsing, and entity state management across both Source 1 (CS:GO) and Source 2 (CS2) demo formats.

For information about the events produced by the parser, see [Event System](#3.2). For details about entity management and SendTables, see [Entity Management](#3.3). For working with the parser's public API, see [Parser Interface](#4.1).

## Core Architecture

The parser system is built around several key components that work together to process demo files:

```mermaid
graph TD
    subgraph "Parser Core"
        Parser["parser struct<br/>pkg/demoinfocs/parser.go<br/>Main parser implementation"]
        ParserInterface["Parser interface<br/>pkg/demoinfocs/parser_interface.go<br/>Public API contract"]
    end
    
    subgraph "Data Processing"
        BitReader["BitReader<br/>internal/bitread/bitread.go<br/>Low-level bit manipulation"]
        Parsing["parsing.go<br/>pkg/demoinfocs/parsing.go<br/>Frame parsing logic"]
        NetMessages["net_messages.go<br/>Network message handlers"]
        S2Commands["s2_commands.go<br/>Source 2 specific parsing"]
    end
    
    subgraph "Message System"
        MsgDispatcher["msgDispatcher<br/>*dp.Dispatcher<br/>Network message routing"]
        EventDispatcher["eventDispatcher<br/>*dp.Dispatcher<br/>Game event routing"]
        MsgQueue["msgQueue<br/>chan any<br/>Message buffering"]
    end
    
    subgraph "Entity System"
        SendTableParser["sendTableParser<br/>sendtables/st_parser.go<br/>Entity definition parsing"]
        GameState["gameState<br/>Central state management"]
    end
    
    Parser --> BitReader
    Parser --> Parsing
    Parser --> MsgDispatcher
    Parser --> EventDispatcher
    Parser --> SendTableParser
    Parser --> GameState
    
    Parsing --> NetMessages
    Parsing --> S2Commands
    MsgDispatcher --> MsgQueue
    NetMessages --> SendTableParser
    S2Commands --> SendTableParser
    
    ParserInterface --> Parser
```

Sources: [pkg/demoinfocs/parser.go:67-109](), [pkg/demoinfocs/parser_interface.go:14-37](), [pkg/demoinfocs/parsing.go:1-24]()

## Parser Lifecycle

The parser follows a structured lifecycle from initialization through demo processing:

```mermaid
sequenceDiagram
    participant User
    participant NewParser as "NewParser()<br/>NewParserWithConfig()"
    participant parser as "parser struct"
    participant parseHeader as "parseHeader()"
    participant ParseToEnd as "ParseToEnd()<br/>ParseNextFrame()"
    participant Close as "Close()"
    
    User->>NewParser: "Create parser instance"
    NewParser->>parser: "Initialize parser struct"
    NewParser->>parser: "Setup msgDispatcher & eventDispatcher"
    NewParser->>parser: "Register internal handlers"
    NewParser->>parser: "Initialize gameState"
    NewParser-->>User: "Return Parser interface"
    
    User->>ParseToEnd: "Parse entire demo"
    ParseToEnd->>parseHeader: "parseHeader() if not done"
    parseHeader->>parser: "Read filestamp (PBDEMS2)"
    parseHeader->>parser: "Initialize sendtablescs2.NewParser()"
    parseHeader->>parser: "Setup msgQueue buffer"
    
    loop Frame Processing
        ParseToEnd->>parser: "parseFrame()"
        parser->>parser: "Read EDemoCommands"
        parser->>parser: "Process CDemoPacket messages"
        parser->>parser: "Dispatch to handlers"
        parser->>parser: "handleFrameParsed()"
    end
    ParseToEnd-->>User: "Return error (if any)"
    
    User->>Close: "Close resources"
    Close->>parser: "Close bitReader"
    Close->>parser: "RemoveAllQueues()"
    Close-->>User: "Return error (if any)"
```

Sources: [pkg/demoinfocs/parser.go:525-582](), [pkg/demoinfocs/parsing.go:45-96](), [pkg/demoinfocs/parsing.go:114-155]()

## Frame Processing Pipeline

Each demo frame is processed through a structured pipeline for Source 2 (CS2) demos:

```mermaid
graph TD
    FrameStart["parseFrame()<br/>Read EDemoCommands"]
    
    ReadCommand["Read cmd = EDemoCommands<br/>Check for compression"]
    ReadTickSize["Read tick & size<br/>Handle CSTV vs file format"]
    
    CommandSwitch{"Demo Command Type"}
    
    DemoPacket["DEM_Packet<br/>handleDemoPacket()"]
    DemoSendTables["DEM_SendTables<br/>handleSendTables()"]
    DemoClassInfo["DEM_ClassInfo<br/>handleClassInfo()"]
    DemoFileHeader["DEM_FileHeader<br/>handleDemoFileHeader()"]
    DemoFullPacket["DEM_FullPacket<br/>Process StringTable + Packet"]
    DemoStop["DEM_Stop<br/>Return false (end parsing)"]
    
    subgraph "Message Processing"
        ExtractNetMsgs["Extract network messages<br/>Sort by priority"]
        DispatchMsgs["Dispatch to msgQueue<br/>Route to handlers"]
    end
    
    subgraph "Frame Completion"
        FrameParsedToken["Queue frameParsedToken"]
        HandleFrameParsed["handleFrameParsed()<br/>Process delayed events"]
        FrameDone["Dispatch FrameDone event"]
    end
    
    FrameStart --> ReadCommand
    ReadCommand --> ReadTickSize
    ReadTickSize --> CommandSwitch
    
    CommandSwitch --> DemoPacket
    CommandSwitch --> DemoSendTables
    CommandSwitch --> DemoClassInfo
    CommandSwitch --> DemoFileHeader
    CommandSwitch --> DemoFullPacket
    CommandSwitch --> DemoStop
    
    DemoPacket --> ExtractNetMsgs
    DemoFullPacket --> ExtractNetMsgs
    ExtractNetMsgs --> DispatchMsgs
    
    DemoSendTables --> FrameParsedToken
    DemoClassInfo --> FrameParsedToken
    DemoFileHeader --> FrameParsedToken
    DispatchMsgs --> FrameParsedToken
    
    FrameParsedToken --> HandleFrameParsed
    HandleFrameParsed --> FrameDone
```

Sources: [pkg/demoinfocs/parsing.go:242-354](), [pkg/demoinfocs/parsing.go:360-365](), [pkg/demoinfocs/s2_commands.go:299-358]()

## Message Dispatching System

The parser uses a dual-dispatcher architecture for handling different types of messages:

| Component | Purpose | Queue Type | Handler Registration |
|-----------|---------|------------|---------------------|
| `msgDispatcher` | Network messages (CSVCMsg_*, CNETMsg_*) | `msgQueue chan any` | `RegisterNetMessageHandler()` |
| `eventDispatcher` | Game events (events.*) | Direct dispatch | `RegisterEventHandler()` |

```mermaid
graph LR
    subgraph "Message Sources"
        NetMsgs["Network Messages<br/>parsePacket()<br/>handleDemoPacket()"]
        GameEvents["Game Events<br/>handleGameEvent()<br/>handleGameEventS2()"]
    end
    
    subgraph "Dispatching Layer"
        MsgQueue["msgQueue<br/>chan any<br/>Buffered channel"]
        MsgDispatcher["msgDispatcher<br/>*dp.Dispatcher<br/>Async processing"]
        EventDispatcher["eventDispatcher<br/>*dp.Dispatcher<br/>Sync processing"]
    end
    
    subgraph "Handler Layer"
        NetHandlers["Net Message Handlers<br/>RegisterNetMessageHandler()"]
        EventHandlers["Event Handlers<br/>RegisterEventHandler()"]
        InternalHandlers["Internal Handlers<br/>Pre-registered handlers"]
    end
    
    NetMsgs --> MsgQueue
    MsgQueue --> MsgDispatcher
    GameEvents --> EventDispatcher
    
    MsgDispatcher --> NetHandlers
    MsgDispatcher --> InternalHandlers
    EventDispatcher --> EventHandlers
```

The parser pre-registers internal handlers for essential message types:

- `handlePacketEntitiesS1` / `handlePacketEntitiesS2` - Entity state updates
- `handleGameEventList` / `handleGameEventListS2` - Game event definitions
- `handleServerInfo` / `handleServerInfoS2` - Server configuration
- `handleCreateStringTable*` / `handleUpdateStringTable*` - String table management

Sources: [pkg/demoinfocs/parser.go:406-436](), [pkg/demoinfocs/parser.go:238-269](), [pkg/demoinfocs/net_messages.go:1-254]()

## Demo Format and Input Sources

The parser supports Source 2 (CS2) demos from multiple input sources:

```mermaid
graph TD
    InputSources["Input Sources"]
    
    subgraph "Demo File Format"
        DemoFile["Demo Files (.dem)<br/>DemoFormatFile"]
        FileParsing["bit.NewLargeBitReader()<br/>File-optimized reading"]
    end
    
    subgraph "CSTV Broadcast Format"
        CSTVBroadcast["Live CSTV Streams<br/>DemoFormatCSTVBroadcast"]
        CSTVParsing["bit.NewSmallBitReader()<br/>Stream-optimized reading"]
        CSTVReader["cstv.NewReader()<br/>HTTP-based stream reader"]
    end
    
    subgraph "Format Detection"
        parseHeader["parseHeader()<br/>Read filestamp"]
        FormatCheck{"Filestamp Check"}
        PBDEMS2["PBDEMS2 detected<br/>Source 2 format"]
        HL2DEMO["HL2DEMO detected<br/>CS:GO no longer supported"]
        InvalidFormat["ErrInvalidFileType<br/>Unknown format"]
    end
    
    subgraph "Source 2 Processing"
        S2Parser["sendtablescs2.NewParser()<br/>Entity processing"]
        S2Commands["EDemoCommands<br/>Frame command processing"]
        SnappyDecompression["Snappy decompression<br/>Compressed frames"]
        NetMsgCreators["Multiple message creator maps<br/>by message type range"]
    end
    
    InputSources --> DemoFile
    InputSources --> CSTVBroadcast
    
    DemoFile --> FileParsing
    CSTVBroadcast --> CSTVReader
    CSTVReader --> CSTVParsing
    
    FileParsing --> parseHeader
    CSTVParsing --> parseHeader
    
    parseHeader --> FormatCheck
    FormatCheck -->|"PBDEMS2"| PBDEMS2
    FormatCheck -->|"HL2DEMO"| HL2DEMO
    FormatCheck -->|"Other"| InvalidFormat
    
    PBDEMS2 --> S2Parser
    PBDEMS2 --> S2Commands
    PBDEMS2 --> SnappyDecompression
    PBDEMS2 --> NetMsgCreators
```

Key format characteristics:

| Aspect | CS2 Demo Files | CSTV Broadcasts |
|--------|----------------|-----------------|
| **Filestamp** | `PBDEMS2` | `PBDEMS2` (set internally) |
| **BitReader** | `NewLargeBitReader()` | `NewSmallBitReader()` |
| **Frame format** | `EDemoCommands` with VarInt32 | `EDemoCommands` with Int(32) |
| **Compression** | Snappy decompression support | Snappy decompression support |
| **Tick handling** | Standard tick format | CSTV-specific tick format |

Sources: [pkg/demoinfocs/parsing.go:45-96](), [pkg/demoinfocs/parser.go:359-380](), [pkg/demoinfocs/s2_commands.go:38-271]()

## Configuration and Extensibility

The parser supports extensive configuration through `ParserConfig`:

```mermaid
graph TD
    subgraph "Configuration Options"
        MsgBuffer["MsgQueueBufferSize<br/>Message queue capacity"]
        NetCreators["AdditionalNetMessageCreators<br/>Custom message parsing"]
        EncryptionKey["NetMessageDecryptionKey<br/>MM demo decryption"]
        ErrorHandling["IgnoreErrBombsiteIndexNotFound<br/>Error tolerance"]
        S2Options["DisableMimicSource1Events<br/>Source2FallbackGameEventListBin<br/>IgnorePacketEntitiesPanic"]
    end
    
    subgraph "Parser Creation"
        NewParser["NewParser()<br/>Uses DefaultParserConfig"]
        NewParserWithConfig["NewParserWithConfig()<br/>Custom configuration"]
        DefaultConfig["DefaultParserConfig<br/>MsgQueueBufferSize: -1"]
    end
    
    subgraph "Runtime Adaptation"
        AutoBuffer["Automatic buffer sizing<br/>msgQueueSize() based on ticks"]
        QueueInit["initMsgQueue()<br/>Channel creation"]
    end
    
    NewParser --> DefaultConfig
    NewParserWithConfig --> MsgBuffer
    NewParserWithConfig --> NetCreators
    NewParserWithConfig --> EncryptionKey
    NewParserWithConfig --> ErrorHandling
    NewParserWithConfig --> S2Options
    
    DefaultConfig --> AutoBuffer
    MsgBuffer --> QueueInit
    AutoBuffer --> QueueInit
```

The parser automatically adjusts buffer sizes based on demo characteristics, with size calculations in `msgQueueSize()` ranging from 50,000 to 500,000 entries based on the number of ticks.

Sources: [pkg/demoinfocs/parser.go:330-374](), [pkg/demoinfocs/parsing.go:107-117](), [pkg/demoinfocs/parser.go:447-450]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [README.md](README.md)
- [examples/entities/README.md](examples/entities/README.md)
- [examples/entities/entities.go](examples/entities/entities.go)
- [examples/net-messages/README.md](examples/net-messages/README.md)
- [examples/net-messages/netmessages.go](examples/net-messages/netmessages.go)
- [examples/print-events/print_events.go](examples/print-events/print_events.go)
- [pkg/demoinfocs/datatables.go](pkg/demoinfocs/datatables.go)
- [pkg/demoinfocs/events/events.go](pkg/demoinfocs/events/events.go)
- [pkg/demoinfocs/examples_test.go](pkg/demoinfocs/examples_test.go)
- [pkg/demoinfocs/game_events.go](pkg/demoinfocs/game_events.go)
- [pkg/demoinfocs/game_events_test.go](pkg/demoinfocs/game_events_test.go)
- [pkg/demoinfocs/game_state.go](pkg/demoinfocs/game_state.go)
- [test/default.golden](test/default.golden)

</details>



This page documents the event dispatching architecture, the event types defined in the `events` package, how `game_events.go` translates raw demo data into structured event types, and how to register and unregister handlers on the parser. For parser internals and frame processing, see [Parser System](#3.1). For the entity and property system that feeds some events, see [Entity and Property System](#3.3).

---

## Overview

The event system is the primary way consumers interact with demo data. As the parser processes frames, it produces typed Go structs and delivers them to registered handler functions. Events originate from two distinct internal pipelines:

1. **Game Event Pipeline** — Raw `CMsgSource1LegacyGameEvent` protobuf messages from the demo stream, translated in `game_events.go`
2. **Entity Update Pipeline** — Sendtables entity property changes, handled by callback closures in `datatables.go`

Both pipelines converge on a single `eventDispatcher`, which delivers events to all matching registered handlers.

**Event Pipeline Architecture**

```mermaid
flowchart TD
    subgraph "Raw Demo Input"
        GE["CMsgSource1LegacyGameEvent\n(protobuf)"]
        EU["Sendtables entity\nproperty updates"]
    end

    subgraph "game_events.go"
        HGE["handleGameEvent()"]
        GENH["gameEventHandler\n.gameEventNameToHandler map"]
        DEL["delay() /\ndelayIfNoPlayers()"]
        DLST["parser\n.delayedEventHandlers slice"]
    end

    subgraph "datatables.go"
        DT["OnEntityCreated /\nOnUpdate callbacks"]
    end

    subgraph "Dispatcher"
        ED["eventDispatcher.Dispatch(event)"]
    end

    subgraph "User Code"
        REH["RegisterEventHandler(\nfunc(events.X))"]
        GGE["GenericGameEvent\nhandlers"]
    end

    GE --> HGE
    HGE --> GENH
    GENH -->|"immediate"| ED
    GENH -->|"deferred"| DEL
    DEL --> DLST
    DLST -->|"end of tick"| ED
    EU --> DT
    DT --> ED
    ED --> REH
    ED --> GGE
```

Sources: [pkg/demoinfocs/game_events.go:25-65](), [pkg/demoinfocs/datatables.go:19-27]()

---

## Registering and Unregistering Handlers

Handlers are registered on the `Parser` interface using `RegisterEventHandler`. The function accepts any `func(T)` where `T` is a concrete event type from the `events` package. The dispatcher uses the parameter type to route events to the correct handlers.

```go
// Register a handler — returns a HandlerIdentifier for later removal
id := p.RegisterEventHandler(func(e events.Kill) {
    fmt.Println(e.Killer.Name, "killed", e.Victim.Name)
})

// Unregister the handler by ID
p.UnregisterEventHandler(id)
```

| Method | Description |
|--------|-------------|
| `RegisterEventHandler(handler)` | Registers a typed handler; returns a `dispatch.HandlerIdentifier` |
| `UnregisterEventHandler(id)` | Removes the handler with the given identifier |

- Multiple handlers for the same event type can be registered simultaneously.
- A single handler registered for `events.GenericGameEvent` receives every game event regardless of type, along with raw key/value data.
- `events.ParserWarn` is dispatched for non-fatal parsing issues and can be used as a diagnostic hook.

Sources: [examples/print-events/print_events.go:29-63](), [pkg/demoinfocs/events/events.go:606-617]()

---

## Game Event Pipeline (game_events.go)

The `gameEventHandler` struct in `game_events.go` owns a map from raw event name strings to typed handler functions (`gameEventHandlerFunc`). When `handleGameEvent()` receives a `CMsgSource1LegacyGameEvent`, it:

1. Looks up the event descriptor from `parser.gameEventDescs` (built from `CMsgSource1LegacyGameEventList`)
2. Maps the key/value data into a `map[string]*msg.CMsgSource1LegacyGameEventKeyT`
3. Dispatches to the registered `gameEventHandlerFunc` if one exists
4. Always dispatches a `GenericGameEvent` with the raw data

**Game Event Name to Struct Mapping (selection)**

```mermaid
flowchart LR
    subgraph "Raw event names"
        PE["player_death"]
        PH["player_hurt"]
        PB["player_blind"]
        RE["round_end"]
        RS["round_start"]
        WF["weapon_fire"]
        HD["hegrenade_detonate"]
        FD["flashbang_detonate"]
        SD["smokegrenade_detonate"]
        BD["bomb_planted"]
    end
    subgraph "events.* structs"
        Kill["events.Kill"]
        PlayerHurt["events.PlayerHurt"]
        PlayerFlashed["events.PlayerFlashed"]
        RoundEnd["events.RoundEnd"]
        RoundStart["events.RoundStart"]
        WeaponFire["events.WeaponFire"]
        HeExplode["events.HeExplode"]
        FlashExplode["events.FlashExplode"]
        SmokeStart["events.SmokeStart"]
        BombPlanted["events.BombPlanted"]
    end
    PE --> Kill
    PH --> PlayerHurt
    PB --> PlayerFlashed
    RE --> RoundEnd
    RS --> RoundStart
    WF --> WeaponFire
    HD --> HeExplode
    FD --> FlashExplode
    SD --> SmokeStart
    BD --> BombPlanted
```

Sources: [pkg/demoinfocs/game_events.go:138-247](), [pkg/demoinfocs/game_events.go:303-576]()

### Delayed Event Handlers

Some events require game state that is not yet available when the raw game event arrives. The `delay` and `delayIfNoPlayers` helper functions in `newGameEventHandler` wrap handler functions to defer execution until the end of the current tick via `parser.delayedEventHandlers`.

| Wrapper | When deferred |
|---------|--------------|
| `delay(f)` | Always deferred to end of tick |
| `delayIfNoPlayers(f)` | Deferred only when no players are connected yet |

Examples of delayed events: `bomb_begindefuse`, `bomb_planted`, `player_death`, `item_pickup`, `bot_takeover`, `player_team`.

Sources: [pkg/demoinfocs/game_events.go:119-136]()

---

## Entity Update Pipeline (datatables.go)

The `bindEntities()` function in `datatables.go` registers callbacks on server-class entity creation and property updates. These callbacks directly call `p.eventDispatcher.Dispatch()` when relevant state changes occur, bypassing the game event machinery entirely.

**Entity Sources for Events**

```mermaid
flowchart TD
    subgraph "Server Classes"
        CC4["CC4\n(bomb entity)"]
        PC4["CPlantedC4\n(planted bomb)"]
        CCSTeam["CCSTeam"]
        CCSGameRulesProxy["CCSGameRulesProxy"]
        GrenadeProjectile["grenade projectile\nentities"]
        CInferno["CInferno"]
        CCSPlayerController["CCSPlayerController"]
        CCSPlayerPawn["CCSPlayerPawn"]
    end

    subgraph "events.* dispatched"
        BombPickup["events.BombPickup\nevents.BombDropped"]
        BombPlantBegin["events.BombPlantBegin\nevents.BombPlantAborted"]
        BombPlanted2["events.BombPlanted\nevents.BombExplode\nevents.BombDefuseStart\nevents.BombDefused"]
        ScoreUpdated["events.ScoreUpdated\nevents.TeamClanNameUpdated"]
        GamePhase["events.GamePhaseChanged\nevents.RoundStart\nevents.RoundEnd\nevents.IsWarmupPeriodChanged"]
        GrenadeEvents["events.GrenadeProjectileThrow\nevents.GrenadeProjectileBounce\nevents.GrenadeProjectileDestroy\nevents.WeaponFire"]
        InfernoEvents["events.InfernoStart\nevents.InfernoExpired"]
        PlayerEvents["events.PlayerConnect\nevents.BotConnect\nevents.PlayerDisconnected\nevents.PlayerButtonsStateUpdate\nevents.PlayerSpottersChanged"]
    end

    CC4 --> BombPickup
    CC4 --> BombPlantBegin
    PC4 --> BombPlanted2
    CCSTeam --> ScoreUpdated
    CCSGameRulesProxy --> GamePhase
    GrenadeProjectile --> GrenadeEvents
    CInferno --> InfernoEvents
    CCSPlayerController --> PlayerEvents
    CCSPlayerPawn --> PlayerEvents
```

Sources: [pkg/demoinfocs/datatables.go:29-248](), [pkg/demoinfocs/datatables.go:672-810](), [pkg/demoinfocs/datatables.go:1011-1053]()

---

## Source 1 Event Mimic Toggle

CS2 (Source 2) demos may not contain certain raw game events that were reliable in CS:GO. As a result, the parser generates some events from entity updates instead. The `disableMimicSource1GameEvents` field on the parser controls this:

| `disableMimicSource1GameEvents` | Source for events like `BombPlanted`, `WeaponFire` |
|---|---|
| `false` (default for CS2) | Entity update callbacks in `datatables.go` |
| `true` (CS:GO / POV mode) | Raw `CMsgSource1LegacyGameEvent` handlers in `game_events.go` |

Guards in both files check this flag before dispatching:

- In `datatables.go`: `if !p.disableMimicSource1GameEvents { p.eventDispatcher.Dispatch(...) }`
- In `game_events.go`: `if !geh.parser.disableMimicSource1GameEvents { return }`

This ensures each event is dispatched exactly once regardless of demo format.

Sources: [pkg/demoinfocs/datatables.go:41-45](), [pkg/demoinfocs/game_events.go:385-397]()

---

## Event Type Catalog

All event types are defined in `pkg/demoinfocs/events/events.go`.

### Round and Match Lifecycle

| Event Struct | Source | Description |
|---|---|---|
| `MatchStart` | game event (`begin_new_match`) | Match has started |
| `RoundStart` | entity / game event | New round started |
| `RoundFreezetimeEnd` | game event (`round_freeze_end`) | Freeze time ended |
| `RoundFreezetimeChanged` | entity (`m_bFreezePeriod`) | Freeze time state toggled |
| `RoundEnd` | entity / game event | Round finished; winner announced |
| `RoundEndOfficial` | entity / game event | Players can no longer move |
| `RoundMVPAnnouncement` | game event (`round_mvp`) | MVP announced |
| `AnnouncementMatchStarted` | game event | "Match Started" announcement |
| `AnnouncementLastRoundHalf` | game event | Last round of first half |
| `AnnouncementFinalRound` | game event | 30th round (if reached) |
| `AnnouncementWinPanelMatch` | game event | Final scoreboard shown |
| `GamePhaseChanged` | entity (`m_gamePhase`) | Game phase transitioned |
| `TeamSideSwitch` | entity (`m_gamePhase`) | Teams switched sides |
| `GameHalfEnded` | entity (`m_gamePhase`) | Half ended |
| `IsWarmupPeriodChanged` | entity (`m_bWarmupPeriod`) | Warmup flag changed |
| `MatchStartedChanged` | entity (`m_bHasMatchStarted`) | Match-started flag changed |

### Player Actions

| Event Struct | Source | Description |
|---|---|---|
| `Kill` | game event (`player_death`) | Player killed; includes headshot, wallbang, distance |
| `PlayerHurt` | game event (`player_hurt`) | Damage dealt; includes health/armor remaining |
| `WeaponFire` | entity / game event | Weapon fired |
| `WeaponReload` | game event (`weapon_reload`) | Player began reloading |
| `Footstep` | game event (`player_footstep`) | Footstep sound |
| `PlayerJump` | game event (`player_jump`) | Player jumped |
| `PlayerSound` | game event (`player_sound`) | Sound emitted by player |
| `PlayerFlashed` | game event (`player_blind`) | Player blinded by flashbang |
| `BotTakenOver` | game event (`bot_takeover`) | Human player took over a bot |
| `PlayerTeamChange` | game event (`player_team`) | Player changed team |
| `PlayerConnect` | entity (`m_iConnected`) | Human player connected |
| `BotConnect` | entity (`m_iConnected`) | Bot connected |
| `PlayerDisconnected` | entity / game event | Player disconnected |
| `PlayerNameChange` | string table update | Player changed name |
| `PlayerSpottersChanged` | entity (`m_bSpottedByMask`) | Spotter set changed |
| `PlayerButtonsStateUpdate` | entity (`m_nButtonDownMaskPrev`) | Button press state updated |
| `OtherDeath` | game event (`other_death`) | Non-player entity died (e.g. chicken) |
| `BulletDamage` | game event (`bullet_damage`) | Bullet impact data (CS2 only, post July 2024) |

### Grenade Events

The `GrenadeEventIf` interface unifies all detonation events. `GrenadeEvent` is an embedded struct providing common fields.

```mermaid
classDiagram
    class GrenadeEventIf {
        <<interface>>
        +Base() GrenadeEvent
    }
    class GrenadeEvent {
        +GrenadeType EquipmentType
        +Grenade *Equipment
        +Position r3.Vector
        +Thrower *Player
        +GrenadeEntityID int
    }
    GrenadeEvent ..|> GrenadeEventIf
    HeExplode --|> GrenadeEvent
    FlashExplode --|> GrenadeEvent
    DecoyStart --|> GrenadeEvent
    DecoyExpired --|> GrenadeEvent
    SmokeStart --|> GrenadeEvent
    SmokeExpired --|> GrenadeEvent
    FireGrenadeStart --|> GrenadeEvent
    FireGrenadeExpired --|> GrenadeEvent
```

| Event Struct | Source | Description |
|---|---|---|
| `HeExplode` | game event (`hegrenade_detonate`) | HE grenade exploded |
| `FlashExplode` | entity / game event | Flashbang exploded |
| `DecoyStart` | game event (`decoy_started`) | Decoy started |
| `DecoyExpired` | game event (`decoy_detonate`) | Decoy expired |
| `SmokeStart` | game event (`smokegrenade_detonate`) | Smoke popped |
| `SmokeExpired` | game event (`smokegrenade_expired`) | Smoke faded |
| `FireGrenadeStart` | game event (`inferno_startburn`) | Molotov/incendiary started |
| `FireGrenadeExpired` | game event (`inferno_expire`) | Fire extinguished |
| `GrenadeProjectileThrow` | entity (`OnCreateFinished`) | Grenade entity created |
| `GrenadeProjectileBounce` | entity (`m_nBounces`) | Grenade bounced |
| `GrenadeProjectileDestroy` | entity (`OnDestroy`) | Grenade entity destroyed |
| `InfernoStart` | entity (`OnCreateFinished` on `CInferno`) | Fire entity created |
| `InfernoExpired` | entity (`OnDestroy` on `CInferno`) | Fire entity destroyed |
| `PlayerFlashed` | game event (`player_blind`) | Player blinded |

> **Note:** `FireGrenadeStart` / `FireGrenadeExpired` may be missing or incorrect for CS2 demos. Use `InfernoStart` / `InfernoExpired` for CS2.

Sources: [pkg/demoinfocs/events/events.go:194-279]()

### Bomb Events

The `BombEventIf` interface unifies bomb events containing a `BombEvent` base struct (player + site).

| Event Struct | Source | Description |
|---|---|---|
| `BombPlantBegin` | entity (`m_bStartedArming`) | Player started planting |
| `BombPlantAborted` | entity (`m_bStartedArming = false`) | Plant interrupted |
| `BombPlanted` | entity (`CPlantedC4` created) | Bomb planted |
| `BombDefuseStart` | entity (`m_hBombDefuser`) | Player started defusing |
| `BombDefuseAborted` | entity (`m_hBombDefuser` cleared) | Defuse interrupted |
| `BombDefused` | entity (`m_bBombDefused`) | Bomb defused |
| `BombExplode` | entity (`m_bBombTicking = false`) | Bomb exploded |
| `BombDropped` | entity (`m_hOwnerEntity` cleared) | Bomb dropped on ground |
| `BombPickup` | entity (`m_hOwnerEntity` set) | Bomb picked up |

Sources: [pkg/demoinfocs/events/events.go:294-371](), [pkg/demoinfocs/datatables.go:29-248]()

### Hostage Events

| Event Struct | Source | Description |
|---|---|---|
| `HostageRescued` | game event | Hostage rescued |
| `HostageRescuedAll` | game event | All hostages rescued |
| `HostageHurt` | game event | Hostage hurt |
| `HostageKilled` | game event | Hostage killed |
| `HostageStateChanged` | entity | Hostage state changed (untied, carried, etc.) |

### Item Events

| Event Struct | Source | Description |
|---|---|---|
| `ItemEquip` | game event (`item_equip`) | Item equipped |
| `ItemPickup` | game event (`item_pickup`) | Item picked up or bought |
| `ItemDrop` | game event (`item_remove`) | Item dropped |
| `ItemRefund` | entity (`OnDestroy` on weapon) | Player refunded a weapon |

### Team/Score Events

| Event Struct | Source | Description |
|---|---|---|
| `ScoreUpdated` | entity (`m_iScore` on `CCSTeam`) | Team score changed |
| `TeamClanNameUpdated` | entity (`m_szClanTeamname`) | Team clan name changed |

### Communication Events

| Event Struct | Source | Description |
|---|---|---|
| `ChatMessage` | net message (`CUserMessageSayText2`) | Player chat message |
| `SayText` | net message | Admin/console message |
| `SayText2` | net message | Raw chat net message |
| `RankUpdate` | GC message | Player rank updated (official MM only) |

### Parser/System Events

| Event Struct | When fired | Description |
|---|---|---|
| `FrameDone` | End of every frame | A demo frame has been processed |
| `DataTablesParsed` | After sendtables parsed | Server classes available via `Parser.ServerClasses()` |
| `StringTableCreated` | On string table creation | A string table was created |
| `TickRateInfoAvailable` | On `CSVCMsg_ServerInfo` | Tick rate info received |
| `POVRecordingPlayerDetected` | On detection | Demo identified as client-side (POV) |
| `ParserWarn` | Various error conditions | Non-fatal parsing issue |
| `GenericGameEvent` | Every game event | Raw data for any game event |
| `StringTablePlayerUpdateApplied` | On player string table update | Player data refreshed |

Sources: [pkg/demoinfocs/events/events.go:17-617]()

---

## GenericGameEvent

Every `CMsgSource1LegacyGameEvent` triggers a `GenericGameEvent` dispatch in addition to any typed handler. This is useful for inspecting unknown or unlisted events.

```go
p.RegisterEventHandler(func(e events.GenericGameEvent) {
    fmt.Println("game event:", e.Name, e.Data)
})
```

The `Data` field is `map[string]*msg.CMsgSource1LegacyGameEventKeyT`, giving access to all raw key/value pairs.

Sources: [pkg/demoinfocs/game_events.go:61-64](), [pkg/demoinfocs/events/events.go:612-617]()

---

## ParserWarn

`ParserWarn` is dispatched for non-fatal conditions. The `Type` field uses one of the `WarnType` constants:

| Constant | Meaning |
|---|---|
| `WarnTypeBombsiteUnknown` | Bombsite could not be identified |
| `WarnTypeTeamSwapPlayerNil` | Player nil during team swap |
| `WarnTypeGameEventBeforeDescriptors` | Game event before descriptor list (POV demos) |
| `WarnTypeUnknownEquipmentIndex` | Unknown equipment item index |
| `WarnTypeMissingItemDefinitionIndex` | Weapon entity missing item index |
| `WarnTypeStringTableParsingFailure` | String table parse failure (CS2 POV demos) |
| `WarnTypePacketEntitiesPanic` | Panic recovered in packet entity processing |
| `WarnTypeUnknownProtobufMessage` | Unknown protobuf message type |

Sources: [pkg/demoinfocs/events/events.go:587-610]()

---

## Nil Field Caution

Several event fields may be `nil` in legitimate scenarios. Always perform nil checks before accessing:

- `Kill.Killer` — nil for world damage (`EqWorld`)
- `Kill.Victim`, `PlayerHurt.Player` — nil in partially corrupt demos
- `GrenadeEvent.Thrower` — nil in POV demos
- `PlayerFlashed.Attacker` — nil in corrupted demos
- `BombEvent.Player` — nil in POV demos
- `ChatMessage.Sender` — nil if player already disconnected

Sources: [pkg/demoinfocs/events/events.go:158-171](), [pkg/demoinfocs/events/events.go:200-213](), [pkg/demoinfocs/events/events.go:280-292]()

---

# Page: Entity and Property System

# Entity and Property System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/player-actions/README.md](examples/player-actions/README.md)
- [examples/player-actions/player_actions.go](examples/player-actions/player_actions.go)
- [pkg/demoinfocs/s2_commands.go](pkg/demoinfocs/s2_commands.go)
- [pkg/demoinfocs/sendtables/entity_interface.go](pkg/demoinfocs/sendtables/entity_interface.go)
- [pkg/demoinfocs/sendtables/fake/entity.go](pkg/demoinfocs/sendtables/fake/entity.go)
- [pkg/demoinfocs/sendtables/sendtables.go](pkg/demoinfocs/sendtables/sendtables.go)
- [pkg/demoinfocs/sendtables/sendtablescs2/entity.go](pkg/demoinfocs/sendtables/sendtablescs2/entity.go)

</details>



This page documents the entity and property system used internally by the parser to represent live game objects during demo playback. It covers the `Entity` interface, how entities are created, updated, and destroyed, how properties are accessed and bound to Go variables, and the `ServerClass` type system.

For how the game state layer consumes entity data to populate typed objects like players and weapons, see [Game State Management](#3.4). For details on the Source 2 binary format that produces the raw entity stream, see [Source 2 Demo Format](#5.1).

---

## Overview

In Source 2 demos, every game object — players, weapons, grenades, the bomb, game rules, etc. — is represented as an **entity**. Each entity is an instance of a **server class**, which defines the set of named properties it carries. The demo stream continuously sends property updates for active entities via `CSVCMsg_PacketEntities` messages.

The entity system in this codebase is split into three layers:

| Layer | Package | Role |
|---|---|---|
| Interface contract | `pkg/demoinfocs/sendtables` | `Entity`, `Property`, `ServerClass`, `EntityOp` types |
| CS2 implementation | `pkg/demoinfocs/sendtables/sendtablescs2` | Concrete `Entity` struct, `Parser`, field decoding |
| Test doubles | `pkg/demoinfocs/sendtables/fake` | `fake.Entity`, `fake.Property` mocks |

**Entity and Property System — Component Overview**

```mermaid
graph TD
    PacketEntities["\"CSVCMsg_PacketEntities\""]
    OnPacketEntities["\"sendtablescs2.Parser.OnPacketEntities()\""]
    EntityStruct["\"sendtablescs2.Entity\""]
    EntityInterface["\"sendtables.Entity (interface)\""]
    PropertyInterface["\"sendtables.Property (interface)\""]
    PropertyValue["\"sendtables.PropertyValue\""]
    ServerClass["\"sendtables.ServerClass (interface)\""]
    ClassImpl["\"sendtablescs2.class\""]
    FieldState["\"sendtablescs2.fieldState\""]
    UpdateHandlers["\"updateHandlers map\""]
    EntityHandler["\"sendtables.EntityHandler\""]

    PacketEntities --> OnPacketEntities
    OnPacketEntities --> EntityStruct
    EntityStruct --> EntityInterface
    EntityInterface --> PropertyInterface
    PropertyInterface --> PropertyValue
    EntityStruct --> FieldState
    EntityStruct --> UpdateHandlers
    EntityStruct --> ClassImpl
    ClassImpl --> ServerClass
    OnPacketEntities --> EntityHandler
```

Sources: [pkg/demoinfocs/sendtables/entity_interface.go](), [pkg/demoinfocs/sendtables/sendtables.go](), [pkg/demoinfocs/sendtables/sendtablescs2/entity.go]()

---

## The `Entity` Interface

Defined in [pkg/demoinfocs/sendtables/entity_interface.go](), `Entity` is the primary interface that all consumers (game state, user code) interact with.

```mermaid
classDiagram
    class Entity {
        +ServerClass() ServerClass
        +ID() int
        +SerialNum() int
        +Properties() []Property
        +Property(name string) Property
        +BindProperty(name string, variable any, valueType PropertyValueType)
        +PropertyValue(name string) (PropertyValue, bool)
        +PropertyValueMust(name string) PropertyValue
        +Position() r3.Vector
        +OnPositionUpdate(h func(pos r3.Vector))
        +OnDestroy(delegate func())
        +Destroy()
        +OnCreateFinished(delegate func())
    }
    class Property {
        +Name() string
        +Value() PropertyValue
        +OnUpdate(handler PropertyUpdateHandler)
        +Bind(variable any, t PropertyValueType)
    }
    class ServerClass {
        +Name() string
        +ID() int
    }
    Entity --> Property
    Entity --> ServerClass
```

Sources: [pkg/demoinfocs/sendtables/entity_interface.go:9-50]()

---

## The CS2 `Entity` Struct

The concrete implementation lives in [pkg/demoinfocs/sendtables/sendtablescs2/entity.go](). The `Entity` struct holds:

| Field | Type | Purpose |
|---|---|---|
| `index` | `int32` | Slot index in the entity table |
| `serial` | `int32` | Serial number, used to validate handles |
| `class` | `*class` | Pointer to the server class descriptor |
| `active` | `bool` | Whether the entity is currently active |
| `state` | `*fieldState` | Current decoded property values |
| `fpCache` | `map[string]*fieldPath` | Field path cache to avoid re-parsing names |
| `fpNoop` | `map[string]bool` | Known-missing fields to skip lookup overhead |
| `updateHandlers` | `map[string][]PropertyUpdateHandler` | Per-property change callbacks |
| `propCache` | `map[string]Property` | Cached `Property` interface wrappers |
| `onCreateFinished` | `[]func()` | Called once all initial properties are applied |
| `onDestroy` | `[]func()` | Called on entity destruction |

Sources: [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:18-31]()

---

## Entity Lifecycle

Entities flow through a well-defined lifecycle driven by `OnPacketEntities` [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:455-599]().

**Entity Lifecycle State Machine**

```mermaid
stateDiagram-v2
    [*] --> "Created": "cmd&0x02 != 0 (new entity bit)"
    "Created" --> "Active": "baseline + field reads applied"
    "Active" --> "Active": "EntityOpUpdated (field delta)"
    "Active" --> "Left": "EntityOpLeft"
    "Left" --> "Active": "EntityOpEntered (re-enter PVS)"
    "Left" --> "Deleted": "cmd&0x02 != 0 (delete bit)"
    "Deleted" --> [*]: "Entity.Destroy() called"
```

The steps for a new entity creation in `OnPacketEntities`:

1. Read class ID and serial from the stream.
2. Call `newEntity(index, serial, class)` to allocate the struct.
3. Apply the class **baseline** (pre-existing default state) via `readFields`.
4. Apply the delta fields from the current packet via `readFields`.
5. Fire all `class.createdHandlers` — this is where property bindings are registered by the game-state layer.
6. Fire all `entity.onCreateFinished` callbacks.
7. Emit `EntityOpCreated | EntityOpEntered` to all `EntityHandler` callbacks.

Sources: [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:487-592]()

### `EntityOp` Bitmask

`EntityOp` is a bitmask defined in [pkg/demoinfocs/sendtables/sendtables.go:114-127](). Handlers receive the current operation flags along with the entity.

| Constant | Value | Meaning |
|---|---|---|
| `EntityOpNone` | `0x00` | No operation |
| `EntityOpCreated` | `0x01` | First appearance in stream |
| `EntityOpUpdated` | `0x02` | Delta property update |
| `EntityOpDeleted` | `0x04` | Permanently removed |
| `EntityOpEntered` | `0x08` | Entered PVS (became visible) |
| `EntityOpLeft` | `0x10` | Left PVS (became invisible) |
| `EntityOpCreatedEntered` | `0x09` | Shorthand for created + entered |
| `EntityOpDeletedLeft` | `0x14` | Shorthand for deleted + left |

The `Flag` method provides safe bitmask testing: `op.Flag(st.EntityOpCreated)`.

Sources: [pkg/demoinfocs/sendtables/sendtables.go:114-145]()

---

## Properties

### Accessing Properties

Three access patterns are available on `Entity`:

| Method | Returns | Behavior on missing |
|---|---|---|
| `Property(name)` | `Property` or `nil` | Returns `nil` |
| `PropertyValue(name)` | `(PropertyValue, bool)` | Returns `false` |
| `PropertyValueMust(name)` | `PropertyValue` | Panics |

The `Property` method caches results in `propCache` to avoid repeated allocations [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:123-137]().

Internally, `Get(name)` performs the raw lookup by resolving a `fieldPath` from the field name, caching the path in `fpCache`, and falling back to `fpNoop` for known-missing fields [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:282-299]().

Typed convenience getters (`GetInt32`, `GetUint32`, `GetUint64`, `GetFloat32`, `GetString`, `GetBool`) are provided directly on the CS2 `Entity` struct [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:307-347]().

### `PropertyValue` Type

`PropertyValue` [pkg/demoinfocs/sendtables/sendtables.go:28-95]() wraps a single `Any any` field with typed accessors:

| Accessor | Return Type | Usage |
|---|---|---|
| `Int()` | `int` | Integer properties |
| `Float()` | `float32` | Float properties |
| `UInt64()` | `uint64` | 64-bit unsigned (handles, cell coords) |
| `UInt32()` | `uint32` | 32-bit unsigned |
| `Str()` | `string` | String properties |
| `R3Vec()` | `r3.Vector` | 3-component float vector |
| `R3VecOrNil()` | `*r3.Vector` | Same, nil-safe |
| `BoolVal()` | `bool` | Boolean properties |
| `Array()` | `[]any` | Array properties |
| `Handle()` | `uint64` | Entity handle alias for `UInt64()` |

### `PropertyValueType` Constants

Used with `BindProperty` to specify how to interpret the raw value:

| Constant | Meaning |
|---|---|
| `ValTypeInt` | `int32` |
| `ValTypeFloat32` | `float32` |
| `ValTypeFloat64` | `float32` cast to `float64` |
| `ValTypeString` | `string` |
| `ValTypeVector` | `[]float32` → `r3.Vector` |
| `ValTypeArray` | `[]any` |
| `ValTypeBoolInt` | `bool` |

Sources: [pkg/demoinfocs/sendtables/sendtables.go:12-24]()

### Property Binding

Binding connects a property to a Go variable so it is automatically updated whenever the property changes. Two equivalent ways to bind:

- `entity.BindProperty("m_iHealth", &health, st.ValTypeInt)` — direct call on entity
- `entity.Property("m_iHealth").Bind(&health, st.ValTypeInt)` — via `Property`

Internally, `Bind` looks up the appropriate factory in `bindFactoryByType` [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:81-121]() and appends the resulting `PropertyUpdateHandler` to `updateHandlers[name]`.

**Property Binding Data Flow**

```mermaid
sequenceDiagram
    participant Caller as "datatables.go / game state"
    participant Entity as "sendtablescs2.Entity"
    participant Handlers as "updateHandlers[propName]"
    participant Var as "Go variable (*int, *float32, etc.)"

    Caller->>Entity: "BindProperty(name, &var, ValTypeInt)"
    Entity->>Handlers: "append(bindFactoryByType[ValTypeInt](&var))"
    Note over Handlers: "handler = func(v PropertyValue) { *var = v.Int() }"

    Note over Entity: "On next PacketEntities delta..."
    Entity->>Handlers: "invoke all handlers for name"
    Handlers->>Var: "*var = decoded value"
```

Sources: [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:79-121](), [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:139-141]()

### Property Update Handlers

`Property.OnUpdate(handler PropertyUpdateHandler)` registers a callback that fires on every property change, including during initial entity creation [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:75-77]().

`PropertyUpdateHandler` is `func(PropertyValue)` [pkg/demoinfocs/sendtables/sendtables.go:98]().

On entity creation, the system fires all registered update handlers once with the initial values, sorted by property name [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:580-591]().

---

## The `ServerClass` System

**ServerClass Relationships**

```mermaid
graph LR
    ServerClassesIface["\"sendtables.ServerClasses (interface)\""]
    ServerClassIface["\"sendtables.ServerClass (interface)\""]
    ClassImpl2["\"sendtablescs2.class\""]
    EntityStruct2["\"sendtablescs2.Entity\""]
    Parser["\"sendtablescs2.Parser\""]

    ServerClassesIface -->|"All() / FindByName()"| ServerClassIface
    ServerClassIface -->|"implemented by"| ClassImpl2
    EntityStruct2 -->|"entity.class"| ClassImpl2
    Parser -->|"p.classesById"| ClassImpl2
    Parser -->|"ServerClasses()"| ServerClassesIface
```

`ServerClasses` [pkg/demoinfocs/sendtables/sendtables.go:108-112]() is the top-level accessor:

```
ServerClasses.All()              → []ServerClass
ServerClasses.FindByName(name)   → ServerClass
```

Each `ServerClass` carries the class name and numeric ID. It is the classification tag for every entity instance.

The parser populates the class registry during `handleSendTables` and `handleClassInfo` [pkg/demoinfocs/s2_commands.go:18-36](). After `handleClassInfo` completes, `bindEntities()` is called and a `DataTablesParsed` event is dispatched, signaling that the class system is ready.

Sources: [pkg/demoinfocs/sendtables/sendtables.go:108-112](), [pkg/demoinfocs/s2_commands.go:25-36](), [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:33-35]()

---

## Entity Position

Position in CS2 does not use a simple `XYZ` vector. Instead it uses a **cell + offset** scheme to maintain floating-point precision across large maps.

Six properties are involved:

| Property Name | Role |
|---|---|
| `CBodyComponent.m_cellX` | Grid cell X |
| `CBodyComponent.m_cellY` | Grid cell Y |
| `CBodyComponent.m_cellZ` | Grid cell Z |
| `CBodyComponent.m_vecX` | Sub-cell offset X |
| `CBodyComponent.m_vecY` | Sub-cell offset Y |
| `CBodyComponent.m_vecZ` | Sub-cell offset Z |

The `coordFromCell` function [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:173-181]() computes the world coordinate:

```
worldCoord = (cell * 512) - 16384 + offset
```

`Entity.Position()` assembles all six components into an `r3.Vector` [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:183-207]().

`Entity.OnPositionUpdate(h)` registers a handler that fires whenever any of the six position properties change, deduplicating unchanged positions [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:209-225]().

Sources: [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:163-225]()

---

## Entity Handles

Entities can be referenced by **handle**, a packed `uint64` combining the entity index and serial number. This is the format used in entity-reference properties (e.g., a player's active weapon property holds a handle to the weapon entity).

| Operation | Function |
|---|---|
| Find by index | `Parser.FindEntity(index int32) *Entity` |
| Find by handle | `Parser.FindEntityByHandle(handle uint64) *Entity` |
| Find by predicate | `Parser.FilterEntity(fb func(*Entity) bool) []*Entity` |

`FindEntityByHandle` validates the serial number to guard against stale handles [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:383-390]().

Handle decoding:

```
index  = handle & EntityHandleIndexMaskSource2
serial = handle >> MaxEdictBitsSource2
```

Sources: [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:374-403]()

---

## Registering Entity Handlers

To observe entity lifecycle events at the raw level, register an `EntityHandler` via `Parser.OnEntity`:

```go
stParser.OnEntity(func(e st.Entity, op st.EntityOp) error {
    if op.Flag(st.EntityOpCreated) {
        fmt.Println("created:", e.ServerClass().Name())
    }
    return nil
})
```

`EntityHandler` is `func(Entity, EntityOp) error` [pkg/demoinfocs/sendtables/sendtables.go:153]().

`EntityCreatedHandler` (`func(Entity)`) is used at the class level to register per-class creation callbacks [pkg/demoinfocs/sendtables/sendtables.go:106]().

Sources: [pkg/demoinfocs/sendtables/sendtables.go:106](), [pkg/demoinfocs/sendtables/sendtables.go:153](), [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:601-605]()

---

## Initialization Sequence

**SendTable and Entity Initialization Flow**

```mermaid
sequenceDiagram
    participant DemoStream as "demo byte stream"
    participant Parser as "demoinfocs.parser"
    participant STP as "sendtablescs2.Parser"
    participant Entities as "entity table"
    participant GS as "game state (datatables.go)"

    DemoStream->>Parser: "CDemoSendTables"
    Parser->>STP: "handleSendTables → stParser.ParsePacket()"
    Note over STP: "Builds serializer / field descriptors"

    DemoStream->>Parser: "CDemoClassInfo"
    Parser->>STP: "handleClassInfo → stParser.OnDemoClassInfo()"
    Note over STP: "Assigns class IDs to serializers"
    Parser->>GS: "bindEntities()"
    Parser->>Parser: "Dispatch(DataTablesParsed)"

    DemoStream->>Parser: "CSVCMsg_PacketEntities"
    Parser->>STP: "OnPacketEntities()"
    STP->>Entities: "newEntity() + readFields()"
    STP->>GS: "createdHandlers fire → BindProperty calls"
    STP->>GS: "EntityHandler callbacks"
```

Sources: [pkg/demoinfocs/s2_commands.go:18-36](), [pkg/demoinfocs/sendtables/sendtablescs2/entity.go:455-605]()

---

## Testing and Mocking

The `pkg/demoinfocs/sendtables/fake` package provides `fake.Entity` and `fake.Property` [pkg/demoinfocs/sendtables/fake/entity.go]() as `testify/mock`-based implementations of the `Entity` and `Property` interfaces. These are used to write unit tests without a real demo file.

`NewEntityWithProperty(name, val)` [pkg/demoinfocs/sendtables/fake/entity.go:11-21]() is a convenience constructor that sets up a mock entity with a single pre-configured property, covering `Property()`, `PropertyValue()`, and `PropertyValueMust()` in one call.

For a broader guide to testing with fake implementations, see [Testing and Mocking](#7.2).

---

# Page: Game State Management

# Game State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/demoinfocs/datatables.go](pkg/demoinfocs/datatables.go)
- [pkg/demoinfocs/datatables_test.go](pkg/demoinfocs/datatables_test.go)
- [pkg/demoinfocs/events/events.go](pkg/demoinfocs/events/events.go)
- [pkg/demoinfocs/fake/game_rules.go](pkg/demoinfocs/fake/game_rules.go)
- [pkg/demoinfocs/fake/game_state.go](pkg/demoinfocs/fake/game_state.go)
- [pkg/demoinfocs/fake/participants.go](pkg/demoinfocs/fake/participants.go)
- [pkg/demoinfocs/game_events.go](pkg/demoinfocs/game_events.go)
- [pkg/demoinfocs/game_events_test.go](pkg/demoinfocs/game_events_test.go)
- [pkg/demoinfocs/game_rules_interface.go](pkg/demoinfocs/game_rules_interface.go)
- [pkg/demoinfocs/game_state.go](pkg/demoinfocs/game_state.go)
- [pkg/demoinfocs/game_state_interface.go](pkg/demoinfocs/game_state_interface.go)
- [pkg/demoinfocs/game_state_test.go](pkg/demoinfocs/game_state_test.go)
- [pkg/demoinfocs/participants_interface.go](pkg/demoinfocs/participants_interface.go)
- [test/default.golden](test/default.golden)

</details>



## Purpose and Scope

This page documents how the `GameState` is populated and maintained throughout demo parsing. It explains the data binding architecture that connects low-level entity properties to high-level game objects like `Player`, `Equipment`, `Bomb`, and `TeamState`. For information about the underlying entity system and property access, see [Entity and Property System](#3.3). For details about how events are generated from state changes, see [Event System](#3.2).

The game state management system transforms raw entity data from the Source 2 demo format into a structured, queryable representation of the game state at any tick.

**Sources:** [pkg/demoinfocs/game_state.go:1-470](), [pkg/demoinfocs/datatables.go:1-1267]()

---

## GameState Structure

The `gameState` struct is the central aggregation point for all parsed game information. It maintains collections of game objects and metadata about the current match state.

```mermaid
graph TB
    subgraph "gameState Structure"
        GS["gameState"]
        
        subgraph "Collections"
            Players["playersByUserID<br/>playersByEntityID<br/>playersBySteamID32"]
            GameObjects["grenadeProjectiles<br/>infernos<br/>weapons<br/>hostages"]
            Entities["entities<br/>playerControllerEntities"]
        end
        
        subgraph "Team State"
            TState["tState: TeamState"]
            CTState["ctState: TeamState"]
        end
        
        subgraph "Game Objects"
            Bomb["bomb: Bomb"]
            Rules["rules: gameRules"]
        end
        
        subgraph "Match Metadata"
            Tick["ingameTick: int"]
            Phase["gamePhase: GamePhase"]
            Flags["isWarmupPeriod<br/>isFreezetime<br/>isMatchStarted<br/>totalRoundsPlayed<br/>overtimeCount"]
        end
        
        subgraph "Tracking State"
            Current["currentDefuser<br/>currentPlanter"]
            Thrown["thrownGrenades"]
            Flash["lastFlash<br/>flyingFlashbangs"]
        end
        
        GS --> Players
        GS --> GameObjects
        GS --> Entities
        GS --> TState
        GS --> CTState
        GS --> Bomb
        GS --> Rules
        GS --> Tick
        GS --> Phase
        GS --> Flags
        GS --> Current
        GS --> Thrown
        GS --> Flash
    end
```

**Sources:** [pkg/demoinfocs/game_state.go:18-66]()

### Core Collections

| Collection | Type | Purpose |
|------------|------|---------|
| `playersByUserID` | `map[int]*common.Player` | Maps user IDs to player objects for game event lookups |
| `playersByEntityID` | `map[int]*common.Player` | Maps entity IDs to players for entity property binding |
| `playersBySteamID32` | `map[uint32]*common.Player` | Maps Steam IDs to players for cross-demo identification |
| `playerControllerEntities` | `map[int]st.Entity` | Tracks CCSPlayerController entities (CS2 only) |
| `grenadeProjectiles` | `map[int]*common.GrenadeProjectile` | Active grenades in flight or active (smokes) |
| `infernos` | `map[int]*common.Inferno` | Currently burning fires from incendiaries/molotovs |
| `weapons` | `map[int]*common.Equipment` | All weapon entities by entity ID |
| `hostages` | `map[int]*common.Hostage` | All hostage entities |
| `entities` | `map[int]st.Entity` | All entities in the game |

**Sources:** [pkg/demoinfocs/game_state.go:23-31]()

---

## Data Binding Architecture

The binding system connects entity properties to game state objects through callback registration. When an entity of a specific class is created or when a property changes, registered callbacks update the game state accordingly.

```mermaid
graph LR
    subgraph "stParser - Entity System"
        SE["ServerClasses.FindByName()"]
        EC["OnEntityCreated callback"]
        PU["Property.OnUpdate callback"]
    end

    subgraph "datatables.go - Binding Layer"
        BE["bindEntities()"]
        BT["bindTeamStates()"]
        BP["bindPlayers()"]
        BW["bindWeapons()"]
        BB["bindBomb()"]
        BGR["bindGameRules()"]
        BBS["bindBombSites()"]
        BH["bindHostages()"]
    end

    subgraph "Callback Mechanisms"
        OEC["OnEntityCreated"]
        OPU["Property.OnUpdate"]
        OD["OnDestroy"]
        OCF["OnCreateFinished"]
        BIND["BindProperty"]
    end

    subgraph "gameState fields"
        Players["playersByEntityID / playersByUserID"]
        Weapons["weapons"]
        Teams["tState / ctState"]
        Bomb["bomb"]
        Rules["rules"]
        Hostages["hostages"]
        Infernos["infernos"]
        GrenadeProj["grenadeProjectiles"]
    end

    BE --> BT
    BE --> BP
    BE --> BW
    BE --> BB
    BE --> BGR
    BE --> BBS
    BE --> BH

    SE --> OEC
    EC --> OEC
    PU --> OPU

    OEC --> BP
    OEC --> BW
    OPU --> BP
    OPU --> BW

    BP --> Players
    BW --> Weapons
    BW --> Infernos
    BW --> GrenadeProj
    BT --> Teams
    BB --> Bomb
    BGR --> Rules
    BH --> Hostages
```

**Sources:** [pkg/demoinfocs/datatables.go:19-27]()

### Binding Entry Point

`bindEntities()` is called during parser initialization to register all entity class callbacks. It delegates to seven specialized binding functions:

| Function | Entity Class | Target |
|----------|-------------|--------|
| `bindTeamStates()` | `CCSTeam` | `gameState.tState`, `gameState.ctState` |
| `bindBombSites()` | `CCSPlayerResource`, `CBombTarget` / `CBaseTrigger` | `parser.bombsiteA`, `parser.bombsiteB` |
| `bindPlayers()` | `CCSPlayerController`, `CCSPlayerPawn` | `gameState.playersByEntityID` |
| `bindWeapons()` | all equipment classes, `CInferno` | `gameState.weapons`, `gameState.infernos`, `gameState.grenadeProjectiles` |
| `bindBomb()` | `CC4`, `CPlantedC4` | `gameState.bomb` |
| `bindGameRules()` | `CCSGameRulesProxy` | `gameState.rules` |
| `bindHostages()` | hostage entity class | `gameState.hostages` |

**Sources:** [pkg/demoinfocs/datatables.go:19-27]()

### Binding Mechanisms

The binding system uses four primary mechanisms:

1. **OnEntityCreated**: Triggered when an entity of a specific server class is created
2. **Property.OnUpdate**: Triggered when a specific entity property value changes
3. **BindProperty**: Directly binds a property to a variable reference for automatic updates
4. **OnDestroy**: Triggered when an entity is destroyed

**Sources:** [pkg/demoinfocs/datatables.go:34-96](), [pkg/demoinfocs/sendtables/entity.go]()

---

## Binding Lifecycle

```mermaid
sequenceDiagram
    participant Parser
    participant SendTables as SendTables Parser
    participant DataTables as DataTables (datatables.go)
    participant GameState as gameState
    participant Entities as Entity System
    
    Note over Parser,Entities: Initialization Phase
    Parser->>SendTables: Parse CDemoSendTables
    SendTables->>SendTables: Build ServerClasses
    Parser->>DataTables: bindEntities()
    DataTables->>SendTables: FindByName("CCSPlayerController")
    DataTables->>SendTables: OnEntityCreated(callback)
    DataTables->>SendTables: FindByName("CCSPlayerPawn")
    DataTables->>SendTables: OnEntityCreated(callback)
    DataTables->>SendTables: FindByName("CCSTeam")
    DataTables->>SendTables: OnEntityCreated(callback)
    Note over DataTables: Register callbacks for all game objects
    
    Note over Parser,Entities: Entity Creation Phase
    Parser->>Entities: svc_PacketEntities (create)
    Entities->>DataTables: OnEntityCreated callback
    DataTables->>GameState: Create Player/Weapon/etc
    DataTables->>Entities: Property.OnUpdate(callback)
    DataTables->>GameState: Store in collections
    
    Note over Parser,Entities: Property Update Phase
    Parser->>Entities: svc_PacketEntities (update)
    Entities->>DataTables: Property.OnUpdate callback
    DataTables->>GameState: Update Player.Team
    DataTables->>DataTables: Dispatch Events
    
    Note over Parser,Entities: Entity Destruction Phase
    Parser->>Entities: svc_PacketEntities (destroy)
    Entities->>DataTables: OnDestroy callback
    DataTables->>GameState: Remove from collections
```

**Sources:** [pkg/demoinfocs/datatables.go:19-27](), [pkg/demoinfocs/parser.go]()

---

## Team State Binding

Team state binding demonstrates the property update pattern used throughout the binding system.

```mermaid
graph TB
    subgraph "Entity: CCSTeam"
        TeamEntity["CCSTeam Entity"]
        TeamName["m_szTeamname Property"]
        Score["m_iScore Property"]
        ClanName["m_szClanTeamname Property"]
    end
    
    subgraph "Binding: bindTeamStates()"
        FindClass["FindByName('CCSTeam')"]
        OnCreate["OnEntityCreated(callback)"]
        CheckTeam["Check m_szTeamname<br/>CT or TERRORIST?"]
        CreateRef["Reference tState or ctState"]
        BindScore["Property.OnUpdate on m_iScore"]
        BindClan["Property.OnUpdate on m_szClanTeamname"]
    end
    
    subgraph "GameState"
        TState["gameState.tState"]
        CTState["gameState.ctState"]
    end
    
    subgraph "Events"
        ScoreEvent["ScoreUpdated Event"]
        ClanEvent["TeamClanNameUpdated Event"]
    end
    
    TeamEntity --> TeamName
    TeamEntity --> Score
    TeamEntity --> ClanName
    
    FindClass --> OnCreate
    OnCreate --> CheckTeam
    CheckTeam -->|"CT"| CTState
    CheckTeam -->|"TERRORIST"| TState
    CreateRef --> BindScore
    CreateRef --> BindClan
    
    Score --> BindScore
    BindScore --> TState
    BindScore --> CTState
    BindScore --> ScoreEvent
    
    ClanName --> BindClan
    BindClan --> TState
    BindClan --> CTState
    BindClan --> ClanEvent
```

**Team State Binding Process:**

1. `ServerClasses().FindByName("CCSTeam")` locates the team entity class
2. `OnEntityCreated()` callback is registered for team entities
3. When created, the `m_szTeamname` property identifies which team (CT/T)
4. The entity is assigned to `gameState.tState` or `gameState.ctState`
5. Property callbacks are registered for `m_iScore` and `m_szClanTeamname`
6. Property changes dispatch `ScoreUpdated` and `TeamClanNameUpdated` events

**Sources:** [pkg/demoinfocs/datatables.go:237-294]()

---

## Player Binding

Player binding in CS2 is more complex because players are represented by two entities: a controller entity (`CCSPlayerController`) and a pawn entity (`CCSPlayerPawn`).

```mermaid
graph TB
    subgraph "CS2 Player Entities"
        Controller["CCSPlayerController<br/>(persistent identity)"]
        Pawn["CCSPlayerPawn<br/>(in-game representation)"]
        ControllerHandle["m_hController Property"]
    end
    
    subgraph "String Tables"
        UserInfo["userinfo StringTable"]
        RawPlayers["parser.rawPlayers"]
    end
    
    subgraph "Player Creation"
        GetOrCreate["getOrCreatePlayer()"]
        CreatePlayer["common.NewPlayer()"]
        IndexByID["Index by UserID/EntityID"]
        IndexBySteam["indexPlayerBySteamID()"]
    end
    
    subgraph "Controller Binding"
        BindController["bindNewPlayerController()"]
        WatchConnected["m_iConnected.OnUpdate"]
        WatchTeam["m_iTeamNum.OnUpdate"]
        OnDestroyCtrl["OnDestroy"]
    end
    
    subgraph "Pawn Binding"
        BindPawn["bindNewPlayerPawn()"]
        WatchController["m_hController.OnUpdate"]
        WatchFlash["m_flFlashDuration.OnUpdate"]
        WatchDefuse["m_bIsDefusing.OnUpdate"]
        WatchWeapon["m_pWeaponServices.m_hActiveWeapon.OnUpdate"]
        BindWeapons["bindPlayerWeapons()"]
    end
    
    subgraph "GameState"
        PlayersByEntity["playersByEntityID"]
        PlayersByUser["playersByUserID"]
        PlayersBySteam["playersBySteamID32"]
        ControllerEntities["playerControllerEntities"]
    end
    
    UserInfo --> RawPlayers
    RawPlayers --> GetOrCreate
    GetOrCreate --> CreatePlayer
    GetOrCreate --> IndexByID
    IndexByID --> IndexBySteam
    
    Controller --> BindController
    BindController --> WatchConnected
    BindController --> WatchTeam
    BindController --> OnDestroyCtrl
    BindController --> PlayersByEntity
    BindController --> ControllerEntities
    
    Pawn --> BindPawn
    Pawn --> ControllerHandle
    ControllerHandle --> WatchController
    WatchController --> BindWeapons
    BindPawn --> WatchFlash
    BindPawn --> WatchDefuse
    BindPawn --> WatchWeapon
    
    IndexByID --> PlayersByEntity
    IndexByID --> PlayersByUser
    IndexBySteam --> PlayersBySteam
```

**Player Binding Process:**

1. **Player Information Discovery**: Player metadata comes from the `userinfo` string table and is stored in `parser.rawPlayers`
2. **Controller Entity Creation**: `bindNewPlayerController()` is called when a `CCSPlayerController` entity is created
3. **Player Object Creation**: `getOrCreatePlayer()` creates or retrieves a `common.Player` object
4. **Indexing**: Player is indexed by entity ID, user ID, and Steam ID in separate maps
5. **Controller Property Binding**: Properties like `m_iConnected` and `m_iTeamNum` are watched for updates
6. **Pawn Entity Creation**: `bindNewPlayerPawn()` is called when a `CCSPlayerPawn` entity is created
7. **Controller Association**: The pawn's `m_hController` property links it to the controller entity
8. **Pawn Property Binding**: Properties like `m_flFlashDuration`, `m_bIsDefusing`, and weapon slots are monitored
9. **Weapon Binding**: `bindPlayerWeapons()` sets up callbacks for the player's inventory slots

**Sources:** [pkg/demoinfocs/datatables.go:320-539]()

---

## Weapon Binding

Weapon binding tracks equipment entities and associates them with their owners.

```mermaid
graph TB
    subgraph "Weapon Entity Detection"
        AllClasses["Iterate all ServerClasses"]
        CheckProps["Check PropertyEntries"]
        HasIndex["Has m_iItemDefinitionIndex?"]
        HasClip["Has m_iClip1?"]
        IsEquipment["isEquipmentClass = true"]
    end
    
    subgraph "Weapon Entity: bindWeaponS2()"
        GetIndex["m_iItemDefinitionIndex"]
        MapType["EquipmentIndexMapping"]
        CreateEquip["NewEquipment(type)"]
        StoreWeapon["gameState.weapons[entityID]"]
        WatchOwner["m_hOwnerEntity.OnUpdate"]
        WatchShot["m_fLastShotTime.OnUpdate"]
        WatchClip["m_iClip1.OnUpdate"]
        WatchModel["CBodyComponent.m_hModel"]
    end
    
    subgraph "Owner Association"
        FindPlayer["FindByPawnHandle(owner)"]
        WatchMoney["Owner.m_pInGameMoneyServices.m_iAccount"]
        OnDestroyWeapon["OnDestroy callback"]
        RefundDetect["Detect ItemRefund event"]
    end
    
    subgraph "Player Inventory: bindPlayerWeapons()"
        WatchSlots["m_pWeaponServices.m_hMyWeapons"]
        Slot64["64 inventory slots"]
        GetWeapon["Get weapon by handle"]
        UpdateInv["Player.Inventory[entityID]"]
    end
    
    subgraph "GameState"
        Weapons["gameState.weapons"]
        PlayerInv["Player.Inventory"]
    end
    
    AllClasses --> CheckProps
    CheckProps --> HasIndex
    CheckProps --> HasClip
    HasIndex --> IsEquipment
    HasClip --> IsEquipment
    
    IsEquipment --> GetIndex
    GetIndex --> MapType
    MapType --> CreateEquip
    CreateEquip --> StoreWeapon
    StoreWeapon --> WatchOwner
    StoreWeapon --> WatchShot
    StoreWeapon --> WatchClip
    StoreWeapon --> WatchModel
    
    WatchOwner --> FindPlayer
    FindPlayer --> WatchMoney
    WatchOwner --> OnDestroyWeapon
    OnDestroyWeapon --> RefundDetect
    
    WatchSlots --> Slot64
    Slot64 --> GetWeapon
    GetWeapon --> UpdateInv
    
    StoreWeapon --> Weapons
    UpdateInv --> PlayerInv
```

**Weapon Binding Process:**

1. **Entity Class Detection**: Iterate all server classes and identify weapon classes by checking for `m_iItemDefinitionIndex` and `m_iClip1` properties
2. **Entity Creation**: When a weapon entity is created, `bindWeaponS2()` is called
3. **Type Resolution**: `m_iItemDefinitionIndex` is mapped to `EquipmentType` via `EquipmentIndexMapping`
4. **Storage**: Equipment object is stored in `gameState.weapons[entityID]`
5. **Owner Tracking**: `m_hOwnerEntity` property links the weapon to its owner player
6. **Money Monitoring**: When ownership changes, monitor owner's money for refund detection
7. **Fire Detection**: `m_fLastShotTime` property updates trigger `WeaponFire` events
8. **Reload Detection**: `m_iClip1` property updates clear the `IsReloading` flag
9. **Player Inventory**: `bindPlayerWeapons()` monitors player's weapon slots (`m_pWeaponServices.m_hMyWeapons`) and maintains the `Player.Inventory` map
10. **Inferno Binding**: `bindWeapons()` also registers `bindNewInferno` as the `OnEntityCreated` handler for `CInferno` entities, populating `gameState.infernos`

**Sources:** [pkg/demoinfocs/datatables.go:625-944](), [pkg/demoinfocs/datatables.go:1011-1053]()

---

## Bomb Binding

Bomb state binding tracks two entity types: `CC4` (held/dropped bomb) and `CPlantedC4` (planted bomb).

```mermaid
graph TB
    subgraph "CC4 Entity (Held Bomb)"
        CC4["CC4 Entity"]
        CC4Pos["Position Updates"]
        CC4Owner["m_hOwnerEntity"]
        CC4Arming["m_bStartedArming"]
    end
    
    subgraph "CPlantedC4 Entity"
        Planted["CPlantedC4 Entity"]
        PlantedPos["Position"]
        PlantedOwner["m_hOwnerEntity"]
        PlantedSite["m_nBombSite"]
        PlantedTicking["m_bBombTicking"]
        PlantedDefuser["m_hBombDefuser"]
        PlantedDefused["m_bBombDefused"]
    end
    
    subgraph "Bomb State Updates"
        CheckCarrier["Check carrier change"]
        BombPickup["BombPickup Event"]
        BombDropped["BombDropped Event"]
        PlantBegin["BombPlantBegin Event"]
        PlantAborted["BombPlantAborted Event"]
        BombPlanted["BombPlanted Event"]
    end
    
    subgraph "Defuse Tracking"
        DefuseStart["BombDefuseStart Event"]
        DefuseAborted["BombDefuseAborted Event"]
        DefuseComplete["BombDefused Event"]
        CheckTicking["Is bomb ticking?"]
        BombExplode["BombExplode Event"]
    end
    
    subgraph "GameState"
        BombState["gameState.bomb"]
        Carrier["bomb.Carrier"]
        LastPos["bomb.LastOnGroundPosition"]
        CurrentPlanter["gameState.currentPlanter"]
        CurrentDefuser["gameState.currentDefuser"]
    end
    
    CC4Pos --> LastPos
    CC4Owner --> CheckCarrier
    CheckCarrier -->|"New carrier"| BombPickup
    CheckCarrier -->|"No carrier"| BombDropped
    CheckCarrier --> Carrier
    
    CC4Arming -->|"true"| PlantBegin
    CC4Arming -->|"false"| PlantAborted
    PlantBegin --> CurrentPlanter
    PlantAborted --> CurrentPlanter
    
    Planted --> PlantedPos
    PlantedPos --> LastPos
    Planted --> BombPlanted
    BombPlanted --> CurrentPlanter
    
    PlantedDefuser -->|"Valid player"| DefuseStart
    PlantedDefuser -->|"Invalid + not defused"| DefuseAborted
    PlantedDefuser --> CurrentDefuser
    
    PlantedDefused -->|"true"| DefuseComplete
    DefuseComplete --> CurrentDefuser
    
    PlantedTicking -->|"false"| CheckTicking
    CheckTicking -->|"Not defuse event"| BombExplode
```

**Bomb Binding Process:**

**CC4 Entity (Held Bomb):**
1. `ServerClasses().FindByName("CC4")` registers callback for held bomb
2. `OnPositionUpdate()` tracks `bomb.LastOnGroundPosition`
3. `m_hOwnerEntity.OnUpdate()` detects carrier changes:
   - New carrier triggers `BombPickup` event and updates `bomb.Carrier`
   - Carrier lost triggers `BombDropped` event
4. `m_bStartedArming.OnUpdate()` tracks planting:
   - `true` triggers `BombPlantBegin` event and sets `gameState.currentPlanter`
   - `false` triggers `BombPlantAborted` event if planting was in progress

**CPlantedC4 Entity (Planted Bomb):**
1. `ServerClasses().FindByName("CPlantedC4")` registers callback for planted bomb
2. Entity creation triggers `BombPlanted` event
3. Position is stored in `bomb.LastOnGroundPosition`
4. `m_hBombDefuser.OnUpdate()` tracks defusing:
   - Valid player handle triggers `BombDefuseStart` event and sets `gameState.currentDefuser`
   - Invalid handle with non-defused bomb triggers `BombDefuseAborted` event
5. `m_bBombDefused.OnUpdate()` with `true` triggers `BombDefused` event
6. `m_bBombTicking.OnUpdate()` with `false` (when not a defuse event) triggers `BombExplode` event
7. `OnDestroy()` clears `currentPlanter` and `currentDefuser`

**Sources:** [pkg/demoinfocs/datatables.go:29-235]()

---

## Game Rules Binding

Game rules binding monitors match settings and phase changes through the `CCSGameRulesProxy` entity.

```mermaid
graph TB
    subgraph "CCSGameRulesProxy Entity"
        GREntity["CCSGameRulesProxy"]
        Prefix["cs_gamerules_data prefix"]
        RoundTime["m_iRoundTime"]
        Freezetime["m_bFreezePeriod"]
        GamePhase["m_gamePhase"]
        TotalRounds["m_totalRoundsPlayed"]
        WarmupPeriod["m_bWarmupPeriod"]
        MatchStarted["m_bHasMatchStarted"]
        Overtime["m_nOvertimePlaying"]
        RoundWinReason["m_eRoundWinReason"]
    end
    
    subgraph "State Updates"
        UpdateFreeze["Update isFreezetime"]
        UpdatePhase["Update gamePhase"]
        UpdateWarmup["Update isWarmupPeriod"]
        UpdateMatch["Update isMatchStarted"]
        UpdateOT["Update overtimeCount"]
        BindTotal["BindProperty totalRoundsPlayed"]
    end
    
    subgraph "Events"
        FreezeEvent["RoundFreezetimeChanged"]
        PhaseEvent["GamePhaseChanged"]
        TeamSwitch["TeamSideSwitch"]
        HalfEnded["GameHalfEnded"]
        WarmupEvent["IsWarmupPeriodChanged"]
        MatchEvent["MatchStartedChanged"]
        OTEvent["OvertimeNumberChanged"]
        RoundStart["RoundStart (delayed)"]
        RoundEnd["RoundEnd (delayed)"]
    end
    
    subgraph "GameState"
        Rules["gameState.rules"]
        RulesEntity["rules.entity"]
        IsFreeze["gameState.isFreezetime"]
        Phase["gameState.gamePhase"]
        IsWarmup["gameState.isWarmupPeriod"]
        IsStarted["gameState.isMatchStarted"]
        TotalRnd["gameState.totalRoundsPlayed"]
        OTCount["gameState.overtimeCount"]
    end
    
    GREntity --> Prefix
    
    Freezetime --> UpdateFreeze
    UpdateFreeze --> IsFreeze
    UpdateFreeze --> FreezeEvent
    
    GamePhase --> UpdatePhase
    UpdatePhase --> Phase
    UpdatePhase --> PhaseEvent
    PhaseEvent -->|"TeamSideSwitch"| TeamSwitch
    PhaseEvent -->|"GameHalfEnded"| HalfEnded
    
    WarmupPeriod --> UpdateWarmup
    UpdateWarmup --> IsWarmup
    UpdateWarmup --> WarmupEvent
    
    MatchStarted --> UpdateMatch
    UpdateMatch --> IsStarted
    UpdateMatch --> MatchEvent
    UpdateMatch --> RoundStart
    
    Overtime --> UpdateOT
    UpdateOT --> OTCount
    UpdateOT --> OTEvent
    
    TotalRounds --> BindTotal
    BindTotal --> TotalRnd
    
    RoundWinReason -->|"StillInProgress"| RoundStart
    RoundWinReason -->|"Other reasons"| RoundEnd
    
    GREntity --> RulesEntity
    RulesEntity --> Rules
```

**Game Rules Binding Process:**

1. `ServerClasses().FindByName("CCSGameRulesProxy")` registers callback
2. Entity is stored in `gameState.rules.entity`
3. Initial values are read: `m_iRoundTime`, `m_bMapHasRescueZone`, `m_bMapHasBombTarget`
4. **Freeze Time**: `m_bFreezePeriod.OnUpdate()` updates `gameState.isFreezetime` and dispatches `RoundFreezetimeChanged`
5. **Game Phase**: `m_gamePhase.OnUpdate()` updates `gameState.gamePhase`, dispatches `GamePhaseChanged`, and specific events like `TeamSideSwitch` or `GameHalfEnded`
6. **Warmup**: `m_bWarmupPeriod.OnUpdate()` updates `gameState.isWarmupPeriod` and dispatches `IsWarmupPeriodChanged`
7. **Match Start**: `m_bHasMatchStarted.OnUpdate()` updates `gameState.isMatchStarted` and dispatches `MatchStartedChanged`
8. **Overtime**: `m_nOvertimePlaying.OnUpdate()` updates `gameState.overtimeCount` and dispatches `OvertimeNumberChanged`
9. **Total Rounds**: `m_totalRoundsPlayed` is directly bound via `BindProperty()`
10. **Round State**: `m_eRoundWinReason.OnUpdate()` handles round start (value=0) and round end (value≠0) logic

The game rules binding includes special handling for delayed event dispatch to ensure proper event ordering (see delayed events in comments).

**Sources:** [pkg/demoinfocs/datatables.go:1043-1267]()

---

## Grenade Projectile Binding

Grenade projectile binding tracks thrown grenades and their trajectories.

```mermaid
graph TB
    subgraph "Entity Detection"
        AllClasses["Iterate ServerClasses"]
        CheckThrower["Has m_hThrower property?"]
        IsGrenade["Register as grenade"]
    end
    
    subgraph "Projectile Creation"
        OnCreate["OnEntityCreated callback"]
        NewProj["NewGrenadeProjectile()"]
        GetThrower["m_hOwnerEntity"]
        FindPlayer["FindPlayerByPawnHandle()"]
        StoreProj["gameState.grenadeProjectiles[entityID]"]
    end
    
    subgraph "Type Detection"
        OnFinish["OnCreateFinished callback"]
        GetModel["CBodyComponent.m_hModel"]
        MapModel["equipmentTypePerModel"]
        GetWeapon["getPlayerWeapon()"]
        CopyWeapon["Copy WeaponInstance"]
        AddThrown["addThrownGrenade()"]
        TrackFlash["Track flyingFlashbangs"]
    end
    
    subgraph "Trajectory Tracking"
        InitTraj["Append initial position"]
        WatchBounce["m_nBounces.OnUpdate"]
        AppendBounce["Append bounce position"]
        OnDestroy["OnDestroy callback"]
        FinalPos["Append final position"]
    end
    
    subgraph "Events"
        ThrowEvent["GrenadeProjectileThrow"]
        WeaponFire["WeaponFire (for grenades)"]
        BounceEvent["GrenadeProjectileBounce"]
        DestroyEvent["GrenadeProjectileDestroy"]
        FlashExplode["FlashExplode"]
    end
    
    subgraph "GameState"
        Projectiles["gameState.grenadeProjectiles"]
        Thrown["gameState.thrownGrenades"]
        Flying["gameState.flyingFlashbangs"]
    end
    
    AllClasses --> CheckThrower
    CheckThrower --> IsGrenade
    IsGrenade --> OnCreate
    
    OnCreate --> NewProj
    NewProj --> GetThrower
    GetThrower --> FindPlayer
    NewProj --> StoreProj
    StoreProj --> Projectiles
    
    OnCreate --> OnFinish
    OnFinish --> GetModel
    GetModel --> MapModel
    MapModel --> GetWeapon
    GetWeapon --> CopyWeapon
    CopyWeapon --> AddThrown
    AddThrown --> Thrown
    OnFinish -->|"Flash"| TrackFlash
    TrackFlash --> Flying
    OnFinish --> InitTraj
    OnFinish --> WeaponFire
    OnFinish --> ThrowEvent
    
    InitTraj --> WatchBounce
    WatchBounce --> AppendBounce
    WatchBounce --> BounceEvent
    
    OnCreate --> OnDestroy
    OnDestroy --> FinalPos
    OnDestroy --> FlashExplode
    OnDestroy --> DestroyEvent
```

**Grenade Projectile Binding Process:**

1. **Detection**: All server classes with `m_hThrower` property are identified as grenade entities
2. **Entity Creation**: `bindGrenadeProjectiles()` is called when a grenade entity is created
3. **Initial Setup**:
   - Create new `GrenadeProjectile` object
   - Store in `gameState.grenadeProjectiles[entityID]`
   - Read `m_hOwnerEntity` to find thrower
4. **Type Resolution** (on `OnCreateFinished`):
   - Read `CBodyComponent.m_hModel` property
   - Look up grenade type in `equipmentTypePerModel` map
   - Copy the weapon instance from thrower's inventory
   - Add to `thrownGrenades` tracking map
   - For flashbangs, add to `flyingFlashbangs` queue
5. **Trajectory Recording**:
   - Initial position appended on `OnCreateFinished`
   - `m_nBounces.OnUpdate()` triggers bounce tracking and `GrenadeProjectileBounce` event
   - Each bounce appends a trajectory entry
6. **Destruction**:
   - Final position appended on `OnDestroy`
   - For flashes, dispatch `FlashExplode` event
   - Dispatch `GrenadeProjectileDestroy` event
   - Call `nadeProjectileDestroyed()` to clean up
7. **Special Flash Handling**: Flashbangs are tracked specially to correlate with `m_flFlashDuration` property updates on players

**Sources:** [pkg/demoinfocs/datatables.go:659-825]()

---

## Inferno Binding

Inferno binding is registered inside `bindWeapons()` via `ServerClasses().FindByName("CInferno").OnEntityCreated(p.bindNewInferno)`. The `bindNewInferno()` function handles fire entities created when an incendiary grenade or Molotov cocktail ignites.

**Inferno Binding Process:**

1. When a `CInferno` entity is created, `bindNewInferno()` is called
2. The owner player is resolved via `m_hOwnerEntity` using `FindByPawnHandle()`
3. A new `common.Inferno` object is created and stored in `gameState.infernos[entityID]`
4. `OnCreateFinished` dispatches `events.InfernoStart`
5. `OnDestroy` calls `infernoExpired()`, which dispatches `events.InfernoExpired` and removes the inferno from `gameState.infernos`

> **Note:** Cleanup also happens at round end via `clearGrenadeProjectiles()` in `gameEventHandler`, which calls `infernoExpired()` for any infernos still active when `round_officially_ended` fires.

**Sources:** [pkg/demoinfocs/datatables.go:669](), [pkg/demoinfocs/datatables.go:1011-1053]()

---

## Hostage Binding

Hostage binding populates `gameState.hostages` by registering entity creation callbacks for hostage entities. `bindHostages()` is called from `bindEntities()`.

When a hostage entity is created, the binding:
1. Creates a `common.Hostage` object
2. Stores it in `gameState.hostages[entityID]`
3. Binds property updates (state changes such as being picked up or rescued)

Hostage objects are referenced in game events. In `game_events.go`, handlers for `hostage_hurt`, `hostage_killed`, and `hostage_rescued` look up the hostage by entity ID directly from `gameState.hostages`:

```
geh.gameState().hostages[int(data["hostage"].GetValShort())]
```

State changes on hostages also dispatch `events.HostageStateChanged`.

**Sources:** [pkg/demoinfocs/datatables.go:19-27](), [pkg/demoinfocs/game_state.go:27-31](), [pkg/demoinfocs/game_events.go:578-607]()

---

## Property Update Propagation

This diagram illustrates how a property change on an entity flows through the binding system to update game state and dispatch events.

```mermaid
sequenceDiagram
    participant Demo as Demo Data
    participant Parser as Parser
    participant Entities as Entity System
    participant Callbacks as Property Callbacks
    participant GameState as gameState
    participant Events as Event Dispatcher
    participant User as User Code
    
    Demo->>Parser: svc_PacketEntities
    Parser->>Entities: UpdateEntity()
    Entities->>Entities: Update property value
    Note over Entities: m_iTeamNum = 3 (CT)
    
    Entities->>Callbacks: Trigger Property.OnUpdate()
    Note over Callbacks: Callback registered in bindNewPlayerController
    
    Callbacks->>GameState: player.Team = Team(3)
    Callbacks->>GameState: player.TeamState = Team(Team(3))
    
    Callbacks->>Events: Dispatch(PlayerTeamChange)
    Events->>User: Handle PlayerTeamChange event
    
    Note over User: User can query GameState
    User->>GameState: Participants().Playing()
    GameState->>User: Returns updated player list
```

**Update Flow:**

1. Parser receives `svc_PacketEntities` message from demo data
2. Entity system updates property value on the entity
3. Property callback registered during binding is triggered
4. Callback updates game state (e.g., `player.Team`, `player.TeamState`)
5. Callback dispatches relevant event (e.g., `PlayerTeamChange`)
6. User event handler receives the event
7. User code can query updated game state

**Sources:** [pkg/demoinfocs/datatables.go:427-430]()

---

## State Query API

The game state is accessed through the `GameState` interface, which provides methods to query current match state.

### Primary Access Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `IngameTick()` | `int` | Current server tick number |
| `Participants()` | `Participants` | Player access and utility functions |
| `Team(team)` | `*TeamState` | Get specific team state (CT/T) |
| `TeamCounterTerrorists()` | `*TeamState` | CT team state |
| `TeamTerrorists()` | `*TeamState` | T team state |
| `GrenadeProjectiles()` | `map[int]*GrenadeProjectile` | Active grenade projectiles |
| `Infernos()` | `map[int]*Inferno` | Currently burning fires |
| `Weapons()` | `map[int]*Equipment` | All weapon entities |
| `Bomb()` | `*Bomb` | Current bomb state |
| `Rules()` | `GameRules` | Match settings and rules |
| `TotalRoundsPlayed()` | `int` | Rounds played count |
| `GamePhase()` | `GamePhase` | Current game phase |
| `IsWarmupPeriod()` | `bool` | Warmup status |
| `IsFreezetimePeriod()` | `bool` | Freezetime status |
| `IsMatchStarted()` | `bool` | Match started status |

**Sources:** [pkg/demoinfocs/game_state_interface.go:1-68]()

### Participants Interface

The `Participants` interface provides filtered access to players:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `ByUserID()` | `map[int]*Player` | Connected players by user ID (snapshot) |
| `ByEntityID()` | `map[int]*Player` | Connected players by entity ID (snapshot) |
| `AllByUserID()` | `map[int]*Player` | All players including disconnected (snapshot) |
| `All()` | `[]*Player` | All known players including disconnected |
| `Connected()` | `[]*Player` | Currently connected players |
| `Playing()` | `[]*Player` | Players not spectating or unassigned |
| `TeamMembers(team)` | `[]*Player` | Players on specific team |
| `FindByPawnHandle(handle)` | `*Player` | Find by pawn entity handle (CS2 only) |
| `FindByHandle64(handle)` | `*Player` | Find by controller entity handle |
| `SpottersOf(spotted)` | `[]*Player` | Players who currently spot the given player |
| `SpottedBy(spotter)` | `[]*Player` | Players that the given player currently spots |

> **Note on spotting:** Spotting is based on the `m_bSpottedByMask` property, not line-of-sight or FOV. It may behave unexpectedly with multiple simultaneous spotters.

**Sources:** [pkg/demoinfocs/participants_interface.go:1-59](), [pkg/demoinfocs/game_state.go:410-469]()

---

## Summary

The game state management system transforms low-level entity data into structured game objects through a comprehensive binding architecture:

1. **Binding Registration**: `bindEntities()` registers callbacks for all relevant entity classes during parser initialization
2. **Entity Creation**: When entities are created, callbacks instantiate corresponding game objects and store them in `gameState` collections
3. **Property Monitoring**: Property callbacks update game state and dispatch events when entity properties change
4. **State Access**: The `GameState` interface provides queryable access to all parsed game information
5. **Event Generation**: State changes trigger events that inform user code about game developments

This architecture separates entity-level details from game logic, providing a clean API for accessing match state without requiring knowledge of the underlying entity system.

**Sources:** [pkg/demoinfocs/datatables.go:1-1267](), [pkg/demoinfocs/game_state.go:1-470]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/demoinfocs/common/common_test.go](pkg/demoinfocs/common/common_test.go)
- [pkg/demoinfocs/common/player.go](pkg/demoinfocs/common/player.go)
- [pkg/demoinfocs/common/player_test.go](pkg/demoinfocs/common/player_test.go)
- [pkg/demoinfocs/datatables_test.go](pkg/demoinfocs/datatables_test.go)
- [pkg/demoinfocs/events/events_test.go](pkg/demoinfocs/events/events_test.go)
- [pkg/demoinfocs/fake/game_rules.go](pkg/demoinfocs/fake/game_rules.go)
- [pkg/demoinfocs/fake/game_state.go](pkg/demoinfocs/fake/game_state.go)
- [pkg/demoinfocs/fake/parser.go](pkg/demoinfocs/fake/parser.go)
- [pkg/demoinfocs/fake/parser_test.go](pkg/demoinfocs/fake/parser_test.go)
- [pkg/demoinfocs/fake/participants.go](pkg/demoinfocs/fake/participants.go)
- [pkg/demoinfocs/game_rules_interface.go](pkg/demoinfocs/game_rules_interface.go)
- [pkg/demoinfocs/game_state_interface.go](pkg/demoinfocs/game_state_interface.go)
- [pkg/demoinfocs/game_state_test.go](pkg/demoinfocs/game_state_test.go)
- [pkg/demoinfocs/parser_interface.go](pkg/demoinfocs/parser_interface.go)
- [pkg/demoinfocs/parser_test.go](pkg/demoinfocs/parser_test.go)
- [pkg/demoinfocs/participants_interface.go](pkg/demoinfocs/participants_interface.go)

</details>



This section documents the complete public API of `demoinfocs-golang`. It covers the interfaces and types that consumers of the library interact with directly: parsing demos, accessing game state, reading player data, and inspecting in-game objects.

For an explanation of *how* these components work internally, see [Core Architecture](#3). For setup and a first working example, see [Getting Started](#2).

---

## Package Layout

The public API is spread across two primary packages and one mock package:

| Package | Import Path | Role |
|---|---|---|
| `demoinfocs` | `github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs` | `Parser`, `GameState`, `Participants`, `GameRules` interfaces |
| `common` | `.../pkg/demoinfocs/common` | `Player`, `TeamState`, `Equipment`, `Bomb`, `Inferno`, `GrenadeProjectile`, `Hostage` types |
| `events` | `.../pkg/demoinfocs/events` | All structured event types |
| `fake` | `.../pkg/demoinfocs/fake` | Testify-based mocks of `Parser`, `GameState`, `Participants`, `GameRules` |

Sources: [pkg/demoinfocs/parser_interface.go:1-10](), [pkg/demoinfocs/game_state_interface.go:1-10](), [pkg/demoinfocs/fake/parser.go:1-16]()

---

## Interface Dependency Map

The following diagram shows how the primary public interfaces relate to each other and maps them to their defining files.

**Primary API Interfaces**

```mermaid
graph TD
    ParserInterface["Parser\n(parser_interface.go)"]
    GameStateInterface["GameState\n(game_state_interface.go)"]
    ParticipantsInterface["Participants\n(participants_interface.go)"]
    GameRulesInterface["GameRules\n(game_rules_interface.go)"]
    TeamState["common.TeamState\n(common/team.go)"]
    Player["common.Player\n(common/player.go)"]
    Equipment["common.Equipment\n(common/equipment.go)"]
    Bomb["common.Bomb\n(common/bomb.go)"]
    Inferno["common.Inferno\n(common/inferno.go)"]
    GrenadeProjectile["common.GrenadeProjectile\n(common/common.go)"]
    Hostage["common.Hostage\n(common/hostage.go)"]

    ParserInterface -->|"GameState()"| GameStateInterface
    GameStateInterface -->|"Participants()"| ParticipantsInterface
    GameStateInterface -->|"Rules()"| GameRulesInterface
    GameStateInterface -->|"TeamTerrorists()\nTeamCounterTerrorists()"| TeamState
    GameStateInterface -->|"GrenadeProjectiles()"| GrenadeProjectile
    GameStateInterface -->|"Infernos()"| Inferno
    GameStateInterface -->|"Weapons()"| Equipment
    GameStateInterface -->|"Bomb()"| Bomb
    GameStateInterface -->|"Hostages()"| Hostage
    ParticipantsInterface -->|"All()\nPlaying()\nConnected()"| Player
    TeamState -->|"Members()"| Player
    Player -->|"ActiveWeapon()\nWeapons()"| Equipment
```

Sources: [pkg/demoinfocs/parser_interface.go:34-122](), [pkg/demoinfocs/game_state_interface.go:12-67](), [pkg/demoinfocs/participants_interface.go:14-58](), [pkg/demoinfocs/game_rules_interface.go:12-28]()

---

## Mock Implementations

The `fake` package provides testify-based mocks for all major interfaces, which implement the same interfaces as the real types:

**Mock Types and Their Implemented Interfaces**

```mermaid
graph LR
    subgraph "pkg/demoinfocs/fake"
        FakeParser["fake.Parser\n(fake/parser.go)"]
        FakeGameState["fake.GameState\n(fake/game_state.go)"]
        FakeParticipants["fake.Participants\n(fake/participants.go)"]
        FakeGameRules["fake.GameRules\n(fake/game_rules.go)"]
    end

    subgraph "pkg/demoinfocs (interfaces)"
        IParser["demoinfocs.Parser"]
        IGameState["demoinfocs.GameState"]
        IParticipants["demoinfocs.Participants"]
        IGameRules["demoinfocs.GameRules"]
    end

    FakeParser -->|"implements"| IParser
    FakeGameState -->|"implements"| IGameState
    FakeParticipants -->|"implements"| IParticipants
    FakeGameRules -->|"implements"| IGameRules
```

Sources: [pkg/demoinfocs/fake/parser.go:16-16](), [pkg/demoinfocs/fake/game_state.go:11-11](), [pkg/demoinfocs/fake/participants.go:10-10](), [pkg/demoinfocs/fake/game_rules.go:12-12]()

---

## Sub-sections

### [4.1 — Parser Interface](#4.1)

Covers the `Parser` interface defined in [pkg/demoinfocs/parser_interface.go](), including:

- Constructor functions: `NewParser`, `NewParserWithConfig`, `ParseFile`
- Parsing methods: `ParseToEnd()`, `ParseNextFrame()`, `ParseHeader()`
- Event registration: `RegisterEventHandler()`, `UnregisterEventHandler()`
- Net message registration: `RegisterNetMessageHandler()`, `UnregisterNetMessageHandler()`
- Status accessors: `CurrentFrame()`, `CurrentTime()`, `TickRate()`, `TickTime()`, `Progress()`
- Cancellation and cleanup: `Cancel()`, `Close()`

---

### [4.2 — Game State API](#4.2)

Covers the `GameState`, `Participants`, and `GameRules` interfaces, all defined in [pkg/demoinfocs/]():

| Interface | Defined In |
|---|---|
| `GameState` | `game_state_interface.go` |
| `Participants` | `participants_interface.go` |
| `GameRules` | `game_rules_interface.go` |

Key methods include team accessors (`TeamTerrorists()`, `TeamCounterTerrorists()`), tick info (`IngameTick()`), round state (`IsWarmupPeriod()`, `IsFreezetimePeriod()`, `IsMatchStarted()`), entity lookup (`EntityByHandle()`), and ConVar access (`ConVars()`).

---

### [4.3 — Players and Teams](#4.3)

Covers the `Player` struct and `TeamState` type defined in [pkg/demoinfocs/common/player.go]() and the adjacent team file:

- Identity: `SteamID64`, `Name`, `UserID`, `SteamID32()`, `ClanTag()`
- Status: `IsAlive()`, `IsBlinded()`, `IsAirborne()`, `IsDucking()`, `Health()`, `Armor()`
- Position and view: `Position()`, `ViewDirectionX()`, `ViewDirectionY()`
- Equipment: `ActiveWeapon()`, `Weapons()`, `Inventory`
- Scoreboard: `Kills()`, `Deaths()`, `Assists()`, `MVPs()`, `Score()`, `Rank()`
- Economy: `Money()`, `MoneySpentThisRound()`, `MoneySpentTotal()`
- Flags: `PlayerFlags` type with `OnGround()`, `Ducking()`, `DuckingKeyPressed()`

---

### [4.4 — Equipment and Weapons](#4.4)

Covers the `Equipment` struct, `EquipmentType`, and `EquipmentClass` constants from the `common` package:

- Type constants: `EqAK47`, `EqGlock`, `EqKnife`, `EqFlash`, etc.
- Class groupings: firearms, grenades, equipment
- `Equipment` methods: ammo counts, zoom level, silenced state, owner lookup
- Utility functions: `MapEquipment()`, `EquipmentIndexMapping`

---

### [4.5 — Game Objects](#4.5)

Covers non-player game entities tracked in `GameState`, all defined in [pkg/demoinfocs/common/]():

| Type | Accessor on GameState | Description |
|---|---|---|
| `common.Bomb` | `Bomb()` | Bomb carrier, position, defuse state |
| `common.Inferno` | `Infernos()` | Active fire areas from molotovs/incendiaries |
| `common.GrenadeProjectile` | `GrenadeProjectiles()` | In-flight grenade entities |
| `common.Hostage` | `Hostages()` | Hostage entities (hostage mode maps) |

Includes fields, lifecycle notes, and `TrajectoryEntry` for grenade path data.

---

## Error Values

Key sentinel errors defined in the `demoinfocs` package:

| Symbol | Meaning |
|---|---|
| `ErrCancelled` | Returned by `ParseToEnd()` when `Cancel()` is called |
| `ErrUnexpectedEndOfDemo` | Incomplete or truncated demo file |
| `ErrFailedToRetrieveGameRule` | `GameRules` method could not read the requested value |

Errors specific to player data (`ErrDataNotAvailable`, `ErrNotSupportedByDemo`) are defined in [pkg/demoinfocs/common/player.go:522-524]().

Sources: [pkg/demoinfocs/parser_interface.go:103-122](), [pkg/demoinfocs/common/player.go:521-524]()

---

# Page: Parser Interface

# Parser Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/demoinfocs/debug_on.go](pkg/demoinfocs/debug_on.go)
- [pkg/demoinfocs/demoinfocs_test.go](pkg/demoinfocs/demoinfocs_test.go)
- [pkg/demoinfocs/fake/parser.go](pkg/demoinfocs/fake/parser.go)
- [pkg/demoinfocs/fake/parser_test.go](pkg/demoinfocs/fake/parser_test.go)
- [pkg/demoinfocs/net_messages.go](pkg/demoinfocs/net_messages.go)
- [pkg/demoinfocs/parser.go](pkg/demoinfocs/parser.go)
- [pkg/demoinfocs/parser_interface.go](pkg/demoinfocs/parser_interface.go)
- [pkg/demoinfocs/parser_test.go](pkg/demoinfocs/parser_test.go)
- [pkg/demoinfocs/parsing.go](pkg/demoinfocs/parsing.go)
- [pkg/demoinfocs/stringtables.go](pkg/demoinfocs/stringtables.go)

</details>



This document provides a comprehensive reference for the `Parser` interface, which serves as the primary entry point for parsing CS:GO and CS2 demo files. The Parser interface defines all methods for controlling demo parsing, handling events, accessing game state, and managing resources.

For information about the game state data structures returned by the parser, see [Game State](#4.2). For details about specific event types and their handling, see [Event System](#3.2).

## Core Interface Overview

The `Parser` interface is defined in [pkg/demoinfocs/parser_interface.go:34-122]() and provides a comprehensive API for demo parsing operations. The interface is designed to be mockable for testing purposes, with a corresponding mock implementation available.

```mermaid
graph TB
    subgraph "Parser Interface Methods"
        ParseOps["Parsing Operations"]
        EventHandling["Event & Message Handling"] 
        StateAccess["State Access"]
        ResourceMgmt["Resource Management"]
    end
    
    subgraph "Parsing Operations"
        ParseToEnd["ParseToEnd()"]
        ParseNextFrame["ParseNextFrame()"]
        Cancel["Cancel()"]
    end
    
    subgraph "Event & Message Handling"
        RegisterEventHandler["RegisterEventHandler(handler any)"]
        UnregisterEventHandler["UnregisterEventHandler(identifier)"]
        RegisterNetMessageHandler["RegisterNetMessageHandler(handler any)"]
        UnregisterNetMessageHandler["UnregisterNetMessageHandler(identifier)"]
    end
    
    subgraph "State Access"
        GameState["GameState()"]
        CurrentFrame["CurrentFrame()"]
        CurrentTime["CurrentTime()"]
        TickRate["TickRate()"]
        TickTime["TickTime()"]
        Progress["Progress()"]
        ServerClasses["ServerClasses()"]
    end
    
    subgraph "Resource Management"
        Close["Close()"]
    end
    
    ParseOps --> ParseToEnd
    ParseOps --> ParseNextFrame
    ParseOps --> Cancel
    
    EventHandling --> RegisterEventHandler
    EventHandling --> UnregisterEventHandler
    EventHandling --> RegisterNetMessageHandler
    EventHandling --> UnregisterNetMessageHandler
    
    StateAccess --> GameState
    StateAccess --> CurrentFrame
    StateAccess --> CurrentTime
    StateAccess --> TickRate
    StateAccess --> TickTime
    StateAccess --> Progress
    StateAccess --> ServerClasses
    
    ResourceMgmt --> Close
```

**Sources:** [pkg/demoinfocs/parser_interface.go:34-122]()

## Parsing Operations

The Parser interface provides three main methods for controlling demo parsing execution:

| Method | Purpose | Return Values |
|--------|---------|---------------|
| `ParseToEnd()` | Parse the entire demo from current position to end | `error` |
| `ParseNextFrame()` | Parse a single demo frame/tick | `(moreFrames bool, err error)` |
| `Cancel()` | Abort ongoing `ParseToEnd()` operation | None |

### ParseToEnd

The `ParseToEnd()` method attempts to parse the demo until the end and is the most commonly used parsing method. It automatically handles frame-by-frame parsing internally and dispatches events as they are encountered.

```go
// Basic usage pattern from examples
p := demoinfocs.NewParser(f)
defer p.Close()

// Register event handlers before parsing
p.RegisterEventHandler(func(e events.Kill) {
    fmt.Printf("%s killed %s\n", e.Killer.Name, e.Victim.Name)
})

// Parse the entire demo
err := p.ParseToEnd()
```

### ParseNextFrame

The `ParseNextFrame()` method provides frame-by-frame control over parsing, useful for scenarios requiring fine-grained control or progress reporting.

**Sources:** [pkg/demoinfocs/parser_interface.go:103-121](), [examples/print-events/print_events.go:65-67]()

## Event and Message Handling

The Parser interface supports two types of handlers: event handlers for game events and net message handlers for low-level network messages.

```mermaid
sequenceDiagram
    participant Client
    participant Parser
    participant EventDispatcher["dp.Dispatcher"]
    participant MsgDispatcher["dp.Dispatcher"]
    
    Client->>Parser: "RegisterEventHandler(func(events.Kill))"
    Parser->>EventDispatcher: "RegisterHandler(handler)"
    EventDispatcher-->>Parser: "HandlerIdentifier"
    Parser-->>Client: "HandlerIdentifier"
    
    Client->>Parser: "RegisterNetMessageHandler(func(*msg.CSVCMsg_ServerInfo))"
    Parser->>MsgDispatcher: "RegisterHandler(handler)"
    MsgDispatcher-->>Parser: "HandlerIdentifier"
    Parser-->>Client: "HandlerIdentifier"
    
    Note over Parser: "During parsing..."
    Parser->>EventDispatcher: "Dispatch(killEvent)"
    EventDispatcher->>Client: "func(events.Kill) called"
    
    Parser->>MsgDispatcher: "Dispatch(serverInfoMsg)"
    MsgDispatcher->>Client: "func(*msg.CSVCMsg_ServerInfo) called"
```

### Event Handler Registration

Event handlers are registered using `RegisterEventHandler(handler any)` where the handler must be a function accepting a specific event type:

```go
// Example event handler registrations
p.RegisterEventHandler(func(e events.Kill) {
    // Handle kill events
})

p.RegisterEventHandler(func(e events.RoundEnd) {
    // Handle round end events  
})

// Generic handler for all events
p.RegisterEventHandler(func(e any) {
    // Handle any event type
})
```

### Net Message Handler Registration

Net message handlers are registered using `RegisterNetMessageHandler(handler any)` for low-level protocol messages:

```go
p.RegisterNetMessageHandler(func(m *msg.CSVCMsg_ServerInfo) {
    fmt.Println("Map:", m.GetMapName())
})
```

Both registration methods return a `dp.HandlerIdentifier` that can be used with the corresponding unregister methods.

**Sources:** [pkg/demoinfocs/parser_interface.go:78-98](), [examples/print-events/print_events.go:24-63]()

## State Access Methods

The Parser interface provides several methods for accessing current parsing state and game information:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `GameState()` | `GameState` | Access current game state including players, teams, equipment |
| `CurrentFrame()` | `int` | Get current demo frame number (demo tick) |
| `CurrentTime()` | `time.Duration` | Get elapsed time since demo start |
| `TickRate()` | `float64` | Get server tick rate (ticks per second) |
| `TickTime()` | `time.Duration` | Get duration of a single tick |
| `Progress()` | `float32` | Get parsing progress from 0.0 to 1.0 |
| `ServerClasses()` | `st.ServerClasses` | Get server class definitions for entities |

### Timing Information

The Parser provides multiple ways to access timing information:

- `CurrentFrame()` returns the demo frame number, starting from 0
- `CurrentTime()` calculates elapsed time based on tick interval and current ingame tick
- `TickRate()` returns ticks per second, preferring `CSVCMsg_ServerInfo` data over header info
- `TickTime()` returns the duration of a single server tick

The timing calculations use server tick information when available, falling back to demo header data if necessary.

**Sources:** [pkg/demoinfocs/parser_interface.go:35-61](), [pkg/demoinfocs/parser_test.go:15-61]()

## Resource Management

### Close Method

The `Close()` method must be called to properly release resources used by the Parser, including goroutines and file handles. Failure to call `Close()` will result in memory leaks.

```go
p := demoinfocs.NewParser(f)
defer p.Close() // Always defer Close() immediately after creation
```

The `Close()` method stops internal dispatchers and prevents further event processing, as demonstrated in the test suite where messages sent after closing are not processed.

**Sources:** [pkg/demoinfocs/parser_interface.go:99-102](), [pkg/demoinfocs/parser_test.go:117-137]()

## Mock Implementation

The library provides a complete mock implementation in the `fake` package for testing purposes. The mock parser implements the same interface but allows controlled simulation of parsing behavior.

```mermaid
graph TB
    subgraph "Mock Parser Features"
        MockParser["fake.Parser"]
        EventMocking["Event Mocking"]
        NetMsgMocking["Net Message Mocking"]
        FrameControl["Frame-by-Frame Control"]
    end
    
    subgraph "Mock Methods"
        MockEvents["MockEvents(events...)"]
        MockEventsFrame["MockEventsFrame(frame, events...)"]
        MockNetMessages["MockNetMessages(messages...)"]
        MockNetMessagesFrame["MockNetMessagesFrame(frame, messages...)"]
    end
    
    subgraph "Testing Integration"
        TestifyMock["testify/mock.Mock"]
        Dispatchers["Internal Dispatchers"]
        FrameTracking["Frame Tracking"]
    end
    
    MockParser --> EventMocking
    MockParser --> NetMsgMocking
    MockParser --> FrameControl
    
    EventMocking --> MockEvents
    EventMocking --> MockEventsFrame
    NetMsgMocking --> MockNetMessages
    NetMsgMocking --> MockNetMessagesFrame
    
    MockParser --> TestifyMock
    MockParser --> Dispatchers
    MockParser --> FrameTracking
```

### Mock Usage Pattern

```go
// Create mock parser
p := fake.NewParser()
p.On("ParseToEnd").Return(nil)

// Mock events for different frames
p.MockEvents(events.Kill{...})
p.MockEvents(events.RoundEnd{...})

// Register handlers and parse
p.RegisterEventHandler(func(e events.Kill) { /* test logic */ })
err := p.ParseToEnd()
```

The mock implementation maintains separate maps for events and net messages by frame number, allowing precise control over when events are dispatched during parsing.

**Sources:** [pkg/demoinfocs/fake/parser.go:16-84](), [pkg/demoinfocs/fake/parser_test.go:15-115]()

---

# Page: Game State API

# Game State API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/demoinfocs/datatables.go](pkg/demoinfocs/datatables.go)
- [pkg/demoinfocs/datatables_test.go](pkg/demoinfocs/datatables_test.go)
- [pkg/demoinfocs/events/events.go](pkg/demoinfocs/events/events.go)
- [pkg/demoinfocs/fake/game_rules.go](pkg/demoinfocs/fake/game_rules.go)
- [pkg/demoinfocs/fake/game_state.go](pkg/demoinfocs/fake/game_state.go)
- [pkg/demoinfocs/fake/participants.go](pkg/demoinfocs/fake/participants.go)
- [pkg/demoinfocs/game_events.go](pkg/demoinfocs/game_events.go)
- [pkg/demoinfocs/game_events_test.go](pkg/demoinfocs/game_events_test.go)
- [pkg/demoinfocs/game_rules_interface.go](pkg/demoinfocs/game_rules_interface.go)
- [pkg/demoinfocs/game_state.go](pkg/demoinfocs/game_state.go)
- [pkg/demoinfocs/game_state_interface.go](pkg/demoinfocs/game_state_interface.go)
- [pkg/demoinfocs/game_state_test.go](pkg/demoinfocs/game_state_test.go)
- [pkg/demoinfocs/participants_interface.go](pkg/demoinfocs/participants_interface.go)
- [test/default.golden](test/default.golden)

</details>



This page documents the `GameState`, `Participants`, and `GameRules` interfaces — the primary read-only API for inspecting the current match state during or after parsing. It covers all methods, return types, and key usage notes.

For information on how the parser drives state updates via entity binding, see [Game State Management](#3.4). For documentation on the `Player` struct and `TeamState` accessible via this API, see [Players and Teams](#4.3). For game object types (`Bomb`, `Inferno`, `GrenadeProjectile`, etc.) returned by this API, see [Game Objects](#4.5).

---

## Interface Overview

Three interfaces form the public game state API. All are defined in the `demoinfocs` package and are accessed via `Parser.GameState()`.

**Interface relationship diagram**

```mermaid
graph TD
  P["Parser"] -->|"GameState()"| GS["GameState interface\n(game_state_interface.go)"]
  GS -->|"Participants()"| PTCP["Participants interface\n(participants_interface.go)"]
  GS -->|"Rules()"| GR["GameRules interface\n(game_rules_interface.go)"]
  GS -->|"TeamTerrorists()\nTeamCounterTerrorists()\nTeam()"| TS["*common.TeamState"]
  GS -->|"Bomb()"| B["*common.Bomb"]
  GS -->|"GrenadeProjectiles()"| GP["map[int]*common.GrenadeProjectile"]
  GS -->|"Infernos()"| INF["map[int]*common.Inferno"]
  GS -->|"Weapons()"| WPN["map[int]*common.Equipment"]
  GS -->|"Entities()"| ENT["map[int]st.Entity"]
  GS -->|"Hostages()"| HST["[]*common.Hostage"]
  PTCP -->|"ByUserID()\nByEntityID()\nAll()\nConnected()\nPlaying()\nTeamMembers()"| PL["*common.Player"]
```

Sources: [pkg/demoinfocs/game_state_interface.go:1-67](), [pkg/demoinfocs/participants_interface.go:1-58](), [pkg/demoinfocs/game_rules_interface.go:1-28]()

---

## Implementation and Code Structure

The interfaces are auto-generated from the concrete structs using `ifacemaker`. The concrete types are:

| Interface | Concrete struct | File |
|---|---|---|
| `GameState` | `gameState` | `pkg/demoinfocs/game_state.go` |
| `Participants` | `participants` | `pkg/demoinfocs/game_state.go` |
| `GameRules` | `gameRules` | `pkg/demoinfocs/game_state.go` |

The `//go:generate` directives at the top of `game_state.go` control auto-generation:

[pkg/demoinfocs/game_state.go:14-16]()

Mock implementations for testing exist in `pkg/demoinfocs/fake/`: `fake.GameState`, `fake.Participants`, `fake.GameRules`.

---

## `GameState` Interface

Defined in [pkg/demoinfocs/game_state_interface.go:12-67]().

### Tick and Phase Methods

| Method | Return type | Notes |
|---|---|---|
| `IngameTick()` | `int` | Server tick number. May return negative values early in a demo. |
| `TotalRoundsPlayed()` | `int` | From `CCSGameRulesProxy.m_totalRoundsPlayed`. |
| `GamePhase()` | `common.GamePhase` | See `common/gamerules.go` for `GamePhase` constants. |
| `IsWarmupPeriod()` | `bool` | From `CCSGameRulesProxy.m_bWarmupPeriod`. |
| `IsFreezetimePeriod()` | `bool` | From `CCSGameRulesProxy.m_bFreezePeriod`. |
| `IsMatchStarted()` | `bool` | From `CCSGameRulesProxy.m_bHasMatchStarted`. |
| `OvertimeCount()` | `int` | From `CCSGameRulesProxy.m_nOvertimePlaying`. |

Sources: [pkg/demoinfocs/game_state.go:92-209]()

### Team Methods

| Method | Return type | Notes |
|---|---|---|
| `Team(team common.Team)` | `*common.TeamState` | Returns `nil` for `TeamSpectators` / `TeamUnassigned`. |
| `TeamTerrorists()` | `*common.TeamState` | Direct pointer to the T team state. |
| `TeamCounterTerrorists()` | `*common.TeamState` | Direct pointer to the CT team state. |

> **Note on side swaps:** The pointers returned by `TeamTerrorists()` and `TeamCounterTerrorists()` always refer to the *current* T and CT side respectively — they do not swap when the teams change sides. If you store a `*common.TeamState` reference and teams change sides, the reference will still point to the same physical struct which now represents a different side. Handle side swap events accordingly.

Sources: [pkg/demoinfocs/game_state.go:99-125]()

### Object Collection Methods

| Method | Return type | Key |
|---|---|---|
| `Participants()` | `Participants` | All connected and disconnected players. See the `Participants` section below. |
| `Rules()` | `GameRules` | Match configuration rules. See the `GameRules` section below. |
| `Hostages()` | `[]*common.Hostage` | All currently known hostages. |
| `GrenadeProjectiles()` | `map[int]*common.GrenadeProjectile` | Entity-ID → in-flight or active grenade projectiles (not yet detonated). |
| `Infernos()` | `map[int]*common.Inferno` | Entity-ID → active fire areas. |
| `Weapons()` | `map[int]*common.Equipment` | Entity-ID → all weapon entities currently in the game. |
| `Entities()` | `map[int]st.Entity` | Entity-ID → all entities (players, weapons, fire, etc.). |
| `Bomb()` | `*common.Bomb` | Current bomb state (carrier, last position, etc.). |
| `EntityByHandle(handle uint64)` | `st.Entity` | Resolves an entity handle to an entity. Returns `nil` for invalid handles. |

Sources: [pkg/demoinfocs/game_state.go:127-223]()

---

## `Participants` Interface

Defined in [pkg/demoinfocs/participants_interface.go:14-58]().

`Participants` is obtained via `GameState.Participants()`. Its underlying `participants` struct holds references to the live `playersByUserID` and `playersByEntityID` maps inside `gameState`, so the `Participants` value is always current — but the slices and maps it returns are snapshots.

**Participant lookup diagram**

```mermaid
graph LR
  ptcp["participants struct"] -->|"playersByUserID\nmap[int]*Player"| ByUID["ByUserID()\nAllByUserID()\nAll()\nConnected()\nPlaying()\nTeamMembers()"]
  ptcp -->|"playersByEntityID\nmap[int]*Player"| ByEID["ByEntityID()\nFindByHandle64()"]
  ptcp -->|"iterates All()"| ByPawn["FindByPawnHandle()\n(Source 2 only)"]
```

Sources: [pkg/demoinfocs/game_state.go:315-443]()

### Player Retrieval Methods

| Method | Returns | Description |
|---|---|---|
| `ByUserID()` | `map[int]*common.Player` | Snapshot of connected players keyed by user-ID. Excludes disconnected players and players without an entity. |
| `AllByUserID()` | `map[int]*common.Player` | Snapshot of all known players (including disconnected) keyed by user-ID. |
| `ByEntityID()` | `map[int]*common.Player` | Snapshot of connected players keyed by entity-ID. |
| `All()` | `[]*common.Player` | Slice of all known players including disconnected. |
| `Connected()` | `[]*common.Player` | Players with `IsConnected == true` and a valid `Entity`. |
| `Playing()` | `[]*common.Player` | Connected players with `Team != TeamSpectators && Team != TeamUnassigned`. |
| `TeamMembers(team common.Team)` | `[]*common.Player` | Connected players belonging to `team`. |

### Handle-Based Lookup Methods

| Method | Description |
|---|---|
| `FindByHandle64(handle uint64)` | Resolves an entity-handle (e.g. from a weapon's `m_hOwnerEntity`) to a `*common.Player`. Returns `nil` if not found or if `handle == invalidEntityHandle`. |
| `FindByPawnHandle(handle uint64)` | Source 2 only. Finds a player whose pawn entity matches the handle. Used internally to resolve `m_hOwnerEntity` on pawn-level properties. Returns `nil` if not found. |

### Spotting Methods

| Method | Description |
|---|---|
| `SpottersOf(spotted *common.Player)` | Returns players who have spotted the given player via the `m_bSpottedByMask` bitmask. Not line-of-sight. |
| `SpottedBy(spotter *common.Player)` | Returns players that the given spotter has spotted. |

> **Snapshot semantics:** `ByUserID()`, `ByEntityID()`, `AllByUserID()`, `All()`, `Connected()`, `Playing()`, and `TeamMembers()` all return copies (snapshots). Mutating the returned collection does not affect the underlying state.

Sources: [pkg/demoinfocs/game_state.go:320-469](), [pkg/demoinfocs/game_state_test.go:44-74]()

---

## `GameRules` Interface

Defined in [pkg/demoinfocs/game_rules_interface.go:12-28]().

`GameRules` is accessed via `GameState.Rules()`. It exposes match configuration values sourced from `CCSGameRulesProxy` entity properties and ConVars.

### Methods

| Method | Return type | Source |
|---|---|---|
| `RoundTime()` | `(time.Duration, error)` | `CCSGameRulesProxy.cs_gamerules_data.m_iRoundTime` entity property |
| `FreezeTime()` | `(time.Duration, error)` | `mp_freezetime` ConVar |
| `BombTime()` | `(time.Duration, error)` | `mp_c4timer` ConVar |
| `ConVars()` | `map[string]string` | All received CVar key-value pairs |
| `Entity()` | `st.Entity` | The raw `CCSGameRulesProxy` entity |

All three `time.Duration` methods may return `ErrFailedToRetrieveGameRule` if the underlying entity property or ConVar is not yet available. Callers should always check the error and fall back to a default value.

```go
// ErrFailedToRetrieveGameRule is returned when the game rule value is not available.
var ErrFailedToRetrieveGameRule = errors.New("failed to retrieve GameRule value, ...")
```

Sources: [pkg/demoinfocs/game_state.go:255-308](), [pkg/demoinfocs/game_rules_interface.go:1-28](), [pkg/demoinfocs/game_state_test.go:219-270]()

---

## Internal State Structure

The `gameState` struct (the concrete implementation behind `GameState`) holds the live data that the parser binds entity updates into. Key fields:

**`gameState` fields → `GameState` method mapping**

```mermaid
graph LR
  subgraph "gameState struct (game_state.go)"
    ingameTick["ingameTick int"]
    tState["tState common.TeamState"]
    ctState["ctState common.TeamState"]
    playersByUserID["playersByUserID map[int]*Player"]
    playersByEntityID["playersByEntityID map[int]*Player"]
    grenadeProjectiles["grenadeProjectiles map[int]*GrenadeProjectile"]
    infernos["infernos map[int]*Inferno"]
    weapons["weapons map[int]*Equipment"]
    hostages["hostages map[int]*Hostage"]
    entities["entities map[int]st.Entity"]
    bomb["bomb common.Bomb"]
    totalRoundsPlayed["totalRoundsPlayed int"]
    gamePhase["gamePhase common.GamePhase"]
    isWarmupPeriod["isWarmupPeriod bool"]
    isFreezetime["isFreezetime bool"]
    isMatchStarted["isMatchStarted bool"]
    overtimeCount["overtimeCount int"]
    rules["rules gameRules"]
  end
  subgraph "GameState interface"
    IngameTick["IngameTick()"]
    Team["Team() / TeamTerrorists() / TeamCounterTerrorists()"]
    Participants_["Participants()"]
    GrenadeProjectiles_["GrenadeProjectiles()"]
    Infernos_["Infernos()"]
    Weapons_["Weapons()"]
    Hostages_["Hostages()"]
    Entities_["Entities()"]
    Bomb_["Bomb()"]
    TRP["TotalRoundsPlayed()"]
    GP["GamePhase()"]
    IWP["IsWarmupPeriod()"]
    IFP["IsFreezetimePeriod()"]
    IMS["IsMatchStarted()"]
    OC["OvertimeCount()"]
    Rules_["Rules()"]
  end
  ingameTick --> IngameTick
  tState --> Team
  ctState --> Team
  playersByUserID --> Participants_
  playersByEntityID --> Participants_
  grenadeProjectiles --> GrenadeProjectiles_
  infernos --> Infernos_
  weapons --> Weapons_
  hostages --> Hostages_
  entities --> Entities_
  bomb --> Bomb_
  totalRoundsPlayed --> TRP
  gamePhase --> GP
  isWarmupPeriod --> IWP
  isFreezetime --> IFP
  isMatchStarted --> IMS
  overtimeCount --> OC
  rules --> Rules_
```

Sources: [pkg/demoinfocs/game_state.go:19-66]()

---

## How State Is Updated

The `gameState` fields are not set directly by parser logic. Instead, `datatables.go` registers callbacks on server-class entities at parse time. When the demo stream delivers property updates, these callbacks fire and write into `gameState`.

Key binding functions in [pkg/demoinfocs/datatables.go]():

| Function | Updates |
|---|---|
| `bindTeamStates()` | `tState`, `ctState` from `CCSTeam` entities |
| `bindPlayers()` | `playersByEntityID`, `playersByUserID` from `CCSPlayerController` / `CCSPlayerPawn` |
| `bindWeapons()` | `weapons`, `grenadeProjectiles`, `infernos` |
| `bindBomb()` | `bomb` from `CC4` / `CPlantedC4` entities |
| `bindGameRules()` | `rules`, `isFreezetime`, `isWarmupPeriod`, `isMatchStarted`, `totalRoundsPlayed`, `overtimeCount`, `gamePhase` |
| `bindHostages()` | `hostages` |
| `bindBombSites()` | Internal bombsite center tracking |

For a deeper explanation of how entity binding works, see [Game State Management](#3.4).

Sources: [pkg/demoinfocs/datatables.go:19-27](), [pkg/demoinfocs/datatables.go:1055-1270]()

---

## Initialization

`newGameState()` initializes all maps and establishes the team opponent pointers:

[pkg/demoinfocs/game_state.go:225-253]()

Notable initialization details:
- `tState.Opponent` points to `&ctState` and vice versa.
- `TeamMembers` on both `TeamState` instances is wired to `gs.Participants().TeamMembers`, so team rosters stay live.
- All maps are pre-allocated as empty (non-nil).

Sources: [pkg/demoinfocs/game_state.go:225-253](), [pkg/demoinfocs/game_state_test.go:15-42]()

---

## Mock Implementations

For unit testing code that depends on `GameState`, `Participants`, or `GameRules`, the `fake` package provides `testify/mock`-based implementations:

| Mock type | File | Implements |
|---|---|---|
| `fake.GameState` | `pkg/demoinfocs/fake/game_state.go` | `demoinfocs.GameState` |
| `fake.Participants` | `pkg/demoinfocs/fake/participants.go` | `demoinfocs.Participants` |
| `fake.GameRules` | `pkg/demoinfocs/fake/game_rules.go` | `demoinfocs.GameRules` |

All three include compile-time interface conformance checks (e.g. `var _ demoinfocs.GameState = new(GameState)`).

For more detail on the testing approach with these fakes, see [Testing and Mocking](#7.2).

Sources: [pkg/demoinfocs/fake/game_state.go:1-112](), [pkg/demoinfocs/fake/participants.go:1-71](), [pkg/demoinfocs/fake/game_rules.go:1-42]()

---

# Page: Players and Teams

# Players and Teams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/demoinfocs/common/common_test.go](pkg/demoinfocs/common/common_test.go)
- [pkg/demoinfocs/common/player.go](pkg/demoinfocs/common/player.go)
- [pkg/demoinfocs/common/player_test.go](pkg/demoinfocs/common/player_test.go)
- [pkg/demoinfocs/datatables_test.go](pkg/demoinfocs/datatables_test.go)
- [pkg/demoinfocs/events/events_test.go](pkg/demoinfocs/events/events_test.go)
- [pkg/demoinfocs/fake/game_rules.go](pkg/demoinfocs/fake/game_rules.go)
- [pkg/demoinfocs/fake/game_state.go](pkg/demoinfocs/fake/game_state.go)
- [pkg/demoinfocs/fake/participants.go](pkg/demoinfocs/fake/participants.go)
- [pkg/demoinfocs/game_rules_interface.go](pkg/demoinfocs/game_rules_interface.go)
- [pkg/demoinfocs/game_state_interface.go](pkg/demoinfocs/game_state_interface.go)
- [pkg/demoinfocs/game_state_test.go](pkg/demoinfocs/game_state_test.go)
- [pkg/demoinfocs/participants_interface.go](pkg/demoinfocs/participants_interface.go)

</details>



This document covers the player and team management systems in demoinfocs-golang, including the `Player` data structure, team state tracking, and the participants management system. For information about game events related to players, see [Event System](#3.2). For details about equipment and weapons handling, see [Equipment and Weapons](#4.4).

## Player Data Structure

The core `Player` struct represents an individual player in the CS:GO/CS2 match, containing both persistent player information and dynamic game state.

### Core Player Properties

```mermaid
graph TB
    Player["Player"]
    
    subgraph "Identity"
        SteamID64["SteamID64: uint64"]
        UserID["UserID: int"]
        Name["Name: string"]
        IsBot["IsBot: bool"]
    end
    
    subgraph "Game State"
        Entity["Entity: st.Entity"]
        EntityID["EntityID: int"]
        Team["Team: Team"]
        TeamState["TeamState: *TeamState"]
        IsConnected["IsConnected: bool"]
    end
    
    subgraph "Equipment"
        Inventory["Inventory: map[int]*Equipment"]
        ActiveWeapon["ActiveWeapon()"]
        Weapons["Weapons()"]
    end
    
    subgraph "Status"
        FlashDuration["FlashDuration: float32"]
        FlashTick["FlashTick: int"]
        IsDefusing["IsDefusing: bool"]
        IsPlanting["IsPlanting: bool"]
    end
    
    Player --> Identity
    Player --> GameState
    Player --> Equipment
    Player --> Status
    
    Entity --> PlayerPawnEntity["PlayerPawnEntity()"]
```

The `Player` struct [pkg/demoinfocs/common/player.go:14-33]() contains essential player identification through `SteamID64`, `UserID`, and `Name`, along with dynamic state information. The `Entity` field provides access to the underlying Source engine entity data, while `EntityID` tracks the current entity identifier.

**Sources:** [pkg/demoinfocs/common/player.go:14-33]()

### Entity Relationship

Players in CS2 use a dual-entity system where the controller entity manages persistent data and the pawn entity handles positional and gameplay data:

```mermaid
graph LR
    Player["Player"]
    ControllerEntity["Controller Entity"]
    PawnEntity["Pawn Entity"]
    
    Player --> ControllerEntity
    ControllerEntity --> PawnEntity
    
    subgraph "Controller Properties"
        SteamInfo["Steam Information"]
        Rankings["Rank Data"]
        MoneyServices["Money Services"]
        ActionTracking["Action Tracking"]
    end
    
    subgraph "Pawn Properties"
        Position["Position/Movement"]
        Health["Health/Armor"]
        Equipment["Equipment State"]
        ViewAngles["View Direction"]
    end
    
    ControllerEntity --> SteamInfo
    ControllerEntity --> Rankings
    ControllerEntity --> MoneyServices
    ControllerEntity --> ActionTracking
    
    PawnEntity --> Position
    PawnEntity --> Health
    PawnEntity --> Equipment
    PawnEntity --> ViewAngles
```

The `PlayerPawnEntity()` method [pkg/demoinfocs/common/player.go:35-51]() retrieves the pawn entity through handle resolution, enabling access to position, health, and equipment data.

**Sources:** [pkg/demoinfocs/common/player.go:35-51]()

## Player State Information

### Health and Status

| Method | Return Type | Description |
|--------|-------------|-------------|
| `IsAlive()` | `bool` | Returns true if player health > 0 or lifeState == 0 |
| `Health()` | `int` | Current health points (0-100) |
| `Armor()` | `int` | Current armor points (0-100) |
| `HasDefuseKit()` | `bool` | Whether player has defuse kit |
| `HasHelmet()` | `bool` | Whether player has helmet armor |

The `IsAlive()` method [pkg/demoinfocs/common/player.go:83-94]() checks both health value and the pawn entity's `m_lifeState` property for accurate status determination. `HasDefuseKit()` reads `m_pItemServices.m_bHasDefuser` and `HasHelmet()` reads `m_pItemServices.m_bHasHelmet`, both from the pawn entity [pkg/demoinfocs/common/player.go:293-300]().

**Sources:** [pkg/demoinfocs/common/player.go:83-94](), [pkg/demoinfocs/common/player.go:293-300](), [pkg/demoinfocs/common/player.go:321-328]()

### Position and Movement

**Player position and movement method groups**

```mermaid
graph TB
    subgraph "Spatial"
        Position["Position(): r3.Vector"]
        ViewDirectionX["ViewDirectionX(): float32 (Yaw 0-360)"]
        ViewDirectionY["ViewDirectionY(): float32 (Pitch 270-90)"]
        IsAirborne["IsAirborne(): bool"]
    end

    subgraph "CrouchState"
        Flags["Flags(): PlayerFlags"]
        OnGround["PlayerFlags.OnGround(): bool"]
        Ducking["PlayerFlags.Ducking(): bool"]
        DuckKey["PlayerFlags.DuckingKeyPressed(): bool"]
        IsDucking["IsDucking(): bool"]
        IsDuckingInProgress["IsDuckingInProgress(): bool"]
        IsUnDuckingInProgress["IsUnDuckingInProgress(): bool"]
        IsStanding["IsStanding(): bool"]
    end

    subgraph "ZoneContext"
        IsInBombZone["IsInBombZone(): bool"]
        IsInBuyZone["IsInBuyZone(): bool"]
        IsWalking["IsWalking(): bool"]
        IsScoped["IsScoped(): bool"]
        LastPlaceName["LastPlaceName(): string"]
    end
```

`Position()` [pkg/demoinfocs/common/player.go:413-420]() returns the pawn entity's world-space position as an `r3.Vector`. The Z value is at foot level, not eye height. `ViewDirectionX()` [pkg/demoinfocs/common/player.go:393-399]() returns Yaw (0–360°); `ViewDirectionY()` [pkg/demoinfocs/common/player.go:402-408]() returns Pitch (270–90°, where 270 = -90°).

The `PlayerFlags` type [pkg/demoinfocs/common/player.go:430-464]() wraps `m_fFlags` and exposes `OnGround()`, `Ducking()`, and `DuckingKeyPressed()`. Higher-level helpers `IsDucking()`, `IsDuckingInProgress()`, `IsUnDuckingInProgress()`, and `IsStanding()` [pkg/demoinfocs/common/player.go:254-290]() combine flag values and pawn movement service properties to determine the precise crouch state:

| State | `Ducking()` | `DuckingKeyPressed()` |
|-------|-------------|----------------------|
| Fully standing | `false` | `false` |
| Ducking in progress | `false` | `true` |
| Fully ducked | `true` | `true` |
| Unducking in progress | `true` | `false` |

`Flags()` [pkg/demoinfocs/common/player.go:466-469]() retrieves the current flags from `m_fFlags` on the pawn entity.

**Sources:** [pkg/demoinfocs/common/player.go:103-107](), [pkg/demoinfocs/common/player.go:233-250](), [pkg/demoinfocs/common/player.go:254-290](), [pkg/demoinfocs/common/player.go:393-420](), [pkg/demoinfocs/common/player.go:430-469]()

### Flash and Visual Effects

The flash tracking system manages blindness effects from flashbang grenades:

**Flash state and timing methods**

```mermaid
graph LR
    FlashDuration["FlashDuration: float32"]
    FlashTick["FlashTick: int"]
    IsBlinded["IsBlinded(): bool"]
    FlashDurationTime["FlashDurationTime(): time.Duration"]
    FlashDurationTimeRemaining["FlashDurationTimeRemaining(): time.Duration"]
    TickRate["demoInfoProvider.TickRate()"]
    IngameTick["demoInfoProvider.IngameTick()"]

    FlashDuration --> FlashDurationTimeRemaining
    FlashTick --> FlashDurationTimeRemaining
    TickRate --> FlashDurationTimeRemaining
    IngameTick --> FlashDurationTimeRemaining
    FlashDurationTimeRemaining --> IsBlinded
    FlashDuration --> FlashDurationTime
```

`FlashDurationTimeRemaining()` [pkg/demoinfocs/common/player.go:125-140]() calculates remaining blindness by subtracting elapsed time (derived from `IngameTick - FlashTick` and tick rate) from `FlashDuration`. `IsBlinded()` [pkg/demoinfocs/common/player.go:97-99]() returns `true` when the remaining duration is positive. `FlashDurationTime()` [pkg/demoinfocs/common/player.go:111-117]() returns the total (not remaining) flash duration, or 0 if the player is not currently blinded.

**Sources:** [pkg/demoinfocs/common/player.go:97-140]()

## Player Equipment and Weapons

### Inventory Management

The inventory system tracks all player equipment through a map structure:

| Property/Method | Type | Description |
|----------------|------|-------------|
| `Inventory` | `map[int]*Equipment` | All carried weapons/equipment |
| `ActiveWeapon()` | `*Equipment` | Currently equipped weapon |
| `Weapons()` | `[]*Equipment` | Slice of all weapons |
| `ActiveWeaponID()` | `int` | Entity ID of active weapon |

`Weapons()` [pkg/demoinfocs/common/player.go:173-181]() converts the `Inventory` map to a slice for easier iteration. `ActiveWeapon()` [pkg/demoinfocs/common/player.go:167-170]() resolves the currently held weapon by reading `m_pWeaponServices.m_hActiveWeapon` from the pawn entity and looking up the resulting entity ID. `FlashbangCount()` [pkg/demoinfocs/common/player.go:184-196]() reads the flashbang ammo counter from `m_pWeaponServices.m_iAmmo.0014` on the pawn entity.

**Sources:** [pkg/demoinfocs/common/player.go:158-196]()

### Equipment Values

Equipment value tracking provides economic information:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `EquipmentValueCurrent()` | `int` | Current inventory value |
| `EquipmentValueRoundStart()` | `int` | Value at round start |
| `EquipmentValueFreezeTimeEnd()` | `int` | Value after buy period |

**Sources:** [pkg/demoinfocs/common/player.go:366-390]()

## Player Statistics and Scoreboard

### Performance Metrics

**Scoreboard & combat** (read from `m_pActionTrackingServices` on the controller entity):

| Method | Return | Entity Property |
|--------|--------|----------------|
| `Kills()` | `int` | `m_pActionTrackingServices.m_iKills` |
| `Deaths()` | `int` | `m_pActionTrackingServices.m_iDeaths` |
| `Assists()` | `int` | `m_pActionTrackingServices.m_iAssists` |
| `MVPs()` | `int` | `m_iMVPs` |
| `Score()` | `int` | `m_iScore` |
| `TotalDamage()` | `int` | `m_pActionTrackingServices.m_iDamage` |
| `UtilityDamage()` | `int` | `m_pActionTrackingServices.m_iUtilityDamage` |

**Economic** (read from `m_pInGameMoneyServices` on the controller entity):

| Method | Return | Entity Property |
|--------|--------|----------------|
| `Money()` | `int` | `m_pInGameMoneyServices.m_iAccount` |
| `MoneySpentTotal()` | `int` | `m_pInGameMoneyServices.m_iTotalCashSpent` |
| `MoneySpentThisRound()` | `int` | `m_pInGameMoneyServices.m_iCashSpentThisRound` |

**Ranking** (read from the controller entity):

| Method | Return | Notes |
|--------|--------|-------|
| `RankType()` | `int` | CS:GO: 6=Competitive, 7=Wingman, 10=DZ; CS2: 11=Premier, 12=Competitive; -1=unavailable |
| `Rank()` | `int` | CS:GO: 0–18 (18=Global Elite); CS2: numeric rank value |
| `CompetitiveWins()` | `int` | Wins recorded for current `RankType` |

**Sources:** [pkg/demoinfocs/common/player.go:344-358](), [pkg/demoinfocs/common/player.go:361-363](), [pkg/demoinfocs/common/player.go:512-519](), [pkg/demoinfocs/common/player.go:538-591]()

### Player Identification

The system supports multiple Steam ID formats:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `SteamID64` | `uint64` | 64-bit Steam ID (primary field on struct) |
| `SteamID32()` | `uint32` | Converts `SteamID64` to 32-bit representation |
| `ClanTag()` | `string` | Clan tag string from `m_szClan` on controller entity |
| `CrosshairCode()` | `string` | Crosshair code from `m_szCrosshairCodes`; empty string if not set |
| `ColorOrErr()` | `(Color, error)` | Minimap color from `m_iCompTeammateColor`; returns `ErrDataNotAvailable` if entity is nil |
| `Ping()` | `int` | Latency from `m_iPing` on controller entity |

**Sources:** [pkg/demoinfocs/common/player.go:78-80](), [pkg/demoinfocs/common/player.go:476-535]()

## Additional Player State Methods

### Bot Control

`IsBot` (a direct struct field) indicates the player entity represents a bot. `IsControllingBot()` [pkg/demoinfocs/common/player.go:304-306]() checks the `m_bControllingBot` property on the controller entity to detect when a human player is actively controlling a bot. `ControlledBot()` [pkg/demoinfocs/common/player.go:310-318]() resolves the `m_hOriginalControllerOfCurrentPawn` handle and returns the bot's `Player` instance, or `nil` if not controlling one.

### Spotting

| Method | Description |
|--------|-------------|
| `IsSpottedBy(other *Player)` | `true` if this player has been spotted by `other`, via `m_bSpottedByMask` |
| `HasSpotted(other *Player)` | `true` if this player has spotted `other`; calls `other.IsSpottedBy(p)` |

The `m_bSpottedByMask` is a bitmask on the pawn entity indexed by client slot [pkg/demoinfocs/common/player.go:201-230](). This is **not** line-of-sight; it is a server-side spot flag. The `Participants` interface also exposes `SpottersOf(spotted)` and `SpottedBy(spotter)` for aggregate spotting queries [pkg/demoinfocs/participants_interface.go:51-57]().

### Button State

`ButtonsPressedState uint64` is a bitmask field on the `Player` struct recording currently pressed in-game action buttons. `IsPressingButton(buttonBitMask ButtonBitMask)` [pkg/demoinfocs/common/player.go:577-581]() checks a specific action flag (e.g., move forward, attack, jump) against this bitmask. Note that "button" refers to in-game actions, not physical keyboard/mouse keys.

### Viewmodel

| Method | Return | Notes |
|--------|--------|-------|
| `ViewmodelOffset()` | `r3.Vector` | X/Y/Z offsets from `m_flViewmodelOffset*` on pawn entity; returns zero vector in CS:GO |
| `ViewmodelFOV()` | `float32` | From `m_flViewmodelFOV` on pawn entity; returns 0 in CS:GO |

**Sources:** [pkg/demoinfocs/common/player.go:487-509]()

### Miscellaneous State

| Method / Field | Type | Notes |
|----------------|------|-------|
| `IsGrabbingHostage()` | `bool` | `m_bIsGrabbingHostage` on pawn entity |
| `FlashbangCount()` | `uint64` | Flashbang ammo from `m_pWeaponServices.m_iAmmo.0014` |
| `LastPlaceName()` | `string` | Named map area from `m_szLastPlaceName` on pawn entity |
| `IsUnknown` | `bool` | Field — marks broken/unresolvable player entries |
| `IsReloading` | `bool` | Field — set by the parser when a reload event is active |

**Sources:** [pkg/demoinfocs/common/player.go:184-196](), [pkg/demoinfocs/common/player.go:593-601](), [pkg/demoinfocs/common/player.go:14-34]()

## Team Management

### TeamState Structure

The `TeamState` provides aggregated team information and manages team-level statistics:

```mermaid
graph TB
    TeamState["TeamState"]
    
    subgraph "Team Identity"
        Team["Team(): Team"]
        Opponent["Opponent: *TeamState"]
    end
    
    subgraph "Team Members"
        Members["Members(): []*Player"]
        MemberProvider["memberProvider: func(Team) []*Player"]
    end
    
    subgraph "Team Economics"
        CurrentEquipmentValue["CurrentEquipmentValue(): int"]
        RoundStartEquipmentValue["RoundStartEquipmentValue(): int"]
        FreezeTimeEndEquipmentValue["FreezeTimeEndEquipmentValue(): int"]
        MoneySpentThisRound["MoneySpentThisRound(): int"]
        MoneySpentTotal["MoneySpentTotal(): int"]
    end
    
    TeamState --> Identity
    TeamState --> Members
    TeamState --> Economics
    
    Members --> MemberProvider
```

The `TeamState` aggregates individual player values to provide team-level statistics. Each team maintains a reference to its opponent team via the `Opponent *TeamState` field, set up when the game state is initialized [pkg/demoinfocs/game_state_test.go:37-42]().

**Sources:** [pkg/demoinfocs/common/player.go:25-26](), [pkg/demoinfocs/common/common_test.go:34-106]()

### Team Identification

Teams are identified using the `Team` enumeration:

| Team Constant | Description |
|---------------|-------------|
| `TeamUnassigned` | Unassigned players |
| `TeamSpectators` | Spectating players |
| `TeamTerrorists` | Terrorist team |
| `TeamCounterTerrorists` | Counter-Terrorist team |

**Sources:** [pkg/demoinfocs/game_state_test.go:88-96]()

## Participants Management System

### Participants Interface

The participants system provides multiple views of the player collection:

```mermaid
graph TB
    Participants["Participants Interface"]
    
    subgraph "Player Collections"
        All["All(): []*Player"]
        Connected["Connected(): []*Player"]
        Playing["Playing(): []*Player"]
        TeamMembers["TeamMembers(Team): []*Player"]
    end
    
    subgraph "Player Lookup"
        ByEntityID["ByEntityID(): map[int]*Player"]
        ByUserID["ByUserID(): map[int]*Player"]
        AllByUserID["AllByUserID(): map[int]*Player"]
        FindByHandle64["FindByHandle64(uint64): *Player"]
    end
    
    subgraph "Filtering Logic"
        ConnectedFilter["Filter: IsConnected && Entity != nil"]
        PlayingFilter["Filter: Team ∈ {Terrorists, CounterTerrorists}"]
        TeamFilter["Filter: Team == specified"]
    end
    
    Participants --> Collections
    Participants --> Lookup
    
    Connected --> ConnectedFilter
    Playing --> PlayingFilter
    TeamMembers --> TeamFilter
```

`Playing()` filters to only include players on `TeamTerrorists` or `TeamCounterTerrorists`, excluding spectators and unassigned. `Connected()` requires both `IsConnected == true` and a non-nil `Entity`.

**Sources:** [pkg/demoinfocs/participants_interface.go:14-58](), [pkg/demoinfocs/game_state_test.go:87-201]()

### Handle Resolution

Player lookup by handle uses entity handle masking to resolve entity references:

```mermaid
graph LR
    Handle["Entity Handle"]
    Mask["EntityHandleIndexMask"]
    EntityID["Entity ID"]
    Player["Player"]
    
    Handle --> Mask
    Mask --> EntityID
    EntityID --> Player
    
    InvalidHandle["Invalid Handle Check"]
    Handle --> InvalidHandle
    InvalidHandle --> NullResult["nil"]
```

`FindByHandle64()` [pkg/demoinfocs/participants_interface.go:45-49]() masks the handle with `EntityHandleIndexMaskSource2` and returns `nil` for the invalid handle constant. `FindByPawnHandle()` [pkg/demoinfocs/participants_interface.go:40-44]() is the Source 2 variant that looks up by pawn entity handle rather than controller entity handle.

**Sources:** [pkg/demoinfocs/participants_interface.go:40-49](), [pkg/demoinfocs/game_state_test.go:140-167]()

### Player State Filtering

The participants system distinguishes between different player states:

| Method | Filter Criteria | Purpose |
|--------|-----------------|---------|
| `All()` | None | All registered players |
| `Connected()` | `IsConnected && Entity != nil` | Active connections only |
| `ByUserID()` | `IsConnected` | Connected players by ID |
| `AllByUserID()` | None | All players including disconnected |

**Sources:** [pkg/demoinfocs/game_state_test.go:169-201]()

---

# Page: Equipment and Weapons

# Equipment and Weapons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/demoinfocs/common/common.go](pkg/demoinfocs/common/common.go)
- [pkg/demoinfocs/common/equipment.go](pkg/demoinfocs/common/equipment.go)
- [pkg/demoinfocs/common/equipment_test.go](pkg/demoinfocs/common/equipment_test.go)
- [pkg/demoinfocs/common/inferno.go](pkg/demoinfocs/common/inferno.go)
- [pkg/demoinfocs/common/inferno_test.go](pkg/demoinfocs/common/inferno_test.go)

</details>



This page documents the equipment and weapons system in demoinfocs-golang, covering weapon classification, equipment instances, inventory management, and weapon-specific properties. For information about players who carry equipment, see [Players and Teams](#4.3). For information about grenade projectiles and fire effects, see [Game Objects](#4.5).

## Equipment Type System

The library uses a hierarchical classification system for all equipment and weapons in CS:GO/CS2. Equipment is categorized into types and broader classes.

### Equipment Classification Hierarchy

```mermaid
graph TD
    EquipmentType["EquipmentType (int)"]
    EquipmentClass["EquipmentClass (int)"]
    
    EquipmentType --> EquipmentClass
    
    subgraph "Classes"
        EqClassPistols["EqClassPistols (1)"]
        EqClassSMG["EqClassSMG (2)"]
        EqClassHeavy["EqClassHeavy (3)"]
        EqClassRifle["EqClassRifle (4)"]
        EqClassEquipment["EqClassEquipment (5)"]
        EqClassGrenade["EqClassGrenade (6)"]
    end
    
    subgraph "Example Types"
        EqP2000["EqP2000 (1)"]
        EqAK47["EqAK47 (303)"]
        EqFlash["EqFlash (504)"]
        EqKevlar["EqKevlar (402)"]
    end
    
    EqP2000 --> EqClassPistols
    EqAK47 --> EqClassRifle
    EqFlash --> EqClassGrenade
    EqKevlar --> EqClassEquipment
```

The class is mathematically derived from the type using the formula `(EquipmentType + 99) / 100 = EquipmentClass`, as implemented in [pkg/demoinfocs/common/equipment.go:32-36]().

**Sources:** [pkg/demoinfocs/common/equipment.go:11-36]()

### Equipment Type Constants

Equipment types are organized by class ranges:

| Class | Range | Examples |
|-------|-------|----------|
| **Pistols** | 1-99 | `EqP2000`, `EqGlock`, `EqDeagle`, `EqUSP` |
| **SMGs** | 101-199 | `EqMP7`, `EqUMP`, `EqP90`, `EqBizon` |
| **Heavy** | 201-299 | `EqNova`, `EqXM1014`, `EqM249`, `EqNegev` |
| **Rifles** | 301-399 | `EqAK47`, `EqM4A4`, `EqAWP`, `EqScout` |
| **Equipment** | 401-499 | `EqKevlar`, `EqHelmet`, `EqDefuseKit`, `EqKnife` |
| **Grenades** | 501-599 | `EqHE`, `EqFlash`, `EqSmoke`, `EqMolotov` |

**Sources:** [pkg/demoinfocs/common/equipment.go:44-129]()

## Equipment Instance Management

Individual equipment instances are represented by the `Equipment` struct, which contains both type information and runtime state.

### Equipment Structure

```mermaid
graph LR
    Equipment["Equipment"]
    EquipmentType["EquipmentType"]
    Entity["st.Entity"]
    Player["Player"]
    ULID["ulid.ULID"]
    
    Equipment --> EquipmentType
    Equipment --> Entity
    Equipment --> Player
    Equipment --> ULID
    
    subgraph "Equipment Fields"
        Type["Type: EquipmentType"]
        EntityField["Entity: st.Entity"]
        Owner["Owner: *Player"]
        OriginalString["OriginalString: string"]
        UniqueID2["uniqueID2: ulid.ULID"]
    end
    
    Equipment --> Type
    Equipment --> EntityField
    Equipment --> Owner
    Equipment --> OriginalString
    Equipment --> UniqueID2
```

The `Equipment` struct provides methods for accessing type info and runtime weapon-specific properties:

| Method | Purpose | Return Type | Notes |
|--------|---------|-------------|-------|
| `String()` | Human-readable weapon name | `string` | Delegates to `EquipmentType.String()` |
| `Class()` | Equipment class (pistol, smg, etc.) | `EquipmentClass` | Delegates to `EquipmentType.Class()` |
| `UniqueID2()` | Unique identifier | `ulid.ULID` | Stable across entity reuse |
| `AmmoInMagazine()` | Current ammo in magazine | `int` | Returns 1 for grenades/equipment; `-1` if property missing |
| `AmmoReserve()` | Reserve ammo for reloading | `int` | Uses `m_pReserveAmmo.0000` or `m_iPrimaryReserveAmmoCount` |
| `AmmoType()` | Primary ammo type index | `int` | Source 1 demos only; always `0` in Source 2 |
| `ZoomLevel()` | Scope zoom level | `ZoomLevel` | Only meaningful for scoped weapons |
| `Silenced()` | Whether silencer is attached | `bool` | Reads `m_bSilencerOn` property |
| `RecoilIndex()` | Current recoil index | `float32` | Reads `m_flRecoilIndex` property |

The `Equipment.OriginalString` field holds the raw model string (e.g. `models/weapons/w_rif_m4a1_s.mdl`). It is populated for Source 1 demos only and is always empty in Source 2; use `Equipment.Type` to identify the weapon in Source 2.

**Sources:** [pkg/demoinfocs/common/equipment.go:311-447]()

## Weapon-Specific Properties

### Ammunition Management

```mermaid
graph TD
    AmmoQuery["Ammo Query"]
    
    AmmoQuery --> IsGrenade{"Equipment Class == Grenade?"}
    AmmoQuery --> IsEquipment{"Equipment Class == Equipment?"}
    AmmoQuery --> HasEntity{"Entity != nil?"}
    
    IsGrenade -->|Yes| ReturnOne["Return 1"]
    IsEquipment -->|Yes| ReturnOne
    
    HasEntity -->|No| ReturnZero["Return 0"]
    HasEntity -->|Yes| CheckProperty["Check m_iClip1 Property"]
    
    CheckProperty --> PropertyFound{"Property Found?"}
    PropertyFound -->|Yes| SubtractOne["Return value - 1"]
    PropertyFound -->|No| ReturnMinusOne["Return -1"]
```

The ammunition system handles different equipment types differently:
- **Grenades and Equipment**: Always return 1 for `AmmoInMagazine()`
- **Weapons**: Read from `m_iClip1` property and subtract 1 (the property is always 1 more than actual bullets)
- **Reserve Ammo**: Uses `m_pReserveAmmo.0000` or `m_iPrimaryReserveAmmoCount` properties

**Sources:** [pkg/demoinfocs/common/equipment.go:345-416]()

### Zoom and Attachment States

The library tracks weapon attachment states:

```mermaid
graph LR
    ZoomStates["ZoomLevel Constants"]
    
    ZoomStates --> ZoomNone["ZoomNone (0)"]
    ZoomStates --> ZoomHalf["ZoomHalf (1)"]
    ZoomStates --> ZoomFull["ZoomFull (2)"]
    
    SilencerState["Silencer State"]
    SilencerState --> SilencedOn["m_bSilencerOn == true"]
    SilencerState --> SilencedOff["m_bSilencerOn == false"]
```

**Sources:** [pkg/demoinfocs/common/equipment.go:301-309](), [pkg/demoinfocs/common/equipment.go:380-440]()

## Equipment Mapping and Identification

### String to Equipment Type Mapping

```mermaid
graph TD
    InputString["Input String"]
    
    InputString --> StripPrefix["Strip 'weapon_' prefix"]
    StripPrefix --> CheckKnife{"Contains 'knife' or 'bayonet'?"}
    
    CheckKnife -->|Yes| ReturnKnife["Return EqKnife"]
    CheckKnife -->|No| CheckSpecial["Check Special Cases"]
    
    CheckSpecial --> M4A1Check{"Starts with 'm4a1_silencer'?"}
    CheckSpecial --> VestHelmCheck{"Starts with 'vesthelm'?"}
    CheckSpecial --> MapLookup["Map Lookup in eqNameToWeapon"]
    
    M4A1Check -->|Yes| ReturnM4A1["Return EqM4A1"]
    VestHelmCheck -->|Yes| ReturnHelmet["Return EqHelmet"]
    
    MapLookup --> FoundMatch{"Match Found?"}
    FoundMatch -->|Yes| ReturnMatch["Return Mapped Type"]
    FoundMatch -->|No| ReturnUnknown["Return EqUnknown"]
```

The `MapEquipment()` function handles weapon name variations and prefixes, including special cases for knives and alternative weapon names.

**Sources:** [pkg/demoinfocs/common/equipment.go:274-299]()

### Equipment Index Mapping

`EquipmentIndexMapping` maps game item definition indices (from `scripts/items/items_game.txt`) to `EquipmentType` values. It is used when resolving weapons from entity data in Source 2 demos.

| Index Range | Contents |
|-------------|----------|
| 1–10 | Pistols (`EqDeagle`, `EqDualBerettas`, `EqFiveSeven`, `EqGlock`) |
| 7–40 | Rifles, SMGs, shotguns, snipers, and special items |
| 41–49 | Grenades (`EqFlash`, `EqHE`, `EqSmoke`, `EqMolotov`, `EqDecoy`, `EqIncendiary`, `EqBomb`) |
| 50–57 | Equipment items (`EqKevlar`, `EqHelmet`, `EqHeavyAssaultSuit`, `EqNightVision`, `EqDefuseKit`) |
| 59–85 | Extra weapons and special items (`EqM4A1`, `EqUSP`, `EqCZ`, `EqRevolver`, `EqSnowball`, `EqBumpMine`) |
| 500–526 | All knife variants (all map to `EqKnife`) |

Selected notable entries:

| Index | Game Name | `EquipmentType` |
|-------|-----------|-----------------|
| `7` | `weapon_ak47` | `EqAK47` |
| `9` | `weapon_awp` | `EqAWP` |
| `16` | `weapon_m4a1` | `EqM4A4` |
| `43` | `weapon_flashbang` | `EqFlash` |
| `49` | `weapon_c4` | `EqBomb` |
| `60` | `weapon_m4a1_silencer` | `EqM4A1` |
| `61` | `weapon_usp_silencer` | `EqUSP` |
| `500` | `weapon_bayonet` | `EqKnife` |

**Sources:** [pkg/demoinfocs/common/equipment.go:466-556]()

### Alternative Equipment System

```mermaid
graph LR
    DefaultWeapons["Default Weapons"]
    AlternativeWeapons["Alternative Weapons"]
    
    DefaultWeapons --> EqP2000["EqP2000"]
    DefaultWeapons --> EqP250["EqP250"]
    DefaultWeapons --> EqFiveSeven["EqFiveSeven"]
    DefaultWeapons --> EqTec9["EqTec9"]
    DefaultWeapons --> EqDeagle["EqDeagle"]
    DefaultWeapons --> EqMP7["EqMP7"]
    DefaultWeapons --> EqM4A4["EqM4A4"]
    
    EqP2000 --> EqUSP["EqUSP"]
    EqP250 --> EqCZ["EqCZ"]
    EqFiveSeven --> EqCZ
    EqTec9 --> EqCZ
    EqDeagle --> EqRevolver["EqRevolver"]
    EqMP7 --> EqMP5["EqMP5"]
    EqM4A4 --> EqM4A1["EqM4A1"]
    
    EqUSP --> AlternativeWeapons
    EqCZ --> AlternativeWeapons
    EqRevolver --> AlternativeWeapons
    EqMP5 --> AlternativeWeapons
    EqM4A1 --> AlternativeWeapons
```

The `EquipmentAlternative()` function provides mapping from default weapons to their alternative variants.

**Sources:** [pkg/demoinfocs/common/equipment.go:449-464]()

## Related Game Objects

### Grenade Projectiles

```mermaid
graph TD
    Equipment["Equipment (Grenade)"]
    GrenadeProjectile["GrenadeProjectile"]
    
    Equipment --> Thrown["Thrown by Player"]
    Thrown --> GrenadeProjectile
    
    GrenadeProjectile --> Entity["Entity: st.Entity"]
    GrenadeProjectile --> WeaponInstance["WeaponInstance: *Equipment"]
    GrenadeProjectile --> Thrower["Thrower: *Player"]
    GrenadeProjectile --> Trajectory["Trajectory: []TrajectoryEntry"]
    GrenadeProjectile --> UniqueID["uniqueID: int64"]
```

`GrenadeProjectile` tracks grenades between being thrown and detonating, maintaining trajectory information and entity references.

**Sources:** [pkg/demoinfocs/common/common.go:27-63]()

### Fire Effects (Inferno)

When incendiary grenades or molotovs detonate, they create `Inferno` objects that track fire spread:

```mermaid
graph LR
    MolotovGrenade["Molotov/Incendiary"]
    Inferno["Inferno"]
    Fires["Individual Fires"]
    
    MolotovGrenade --> Detonates["Detonates"]
    Detonates --> Inferno
    
    Inferno --> Entity["Entity: st.Entity"]
    Inferno --> Thrower["thrower: *Player"]
    Inferno --> UniqueID["uniqueID: int64"]
    Inferno --> FiresMethod["Fires() method"]
    
    FiresMethod --> Fires
    Fires --> ActiveFires["Active Fires"]
    Fires --> ExtinguishedFires["Extinguished Fires"]
```

**Sources:** [pkg/demoinfocs/common/inferno.go:15-90]()

### Bomb Equipment

The C4 bomb is tracked as both an `Equipment` item and a special `Bomb` object:

```mermaid
graph LR
    BombEquipment["Equipment (EqBomb)"]
    BombObject["Bomb Object"]
    
    BombEquipment --> Carried["Carried by Player"]
    BombEquipment --> Dropped["Dropped/Planted"]
    
    Carried --> BombObject
    Dropped --> BombObject
    
    BombObject --> Carrier["Carrier: *Player"]
    BombObject --> LastOnGroundPosition["LastOnGroundPosition: r3.Vector"]
    BombObject --> PositionMethod["Position() method"]
```

**Sources:** [pkg/demoinfocs/common/common.go:65-82]()

---

# Page: Game Objects

# Game Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/demoinfocs/common/common.go](pkg/demoinfocs/common/common.go)
- [pkg/demoinfocs/common/equipment.go](pkg/demoinfocs/common/equipment.go)
- [pkg/demoinfocs/common/equipment_test.go](pkg/demoinfocs/common/equipment_test.go)
- [pkg/demoinfocs/common/inferno.go](pkg/demoinfocs/common/inferno.go)
- [pkg/demoinfocs/common/inferno_test.go](pkg/demoinfocs/common/inferno_test.go)
- [pkg/demoinfocs/datatables.go](pkg/demoinfocs/datatables.go)
- [pkg/demoinfocs/events/events.go](pkg/demoinfocs/events/events.go)
- [pkg/demoinfocs/game_events.go](pkg/demoinfocs/game_events.go)
- [pkg/demoinfocs/game_events_test.go](pkg/demoinfocs/game_events_test.go)
- [pkg/demoinfocs/game_state.go](pkg/demoinfocs/game_state.go)
- [test/default.golden](test/default.golden)

</details>



## Overview

This page covers in-game objects tracked by the parser: **grenade projectiles**, **infernos (fire)**, **the bomb**, and **hostages**. These represent dynamic, transient entities that exist during gameplay.

For player and team data, see page 4.3. For weapon/equipment data, see page 4.4. For general game state access, see page 4.2.

All game objects are accessed through the `GameState` interface:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `GrenadeProjectiles()` | `map[int]*common.GrenadeProjectile` | Active grenade projectiles keyed by entity ID |
| `Infernos()` | `map[int]*common.Inferno` | Active infernos keyed by entity ID |
| `Bomb()` | `*common.Bomb` | Single bomb instance |
| `Hostages()` | `[]*common.Hostage` | All current hostages |

Sources: [pkg/demoinfocs/game_state.go:143-179]()

---

## GrenadeProjectile

`GrenadeProjectile` represents a grenade that has been thrown and is actively in flight or has deployed but not yet expired (e.g., active smokes or decoys). This is distinct from grenade equipment in a player's inventory.

### Purpose and Scope

Grenade projectiles track:
- Physical location and movement of thrown grenades
- Complete trajectory from throw to detonation
- Thrower and owner identification
- Weapon type and instance

They exist from the moment a grenade is thrown until it detonates or expires.

**Sources:** [pkg/demoinfocs/common/common.go:27-63]()

### Key Properties

```go
type GrenadeProjectile struct {
    Entity         st.Entity
    WeaponInstance *Equipment
    Thrower        *Player
    Owner          *Player
    Trajectory     []TrajectoryEntry
    uniqueID       int64
}
```

| Property | Type | Description |
|----------|------|-------------|
| `Entity` | `st.Entity` | Underlying Source 2 entity providing position and velocity |
| `WeaponInstance` | `*Equipment` | Reference to the specific grenade equipment instance |
| `Thrower` | `*Player` | Player who threw the grenade (remains unchanged if picked up) |
| `Owner` | `*Player` | Current owner of the grenade (same as Thrower in practice) |
| `Trajectory` | `[]TrajectoryEntry` | Complete path with tick, position, frame, and time data |
| `uniqueID` | `int64` | Internal unique identifier to distinguish grenades |

**Sources:** [pkg/demoinfocs/common/common.go:27-39]()

### Methods

```go
func (g *GrenadeProjectile) Position() r3.Vector
func (g *GrenadeProjectile) Velocity() r3.Vector
func (g *GrenadeProjectile) UniqueID() int64
```

- **Position()**: Returns current position in world coordinates via entity position
- **Velocity()**: Retrieves velocity vector from `m_vecVelocity` property
- **UniqueID()**: Returns unique identifier for distinguishing grenades across entity ID reuse

**Sources:** [pkg/demoinfocs/common/common.go:41-56]()

### Grenade Projectile Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: "Player throws grenade"
    Created --> Bouncing: "Projectile entity spawned"
    Bouncing --> Bouncing: "GrenadeProjectileBounce event"
    Bouncing --> Detonated: "Grenade explodes/expires"
    Detonated --> [*]: "GrenadeProjectileDestroy event"
    
    note right of Created
        bindGrenadeProjectiles() called
        Trajectory initialized
        WeaponFire event dispatched
        GrenadeProjectileThrow event
    end note
    
    note right of Bouncing
        m_nBounces property updates
        Trajectory entries added
    end note
    
    note right of Detonated
        Removed from GameState
        Final trajectory entry added
    end note
```

**Sources:** [pkg/demoinfocs/datatables.go:659-797](), [pkg/demoinfocs/game_events.go:251-270]()

### TrajectoryEntry

Each `TrajectoryEntry` in `GrenadeProjectile.Trajectory` captures the grenade's state at a specific moment:

| Field | Type | Description |
|-------|------|-------------|
| `Tick` | `int` | In-game tick number |
| `Position` | `r3.Vector` | 3D world coordinates |
| `FrameID` | `int` | Demo frame ID |
| `Time` | `time.Duration` | Time since demo start |

Trajectory entries are appended:
1. When the projectile entity creation finishes (`OnCreateFinished`)
2. On each bounce (`m_nBounces` property update)
3. When the projectile entity is destroyed (`OnDestroy`)

This means `GrenadeProjectile.Trajectory` will have at minimum two entries: one for creation and one for destruction. The `GrenadeProjectileDestroy` event is the appropriate place to consume the full trajectory.

Sources: [pkg/demoinfocs/common/common.go:182-188](), [pkg/demoinfocs/datatables.go:720-726](), [pkg/demoinfocs/datatables.go:739-746](), [pkg/demoinfocs/datatables.go:801-808]()

### Accessing Grenade Projectiles

```go
// Get all active grenade projectiles
projectiles := parser.GameState().GrenadeProjectiles() // map[int]*common.GrenadeProjectile

// Iterate through active grenades
for entityID, proj := range projectiles {
    fmt.Printf("Grenade %d at position %v\n", proj.UniqueID(), proj.Position())
}
```

Only grenades currently in flight or active (smokes, decoys) are included. Once detonated, they are removed from this map.

**Sources:** [pkg/demoinfocs/game_state.go:152-158](), [pkg/demoinfocs/datatables.go:800-825]()

---

## Inferno

`Inferno` represents the area of fire created by incendiary grenades and Molotov cocktails. It tracks individual fire entities within the burning area and provides geometric calculations for the fire's coverage.

### Purpose and Scope

Infernos track:
- Individual fire points within the burning area
- Active and extinguished fires
- Thrower identification
- Geometric coverage (2D/3D convex hulls)

They exist from the moment fire starts until all flames are extinguished.

**Sources:** [pkg/demoinfocs/common/inferno.go:15-26]()

### Key Types

The inferno is represented by three related types:

| Type | Location | Description |
|------|----------|-------------|
| `Inferno` | `pkg/demoinfocs/common/inferno.go` | Top-level object, holds entity ref and thrower |
| `Fire` | `pkg/demoinfocs/common/inferno.go` | Single fire point with position and burn state |
| `Fires` | `pkg/demoinfocs/common/inferno.go` | Collection of `Fire` values with utility methods |

```
Inferno
├── Entity       (st.Entity)   — raw game entity
├── uniqueID     (int64)       — stable ID across entity reuse
├── thrower      (*Player)     — player who threw the grenade
└── Fires()      → Fires
       ├── Active()            → Fires (only IsBurning == true)
       ├── List()              → []Fire
       ├── ConvexHull2D()      → []r2.Point
       └── ConvexHull3D()      → quickhull.ConvexHull
```

Sources: [pkg/demoinfocs/common/inferno.go:15-39]()

### Inferno Methods

```go
func (inf *Inferno) UniqueID() int64
func (inf *Inferno) Thrower() *Player
func (inf *Inferno) Fires() Fires
```

- **UniqueID()**: Returns unique identifier for the inferno
- **Thrower()**: Returns player who threw the fire grenade (may be nil)
- **Fires()**: Returns collection of all fire points (active and extinguished)

**Sources:** [pkg/demoinfocs/common/inferno.go:41-90]()

### Fires Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `Active()` | `Fires` | Only fires where `IsBurning == true` |
| `List()` | `[]Fire` | Raw slice of all `Fire` values |
| `ConvexHull2D()` | `[]r2.Point` | Clockwise-sorted 2D convex hull; useful for map overlay rendering |
| `ConvexHull3D()` | `quickhull.ConvexHull` | 3D convex hull of fire volume |

`ConvexHull2D()` projects all fire positions to Z=0, computes the convex hull twice (to eliminate interior points), then sorts the resulting vertices clockwise around their centroid.

Sources: [pkg/demoinfocs/common/inferno.go:92-202]()

### Fire Data Structure

```mermaid
graph TB
    Inferno["Inferno"]
    FiresCollection["Fires (collection)"]
    Fire1["Fire 1<br/>Position: (x,y,z)<br/>IsBurning: true"]
    Fire2["Fire 2<br/>Position: (x,y,z)<br/>IsBurning: true"]
    Fire3["Fire 3<br/>Position: (x,y,z)<br/>IsBurning: false"]
    Entity["st.Entity<br/>m_fireCount<br/>m_bFireIsBurning.####<br/>m_firePositions.####"]
    
    Inferno --> FiresCollection
    Inferno --> Entity
    FiresCollection --> Fire1
    FiresCollection --> Fire2
    FiresCollection --> Fire3
    
    Entity -.->|"Property bindings"| Fire1
    Entity -.->|"Property bindings"| Fire2
    Entity -.->|"Property bindings"| Fire3
```

**Sources:** [pkg/demoinfocs/common/inferno.go:60-90]()

### Inferno Lifecycle

Infernos are created when `CInferno` entities spawn and removed when the entity is destroyed:

1. **Creation**: `bindNewInferno()` is called when `CInferno` entity is created
2. **Start Event**: `InfernoStart` event is dispatched after entity creation finishes
3. **Active Period**: Fires burn and gradually extinguish
4. **Destruction**: `InfernoExpired` event is dispatched when entity is destroyed
5. **Cleanup**: Removed from `GameState.infernos` and player's thrown grenades

**Sources:** [pkg/demoinfocs/datatables.go:998-1040](), [pkg/demoinfocs/game_events.go:566-576]()

### Convex Hull Calculation

The 2D convex hull is useful for drawing fire areas on overhead maps:

```go
inferno := parser.GameState().Infernos()[entityID]
activeFires := inferno.Fires().Active()
hull := activeFires.ConvexHull2D() // []r2.Point, sorted clockwise

// Draw polygon on map using hull points
```

The algorithm:
1. Projects all fire positions to Z=0 plane
2. Computes 3D convex hull (eliminates interior points)
3. Projects result to 2D and computes convex hull again
4. Sorts points clockwise around center

**Sources:** [pkg/demoinfocs/common/inferno.go:112-187]()

### Accessing Infernos

```go
// Get all active infernos
infernos := parser.GameState().Infernos() // map[int]*common.Inferno

// Example: Calculate total fire coverage
for _, inf := range infernos {
    activeFires := inf.Fires().Active()
    fmt.Printf("Inferno %d has %d active fires\n", 
        inf.UniqueID(), len(activeFires.List()))
}
```

**Sources:** [pkg/demoinfocs/game_state.go:160-163]()

---

## Hostage

`Hostage` represents a hostage entity in hostage-rescue maps (e.g., `cs_office`). Hostages are tracked in `gameState.hostages` and populated when the corresponding entity is bound via `bindHostages()`.

### Structure

`Hostage` is defined in the `common` package. The `HostageState` type tracks the current rescue state of a hostage.

| GameState Method | Returns | Description |
|-----------------|---------|-------------|
| `Hostages()` | `[]*common.Hostage` | All current hostages (slice snapshot) |

Hostages are keyed by entity ID in `gameState.hostages map[int]*common.Hostage` internally and accessed via the `Hostages()` method.

Sources: [pkg/demoinfocs/game_state.go:143-150](), [pkg/demoinfocs/datatables.go:27]()

### Hostage Lifecycle

Hostage events are dispatched from the game event handler when the corresponding game events (`hostage_hurt`, `hostage_killed`, `hostage_rescued`, `hostage_rescued_all`) are received.

**Diagram: Hostage Event Dispatch Flow**

```mermaid
flowchart LR
    GE["Game Event\n(hostage_hurt /\nhostage_killed /\nhostage_rescued)"]
    GEH["gameEventHandler"]
    HostageMap["gameState.hostages\nmap[int]*common.Hostage"]
    Events["events package"]

    GE --> GEH
    GEH -->|"data[\"hostage\"].GetValShort()"| HostageMap
    HostageMap -->|"*common.Hostage"| Events
    Events --> HostageHurt["events.HostageHurt"]
    Events --> HostageKilled["events.HostageKilled"]
    Events --> HostageRescued["events.HostageRescued"]
    Events --> HostageRescuedAll["events.HostageRescuedAll"]
```

Sources: [pkg/demoinfocs/game_events.go:578-607](), [pkg/demoinfocs/events/events.go:372-400]()

### Hostage Events

| Event | Fields | Description |
|-------|--------|-------------|
| `HostageHurt` | `Player`, `Hostage` | A hostage was damaged |
| `HostageKilled` | `Killer`, `Hostage` | A hostage was killed |
| `HostageRescued` | `Player`, `Hostage` | A hostage was rescued |
| `HostageRescuedAll` | _(none)_ | All hostages have been rescued |
| `HostageStateChanged` | `OldState`, `NewState`, `Hostage` | Hostage state changed (e.g. picked up, untied) |

Sources: [pkg/demoinfocs/events/events.go:372-400]()

---

## Bomb

`Bomb` tracks the C4 explosive device, including its location and carrier state. Unlike grenades and infernos which are tracked per-entity, there is only one bomb instance in `GameState`.

### Purpose and Scope

The bomb tracks:
- Current carrier (if held by a player)
- Position when dropped or planted
- State transitions (picked up, dropped, planted, defused, exploded)

**Sources:** [pkg/demoinfocs/common/common.go:65-82]()

### Structure

```go
type Bomb struct {
    LastOnGroundPosition r3.Vector
    Carrier              *Player
}

func (b *Bomb) Position() r3.Vector
```

| Property | Type | Description |
|----------|------|-------------|
| `LastOnGroundPosition` | `r3.Vector` | Position when bomb was last on ground (dropped or planted) |
| `Carrier` | `*Player` | Player currently holding the bomb; nil if dropped/planted |

**Position()** returns carrier position if held, otherwise `LastOnGroundPosition`.

**Sources:** [pkg/demoinfocs/common/common.go:65-82]()

### Bomb State Transitions

```mermaid
stateDiagram-v2
    [*] --> Spawned: "Round start"
    Spawned --> Carried: "Terrorist picks up bomb"
    Carried --> Dropped: "Player drops/dies"
    Carried --> Planting: "Player begins plant"
    Dropped --> Carried: "BombPickup event"
    Planting --> Planted: "BombPlanted event"
    Planting --> Carried: "BombPlantAborted event"
    Planted --> Defusing: "CT begins defuse"
    Planted --> Exploded: "BombExplode event"
    Defusing --> Planted: "BombDefuseAborted event"
    Defusing --> Defused: "BombDefused event"
    Exploded --> [*]: "Round end"
    Defused --> [*]: "Round end"
    
    note right of Carried
        Bomb.Carrier != nil
        Position() tracks player
    end note
    
    note right of Dropped
        Bomb.Carrier = nil
        Position() is LastOnGroundPosition
    end note
    
    note right of Planted
        Bomb.Carrier = nil
        CPlantedC4 entity active
    end note
```

**Sources:** [pkg/demoinfocs/datatables.go:29-235](), [pkg/demoinfocs/events/events.go:318-370]()

### Bomb Entity Binding

The parser tracks the bomb through two entity classes:

#### CC4 Entity (Dropped/Carried Bomb)

Tracked in `bindBomb()` when `CC4` entity exists:

- **m_hOwnerEntity** property: Updates `Carrier` when changed
  - Non-nil value: Bomb is carried by player
  - Nil/invalid: Bomb is dropped
- **Position updates**: Track `LastOnGroundPosition` when on ground
- **m_bStartedArming** property: Triggers `BombPlantBegin` event

**Sources:** [pkg/demoinfocs/datatables.go:33-96]()

#### CPlantedC4 Entity (Planted Bomb)

Tracked when `CPlantedC4` entity is created:

- **m_hOwnerEntity**: Identifies the planter
- **m_nBombSite**: Identifies bombsite (0=A, 1=B)
- **m_bBombTicking**: Tracks if bomb is ticking (true) or stopped (false)
- **m_hBombDefuser**: Identifies defusing player (or nil)
- **m_bBombDefused**: Tracks defuse completion

**Sources:** [pkg/demoinfocs/datatables.go:99-234]()

### Bomb State Tracking

```mermaid
graph LR
    subgraph "Parser State"
        CurrentPlanter["gameState.currentPlanter"]
        CurrentDefuser["gameState.currentDefuser"]
        BombCarrier["bomb.Carrier"]
        BombPos["bomb.LastOnGroundPosition"]
    end
    
    subgraph "CC4 Entity Properties"
        OwnerHandle["m_hOwnerEntity"]
        StartArming["m_bStartedArming"]
        EntityPos["Position()"]
    end
    
    subgraph "CPlantedC4 Entity Properties"
        BombSite["m_nBombSite"]
        BombTicking["m_bBombTicking"]
        BombDefuser["m_hBombDefuser"]
        BombDefused["m_bBombDefused"]
    end
    
    OwnerHandle --> BombCarrier
    EntityPos --> BombPos
    StartArming --> CurrentPlanter
    BombDefuser --> CurrentDefuser
```

**Sources:** [pkg/demoinfocs/datatables.go:29-235]()

### Accessing the Bomb

```go
bomb := parser.GameState().Bomb()

if bomb.Carrier != nil {
    fmt.Printf("Bomb held by %s\n", bomb.Carrier.Name)
} else {
    fmt.Printf("Bomb at position %v\n", bomb.Position())
}
```

**Sources:** [pkg/demoinfocs/game_state.go:176-179]()

---

## Object Lifecycle Management

### Creation and Binding

Game objects are bound to entities through callbacks registered in `bindEntities()` in `datatables.go`. Each game object type has a corresponding bind function triggered by `OnEntityCreated`.

**Diagram: bindEntities() — Server Class to Game Object Mapping**

```mermaid
flowchart TB
    bindEntities["bindEntities()"]

    bindEntities --> bindBomb["bindBomb()"]
    bindEntities --> bindHostages["bindHostages()"]
    bindEntities --> bindWeapons["bindWeapons()"]

    bindBomb -->|"FindByName('CC4')"| CC4["CC4 entity\n→ gameState.bomb"]
    bindBomb -->|"FindByName('CPlantedC4')"| PC4["CPlantedC4 entity\n→ bomb events"]

    bindWeapons -->|"HasThrowerprop"| bindGrenadeProjectiles["bindGrenadeProjectiles()\n→ gameState.grenadeProjectiles[id]"]
    bindWeapons -->|"FindByName('CInferno')"| bindNewInferno["bindNewInferno()\n→ gameState.infernos[id]"]

    bindHostages -->|"entity binding"| HostageMap["gameState.hostages[id]"]
```

Sources: [pkg/demoinfocs/datatables.go:19-27](), [pkg/demoinfocs/datatables.go:638-670]()

### Destruction and Cleanup

Objects are removed from `GameState` maps when entities are destroyed or when `round_officially_ended` fires:

| Object Type | Removal Trigger | Cleanup Function |
|-------------|-----------------|-----------------|
| `GrenadeProjectile` | Entity `OnDestroy` | `nadeProjectileDestroyed()` |
| `Inferno` | Entity `OnDestroy` | `infernoExpired()` |
| `GrenadeProjectile` | `round_officially_ended` | `clearGrenadeProjectiles()` |
| `Inferno` | `round_officially_ended` | `clearGrenadeProjectiles()` |

Round-end cleanup via `clearGrenadeProjectiles()` is needed because some projectiles and infernos are not destroyed via entity updates at the end of a round (issue #42).

Sources: [pkg/demoinfocs/datatables.go:813-838](), [pkg/demoinfocs/datatables.go:1039-1053](), [pkg/demoinfocs/game_events.go:252-271]()

### UniqueID Generation

Game objects use unique identifiers to distinguish instances across entity ID reuse within a demo file:

| Type | UniqueID Source | Constructor |
|------|----------------|-------------|
| `GrenadeProjectile` | `rand.Int63()` | `NewGrenadeProjectile()` |
| `Inferno` | `rand.Int63()` | `NewInferno()` |
| `Equipment` | `ulid.Make()` | `NewEquipment()` |

Use `UniqueID()` methods (or `UniqueID2()` for `Equipment`) rather than entity IDs when tracking objects across ticks.

Sources: [pkg/demoinfocs/common/common.go:58-63](), [pkg/demoinfocs/common/inferno.go:204-214](), [pkg/demoinfocs/common/equipment.go:442-447]()

---

## GameState Access Reference

**Diagram: GameState Interface — Game Object Methods**

```mermaid
classDiagram
    class GameState {
        +GrenadeProjectiles() map~int~GrenadeProjectile
        +Infernos() map~int~Inferno
        +Bomb() ~Bomb
        +Hostages() []~Hostage
        +Weapons() map~int~Equipment
        +Entities() map~int~Entity
    }
    class GrenadeProjectile {
        +Entity st.Entity
        +WeaponInstance ~Equipment
        +Thrower ~Player
        +Owner ~Player
        +Trajectory []TrajectoryEntry
        +Position() r3.Vector
        +Velocity() r3.Vector
        +UniqueID() int64
    }
    class Inferno {
        +Entity st.Entity
        +Thrower() ~Player
        +Fires() Fires
        +UniqueID() int64
    }
    class Fires {
        +Active() Fires
        +List() []Fire
        +ConvexHull2D() []r2.Point
        +ConvexHull3D() ConvexHull
    }
    class Bomb {
        +LastOnGroundPosition r3.Vector
        +Carrier ~Player
        +Position() r3.Vector
    }
    class TrajectoryEntry {
        +Tick int
        +Position r3.Vector
        +FrameID int
        +Time time.Duration
    }
    GameState --> GrenadeProjectile
    GameState --> Inferno
    GameState --> Bomb
    Inferno --> Fires
    GrenadeProjectile --> TrajectoryEntry
```

The `map` keys in `GrenadeProjectiles()` and `Infernos()` are entity IDs. Use the `UniqueID()` method on each object for stable identity across entity recycling.

For raw entity property access on any game object, use the `.Entity` field directly:

```
grenadeProjectile.Entity.PropertyValueMust("m_vecVelocity")
```

Sources: [pkg/demoinfocs/game_state.go:143-179](), [pkg/demoinfocs/common/common.go:27-82](), [pkg/demoinfocs/common/inferno.go:15-90]()

---

## Related Events

Key events related to game objects:

### Grenade Events

- `GrenadeProjectileThrow` - Grenade thrown (projectile created)
- `GrenadeProjectileBounce` - Grenade bounced
- `GrenadeProjectileDestroy` - Grenade detonated/expired
- `WeaponFire` - Weapon fired (includes grenades)
- `FlashExplode`, `HeExplode`, `SmokeStart`, `DecoyStart` - Specific grenade effects

**Sources:** [pkg/demoinfocs/events/events.go:194-279]()

### Inferno Events

- `InfernoStart` - Fire started (entity created)
- `InfernoExpired` - Fire extinguished (entity destroyed)
- `FireGrenadeStart`, `FireGrenadeExpired` - Game event variants (less reliable)

**Sources:** [pkg/demoinfocs/events/events.go:619-632](), [pkg/demoinfocs/events/events.go:245-259]()

### Bomb Events

- `BombPickup`, `BombDropped` - Bomb carrier changes
- `BombPlantBegin`, `BombPlantAborted`, `BombPlanted` - Planting sequence
- `BombDefuseStart`, `BombDefuseAborted`, `BombDefused` - Defusing sequence
- `BombExplode` - Bomb detonated

**Sources:** [pkg/demoinfocs/events/events.go:318-370]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/demoinfocs/msg/cs_gameevents.pb.go](pkg/demoinfocs/msg/cs_gameevents.pb.go)
- [pkg/demoinfocs/msg/demo.pb.go](pkg/demoinfocs/msg/demo.pb.go)
- [pkg/demoinfocs/msg/gameevents.pb.go](pkg/demoinfocs/msg/gameevents.pb.go)
- [pkg/demoinfocs/msg/gcsdk_gcmessages.pb.go](pkg/demoinfocs/msg/gcsdk_gcmessages.pb.go)
- [pkg/demoinfocs/msg/te.pb.go](pkg/demoinfocs/msg/te.pb.go)
- [pkg/demoinfocs/msg/usermessages.pb.go](pkg/demoinfocs/msg/usermessages.pb.go)
- [pkg/demoinfocs/s2_commands.go](pkg/demoinfocs/s2_commands.go)

</details>



This section covers advanced features and implementation details of the demoinfocs-golang library intended for power users, library contributors, and developers who need deep integration with the parsing system. Topics include the internal entity management architecture, low-level field decoding mechanisms, and advanced property handling techniques.

For basic usage patterns and API reference, see [Getting Started](#2) and [API Reference](#4). For examples of practical applications, see [Examples and Use Cases](#6).

## Entity System Architecture

The demoinfocs-golang library implements a sophisticated entity management system that handles the complex hierarchical data structures found in CS:GO and CS2 demo files. The Source 2 implementation (CS2) uses the `sendtables2` package, which provides a more advanced and flexible entity system compared to the original Source 1 implementation.

### Core Components Overview

```mermaid
graph TB
    subgraph "Entity Management Core"
        Parser["Parser<br/>pkg/demoinfocs/sendtables2"]
        Entity["Entity<br/>pkg/demoinfocs/sendtables2/entity.go"]
        Class["class<br/>pkg/demoinfocs/sendtables2/class.go"]
        Serializer["serializer<br/>pkg/demoinfocs/sendtables2/serializer.go"]
    end
    
    subgraph "Field System"
        Field["field<br/>pkg/demoinfocs/sendtables2/field.go"]
        FieldState["fieldState<br/>pkg/demoinfocs/sendtables2/field_state.go"]
        FieldDecoder["fieldDecoder<br/>pkg/demoinfocs/sendtables2/field_decoder.go"]
        FieldPath["fieldPath<br/>field navigation"]
    end
    
    subgraph "Data Processing"
        Reader["reader<br/>bit-level data reading"]
        NetMessages["CSVCMsg_PacketEntities<br/>network protocol"]
        PropertyHandlers["PropertyUpdateHandler<br/>update callbacks"]
    end
    
    Parser --> Entity
    Parser --> Class
    Class --> Serializer
    Serializer --> Field
    Entity --> FieldState
    Entity --> PropertyHandlers
    Field --> FieldDecoder
    FieldState --> FieldPath
    Reader --> FieldDecoder
    NetMessages --> Parser
    
    style Parser fill:#f9f9f9
    style Entity fill:#f0f8ff
    style FieldState fill:#f5f5f5
```

**Sources:** [pkg/demoinfocs/sendtables2/parser.go:59-71](), [pkg/demoinfocs/sendtables2/entity.go:16-30](), [pkg/demoinfocs/sendtables2/class.go:15-21]()

### Entity Creation and Management

The entity lifecycle in the Source 2 system follows a structured pattern managed by the `Parser.OnPacketEntities` method:

```mermaid
sequenceDiagram
    participant PM as "PacketEntities Message"
    participant P as "Parser.OnPacketEntities"
    participant E as "Entity"
    participant C as "class"
    participant H as "EntityHandlers"
    
    PM->>P: "CSVCMsg_PacketEntities"
    P->>P: "readUBitVar() entity index"
    P->>P: "readBits(2) command"
    
    alt Entity Creation (cmd & 0x02 != 0)
        P->>P: "readBits(classIdSize) classID"
        P->>C: "p.classesById[classID]"
        P->>E: "newEntity(index, serial, class)"
        P->>E: "readFields(baseline)"
        P->>E: "readFields(update)"
        P->>C: "class.createdHandlers"
        P->>E: "onCreateFinished"
    else Entity Update
        P->>E: "p.entities[index]"
        P->>E: "readFields(update)"
    else Entity Destruction
        P->>E: "e.Destroy()"
    end
    
    P->>H: "entityHandlers"
    P->>E: "updateHandlers"
```

**Sources:** [pkg/demoinfocs/sendtables2/entity.go:472-613](), [pkg/demoinfocs/sendtables2/entity.go:267-282]()

## Field Models and Property Decoding

The Source 2 entity system uses a sophisticated field model system that supports different data organization patterns. Each field can be one of five distinct models, each with specific decoding and access patterns.

### Field Model Types

| Model | Constant | Description | Use Case |
|-------|----------|-------------|----------|
| Simple | `fieldModelSimple` | Single primitive value | Basic properties like health, position components |
| Fixed Array | `fieldModelFixedArray` | Fixed-size array of primitives | Weapon ammunition arrays, fixed buffers |
| Fixed Table | `fieldModelFixedTable` | Nested serializer with pointer semantics | Components like `CBodyComponent` |
| Variable Array | `fieldModelVariableArray` | Dynamic array of primitives | Player inventory, dynamic lists |
| Variable Table | `fieldModelVariableTable` | Dynamic array of nested objects | Equipment arrays, entity collections |

**Sources:** [pkg/demoinfocs/sendtables2/field.go:10-16](), [pkg/demoinfocs/sendtables2/field.go:95-128]()

### Property Access and Field Paths

The system uses `fieldPath` structures to navigate hierarchical entity data:

```mermaid
graph LR
    subgraph "Property Access Flow"
        EntityGet["Entity.Get(name)"]
        FieldPath["fieldPath"]
        FieldState["fieldState"]
        Value["interface{} value"]
    end
    
    subgraph "Path Resolution"
        SerializerCheck["serializer.getFieldPathForName"]
        FieldIndex["fieldIndexes map"]
        DotNotation["dot notation parsing"]
    end
    
    subgraph "State Navigation"
        StateGet["fieldState.get(fp)"]
        PathArray["fp.path[i] indices"]
        Hierarchy["nested fieldState"]
    end
    
    EntityGet --> FieldPath
    FieldPath --> SerializerCheck
    SerializerCheck --> FieldIndex
    SerializerCheck --> DotNotation
    FieldPath --> StateGet
    StateGet --> PathArray
    StateGet --> Hierarchy
    StateGet --> Value
    
    style FieldPath fill:#e6f3ff
    style FieldState fill:#f0f8e6
```

**Sources:** [pkg/demoinfocs/sendtables2/entity.go:305-323](), [pkg/demoinfocs/sendtables2/field_state.go:13-30](), [pkg/demoinfocs/sendtables2/serializer.go:67-85]()

### Decoder Factory System

The field decoder system uses a factory pattern to handle different data types and encoding schemes:

```mermaid
graph TB
    subgraph "Decoder Selection"
        FindDecoder["findDecoder(field)"]
        TypeFactories["fieldTypeFactories map"]
        NameDecoders["fieldNameDecoders map"]
        TypeDecoders["fieldTypeDecoders map"]
        DefaultDecoder["defaultDecoder"]
    end
    
    subgraph "Specialized Decoders"
        FloatDecoder["floatFactory(encoder)"]
        VectorDecoder["vectorFactory(components)"]
        QuantizedDecoder["quantizedFactory(bitCount)"]
        SignedDecoder["signedDecoder"]
        UnsignedDecoder["unsignedDecoder"]
        StringDecoder["stringDecoder"]
    end
    
    subgraph "Field Properties"
        FieldType["field.fieldType.baseType"]
        VarName["field.varName"]
        Encoder["field.encoder"]
        BitCount["field.bitCount"]
    end
    
    FindDecoder --> TypeFactories
    FindDecoder --> NameDecoders
    FindDecoder --> TypeDecoders
    FindDecoder --> DefaultDecoder
    
    TypeFactories --> FloatDecoder
    TypeFactories --> VectorDecoder
    TypeFactories --> QuantizedDecoder
    
    TypeDecoders --> SignedDecoder
    TypeDecoders --> UnsignedDecoder
    TypeDecoders --> StringDecoder
    
    FieldType --> FindDecoder
    VarName --> FindDecoder
    Encoder --> FloatDecoder
    BitCount --> QuantizedDecoder
```

**Sources:** [pkg/demoinfocs/sendtables2/field_decoder.go:407-421](), [pkg/demoinfocs/sendtables2/field_decoder.go:10-37](), [pkg/demoinfocs/sendtables2/field_decoder.go:232-255]()

## Advanced Entity Management

### Property Update Handlers

The entity system provides a sophisticated callback mechanism for monitoring property changes. The `PropertyUpdateHandler` system allows registration of callbacks that fire when specific entity properties are modified.

```mermaid
graph TB
    subgraph "Handler Registration"
        PropertyBind["Entity.BindProperty"]
        PropertyOnUpdate["Property.OnUpdate"]
        UpdateHandlers["entity.updateHandlers map"]
    end
    
    subgraph "Handler Types"
        BindFactory["bindFactoryByType map"]
        VectorBind["ValTypeVector → *r3.Vector"]
        IntBind["ValTypeInt → *int"]
        StringBind["ValTypeString → *string"]
        FloatBind["ValTypeFloat32 → *float32"]
        BoolBind["ValTypeBoolInt → *bool"]
    end
    
    subgraph "Update Execution"
        ReadFields["entity.readFields"]
        PropertyValue["PropertyValue creation"]
        HandlerExecution["handler(PropertyValue)"]
        VariableUpdate["variable assignment"]
    end
    
    PropertyBind --> BindFactory
    PropertyOnUpdate --> UpdateHandlers
    BindFactory --> VectorBind
    BindFactory --> IntBind
    BindFactory --> StringBind
    BindFactory --> FloatBind
    BindFactory --> BoolBind
    
    ReadFields --> PropertyValue
    PropertyValue --> HandlerExecution
    HandlerExecution --> VariableUpdate
    UpdateHandlers --> HandlerExecution
```

**Sources:** [pkg/demoinfocs/sendtables2/entity.go:89-136](), [pkg/demoinfocs/sendtables2/entity.go:153-155](), [pkg/demoinfocs/sendtables2/entity.go:456-468]()

### Entity Position Tracking

A specialized example of the property handler system is position tracking for player entities. The system monitors multiple coordinate properties and combines them into 3D position vectors:

```mermaid
graph LR
    subgraph "Position Properties"
        CellX["CBodyComponent.m_cellX"]
        CellY["CBodyComponent.m_cellY"] 
        CellZ["CBodyComponent.m_cellZ"]
        VecX["CBodyComponent.m_vecX"]
        VecY["CBodyComponent.m_vecY"]
        VecZ["CBodyComponent.m_vecZ"]
    end
    
    subgraph "Position Calculation"
        CoordFromCell["coordFromCell(cell, offset)"]
        Position["r3.Vector{X, Y, Z}"]
    end
    
    subgraph "Update System"
        OnPositionUpdate["Entity.OnPositionUpdate"]
        PropertyHandlers["Property.OnUpdate handlers"]
        PositionChanged["position change detection"]
    end
    
    CellX --> CoordFromCell
    CellY --> CoordFromCell
    CellZ --> CoordFromCell
    VecX --> CoordFromCell
    VecY --> CoordFromCell
    VecZ --> CoordFromCell
    
    CoordFromCell --> Position
    
    OnPositionUpdate --> PropertyHandlers
    PropertyHandlers --> PositionChanged
    PositionChanged --> Position
```

**Sources:** [pkg/demoinfocs/sendtables2/entity.go:207-231](), [pkg/demoinfocs/sendtables2/entity.go:233-249](), [pkg/demoinfocs/sendtables2/entity.go:196-205]()

### Entity Filtering and Queries

The parser provides methods for filtering and finding entities based on various criteria:

```mermaid
graph TB
    subgraph "Entity Access Methods"
        FindEntity["Parser.FindEntity(index)"]
        FindByHandle["Parser.FindEntityByHandle(handle)"]
        FilterEntity["Parser.FilterEntity(callback)"]
    end
    
    subgraph "Handle Processing"
        Handle2Idx["handle2idx(handle)"]
        SerialForHandle["serialForHandle(handle)"]
        SerialCheck["e.GetSerial() validation"]
    end
    
    subgraph "Entity Storage"
        EntitiesMap["p.entities map[int32]*Entity"]
        EntityIndex["entity.index"]
        EntitySerial["entity.serial"]
    end
    
    FindEntity --> EntitiesMap
    FindByHandle --> Handle2Idx
    FindByHandle --> SerialForHandle
    Handle2Idx --> EntitiesMap
    SerialForHandle --> SerialCheck
    SerialCheck --> EntitySerial
    
    FilterEntity --> EntitiesMap
    FilterEntity --> EntityIndex
    
    style EntitiesMap fill:#f0f8ff
    style Handle2Idx fill:#fff8f0
```

**Sources:** [pkg/demoinfocs/sendtables2/entity.go:394-427](), [pkg/demoinfocs/sendtables2/entity.go:398-404]()

## Custom Property Handlers and Binding

### Type-Safe Property Binding

The entity system provides a type-safe binding mechanism that automatically converts property values to appropriate Go types:

```mermaid
graph LR
    subgraph "Binding Interface"
        BindProperty["Entity.BindProperty(prop, variable, type)"]
        PropertyValueType["st.PropertyValueType enum"]
        BindFactory["bindFactoryByType[type]"]
    end
    
    subgraph "Supported Types"
        ValTypeVector["ValTypeVector → r3.Vector"]
        ValTypeInt["ValTypeInt → int"]
        ValTypeString["ValTypeString → string"]
        ValTypeFloat32["ValTypeFloat32 → float32"]
        ValTypeBoolInt["ValTypeBoolInt → bool"]
        ValTypeArray["ValTypeArray → []PropertyValue"]
    end
    
    subgraph "Runtime Binding"
        VariablePointer["*variable (pointer)"]
        HandlerCreation["PropertyUpdateHandler creation"]
        AutomaticConversion["automatic type conversion"]
    end
    
    BindProperty --> PropertyValueType
    PropertyValueType --> BindFactory
    BindFactory --> ValTypeVector
    BindFactory --> ValTypeInt
    BindFactory --> ValTypeString
    BindFactory --> ValTypeFloat32
    BindFactory --> ValTypeBoolInt
    BindFactory --> ValTypeArray
    
    BindFactory --> HandlerCreation
    HandlerCreation --> VariablePointer
    HandlerCreation --> AutomaticConversion
```

**Sources:** [pkg/demoinfocs/sendtables2/entity.go:95-131](), [pkg/demoinfocs/sendtables2/entity.go:133-135]()

This advanced entity management system provides the foundation for all higher-level game state tracking in the demoinfocs-golang library, enabling efficient and type-safe access to the complex hierarchical data structures present in CS:GO and CS2 demo files.

---

# Page: Source 2 Demo Format

# Source 2 Demo Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/demoinfocs/msg/cs_gameevents.pb.go](pkg/demoinfocs/msg/cs_gameevents.pb.go)
- [pkg/demoinfocs/msg/demo.pb.go](pkg/demoinfocs/msg/demo.pb.go)
- [pkg/demoinfocs/msg/gameevents.pb.go](pkg/demoinfocs/msg/gameevents.pb.go)
- [pkg/demoinfocs/msg/gcsdk_gcmessages.pb.go](pkg/demoinfocs/msg/gcsdk_gcmessages.pb.go)
- [pkg/demoinfocs/msg/te.pb.go](pkg/demoinfocs/msg/te.pb.go)
- [pkg/demoinfocs/msg/usermessages.pb.go](pkg/demoinfocs/msg/usermessages.pb.go)
- [pkg/demoinfocs/s2_commands.go](pkg/demoinfocs/s2_commands.go)

</details>



This page documents the Source 2 demo file format structure, including demo command types, message extraction from `CDemoPacket`, message priority handling, and message type routing. This covers the outer container format that wraps game data.

For information about the specific protocol buffer message types contained within demo packets, see [Protocol Buffer Messages](#5.2). For details on network message handling, see [Network Messages](#5.3). For string table processing, see [String Tables](#5.4).

## Overview

Source 2 demo files use a binary format containing a sequence of **demo commands**, each tagged with an `EDemoCommands` enum value (defined in `pkg/demoinfocs/msg/demo.pb.go`). Each command carries a protobuf-encoded payload. The two most significant command types are `DEM_Packet` (`CDemoPacket`), which delivers nested network messages for each game tick, and `DEM_FullPacket` (`CDemoFullPacket`), which bundles a complete string table snapshot together with an embedded `CDemoPacket` for full game state restoration.

The parser reads demo commands sequentially, dispatching each to a dedicated handler that decodes and processes the payload.

## Demo Command Types

The Source 2 demo format uses several command types, each serving a distinct purpose in the demo file structure:

| `EDemoCommands` Value | Message Type | Purpose | Handler |
|----------------------|-------------|---------|---------|
| `DEM_Stop` (0) | `CDemoStop` | Signals end of demo stream | Parser terminates |
| `DEM_FileHeader` (1) | `CDemoFileHeader` | Demo metadata: map name, protocol version, server/client name | `handleDemoFileHeader()` |
| `DEM_FileInfo` (2) | `CDemoFileInfo` | Playback duration, tick count, and frame count | `handleFileInfo()` |
| `DEM_SendTables` (4) | `CDemoSendTables` | Flattened entity serializers — entity structure definition | `handleSendTables()` |
| `DEM_ClassInfo` (5) | `CDemoClassInfo` | Class-ID-to-serializer mappings | `handleClassInfo()` |
| `DEM_StringTables` (6) | `CDemoStringTables` | Full string table snapshot | `handleStringTables()` |
| `DEM_Packet` (7) | `CDemoPacket` | Nested network messages for a game tick | `handleDemoPacket()` |
| `DEM_SignonPacket` (8) | `CDemoPacket` | Same as `DEM_Packet`, sent during the signon phase | `handleDemoPacket()` |
| `DEM_FullPacket` (13) | `CDemoFullPacket` | Complete string table state + embedded `CDemoPacket` | `handleFullPacket()` |

**Sources:** [pkg/demoinfocs/s2_commands.go:18-426](), [pkg/demoinfocs/msg/demo.pb.go:24-101]()

### Demo Command Processing Flow

```mermaid
graph TB
    DemoFile["Demo File<br/>(Binary Stream)"]
    ReadCmd["Read Demo Command Type"]
    
    DemoFile --> ReadCmd
    
    ReadCmd --> FileHeader["CDemoFileHeader"]
    ReadCmd --> SendTables["CDemoSendTables"]
    ReadCmd --> ClassInfo["CDemoClassInfo"]
    ReadCmd --> Packet["CDemoPacket"]
    ReadCmd --> FullPacket["CDemoFullPacket"]
    ReadCmd --> StringTables["CDemoStringTables"]
    ReadCmd --> FileInfo["CDemoFileInfo"]
    
    FileHeader --> HeaderHandler["handleDemoFileHeader()<br/>Extract map, protocol, names"]
    SendTables --> STHandler["handleSendTables()<br/>Parse entity structure"]
    ClassInfo --> CIHandler["handleClassInfo()<br/>Bind entities"]
    Packet --> PacketHandler["handleDemoPacket()<br/>Extract & route messages"]
    FullPacket --> FPHandler["handleFullPacket()<br/>Update strings + packet"]
    FileInfo --> FIHandler["handleFileInfo()<br/>Set playback metadata"]
    
    HeaderHandler --> Metadata["Parser Metadata"]
    STHandler --> EntityDefs["Entity Serializers"]
    CIHandler --> BindEntities["bindEntities()<br/>DataTablesParsed event"]
    
    PacketHandler --> MessageQueue["Message Queue<br/>(Priority Sorted)"]
    FPHandler --> StringTableUpdate["String Table Update"]
    FPHandler --> PacketHandler
    
    MessageQueue --> Dispatch["Message Dispatch"]
    
    style Packet fill:#e1f5ff
    style PacketHandler fill:#e1f5ff
    style MessageQueue fill:#ffe1e1
```

**Sources:** [pkg/demoinfocs/s2_commands.go:18-383]()

## CDemoPacket and CDemoFullPacket Structure

### CDemoPacket

`CDemoPacket` (`DEM_Packet`, `DEM_SignonPacket`) is the primary demo command for game state updates. Its `data` field holds a sequence of packed network messages.

**Packet format:**

```
CDemoPacket {
    data: [
        <type: UBitInt> <size: VarInt32> <payload: bytes>
        <type: UBitInt> <size: VarInt32> <payload: bytes>
        ...
    ]
}
```

### CDemoFullPacket

`CDemoFullPacket` (`DEM_FullPacket`) is a periodic snapshot command that fully restores the game state without needing all prior packets. It is a composite of two sub-messages:

```
CDemoFullPacket {
    string_table: CDemoStringTables   // complete string table state
    packet:       CDemoPacket         // entity/event messages
}
```

`handleFullPacket()` processes these in order: string tables first, then the embedded packet ([pkg/demoinfocs/s2_commands.go:371-377]()).

Sources: [pkg/demoinfocs/msg/demo.pb.go:460-510](), [pkg/demoinfocs/s2_commands.go:371-377]()

## CDemoPacket Message Extraction

### Extraction Process

The `handleDemoPacket()` function extracts messages from the packet data:

```mermaid
graph TB
    CDemoPacket["CDemoPacket<br/>Raw byte array"]
    BitReader["SmallBitReader<br/>Binary parsing"]
    
    CDemoPacket --> BitReader
    
    BitReader --> ReadLoop["Loop: Read messages"]
    
    ReadLoop --> ReadType["Read message type<br/>(UBitInt)"]
    ReadType --> ReadSize["Read message size<br/>(VarInt32)"]
    ReadSize --> ReadData["Read message data<br/>(bytes)"]
    
    ReadData --> StoreMsg["Store pendingMessage{<br/>  t: type<br/>  buf: data<br/>}"]
    
    StoreMsg --> MoreData{More data?}
    MoreData -->|Yes| ReadType
    MoreData -->|No| SortMessages["Sort messages<br/>by priority()"]
    
    SortMessages --> ProcessLoop["Loop: Process messages"]
    
    ProcessLoop --> LookupCreator["Lookup NetMessageCreator<br/>by type ID"]
    LookupCreator --> CreateMsg["creator()<br/>Create protobuf instance"]
    CreateMsg --> Unmarshal["proto.Unmarshal()<br/>Decode data"]
    Unmarshal --> QueueMsg["msgQueue <- msg"]
    
    QueueMsg --> NextMsg{More messages?}
    NextMsg -->|Yes| LookupCreator
    NextMsg -->|No| Done["Done"]
    
    style SortMessages fill:#fff4e1
    style QueueMsg fill:#e1ffe1
```

**Sources:** [pkg/demoinfocs/s2_commands.go:301-369]()

The extraction logic ([pkg/demoinfocs/s2_commands.go:301-369]()):

1. Create a `SmallBitReader` from the packet data
2. Extract all messages into a `pendingMessagesCache` slice
3. Sort messages by priority using `slices.SortStableFunc`
4. For each message:
   - Determine the appropriate `NetMessageCreator` based on type ID
   - Create a new protobuf message instance
   - Unmarshal the message data using `proto.Unmarshal`
   - Send the message to `p.msgQueue`

## Message Priority System

Messages within a `CDemoPacket` are not processed in the order they appear. Instead, they are sorted by **priority** to ensure messages that provide context are processed before messages that depend on that context.

### Priority Calculation

The `priority()` method ([pkg/demoinfocs/s2_commands.go:280-299]()) assigns priorities:

| Priority | Message Types | Rationale |
|----------|--------------|-----------|
| **-10** (Highest) | `net_Tick`, `svc_CreateStringTable`, `svc_UpdateStringTable`, `net_SpawnGroup_Load` | Provide contextual information needed by other messages |
| **0** (Normal) | Most messages | Default processing order |
| **+5** (Lower) | `svc_PacketEntities` | Benefits from having context but also provides delta updates |

This priority system ensures that:
- Tick information is established before processing tick events
- String tables are updated before entities reference string table indices
- Spawn groups are loaded before entities in those groups are created
- Entity updates occur after context is established

```mermaid
graph LR
    subgraph "Priority -10: Context"
        Tick["net_Tick"]
        CreateST["svc_CreateStringTable"]
        UpdateST["svc_UpdateStringTable"]
        SpawnGroup["net_SpawnGroup_Load"]
    end
    
    subgraph "Priority 0: Normal"
        ServerInfo["svc_ServerInfo"]
        GameEvent["GE_Source1LegacyGameEvent"]
        VoiceData["svc_VoiceData"]
        UserMsg["CS_UM_*"]
    end
    
    subgraph "Priority +5: Delta Updates"
        PacketEnt["svc_PacketEntities"]
    end
    
    Tick --> ServerInfo
    CreateST --> PacketEnt
    UpdateST --> PacketEnt
    SpawnGroup --> PacketEnt
    ServerInfo --> PacketEnt
```

**Sources:** [pkg/demoinfocs/s2_commands.go:274-299]()

## Message Type Routing

Network messages are identified by numeric type IDs. The parser maintains several `NetMessageCreator` maps to route message types to the appropriate protobuf message constructors.

### Message Type ID Ranges

Message types are organized into distinct numeric ranges:

```mermaid
graph TB
    TypeID["Message Type ID"]
    
    TypeID --> NetRange["< svc_ServerInfo<br/>(~40)"]
    TypeID --> SVCRange["< UM_AchievementEvent<br/>(~100)"]
    TypeID --> UsrRange["< GE_VDebugGameSessionIDEvent<br/>(~200)"]
    TypeID --> GameEvtRange["< CS_UM_VGUIMenu<br/>(~300)"]
    TypeID --> CSUsrRange["< TE_EffectDispatchId<br/>(~400)"]
    TypeID --> TERange["< GE_PlayerAnimEventId<br/>(~500)"]
    TypeID --> CSGameEvtRange[">= GE_PlayerAnimEventId"]
    
    NetRange --> NetCreators["netMsgCreators<br/>NET_Messages"]
    NetRange --> BiCreators["bidirectionalMessageCreators<br/>Bidirectional_Messages"]
    
    SVCRange --> SVCCreators["svcMsgCreators<br/>SVC_Messages"]
    
    UsrRange --> UsrCreators["usrMsgCreators<br/>EBaseUserMessages"]
    UsrRange --> EMCreators["emCreators<br/>EBaseEntityMessages"]
    
    GameEvtRange --> GECreators["gameEventCreators<br/>EBaseGameEvents"]
    
    CSUsrRange --> CSUsrCreators["csUsrMsgCreators<br/>ECstrike15UserMessages"]
    
    TERange --> TECreators["teCreators<br/>ETEProtobufIds"]
    
    CSGameEvtRange --> CSGECreators["csgoGameEventCreators<br/>ECsgoGameEvents"]
    
    NetCreators --> CreateInstance["creator()<br/>Create protobuf instance"]
    BiCreators --> CreateInstance
    SVCCreators --> CreateInstance
    UsrCreators --> CreateInstance
    EMCreators --> CreateInstance
    GECreators --> CreateInstance
    CSUsrCreators --> CreateInstance
    TECreators --> CreateInstance
    CSGECreators --> CreateInstance
```

**Sources:** [pkg/demoinfocs/s2_commands.go:38-272](), [pkg/demoinfocs/s2_commands.go:325-349]()

### Creator Maps

The parser defines creator maps for each message category ([pkg/demoinfocs/s2_commands.go:38-272]()):

| Creator Map | Message Category | Example Types |
|-------------|------------------|---------------|
| `netMsgCreators` | NET_Messages | `net_Tick`, `net_SetConVar`, `net_SignonState` |
| `svcMsgCreators` | SVC_Messages | `svc_ServerInfo`, `svc_PacketEntities`, `svc_CreateStringTable` |
| `usrMsgCreators` | EBaseUserMessages | `UM_SayText2`, `UM_Fade`, `UM_VoiceMask` |
| `emCreators` | EBaseEntityMessages | `EM_PlayJingle`, `EM_ScreenOverlay` |
| `gameEventCreators` | EBaseGameEvents | `GE_Source1LegacyGameEvent`, `GE_PlaceDecalEvent` |
| `csUsrMsgCreators` | ECstrike15UserMessages | `CS_UM_VGUIMenu`, `CS_UM_RadioText`, `CS_UM_Damage` |
| `teCreators` | ETEProtobufIds | `TE_EffectDispatch`, `TE_Explosion`, `TE_Decal` |
| `csgoGameEventCreators` | ECsgoGameEvents | `GE_PlayerAnimEvent`, `GE_FireBullets` |
| `bidirectionalMessageCreators` | Bidirectional_Messages | `bi_RebroadcastGameEvent`, `bi_RebroadcastSource` |

Each map entry associates a message type enum with a `NetMessageCreator` function that instantiates the appropriate protobuf message type.

### Routing Logic

The routing logic ([pkg/demoinfocs/s2_commands.go:325-349]()) uses cascading type ID range checks:

```go
if m.t < int32(msg.SVC_Messages_svc_ServerInfo) {
    msgCreator = netMsgCreators[msg.NET_Messages(m.t)]
    if msgCreator == nil {
        msgCreator = bidirectionalMessageCreators[msg.Bidirectional_Messages(m.t)]
    }
} else if m.t < int32(msg.EBaseUserMessages_UM_AchievementEvent) {
    msgCreator = svcMsgCreators[msg.SVC_Messages(m.t)]
} else if m.t < int32(msg.EBaseGameEvents_GE_VDebugGameSessionIDEvent) {
    msgCreator = usrMsgCreators[msg.EBaseUserMessages(m.t)]
    if msgCreator == nil {
        msgCreator = emCreators[msg.EBaseEntityMessages(m.t)]
    }
}
// ... continues for other ranges
```

If no creator is found, a `ParserWarn` event is dispatched with type `WarnTypeUnknownProtobufMessage`.

**Sources:** [pkg/demoinfocs/s2_commands.go:325-358]()

### CDemoFileHeader Handler

The `handleDemoFileHeader()` function ([pkg/demoinfocs/s2_commands.go:410-426]()) extracts demo metadata:

- Client name, server name, game directory
- Map name
- Network protocol version
- Selects appropriate fallback game event list based on protocol version

```mermaid
graph LR
    Header["CDemoFileHeader"]
    
    Header --> ExtractMeta["Extract Metadata<br/>ClientName, ServerName<br/>MapName, Protocol"]
    
    ExtractMeta --> StoreHeader["Store in p.header"]
    
    StoreHeader --> CheckFallback{Fallback game<br/>event list set?}
    
    CheckFallback -->|No| LoadEventList["getGameEventListBinForProtocol()<br/>Load .bin file"]
    CheckFallback -->|Yes| Done["Done"]
    
    LoadEventList --> StoreFallback["Store in<br/>p.source2FallbackGameEventListBin"]
    StoreFallback --> Done
```

**Sources:** [pkg/demoinfocs/s2_commands.go:410-426]()

### CDemoSendTables Handler

The `handleSendTables()` function ([pkg/demoinfocs/s2_commands.go:18-23]()) delegates to the sendtables parser:

```go
func (p *parser) handleSendTables(msg *msg.CDemoSendTables) {
    err := p.stParser.ParsePacket(msg.Data)
    if err != nil {
        panic(errors.Wrap(err, "failed to unmarshal flattened serializer"))
    }
}
```

This initializes the entity serialization system used to decode `svc_PacketEntities` messages.

**Sources:** [pkg/demoinfocs/s2_commands.go:18-23]()

### CDemoClassInfo Handler

The `handleClassInfo()` function ([pkg/demoinfocs/s2_commands.go:25-36]()) completes entity system initialization:

```go
func (p *parser) handleClassInfo(msg *msg.CDemoClassInfo) {
    err := p.stParser.OnDemoClassInfo(msg)
    if err != nil {
        panic(err)
    }
    
    debugAllServerClasses(p.ServerClasses())
    
    p.bindEntities()
    
    p.eventDispatcher.Dispatch(events.DataTablesParsed{})
}
```

This handler:
1. Registers class-to-sendtable mappings
2. Logs server classes in debug mode
3. Calls `bindEntities()` to connect entity properties to game state
4. Dispatches the `DataTablesParsed` event

**Sources:** [pkg/demoinfocs/s2_commands.go:25-36]()

## SendTables and Entity Data Decoding

Decoding entity updates from `svc_PacketEntities` requires a schema built from two early demo commands. This is a one-time setup that must complete before any entity data is meaningful.

**Stage 1 — `DEM_SendTables`**

`handleSendTables()` passes the raw bytes from `CDemoSendTables.Data` to the sendtable parser. Internally this data is a serialized `CSVCMsg_FlattenedSerializer` message, which defines field names, types, and encodings for every entity class in the demo.

```
p.stParser.ParsePacket(msg.Data)   // builds entity serializers
```

**Stage 2 — `DEM_ClassInfo`**

`handleClassInfo()` provides the numeric class-ID-to-serializer mapping required to decode entity stream references:

```
p.stParser.OnDemoClassInfo(msg)   // links class IDs to serializers
p.bindEntities()                  // connects entity properties to game state
p.eventDispatcher.Dispatch(events.DataTablesParsed{})
```

**Stage 3 — `svc_PacketEntities` (per tick)**

Entity delta updates inside each `CDemoPacket` use the class ID in the bitstream to select the correct serializer, then decode each changed field by name and type.

**SendTables and Entity Decoding Pipeline**

```mermaid
flowchart TD
    subgraph "Setup Phase (once per demo)"
        DEM_SendTables["DEM_SendTables"] --> handleSendTables["handleSendTables()"]
        handleSendTables --> ParsePacket["p.stParser.ParsePacket(msg.Data)"]
        ParsePacket --> Serializers["Flattened Serializers\none per entity class"]

        DEM_ClassInfo["DEM_ClassInfo"] --> handleClassInfo["handleClassInfo()"]
        handleClassInfo --> OnDemoClassInfo["p.stParser.OnDemoClassInfo(msg)"]
        OnDemoClassInfo --> ClassIDMap["Class ID to Serializer Map"]

        Serializers --> bindEntities["p.bindEntities()"]
        ClassIDMap --> bindEntities
        bindEntities --> DataTablesParsed["events.DataTablesParsed{} dispatched"]
    end

    subgraph "Per-Tick Phase (every DEM_Packet)"
        svcPacketEntities["svc_PacketEntities"] --> EntityDecoder["Entity Delta Decoder"]
        EntityDecoder --> GameState["Game State Updated"]
    end

    ClassIDMap --> EntityDecoder
    Serializers --> EntityDecoder
```

Sources: [pkg/demoinfocs/s2_commands.go:18-36]()

## Demo Command Handlers

### CDemoFullPacket Handler

The `handleFullPacket()` function ([pkg/demoinfocs/s2_commands.go:371-377]()) processes full game state snapshots:

```go
func (p *parser) handleFullPacket(msg *msg.CDemoFullPacket) {
    p.handleStringTables(msg.StringTable)
    
    if msg.Packet.GetData() != nil {
        p.handleDemoPacket(msg.Packet)
    }
}
```

This updates string tables and then processes the embedded `CDemoPacket` for entity updates.

**Sources:** [pkg/demoinfocs/s2_commands.go:371-377]()

### CDemoFileInfo Handler

The `handleFileInfo()` function ([pkg/demoinfocs/s2_commands.go:379-383]()) stores playback metadata:

```go
func (p *parser) handleFileInfo(msg *msg.CDemoFileInfo) {
    p.header.PlaybackTicks = int(*msg.PlaybackTicks)
    p.header.PlaybackFrames = int(*msg.PlaybackFrames)
    p.header.PlaybackTime = time.Duration(*msg.PlaybackTime) * time.Second
}
```

This information is used to calculate parsing progress and total demo duration.

**Sources:** [pkg/demoinfocs/s2_commands.go:379-383]()

## Fallback Game Event Lists

Source 2 demos may not always include a complete game event list. To handle this, the parser embeds fallback event list binaries for different protocol versions ([pkg/demoinfocs/s2_commands.go:385-408]()):

```go
//go:embed event-list-dump/*.bin
var eventListFolder embed.FS

func getGameEventListBinForProtocol(networkProtocol int) ([]byte, error) {
    switch {
    case networkProtocol < 13992:
        return eventListFolder.ReadFile("event-list-dump/13990.bin")
    case networkProtocol < 14023:
        return eventListFolder.ReadFile("event-list-dump/13992.bin")
    case networkProtocol < 14069:
        return eventListFolder.ReadFile("event-list-dump/14023.bin")
    // ... more ranges
    default:
        return eventListFolder.ReadFile("event-list-dump/14113.bin")
    }
}
```

### Protocol Version Mapping

| Protocol Range | Event List File | Notes |
|----------------|----------------|-------|
| < 13992 | 13990.bin | Early CS2 beta |
| 13992-14022 | 13992.bin | CS2 beta updates |
| 14023-14068 | 14023.bin | Mid-beta period |
| 14069-14088 | 14070.bin | Pre-release |
| 14089-14112 | 14089.bin | Release versions |
| >= 14113 | 14113.bin | Latest |

These fallback lists ensure game events can be decoded even if the demo file omits the event descriptor table.

**Sources:** [pkg/demoinfocs/s2_commands.go:385-408]()

## Key Differences from Source 1

Source 2 demo format differs significantly from Source 1:

| Aspect | Source 1 | Source 2 |
|--------|----------|----------|
| **Entity System** | DataTables (flat properties) | SendTables (hierarchical serializers) |
| **Game Events** | Separate event definitions | Often embedded in `GE_Source1LegacyGameEvent` for compatibility |
| **Message Encoding** | Mix of bitstream and protobuf | Pure protobuf for messages |
| **String Tables** | CDemoStringTables command | Can be in CDemoFullPacket or separate command |
| **Priority System** | No message priority | Priority-based message sorting |
| **Event Lists** | Always in demo | May require fallback binary |

The Source 2 format provides better forward compatibility through protocol buffers and hierarchical serializers, at the cost of increased parsing complexity.

**Sources:** [pkg/demoinfocs/s2_commands.go:18-426]()

---

# Page: Protocol Buffer Messages

# Protocol Buffer Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/protobuf.yml](.github/workflows/protobuf.yml)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/demoinfocs/msg/cs_gameevents.pb.go](pkg/demoinfocs/msg/cs_gameevents.pb.go)
- [pkg/demoinfocs/msg/cstrike15_gcmessages.pb.go](pkg/demoinfocs/msg/cstrike15_gcmessages.pb.go)
- [pkg/demoinfocs/msg/cstrike15_usermessages.pb.go](pkg/demoinfocs/msg/cstrike15_usermessages.pb.go)
- [pkg/demoinfocs/msg/demo.pb.go](pkg/demoinfocs/msg/demo.pb.go)
- [pkg/demoinfocs/msg/engine_gcmessages.pb.go](pkg/demoinfocs/msg/engine_gcmessages.pb.go)
- [pkg/demoinfocs/msg/gameevents.pb.go](pkg/demoinfocs/msg/gameevents.pb.go)
- [pkg/demoinfocs/msg/gcsdk_gcmessages.pb.go](pkg/demoinfocs/msg/gcsdk_gcmessages.pb.go)
- [pkg/demoinfocs/msg/generate.sh](pkg/demoinfocs/msg/generate.sh)
- [pkg/demoinfocs/msg/netmessages.pb.go](pkg/demoinfocs/msg/netmessages.pb.go)
- [pkg/demoinfocs/msg/proto/cstrike15_gcmessages.proto](pkg/demoinfocs/msg/proto/cstrike15_gcmessages.proto)
- [pkg/demoinfocs/msg/proto/cstrike15_usermessages.proto](pkg/demoinfocs/msg/proto/cstrike15_usermessages.proto)
- [pkg/demoinfocs/msg/proto/engine_gcmessages.proto](pkg/demoinfocs/msg/proto/engine_gcmessages.proto)
- [pkg/demoinfocs/msg/proto/netmessages.proto](pkg/demoinfocs/msg/proto/netmessages.proto)
- [pkg/demoinfocs/msg/proto/steammessages.proto](pkg/demoinfocs/msg/proto/steammessages.proto)
- [pkg/demoinfocs/msg/steammessages.pb.go](pkg/demoinfocs/msg/steammessages.pb.go)
- [pkg/demoinfocs/msg/te.pb.go](pkg/demoinfocs/msg/te.pb.go)
- [pkg/demoinfocs/msg/usermessages.pb.go](pkg/demoinfocs/msg/usermessages.pb.go)

</details>



## Purpose and Scope

This page documents the Protocol Buffer message types used by demoinfocs-golang to parse CS2 and CS:GO demo files. Protocol Buffers (protobuf) are Google's language-neutral, platform-neutral extensible mechanism for serializing structured data. The library uses protobuf to decode binary data from demo files into strongly-typed Go structures.

This page covers the message type enumerations, message structures, and how they are organized. For information about how these messages are processed by the parser, see [Network Messages](#5.3). For information about the Source 2 demo format that contains these messages, see [Source 2 Demo Format](#5.1).

**Sources:** [pkg/demoinfocs/msg/cstrike15_gcmessages.pb.go:1-100](), [pkg/demoinfocs/msg/cstrike15_usermessages.pb.go:1-100](), [pkg/demoinfocs/msg/netmessages.pb.go:1-100]()

---

## Message Package Organization

All protocol buffer messages are generated into the `pkg/demoinfocs/msg` package from `.proto` source files in `pkg/demoinfocs/msg/proto/`. Each `.proto` file produces a corresponding `*.pb.go` file. The complete set of 14 files is listed below:

| Proto Source | Generated Go File | Key Types | Source |
|--------------|-------------------|-----------|--------|
| `cstrike15_gcmessages.proto` | `cstrike15_gcmessages.pb.go` | `ECsgoGCMsg`, `CMsgGCCStrike15_v2_*`, `PlayerRankingInfo` | GameTracking-CSGO |
| `cstrike15_usermessages.proto` | `cstrike15_usermessages.pb.go` | `ECstrike15UserMessages`, `CCSUsrMsg_*` | GameTracking-CSGO |
| `netmessages.proto` | `netmessages.pb.go` | `SVC_Messages`, `CLC_Messages`, `CSVCMsg_*`, `CCLCMsg_*` | GameTracking-CSGO |
| `steammessages.proto` | `steammessages.pb.go` | `CMsgProtoBufHeader`, `GCProtoBufMsgSrc` | GameTracking-CSGO |
| `engine_gcmessages.proto` | `engine_gcmessages.pb.go` | `CEngineGotvSyncPacket` | GameTracking-CSGO |
| `gcsdk_gcmessages.proto` | `gcsdk_gcmessages.pb.go` | `GCConnectionStatus`, `GCClientLauncherType` | GameTracking-CSGO |
| `networkbasetypes.proto` | `networkbasetypes.pb.go` | `CMsgVector`, `CMsgVector2D`, `CMsgRGBA` | GameTracking-CSGO |
| `network_connection.proto` | `network_connection.pb.go` | Network connection types | GameTracking-CSGO |
| `demo.proto` | `demo.pb.go` | `EDemoCommands`, `CDemoFileHeader`, `CDemoPacket`, `CDemoFullPacket` | Repo |
| `gameevents.proto` | `gameevents.pb.go` | `EBaseGameEvents`, `CMsgSource1LegacyGameEvent`, `CMsgSource1LegacyGameEventList` | Repo |
| `usermessages.proto` | `usermessages.pb.go` | `EBaseUserMessages`, `CUserMessageSayText2` | Repo |
| `cs_gameevents.proto` | `cs_gameevents.pb.go` | `ECsgoGameEvents`, `CMsgTEPlayerAnimEvent`, `CMsgTEFireBullets` | Repo |
| `te.proto` | `te.pb.go` | `ETEProtobufIds`, `CMsgTEEffectDispatch` | Repo |
| `source2_steam_stats.proto` | `source2_steam_stats.pb.go` | Steam stats types | Repo |

The "Source" column indicates whether the `.proto` file is pulled from the upstream `SteamDatabase/GameTracking-CSGO` repository by the automated pipeline (see [Automated Protobuf Update Pipeline](#automated-protobuf-update-pipeline)) or is maintained directly in the repository.

**Sources:** [pkg/demoinfocs/msg/generate.sh:1-37](), [pkg/demoinfocs/msg/proto/cstrike15_gcmessages.proto:1-5](), [pkg/demoinfocs/msg/proto/netmessages.proto:1-5](), [pkg/demoinfocs/msg/proto/steammessages.proto:1-10]()

---

## Code Generation

Go source files in `pkg/demoinfocs/msg/` are machine-generated and must not be edited by hand. The generation script is `pkg/demoinfocs/msg/generate.sh`.

The script calls `protoc` (the protobuf compiler) with the `protoc-gen-go` plugin. The `-Iproto` flag points the compiler at the `.proto` source directory. Each `--go_opt=M<file>.proto=<import-path>` option overrides the Go package path for the named proto file, ensuring all generated files share the `github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs/msg` package.

All 14 `.proto` files are compiled in a single `protoc` invocation. The resulting `*.pb.go` files contain the comment `// Code generated by protoc-gen-go. DO NOT EDIT.` at the top.

The generated code depends on `google.golang.org/protobuf` (v1.36.4 as of `go.mod`). All message structs implement `proto.Message` via the `ProtoMessage()` method and expose getter methods that handle nil pointer fields safely.

**Sources:** [pkg/demoinfocs/msg/generate.sh:1-37](), [go.mod:18-18](), [pkg/demoinfocs/msg/cstrike15_gcmessages.pb.go:1-5]()

---

## Message Type Flow

**Diagram: Protocol Buffer Message Hierarchy**

```mermaid
graph TB
    subgraph "demo.pb.go"
        CDemoPacket["CDemoPacket\n(data bytes)"]
        CDemoFullPacket["CDemoFullPacket\n(stringtable + packet)"]
    end

    subgraph "netmessages.pb.go"
        SVC["SVC_Messages\n(svc_PacketEntities,\nsvc_CreateStringTable, ...)"]
        CLC["CLC_Messages\n(clc_Move, clc_VoiceData, ...)"]
        SVCUserMsg["CSVCMsg_UserMessage\n(svc_UserMessage wrapper)"]
        SVCPacketEnt["CSVCMsg_PacketEntities"]
        SVCVoice["CSVCMsg_VoiceData"]
    end

    subgraph "gameevents.pb.go"
        LegacyGameEvent["CMsgSource1LegacyGameEvent\n(GE_Source1LegacyGameEvent)"]
        LegacyEventList["CMsgSource1LegacyGameEventList"]
    end

    subgraph "cstrike15_usermessages.pb.go"
        CsUMEnum["ECstrike15UserMessages\n(301-388)"]
        CCSUsrMsgSayText2["CCSUsrMsg_SayText2"]
        CCSUsrMsgRankUpdate["CCSUsrMsg_ServerRankUpdate"]
        CCSUsrMsgDamage["CCSUsrMsg_Damage"]
    end

    subgraph "usermessages.pb.go"
        BaseUMEnum["EBaseUserMessages\n(101-164)"]
    end

    subgraph "cs_gameevents.pb.go / te.pb.go"
        CsGEEnum["ECsgoGameEvents\n(450-453)"]
        TEEffects["ETEProtobufIds\n(TE messages)"]
    end

    CDemoPacket --> SVC
    CDemoPacket --> CLC
    CDemoFullPacket --> CDemoPacket
    SVC --> SVCUserMsg
    SVC --> SVCPacketEnt
    SVC --> SVCVoice
    SVC --> LegacyGameEvent
    SVCUserMsg --> CsUMEnum
    SVCUserMsg --> BaseUMEnum
    CsUMEnum --> CCSUsrMsgSayText2
    CsUMEnum --> CCSUsrMsgRankUpdate
    CsUMEnum --> CCSUsrMsgDamage
```

This diagram maps binary demo data through the message type system. `CDemoPacket.data` bytes are decoded into typed `SVC_Messages` or `CLC_Messages` based on a varint message ID prefix. `svc_UserMessage` is a further envelope decoded into `ECstrike15UserMessages` or `EBaseUserMessages` subtypes.

**Sources:** [pkg/demoinfocs/msg/demo.pb.go:24-101](), [pkg/demoinfocs/msg/netmessages.pb.go:116-254](), [pkg/demoinfocs/msg/cstrike15_usermessages.pb.go:24-303](), [pkg/demoinfocs/msg/gameevents.pb.go:24-74]()

---

## CS:GO Game Coordinator Messages

### Message Type Enumeration

The `ECsgoGCMsg` enum defines 127 different Game Coordinator message types in the range 9100-9227. These messages handle matchmaking, rankings, tournaments, economy, and other game systems managed by Valve's Game Coordinator service.

**Key Message Categories:**

| Range | Category | Example Messages |
|-------|----------|------------------|
| 9101-9112 | Matchmaking | `k_EMsgGCCStrike15_v2_MatchmakingStart`, `k_EMsgGCCStrike15_v2_MatchmakingStop`, `k_EMsgGCCStrike15_v2_MatchmakingGC2ClientReserve` |
| 9119-9124 | Player Reports | `k_EMsgGCCStrike15_v2_ClientReportPlayer`, `k_EMsgGCCStrike15_v2_ClientCommendPlayer` |
| 9127-9128 | Profiles | `k_EMsgGCCStrike15_v2_ClientRequestPlayersProfile`, `k_EMsgGCCStrike15_v2_PlayersProfile` |
| 9131-9133 | Overwatch | `k_EMsgGCCStrike15_v2_PlayerOverwatchCaseUpdate`, `k_EMsgGCCStrike15_v2_PlayerOverwatchCaseAssignment` |
| 9194 | Rankings | `k_EMsgGCCStrike15_v2_ClientGCRankUpdate` |
| 9212-9213 | System Init | `k_EMsgGCCStrike15_v2_GC2ClientInitSystem`, `k_EMsgGCCStrike15_v2_GC2ClientInitSystem_Response` |

**Sources:** [pkg/demoinfocs/msg/cstrike15_gcmessages.pb.go:24-135](), [pkg/demoinfocs/msg/proto/cstrike15_gcmessages.proto:5-114]()

### Important Message Structures

#### CMsgGCCStrike15_v2_MatchmakingGC2ServerReserve

This message contains the complete reservation data for a matchmaking server, including player accounts, rankings, encryption keys, tournament information, and operational variables. It is one of the most complex GC messages.

**Key Fields:**
- `account_ids` - Player Steam account IDs
- `game_type` - Game mode identifier
- `match_id` - Unique match identifier
- `rankings` - Player ranking information (`PlayerRankingInfo` messages)
- `encryption_key` / `encryption_key_pub` - Match encryption keys
- `tournament_event` / `tournament_teams` - Tournament metadata
- `tv_master_steamid` / `tv_relay_steamid` - GOTV streaming configuration

**Sources:** [pkg/demoinfocs/msg/proto/cstrike15_gcmessages.proto:532-554]()

#### PlayerRankingInfo

Contains detailed ranking information for a player, including rank, wins, and per-map statistics.

**Key Fields:**
- `account_id` - Player Steam account ID
- `rank_id` - Current rank (0-18 for competitive ranks)
- `wins` - Total wins in this rank type
- `rank_type_id` - Rank system type (competitive, wingman, danger zone)
- `per_map_rank` - Map-specific rankings

**Sources:** [pkg/demoinfocs/msg/proto/cstrike15_gcmessages.proto:233-255]()

#### ScoreLeaderboardData

Tracks quest and mission progress during a match, including per-player and match-level statistics.

**Key Fields:**
- `quest_id` - Quest identifier
- `score` - Overall quest score
- `accountentries` - Per-player entry data
- `matchentries` - Match-level statistics

**Sources:** [pkg/demoinfocs/msg/proto/cstrike15_gcmessages.proto:331-347]()

---

## CS:GO User Messages

### Message Type Enumeration

The `ECstrike15UserMessages` enum defines 60+ user message types in the range 301-388. These messages update client UI, play sounds, display text, and communicate player-specific information.

**Key Message Categories:**

| Range | Category | Example Messages |
|-------|----------|------------------|
| 301-310 | UI Menus | `CS_UM_VGUIMenu`, `CS_UM_HudText`, `CS_UM_TextMsg` |
| 305-307 | Chat | `CS_UM_SayText`, `CS_UM_SayText2`, `CS_UM_TextMsg` |
| 312-314 | Screen Effects | `CS_UM_Shake`, `CS_UM_Fade`, `CS_UM_Rumble` |
| 321-328 | Economy | `CS_UM_Damage`, `CS_UM_AdjustMoney`, `CS_UM_UpdateTeamMoney` |
| 345-349 | Voting | `CS_UM_CallVoteFailed`, `CS_UM_VoteStart`, `CS_UM_VotePass`, `CS_UM_VoteFailed` |
| 350-352 | Rankings | `CS_UM_ServerRankRevealAll`, `CS_UM_ServerRankUpdate` |
| 365-367 | Progression | `CS_UM_XpUpdate`, `CS_UM_QuestProgress`, `CS_UM_ScoreLeaderboardData` |
| 375-376 | End of Match | `CS_UM_EndOfMatchAllPlayersData`, `CS_UM_PostRoundDamageReport` |

**Sources:** [pkg/demoinfocs/msg/cstrike15_usermessages.pb.go:24-104](), [pkg/demoinfocs/msg/proto/cstrike15_usermessages.proto:4-82]()

### Important Message Structures

#### CCSUsrMsg_SayText2

Displays formatted chat messages with player names and team colors.

**Key Fields:**
- `msg_dst` - Message destination (team chat, all chat)
- `client` - Entity index of speaking player
- `msg_name` - Localization key for message format
- `params` - Parameters to substitute into format string

**Sources:** [pkg/demoinfocs/msg/proto/cstrike15_usermessages.proto:185-190]()

#### CCSUsrMsg_Damage

Communicates damage information to the client for visual feedback.

**Key Fields:**
- `amount` - Damage amount
- `inflictor_world_pos` - World position of damage source
- `victim_entindex` - Entity index of victim

**Sources:** [pkg/demoinfocs/msg/proto/cstrike15_usermessages.proto:179-183]()

#### CCSUsrMsg_ServerRankUpdate

Updates player competitive ranks after a match.

**Key Fields:**
- `rank_update` - Array of `RankUpdate` messages, one per player
  - `account_id` - Player Steam account ID
  - `rank_old` - Previous rank
  - `rank_new` - New rank
  - `num_wins` - Total wins
  - `rank_change` - Numerical rank change
  - `rank_type_id` - Rank system identifier

**Sources:** [pkg/demoinfocs/msg/proto/cstrike15_usermessages.proto:376-387]()

#### CCSUsrMsg_EndOfMatchAllPlayersData

Comprehensive end-of-match data including player statistics, accolades, and item drops.

**Key Fields:**
- `allplayerdata` - Array of `PlayerData` messages
  - `slot` - Player slot
  - `xuid` - Player XUID
  - `name` - Player name
  - `teamnumber` - Team number
  - `nomination` - Accolade nomination
  - `items` - Item drops for this player
  - `playercolor` - Player color
  - `isbot` - Bot flag
- `scene` - End-of-match scene identifier

**Sources:** [pkg/demoinfocs/msg/proto/cstrike15_usermessages.proto:466-488]()

---

## Network Messages

Network messages form the core client-server protocol. They are divided into two categories: client-to-server (CLC) messages and server-to-client (SVC) messages.

### CLC_Messages (Client-to-Server)

The `CLC_Messages` enum defines 14 client-to-server message types in the range 20-37.

| Message ID | Message Name | Purpose |
|------------|--------------|---------|
| 20 | `clc_ClientInfo` | Client capabilities and configuration |
| 21 | `clc_Move` | Player input commands |
| 22 | `clc_VoiceData` | Voice chat audio data |
| 23 | `clc_BaselineAck` | Acknowledgment of baseline entities |
| 25 | `clc_RespondCvarValue` | Console variable value response |
| 27 | `clc_LoadingProgress` | Map loading progress |
| 33 | `clc_RequestPause` | Request to pause/unpause the game |
| 34 | `clc_CmdKeyValues` | Key-value command data |

**Sources:** [pkg/demoinfocs/msg/netmessages.pb.go:24-77](), [pkg/demoinfocs/msg/proto/netmessages.proto:3-18]()

### SVC_Messages (Server-to-Client)

The `SVC_Messages` enum defines 26 server-to-client message types in the range 40-76.

**Critical Messages for Demo Parsing:**

| Message ID | Message Name | Purpose |
|------------|--------------|---------|
| 40 | `svc_ServerInfo` | Server configuration and map information |
| 41 | `svc_FlattenedSerializer` | Serializer structure definitions |
| 42 | `svc_ClassInfo` | Entity class definitions |
| 44 | `svc_CreateStringTable` | Create a new string table |
| 45 | `svc_UpdateStringTable` | Update string table entries |
| 46 | `svc_VoiceInit` | Initialize voice codec |
| 47 | `svc_VoiceData` | Voice chat audio data |
| 48 | `svc_Print` | Server console print message |
| 55 | `svc_PacketEntities` | Entity state updates (most frequent) |
| 72 | `svc_UserMessage` | User message wrapper |

**Sources:** [pkg/demoinfocs/msg/netmessages.pb.go:116-217](), [pkg/demoinfocs/msg/proto/netmessages.proto:20-51]()

### Important Network Message Structures

#### CSVCMsg_ServerInfo

Contains fundamental server and match configuration information. This is typically one of the first messages parsed.

**Key Fields:**
- `protocol` - Network protocol version
- `server_count` - Server restart count
- `is_dedicated` - Dedicated server flag
- `is_hltv` - HLTV/GOTV flag
- `max_clients` - Maximum player slots
- `max_classes` - Maximum entity classes
- `player_slot` - Local player slot
- `tick_interval` - Time between ticks (1/tickrate)
- `game_dir` - Game directory (e.g., "csgo")
- `map_name` - Map name (e.g., "de_dust2")
- `host_name` - Server hostname

**Sources:** [pkg/demoinfocs/msg/proto/netmessages.proto:326-345]()

#### CSVCMsg_PacketEntities

The most frequently occurring message, containing delta-compressed entity state updates. This message drives the entire entity system.

**Key Fields:**
- `max_entries` - Maximum entity count
- `updated_entries` - Number of entities in this update
- `legacy_is_delta` - Delta update flag
- `update_baseline` - Update baseline flag
- `baseline` - Baseline index
- `delta_from` - Previous tick for delta
- `entity_data` - Compressed entity data bytes
- `alternate_baselines` - Alternative baseline mappings
- `non_transmitted_entities` - Entities not transmitted this frame

**Sources:** [pkg/demoinfocs/msg/proto/netmessages.proto:481-516]()

#### CSVCMsg_VoiceData

Voice chat audio data with codec information.

**Key Fields:**
- `audio` - `CMsgVoiceAudio` message containing:
  - `format` - Codec format (Steam, Engine, Opus)
  - `voice_data` - Compressed audio bytes
  - `sequence_bytes` - Sequence number
  - `section_number` - Audio section number
  - `sample_rate` - Audio sample rate
  - `packet_offsets` - Offsets of individual packets
  - `voice_level` - Voice activity level
- `client` - Entity index of speaking player
- `proximity` - Proximity chat flag
- `xuid` - Player XUID

**Sources:** [pkg/demoinfocs/msg/proto/netmessages.proto:548-553]()

---

## Steam Messages

Steam messages handle platform-level authentication and session management.

### CMsgProtoBufHeader

The `CMsgProtoBufHeader` message wraps all Game Coordinator protobuf messages. It provides routing, authentication, and error information.

**Key Fields:**
- `client_steam_id` - Client Steam ID
- `client_session_id` - Client session identifier
- `source_app_id` - Source application ID
- `job_id_source` - Source job ID for request/response correlation
- `job_id_target` - Target job ID for request/response correlation
- `target_job_name` - Target job name string
- `eresult` - Error result code
- `error_message` - Human-readable error message
- `gc_msg_src` - Message source type (`GCProtoBufMsgSrc` enum)

**Sources:** [pkg/demoinfocs/msg/proto/steammessages.proto:20-35](), [pkg/demoinfocs/msg/steammessages.pb.go:90-220]()

---

## Engine GC Messages

### CEngineGotvSyncPacket

The `CEngineGotvSyncPacket` message provides synchronization information for GOTV (Game Operator Television) broadcasts and demo playback.

**Key Fields:**
- `match_id` - Match identifier
- `instance_id` - Instance identifier
- `signupfragment` - Fragment at which clients can join
- `currentfragment` - Current fragment number
- `tickrate` - Server tick rate
- `tick` - Current tick number
- `rtdelay` - Real-time delay
- `rcvage` - Receive age
- `keyframe_interval` - Interval between keyframes
- `cdndelay` - CDN delay

This message is used to coordinate GOTV broadcasts and ensure smooth demo playback by providing timing and buffering information.

**Sources:** [pkg/demoinfocs/msg/proto/engine_gcmessages.proto:3-14](), [pkg/demoinfocs/msg/engine_gcmessages.pb.go:25-139]()

---

## Message Decoding Pipeline

```mermaid
graph LR
    subgraph "Binary Demo Data"
        RawBytes["Raw Bytes<br/>from CDemoPacket"]
    end
    
    subgraph "Message ID Lookup"
        MsgID["Message Type ID<br/>(int32)"]
        TypeLookup["Message Type<br/>Enumeration Lookup"]
    end
    
    subgraph "Proto Deserialization"
        ProtoUnmarshal["proto.Unmarshal()<br/>bytes → message struct"]
    end
    
    subgraph "Typed Message Structs"
        SVCMsg["CSVCMsg_*"]
        CLCMsg["CCLCMsg_*"]
        UserMsg["CCSUsrMsg_*"]
        GCMsg["CMsgGCCStrike15_*"]
    end
    
    subgraph "Message Handlers"
        NetHandler["net_messages.go<br/>handleNetMessage()"]
        GameHandler["game_events.go<br/>handleGameEvent()"]
    end
    
    RawBytes --> MsgID
    MsgID --> TypeLookup
    TypeLookup --> ProtoUnmarshal
    
    ProtoUnmarshal --> SVCMsg
    ProtoUnmarshal --> CLCMsg
    ProtoUnmarshal --> UserMsg
    ProtoUnmarshal --> GCMsg
    
    SVCMsg --> NetHandler
    CLCMsg --> NetHandler
    UserMsg --> GameHandler
    GCMsg --> GameHandler
```

**Diagram: Message Decoding and Dispatch Flow**

This diagram illustrates how raw bytes from demo packets are transformed into typed Go structures and dispatched to appropriate handlers. The message type ID determines which protobuf struct to unmarshal into, and the message category determines which handler processes it.

**Sources:** [pkg/demoinfocs/msg/netmessages.pb.go:1-50](), [pkg/demoinfocs/msg/cstrike15_usermessages.pb.go:1-50]()

---

## Message Type Registration

```mermaid
graph TB
    subgraph "Message Creator Registry"
        Registry["NetMessageCreators<br/>map[int]NetMessageCreator"]
        DefaultCreators["defaultNetMessageCreators<br/>Built-in message types"]
        CustomCreators["AdditionalNetMessageCreators<br/>User-provided creators"]
    end
    
    subgraph "Message Type IDs"
        SVCIDs["SVC_Messages enum<br/>40-76"]
        CLCIDs["CLC_Messages enum<br/>20-37"]
        UserIDs["ECstrike15UserMessages enum<br/>301-388"]
    end
    
    subgraph "Creator Functions"
        Creator["func() proto.Message<br/>Returns empty message"]
    end
    
    subgraph "Parser Usage"
        Parser["Parser.parseNetMessage()"]
        Lookup["Look up creator by ID"]
        Instantiate["Call creator function"]
        Unmarshal["Unmarshal bytes into instance"]
    end
    
    DefaultCreators --> Registry
    CustomCreators --> Registry
    
    SVCIDs --> Registry
    CLCIDs --> Registry
    UserIDs --> Registry
    
    Registry --> Creator
    
    Parser --> Lookup
    Lookup --> Registry
    Registry --> Instantiate
    Instantiate --> Creator
    Creator --> Unmarshal
```

**Diagram: Message Type Registration and Instantiation**

The parser uses a registry of message creator functions to instantiate the correct protobuf message type based on the message ID. Built-in creators handle standard network messages, while users can register additional creators via `ParserConfig.AdditionalNetMessageCreators` to handle custom or unimplemented message types.

**Sources:** [pkg/demoinfocs/msg/cstrike15_usermessages.pb.go:24-303](), [pkg/demoinfocs/msg/netmessages.pb.go:24-254]()

---

## Common Message Patterns

### Optional Field Pattern

All protobuf messages in this library use pointer types for optional fields. This allows distinguishing between unset fields (nil) and default values (non-nil with zero value).

**Example:**
```go
// From CSVCMsg_ServerInfo
type CSVCMsg_ServerInfo struct {
    Protocol    *int32   `protobuf:"varint,1,opt,name=protocol"`
    ServerCount *int32   `protobuf:"varint,2,opt,name=server_count"`
    IsDedicated *bool    `protobuf:"varint,3,opt,name=is_dedicated"`
    MapName     *string  `protobuf:"bytes,15,opt,name=map_name"`
    // ...
}

// Usage: Check if field is set before accessing
if serverInfo.MapName != nil {
    mapName := *serverInfo.MapName
}
```

**Sources:** [pkg/demoinfocs/msg/netmessages.pb.go:1-100]()

### Repeated Field Pattern

Repeated fields are represented as Go slices. They are never nil - an empty slice indicates no elements.

**Example:**
```go
// From CSVCMsg_ClassInfo
type CSVCMsg_ClassInfo struct {
    CreateOnClient *bool      `protobuf:"varint,1,opt,name=create_on_client"`
    Classes        []*class_t `protobuf:"bytes,2,rep,name=classes"`
}

// Usage: Iterate over repeated field
for _, class := range classInfo.Classes {
    fmt.Printf("Class %d: %s\n", *class.ClassId, *class.ClassName)
}
```

**Sources:** [pkg/demoinfocs/msg/netmessages.pb.go:1-100]()

### Nested Message Pattern

Many messages contain nested message types for structured data.

**Example:**
```go
// From CCSUsrMsg_EndOfMatchAllPlayersData
type CCSUsrMsg_EndOfMatchAllPlayersData struct {
    Allplayerdata []*PlayerData `protobuf:"bytes,1,rep,name=allplayerdata"`
    Scene         *int32        `protobuf:"varint,2,opt,name=scene"`
}

type PlayerData struct {
    Slot       *int32                  `protobuf:"varint,1,opt,name=slot"`
    Xuid       *uint64                 `protobuf:"varint,2,opt,name=xuid"`
    Name       *string                 `protobuf:"bytes,3,opt,name=name"`
    Nomination *Accolade               `protobuf:"bytes,5,opt,name=nomination"`
    Items      []*CEconItemPreviewData `protobuf:"bytes,6,rep,name=items"`
}
```

**Sources:** [pkg/demoinfocs/msg/cstrike15_usermessages.pb.go:1-500]()

---

## Accessing Message Data

### Direct Field Access

Message fields are accessed via pointer dereferencing with nil checks:

```go
// Parse CSVCMsg_ServerInfo
var serverInfo CSVCMsg_ServerInfo
proto.Unmarshal(data, &serverInfo)

// Safe access with nil checks
if serverInfo.MapName != nil {
    fmt.Println("Map:", *serverInfo.MapName)
}

if serverInfo.TickInterval != nil {
    tickRate := 1.0 / *serverInfo.TickInterval
    fmt.Println("Tick rate:", tickRate)
}
```

### Getter Methods

Generated protobuf code includes getter methods that return zero values for nil fields:

```go
// Getter methods handle nil automatically
mapName := serverInfo.GetMapName()        // Returns "" if nil
maxClients := serverInfo.GetMaxClients()  // Returns 0 if nil
isDedicated := serverInfo.GetIsDedicated() // Returns false if nil
```

**Sources:** [pkg/demoinfocs/msg/netmessages.pb.go:1-1000]()

---

## Message Size Limits

Some messages have size constraints defined in their protobuf definitions using the `maximum_size_bytes` option:

| Message | Size Limit | Purpose |
|---------|------------|---------|
| `CSVCMsg_PacketEntities` | No limit (0) | Entity updates can be arbitrarily large |
| `CSVCMsg_ServerInfo` | 102,400 bytes | Server configuration and map info |
| `CCLCMsg_CmdKeyValues` | 1,500 bytes | Command key-values must fit in MTU |
| `CCSUsrMsg_EndOfMatchAllPlayersData` | 4,096 bytes | End-of-match statistics |
| `CCLCMsg_Diagnostic` | 16,384 bytes | Client diagnostic data |
| `CCSUsrMsg_SendPlayerLoadout` | 16,384 bytes | Player inventory loadout |

These limits ensure messages fit within network packet sizes and prevent excessive memory allocation during parsing.

**Sources:** [pkg/demoinfocs/msg/proto/netmessages.proto:326-345](), [pkg/demoinfocs/msg/proto/cstrike15_usermessages.proto:466-488]()

---

## Summary

The protocol buffer message system provides strongly-typed structures for all data in CS2/CS:GO demo files. The five message categories (GC messages, user messages, network messages, Steam messages, and engine messages) cover all aspects of the game protocol, from low-level networking to high-level game events. The parser uses message type enumerations to identify and deserialize messages, dispatching them to appropriate handlers for further processing.

**Sources:** [pkg/demoinfocs/msg/cstrike15_gcmessages.pb.go:1-100](), [pkg/demoinfocs/msg/cstrike15_usermessages.pb.go:1-100](), [pkg/demoinfocs/msg/netmessages.pb.go:1-100](), [pkg/demoinfocs/msg/steammessages.pb.go:1-100](), [pkg/demoinfocs/msg/engine_gcmessages.pb.go:1-100]()

---

# Page: Network Messages

# Network Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/entities/README.md](examples/entities/README.md)
- [examples/entities/entities.go](examples/entities/entities.go)
- [examples/net-messages/README.md](examples/net-messages/README.md)
- [examples/net-messages/netmessages.go](examples/net-messages/netmessages.go)
- [examples/print-events/print_events.go](examples/print-events/print_events.go)
- [pkg/demoinfocs/debug_on.go](pkg/demoinfocs/debug_on.go)
- [pkg/demoinfocs/demoinfocs_test.go](pkg/demoinfocs/demoinfocs_test.go)
- [pkg/demoinfocs/net_messages.go](pkg/demoinfocs/net_messages.go)
- [pkg/demoinfocs/parser.go](pkg/demoinfocs/parser.go)
- [pkg/demoinfocs/parsing.go](pkg/demoinfocs/parsing.go)
- [pkg/demoinfocs/stringtables.go](pkg/demoinfocs/stringtables.go)

</details>



Network messages are protocol-level communications exchanged between the game server and clients during a match. This page documents the network message types available in CS2/CS:GO demos, the built-in message handlers provided by the library, and how to register custom handlers for unhandled messages.

For information about the broader demo format structure, see [Source 2 Demo Format](#5.1). For details on protocol buffer message definitions, see [Protocol Buffer Messages](#5.2). For handling custom or unhandled messages, see [Custom Message Handling](#5.5).

## Message Type Categories

Network messages are organized into three main categories, each represented by an enum in the protocol buffer definitions.

### CLC Messages (Client-to-Server)

CLC (Client) messages are sent from the client to the server. These are less commonly needed when parsing demos but are included for completeness.

| Message Type | ID | Description |
|--------------|----|-----------| 
| `clc_ClientInfo` | 20 | Client information including HLTV status |
| `clc_Move` | 21 | Player movement commands |
| `clc_VoiceData` | 22 | Voice communication data from client |
| `clc_BaselineAck` | 23 | Acknowledgment of baseline |
| `clc_RespondCvarValue` | 25 | Response to console variable query |
| `clc_LoadingProgress` | 27 | Loading progress updates |
| `clc_SplitPlayerConnect` | 28 | Splitscreen player connection |
| `clc_SplitPlayerDisconnect` | 30 | Splitscreen player disconnection |
| `clc_ServerStatus` | 31 | Request for server status |
| `clc_RequestPause` | 33 | Request to pause/unpause game |
| `clc_CmdKeyValues` | 34 | Key-value command data |
| `clc_RconServerDetails` | 35 | Remote console server details |
| `clc_HltvReplay` | 36 | HLTV replay request |
| `clc_Diagnostic` | 37 | Client diagnostic information |

### SVC Messages (Server-to-Client)

SVC (Service) messages are sent from the server to clients. These are the primary message types encountered when parsing demos.

| Message Type | ID | Description |
|--------------|----|-----------| 
| `svc_ServerInfo` | 40 | Server information (map, tick rate, etc.) |
| `svc_FlattenedSerializer` | 41 | Entity serializer definitions |
| `svc_ClassInfo` | 42 | Entity class information |
| `svc_SetPause` | 43 | Pause state change |
| `svc_CreateStringTable` | 44 | String table creation |
| `svc_UpdateStringTable` | 45 | String table updates |
| `svc_VoiceInit` | 46 | Voice codec initialization |
| `svc_VoiceData` | 47 | Voice communication data from server |
| `svc_Print` | 48 | Console print message |
| `svc_Sounds` | 49 | Sound playback commands |
| `svc_SetView` | 50 | Set camera view entity |
| `svc_ClearAllStringTables` | 51 | Clear all string tables |
| `svc_CmdKeyValues` | 52 | Server command key-values |
| `svc_BSPDecal` | 53 | BSP decal placement |
| `svc_SplitScreen` | 54 | Splitscreen commands |
| `svc_PacketEntities` | 55 | Entity state updates (primary entity data) |
| `svc_Prefetch` | 56 | Resource prefetch hints |
| `svc_Menu` | 57 | Menu display |
| `svc_GetCvarValue` | 58 | Request console variable value |
| `svc_StopSound` | 59 | Stop sound playback |
| `svc_PeerList` | 60 | Connected peer list |
| `svc_PacketReliable` | 61 | Reliable packet wrapper |
| `svc_HLTVStatus` | 62 | HLTV status information |
| `svc_ServerSteamID` | 63 | Server Steam ID |
| `svc_FullFrameSplit` | 70 | Full frame split data |
| `svc_RconServerDetails` | 71 | Remote console details |
| `svc_UserMessage` | 72 | User message wrapper |
| `svc_Broadcast_Command` | 74 | Broadcast command |
| `svc_HltvFixupOperatorStatus` | 75 | HLTV operator status |
| `svc_UserCmds` | 76 | User command data |

### Bidirectional Messages

Some messages can be sent in either direction.

| Message Type | ID | Description |
|--------------|----|-----------| 
| `bi_RebroadcastGameEvent` | 16 | Game event rebroadcast |
| `bi_RebroadcastSource` | 17 | Rebroadcast source info |
| `bi_GameEvent` | 18 | Game event (legacy Source 1 format) |
| `bi_PredictionEvent` | 19 | Client-side prediction event |

**Sources:** [pkg/demoinfocs/msg/netmessages.pb.go:24-253](), [pkg/demoinfocs/msg/proto/netmessages.proto:3-111]()

## Message Type Hierarchy

```mermaid
graph TB
    NetMsg["Network Message"]
    
    CLC["CLC Messages<br/>(Client to Server)"]
    SVC["SVC Messages<br/>(Server to Client)"]
    Bidir["Bidirectional Messages"]
    
    CLCTypes["clc_ClientInfo<br/>clc_Move<br/>clc_VoiceData<br/>clc_BaselineAck<br/>clc_RespondCvarValue<br/>clc_LoadingProgress<br/>clc_RequestPause<br/>clc_CmdKeyValues<br/>clc_RconServerDetails<br/>clc_HltvReplay<br/>clc_Diagnostic"]
    
    SVCCritical["Critical Messages"]
    SVCData["Data Messages"]
    SVCMedia["Media Messages"]
    SVCControl["Control Messages"]
    
    SVCCriticalTypes["svc_ServerInfo<br/>svc_FlattenedSerializer<br/>svc_ClassInfo<br/>svc_PacketEntities"]
    SVCDataTypes["svc_CreateStringTable<br/>svc_UpdateStringTable<br/>svc_UserMessage"]
    SVCMediaTypes["svc_VoiceInit<br/>svc_VoiceData<br/>svc_Sounds"]
    SVCControlTypes["svc_SetPause<br/>svc_Print<br/>svc_Broadcast_Command"]
    
    BidirTypes["bi_RebroadcastGameEvent<br/>bi_RebroadcastSource<br/>bi_GameEvent<br/>bi_PredictionEvent"]
    
    NetMsg --> CLC
    NetMsg --> SVC
    NetMsg --> Bidir
    
    CLC --> CLCTypes
    
    SVC --> SVCCritical
    SVC --> SVCData
    SVC --> SVCMedia
    SVC --> SVCControl
    
    SVCCritical --> SVCCriticalTypes
    SVCData --> SVCDataTypes
    SVCMedia --> SVCMediaTypes
    SVCControl --> SVCControlTypes
    
    Bidir --> BidirTypes
```

**Sources:** [pkg/demoinfocs/msg/proto/netmessages.proto:3-111]()

## Built-in Message Handlers

The parser provides built-in handlers for several critical network messages. These handlers update `GameState` and dispatch events automatically.

### Message Handler Flow

```mermaid
graph LR
    DemoPacket["CDemoPacket"]
    MsgQueue["Message Queue"]
    MsgRouter["Message Router"]
    
    BuiltInHandlers["Built-in Handlers"]
    UserHandlers["User Handlers"]
    
    HandleSetConVar["handleSetConVar"]
    HandleServerInfo["handleServerInfo"]
    HandleSayText["handleMessageSayText"]
    HandleSayText2["handleMessageSayText2"]
    HandleRankUpdate["handleServerRankUpdate"]
    
    EventDispatch["Event Dispatcher"]
    MsgDispatch["Message Dispatcher"]
    
    Events["ConVarsUpdated<br/>TickRateInfoAvailable<br/>ChatMessage<br/>SayText<br/>SayText2<br/>RankUpdate"]
    
    DemoPacket --> MsgQueue
    MsgQueue --> MsgRouter
    
    MsgRouter --> BuiltInHandlers
    MsgRouter --> UserHandlers
    
    BuiltInHandlers --> HandleSetConVar
    BuiltInHandlers --> HandleServerInfo
    BuiltInHandlers --> HandleSayText
    BuiltInHandlers --> HandleSayText2
    BuiltInHandlers --> HandleRankUpdate
    
    HandleSetConVar --> EventDispatch
    HandleServerInfo --> EventDispatch
    HandleSayText --> EventDispatch
    HandleSayText2 --> EventDispatch
    HandleRankUpdate --> EventDispatch
    
    EventDispatch --> Events
    
    UserHandlers --> MsgDispatch
```

**Sources:** [pkg/demoinfocs/net_messages.go:1-113]()

### CNETMsg_SetConVar Handler

The `handleSetConVar` handler processes console variable updates from the server.

```mermaid
graph TB
    SetConVar["CNETMsg_SetConVar"]
    Handler["handleSetConVar"]
    UpdateMap["Updated ConVars Map"]
    GameState["GameState.rules.conVars"]
    Event["ConVarsUpdated Event"]
    
    SetConVar --> Handler
    Handler --> UpdateMap
    Handler --> GameState
    Handler --> Event
    
    UpdateMap -.contains.-> CVarList["cvar name → value<br/>pairs"]
    GameState -.stores all.-> AllCVars["All console variables"]
```

This handler:
1. Iterates through all console variables in the message
2. Updates `p.gameState.rules.conVars` with new values
3. Creates a map of only the updated variables
4. Dispatches a `ConVarsUpdated` event containing the changes

**Sources:** [pkg/demoinfocs/net_messages.go:23-33]()

### CSVCMsg_ServerInfo Handler

The `handleServerInfo` handler extracts tick rate information from the server info message.

```mermaid
graph LR
    ServerInfo["CSVCMsg_ServerInfo"]
    Handler["handleServerInfo"]
    TickInterval["tickInterval<br/>stored in parser"]
    Event["TickRateInfoAvailable<br/>Event"]
    
    ServerInfo --> Handler
    Handler --> TickInterval
    Handler --> Event
    
    Event -.provides.-> TickRate["TickRate<br/>(ticks per second)"]
    Event -.provides.-> TickTime["TickTime<br/>(seconds per tick)"]
```

This handler:
1. Extracts `tick_interval` from the server info message
2. Stores it in `p.tickInterval`
3. Dispatches a `TickRateInfoAvailable` event with calculated tick rate and tick time

**Sources:** [pkg/demoinfocs/net_messages.go:35-43]()

### Chat Message Handlers

Two handlers process chat messages: `handleMessageSayText` for simple text and `handleMessageSayText2` for formatted messages.

#### CUserMessageSayText Handler

```mermaid
graph TB
    SayText["CUserMessageSayText"]
    Handler["handleMessageSayText"]
    Event["SayText Event"]
    
    SayText --> Handler
    Handler --> Event
    
    Event -.contains.-> EntIdx["EntIdx<br/>(player entity index)"]
    Event -.contains.-> IsChat["IsChat<br/>(chat vs console)"]
    Event -.contains.-> Text["Text<br/>(message content)"]
```

**Sources:** [pkg/demoinfocs/net_messages.go:45-52]()

#### CUserMessageSayText2 Handler

The `handleMessageSayText2` handler processes formatted chat messages and generates multiple events.

```mermaid
graph TB
    SayText2["CUserMessageSayText2"]
    Handler["handleMessageSayText2"]
    SayText2Event["SayText2 Event"]
    
    MsgNameCheck{"Message Name?"}
    ChatEvent["ChatMessage Event"]
    WarnEvent["ParserWarn Event"]
    
    SayText2 --> Handler
    Handler --> SayText2Event
    Handler --> MsgNameCheck
    
    MsgNameCheck -->|"Cstrike_Chat_All<br/>Cstrike_Chat_AllSpec<br/>Cstrike_Chat_AllDead"| ChatEvent
    MsgNameCheck -->|"Coach messages<br/>Name changes<br/>Team chat<br/>Dead chat"| Ignored["Ignored"]
    MsgNameCheck -->|"Unknown"| WarnEvent
    
    ChatEvent -.contains.-> Sender["Sender<br/>(Player object)"]
    ChatEvent -.contains.-> Text["Text<br/>(param2)"]
```

This handler:
1. Always dispatches a `SayText2` event with raw message data
2. Checks the `messagename` field to determine message type
3. For all-chat messages, resolves the player and dispatches a `ChatMessage` event
4. Ignores known non-chat messages (coach joins, name changes, team chat)
5. Dispatches a `ParserWarn` event for unknown message types

**Sources:** [pkg/demoinfocs/net_messages.go:54-90]()

### CCSUsrMsg_ServerRankUpdate Handler

The `handleServerRankUpdate` handler processes competitive rank updates.

```mermaid
graph TB
    RankUpdate["CCSUsrMsg_ServerRankUpdate"]
    Handler["handleServerRankUpdate"]
    
    RankLoop["For each rank update"]
    PlayerLookup["Lookup Player by<br/>SteamID32"]
    FoundCheck{"Player Found?"}
    
    Event["RankUpdate Event"]
    WarnEvent["ParserWarn Event"]
    
    RankUpdate --> Handler
    Handler --> RankLoop
    RankLoop --> PlayerLookup
    PlayerLookup --> FoundCheck
    
    FoundCheck -->|Yes| Event
    FoundCheck -->|No| WarnEvent
    
    Event -.contains.-> SteamID32["SteamID32"]
    Event -.contains.-> RankOld["RankOld"]
    Event -.contains.-> RankNew["RankNew"]
    Event -.contains.-> WinCount["WinCount"]
    Event -.contains.-> RankChange["RankChange"]
    Event -.contains.-> Player["Player<br/>(reference)"]
```

This handler:
1. Iterates through all rank updates in the message
2. Looks up each player by their 32-bit Steam ID
3. Dispatches a `RankUpdate` event if the player is found
4. Dispatches a `ParserWarn` event if the player cannot be found

**Sources:** [pkg/demoinfocs/net_messages.go:92-112]()

## Voice Data Handling

Voice data is transmitted through specialized message types with compression and streaming support.

### Voice Data Message Structure

```mermaid
graph TB
    VoiceMsg["Voice Message"]
    
    CLCVoice["CCLCMsg_VoiceData<br/>(Client → Server)"]
    SVCVoice["CSVCMsg_VoiceData<br/>(Server → Client)"]
    
    Audio["CMsgVoiceAudio<br/>(Common Audio Data)"]
    
    Format["Format<br/>(VoiceDataFormat_t)"]
    Data["VoiceData<br/>(raw bytes)"]
    SequenceBytes["SequenceBytes"]
    SectionNumber["SectionNumber"]
    SampleRate["SampleRate"]
    NumPackets["NumPackets"]
    PacketOffsets["PacketOffsets"]
    VoiceLevel["VoiceLevel"]
    
    Metadata["Metadata"]
    XUID["XUID<br/>(Steam ID)"]
    Tick["Tick<br/>(when spoken)"]
    Client["Client<br/>(entity index)"]
    Proximity["Proximity<br/>(spatial audio)"]
    
    VoiceMsg --> CLCVoice
    VoiceMsg --> SVCVoice
    
    CLCVoice --> Audio
    SVCVoice --> Audio
    
    CLCVoice --> Metadata
    SVCVoice --> Metadata
    
    Audio --> Format
    Audio --> Data
    Audio --> SequenceBytes
    Audio --> SectionNumber
    Audio --> SampleRate
    Audio --> NumPackets
    Audio --> PacketOffsets
    Audio --> VoiceLevel
    
    Metadata --> XUID
    Metadata --> Tick
    Metadata --> Client
    Metadata --> Proximity
```

### Voice Data Format Types

Voice data can be encoded in three formats:

| Format | Value | Description |
|--------|-------|-------------|
| `VOICEDATA_FORMAT_STEAM` | 0 | Steam Voice compression (default) |
| `VOICEDATA_FORMAT_ENGINE` | 1 | Source engine voice compression |
| `VOICEDATA_FORMAT_OPUS` | 2 | Opus codec compression |

**Sources:** [pkg/demoinfocs/msg/netmessages.pb.go:256-313](), [pkg/demoinfocs/msg/proto/netmessages.proto:53-57](), [pkg/demoinfocs/msg/netmessages.pb.go:1030-1141]()

## Steam and Game Coordinator Messages

The library includes protocol buffer definitions for Steam-specific and Game Coordinator messages.

### CMsgProtoBufHeader

All Steam protocol buffer messages include a common header:

| Field | Type | Description |
|-------|------|-------------|
| `client_steam_id` | fixed64 | Client's Steam ID |
| `client_session_id` | int32 | Client session identifier |
| `source_app_id` | uint32 | Source application ID |
| `job_id_source` | fixed64 | Source job ID for RPC |
| `job_id_target` | fixed64 | Target job ID for RPC |
| `target_job_name` | string | Target job name |
| `eresult` | int32 | Result code |
| `error_message` | string | Error message if any |
| `ip` | uint32 | IP address |
| `gc_msg_src` | GCProtoBufMsgSrc | Game Coordinator message source |
| `gc_dir_index_source` | uint32 | GC directory index |

### GCProtoBufMsgSrc Enum

Indicates the source of a Game Coordinator message:

| Value | Name | Description |
|-------|------|-------------|
| 0 | `GCProtoBufMsgSrc_Unspecified` | Unspecified source |
| 1 | `GCProtoBufMsgSrc_FromSystem` | From system |
| 2 | `GCProtoBufMsgSrc_FromSteamID` | From a Steam ID |
| 3 | `GCProtoBufMsgSrc_FromGC` | From Game Coordinator |
| 4 | `GCProtoBufMsgSrc_ReplySystem` | Reply from system |

**Sources:** [pkg/demoinfocs/msg/steammessages.pb.go:25-220](), [pkg/demoinfocs/msg/proto/steammessages.proto:1-46]()

### CEngineGotvSyncPacket

GOTV (Game of the Television) uses a specialized packet for synchronization:

| Field | Type | Description |
|-------|------|-------------|
| `match_id` | uint64 | Unique match identifier |
| `instance_id` | uint32 | Instance identifier |
| `signupfragment` | uint32 | Signup fragment number |
| `currentfragment` | uint32 | Current fragment number |
| `tickrate` | float | Server tick rate |
| `tick` | uint32 | Current tick |
| `rtdelay` | float | Real-time delay |
| `rcvage` | float | Receive age |
| `keyframe_interval` | float | Keyframe interval |
| `cdndelay` | uint32 | CDN delay |

**Sources:** [pkg/demoinfocs/msg/engine_gcmessages.pb.go:25-139](), [pkg/demoinfocs/msg/proto/engine_gcmessages.proto:3-14]()

## Entity Lifecycle Messages

The `onEntity` callback handles entity lifecycle events from the entity system.

```mermaid
graph TB
    EntityOp["sendtables.EntityOp"]
    OnEntity["onEntity callback"]
    
    OpCheck{"Operation Type?"}
    Created["EntityOpCreated"]
    Deleted["EntityOpDeleted"]
    
    AddToMap["Add to<br/>gameState.entities"]
    RemoveFromMap["Remove from<br/>gameState.entities"]
    
    EntityOp --> OnEntity
    OnEntity --> OpCheck
    
    OpCheck -->|"EntityOpCreated"| Created
    OpCheck -->|"EntityOpDeleted"| Deleted
    
    Created --> AddToMap
    Deleted --> RemoveFromMap
    
    AddToMap -.stores.-> EntityMap["entities map<br/>[entity.ID()]entity"]
```

This callback:
1. Receives entity lifecycle notifications from the sendtables system
2. Checks the operation type (created or deleted)
3. Adds newly created entities to `gameState.entities[e.ID()]`
4. Removes deleted entities from the map

**Sources:** [pkg/demoinfocs/net_messages.go:13-21]()

## Registering Custom Net Message Handlers

Users can register custom handlers for any network message type using `RegisterNetMessageHandler`. This is documented in detail in [Custom Message Handling](#5.5).

### Handler Registration Pattern

```mermaid
graph LR
    Parser["Parser"]
    RegMethod["RegisterNetMessageHandler"]
    
    UserFunc["User Handler Function"]
    MsgType["Message Type<br/>(protobuf message)"]
    
    MsgQueue["Message Queue"]
    Dispatch["godispatch<br/>Message Dispatcher"]
    
    Parser --> RegMethod
    RegMethod -.registers.-> UserFunc
    UserFunc -.typed for.-> MsgType
    
    MsgQueue --> Dispatch
    Dispatch --> UserFunc
```

The registration process:
1. User calls `parser.RegisterNetMessageHandler(handler)` with a typed function
2. The handler function signature must accept a pointer to a protobuf message type
3. When that message type is encountered, the handler is invoked
4. Multiple handlers can be registered for the same message type

Example handler function signatures:
- `func(*msg.CSVCMsg_ServerInfo)`
- `func(*msg.CSVCMsg_VoiceData)`
- `func(*msg.CNETMsg_SetConVar)`

**Sources:** [pkg/demoinfocs/net_messages.go:1-113]()

## Debug Support

When the `debugdemoinfocs` build tag is enabled, additional debug output is available for network messages.

Debug variables in [pkg/demoinfocs/debug_on.go:24-27]():
- `debugGameEvents` - Controls game event debug output (default: `yes`)
- `debugServerClasses` - Controls server class debug output (default: `no`)

These can be overridden at build time using ldflags:
```bash
go run -tags debugdemoinfocs \
  -ldflags="-X 'github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs.debugGameEvents=YES'" \
  examples/print-events/print_events.go -demo example.dem
```

**Sources:** [pkg/demoinfocs/debug_on.go:1-81]()

---

# Page: String Tables

# String Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/demoinfocs/debug_on.go](pkg/demoinfocs/debug_on.go)
- [pkg/demoinfocs/demoinfocs_test.go](pkg/demoinfocs/demoinfocs_test.go)
- [pkg/demoinfocs/net_messages.go](pkg/demoinfocs/net_messages.go)
- [pkg/demoinfocs/parser.go](pkg/demoinfocs/parser.go)
- [pkg/demoinfocs/parsing.go](pkg/demoinfocs/parsing.go)
- [pkg/demoinfocs/s2_commands.go](pkg/demoinfocs/s2_commands.go)
- [pkg/demoinfocs/stringtables.go](pkg/demoinfocs/stringtables.go)

</details>



String tables are dynamic data structures in Source 2 demos that store frequently changing information such as player metadata, entity default values, and resource identifiers. The parser processes string tables to populate game state with player information, establish entity baselines, and resolve references to game resources.

For information about entity property systems and how entity baselines are used, see [Entity and Property System](#3.3). For details on network message handling, see [Network Messages](#5.3).

## Overview

String tables provide a mechanism for storing structured data that can be efficiently updated throughout a demo. Each string table consists of named entries where the string serves as a key and the associated data contains structured information relevant to that table's purpose.

The parser handles three critical string tables:

| Table Name | Constant | Purpose |
|------------|----------|---------|
| `userinfo` | `stNameUserInfo` | Stores player identity and connection metadata |
| `instancebaseline` | `stNameInstanceBaseline` | Contains default property values for entity classes |
| `modelprecache` | `stNameModelPreCache` | Maps model indices to resource paths for weapon identification |

Sources: [pkg/demoinfocs/stringtables.go:23-27]()

## String Table Processing Architecture

In Source 2 demos, string tables arrive through three distinct channels, all converging on `processStringTable()` for unified entry processing.

**String Table Processing Flow in Source 2**

```mermaid
graph TB
    subgraph "Demo Stream Messages"
        CDemoFullPacket["CDemoFullPacket\n(periodic snapshot every ~1800 ticks)"]
        CSVCMsgCreate["CSVCMsg_CreateStringTable\n(SVC message in CDemoPacket)"]
        CSVCMsgUpdate["CSVCMsg_UpdateStringTable\n(SVC message in CDemoPacket)"]
    end

    subgraph "Parser Handlers (stringtables.go)"
        handleStringTables["handleStringTables()\n*msg.CDemoStringTables"]
        handleCreate["handleCreateStringTable()\n*msg.CSVCMsg_CreateStringTable"]
        handleUpdate["handleUpdateStringTable()\n*msg.CSVCMsg_UpdateStringTable"]
        processStringTable["processStringTable()\nunified entry processor"]
    end

    subgraph "Table-Specific Processing"
        parseUserInfo["parseUserInfo()\nprotobuf CMsgPlayerInfo (S2)"]
        setRawPlayer["setRawPlayer()\nstore + dispatch"]
        setInstanceBaseline["stParser.SetInstanceBaseline()\nstore entity defaults"]
        modelPrecacheAppend["modelPreCache append\nstore model paths"]
    end

    subgraph "Downstream Effects"
        updatePlayer["updatePlayerFromRawIfExists()\nupdate Player entities"]
        bindEntities["entity baseline binding\napplied at entity creation"]
        identifyWeapons["processModelPreCacheUpdate()\ngrenade model mapping"]
    end

    subgraph "Events Dispatched"
        EvStringTableCreated["events.StringTableCreated"]
        EvPlayerInfo["events.PlayerInfo"]
        EvPlayerNameChange["events.PlayerNameChange"]
        EvSTUpdate["events.StringTablePlayerUpdateApplied"]
    end

    CDemoFullPacket -->|"StringTable field queued\nto msgDispatcher"| handleStringTables
    CSVCMsgCreate --> handleCreate
    CSVCMsgUpdate --> handleUpdate

    handleStringTables -->|"instancebaseline / userinfo only"| setInstanceBaseline
    handleStringTables -->|"userinfo only"| parseUserInfo

    handleCreate -->|"userinfo / instancebaseline\n/ modelprecache"| processStringTable
    handleUpdate -->|"creates synthetic\nCSVCMsg_CreateStringTable"| processStringTable

    processStringTable -->|"stNameUserInfo"| parseUserInfo
    processStringTable -->|"stNameInstanceBaseline"| setInstanceBaseline
    processStringTable -->|"stNameModelPreCache"| modelPrecacheAppend

    parseUserInfo --> setRawPlayer
    setRawPlayer --> updatePlayer
    setRawPlayer --> EvPlayerInfo
    updatePlayer --> EvPlayerNameChange
    updatePlayer --> EvSTUpdate

    handleCreate --> EvStringTableCreated

    setInstanceBaseline --> bindEntities
    modelPrecacheAppend --> identifyWeapons
```

Sources: [pkg/demoinfocs/stringtables.go:140-189](), [pkg/demoinfocs/stringtables.go:336-377](), [pkg/demoinfocs/stringtables.go:436-509](), [pkg/demoinfocs/parsing.go:341-351]()

### Message Priority

Within each `CDemoPacket`, string table messages are sorted and dispatched before most other message types. The `pendingMessage.priority()` method assigns `svc_CreateStringTable` and `svc_UpdateStringTable` a priority of `-10` (the highest; lower values run first), while `svc_PacketEntities` gets `+5`. This ensures entity baselines and player info are current before entity state updates are applied.

| Message Type | Priority Value |
|---|---|
| `svc_CreateStringTable` | `-10` |
| `svc_UpdateStringTable` | `-10` |
| `net_Tick` | `-10` |
| Default (all others) | `0` |
| `svc_PacketEntities` | `+5` |

Sources: [pkg/demoinfocs/s2_commands.go:280-298]()

## String Table Data Structures

String tables are received as protocol buffer messages and stored internally for reference. The parser maintains a collection of all created string tables for handling subsequent updates.

```mermaid
classDiagram
    class CSVCMsg_CreateStringTable {
        +string Name
        +int32 NumEntries
        +bool UserDataFixedSize
        +int32 UserDataSize
        +int32 UserDataSizeBits
        +bytes StringData
    }
    
    class CSVCMsg_UpdateStringTable {
        +int32 TableId
        +int32 NumChangedEntries
        +bytes StringData
    }
    
    class parser {
        +map~int~*CSVCMsg_CreateStringTable stringTables
        +map~int~*PlayerInfo rawPlayers
        +[]string modelPreCache
        -parseStringTables()
        -parseSingleStringTable(name)
        -handleCreateStringTable(tab)
        -handleUpdateStringTable(tab)
        -processStringTable(tab)
        -setRawPlayer(index, player)
    }
    
    class PlayerInfo {
        +int UserID
        +string Name
        +string GUID
        +uint64 XUID
        +bool IsFakePlayer
        +bool IsHltv
    }
    
    class sendTableParser {
        +SetInstanceBaseline(classID, data)
    }
    
    parser --> CSVCMsg_CreateStringTable : stores
    parser --> PlayerInfo : maintains
    parser --> sendTableParser : delegates
    CSVCMsg_UpdateStringTable --> parser : updates
```

**String Table Data Model**: The parser stores string tables and their data, maintaining player information and model precache while delegating instance baseline storage to the sendtable parser.

Sources: [pkg/demoinfocs/parser.go:134](), [pkg/demoinfocs/parser.go:129](), [pkg/demoinfocs/common/playerinfo.go]()

## userinfo String Table

The `userinfo` string table contains player connection and identity metadata. Each entry is keyed by a numeric player index and contains serialized player information.

### Player Information Parsing (Source 2)

In Source 2 demos, userinfo entries contain a serialized `CMsgPlayerInfo` protobuf message. The function `parseUserInfo()` unmarshals this message and constructs a `common.PlayerInfo` value.

**userinfo Entry Processing (S2)**

```mermaid
graph LR
    subgraph "String Table Entry"
        EntryKey["Entry Key\nPlayer Index (string)"]
        EntryData["Entry Data\nprotobuf CMsgPlayerInfo bytes"]
    end

    subgraph "parseUserInfo() - stringtables.go"
        Unmarshal["proto.Unmarshal()\nCMsgPlayerInfo"]
        Construct["common.PlayerInfo{}\nXUID, Name, UserID\nIsFakePlayer, IsHltv"]
        POVCheck["POV demo detection\nrecordingPlayerSlot"]
    end

    subgraph "setRawPlayer() - stringtables.go"
        RawPlayers["parser.rawPlayers\nmap[int]*common.PlayerInfo"]
        UpdatePlayer["updatePlayerFromRawIfExists()"]
    end

    subgraph "gameState"
        PlayersByEntityID["playersByEntityID\nmap[int]*common.Player"]
        PlayersBySteamID["playersBySteamID32\nmap[uint32]*common.Player"]
    end

    EntryKey --> parseUserInfo
    EntryData --> Unmarshal
    Unmarshal --> Construct
    Construct --> POVCheck
    POVCheck --> setRawPlayer
    setRawPlayer --> RawPlayers
    setRawPlayer --> UpdatePlayer
    UpdatePlayer --> PlayersByEntityID
    UpdatePlayer --> PlayersBySteamID
```

Fields populated from `CMsgPlayerInfo` in Source 2 demos:

| Field | Source | Note |
|-------|--------|------|
| `XUID` | `userInfo.GetXuid()` | 64-bit Steam ID |
| `Name` | `userInfo.GetName()` | Display name |
| `UserID` | `userInfo.GetUserid()` | Session user ID |
| `IsFakePlayer` | `userInfo.GetFakeplayer()` | Bot indicator |
| `IsHltv` | `userInfo.GetIshltv()` | GOTV indicator |
| `GUID`, `FriendsID`, etc. | — | Not available in CS2 demos; set to zero values |

Entries with both `XUID == 0` and `Name == ""` are empty slots (unused player slots) and are skipped.

The `parsePlayerInfo()` function ([pkg/demoinfocs/stringtables.go:379-410]()) is an alternative binary-format deserializer used by the legacy `parseSingleStringTable()` path, which reads player info from a raw bitstream rather than protobuf. This path is not active for Source 2 demos.

Sources: [pkg/demoinfocs/stringtables.go:466-509](), [pkg/demoinfocs/stringtables.go:125-138](), [pkg/demoinfocs/stringtables.go:379-410]()

### Player State Synchronization

When userinfo entries arrive, `setRawPlayer()` stores the raw info and immediately attempts to synchronize with any `common.Player` entity already created through entity messages (`playersByEntityID`). This two-way synchronization handles the case where string table data and entity creation arrive in different orders.

**Player Update Synchronization**

```mermaid
sequenceDiagram
    participant ST as "String Table Update"
    participant P as "parser.setRawPlayer()"
    participant RP as "parser.rawPlayers"
    participant GS as "gameState.playersByEntityID"
    participant PL as "common.Player"
    participant ED as "eventDispatcher"

    ST->>P: "userinfo entry (index, PlayerInfo)"
    P->>RP: "rawPlayers[index] = &player"
    P->>P: "updatePlayerFromRawIfExists(index)"
    P->>GS: "Lookup playersByEntityID[index+1]"

    alt "Player entity exists"
        GS-->>P: "return *common.Player"
        P->>PL: "pl.Name, pl.SteamID64, pl.IsBot updated"
        P->>GS: "indexPlayerBySteamID(pl)"
        alt "Name changed"
            P->>ED: "events.PlayerNameChange{}"
        end
        P->>ED: "events.StringTablePlayerUpdateApplied{}"
    else "Player entity not yet created"
        P->>P: "deferred: entity creation will call\nupdatePlayerFromRawIfExists later"
    end

    P->>ED: "events.PlayerInfo{Index, Info}"
```

Sources: [pkg/demoinfocs/stringtables.go:42-69](), [pkg/demoinfocs/stringtables.go:125-138]()

## instancebaseline String Table

The `instancebaseline` string table stores default property values for entity classes. When a new entity is created, the parser applies the baseline for its server class to initialize properties before applying entity-specific updates. This reduces bandwidth by only transmitting changed properties.

Each entry in the instancebaseline table is keyed by the server class ID (as a decimal string). Entries whose keys match the pattern `^\d+:\d+$` (a class:serializer format used internally) are skipped; only plain numeric class IDs are stored.

```mermaid
graph TB
    subgraph "String Table"
        BaselineEntry["Entry Key: ClassID<br/>Entry Data: Serialized props"]
    end
    
    subgraph "Parser"
        processStringTable["processStringTable()<br/>Detect instancebaseline"]
        extractClassID["Parse ClassID from key"]
        storeBaseline["stParser.SetInstanceBaseline()"]
    end
    
    subgraph "Entity Creation"
        CreateEntity["Entity Created<br/>e.g., CCSPlayerPawn"]
        LookupBaseline["Lookup baseline for classID"]
        ApplyBaseline["Apply baseline properties"]
        ApplyUpdates["Apply entity-specific updates"]
    end
    
    subgraph "SendTable Parser"
        BaselineStore["Stored baselines<br/>map[classID]data"]
        Deserialize["Deserialize property data"]
    end
    
    BaselineEntry --> processStringTable
    processStringTable --> extractClassID
    extractClassID --> storeBaseline
    storeBaseline --> BaselineStore
    
    CreateEntity --> LookupBaseline
    LookupBaseline --> BaselineStore
    BaselineStore --> ApplyBaseline
    ApplyBaseline --> Deserialize
    Deserialize --> ApplyUpdates
```

**instancebaseline Usage**: Baselines are stored during string table processing and applied when entities are created, providing default values before entity-specific updates.

The sendtable parser ([pkg/demoinfocs/sendtables/sendtablescs2]()) manages the storage and application of instance baselines, ensuring that entity properties start with correct default values.

Sources: [pkg/demoinfocs/stringtables.go:96-102](), [pkg/demoinfocs/parser.go:27-36]()

## modelprecache String Table

The `modelprecache` string table maps model indices to model resource paths. This is critical for weapon identification, particularly for distinguishing between weapons that share the same item definition index but have different models (e.g., P2000 vs USP-S, M4A4 vs M4A1-S).

### Model-Based Weapon Identification

```mermaid
graph TB
    subgraph "String Table"
        ModelEntry["Entry Key: Index<br/>Entry Value: Model path"]
        ExampleEntry["'42': 'models/weapons/v_pist_223.mdl'"]
    end
    
    subgraph "Parser Storage"
        modelPreCache["parser.modelPreCache<br/>[]string indexed by model"]
    end
    
    subgraph "Weapon Binding"
        WeaponEntity["Equipment Entity Created"]
        GetModelIndex["entity.Property('m_nModelIndex')"]
        LookupPath["modelPreCache[modelIndex]"]
        CheckAlternative["Check for alternative weapon"]
    end
    
    subgraph "Equipment Mapping"
        P2000["Equipment Type: P2000"]
        USP["Equipment Type: USP"]
        M4A4["Equipment Type: M4A4"]
        M4A1["Equipment Type: M4A1-S"]
    end
    
    ModelEntry --> modelPreCache
    ExampleEntry --> modelPreCache
    
    WeaponEntity --> GetModelIndex
    GetModelIndex --> LookupPath
    LookupPath --> CheckAlternative
    
    CheckAlternative -->|Contains '_pist_223'| USP
    CheckAlternative -->|No match| P2000
    CheckAlternative -->|Contains '_rif_m4a1_s'| M4A1
    CheckAlternative -->|No match| M4A4
```

**modelprecache Weapon Identification**: Model paths are used to distinguish alternative weapons that share item definition indices, enabling accurate weapon type detection.

The parser performs string matching on model paths to detect specific weapon variants:

| Base Weapon | Model String | Alternative Weapon |
|-------------|--------------|-------------------|
| P2000 | `_pist_223` | USP-S |
| M4A4 | `_rif_m4a1_s` | M4A1-S |
| P250 | `_pist_cz_75` | CZ75-Auto |
| Desert Eagle | `_pist_revolver` | R8 Revolver |
| MP7 | `_smg_mp5sd` | MP5-SD |

This mapping is performed in the `bindWeapon` function, which checks the `OriginalString` field (populated from modelprecache) to determine the correct equipment type.

Sources: [pkg/demoinfocs/stringtables.go:104-106](), [pkg/demoinfocs/datatables.go:946-996]()

### Grenade Model Identification (Source 2)

For Source 2 demos, the modelprecache is also used to identify grenade types from their projectile entities. This is necessary because grenade projectiles are created with a generic class that doesn't directly indicate the grenade type.

```mermaid
graph LR
    subgraph "Grenade Projectile Creation"
        ProjEntity["GrenadeProjectile Entity"]
        ModelHandle["Property: CBodyComponent.m_hModel"]
    end
    
    subgraph "Model Resolution"
        equipmentTypePerModel["parser.equipmentTypePerModel<br/>map[uint64]EquipmentType"]
        LookupType["Lookup grenade type by model"]
    end
    
    subgraph "Grenade Types"
        Flash["EqFlash"]
        HE["EqHE"]
        Smoke["EqSmoke"]
        Molotov["EqMolotov/EqIncendiary"]
        Decoy["EqDecoy"]
    end
    
    ProjEntity --> ModelHandle
    ModelHandle --> LookupType
    LookupType --> equipmentTypePerModel
    equipmentTypePerModel --> Flash
    equipmentTypePerModel --> HE
    equipmentTypePerModel --> Smoke
    equipmentTypePerModel --> Molotov
    equipmentTypePerModel --> Decoy
```

**Grenade Type Resolution**: Grenade projectiles are identified by looking up their model handle in the equipmentTypePerModel map, populated during weapon entity creation.

When a weapon entity is created and its equipment type is determined, the parser stores the mapping from model handle to equipment type. This mapping is later used when grenade projectile entities are created to determine what type of grenade was thrown.

Sources: [pkg/demoinfocs/parser.go:133](), [pkg/demoinfocs/datatables.go:675-687](), [pkg/demoinfocs/datatables.go:827-862]()

## String Table Operations

### Creation

String tables are created via `CSVCMsg_CreateStringTable` SVC messages embedded in `CDemoPacket` or `CDemoSignonPacket` frames. The handler `handleCreateStringTable()` processes the message, routes relevant tables through `processStringTable()`, stores the table in `parser.stringTables` (indexed by arrival order), and dispatches `events.StringTableCreated`.

Only three table names trigger active processing: `userinfo`, `instancebaseline`, and `modelprecache`. All other tables are stored but their entries are not parsed.

**`handleCreateStringTable()` Dispatch Flow**

```mermaid
sequenceDiagram
    participant DemoPacket as "CDemoPacket / CDemoSignonPacket"
    participant Dispatcher as "msgDispatcher"
    participant Handler as "handleCreateStringTable()\nstringtables.go:172"
    participant ProcessST as "processStringTable()\nstringtables.go:336"
    participant ED as "eventDispatcher"

    DemoPacket->>Dispatcher: "CSVCMsg_CreateStringTable"
    Dispatcher->>Handler: "tab *msg.CSVCMsg_CreateStringTable"
    Handler->>Handler: "switch tab.GetName()"

    alt "userinfo / instancebaseline / modelprecache"
        Handler->>ProcessST: "processStringTable(tab)"
        ProcessST->>ProcessST: "parseStringTable() -> []stringTableItem"
        ProcessST->>ProcessST: "dispatch per item to parseUserInfo\nor SetInstanceBaseline\nor modelPreCache append"
    end

    Handler->>Handler: "parser.stringTables = append(..., tab)"
    Handler->>ED: "events.StringTableCreated{TableName}"
```

Sources: [pkg/demoinfocs/stringtables.go:172-189](), [pkg/demoinfocs/stringtables.go:336-377](), [pkg/demoinfocs/parser.go:561-562]()

### Updates

`CSVCMsg_UpdateStringTable` messages carry the `TableId` (an index into `parser.stringTables`), the number of changed entries, and the new entry data. The handler `handleUpdateStringTable()` synthesizes a `CSVCMsg_CreateStringTable` value — copying metadata from the original creation message — and routes it through `processStringTable()`, reusing the same parsing logic.

Updates are only processed for `userinfo`, `instancebaseline`, and `modelprecache`. Other table IDs result in a no-op (only the three active table types trigger `processStringTable`).

**`handleUpdateStringTable()` Dispatch Flow**

```mermaid
graph TB
    UpdateMsg["CSVCMsg_UpdateStringTable\nTableId + NumChangedEntries + StringData"]
    LookupTable["parser.stringTables[tab.GetTableId()]"]
    CheckName["switch cTab.GetName()"]
    CreateFake["synthetic CSVCMsg_CreateStringTable{\nName, NumEntries: tab.NumChangedEntries,\nUserDataFixedSize, Flags,\nStringData: tab.StringData\n}"]
    ProcessTable["processStringTable()\nstringtables.go:336"]
    Skip["no-op\n(table not in active set)"]

    UpdateMsg --> LookupTable
    LookupTable -->|"ID out of range"| Noop["return (missing table)"]
    LookupTable -->|"found"| CheckName
    CheckName -->|"userinfo / instancebaseline / modelprecache"| CreateFake
    CheckName -->|"other"| Skip
    CreateFake --> ProcessTable
```

Sources: [pkg/demoinfocs/stringtables.go:140-169]()

### Periodic Snapshots via CDemoStringTables

`CDemoFullPacket` messages contain a `StringTable` field of type `*CDemoStringTables` which carries a full snapshot of certain string tables approximately every 1800 demo ticks. In `parsing.go`, when a `CDemoFullPacket` is parsed, its `StringTable` is queued directly into the message dispatcher, where `handleStringTables()` receives it.

`handleStringTables()` processes only `instancebaseline` and `userinfo` entries from these snapshots — directly calling `stParser.SetInstanceBaseline()` or `parseUserInfo()` without going through `processStringTable()`. Entries that already exist in `parser.rawPlayers` are skipped.

Sources: [pkg/demoinfocs/stringtables.go:436-464](), [pkg/demoinfocs/parsing.go:341-351](), [pkg/demoinfocs/parser.go:571]()

## Integration with Game State

String tables bridge the demo protocol and high-level game state. The data they contain populates and updates several components of the parser and `gameState` structures:

| String Table | Populated Structure | Integration Point |
|---|---|---|
| `userinfo` | `parser.rawPlayers` | [pkg/demoinfocs/stringtables.go:125-138]() |
| `userinfo` | `gameState.playersByEntityID` (via sync) | [pkg/demoinfocs/stringtables.go:42-69]() |
| `userinfo` | `gameState.playersBySteamID32` (via index) | [pkg/demoinfocs/stringtables.go:55-57]() |
| `instancebaseline` | `sendTableParser` baseline store | [pkg/demoinfocs/stringtables.go:368]() |
| `modelprecache` | `parser.modelPreCache` | [pkg/demoinfocs/stringtables.go:340-342]() |
| `modelprecache` | `parser.grenadeModelIndices` | [pkg/demoinfocs/stringtables.go:422-430]() |

The separation between `rawPlayers` (populated from `userinfo`) and `playersByEntityID` (populated from entity messages) allows the parser to handle both sources of player data and synchronize them when both are available. This is important when player information arrives before player entities are created, or vice versa.

Sources: [pkg/demoinfocs/stringtables.go:42-69](), [pkg/demoinfocs/stringtables.go:125-138](), [pkg/demoinfocs/parser.go:126-135]()

## Error Handling and Edge Cases

String table parsing includes several safeguards for malformed or unexpected data:

1. **Missing Tables**: Update messages referencing non-existent table IDs are silently skipped rather than causing errors
2. **Oversized Strings**: A safety check prevents parsing strings longer than 100 characters (Roy's limit) to avoid potential exploits or corrupted data
3. **Compressed Data**: String table data may be compressed using Snappy; decompression errors trigger parser warnings
4. **Partial Player Information**: Players may have incomplete userinfo data initially; the parser handles missing XUID values by attempting conversion from GUID

The parser dispatches `ParserWarn` events for string table parsing failures, allowing applications to log issues without terminating parsing:

```mermaid
graph TD
    ParseError["String Table Parse Error"]
    CheckType{Error Type}
    
    ParseError --> CheckType
    CheckType -->|Missing Table| Skip["Skip update<br/>Continue parsing"]
    CheckType -->|Compression Error| WarnEvent["Dispatch ParserWarn<br/>WarnTypeStringTableParsingFailure"]
    CheckType -->|Invalid Data| SkipEntry["Skip entry<br/>Continue with next"]
    
    WarnEvent --> Continue["Continue parsing"]
    Skip --> Continue
    SkipEntry --> Continue
```

**Error Handling Strategy**: String table errors are handled gracefully through skipping problematic data and dispatching warnings, preventing parse failures from corrupt or unexpected table data.

Sources: [pkg/demoinfocs/stringtables.go:71-80](), [pkg/demoinfocs/stringtables.go:140-177](), [pkg/demoinfocs/stringtables.go:364-390]()

---

# Page: Custom Message Handling

# Custom Message Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/entities/README.md](examples/entities/README.md)
- [examples/entities/entities.go](examples/entities/entities.go)
- [examples/net-messages/README.md](examples/net-messages/README.md)
- [examples/net-messages/netmessages.go](examples/net-messages/netmessages.go)
- [examples/print-events/print_events.go](examples/print-events/print_events.go)
- [pkg/demoinfocs/debug_on.go](pkg/demoinfocs/debug_on.go)
- [pkg/demoinfocs/demoinfocs_test.go](pkg/demoinfocs/demoinfocs_test.go)
- [pkg/demoinfocs/net_messages.go](pkg/demoinfocs/net_messages.go)
- [pkg/demoinfocs/parser.go](pkg/demoinfocs/parser.go)
- [pkg/demoinfocs/parsing.go](pkg/demoinfocs/parsing.go)
- [pkg/demoinfocs/stringtables.go](pkg/demoinfocs/stringtables.go)

</details>



This page explains how to extend the parser to handle network message types that are not decoded by default, using `ParserConfig.AdditionalNetMessageCreators`. This covers the configuration and handler registration steps needed to receive and inspect arbitrary protobuf net-messages embedded in demo packets.

For general documentation on `RegisterNetMessageHandler` and the messages already handled out-of-the-box, see [Network Messages](#5.3). For the protobuf message definitions themselves, see [Protocol Buffer Messages](#5.2).

---

## Background: Default vs. Custom Messages

During parsing, each demo frame contains one or more network packets (`CDemoPacket` or `CDemoFullPacket`). Each packet contains a stream of individual net-messages, each identified by a numeric message ID.

The parser has built-in handlers for a fixed set of these message IDs — game events, string tables, server info, entity updates, etc. Any message ID not in that set is logged as "UnhandledMessage" when running with the `debugdemoinfocs` build tag (see below), and its payload is discarded.

`AdditionalNetMessageCreators` is the mechanism for telling the parser how to decode additional message types, so they can then be received by handlers registered via `RegisterNetMessageHandler`.

**This is a beta feature and may change without notice.**

---

## Key Types

### `NetMessageCreator`

Defined in [pkg/demoinfocs/parser.go:142]():

```
type NetMessageCreator func() proto.Message
```

A `NetMessageCreator` is a factory function that returns a new (empty) protobuf message instance. The parser calls this function to allocate the message struct before unmarshalling the raw bytes into it.

### `ParserConfig.AdditionalNetMessageCreators`

Defined in [pkg/demoinfocs/parser.go:487]():

```
AdditionalNetMessageCreators map[int]NetMessageCreator
```

This map associates numeric message IDs (the IDs seen in debug output) to `NetMessageCreator` functions. The parser stores this map at [pkg/demoinfocs/parser.go:579]() and consults it for any message ID that is not handled internally.

---

## How the Pipeline Works

The diagram below shows how a custom message travels from raw bytes in a demo packet to a user-registered handler.

**Custom Net-Message Dispatch Pipeline**

```mermaid
flowchart TD
    A["parseFrame()"] --> B["CDemoPacket / CDemoFullPacket"]
    B --> C["handleDemoPacket()"]
    C --> D{"message ID in\nbuilt-in handlers?"}
    D -- "yes" --> E["built-in handler\n(e.g. handleGameEvent)"]
    D -- "no" --> F{"message ID in\nadditionalNetMessageCreators?"}
    F -- "no" --> G["payload discarded\n(UnhandledMessage in debug)"]
    F -- "yes" --> H["NetMessageCreator()\ncalled to allocate struct"]
    H --> I["proto.Unmarshal into struct"]
    I --> J["msgDispatcher.Dispatch(msg)"]
    J --> K["RegisterNetMessageHandler callbacks"]
```

Sources: [pkg/demoinfocs/parsing.go:218-357](), [pkg/demoinfocs/parser.go:96-137](), [pkg/demoinfocs/parser.go:282-291]()

---

## Discovering Unhandled Messages

The `debugdemoinfocs` build tag enables verbose debug output. Setting the `debugUnhandledMessages` linker variable to `YES` causes the parser to print every message ID it does not handle.

Run your program like this:

```
go run myprogram.go \
  -tags debugdemoinfocs \
  -ldflags '-X github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs.debugUnhandledMessages=YES' \
  | grep "UnhandledMessage" | sort | uniq -c
```

Sample output (from [examples/net-messages/README.md:1-25]()):

| Count | ID | Name |
|-------|----|------|
| 1 | 10 | svc_ClassInfo |
| 9651 | 17 | svc_Sounds |
| 227 | 21 | svc_BSPDecal |
| 12705 | 27 | svc_TempEntities |
| 85308 | 4 | net_Tick |

The ID column is what you use as the key in `AdditionalNetMessageCreators`. The name column helps you find the corresponding protobuf message type in the `msg` package.

Sources: [pkg/demoinfocs/debug_on.go:1-82](), [examples/net-messages/README.md:1-25]()

---

## Configuration and Registration

**Mapping of concepts to code entities:**

```mermaid
classDiagram
    class ParserConfig {
        +AdditionalNetMessageCreators map~int~NetMessageCreator
        +MsgQueueBufferSize int
    }
    class NetMessageCreator {
        <<type>>
        +func() proto.Message
    }
    class parser {
        +additionalNetMessageCreators map~int~NetMessageCreator
        +msgDispatcher Dispatcher
        +RegisterNetMessageHandler(handler any) HandlerIdentifier
        +UnregisterNetMessageHandler(id HandlerIdentifier)
    }
    class Dispatcher {
        +RegisterHandler(handler any) HandlerIdentifier
    }
    ParserConfig --> NetMessageCreator : "values in map"
    parser --> ParserConfig : "initialized from"
    parser --> Dispatcher : "dispatches via msgDispatcher"
```

Sources: [pkg/demoinfocs/parser.go:471-514](), [pkg/demoinfocs/parser.go:96-137](), [pkg/demoinfocs/parser.go:282-291]()

### Step 1 — Identify the message ID and protobuf type

Use the debug output above to find the integer ID. Then find the corresponding type in the `msg` package. For example, `svc_BSPDecal` (ID 21) maps to `msg.CSVCMsg_BSPDecal`. The `SVC_Messages` enum in the `msg` package provides named constants:

```
int(msg.SVC_Messages_svc_BSPDecal)  // equals 21
```

### Step 2 — Populate `AdditionalNetMessageCreators`

Create a `ParserConfig` starting from `DefaultParserConfig` and add your creators:

```
cfg := demoinfocs.DefaultParserConfig
cfg.AdditionalNetMessageCreators = map[int]demoinfocs.NetMessageCreator{
    int(msg.SVC_Messages_svc_BSPDecal): func() proto.Message {
        return new(msg.CSVCMsg_BSPDecal)
    },
}
p := demoinfocs.NewParserWithConfig(f, cfg)
```

Each entry maps a message ID to a zero-argument factory function returning a `proto.Message`. The parser will call this function every time it encounters that ID and unmarshal the raw bytes into the returned struct.

Sources: [examples/net-messages/netmessages.go:21-28](), [pkg/demoinfocs/parser.go:482-487]()

### Step 3 — Register a handler

Use `RegisterNetMessageHandler` with a function that accepts a pointer to the concrete message type:

```
p.RegisterNetMessageHandler(func(m *msg.CSVCMsg_BSPDecal) {
    fmt.Printf("bullet decal at x=%f y=%f z=%f\n",
        m.Pos.GetX(), m.Pos.GetY(), m.Pos.GetZ())
})
```

The dispatcher matches the handler to messages by their concrete Go type. No message ID is specified here — the type is enough for the dispatch system to route correctly.

Sources: [examples/net-messages/netmessages.go:31-34](), [pkg/demoinfocs/parser.go:282-284]()

---

## Complete Example: BSPDecal

The full working example is at [examples/net-messages/netmessages.go:1-46]().

The example:
1. Opens a demo file.
2. Builds a `ParserConfig` with `AdditionalNetMessageCreators` mapping `svc_BSPDecal` (ID 21) to a `CSVCMsg_BSPDecal` factory.
3. Creates the parser with `NewParserWithConfig`.
4. Registers a `*msg.CSVCMsg_BSPDecal` handler that prints coordinates.
5. Calls `ParseToEnd`.

The output is one line per bullet decal placement in the demo, e.g.:

```
bullet decal at x=-2046.000000 y=401.000000 z=1879.000000
bullet decal at x=397.903992 y=-1208.000000 z=1855.219971
```

---

## Multiple Custom Messages

`AdditionalNetMessageCreators` accepts any number of entries. The test suite demonstrates registering `CNETMsg_Tick` (ID 4) alongside normal parser configuration:

```
AdditionalNetMessageCreators: map[int]demoinfocs.NetMessageCreator{
    4: func() proto.Message { return new(msg.CNETMsg_Tick) },
},
```

Sources: [pkg/demoinfocs/demoinfocs_test.go:56-61](), [pkg/demoinfocs/demoinfocs_test.go:164-167]()

---

## Handler Lifecycle

`RegisterNetMessageHandler` returns a `dp.HandlerIdentifier` that can be passed to `UnregisterNetMessageHandler` to stop receiving a particular message type:

```
var id dp.HandlerIdentifier
id = p.RegisterNetMessageHandler(func(tick *msg.CNETMsg_Tick) {
    fmt.Println("tick:", tick.Tick)
    p.UnregisterNetMessageHandler(id)
})
```

This pattern is used in the test suite at [pkg/demoinfocs/demoinfocs_test.go:164-167]() to handle exactly one tick message and then unsubscribe.

Sources: [pkg/demoinfocs/parser.go:282-291]()

---

## Summary Table

| Step | API | Location |
|------|-----|----------|
| Define factory function | `NetMessageCreator` (`func() proto.Message`) | [pkg/demoinfocs/parser.go:142]() |
| Register factories before parsing | `ParserConfig.AdditionalNetMessageCreators` | [pkg/demoinfocs/parser.go:487]() |
| Create parser with config | `NewParserWithConfig(r, cfg)` | [pkg/demoinfocs/parser.go:525]() |
| Receive decoded messages | `RegisterNetMessageHandler(func(*T))` | [pkg/demoinfocs/parser.go:282]() |
| Stop receiving | `UnregisterNetMessageHandler(id)` | [pkg/demoinfocs/parser.go:288]() |
| Discover available IDs | `debugdemoinfocs` build tag + `debugUnhandledMessages=YES` | [pkg/demoinfocs/debug_on.go:1-82]() |
| Find protobuf types | `msg.SVC_Messages_*` / `msg.NET_Messages_*` enums | `pkg/demoinfocs/msg/` |

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/common.go](examples/common.go)
- [examples/entities/README.md](examples/entities/README.md)
- [examples/entities/entities.go](examples/entities/entities.go)
- [examples/net-messages/README.md](examples/net-messages/README.md)
- [examples/net-messages/netmessages.go](examples/net-messages/netmessages.go)
- [examples/print-events/print_events.go](examples/print-events/print_events.go)
- [examples/voice-capture/README.md](examples/voice-capture/README.md)
- [examples/web-assembly/README.md](examples/web-assembly/README.md)

</details>



This page provides an overview of all available examples in the `examples/` directory of the repository, what each one demonstrates, and which API features it exercises. For deeper walkthroughs of individual examples, see sub-pages [6.1](#6.1), [6.2](#6.2), and [6.3](#6.3).

This page does not explain how the parser, event system, or entity system work internally. For those topics, see [Core Architecture](#3) and its sub-pages.

---

## Example Index

All examples are located under the `examples/` directory. Each is a standalone `main` package and accepts a demo file path via the `-demo` flag, parsed by `DemoPathFromArgs` in [examples/common.go:11-23]().

| Directory | Description | API Surface Used |
|---|---|---|
| `print-events` | Kills, round scores, chat, rank updates | `RegisterEventHandler`, `RegisterNetMessageHandler`, `GameState` |
| `heatmap` | Shot-position heatmap image | `RegisterEventHandler`, player position |
| `nade-trajectories` | Grenade trajectory map overlay | `RegisterEventHandler`, `GrenadeProjectile` trajectory |
| `voice-capture` | Extract player voice audio | Raw voice message parsing |
| `entities` | Low-level entity property tracking | `ServerClasses`, `Entity`, `Property`, `OnEntityCreated`, `OnUpdate` |
| `net-messages` | Custom protobuf net-message parsing | `AdditionalNetMessageCreators`, `RegisterNetMessageHandler` |
| `mocking` | Unit testing with the `fake` package | `fake.Parser`, `fake.GameState` |
| `web-assembly` | Run parser in a browser via WASM | Standard parser API compiled to WASM |

Sources: [examples/README.md:1-17]()

---

## How Examples Are Structured

Every example follows a common pattern:

1. Open a demo file using `os.Open` and `DemoPathFromArgs`.
2. Create a parser with `demoinfocs.NewParser` or `demoinfocs.NewParserWithConfig`.
3. Register event or net-message handlers before parsing.
4. Call `p.ParseToEnd()` to process the entire demo.

**Example flow diagram:**

```mermaid
flowchart TD
    A["os.Open(DemoPathFromArgs())"] --> B["demoinfocs.NewParser(f)"]
    B --> C["p.RegisterEventHandler(...)"]
    B --> D["p.RegisterNetMessageHandler(...)"]
    C --> E["p.ParseToEnd()"]
    D --> E
    E --> F["Handlers fire as events/messages are encountered"]
```

Sources: [examples/print-events/print_events.go:15-67](), [examples/entities/entities.go:15-47](), [examples/net-messages/netmessages.go:15-38](), [examples/common.go:11-23]()

---

## Basic Events Example (`print-events`)

Located at [examples/print-events/print_events.go]().

This is the most accessible starting point. It registers handlers for four event types and one net-message type, then calls `ParseToEnd`.

**Event types handled:**

| Handler type | Data accessed |
|---|---|
| `events.Kill` | `e.Killer`, `e.Victim`, `e.Weapon`, `e.IsHeadshot`, `e.PenetratedObjects` |
| `events.RoundEnd` | `e.Winner`, `p.GameState().TeamTerrorists()`, `p.GameState().TeamCounterTerrorists()` |
| `events.ChatMessage` | `e.Sender`, `e.Text` |
| `events.RankUpdate` | `e.SteamID32`, `e.RankOld`, `e.RankNew`, `e.RankChange` |
| `*msg.CSVCMsg_ServerInfo` (net msg) | `m.GetMapName()` |

The helper `formatPlayer` at [examples/print-events/print_events.go:70-83]() formats player names with their team prefix (`[T]` or `[CT]`).

**Note:** In the `events.RoundEnd` handler, scores from `TeamTerrorists().Score()` and `TeamCounterTerrorists().Score()` reflect the score *before* the round result is applied. See [examples/print-events/print_events.go:42-54]().

For a detailed walkthrough of this example, see [Basic Examples](#6.1).

Sources: [examples/print-events/print_events.go:1-89]()

---

## Visualization Examples (`heatmap`, `nade-trajectories`)

These examples collect positional data during parsing and render it as images. They demonstrate how to:

- Use `events.WeaponFire` or grenade-related events to gather position samples.
- Map in-game world coordinates to pixel coordinates on a map overview image.
- Write the result as an image to standard output.

Both rely on the same event-driven model as `print-events` but add a post-processing step that renders an output image.

For code-level details of these examples, see [Visualization Examples](#6.2).

---

## Entities Example (`entities`)

Located at [examples/entities/entities.go]().

This example demonstrates access to raw entity data that the high-level API does not expose directly. It uses `Parser.ServerClasses()` to find a specific server class by name, then registers callbacks on entity creation and property updates.

**Key call chain:**

```mermaid
flowchart LR
    A["events.DataTablesParsed handler"] --> B["p.ServerClasses().FindByName(\"CWeaponAWP\")"]
    B --> C["serverClass.OnEntityCreated(func(ent st.Entity))"]
    C --> D["ent.Property(\"m_hOwnerEntity\").OnUpdate(func(val st.PropertyValue))"]
    D --> E["p.GameState().Participants().FindByHandle64(val.UInt64())"]
```

The `events.DataTablesParsed` event must fire before `ServerClasses()` is usable. Property-update handlers registered inside an `OnEntityCreated` callback receive the initial property value immediately upon registration.

The example also reads `m_hPrevOwner` to determine who previously held the weapon:

[examples/entities/entities.go:23-44]()

To discover available server classes and their properties, use the `debugdemoinfocs` build tag with `debugServerClasses=YES`. This prints every server class and all its networked properties. See [examples/entities/README.md:5-9]() for the exact command.

For a detailed walkthrough, see [Advanced Examples](#6.3).

Sources: [examples/entities/entities.go:1-54](), [examples/entities/README.md:1-20]()

---

## Net-Messages Example (`net-messages`)

Located at [examples/net-messages/netmessages.go]().

This example shows how to parse protobuf net-messages that the parser does not handle by default. It configures `ParserConfig.AdditionalNetMessageCreators` with a factory for `CSVCMsg_BSPDecal`, then registers a typed handler to receive instances of that message.

**Configuration and handler registration:**

```mermaid
flowchart TD
    A["demoinfocs.DefaultParserConfig"] --> B["cfg.AdditionalNetMessageCreators[svc_BSPDecal] = func() proto.Message"]
    B --> C["demoinfocs.NewParserWithConfig(f, cfg)"]
    C --> D["p.RegisterNetMessageHandler(func(m *msg.CSVCMsg_BSPDecal))"]
    D --> E["p.ParseToEnd()"]
    E --> F["Handler prints x/y/z decal coordinates"]
```

The message type ID (`msg.SVC_Messages_svc_BSPDecal`) is used as the map key in `AdditionalNetMessageCreators`. To discover which unhandled message IDs exist in a given demo, use the `debugUnhandledMessages` debug flag described in [examples/net-messages/README.md:5-7]().

For a detailed walkthrough, see [Advanced Examples](#6.3). For the full custom message handling guide, see [Custom Message Handling](#5.5).

Sources: [examples/net-messages/netmessages.go:1-45](), [examples/net-messages/README.md:1-65]()

---

## Mocking Example (`mocking`)

This example demonstrates how to write unit tests for code that depends on the parser without needing a real `.dem` file. It uses the `fake` package, which provides `fake.Parser` and `fake.GameState` as controllable test doubles.

This pattern is useful for testing analysis logic in isolation. For details on how the fake package works, see [Testing and Mocking](#7.2).

---

## Voice Capture and WebAssembly Examples

These two examples have non-standard build requirements and are maintained in separate repositories:

| Example | Notes |
|---|---|
| `voice-capture` (CS2) | See [DandrewsDev/CS2VoiceData](). Requires additional dependencies. |
| `voice-capture` (CS:GO) | Maintained at [saiko-tech/csgo-demo-voice-capture-example](). Uses CGO. |
| `web-assembly` | Maintained at [markus-wa/demoinfocs-wasm](). Compiled to WASM targeting browsers/Node.js. |

Sources: [examples/voice-capture/README.md:1-12](), [examples/web-assembly/README.md:1-6]()

---

## Common Utilities

The `examples` package ([examples/common.go]()) provides shared utilities used by all examples:

| Function | Purpose |
|---|---|
| `DemoPathFromArgs()` | Parses the `-demo` flag and returns the file path |
| `RedirectStdout(f func())` | Redirects stdout to `/dev/null`; used in example tests to suppress image output |
| `checkError(err error)` | Panics on non-nil errors; used for simplified error handling in examples |

> **Note:** Error handling in these examples is intentionally simplified with `panic`. Do not use this pattern in production code.

Sources: [examples/common.go:1-52](), [examples/README.md:5-5]()

---

## Relationship Between Examples and Core API

The diagram below maps each example to the primary API types and functions it exercises.

```mermaid
flowchart LR
    PE["print-events"] --> REH["RegisterEventHandler"]
    PE --> RNMH["RegisterNetMessageHandler"]
    PE --> GS["GameState()"]

    HM["heatmap"] --> REH
    HM --> Player["Player.Position"]

    NT["nade-trajectories"] --> REH
    NT --> GP["GrenadeProjectile.Trajectory"]

    ENT["entities"] --> SC["Parser.ServerClasses()"]
    SC --> FBN["FindByName()"]
    FBN --> OEC["Entity.OnEntityCreated()"]
    OEC --> PROP["Entity.Property().OnUpdate()"]

    NM["net-messages"] --> ANC["ParserConfig.AdditionalNetMessageCreators"]
    ANC --> NPWC["NewParserWithConfig()"]
    NPWC --> RNMH

    MOCK["mocking"] --> FP["fake.Parser"]
    MOCK --> FGS["fake.GameState"]
```

Sources: [examples/README.md:7-17](), [examples/print-events/print_events.go:1-89](), [examples/entities/entities.go:1-54](), [examples/net-messages/netmessages.go:1-45]()

---

# Page: Basic Examples

# Basic Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/common.go](examples/common.go)
- [examples/entities/README.md](examples/entities/README.md)
- [examples/entities/entities.go](examples/entities/entities.go)
- [examples/entities/entities_test.go](examples/entities/entities_test.go)
- [examples/heatmap/heatmap_test.go](examples/heatmap/heatmap_test.go)
- [examples/map_metadata_test.go](examples/map_metadata_test.go)
- [examples/nade-trajectories/nade_trajectories_test.go](examples/nade-trajectories/nade_trajectories_test.go)
- [examples/net-messages/README.md](examples/net-messages/README.md)
- [examples/net-messages/netmessages.go](examples/net-messages/netmessages.go)
- [examples/net-messages/netmessages_test.go](examples/net-messages/netmessages_test.go)
- [examples/print-events/print_events.go](examples/print-events/print_events.go)
- [examples/print-events/print_events_test.go](examples/print-events/print_events_test.go)
- [examples/voice-capture/README.md](examples/voice-capture/README.md)
- [examples/web-assembly/README.md](examples/web-assembly/README.md)

</details>



This page demonstrates fundamental usage patterns for parsing CS2 and CS:GO demos, including event handler registration, game state access, and common output formatting. These examples provide the building blocks for most demo analysis applications.

For visualization techniques like heatmaps and trajectory plotting, see [Visualization Examples](#6.2). For advanced topics like entity property access and custom network message handling, see [Advanced Examples](#6.3).

## Overview of Example Patterns

The standard pattern for parsing demos is to open a file, create a `Parser` with `demoinfocs.NewParser`, register typed event handlers, and call `ParseToEnd`. The parser dispatches events to registered handlers as it processes each frame.

**Parser flow for the print-events example:**

```mermaid
flowchart LR
    DemoFile["Demo File (.dem)"] --> OpenFile["os.Open(path)"]
    OpenFile --> NewParser["demoinfocs.NewParser(reader)"]
    NewParser --> RegisterHandlers["RegisterEventHandler()\nRegisterNetMessageHandler()"]
    RegisterHandlers --> ParseToEnd["p.ParseToEnd()"]
    ParseToEnd --> Events["Events Dispatched"]

    Events --> KillHandler["func(events.Kill)"]
    Events --> RoundEndHandler["func(events.RoundEnd)"]
    Events --> ChatHandler["func(events.ChatMessage)"]
    Events --> RankHandler["func(events.RankUpdate)"]
    Events --> NetMsg["func(*msg.CSVCMsg_ServerInfo)"]

    KillHandler --> UserCode["User Logic (print, store, analyze)"]
    RoundEndHandler --> UserCode
    ChatHandler --> UserCode
    RankHandler --> UserCode
    NetMsg --> UserCode

    ParseToEnd -.-> GameState["p.GameState()"]
    GameState --> UserCode
```

Sources: [examples/print-events/print_events.go:1-90]()

## Running the Example

The print-events example is run from the command line with a `-demo` flag pointing to a `.dem` file:

```
go run print_events.go -demo /path/to/demo.dem
```

The `-demo` flag is parsed by `DemoPathFromArgs` in [examples/common.go:10-24](). Error handling throughout the examples uses a simple `checkError` that panics — see [examples/print-events/print_events.go:85-89]().

Sources: [examples/print-events/print_events.go:14-17](), [examples/common.go:10-24]()

## Kill Event Handler

The `events.Kill` struct is the most commonly used event in demo analysis. The handler at [examples/print-events/print_events.go:29-39]() formats and prints each kill, annotating headshots and wallbangs.

| Field | Type | Description |
|-------|------|-------------|
| `Killer` | `*common.Player` | Player who performed the kill |
| `Victim` | `*common.Player` | Player who was killed |
| `Weapon` | `*common.Equipment` | Weapon used |
| `IsHeadshot` | `bool` | Whether it was a headshot |
| `PenetratedObjects` | `int` | Number of objects shot through (wallbang) |

The handler checks `e.IsHeadshot` and `e.PenetratedObjects > 0` to append `(HS)` and `(WB)` suffixes respectively. Player names are formatted via `formatPlayer` — see the Helper Patterns section below.

Sources: [examples/print-events/print_events.go:29-39]()

## Direct Parser Instantiation

The print-events example uses `demoinfocs.NewParser` directly, which accepts any `io.Reader`. This gives full control over the parsing lifecycle.

**Parser creation and resource cleanup lifecycle:**

```mermaid
flowchart TD
    Open["os.Open(path)"] --> NewParser["demoinfocs.NewParser(reader)"]
    NewParser --> Register["p.RegisterEventHandler()\np.RegisterNetMessageHandler()"]
    Register --> Parse["p.ParseToEnd()"]
    Parse --> Close["p.Close() + f.Close()"]

    Open -.->|"defer"| CloseFile["defer f.Close()"]
    NewParser -.->|"defer"| CloseParser["defer p.Close()"]
```

Always defer both `f.Close()` and `p.Close()` immediately after creation so cleanup occurs even if parsing fails.

Sources: [examples/print-events/print_events.go:16-22]()

## Event Handler Registration

Event handlers are registered using `Parser.RegisterEventHandler()`. The parser uses reflection to determine the event type from the handler's parameter type.

| Pattern | Example | Description |
|---------|---------|-------------|
| Struct event | `func(events.Kill)` | Most common; receives event by value |
| Pointer event | `func(*events.Kill)` | Receives event by pointer |
| Generic event | `func(any)` | Receives all events; requires type assertion |

**Event handler and game state relationship:**

```mermaid
flowchart LR
    p["Parser (demoinfocs.Parser)"] -->|"RegisterEventHandler"| dispatch["Event Dispatch"]
    p -->|"RegisterNetMessageHandler"| netdispatch["Net Message Dispatch"]
    p -->|"GameState()"| gs["GameState"]

    dispatch --> Kill["func(events.Kill)"]
    dispatch --> RoundEnd["func(events.RoundEnd)"]
    dispatch --> Chat["func(events.ChatMessage)"]
    dispatch --> Rank["func(events.RankUpdate)"]

    netdispatch --> ServerInfo["func(*msg.CSVCMsg_ServerInfo)"]

    gs --> TeamTerrorists["TeamTerrorists().Score()"]
    gs --> TeamCT["TeamCounterTerrorists().Score()"]

    RoundEnd --> gs
```

Sources: [examples/print-events/print_events.go:24-63]()

### Round End Event Handler

[examples/print-events/print_events.go:42-54]() demonstrates accessing game state within an event handler. The `RoundEnd` event fires at the end of each round, but team scores have not yet been updated — the code reads scores from `p.GameState()` to display the in-progress count.

| Field | Type | Description |
|-------|------|-------------|
| `Winner` | `common.Team` | Winning team (`TeamTerrorists`, `TeamCounterTerrorists`, or `TeamSpectators`) |
| `Reason` | `events.RoundEndReason` | How the round ended |

The handler calls `p.GameState().TeamTerrorists().Score()` and `p.GameState().TeamCounterTerrorists().Score()` to get the current score.

Sources: [examples/print-events/print_events.go:42-54]()

### Chat Message Handler

[examples/print-events/print_events.go:57-59]() registers a handler for `events.ChatMessage`.

| Field | Type | Description |
|-------|------|-------------|
| `Sender` | `*common.Player` | Player who sent the message |
| `Text` | `string` | Message content |
| `IsChatAll` | `bool` | Whether message was sent to all players |

Sources: [examples/print-events/print_events.go:57-59]()

### Rank Update Handler

[examples/print-events/print_events.go:61-63]() handles `events.RankUpdate`. This event is only present in official matchmaking demos.

| Field | Type | Description |
|-------|------|-------------|
| `SteamID32` | `uint64` | Player's Steam ID |
| `RankOld` | `int` | Previous rank value |
| `RankNew` | `int` | New rank value |
| `RankChange` | `float64` | Numerical change in rank rating |

Sources: [examples/print-events/print_events.go:61-63]()

## Network Message Handlers

Network messages represent lower-level protocol events and are registered with `RegisterNetMessageHandler()`, separately from game events. The handler receives a pointer to the protobuf message type.

[examples/print-events/print_events.go:24-26]() registers a handler for `*msg.CSVCMsg_ServerInfo` to read the map name. The `msg` package contains all protobuf message types from the game network protocol.

For details on handling non-default message types (e.g., `CSVCMsg_BSPDecal`) using `AdditionalNetMessageCreators`, see page [5.5]().

Sources: [examples/print-events/print_events.go:24-26]()

## Accessing Game State

The `GameState` object provides a snapshot of the current game state at any point during parsing. It is accessed via `Parser.GameState()` and should be queried within event handlers or after parsing completes.

```mermaid
graph TB
    Parser["Parser.GameState()"] --> GS["GameState"]
    
    GS --> Participants["Participants()<br/>Player access"]
    GS --> Teams["Team(team)<br/>TeamTerrorists()<br/>TeamCounterTerrorists()"]
    GS --> Objects["GrenadeProjectiles()<br/>Infernos()<br/>Bomb()"]
    GS --> Meta["IngameTick()<br/>Rules()"]
    
    Participants --> PlayerMethods["ByUserID()<br/>ByEntityID()<br/>Playing()<br/>TeamMembers()"]
    
    Teams --> TeamMethods["Score()<br/>Members()<br/>ClanName()"]
```

### Querying Players

The `Participants()` method returns a collection with multiple access patterns:

| Method | Returns | Use Case |
|--------|---------|----------|
| `ByUserID()` | `map[int]*Player` | Look up by user ID |
| `ByEntityID()` | `map[int]*Player` | Look up by entity ID |
| `Playing()` | `[]*Player` | All active players |
| `TeamMembers(common.Team)` | `[]*Player` | Players on a specific team |
| `FindByHandle64(uint64)` | `*Player` | Look up by entity handle |

### Querying Team State

[examples/print-events/print_events.go:43-50]() demonstrates team state access through `p.GameState()`.

| Method | Description |
|--------|-------------|
| `TeamTerrorists()` | Returns `*TeamState` for T side |
| `TeamCounterTerrorists()` | Returns `*TeamState` for CT side |
| `Score()` | Current round score for the team |
| `Members()` | Players on the team |
| `ClanName()` | Team name/tag |
| `CurrentEquipmentValue()` | Total equipment value |

Sources: [examples/print-events/print_events.go:42-54]()

## Common Helper Patterns

### Player Formatting

`formatPlayer` at [examples/print-events/print_events.go:70-83]() is a nil-safe helper used across all output lines. It handles four cases:

| Condition | Output |
|-----------|--------|
| `p == nil` | `"?"` |
| `p.Team == common.TeamTerrorists` | `"[T]" + p.Name` |
| `p.Team == common.TeamCounterTerrorists` | `"[CT]" + p.Name` |
| Other | `p.Name` |

The nil check is required because some demos contain kills where `Killer` or `Victim` is `nil`. The test at [examples/print-events/print_events_test.go:22-24]() verifies this behavior.

Sources: [examples/print-events/print_events.go:70-83](), [examples/print-events/print_events_test.go:22-24]()

### Error Handling

`checkError` at [examples/print-events/print_events.go:85-89]() panics on any non-nil error. For production applications, replace this with structured error logging and recovery.

Sources: [examples/print-events/print_events.go:85-89]()

## Complete Example Breakdown

The print-events example [examples/print-events/print_events.go:1-90]() demonstrates the complete pattern:

| Lines | Component | Purpose |
|-------|-----------|---------|
| 16-17 | File handling | Open demo file with error checking |
| 19 | Resource cleanup | Defer file close |
| 21-22 | Parser setup | Create parser and defer close |
| 24-26 | Net message handler | Extract server info (map name) |
| 29-39 | Kill handler | Format and print all kills |
| 42-54 | Round end handler | Print round results with scores |
| 57-59 | Chat handler | Print chat messages |
| 61-63 | Rank handler | Print rank changes (MM only) |
| 66 | Parse execution | Parse entire demo |
| 70-83 | Helper function | Format player names with team |
| 85-89 | Error handling | Panic on errors |

The example processes a complete demo and outputs a chronological event log of kills, round results, chat messages, and rank changes.

Sources: [examples/print-events/print_events.go:1-90]()

## Parsing Control Methods

| Method | Description | Use Case |
|--------|-------------|----------|
| `ParseToEnd()` | Parse entire demo asynchronously | Standard batch processing |
| `ParseNextFrame()` | Parse single frame synchronously | Frame-by-frame analysis, custom control flow |
| `Cancel()` | Stop parsing early | Conditional parsing, early termination |

Most applications use `ParseToEnd()` as shown in all basic examples. For frame-by-frame control, see the Parser Interface documentation [](#4.1).

**Sources:** [examples/print-events/print_events.go:66-67](), [README.md:106-114]()

---

# Page: Visualization Examples

# Visualization Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [examples/heatmap/README.md](examples/heatmap/README.md)
- [examples/heatmap/heatmap.go](examples/heatmap/heatmap.go)
- [examples/heatmap/heatmap.jpg](examples/heatmap/heatmap.jpg)
- [examples/nade-trajectories/README.md](examples/nade-trajectories/README.md)
- [examples/nade-trajectories/nade_trajectories.go](examples/nade-trajectories/nade_trajectories.go)
- [examples/nade-trajectories/nade_trajectories.jpg](examples/nade-trajectories/nade_trajectories.jpg)

</details>



This page demonstrates how to create visual representations of demo data by generating images that overlay game events and player actions on map radar images. It covers heatmap generation for shot positions and grenade trajectory visualization with inferno areas.

For basic event handling and state queries, see [Basic Examples](#6.1). For advanced entity property access and custom message handling, see [Advanced Examples](#6.3).

## Overview

The library provides two visualization examples that demonstrate common patterns for creating graphical output from demo data:

| Example | Purpose | Output |
|---------|---------|--------|
| `examples/heatmap/` | Visualize weapon fire positions as a heat overlay | JPEG image with color-coded density map |
| `examples/nade-trajectories/` | Display grenade flight paths and inferno spread areas | JPEG image with colored trajectory lines and fire zones |

Both examples follow a common workflow: parse the demo while collecting position data, translate game coordinates to image pixels, and compose visual elements onto a map radar base image.

**Sources:** [examples/heatmap/heatmap.go:1-108](), [examples/nade-trajectories/nade_trajectories.go:1-223]()

## Map Metadata and Coordinate Translation

Visualizations require translating 3D game world coordinates to 2D radar image pixel coordinates. The `examples` package provides helper functions for accessing map metadata and radar images.

### Coordinate Translation System

```mermaid
flowchart LR
    subgraph "Map Setup (CSVCMsg_ServerInfo handler)"
        GetMeta["ex.GetMapMetadata(mapName)"]
        GetRadar["ex.GetMapRadar(mapName)"]
        ExMap["ex.Map"]
        RadarImg["image.Image"]
        GetMeta --> ExMap
        GetRadar --> RadarImg
    end
    subgraph "Per-Event Coordinate Translation"
        GameCoords["Game X, Y (world units)"]
        TranslateScale["ex.Map.TranslateScale(x, y)"]
        PixelCoords["Pixel x, y (image units)"]
        GameCoords --> TranslateScale --> PixelCoords
    end
    ExMap -.->|"scale, posX, posY"| TranslateScale
```

**Title:** Map Coordinate Translation: Code Entity Flow

The translation process applies a scale factor and position offset to convert game coordinates to radar pixel positions. This is essential for overlaying any positional data onto map images.

### Obtaining Map Data

Map metadata is retrieved when the parser encounters server information:

```go
p.RegisterNetMessageHandler(func(msg *msg.CSVCMsg_ServerInfo) {
    // Get metadata for coordinate translations
    mapMetadata = ex.GetMapMetadata(msg.GetMapName())
    
    // Load radar overview image as base layer
    mapRadarImg = ex.GetMapRadar(msg.GetMapName())
})
```

The `ex.Map` type provides the `TranslateScale(x, y float64) (float64, float64)` method for coordinate conversion. This method is called for every position that needs to be drawn on the map.

**Sources:** [examples/heatmap/heatmap.go:44-50](), [examples/nade-trajectories/nade_trajectories.go:54-60]()

## Heatmap Generation

The heatmap example visualizes weapon fire positions by creating a density overlay where brighter colors indicate more shots fired from that location.

### Heatmap Data Collection Pipeline

```mermaid
flowchart TD
    subgraph "Setup"
        NewParser["demoinfocs.NewParser(f)"]
        RegNetMsg["p.RegisterNetMessageHandler<br/>(msg.CSVCMsg_ServerInfo)"]
        RegEvent["p.RegisterEventHandler<br/>(events.WeaponFire)"]
    end
    subgraph "Parsing (p.ParseToEnd)"
        WeaponFire["events.WeaponFire fires"]
        GetPos["e.Shooter.Position().X, .Y"]
        Translate["mapMetadata.TranslateScale(x, y)"]
        AppendPt["append(points, r2.Point{X, Y})"]
        WeaponFire --> GetPos --> Translate --> AppendPt
    end
    subgraph "Post-Parse Rendering"
        CalcBounds["r2.RectFromPoints(points...)"]
        Transform["heatmap.P(p.X, p.Y*-1) -- invert Y axis"]
        GenHeatmap["heatmap.Heatmap(rect, data, dotSize, opacity, schemes.AlphaFire)"]
        Composite["draw.Draw(img, bounds, imgHeatmap, ..., draw.Over)"]
        Encode["jpeg.Encode(os.Stdout, img, &jpeg.Options{Quality: 90})"]
        CalcBounds --> Transform --> GenHeatmap --> Composite --> Encode
    end
    NewParser --> RegNetMsg
    NewParser --> RegEvent
    RegEvent -->|"callbacks fire during ParseToEnd"| WeaponFire
    AppendPt -->|"ParseToEnd completes"| CalcBounds
```

**Title:** Heatmap Generation Data Flow

### Implementation Details

| Stage | Key Code Elements | Purpose |
|-------|-------------------|---------|
| Event Registration | `RegisterEventHandler(func(e events.WeaponFire))` | Triggered every time a weapon is fired |
| Position Capture | `e.Shooter.Position().X`, `e.Shooter.Position().Y` | Extract shooter's 3D coordinates |
| Coordinate Translation | `mapMetadata.TranslateScale(x, y)` | Convert to radar pixel coordinates |
| Bounds Calculation | `r2.RectFromPoints(points...)` | Determine image region containing all points |
| Data Transformation | `heatmap.P(p.X, p.Y*-1)` | Invert Y-axis for heatmap library expectations |
| Heatmap Generation | `heatmap.Heatmap(bounds, data, dotSize, opacity, schemes.AlphaFire)` | Create colored overlay with alpha transparency |
| Image Composition | `draw.Draw(img, bounds, imgHeatmap, point, draw.Over)` | Blend heatmap onto radar image |

The example uses constants for visual appearance: `dotSize = 15`, `opacity = 128`, and `jpegQuality = 90` [examples/heatmap/heatmap.go:19-23](). These control the blur radius, transparency, and output compression.

### Coordinate Inversion

The heatmap library expects coordinates ordered from bottom to top, requiring Y-axis inversion during data transformation [examples/heatmap/heatmap.go:82-84]():

```go
for _, p := range points[1:] {
    // Invert Y since go-heatmap expects data to be ordered from bottom to top
    data = append(data, heatmap.P(p.X, p.Y*-1))
}
```

**Sources:** [examples/heatmap/heatmap.go:26-101]()

## Grenade Trajectory Visualization

The grenade trajectory example creates a more complex visualization showing the flight paths of all grenades and the spread areas of incendiary devices.

### Trajectory Data Collection

```mermaid
graph TB
    subgraph "Data Collection Phase"
        GrenadeDestroy["events.GrenadeProjectileDestroy"]
        InfernoExpire["events.InfernoExpired"]
        RoundEnd["events.RoundEnd"]
        
        NadeMap["nadeTrajectories map<br/>key: projectile UniqueID<br/>value: nadePath struct"]
        InfernoSlice["infernos slice<br/>[]*common.Inferno"]
        
        GrenadeDestroy -->|"Store trajectory"| NadeMap
        InfernoExpire -->|"Append inferno"| InfernoSlice
        RoundEnd -->|"After 5 rounds"| CopyData
    end
    
    subgraph "nadePath Structure"
        WepType["wep: EquipmentType"]
        Path["path: []TrajectoryEntry"]
        Team["team: Team"]
    end
    
    NadeMap -.contains.-> WepType
    NadeMap -.contains.-> Path
    NadeMap -.contains.-> Team
    
    subgraph "Rendering Phase"
        CopyData["Copy first 5 rounds data"]
        DrawInfernos["drawInfernos()<br/>Fill convex hulls<br/>Draw outlines"]
        DrawTrajectories["drawTrajectories()<br/>Draw colored paths<br/>by grenade type"]
    end
    
    CopyData --> DrawInfernos
    DrawInfernos --> DrawTrajectories
```

**Title:** Grenade Visualization Data Collection and Rendering

### Trajectory Tracking

The example maintains a map of grenade trajectories keyed by the projectile's unique ID [examples/nade-trajectories/nade_trajectories.go:21-25]():

```go
type nadePath struct {
    wep  common.EquipmentType  // Type of grenade
    path []common.TrajectoryEntry  // Complete flight path
    team common.Team  // Thrower's team
}
```

When a grenade is destroyed, its complete trajectory is captured from the `GrenadeProjectile` entity [examples/nade-trajectories/nade_trajectories.go:64-81]():

```go
p.RegisterEventHandler(func(e events.GrenadeProjectileDestroy) {
    id := e.Projectile.UniqueID()
    
    if e.Projectile.Thrower != nil {
        team = e.Projectile.Thrower.Team
    }
    
    // Store weapon type, team, and trajectory
    nadeTrajectories[id] = &nadePath{
        wep:  e.Projectile.WeaponInstance.Type,
        team: team,
    }
    nadeTrajectories[id].path = e.Projectile.Trajectory
})
```

### Inferno Area Visualization

Inferno (fire) areas are represented as convex hulls calculated from individual fire positions. The example draws filled areas with colored outlines [examples/nade-trajectories/nade_trajectories.go:138-161]():

| Rendering Step | Method | Color | Purpose |
|----------------|--------|-------|---------|
| Calculate hulls | `infernos[i].Fires().ConvexHull2D()` | N/A | Compute polygon from fire points |
| Fill areas | `buildInfernoPath()` + `gc.Fill()` | Orange (`0xff, 0xa5, 0x00`) | Show fire coverage |
| Draw outlines | `buildInfernoPath()` + `gc.FillStroke()` | Yellow (`0xff, 0xff, 0x00`) | Define boundaries |

The `buildInfernoPath()` function constructs a closed polygon from convex hull vertices [examples/nade-trajectories/nade_trajectories.go:163-173]():

```go
func buildInfernoPath(gc *draw2dimg.GraphicContext, vertices []r2.Point) {
    xOrigin, yOrigin := curMap.TranslateScale(vertices[0].X, vertices[0].Y)
    gc.MoveTo(xOrigin, yOrigin)
    
    for _, fire := range vertices[1:] {
        x, y := curMap.TranslateScale(fire.X, fire.Y)
        gc.LineTo(x, y)
    }
    
    gc.LineTo(xOrigin, yOrigin)  // Close the path
}
```

### Grenade Type Color Coding

Each grenade type is assigned a distinct color for easy identification [examples/nade-trajectories/nade_trajectories.go:27-35]():

| Grenade Type | Color | RGB Value | Rationale |
|--------------|-------|-----------|-----------|
| `EqMolotov` / `EqIncendiary` | Red | `0xff, 0x00, 0x00` | Fire association |
| `EqHE` | Green | `0x00, 0xff, 0x00` | High explosive identification |
| `EqFlash` | Blue | `0x00, 0x00, 0xff` | Matches physical grenade color |
| `EqSmoke` | Light Gray | `0xbe, 0xbe, 0xbe` | Smoke cloud appearance |
| `EqDecoy` | Brown | `0x96, 0x4b, 0x00` | Least effective grenade |

The color is selected during trajectory drawing [examples/nade-trajectories/nade_trajectories.go:175-216]():

```go
func drawTrajectories(gc *draw2dimg.GraphicContext, trajectories []*nadePath) {
    for _, np := range trajectories {
        // Set stroke color based on grenade type
        switch np.wep {
        case common.EqMolotov:
            fallthrough
        case common.EqIncendiary:
            gc.SetStrokeColor(colorFireNade)
        case common.EqHE:
            gc.SetStrokeColor(colorHE)
        // ... other cases
        }
        
        // Draw the path as connected line segments
        for _, pos := range np.path {
            x, y := curMap.TranslateScale(pos.Position.X, pos.Position.Y)
            gc.LineTo(x, y)
        }
    }
}
```

### Round Filtering

To avoid cluttering the visualization, only the first 5 rounds are rendered [examples/nade-trajectories/nade_trajectories.go:95-111]():

```go
p.RegisterEventHandler(func(start events.RoundEnd) {
    if round == 5 {
        // Copy nade paths from first 5 rounds
        for _, np := range nadeTrajectories {
            nadeTrajectoriesFirst5Rounds = append(nadeTrajectoriesFirst5Rounds, np)
        }
        nadeTrajectories = make(map[int64]*nadePath)
        
        // Copy infernos
        infernosFirst5Rounds = make([]*common.Inferno, len(infernos))
        copy(infernosFirst5Rounds, infernos)
    }
    
    round++
})
```

**Sources:** [examples/nade-trajectories/nade_trajectories.go:41-136](), [examples/nade-trajectories/nade_trajectories.go:138-216]()

## Common Patterns

Both visualization examples share fundamental patterns that apply to most visualization tasks.

### Visualization Workflow

```mermaid
flowchart LR
    subgraph "Initialization"
        NewParser["demoinfocs.NewParser(f)"]
        RegNetMsg["p.RegisterNetMessageHandler<br/>(msg.CSVCMsg_ServerInfo)"]
        MapSetup["ex.GetMapMetadata(name)<br/>ex.GetMapRadar(name)"]
    end
    subgraph "Data Collection"
        RegEvents["p.RegisterEventHandler<br/>(events.WeaponFire /<br/>events.GrenadeProjectileDestroy)"]
        ParseToEnd["p.ParseToEnd()"]
        Accumulate["Accumulate []r2.Point,<br/>map[int64]*nadePath, []*common.Inferno"]
    end
    subgraph "Image Generation"
        Canvas["image.NewRGBA(mapRadarImg.Bounds())"]
        DrawBase["draw.Draw (base radar layer)"]
        DrawViz["heatmap.Heatmap or<br/>draw2dimg trajectory lines"]
        Encode["jpeg.Encode(os.Stdout, img, ...)"]
    end
    NewParser --> RegNetMsg
    RegNetMsg --> MapSetup
    MapSetup --> RegEvents
    RegEvents --> ParseToEnd
    ParseToEnd --> Accumulate
    Accumulate --> Canvas
    Canvas --> DrawBase
    DrawBase --> DrawViz
    DrawViz --> Encode
```

**Title:** Common Visualization Workflow Pattern

### Data Accumulation Strategy

Both examples accumulate data during parsing rather than querying state after parsing:

| Pattern | Example | Benefit |
|---------|---------|---------|
| Event-driven collection | Append to slice on each event | Captures temporal sequence |
| Map-based tracking | `map[int64]*nadePath` for trajectories | Handles entity lifecycle |
| Post-parse processing | Transform data after `ParseToEnd()` | Separates parsing from rendering |

### Image Composition Layers

Visualizations are composed in layers using the `image/draw` package [examples/heatmap/heatmap.go:91-96]():

1. **Base Layer:** Map radar image
2. **Overlay Layer:** Generated visualization (heatmap or trajectories)
3. **Blending Mode:** `draw.Over` for alpha transparency

```go
// Create output canvas
img := image.NewRGBA(mapRadarImg.Bounds())

// Layer 1: Draw map radar as base
draw.Draw(img, mapRadarImg.Bounds(), mapRadarImg, image.Point{}, draw.Over)

// Layer 2: Draw visualization overlay
draw.Draw(img, bounds, imgHeatmap, image.Point{}, draw.Over)
```

### Output Format

Both examples output JPEG images to standard output for easy redirection [examples/heatmap/heatmap.go:99-100]():

```go
err = jpeg.Encode(os.Stdout, img, &jpeg.Options{Quality: jpegQuality})
```

This allows running as: `go run heatmap.go -demo /path/to/demo.dem > output.jpg`

**Sources:** [examples/heatmap/heatmap.go:26-101](), [examples/nade-trajectories/nade_trajectories.go:41-136]()

## External Dependencies

Visualization examples require additional Go packages beyond the core library:

| Package | Purpose | Used In |
|---------|---------|---------|
| `github.com/golang/geo/r2` | 2D geometry (points, rectangles) | Both examples |
| `github.com/markus-wa/go-heatmap/v2` | Heatmap generation with color schemes | Heatmap example |
| `github.com/llgcode/draw2d` | 2D vector drawing (lines, polygons) | Trajectory example |
| `image`, `image/draw`, `image/jpeg` | Standard library image manipulation | Both examples |

The helper functions `ex.GetMapMetadata()` and `ex.GetMapRadar()` are provided in the `examples` package and require map radar images in the `examples/_assets/radar/` directory.

**Sources:** [examples/heatmap/heatmap.go:3-17](), [examples/nade-trajectories/nade_trajectories.go:3-19]()

---

# Page: Advanced Examples

# Advanced Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/common.go](examples/common.go)
- [examples/entities/README.md](examples/entities/README.md)
- [examples/entities/entities.go](examples/entities/entities.go)
- [examples/net-messages/README.md](examples/net-messages/README.md)
- [examples/net-messages/netmessages.go](examples/net-messages/netmessages.go)
- [examples/player-actions/README.md](examples/player-actions/README.md)
- [examples/player-actions/player_actions.go](examples/player-actions/player_actions.go)
- [examples/print-events/print_events.go](examples/print-events/print_events.go)
- [examples/voice-capture/README.md](examples/voice-capture/README.md)
- [examples/web-assembly/README.md](examples/web-assembly/README.md)
- [pkg/demoinfocs/sendtables/sendtablescs2/entity.go](pkg/demoinfocs/sendtables/sendtablescs2/entity.go)

</details>



This page covers three advanced usage patterns: direct entity property access via `ServerClasses`, custom network message handling via `AdditionalNetMessageCreators`, and player button state tracking via `events.PlayerButtonsStateUpdate`. For basic event handling and state access, see page 6.1. For map-based visualizations, see page 6.2.

---

## Entity Property Access

The library provides high-level abstractions like `Player`, `Equipment`, and `TeamState`, but not all game data is exposed through these interfaces. The entity system allows direct access to any entity property tracked by the game engine, enabling analysis of data that isn't handled by default.

### Accessing Server Classes and Entities

After the `DataTablesParsed` event is dispatched, entity definitions become available through `Parser.ServerClasses()`. Each server class represents an entity type (e.g., `CWeaponAWP`, `CCSPlayer`, `CPlantedC4`) and can be queried by name using `ServerClasses().FindByName()`.

Entity creation handlers are registered using `OnEntityCreated()` on a server class. These handlers execute whenever a new entity of that type is instantiated. Within an entity creation handler, property update callbacks can be registered using `Property().OnUpdate()` to track changes to specific entity fields.

**Entity Property Access Flow**

```mermaid
flowchart TD
    DataTablesParsed["events.DataTablesParsed<br/>Event Dispatched"]
    GetClasses["p.ServerClasses()<br/>returns ServerClasses"]
    FindClass["ServerClasses.FindByName()<br/>(e.g., 'CWeaponAWP')"]
    RegEntHandler["ServerClass.OnEntityCreated()<br/>handler: func(st.Entity)"]
    EntCreated["Entity Created<br/>by Game Engine"]
    EntHandlerExec["Entity Creation<br/>Handler Executes"]
    GetProp["ent.Property()<br/>(e.g., 'm_hOwnerEntity')"]
    RegPropHandler["Property.OnUpdate()<br/>handler: func(st.PropertyValue)"]
    PropUpdated["Property Value<br/>Updated by Engine"]
    PropHandlerExec["Property Update<br/>Handler Executes"]
    
    DataTablesParsed --> GetClasses
    GetClasses --> FindClass
    FindClass --> RegEntHandler
    
    RegEntHandler -.-> EntCreated
    EntCreated --> EntHandlerExec
    
    EntHandlerExec --> GetProp
    GetProp --> RegPropHandler
    
    RegPropHandler -.-> PropUpdated
    PropUpdated --> PropHandlerExec
    
    style DataTablesParsed fill:#f9f9f9
    style RegEntHandler fill:#f9f9f9
    style RegPropHandler fill:#f9f9f9
```

Sources: [examples/entities/entities.go:23-44]()

### AWP Pickup Tracking Example

The [examples/entities/entities.go]() demonstrates tracking AWP ownership changes by monitoring the `m_hOwnerEntity` property. When this property updates, the handler resolves the player using `Participants().FindByHandle64()` and determines if the AWP was picked up from another player by checking the `m_hPrevOwner` property.

| Component | Purpose |
|-----------|---------|
| `DataTablesParsed` event | Signals that `ServerClasses()` is available |
| `ServerClasses().FindByName("CWeaponAWP")` | Locates the AWP weapon entity class |
| `OnEntityCreated(func(ent st.Entity))` | Registers callback for new AWP instances |
| `ent.Property("m_hOwnerEntity")` | Accesses the owner handle property |
| `Property.OnUpdate(func(val st.PropertyValue))` | Registers callback for ownership changes |
| `val.UInt64()` | Extracts entity handle as uint64 |
| `Participants().FindByHandle64()` | Resolves handle to `Player` instance |
| `ent.Property("m_hPrevOwner")` | Accesses previous owner to detect transfers |

The handler distinguishes between picking up a dropped weapon versus a newly spawned one by comparing `m_hOwnerEntity` and `m_hPrevOwner` values.

Sources: [examples/entities/entities.go:14-47]()

### Discovering Available Properties

Entity properties can be discovered using the `debugdemoinfocs` build tag with the `debugServerClasses` linker flag. This outputs all server classes and their properties to stdout during parsing:

```
go run myprogram.go -tags debugdemoinfocs -ldflags '-X github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs.debugServerClasses=YES' | grep ServerClass
```

The output lists server class IDs, names, base classes, and all available properties. This is essential for identifying which entity types and properties to monitor for custom analysis.

Sources: [examples/entities/README.md:6-10]()

### Property Access Patterns

| Pattern | Use Case | Code Reference |
|---------|----------|----------------|
| Single entity monitoring | Track specific entity lifecycle (e.g., C4 plant/defuse) | `FindByName()` + `OnEntityCreated()` |
| Property change detection | React to state changes (e.g., owner changes) | `Property().OnUpdate()` |
| Property value reading | Query current state without callbacks | `Property().Value()` |
| Multiple property tracking | Monitor related properties (e.g., owner and prev owner) | Multiple `Property()` calls |
| Entity relationship navigation | Follow entity handles to related objects | `FindByHandle64()` with property handles |

Sources: [examples/entities/entities.go:23-44](), [examples/entities/README.md:804-810]()

---

## Custom Network Message Handling

The library handles common network messages internally, but many message types remain unprocessed by default. Custom message handling enables inspection of protocol-level data like bullet decals, voice packets, temporary entities, and other low-level game events.

### Network Message Processing Architecture

```mermaid
flowchart TD
    subgraph Config["ParserConfig"]
        AdditionalCreators["AdditionalNetMessageCreators<br/>map[int]NetMessageCreator"]
    end
    
    subgraph Parser["Parser Initialization"]
        NewParserWithConfig["demoinfocs.NewParserWithConfig()"]
        RegisterNetMsg["p.RegisterNetMessageHandler()"]
    end
    
    subgraph Processing["Message Processing"]
        MsgReceived["Network Message<br/>Received (e.g., svc_BSPDecal)"]
        LookupCreator["Lookup Creator<br/>by Message ID"]
        CreateMsg["NetMessageCreator()<br/>returns proto.Message"]
        Unmarshal["Unmarshal Protobuf<br/>Message Bytes"]
        Dispatch["Dispatch to<br/>Registered Handler"]
    end
    
    subgraph UserCode["User Handler"]
        Handler["func(*msg.CSVCMsg_BSPDecal)"]
    end
    
    AdditionalCreators --> NewParserWithConfig
    NewParserWithConfig --> RegisterNetMsg
    
    RegisterNetMsg -.-> MsgReceived
    MsgReceived --> LookupCreator
    LookupCreator --> CreateMsg
    CreateMsg --> Unmarshal
    Unmarshal --> Dispatch
    Dispatch --> Handler
    
    style AdditionalCreators fill:#f9f9f9
    style RegisterNetMsg fill:#f9f9f9
```

Sources: [examples/net-messages/netmessages.go:20-38]()

### Discovering Unhandled Messages

Similar to entity discovery, the `debugdemoinfocs` build tag with `debugUnhandledMessages` linker flag lists all unhandled network messages:

```
go run myprogram.go -tags debugdemoinfocs -ldflags '-X github.com/markus-wa/demoinfocs-golang.debugUnhandledMessages=YES' | grep "UnhandledMessage" | sort | uniq -c
```

The output shows message frequencies, IDs, and names. For example:
- `svc_BSPDecal` (ID 21): Bullet impact decals
- `svc_TempEntities` (ID 27): Temporary visual effects
- `svc_Sounds` (ID 17): Sound playback events
- `net_Tick` (ID 4): Tick notifications

These IDs are used to configure `NetMessageCreator` instances.

Sources: [examples/net-messages/README.md:5-25]()

### Configuring Net Message Creators

`NetMessageCreator` is a factory function that instantiates protobuf message objects. These are registered in `ParserConfig.AdditionalNetMessageCreators` before parser initialization:

```go
cfg := demoinfocs.DefaultParserConfig
cfg.AdditionalNetMessageCreators = map[int]demoinfocs.NetMessageCreator{
    int(msg.SVC_Messages_svc_BSPDecal): func() proto.Message {
        return new(msg.CSVCMsg_BSPDecal)
    },
}
p := demoinfocs.NewParserWithConfig(f, cfg)
```

The key is the message ID from `SVC_Messages` or `CLC_Messages` enumerations. The value is a function returning a new protobuf message instance of the appropriate type.

Sources: [examples/net-messages/netmessages.go:20-28](), [examples/net-messages/README.md:27-51]()

### BSP Decal Example

The [examples/net-messages/netmessages.go]() demonstrates capturing bullet impact positions using `CSVCMsg_BSPDecal` messages. After configuring the creator, a handler is registered with `RegisterNetMessageHandler()`:

```go
p.RegisterNetMessageHandler(func(m *msg.CSVCMsg_BSPDecal) {
    fmt.Printf("bullet decal at x=%f y=%f z=%f\n", m.Pos.GetX(), m.Pos.GetY(), m.Pos.GetZ())
})
```

The handler receives fully unmarshaled protobuf messages, providing type-safe access to fields like `Pos`. This approach works for any message type defined in the `msg` package protobuf definitions.

Sources: [examples/net-messages/netmessages.go:32-34]()

### Message Handler Registration

| Registration Method | Timing | Use Case |
|---------------------|--------|----------|
| `RegisterNetMessageHandler()` | Before `ParseToEnd()` or `ParseNextFrame()` | Standard message handling |
| Synchronous handling | Use `ParseNextFrame()` instead of `ParseToEnd()` | When message order relative to events matters |
| Handler type inference | Automatic based on function signature | Type-safe message dispatch |

When using `ParseToEnd()`, net messages and events are dispatched asynchronously. For strict ordering guarantees, use `ParseNextFrame()` to process frame by frame.

Sources: [examples/net-messages/README.md:54-65]()

---

## Player Button State Tracking

The player-actions example demonstrates how to observe low-level player input each tick using the `events.PlayerButtonsStateUpdate` event. This event fires once per player per tick whenever their button state changes, providing the complete bitmask of active inputs.

### How It Works

The `common.ButtonBitMask` type defines constants for each input action. The `Player.IsPressingButton()` method tests a given mask against the player's current state. The raw state value is available directly as `events.PlayerButtonsStateUpdate.ButtonsState`.

**Button State Tracking Flow**

```mermaid
flowchart TD
    TickProcessed["Tick Processed"]
    ButtonEvent["events.PlayerButtonsStateUpdate\nDispatched per Player"]
    GetPlayer["e.Player (*common.Player)"]
    GetRaw["e.ButtonsState (uint64)"]
    IsPressingButton["Player.IsPressingButton(mask ButtonBitMask)"]
    ButtonMasks["common.ButtonAttack\ncommon.ButtonJump\ncommon.ButtonDuck\ncommon.ButtonForward\ncommon.ButtonBack\n... (18 constants)"]
    Output["Print tick, player name,\nactive button names, raw state"]

    TickProcessed --> ButtonEvent
    ButtonEvent --> GetPlayer
    ButtonEvent --> GetRaw
    GetPlayer --> IsPressingButton
    ButtonMasks --> IsPressingButton
    IsPressingButton --> Output
    GetRaw --> Output
```

Sources: [examples/player-actions/player_actions.go:1-69]()

### ButtonBitMask Constants

The following constants are defined in `common.ButtonBitMask` and can be tested against a player's state:

| Constant | Action |
|----------|--------|
| `ButtonNone` | No input |
| `ButtonAttack` | Primary fire |
| `ButtonAttack2` | Secondary fire / right click |
| `ButtonJump` | Jump |
| `ButtonDuck` | Crouch |
| `ButtonForward` | Move forward |
| `ButtonBack` | Move back |
| `ButtonMoveLeft` | Strafe left |
| `ButtonMoveRight` | Strafe right |
| `ButtonUse` | Use / interact |
| `ButtonReload` | Reload |
| `ButtonSpeed` | Walk (shift) |
| `ButtonZoom` | Scope / zoom |
| `ButtonTurnLeft` | Turn left |
| `ButtonTurnRight` | Turn right |
| `ButtonJoyAutoSprint` | Joystick auto-sprint |
| `ButtonUseOrReload` | Use or reload |
| `ButtonScore` | Open scoreboard |
| `ButtonLookAtWeapon` | Inspect weapon |

Sources: [examples/player-actions/player_actions.go:28-48]()

### Event Handler Pattern

The handler iterates over a list of `buttonAction` structs pairing each mask with a display name, then calls `IsPressingButton()` to build the active action list for that tick:

[examples/player-actions/player_actions.go:50-59]()

The event also exposes `p.GameState().IngameTick()` to correlate button states with other game events at the same tick.

### Sample Output

```
[Tick 32876] 40000 actions: [Forward LookAtWeapon] (raw state: 0x800000008)
[Tick 32881] Samael666 actions: [Jump Forward MoveRight] (raw state: 0x40a)
[Tick 33151] 40000 actions: [Attack Jump Duck Forward] (raw state: 0xf)
```

Sources: [examples/player-actions/README.md:1-24](), [examples/player-actions/player_actions.go:1-69]()

---

## Debug Build Tags

The library provides conditional debug output controlled by build tags and linker flags:

**Build Tag: `debugdemoinfocs`**

Enables debug logging throughout the library. Must be combined with linker flags to control specific output:

| Linker Flag | Output | Usage |
|-------------|--------|-------|
| `-X github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs.debugServerClasses=YES` | Server class definitions and properties | Entity discovery |
| `-X github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs.debugUnhandledMessages=YES` | Unhandled network messages | Message discovery |

**Example: Finding AWP Properties**

```
go run program.go -tags debugdemoinfocs \
    -ldflags '-X github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs.debugServerClasses=YES' \
    | grep -A 50 "name=CWeaponAWP"
```

This outputs the `CWeaponAWP` server class with all available properties like `m_hOwnerEntity`, `m_hPrevOwner`, `m_iClip1`, `m_fAccuracyPenalty`, etc.

**Example: Finding Unhandled Messages**

```
go run program.go -tags debugdemoinfocs \
    -ldflags '-X github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs.debugUnhandledMessages=YES' \
    | grep "UnhandledMessage" | sort | uniq -c
```

This produces a frequency-sorted list of unhandled messages, helping identify which messages might be useful for custom handling.

Sources: [examples/entities/README.md:6-10](), [examples/net-messages/README.md:5-7]()

---

## Advanced Example Summary

| Example | Key Components | Primary Use Case |
|---------|----------------|------------------|
| Entity Property Access | `ServerClasses`, `OnEntityCreated`, `Property().OnUpdate()` | Accessing data not exposed through high-level API |
| Custom Net Messages | `AdditionalNetMessageCreators`, `RegisterNetMessageHandler()` | Processing protocol-level messages like decals, sounds, temp entities |
| Voice Capture | External repos with CGO bindings | Extracting and decoding player voice data |
| WebAssembly | External repo with WASM build config | Running parser in browser or Node.js |
| Debug Discovery | Build tags with linker flags | Finding available entities, properties, and messages |

These techniques enable analysis beyond the library's default capabilities, providing access to the complete game state representation in the demo file.

Sources: [examples/entities/entities.go](), [examples/net-messages/netmessages.go](), [examples/voice-capture/README.md](), [examples/web-assembly/README.md](), [examples/entities/README.md](), [examples/net-messages/README.md]()

---

# Page: Development Guide

# Development Guide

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



This section covers the internal development workflow for contributors to `demoinfocs-golang`. It describes how to set up a development environment, run tests, use code generation tooling, and work with the CI/CD pipeline.

For information about using the library as a consumer, see the [Getting Started](#2) guide. For the public API reference, see [API Reference](#4).

---

## Scope of This Section

| Sub-page | What It Covers |
|---|---|
| [Dependencies and Build System](#7.1) | Go module structure, direct dependencies, build scripts, dev environment setup |
| [Testing and Mocking](#7.2) | Unit tests, regression tests, the `fake` package, golden file testing |
| [CI/CD Pipeline](#7.3) | GitHub Actions workflows: CI build/lint/test and automated protobuf updates |
| [Debugging and Troubleshooting](#7.4) | `debugdemoinfocs` build tag, `debugServerClasses` flag, common errors |

---

## Development Workflow Overview

The following diagram maps the major contributor workflows to the scripts and tools that implement them.

**Developer Workflow to Tooling Map**

```mermaid
flowchart TD
  dev["Developer"]

  dev --> build["Build & Verify"]
  dev --> test["Testing"]
  dev --> codegen["Code Generation"]
  dev --> debug["Debugging"]
  dev --> hooks["Git Hooks"]

  build --> scripts_build["scripts/build.sh"]
  build --> scripts_lint["scripts/lint-changes.sh"]
  build --> golangci[".golangci.yml (golangci-lint v2.1.2)"]

  test --> unit["scripts/unit-tests.sh\n(go test -short ./...)"]
  test --> regression["scripts/regression-tests.sh\n(requires Git LFS + 7z)"]
  test --> coverage["scripts/coverage.sh"]
  test --> golden["test/default.golden\n(go test -run TestDemoInfoCs -update)"]

  codegen --> ifaces["scripts/generate-interfaces.sh\n(ifacemaker)"]
  codegen --> proto["go generate ./msg\n(protoc-gen-go)"]
  codegen --> check_ifaces["scripts/check-interfaces-generated.sh"]

  debug --> buildtag["go build -tags debugdemoinfocs"]
  debug --> ldflags["ldflags: debugServerClasses=YES"]
  debug --> debugfile["pkg/demoinfocs/debug_on.go"]

  hooks --> link_hooks["scripts/git-hooks/link-git-hooks.sh"]
  hooks --> precommit["pre-commit: build + unit tests + interface check"]
  hooks --> prepush["pre-push: regression tests"]
```

Sources: [README.md:226-315](), [.github/workflows/ci.yml:1-115]()

---

## Repository Layout for Contributors

```mermaid
graph TD
  root["Repository Root"]

  root --> pkg["pkg/demoinfocs/\n(main library code)"]
  root --> scripts["scripts/\n(dev tooling scripts)"]
  root --> test["test/\n(demo files + golden output)"]
  root --> examples["examples/\n(usage examples)"]
  root --> workflows[".github/workflows/\n(CI/CD definitions)"]
  root --> gomod["go.mod / go.sum\n(module definition)"]
  root --> golangci_conf[".golangci.yml\n(linter config)"]

  pkg --> msg["msg/\n(protobuf generated code)"]
  pkg --> msg_proto["msg/proto/\n(.proto source files)"]
  pkg --> msg_gen["msg/generate.sh\n(protoc invocation)"]
  pkg --> fake_pkg["fake/\n(mock types for testing)"]

  workflows --> ci_yml["ci.yml\n(build, lint, test, coverage)"]
  workflows --> proto_yml["protobuf.yml\n(auto protobuf update)"]
```

Sources: [README.md:226-315](), [.github/workflows/ci.yml:1-115](), [.github/workflows/protobuf.yml:1-78](), [pkg/demoinfocs/msg/generate.sh:1-37]()

---

## Quick Reference: Common Developer Commands

| Task | Command |
|---|---|
| Build all packages | `scripts/build.sh` |
| Run unit tests only | `scripts/unit-tests.sh` or `go test -short ./...` |
| Run full regression suite | `scripts/regression-tests.sh` |
| Run tests with race detector | `scripts/race-tests.sh` |
| Generate coverage report | `scripts/coverage.sh` |
| Regenerate interfaces | `scripts/generate-interfaces.sh` |
| Check interfaces are up to date | `scripts/check-interfaces-generated.sh` |
| Regenerate protobuf code | `go generate ./msg` (run from repo root; use CMD on Windows) |
| Install git hooks | `scripts/git-hooks/link-git-hooks.sh` |
| Update golden test file | `go test -run TestDemoInfoCs -update` |
| Debug parse run | `go run -tags debugdemoinfocs <file>` |

Sources: [README.md:226-315]()

---

## Prerequisites

| Requirement | Purpose |
|---|---|
| Go 1.24+ | Minimum required Go version |
| Git LFS | Downloading test demo files for regression tests |
| `7z` (`p7zip-full`) | Decompressing test demo archives |
| `ifacemaker` v1.2.1 | Generating Go interfaces from structs |
| `protoc` + `protoc-gen-go` | Regenerating protobuf Go code from `.proto` files |
| `golangci-lint` v2.1.2 | Running the linter suite |

Sources: [README.md:52-56](), [README.md:261-270](), [.github/workflows/ci.yml:30-43]()

---

## Code Generation

There are two distinct code generation workflows in this project:

### Interface Generation

Public interfaces such as `GameState` and `Parser` are generated from concrete struct types using `ifacemaker`. This ensures that interface documentation stays synchronized with the struct implementation. The script `scripts/generate-interfaces.sh` drives this. The CI pipeline enforces this via `scripts/check-interfaces-generated.sh`.

### Protobuf Generation

The `msg` package contains Go code generated from `.proto` files in `pkg/demoinfocs/msg/proto/`. The generation script is [pkg/demoinfocs/msg/generate.sh:1-37](), which invokes `protoc` with `protoc-gen-go` and maps each `.proto` file to the `github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs/msg` Go package.

To regenerate: run `go generate ./msg` from the repository root. On Windows, this must be run from CMD, not Bash.

Sources: [README.md:282-300](), [pkg/demoinfocs/msg/generate.sh:1-37]()

---

## Git Hooks

Installing git hooks via `scripts/git-hooks/link-git-hooks.sh` sets up the following automation:

| Hook | Actions |
|---|---|
| `pre-commit` | Check interfaces are generated, build the code, run unit tests |
| `pre-push` | Run the full regression test suite |

These are optional but recommended for contributors.

Sources: [README.md:302-315]()

---

## Linting

Linting is configured in [.golangci.yml:1-48](). The configuration enables a curated set of linters including `staticcheck`, `govet`, `revive`, `gocritic`, `gosec`, `gocyclo`, `gocognit`, and others. Generated files (`*.pb.go`, `parser_interface.go`) are excluded from linting.

Linting in CI is run via `scripts/lint-changes.sh` and uses Reviewdog to annotate pull request diffs.

Sources: [.golangci.yml:1-48](), [.github/workflows/ci.yml:51-53]()

---

## Versioning

The project uses [SemVer](http://semver.org/). The current module path is `github.com/markus-wa/demoinfocs-golang/v5` as declared in [go.mod:1](). Beta features may change in minor releases; they are marked as such in comments and release notes.

Sources: [README.md:187-191](), [go.mod:1]()

---

For detailed information on each topic, continue to the sub-pages:

- **[Dependencies and Build System →](#7.1)**
- **[Testing and Mocking →](#7.2)**
- **[CI/CD Pipeline →](#7.3)**
- **[Debugging and Troubleshooting →](#7.4)**

---

# Page: Dependencies and Build System

# Dependencies and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/protobuf.yml](.github/workflows/protobuf.yml)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/demoinfocs/msg/generate.sh](pkg/demoinfocs/msg/generate.sh)

</details>



This page covers the Go module definition, all direct and indirect dependencies with their functional roles, the build scripts used during development and CI, and how to set up a local development environment. For information about the CI/CD pipeline that executes these scripts, see [7.3](#7.3). For protobuf message internals, see [5.2](#5.2).

---

## Go Module

The project uses Go modules. The module root is defined in [go.mod:1-31]().

| Field | Value |
|---|---|
| Module path | `github.com/markus-wa/demoinfocs-golang/v5` |
| Minimum Go version | `1.24` |
| Lockfile | `go.sum` |

The module uses the `/v5` major version suffix, which means import paths must include this suffix in any consuming project.

Sources: [go.mod:1-31]()

---

## Direct Dependencies

The following table lists all direct (non-indirect) dependencies declared in [go.mod:3-19](), with their functional role in the codebase.

| Package | Version | Role |
|---|---|---|
| `github.com/andygrunwald/vdf` | v1.1.0 | Parses Valve Data Format files (used for map metadata and equipment data) |
| `github.com/golang/geo` | v0.0.0-20230421003525-6adc56603217 | Spherical geometry and 2D/3D vector math (player positions, angles) |
| `github.com/golang/snappy` | v1.0.0 | Snappy decompression for compressed demo file blocks |
| `github.com/llgcode/draw2d` | v0.0.0-20230723155556-e595d7c7e75e | 2D vector drawing; used in visualization examples |
| `github.com/markus-wa/go-heatmap/v2` | v2.0.0 | Heatmap image rendering; used in the heatmap example |
| `github.com/markus-wa/go-unassert` | v0.1.3 | Non-fatal assertion helpers for internal validation |
| `github.com/markus-wa/gobitread` | v0.2.5-0.20241202000432-3c3e0bc797c6 | Bit-level stream reader for Source demo binary formats |
| `github.com/markus-wa/godispatch` | v1.4.1 | Generic event dispatcher; backs the entire event handler system |
| `github.com/markus-wa/quickhull-go/v2` | v2.2.0 | Quickhull convex hull algorithm; used for computing inferno/fire areas |
| `github.com/oklog/ulid/v2` | v2.1.0 | ULID generation for uniquely identifying game objects at runtime |
| `github.com/pkg/errors` | v0.9.1 | Error wrapping and stack trace utilities |
| `github.com/samber/lo` | v1.47.0 | Generic slice/map utility functions |
| `github.com/stretchr/testify` | v1.10.0 | Test assertions and mock infrastructure |
| `golang.org/x/exp` | v0.0.0-20230817173708-d852ddb80c63 | Experimental generic containers and algorithms |
| `google.golang.org/protobuf` | v1.36.4 | Protocol Buffer runtime; decodes all demo network messages |

Sources: [go.mod:3-19]()

---

## Indirect Dependencies

These packages are pulled in transitively and marked `// indirect` in [go.mod:21-29]().

| Package | Pulled in by |
|---|---|
| `github.com/davecgh/go-spew` | `stretchr/testify` (pretty-print diffs) |
| `github.com/golang/freetype` | `llgcode/draw2d` (font rendering) |
| `github.com/pmezard/go-difflib` | `stretchr/testify` (diff output) |
| `github.com/stretchr/objx` | `stretchr/testify` (mock support) |
| `golang.org/x/image` | `llgcode/draw2d` (image primitives) |
| `golang.org/x/text` | `llgcode/draw2d` / `golang.org/x/image` |
| `gopkg.in/yaml.v3` | `stretchr/testify` (YAML test output) |

Sources: [go.mod:21-29]()

---

## Dependency Roles Diagram

The following diagram maps each direct dependency to the subsystem of the library it supports.

**Dependency → Subsystem Mapping**

```mermaid
graph LR
    subgraph "Demo Parsing Core"
        gobitread["github.com/markus-wa/gobitread"]
        snappy["github.com/golang/snappy"]
        protobuf["google.golang.org/protobuf"]
        vdf["github.com/andygrunwald/vdf"]
    end

    subgraph "Event System"
        godispatch["github.com/markus-wa/godispatch"]
    end

    subgraph "Game State / Geometry"
        geo["github.com/golang/geo"]
        quickhull["github.com/markus-wa/quickhull-go/v2"]
        ulid["github.com/oklog/ulid/v2"]
        lo["github.com/samber/lo"]
    end

    subgraph "Utilities"
        unassert["github.com/markus-wa/go-unassert"]
        pkgerrors["github.com/pkg/errors"]
        exp["golang.org/x/exp"]
    end

    subgraph "Examples Only"
        draw2d["github.com/llgcode/draw2d"]
        heatmap["github.com/markus-wa/go-heatmap/v2"]
    end

    subgraph "Testing"
        testify["github.com/stretchr/testify"]
    end

    gobitread --> |"bit-stream reading"| DemoParser["pkg/demoinfocs (parser)"]
    snappy --> |"block decompression"| DemoParser
    protobuf --> |"message decoding"| DemoParser
    vdf --> |"equipment/map data"| DemoParser
    godispatch --> |"RegisterEventHandler"| EventSystem["events package"]
    geo --> |"r3.Vector, s2 primitives"| GameState["common package"]
    quickhull --> |"Inferno.Fires convex hull"| GameState
    ulid --> |"entity unique IDs"| GameState
    lo --> |"slice utilities"| GameState
    draw2d --> |"image rendering"| Examples["_examples/heatmap"]
    heatmap --> |"heatmap rendering"| Examples
```

Sources: [go.mod:3-19]()

---

## Build Scripts

The CI workflow references the following shell scripts located under `scripts/`. These can also be run locally.

| Script | Purpose |
|---|---|
| `scripts/build.sh` | Compiles all packages and validates the build |
| `scripts/check-interfaces-generated.sh` | Verifies that generated interface files (via `ifacemaker`) are up to date |
| `scripts/lint-changes.sh` | Runs `golangci-lint` against changed files via `reviewdog` |
| `scripts/race-tests.sh` | Runs the test suite with the Go race detector enabled |
| `scripts/coverage.sh` | Runs all tests and produces a coverage report (uploaded to Codecov) |

Sources: [.github/workflows/ci.yml:45-63]()

### Protobuf Code Generation

The `msg` package contains auto-generated Go code produced from `.proto` source files. Generation is handled by [pkg/demoinfocs/msg/generate.sh:1-36]().

**Protobuf generation pipeline**

```mermaid
flowchart LR
    proto_files["proto/*.proto files\n(cstrike15_usermessages,\nnetmessages, gameevents, etc.)"]
    protoc["protoc\n(v21.3)"]
    plugin["protoc-gen-go\n(v1.28)"]
    generated["pkg/demoinfocs/msg/\n*.pb.go files"]

    proto_files --> protoc
    plugin --> protoc
    protoc --> generated
```

The script maps each `.proto` file to the Go package path `github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs/msg` using `--go_opt=M<file>=<pkg>` flags.

Sources: [pkg/demoinfocs/msg/generate.sh:1-36]()

---

## Toolchain Requirements

The following external tools are required to perform a full development build, as installed by the CI workflow:

| Tool | Version | Install Method | Purpose |
|---|---|---|---|
| Go | 1.24.x | `actions/setup-go` | Compiler and module manager |
| `golangci-lint` | v2.1.2 | install script | Static analysis and linting |
| `ifacemaker` | v1.2.1 | `go install` | Generates interface types from struct methods |
| `reviewdog` | v0.11.0 | `reviewdog/action-setup` | Posts lint results as PR/commit checks |
| `p7zip-full` | system | `apt-get` | Decompresses `.7z` test demo archives |
| `protoc` | v21.3 | manual wget | Compiles `.proto` files (only for protobuf updates) |
| `protoc-gen-go` | v1.28 | `go install` | Go code generator plugin for `protoc` |

Sources: [.github/workflows/ci.yml:19-44](), [.github/workflows/protobuf.yml:33-41]()

---

## Development Environment Setup

The following steps reproduce the environment used in CI locally:

1. **Install Go 1.24** from [https://go.dev/dl](https://go.dev/dl).

2. **Download module dependencies**:
   ```
   go mod download
   ```

3. **Install development tools**:
   ```
   go install github.com/vburenin/ifacemaker@v1.2.1
   curl -sSfL https://raw.githubusercontent.com/golangci/golangci-lint/HEAD/install.sh | sh -s -- -b $(go env GOPATH)/bin v2.1.2
   ```

4. **Build**:
   ```
   scripts/build.sh
   ```

5. **Run tests with race detection**:
   ```
   scripts/race-tests.sh
   ```

6. **Regenerate protobuf code** (only needed after `.proto` file updates):
   ```
   cd pkg/demoinfocs/msg
   ./generate.sh
   ```

Sources: [.github/workflows/ci.yml:14-63](), [pkg/demoinfocs/msg/generate.sh:1-36]()

---

## CI Integration Summary

```mermaid
flowchart TD
    push["git push / pull_request"]

    push --> ci["CI job\n(ubuntu-latest, Go 1.24.x)"]
    push --> csda["test-csda job\n(cs-demo-analyzer integration)"]

    ci --> build["scripts/build.sh"]
    ci --> check["scripts/check-interfaces-generated.sh"]
    ci --> lint["scripts/lint-changes.sh"]
    ci --> race["scripts/race-tests.sh"]
    ci --> coverage["scripts/coverage.sh → Codecov"]

    csda --> replace["go mod edit -replace\ndemoinfocs-golang → local"]
    replace --> csda_test["go test ./tests\n(cs-demo-analyzer suite)"]

    sched["Daily schedule / workflow_dispatch"] --> proto_job["Update Protobufs job"]
    proto_job --> clone["git clone GameTracking-CSGO"]
    clone --> copy["cp *.proto → pkg/demoinfocs/msg/proto"]
    copy --> gen["pkg/demoinfocs/msg/generate.sh"]
    gen --> pr["Create Pull Request\n(peter-evans/create-pull-request)"]
```

Sources: [.github/workflows/ci.yml:1-114](), [.github/workflows/protobuf.yml:1-78]()

---

# Page: Testing and Mocking

# Testing and Mocking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/entities/entities_test.go](examples/entities/entities_test.go)
- [examples/heatmap/heatmap_test.go](examples/heatmap/heatmap_test.go)
- [examples/map_metadata_test.go](examples/map_metadata_test.go)
- [examples/nade-trajectories/nade_trajectories_test.go](examples/nade-trajectories/nade_trajectories_test.go)
- [examples/net-messages/netmessages_test.go](examples/net-messages/netmessages_test.go)
- [examples/print-events/print_events_test.go](examples/print-events/print_events_test.go)
- [pkg/demoinfocs/datatables_test.go](pkg/demoinfocs/datatables_test.go)
- [pkg/demoinfocs/fake/game_rules.go](pkg/demoinfocs/fake/game_rules.go)
- [pkg/demoinfocs/fake/game_state.go](pkg/demoinfocs/fake/game_state.go)
- [pkg/demoinfocs/fake/parser.go](pkg/demoinfocs/fake/parser.go)
- [pkg/demoinfocs/fake/parser_test.go](pkg/demoinfocs/fake/parser_test.go)
- [pkg/demoinfocs/fake/participants.go](pkg/demoinfocs/fake/participants.go)
- [pkg/demoinfocs/game_rules_interface.go](pkg/demoinfocs/game_rules_interface.go)
- [pkg/demoinfocs/game_state_interface.go](pkg/demoinfocs/game_state_interface.go)
- [pkg/demoinfocs/game_state_test.go](pkg/demoinfocs/game_state_test.go)
- [pkg/demoinfocs/parser_interface.go](pkg/demoinfocs/parser_interface.go)
- [pkg/demoinfocs/parser_test.go](pkg/demoinfocs/parser_test.go)
- [pkg/demoinfocs/participants_interface.go](pkg/demoinfocs/participants_interface.go)

</details>



This page explains the fake package for mocking, writing unit tests, using test fixtures, and regression testing in demoinfocs-golang. The library provides comprehensive mock implementations for all major interfaces, enabling unit testing without parsing real demo files.

For information about the CI/CD pipeline and automated testing infrastructure, see [CI/CD Pipeline](#7.3). For debugging techniques during development, see [Debugging and Troubleshooting](#7.4).

## Testing Architecture Overview

The demoinfocs-golang library employs an interface-based design that separates unit testing from integration testing. All major components expose interfaces, with corresponding mock implementations in the `pkg/demoinfocs/fake` package built on the testify/mock framework.

### Core Testing Strategy

The testing approach consists of three layers:

| Layer | Description | Tools |
|-------|-------------|-------|
| **Unit Tests** | Test individual components with mocks | `fake.Parser`, `fake.GameState`, `stfake.Entity`, testify/assert |
| **Integration Tests** | Test with real demo files | Test fixtures in `test/cs-demos/` |
| **Regression Tests** | Automated CI testing | GitHub Actions workflows |

Sources: [pkg/demoinfocs/fake/parser.go:1-3](), [pkg/demoinfocs/parser_test.go:1-13](), [pkg/demoinfocs/game_state_test.go:1-13]()

### Auto-Generated Interfaces

All major components expose auto-generated interfaces created using the `ifacemaker` tool. This ensures complete mockability and interface compatibility.

**Interface → Mock Mapping:**

```mermaid
graph TB
    subgraph "pkg/demoinfocs (auto-generated)"
        PI["parser_interface.go\nParser interface"]
        GSI["game_state_interface.go\nGameState interface"]
        GRI["game_rules_interface.go\nGameRules interface"]
        PTI["participants_interface.go\nParticipants interface"]
    end

    subgraph "pkg/demoinfocs/fake"
        FP["fake.Parser\nmock.Mock"]
        FGS["fake.GameState\nmock.Mock"]
        FGR["fake.GameRules\nmock.Mock"]
        FPT["fake.Participants\nmock.Mock"]
    end

    subgraph "pkg/demoinfocs/sendtables/fake"
        FE["stfake.Entity\nmock.Mock"]
        FPR["stfake.Property\nmock.Mock"]
    end

    PI -.->|"implements"| FP
    GSI -.->|"implements"| FGS
    GRI -.->|"implements"| FGR
    PTI -.->|"implements"| FPT
```

Each auto-generated file contains the comment `// DO NOT EDIT: Auto generated` at the top.

Sources: [pkg/demoinfocs/parser_interface.go:1-3](), [pkg/demoinfocs/game_state_interface.go:1-3](), [pkg/demoinfocs/game_rules_interface.go:1-3](), [pkg/demoinfocs/participants_interface.go:1-3]()

## The Fake Package

The `pkg/demoinfocs/fake` package provides mock implementations for all major interfaces. These mocks are built on [testify/mock](https://github.com/stretchr/testify) and implement the corresponding auto-generated interfaces.

**Available Mock Implementations:**

| Mock Type | Package | Interface | Key Features |
|-----------|---------|-----------|--------------|
| `fake.Parser` | `pkg/demoinfocs/fake` | `demoinfocs.Parser` | Event/message dispatch simulation, frame control |
| `fake.GameState` | `pkg/demoinfocs/fake` | `demoinfocs.GameState` | Game state queries, team/player access |
| `fake.Participants` | `pkg/demoinfocs/fake` | `demoinfocs.Participants` | Player lookup and filtering |
| `fake.GameRules` | `pkg/demoinfocs/fake` | `demoinfocs.GameRules` | Match settings, ConVars |
| `stfake.Entity` | `pkg/demoinfocs/sendtables/fake` | `sendtables.Entity` | Entity property access, update callbacks |
| `stfake.Property` | `pkg/demoinfocs/sendtables/fake` | `sendtables.Property` | Property value access, update callbacks |

All mocks embed `mock.Mock` from testify, providing standard mocking capabilities like `On()`, `Return()`, and `AssertExpectations()`.

Sources: [pkg/demoinfocs/fake/parser.go:1-3](), [pkg/demoinfocs/fake/game_state.go:1-16](), [pkg/demoinfocs/fake/participants.go:1-15](), [pkg/demoinfocs/fake/game_rules.go:1-17](), [pkg/demoinfocs/game_state_test.go:11-13]()

## Parser Mock (fake.Parser)

The `fake.Parser` is the most comprehensive mock, simulating the complete parsing lifecycle with event and message dispatch.

### Parser Mock Structure

**`fake.Parser` fields and methods:**

```mermaid
graph TB
    subgraph "fake.Parser struct"
        MockBase["mock.Mock"]
        Events["Events: map[int][]any"]
        NetMessages["NetMessages: map[int][]any"]
        eventDispatcher["eventDispatcher: dp.Dispatcher"]
        msgDispatcher["msgDispatcher: dp.Dispatcher"]
        currentFrame["currentFrame: int"]
        mockFrame["mockFrame: int"]
    end

    subgraph "Setup methods"
        NewParser["NewParser()"]
        MockEvents["MockEvents(events...)"]
        MockEventsFrame["MockEventsFrame(frame, events...)"]
        MockNetMessages["MockNetMessages(messages...)"]
        MockNetMessagesFrame["MockNetMessagesFrame(frame, messages...)"]
    end

    subgraph "Execution methods"
        ParseToEnd["ParseToEnd()"]
        ParseNextFrame["ParseNextFrame()"]
        RegisterEventHandler["RegisterEventHandler(handler)"]
        RegisterNetMessageHandler["RegisterNetMessageHandler(handler)"]
    end

    Events --> MockEvents
    Events --> MockEventsFrame
    NetMessages --> MockNetMessages
    NetMessages --> MockNetMessagesFrame
    mockFrame --> MockEvents
    mockFrame --> MockNetMessages

    Events --> ParseToEnd
    NetMessages --> ParseToEnd
    Events --> ParseNextFrame
    NetMessages --> ParseNextFrame

    eventDispatcher --> RegisterEventHandler
    msgDispatcher --> RegisterNetMessageHandler
```

The mock maintains two maps (`Events` and `NetMessages`) keyed by frame number, allowing precise control over when events and messages are dispatched. `NewParser()` pre-mocks `RegisterEventHandler` and `RegisterNetMessageHandler` to return without error.

Sources: [pkg/demoinfocs/fake/parser.go:16-84]()

### Using MockEvents and MockNetMessages

The `fake.Parser` provides methods for simulating events and messages:

**`mockFrame` auto-increment behavior:**

```mermaid
flowchart LR
    call1["MockEvents(event1, event2)\nadds to frame 0, increments mockFrame"]
    call2["MockEvents(event3)\nadds to frame 1, increments mockFrame"]
    call3["MockEventsFrame(5, event4)\nadds to frame 5 explicitly"]
    parse["ParseToEnd()\ndispatches frames 0, 1, 5 in order"]

    call1 --> call2
    call2 --> call3
    call3 --> parse
```

Each call to `MockEvents()` or `MockNetMessages()` appends to the current `mockFrame` index and then increments it. This means sequential calls automatically land on different frames. Use `MockEventsFrame()` or `MockNetMessagesFrame()` for explicit frame placement.

Sources: [pkg/demoinfocs/fake/parser.go:38-70](), [pkg/demoinfocs/fake/parser_test.go:15-35]()

### Parser Mock Methods

The `fake.Parser` implements all `Parser` interface methods:

| Category | Methods | Returns |
|----------|---------|---------|
| **State Queries** | `GameState()`, `CurrentFrame()`, `CurrentTime()` | Mock values via testify |
| **Tick Information** | `TickRate()`, `TickTime()`, `Progress()` | Mock values via testify |
| **Handler Registration** | `RegisterEventHandler()`, `RegisterNetMessageHandler()` | Real `dp.HandlerIdentifier` |
| **Parsing Control** | `ParseToEnd()`, `ParseNextFrame()`, `Cancel()` | Dispatches Events/NetMessages |
| **Cleanup** | `Close()` | Mock error value |

Note that `RegisterEventHandler()` and `RegisterNetMessageHandler()` use real dispatchers from the godispatch library, meaning handlers actually receive dispatched events during test execution.

Sources: [pkg/demoinfocs/fake/parser.go:86-224](), [pkg/demoinfocs/parser_interface.go:34-122]()

## GameState Mock (fake.GameState)

The `fake.GameState` mock provides controlled access to game state queries.

**GameState Mock Methods:**

| Method Category | Methods | Return Type |
|----------------|---------|-------------|
| **Tick Information** | `IngameTick()`, `OvertimeCount()` | `int` |
| **Team Access** | `TeamCounterTerrorists()`, `TeamTerrorists()`, `Team(team)` | `*common.TeamState` |
| **Participants** | `Participants()` | `Participants` interface |
| **Game Objects** | `GrenadeProjectiles()`, `Infernos()`, `Weapons()`, `Entities()` | Maps by entity ID |
| **Special Objects** | `Bomb()`, `Hostages()` | Bomb/hostage references |
| **Game Phase** | `GamePhase()`, `IsWarmupPeriod()`, `IsFreezetimePeriod()`, `IsMatchStarted()` | Phase state |
| **Match State** | `TotalRoundsPlayed()`, `Rules()` | Match information |
| **Entity Lookup** | `EntityByHandle(handle)` | Entity by handle |

All methods return mock values configured via testify's `On()` and `Return()` pattern.

Sources: [pkg/demoinfocs/fake/game_state.go:11-112](), [pkg/demoinfocs/game_state_interface.go:10-67]()

## Other Mocks

### Participants Mock (fake.Participants)

The `fake.Participants` mock simulates player lookup and filtering:

**Available Methods:**

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `ByUserID()` | Players by user ID | `map[int]*common.Player` |
| `ByEntityID()` | Players by entity ID | `map[int]*common.Player` |
| `AllByUserID()` | All players including disconnected | `map[int]*common.Player` |
| `All()` | All players as slice | `[]*common.Player` |
| `Connected()` | Connected players | `[]*common.Player` |
| `Playing()` | Non-spectating players | `[]*common.Player` |
| `TeamMembers(team)` | Players on specific team | `[]*common.Player` |
| `FindByHandle64(handle)` | Find player by entity handle | `*common.Player` |
| `FindByPawnHandle(handle)` | Find player by pawn handle (S2 only) | `*common.Player` |
| `SpottersOf(player)` | Players who spotted target | `[]*common.Player` |
| `SpottedBy(player)` | Players spotted by target | `[]*common.Player` |

Sources: [pkg/demoinfocs/fake/participants.go:10-71](), [pkg/demoinfocs/participants_interface.go:9-58]()

### GameRules Mock (fake.GameRules)

The `fake.GameRules` mock provides match configuration:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `RoundTime()` | Round duration | `time.Duration, error` |
| `FreezeTime()` | Freeze time duration | `time.Duration, error` |
| `BombTime()` | Bomb timer | `time.Duration, error` |
| `ConVars()` | Console variables | `map[string]string` |
| `Entity()` | Underlying CCSGameRulesProxy entity | `st.Entity` |

Sources: [pkg/demoinfocs/fake/game_rules.go:12-42](), [pkg/demoinfocs/game_rules_interface.go:11-28]()

## Writing Unit Tests with Mocks

### Basic Unit Test Pattern

**Standard Unit Test Structure:**

```mermaid
flowchart TD
    Setup["1. Create Mock<br/>p := fake.NewParser()"]
    Configure["2. Configure Behavior<br/>p.On('ParseToEnd').Return(nil)"]
    MockData["3. Setup Events/Messages<br/>p.MockEvents(event1, event2)"]
    Register["4. Register Handlers<br/>p.RegisterEventHandler(handler)"]
    Execute["5. Execute<br/>err := p.ParseToEnd()"]
    Assert["6. Assert Results<br/>assert.Nil(t, err)<br/>assert.Equal(t, expected, actual)"]
    
    Setup --> Configure
    Configure --> MockData
    MockData --> Register
    Register --> Execute
    Execute --> Assert
```

Sources: [pkg/demoinfocs/fake/parser_test.go:15-62]()

### Example: Testing Event Handlers

The test in [pkg/demoinfocs/fake/parser_test.go:46-62]() demonstrates the complete pattern for testing an event handler using `ParseToEnd()`:

1. Create mock parser with `fake.NewParser()`
2. Configure `ParseToEnd()` return with `p.On("ParseToEnd").Return(nil)`
3. Add typed events with `p.MockEvents(killEvent1, killEvent2, ...)`
4. Register a typed handler: `p.RegisterEventHandler(func(e events.Kill) { ... })`
5. Call `p.ParseToEnd()`
6. Assert collected results with testify assertions

The `kill()` helper at [pkg/demoinfocs/fake/parser_test.go:37-44]() shows how to construct `events.Kill` values using `common.NewEquipment()` and `common.Player`.

Sources: [pkg/demoinfocs/fake/parser_test.go:46-62]()

### Example: Testing Net Message Handlers

The test at [pkg/demoinfocs/fake/parser_test.go:88-109]() shows the equivalent pattern for net messages using `MockNetMessages()`. Messages like `msg.CSVCMsg_CmdKeyValues` and `msg.CSVCMsg_Menu` from the `msg` package are passed directly to `MockNetMessages()` and then dispatched by `ParseToEnd()` to registered handlers.

- Net message mocking: [pkg/demoinfocs/fake/parser_test.go:91-98]()
- Handler registration: [pkg/demoinfocs/fake/parser_test.go:100-103]()

Sources: [pkg/demoinfocs/fake/parser_test.go:88-109]()

### Example: Frame-by-Frame Testing

The test at [pkg/demoinfocs/fake/parser_test.go:15-35]() demonstrates `ParseNextFrame()` dispatching only the current frame's events:

**Single-frame dispatch with `ParseNextFrame()`:**

```mermaid
flowchart LR
    MockCall1["MockEvents(kill1, kill2)\nframe 0"]
    MockCall2["MockEvents(kill3)\nframe 1"]
    PNF1["ParseNextFrame()\ndispatches frame 0 only"]
    Assert1["assert: kill1 and kill2 received"]
    PNF2["ParseNextFrame()\ndispatches frame 1"]
    Assert2["assert: kill3 received"]

    MockCall1 --> MockCall2
    MockCall2 --> PNF1
    PNF1 --> Assert1
    Assert1 --> PNF2
    PNF2 --> Assert2
```

Each `MockEvents()` call adds events to a new frame automatically. Use `MockEventsFrame(frameNum, events...)` for explicit frame control.

Sources: [pkg/demoinfocs/fake/parser_test.go:15-35]()

### GameState Mock Testing

When testing code that queries `GameState`, compose `fake.GameState` with `fake.Parser`:

**Composing `fake.Parser` with `fake.GameState`:**

```mermaid
graph TB
    subgraph "Composition"
        gs["gs := new(fake.GameState)"]
        p["p := fake.NewParser()"]
        attach["p.On(\"GameState\").Return(gs)"]
    end

    subgraph "Configuring fake.GameState"
        team["gs.On(\"TeamCounterTerrorists\").Return(ctTeamState)"]
        ptcp["gs.On(\"Participants\").Return(mockParticipants)"]
        phase["gs.On(\"GamePhase\").Return(common.GamePhaseRoundLive)"]
    end

    gs --> attach
    p --> attach
    attach --> team
    attach --> ptcp
    attach --> phase
```

Code under test receives a `demoinfocs.Parser` interface, so `*fake.Parser` satisfies it directly. Similarly, `demoinfocs.GameState` is satisfied by `*fake.GameState`.

Sources: [pkg/demoinfocs/fake/game_state.go:11-112](), [pkg/demoinfocs/fake/parser.go:16-36]()

## Testing Utilities and Helpers

### Test Data Management

The library includes test utilities for common patterns:

- **Demo File Paths**: Standardized test demo files in `test/cs-demos/`
- **Stdout Redirection**: `examples.RedirectStdout()` for capturing output in tests
- **Null Safety Testing**: Tests handle nil values gracefully (e.g., `formatPlayer(nil)`)

### Error Handling in Tests

Test patterns include comprehensive error condition testing:

```mermaid
graph TD
    subgraph "Error Test Patterns"
        EOF["Unexpected EOF handling<br/>recoverFromUnexpectedEOF()"]
        Panic["Panic recovery testing<br/>Consumer code panics"]
        Multiple["Multiple error handling<br/>First error preserved"]
        Cleanup["Resource cleanup<br/>Close() error handling"]
    end
    
    subgraph "Test Scenarios"
        ValidInput["Valid input scenarios"]
        InvalidInput["Invalid input scenarios"]
        EdgeCases["Edge case scenarios"]
        ResourceMgmt["Resource management scenarios"]
    end
    
    EOF --> InvalidInput
    Panic --> EdgeCases
    Multiple --> EdgeCases
    Cleanup --> ResourceMgmt
```

Sources: [pkg/demoinfocs/parser_test.go:70-139](), [examples/print-events/print_events_test.go:22-24]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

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



This page documents the automated workflows that validate, lint, test, and maintain the `demoinfocs-golang` repository. It covers the GitHub Actions CI pipeline (build, lint, race/regression tests, coverage) and the scheduled protobuf update pipeline. For information about running tests locally or the fake package used in tests, see [Testing and Mocking](#7.2). For information about the protobuf message definitions themselves, see [Protocol Buffer Messages](#5.2).

---

## Overview

The repository uses two GitHub Actions workflows:

| Workflow file | Name | Trigger | Purpose |
|---|---|---|---|
| [`.github/workflows/ci.yml`](.github/workflows/ci.yml:1-1)() | `CI` | Push, Pull Request | Build, lint, race tests, regression tests, coverage |
| [`.github/workflows/protobuf.yml`](.github/workflows/protobuf.yml:1-1)() | `Update Protobufs` | Daily schedule + manual dispatch | Sync `.proto` files from upstream and open a PR |

---

## CI Workflow (`ci.yml`)

### Triggers

The CI workflow runs on every `push` and every `pull_request` to any branch.

[`.github/workflows/ci.yml:1-1`](.github/workflows/ci.yml:1-1)()

### Jobs

The workflow defines two parallel jobs: `ci` and `test-csda`.

**CI job flow diagram:**

```mermaid
flowchart TD
  trigger["Push / Pull Request"]
  trigger --> ci["Job: ci"]
  trigger --> csda["Job: test-csda"]

  ci --> step_go["actions/setup-go@v5\n(Go 1.24.x)"]
  step_go --> step_reviewdog["reviewdog/action-setup@v1\n(v0.11.0)"]
  step_reviewdog --> step_checkout["actions/checkout@v4"]
  step_checkout --> step_deps["go mod download"]
  step_deps --> step_tools["Install Tools\n(p7zip, ifacemaker, golangci-lint)"]
  step_tools --> step_build["scripts/build.sh"]
  step_build --> step_iface["scripts/check-interfaces-generated.sh"]
  step_iface --> step_lint["scripts/lint-changes.sh\n(continue-on-error)"]
  step_lint --> step_race["scripts/race-tests.sh"]
  step_race --> step_coverage["scripts/coverage.sh + codecov upload"]

  csda --> csda_checkout_main["Checkout demoinfocs-golang"]
  csda_checkout_main --> csda_checkout_csda["Checkout akiver/cs-demo-analyzer (main)"]
  csda_checkout_csda --> csda_go["actions/setup-go@v5\n(from cs-demo-analyzer/go.mod)"]
  csda_go --> csda_replace["go mod edit -replace\ndemoinfocs-golang -> local"]
  csda_replace --> csda_cache["Restore demos cache\n(actions/cache@v4)"]
  csda_cache --> csda_download["Download demos\n(if cache miss)"]
  csda_download --> csda_test["go test ./tests"]
```

Sources: [`.github/workflows/ci.yml:1-115`](.github/workflows/ci.yml:1-115)()

---

### Job: `ci`

Runs on `ubuntu-latest`. All steps are sequential.

#### Step-by-Step Breakdown

| Step | Script / Action | Description |
|---|---|---|
| Install Go | `actions/setup-go@v5` | Go `1.24.x` |
| Install Reviewdog | `reviewdog/action-setup@v1` | `v0.11.0`; used by the lint step |
| Checkout | `actions/checkout@v4` | Full repo checkout |
| Download Go Deps | `go mod download` | Caches module downloads |
| Install Tools | inline `apt-get` + `go install` + `curl` | Installs `p7zip-full`, `ifacemaker@v1.2.1`, and `golangci-lint v2.1.2` |
| Build | `scripts/build.sh` | Compiles all packages |
| Check Generated Code | `scripts/check-interfaces-generated.sh` | Verifies generated interface files are up to date |
| Lint Changed Code | `scripts/lint-changes.sh` | Runs golangci-lint via reviewdog; `continue-on-error: true` |
| Race Tests | `scripts/race-tests.sh` | Runs unit tests with `-race`; skips regression set (too slow) |
| All Tests + Coverage | `scripts/coverage.sh` + `codecov` bash uploader | Full test suite for coverage measurement; uploads to Codecov |

The `REVIEWDOG_REPORTER` environment variable is set to `github-check` so that lint annotations appear inline in pull requests.

Sources: [`.github/workflows/ci.yml:5-64`](.github/workflows/ci.yml:5-64)()

---

### Job: `test-csda`

This job runs the test suite of the external project [`akiver/cs-demo-analyzer`](https://github.com/akiver/cs-demo-analyzer) against the local state of the library. This acts as an integration regression test using a real downstream consumer.

The key step uses `go mod edit -replace` to redirect the `cs-demo-analyzer`'s dependency on the published module to the locally checked-out version:

```
go mod edit -replace github.com/markus-wa/demoinfocs-golang/v5=../demoinfocs-golang
go mod tidy
```

Demo files are cached using `actions/cache@v4`, keyed by the hash of `demos.txt` from a GitLab repository. This avoids re-downloading large demo files on every run.

Sources: [`.github/workflows/ci.yml:65-115`](.github/workflows/ci.yml:65-115)()

---

## Protobuf Update Workflow (`protobuf.yml`)

This workflow keeps the `.proto` source files and generated Go code in `pkg/demoinfocs/msg/` in sync with the upstream `SteamDatabase/GameTracking-CSGO` repository.

### Triggers

| Trigger | Details |
|---|---|
| `schedule` | Daily at midnight UTC (`cron: '0 0 * * *'`) |
| `workflow_dispatch` | Manual trigger from the GitHub Actions UI |

### Pipeline Flow

**Protobuf update pipeline diagram:**

```mermaid
flowchart TD
  trigger["Schedule: Daily at 00:00 UTC\nor workflow_dispatch"]
  trigger --> checkout["actions/checkout@v2\n(demoinfocs-golang)"]
  checkout --> clone["git clone SteamDatabase/GameTracking-CSGO\n(depth=1, into /tmp/GameTracking-CSGO)"]
  clone --> copy["cp .proto files to\npkg/demoinfocs/msg/proto/"]
  copy --> diff{"git status --porcelain\nany changes?"}
  diff -- "No changes" --> exit["Exit (PROTOBUFS_CHANGED=false)"]
  diff -- "Changed" --> install_go["actions/setup-go@v5\n(Go 1.24.x)"]
  install_go --> install_tools["Install protoc v21.3\n+ protoc-gen-go@v1.28"]
  install_tools --> generate["cd pkg/demoinfocs/msg\n./generate.sh"]
  generate --> commit["Record GameTracking-CSGO HEAD SHA\n(COMMIT_SHA)"]
  commit --> pr["peter-evans/create-pull-request@v3\nbranch: update-protobufs\ntitle: protobuf: updated to SHA"]
  pr --> print["Print PR number"]
```

Sources: [`.github/workflows/protobuf.yml:1-79`](.github/workflows/protobuf.yml:1-79)()

### Proto Files Copied

The following `.proto` files are copied from `GameTracking-CSGO/Protobufs/` into `pkg/demoinfocs/msg/proto/`:

| File |
|---|
| `cstrike15_usermessages.proto` |
| `cstrike15_gcmessages.proto` |
| `engine_gcmessages.proto` |
| `netmessages.proto` |
| `steammessages.proto` |
| `gcsdk_gcmessages.proto` |
| `networkbasetypes.proto` |
| `network_connection.proto` |

Sources: [`.github/workflows/protobuf.yml:16-17`](.github/workflows/protobuf.yml:16-17)()

### Code Generation

After the `.proto` files are updated, the workflow runs `pkg/demoinfocs/msg/generate.sh`, which invokes `protoc` with `protoc-gen-go` to produce the Go source files in the `msg` package.

The `generate.sh` script maps each `.proto` file to the Go package `github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs/msg` via `--go_opt=M<file>=<package>` flags.

Sources: [`pkg/demoinfocs/msg/generate.sh:1-37`](pkg/demoinfocs/msg/generate.sh:1-37)()

### Pull Request Creation

If any `.proto` file changed, `peter-evans/create-pull-request@v3` opens (or updates) a PR on the `update-protobufs` branch. The PR title and commit message include the exact `HEAD` SHA of `GameTracking-CSGO` for traceability.

A `CUSTOM_GITHUB_TOKEN` secret (not the default `GITHUB_TOKEN`) is required for this step, because PRs opened with the default token do not trigger other CI workflows.

Sources: [`.github/workflows/protobuf.yml:57-73`](.github/workflows/protobuf.yml:57-73)()

---

## Linting Configuration (`.golangci.yml`)

The CI pipeline uses `golangci-lint v2.1.2`, configured via [`.golangci.yml`](.golangci.yml:1-48)().

### Enabled Linters

| Category | Linters |
|---|---|
| **Formatters** | `gci`, `gofmt`, `gofumpt`, `goimports` |
| **Correctness** | `govet`, `staticcheck`, `ineffassign`, `unused`, `bodyclose`, `rowserrcheck` |
| **Complexity** | `gocyclo`, `gocognit`, `nestif`, `nakedret` |
| **Style** | `revive`, `gocritic`, `whitespace`, `misspell`, `asciicheck`, `unconvert`, `unparam`, `dogsled` |
| **Security** | `gosec` |
| **Performance** | `prealloc` |
| **Other** | `dupl`, `exhaustive`, `goconst`, `goprintffuncname`, `noctx`, `nolintlint`, `godox` |

### Excluded Paths

The following paths are excluded from linting:

- `parser_interface.go` — auto-generated interface file
- `*.pb.go` — protobuf-generated Go files

Sources: [`.golangci.yml:1-48`](.golangci.yml:1-48)()

---

## Relationship Between Scripts and CI Steps

The following diagram maps CI steps to the shell scripts they invoke:

```mermaid
flowchart LR
  ci_build["CI Step: Build"] --> build_sh["scripts/build.sh"]
  ci_iface["CI Step: Check Generated Code"] --> check_iface_sh["scripts/check-interfaces-generated.sh"]
  ci_lint["CI Step: Lint Changed Code"] --> lint_sh["scripts/lint-changes.sh"]
  lint_sh --> golangci["golangci-lint v2.1.2\n(.golangci.yml)"]
  lint_sh --> reviewdog["reviewdog\n(REVIEWDOG_REPORTER=github-check)"]
  ci_race["CI Step: Race Tests"] --> race_sh["scripts/race-tests.sh"]
  race_sh --> go_test_race["go test -race -short ./..."]
  ci_coverage["CI Step: All Tests + Coverage"] --> coverage_sh["scripts/coverage.sh"]
  coverage_sh --> go_test_full["go test ./...\n(full regression set)"]
  coverage_sh --> codecov["codecov.io bash uploader"]
```

Sources: [`.github/workflows/ci.yml:45-63`](.github/workflows/ci.yml:45-63)(), [`README.md:253-270`](README.md:253-270)()

---

## Status Badges

The `README.md` includes a Build Status badge pointing to the `ci.yml` workflow on the `master` branch:

```
[![Build Status](https://img.shields.io/github/actions/workflow/status/markus-wa/demoinfocs-golang/ci.yml?branch=master&style=flat-square)](...)
[![codecov](https://img.shields.io/codecov/c/github/markus-wa/demoinfocs-golang?style=flat-square)](...)
```

Sources: [`README.md:6-7`](README.md:6-7)()

---

# Page: Debugging and Troubleshooting

# Debugging and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [README.md](README.md)
- [examples/entities/README.md](examples/entities/README.md)
- [examples/entities/entities.go](examples/entities/entities.go)
- [examples/net-messages/README.md](examples/net-messages/README.md)
- [examples/net-messages/netmessages.go](examples/net-messages/netmessages.go)
- [examples/print-events/print_events.go](examples/print-events/print_events.go)
- [pkg/demoinfocs/debug_on.go](pkg/demoinfocs/debug_on.go)
- [pkg/demoinfocs/demoinfocs_test.go](pkg/demoinfocs/demoinfocs_test.go)
- [pkg/demoinfocs/examples_test.go](pkg/demoinfocs/examples_test.go)
- [pkg/demoinfocs/net_messages.go](pkg/demoinfocs/net_messages.go)
- [pkg/demoinfocs/parser.go](pkg/demoinfocs/parser.go)
- [pkg/demoinfocs/parsing.go](pkg/demoinfocs/parsing.go)
- [pkg/demoinfocs/stringtables.go](pkg/demoinfocs/stringtables.go)

</details>



This document covers debugging utilities, error handling mechanisms, and troubleshooting techniques for the demoinfocs-golang library. It focuses on development-time debugging features and runtime error diagnosis.

For testing strategies and mock implementations, see [Testing and Mocking](#7.2). For build and deployment issues, see [CI/CD Pipeline](#7.3).

## Debug Build System

The library includes a comprehensive debugging system that can be enabled using Go build tags and controlled via compile-time flags.

### Debug Build Tags

Debug functionality is conditionally compiled using the `debugdemoinfocs` build tag:

```mermaid
flowchart TD
    BuildCommand["go build/run command"]
    BuildTag{"-tags debugdemoinfocs"}
    NormalBuild["Normal Build<br/>debug_off.go"]
    DebugBuild["Debug Build<br/>debug_on.go"]
    
    BuildCommand --> BuildTag
    BuildTag -->|"No"| NormalBuild
    BuildTag -->|"Yes"| DebugBuild
    
    DebugBuild --> DebugFlags["Debug Control Flags<br/>debugGameEvents<br/>debugServerClasses<br/>debugIngameTicks"]
    
    DebugFlags --> LDFlags["-ldflags overrides<br/>Runtime control"]
```

Sources: [pkg/demoinfocs/debug_on.go:1-29]()

### Debug Control Variables

The debug system uses string-based flags that can be overridden at compile time:

| Variable | Default | Purpose |
|----------|---------|---------|
| `debugGameEvents` | `"YES"` | Print game event details |
| `debugServerClasses` | `"NO"` | Dump server class definitions |
| `debugIngameTicks` | `"NO"` | Output tick progression |

Sources: [pkg/demoinfocs/debug_on.go:20-29]()

### Compile-Time Debug Control

Debug flags can be controlled via `ldflags` during compilation:

```bash
go run -tags debugdemoinfocs \
  -ldflags="-X 'github.com/markus-wa/demoinfocs-golang/v5/pkg/demoinfocs.debugServerClasses=YES'" \
  examples/print-events/print_events.go -demo example.dem
```

Sources: [pkg/demoinfocs/debug_on.go:20-22](), [README.md:225-237]()

## Debug Output Types

### Game Event Debugging

The `debugGameEvent` function provides detailed output for all game events with type-specific data extraction:

```mermaid
graph TD
    GameEventMessage["CMsgSource1LegacyGameEvent"]
    EventDescriptor["CMsgSource1LegacyGameEventListDescriptorT"]
    
    GameEventMessage --> debugGameEvent
    EventDescriptor --> debugGameEvent
    
    debugGameEvent --> TypeCheck{"Value Type"}
    
    TypeCheck --> StringType["typeStr = 1<br/>GetValString()"]
    TypeCheck --> FloatType["typeFloat = 2<br/>GetValFloat()"]
    TypeCheck --> LongType["typeLong = 3<br/>GetValLong()"]
    TypeCheck --> ShortType["typeShort = 4<br/>GetValShort()"]
    TypeCheck --> ByteType["typeByte = 5<br/>GetValByte()"]
    TypeCheck --> BoolType["typeBool = 6<br/>GetValBool()"]
    TypeCheck --> Uint64Type["typeUint64 = 7<br/>GetValUint64()"]
    
    StringType --> Output["fmt.Println<br/>GameEvent: [name] Data: [map]"]
    FloatType --> Output
    LongType --> Output
    ShortType --> Output
    ByteType --> Output
    BoolType --> Output
    Uint64Type --> Output
```

Sources: [pkg/demoinfocs/debug_on.go:29-65]()

### Tick Debugging

The `debugIngameTick` function outputs the current tick number when enabled:

```go
func debugIngameTick(tickNr int) {
    if debugIngameTicks == yes {
        fmt.Printf("IngameTick=%d\n", tickNr)
    }
}
```

Sources: [pkg/demoinfocs/debug_on.go:67-71]()

### Server Class Debugging

The `debugAllServerClasses` function dumps complete server class definitions when enabled:

```go
func debugAllServerClasses(classes st.ServerClasses) {
    if debugServerClasses == yes {
        for _, sc := range classes.All() {
            fmt.Println(sc)
            fmt.Println()
        }
    }
}
```

This is particularly useful for understanding the structure of entities in the game.

Sources: [pkg/demoinfocs/debug_on.go:73-80]()

## Error Handling and Warning System

### Parser Warning Events

The library uses a structured warning system through `events.ParserWarn` for non-fatal errors:

```mermaid
flowchart TD
    ErrorSources["Error Sources"]
    
    ErrorSources --> UnknownPlayers["Unknown Player References<br/>Invalid SteamID32 lookups"]
    ErrorSources --> UnknownMessages["Unknown Message Types<br/>Unhandled SayText2 MsgName"]
    
    UnknownPlayers --> ParserWarn["events.ParserWarn<br/>Message: error description"]
    UnknownMessages --> ParserWarn
    
    ParserWarn --> EventDispatcher["Event Dispatcher"]
    EventDispatcher --> UserHandlers["User Event Handlers"]
    
    ParserWarn --> UnassertError["unassert.Error<br/>Development assertions"]
```

Sources: [pkg/demoinfocs/net_messages.go:85-89](), [pkg/demoinfocs/net_messages.go:97-101]()

### Error Handling Patterns

The library follows consistent error handling patterns:

1. **Unknown Message Types:**
   ```go
   default:
       errMsg := fmt.Sprintf("skipped sending ChatMessageEvent for SayText2 with unknown MsgName %q", msg.GetMessagename())
       p.eventDispatcher.Dispatch(events.ParserWarn{Message: errMsg})
       unassert.Error(errMsg)
   ```

2. **Missing Entity References:**
   ```go
   player, ok := p.gameState.playersBySteamID32[steamID32]
   if !ok {
       errMsg := fmt.Sprintf("rank update for unknown player with SteamID32=%d", steamID32)
       p.eventDispatcher.Dispatch(events.ParserWarn{Message: errMsg})
       unassert.Error(errMsg)
   }
   ```

Sources: [pkg/demoinfocs/net_messages.go:84-89](), [pkg/demoinfocs/net_messages.go:96-101]()

## Troubleshooting Common Issues

### Message Processing Errors

Common issues in user message handling:

| Issue | Location | Debug Approach |
|-------|----------|----------------|
| Protocol buffer decode failures | `sayText`, `sayText2`, `rankUpdate` handlers | Enable debug messages, check message format |
| Unknown player references | Rank updates, chat messages | Verify player connection state |
| Unhandled message types | `SayText2` message names | Add new message type handlers |

**Sources:** [pkg/demoinfocs/user_messages.go:96-121]()

### Debug Information Flow

```mermaid
sequenceDiagram
    participant DemoFile as "Demo File"
    participant Parser as "Parser"
    participant MessageHandler as "Message Handler"
    participant DebugSystem as "Debug System"
    participant EventDispatcher as "Event Dispatcher"
    participant UserCode as "User Code"
    
    DemoFile->>Parser: Demo data
    Parser->>DebugSystem: debugDemoCommand()
    Parser->>MessageHandler: Handle message
    MessageHandler->>DebugSystem: debugGameEvent()
    MessageHandler->>EventDispatcher: ParserWarn event
    MessageHandler->>DebugSystem: debugUnhandledMessage()
    EventDispatcher->>UserCode: Warning events
    DebugSystem->>UserCode: Console output
```

**Sources:** [pkg/demoinfocs/debug_on.go:31-119](), [pkg/demoinfocs/user_messages.go:13-35]()

### Performance Debugging

Debug output can impact performance significantly:

1. **Game Event Debugging:** High frequency output for every game event
2. **Tick Debugging:** Console output for each game tick
3. **Server Class Debugging:** Large data dumps during initialization

For production analysis, disable unnecessary debug flags and use selective logging.

**Sources:** [pkg/demoinfocs/debug_on.go:42-79]()

### Unknown Message Handling

The library tracks unhandled network messages for development purposes:

```mermaid
graph TD
    NetworkMessage["Network Message"]
    MessageRouter["Message Router"]
    KnownHandler{"Known Handler?"}
    
    NetworkMessage --> MessageRouter
    MessageRouter --> KnownHandler
    
    KnownHandler -->|Yes| ProcessMessage["Process Message"]
    KnownHandler -->|No| DebugOutput["debugUnhandledMessage<br/>id + name"]
    
    DebugOutput --> LogUnhandled["Log for future implementation"]
```

This helps identify missing message handlers during development and testing with new demo file formats.

**Sources:** [pkg/demoinfocs/debug_on.go:69-73]()