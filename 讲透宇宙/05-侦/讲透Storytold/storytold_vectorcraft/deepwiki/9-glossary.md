<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/vectorcraft · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [crates/doc/src/appearance.rs](crates/doc/src/appearance.rs)
- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/doc/src/node.rs](crates/doc/src/node.rs)
- [crates/engine/src/cmd/fileio/pdf.rs](crates/engine/src/cmd/fileio/pdf.rs)
- [crates/engine/src/cmd/fileio/tests_pdf.rs](crates/engine/src/cmd/fileio/tests_pdf.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/pdf/src/encrypt.rs](crates/pdf/src/encrypt.rs)
- [crates/pdf/src/export.rs](crates/pdf/src/export.rs)
- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/pdf/src/patch.rs](crates/pdf/src/patch.rs)
- [crates/pdf/src/settings.rs](crates/pdf/src/settings.rs)
- [crates/pdf/src/tests_settings.rs](crates/pdf/src/tests_settings.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/ui-egui/src/dialogs/mod.rs](crates/ui-egui/src/dialogs/mod.rs)
- [crates/ui-egui/src/dialogs/save_pdf.rs](crates/ui-egui/src/dialogs/save_pdf.rs)
- [crates/ui-egui/src/io.rs](crates/ui-egui/src/io.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/development.md](docs/development.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/releasing.md](docs/releasing.md)
- [xtask/src/brands.rs](xtask/src/brands.rs)

</details>



## Purpose and Scope

This page provides full technical definitions of VectorCraft-specific architectural, geometric, rendering, and domain-specific terms. Each entry includes code pointers to the underlying Rust types, functions, and files that implement the concept, bridging natural language descriptions with concrete code entities.

---

## 1. Engine and Document State Core

### Session
The top-level execution context for the vector engine, managing active documents, global preferences, clipboard contents, and system state.
* **Code Pointer**: `crates/engine/src/lib.rs` (Session struct)
* **Implementation**: Acts as the central dispatcher for [`Session::execute`](crates/engine/src/lib.rs:1-5) which handles both engine and UI commands uniformly across the desktop app, CLI, and MCP server.

### DocState
Per-document editing state container wrapping the persistent document tree, selection set, undo history stack, revision counter, and view flags.
* **Code Pointer**: `crates/engine/src/lib.rs` (`DocState` struct, lines 90-141)
* **Implementation**: Maintains `doc` (`Arc<Document>`), `selection` (`Selection`), `history` (`History`), `revision` (`u64`), and active isolation containers.

### Interaction
An in-progress pointer drag or gesture session snapshot where live previews are applied without committing permanent undo steps until completion.
* **Code Pointer**: `crates/engine/src/lib.rs` (`Interaction` struct, lines 75-88)
* **Implementation**: Stores the intermediate document state, selection, and an optional preview pair (`preview: Option<(String, Value)>`) used to render feedback during tool drags.

### revision
A monotonic integer counter incremented on every structural, selection, or view-only modification within a `DocState`.
* **Code Pointer**: `crates/engine/src/lib.rs` (`DocState::revision`, line 99)
* **Implementation**: Used by UI components and state checkers to determine when to re-render or poll updates, distinct from a dirty flag (`DocState::is_dirty`).

### CoW node tree
A persistent, immutable data structure representing the document tree where children are wrapped in `Arc<Node>`, utilizing Copy-on-Write semantics.
* **Code Pointer**: `crates/doc/src/lib.rs` (lines 1-5), `crates/doc/src/node.rs`
* **Implementation**: Edits traverse through `Document::node_mut`, cloning only nodes on the path from the root to the edited node, making undo snapshots exceptionally cheap.

### Action transaction
A single atomic sequence of edits encapsulated by command execution or tool event loops that results in a single history undo entry.
* **Code Pointer**: `crates/engine/src/lib.rs` (`HistoryEntry`, lines 59-65)

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["User Gesture / Drag"] --> B["Atomic Undo Step"]
  end
  subgraph "Code Entity Space"
    C["vectorcraft_tools::Tool"] --> D["crates/engine/src/lib.rs:Session::execute"]
    D --> E["crates/engine/src/lib.rs:HistoryEntry"]
  end
