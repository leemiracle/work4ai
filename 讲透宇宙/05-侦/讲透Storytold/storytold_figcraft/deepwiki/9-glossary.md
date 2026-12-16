<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/figcraft · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [crates/doc/src/node.rs](crates/doc/src/node.rs)
- [crates/doc/src/props.rs](crates/doc/src/props.rs)
- [crates/engine/src/cmd/props.rs](crates/engine/src/cmd/props.rs)
- [crates/engine/src/codegen.rs](crates/engine/src/codegen.rs)
- [crates/engine/src/devinspect.rs](crates/engine/src/devinspect.rs)
- [crates/engine/src/inspect.rs](crates/engine/src/inspect.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/live.rs](crates/engine/src/live.rs)
- [crates/format/src/fig/assets_tests.rs](crates/format/src/fig/assets_tests.rs)
- [crates/format/src/fig/export.rs](crates/format/src/fig/export.rs)
- [crates/format/src/fig/map.rs](crates/format/src/fig/map.rs)
- [crates/format/src/rest/mod.rs](crates/format/src/rest/mod.rs)
- [crates/format/src/rest/props.rs](crates/format/src/rest/props.rs)
- [crates/layout/src/lib.rs](crates/layout/src/lib.rs)
- [crates/mcp/src/tools.rs](crates/mcp/src/tools.rs)
- [crates/ui-egui/src/live.rs](crates/ui-egui/src/live.rs)
- [docs/collab-protocol.md](docs/collab-protocol.md)
- [docs/collaboration-parity.md](docs/collaboration-parity.md)
- [docs/file-format-parity.md](docs/file-format-parity.md)
- [docs/gaps.md](docs/gaps.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/server.md](docs/server.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)

</details>



## Purpose and Scope

This wiki page provides full technical definitions for FigCraft-specific terms across its pure-Rust architecture. Each term includes architectural roles, data flow patterns, and direct code pointers into the codebase at `https://github.com/storytold/figcraft`. 

---

## 1. Engine Core & Execution

### Session
The central coordination state machine holding the active `Document`, undo/redo `History`, `ViewState`, and selected nodes [crates/engine/src/lib.rs:110-125](). All user actions, UI interactions, API calls, and MCP requests execute transactions through `Session::execute`.
* **Sources:** [crates/engine/src/lib.rs:1-125]()

### CommandSpec
A declarative specification struct defining a stable command identifier (e.g., `node.create`, `align.left`), parameters schema, validation rules, and execution handler [crates/engine/src/lib.rs:59](). Commands are retrieved via registry functions `all_commands()` and `find_command()` [crates/engine/src/lib.rs:59]().
* **Sources:** [crates/engine/src/lib.rs:59]()

### Normalize
A post-execution transformation pass applied to a document state to ensure invariants hold (e.g., auto layout constraints, bounding box rects, non-overlapping indices, and hierarchy integrity). Normalization runs automatically within transaction commit boundaries.
* **Sources:** [crates/engine/src/lib.rs:1-7]()

### Overlay
A transient UI layer or modal construct rendered above the canvas (such as context menus, popovers, or prototyping overlay screens). In prototyping, overlays specify positioning behavior (`OverlayPosition`) relative to trigger elements [crates/format/src/fig/export.rs:25]().
* **Sources:** [crates/format/src/fig/export.rs:25](), [crates/engine/src/lib.rs:1-55]()

### Drag Slop
A minimum pixel displacement threshold applied to pointer event handlers to distinguish between a simple click/selection and an intentional drag gesture, preventing accidental micro-drags during canvas interactions.
* **Sources:** [crates/engine/src/lib.rs:55-64]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Action"] --> B["Command Dispatch"]
        B --> C["Transaction Execution"]
        C --> D["State Normalization"]
    end
    subgraph "Code Entity Space"
        A1["PointerEvent / UI Action"] --> B1["Session::execute"]
        B1 --> C1["CommandSpec handlers in crates/engine/src/cmd/"]
        C1 --> D1["Document::normalize / HistoryEntry commit"]
    end
    A --> A1
    B --> B1
    C --> C1
    D --> D1
