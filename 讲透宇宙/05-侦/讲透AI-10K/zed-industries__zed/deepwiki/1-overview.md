<!-- source: DeepWiki mcp.deepwiki.com · repo zed-industries/zed · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/agent_ui/Cargo.toml](crates/agent_ui/Cargo.toml)
- [crates/gpui/Cargo.toml](crates/gpui/Cargo.toml)
- [crates/workspace/src/workspace.rs](crates/workspace/src/workspace.rs)
- [crates/zed/Cargo.toml](crates/zed/Cargo.toml)
- [crates/zed/src/main.rs](crates/zed/src/main.rs)
- [crates/zed/src/visual_test_runner.rs](crates/zed/src/visual_test_runner.rs)
- [crates/zed/src/zed.rs](crates/zed/src/zed.rs)
- [docs/.gitignore](docs/.gitignore)
- [docs/redirects/legacy-fragment-redirects.js](docs/redirects/legacy-fragment-redirects.js)
- [docs/src/SUMMARY.md](docs/src/SUMMARY.md)
- [docs/src/extensions.md](docs/src/extensions.md)
- [docs/src/extensions/agent-servers.md](docs/src/extensions/agent-servers.md)
- [docs/src/extensions/developing-extensions.md](docs/src/extensions/developing-extensions.md)
- [docs/src/extensions/publishing/faq.md](docs/src/extensions/publishing/faq.md)
- [docs/src/extensions/publishing/license-requirements.md](docs/src/extensions/publishing/license-requirements.md)
- [docs/src/extensions/publishing/overview.md](docs/src/extensions/publishing/overview.md)
- [docs/src/extensions/publishing/prerequisites.md](docs/src/extensions/publishing/prerequisites.md)
- [docs/src/extensions/publishing/publishing-guide.md](docs/src/extensions/publishing/publishing-guide.md)
- [docs/src/extensions/publishing/updating-and-maintenance.md](docs/src/extensions/publishing/updating-and-maintenance.md)
- [docs/src/extensions/snippets.md](docs/src/extensions/snippets.md)

</details>



This page provides a high-level introduction to Zed's architecture, main components, and design philosophy. It covers the application structure, key orchestration points, and how major subsystems fit together. For getting started instructions, installation, and platform requirements, see [Getting Started and Installation](#1.1). For development setup, building from source, and contributing guidelines, see [Contributing and Development Setup](#1.2). For detailed information about specific functional subsystems, refer to their dedicated pages (e.g., text editing at [4](), project system at [5](), AI agents at [8]()).

Sources:
- [Cargo.toml:1-263]()
- [crates/zed/src/main.rs:1-80]()

## Architecture Layers

Zed is structured in distinct architectural layers, each with clear responsibilities:

**Application Shell Layer**  
- `App` — GPUI application context managing global state and windows [crates/gpui/Cargo.toml:2-10]()  
- `WindowHandle<MultiWorkspace>` — OS window wrapper containing workspace tabs and managing windows [crates/zed/src/main.rs:68-73]()  
- `Entity<Workspace>` — Project window container managing panes and panels, coordinating the UI workspace [crates/workspace/src/workspace.rs:62-69]()

**Core Services Layer**  
- `SettingsStore` — Configuration management system supporting hierarchical merging and live updates [crates/zed/src/main.rs:52-52]()  
- `Entity<Project>` — File and language services hub, orchestrating LSP, Git integration, and debugger coordination [crates/workspace/src/workspace.rs:98-105]()  
- `Arc<Client>` — Connection to Zed Cloud backend for collaboration and language model access [crates/zed/src/main.rs:21-21]()

