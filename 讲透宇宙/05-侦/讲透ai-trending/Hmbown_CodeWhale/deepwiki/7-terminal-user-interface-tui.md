<!-- source: DeepWiki mcp.deepwiki.com · repo Hmbown/CodeWhale · page 7 Terminal User Interface (TUI) · fetched 2026-11-19 -->

# Terminal User Interface (TUI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/config_ui.rs](crates/tui/src/config_ui.rs)
- [crates/tui/src/tui/app.rs](crates/tui/src/tui/app.rs)
- [crates/tui/src/tui/approval.rs](crates/tui/src/tui/approval.rs)
- [crates/tui/src/tui/footer_ui.rs](crates/tui/src/tui/footer_ui.rs)
- [crates/tui/src/tui/sidebar.rs](crates/tui/src/tui/sidebar.rs)
- [crates/tui/src/tui/ui.rs](crates/tui/src/tui/ui.rs)
- [crates/tui/src/tui/ui/tests.rs](crates/tui/src/tui/ui/tests.rs)
- [crates/tui/src/tui/widgets/mod.rs](crates/tui/src/tui/widgets/mod.rs)

</details>



The CodeWhale Terminal User Interface is a high-performance, `ratatui`-based console application designed for intensive LLM-driven development workflows. It provides a multi-pane environment that supports real-time streaming, complex tool orchestration, and modal interactions.

## Architecture Overview

The TUI operates on a polling event loop that bridges the asynchronous background engine with the synchronous rendering requirements of terminal frames. The entrypoint `run_tui` initializes the application state and starts the main loop [crates/tui/src/tui/ui.rs:86-86]().

### System Flow: Event Loop to Rendering

The following diagram illustrates how the `run_tui` entrypoint initializes the system and manages the lifecycle of a session.

```mermaid
graph TD
    subgraph "Initialization Space"
        ENTRY["run_tui()"] --> APP_INIT["App::new()"]
        APP_INIT --> ENGINE["spawn_engine()"]
        APP_INIT --> RAW_MODE["enable_raw_mode()"]
    end

    subgraph "Code Entity Space (Event Loop)"
        LOOP["run_event_loop()"]
        POLL["event::poll()"]
        DRAIN["drain_engine_events()"]
        DRAW["terminal.draw()"]

        LOOP --> POLL
        POLL --> DRAIN
        DRAIN --> DRAW
        DRAW --> LOOP
    end

    subgraph "Subsystems"
        PERSIST["PersistenceActor"]
        TOOLS["RuntimeToolServices"]
        VIEW["ViewStack (Modals)"]
    end

    APP_INIT -.-> PERSIST
    DRAIN -.-> VIEW
    DRAIN -.-> TOOLS
```
**Sources:** [crates/tui/src/tui/ui.rs:1-100](), [crates/tui/src/tui/app.rs:1-100]()

## Core Components

### App State & Event Loop
The `App` struct is the central repository for session state, UI focus, and streaming data [crates/tui/src/tui/app.rs:37-50](). The event loop in `ui.rs` manages the terminal's raw mode and utilizes a `FrameRateLimiter` to cap rendering at high performance (up to 120 FPS), ensuring efficient CPU usage while maintaining responsiveness [crates/tui/src/tui/ui.rs:15-15](). Terminal raw mode is enabled and disabled using `enable_raw_mode` and `disable_raw_mode` respectively [crates/tui/src/tui/ui.rs:32-32](). Asynchronous I/O operations, particularly for session persistence, are handled by the `PersistenceActor` [crates/tui/src/tui/ui.rs:102-102](). The `ViewStack` manages the display of modal dialogs and overlays [crates/tui/src/tui/app.rs:49-49]().

