<!-- source: DeepWiki mcp.deepwiki.com · repo xai-org/grok-build · page 3 TUI Pager (`xai-grok-pager`) · fetched 2026-11-19 -->

# TUI Pager (`xai-grok-pager`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `xai-grok-pager` crate implements the terminal user interface (TUI) for Grok Build. It is a high-performance, asynchronous terminal application built on the `ratatui` framework, serving as the primary interface for users to interact with AI agents, manage sessions, execute commands, and browse conversation history.

This TUI pager acts as a thick client that communicates with the backend `SessionActor` using the **Agent Client Protocol (ACP)** [crates/codegen/xai-acp-lib/Cargo.toml:1-10](). It features advanced rendering capabilities handling rich-text Markdown, Mermaid diagrams, terminal graphics protocols (Kitty and iTerm2), and inline widgets to provide an interactive and visually rich user experience [crates/codegen/xai-grok-pager/Cargo.toml:31-36]().

---

## System Overview

At the core of the TUI pager is the `AppView` struct, a state machine responsible for routing input events, managing sub-views, and orchestrating rendering updates [crates/codegen/xai-grok-pager/src/app/app_view.rs:1-20](). The binary crate `xai-grok-pager-bin` wires the full UI together and also supports launching in minimal mode, which renders the pager output in a linear, flush-left format suitable for non-interactive terminals [crates/codegen/xai-grok-pager-bin/Cargo.toml:9-22]().

### Code Entity Map: TUI Layer

```mermaid
graph TD
    subgraph "Pager Binary [crates/codegen/xai-grok-pager-bin]"
        BIN["xai-grok-pager-bin"] -- "sets up 'main' and hooks" --> LIB["xai-grok-pager (Library)"]
    end

    subgraph "Core UI Engine [crates/codegen/xai-grok-pager/src/app/]"
        LIB --> AV["AppView (state machine)"]
        AV --> DIS["dispatch/ (action router)"]
        AV --> EFF["effects/ (async side-effects)"]
    end

    subgraph "Primary UI Subsystems [crates/codegen/xai-grok-pager/src/views/]"
        AV --> AGV["AgentView (chat transcript)"]
        AV --> WEL["WelcomeView (startup splash)"]
        AV --> DASH["DashboardView (multi-agent)"]
    end

    subgraph "Shared Widgets"
        AGV --> PW["PromptWidget (text input)"]
        AGV --> SB["Scrollback (rendering engine)"]
        PW --> SC["SlashController (slash commands)"]
    end

    subgraph "Rendering Infrastructure"
        SB --> RENDER["xai-grok-pager-render (layout & primitives)"]
        RENDER --> MD["xai-grok-markdown (rich text)"]
        RENDER --> MM["xai-grok-mermaid (diagrams)"]
    end
```

This layered architecture cleanly separates the concerns of user input handling, UI state management, rendering, and protocol communication, providing a modular and extensible terminal UI foundation.

**Sources:** [crates/codegen/xai-grok-pager-bin/Cargo.toml:9-22](), [crates/codegen/xai-grok-pager/Cargo.toml:18-36](), [crates/codegen/xai-grok-pager/src/app/app_view.rs:1-20]().

---

## Core Components

### AppView and State Management

At the heart of the UI is the `AppView` struct, which encapsulates the entire application state and implements the main input event loop (`handle_input`) and rendering (`draw()`) [crates/codegen/xai-grok-pager/src/app/app_view.rs:3-5](). 

State transitions follow an effect-driven architecture based on dispatched user **Actions** representing synchronous, side-effect-free intentions. These actions produce **Effects** that execute asynchronously, interfacing with backend services or the filesystem. When effects complete, their results (`TaskResult`) feed back into state updates through the dispatcher.

This pattern ensures a predictable and maintainable flow for UI changes and side effects, implemented mainly within `actions.rs` and `effects/mod.rs` [crates/codegen/xai-grok-pager/src/app/actions.rs:33-39](), [crates/codegen/xai-grok-pager/src/app/effects/mod.rs:4-7]().

