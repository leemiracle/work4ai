<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/wordcraft · page 7 Automation Interfaces · fetched 2026-11-16 -->

# Automation Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ATTRIBUTION.md](ATTRIBUTION.md)
- [README.md](README.md)
- [apps/wordcraft-cli/tests/documents.rs](apps/wordcraft-cli/tests/documents.rs)
- [contributors/people.toml](contributors/people.toml)
- [crates/mcp/src/backend.rs](crates/mcp/src/backend.rs)
- [crates/mcp/src/lib.rs](crates/mcp/src/lib.rs)
- [crates/mcp/src/server.rs](crates/mcp/src/server.rs)
- [crates/mcp/src/tests.rs](crates/mcp/src/tests.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/i18n/audit.rs](crates/ui-egui/src/i18n/audit.rs)
- [crates/ui-egui/src/i18n/tests.rs](crates/ui-egui/src/i18n/tests.rs)
- [docs/control-protocol.md](docs/control-protocol.md)

</details>



## Purpose and Scope
This page provides a high-level overview of WordCraft's headless and agent-facing entrypoints, designed for automation, scripting, and AI agent integration. WordCraft exposes its complete command catalog through multiple non-interactive interfaces, enabling remote control, headless file conversion, Model Context Protocol (MCP) server integration, and in-browser execution via WebAssembly.

For deep technical details, refer to the respective child pages:
- [Control Protocol and Control Server](#7.1)
- [CLI and MCP Server](#7.2)
- [Web (WASM) Application](#7.3)

---

## 7.1 Control Protocol and Control Server
The control server operates as a loopback JSON-lines TCP server, accepting one request per line and returning one reply per line [docs/control-protocol.md:8-11]. This mechanism allows external processes and test harnesses to drive the application state, inject synthetic `egui` events, capture screenshots, and query feature parity [crates/ui-egui/src/control.rs:4-15]. The server listens on `127.0.0.1` only and requires a control key for authorization, which is written to a file in the settings directory upon startup [docs/control-protocol.md:3-4, 19-22].

```mermaid
graph TD
    Client["AI Agent / Test Harness"] -->|"JSON-Lines TCP (127.0.0.1:port)"| TcpListener["TcpListener (control_server.rs)"]
    TcpListener -->|"Authenticated Request (control_key)"| ControlRequest["ControlRequest (control.rs)"]
    ControlRequest -->|Method: "engine.execute"| EngineExecute["WordApp::run (engine.execute)"]
    ControlRequest -->|Method: "ui.click"| UiClick["WordApp::ui (egui events)"]
    ControlRequest -->|Method: "ui.screenshot"| UiScreenshot["screenshots::save_screenshot"]
    EngineExecute --> Session["wordcraft_engine::Session"]
    UiClick --> EguiContext["egui::Context"]
    UiScreenshot --> EguiContext
    Session --> Document["wordcraft_doc::Document"]

    subclass[Code Entity Space]
    class TcpListener,ControlRequest,EngineExecute,UiClick,UiScreenshot,Session,Document,EguiContext internal-code
```
*Diagram 1: Control Server Request Flow from TCP stream ingestion to `egui` context repaint.*

For details, see [Control Protocol and Control Server](#7.1).

Sources:
- [docs/control-protocol.md:3-22]()
- [crates/ui-egui/src/control.rs:4-15]()

---

## 7.2 CLI and MCP Server
WordCraft packages headless automation tools including `wordcraft-cli` and `wordcraft-mcp`. The `wordcraft-cli` provides subcommands for document conversion, text extraction, structural inspection, and rendering [crates/mcp/src/tools.rs:133-135] [crates/mcp/src/tools.rs:139-144]. The `wordcraft-mcp` server implements the Model Context Protocol (MCP), a JSON-RPC 2.0 interface over standard I/O, allowing AI agents to interact with WordCraft's functionality [crates/mcp/src/server.rs:1-3]. It supports two backends: `Headless` for in-process sessions without a UI, and `Remote` for connecting to a running WordCraft app via its control channel [crates/mcp/src/lib.rs:8-10]. This enables agents to perform actions like typing text, executing commands, inspecting document structure, and rendering pages [crates/mcp/src/tools.rs:76-80] [crates/mcp/src/tools.rs:115-120] [crates/mcp/src/tools.rs:133-135].

```mermaid
graph TD
    Agent["LLM Agent"] -->|"JSON-RPC (stdin/stdout)"| MCP_Server["mcp::Server"]
    User["User / Script"] -->|"wordcraft-cli subcommands"| CLI_App["apps/wordcraft-cli"]

    MCP_Server -->|Backend: "Headless"| Headless_Backend["mcp::Headless"]
    MCP_Server -->|Backend: "Remote"| Remote_Backend["mcp::backend::Remote"]

    Headless_Backend --> Session["wordcraft_engine::Session"]
    Remote_Backend --> ControlProtocol["Control Protocol (TCP)"]

    CLI_App -->|Subcommand: "convert"| Formats["wordcraft-formats"]
    CLI_App -->|Subcommand: "inspect"| Session
    CLI_App -->|Subcommand: "render"| Session

    Session --> Document["wordcraft_doc::Document"]

    subclass[Code Entity Space]
    class MCP_Server,Headless_Backend,Remote_Backend,Session,CLI_App,Formats,Document,ControlProtocol internal-code
```
*Diagram 2: Agent and User CLI Entrypoints mapped to the shared document engine.*

For details, see [CLI and MCP Server](#7.2).

Sources:
- [crates/mcp/src/server.rs:1-3]()
- [crates/mcp/src/lib.rs:8-10]()
- [crates/mcp/src/tools.rs:76-80]()
- [crates/mcp/src/tools.rs:115-120]()
- [crates/mcp/src/tools.rs:133-135]()
- [crates/mcp/src/tools.rs:139-144]()

---

## 7.3 Web (WASM) Application
The web build compiles core layout and engine crates into WebAssembly via Trunk, targeting browser environments without requiring server-side rendering [README.md:23]. The `apps/wordcraft-web/src/web.rs` module provides platform services that bridge browser APIs (such as local storage, file pickers, and clipboard access) with the shared `egui` rendering frontend. This ensures feature parity between native desktop instances and browser-based deployments, allowing WordCraft to run natively in the browser [README.md:29].

For details, see [Web (WASM) Application](#7.3).

Sources:
- [README.md:23]()
- [README.md:29]()

---

