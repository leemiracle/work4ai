<!-- source: DeepWiki mcp.deepwiki.com · repo orhun/binsider · page 3 Terminal User Interface · fetched 2026-11-16 -->

# Terminal User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tui/event.rs](src/tui/event.rs)
- [src/tui/mod.rs](src/tui/mod.rs)
- [src/tui/ui.rs](src/tui/ui.rs)

</details>



This document covers the terminal user interface (TUI) system used in binsider. It explains how the application's interface is structured, rendered, and how it processes user interactions. For information about the underlying binary analysis functionality, see [Core Functionality](#2) and [Analyzer System](#2.2).

## Overview

Binsider implements a terminal-based user interface using the [ratatui](https://ratatui.rs/) library. The TUI system provides a rich, interactive experience for analyzing binary files through multiple views including general information, static analysis, dynamic analysis, string extraction, and hexdump capabilities.

The TUI system is responsible for:
1. Setting up and managing the terminal environment.
2. Handling user input events (keyboard and mouse) and internal async events.
3. Maintaining application state via the `State` struct.
4. Rendering the interface based on current state using the `render` function.
5. Processing commands from user input.

Sources: [src/tui/mod.rs:26-38](), [src/tui/ui.rs:73-91](), [src/tui/state.rs:18-56]()

## TUI Architecture

The Terminal User Interface is built around several key components that work together:

### System Architecture Diagram

```mermaid
classDiagram
    class "Tui<B: Backend>" {
        +terminal: Terminal<B>
        +events: EventHandler
        +paused: bool
        +init()
        +draw(state: State)
        +toggle_pause()
        +exit()
    }
    
    class "State" {
        +analyzer: Analyzer
        +tab: Tab
        +list: SelectableList
        +input: Input
        +logo: Logo
        +run_command(command: Command)
        +handle_tab(tab: Tab)
    }
    
    class "EventHandler" {
        +sender: mpsc::Sender<Event>
        +receiver: mpsc::Receiver<Event>
        +key_input_disabled: Arc<AtomicBool>
        +next()
        +stop()
    }
    
    class "ui.rs" {
        +render(state, frame)
        +render_general_info()
        +render_static_analysis()
        +render_dynamic_analysis()
    }
    
    class "Command" {
        <<enumeration>>
        OpenRepo
        ShowDetails
        Next/Previous
        RunDynamicAnalysis
        Exit
    }
    
    "Tui<B: Backend>" *-- "EventHandler" : owns
    "Tui<B: Backend>" ..> "ui.rs" : calls render()
    "EventHandler" ..> "Event" : produces
    "State" ..> "Command" : processes
    "ui.rs" ..> "State" : reads
```

Sources: [src/tui/mod.rs:31-38](), [src/tui/state.rs:18-56](), [src/tui/event.rs:36-47](), [src/tui/command.rs:20-50]()

### Terminal Interface (`Tui`)

The `Tui` struct is the main entry point for the terminal interface. It handles terminal setup, drawing, and cleanup:

- **Initialization**: Enables raw mode and the alternate screen using `crossterm` [src/tui/mod.rs:57-71]().
- **Drawing**: The `draw` method calls `ui::render` to paint the current `State` onto the terminal frame [src/tui/mod.rs:77-80]().
- **Lifecycle**: Manages pausing (e.g., for external commands) and clean exit [src/tui/mod.rs:88-121]().

For details, see [UI Rendering](#3.1).

### State Management

The `State` struct maintains the application's data model and UI context:

- **Navigation**: Tracks the active `Tab` (General, Static, Dynamic, Strings, Hexdump) [src/tui/ui.rs:38-51]().
- **Data**: Holds the `Analyzer` instance which contains the parsed binary data [src/tui/state.rs:21-22]().
- **Logic**: The `run_command` method updates the state and triggers any necessary operations like filtering or tab switching [src/tui/state.rs:86-373]().

For details, see [State Management](#3.2).

### Event Handling

The `EventHandler` manages an asynchronous event loop in a separate thread:

- **Input**: Captures keyboard, mouse, and resize events via `crossterm` [src/tui/event.rs:69-77]().
- **Async Results**: Receives results from background tasks, such as `FileStrings` or `TraceResult` [src/tui/event.rs:24-28]().
- **Ticks**: Sends periodic `Tick` events to drive UI animations (like the logo) [src/tui/event.rs:79-82]().

For details, see [Event Handling](#3.3).

## User Interface Components

The UI is organized into tabs, each focusing on a different aspect of binary analysis.

### Functional Decomposition

```mermaid
graph TD
    subgraph "src/tui/ui.rs"
        Render["render()"] --> TabSwitch{state.tab}
        TabSwitch -->|"Tab::General"| General["render_general_info()"]
        TabSwitch -->|"Tab::StaticAnalysis"| Static["render_static_analysis()"]
        TabSwitch -->|"Tab::DynamicAnalysis"| Dynamic["render_dynamic_analysis()"]
        TabSwitch -->|"Tab::Strings"| Strings["render_strings()"]
        TabSwitch -->|"Tab::Hexdump"| Hex["heh.render_frame()"]
    end

    subgraph "src/tui/widgets/"
        General --> SelectableList["SelectableList"]
        Static --> SelectableList
        Strings --> Table["ratatui::Table"]
    end
```

Sources: [src/tui/ui.rs:148-169](), [src/tui/ui.rs:38-51]()

### Main Tabs

1.  **General Tab**: Displays file metadata (size, permissions) and library dependencies extracted via `lddtree` [src/tui/ui.rs:203-256]().
2.  **Static Analysis Tab**: Provides deep-dives into ELF structures including Program Headers, Section Headers, and Symbol Tables [src/tui/ui.rs:258-283]().
3.  **Dynamic Analysis Tab**: Displays system call traces if the binary is executed via the tracer [src/tui/ui.rs:817-930]().
4.  **Strings Tab**: Lists extracted strings with search and filtering capabilities [src/tui/ui.rs:1018-1104]().
5.  **Hexdump Tab**: Integrates the `heh` crate for a full hexadecimal view of the binary [src/tui/ui.rs:161-168]().

### Custom Widgets

Binsider uses specialized widgets for its unique requirements:
- **Logo**: An animated ASCII art logo using `tui-big-text` shown during startup [src/tui/ui.rs:75-91]().
- **SelectableList**: A custom widget for handling lists with descriptions and selection state [src/tui/widgets/list.rs]().

For details, see [Custom Widgets](#3.4).

## Interaction Flow

The interaction follows a cycle: `Event` -> `Command` -> `State Change` -> `Render`.

| Component | Role | File Reference |
| :--- | :--- | :--- |
| **EventHandler** | Listens for raw `CrosstermEvent` and wraps them in `Event`. | [src/tui/event.rs:60-85]() |
| **State::handle_event** | Maps `Event::Key` to a `Command` based on current context. | [src/tui/state.rs:375-446]() |
| **State::run_command** | Executes the logic for a `Command` (e.g., `Command::NextTab`). | [src/tui/state.rs:86-373]() |
| **ui::render** | Consumes the updated `State` to produce the next UI frame. | [src/tui/ui.rs:74-171]() |

Sources: [src/tui/mod.rs:77-80](), [src/tui/state.rs:86-446]()

---

