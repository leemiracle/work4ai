<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/figcraft · page 5 Desktop & Web UI (ui-egui) · fetched 2026-11-16 -->

# Desktop & Web UI (ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/icons.rs](crates/ui-egui/src/icons.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [docs/control-protocol.md](docs/control-protocol.md)

</details>



The `crates/ui-egui` crate provides the graphical user interface shell for FigCraft, implemented using the `egui` immediate-mode GUI framework. It acts as a thin presentation layer over [`figcraft_engine::Session`], translating user interactions into engine commands and rendering state read from the document model and view controllers [crates/ui-egui/src/lib.rs:1-5]().

The frontend architecture is modular, separating concerns like canvas interactions, property panels, asset explorers, prototyping players, and platform integration services.

```mermaid
graph TD
    sub:App[""apps/figcraft (Host App)""] -->|""impls""| Tr[Services]
    sub:UI[""crates/ui-egui (Frontend Shell)""] -->|""contains""| FA[""FigApp""]
    sub:UI -->|""renders""| CS[""canvas::show""]
    sub:UI -->|""controls""| RP[""right panel / inspector""]
    FA -->|""drives""| SES[""figcraft_engine::Session""]
    CS -->|""submits jobs""| WK[""render_worker::Worker""]
```
*Sources: [crates/ui-egui/src/lib.rs:1-202](), [crates/ui-egui/src/canvas.rs:147-170]()*

Below is an overview of the subsystem components and their corresponding child pages.

---

## 5.1. Application Shell & Canvas

The core application state is managed within `FigApp`, which handles the active document session, window management, and UI layout states (`UiState`). Platform integration is abstracted through the [`Services`] trait, allowing desktop and web host applications to supply system file pickers, clipboard interaction, URL opening, and emergency crash recovery [crates/ui-egui/src/lib.rs:161-202]().

The central workspace view is handled by the canvas module (`crates/ui-egui/src/canvas.rs`), which maps screen coordinates to document page coordinates, manages zoom and pan transformations, dispatches pointer events to the engine tools, and renders overlays, selection boxes, alignment guides, and text editing preedits [crates/ui-egui/src/canvas.rs:1-145]().

For detailed implementation specifics, see [Application Shell & Canvas](#5.1).

```mermaid
graph TD
    FA[""FigApp""] -->|""delegates pointer""| CE[""pointer_event""]
    CE -->|""routes to tools""| EN[""figcraft_engine""]
    FA -->|""coordinates view""| CS[""canvas::show""]
    CS -->|""requests render""| RW[""render_worker::Worker""]
    RW -->|""textures""| CS
```
*Sources: [crates/ui-egui/src/lib.rs:3-5](), [crates/ui-egui/src/canvas.rs:115-180]()*, [crates/ui-egui/src/control.rs:1-26]()*

---

## 5.2. Inspector & Property Panels

The right-hand property sidebar (`right_panel`) dynamically adapts to the current document selection or tool mode, exposing sections for layout parameters, styling, fills, strokes, and variables [crates/ui-egui/src/lib.rs:48](). It leverages a robust widget library supporting expression evaluation in number fields (`field_math`), advanced color and style pickers, and layout constraints [crates/ui-egui/src/lib.rs:24,35,53,59]().

For detailed property panel breakdowns, see [Inspector & Property Panels](#5.2).

```mermaid
graph TD
    RP[""right::show""] --> LP[""layout_panel::show""]
    RP --> VP[""variables_panel::show""]
    RP --> SP[""style_picker::show""]
    LP --> FM[""field_math (Evaluation)""]
```
*Sources: [crates/ui-egui/src/lib.rs:35,48,53,59]() *

---

## 5.3. Layers, Assets, Menus & Dialogs

Document hierarchy and component assets are organized in navigation sidebars. The layer tree supports drag-and-drop reordering, keyboard navigation, and inline renaming [crates/ui-egui/src/lib.rs:34,36](). Asset and component browsers simplify reuse across projects [crates/ui-egui/src/lib.rs:9,16](). A comprehensive menu bar, modal dialog infrastructure, and shortcut handler coordinate global application commands [crates/ui-egui/src/lib.rs:22,40,51]().

For details on layer trees and dialog flows, see [Layers, Assets, Menus & Dialogs](#5.3).

```mermaid
graph TD
    UI[""FigApp UI""] --> L[""layers::show""]
    UI --> A[""assets_panel::show""]
    UI --> M[""menus::show""]
    UI --> D[""dialogs::show""]
    L --> LD[""list_drag::handle""]
```
*Sources: [crates/ui-egui/src/lib.rs:9,22,34,36,40,51]() *

---

## 5.4. Prototyping, Presentation & Dev Mode

FigCraft includes specialized UI modes for interactive prototyping and developer handoff. The prototyping subsystem handles screen transitions, interactive connections, gamepad inputs, and presentation views (`present`, `proto_canvas`) [crates/ui-egui/src/lib.rs:43-46](). Developer mode (`dev_mode`, `dev_compare`) provides inspection tools, CSS/code generation, and comment tracking [crates/ui-egui/src/lib.rs:20,21,15]().

For prototyping and inspection tools, see [Prototyping, Presentation & Dev Mode](#5.4).

```mermaid
graph TD
    Mode[""FigApp Mode Selection""] -->|""Present""| PR[""present::show""]
    Mode -->|""DevMode""| DM[""dev_mode::show""]
    Mode -->|""Prototype""| PE[""proto_editor::show""]
    PR --> PC[""proto_canvas::show""]
```
*Sources: [crates/ui-egui/src/lib.rs:20,21,43-46]() *

---

## 5.5. Theming, Icons & Localization

The user interface maintains a consistent visual identity using a custom procedural icon system (`icons::Icon`) rendered dynamically on a 16×16 grid without third-party asset dependencies [crates/ui-egui/src/icons.rs:1-7](). Theme management supports high-contrast and light/dark modes (`theme`), alongside localization catalogs (`i18n`) and CJK typography handling [crates/ui-egui/src/lib.rs:13,32,55]().

For design tokens, icons, and i18n workflows, see [Theming, Icons & Localization](#5.5).

```mermaid
graph TD
    UI[""egui::Ui""] --> IC[""icons::Icon::draw""]
    UI --> TH[""theme::Tokens""]
    UI --> I8[""i18n::tr""]
    IC --> Grid[""16x16 Pixel Grid""]
```
*Sources: [crates/ui-egui/src/icons.rs:1-7](), [crates/ui-egui/src/lib.rs:13,32,55]() *

---

