<!-- source: DeepWiki mcp.deepwiki.com · repo codewhale-hq/Codewhale · page 3 Terminal UI (crates/tui/src/tui) · fetched 2026-11-16 -->

# Terminal UI (crates/tui/src/tui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [crates/tui/CHANGELOG.md](crates/tui/CHANGELOG.md)
- [crates/tui/src/tui/app.rs](crates/tui/src/tui/app.rs)
- [crates/tui/src/tui/app/init.rs](crates/tui/src/tui/app/init.rs)
- [crates/tui/src/tui/app/tests.rs](crates/tui/src/tui/app/tests.rs)
- [crates/tui/src/tui/app/types.rs](crates/tui/src/tui/app/types.rs)
- [crates/tui/src/tui/approval.rs](crates/tui/src/tui/approval.rs)
- [crates/tui/src/tui/mod.rs](crates/tui/src/tui/mod.rs)
- [crates/tui/src/tui/ui.rs](crates/tui/src/tui/ui.rs)
- [crates/tui/src/tui/ui/apply.rs](crates/tui/src/tui/ui/apply.rs)
- [crates/tui/src/tui/ui/event_loop.rs](crates/tui/src/tui/ui/event_loop.rs)
- [crates/tui/src/tui/ui/frame.rs](crates/tui/src/tui/ui/frame.rs)
- [crates/tui/src/tui/ui/tests.rs](crates/tui/src/tui/ui/tests.rs)
- [crates/tui/src/tui/underwater.rs](crates/tui/src/tui/underwater.rs)
- [crates/tui/src/tui/widgets/mod.rs](crates/tui/src/tui/widgets/mod.rs)

</details>



The `crates/tui` crate provides the interactive terminal user interface for Codewhale. It is responsible for managing the application state, handling user input, rendering the UI, and orchestrating interactions with the core agent engine and other services. This page offers a high-level overview of the TUI's architecture, with links to child pages for detailed explanations of each component.

The TUI is built using the `ratatui` library, providing a rich and responsive terminal experience. It features an event-driven architecture, where user input and internal events drive state changes and UI updates. Key aspects include managing the application's global state, rendering various views and modals, displaying conversation history, and providing interactive elements like the composer, sidebar, and work surface.

## TUI Architecture Overview

The TUI's architecture can be broadly categorized into several interconnected components:

```mermaid
graph TD
    A[User Input] --> B{Event Loop};
    B --> C[App State];
    C --> D[Views & Modals];
    C --> E[Transcript & History];
    C --> F[Sidebar & Work Surface];
    C --> G[Ambience & Notifications];
    C --> H[Keybindings];
    D --> I[Rendering];
    E --> I;
    F --> I;
    G --> I;
    H --> B;
    I --> J[Terminal Output];
    C -- "Dispatches Ops" --> K[Agent Engine];
    K -- "Emits Events" --> B;

    subgraph crates/tui/src/tui
        C; D; E; F; G; H; B; I;
    end
    subgraph crates/core/engine
        K;
    end
```
**Diagram 1: High-Level TUI Architecture**

Sources:
- [crates/tui/src/tui/ui.rs:1-44]()
- [crates/tui/src/tui/ui/event_loop.rs:1-5]()

## App State and Event Loop

The core of the TUI is the `App` struct, which holds the entire application state, including the conversation history, current view, user input, and various settings. The `App` struct is initialized with `TuiOptions` and `Config` [crates/tui/src/tui/app/init.rs:28-31](). The TUI operates on an event loop, continuously polling for user input (keyboard, mouse, paste) and events from the agent engine. These events trigger state updates within the `App` and subsequent UI re-renders. The event loop is responsible for dispatching actions based on user input and engine events, ensuring a responsive and interactive experience. It also manages the persistence actor for saving session data.

For details, see [App State and Event Loop](#3.1).

Sources:
- [crates/tui/src/tui/app.rs:1-84]()
- [crates/tui/src/tui/app/init.rs:28-31]()
- [crates/tui/src/tui/ui.rs:1-44]()
- [crates/tui/src/tui/ui/event_loop.rs:1-5]()

## Views, Modals and Settings

The TUI utilizes a `ViewStack` to manage different UI screens, including various `ModalKind`s and `ModalView`s [crates/tui/src/tui/app/types.rs:75-79](). This allows for a layered UI, where modals can overlay the main conversation view for specific interactions like picking models, providers, or sessions. The command palette provides quick access to commands, while settings persistence ensures user preferences are saved across sessions.

For details, see [Views, Modals and Settings](#3.2).

Sources:
- [crates/tui/src/tui/app/types.rs:75-79]()
- [crates/tui/src/tui/ui.rs:89-91]()
- [crates/tui/src/tui/views/mod.rs]()

## Transcript, History and Rendering

The conversation history is managed through `HistoryCell`s and a `TranscriptViewCache` [crates/tui/src/tui/history.rs](). The TUI renders the transcript, including markdown, diffs, and tool cards, using `ratatui` widgets. A pager allows users to navigate through long conversations, and activity details provide insights into ongoing agent operations. The phase strip and footer display contextual information and status updates.

For details, see [Transcript, History and Rendering](#3.3).

Sources:
- [crates/tui/src/tui/history.rs]()
- [crates/tui/src/tui/app.rs:39-41]()
- [crates/tui/src/tui/ui.rs:134-135]()
- [crates/tui/src/tui/widgets/mod.rs:86-116]()

## Sidebar, Work Surface and Mouse UI

The TUI features a sidebar for navigation and a work surface for displaying agent cards and workflow panels. The `WorkSurfacePlacement` enum [crates/tui/src/tui/work_surface.rs]() defines how the work surface is positioned. Mouse handling is integrated to provide a more intuitive interaction experience, allowing users to click on elements and scroll. Subagent routing is also managed within this area, showing the progress and status of delegated tasks.

For details, see [Sidebar, Work Surface and Mouse UI](#3.4).

Sources:
- [crates/tui/src/tui/ui.rs:121-126]()
- [crates/tui/src/tui/ui/apply.rs:146-148]()
- [crates/tui/src/tui/work_surface.rs]()

## Ambience: Pet Mode, Ocean and Notifications

The TUI includes ambient features like "Pet Mode" and "Ocean" animations, which provide visual feedback and enhance the user experience [CHANGELOG.md:12](). Notifications keep the user informed about important events, and custom glyphs are used for visual cues. These features often leverage vendored `ratatui` components for their rendering.

For details, see [Ambience: Pet Mode, Ocean and Notifications](#3.5).

Sources:
- [CHANGELOG.md:12]()
- [crates/tui/CHANGELOG.md:12]()
- [crates/tui/src/tui/widgets/mod.rs:63-76]()
- [crates/tui/src/tui/underwater.rs:29-37]()

## Keybindings and Accessibility

User interaction is heavily driven by keybindings, which are mapped to specific actions. The `HotbarActionCategory` and `HotbarDispatch` structs [crates/tui/src/tui/hotbar/actions.rs]() manage these actions. The TUI also considers accessibility concerns, including color compatibility and options for reduced motion, to ensure a usable experience for a wide range of users.

For details, see [Keybindings and Accessibility](#3.6).

Sources:
- [crates/tui/src/tui/hotbar/actions.rs]()
- [crates/tui/src/tui/app/tests.rs:78-98]()
- [crates/tui/src/tui/ui.rs:98-99]()
- [crates/tui/src/tui/color_compat.rs]()

---