```
* **Sources**: `crates/engine/src/lib.rs:59-141`, `crates/doc/src/lib.rs:1-5`, `crates/doc/src/node.rs`

---

## 2. Commands and Architecture

### CommandSpec
The immutable metadata and execution handle for every user-visible or programmatic action in VectorCraft.
* **Code Pointer**: `crates/engine/src/cmd/mod.rs` (`CommandSpec` struct, lines 91-104)
* **Implementation**: Defines stable IDs (e.g., `object.group`), menu paths, default keyboard shortcuts, parameter schemas, enablement predicates (`Enabled`), and run functions (`Run`).

### layer rules
Workspace layering constraints enforced across the 7-layer workspace model to prevent illegal cross-crate dependency violations.
* **Code Pointer**: `xtask/src/layers.rs`
* **Implementation**: Validates dependency directions (e.g., UI crates cannot be imported by engine or core crates) using automated lint checks via `cargo xtask layers`.

### brand-ok
Quality assurance and asset compliance checks ensuring logos, iconography, and visual branding adhere to project design standards.
* **Code Pointer**: `xtask/src/brands.rs`
* **Implementation**: Automated task suite verifying asset integrity and brand guideline adherence during continuous integration builds.

### clean-room
An independent, clean-room reimplementation strategy where all functionality is written from scratch in pure Rust without referencing proprietary source code or reverse-engineered binaries.
* **Code Pointer**: `README.md` (lines 11-15)
* **Implementation**: Ensures safe licensing (MIT OR Apache-2.0) and memory-safe SIMD vector rendering primitives.

```mermaid
graph TD
  subgraph "Natural Language Space"
    F["Clean-Room Design"] --> G["Workspace Layer Enforcement"]
  end
  subgraph "Code Entity Space"
    H["README.md"] --> I["xtask/src/layers.rs"]
    I --> J["xtask/src/brands.rs"]
  end
