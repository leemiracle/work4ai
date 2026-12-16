<!-- source: DeepWiki mcp.deepwiki.com · repo dbt-labs/dbt · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG-fusion.md](CHANGELOG-fusion.md)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [crates/dbt-adapter/src/adapter/adapter_impl.rs](crates/dbt-adapter/src/adapter/adapter_impl.rs)
- [crates/dbt-adapter/src/adapter/mod.rs](crates/dbt-adapter/src/adapter/mod.rs)
- [crates/dbt-adapter/src/adapter/tests.rs](crates/dbt-adapter/src/adapter/tests.rs)
- [crates/dbt-adapter/src/cache.rs](crates/dbt-adapter/src/cache.rs)
- [crates/dbt-adapter/src/time_machine/semantic.rs](crates/dbt-adapter/src/time_machine/semantic.rs)
- [crates/dbt-common/Cargo.toml](crates/dbt-common/Cargo.toml)
- [crates/dbt-common/src/constants.rs](crates/dbt-common/src/constants.rs)
- [crates/dbt-common/src/macros.rs](crates/dbt-common/src/macros.rs)
- [crates/dbt-common/src/mod.rs](crates/dbt-common/src/mod.rs)
- [crates/dbt-jinja-utils/Cargo.toml](crates/dbt-jinja-utils/Cargo.toml)
- [crates/dbt-jinja-utils/src/lib.rs](crates/dbt-jinja-utils/src/lib.rs)
- [crates/dbt-loader/Cargo.toml](crates/dbt-loader/Cargo.toml)
- [crates/dbt-loader/src/load_packages.rs](crates/dbt-loader/src/load_packages.rs)
- [crates/dbt-loader/src/mod.rs](crates/dbt-loader/src/mod.rs)
- [crates/dbt-loader/tests/macro_test_harness/mod.rs](crates/dbt-loader/tests/macro_test_harness/mod.rs)
- [crates/dbt-loader/tests/macros/mod.rs](crates/dbt-loader/tests/macros/mod.rs)
- [crates/dbt-parser/Cargo.toml](crates/dbt-parser/Cargo.toml)
- [crates/dbt-parser/src/constants.rs](crates/dbt-parser/src/constants.rs)
- [crates/dbt-parser/src/lib.rs](crates/dbt-parser/src/lib.rs)
- [crates/dbt-sa-cli/Cargo.toml](crates/dbt-sa-cli/Cargo.toml)
- [crates/dbt-schemas/Cargo.toml](crates/dbt-schemas/Cargo.toml)
- [crates/dbt-schemas/src/lib.rs](crates/dbt-schemas/src/lib.rs)
- [crates/dbt-schemas/src/schemas/common.rs](crates/dbt-schemas/src/schemas/common.rs)
- [crates/dbt-schemas/src/schemas/dbt_column.rs](crates/dbt-schemas/src/schemas/dbt_column.rs)
- [crates/dbt-schemas/src/schemas/manifest/manifest.rs](crates/dbt-schemas/src/schemas/manifest/manifest.rs)
- [crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs](crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs)
- [crates/dbt-schemas/src/schemas/nodes.rs](crates/dbt-schemas/src/schemas/nodes.rs)
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs](crates/dbt-schemas/src/schemas/prev_state/mod.rs)
- [crates/dbt-schemas/src/schemas/project/configs/common.rs](crates/dbt-schemas/src/schemas/project/configs/common.rs)
- [crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs](crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/function_config.rs](crates/dbt-schemas/src/schemas/project/configs/function_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/model_config.rs](crates/dbt-schemas/src/schemas/project/configs/model_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/seed_config.rs](crates/dbt-schemas/src/schemas/project/configs/seed_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs](crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/source_config.rs](crates/dbt-schemas/src/schemas/project/configs/source_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/unit_test_config.rs](crates/dbt-schemas/src/schemas/project/configs/unit_test_config.rs)
- [crates/dbt-schemas/src/schemas/properties/model_properties.rs](crates/dbt-schemas/src/schemas/properties/model_properties.rs)
- [crates/dbt-schemas/src/schemas/serde.rs](crates/dbt-schemas/src/schemas/serde.rs)
- [crates/dbt-telemetry/src/schemas/span/mod.rs](crates/dbt-telemetry/src/schemas/span/mod.rs)
- [crates/dbt-test-utils/Cargo.toml](crates/dbt-test-utils/Cargo.toml)
- [crates/proto-rust/Cargo.toml](crates/proto-rust/Cargo.toml)
- [crates/proto-rust/README.md](crates/proto-rust/README.md)
- [crates/proto-rust/src/lib.rs](crates/proto-rust/src/lib.rs)

