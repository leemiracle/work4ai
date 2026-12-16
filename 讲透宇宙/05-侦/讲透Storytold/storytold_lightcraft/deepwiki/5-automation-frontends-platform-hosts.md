<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/lightcraft · page 5 Automation, Frontends & Platform Hosts · fetched 2026-11-16 -->

# Automation, Frontends & Platform Hosts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/lightcraft-cli/src/main.rs](apps/lightcraft-cli/src/main.rs)
- [apps/lightcraft-cli/tests/cli.rs](apps/lightcraft-cli/tests/cli.rs)
- [apps/lightcraft-web/src/web.rs](apps/lightcraft-web/src/web.rs)
- [apps/lightcraft/src/main.rs](apps/lightcraft/src/main.rs)
- [crates/gpu/src/backend.rs](crates/gpu/src/backend.rs)
- [crates/mcp/src/headless.rs](crates/mcp/src/headless.rs)
- [crates/mcp/src/tests.rs](crates/mcp/src/tests.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [docs/mcp.md](docs/mcp.md)

</details>



This page provides an overview of LightCraft's deployment surfaces, embedding hosts, and automation interfaces. LightCraft is architected so that the core engine (`lightcraft-engine`) and UI (`lightcraft-ui-egui`) can run natively on the desktop, inside a web browser via WebAssembly, inside a command-line interface, or exposed as an AI agent tool surface via the Model Context Protocol (MCP).

For details, see the child pages:
- [Control Protocol & Headless Harness](#5.1)
- [CLI & MCP Server](#5.2)
- [Web (WASM) Frontend](#5.3)
- [Desktop Host, Memory & Devices](#5.4)

---

## 5.1 Control Protocol & Headless Harness

The control protocol provides a standardized JSON-lines based communication channel for driving LightCraft programmatically or via external test harnesses (`[apps/lightcraft/src/main.rs:14-16]()`). The headless harness allows executing commands, running UI inspection routines, capturing screenshots, and feeding synthetic input events without requiring a physical window or GPU context (`[crates/ui-egui/src/headless.rs:1-27]()`, `[crates/ui-egui/src/lib.rs:140-156]()`).

For complete implementation details, see [Control Protocol & Headless Harness](#5.1).

```mermaid
graph TD
    A["ControlClientRequest"] -->|JSONLines| B["control_server::run_server"]
    B -->|ControlRequest| C["LightcraftApp::logic"]
    C -->|SessionExecute| D["lightcraft_engine::Session"]
    C -->|Screenshot| E["headless::HeadlessView"]

    sub5_1["Sources: apps/lightcraft/src/main.rs:14-16, crates/ui-egui/src/headless.rs:1-27"]
```
Sources: `apps/lightcraft/src/main.rs:14-16`, `crates/ui-egui/src/headless.rs:1-27`, `crates/ui-egui/src/lib.rs:140-156`

---

## 5.2 CLI & MCP Server

The `lightcraft-cli` binary (`[apps/lightcraft-cli/src/main.rs:1-12]()`) acts as the command-line orchestrator for headless batch processing, snapshot rendering, photo merge tasks, and running MCP servers (`[docs/mcp.md:1-15]()`). The MCP server implementation (`[crates/mcp/src/tools.rs:1-4]()`) exposes helper tools (such as import, query, develop, export) and maps the entire engine command registry into callable JSON-RPC 2.0 tools over stdio.

For complete implementation details, see [CLI & MCP Server](#5.2).

```mermaid
graph TD
    F["ModelContextProtocolClient"] -->|StdioJSONRPC| G["lightcraft_mcp::Server"]
    G -->|DispatchTool| H["lightcraft_mcp::Headless"]
    H -->|ExecuteCommand| I["lightcraft_engine::Session"]
    G -->|ConnectMode| J["control_server::Client"]

    sub5_2["Sources: apps/lightcraft-cli/src/main.rs:1-12, crates/mcp/src/tools.rs:1-4"]
```
Sources: `apps/lightcraft-cli/src/main.rs:1-12`, `docs/mcp.md:1-15`, `crates/mcp/src/tools.rs:1-4`

---

## 5.3 Web (WASM) Frontend

The web frontend (`[apps/lightcraft-web/src/web.rs:1-4]()`) boots the egui application inside a browser canvas (`<canvas id="lightcraft_canvas">`), mounting it onto WebAssembly. It manages persistent libraries using the Origin Private File System (OPFS) or IndexedDB fallback layers (`[apps/lightcraft-web/src/web.rs:70-75]()`), dispatches heavy tasks to web workers (`[apps/lightcraft-web/src/workers.rs]`), and serializes exports directly into browser download objects (`[apps/lightcraft-web/src/web.rs:143-165]()`).

For complete implementation details, see [Web (WASM) Frontend](#5.3).

```mermaid
graph TD
    K["BrowserCanvas"] -->|WasmBindgen| L["apps/lightcraft_web::run"]
    L -->|OpfsStore| M["library::LibraryStores"]
    L -->|WorkerPool| N["workers::Workers"]
    L -->|ServicesWire| O["lightcraft_ui_egui::LightcraftApp"]

    sub5_3["Sources: apps/lightcraft-web/src/web.rs:1-75"]
```
Sources: `apps/lightcraft-web/src/web.rs:1-75`

---

## 5.4 Desktop Host, Memory & Devices

The native desktop application host (`[apps/lightcraft/src/main.rs:1-22]()`) configures the `eframe` window, loads and saves persistent user preferences via `PrefsWriter`, installs platform-specific native menu bars (`[apps/lightcraft/src/main.rs:27-28]()`), and checks for GPU initialization crashes using a filesystem marker sentinel (`[apps/lightcraft/src/main.rs:85-101]()`, `[crates/gpu/src/backend.rs:129-161]()`).

For complete implementation details, see [Desktop Host, Memory & Devices](#5.4).

```mermaid
graph TD
    P["MainFn"] -->|ParseCli| Q["apps/lightcraft::App"]
    Q -->|CheckSentinel| R["gpu::backend::take_init_marker"]
    Q -->|TickPrefs| S["PrefsWriter::tick"]
    Q -->|RunEframe| T["lightcraft_ui_egui::LightcraftApp"]

    sub5_4["Sources: apps/lightcraft/src/main.rs:1-101, crates/gpu/src/backend.rs:129-161"]
```
Sources: `apps/lightcraft/src/main.rs:1-101`, `crates/gpu/src/backend.rs:129-161`

---

