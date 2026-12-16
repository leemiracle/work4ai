<!-- source: DeepWiki mcp.deepwiki.com · repo dbt-labs/dbt · page 3 Project Loading, Parsing and Resolution · fetched 2026-11-19 -->

# Project Loading, Parsing and Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-loader/src/args.rs](crates/dbt-loader/src/args.rs)
- [crates/dbt-loader/src/clean.rs](crates/dbt-loader/src/clean.rs)
- [crates/dbt-loader/src/loader.rs](crates/dbt-loader/src/loader.rs)
- [crates/dbt-parser/src/resolve/resolve_tests/persist_generic_data_tests.rs](crates/dbt-parser/src/resolve/resolve_tests/persist_generic_data_tests.rs)
- [crates/dbt-parser/src/resolve/resolve_tests/utils.rs](crates/dbt-parser/src/resolve/resolve_tests/utils.rs)
- [crates/dbt-parser/src/resolver.rs](crates/dbt-parser/src/resolver.rs)
- [crates/dbt-schemas/src/dbt_utils.rs](crates/dbt-schemas/src/dbt_utils.rs)
- [crates/dbt-schemas/src/schemas/data_tests.rs](crates/dbt-schemas/src/schemas/data_tests.rs)
- [crates/dbt-schemas/src/schemas/project/dbt_project.rs](crates/dbt-schemas/src/schemas/project/dbt_project.rs)
- [crates/dbt-schemas/src/schemas/properties/seed_properties.rs](crates/dbt-schemas/src/schemas/properties/seed_properties.rs)
- [crates/dbt-schemas/src/schemas/properties/snapshot_properties.rs](crates/dbt-schemas/src/schemas/properties/snapshot_properties.rs)
- [crates/dbt-schemas/src/schemas/properties/source_properties.rs](crates/dbt-schemas/src/schemas/properties/source_properties.rs)
- [crates/dbt-schemas/src/schemas/relations/mod.rs](crates/dbt-schemas/src/schemas/relations/mod.rs)
- [crates/dbt-schemas/src/state.rs](crates/dbt-schemas/src/state.rs)
- [crates/dbt-skills/src/lib.rs](crates/dbt-skills/src/lib.rs)
- [crates/dbt-skills/src/providers.rs](crates/dbt-skills/src/providers.rs)

</details>



## Purpose and Scope
This page provides a high-level overview of how dbt Fusion (the Rust rewrite of dbt-core) transforms raw project files on disk into a validated, fully resolved node graph and execution manifest. This phase bridges static files—such as `dbt_project.yml`, `profiles.yml`, SQL models, CSV seeds, snapshot definitions, and YAML schema properties—into structured Rust types ready for compilation and scheduling. 

