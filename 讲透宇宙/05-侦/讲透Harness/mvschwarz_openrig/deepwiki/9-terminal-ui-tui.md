<!-- source: DeepWiki mcp.deepwiki.com · repo mvschwarz/openrig · page 9 Terminal UI (TUI) · fetched 2026-11-13 -->

# Terminal UI (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/tui/src/commands/registry.ts](packages/tui/src/commands/registry.ts)
- [packages/tui/src/daemon-client.ts](packages/tui/src/daemon-client.ts)
- [packages/tui/src/demo-data.ts](packages/tui/src/demo-data.ts)
- [packages/tui/src/hydrate.ts](packages/tui/src/hydrate.ts)
- [packages/tui/src/index.ts](packages/tui/src/index.ts)
- [packages/tui/src/input.ts](packages/tui/src/input.ts)
- [packages/tui/src/main.ts](packages/tui/src/main.ts)
- [packages/tui/src/render.ts](packages/tui/src/render.ts)
- [packages/tui/src/sections.ts](packages/tui/src/sections.ts)
- [packages/tui/src/state.ts](packages/tui/src/state.ts)
- [packages/tui/src/types.ts](packages/tui/src/types.ts)
- [packages/tui/test/actions.test.ts](packages/tui/test/actions.test.ts)
- [packages/tui/test/daemon-client.test.ts](packages/tui/test/daemon-client.test.ts)
- [packages/tui/test/grammar.test.ts](packages/tui/test/grammar.test.ts)
- [packages/tui/test/hydrate.test.ts](packages/tui/test/hydrate.test.ts)
- [packages/tui/test/input-stream.test.ts](packages/tui/test/input-stream.test.ts)
- [packages/tui/test/render-regressions.test.ts](packages/tui/test/render-regressions.test.ts)
- [packages/tui/test/stylize.test.ts](packages/tui/test/stylize.test.ts)

</details>



## Purpose and Scope

The OpenRig Terminal UI (`openrig-tui`) is a zero-synthesis terminal cockpit that provides mission-control visibility and operational control over multi-agent coding topologies `[packages/tui/src/main.ts:5-16]()`. Operating as a pure rendering and navigation shell over the daemon's existing HTTP projections, the TUI introduces no parallel data models or client-side threshold heuristics `[packages/tui/src/types.ts:1-4]()`, `[packages/tui/src/hydrate.ts:4-16]()`. 

This page serves as a high-level overview of the TUI architecture and links to detailed child pages for sub-systems.

```mermaid
graph TD
    User["User Input"] --> InputDecoder["createInputDecoder\n[packages/tui/src/input.ts:113-133]()"]
    InputDecoder --> ViewState["createViewState\n[packages/tui/src/state.ts:45-118]()"]
    ViewState --> Renderer["renderScreen\n[packages/tui/src/render.ts:1-35]()"]
    Daemon["Daemon HTTP API"] --> Hydrator["hydrateSnapshot\n[packages/tui/src/hydrate.ts:4-24]()"]
    Hydrator --> FleetSnapshot["FleetSnapshot\n[packages/tui/src/types.ts:1-54]()"]
    FleetSnapshot --> Renderer
    ViewState --> Renderer
    Renderer --> Output["Terminal Output & Hit Maps"]
```
*Diagram 1: Natural Language Space to Code Entity Space mapping the primary TUI data flow from daemon endpoints to terminal display.*

**Sources:** `[packages/tui/src/main.ts:5-16]()`, `[packages/tui/src/hydrate.ts:4-24]()`, `[packages/tui/src/input.ts:113-133]()`, `[packages/tui/src/state.ts:45-118]`, `[packages/tui/src/types.ts:1-54]()`, `[packages/tui/src/render.ts:1-35]()`.

---

## 9.1 Render Pipeline and State Model

