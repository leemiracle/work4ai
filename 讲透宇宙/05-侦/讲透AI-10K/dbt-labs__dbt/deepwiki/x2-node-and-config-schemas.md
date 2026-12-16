<!-- source: DeepWiki mcp.deepwiki.com · repo dbt-labs/dbt · extra page Node and Config Schemas · fetched 2026-11-19 -->

# Node and Config Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-loader/src/dbt_macro_assets/dbt-clickhouse/macros/adapters.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-clickhouse/macros/adapters.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-clickhouse/macros/materializations/materialized_view.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-clickhouse/macros/materializations/materialized_view.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-clickhouse/macros/materializations/table.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-clickhouse/macros/materializations/table.sql)
- [crates/dbt-schemas/src/dbt_types.rs](crates/dbt-schemas/src/dbt_types.rs)
- [crates/dbt-schemas/src/lib.rs](crates/dbt-schemas/src/lib.rs)
- [crates/dbt-schemas/src/schemas/common.rs](crates/dbt-schemas/src/schemas/common.rs)
- [crates/dbt-schemas/src/schemas/dbt_column.rs](crates/dbt-schemas/src/schemas/dbt_column.rs)
- [crates/dbt-schemas/src/schemas/manifest/manifest.rs](crates/dbt-schemas/src/schemas/manifest/manifest.rs)
- [crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs](crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs)
- [crates/dbt-schemas/src/schemas/nodes.rs](crates/dbt-schemas/src/schemas/nodes.rs)
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs](crates/dbt-schemas/src/schemas/prev_state/mod.rs)
- [crates/dbt-schemas/src/schemas/project/configs/analysis_config.rs](crates/dbt-schemas/src/schemas/project/configs/analysis_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/common.rs](crates/dbt-schemas/src/schemas/project/configs/common.rs)
- [crates/dbt-schemas/src/schemas/project/configs/config_merge.rs](crates/dbt-schemas/src/schemas/project/configs/config_merge.rs)
- [crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs](crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/exposure_config.rs](crates/dbt-schemas/src/schemas/project/configs/exposure_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/function_config.rs](crates/dbt-schemas/src/schemas/project/configs/function_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/metric_config.rs](crates/dbt-schemas/src/schemas/project/configs/metric_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/model_config.rs](crates/dbt-schemas/src/schemas/project/configs/model_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/seed_config.rs](crates/dbt-schemas/src/schemas/project/configs/seed_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/semantic_model_config.rs](crates/dbt-schemas/src/schemas/project/configs/semantic_model_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs](crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/source_config.rs](crates/dbt-schemas/src/schemas/project/configs/source_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/unit_test_config.rs](crates/dbt-schemas/src/schemas/project/configs/unit_test_config.rs)
- [crates/dbt-schemas/src/schemas/properties/model_properties.rs](crates/dbt-schemas/src/schemas/properties/model_properties.rs)
- [crates/dbt-schemas/src/schemas/serde.rs](crates/dbt-schemas/src/schemas/serde.rs)

</details>



This section documents the implementation and usage of node and configuration schemas within the dbt Fusion codebase (the Rust rewrite of dbt-core). It covers the internal representation of dbt nodes, per-resource configuration structures, the merging strategy of configurations, handling of columns, and dbt-specific type abstractions.

---

## 1. Purpose and Scope

Dbt models various artifacts such as models, seeds, snapshots, tests, sources, functions, exposures, and others as nodes. Each node has associated configurations that control its behavior during compilation and execution. The schema definitions for these nodes and configurations serve multiple purposes:

- **Node Traits and Wrappers:** Provide a common interface (`InternalDbtNodeAttributes`) for accessing node properties despite their different variants.
- **Configuration Structs:** Define the shape and semantics of per-resource, type-safe configuration options, supporting rich features like serialization, deserialization, and merging.
- **Config Merging:** Enable composition and inheritance of configurations from different levels (e.g., project, resource) with conflict resolution.
- **Columns and Types:** Model columns with typed metadata, including dbt’s domain-specific column types and granularities, ensuring consistent introspection and downstream processing.

The schemas are spread across multiple modules under the `crates/dbt-schemas/src/schemas` directory, with key files including `nodes.rs` for node traits and wrappers, and various `project/configs/*.rs` files for resource-specific configuration structs.

