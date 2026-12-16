<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/effectcraft · page 8 Automation, Scripting and Frontends · fetched 2026-11-16 -->

# Automation, Scripting and Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/automation/Cargo.toml](crates/automation/Cargo.toml)
- [crates/automation/src/backend.rs](crates/automation/src/backend.rs)
- [crates/automation/src/base64.rs](crates/automation/src/base64.rs)
- [crates/automation/src/bridge.rs](crates/automation/src/bridge.rs)
- [crates/automation/src/confine.rs](crates/automation/src/confine.rs)
- [crates/automation/src/lib.rs](crates/automation/src/lib.rs)
- [crates/automation/src/long_job.rs](crates/automation/src/long_job.rs)
- [crates/automation/src/server.rs](crates/automation/src/server.rs)
- [crates/automation/src/tests.rs](crates/automation/src/tests.rs)
- [crates/automation/src/tools.rs](crates/automation/src/tools.rs)
- [docs/agents.md](docs/agents.md)
- [docs/mcp.md](docs/mcp.md)

</details>



This page provides a high-level overview of the various non-GUI methods available to interact with and control EffectCraft. These methods include the MCP Automation Server, the command-line interface (CLI) and control protocol, JavaScript scripting with ScriptUI, and the web frontend. Each approach offers unique capabilities ranging from headless automation to live UI control and extensibility.

For detailed technical information, please refer to the associated child pages linked under each section.

## MCP Automation Server

EffectCraft’s MCP (Model Context Protocol) Automation Server, implemented in the `effectcraft-automation` crate, exposes the full engine as a JSON-RPC 2.0 server over newline-delimited stdio. It supports both:

- **Headless mode**: Runs an in-process session without a window, suitable for automation, CI, and batch processing.
- **Bridge mode**: Connects to a running desktop app via its JSON-lines control channel (started with `--control <port>`), allowing live UI observation and manipulation.

Clients such as Claude Code or other MCP-enabled tools use this server to send commands, query state, render frames, and run JavaScript scripts. The server provides a comprehensive tool catalogue (`ToolDef`), wrapping engine commands with JSON schemas for parameters, and enforces confinement rules for safe file access.

Features include durable auto-save checkpoints in headless mode, progress and cancellation support for long renders, and UI-driving tools available only in bridged mode. The server manages multiplexed requests and replies, supporting both synchronous and asynchronous operations.

