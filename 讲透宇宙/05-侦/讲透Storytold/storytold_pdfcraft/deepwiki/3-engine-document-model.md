<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/pdfcraft · page 3 Engine & Document Model · fetched 2026-11-16 -->

# Engine & Document Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/automation/src/lib.rs](crates/automation/src/lib.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)

</details>



The `pdfcraft-engine` crate acts as the single architectural façade (`pdfcraft-engine`) that all frontends—including desktop UIs, CLI runners, and automation agents—interact with [crates/engine/src/lib.rs:1-12](). Frontends never touch low-level parsing, rendering, or editing crates directly [crates/engine/src/lib.rs:3-4](). It manages open document sessions, state mutations via an explicit `Edit` enum, transactional undo/redo stacks, and flexible saving routines.

Sources: `crates/engine/src/lib.rs:1-12`

```mermaid
graph TD
    UI["pdfcraft-ui-egui"] -->|"Calls Façade"| Engine["pdfcraft-engine"]
    CLI["pdfcraft-cli"] -->|"Calls Façade"| Engine
    MCP["pdfcraft-automation"] -->|"Calls Façade"| Engine
    Engine -->|"Manages"| Session["Session struct"]
    Session -->|"Holds"| Doc["pdfcraft_cos::Document"]
    Session -->|"Tracks"| Undo["Undo/Redo Stack"]
```
Sources: `crates/engine/src/lib.rs:1-12`, `crates/automation/src/lib.rs:1-11`

---

## 3.1. Session, Edits and Undo/Redo

The engine maintains open documents within a `Session`, identifying each open instance using a stable `DocId` [crates/engine/src/lib.rs:109-110](). Modifications are expressed through the `Edit` enum, which encapsulates operations such as page reordering, text replacement, and annotation manipulation [crates/engine/src/tests.rs:60-90](). Edits run on a cloned object graph; upon success, the previous state is pushed onto an in-memory undo stack (`MAX_UNDO = 100`) that shares unchanged underlying data efficiently [crates/engine/src/lib.rs:6-8,113](). Changes also update a `Scope` (`Full`, `Comments`, or `Form`) determining what parts of the document view must be re-inspected [crates/engine/src/lib.rs:125-133]().

For details, see [Session, Edits and Undo/Redo](#3.1).

```mermaid
graph TD
    Apply["Session::apply(DocId, Edit)"] --> Clone["Clone Document State"]
    Clone --> Mutate["Run Edit on Clone"]
    Mutate -->|Success| PushUndo["Push Old State to Undo Stack"]
    Mutate -->|Success| MarkDirty["Mark Document Dirty"]
    Mutate -->|Failure| Discard["Discard Clone (No Change)"]
```
Sources: `crates/engine/src/lib.rs:6-11`, `crates/engine/src/tests.rs:60-102`

Sources: `crates/engine/src/lib.rs:6-11`, `crates/engine/src/tests.rs:60-102`

---

## 3.2. Saving: Incremental, Full and Optimize

Document persistence is handled via incremental appends or full rewrites [crates/engine/src/lib.rs:9-11](). After every edit, the working file is generated using an incremental write (`write_incremental`) which appends a new revision to the original file bytes, ensuring what the user views matches what will be saved [crates/engine/src/lib.rs:9-11,105](). Full saves perform garbage collection and object compaction, reducing file size when many pages or objects have been deleted [crates/engine/src/tests.rs:141-149]().

For details, see [Saving: Incremental, Full and Optimize](#3.2).

```mermaid
graph TD
    Save["Session::save_bytes(DocId)"] --> Inc["pdfcraft_cos::write_incremental"]
    Inc --> Append["Append New Revision to Working Bytes"]
    Append --> Rebase["Rebase Working State"]
    
    FullSave["Session::save_full_bytes(DocId)"] --> GC["Full Rewrite & Garbage Collection"]
    GC --> Smaller["Return Compacted PDF Bytes"]
```
Sources: `crates/engine/src/lib.rs:9-11,105`, `crates/engine/src/tests.rs:105-149`

Sources: `crates/engine/src/lib.rs:9-11,105`, `crates/engine/src/tests.rs:105-149`

---

## 3.3. Command Registry & Tool Catalog

The engine exposes a command and tool infrastructure via modules such as `commands` and `catalog` [crates/engine/src/lib.rs:16-17](). This subsystem registers user-facing capabilities, mapping tool identifiers and specifications (`CommandSpec`) alongside enablement logic, keyboard shortcuts, and prerequisite conditions (`Needs`) [crates/automation/src/lib.rs:136-150](). These specifications drive both UI menus and headless tool execution uniformly.

For details, see [Command Registry & Tool Catalog](#3.3).

```mermaid
graph TD
    Registry["COMMANDS Registry"] --> Spec["CommandSpec"]
    Spec --> Needs["Prerequisite Needs Check"]
    Spec --> Shortcut["Shortcut & Label Mapping"]
    Registry --> Catalog["TOOL_GROUPS Catalog"]
    Catalog --> Availability["Availability & Execution"]
```
Sources: `crates/engine/src/lib.rs:16-17`, `crates/automation/src/lib.rs:136-150`

Sources: `crates/engine/src/lib.rs:16-17`, `crates/automation/src/lib.rs:136-150`

---

## 3.4. Engine Services: JS, Links, Actions, Compare, OCR

Engine-side modules wrap domain-specific libraries to deliver higher-level document intelligence and processing. These include `js` for executing Acrobat-compatible JavaScript [crates/engine/src/lib.rs:20](), `links` and `actions` for handling interactive hyperlink targets and trigger events [crates/engine/src/lib.rs:15,21](), `compare` for document diffing [crates/engine/src/lib.rs:18](), and `ocr` for optical character recognition pipelines [crates/engine/src/lib.rs:22]().

For details, see [Engine Services: JS, Links, Actions, Compare, OCR](#3.4).

```mermaid
graph TD
    EngineServices["pdfcraft-engine modules"] --> JS["js: Acrobat JS Interpreter"]
    EngineServices --> Links["links & actions: Interactive URIs"]
    EngineServices --> Compare["compare: Diff Engine"]
    EngineServices --> OCR["ocr: Text Recognition Pipeline"]
```
Sources: `crates/engine/src/lib.rs:15,18,20-22`

Sources: `crates/engine/src/lib.rs:15,18,20-22`

---

