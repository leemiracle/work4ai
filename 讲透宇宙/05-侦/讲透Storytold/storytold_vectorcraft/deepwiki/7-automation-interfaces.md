<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/vectorcraft · page 7 Automation Interfaces · fetched 2026-11-16 -->

# Automation Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/ui-egui/src/dialogs/mod.rs](crates/ui-egui/src/dialogs/mod.rs)
- [crates/ui-egui/src/io.rs](crates/ui-egui/src/io.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/mcp.md](docs/mcp.md)

</details>



The automation and programmatic control subsystem of VectorCraft enables external AI agents, CLI scripts, automation harnesses, and WebAssembly extensions to interact with the application [docs/mcp.md:3-5](), [docs/control-protocol.md:3-15](). It exposes engine functions, UI actions, document inspection trees, and plug-in hosts through standardized protocols [docs/mcp.md:42-51](), [docs/control-protocol.md:16-32]().

---

## 7.1. MCP Server

For details, see [MCP Server](#7.1).

`vectorcraft-cli mcp` implements a Model Context Protocol server over stdio using newline-delimited JSON-RPC 2.0 [docs/mcp.md:3-5](). The server operates via two distinct backends managed by `vectorcraft-cli`:
- **Remote Backend**: Connects to a running GUI instance via `--connect 127.0.0.1:<port>`, forwarding tool invocations over the live control protocol so operators can observe real-time canvas updates [docs/mcp.md:9-11]().
- **Headless Backend**: Instantiates an in-process engine session (`vectorcraft_engine::Session`) paired with a CPU rasterizer, allowing agents to execute tools, inspect data models, and export assets without a visible window [docs/mcp.md:9-13]().

The MCP server exposes tool definitions, resource templates (`vectorcraft://document`, `vectorcraft://object/{id}`), predefined prompt workflows, and structured logging capabilities [docs/mcp.md:42-51]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentPromptRequests"] --> B["MCPProtocolClient"]
    end
    subgraph "CodeEntitySpace"
        B --> C["vectorcraft_cli::mcp"]
        C --> D{"BackendSelection"}
        D -->|"vectorcraft-cli mcp --connect"| E["vectorcraft_app::control_server"]
        D -->|"vectorcraft-cli mcp --headless"| F["vectorcraft_engine::Session"]
        E --> G["vectorcraft_engine::Session::execute"]
        F --> G
    end
```
Sources: [docs/mcp.md:3-15](), [docs/mcp.md:42-51](), [crates/engine/src/lib.rs:1-50]()

---

## 7.2. Control Protocol

For details, see [Control Protocol](#7.2).

When launched with `--control <port>`, VectorCraft opens a loopback TCP JSON-lines server [docs/control-protocol.md:3-4](). Each incoming line represents a single JSON-RPC style request (`{"id": 1, "method": "...", "params": {...}}`), mapping directly to engine execution, inspection APIs, pointer input simulation, and dialog manipulation [docs/control-protocol.md:3-37]().

Key methods supported by the control protocol include:
- `engine.execute`: Runs arbitrary engine and UI commands through `vectorcraft_engine::Session::execute` [docs/control-protocol.md:16-18]()
- `document.inspect`: Returns the layer hierarchy, node selection, and undo history state [docs/control-protocol.md:20]()
- `ui.inspect`: Reports active tools, UI view properties, window dimensions, and performance metrics [docs/control-protocol.md:21]()
- `ui.pointer`: Synthesizes precise mouse events (down, drag, up, move) against tool state machines [docs/control-protocol.md:25]()
- `ui.dialog.*`: Populates form fields and confirms modal dialogs programmatically [docs/control-protocol.md:28]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H["ExternalAutomationScript"] --> I["TCPJSONLinesClient"]
    end
    subgraph "CodeEntitySpace"
        I --> J["vectorcraft_app::control_server"]
        J --> K["vectorcraft_engine::Session::execute"]
        J --> L["vectorcraft_app::VectorcraftApp::run"]
        J --> M["vectorcraft_app::state::UiState"]
    end
```
Sources: [docs/control-protocol.md:3-37](), [crates/engine/src/lib.rs:1-50](), [crates/ui-egui/src/menus.rs:1-6]()

---

## 7.3. Plugins

For details, see [Plugins](#7.3).

The plugin architecture (`crates/plugins`) provides a WebAssembly host API enabling third-party modules to extend VectorCraft capabilities [crates/ui-egui/src/io.rs:20-28](). Loaded via `plugin.install` or drop-in file opening operations [crates/ui-egui/src/io.rs:20-28](), plugins integrate seamlessly into the command registry, custom tool loops, and dialog binding frameworks (`crates/ui-egui/src/dialogs/mod.rs`) [crates/ui-egui/src/dialogs/mod.rs:51]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N["UserPluginLoadRequest"] --> O["FileOpenDialogOrDrop"]
    end
    subgraph "CodeEntitySpace"
        O --> P["vectorcraft_ui::io::open_bytes"]
        P --> Q["vectorcraft_engine::cmd::plugin::EXTS"]
        Q --> R["vectorcraft_engine::cmd::plugin::install"]
        R --> S["vectorcraft_plugins::HostApi"]
    end
```
Sources: [crates/ui-egui/src/io.rs:20-87](), [crates/ui-egui/src/dialogs/mod.rs:51-129]()

---