The TUI state management centers on a single instance-scoped view-state store driven by a pure reducer pattern `[packages/tui/src/state.ts:6-12]()`. Data flows from the daemon via `DaemonClient` into `hydrateSnapshot` to populate the `FleetSnapshot` `[packages/tui/src/hydrate.ts:4-24]()`. The hand-rolled ANSI renderer (`renderScreen`) consumes this snapshot alongside the view state to emit exact terminal layout lines and interactive hit maps `[packages/tui/src/render.ts:9-15]()`. 

Input processing is handled by `createInputDecoder`, which decodes raw bytes (including mouse events via xterm SGR reporting) into discrete actions `[packages/tui/src/input.ts:1-5]()`, `[packages/tui/src/input.ts:113-133]()`. All available commands are strictly cataloged in `COMMAND_REGISTRY`, ensuring that grammar parsing, UI command palettes, and programmatic operations share a single source of truth `[packages/tui/src/commands/registry.ts:1-8]()`.

For full technical specifications, see [Render Pipeline and State Model](#9.1).

**Sources:** `[packages/tui/src/hydrate.ts:4-24]()`, `[packages/tui/src/input.ts:1-133]()`, `[packages/tui/src/render.ts:9-15]()`, `[packages/tui/src/state.ts:6-118]()`, `[packages/tui/src/commands/registry.ts:1-8]()`.

---

## 9.2 Views: Topology, Pulse, Health, Terminals

The TUI organizes fleet telemetry across multiple specialized views. The topology view provides canvas rendering with pluggable glyph styles and graph layouts `[packages/tui/src/topology/render-graph.ts]()`. The pulse model aggregates cross-agent execution and activity flows `[packages/tui/src/render.ts:20-23]()`, while the health view surfaces canonical findings and resource pressures `[packages/tui/src/render.ts:33-35]()`. 

Live refresh cycles are managed by `createLiveRefresh` to poll updates without manual intervention `[packages/tui/src/main.ts:23]()`, and static demo fixtures (`demoSnapshot`) allow offline evaluation `[packages/tui/src/main.ts:20]()`.

For details on glyphs, themes, and live data binding, see [Views: Topology, Pulse, Health, Terminals](#9.2).

**Sources:** `[packages/tui/src/main.ts:20-23]()`, `[packages/tui/src/render.ts:20-35]()`.

---

## 9.3 Crash Cart and Recovery Cockpit

When the control plane or daemon encounters failures, the TUI shifts into a recovery cockpit mode. The crash-cart rendering engine evaluates unverified evidence and daemon down states `[packages/tui/src/render.ts:24-28]()`. Operators can inspect event ledgers via `buildLedgerExplorer` `[packages/tui/src/render.ts:26]()`, preview restore plans, and execute recovery orchestrations through integrated conductor routes.

For deeper coverage of recovery flows and ledger inspection, see [Crash Cart and Recovery Cockpit](#9.3).

**Sources:** `[packages/tui/src/render.ts:24-28]()`.

---

## Input and Event Dispatch Architecture

```mermaid
graph TD
    RawInput["Raw Terminal Bytes"] --> Decoder["createInputDecoder\n[packages/tui/src/input.ts:113-133]()"]
    Decoder --> KeyAction["resolveKeyAction\n[packages/tui/src/input.ts]()"]
    Decoder --> EscapeAction["resolveEscapeAction\n[packages/tui/src/input.ts:147-163]()"]
    KeyAction --> Dispatch["dispatch(action)\n[packages/tui/src/state.ts:91-107]()"]
    EscapeAction --> Dispatch
    Dispatch --> StateStore["ViewStateStore\n[packages/tui/src/state.ts:45-118]()"]
    StateStore --> Subscriber["listener callbacks\n[packages/tui/src/state.ts:113-116]()"]
```
*Diagram 2: Natural Language Space to Code Entity Space illustrating the lifecycle of keyboard and control events through decoding and state reduction.*

**Sources:** `[packages/tui/src/input.ts:113-163]()`, `[packages/tui/src/state.ts:45-118]()`.

---

