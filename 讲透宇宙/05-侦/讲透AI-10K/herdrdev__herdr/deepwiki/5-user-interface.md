<!-- source: DeepWiki mcp.deepwiki.com · repo herdrdev/herdr · page 5 User Interface · fetched 2026-11-19 -->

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

