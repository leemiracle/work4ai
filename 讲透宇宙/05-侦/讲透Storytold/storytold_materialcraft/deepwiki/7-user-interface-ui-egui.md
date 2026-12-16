<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/materialcraft · page 7 User Interface (ui-egui) · fetched 2026-11-16 -->

# User Interface (ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/graph/input.rs](crates/ui-egui/src/graph/input.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/material_craft_app.rs](crates/ui-egui/src/material_craft_app.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/web_files.rs](crates/ui-egui/src/web_files.rs)
- [crates/ui-egui/src/windows.rs](crates/ui-egui/src/windows.rs)

</details>



## Overview and Purpose

The `crates/ui-egui` crate serves as the primary immediate-mode graphical user interface shell for MaterialCraft, implemented on top of `egui` and `eframe`. It bridges the underlying session state (`materialcraft_engine::Session`) and procedural material authoring model into a full-featured desktop and web application [crates/ui-egui/src/material_craft_app.rs:9-67](). 

The UI architecture manages application state via `MaterialCraftApp` and `UiState`, coordinates background workers, delegates rendering views (2D viewports, 3D viewports, graph canvases, and function/pattern editors), and handles command execution across input channels.

This is a parent page providing a high-level architectural overview. Detailed implementations are documented in the following child pages:
- [App Shell, Menus and Windows](#7.1) — `MaterialCraftApp`, `UiState`, docking, menus, modality, dialogs, toolbar, widgets, theme, updates UI, and unsaved prompts.
- [Graph Canvas Editor](#7.2) — Node canvas rendering, input/drag interaction, node cards, search/add-node menu, context menus, navigation, and frames.
- [Function and Pattern Editors](#7.3) — Function graph editor canvas, library drag, search, geometry/rendering, and FX-Map pattern editor.
- [Explorer, Library and Property Panels](#7.4) — Explorer tree, context menus, clipboard, node/function library browsers, and property panels for nodes, graphs, and inputs.
- [Background Cooking and Platform File IO](#7.5) — Cooker worker threads, cancellation, panic guards, native vs. wasm file dialogs, drag-drop inbox, and zip downloads.
- [Localization and Fonts](#7.6) — i18n modules, language switching tests, font loading, and localization parity documentation.

Sources: [crates/ui-egui/src/lib.rs:1-64](), [crates/ui-egui/src/material_craft_app.rs:9-67]()

---

## UI Architecture and Component Overview

The egui shell is organized into modular subsystems handling state management, command dispatch, canvas interaction, and viewports. The central application struct `MaterialCraftApp` holds the active `Session`, `UiState`, cooker worker handles, camera controllers, and editor states [crates/ui-egui/src/material_craft_app.rs:9-67]().

### System Component to Code Entity Mapping

The following diagram bridges natural language concepts of the user interface shell to their respective code entities and modules within `crates/ui-egui`.

```mermaid
graph TD
    App[""MaterialCraftApp shell""] --> State[""UiState configuration""]
    App --> Session[""materialcraft_engine::Session""]
    App --> Cooker[""cook::Cooker background worker""]
    App --> GraphView[""graph::GraphView canvas state""]
    
    subgraph "Shell and Windows"
        App --> Windows[""windows::show dialogs and prefs""]
        App --> Menus[""menus::CATALOG command definitions""]
        App --> Toolbar[""toolbar actions""]
    end

    subgraph "Editors and Viewports"
        GraphView --> Canvas[""graph::input node dragging and wires""]
        App --> Func[""function::FunctionEditor""]
        App --> Patt[""pattern::PatternEditor""]
        App --> View3D[""view3d::View3dState""]
        App --> View2D[""view2d::View2dState""]
    end

    subgraph "Platform IO"
        App --> WebFiles[""web_files::INBOX file polling""]
        App --> NativeDialogs[""native_dialogs::Dialogs""]
    end
```
Sources: [crates/ui-egui/src/material_craft_app.rs:9-67](), [crates/ui-egui/src/windows.rs:78-105](), [crates/ui-egui/src/menus.rs:88-136](), [crates/ui-egui/src/web_files.rs:44-52]()

---

## Sub-Topic Summary and Child Page Links

### 7.1 App Shell, Menus and Windows
The application shell initializes through `MaterialCraftApp::new` or `MaterialCraftApp::headless`, establishing the `egui` context, theme styling, and window layouts [crates/ui-egui/src/material_craft_app.rs:70-135](). Modals, dialogs (such as New Graph, Preferences, Shortcuts, and About), and menus are registered via unified command identifiers and menu catalogs [crates/ui-egui/src/windows.rs:78-117](), [crates/ui-egui/src/menus.rs:1-136]().
For details, see [App Shell, Menus and Windows](#7.1).

Sources: [crates/ui-egui/src/material_craft_app.rs:70-135](), [crates/ui-egui/src/windows.rs:78-117](), [crates/ui-egui/src/menus.rs:1-136]()

### 7.2 Graph Canvas Editor
The graph canvas editor manages node card placement, wire connections, zooming/panning camera transformations (`GraphCamera`), and interaction gestures (`GraphDrag`) [crates/ui-egui/src/graph/input.rs:14-110](). It processes user input for creating reroute dots, selecting node boxes, managing frames, and invoking context menus.
For details, see [Graph Canvas Editor](#7.2).

Sources: [crates/ui-egui/src/graph/input.rs:14-110]()

### 7.3 Function and Pattern Editors
Specialized graph editors embedded within or opened from the main canvas handle procedural function graphs and FX-Map pattern graphs. These editors support node library drag-and-drop operations, custom parameter binding, and real-time canvas preview rendering.
For details, see [Function and Pattern Editors](#7.3).

Sources: [crates/ui-egui/src/material_craft_app.rs:22-24]()

### 7.4 Explorer, Library and Property Panels
Sidebar and panel components include the package explorer tree, node and function library browsers, clipboard handlers, and property inspectors for nodes, graphs, folders, and exposed inputs. These panels interface directly with engine command dispatches to modify document state.
For details, see [Explorer, Library and Property Panels](#7.4).

Sources: [crates/ui-egui/src/material_craft_app.rs:25-30](), [crates/ui-egui/src/menus.rs:28-85]()

### 7.5 Background Cooking and Platform File IO
Background execution relies on worker threads driven by `cook::Cooker` to update node thumbnails and evaluate graphs asynchronously without blocking the UI thread. Platform file input/output is handled via native dialogs on desktop platforms and thread-safe inbox buffers (`INBOX`) for browser-based WASM file picking and drag-and-drop actions [crates/ui-egui/src/web_files.rs:44-52]().
For details, see [Background Cooking and Platform File IO](#7.5).

Sources: [crates/ui-egui/src/material_craft_app.rs:15-17](), [crates/ui-egui/src/web_files.rs:44-52]()

### 7.6 Localization and Fonts
Localization modules support multi-language strings through helper translation functions like `tr()`, alongside language-switching test suites and fallback font management (e.g., Arabic font support) configured in `UiFonts` [crates/ui-egui/src/material_craft_app.rs:63-63](), [crates/ui-egui/src/windows.rs:13-13]().
For details, see [Localization and Fonts](#7.6).

Sources: [crates/ui-egui/src/material_craft_app.rs:63-63](), [crates/ui-egui/src/windows.rs:13-13]()

---

## Event and Command Dispatch Flow

User actions in the UI shell (such as menu selections, shortcut triggers, or graph manipulations) are translated into string-keyed command requests processed by the engine session.

```mermaid
sequenceDiagram
    participant User as "User Interaction"
    participant App as "MaterialCraftApp"
    participant Keymap as "craft_keymap::egui::Dispatcher"
    participant Engine as "materialcraft_engine::Session"

    User->>Keymap: "Key press or Menu click"
    Keymap->>App: "Dispatches command id e.g. file.save"
    App->>Engine: "Execute command with JSON parameters"
    Engine-->>App: "Updates session / package state"
    App->>App: "Requests UI repaint and triggers Cooker"
```
Sources: [crates/ui-egui/src/material_craft_app.rs:9-67](), [crates/ui-egui/src/windows.rs:162-169]()

---