</details>



This glossary defines key terms and concepts used throughout the dbt codebase, with a focus on the Rust-based dbt Fusion engine (dbt-core v2). It explains these terms from both a conceptual and implementation perspective, linking them to relevant code entities and files. The definitions cover dbt's architectural elements, data structures, execution phases, and internal utilities. Diagrams illustrate the mappings between natural language terms and their code representations to assist in navigating the codebase.

---

## Fusion

**Definition:**  
Fusion is the code-name for the next-generation dbt Core engine, rewritten in Rust. It is a fast SQL compiler, local development framework, and analytical engine that replaces the prior Python implementation of dbt Core, aligning with dbt v2 feature goals.

**Implementation:**  
- The codebase is organized as a Cargo workspace containing multiple crates, such as `dbt-core`, `dbt-adapter`, `dbt-schemas`, and others that modularize functionality (see `Cargo.toml` lines 2-101).  
- Key components related to Fusion include crates for adapter implementations, runtime, schema definitions, Jinja template rendering, scheduling, and event telemetry.  
- Fusion introduces a Rust-based compiled manifest format, new scheduling and execution pipelines, and uses Apache Arrow and DataFusion libraries for data processing.

**Key Code Entities:**  
- `dbt-main` crate: orchestrates CLI entrypoints and command dispatch.  
- `dbt-adapter-core` & `dbt-adapter`: Adapter abstraction layers interfacing with warehouses.  
- `dbt-schemas`: Contains manifest node definitions, config schemas, and serialization.  
- `dbt-jinja-utils`: Provides the Jinja template engine extension for rendering compiled SQL.  
- `dbt-scheduler`: Manages node scheduling and execution orchestration.

**Sources:**  
- `Cargo.toml:2-101`  
- `CHANGELOG.md:4-79`  

---

## ADBC

**Definition:**  
ADBC (Arrow Database Connectivity) is a standardized data access layer built on Apache Arrow. In dbt Fusion, ADBC drivers are used to connect to different data warehouses via a consistent interface, enabling query execution, metadata introspection, and command submission.

**Implementation:**  
- The `dbt-adbc` crate contains the driver manifests and connection abstractions.  
- Adapters implement `AdapterEngine` traits using ADBC to route queries.  
- Cross-adapter features like query recording and replay are supported via `adbc-record-replay` crates.  
- Authentication and profile management also relate to ADBC driver usage (`dbt-adbc::Connection`, `AdbcEngine`).

**Key Code Entities:**  
- `AdapterImpl` in `dbt-adapter/src/adapter/adapter_impl.rs`: Central adapter implementation managing ADBC connections and query runs.  
- Trait `AdapterEngine`: Defines execution-related methods.  
- `ConnectionGuard`: Manages thread-local connections for Jinja context execution.

**Example:**  
- `execute_query_with_retry` function performs query executions with retries on transient failures.

**Sources:**  
- `crates/dbt-adapter/src/adapter/adapter_impl.rs:1-150`  
- `crates/dbt-adapter/src/adapter/mod.rs:1-189`  

---

## Node

**Definition:**  
A "node" in dbt represents a single resource (like a model, test, seed, snapshot, etc.) that constitutes an element of the dbt DAG (Directed Acyclic Graph). Each node corresponds to an executable unit or metadata asset processed during a dbt run.

