<!-- source: DeepWiki mcp.deepwiki.com · repo dbt-labs/dbt · extra page Manifest, Prev State and Catalogs · fetched 2026-11-19 -->

# Manifest, Prev State and Catalogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-adapter/src/catalog_relation.rs](crates/dbt-adapter/src/catalog_relation.rs)
- [crates/dbt-adapter/src/catalog_relation/catalog_relation_v2.rs](crates/dbt-adapter/src/catalog_relation/catalog_relation_v2.rs)
- [crates/dbt-adapter/tests/duckdb_attach_fixtures/glue_explicit_endpoint/catalogs.yml](crates/dbt-adapter/tests/duckdb_attach_fixtures/glue_explicit_endpoint/catalogs.yml)
- [crates/dbt-adapter/tests/duckdb_attach_fixtures/horizon_duckdb/catalogs.yml](crates/dbt-adapter/tests/duckdb_attach_fixtures/horizon_duckdb/catalogs.yml)
- [crates/dbt-adapter/tests/duckdb_attach_fixtures/horizon_duckdb_user_overrides/catalogs.yml](crates/dbt-adapter/tests/duckdb_attach_fixtures/horizon_duckdb_user_overrides/catalogs.yml)
- [crates/dbt-adapter/tests/duckdb_attach_fixtures/iceberg_rest_endpoint_type_glue/catalogs.yml](crates/dbt-adapter/tests/duckdb_attach_fixtures/iceberg_rest_endpoint_type_glue/catalogs.yml)
- [crates/dbt-adapter/tests/duckdb_attach_fixtures/s3_tables_endpoint_type/catalogs.yml](crates/dbt-adapter/tests/duckdb_attach_fixtures/s3_tables_endpoint_type/catalogs.yml)
- [crates/dbt-adapter/tests/duckdb_attach_fixtures/unity_duckdb/catalogs.yml](crates/dbt-adapter/tests/duckdb_attach_fixtures/unity_duckdb/catalogs.yml)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/file_format.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/file_format.sql)
- [crates/dbt-loader/tests/macros/relations.rs](crates/dbt-loader/tests/macros/relations.rs)
- [crates/dbt-schemas/src/lib.rs](crates/dbt-schemas/src/lib.rs)
- [crates/dbt-schemas/src/schemas/common.rs](crates/dbt-schemas/src/schemas/common.rs)
- [crates/dbt-schemas/src/schemas/dbt_catalogs.rs](crates/dbt-schemas/src/schemas/dbt_catalogs.rs)
- [crates/dbt-schemas/src/schemas/dbt_catalogs_v2.rs](crates/dbt-schemas/src/schemas/dbt_catalogs_v2.rs)
- [crates/dbt-schemas/src/schemas/dbt_column.rs](crates/dbt-schemas/src/schemas/dbt_column.rs)
- [crates/dbt-schemas/src/schemas/manifest/bigquery_partition.rs](crates/dbt-schemas/src/schemas/manifest/bigquery_partition.rs)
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

</details>



This page details the structure and generation of dbt's manifest, the comparison of state artifacts for incremental builds, and the schemas used for catalogs. It covers the `build_manifest` function, manifest versions (v10-v12), state artifact comparison logic, and the schemas for `catalogs.json` (v1 and v2), including BigQuery-specific partitioning configurations.

## Manifest Generation (`build_manifest`)

The dbt manifest is a comprehensive JSON representation of a dbt project, including all models, tests, sources, macros, and other resources. It is generated during the compilation phase and serves as the blueprint for dbt's execution. The `build_manifest` function is responsible for constructing this artifact.

The `build_manifest` function takes an `invocation_id` and a `ResolverState` as input. The `ResolverState` contains the parsed and resolved nodes, operations, and project configurations.

