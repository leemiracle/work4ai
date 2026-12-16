<!-- source: DeepWiki mcp.deepwiki.com · repo dbt-labs/dbt · page 5 Adapters and Database Connectivity · fetched 2026-11-19 -->

# Adapters and Database Connectivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-adapter/src/adapter/adapter_impl.rs](crates/dbt-adapter/src/adapter/adapter_impl.rs)
- [crates/dbt-adapter/src/adapter/mod.rs](crates/dbt-adapter/src/adapter/mod.rs)
- [crates/dbt-adapter/src/adapter/tests.rs](crates/dbt-adapter/src/adapter/tests.rs)
- [crates/dbt-adapter/src/cache.rs](crates/dbt-adapter/src/cache.rs)
- [crates/dbt-adapter/src/time_machine/semantic.rs](crates/dbt-adapter/src/time_machine/semantic.rs)
- [crates/dbt-loader/Cargo.toml](crates/dbt-loader/Cargo.toml)
- [crates/dbt-loader/src/load_packages.rs](crates/dbt-loader/src/load_packages.rs)
- [crates/dbt-loader/src/mod.rs](crates/dbt-loader/src/mod.rs)
- [crates/dbt-loader/tests/macro_test_harness/mod.rs](crates/dbt-loader/tests/macro_test_harness/mod.rs)
- [crates/dbt-loader/tests/macros/mod.rs](crates/dbt-loader/tests/macros/mod.rs)
- [crates/dbt-parser/Cargo.toml](crates/dbt-parser/Cargo.toml)
- [crates/dbt-parser/src/constants.rs](crates/dbt-parser/src/constants.rs)
- [crates/dbt-parser/src/lib.rs](crates/dbt-parser/src/lib.rs)

</details>



This section explains the core abstractions and mechanisms dbt uses to connect to databases, execute queries, and manage metadata. It describes dbt's adapter system, which abstracts away differences between data warehouses and their SQL dialects, and how Authentication, Relations, and Metadata introspection are integrated. This page provides a high-level overview and links to more detailed child pages explaining individual components in depth.

---

## Adapter Abstraction in dbt

dbt employs an **adapter pattern** to facilitate communication with different data warehouses and SQL engines. Each data warehouse has its own adapter implementation that maps dbt's platform-agnostic operations into warehouse-specific SQL and API calls.

The central entity is the `Adapter` struct (defined in `crates/dbt-adapter/src/adapter/mod.rs`), which internally holds two modes of operation using the enum `InnerAdapter`:

- **Parse phase adapter**: A lightweight adapter used during manifest parsing to provide stubs or shallow implementations.
- **Typed phase adapter**: The full-featured implementation used during model compilation and execution.

This separation allows dbt to optimize for correctness and performance during the compile phase versus the run phase.

The core functionalities of query execution, connection management, and relation caching are implemented primarily in the `AdapterImpl` type (`crates/dbt-adapter/src/adapter/adapter_impl.rs`). It integrates with multiple metadata adapters specialized for various warehouses (e.g., BigQuery, Snowflake, Databricks) to introspect schema information and track dataset state.

The adapter stores connection state per thread using thread-local storage to enable implicit connection management within Jinja macros without explicit connection passing.

```mermaid
flowchart TB
  subgraph NL [Natural Language]
    A[User runs dbt CLI command]
    B[Project manifest parse phase]
    C[Compile & Execute phase]
  end

  subgraph Code [Code Entities]
    ADAPTER[Adapter]
    INNERPARSE[InnerAdapter::Parse]
    INNERTYPED[InnerAdapter::Typed]
    ADAPTERIMPL[AdapterImpl]
    METADATA[MetadataAdapters (Snowflake, BigQuery, ...)]
    REL_CACHE[RelationCache]
    THREADLOCAL[Thread-local Connection]

    ADAPTER --> INNERPARSE
    ADAPTER --> INNERTYPED
    INNERTYPED --> ADAPTERIMPL
    ADAPTERIMPL --> METADATA
    ADAPTERIMPL --> REL_CACHE
    ADAPTERIMPL --> THREADLOCAL
  end

  A --> B --> C
  B -->|Uses| INNERPARSE
  C -->|Uses| INNERTYPED
  INNERTYPED -->|Delegates| METADATA
```

*Diagram: Adapter Pattern Natural Language to Code Mapping*

Sources: `crates/dbt-adapter/src/adapter/mod.rs:40-182`(), `crates/dbt-adapter/src/adapter/adapter_impl.rs:1-158`()

---

## ADBC Drivers, Profiles, and Authentication

dbt uses the **ADBC (Arrow Database Connectivity)** interface to unify interactions with a variety of databases while leveraging columnar Arrow data formats.

Authentication and connection configuration are managed through **profiles** and **per-warehouse authentication intermediate representations (IRs)**. These abstractions enable consistent handling of credentials and network details independent of specific warehouses.

The `dbt-adbc` Rust crate manages driver manifests, installation, validation via checksums, and caching of connection artifacts through lease/cache directories. Authentication classes are mapped by backends, allowing for extendable support for new warehouses.

These capabilities simplify onboarding and configuration of diverse data warehouses as dbt targets.

Sources: `crates/dbt-adapter/src/adapter/mod.rs:1-99`(), `crates/dbt-adapter/src/adapter/adapter_impl.rs:1-158`()

