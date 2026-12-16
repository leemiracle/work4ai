<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/effectcraft · page 7 Desktop UI (ui-egui) · fetched 2026-11-16 -->

# Desktop UI (ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/panels/timeline.rs](crates/ui-egui/src/panels/timeline.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)
- [crates/ui-egui/tests/ui_timeline_zoom.rs](crates/ui-egui/tests/ui_timeline_zoom.rs)

</details>



The `ui-egui` crate implements the desktop graphical user interface for EffectCraft, leveraging the `egui` immediate mode GUI library. This frontend is designed to be modular and swappable, interfacing with the core `effectcraft-engine` through command invocation. It manages windowing, docking, panels, menus, and on-canvas interaction, providing a rich and responsive user experience.

This page provides an architectural overview of the `ui-egui` frontend, describing the lifecycle managed by `EffectcraftApp`, how docking and panels are organized, and how commands are invoked and dispatched. More detailed coverage of each area is available in the child pages linked below.

---

## EffectcraftApp Lifecycle and UI State

At the heart of the desktop UI is the `EffectcraftApp` struct [crates/ui-egui/src/lib.rs:167-174](). It encapsulates:

- The `effectcraft_engine::Session`—the core engine façade managing project data and command execution.
- `UiState` which holds transient frontend view state not affecting the project, such as current tool, panel layout, timeline zoom, and dialogs [crates/ui-egui/src/state.rs:1-188]().
- Playback and preview state including frame cache and audio output integration.
- Host hooks for asynchronous file dialogs, native menus, audio devices, clipboard, and system theme integration.

`EffectcraftApp` processes the egui frame loop, translating user input into actions by invoking commands on the engine or handling frontend-only commands. It manages modal dialogs, orchestrates updates to UI state, and invalidates for repaint as needed.

---

## Docking, Panels, and Workspaces

The UI uses a flexible docking system implemented by the `dock` module [crates/ui-egui/src/lib.rs:16]() and related code. The workspace consists of dock nodes that organize `PanelKind`s—the varieties of panels that make up the user interface.

Panels are defined and rendered in the `panels` module [crates/ui-egui/src/panels/mod.rs:1-174](). Panels correspond to logical UI units such as:

- Composition Viewer(s)
- Timeline and Graph Editor
- Project Browser
- Effect Controls
- Info, Character, Paragraph, Align panels
- Render Queue
- Audio Waveform and Scopes
- Media Browser
- Settings and Forms
- Tools: Paint, Puppet, Roto, Tracker, etc.

`EffectcraftApp` ensures the correct panels are constructed, updated, and arranged according to user preferences and workspace layouts. The docking system supports dragging panels, collapsing, grouping, and saving workspace states.

---

## Command Invocation and Menus

User interactions via menus, shortcuts, or tool actions ultimately invoke commands registered in the engine's `Session`. The `menus` module [crates/ui-egui/src/menus.rs:1-104]() acts as the single entry point for these commands through the function `menus::invoke()`. It decides whether a command is:

- An engine command, forwarded to `Session::execute()` 
- A UI-only command, handled by frontend UI logic (`frontend()` handler)

This unified entry point ensures all gestures and menu selections funnel through a standardized flow, supporting undo/redo, scripting, and automation.

The menu bar reflects the engine's After Effects-style menu tree, augmented with frontend-specific commands and keyboard shortcuts. The UI commands include common workflow actions such as playback control, timeline navigation, viewer zoom, layer nudging, revealing properties, and theme toggling.

Host-specific integration, such as native application menus on macOS/Linux/Windows and shortcut mapping, are handled here as well.

---

## Overview of Relationship Between Concepts

```mermaid
graph TD
    subgraph "Natural Language Space"
        U1[User Input]
        U2[Menus & Shortcuts]
        U3[Docked Panels]
        U4[Composition Viewer]
        U5[Timeline & Graph Editor]
        U6[Dialogs]
        U7[Playback Controls]
    end

    subgraph "Code Entity Space"
        C1[EffectcraftApp (crates/ui-egui/src/lib.rs)]
        C2[UiState (crates/ui-egui/src/state.rs)]
        C3[Docking System (crate::dock)]
        C4[Panels (crate::panels)]
        C5[menus::invoke (crates/ui-egui/src/menus.rs)]
        C6[Session (effectcraft_engine::Session)]
        C7[Playback & Frames (crates/ui-egui/src/frames.rs)]
        C8[Hooks (crates/ui-egui/src/lib.rs)]
    end

    U1 --> C5
    U2 --> C5
    C5 -->|forwards commands| C6
    C5 -->|handles UI| C1
    C1 --> C2
    C1 --> C3
    C3 --> C4
    C1 --> C4
    C1 --> C7
    C1 --> C6
    C1 --> C8
    U4 --> C4
    U5 --> C4
    U6 --> C1
    U7 --> C7
```

This diagram bridges user concepts to code entities: User input triggers command invocation; `EffectcraftApp` orchestrates state and docking; panels provide visual representation; the engine session runs commands; playback and host hooks support media and platform integration.

---

## Child Pages

For deeper exploration of the desktop UI, consult the following pages:

- **[App Shell, Docking and Menus](#7.1)**: Details on `EffectcraftApp` frame loop, docking system, `UiState`, menus, shortcuts, native menu integration, theme, and i18n.
- **[Composition Viewer and On-Canvas Tools](#7.2)**: Composition viewer rendering, gesture dispatch, snapping, overlay widgets, and interaction tools like puppet and roto.
- **[Timeline and Graph Editor](#7.3)**: Timeline rows and columns, time mapping, drag-and-snap, keyframe editing, markers, graph editor specifics.
- **[Panels Catalog](#7.4)**: Comprehensive look at all UI panels, including project panel, effect controls, info, text panels, render queue, media browser, and settings.
- **[Playback, Frames and Audio](#7.5)**: Playback state machine, RAM preview frame caching, audio output device handling, audio scrubbing, and waveform display.

---

## Summary

The `ui-egui` crate forms the rich desktop user interface layer of EffectCraft. It bridges the core engine with the user through a well-structured application shell (`EffectcraftApp`), flexible docking, comprehensive panels, and a unified command invocation system via menus and shortcuts. This architecture allows for consistent, extensible, and performant interaction with the motion graphics compositor engine.

---

Sources:  
- [crates/ui-egui/src/lib.rs:1-183]()  
- [crates/ui-egui/src/menus.rs:1-104]()  
- [crates/ui-egui/src/state.rs:1-188]()  
- [crates/ui-egui/src/panels/mod.rs:1-174]()  
- [crates/ui-egui/src/panels/timeline.rs:1-167]()  
- [effectcraft_engine/src/session.rs]()

---

