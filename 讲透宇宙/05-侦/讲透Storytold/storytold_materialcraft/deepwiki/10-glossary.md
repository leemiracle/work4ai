<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/materialcraft · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/graph.rs](crates/core/src/graph.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/engine/src/file_cmds.rs](crates/engine/src/file_cmds.rs)
- [crates/engine/src/material_cmds.rs](crates/engine/src/material_cmds.rs)
- [crates/engine/src/node_cmds.rs](crates/engine/src/node_cmds.rs)
- [crates/engine/src/session.rs](crates/engine/src/session.rs)
- [crates/engine/src/view_cmds.rs](crates/engine/src/view_cmds.rs)
- [crates/engine/src/wire_cmds.rs](crates/engine/src/wire_cmds.rs)
- [crates/engine/tests/session.rs](crates/engine/tests/session.rs)
- [crates/eval/src/lib.rs](crates/eval/src/lib.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/preview.rs](crates/render/src/preview.rs)
- [crates/ui-egui/src/view3d.rs](crates/ui-egui/src/view3d.rs)
- [docs/architecture.md](docs/architecture.md)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)
- [docs/wires-and-alpha.md](docs/wires-and-alpha.md)

</details>



This page provides technical definitions and code pointers for core terms, data structures, evaluation concepts, and architectural patterns specific to MaterialCraft.

## Architectural and Workspace Terms

### Layers L0–L5
MaterialCraft is organized into a strict layered Cargo workspace crate architecture enforced by `cargo xtask layers` (`docs/architecture.md:5`). Lower layers cannot depend on higher layers, and everything below the UI (`ui-egui`) is pure Rust compatible with `wasm32-unknown-unknown` (`docs/architecture.md:6`).
* **L0 (`core`, `image`, `geom`)**: Document data models (`Package`, `Graph`, `Node`), copy-on-write image planes (`Image`), and 3D geometry primitives and BVH (`docs/architecture.md:10-14`).
* **L1 (`nodes`)**: Atomic node definitions, function operations, and pattern generators (`docs/architecture.md:15`).
* **L2 (`eval`, `formats`)**: Topological graph evaluation engine (`cook`), caching, and serialization codecs for `.sbs`, `.mcraft`, and `.mcmat` (`docs/architecture.md:17-21`).
* **L3 (`engine`, `render`)**: Session state management, undo history, command dispatch, and CPU ray-tracing renderer (`docs/architecture.md:22-26`).
* **L4 (`automation`)**: MCP server, JSON-lines RPC transport, and workspace sandboxing (`docs/architecture.md:27`).
* **L5 (`ui-egui`)**: The egui shell, graph canvas editors, and panel layout (`docs/architecture.md:28-29`).

Sources: `docs/architecture.md:5-31`

---

## Evaluation and Cooking Engine

### Cook / `cook`
The pure evaluation function that processes a graph from its topological inputs to generate computed `Image` outputs for each node (`docs/architecture.md:33-37`). Executed via `materialcraft_eval::cook` (`crates/eval/src/lib.rs:29`).

### `CookContext`
The runtime context structure passed into node evaluation functions (`fn(&CookContext) -> Result<Vec<Image>, String>`). It carries the output image size, evaluation seed, tiling configuration, input images by port index, resolved parameters, resource decoders, and exposed graph values (`docs/architecture.md:35-37`).

### Cooker / Background Cooking
The asynchronous worker thread architecture in the desktop UI (`crates/ui-egui/src/cook.rs`) that executes cooks on a package snapshot so the main egui UI thread remains responsive, drawing the last known cached results until fresh frames land (`docs/architecture.md:65-66`).

