<!-- source: DeepWiki mcp.deepwiki.com · repo Canner/WrenAI · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/wren-context-loader/src/project.rs](core/wren-context-loader/src/project.rs)
- [core/wren-context-loader/src/source_fs.rs](core/wren-context-loader/src/source_fs.rs)
- [core/wren-context-loader/tests/consumer_lineage.rs](core/wren-context-loader/tests/consumer_lineage.rs)
- [core/wren-context-loader/tests/declared_defaults_catalog.rs](core/wren-context-loader/tests/declared_defaults_catalog.rs)
- [core/wren-context-loader/tests/digest.rs](core/wren-context-loader/tests/digest.rs)
- [core/wren-context-loader/tests/project_reading.rs](core/wren-context-loader/tests/project_reading.rs)
- [core/wren-context-loader/tests/semantics_catalog.rs](core/wren-context-loader/tests/semantics_catalog.rs)
- [docs/core/reference/mdl.md](docs/core/reference/mdl.md)
- [misc/wren-ai-architecture-dark.png](misc/wren-ai-architecture-dark.png)
- [misc/wren-ai-architecture.png](misc/wren-ai-architecture.png)
- [misc/wren-ai-banner-dark.png](misc/wren-ai-banner-dark.png)
- [misc/wren-ai-banner.png](misc/wren-ai-banner.png)

</details>



This glossary defines technical terms, architectural components, and domain-specific code entities used within the WrenAI codebase. It bridges natural language concepts with implementation details across the Rust core (`wren-core`), Python SDK (`wrenai`), context loader (`wren-context-loader`), and agent integrations.

## Core Architectural Concepts & MDL

### MDL (Modeling Definition Language)
The semantic contract of WrenAI defining business logic (models, relationships, metrics) in machine-readable files so AI agents understand data beyond raw schemas [README.md:40-42]().
*   **WrenMDL**: The primary Rust struct holding the manifest, qualified references, and registered table providers [core/wren-core/core/src/mdl/mod.rs:185-190]().
*   **AnalyzedWrenMDL**: A wrapper around `WrenMDL` including calculated lineage information, produced by the analysis phase [core/wren-core/core/src/mdl/mod.rs:55-58]().

### Manifest
The top-level data structure representing an entire semantic project, containing collections of Models, Relationships, Views, Cubes, and DataSources [core/wren-core-base/src/mdl/manifest.rs:96-120]().
*   **schema_version / layoutVersion**: Versioning fields for project layouts and manifest schemas ensuring backward compatibility [docs/core/reference/mdl.md:47-67]().

### `knowledge/`
A first-class directory in `schema_version: 5` projects containing rules (`knowledge/rules/`), glossary entries, metrics, caveats, and NL-SQL pairs (`knowledge/sql/`) that feed agent memory and compile into capability catalogs [docs/core/reference/mdl.md:34-38](), [core/wren-context-loader/tests/digest.rs:53-68]().

### Declared Defaults
Explicitly declared default rules and capabilities referenced in rule front-matters (e.g., `knowledge/rules/*.md`), validated by the `wren` CLI and compiled into the capability catalog [core/wren-context-loader/tests/declared_defaults_catalog.rs:1-12]().

### Ossie / OSI (Open Semantic Interchange)
An interoperability standard and file interchange format (`ossie.py`) allowing WrenAI projects to import and export semantic definitions with tools like dbt and OpenMetadata.

### Context Layer Space Mapping
WrenAI categorizes context into layers mapping Natural Language Space to Code Entity Space:

| Layer | Code Entity / Mechanism | Description |
| :--- | :--- | :--- |
| **Structural** | `table_reference`, `Column.type` | Physical mapping to warehouse tables [core/wren-core-base/src/mdl/manifest.rs:142-150](). |
| **Semantic** | `Model`, `is_calculated`, `Relationship` | Business-facing entities and join paths [core/wren-core-base/src/mdl/manifest.rs:78-80](). |
| **Business** | `knowledge/`, `Cubes` | High-level metrics, rules, and canonical definitions [docs/core/reference/mdl.md:34-38](). |
| **Operational** | `RLAC`, `CLAC`, `SessionProperty` | Governance and access control rules [core/wren-core-base/src/mdl/manifest.rs:88-90](). |
| **Behavioral** | `Memory`, `LanceDB` | History of successful NL-to-SQL pairs and schema indexing [README.md:44-48](). |

Sources: [core/wren-core-base/src/mdl/manifest.rs:77-132](), [README.md:40-58](), [docs/core/reference/mdl.md:34-38]()

---

## Modeling Entities

### Model
A semantic representation of a physical table (`table_reference`) or a derived SQL query (`ref_sql`) that exposes filtered and enriched columns to agents [core/wren-core-base/src/mdl/manifest.rs:78-78](), [docs/core/reference/mdl.md:84-100]().

### Relationship
Encapsulates join types (e.g., `MANY_TO_ONE`) and join conditions between two models, preventing agents from guessing join keys [core/wren-core-base/src/mdl/manifest.rs:80-80]().

### Cube
A multi-dimensional OLAP structure containing measures, dimensions, and time dimensions [core/wren-core-base/src/mdl/manifest.rs:86-86]().

### View
A virtual model defined by a statement that expands during query planning [core/wren-core-base/src/mdl/manifest.rs:81-81](), [core/wren-context-loader/tests/project_reading.rs:63-80]().

Sources: [core/wren-core-base/src/mdl/manifest.rs:78-86](), [docs/core/reference/mdl.md:84-100]()

---

## Semantic Engine (`wren-core`) Components