**UI Framework Layer (GPUI)**  
- Trait-based declarative UI model with `Element`, `Render`, and reactive event propagation [crates/workspace/src/workspace.rs:62-69]()  
- GPU-accelerated rendering pipeline supporting Metal on macOS, Vulkan/wgpu on Linux, and DirectX on Windows [crates/zed/Cargo.toml:121-133](), [crates/zed/Cargo.toml:241-244]()  
- Cross-platform platform abstraction with macOS, Linux (Wayland/X11), Windows, FreeBSD, and an experimental Web platform [crates/zed/Cargo.toml:128-133](), [crates/gpui/Cargo.toml:112-133]()

**Subsystems Layer**  
- Specialized crates for text editing, project system, collaboration, git integration, debugging, AI agents, language models, and settings [Cargo.toml:3-263]()

Title: Main Application Stack
```mermaid
%% Diagram: Main Application Stack %%
graph TB
    subgraph "Application Shell"
        App[""App (gpui::App)""]
        Window[""WindowHandle<MultiWorkspace>""]
        MultiWS[""Entity<MultiWorkspace>""]
        Workspace[""Entity<Workspace>""]
    end

    subgraph "Core Services"
        Settings[""SettingsStore""]
        Project[""Entity<Project>""]
        Client[""Arc<Client>""]
    end

    subgraph "UI Components"
        Pane[""Entity<Pane>""]
        Editor[""Entity<Editor>""]
        AgentPanel[""Entity<AgentPanel>""]
        ProjectPanel[""Entity<ProjectPanel>""]
    end

    subgraph "GPUI Framework"
        Element[""Element trait""]
        Render[""Render trait""]
        Paint[""Paint phase""]
    end

    App -->|"cx.open_window()"| Window
    Window -->|contains| MultiWS
    MultiWS -->|"workspace()"| Workspace
    Workspace -->|"active_pane()"| Pane
    Workspace -->|uses| Settings
    Workspace -->|"project()"| Project
    Workspace -->|uses| Client
    Pane -->|"active_item()"| Editor
    Workspace -->|"add_panel()"| ProjectPanel
    Workspace -->|"add_panel()"| AgentPanel

    Editor -->|implements| Render
    Render -->|produces| Element
    Element -->|"paint()"| Paint
```

Sources:  
- [crates/workspace/src/workspace.rs:62-105]()  
- [crates/zed/src/main.rs:68-78]()  
- [crates/zed/src/zed.rs:119-153]()

## Key Orchestration Points

Zed's architecture centers around two primary orchestrators that coordinate different aspects of the application:

### Workspace - UI Coordinator

The `Workspace` entity is the central UI coordinator:

- **Pane Management**: Manages split views and navigation histories, supporting complex window layouts [crates/workspace/src/workspace.rs:83-87]()  
- **Panel Registry**: Handles docked panels such as Project, Outline, Collab, and Terminal, connected through the sidebar UI and dock system [crates/zed/src/zed.rs:86-89](), [crates/zed/src/zed.rs:97-105]()  
- **Item Lifecycle**: Coordinates opening, closing, and navigation of items through `ItemHandle`s within panes [crates/workspace/src/workspace.rs:71-74]()  
- **Persistence**: Saves and restores window states and layouts through a SQLite-backed `WorkspaceDb` [crates/workspace/src/workspace.rs:88-95]()  
- **Action Dispatch**: Routes UI actions and commands to appropriate entities, e.g., Editors and Controllers [crates/zed/src/zed.rs:119-153]()

### Project - Service Coordinator

The `Project` entity is the core of file and language services:

- **Worktrees**: Provides file system abstraction and supports local and remote worktrees [crates/workspace/src/workspace.rs:98-100]()  
- **Language Services**: Manages Language Server Protocol (LSP) lifecycle and diagnostic features [crates/zed/src/zed.rs:49-52]()  
- **AI Integration**: Coordinates AI Agents and language model providers, enabling conversational code assistance [crates/zed/src/zed.rs:18-19](), [crates/zed/src/main.rs:17-19]()  
- **Git Integration**: Tracks and displays repository states, diffs, and staging changes [crates/zed/src/zed.rs:34-40]()