The process involves:
1.  **Building Parent and Child Maps**: `build_parent_and_child_maps` is called to establish the relationships between nodes.
2.  **Building Group Map**: `build_group_map` organizes nodes by their assigned groups.
3.  **Building Disabled Map**: `build_disabled_map` identifies and lists disabled nodes.
4.  **Populating Metadata**: The `ManifestMetadata` struct [crates/dbt-schemas/src/schemas/manifest/manifest.rs:69-82]() is populated with information such as `dbt_schema_version`, `dbt_version`, `generated_at`, `invocation_id`, `project_name`, `adapter_type`, and `quoting`. The `dbt_schema_version` is set to "manifest" version 12 [crates/dbt-schemas/src/schemas/manifest/manifest.rs:137]().
5.  **Converting Nodes**: Each resolved node from `resolver_state.nodes` is converted into its corresponding `ManifestNode` type (e.g., `DbtModel` to `ManifestModel` [crates/dbt-schemas/src/schemas/manifest/manifest.rs:163-168]()). Special handling exists for public models from publications, where their paths are cleared [crates/dbt-schemas/src/schemas/manifest/manifest.rs:170-172]().

The `DbtNode` enum [crates/dbt-schemas/src/schemas/manifest/manifest.rs:54-65]() represents the various types of nodes that can exist in the manifest, such as `Model`, `Test`, `Snapshot`, `Seed`, `Operation`, `Analysis`, `Function`, and `Check`.

```mermaid
graph TD
    A[Invocation ID] --> B{build_manifest(invocation_id, resolver_state)};
    C[ResolverState] --> B;
    B --> D[build_parent_and_child_maps];
    B --> E[build_group_map];
    B --> F[build_disabled_map];
    B --> G[Populate ManifestMetadata];
    G --> G1[dbt_schema_version: "manifest" v12];
    G --> G2[dbt_version];
    G --> G3[generated_at];
    G --> G4[invocation_id];
    G --> G5[project_name];
    G --> G6[adapter_type];
    G --> G7[quoting];
    B --> H{Iterate resolver_state.nodes};
    H --> I[Convert DbtModel to ManifestModel];
    I --> I1{Check if public model from publication};
    I1 -- Yes --> I2[Clear path attributes];
    I1 -- No --> I3[Keep path attributes];
    H --> J[Convert other node types];
    B --> K[DbtManifestV12];
```
**Manifest Generation Process**
Sources:
- [crates/dbt-schemas/src/schemas/manifest/manifest.rs:128-173]()
- [crates/dbt-schemas/src/schemas/manifest/manifest.rs:54-65]()
- [crates/dbt-schemas/src/schemas/manifest/manifest.rs:69-82]()

### Manifest Versions (v10-v12)

dbt schemas evolve over time, and the manifest reflects these changes through versioning. The `dbt-schemas` crate provides definitions for different manifest versions. Currently, `DbtManifestV12` [crates/dbt-schemas/src/schemas/manifest/manifest.rs:113]() is the default and latest version. Older versions like `DbtManifestV10` [crates/dbt-schemas/src/schemas/manifest/manifest.rs:118]() and `DbtManifestV11` [crates/dbt-schemas/src/schemas/manifest/manifest.rs:119]() are also defined for backward compatibility.

The `ManifestCommonAttributes` [crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs:88-112]() and `ManifestMaterializableCommonAttributes` [crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs:115-141]() structs define the common fields across different node types within the manifest, such as `unique_id`, `name`, `package_name`, `fqn`, `path`, `description`, `tags`, and `meta`.

The `ManifestNodeBaseAttributes` [crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs:143-198]() provides attributes common to all materializable nodes, including `alias`, `relation_name`, `compiled_path`, `build_path`, `columns`, `depends_on`, `refs`, `sources`, `functions`, `raw_code`, `compiled_code`, `checksum`, and `language`.

## State Artifacts Comparison

dbt uses "state artifacts" to compare the current project with a previous run, enabling features like `state:modified` and `state:new` selectors. The `StateArtifacts` struct [crates/dbt-schemas/src/schemas/prev_state/mod.rs:38-54]() encapsulates the necessary information from a previous run, including nodes, run results, and source freshness results.

The `StateArtifacts` struct contains:
*   `nodes`: An `Option<Nodes>` representing the nodes from the previous manifest.
*   `run_results`: An `Option<RunResultsArtifact>` for the previous run's results.
*   `source_freshness_results`: An `Option<FreshnessResultsArtifact>` for source freshness.
*   `state_path`: The path to the state directory.
*   `target_path`: An optional target path.
*   `test_sig_index`: A `HashMap` mapping `TestSignature` to `Option<String>` (unique ID), used to identify tests.
*   `test_full_name_index`: A `HashMap` mapping full test names to unique IDs.
*   `truncated_name_to_state_uid`: A lazily populated map for truncated test names to state unique IDs.