### SQL Transformation Pipeline & Execution
Transforms user queries written against MDL models into native SQL for target data sources using DataFusion logical planning, optimization rules, and unparsing [core/wren-core/core/src/mdl/context.rs:81-154]().

### ModelPlanNode & ScopeManager
*   **ModelPlanNode**: A custom DataFusion logical plan node representing an MDL model [core/wren-core/core/src/logical_plan/analyze/plan.rs:70-77]().
*   **ScopeManager**: Tracks column visibility, required columns, and aliases across model analysis passes (`ModelAnalyzeRule`) [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs:35-47]().

### Dialect System
*   **WrenDialect / InnerDialect**: Dialect abstraction handling backend-specific SQL unparsing, scalar function mapping (e.g., `to_char`), remote functions, and identifier quoting [core/wren-core/core/src/mdl/mod.rs:29-29]().

### Governance & Access Control
*   **RLAC (Row-Level Access Control)**: Automatically injects `WHERE` clauses based on session properties [core/wren-core-base/src/mdl/manifest.rs:88-88]().
*   **CLAC (Column-Level Access Control)**: Restricts or masks column access based on permissions [core/wren-core-base/src/mdl/manifest.rs:89-89]().
*   **Session Property**: Request-scoped variables (e.g., timezone, tenant ID) driving RLAC and CLAC [core/wren-core/core/src/mdl/context.rs:87-89]().

Diagram: Natural Language to Code Entity Space Transformation
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL[""Top customers by sales""]
    end

    subgraph "Code_Entity_Space"
        UserSQL[""SQL against MDL Models""]
        AnalyzedMDL["AnalyzedWrenMDL"]
        ScopeMgr["ScopeManager"]
        ModelNode["ModelPlanNode"]
        DF_Plan["DataFusion LogicalPlan"]
        NativeSQL["InnerDialect SQL Unparser"]
    end

    NL -->|"Agent reasoning"| UserSQL
    UserSQL -->|"apply_wren_on_ctx"| ScopeMgr
    ScopeMgr --> AnalyzedMDL
    AnalyzedMDL --> ModelNode
    ModelNode --> DF_Plan
    DF_Plan --> NativeSQL
```
Sources: [core/wren-core/core/src/mdl/context.rs:81-154](), [core/wren-core/core/src/logical_plan/analyze/plan.rs:70-77](), [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs:35-47]()

---

## Execution & CLI Operations

### Dry-plan & Dry-run
*   **Dry-plan**: CLI command validating project MDL compilation and generating logical plans without executing queries against the warehouse.
*   **Dry-run**: CLI command executing generated SQL with safe row limits or EXPLAIN wrappers to verify correctness before agent deployment.

### CTE Rewriter
A Python pipeline (`cte_rewriter.py`) utilizing sqlglot to expand MDL models into Common Table Expressions for execution engines lacking native `wren-core` support [core/wren/pyproject.toml:25-27]().

### DataSource & ConnectorABC
*   **DataSource**: Enum of supported backends (`Postgres`, `BigQuery`, `DuckDB`, etc.) [core/wren-core-base/src/mdl/manifest.rs:178-202]().
*   **ConnectorABC**: Abstract base class for Python data source connectors handling connection state, type mapping, and statement timeouts.

Sources: [core/wren-core-base/src/mdl/manifest.rs:178-202](), [README.md:86-91]()

---

## Agent Runtimes, Memory & Serving

### Memory & LanceDB
A semantic memory subsystem backing project intelligence, indexing schemas and storing verified natural-language-to-SQL pairs for agent recall [README.md:44-48]().

### Skills & Discovery Stub
*   **Skills**: Structured workflow guides (e.g., `onboarding`, `enrich-context`, `genbi`) delivered via CLI [README.md:104-105]().
*   **Discovery Stub**: A compact file installed into agent client environments (Claude Code, Cursor) enabling dynamic capability discovery [README.md:98-101]().

### Warble, context-loader & pi runtime
*   **Warble / context-loader**: Rust ecosystem components that assemble a Wren MDL project into a serialized capability catalog and prepared context document for agent runtimes [core/wren-context-loader/src/project.rs:1-13](), [core/wren-context-loader/tests/declared_defaults_catalog.rs:1-12]().
*   **pi runtime**: Lightweight execution container for agent instructions and toolsets.

### Governed Stdio & MCP
*   **Governed Stdio**: Standard input/output contract (`governed_stdio.py`, `governed_query.py`) enforcing read-only gates, SQL classification, and policy presets.
*   **MCP (Model Context Protocol)**: In-process and transport-based server (`wren serve mcp`) exposing query, schema, cube, and knowledge tools to MCP-compliant AI clients.

### GenBI & Wren Cloud
*   **GenBI**: Subsystem for compiling semantic projects into interactive dashboard applications and deploying them to hosting providers [README.md:86-91]().
*   **Wren Cloud**: Hosted synchronization and management layer bridging local Git-controlled YAML models to production collaborative environments [README.md:126-129]().

Diagram: Agent to Governed Execution Data Flow
```mermaid
graph LR
    subgraph "Agent_Environment"
        Agent["AI Agent / MCP Client"]
        Stub["Discovery Stub"]
    end

    subgraph "Wren_Runtime_Space"
        MCP["wren serve mcp"]
        Stdio["governed_stdio.py"]
        Loader["context-loader / Warble"]
        Engine["wren-core Semantic Engine"]
    end

    Agent --> Stub
    Stub --> MCP
    MCP --> Stdio
    Stdio --> Loader
    Loader --> Engine
```
Sources: [core/wren-context-loader/src/project.rs:1-13](), [README.md:44-48](), [README.md:86-101](), [README.md:126-129]()