<!-- source: DeepWiki mcp.deepwiki.com · repo zed-industries/zed · page 3 Application Shell · fetched 2026-11-19 -->

# Application Shell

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

</details>



This page provides a high-level overview of Zed's top-level application architecture, focusing on window management, workspace structure, and global shell coordination. It covers how multi-window sessions are managed, how panels and panes are organized, and how commands, actions, and persistence layer together. Detailed technical discussions are deferred to the respective child pages.

For comprehensive details on each subsystem, see the child pages below:
- [Workspace](#3.1) — Documents the `Workspace` entity that manages project windows, panes, panels, and persistence.
- [Pane System](#3.2) — Explains pane architecture including items, navigation history, and split views.
- [Actions and Keybindings](#3.3) — Details action dispatch, keymap resolution, cross-platform bindings, the WhichKey modal, and command palette.
- [Workspace Persistence](#3.4) — Explains workspace state serialization, sessions, and restoration using `WorkspaceDb` (SQLite).
- [Panels and Sidebar](#3.5) — Documents the dock system, sidebar, and panels such as `ProjectPanel`, `OutlinePanel`, and `CollabPanel`.
- [Pickers, File Finder and Navigation](#3.6) — Covers the picker framework including file finder, text finder, outline/symbol pickers, tab switcher, and recent projects.

---

## Source Files Overview

| File | Description |
| ----- | ----------- |
| `crates/workspace/src/workspace.rs` | Defines the `Workspace` entity and core window and panel management logic. |
| `crates/workspace/src/multi_workspace.rs` | Manages `MultiWorkspace` for multiple open workspaces and unified sidebar handling. |
| `crates/workspace/src/persistence.rs` | Manages the workspace persistence layer, including SQLite database interactions. |
| `crates/zed/src/zed.rs` | Central application setup, menu definitions, and global command routing. |
| `crates/zed/src/main.rs` | Entry point handling initialization, crash handling, and CLI connections. |

Sources: [crates/workspace/src/workspace.rs:32-39](), [crates/workspace/src/multi_workspace.rs:33-61](), [crates/workspace/src/persistence.rs:1-25](), [crates/zed/src/zed.rs:1-25](), [crates/zed/src/main.rs:69-74]()

---

## Application Shell UI Structure

The application shell orchestrates multiple windows and workspaces via a top-level manager (`MultiWorkspace`), tying together individual window instances (`Workspace`), unified sidebars, and native application menus.

- **MultiWorkspace**: Manages multiple open workspace windows and coordinates shared sidebar states [crates/workspace/src/multi_workspace.rs:33-39]().
- **Workspace**: Encapsulates a single application window, managing project state, open buffers, dock structures, and pane hierarchies [crates/workspace/src/workspace.rs:52]().
- **Sidebar & Panels**: Organizes auxiliary views like recent projects, agent chats, and project tree structures using dock positions (left, right, bottom) [crates/workspace/src/workspace.rs:53]().

### Application Shell Architecture Diagram

```mermaid
graph TD
    APP["gpui::App"] --> MW["MultiWorkspace"]
    MW --> WS1["Workspace (Window 1)"]
    MW --> WS2["Workspace (Window 2)"]
    MW --> SBH["SidebarHandle"]

    SBH --> SB["Sidebar"]
    SB --> RP["SidebarRecentProjects"]

    WS1 --> PG["PaneGroup & Panes"]
    WS1 --> DOCK["DockStructure"]
    DOCK --> PANEL["Panels (ProjectPanel, OutlinePanel)"]
```

Sources: [crates/workspace/src/workspace.rs:52-53](), [crates/workspace/src/multi_workspace.rs:33-39]()

---

## Workspace Entity and Window Management

Each `Workspace` instance acts as the root coordinator for a project window. It manages the central pane group where files and items are edited, as well as dock areas surrounding the center view. 

Window creation, sizing, and lifecycle events are driven by GPUI window handles and coordinated through `zed` entry points. When multiple windows are present, `MultiWorkspace` handles moving projects between windows and switching active contexts.

For detailed information on pane mechanics and layout structures, see [Workspace](#3.1) and [Pane System](#3.2).

Sources: [crates/workspace/src/workspace.rs:32-39](), [crates/workspace/src/multi_workspace.rs:33-39]()

---

## Pane System and Layouts

The central editing region of a workspace is managed by the pane system. Panes hold stacks of items (such as text editors, terminal views, or image viewers) and can be split horizontally or vertically into complex tree layouts (`PaneGroup`).

Navigation history within panes tracks previously focused items, enabling seamless back-and-forth movement across files.

For details, see [Pane System](#3.2).

Sources: [crates/workspace/src/workspace.rs:85-89]()

---

## Actions, Keybindings, and Command Dispatch

Zed uses a strongly-typed action dispatch system built on GPUI. Actions are triggered via keybindings, menus, or the command palette. Keymaps resolve context-sensitive bindings across platforms, and features like `WhichKey` assist users by displaying available follow-up keystrokes in real-time.

For details, see [Actions and Keybindings](#3.3).

Sources: [crates/zed/src/zed.rs:121-155]()

---

## Workspace Persistence and Sessions

To ensure users never lose their context, workspace states—including window bounds, open pane layouts, active tabs, and dock widths—are continuously serialized and saved via `WorkspaceDb` into a SQLite database. On startup, sessions are restored automatically.

For details, see [Workspace Persistence](#3.4).

Sources: [crates/workspace/src/workspace.rs:90-97]()

---

## Panels, Docks, and Sidebars

Docks surround the central pane area on the left, right, and bottom edges, housing interactive panels such as the `ProjectPanel`, `OutlinePanel`, `TerminalPanel`, and `AgentPanel`. The sidebar provides a unified entry point for multi-workspace navigation and recent project switching.

For details, see [Panels and Sidebar](#3.5).

Sources: [crates/workspace/src/workspace.rs:52-53](), [crates/zed/src/zed.rs:80]()

---

## Pickers, File Finder and Navigation

Quick navigation across files, symbols, and recent projects is powered by Zed's picker framework. The file finder uses high-performance fuzzy matching to locate project paths instantly, while the tab switcher and outline views facilitate rapid movement within open buffers.

For details, see [Pickers, File Finder and Navigation](#3.6).

Sources: [crates/workspace/src/workspace.rs:32-39]()

---

# Code Entity Association Diagrams

### Natural Language → Code Entities: Shell and Workspaces

```mermaid
graph TB
    subgraph "Natural Language Space"
        NLS_SHELL["Application Shell"]
        NLS_WIN["Window Management"]
        NLS_SIDE["Sidebar"]
    end

    subgraph "Code Entity Space"
        CE_APP["gpui::App"]
        CE_MW["MultiWorkspace"]
        CE_WS["Workspace"]
        CE_PG["PaneGroup"]
        CE_DOCK["Dock"]
        CE_SB["Sidebar"]
    end

    NLS_SHELL --- CE_APP
    NLS_WIN --- CE_WS
    NLS_WIN --- CE_MW
    CE_WS --- CE_PG
    CE_WS --- CE_DOCK
    NLS_SIDE --- CE_SB
    CE_MW --- CE_SB
```

Sources: [crates/workspace/src/workspace.rs:32-39](), [crates/workspace/src/multi_workspace.rs:33-39]()

---

### Natural Language → Code Entities: Persistence and Actions

```mermaid
graph TB
    subgraph "Natural Language Space"
        NLS_PERSIST["Workspace Persistence"]
        NLS_ACTIONS["Action Dispatch"]
    end

    subgraph "Code Entity Space"
        CE_DB["WorkspaceDb"]
        CE_SER["SerializedWorkspace"]
        CE_ACTIONS["actions! macro"]
    end

    NLS_PERSIST --- CE_DB
    NLS_PERSIST --- CE_SER
    NLS_ACTIONS --- CE_ACTIONS
```

Sources: [crates/workspace/src/workspace.rs:90-97](), [crates/zed/src/zed.rs:121-155]()

---