The `OnManifestLoadFailure` enum [crates/dbt-schemas/src/schemas/prev_state/mod.rs:25-35]() defines how errors during manifest loading are handled: `Error`, `Warn`, or `Ignore`.

The `ModificationType` enum [crates/dbt-schemas/src/schemas/prev_state/mod.rs:56-65]() categorizes the type of modification detected between the current and previous state, such as `Body`, `Configs`, `Relation`, `PersistedDescriptions`, `Macros`, `Contract`, or `Any`.

Key comparison logic includes:
*   `log_state_mod_diff` [crates/dbt-schemas/src/schemas/project/configs/common.rs:31-62](): Logs differences detected during state comparison.
*   `array_of_strings_eq` [crates/dbt-schemas/src/schemas/project/configs/common.rs:66-76](): Compares `Option<StringOrArrayOfStrings>`, treating `None` and empty arrays as equal.
*   `tags_eq_vec` [crates/dbt-schemas/src/schemas/project/configs/common.rs:79-95](): Compares `Vec<String>` tags with set semantics, ignoring order and duplicates.
*   `unrendered_hook_value_eq` [crates/dbt-schemas/src/schemas/prev_state/mod.rs:132-141](): Compares unrendered hook values, handling different YAML representations.
*   `TestSignature` [crates/dbt-schemas/src/schemas/prev_state/mod.rs:67-75](): Used to uniquely identify tests for comparison, considering name, namespace, attached node, column name, and normalized kwargs.
*   `build_source_unique_id_for_state_comparison` [crates/dbt-schemas/src/schemas/prev_state/mod.rs:143-158](): Reconstructs dbt-core style source unique IDs for consistent comparison, especially for BigQuery wildcard sources.

```mermaid
graph TD
    A[Current Project] --> B{StateArtifacts};
    C[Previous Manifest (manifest.json)] --> B;
    D[Previous Run Results (run_results.json)] --> B;
    E[Previous Source Freshness (sources.json)] --> B;

    B --> F[Nodes from previous manifest];
    B --> G[Run results from previous run];
    B --> H[Source freshness from previous run];
    B --> I[Test Signature Index];
    B --> J[Test Full Name Index];
    B --> K[Truncated Name to State UID Map];

    subgraph Comparison Logic
        L[log_state_mod_diff] --> M{Detects differences};
        N[array_of_strings_eq] --> M;
        O[tags_eq_vec] --> M;
        P[unrendered_hook_value_eq] --> M;
        Q[TestSignature] --> I;
        R[build_source_unique_id_for_state_comparison] --> M;
    end

    M --> S[ModificationType];
    S --> T[State:modified / State:new selectors];
```
**State Artifacts Comparison Flow**
Sources:
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs:38-54]()
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs:25-35]()
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs:56-65]()
- [crates/dbt-schemas/src/schemas/project/configs/common.rs:31-62]()
- [crates/dbt-schemas/src/schemas/project/configs/common.rs:66-76]()
- [crates/dbt-schemas/src/schemas/project/configs/common.rs:79-95]()
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs:132-141]()
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs:67-75]()
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs:143-158]()

## Catalogs (v1/v2 Schemas)

dbt generates `catalog.json` files that contain metadata about the tables and views in the data warehouse. This metadata is used by dbt Docs and other tools. The `dbt-schemas` crate defines two versions of the catalog schema: v1 and v2.

### Catalog v1 Schema

The v1 catalog schema is defined in `dbt_catalogs.rs` [crates/dbt-schemas/src/schemas/dbt_catalogs.rs](). Key structs include:
*   `DbtCatalogsView`: The top-level structure for the catalog, containing `metadata` and `nodes`.
*   `CatalogSpecView`: Represents the specification for a catalog entry.
*   `AdapterPropsView`: Adapter-specific properties.
*   `DatabricksUnityPropsView`: Properties specific to Databricks Unity Catalog.
*   `SnowflakeBuiltInPropsView`, `SnowflakeRestPropsView`: Snowflake-specific properties.
*   `FileFormat`, `SerializationPolicy`, `TargetFileSize`, `WriteIntegrationView`: Enums and structs for file format and serialization details.

The `build_catalog` function [crates/dbt-schemas/src/schemas/legacy_catalog/catalog.rs:73]() is responsible for generating the v1 catalog. It takes a `ResolverState` and `DbtManifest` as input and constructs `DbtCatalog` objects, which include `CatalogTable` and `ColumnMetadata`.

