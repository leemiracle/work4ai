<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/wordcraft · page 6 User Interface (egui) · fetched 2026-11-16 -->

# User Interface (egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/wordcraft/src/file_dialogs.rs](apps/wordcraft/src/file_dialogs.rs)
- [crates/ui-egui/src/backstage.rs](crates/ui-egui/src/backstage.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/file_dialogs.rs](crates/ui-egui/src/file_dialogs.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/ribbon.rs](crates/ui-egui/src/ribbon.rs)
- [docs/ui-parity.md](docs/ui-parity.md)

</details>



## Purpose and Scope

The `wordcraft-ui-egui` crate serves as WordCraft's primary graphical front end [crates/ui-egui/Cargo.toml:6](). It delivers a Microsoft Word-style desktop and web interface comprising a title bar, Quick Access Toolbar, ribbon tabs, rulers, a page canvas, side panes, status bar, Backstage view, dialog modals, and localization support [crates/ui-egui/src/lib.rs:1-3](). 

The frontend acts as a thin presentation layer over `wordcraft-engine`, translating user interactions and programmatic control requests into command executions (`WordApp::run`) [crates/ui-egui/src/lib.rs:4-5](). 

```mermaid
graph TD
    UI["wordcraft-ui-egui"] --> |"Injects Services & UiState"| WA["WordApp"]
    WA --> |"Drives Session State"| SE["wordcraft-engine::Session"]
    SE --> |"Mutates Document"| DOC["wordcraft-doc"]
    WA --> |"Commands via Control API"| CR["ControlRequest"]
    
    subgraph "Code Entity Space"
        WA
        SE
        DOC
        CR
    end
```
*Sources: [crates/ui-egui/src/lib.rs:88-117](), [crates/ui-egui/src/control.rs:20-31]()*

---

## 6.1 WordApp State and Frame Loop

The core state of the egui application is encapsulated within `WordApp` [crates/ui-egui/src/app.rs:100](), which holds the document `Session` [crates/ui-egui/src/lib.rs:88](), persistent `UiState` [crates/ui-egui/src/lib.rs:143](), injected platform `Services` [crates/ui-egui/src/lib.rs:115](), canvas rendering structures [crates/ui-egui/src/canvas.rs:91-146](), and autosave metadata [crates/ui-egui/src/lib.rs:116](). 

The application frame loop processes events, tracks geometry changes through `window_geometry` [crates/ui-egui/src/window_geometry.rs:1-8](), updates recent file lists, and dispatches UI lifecycle hooks like `WordApp::logic` and `WordApp::ui` [crates/ui-egui/src/app.rs:100-447]().

```mermaid
graph TD
    Main["eframe::App::logic"] --> |"Calls logic"| WA_Logic["WordApp::logic"]
    WA_Logic --> |"Tracks Geometry"| WG["window_geometry::track"]
    Main_UI["eframe::App::ui"] --> |"Renders frame"| WA_UI["WordApp::ui"]
    Exit["eframe::App::on_exit"] --> |"Persists prefs"| Save["save_prefs"]

    subgraph "Code Entity Space"
        Main
        WA_Logic
        WG
        WA_UI
        Exit
        Save
    end
```
*Sources: [crates/ui-egui/src/app.rs:100-447](), [crates/ui-egui/src/window_geometry.rs:1-8]*

For deep technical details on service injection, state serialization, window geometry tracking, and the background autosave inbox, see [WordApp State and Frame Loop](#6.1).

*Sources: [crates/ui-egui/src/app.rs:100-447](), [crates/ui-egui/src/lib.rs:88-183](), [crates/ui-egui/src/window_geometry.rs:1-8]()*

---

## 6.2 Document Canvas

The document canvas, defined in `crates/ui-egui/src/canvas.rs`, is responsible for rendering document pages on a grey background [crates/ui-egui/src/canvas.rs:1-2](). It uses cached page textures or full-resolution tiles for very tall pages. On top of this, `egui` draws the caret, selection, rulers, and handles mouse editing [crates/ui-egui/src/canvas.rs:2-3](). The `CanvasState` struct manages textures, tiles, page content fingerprints, scroll behavior, caret visibility, and various drag states [crates/ui-egui/src/canvas.rs:91-146]().

For details on page geometry mapping, rendering display lists, and event handling within the view area, see [Document Canvas](#6.2).

*Sources: [crates/ui-egui/src/canvas.rs:1-146]()*

---

## 6.3 Chrome: Ribbon, Panes, Backstage and Dialogs

The UI chrome encompasses the application's surrounding elements. The `ribbon` module [crates/ui-egui/src/ribbon.rs:1]() draws the tab strip and each tab's groups, with controls running commands by ID [crates/ui-egui/src/ribbon.rs:1](). The `backstage` module [crates/ui-egui/src/backstage.rs:1]() handles the File tab, including Home/New, Open, Info, Save As, Print, Export, Close, Options, and About pages [crates/ui-egui/src/backstage.rs:10-22](). Dialogs, defined in `crates/ui-egui/src/dialogs.rs`, cover various functionalities like Font, Paragraph, Find & Replace, Insert Table, Page Setup, and more, all ending by running a command [crates/ui-egui/src/dialogs.rs:1-7]().

For details on widget layouts, dialog routing, theme definitions, and credits generation, see [Chrome: Ribbon, Panes, Backstage and Dialogs](#6.3).

*Sources: [crates/ui-egui/src/ribbon.rs:1-79](), [crates/ui-egui/src/backstage.rs:1-60](), [crates/ui-egui/src/dialogs.rs:1-60]()*

---

## 6.4 Internationalization

WordCraft provides multi-language support through an internal string translation system (`tl!` macro and `i18n::t`) [crates/ui-egui/src/lib.rs:18-22](). The `i18n` module [crates/ui-egui/src/i18n.rs:1]() manages the translation catalog, which is built from TSV files [crates/ui-egui/src/i18n.rs:1-100](). This system allows for localization of UI strings, ensuring the application can be presented in different languages.

For details on catalog handling, translation fallback mechanisms, and localization testing harnesses, see [Internationalization](#6.4).

*Sources: [crates/ui-egui/src/lib.rs:18-22](), [crates/ui-egui/src/i18n.rs:1-100]()*

---