For deep technical details on each phase of this pipeline, refer to the following child pages:
- [Loader and Package Dependencies](#3.1)
- [Resource Resolvers](#3.2)
- [Semantic Layer: Metrics, Semantic Models, Exposures](#3.3)
- [Schemas and Manifest Artifacts](#3.4)

```mermaid
graph TD
    sub5 ["Natural Language Space"]
    sub5 -->| "Project Files & Configs" | sub6["Code Entity Space"]

    sub6 --> A["dbt-loader (crates/dbt-loader/src/loader.rs)"]
    A -->| "DbtState & Packages" | B["dbt-parser (crates/dbt-parser/src/resolver.rs)"]
    B -->| "Resource Resolvers" | C["dbt-schemas (crates/dbt-schemas/src/state.rs)"]
    C -->| "Resolved Node Graph" | D["Manifest Artifacts"]

    classDef default font-family:monospace;
```
*Sources: `crates/dbt-loader/src/loader.rs:1-181` [crates/dbt-loader/src/loader.rs](), `crates/dbt-parser/src/resolver.rs:88-116` [crates/dbt-parser/src/resolver.rs](), `crates/dbt-schemas/src/state.rs:43-57` [crates/dbt-schemas/src/state.rs]()*

---

## 3.1 Loader and Package Dependencies
The loading phase initiates the lifecycle by discovering project boundaries, validating profile configurations, resolving package dependencies, and constructing the initial runtime state. 

Managed by `dbt-loader`, this phase parses `dbt_project.yml` using `load_project_yml` [crates/dbt-loader/src/loader.rs:63-63]() and loads database profiles via `load_profiles` [crates/dbt-loader/src/loader.rs:67-67](). It processes resource path declarations specified by [`ResourcePathKind`](`crates/dbt-schemas/src/state.rs:43-57`)—such as model paths, macro paths, and seed paths—and interfaces with package management mechanisms (Hub, tarballs, and private package resolvers) to install dependencies into designated install paths.

For full implementation details, see [Loader and Package Dependencies](#3.1).

*Sources: `crates/dbt-loader/src/loader.rs:1-181` [crates/dbt-loader/src/loader.rs](), `crates/dbt-schemas/src/state.rs:43-57` [crates/dbt-schemas/src/state.rs]() *

---

## 3.2 Resource Resolvers
Once loading establishes the workspace context, the resolution phase takes over. Orchestrated by `resolve` in `crates/dbt-parser/src/resolver.rs` [crates/dbt-parser/src/resolver.rs:102-116](), this subsystem iterates over all project source assets and executes dedicated resolver routines for each resource type.

The resolver pipeline processes macros, models, data tests, snapshots, seeds, sources, analyses, functions, and selectors. It handles Jinja rendering contexts, infers primary keys, and builds generic data test entries using structures like [`DataTests`](`crates/dbt-schemas/src/schemas/data_tests.rs:11-15`) and [`TestUnrenderedConfigs`](`crates/dbt-parser/src/resolve/resolve_tests/persist_generic_data_tests.rs:75-80`).

```mermaid
graph TD
    sub7 ["Natural Language Space"]
    sub7 -->| "Source Asset Types" | sub8["Code Entity Space"]

    sub8 --> R["resolve() (crates/dbt-parser/src/resolver.rs)"]
    R --> M["resolve_models()"]
    R --> T["resolve_data_tests()"]
    R --> S["resolve_seeds()"]
    R --> SNAP["resolve_snapshots()"]
    R --> SRC["resolve_sources()"]
    R --> MAC["resolve_macros()"]

    classDef default font-family:monospace;
```
*Sources: `crates/dbt-parser/src/resolver.rs:59-83` [crates/dbt-parser/src/resolver.rs](), `crates/dbt-schemas/src/schemas/data_tests.rs:11-15` [crates/dbt-schemas/src/schemas/data_tests.rs](), `crates/dbt-parser/src/resolve/resolve_tests/persist_generic_data_tests.rs:75-80` [crates/dbt-parser/src/resolve/resolve_tests/persist_generic_data_tests.rs]()*

For full implementation details, see [Resource Resolvers](#3.2).

---

## 3.3 Semantic Layer: Metrics, Semantic Models, Exposures
In addition to traditional SQL and seed assets, dbt Fusion resolves higher-order semantic constructs. These include metrics, semantic models, saved queries, and downstream exposures defined across project YAML files.

The parser extracts these definitions into semantic manifests and coordinates with metricflow asset representations, ensuring that semantic queries and metrics validate correctly against the resolved node graph before compilation begins.

For full implementation details, see [Semantic Layer: Metrics, Semantic Models, Exposures](#3.3).

*Sources: `crates/dbt-parser/src/resolver.rs:67-73` [crates/dbt-parser/src/resolver.rs](), `crates/dbt-schemas/src/schemas/project/dbt_project.rs:162-183` [crates/dbt-schemas/src/schemas/project/dbt_project.rs]()*

---

## 3.4 Schemas and Manifest Artifacts
The final output of the loading, parsing, and resolution pipeline is a unified manifest artifact along with internal node representations. Defined in `dbt-schemas`, these structures enforce strict type safety for resource configurations, column properties, and manifest versions (such as v10 through v12).

This sub-topic encompasses node and config schemas implementing traits like `InternalDbtNode`, state comparison objects, and catalog schemas necessary for downstream scheduling and execution.

For full implementation details, see [Schemas and Manifest Artifacts](#3.4).

*Sources: `crates/dbt-schemas/src/state.rs:1-40` [crates/dbt-schemas/src/state.rs](), `crates/dbt-schemas/src/schemas/project/dbt_project.rs:128-188` [crates/dbt-schemas/src/schemas/project/dbt_project.rs]()*

---