```
*Sources:* [crates/engine/src/lib.rs:1-125](), [crates/engine/src/lib.rs:59]()

---

## 2. Document Model & Layout

### Node Changes
The core change-tracking unit used in `.fig` binary formats and synchronization logs [crates/format/src/fig/export.rs:8](). A node change records a layer's `guid`, parent relationship, sibling position index (`parentIndex`), and specific property updates [crates/format/src/fig/export.rs:8](), [crates/format/src/fig/map.rs:5]().
* **Sources:** [crates/format/src/fig/export.rs:8](), [crates/format/src/fig/map.rs:1-10]()

### Auto Layout
A flexbox and grid-based layout engine implemented in `crates/layout` and managed via `AutoLayout` structs [crates/format/src/fig/export.rs:28](). It automatically computes child positions and dimensions based on padding, gap rules, alignment (`mainAlign`, `crossAlign`), and wrapping policies [docs/mcp.md:76-105]().
* **Sources:** [docs/mcp.md:76-105](), [crates/format/src/fig/export.rs:28]()

### Hug / Fill
Layout sizing modes (`Sizing::Hug` and `Sizing::Fill`) governing how auto layout frames and children resize along constraints [docs/mcp.md:78-82](). `Hug` sizes an element to fit its content dimensions, while `Fill` causes a child to stretch and share available parent space proportionally (similar to CSS flexbox flex-grow) [docs/mcp.md:78-82]().
* **Sources:** [docs/mcp.md:78-82]()

### Vector Network
An advanced vector editing model that supersedes traditional paths by storing vertices, segments, and face loops explicitly rather than a single ordered bezier sequence [README.md:103](), [crates/format/src/fig/export.rs:47](). This allows multi-directional branching, per-point corner radii, and non-destructive boolean join operations.
* **Sources:** [README.md:103](), [crates/format/src/fig/export.rs:47-50]()

### Variable Binding
The mapping mechanism connecting node properties (such as fill colors, stroke widths, corner radii, or text content) to dynamic variables defined in document collections [crates/format/src/fig/assets_tests.rs:44-102](). Bindings are stored in the `bound` map on `Node` [crates/format/src/fig/assets_tests.rs:78-102]().
* **Sources:** [crates/format/src/fig/assets_tests.rs:44-102]()

### Extended Collections
A variables feature supporting multiple variable collections, hierarchical overrides, scopes, and mode resolution (e.g., Light vs. Dark theme modes across variable values) [ROADMAP.md:5](), [crates/format/src/fig/assets_tests.rs:48-52]().
* **Sources:** [ROADMAP.md:5](), [crates/format/src/fig/assets_tests.rs:48-52]()

---

## 3. File Formats & Serialization

### Kiwi
A binary schema serialization format used by Figma's `.fig` file format [crates/format/src/fig/export.rs:2](). FigCraft includes a generic Kiwi decoder/encoder (`crates/format/src/fig/kiwi.rs`) that parses raw-deflate chunks, schema definitions, and binary node messages [crates/format/src/fig/export.rs:2-8]().
* **Sources:** [crates/format/src/fig/export.rs:2-8]()

### Parity
The quantitative and qualitative measure of feature completeness, menu equivalence (211/211 commands), and rendering accuracy compared to Figma Design [ROADMAP.md:16](), [docs/target-app-parity.md:18](). Tracked via automated checklists (`cargo xtask parity`) and parity documentation suites [docs/target-app-parity.md:1-10]().
* **Sources:** [ROADMAP.md:16](), [docs/target-app-parity.md:1-10]()

### Xtask
A Cargo workspace utility pattern implemented in workspace tooling to execute custom automation tasks (such as running parity checks, benchmarking, building web assets, or packaging releases) via `cargo xtask` [ROADMAP.md:16](), [Cargo.toml]().
* **Sources:** [ROADMAP.md:16](), [Cargo.toml]()

### Web-Release
A specialized build profile and packaging target configuration optimized for compiling the FigCraft engine and egui frontend to WebAssembly (`figcraft-web`), managing asset embedding and DOM bootstrap [ROADMAP.md:8](), [docs/mcp.md:24]().
* **Sources:** [ROADMAP.md:8](), [docs/mcp.md:24]()

---

## 4. Collaboration, State & Sync

### Join Code
A short, human-readable alphanumeric string (e.g., `K7M-2QX-9TD`) representing a secure reference to a specific file share link on `figcraft-server` [docs/server.md:74-83](). Typing a join code resolves the underlying token without exposing raw URL links [docs/server.md:97-101]().
* **Sources:** [docs/server.md:74-101]()

### Owner Token
A cryptographic authorization token granted upon publishing a file to a public `figcraft-server` instance [docs/server.md:14](), [docs/server.md:68](). It allows the file's creator to manage, update, share, or remove the document across sessions without requiring user accounts [docs/server.md:68-71]().
* **Sources:** [docs/server.md:14](), [docs/server.md:68-71]()

### Spotlight
A real-time collaboration feature that forces a spectator's canvas viewport to lock onto and follow another active participant's camera movement and selection during a live session [ROADMAP.md:5]().
* **Sources:** [ROADMAP.md:5](), [crates/engine/src/live.rs:1-36]()

### Cursor Chat
A live presence feature allowing collaborating users to type short transient chat messages attached directly to their moving cursors on the shared canvas [ROADMAP.md:5]().
* **Sources:** [ROADMAP.md:5](), [crates/ui-egui/src/live.rs:1-30]()

### LiveLink
A core UI and network trait responsible for binding real-time presence indicators, connection state management, user avatar rendering, and multi-user cursor tracking into the egui shell [README.md](), [crates/ui-egui/src/live.rs]() (or related collab modules).
* **Sources:** [README.md](), [crates/ui-egui/src/live.rs]()

### Fractional Indexing
A CRDT sequence-ordering algorithm used to insert items into lists (such as layer trees or ordered children) without reindexing adjacent elements, allowing conflict-free concurrent insertions.
* **Sources:** [ROADMAP.md:1-5](), [crates/engine/src/collab.rs:1-25]()

### LWW (Last-Write-Wins)
A conflict-resolution strategy where concurrent conflicting updates to a single property or scalar field are ordered deterministically using lamport timestamps or wall-clock arrival times.
* **Sources:** [ROADMAP.md:1-5](), [crates/engine/src/collab.rs:1-25]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Join Code Entry"] --> B["Owner Token Validation"]
        B --> C["Live Collaboration Session"]
        C --> D["Conflict Resolution LWW"]
    end
    subgraph "Code Entity Space"
        A1["collab::join_with_code"] --> B1["Server token lookup in figcraft-server"]
        B1 --> C1["LiveLink trait / collab-net Hub"]
        C1 --> D1["Fractional Indexing & LWW merge batches"]
    end
    A --> A1
    B --> B1
    C --> C1
    D --> D1
```
*Sources:* [docs/server.md:68-101](), [crates/engine/src/collab.rs:1-25]()

