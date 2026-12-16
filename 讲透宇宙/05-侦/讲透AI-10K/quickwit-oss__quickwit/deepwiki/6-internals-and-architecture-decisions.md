<!-- source: DeepWiki mcp.deepwiki.com · repo quickwit-oss/quickwit · page 6 Internals and Architecture Decisions · fetched 2026-11-19 -->

# Internals and Architecture Decisions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/internals/adr/002-sort-schema-parquet-splits.md](docs/internals/adr/002-sort-schema-parquet-splits.md)
- [docs/internals/adr/gaps/002-fixed-sort-schema.md](docs/internals/adr/gaps/002-fixed-sort-schema.md)
- [docs/internals/adr/gaps/004-incomplete-split-metadata.md](docs/internals/adr/gaps/004-incomplete-split-metadata.md)
- [docs/internals/locality-compaction/phase-1-sorted-splits.md](docs/internals/locality-compaction/phase-1-sorted-splits.md)
- [docs/internals/specs/tla/SortSchema.tla](docs/internals/specs/tla/SortSchema.tla)
- [quickwit/quickwit-dst/src/invariants/mod.rs](quickwit/quickwit-dst/src/invariants/mod.rs)
- [quickwit/quickwit-dst/src/invariants/registry.rs](quickwit/quickwit-dst/src/invariants/registry.rs)
- [quickwit/quickwit-dst/src/invariants/sort.rs](quickwit/quickwit-dst/src/invariants/sort.rs)
- [quickwit/quickwit-dst/src/lib.rs](quickwit/quickwit-dst/src/lib.rs)
- [quickwit/quickwit-dst/src/models/mod.rs](quickwit/quickwit-dst/src/models/mod.rs)
- [quickwit/quickwit-dst/src/models/sort_schema.rs](quickwit/quickwit-dst/src/models/sort_schema.rs)
- [quickwit/quickwit-parquet-engine/src/row_keys/tests.rs](quickwit/quickwit-parquet-engine/src/row_keys/tests.rs)
- [quickwit/quickwit-parquet-engine/src/zonemap/automaton.rs](quickwit/quickwit-parquet-engine/src/zonemap/automaton.rs)
- [quickwit/quickwit-parquet-engine/src/zonemap/benchmark_data/integrations](quickwit/quickwit-parquet-engine/src/zonemap/benchmark_data/integrations)

</details>



This section provides an overview of Quickwit's internal design, focusing on architecture decision records (ADRs), formal verification methods, and the deep-dive internals of the Parquet-based metrics pipeline and compaction system.

Quickwit's architecture is increasingly moving towards a dual-engine model: [Tantivy](https://github.com/quickwit-oss/tantivy) for full-text search and logs, and a specialized **Parquet-based engine** for high-performance metrics and analytics.

## Architecture Decision Records (ADRs)

Quickwit uses ADRs to document significant design choices and their rationales. Key decisions regarding the modern analytics stack include:

*   **ADR-001: Parquet Data Model**: Defines a "point-per-row" model where each row represents a single data point. This avoids complex intra-row merges and last-write-wins (LWW) semantics [docs/internals/locality-compaction/phase-1-sorted-splits.md:47-57]().
*   **ADR-002: Configurable Sort Schema**: Formalizes the transition from hardcoded sort orders to a per-index configurable schema. This allows optimizing data layout (and thus compression and pruning) based on specific workload query patterns [docs/internals/adr/002-sort-schema-parquet-splits.md:27-33]().
*   **ADR-003: Time-Windowed Sorted Compaction**: Introduces epoch-aligned time windows to scope compaction, ensuring data is never merged across window boundaries while maintaining global sort order [docs/internals/locality-compaction/phase-1-sorted-splits.md:7-12]().

## Parquet Metrics Pipeline
The metrics pipeline leverages Apache Parquet and DataFusion to provide a high-throughput, cost-effective analytics engine.

