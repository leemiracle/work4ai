<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/figcraft · page 2 Engine Core · fetched 2026-11-16 -->

# Engine Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/engine/src/catalog.rs](crates/engine/src/catalog.rs)
- [crates/engine/src/cmd/edit.rs](crates/engine/src/cmd/edit.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/cmd/view.rs](crates/engine/src/cmd/view.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/ui-egui/src/shortcuts.rs](crates/ui-egui/src/shortcuts.rs)
- [docs/mcp.md](docs/mcp.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)

</details>



## Purpose and Scope

The `crates/engine` crate forms the central business logic and orchestration layer of FigCraft. It provides a unified command pipeline where every user-visible action—whether driven by the egui frontend, the CLI, a JSON control channel, or an AI agent via MCP—passes through `Session::execute` [crates/engine/src/lib.rs:3-5](). This design ensures that all interactions are scriptable, deterministic, and journaled into a unified undo/redo history [crates/engine/src/lib.rs:5-7](). 

This page serves as a high-level overview of the engine's core subsystems. For detailed technical implementations, refer to the individual child pages linked below.

Sources:
- `crates/engine/src/lib.rs:1-10`

---

## Architecture Overview

```mermaid
graph TD
    UI["egui Frontend / UI Shell"] -->|Session::execute| S["Session (crates/engine)"]
    CLI["CLI / Control IPC"] -->|Session::execute| S
    MCP["MCP Server Agent"] -->|Session::execute| S
    
    subgraph EngineCore["Engine Core (crates/engine)"]
        S --> CS["Command Registry (cmd/mod.rs)"]
        CS --> |"CommandSpec"| R["Per-Domain Handlers"]
        S --> H["History & Rollback Guards"]
        S --> N["Normalization Pass"]
        S --> T["Tools & Pointer Routing"]
    end
    
    R --> DOC["Document State (figcraft_doc)"]
    H --> DOC
    N --> DOC
```
*Diagram 1: Natural Language / Control Space to Engine Code Entities.*

Sources:
- `crates/engine/src/lib.rs:3-7`
- `crates/engine/src/cmd/mod.rs:34-43`

---

## 2.1. Session, History & Normalization

The `Session` struct manages the active document state (`DocState`), viewport configuration (`ViewState`), selection sets, and the command history stack (`History`) [crates/engine/src/lib.rs:111-164](). Transactional execution wraps commands with rollback guards, ensuring that invalid parameter sets or internal panics automatically restore the document to its prior state without corruption [crates/engine/src/lib.rs:72-93](). 

The normalization pass runs after edits to reconcile structural invariants, such as auto-layout constraints, component variant bindings, and vector network topology. Branching and version metadata are managed alongside the history timeline.

For full implementation details, see [Session, History & Normalization](#2.1).

Sources:
- `crates/engine/src/lib.rs:72-164`
- `crates/engine/src/tests.rs:28-41`

---

## 2.2. Command Registry

The command registry collects all system capabilities into static `CommandSpec` definitions [crates/engine/src/cmd/mod.rs:34-43](). Each command specifies a stable identifier string (e.g., `node.create`, `align.left`, `layout.add`), a user-facing label, parameter documentation, a history flag indicating whether it creates an undo step, and a handler function (`RunFn`) [crates/engine/src/cmd/mod.rs:32-43](). 

Domain-specific spec modules (such as `create`, `edit`, `layout`, `text`, `styles`, and `component`) register their capabilities centrally through `registry()` [crates/engine/src/cmd/mod.rs:3-23,67-118](). This architecture ensures strict catalog parity with host menu structures and clean keymap bindings [crates/engine/src/catalog.rs:1-12].

For full implementation details, see [Command Registry](#2.2).

Sources:
- `crates/engine/src/cmd/mod.rs:1-128`
- `crates/engine/src/catalog.rs:1-12`

---

## 2.3. Tools, Gestures & Snapping

Pointer interactions, drag operations, and canvas tools are driven by the `ToolId` and `PointerEvent` routing mechanisms [crates/engine/src/lib.rs:63](). The engine maintains a gesture state machine that interprets mouse and touch input into discrete editing actions, such as marquee selection, direct manipulation handles, and shape drawing. 

Snapping engines compute alignment guides, smart spacing distances, and coordinate grid snapping against sibling layers and frames to assist precise spatial placement.

For full implementation details, see [Tools, Gestures & Snapping](#2.3).

Sources:
- `crates/engine/src/lib.rs:55-63`

---

## 2.4. Vector Editing

Vector editing operations handle low-level geometry manipulation, including vector networks, pen and pencil path creation, vertex smoothing, and point snapping. The subsystem also integrates path boolean operations (union, subtraction, intersection, exclusion) to combine complex shapes dynamically within the document model.

For full implementation details, see [Vector Editing](#2.4).

Sources:
- `crates/engine/src/lib.rs:14,47,56`

---

## 2.5. Templates & Playground

The engine provides built-in document templates covering common layouts (mobile screens, dashboards, presentation slides) alongside synthetic design systems and a component playground [crates/engine/src/lib.rs:40,51,52](). These modules allow agents and users to bootstrap new documents and test component variant behaviors within a controlled environment.

For full implementation details, see [Templates & Playground](#2.5).

Sources:
- `crates/engine/src/lib.rs:40,51,52`

---

```mermaid
graph LR
    P["Pointer / UI Event"] --> TR["PointerEvent (tools)"]
    TR --> GS["Gesture State Machine"]
    GS --> CMD["Engine Command (Session::execute)"]
    CMD --> VE["Vector Editing (vectoredit)"]
    CMD --> AL["Auto Layout (layout)"]
    CMD --> CP["Components (components)"]
    VE --> DOC["Document Model"]
    AL --> DOC
    CP --> DOC
```
*Diagram 2: Interaction routing from user gesture space to engine document transformations.*

Sources:
- `crates/engine/src/lib.rs:3-7,55-56`

---

