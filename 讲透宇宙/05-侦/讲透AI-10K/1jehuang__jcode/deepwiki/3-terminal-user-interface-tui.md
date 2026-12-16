<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · page 3 Terminal User Interface (TUI) · fetched 2026-11-19 -->

# Terminal User Interface (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-base/tests/header_cost_probe.rs](crates/jcode-base/tests/header_cost_probe.rs)
- [crates/jcode-tui/src/tui/app.rs](crates/jcode-tui/src/tui/app.rs)
- [crates/jcode-tui/src/tui/app/commands_review.rs](crates/jcode-tui/src/tui/app/commands_review.rs)
- [crates/jcode-tui/src/tui/app/input.rs](crates/jcode-tui/src/tui/app/input.rs)
- [crates/jcode-tui/src/tui/app/local.rs](crates/jcode-tui/src/tui/app/local.rs)
- [crates/jcode-tui/src/tui/app/navigation.rs](crates/jcode-tui/src/tui/app/navigation.rs)
- [crates/jcode-tui/src/tui/app/remote.rs](crates/jcode-tui/src/tui/app/remote.rs)
- [crates/jcode-tui/src/tui/app/remote/server_events.rs](crates/jcode-tui/src/tui/app/remote/server_events.rs)
- [crates/jcode-tui/src/tui/app/state_ui.rs](crates/jcode-tui/src/tui/app/state_ui.rs)
- [crates/jcode-tui/src/tui/app/tests.rs](crates/jcode-tui/src/tui/app/tests.rs)
- [crates/jcode-tui/src/tui/app/tests/issue_605_clear_side_panel.rs](crates/jcode-tui/src/tui/app/tests/issue_605_clear_side_panel.rs)
- [crates/jcode-tui/src/tui/app/tests/scroll_copy_01/part_01.rs](crates/jcode-tui/src/tui/app/tests/scroll_copy_01/part_01.rs)
- [crates/jcode-tui/src/tui/app/tests/ssh_remote.rs](crates/jcode-tui/src/tui/app/tests/ssh_remote.rs)
- [crates/jcode-tui/src/tui/app/tui_lifecycle.rs](crates/jcode-tui/src/tui/app/tui_lifecycle.rs)
- [crates/jcode-tui/src/tui/app/tui_state.rs](crates/jcode-tui/src/tui/app/tui_state.rs)
- [crates/jcode-tui/src/tui/mod.rs](crates/jcode-tui/src/tui/mod.rs)
- [crates/jcode-tui/src/tui/ui.rs](crates/jcode-tui/src/tui/ui.rs)
- [crates/jcode-tui/src/tui/ui_frame_metrics.rs](crates/jcode-tui/src/tui/ui_frame_metrics.rs)
- [crates/jcode-tui/src/tui/ui_header.rs](crates/jcode-tui/src/tui/ui_header.rs)
- [crates/jcode-tui/src/tui/ui_prepare.rs](crates/jcode-tui/src/tui/ui_prepare.rs)
- [crates/jcode-tui/src/tui/ui_prepare/tests.rs](crates/jcode-tui/src/tui/ui_prepare/tests.rs)
- [crates/jcode-tui/src/tui/ui_tests/mod.rs](crates/jcode-tui/src/tui/ui_tests/mod.rs)
- [crates/jcode-tui/src/tui/ui_viewport.rs](crates/jcode-tui/src/tui/ui_viewport.rs)

</details>