**Implementation:**  
- Nodes are represented strongly with Rust enums and structs in the `dbt-schemas` crate under `schemas::nodes` and `schemas::manifest`.  
- Internal nodes use the `InternalDbtNodeWrapper` enum (e.g., variants for Model, Seed, Test), leveraging trait objects to expose common functionality for different node types.  
- Manifest nodes are represented by similar structs like `ManifestModel`, `ManifestSeed`, etc., which serialize to and from the on-disk manifest artifacts.

**Key Code Entities:**  
- `InternalDbtNodeWrapper` enum wraps node variants and exposes `as_internal_node()` to access patch-common traits.  
- `DbtNode` enum in manifest defines a similar tagged deserialization for runtime.  
- Traits like `InternalDbtNodeAttributes` abstract common node attribute access.  

**Example Access:**  
```rust
let node = InternalDbtNodeWrapper::Model(some_model);
let attributes = node.as_internal_node();
println!("Node name: {}", attributes.name());
```

**Sources:**  
- `crates/dbt-schemas/src/schemas/nodes.rs:53-177`  
- `crates/dbt-schemas/src/schemas/manifest/manifest.rs:50-70`  

---

## Materialization

**Definition:**  
Materialization defines *how* a dbt node is built in the data warehouse—e.g., as a table, view, incremental model, snapshot, or ephemeral query—and impacts the lifecycle and resource management of the node.

**Implementation:**  
- Materializations are enumerated under `DbtMaterialization` in `dbt-schemas/src/schemas/common.rs`.  
- Nodes hold a materialization attribute to define their build strategy (e.g., `table`, `view`, `incremental`).  
- The materialization macros and logic live in adapter macro packages (`dbt-adapter-core` and embedded SQL macros).  
- `AdapterImpl` applies materializations by compiling and sending the corresponding SQL commands through the adapter layer.

**Sources:**  
- `crates/dbt-schemas/src/schemas/common.rs:20-80`  
- `crates/dbt-adapter/src/adapter/adapter_impl.rs:60-90`  

---

## Manifest

**Definition:**  
A manifest is a structured snapshot of all relevant dbt nodes, macros, and resources in a project at a point in time. It contains fully resolved metadata and dependency graphs needed for compilation and execution phases.

**Implementation:**  
- Manifest representations live in `dbt-schemas/src/schemas/manifest`.  
- The top-level manifest enum is `DbtManifest` (currently aliasing `DbtManifestV12`) which contains metadata, node maps, groups, and disabled nodes.  
- Manifest nodes are versioned via the `v10`, `v11`, `v12` modules, aligning with schema evolution.  
- Functions like `build_manifest` assemble the manifest from resolved nodes and operations state.

**Key Code Entities:**  
- `DbtManifestV12`: The latest schema for manifests.  
- `ManifestModel`, `ManifestSnapshot`, `ManifestSeed`: Models for various node types serialized in the manifest.  
- `build_manifest`: Constructs the manifest from the resolver state.

**Sources:**  
- `crates/dbt-schemas/src/schemas/manifest/manifest.rs:1-173`  
- `crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs:1-207`  

---

## Epoch

**Definition:**  
An epoch in dbt represents a discrete snapshot of freshness or state index metadata, used to track data recency and orchestrate freshness checks.

**Implementation:**  
- Epochs are part of the `dbt-index-core` crate managing ingestion and parquet state ingestion.  
- They underpin freshness management by capturing metadata about last update times.  
- Epoch tracking facilitates efficient incremental execution and metadata validation.

**Sources:**  
- See references in `dbt-index-core` crate (implied from ToC 6.4).  

---

## Time Machine

**Definition:**  
Time Machine is a capability that records and replays adapter (warehouse) operations, enabling cross-version snapshot testing and validation. It supports capturing query executions and metadata to compare runs deterministically.

