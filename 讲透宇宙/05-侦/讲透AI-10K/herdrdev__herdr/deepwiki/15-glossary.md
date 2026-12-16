<!-- source: DeepWiki mcp.deepwiki.com · repo herdrdev/herdr · page 15 Glossary · fetched 2026-11-19 -->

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