The `jcode` Terminal User Interface (TUI) is a high-performance terminal application built on top of [ratatui](https://ratatui.rs/). It provides a multi-pane environment featuring real-time streaming markdown, interactive diffs, animated status headers, and integrated Mermaid diagram rendering. The TUI is designed to remain responsive even during heavy LLM streaming or complex tool execution by utilizing a multi-stage rendering pipeline and aggressive caching.

This page serves as a high-level parent overview of the TUI architecture. Detailed implementation aspects are delegated to dedicated child pages.

### System Architecture

The TUI architecture is centered around the `App` struct [crates/jcode-tui/src/tui/app.rs:42-50](), which manages the relationship between the terminal event loop, application state, and rendering pipeline. It supports multiple runtime modes, including `RemoteClient`, `Replay`, and `TestHarness` [crates/jcode-tui/src/tui/app.rs:47-55]().

Diagram: TUI Subsystem and Code Entity Mapping
```mermaid
graph TD
    subgraph "Core Runtime"
        AppStruct["App"] --> TuiCore["TuiCore"]
        AppStruct --> EventLoop["EventLoop"]
    end

    subgraph "Rendering Engine"
        UIRenderer["UiRenderer"] --> MarkdownRenderer["IncrementalMarkdownRenderer"]
        UIRenderer --> MermaidEngine["mermaid"]
        UIRenderer --> InfoWidgets["info_widget"]
    end

    subgraph "Subsystems"
        AppStruct --> SessionPicker["SessionPicker"]
        AppStruct --> AccountPicker["AccountPicker"]
        AppStruct --> RemoteConnection["RemoteConnection"]
    end

    TuiCore --- TuiStateTrait["TuiState"]
    UIRenderer -.-> TuiStateTrait

    style AppStruct stroke-dasharray: 5 5
    AppStruct["App (crates/jcode-tui/src/tui/app.rs)"]
    TuiCore["TuiCore (crates/jcode-tui/src/tui/core.rs)"]
    EventLoop["EventLoop (crates/jcode-tui/src/tui/app/tui_lifecycle.rs)"]
    UIRenderer["UiRenderer (crates/jcode-tui/src/tui/ui.rs)"]
    MarkdownRenderer["IncrementalMarkdownRenderer (crates/jcode-tui/src/tui/markdown.rs)"]
    MermaidEngine["mermaid (crates/jcode-tui/src/tui/mermaid.rs)"]
    InfoWidgets["info_widget (crates/jcode-tui/src/tui/info_widget.rs)"]
    SessionPicker["SessionPicker (crates/jcode-tui/src/tui/session_picker.rs)"]
    AccountPicker["AccountPicker (crates/jcode-tui/src/tui/account_picker.rs)"]
    RemoteConnection["RemoteConnection (crates/jcode-tui/src/tui/backend/mod.rs)"]
    TuiStateTrait["TuiState (crates/jcode-tui/src/tui/core.rs)"]
```
Sources: [crates/jcode-tui/src/tui/app.rs:42-55](), [crates/jcode-tui/src/tui/mod.rs:1-80](), [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:6-81]()

---

### UI Subsystems and Child Pages

#### 3.1 App State and Event Loop
The `App` struct is the primary entry point for managing terminal state, key/paste/mouse input handling, processing status lifecycle, KV cache baselines, and streaming progress [crates/jcode-tui/src/tui/app.rs:42-114](). It handles asynchronous updates from the agent via a global `Bus` and terminal inputs via `crossterm` [crates/jcode-tui/src/tui/app.rs:11-32]().

For details, see [App State and Event Loop](#3.1).

Sources: [crates/jcode-tui/src/tui/app.rs:11-114](), [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:6-81](), [crates/jcode-tui/src/tui/app/input.rs:117-128]()

#### 3.2 Rendering Pipeline and UI Components
The TUI uses a multi-stage `draw`/`prepare` cycle defined in `crates/jcode-tui/src/tui/ui.rs` [crates/jcode-tui/src/tui/ui.rs:1-160](). It utilizes cached prepared messages, viewports with tail-follow logic [crates/jcode-tui/src/tui/ui_viewport.rs:1-165](), frame metrics, header animations, side panels, and diff panes.

For details, see [Rendering Pipeline and UI Components](#3.2).

Sources: [crates/jcode-tui/src/tui/ui.rs:1-160](), [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:35-38](), [crates/jcode-tui/src/tui/info_widget.rs:1-46]()

#### 3.3 Markdown, Mermaid and Terminal Images
Incremental and lazy markdown rendering is provided by `jcode-tui-markdown` [crates/jcode-tui/src/tui/markdown.rs:1-50](). Mermaid pipelines handle diagram runtimes, caching, and viewport layout, while terminal image protocols (Kitty, Sixel, iTerm2) display rich inline graphics [crates/jcode-tui/src/tui/mod.rs:37-49]().

For details, see [Markdown, Mermaid and Terminal Images](#3.3).

Sources: [crates/jcode-tui/src/tui/markdown.rs:1-50](), [crates/jcode-tui/src/tui/mod.rs:37-49](), [crates/jcode-tui/src/tui/ui.rs:97-124]()

#### 3.4 Session Picker and Account Picker
Specialized overlays allow users to manage historical sessions and provider accounts. `SessionPicker` offers a dual-pane layout with live previews, while `AccountPicker` manages credentials and multi-account switches [crates/jcode-tui/src/tui/mod.rs:1-65]().

For details, see [Session Picker and Account Picker](#3.4).

Sources: [crates/jcode-tui/src/tui/session_picker.rs:1-50](), [crates/jcode-tui/src/tui/account_picker.rs:1-50](), [crates/jcode-tui/src/tui/mod.rs:1-65]()

#### 3.5 Remote Connection and Multi-Session Workspace
The TUI supports remote connections via `RemoteConnection` with automatic reconnection backoff, server event handling, reload handoffs, workspace navigation, and workspace map widgets [crates/jcode-tui/src/tui/app/remote.rs:20-50]().

For details, see [Remote Connection and Multi-Session Workspace](#3.5).

Sources: [crates/jcode-tui/src/tui/app/remote.rs:20-50](), [crates/jcode-tui/src/tui/mod.rs:74-80](), [crates/jcode-tui/src/tui/app/remote/reconnect.rs:1-50]()

#### 3.6 Slash Commands and Inline Interactive
Built-in slash command handlers (`/improve`, `/refactor`, `/review`, `/overnight`, `/transfer`, `/compact`, `/model`, `/diff`, `/poke`, `/keys`) and inline interactive pickers provide rich prompt-time support and command suggestion rankings [crates/jcode-tui/src/tui/app.rs:55-115]().

For details, see [Slash Commands and Inline Interactive](#3.6).

Sources: [crates/jcode-tui/src/tui/app/commands.rs:1-50](), [crates/jcode-tui/src/tui/ui.rs:60-65](), [crates/jcode-tui/src/tui/app/input.rs:85-180]()

#### 3.7 Onboarding Flow
First-run initialization is managed by an onboarding state machine handling credential imports, telemetry consents, and watchdog timeouts [crates/jcode-tui/src/tui/app.rs:94-98]().

For details, see [Onboarding Flow](#3.7).

Sources: [crates/jcode-tui/src/tui/app.rs:94-98](), [crates/jcode-tui/src/tui/ui.rs:76-77]()

#### 3.8 Theming and Color System
The color system (`jcode-tui-style`) handles palette harmony, theme modes, terminal color support detection, and light theme verification [crates/jcode-tui/src/tui/color_support.rs:1]().

For details, see [Theming and Color System](#3.8).

Sources: [crates/jcode-tui/src/tui/color_support.rs:1](), [crates/jcode-tui/src/tui/theme_detect.rs:1-50]()

---

### UI Entity Mapping

Diagram: UI Region to Code Entity Bridge
```mermaid
graph TD
    subgraph "UI Region"
        MainViewport["Main Viewport"]
        SidePanel["Side Panel"]
        StatusBar["Status Bar"]
        FloatingPanels["Floating Panels"]
        InputArea["Input Area"]
    end

    subgraph "Code Entity"
        DisplayMessages["TuiState::display_messages"]
        SidePaneImages["App::append_live_inline_images"]
        RemoteModelHint["App::effective_remote_provider_model"]
        InfoWidgetData["info_widget::AmbientWidgetData"]
        InputState["App::input"]
    end

    MainViewport --> DisplayMessages
    SidePanel --> SidePaneImages
    StatusBar --> RemoteModelHint
    FloatingPanels --> InfoWidgetData
    InputArea --> InputState

    DisplayMessages["TuiState::display_messages (crates/jcode-tui/src/tui/core.rs)"]
    SidePaneImages["App::append_live_inline_images (crates/jcode-tui/src/tui/app/state_ui.rs)"]
    RemoteModelHint["App::effective_remote_provider_model (crates/jcode-tui/src/tui/app/tui_state.rs)"]
    InfoWidgetData["info_widget::AmbientWidgetData (crates/jcode-tui/src/tui/info_widget.rs)"]
    InputState["App::input (crates/jcode-tui/src/tui/app/tui_lifecycle.rs)"]
```
Sources: [crates/jcode-tui/src/tui/core.rs:1-50](), [crates/jcode-tui/src/tui/app/tui_state.rs:163-171](), [crates/jcode-tui/src/tui/app/state_ui.rs:1-50]()

| UI Region | Code Entity / File | Responsibility |
| :--- | :--- | :--- |
| **Main Viewport** | `TuiState::display_messages` [crates/jcode-tui/src/tui/core.rs:1-50]() | Renders the scrollable message history. |
| **Side Panel** | `App::append_live_inline_images` [crates/jcode-tui/src/tui/app/state_ui.rs:1-50]() | Manages images and content in the persistent side pane. |
| **Status Bar** | `App::effective_remote_provider_model` [crates/jcode-tui/src/tui/app/tui_state.rs:163-171]() | Shows model info, token usage, and connection state. |
| **Floating Panels** | `info_widget::AmbientWidgetData` [crates/jcode-tui/src/tui/info_widget.rs:1-46]() | Renders contextual info widgets for background tasks. |
| **Input Area** | `App::input` [crates/jcode-tui/src/tui/app/tui_lifecycle.rs:1-50]() | Handles the text editor and command suggestions. |

Sources: [crates/jcode-tui/src/tui/core.rs:1-50](), [crates/jcode-tui/src/tui/app/tui_state.rs:163-171](), [crates/jcode-tui/src/tui/app/state_ui.rs:1-50]()

---

