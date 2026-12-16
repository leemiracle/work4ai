<!-- source: DeepWiki mcp.deepwiki.com · repo AlexsJones/llmfit · page 4 User Interfaces · fetched 2026-11-19 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llmfit-tui/src/main.rs](llmfit-tui/src/main.rs)

</details>



This document provides an overview of llmfit's interaction modes: the Terminal User Interface (TUI), the Command Line Interface (CLI), the Web Dashboard, and the Desktop Application. All interfaces consume the same core analysis engine but are optimized for different environments and workflows.

For detailed documentation of specific subcommands and flags, see [Command Line Interface (CLI)](#4.1). For interactive TUI navigation and keyboard shortcuts, see [Terminal User Interface (TUI)](#4.2). For the React-based web interface, see [Web Dashboard](#4.3). For the cross-platform GUI, see [Desktop Application](#4.4).

---

## Interface Selection and Modes

llmfit provides four distinct interaction paradigms that share the same core analysis engine:

| Interface | Activation | Primary Use Case | Output Format | Execution Model |
|-----------|-----------|------------------|---------------|-----------------|
| **TUI** | Default (no args) | Interactive exploration, model discovery | Live terminal UI | Persistent session |
| **CLI** | `--cli` flag or subcommand | Automation, scripting, one-shot queries | Tables or JSON | Single execution |
| **Web** | `llmfit serve` | Remote monitoring, visual dashboard | React SPA | REST API + Static files |
| **Desktop** | GUI executable | Local model management, easy installation | Tauri/Webview | Native Application |

**Sources:** [llmfit-tui/src/main.rs:113-179](), [llmfit-tui/src/tui_app.rs:10-50](), [README.md:113-145]()

### Entry Point Routing

The `llmfit-tui` binary serves as the primary entry point, determining the mode based on command-line arguments using the `Cli` parser.

```mermaid
graph TB
    Start["llmfit execution"] --> ParseArgs["main.rs: parse CLI args<br/>(clap Cli struct)"]
    
    ParseArgs --> CheckMode{"Args present?"}
    
    CheckMode -->|"No args"| LaunchTUI["Launch TUI Mode<br/>tui_app::App::new()"]
    CheckMode -->|"--cli flag"| LaunchCLI["Launch CLI Mode<br/>display::* functions"]
    CheckMode -->|"Subcommand<br/>(fit, list, system)"| LaunchCLI
    CheckMode -->|"serve subcommand"| LaunchWeb["Launch Axum Server<br/>serve_api::start_server()"]
    
    LaunchTUI --> TUILoop["TUI Event Loop<br/>tui_events.rs"]
    TUILoop --> Render["Render UI<br/>tui_ui.rs"]
    
    LaunchWeb --> Axum["Axum Router<br/>serve_api::start_server()"]
    Axum --> Static["Serve Embedded Web UI<br/>DashboardGuard"]
    Axum --> API["REST Endpoints<br/>/api/v1/models"]
```

**Sources:** [llmfit-tui/src/main.rs:119-182](), [llmfit-tui/src/main.rs:205-230](), [llmfit-tui/src/tui_app.rs:350-400]()

---

## Shared Core Architecture

The architecture separates hardware detection and model fitting logic into `llmfit-core`, which is then consumed by the various UI layers.

```mermaid
graph TB
    subgraph "Core Engine (llmfit-core)"
        Hardware["hardware.rs<br/>SystemSpecs::detect()"]
        Models["models.rs<br/>ModelDatabase::new()"]
        Fit["fit.rs<br/>ModelFit::analyze()"]
    end
    
    subgraph "Terminal Layer (llmfit-tui)"
        TUI["tui_ui.rs<br/>draw()"]
        CLI["display.rs<br/>display_model_fits()"]
        API["serve_api.rs<br/>axum::Router"]
    end
    
    subgraph "Web Layer (llmfit-web)"
        React["App.jsx<br/>ModelTable.jsx"]
    end
    
    subgraph "Desktop Layer (llmfit-desktop)"
        Tauri["main.rs<br/>tauri::command"]
    end
    
    TUI --> Hardware
    TUI --> Models
    CLI --> Fit
    API --> Fit
    
    React --> API
    Tauri --> Hardware
    Tauri --> Models
    Tauri --> Fit
```

**Architectural Principle:** The core logic resides in `llmfit-core`. The `llmfit-tui` crate provides the terminal interfaces and the web server, while `llmfit-desktop` wraps the core logic into a Tauri-based GUI.

**Sources:** [llmfit-tui/src/main.rs:20-25](), [llmfit-tui/src/main.rs:181-205](), [README.md:22-26]()

---

## Interface Capabilities Comparison

| Capability | CLI | TUI | Web Dashboard | Desktop App |
|------------|-----|-----|---------------|-------------|
| **Hardware Detection** | `llmfit system` | Top system bar | `SystemPanel` component | `get_system_specs` |
| **Model Analysis** | `llmfit fit` | Main table view | `ModelTable` component | `get_model_fits` |
| **Filtering** | Subcommand flags | `f`, `a`, `P`, `U` keys | `FilterBar` component | Sidebar/Dropdowns |
| **Hardware Sim** | `--ram`, `--memory` | `S` key Popup | Query parameters | UI Controls |
| **Model Pulling** | `llmfit download` | `D` key Manager | N/A | `start_pull` command |
| **REST API** | N/A | `llmfit serve` | Consumer of API | N/A |
| **JSON Output** | `--json` flag | N/A | REST Responses | Tauri IPC |

**Sources:** [llmfit-tui/src/main.rs:143-169](), [README.md:123-145](), [llmfit-tui/src/main.rs:205-230]()

---

## Command Line Interface (CLI)

The CLI is optimized for one-shot queries and integration with other tools. It supports subcommands like `fit`, `recommend`, `system`, and `bench`. It can output data in a human-readable table format using the `tabled` crate or in machine-readable JSON using the `--json` flag.

For details, see [Command Line Interface (CLI)](#4.1).

**Sources:** [llmfit-tui/src/main.rs:119-179](), [llmfit-tui/src/main.rs:181-250]()

---

## Terminal User Interface (TUI)

The TUI is the default interactive mode. It provides a real-time view of system hardware and a searchable, filterable list of models. It includes advanced features like:
- **Simulation Mode:** Press `S` to test how models fit on different hardware.
- **Download Manager:** Press `D` to track model pulls from providers like Ollama.
- **Community Leaderboard:** Press `b` to view real-world performance data from [localmaxxing.com](https://localmaxxing.com).

For details, see [Terminal User Interface (TUI)](#4.2).

**Sources:** [README.md:115-145](), [llmfit-tui/src/main.rs:117-119]()

---

## Web Dashboard

The Web Dashboard is a React-based SPA (Single Page Application) served by the `llmfit serve` command. It uses an Axum-based REST API to fetch hardware and model data. The frontend is built using Vite and is embedded into the Rust binary at compile time. It supports internationalization (i18n) for English and Chinese.

For details, see [Web Dashboard](#4.3).

**Sources:** [llmfit-tui/src/main.rs:7-8](), [llmfit-tui/src/main.rs:37-38](), [README.md:8-11]()

---

## Desktop Application

The Desktop Application is a cross-platform GUI built with Tauri. It wraps `llmfit-core` and provides a native windowing experience. It communicates with the core logic via Tauri commands like `get_model_fits` and `get_system_specs`, and manages model downloads through a native bridge to the `ModelProvider` implementations.

For details, see [Desktop Application](#4.4).

**Sources:** [README.md:35-36](), [llmfit-tui/src/main.rs:14-18]()

---

## Summary

llmfit's multi-interface approach ensures that users can access hardware-aware LLM recommendations in the environment that best suits their needs, whether it's a remote server terminal, a local shell script, a web browser, or a native desktop application. All interfaces leverage the shared `llmfit-core` for consistent analysis results.

**Sources:** [README.md:22-31](), [llmfit-tui/src/main.rs:92-116]()

---

