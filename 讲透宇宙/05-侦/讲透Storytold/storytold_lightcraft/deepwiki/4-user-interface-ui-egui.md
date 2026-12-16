<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/lightcraft · page 4 User Interface (ui-egui) · fetched 2026-11-16 -->

# User Interface (ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/lightcraft-web/src/web.rs](apps/lightcraft-web/src/web.rs)
- [apps/lightcraft/src/main.rs](apps/lightcraft/src/main.rs)
- [crates/ui-egui/src/headless.rs](crates/ui-egui/src/headless.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/panels/detail.rs](crates/ui-egui/src/panels/detail.rs)
- [crates/ui-egui/src/panels/right.rs](crates/ui-egui/src/panels/right.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)

</details>



LightCraft's egui frontend (`crates/ui-egui`) provides a responsive, Lightroom-style desktop and web user interface built on top of `lightcraft-engine` [crates/ui-egui/src/lib.rs:1-5](). The UI architecture is intentionally thin: user actions are processed via `LightcraftApp::logic` and `LightcraftApp::ui`, translating user gestures, menus, and shortcuts into UI commands or direct mutations on the engine session [crates/ui-egui/src/lib.rs:3-5]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        AppLoop["App Execution Loop"]
        StateManagement["State & Preferences"]
        PanelsAndViews["Panels & Views"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        App["LightcraftApp (crates/ui-egui/src/lib.rs)"]
        UiState["UiState & AppSettings (crates/ui-egui/src/state.rs)"]
        Panels["panels::* (crates/ui-egui/src/panels/)"]
        Renderer["render::Renderer (crates/ui-egui/src/render/)"]
    end

    AppLoop --> App
    StateManagement --> UiState
    PanelsAndViews --> Panels
    PanelsAndViews --> Renderer
```

Sources: [crates/ui-egui/src/lib.rs:1-161](), [crates/ui-egui/src/state.rs:1-208]()

---

## 4.1 LightcraftApp, State & Services

The central entry point for the frontend is `LightcraftApp`, which manages the main state structure, per-catalog-revision caches, the underlying `Session`, and host-injected platform services [crates/ui-egui/src/lib.rs:75-161](). Host services (`Services`) handle platform-specific capabilities such as file dialogs, opening URLs, background writes, and library backups without leaking platform dependencies into the core crate [crates/ui-egui/src/lib.rs:74-108](). User preferences and window layout states are split between `UiState` and `AppSettings` [crates/ui-egui/src/state.rs:131-208]().

For details, see [LightcraftApp, State & Services](#4.1).

Sources: [crates/ui-egui/src/lib.rs:47-161](), [crates/ui-egui/src/state.rs:131-208]()

---

## 4.2 Menus, Shortcuts & UI Commands

Commands within the UI are registered globally through the `UI_COMMANDS` registry [crates/ui-egui/src/lib.rs:3-5](). Menu trees, native menu integrations, and keyboard shortcut dispatchers all query this registry to execute commands or evaluate enablement predicates [crates/ui-egui/src/lib.rs:3-5](). The system avoids duplicate handling by coordinating between egui's native shortcut handlers and host window definitions [crates/ui-egui/src/lib.rs:137-139]().

For details, see [Menus, Shortcuts & UI Commands](#4.2).

Sources: [crates/ui-egui/src/lib.rs:1-27]()

---

## 4.3 Panels & Views

The viewing layout dynamically adjusts depending on the active `ViewMode` (such as `PhotoGrid`, `Detail`, `Compare`, or `Survey`) [crates/ui-egui/src/state.rs:7-19]() and the active `RightPanel` selector (`Edit`, `Crop`, `Masking`, `Info`, etc.) [crates/ui-egui/src/state.rs:24-38](). The Detail view manages on-canvas gestures (brushing, spot healing, cropping, and grading) via coordinate mapping (`CanvasMap`), while side panels handle parameters, metadata inspectors, and library management trees [crates/ui-egui/src/panels/detail.rs:18-93](), [crates/ui-egui/src/panels/right.rs:1-46]().

For details, see [Panels & Views](#4.3).

Sources: [crates/ui-egui/src/state.rs:1-44](), [crates/ui-egui/src/panels/detail.rs:1-93](), [crates/ui-egui/src/panels/right.rs:1-46]()

---

## 4.4 UI Renderer & Texture Management

Image rendering and preview presentation rely on a priority queue, renderer slots, and stage caches (`StageCache`) to manage high-resolution texture uploads efficiently [crates/ui-egui/src/lib.rs:131](). For WebAssembly targets, `RenderOffload` coordinates background workers, while offscreen CPU rendering (`HeadlessView`) facilitates testing and background frame captures without an active GPU window compositor [crates/ui-egui/src/headless.rs:1-103]().

For details, see [UI Renderer & Texture Management](#4.4).

Sources: [crates/ui-egui/src/lib.rs:131](), [crates/ui-egui/src/headless.rs:1-103]()

---

```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        App["LightcraftApp"] --> Logic["LightcraftApp::logic"]
        App --> Ui["LightcraftApp::ui"]
        Logic --> Control["control channel"]
        Logic --> Persistence["pending catalog saves"]
        Ui --> RightPanel["panels::right::show"]
        Ui --> DetailView["panels::detail::show"]
        DetailView --> Canvas["CanvasMap"]
    end
```

Sources: [crates/ui-egui/src/lib.rs:110-160](), [crates/ui-egui/src/panels/detail.rs:70-93](), [crates/ui-egui/src/panels/right.rs:14-46]()

---

