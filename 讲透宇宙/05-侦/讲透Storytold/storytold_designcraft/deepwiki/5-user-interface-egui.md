<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/designcraft · page 5 User Interface (egui) · fetched 2026-11-16 -->

# User Interface (egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/ui-egui/src/chrome.rs](crates/ui-egui/src/chrome.rs)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/dock.rs](crates/ui-egui/src/dock.rs)
- [crates/ui-egui/src/icons.rs](crates/ui-egui/src/icons.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/object_control.rs](crates/ui-egui/src/object_control.rs)
- [crates/ui-egui/src/panels/interactive.rs](crates/ui-egui/src/panels/interactive.rs)
- [crates/ui-egui/src/toolbar.rs](crates/ui-egui/src/toolbar.rs)
- [crates/ui-egui/src/widgets.rs](crates/ui-egui/src/widgets.rs)

</details>



The `ui-egui` crate provides DesignCraft's desktop and web graphical user interface, built using the `egui` immediate-mode GUI framework [crates/ui-egui/src/lib.rs:1-7](). It establishes an Adobe InDesign-parity visual environment [ROADMAP.md:21-22] that interfaces directly with `designcraft-engine` [crates/ui-egui/src/lib.rs:1-5] via session state and command dispatch.

Sources: `crates/ui-egui/src/lib.rs:1-88`, `ROADMAP.md:21-22`

---

## Architecture Overview

The interface architecture connects user actions and input events to the core session state, routing view changes through `DesignApp` and executing edits via command registrations.

Diagram: UI Component Architecture
```mermaid
graph TD
    UI["DesignApp (crates/ui-egui/src/lib.rs)"] --> C["Chrome & Application Bar (crates/ui-egui/src/chrome.rs)"]
    UI --> M["Menus & Shortcuts (crates/ui-egui/src/menus.rs)"]
    UI --> T["Tools Panel (crates/ui-egui/src/toolbar.rs)"]
    UI --> D["Dock & Panels (crates/ui-egui/src/dock.rs)"]
    UI --> Dialogs["Dialog Manager (crates/ui-egui/src/dialogs.rs)"]
    UI --> Canvas["Canvas Renderer (crates/ui-egui/src/canvas.rs)"]
    UI --> Session["designcraft_engine::Session"]
```
Sources: `crates/ui-egui/src/lib.rs:1-44`, `crates/ui-egui/src/menus.rs:1-25`, `crates/ui-egui/src/chrome.rs:1-5`

---

## 5.1 Application Shell, Menus and Workspaces

The application shell establishes the primary window chrome, native-style menu bars, command lookup tables (`UI_COMMANDS` and `MENUS`), and docking panel states. The application bar coordinates document tabs, quick search, and global window states. 

For full details on command routing, toolbar widgets, and layout persistence, see [Application Shell, Menus and Workspaces](#5.1).

Sources: `crates/ui-egui/src/menus.rs:1-25`, `crates/ui-egui/src/chrome.rs:1-25`, `crates/ui-egui/src/lib.rs:102-129`

---

## 5.2 Canvas Rendering and View

The canvas handles viewport navigation, scale transformations (`Xf`), spread slots, pasteboard bounds, overscan calculations, and async render coordination. It translates user pan and zoom requests into spatial transformations while utilizing background workers for tile updates and damage patching.

For details on viewport management, transform math, and render synchronization, see [Canvas Rendering and View](#5.2).

Sources: `crates/ui-egui/src/lib.rs:27-27`

---

## 5.3 Panels and Task Bar

Panels provide specialized controls for document objects, styles, swatches, layers, and typography. The right dock supports both expanded tabbed panels and collapsed icon strips with flyout behaviors [crates/ui-egui/src/dock.rs:1-51], while the contextual task bar adjusts options dynamically based on selection state.

For details on panel layouts, specific inspectors, and interactive widgets, see [Panels and Task Bar](#5.3).

Sources: `crates/ui-egui/src/dock.rs:1-59`, `crates/ui-egui/src/object_control.rs:1-12`

---

## 5.4 Dialogs

Modal and non-modal dialogs use a unified `Dialog` structure where input fields are mapped to JSON representations [crates/ui-egui/src/dialogs.rs:1-3]. This design allows both interactive user edits and automated command channel manipulation (`ui.dialog.set` and `ui.dialog.confirm`). Measurement fields support unit parsing and arithmetic calculations.

Diagram: Dialog Execution Flow
```mermaid
graph TD
    Trigger["UserAction or Command"] --> NewDialog["Dialog::new (crates/ui-egui/src/dialogs.rs)"]
    NewDialog --> FieldMap["Dialog.fields: Map<String, Value>"]
    FieldMap --> UIEdit["egui Render Loop & Input"]
    UIEdit --> Confirm["Confirm / Submit"]
    Confirm --> EngineRun["Session::execute / App::run"]
```
Sources: `crates/ui-egui/src/dialogs.rs:1-88`

For details on specific dialog schemas, setup wizards, and field bindings, see [Dialogs](#5.4).

Sources: `crates/ui-egui/src/dialogs.rs:1-131`

---

## 5.5 Localization (i18n)

Localization manages interface strings through static translation tables and per-language modules. It provides fallback handling when keys are missing and supports dynamic switching of application menus, dialog titles, and panel headings.

For details on adding languages and translation table formats, see [Localization (i18n)](#5.5).

Sources: `crates/ui-egui/src/i18n.rs`

---

