<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/gridcraft · page 6 Applications & Automation Interfaces · fetched 2026-11-16 -->

# Applications & Automation Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/gridcraft/src/native_menu.rs](apps/gridcraft/src/native_menu.rs)

</details>



This page provides a high-level overview of the various applications and agent-facing interfaces available in GridCraft. These components represent the L7 layer of the architecture, providing user-facing applications and programmatic access to the GridCraft engine. For details on the architectural layering, see [Crate Layering Architecture](#1.3).

GridCraft offers both interactive applications for end-users and powerful automation interfaces for agents and scripting. The interactive applications include a native desktop application and a web-based version, both built on the same core engine. For automation, GridCraft provides a command-line interface (CLI) for headless operations and a sophisticated MCP (Multi-Control Protocol) server with a JSON control channel, enabling external agents to drive GridCraft programmatically.

## Desktop & Web Apps

The primary user-facing applications for GridCraft are the native desktop application and the web application. The desktop application, found in `apps/gridcraft/` [apps/gridcraft/src/main.rs](), provides a rich user experience with native menu integration (especially on macOS) [apps/gridcraft/src/native_menu.rs:1-2]() and platform-specific dialogs (e.g., file open/save dialogs using `rfd`). The web application, located in `apps/gridcraft-web/`, leverages WebAssembly (WASM) bindings to run GridCraft directly in a browser environment, using `trunk` for building and serving. Both applications share the `gridcraft-ui-egui` crate for their user interface components, ensuring a consistent look and feel across platforms.

For details, see [Desktop & Web Apps](#6.1).

Sources:
* [apps/gridcraft/src/native_menu.rs:1-2]()
* [apps/gridcraft/src/main.rs]()

## CLI

The `gridcraft-cli` application provides a command-line interface for interacting with GridCraft in a headless manner. This is particularly useful for scripting, batch processing, and integration into automated workflows. The CLI exposes several key commands, including `eval` for evaluating formulas, `run` for executing command sequences, `cat` for viewing workbook contents, `commands` for listing available commands, `snapshot` for capturing workbook states, and `mcp` for interacting with the MCP server. These commands allow users and agents to perform complex operations without a graphical interface.

For details, see [CLI](#6.2).

Sources:
* [README.md:93-94]()

## MCP Server & Control Channel

The Multi-Control Protocol (MCP) server, implemented within the `crates/mcp` crate, provides a robust interface for external agents to control GridCraft programmatically. This server exposes a JSON-based control channel, allowing agents to send commands and receive responses. The `crates/mcp` crate includes tools and backend components for headless operation, making it a powerful interface for automation, testing, and integration with other systems. Every action performable through the graphical user interface, from ribbon button clicks to menu selections, can be executed via the MCP server.

For details, see [MCP Server & Control Channel](#6.3).

### Diagram: GridCraft Application & Automation Interfaces

```mermaid
graph TD
    subgraph "User-Facing Applications (L7)"
        A["apps/gridcraft (Desktop App)"] --> C["gridcraft-ui-egui::SheetApp"]
        B["apps/gridcraft-web (Web App)"] --> C
        C -- "Sends Commands" --> D["crates/engine::Session"]
    end

    subgraph "Automation Interfaces (L7)"
        E["gridcraft-cli (CLI)"] -- "Sends Commands" --> D
        F["crates/mcp::server (MCP Server)"] -- "JSON Control Channel" --> D
        G["External Agents"] -- "JSON Protocol" --> F
    end

    subgraph "Core Engine (L3)"
        D -- "Executes Commands" --> H["crates/model::Workbook"]
        D -- "Executes Commands" --> I["crates/calc::CalcEngine"]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
* [README.md:24]()
* [README.md:93-94]()
* [apps/gridcraft/src/native_menu.rs:1-2]()
* [apps/gridcraft/src/main.rs]()

### Diagram: Desktop App Command Flow

```mermaid
graph TD
    subgraph "User Interaction"
        U[("User Input (Click, Keypress)")]
    end

    subgraph "apps/gridcraft (Desktop App)"
        U --> A["apps/gridcraft::native_menu::tree()"]
        A -- "Menu Item Selection" --> B["muda::MenuEvent"]
        B --> C["gridcraft_ui_egui::SheetApp::handle_menu_event()"]
        C -- "Command String/Dialog Request" --> D["crates/engine::Session::execute()"]
    end

    subgraph "Core Engine"
        D -- "Executes Command" --> E["crates/cmd::* (CommandSpec)"]
        E -- "Modifies Workbook" --> F["crates/model::Workbook"]
    end

    style U fill:#ace,stroke:#333,stroke-width:2px
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
* [apps/gridcraft/src/native_menu.rs:14-155]()
* [apps/gridcraft/src/native_menu.rs:7-9]()
* [apps/gridcraft/src/native_menu.rs:5-6]()
* [apps/gridcraft/src/native_menu.rs:1-2]()

---