For details, see [App State & Event Loop](#7.1).

### Widgets & Rendering Pipeline
CodeWhale uses a custom rendering pipeline optimized for long chat transcripts. The `TranscriptViewCache` implements a revision-based caching strategy to prevent scroll lag even with thousands of messages [crates/tui/src/tui/app.rs:48-48](). The UI is composed of several primary widgets:
*   `ChatWidget`: The main scrollable transcript area [crates/tui/src/tui/widgets/mod.rs:62-62]().
*   `ComposerWidget`: The input area supporting multi-line editing and completions [crates/tui/src/tui/widgets/mod.rs:150-150]().
*   `HeaderWidget`: Displays session title, connectivity status, and model info [crates/tui/src/tui/widgets/mod.rs:23-23]().
*   `FooterWidget`: Shows system status, token usage, and cost estimates [crates/tui/src/tui/widgets/mod.rs:19-22]().

For details, see [Widgets & Rendering Pipeline](#7.2).

### Multi-Pane Layout
The layout is dynamically calculated using `ratatui::layout`, splitting the screen into a main chat area and a sidebar for context management [crates/tui/src/tui/ui.rs:34-37](). The layout constraints ensure minimum heights for the chat and composer areas [crates/tui/src/tui/widgets/mod.rs:58-60](). The sidebar includes panels for tasks, agents, and context [crates/tui/src/tui/sidebar.rs:52-111]().

| Component | Responsibility | Code Reference |
| :--- | :--- | :--- |
| **Header** | Session title and connectivity status | `HeaderWidget` [crates/tui/src/tui/widgets/mod.rs:23-23]() |
| **Transcript** | Historical messages and tool outputs | `ChatWidget` [crates/tui/src/tui/widgets/mod.rs:62-62]() |
| **Sidebar** | Active sub-agents, tasks, and plan status | `render_sidebar` [crates/tui/src/tui/sidebar.rs:52-52]() |
| **Composer** | User input and command entry | `ComposerWidget` [crates/tui/src/tui/widgets/mod.rs:150-150]() |
| **Footer** | Performance metrics and notifications | `FooterWidget` [crates/tui/src/tui/widgets/mod.rs:19-22]() |

**Sources:** [crates/tui/src/tui/ui.rs:34-37](), [crates/tui/src/tui/sidebar.rs:52-111](), [crates/tui/src/tui/widgets/mod.rs:1-80]()

## Input & Commands

The TUI handles complex input via a specialized input handler that supports:
*   **Vim Mode**: Modal editing within the composer via `VimMode` [crates/tui/src/tui/app.rs:37-37]().
*   **Slash Commands**: A registry-based command system (e.g., `/model`, `/compact`), with `looks_like_slash_command_input` for detection [crates/tui/src/tui/app.rs:104-122]().
*   **Mentions**: The `@` symbol triggers a file picker with frecency-based ranking [crates/tui/src/tui/ui.rs:89-89]().
*   **Clipboard Operations**: `ClipboardHandler` manages copy-paste functionality [crates/tui/src/tui/app.rs:39-39]().
*   **Paste Handling**: `PasteBurst` handles large paste operations efficiently [crates/tui/src/tui/app.rs:43-43]().

For details, see [Input Handling & Keybindings](#7.3) and [Slash Commands & Settings](#7.4).

## Design System: The Whale Palette
CodeWhale features a "Whale" design system, providing several themes defined in `UiTheme` [crates/tui/src/palette.rs:27-27](). The system supports live theme switching via settings and is integrated with the `palette` module [crates/tui/src/tui/app.rs:27-27]().

### Visual Symbols and Tokens
The TUI uses specific variants of `HistoryCell` to represent different types of content in the transcript:
*   `User`: User-originated messages.
*   `Assistant`: LLM responses.
*   `Thinking`: Internal reasoning blocks.
*   `Tool`: Tool execution results (via `ToolCell`) [crates/tui/src/tui/history.rs:41-41]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        S1["'Working' Animation"]
        S2["'Thinking' Block"]
        S3["User Message"]
    end

    subgraph "Code Entity Space (HistoryCell)"
        C1["HistoryCell::Thinking"]
        C2["HistoryCell::Tool"]
        C3["HistoryCell::User"]
    end

    subgraph "Rendering (ui.rs)"
        R1["ChatWidget"]
        R2["TranscriptViewCache"]
        R3["Theme Palette"]
    end

    S1 --> C2 --> R1
    S2 --> C1 --> R2
    S3 --> C3 --> R3
```
**Sources:** [crates/tui/src/tui/history.rs:41-41](), [crates/tui/src/tui/app.rs:40-48]()

## Session & Onboarding
New users are guided through an onboarding flow managed by the `OnboardingState` machine [crates/tui/src/tui/app.rs:55-66]():
1.  **Welcome**: Introduction to the tool.
2.  **Language**: UI locale selection [crates/tui/src/tui/app.rs:60-60]().
3.  **Provider**: AI provider configuration [crates/tui/src/tui/app.rs:61-61]().
4.  **ApiKey**: Provider credential entry [crates/tui/src/tui/app.rs:62-62]().
5.  **TrustDirectory**: Workspace security authorization [crates/tui/src/tui/app.rs:63-63]().

The `initial_onboarding_state` function determines the starting point based on existing configuration [crates/tui/src/tui/app.rs:135-152]().

For details, see [Session Management & Onboarding](#7.5).

---