---

## 2. Internal Representation of Dbt Nodes

### 2.1 `InternalDbtNodeWrapper` Enum

The core enum `InternalDbtNodeWrapper` (defined in `schemas/nodes.rs`) wraps different dbt resource nodes as variants:

```rust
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

- The enum is tagged by the serialized `resource_type` field.
- Variant selection occurs during deserialization from JSON/YAML using `serde`.
- Each variant boxes its concrete node type struct.

### 2.2 Common Node Trait: `InternalDbtNodeAttributes`

Each node variant implements the `InternalDbtNodeAttributes` trait, which abstracts over the shared properties and behaviors like retrieving name, unique IDs, configuration data, columns, and refs. The `InternalDbtNodeWrapper` has a method to access this trait object:

```rust
impl InternalDbtNodeWrapper {
    pub fn as_internal_node(&self) -> &dyn InternalDbtNodeAttributes {
        match self {
            InternalDbtNodeWrapper::Model(model) => model.as_ref(),
            // similarly for other variants...
        }
    }
}
```

This design lets core dbt execution code interact with heterogeneous nodes via a uniform interface.

---

## 3. Configuration Structures

Dbt’s node configurations are richly typed to capture the behavior of different resource types in granular detail.

### 3.1 Per-Resource Config Structs

Each resource type has an associated `Project*Config` struct representing its configuration schema as parsed from project files or overrides. For example:

- `ProjectModelConfig` for models (`schemas/project/configs/model_config.rs`)
- `ProjectSeedConfig` for seeds (`schemas/project/configs/seed_config.rs`)
- `ProjectSnapshotConfig` for snapshots (`schemas/project/configs/snapshot_config.rs`)
- `ProjectSourceConfig` for sources (`schemas/project/configs/source_config.rs`)
- `ProjectDataTestConfig` for data tests (`schemas/project/configs/data_test_config.rs`)

Each struct is decorated with `dbt_yaml::DbtSchema` for validation, and derives serde traits for (de)serialization with `skip_serializing_none` or explicit handling of `None` values to optimize serialization size. They include fields for:

- Common attributes such as `enabled`, `tags`, `meta`.
- Warehouse-specific settings encapsulated in `WarehouseSpecificNodeConfig`.
- Hooks (`pre_hook`, `post_hook`), access controls, quoting rules.
- Various materialization and partitioning options.
- Metadata and adapter properties.

### 3.2 Example Snippet: Model Config Fields

From `ProjectModelConfig`:

```rust
pub struct ProjectModelConfig {
    pub access: Option<Access>,
    pub alias: Option<String>,
    pub materialized: Option<DbtMaterialization>,
    pub cluster_by: Option<ClusterConfig>,
    pub partition_by: Option<PartitionConfig>,
    pub columns_types: Option<BTreeMap<Spanned<String>, String>>,
    pub tags: Option<StringOrArrayOfStrings>,
    // ...more fields
}
```

This struct supports partial specification, with `Option` for each attribute to enable layered config merging.

---

## 4. Configuration Merging

Configuration merging is critical in dbt to compose configurations from multiple sources such as:

- Root project configuration
- Resource-specific overrides
- Target platform adaptations

The merging is implemented using traits and common functions in modules like `schemas/project/configs/config_merge.rs` — which define helpers like `Tags` and `TblProperties` with well-defined merge semantics (e.g., concatenation, overriding, set semantics).

Each config struct implements (or uses derived) merging logic typically by:

- Preferring explicitly set values over defaults.
- Merging collections (like tags) combinatorially, taking care to handle duplicates and ordering as appropriate.
- Merging nested structs recursively.

`WarehouseSpecificNodeConfig` is notable as it aggregates all warehouse-specific customized options into a single structure, easing unified access and merging.

---

## 5. Columns and DBT Types

The schemas for columns are defined in `schemas/dbt_column.rs`, referenced from nodes to model column metadata in dbt resources. Relevant types include:

- `DbtColumnRef` which captures column name, data type, description, and other metadata.
- Dimension types and granularities that support time-spine and other semantic operations.

Nodes carry collections of columns (`Vec<DbtColumnRef>`) serialized/deserialized consistently and are used for:

- Schema introspection
- Freshness and partition checks
- Documentation generation

---

## 6. Introspection and Safety Kinds

The `IntrospectionKind` enum provides context about the safety and origin of schema introspection within dbt nodes:

```rust
pub enum IntrospectionKind {
    None,
    Execute,
    UpstreamSchema,
    InternalSchema,
    ExternalSchema,
    This,
    Unknown,
}
```

- Indicates how safe an introspection context is (e.g., `None` is safe, `Execute` can be unsafe).
- Useful for validating configurations and runtime behavior around schema discovery.

---

## 7. Data Flow and Key API

### 7.1 Node Deserialization and Trait Access

- When dbt parses manifests or project files, nodes are deserialized into `InternalDbtNodeWrapper`.
- This wrapper delegates common attribute access via `as_internal_node()` returning a trait object.
- Trait methods give consistent unified views of node metadata (name, columns, refs, config).

### 7.2 Configuration Construction and Merging

- Project-level and resource-level config YAML files deserialize into respective `Project*Config` structs.
- Merge functions composed from `config_merge` are applied to build the final effective config for each node.
- Effective config is accessible through node attributes or resolved manifests.

---

## 8. Diagrams

### 8.1 Code Entity Relation: Node Types & Wrappers

```mermaid
classDiagram
    class InternalDbtNodeWrapper {
        <<enum>>
        +Model(Box<DbtModel>)
        +Seed(Box<DbtSeed>)
        +Test(Box<DbtTest>)
        +UnitTest(Box<DbtUnitTest>)
        +Source(Box<DbtSource>)
        +Snapshot(Box<DbtSnapshot>)
        +Exposure(Box<DbtExposure>)
        +Function(Box<DbtFunction>)
        +as_internal_node(): &InternalDbtNodeAttributes
    }

    class DbtModel {
        +as_internal_node()
    }

    class DbtSeed {
        +as_internal_node()
    }

    %% Trait for uniform node attribute access
    class InternalDbtNodeAttributes {
        <<trait>>
        +name(): &str
        +unique_id(): &str
        +columns(): &[DbtColumnRef]
        +config(): &ProjectModelConfig
    }

    InternalDbtNodeWrapper --> InternalDbtNodeAttributes : implements via variants
    DbtModel ..|> InternalDbtNodeAttributes
    DbtSeed ..|> InternalDbtNodeAttributes