---

## Relations, Columns, and Metadata Introspection

The adapter encapsulates **Relation** objects representing database tables, views, and ephemeral entities, abstracting qualified names and type information in a warehouse-neutral way.

Metadata introspection is delegated to specialized **MetadataAdapter** implementations for each warehouse. These adapters perform schema inspection queries (e.g., SHOW TABLES), introspect columns, data types, and partitions, and detect schema changes (diffing).

The `RelationCache` stores schema and relation information locally with cache invalidation and dependency tracking to reduce repeated metadata calls.

Column builders and SQL type mappers manage translation between Arrow data types and warehouse-specific SQL types, supporting consistent type handling in macros and materializations.

```mermaid
classDiagram
  class Relation {
    <<trait>>
    +get_fully_qualified_name()
    +get_relation_type()
  }

  class MetadataAdapter {
    <<trait>>
    +list_relations()
    +get_columns()
    +get_partitions()
  }

  class RelationCache {
    +insert_relation(relation)
    +get_relation(relation)
    +evict_relation(relation)
  }

  Relation <|.. RelationObject
  AdapterImpl --> Relation
  AdapterImpl --> RelationCache
  AdapterImpl ..> MetadataAdapter
```

*Diagram: Key Interfaces for Relations and Metadata*

Sources: `crates/dbt-adapter/src/cache.rs:1-190`(), `crates/dbt-adapter/src/adapter/adapter_impl.rs:1-158`()

---

## Bundled Macro Packages and Materializations

dbt embeds several **macro packages** tailored for supported warehouses inside the adapter crates. These packages contain SQL macro templates and materialization logic (e.g., for Snowflake, Databricks, BigQuery).

These macros implement reusable logic such as:

- Generating the correct DDL for tables and views
- Implementing generic tests
- Handling warehouse-specific SQL constructs

The embedded macros are pre-installed and served during project loading to reduce external dependencies and encourage uniformity.

Materializations invoke these macro packages to customize how models are materialized in each warehouse, facilitating cross-warehouse compatibility.

Sources: `crates/dbt-loader/src/load_packages.rs:29-197`()

---

## Time Machine: Record, Replay, and Validation

To enable reproducible testing and reliable snapshotting, dbt implements a **Time Machine** capability that records adapter operations semantically categorized as metadata reads, writes, cache operations, or pure computations.

The operation logs are stored in ADBC record-replay storage formats and can be replayed deterministically to validate downstream behavior or snapshot consistency.

By modeling dependency constraints between reads and writes at a semantic level, this system allows advanced validation of execution plans and data consistency over time.

Sources: `crates/dbt-adapter/src/time_machine/semantic.rs:1-180`()

---

## How These Components Fit Together

```mermaid
graph TD
  CLI["dbt CLI"]
  ManifestParse["Manifest Parse Phase"]
  CompileRun["Compile & Run Phase"]
  AdapterInterface["Adapter Interface (Adapter/AdapterImpl)"]
  MetadataAdapters["Metadata Adapters"]
  RelationCache["Relation Cache"]
  AuthProfiles["Authentication & Profiles"]
  MacroPackages["Embedded Macro Packages"]
  TimeMachine["Time Machine: Record & Replay"]

  CLI --> ManifestParse
  ManifestParse --> AdapterInterface
  CompileRun --> AdapterInterface

  AdapterInterface --> MetadataAdapters
  AdapterInterface --> RelationCache
  AdapterInterface --> AuthProfiles

  CompileRun --> MacroPackages
  AdapterInterface --> TimeMachine
```

This diagram illustrates the overall role of the adapter and its related components in the dbt lifecycle.

---

## Further Reading

This page serves as an overview. For detailed technical insights, see the corresponding child pages:

- [Adapter Core and Execution Engine](#5.1) — Deep dive into `Adapter` and `AdapterImpl` design, parse vs typed phases, query execution with retries, relation caching, and recording/replaying adapter calls.
- [ADBC Drivers, Profiles and Authentication](#5.2) — Detailed mechanisms for managing ADBC drivers, profile resolution, per-warehouse authentication IRs, and caching.
- [Relations, Columns and Metadata Introspection](#5.3) — Relation factories, SQL type systems, column builders, and per-warehouse metadata adapters.
- [Bundled Macro Packages and Materializations](#5.4) — Embedded macro assets, materialization macros, and the generic macro test harness.
- [Time Machine: Record, Replay and Validation](#5.5) — Semantic categorization of adapter operations, event recording and replay systems, and storage implementations.

---

# Summary

The adapter and database connectivity layer is foundational to dbt's architecture, abstracting heterogeneous warehouse behaviors into a unified programming model. This enables dbt to support a rich ecosystem of data warehouses, provide robust metadata introspection, support extensible macro materializations, and enable advanced testing and validation features through the Time Machine.

---

## Sources

- `crates/dbt-adapter/src/adapter/mod.rs:1-189`  
- `crates/dbt-adapter/src/adapter/adapter_impl.rs:1-158`  
- `crates/dbt-adapter/src/cache.rs:1-190`  
- `crates/dbt-adapter/src/time_machine/semantic.rs:1-180`  
- `crates/dbt-loader/src/load_packages.rs:29-197`

---