*   **Data Layout**: Rows are sorted by a configurable schema (e.g., `metric_name|service|host|timestamp`) before being written to Parquet splits [docs/internals/adr/002-sort-schema-parquet-splits.md:68-77]().
*   **Query Pruning**: The engine uses **Zonemaps** (min/max statistics) and prefix-preserving superset regexes generated via a Deterministic Finite Automaton (DFA) to skip irrelevant data at the split and page levels [quickwit/quickwit-parquet-engine/src/zonemap/automaton.rs:15-25]().
*   **Distributed SQL**: Integration with `quickwit-datafusion` allows for distributed execution of SQL queries over Parquet splits stored in object storage.

For details, see [Parquet Metrics Pipeline](#6.1).

## Formal Verification and Simulation
Quickwit employs a "verification pyramid" to ensure system correctness, especially for complex distributed behaviors like compaction and merge pipelines.

### Verification Layers
| Layer | Tooling | Purpose |
| :--- | :--- | :--- |
| **Formal Spec** | TLA+ | Verify high-level safety and liveness invariants (e.g., `SortSchema.tla`) [docs/internals/specs/tla/SortSchema.tla:1-18](). |
| **Model Checking** | Stateright | Exhaustive state-space exploration of Rust-based models mirroring TLA+ specs [quickwit/quickwit-dst/src/lib.rs:23-29](). |
| **DST** | `quickwit-dst` | Deterministic Simulation Testing to catch race conditions and edge cases in the actual codebase [quickwit/quickwit-dst/src/lib.rs:15-21](). |
| **Production** | `debug_assert!` | Shared invariants checked at runtime [quickwit/quickwit-dst/src/invariants/mod.rs:15-21](). |

For details, see [Formal Verification and Simulation Testing](#6.2).

## Split Compaction Architecture
Compaction is the process of merging multiple small "immature" splits into larger, more efficient "mature" splits.

*   **Merge Scopes**: Compaction is scoped by `node_id`, `index_uid`, `source_id`, and `partition_id`. For Parquet splits, this also includes the `window_start` and `sort_schema` [docs/internals/adr/002-sort-schema-parquet-splits.md:33-33]().
*   **Policies**: Quickwit uses `StableLogMergePolicy` for Tantivy-based logs and a specialized time-windowed sorted merge for Parquet metrics [quickwit/quickwit-dst/src/invariants/registry.rs:44-56]().
*   **Deterministic TSID**: To facilitate efficient merging and grouping, a `timeseries_id` is computed (typically a SipHash-2-4 of tags) and persisted through the compaction lifecycle [quickwit/quickwit-dst/src/invariants/registry.rs:71-76]().

For details, see [Split Compaction Architecture](#6.3).

## System Entity Mapping

The following diagram bridges high-level architectural concepts to specific code entities within the repository.

### Mapping Architecture to Code
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Sort Schema"]
        B["Zonemap Pruning"]
        C["Invariant Registry"]
        D["Compaction Window"]
    end

    subgraph "Code Entity Space"
        A1["Parser in sort_fields/parser.rs"]
        B1["Automaton in zonemap/automaton.rs"]
        C1["InvariantId in quickwit-dst/src/invariants/registry.rs"]
        D1["window_duration_secs in MetricsSplitMetadata"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
```
Sources: [quickwit/quickwit-dst/src/invariants/registry.rs:31-32](), [quickwit/quickwit-parquet-engine/src/zonemap/automaton.rs:67-67](), [docs/internals/adr/gaps/004-incomplete-split-metadata.md:14-23]()

### Verification Data Flow
```mermaid
graph LR
    subgraph "Specification"
        TLA["SortSchema.tla"]
    end

    subgraph "Simulation & Testing"
        SR["Stateright Model: models/sort_schema.rs"]
        DST["quickwit-dst"]
    end

    subgraph "Production Logic"
        PW["ParquetWriter::sort_batch()"]
        IA["debug_assert!(IsSorted)"]
    end

    TLA -- "Defines Invariants" --> SR
    SR -- "Shares Logic" --> DST
    DST -- "Verifies" --> PW
    PW -- "Triggers" --> IA
```
Sources: [quickwit/quickwit-dst/src/lib.rs:31-38](), [docs/internals/specs/tla/SortSchema.tla:25-41](), [quickwit/quickwit-dst/src/models/sort_schema.rs:15-25]()

---