For full details, see the dedicated child page: [AppView and Event Dispatch](#3.1).

---

### Scrollback and Content Rendering

The scrollback subsystem manages the conversation history and agent dialogue transcript. It tracks a variety of block types including agent messages, tool outputs, "thinking" indicators, recaps, and compressed graphical content.

Rendering is built atop the `xai-grok-pager-render` crate, which handles layout, line-wrapping, interactive text selection, and terminal emulation for complex outputs using the `vte` crate [crates/codegen/xai-grok-pager-render/Cargo.toml:39-40](). This subsystem also integrates Markdown and Mermaid rendering pipelines to provide rich interactive content and diagram support.

For comprehensive details, see [Scrollback and Rendering](#3.2).

---

### Prompt Input and Slash Commands

User input in the TUI is facilitated by the `PromptWidget` multiline input area, which supports advanced editing capabilities such as syntax highlighting, chip attachments for images or large pastes, and file search context [crates/codegen/xai-grok-pager/src/app/app_view.rs:19](). 

Slash commands (e.g., `/new`, `/resume`, `/delete`) are implemented as extensible command chips managed via the `SlashController`. This component provides command suggestion, registration, and dispatch for a seamless user command experience [crates/codegen/xai-grok-pager/src/app/actions.rs:60-95]().

Learn more in the child page: [Prompt Input and Slash Commands](#3.3).

---

### Minimal Mode and PTY Integration

Grok supports a "minimal mode" where UI rendering outputs a linear, flush-left terminal stream instead of the full-screen TUI. This mode is designed for non-interactive usage such as scripting or CI.

The minimal mode is implemented in the separate `xai-grok-pager-minimal` crate, which wraps PTY sessions and integrates with `ptyctl` for terminal session management without circular dependencies in the main pager code [crates/codegen/xai-grok-pager/src/app/actions.rs:47-49](), [crates/codegen/xai-grok-pager-minimal/Cargo.toml:17-22]().

Details are further explained at [Minimal Mode and PTY Wrapping](#3.4).

---

### Theming and Visuals

The TUI pager contains a flexible theming system with built-in themes such as Tokyo Night, Grok Night, Grok Day, Oscura, and Rose Piné. It leverages the `syntect` crate for TextMate grammar-based syntax highlighting, enhancing code readability [crates/codegen/xai-grok-pager/Cargo.toml:37-38]().

Terminal graphical capabilities include support for Kitty and iTerm2 protocols, allowing in-terminal rendering of Mermaid diagrams, images, and inline graphics within the scrollback [crates/codegen/xai-grok-pager/Cargo.toml:33-36]().

See [Theming and Appearance](#3.5) for a detailed walkthrough.

---

### Multi-Agent Dashboard

For workflows involving multiple agents, the pager offers a Dashboard UI. This interface displays an agent roster with status indicators (Active, Parked, Inactive), allows peeking into subagent transcripts, and presents detailed metadata such as token counts and tool invocations.

The architecture supports a leader-mode multi-client shared session addressing scalability and complex collaboration scenarios.

Explore [Dashboard and Multi-Agent View](#3.6) for more.

---

## Data Flow: From User Input to ACP Protocol

This sequence diagram connects the natural language concept of user interactions to the explicit code entities responsible for handling them, illustrating how keyboard events propagate into ACP RPC communication.

```mermaid
sequenceDiagram
    participant U as User (Keyboard/Mouse)
    participant AV as AppView::handle_input
    participant D as dispatch::router::dispatch
    participant E as Effect::execute
    participant ACP as AgentClientProtocol (ACP)

    U->>AV: KeyPress (e.g., Enter)
    AV->>D: Action::SendPrompt(String)
    D->>AV: Update AgentState::InFlightPrompt
    D->>E: Effect::SendPromptNow
    E->>ACP: acp_send(acp::PromptRequest)
    ACP-->>E: Stream Updates (session_notification)
    E->>D: TaskResult::StreamUpdate
    D->>AV: handle_session_notification()
    AV->>AV: ScrollbackState::push_block()
```

Each component maps directly to code:

- `AppView` is defined in `crates/codegen/xai-grok-pager/src/app/app_view.rs`
- `dispatch::router` and actions/effects are in `crates/codegen/xai-grok-pager/src/app/actions.rs` and `effects/mod.rs`
- ACP interaction is via `xai-acp-lib/src/lib.rs`

**Sources:** [crates/codegen/xai-acp-lib/src/lib.rs:27](), [crates/codegen/xai-grok-pager/src/app/actions.rs:145-146](), [crates/codegen/xai-grok-pager/src/app/effects/mod.rs:50-51]().

---

## Child Pages

- [AppView and Event Dispatch](#3.1) — Overview of `AppView`, main event loop (`handle_input`), modal dialogs, how effects drive the state machine, and routing input/UI events.
- [Scrollback and Rendering](#3.2) — Manages scrollback state machine, supports block types (messages, tools, thinking indicators), layout and navigation, text selection and drag-copy, and the Markdown/Mermaid rendering pipeline.
- [Prompt Input and Slash Commands](#3.3) — Explorers `PromptWidget`, chip elements for attachments, slash command registry, `SlashController`, suggestions, and built-in commands.
- [Minimal Mode and PTY Wrapping](#3.4) — Details minimal TUI mode differences, mode switching, PTY session wrapping using `ptyctl`, and terminal clipboard integration.
- [Theming and Appearance](#3.5) — Explains built-in themes, TextMate grammar-based syntax highlighting, terminal graphics protocols, and appearance configuration options.
- [Dashboard and Multi-Agent View](#3.6) — Describes the Agent Dashboard UI, status indicators, transcript peeking, and leader-mode shared session architecture.

---

This page provides a high-level overview of the terminal UI layer (`xai-grok-pager`) architecture, illustrating the key components and data flow patterns that integrate user interaction with AI agent backends, rendering, and protocol communication.

**Sources:**  
[crates/codegen/xai-grok-pager-bin/Cargo.toml:9-22](),  
[crates/codegen/xai-grok-pager/Cargo.toml:18-38](),  
[crates/codegen/xai-grok-pager/src/app/app_view.rs:1-20](),  
[crates/codegen/xai-grok-pager/src/app/actions.rs:33-95](),  
[crates/codegen/xai-grok-pager/src/app/effects/mod.rs:4-51](),  
[crates/codegen/xai-grok-pager-render/Cargo.toml:39-40](),  
[crates/codegen/xai-acp-lib/src/lib.rs:1-30]()

---

