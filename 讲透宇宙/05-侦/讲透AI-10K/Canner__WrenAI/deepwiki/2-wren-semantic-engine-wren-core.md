<!-- source: DeepWiki mcp.deepwiki.com · repo Canner/WrenAI · page 2 Wren Semantic Engine (wren-core) · fetched 2026-11-19 -->

# Wren Semantic Engine (wren-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs](core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs)
- [core/wren-core/core/src/mdl/dialect/wren_dialect.rs](core/wren-core/core/src/mdl/dialect/wren_dialect.rs)
- [core/wren-core/core/src/mdl/mod.rs](core/wren-core/core/src/mdl/mod.rs)
- [core/wren-core/sqllogictest/test_files/model.slt](core/wren-core/sqllogictest/test_files/model.slt)

</details>



The **Wren Semantic Engine** (`wren-core`) is a high-performance, Rust-based core built on top of [Apache DataFusion](https://datafusion.apache.org/) [core/wren-core/core/src/mdl/mod.rs:1-40](). It serves as the primary engine for processing the **Modeling Definition Language (MDL)**, transforming high-level semantic queries into optimized, dialect-specific SQL [core/wren-core/core/src/mdl/context.rs:35-40](). It is composed of several crates, primarily `wren-semantic-core` and `wren-core-base` [core/wren-core/Cargo.toml:36-37]().

## Core Architecture

The engine operates by intercepting standard SQL queries and applying a series of custom DataFusion `AnalyzerRule` and `OptimizerRule` implementations [core/wren-core/core/src/mdl/context.rs:35-35](). These rules resolve semantic entities (`Models`, `Relationships`, `Views`) defined in the MDL into physical execution plans or unparsed SQL strings [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs:39-44]().

### The Transformation Workflow

The engine follows a multi-stage pipeline to bridge the gap between Natural Language/Semantic Space and the underlying Data Entity Space.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["NaturalLanguageQuestion"]
    end

    subgraph "Wren Semantic Engine (wren-core)"
        MDL["AnalyzedWrenMDL [core/src/mdl/mod.rs]"]
        Ctx["apply_wren_on_ctx [core/src/mdl/context.rs]"]
        Rules["AnalyzerRules: ExpandWrenViewRule, ModelAnalyzeRule, ModelGenerationRule"]
        Plan["LogicalPlan [datafusion]"]
    end

    subgraph "Code Entity Space"
        TableScan["TableScan (PhysicalTable)"]
        Dialect["WrenDialect [core/src/mdl/dialect/wren_dialect.rs]"]
        SQL["DialectSpecificSQL (BigQuery, Snowflake, etc.)"]
    end

    NL -->|Agent Translation| MDL
    MDL --> Ctx
    Ctx --> Rules
    Rules --> Plan
    Plan -->|Unparsing| Dialect
    Dialect --> SQL
    SQL --> TableScan
```

**Sources:** [core/wren-core/core/src/mdl/mod.rs:55-58](), [core/wren-core/core/src/mdl/context.rs:81-86](), [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:36-38]()

---

## Component Overviews

### MDL Manifest Schema
The `AnalyzedWrenMDL` struct is the central state holder for the semantic layer [core/wren-core/core/src/mdl/mod.rs:55-58](). It contains the `WrenMDL` which holds the `Manifest`, defining the structural metadata of the data environment, including `Models`, `Relationships`, and `Cubes` [core/wren-core/core/src/mdl/mod.rs:185-190](). The `Manifest` supports programmatic construction via `ManifestBuilder` [core/wren-core/core/src/mdl/mod.rs:4-4]().
*   For details, see [MDL Manifest Schema](#2.1).

**Sources:** [core/wren-core/core/src/mdl/mod.rs:55-58](), [core/wren-core/core/src/mdl/mod.rs:185-190](), [core/wren-core/core/src/mdl/mod.rs:4-4]()

### SQL Transformation Pipeline
The `apply_wren_on_ctx` function prepares a DataFusion `SessionContext` by injecting Wren-specific rules [core/wren-core/core/src/mdl/context.rs:81-86](). The engine supports two primary execution modes defined in `Mode`: `LocalRuntime` (executing queries directly against Parquet/CSV files) and `Unparse` (transforming the logical plan into a SQL string compatible with a target remote database) [core/wren-core/core/src/mdl/context.rs:143-152]().
*   For details, see [SQL Transformation Pipeline](#2.2).

**Sources:** [core/wren-core/core/src/mdl/context.rs:81-86](), [core/wren-core/core/src/mdl/context.rs:143-152](), [core/wren-core/core/src/mdl/context.rs:5-5]()

### Logical Plan Analysis
The `ModelAnalyzeRule` is the primary logic driver. It performs a three-pass analysis involving `ScopeManager` for column tracking and model transformation [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs:35-44](). The engine also uses specialized rules like `ModelGenerationRule` to inject joins and calculated fields [core/wren-core/core/src/logical_plan/analyze/model_generation.rs:29-34]() and `TimestampSimplify` to optimize expressions before they are unparsed [core/wren-core/core/src/mdl/context.rs:10-10]().
*   For details, see [Logical Plan Analysis and Model Generation](#2.3).

**Sources:** [core/wren-core/core/src/mdl/context.rs:8-10](), [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs:35-44](), [core/wren-core/core/src/logical_plan/analyze/model_generation.rs:30-34]()

### Dialect System
Wren supports multiple database backends through the `WrenDialect` and `InnerDialect` traits [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:36-38](). This system handles the nuances of SQL syntax, such as identifier quoting and function overrides for specific targets like BigQuery, Snowflake, or ClickHouse [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:40-118](). The `get_inner_dialect` factory instantiates the correct behavior based on the `DataSource` enum [core/wren-core/core/src/mdl/dialect/inner_dialect.rs:1-20]().
*   For details, see [Dialect System and SQL Unparsing](#2.4).

**Sources:** [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:36-38](), [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:40-118](), [core/wren-core/core/src/mdl/dialect/inner_dialect.rs:1-20]()

### Access Control
Wren enforces Row-Level Access Control (RLAC) and Column-Level Access Control (CLAC) by injecting filters and projections directly into the logical plan [core/wren-core/core/src/logical_plan/analyze/access_control.rs:175-181](). These rules are validated via `validate_rlac_rule` and `validate_clac_rule` and applied during the analysis phase based on `SessionPropertiesRef` [core/wren-core/core/src/logical_plan/analyze/access_control.rs:139-139]().
*   For details, see [Access Control (RLAC and CLAC)](#2.5).

**Sources:** [core/wren-core/core/src/mdl/context.rs:6-6](), [core/wren-core/core/src/logical_plan/analyze/access_control.rs:139-139](), [core/wren-core/core/src/logical_plan/analyze/access_control.rs:175-181]()

---

## Entity Mapping: Semantic to Logical

The following diagram illustrates how semantic definitions in the MDL are mapped to internal DataFusion logical entities during the transformation process.

```mermaid
graph LR
    subgraph "MDL Definitions (Semantic)"
        Model["Model [core/src/mdl/manifest.rs]"]
        Relationship["Relationship [core/src/mdl/manifest.rs]"]
        Column["Column (Calculated) [core/src/mdl/manifest.rs]"]
    end

    subgraph "Logical Plan Nodes (Code Entities)"
        ModelAnalyzeRule["ModelAnalyzeRule [core/src/logical_plan/analyze/model_anlayze.rs]"]
        ModelGenerationRule["ModelGenerationRule [core/src/logical_plan/analyze/model_generation.rs]"]
        ModelPlanNode["ModelPlanNode [core/src/logical_plan/analyze/plan.rs]"]
    end

    Model -->|Analyzed by| ModelAnalyzeRule
    Relationship -->|Resolved by| ModelGenerationRule
    Column -->|Expanded into| ModelPlanNode
    ModelAnalyzeRule --> ModelPlanNode
    ModelGenerationRule --> ModelPlanNode
```

**Sources:** [core/wren-core/core/src/mdl/context.rs:8-9](), [core/wren-core/core/src/logical_plan/analyze/plan.rs:70-77](), [core/wren-core/core/src/mdl/manifest.rs:1-20]()

---

