<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/figcraft · page 7 Automation Interfaces · fetched 2026-11-16 -->

# Automation Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/tools.rs](crates/engine/src/tools.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/icons.rs](crates/ui-egui/src/icons.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [docs/cli.md](docs/cli.md)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/parity-checklist.md](docs/parity-checklist.md)
- [docs/ui-parity.md](docs/ui-parity.md)

</details>



## Purpose and Scope

This page provides an architectural overview of FigCraft's automation interfaces, which enable programmatic control, headless execution, agent integration, and extensible sandboxing. FigCraft exposes several entry points for automated workflows, ranging from command-line file conversion to real-time localhost JSON inter-process communication (IPC), Model Context Protocol (MCP) servers, and WebAssembly-based plugin runtimes. 

For deep technical details, see the child pages:
- [figcraft-cli](#7.1) — CLI subcommands (`info`, `export`, `convert`, `render`, `run`, `mcp`, `perf`), file handling, and performance profiling.
- [Control Protocol](#7.2) — Localhost JSON IPC (`ControlRequest`/`ControlReply`, drain and handle loops, `ui.*` and `engine.execute` methods, and viewport screenshots).
- [MCP Server & Tooling](#7.3) — `crates/mcp` tool definitions, property normalization, agent workflows, and attaching to a running desktop app instance.
- [Plugin System](#7.4) — `wasmi` sandbox integration, plugin SDK, example plugins, directory browsing UI, and server hosting.

---

## Automation Architecture Overview

FigCraft decouples document mutation and rendering from its frontend shells (`ui-egui`) and native binaries (`apps/figcraft`, `figcraft-cli`), allowing identical core commands to be driven interactively by users or programmatically by scripts, agents, and local sockets.

```mermaid
graph TD
    CLI[""figcraft-cli""_docs/cli.md] -->|Headless Commands| Engine[""figcraft_engine::Session""_crates/ui-egui/src/lib.rs]
    Agent[""MCP Agent""_docs/control-protocol.md] -->|Stdio / Socket| MCP[""crates/mcp""_docs/cli.md]
    MCP --> Engine
    App[""apps/figcraft""_docs/control-protocol.md] -->|Localhost IPC| ControlServer[""apps/figcraft/src/control_server.rs""_docs/control-protocol.md]
    ControlServer -->|Drain Queue| UI[""crates/ui-egui/src/control.rs""_crates/ui-egui/src/control.rs]
    UI --> Engine
    Plugin[""wasmi Plugin SDK""_crates/ui-egui/src/lib.rs] -->|Sandbox API| Engine
```

Sources: `docs/cli.md`, `docs/control-protocol.md`, `crates/ui-egui/src/lib.rs`, `crates/ui-egui/src/control.rs`

---

## CLI & Headless Execution

The `figcraft-cli` binary provides full headless access to FigCraft's engine, enabling document inspection, multi-format export, batch format conversion, rendering, automated command script execution (`run`), and performance profiling. It initializes font databases identically to the desktop application, supporting system fonts or headless mode restrictions (`--no-system-fonts`) for deterministic outputs in CI environments (`[docs/cli.md:1-22]`).

For details on CLI subcommands, script execution parsing, and performance profiling, see [figcraft-cli](#7.1).

Sources: `docs/cli.md`

---

## Control Protocol & Localhost IPC

The desktop application can run a localhost TCP listener (`127.0.0.1:<port>`) using newline-delimited JSON payloads (`[docs/control-protocol.md:1-22]`). Incoming requests are parsed into `ControlRequest` structures, queued, and dispatched on the UI thread during frame processing via `crates/ui-egui/src/control.rs` (`[crates/ui-egui/src/control.rs:1-111]`). This ensures that replies accurately reflect active UI states, canvas geometry, and window layouts.

```mermaid
sequenceDiagram
    participant Client as "External Process"
    participant Server as "control_server.rs"
    participant UI as "crates/ui-egui/src/control.rs"
    participant Engine as "figcraft_engine::Session"

    Client->>Server: "Newline-delimited JSON ControlRequest"
    Server->>UI: "Queue request on app.control_queue"
    Note over UI: "Frame start: drain queue"
    UI->>Engine: "Execute engine.execute / ui.inspect"
    Engine-->>UI: "Result / Value"
    UI-->>Server: "ControlReply (ok / error)"
    Server-->>Client: "JSON Reply Line"
```

Sources: `docs/control-protocol.md`, `crates/ui-egui/src/control.rs`

For details on window targeting, specific IPC methods (`engine.execute`, `document.inspect`, `ui.inspect`, `ui.screenshot`), and timeout handling, see [Control Protocol](#7.2).

---

## MCP Server & Tooling

The Model Context Protocol (MCP) server integration (`crates/mcp`) maps natural language agent instructions and structured tool calls directly onto FigCraft's engine commands and property normalization pipelines. Agents can inspect document trees, create nodes, modify styles, apply auto-layout constraints, and execute workflows either headlessly or by attaching to a running desktop instance via `--control PORT` (`[docs/cli.md:128-132]`).

For details on MCP toolsets, property normalization heuristics, and agent attachment workflows, see [MCP Server & Tooling](#7.3).

Sources: `docs/cli.md`, `docs/control-protocol.md`

---

## Plugin System & Sandbox

FigCraft embeds the `wasmi` WebAssembly interpreter to host third-party and built-in plugins in a strict security sandbox (`[crates/ui-egui/src/lib.rs:42]`). Plugins interact with open documents exclusively through the FigCraft Plugin SDK, which exposes controlled APIs for layer manipulation, asset management, and custom UI panels. The frontend provides directory browsing UI (`crates/ui-egui/src/plugins_ui.rs`) to load, manage, and execute plugins.

For details on the wasmi sandbox setup, plugin SDK bindings, sample plugins, and hosting servers, see [Plugin System](#7.4).

Sources: `crates/ui-egui/src/lib.rs`

---