### Harness / Settle
* **Test Harness**: Automated UI testing infrastructure driven by `egui_kittest` (`docs/target-app-parity.md:36`).
* **View Settle (`SETTLE`)**: A timing threshold (e.g., `SETTLE = 0.15` seconds) where camera movement or window resize events must rest before triggering an expensive background full-quality 3D render job (`crates/ui-egui/src/view3d.rs:28-29`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    A["Graph Cook"] --> B["View Settle Delay"]
    B --> C["Background Cooker"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    D["materialcraft_eval::cook"] --> E["crates/eval/src/graph_execution.rs"]
    F["View3dState::busy()"] --> G["crates/ui-egui/src/view3d.rs:87-90"]
    H["Cache"] --> I["materialcraft_eval::Cache"]
    end

    A -.-> D
    B -.-> F
    C -.-> H
```
Sources: `docs/architecture.md:33-66`, `crates/eval/src/lib.rs:29`, `crates/ui-egui/src/view3d.rs:28-29`

---

## Document Model and Session Management

### `Session`
The central state container for an active editing context, housing open documents, active graphs, view states (`View2d`, `View3d`), undo history, and the shared evaluation cache (`crates/engine/src/session.rs:118-168`).

### `Snapshot`
A serializable representation of package structural state captured before edits occur, utilized by `DocumentHistory` to implement undo and redo transaction boundaries (`crates/engine/src/snapshot.rs`, `crates/engine/src/session.rs:165`).

### Base Parameters vs. Exposed Parameters
* **Base Parameters**: Internal configuration values defined directly on a node definition (e.g., blur intensity, levels low/high) (`crates/engine/tests/session.rs:29-33`).
* **Exposed Parameters (`ExposedParameter`)**: Graph-level public inputs that can be bound to arbitrary node parameters across the graph, enabling reusable materials and presets (`docs/architecture.md:10`, `crates/engine/tests/session.rs:65-67`).

### ComponentUsage
Identifiers defining the material channel semantics of graph outputs (e.g., `baseColor`, `normal`, `roughness`, `metallic`, `height`, `ao`, `emissive`, `opacity`) used when packing portable materials (`crates/core/src/lib.rs`, `crates/engine/src/material_cmds.rs:6`).

### Dot Reroute
A lightweight structural node type (`dot`) used on the graph canvas to route bezier connection wires cleanly around obstacles without introducing evaluation overhead (`docs/target-app-parity.md:28`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    A["Active Session"] --> B["Snapshot Undo"]
    C["Exposed Inputs"] --> D["Node Base Parameters"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    E["materialcraft_engine::Session"] --> F["crates/engine/src/session.rs:118-168"]
    G["materialcraft_engine::Snapshot"] --> H["crates/engine/src/snapshot.rs"]
    I["ExposedParameter"] --> J["crates/core/src/lib.rs"]
    end

    A -.-> E
    B -.-> G
    C -.-> I
```
Sources: `crates/engine/src/session.rs:118-168`, `crates/engine/tests/session.rs:29-67`, `crates/core/src/lib.rs`

---

## Graphs, Functions, and Patterns

### FX-Map
An advanced atomic pattern generation node supporting grid, quadtree, and scatter modes with per-instance pseudo-randomness and nested pattern generators (`docs/target-app-parity.md:29`).

### FunctionGraphTarget
The execution scope target identifying the calling context (e.g., pixel processor vs. standard function graph) when evaluating function graphs and variable lookups (`docs/control-protocol.md:88`, `docs/architecture.md:48-50`).

Sources: `docs/architecture.md:48-50`, `docs/control-protocol.md:88`, `docs/target-app-parity.md:29`

---

## File Formats

### `.sbs`
Substance XML/text package format representing graphs, nodes, connections, and exposed parameters, parsed and serialized by `materialcraft_formats::sbs` (`docs/architecture.md:20`, `crates/engine/src/material_cmds.rs:114`).

### `.mcraft`
The native MaterialCraft project container archive (a ZIP structure) bundling package data and embedded binary resources (bitmaps) (`docs/architecture.md:20`, `docs/target-app-parity.md:35`).

### `.mcmat`
A portable compiled material file export containing baked texture maps (`maps/*.png`), exposed parameters, presets, input manifests, and source package blobs designed for consumption by TextureCraft (`docs/target-app-parity.md:35`, `crates/engine/src/material_cmds.rs:58-116`).

Sources: `docs/architecture.md:20`, `docs/target-app-parity.md:35`, `crates/engine/src/material_cmds.rs:58-116`

---

## Rendering, Geometry, and UI

### Relief Displacement
A rendering technique where the graph's `height` output map subdivides and displaces actual mesh geometry vertices along their normals in the 3D preview viewport (`crates/render/src/preview.rs:87-137`).

### BVH (Bounding Volume Hierarchy)
A spatial acceleration structure built over triangle meshes (`Bvh::new`) to enable high-performance ray casting and intersection tests in the CPU ray tracing renderer (`crates/render/src/preview.rs:67-74`, `crates/geom`).

### Modality
UI execution states where active popups, prompt dialogs, file pickers, or unsaved-changes alerts block background menu actions and command dispatch (`docs/control-protocol.md:44`).

### INBOX
The workspace drag-and-drop ingestion mechanism for importing external assets, bitmaps, and archives directly into the application canvas (`docs/architecture.md:29`).

Sources: `docs/architecture.md:29`, `docs/control-protocol.md:44`, `crates/render/src/preview.rs:67-137`

---

## Automation and Control

### MCP (Model Context Protocol)
An rmcp-based automation server layer (`materialcraft-cli mcp`) exposing engine commands and parameter schemas to external agent drivers (`docs/control-protocol.md:7-9`, `docs/architecture.md:27`).

### Control Token
A security token (`MATERIALCRAFT_CONTROL_TOKEN` or generated via `<temp>/materialcraft-control-<port>.token` with `0600` permissions) required to authenticate TCP/JSON-lines control channel connections on `--control <port>` (`docs/control-protocol.md:14-19`).

Sources: `docs/control-protocol.md:7-23`, `docs/architecture.md:27`