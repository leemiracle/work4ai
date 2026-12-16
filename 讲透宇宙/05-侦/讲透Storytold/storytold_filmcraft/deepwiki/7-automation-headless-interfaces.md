<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/filmcraft · page 7 Automation & Headless Interfaces · fetched 2026-11-16 -->

# Automation & Headless Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mcp.json](.mcp.json)
- [crates/automation/Cargo.toml](crates/automation/Cargo.toml)
- [crates/automation/src/bridge.rs](crates/automation/src/bridge.rs)
- [crates/automation/src/lib.rs](crates/automation/src/lib.rs)
- [crates/automation/src/long_job.rs](crates/automation/src/long_job.rs)
- [crates/automation/src/server.rs](crates/automation/src/server.rs)
- [crates/engine/src/commands.rs](crates/engine/src/commands.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/sequence_inspect_tests.rs](crates/engine/src/sequence_inspect_tests.rs)
- [crates/engine/src/timeline_move_tests.rs](crates/engine/src/timeline_move_tests.rs)
- [docs/agents.md](docs/agents.md)
- [docs/control-protocol.md](docs/control-protocol.md)

</details>



## Purpose and Scope
FilmCraft is architected from the ground up to be fully operable via automation surfaces, enabling headless background rendering, programmatic testing, and agent-driven video editing workflows. Every user-visible action maps to a stable command ID dispatched through `Session::execute` [crates/engine/src/commands.rs:1-17], [crates/engine/src/lib.rs:3-7]. 

This page provides a high-level overview of the automation layers, which include a loopback TCP control channel, an official Model Context Protocol (MCP) server (`filmcraft-automation`), and the command-line interface (`filmcraft-cli`). 

For deep technical specifications, refer to the child pages:
- [Control Protocol](#7.1)
- [MCP Server & Agent Workflows](#7.2)
- [CLI Tool](#7.3)

---

## 7.1 Control Protocol
The desktop application can expose a loopback TCP control channel by passing `--control <port>` or setting `FILMCRAFT_CONTROL_PORT` [docs/control-protocol.md:3-4]. It accepts one JSON request per line and returns one JSON reply per line [docs/control-protocol.md:5-12]. 

Request handlers are implemented in `crates/ui-egui/src/control.rs` [docs/control-protocol.md:14], bridging automation commands to UI actions or engine execution (`engine.execute`), synthetic mouse input (`ui.click`, `ui.drag`), layout inspection (`ui.inspect`, `ui.elements`), and raster capture (`ui.screenshot`).

```mermaid
graph TD
    Client[("TCP Client / Agent")] -->|"JSON-Line Request"| Listener["Loopback TCP Listener\n(FILMCRAFT_CONTROL_PORT)"]
    Listener --> Dispatcher["Control Router\ncrates/ui-egui/src/control.rs"]
    Dispatcher -->|"ui.* methods"| UIState["egui UI State & Elements"]
    Dispatcher -->|"engine.execute"| EngineSession["Session::execute\ncrates/engine/src/commands.rs"]
```
*Diagram 1: Control Protocol Routing Architecture bridging external JSON-line inputs to UI and engine code entities.*

**Sources:**
- `docs/control-protocol.md:3-33`
- `crates/engine/src/commands.rs:1-17`

For detailed protocol messages, coordinate systems, focus policies, and element identification schemes, see [Control Protocol](#7.1).

---

## 7.2 MCP Server & Agent Workflows
The `filmcraft-automation` crate implements an official Model Context Protocol (MCP) server using the `rmcp` SDK [crates/automation/src/lib.rs:1-10], [crates/automation/Cargo.toml:18]. It operates over stdio and supports two primary backends configured via `crates/automation/src/server.rs`:
1. **Headless Mode**: Drives an in-process `Session` directly, requiring no window or GPU display context [crates/automation/src/server.rs:18], [crates/agents.md:14].
2. **Bridge Mode**: Connects to a running desktop application instance via `BridgeClient`, forwarding commands over the TCP control channel [crates/automation/src/server.rs:19], [crates/automation/src/bridge.rs:1-30].

```mermaid
graph TD
    MCPClient["AI Client (e.g. Claude Code)"] -->|"stdio JSON-RPC"| MCPServer["FilmcraftMcp\ncrates/automation/src/server.rs"]
    MCPServer -->|"Headless"| SessionCore["Arc<Mutex<Session>>\ncrates/engine/src/lib.rs"]
    MCPServer -->|"Bridge"| BridgeClient["BridgeClient\ncrates/automation/src/bridge.rs"]
    BridgeClient -->|"TCP JSON-Lines"| DesktopApp["FilmCraft Desktop App"]
```
*Diagram 2: MCP Server Dual-Mode Architecture mapping tool calls to headless engine sessions or bridge clients.*

Additionally, long-running operations like media exports (`file.exportMedia` with `wait: true`) execute as background jobs via `long_job.rs`, streaming `notifications/progress` back to the MCP client while keeping the session responsive to poll queries [crates/automation/src/long_job.rs:1-10]. Configurations for AI tool integrations are stored in `.mcp.json` [docs/agents.md:17-24], [.mcp.json:1-12].

**Sources:**
- `crates/automation/src/lib.rs:1-10`
- `crates/automation/src/server.rs:1-40`
- `crates/automation/src/bridge.rs:1-30`
- `crates/automation/src/long_job.rs:1-10`
- `docs/agents.md:8-100`

For full tool catalogs, prompt conventions, progress/cancellation flows, and agent configuration files, see [MCP Server & Agent Workflows](#7.2).

---

## 7.3 CLI Tool
The `filmcraft-cli` binary acts as the primary utility for command-line execution, batch processing, media probing, and MCP server hosting. It exposes a structured subcommand hierarchy supporting operations such as direct project execution (`exec`), batch command evaluation (`run`), timeline/project inspection (`inspect`), schema description (`describe`), asset ingestion (`import`), sequence export (`export`), frame rendering (`render`), file stream probing (`probe`), and MCP daemon launch (`mcp`).

**Sources:**
- `docs/agents.md:10-30`
- `.mcp.json:1-12`

For parameter descriptions, exit codes, and subcommand syntax, see [CLI Tool](#7.3).

---