Title: Core Entity Relationships and Responsibilities
```mermaid
%% Diagram: Core Entity Relationships and Responsibilities %%
graph TB
    subgraph "Workspace (UI Orchestrator)"
        WS[""Entity<Workspace>""]
        Pane[""Entity<Pane>""]
        Sidebar[""Sidebar""]
        Dock[""Entity<Dock>""]
    end

    subgraph "Project (Service Orchestrator)"
        Proj[""Entity<Project>""]
        Worktree[""Worktree""]
        LspStore[""LspStore""]
        GitStore[""GitStore""]
    end

    subgraph "App Context (Global State)"
        AppCtx[""App (gpui::App)""]
        GlobalSettings[""SettingsStore""]
        ThemeRegistry[""ThemeRegistry""]
    end

    WS -->|"project()"| Proj
    WS --> Pane
    WS --> Sidebar
    WS --> Dock

    Proj --> Worktree
    Proj --> LspStore
    Proj --> GitStore

    WS -.reads.- GlobalSettings
    AppCtx --> GlobalSettings
    AppCtx --> ThemeRegistry
```

Sources:  
- [crates/workspace/src/workspace.rs:32-105]()  
- [crates/zed/src/zed.rs:191-200]()  
- [crates/zed/src/main.rs:52-73]()

## Major Subsystems

Zed comprises several major subsystems, each documented thoroughly on dedicated wiki pages:

| Subsystem            | Purpose                                                  | Entry Entity(s)                                  | Wiki Page Link   |
|----------------------|----------------------------------------------------------|-------------------------------------------------|------------------|
| **GPUI Framework**    | GPU-accelerated declarative UI, event dispatch, rendering| `App`, `Window`, `Element`                       | [2]()            |
| **Application Shell** | Window and workspace management, pane splitting          | `MultiWorkspace`, `Workspace`, `Pane`            | [3]()            |
| **Text Editing**      | CRDT buffers, display mapping, and editor state          | `Editor`, `MultiBuffer`, `Rope`                   | [4]()            |
| **Project System**    | File management, worktrees, and language servers         | `Project`, `Worktree`, `LanguageRegistry`        | [5]()            |
| **Git Integration**   | Version control UI, commit workflow, diff visualization   | `GitPanel`, `CommitViewToolbar`, `BufferDiff`    | [6]()            |
| **Debugger**          | Debug Adapter Protocol integration                         | `DebugPanel`, `DebugSession`                      | [7]()            |
| **AI Agent System**   | Conversational coding, tool execution                      | `AgentPanel`, `AcpThread`, `AgentTool`           | [8]()            |
| **Language Models**   | LLM provider abstraction and streaming                     | `LanguageModelProvider`                           | [9]()            |
| **Settings**          | Hierarchical configuration, themes, keymaps               | `SettingsStore`, `ThemeSettings`, `KeymapFile`   | [10]()           |
| **Collaboration**     | Real-time collaboration and remote development             | `Client`, `UserStore`                              | [11]()           |

Sources:  
- [Cargo.toml:3-263]()  
- [crates/zed/src/zed.rs:18-102]()  
- [crates/zed/src/main.rs:17-30]()

## Entry Points and Initialization

### Application Startup Flow

- **Platform Initialization**: The `main()` function initializes the appropriate platform backend via `gpui_platform` and parses command line arguments using `clap` [crates/zed/src/main.rs:86-93](), [crates/cli/src/main.rs:49-67]()  
- **AppState Creation**: Constructs the primary `AppState` object, initializing core clients (`Client`), user stores, file system abstraction (`Fs`), and language registries [crates/zed/src/main.rs:68-73]()  
- **Subsystem Registration**: The central `init()` function within `zed.rs` registers global actions, commands, and feature flag observers [crates/zed/src/zed.rs:191-200]()  
- **Workspace Restoration**: Uses `OpenRequest` parsing and handlers to restore prior session windows or open new file paths [crates/zed/src/main.rs:74-78](), [crates/zed/src/zed/open_listener.rs:37-47]()

