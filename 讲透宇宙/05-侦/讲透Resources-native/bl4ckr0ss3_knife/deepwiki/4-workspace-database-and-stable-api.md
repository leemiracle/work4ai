<!-- source: DeepWiki mcp.deepwiki.com · repo bl4ckr0ss3/knife · page 4 Workspace, Database and Stable API · fetched 2026-11-16 -->

# Workspace, Database and Stable API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [src/api.rs](src/api.rs)
- [src/api/binary_summary.rs](src/api/binary_summary.rs)
- [src/workspace.rs](src/workspace.rs)

</details>



This section provides a high-level overview of how `knife` manages session state, persists user annotations, and exposes its analysis capabilities through a stable API facade. The core idea is to provide a consistent environment for analysis across different front-ends, while allowing users to save and load their work.

The `Session` object [src/workspace.rs:9-14]() encapsulates the current state of an analysis, including the loaded binary, its raw bytes, the associated database for annotations, and the results of the analysis engine. This session is central to all operations within `knife`.

User-generated data, such as notes, renamed symbols, or even binary patches, are stored persistently in a database. This ensures that analysis progress is not lost between sessions.

Finally, a stable API facade, located in `src/api/` [src/api.rs:10-24](), provides a presentation-neutral interface for querying analysis results. This allows various front-ends (CLI, TUI, MCP server) to interact with the analysis engine consistently without depending on internal implementation details.

## Session and Annotation Database

The `workspace::Session` [src/workspace.rs:9-14]() is the central object representing an analyzed binary and its associated state. When a binary is opened, `Session::open` [src/workspace.rs:19-44]() reads the file, parses it, and loads or creates a `db::Db` [src/workspace.rs:13]() instance. This database stores persistent annotations and staged patches.

The `db::Db` [src/workspace.rs:13]() uses the SHA-256 hash of the original binary as a key to ensure that annotations are tied to a specific version of the file. Before analysis, any staged patches from the database are applied to the binary's bytes [src/workspace.rs:24](), allowing users to modify the binary's content persistently. The analysis engine then operates on this potentially patched version of the binary. The `ANALYSIS_BUDGET` parameter, passed to `Session::open` [src/workspace.rs:19](), controls the computational resources allocated for the analysis, preventing unbounded execution.

For details, see [Session and Annotation Database](#4.1).

### Session Lifecycle Diagram
```mermaid
graph TD
    A[User opens file "foo.exe"] --> B{Session::open("foo.exe", ...)}
    B --> C[Read "foo.exe" bytes]
    C --> D[Calculate SHA256 of original bytes]
    D --> E[db::Db::load(sha256, ...)]
    E --> F{Are there staged patches?}
    F -- Yes --> G[Apply patches to original bytes]
    F -- No --> H[Use original bytes]
    G --> I[formats::analyze(patched bytes)]
    H --> I
    I --> J[cache::load_or_analyze(binary, bytes, budget, db, workspace_sha256)]
    J --> K[Return Session { bin, bytes, db, an }]
    K --> L[Front-end (CLI/TUI/MCP) uses Session]
```
Sources:
- [src/workspace.rs:9-44]()
- [src/workspace.rs:52-76]()

## src/api Facade Modules

The `src/api` directory [src/api.rs:10-24]() contains a collection of modules that define the stable, presentation-neutral query types for `knife` front-ends. This facade acts as a contract, ensuring that front-ends can interact with the analysis engine without being tightly coupled to its internal implementation details.

Each module within `src/api` corresponds to a specific domain of information or functionality, such as `binary_summary` [src/api/binary_summary.rs:1-2]() for high-level binary information, `listing` for disassembly views, `references` for cross-references, and `patches` for managing binary modifications. These modules expose data structures (e.g., `BinarySummary` [src/api/binary_summary.rs:127-148]()) and functions (e.g., `BinarySummary::from_session` [src/api/binary_summary.rs:151-208]()) that serialize and deserialize cleanly, making them suitable for various communication protocols (e.g., JSON-RPC for the MCP server). The `api_boundary` contract tests [CONTRIBUTING.md:13]() ensure the stability and correctness of this interface.

For details, see [src/api Facade Modules](#4.2).

### API Facade Structure
```mermaid
graph TD
    A[Front-End (CLI/TUI/MCP)] --> B[src/api Facade]
    B --> B1[binary_summary.rs]
    B --> B2[listing.rs]
    B --> B3[references.rs]
    B --> B4[graphs.rs]
    B --> B5[symbols.rs]
    B --> B6[edits.rs]
    B --> B7[patches.rs]
    B --> B8[persistence.rs]
    B --> B9[navigation.rs]
    B --> B10[risk_signals.rs]
    B --> B11[driver_surface.rs]
    B --> B12[kernel_types.rs]
    B --> B13[facts.rs]
    B --> B14[bookmarks.rs]
    B1 -- "BinarySummary" --> C[workspace::Session]
    B2 -- "ListingEntry" --> C
    B3 -- "Reference" --> C
    C --> D[analysis::Engine]
    C --> E[db::Db]

    subgraph "src/api Modules"
        B1
        B2
        B3
        B4
        B5
        B6
        B7
        B8
        B9
        B10
        B11
        B12
        B13
        B14
    end
```
Sources:
- [src/api.rs:1-24]()
- [src/api/binary_summary.rs:127-148]()
- [src/api/binary_summary.rs:151-208]()
- [CONTRIBUTING.md:13]()

---