---

## 5. Rendering, Performance & Automation

### Retained Scene
An internal caching architecture in the render engine where document geometry, paints, and layout structures are pre-compiled into persistent display lists or GPU-friendly primitives, avoiding full re-evaluations during unchanged frame renders [ROADMAP.md:68-70]().
* **Sources:** [README.md:68-70](), [crates/engine/src/lib.rs:1-55]()

### LOD (Level-of-Detail)
A rendering optimization technique where complex vector hierarchies, fine text strokes, or shadow effects are dynamically simplified or omitted when the canvas zoom level drops below specific thresholds.
* **Sources:** [ROADMAP.md:1-10](), [crates/engine/src/lib.rs:1-55]()

### MCP (Model Context Protocol)
An integration server implemented in `crates/mcp` (`figcraft-mcp`) communicating over newline-delimited JSON-RPC 2.0 via stdio [docs/mcp.md:1-8](). It exposes tools for AI agents to inspect document structures, execute commands, and render PNG previews [docs/mcp.md:3-5]().
* **Sources:** [docs/mcp.md:1-8]()

### Control Protocol
A local JSON IPC control channel (`--control <port>`) listening on `127.0.0.1` that permits external clients or the CLI to drive a running FigCraft desktop instance programmatically in real-time [docs/mcp.md:13-15]().
* **Sources:** [docs/mcp.md:13-15](), [crates/engine/src/lib.rs:1-60]()