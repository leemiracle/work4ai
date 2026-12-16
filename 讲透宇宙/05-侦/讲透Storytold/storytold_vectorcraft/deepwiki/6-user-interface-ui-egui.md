<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/vectorcraft · page 6 User Interface (ui-egui) · fetched 2026-11-16 -->

# User Interface (ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/tooling.rs](crates/engine/src/tooling.rs)
- [crates/tools/src/lib.rs](crates/tools/src/lib.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/chrome.rs](crates/ui-egui/src/chrome.rs)
- [crates/ui-egui/src/i18n/zh-hant.tsv](crates/ui-egui/src/i18n/zh-hant.tsv)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/panels/properties.rs](crates/ui-egui/src/panels/properties.rs)
- [crates/ui-egui/src/panels/transform.rs](crates/ui-egui/src/panels/transform.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)

</details>



## Purpose and Scope

The `ui-egui` crate provides VectorCraft's immediate-mode graphical user interface, built on top of `egui` and `eframe`. It serves as the primary frontend for desktop and web hosts, translating user input (pointer events, keyboard shortcuts, menu clicks, panel sliders, and dialog forms) into structured commands dispatched to `vectorcraft-engine` [crates/ui-egui/src/lib.rs:1-5](). 

As a parent page, this document outlines the high-level architecture of the user interface frontend, including the application loop, document canvas, panel registry, dialog framework, menu system, and localization assets. For detailed technical implementations, refer to the child pages linked below.

- [App Shell, State and Canvas](#6.1) — Lifecycle, view persistence, canvas rendering, and screen-document coordinate transformations (`Xf`) [crates/ui-egui/src/canvas.rs:17-61]().
- [Panels and Widgets](#6.2) — Icon panel dispatch, properties, transform panels, and shared widgets [crates/ui-egui/src/panels/mod.rs:65-107]().
- [Dialogs Framework](#6.3) — JSON-backed dialog state and form field bindings [crates/ui-egui/src/state.rs:183-190]().
- [Menus, Toolbar, Shortcuts and Workspaces](#6.4) — Application bar, menu structure, workspace switcher, and native menu bridges [crates/ui-egui/src/chrome.rs:18-106]().
- [Localization and Assets](#6.5) — Internationalization TSV catalogs and embedded asset management [crates/ui-egui/src/i18n/zh-hant.tsv:1-19]().

Sources: `crates/ui-egui/src/lib.rs:1-5`, `crates/ui-egui/src/canvas.rs:17-61`, `crates/ui-egui/src/panels/mod.rs:65-107`, `crates/ui-egui/src/state.rs:183-190`, `crates/ui-egui/src/chrome.rs:18-106`, `crates/ui-egui/src/i18n/zh-hant.tsv:1-19`

---

## Architecture and Command Flow

The UI layer remains deliberately thin: all document modifications and state queries flow through `VectorcraftApp::run`, which bridges frontend interactions with the core `Session` and command registry [crates/ui-egui/src/lib.rs:3-5](). 

```mermaid
graph TD
    UI["VectorcraftApp (ui-egui)"] -->|AppRun/Command| Engine["Session (vectorcraft-engine)"]
    Canvas["canvas.rs"] -->|PointerEvent| Tools["crates/tools"]
    Tools -->|Action::Preview/Commit| Engine
    Panels["panels/mod.rs"] -->|ui.run| Engine
    Engine -->|DocState/Revision| UI

    sub5["Code Entity Mapping"]
    UIClass["VectorcraftApp"]
    SessionClass["vectorcraft_engine::Session"]
    CanvasMod["vectorcraft_egui::canvas"]
    
    style UI fill:none,stroke:#333,stroke-width:2px
    style Engine fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: High-level command and event routing from UI components to the engine session.*

Sources: `crates/ui-egui/src/lib.rs:1-5`, `crates/ui-egui/src/canvas.rs:1-12`, `crates/ui-egui/src/panels/mod.rs:1-5`

---

## 6.1 App Shell, State and Canvas

The application shell manages the main window frame, platform services integration (`Services`), background worker threads, and recovery stores [crates/ui-egui/src/lib.rs:161-204](). 

The document canvas handles pointer routing, rulers, and view transformations (`Xf`) converting between screen points (`Pos2`) and document coordinates (`Point`) [crates/ui-egui/src/canvas.rs:1-61](). It supports zooming, panning, rotation, and artboard fitting [crates/ui-egui/src/canvas.rs:120-148]().

For detailed mechanics, see [App Shell, State and Canvas](#6.1).

Sources: `crates/ui-egui/src/lib.rs:161-204`, `crates/ui-egui/src/canvas.rs:1-148`

---

## 6.2 Panels and Widgets

VectorCraft features a rich set of dockable and floating panels modeled after Illustrator's Essentials workspace. Panels such as `swatches`, `color`, `stroke`, `transparency`, `appearance`, `transform`, and `layers` are registered centrally and dispatched dynamically via `show_icon_panel` [crates/ui-egui/src/panels/mod.rs:65-107]().

The Properties panel (`properties.rs`) and Transform panel (`transform.rs`) adapt contextually based on the active selection (e.g., paths, text frames, or images) [crates/ui-egui/src/panels/properties.rs:12-80]().

For detailed mechanics, see [Panels and Widgets](#6.2).

Sources: `crates/ui-egui/src/panels/mod.rs:65-107`, `crates/ui-egui/src/panels/properties.rs:12-80`, `crates/ui-egui/src/panels/transform.rs:24-138`

---

## 6.3 Dialogs Framework

Modal dialogs utilize a JSON-backed state model (`Dialog`) containing a kind identifier and a map of string-valued fields [crates/ui-egui/src/state.rs:183-190](). This uniform binding representation allows automated control channels and test scripts to inspect and drive dialog forms without fragile UI scraping.

For detailed mechanics, see [Dialogs Framework](#6.3).

Sources: `crates/ui-egui/src/state.rs:183-190`

---

## 6.4 Menus, Toolbar, Shortcuts and Workspaces

Window chrome is partitioned into several functional areas:
- **Application Bar**: Houses the brand mark, Home button, main menu bar or native menu integration, Discord link, command palette search, and workspace switcher [crates/ui-egui/src/chrome.rs:18-106]().
- **Control Bar**: Context-sensitive top bar exposing quick attributes, alignment helpers, and live parameters based on the current selection [crates/ui-egui/src/chrome.rs:109-129]().
- **Toolbar & Workspaces**: Manages active tools, shortcut mappings, and layout presets.

For detailed mechanics, see [Menus, Toolbar, Shortcuts and Workspaces](#6.4).

Sources: `crates/ui-egui/src/chrome.rs:18-129`

---

## 6.5 Localization and Assets

The interface supports localized string lookups via TSV translation catalogs (e.g., Traditional Chinese `zh-hant.tsv`) using the `tl!` macro [crates/ui-egui/src/lib.rs:8-14, crates/ui-egui/src/i18n/zh-hant.tsv:1-19](). Icon vector data, fonts, and branding assets are embedded directly into the binary or loaded from the `assets/` directory.

For detailed mechanics, see [Localization and Assets](#6.5).

Sources: `crates/ui-egui/src/lib.rs:8-14`, `crates/ui-egui/src/i18n/zh-hant.tsv:1-19`

---

