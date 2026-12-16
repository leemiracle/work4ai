<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/pdfcraft · page 5 Desktop UI (pdfcraft-ui-egui) · fetched 2026-11-16 -->

# Desktop UI (pdfcraft-ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/chrome.rs](crates/ui-egui/src/chrome.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/js_ui.rs](crates/ui-egui/src/js_ui.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/tests/control.rs](crates/ui-egui/tests/control.rs)
- [crates/ui-egui/tests/ui.rs](crates/ui-egui/tests/ui.rs)
- [crates/ui-egui/tests/viewer.rs](crates/ui-egui/tests/viewer.rs)
- [parity/acrobat-features.toml](parity/acrobat-features.toml)

</details>



## Purpose and Scope

The `pdfcraft-ui-egui` crate provides the desktop graphical user interface for PdfCraft, implemented using `egui` and `eframe` [crates/ui-egui/src/lib.rs:1-7](). It acts as the L7 presentation layer of the application shell, coordinating window chrome, interactive document canvas rendering, side panels, modal dialogs, and specialized tool interfaces. All underlying document parsing, modification, and state management are delegated to `pdfcraft-engine`, while `pdfcraft-ui-egui` focuses exclusively on layout grammar, user inputs, and visual presentation [crates/ui-egui/src/lib.rs:1-7]().

Sources: `crates/ui-egui/src/lib.rs:1-7]()`

---

## Architecture Overview

The desktop UI architecture revolves around the central `PdfCraftApp` struct, which manages active document sessions (`DocId`), viewports (`DocView`), workspace modes (`Mode`), floating quick-action tools (`QuickTool`), and panels.

```mermaid
graph TD
    subgraph "Presentation Layer (pdfcraft-ui-egui)"
        App["PdfCraftApp\n(crates/ui-egui/src/lib.rs)"] --> Chrome["Window Chrome & Mode Bar\n(crates/ui-egui/src/chrome.rs)"]
        App --> Canvas["Document Canvas DocView\n(crates/ui-egui/src/canvas.rs)"]
        App --> Panels["Side Panels & Dialogs\n(crates/ui-egui/src/panels.rs)"]
        App --> Control["ControlPlugin & ControlClient\n(crates/ui-egui/src/control.rs)"]
    end

    subgraph "Engine Layer (pdfcraft-engine)"
        App --> Session["Session & DocId Management"]
        App --> Edit["Edit Operations & Undo/Redo"]
    end

    App -.->|"Renders via"| Egui["egui / eframe Context"]

    style App fill:none,stroke:#000,stroke-width:2px
    style Session fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: High-level component architecture of `pdfcraft-ui-egui` linking app state structures to the `pdfcraft-engine` backend.*

Sources: `crates/ui-egui/src/lib.rs:73-164](), [crates/ui-egui/src/canvas.rs:85-163](), [crates/ui-egui/src/control.rs:105-168]()`

---

## 5.1 Application Shell & Window Chrome

For details, see [Application Shell & Window Chrome](#5.1).

The application shell maintains top-level window layout rules aligned with professional PDF suites [parity/acrobat-features.toml:1-10](). It handles `PdfCraftApp` state initialization, workspace `Mode` transitions (`AllTools`, `Read`, `Edit`, `Convert`, `Sign`), the tab strip (`tab_strip`), mode bar (`mode_bar`), window persistence, and file ingestion [crates/ui-egui/src/lib.rs:81-104](), [crates/ui-egui/src/chrome.rs:9-135]().

Sources: `crates/ui-egui/src/lib.rs:81-104](), [crates/ui-egui/src/chrome.rs:9-135]()`

---

## 5.2 Document Canvas & Viewing

For details, see [Document Canvas & Viewing](#5.2).

The document viewing subsystem is driven by `DocView`, managing page layouts (`Continuous`, `TwoUp`, `Single`), zoom levels, fit modes (`Fit::Width`, `Fit::Page`, `Fit::Height`), text selection, find/search integration (`Find`), marquee zoom, snapshots, and view navigation history [crates/ui-egui/src/canvas.rs:35-163](). Page images are requested asynchronously from the engine's render pool [crates/ui-egui/src/canvas.rs:1-6]().

Sources: `crates/ui-egui/src/canvas.rs:35-163]()`

---

## 5.3 Panels, Dialogs & Theming

For details, see [Panels, Dialogs & Theming](#5.3).

Side panels and modal dialogs provide access to secondary document metadata, bookmarks, layers, digital signatures, and accessibility check results. The UI supports light and dark themes through design tokens (`Tokens`), icon sets, and internationalization utilities [crates/ui-egui/src/lib.rs:107-232](), [crates/ui-egui/src/chrome.rs:46-54]().

Sources: `crates/ui-egui/src/lib.rs:107-232](), [crates/ui-egui/src/chrome.rs:46-54]()`

---

## 5.4 Tool UIs

For details, see [Tool UIs](#5.4).

Specialized interactive tools are exposed via floating quick-action toolbars and dedicated UI modules [crates/ui-egui/src/lib.rs:1-7], [crates/ui-egui/src/lib.rs:132-164](). These cover comment management, form authoring (`prepare`), fill and sign workflows, redaction markup, content editing, stamps, OCR execution, document optimization, and exporting.

Sources: `crates/ui-egui/src/lib.rs:1-7](), [crates/ui-egui/src/lib.rs:132-164]()`

---

## 5.5 Control Channel & UI Automation

For details, see [Control Channel & UI Automation](#5.5).

To facilitate headless testing and AI agent automation, `pdfcraft-ui-egui` includes an opt-in control channel plugin (`ControlPlugin`) and client (`ControlClient`) [crates/ui-egui/src/control.rs:1-31](). It captures AccessKit widget hierarchies, exposes a JSON-RPC loopback server for querying app state (`ui.state`), inspecting nodes (`ui.inspect`), synthesizing mouse/keyboard interactions (`ui.click`, `ui.type`, `ui.drag`), and capturing screenshots (`ui.screenshot`) [crates/ui-egui/src/control.rs:14-31]().

```mermaid
graph TD
    Client["ControlClient\n(crates/ui-egui/src/control.rs)"] -->|"Send JSON-RPC Request"| Loopback["Loopback Transport Server"]
    Loopback -->|"Queue Request"| ControlApp["Control Struct in PdfCraftApp\n(crates/ui-egui/src/control.rs)"]
    ControlApp -->|"Inject Input Events"| Plugin["ControlPlugin input_hook\n(crates/ui-egui/src/control.rs)"]
    Plugin -->|"Capture Widget Tree"| AccessKit["AccessKit Tree Update\n(output_hook)"]
    AccessKit -->|"Return State / Screenshot"| Client

    style Client fill:none,stroke:#000,stroke-width:1px
    style ControlApp fill:none,stroke:#000,stroke-width:2px
    style Plugin fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Control channel event loop integrating `ControlClient`, `ControlPlugin`, and AccessKit widget introspection.*

Sources: `crates/ui-egui/src/control.rs:1-168](), [crates/ui-egui/tests/control.rs:1-64]()`

---