**Implementation:**  
- Implemented as the `TimeMachine` struct used inside the `Adapter` wrapper.  
- Supports recording events (queries/statements) and replaying them during tests or snapshot validation.  
- It handles serialization of adapter calls and responses for deterministic replay.

**Key Code Entities:**  
- `TimeMachine` struct in `dbt-adapter`.  
- Adapter `time_machine` option enables recording/replay.  
- Tightly integrated with `Adapter` and engine execution layers.

**Sources:**  
- `crates/dbt-adapter/src/adapter/mod.rs:90-110` (Adapter struct holding time_machine).  
- ToC 5.5 description suggests details in `dbt-adapter`.

---

## Run Cache

**Definition:**  
The run cache stores previous dbt run results remotely or locally to accelerate subsequent runs by skipping unchanged nodes and reusing past results.

**Implementation:**  
- Managed by the `dbt-state` and `dbt-defer` crates (`6.3 Run Cache, State Service and Defer` in ToC).  
- Run cache logic decides based on selectors and node state if a node needs to execute or can be skipped.  
- Supports integration with cloud storage or local caches.

**Sources:**  
- ToC section 6.3.  
- Related to `dbt-state` crate code (not shown).

---

## Dev Clone

**Definition:**  
A dev clone is an isolated development copy of a dbt project/environment enabling faster, parallel, and safe experimentation without affecting the production environment.

**Implementation:**  
- Managed as part of the scheduling and execution pipeline to create isolated clone environments.  
- Interacts with deferred execution and run cache to enforce fresh context.  
- Supported via hooks and remote services in the task scheduling crates.

**Sources:**  
- ToC section 6.3.  
- Implied integration with `dbt-defer` and `dbt-scheduler`.

---

## Taint

**Definition:**  
Taint is a system to mark certain nodes or data as dirty or out-of-date requiring rebuild. It allows propagation of change awareness through the dbt DAG to avoid invalid downstream results.

**Implementation:**  
- Taint tracking is integrated into the state service and run cache decisions.  
- Managed in `dbt-state` and scheduling crates to mark nodes needing rerun.  
- Supports selective execution and efficient incremental runs.

**Sources:**  
- ToC sections 6.3 and 6.1 (Scheduler and Run Cache).  

---

## Agent Skills

**Definition:**  
Agent skills are plugins or extensions packaged as `SKILL.md` directories used by dbt to extend its functionality especially for AI-assisted features.

**Implementation:**  
- Installed from packages and the project's `skill-paths` when packages are installed.  
- Controlled by the `ai_provider` feature flag.  
- Configured during package installation.