### Catalog v2 Schema

The v2 catalog schema is defined in `dbt_catalogs_v2.rs` [crates/dbt-schemas/src/schemas/dbt_catalogs_v2.rs](). A notable addition in v2 is the `TableFormat` enum [crates/dbt-schemas/src/schemas/dbt_catalogs_v2.rs:10](), which allows specifying table formats like `Delta`, `Iceberg`, or `Hudi`.

### BigQuery Partitions

BigQuery-specific partitioning configurations are handled within the manifest and catalog schemas. The `BigqueryPartitionConfig` struct [crates/dbt-schemas/src/schemas/manifest/bigquery_partition.rs:10]() defines how tables are partitioned in BigQuery. This includes:
*   `field`: The field used for partitioning.
*   `data_type`: The data type of the partitioning field.
*   `time_unit`: For time-unit partitioning (e.g., `DAY`, `HOUR`).
*   `range`: For integer-range partitioning, defined by `start`, `end`, and `interval`.
*   `expiration_days`: The number of days after which partitions expire.
*   `require_partition_filter`: Whether a partition filter is required for queries.

These configurations can be specified in `model_config.rs` [crates/dbt-schemas/src/schemas/project/configs/model_config.rs:103-106](), `seed_config.rs` [crates/dbt-schemas/src/schemas/project/configs/seed_config.rs:149-150](), `snapshot_config.rs` [crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs:28-29](), `source_config.rs` [crates/dbt-schemas/src/schemas/project/configs/source_config.rs:55-58](), and `data_test_config.rs` [crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs:158-161]() through `partition_by` and `cluster_by` fields, which are part of `WarehouseSpecificNodeConfig` [crates/dbt-schemas/src/schemas/project/configs/common.rs:103-104]().

```mermaid
graph TD
    A[dbt Project] --> B[Compilation];
    B --> C[Manifest (manifest.json)];
    B --> D[Catalog (catalog.json)];

    subgraph Manifest
        C1[DbtManifestV12] --> C2[ManifestMetadata];
        C1 --> C3[Manifest Nodes];
        C3 --> C4[ManifestModel];
        C3 --> C5[ManifestSeed];
        C3 --> C6[ManifestSnapshot];
        C3 --> C7[ManifestSource];
        C3 --> C8[ManifestDataTest];
        C3 --> C9[BigqueryPartitionConfig];
    end

    subgraph Catalog v1
        D1[DbtCatalogsView] --> D2[Metadata];
        D1 --> D3[Nodes];
        D3 --> D4[CatalogTable];
        D4 --> D5[ColumnMetadata];
        D3 --> D6[AdapterPropsView];
        D6 --> D7[DatabricksUnityPropsView];
        D6 --> D8[SnowflakeBuiltInPropsView];
    end

    subgraph Catalog v2
        D9[DbtCatalogsV2] --> D10[TableFormat];
        D10 --> D11[Delta];
        D10 --> D12[Iceberg];
        D10 --> D13[Hudi];
    end

    C9 --> E[BigQuery Partitioning];
    E --> F[field];
    E --> G[data_type];
    E --> H[time_unit];
    E --> I[range];
    I --> I1[start];
    I --> I2[end];
    I --> I3[interval];
    E --> J[expiration_days];
    E --> K[require_partition_filter];
```
**Manifest and Catalog Schemas with BigQuery Partitions**
Sources:
- [crates/dbt-schemas/src/schemas/dbt_catalogs.rs]()
- [crates/dbt-schemas/src/schemas/dbt_catalogs_v2.rs]()
- [crates/dbt-schemas/src/schemas/legacy_catalog/catalog.rs:73]()
- [crates/dbt-schemas/src/schemas/manifest/bigquery_partition.rs:10]()
- [crates/dbt-schemas/src/schemas/project/configs/model_config.rs:103-106]()
- [crates/dbt-schemas/src/schemas/project/configs/seed_config.rs:149-150]()
- [crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs:28-29]()
- [crates/dbt-schemas/src/schemas/project/configs/source_config.rs:55-58]()
- [crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs:158-161]()
- [crates/dbt-schemas/src/schemas/project/configs/common.rs:103-104]()

---

