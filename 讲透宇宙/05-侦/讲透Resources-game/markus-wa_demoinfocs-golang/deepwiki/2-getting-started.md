<!-- source: DeepWiki mcp.deepwiki.com · repo markus-wa/demoinfocs-golang · page 2 Getting Started · fetched 2026-11-16 -->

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