```
* **Sources**: `crates/engine/src/cmd/mod.rs:91-104`, `xtask/src/layers.rs`, `xtask/src/brands.rs`, `README.md:11-15`

---

## 3. Geometry, Layout, and Artboards

### artboard
A bounded rectangular region within a document serving as the primary canvas area for composition, export, and printing.
* **Code Pointer**: `crates/doc/src/setup.rs`, `crates/pdf/src/export.rs` (lines 105-115)
* **Implementation**: Documents contain an array of artboards (`doc.artboards`), each defining its own coordinate region and dimensions.

### pasteboard
The infinite working surface surrounding and supporting artboards where unassigned or transient artwork can be placed.
* **Code Pointer**: `crates/render/src/lib.rs` (RenderOptions background, lines 70-74)
* **Implementation**: Managed by the view renderer, rendered optionally with custom background color fillings or transparent space.

### bleed / TrimBox / MediaBox
Prepress geometry boundaries defining ink extensions past the final trim size, final page cuts, and physical media bounds.
* **Code Pointer**: `crates/pdf/src/export.rs` (`PageBoxes`, lines 28-29, 70-89)
* **Implementation**: Calculated via `PdfSettings::bleed_of` and translated into `krilla` export specifications for PDF/Print standards.

### Xf
Abbreviation for transformation matrices (`Affine` transforms) mapping document space coordinates to screen or export pixels.
* **Code Pointer**: `crates/geom/` (Affine implementation), `crates/engine/src/lib.rs` (`Affine` import, line 20)
* **Implementation**: Applied during rendering traversals and hit-testing routines to convert client viewports.

### isolation mode
A focused editing state where a specific container object, group, or layer is isolated, greying out and locking all other elements outside the isolation path.
* **Code Pointer**: `crates/engine/src/lib.rs` (`DocState::isolation`, line 106)
* **Implementation**: Alters tree traversal scopes during rendering and user event routing to constrain pointer operations to sub-nodes.
* **Sources**: `crates/doc/src/setup.rs`, `crates/pdf/src/export.rs:28-115`, `crates/render/src/lib.rs:70-74`, `crates/engine/src/lib.rs:20-106`

---

## 4. Appearance, Strokes, and Effects

### appearance stack
An ordered collection of multiple fill layers, stroke layers, and live effects attached to a single object node.
* **Code Pointer**: `crates/doc/src/appearance.rs` (`Appearance` struct, lines 8-84)
* **Implementation**: Allows non-destructive stacking of visual attributes (such as multiple dropshadows, strokes, and tints) evaluated sequentially during rendering.

### knockout group
A compositing group where child objects knock out (erase) underlying opacity within the same group before blending with the backdrop.
* **Code Pointer**: `crates/doc/src/node.rs` (`Knockout` enum, line 65)
* **Implementation**: Evaluated during PDF export and CPU rasterization to handle advanced transparency group interactions.

### opacity mask
A grayscale raster or vector mask defining transparency gradients where white represents total opacity and black represents transparency.
* **Code Pointer**: `crates/doc/src/node.rs` (`OpacityMask`, line 68), `crates/render/src/lib.rs` (`RenderOptions::mask_view`, line 94)
* **Implementation**: Rendered via isolated pass blending to apply complex feathered cuts and luminance-based masking to nodes.

### width profile
A taper curve applied along the length of a stroke path to vary its width dynamically from start to end.
* **Code Pointer**: `crates/doc/src/appearance.rs` (`WidthProfile`, line 57), `crates/doc/src/profiles.rs`
* **Implementation**: Processed by `vectorcraft_render` during stroke outline generation to expand variable-width paths into closed bezier fills.

### flattener preset
Configuration settings that dictate how complex vector transparency, overlapping text, and live effects are converted into flat paths and rasters for legacy or output constraints.
* **Code Pointer**: `crates/ui-egui/src/dialogs/flattener_presets.rs`, `crates/engine/src/cmd/flatten.rs`
* **Implementation**: Manages conversion profiles balancing vector fidelity against rasterization complexity.

### preserve editing
An option during PDF export that embeds the native `.vectorcraft` document payload directly into the PDF container.
* **Code Pointer**: `crates/pdf/src/export.rs` (lines 51-58)
* **Implementation**: Allows documents exported to PDF to be reopened in VectorCraft with full layers, groups, and live effects intact.
* **Sources**: `crates/doc/src/appearance.rs:8-84`, `crates/doc/src/node.rs:65-68`, `crates/render/src/lib.rs:94`, `crates/pdf/src/export.rs:51-58`, `crates/engine/src/cmd/flatten.rs`

---

## 5. Color and Prepress

### spot / global / tint swatch
Specialized color definitions in the swatch library: spot colors represent custom physical inks, global colors update all linked objects when modified, and tints represent percentage variations of base process/spot swatches.
* **Code Pointer**: `crates/doc/src/swatches.rs`, `crates/color/`
* **Implementation**: Managed within the document swatch table and resolved during color space transformations and separations generation.

### color group
A logical grouping or folder of related swatches used for harmonization, recoloring workflows, and theme management.
* **Code Pointer**: `crates/doc/src/swatches.rs` (`SwatchGroup` struct, line 87)
* **Implementation**: Serialized within the document model to organize palettes for tools like the Recolor Artwork dialog.

### registration
A special non-printing or universal printing ink color used for printer target marks and alignment guides that prints on all separation plates simultaneously.
* **Code Pointer**: `crates/doc/src/inks.rs`
* **Implementation**: Handled specially during PDF/Print export generation to ensure crop marks appear on every ink plate.

### ink planes
Color separation channels (Cyan, Magenta, Yellow, Black, plus spot plates) generated during prepress flattening and separations preview.
* **Code Pointer**: `crates/render/src/ink.rs` (`Ink` struct, line 30), `crates/doc/src/inks.rs`
* **Implementation**: Evaluated by the separations panel and print exporter to visualize individual ink plate densities and overprinting behavior.
* **Sources**: `crates/doc/src/swatches.rs`, `crates/doc/src/inks.rs`, `crates/render/src/ink.rs:30`

---

## 6. User Interface, Interactive, and Automation

### MCP (Model Context Protocol)
A JSON-RPC 2.0 protocol server running over stdio enabling AI agents to inspect document hierarchies, execute commands, and run workflow prompts.
* **Code Pointer**: `docs/mcp.md` (lines 1-134), `vectorcraft-cli mcp`
* **Implementation**: Provides two backends (Remote via control socket or Headless in-process engine) exposing 25 tools, resources, and prompt templates.

### control protocol
A loopback TCP JSON-lines server (`--control <port>`) allowing external processes to drive the application UI, execute commands, and inspect state live.
* **Code Pointer**: `docs/control-protocol.md` (lines 1-37), `apps/vectorcraft/src/control_server.rs`
* **Implementation**: Accepts one JSON request per line, routing methods like `engine.execute`, `ui.pointer`, and `document.inspect` directly to the running application shell.

### live_run
A UI preview pattern where widget adjustments (such as slider drags in panels) execute temporary session interactions so sliders provide live rendering feedback without bloating the undo stack.
* **Code Pointer**: `crates/ui-egui/src/panels/mod.rs` (lines 1-5), `crates/ui-egui/src/widgets/`
* **Implementation**: Routes values through session interaction buffers until the user releases the control, committing a single history entry.

### PanelDrag
An egui interaction state governing drag-and-drop operations within panels, such as reordering layers or dragging swatches onto objects.
* **Code Pointer**: `crates/ui-egui/src/panels/layers.rs`, `crates/ui-egui/src/panels/swatches.rs`
* **Implementation**: Intercepts pointer payloads to modify document trees or apply appearance styles via direct drag interaction.
* **Sources**: `docs/mcp.md:1-134`, `docs/control-protocol.md:1-37`, `crates/ui-egui/src/panels/mod.rs:1-5`