For details and usage instructions, see [MCP Automation Server](#8.1).

```mermaid
graph TD
    A["External MCP Client (e.g. Claude Code)"] -->|JSON-RPC 2.0 over stdio| B["effectcraft-cli (mcp)"]
    B --> C["McpServer"]
    C -->|Backend::headless()| D["Session (headless, no window)"]
    C -->|Backend::bridge()| E["EffectCraft Desktop App (--control)"]
    D --> F["Engine Commands (Session::execute)"]
    E --> F
    F --> G["Project State & Layers"]
    F --> H["Rendering Subsystem"]
    F --> I["JavaScript Scripting"]
    C --> J["ToolDef Catalogue"]
    J -->|list_commands, execute_command, run_script, render_frame, get_state| A
    J -->|ui_inspect, ui_elements (bridge only)| A

    subgraph effectcraft-automation
        C
        J
    end
    subgraph effectcraft-engine
        D
        F
        G
        H
        I
    end
    subgraph apps/effectcraft
        E
    end
```

Sources:  
- [docs/agents.md:1-112]()  
- [crates/automation/src/tools.rs:20-62]()  
- [crates/automation/src/tests.rs:10-150]()  
- [crates/automation/src/server.rs:1-147]()  
- [crates/automation/src/lib.rs:1-93]()  

---

## CLI and Control Protocol

The `effectcraft-cli` tool provides a command-line interface for driving EffectCraft. It supports one-shot command execution suitable for scripting, automation, and continuous integration workflows.

The desktop app can be launched with the `--control <port>` flag to start a JSON-lines TCP control server. External scripts or tools connect to this server to issue commands and receive asynchronous events. This **control protocol** allows manipulating the live UI, making it invaluable for UI testing, live automation, and runtime inspection.

The CLI also supports a `--control` mode to connect to the desktop app’s control server, forwarding commands and synchronizing state. The control protocol is fully documented and supports query methods, command invocation, playback controls, and UI interactions.

For comprehensive technical details, see [CLI and Control Protocol](#8.2).

```mermaid
graph TD
    A["User or Script"] -->|CLI Commands| B["effectcraft-cli"]
    B --> C["Engine Session"]
    A -->|--control <port>| D["EffectCraft Desktop Application"]
    D --> E["Control Server (JSON-lines TCP)"]
    E -->|JSON messages| F["External Controller"]
    C --> G["Engine Commands (Session::execute)"]
    E --> G
    G --> H["Document State"]

    subgraph effectcraft-cli
        B
    end
    subgraph apps/effectcraft
        D
        E
    end
    subgraph effectcraft-engine
        C
        G
        H
    end
```

Sources:  
- [docs/agents.md:10-11]()  
- [crates/automation/src/backend.rs:1-140]()  

---

## JavaScript Scripting and ScriptUI

EffectCraft embeds a JavaScript scripting engine via the `effectcraft-script` crate, which uses the Boa JS runtime. This scripting environment features an After Effects-compatible object model exposing projects, compositions, layers, and properties in a familiar manner for AE users.

Scripts can access and modify project state, create and manipulate layers, set keyframes, and run expressions. The scripting system supports running undoable edits and queries seamlessly.

Additionally, ScriptUI bindings enable scripts to define custom interactive panels, dialogs, and consoles within EffectCraft. The `prelude.js` script injects helpful globals and facilitates UI template creation, supporting a rich programmable extension environment.

For in-depth usage and API details, see [JavaScript Scripting and ScriptUI](#8.3).

```mermaid
graph TD
    A["User JavaScript Scripts"] --> B["effectcraft-script (Boa Runtime)"]
    B --> C["AE-compatible Object Model"]
    C --> D["Engine Commands (Session::execute)"]
    C --> E["ScriptUI (Custom UI Panels and Dialogs)"]
    D --> F["Project Data Model"]
    D --> G["Property System for Keyframes and Values"]
    E --> H["Desktop UI (ui-egui integration)"]

    subgraph effectcraft-script
        B
        C
    end
    subgraph effectcraft-engine
        D
        F
        G
    end
    subgraph ui-egui
        H
        E
    end
```

Sources:  
- [docs/agents.md:54-55]()  
- [crates/automation/src/tools.rs:140-142]()  

---

## Web Target

EffectCraft supports a WebAssembly (WASM) target via the `apps/effectcraft-web` project. This web frontend allows running EffectCraft in modern browsers, with performance optimizations and File System integration.

Key components include:

- WASM bindings for Rust code compiled to WebAssembly.
- `host.js` that implements browser-specific APIs and polyfills.
- Worker threads for offloading compute-heavy tasks.
- Origin Private File System (OPFS) persistence for efficient local file storage.
- File and browser shims that adapt desktop file operations to web environments.
- Security headers COOP and COEP to enable secure isolation for WASM.
- Smoke tests to verify runtime correctness in the web context.

This target extends EffectCraft to cloud and browser-based workflows with minimal differences from desktop usage.

For more technical details, see [Web Target](#8.4).

Sources:  
- [apps/effectcraft/src/main.rs:1-6]()  

---

# Summary Diagram: Automation and Frontends to Code Entities

```mermaid
graph TD
    "MCP Server"["MCP Server (crates/automation/src/server.rs)"] --> "Backend"
    "Backend"["Backend (crates/automation/src/backend.rs)"] --> "Session"
    "Session"["Session (effectcraft-engine)"] --> "Commands"
    "Commands"["Command Registry (Session::execute, crates/engine/src/commands)"]

    "MCP Server" --> "Tools Catalogue"
    "Tools Catalogue"["Tools (crates/automation/src/tools.rs)"] --> "Commands"

    "CLI Tool"["effectcraft-cli"]
    "CLI Tool" --> "Tools Catalogue"

    "Control Protocol"["Control Server (apps/effectcraft/src/main.rs, --control)"] --> "BridgeClient"
    "BridgeClient"["BridgeClient (crates/automation/src/bridge.rs)"] --> "Backend"
    
    "JS Scripting"["effectcraft-script (JS Runtime)"] --> "Session"
    "ScriptUI"["ScriptUI Windows & Console"] --> "UI-egui (ui panels)"
    "JS Scripting" --> "ScriptUI"

    "Web Target"["EffectCraft Web (apps/effectcraft-web)"] --> "WASM Bindings"
    "WASM Bindings" --> "Session"

    subgraph MCP_and_CLI
        "MCP Server"
        "CLI Tool"
        "Tools Catalogue"
        "Backend"
    end
    subgraph Control_Channel
        "Control Protocol"
        "BridgeClient"
    end
    subgraph JS_and_UI
        "JS Scripting"
        "ScriptUI"
    end
    subgraph Web
        "Web Target"
        "WASM Bindings"
    end
    subgraph Engine
        "Session"
        "Commands"
    end
```

Sources:  
- [crates/automation/src/server.rs:1-147]()  
- [crates/automation/src/backend.rs:1-140]()  
- [crates/automation/src/tools.rs:1-178]()  
- [crates/automation/src/bridge.rs:1-106]()  
- [docs/agents.md:1-112]()  


---

# Relation of Agents, Commands, and UI Frontends

```mermaid
graph LR
    UI["Desktop UI (ui-egui)"]
    MCP["MCP Automation Server (McpServer)"]
    CLI["Command-Line Interface (effectcraft-cli)"]
    Control["Control Protocol (BridgeClient)"]
    JS["JavaScript Scripting (effectcraft-script)"]
    WEB["Web Frontend (effectcraft-web)"]

    UI -->|Sends| Commands["Engine Commands"]
    MCP -->|Direct control| Commands
    CLI -->|One-shot commands| Commands
    Control -->|Live control| Commands
    JS -->|Runtime executes| Commands
    WEB -->|WASM runtime| Commands

    Commands -->|Update| ProjectState["Project Model"]
    Commands -->|Trigger| Render["Rendering System"]
    Commands -->|Update| UndoHistory["Undo/Redo (SessionState)"]

    UI -->|Hosted in| EG["egui UI Layer"]
    JS -->|Creates| ScriptUI["ScriptUI Panels"]

    WEB -->|File persistence| OPFS["Origin Private File System (OPFS)"]

    style MCP fill:#fff,stroke:#000,stroke-width:1px
    style CLI fill:#fff,stroke:#000,stroke-width:1px
    style Control fill:#fff,stroke:#000,stroke-width:1px
    style JS fill:#fff,stroke:#000,stroke-width:1px
    style WEB fill:#fff,stroke:#000,stroke-width:1px
    style UI fill:#fff,stroke:#000,stroke-width:1px
```

Sources:  
- [docs/agents.md:1-112]()  
- [crates/automation/src/backend.rs:1-140]()  
- [crates/automation/src/bridge.rs:1-106]()  

---

This page serves as the parent overview for EffectCraft’s automation, scripting, and frontend integration layers. For deep dives, please explore the detailed child pages:

- [MCP Automation Server](#8.1)
- [CLI and Control Protocol](#8.2)
- [JavaScript Scripting and ScriptUI](#8.3)
- [Web Target](#8.4)

---

