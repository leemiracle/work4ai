<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/lightcraft · page 2 Engine & Command Architecture · fetched 2026-11-16 -->

# Engine & Command Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/library.rs](crates/engine/src/cmd/library.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/library.rs](crates/engine/src/library.rs)
- [crates/engine/src/tests_import.rs](crates/engine/src/tests_import.rs)

</details>



The engine layer (`crates/engine`) acts as LightCraft's central coordination façade, managing core state, command dispatch, persistence, library queries, import workflows, and media rendering. Every user-visible action is modeled as a structured command with a stable identifier (e.g., `photo.rate`, `develop.set`, `album.create`, `mask.add`) and JSON parameters [crates/engine/src/lib.rs:1-10](). Frontends including the egui desktop application, CLI, control channel, and MCP server all route execution through `Session::execute` [crates/engine/src/lib.rs:1-10]().

```mermaid
graph TD
    UserAction["User Action / Frontend"] --> SessionExecute["Session::execute"]
    SessionExecute --> FindCmd["find_command()"]
    FindCmd --> SpecRegistry["CommandSpec Registry"]
    SpecRegistry --> RunFn["Command Run Function"]
    RunFn --> CatalogMut["Catalog Mutation (Op)"]
    CatalogMut --> JournalWrite["Journal Append & Fsync"]

    subschannel["Frontends"]
    subschannel -.-> egui["ui-egui"]
    subschannel -.-> cli["lightcraft-cli"]
    subschannel -.-> mcp["MCP Server"]
```
Sources: `crates/engine/src/lib.rs:1-10](), [crates/engine/src/cmd/mod.rs:32-150]()`

---

## 2.1. Session and CommandSpec Registry

The `Session` struct manages the active state, including the `Catalog`, current `LibrarySource`, active filters, sorting parameters, photo selection, clipboard buffers, undo/redo stacks, and media caches [crates/engine/src/lib.rs:105-166](). Commands are declared via `CommandSpec` definitions containing metadata, enablement predicates (`Enabled`), execution closures (`Run`), and journaling flags [crates/engine/src/cmd/mod.rs:32-53](). Panic isolation is enforced via guard facilities to ensure runtime stability during command evaluation.

For comprehensive details on execution flow, command parameter parsing, guard macros, and auto-sync behavior, see [Session and CommandSpec Registry](#2.1).

Sources: `crates/engine/src/lib.rs:105-166](), [crates/engine/src/cmd/mod.rs:32-80]()`

---

## 2.2. Catalog Model, Journal & Persistence

State changes within LightCraft are driven exclusively by pure operations (`Op`), ensuring that every mutation is journaled and fully undoable [crates/engine/src/lib.rs:7-10](). The `Library` struct coordinates persistence against storage backends via `Store` traits such as `FsStore` [crates/engine/src/library.rs:45-76](). Torn-append safety, background log compaction into snapshots, file locking, and crash resilience are handled natively [crates/engine/src/library.rs:1-23]().

```mermaid
graph TD
    LibraryStruct["Library"] --> FsStoreImpl["FsStore (Store)"]
    FsStoreImpl --> CatalogSnap["catalog.snap"]
    FsStoreImpl --> CatalogLog["catalog.log"]
    FsStoreImpl --> MetadataFiles["presets.json / view.json / prefs.json"]
    LibraryStruct --> LibraryLock["LibraryLock (Concurrency Control)"]
    LibraryStruct --> ThumbsDir["thumbs/ Disk Cache"]
    LibraryStruct --> OriginalsDir["Originals/ Storage"]
```
Sources: `crates/engine/src/library.rs:1-88](), [crates/engine/src/lib.rs:140-155]()`

For full details on transactional catalogs, journaling policies, compaction mechanics, and smart catalog rules, see [Catalog Model, Journal & Persistence](#2.2).

Sources: `crates/engine/src/library.rs:1-125]()`

---

## 2.3. Library Query, Filtering & Views

The engine provides robust querying through `LibrarySource`, filtering via `FilterChip` arrangements, and sorting via `Sort` keys [crates/engine/src/lib.rs:41-45](). The `Catalog::query` interface processes search tokens, smart albums, and quick collection memberships while caching visible photo sets (`visible`) across frames [crates/engine/src/lib.rs:115-120]().

For detailed coverage of library views, multi-criterion filtering, search grammars, and visibility caching, see [Library Query, Filtering & Views](#2.3).

Sources: `crates/engine/src/lib.rs:41-46,105-122]()`

---

## 2.4. Import, Rename & File Management

File ingestion is managed by `library.import` requests supporting `Add`, `Copy`, and `Move` modes [crates/engine/src/cmd/library.rs:24-83](). The ingestion subsystem performs content-based and path-based duplicate detection, batch renames using `MoveFs`, sidecar metadata interop, and missing file tracking [crates/engine/src/tests_import.rs:1-58]().

For deep dives into import option resolution, folder templates, duplicate mitigation, and sidecar management, see [Import, Rename & File Management](#2.4).

Sources: `crates/engine/src/cmd/library.rs:24-83](), [crates/engine/src/tests_import.rs:1-96]()`

---

## 2.5. Media Cache & Render Jobs

The engine coordinates asynchronous image decoding and rendering via `MediaCache`, utilizing `SourceLevel` and `SourceRef` abstractions [crates/engine/src/lib.rs:145](). `RenderJob` and `QuickJob` instances are designed to be `Send`, allowing worker threads to handle heavy decoding and develop pipelines off the primary UI thread [crates/engine/src/lib.rs:7-10]().

For specifics on memory budgeting, disk preview caches, and `FileLoader` probing behavior, see [Media Cache & Render Jobs](#2.5).

Sources: `crates/engine/src/lib.rs:38-46,145()`

---

