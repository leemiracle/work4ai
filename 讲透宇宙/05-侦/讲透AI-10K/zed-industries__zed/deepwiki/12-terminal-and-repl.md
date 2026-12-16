<!-- source: DeepWiki mcp.deepwiki.com · repo zed-industries/zed · page 12 Terminal and REPL · fetched 2026-11-19 -->

# Terminal and REPL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/debugger_ui/Cargo.toml](crates/debugger_ui/Cargo.toml)
- [crates/debugger_ui/src/session/running.rs](crates/debugger_ui/src/session/running.rs)
- [crates/project/src/terminals.rs](crates/project/src/terminals.rs)
- [crates/terminal/Cargo.toml](crates/terminal/Cargo.toml)
- [crates/terminal/src/alacritty.rs](crates/terminal/src/alacritty.rs)
- [crates/terminal/src/pty_info.rs](crates/terminal/src/pty_info.rs)
- [crates/terminal/src/terminal.rs](crates/terminal/src/terminal.rs)
- [crates/terminal_view/src/terminal_element.rs](crates/terminal_view/src/terminal_element.rs)
- [crates/terminal_view/src/terminal_panel.rs](crates/terminal_view/src/terminal_panel.rs)
- [crates/terminal_view/src/terminal_path_like_target.rs](crates/terminal_view/src/terminal_path_like_target.rs)
- [crates/terminal_view/src/terminal_view.rs](crates/terminal_view/src/terminal_view.rs)
- [crates/workspace/src/dock.rs](crates/workspace/src/dock.rs)
- [crates/workspace/src/pane_group.rs](crates/workspace/src/pane_group.rs)
- [crates/workspace/src/path_link.rs](crates/workspace/src/path_link.rs)
- [crates/workspace/src/tasks.rs](crates/workspace/src/tasks.rs)
- [docs/src/worktree-trust.md](docs/src/worktree-trust.md)

</details>



This wiki page provides an overview of Zed's integrated terminal system and Jupyter REPL capabilities, bridging the gap between static text editing and dynamic command execution within the workspace.

## System Overview

The terminal and REPL systems are modeled as core `gpui::Entity` components, enabling them to be rendered inside central panes, dock panels, or inline views.

- **`Terminal`**: Manages the core PTY state, VTE parsing (via `alacritty_terminal`), and environment injection [crates/terminal/Cargo.toml:24-24](), [crates/terminal/src/terminal.rs:27-31]().
- **`TerminalView` & `TerminalPanel`**: The GPUI presentation and layout controllers responsible for user inputs, window docking, split views, and rendering [crates/terminal_view/src/terminal_view.rs:130-160](), [crates/terminal_view/src/terminal_panel.rs:77-90]().
- **`PtyProcessInfo`**: Tracks process IDs, working directories, and lifecycle signals using `sysinfo` [crates/terminal/src/pty_info.rs:76-83]().

Architecture Overview of Terminal Components
```mermaid
graph TD
    subgraph "WorkspaceLayer"
        Workspace["Workspace"]
        TerminalPanel["TerminalPanel"]
        TerminalView["TerminalView"]
    end

    subgraph "EntityLayer"
        Terminal["Terminal"]
        PtyProcessInfo["PtyProcessInfo"]
    end

    subgraph "SystemLayer"
        PTY["AlacrittyPty"]
    end

    Workspace --> TerminalPanel
    TerminalPanel --> TerminalView
    TerminalView --> Terminal
    Terminal --> PtyProcessInfo
    Terminal --> PTY
```
Sources: [crates/terminal/src/terminal.rs:57-61](), [crates/terminal_view/src/terminal_view.rs:130-160](), [crates/terminal_view/src/terminal_panel.rs:77-90](), [crates/terminal/src/pty_info.rs:76-83]()

---

## Terminal Integration

The terminal system combines low-level PTY execution with a robust GPUI text rendering engine. It handles login shell resolution, environment configurations, hyperlink click-to-open logic, and custom block rendering. 

For detailed information on the terminal entity, VTE parsing, hyperlink detection, and the shell task builder, see [Terminal Integration](#12.1).

Sources: [crates/terminal/src/terminal.rs:27-31](), [crates/terminal_view/src/terminal_view.rs:130-160](), [crates/terminal_view/src/terminal_path_like_target.rs:84-90]()

---

## Jupyter REPL and Notebooks

Zed incorporates a Jupyter-compatible execution engine that supports interactive code cells, kernel session lifecycle management, and rich output rendering. This allows developers to work directly with notebook structures and inline REPL sessions inside their workspace.

For detailed information on REPL sessions, kernel management, cell execution, and output rendering, see [Jupyter REPL and Notebooks](#12.2).

Sources: [crates/project/src/terminals.rs:64-68]()

---

## Task and Shell Integration

The terminal subsystem serves as the target output for Zed's task execution architecture. Through `Project::create_terminal_task`, tasks are translated into active shell commands with injected environment variables and workspace-aware working directories [crates/project/src/terminals.rs:64-68]().

- **Shell Discovery**: Resolves the user's default system shell via `get_system_shell` [crates/project/src/terminals.rs:104-110]().
- **Process Supervision**: Uses `PtyProcessInfo` to monitor foreground process groups and manage cleanup through `SIGTERM` and `SIGKILL` escalation [crates/terminal/src/pty_info.rs:76-83](), [crates/terminal/src/pty_info.rs:150-175]().

Task and Shell Spawning Flow
```mermaid
graph LR
    subgraph "ProjectSystem"
        CreateTerminalTask["Project::create_terminal_task"]
        SpawnInTerminal["SpawnInTerminal"]
    end

    subgraph "TerminalSystem"
        TerminalEntity["Terminal"]
        ProcessInfo["PtyProcessInfo"]
    end

    CreateTerminalTask --> SpawnInTerminal
    SpawnInTerminal --> TerminalEntity
    TerminalEntity --> ProcessInfo
```
Sources: [crates/project/src/terminals.rs:64-68](), [crates/terminal/src/pty_info.rs:76-83](), [crates/terminal/src/pty_info.rs:150-175]()

---

