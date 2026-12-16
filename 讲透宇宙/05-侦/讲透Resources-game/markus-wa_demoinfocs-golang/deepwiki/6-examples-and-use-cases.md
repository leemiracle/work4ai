<!-- source: DeepWiki mcp.deepwiki.com · repo markus-wa/demoinfocs-golang · page 6 Examples and Use Cases · fetched 2026-11-16 -->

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

