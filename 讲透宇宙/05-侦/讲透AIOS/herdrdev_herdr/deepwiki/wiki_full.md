# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [docs/next/CHANGELOG.md](docs/next/CHANGELOG.md)
- [docs/next/README.md](docs/next/README.md)
- [docs/next/website/src/content/docs/agent-skill.mdx](docs/next/website/src/content/docs/agent-skill.mdx)
- [docs/next/website/src/content/docs/index.mdx](docs/next/website/src/content/docs/index.mdx)
- [docs/next/website/src/content/docs/ja/agent-skill.mdx](docs/next/website/src/content/docs/ja/agent-skill.mdx)
- [docs/next/website/src/content/docs/ja/index.mdx](docs/next/website/src/content/docs/ja/index.mdx)
- [docs/next/website/src/content/docs/zh-cn/agent-skill.mdx](docs/next/website/src/content/docs/zh-cn/agent-skill.mdx)
- [docs/next/website/src/content/docs/zh-cn/index.mdx](docs/next/website/src/content/docs/zh-cn/index.mdx)
- [tests/cli/surface.rs](tests/cli/surface.rs)

</details>



`herdr` is a terminal workspace manager and runtime designed specifically for AI coding agents [Cargo.toml:6-6](), [README.md:29-29](). It provides a persistent background environment where multiple coding agents can operate in parallel, allowing users to monitor their status at a glance and interact with them using both keyboard and mouse-driven interfaces [README.md:31-35]().

Unlike traditional terminal multiplexers, `herdr` maintains first-class awareness of agent lifecycles, offering a socket API and CLI that allows agents to programmatically control workspaces, spawn panes, prompt each other, and coordinate actions [README.md:33-33]().

Sources: [Cargo.toml:6-6](), [README.md:29-35]()

## Key Features

*   **Agent Observability**: Real-time status tracking (working, blocked, done, idle) for agents running inside terminal panes [README.md:32-32]().
*   **Persistent Sessions**: Background server architecture ensures sessions survive client detachment, network drops, or machine restarts [README.md:31-31]().
*   **Agent-Aware API & CLI**: Programmatic JSON-RPC socket API and CLI enabling agents to inspect state, split panes, and wait for blocked peers [README.md:33-33]().
*   **Hybrid Interaction**: Combines `tmux`-style prefix keybindings with first-class mouse support for clicking, dragging, and splitting panes [README.md:35-35]().
*   **Extensible Plugin Architecture**: Plugin system supporting custom pane behaviors, overlays, and workflow extensions [README.md:36-36]().
*   **Native Performance**: Built entirely in Rust as a single compiled binary without Electron dependencies [README.md:37-37]().

Sources: [README.md:31-37](), [Cargo.toml:23-49]()

## System Architecture

`herdr` operates on a client/server model implemented via asynchronous Rust. The server manages pseudo-terminal (`portable-pty`) lifecycles, terminal emulation (`ghostty-vt`), agent detection heuristics, and session state persistence, while the TUI client renders the user interface via `ratatui` [Cargo.toml:28-49](), [Cargo.toml:56-57]().

### Natural Language Space to Code Entity Space

The following diagrams map high-level system domains to their underlying implementation files and core data structures.

**Component Mapping Diagram**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AppOrchestration["AppOrchestration"]
        TerminalRuntime["TerminalRuntime"]
        Configuration["Configuration"]
    end

    subgraph "CodeEntitySpace"
        A1["src/app/mod.rs::App"]
        A2["src/app/state.rs::AppState"]
        B1["crates/ghostty-vt::GhosttyPaneTerminal"]
        B2["vendor/portable-pty::PtyPair"]
        C1["Cargo.toml::Config"]
        C2["src/config/model.rs::UpdateConfig"]
    end

    AppOrchestration --> A1
    AppOrchestration --> A2
    TerminalRuntime --> B1
    TerminalRuntime --> B2
    Configuration --> C1
    Configuration --> C2
```
Sources: [Cargo.toml:28-57](), [Cargo.toml:56-57]()

**Subsystem Data Flow Diagram**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        PTYLayer["PTYLayer"]
        VTEmulation["VTEmulation"]
        UIrendering["UIrendering"]
    end

    subgraph "CodeEntitySpace"
        P1["vendor/portable-pty::native_pty_system"]
        P2["crates/ghostty-vt::VTStateMachine"]
        A1["src/app/mod.rs::App"]
        E1["ratatui::Terminal"]
        E2["src/ui.rs::compute_view_with_runtime_registry"]
    end

    PTYLayer --> P1
    P1 --> P2
    P2 --> A1
    A1 --> E2
    E2 --> E1
```
Sources: [Cargo.toml:39-41](), [Cargo.toml:56-57]()

## Detailed Guides

For deeper technical information, refer to the following child sections:

### Getting Started
Covers installation procedures across platforms (Homebrew, `mise`, Nix, curl script, and Windows PowerShell bootstrap), quick-start workflows, and first-run setup [README.md:42-56](). It also explains the configuration of stable versus preview update channels.

For details, see [Getting Started](#1.1).

### Core Concepts
Defines the fundamental structural abstractions: **Workspace**, **Tab**, **Pane**, **Agent**, and **Session**, detailing how they compose into hierarchical layouts [README.md:31-36](). It explains the client/server separation and persistent session lifecycle.

For details, see [Core Concepts](#1.2).

### Contributing and Development Workflow
Outlines the contributor workflow, including the usage of task runners, pull request gate validation rules, commit conventions, git worktree-based development, and pre-release audits [README.md:72-81]().

For details, see [Contributing and Development Workflow](#1.3).

---
Sources: [README.md:29-81](), [Cargo.toml:28-57]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distribution/preview.json](distribution/preview.json)
- [docs/next/website/src/content/docs/install.mdx](docs/next/website/src/content/docs/install.mdx)
- [docs/next/website/src/content/docs/ja/install.mdx](docs/next/website/src/content/docs/ja/install.mdx)
- [docs/next/website/src/content/docs/ja/windows-beta.mdx](docs/next/website/src/content/docs/ja/windows-beta.mdx)
- [docs/next/website/src/content/docs/windows-beta.mdx](docs/next/website/src/content/docs/windows-beta.mdx)
- [docs/next/website/src/content/docs/zh-cn/install.mdx](docs/next/website/src/content/docs/zh-cn/install.mdx)
- [docs/next/website/src/content/docs/zh-cn/windows-beta.mdx](docs/next/website/src/content/docs/zh-cn/windows-beta.mdx)
- [docs/preview/website/src/content/docs/install.mdx](docs/preview/website/src/content/docs/install.mdx)
- [docs/preview/website/src/content/docs/ja/install.mdx](docs/preview/website/src/content/docs/ja/install.mdx)
- [docs/preview/website/src/content/docs/ja/troubleshooting.mdx](docs/preview/website/src/content/docs/ja/troubleshooting.mdx)
- [docs/preview/website/src/content/docs/troubleshooting.mdx](docs/preview/website/src/content/docs/troubleshooting.mdx)
- [docs/preview/website/src/content/docs/zh-cn/install.mdx](docs/preview/website/src/content/docs/zh-cn/install.mdx)
- [docs/preview/website/src/content/docs/zh-cn/troubleshooting.mdx](docs/preview/website/src/content/docs/zh-cn/troubleshooting.mdx)
- [src/config/write.rs](src/config/write.rs)
- [src/update.rs](src/update.rs)

</details>



## Purpose and Scope

This page covers the installation, initialization, update workflows, and update channels for `herdr`. It details how binaries are installed across Unix and Windows platforms, how package managers (`mise`, Homebrew, Nix) integrate with the source and build system, how the first-run experience bootstraps background sessions, and how the self-update pipeline handles stable versus preview channels.

Sources: [docs/next/website/src/content/docs/install.mdx:1-160](), [src/update.rs:1-121]()

---

## Installation Methods

Herdr provides multiple installation paths depending on your operating system and preferred toolchain [docs/next/website/src/content/docs/install.mdx:6-8]().

### Unix (Linux & macOS)
The standard shell bootstrap script detects platform and architecture, downloading the appropriate release binary [docs/next/website/src/content/docs/install.mdx:10-14]():
```bash
curl -fsSL https://herdr.dev/install.sh | sh
```
The installation script verifies binary checksums before moving the binary into `~/.local/bin` [docs/next/website/src/content/docs/install.mdx:93-98]().

### Windows
Windows binaries are distributed with app-local ConPTY runtimes [docs/next/website/src/content/docs/install.mdx:100-102](). The PowerShell installer manages versioned install folders and updates version junctions without overwriting running executables [docs/next/website/src/content/docs/install.mdx:16-28]():
```powershell
powershell -ExecutionPolicy Bypass -c "irm https://herdr.dev/install.ps1 | iex"
```
For restrictive endpoint security settings, a Command Prompt bootstrap script is available [docs/next/website/src/content/docs/install.mdx:22-26]():
```cmd
curl.exe -fsSLo install.cmd https://herdr.dev/install.cmd && install.cmd && del install.cmd
```

### Package Managers
| Manager | Command | Notes |
| :--- | :--- | :--- |
| **Homebrew** | `brew install herdr` | Upgraded via `brew upgrade` [docs/next/website/src/content/docs/install.mdx:30-36](). |
| **mise** | `mise use -g herdr` | Utilizes the mise tool registry [docs/next/website/src/content/docs/install.mdx:38-46](). |
| **Nix** | `nix profile install github:herdrdev/herdr/v0.x.y` | Builds from source via flake [docs/next/website/src/content/docs/install.mdx:48-58](). |

Sources: [docs/next/website/src/content/docs/install.mdx:1-102](), [src/config/write.rs:1-47]()

---

## First-Run Experience and Quick-Start Workflow

When executing `herdr` without arguments, the application initializes or attaches to a default background session [docs/next/website/src/content/docs/install.mdx:106-110]().

### Quick-Start Execution Flow
1. **Launch**: Run `herdr` in any project workspace [docs/next/website/src/content/docs/install.mdx:106-110]().
2. **Server Autodetection**: Checks whether a daemon is active on the client socket. If absent, a background server is spawned and awaited.
3. **Workspace & Agent Integration**: Workspaces manage tab/pane layouts, while agent heuristics scan foreground process groups to track agent states.
4. **Detach**: Press the configured prefix and detach key to detach while keeping server panes and agents running in the background.

### Data Flow: Installation to Execution
This diagram bridges user-facing installation commands to internal Rust code entities.

Diagram: Installation and Execution Bootstrap Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ShellInstallScript --> DetectPlatformAndArch
        DetectPlatformAndArch --> DownloadBinaryAsset
        DownloadBinaryAsset --> PlaceOnPathOrJunction
    end

    subgraph "CodeEntitySpace"
        PlaceOnPathOrJunction --> is_server_listening["crate::server::autodetect::is_server_listening"]
        is_server_listening --> load_config["crate::config::Config::load"]
        load_config --> active_api_socket_path["crate::session::active_api_socket_path"]
        active_api_socket_path --> App_new["crate::app::App::new"]
    end

    subgraph "ExecutionRuntime"
        App_new --> DefaultWorkspaceContainer
        DefaultWorkspaceContainer --> PaneRuntime_spawn["PaneRuntime::spawn"]
        PaneRuntime_spawn --> scan_foreground_processes["crate::detect::scan_foreground_processes"]
    end
```

Sources: [docs/next/website/src/content/docs/install.mdx:10-28](), [docs/next/website/src/content/docs/install.mdx:106-112]()

---

## Update Channels and Update Logic

Herdr manages updates through channel configurations (`stable` vs `preview`) and checks manifests hosted on `herdr.dev` [docs/next/website/src/content/docs/install.mdx:124-138]().

### Stable vs Preview Channels
* **Stable**: Default channel for direct installs; recommended for production use [docs/next/website/src/content/docs/install.mdx:124-124]().
* **Preview**: Tracks development branch commits via preview manifests [docs/next/website/src/content/docs/install.mdx:138-140]().

### Update Execution Architecture
The update pipeline compares semantic versions (`Version::current` vs remote manifest) and performs atomic binary replacements or experimental live handoffs [src/update.rs:86-88]().

Diagram: Update Pipeline and Version Resolution
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserUpdateCommand["herdr update"] --> ChannelConfigured["UpdateChannel::configured"]
    end

    subgraph "RemoteManifests"
        ChannelConfigured -->|Stable| StableUrl["STABLE_UPDATE_MANIFEST_URL"]
        ChannelConfigured -->|Preview| PreviewUrl["PREVIEW_UPDATE_MANIFEST_URL"]
    end

    subgraph "CodeEntitySpace"
        StableUrl & PreviewUrl --> VersionParse["Version::parse"]
        VersionParse --> AssetDeserialize["AssetRef::deserialize"]
        AssetDeserialize --> RunUpdate["crate::update::run_update"]
        RunUpdate --> AtomicReplacement["AtomicBinaryReplacement"]
        AtomicReplacement --> ServerHandoff["ServerLiveHandoff"]
    end
```

Sources: [docs/next/website/src/content/docs/install.mdx:124-150](), [src/update.rs:25-121]()

---

## Platform-Specific Details

### Windows ConPTY Runtime
Windows distributions package `herdr.exe` alongside its app-local ConPTY dependencies in a zip archive [docs/next/website/src/content/docs/install.mdx:100-102](). The extracted files must remain bundled together in their versioned directory structure [docs/next/website/src/content/docs/install.mdx:100-102]().

### Nix Flake Integration
The Nix package definition compiles Herdr from source utilizing standard Rust flake paradigms, vendoring toolchain dependencies for `libghostty-vt` compilation with SIMD and optimization settings configured in environment attributes [docs/next/website/src/content/docs/install.mdx:48-64]().

Sources: [docs/next/website/src/content/docs/install.mdx:48-64](), [docs/next/website/src/content/docs/install.mdx:100-102]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/actions.rs](src/app/actions.rs)
- [src/app/api.rs](src/app/api.rs)
- [src/app/mod.rs](src/app/mod.rs)
- [src/app/runtime.rs](src/app/runtime.rs)
- [src/app/state.rs](src/app/state.rs)
- [src/config.rs](src/config.rs)
- [src/config/keybinds.rs](src/config/keybinds.rs)
- [src/config/model.rs](src/config/model.rs)
- [src/events.rs](src/events.rs)
- [src/main.rs](src/main.rs)
- [src/persist.rs](src/persist.rs)
- [src/server/headless.rs](src/server/headless.rs)
- [src/ui.rs](src/ui.rs)
- [src/workspace.rs](src/workspace.rs)
- [src/workspace/tab.rs](src/workspace/tab.rs)

</details>



This section defines the fundamental abstractions used by herdr to organize terminal environments, remote machines, and AI coding agents. It details the relationship between workspaces, tabs, panes, agents, sessions, and machine endpoints, explaining the underlying client/server architecture and persistent session lifecycle.

Sources: `[src/server/headless.rs:1-15]`, `[src/workspace.rs:176-196]`, `[src/workspace/tab.rs:38-52]`, `[src/persist.rs:1-6]`

---

## The Herdr Hierarchy and Composition

Herdr organizes terminal processes, remote infrastructure, and AI agents into a hierarchical data structure. Every abstraction maps directly to underlying Rust structs and modules within the codebase.

| Entity | Description | Code Identifier |
| :--- | :--- | :--- |
| **Session** | The top-level persistence boundary containing all workspaces and tabs. | `SessionSnapshot` `[src/persist.rs:18-20]()` |
| **Workspace** | A project-level container mapping to a Git repository or worktree. | `Workspace` `[src/workspace.rs:176-196]()` |
| **Tab** | A single viewport layout within a workspace containing a tree of panes. | `Tab` `[src/workspace/tab.rs:38-52]()` |
| **Pane** | A terminal emulator instance running a PTY process or plugin view. | `PaneId` `[src/layout.rs:10-11]`, `TerminalRuntime` `[src/terminal.rs]()` |
| **Agent** | A logical state overlay detected within a pane via heuristics or hooks. | `AgentState` `[src/detect.rs:10-17]()` |
| **Endpoint / Machine** | A local or remote machine federation target managing client/server connections. | `endpoint` `[src/client/endpoint/]()` |

### Composition Diagram (Natural Language to Code Entity Space)

Title: Herdr Hierarchical Composition Architecture

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        S["Session"]
        W["Workspace"]
        T["Tab"]
        P["Pane"]
        EM["Endpoint/Machine"]
    end

    subgraph "Code_Entity_Space"
        Persist["SessionSnapshot [src/persist.rs:18-20]"]
        WS["Workspace [src/workspace.rs:176-196]"]
        TabStruct["Tab [src/workspace/tab.rs:38-52]"]
        PID["PaneId [src/layout.rs:10-11]"]
        TR["TerminalRuntime [src/terminal.rs]"]
        EP["endpoint [src/client/endpoint/]"]
    end

    S --> Persist
    W --> WS
    T --> TabStruct
    P --> PID
    PID --> TR
    EM --> EP
    Persist --> WS
    WS --> TabStruct
    TabStruct --> PID
```

Sources: `[src/persist.rs:18-20]`, `[src/workspace.rs:176-196]`, `[src/workspace/tab.rs:38-52]`, `[src/layout.rs:10-11]`, `[src/terminal.rs]()`, `[src/client/endpoint/]()`

---

## Workspace, Tab, Pane, and Endpoint Abstractions

### Workspace
A `Workspace` `[src/workspace.rs:176-196]()` serves as the primary unit of project isolation, tracking a stable public `id`, an optional `custom_name`, identity source paths, and cached Git metadata (`cached_git_branch`, `cached_git_space`) `[src/workspace.rs:176-196]()`. Public workspace IDs are generated using base-32 encoding via `generate_workspace_id()` `[src/workspace.rs:107-110]()`.

### Tab and Pane Layout
Each workspace maintains a collection of `Tab` instances (`Tab` `[src/workspace/tab.rs:38-52]()`). A tab owns a binary space partitioning (BSP) tile layout (`TileLayout`) and a set of pane viewports (`panes`). A `Pane` represents an individual terminal window inside a tab's layout tree, identified globally by a `PaneId` `[src/layout.rs:10-11]()`. PTY lifecycle and process spawning are managed by `TerminalRuntime` `[src/terminal.rs]()` and initialized via `Tab::new` `[src/workspace/tab.rs:57-70]()`.

### Endpoint and Machine Subsystem
The `endpoint` module (`[src/client/endpoint/]()`) manages multi-machine federation and remote access. It maintains an endpoint catalog/registry, supervisors, health monitors, and writer lanes that allow clients to aggregate navigation across local and saved SSH machines (`herdr machine`).

Sources: `[src/workspace.rs:107-196]`, `[src/workspace/tab.rs:38-70]`, `[src/layout.rs:10-11]`, `[src/terminal.rs]()`, `[src/client/endpoint/]()`

---

## Agent Detection and State Pipeline

An agent represents an AI coding assistant running inside a pane. Herdr tracks agent activity through state machines attached to each pane (`AgentState` `[src/detect.rs:10-17]()`). Events flow from PTY output screens and plugin reporting hooks into state evaluation loops.

### Detection and State Flow Diagram (Natural Language to Code Entity Space)

Title: Agent Detection and State Flow Pipeline

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        AN["Agent Detection"]
        AS["Agent State"]
    end

    subgraph "Code_Entity_Space"
        PTY["TerminalRuntime [src/terminal.rs]"] --> Buffer["TerminalState"]
        Buffer --> Heuristics["Screen Heuristics Engine"]
        Heuristics --> State["AgentState [src/detect.rs:10-17]"]
        Hooks["AppEvent [src/events.rs:78-190]"] --> State
        State --> Rollup["aggregate_state [src/workspace/aggregate.rs:61-75]"]
    end

    AN --> PTY
    AS --> State
```

Sources: `[src/terminal.rs]()`, `[src/detect.rs:10-17]`, `[src/events.rs:78-190]`, `[src/workspace/aggregate.rs:61-75]`

---

## Client/Server Model and Headless Server Architecture

Herdr uses a decoupled client/server architecture. The backend runs as a persistent headless server (`HeadlessServer` `[src/server/headless.rs:192-195]()`), while clients attach and detach dynamically via local Unix domain sockets or named pipes (`herdr.sock` and `herdr-client.sock`).

### Client/Server Architecture and Data Flow

Title: Client and Headless Server Data Flow

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Client["Thin Client"]
        Server["Headless Server"]
        Persist["Persistence"]
    end

    subgraph "Code_Entity_Space"
        CC["run_client [src/client/mod.rs:55-56]"] --> Stream["ClientStream"]
        Stream --> HS["HeadlessServer [src/server/headless.rs:192-195]"]
        HS --> CRS["ClientRenderState [src/server/render_stream.rs:15-27]"]
        HS --> Save["persist::save [src/persist.rs:1-12]"]
        Save --> Snap["SessionSnapshot [src/persist.rs:18-20]"]
    end
```

Sources: `[src/client/mod.rs:55-56]`, `[src/server/headless.rs:192-195]`, `[src/server/render_stream.rs:15-27]`, `[src/persist.rs:1-20]`

---

## Persistent Session Lifecycle and Handoff

*   **State Persistence**: The server serializes active workspaces, tab trees, pane layouts, and working directories to `~/.config/herdr/session.json`, with screen history stored in `session-history.json` and plugins in `plugins.json` `[src/persist.rs:1-6]()`. Persistence is triggered asynchronously via throttled save schedulers (`SessionWriter` `[src/persist.rs:22]()`).
*   **Live Handoff**: Herdr supports zero-downtime upgrades and handoffs. A new server binary can inherit active PTY file descriptors from an existing daemon using Unix socket passing (`SCM_RIGHTS`), ensuring background compilation and shell tasks remain uninterrupted `[src/persist.rs:15-16]()`.

Sources: `[src/persist.rs:1-22]`, `[src/server/headless.rs:192-195]()`, `[src/server/render_stream.rs:15-27]()`

---

# Page: Contributing and Development Workflow

# Contributing and Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/herdr-pre-release-audit/SKILL.md](.agents/skills/herdr-pre-release-audit/SKILL.md)
- [.agents/skills/herdr-pre-release-audit/references/pre-release-audit.md](.agents/skills/herdr-pre-release-audit/references/pre-release-audit.md)
- [.agents/skills/herdr-throwaway-repro/SKILL.md](.agents/skills/herdr-throwaway-repro/SKILL.md)
- [.github/APPROVED_CONTRIBUTORS](.github/APPROVED_CONTRIBUTORS)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/MAINTAINERS](.github/MAINTAINERS)
- [.github/workflows/pr-gate.yml](.github/workflows/pr-gate.yml)
- [.pi/prompts/pre-release-audit.md](.pi/prompts/pre-release-audit.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [justfile](justfile)
- [scripts/preview.py](scripts/preview.py)
- [scripts/test_preview.py](scripts/test_preview.py)
- [scripts/test_ui_hot_path_architecture.py](scripts/test_ui_hot_path_architecture.py)

</details>



## Purpose and Scope

This page outlines the technical standards, task automation workflows, quality gates, and audit processes required for contributing to the `herdr` codebase. As a high-performance terminal runtime and agent environment, the project enforces strict architectural invariants, automated validation scripts, and contributor policies. The guidelines cover universal project rules, task execution via `just`, the automated PR gating mechanism, worktree-based development, and the pre-release audit pipeline [AGENTS.md:5-17](), [CONTRIBUTING.md:1-32]().

Sources: [AGENTS.md:5-17](), [CONTRIBUTING.md:1-32]()

## Core Development Principles

The codebase enforces strict design rules to maintain testability and deterministic performance:

*   **State Separation**: `AppState` is pure data, testable without PTYs or async runtimes. `PaneState` is entirely decoupled from `PaneRuntime` [AGENTS.md:30-30]().
*   **Pure Rendering**: `compute_view()` handles geometry calculations and layout mutations, whereas `render()` takes an immutable `&AppState` reference and performs only drawing operations. State mutations during render are strictly forbidden [AGENTS.md:31-31]().
*   **No God Objects**: Modular separation is enforced (e.g., the `app/` subsystem is explicitly partitioned into state, actions, and input handlers) [AGENTS.md:32-32]().
*   **Platform Isolation**: OS-specific implementations reside in `src/platform/<os>.rs`, exposing only shared traits, types, and wrappers through `src/platform/mod.rs`. Core modules must not contain `#[cfg(target_os)]` conditional compilation blocks [AGENTS.md:33-33]().
*   **Multiplicative Performance Guardrails**: Workloads within pane-scaled rendering, PTY parsing, and client frame fanout are treated as multiplicative. Any expansion in these loops requires profiling via `just bench-render-scale` [AGENTS.md:38-58]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        StateIsolation["State Separation"]
        PureRender["Pure View Rendering"]
        PlatformBoundary["Platform Code Isolation"]
    end

    subgraph "Code_Entity_Space"
        AppStateStruct["AppState struct in src/state/"]
        PaneStateStruct["PaneState and PaneRuntime"]
        ComputeViewFn["compute_view() and render()"]
        PlatformMods["src/platform/mod.rs and src/platform/macos.rs"]
    end

    StateIsolation --> AppStateStruct
    StateIsolation --> PaneStateStruct
    PureRender --> ComputeViewFn
    PlatformBoundary --> PlatformMods
```
*Sources: [AGENTS.md:28-33](), [AGENTS.md:38-58]()*

Sources: [AGENTS.md:28-58]()

## Task Runner: Justfile

Herdr uses `just` as its primary task runner (`justfile`) to orchestrate Cargo builds, test suites, linter checks, and maintenance contracts.

| Command | Target Code Entities / Scripts | Description |
| :--- | :--- | :--- |
| `just check` | `justfile:ci`, `justfile:windows-lint`, `justfile:docs-contract-test` | Comprehensive local validation including tests, Windows cross-lint, and doc contracts [justfile:57-67]() |
| `just test` | `cargo nextest`, `justfile:maintenance-test` | Executes nextest suites alongside repository maintenance contract tests [justfile:7-13]() |
| `just lint` | `cargo fmt`, `cargo clippy` | Runs formatting checks and clippy with `-D warnings` enabled [justfile:33-37]() |
| `just windows-lint` | Cross-compiles and lints `x86_64-pc-windows-msvc` target from Unix/macOS hosts | Catches target-specific compile and lint errors early [justfile:60-63]() |
| `just bench-release-smoke` | `scripts/release_perf_smoke.sh` | Performs a CPU performance comparison against the stable binary baseline [justfile:117-120]() |
| `just release-docs-check` | `scripts/test_changelog.py`, `scripts/config_reference_check.py`, doc files | Validates documentation parity, changelogs, and translation completeness [justfile:139-157]() |

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        TaskAutomation["Task Automation"]
        ReleaseValidation["Release Validation"]
    end

    subgraph "Code_Entity_Space"
        JustfileRule["justfile target definitions"]
        ChangelogScript["scripts/test_changelog.py"]
        ConfigCheckScript["scripts/config_reference_check.py"]
        PreviewScript["scripts/preview.py"]
    end

    TaskAutomation --> JustfileRule
    ReleaseValidation --> ChangelogScript
    ReleaseValidation --> ConfigCheckScript
    ReleaseValidation --> PreviewScript
```
*Sources: [justfile:7-166]()*

Sources: [justfile:1-166]()

## PR Gate Rules and Contributor Policy

Contributions are strictly regulated by the automated pull request gate workflow (`.github/workflows/pr-gate.yml`) and contributor criteria defined in `CONTRIBUTING.md`.

*   **Contributor Eligibility**: Only verified maintainers listed in `.github/MAINTAINERS` and approved contributors listed in `.github/APPROVED_CONTRIBUTORS` may submit implementation pull requests. The approved contributors list is curated by maintainers and does not confer maintainership privileges [.github/MAINTAINERS:1-5](), [.github/APPROVED_CONTRIBUTORS:1-76]().
*   **Unsolicited PRs**: Pull requests from contributors not on these lists are automatically closed by a GitHub Actions workflow using `actions/github-script` to enforce policy [.github/workflows/pr-gate.yml:12-168](), [CONTRIBUTING.md:23-32]().
*   **AI Review Requests**: For approved PRs that are not drafts, the workflow triggers AI review bots (`@coderabbitai` and `@greptileai`) via issue comments [.github/workflows/pr-gate.yml:101-126]().

```mermaid
graph TD
    PR["Pull Request from Contributor"]
    CheckMaintainer["Verify maintainer or approved contributor"]
    AutoClose["Automatically close if not approved"]
    TriggerAIReview["Trigger AI reviewers if approved and ready"]
    Comment["Post gate status comment"]

    PR --> CheckMaintainer
    CheckMaintainer -- No --> AutoClose
    CheckMaintainer -- Yes --> TriggerAIReview
    TriggerAIReview --> Comment
```
*Sources: [.github/workflows/pr-gate.yml:12-168](), [CONTRIBUTING.md:23-32](), [.github/APPROVED_CONTRIBUTORS:1-76]()*

Sources: [CONTRIBUTING.md:23-32](), [.github/MAINTAINERS:1-5](), [.github/APPROVED_CONTRIBUTORS:1-76](), [.github/workflows/pr-gate.yml:12-168]()

## Commit Conventions and Worktree-Based Development

Maintainers and approved contributors use standard git practices and worktree isolation to manage concurrent tasks safely and clearly.

### Commit Message Conventions

* Commit titles follow lowercase conventional commit style, e.g., `fix: handle pane focus` [CONTRIBUTING.md:94-94]().
* Related issues are referenced using body lines with the format `refs #<issue-number>`, but **closing keywords like `fixes` or `closes` are avoided** to prevent premature issue closure before release [CONTRIBUTING.md:96-102](), [.agents/skills/herdr-pre-release-audit/references/pre-release-audit.md:54-60]().

### Git Worktree Development

To avoid lockfile contention and environment bleed, development branches are created as separate Git worktrees:

* A canonical checkout holds the main repository.
* Additional feature or fix branches use `git worktree add` in isolated directories [AGENTS.md:5-25]().
* Each worktree runs independent builds, tests, and `just` commands locally before submitting PRs [AGENTS.md:5-25]().

```mermaid
graph TD
    RepoRoot["Canonical Checkout"]
    Worktree1["Worktree: fix-pty"]
    Worktree2["Worktree: feat-agent"]
    LocalCI1["Local CI: cargo test + just check"]
    LocalCI2["Local CI: cargo test + just check"]

    RepoRoot -- "git worktree add" --> Worktree1
    RepoRoot -- "git worktree add" --> Worktree2
    Worktree1 --> LocalCI1
    Worktree2 --> LocalCI2
```
*Sources: [CONTRIBUTING.md:94-102](), [AGENTS.md:5-25]()*

Sources: [CONTRIBUTING.md:94-102](), [AGENTS.md:5-25](), [.agents/skills/herdr-pre-release-audit/references/pre-release-audit.md:54-60]()

## Pre-Release Audit Process

Before publishing a release, the repository undergoes a comprehensive pre-release audit to ensure documentation, changelogs, and release notes are consistent and complete. This process is encapsulated in `.pi/prompts/pre-release-audit.md` and supported by `just` commands and auxiliary scripts such as `scripts/preview.py` [.pi/prompts/pre-release-audit.md:1-123](), [scripts/preview.py:76-176]().

### Audit Workflow

1. **Base Reference Selection**  
   Select the base ref for the release audit, typically preferring the latest stable release tag or preview base state [.pi/prompts/pre-release-audit.md:10-17](), [scripts/preview.py:76-86]().

2. **Commit Inspection**  
   Use first-parent git history to inspect merged PRs and direct commits since the base ref. Extract user-facing changes and classify them as features, fixes, docs, or housekeeping [.pi/prompts/pre-release-audit.md:18-36]().

3. **Changelog and Docs Audit**  
   Validate that all meaningful user-facing changes appear in `docs/next/CHANGELOG.md`. Audit public documentation in `docs/next/README.md` and localized website docs for fresh coverage [.pi/prompts/pre-release-audit.md:47-72]().

4. **Finalization and Validation**  
   Ensure staged changes are finalized, run lint and benchmarking checks (`just bench-render-scale`), and produce a readiness report [.pi/prompts/pre-release-audit.md:73-81]().

### Automation Integration

* `just release-docs-check` runs dedicated scripts to check changelog accuracy and documentation translation parity [justfile:139-157]().
* `just bench-render-scale` profiles critical UI render paths at scale to detect performance regressions iteratively [justfile:92-94]().

```mermaid
flowchart LR
    subgraph "Verification_Commands"
        DocsCheck["just release-docs-check"]
        BenchScale["just bench-render-scale"]
    end

    subgraph "Validation_Scripts_and_Files"
        ChangelogCheck["scripts/test_changelog.py"]
        TransParity["scripts/docs_translation_parity.py"]
        NextChangelog["docs/next/CHANGELOG.md"]
        NextReadme["docs/next/README.md"]
    end

    DocsCheck --> ChangelogCheck & TransParity
    ChangelogCheck --> NextChangelog
    TransParity --> NextReadme
```
*Sources: [.pi/prompts/pre-release-audit.md:1-123](), [justfile:92-157]()*

Sources: [.pi/prompts/pre-release-audit.md:1-123](), [justfile:92-157](), [scripts/preview.py:76-176]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/actions.rs](src/app/actions.rs)
- [src/app/api.rs](src/app/api.rs)
- [src/app/mod.rs](src/app/mod.rs)
- [src/app/runtime.rs](src/app/runtime.rs)
- [src/app/state.rs](src/app/state.rs)
- [src/config.rs](src/config.rs)
- [src/config/keybinds.rs](src/config/keybinds.rs)
- [src/config/model.rs](src/config/model.rs)
- [src/events.rs](src/events.rs)
- [src/main.rs](src/main.rs)
- [src/persist.rs](src/persist.rs)
- [src/server/headless.rs](src/server/headless.rs)
- [src/ui.rs](src/ui.rs)
- [src/workspace.rs](src/workspace.rs)
- [src/workspace/tab.rs](src/workspace/tab.rs)

</details>



Herdr utilizes a client/server architecture designed to provide persistent terminal sessions that survive client disconnects, remote SSH sessions, and even live handoffs between server processes. The system is built around a central event loop that orchestrates state mutations, PTY I/O, and a virtual rendering pipeline.

---

## System Overview

The following diagram illustrates the high-level relationship between the `HeadlessServer` [src/server/headless.rs:192-194](), the `App` orchestration layer [src/app/mod.rs:105-169](), and external client connections, bridging natural language system concepts to their respective code entities.

### Core Component Interaction
```mermaid
graph TD
    subgraph "Headless Server Space"
        Server["HeadlessServer src/server/headless.rs"]
        ClientConn["ClientConnection src/server/clients.rs"]
    end

    subgraph "Application Core"
        AppStruct["App src/app/mod.rs"]
        AppStateStruct["AppState src/app/state.rs"]
        EventLoop["tokio::select! src/server/headless.rs"]
    end

    subgraph "Terminal Subsystem"
        Registry["TerminalRuntimeRegistry src/terminal/mod.rs"]
        PTY["PaneRuntime src/pane/mod.rs"]
    end

    subgraph "External Space"
        Client["client::run_terminal_session src/client/mod.rs"]
        Socket["herdr-client.sock"]
    end

    Client <--> Socket
    Socket <--> ClientConn
    ClientConn -- "Input Events" --> EventLoop
    EventLoop -- "Mutate" --> AppStateStruct
    AppStruct -- "Manages" --> Registry
    Registry -- "I/O" --> PTY
    AppStruct -- "Render" --> Server
    Server -- "Encoded Frames" --> ClientConn
```
Sources: [src/app/mod.rs:105-169](), [src/server/headless.rs:192-194](), [src/client/mod.rs:1-14]().

---

## App Orchestration and State Management

The `App` struct [src/app/mod.rs:105-169]() is the central orchestrator holding the `AppState` [src/app/state.rs:34-100](), which contains the pure data representation of workspaces, tabs, and panes. The `App` manages the main event loop, handling internal events, API requests, raw input, and scheduled timers [src/app/mod.rs:36-44]().

### App Event Loop
```mermaid
graph TD
    subgraph "Application Core"
        AppStruct["App src/app/mod.rs"]
        AppStateStruct["AppState src/app/state.rs"]
        EventTx["event_tx src/app/mod.rs"]
        EventRx["event_rx src/app/mod.rs"]
        ApiRx["api_rx src/app/mod.rs"]
        RenderDirty["render_dirty src/render_signal.rs"]
    end

    subgraph "Event Sources"
        InternalEvents["AppEvent src/events.rs"]
        ApiRequests["ApiRequestMessage src/api/mod.rs"]
        RenderRequests["RenderSignal src/render_signal.rs"]
    end

    subgraph "Main Loop"
        Loop["tokio::select! src/server/headless.rs"]
        DrainHandleRender["drain_internal_events src/app/runtime.rs"]
    end

    InternalEvents --> EventTx
    ApiRequests --> ApiRx
    RenderRequests --> RenderDirty

    EventTx --> EventRx
    EventRx --> Loop
    ApiRx --> Loop
    RenderDirty --> RenderRequests

    Loop -- "Process" --> DrainHandleRender
    DrainHandleRender -- "Mutate" --> AppStateStruct
    AppStruct -- "Contains" --> AppStateStruct
```
Sources: [src/app/mod.rs:105-169](), [src/app/runtime.rs:1-10](), [src/server/headless.rs:120-135]().

For details, see [App Orchestration and State Management](#2.1).

---

## Headless Server and Client Protocol

Herdr runs a `HeadlessServer` [src/server/headless.rs:192-194]() that maintains sessions when no UI is visible. It performs virtual rendering into a memory buffer using Ratatui. When clients attach via the Unix domain socket (`herdr-client.sock`), the server streams frames using binary protocols and transport lanes [src/server/headless.rs:1-16]().

For details, see [Headless Server and Client Protocol](#2.2).

Sources: [src/server/headless.rs:1-16](), [src/client/mod.rs:1-14]().

---

## PTY and Terminal Runtime

Each terminal pane in Herdr is backed by a `PaneRuntime` and managed through the `TerminalRuntimeRegistry` [src/app/mod.rs:108](). These runtimes ensure that I/O actors process shell output and PTY lifecycles independently of whether the pane is actively being viewed in the TUI [src/server/headless.rs:1-16]().

For details, see [PTY and Terminal Runtime](#2.3).

Sources: [src/app/mod.rs:108](), [src/server/headless.rs:1-16]().

---

## Layout Engine

Herdr uses a Binary Space Partitioning (BSP) tree to manage pane layouts within a tab. The engine handles split, resize, and swap operations, zoom mode, and computes view geometries for rendering [src/ui.rs:52-108]().

For details, see [Layout Engine](#2.4).

Sources: [src/ui.rs:52-108](), [src/app/state.rs:1-27]().

---

## Session Persistence and Handoff

Persistence is handled via periodic snapshots debounced by `SESSION_SAVE_DEBOUNCE` [src/app/mod.rs:44]() writing to `session.json`, and live handoffs passing open PTY file descriptors via `SCM_RIGHTS` [src/server/headless.rs:1-16]() during server upgrades.

For details, see [Session Persistence and Handoff](#2.5).

Sources: [src/app/mod.rs:44](), [src/server/headless.rs:1-16]().

---

# Page: App Orchestration and State Management

# App Orchestration and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/agents.rs](src/app/agents.rs)
- [src/app/api/layouts.rs](src/app/api/layouts.rs)
- [src/app/api/panes.rs](src/app/api/panes.rs)
- [src/app/api/plugins/panes.rs](src/app/api/plugins/panes.rs)
- [src/app/api/tabs.rs](src/app/api/tabs.rs)
- [src/app/api/workspaces.rs](src/app/api/workspaces.rs)
- [src/app/creation.rs](src/app/creation.rs)
- [src/app/custom_commands.rs](src/app/custom_commands.rs)
- [src/app/mod.rs](src/app/mod.rs)
- [src/app/popup.rs](src/app/popup.rs)
- [src/app/state.rs](src/app/state.rs)
- [src/config.rs](src/config.rs)
- [src/config/keybinds.rs](src/config/keybinds.rs)
- [src/config/model.rs](src/config/model.rs)
- [src/main.rs](src/main.rs)
- [src/ui.rs](src/ui.rs)

</details>



This page details the central orchestration logic of `herdr`, focusing on the `App` struct, the asynchronous event loop (`tokio::select!`), the Drain-Handle-Render cycle, the structure of global application state (`AppState`), and live configuration hot-reloading.

## Purpose and Scope

The orchestration layer bridges pure data representations of the workspace layout and terminal grid with active I/O runtimes, asynchronous process actors, and external API requests. It governs how events are drained, how state mutations are processed, how views are computed, and how configuration files are safely reloaded on the fly.

Sources: [src/app/mod.rs:1-30](), [src/app/state.rs:1-27]()

---

## The App Struct and Event Loop

The `App` struct is the primary owner of the application lifecycle, combining `AppState` with runtime handles such as PTY registries, asynchronous event channels (`event_tx`, `event_rx`), API request channels (`api_rx`), render signals (`render_notify`, `render_dirty`), and background task deadlines [src/app/mod.rs:105-161](). 

The application behavior under different environments is governed by `AppPolicy`, which configures session persistence, restoration, and background updates [src/app/mod.rs:70-103]().

| Event Source | Code Entity | Description |
| :--- | :--- | :--- |
| **Internal Events** | `AppEvent` via `event_rx` | Signals from PTYs (process exit, output), Git status refreshes, and timers [src/app/mod.rs:109-110]() |
| **API Requests** | `ApiRequestMessage` via `api_rx` | JSON-RPC requests arriving via Unix domain sockets or named pipes [src/app/mod.rs:111]() |
| **Render Signal** | `render_notify` / `render_dirty` | Synchronization primitives triggered when state changes require a UI redraw [src/app/mod.rs:164-165]() |

### Code Entity Mapping: Event Loop Subsystem Integration

Title: "Event Loop Subsystem Integration"

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PTY["PTY Process Output"]
        Socket["JSON-RPC Socket Request"]
        RenderNotify["Render Notification"]
    end

    subgraph "Code_Entity_Space"
        Drain["App::event_rx / App::api_rx"]
        Handle["App::handle_internal_event_with_render_impact"]
        Mutation["AppState & TerminalRuntimeRegistry"]
        Geom["ui::compute_view_with_runtime_registry"]
    end

    PTY --> Drain
    Socket --> Drain
    RenderNotify --> Drain
    Drain --> Handle
    Handle --> Mutation
    Mutation --> Geom
```

Sources: [src/app/mod.rs:70-165](), [src/ui.rs:51-63]()

---

## The Drain-Handle-Render Cycle

`herdr` implements a strict "Drain-Handle-Render" pattern to prevent layout thrashing and ensure thread-safe state synchronization:

1. **Drain**: The event loop consumes a batch of queued messages up to configured limits before yielding to layout calculations [src/app/mod.rs:109-111]().
2. **Handle**: Events are dispatched to handlers like internal event routers or API request processors, mutating `AppState` via action methods [src/app/api/panes.rs:34-142]().
3. **Render**: If state changes mark the frame as dirty, the engine invokes `compute_view_with_runtime_registry` to reconcile geometry, subject to `MIN_RENDER_INTERVAL` (16ms) throttling, followed by stateless rendering through `ratatui` [src/app/mod.rs:39](), [src/ui.rs:51-63]().

### Code Entity Mapping: Drain-Handle-Render Execution Flow

Title: "Drain-Handle-Render Pipeline"

```mermaid
sequenceDiagram
    participant Loop as "App::event_rx"
    participant Drain as "App::event_rx"
    participant Handle as "App::handle_pane_split"
    participant Render as "App::last_render_at"
    participant UI as "ui::compute_view_with_runtime_registry"

    Loop->>Drain: "Try receive batch"
    Drain-->>Loop: "AppEvent batch"
    Loop->>Handle: "Process events & mutate AppState"
    Loop->>Render: "Check MIN_RENDER_INTERVAL (16ms)"
    Render-->>Loop: "Can render"
    Loop->>UI: "compute_view_with_runtime_registry()"
```

Sources: [src/app/mod.rs:39](), [src/app/api/panes.rs:34-142](), [src/ui.rs:51-63]()

---

## State Management (`AppState`)

`AppState` defines the complete model of the application's workspace hierarchy, active tab selections, pane trees, terminal grid contents, and transient UI mode states [src/app/state.rs:1-27]().

### Data Hierarchy
* **Workspaces**: Managed as a vector (`Vec<Workspace>`) in `AppState`, each representing an isolated context with its own tabs and Git identity metadata [src/workspace.rs:1-50]().
* **Tabs**: Each `Workspace` contains multiple tab and pane mappings structured around tree-based layouts [src/workspace.rs:175-196]().
* **Panes**: Individual interactive areas (`PaneId`) whose process state and backing text buffers are stored in global registries [src/layout.rs:1-50]().
* **Terminals**: Mappings tracking cell grids, scrollback history, and working directories [src/terminal.rs:1-50]().
* **Theme Palette**: The `Palette` struct aggregates all UI color tokens, supporting runtime theme switching and overrides [src/app/state.rs:34-100]().

### Code Entity Mapping: State Hierarchy

Title: "AppState Data Model"

```mermaid
classDiagram
    class AppState {
        +Vec~Workspace~ workspaces
        +Mode mode
        +Palette palette
    }
    class Workspace {
        +String id
        +Vec~Tab~ tabs
    }
    class Tab {
        +PaneId root_pane
    }
    class Palette {
        +Color accent
        +Color panel_bg
        +Color text
    }
    AppState *-- Workspace
    Workspace *-- Tab
    AppState *-- Palette
```

Sources: [src/app/state.rs:1-100](), [src/workspace.rs:1-50]()

---

## Configuration and Hot-Reloading

`herdr` supports live configuration reloading (`config.toml`) without restarting the server daemon.

### Reload Mechanism Data Flow
1. **Trigger**: A user executes configuration reload commands via the CLI or triggers reload over the socket API [src/config.rs:12-18]().
2. **Disk Read**: `load_live_config` parses the TOML configuration from disk and validates syntax and constraints [src/config.rs:12-18]().
3. **Application Sync**: The `App` struct merges new settings, updates keybinding mappings, and updates state [src/config.rs:93-113]().
4. **Theme Synchronization**: Color scheme changes are immediately applied to the active `Palette` structure, forcing a redraw [src/app/state.rs:35-100]().

### Code Entity Mapping: Configuration Reload Flow

Title: "Configuration Hot-Reload Sequence"

```mermaid
sequenceDiagram
    participant User as "User / CLI"
    participant App as "App Struct"
    participant ConfigIO as "config::load_live_config"

    User->>App: "ReloadConfig Request"
    App->>ConfigIO: "load_live_config()"
    ConfigIO-->>App: "Result<Config, Error>"
    App->>App: "Update keybinds and Palette"
    App->>App: "render_dirty.request_generic()"
    App-->>User: "Success Response"
```

Sources: [src/config.rs:12-18](), [src/config.rs:93-113](), [src/app/state.rs:35-100]()

---

## Lifecycle Coordination

Beyond UI rendering, the `App` orchestrates background subsystem lifecycles:

* **Terminal Runtime Registry**: The `TerminalRuntimeRegistry` maps active PTY actors and Ghostty virtual terminal instances (`TerminalRuntime`) to panes [src/app/mod.rs:108](). When panes terminate, runtime cleanup is handled centrally [src/app/mod.rs:105-170]().
* **Git Status Polling**: Background tasks periodically refresh repository branch statuses and ahead/behind counts, throttling requests via `GIT_REMOTE_STATUS_REFRESH_INTERVAL` [src/app/mod.rs:40]().
* **Agent Tracking**: Pane output is scanned against detection heuristics, updating agent state labels and dispatching notification toasts or sounds when tasks complete or block [src/app/agents.rs:1-100]().

Sources: [src/app/mod.rs:40](), [src/app/mod.rs:105-170](), [src/app/agents.rs:1-100]()

---

# Page: Headless Server and Client Protocol

# Headless Server and Client Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/actions.rs](src/app/actions.rs)
- [src/app/api.rs](src/app/api.rs)
- [src/app/api/session.rs](src/app/api/session.rs)
- [src/app/runtime.rs](src/app/runtime.rs)
- [src/client/input.rs](src/client/input.rs)
- [src/client/input/windows_vti.rs](src/client/input/windows_vti.rs)
- [src/client/mod.rs](src/client/mod.rs)
- [src/events.rs](src/events.rs)
- [src/input/mod.rs](src/input/mod.rs)
- [src/input/model.rs](src/input/model.rs)
- [src/input/parse.rs](src/input/parse.rs)
- [src/persist.rs](src/persist.rs)
- [src/protocol/endpoint.rs](src/protocol/endpoint.rs)
- [src/protocol/mod.rs](src/protocol/mod.rs)
- [src/protocol/render_ansi.rs](src/protocol/render_ansi.rs)
- [src/protocol/surface_reuse.rs](src/protocol/surface_reuse.rs)
- [src/protocol/wire.rs](src/protocol/wire.rs)
- [src/raw_input.rs](src/raw_input.rs)
- [src/render_signal.rs](src/render_signal.rs)
- [src/server/client_shell.rs](src/server/client_shell.rs)
- [src/server/client_transport.rs](src/server/client_transport.rs)
- [src/server/headless.rs](src/server/headless.rs)
- [src/server/headless/client_views.rs](src/server/headless/client_views.rs)
- [src/server/headless/notifications.rs](src/server/headless/notifications.rs)
- [src/server/headless/render.rs](src/server/headless/render.rs)
- [src/server/headless/tests/mod.rs](src/server/headless/tests/mod.rs)
- [src/server/headless/tests/pane_move.rs](src/server/headless/tests/pane_move.rs)
- [src/server/headless/tests/surface_interest.rs](src/server/headless/tests/surface_interest.rs)
- [src/server/pane_input.rs](src/server/pane_input.rs)
- [src/server/render_scale_benchmark.rs](src/server/render_scale_benchmark.rs)
- [src/workspace.rs](src/workspace.rs)
- [src/workspace/tab.rs](src/workspace/tab.rs)
- [tests/fixtures/keyboard_protocol_corpus.tsv](tests/fixtures/keyboard_protocol_corpus.tsv)
- [tests/fixtures/macos_terminal_variants.tsv](tests/fixtures/macos_terminal_variants.tsv)

</details>



The `HeadlessServer` enables `herdr` to run as a persistent background process without a direct terminal attachment [src/server/headless.rs:1-16](). It manages virtual rendering, client connection lifecycles, and a specialized binary protocol for streaming terminal frames to thin clients.

## Purpose and Scope

This page documents the internal architecture of `HeadlessServer` (`src/server/headless.rs`), virtual rendering pipelines, client connection states (`src/server/clients.rs`), socket transport layers (`src/server/client_transport.rs`), and ANSI diff encoding. It covers how multiple concurrent thin clients attach, negotiate render encodings, and exchange control and render streams safely.

Sources: [src/server/headless.rs:1-16](), [src/client/mod.rs:1-14](), [src/server/client_transport.rs:1-6]()

---

## Headless Server Architecture and Event Loop

The headless server runs a specialized event loop driven by Tokio and an internal `LoopEvent` enum [src/server/headless.rs:8-13](). Unlike interactive TUI mode, `HeadlessServer` does not enter raw mode or read from `stdin` [src/server/headless.rs:4-6](). Instead, it listens on local sockets for API commands and thin-client socket connections [src/server/headless.rs:5-11]().

Diagram 1: Headless Server Event Loop & Code Entities
```mermaid
graph TD
    subgraph "HeadlessServerEventLoop"
        A["tokio::select!"] --> B["LoopEvent::Timer [src/server/headless.rs:135]"]
        A --> C["LoopEvent::Internal(AppEvent) [src/server/headless.rs:136]"]
        A --> D["LoopEvent::Api(Box<api::ApiRequestMessage>) [src/server/headless.rs:137]"]
        A --> E["LoopEvent::ServerEvent(ServerEvent) [src/server/headless.rs:138]"]
        
        B --> F["App::drain_internal_events [src/app/runtime.rs:181]"]
        C --> F
        D --> G["App::handle_api_request_message"]
        E --> H["HeadlessServer::handle_client_event"]
        
        F --> I["VirtualRatatuiBufferRender [src/server/headless.rs:9]"]
        G --> I
        H --> I
        
        I --> J["Virtual ratatui Buffer"]
        J --> K["Stream Frames to Clients [src/server/headless.rs:11]"]
    end
```
Sources: [src/server/headless.rs:1-16](), [src/server/headless.rs:134-140](), [src/app/runtime.rs:181-184]()

---

## Client Connection Management and Foreground Client Concept

The server manages multiple concurrent clients using `ClientConnection` instances [src/server/clients.rs:58-61](). Clients are categorized by their `ClientConnectionMode`:
- `ClientConnectionMode::ClientShell`: A client-owned shell frontend (`herdr` client UI).
- `ClientConnectionMode::TerminalPending`: Unauthenticated or pending connection state.
- `ClientConnectionMode::TerminalAttach`: A direct attachment to a specific PTY.
- `ClientConnectionMode::TerminalObserve`: A read-only attachment to a specific PTY.

### Foreground Client Concept
While multiple clients can attach, `HeadlessServer` tracks activity via timestamps to determine which client's terminal dimensions drive the virtual rendering engine. If the active client disconnects, the server falls back to alternate connected clients or default headless bounds.

Diagram 2: Client Connection and Foreground State Mapping
```mermaid
graph TD
    subgraph "ClientConnectionManagement"
        CC["ClientConnection [src/server/clients.rs:58]"] -- "mode" --> CCM["ClientConnectionMode [src/server/clients.rs:60]"]
        CCM --> CS["ClientShell"]
        CCM --> TA["TerminalAttach"]
        CCM --> TO["TerminalObserve"]

        CC -- "terminal_size" --> VR["ClientRenderState"]
        CC -- "last_activity" --> FC["ForegroundClientSelection"]
        
        FC -- "Determines active viewport size" --> VR
    end
```
Sources: [src/server/headless.rs:10-13](), [src/server/clients.rs:58-61]()

---

## Render Encoding: SemanticFrame vs TerminalAnsi

During connection handshakes, clients negotiate a `RenderEncoding`:
1. `RenderEncoding::SemanticFrame`: The server transmits structured `PaneSurfaceFrame` or client shell snapshots containing semantic cell symbols and attributes. The client performs local composition and layout.
2. `RenderEncoding::TerminalAnsi`: The server computes terminal diffs via `BlitEncoder` and transmits raw ANSI escape sequences wrapped in `TerminalFrame` [src/server/client_transport.rs:24-28]().

| Feature | Limit / Value | File Reference |
| :--- | :--- | :--- |
| **Max Frame Size** | 2 MB | [src/server/headless.rs:47]() |
| **Max Graphics Frame** | 32 MB | [src/server/headless.rs:97]() |
| **Interactive Render Budget** | 16 frames / 32ms | [src/server/headless.rs:170-171]() |
| **Protocol Generation** | 1 (Endpoints) | [src/protocol/endpoint.rs:21-22]() |

Sources: [src/server/headless.rs:47](), [src/server/headless.rs:97](), [src/server/headless.rs:170-171](), [src/protocol/endpoint.rs:21-22]()

---

## The BlitEncoder Diff Algorithm

For `TerminalAnsi` clients, `ClientRenderState::TerminalAnsi` owns a `BlitEncoder` which maintains a baseline of the last sent frame (`last_frame`).

When a new frame is generated, `BlitEncoder::encode` performs a cell-by-cell comparison to produce a minimal patch of ANSI sequences, wrapped in synchronized output escape sequences (`CSI ? 2026 h/l`) to prevent intermediate cursor flicker.

Diagram 3: BlitEncoder Diff Pipeline
```mermaid
graph LR
    subgraph "BlitEncoderPipeline"
        FD["FrameData"] --> BE["BlitEncoder::encode"]
        BE --> LF["last_frame"]
        BE --> CH["CellByCellDiffCheck"]
        CH --> AN["AnsiEscapeSequences"]
        AN --> SO["SynchronizedOutputCSI2026hl"]
        SO --> EB["EncodedBlit"]
    end
```
Sources: [src/server/headless.rs:1-16]()

---

## Client Transport: Render and Control Lanes

Client input is encapsulated in client protocol messages handled by `HeadlessServer`. The server processes client events through dedicated channels, translating them into semantic input events [src/server/headless.rs:12-13]().

### Transport Reliability and `ClientWriter`
Reliable control messages (such as server shutdown notifications and clipboard writes) are queued via `ClientControlWriter`, while render frames use bounded `ClientRenderWriter` buffers managed by `ClientWriter` so slow clients cannot build unbounded lag queues [src/server/client_transport.rs:121-127]().

Sources: [src/server/headless.rs:10-13](), [src/server/client_transport.rs:121-127]()

---

# Page: PTY and Terminal Runtime

# PTY and Terminal Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/api/agents.rs](src/app/api/agents.rs)
- [src/pane.rs](src/pane.rs)
- [src/pane/terminal.rs](src/pane/terminal.rs)
- [src/platform/macos/input.rs](src/platform/macos/input.rs)
- [src/platform/macos/input_tests.rs](src/platform/macos/input_tests.rs)
- [src/pty/actor.rs](src/pty/actor.rs)
- [src/pty/actor/unix.rs](src/pty/actor/unix.rs)
- [src/pty/backend.rs](src/pty/backend.rs)
- [src/pty/fd.rs](src/pty/fd.rs)
- [src/pty/mod.rs](src/pty/mod.rs)
- [src/server/client_accept.rs](src/server/client_accept.rs)
- [src/server/render_stream.rs](src/server/render_stream.rs)
- [src/terminal/runtime.rs](src/terminal/runtime.rs)
- [src/ui/panes.rs](src/ui/panes.rs)

</details>



The PTY and Terminal Runtime subsystem manages pseudo-terminal (PTY) lifecycles, child process spawning (shells, applications, and agents), and asynchronous I/O between PTY master file descriptors and the terminal emulation layers. This layer abstracts platform-specific PTY management (Unix file descriptors vs. Windows ConPTY), integrates with the Ghostty VT emulation engine, and exposes interfaces (`PaneTerminal` and `TerminalRuntime`) for higher-level UI and server components.

Sources: `[src/terminal/runtime.rs:17-18]`, `[src/pane.rs:1-205]`, `[src/pane/terminal.rs:188-206]`, `[src/pty/actor/unix.rs:66-102]()`

---

## Runtime Architecture

Herdr employs a layered architecture to isolate terminal emulation from OS process and I/O concerns:

- **`TerminalRuntime`**: The public-facing runtime abstraction wrapping pane logic to provide lifecycle control, input/output routing, and process handoffs (`[src/terminal/runtime.rs:17-22]`).
- **`PaneRuntime`**: The core pane-owned manager coordinating PTY process spawning, environment variables, and asynchronous I/O actors (`[src/terminal/runtime.rs:86-115]()`).
- **`PaneTerminal`**: A trait implemented by `GhosttyPaneTerminal` that encapsulates terminal grid state, byte stream processing, and OSC metadata extraction (`[src/pane/terminal.rs:188-196]()`).
- **`PtyIoActor` / `PtyIoActorHandle`**: A dedicated background actor managing non-blocking reads and writes on the PTY file descriptor, input submission queues, window resizes, and graceful shutdowns (`[src/pty/actor/unix.rs:66-102]`, `[src/pty/actor.rs:78-84]()`).

### System Entity to Code Entity Mapping

```mermaid
graph TB
    subgraph "TerminalInterfaceLayer"
        TR["TerminalRuntime src/terminal/runtime.rs"] --> PR["PaneRuntime src/pane.rs"]
    end
    subgraph "PaneManagementLayer"
        PR --> PT["PaneTerminal src/pane/terminal.rs"]
        PR --> PTA["PtyIoActorHandle src/pty/actor/unix.rs"]
    end
    subgraph "TerminalEmulationLayer"
        PT --> GPT["GhosttyPaneTerminal src/pane/terminal.rs"]
        GPT --> GPC["GhosttyPaneCore src/pane/terminal.rs"]
        GPC --> LG["libghostty-vt FFI"]
    end
    subgraph "PtyIoActorLayer"
        PTA --> PYA["PtyIoActor src/pty/actor/unix.rs"]
        PYA --> FD["OwnedFd src/pty/fd.rs"]
    end
```
*Figure 1: Architectural mapping between natural language subsystems and concrete Rust code entities.*

Sources: `[src/terminal/runtime.rs:17-115]`, `[src/pane.rs:1-205]`, `[src/pane/terminal.rs:188-206]`, `[src/pty/actor/unix.rs:66-102]`, `[src/pty/fd.rs:53-104]()`

---

## Spawning and Environment Setup

When spawning a new terminal session or command, Herdr configures environment variables to ensure robust terminal behavior and isolate subprocesses from host terminal emulators.

- **`TerminalRuntime::spawn`**: Initializes a PTY pair via `portable_pty`, sets up dimensions, and spawns the configured shell or command (`[src/terminal/runtime.rs:86-115]()`).
- **`apply_pane_terminal_env`**: Overrides environment variables such as `TERM` (set to `herdr`, matching `crate::ghostty::TERM`), `COLORTERM` (set to `truecolor`), `TERM_PROGRAM` (set to `herdr`), and strips conflicting host terminal environment variables like `ITERM_SESSION_ID`, `WEZTERM_PANE`, `KITTY_WINDOW_ID`, `TMUX`, and `ZELLIJ` (`[src/pane.rs:100-136]()`).
- **`apply_pane_launch_env`**: Injects identity variables (`HERDR_WORKSPACE_ID`, `HERDR_TAB_ID`, `HERDR_PANE_ID`) and removes inherited agent variables (`CODEX_THREAD_ID`, `CLAUDE_CODE_SESSION_ID`) unless explicitly overridden (`[src/pane.rs:184-205]()`).

### Key Spawning Methods

| Method | Description | Source File |
|---|---|---|
| `TerminalRuntime::spawn` | Spawns PTY with shell and standard environment | `[src/terminal/runtime.rs:86-115]()` |
| `TerminalRuntime::spawn_shell_command` | Spawns PTY with an explicit shell command string | `[src/terminal/runtime.rs:154-185]()` |
| `TerminalRuntime::spawn_argv_command` | Spawns PTY with an argument vector and agent detection policy | `[src/terminal/runtime.rs:189-210]()` |
| `apply_pane_terminal_env` | Sanitizes `TERM` and removes host multiplexer variables | `[src/pane.rs:100-136]()` |
| `apply_pane_launch_env` | Injects pane identifiers and cleans agent session env | `[src/pane.rs:184-205]()` |

Sources: `[src/terminal/runtime.rs:86-210]`, `[src/pane.rs:100-205]`

---

## PTY I/O Actor and Polling

The PTY I/O subsystem uses `PtyIoActor` and `PtyIoActorHandle` to decouple synchronous or blocking OS file descriptor operations from asynchronous Rust event loops.

### Polling and Wake Mechanism
- On Unix, `poll_pty_and_wake` uses `libc::poll` to monitor both the PTY master file descriptor (`libc::POLLIN`, `libc::POLLOUT`) and a `WakePipe` (`[src/pty/fd.rs:137-217]()`).
- The `WakeWriter` struct allows worker threads and API handlers to wake the I/O actor immediately when user input or control commands are queued (`[src/pty/fd.rs:53-77]()`).
- Window resizes invoke `resize_pty_fd`, which issues a `TIOCSWINSZ` `ioctl` call with the new row, column, and pixel dimensions (`[src/pty/fd.rs:220-241]()`).

### Input Validation and Canonical Line Discipline
- On macOS and Unix, `PtyInputGuard` and `validate_pty_submission` inspect the terminal's `termios` attributes before writing user input (`[src/platform/macos/input.rs:8-58]()`).
- If the PTY is in canonical mode (`ICANON`), the validator computes line lengths against `_PC_MAX_CANON` capacity limits to prevent API submissions from overflowing the kernel line discipline buffer (`[src/platform/macos/input.rs:41-58]()`).

### PTY I/O Data Flow and Entity Mapping

```mermaid
sequenceDiagram
    participant API as "AppState src/app/api/agents.rs"
    participant PTA as "PtyIoActorHandle src/pty/actor/unix.rs"
    participant WAKE as "WakeWriter src/pty/fd.rs"
    participant ACTOR as "PtyIoActor src/pty/actor/unix.rs"
    participant PTY as "OwnedFd src/pty/fd.rs"
    participant TERM as "GhosttyPaneTerminal src/pane/terminal.rs"

    API->>PTA: "try_write_user_input(bytes)"
    PTA->>WAKE: "WakeWriter::wake()"
    WAKE->>ACTOR: "poll() unblocks wake_ready"
    ACTOR->>PTY: "write(bytes)"
    PTY->>ACTOR: "data available pty_read_ready"
    ACTOR->>PTY: "read(bytes)"
    ACTOR->>TERM: "process_pty_bytes(bytes)"
    TERM-->>ACTOR: "ProcessBytesResult"
    ACTOR->>PTY: "write terminal responses"
```
*Figure 2: Sequence of asynchronous PTY reads, writes, and wake notifications mapped to code symbols.*

Sources: `[src/pty/actor/unix.rs:114-200]`, `[src/pty/fd.rs:53-217]`, `[src/pane/terminal.rs:165-174]`, `[src/app/api/agents.rs:21-33]()`

---

## PaneTerminal and Ghostty VT Engine Integration

`GhosttyPaneTerminal` implements the `PaneTerminal` trait, serving as the bridge between raw byte streams and ratatui rendering structures.

- **`GhosttyPaneCore`**: A mutex-protected inner struct containing the Ghostty `Terminal` instance, synchronization epochs, render state, and keyboard trackers (`[src/pane/terminal.rs:188-206]()`).
- **`process_pty_bytes`**: Parses incoming PTY byte streams, updating the terminal grid and returning a `ProcessBytesResult` containing render flags, bell counts, clipboard writes, reported CWD paths, and terminal responses (`[src/pane/terminal.rs:165-174]()`).
- **`InputState`**: Tracks alternate screen mode, application cursor keys, bracketed paste, focus reporting, and mouse protocol encodings (`[src/pane/terminal.rs:134-147]()`).

Sources: `[src/pane/terminal.rs:27-210]`

---

## Kitty Graphics Protocol and Resource Management

Herdr supports inline image rendering through the Kitty graphics protocol, integrated directly into the Ghostty emulation pipeline.

- `GhosttyPaneCore` manages graphic placement records and cached surface memory (`[src/pane/terminal.rs:188-206]()`).
- Incoming graphics control sequences parsed from the PTY stream are validated and mapped to pane coordinates, supporting clipping, streaming updates, and retained surfaces.

Sources: `[src/pane/terminal.rs:188-206]()`

---

# Page: Layout Engine

# Layout Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/agents.rs](src/app/agents.rs)
- [src/app/api/layouts.rs](src/app/api/layouts.rs)
- [src/app/api/panes.rs](src/app/api/panes.rs)
- [src/app/api/plugins/panes.rs](src/app/api/plugins/panes.rs)
- [src/app/api/tabs.rs](src/app/api/tabs.rs)
- [src/app/api/workspaces.rs](src/app/api/workspaces.rs)
- [src/app/creation.rs](src/app/creation.rs)
- [src/app/custom_commands.rs](src/app/custom_commands.rs)
- [src/app/popup.rs](src/app/popup.rs)
- [src/layout.rs](src/layout.rs)

</details>



The Layout Engine manages the spatial organization of terminal panes within a workspace tab using a Binary Space Partitioning (BSP) tree. It provides the mathematical and structural foundation for tiling, resizing, and navigating between panes, operating alongside the UI rendering pipeline (`src/ui/tab_surface.rs`) and the API layer (`src/app/api/layouts.rs`).

---

## Purpose and Scope

The layout engine isolates spatial calculations from terminal process execution and text rendering. Implemented primarily in `src/layout.rs`, it defines:
* The recursive `Node` tree and `TileLayout` structures [src/layout.rs:73-92]().
* Global pane identification via `PaneId` [src/layout.rs:10-30]().
* Geometry computation mapping tree structures to ratatui `Rect` boundaries (`PaneInfo`) [src/layout.rs:34-46]().
* Split, resize, insert, and close operations.

Sources: [src/layout.rs:10-92]()

---

## Core Data Structures

The layout state is represented by a set of core types that define identity, tree hierarchy, and geometric metadata.

| Struct / Enum | Role |
| :--- | :--- |
| `PaneId` | Globally unique atomic `u32` identifier for a pane across all workspaces [src/layout.rs:10-14](). |
| `Node` | Recursive enum representing either a leaf pane (`Pane(PaneId)`) or an internal split (`Split`) [src/layout.rs:73-81](). |
| `TileLayout` | Container for the BSP tree root, current focus `PaneId`, and `prev_focus` history [src/layout.rs:84-92](). |
| `PaneInfo` | Snapshot of a pane's outer rect, inner content rect, scrollbar rect, and borders [src/layout.rs:34-46](). |
| `SplitBorder` | Metadata for split boundary dividers used in mouse drag resizing [src/layout.rs:49-61](). |

### Layout Tree Mapping

```mermaid
graph TD
    subgraph "CodeEntitySpace"
    TileLayout["TileLayout"] --> Root["Node::Split"]
    Root --> Left["Node::Split"]
    Root --> Right["Node::Pane (PaneId=3)"]
    Left --> L1["Node::Pane (PaneId=1)"]
    Left --> L2["Node::Pane (PaneId=2)"]
    end

    subgraph "GeometrySpace"
    G["Available Rect Area"]
    G1["Pane 1 Rect"]
    G2["Pane 2 Rect"]
    G3["Pane 3 Rect"]
    end

    Root -- "ratio=0.5, Direction::Horizontal" --> Left
    Root -- "ratio=0.5, Direction::Horizontal" --> Right
    Left -- "ratio=0.3, Direction::Vertical" --> L1
    Left -- "ratio=0.7, Direction::Vertical" --> L2
```
Sources: [src/layout.rs:10-92]()

---

## Geometry Computation

The rendering pipeline converts the abstract BSP tree into concrete coordinate rectangles via `TileLayout::panes(area: Rect)` [src/layout.rs:126-130](). 

### Rect Calculation
`TileLayout::panes` invokes `collect_panes` to recursively traverse the tree:
1. **Leaf Node (`Node::Pane`)**: Assigns the current `Rect` to the target `PaneId`.
2. **Split Node (`Node::Split`)**:
   * Computes split coordinates based on the `ratio` and available `area` (width for `Direction::Horizontal`, height for `Direction::Vertical`).
   * Divides the `Rect` into two child sub-rects.
   * Recursively evaluates `first` and `second` child nodes.

### Bounding and Chrome Rects
For each evaluated pane, `PaneInfo` calculates:
* **`rect`**: Outer bounding rect including borders [src/layout.rs:37]().
* **`inner_rect`**: Inner content rect excluding borders [src/layout.rs:39]().
* **`scrollbar_rect`**: Visible scrollbar lane when scrollback is active [src/layout.rs:40-42]().

Sources: [src/layout.rs:34-46](), [src/layout.rs:126-130]()

---

## Layout Operations and Tree Edits

Tree transformations mutate the BSP topology without breaking existing terminal PTY bindings.

### Splitting (`split_pane`)
When a pane is split, `TileLayout::split_pane` finds the target `PaneId` node, replaces it with a `Node::Split` containing the original pane as `first` and a newly allocated `PaneId` as `second` [src/layout.rs:182-192](). In production, this operation is invoked through `App::handle_pane_split` [src/app/api/panes.rs:34-108]() and `Workspace::split_pane`.

### Resizing (`resize_focused`)
Splits store a floating-point `ratio` (`f32`) [src/layout.rs:75-80](). 
* **Manual Resize**: Adjusts the ratio of the nearest split boundary along a `NavDirection`.
* **Mouse Resize**: `TileLayout::splits(area)` returns `SplitBorder` entries [src/layout.rs:156-160]() containing the path and screen position of dividers [src/layout.rs:49-61](). Dragging updates the target split ratio.

### Swapping and Inserting (`insert_pane_near`)
* **`insert_pane_near`**: Inserts an existing `PaneId` next to a target node at a specified ratio and direction without allocating a new runtime process [src/layout.rs:197-207]().
* **Swapping**: Exchanges two pane locations in the tree structure while keeping parent split boundaries intact.

Sources: [src/layout.rs:49-61](), [src/layout.rs:75-80](), [src/layout.rs:156-160](), [src/layout.rs:182-207](), [src/app/api/panes.rs:34-108]()

---

## Zoom Mode

Zoom mode allows a single pane to temporarily occupy the full viewport area of a tab without altering the underlying BSP tree hierarchy.

* **Activation**: When `Tab.zoomed` is set to `true`, tab surface rendering bypasses `TileLayout::panes` and renders only the focused pane across the complete available tab rect.
* **State Preservation**: The BSP tree topology remains fully intact underneath, enabling instant restoration of the tiling layout when zoom mode is toggled off.

Sources: [src/app/api/plugins/panes.rs:163-172]()

---

## Implementation Data Flow

The following sequence illustrates the propagation of a split request from the API layer down into the layout engine.

```mermaid
sequenceDiagram
    participant AppAPI as "App::handle_pane_split"
    participant WorkspaceWS as "Workspace::split_pane"
    participant LayoutEngine as "TileLayout::split_pane"

    AppAPI->>WorkspaceWS: "ws.split_pane(...)" [src/app/api/panes.rs:81-107]()
    WorkspaceWS->>LayoutEngine: "split_pane(target, direction, ratio)" [src/layout.rs:182-192]()
    LayoutEngine->>LayoutEngine: "PaneId::alloc()" [src/layout.rs:189]()
    LayoutEngine->>LayoutEngine: "split_node(target, direction, new_id, ratio)" [src/layout.rs:190]()
    LayoutEngine-->>WorkspaceWS: "Some(new_pane_id)"
    WorkspaceWS-->>AppAPI: "Ok(result)"
```
Sources: [src/app/api/panes.rs:34-108](), [src/layout.rs:182-192]()

---

## Layout Serialization and Templates

Layout hierarchies can be exported and re-applied programmatically via the layout API module (`src/app/api/layouts.rs`).

* **Export**: `handle_layout_export` converts a `TileLayout` tree into a serializable `LayoutDescription` schema composed of `LayoutNode` splits and `LayoutPane` leaves [src/app/api/layouts.rs:19-32]().
* **Apply**: `handle_layout_apply` validates incoming layout trees [src/app/api/layouts.rs:68-70](), initializes a tab container [src/app/api/layouts.rs:112-139](), and recursively reconstructs the BSP tree matching the template specification [src/app/api/layouts.rs:154-159]().

Sources: [src/app/api/layouts.rs:19-159]()

---

# Page: Session Persistence and Handoff

# Session Persistence and Handoff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/session.rs](src/app/session.rs)
- [src/persist/io.rs](src/persist/io.rs)
- [src/persist/restore.rs](src/persist/restore.rs)
- [src/persist/snapshot.rs](src/persist/snapshot.rs)
- [src/platform/linux/shutdown.rs](src/platform/linux/shutdown.rs)
- [src/platform/macos/launchd_spawn.rs](src/platform/macos/launchd_spawn.rs)
- [src/platform/macos/shutdown.rs](src/platform/macos/shutdown.rs)
- [src/server/handoff.rs](src/server/handoff.rs)
- [src/server/headless/bootstrap.rs](src/server/headless/bootstrap.rs)
- [src/server/headless/lifecycle.rs](src/server/headless/lifecycle.rs)
- [tests/cli/harness.rs](tests/cli/harness.rs)
- [tests/live_handoff.rs](tests/live_handoff.rs)

</details>



This page covers how `herdr` maintains session state across client detachments, full server restarts, and zero-downtime updates. It details the file formats (`session.json`, `session-history.json`), snapshot rehydration and ID remapping logic, and live process transfer using Unix domain socket file descriptor passing (`SCM_RIGHTS`).

---

## 1. Session Snapshot Files and Storage

`herdr` persists structural and visual state to disk to enable recovery after process termination and server restarts. The persistence layer manages two primary state files stored in a session-specific data directory (`[src/persist/io.rs:11-17]()`):

- **`session.json`**: Stores the hierarchical session structure including workspaces, tabs, BSP tree layout of panes, shell launch parameters (e.g., `cwd`, command line arguments), and associated metadata such as agent sessions (`[src/persist/snapshot.rs:16-115]()`).
- **`session-history.json`**: Stores recent ANSI terminal screen history for panes to enable pane history replay on restoration (`[src/persist/snapshot.rs:32-39]()`).

The root serialization container is defined by the `SessionSnapshot` struct, which contains a vector of `WorkspaceSnapshot` instances, an active workspace index, selected tab index, and sidebar UI state (`[src/persist/snapshot.rs:16-29]()`).

### SessionSnapshot Data Structure

Title: SessionSnapshot Data Structure

```mermaid
classDiagram
    class SessionSnapshot {
        +u32 version
        +Vec~WorkspaceSnapshot~ workspaces
        +Option~usize~ active
        +usize selected
        +Option~u16~ sidebar_width
        +Option~f32~ sidebar_section_split
        +HashSet~String~ collapsed_space_keys
    }
    class WorkspaceSnapshot {
        +Option~String~ id
        +Option~String~ custom_name
        +PathBuf identity_cwd
        +Option~WorktreeSpaceMembership~ worktree_space
        +HashMap~u32, usize~ public_pane_numbers
        +usize next_public_pane_number
        +Vec~usize~ public_tab_numbers
        +usize next_public_tab_number
        +Vec~TabSnapshot~ tabs
        +usize active_tab
    }
    class TabSnapshot {
        +Option~String~ custom_name
        +LayoutSnapshot layout
        +HashMap~u32, PaneSnapshot~ panes
        +bool zoomed
        +Option~u32~ focused
        +Option~u32~ root_pane
    }
    class LayoutSnapshot {
        <<enum>>
        Pane(u32)
        Split {
            DirectionSnapshot direction
            f32 ratio
            Box~LayoutSnapshot~ first
            Box~LayoutSnapshot~ second
        }
    }
    class PaneSnapshot {
        +PathBuf cwd
        +Option~String~ label
        +Option~String~ agent_name
        +Option~String~ managed_agent_kind
        +Option~PaneAgentSessionSnapshot~ agent_session
        +Option~PaneAgentResumeSnapshot~ agent_resume
        +Option~Vec~String~~ launch_argv
    }
    class PaneAgentSessionSnapshot {
        +String source
        +String agent
        +AgentSessionRefKind kind
        +String value
    }

    SessionSnapshot --> WorkspaceSnapshot : "contains"
    WorkspaceSnapshot --> TabSnapshot : "contains"
    TabSnapshot --> LayoutSnapshot : "layout"
    TabSnapshot --> PaneSnapshot : "contains"
    LayoutSnapshot ..> PaneSnapshot : "references by PaneId"
```

Sources: `[src/persist/snapshot.rs:16-142]()`

---

## 2. Restoration and Snapshot Rehydration

Upon starting without a live handoff, the `HeadlessServer` restores session state from on-disk snapshots. This involves rehydrating the workspace, tab, and pane tree, spawning terminal runtimes, and remapping pane IDs.

### Restoration Flow Overview

Title: Restoration Flow Overview

```mermaid
sequenceDiagram
    participant Server as "HeadlessServer"
    participant Persist as "persist::restore"
    participant Terminal as "TerminalRuntime"
    participant Pane as "PaneRuntime"

    Server->>Persist: load session.json & session-history.json
    Persist->>Persist: migrated_public_pane_numbers_by_old_raw()
    Persist->>Persist: handoff_pane_aliases(), collect_snapshot_pane_ids()
    loop For Each Pane in Snapshot
        Persist->>Terminal: TerminalRuntime::spawn(...)
        Terminal->>Pane: PaneRuntime::spawn(...)
        Note over Pane: Spawns new shell or resumes agent session
    end
    Persist-->>Server: Session & Runtime state restored
```

Sources: `[src/persist/restore.rs:65-186]()`

### Key Functions and Steps

- The restoration entry point is the `restore` function in `src/persist/restore.rs`, which loads and migrates the snapshot data (`[src/persist/restore.rs:65-186]()`).
- **ID remapping:** Since raw pane IDs in snapshots may conflict with new runtime-generated IDs, `handoff_pane_aliases` builds a bijection between snapshot pane IDs and new runtime pane IDs by traversing the layout tree (`[src/persist/restore.rs:121-138]()`).
- **Public IDs reservation:** `migrated_public_pane_numbers_by_old_raw` ensures that external numeric pane IDs remain stable and do not conflict after restore (`[src/persist/restore.rs:157-175]()`).
- **Spawning runtimes:** For each pane, a new `TerminalRuntime` is spawned (which internally spawns a `PaneRuntime`), initializing a shell PTY or resuming an AI agent session (`[src/persist/restore.rs:100-160]()`).
- **History replay:** If enabled, saved ANSI stream history from `session-history.json` is injected into the terminal upon start to restore scrollback content (`[src/persist/restore.rs:121-124]()`).

Sources: `[src/persist/restore.rs:65-186]()`

---

## 3. Live Handoff and PTY File Descriptor Passing

A more advanced persistence mode is **live handoff**, enabling zero-downtime server upgrades wherein a running `herdr` server transfers all active PTYs and session state to a new server process without killing child shells or breaking clients.

### Goals of Live Handoff

- Transfer *live* PTY master file descriptors of all panes to the new server.
- Pass along all session snapshot metadata in a handshake manifest.
- Allow the new server to import running processes, rebind terminals, and resume serving client connections seamlessly.
- Avoid losing terminal/input state or agent sessions.

Sources: `[src/server/handoff.rs:1-34]`, `[src/server/headless/lifecycle.rs:23-102]()`

### The Handoff Protocol Details

Live handoff is implemented on Unix using **Unix domain sockets with `SCM_RIGHTS`** to pass open file descriptors over the socket connection (`[src/server/handoff.rs:1-34]()`). The main stages are:

| Phase | Description |
|-------|-------------|
| **1. Preparation** | Old server serializes a `HandoffManifest` including the current `SessionSnapshot`, runtime states of all panes (`HandoffRuntimeState`), and optional API window title (`[src/server/handoff.rs:37-54]()`) |
| **2. Listener** | Old server binds a temporary Unix socket and waits for the handoff import child process connection (`[src/server/handoff.rs:64-66]`, `[src/server/handoff.rs:138-144]()`) |
| **3. Spawn Importer** | The new `herdr` server process is spawned with `--handoff-import`, which connects to the temporary socket and reads the manifest (`[src/server/handoff.rs:69-112]()`) |
| **4. Authentication** | A token string is exchanged to authenticate the import session (`[src/server/handoff.rs:151-177]()`) |
| **5. FD Passing** | The old server duplicates PTY master file descriptors, sending them in batches using `SCM_RIGHTS` ancillary messages (`[src/server/handoff.rs:25-29]`, `[src/server/handoff.rs:179-190]()`) |
| **6. Confirmation** | The new server acknowledges receipt, imports terminal runtimes, and takes full ownership of live processes (`[src/server/headless/bootstrap.rs:138-189]()`) |

Sources: `[src/server/handoff.rs:25-190]`, `[src/server/headless/bootstrap.rs:138-189]()`

### `HandoffManifest` Struct

The manifest provides a self-contained snapshot for the import process (`[src/server/handoff.rs:37-54]()`):

```rust
pub(crate) struct HandoffManifest {
    pub version: u32,
    pub source_version: String,
    pub source_protocol: u32,
    pub expected_version: Option<String>,
    pub expected_protocol: Option<u32>,
    pub snapshot: crate::persist::SessionSnapshot,
    pub panes: Vec<crate::handoff_runtime::HandoffRuntimeState>,
    #[serde(default)]
    pub api_window_title: Option<String>,
    #[serde(default)]
    pub host_shutdown_intent: Option<crate::platform::HostShutdownIntent>,
}
```

Sources: `[src/server/handoff.rs:37-54]()`

### Live Handoff Sequence Diagram

Title: Live Handoff Sequence Diagram

```mermaid
graph TD
    OldServer["HeadlessServer"]
    Listener["UnixListener"]
    SocketStream["UnixStream"]
    ImportChild["run_handoff_import_server"]
    NewServer["App::new_from_handoff"]

    OldServer -->|1. spawn_handoff_import| Listener
    OldServer -->|2. send_fds| SocketStream
    Listener -->|3. accept_and_validate_on| SocketStream
    SocketStream -->|4. receive manifest & fds| ImportChild
    ImportChild -->|5. instantiate runtimes| NewServer
    NewServer -->|6. report_restored| OldServer
```

Sources: `[src/server/handoff.rs:37-190]`, `[src/server/headless/lifecycle.rs:23-179]`, `[src/server/headless/bootstrap.rs:138-189]()`

---

## 4. Session Persistence Implementation Summary

- **Periodic and Triggered Saves:** The `App` struct triggers session persistence on a debounce timer (`SESSION_SAVE_DEBOUNCE`) and on specific checkpoints like pane exit or shutdown (`[src/app/session.rs:13-130]()`).
- **Atomic File Writing:** Background saving writes to temporary `.tmp` files and swaps them atomically via `save_json_to_path` (`[src/persist/io.rs:49-67]()`).
- **Data Directory Resolution:** Session snapshot paths are derived from a session-specific data directory based on `HERDR_SESSION` (`[src/persist/io.rs:11-17]()`).

Sources: `[src/persist/io.rs:11-67]`, `[src/app/session.rs:13-130]()`

---

## 5. Summary Architecture Diagram

Title: Summary Architecture Diagram Connecting Natural Language and Code Entities

```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        SP["Session Persistence & Saving"]
        SR["Snapshot Restore & Rehydration"]
        LH["Live Handoff via SCM_RIGHTS"]
    end

    subgraph CodeSpace["Code Entity Space"]
        Snapshot["SessionSnapshot (src/persist/snapshot.rs)"]
        SessionWriter["SessionWriter.save() (src/app/session.rs)"]
        IO["persist::io::save_to_path() (src/persist/io.rs)"]
        RestoreFn["persist::restore::restore() (src/persist/restore.rs)"]
        TerminalRuntime["TerminalRuntime::spawn() (src/terminal/runtime.rs)"]
        IDMapping["handoff_pane_aliases() (src/persist/restore.rs)"]
        HandoffManifest["server::handoff::HandoffManifest (src/server/handoff.rs)"]
        OldServer["HeadlessServer::perform_live_handoff() (src/server/headless/lifecycle.rs)"]
        NewServer["run_handoff_import_server() (src/server/headless/bootstrap.rs)"]
        Socket["UnixStream w/ SCM_RIGHTS (src/ipc.rs)"]
    end

    SP --> Snapshot
    SP --> SessionWriter
    SessionWriter --> IO

    SR --> RestoreFn
    RestoreFn --> TerminalRuntime
    RestoreFn --> IDMapping

    LH --> HandoffManifest
    LH --> OldServer
    OldServer --> Socket
    Socket --> NewServer
```

Sources: `[src/persist/snapshot.rs:16-29]`, `[src/persist/io.rs:44-67]`, `[src/persist/restore.rs:65-186]`, `[src/server/handoff.rs:37-54]`, `[src/server/headless/lifecycle.rs:23-179]`, `[src/server/headless/bootstrap.rs:138-189]()`

---

# Page: Terminal Emulation

# Terminal Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ghostty-vt/src/lib.rs](crates/ghostty-vt/src/lib.rs)
- [crates/ghostty-vt/src/test_allocations.rs](crates/ghostty-vt/src/test_allocations.rs)
- [src/pane.rs](src/pane.rs)
- [src/pane/osc.rs](src/pane/osc.rs)
- [src/pane/terminal.rs](src/pane/terminal.rs)
- [src/pane/terminal/migration_tests.rs](src/pane/terminal/migration_tests.rs)
- [src/protocol/surface_scroll.rs](src/protocol/surface_scroll.rs)
- [src/server/render_stream.rs](src/server/render_stream.rs)
- [src/terminal/runtime.rs](src/terminal/runtime.rs)
- [src/ui/panes.rs](src/ui/panes.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of `herdr`'s terminal emulation stack, centered around the Zig-based **Ghostty VT engine** (`libghostty-vt`) [crates/ghostty-vt/src/lib.rs:33-40](). It covers ANSI/VT parsing, OSC metadata extraction, Kitty graphics integration, and input encoding. 

As a parent page, this document outlines system architecture and cross-subsystem relationships. Detailed implementation specifics are delegated to dedicated child pages:
- [Ghostty VT Engine Integration](#3.1)
- [OSC Sequences and Terminal Metadata](#3.2)
- [Kitty Graphics Protocol](#3.3)
- [Input Encoding and Keyboard Protocol](#3.4)

Sources: [crates/ghostty-vt/src/lib.rs:33-40]()

---

## Overview of the Terminal Emulation Stack

At the core, `herdr` delegates terminal state management and ANSI parsing to the Ghostty VT engine [crates/ghostty-vt/src/lib.rs:33-40](). This engine maintains the onscreen grid, scrollback buffer, cursor state, and other terminal functionalities in a performant Zig library accessed through Rust FFI bindings.

Above this core emulation, `herdr` implements several layers managing:

- **OSC sequences and terminal metadata extraction**, such as current working directory, window titles, color changes, and hyperlinks [src/pane/osc.rs:1-25]().
- **Kitty graphics protocol support**, virtualizing image IDs and placements locally before projecting images via the outer terminal.
- **Input encoding and keyboard protocols**, translating user inputs (including mouse and advanced key events) into the correct escape sequences for the remote PTY subsystem [crates/ghostty-vt/src/lib.rs:153-200]().

Together, these layers produce a resilient, multiplexed terminal environment facilitating session persistence, agent detection, and high-fidelity rendering.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        PTY["PTY Output Stream"] --> VT["VT Emulation Engine"]
        VT --> Render["Grid & Render State"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        PtyIoActor["src/pty/actor.rs:PtyIoActor"] --> GhosttyPaneTerminal["src/pane/terminal.rs:GhosttyPaneTerminal"]
        GhosttyPaneTerminal --> GhosttyTerminal["crates/ghostty-vt/src/lib.rs:GhosttyTerminal"]
        GhosttyTerminal --> GhosttyRenderState["crates/ghostty-vt/src/lib.rs:GhosttyRenderState"]
    end

    classDef code font-family:monospace,font-weight:bold
```
*Figure 1: Bridging natural language terminal concepts to `PtyIoActor`, `GhosttyPaneTerminal`, and `GhosttyTerminal` code entities.*

Sources: [crates/ghostty-vt/src/lib.rs:33-40](), [src/pane/osc.rs:1-25]()

---

## Ghostty VT Engine Integration

The Ghostty VT engine (`libghostty-vt`) serves as the core parsing and state-keeping component for all terminal panes [crates/ghostty-vt/src/lib.rs:33-40](). Accessed via FFI bindings, Rust components interact with `GhosttyTerminal` through synchronized wrappers like `GhosttyPaneTerminal` [src/pane/terminal.rs:188-196]().

The engine handles escape sequence interpretation, maintains screen buffers (including alternate screens), and exposes render dirty flags via `GhosttyRenderState` [src/pane/terminal.rs:205]().

For detailed technical notes on libghostty-vt bindings, grid access mechanisms, and build orchestration via `build.rs` and Zig, see [Ghostty VT Engine Integration](#3.1).

Sources: [crates/ghostty-vt/src/lib.rs:33-40](), [src/pane/terminal.rs:188-206]()

---

## OSC Sequences and Terminal Metadata

Operating System Command (OSC) sequences provide metadata channels embedded directly within the PTY byte stream [src/pane/osc.rs:1-25](). `herdr` processes these to extract session attributes, including:

- Window and pane titles (OSC 0/2)
- Current Working Directory reporting (OSC 7 and OSC 9;9) [src/pane/osc.rs:1-15]()
- Terminal hyperlinks (OSC 8)
- Dynamic color palette configurations and queries (OSC 10/11/12) [src/pane/osc.rs:10-25]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        OSCStream["OSC Sequence Stream"] --> Tracker["Color & Metadata Trackers"]
        Tracker --> StateUpdate["State Propagation"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        RawBytes["Bytes Slice"] --> DefaultColorOscTracker["src/pane/osc.rs:DefaultColorOscTracker"]
        DefaultColorOscTracker --> HostGraphicsCache["src/pane/terminal.rs:HostGraphicsCache"]
    end

    classDef code font-family:monospace,font-weight:bold
```
*Figure 2: Bridging OSC/Graphics metadata concepts to `DefaultColorOscTracker` and `HostGraphicsCache`.*

Sources: [src/pane/osc.rs:1-58]()

For comprehensive details on OSC routing, parsing states, and capability fallbacks, see [OSC Sequences and Terminal Metadata](#3.2).

Sources: [src/pane/osc.rs:1-58]()

---

## Kitty Graphics Protocol

Inline image rendering is supported via the Kitty Graphics Protocol. `herdr` virtualizes image transmission, caching placement layouts, handling scrolling offsets, and clipping images to pane boundaries.

Image placement data and retention surfaces are managed via `HostGraphicsCache` structures, coordinating directly with the underlying Zig implementation.

For deeper coverage of streaming protocols, image IDs, and memory capping, consult [Kitty Graphics Protocol](#3.3).

Sources: [crates/ghostty-vt/src/lib.rs:205]()

---

## Input Encoding and Keyboard Protocol

User inputs from the ratatui interface are translated into byte sequences for the underlying PTY [src/pane/terminal.rs:27-32](). This subsystem handles:

- The **Kitty Keyboard Protocol**, encoding key actions with modifier bitmaps.
- Mouse tracking modes (X10, SGR, pixel reporting) [src/pane/terminal.rs:46-50]().
- Bracketed paste wrapping [crates/ghostty-vt/src/lib.rs:196]().

For implementation details on raw input parsing, PTY encoding loops, and platform input layers (including Windows VTI), refer to [Input Encoding and Keyboard Protocol](#3.4).

Sources: [crates/ghostty-vt/src/lib.rs:153-200](), [src/pane/terminal.rs:27-50]()

---

## Code Entity Reference Summary

| Concept | Code Entity | Role | Reference Location |
| :--- | :--- | :--- | :--- |
| VT Engine Handle | `ghostty::ffi::GhosttyTerminal` | Core Zig emulation interface. | [crates/ghostty-vt/src/lib.rs:33-40]() |
| OSC Color Tracker | `pane::osc::DefaultColorOscTracker` | State machine tracking color and palette updates. | [src/pane/osc.rs:40-58]() |
| Surface Codec | `protocol::surface_scroll::SurfaceScroll` | Scroll-aware diffing for remote pane communication. | [src/protocol/surface_scroll.rs:30-34]() |

Sources: [crates/ghostty-vt/src/lib.rs:33-40](), [src/pane/osc.rs:40-58](), [src/protocol/surface_scroll.rs:30-34]()

---

# Page: Ghostty VT Engine Integration

# Ghostty VT Engine Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.zed/settings.json](.zed/settings.json)
- [crates/ghostty-vt/Cargo.toml](crates/ghostty-vt/Cargo.toml)
- [crates/ghostty-vt/build.rs](crates/ghostty-vt/build.rs)
- [crates/ghostty-vt/src/bindings.rs](crates/ghostty-vt/src/bindings.rs)
- [crates/ghostty-vt/src/native_image_sources.rs](crates/ghostty-vt/src/native_image_sources.rs)
- [scripts/test_vendor_libghostty_vt.py](scripts/test_vendor_libghostty_vt.py)
- [vendor/libghostty-vt.patches.md](vendor/libghostty-vt.patches.md)
- [vendor/libghostty-vt/include/ghostty/vt/kitty_graphics.h](vendor/libghostty-vt/include/ghostty/vt/kitty_graphics.h)
- [vendor/libghostty-vt/include/ghostty/vt/selection.h](vendor/libghostty-vt/include/ghostty/vt/selection.h)
- [vendor/libghostty-vt/include/ghostty/vt/terminal.h](vendor/libghostty-vt/include/ghostty/vt/terminal.h)
- [vendor/libghostty-vt/src/lib_vt.zig](vendor/libghostty-vt/src/lib_vt.zig)
- [vendor/libghostty-vt/src/terminal/PageList.zig](vendor/libghostty-vt/src/terminal/PageList.zig)
- [vendor/libghostty-vt/src/terminal/Screen.zig](vendor/libghostty-vt/src/terminal/Screen.zig)
- [vendor/libghostty-vt/src/terminal/c/kitty_graphics.zig](vendor/libghostty-vt/src/terminal/c/kitty_graphics.zig)
- [vendor/libghostty-vt/src/terminal/c/main.zig](vendor/libghostty-vt/src/terminal/c/main.zig)
- [vendor/libghostty-vt/src/terminal/c/selection.zig](vendor/libghostty-vt/src/terminal/c/selection.zig)
- [vendor/libghostty-vt/src/terminal/c/terminal.zig](vendor/libghostty-vt/src/terminal/c/terminal.zig)
- [vendor/libghostty-vt/src/terminal/c/types.zig](vendor/libghostty-vt/src/terminal/c/types.zig)
- [vendor/patches/libghostty-vt/0008-cursor-hyperlink-page-replace.patch](vendor/patches/libghostty-vt/0008-cursor-hyperlink-page-replace.patch)

</details>



Herdr embeds `libghostty-vt`, a high-performance terminal emulation engine extracted from the Ghostty terminal emulator, to provide robust VT emulation for every terminal pane [vendor/libghostty-vt/src/lib_vt.zig:1-11](). This integration is handled via a vendored Zig library linked through FFI and wrapped in a thread-safe Rust interface [vendor/libghostty-vt/src/terminal/c/terminal.zig:49-68](). This page documents the build system configuration, FFI bindings, data flow structures, grid traversal mechanisms, theme synchronization routines, and the Kitty graphics pipeline.

Sources: [vendor/libghostty-vt/src/lib_vt.zig:1-11](), [vendor/libghostty-vt/src/terminal/c/terminal.zig:49-68]()

---

## Build System and Zig Integration

The integration begins at the build system level. Herdr vendors `libghostty-vt` under the `vendor/libghostty-vt` directory [scripts/test_vendor_libghostty_vt.py:75-85](). The build process invokes the Zig compiler via custom scripts and configuration files (`build.zig` and `build.zig.zon`), which specify the compilation of the `libghostty-vt` static library with correct targets and options.

Local patches applied to the vendored tree are tracked in `vendor/libghostty-vt.patches.md` [vendor/libghostty-vt.patches.md:1-194](). These patches include adjustments such as:

- Exposing the `modifyOtherKeys` mode (patch `0002`) [vendor/libghostty-vt.patches.md:7-36]().
- Fixing hosted Wuffs builds on Windows and non-SIMD environments (patch `0004`) [vendor/libghostty-vt.patches.md:51-84]().
- Implementing bounded word selection for wrapped links (patch `0005`) [vendor/libghostty-vt.patches.md:93-125]().
- Clearing the screen while preserving the cursor line (patch `0006`) [vendor/libghostty-vt.patches.md:136-165]().
- Experimental encoded PNG and immutable source retention (patch `0007`) [vendor/libghostty-vt.patches.md:174-194]().
- Cursor hyperlink page replacement fix (patch `0008`) [vendor/patches/libghostty-vt/0008-cursor-hyperlink-page-replace.patch:1-87]().

To ensure correctness, Herdr uses a Python-based test harness (`scripts/test_vendor_libghostty_vt.py`) that verifies the presence of required upstream files, confirms that patches are applied cleanly, and performs sanity checks that vendored source metadata is consistent [scripts/test_vendor_libghostty_vt.py:18-89]().

### Diagram: Build Integration Flow

```mermaid
flowchart TD
    HerdrProject["HerdrProject"] --> VendorLibghosttyVtSource["VendorLibghosttyVtSource"]
    VendorLibghosttyVtSource --> ZigBuildConfiguration["ZigBuildConfiguration"]
    ZigBuildConfiguration --> ZigCompilerStaticLibrary["ZigCompilerStaticLibrary"]
    ZigCompilerStaticLibrary --> FFIRustBindingsCompilation["FFIRustBindingsCompilation"]
    FFIRustBindingsCompilation --> HerdrBinaryLinking["HerdrBinaryLinking"]
```

Sources: [scripts/test_vendor_libghostty_vt.py:18-89](), [vendor/libghostty-vt.patches.md:1-194](), [vendor/patches/libghostty-vt/0008-cursor-hyperlink-page-replace.patch:1-87]()

---

## FFI Bindings and Ghostty Module

Herdr's Rust integration interacts with the C ABI exposed by `libghostty-vt` [vendor/libghostty-vt/src/lib_vt.zig:1-11](). The bindings use FFI-safe primitive types, opaque pointers, and enums to interface directly with the underlying Zig terminal engine.

Key handles and structures exposed across the FFI boundary include:

| Type / Struct        | Description                                                    | Source Locations           |
|----------------------|----------------------------------------------------------------|----------------------------|
| `GhosttyTerminal`    | Opaque pointer representing a terminal instance                | [vendor/libghostty-vt/include/ghostty/vt/terminal.h:58-62]() |
| `TerminalWrapper`    | Zig-side wrapper owning `ZigTerminal` and `TinyIo`             | [vendor/libghostty-vt/src/terminal/c/terminal.zig:73-95]() |
| `TinyIo`             | Minimal stateless I/O implementation reducing binary footprint | [vendor/libghostty-vt/src/terminal/c/terminal.zig:59-68]() |
| `Screen`             | Active screen state, cursor, and scrollback pages              | [vendor/libghostty-vt/src/terminal/Screen.zig:1-51]() |

Sources: [vendor/libghostty-vt/src/lib_vt.zig:1-11](), [vendor/libghostty-vt/src/terminal/c/terminal.zig:49-95](), [vendor/libghostty-vt/src/terminal/Screen.zig:1-51]()

---

## Terminal Data Flow and `GhosttyPaneTerminal`

The terminal runtime processes incoming PTY byte streams via `TerminalWrapper` and `Stream`, executing parsing logic and updating internal screen buffers [vendor/libghostty-vt/src/terminal/c/terminal.zig:73-95](). 

### Diagram: Terminal Data Flow Space

This diagram links natural language descriptions of the terminal runtime with concrete code entities in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PtyIoActor["PtyIoActor"]
        TerminalRuntime["TerminalRuntime"]
        PTY_Input["PtyByteStreamInput"]
    end

    subgraph "CodeEntitySpace"
        GPT["GhosttyPaneTerminal"]
        FFI_Call["ghostty_terminal_vt_write"]
        TW["TerminalWrapper"]
        VTStreamParser["Stream::parse"]
    end

    subgraph "RenderPipelineSpace"
        RenderCall["PaneTerminal::render"]
        RenderState["render_state_update"]
        RowIter["render_state_row_iterator_next"]
        RatatuiBuf["ratatui::Buffer"]
    end

    PtyIoActor --> PTY_Input -->|write| GPT
    GPT -->|ffi| FFI_Call --> TW --> VTStreamParser
    GPT -->|render| RenderCall --> RenderState --> RowIter --> RatatuiBuf
```

Sources: [vendor/libghostty-vt/src/terminal/c/terminal.zig:73-95](), [vendor/libghostty-vt/src/lib_vt.zig:94-98]()

---

## Grid Access and Row Iteration

To efficiently render the terminal screen, Herdr traverses the internal terminal grid via page lists and row iterators exposed by the C API [vendor/libghostty-vt/src/terminal/c/main.zig:87-108]().

Workflow:

1. **Render State Capture** — A consistent snapshot of the terminal render state is updated via `render_state_update` [vendor/libghostty-vt/src/terminal/c/main.zig:87-90]().
2. **Row Iterator Initialization** — The row iterator is created with `render_state_row_iterator_new` [vendor/libghostty-vt/src/terminal/c/main.zig:96-97]().
3. **Sparse Row Traversal** — The iterator iterates through visible rows using `render_state_row_iterator_next` or `render_state_row_iterator_next_dirty` [vendor/libghostty-vt/src/terminal/c/main.zig:98-99]().
4. **Cell Extraction** — Each row exposes cell data arrays (managed via `PageList` and `Screen`) containing Unicode codepoints, styling attributes, and hyperlink indices [vendor/libghostty-vt/src/terminal/PageList.zig:1-55]().

Sources: [vendor/libghostty-vt/src/terminal/c/main.zig:87-108](), [vendor/libghostty-vt/src/terminal/PageList.zig:1-55]()

---

## Theme Synchronization and OSC Handling

Herdr synchronizes terminal engine colors and state with host configuration through OSC sequences and runtime callbacks. The terminal engine processes sequences such as OSC 0/2 (title changes), OSC 7 (CWD updates), OSC 8 (hyperlinks), and OSC 10/11/12 (color palette adjustments) [vendor/libghostty-vt/include/ghostty/vt/terminal.h:120-136](). These events trigger registered callback effects on the `GhosttyTerminal` instance, allowing the host application to respond synchronously during VT writes [vendor/libghostty-vt/include/ghostty/vt/terminal.h:97-116]().

Sources: [vendor/libghostty-vt/include/ghostty/vt/terminal.h:97-136]()

---

## Kitty Graphics Integration

`libghostty-vt` includes native support for the Kitty Graphics Protocol via its `kitty_graphics` module [vendor/libghostty-vt/src/terminal/c/kitty_graphics.zig:1-21](). Herdr leverages this to display inline graphical content within terminal panes.

- The `KittyGraphics` storage handle (`*kitty_storage.ImageStorage`) manages images and placements [vendor/libghostty-vt/src/terminal/c/kitty_graphics.zig:16-21]().
- Placement iteration is supported via `PlacementIterator` to query placement rectangles, source coordinates, and z-layers [vendor/libghostty-vt/src/terminal/c/kitty_graphics.zig:28-50]().
- Generation stamps (`GHOSTTY_KITTY_GRAPHICS_DATA_GENERATION`) allow renderers to cheaply detect whether graphics state has mutated between frames without re-inspecting individual placements [vendor/libghostty-vt/include/ghostty/vt/kitty_graphics.h:89-108]().

### Diagram: Kitty Graphics Placement Pipeline

```mermaid
sequenceDiagram
    participant PTY as "PtyIoActor"
    participant GT as "GhosttyTerminal"
    participant KG as "KittyGraphics"
    participant HT as "HostTerminalSurfaceLayer"

    PTY->>GT: "ghostty_terminal_vt_write"
    GT->>GT: "ParseAndBufferGraphicsCommands"
    GT->>KG: "kitty_graphics_placement_iterator_new"
    KG-->>GT: "ReturnPlacementIterator"
    KG->>HT: "UploadClippedPlacement"
```

Sources: [vendor/libghostty-vt/src/terminal/c/kitty_graphics.zig:1-50](), [vendor/libghostty-vt/include/ghostty/vt/kitty_graphics.h:22-108]()

---

## Summary

The Ghostty VT Engine integration in Herdr provides high-performance terminal emulation backed by vendored Zig code, FFI bindings, and multi-layered screen models. The `TerminalWrapper` and `GhosttyTerminal` manage core VT stream parsing, while efficient grid and row iterators drive the rendering pipeline. Enhanced with robust Kitty graphics storage, hyperlink handling, and OSC sequence callbacks, the integration maintains full feature parity with modern terminal emulators.

Sources:
- [vendor/libghostty-vt/src/lib_vt.zig:1-11]()
- [vendor/libghostty-vt/src/terminal/c/terminal.zig:49-95]()
- [vendor/libghostty-vt/src/terminal/Screen.zig:1-51]()
- [scripts/test_vendor_libghostty_vt.py:18-89]()
- [vendor/libghostty-vt.patches.md:1-194]()
- [vendor/libghostty-vt/include/ghostty/vt/terminal.h:58-136]()
- [vendor/libghostty-vt/src/terminal/c/main.zig:87-108]()
- [vendor/libghostty-vt/src/terminal/c/kitty_graphics.zig:1-50]()

---

# Page: OSC Sequences and Terminal Metadata

# OSC Sequences and Terminal Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ghostty-vt/src/lib.rs](crates/ghostty-vt/src/lib.rs)
- [crates/ghostty-vt/src/test_allocations.rs](crates/ghostty-vt/src/test_allocations.rs)
- [src/pane/cursor.rs](src/pane/cursor.rs)
- [src/pane/osc.rs](src/pane/osc.rs)
- [src/pane/terminal/migration_tests.rs](src/pane/terminal/migration_tests.rs)
- [src/protocol/surface_scroll.rs](src/protocol/surface_scroll.rs)

</details>



This page details how `herdr` parses and utilizes Operating System Command (OSC) sequences to manage terminal metadata. These sequences allow internal PTY processes to communicate state—such as window titles, current working directories (CWD), hyperlinks, and color preferences—to the `herdr` server and, subsequently, to the host terminal.

Sources: [src/pane/osc.rs:1-193]()

## Overview of OSC Handling

In `herdr`, OSC sequences are intercepted during the PTY byte-processing phase. While core terminal emulation is handled by the Ghostty VT engine, `herdr` implements specialized trackers to extract metadata that drives UI features (like tab titles) and integration features (like agent CWD tracking).

### Key Metadata Types

- **OSC 0 / 2**: Window and Icon Title updates.
- **OSC 7**: Current Working Directory (CWD) reporting (Unix-style).
- **OSC 9;9**: CWD reporting (Windows-style).
- **OSC 8**: Terminal Hyperlinks.
- **OSC 10/11/12**: Foreground, Background, and Cursor color queries/sets.

Sources: [src/pane/osc.rs:1-35]()

## Implementation Details

### Data Flow: PTY to Metadata

When bytes arrive from the PTY, they undergo processing inside terminal routines and core structures. These entities parse incoming byte streams to identify and process OSC sequences relevant to terminal metadata and UI behavior.

The processing segregates into:
- Ghostty's core VT emulation and grid updates.
- Specialized OSC trackers (`DefaultColorOscTracker`, `DefaultColorEventTracker`) defined in `src/pane/osc.rs` for terminal colors and related metadata [src/pane/osc.rs:40-193]().
- Helpers for extracting CWD from OSC sequences.

#### Entity Mapping: OSC Processing

The following diagram maps raw PTY bytes into internal structures to extract observable metadata, bridging natural language concepts and code entities:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PTY_Stream["PTYByteStream"]
        Metadata["PaneMetadata"]
        Colors["TerminalThemeColors"]
    end

    subgraph "CodeEntitySpace"
        PTY_Stream --> GhosttyPaneTerminal["GhosttyPaneTerminal"]
        GhosttyPaneTerminal --> GhosttyPaneCore["GhosttyPaneCore"]
        
        GhosttyPaneCore --> DefaultColorOscTracker["DefaultColorOscTracker"]
        
        DefaultColorOscTracker --> parse_default_color_events["parse_default_color_events"]
        
        parse_default_color_events --> Colors
        GhosttyPaneCore --> Metadata
    end
```

Sources: [src/pane/osc.rs:40-193]()

### CWD and Title Tracking

Central to both user experience and integration features is CWD and title tracking.

- **OSC 7 / 9;9 (CWD)**:
  - `herdr` parses Unix-style OSC 7 sequences to detect directory changes.
  - Windows-style CWD reporting uses the `OSC 9;9` sequence.
  - The extracted CWD is used for breadcrumbs and AI agent context awareness.
  
- **OSC 0 / 2 (Window and Icon Titles)**:
  - The Ghostty VT engine internally handles title updates and sets title changed flags.
  - `herdr` sanitizes titles to remove extraneous decorations before rendering them in UI components.

Sources: [src/pane/osc.rs:1-35]()

### Color and Theme Synchronization (OSC 10/11/12)

`herdr` listens to OSC 10 (foreground), 11 (background), and 12 (cursor) color changes using the `DefaultColorOscTracker` state machine.

- **DefaultColorOscTracker**: Implements a state machine watching for OSC color queries and sets [src/pane/osc.rs:40-154](). It tracks `Set`, `Query`, `Reset`, and `PaletteQuery` events via `DefaultColorEvent` [src/pane/osc.rs:26-32]().
- **DefaultColorEventTracker**: Accumulates parsed default color events to allow the app to react accordingly [src/pane/osc.rs:162-193]().
- **Theme Restoration**: When a color change occurs, `herdr` writes the proper OSC sequences to the host terminal to maintain consistent theming.

Sources: [src/pane/osc.rs:10-193]()

### Hyperlink Handling (OSC 8)

Hyperlinks embedded in terminal output are managed internally by Ghostty, which maintains link metadata per grid cell. The `herdr` client fetches hyperlink URIs from the grid during user interactions to enable clickable links in the UI.

Sources: [src/pane/osc.rs:1-35]()

## State Machine for OSC Tracking

Because OSC messages can be split across several PTY input buffers, `herdr` uses state machines (`DefaultColorOscTrackerState`) to parse complete OSC sequences robustly [src/pane/osc.rs:46-57]().

**Diagram: OSC Tracker State Transitions**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Byte_Stream["FragmentedStream"]
        Valid_Event["ParsedOscEvent"]
    end

    subgraph "CodeEntitySpace"
        state_ground["DefaultColorOscTrackerState::Ground"]
        state_escape["DefaultColorOscTrackerState::Escape"]
        state_body["DefaultColorOscTrackerState::OscBody"]
        state_osc_esc["DefaultColorOscTrackerState::OscEscape"]
        state_ignore_string["DefaultColorOscTrackerState::IgnoreString"]
        state_ignore_string_esc["DefaultColorOscTrackerState::IgnoreStringEscape"]
        state_oversized["DefaultColorOscTrackerState::OversizedOsc"]
        state_oversized_esc["DefaultColorOscTrackerState::OversizedOscEscape"]

        Byte_Stream --> state_ground
        state_ground -->|"0x1b_ESC"| state_escape
        state_escape -->|"']'"| state_body
        state_escape -->|"is_ignored_string_intro"| state_ignore_string
        state_escape -->|"0x1b_ESC"| state_escape
        state_escape -->|"Other"| state_ground

        state_body -->|"0x07_BEL"| state_ground
        state_body -->|"0x1b_ESC"| state_osc_esc
        state_body -->|"Length_gt_1024"| state_oversized
        state_body -->|"Other_byte"| state_body

        state_osc_esc -->|"'\\'"| state_ground
        state_osc_esc -->|"Other_byte"| state_body

        state_ignore_string -->|"0x1b_ESC"| state_ignore_string_esc
        state_ignore_string -->|"Other_byte"| state_ignore_string

        state_ignore_string_esc -->|"'\\'"| state_ground
        state_ignore_string_esc -->|"Other_byte"| state_ignore_string

        state_oversized -->|"0x1b_ESC"| state_oversized_esc
        state_oversized -->|"0x07_BEL"| state_ground
        state_oversized -->|"Other_byte"| state_oversized

        state_oversized_esc -->|"'\\'"| state_ground
        state_oversized_esc -->|"Other_byte"| state_oversized
        
        state_ground --> Valid_Event
    end
```

Sources: [src/pane/osc.rs:46-150]()

## OSC 9;9 and XTGETTCAP Fallbacks

- **OSC 9;9 CWD Reporting**: For Windows, PowerShell and Windows Terminal report CWD using `OSC 9;9`.
- **XTGETTCAP Legacy Support**: For backward compatibility, `herdr` supports raw C1 `XTGETTCAP` sequences via query trackers that watch for terminal capability requests to defer to libghostty's native handling.

Sources: [src/pane/osc.rs:1-35]()

## Summary of OSC Metadata Mapping

| OSC Sequence | Functionality         | Primary Code Handler                 | Impact                    |
|--------------|----------------------|------------------------------------|---------------------------|
| **OSC 0 / 2**| Window and Icon Title | `GhosttyPaneCore`                   | Updates Tab/Sidebar UI    |
| **OSC 7**    | Unix CWD             | CWD Parser                         | Agent context & UI Breadcrumbs |
| **OSC 9;9**  | Windows CWD          | CWD Parser                         | Windows-specific CWD tracking |
| **OSC 8**    | Terminal Hyperlinks  | Ghostty Grid metadata              | Clickable links in terminal UI |
| **OSC 10/11**| FG/BG Colors         | `DefaultColorOscTracker`           | Pane-specific color overrides|
| **OSC 12**   | Cursor Color         | `DefaultColorOscTracker`           | Cursor styling            |
| **XTGETTCAP**| Legacy Terminal Cap  | Capability Query Tracker (fallback)| Compatibility with legacy apps|

Sources: [src/pane/osc.rs:1-193]()

### Top-level OSC Metadata Processing

```mermaid
graph TD
    PTY_In["PTYInputBytes"]

    PTY_In --> GhosttyPaneTerminal["GhosttyPaneTerminal"]
    GhosttyPaneTerminal --> GhosttyPaneCore["GhosttyPaneCore"]

    GhosttyPaneCore --> OscTitle["TitleUpdates"]
    GhosttyPaneCore --> OscCwd["CwdReporting"]
    GhosttyPaneCore --> OscColors["Colors"]
    GhosttyPaneCore --> OscHyperlinks["TerminalHyperlinks"]

    GhosttyPaneCore --> LegacyFallback["LegacyXtgettcap"]

    OscTitle --> UI["UIComponents"]
    OscCwd --> AgentContext["AgentContext"]
    OscColors --> ThemeSync["ThemeSync"]
    OscHyperlinks --> UI

    LegacyFallback --> GhosttyPaneCore
```

Sources: [src/pane/osc.rs:1-193]()

---

# Page: Kitty Graphics Protocol

# Kitty Graphics Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/shell/graphics.rs](src/client/shell/graphics.rs)
- [src/client/shell/settings_overlay.rs](src/client/shell/settings_overlay.rs)
- [src/client/shell/worktree_overlays.rs](src/client/shell/worktree_overlays.rs)
- [src/kitty_graphics.rs](src/kitty_graphics.rs)
- [src/kitty_graphics/surface.rs](src/kitty_graphics/surface.rs)
- [src/server/client_shell_graphics.rs](src/server/client_shell_graphics.rs)
- [src/server/headless/retained_surface.rs](src/server/headless/retained_surface.rs)
- [src/server/headless/tests/pane_graphics.rs](src/server/headless/tests/pane_graphics.rs)

</details>



herdr implements the Kitty Graphics Protocol to enable high-performance image rendering within terminal panes. The system manages the lifecycle of images, handles virtual placements, performs clipping, supports graphics streaming, and manages retained surfaces in synchronization with host terminals.

---

## Overview

The Kitty Graphics Protocol integration in herdr serves two main purposes:

1. **PTY Passthrough:** Intercepting Kitty graphics control sequences (e.g., from utilities like `icat` or `viu`) emitted by processes within terminal panes, decoding these commands, and re-encoding them to display on the host terminal.

2. **Virtual Graphics Layers:** Supporting higher-level external clients and plugins that render images above or within panes via the `PaneGraphicsStream` API, allowing streaming of pixel data from the outside world into panes.

To avoid redundant graphics data transmissions and maximize efficiency, herdr maintains an internal `HostGraphicsCache` that tracks images and their placements currently resident in the host terminal.

Sources: [src/kitty_graphics.rs:103-111](), [src/kitty_graphics/surface.rs:29-50]()

---

## Architecture and Data Flow

The graphics system operates as a diffing engine. It compares the desired visual state—the combination of PTY-emitted images and external graphics layers—against the current host state preserved in the `HostGraphicsCache`. It outputs minimal commands to update or clear images accordingly.

The major components and data flow are:

```mermaid
graph TD
    subgraph "Virtual Pane and PTY Layers"
        GhosttyVT[GhosttyVTEngine] ---|Kitty Commands| KittyPlacement[KittyImagePlacement]
        PaneGraphicsAPI["PaneGraphicsStream API"] --> RuntimeStore[RuntimeSlotStorage]
    end

    subgraph "Graphics Diffing and Encoding"
        CollectVisible["collect_visible_placements"]
        HostCache["HostGraphicsCache"]
        EncodeGraphics["encode_placement_update"]
    end

    KittyPlacement --> CollectVisible
    RuntimeStore --> CollectVisible
    CollectVisible --> EncodeGraphics
    HostCache <--> EncodeGraphics

    EncodeGraphics -->|EncodedKittyBinary| HostStdout[HostTerminalStdout]
```

This flow illustrates that both direct PTY-originated Kitty images and external API-images are collected and translated against cache state. The output is serialized as Kitty protocol commands and sent to the host terminal's stdout.

Sources: [src/kitty_graphics.rs:40-198]()

---

## Core Data Structures and Concepts

| Entity                     | Description                                                                                   | Code Reference                       |
|----------------------------|-----------------------------------------------------------------------------------------------|------------------------------------|
| `HostGraphicsCache`        | Tracks host-resident images and placements to avoid redundant uploads or display updates.    | [src/kitty_graphics.rs:103-111]()  |
| `HostCellSize`             | Represents dimensions of terminal character cells in pixels, essential for coordinate mapping.| [src/kitty_graphics.rs:27-38]()    |
| `HostPlacement`            | Internal image placement data including pane, source image, clipping rect, and scroll offset.| [src/kitty_graphics.rs:40-50]()    |
| `HostSourceKey`            | Uniquely identifies an image source: either a pane's terminal-emitted image or a client surface.| [src/kitty_graphics.rs:53-61]()    |
| `ImageSignature`           | Fingerprint of an image based on dimensions, format, data length, and a fingerprint hash.     | [src/kitty_graphics.rs:64-71]()    |
| `PlacementSignature`       | Fingerprint of a specific image placement, capturing position, size, offsets, z-index, and scroll.| [src/kitty_graphics.rs:74-87]()    |
| `ClippedPlacement`         | Represents the visible sub-region of an image clipped to fit within its container pane.       | [src/kitty_graphics.rs:89-102]()   |

Sources: [src/kitty_graphics.rs:27-111]()

---

### HostGraphicsCache Explanation

`HostGraphicsCache` is a central structure that maintains:

- `images`: maps host image IDs to their `ImageSignature`s for quick change detection.
- `placements`: maps `(host_image_id, host_placement_id)` keys to `PlacementSignature`s.
- `sources`: tracks which host image is currently used per source (PTY pane image or API surface).
- `replay_placements` and `replayed_placements`: manage resend of placement updates during replay.

When encoding an updated placement, the cache avoids transmitting unchanged images or placements by checking against their signatures.

Sources: [src/kitty_graphics.rs:103-198]()

---

### Clipping and Geometry Handling

Images are not necessarily displayed fully within their panes; they must be clipped to fit within pane layouts and possibly overlapped by popups or other UI elements. The protocol and herdr code use `ClippedPlacement` structures to calculate and encode only those visible visual fragments.

Since terminals describe positions as character cells but Kitty images work in pixels, `HostCellSize` defines the precise cell pixel size for accurate mapping.

Sources: [src/kitty_graphics.rs:27-102](), [src/kitty_graphics/surface.rs:59-160]()

---

## Image Identification and Host IDs

Herdr bases host image IDs starting at a defined constant offset `HOST_IMAGE_ID_BASE` (10,000) to avoid conflicts. Each image and placement is fingerprinted so that unchanged images or placements don't resend large pixel arrays.

The system respects transaction size limits defined by `HEADLESS_GRAPHICS_TRANSACTION_BUDGET` to stay performant and avoid saturating IPC channels.

Sources: [src/kitty_graphics.rs:20-26]()

---

## Kitty Graphics Streaming via PaneGraphicsStream API

The `PaneGraphicsStream` API allows external clients to stream images efficiently into specific panes.

### Stream Lifecycle Summary

1. **Open Stream:**
   The API client opens a `PaneGraphicsStreamOpen` request. herdr generates a unique owner ID for the stream.

2. **Send Frame Header and Pixel Data:**
   The client sends a JSON frame header describing image properties followed by raw binary pixel data. herdr buffers and validates these before forwarding to the host.

3. **Direct Transport:**
   For hosts supporting shared filesystems, herdr supports a direct transport mode where the client writes image files leased to herdr, which then instructs the host terminal to load and display these directly, improving efficiency.

4. **Cleanup:**
   Once the stream closes, herdr invokes a cleanup routine that clears the virtual graphics from the host terminal, ensuring memory and display consistency.

Sources: [src/kitty_graphics/surface.rs:29-50](), [src/client/shell/graphics.rs:48-50]()

---

### API-to-Host Graphics Data Flow

```mermaid
graph LR
    subgraph APIClient
        JSStream["PaneGraphicsStreamServer"]
        FrameParser["FrameHeaderParser"]
        BinaryReader["ReadExactBinaryData"]
    end

    subgraph AppLayer
        FrameParser --> BinaryReader
        BinaryReader --> HandleSetter["handlePaneGraphicsStreamSet"]
        HandleSetter --> RuntimeFlag["RuntimeMarkChanged"]
    end

    subgraph GraphicsEncoding
        RuntimeFlag --> EncodeGraphics["encode_placement_update"]
        EncodeGraphics --> HostWriter["HostTerminalStdout"]
    end
```

This diagram shows how the API client streaming commands traverse layers from parsing and buffering through runtime state updates, local encoding diff, and finally as encoded Kitty commands to the host.

Sources: [src/kitty_graphics.rs:129-198]()

---

## Retained Surfaces and Graphics Synchronization

herdr maintains "retained" pane surfaces representing the visual state of each pane, including text and graphics. Changes to text or overlay images trigger incremental updates rather than full redraws, improving performance.

- Unchanged retained graphics avoid re-sending the large pixel data, confirmed by tests in `src/server/headless/tests/pane_graphics.rs`.
- Offscreen (scrolled out-of-view) images are retained in a bounded cache to avoid re-uploading when scrolled back.

This retained model integrates with the `HostGraphicsCache` and playback logic to ensure partial redraws correctly show any graphics visible in the current viewport.

Sources: [src/server/headless/tests/pane_graphics.rs:8-165]()

---

## Direct Graphics and Response Matching

For direct transport mode, herdr must track host terminal responses to confirm image uploads have been accepted before releasing resources.

- **DirectGate**: Manages server-side state corresponding to direct graphics leases and synchronizes with host ACKs.
- **PaneGraphicsFiles**: Own leases of file descriptors scoped to graphics streams, cleaned up when streams are terminated or clients disconnect.

This ensures correctness and resource management across asynchronous and potentially flaky client-host terminal communication.

Sources: [src/kitty_graphics/surface.rs:29-50]()

---

## Summary Table of Key Functions and Classes

| Function/Class                            | Role and Description                                                          | Code Location                          |
|-----------------------------------------|-------------------------------------------------------------------------------|--------------------------------------|
| `HostGraphicsCache`                      | Cache state for known images and placements to optimize transmissions          | [src/kitty_graphics.rs:103-111]()    |
| `encode_placement_update()`              | Generates commands for updating image placements based on cache diff            | [src/kitty_graphics.rs:129-198]()    |
| `collect()`                              | Collects all visible placements from pane info and popup layers into scenes     | [src/server/client_shell_graphics.rs:45-68]() |
| `ClientGraphicsCheckpoint`              | Snapshot / restore direct graphics client state for efficient encoding          | [src/client/shell/graphics.rs:4-47]()  |

Sources: [src/kitty_graphics.rs:103-198](), [src/server/client_shell_graphics.rs:45-68](), [src/client/shell/graphics.rs:4-47]()

---

## Appendix: Data Structures Visual Mapping

This diagram maps the main protocol-level concepts and internal Rust data structures bridging domain concepts to code:

```mermaid
graph TD
    PTYKittyCmds["PTYKittyGraphicsCommands"] -->|Parsed By| KittyImagePlacement["KittyImagePlacement"]
    APIClientStream["PaneGraphicsStreamAPI"] -->|Runtime Tracking| RuntimeSlotStorage["RuntimeSlotStorage"]

    KittyImagePlacement -->|Collected In| HostPlacement["HostPlacement"]
    RuntimeSlotStorage --> HostPlacement

    HostPlacement -->|Cached As| HostGraphicsCache["HostGraphicsCache"]
    HostGraphicsCache -->|Tracks Image & Placement| ImageSignature["ImageSignature"]
    HostGraphicsCache --> PlacementSignature["PlacementSignature"]

    HostGraphicsCache -->|Encodes| GraphicsOutput["GraphicsOutput"]
```

This mapping shows how visual representation is assembled from multiple layers to final host-side binary commands.

Sources: [src/kitty_graphics.rs:40-111](), [src/server/client_shell_graphics.rs:45-68]()

---

## Appendix: Graphics Streaming Lifecycle

```mermaid
sequenceDiagram
    participant Client as APIClient
    participant Server as herdrServer
    participant Host as HostTerminal

    Client->>Server: PaneGraphicsStreamOpenRequest
    Server-->>Client: ownerIdAssigned

    Client->>Server: SendFrameHeaderJSON
    Client->>Server: SendRawBinaryPixelData

    Server->>Host: encode_placement_update output
    Host-->>Server: AcknowledgeImageReceipt

    Client--x Server: CloseStream
    Server->>Host: ClearLayerCommand
```

Sources: [src/kitty_graphics.rs:129-198]()

---

## Conclusion

The Kitty Graphics Protocol implementation in herdr provides a sophisticated graphics rendering pipeline tightly integrated with the terminal emulator's virtual pane model. It optimizes image uploads through retained caches, clipping logic, and efficient diffing, exposing a powerful streaming API for API clients and plugins while gracefully handling direct file transport optimizations and stream lifecycles.

Sources: [src/kitty_graphics.rs:1-214](), [src/server/headless/tests/pane_graphics.rs:1-165]()

---

# Page: Input Encoding and Keyboard Protocol

# Input Encoding and Keyboard Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/test_windows_input.ps1](scripts/test_windows_input.ps1)
- [scripts/test_windows_input.py](scripts/test_windows_input.py)
- [scripts/windows_input/Bootstrap.ps1](scripts/windows_input/Bootstrap.ps1)
- [scripts/windows_input/Common.ps1](scripts/windows_input/Common.ps1)
- [scripts/windows_input/Native.cs](scripts/windows_input/Native.cs)
- [scripts/windows_input/Probe.ps1](scripts/windows_input/Probe.ps1)
- [scripts/windows_input/README.md](scripts/windows_input/README.md)
- [scripts/windows_input/report.py](scripts/windows_input/report.py)
- [src/client/catalog_reload.rs](src/client/catalog_reload.rs)
- [src/client/config_reload.rs](src/client/config_reload.rs)
- [src/client/input.rs](src/client/input.rs)
- [src/client/input/windows_vti.rs](src/client/input/windows_vti.rs)
- [src/client/mod.rs](src/client/mod.rs)
- [src/client/state.rs](src/client/state.rs)
- [src/client/terminal_geometry.rs](src/client/terminal_geometry.rs)
- [src/client/terminal_setup.rs](src/client/terminal_setup.rs)
- [src/client/tests/mod.rs](src/client/tests/mod.rs)
- [src/input/mod.rs](src/input/mod.rs)
- [src/input/model.rs](src/input/model.rs)
- [src/input/mouse.rs](src/input/mouse.rs)
- [src/input/parse.rs](src/input/parse.rs)
- [src/pane/input.rs](src/pane/input.rs)
- [src/protocol/wire.rs](src/protocol/wire.rs)
- [src/raw_input.rs](src/raw_input.rs)
- [src/server/client_transport.rs](src/server/client_transport.rs)
- [src/terminal_modes.rs](src/terminal_modes.rs)
- [tests/fixtures/keyboard_protocol_corpus.tsv](tests/fixtures/keyboard_protocol_corpus.tsv)
- [tests/fixtures/macos_terminal_variants.tsv](tests/fixtures/macos_terminal_variants.tsv)

</details>



Herdr implements a sophisticated input pipeline designed to handle the complexities of modern terminal input, including raw input parsing, Kitty Keyboard Protocol support, PTY encoding, client input pipeline management, and special handling for Windows Virtual Terminal Input (VTI). This page details the full technical implementation and data flow of input encoding and keyboard protocol aspects of herdr, bridging host terminal raw bytes to pane child processes' semantic input.

---

## Input Pipeline Overview

The input pipeline manages how raw terminal bytes from the host terminal are read, framed, parsed into semantic events, and re-encoded for delivery to the PTY child processes. It spans client-side input capturing, server-side event processing, and final input byte encoding.

### Data Flow Diagram: Input Event Lifecycle
```mermaid
graph TD
    subgraph Client ["Host Terminal (Client)"]
        A["Raw Stdin Bytes\n(src/client/input.rs:38-47)"] --> B["RawInputByteFramer\n(src/raw_input.rs:104-172)"]
        B --> C["ClientMessage::Input\n(src/client/input.rs:36-37)"]
    end

    subgraph Server ["Headless Server"]
        C --> D["RawInputFramer\n(src/raw_input.rs:104-172)"]
        D --> E["RawInputEvent\n(src/raw_input.rs:79-101)"]
        E --> F["App Event Loop\n(src/server/clients.rs:132-176)"]
        F --> G["Pane Input Routing\n(src/server/clients.rs:28-31)"]
    end

    subgraph PTY ["PTY Integration"]
        G --> H["encode_terminal_key\n(src/input/encode.rs:18-82)"]
        H --> I["PTY Stdin (Child Process)\n(src/input/encode.rs:18-82)"]
    end

    B -- "Windows VTI Dispatch" --> J["raw_console_reader_loop\n(src/client/input/windows_vti.rs:19-66)"]
    J --> C
```
*Legend: Lines in parentheses indicate primary source file and line ranges for the component.*

Sources: [src/client/input.rs:38-47](), [src/raw_input.rs:79-172](), [src/input/encode.rs:18-82](), [src/client/input/windows_vti.rs:19-66](), [src/server/clients.rs:28-176]()

---

## Raw Input Parsing

Herdr applies robust framing and event extraction directly from raw byte streams emitted by the terminal driver, critical for reliable parsing of potentially fragmented or delayed byte sequences.

### Framing and Extraction Details

- **RawInputByteFramer** buffers received bytes and splits them into complete chunks representing full escape sequences or characters [src/raw_input.rs:104-172]().
- **Timeout Management:**
  - A lone `ESC` (0x1b) byte is buffered and dispatched as a separate key event if no further bytes arrive within `RAW_INPUT_IDLE_FLUSH_TIMEOUT_MS` (default 10ms on Unix) [src/raw_input.rs:40-42]().
  - Mouse escape sequences using SGR protocols trigger longer flush timeouts (`MOUSE_ACTIVE_ESCAPE_SEQUENCE_FLUSH_TIMEOUT_MS` = 150ms) to handle multi-byte mouse events atomically [src/raw_input.rs:43-44]().

- **Event Extraction:** After chunking, each chunk is converted to a semantic `RawInputEvent` using helper functions which interpret VT keys, mouse events, focus changes, and bracketed paste payloads [src/raw_input.rs:79-101]().

### Supported Event Types

| Event Type                   | Description                                                                                      | Source Range                  |
|------------------------------|------------------------------------------------------------------------------------------------|-------------------------------|
| `Key(TerminalKey)`           | Semantic key press/repeat/release events, with modifiers and associated text                    | [src/raw_input.rs:79-80]()     |
| `Text(TextCommit)`           | Committed textual input from the terminal, e.g., composed characters                            | [src/raw_input.rs:81]()        |
| `Paste(String)`              | Full bracketed paste content sequences                                                          | [src/raw_input.rs:82]()        |
| `Mouse(MouseEvent)`          | Mouse moves, clicks, scrolls in various encoding modes                                          | [src/raw_input.rs:83]()        |
| `OuterFocusGained` / `Lost`  | Focus change notifications from the terminal                                                   | [src/raw_input.rs:84-85]()     |
| `HostDefaultColor`           | Reports foreground/background default colors as RGB                                            | [src/raw_input.rs:86-89]()     |
| `HostPaletteColors`          | Reports specific palette color indices and their RGB values                                    | [src/raw_input.rs:90-92]()     |
| `HostColorSchemeChanged`     | Host OS or terminal theme change detection (dark/light)                                       | [src/raw_input.rs:93]()        |
| `HostCellSizeReport`         | Reports pixel size of the terminal cell for scaling                                           | [src/raw_input.rs:95-99]()     |

Sources: [src/raw_input.rs:40-101]()

---

## Keyboard Protocols Supported

Herdr supports multiple keyboard input encoding protocols. This allows the child PTY processes to receive the most semantically rich input possible, based on each pane's negotiated capabilities.

### 1. Kitty Keyboard Protocol

- Uses the `CSI > u` extended key reporting format for key press, release, and repeat events [src/input/parse.rs:13-62]().
- Encodes additional metadata:
  - Key modifiers using bit flags (Shift, Alt, Ctrl, Super).
  - Shifted code points for keys distinguishing Shift'ed characters.
  - Associated text payloads for complex input [src/input/parse.rs:16-51]().
- Supports reporting flags to report every key event physically, including simple character keys, preserving full key event granularity [src/input/model.rs:73-88]().

### 2. Legacy and Xterm Sequences

- Purely textual escape sequences and control characters for keys like Enter, Backspace, arrows, and F-keys.
- Maps classic control codes and Alt-modified keys via legacy parsers [src/input/parse.rs:6-10]().
- Provides backward compatibility with shells that do not understand the Kitty protocol.

### 3. Windows Virtual Terminal Input (VTI)

- On Windows, rather than reading raw bytes, herdr operates a `raw_console_reader_loop` that retrieves raw Windows console input records from the Win32 API [src/client/input/windows_vti.rs:19-66]().
- Uses:
  - `WindowsInputMapper` for low-level translation of raw input records.
  - `WindowsInputPump` for batching mapped events into logical client input events.
  - `WindowsInputHandoff` to buffer sent events and handle backpressure safely [src/client/input/windows_vti.rs:169-203]().
- Input is eventually sent to the main event loop as framed semantic client input events.

Sources: [src/input/parse.rs:6-62](), [src/client/input/windows_vti.rs:19-66](), [src/client/input/windows_vti.rs:169-203]()

---

## PTY Encoding Logic

When the headless server dispatches input to the target PTY, it re-encodes keys according to the negotiated protocol. This ensures compatibility and higher fidelity with child applications and terminal emulators.

### PTY Input Encoding Decision Flow

```mermaid
graph TD
    Input["TerminalKey Event\n(src/input/model.rs:73-88)"] --> IsText{"key.generated_text is Some?"}
    IsText -- "Yes" --> Text["encode_text_input"]
    IsText -- "No" --> IsReleaseAndNoEventTypes{"key.kind == Release AND !protocol.reports_event_types?"}
    IsReleaseAndNoEventTypes -- "Yes" --> EmptyBytes["Return empty Vec<u8>"]
    IsReleaseAndNoEventTypes -- "No" --> KittyFirst{"protocol.reports_all_keys() OR key.kind == Release"}
    
    KittyFirst -- "Yes" --> TryKitty["try_encode_csi_u(key, flags)"]
    TryKitty -- "Some(bytes)" --> Result["PTY Bytes"]
    TryKitty -- "None" --> TryText["encode_text_input(key)"]
    
    KittyFirst -- "No" --> TryText2["encode_text_input(key)"]
    
    TryText -- "Some(bytes)" --> Result
    TryText -- "None" --> TryKitty2["try_encode_csi_u(key, flags)"]
    
    TryText2 -- "Some(bytes)" --> Result
    TryText2 -- "None" --> TryKitty2
    
    TryKitty2 -- "Some(bytes)" --> Result
    TryKitty2 -- "None" --> Legacy["encode_legacy(key)"]
    
    Legacy --> Result
    EmptyBytes --> Result
```

- **Text input precedence:** If the `TerminalKey` has generated text, it is sent as-is, unless protocol demands physical key reporting.
- **Kitty protocol encoding:** Attempts to encode via the extended CSI-u format for full key event info.
- **Fallback:** Encodes legacy control sequences for simple keys and release events if Kitty encoding is unavailable or disallowed.
- **Release events:** Often produce no bytes unless the protocol is configured to report event types.

Sources: [src/input/model.rs:73-88](), [src/input/encode.rs:18-82]()

---

## Windows Virtual Terminal Input (VTI)

### Design Rationale

Windows consoles expose raw input events via Win32 APIs, unlike Unix which supply byte streams. Herdr:

- Uses a dedicated console input handle reader.
- Translates raw Windows console input records into semantic events.
- Batches and forwards these through async channels to the client event loop.

### Core Components

- `raw_console_reader_loop`: Runs on a blocking thread reading console input events [src/client/input/windows_vti.rs:19-66]().
- `WindowsInputMapper`: Converts raw input records into platform-agnostic input items.
- `WindowsInputPump`: Manages buffering and backpressure for input event groups.
- `WindowsInputHandoff`: Queues events for sending to the async main loop safely, handles backpressure, and merges redundant input records [src/client/input/windows_vti.rs:169-203]().

### Integration

- This input pipeline is automatically selected when console input processing is initialized on Windows terminals.
- Buffered events are converted to `ClientLoopEvent::StdinEvents` and submitted to the main client event loop [src/client/input/windows_vti.rs:197-200]().

Sources: [src/client/input/windows_vti.rs:19-66](), [src/client/input/windows_vti.rs:169-203]()

---

## Client Input Pipeline Integration

- On the client side, raw input bytes are read from stdin via `stdin_reader_loop` [src/client/input.rs:38-77]().
- On Unix, reads raw bytes and feeds `RawInputByteFramer` [src/client/input.rs:96-116]().
- On Windows, invokes `raw_console_reader_loop` with console handle [src/client/input.rs:51-61]().
- The framer buffers incomplete sequences, aggregates input events, and flushes them with appropriate timeouts.
- Events flow into the main event loop and are forwarded to the server as `ClientMessage::Input`.

Sources: [src/client/input.rs:38-77](), [src/client/input.rs:96-116]()

---

## Summary Diagram: Mapping System Names to Code Entities for Input Encoding

```mermaid
graph LR
    TerminalRawInput["Host Terminal Raw Bytes\n(src/client/input.rs)"] --> RawInputFramer["RawInputByteFramer & RawInputFramer\n(src/raw_input.rs)"]

    RawInputFramer --> RawInputEvents["RawInputEvent Enum\n(src/raw_input.rs:79-101)"]

    RawInputEvents --> ClientMessageInput["ClientMessage::Input\n(src/client/input.rs)"]

    ClientMessageInput --> ServerEventLoop["Server App Event Loop & Clients\n(src/server/clients.rs)"]

    ServerEventLoop --> PaneInputRouting["Pane Input Routing\n(src/server/clients.rs)"]

    PaneInputRouting --> EncodeTerminalKey["encode_terminal_key Function\n(src/input/encode.rs)"]

    EncodeTerminalKey --> PTYStdin["PTY Stdin Write (Child Process)"]

    subgraph WindowsInput
        raw_console_reader_loop["raw_console_reader_loop\n(src/client/input/windows_vti.rs:19-66)"]
        WindowsInputMapper["WindowsInputMapper Struct\n(src/client/input/windows_vti.rs)"]
        WindowsInputPump["WindowsInputPump Struct\n(src/client/input/windows_vti.rs)"]
        WindowsInputHandoff["WindowsInputHandoff Struct\n(src/client/input/windows_vti.rs)"]
    end

    TerminalRawInput -- Windows VTI --> raw_console_reader_loop
    raw_console_reader_loop --> WindowsInputMapper --> WindowsInputPump --> WindowsInputHandoff --> ClientMessageInput
```

Sources: [src/client/input.rs:38-77](), [src/raw_input.rs:104-172](), [src/input/encode.rs:18-82](), [src/client/input/windows_vti.rs:19-203](), [src/input/model.rs:73-88]()

---

## Appendix: Key Functions and Classes

| Component                           | Purpose                                                                   | File & Lines                 |
|-----------------------------------|---------------------------------------------------------------------------|------------------------------|
| `RawInputByteFramer`              | Buffer raw stdin bytes, detect complete input chunks and escape sequences | [src/raw_input.rs:104-172]()  |
| `RawInputFramer`                  | Higher-level framing, converts byte chunks to semantic `RawInputEvent`s    | [src/raw_input.rs:104-172]()  |
| `RawInputEvent` enum              | Represents parsed keyboard, mouse, paste, focus, and terminal events      | [src/raw_input.rs:79-101]()  |
| `encode_terminal_key`             | Encode `TerminalKey` into byte sequence for PTY depending on keyboard protocol | [src/input/encode.rs:18-82]() |
| `parse_kitty_key_sequence`        | Parse extended Kitty protocol keyboard sequences                          | [src/input/parse.rs:13-62]()  |
| `stdin_reader_loop`               | Dedicated thread reading stdin and dispatching raw bytes into client pipeline | [src/client/input.rs:38-77]() |
| `raw_console_reader_loop`         | Windows-specific raw console input loop                                  | [src/client/input/windows_vti.rs:19-66]() |
| `WindowsInputHandoff`             | Buffers and queues input events, handles backpressure                    | [src/client/input/windows_vti.rs:169-203]() |

---

This comprehensive input encoding and keyboard protocol stack ensures that herdr can accurately and efficiently process all terminal input forms, supporting both legacy and modern protocols across Unix and Windows platforms.

---

# Page: Agent Detection and Integration

# Agent Detection and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distribution/agent-detection/claude.toml](distribution/agent-detection/claude.toml)
- [distribution/agent-detection/codex.toml](distribution/agent-detection/codex.toml)
- [distribution/agent-detection/pi.toml](distribution/agent-detection/pi.toml)
- [docs/next/website/src/content/docs/agents.mdx](docs/next/website/src/content/docs/agents.mdx)
- [docs/next/website/src/content/docs/ja/agents.mdx](docs/next/website/src/content/docs/ja/agents.mdx)
- [docs/next/website/src/content/docs/ja/integrations.mdx](docs/next/website/src/content/docs/ja/integrations.mdx)
- [docs/next/website/src/content/docs/zh-cn/agents.mdx](docs/next/website/src/content/docs/zh-cn/agents.mdx)
- [docs/next/website/src/content/docs/zh-cn/integrations.mdx](docs/next/website/src/content/docs/zh-cn/integrations.mdx)
- [docs/versions/0.9.2/website/src/content/docs/agents.mdx](docs/versions/0.9.2/website/src/content/docs/agents.mdx)
- [docs/versions/0.9.2/website/src/content/docs/ja/agents.mdx](docs/versions/0.9.2/website/src/content/docs/ja/agents.mdx)
- [docs/versions/0.9.2/website/src/content/docs/zh-cn/agents.mdx](docs/versions/0.9.2/website/src/content/docs/zh-cn/agents.mdx)
- [src/config/sound.rs](src/config/sound.rs)
- [src/detect/manifest.rs](src/detect/manifest.rs)
- [src/detect/manifest/tests.rs](src/detect/manifest/tests.rs)
- [src/detect/manifests/claude.toml](src/detect/manifests/claude.toml)
- [src/detect/manifests/codex.toml](src/detect/manifests/codex.toml)
- [src/detect/manifests/pi.toml](src/detect/manifests/pi.toml)
- [src/detect/mod.rs](src/detect/mod.rs)

</details>



Herdr is designed to orchestrate multiple AI coding agents simultaneously by tracking their lifecycle and operational state directly within terminal panes. The system identifies which panes contain AI coding agents, monitors their status (`idle`, `working`, or `blocked`), and aggregates this information up to the workspace level. This design enables efficient multi-agent workflows by allowing users to focus on the panes requiring attention rather than manually polling all terminals [docs/next/website/src/content/docs/agents.mdx:6-8]().

Detection and tracking are managed through two complementary mechanisms:

- **Screen Heuristics and Detection Manifests:** Pattern matching against terminal buffer snapshots to infer agent state when official integrations are not present or unavailable [docs/next/website/src/content/docs/agents.mdx:16-45]().
- **Official Agent Integrations:** Lifecycle hooks and metadata reporting APIs, which offer authoritative and higher-fidelity state tracking [docs/next/website/src/content/docs/agents.mdx:46-56]().

This page provides a high-level overview of how Herdr identifies and integrates with AI coding agents. Detailed implementation and usage are delegated to child pages.

---

### Agent State Model

Central to agent tracking is the `AgentState` enum defined in `src/detect/mod.rs`. It classifies the current state of an agent's terminal pane into four possible states:

| State     | Description                                                      |
|-----------|------------------------------------------------------------------|
| `Idle`    | Agent has completed processing; prompt is visible and waiting.  |
| `Working` | Agent is actively processing or working on a task.              |
| `Blocked` | Agent is waiting for human input, blocked on a response.        |
| `Unknown` | Pane is a plain shell or an unrecognized program.               |

These states form the basis for UI notifications, wait conditions, and aggregated workspace status [src/detect/mod.rs:11-20](), [docs/next/website/src/content/docs/agents.mdx:12-13]().

Herdr centralizes agent state arbitration to reconcile potentially conflicting signals from screen heuristics and lifecycle hook integrations. Screen heuristics read the live bottom portion of a terminal pane's buffer and apply TOML manifest rules via `AgentManifest`, while official lifecycle hooks and socket APIs (`pane.report_agent`) provide direct, authoritative status updates [src/detect/manifest.rs:140-151](), [docs/next/website/src/content/docs/zh-cn/agents.mdx:148-154]().

#### Diagram: Agent Detection and Arbitration Flow

Title: Agent Detection and Arbitration Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["UserInteraction"]
        AgentAction["AgentStartsWorkOrBlocks"]
    end

    subgraph "Code Entity Space"
        PTY["PTYBufferLiveBottom"]
        Proc["ForegroundProcessGroup"]

        Manifest["AgentManifestTOML"]
        Heuristics["AgentDetectionLogicSrcDetectModRs"]
        
        Hooks["OfficialLifecycleHooks"]
        API["SocketApiPaneReportAgent"]

        TermState["TerminalStateArbitration"]
        Effective["EffectivePresentationUIState"]
    end

    User --> AgentAction
    AgentAction --> PTY
    AgentAction --> Proc
    
    PTY --> Manifest
    Proc --> Heuristics
    Manifest --> Heuristics
    
    Heuristics -- "AgentDetection" --> TermState
    Hooks -- "HookAuthority" --> TermState
    API -- "AgentMetadataReport" --> TermState
    
    TermState --> Effective
```

Sources: [src/detect/mod.rs:24-39](), [src/detect/manifest.rs:140-151](), [docs/next/website/src/content/docs/agents.mdx:41-45]()

---

### Screen Heuristics and Detection Manifests

When lifecycle hooks or explicit state reports are unavailable, Herdr falls back to screen heuristics to detect agent presence and state. This process periodically samples live terminal buffer text and matches it against rules defined in TOML detection manifests parsed by `AgentManifest` [src/detect/manifest.rs:140-151]().

Detection manifests are bundled within Herdr and can be updated automatically from remote sources or overridden locally via the platform config directory (`~/.config/herdr/agent-detection/<agent>.toml`) [docs/next/website/src/content/docs/agents.mdx:84-95](). Active manifests support hot-reloading and immediate server update commands.

For comprehensive technical details, see the child page: [Screen Heuristics and Detection Manifests](#4.1).

Sources: [src/detect/mod.rs:1-7](), [src/detect/manifest.rs:140-151](), [docs/next/website/src/content/docs/agents.mdx:84-95]()

---

### Official Agent Integrations

For a more reliable and feature-rich tracking experience, Herdr supports official integrations with many popular coding agents. These integrations provide lifecycle hooks and scripts (shell, JavaScript, Python, etc.) that interact with Herdr's API, continuously reporting agent state and session identifiers explicitly [docs/next/website/src/content/docs/ja/integrations.mdx:60-67]().

Features include versioned installation commands (`herdr integration install <name>`), support for custom metadata tokens, and state versioning for agents such as Claude, Codex, OpenCode, Pi, Kimi, Hermes, and Grok [docs/next/website/src/content/docs/ja/integrations.mdx:10-34]().

For details on setup, lifecycle hooks, assets, and agent versioning, see the child page: [Official Agent Integrations](#4.2).

Sources: [docs/next/website/src/content/docs/agents.mdx:16-45](), [docs/next/website/src/content/docs/ja/integrations.mdx:1-70]()

---

### Agent Session Resume

Herdr supports restoring agent sessions after server restarts by tracking session identifiers and paths reported by agents or integrations. Agents report `agent_session_id` or `agent_session_path`, which Herdr records in persistence structures to construct an `AgentResumePlan` [docs/next/website/src/content/docs/agents.mdx:46-58]().

This plan generates the exact command-line arguments required to resume the agent in its original conversational context, ensuring seamless restoration when configured via `resume_agents_on_restore` [docs/next/website/src/content/docs/ja/integrations.mdx:60-63]().

#### Diagram: Agent Session Resume Mapping

Title: Agent Session Resume Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        Persisted["PersistedAgentSession"]
        SessionRef["AgentSessionRef"]
        Plan["AgentResumePlan"]
        
        Persisted -->|contains| SessionRef
        SessionRef -->|inputs to| Plan
    end

    subgraph "Natural Language Space"
        Claude["claudeResumeArgv"]
        Pi["piSessionArgv"]
        Copilot["copilotResumeArgv"]
    end

    Plan -->|generatesArgv| Claude
    Plan -->|generatesArgv| Pi
    Plan -->|generatesArgv| Copilot
```

Sources: [docs/next/website/src/content/docs/agents.mdx:50-51]()

For more on session tracking structures, validation, and resume argument rules, consult the child page: [Agent Session Resume](#4.3).

---

## Summary and Navigation

The **Agent Detection and Integration** subsystem of Herdr ensures robust identification, monitoring, and lifecycle management of AI coding agents running in real terminal panes. It balances heuristic screen pattern detection against official integration hooks, while enabling session persistence and multi-agent workflows [docs/next/website/src/content/docs/agents.mdx:6-15]().

To dive deeper, explore the following child pages:

- [Screen Heuristics and Detection Manifests](#4.1) — Covers terminal buffer scanning, TOML-based detection manifests, hot-reloading, and manifest update systems [docs/next/website/src/content/docs/agents.mdx:84-95]().
- [Official Agent Integrations](#4.2) — Details lifecycle hooks for major agents, asset management, `pane.report_agent` API usage, and versioning [docs/next/website/src/content/docs/ja/integrations.mdx:1-67]().
- [Agent Session Resume](#4.3) — Explains agent session ID/path tracking, `AgentResumePlan` construction, and restore configuration [docs/next/website/src/content/docs/agents.mdx:58-61]().

---

Sources:  
[src/detect/mod.rs:1-122](), [src/detect/manifest.rs:1-151](), [docs/next/website/src/content/docs/agents.mdx:6-95]()

---

# Page: Screen Heuristics and Detection Manifests

# Screen Heuristics and Detection Manifests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distribution/agent-detection/antigravity.toml](distribution/agent-detection/antigravity.toml)
- [distribution/agent-detection/claude.toml](distribution/agent-detection/claude.toml)
- [distribution/agent-detection/codex.toml](distribution/agent-detection/codex.toml)
- [distribution/agent-detection/grok.toml](distribution/agent-detection/grok.toml)
- [distribution/agent-detection/pi.toml](distribution/agent-detection/pi.toml)
- [scripts/agent_detection_manifest_check.py](scripts/agent_detection_manifest_check.py)
- [scripts/test_agent_detection_manifest_check.py](scripts/test_agent_detection_manifest_check.py)
- [src/config/sound.rs](src/config/sound.rs)
- [src/detect/manifest.rs](src/detect/manifest.rs)
- [src/detect/manifest/tests.rs](src/detect/manifest/tests.rs)
- [src/detect/manifest_update.rs](src/detect/manifest_update.rs)
- [src/detect/manifests/antigravity.toml](src/detect/manifests/antigravity.toml)
- [src/detect/manifests/claude.toml](src/detect/manifests/claude.toml)
- [src/detect/manifests/codex.toml](src/detect/manifests/codex.toml)
- [src/detect/manifests/grok.toml](src/detect/manifests/grok.toml)
- [src/detect/manifests/pi.toml](src/detect/manifests/pi.toml)
- [src/detect/mod.rs](src/detect/mod.rs)
- [src/pane/agent_detection.rs](src/pane/agent_detection.rs)
- [src/pane/terminal/windows_recent_fallback.rs](src/pane/terminal/windows_recent_fallback.rs)

</details>



Herdr employs a sophisticated heuristic engine to detect the state of AI coding agents (e.g., Claude Code, Codex, GitHub Copilot) running within terminal panes. Because most terminal-based agents do not provide official lifecycle hooks, Herdr uses a combination of foreground process group scanning, live terminal tail pattern matching, and OSC sequence tracking to determine if an agent is `Idle`, `Working`, or `Blocked` (waiting for user input).

Sources: `[src/detect/mod.rs:1-4]()`, `[src/pane/agent_detection.rs:1-14]()`

---

## Agent Identification and State Architecture

The detection system identifies agents primarily through the active foreground process, then refines the agent's internal operational state by inspecting the terminal screen buffer against rules defined in TOML manifests.

### Core Types and States

- **`AgentState`**: Represents the primary states tracked by the system: `Idle`, `Working`, `Blocked`, and `Unknown`. This enumeration captures the agent's lifecycle phase in the pane `[src/detect/mod.rs:9-20]`.

- **`AgentDetection`**: Encapsulates the screen-derived agent state alongside metadata flags such as `skip_state_update`, and visibility markers like `visible_idle`, `visible_blocker`, and `visible_working`. This struct forms the primary detection outcome for a pane `[src/detect/mod.rs:23-39]`.

- **`Agent`**: Enumeration of supported AI agents, e.g., `Pi`, `Claude`, `Codex`, `GithubCopilot`, `OpenCode`, and others. Utilities like `agent_label()` and `interactive_agent_executable()` simplify managing agent-specific behavior `[src/detect/mod.rs:41-186]`.

### Detection Entity Mapping

The diagram below visualizes the bridging between natural language concepts and internal code entities handling detection:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Agent State Classification"]
        B["Process Foreground Job"]
        C["Screen Pattern Rules"]
    end

    subgraph "CodeEntitySpace"
        A1["AgentState"]
        B1["Agent"]
        C1["AgentManifest"]
        D1["AgentDetection"]
    end

    A --- A1
    B --- B1
    C --- C1
    A1 --- D1
    C1 --- D1
```

Sources: `[src/detect/mod.rs:9-39]()`, `[src/detect/mod.rs:43-67]()`, `[src/detect/mod.rs:183-215]()`

---

## Manifest Rules, Regions, and Logical Gates

Manifests in Herdr are TOML files that formally define how to parse and interpret terminal content for specific agents. This design enables flexible, data-driven detection without requiring constant binary updates.

### Manifest Structure

Each `AgentManifest` consists of the agent metadata and an ordered list of `ManifestRule` entries specifying pattern-matching heuristics to infer agent state `[src/detect/manifest.rs:139-151]()`.

| Field | Description | Source Example |
|---|---|---|
| `id` | Unique agent identifier string (e.g., `"claude"`, `"codex"`) | `[src/detect/manifests/claude.toml:1-1]()` |
| `version` | Manifest version string (dotted numeric) for update/version control | `[src/detect/manifests/claude.toml:2-2]()` |
| `min_engine_version` | Engine compatibility integer (prevents loading on unsupported engine versions) | `[src/detect/manifests/claude.toml:3-3]()` |
| `rules` | Array of rules defining conditions, priority, regions, and expected states | `[src/detect/manifests/claude.toml:6-210]()` |

Each rule specifies:

- `state`: The `ManifestState` assigned if the rule matches (`idle`, `working`, `blocked`, or `unknown`) `[src/detect/manifest.rs:216-223]()`.
- `priority`: Integer value determining evaluation order, with higher values taking precedence `[src/detect/manifests/claude.toml:7-10]()`.
- `region`: The area of the terminal screen to scan, e.g., `osc_title`, `whole_recent`, `bottom_non_empty_lines(20)`, etc. `[src/detect/manifests/claude.toml:7-20]()`.
- `contains`: Literal substring match criteria `[src/detect/manifest.rs:177-177]()`.
- `regex`: Regular expression criteria matched against the target region `[src/detect/manifest.rs:178-179]()`.
- `line_regex`: Regular expressions applied line-by-line `[src/detect/manifest.rs:180-181]()`.
- Visibility flags such as `visible_blocker`, `visible_idle`, and `visible_working` indicate whether detection triggers user-visible UI state changes or overlays `[src/detect/manifest.rs:163-167]()`.
- `skip_state_update`: Prevents modifying overall agent state if certain soft UI elements (e.g., transcripts) are detected `[src/detect/manifests/claude.toml:65-70]()`.

### Logic Gates

Detection rules support complex nested boolean logic gates enabling fine-grained pattern composition via `ManifestGate` and `CompiledGate` structures `[src/detect/manifest.rs:184-214]()`:

- `any`: Match if any nested subcondition succeeds.
- `all`: Match only if all nested subconditions succeed.
- `not`: Negate matches for specified patterns.

### Manifest Evaluation Flow

Processing an input involves:

1. Constructing a `DetectionInput` from the live terminal `screen` string plus any OSC title/progress metadata `[src/detect/manifest.rs:21-25]()`.
2. Retrieving a compiled `LoadedManifest` for the detected agent.
3. Sequentially evaluating `CompiledRule`s which hold compiled regex caches and gate structures `[src/detect/manifest.rs:124-214]()`.
4. Producing `EvaluatedRule` structs with `matched` boolean and evidence for each rule `[src/detect/manifest.rs:102-109]()`.
5. Aggregating results into a final `AgentDetection` reflecting state, matched rule, and visibility metadata.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S1["LiveTerminalScreenAndOSCMetadata"]
    end

    subgraph "CodeEntitySpace"
        S1 --> EI["DetectionInput"]
        EI --> LC["LoadedManifest"]
        LC --> RG["CompiledRule"]
        RG -->|evaluate| GateEval["CompiledGate"]
        GateEval -- Yes --> ER["EvaluatedRule"]
        ER --> AD["AgentDetection"]
    end
```

Sources: `[src/detect/manifest.rs:20-47]()`, `[src/detect/manifest.rs:124-214]()`, `[src/detect/manifest/tests.rs:42-88]()`

---

## Hysteresis, Scan Optimization, and Transition Decisions

To avoid spurious flickering transitions between states (e.g., rapid `Working`→`Idle` toggling due to slow spinner updates), Herdr implements hysteresis and optimization in its detection pipeline.

### Pending Idle Confirmation

The `PendingIdleConfirmation` struct manages a grace window for transitions from `Working` to `Idle`. When conditions lack explicit visible idle signals, it holds back the state change until:

- A configured number of idle confirmations have occurred (`AGENT_PENDING_IDLE_CONFIRMATIONS`)
- Or a hard time cap expires (`AGENT_PENDING_IDLE_CAP`)

This ensures stability in the UI and avoids jitter when the agent rapidly updates spinner states `[src/pane/agent_detection.rs:23-78]()`.

Parameters:

- `AGENT_PENDING_IDLE_RECHECK`: Polling interval for idle rechecks (100ms) `[src/pane/agent_detection.rs:5-6]()`
- `AGENT_PENDING_IDLE_CAP`: Maximum grace period before forcing idle (700ms) `[src/pane/agent_detection.rs:8-9]()`
- `AGENT_PENDING_IDLE_CONFIRMATIONS`: Number of confirmation ticks required (3) `[src/pane/agent_detection.rs:7-7]()`

### Idle Screen Scan Skipping

To reduce CPU usage during steady-state idle detection, `should_skip_idle_screen_scan()` compares the pane's current content sequence number with the last scanned sequence. If unchanged and other agent conditions are stable, screen scanning is bypassed `[src/pane/agent_detection.rs:80-105]()`.

### Stable Visible Signal Refresh

Some UI blocker states require periodic re-publishing to ensure external UI glimpses stay synchronized, especially in client-server environments. The `stable_visible_signal_refresh_due()` function triggers a heartbeat refresh after a defined interval (`STABLE_VISIBLE_SIGNAL_REFRESH`, 800ms) when a blocker state remains unchanged `[src/pane/agent_detection.rs:10-11]()`.

### Transition Decision Pipeline

The `should_publish_detection_update()` function combines these heuristics and flags to decide if detection updates should be published or suppressed, based on prior state, idle confirmation, agent changes, process exits, and timed refresh conditions `[src/pane/agent_detection.rs:184-198]()`.

Sources: `[src/pane/agent_detection.rs:1-209]()`

---

## Manifest Management, Versioning, and Validation

Herdr manages its agent detection manifests via a layered configuration architecture enabling updates and overrides without recompiling the binary.

### Loading Tiers

1. **Bundled Manifests**: Default manifests compiled into the binary, shipped inside `src/detect/manifests` or the `distribution/agent-detection` directory `[scripts/agent_detection_manifest_check.py:15-16]()`.

2. **Remote Manifests**: Updated TOML manifests fetched from a remote catalog URL, stored and cached in the platform's user state directory `[src/detect/manifest_update.rs:16-197]()`.

3. **Local Overrides**: User-supplied TOML files taking the highest precedence, allowing customized fixes or filtering.

### Manifest Validation Script

To ensure correctness of bundled and published manifests, Herdr includes a validation test harness script (`scripts/agent_detection_manifest_check.py`) that checks TOML syntax, allowed schema fields, region specifiers (`REGION_RE`), and engine version bounds against `src/detect/manifest_update.rs` `[scripts/agent_detection_manifest_check.py:1-161]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        MFile["ManifestTOMLFiles"]
    end

    subgraph "CodeEntitySpace"
        MFile --> Val["agent_detection_manifest_check.py"]
        Val --> Engine["manifest_update.rs"]
        Engine --> Runtime["reload_manifests"]
    end
```

Sources: `[src/detect/manifest.rs:50-72]()`, `[src/detect/manifest_update.rs:1-197]()`, `[scripts/agent_detection_manifest_check.py:1-161]()`

---

# Page: Official Agent Integrations

# Official Agent Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/add-herdr-support.mdx](docs/next/website/src/content/docs/add-herdr-support.mdx)
- [docs/next/website/src/content/docs/integrations.mdx](docs/next/website/src/content/docs/integrations.mdx)
- [docs/next/website/src/content/docs/ja/add-herdr-support.mdx](docs/next/website/src/content/docs/ja/add-herdr-support.mdx)
- [docs/next/website/src/content/docs/session-state.mdx](docs/next/website/src/content/docs/session-state.mdx)
- [docs/next/website/src/content/docs/zh-cn/add-herdr-support.mdx](docs/next/website/src/content/docs/zh-cn/add-herdr-support.mdx)
- [docs/versions/0.9.2/website/src/content/docs/add-herdr-support.mdx](docs/versions/0.9.2/website/src/content/docs/add-herdr-support.mdx)
- [docs/versions/0.9.2/website/src/content/docs/ja/add-herdr-support.mdx](docs/versions/0.9.2/website/src/content/docs/ja/add-herdr-support.mdx)
- [docs/versions/0.9.2/website/src/content/docs/zh-cn/add-herdr-support.mdx](docs/versions/0.9.2/website/src/content/docs/zh-cn/add-herdr-support.mdx)
- [src/agent_resume.rs](src/agent_resume.rs)
- [src/cli/integration.rs](src/cli/integration.rs)
- [src/integration/actions.rs](src/integration/actions.rs)
- [src/integration/assets/claude/herdr-agent-state.ps1](src/integration/assets/claude/herdr-agent-state.ps1)
- [src/integration/assets/claude/herdr-agent-state.sh](src/integration/assets/claude/herdr-agent-state.sh)
- [src/integration/assets/copilot/herdr-agent-state.ps1](src/integration/assets/copilot/herdr-agent-state.ps1)
- [src/integration/assets/copilot/herdr-agent-state.sh](src/integration/assets/copilot/herdr-agent-state.sh)
- [src/integration/assets/droid/herdr-agent-state.ps1](src/integration/assets/droid/herdr-agent-state.ps1)
- [src/integration/assets/droid/herdr-agent-state.sh](src/integration/assets/droid/herdr-agent-state.sh)
- [src/integration/assets/herdr-agent-state.test.ts](src/integration/assets/herdr-agent-state.test.ts)
- [src/integration/assets/kimi/herdr-agent-state.ps1](src/integration/assets/kimi/herdr-agent-state.ps1)
- [src/integration/assets/kimi/herdr-agent-state.sh](src/integration/assets/kimi/herdr-agent-state.sh)
- [src/integration/assets/omp/herdr-agent-state.ts](src/integration/assets/omp/herdr-agent-state.ts)
- [src/integration/assets/opencode/herdr-agent-state.js](src/integration/assets/opencode/herdr-agent-state.js)
- [src/integration/assets/opencode/herdr-agent-state.test.ts](src/integration/assets/opencode/herdr-agent-state.test.ts)
- [src/integration/assets/opencode/herdr-tui-session.js](src/integration/assets/opencode/herdr-tui-session.js)
- [src/integration/assets/opencode/herdr-tui-session.test.ts](src/integration/assets/opencode/herdr-tui-session.test.ts)
- [src/integration/assets/opencode/tui.js](src/integration/assets/opencode/tui.js)
- [src/integration/assets/pi/herdr-agent-state.ts](src/integration/assets/pi/herdr-agent-state.ts)
- [src/integration/assets/qodercli/herdr-agent-state.ps1](src/integration/assets/qodercli/herdr-agent-state.ps1)
- [src/integration/assets/qodercli/herdr-agent-state.sh](src/integration/assets/qodercli/herdr-agent-state.sh)
- [src/integration/config_edit.rs](src/integration/config_edit.rs)
- [src/integration/env.rs](src/integration/env.rs)
- [src/integration/mod.rs](src/integration/mod.rs)
- [src/integration/opencode_config.rs](src/integration/opencode_config.rs)
- [src/integration/registry.rs](src/integration/registry.rs)
- [src/integration/targets.rs](src/integration/targets.rs)
- [src/integration/tests.rs](src/integration/tests.rs)
- [src/integration/types.rs](src/integration/types.rs)
- [src/terminal/state.rs](src/terminal/state.rs)
- [tests/cli/sessions.rs](tests/cli/sessions.rs)

</details>



## Purpose and Scope

This page details the lifecycle hooks and native integration assets that `herdr` installs for official AI coding agents, including Claude, Codex, OpenCode, Pi, Kimi, Hermes, and Grok. These integrations provide enhanced process tracking, authoritative lifecycle state reporting (`idle`, `working`, `blocked`), and native session identity for session resumption after server restarts. The integrations are composed of shell scripts, JavaScript/TypeScript plugins, and Python assets that communicate with `herdr` via the local JSON-RPC socket API [src/integration/mod.rs:1-192]().

Sources: [src/integration/mod.rs:1-192]()

## Integration Architecture

`herdr` integrations hook into the agent's runtime environment to report lifecycle state and session identity via JSON-RPC socket API methods implemented in `herdr`'s headless server:

- `pane.report_agent`: Reports lifecycle states such as `idle`, `working`, and `blocked` [src/integration/assets/omp/herdr-agent-state.ts:167-180]().
- `pane.report_agent_session`: Reports native session identity for session resumption [src/agent_resume.rs:118-133]().

These hooks and plugins transmit messages over domain sockets or named pipes. The server tracks this authority inside `TerminalState` and `HookAuthority` [src/terminal/state.rs:17-26]().

```mermaid
title "Agent Integration Data Flow"
graph TD
  subgraph "AgentProcessSpace"
    A["AgentProcess"]
    B["Herdr Hook/Plugin"]
  end
  subgraph "HerdrServer"
    C["HeadlessServer Domain Socket JSON-RPC"]
    D["TerminalState HookAuthority"]
    E["TerminalState PersistedAgentSession"]
    F["TUI Sidebar Update"]
    G["SessionSnapshot Persistence"]
  end

  A -->| "Triggers hook" | B
  B -->| "Reports via JSON-RPC" | C
  C --> D
  C --> E
  D --> F
  E --> G
```

Sources: [src/integration/assets/pi/herdr-agent-state.ts:105-147](), [src/integration/assets/opencode/herdr-agent-state.js:105-123](), [src/terminal/state.rs:17-26]()

## Integration Types and Supported Agents

`herdr` classifies official integrations into two main types based on report authority:

| Integration Type | Description | Supported Agents |
| --- | --- | --- |
| **Lifecycle Authority** | Reports authoritative lifecycle states (`idle`, `working`, `blocked`). `herdr` disables screen detection fallback when these are active. | Pi, OMP, Kimi Code CLI, OpenCode, Kilo Code CLI, MastraCode [docs/next/website/src/content/docs/integrations.mdx:60-63]() |
| **Session Identity** | Reports native session IDs for reliable session resumption. Lifecycle state falls back to screen detection. | Claude Code, Codex, GitHub Copilot CLI, Devin CLI, Droid, Qoder CLI, Cursor Agent CLI, Hermes Agent, Antigravity CLI, Grok CLI [docs/next/website/src/content/docs/integrations.mdx:60-64]() |

Sources: [docs/next/website/src/content/docs/integrations.mdx:60-64]()

## Implementation Mechanisms

### 1. Shell Hooks (`.sh` / `.ps1`)

Many agents support lifecycle reporting via shell hook scripts installed into their configuration directories. These scripts invoke embedded Python or shell code to report lifecycle state or session data to `herdr` through the socket API.

- **Claude Code:** Installs `herdr-agent-state.sh` (or `.ps1` on Windows) in `${CLAUDE_CONFIG_DIR}/hooks` and updates `settings.json`. The hook reports session identity on `SessionStart` [src/integration/targets.rs:124-158](), [src/integration/assets/claude/herdr-agent-state.sh:1-100]().
- **Codex:** Installs hooks updating `hooks.json` and `config.toml` to ensure execution on lifecycle events [src/integration/targets.rs:160-177](), [src/integration/assets/codex/herdr-agent-state.sh:1-98]().
- **Kimi Code CLI:** Injects a TOML configuration block into `~/.kimi-code/config.toml` delimited by markers `KIMI_CONFIG_BLOCK_BEGIN` and `KIMI_CONFIG_BLOCK_END` [src/integration/mod.rs:75-76]().

```mermaid
title "Shell Hook Installation and Reporting"
sequenceDiagram
    participant HerdrCLI as "herdr integration CLI"
    participant FS as "Agent Config Files"
    participant Agent as "Agent Process"
    participant Socket as "Herdr JSON-RPC Socket"

    HerdrCLI->>FS: "Write hook scripts and update config files"
    Agent-->>FS: "Load config and execute hook on lifecycle events"
    Agent->>Socket: "JSON-RPC report pane.report_agent / pane.report_agent_session"
    Socket->>HerdrCLI: "Process reports, update state and session"
```

Sources: [src/integration/mod.rs:31-76](), [src/integration/targets.rs:124-177](), [src/integration/assets/codex/herdr-agent-state.sh:1-98]()

### 2. JavaScript / TypeScript Plugins

For agents supporting extension systems, `herdr` installs JavaScript or TypeScript plugins that subscribe to agent events.

- **Pi and OMP:** Installs TypeScript extension assets (`herdr-agent-state.ts` and `herdr-omp-agent-state.ts`). Registers event listeners for session and state updates, handling debounce and retries [src/integration/assets/pi/herdr-agent-state.ts:1-239](), [src/integration/assets/omp/herdr-agent-state.ts:1-221]().
- **OpenCode and Kilo:** Installs JavaScript plugins (`herdr-agent-state.js`) tracking nested child sessions to correctly attribute root session IDs [src/integration/assets/opencode/herdr-agent-state.js:1-216]().

Sources: [src/integration/mod.rs:36-65](), [src/integration/assets/pi/herdr-agent-state.ts:1-239](), [src/integration/assets/opencode/herdr-agent-state.js:1-216]()

## Session Resume and Lifecycle Reporting

When an agent reports a session ID via `pane.report_agent_session`, `herdr` constructs an `AgentSessionRef` and persists it. On server restart, if `resume_agents_on_restore` is enabled, `herdr` generates an `AgentResumePlan` to re-invoke the agent process with the correct arguments [src/agent_resume.rs:118-211](), [docs/next/website/src/content/docs/session-state.mdx:73-84]().

```mermaid
title "Natural Language to Code Entity Mapping - Session Restore & State"
classDiagram
    class IntegrationTarget {
      <<enumeration>>
      Pi
      Claude
      Codex
      Kimi
      OpenCode
    }
    class AgentSessionRef {
      +AgentSessionRefKind kind
      +String value
    }
    class AgentResumePlan {
      +String agent
      +Vec~String~ argv
      +String dedupe_key
    }
    class TerminalState {
      +Option~HookAuthority~ hook_authority
      +Option~PersistedAgentSession~ persisted_agent_session
      +Option~AgentResumePlan~ pending_agent_resume_plan
    }
    class HookAuthority {
      +String source
      +String agent_label
      +AgentState state
      +Option~AgentSessionRef~ session_ref
    }
    class PersistedAgentSession {
      +String source
      +String agent
      +AgentSessionRef session_ref
    }

    IntegrationTarget --> AgentResumePlan : "maps to argv via plan()"
    AgentSessionRef --> AgentResumePlan : "constructs"
    HookAuthority --> AgentSessionRef : "contains active"
    PersistedAgentSession --> AgentSessionRef : "contains restored"
    TerminalState --> HookAuthority : "tracks live"
    TerminalState --> PersistedAgentSession : "persists"
    TerminalState --> AgentResumePlan : "schedules"
```

Sources: [src/agent_resume.rs:9-211](), [src/terminal/state.rs:129-165]()

## Versioning and Compatibility

Each integration declares a version constant embedded in asset files or shell hooks. `herdr` compares installed integration versions against bundled constants [src/integration/mod.rs:36-190]().

| Agent | Integration Version | Resume Command Syntax |
| --- | --- | --- |
| Pi | `9` [src/integration/mod.rs:38]() | `pi --session <path-or-id>` [docs/next/website/src/content/docs/session-state.mdx:92]() |
| OMP | `10` [src/integration/mod.rs:41]() | `omp --resume=<path-or-id>` [docs/next/website/src/content/docs/session-state.mdx:94]() |
| Claude Code | `11` [src/integration/mod.rs:52]() | `claude --resume <id>` [docs/next/website/src/content/docs/session-state.mdx:95]() |
| Codex | `10` [src/integration/mod.rs:63]() | `codex resume <id>` [docs/next/website/src/content/docs/session-state.mdx:96]() |
| OpenCode | `13` [src/integration/mod.rs:187]() | `opencode --session <id>` |

Sources: [src/integration/mod.rs:36-190](), [docs/next/website/src/content/docs/session-state.mdx:88-104]()

## Environment Variables for Integrations

`herdr` injects environment variables into every pane environment to enable lifecycle hooks and plugins to communicate with the server [src/integration/env.rs:18-21]():

| Variable | Description |
| --- | --- |
| `HERDR_PANE_ID` | Unique pane identifier [src/integration/env.rs:20]() |
| `HERDR_SOCKET_PATH` | Path or named pipe endpoint for JSON-RPC socket |
| `HERDR_ENV` | Signal set to `1` indicating a `herdr` environment |

Sources: [src/integration/env.rs:18-21](), [src/integration/assets/pi/herdr-agent-state.ts:10-19]()

## Summary Diagram: Official Integrations and Code Mapping

```mermaid
flowchart TB
  subgraph "Natural Language Agent Space"
    PiAgent["Pi"]
    OmpAgent["OMP"]
    ClaudeAgent["Claude Code"]
    CodexAgent["Codex"]
    KimiAgent["Kimi Code"]
    OpenCodeAgent["OpenCode"]
  end

  subgraph "Code Entity Space"
    Mod["src/integration/mod.rs"]
    Targets["src/integration/targets.rs"]
    Assets["src/integration/assets/"]
    PiInstall["install_pi()"]
    OmpInstall["install_omp()"]
    ClaudeInstall["install_claude()"]
    CodexInstall["install_codex()"]
    OpenCodeInstall["install_opencode()"]
  end

  PiAgent --> PiInstall
  OmpAgent --> OmpInstall
  ClaudeAgent --> ClaudeInstall
  CodexAgent --> CodexInstall
  OpenCodeAgent --> OpenCodeInstall

  PiInstall --> Mod
  OmpInstall --> Mod
  ClaudeInstall --> Mod
  CodexInstall --> Mod
  OpenCodeInstall --> Mod

  PiInstall --> Assets
  OmpInstall --> Assets
  ClaudeInstall --> Assets
  CodexInstall --> Assets
  OpenCodeInstall --> Assets
```

Sources: [src/integration/mod.rs:1-190](), [src/integration/targets.rs:1-162](), [src/integration/assets/pi/herdr-agent-state.ts:1-239]()

---

# Page: Agent Session Resume

# Agent Session Resume

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/integrations.mdx](docs/next/website/src/content/docs/integrations.mdx)
- [docs/next/website/src/content/docs/session-state.mdx](docs/next/website/src/content/docs/session-state.mdx)
- [src/agent_resume.rs](src/agent_resume.rs)
- [src/app/agent_resume.rs](src/app/agent_resume.rs)
- [src/app/theme_sync.rs](src/app/theme_sync.rs)
- [src/cli/integration.rs](src/cli/integration.rs)
- [src/integration/config_edit.rs](src/integration/config_edit.rs)
- [src/integration/mod.rs](src/integration/mod.rs)
- [src/integration/tests.rs](src/integration/tests.rs)
- [src/terminal/state.rs](src/terminal/state.rs)

</details>



Agent Session Resume is the subsystem responsible for restoring AI coding agent conversations across server restarts. Unlike standard terminal panes which reinitialize as fresh interactive shells upon server reboot, agent-aware panes re-invoke the agent binary using specialized arguments (`argv`) to resume a preserved conversation, provided a valid native session reference was captured prior to server shutdown [docs/next/website/src/content/docs/session-state.mdx:48-57]().

## Purpose and Scope

This page documents how `herdr` tracks `agent_session_id` and `agent_session_path`, the implementation of the `AgentResumePlan` struct for conversation restoration after server restarts, and the `resume_agents_on_restore` configuration option [docs/next/website/src/content/docs/session-state.mdx:48-57](). It covers data flows, core functions, struct definitions, and official version requirements for integration-based session continuity.

Sources: [docs/next/website/src/content/docs/session-state.mdx:48-57]()

---

## Core Mechanisms

`herdr` distinguishes between standard layout snapshot restoration and native agent session resume. While a snapshot reconstructs workspaces, tabs, panes, and working directories (`cwd`), the Agent Session Resume path targets the re-execution of agent binaries with session-persisting arguments [docs/next/website/src/content/docs/session-state.mdx:31-35]().

### Agent Session Identifiers and References

Session references are tracked using the `AgentSessionRef` structure defined in `src/agent_resume.rs` [src/agent_resume.rs:10-14](). Two primary kinds of session references are supported via `AgentSessionRefKind`:

1.  **`AgentSessionRefKind::Id`**: A string-based unique identifier (e.g., UUID or hash) representing an agent's internal session ID [src/agent_resume.rs:17-21]().

2.  **`AgentSessionRefKind::Path`**: A file system path pointing to a session store or state database used by the agent for session persistence [src/agent_resume.rs:17-21]().

The system includes strict validation on session IDs and paths for length and allowable characters, enforcing maximum limits (`MAX_SESSION_ID_LEN = 512`, `MAX_SESSION_PATH_LEN = 4096`) and content rules to prevent invalid resume commands [src/agent_resume.rs:5-8](), [src/agent_resume.rs:58-88]().

The `AgentSessionRef` type includes constructors `id()` and `path()` returning options after validation, encapsulating source safety [src/agent_resume.rs:98-114]().

Sources: [src/agent_resume.rs:5-114]()

---

### The `AgentResumePlan` Struct

The main unit representing a resume operation is the `AgentResumePlan` struct, which contains:

- `agent`: the agent name as a string identifier.
- `argv`: the command argument vector designed to resume the agent session in the appropriate shell pane.
- `dedupe_key`: a deduplication string to prevent concurrent panes from resuming the same conversation redundantly [src/agent_resume.rs:23-28]().

The `ReportedAgentResume` struct holds resume commands reported live from agents, facilitating generation of an `AgentResumePlan` factoring in working directory context [src/agent_resume.rs:30-55]().

Herdr builds `AgentResumePlan`s by mapping the `(source, agent, session_ref)` tuples through the function `plan()`. This maps canonical native integration prefixes like `"herdr:claude"` and session types into precise command argument vectors (`argv`) [src/agent_resume.rs:198-211]() with strict per-agent resume formats.

Sources: [src/agent_resume.rs:23-55](), [src/agent_resume.rs:198-211]()

---

### Constructing Resume Plans (Example Mappings)

Agent resume commands generated by `plan()` include:

| Agent / Source         | Resume Command (`argv`)                                                       |
|-----------------------|-------------------------------------------------------------------------------|
| Claude (`herdr:claude`) | `["claude", "--resume", <session_id>]`                                      |
| Codex (`herdr:codex`)   | `["codex", "resume", <session_id>]`                                          |
| GitHub Copilot          | `["copilot", "--resume=<session_id>"]`                                       |
| Pi                      | `["pi", "--session", <value>]`                                               |
| OMP                     | `["omp", "--resume=<value>"]`                                                |

Each argument array is constructed to fit shell command requirements and validated to prevent injection or malformed command risks [src/agent_resume.rs:204-211]().

Sources: [src/agent_resume.rs:204-211]()

---

### Diagram: Plan Generation Natural Language to Code Space

Title: "Plan Generation Natural Language to Code Space"
```mermaid
graph TD
    SavedSession["SavedSessionJSONwithsession_ref"] --> AgentSessionRef["AgentSessionRef"]
    AgentSessionRef --> GeneratePlan["plan"]
    GeneratePlan --> AgentResumePlanStruct["AgentResumePlan"]
    AgentResumePlanStruct --> AppStartResume["App::start_pending_agent_resumes"]
    AppStartResume --> StartResumeSingle["App::start_pending_agent_resume"]
    StartResumeSingle --> TerminalRuntimeSpawn["TerminalRuntime::spawn"]
```
Sources: [src/agent_resume.rs:22-33](), [src/agent_resume.rs:198-211](), [src/app/agent_resume.rs:18-97]()

---

### Diagram: Session Capture Natural Language to Code Space

Title: "Session Capture Natural Language to Code Space"
```mermaid
graph TD
    AgentOutputEvent["LiveAgentSessionEvent"] --> HookAuthority["HookAuthority"]
    HookAuthority --> TerminalState["TerminalState.persisted_agent_session"]
    TerminalState --> AgentSessionRef["AgentSessionRef"]
    AgentSessionRef --> SnapshotWriter["session.json Snapshot Persistence"]
```
Sources: [src/terminal/state.rs:17-26](), [src/terminal/state.rs:139-165](), [src/agent_resume.rs:10-14]()

---

## Official Agent Integrations and Version Requirements

Native agent session resumes only apply to agents with official herdr integrations. The system uses known agent sources prefixed with `herdr:` to allow argument generation and validation [src/agent_resume.rs:59-61]().

This guarantees only trusted, version-compatible agents use native resume, reducing inconsistent states and preserving protocol stability.

### Version Compatibility Table

The table below lists agents integrated with native resume support and their minimum required integration version for compatibility based on the documented minimal CLI version emitting `(agent_session_id)`:

| Agent               | Min Version | Resume Command Pattern                                  |
|---------------------|-------------|--------------------------------------------------------|
| Pi                  | 2           | `pi --session <path-or-id>`                            |
| Antigravity CLI     | 1           | `agy --conversation <id>`                              |
| OMP                 | 3           | `omp --resume=<path-or-id>`                            |
| Claude Code          | 6           | `claude --resume <id>`                                 |
| Codex                | 5           | `codex resume <id>`                                    |
| Cursor Agent CLI    | 1           | `cursor-agent --resume <id>`                           |
| Grok CLI            | 2           | `grok --resume <id>`                                   |
| GitHub Copilot CLI  | 2           | `copilot --resume=<id>`                                |
| Devin CLI           | 2           | `devin --resume <id>`                                  |
| Droid               | 2           | `droid --resume <id>`                                  |
| Kimi Code CLI       | 3           | `kimi --session <id>`                                  |
| Qoder CLI           | 2           | `qodercli --resume <id>`                               |
| Qwen Code           | 1           | `qwen --resume <id>`                                   |
| OpenCode             | 5           | `opencode --session <id>`                              |
| Kilo Code CLI        | 1           | `kilo --session <id>`                                  |
| Hermes Agent         | 2           | `hermes --resume <id>`                                 |
| MastraCode           | 1           | `mastracode --thread <id>`                             |

Users can inspect installed integration versions and repair outdated ones using the CLI commands:

```bash
herdr integration status
herdr integration install <agent>
```

This capability is implemented in the CLI integration command code in `src/cli/integration.rs`.

Sources: [docs/next/website/src/content/docs/session-state.mdx:63-85](), [src/agent_resume.rs:59-113](), [src/cli/integration.rs:24-82]()

---

## Data Flow: Session Capture and Restore

The process of agent session resume involves two major phases:

### Capture Phase

- During agent execution within a pane, the agent emits a unique session ID or path during its conversation lifecycle.
- The herdr agent integration hooks listen to agent output and forward `pane.report_agent()` events containing `agent_session_id` or `agent_session_path` to the server [src/terminal/state.rs:130-165]().
- The server tracks this information in `TerminalState.persisted_agent_session` to enable future resume detection [src/terminal/state.rs:139-165]().
- Periodically, `session.json` (the session snapshot) serializes terminal state including these session refs for persistence across restarts.

### Restore Phase

- On server start, `herdr` loads session snapshots and reconstructs `TerminalState` including any `pending_agent_resume_plan` entries derived from `persisted_agent_session`.
- The `App` orchestrates launching these resumed agent panes through a scheduler that waits for terminal geometry and theme readiness before spawning resume processes [src/app/agent_resume.rs:17-97]().
- This scheduler enforces spacing delays (`startup_per_agent_delay`) between spawn invocations, ensuring UI readiness and avoiding race conditions.

Sources: [src/app/agent_resume.rs:17-97](), [src/terminal/state.rs:139-165]()

---

### Diagram: Session Capture to Restore Data Flow

Title: "Session Capture to Restore Data Flow"
```mermaid
sequenceDiagram
    participant AgentProcess as "CodingAgentProcess"
    participant HerdrHook as "HerdrIntegrationHook"
    participant ServerAPI as "ServerSocketAPI"
    participant TerminalState as "TerminalState"
    participant AppLoop as "App"
    participant TerminalRuntime as "TerminalRuntime"

    Note over AgentProcess, HerdrHook: "Capture Phase"
    AgentProcess->>HerdrHook: "Emits session ID/path event"
    HerdrHook->>ServerAPI: "pane.report_agent() with session ID/path"
    ServerAPI->>TerminalState: "Update persisted_agent_session"
    TerminalState->>TerminalState: "Serialized in session.json snapshots"

    Note over AppLoop, TerminalRuntime: "Restore Phase (After Restart)"
    AppLoop->>AppLoop: "sync_pending_agent_resume_deadline()"
    AppLoop->>AppLoop: "pending_agent_resume_candidates()"
    AppLoop->>AppLoop: "start_pending_agent_resumes()"
    AppLoop->>TerminalRuntime: "Spawn agent processes with resume argv"
```
Sources: [src/app/agent_resume.rs:25-97](), [src/terminal/state.rs:129-165](), [src/agent_resume.rs:38-70]()

---

## Configuration and Constraints

### Configuring Agent Resume: `resume_agents_on_restore`

Agent session resume is enabled by default but can be toggled in the `[session]` config section:

```toml
[session]
resume_agents_on_restore = false
```

If disabled, panes with previously captured sessions will instantiate fresh shell processes rather than the resume commands [docs/next/website/src/content/docs/session-state.mdx:52-57]().

### Theme and Geometry Wait

Since resumed agents expect terminal size and theme info for UI correctness, herdr defers agent resumption until the client has sent terminal dimensions and theme data. This delay is controlled by the constant `PENDING_AGENT_RESUME_THEME_WAIT` in `src/app/agent_resume.rs` [src/app/agent_resume.rs:35-40](). The app tracks next allowed agent resume time in `next_agent_resume_at` to space out resumes adequately.

### Deduplication of Resume Commands

`AgentResumePlan` includes a stable `dedupe_key`, a string combining source, agent name, working directory, and argument vector, used internally to avoid launching multiple panes with identical resume commands for the same session [src/agent_resume.rs:25-28]().

This deduplication ensures that each conversation is restored by only one terminal pane startup process.

Sources: [src/agent_resume.rs:25-28](), [src/app/agent_resume.rs:35-40](), [docs/next/website/src/content/docs/session-state.mdx:52-57]()

---

# Summary

The Agent Session Resume subsystem in Herdr is a layered mechanism managing the continuity of AI coding agent conversations across server restarts by tracking native session identifiers emitted by agents and restoring them with vetted resume commands. It integrates tightly with the terminal state model and the app's layout and session persistence logic. Official agent integrations define the resume command patterns, while the app coordinates spawning resumed agents respecting terminal readiness and concurrency constraints.

Sources: [src/agent_resume.rs:1-211](), [src/app/agent_resume.rs:10-97](), [src/terminal/state.rs:129-165](), [src/cli/integration.rs:24-82](), [docs/next/website/src/content/docs/session-state.mdx:48-88]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/mod.rs](src/app/mod.rs)
- [src/app/state.rs](src/app/state.rs)
- [src/client/shell.rs](src/client/shell.rs)
- [src/client/shell/composition.rs](src/client/shell/composition.rs)
- [src/client/shell/endpoint_sidebar.rs](src/client/shell/endpoint_sidebar.rs)
- [src/client/shell/mobile.rs](src/client/shell/mobile.rs)
- [src/client/shell/sidebar.rs](src/client/shell/sidebar.rs)
- [src/client/shell/tests/workspace_navigation.rs](src/client/shell/tests/workspace_navigation.rs)
- [src/client/shell/workspace_navigation.rs](src/client/shell/workspace_navigation.rs)
- [src/config.rs](src/config.rs)
- [src/config/keybinds.rs](src/config/keybinds.rs)
- [src/config/model.rs](src/config/model.rs)
- [src/main.rs](src/main.rs)
- [src/ui.rs](src/ui.rs)

</details>



Herdr provides a high-performance, responsive Terminal User Interface (TUI) built on the `ratatui` library [src/ui.rs:1-11](). The UI is structured to support both desktop and mobile layouts, facilitated by a stateless rendering pipeline that recomputes the entire visual state on each update tick [src/ui.rs:88-107](). This architecture enables flexible layout adaptation and efficient rendering in a terminal environment.

This page offers a high-level overview of the primary UI subsystems and how they interrelate. For in-depth technical details, please refer to the linked child pages.

---

## UI Architecture Overview

Herdr's UI separates concerns between layout computation and rendering composition:

- **Geometry Computation** is handled in the `compute_view` function, which calculates viewport layout and pane geometry based on terminal size, device type (desktop vs mobile), and state-dependent factors such as sidebar presence and scaling [src/ui.rs:51-107]().
  
- **Rendering Composition** and user interaction logic live inside the client-owned shell layer (`src/client/shell`). This includes interpreting user input, applying overlays and menus, managing modal windows, and handling notifications.

This layered approach maintains a clean separation between pure layout computation and event-driven UI state transitions.

### Concept to Code Mapping Diagram

This diagram bridges the natural language UI elements familiar to users with their internal code representations in Herdr:

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Sidebar["Sidebar"]
        Tabs["Workspace & Tab Bar"]
        Panes["Terminal Panes"]
        Overlays["Modals and Overlays"]
    end

    subgraph "UI_Module_and_Files"
        UI_sidebar["src/ui/sidebar.rs"]
        UI_tabs["src/ui/tab_surface.rs"]
        UI_panes["src/ui/panes.rs"]
        Client_shell_state["src/app/state.rs:AppState"]
    end

    Sidebar --> UI_sidebar --> Client_shell_state
    Tabs --> UI_tabs --> Client_shell_state
    Panes --> UI_panes --> Client_shell_state
    Overlays --> Client_shell_state
```

Sources: [src/ui.rs:51-130](), [src/app/mod.rs:105-167](), [src/ui.rs:35-39]()

---

## View Geometry and Rendering Pipeline

Herdr dynamically computes its view layout every frame to fit the current terminal area [src/ui.rs:51-107](). This includes managing layout modes between desktop and mobile thresholds, scaling the sidebar within configurable minimum and maximum bounds, and resizing background tabs and popup panes while the user interacts with the active pane surface [src/ui.rs:96-102]().

The `compute_view` function in `src/ui.rs` invokes detailed layout logic and resizing helpers to keep all components synchronized with terminal size changes on each render tick [src/ui.rs:51-130](). This function embodies the stateless render pattern: it produces a fresh immutable layout from the app state without side effects.

For deep technical detail, see [View Geometry and Rendering Pipeline](#5.1).

Sources: [src/ui.rs:51-130]()

---

## Input Handling and Modal System

User inputs are processed through an elaborate mode-based state machine implemented across input routing layers and configuration keybinding models [src/config/keybinds.rs:16-43](). The system cycles through modes such as normal terminal passthrough, prefix-key sequences, navigation, resize, and copy mode.

Resolved keybindings determine whether user actions trigger client-side effects, shell input, custom commands, or EditScrollback interactions [src/config/keybinds.rs:121-150](). This subsystem is designed to avoid conflicts and cleanly manage modal overlays triggered by user actions, server requests, or plugins [src/main.rs:20-28]().

For in-depth understanding, see [Input Handling and Modal System](#5.2).

Sources: [src/main.rs:20-28](), [src/config/keybinds.rs:16-43]()

---

## Sidebar, Navigator, and Agent Panel

The sidebar forms the primary navigation hub for workspaces and AI coding agents, providing Spaces/Agent panels, a context-aware Session Navigator, live agent metadata entries, and workspace ordering rules [src/config/model.rs:97-102](). 

Sidebar rendering constructs row entries and token contexts (`AgentPanelEntry`, `SpaceTokenContext`) driven by git status and session state [src/ui.rs:35-39](). On smaller screen dimensions, an adaptive mobile switcher facilitates rapid navigation.

For detailed information, see [Sidebar, Navigator, and Agent Panel](#5.3).

Sources: [src/ui.rs:35-39](), [src/config/model.rs:97-102]()

---

## Theming System

Appearance in Herdr is governed by a central `Palette` data structure defining all UI colors—from primary accents (`accent`) and panel backgrounds (`panel_bg`) to text and status indicators [src/app/state.rs:34-74](). The system supports predefined built-in themes such as Catppuccin, Tokyo Night, and terminal defaults [src/app/state.rs:78-175](), auto light/dark switching based on host terminal appearance, and custom color overrides [src/main.rs:67-105]().

### UI Composition Flow Diagram

```mermaid
graph TD
    AppState["AppState"] --> ComputeView["compute_view()"]
    ComputeView --> Layout["ViewState"]

    subgraph "UI_Composition_Pipeline"
        Layout --> Sidebar["Sidebar Rendering"]
        Layout --> Tabs["Tab Surface Layout"]
        Layout --> Panes["Pane Surface Rendering"]
    end

    subgraph "Overlay_Stack"
        Layout --> Modals["Modal Overlays"]
        Modals --> Navigator["Navigator Overlays"]
    end
```

Sources: [src/app/state.rs:34-175](), [src/ui.rs:51-107]()

For full theming design and implementation details, see [Theming System](#5.4).

---

## Client Shell Architecture

The TUI shell owns the visual top layer responsible for remote presentation, surface patching, copy mode and word selection, mobile fallback modes, and notification overlays [src/client/shell.rs:1-45](). 

The client shell state machine tracks input routing, layout hit areas, and UI mode transitions. This client-centric architecture separates remote server concerns from direct UI rendering, significantly improving application responsiveness [src/app/mod.rs:105-170]().

For a complete breakdown, see [Client Shell Architecture](#5.5).

Sources: [src/app/mod.rs:105-170](), [src/client/shell.rs:1-45]()

---

# Summary

The Herdr UI framework is a layered architecture centered on stateless geometry computation via `compute_view` and enriched by a client shell responsible for dynamic rendering and interactive responsiveness [src/ui.rs:51-130](). Key components include an adaptable sidebar and navigator, a theme system supporting multiple palettes and auto-switching, comprehensive input and modal management, and surface composition layers handling overlays and remote endpoints.

For details, explore the linked child pages:
- [View Geometry and Rendering Pipeline](#5.1)
- [Input Handling and Modal System](#5.2)
- [Sidebar, Navigator, and Agent Panel](#5.3)
- [Theming System](#5.4)
- [Client Shell Architecture](#5.5)

---

# References

- [src/ui.rs:1-130]()
- [src/app/state.rs:34-175]()
- [src/app/mod.rs:105-170]()
- [src/ui.rs:35-39]()
- [src/config/keybinds.rs:16-43]()
- [src/client/shell.rs:1-45]()

---

# Page: View Geometry and Rendering Pipeline

# View Geometry and Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pane.rs](src/pane.rs)
- [src/pane/terminal.rs](src/pane/terminal.rs)
- [src/server/render_stream.rs](src/server/render_stream.rs)
- [src/terminal/runtime.rs](src/terminal/runtime.rs)
- [src/ui/panes.rs](src/ui/panes.rs)
- [src/ui/release_notes.rs](src/ui/release_notes.rs)
- [src/ui/status.rs](src/ui/status.rs)

</details>



This page documents the technical implementation of view geometry computation and the rendering pipeline in `herdr`. It covers key functions like `compute_view_internal` and `render_tab_surface`, Desktop vs. Mobile layout adaptation, sidebar scaling, mouse hit area calculations, and the stateless rendering pattern.

---

## Rendering Lifecycle and Pipeline Overview

`herdr` implements a stateless rendering pattern that separates layout computation and terminal PTY resizing from the drawing phase. The pipeline executes in three distinct stages:

1. **Compute View Geometry**: The function computes all layout rectangles for terminal panes, tabs, sidebar panels, and overlays based on the current terminal dimensions and runtime state, yielding a `TabSurfaceLayout` structure [src/ui.rs:51-107]().
2. **Resize PTY Instances**: Terminal runtimes are resized to match the newly computed dimensions via functions like `resize_tab_surface` and `resize_background_tab_panes`, ensuring that shell programs start or adapt to their exact visual boundaries before rendering [src/ui.rs:98-101](), [src/ui/tab_surface.rs:94-117]().
3. **Render to the Frame**: The UI layout data and application state are rendered onto the `ratatui::Frame` in a single pass via `render_tab_surface`, painting pane contents, borders, tabs, and overlays [src/ui/tab_surface.rs:119-133]().

### Pipeline Execution Flow

Title: "Rendering Pipeline Code Execution"
```mermaid
graph TD
    A["compute_view_internal"] --> B["compute_tab_surface"]
    B --> C["TabSurfaceLayout"]
    B --> D["resize_background_tab_panes"]
    D --> E["resize_tab_surface"]
    C --> F["render_tab_surface"]
    E -.->|"PTY Resize"| G["TerminalRuntime"]
```
Sources: [src/ui.rs:51-107](), [src/ui/tab_surface.rs:28-133]()

---

## View Geometry Computation

Geometry calculation is driven by `compute_view_internal`, which orchestrates active tab layout resolution, background pane resizing, and popup geometry updates [src/ui.rs:51-107]().

### Desktop vs. Mobile Layouts

The layout engine adapts dynamically based on terminal width thresholds:
- **Desktop Layout**: Displays a persistent sidebar (expanded or compact) alongside the active tab surface. Panes are structured in a binary space partitioning (BSP) hierarchy.
- **Mobile Layout**: Hides or overlays the sidebar, dedicating the full terminal viewport to the active tab surface or popups.

### Sidebar Scaling

Sidebar partitions vertical space dynamically:
- Sections are clamped when terminal height is constrained.
- Underflow or overflow in workspace and agent panel heights redistribute automatically to prevent clipping [src/ui.rs:51-107]().

Sources: [src/ui.rs:51-107]()

---

## Tab Surface and Pane Layout

`TabSurfaceLayout` encapsulates the computed layout structures for a given tab [src/ui/tab_surface.rs:15-19]().

### Hit Areas and Cursor Computation
- **Hit Areas**: Rectangular regions for panes and split borders are calculated during layout generation to support precise mouse event routing.
- **Hyperlinks**: `tab_surface_hyperlinks` determines clickable hyperlink bounding boxes within pane viewports.
- **Cursor State**: `tab_surface_cursor` tracks cursor placement and IME candidate overlay visibility [src/ui/tab_surface.rs:157-209]().

### Layout State Structure

Title: "UI State and Layout Code Mapping"
```mermaid
classDiagram
    class AppState {
        +ViewState view
        +Option~usize~ active
    }
    class ViewState {
        +Rect terminal_area
        +Vec~PaneInfo~ pane_infos
    }
    class TabSurfaceLayout {
        +Option~TabSurfaceTarget~ target
        +Vec~PaneInfo~ pane_infos
        +Vec~SplitBorder~ split_borders
    }
    class TabSurfaceTarget {
        +usize workspace_index
        +usize tab_index
    }

    AppState *-- ViewState
    TabSurfaceLayout --> TabSurfaceTarget : "targets"
```
Sources: [src/ui.rs:51-107](), [src/ui/tab_surface.rs:15-19](), [src/ui/tab_surface.rs:157-209]()

---

## The Stateless Render Pattern

Rendering functions in `herdr` are strictly stateless:
- Drawing functions accept a view reference and do not mutate internal application state during rendering.
- All drawing targets a `ratatui::Frame` in a single pass [src/ui/tab_surface.rs:119-133]().
- Feedback overlays (such as copy notifications) calculate their positions relative to available screen bounds using helper utilities to prevent clipping or obscuring active inputs [src/ui/status.rs:15-48]().

Sources: [src/ui/tab_surface.rs:119-133](), [src/ui/status.rs:15-48]()

---

## Sidebar Pane Scaling and Border Application

Borders and gaps between panes are resolved via `apply_pane_chrome` [src/ui/panes.rs:1-161]():
- Borders are conditionally applied based on configuration and gap settings.
- One-cell gaps are inserted between adjacent panes if configured.
- Computed chrome rectangles align precisely with input hit-testing boundaries [src/ui/panes.rs:1-161]().

Sources: [src/ui/panes.rs:1-161]()

---

## Summary of Key Functions

| Function | File | Purpose |
| :--- | :--- | :--- |
| `compute_view_internal` | `src/ui.rs` | Orchestrates full view computation and pane resizing [src/ui.rs:51-107]() |
| `compute_tab_surface` | `src/ui/tab_surface.rs` | Computes active tab layout and split borders [src/ui/tab_surface.rs:28-34]() |
| `resize_tab_surface` | `src/ui/tab_surface.rs` | Resizes PTYs for active tab panes [src/ui/tab_surface.rs:94-117]() |
| `resize_background_tab_panes` | `src/ui.rs` | Resizes background tab PTYs [src/ui.rs:51-107]() |
| `render_tab_surface` | `src/ui/tab_surface.rs` | Renders panes, splits, and overlays [src/ui/tab_surface.rs:119-133]() |
| `tab_surface_cursor` | `src/ui/tab_surface.rs` | Computes cursor state and IME overlays [src/ui/tab_surface.rs:157-209]() |

Sources: [src/ui.rs:51-107](), [src/ui/tab_surface.rs:28-34](), [src/ui/tab_surface.rs:94-117](), [src/ui/tab_surface.rs:119-133](), [src/ui/tab_surface.rs:157-209]()

---

# Page: Input Handling and Modal System

# Input Handling and Modal System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/ja/keyboard.mdx](docs/next/website/src/content/docs/ja/keyboard.mdx)
- [docs/next/website/src/content/docs/keyboard.mdx](docs/next/website/src/content/docs/keyboard.mdx)
- [docs/next/website/src/content/docs/zh-cn/keyboard.mdx](docs/next/website/src/content/docs/zh-cn/keyboard.mdx)
- [src/client/shell/input.rs](src/client/shell/input.rs)
- [src/client/shell/link_hover.rs](src/client/shell/link_hover.rs)
- [src/client/shell/tests/input.rs](src/client/shell/tests/input.rs)
- [src/client/shell/tests/input_conformance.rs](src/client/shell/tests/input_conformance.rs)
- [src/client/shell/tests/link_hover.rs](src/client/shell/tests/link_hover.rs)
- [src/client/shell/tests/popup_focus_projection.rs](src/client/shell/tests/popup_focus_projection.rs)
- [src/client/shell/tests/text_editing.rs](src/client/shell/tests/text_editing.rs)
- [src/input/keybind_help.rs](src/input/keybind_help.rs)

</details>



## Purpose and Scope

This page details the input handling architecture and modal system in `herdr`, documenting the mode state machine (`Terminal`, `Prefix`, `Navigate`, `Copy`), input routing hierarchies, keybinding resolution and conflict detection, custom commands, modal overlays, scrollback editing (`EditScrollback`), and mouse handling within the client shell runtime.

Sources: [src/client/shell/input.rs:80-131](), [src/input/keybind_help.rs:75-173]()

---

## Overview of the Mode State Machine

The core of input handling is managed by the `ClientShellState` struct which holds a mode field indicating the current input mode (`ClientShellMode`). This mode determines how incoming terminal and UI events are interpreted and routed within the system. The primary modes are:

| Mode         | Purpose                                                                                   |
|--------------|-------------------------------------------------------------------------------------------|
| `Terminal`   | Default mode where all input is forwarded to the focused PTY session unless intercepted by direct bindings. |
| `Prefix`     | Entered when the prefix key (default: `Ctrl+b`) is pressed. The next key is parsed as a multiplexer command. |
| `Navigate`   | Provides a modal interface for workspace, tab, and pane navigation and selection.        |
| `Copy`       | Enables exploration of the scrollback buffer with vi-like navigation and text selection capabilities. |

This mode state machine allows a multiplexing experience similar to popular terminal multiplexers by intercepting key sequences selectively.

Sources: [src/client/shell/input.rs:80-99](), [docs/next/website/src/content/docs/keyboard.mdx:12-29]()

---

## Input Routing Hierarchy

The input flow is managed within `ClientShellState` event processing routines [src/client/shell/input.rs:155-169](), acting as the central router for all raw input events (keyboard, mouse, text input, and terminal theme updates).

### Keyboard Event Data Flow

The routing logic prioritizes overlay interactions and mode-specific handling. If a modal overlay or text field prompt is active, it receives text input or editing commands first. Otherwise, keyboard events are dispatched according to the current input mode and direct keybinding rules.

### Input Routing and Code Entity Mapping

```mermaid
graph TD
    A["RawInputEvent"] --> B{"Popup or Overlay Active?"}
    B -- "Yes" --> C["ClientShellState::insert_overlay_text"]
    B -- "No" --> D{"Mode == Terminal?"}
    
    D -- "Yes" --> E{"Matches Direct Binding?"}
    E -- "Yes" --> F["ClientShellState::record_binding"]
    E -- "No" --> G{"Is Prefix Key?"}
    G -- "Yes" --> H["Set ClientShellMode::Prefix"]
    G -- "No" --> I["Forward to Focused PTY via ClientMessage"]
    
    D -- "No" --> J{"Mode == Prefix?"}
    J -- "Yes" --> K["ClientShellState::handle_key"]
    J -- "No" --> L["Handle Copy/Navigate Mode Handler"]

    subgraph "Code Entity Space"
        C --> overlay_mod["src/client/shell/overlays.rs"]
        F --> action_mod["src/client/shell/actions.rs"]
        I --> msg_mod["src/protocol::ClientMessage"]
        K --> input_mod["src/client/shell/input.rs"]
    end
```
*Title: Input Routing and Code Entity Mapping*

Sources: [src/client/shell/input.rs:93-131](), [src/client/shell/tests/text_editing.rs:87-98]()

---

## Keybinding Resolution and Conflict Detection

### Keybinding Types and Triggers

Herdr supports keybinding trigger types configured by the user:
- **Direct:** Matched and executed immediately while in `Terminal` mode without requiring prefix keys.
- **Prefix:** Require pressing the prefix modifier sequence first (default `Ctrl+b`), then the binding key.

### Keybinding Resolution Pipeline

```mermaid
graph TD
    A["RawInputEvent::Key"] --> B{"ClientShellState::mode"}
    B -- "ClientShellMode::Terminal" --> C{"Is Prefix Key?"}
    C -- "Yes" --> D["Set Mode::Prefix"]
    C -- "No" --> E{"Matches Direct Binding?"}
    E -- "Yes" --> F["ClientShellState::record_binding"]
    E -- "No" --> G["Forward to PTY Runtime"]

    B -- "ClientShellMode::Prefix" --> H{"Is Prefix Key?"}
    H -- "Yes" --> I["Reset Mode"]
    H -- "No" --> J{"Matches Prefix Binding?"}
    J -- "Yes" --> K["ClientShellState::record_binding"]
    J -- "No" --> L["Reset Mode"]

    subgraph "Code Entity Space"
        A --> raw_ev["src/raw_input::RawInputEvent"]
        F --> action_exec["src/client/shell/actions.rs::record_binding"]
        K --> prefix_exec["src/client/shell/actions.rs::record_binding"]
    end
```
*Title: Keybinding Resolution Pipeline*

Sources: [src/input/keybind_help.rs:75-173]()

### Conflict Detection and Validation

At startup and dynamically on configuration reload, `herdr` validates keybindings across scopes to prevent unintended overrides of standard terminal sequences or overlapping shortcuts.

Sources: [src/input/keybind_help.rs:75-173]()

---

## Modal Systems, Overlays, and EditScrollback

### Copy Mode and Scrollback Navigation

Copy mode allows exploration and selection in scrollback history:
- Navigational keys move the cursor through buffer lines.
- Selection mode toggles text highlighting.
- Search queries run across buffer history while output remains live underneath.

Selection coordinates use absolute buffer positions to maintain stability during layout recalculations.

### Modal Overlays and Text Editing

Modal dialogs, naming prompts, and worktree creation interfaces use shared text-editing helpers (`TextEditor`) supporting Unicode grapheme cluster boundaries, horizontal scrolling for long paths, and custom clipboard handling.

### EditScrollback

The `EditScrollback` action allows exporting or inspecting pane scrollback contents within an interactive editor context, facilitating rapid text review and searching.

Sources: [src/client/shell/tests/text_editing.rs:1-127](), [src/input/keybind_help.rs:164-173]()

---

## Custom Commands

Users can define custom commands in `config.toml` to map key chords to actions, shell tasks, split pane creation, or modal overlays.

Sources: [src/input/keybind_help.rs:75-173]()

---

## Mouse Handling, Drag Selection, and Scrolling

Mouse events arrive as `RawInputEvent::Mouse` sequences and are parsed into discrete operations. They are routed either to UI hit-targets (such as scrollbars, tabs, or split borders) or passed through to the PTY runtime.

### Mouse Event Flow and Code Entity Mapping

```mermaid
graph TD
    A["Raw Mouse Input Bytes"] --> B["Parse into RawInputEvent::Mouse"]
    B --> C{"Is Overlay or Modal Active?"}
    C -- "Yes" --> D["Dispatch to Overlay Hit Handlers"]
    C -- "No" --> E{"Is Mouse Over Scrollbar / Split Border / Sidebar?"}
    E -- "Yes" --> F["Handle UI Component Scroll / Drag"]
    E -- "No" --> G{"In Copy Mode / Selection Active?"}
    G -- "Yes" --> H["Update Selection and Highlight"]
    G -- "No" --> I["Forward Event to PTY Runtime"]

    subgraph "Code Entity Space"
        B --> parse_mouse["src/raw_input.rs"]
        D --> overlay_mouse["src/client/shell/overlays.rs"]
        F --> ui_mouse["src/client/shell/mouse.rs"]
        H --> selection_mouse["src/client/shell/mouse.rs"]
        I --> pty_mouse_forward["src/client/shell/input.rs"]
    end
```
*Title: Mouse Event Flow and Code Entity Mapping*

Sources: [src/client/shell/input.rs:155-169](), [src/client/shell/link_hover.rs:33-88]()

---

# Summary Diagram: Input Handling Top-Level Structure

```mermaid
graph TB
    subgraph User Input Layer
        TerminalKeyboard
        MouseInput
        TextInput
    end

    subgraph ClientShellState
        Mode -->|"Controls routing"| InputRouter
        InputRouter --> OverlayHandler
        InputRouter --> ModeHandler
        ModeHandler --> TerminalMode
        ModeHandler --> PrefixMode
        ModeHandler --> CopyMode
        ModeHandler --> NavigateMode
        OverlayHandler --> OverlayTextHandler
    end

    subgraph ActionExecution
        KeybindingResolver --> ActionsRegistry
        ActionsRegistry --> CustomCommands
        ActionsRegistry --> BuiltInCommands
        ActionsRegistry --> PluginActions
    end

    TerminalKeyboard --> InputRouter
    MouseInput --> InputRouter
    TextInput --> InputRouter
    InputRouter --> KeybindingResolver
    KeybindingResolver --> ActionExecution
    ModeHandler --> ForwardToPTY
```
*Title: Input Handling Top-Level Structure*

Sources: [src/client/shell/input.rs:80-131](), [src/input/keybind_help.rs:75-173]()

---

# References

- [src/client/shell/input.rs:80-131]()
- [src/client/shell/tests/input.rs:108-173]()
- [src/client/shell/tests/text_editing.rs:1-127]()
- [src/client/shell/link_hover.rs:33-88]()
- [src/input/keybind_help.rs:75-173]()

---

# Page: Sidebar, Navigator, and Agent Panel

# Sidebar, Navigator, and Agent Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/configuration.mdx](docs/next/website/src/content/docs/configuration.mdx)
- [docs/next/website/src/content/docs/ja/configuration.mdx](docs/next/website/src/content/docs/ja/configuration.mdx)
- [docs/next/website/src/content/docs/zh-cn/configuration.mdx](docs/next/website/src/content/docs/zh-cn/configuration.mdx)
- [docs/next/website/src/data/config-reference.json](docs/next/website/src/data/config-reference.json)
- [src/client/shell.rs](src/client/shell.rs)
- [src/client/shell/composition.rs](src/client/shell/composition.rs)
- [src/client/shell/endpoint_sidebar.rs](src/client/shell/endpoint_sidebar.rs)
- [src/client/shell/mobile.rs](src/client/shell/mobile.rs)
- [src/client/shell/sidebar.rs](src/client/shell/sidebar.rs)
- [src/client/shell/tests/workspace_navigation.rs](src/client/shell/tests/workspace_navigation.rs)
- [src/client/shell/workspace_navigation.rs](src/client/shell/workspace_navigation.rs)
- [src/config/sidebar.rs](src/config/sidebar.rs)
- [src/config/theme.rs](src/config/theme.rs)
- [src/ui/sidebar.rs](src/ui/sidebar.rs)
- [src/ui/sidebar/tokens.rs](src/ui/sidebar/tokens.rs)

</details>



This page provides an in-depth technical overview of the sidebar components, session navigator, and agent panel in the `herdr` client UI. It details the implementation of the workspace (Spaces) and agent monitoring (Agents) panels, multi-machine endpoint federation, state tracking and token rendering, workspace ordering and grouping behaviors, persistence of user preferences in UI chrome, and the Mobile Switcher overlay that activates on narrow terminal widths.

---

## Sidebar Overview and Architecture

The sidebar is a persistent vertical panel rendered in the client shell TUI [src/client/shell/composition.rs:82-89](). It visually aggregates state from:

- **Spaces (Workspaces and Tabs):** Lists workspaces and their tabs across local and connected remote endpoints.
- **Agents Panel:** Shows all panes running AI coding agents, including local and multi-machine remote agents.
- **Different modes:** Expanded (full display), Collapsed (narrow strip), and Multi-endpoint federation support [src/client/shell/endpoint_sidebar.rs:15-116](), [src/client/shell/sidebar.rs:47-197]().

### Layout and Sections

The sidebar's expanded layout divides the vertical space into sections managed by `render_sidebar` [src/client/shell/sidebar.rs:199-209]() and `render_collapsed` [src/client/shell/endpoint_sidebar.rs:15-48](). When in collapsed mode, the sidebar renders a narrow strip showing workspace numbers and status icons via `render_collapsed_sidebar` [src/client/shell/sidebar.rs:47-111]() to conserve space.

### State and Preference Persistence

User modifications of sidebar width, split ratio between workspace and agent sections, and collapsed groups are persisted in the client shell's configuration structures to maintain UI consistency across restarts [src/client/shell/composition.rs:57-80]().

### Sidebar Architecture Diagram

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DesktopSidebarPanel["Desktop Sidebar Panel"]
        WorkspaceList["Workspace & Tab List"]
        AgentPanel["Agent Panel & Endpoints"]
        CollapsedSidebar["Collapsed Sidebar Mode"]

        DesktopSidebarPanel --> WorkspaceList
        DesktopSidebarPanel --> AgentPanel
        CollapsedSidebar --> CompactStrip["Compact Workspace Numbers & Status Indicators"]
    end

    subgraph "CodeEntitySpace"
        RenderSidebar["src/client/shell/sidebar.rs::render_sidebar"]
        CollapsedSections["src/client/shell/sidebar.rs::collapsed_sidebar_sections"]
        CompositionState["src/client/shell/composition.rs::ClientShellState"]
        RenderCollapsed["src/client/shell/sidebar.rs::render_collapsed_sidebar"]
        EndpointSidebar["src/client/shell/endpoint_sidebar.rs::render_collapsed"]
        AgentHitMap["src/client/shell/sidebar.rs::ShellHitMap"]

        RenderSidebar --> CollapsedSections
        CompositionState --> EndpointSidebar
        RenderCollapsed --> AgentHitMap
    end

    DesktopSidebarPanel -.-> RenderSidebar
    WorkspaceList -.-> CompositionState
    CollapsedSidebar -.-> RenderCollapsed
```

Sources: [src/client/shell/sidebar.rs:27-209](), [src/client/shell/composition.rs:57-99](), [src/client/shell/endpoint_sidebar.rs:15-116]()

---

## Workspace and Tab List (Spaces) & Worktree Grouping

The Workspace or "Spaces" section lists all workspaces, each containing multiple tabs and panes. These represent logical groupings of terminal sessions or projects.

### Ordering and Grouping

Workspaces are ordered with strict stability to preserve context and prevent jarring UI reflows. Git-backed workspaces are supported with worktree grouping: child worktrees are visually grouped under their parent workspace, maintaining hierarchical relationships. This grouping is evaluated in workspace navigation and target resolution [src/client/shell/workspace_navigation.rs:100-140]().

### Collapsed Groups

Users can collapse and expand workspace groups (such as worktree clusters) and remote machine groups. These collapsed states are managed through collections such as `collapsed_groups` and `remote_collapsed_groups` inside `ShellRenderState` [src/client/shell/composition.rs:61-63]().

### Interaction

Clicks or keyboard focus on workspace rows are routed into a `ShellHitMap` which converts click coordinates into navigation actions sent via client endpoint method calls for active workspace focusing [src/client/shell/endpoint_sidebar.rs:110-115](), [src/client/shell/sidebar.rs:104-110]().

Sources: [src/client/shell/workspace_navigation.rs:100-165](), [src/client/shell/endpoint_sidebar.rs:110-116](), [src/client/shell/sidebar.rs:104-111]()

---

## Agent Panel and Multi-Machine Endpoint Integration

The Agent panel lists terminals currently running recognized AI coding agents, providing status insights and workspace association.

### Multi-Machine Federation

The agent panel is federated across multiple endpoints (local machine plus connected SSH machines). Agents from all endpoints appear in a unified list via `ShellRenderState`, with stale or disconnected endpoint states rendered dimmed to indicate status while maintaining interaction with healthy panes [src/client/shell/composition.rs:57-80](), [src/client/shell/endpoint_sidebar.rs:153-173]().

### Agent Pane Ordering and Scroll

`ordered_agent_pane_ids` produces an ordering of agent panes based on configured priority (`AgentPanelSortConfig`) based on agent status and last state change sequence [src/client/shell/sidebar.rs:130-140](). Agent panel scrolling (`agent_scroll`) is managed globally during endpoint switches with scroll clamping and preserving view state [src/client/shell/composition.rs:64-65]().

### Agent Panel Architecture Diagram

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AgentPanel["Agent Panel"]
        LocalRemoteAgents["Local & Remote SSH Agents"]
        AgentStates["Agent States: Idle, Working, Blocked"]
        MultiMachineFed["Multi-Machine Federation"]
        ActiveEndpointProjection["Active Endpoint Projection"]
        
        AgentPanel --> LocalRemoteAgents
        LocalRemoteAgents --> AgentStates
        MultiMachineFed --> ActiveEndpointProjection
    end

    subgraph "CodeEntitySpace"
        OrderedAgentPaneIds["src/client/shell/sidebar.rs::ordered_agent_pane_ids"]
        EndpointSidebarRender["src/client/shell/endpoint_sidebar.rs::render_collapsed"]
        ClientEndpoints["src/client/endpoint::ClientEndpointId"]
        WorkspaceAggregate["src/workspace/aggregate.rs::Workspace::aggregate_state"]
        RenderAgentRows["src/client/shell/sidebar.rs::render_sidebar"]
        AgentStateEnum["src/detect::AgentState"]
        
        OrderedAgentPaneIds --> WorkspaceAggregate
        EndpointSidebarRender --> ClientEndpoints
        RenderAgentRows --> AgentStateEnum
    end

    AgentPanel -.-> OrderedAgentPaneIds
    LocalRemoteAgents -.-> RenderAgentRows
    MultiMachineFed -.-> EndpointSidebarRender
```

Sources: [src/client/shell/sidebar.rs:130-172](), [src/client/shell/endpoint_sidebar.rs:15-116](), [src/workspace/aggregate.rs:60-75]()

---

## Session Navigator (`prefix+g`)

The Session Navigator provides a modal overlay for fuzzy search and quick focus switching among panes, tabs, and workspaces.

- It indexes all available session entities, including remote contexts.
- User queries narrow visible matches in real time.
- Confirmed selections dispatch method calls (`ClientMessage` requests) to update UI focus [src/client/shell/workspace_navigation.rs:166-171]().

This functionality relies on exploration of the global session state and efficient filtering on the client side, complementing the sidebar's persistent navigation [src/client/shell/workspace_navigation.rs:100-165]().

Sources: [src/client/shell/workspace_navigation.rs:99-171]()

---

## Agent Panel Entries, State Labels, and Tokens

Each entry in the agent panel corresponds to a tracked pane running a detected AI agent.

### PaneDetail and Workspace Aggregation

The structure `PaneDetail` contains:
- `pane_id`: unique pane identifier
- `tab_idx`: tab index vector offset
- `agent_kind_label`: optional agent kind label string
- `state`: current `AgentState` enum (Idle, Working, Blocked, Unknown)
- `seen`: boolean indicating if user has seen the pane's current state
- `last_agent_state_change_seq`: sequence number for ordering by state change
- `tokens`: customizable metadata string tokens for rendering [src/workspace/aggregate.rs:10-18]().

Entries are gathered through workspace aggregation of pane details filtering agent activity [src/workspace/aggregate.rs:60-84]().

### AgentState Meaning and Presentation

| AgentState   | Status Presentation | Description                                                               |
|--------------|---------------------|---------------------------------------------------------------------------|
| `Idle` (unseen) | "done"            | Task completed and waiting for user acknowledgement                      |
| `Idle` (seen)   | "idle"            | Idle, waiting for prompt input                                            |
| `Working`       | "working"         | Agent actively processing or generating code                             |
| `Blocked`       | "blocked"         | Agent needs user interaction or confirmation from tools                 |
| `Unknown`       | "unknown"         | State unparseable or agent initializing                                  |

State transitions to `Blocked` or from `Working` to `Idle` trigger notifications according to client notification policies [src/client/shell.rs:178-212]().

### Token Rendering

Tokens are resolved according to sidebar configuration, including colors and style rules applied contextually per token content (e.g., showing workspace name, branch name, or custom metadata via `ResolvedToken` and `ResolvedTokenKind`) [src/ui/sidebar/tokens.rs:6-25](). The rendering pipeline computes visible tokens to fit the available sidebar width dynamically [src/ui/sidebar/tokens.rs:67-122]().

Sources: [src/workspace/aggregate.rs:10-84](), [src/ui/sidebar/tokens.rs:6-122](), [src/client/shell.rs:178-212]()

---

## Workspace List Ordering and Preferences Persistence

Workspaces are kept in stable order to preserve user context, especially important with Git worktree grouping. Ordering takes into account group parent-child relationships, and collapsed group states affect visual display.

User preferences related to sidebar layout persistence include:
- `sidebar_width`
- `sidebar_section_split` ratio between spaces and agents areas
- `collapsed_groups`
- `remote_collapsed_groups`

These preferences are serialized and stored in the client's configuration store within `ClientShellState` [src/client/shell/composition.rs:57-70]().

Sources: [src/client/shell/composition.rs:57-70]()

---

## Mobile Switcher Overlay

On narrow terminal widths, the standard desktop sidebar hides, replaced by a fullscreen overlay called the Mobile Switcher [src/client/shell/mobile.rs:50-74]().

- This overlay shows tab and workspace selection menus optimized for small screen real estate.
- Mouse taps or key input on the Mobile Switcher header are processed into `ClientMobileTarget` variants to represent selected workspaces, tabs, or agents [src/client/shell/mobile.rs:14-18]().
- Activating a selection updates the active workspace and restores regular terminal input mode [src/client/shell/workspace_navigation.rs:156-164]().

Sources: [src/client/shell/mobile.rs:14-74](), [src/client/shell/workspace_navigation.rs:156-164]()

---

# Summary Table of Key Types and Functions

| Name                         | Location                                | Role/Description                                     |
|------------------------------|---------------------------------------|-----------------------------------------------------|
| `PaneDetail`                 | src/workspace/aggregate.rs:10-18       | Data struct describing agent pane details           |
| `collapsed_sidebar_sections()`| src/client/shell/sidebar.rs:27-45      | Calculates subrects for collapsed sidebar layout     |
| `render_collapsed()`         | src/client/shell/endpoint_sidebar.rs:15-21| Renders collapsed multi-endpoint sidebar view     |
| `render_sidebar()`           | src/client/shell/sidebar.rs:199-209     | Main entry point for sidebar rendering              |
| `ordered_agent_pane_ids()`   | src/client/shell/sidebar.rs:130-140     | Returns ordered agent pane IDs by priority or label |
| `pane_details()`             | src/workspace/aggregate.rs:77-84       | Aggregates agent pane details for a workspace        |
| `aggregate_state()`          | src/workspace/aggregate.rs:61-75       | Computes aggregate agent state across a workspace    |
| `ResolvedToken`              | src/ui/sidebar/tokens.rs:6-10          | Represents fully resolved sidebar display tokens     |
| `MobileItem`                 | src/client/shell/mobile.rs:14-18       | Mobile switcher navigation item structure           |

---

# Data Flow Summary

```mermaid
flowchart LR
    WorkspaceState["Workspace State (Workspaces, Tabs, Panes)"]
    TerminalState["TerminalState & Agent Detection"]
    PaneDetails["PaneDetails (state, agent label, tokens)"]
    AgentPanelEntryList["AgentPanelEntry Collection"]
    SidebarRenderer["Sidebar Render Pipeline"]
    ClientChromePref["ClientChromePreferences (Prefs Storage)"]
    SessionNavigator["Session Navigator Overlay"]
    MultiMachineEndpoint["Multi-Machine Endpoint Manager"]
    MobileSwitcher["Mobile Switcher Overlay"]

    WorkspaceState --> PaneDetails
    TerminalState --> PaneDetails
    PaneDetails --> AgentPanelEntryList
    AgentPanelEntryList --> SidebarRenderer
    MultiMachineEndpoint --> SidebarRenderer
    ClientChromePref --> SidebarRenderer
    SidebarRenderer -->|User clicks| WorkspaceState
    SidebarRenderer -->|User clicks| MultiMachineEndpoint

    SessionNavigator --> WorkspaceState
    MobileSwitcher --> WorkspaceState
    MobileSwitcher --> SidebarRenderer
```

Sources: [src/workspace/aggregate.rs:60-84](), [src/client/shell/sidebar.rs:199-209](), [src/client/shell/mobile.rs:50-74]()

---

**Sources:**

- [src/client/shell/sidebar.rs:27-209]()
- [src/client/shell/endpoint_sidebar.rs:15-177]()
- [src/client/shell/composition.rs:57-99]()
- [src/workspace/aggregate.rs:10-84]()
- [src/ui/sidebar/tokens.rs:6-122]()
- [src/client/shell/mobile.rs:14-74]()
- [src/client/shell/workspace_navigation.rs:99-171]()

---

# Page: Theming System

# Theming System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/configuration.mdx](docs/next/website/src/content/docs/configuration.mdx)
- [docs/next/website/src/content/docs/ja/configuration.mdx](docs/next/website/src/content/docs/ja/configuration.mdx)
- [docs/next/website/src/content/docs/zh-cn/configuration.mdx](docs/next/website/src/content/docs/zh-cn/configuration.mdx)
- [docs/next/website/src/data/config-reference.json](docs/next/website/src/data/config-reference.json)
- [src/app/agent_resume.rs](src/app/agent_resume.rs)
- [src/app/theme_sync.rs](src/app/theme_sync.rs)
- [src/config/theme.rs](src/config/theme.rs)
- [src/ui/sidebar.rs](src/ui/sidebar.rs)

</details>



The purpose and scope of the herdr theming system (`[src/config/theme.rs:1-196]()`) is to provide a centralized architecture to define, apply, and synchronize UI aesthetics across the entire application. It supports built-in palettes (such as Catppuccin, Tokyo Night, Nord, Gruvbox, etc.), custom color token overrides, and automatic light/dark mode switching based on host terminal appearance detection.

---

## Palette Definition and Configuration

The theming architecture relies on robust configuration structures and active color maps resolved into runtime palettes, defined and managed primarily in `[src/config/theme.rs]`.

### ThemeConfig Structure

- The `ThemeConfig` struct encapsulates how themes are selected and customized:
  - `name`: the chosen built-in theme name (default `"catppuccin"`) `[src/config/theme.rs:61-63]()`.
  - `auto_switch`: a boolean flag to enable host terminal light/dark appearance tracking, which triggers automatic theme switching `[src/config/theme.rs:64-65]()`.
  - `dark_name` and `light_name`: theme names to use specifically when `auto_switch` detects a dark or light appearance respectively `[src/config/theme.rs:66-69]()`.
  - `custom`: optional per-token color overrides to apply on top of the base theme via `CustomThemeColors` `[src/config/theme.rs:70-72]()`.

Built-in theme names supported are enumerated in the constant `THEME_NAMES` and normalized via `canonical_theme_name(name: &str)` to handle aliases and ensure a single canonical name per theme `[src/config/theme.rs:4-47]()`.

### Color Parsing

Colors supplied as strings in the configuration (hex, named, rgb function, reset aliases) are parsed into ratatui-compatible `Color` objects by `parse_color(s: &str)` `[src/config/theme.rs:153-196]()`:

- Accepts:
  - Hex colors: `#rrggbb`, `#rgb`
  - Named colors, e.g. `"red"`, `"blue"`
  - RGB notation: `rgb(r,g,b)` where r/g/b are 0-255
  - Reset aliases: `"reset"`, `"default"`, `"none"`, `"transparent"` (mapped to `Color::Reset`)

Sources: `[src/config/theme.rs:1-196]()`

---

## Host Appearance Detection and Terminal Theme Sync

Herdr supports automatic theme switching by detecting the host terminal's light or dark mode setting and acquiring terminal color palettes.

### TerminalTheme and HostAppearance

Defined in `[src/terminal_theme.rs:1-80]()`, these are key types:

- `HostAppearance`: an enum with variants `Dark` and `Light` representing terminal appearance modes.
- `RgbColor`: struct holding RGB triplets for colors.
- `TerminalTheme`: holds the foreground, background, and a 256-color palette queried from the terminal.

### OSC Queries and Parsing

Herdr sends OSC (Operating System Command) sequences to query terminal colors and parses responses to decode colors from the terminal's response sequences. If explicit dark/light appearance info is not available, `RgbColor::inferred_appearance()` infers the mode from luminance computations on background colors.

Sources: `[src/terminal_theme.rs:1-80]()`

---

## Theme Synchronization Data Flow

Synchronization of the detected host terminal appearance and theme with the application's rendering is handled in the `App` struct (`[src/app/theme_sync.rs:1-129]()`). The core methods are:

- `set_host_terminal_appearance_state(appearance: Option<HostAppearance>, explicit: bool) -> bool`: Updates the app's internal state for host terminal appearance, applies it to all pane runtimes, and triggers UI refresh if changed `[src/app/theme_sync.rs:31-65]()`.
- `set_host_terminal_theme(theme: TerminalTheme) -> bool`: Sets the queried terminal color theme, applies it to pane runtimes, and requests UI redraw if changed `[src/app/theme_sync.rs:20-29]()`.
- `refresh_effective_app_theme() -> bool`: Resolves the final theme palette to use, considering auto-switch logic and configuration, and marks the UI as needing render `[src/app/theme_sync.rs:99-112]()`.

Title: Theme Synchronization Flow

```mermaid
graph TD
    subgraph "Theme Sync Module src/app/theme_sync.rs"
        SetAppearance["App::set_host_terminal_appearance_state"] --> ApplyAppearance["App::apply_host_terminal_appearance_to_panes"]
        SetAppearance --> RefreshTheme["App::refresh_effective_app_theme"]
        SetTheme["App::set_host_terminal_theme"] --> ApplyTheme["App::apply_host_terminal_theme_to_panes"]
    end
    subgraph "Terminal Runtime"
        ApplyAppearance --> TerminalRuntime["TerminalRuntime"]
        ApplyTheme --> TerminalRuntime
    end
```
Sources: `[src/app/theme_sync.rs:1-129]()`, `[src/terminal_theme.rs:1-80]()`

---

## Theme Application and UI Rendering

Once the effective theme is resolved (including base theme, auto-switch light/dark choice, and custom overrides), the UI state (`AppState`) stores the current palette and theme name.

- The palette (`Palette`) contains discrete colors like `text`, `accent`, `surface0`, etc., drawn from the active theme.
- Rendering passes consume this palette for consistent style across panels and views.

Title: UI Theme Rendering Pipeline

```mermaid
graph TD
    subgraph "Theme Resolution src/app/theme_sync.rs"
        RefreshEffectiveAppTheme["App::refresh_effective_app_theme"] --> ResolveEffectiveTheme["resolve_effective_theme"]
    end
    subgraph "State Storage src/app/state.rs"
        ResolveEffectiveTheme --> AppState["AppState"]
        AppState --> Palette["Palette"]
    end
    subgraph "UI Rendering src/ui/"
        Palette --> SidebarAgentRows["sidebar_agent_rows"]
        Palette --> ResolvedTokenSpans["resolved_token_spans"]
    end
```
Sources: `[src/app/theme_sync.rs:99-112]()`, `[src/ui/sidebar.rs:1-114]()`

---

## Configuration Reference and Custom Overrides

User-level theme configuration options in `config.toml` allow defining base themes, auto-switching behavior, and detailed custom token overrides:

```toml
[theme]
name = "catppuccin"
auto_switch = false
dark_name = "tokyo-night"
light_name = "catppuccin-latte"

[theme.custom]
accent = "#f5c2e7"
panel_bg = "#1c1c1c"
```

Sources: `[docs/next/website/src/data/config-reference.json:40-166]()`, `[src/config/theme.rs:61-126]()`

---

# Page: Client Shell Architecture

# Client Shell Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/quick-start.mdx](docs/next/website/src/content/docs/quick-start.mdx)
- [src/client/shell/actions.rs](src/client/shell/actions.rs)
- [src/client/shell/aggregate_navigation.rs](src/client/shell/aggregate_navigation.rs)
- [src/client/shell/context_menu.rs](src/client/shell/context_menu.rs)
- [src/client/shell/copy_mode.rs](src/client/shell/copy_mode.rs)
- [src/client/shell/mouse.rs](src/client/shell/mouse.rs)
- [src/client/shell/overlay_input.rs](src/client/shell/overlay_input.rs)
- [src/client/shell/overlays.rs](src/client/shell/overlays.rs)
- [src/client/shell/settings.rs](src/client/shell/settings.rs)
- [src/client/shell/state.rs](src/client/shell/state.rs)
- [src/client/shell/tests/agents_worktrees_notifications.rs](src/client/shell/tests/agents_worktrees_notifications.rs)
- [src/client/shell/tests/chrome_context.rs](src/client/shell/tests/chrome_context.rs)
- [src/client/shell/tests/close_pane.rs](src/client/shell/tests/close_pane.rs)
- [src/client/shell/tests/copy.rs](src/client/shell/tests/copy.rs)
- [src/client/shell/tests/endpoint_requests.rs](src/client/shell/tests/endpoint_requests.rs)
- [src/client/shell/tests/graphics.rs](src/client/shell/tests/graphics.rs)
- [src/client/shell/tests/mod.rs](src/client/shell/tests/mod.rs)
- [src/client/shell/tests/mouse_selection.rs](src/client/shell/tests/mouse_selection.rs)
- [src/client/shell/tests/startup_overlays.rs](src/client/shell/tests/startup_overlays.rs)
- [src/client/shell/word_selection.rs](src/client/shell/word_selection.rs)
- [src/client/shell/worktrees.rs](src/client/shell/worktrees.rs)
- [src/ui/onboarding.rs](src/ui/onboarding.rs)

</details>



This wiki page documents the technical architecture of the client-owned Terminal User Interface (TUI) shell residing under `src/client/shell`. It explains key components including `ClientShellState`, composition and surface patching, overlays and menus, copy mode, notifications, mobile mode, and the comprehensive shell test suite. The shell handles rendering locally, enabling rich and responsive TUI interactions without server round-trips.

---

## 1. Shell State and Configuration (`ClientShellState` & `ClientShellConfig`)

The client shell operates as a stateful controller through the `ClientShellState` struct, managing user inputs, local layout and rendering logic, and interaction with remote endpoints. Its behavior is governed by an extensive configuration encapsulated in `ClientShellConfig`, defined in `[src/client/shell/state.rs:15-54]`:

```rust
pub(crate) struct ClientShellConfig {
    pub(super) sidebar_width: u16,
    pub(super) sidebar_min_width: u16,
    pub(super) sidebar_max_width: u16,
    pub(super) sidebar_start_collapsed: bool,
    pub(super) sidebar_collapsed_mode: SidebarCollapsedModeConfig,
    pub(super) mobile_width_threshold: u16,
    pub(super) tab_bar_position: TabBarPositionConfig,
    pub(super) hide_tab_bar_when_single_tab: bool,
    pub(super) spaces: SpacesSidebarConfig,
    pub(super) agents: crate::config::AgentsSidebarConfig,
    pub(super) agent_panel_sort: crate::config::AgentPanelSortConfig,
    pub(super) status_indicators: crate::config::StatusIndicatorStyle,
    pub(super) sound_enabled: bool,
    pub(super) toast_delivery: crate::config::ToastDelivery,
    pub(super) toast_delay_seconds: u64,
    pub(super) toast_position: crate::config::ToastHerdrPosition,
    pub(super) copy_on_select: bool,
    pub(super) clipboard_toast_enabled: bool,
    pub(super) clipboard_toast_position: crate::config::ToastClipboardPosition,
    pub(super) theme_name: String,
    pub(super) theme_runtime: crate::app::state::ThemeRuntimeConfig,
    pub(super) palette: Palette,
    pub(super) keybinds: LiveKeybindConfig,
    pub(super) local_keys: crate::config::KeysConfig,
    pub(super) keybinding_source: ClientShellKeybindingSource,
    pub(super) prompt_new_tab_name: bool,
    pub(super) prompt_new_workspace_name: bool,
    pub(super) confirm_close: bool,
    pub(super) mouse_capture: bool,
    pub(super) mouse_scroll_lines: usize,
    pub(super) right_click_passthrough_modifiers: Option<crossterm::event::KeyModifiers>,
    pub(super) redraw_on_focus_gained: bool,
    pub(super) switch_ascii_input_source_in_prefix: bool,
    pub(super) local_config_path: std::path::PathBuf,
    pub(super) preferences_path: Option<std::path::PathBuf>,
    pub(super) preferences: preferences::ClientChromePreferences,
    pub(super) startup_config_diagnostic: Option<String>,
    pub(super) startup_onboarding: bool,
}
```

This configuration covers sidebar dimensions, mobile thresholds, tab bar behavior, sidebar sub-configurations (spaces, agents), visual styling themes and palettes, keybinding sets from local and endpoint sources, and preferences for user prompts or confirmation.

Layout positioning for UI regions like sidebar, tab bar, mobile header, and pane surface is represented by the `ClientShellLayout` type `[src/client/shell/state.rs:56-62]`:

```rust
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub(super) struct ClientShellLayout {
    pub sidebar: Rect,
    pub tab_bar: Rect,
    pub mobile_header: Rect,
    pub pane_surface: Rect,
}
```

### Diagram: Shell State & Control Flow

```mermaid
graph TD
    ClientShellConfig["ClientShellConfig"] -->|configuration drives| ClientShellState["ClientShellState"]
    ClientShellState -->|calculates layout| ClientShellLayout["ClientShellLayout"]
    ClientShellState -->|stores mouse hit regions| ShellHitMap["ShellHitMap"]
    ClientShellState -->|performs composition| compose["ClientShellState::compose"]
    compose -->|produces| ComposedFrame["ComposedFrame"]
```
Sources: `[src/client/shell/state.rs:1-178](), [src/client/shell/composition.rs:1-172]()`

---

## 2. Composition, Surface Patching, and Hit Testing

### Client-Side Composition Pipeline

The shell performs terminal UI composition locally by integrating the snapshot of remote endpoint surfaces with local chrome elements — sidebar, tab bar, notifications, overlays, menus, and copy mode. This design allows responsive interactions like scrolling and drag-select to happen instantly without server latency.

The core composition entry point in `ClientShellState` is the `compose` method (`[src/client/shell/composition.rs:150-172]()`):

```rust
pub(crate) fn compose(
    &mut self,
    cols: u16,
    rows: u16,
) -> Option<crate::client::frame_output::ComposedFrame>
```

When there is no active snapshot or the endpoint is offline, the shell falls back to rendering a local view (`compose_unavailable`, `[src/client/shell/composition.rs:23-148]()`) indicating the connection status. Composition coordinates several rendering layers:

- Sidebar (workspace and endpoint sidebar)
- Tab bar with overflow controls (`[src/client/shell/tests/chrome_context.rs:4-47]()`)
- Pane surfaces with terminal output and graphics
- Notifications and toasts
- Overlays and modal dialogs (help, settings, rename prompts)
- Copy-mode highlights and mouse interaction surfaces

### Hit Testing (`ShellHitMap`)

Composition records interactive hit regions in the `ShellHitMap` structure (`[src/client/shell/state.rs:84-141]()`), mapping rectangular areas to semantic target entities such as endpoints, machines, workspaces, tabs, panes, agents, and sidebar controls:

```rust
#[derive(Default)]
pub(super) struct ShellHitMap {
    pub(super) machines: Vec<MachineHit>,
    pub(super) workspaces: Vec<WorkspaceHit>,
    pub(super) workspace_body: Rect,
    pub(super) workspace_scrollbar: Rect,
    pub(super) workspace_scroll_metrics: Option<crate::pane::ScrollMetrics>,
    pub(super) workspace_max_scroll: usize,
    pub(super) tabs: Vec<(Rect, String)>,
    pub(super) panes: Vec<PaneHit>,
    pub(super) popup: Option<PaneHit>,
    pub(super) pane_splits: Vec<PaneSplitHit>,
    pub(super) agents: Vec<(Rect, String)>,
    pub(super) endpoint_agents: Vec<(Rect, ClientEndpointId, String)>,
    pub(super) agent_body: Rect,
    pub(super) agent_scrollbar: Rect,
    pub(super) agent_scroll_metrics: Option<crate::pane::ScrollMetrics>,
    pub(super) agent_max_scroll: usize,
    // Additional UI elements (sidebar divider, new tab/workspace buttons, mobile switch)
}
```

Hit maps are crucial for routing mouse clicks, drags, context menus, and scrolling events to appropriate logic and remote requests.

### Diagram: Composition Data Flow and Hit Testing

```mermaid
graph LR
    ClientShellState["ClientShellState"] --> compose["ClientShellState::compose"]
    compose --> renderSidebar["render_sidebar"]
    compose --> renderTabbar["render_tab_bar"]
    compose --> renderPanes["render_panes"]
    compose --> renderToasts["render_toasts"]
    compose --> renderOverlays["render_client_overlay"]
    compose --> renderCopySelection["render_copy_selection"]
    compose --> populateShellHitMap["ShellHitMap"]

    populateShellHitMap -->|used by| MouseInputHandler["handle_raw_events"]
```
Sources: `[src/client/shell/composition.rs:3-172](), [src/client/shell/state.rs:84-141]()`

---

## 3. Input Routing, Keybindings, and Actions

### Raw Input Handling and Filtering

Raw terminal input events (keyboard, mouse) are processed by `ClientShellState::handle_raw_events` (`[src/client/shell/mouse.rs:77-83](), [src/client/shell/tests/copy.rs:77-83]()`). The handler routes input through multiple stages:

- Checking for host terminal theme updates
- Processing raw keys into commands or text input for overlays, copy mode, or pane input
- Recognizing mouse clicks, drags, wheel actions, scrollbars, and title bar interactions

### Keybinding Resolution and Action Dispatch

When a keybinding is matched to a known action, `ClientShellState::record_binding` (`[src/client/shell/actions.rs:4-153]()`) executes the corresponding behavior:

```rust
pub(super) fn record_binding(
    &mut self,
    binding: crate::input::KeybindMatch,
    outcome: &mut ClientShellInput,
)
```

Actions include toggling the sidebar, opening help/settings overlays, creating/renaming/closing workspaces or tabs, resizing panes, scrolling agent lists, and detaching sessions.

### Diagram: Input Handling and Action Dispatch Pipeline

```mermaid
graph TD
    RawInputEvent["RawInputEvent"] -->|handle_raw_events| handleRaw["ClientShellState::handle_raw_events"]
    handleRaw -->|theme update detection| HostThemeUpdate["HostThemeUpdate"]
    handleRaw -->|key routing| handleKey["ClientShellState::handle_key"]
    handleKey -->|invoke bindings| recordBinding["ClientShellState::record_binding"]
    recordBinding -->|produce| ClientShellInput["ClientShellInput"]
```
Sources: `[src/client/shell/actions.rs:4-153]()`

---

## 4. Copy Mode, Selection, and Word Selection

### Selection Model

Text selection is managed by a dedicated `Selection` struct abstracted in `[src/selection.rs:34-44]`:

```rust
pub struct Selection<P = PaneId> {
    pub pane_id: P,
    anchor: (u32, u16),
    cursor: (u32, u16),
    phase: Phase,
}
```

The phases include `Anchored`, `Dragging`, and `Done` (`[src/selection.rs:21-31]()`). Selections are tracked in terminal buffer coordinates to remain stable across scroll offset changes (`[src/selection.rs:12-13]()`).

### Selection Interaction Lifecycle

- **MouseDown:** Anchors selection without highlighting immediately (`[src/selection.rs:47-57]()`).
- **MouseDrag:** Expands the selection region, updating highlighting (`[src/selection.rs:116-128]()`).
- **MouseUp:** Finalizes selection for copy or manipulation (`[src/selection.rs:132-139]()`).

Sources: `[src/selection.rs:1-193](), [src/client/shell/tests/copy.rs:1-132]()`

---

## 5. Overlays, Menus, and the Endpoint Sidebar

### Overlays

The shell supports multiple modal overlays presented above the shell UI (`[src/client/shell/overlays.rs:36-84]()`), including:

- Help overlay and search queries (`[src/client/shell/tests/copy.rs:4-18]()`)
- Settings panel (`[src/client/shell/overlays.rs:70-72]()`)
- Workspace and tab renaming prompts
- Worktree creation, opening, and removal dialogs (`[src/client/shell/overlays.rs:73-81]()`)
- Product announcements and release notes (`[src/client/shell/overlay_input.rs:4-102]()`)
- Navigator overlay and context menus (`[src/client/shell/overlays.rs:67-82](), [src/client/shell/context_menu.rs:1-124]()`)

### Endpoint Sidebar and Multi-Machine Federation

The sidebar renders a multi-machine catalog, indicating each machine's connection status, active workspaces, and agent states. This enables unified navigation across local and remote SSH endpoints. Collapsed endpoint groups retain focus states without consuming layout space.

### Diagram: Natural Language to Code Entity Mapping for Sidebar and Overlays

```mermaid
graph TD
    EndpointSidebarUI["EndpointSidebarUI"] --> renderExp["render_expanded / render_collapsed"]
    renderExp --> ShellRenderState["ShellRenderState"]
    ShellRenderState --> ClientShellConfig["ClientShellConfig"]
    ClientShellConfig --> Palette["Palette"]
    ClientShellState["ClientShellState"] --> Overlay["ClientShellOverlay"]
    Overlay --> OverlayInputRouting["OverlayInputRouting"]
    OverlayInputRouting --> KeybindingActions["ClientShellState::record_binding"]
```
Sources: `[src/client/shell/overlays.rs:36-84](), [src/client/shell/context_menu.rs:1-124]()`

---

## 6. Notifications and Mobile Mode

### Notifications and Toasts

Notifications are semantic messages rendered as toasts overlaying the UI at configurable screen positions (`[src/client/shell/state.rs:29-34]()`). Toast delivery mechanisms and animation delays are fully customizable via configuration (`[src/client/shell/state.rs:29-30]()`).

### Mobile Mode

The client supports a mobile mode that adapts the layout to constrained horizontal widths (`[src/client/shell/state.rs:21]()`), toggling between workspace browsing, tab selection, and agent interaction optimized for smaller screens. Mobile UI hit regions and scroll controls are managed in `ShellHitMap` (`[src/client/shell/state.rs:110-113]()`) to maintain fluid touch or keyboard navigation.

Sources: `[src/client/shell/state.rs:21-34](), [src/client/shell/state.rs:110-113]()`

---

## 7. Shell Tests and Validation

The shell's implementation is extensively validated through integration-like test suites located under `src/client/shell/tests/`. These tests cover:

- Mouse hit testing stability for workspace, tab, and pane interactions (`[src/client/shell/tests/agents_worktrees_notifications.rs:4-50]()`)
- Workspace grouping and collapsing behaviors in the sidebar (`[src/client/shell/tests/agents_worktrees_notifications.rs:93-172]()`)
- Tab overflow and scrolling controls in client-owned tab bars (`[src/client/shell/tests/chrome_context.rs:4-47]()`)
- Copy mode selection repaint cadence and auto-scroll timers (`[src/client/shell/tests/mouse_selection.rs:4-18]()`)
- Endpoint switching preserving agent scrolling positions and multiprojection states
- Overlay input routing correctness and dismissal flows (`[src/client/shell/tests/copy.rs:4-18]()`)

### Diagram: Shell Architecture Testing Scope to Code Mapping

```mermaid
graph TD
    ClientShellTests["ClientShellTests"] --> MouseHitStability["MouseHitStability"]
    ClientShellTests --> SidebarWorkspaceBehavior["SidebarWorkspaceBehavior"]
    ClientShellTests --> CopyModeSelection["CopyModeSelection"]
    ClientShellTests --> GraphicsSurfacePatching["GraphicsSurfacePatching"]
    ClientShellTests --> OverlayInputNavigation["OverlayInputNavigation"]

    ClientShellTests --> ClientShellState["ClientShellState"]
    ClientShellTests --> ClientShellConfig["ClientShellConfig"]
```
Sources: `[src/client/shell/tests/agents_worktrees_notifications.rs:1-179](), [src/client/shell/tests/chrome_context.rs:1-184](), [src/client/shell/tests/mouse_selection.rs:1-70]()`

---

# Summary

The client shell combines a richly configurable, stateful architecture with sophisticated client-side rendering, input routing, and interaction management. It orchestrates a multi-machine terminal UI with overlays, copy mode, notifications, and a responsive mobile layout. Client-side composition and hit testing minimize latency and ensure responsiveness. Comprehensive testing guarantees reliability across all supported features.

Sources:
- `[src/client/shell/state.rs:1-178]()`
- `[src/client/shell/composition.rs:1-172]()`
- `[src/client/shell/actions.rs:1-153]()`
- `[src/selection.rs:1-193]()`
- `[src/client/shell/overlays.rs:1-163]()`
- `[src/client/shell/tests/copy.rs:1-54]()`
- `[src/client/shell/tests/chrome_context.rs:1-47]()`
- `[src/client/shell/tests/mouse_selection.rs:1-70]()`

---

# Page: API and CLI Reference

# API and CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/agent-automation.mdx](docs/next/website/src/content/docs/agent-automation.mdx)
- [docs/next/website/src/content/docs/cli-reference.mdx](docs/next/website/src/content/docs/cli-reference.mdx)
- [docs/next/website/src/content/docs/ja/agent-automation.mdx](docs/next/website/src/content/docs/ja/agent-automation.mdx)
- [docs/next/website/src/content/docs/ja/cli-reference.mdx](docs/next/website/src/content/docs/ja/cli-reference.mdx)
- [docs/next/website/src/content/docs/zh-cn/agent-automation.mdx](docs/next/website/src/content/docs/zh-cn/agent-automation.mdx)
- [docs/next/website/src/content/docs/zh-cn/cli-reference.mdx](docs/next/website/src/content/docs/zh-cn/cli-reference.mdx)
- [src/api/mod.rs](src/api/mod.rs)
- [src/api/schema.rs](src/api/schema.rs)
- [src/cli.rs](src/cli.rs)
- [src/cli/agent.rs](src/cli/agent.rs)
- [src/cli/spec.rs](src/cli/spec.rs)
- [tests/api_ping.rs](tests/api_ping.rs)
- [tests/cli/agents.rs](tests/cli/agents.rs)

</details>



Herdr provides a robust set of external interfaces designed for both interactive use and programmatic automation. The system follows a client/server architecture where the CLI communicates with a background server process via a Unix domain socket using a JSON-RPC 2.0-inspired protocol [docs/next/website/src/content/docs/cli-reference.mdx:6](). This page offers a high-level overview of these external interfaces.

## Purpose and Scope

This page serves as an overview of Herdr's external interfaces. As a parent page, it introduces the core concepts of the socket API, CLI command hierarchy, and agent automation features. For exhaustive technical details, request schemas, method definitions, and subcommand references, consult the respective child pages:
- [Socket API](#6.1) — Unix socket / named pipe JSON-RPC API: Method enum, framing, event subscriptions, protocol versioning, OpenAPI schema.
- [CLI Commands](#6.2) — All herdr subcommands, CLI spec, protocol guard, ApiClient usage.
- [Agent Automation API](#6.3) — herdr agent subcommands for scripting: start/prompt/send-keys/wait, agent.view, pane.wait_for_output.

---

## Interface Architecture

The primary entry point for all external interaction is the `herdr` binary. Depending on the arguments provided, it either starts a session server or acts as a client that dispatches requests to an existing server [src/cli/spec.rs:8-49]().

```mermaid
graph TD
    subgraph "ExternalInterfaces"
        CLI["herdr CLI"]
        Scripts["External Scripts/Tools"]
    end

    subgraph "TransportLayer"
        UDS["Unix Domain Socket<br/>HERDR_SOCKET_PATH"]
    end

    subgraph "ServerProcess"
        Dispatcher["API Request Dispatcher"]
        EH["EventHub Pub/Sub"]
        AppState["App State Orchestrator"]
    end

    CLI -->|"JSON-RPC"| UDS
    Scripts -->|"JSON-RPC"| UDS
    UDS --> Dispatcher
    Dispatcher --> AppState
    AppState --> EH
    EH -->|"Events"| UDS
```
**Diagram Title: Herdr Client-Server Communication Flow**  
Sources: [src/api/mod.rs:9-10](), [src/cli/spec.rs:8-49]()

---

## Socket API (JSON-RPC)

The Socket API is the low-level foundation for all Herdr communication. It uses line-delimited JSON objects sent over a Unix domain socket for protocol framing and transport [tests/api_ping.rs:178-182](). The socket path location is controlled by the active socket path resolution logic [src/api/mod.rs:34-36]().

### Key Concepts
- **Request/Response Framing**: Each request is a JSON object with a unique `id` and a `method` name string specifying the action, along with associated `params` [src/api/schema.rs:37-41]().
- **Method Dispatch**: The server supports a comprehensive set of methods organized in dot notation (e.g., `workspace.create`, `agent.prompt`, `pane.split`) [src/api/schema.rs:61-125]().
- **Event Subscriptions**: Clients can subscribe to real-time events such as workspace changes, tab updates, pane output, and agent state changes via event subscription mechanisms [src/api/mod.rs:9-10]().

For details on framing, method enums, event subscription usage, versioning guarantees, and protocol schema, see [Socket API](#6.1).

**Sources:** [src/api/mod.rs:9-36](), [src/api/schema.rs:37-125](), [tests/api_ping.rs:178-182]()

---

## CLI Command Hierarchy

The `herdr` CLI wraps the socket API to provide a human-usable and script-friendly interface for all server operations. It dispatches subcommands to perform actions reflecting the internal resource hierarchy: server, workspace, tab, pane, agent, machine, plugin, and more [src/cli/spec.rs:32-49]().

```mermaid
graph TD
    herdr["herdr binary"]
    herdr --> server_cmd["server"]
    herdr --> workspace_cmd["workspace"]
    herdr --> tab_cmd["tab"]
    herdr --> pane_cmd["pane"]
    herdr --> agent_cmd["agent"]
    herdr --> machine_cmd["machine"]

    server_cmd --> server_stop["stop / reload-config"]
    workspace_cmd --> workspace_create["create / list / focus / rename / close"]
    tab_cmd --> tab_create["create / list / focus / rename / close"]
    pane_cmd --> pane_split["split / move / resize / swap / zoom / read"]
    agent_cmd --> agent_wait["start / prompt / wait / rename / focus"]
    machine_cmd --> machine_list["list / add / remove"]
```
**Diagram Title: Herdr CLI Command Hierarchy**  
Sources: [src/cli/spec.rs:32-49]()

The CLI uses the `ApiClient` abstraction to manage socket connections, apply protocol version checks, and serialize requests [src/cli.rs:5-6](). Commands support routing to remote endpoints and saved SSH machines with a `--machine` flag, facilitating distributed multi-machine control [docs/next/website/src/content/docs/cli-reference.mdx:72-81]().

For authoritative command and flag references, usage examples, and CLI protocol guard rules, see [CLI Commands](#6.2).

**Sources:** [docs/next/website/src/content/docs/cli-reference.mdx:72-81](), [src/cli.rs:5-6](), [src/cli/spec.rs:32-49]()

---

## Agent Automation API

A specialized subset of the CLI and Socket API targets AI coding agents and automation workflows. This Agent Automation API empowers external scripts and agents to inspect terminal contents, send inputs, and manage agent lifecycle programmatically [docs/next/website/src/content/docs/agent-automation.mdx:6-7]().

### Key Features
- **State Observation**: Read pane text output or wait for specific output patterns via `pane.read` and `agent.wait`, enabling state-driven automation [docs/next/website/src/content/docs/agent-automation.mdx:63-70]().
- **Input Injection**: Send synthesized key sequences or text inputs to agents or panes precisely using `agent.send_keys` and input configuration methods [docs/next/website/src/content/docs/agent-automation.mdx:63-70]().
- **Lifecycle Management**: Launch supported agents inside panes (`agent.start`), query their status (`working`, `idle`, `blocked`, `done`), and rename/focus agents for integration with UI and workflows [docs/next/website/src/content/docs/agent-automation.mdx:44-46](), [src/api/schema.rs:81-92]().
- **Agent Views**: Agents can declare dedicated view state within panes via `agent.view.set` and clear with `agent.view.clear` for enhanced UI presentation [src/api/schema.rs:87-88]().

For detailed scripting primitives, usage patterns, and the CLI's `agent` subcommand group, see [Agent Automation API](#6.3).

**Sources:** [docs/next/website/src/content/docs/agent-automation.mdx:6-46](), [docs/next/website/src/content/docs/agent-automation.mdx:63-70](), [src/api/schema.rs:81-92]()

---

# Summary Diagrams: Natural Language Space to Code Entity Space

The following diagrams bridge conceptual terms to code references in the API and CLI layers.

```mermaid
graph TD
    NL_Workspace["Natural Language: Workspace"] --> Code_Workspace["Code Entity: WorkspaceCreateParams, requests workspace.create, workspace.list"]
    NL_Tab["Tab"] --> Code_Tab["Tab methods and tab endpoints"]
    NL_Pane["Pane"] --> Code_Pane["PaneSplitParams, PaneSwapParams, pane.split, pane.read"]
    NL_Agent["Agent"] --> Code_Agent["AgentStartParams, AgentPromptParams, agent.start, agent.wait"]
```
**Diagram Title: Linking User Concepts to Core Code Entities**  
Sources: [src/api/schema.rs:37-125]()

```mermaid
graph TD
    NL_CLI["CLI Command"] --> Code_CLI["src/cli/spec.rs:command definition and dispatch"]
    NL_SocketAPI["Socket API"] --> Code_Socket["src/api/schema.rs:Request struct and Method enum"]
    NL_ApiClient["API Client"] --> Code_ApiClient["src/api/client.rs:ApiClient struct and error handling"]
    NL_AgentSub["Agent CLI"] --> Code_AgentSub["src/cli/agent.rs:run_agent_command"]
```
**Diagram Title: Linking Interface Concepts to Implementation Modules**  
Sources: [src/api/schema.rs:37-41](), [src/cli.rs:5-6](), [src/cli/agent.rs:20-65](), [src/cli/spec.rs:8-49]()

---

For more in-depth technical detail, please refer to the child pages:  
- [Socket API](#6.1)  
- [CLI Commands](#6.2)  
- [Agent Automation API](#6.3)

---

# Page: Socket API

# Socket API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/api/herdr-api.schema.json](docs/next/api/herdr-api.schema.json)
- [docs/next/website/src/content/docs/ja/socket-api.mdx](docs/next/website/src/content/docs/ja/socket-api.mdx)
- [docs/next/website/src/content/docs/socket-api.mdx](docs/next/website/src/content/docs/socket-api.mdx)
- [docs/next/website/src/content/docs/zh-cn/socket-api.mdx](docs/next/website/src/content/docs/zh-cn/socket-api.mdx)
- [src/api/schema/agents.rs](src/api/schema/agents.rs)
- [src/api/schema/common.rs](src/api/schema/common.rs)
- [src/api/schema/events.rs](src/api/schema/events.rs)
- [src/api/schema/panes.rs](src/api/schema/panes.rs)
- [src/api/schema/server.rs](src/api/schema/server.rs)
- [src/api/schema/tabs.rs](src/api/schema/tabs.rs)
- [src/api/schema/tests.rs](src/api/schema/tests.rs)
- [src/api/schema/workspaces.rs](src/api/schema/workspaces.rs)
- [src/api/schema/worktrees.rs](src/api/schema/worktrees.rs)
- [src/api/server.rs](src/api/server.rs)
- [src/api/subscriptions.rs](src/api/subscriptions.rs)
- [src/api/wait.rs](src/api/wait.rs)
- [src/app/api/plugins/context.rs](src/app/api/plugins/context.rs)
- [src/cli/pane.rs](src/cli/pane.rs)
- [src/cli/status.rs](src/cli/status.rs)
- [src/remote.rs](src/remote.rs)
- [src/remote/host.rs](src/remote/host.rs)
- [tests/cli/panes.rs](tests/cli/panes.rs)

</details>



Herdr exposes a local Unix domain socket (or Named Pipe on Windows) JSON-RPC 2.0 interface designed for external scripts, tools, and AI coding agents to inspect and control a running Herdr server. This page covers the implementation details of the Socket API, including the `Method` enum, protocol framing, event subscriptions, protocol versioning, and OpenAPI schema generation.

Sources: [src/api/mod.rs:20-36](), [src/api/server.rs:62-168]()

---

## Protocol Framing and Lifecycle

The API communication occurs over a local socket located at the path defined by the `HERDR_SOCKET_PATH` environment variable (`[src/api/mod.rs:20]()`), defaulting to the active session's runtime socket path (`[src/api/mod.rs:34-36]()`). The server binds a local socket listener using `bind_local_listener` (`[src/api/server.rs:90]()`) and manages incoming connections via `run_accept_loop` (`[src/api/server.rs:178-191]()`).

### Connection Handling and Security
- **Socket Permissions:** The socket file permissions are explicitly restricted to owner-only read/write access (`0o600`) via `restrict_socket_permissions` (`[src/api/server.rs:29-91]()`).
- **Connection Workers:** When a client connects, the server spawns a dedicated worker thread (`herdr-api-conn`) using `spawn_connection_handler` (`[src/api/server.rs:172-176]()`) to parse JSON-RPC framed requests line-by-line.
- **Cleanup on Shutdown:** `ServerHandle` implements `Drop` to ensure the socket file is safely cleaned up if owned by the server process (`[src/api/server.rs:44-59]()`).

### Protocol Versioning and Guard
Herdr enforces protocol compatibility using version flags and capability exchanges:
- The protocol generation is declared via `ServerCapabilities` (`[src/api/server.rs:70-78]()`) and bundled into the JSON schema specification (`[docs/next/api/herdr-api.schema.json:3-3]()`).
- Clients and servers verify protocol alignment on connection initialization to prevent state corruption from mismatched client versions.

Sources: [src/api/server.rs:29-176](), [src/api/mod.rs:20-36](), [docs/next/api/herdr-api.schema.json:1-5]()

---

## Method Dispatch and Data Flow

The socket API dispatches incoming requests against a strongly-typed `Method` enum defined using macro expansions (`[src/api/schema/tests.rs:49-63]()`). Each variant maps to a dot-separated method string (e.g., `"workspace.create"`, `"pane.split"`, `"agent.wait"`).

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserCLI["CLI_or_Agent_Tool"]
    end

    subgraph "Code_Entity_Space"
        SocketAPI["Unix_Socket_Or_Named_Pipe\n(src/api/server.rs)"]
        Handler["start_server_inner\n(src/api/server.rs)"]
        Req["Request struct\n(src/api/schema.rs)"]
        Sender["ApiRequestSender channel\n(src/api/mod.rs)"]
        AppLoop["App Event Loop\n(src/app/mod.rs)"]
    end

    UserCLI -- "Sends JSON-RPC Request" --> SocketAPI
    SocketAPI -- "Accepts stream" --> Handler
    Handler -- "Deserializes" --> Req
    Req -- "Dispatches" --> Sender
    Sender -- "Async message" --> AppLoop
```

This diagram illustrates how client requests originating from natural language scripting or CLI commands traverse the socket boundary into the core Rust code structures (`Request`, `ApiRequestSender`, and `App`).

Sources: [src/api/server.rs:81-168](), [src/api/mod.rs:16-32](), [src/api/schema/tests.rs:49-63]()

---

## Event Subscription Model

Herdr supports long-lived event subscriptions via `events.subscribe` requests, allowing clients to stream real-time notifications (`[src/api/subscriptions.rs:100-122]()`).

### Subscription Types
- **Resource Events:** Workspace, tab, and pane lifecycle events (`workspace.created`, `tab.focused`, `pane.closed`) (`[src/api/subscriptions.rs:124-161]()`).
- **Output Matching:** `pane.output_matched` subscriptions monitor pane output streams for specific substrings or regex patterns (`[src/api/subscriptions.rs:162-172]()`, `[src/api/wait.rs:22-51]()`).
- **Agent Status Changes:** Tracks AI coding agent state transitions (`[src/api/subscriptions.rs:50-58]()`).

```mermaid
sequenceDiagram
    participant Client
    participant ApiServer as "start_server_inner\n(src/api/server.rs)"
    participant EventHub as "EventHub\n(src/api/event_hub.rs)"
    participant ActiveSub as "ActiveSubscription\n(src/api/subscriptions.rs)"

    Client->>ApiServer: "events.subscribe"
    ApiServer->>EventHub: "register ActiveSubscription"
    Note over Client,ApiServer: "Connection remains open for event stream"
    EventHub->>ActiveSub: "broadcast Event"
    ActiveSub->>ApiServer: "match verified"
    ApiServer->>Client: "subscription_event JSON envelope"
```

Sources: [src/api/subscriptions.rs:100-172](), [src/api/server.rs:81-168](), [src/api/wait.rs:22-51]()

---

## OpenAPI and JSON Schema

Herdr bundles a complete JSON Schema specification representing the socket protocol (`[docs/next/api/herdr-api.schema.json:1-100]()`). This schema includes definitions for requests, success responses, error responses, and event envelopes (`[src/api/schema/tests.rs:32-46]()`).

Clients can inspect or export the schema using CLI commands:
```bash
herdr api schema
herdr api schema --json
herdr api schema --output herdr-api.schema.json
```

Sources: [src/api/schema/tests.rs:32-46](), [docs/next/api/herdr-api.schema.json:1-100]()

---

## Key API Areas and Methods

The following table summarizes the core method groups exposed by the socket API:

| Area           | Example Methods                                            | Description                                  |
|----------------|-----------------------------------------------------------|----------------------------------------------|
| **Server**     | `ping`, `server.stop`, `server.reload_config`             | Server lifecycle and configuration           |
| **Workspace**  | `workspace.create`, `workspace.list`, `workspace.focus`   | Workspace organization                       |
| **Tab**        | `tab.create`, `tab.rename`, `tab.move`, `tab.close`       | Tab management within workspaces             |
| **Pane**       | `pane.split`, `pane.send_keys`, `pane.read`, `pane.resize`| Terminal pane control and I/O                |
| **Agent**      | `agent.start`, `agent.prompt`, `agent.wait`, `agent.rename`| AI coding agent orchestration                |
| **Event**      | `events.subscribe`, `events.wait`                          | Real-time event streaming and synchronization|
| **Plugin**     | `plugin.list`, `plugin.action.invoke`, `plugin.pane.open` | Plugin integration and execution             |

Sources: [src/cli/pane.rs:1-54](), [src/api/schema/panes.rs:21-40]()

---

# References

- `src/api/server.rs` — Server socket lifecycle, connection handling, and threading model.
- `src/api/mod.rs` — API request dispatch structures and socket path resolution.
- `src/api/schema/tests.rs` — Method enum test assertions, schema serialization, and request round-trips.
- `src/api/subscriptions.rs` — Event subscription definitions and runtime filter matching.
- `src/api/wait.rs` — Output matching, agent waiting, and prompt coordination loops.
- `docs/next/api/herdr-api.schema.json` — Comprehensive API JSON Schema document.

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/agent-automation.mdx](docs/next/website/src/content/docs/agent-automation.mdx)
- [docs/next/website/src/content/docs/cli-reference.mdx](docs/next/website/src/content/docs/cli-reference.mdx)
- [docs/next/website/src/content/docs/ja/agent-automation.mdx](docs/next/website/src/content/docs/ja/agent-automation.mdx)
- [docs/next/website/src/content/docs/ja/cli-reference.mdx](docs/next/website/src/content/docs/ja/cli-reference.mdx)
- [docs/next/website/src/content/docs/zh-cn/agent-automation.mdx](docs/next/website/src/content/docs/zh-cn/agent-automation.mdx)
- [docs/next/website/src/content/docs/zh-cn/cli-reference.mdx](docs/next/website/src/content/docs/zh-cn/cli-reference.mdx)
- [src/api/mod.rs](src/api/mod.rs)
- [src/api/schema.rs](src/api/schema.rs)
- [src/cli.rs](src/cli.rs)
- [src/cli/agent.rs](src/cli/agent.rs)
- [src/cli/server.rs](src/cli/server.rs)
- [src/cli/spec.rs](src/cli/spec.rs)
- [src/server/autodetect.rs](src/server/autodetect.rs)
- [src/session.rs](src/session.rs)
- [tests/api_ping.rs](tests/api_ping.rs)
- [tests/auto_detect.rs](tests/auto_detect.rs)
- [tests/cli/agents.rs](tests/cli/agents.rs)

</details>



The purpose of this page is to document the external command-line interface for `herdr`, detailing all subcommands, the `clap`-based specification, protocol guard validation, and the utilization of `ApiClient` to communicate with the headless server over JSON-RPC sockets `[docs/next/website/src/content/docs/cli-reference.mdx:6-10]`, `[src/cli.rs:100-143]`, `[src/cli/spec.rs:8-51]`.

The `herdr` CLI serves as the primary interface for users and automation scripts to interact with the persistent headless server. It communicates over local Unix domain sockets or named pipes on Windows using structured JSON-RPC payloads `[docs/next/website/src/content/docs/cli-reference.mdx:6-9]`.

Sources: `[docs/next/website/src/content/docs/cli-reference.mdx:6-10]`, `[src/cli.rs:100-143]`, `[src/cli/spec.rs:8-51]`

---

## 1. Command Dispatch, Spec, and Protocol Guard

### CLI Entry Point and Specification

The CLI entry point function `maybe_run` in `[src/cli.rs:98-141]()` parses command-line arguments and routes subcommands to their respective module handlers. Argument parsing is specified using the `clap` crate in `[src/cli/spec.rs:8-51]()` within the `command()` function, which declares the root `herdr` command and all nested subcommands alongside their options and flags.

Key global CLI options include:
- `--session <name>`: Use or create a named persistent session `[src/cli/spec.rs:14]()`.
- `--machine <label-or-id>`: Run an API command on a saved SSH machine `[src/cli/spec.rs:15]()`.
- `--remote <target>`: Attach through SSH to a remote `herdr` server `[src/cli/spec.rs:16]()`.
- `--remote-keybindings <mode>`: Choose local or server keybindings for remote attach `[src/cli/spec.rs:18-20]()`.
- `--handoff`: Opt into live handoff mode `[src/cli/spec.rs:22]()`.
- `--default-config`: Print default configuration and exit `[src/cli/spec.rs:23]()`.
- `--skill`: Print the agent skill file and exit `[src/cli/spec.rs:24]()`.
- `-V/--version`: Print version and exit `[src/cli/spec.rs:26-31]()`.

Sources: `[src/cli.rs:98-141]()`, `[src/cli/spec.rs:8-51]()`, `[docs/next/website/src/content/docs/cli-reference.mdx:6-10]()`

---

### Subcommand Routing and Protocol Guard

The `maybe_run` function inspects the subcommand namespace and dispatches control:

```rust
match command {
    "server" => server::run_server_command(&args[2..])?,
    "api" => api::run_api_command(&args[2..])?,
    "status" => status::run_status_command(&args[2..])?,
    "workspace" => workspace::run_workspace_command(&args[2..])?,
    "pane" => pane::run_pane_command(&args[2..])?,
    // ...
    _ => return Ok(CommandOutcome::NotCli),
}
```
*(Cited from `[src/cli.rs:114-138]()`)*

Before establishing full operational parity, the protocol guard validates the server's running status and endpoint generation version against client expectations `[src/server/autodetect.rs:155-182]()`. Requests are serialized as strongly-typed `Request` structs holding a unique `id` and variant `Method` mappings generated by macros in `[src/api/schema.rs:36-45]()`.

Sources: `[src/cli.rs:114-138]()`, `[src/api/schema.rs:36-45]()`, `[src/server/autodetect.rs:155-182]()`

---

### Diagram: CLI Request Flow and Code Entity Mapping

This diagram illustrates how natural CLI input is parsed, dispatched into code paths, and then transmitted to the server socket API.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["UserTypesHerdrPaneList[\"herdr pane list\"]"]
    end

    subgraph CodeEntitySpace
        B["CommandSpec[\"src/cli/spec.rs: command()\"]"]
        C["RunPaneCommand[\"src/cli/pane.rs: run_pane_command()\"]"]
        D["PaneListHandler[\"src/cli/pane.rs: pane_list()\"]"]
        E["ApiClientSend[\"src/api/client.rs: send_request()\"]"]
        F["MethodEnum[\"src/api/schema.rs: Method::PaneList\"]"]
    end

    subgraph ServerTransportSpace
        G["SocketAPI[\"HeadlessServer Socket API\"]"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: `[src/cli.rs:98-141]()`, `[src/cli/spec.rs:8-51]()`, `[src/api/schema.rs:36-45]()`, `[docs/next/website/src/content/docs/cli-reference.mdx:6-9]()`

---

## 2. Core Subcommand Groups and Routing

### Server and Session Management

The `server` and `session` namespaces manage lifecycle operations of the headless server daemon and session persistence `[src/cli/spec.rs:38-47]()`, `[src/session.rs:31-96]()`.

| Command | Purpose | Implementation Reference |
| :--- | :--- | :--- |
| `herdr server` | Launch the headless server explicitly | `[src/cli/spec.rs:159-185]()` |
| `herdr server stop` | Stop the running server | `[src/cli/spec.rs:163]()` |
| `herdr server reload-config` | Hot-reload the running server configuration | `[src/cli/spec.rs:164]()` |
| `herdr server agent-manifests` | Show active agent detection manifests | `[src/cli/spec.rs:165-169]()` |
| `herdr session list` | List active sessions as JSON | `[src/session.rs:189-206]()` |
| `herdr session attach <name>` | Attach to a named persistent session | `[src/session.rs:31-54]()` |

Sources: `[src/cli/spec.rs:38-47]()`, `[src/session.rs:31-96]`, `[src/session.rs:189-206]()`

---

### Workspace, Worktree, Tab, and Pane

These subcommands manipulate the `herdr` hierarchical layout tree:
- **Workspace**: Top-level project or work context hosting tabs and panes `[docs/next/website/src/content/docs/cli-reference.mdx:151-161]()`.
- **Worktree**: Git worktree integration; manages checkouts as specialized workspaces `[docs/next/website/src/content/docs/cli-reference.mdx:171-178]()`.
- **Tab**: Sub-containers within a workspace for window layout grouping `[docs/next/website/src/content/docs/cli-reference.mdx:186-192]()`.
- **Pane**: Terminal sessions inside panes with commands for splitting, resizing, and sending input `[src/cli/pane.rs:12-53]()`.

Sources: `[docs/next/website/src/content/docs/cli-reference.mdx:151-192]()`, `[src/cli/pane.rs:12-53]()`

---

### Diagram: Workspace Creation Layout Mapping

Illustrates how invocation of a natural language command maps through CLI spec and into the active runtime handling workspace creation.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["CreateWorkspaceCLI[\"herdr workspace create --cwd ~/project --label api\"]"]
    end

    subgraph CodeEntitySpace
        B["WorkspaceCommandSpec[\"src/cli/spec.rs: workspace_command()\"]"]
        C["RunWorkspaceCommand[\"src/cli/workspace.rs: run_workspace_command()\"]"]
        D["WorkspaceCreateParams[\"WorkspaceCreateParams struct\"]"]
        E["MethodWorkspaceCreate[\"Method::WorkspaceCreate variant\"]"]
    end

    subgraph RuntimeSpace
        F["AppHandleWorkspaceCreate[\"App::handle_workspace_create\"]"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Sources: `[src/cli/spec.rs:192-194]()`, `[src/cli/workspace.rs]()`, `[src/api/schema.rs:36-62]()`

---

### Agent, Machine, and Utility Commands

- **Agent**: Exposes automation primitives to launch, interact, monitor, and control AI coding assistants (`agent start`, `agent prompt`, `agent wait`) `[src/cli/spec.rs:44]()`, `[src/api/schema.rs:81-92]()`.
- **Machine**: Manages saved SSH machine profiles for remote API execution using the global `--machine` prefix `[docs/next/website/src/content/docs/cli-reference.mdx:52-82]()`.
- **Completion**: Generates shell completion scripts for `bash`, `zsh`, `fish`, `powershell`, and `elvish` `[src/cli/spec.rs:32]`, `[docs/next/website/src/content/docs/cli-reference.mdx:89-98]()`.

Sources: `[src/cli/spec.rs:32-44]()`, `[docs/next/website/src/content/docs/cli-reference.mdx:52-98]()`, `[src/api/schema.rs:81-92]()`

---

## 3. ApiClient Usage and Request/Response Protocol

### JSON-RPC and Strongly-Typed Request Structs

The `ApiClient` class (`[src/api/client.rs]`) manages connection lifecycles over Unix domain sockets or named pipes. Every request is wrapped in a `Request` envelope structure defined in `[src/api/schema.rs:36-41]()`:

```rust
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize, schemars::JsonSchema)]
pub struct Request {
    pub id: String,
    #[serde(flatten)]
    pub method: Method,
}
```
*(Cited from `[src/api/schema.rs:36-41]()`)*

Operations are defined macro-declaratively (`operations::define_operations!`), pairing each method name string (e.g., `"workspace.create"`, `"pane.split"`) with corresponding parameter types, presentation impact flags, and client-shell admission rules `[src/api/schema.rs:45-130]()`.

Sources: `[src/api/client.rs]()`, `[src/飞api/schema.rs:36-130]()`

---

### Safe CLI Pipe Output & Buffering

CLI printing macros (`print!` and `println!`) invoke `crate::platform::begin_cli_output()` to manage pipeline behavior and prevent unhandled `SIGPIPE` crashes when piping output to commands like `head` or `jq` `[src/cli.rs:8-20]()`. Response printing functions such as `print_read_response` handle JSON error inspection and standard stream output `[src/cli.rs:83-92]()`.

Sources: `[src/cli.rs:8-20]`, `[src/cli.rs:83-92]()`

---

### Diagram: CLI Commands and API Client Integration

An overview diagram showing the command invocation flow from CLI through `ApiClient` to the socket API:

```mermaid
graph TD
    CLI["CliInvocation[\"herdr <subcommand>...\"]"]
    Spec["ClapSpec[\"src/cli/spec.rs: command()\"]"]
    Dispatcher["CommandDispatcher[\"src/cli.rs: maybe_run()\"]"]
    Handler["SubcommandHandler[\"e.g., src/cli/pane.rs\"]"]
    ApiClient["ApiClient[\"src/api/client.rs\"]"]
    Schema["ApiRequestMethod[\"src/api/schema.rs: Method variants\"]"]
    SocketAPI["SocketAPI[\"local Unix domain socket\"]"]
    Server["HeadlessServer[\"Running daemon\"]"]

    CLI --> Spec
    Spec --> Dispatcher
    Dispatcher --> Handler
    Handler --> ApiClient
    ApiClient --> Schema
    Schema --> SocketAPI
    SocketAPI --> Server
```

Sources: `[src/cli.rs:98-141]`, `[src/cli/spec.rs:8-51]`, `[src/cli/pane.rs:12-80]`, `[src/api/schema.rs:36-130]()`

---

# Summary

The `herdr` CLI provides a richly structured, extensible command interface backed by a `clap` specification, modular subcommand handlers, and protocol-guarded JSON-RPC socket communication handled through structured `ApiClient` requests.

Sources:  
`[docs/next/website/src/content/docs/cli-reference.mdx:6-130]()`  
`[src/cli.rs:1-141]()`  
`[src/cli/spec.rs:8-51]()`  
`[src/cli/pane.rs:12-140]()`  
`[src/api/schema.rs:1-130]()`

---

# Page: Agent Automation API

# Agent Automation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.githooks/pre-commit](.githooks/pre-commit)
- [clippy.toml](clippy.toml)
- [docs/next/website/src/content/docs/agent-automation.mdx](docs/next/website/src/content/docs/agent-automation.mdx)
- [docs/next/website/src/content/docs/cli-reference.mdx](docs/next/website/src/content/docs/cli-reference.mdx)
- [docs/next/website/src/content/docs/ja/agent-automation.mdx](docs/next/website/src/content/docs/ja/agent-automation.mdx)
- [docs/next/website/src/content/docs/ja/cli-reference.mdx](docs/next/website/src/content/docs/ja/cli-reference.mdx)
- [docs/next/website/src/content/docs/ja/socket-api.mdx](docs/next/website/src/content/docs/ja/socket-api.mdx)
- [docs/next/website/src/content/docs/socket-api.mdx](docs/next/website/src/content/docs/socket-api.mdx)
- [docs/next/website/src/content/docs/zh-cn/agent-automation.mdx](docs/next/website/src/content/docs/zh-cn/agent-automation.mdx)
- [docs/next/website/src/content/docs/zh-cn/cli-reference.mdx](docs/next/website/src/content/docs/zh-cn/cli-reference.mdx)
- [docs/next/website/src/content/docs/zh-cn/socket-api.mdx](docs/next/website/src/content/docs/zh-cn/socket-api.mdx)
- [skills/herdr/SKILL.md](skills/herdr/SKILL.md)
- [src/api/server.rs](src/api/server.rs)
- [src/api/subscriptions.rs](src/api/subscriptions.rs)
- [src/api/wait.rs](src/api/wait.rs)
- [src/cli/agent.rs](src/cli/agent.rs)
- [src/cli/spec.rs](src/cli/spec.rs)
- [tests/cli/agents.rs](tests/cli/agents.rs)

</details>



The Agent Automation API in `herdr` offers a comprehensive and lifecycle-aware interface for scripting and automating AI coding agents within terminal workspaces. It abstracts direct terminal control into higher-level primitives facilitating commands like starting agents, prompting, sending keys, waiting, viewing, and managing pane interactions, enabling structured orchestrations by scripts or other agents.

## Purpose and Scope

This API exposes `herdr`'s agent lifecycle control and interaction commands via the CLI and socket protocol, focusing on commands such as `agent start`, `agent prompt`, `agent send-keys`, `agent wait`, views via `agent.view` (`agent.view.set` / `agent.view.clear`), and terminal output waiting through `pane.wait_for_output` implemented in `src/api/wait.rs:22-130` and `src/app/agents.rs:145-181` []. It is designed for reliable automation workflows coordinating multiple AI agents and raw terminal shells in complex layouts.

Sources: [src/api/wait.rs:22-130](), [src/app/agents.rs:145-181]()

---

## Architecture and Data Flow

Automation commands flow from a user script or CLI into `herdr`'s command handlers, then `App` coordinates with agent lifecycle logic and terminal runtime interaction, bridging text-based agent control and PTY process inputs.

### Diagram: Automation Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["UserScriptOrAgent"]
    end

    subgraph "CLIOrProtocolSpace"
        CLI["herdr agent prompt reviewer 'Fix this'"]
        Socket["JsonRpcSocket: agent.prompt"]
    end

    subgraph "CodeEntitySpace"
        App["App::handle_deferred_agent_api_request"]
        Target["App::resolve_agent_target"]
        Helpers["App::submit_agent_prompt"]
    end

    subgraph "TerminalRuntimeSpace"
        Runtime["TerminalRuntime"]
        PTY["PtyIoActorHandle"]
    end

    User --> CLI
    CLI --> Socket
    Socket --> App
    App --> Target
    App --> Helpers
    Helpers --> Runtime
    Runtime --> PTY
```
Sources: [src/app/agents.rs:39-136](), [src/pty/actor.rs:78-84]()

The CLI or socket protocol triggers `App` handlers which resolve agent targets, encode keystrokes or text inputs, and submit them to `TerminalRuntime`, which communicates with real PTY processes hosting agents.

Sources: [src/app/agents.rs:39-88](), [src/pty/actor.rs:78-84]()

---

## Core Automation Primitives

`herdr` distinguishes automation into three core domains with corresponding APIs:

| Primitive | Responsibility | Code Area |
|-----------|----------------|-----------|
| **Layout** | Manages workspace, tabs, pane topologies | `crate::layout::TileLayout` |
| **Pane** | Controls raw terminal sessions: run commands, send text or keys, wait for output | `crate::pane::PaneRuntime` |
| **Agent** | Lifecycle-aware control of recognized coding agents | `crate::detect::AgentState` |

While panes represent terminal processes, agents correspond to detected AI coding assistants running inside panes. Agent commands ensure the agent is live and ready before interactions, unlike raw pane commands which manipulate terminals directly without agent awareness.

Sources: [docs/next/website/src/content/docs/agent-automation.mdx:10-14]()

---

## The Agent Subcommand Group

The `agent` subcommands form the primary automation interface for scripting AI coding agents. They provide lifecycle-aware commands guaranteeing the target process is a recognized live agent, rejecting operations if the agent no longer controls the pane.

### 1. Starting Agents (`agent start`)

- **Purpose:** Spawn or connect a supported coding agent executable inside an existing shell pane.
- **Behavior:** Waits for initial shell readiness, launches the named agent kind with provided arguments, and waits until `herdr` observes the agent is interactively ready.
- **Supported Kinds:** Examples include `pi`, `claude`, `codex`, `opencode`, `grok`, and others [docs/next/website/src/content/docs/agent-automation.mdx:44-44]().
- **Timeout:** Defaults to 30s; configurable with `--timeout` (between 3,000 ms and 300,000 ms) [tests/cli/agents.rs:114-116]().
- **Errors:** Fails early if the pane shell is busy or the pane ID cannot be resolved [src/app/agents.rs:145-181]().
- **Implementation:** `App::start_agent` validates parameters, resolves the pane, launches the agent, and returns `AgentInfo` on success [src/app/agents.rs:73-80]().

### Diagram: Agent Start Sequence
```mermaid
sequenceDiagram
    participant CLI as "HerdrCli"
    participant App as "App::handle_agent_start"
    participant Workspace as "Workspace::terminal_id"
    participant Terminal as "TerminalRuntime"
    participant PTY as "PtyIoActorHandle"

    CLI->>App: "agent start --pane w1:p2 --kind codex ..."
    App->>Workspace: Resolve pane and terminal ID
    Workspace-->>App: Terminal ID
    App->>Terminal: Launch agent process
    Terminal->>PTY: Spawn agent command
    PTY-->>Terminal: Process ready
    Terminal-->>App: Detect agent ready state
    App-->>CLI: Return agent info JSON
```
Sources: [src/app/agents.rs:73-80](), [tests/cli/agents.rs:104-121]()

Sources: [src/app/agents.rs:73-80](), [src/app/agents.rs:145-181](), [docs/next/website/src/content/docs/agent-automation.mdx:44-44](), [tests/cli/agents.rs:104-121]()

---

### 2. Prompting and Input (`agent prompt` / `agent send-keys`)

- **`agent prompt`**: Submits a textual prompt to the live agent, encoding input with bracketed paste when applicable, followed by a delayed sending of the Enter key [src/app/agents.rs:13-13]().
- **Submission Delay:** Ensures stable agent paste processing (`AGENT_PROMPT_SUBMIT_DELAY = 300ms`) [src/app/agents.rs:13-13]().
- **`agent send-keys`**: Sends encoded terminal keys or key chords like `esc`, `ctrl+c` to the live agent UI [src/cli/agent.rs:57-57]().
- **Handling agent blocked state:** `agent prompt` returns an error immediately if the agent is currently `blocked` [docs/next/website/src/content/docs/agent-automation.mdx:72-76]().
- **Implementation:** `handle_deferred_agent_api_request` handles queuing prompts, encoding input sequences, and interacting with terminal runtimes for delivery [src/app/agents.rs:82-137]().

### Diagram: Agent Prompt Sequence
```mermaid
sequenceDiagram
    participant CLI as "HerdrCli"
    participant App as "App::handle_deferred_agent_api_request"
    participant Terminal as "TerminalRuntime"

    CLI->>App: "agent prompt reviewer 'Fix bug'"
    App->>Terminal: Encode prompt text + bracketed paste + enter
    Terminal-->>App: Confirm input sent
    App-->>CLI: JSON success or error
```
Sources: [src/app/agents.rs:13-13](), [src/app/agents.rs:82-137]()

Sources: [src/app/agents.rs:13-13](), [src/app/agents.rs:82-137](), [src/cli/agent.rs:57-57](), [docs/next/website/src/content/docs/agent-automation.mdx:72-76]()

---

### 3. Lifecycle Waiting (`agent wait`)

- **Allows:** Blocking until an agent reaches specified lifecycle states (`idle`, `working`, `blocked`, `done`, or `unknown`).
- **Use cases:** Coordinating steps depending on an agent completing tasks or waiting for approval prompts.
- **Mechanism:** The socket API or CLI triggers wait API calls (`wait_for_agent`), leveraging event subscriptions and timeouts to detect the desired state [src/api/wait.rs:132-175]().
- **Timeout:** Waits indefinitely by default but can be limited explicitly.
- **Implementation:** Uses event-driven state updates to unblock waiting callers when desired states match [src/api/wait.rs:132-175]().

Sources: [src/api/wait.rs:132-175]()

---

### 4. View Customization (`agent.view` commands)

- **Purpose:** Customize and clear views for agents in the UI via `agent.view.set` and `agent.view.clear`, filtering or sorting how agent messages and UI panels are presented.
- **Details:** Controlled via structured parameters (`AgentViewSetParams` / `AgentViewClearParams`).
- **Implementation:** Packages view options under `agent.view.set` and `agent.view.clear` command bindings [src/cli/agent.rs:20-65]().

Sources: [src/cli/agent.rs:20-65]()

---

### 5. Pane Output Waiting (`pane.wait_for_output`)

- **Function:** Wait on pane output to match substrings or regexes for automation triggers [src/api/wait.rs:22-130]().
- **Polling:** The API repeatedly snapshots terminal output until matching text is found or timeout elapses [src/api/wait.rs:53-129]().
- **Response:** Returns matched line and snapshot, allowing scripts to respond to output changes [src/api/wait.rs:96-112]().
- **Usage:** For coordinating non-agent terminal programs or stages in pipelines.

### Diagram: Pane Wait For Output Polling
```mermaid
sequenceDiagram
    participant Client as "JsonRpcClient"
    participant Server as "HeadlessServer"
    participant WaitHandler as "wait_for_output"
    participant App as "App"
    participant Runtime as "TerminalRuntime"

    Client->>Server: Request pane.wait_for_output
    Server->>WaitHandler: Spawn wait task
    loop Polling
        WaitHandler->>App: pane.read snapshot
        App->>Runtime: recent terminal text
        Runtime-->>App: text buffer
        App-->>WaitHandler: PaneReadResult
        WaitHandler->>WaitHandler: match output pattern?
    end
    WaitHandler-->>Client: success or timeout response
```
Sources: [src/api/wait.rs:22-130]()

Sources: [src/api/wait.rs:22-130]()

---

## Terminal Inspection and Text Sources

When reading pane or agent output, the API provides several sources to choose from:

| Read Source         | Description                                                       |
|---------------------|-------------------------------------------------------------------|
| `visible`           | Currently rendered terminal grid                                  |
| `recent`            | Last N rows including scrolling history, default 80 lines         |
| `recent-unwrapped`  | Like recent but with hard line wraps removed                      |
| `detection`         | Plain text used internally for agent state heuristics            |

Output formats support:
- `text`: ANSI escape codes removed UTF-8 text [src/api/wait.rs:65-65]().
- `ansi`: Raw terminal output including color and style escape sequences.

Sources: [src/api/wait.rs:59-69](), [docs/next/website/src/content/docs/agent-automation.mdx:80-85]()

---

## Alternate Screen History Handling

Some fullscreen agents (e.g., Claude Code, OpenCode) use the terminal alternate screen buffer. `herdr` automatically detects this scenario and performs an automated mouse-scroll sequence to retrieve complete transcript history for `recent` or `recent-unwrapped` reads with requested lines greater than visible terminal height [docs/next/website/src/content/docs/agent-automation.mdx:88-92]().

- This mechanism activates only when the agent is idle, and the pane uses an alternate screen mouse-scroll UI [docs/next/website/src/content/docs/agent-automation.mdx:88-92]().
- It collects overlapping pages and restores the viewport before returning [docs/next/website/src/content/docs/agent-automation.mdx:88-92]().
- Applied transparently in both `agent read` and `pane read` [docs/next/website/src/content/docs/agent-automation.mdx:88-92]().

Sources: [docs/next/website/src/content/docs/agent-automation.mdx:88-92]()

---

## Key Classes and Functions

### `App`

Central application struct coordinating agent lifecycle management, requests, and validations [src/app/agents.rs:35-137]().

- `handle_agent_start`: Validates agent name and pane, launches agent, and waits for it to become interactively ready [src/app/agents.rs:73-80]().
- `handle_agent_get`, `handle_agent_focus`, `handle_agent_rename`: CRUD and focus management for live agents [src/app/agents.rs:45-71]().

### `TerminalRuntime`

Represents the terminal emulator and PTY process wrapper.
- Supports methods to encode key sequences and inspect state.
- Provides snapshot access for output polling.

### `wait_for_output` / `wait_for_agent` / `prompt_agent`

Core automation utility functions implemented in `src/api/wait.rs` handling asynchronous polling, prompt injection, and lifecycle event waiting [src/api/wait.rs:22-185]().

Sources: [src/api/wait.rs:22-185](), [src/app/agents.rs:35-137]()

---

## Mapping Natural Language Commands to Code Entities

### Diagram: Natural Language to Code Entity Space Mapping
```mermaid
graph LR
    UserInput["UserScriptOrCli"]
    AgentCmd["herdr agent start|prompt|send-keys|wait"]
    PaneCmd["herdr pane wait-for-output"]
    ApiServer["HeadlessServer request routing"]
    AppHandler["App::handle_agent_start / App::handle_deferred_agent_api_request"]
    AgentTarget["App::resolve_agent_target"]
    AgentState["crate::detect::AgentState"]
    TerminalRt["TerminalRuntime"]
    PTYProc["PtyIoActorHandle"]

    UserInput --> AgentCmd
    UserInput --> PaneCmd
    AgentCmd --> ApiServer
    PaneCmd --> ApiServer
    ApiServer --> AppHandler
    AppHandler --> AgentTarget
    AppHandler --> AgentState
    AgentState --> TerminalRt
    TerminalRt --> PTYProc
```
Sources: [src/app/agents.rs:35-137](), [src/api/wait.rs:22-185](), [src/cli/agent.rs:20-65]()

---

## Key Agent Automation CLI Commands

| Command              | Description                                                           | Key Function/Handler                  |
|----------------------|-----------------------------------------------------------------------|-------------------------------------|
| `agent start`        | Start a supported agent in an existing shell pane.                   | `App::handle_agent_start`           |
| `agent prompt`       | Submit a textual prompt to the live agent, optionally wait.          | `App::handle_deferred_agent_api_request` |
| `agent send-keys`    | Send raw keys or modifier chords to an agent's UI                    | `agent_send_keys`                   |
| `agent wait`         | Wait for an agent to reach specified lifecycle state(s)              | `wait_for_agent`                    |
| `pane.wait_for_output`| Wait for terminal output matching substring or regex               | `wait_for_output`                   |
| `pane send-text`     | Send text input without Enter key                                   | Pane input handlers                 |

Sources: [src/cli/agent.rs:20-65](), [src/api/wait.rs:22-185](), [src/app/agents.rs:35-137]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/marketplace.mdx](docs/next/website/src/content/docs/marketplace.mdx)
- [docs/next/website/src/content/docs/plugins.mdx](docs/next/website/src/content/docs/plugins.mdx)
- [src/app/api/plugins/manifest.rs](src/app/api/plugins/manifest.rs)
- [src/app/api/plugins/mod.rs](src/app/api/plugins/mod.rs)
- [src/app/api/plugins/runtime.rs](src/app/api/plugins/runtime.rs)
- [src/cli/plugin.rs](src/cli/plugin.rs)
- [src/persist/plugin_registry.rs](src/persist/plugin_registry.rs)
- [src/plugin_paths.rs](src/plugin_paths.rs)
- [tests/cli/plugins.rs](tests/cli/plugins.rs)

</details>



The `herdr` plugin system provides a framework for extending the application's functionality through shareable, executable workflow packages [docs/next/website/src/content/docs/plugins.mdx:6-11](). Unlike traditional plugin SDKs, `herdr` plugins are language-agnostic and can be written in Bash, JavaScript, Python, Rust, or any other executable command format [docs/next/website/src/content/docs/plugins.mdx:125-133](). 

The system is designed to keep the core `herdr` binary lean by moving specialized workflows—such as custom layout managers, notification hooks, or project boards—into external plugins [docs/next/website/src/content/docs/plugins.mdx:13-17]().

This is a parent page. For deep technical details, see the child pages:
- **[Plugin Authoring and Manifest](#7.1)** — `herdr-plugin.toml` schema, placement strategies, `PluginInvocationContext`.
- **[Plugin Runtime and Marketplace](#7.2)** — Installation, execution, environment injection, output capping, `plugins.json` persistence, marketplace discovery.

---

## System Architecture

The plugin system bridges the `App` state with external processes using a manifest-driven approach. Each plugin is described by a manifest file (`herdr-plugin.toml`) that declares its metadata, supported platforms, build steps, runtime actions, event hooks, panes, and link handlers.

The core `App` struct manages installed plugins, orchestrates plugin command executions, and maintains a persistent plugin registry (`plugins.json`) on disk to track installed plugins and their enabled state [src/app/api/plugins/mod.rs:27-46](), [src/persist/plugin_registry.rs:11-13]().

Plugins execute as external processes launched from their specified commands, with dynamically injected environment variables conveying context such as workspace, tab, pane, and plugin identity [src/app/api/plugins/runtime.rs:16-81]().

Diagram: Plugin Architecture and State Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Plugin Manifest"]
        B["Plugin Marketplace"]
        C["Plugin Lifecycle"]
    end

    subgraph "Code Entity Space"
        A --- D["RawPluginManifest"]
        D --- E["InstalledPluginInfo"]
        B --- F["GithubPluginSource"]
        C --- G["App::handle_plugin_link"]
        C --- H["App::start_plugin_command"]
    end

    D -- "Deserializes TOML" --> E
    G -- "Links plugin, updates registry" --> E
    H -- "Spawns external process" --> I["std::process::Command"]
```
Sources: [src/app/api/plugins/manifest.rs:11-34](), [src/app/api/plugins/mod.rs:68-88](), [src/app/api/plugins/runtime.rs:16-24](), [src/cli/plugin.rs:95-132]()

---

## Core Components

### 1. Manifest Format (`herdr-plugin.toml`)

The manifest is the contract between `herdr` and the plugin, defining key metadata and entrypoints [docs/next/website/src/content/docs/plugins.mdx:55-59]():
- **Metadata**: Unique `id`, human-readable `name`, `version`, and minimum required `herdr` version (`min_herdr_version`) [src/app/api/plugins/manifest.rs:12-34]().
- **Build and Startup**: Optional build commands and startup hooks to prepare plugin environments and keep background services running [src/app/api/plugins/manifest.rs:37-48]().
- **Actions**: Named commands tied to UI contexts, each with a command array to execute [src/app/api/plugins/manifest.rs:51-61]().
- **Event Hooks**: Commands triggered on events such as `worktree.created` [src/app/api/plugins/manifest.rs:64-69]().
- **Panes**: Terminal UI components (`overlay`, `popup`, `split`, `tab`) launched from commands with placement strategies and optional sizing [src/app/api/plugins/manifest.rs:72-86]().
- **Link Handlers**: Regex-based handlers to intercept terminal hyperlinks and dispatch plugin actions [src/app/api/plugins/manifest.rs:89-96]().

For detailed schema specifications, see **[Plugin Authoring and Manifest](#7.1)**.

Sources: [docs/next/website/src/content/docs/plugins.mdx:55-99](), [src/app/api/plugins/manifest.rs:1-96]()

---

### 2. Installation and Persistence

Plugins can be installed directly from GitHub repositories or linked locally for development [src/cli/plugin.rs:52-92](), [src/cli/plugin.rs:134-159]().
- **Installation**: `herdr plugin install owner/repo[/subdir...]` downloads, validates, and persists plugin manifests and binaries.
- **Linking**: `herdr plugin link /path/to/plugin` registers a plugin from a local directory without installation.
- **Registry**: Installed plugins are stored in a global JSON file `plugins.json` inside the config directory, guarded by a lockfile (`.plugins.lock`) to ensure atomic updates [src/persist/plugin_registry.rs:11-32](), [src/persist/plugin_registry.rs:80-90]().

Diagram: Plugin Installation and Registry Persistence
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Marketplace Listing"]
        B["GitHub Repository"]
        C["Local Link"]
    end

    subgraph "Code Entity Space"
        A --- D["InstalledPluginInfo"]
        B --- E["GithubPluginSource"]
        C --- F["App::handle_plugin_link"]
        E --- G["git_checkout"]
        D --- H["plugin_registry::try_load"]
    end

    B -- "Clones repo" --> G
    C -- "Validates path" --> F
    F -- "Persists to registry" --> H
```
Sources: [src/cli/plugin.rs:52-92](), [src/persist/plugin_registry.rs:80-100](), [src/app/api/plugins/mod.rs:68-88]()

For details on installation flows, persistence formats, and marketplace discovery, see **[Plugin Runtime and Marketplace](#7.2)**.

---

### 3. Runtime Environment and Invocation

When a plugin command is executed, `herdr` injects runtime context via environment variables and launches the external process [src/app/api/plugins/runtime.rs:39-81]():
- `HERDR_BIN_PATH`: Absolute path to the currently running `herdr` binary for invoking CLI commands.
- `HERDR_PLUGIN_ID`: The unique identifier of the current plugin.
- `HERDR_PLUGIN_CONTEXT_JSON`: Serialized `PluginInvocationContext` JSON describing active workspace, tab, pane, and optional clicked URL or link handler.
- `HERDR_WORKSPACE_ID`, `HERDR_TAB_ID`, `HERDR_PANE_ID`: IDs scoped to the current invocation.

`herdr` limits the maximum number of concurrent plugin commands (`MAX_PLUGIN_COMMANDS_IN_FLIGHT` set to 32) and caps their stdout/stderr output at 64 KB to maintain server stability [src/app/api/plugins/runtime.rs:11-13]().

Diagram: Plugin Command Execution Sequence
```mermaid
sequenceDiagram
    participant CLI as "herdr plugin action invoke"
    participant App as "App (AppState)"
    participant Registry as "plugin_registry.rs"
    participant Proc as "External Process"

    CLI->>App: Method::PluginActionInvoke(PluginActionInvokeParams)
    App->>Registry: load_plugin_manifest(path, enabled)
    App->>App: start_plugin_command(plugin, action_id, event, command, context, event_json)
    App->>Proc: spawn(program, args, cwd) with injected environment variables
    Proc->>CLI: call back via HERDR_BIN_PATH
    Proc->>App: communicate via socket JSON-RPC
    App->>App: push_plugin_command_log(PluginCommandLogInfo)
```
Sources: [src/app/api/plugins/mod.rs:154-175](), [src/app/api/plugins/runtime.rs:16-159](), [docs/next/website/src/content/docs/plugins.mdx:24-31]()

---

## Child Pages

- **[Plugin Authoring and Manifest](#7.1)** — `herdr-plugin.toml` schema, placement strategies, `PluginInvocationContext`.
- **[Plugin Runtime and Marketplace](#7.2)** — Installation, execution, environment injection, output capping, `plugins.json` persistence, marketplace discovery.

---

# Page: Plugin Authoring and Manifest

# Plugin Authoring and Manifest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/ja/plugins.mdx](docs/next/website/src/content/docs/ja/plugins.mdx)
- [docs/next/website/src/content/docs/ja/quick-start.mdx](docs/next/website/src/content/docs/ja/quick-start.mdx)
- [docs/next/website/src/content/docs/marketplace.mdx](docs/next/website/src/content/docs/marketplace.mdx)
- [docs/next/website/src/content/docs/plugins.mdx](docs/next/website/src/content/docs/plugins.mdx)
- [docs/next/website/src/content/docs/zh-cn/plugins.mdx](docs/next/website/src/content/docs/zh-cn/plugins.mdx)
- [docs/next/website/src/content/docs/zh-cn/quick-start.mdx](docs/next/website/src/content/docs/zh-cn/quick-start.mdx)
- [src/app/api/plugins/manifest.rs](src/app/api/plugins/manifest.rs)
- [src/app/api/plugins/mod.rs](src/app/api/plugins/mod.rs)
- [src/app/api/plugins/runtime.rs](src/app/api/plugins/runtime.rs)
- [src/cli/plugin.rs](src/cli/plugin.rs)
- [src/persist/plugin_registry.rs](src/persist/plugin_registry.rs)
- [src/plugin_paths.rs](src/plugin_paths.rs)
- [tests/cli/plugins.rs](tests/cli/plugins.rs)

</details>



## Purpose and Scope
This page details the technical construction and usage of Herdr's plugin system. Focus areas include the `herdr-plugin.toml` manifest schema and parsing, pane placement strategies for plugin UI components, and the structuring and injection of the `PluginInvocationContext` into plugin runtime processes.

Sources: [docs/next/website/src/content/docs/plugins.mdx:6-21](), [src/app/api/plugins/manifest.rs:11-211]()

---

## Plugin Manifest Schema and Parsing

Herdr plugins are directories containing a `herdr-plugin.toml` manifest [docs/next/website/src/content/docs/plugins.mdx:6-18](). This manifest declares metadata, supported platforms, commands to run (build, startup, actions, events, panes), and link handlers.

The manifest is parsed and validated in `src/app/api/plugins/manifest.rs`. It employs structs such as `RawPluginManifest` and related raw types to parse TOML into Rust types and then normalizes and validates data into `InstalledPluginInfo` structures [src/app/api/plugins/manifest.rs:11-211]().

### Manifest Fields Details
- **Metadata**: Required fields include `id`, `name`, `version`, and `min_herdr_version`. The plugin ID is normalized and restricted to a safe character set [docs/next/website/src/content/docs/plugins.mdx:101-107](), [src/app/api/plugins/manifest.rs:142-143]().
- **Platforms**: The `platforms` field declares supported operating systems (`linux`, `macos`, `windows`), either globally or per manifest item. Item-level entries override the top-level declaration [src/app/api/plugins/manifest.rs:21](), [src/app/api/plugins/manifest.rs:99-116]().
- **Commands**: Commands are defined as argument arrays and executed directly (no shell expansion) [docs/next/website/src/content/docs/plugins.mdx:119-121]().

**Manifest Loading and Processing Flow**
```mermaid
graph TD
    A["Path or Directory"] -->|"load_plugin_manifest(path)"| B["RawPluginManifest (TOML parse)"]
    B --> C["normalize_plugin_id"]
    B --> D["validate_min_herdr_version"]
    B --> E["normalize_platforms"]
    C & D & E --> F["InstalledPluginInfo (normalized)"]
```
Sources: [src/app/api/plugins/manifest.rs:11-211](), [docs/next/website/src/content/docs/plugins.mdx:54-99]()

---

## Entrypoints and Manifest Elements

The `herdr-plugin.toml` manifest declares various entrypoints corresponding to different plugin extensions:

| Element Type | Manifest Key | Rust Struct | Purpose |
|--------------|-------------|-------------|---------|
| Build Commands | `[[build]]` | `PluginManifestBuild` | Commands that run at installation time to prepare plugin dependencies (e.g., `npm ci`) [src/app/api/plugins/manifest.rs:37-41]() |
| Startup Commands | `[[startup]]` | `PluginManifestStartup` | Commands run once after server starts, commonly for initialization [src/app/api/plugins/manifest.rs:44-48]() |
| Actions | `[[actions]]` | `PluginManifestAction` | User-triggered commands bindable to context menus/events, qualified as `plugin.id.action` for uniqueness [docs/next/website/src/content/docs/plugins.mdx:78-83](), [src/app/api/plugins/manifest.rs:51-61]() |
| Events | `[[events]]` | `PluginManifestEventHook` | Hooks triggered on specific internal events by name (e.g., `worktree.created`) [docs/next/website/src/content/docs/plugins.mdx:84-87](), [src/app/api/plugins/manifest.rs:64-69]() |
| Panes | `[[panes]]` | `PluginManifestPane` | Custom TUI panes spawned by plugins with placement parameters and sizing [docs/next/website/src/content/docs/plugins.mdx:88-93](), [src/app/api/plugins/manifest.rs:72-86]() |
| Link Handlers | `[[link_handlers]]` | `PluginManifestLinkHandler` | Regex pattern matchers for clicked URLs to trigger plugin actions [docs/next/website/src/content/docs/plugins.mdx:94-98](), [src/app/api/plugins/manifest.rs:89-96]() |

Sources: [src/app/api/plugins/manifest.rs:37-96](), [docs/next/website/src/content/docs/plugins.mdx:68-99]()

---

## Placement Strategies and Panes

Plugin panes declared in the manifest specify how they integrate into Herdr's UI layout through the `placement` field in `PluginManifestPane` [src/app/api/plugins/manifest.rs:80](). The key placement strategies are:

- **Overlay**: Modal overlay without occupying a workspace pane slot (`App::open_plugin_overlay_pane`).
- **Popup**: Floating window with customizable size (`PopupSize`) (`App::open_plugin_popup_pane`).
- **Split**: Splits an existing pane horizontally or vertically to spawn the plugin pane (`App::open_plugin_split_pane`).
- **Tab**: Opens plugin pane as a standalone tab (`App::open_plugin_tab`).
- **Zoomed**: Opens a split pane and immediately zooms it to full screen [src/app/api/plugins/panes.rs:153-162]().

### Pane Opening Control Flow Diagram
```mermaid
graph TD
    subgraph API_Layer
        PP["PluginPaneOpenParams"]
        AP["App::open_plugin_split_pane"]
        PP --> AP
    end
    subgraph Workspace_Layout
        AP --> WS["Workspace::split_pane_argv_command"]
        WS --> PR["PaneRuntime"]
    end
    subgraph Execution
        PR --> C["command_for_argv_in_dir"]
    end
```
Sources: [src/app/api/plugins/panes.rs:82-172](), [src/app/api/plugins/runtime.rs:121-127](), [src/plugin_command.rs:5-10]()

---

## PluginInvocationContext

When Herdr runs a plugin's commands (actions, events, panes), it builds a `PluginInvocationContext` that captures contextual state like current workspace, tab, focused pane, and interaction payloads [src/app/api/plugins/runtime.rs:22]().

This context is JSON serialized and injected in the environment variable `HERDR_PLUGIN_CONTEXT_JSON`, facilitating plugin code introspection.

### Environment Injection by `App::start_plugin_command`
The function `App::start_plugin_command` serializes the `PluginInvocationContext`, then injects explicit environment variables for quick reference alongside the JSON payload:

| Env Variable | Content |
|--------------|---------|
| `HERDR_BIN_PATH` | Absolute path to the running Herdr binary (detected via `platform::launch_executable()`) [src/app/api/plugins/runtime.rs:49-54]() |
| `HERDR_SOCKET_PATH` | Path to the Herdr Unix socket or named pipe [src/app/api/plugins/runtime.rs:41-45]() |
| `HERDR_PLUGIN_ID` | The plugin's unique ID [src/app/api/plugins/runtime.rs:46-48]() |
| `HERDR_PLUGIN_CONTEXT_JSON` | JSON string of the full `PluginInvocationContext` [src/app/api/plugins/runtime.rs:32-33]() |
| `HERDR_WORKSPACE_ID`, `HERDR_TAB_ID`, `HERDR_PANE_ID` | IDs for active workspace, tab, focused terminal pane [src/app/api/plugins/runtime.rs:64-72]() |
| `HERDR_PLUGIN_ACTION_ID` | Action ID when invoking an action [src/app/api/plugins/runtime.rs:55-57]() |
| `HERDR_PLUGIN_EVENT` and `HERDR_PLUGIN_EVENT_JSON` | Event name and event JSON payload for event hook invocations [src/app/api/plugins/runtime.rs:58-63]() |
| `HERDR_PLUGIN_CLICKED_URL` and `HERDR_PLUGIN_LINK_HANDLER_ID` | For link handler invocations, the clicked URL and handler ID [src/app/api/plugins/runtime.rs:73-80]() |

Sources: [src/app/api/plugins/runtime.rs:22-81](), [src/api/schema/plugins.rs:1-10]()

---

## Execution Runtime and Security

Plugin commands are executed asynchronously on dedicated OS threads via `std::thread::spawn` to avoid blocking or slowing the main event loop (`App::start_plugin_command`) [src/app/api/plugins/runtime.rs:16-127]().

### Pipelines and Limits

- **Stdout and Stderr Capping**: Plugin output is read concurrently with capped buffers (`PLUGIN_COMMAND_OUTPUT_MAX_BYTES` = 64KB) to avoid resource exhaustion during long-running commands [src/app/api/plugins/runtime.rs:11](), [src/app/api/plugins/runtime.rs:132-141]().

- **Max Concurrent Commands**: At most 32 plugin commands can execute in parallel (`MAX_PLUGIN_COMMANDS_IN_FLIGHT`), with excessive requests rejected immediately and logged with failure status [src/app/api/plugins/runtime.rs:12](), [src/app/api/plugins/runtime.rs:82-102]().

- **Registry Persistence**: Installed plugins and their states persist in `plugins.json` inside the config directory with locking to ensure data integrity across sessions [src/persist/plugin_registry.rs:8-95]().

### Plugin Command Execution Lifecycle Diagram
```mermaid
graph TD
    subgraph Orchestrator
        A["App::start_plugin_command"] --> B["command_for_argv_in_dir"]
    end
    subgraph ProcessSpawner
        B --> C["std::thread::spawn"]
        C --> D["Command::spawn"]
    end
    subgraph OutputManagement
        D --> E["read_capped_plugin_output"]
        E --> F["AppEvent::PluginCommandFinished"]
    end
```
Sources: [src/app/api/plugins/runtime.rs:16-163](), [src/plugin_command.rs:5-10](), [src/persist/plugin_registry.rs:8-95]()

---

# Bridging Natural Language Concepts to Code Entities

## Diagram 1: Plugin Manifest to Rust Types

```mermaid
graph TD
    ManifestFile["herdr-plugin.toml"] --> RawManifest["RawPluginManifest src/app/api/plugins/manifest.rs"]
    RawManifest --> InstalledInfo["InstalledPluginInfo src/api/schema/plugins.rs"]
    InstalledInfo --> ManifestStructs["PluginManifestAction, PluginManifestPane, PluginManifestEventHook, PluginManifestLinkHandler"]
    ManifestStructs --> LoadManifest["App::load_plugin_manifest src/app/api/plugins/mod.rs"]
```
Sources: [src/app/api/plugins/manifest.rs:1-211](), [src/app/api/plugins/mod.rs:1-23](), [src/api/schema/plugins.rs:1-10]()

## Diagram 2: Plugin Pane Opening Flow

```mermaid
graph TD
    PluginUser["Plugin user triggers pane open (CLI/Socket)"] --> APIParam["PluginPaneOpenParams src/api/schema/plugins.rs"]
    APIParam --> AppSplit["App::open_plugin_split_pane src/app/api/plugins/panes.rs"]
    AppSplit --> WorkspaceSplit["Workspace::split_pane_argv_command src/app/workspace.rs"]
    WorkspaceSplit --> PaneRuntime["PaneRuntime::new src/app/pane_runtime.rs"]
    PaneRuntime --> ExecCmd["command_for_argv_in_dir src/plugin_command.rs"]
```
Sources: [src/api/schema/plugins.rs:1-10](), [src/app/api/plugins/panes.rs:1-172](), [src/app/workspace.rs:1-100](), [src/app/pane_runtime.rs:1-100](), [src/plugin_command.rs:1-20]()

---

By understanding these core structures and flows, plugin authors can design manifest files declaring their workflows, control when and how plugins run commands, and integrate seamlessly with Herdr's UI and event system.

Sources: [src/app/api/plugins/manifest.rs:1-211](), [src/api/schema/plugins.rs:1-10](), [src/app/api/plugins/panes.rs:1-172](), [src/app/api/plugins/runtime.rs:1-163](), [src/plugin_command.rs:1-20](), [docs/next/website/src/content/docs/plugins.mdx:1-191](), [src/persist/plugin_registry.rs:1-95]()

---

# Page: Plugin Runtime and Marketplace

# Plugin Runtime and Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/api/herdr-api.schema.json](docs/next/api/herdr-api.schema.json)
- [docs/next/website/src/content/docs/marketplace.mdx](docs/next/website/src/content/docs/marketplace.mdx)
- [docs/next/website/src/content/docs/plugins.mdx](docs/next/website/src/content/docs/plugins.mdx)
- [src/api/schema/events.rs](src/api/schema/events.rs)
- [src/api/schema/panes.rs](src/api/schema/panes.rs)
- [src/api/schema/tests.rs](src/api/schema/tests.rs)
- [src/app/api/plugins/context.rs](src/app/api/plugins/context.rs)
- [src/app/api/plugins/manifest.rs](src/app/api/plugins/manifest.rs)
- [src/app/api/plugins/mod.rs](src/app/api/plugins/mod.rs)
- [src/app/api/plugins/runtime.rs](src/app/api/plugins/runtime.rs)
- [src/cli/pane.rs](src/cli/pane.rs)
- [src/cli/plugin.rs](src/cli/plugin.rs)
- [src/persist/plugin_registry.rs](src/persist/plugin_registry.rs)
- [src/plugin_paths.rs](src/plugin_paths.rs)
- [tests/cli/panes.rs](tests/cli/panes.rs)
- [tests/cli/plugins.rs](tests/cli/plugins.rs)

</details>



## Purpose and Scope

This page covers the technical implementation of Herdr's plugin system runtime, installation procedures, environment injection, resource capping, registry persistence (`plugins.json`), and marketplace discovery. It details how plugins interface with the Herdr server via CLI and socket requests while executing as sandboxed or managed subprocesses.

Sources:
[docs/next/website/src/content/docs/plugins.mdx:1-34]()  
[src/app/api/plugins/mod.rs:1-88]()

---

## Plugin Discovery and Marketplace

Plugins are discovered primarily through the **Herdr Plugin Marketplace**, which indexes public GitHub repositories tagged with the `herdr-plugin` GitHub topic. The marketplace automatically detects plugins by scanning repositories' default branches for `herdr-plugin.toml` manifest files. It presents metadata such as repository name, description, stars, language, and last update time along with details of each plugin manifest found inside the repository.

- The marketplace listing is unreviewed and community-curated; trust guidance applies for end users before installing plugins.
- Plugins can be installed directly from the marketplace or any public GitHub repo using a path shorthand like `owner/repo[/subdir]`.

```mermaid
graph TD
    subgraph "GitHubSpace"
        Repo["PublicRepository"] --> Topic["Topic:herdr-plugin"]
    end

    subgraph "UserClientSpace"
        Install["herdr plugin install owner/repo"] --> GitClone["Clone repository via git"]
        GitClone --> Repo
        MarketplaceUI["Marketplace UI herdr.dev/plugins"] --> IndexJSON["Fetch marketplace index.json"]
    end
```
*Diagram: Plugin Marketplace Discovery Flow*

Sources:  
[docs/next/website/src/content/docs/plugins.mdx:6-190]()  
[src/cli/plugin.rs:21-159]()

---

## Plugin Installation and Persistence

Herdr supports **two methods** for adding plugins:

- **Install**: Creates a fully managed copy of the plugin from a GitHub repository, including running declared build commands.
- **Link**: Introduces a local plugin directory for active development without copying files [src/cli/plugin.rs:46]().

### Registry and Persistence

Installed plugins are persisted in a global JSON registry file, `plugins.json`, located in the herdr configuration directory. Access to this registry file is protected by a lock file `.plugins.lock` for atomic and safe concurrent updates.

The `App` struct synchronizes its internal `InstalledPluginRegistry` from the persisted plugin registry, and updates are applied atomically with manifest reloads to ensure consistency:

- `App::refresh_installed_plugins()` reloads plugins from disk into the app state [src/app/api/plugins/mod.rs:39-46]().
- `App::update_installed_plugins()` performs mutations within a locked context and persists them back to the registry [src/app/api/plugins/mod.rs:48-66]().

```mermaid
graph TD
    subgraph "UserCLI"
        LinkCmd["herdr plugin link path"] -->|API call| HandleLink["App::handle_plugin_link"]
    end

    subgraph "AppStatePersistence"
        HandleLink -->|Update registry| UpdatePlugins["App::update_installed_plugins"]
        UpdatePlugins -->|Locked mutation| RegistryUpdate["plugin_registry::update"]
        RegistryUpdate -->|Lock file acquired| LockFile[".plugins.lock"]
        LockFile -->|Write JSON to file| RegistryFile["plugins.json"]
        RegistryUpdate -->|Return updated list| ReplacePlugins["App::replace_installed_plugins"]
    end
```
*Diagram: Plugin Registry Persistence and Linking Flow*

| Entity                        | Code Reference                               | Role                                               |
|------------------------------|---------------------------------------------|----------------------------------------------------|
| `InstalledPluginInfo`         | [src/app/api/plugins/mod.rs:28]()        | Data struct holding plugin manifest and metadata   |
| `plugins.json`                | [src/persist/plugin_registry.rs:1-158]()  | Persistent disk storage for installed plugins      |
| `plugin_registry::update`     | [src/persist/plugin_registry.rs:55-63]()  | Atomic mutation function for registry file         |
| `reload_manifests`            | [src/persist/plugin_registry.rs:30-32]()| Re-read plugin manifests during registry reload    |

Sources:  
[src/app/api/plugins/mod.rs:27-88]()  
[src/persist/plugin_registry.rs:1-158]()  
[docs/next/website/src/content/docs/plugins.mdx:169-190]()

---

## Plugin Execution Runtime

Plugins execute as subprocesses spawned from herdr. Each plugin command runs non-interactively with injected environment variables providing context about the invocation and restricting output size.

### Environment Injection

During plugin command execution (`App::start_plugin_command`), several environment variables are injected [src/app/api/plugins/runtime.rs:16-81]():

- `HERDR_BIN_PATH`: Absolute path to the currently running herdr binary, to facilitate CLI calls from plugins [src/app/api/plugins/runtime.rs:49-54]().
- `HERDR_PLUGIN_ID`: Unique plugin identifier from the installed manifest [src/app/api/plugins/runtime.rs:46]().
- `HERDR_PLUGIN_CONTEXT_JSON`: JSON-serialized invocation context (`PluginInvocationContext`) describing workspace, tab, pane, links, etc [src/app/api/plugins/runtime.rs:32-33]().
- Scoped environment variables describing the context, e.g.:
  - `HERDR_WORKSPACE_ID` [src/app/api/plugins/runtime.rs:64-66]()
  - `HERDR_TAB_ID` [src/app/api/plugins/runtime.rs:67-69]()
  - `HERDR_PANE_ID` [src/app/api/plugins/runtime.rs:70-72]()
- Additional variables for action or event identification if applicable [src/app/api/plugins/runtime.rs:55-63]().

This allows plugins to operate with full contextual awareness and invoke other herdr commands as subprocesses.

### Plugin Command Execution Flow

```mermaid
graph TD
    subgraph "Invocation"
        Trigger["User triggers action event link"] --> AppRun["App::start_plugin_command"]
    end

    subgraph "Runtime"
        AppRun --> CmdBuilder["Build Command with Env"]
        CmdBuilder --> SpawnProc["spawn Child Process"]
        SpawnProc --> StreamOutput["Capture stdout stderr with reader threads"]
        StreamOutput --> AppEvent["Send AppEvent::PluginCommandFinished"]
    end
```
*Diagram: Plugin Command Execution and Runtime Architecture*

### Resource Limits and Logging

- **Output capping:** Plugin stdout and stderr streams are capped at 64 KB (`PLUGIN_COMMAND_OUTPUT_MAX_BYTES`) to prevent memory exhaustion in the server [src/app/api/plugins/runtime.rs:11]().
- **Concurrency caps:** The server limits the maximum number of concurrent plugin commands (`MAX_PLUGIN_COMMANDS_IN_FLIGHT`) to 32 to protect resource use [src/app/api/plugins/runtime.rs:12]().
- **Logging:** Plugin command results including exit status, output, and timings are collected into logs (`PluginCommandLogInfo`) stored in App state and queryable via plugin API methods [src/app/api/plugins/runtime.rs:86-101]().

Sources:  
[src/app/api/plugins/runtime.rs:1-161]()  
[src/app/api/plugins/mod.rs:15-20]()

---

## Plugin Panes

Plugins can declare user interface entry points as **panes**, which are PTY-backed terminal windows that run plugin commands. Pane placement can vary by manifest settings.

### Pane Launch Flow

```mermaid
graph TD
    subgraph "UIAPIRequest"
        Request["plugin pane open request"] --> AppOpen["App::open_plugin_*_pane"]
    end

    subgraph "PaneSpawning"
        AppOpen --> CmdEnv["Generate Env via plugin_pane_launch_env"]
        CmdEnv --> Spawn["Spawn Terminal Process for Plugin Pane"]
        Spawn --> Register["Register Pane in app.state.plugin_panes"]
        Register --> Notify["Send success failure response"]
    end
```
*Diagram: Plugin Pane Opening Flow*

Sources:  
[src/app/api/plugins/mod.rs:1-4223]()  

---

### Summary Diagram: Natural Language to Code Entity Mapping for Plugins

```mermaid
stateDiagram-v2
    [*] --> PluginManifest : Declared in herdr-plugin.toml
    PluginManifest --> InstalledPluginInfo
    InstalledPluginInfo --> HandlePluginLink : App::handle_plugin_link
    HandlePluginLink --> PluginRegistry : plugin_registry::update
    StartPluginCommand --> SubprocessSpawn : std::process::Command
    SubprocessSpawn --> ReadCappedPluginOutput : runtime::read_capped_plugin_output
    PluginPaneOpenParams --> OpenPopupPane : App::open_plugin_popup_pane
```
*Diagram: Natural Language to Code Entity Space Association*

Sources:
[src/app/api/plugins/mod.rs:68-88]()  
[src/app/api/plugins/runtime.rs:16-159]()  
[src/app/api/plugins/manifest.rs:1-211]()

---

### Summary Diagram: Plugin Registry Persistence and Runtime Interaction

```mermaid
flowchart LR
    CLI["User CLI herdr plugin link install"] --> API["App RPC handle_plugin_link"]
    API --> Update["update_installed_plugins"]
    Update --> Lock["plugin_registry::update"]
    Lock --> LockFile[plugins.lock file lock]
    LockFile --> PluginsJSON["plugins.json persistent storage"]
    PluginsJSON --> Load["App reloads installed_plugins"]
    AppLoop["App main loop"] --> PluginExec["App::start_plugin_command"]
    PluginExec --> Spawn["Create subprocess with env vars"]
    Spawn --> OutputCap["Cap stdout stderr size"]
    OutputCap --> Event["Emit PluginCommandFinished event"]
```
*Diagram: Plugin Registry and Execution Data Flow*

Sources:
[src/app/api/plugins/mod.rs:27-66]()  
[src/app/api/plugins/runtime.rs:16-142]()  
[src/persist/plugin_registry.rs:1-158]()

---

## References

- Plugin system API and runtime implementation: [src/app/api/plugins/mod.rs](), [src/app/api/plugins/runtime.rs](), [src/app/api/plugins/panes.rs]()
- Plugin registry persistence: [src/persist/plugin_registry.rs]()
- CLI plugin commands implementation: [src/cli/plugin.rs]()
- Marketplace website docs: [docs/next/website/src/content/docs/plugins.mdx]()

---

# Page: Remote Access, Machines, and SSH

# Remote Access, Machines, and SSH

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/connecting-machines.mdx](docs/next/website/src/content/docs/connecting-machines.mdx)
- [src/api/schema/agents.rs](src/api/schema/agents.rs)
- [src/api/schema/common.rs](src/api/schema/common.rs)
- [src/api/schema/server.rs](src/api/schema/server.rs)
- [src/api/schema/tabs.rs](src/api/schema/tabs.rs)
- [src/api/schema/workspaces.rs](src/api/schema/workspaces.rs)
- [src/api/schema/worktrees.rs](src/api/schema/worktrees.rs)
- [src/cli/status.rs](src/cli/status.rs)
- [src/cli/target.rs](src/cli/target.rs)
- [src/remote.rs](src/remote.rs)
- [src/remote/attach.rs](src/remote/attach.rs)
- [src/remote/host.rs](src/remote/host.rs)
- [src/remote/process.rs](src/remote/process.rs)
- [src/remote/saved.rs](src/remote/saved.rs)
- [tests/machine_api.rs](tests/machine_api.rs)

</details>



This page provides an overview of herdr's remote access, multi-machine federation, SSH bootstrapping, and persistence mechanisms. Herdr allows users to treat remote servers as seamless local development environments by running a local **thin client** that bridges terminal UI, input, and desktop integration to a remote **headless server** over an SSH tunnel [src/remote/attach.rs:54-107](), [docs/next/website/src/content/docs/connecting-machines.mdx:3-8]().

## Thin Client Architecture

When running in remote mode, the local herdr client avoids managing local PTYs or session states directly. Instead, it establishes an `SshStdioBridge` that multiplexes the herdr IPC protocol over standard input and output streams of an underlying SSH process [src/remote/attach.rs:75-107](), [src/remote/saved.rs:35-43](). The local thin client handles `ratatui` rendering, local keybindings, sidebars, and client-side theming, while the remote headless server manages panes, workspaces, and background agent processes [docs/next/website/src/content/docs/connecting-machines.mdx:6-8]().

Title: Remote Attach & Stdio Bridge Subsystem
```mermaid
graph TD
    CLI["\"herdr --remote <target>\""] --> RunRemote["\"remote::attach::run_remote()\""]
    RunRemote --> RemoteSsh["\"remote::attach::RemoteSsh\""]
    RemoteSsh --> Bridge["\"remote::attach::SshStdioBridge\""]
    Bridge --> LocalSocket["\"interprocess::local_socket\""]
    LocalSocket --> Client["\"client::run_client_process()\""]
```
Sources: [src/remote/attach.rs:54-107](), [src/remote/saved.rs:35-43]()

For details on platform detection, binary discovery, compatibility checks, setup of the session lifecycle, and the `SshStdioBridge` IPC tunnel, see [Remote Session Lifecycle](#8.1).

## SSH Bootstrap, Provisioning, and Configuration Management

Herdr automates remote environment setup by executing pre-flight checks against SSH targets. It detects the remote host architecture and operating system, discovers or provisions compatible binaries via Homebrew, mise, Nix, or direct script installation, and manages temporary SSH `ControlMaster` configuration overlays for connection reuse and keepalives [src/remote/attach.rs:109-146](), [docs/next/website/src/content/docs/connecting-machines.mdx:10-18](). Unmanaged or custom SSH targets rely on existing user configuration while enforcing strict host-key checking and fallback paths.

Sources: [src/remote/attach.rs:109-146](), [src/remote/saved.rs:20-57](), [docs/next/website/src/content/docs/connecting-machines.mdx:10-18]()

## Session Persistence and Live Handoff

To protect against unexpected network drops or server restarts, herdr employs multiple persistence layers. Remote servers run as independent daemons maintaining PTY processes across client disconnections [docs/next/website/src/content/docs/connecting-machines.mdx:6-8](). Upon server restart, session state, pane geometry, and working directories are restored from persistence files [src/remote/attach.rs:54-88](). Additionally, experimental live handoff mechanisms allow transferring active PTY file descriptors via socket file descriptor passing (`SCM_RIGHTS`) during zero-downtime server upgrades [src/api/schema/server.rs:8-32]().

Sources: [src/remote/attach.rs:54-88](), [src/api/schema/server.rs:8-32](), [docs/next/website/src/content/docs/connecting-machines.mdx:6-8]()

For an in-depth explanation of live persistence, snapshot restore, live handoff mechanics, and pane screen history replay, see [Persistence Modes](#8.2).

## Multi-Machine Endpoints and Federation

Herdr supports organizing multiple local and remote machines as first-class navigable endpoints within a single TUI instance [docs/next/website/src/content/docs/connecting-machines.mdx:3-6](). The client loads machine profiles via `EndpointCatalog`, monitors endpoint health and reconnection states through a background supervisor loop, and multiplexes requests via `SavedSshApiBridge` [src/remote/saved.rs:59-122](), [src/cli/target.rs:66-101]().

Title: Multi-Machine CLI Target & API Bridge
```mermaid
graph TD
    User["\"User Machine Command\""] --> Target["\"cli::target::maybe_run()\""]
    Target --> Catalog["\"client::endpoint::EndpointCatalog\""]
    Catalog --> SavedApiBridge["\"remote::saved::SavedSshApiBridge\""]
    SavedApiBridge --> ApiClient["\"api::client::ApiClient\""]
```
Sources: [src/cli/target.rs:27-101](), [src/remote/saved.rs:59-122]()

For comprehensive details on endpoint catalogs, supervisor health loops, writer message lanes, aggregate navigation, and management of saved SSH machine profiles via `herdr machine`, see [Multi-Machine Endpoints and Federation](#8.3).

## Child Pages

- [Remote Session Lifecycle](#8.1) — Platform detection, binary discovery, compatibility checks, provisioning, ControlMaster, and SshStdioBridge.
- [Persistence Modes](#8.2) — Live persistence, snapshot restore, live handoff, and pane screen history replay.
- [Multi-Machine Endpoints and Federation](#8.3) — Endpoint catalog/registry, activation, supervisor/health, writer lanes, aggregate navigation, and saved SSH machines.

---

Sources:
- [src/remote/attach.rs:54-146]()
- [src/remote/saved.rs:20-122]()
- [src/cli/target.rs:27-101]()
- [src/api/schema/server.rs:8-32]()
- [docs/next/website/src/content/docs/connecting-machines.mdx:3-18]()

---

# Page: Remote Session Lifecycle

# Remote Session Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/connecting-machines.mdx](docs/next/website/src/content/docs/connecting-machines.mdx)
- [src/api/client.rs](src/api/client.rs)
- [src/cli/machine.rs](src/cli/machine.rs)
- [src/cli/spec/machine.rs](src/cli/spec/machine.rs)
- [src/cli/target.rs](src/cli/target.rs)
- [src/client/endpoint.rs](src/client/endpoint.rs)
- [src/client/endpoint/catalog.rs](src/client/endpoint/catalog.rs)
- [src/client/endpoint/ssh_metadata.rs](src/client/endpoint/ssh_metadata.rs)
- [src/client/endpoint/supervisor.rs](src/client/endpoint/supervisor.rs)
- [src/client/endpoint/writer.rs](src/client/endpoint/writer.rs)
- [src/client/handshake.rs](src/client/handshake.rs)
- [src/client/terminal_sessions.rs](src/client/terminal_sessions.rs)
- [src/client/transport.rs](src/client/transport.rs)
- [src/ipc.rs](src/ipc.rs)
- [src/remote/attach.rs](src/remote/attach.rs)
- [src/remote/process.rs](src/remote/process.rs)
- [src/remote/saved.rs](src/remote/saved.rs)
- [tests/machine_api.rs](tests/machine_api.rs)
- [tests/machine_setup.rs](tests/machine_setup.rs)
- [tests/remote_attach.rs](tests/remote_attach.rs)

</details>



The purpose and scope of this section is to detail the technical lifecycle of a remote session in `herdr` when using `herdr --remote` or connecting via saved SSH machine profiles. This encompasses platform detection, remote binary discovery, compatibility checks, automated provisioning, SSH ControlMaster multiplexing, and core IPC tunneling via `SshStdioBridge` and `SavedSshApiBridge`.

Sources: `[src/remote/attach.rs:1-106]`, `[src/remote/saved.rs:20-122]()`

---

## Remote Launch Sequence and Saved Connections

When a user initiates a remote connection—either through a direct launch (`herdr --remote <target>`) or via saved machine profiles (`herdr machine add` / `connect_saved_ssh`)—`herdr` progresses through a structured sequence to verify targets, negotiate transports, and establish client-server sessions.

### 1. Argument Extraction and Target Validation
- **Target Parsing**: The entry function `run_remote(remote: RemoteLaunch)` in `[src/remote/attach.rs:53-106]()` validates remote targets via `validate_remote_target` to ensure compliance with expected SSH formats.
- **Saved SSH Validation**: Saved endpoints go through `validated_saved_ssh()` in `[src/remote/saved.rs:189-194]()` and `check_saved_ssh()` in `[src/remote/attach.rs:108-145]()`, ensuring profile IDs and session names are well-formed before attempting connection setup.

### 2. Platform Detection and Binary Discovery
- **Platform Probing**: `detect_remote_platform()` queries remote OS and architecture parameters over SSH to construct a target `RemoteHerdr` descriptor `[src/remote/attach.rs:167-172]()`.
- **Binary Candidates**: `remote_binary_candidates()` searches the remote `$PATH` and standard directories (`~/.local/bin/herdr`) for compatible existing installations, respecting overrides such as `HERDR_REMOTE_BINARY` `[src/remote/attach.rs:47]`, `[src/remote/attach.rs:168]()`.

### 3. Provisioning and Server Readiness
- **Automated Provisioning**: `prepare_remote_herdr()` handles missing or incompatible remote binaries by copying the local binary (if architectures match) or fetching a platform release asset from `STABLE_UPDATE_MANIFEST_URL` `[src/remote/attach.rs:45]`, `[src/remote/attach.rs:80]()`.
- **Server Readiness**: `ensure_remote_server_ready()` verifies that the remote `HeadlessServer` is active and honors the required endpoint protocol generation (`CURRENT_PROTOCOL`) `[src/remote/attach.rs:44]`, `[src/remote/attach.rs:81-87]()`.

### Code Entity Mapping: Launch & Provisioning Pipeline

```mermaid
graph TD
    subgraph "Launch Entrypoints"
        run_remote["run_remote"] --> RemoteSshNew["RemoteSsh::new"]
        check_saved_ssh["check_saved_ssh"] --> RemoteSshNonInteractive["RemoteSsh::new_noninteractive"]
    end
    subgraph "Discovery and Provisioning"
        RemoteSshNew --> detect_remote_platform["detect_remote_platform"]
        detect_remote_platform --> remote_binary_candidates["remote_binary_candidates"]
        remote_binary_candidates --> prepare_remote_herdr["prepare_remote_herdr"]
        prepare_remote_herdr --> ensure_remote_server_ready["ensure_remote_server_ready"]
    end
    subgraph "Saved Endpoints"
        RemoteSshNonInteractive --> validated_saved_ssh["validated_saved_ssh"]
        validated_saved_ssh --> find_installed_remote_herdr["find_installed_remote_herdr"]
    end
```

Sources: `[src/remote/attach.rs:44-172]`, `[src/remote/saved.rs:189-194]()`

---

## SSH Infrastructure and ControlMaster

Herdr optimizes remote connections by orchestrating OpenSSH ControlMaster options, reducing latency during repeated API queries and interactive sessions.

| Feature | Implementation Details |
| :--- | :--- |
| **ControlMaster Multiplexing** | Establishes a shared connection socket (`ctl`) to reuse existing SSH connections across multiple subsystem channels `[src/remote/attach.rs:52]()`. |
| **Shared Transports** | `RemoteSsh::prepare_shared_transport()` manages ControlPath state and falls back or retries when transport channels fail `[src/remote/saved.rs:28]`, `[src/remote/saved.rs:136-138]()`. |
| **Authentication Pipelines** | Integrates with OpenSSH credential agents; detects authentication failures (`Permission denied`) and surfaces guidance to load keys via `ssh-add` `[docs/next/website/src/content/docs/connecting-machines.mdx:12-19]()`. |
| **Compression** | Requests SSH compression (`-C`) to minimize overhead over limited bandwidth connections without altering interactive input delivery `[docs/next/website/src/content/docs/connecting-machines.mdx:10]()`. |

Sources: `[src/remote/attach.rs:52]`, `[src/remote/saved.rs:28]`, `[src/remote/saved.rs:136-138]`, `[docs/next/website/src/content/docs/connecting-machines.mdx:10-19]()`

---

## SshStdioBridge, SavedSshApiBridge, and IPC Tunneling

`SshStdioBridge` and `SavedSshApiBridge` provide local proxy layers that bridge standard I/O from an SSH subprocess to local Unix domain sockets or named pipes consumed by the client or CLI. Processes are wrapped in `OwnedSshChild` `[src/remote/process.rs:17-25]()` and data flows through `CancellablePipe` `[src/remote/process.rs:58-70]()`.

### Architecture: Remote Session Bridge

```mermaid
graph TD
    LocalClientProcess["LocalClientProcess"] -->|LocalSocket| SshStdioBridge["SshStdioBridge::start"]
    SshStdioBridge -->|Stdin/Stdout| OwnedSshChild["OwnedSshChild"]
    OwnedSshChild -->|EncryptedTunnel| OpenSSHServer["OpenSSH Server"]
    OpenSSHServer -->|Stdio| RunRemoteClientBridge["run_remote_client_bridge"]
    RunRemoteClientBridge -->|UnixSocket| HeadlessServer["HeadlessServer"]
```

Sources: `[src/remote/attach.rs:89-97]`, `[src/remote/saved.rs:35-43]`, `[src/remote/saved.rs:106-113]`, `[src/remote/process.rs:17-25]()`

### Key IPC Classes and Functions
- `SshStdioBridge::start()`: Spawns the underlying SSH process and manages bi-directional pipe streaming between local IPC socket paths and SSH stdio `[src/remote/attach.rs:89-97]()`.
- `SavedSshApiBridge::start()`: Discovers or uses cached metadata (`SshMetadataCache`) to spin up an API bridge socket for non-interactive CLI commands targeting remote machines (`herdr machine ...` or `--machine`) `[src/remote/saved.rs:69-122]()`.
- `connect_saved_ssh()`: Establishes a live TUI stream connection to a saved remote profile with cancellation tokens (`Arc<AtomicBool>`) `[src/remote/saved.rs:20-57]()`.

Sources: `[src/remote/attach.rs:89-97]`, `[src/remote/saved.rs:20-122]()`

---

## Technical Entity Mapping

The following sequence diagram maps the remote session lifecycle functions across code modules from initialization to client attachment:

```mermaid
sequenceDiagram
    participant CLI as "src/main.rs"
    participant ATTACH as "src/remote/attach.rs"
    participant SAVED as "src/remote/saved.rs"
    participant SSH as "OpenSSH"
    participant BRIDGE as "SshStdioBridge"
    participant SRV as "HeadlessServer"

    CLI->>ATTACH: run_remote(RemoteLaunch)
    ATTACH->>ATTACH: prepare_remote_herdr()
    ATTACH->>ATTACH: ensure_remote_server_ready()
    ATTACH->>BRIDGE: SshStdioBridge::start()
    
    note over CLI,SAVED: For API / Saved Machine Commands
    CLI->>SAVED: SavedSshApiBridge::start()
    SAVED->>SSH: spawn ssh subprocess
    SSH->>SRV: connect remote bridge socket

    ATTACH->>CLI: run_client_process()
```

Sources: `[src/remote/attach.rs:53-106]`, `[src/remote/saved.rs:20-122]()`

---

# Summary

The remote session lifecycle in `herdr` combines:
- Rigorous target verification and platform discovery (`detect_remote_platform`, `remote_binary_candidates`).
- Automated provisioning (`prepare_remote_herdr`) and server capability/protocol validation (`ensure_remote_server_ready`).
- Streamlined SSH transport multiplexing via ControlMaster configuration and shared transports (`RemoteSsh`, `SavedSshApiBridge`).
- Robust IPC tunneling (`SshStdioBridge`, `connect_saved_ssh`) ensuring transparent JSON-RPC and TUI protocol proxying over SSH stdio.

Sources: `[src/remote/attach.rs:1-106]`, `[src/remote/saved.rs:1-145]`, `[docs/next/website/src/content/docs/connecting-machines.mdx:1-67]()`

---

# Page: Persistence Modes

# Persistence Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/ja/persistence-remote.mdx](docs/next/website/src/content/docs/ja/persistence-remote.mdx)
- [docs/next/website/src/content/docs/persistence-remote.mdx](docs/next/website/src/content/docs/persistence-remote.mdx)
- [docs/next/website/src/content/docs/zh-cn/persistence-remote.mdx](docs/next/website/src/content/docs/zh-cn/persistence-remote.mdx)
- [src/client/shell/config.rs](src/client/shell/config.rs)
- [src/client/shell/preferences.rs](src/client/shell/preferences.rs)
- [src/client/shell/render.rs](src/client/shell/render.rs)
- [src/client/shell/tests/keybindings_settings.rs](src/client/shell/tests/keybindings_settings.rs)
- [src/persist/restore.rs](src/persist/restore.rs)
- [src/remote/args.rs](src/remote/args.rs)

</details>



## Purpose and Scope

This page details the technical implementation, data flows, and key structures involved in Herdr's persistence subsystems. Herdr maintains terminal sessions, client layout preferences, and background process runtimes across client detachments, server restarts, and live binary upgrades through five primary persistence mechanisms:
1. **Live Persistence:** The background server (`HeadlessServer`) keeps PTY processes and terminal runtimes (`TerminalRuntime`) alive independently of client socket attachments `[docs/next/website/src/content/docs/persistence-remote.mdx:6-16]`, `[src/server/headless/bootstrap.rs:75-99]()`.
2. **Snapshot Restore:** On server stop or restart, session shapes, workspaces, tabs, and layout trees are persisted via `SessionSnapshot` and rehydrated via `restore()` in `src/persist/restore.rs` `[src/persist/restore.rs:66-93]()`, `[src/server/handoff.rs:37-54]()`.
3. **Live Handoff:** On Unix platforms, zero-downtime server upgrades transfer active PTY master file descriptors over Unix domain sockets using `SCM_RIGHTS` ancillary messages along with a `HandoffManifest` `[src/server/handoff.rs:37-54]`, `[src/server/headless/lifecycle.rs:25-175]()`.
4. **Pane Screen History Replay:** Terminal ANSI output history is serialized and re-injected into newly initialized terminal runtimes to reconstruct visible screens `[src/server/handoff.rs:31]`, `[src/server/headless/lifecycle.rs:99-100]()`.
5. **Client Chrome and Preference Persistence:** Client-side layout state (sidebar width, section splits, collapsed groups) is persisted locally per endpoint/session in JSON state files via `ClientChromePreferences` `[src/client/shell/config.rs:29-69]`, `[src/client/shell/preferences.rs:18-56]()`.

---

## 1. Live Persistence (Background Server)

Herdr adopts a client/server architecture where `HeadlessServer` (defined in `src/server/headless/bootstrap.rs` and managed via `HeadlessServer::run`) owns all PTY subprocesses, terminal runtimes (`TerminalRuntime`), and workspace states in the background `[src/server/headless/bootstrap.rs:75-99]()`.

- Clients connect via Unix domain sockets or named pipes (`client_socket_path()`), execute a handshake, and synchronize their UI state `[src/server/headless/bootstrap.rs:85-96]()`.
- Detaching (`ctrl+b q`) leaves the background server and all active pane runtimes running uninterrupted `[docs/next/website/src/content/docs/persistence-remote.mdx:12-16]()`.
- On Linux and macOS, the server ignores `SIGHUP`, preventing terminal hangup signals from terminating active sub-processes `[docs/next/website/src/content/docs/persistence-remote.mdx:16]()`.

### Diagram: Live Persistence Architecture (Code Entity Space)

```mermaid
graph TD
    Client["ClientUIOrCLI"] -->|"UnixDomainSocket"| ServerSocket["api::start_server_with_stop_control"]
    ServerSocket --> HeadlessServer["HeadlessServer::run"]
    HeadlessServer --> App["app::App"]
    App --> TerminalRuntimes["TerminalRuntimeMap"]
    TerminalRuntimes --> PTY["portable_pty::Child"]
```

Sources: `[docs/next/website/src/content/docs/persistence-remote.mdx:6-16]`, `[src/server/headless/bootstrap.rs:44-100]()`

---

## 2. Snapshot Restore

When the background server stops and restarts, running PTY processes terminate. To preserve session topology, Herdr serializes session state into JSON snapshots (`session.json`), which are rehydrated upon startup via `restore()` and `restore_with_imports` defined in `src/persist/restore.rs` `[src/persist/restore.rs:66-93]()`.

### Data Structures and Restore Logic

Snapshots are defined in `src/persist/snapshot.rs`:
- `SessionSnapshot`: Root container storing workspaces, the active workspace ID, and selected indices `[src/server/handoff.rs:43]()`.
- `WorkspaceSnapshot`: Stores workspace name, tab list, and tab layout trees.
- `TabSnapshot`: Contains the Binary Space Partitioning (BSP) layout tree of panes.
- `LayoutSnapshot`: Recursive node representation (either a leaf pane or a split container).

The `restore()` function orchestrates rehydration by spawning fresh shell processes within saved working directories (`cwd`) and aligning imported or restored runtime states `[src/persist/restore.rs:66-93]()`.

### Diagram: Snapshot Rehydration Flow

```mermaid
graph TD
    Disk["SessionJsonOnDisk"] --> Load["crate::persist::capture"]
    Load --> Snapshot["SessionSnapshot"]
    Snapshot --> Rehydrate["restore::restore"]
    Rehydrate --> Spawning["SpawnPTYSubprocesses"]
```

Sources: `[src/persist/restore.rs:66-93]`, `[src/server/headless/bootstrap.rs:63-73]`, `[src/server/handoff.rs:43]()`

---

## 3. Live Handoff (Zero-Downtime Server Switch)

Live handoff allows an existing Herdr server process to transfer ownership of live PTY master file descriptors and session manifests to a newly spawned server binary without dropping user sessions or terminating subprocesses `[src/server/headless/lifecycle.rs:25-175]()`.

This feature is implemented across:
- `src/server/headless/lifecycle.rs`: Implements `HeadlessServer::perform_live_handoff()` `[src/server/headless/lifecycle.rs:25-175]()`.
- `src/server/handoff.rs`: Manages socket creation via `handoff_socket_path()`, `HandoffManifest` serialization, and `SCM_RIGHTS` file descriptor passing `[src/server/handoff.rs:37-66]()`.

### Protocol Steps

1. **Initiation:** The old server calls `HeadlessServer::perform_live_handoff`, spawning a new server process with the `--handoff-import` argument `[src/server/headless/bootstrap.rs:8]`, `[src/server/headless/lifecycle.rs:25-126]`.
2. **Manifest Generation:** A `HandoffManifest` struct is constructed containing the `SessionSnapshot` and an array of `HandoffRuntimeState` objects for every active pane `[src/server/headless/lifecycle.rs:108-115]()`.
3. **Socket Binding & Validation:** A temporary Unix domain socket is bound using `crate::server::handoff::bind_listener()` `[src/server/headless/lifecycle.rs:40]`. The new import server connects, validates the authentication token, and reads the manifest `[src/server/handoff.rs:151-177]()`.
4. **FD Transfer (`SCM_RIGHTS`):** PTY master file descriptors are duplicated (`runtime.duplicate_handoff_fd()`) and transmitted across the Unix socket in batches (`FDS_PER_MESSAGE = 64`) using Unix ancillary data (`SCM_RIGHTS`) `[src/server/handoff.rs:28-29]`, `[src/server/headless/lifecycle.rs:130-165]()`.
5. **Import & Rollback:** The new server adopts the transferred FDs into new `TerminalRuntime` instances via `restore_handoff()` in `src/persist/restore.rs` `[src/persist/restore.rs:95-119]()`. If any step fails, the old server cleans up open descriptors and terminates the child import process safely `[src/server/headless/lifecycle.rs:141-147]()`.

### Diagram: Live Handoff Protocol (Code Entity Space)

```mermaid
graph TD
    OldServer["HeadlessServer::perform_live_handoff"] -->|spawn with --handoff-import| ImportServer["run_handoff_import_server"]
    OldServer -->|bind_listener| Socket["handoff_socket_path UnixListener"]
    OldServer -->|send_fds| SCM["SCM_RIGHTS Ancillary Message"]
    SCM --> ImportServer
    ImportServer --> AppFromHandoff["restore::restore_handoff"]
    AppFromHandoff --> TerminalRuntime["ImportedHandoffRuntime"]
```

Sources: `[src/server/headless/bootstrap.rs:8-31]`, `[src/server/headless/lifecycle.rs:25-175]`, `[src/server/handoff.rs:28-66]`, `[src/persist/restore.rs:95-119]()`

---

## 4. Pane Screen History Replay

To preserve visual terminal state across server restarts or layout restores when live handoff is unavailable, Herdr supports serializing recent screen content.

- **History Buffer:** Pane output history is stored as ANSI-encoded text sequences within `initial_history_ansi` in `HandoffRuntimeState` `[src/server/headless/lifecycle.rs:99-100]()`.
- **Size Capping:** History payload size is capped per pane by `MAX_REPLAY_BYTES_PER_PANE` (8 KB) to prevent excessive IPC memory usage during serialization `[src/server/handoff.rs:31]()`.
- **Replay Execution:** Upon initializing a terminal runtime in the restored or imported server, the initial history ANSI buffer is written directly to the PTY buffers before the UI begins rendering frames `[src/server/headless/lifecycle.rs:99-100]()`.

### Diagram: Screen History Replay Sequence

```mermaid
sequenceDiagram
    participant OldServer as HeadlessServer
    participant Manifest as HandoffManifest
    participant NewServer as ImportedHeadlessServer
    participant Runtime as TerminalRuntime

    OldServer->>Manifest: "Populate initial_history_ansi (max 8KB)"
    Manifest->>NewServer: "Transmit over handoff socket"
    NewServer->>Runtime: "Inject ANSI history into terminal buffer"
    Runtime->>NewServer: "Ready for rendering"
```

Sources: `[src/server/handoff.rs:31]`, `[src/server/headless/lifecycle.rs:99-100]()`

---

## 5. Client Chrome and Preference Persistence

In addition to server-side session persistence, client-side UI configurations (sidebar width, section splits, collapsed groups, and agent sorting) are persisted across runs via `ClientChromePreferences` stored in `state_dir().join("client-shell/")` `[src/client/shell/config.rs:29-69]`, `[src/client/shell/preferences.rs:18-56]()`.

- **Local Endpoint Preferences:** Computed via `path_for_local_endpoint(socket_path)` using an FNV hash of the socket path `[src/client/shell/preferences.rs:33-42]()`.
- **Remote Endpoint Preferences:** Remote SSH preferences belong to the target machine and session rather than ephemeral proxy sockets, generated via `path_for_remote_endpoint(target, session)` using a SHA-256 hash `[src/client/shell/preferences.rs:44-56]()`.
- **Atomic Writes:** Preferences are written safely via a temporary file rename in `preferences::store()` to prevent half-written JSON state files during concurrent updates `[src/client/shell/preferences.rs:63-84]()`.

Sources: `[src/client/shell/config.rs:29-69]`, `[src/client/shell/preferences.rs:18-84]()`

---

# Page: Multi-Machine Endpoints and Federation

# Multi-Multi-Machine Endpoints and Federation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/ja/connecting-machines.mdx](docs/next/website/src/content/docs/ja/connecting-machines.mdx)
- [docs/next/website/src/content/docs/zh-cn/connecting-machines.mdx](docs/next/website/src/content/docs/zh-cn/connecting-machines.mdx)
- [src/client/endpoint/activation.rs](src/client/endpoint/activation.rs)
- [src/client/endpoint/activation/protocol.rs](src/client/endpoint/activation/protocol.rs)
- [src/client/endpoint/activation_tests.rs](src/client/endpoint/activation_tests.rs)
- [src/client/endpoint/health.rs](src/client/endpoint/health.rs)
- [src/client/endpoint/registry.rs](src/client/endpoint/registry.rs)
- [src/client/events.rs](src/client/events.rs)
- [src/client/notifications.rs](src/client/notifications.rs)
- [src/client/shell/endpoint_navigation.rs](src/client/shell/endpoint_navigation.rs)
- [src/client/shell/endpoints.rs](src/client/shell/endpoints.rs)
- [src/client/shell/machine_diagnostics.rs](src/client/shell/machine_diagnostics.rs)
- [src/client/shell/tests/endpoints.rs](src/client/shell/tests/endpoints.rs)
- [src/client/shell_runtime.rs](src/client/shell_runtime.rs)
- [src/platform/linux/power.rs](src/platform/linux/power.rs)
- [src/platform/macos/power.rs](src/platform/macos/power.rs)
- [src/workspace/aggregate.rs](src/workspace/aggregate.rs)

</details>



This page documents the endpoint subsystem (`src/client/endpoint`) and machine management architecture within `herdr`. It covers the endpoint catalog and registry, the background supervisor and health monitoring lifecycle, message policies and writer lanes (`EndpointTransport`), federated aggregate navigation across multiple machines, saved SSH profiles via `herdr machine`, and the connecting-machines workflow.

---

## 1. Endpoint Catalog, Registry, and Profiles

The endpoint subsystem manages connections to local and remote `herdr` server instances. The core state structure representing a remote endpoint in the TUI client is `ClientEndpointId` and `ClientShellEndpoint`, defined alongside workspace and agent projections. This structure contains fields for the endpoint identifier (`ClientEndpointId`), human-readable label, connection status (`ClientEndpointStatus`), cached snapshot of the remote shell state, agent recency and presentation, agent view projections, and supported JSON-RPC methods `[src/client/shell/endpoints.rs:12-90]()`.

Endpoints have unique IDs distinguished as:
- Local endpoint: `ClientEndpointId::Local`
- Remote SSH endpoints: `ClientEndpointId::Ssh(ProfileId)`, where `ProfileId` identifies a saved machine profile `[src/client/shell/tests/endpoints.rs:10-18](), [src/client/shell/endpoints.rs:12-25]()`.

Saved SSH endpoints (`SavedSshEndpoint`) retain a persistent catalog of known remote machines, recording profile ID, label, target SSH string, remote session, and enabled state `[src/client/shell/tests/endpoints.rs:10-18]()`.

The client shell maintains a vector of these endpoints which is updated atomically from saved profile changes or connection lifecycle events via `ClientShellState::set_endpoint_catalog()` `[src/client/shell/endpoints.rs:46-105]()`. When updating the catalog, the local endpoint is always included, and known SSH endpoints are merged in with preserved connection statuses where applicable. Disabled or removed endpoints are pruned, and the active endpoint is revalidated `[src/client/shell/endpoints.rs:46-105]()`.

```mermaid
%% Diagram: CLI and endpoint profile to client shell endpoint relationship bridging code entity space
graph TD
    subgraph "Code Entity Space"
    Catalog["ClientShellState::set_endpoint_catalog"]
    Profile["SavedSshEndpoint"]
    ShellEndpoint["ClientShellEndpoint"]
    Local["ClientEndpointId::Local"]
    Ssh["ClientEndpointId::Ssh"]

    Catalog --> Profile
    Profile --> ShellEndpoint
    ShellEndpoint --> Local
    ShellEndpoint --> Ssh
    end
```
*Figure 1: Bridging endpoint profile catalog functions to client shell endpoint structures.*

Sources: `src/client/shell/endpoints.rs:12-90`, `src/client/shell/tests/endpoints.rs:10-18`

---

## 2. Transport, Writer Lanes, and Message Policy

Communication with each endpoint uses asynchronous IPC or SSH socket channels managed by a transport abstraction trait `EndpointTransport` `[src/client/endpoint/registry.rs:9-21]()`. Local and remote endpoints send client messages through underlying socket channels where message dispatching and generation checks are enforced `[src/client/shell_runtime.rs:15-35]()`.

### Implementation Highlights

- **Endpoint Transport Trait:** `EndpointTransport` defines the interface for sending messages (`send`), disconnecting (`disconnect`), flushing (`flush`), and retrieving transport errors (`take_error`) `[src/client/endpoint/registry.rs:9-21]()`.
- **Generation Tracking:** Connections within `EndpointRegistry` track specific connection generations to ensure stale messages or callbacks from prior dropped socket sessions are rejected before hitting active transport streams `[src/client/endpoint/registry.rs:62-68]()`.
- **Message Dispatch Gating:** Client shell actions targeting endpoints are filtered by `dispatch_client_shell_actions()`, verifying active connection generation and surface availability before queuing or dispatching protocol frames `[src/client/shell_runtime.rs:15-35]()`.

```mermaid
%% Diagram: NativeEndpointTransport write pipeline and threading bridging code entity space
graph TD
    subgraph "Code Entity Space"
    Dispatch["dispatch_client_shell_actions"]
    Commands["EndpointCommands"]
    Registry["EndpointRegistry"]
    Transport["EndpointTransport"]

    Dispatch -->|enqueue| Commands
    Commands -->|connection| Registry
    Registry -->|send| Transport
    end
```
*Figure 2: Data flow through the shell runtime action dispatch and endpoint transport pipeline.*

Sources: `src/client/shell_runtime.rs:15-35`, `src/client/endpoint/registry.rs:9-68`

---

## 3. Supervisor, Health Monitoring, and Reconnect Policy

Shepherding the lifecycle of local and remote server connections is managed by the client shell state, supervisors, and the underlying `EndpointRegistry` `[src/client/endpoint/registry.rs:84-118]()`. Endpoints move between statuses such as `Connecting`, `Online`, `Reconnecting`, `Attention` (health issues), and `Disabled` `[src/client/shell/endpoints.rs:12-15]()`.

Key policies include:

- **Reconnection Backoff and Diagnostic State:** Saved machines wait out reconnect backoff whenever they are not online or disabled (`machine_retryable()`) `[src/client/shell/machine_diagnostics.rs:39-47]()`. Users can trigger immediate retries via `ClientShellState::retry_machine()`, bypassing backoff delays `[src/client/shell/machine_diagnostics.rs:87-112]()`.
- **Health Probing and Heartbeats:** SSH connections are actively tracked using `EndpointHealth` which governs heartbeat intervals (`HEARTBEAT_INTERVAL` of 5s) and timeout expiration (`HEARTBEAT_TIMEOUT` of 10s) `[src/client/endpoint/health.rs:3-4]()`. If an endpoint exceeds the initial snapshot timeout or fails to respond to pings within heartbeat windows, its health status triggers an expiration action `[src/client/endpoint/health.rs:48-67]()`.
- **Machine Diagnostics:** Diagnostic errors and retry reports are tracked per endpoint in `MachineDiagnostics`, updating sidebar status badges and triggering reconnect CLI commands (`herdr machine reconnect`) `[src/client/shell/machine_diagnostics.rs:5-47]()`.

```mermaid
%% Diagram: Endpoint health monitoring and reconnect state flow
graph TD
    subgraph "Code Entity Space"
    Registry["EndpointRegistry"]
    Health["EndpointHealth"]
    Diagnostics["MachineDiagnostics"]
    Retry["ClientShellState::retry_machine"]

    Registry -->|tick_health| Health
    Health -->|HealthAction::Expired| Diagnostics
    Diagnostics -->|retry_requests| Retry
    end
```
*Figure 3: Supervision and health monitoring lifecycle control flow.*

Sources: `src/client/endpoint/registry.rs:84-219`, `src/client/endpoint/health.rs:1-73`, `src/client/shell/machine_diagnostics.rs:5-112`

---

## 4. Federated UI State and Aggregate Navigation

`herdr` presents all connected machines in a unified sidebar, aggregating their workspace, tab, and agent state while maintaining isolation of input and surface rendering to the active machine.

### ClientShellState Multi-Endpoint Model

- The `ClientShellState` struct maintains a vector of all `ClientEndpointId` and `ClientShellEndpoint` instances corresponding to active profiles `[src/client/shell/endpoints.rs:12-25]()`.
- Keyboard workspace navigation (`PreviousWorkspace` / `NextWorkspace`) and agent focus navigation aggregate across online endpoints and their visible workspaces/agents to present a seamless interaction layer `[src/client/shell/endpoint_navigation.rs:106-180]()`.
- Workspace aggregation computes overarching workspace states and collects pane details across tabs using `Workspace::aggregate_state()` and `Workspace::pane_details()` `[src/workspace/aggregate.rs:60-84]().`

```mermaid
%% Diagram: Aggregate navigation over multiple endpoints bridging code entity space
graph TD
    subgraph "Code Entity Space"
    Nav["ClientShellState::handle_endpoint_navigation"]
    Targets["aggregate_navigation::online_agent_targets"]
    AggState["Workspace::aggregate_state"]
    PaneDetails["Workspace::pane_details"]

    Nav --> Targets
    Nav --> AggState
    AggState --> PaneDetails
    end
```
*Figure 4: Client-side aggregate multi-machine state and navigation code entities.*

Sources: `src/client/shell/endpoint_navigation.rs:106-180`, `src/workspace/aggregate.rs:60-84`

---

## 5. The Connecting-Machines Workflow and CLI

Managing saved SSH machines and their lifecycle is implemented through client loop events, machine commands, and state notifications `[src/client/events.rs:4-37]()`.

### CLI Commands Summary

| Command                   | Description                                                  |
|---------------------------|--------------------------------------------------------------|
| `herdr machine list`      | Lists saved SSH machines with optional JSON output           |
| `herdr machine status`    | Shows reachability and health status of saved machines       |
| `herdr machine reconnect` | Triggers interactive SSH authentication recovery             |
| `herdr machine add`       | Adds and prepares a new saved SSH machine profile            |
| `herdr machine rename`    | Renames a saved machine profile                              |
| `herdr machine remove`    | Removes a saved machine profile                              |
| `herdr machine enable`    | Enables a saved machine profile for connection               |
| `herdr machine disable`   | Disables a saved machine profile from connection             |

### Client Loop Events and Workflow

- Client event loops (`ClientLoopEvent`) handle asynchronous server messages, disconnect notifications, supervisor events (`EndpointSupervisor`), and catalog updates (`EndpointCatalog`) `[src/client/events.rs:4-37]()`.
- When machine profiles are modified or added, the catalog updates dynamically, allowing seamless switching between local and remote endpoints without restarting the client session `[docs/next/website/src/content/docs/zh-cn/connecting-machines.mdx:30-55]().`

```mermaid
%% Diagram: CLI workflow for machine events and saved SSH machine lifecycle
graph TD
    subgraph "Code Entity Space"
    LoopEvent["ClientLoopEvent"]
    CatEvent["ClientLoopEvent::EndpointCatalog"]
    SupEvent["ClientLoopEvent::EndpointSupervisor"]
    DiscEvent["ClientLoopEvent::ServerDisconnected"]

    LoopEvent --> CatEvent
    LoopEvent --> SupEvent
    LoopEvent --> DiscEvent
    end
```
*Figure 5: Flow of client loop events for remote machine management.*

Sources: `src/client/events.rs:4-37`, `docs/next/website/src/content/docs/zh-cn/connecting-machines.mdx:30-55`

---

# References and Source Files

- Endpoint state and catalog: `src/client/shell/endpoints.rs`
- Endpoint supervisor lifecycle: `src/client/endpoint/supervisor.rs`
- Endpoint health metrics: `src/client/endpoint/health.rs`
- Endpoint registry and connections: `src/client/endpoint/registry.rs`
- Client shell action runtime dispatch: `src/client/shell_runtime.rs`
- Endpoint navigation aggregation: `src/client/shell/endpoint_navigation.rs`
- Machine diagnostics and badges: `src/client/shell/machine_diagnostics.rs`
- Workspace aggregation: `src/workspace/aggregate.rs`
- Client event loop definitions: `src/client/events.rs`
- Connecting machines documentation: `docs/next/website/src/content/docs/zh-cn/connecting-machines.mdx`, `docs/next/website/src/content/docs/ja/connecting-machines.mdx`

Sources:
`src/client/shell/endpoints.rs`
`src/client/endpoint/supervisor.rs`
`src/client/endpoint/health.rs`
`src/client/endpoint/registry.rs`
`src/client/shell_runtime.rs`
`src/client/shell/endpoint_navigation.rs`
`src/client/shell/machine_diagnostics.rs`
`src/workspace/aggregate.rs`
`src/client/events.rs`
`docs/next/website/src/content/docs/zh-cn/connecting-machines.mdx`
`docs/next/website/src/content/docs/ja/connecting-machines.mdx`

---

# Page: Platform Abstraction Layer

# Platform Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/platform/fallback.rs](src/platform/fallback.rs)
- [src/platform/linux.rs](src/platform/linux.rs)
- [src/platform/macos.rs](src/platform/macos.rs)
- [src/platform/mod.rs](src/platform/mod.rs)
- [src/platform/unix_common.rs](src/platform/unix_common.rs)
- [src/platform/windows.rs](src/platform/windows.rs)
- [src/selection.rs](src/selection.rs)
- [src/sound.rs](src/sound.rs)

</details>



The **Platform Abstraction Layer (PAL)** in herdr isolates core application logic from operating system-specific details. This separation ensures that features like process discovery, clipboard management, desktop notifications, input method editor (IME) toggling, and sound playback operate consistently across macOS, Linux, and Windows without scattering conditional compilation (`#[cfg]`) branches throughout product code.

The PAL is orchestrated primarily through `src/platform/mod.rs` [src/platform/mod.rs:1-5](), which delegates OS-specific implementations to specialized child modules (`macos.rs`, `linux.rs`, `windows.rs`, `unix_common.rs`, and `fallback.rs`) [src/platform/macos.rs:1-35](), [src/platform/linux.rs:1-35](), [src/platform/windows.rs:1-25]().

---

### Platform Capabilities and Dispatch

At runtime, herdr queries the platform abstraction layer to evaluate host capabilities. This allows the core application to enable or disable features gracefully based on what the underlying operating system supports, such as live handoff or direct terminal attach.

```mermaid
graph TD
    subgraph "Natural Language Space"
        HostCaps["Host Capabilities"]
        UnixPlatform["Unix Runtime"]
        WinPlatform["Windows Runtime"]
    end

    subgraph "Code Entity Space"
        HostCaps --> ModRs["src/platform/mod.rs"]
        UnixPlatform --> UnixCommon["src/platform/unix_common.rs"]
        WinPlatform --> WindowsMod["src/platform/windows.rs"]
    end

    ModRs --> UnixCommon
    ModRs --> WindowsMod
```
Sources: [src/platform/mod.rs:1-45]()

For in-depth details on Unix vs. Windows architecture and process dispatch, refer to the respective child pages:
- For macOS and Linux specifics, see [macOS and Linux Platform Implementations](#9.1).
- For Windows ConPTY and Toolhelp APIs, see [Windows Platform and ConPTY](#9.2).

---

### Foreground Process Discovery

A core pillar of herdr's intelligence is foreground process detection inside terminal panes. This capability allows the server to track active commands, understand shell states, and coordinate agent integrations accurately.

The PAL unifies process discovery behind abstract types like `ForegroundJob` and `ForegroundProcess`, dispatching to native OS APIs under the hood [src/platform/mod.rs:139-153]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        JobDef["Foreground Job Definition"]
        ProcInfo["Process Information"]
        ScanFunc["Foreground Scanning Function"]
    end

    subgraph "Code Entity Space"
        JobDef --> FGJobStruct["ForegroundJob src/platform/mod.rs"]
        ProcInfo --> FGProcStruct["ForegroundProcess src/platform/mod.rs"]
        ScanFunc --> ForegroundJobFunc["foreground_job src/platform/linux.rs"]
    end

    ForegroundJobFunc -- "Linux Procfs" --> ProcFs["/proc traversal"]
    ForegroundJobFunc -- "macOS Sysctl" --> MacSys["proc_pidinfo syscall"]
    ForegroundJobFunc -- "Windows Toolhelp" --> WinTool["CreateToolhelp32Snapshot"]
```
Sources: [src/platform/mod.rs:139-153](), [src/platform/linux.rs:30-80](), [src/platform/windows.rs:3-178]()

- **Linux:** Crawls `/proc` iteratively using bounded work budgets to inspect task lists and child pids safely [src/platform/linux.rs:30-80]().
- **Windows:** Uses Toolhelp snapshots, WMI queries, and job objects [src/platform/windows.rs:3-178]().

For detailed implementation logic, see [macOS and Linux Platform Implementations](#9.1) and [Windows Platform and ConPTY](#9.2).

---

### Clipboard, Notifications, and IME

The PAL abstracts host interaction utilities such as system clipboards, desktop notifications, and Input Method Editors (IME):
- **Clipboards:** Integrates with native utilities like `pbcopy`/`pbpaste` on macOS, `wl-copy`/`xclip` on Linux, and Win32 APIs on Windows.
- **Notifications:** Manages desktop notification dispatch across platforms [src/platform/windows.rs:18-24]().
- **IME:** Toggles keyboard input source states (e.g., using Carbon TIS on macOS [src/platform/macos.rs:43-45]() and Win32 window messages on Windows).

For platform-specific implementations and sequence details, consult [macOS and Linux Platform Implementations](#9.1) and [Windows Platform and ConPTY](#9.2).

Sources: [src/platform/macos.rs:43-45](), [src/platform/windows.rs:16-24]()

---

### Sound Playback

Herdr embeds notification audio assets (`done.mp3` and `request.mp3`) directly into the binary (`src/sound.rs`) and invokes lightweight native media players to provide feedback for agent state transitions (e.g., when an agent completes a task or requests input) [src/sound.rs:1-38]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentEvent["Agent State Change"]
        SoundAsset["Embedded Audio Asset"]
        PlayerBackend["System Audio Player"]
    end

    subgraph "Code Entity Space"
        AgentEvent --> PlayFn["play function src/sound.rs"]
        SoundAsset --> SoundDone["SOUND_DONE done.mp3"]
        SoundAsset --> SoundReq["SOUND_REQUEST request.mp3"]
        PlayerBackend --> RunPlayer["run_player src/sound.rs"]
    end

    PlayFn --> RunPlayer
    RunPlayer -- "macOS" --> AfplayCmd["afplay"]
    RunPlayer -- "Windows" --> WinPlayer["PowerShell MediaPlayer"]
    RunPlayer -- "Linux" --> LinuxPlayer["run_linux_player"]
```
Sources: [src/sound.rs:1-200]()

Platform audio backends:
- **macOS:** Uses the `afplay` command-line utility [src/sound.rs:118-124]().
- **Windows:** Invokes `System.Windows.Media.MediaPlayer` through PowerShell [src/sound.rs:131-200]().
- **Linux:** Relies on available audio players like `paplay`, `aplay`, or `ffplay`.

---

### Platform Child Pages

For comprehensive, platform-specific technical details, refer to the dedicated child pages:
- **[macOS and Linux Platform Implementations](#9.1)** — Covers macOS Carbon TIS, `sysctl`, `pbcopy`, Linux `/proc` crawling, WSL detection, `wl-copy`/`xclip`, and sound playback bindings.
- **[Windows Platform and ConPTY](#9.2)** — Covers Toolhelp snapshots, job objects, WMI queries, IME toggling, Named Pipes, and ConPTY integration via `portable-pty`.

---

# Page: macOS and Linux Platform Implementations

# macOS and Linux Platform Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/platform/fallback.rs](src/platform/fallback.rs)
- [src/platform/linux.rs](src/platform/linux.rs)
- [src/platform/macos.rs](src/platform/macos.rs)
- [src/platform/macos/input.rs](src/platform/macos/input.rs)
- [src/platform/macos/input_tests.rs](src/platform/macos/input_tests.rs)
- [src/platform/mod.rs](src/platform/mod.rs)
- [src/platform/unix_common.rs](src/platform/unix_common.rs)
- [src/platform/windows.rs](src/platform/windows.rs)
- [src/pty/actor/unix.rs](src/pty/actor/unix.rs)
- [src/selection.rs](src/selection.rs)
- [src/sound.rs](src/sound.rs)

</details>



The platform abstraction layer isolates OS-specific behaviors such as process discovery, clipboard interaction, system notifications, and terminal input quirks. This allows core application logic to remain platform-agnostic while leveraging native capabilities for performance and deep system integration on macOS and Linux.

Sources: [src/platform/mod.rs:1-5]()

---

## Platform Capabilities and Traits

Herdr defines capability flags and traits to adapt features across target operating systems without scattering conditional branches throughout product logic.

| Capability / Trait | macOS | Linux | Windows |
|---|---|---|---|
| `live_handoff` | Yes | Yes | No |
| `direct_terminal_attach` | Yes | Yes | No |
| `preserve_legacy_doubled_escape_input` | Yes | No | No |

These capabilities govern features such as live handoff of terminal sessions, direct terminal attachments, and specific input translation paths.

Sources: [src/platform/mod.rs:155-176]()

---

## macOS Implementation

The macOS implementation (`src/platform/macos.rs`) integrates deeply with the Carbon Text Input Services (TIS) framework for input method editor (IME) switching, secure file creation with ACLs, and process environment management.

### Input Method Editor (IME) Switching on macOS

Herdr manages keyboard input sources to prevent non-ASCII input from interfering with command prefix mode:
- **Input Source Switching**: When entering prefix mode, Herdr switches the system input source to an ASCII-capable layout (typically English). Upon exiting prefix mode, the original input source is restored.
- **Carbon TIS Bindings**: The code uses foreign function interfaces (FFI) to call Carbon APIs like `TISCopyCurrentKeyboardInputSource` and `TISSelectInputSource` to query and set the current keyboard layout [src/platform/macos.rs:1-45]().
- **Runloop Pumping**: Because the headless server lacks a native GUI event loop, it manually pumps the `CFRunLoop` using `CFRunLoopRunInMode` to process input source change notifications (`kTISNotifySelectedKeyboardInputSourceChanged`) [src/platform/macos.rs:1-45]().

### macOS IME Source Switching Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserEnteredPrefixMode["User enters Prefix Mode"]
        SystemSwitchedEN["System switches to English keyboard"]
    end

    subgraph "Code Entity Space"
        ModePrefix["Mode::Prefix"]
        SwitchInputSource["switch_to_ascii_input_source()"]
        TISCopy["tis_copy_current_keyboard_input_source()"]
        SourceCache["RetainedInputSource"]
        TISSelect["tis_select_input_source()"]
        RunLoopPump["pump_input_source_runloop()"]
        CFRunLoopRun["cf_run_loop_run_in_mode()"]

        ModePrefix --> SwitchInputSource
        SwitchInputSource --> TISCopy
        TISCopy --> SourceCache
        SourceCache --> TISSelect
        RunLoopPump --> CFRunLoopRun
    end

    UserEnteredPrefixMode --- ModePrefix
    SystemSwitchedEN --- TISSelect
```

Sources: [src/platform/macos.rs:1-45]()

### Secure File Creation and Canonical Input Validation

- **Exclusive ACL Creation**: Temporary configuration files on macOS are created using `openx_np` alongside Carbon/Darwin file-security APIs (`filesec_init`, `acl_init`) to attach non-inheriting empty ACLs (`ACL_FLAG_NO_INHERIT`) and enforce strict `0o600` permissions at creation time [src/platform/macos.rs:73-145]().
- **Canonical Input Preflight**: The `PtyInputGuard` struct and `validate_pty_submission` function sample terminal `termios` attributes and enforce line length bounds (`_PC_MAX_CANON`) before queueing large multi-byte string submissions over canonical PTY lines [src/platform/macos/input.rs:1-58]().

Sources: [src/platform/macos.rs:73-145](), [src/platform/macos/input.rs:1-58]()

---

## Linux Implementation

The Linux platform implementation (`src/platform/linux.rs`) relies on Linux kernel interfaces, primarily `/proc` filesystem introspection, WSL environment detection, and bounded process scan budgeting.

### Foreground Process and Job Detection on Linux

Herdr identifies active processes and jobs inside a terminal pane by:
- Inspecting the foreground process group ID (`TPGID`) for the master PTY device.
- Crawling `/proc` directories to discover all processes and threads belonging to the foreground process group.
- Enforcing strict scan budgets via `ForegroundScanBudget` to bound CPU and I/O overhead:
  - `FOREGROUND_TREE_SCAN_LIMIT` capping visited processes to `512` [src/platform/linux.rs:48-48]().
  - `FOREGROUND_TASK_ENTRY_LIMIT` limiting thread entries under `/proc/<pid>/task` to `2048` [src/platform/linux.rs:50-50]().
  - `FOREGROUND_CHILD_BYTE_LIMIT` reading at most `128 KiB` of `/proc/<pid>/task/<tid>/children` [src/platform/linux.rs:52-55]().
  - `FOREGROUND_CHILD_PID_LIMIT` bounding parsed child PIDs to `2048` [src/platform/linux.rs:57-58]().

### WSL Detection

To determine if the server executes inside Windows Subsystem for Linux (WSL), multiple heuristics are evaluated:
- Inspecting `/proc/sys/kernel/osrelease` and `/proc/version` for markers matching "microsoft" or "WSL".
- Checking environment variables such as `WSL_DISTRO_NAME` and `WSL_INTEROP` [src/platform/linux.rs:35-36]().
- Verifying the existence of `/run/WSL`.

### Linux Foreground Process Detection Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        IdentifyActiveShell["Pane identifies active shell"]
        ReadGroupInfo["System reads process group info"]
    end

    subgraph "Code Entity Space"
        AvailablePaneShell["available_pane_shell()"]
        ScanBudget["ForegroundScanBudget"]
        TreeLimit["FOREGROUND_TREE_SCAN_LIMIT"]
        ProcStat["/proc/{pid}/stat"]
        TaskEntryLimit["FOREGROUND_TASK_ENTRY_LIMIT"]
        TaskChildren["/proc/{pid}/task/{tid}/children"]

        IdentifyActiveShell --> AvailablePaneShell
        AvailablePaneShell --> ScanBudget
        ScanBudget --> TreeLimit
        TreeLimit --> ProcStat
        ScanBudget --> TaskEntryLimit
        TaskEntryLimit --> TaskChildren
        ReadGroupInfo --> ProcStat
    end
```

Sources: [src/platform/linux.rs:35-81]()

---

## Shared Unix Behaviors

macOS and Linux share common OS abstractions centralized in `src/platform/unix_common.rs`:
- **ChildPipe Handling**: `ChildPipe` wraps file descriptors for non-blocking I/O operations, implementing `Read` and `Write` through `libc::poll` and file descriptor flags (`O_NONBLOCK`) [src/platform/unix_common.rs:1-36]().
- **Client Stream Readers**: `ClientStreamReader` loops over `WouldBlock` conditions using `libc::poll` to wait for incoming socket streams efficiently [src/platform/unix_common.rs:101-128]().
- **Terminal Erase Byte**: Queries `tcgetattr` to fetch the active terminal's `VERASE` control character [src/platform/unix_common.rs:72-80]().

Sources: [src/platform/unix_common.rs:1-128]()

---

## Sound Notification System

The sound subsystem in `src/sound.rs` plays embedded notification assets (`done.mp3` and `request.mp3`) asynchronously in background threads via native system audio players:

| OS | Playback Tool | Notes |
|---|---|---|
| macOS | `afplay` | Directly renders embedded MP3 files [src/sound.rs:118-124]() |
| Linux | `paplay`, `pw-play`, `aplay`, or `ffplay` | Iterates through available audio playback utilities |
| Windows | `powershell.exe` via `System.Windows.Media.MediaPlayer` | Invokes a PowerShell script for media decoding [src/sound.rs:132-168]() |

Sources: [src/sound.rs:1-66](), [src/sound.rs:118-200]()

---

## Summary Diagram: Platform Implementations to Key Code Modules

```mermaid
graph TD
    PlatformLayer["Platform Abstraction Layer"]

    subgraph macOS
        MACOS_MOD["src/platform/macos.rs"]
        MACOS_INPUT["src/platform/macos/input.rs"]
        MACOS_TIS["Carbon TIS bindings"]
        MACOS_ACL["openx_np and ACL security"]
    end

    subgraph Linux
        LINUX_MOD["src/platform/linux.rs"]
        LINUX_PROC["ForegroundScanBudget and /proc crawling"]
        LINUX_WSL["WSL environment detection"]
    end

    subgraph SharedUnix
        UNIX_COMMON["src/platform/unix_common.rs"]
        CHILD_PIPE["ChildPipe and poll wrappers"]
        STREAM_READER["ClientStreamReader"]
    end

    subgraph SoundSubsystem
        SOUND_RS["src/sound.rs"]
        MACOS_SOUND["afplay"]
        LINUX_SOUND_PLAYER["paplay, ffplay"]
    end

    PlatformLayer --> macOS
    PlatformLayer --> Linux
    PlatformLayer --> SharedUnix
    PlatformLayer --> SoundSubsystem

    MACOS_MOD --> MACOS_TIS
    MACOS_MOD --> MACOS_ACL
    MACOS_INPUT --> MACOS_TIS

    LINUX_MOD --> LINUX_PROC
    LINUX_MOD --> LINUX_WSL

    SharedUnix --> CHILD_PIPE
    SharedUnix --> STREAM_READER

    SoundSubsystem --> MACOS_SOUND
    SoundSubsystem --> LINUX_SOUND_PLAYER
```

Sources: [src/platform/macos.rs](), [src/platform/linux.rs](), [src/platform/unix_common.rs](), [src/sound.rs](), [src/platform/mod.rs]()

---

# Page: Windows Platform and ConPTY

# Windows Platform and ConPTY

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [distribution/install.sh](distribution/install.sh)
- [scripts/test_unix_installer.py](scripts/test_unix_installer.py)
- [scripts/test_vendor_portable_pty.py](scripts/test_vendor_portable_pty.py)
- [scripts/windows_install_conpty_package_test.ps1](scripts/windows_install_conpty_package_test.ps1)
- [scripts/windows_smoke_conpty_path.ps1](scripts/windows_smoke_conpty_path.ps1)
- [src/platform/fallback.rs](src/platform/fallback.rs)
- [src/platform/linux.rs](src/platform/linux.rs)
- [src/platform/macos.rs](src/platform/macos.rs)
- [src/platform/mod.rs](src/platform/mod.rs)
- [src/platform/unix_common.rs](src/platform/unix_common.rs)
- [src/platform/windows.rs](src/platform/windows.rs)
- [src/selection.rs](src/selection.rs)
- [vendor/patches/portable-pty/0002-windows-raw-command-tail.patch](vendor/patches/portable-pty/0002-windows-raw-command-tail.patch)
- [vendor/patches/portable-pty/0003-reject-malformed-windows-environments.patch](vendor/patches/portable-pty/0003-reject-malformed-windows-environments.patch)
- [vendor/patches/portable-pty/0004-skip-directories-when-resolving-windows-programs.patch](vendor/patches/portable-pty/0004-skip-directories-when-resolving-windows-programs.patch)
- [vendor/portable-pty.patches.md](vendor/portable-pty.patches.md)
- [vendor/portable-pty/Cargo.toml](vendor/portable-pty/Cargo.toml)
- [vendor/portable-pty/Cargo.toml.orig](vendor/portable-pty/Cargo.toml.orig)
- [vendor/portable-pty/src/cmdbuilder.rs](vendor/portable-pty/src/cmdbuilder.rs)
- [vendor/portable-pty/src/win/psuedocon.rs](vendor/portable-pty/src/win/psuedocon.rs)

</details>



Native Windows support in `herdr` leverages the **Windows Pseudo Console (ConPTY)** API alongside Win32 system features such as toolhelp snapshots, Job Objects, Named Pipes, and Windows Management Instrumentation (WMI). It diverges from the Unix PTY and socket models due to fundamental OS differences. This page documents these platform-specific implementations found primarily in `src/platform/windows.rs` and the vendored `portable-pty` integration layers, demonstrating how `herdr` manages terminal I/O, process lifecycles, IPC, and input handling on Windows.

---

## Process Management and Caching

Windows does not expose Unix-like `/proc` or process group signaling. Therefore, `herdr` uses Win32 **Toolhelp snapshots** (`CreateToolhelp32Snapshot`) for process enumeration and subtree construction, essential for foreground job detection and agent heuristics.

### CreateToolhelp32Snapshot and Process Caching

Repeated snapshots are costly; `herdr` caches the snapshot results in a global process marker cache. This cache limits snapshot frequency to balance accuracy and CPU overhead [src/platform/windows.rs:1-188]().

- The snapshot captures process IDs, parent PIDs, and command lines.
- Querying foreground jobs integrates cached snapshot data for up-to-date process trees.

### Current Working Directory (CWD) Inspection via NT API

Unlike Unix where `/proc/<pid>/cwd` provides direct CWD insight, Windows requires invoking `NtQueryInformationProcess` with `ProcessBasicInformation` to retrieve process environment addresses and ultimately the working directory [src/platform/windows.rs:1-188]().

- This reads internal **PEB (Process Environment Block)** structures.
- The CWD is cached per process to support workspace naming heuristics and agent context association.

### Process Hierarchy Diagram

**Title: Windows Process Metadata Resolution and Caching**

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Foreground Process Scan"]
        NL2["WorkingDirectoryQuery"]
    end

    subgraph "Code Entity Space"
        A["PROCESS_RUNTIME_MARKER_CACHE"]
        B["CachedProcessRuntimeMarker"]
        C["available_pane_shell"]
        D["process_cwd"]
    end

    subgraph "Windows API / Data"
        E["CreateToolhelp32Snapshot"]
        F["Process32FirstW_And_Process32NextW"]
        G["NtQueryInformationProcess"]
        H["PROCESSENTRY32W_structs"]
        I["PROCESS_BASIC_INFORMATION"]
        J["Cached_CWD"]
    end

    NL1 --> C
    NL2 --> D
    C -- "Uses cached markers" --> A
    A -- "Holds markers keyed by PID" --> B
    A -- "Populated from snapshot APIs" --> E
    E -- "Enumerates processes" --> F
    F -- "Yields process records" --> H
    H -- "Stored in marker" --> B
    D -- "Calls NT API to query CWD" --> G
    G -- "Returns basic info" --> I
    I -- "Links to CWD address" --> J
    J -- "Stored in marker" --> B
```

Sources: [src/platform/windows.rs:1-188]()

---

## ConPTY Integration and Job Objects

`herdr` utilizes the Windows Pseudo Console (ConPTY) for integrating terminal PTYs. The vendored `portable-pty` crate is employed, wrapping low-level API calls to `CreatePseudoConsole` and associated I/O pipes.

### PTY Backend and Command Spawning with Local Patches

Windows PTYs are managed through `portable-pty`'s command builder (`CommandBuilder`), which sets up processes such as `cmd.exe` or `powershell.exe` [vendor/portable-pty/src/cmdbuilder.rs:1-203](). `herdr` maintains four explicit patches against the vendored `portable-pty` dependency (`vendor/portable-pty.patches.md`):

1. **Control ConPTY Loading (`0001`):** Prevents loading bare `conpty.dll` from `PATH`. Herdr verifies exact DLL and x64/ARM64 host hashes of the bundled `conpty/` runtime, rejects reparse points, and loads the DLL by absolute path with search restricted to that directory and `System32` [vendor/portable-pty.patches.md:7-43]().
2. **Expose Windows Raw Command Tails (`0002`):** Allows launching `cmd.exe /d /c` with user-authored command tails parsed as raw shell text without quote-escaping interference [vendor/portable-pty.patches.md:54-87]().
3. **Reject Malformed Windows Environments (`0003`):** Filters out malformed registry environment entries (such as `REG_MULTI_SZ` strings with embedded nulls) to prevent `CreateProcessW` failures with `ERROR_INVALID_PARAMETER` [vendor/portable-pty.patches.md:88-132]().
4. **Skip Directories When Resolving Windows Programs (`0004`):** Requires `is_file()` checks during `PATH` resolution so matching directory names (e.g., `C:\Windows\System32\PowerShell`) are skipped instead of causing `Access is denied` errors [vendor/portable-pty.patches.md:133-176]().

### Job Objects for Process Containment and Cleanup

To avoid orphaned child processes on server exit or crashes, `herdr` creates a **Job Object** with the `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` flag, ensuring all processes assigned to this Job are terminated if the job handle is closed [src/platform/windows.rs:1-188]().

- After spawning a child process, it is assigned to the Job using `AssignProcessToJobObject`.
- This containment guarantees cleanup of pane processes even if the server itself terminates abruptly.

### IPC Transport: Named Pipes

Windows lacks native Unix domain sockets. As an alternative, `herdr` employs **Windows Named Pipes** via the `interprocess` crate for all local client-server JSON-RPC message passing and socket API operations [src/platform/windows.rs:28-73](). The server binds a `PrivateLocalListener` using custom security descriptors [src/platform/windows.rs:37-56](), and clients connect via `connect_local_stream_with_timeout` [src/platform/windows.rs:167-179]().

| Component              | Windows Implementation                                 |
|------------------------|--------------------------------------------------------|
| **PTY Backend**        | ConPTY (`CreatePseudoConsole`) via vendored `portable-pty` with local patches |
| **Process Spawning**   | `CommandBuilder` invoking `cmd.exe` or `powershell.exe` |
| **IPC Transport**      | Windows Named Pipes (`DuplexPipeStream`) via `interprocess` [src/platform/windows.rs:153-165]() |
| **Process Containment**| Win32 Job Objects (`JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`) |

**Title: Windows Named Pipe IPC Flow**

```mermaid
graph LR
    subgraph "Code Entity Space"
        A["PrivateLocalListener"]
        B["DuplexPipeStream"]
        C["connect_local_stream_with_timeout"]
        D["LocalStream::NamedPipe"]
    end

    subgraph "Windows API / OS"
        E["CreateNamedPipeW"]
        F["WaitNamedPipeW"]
    end

    A -- "Binds via PipeListenerOptions" --> E
    C -- "Connects via wait mode" --> F
    F -- "Returns handle" --> B
    B -- "Wraps into" --> D
```

Sources: [src/platform/windows.rs:28-73](), [src/platform/windows.rs:152-179](), [vendor/portable-pty.patches.md:7-176](), [vendor/portable-pty/src/cmdbuilder.rs:1-203]()

---

## Input and IME Handling

Windows input architecture differs substantially from Unix, especially in its treatment of keyboard input and Input Method Editors (IMEs).

### IME Toggling and Hangul Support

For CJK users, `herdr` toggles IME state through default IME window handles (`ImmGetDefaultIMEWnd`) and simulates keystrokes with `SendInput` to switch Korean Hangul input to English mode during prefix command invocations, preventing unintended input modes during command entry [src/platform/windows.rs:1-188]().

### Input Handling Pipeline

`herdr` encapsulates Windows input APIs and event injection through specific Win32 structures:

- Raw user key input is parsed and dispatched through the client/server input pipeline.
- IME default window handles and input states are queried and toggled.
- Synthetic input events use `INPUT_KEYBOARD` and `KEYBDINPUT` structures via `SendInput`.

**Title: Windows Input Processing Pipeline**

```mermaid
graph LR
    subgraph "Natural Language Space"
        K["UserPressesKey"]
        I["IMECompositionWindowState"]
    end

    subgraph "Code Entity Space"
        A["WindowsPlatformInputLayer"]
        C["SendInput"]
        D["ImmGetDefaultIMEWnd"]
        E["INPUT_KEYBOARD"]
        F["KEYBDINPUT"]
    end

    K -- "Raw Input Events" --> A
    A -- "Invoke" --> C
    C -- "Uses" --> E
    E -- "Contains" --> F

    I -- "Query IME Window" --> D
    D -- "Toggle IME State" --> C
```

Sources: [src/platform/windows.rs:1-188]()

---

## Windows Status and Architecture Limitations

This section summarizes important Windows-specific considerations and limitations when compared to Unix platforms:

- **No Live Handoff:** Windows does not support Unix domain socket descriptor passing (`SCM_RIGHTS`). Therefore, `herdr` lacks zero-downtime server handoff capabilities on Windows [src/platform/mod.rs:100-105]().
- **Host Cursor Rendering:** ConPTY for Windows incurs multiple cursor repaint states causing flickering. Herdr defaults to stabilizing cursor display behavior via terminal configuration policies on Windows.
- **Filesystem Path Handling:** Internal APIs apply extended-length `\\?\` prefixing to Windows paths to bypass the legacy `MAX_PATH` limitation.
- **SSH Configuration and Remote Access:** Remote endpoints use Windows OpenSSH clients with configuration read from typical Windows user paths (`%USERPROFILE%\.ssh\config`) [src/platform/fallback.rs:50-58]().

Sources: [src/platform/mod.rs:100-105](), [src/platform/fallback.rs:50-58]()

---

# Summary

This page covered how `herdr` adapts Windows platform specifics for terminal emulation and PTY runtime support:

- Process discovery and caching use Win32 toolhelp snapshots and process block queries.
- ConPTY integration is achieved through vendored `portable-pty` governed by strict local security and command-tail patches.
- Windows Named Pipes provide IPC transport in lieu of Unix domain sockets.
- Input handling includes Win32 IME toggling and input injection for language mode switching.
- Platform constraints such as the lack of live descriptor passing shape the Windows server architecture.

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/configuration.mdx](docs/next/website/src/content/docs/configuration.mdx)
- [docs/next/website/src/content/docs/ja/configuration.mdx](docs/next/website/src/content/docs/ja/configuration.mdx)
- [docs/next/website/src/content/docs/zh-cn/configuration.mdx](docs/next/website/src/content/docs/zh-cn/configuration.mdx)
- [docs/next/website/src/data/config-reference.json](docs/next/website/src/data/config-reference.json)
- [src/config/io.rs](src/config/io.rs)
- [src/config/theme.rs](src/config/theme.rs)
- [src/ui/sidebar.rs](src/ui/sidebar.rs)

</details>



This page serves as a high-level parent guide to Herdr's configuration system, detailing `config.toml` sections, path resolution, hot-reload mechanics, and the underlying schema references [docs/next/website/src/content/docs/configuration.mdx:6-8](). Herdr functions out-of-the-box without any configuration file, but allows deep customization of shortcuts, themes, worktrees, terminal defaults, and remote connection behaviors [docs/next/website/src/content/docs/configuration.mdx:6]().

---

## Configuration Locations and Loading

Herdr resolves the configuration file path based on standard platform conventions [docs/next/website/src/content/docs/configuration.mdx:15-17](). The path resolution logic is implemented in `config_path()` within `[src/config/io.rs:195-200]()`, supporting the `HERDR_CONFIG_PATH` environment variable override `[src/config/io.rs:196-198]()`. 

When the application boots, `Config::load()` reads the optional config file, normalizes UTF-8 byte-order marks (`normalize_utf8_bom`), validates top-level sections against known keys (`KNOWN_TOP_LEVEL_CONFIG_KEYS`), collects diagnostics, and constructs the primary `Config` model `[src/config/io.rs:7-20]`, `[src/config/io.rs:103-120]`, `[src/config/io.rs:130-181]()`.

Config Loading Pipeline:
```mermaid
graph TD
    FS["FileSystem"]
    TOML["config.toml"]
    ConfigIO["src/config/io.rs:130-181"]
    Loader["read_optional_config"]
    Model["Config"]
    AppState["app::state::AppState"]

    FS --> TOML
    TOML --> ConfigIO
    ConfigIO --> Loader
    Loader --> Model
    Model --> AppState
```
Sources: [docs/next/website/src/content/docs/configuration.mdx:15-17](), [src/config/io.rs:7-20](), [src/config/io.rs:103-120](), [src/config/io.rs:130-181](), [src/config/io.rs:195-200]()

---

## Hot-Reloading and State Partitioning

Running servers can hot-reload configuration changes on-the-fly without restarting active terminal PTY sessions by executing `herdr server reload-config` or triggering the action from the global UI menu `[docs/next/website/src/content/docs/configuration.mdx:41-49]()`. 

Settings are partitioned between client-local presentation properties and server-side execution attributes:
- **Client-Local Settings:** Themes, sidebar layouts, copy behavior, and local keybindings [docs/next/website/src/content/docs/configuration.mdx:53]().
- **Server-Side Settings:** Pane defaults, git worktree roots, integration rules, and custom command keybindings [docs/next/website/src/content/docs/configuration.mdx:53]().

Config Reload Workflow:
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ReloadCmd["herdr server reload-config"]
    end

    subgraph "CodeEntitySpace"
        ReloadFn["server::reload_config"]
        ClientConfig["ClientLocalState"]
        ServerConfig["Config::load"]
    end

    ReloadCmd --> ReloadFn
    ReloadFn --> ClientConfig
    ReloadFn --> ServerConfig
```
Sources: [docs/next/website/src/content/docs/configuration.mdx:41-54](), [src/config/io.rs:130-181]()

---

## Configuration File Sections Overview

Herdr's configuration is structured into distinct top-level TOML sections, validated against `KNOWN_TOP_LEVEL_CONFIG_KEYS` [src/config/io.rs:7-20]():

### `[keys]` — Keybindings
Configures prefix keys, direct shortcuts, navigation mode bindings, indexed bindings, and custom shell/pane/popup commands [docs/next/website/src/content/docs/configuration.mdx:121-143]().
> For syntax rules, action contexts, conflict detection, and custom commands, see [Keybindings Configuration](#10.1).

Sources: [docs/next/website/src/content/docs/configuration.mdx:121-143](), [src/config/io.rs:10]()

### `[theme]` — UI Appearance and Themes
Controls color tokens and automatic theme switching via `ThemeConfig` and `CustomThemeColors` in `[src/config/theme.rs:59-126]()`. Built-in themes include `catppuccin`, `tokyo-night`, `nord`, `gruvbox`, and others enumerated in `THEME_NAMES` `[src/config/theme.rs:4-23]()`.

Sources: [src/config/theme.rs:4-126](), [src/config/io.rs:16]()

### `[worktrees]` — Git Worktree Integration
Defines check-out root directories for Git worktrees created from the sidebar and managed under `WorktreeSpace` groupings `[docs/next/website/src/content/docs/configuration.mdx:98-109]()`.
> For worktree creation/removal APIs, status caching, and git discovery mechanics, see [Git Worktree Integration](#10.2).

Sources: [docs/next/website/src/content/docs/configuration.mdx:98-112](), [src/config/io.rs:19]()

---

## Technical Configuration Schema Reference

Herdr maintains a structured JSON schema (`config-reference.json`) documenting all config keys, default values, and types `[docs/next/website/src/data/config-reference.json:1-25]()`.

The relationship between natural language configuration parameters and their underlying Rust code models is mapped below:

Natural Language to Code Entity Mapping:
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        keys_prefix["keys.prefix"]
        theme_name["theme.name"]
        update_channel["update.channel"]
        terminal_shell["terminal.default_shell"]
        server_cols["server.headless_cols"]
    end

    subgraph "CodeEntitySpace"
        Config["struct Config"]
        KeysConfig["struct KeysConfig"]
        ThemeConfig["struct ThemeConfig"]
        UpdateConfig["struct UpdateConfig"]
        TerminalConfig["struct TerminalConfig"]
        ServerConfig["struct ServerConfig"]
    end

    keys_prefix --> KeysConfig
    theme_name --> ThemeConfig
    update_channel --> UpdateConfig
    terminal_shell --> TerminalConfig
    server_cols --> ServerConfig
    KeysConfig --> Config
    ThemeConfig --> Config
    UpdateConfig --> Config
    TerminalConfig --> Config
    ServerConfig --> Config
```
Sources: [src/config/io.rs:7-20](), [src/config/theme.rs:59-72](), [docs/next/website/src/data/config-reference.json:1-25]()

---

## Summary of Sections

| Section | Purpose | Code Entity / Reference |
| --- | --- | --- |
| `[keys]` | User interaction and shortcut configuration | `KeysConfig` [docs/next/website/src/content/docs/configuration.mdx:121]() |
| `[theme]` | UI colors, themes, and auto-switching | `ThemeConfig` [src/config/theme.rs:59-72]() |
| `[terminal]` | Shell and terminal startup behaviors | `TerminalConfig` [docs/next/website/src/content/docs/configuration.mdx:67-95]() |
| `[session]` | Session persistence and agent resume behavior | `SessionConfig` [src/config/io.rs:14]() |
| `[update]` | Self-update system channel and checking options | `UpdateConfig` [src/config/io.rs:18]() |
| `[worktrees]` | Git worktree directories and sidebar integration | `WorktreeConfig` [docs/next/website/src/content/docs/configuration.mdx:98-103]() |
| `[remote]` | SSH config management for remote attach | `RemoteConfig` [docs/next/website/src/content/docs/configuration.mdx:113-123]() |
| `[server]` | Headless terminal sizing and elevation settings | `ServerConfig` [docs/next/website/src/content/docs/configuration.mdx:55-64]() |
| `[ui]` | User interface layout tokens | `UiConfig` [src/config/io.rs:17]() |

Sources: [src/config/io.rs:7-20](), [src/config/theme.rs:59-72](), [docs/next/website/src/content/docs/configuration.mdx:55-123]()

---

# Section 10 Child Pages

- [Keybindings Configuration](#10.1) — Detailed guide on `BindingConfig` syntax, action contexts, indexed bindings, conflict detection, custom commands, and unsafe binding rules.
- [Git Worktree Integration](#10.2) — Overview of `WorktreeSpace` grouping, worktree creation/removal APIs, git discovery, status caching, and deferred worktree execution.

---

# Page: Keybindings Configuration

# Keybindings Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/ja/keyboard.mdx](docs/next/website/src/content/docs/ja/keyboard.mdx)
- [docs/next/website/src/content/docs/keyboard.mdx](docs/next/website/src/content/docs/keyboard.mdx)
- [docs/next/website/src/content/docs/zh-cn/keyboard.mdx](docs/next/website/src/content/docs/zh-cn/keyboard.mdx)
- [src/app/mod.rs](src/app/mod.rs)
- [src/app/state.rs](src/app/state.rs)
- [src/client/shell/tests/popup_focus_projection.rs](src/client/shell/tests/popup_focus_projection.rs)
- [src/config.rs](src/config.rs)
- [src/config/keybinds.rs](src/config/keybinds.rs)
- [src/config/model.rs](src/config/model.rs)
- [src/main.rs](src/main.rs)
- [src/ui.rs](src/ui.rs)

</details>



## Purpose and Scope

This page covers the technical implementation of Herdr's keybindings system. It details how keybindings are defined via `BindingConfig` syntax, categorized into execution contexts (`ActionContext`), parsed into indexed ranges, validated for safety and conflicts, and dispatched to custom shell, pane, or popup commands.

Sources: [src/config/keybinds.rs:16-24](), [src/config.rs:19-23]()

---

## BindingConfig Syntax

Keybindings are configured within `config.toml` under the `[keys]` section and parsed into the `BindingConfig` enum, which supports two schema variants:

- **`BindingConfig::One(String)`**: A single key combination string (e.g., `key = "ctrl+b"`).
- **`BindingConfig::Many(Vec<String>)`**: Multiple alternative key combinations for a single action (e.g., `key = ["ctrl+b", "f1"]`).

Defined in [src/config/keybinds.rs:45-50](), `BindingConfig` unifies single-string and array configurations. The key strings represent chords consisting of a keycode and optional modifiers, parsed into `KeyCombo` tuples of `(KeyCode, KeyModifiers)` [src/config/keybinds.rs:11-11](). Supported modifiers include `ctrl`, `shift`, `alt`, and `cmd` (represented as `super` on macOS). Named punctuation keys such as `minus`, `comma`, `ampersand`, `plus`, and `backtick` are also supported as keycodes [src/main.rs:138-141]().

Bindings can be either direct (without prefix) or require the prefix key, like the default `ctrl+b`. Prefix mode allows reserved keys to coexist without interference with underlying shells or editors.

### Parsing Notes

- `BindingConfig::values` and `into_values` provide views into the key strings [src/config/keybinds.rs:67-79]().
- The `indexed_labels` helper extracts bindings that define indexed entities (e.g., digits 1..9) for indexing actions like tab switching [src/config/keybinds.rs:85-108]().

Sources: [src/config/keybinds.rs:11-79](), [src/main.rs:138-141]()

---

## ActionContext and Dispatch

Herdr categorizes key resolution into distinct input modes via `AppState` and input handlers, separating actions into main interaction paradigms:

- **Direct**: Shortcuts executed immediately in `Mode::Terminal` without requiring the prefix.
- **Prefix**: Shortcuts triggered after pressing the global prefix key (default `ctrl+b`), placing the UI in a prefix mode.
- **Navigate**: Local shortcuts active while the UI is in `Mode::Navigate`, typically focusing the sidebar or session navigator.

The `BindingTrigger` enum distinguishes trigger types as either `Direct(KeyCombo)` or `Prefix(KeyCombo)` [src/config/keybinds.rs:161-180](). Resolved bindings hold triggers and display labels for diagnostic and runtime usage [src/config/keybinds.rs:182-186]().

### Dispatching Behavior Overview

- Raw terminal key events are first checked against modal popup handlers and paste shortcuts [src/main.rs:1-66]().
- In `Mode::Terminal`, direct bindings or default pass-through to the PTY occur [src/config/keybinds.rs:161-180]().
- In `Mode::Prefix`, the key after the prefix is looked up in prefix bindings [src/config/keybinds.rs:161-180]().
- In `Mode::Navigate`, keys trigger navigation actions or exit navigate mode [src/config/keybinds.rs:161-180]().
- Custom commands may intercept any matching binding in prefix or navigate mode [src/config/keybinds.rs:121-138]().

Sources: [src/app/state.rs:1-50](), [src/config/keybinds.rs:161-180]()

---

## Indexed Bindings (1–9)

Some keybindings relate to indexed entities such as tabs, workspaces, or agents with bindings like `switch_tab = "prefix+1..9"`. In these cases, the binding string accepts a range of digits using the TOML range syntax or multiple explicit bindings. The system parses these into sets of indexed labels that map to indexed UI elements.

The method `BindingConfig::indexed_labels` inspects each binding string, detects ranges or digits from `1` through `9`, and generates matching index labels. It supports both single and ranged bindings, facilitating generation of bindings for indexed navigation actions [src/config/keybinds.rs:85-108]().

Sources: [src/config/keybinds.rs:85-108](), [src/main.rs:170-172]()

---

## Conflict Detection and Unsafe Binding Rules

Herdr evaluates keybinding configurations for potential collisions or unsafe definitions:

1. **Unsafe Binding Rules**: Plain printable direct keys are restricted because they interfere with normal terminal typing and shell data input. Modifier-only keys or ambiguous chords are filtered out to prevent breaking the terminal experience [docs/next/website/src/content/docs/keyboard.mdx:73-89](). For example, direct binding of letters without modifiers is disallowed, and prefix bindings are encouraged for most operations.

2. **Diagnostic Summary**: The configuration validator checks for malformed key combinations and reports keybinding errors via `is_keybinding_config_diagnostic`. This functionality allows detecting conflicting or invalid keybindings during config validation [src/config.rs:58-64]().

Overall, keybinding diagnostics are collected alongside other config sections and surfaced as user-visible warnings or errors.

Sources: [src/config.rs:58-64](), [docs/next/website/src/content/docs/keyboard.mdx:73-89]()

---

## Custom Shell, Pane, and Popup Commands

Users can define arbitrary custom commands through multiple `[[keys.command]]` entries in their TOML config, mapped to the `CommandKeybindConfig` struct [src/config/keybinds.rs:121-137]().

### CommandKeybindConfig Fields

- `key` (`BindingConfig`): Defines shortcut chords for the custom command, supporting prefix or direct bindings [src/config/keybinds.rs:125-125]().
- `command` (`String`): Shell command line string to execute [src/config/keybinds.rs:127-127]().
- `action_type` (`CommandKeybindType` enum): Execution context of the command [src/config/keybinds.rs:130-130]().
- `description` (`Option<String>`): User-defined label for help or UI display [src/config/keybinds.rs:132-132]().
- `width` / `height` (`Option<PopupSize>`): Optional size parameters for popup type commands [src/config/keybinds.rs:134-136]().

### Command Types (`CommandKeybindType`)

- **`Shell`**: Executes the command in the background shell environment without an interactive pane [src/config/keybinds.rs:113-115]().
- **`Pane`**: Spawns a new temporary terminal pane to run the command; pane closes when the command exits [src/config/keybinds.rs:116-116]().
- **`Popup`**: Opens a floating modal terminal window with defined size (`width`/`height`) running the command [src/config/keybinds.rs:117-117]().
- **`PluginAction`**: Invokes a registered plugin action handler, allowing runtime extensibility [src/config/keybinds.rs:118-118]().

Sources: [src/config/keybinds.rs:111-137]()

---

## Keybinding Resolution Architecture

The following diagrams illustrate how TOML configurations translate into runtime code entities and how incoming key events are routed through the application, bridging natural language spaces to code entity spaces.

### Key Event Dispatch Pipeline

Title: "Key Event Dispatch Pipeline"

```mermaid
graph TD
    "A[Raw TerminalKey]" --> "B{PopupPaneActive}"
    "B" -- "Yes" --> "C[handle_terminal_key]"
    "B" -- "No" --> "D{ModalPasteShortcut}"
    "D" -- "Yes" --> "E[PasteIntoTextInput]"
    "D" -- "No" --> "F{AppStateMode}"
    
    "F" -- "Terminal" --> "G[handle_terminal_key]"
    "G" --> "H{DirectNavAction}"
    "H" -- "Yes" --> "I[execute_tui_navigate_action]"
    "H" -- "No" --> "J{DirectCustomCommand}"
    "J" -- "Yes" --> "K[launch_custom_command]"
    "J" -- "No" --> "L{DirectIndexedAction}"
    "L" -- "Yes" --> "I"
    "L" -- "No" --> "M{IsPrefixKey}"
    "M" -- "Yes" --> "N[SetModePrefix]"
    "M" -- "No" --> "O[ForwardToPTY]"
    
    "F" -- "Prefix" --> "P[handle_prefix_key]"
    "P" --> "Q{PrefixBindingMatch}"
    "Q" -- "Action" --> "R[execute_prefix_key_action]"
    "Q" -- "Command" --> "K"
    "Q" -- "None" --> "U[ExitPrefixMode]"
    
    "F" -- "Navigate" --> "V[handle_navigate_key]"
    "V" -- "W{WorkspaceScroll}"
    "W" -- "Yes" --> "WS[move_selected_workspace_by_visible_delta]"
    "W" -- "No" --> "Y{NavigateAction}"
    "Y" -- "Yes" --> "X[execute_tui_navigate_action]"
    "Y" -- "No" --> "Z{CustomCommand}"
    "Z" -- "Yes" --> "K"
    "Y" -- "No" --> "BB[ExitNavigateMode]"

    "F" -- "OtherModes" --> "CC[handle_modal_key]"
```

Sources: [src/app/mod.rs:51-64](), [src/config/keybinds.rs:161-180](), [src/config/keybinds.rs:200-220]()

---

### Configuration to Execution Mapping

Title: "Configuration to Execution Code Mapping"

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        "T1[keys.new_tab = 'prefix+c']"
        "T2[keys.focus_pane_left = 'prefix+h']"
        "T3[keys.navigate_workspace_down = 'j']"
        "T4[[keys.command] key = 'prefix+alt+g', type = 'popup']"
    end

    subgraph ConfigEntitySpace["Code Entity Space - Config"]
        "C1[BindingConfig::One]"
        "C2[BindingConfig::One]"
        "C3[BindingConfig::One]"
        "C4[CommandKeybindConfig]"
        
        "RB1[ResolvedBinding]"
        "RB2[ResolvedBinding]"
        "RB3[ResolvedBinding]"
        "RB4[ResolvedBinding]"
    end

    subgraph AppLogicSpace["Code Entity Space - App Logic"]
        "A1[LiveKeybindConfig::matches_prefix]"
        "A2[ActionKeybinds::from_labels]"
        "A3[App::handle_prefix_key]"
        "A4[App::launch_custom_command]"
    end

    "T1" --> "C1"
    "T2" --> "C2"
    "T3" --> "C3"
    "T4" --> "C4"

    "C1" --> "RB1"
    "C2" --> "RB2"
    "C3" --> "RB3"
    "C4" --> "RB4"

    "RB1" --> "A3"
    "RB2" --> "A3"
    "RB3" --> "A1"
    "RB4" --> "A4"
```

Sources: [src/config/keybinds.rs:16-108](), [src/config/keybinds.rs:121-137]()

---

## Summary

Herdr's keybindings configuration is a flexible, extensible system designed for seamless terminal multiplexing:

- It supports single or multiple alternative bindings per action [src/config/keybinds.rs:45-50]().
- Prefix key mode prevents conflicts with terminal shell input [src/config/keybinds.rs:161-180]().
- Indexed bindings enable efficient navigation of set entities [src/config/keybinds.rs:85-108]().
- Unsafe bindings rules ensure safe chord selections [docs/next/website/src/content/docs/keyboard.mdx:73-89]().
- Custom commands provide rich extension points with shell, pane, popup, or plugin actions [src/config/keybinds.rs:111-137]().
- Diagnostics and conflict detection prevent misconfiguration [src/config.rs:58-64]().
- The dispatch pipeline cleanly routes inputs based on app mode and context [src/app/mod.rs:51-64]().

Sources: [src/config/keybinds.rs:11-137](), [src/config.rs:58-64](), [src/app/mod.rs:51-64](), [docs/next/website/src/content/docs/keyboard.mdx:73-89]()

---

# Page: Git Worktree Integration

# Git Worktree Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/api/worktrees.rs](src/app/api/worktrees.rs)
- [src/app/api/worktrees/deferred.rs](src/app/api/worktrees/deferred.rs)
- [src/app/git_refresh.rs](src/app/git_refresh.rs)
- [src/app/worktrees.rs](src/app/worktrees.rs)
- [src/workspace/git/config.rs](src/workspace/git/config.rs)
- [src/workspace/git/config_tests.rs](src/workspace/git/config_tests.rs)
- [src/workspace/git/discovery.rs](src/workspace/git/discovery.rs)
- [src/workspace/git/mod.rs](src/workspace/git/mod.rs)
- [src/workspace/git/status.rs](src/workspace/git/status.rs)
- [src/workspace/git/test_support.rs](src/workspace/git/test_support.rs)
- [src/worktree.rs](src/worktree.rs)

</details>



## Purpose and Scope

This page documents the internal architecture and implementation of Git worktree integration in `herdr`. Herdr treats worktrees as a foundational abstraction for managing concurrent development contexts across multiple workspaces rather than switching branches in a single directory. The scope covers `WorktreeSpace` grouping, worktree creation and removal lifecycle management, repository discovery and fingerprint-based status caching via `git_status_snapshot_for_cwd_with_demand` [src/workspace/git/status.rs:100-205](), and asynchronous deferred execution models for worktree API requests [src/app/api/worktrees/deferred.rs:15-37]().

---

## WorktreeSpace and Grouping

### Concept

Herdr groups workspaces belonging to the same Git repository under a **WorktreeSpace** abstraction. This allows the sidebar and session navigator to organize workspaces hierarchically under repository-level headings, distinguishing between the main checkout and linked worktrees.

### Git Repository Identification

Herdr identifies Git repositories from a pane's current working directory (CWD) using `git_worktree_info` [src/workspace/git/discovery.rs:45-59](), which extracts:
- `repo_root`: The absolute path of the working tree root.
- `git_dir`: The metadata directory for the specific checkout.
- `git_common_dir`: The shared repository metadata directory (`.git` or `.bare`) common across linked worktrees.

- **Main checkout:** `git_dir == git_common_dir`.
- **Linked worktree:** `git_dir` points to a worktree-specific directory distinct from `git_common_dir` [src/workspace/git/discovery.rs:49-49]().

### Unique Identification via GitSpaceMetadata

The `GitSpaceMetadata` struct [src/workspace/git/discovery.rs:7-13]() encapsulates unique metadata for repository grouping:

| Field | Description | Code Reference |
| --- | --- | --- |
| `key` | Canonicalized path of `git_common_dir` acting as the unique repository group key | [src/workspace/git/discovery.rs:75-77]() |
| `checkout_path` / `checkout_key` | Canonicalized path of the active worktree checkout root | [src/workspace/git/discovery.rs:78-80]() |
| `repo_name` | Repository folder basename used for display and default paths | [src/workspace/git/discovery.rs:90-94]() |
| `repo_root` | Absolute path to the repository root directory | [src/workspace/git/discovery.rs:11-11]() |
| `is_linked_worktree` | Flag indicating whether the checkout is a linked worktree | [src/workspace/git/discovery.rs:12-12]() |

### Diagram: Git Discovery Pipeline

Title: Git Discovery and Workspace Grouping Pipeline

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CWD["PaneCWD"]
    end

    subgraph "CodeEntitySpace"
        GWI["git_worktree_info"]
        CBEP["canonicalize_best_effort_path"]
        GSM["git_space_metadata_from_info"]
        GSMETA["GitSpaceMetadata"]
    end

    subgraph "UILayer"
        SIDEBAR["SidebarSpaces"]
    end

    CWD -->|"inspects"| GWI
    GWI -->|"returns info"| CBEP
    CBEP -->|"normalizes paths"| GSM
    GSM -->|"produces"| GSMETA
    GSMETA -->|"groups workspaces"| SIDEBAR
```

Sources:
- [src/workspace/git/discovery.rs:7-102]()

---

## Git Status Caching

To prevent blocking the main event loop during frequent status polls (such as branch name resolution and ahead/behind calculations), Herdr implements a fingerprint-based caching mechanism.

### Fingerprinting

The `GitStatusFingerprint` struct [src/workspace/git/status.rs:41-46]() captures structural and HEAD identity changes:
- **HEAD Identity:** `GitHeadIdentity::Branch` (with full ref, short name, and optional OID) or `GitHeadIdentity::Detached` [src/workspace/git/status.rs:65-74]().
- **Upstream Identity:** `GitUpstreamIdentity` tracking remote name, merge ref, and OID [src/workspace/git/status.rs:76-82]().
- **Repository Context:** File dependency stamps (`FileDep`) monitoring `.git/HEAD`, `commondir`, `config`, and worktree config states [src/workspace/git/status.rs:47-62]().

### Cache Validation and Snapshot Retrieval

`git_status_snapshot_for_cwd_with_demand` [src/workspace/git/status.rs:100-205]() validates existing cache entries against current file stamps. If valid, cached snapshots are returned immediately; otherwise, status values are re-evaluated.

### Background Status Refresh

The `App` delegates asynchronous updates to background threads via `start_git_status_refresh_if_due` [src/app/git_refresh.rs:109-157](). Completed work is dispatched back to the main loop via `AppEvent::GitStatusRefreshed`.

Sources:
- [src/workspace/git/status.rs:41-205]()
- [src/app/git_refresh.rs:109-157]()

---

## Sidebar Interaction and Worktree Lifecycle

### Creation Workflow

- **Branch Slug Generation:** Unnamed worktree creations generate slugs via `generated_branch_slug` [src/worktree.rs:21-32]().
- **Path Resolution:** Default paths are computed under the configured `worktree_directory` using `default_checkout_path` [src/worktree.rs:171-173]().

### Removal Workflow

- **Workspace Cleanup:** Removing a linked worktree calls `close_removed_linked_worktree_workspace` [src/app/worktrees.rs:10-37]() to close the associated workspace and restore focus to the parent repository.
- **Terminal Shutdown Policy:** On Windows or forced removals, `should_shutdown_workspace_terminal_runtimes_for_worktree_remove` [src/app/worktrees.rs:4-8]() determines if active PTY processes lock checkout directories. `shutdown_workspace_terminal_runtimes_for_worktree_remove` [src/app/worktrees.rs:39-64]() forcibly terminates runtime actors.
- **Dirty Check Enforcement:** Before deletion, `checkout_has_dirty_files` [src/worktree.rs:215-220]() inspects modified or untracked files, requiring explicit force parameters if dirty.

Sources:
- [src/worktree.rs:21-32]()
- [src/worktree.rs:171-173]()
- [src/worktree.rs:215-220]()
- [src/app/worktrees.rs:4-64]()

---

## Deferred Worktree API Model

Git operations are executed asynchronously through a deferred API request pipeline to maintain TUI responsiveness.

### Request Routing and Execution

`handle_deferred_worktree_api_request` [src/app/api/worktrees/deferred.rs:15-37]() intercepts `WorktreeCreate`, `WorktreeRemove`, `WorktreeList`, and `WorktreeOpen` methods. Creation requests register against `pending_api_worktree_creates` [src/app/api/worktrees/deferred.rs:165-166]() and spawn background tasks running `git worktree add`.

### Diagram: Deferred API Execution Model

Title: Deferred Worktree API Request Lifecycle

```mermaid
sequenceDiagram
    participant Client as "JSON-RPC Client"
    participant App as "handle_deferred_worktree_api_request"
    participant Worker as "Background Thread"
    participant Git as "Git Binary"

    Client->>App: "Method::WorktreeCreate(params)"
    App->>App: "pending_api_worktree_creates.insert"
    App->>Worker: "spawn_named(herdr-worktree-add)"
    App-->>Client: "Queued Response"

    Worker->>Git: "git worktree add"
    Git-->>Worker: "Command Output"
    Worker->>App: "AppEvent::WorktreeAddResult"

    App->>App: "finish_worktree_open"
    App->>Client: "EventEnvelope / ResponseResult"
```

Sources:
- [src/app/api/worktrees/deferred.rs:15-176]()
- [src/app/api/worktrees.rs:69-165]()

---

## Key Implementation Entities

| Class / Function | File Path | Role / Description |
| --- | --- | --- |
| `GitSpaceMetadata` | `src/workspace/git/discovery.rs` | Represents a unique Git repository group [src/workspace/git/discovery.rs:7-13]() |
| `git_worktree_info` | `src/workspace/git/discovery.rs` | Detects repository root and common directories [src/workspace/git/discovery.rs:45-59]() |
| `GitStatusFingerprint` | `src/workspace/git/status.rs` | Encapsulates repo state for status caching [src/workspace/git/status.rs:41-46]() |
| `git_status_snapshot_for_cwd_with_demand` | `src/workspace/git/status.rs` | Fetches cached or recomputed Git workspace status [src/workspace/git/status.rs:100-205]() |
| `should_shutdown_workspace_terminal_runtimes_for_worktree_remove` | `src/app/worktrees.rs` | Evaluates if PTY runtimes must terminate before deletion [src/app/worktrees.rs:4-8]() |
| `shutdown_workspace_terminal_runtimes_for_worktree_remove` | `src/app/worktrees.rs` | Shuts down terminal runtimes attached to workspaces [src/app/worktrees.rs:39-64]() |
| `App::finish_worktree_open` | `src/app/api/worktrees.rs` | Opens or creates a workspace from a worktree entry [src/app/api/worktrees.rs:69-165]() |
| `handle_deferred_worktree_api_request` | `src/app/api/worktrees/deferred.rs` | Routes and executes asynchronous worktree API requests [src/app/api/worktrees/deferred.rs:15-37]() |

Sources:
- [src/workspace/git/discovery.rs:7-13]()
- [src/workspace/git/discovery.rs:45-59]()
- [src/workspace/git/status.rs:41-46]()
- [src/workspace/git/status.rs:100-205]()
- [src/app/worktrees.rs:4-64]()
- [src/app/api/worktrees.rs:69-165]()
- [src/app/api/worktrees/deferred.rs:15-37]()

---

# Page: Self-Update System

# Self-Upating System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/website/src/content/docs/install.mdx](docs/next/website/src/content/docs/install.mdx)
- [docs/next/website/src/content/docs/ja/install.mdx](docs/next/website/src/content/docs/ja/install.mdx)
- [docs/next/website/src/content/docs/ja/windows-beta.mdx](docs/next/website/src/content/docs/ja/windows-beta.mdx)
- [docs/next/website/src/content/docs/windows-beta.mdx](docs/next/website/src/content/docs/windows-beta.mdx)
- [docs/next/website/src/content/docs/zh-cn/install.mdx](docs/next/website/src/content/docs/zh-cn/install.mdx)
- [docs/next/website/src/content/docs/zh-cn/windows-beta.mdx](docs/next/website/src/content/docs/zh-cn/windows-beta.mdx)
- [src/config/write.rs](src/config/write.rs)
- [src/update.rs](src/update.rs)

</details>



The self-update system for `herdr` provides a mechanism for discovering, verifying, and installing new versions of the application. It manages multiple release channels, performs platform and package manager detection, and supports experimental live server handoff to update running server processes without terminating active PTY sessions.

This is a parent page providing a high-level overview. For deep technical details, see the child pages:
- [Update Pipeline and Channels](#11.1)
- [Installers and Packaging](#11.2)

---

## Update Manifests and Channels

`herdr` checks hosted JSON manifests on `herdr.dev` to discover new releases [src/update.rs:3-5](). These manifests define version identifiers, release notes URLs, supported protocol versions, and platform-specific asset download locations with SHA-256 checksums [src/update.rs:124-171]().

- **Stable Channel:** Tracks production releases via `https://herdr.dev/latest.json` [src/update.rs:25]().
- **Preview Channel:** Tracks automated CI builds from the `master` branch via `https://herdr.dev/preview.json` [src/update.rs:26]().

Update checks are implemented in `src/update.rs`, invoking `curl` as a subprocess to fetch manifests without additional Rust HTTP dependencies [src/update.rs:6](). Deserialization uses `serde_json` to parse semver versions via `Version::parse` and `AssetRef` structs [src/update.rs:7](), [src/update.rs:64-171]().

```mermaid
graph TD
  subgraph "Code Entity Space: Update Discovery"
    Config["crate::config::Config::load()"] --> Channel["UpdateChannel::configured()"]
    Channel --> Fetch["curl fetch manifest URL"]
    Fetch --> Parse["AssetRef / serde_json deserialize\n[src/update.rs:131-171]()"]
    Parse --> Ver["Version::current() vs remote Version\n[src/update.rs:64-89]()"]
    Ver -- "Newer version" --> Notify["Notify UI / CLI"]
  end
```
Sources: [src/update.rs:3-7](), [src/update.rs:25-26](), [src/update.rs:64-171]()

For full implementation details, see [Update Pipeline and Channels](#11.1).

---

## Platform and Package Manager Detection

Before applying updates or recommending commands, `herdr` inspects the environment to determine how the binary was installed:

| Detection Signal | Package Manager | Update Strategy |
|------------------|-----------------|-----------------|
| Presence of Homebrew formula info | Homebrew | `brew update && brew upgrade herdr` [src/update.rs:29]() |
| `MISE_INSTALLS_DIR` environment variable | mise | `mise upgrade herdr` [src/update.rs:30]() |
| Executable path residing under `/nix/store` | Nix | Update via Nix tooling [src/update.rs:31]() |
| None of the above | Standalone / Direct | `herdr update` [src/update.rs:28]() |

By recognizing package-managed installations, `herdr` avoids clobbering external package manager files and guides the user to the correct upgrade path.

Sources: [src/update.rs:28-32]()

---

## Atomic Binary Replacement for Standalone Installs

For standalone installations managed directly by `herdr`, updates follow an atomic replacement workflow:

1. **Download & Verify:** The update process uses `curl` to fetch the binary asset and verifies its SHA-256 checksum against the manifest [src/update.rs:6](), [docs/next/website/src/content/docs/install.mdx:80-92]().
2. **Execution Permissions:** Unix-like systems mark the new binary executable [docs/next/website/src/content/docs/install.mdx:96]().
3. **Atomic Overwrite:**
   - On UNIX systems, the new binary is renamed atomically over the old executable. Running processes maintain open file descriptors to the old inode, ensuring uninterrupted execution [docs/next/website/src/content/docs/install.mdx:142]().
   - On Windows, overwriting active `.exe` files is prevented by the OS. Standalone Windows updates use zipped packages containing `herdr.exe` and its app-local ConPTY runtime, managing staged directory activations under `%USERPROFILE%\.herdr\packages\standalone\releases` [docs/next/website/src/content/docs/install.mdx:100-103](), [docs/next/website/src/content/docs/windows-beta.mdx:24]().

For detailed mechanics, see [Update Pipeline and Channels](#11.1) and [Installers and Packaging](#11.2).

Sources: [src/update.rs:6](), [docs/next/website/src/content/docs/install.mdx:80-103](), [docs/next/website/src/content/docs/windows-beta.mdx:24]()

---

## Live Server Handoff (Experimental)

To minimize disruption during updates, `herdr` includes experimental support for live server handoff (`herdr update --handoff`) [docs/next/website/src/content/docs/install.mdx:147]():

- **Compatibility Validation:** Prior to handoff, `autodetect::validate_running_server_compatibility` checks protocol version parity between the running server and the incoming binary [src/server/autodetect.rs:145-171]().
- **IPC Coordination:** Uses local domain sockets or named pipes to coordinate shutdown and state transfer [src/update.rs:22-23]().
- **Descriptor Passing:** On supported UNIX platforms, active PTY socket file descriptors are transferred across processes using control messages (`SCM_RIGHTS`) [src/update.rs:22-43]().

```mermaid
graph TD
  subgraph "Code Entity Space: Handoff & Compatibility"
    CLI["herdr update --handoff\n[docs/install.mdx:147]()"] --> Compat["autodetect::validate_running_server_compatibility\n[src/server/autodetect.rs:145-171]()"]
    Compat --> Proto["protocol::PROTOCOL_VERSION check"]
    Proto -- "Compatible" --> Socket["Local Socket / Named Pipe IPC\n[src/update.rs:22-23]()"]
    Socket --> FD["SCM_RIGHTS PTY File Descriptor Handoff"]
    FD --> Rehydrate["State Rehydration & Re-attachment"]
  end
```
Sources: [src/update.rs:22-43](), [src/server/autodetect.rs:145-171](), [docs/next/website/src/content/docs/install.mdx:147]()

For further details, consult [Update Pipeline and Channels](#11.1).

---

## Installers and Packaging

Distribution spans multiple platforms and package managers:

- **Shell Installers:** `install.sh` (macOS/Linux) and PowerShell/CMD installers (`install.ps1`, `install.cmd`) automate downloading and configuring the `PATH` [docs/next/website/src/content/docs/install.mdx:10-27]().
- **Package Managers:** Native formulas and registries for Homebrew (`brew install herdr`) [docs/next/website/src/content/docs/install.mdx:33-36]() and mise (`mise use -g herdr`) [docs/next/website/src/content/docs/install.mdx:40-46]().
- **Nix Flakes:** Source builds and profile installations via `nix run` or `nix profile install` [docs/next/website/src/content/docs/install.mdx:50-75]().
- **Windows Packaging:** Zipped standalone distributions bundling app-local ConPTY runtimes with path alias management (`current` and `bin`) [docs/next/website/src/content/docs/install.mdx:100-103](), [docs/next/website/src/content/docs/windows-beta.mdx:24]().

For complete packaging specifications, see [Installers and Packaging](#11.2).

Sources: [docs/next/website/src/content/docs/install.mdx:10-103](), [docs/next/website/src/content/docs/windows-beta.mdx:24]()

---

## Child Pages

- [Update Pipeline and Channels](#11.1) — Manifest fetching, platform detection, checksum verification, atomic replacement, stable vs preview channels, and live server handoff.
- [Installers and Packaging](#11.2) — Distribution installer scripts, bundled detection manifests, Nix flakes, and Windows ConPTY packaging details.

---

# Page: Update Pipeline and Channels

# Update Pipeline and Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distribution/latest.json](distribution/latest.json)
- [distribution/preview.json](distribution/preview.json)
- [docs/next/website/src/content/docs/install.mdx](docs/next/website/src/content/docs/install.mdx)
- [docs/next/website/src/content/docs/ja/install.mdx](docs/next/website/src/content/docs/ja/install.mdx)
- [docs/next/website/src/content/docs/ja/windows-beta.mdx](docs/next/website/src/content/docs/ja/windows-beta.mdx)
- [docs/next/website/src/content/docs/windows-beta.mdx](docs/next/website/src/content/docs/windows-beta.mdx)
- [docs/next/website/src/content/docs/zh-cn/install.mdx](docs/next/website/src/content/docs/zh-cn/install.mdx)
- [docs/next/website/src/content/docs/zh-cn/windows-beta.mdx](docs/next/website/src/content/docs/zh-cn/windows-beta.mdx)
- [docs/preview/website/src/content/docs/install.mdx](docs/preview/website/src/content/docs/install.mdx)
- [docs/preview/website/src/content/docs/ja/install.mdx](docs/preview/website/src/content/docs/ja/install.mdx)
- [docs/preview/website/src/content/docs/ja/troubleshooting.mdx](docs/preview/website/src/content/docs/ja/troubleshooting.mdx)
- [docs/preview/website/src/content/docs/troubleshooting.mdx](docs/preview/website/src/content/docs/troubleshooting.mdx)
- [docs/preview/website/src/content/docs/zh-cn/install.mdx](docs/preview/website/src/content/docs/zh-cn/install.mdx)
- [docs/preview/website/src/content/docs/zh-cn/troubleshooting.mdx](docs/preview/website/src/content/docs/zh-cn/troubleshooting.mdx)
- [docs/versions/0.9.5/website/src/content/docs/add-herdr-support.mdx](docs/versions/0.9.5/website/src/content/docs/add-herdr-support.mdx)
- [docs/versions/0.9.5/website/src/content/docs/agent-automation.mdx](docs/versions/0.9.5/website/src/content/docs/agent-automation.mdx)
- [docs/versions/0.9.5/website/src/content/docs/agent-skill.mdx](docs/versions/0.9.5/website/src/content/docs/agent-skill.mdx)
- [docs/versions/0.9.5/website/src/content/docs/agents.mdx](docs/versions/0.9.5/website/src/content/docs/agents.mdx)
- [docs/versions/manifest.json](docs/versions/manifest.json)
- [src/config/write.rs](src/config/write.rs)
- [src/update.rs](src/update.rs)

</details>



This page details Herdr's self-update pipeline and channel management, describing manifest fetching via `curl` subprocesses, platform detection, `AssetRef` and `Version` parsing, SHA256 checksum verification, atomic binary replacement, stable vs preview channel handling, and live server handoff capabilities on update.

---

## Overview of the Update System

The update system in Herdr provides secure, reliable, and flexible self-updating functionality tailored for direct installations alongside managed installs using package managers such as Homebrew, mise, and Nix [docs/next/website/src/content/docs/install.mdx:30-78](). 

Users can configure the update channel preference between **stable** and **preview**:
- **Stable** channel delivers tested and recommended releases (`https://herdr.dev/latest.json`) [src/update.rs:25-25]().
- **Preview** channel delivers early pre-release builds from the development branch (`https://herdr.dev/preview.json`) [src/update.rs:26-26](), with more recent fixes but potential regressions [docs/next/website/src/content/docs/install.mdx:138-138]().

A sophisticated live handoff mechanism is available on supported Unix platforms that allow for seamless update transitions of running server processes without service interruption [docs/next/website/src/content/docs/install.mdx:146-150]().

### Core Functions and Data Flow

- **Manifest Fetching:** Update manifests describing the latest release are fetched from `herdr.dev` using an embedded `curl` subprocess for HTTP operations, avoiding heavy Rust HTTP dependencies [src/update.rs:1-8]().
- **Channel Configuration:** The update channel is managed by the internal enum `UpdateChannel` with variants `Stable` and `Preview` [src/update.rs:101-121]().
- **Platform Detection:** Based on OS and target architecture, Herdr parses the running version via `Version::current()` and selects the appropriate `AssetRef` (download URL and optional SHA256 checksum) from the manifest [src/update.rs:86-89](), [src/update.rs:124-171]().
- **Checksum Verification:** Downloaded assets are verified with SHA256 to protect from tampering or corruption [src/update.rs:124-171]().
- **Atomic Replacement:** For direct installs, the downloaded binary replaces the existing executable atomically, ensuring update integrity without partial writes [docs/next/website/src/content/docs/install.mdx:28-29]().
- **Package Manager Detection:** When installed via Homebrew, mise, or Nix, Herdr defers update responsibility to those package managers, presenting instructions instead of auto-installing [docs/next/website/src/content/docs/install.mdx:30-78]().
- **Live Handoff:** On Unix-like platforms, live handoff (`--handoff`) allows running server endpoints to transfer state and file descriptors to the new binary version [docs/next/website/src/content/docs/install.mdx:146-150]().

### High-Level Update Flow Diagram

```mermaid
graph TD
    A["StartHerdrUpdateCommand"] --> B["UpdateChannel::configured"]
    B --> C{UpdateChannelVariant}
    C -- "Stable" --> D["FetchStableManifest"]
    C -- "Preview" --> E["FetchPreviewManifest"]
    D & E --> F["serde_json::from_str"]
    F --> G["PlatformDetectionAndAssetRefSelection"]
    G --> H["CurlSubprocessDownload"]
    H --> I["Sha256ChecksumVerification"]
    I --> J{ChecksumValid}
    J -- Yes --> K["AtomicBinaryReplacement"]
    J -- No --> L["AbortUpdateAndReportError"]
    K --> M["OptionalLiveServerHandoff"]
    M --> N["UpdateCompleteNotification"]
```

**Diagram**: Full Update Pipeline from command invocation through download, verification, and installation.

Sources: [src/update.rs:1-121](), [docs/next/website/src/content/docs/install.mdx:114-122]()

---

## Update Channels

Herdr supports two update channels defined by the `UpdateChannel` enum [src/update.rs:101-121]():

- **Stable** (default for direct installs) fetches the stable manifest from `https://herdr.dev/latest.json` [src/update.rs:25-25]().
- **Preview** fetches builds from `https://herdr.dev/preview.json` to provide access to cutting-edge fixes [src/update.rs:26-26]().

Users set the channel via `herdr channel set {stable|preview}` or through the configuration file [docs/next/website/src/content/docs/install.mdx:124-135]().

### Channel Selection Logic

The static method `UpdateChannel::configured()` reads config state and returns the active channel [src/update.rs:108-113]():

```rust
fn configured() -> Self {
    match crate::config::Config::load().config.update.channel {
        crate::config::UpdateChannelConfig::Stable => Self::Stable,
        crate::config::UpdateChannelConfig::Preview => Self::Preview,
    }
}
```

Sources: [src/update.rs:101-121](), [docs/next/website/src/content/docs/install.mdx:116-122]()

---

## Manifest Fetching and Parsing

The manifest JSON describes release metadata including version identifiers (`base_version`, `build_id`), endpoint generation, protocol version metadata, release notes, and an `assets` map keyed by platform [distribution/preview.json:1-33]().

### AssetRef Data Structure and Deserialization

`AssetRef` supports both string URLs and complex objects containing `url`, `sha256`, and package formats (`zip` or `exe` on Windows) via custom `Deserialize` implementation [src/update.rs:124-171]().

### Manifest Fetch Code Flow

```mermaid
graph TD
    UpdateCommand["UpdateCommandExecution"] --> UpdateChannelConfigured["UpdateChannel::configured"]
    UpdateChannelConfigured --> UpdateManifestURL{CheckUpdateChannelVariant}
    UpdateManifestURL -- "Stable" --> StableURL["STABLE_UPDATE_MANIFEST_URL"]
    UpdateManifestURL -- "Preview" --> PreviewURL["PREVIEW_UPDATE_MANIFEST_URL"]
    StableURL & PreviewURL --> FetchManifest["Command::new('curl')"]
    FetchManifest --> ParseManifest["AssetRef::deserialize"]
    ParseManifest --> AssetSelection["PlatformAssetSelection"]
    AssetSelection --> DownloadAsset["DownloadBinaryAsset"]
    DownloadAsset --> ChecksumValidation["VerifySha256Hash"]
```

Sources: [src/update.rs:25-190](), [distribution/preview.json:1-33]()

---

## Platform Detection and Asset Selection

At runtime, Herdr detects the current OS and target architecture using `Version::current()` to parse the running binary version and match platform keys (`linux-x86_64`, `linux-aarch64`, `macos-x86_64`, `macos-aarch64`, `windows-x86_64`) [src/update.rs:86-89](), [distribution/preview.json:11-33](). Windows assets handle package format specifications (`zip` or `exe`) via `AssetRef::package_format()` [src/update.rs:173-190]().

Sources: [src/update.rs:86-89](), [src/update.rs:173-190]()

---

## Checksum Verification and Atomic Replacement

Herdr guards against corrupted or tampered updates via SHA256 checksum validation prior to installation [src/update.rs:124-171]().

```mermaid
graph TD
    FileDownload["AssetDownloadComplete"] --> Sha256Compute["ComputeSha256Hash"]
    Sha256Compute --> CompareSha256{CompareWithAssetRefSha256}
    CompareSha256 -- Match --> AtomicReplace["PerformAtomicBinaryReplacement"]
    CompareSha256 -- Mismatch --> Abort["AbortUpdateChecksumError"]
```

Atomic replacement ensures that running binaries are never overwritten mid-execution or corrupted by partial file writes.

Sources: [src/update.rs:124-171]()

---

## Package Manager Integration and Detection

Herdr detects if it is installed through one of several known package managers and alters update behavior accordingly [docs/next/website/src/content/docs/install.mdx:30-78]().

- **Homebrew:** Instructs users to run `brew update && brew upgrade herdr` [docs/next/website/src/content/docs/install.mdx:30-36]()
- **mise:** Instructs users to run `mise upgrade herdr` [docs/next/website/src/content/docs/install.mdx:38-44]()
- **Nix:** Instructs users to use Nix tooling like `nix profile upgrade` [docs/next/website/src/content/docs/install.mdx:48-77]()

This prevents conflicts and preserves package-manager-managed state and permissions [docs/next/website/src/content/docs/install.mdx:122-123]().

Sources: [docs/next/website/src/content/docs/install.mdx:30-78](), [docs/next/website/src/content/docs/install.mdx:122-123]()

---

## Endpoint Protocol Generation Checks and Compatibility

When connecting to or updating a running server endpoint, Herdr validates compatibility by checking endpoint protocol generation versions [distribution/preview.json:8-9](). If mismatched, appropriate error handling or fallback occurs without abrupt client disconnection.

Sources: [distribution/preview.json:8-9](), [docs/next/website/src/content/docs/install.mdx:142-143]()

---

## Live Handoff for Running Servers

Herdr supports **live handoff** on supported platforms (mainly Unix and Unix-like) [docs/next/website/src/content/docs/install.mdx:146-150]().

- When updating the server binary, the running endpoint can transfer active state to the newly launched process.
- Enabled via `herdr update --handoff` [docs/next/website/src/content/docs/install.mdx:149-150]().
- Does not apply to package manager installs or Windows builds [docs/next/website/src/content/docs/install.mdx:154-155]().

Sources: [docs/next/website/src/content/docs/install.mdx:146-155]()

---

## Release Notes Display and User Notification

Upon finding updates, Herdr shows detailed release notes parsed and rendered in the UI [src/update.rs:44-58]().
- Release notes support markdown formatting and preview metadata.
- Fake update environment variables allow local UI validation of release notes (`HERDR_FAKE_UPDATE_VERSION`) [src/update.rs:33-58]().

Sources: [src/update.rs:33-58]()

---

# Additional Diagrams Bridging Concepts to Code Entities

### 1. Update Subsystem Architecture & Code Entity Mapping

```mermaid
graph TD
    CLI["CliUpdateCommand"] --> UpdateRs["src/update.rs"]
    UpdateRs --> Ver["Version::current / Version::parse"]
    UpdateRs --> Chan["UpdateChannel::configured"]
    Chan --> URLs["STABLE_UPDATE_MANIFEST_URL / PREVIEW_UPDATE_MANIFEST_URL"]
    URLs --> Curl["Command::new('curl')"]
    Curl --> Deser["AssetRef::deserialize"]
    Deser --> AssetStruct["AssetRef struct"]
    AssetStruct --> Verify["Sha256Verification"]
    Verify --> Replace["AtomicReplaceBinary"]
```

**Diagram**: Mapping update concepts to code entities in `src/update.rs`.

Sources: [src/update.rs:25-190]()

### 2. UpdateChannel and AssetRef Class Relationships

```mermaid
classDiagram
    class UpdateChannel {
        <<enum>>
        +Stable
        +Preview
        +configured() UpdateChannel
        +as_str() &str
    }

    class AssetRef {
        +String url
        +Option~String~ sha256
        +deserialize() AssetRef
        +package_format() Result~String, String~
    }

    class Version {
        +u32 major
        +u32 minor
        +u32 patch
        +parse(s) Option~Version~
        +current() Version
    }

    UpdateChannel --> AssetRef : "selects from manifest"
    Version --> UpdateChannel : "version check gates update"
```

**Diagram**: Class relationship mapping for `UpdateChannel`, `AssetRef`, and `Version` in `src/update.rs`.

Sources: [src/update.rs:65-190]()

---

# Summary

Herdr's self-update pipeline provides robust manifest fetching, platform detection, checksum validation, and atomic binary replacement, alongside flexible channel configurations and Unix live handoff capabilities.

---

# Sources

- [src/update.rs:1-190]()
- [distribution/preview.json:1-33]()
- [docs/next/website/src/content/docs/install.mdx:30-155]()

---

# Page: Installers and Packaging

# Installers and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [distribution/install.sh](distribution/install.sh)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [rust-toolchain.toml](rust-toolchain.toml)
- [scripts/docs/preview.integration.test.ts](scripts/docs/preview.integration.test.ts)
- [scripts/docs/snapshot.mjs](scripts/docs/snapshot.mjs)
- [scripts/docs/versions.integration.test.ts](scripts/docs/versions.integration.test.ts)
- [scripts/package_windows_conpty.py](scripts/package_windows_conpty.py)
- [scripts/test_package_windows_conpty.py](scripts/test_package_windows_conpty.py)
- [scripts/test_unix_installer.py](scripts/test_unix_installer.py)
- [scripts/windows_smoke_conpty_path.ps1](scripts/windows_smoke_conpty_path.ps1)
- [vendor/portable-pty/Cargo.toml](vendor/portable-pty/Cargo.toml)
- [vendor/portable-pty/Cargo.toml.orig](vendor/portable-pty/Cargo.toml.orig)
- [vendor/portable-pty/src/win/psuedocon.rs](vendor/portable-pty/src/win/psuedocon.rs)

</details>



This page details the distribution mechanisms, installer scripts (`distribution/install.sh`, `distribution/install.ps1`), bundled detection manifests, Nix flake configurations (`flake.nix`), Windows ConPTY packaging automation (`scripts/package_windows_conpty.py`), and their corresponding validation test suites.

## Overview and Purpose

Herdr provides multi-platform installation paths ensuring that binaries, manifests, and system integrations match reliably across Linux, macOS, and Windows. The distribution subsystem is anchored by web-hosted release manifests (`distribution/latest.json`), shell bootstrap scripts, containerized Nix configurations, and local test harnesses that mock network and OS environments.

```mermaid
graph TD
    InstallSh["distribution/install.sh"] --> ManifestJson["distribution/latest.json"]
    TestUnixPy["scripts/test_unix_installer.py"] --> InstallSh
    PackageConPtyPy["scripts/package_windows_conpty.py"] --> ConPtyJson["packaging/windows/conpty.json"]
    SmokePs1["scripts/windows_smoke_conpty_path.ps1"] --> ConPTYRuntime["vendor/portable-pty"]
    FlakeNix["flake.nix"] --> NixPackage["nix/package.nix"]
```
*Title: Installer and Packaging Subsystems Mapping*

Sources:
- [flake.nix:1-117]()
- [distribution/install.sh:1-150]()
- [scripts/test_unix_installer.py:1-197]()
- [scripts/package_windows_conpty.py:1-100]()
- [scripts/windows_smoke_conpty_path.ps1:1-162]()

---

## Unix Installer (`install.sh`) and Test Suite

The POSIX installer script located at `distribution/install.sh` manages platform detection, manifest downloading, payload verification, and atomic installation of the `herdr` binary.

### Key Implementation Details

1. **Platform and Architecture Detection**: The script uses `uname -s` and `uname -m` to identify supported platforms (`linux`, `darwin`) and architectures (`x86_64`, `aarch64`) [distribution/install.sh:17-33](). Android/Termux environments are explicitly rejected [distribution/install.sh:24-26]().
2. **Manifest Fetching and Parsing**: Downloads the latest release manifest JSON from `https://herdr.dev/latest.json` using `curl` [distribution/install.sh:5-45](). The script then extracts the download URL and SHA-256 checksum of the appropriate binary asset using `awk` string parsing [distribution/install.sh:47-66]().
3. **Checksum Verification**: Verifies the SHA-256 digest against supported checksum tools (`sha256sum`, `shasum`, `openssl`) ensuring broad system compatibility [distribution/install.sh:80-88]().
4. **Atomic Installation**: Upon successful verification, the binary is moved into the installation directory (`HERDR_INSTALL_DIR`) and marked executable [distribution/install.sh:111-115]().

### Test Suite

The Python-based test suite `scripts/test_unix_installer.py` exercises the installer script through subprocess mocks [scripts/test_unix_installer.py:18-146](). Classes such as `UnixInstallerTests` simulate OS detection (`test_android_is_rejected_before_replacing_existing_binary`), manifest availability, and checksum confirmations (`test_checksum_mismatch_does_not_replace_existing_binary`) within a temporary directory context [scripts/test_unix_installer.py:148-197]().

```mermaid
graph TD
    UnixInstallerTests["UnixInstallerTests"] --> TestCaseUnix["test_valid_download_uses_each_supported_checksum_tool"]
    UnixInstallerTests --> TestCaseAndroid["test_android_is_rejected_before_replacing_existing_binary"]
    UnixInstallerTests --> TestCaseChecksum["test_checksum_mismatch_does_not_replace_existing_binary"]
    TestCaseUnix --> InstallShExec["distribution/install.sh"]
    TestCaseAndroid --> InstallShExec
    TestCaseChecksum --> InstallShExec
```
*Title: Unix Installer Test Suite Code-Entity Mapping*

Sources:
- [scripts/test_unix_installer.py:1-197]()
- [distribution/install.sh:1-150]()

---

## Windows ConPTY Packaging and Validation

Windows installation is managed via PowerShell scripts bundled with ConPTY runtime dependencies supporting hermetic execution of pseudo-console management.

### Packaging Automation (`scripts/package_windows_conpty.py`)

The packaging script coordinates downloading, metadata loading (`packaging/windows/conpty.json`), PE header inspection, and validation of Microsoft ConPTY NuGet packages (`Microsoft.Windows.Console.ConPTY`) [scripts/package_windows_conpty.py:1-43](). Key functions include:
- `load_metadata`: Validates schema version (`schema_version == 1`) [scripts/package_windows_conpty.py:39-43]().
- `pe_imported_dlls`: Inspects portable executable import tables to ensure strict exclusion of dynamic MSVC runtimes (`DYNAMIC_MSVC_RUNTIME_PREFIXES`) [scripts/package_windows_conpty.py:62-115]().
- `acquire_package`: Downloads NuGet packages with bounded retry timeouts (`DOWNLOAD_TIMEOUT_SECONDS = 60`) [scripts/package_windows_conpty.py:24-24]().

### Smoke Testing with PowerShell (`windows_smoke_conpty_path.ps1`)

The smoke test compiles a minimal Rust-based fake `conpty.dll` using `rustc` with the `cdylib` crate type [scripts/windows_smoke_conpty_path.ps1:24-58](). It launches the `herdr server` executable with environment overrides simulating unique sessions, creates a workspace, runs commands inside, and checks output for verification markers [scripts/windows_smoke_conpty_path.ps1:60-127]().

```mermaid
graph TD
    PackageConPtyPy["package_windows_conpty.py"] --> LoadMetadata["load_metadata"]
    LoadMetadata --> AcquirePackage["acquire_package"]
    AcquirePackage --> PeImportedDlls["pe_imported_dlls"]
    SmokePs1["windows_smoke_conpty_path.ps1"] --> CompileFake["Invoke-Checked rustc cdylib"]
    CompileFake --> StartHerdrServer["Start-Process herdr server"]
    StartHerdrServer --> CreateWorkspace["Invoke herdr workspace create"]
    CreateWorkspace --> RunPane["Invoke herdr pane run echo"]
    RunPane --> ReadOutput["Invoke herdr pane read"]
```
*Title: Windows ConPTY Packaging and Smoke Testing Flow*

Sources:
- [scripts/package_windows_conpty.py:1-171]()
- [scripts/windows_smoke_conpty_path.ps1:1-162]()
- [scripts/test_package_windows_conpty.py:1-160]()

---

## Nix Flake and Package (`flake.nix`)

Herdr provides a declarative, reproducible Nix flake (`flake.nix`) describing supported package platforms, build inputs, and development shells.

### `flake.nix` Overview

- Supports four platforms: `x86_64-linux`, `aarch64-linux`, `x86_64-darwin`, `aarch64-darwin` [flake.nix:20-25]().
- Defines `packages`, `apps`, `checks`, `devShells`, and formatting rules using `lib.genAttrs` to apply uniform logic per platform [flake.nix:53-107]().
- Uses `rust-overlay` to pull a pinned Rust toolchain from `rust-toolchain.toml` [flake.nix:33]().
- Exposes `devShells.default` including tools like `cargo-nextest`, `cmake`, `ninja`, `pkg-config`, and `zig_0_16` [flake.nix:87-97]().

```mermaid
graph TD
    FlakeNix["flake.nix"] --> PkgsFor["pkgsFor system"]
    PkgsFor --> CallPackage["pkgs.callPackage nix/package.nix"]
    CallPackage --> RustPlatform["rustPlatformFor pkgs"]
    RustPlatform --> FinalPackages["packages.default /bin/herdr"]
    FlakeNix --> DevShell["devShells.default"]
    DevShell --> RustToolchain["rustDevToolchainFor pkgs"]
    DevShell --> ZigDep["zig_0_16"]
```
*Title: Nix Build and Development Environment Code Mapping*

Sources:
- [flake.nix:1-117]()

---

## Release and CI Artifact Packaging

Release workflows orchestrate multi-target cross-compilation, static linking verification via `musl`, and archive generation.

- **Musl Static Compilation**: Linux release artifacts are built targeting `x86_64-unknown-linux-musl` and `aarch64-unknown-linux-musl` inside container actions, ensuring zero host GLIBC dependencies.
- **Artifact Packaging**: Binaries are packaged directly or zipped alongside metadata files (`BUILD_INFO.txt`), recording commit hashes, targets, and compiler optimization flags.

Sources:
- [flake.nix:1-117]()

---

# Summary

The Installation and Packaging subsystem of Herdr spans cross-platform installer scripts, manifest-driven detection assets, a sophisticated Nix-based build pipeline, and specialized Windows binary packaging automation. It includes automated integrity checks and smoke tests to verify proper installation and runtime behavior across target operating systems.

---

# Page: Build, CI, and Release Infrastructure

# Build, CI, and Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/herdr-throwaway-repro/SKILL.md](.agents/skills/herdr-throwaway-repro/SKILL.md)
- [.github/APPROVED_CONTRIBUTORS](.github/APPROVED_CONTRIBUTORS)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/MAINTAINERS](.github/MAINTAINERS)
- [.github/workflows/build-artifacts-manual.yml](.github/workflows/build-artifacts-manual.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/label-next-release-issues.yml](.github/workflows/label-next-release-issues.yml)
- [.github/workflows/nix.yml](.github/workflows/nix.yml)
- [.github/workflows/pr-gate.yml](.github/workflows/pr-gate.yml)
- [.github/workflows/preview.yml](.github/workflows/preview.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.pi/prompts/pre-release-audit.md](.pi/prompts/pre-release-audit.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [build.rs](build.rs)
- [justfile](justfile)
- [nix/package.nix](nix/package.nix)

</details>



This page provides a high-level overview of Herdr's build system, continuous integration (CI) pipelines, and release automation. It outlines how the Rust workspace compiles alongside vendored Zig libraries (`libghostty-vt`), how GitHub Actions workflows enforce quality and drive publishing, and how maintenance tools support development tasks.

For detailed, in-depth documentation, please refer to the child pages:
- [CI Workflows and Release Automation](#12.1) — Covers `ci.yml`, `release.yml`, `preview.yml`, manual artifact builders, Nix package checks, and issue labeling tools.
- [Vendored Dependencies and Maintenance Scripts](#12.2) — Covers vendoring for `libghostty-vt` and `portable-pty`, Rust-to-Zig compilation via `build.rs`, and the Python/shell maintenance suite.

---

## 12.1 CI Workflows and Release Automation

Herdr relies on GitHub Actions and Nix configurations to automate testing, security checks, and cross-platform binary releases. The CI pipeline validates pull requests and pushes using strict linting (`cargo fmt`, `cargo clippy`), multi-platform tests via `cargo nextest`, and conventional commit inspections [.github/workflows/ci.yml:1-169](). 

Release pipelines—triggered via semantic version tags (`v*`) or preview tags (`preview-*`)—verify source consistency, run Nix flake checks (`nix flake check`), and package binaries for Linux, macOS, and Windows [.github/workflows/release.yml:1-190](), [.github/workflows/preview.yml:1-177]().

Diagram: CI and Release Automation Architecture
```mermaid
flowchart TD
    Trigger["Git Push or PR"] --> CIWorkflows[".github/workflows/ci.yml"]
    CIWorkflows --> Lint["cargo clippy & cargo fmt"]
    CIWorkflows --> Test["cargo nextest"]
    TriggerTag["Tag v* or preview-*"] --> ReleaseWorkflows[".github/workflows/release.yml"]
    ReleaseWorkflows --> FlakeCheck["nix flake check"]
    ReleaseWorkflows --> BuildBins["Cargo Build & Packaging"]
```

Sources: [.github/workflows/ci.yml:1-169](), [.github/workflows/release.yml:1-190](), [.github/workflows/preview.yml:1-177]()

For detailed specifications on each workflow, manual artifact generation, and release tooling, see [CI Workflows and Release Automation](#12.1).

---

## 12.2 Vendored Dependencies and Maintenance Scripts

The build pipeline coordinates Rust and Zig compilation via `build.rs`, which sets up optimization levels (`LIBGHOSTTY_VT_OPTIMIZE`) and SIMD flags (`LIBGHOSTTY_VT_SIMD`) for `libghostty-vt` [build.rs:1-9](), [.github/workflows/release.yml:108-110](). Platform packages (such as Nix expressions in `nix/package.nix`) isolate these compilation steps and manage cargo locks and dependencies [nix/package.nix:34-72]().

Additionally, a comprehensive set of maintenance scripts inside the `scripts/` directory handles conventional commit validation, preview manifest generation, and documentation sanity checks.

Diagram: Build System Compilation Pipeline
```mermaid
flowchart TD
    BuildEntry["Cargo Build"] --> BuildRs["build.rs"]
    BuildRs --> EnvVars["Read LIBGHOSTTY_VT_OPTIMIZE & SIMD"]
    EnvVars --> ZigCompile["Compile libghostty-vt via Zig"]
    ZigCompile --> StaticLink["Link static library into herdr"]
```

Sources: [build.rs:1-9](), [nix/package.nix:34-72](), [.github/workflows/release.yml:108-110]()

For a deep dive into vendoring policies, `build.rs` internals, and the Python maintenance test suite, see [Vendored Dependencies and Maintenance Scripts](#12.2).

---

# Page: CI Workflows and Release Automation

# CI Workflows and Release Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build-artifacts-manual.yml](.github/workflows/build-artifacts-manual.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/label-next-release-issues.yml](.github/workflows/label-next-release-issues.yml)
- [.github/workflows/nix.yml](.github/workflows/nix.yml)
- [.github/workflows/preview.yml](.github/workflows/preview.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [build.rs](build.rs)
- [nix/package.nix](nix/package.nix)
- [scripts/changelog.py](scripts/changelog.py)
- [scripts/release-workflows.test.ts](scripts/release-workflows.test.ts)
- [scripts/release.py](scripts/release.py)
- [scripts/test_changelog.py](scripts/test_changelog.py)
- [scripts/test_release.py](scripts/test_release.py)

</details>



## Purpose and Scope

This page details the Continuous Integration (CI) workflows, release pipelines, packaging configurations, and release-management tooling for the `herdr` codebase. It covers the GitHub Actions definitions (`ci.yml`, `release.yml`, `preview.yml`, `build-artifacts-manual.yml`, `nix.yml`), the automatic issue labeling workflow (`label-next-release-issues.yml`), the build-system integration (`build.rs`), and the Python-based changelog and preview tooling (`scripts/changelog.py`, `scripts/preview.py`).

The CI and release infrastructure ensures code correctness across multiple platforms, orchestrates the compilation of both the Rust core and the vendored Zig-based `libghostty-vt` terminal engine, automates distribution channels (stable vs preview), and maintains synchronization between protocol versions, changelogs, and release manifests.

Sources:
- [.github/workflows/ci.yml:1-25]()
- [.github/workflows/release.yml:1-15]()
- [.github/workflows/preview.yml:1-22]()
- [build.rs:1-9]()

---

## Continuous Integration Workflow (`ci.yml`)

The `ci.yml` workflow is the primary CI pipeline. It triggers on pull request events (`opened`, `synchronize`, `reopened`) and on pushes to the `master` and `windows` branches [._github/workflows/ci.yml:3-7](). This workflow enforces commit message conventions and builds/tests the codebase across multiple operating systems and configurations.

### Key Jobs Overview

1. **`conventional-commits`**  
   Validates that commit messages and pull request titles follow conventional commit standards. It uses the Python script `scripts/conventional_commits.py` to validate commit subject lines on pushes and PR titles on pull requests [._github/workflows/ci.yml:30-50]().
   
2. **`check`**  
   Executes a build and test matrix over three platforms: Ubuntu Linux, macOS, and Windows. It installs Rust 1.96.1 with `rustfmt` and `clippy` components [._github/workflows/ci.yml:73-87](), installs various tools such as `just`, `cargo-nextest`, and Bun [._github/workflows/ci.yml:88-97](), and uses Zig 0.16.0 as a compiler for `libghostty-vt` [._github/workflows/ci.yml:100-139](). The job also restores and saves caches for Zig and cargo for faster rebuilds [._github/workflows/ci.yml:140-167]().

### Caching and Build Optimization Details

- Zig compiler is cached persistently outside the repository tree to avoid repeated downloads on every run. Cache hits skip installation steps [._github/workflows/ci.yml:100-146]().
- Cargo's incremental compilation cache is carefully keyed to Rust versions, build profiles, and project manifest hash for maximum cache hit accuracy [._github/workflows/ci.yml:163-169]().
- PR caches are only visible to that PR, and caches are saved only on branch pushes to control cache size [._github/workflows/ci.yml:20-23]().

### Diagram: CI Workflow System to Code Entity Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        CIPipelineTrigger["CIPipelineTrigger"] --> CommitCheck["CommitValidation"]
        CIPipelineTrigger --> MultiPlatformCheck["MultiPlatformBuild"]
        CIPipelineTrigger --> WindowsPackage["WindowsConPTYValidation"]
    end

    subgraph CodeEntitySpace
        CommitCheck --> ScriptConv["scripts/conventional_commits.py"]
        MultiPlatformCheck --> WorkflowCI[".github/workflows/ci.yml:51-67"]
        MultiPlatformCheck --> BuildRs["build.rs"]
        WindowsPackage --> ScriptWin["scripts/package_windows_conpty.ps1"]
    end
```

Sources:  
- [.github/workflows/ci.yml:3-7,25-50,51-67,140-169]()  
- [build.rs:1-9]()

---

## Release Automation (`release.yml`)

The `release.yml` workflow automates stable release promotion. It triggers on pushes of tags that match the pattern `v*`, i.e., semantic version tags for stable releases [._github/workflows/release.yml:3-6](). The workflow ensures that only authorized administrators can publish releases and validates tag provenance.

### Release Pipeline Jobs

- **`validate-release-source`**  
  Validates that the actor pushing the release tag has admin permission on the repository. It then runs the `scripts/release.py check-tag` command to enforce tag and commit validity [._github/workflows/release.yml:16-48]().
  
- **`flake-check`**  
  Runs Nix flake checks for package consistency on Ubuntu Linux [._github/workflows/release.yml:49-72]().
  
- **`build`**  
  A matrix job that cross-compiles release binaries for:
  - `x86_64-unknown-linux-musl`
  - `aarch64-unknown-linux-musl`
  - `x86_64-apple-darwin`
  - `aarch64-apple-darwin`
  - `x86_64-pc-windows-msvc`
  
  It verifies that the version in `Cargo.toml` matches the Git tag, sets environment flags for `libghostty-vt` SIMD and optimization modes, installs required Rust and Zig versions, and compiles with `cargo build --release --locked` [._github/workflows/release.yml:73-190](). Windows builds are packaged using a PowerShell helper script `scripts/package_windows_conpty.ps1` [._github/workflows/release.yml:180-190]().

### Release Tag Validation Logic

The `scripts/release.py` Python script enforces several checks on the release tag and commit history, such as verifying that the release tag is an annotated tag containing trailers specifying preview and previous stable tags, ensuring that the candidate release commit descends from the published preview commit, and checking that stable versions increase monotonically [scripts/test_release.py:58-133]().

### Diagram: Release Automation Workflow to Code Entity Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        TagPush["TagPushVPattern"] --> AdminValidation["RequireAdminPermission"]
        TagPush --> TagValidation["VerifyTagAndSourceCommit"]
        ReleaseBuild["MultiPlatformBuild"] --> PackageArt["PackageBinaries"]
        ReleaseValidation["InputValidations"] --> ProductChecks["ProductAnnouncementChecks"]
        ReleaseValidation --> ConfigChecks["DocsContractTest"]
    end

    subgraph CodeEntitySpace
        AdminValidation --> AdminGate[".github/workflows/release.yml:23-36"]
        TagValidation --> ReleasePy["scripts/release.py"]
        ReleaseBuild --> WorkflowReleaseBuild[".github/workflows/release.yml:73-190"]
        ProductChecks --> ScriptAnnounce["docs/next/product-announcement.json"]
        ConfigChecks --> DocsContractTest["scripts/changelog.py"]
    end
```

Sources:  
- [.github/workflows/release.yml:3-190]()  
- [scripts/test_release.py:58-133]()

---

## Preview Automation (`preview.yml`)

The `preview.yml` workflow automates preview snapshot releases. It is triggered on tag pushes prefixed with `preview-` [._github/workflows/preview.yml:4-7](), to enable building and publishing preview versions from transient commits in the repository.

### Preview Workflow Jobs & Flow

1. **`preflight`**  
   - Requires the user to have repository admin permission [._github/workflows/preview.yml:36-49]().  
   - Checks out the `master` branch to gather the latest commit [._github/workflows/preview.yml:50-55]().  
   - Runs the `scripts/release.py preview-source` command to select the valid commit for the preview tag [._github/workflows/preview.yml:56-66]().  
   - Verifies the preview tag correctness and whether publishing is necessary by comparing the current preview commit to previously published commits [._github/workflows/preview.yml:67-72]().  
   - Extracts metadata including short SHA, build date, build ID, base version, protocol, and endpoint protocol generation from source files [._github/workflows/preview.yml:73-96]().  

2. **`build`**  
   - Performs multi-platform builds targeting the same triplets as the release workflow (`linux-musl`, `macos`, `windows`).  
   - Sets environment variables to mark the build as a `preview` channel and includes build metadata as environment variables for embedding into the build [._github/workflows/preview.yml:135-177]().  

Sources:  
- [.github/workflows/preview.yml:3-177]()

---

## Manual Artifact Builds (`build-artifacts-manual.yml`)

This workflow allows manual invocation of artifact builds with customized parameters. It supports building `linux`, `macos`, `windows`, or `all` target groups and configuring `libghostty-vt` optimization modes (`ReleaseSafe`, `ReleaseFast`, `ReleaseSmall`, `Debug`) and SIMD usage (`true` or `false`) [._github/workflows/build-artifacts-manual.yml:3-34]().

### Linux Build Job Highlights

- Performs static linking validation by checking that no unresolved C++ runtime symbols exist using `nm -u` [._github/workflows/build-artifacts-manual.yml:101-110]().
- Generates a `BUILD_INFO.txt` file containing commit, target, build flags, and SHA-256 digest information [._github/workflows/build-artifacts-manual.yml:111-118]().
- Artifacts and the build info are uploaded as GitHub Actions artifacts with a retention policy of 7 days [._github/workflows/build-artifacts-manual.yml:119-127]().

Sources:  
- [.github/workflows/build-artifacts-manual.yml:3-127]()

---

## Nix Workflow and Packaging (`nix.yml`, `nix/package.nix`)

Triggered on pull requests or pushes that modify any of the Nix flake files, asset directories, or essential build configuration files [._github/workflows/nix.yml:3-32](). It performs an integrity check for the nix flake configuration:

- Runs `nix flake check --print-build-logs` to build and validate the flake [._github/workflows/nix.yml:58-61]().
- Uses `nix flake check --all-systems --no-build` to verify the flake's validity across systems without executing builds [._github/workflows/nix.yml:58-61]().
- The underlying package definition in `nix/package.nix` uses `rustPlatform.buildRustPackage`, configures Zig dependencies from `vendor/libghostty-vt/build.zig.zon.nix`, and limits source filesets to necessary application paths [nix/package.nix:34-91]().

Sources:  
- [.github/workflows/nix.yml:1-61]()  
- [nix/package.nix:1-91]()

---

## Issue Labeling Automation (`label-next-release-issues.yml`)

This workflow automates issue labeling and closing for issues referenced by commits pushed to `master` [._github/workflows/label-next-release-issues.yml:3-6](). The process:

- Scans commit messages for lines matching `refs #<issue>` using `git log` and `perl` regex [._github/workflows/label-next-release-issues.yml:45-49]().
- Ensures the presence of a `pending-release` label in the repo and applies it to referenced issues if missing [._github/workflows/label-next-release-issues.yml:56-63]().
- Adds a standard comment on issues to indicate they are implemented on `master` and queued for the next release [._github/workflows/label-next-release-issues.yml:65-67]().
- Closes open issues with the `pending-release` label to maintain issue hygiene [._github/workflows/label-next-release-issues.yml:111-120]().

Sources:  
- [.github/workflows/label-next-release-issues.yml:1-129]()

---

## Changelog and Preview Python Tooling

Python scripts automate changelog maintenance, version validation, and building preview manifests. These scripts are found in the `scripts/` directory.

### `scripts/changelog.py`

- Parses the changelog's markdown sections by scanning for `## ` headers using regex, extracting section bodies by their titles [scripts/changelog.py:73-100]().
- `prepare_release` promotes the Unreleased section into a versioned release block with a release date, ensuring no existing version is overwritten [scripts/changelog.py:103-131]().
- Extracts the protocol version numbers from source Rust files `src/protocol/wire.rs` and `src/protocol/endpoint.rs` [scripts/changelog.py:134-152]().

### `scripts/test_changelog.py`

- Unit tests validate changelog parsing, version promotion, manifest building, and release asset mapping [scripts/test_changelog.py:68-173]().

### Diagram: Python Tooling System to Code Entity Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        ChangelogMaint["ChangelogAndReleaseNotes"] --> ParseChangelog["ParseAndExtractChangelogSections"]
        ChangelogMaint --> VersionPromote["PromoteUnreleasedToRelease"]
        PreviewGen["PreviewManifestGeneration"] --> SelectCommit["SelectPublishableCommit"]
        PreviewGen --> BuildManifest["BuildLatestJsonAndArchiveBuilds"]
    end

    subgraph CodeEntitySpace
        ParseChangelog --> FnParse["scripts/changelog.py:parse_sections"]
        VersionPromote --> FnPrepare["scripts/changelog.py:prepare_release"]
        SelectCommit --> FnSelect["scripts/changelog.py:infer_protocol_from_notes"]
        BuildManifest --> FnManifest["scripts/changelog.py:build_latest_json"]
    end
```

Sources:  
- [scripts/changelog.py:73-152]()  
- [scripts/test_changelog.py:68-173]()

---

# Page: Vendored Dependencies and Maintenance Scripts

# Vendored Dependencies and Maintenance Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/herdr-pre-release-audit/SKILL.md](.agents/skills/herdr-pre-release-audit/SKILL.md)
- [.agents/skills/herdr-pre-release-audit/references/pre-release-audit.md](.agents/skills/herdr-pre-release-audit/references/pre-release-audit.md)
- [scripts/preview.py](scripts/preview.py)
- [scripts/test_preview.py](scripts/test_preview.py)
- [scripts/test_ui_hot_path_architecture.py](scripts/test_ui_hot_path_architecture.py)
- [scripts/test_vendor_portable_pty.py](scripts/test_vendor_portable_pty.py)
- [vendor/libghostty-vt.patches.md](vendor/libghostty-vt.patches.md)
- [vendor/libghostty-vt/include/ghostty/vt/kitty_graphics.h](vendor/libghostty-vt/include/ghostty/vt/kitty_graphics.h)
- [vendor/libghostty-vt/include/ghostty/vt/selection.h](vendor/libghostty-vt/include/ghostty/vt/selection.h)
- [vendor/libghostty-vt/src/terminal/Screen.zig](vendor/libghostty-vt/src/terminal/Screen.zig)
- [vendor/libghostty-vt/src/terminal/c/kitty_graphics.zig](vendor/libghostty-vt/src/terminal/c/kitty_graphics.zig)
- [vendor/libghostty-vt/src/terminal/c/selection.zig](vendor/libghostty-vt/src/terminal/c/selection.zig)
- [vendor/patches/libghostty-vt/0008-cursor-hyperlink-page-replace.patch](vendor/patches/libghostty-vt/0008-cursor-hyperlink-page-replace.patch)
- [vendor/patches/portable-pty/0002-windows-raw-command-tail.patch](vendor/patches/portable-pty/0002-windows-raw-command-tail.patch)
- [vendor/patches/portable-pty/0003-reject-malformed-windows-environments.patch](vendor/patches/portable-pty/0003-reject-malformed-windows-environments.patch)
- [vendor/patches/portable-pty/0004-skip-directories-when-resolving-windows-programs.patch](vendor/patches/portable-pty/0004-skip-directories-when-resolving-windows-programs.patch)
- [vendor/portable-pty.patches.md](vendor/portable-pty.patches.md)
- [vendor/portable-pty/src/cmdbuilder.rs](vendor/portable-pty/src/cmdbuilder.rs)

</details>



This page details how Herdr manages its vendored dependencies, specifically `libghostty-vt` and `portable-pty`, including their local patches, Windows ConPTY packaging, and build integration. It also covers the maintenance and release scripts located in the `scripts/` directory, which automate dependency validation, release manifests, document sync, and pre-release audits.

Sources: [vendor/libghostty-vt.patches.md:1-194](), [vendor/portable-pty.patches.md:1-176]()

---

## Vendored Dependencies

Vendoring critical components within Herdr enables control over upstream changes, facilitates custom patches, and ensures reproducible builds across platforms. The two primary vendored dependencies govern terminal emulation and PTY management.

Sources: [vendor/libghostty-vt.patches.md:1-194](), [vendor/portable-pty.patches.md:1-176]()

---

### libghostty-vt

`libghostty-vt` is a Zig library offering the core terminal emulation engine powering Herdr. 

- The source tree resides inside `vendor/libghostty-vt/` [vendor/libghostty-vt.patches.md:1-194]().
- Local patches are tracked in `vendor/libghostty-vt.patches.md` and applied from `vendor/patches/libghostty-vt/` [vendor/libghostty-vt.patches.md:1-194]().
- Key patches include:
  - **`0002-expose-modify-other-keys-mode.patch`**: Exposes a typed terminal data query for `modifyOtherKeys` mode 2, allowing Herdr to track printable key releases [vendor/libghostty-vt.patches.md:7-49]().
  - **`0004-fix-hosted-wuffs-builds.patch`**: Configures MSVC libc headers for Windows cross-compilation and restricts weak allocator stubs to freestanding targets to prevent allocation interposition failures on hosted builds [vendor/libghostty-vt.patches.md:51-91]().
  - **`0005-bounded-word-selection.patch`**: Implements wrap-aware bounded word selection for Ctrl+click link activation across wide Unicode characters [vendor/libghostty-vt.patches.md:93-134]().
  - **`0006-clear-screen-preserving-cursor-line.patch`**: Provides a parser-independent operation to clear screen history while preserving the cursor's soft-wrapped line [vendor/libghostty-vt.patches.md:136-173]().

Sources: [vendor/libghostty-vt.patches.md:1-194]()

---

### portable-pty

`portable-pty` is a Rust crate providing a cross-platform abstraction for pseudo-terminal management. 

- The vendored source is under `vendor/portable-pty/` and integrated via Cargo patches [vendor/portable-pty.patches.md:1-176](), [scripts/test_vendor_portable_pty.py:22-29]().
- Local patches in `vendor/portable-pty.patches.md` address platform-specific execution issues, particularly on Windows [vendor/portable-pty.patches.md:1-176]():
  1. **`0001-control-conpty-loading.patch`**: Restricts `conpty.dll` loading to avoid DLL search path vulnerabilities (`PATH` planting). Herdr loads a pinned, hash-verified ConPTY bundle from its local directory with constrained search paths [vendor/portable-pty.patches.md:7-43](), [scripts/test_vendor_portable_pty.py:106-122]().
  2. **`0002-windows-raw-command-tail.patch`**: Exposes raw unescaped command tails in `cmdbuilder.rs` so `cmd.exe /d /c` commands parse correctly without unexpected argument quoting [vendor/portable-pty.patches.md:54-87](), [vendor/portable-pty/src/cmdbuilder.rs:1-203]().
  3. **`0003-reject-malformed-windows-environments.patch`**: Implements `reg_value_to_string` to filter out malformed registry environment values (e.g., empty names, non-string types, or embedded nulls) in `vendor/portable-pty/src/cmdbuilder.rs` before process creation, preventing `ERROR_INVALID_PARAMETER` (87) faults [vendor/portable-pty.patches.md:88-132](), [vendor/portable-pty/src/cmdbuilder.rs:75-136]().
  4. **`0004-skip-directories-when-resolving-windows-programs.patch`**: Requires `is_file()` validation when resolving programs via `PATH` to skip directory matches that would otherwise trigger `Access is denied` errors [vendor/portable-pty.patches.md:133-176](), [vendor/patches/portable-pty/0004-skip-directories-when-resolving-windows-programs.patch:16-37]().

Sources: [vendor/portable-pty.patches.md:1-176](), [vendor/portable-pty/src/cmdbuilder.rs:75-136](), [vendor/patches/portable-pty/0004-skip-directories-when-resolving-windows-programs.patch:16-37](), [scripts/test_vendor_portable_pty.py:22-122]()

---

## Windows ConPTY Packaging and Validation

To safely ship Microsoft's ConPTY runtime without relying on system DLL search paths, Herdr uses packaging automation scripts under `scripts/` and validation test runners.

- **`scripts/package_windows_conpty.py`**: Downloads, extracts, and validates Microsoft ConPTY NuGet packages (`.nupkg`), inspecting PE headers via `pe_imported_dlls()` and verifying dynamic MSVC runtimes against `DYNAMIC_MSVC_RUNTIME_PREFIXES` to ensure standalone execution without external Visual C++ redistributables.
- **`scripts/test_package_windows_conpty.py`**: Unit tests verifying archive staging, hash verification consistency against `vendor/portable-pty/src/win/psuedocon.rs`, and download retry logic.

Sources: [vendor/portable-pty.patches.md:7-43](), [scripts/test_vendor_portable_pty.py:106-122]()

---

## Maintenance Scripts and Test Suites

Herdr maintains a suite of utility scripts in `scripts/` to enforce repository invariants, build previews, and check documentation health.

- **`scripts/preview.py`**: Manages preview release manifests, parses endpoint protocol generations from `src/protocol/endpoint.rs`, and builds comparison notes [scripts/preview.py:1-218]().
- **`scripts/test_preview.py`**: Unit tests covering preview manifest generation, asset requirements, and range base calculations across stable and feature branch ref structures [scripts/test_preview.py:1-171]().
- **Pre-Release Audit**: Codified under `.agents/skills/herdr-pre-release-audit/references/pre-release-audit.md`, this script-driven audit process inspects commit ranges since base releases, validates changelog entries, and verifies documentation completeness [.agents/skills/herdr-pre-release-audit/references/pre-release-audit.md:1-76]().

Sources: [scripts/preview.py:1-218](), [scripts/test_preview.py:1-171](), [.agents/skills/herdr-pre-release-audit/references/pre-release-audit.md:1-76]()

---

## Diagrams Bridging Concepts and Code Entities

### Diagram 1: Vendored Dependencies and Code Patch Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        VT["libghostty-vtTerminalEngine"]
        PTY["portable-PTYRuntime"]
    end

    subgraph "CodeEntitySpace"
        LGT["vendor/libghostty-vt/"]
        PP["vendor/portable-pty/"]
        CMB["vendor/portable-pty/src/cmdbuilder.rs"]
        LGP["vendor/libghostty-vt.patches.md"]
        PPP["vendor/portable-pty.patches.md"]
    end

    VT --> LGT
    PTY --> PP
    PP --> CMB
    LGP --> LGT
    PPP --> PP

    subgraph "Patches"
        P1["0001-control-conpty-loading.patch"]
        P3["0003-reject-malformed-windows-environments.patch"]
    end

    PPP --> P1
    PPP --> P3
    P1 --> PP
    P3 --> CMB
```

Sources: [vendor/libghostty-vt.patches.md:1-194](), [vendor/portable-pty.patches.md:1-176](), [vendor/portable-pty/src/cmdbuilder.rs:75-136]()

---

### Diagram 2: Windows ConPTY Packaging and Validation Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PKG["ConPTYRuntimeDownloader"]
        VAL["PEImageInspector"]
    end

    subgraph "CodeEntitySpace"
        SCRIPT["scripts/preview.py"]
        TEST["scripts/test_preview.py"]
        LOADER["vendor/portable-pty/src/win/psuedocon.rs"]
    end

    PKG --> SCRIPT
    VAL --> SCRIPT
    SCRIPT --> TEST

    subgraph "Functions"
        F1["preview_range_base()"]
        F2["reg_value_to_string()"]
    end

    SCRIPT --> F1
    CMB["vendor/portable-pty/src/cmdbuilder.rs"] --> F2
```

Sources: [vendor/portable-pty.patches.md:7-43](), [vendor/portable-pty/src/cmdbuilder.rs:75-136](), [scripts/preview.py:76-86](), [scripts/test_preview.py:85-117]()

---

# Sources

- [.agents/skills/herdr-pre-release-audit/references/pre-release-audit.md:1-76]()
- [scripts/preview.py:1-218]()
- [scripts/test_preview.py:1-171]()
- [scripts/test_vendor_portable_pty.py:22-122]()
- [vendor/libghostty-vt.patches.md:1-194]()
- [vendor/patches/portable-pty/0004-skip-directories-when-resolving-windows-programs.patch:16-37]()
- [vendor/portable-pty.patches.md:1-176]()
- [vendor/portable-pty/src/cmdbuilder.rs:75-136]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/mod.rs](src/api/mod.rs)
- [src/api/schema.rs](src/api/schema.rs)
- [src/cli.rs](src/cli.rs)
- [tests/api_ping.rs](tests/api_ping.rs)
- [tests/client_mode.rs](tests/client_mode.rs)
- [tests/cross_area.rs](tests/cross_area.rs)
- [tests/detach_reattach.rs](tests/detach_reattach.rs)
- [tests/multi_client.rs](tests/multi_client.rs)
- [tests/server_headless.rs](tests/server_headless.rs)
- [tests/support/mod.rs](tests/support/mod.rs)

</details>



Herdr's testing infrastructure is engineered to ensure the robustness and correctness of the client-server boundary, JSON-RPC API, and terminal session persistence through restarts and live handoff scenarios. It employs an approach blending unit testing with deep integration tests that spawn actual `herdr` binaries within isolated environments. This rigorous setup exercises real IPC mechanisms, terminal synchronization, and protocol interactions under authentic runtime conditions.

The test suite resides under the `tests/` directory and organizes tests by feature area and functionality, using a shared test support harness for process control and environment isolation.

For detailed technical depth on specific subsets, see the child pages:
- For API test suites, real server spin-ups, event subscriptions, and protocol guards, see [Integration and API Tests](#13.1).
- For multi-client coordination, cross-area persistence, headless server operation, surface-interest deltas, and live handoffs, see [Client and Server Tests](#13.2).

---

## Test Support Harness

The test support harness underpins all integration and end-to-end tests, offering critical lifecycle and isolation services:

- **Process Lifecycle Management:** Registers spawned PIDs globally to guarantee all child `herdr` server and client processes are terminated post-test, mitigating resource leakage even if tests fail or panic during execution [tests/support/mod.rs:29-55]().
- **Isolated Environment Setup:** Generates unique temporary directories per test execution that serve as isolated `XDG_CONFIG_HOME` and `XDG_RUNTIME_DIR` [tests/api_ping.rs:19-25](), [tests/support/mod.rs:70-81]().
- **Unix Socket and File Polling:** Provides utilities that block until expected Unix domain sockets or files appear, synchronizing test initiation with server readiness signals [tests/support/mod.rs:116-136]().
- **Message Framing and Binary Encoding:** Implements varint encoding, framing, and decoding routines to facilitate binary protocol testing reliably [tests/support/mod.rs:138-214]().

### Test Support Initialization and Process Isolation

```mermaid
graph TD
  subgraph "Test Execution"
    TestFunc["unique_test_dir"]
    UniqueDir["unique_test_dir()"]
  end
  subgraph "Support Module"
    RegRuntime["support::register_runtime_dir"]
    RegPid["support::register_spawned_herdr_pid"]
    StopProc["support::stop_spawned_herdr"]
  end
  subgraph "OS & Filesystem"
    RuntimeDir["XDG_RUNTIME_DIR"]
    ServerChild["portable_pty::Child"]
  end

  TestFunc --> UniqueDir
  UniqueDir --> RegRuntime
  RegRuntime --> RuntimeDir
  TestFunc --> ServerChild
  ServerChild --> RegPid
  TestFunc --> StopProc
  StopProc --> ServerChild
```

Sources: [tests/support/mod.rs:29-81](), [tests/api_ping.rs:19-52]()

---

## Integration and API Tests

Integration tests exercise the full JSON-RPC API exposed by the `herdr server`. They spawn the server binary with fresh configuration and runtime paths and communicate via the API socket (`HERDR_SOCKET_PATH`). The tests send JSON-encoded RPC requests over a Unix stream, validating responses and server event broadcasts.

Key mechanisms covered include:
- **Method Variant Coverage:** Every method of the API `Method` enumeration is tested across workspaces, tabs, panes, agents, and server controls [src/api/schema.rs:35-130]().
- **Event Subscription Verification:** Clients subscribe to server event streams through the `EventHub`, confirming asynchronous notifications [src/api/mod.rs:2-11](), [tests/api_ping.rs:164-214]().
- **Protocol Compatibility Guard:** Protocol versions are enforced and tested for compatibility [tests/api_ping.rs:59-75]().

For detailed flows and test implementations, see [Integration and API Tests](#13.1).

### Server Spawn and JSON-RPC Request Flow

```mermaid
graph TD
  subgraph "Test Code"
    SpawnHerdr["api_ping::spawn_herdr"]
    JsonReader["JsonLineReader::connect"]
  end

  subgraph "Process Core"
    HerdrServer["herdr server binary"]
    UnixSock["UnixStream socket"]
  end

  subgraph "API Subsystem"
    ReqStruct["schema::Request"]
    MethodEnum["schema::Method enum"]
    EventHub["api::EventHub"]
  end

  SpawnHerdr --> HerdrServer
  HerdrServer --> UnixSock
  JsonReader --> UnixSock
  UnixSock --> ReqStruct
  ReqStruct --> MethodEnum
  MethodEnum --> EventHub
```

Sources: [tests/api_ping.rs:89-214](), [src/api/schema.rs:35-41](), [src/api/mod.rs:2-11]()

---

## Client and Server Tests

This category addresses the interactive binary protocol relationship between the `herdr client` and `herdr server`. These tests verify multi-client synchronization, headless server operation, rendering deltas, and live PTY handoff mechanisms.

Highlights include:
- **Multi-Client Attach/Detach:** Spawning multiple client processes and verifying state synchronization across clients [tests/multi_client.rs:36-136]().
- **Live Handoff:** Server restarts and seamless live PTY descriptor handoff via `server.live_handoff` [src/api/schema.rs:48-48](), [tests/detach_reattach.rs:87-142]().
- **Headless Server Mode:** Validating server operation without an attached terminal UI [tests/server_headless.rs:101-143]().
- **Surface Interest & Deltas:** Assessing how clients receive pane surface updates and deltas [tests/client_mode.rs:85-150]().

For a thorough exploration, see [Client and Server Tests](#13.2).

### Client-Server Interaction and Multi-Client Management

```mermaid
graph LR
  subgraph "Test Suites"
    MultiClientTest["tests/multi_client.rs"]
    ClientModeTest["tests/client_mode.rs"]
    DetachTest["tests/detach_reattach.rs"]
  end

  subgraph "Helpers"
    SpawnServer["spawn_server"]
    SpawnClient["spawn_client"]
  end

  subgraph "Executables"
    ServerBin["herdr server"]
    ClientBin["herdr client"]
  end

  MultiClientTest --> SpawnServer
  MultiClientTest --> SpawnClient
  ClientModeTest --> SpawnServer
  DetachTest --> SpawnServer
  SpawnServer --> ServerBin
  SpawnClient --> ClientBin
```

Sources: [tests/multi_client.rs:78-136](), [tests/client_mode.rs:85-150](), [tests/detach_reattach.rs:87-142]()

---

## CLI Tests and Fixture Sessions

CLI tests validate proper command integration with the backend API by spawning client or server binaries with controlled environment variables and fixtures.

### Key Fixture and Environment Settings

| Fixture / Config | Purpose |
|-----------------|--------------------------------------------------------------------------|
| `HERDR_SOCKET_PATH` | Overrides the server API socket path to a unique test runtime directory |
| `onboarding = false` | Disables onboarding UI flow to prevent test hangs |
| `HERDR_DISABLE_SOUND` | Disables audio notifications during tests |
| `XDG_CONFIG_HOME` | Isolates config files to a fresh directory per test |
| `XDG_RUNTIME_DIR` | Isolates runtime and socket files uniquely per test |

Sources: [tests/api_ping.rs:118-155](), [tests/client_mode.rs:125-141]()

---

## Summary of Testing Files

| File | Responsibility |
|-----------------------------|-----------------------------------------------------------------------------------|
| `tests/api_ping.rs` | Core JSON-RPC API integration: method coverage, event subscriptions, protocol guard |
| `tests/client_mode.rs` | Thin client mode: binary protocol, rendering, input processing |
| `tests/multi_client.rs` | Multi-client attach/detach behavior and synchronization |
| `tests/detach_reattach.rs` | Session lifecycle: detach, reattach, live handoff |
| `tests/server_headless.rs` | Headless server mode tests |
| `tests/cross_area.rs` | End-to-end persistence flows and cross-area navigation |
| `tests/support/mod.rs` | Common test utilities: lifecycle management, directory isolation, socket polling |

Sources: [tests/api_ping.rs:1-218](), [tests/client_mode.rs:1-219](), [tests/multi_client.rs:1-207](), [tests/detach_reattach.rs:1-218](), [tests/server_headless.rs:1-213](), [tests/cross_area.rs:1-216](), [tests/support/mod.rs:1-215]()

---

# Page: Integration and API Tests

# Integration and API Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/next/api/herdr-api.schema.json](docs/next/api/herdr-api.schema.json)
- [src/api/mod.rs](src/api/mod.rs)
- [src/api/schema.rs](src/api/schema.rs)
- [src/api/schema/events.rs](src/api/schema/events.rs)
- [src/api/schema/panes.rs](src/api/schema/panes.rs)
- [src/api/schema/tests.rs](src/api/schema/tests.rs)
- [src/app/api/plugins/context.rs](src/app/api/plugins/context.rs)
- [src/cli.rs](src/cli.rs)
- [src/cli/pane.rs](src/cli/pane.rs)
- [src/integration/assets/codex/herdr-agent-state.ps1](src/integration/assets/codex/herdr-agent-state.ps1)
- [src/integration/assets/codex/herdr-agent-state.sh](src/integration/assets/codex/herdr-agent-state.sh)
- [tests/api_ping.rs](tests/api_ping.rs)
- [tests/cli/hooks.rs](tests/cli/hooks.rs)
- [tests/cli/panes.rs](tests/cli/panes.rs)

</details>



The `api_ping` test suite serves as the principal integration framework for validating the full JSON-RPC API functionality of a running `herdr` server. Unlike unit tests, this suite launches an actual server process, communicates over a Unix domain socket, and performs comprehensive end-to-end verification of request/response handling across all `Method` variants.

This page documents the implementation, data flow, and key components of these integration tests, covering real server spin-up, event subscription mechanics, CLI test suites, hook assertions, and protocol guard schema verification.

---

## Test Harness Architecture

The core harness implementation resides in `tests/api_ping.rs`. It manages launching the `herdr server` binary inside a pseudo-terminal session, ensuring test isolation with unique runtime and config directories per test run. Environment variables like `XDG_CONFIG_HOME`, `XDG_RUNTIME_DIR`, and `HERDR_SOCKET_PATH` are set to segregate state.

### Key Components

| Component | Code Entity | Responsibility |
|---|---|---|
| **Server Process** | `SpawnedHerdr` | Encapsulates a forked `herdr server` process spawned with a PTY pair from `portable_pty`. Automatically kills the child and reaps on drop. [tests/api_ping.rs:27-52]() |
| **IPC Reader** | `JsonLineReader` | Wraps a `UnixStream` connection at `HERDR_SOCKET_PATH` to send newline-delimited JSON requests and asynchronously read JSON responses with timeout and buffer management. [tests/api_ping.rs:164-216]() |
| **Unique Test Dir** | `unique_test_dir` | Creates per-test `/tmp/hapi-<pid>-<nano>` directories to guarantee distinct socket paths and filesystem isolation. [tests/api_ping.rs:19-25]() |
| **Global Lock** | `test_lock` | Provides a `Mutex` backed by a static `OnceLock` to serialize tests that may compete for shared resources like socket paths. [tests/api_ping.rs:59-64]() |

Sources: [tests/api_ping.rs:19-64](), [tests/api_ping.rs:27-52](), [tests/api_ping.rs:164-216]()

---

### Server Spawning Flow

The harness uses the compiled `herdr` binary executable path frozen at compile time via `env!("CARGO_BIN_EXE_herdr")`. It launches the command `herdr server` inside a PTY slave device, with controlled environment variables for config, runtime, and socket paths.

Title: "Server Spawning and Socket Connection Flow"
```mermaid
graph TD
    subgraph "TestHarnessHost"
        LCK["test_lock"] --> DIR["unique_test_dir"]
        DIR --> SPAWN["spawn_herdr_with_options"]
        SPAWN --> PTY["native_pty_system"]
        PTY --> CMD["CommandBuilder::new"]
        CMD --> ENV_SET["SetEnvVars"]
        ENV_SET --> CHILD["spawn_command"]
    end

    subgraph "HerdrServerProcess"
        CHILD --> INIT["ServerInitialization"]
        INIT --> BIND["UnixSocketBinding"]
    end

    BIND -.-> WAIT_SOCK["wait_for_socket"]
    WAIT_SOCK --> CONN["JsonLineReader::connect"]
```

Sources: [tests/api_ping.rs:59-161](), [tests/api_ping.rs:66-75]()

---

## API Protocol and Schema Verification

Integration tests validate every JSON-RPC API method variant defined in the `Method` enum from `src/api/schema.rs` and operations defined via macros `operations::define_operations!`. Additionally, protocol guard tests in `src/api/schema/tests.rs` ensure that generated schema artifacts stay in sync with the codebase definitions.

### Request/Response Lifecycle

1. **Socket Connection:** Tests instantiate a `JsonLineReader` connected over the Unix domain socket at `HERDR_SOCKET_PATH` [tests/api_ping.rs:170-176]().
2. **Request Sending:** The `send_line` method writes newline-delimited JSON payloads [tests/api_ping.rs:178-182]().
3. **Response Receiving:** `try_read_json_line` parses incoming lines into `serde_json::Value` [tests/api_ping.rs:189-215]().
4. **Validation:** Confirms responses match request IDs and expected result/error structures.

Sources: [src/api/schema.rs:45-130](), [tests/api_ping.rs:170-216](), [src/api/schema/tests.rs:48-180]()

---

## Event Subscriptions and Hook Testing

The API supports asynchronous event streaming via components like `EventHub` [src/api/mod.rs:9-9]() and subscriptions mapped in `src/api/subscriptions.rs`. Agent state shell hooks (e.g., `src/integration/assets/codex/herdr-agent-state.sh`) are tested using test suites like `tests/cli/hooks.rs`, which spin up a temporary `UnixListener` to intercept and assert emitted JSON-RPC requests (`pane.report_agent_session`).

Title: "Event Subscription Delivery Sequence"
```mermaid
sequenceDiagram
    participant Test as "api_ping"
    participant Reader as "JsonLineReader"
    participant Server as "EventHub"

    Test->>Reader: "Send subscription JSON request"
    Reader->>Server: "Write JSON + newline on UnixStream"
    loop Event Notifications
        Server-->>Reader: "Stream event JSON lines"
        Reader->>Reader: "Parse JSON line"
        alt Matches Subscription Filter
            Reader-->>Test: "Deliver matched event"
        else Mismatch
            Reader->>Reader: "Discard event and continue loop"
        end
    end
```

Sources: [tests/api_ping.rs:178-216](), [src/api/mod.rs:9-9](), [tests/cli/hooks.rs:53-125]()

---

## CLI Test Suites and Pane Operations

CLI command integration tests (such as `tests/cli/panes.rs`) exercise the user-facing command hierarchy implemented across `src/cli.rs` and `src/cli/pane.rs`. These suites spawn a server instance, invoke subcommands like `herdr workspace create`, `herdr pane run`, `herdr pane wait-output`, and `herdr pane read`, and assert correct exit codes and JSON outputs.

| Test File | Target Subcommands | Assertions & Behavior |
|---|---|---|
| `tests/cli/panes.rs` | `workspace create`, `pane close`, `pane run`, `pane wait-output`, `pane read` | Verifies lifecycle events, output matching within timeout limits, and workspace removal on last pane closure. [tests/cli/panes.rs:4-167]() |
| `tests/cli/hooks.rs` | Agent shell integration scripts | Asserts correct payload mapping for session initialization and ignores incompatible parent/cursor states. [tests/cli/hooks.rs:127-196]() |

Sources: [tests/cli/panes.rs:1-168](), [tests/cli/hooks.rs:1-196](), [src/cli/pane.rs:13-54]()

---

### Data Flow: JSON-RPC Request to State Mutation

Title: "JSON-RPC Request to State Mutation Pipeline"
```mermaid
graph LR
    subgraph "CodeEntities"
        JR["Request"] --> ME["Method"]
        ME --> ARM["ApiRequestMessage"]
        ARM --> RCUI["request_changes_ui"]
        RCUI --> APP["App Event Loop"]
        APP --> APPST["AppState Update"]
        APPST --> VR["Virtual Rendering Engine"]
    end

    subgraph "SystemExecution"
        JR -- "Encodes API action" --> ME
        ME -- "Wrapped with request ID" --> ARM
        ARM -- "Flags UI-changing methods" --> RCUI
        RCUI -- "Triggers event loop reaction" --> APP
        APP -- "Modifies application state" --> APPST
        APPST -- "Cascades changes to rendering system" --> VR
    end
```

Sources: [src/api/mod.rs:22-30](), [src/api/schema.rs:37-41]()

---

*End of "13.1 Integration and API Tests" wiki page.*

---

# Page: Client and Server Tests

# Client and Server Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/platform/linux/shutdown.rs](src/platform/linux/shutdown.rs)
- [src/platform/macos/launchd_spawn.rs](src/platform/macos/launchd_spawn.rs)
- [src/platform/macos/shutdown.rs](src/platform/macos/shutdown.rs)
- [src/protocol/render_ansi.rs](src/protocol/render_ansi.rs)
- [src/render_signal.rs](src/render_signal.rs)
- [src/server/handoff.rs](src/server/handoff.rs)
- [src/server/headless/bootstrap.rs](src/server/headless/bootstrap.rs)
- [src/server/headless/client_views.rs](src/server/headless/client_views.rs)
- [src/server/headless/lifecycle.rs](src/server/headless/lifecycle.rs)
- [src/server/headless/notifications.rs](src/server/headless/notifications.rs)
- [src/server/headless/render.rs](src/server/headless/render.rs)
- [src/server/headless/tests/mod.rs](src/server/headless/tests/mod.rs)
- [src/server/headless/tests/pane_move.rs](src/server/headless/tests/pane_move.rs)
- [src/server/pane_input.rs](src/server/pane_input.rs)
- [tests/cli/harness.rs](tests/cli/harness.rs)
- [tests/client_mode.rs](tests/client_mode.rs)
- [tests/cross_area.rs](tests/cross_area.rs)
- [tests/detach_reattach.rs](tests/detach_reattach.rs)
- [tests/live_handoff.rs](tests/live_handoff.rs)
- [tests/multi_client.rs](tests/multi_client.rs)
- [tests/server_headless.rs](tests/server_headless.rs)
- [tests/support/mod.rs](tests/support/mod.rs)

</details>



This section details the integration testing infrastructure used to verify the `herdr` client/server protocol, focusing on multi-client attach/detach flows, cross-area pane navigation, headless server operation, surface-interest validation, live handoff correctness, and shared test support module utilities. The test suites spawn real `herdr` server and client processes within pseudo-terminals (`portable_pty`) to simulate realistic terminal environments and achieve end-to-end coverage.

Sources: `[tests/client_mode.rs:1-25]()`, `[tests/multi_client.rs:1-23]`, `[tests/detach_reattach.rs:1-23]()`, `[tests/cross_area.rs:1-22]()`, `[tests/server_headless.rs:1-20]()`

---

## Shared Test Support Module

All integration and headless test suites depend on a shared `support` module located at `tests/support/mod.rs`. This module centralizes essential utilities for lifecycle management of spawned processes, socket communication, message framing and decoding, and concurrency control.

### Key Responsibilities

- **Process Registry:**  
  Maintains a thread-safe set of spawned `herdr` server and client process IDs (`PID_REGISTRY`) via a `OnceLock<Mutex<HashSet<u32>>>` for cleanup and orphan prevention `[tests/support/mod.rs:12-42]()`.
- **Runtime Directory Management:**  
  Manages runtime directories per test (`RUNTIME_DIR_REGISTRY`), marking ownership with PID files (`RUNTIME_OWNER_MARKER`) and ensuring post-test cleanup `[tests/support/mod.rs:13-90]()`.
- **Socket and File Wait Utilities:**  
  Implements functions like `wait_for_socket` and `wait_for_file` to block until Unix Domain Sockets or special socket files appear, coordinating synchronization with asynchronously spawned servers `[tests/support/mod.rs:116-136]()`.
- **Protocol Message Helpers:**  
  Encodes and decodes protocol varints (`encode_varint_u32`, `decode_varint_u32`), frames messages with length prefixes (`frame_message`), and decodes JSON-based server messages `[tests/support/mod.rs:138-215]()`.
- **Test Concurrency Lock:**  
  Provides global synchronization primitives via `OnceLock` to serialize test execution and avoid socket or temp directory collisions `[tests/support/mod.rs:12-16]()`.

### Diagram: Shared Test Support Module Responsibilities

```mermaid
graph LR
  A["PID_REGISTRY: OnceLock<Mutex<HashSet<u32>>>"]
  B["RUNTIME_DIR_REGISTRY: OnceLock<Mutex<HashSet<PathBuf>>>"]
  C["wait_for_socket(path: &Path, timeout: Duration)"]
  D["frame_message(payload: &[u8])"]
  E["client_shell_handshake(...)"]

  SupportModule["tests/support/mod.rs"]

  SupportModule --> A
  SupportModule --> B
  SupportModule --> C
  SupportModule --> D
  SupportModule --> E
```

Sources: `[tests/support/mod.rs:1-215]()`, `[tests/client_mode.rs:17-24]()`, `[tests/multi_client.rs:15-21]()`

---

## Headless Server Tests

The headless server test suite (`tests/server_headless.rs` and `src/server/headless/tests/mod.rs`) verifies the `herdr server` binary's capability to run in headless mode without a terminal UI. It validates socket creation, API responsiveness, server lifecycle management, and default sizing.

### Server Lifecycle and Socket Setup

- The test harness sets up isolated configuration and runtime directories `[tests/server_headless.rs:101-143]()`.
- It spawns the server process inside a pseudo-terminal (`portable_pty`), simulating a terminal environment while allowing headless operation `[tests/server_headless.rs:116-143]()`.
- The server initializes two sockets:
  - `herdr.sock`: a Unix domain socket exposing the JSON-RPC API `[tests/server_headless.rs:167]()`.
  - `herdr-client.sock`: a socket dedicated to client shell protocol connections `[tests/server_headless.rs:168]()`.
- The test suite validates socket file types (`is_socket()`) and tests API responsiveness via `ping_socket` `[tests/server_headless.rs:176-189]()`.
- Tests also verify that default headless dimensions (`headless_size`, `effective_size`) are correctly maintained even without connected clients `[src/server/headless/tests/mod.rs:190-200]()`.

### Diagram: Headless Server Socket Creation and Ping Validation

```mermaid
sequenceDiagram
  participant TestHarness
  participant ServerProcess
  participant FileSystem

  TestHarness->>FileSystem: "Create config and runtime directories"
  TestHarness->>ServerProcess: "Spawn herdr server process (PTY)"
  ServerProcess->>FileSystem: "Create herdr.sock and herdr-client.sock"
  TestHarness->>TestHarness: "wait_for_socket(herdr.sock)"
  TestHarness->>TestHarness: "wait_for_file(herdr-client.sock)"
  TestHarness->>ServerProcess: "Connect and send {\"method\": \"ping\"}"
  ServerProcess-->>TestHarness: "Respond with {\"result\":\"pong\"}"
  TestHarness->>ServerProcess: "Kill process"
  ServerProcess->>FileSystem: "Remove socket files"
```

Sources: `[tests/server_headless.rs:1-215]()`, `[src/server/headless/tests/mod.rs:58-200]()`

---

## Multi-Client and Detach/Reattach Tests

These tests verify `herdr`'s ability to manage multiple simultaneously attached clients, synchronize state across clients, and persist sessions across client detach and reattach sequences.

### Multi-Client Tests (`tests/multi_client.rs`)

- **Client Lifecycle and Synchronization:** Spawns multiple client processes connecting to a single server instance. Workspaces, tabs, and panes created by one client are verified to be visible in others `[tests/multi_client.rs:151-166]()`.
- **Protocol-Level Interaction:** Uses `ClientShell` protocol messages to attach, detach, focus tabs, and route inputs `[tests/multi_client.rs:168-180]()`.
- **Polling and Assertion Helpers:** Implements helper functions like `pane_contains` and `pane_text` to poll pane output until expected text appears `[tests/multi_client.rs:182-205]()`.

### Detach/Reattach Tests (`tests/detach_reattach.rs`)

- **Custom Configuration:** Launches the server with custom headless terminal sizes and disabled onboarding `[tests/detach_reattach.rs:24-35]()`.
- **Detach Flow:** Sends explicit detach commands to simulate client disconnection while keeping the server and PTY sessions alive `[tests/detach_reattach.rs:18-22]()`.
- **Reattach and State Replay:** Spawns a new client process that reconnects via the client socket, confirming that pane state and scrollback history are correctly replayed `[tests/detach_reattach.rs:1-142]()`.

### Diagram: Multi-Client Synchronization and Detach/Reattach Flow

```mermaid
sequenceDiagram
  participant ClientA
  participant ClientB
  participant Server
  participant PTY

  ClientA->>Server: "workspace.create('multi-client')"
  Server-->>ClientA: "workspace ID"
  Server-->>ClientB: "workspace update"

  ClientA->>Server: "pane.send_input('echo hello\n')"
  Server->>PTY: "forward input"
  PTY-->>Server: "output 'hello'"
  Server-->>ClientB: "pane update with 'hello'"

  ClientA->>Server: "send_detach()"
  Server->>ClientA: "disconnect OK"
  ClientB->>Server: "remains connected"

  ClientA (restarts)->>Server: "reattach"
  Server-->>ClientA: "replay pane state including 'hello'"
```

Sources: `[tests/multi_client.rs:1-207]()`, `[tests/detach_reattach.rs:1-142]()`, `[src/server/clients.rs:60-130]()`

---

## Live Handoff Tests

Live handoff tests (`tests/live_handoff.rs` and `src/server/handoff.rs`) validate transferring active terminal sessions—including states, metadata, and open PTY file descriptors—atomically from one running server instance to another with zero service interruption.

### Core Mechanisms

- **Handoff Manifest and State Snapshot:** Serializes session state into a `HandoffManifest` `[src/server/handoff.rs:1-50]()`.
- **File Descriptor Passing:** Transmits open PTY file descriptors over Unix domain sockets using `SCM_RIGHTS` ancillary data `[src/server/handoff.rs:25-30]()`.
- **Import Server Process:** Launches a new server instance with the `--handoff-import` flag `[src/server/headless/bootstrap.rs:8-32]()`. It awaits streams carrying the manifest and file descriptors.
- **Validation and Commit Protocol:** The import server validates descriptors, responds with a `validated` message, receives a `committed` message from the old server, and concludes with a `restored` message `[src/server/handoff.rs:141-200]()`.
- **Post-Handoff Policy Adjustment:** The test `completed_handoff_disables_only_old_server_session_persistence` verifies that the old server disables session persistence post-handoff to prevent conflict with the new server instance `[src/server/headless/tests/mod.rs:177-187]()`.

### Diagram: Live Handoff Data Flow

```mermaid
graph TD
  subgraph OldServer["Old Server (PID A)"]
    OManifest["HandoffManifest"]
    OPTY["Open PTY File Descriptors"]
  end

  subgraph NewServer["New Server (PID B)"]
    NImport["herdr server --handoff-import"]
  end

  OManifest -- "Send manifest JSON via UnixStream" --> NImport
  OPTY -- "Transfer PTYs via SCM_RIGHTS" --> NImport
  NImport -- "Send 'validated' message" --> OldServer
  OldServer -- "Send 'committed' message" --> NewServer
  NImport -- "Send 'restored' message" --> OldServer
```

Sources: `[tests/live_handoff.rs:1-176]()`, `[src/server/handoff.rs:1-120]()`, `[src/server/headless/tests/mod.rs:177-187]()`

---

## Cross-Area Pane Navigation Tests

The cross-area test suite (`tests/cross_area.rs`) exercises end-to-end flows across multiple subsystems: workspace creation, pane splitting, PTY command execution, environment variable propagation, and client shell topology reconciliation `[src/server/headless/client_views.rs:128-161]()`.

### Key Validation Points

- **Workspace and Pane Persistence:** Validates that workspaces and pane hierarchies created via JSON-RPC survive server restarts `[tests/cross_area.rs:1-216]()`.
- **Semantic Notifications:** Verifies that agent state transitions and notification toasts propagate correctly to connected client shells `[src/server/headless/notifications.rs:40-109]()`.
- **Path and Environment Inheritance:** Asserts that spawned PTY processes inherit custom environment overrides like `PATH` and test isolation flags `[tests/cross_area.rs:96-142]()`.

Sources: `[tests/cross_area.rs:1-216]()`, `[src/server/headless/client_views.rs:128-161]()`, `[src/server/headless/notifications.rs:40-109]()`

---

## Surface-Interest and Delta Tests

Headless server tests include dedicated test modules for surface-interest tracking and surface deltas (`src/server/headless/tests/surface_interest.rs`).

### Key Validation Points

- **Metadata Isolation:** Metadata-only client shells are isolated until surface activation (`ClientShellSurfaceSet` with `active: true`) `[src/server/headless/tests/surface_interest.rs:56-85]()`.
- **Blocked Input/Mutations:** Inactive surfaces reject pane input events and return `surface_inactive` errors for state-mutating API requests `[src/server/headless/tests/surface_interest.rs:94-125]()`.
- **Activated Streaming:** Once activated, the server streams `PaneSurface` frames matching the negotiated client size and revision bounds `[src/server/headless/tests/surface_interest.rs:146-182]()`.

Sources: `[src/server/headless/tests/mod.rs:10-12]()`, `[src/server/headless/tests/surface_interest.rs:1-189]()`, `[src/protocol/endpoint.rs:1-75]()`

---

## Diagrams Connecting Natural Language Concepts to Code Entities

### Diagram 1: Multi-Client Attach/Detach Testing — Natural Language ↔ Code Entities

```mermaid
graph LR
  TestHarness["Test Harness (Rust test)"]
  MultiClientRs["tests/multi_client.rs"]
  SpawnedHerdr["SpawnedHerdr struct"]
  ClientProcess["Client Process (PTY spawned)"]
  ServerProcess["Server Process (PTY spawned)"]
  ApiSocket["UnixSocket: HERDR_SOCKET_PATH"]
  ClientMessages["ClientShell protocol messages"]

  TestHarness --> MultiClientRs
  MultiClientRs --> SpawnedHerdr
  SpawnedHerdr --> ClientProcess
  SpawnedHerdr --> ServerProcess
  ClientProcess --> ApiSocket
  ServerProcess --> ApiSocket
  ClientProcess -- sends --> ClientMessages
  ServerProcess -- responds --> ClientMessages
```

Sources: `[tests/multi_client.rs:36-58]()`, `[tests/multi_client.rs:78-136]()`

### Diagram 2: Live Handoff Test Framework — Natural Language ↔ Code Entities

```mermaid
graph LR
  OldServerProcess["Old herdr server process"]
  NewServerProcess["New herdr server process (--handoff-import)"]
  HandoffManifestStruct["HandoffManifest struct"]
  send_fds_and_wait_restored["send_fds_and_wait_restored(...)"]
  run_handoff_import_server["run_handoff_import_server(...)"]
  receive["crate::server::handoff::receive(...)"]

  OldServerProcess -- sends manifest --> HandoffManifestStruct
  OldServerProcess -- spawns --> NewServerProcess
  NewServerProcess -- calls --> run_handoff_import_server
  OldServerProcess -- calls --> send_fds_and_wait_restored
  NewServerProcess -- calls --> receive
```

Sources: `[src/server/headless/bootstrap.rs:23-32]()`, `[src/server/handoff.rs:1-120]()`

---

# Page: Website and Documentation

# Website and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.zh-CN.md](README.zh-CN.md)
- [SPONSORS.md](SPONSORS.md)
- [assets/sponsors/terminal-trove.png](assets/sponsors/terminal-trove.png)
- [assets/sponsors/terminal-trove.svg](assets/sponsors/terminal-trove.svg)
- [docs/next/README.zh-CN.md](docs/next/README.zh-CN.md)
- [docs/next/website/src/content/docs/agent-skill.mdx](docs/next/website/src/content/docs/agent-skill.mdx)
- [docs/next/website/src/content/docs/index.mdx](docs/next/website/src/content/docs/index.mdx)
- [docs/next/website/src/content/docs/ja/agent-skill.mdx](docs/next/website/src/content/docs/ja/agent-skill.mdx)
- [docs/next/website/src/content/docs/ja/index.mdx](docs/next/website/src/content/docs/ja/index.mdx)
- [docs/next/website/src/content/docs/zh-cn/agent-skill.mdx](docs/next/website/src/content/docs/zh-cn/agent-skill.mdx)
- [docs/next/website/src/content/docs/zh-cn/index.mdx](docs/next/website/src/content/docs/zh-cn/index.mdx)
- [tests/cli/surface.rs](tests/cli/surface.rs)

</details>



The `herdr` project maintains a public presence through a marketing website and a comprehensive documentation system, both hosted at [herdr.dev](https://herdr.dev). These systems are implemented with modern web frameworks that mirror the terminal-native aesthetics of `herdr` and provide users and developers with accessible onboarding and in-depth resources.

This page offers a high-level overview of these two key components—the marketing site and the documentation pipeline—and links to dedicated child pages for detailed information on their architecture and implementation.

---

## Marketing Website

The marketing website at [herdr.dev](https://herdr.dev) serves as the primary entry point for users unfamiliar with or interested in `herdr`. It is built using **Astro**, a static site generator that integrates React-like components, and is styled with custom CSS that simulates terminal UI elements. This design choice aligns the website’s look and feel with the actual `herdr` TUI, creating an immediate visual connection for visitors [docs/next/website/src/content/docs/index.mdx:1-82]().

### Highlights

- **Terminal UI Simulation**: Through CSS and layout tricks, the site replicates terminal panes and UI elements such as colored status dots that represent the states of AI agents inside `herdr` [README.zh-CN.md:28-36]().
- **Sponsors Integration**: Backers and gold sponsors are explicitly recognized via structured markdown listings and asset references [SPONSORS.md:1-67]().
- **Comparison and Guides**: Provides clear paths for users transitioning from other multiplexers or discovering terminal-based workflows for the first time [docs/next/website/src/content/docs/index.mdx:19-32]().

### Marketing Website Overview Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MarketingSite"]
        B["ThemeAndSponsors"]
        C["AgentSkills"]
    end

    subgraph "Code Entity Space"
        A --> D1["docs/next/website/src/content/docs/index.mdx"]
        B --> D2["SPONSORS.md"]
        C --> D3["docs/next/website/src/content/docs/agent-skill.mdx"]
    end
```
Sources: `[docs/next/website/src/content/docs/index.mdx:1-82](), [SPONSORS.md:1-67](), [docs/next/website/src/content/docs/agent-skill.mdx:1-65]()`

For implementation details, component breakdown, and theming internals, see the child page [Marketing Website](#14.1).

Sources: `[docs/next/website/src/content/docs/index.mdx:1-82](), [SPONSORS.md:1-67](), [README.zh-CN.md:1-85]()`

---

## Documentation System

`herdr`'s documentation is built on **Starlight**, an Astro-based Markdown/MDX framework designed for modern static documentation sites. This system supports versioning, localization, and structured navigation across multiple locales [docs/next/website/src/content/docs/ja/agent-skill.mdx:1-65](), [docs/next/website/src/content/docs/zh-cn/agent-skill.mdx:1-65]().

### Highlights

- **Starlight Core Features**: Provides rich navigation components, search indexing, and responsive page layouts through Astro components [docs/next/website/src/content/docs/index.mdx:1-82]().
- **Localization Support**: Documentation is localized into English (default), Japanese (`ja`), and Simplified Chinese (`zh-cn`) [docs/next/website/src/content/docs/ja/agent-skill.mdx:1-65](), [docs/next/website/src/content/docs/zh-cn/agent-skill.mdx:1-65]().
- **Agent Skill & Guides**: Bundles reusable agent instructions such as `SKILL.md` integrations for coding agents operating inside `herdr` panes [docs/next/website/src/content/docs/agent-skill.mdx:1-65]().

### Documentation Architecture Diagram

```mermaid
graph LR
    subgraph "Docs Pipeline"
        MD["MarkdownSource"] --> ASTRO["AstroStarlightBuild"]
        ASTRO --> HTML["StaticHtmlOutput"]
    end

    subgraph "Code Entities"
        MD --- D1["docs/next/website/src/content/docs/index.mdx"]
        ASTRO --- D2["docs/next/website/src/content/docs/agent-skill.mdx"]
        HTML --- D3["docs/next/website/src/content/docs/ja/agent-skill.mdx"]
    end
```
Sources: `[docs/next/website/src/content/docs/index.mdx:1-82](), [docs/next/website/src/content/docs/agent-skill.mdx:1-65](), [docs/next/website/src/content/docs/ja/agent-skill.mdx:1-65]()`

For a detailed explanation of the staging scripts, localization mechanisms, versioning, and troubleshooting, consult the child page [Documentation Pipeline](#14.2).

Sources: `[docs/next/website/src/content/docs/ja/agent-skill.mdx:1-65](), [docs/next/website/src/content/docs/zh-cn/agent-skill.mdx:1-65](), [docs/next/website/src/content/docs/agent-skill.mdx:1-65]()`

---

By keeping the marketing website and documentation system distinct but aligned in design and content, `herdr` ensures that:

- New users encounter an engaging, thematically familiar UI on the homepage that clearly demonstrates the product’s value.
- Power users and developers gain access to comprehensive, versioned, and localized documentation with advanced tooling for multi-language support.

For full technical details and implementation specifics, please refer to the child pages:

- **Marketing Website:** [Marketing Website](#14.1)  
- **Documentation Pipeline:** [Documentation Pipeline](#14.2)

---

# Page: Marketing Website

# Marketing Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.zh-CN.md](README.zh-CN.md)
- [SPONSORS.md](SPONSORS.md)
- [assets/sponsors/terminal-trove.png](assets/sponsors/terminal-trove.png)
- [assets/sponsors/terminal-trove.svg](assets/sponsors/terminal-trove.svg)
- [docs/next/README.zh-CN.md](docs/next/README.zh-CN.md)
- [docs/next/website/src/content/docs/agent-skill.mdx](docs/next/website/src/content/docs/agent-skill.mdx)
- [docs/next/website/src/content/docs/index.mdx](docs/next/website/src/content/docs/index.mdx)
- [docs/next/website/src/content/docs/ja/agent-skill.mdx](docs/next/website/src/content/docs/ja/agent-skill.mdx)
- [docs/next/website/src/content/docs/ja/index.mdx](docs/next/website/src/content/docs/ja/index.mdx)
- [docs/next/website/src/content/docs/zh-cn/agent-skill.mdx](docs/next/website/src/content/docs/zh-cn/agent-skill.mdx)
- [docs/next/website/src/content/docs/zh-cn/index.mdx](docs/next/website/src/content/docs/zh-cn/index.mdx)
- [tests/cli/surface.rs](tests/cli/surface.rs)

</details>



The marketing website for herdr (`herdr.dev`) is built using Astro, a modern static site generator, integrated deeply with the Starlight documentation system. Its primary functions are to showcase the herdr terminal multiplexer with rich front-end features including a CSS-based TUI simulation, a detailed product comparison page, live stats displays, multiple theme support with a switcher, sponsor recognition, and a custom Remark plugin for Markdown link rewriting.

---

## Purpose and Scope

This section describes the internal architecture, data flows, and key technical implementation details of the herdr marketing website. It covers how the site visually simulates terminal UI with CSS, supports interactive theme toggling, integrates with GitHub for live star counts, renders localized technical documentation via Starlight, and manages consistent Markdown link rewriting via a custom plugin.

Sources: `docs/next/website/src/content/docs/index.mdx:1-83`

---

## System Architecture and Data Flow

The herdr marketing site is implemented primarily as an Astro static site with client-side enhancements for state persistence and theme switching. Documentation pages are rendered via Starlight, which supports multi-language content and interactive search.

### Component and Page Hierarchy

```mermaid
graph TD
    MarketingLayout["MarketingLayout.astro"] --> SiteLayout["SiteLayout.astro"]
    SiteLayout --> HomePage["index.html"]
    SiteLayout --> ComparePage["compare.astro"]
    SiteLayout --> BlogPostPage["blogSlug.astro"]
    StarlightLayout["StarlightLayout"] --> DocsPage["docsIndex.mdx"]
    SiteLayout --> Navigation["hdNavComp"]
    SiteLayout --> ThemeSwitcherComp["modeComp"]
    SiteLayout --> GroundScript["herdrGroundScript"]
    BlogPostPage --> AuthorCardComp["AuthorCard.astro"]
    StarlightLayout --> RewriteLinksPlugin["rewriteHerdrLinksPlugin"]
```
*Figure 1: Component Hierarchy Bridging Page Layouts to Code Entities.*

Sources: `docs/next/website/src/content/docs/index.mdx:1-83`, `SPONSORS.md:1-68`

---

## Key Features

### 1. CSS TUI Simulation

The site simulates herdr's terminal user interface using only CSS and HTML, producing a stylized terminal look that matches the desktop application's interface:

- **Palette Switching:** Multiple terminal color palettes (e.g., Catppuccin, Tokyo Night, Nord, Dracula) are implemented with CSS custom properties scoped under `html[data-palette=...]`.
- **Theme Switcher:** Client-side JavaScript listens for user theme selection and sets the `data-palette` and `data-mode` attributes on the `<html>` element accordingly.
- **Persistence:** The selected theme and mode are persisted across page loads using `localStorage` via a global object named `window.herdrGround`.
- **Flicker-Free Experience:** A small inline script runs on initial page load to apply the last saved palette early, avoiding FOUC (Flash of Unstyled Content).

| Palette      | Sample CSS Variable       | Example Value (Dark Mode) |
|--------------|---------------------------|---------------------------|
| Tokyo Night  | `--bg`                    | `#1a1b26`                 |
| Catppuccin   | `--accent`                | `#89b4fa`                 |
| Dracula      | `--green`                 | `#50fa7b`                 |
| Nord         | `--red`                   | `#bf616a`                 |

Sources: `SPONSORS.md:1-68`

---

### 2. Live GitHub Stars and Metrics

The marketing site integrates live GitHub star counts and usage statistics into the UI:

- During the Astro build process, a script fetches the current number of stars from the GitHub API or caches it in R2 storage.
- The star count and relevant stats are injected as attributes (`data-stars`) or state into components such as the navigation bar and hero section.
- This embedding is static at build time but appears dynamic to visitors.

Sources: `README.zh-CN.md:1-86`

---

### 3. Documentation with Starlight

- Documentation is rendered inside the site using the Starlight system, supporting multiple locales (English, Japanese, Simplified Chinese).
- The site uses customized Astro components that override Starlight's UI elements (`Banner.astro`, `Head.astro`, `Header.astro`, `Search.astro`, and `Sidebar.astro`) to maintain consistent branding and user experience.
- A client-side script detects user locale preferences for redirecting to the correct localized documentation.
- Starlight outputs `llms.txt` files to provide AI tools context data for the documentation content.

Sources: `docs/next/website/src/content/docs/index.mdx:1-83`, `docs/next/website/src/content/docs/ja/index.mdx:1-83`, `docs/next/website/src/content/docs/zh-cn/index.mdx:1-83`

---

### 4. `rewriteHerdrLinks` Remark Plugin

This custom Markdown Remark plugin is integrated during the Markdown preprocessing in Astro:

- **Purpose:** Rewrite repository-relative docs and source links to proper internal documentation routes or external GitHub blob URLs.
- **Behavior:**  
  - Known doc files like `CONFIGURATION.md` are remapped to friendly internal paths such as `/docs/configuration/`.
  - Source file references starting with `src/`, `scripts/`, or `assets/` are replaced with absolute GitHub blob URLs referencing the `master` branch.
  - Unrecognized or external links are left unchanged.

```mermaid
graph TD
    MarkdownLinks["MarkdownASTNodes"] --> rewriteHerdrLinksPlugin["rewriteHerdrLinksPlugin"]
    rewriteHerdrLinksPlugin --> KnownDocs{"IsKnownDocFile"}
    KnownDocs -->|Yes| InternalDocRewrite["RewriteToDocsPath"]
    KnownDocs -->|No| SourceFileCheck{"StartsWithSrcOrAssets"}
    SourceFileCheck -->|Yes| GitHubBlobRewrite["RewriteToGitHubBlobURL"]
    SourceFileCheck -->|No| PassThrough["LeaveUnchanged"]
```
*Figure 2: Remark Plugin Control Flow Bridging Markdown Processing to Code Entities.*

Sources: `docs/next/website/src/content/docs/agent-skill.mdx:1-68`

---

### 5. Compare Page

The `/compare` route offers a technical feature comparison matrix between herdr and other terminal multiplexer tools:

- It emphasizes herdr's architectural uniqueness: owning the PTY, live agent states (`blocked`, `working`, `done`, `idle`), API automation surface, and runtime model.
- The matrix is statically defined in HTML/CSS inside the Astro page component, augmented by styling to highlight features and differences.

Sources: `docs/next/website/src/content/docs/index.mdx:1-83`

---

### 6. Blog System and Author Attribution

The blog subsystem uses Astro Content Layer with a custom schema definition:

- Markdown blog posts are hydrated and rendered via `blogSlug.astro`.
- The author's profile, social links, and avatar are presented via an `AuthorCard.astro` component.
- The blog layout includes client-side logic using an Intersection Observer to highlight the active Table of Contents entry while scrolling.

Sources: `docs/next/website/src/content/docs/index.mdx:1-83`

---

### 7. Sponsors Integration

- Sponsor acknowledgment is handled by statically listing past sponsors in `SPONSORS.md` [SPONSORS.md:1-67]().
- Sponsor logos and URLs (such as Terminal Trove [SPONSORS.md:10-10]()) appear on the marketing site.
- Sponsorship program is marked currently closed to new sponsors [SPONSORS.md:3-3]().
- Logo assets are provided in PNG [assets/sponsors/terminal-trove.png:1-4]() and SVG [assets/sponsors/terminal-trove.svg:1-5]() formats.

Sources: `SPONSORS.md:1-68`, `assets/sponsors/terminal-trove.svg:1-5`

---

## Summary

The herdr marketing website is a production-ready, static site primarily generated via Astro, incorporating client-side theme management and persisted state to simulate the herdr terminal UI through CSS. It dynamically enriches its content with live GitHub star data fetched at build time, utilizes Starlight for multilingual documentation rendering, and integrates a custom Markdown Remark plugin to maintain correct cross-links. The site also presents a detailed feature comparison, blog content with authorship info, and sponsor recognition assets.

Sources: `SPONSORS.md:1-68`, `README.zh-CN.md:1-86`

---

# Page: Documentation Pipeline

# Documentation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distribution/latest.json](distribution/latest.json)
- [docs/next/website/src/content/docs/ja/troubleshooting.mdx](docs/next/website/src/content/docs/ja/troubleshooting.mdx)
- [docs/next/website/src/content/docs/troubleshooting.mdx](docs/next/website/src/content/docs/troubleshooting.mdx)
- [docs/next/website/src/content/docs/zh-cn/troubleshooting.mdx](docs/next/website/src/content/docs/zh-cn/troubleshooting.mdx)
- [docs/preview/website/src/content/docs/cli-reference.mdx](docs/preview/website/src/content/docs/cli-reference.mdx)
- [docs/preview/website/src/content/docs/ja/cli-reference.mdx](docs/preview/website/src/content/docs/ja/cli-reference.mdx)
- [docs/preview/website/src/content/docs/ja/persistence-remote.mdx](docs/preview/website/src/content/docs/ja/persistence-remote.mdx)
- [docs/preview/website/src/content/docs/persistence-remote.mdx](docs/preview/website/src/content/docs/persistence-remote.mdx)
- [docs/preview/website/src/content/docs/zh-cn/cli-reference.mdx](docs/preview/website/src/content/docs/zh-cn/cli-reference.mdx)
- [docs/preview/website/src/content/docs/zh-cn/persistence-remote.mdx](docs/preview/website/src/content/docs/zh-cn/persistence-remote.mdx)
- [docs/preview/website/src/data/config-reference.json](docs/preview/website/src/data/config-reference.json)
- [docs/versions/0.9.3/website/src/content/docs/add-herdr-support.mdx](docs/versions/0.9.3/website/src/content/docs/add-herdr-support.mdx)
- [docs/versions/0.9.3/website/src/content/docs/agents.mdx](docs/versions/0.9.3/website/src/content/docs/agents.mdx)
- [docs/versions/0.9.3/website/src/content/docs/ja/add-herdr-support.mdx](docs/versions/0.9.3/website/src/content/docs/ja/add-herdr-support.mdx)
- [docs/versions/0.9.3/website/src/content/docs/ja/agents.mdx](docs/versions/0.9.3/website/src/content/docs/ja/agents.mdx)
- [docs/versions/0.9.3/website/src/content/docs/zh-cn/add-herdr-support.mdx](docs/versions/0.9.3/website/src/content/docs/zh-cn/add-herdr-support.mdx)
- [docs/versions/0.9.3/website/src/content/docs/zh-cn/agents.mdx](docs/versions/0.9.3/website/src/content/docs/zh-cn/agents.mdx)
- [docs/versions/0.9.5/website/src/content/docs/add-herdr-support.mdx](docs/versions/0.9.5/website/src/content/docs/add-herdr-support.mdx)
- [docs/versions/0.9.5/website/src/content/docs/agent-automation.mdx](docs/versions/0.9.5/website/src/content/docs/agent-automation.mdx)
- [docs/versions/0.9.5/website/src/content/docs/agent-skill.mdx](docs/versions/0.9.5/website/src/content/docs/agent-skill.mdx)
- [docs/versions/0.9.5/website/src/content/docs/agents.mdx](docs/versions/0.9.5/website/src/content/docs/agents.mdx)
- [docs/versions/manifest.json](docs/versions/manifest.json)

</details>



The documentation pipeline manages the lifecycle of herdr's technical documentation, ensuring consistent synchronization with software releases, multi-language support, version archiving, and preview capabilities. It includes tooling for staging upcoming docs, promoting releases, localization, preparation scripts for the documentation website, and troubleshooting guidance.

---

## Documentation Staging and Promotion

Herdr uses a "Next-Staging" approach for documentation. All upcoming documentation work is done in a staging directory `docs/next/`, while the main `website/src/content/docs/` directory reflects the current stable release.

### Staging Area (`docs/next/`)

The primary authoring area for new or updated docs is:

```
docs/next/website/src/content/docs/
```

This mirrors the production website's content layout and facilitates writing docs in parallel with code changes. The preparation script later processes these for preview and release.

### Promotion on Release

When a new release tag (e.g. `v1.0.0`) is created, the version script snapshots the staged docs at the tag commit, and archives an immutable copy under:

```
docs/versions/<version>/
```

This preserves stable historical docs per release [scripts/docs/versions.integration.test.ts:22-58](). The script also updates the version manifest JSON at:

```
docs/versions/manifest.json
```

which tracks all released versions, their git commits, tags, and doc source locations [scripts/docs/versions.integration.test.ts:50-60]().

Simultaneously, the staged docs (`docs/next/`) become the live current docs when a release channel is set to use snapshot documentation as a stable source.

### Diagram: Release Promotion Pipeline Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        Release["PublishReleasev1_0_0"]
        Archive["ArchiveOldDocumentation"]
    end

    subgraph "Code Entity Space"
        DV_Script["versions.mjs"]
        Versions_Manifest["docs/versions/manifest.json"]
        SnapshotTag["snapshotTag()"]
        PromoteDocs["publishCommand()"]
        
        Release --> PromoteDocs
        PromoteDocs --> SnapshotTag
        SnapshotTag -->|writes| Versions_Manifest
    end

    style Release stroke-dasharray: 5 5
    style Archive stroke-dasharray: 5 5
```

Sources: [scripts/docs/versions.integration.test.ts:22-58]()

---

## Documentation Preparation Pipeline

The preparation scripts automate shaping markdown documentation into the form required by the Astro site generator and verifying preview integrity.

### Key Functions and Flows

- **`snapshot` and `check` commands**: Managed via preview and version integration tests to validate snapshot exactness and reject snapshot drift [scripts/docs/preview.integration.test.ts:25-48]().
- **Recursive Content Copying**: Recursively copies directory trees, rewriting Markdown files on the fly to adjust internal links and set metadata.
- **Edit URLs**: The "Edit this page" button URLs are dynamically set for each doc locale and version using generated Git branch or tag links.

### Diagram: Documentation Preparation Data Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserAction["RunDocumentationBuild"]
        PublishTarget["DeployAstroWebsite"]
    end

    subgraph "Code Entity Space"
        NextDocs["docs/next/website/src/content/docs/"]
        StableDocs["website/src/content/docs/"]
        VerManifest["docs/versions/manifest.json"]
        PreviewTest["preview.integration.test.ts"]
        PublicDocs["website/public/docs/"]

        NextDocs --> PreviewTest
        StableDocs --> PreviewTest
        VerManifest --> PreviewTest
        PreviewTest --> PublicDocs
    end

    UserAction --> PreviewTest
    PublicDocs --> PublishTarget

    style UserAction stroke-dasharray: 5 5
    style PublishTarget stroke-dasharray: 5 5
```

Sources: [scripts/docs/preview.integration.test.ts:25-48]()

---

## Version Archiving and Localization

Herdr maintains archived immutable snapshots of docs for all official releases, enabling users to browse docs tailored to their version.

### Storage of Version Snapshots

Version snapshots reside under:

```
docs/versions/<version>/
```

Each contains a full copy of website and documentation source at the release commit, preserved read-only.

The master version manifest at `docs/versions/manifest.json` indexes these versions for version selection on the UI [scripts/docs/versions.integration.test.ts:50-60]().

### Localization Strategy

Herdr supports multiple locales, each mirroring the English source structure:
- English (root)
- Japanese (`docs/ja/`)
- Simplified Chinese (`docs/zh-cn/`)

Translation checks verify the presence of matching localized markdown files and heading structure alignment to avoid stale or divergent info.

Sources: [scripts/docs/versions.integration.test.ts:50-60]()

---

## LLM and Search Documentation Preparation

The pipeline additionally generates specialized doc bundles for AI consumption and search engines.

### LLM Documentation Files

Key LLM doc files are produced using standardized formats:
- **`llms.txt`**: Stable index file with links only to stable docs.
- **`llms-full.txt`**: Complete set of pages including preview and archived versions for contextual AI.

### Build Validation and SEO

Validation scripts ensure:
- Stable docs allow crawler indexing; preview and snapshot docs disallow indexing and following.
- Sitemaps include only canonical stable URLs.
- Version selector UI elements are properly populated without duplicates.

Sources: [scripts/docs/versions.integration.test.ts:22-123]()

---

## Troubleshooting Documentation Issues

If you encounter problems related to documentation builds, versions, or missing localization:

- Check your installed herdr version and status:
  ```bash
  herdr -V
  herdr status
  ```
- Inspect logs under your config directory (`~/.config/herdr/`):
  - `herdr.log`
  - `herdr-client.log`
  - `herdr-server.log`
- Use `HERDR_LOG=herdr=debug` to enable detailed logging.
- Typical issues include stale docs after a release, missing localized content, or broken links in version snapshots.
- Use tools like `versions.mjs` check and publish commands to detect and correct snapshot drift or consistency errors [scripts/docs/versions.integration.test.ts:60-120]().

Sources: [docs/next/website/src/content/docs/troubleshooting.mdx:1-120](), [docs/next/website/src/content/docs/ja/troubleshooting.mdx:1-120](), [docs/next/website/src/content/docs/zh-cn/troubleshooting.mdx:1-120](), [scripts/docs/versions.integration.test.ts:60-120]()

---

# Summary

The herdr documentation pipeline enables a controlled, automated, and localized documentation lifecycle through:
- Parallel authoring in a next-stage staging directory (`docs/next/`).
- Automated snapshotting for stable version archiving upon releases.
- Preparation and rewriting for preview and live sites.
- Cross-language localization with parity checks.
- Generation of AI- and SEO-friendly docs.
- Built-in validation tooling to maintain docs integrity.
- Clear diagnostics and troubleshooting guidance.

Sources: [scripts/docs/versions.integration.test.ts:1-145](), [scripts/docs/preview.integration.test.ts:1-98]()

---

# Code Reference Summary

| Component | Description | Code Location |
|---|---|---|
| Docs Staging Directory | Authoring next-release docs | `docs/next/website/src/content/docs/` |
| Docs Promotion Tests | Tag snapshot & version manifest validation | `scripts/docs/versions.integration.test.ts` |
| Preview Snapshot Tests | Snapshot selection and drift rejection | `scripts/docs/preview.integration.test.ts` |
| Troubleshooting Docs | Markdown docs in English, Japanese, Chinese | `docs/next/website/src/content/docs/troubleshooting.mdx` |

Sources: [scripts/docs/versions.integration.test.ts:1-50](), [scripts/docs/preview.integration.test.ts:1-40]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [distribution/agent-detection/claude.toml](distribution/agent-detection/claude.toml)
- [distribution/agent-detection/codex.toml](distribution/agent-detection/codex.toml)
- [distribution/agent-detection/pi.toml](distribution/agent-detection/pi.toml)
- [src/app/mod.rs](src/app/mod.rs)
- [src/app/state.rs](src/app/state.rs)
- [src/config.rs](src/config.rs)
- [src/config/keybinds.rs](src/config/keybinds.rs)
- [src/config/model.rs](src/config/model.rs)
- [src/config/sound.rs](src/config/sound.rs)
- [src/detect/manifest.rs](src/detect/manifest.rs)
- [src/detect/manifest/tests.rs](src/detect/manifest/tests.rs)
- [src/detect/manifests/claude.toml](src/detect/manifests/claude.toml)
- [src/detect/manifests/codex.toml](src/detect/manifests/codex.toml)
- [src/detect/manifests/pi.toml](src/detect/manifests/pi.toml)
- [src/detect/mod.rs](src/detect/mod.rs)
- [src/main.rs](src/main.rs)
- [src/pane.rs](src/pane.rs)
- [src/pane/terminal.rs](src/pane/terminal.rs)
- [src/server/render_stream.rs](src/server/render_stream.rs)
- [src/terminal/runtime.rs](src/terminal/runtime.rs)
- [src/ui.rs](src/ui.rs)
- [src/ui/panes.rs](src/ui/panes.rs)

</details>



## Purpose and Scope

This page defines codebase-specific terms, technical jargon, abbreviations, and domain concepts used throughout the `herdr` codebase (`https://github.com/herdrdev/herdr`). It serves as an authoritative reference for engineers mapping high-level system concepts and natural language descriptions to concrete code entities, structs, and modules.

Sources: [src/app/mod.rs:1-10](), [src/main.rs:1-10]()

---

## Core Domain Entities

The following terms describe the primary abstractions used to organize user interface layouts, execution contexts, and persistent state.

| Term          | Definition                                                                                                                   | Primary Code Entity                         |
|---------------|------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------|
| **Workspace** | The top-level container for a collection of tabs. Workspaces can be named and are often associated with a specific Git worktree for context grouping. | `Workspace` struct [src/app/state.rs:26-27]() |
| **Tab**       | A logical grouping of panes within a workspace. Only one tab is visible at a time in each workspace. Internally, tabs manage pane layouts using a Binary Space Partitioning (BSP) tree. | `Workspace` struct / workspace management [src/app/state.rs:26-27]() |
| **Pane**      | A single terminal instance or plugin view running inside the layout. Panes are arranged inside tabs using BSP layout trees and maintain terminal runtime state. | `PaneId` [src/app/state.rs:7-8]() |
| **Agent**     | An AI coding assistant process detected and managed within a pane. Agents have states such as idle, working, and blocked, which are tracked for UI updates and notifications. | `Agent` enum [src/detect/mod.rs:43-68](), `AgentState` enum [src/detect/mod.rs:9-20]() |
| **Session**   | Represents the full persistent application state including workspaces, tabs, panes, agents, plugins, and configuration. This state is saved to and restored from disk snapshots. | `AppState` struct [src/app/state.rs:34-1522]() |

Sources: [src/app/state.rs:7-27](), [src/detect/mod.rs:9-68]()

---

## System Architecture Mapping

The following diagram links natural language subsystem concepts to their concrete code representations, bridging documentation and implementation.

### Natural Language to Code Entity Space: Core Orchestration

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AL["ApplicationLoop"]
        SM["StateManagement"]
        TE["TerminalEngine"]
    end

    subgraph "CodeEntitySpace"
        AL --> AL_mod["App struct - src/app/mod.rs:105-170"]
        SM --> AS["AppState struct - src/app/state.rs:34-1523"]
        SM --> PL["Palette struct - src/app/state.rs:34-74"]
        TE --> TR["TerminalRuntimeRegistry - src/app/mod.rs:108"]
    end
```

Sources: [src/app/mod.rs:105-170](), [src/app/state.rs:34-74]()

---

## Technical Terms & Jargon

### Headless Server & Client Protocol

- **Headless Server**  
  A server mode running `herdr`'s event loop without attaching to a real terminal UI. It manages application state, session restoration, and PTYs, listens on sockets for JSON-RPC API requests, renders to a virtual buffer, and streams frames to connected thin clients.  
  Implementation: Managed via application orchestration in `src/app/mod.rs:105-170` and server modules.

- **Live Handoff**  
  A zero-downtime upgrade mechanism that transfers active PTYs and sockets from one server instance to another using Unix socket file descriptor passing (`SCM_RIGHTS`), enabling seamless process replacement.  
  Coordinated via application policy settings [src/app/mod.rs:73-103]().

- **Protocol Guard**  
  Negotiation and validation logic ensuring client-server protocol version compatibility during initial handshake to prevent communication desynchronization.  
  Managed across IPC and protocol modules [src/main.rs:45-46]().

Sources: [src/app/mod.rs:73-170](), [src/main.rs:45-46]()

---

### Terminal & Graphics

- **Ghostty VT Engine**  
  Virtual terminal emulator engine integrated via FFI/bindings (such as `ghostty-vt`) to handle parsing VT escape sequences, grid management, cursor states, and input encoding.  
  Referenced in main module imports [src/main.rs:26]() and Cargo dependencies [Cargo.toml:1-11]().

- **Kitty Graphics Protocol**  
  High-fidelity terminal image rendering protocol supported by compatible outer terminals, managed via graphics caching and placement/clipping mechanisms.  
  Implemented in graphics submodules [src/main.rs:31]() and UI view calculations [src/ui.rs:52-73]().

- **OSC (Operating System Command)**  
  Terminal escape sequences used to communicate window titles, working directories, hyperlinks, theme colors, and capability fallbacks.  
  Handled across terminal utility modules [src/main.rs:56-60]().

- **PTY (Pseudo-Terminal)**  
  Kernel abstraction simulating terminal devices, on which shell or agent processes run inside panes. Herdr uses `portable-pty` and manages asynchronous execution.  
  Configured via process management [src/main.rs:46]() and terminal runtimes [src/terminal/runtime.rs:17-115]().

Sources: [src/main.rs:26-60](), [src/terminal/runtime.rs:17-115](), [src/ui.rs:52-73]()

---

### Agent Integration

- **Screen Heuristics**  
  Pattern matching against a pane's visible text output to infer agent state without dedicated integration hooks. The engine scans tail buffer content for prompt markers, spinners, or interactive indicators.  
  Implemented in agent detection submodules [src/detect/mod.rs:1-5]().

- **Manifest**  
  TOML rule files defining detection heuristics, patterns, and invariants for AI agents. Manifests support hot-reloading and remote update checking.  
  Handled by manifest modules [src/detect/mod.rs:6-7]().

- **Agent Resume Plan**  
  Tracking agent session metadata to resume conversations or state automatically after reloads or reconnects.  
  Handled in the agent resume subsystem [src/app/mod.rs:7]().

Sources: [src/app/mod.rs:7](), [src/detect/mod.rs:1-8]()

---

## Natural Language to Code Entity Space: Agent Lifecycle

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AD["AgentDetection"]
        AI["AgentIntegration"]
        AS["AgentStateTracking"]
    end

    subgraph "CodeEntitySpace"
        AD --> DET["detect module - src/detect/mod.rs:1-21"]
        AI --> MAN["Manifest module - src/detect/manifest.rs"]
        AS --> AST["AgentState enum - src/detect/mod.rs:9-20"]
    end
```

Sources: [src/detect/mod.rs:1-20]()

---

## Abbreviations Reference

| Abbreviation | Full Term               | Context / Explanation                                                           |
|--------------|-------------------------|---------------------------------------------------------------------------------|
| **BSP**      | Binary Space Partitioning| Layout engine strategy dividing screen into tiles recursively for pane layouts. |
| **CWD**      | Current Working Directory| Directory context tracked per pane for shell startup and context. Controlled by config `new_cwd` option [src/config/model.rs:220-226]() |
| **FFI**      | Foreign Function Interface| Interface layer binding external terminal emulator components to Rust. |
| **IPC**      | Inter-Process Communication| JSON-RPC and binary protocols over Unix sockets or named pipes between server and clients. |
| **TUI**      | Text User Interface      | Interactive terminal UI rendered by `ratatui` including sidebar, tabs, and panes [src/ui.rs:52-73](). |
| **VT**       | Virtual Terminal         | Terminal emulation logic parsing ANSI/xterm sequences and maintaining the screen buffer. |

Sources: [src/config/model.rs:220-226](), [src/ui.rs:52-73]()

---

## Summary Table of Key Code Entities

| Entity                | Description                                         | File & Lines                         |
|-----------------------|---------------------------------------------------|------------------------------------|
| `AppState`            | Central application state (workspaces, tabs, panes, agents) | [src/app/state.rs:34-1522]()       |
| `Palette`             | Color palette definitions for UI themes           | [src/app/state.rs:34-74]()         |
| `Agent`               | AI coding assistant representation, with variants | [src/detect/mod.rs:43-68]()        |
| `AgentState`          | Detected runtime state of a terminal pane         | [src/detect/mod.rs:9-20]()         |
| `UpdateChannelConfig` | Configuration enum for stable vs preview updates  | [src/config/model.rs:14-20]()      |

Sources: [src/app/state.rs:34-74](), [src/config/model.rs:14-20](), [src/detect/mod.rs:9-68]()

---

## Concluding Remarks

This glossary standardizes terms used across `herdr` documentation, internal code comments, and pull requests, linking high-level architectural concepts directly to implementation files and data structures.

Sources: [src/app/mod.rs:1-10](), [src/main.rs:1-10]()