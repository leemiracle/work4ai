<!-- source: DeepWiki mcp.deepwiki.com · repo marcosd4h/DeepExtractIDA · page 3 Data Storage Layer · fetched 2026-11-16 -->

# Data Storage Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data_format_reference.md](docs/data_format_reference.md)

</details>



The Data Storage Layer provides robust, concurrent SQLite persistence for binary context extraction. It manages structured tracking across batch runs via `analyzed_files.db` and stores detailed, function-level analysis and PE metadata in individual per-binary databases [docs/data_format_reference.md:11-18](). The storage architecture ensures safe serialization of complex analysis structures, transaction safety under multi-process batch execution, and forward compatibility through managed schema migrations.

```mermaid
graph TD
    A["BatchOrchestrator"] -->|"Updates Tracking State"| B["analyzed_files.db"]
    C["PEContextExtractor"] -->|"Writes Per-Binary Data"| D["PerBinaryDatabase"]
    D -->|"Stores Metadata"| E["file_info"]
    D -->|"Stores Functions"| F["functions"]
    D -->|"Stores Xrefs"| G["function_xrefs"]
    D -->|"Stores Imports/Globals"| H["imports_globals"]
    
    sub: "Code Entity Space"
    class A,B,C,D,E,F,G,H codeEntity;
```
*Diagram 1: Data Storage Architecture mapping persistence targets to tracking and analysis databases.*
Sources: `docs/data_format_reference.md:11-18`

## Database Schema and Migrations

The storage layer relies on a normalized set of tables to store binary metadata, function characteristics, cross-references, imports, and global variables [docs/data_format_reference.md:11-18](). To accommodate evolving analysis capabilities, databases implement version-controlled schema migrations that validate and upgrade tables across schema versions.

For detailed information on table layouts and migration paths, see [Database Schema and Migrations](#3.1).

Sources: `docs/data_format_reference.md:11-18`

## Connection Management and PRAGMAs

Concurrent binary extraction requires robust database connection handling, particularly when multiple processes or threads interact with shared SQLite resources [docs/data_format_reference.md:11-18](). Connection handlers configure SQLite PRAGMAs—such as Write-Ahead Logging (WAL), cache sizing, and busy timeouts—alongside retry loops and lock takeover semantics to prevent database locking failures [docs/data_format_reference.md:11-18]().

For details on connection defaults and concurrency controls, see [Connection Management and PRAGMAs](#3.2).

Sources: `docs/data_format_reference.md:11-18`

## JSON Safety and Field Limits

Because analysis outputs frequently contain arbitrary strings, deep recursion structures, or large collections (such as string literals, vtables, and loop metrics), the storage layer enforces serialization safety [docs/data_format_reference.md:11-18](). Helper routines sanitize objects into JSON-compatible formats, apply truncation strategies, and enforce per-field caps to prevent database bloat and serialization errors [docs/data_format_reference.md:11-18]().

For details on serialization safeguards and field constraints, see [JSON Safety and Field Limits](#3.3).

```mermaid
sequenceDiagram
    participant Analysis as "AnalysisModule"
    participant Sanitizer as "to_json_safe"
    participant Validator as "FieldCapsAndTruncation"
    participant DB as "SQLiteDatabase"
    
    Analysis->>Sanitizer: "RawAnalysisData"
    Sanitizer->>Validator: "SanitizedPythonObject"
    Validator->>DB: "CappedAndTruncatedJSON"
    
    sub: "Serialization Pipeline"
```
*Diagram 2: Serialization and safety pipeline bridging analysis data structures to SQLite storage.*
Sources: `docs/data_format_reference.md:11-18`

---

