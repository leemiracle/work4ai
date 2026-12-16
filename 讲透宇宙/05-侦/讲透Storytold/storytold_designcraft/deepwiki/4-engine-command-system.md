<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/designcraft · page 4 Engine & Command System · fetched 2026-11-16 -->

# Engine & Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/cmd/object.rs](crates/engine/src/cmd/object.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/tooling.rs](crates/engine/src/tooling.rs)
- [docs/ui-parity.md](docs/ui-parity.md)

</details>



The `designcraft-engine` crate serves as the headless core and execution coordinator for DesignCraft. Every user-visible action, script execution, or automation request is modeled as a structured command with a stable identifier (e.g., `frame.create`, `file.open`, `transform.move`) and JSON-encoded parameters [crates/engine/src/lib.rs:3-6](). The engine manages active document states (`DocState`), undo/redo transactional histories, file access guards, and pointer/keyboard interaction hosting via the tools subsystem.

For detailed breakdowns of command families, state management, and tooling, refer to the child pages:
- [Session, Commands and Undo](#4.1)
- [Object, Path and Transform Commands](#4.2)
- [Text and Editorial Commands](#4.3)
- [File, Links and Data Merge](#4.4)
- [Tools and Interaction Model](#4.5)

---

## 4.1. Session, Commands and Undo

The `Session` struct manages open documents (`DocState`), global preferences (`Prefs`), tool states, and the active command registry [crates/engine/src/lib.rs:88-187](). Commands are registered via `CommandSpec` definitions containing metadata, menu locations, keyboard shortcuts, enablement guards (`Enabled`), and execution handlers (`Run`) [crates/engine/src/cmd/mod.rs:78-90]().

Transactional edits follow a preview/commit lifecycle. Gesture handlers and interactive tools generate ephemeral preview states that can be committed or rolled back without polluting the persistent undo history. When document mutations occur, the engine records state transitions into `History` with bounded undo/redo stacks [crates/engine/src/lib.rs:71-75]().

```mermaid
graph TD
    UI["User Interface / CLI / MCP"] -->|"Session::execute(id, params)"| Session["Session struct (crates/engine/src/lib.rs)"]
    Session -->|"Lookup"| Registry["CommandSpec Registry (crates/engine/src/cmd/mod.rs)"]
    Registry -->|"Validation"| Guards["Enabled Guards (has_doc, has_selection)"]
    Guards -->|"Execution"| Mutator["DocState Edit Transaction"]
    Mutator -->|"Bump Revision"| Cache["Cache Invalidation & History Record"]

    style Session fill:#fff,stroke:#000,stroke-width:2px
    style Registry fill:#fff,stroke:#000,stroke-width:2px
    style Mutator fill:#fff,stroke:#000,stroke-width:2px
```

For details, see [Session, Commands and Undo](#4.1).

Sources: `crates/engine/src/lib.rs:88-187`, `crates/engine/src/cmd/mod.rs:78-90`

---

## 4.2. Object, Path and Transform Commands

Object-level manipulations—such as frame creation, scaling, rotation, shearing, alignment, live corners, and pathfinder operations—are dispatched through comprehensive command suites [crates/engine/src/cmd/object.rs:1-144](). Selection targets are resolved dynamically via selection utilities or explicit ID parameters [crates/engine/src/cmd/object.rs:46-48]().

Transformations support reference-point anchors (`ref?: 0..8`) and coordinate transformations relative to spreads or pasteboards [crates/engine/src/cmd/object.rs:64-67](). Content-level transforms can be targeted independently from container frames, allowing operators to manipulate nested images or text without altering bounding frame geometries [crates/engine/src/cmd/object.rs:141-143]().

For details, see [Object, Path and Transform Commands](#4.2).

Sources: `crates/engine/src/cmd/object.rs:1-144`

---

## 4.3. Text and Editorial Commands

Text and editorial interactions handle cursor navigation, text insertions, deletions, find-and-change operations, footnotes, endnotes, conditional text, and story editor integration. Caret positions and text selections are tracked within `Selection` structures, bridging high-level editorial edits to the composition and typography engine.

Find-and-change workflows enforce strict domain boundaries [crates/engine/src/cmd/find.rs:20-20](), while style override tracking ensures local formatting can be independently cleared or synced against paragraph and character style hierarchies.

For details, see [Text and Editorial Commands](#4.3).

Sources: `crates/engine/src/cmd/mod.rs:20-20`

---

## 4.4. File, Links and Data Merge

Document lifecycle operations—including file creation (`file.new`), opening (`file.open`), saving (`file.save`), recovery management, asset placement, and document packaging—are centralized in file command specs [crates/engine/src/cmd/file.rs:13-93](). 

Interchange formats such as IDML packages and native `.designcraft` JSON files are processed alongside external font scopes (`FontScope`) [crates/engine/src/lib.rs:115-120]() and linked resource managers. Data merge capabilities drive template population across multiple data records.

```mermaid
graph TD
    FileCmd["file.* Commands (crates/engine/src/cmd/file.rs)"] -->|"Document Presets"| DocBuild["designcraft_doc::build"]
    FileCmd -->|"Open / Save"| IO["Engine IO & Recovery Handlers"]
    FileCmd -->|"Font Loading"| Fonts["FontScope & designcraft_fonts"]
    FileCmd -->|"Interchange"| IDML["IDML Package Parser / Exporter"]

    style FileCmd fill:#fff,stroke:#000,stroke-width:2px
    style IO fill:#fff,stroke:#000,stroke-width:2px
    style Fonts fill:#fff,stroke:#000,stroke-width:2px
```

For details, see [File, Links and Data Merge](#4.4).

Sources: `crates/engine/src/cmd/file.rs:13-93`, `crates/engine/src/lib.rs:115-120`

---

## 4.5. Tools and Interaction Model

Interactive tools (Selection, Direct Selection, Pen, Pencil, Text, Zoom, Hand, Place Gun) implement the tool interaction model via the `Tool` trait [crates/engine/src/tooling.rs:1-7](). Pointer events (`PointerEvent`) and modifier keys are dispatched by `Session` through the active tool or temporary modal overrides [crates/engine/src/tooling.rs:115-156]().

Tools evaluate canvas contexts via `ToolContext` [crates/engine/src/tooling.rs:94-113](), returning action sequences that are translated into recorded engine commands. Snapping engines and smart guides coordinate real-time alignment and geometry snapping during pointer drags [docs/ui-parity.md:36-36].

For details, see [Tools and Interaction Model](#4.5).

Sources: `crates/engine/src/tooling.rs:1-179`, `docs/ui-parity.md:36-36`

---