**Sources:**  
- `CHANGELOG.md` lines 54-57 describe addition of agent skills ([#14556]).  

---

# Natural Language to Code Entity Bridging Diagrams

```mermaid
flowchart TB
  subgraph Natural_Language_Space
    FUSION["Fusion"]
    ADBC["ADBC"]
    NODE["Node"]
    MATERIALIZATION["Materialization"]
    MANIFEST["Manifest"]
    EPOCH["Epoch"]
    TIME_MACHINE["Time Machine"]
    RUN_CACHE["Run Cache"]
    DEV_CLONE["Dev Clone"]
    TAINT["Taint"]
    AGENT_SKILLS["Agent Skills"]
  end

  subgraph Code_Entity_Space
    CRATE_CARGO["Cargo.toml workspace members"]
    ADAPTER_IMPL["AdapterImpl (crates/dbt-adapter/src/adapter/adapter_impl.rs)"]
    ADAPTER_MOD["Adapter (crates/dbt-adapter/src/adapter/mod.rs)"]
    DBT_SCHEMAS_NODES["InternalDbtNodeWrapper (dbt-schemas/src/schemas/nodes.rs)"]
    DBT_SCHEMAS_MANIFEST["DbtManifestV12 (dbt-schemas/src/schemas/manifest/manifest.rs)"]
    DBT_SCHEMAS_COMMON["DbtMaterialization enum (dbt-schemas/src/schemas/common.rs)"]
    DBT_INDEX_CORE["dbt-index-core crate (Epoch handling)"]
    TIME_MACHINE_STRUCT["TimeMachine struct inside Adapter"]
    DBT_STATE["dbt-state, dbt-defer crates (Run Cache)"]
    SCHEDULER["dbt-scheduler crate (Dev Clone, Taint)"]
    SKILL_INSTALL["AgentSkills-format SKILL.md directories, ai_provider flag"]

    FUSION --> CRATE_CARGO
    ADBC --> ADAPTER_IMPL
    ADBC --> ADAPTER_MOD
    NODE --> DBT_SCHEMAS_NODES
    MANIFEST --> DBT_SCHEMAS_MANIFEST
    MATERIALIZATION --> DBT_SCHEMAS_COMMON
    EPOCH --> DBT_INDEX_CORE
    TIME_MACHINE --> TIME_MACHINE_STRUCT
    RUN_CACHE --> DBT_STATE
    DEV_CLONE --> SCHEDULER
    TAINT --> SCHEDULER
    AGENT_SKILLS --> SKILL_INSTALL
```

**Sources:**  
- `Cargo.toml:2-101`  
- `crates/dbt-adapter/src/adapter/adapter_impl.rs:1-150`  
- `crates/dbt-adapter/src/adapter/mod.rs:1-189`  
- `crates/dbt-schemas/src/schemas/nodes.rs:53-177`  
- `crates/dbt-schemas/src/schemas/manifest/manifest.rs:1-173`  
- `crates/dbt-schemas/src/schemas/common.rs:10-80`  
- `CHANGELOG.md:50-70`  

---

# Detailed Workflow: Node Lifecycle from Manifest to Execution

```mermaid
flowchart TD
  subgraph LOAD_PARSE_RESOLVE
    FILES["Project files on disk (.sql, .yml)"]
    LOADER["dbt-loader crate: load(), clean()"]
    RESOLVER["Resource Resolvers: models, tests, sources, snapshots"]
    NODE_GRAPH["Resolved InternalDbtNodeWrapper Instances"]
  end

  subgraph MANIFEST_BUILD
    NODE_GRAPH --> MANIFEST_BUILDER["build_manifest (dbt-schemas/src/schemas/manifest/manifest.rs)"]
    MANIFEST["DbtManifestV12"]
  end

  subgraph SCHEDULING_EXECUTION
    MANIFEST --> SCHEDULER["dbt-scheduler: DAG Scheduling, node selection"]
    TASKS["Runnable/Renderable Tasks (dbt-tasks-core)"]
    RUNTIME["Execution Engine (dbt-runtime)"]
    WAREHOUSE["Warehouse via Adapter (dbt-adapter)"]
  end

  subgraph POST_PROCESS
    RUNTIME --> RUN_CACHE["Run Cache (dbt-state/dbt-defer)"]
    RUNTIME --> TIME_MACHINE["Time Machine (adapter recording/replay)"]
  end

  FILES --> LOADER
  LOADER --> RESOLVER 
  RESOLVER --> NODE_GRAPH
  NODE_GRAPH --> MANIFEST_BUILDER
  MANIFEST_BUILDER --> MANIFEST
  MANIFEST --> SCHEDULER
  SCHEDULER --> TASKS
  TASKS --> RUNTIME
  RUNTIME --> WAREHOUSE
```

**Explanation:**  
- Project resources are loaded and parsed to yield nodes.  
- Nodes are resolved into a graph with dependencies and configurations.  
- The manifest is built as a snapshot of the project state.  
- The scheduler selects nodes for execution and creates runnable tasks.  
- Tasks are executed via the runtime engine and adapter layer interfacing with the warehouse.  
- Post-run, the run cache and time machine manage caching and validation.

**Sources:**  
- ToC sections 3, 4, 5, 6.  
- `crates/dbt-schemas/src/schemas/manifest/manifest.rs`  
- `crates/dbt-scheduler/src/lib.rs` (implicit)  
- `crates/dbt-adapter/src/adapter/mod.rs`  

---

# Glossary Table of Terms and Their Primary Code Representations

| Term             | Description                                     | Primary Code Entities & Files                                                  |
|------------------|------------------------------------------------|-------------------------------------------------------------------------------|
| Fusion           | Rust rewrite of dbt-core v2 engine             | Workspace crates list `Cargo.toml` [Cargo.toml:2-101]()                       |
| ADBC             | Arrow Database Connectivity abstraction        | `AdapterImpl` [adapter_impl.rs:1-150](), `Adapter` [mod.rs:1-189]()           |
| Node             | dbt DAG resource, e.g., model, test, seed     | `InternalDbtNodeWrapper` [nodes.rs:53-177](), `DbtNode` [manifest.rs:50-70]() |
| Materialization  | Build strategy (table, view, incremental, etc) | `DbtMaterialization` enum [common.rs:20-80]()                                 |
| Manifest         | Snapshot of project nodes and metadata         | `DbtManifestV12` [manifest.rs:1-173]()                                        |
| Epoch            | Freshness snapshot unit                         | `dbt-index-core` crate (not shown)                                            |
| Time Machine     | Adapter event recording/replay infrastructure  | `TimeMachine` struct in `Adapter` [mod.rs:90-110]()                           |
| Run Cache        | Caching of previous runs to skip work          | `dbt-state` and `dbt-defer` crates (not shown)                               |
| Dev Clone        | Isolated development environment clone         | `dbt-scheduler` (implicit from ToC 6.3, 6.1)                                 |
| Taint            | Dirty marking for nodes requiring rebuild      | `dbt-scheduler` and `dbt-state` (implicit)                                   |
| Agent Skills     | AI-Assisted skill packages for dbt              | Installation via `ai_provider` flag [CHANGELOG.md:50-70]()                    |

---

# Explanation of Key Traits and Structs for Nodes

### `InternalDbtNodeWrapper`

A tagged enum deserializing nodes by resource type.

```rust
#[derive(Debug, Clone, Serialize, UntaggedEnumDeserialize)]
#[serde(tag = "resource_type")]
#[serde(rename_all = "snake_case")]
pub enum InternalDbtNodeWrapper {
    Model(Box<DbtModel>),
    Seed(Box<DbtSeed>),
    Test(Box<DbtTest>),
    UnitTest(Box<DbtUnitTest>),
    Source(Box<DbtSource>),
    Snapshot(Box<DbtSnapshot>),
    Exposure(Box<DbtExposure>),
    Function(Box<DbtFunction>),
}
```

Provides a method to access underlying node attributes generically via the trait `InternalDbtNodeAttributes`:

```rust
impl InternalDbtNodeWrapper {
    pub fn as_internal_node(&self) -> &dyn InternalDbtNodeAttributes {
        match self {
            InternalDbtNodeWrapper::Model(model) => model.as_ref(),
            InternalDbtNodeWrapper::Seed(seed) => seed.as_ref(),
            // similarly for other variants...
        }
    }
}
```

This abstraction is central to how dbt process nodes generically in the Rust engine.

**Source:**  
- `crates/dbt-schemas/src/schemas/nodes.rs:138-177`  

---

### `AdapterImpl`

Core warehouse interaction implementation, managing connections, query executions, and metadata introspection.

Key responsibilities:

- Executes queries with retries (`execute_query_with_retry`).  
- Manages type conversions for columns.  
- Nested adapter calls are tracked with thread-local counters.  
- Provides metadata adaptors per warehouse backend (BigQuery, Snowflake, etc).  
- Integrates time machine logic for record/replay.

**Source:**  
- `crates/dbt-adapter/src/adapter/adapter_impl.rs:1-158`  

---

# Summary

This glossary serves as a technical reference to key dbt system concepts and their concrete Rust implementations in Fusion. Understanding these terms with their code analogues aids in navigating the dbt-core v2 codebase, participating in development, and troubleshooting complex behaviors.

---

# End of Glossary (Page 10)