```

### 8.2 Natural Language to Code Mapping: Configuration and Node Flow

```mermaid
flowchart TD
    A[User project YAML configs] --> B[Per-resource Config Structs]
    B --> C{Merge configs with inheritance}
    C --> D[Effective Node Config]
    E[dbt Manifest JSON] --> F[Deserializes to InternalDbtNodeWrapper]
    F --> G[Access node attributes via InternalDbtNodeAttributes]
    G --> H[Update with Effective Node Config]
    H --> I[Execution and Compilation Phases]

    style A fill:#f9f,stroke:#333,stroke-width:1px
    style I fill:#bbf,stroke:#333,stroke-width:1px
```

---

## 9. Summary

- `InternalDbtNodeWrapper` and `InternalDbtNodeAttributes` trait provide a polymorphic interface over heterogeneous dbt resource nodes.
- Resource configurations are defined in dedicated structs (`ProjectModelConfig`, `ProjectSeedConfig`, etc.) with precise typing and serialization support.
- Configuration merging strategy consolidates hierarchical config layers, enabling flexible user overrides.
- Columns and dbt types are formally modeled to support introspection and semantic correctness.
- Introspection kinds aid in managing schema safety contexts.
- The design supports maintainable, type-safe, and extensible node and config handling, central to dbt Fusion’s manifest handling and compilation.

---

## Sources

- `crates/dbt-schemas/src/schemas/nodes.rs:1-177`()
- `crates/dbt-schemas/src/schemas/project/configs/model_config.rs:1-173`()
- `crates/dbt-schemas/src/schemas/project/configs/seed_config.rs:1-140`()
- `crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs:1-178`()
- `crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs:1-95`()
- `crates/dbt-schemas/src/schemas/project/configs/source_config.rs:1-183`()
- `crates/dbt-schemas/src/schemas/common.rs:1-201`()
- `crates/dbt-schemas/src/lib.rs:1-179`()

---