### Subsystem Initialization Functions

Key `init()` registration functions initialize their subsystems with the application context:

- `zed::init(cx)` — Registers core global actions and feature flag observers [crates/zed/src/zed.rs:191-200]()  
- `workspace::init(...)` — Initializes workspace shell and panel system [crates/zed/src/visual_test_runner.rs:182]()  
- `editor::init(cx)` — Sets up editor core and display pipeline [crates/zed/src/visual_test_runner.rs:185]()  
- `project_panel::init(cx)` — Registers project sidebar panel and integrates project-related UI [crates/zed/src/visual_test_runner.rs:188]()

Sources:  
- [crates/zed/src/main.rs:17-80]()  
- [crates/zed/src/zed.rs:191-200]()  
- [crates/zed/src/visual_test_runner.rs:149-200]()

## Bridging Natural Language to Code Entities

To understand how system components map to the codebase terminology, the diagrams below provide a bridge from natural language names to their core code entities and files using precise identifiers from the codebase.

Title: Natural Language to Code Entities - Application Layer
```mermaid
%% Diagram: Natural Language to Code Entities - Application Layer %%
graph TD
    NL_App[""Application (Zed frontend)""]
    NL_WS[""Workspace (UI window management)""]
    NL_Project[""Project Services (files, LSP, Git)""]
    NL_GPUI[""GPUI Framework (GPU UI)""]
    NL_Agents[""AI Agents""]

    Code_App[""App (gpui::App)""]
    Code_WS[""Entity<Workspace> (crates/workspace/src/workspace.rs)""]
    Code_Project[""Entity<Project> (crates/project/src/project.rs)""]
    Code_GPUI[""gpui crate (crates/gpui/)""]
    Code_Agents[""agent, agent_ui, acp_thread crates""]

    NL_App --> Code_App
    NL_WS --> Code_WS
    NL_Project --> Code_Project
    NL_GPUI --> Code_GPUI
    NL_Agents --> Code_Agents
```

Title: Natural Language to Code Entities - Initialization and Main
```mermaid
%% Diagram: Natural Language to Code Entities - Initialization and Main %%
graph TD
    NL_Main[""Main entrypoint (main() function)""]
    NL_Init[""Subsystem Initialization (zed::init, workspace::init)""]
    NL_Window[""Windows and Open Requests""]
    NL_Settings[""Settings and Configuration""]
    NL_UIComponents[""UI Components and Panels""]

    Code_Main[""crates/zed/src/main.rs""]
    Code_Init[""crates/zed/src/zed.rs init functions""]
    Code_Window[""WindowHandle, OpenListener in crates/zed/src/zed.rs""]
    Code_Settings[""SettingsStore and related crates""]
    Code_UIComponents[""ProjectPanel, AgentPanel, Editor entities""]

    NL_Main --> Code_Main
    NL_Init --> Code_Init
    NL_Window --> Code_Window
    NL_Settings --> Code_Settings
    NL_UIComponents --> Code_UIComponents
```

Sources:  
- [crates/zed/src/zed.rs:1-200]()  
- [crates/zed/src/main.rs:1-100]()  
- [crates/gpui/Cargo.toml:1-100]()

## Child Pages

For detailed information on installation, system requirements, building from source, and contributing guidelines, refer to the child pages below:

- **1.1 Getting Started and Installation** — Installation instructions across macOS, Linux, and Windows, system prerequisites, first-run experiences, and onboarding flows. For details, see [Getting Started and Installation](#1.1).
- **1.2 Contributing and Development Setup** — Building from source, monorepo layout, test execution, `xtask` tasks, Nix integration, lints, and helper scripts. For details, see [Contributing and Development Setup](#1.2).

Sources:
- [Cargo.toml:1-239]()
- [README.md:1-48]()

---

