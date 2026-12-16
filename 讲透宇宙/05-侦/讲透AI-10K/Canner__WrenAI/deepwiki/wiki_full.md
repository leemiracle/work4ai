# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [README.md](README.md)
- [core/wren/CHANGELOG.md](core/wren/CHANGELOG.md)
- [core/wren/pyproject.toml](core/wren/pyproject.toml)
- [core/wren/uv.lock](core/wren/uv.lock)
- [misc/wren-ai-architecture-dark.png](misc/wren-ai-architecture-dark.png)
- [misc/wren-ai-architecture.png](misc/wren-ai-architecture.png)
- [misc/wren-ai-banner-dark.png](misc/wren-ai-banner-dark.png)
- [misc/wren-ai-banner.png](misc/wren-ai-banner.png)

</details>



WrenAI is an open-source **generative BI (GenBI) engine** and open context layer designed to bridge the gap between AI agents and complex enterprise data [README.md:9-36](). While LLMs can read database schemas, they lack the business intuition required to generate accurate, governed SQL. WrenAI provides this missing context layer by codifying business semantics, relationships, and governance rules into a machine-readable format.

WrenAI allows agents to move beyond simply inspecting table schemas to understanding true business meaning [README.md:32-37](). It integrates seamlessly with popular agent frameworks and interfaces (such as Claude Code, Cursor, MCP clients, LangChain, and Pydantic AI), providing them with the necessary tools to perform governed SQL execution across 22+ data sources [README.md:9-37]().

### The Scaffold-Fast / Enrich-Deep Philosophy
WrenAI operates on a robust two-phase development lifecycle:
1. **Scaffold Fast**: Automatically inspect a data source, normalize types, and generate an initial semantic model using AI-driven tools or CLI subcommands [README.md:55-70]().
2. **Enrich Deep**: Incrementally layer business descriptions, calculated fields, enums, units, and organizational knowledge into reviewable YAML and Markdown files [README.md:32-37]().

Sources: [README.md:9-37](), [pyproject.toml:5-15]()

---

## System Architecture

WrenAI is structured as a multi-layered system centered around a high-performance Rust semantic engine. The architecture ensures that semantic transformations and governance rules remain consistent whether executed within a Python runtime, a command-line interface, or a web browser [README.md:32-42]().

For details on the layered architecture—including `wren-core` (Rust/DataFusion), language bindings (`wren-core-py`, `wren-core-wasm`), the `wren-context-loader` Warble adapter, SDKs, and the skills system—see [System Architecture](#1.1).

### Bridging Natural Language to Code Entities

The following diagram illustrates how a user's natural language question flows from the agent interface into specific code entities within the WrenAI stack.

**Data Flow: Natural Language to Governed SQL Execution**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User[""UserQuestion""]
    end

    subgraph "PythonSDKCLI"
        WrenEngine[""WrenEngine(wrenai/core/engine.py)""]
        Memory[""MemoryStore(wrenai/core/memory/store.py)""]
        Connector[""ConnectorABC(wrenai/core/connectors/base.py)""]
    end

    subgraph "RustCore"
        Session[""PySessionContext(wren-core-py)""]
        MDL[""Manifest(wren-core-base/src/manifest.rs)""]
        Transform[""transform_sql(wren-core/src/lib.rs)""]
    end

    User -->|Ask| Memory
    Memory -->|RecallFetch| WrenEngine
    WrenEngine -->|SubmitSQL| Session
    Session -->|ApplyMDL| MDL
    MDL -->|OptimizePlan| Transform
    Transform -->|DialectSQL| Connector
    Connector -->|Execute| DB[("TargetDatabase")]
```
Sources: [.release-please-manifest.json:1-10](), [core/wren/pyproject.toml:22-49]()

---

## Core Concepts

WrenAI relies on foundational primitives to eliminate agent hallucinations and ensure deterministic, reproducible results [README.md:98-105](). 

* **MDL (Modeling Definition Language)**: A YAML-based semantic contract defining `Models`, `Relationships`, `Views`, and `Cubes`.
* **The Context Layer Model**: A structured framework providing agents with table schemas, business definitions, enums, units, and historical query memory.
* **Correctness System**: Employs schema linking, `wren dry-plan` (SQL expansion and policy injection), `wren dry-run` (live database validation), and structured errors with hints.
* **Agent Learning Loop**: The iterative cycle of scaffolding models, enriching them with operational rules, and recalling proven NL-SQL pairs.

For a comprehensive explanation of MDL, the knowledge directory structure, correctness checks, and declared defaults, see [Core Concepts](#1.2).

### Contextual Mapping

The following diagram maps high-level context primitives directly to their underlying code structures.

**Semantic Concept to Code Entity Mapping**
```mermaid
graph LR
    subgraph "SemanticConcepts"
        Sem[""SemanticLayer""]
        Bus[""BusinessRules""]
        Beh[""BehavioralMemory""]
    end

    subgraph "CodeEntities"
        MDL_Manifest[""ManifestStruct(wren-core-base/src/manifest.rs)""]
        Rules[""KnowledgeDirectory(knowledge/rules)""]
        Lance[""LanceDB(wrenai/core/memory)""]
    end

    Sem --- MDL_Manifest
    Bus --- Rules
    Beh --- Lance
```
Sources: [core/wren/pyproject.toml:64-77](), [README.md:32-37]()

---

## Getting Started

Getting started with WrenAI involves installing the Python package, configuring project profiles, and connecting to your data warehouse [README.md:43-70]().

1. **Installation**: Install the core CLI and SDK via `pip install wrenai` [README.md:47-53]().
2. **Project Initialization & Build**: Initialize a project structure (`wren_project.yml`, `models/`, `knowledge/`) and build compilation targets [README.md:65-70]().
3. **Data Source Connection**: Connect backends (PostgreSQL, BigQuery, Snowflake, etc.) using connection profiles [README.md:104-105]().
4. **First Query Execution**: Run governed queries or leverage sample projects such as `examples/v5-jaffle` and `examples/serve-agent` [README.md:65-70]().

For detailed installation instructions, project lifecycle workflows, and walkthroughs of example projects, see [Getting Started](#1.3).

Sources: [README.md:43-80](), [core/wren/pyproject.toml:5-15]()

---

# Page: System Architecture

# System Architecture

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
- [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs](core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs)
- [core/wren-core/core/src/mdl/dialect/wren_dialect.rs](core/wren-core/core/src/mdl/dialect/wren_dialect.rs)
- [core/wren-core/core/src/mdl/mod.rs](core/wren-core/core/src/mdl/mod.rs)
- [core/wren-core/sqllogictest/test_files/model.slt](core/wren-core/sqllogictest/test_files/model.slt)
- [misc/wren-ai-architecture-dark.png](misc/wren-ai-architecture-dark.png)
- [misc/wren-ai-architecture.png](misc/wren-ai-architecture.png)
- [misc/wren-ai-banner-dark.png](misc/wren-ai-banner-dark.png)
- [misc/wren-ai-banner.png](misc/wren-ai-banner.png)

</details>



## Purpose and Scope

This document describes the layered architecture of WrenAI, an open context layer for AI agents. It details the interaction between the Rust-based semantic engine (`wren-core`), base serialization types (`wren-core-base`), language bindings (`wren-core-py`, `wren-core-wasm`), the Rust context adapter (`wren-context-loader`), the `wrenai` Python CLI/SDK, agent SDKs, and the skills discovery system. This page explains the architectural layout and the end-to-end data flow from natural language questions to governed SQL execution through the Modeling Definition Language (MDL).

---

## Layered Architecture Overview

WrenAI is structured as a multi-layered system designed to provide a consistent semantic and governed interface across different runtimes (CLI, Python scripts, browser WebAssembly, and AI agents).

### 1. Semantic Engine (`wren-core` and `wren-core-base`)
The foundation of the computation stack is built on **Apache DataFusion** in Rust [core/wren-core/core/src/mdl/mod.rs:13](). 
- **`wren-core-base`**: Defines shared foundational data structures, serialization models, and manifest schemas (`Manifest`, `DataSource`, `Column`) [core/wren-core/core/src/mdl/mod.rs:39]().
- **`wren-core`**: Implements the semantic planning pipeline, including `AnalyzedWrenMDL`, logical plan analysis, rule injection (`ModelAnalyzeRule`), dialect unparsing via `WrenDialect`, and access control provider validation [core/wren-core/core/src/mdl/mod.rs:59](), [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs:39]().

### 2. Cross-Language Bindings (`wren-core-py` and `wren-core-wasm`)
- **`wren-core-py`**: Exposes the Rust engine to Python via **PyO3** and **Maturin**, providing `PySessionContext` for transforming modeled queries and registering datasets.
- **`wren-core-wasm`**: Compiles the engine to WebAssembly, providing the `WrenEngine` JS/TS API for client-side browser execution without a persistent server backend [README.md:46-47]().

### 3. Context Loader Adapter (`wren-context-loader`)
A specialized Rust crate that translates on-disk split-file projects (`schema_version: 2` to `5` layouts consisting of `wren_project.yml`, `models/`, `cubes/`, `views/`, and `knowledge/`) into a canonical `Manifest` and projects them into Warble's `ContextLoader` capability catalogs and prepared context documents [core/wren-context-loader/src/project.rs:1]().

### 4. Python CLI and SDK (`wrenai`)
The developer-facing orchestration layer providing project initialization, schema versioning, database connectors (`ConnectorABC`), memory indexing via **LanceDB**, GenBI dash-generation, and command-line interfaces [README.md:47-68]().

### 5. Agent Framework SDKs and Skills System
- **Agent SDKs**: `wren-langchain` and `wren-pydantic` expose the compiled project as agent toolkits [README.md:44-46]().
- **Skills System**: Uses a **Discovery Stub** architecture where AI clients install a lightweight stub (`npx skills add Canner/WrenAI`) that fetches workflow instructions (`onboarding`, `generate-mdl`, `enrich-context`, `usage`, `genbi`) from the CLI on demand [README.md:58-61]().

**System Component Interaction**

```mermaid
graph TD
    subgraph "Agent_Space"
        Agent["AI Agent<br/>(Claude/Cursor)"]
        SDK["wren-langchain / wren-pydantic<br/>WrenToolkit"]
    end

    subgraph "Application_Space_Python"
        CLI["Wren CLI<br/>wrenai package"]
        Engine["WrenEngine Class<br/>wrenai.SDK"]
        Memory["Memory System<br/>LanceDB / .wren/memory/"]
    end

    subgraph "Core_Engine_Space_Rust"
        ContextLoader["wren-context-loader<br/>Warble Adapter"]
        CorePy["wren-core-py<br/>PySessionContext"]
        Core["wren-core<br/>DataFusion Semantic Engine"]
        MDL["MDL Manifest<br/>target/mdl.json"]
    end

    subgraph "Data_Space"
        Conn["ConnectorABC<br/>Postgres/DuckDB/etc."]
        DB[("Target Warehouse")]
    end

    Agent <--> SDK
    SDK <--> Engine
    CLI <--> Engine
    CLI <--> ContextLoader
    Engine <--> CorePy
    CorePy <--> Core
    Core <--> MDL
    Engine <--> Conn
    Conn <--> DB
    Engine <--> Memory
```

**Sources**:
- [core/wren-core/core/src/mdl/mod.rs:39-60]()
- [core/wren-context-loader/src/project.rs:1-13]()
- [README.md:44-68]()

---

## Data Flow: From Question to Governed SQL

The transformation from natural language to governed execution follows a structured pipeline across the natural language space and code entity space.

### Step 1: Context Retrieval and Memory Lookup
When an agent receives a user prompt, it queries the memory subsystem (`wren memory fetch` or `wren memory recall`) backed by **LanceDB** and markdown files in `knowledge/rules/` and `knowledge/sql/`. This grounds the agent in approved business definitions, enums, and worked SQL examples.

### Step 2: Semantic Planning and Logical Analysis
The agent generates modeled SQL referencing virtual tables defined in the MDL manifest. This statement is evaluated by `wren-core` via `wren-core-py` [core/wren-core/core/src/mdl/mod.rs:83]().
- **`AnalyzedWrenMDL::analyze`**: Validates the manifest, builds the table references, and constructs the dependency lineage graph [core/wren-core/core/src/mdl/mod.rs:83-94]().
- **`ModelAnalyzeRule`**: Executes a multi-pass bottom-up tree traversal (`ModelRewriter`) using `ScopeManager` to identify required columns, expand relationship joins, and rewrite table scans into `ModelPlanNode` structures [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs:39-142]().

### Step 3: Dialect Unparsing and Governed Execution
The optimized logical plan is unparsed back into a SQL string tailored to the target backend dialect using `WrenDialect`, which queries the underlying `InnerDialect` for quote styles, date extraction methods, and scalar function overrides [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:33-83](). The resulting query is executed against the target warehouse using `ConnectorABC`.

**Natural Language to Code Entity Space Bridge (Execution Flow)**

```mermaid
sequenceDiagram
    participant User as "User Question"
    participant Agent as "AI Agent (LLM)"
    participant Memory as "wrenai.memory (LanceDB)"
    participant CorePy as "wren_core_py.PySessionContext"
    participant Rule as "ModelAnalyzeRule"
    participant Dialect as "WrenDialect"
    participant DB as "ConnectorABC (Warehouse)"

    User->>Agent: "What are our total sales by customer country?"
    Agent->>Memory: recall(query="sales by customer country")
    Memory-->>Agent: Returns matched knowledge/rules/ and knowledge/sql/ snippets
    Agent->>Agent: Generates Modeled SQL
    Agent->>CorePy: transform_sql(modeled_sql)
    CorePy->>Rule: analyze(LogicalPlan)
    Note over Rule: ScopeManager & ModelRewriter<br/>Injects relationships & calculated fields
    Rule-->>CorePy: Optimized LogicalPlan
    CorePy->>Dialect: unparse(LogicalPlan)
    Dialect-->>CorePy: Dialect-Specific SQL
    CorePy-->>Agent: Returns Compiled SQL
    Agent->>DB: execute(compiled_sql)
    DB-->>User: PyArrow Table Result
```

**Sources**:
- [core/wren-core/core/src/mdl/mod.rs:83-94]()
- [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs:39-142]()
- [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:33-83]()

---

## Natural Language Space to Code Entity Mapping

To bridge natural language intent to precise programmatic entities, WrenAI maps user concepts directly to internal classes, CLI commands, and Rust modules:

| Natural Language Concept | Code Entity / Symbol | File Location | Role |
|---|---|---|---|
| Semantic Manifest | `Manifest` / `WrenMDL` | `core/wren-core/core/src/mdl/mod.rs` | Holds parsed models, columns, views, and cubes. |
| Model Analyzer | `ModelAnalyzeRule` | `core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs` | Rewrites table scans into `ModelPlanNode` structures and resolves scopes. |
| Dialect Unparser | `WrenDialect` | `core/wren-core/core/src/mdl/dialect/wren_dialect.rs` | Enforces quote styles and translates scalar functions per target database. |
| Project Loader | `read_project_dir()` | `core/wren-context-loader/src/project.rs` | Assembles split YAML files into a canonical manifest. |
| Context Memory | `wren memory` CLI / LanceDB | `docs/core/concepts/memory_system.md` | Indexes knowledge rules and past NL-SQL pairs. |

**Natural Language to Code Entity Structural Bridge**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Question["User Prompt / Business Question"]
        NL_Rules["Tribal Knowledge / Docs"]
        NL_Schema["Database Schema"]
    end

    subgraph "Code_Entity_Space"
        ProjectLoader["wren_context_loader::read_project_dir()<br/>project.rs"]
        ManifestStruct["wren_core_base::mdl::Manifest<br/>wren-core"]
        Analyzer["wren_core::ModelAnalyzeRule<br/>model_anlayze.rs"]
        DialectUnparser["wren_core::WrenDialect<br/>wren_dialect.rs"]
        Connector["wrenai.connectors.ConnectorABC"]
    end

    NL_Question --> AgentBridge["AI Agent Client"]
    NL_Rules --> ProjectLoader
    NL_Schema --> ProjectLoader
    ProjectLoader --> ManifestStruct
    ManifestStruct --> Analyzer
    Analyzer --> DialectUnparser
    DialectUnparser --> Connector
```

**Sources**:
- [core/wren-core/core/src/mdl/mod.rs:39-60]()
- [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs:39-60]()
- [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:33-55]()
- [core/wren-context-loader/src/project.rs:1-13]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/src/wren/declared_default_check.py](core/wren/src/wren/declared_default_check.py)
- [core/wren/src/wren/declared_defaults.py](core/wren/src/wren/declared_defaults.py)
- [core/wren/tests/unit/test_declared_default_check.py](core/wren/tests/unit/test_declared_default_check.py)
- [docs/core/guides/model.md](docs/core/guides/model.md)
- [docs/core/reference/mdl.md](docs/core/reference/mdl.md)

</details>



This page explains the core architectural pillars of WrenAI: the five-tier context layer model, the Modeling Definition Language (MDL), the `knowledge/` directory structure, the correctness and declared defaults validation system, and the agent learning loop.

## The Five Layers of Context

WrenAI structures business knowledge into five distinct layers [docs/core/concepts/what_is_context.md:3-9](). This multi-tier model bridges raw warehouse data and agent reasoning:

| Layer | Purpose | Status |
| :--- | :--- | :--- |
| **Structural** | Tables, columns, types, keys, and physical relationships. | Ships today |
| **Semantic** | Business-facing models, reusable calculations, canonical tables, and enum definitions. | Ships today |
| **Business** | Company-specific definitions (e.g., active customer, revenue, churn) and internal naming. | Ships today |
| **Operational** | Approved join paths, sanctioned queries, and governance constraints. | In development |
| **Behavioral** | Memory of past queries, successful SQL, user feedback, and semantic examples. | In development |

**Sources:**
- [docs/core/concepts/what_is_context.md:27-38]()
- [docs/core/introduction.mdx:42-51]()

---

## MDL (Modeling Definition Language) and Manifest

MDL is the core semantic contract in WrenAI [docs/core/concepts/what_is_mdl:3-7](). It abstracts physical database structures into a unified graph of Models, Views, Relationships, and Cubes. 

The compiled output of an MDL project is a JSON manifest (`target/mdl.json`), which is consumed by the Rust execution engine (`wren-core`) [docs/core/concepts/what_is_mdl:33-35](). The underlying Rust and Python data structures are defined using custom macros in `core/wren-core-base/src/mdl/manifest.rs` and `core/wren-core-base/manifest-macro/src/lib.rs`.

### MDL Entity Space to Code Space Mapping

```mermaid
classDiagram
    class Manifest["Manifest (manifest.rs)"] {
        +u32 layout_version
        +String catalog
        +String schema
        +Vec~Model~ models
        +Vec~Relationship~ relationships
        +Vec~View~ views
        +Vec~Cube~ cubes
        +Option~DataSource~ data_source
    }
    class Model["Model (manifest.rs)"] {
        +String name
        +Option~String~ table_reference
        +Option~String~ ref_sql
        +Vec~Column~ columns
        +Option~PrimaryKey~ primary_key
        +Vec~RowLevelAccessControl~ row_level_access_controls
    }
    class Column["Column (manifest.rs)"] {
        +String name
        +String type
        +bool is_calculated
        +Option~String~ expression
        +Option~String~ relationship
        +Option~ColumnLevelAccessControl~ column_level_access_control
    }
    class Relationship["Relationship (manifest.rs)"] {
        +String name
        +Vec~String~ models
        +JoinType join_type
        +String condition
    }
    Manifest "1" *-- "many" Model
    Manifest "1" *-- "many" Relationship
    Model "1" *-- "many" Column
```

**Sources:**
- [docs/core/concepts/what_is_mdl.md:33-46]()
- [docs/core/reference/mdl.md:43-52]()
- [core/wren/README.md:46-71]()

---

## The `knowledge/` Directory

Beginning with layout version 5 (`schema_version: 5`), WrenAI organizes non-structural business context into a dedicated `knowledge/` directory within the project root [docs/core/reference/mdl.md:34-38](). 

```text
knowledge/
├── rules/                  # Business rules and deterministic defaults
├── glossary/               # Canonical business definitions and terminology
├── metrics/                # Standardized metric definitions
├── caveats/                # Known data quirks and edge cases
├── sql/                    # Verified Natural Language to SQL (NL-SQL) pairs
└── knowledge.yml           # Knowledge-axis schema configuration
```

- **`knowledge/rules/`**: Markdown files containing markdown frontmatter that declare strict execution rules and default filters (superseding legacy `instructions.md`) [docs/core/reference/mdl.md:35-39]().
- **`knowledge/sql/`**: Markdown-formatted paired examples of natural language questions and verified SQL queries, acting as the primary source of truth for the memory system [docs/core/reference/mdl.md:37-40]().

**Sources:**
- [docs/core/reference/mdl.md:13-49]()
- [docs/core/guides/model.md:11-15]()

---

## Correctness System and Declared Defaults

WrenAI enforces query correctness and security through a multi-stage validation pipeline before executing queries against physical data sources [docs/core/concepts/correctness.md:7-9]().

1. **Schema Linking**: The agent fetches only the relevant subset of models, columns, and relationships from memory (`wren memory fetch`), preventing token exhaustion and prompt confusion [docs/core/concepts/correctness.md:43-50]().
2. **Dry-Plan**: `wren dry-plan` translates modeled SQL into the target dialect, resolves relationship paths, and applies policy filters [docs/core/concepts/correctness.md:53-58]().
3. **Dry-Run**: `wren dry-run` validates the statement syntax and database-level permissions against the live database without returning full result sets [docs/core/reference/cli.md:32-34]().
4. **Structured Errors**: The engine returns explicit, structured error objects enabling agent self-correction [docs/core/concepts/correctness.md:60-61]().

### Declared Defaults Checking

Rules defined in `knowledge/rules/*.md` can carry deterministic constraints (such as `exclude_rows`, `require_rate_join`, or `sale_statuses`) parsed by `core/wren/src/wren/declared_defaults.py` [core/wren/src/wren/declared_defaults.py:1-30](). These declarations are verified against parsed queries using AST inspection via `core/wren/src/wren/declared_default_check.py` (`DefaultsChecker` and `_Statement`) without requiring live execution [core/wren/src/wren/declared_default_check.py:1-25]().

### Correctness and Validation Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Engine as "wren-core (Rust/DataFusion)"
    participant Checker as "DefaultsChecker (declared_default_check.py)"
    participant Connector as "ConnectorABC"
    participant DB as "Physical Database"

    Agent->>Engine: "wren dry-plan --sql 'SELECT ...'"
    Note over Engine: Translate MDL & Inject Policies
    Engine-->>Agent: Dialect-Specific SQL
    Agent->>Checker: check(parse_one(sql))
    Note over Checker: Inspects AST & Validates Rules
    Checker-->>Agent: Pass / Violation List
    Agent->>Connector: "wren dry-run --sql '...'"
    Connector->>DB: EXPLAIN / LIMIT 0
    DB-->>Connector: OK
    Connector-->>Agent: Validation Success
```

**Sources:**
- [docs/core/concepts/correctness.md:13-61]()
- [core/wren/src/wren/declared_defaults.py:1-40]()
- [core/wren/src/wren/declared_default_check.py:1-30]()
- [core/wren/tests/unit/test_declared_default_check.py:1-40]()

---

## Agent Learning Loop & Memory Subsystem

The agent learning loop operates on a two-part philosophy: **Scaffold Fast** and **Enrich Deep** [docs/core/concepts/agent_learning.md:15-16]().

### 1. Scaffold
The `generate-mdl` skill automatically introspects database schemas, normalizes types, infers relationships, and generates initial YAML definitions under `models/` [docs/core/guides/model.md:32-41]().

### 2. Enrich
The `enrich-context` workflow uses conversational "grill mode" or automated documentation ingestion (`raw/` directory parsing) to resolve business ambiguities and populate `knowledge/` [docs/core/guides/model.md:43-52]().

### 3. Recall and Store
During daily usage, the LanceDB-backed memory subsystem (`.wren/memory/`) indexes business rules and NL-SQL pairs. Successful queries are stored via `wren memory store` into `knowledge/sql/` to improve future agent accuracy [docs/core/reference/mdl.md:37-45]().

### Memory System Architecture

```mermaid
graph TD
    subgraph "Durable Knowledge (Git-friendly)"
        MDL["MDL Source (models/*.yml)"]
        RULES["Business Rules (knowledge/rules/*.md)"]
        PAIRS["NL-SQL Pairs (knowledge/sql/*.md)"]
    end

    subgraph "Memory Backend (LanceDB/Grep)"
        Indexer["wren memory index"]
        Storage["Vector/Text Index<br/>(.wren/memory/)"]
    end

    subgraph "Agent Skills"
        Fetch["wren memory fetch<br/>(schema_indexer.py)"]
        Recall["wren memory recall<br/>(recall.py)"]
        Store["wren memory store<br/>(store.py)"]
    end

    MDL --> Indexer
    RULES --> Indexer
    PAIRS --> Indexer
    Indexer --> Storage
    Storage --> Fetch
    Storage --> Recall
    Store --> PAIRS
    PAIRS -.-> Indexer
```

**Sources:**
- [docs/core/concepts/agent_learning.md:15-39]()
- [docs/core/concepts/memory_system.md:24-38]()
- [docs/core/guides/model.md:32-70]()
- [docs/core/reference/mdl.md:37-45]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/docs/cli.md](core/wren/docs/cli.md)
- [core/wren/src/wren/_json_values.py](core/wren/src/wren/_json_values.py)
- [core/wren/src/wren/cli.py](core/wren/src/wren/cli.py)
- [core/wren/src/wren/cloud.py](core/wren/src/wren/cloud.py)
- [core/wren/src/wren/cloud_cli.py](core/wren/src/wren/cloud_cli.py)
- [core/wren/src/wren/profile_cli.py](core/wren/src/wren/profile_cli.py)
- [core/wren/src/wren/serve_cli.py](core/wren/src/wren/serve_cli.py)
- [core/wren/tests/unit/test_cli_output.py](core/wren/tests/unit/test_cli_output.py)
- [core/wren/tests/unit/test_cloud.py](core/wren/tests/unit/test_cloud.py)
- [core/wren/tests/unit/test_cloud_cli.py](core/wren/tests/unit/test_cloud_cli.py)
- [core/wren/tests/unit/test_json_values.py](core/wren/tests/unit/test_json_values.py)
- [core/wren/tests/unit/test_profile_cli_flags.py](core/wren/tests/unit/test_profile_cli_flags.py)
- [docs/core/guides/connect.md](docs/core/guides/connect.md)
- [docs/core/reference/cli.md](docs/core/reference/cli.md)

</details>



## Purpose and Scope
This page covers the end-to-end setup and initialization workflow for WrenAI. It details package installation via `pip`, profile-based data source configuration, project layout scaffolding, manifest building, query execution, and the structure of official example projects (`examples/v5-jaffle` and `examples/serve-agent`).

Sources: [core/wren/README.md:1-30](), [core/wren/src/wren/cli.py:1-45]()

---

## Installation (`pip install wrenai`)

The `wrenai` package is distributed through PyPI and provides the core CLI, semantic engine Python bindings (`wren-core-py`), profile managers, and data source connectors.

### Python Package Extras
To install WrenAI with specific capabilities, use pip extras:

```bash
# Basic installation (includes core CLI and DuckDB connector)
pip install wrenai

# Recommended setup (includes semantic memory via LanceDB and UI extras)
pip install "wrenai[memory,main]"

# Installation with a specific connector (e.g., PostgreSQL)
pip install "wrenai[postgres,memory,main]"
```

**Available Extras:**
*   **Database Connectors:** `postgres`, `mysql`, `bigquery`, `snowflake`, `clickhouse`, `trino`, `mssql`, `databricks`, `redshift`, `athena`, `oracle`, `spark`. [docs/core/get_started/quickstart.md:100-101]()
*   **`memory`**: Enables the LanceDB-backed semantic memory subsystem for NL-SQL recall and vector-based schema indexing (`wren memory index`). [docs/core/reference/cli.md:131-144]()
*   **`main`**: Bundles interactive CLI prompts and browser helpers. [docs/core/get_started/quickstart.md:102-102]()
*   **`ui`**: Launches the local Starlette/Uvicorn server for browser-based profile configuration (`wren profile add --ui`). [core/wren/src/wren/profile_cli.py:94-125]()

### AI Agent Skills Discovery Stub
To allow AI coding assistants (such as Claude Code) to invoke Wren CLI commands, install the skills discovery stub:

```bash
npx skills add Canner/WrenAI
# Or via automated installation script
curl -fsSL https://raw.githubusercontent.com/Canner/WrenAI/main/skills/install.sh | bash
```

Sources: [core/wren/README.md:14-30](), [core/wren/src/wren/profile_cli.py:94-125](), [docs/core/reference/skills.md:44-53]()

Sources: [core/wren/README.md:14-30](), [core/wren/src/wren/profile_cli.py:94-125]()

---

## Connecting a Data Source via Profiles

WrenAI manages database credentials through connection profiles stored locally in `~/.wren/profiles.yml`. 

### Profile Management Commands
Profiles can be created and activated using the `wren profile` sub-app [core/wren/src/wren/profile_cli.py:11-14]:

| Mode | Command | Implementation Role |
| :--- | :--- | :--- |
| **Browser UI** | `wren profile add <name> --ui` | Invokes `wren.profile_web.start()` to serve a Starlette configuration form. [core/wren/src/wren/profile_cli.py:94-125]() |
| **Interactive** | `wren profile add <name> --interactive` | Prompts for dialect-specific parameters via `_interactive_add()`. [core/wren/src/wren/profile_cli.py:152-153]() |
| **File Import** | `wren profile add <name> --from-file <path>` | Parses a JSON/YAML envelope and flattens properties via `_flatten_connection_envelope()`. [core/wren/src/wren/profile_cli.py:128-151]() |
| **dbt Import** | `wren profile import dbt` | Reads target configurations directly from a local dbt project `profiles.yml`. [core/wren/src/wren/profile_cli.py:173-192]() |

Profiles support `${VAR}` environment variable expansion for secure secret management at runtime.

Title: "Profile Resolution and Connector Data Flow"
```mermaid
graph TD
    UserCmd["wren profile add"] --> ProfilesFile["~/.wren/profiles.yml"]
    ProfilesFile --> LoadRaw["wren.profile.load_raw()"]
    LoadRaw --> ExpandEnv["expand_profile_secrets()"]
    ExpandEnv --> EnvVars["os.environ / .env"]
    ExpandEnv --> ResolvedDict["Resolved Profile Dict"]
    ResolvedDict --> ConnectorFactory["ConnectorFactory.get_connector()"]
    ConnectorFactory --> DataSource["ConnectorABC Instance"]
```
Sources: [core/wren/src/wren/profile_cli.py:11-192](), [core/wren/README.md:184-187]()

Sources: [core/wren/src/wren/profile_cli.py:11-192](), [core/wren/README.md:184-187]()

---

## Project Initialization and Build

A Wren project organizes semantic modeling definitions into a structured directory layout that compiles into an engine-readable manifest.

### Scaffolding and Structure
Run `wren context init` to generate the project template:
*   `wren_project.yml`: Global project configurations, data source bindings, and catalog scopes.
*   `models/`: Logical entity definitions containing `metadata.yml` per table.
*   `views/`: Reusable SQL-based virtual tables.
*   `cubes/`: Multi-dimensional aggregate cube definitions.
*   `knowledge/`: Contains `instructions.md` and NL-SQL training examples for LLM memory retrieval.
*   `target/mdl.json`: The compiled camelCase JSON manifest consumed by `wren-core`.

### Compilation Workflow
The `wren context build` command executes the `wren.context` compilation engine, transforming declarative YAML models into the unified `target/mdl.json` manifest.

Title: "YAML to Semantic Manifest Compilation Pipeline"
```mermaid
graph LR
    subgraph "Natural Language / User Space"
    YAMLFiles["YAML Files (models/, views/, cubes/)"]
    ProjConfig["wren_project.yml"]
    end

    subgraph "Code Entity Space"
    InitCmd["wren context init"] --> BuildCmd["wren context build"]
    BuildCmd --> Compiler["wren.context compilation engine"]
    end

    subgraph "Semantic Engine Space"
    MDLManifest["target/mdl.json"]
    end

    YAMLFiles --> Compiler
    ProjConfig --> Compiler
    Compiler --> MDLManifest
```
Sources: [core/wren/README.md:37-95](), [core/wren/src/wren/cli.py:24-44]()

Sources: [core/wren/README.md:37-95](), [core/wren/src/wren/cli.py:24-44]()

---

## Running Your First Query

Query execution bridges user requests to governed database queries through the semantic layer.

### Query Pipeline Execution
When executing `wren query --sql '...'`, the CLI orchestrates validation, semantic transformation, and execution [core/wren/src/wren/cli.py:1-45]:
1.  **Manifest Discovery**: `_require_mdl()` resolves `target/mdl.json` or explicit `--mdl` flags [core/wren/src/wren/cli.py:24-44].
2.  **Context Resolution**: `_load_conn()` reads connection parameters from `--connection-file` or `~/.wren/connection_info.json` [core/wren/src/wren/cli.py:79-129].
3.  **SQL Translation**: `wren-core-py` executes `transform_sql()` to translate logical MDL queries into native database dialects.
4.  **Database Execution**: The active `ConnectorABC` instance queries the live data source and formats output (`table`, `csv`, or JSON lines via `normalize_value()`) [core/wren/src/wren/_json_values.py:37-61].

Title: "Query Orchestration and Execution Pipeline"
```mermaid
graph TD
    CLI["wren query --sql"] --> LoadMDL["_require_mdl() / target/mdl.json"]
    CLI --> LoadConn["_load_conn() / profiles.yml"]
    LoadMDL --> Transform["wren-core-py: transform_sql()"]
    LoadConn --> Connector["ConnectorABC.query()"]
    Transform --> Connector
    Connector --> Database[(Target Database)]
    Database --> Output["_json_values.normalize_value()"]
```
Sources: [core/wren/src/wren/cli.py:1-129](), [core/wren/src/wren/_json_values.py:37-61](), [docs/core/reference/cli.md:1-55]()

Sources: [core/wren/src/wren/cli.py:1-129](), [core/wren/src/wren/_json_values.py:37-61](), [docs/core/reference/cli.md:1-55]()

---

## Example Projects

WrenAI provides production-grade sample projects in the repository's `examples/` directory to demonstrate semantic configurations and governed agent deployment.

### 1. `examples/v5-jaffle`
The Jaffle Shop example demonstrates a complete schema version 5 (`schema_version: 5`) semantic project layout. It includes relational definitions for customers, orders, and items, showcasing:
*   Multi-model relationships defined in `relationships.yml`.
*   Pre-built aggregate metrics and dimensions.
*   Schema migration fixtures validating forward compatibility across layout upgrades (`wren context upgrade`).

### 2. `examples/serve-agent`
The serve-agent example demonstrates how to expose a compiled Wren project to AI agent runtimes via the in-process Model Context Protocol (MCP) server (`wren serve mcp`) or governed runtime contracts (`wren serve agent`) [core/wren/src/wren/serve_cli.py:121-203]. It configures:
*   Trusted deployment configurations (`service.yml`) with Cedar access control policies.
*   Project fingerprinting and context snapshotting for downstream agent planners.
*   Read-only gating and `sql_classify` enforcement for safe automated query execution.

Sources: [core/wren/src/wren/serve_cli.py:121-203](), [docs/core/reference/cli.md:148-161]()

Sources: [core/wren/src/wren/serve_cli.py:121-203](), [docs/core/reference/cli.md:148-161]()

---

# Page: Wren Semantic Engine (wren-core)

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

# Page: MDL Manifest Schema

# MDL Manifest Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren-core-base/CHANGELOG.md](core/wren-core-base/CHANGELOG.md)
- [core/wren-core-base/Cargo.toml](core/wren-core-base/Cargo.toml)
- [core/wren-core-base/manifest-macro/CHANGELOG.md](core/wren-core-base/manifest-macro/CHANGELOG.md)
- [core/wren-core-base/manifest-macro/Cargo.toml](core/wren-core-base/manifest-macro/Cargo.toml)
- [core/wren-core-base/manifest-macro/src/lib.rs](core/wren-core-base/manifest-macro/src/lib.rs)
- [core/wren-core-base/src/mdl/manifest.rs](core/wren-core-base/src/mdl/manifest.rs)
- [core/wren-core-wasm/Cargo.lock](core/wren-core-wasm/Cargo.lock)
- [core/wren-core/CHANGELOG.md](core/wren-core/CHANGELOG.md)
- [core/wren-core/core/src/mdl/dialect/inner_dialect.rs](core/wren-core/core/src/mdl/dialect/inner_dialect.rs)
- [core/wren-mdl/mdl.schema.json](core/wren-mdl/mdl.schema.json)
- [core/wren/justfile](core/wren/justfile)
- [core/wren/src/wren/connector/factory.py](core/wren/src/wren/connector/factory.py)
- [core/wren/src/wren/connector/mysql.py](core/wren/src/wren/connector/mysql.py)
- [docs/core/reference/mdl.md](docs/core/reference/mdl.md)

</details>



## Purpose and Scope

The Modeling Definition Language (MDL) Manifest is the core data structure of the Wren Semantic Engine (`wren-core` and `wren-core-base`). It acts as a unified semantic abstraction layer that converts physical data sources and queries into governed, business-oriented entities. The manifest defines **Models** (logical tables), **Relationships** (join paths), **Views** (reusable statements), **Cubes** (multidimensional metrics), and **DataSources** (dialect bindings).

This document details the Rust implementation in `wren-core-base`, the procedural macro generation (`manifest-macro`), PyO3 Python bindings, layout versioning, and the JSON schema specification (`mdl.schema.json`).

Sources:
- [core/wren-core-base/Cargo.toml:1-27]()
- [docs/core/reference/mdl.md:1-10]()

---

## Manifest Structures and Procedural Macros (`manifest-macro`)

The root container is the `Manifest` struct, which aggregates collections of models, relationships, views, cubes, and data source configurations. To support both pure Rust consumers and Python bindings via PyO3, the manifest structs are generated dynamically using procedural macros defined in `wren-core-base/manifest-macro/src/lib.rs` [core/wren-core-base/src/mdl/manifest.rs:24-94]().

### Core Entity Specifications

| Component | Purpose | Key Attributes |
|---|---|---|
| **Manifest** | Root schema container holding layout version, catalog, schema, models, relationships, views, and cubes. | `layout_version`, `catalog`, `schema`, `models`, `relationships`, `views`, `cubes`, `data_source` |
| **Model** | Maps a logical entity to a physical table or a custom SQL query (`ref_sql`). | `name`, `ref_sql`, `table_reference`, `columns`, `primary_key`, `cached`, `dialect`, `row_level_access_controls` |
| **Column** | Declares fields within a model, including calculations and access controls. | `name`, `type`, `relationship`, `is_calculated`, `not_null`, `expression`, `column_level_access_control` |
| **Relationship** | Defines directed or undirected join pathways between two models. | `name`, `models`, `join_type`, `condition` |
| **View** | Encapsulates a parameterized or static SQL statement as a virtual table. | `name`, `statement`, `dialect` |
| **Cube** | Specifies multidimensional models for aggregated analytical querying. | `name`, `base_object`, `measures`, `dimensions`, `time_dimensions` |
| **DataSource** | Enum specifying the upstream database backend and dialect. | `Postgres`, `BigQuery`, `Snowflake`, `DuckDB`, `MySQL`, `Clickhouse`, etc. |

**Mermaid: Code Entity Space - Manifest Composition**

```mermaid
classDiagram
    class Manifest {
        +u32 layout_version
        +String catalog
        +String schema
        +Vec~Arc~Model~~ models
        +Vec~Arc~Relationship~~ relationships
        +Vec~Arc~View~~ views
        +Vec~Arc~Cube~~ cubes
        +Option~DataSource~ data_source
    }
    class Model {
        +String name
        +Option~String~ ref_sql
        +Option~String~ table_reference
        +Vec~Arc~Column~~ columns
        +Option~PrimaryKey~ primary_key
        +bool cached
        +Option~DataSource~ dialect
        +Vec~Arc~RowLevelAccessControl~~ row_level_access_controls
    }
    class Column {
        +String name
        +String r#type
        +Option~String~ relationship
        +bool is_calculated
        +bool not_null
        +Option~String~ expression
    }
    class Relationship {
        +String name
        +Vec~String~ models
        +JoinType join_type
        +String condition
    }
    class Cube {
        +String name
        +String base_object
        +Vec~Arc~Measure~~ measures
        +Vec~Arc~CubeDimension~~ dimensions
        +Vec~Arc~TimeDimension~~ time_dimensions
    }
    
    Manifest "1" *-- "*" Model : contains
    Manifest "1" *-- "*" Relationship : contains
    Manifest "1" *-- "*" View : contains
    Manifest "1" *-- "*" Cube : contains
    Model "1" *-- "*" Column : contains
```

Sources:
- [core/wren-core-base/manifest-macro/src/lib.rs:25-128]()
- [core/wren-core-base/manifest-macro/src/lib.rs:133-170]()
- [core/wren-core-base/src/mdl/manifest.rs:24-94]()

---

## Builder API

To facilitate programmatic generation, testing, and runtime modification of manifests, `wren-core-base` exposes fluent builder classes such as `ManifestBuilder`, `ModelBuilder`, `ColumnBuilder`, and `RelationshipBuilder` [core/wren-core-base/src/mdl/builder.rs:33-102]().

### Primary Key Management
The `PrimaryKey` enum supports both legacy single string identifiers (`PrimaryKey::Single`) and composite primary keys (`PrimaryKey::Composite`) [core/wren-core-base/src/mdl/manifest.rs:102-107](). The `ModelBuilder` accepts these variations via explicit helper methods [core/wren-core-base/src/mdl/builder.rs:151-171]().

### Example Programmatic Construction
```rust
let manifest = ManifestBuilder::new()
    .catalog("wren")
    .schema("public")
    .model(
        ModelBuilder::new("orders")
            .table_reference("main.orders")
            .column(ColumnBuilder::new("order_id", "INTEGER").build())
            .primary_key("order_id")
            .build()
    )
    .build();
```

Sources:
- [core/wren-core-base/src/mdl/builder.rs:33-102]()
- [core/wren-core-base/src/mdl/builder.rs:151-171]()
- [core/wren-core-base/src/mdl/manifest.rs:102-107]()

---

## Layout Versioning and Migration Pipeline

The MDL project layout versioning mechanism guarantees backward compatibility for manifest files across engine upgrades. The maximum supported layout version is defined as a constant [core/wren-core-base/src/mdl/manifest.rs:119]().

### Migration and Validation Flow
When loading a manifest, `validate_layout_version()` checks the incoming version against `MAX_SUPPORTED_LAYOUT_VERSION`. If the version exceeds supported bounds, a `LayoutVersionError` is returned [core/wren-core-base/src/mdl/manifest.rs:121-132]().

**Mermaid: Natural Language Space to Code Entity Space - Layout Migration**

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserReq[""Upgrade project schema version to v4""]
    end

    subgraph "Code Entity Space"
        ManifestStruct["Manifest"]
        CheckVersion["validate_layout_version()"]
        ErrorStruct["LayoutVersionError"]
        MaxConst["MAX_SUPPORTED_LAYOUT_VERSION"]
    end

    UserReq --> ManifestStruct
    ManifestStruct --> CheckVersion
    CheckVersion -->|Exceeds Limit| ErrorStruct
    MaxConst --> CheckVersion
```

Sources:
- [core/wren-core-base/src/mdl/manifest.rs:119-150]()

---

## JSON Schema Specification (`mdl.schema.json`)

The `mdl.schema.json` file located at `core/wren-mdl/mdl.schema.json` defines the official JSON Schema for validation of compiled manifests (`target/mdl.json`) and YAML metadata files. 

- **CamelCase Wire Format:** Compiled JSON attributes use `camelCase` naming conventions, whereas source YAML manifests use `snake_case`.
- **Validation Engine:** IDEs and CLI validation tools reference `mdl.schema.json` to verify structure conformity before compilation via the `wren context build` pipeline.

Sources:
- [docs/core/reference/mdl.md:43-52]()

---

## Access Control Structures (RLAC and CLAC)

The manifest schema embeds specialized security structures to enforce row-level and column-level security policies directly within the semantic layer:

- **Row-Level Access Control (RLAC):** Models carry a vector of `RowLevelAccessControl` definitions containing conditional SQL filter expressions and required session context properties [core/wren-core-base/manifest-macro/src/lib.rs:266-281]().
- **Column-Level Access Control (CLAC):** Columns support granular operator masking (`ColumnLevelAccessControl`) to obscure sensitive field content based on evaluation rules [core/wren-core-base/manifest-macro/src/lib.rs:290-305]().

Sources:
- [core/wren-core-base/manifest-macro/src/lib.rs:266-305]()
- [core/wren-core-base/src/mdl/builder.rs:185-198]()

---

# Page: SQL Transformation Pipeline

# SQL Transformation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs](core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs)
- [core/wren-core/core/src/logical_plan/optimize/simplify_timestamp.rs](core/wren-core/core/src/logical_plan/optimize/simplify_timestamp.rs)
- [core/wren-core/core/src/logical_plan/optimize/type_coercion.rs](core/wren-core/core/src/logical_plan/optimize/type_coercion.rs)
- [core/wren-core/core/src/mdl/dialect/wren_dialect.rs](core/wren-core/core/src/mdl/dialect/wren_dialect.rs)
- [core/wren-core/core/src/mdl/mod.rs](core/wren-core/core/src/mdl/mod.rs)
- [core/wren-core/sqllogictest/test_files/model.slt](core/wren-core/sqllogictest/test_files/model.slt)

</details>



The SQL transformation pipeline is the core of the Wren Semantic Engine, responsible for converting standard SQL queries into governed, semantic-aware SQL that adheres to the rules defined in the Modeling Definition Language (MDL). It leverages Apache DataFusion's query engine to perform logical plan manipulation through a series of custom analyzer and optimizer rules.

## Pipeline Overview

The pipeline operates by intercepting a SQL query, converting it into a DataFusion logical plan, and then applying Wren-specific transformations. These transformations expand models, resolve relationship joins, inject access control filters, and handle calculated fields.

### Data Flow and Components

The transformation process is orchestrated by `apply_wren_on_ctx`, which prepares a `SessionContext` with the necessary rules and state.

Title: SQL Transformation Data Flow
```mermaid
graph TD
    subgraph "Context Preparation"
        A["SQL Query"] --> B["SessionContext"]
        C["AnalyzedWrenMDL"] --> B
        D["SessionProperties"] --> B
    end

    subgraph "Transformation Pipeline (Analyzer Rules)"
        B --> E["ExpandWrenViewRule"]
        E --> F["ModelAnalyzeRule"]
        F --> G["ModelGenerationRule"]
    end

    subgraph "Optimization & Execution"
        G --> H["TimestampSimplify"]
        H --> I["TypeCoercion"]
        I --> J{Execution Mode}
        J -- "LocalRuntime" --> K["DataFusion Execution"]
        J -- "Unparse" --> L["SQL Unparser (WrenDialect)"]
    end
```

Sources: [core/wren-core/core/src/mdl/context.rs:81-154](), [core/wren-core/core/src/mdl/mod.rs:55-58]()

---

## Core Data Structures

### AnalyzedWrenMDL
`AnalyzedWrenMDL` is the primary container for the semantic state during transformation. It wraps the raw `WrenMDL` and adds a `lineage::Lineage` graph used for tracking column dependencies and required joins.
- **Definition:** [core/wren-core/core/src/mdl/mod.rs:59-62]()
- **Analysis:** It is created via `AnalyzedWrenMDL::analyze`, which infers remote table schemas and validates cube definitions. [core/wren-core/core/src/mdl/mod.rs:83-94]()
- **URL-based Analysis:** For file-backed data sources, `analyze_with_url_tables` allows creating a context without a full listing operation by parsing `tableReference` as a URL and using `ListingTable` directly. [core/wren-core/core/src/mdl/mod.rs:132-172]()

### WrenMDL
The `WrenMDL` holds the `Manifest` (models, relationships, views) and registration maps for underlying data tables.
- **Definition:** [core/wren-core/core/src/mdl/mod.rs:55-78]()

Sources: [core/wren-core/core/src/mdl/mod.rs:59-172]()

---

## Context Preparation (`create_wren_ctx` and `apply_wren_on_ctx`)

Before transformation begins, context helper functions configure the DataFusion environment:
1.  **Session Properties:** Extracts properties like `x-wren-timezone` and applies them to the session configuration. [core/wren-core/core/src/mdl/context.rs:87-112]()
2.  **Catalog/Schema:** Sets the default catalog and schema based on the MDL manifest. [core/wren-core/core/src/mdl/context.rs:102-106]()
3.  **Type Planning:** Injects a `WrenTypePlanner` to handle custom data type mappings. [core/wren-core/core/src/mdl/context.rs:114-125]()
4.  **Rule Injection:** Injects analyzer and optimizer rules based on the selected `Mode`. [core/wren-core/core/src/mdl/context.rs:143-154]()

Sources: [core/wren-core/core/src/mdl/context.rs:81-154]()

---

## Transformation Rules

The pipeline uses three primary `AnalyzerRule` implementations to transform the logical plan.

### 1. ExpandWrenViewRule
Expands Wren `Views` into their underlying SQL definitions. This must be the first rule to run to ensure subsequent rules can analyze the models referenced within the view.
- **Implementation:** [core/wren-core/core/src/logical_plan/analyze/expand_view.rs]()
- **Registration:** [core/wren-core/core/src/mdl/context.rs:7-7]()

### 2. ModelAnalyzeRule
Analyzes the query to identify which MDL `Models` are being accessed and which columns are required.
- **Three-Pass Process:** 
    1. **Analyze Scope:** Bottom-up traversal using `ScopeManager` to collect required columns for models and tables. [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs:44-44]()
    2. **Analyze Model:** Bottom-up traversal to replace `TableScan` with `ModelPlanNode`. [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs:45-45]()
    3. **Schema Refresh:** Top-down traversal to remove catalog/schema prefixes and refresh schema. [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs:46-46]()
- **Cycle Detection:** Uses `ModelStack` (a `RefCell<HashSet<String>>`) to detect recursive RLAC condition cycles during recursive subquery analysis. [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs:66-79]()

### 3. ModelGenerationRule
Responsible for expanding `ModelPlanNode` into a concrete logical plan.
- **Source Generation:** Uses the `RelationChain` to generate necessary `JOIN` operations for relationship fields. [core/wren-core/core/src/logical_plan/analyze/model_generation.rs:59-66]()
- **Access Control Injection:** 
    - **RLAC:** Injects Row-Level Access Control filters parsed during `ModelAnalyzeRule` into the plan. [core/wren-core/core/src/logical_plan/analyze/model_generation.rs:88-100]()
    - **CLAC:** Validates column access using `validate_clac_rule` during the `ModelPlanNode` construction phase. [core/wren-core/core/src/logical_plan/analyze/plan.rs:166-172]()
- **RefSql Handling:** For models defined via `refSql`, it generates a `SqlReferencePlanNode` wrapped in a subquery alias. [core/wren-core/core/src/logical_plan/analyze/model_generation.rs:148-154]()

Sources: [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs:39-160](), [core/wren-core/core/src/logical_plan/analyze/model_generation.rs:49-160](), [core/wren-core/core/src/logical_plan/analyze/plan.rs:70-98]()

---

## Execution Modes

Wren supports different execution strategies via the `Mode` enum.

| Mode | Description | Rules Applied |
| :--- | :--- | :--- |
| `LocalRuntime` | Executes the query directly within Wren using DataFusion's execution engine. | `ExpandWrenViewRule`, `ModelAnalyzeRule`, `ModelGenerationRule`. |
| `Unparse` | Generates a SQL string compatible with a target remote database. | `ExpandWrenViewRule`, `ModelAnalyzeRule`, `ModelGenerationRule` + `TimestampSimplify` + `TypeCoercion`. |
| `PermissionAnalyze` | Specialized mode used to diagnose if a query failure was due to access control violations. | Only `ExpandWrenViewRule` and `ModelAnalyzeRule` (to trigger validation). |

Sources: [core/wren-core/core/src/mdl/context.rs:81-154]()

---

## Logic Plan to Code Entity Mapping

The following diagram maps the logical concepts of the transformation pipeline to the specific Rust structs and traits used in the implementation.

Title: Logical to Code Mapping
```mermaid
graph LR
    subgraph "Logical Concepts"
        LC1["MDL Model"]
        LC2["Relationship Join"]
        LC3["Calculated Field"]
        LC4["RLAC Filter"]
        LC5["RefSql Model"]
    end

    subgraph "Code Entity Space (wren-core)"
        CE1["ModelPlanNode"]
        CE2["RelationChain"]
        CE3["CalculationPlanNode"]
        CE4["validate_clac_rule / build_filter_expression"]
        CE5["SqlReferencePlanNode"]
    end

    LC1 <--> CE1
    LC2 <--> CE2
    LC3 <--> CE3
    LC4 <--> CE4
    LC5 <--> CE5

    CE1 -- "defined in" --> F1["logical_plan/analyze/plan.rs"]
    CE2 -- "defined in" --> F2["logical_plan/analyze/mod.rs"]
    CE5 -- "defined in" --> F1
    CE4 -- "defined in" --> F3["logical_plan/analyze/access_control.rs"]
```

Sources: [core/wren-core/core/src/logical_plan/analyze/plan.rs:70-77](), [core/wren-core/core/src/logical_plan/analyze/access_control.rs:175-181](), [core/wren-core/core/src/logical_plan/analyze/model_generation.rs:148-150]()

---

## Optimization and Unparsing

After the logical plan is fully expanded by the analyzer rules, it undergoes optimization and unparsing (if in `Unparse` mode).

### TimestampSimplify
A custom `AnalyzerRule` that simplifies casting to `Timestamp` types, particularly for literal values. It evaluates expressions like `CAST('2023-01-01' AS TIMESTAMP)` into constant `ScalarValue` instances to ensure compatibility across different SQL dialects.
- **Logic:** Handled by `ExprRewriter` which simplifies `Expr::Cast` and `Expr::TryCast` when the target is `DataType::Timestamp`. [core/wren-core/core/src/logical_plan/optimize/simplify_timestamp.rs:119-156]()

### Type Coercion
`TypeCoercion` is a fork of DataFusion's type coercion rule. It is customized to leave most type coercion to the target database engine, only applying it for temporal types in binary operators, `CASE` clauses, and `BETWEEN` clauses to avoid redundant casting in generated SQL. [core/wren-core/core/src/logical_plan/optimize/type_coercion.rs:64-70]()

### SQL Unparsing
For remote execution, the `LogicalPlan` is converted back to SQL using the DataFusion `Unparser`.
- **Dialect Support:** The unparser uses `WrenDialect` to apply dialect-specific formatting and identifier quoting rules. [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:36-55]()
- **RefSql Expansion:** Models defined by raw SQL queries (using the `refSql` property) are expanded during `ModelGenerationRule` into `SqlReferencePlanNode` which provides the source SQL for unparsing. [core/wren-core/core/src/logical_plan/analyze/model_generation.rs:148-154]()

Sources: [core/wren-core/core/src/logical_plan/optimize/simplify_timestamp.rs:41-58](), [core/wren-core/core/src/logical_plan/optimize/type_coercion.rs:64-70](), [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:36-55]()

---

# Page: Logical Plan Analysis and Model Generation

# Logical Plan Analysis and Model Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren-core/core/README.md](core/wren-core/core/README.md)
- [core/wren-core/core/src/lib.rs](core/wren-core/core/src/lib.rs)
- [core/wren-core/core/src/logical_plan/analyze/access_control/mod.rs](core/wren-core/core/src/logical_plan/analyze/access_control/mod.rs)
- [core/wren-core/core/src/logical_plan/analyze/access_control/provider.rs](core/wren-core/core/src/logical_plan/analyze/access_control/provider.rs)
- [core/wren-core/core/src/logical_plan/analyze/access_control/wren_provider.rs](core/wren-core/core/src/logical_plan/analyze/access_control/wren_provider.rs)
- [core/wren-core/core/src/logical_plan/analyze/model_generation.rs](core/wren-core/core/src/logical_plan/analyze/model_generation.rs)
- [core/wren-core/core/src/logical_plan/analyze/plan.rs](core/wren-core/core/src/logical_plan/analyze/plan.rs)
- [core/wren-core/core/src/logical_plan/analyze/relation_chain.rs](core/wren-core/core/src/logical_plan/analyze/relation_chain.rs)
- [core/wren-core/core/src/logical_plan/analyze/scope.rs](core/wren-core/core/src/logical_plan/analyze/scope.rs)
- [core/wren-core/core/src/mdl/context.rs](core/wren-core/core/src/mdl/context.rs)
- [core/wren-core/core/src/mdl/lineage.rs](core/wren-core/core/src/mdl/lineage.rs)

</details>



This page details the core transformation logic within `wren-core` that bridges high-level semantic models (MDL) and physical data execution. The process involves a sophisticated multi-pass pipeline that analyzes logical plans, resolves relationship chains, and generates the necessary joins and calculated fields.

Sources: [core/wren-core/core/README.md:1-10](), [core/wren-core/core/src/mdl/context.rs:75-94]()

---

## ModelAnalyzeRule Pipeline

The `ModelAnalyzeRule` is the primary `AnalyzerRule` in the Wren semantic engine. It transforms a standard DataFusion `LogicalPlan` (which might contain `TableScan` nodes referencing Wren models) into a plan populated with Wren-specific extension nodes.

Implementation: [core/wren-core/core/src/mdl/context.rs:5-7]()

### The Three-Pass Process

The pipeline executes in three distinct phases to ensure that all required metadata and column dependencies are captured before final plan generation.

| Pass | Name | Direction | Responsibility |
| :--- | :--- | :--- | :--- |
| **1** | **Scope Analysis** | Bottom-Up | Traverses the plan via scope traversal to identify which Wren models are accessed and which columns are required by projections, filters, or joins. |
| **2** | **Model Transformation** | Bottom-Up | Replaces `TableScan` nodes with `ModelPlanNode` extension nodes via model analysis, injecting the collected requirements. |
| **3** | **Prefix Removal** | Top-Down | Strips internal Wren catalog and schema prefixes using prefix removal helpers to prepare the plan for unparsing. |

Sources: [core/wren-core/core/src/mdl/context.rs:5-7]()

---

## Scope Management and Column Tracking

To handle complex queries with subqueries and joins, Wren uses a `ScopeManager` to maintain a tree of `Scope` objects.

### ScopeManager and Required Columns
As the analysis performs its first pass, it tracks every column reference. If a column belongs to a Wren model, it is registered in the current scope.

*   **`ScopeManager`**: Manages the lifecycle of `Scope` objects, supporting root and child scope creation to handle subqueries. [core/wren-core/core/src/logical_plan/analyze/scope.rs:84-122]()
*   **`add_required_column`**: Maps a DataFusion `Expr` to a specific `TableReference` in the current or parent scope, ensuring dependencies are not pruned. [core/wren-core/core/src/logical_plan/analyze/scope.rs:133-170]()
*   **Subquery Handling**: When a subquery expression is encountered, child scopes are created and recursively analyzed. [core/wren-core/core/src/logical_plan/analyze/scope.rs:110-122]()

Sources: [core/wren-core/core/src/logical_plan/analyze/scope.rs:27-82](), [core/wren-core/core/src/logical_plan/analyze/scope.rs:84-122]()

### Relationship Chain Resolution
When a calculated field or a query spans multiple models, Wren resolves the path using a `RelationChain`. This is a recursive structure that represents the joins required to satisfy the query.

Implementation: [core/wren-core/core/src/logical_plan/analyze/relation_chain.rs:35-39]()

---

## ModelPlanNode Extension Nodes

Wren extends the DataFusion logical plan with custom nodes to represent semantic entities before they are lowered to SQL.

### Key Extension Nodes

1.  **`ModelPlanNode`**: Represents a Wren Model. It holds the `Arc<Model>` metadata, `required_exprs`, `relation_chain`, and pre-parsed `rlac_filter`. [core/wren-core/core/src/logical_plan/analyze/plan.rs:67-75]()
2.  **`ModelSourceNode`**: Represents the "leaf" of a model transformation—usually the actual `TableScan` or table reference that provides raw data. [core/wren-core/core/src/logical_plan/analyze/model_generation.rs:127-158]()
3.  **`CalculationPlanNode`**: Handles calculated fields that require specific logical plans for their expressions. [core/wren-core/core/src/logical_plan/analyze/plan.rs:38-41]()

### Logical Plan to Code Entity Mapping

The following diagram shows how the Natural Language space (Columns/Models) is mapped into the internal Rust entity space during analysis.

**Diagram: Entity Resolution Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Q["TotalSalesByRegion"]
    end

    subgraph "WrenLogicalPlanSpace"
        TS["TableScanOrders"]
        PROJ["ProjectionTotalPrice"]
    end

    subgraph "CodeEntitySpaceRust"
        MAR["ModelAnalyzeRule"]
        SM["ScopeManager"]
        MPN["ModelPlanNode"]
        RC["RelationChain"]
        MDL["AnalyzedWrenMDL"]
    end

    NL_Q --> TS
    TS --> MAR
    MAR --> SM
    SM -->|"collects columns"| MPN
    MAR -->|"constructs"| MPN
    MPN -->|"uses"| RC
    RC -->|"resolves via"| MDL
```

Sources: [core/wren-core/core/src/logical_plan/analyze/plan.rs:67-75](), [core/wren-core/core/src/logical_plan/analyze/plan.rs:112-123]()

---

## Model Generation and Join Injection

The `ModelGenerationRule` is responsible for taking the analyzed `ModelPlanNode` and expanding it into a standard DataFusion `LogicalPlan` containing Joins, Projections, and Filters.

### Implementation Details
*   **Join Injection**: It iterates through the `RelationChain` and uses `LogicalPlanBuilder` to stitch models together based on join conditions. [core/wren-core/core/src/logical_plan/analyze/relation_chain.rs:90-169]()
*   **Access Control**: It applies Row-Level Access Control (RLAC) by injecting `Filter` nodes using the `rlac_filter` stored in the `ModelPlanNode`. [core/wren-core/core/src/logical_plan/analyze/model_generation.rs:66-126]()

### Model Generation Data Flow

The diagram below illustrates the transformation from an abstract `ModelPlanNode` to a concrete join-based plan.

**Diagram: Model Generation Pipeline**
```mermaid
sequenceDiagram
    participant MGR as "ModelGenerationRule"
    participant RC as "RelationChain"
    participant LPB as "LogicalPlanBuilder"
    participant MDL as "AnalyzedWrenMDL"

    MGR->>RC: "plan(rule, alias_generator)"
    loop "For each link in Chain"
        RC->>MDL: "get_model(target)"
        RC->>LPB: "join(left, right, JoinType, condition)"
    end
    RC-->>MGR: "returns source_plan (Joins)"
    MGR->>MGR: "check ModelPlanNode::rlac_filter"
    MGR->>LPB: "project(required_exprs)"
    MGR->>LPB: "filter(rlac_filter)"
    LPB-->>MGR: "Final LogicalPlan"
```

Sources: [core/wren-core/core/src/logical_plan/analyze/model_generation.rs:31-64](), [core/wren-core/core/src/logical_plan/analyze/relation_chain.rs:90-169]()

### Required Column Tracking Table
The `ModelPlanNodeBuilder` ensures all dependencies for a column (including those needed for join keys or calculated field sub-expressions) are tracked.

| Column Type | Resolution Logic | Code Reference |
| :--- | :--- | :--- |
| **Physical** | Direct mapping to `TableScan` column; checked for CLAC. | [core/wren-core/core/src/logical_plan/analyze/plan.rs:162-180]() |
| **Calculated** | Parsed expression; dependencies added via lineage tracking. | [core/wren-core/core/src/mdl/lineage.rs:39-80]() |
| **Relationship** | Triggers `RelationChain` expansion to link related models. | [core/wren-core/core/src/logical_plan/analyze/relation_chain.rs:90-169]() |

Sources: [core/wren-core/core/src/logical_plan/analyze/plan.rs:112-123](), [core/wren-core/core/src/mdl/lineage.rs:19-37]()

---

# Page: Dialect System and SQL Unparsing

# Dialect System and SQL Unparsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren-core-base/manifest-macro/src/lib.rs](core/wren-core-base/manifest-macro/src/lib.rs)
- [core/wren-core-base/src/mdl/manifest.rs](core/wren-core-base/src/mdl/manifest.rs)
- [core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs](core/wren-core/core/src/logical_plan/analyze/model_anlayze.rs)
- [core/wren-core/core/src/mdl/dialect/inner_dialect.rs](core/wren-core/core/src/mdl/dialect/inner_dialect.rs)
- [core/wren-core/core/src/mdl/dialect/wren_dialect.rs](core/wren-core/core/src/mdl/dialect/wren_dialect.rs)
- [core/wren-core/core/src/mdl/function/remote_function.rs](core/wren-core/core/src/mdl/function/remote_function.rs)
- [core/wren-core/core/src/mdl/function/scalar/to_char.rs](core/wren-core/core/src/mdl/function/scalar/to_char.rs)
- [core/wren-core/core/src/mdl/mod.rs](core/wren-core/core/src/mdl/mod.rs)
- [core/wren-core/sqllogictest/test_files/model.slt](core/wren-core/sqllogictest/test_files/model.slt)
- [core/wren-mdl/mdl.schema.json](core/wren-mdl/mdl.schema.json)
- [core/wren/justfile](core/wren/justfile)
- [core/wren/src/wren/connector/factory.py](core/wren/src/wren/connector/factory.py)
- [core/wren/src/wren/connector/mysql.py](core/wren/src/wren/connector/mysql.py)

</details>



The Dialect System in `wren-core` is responsible for translating internal DataFusion logical plans back into vendor-specific SQL strings. It bridges the gap between the unified semantic layer (MDL) and the diverse syntax requirements of target data sources like BigQuery, Snowflake, MySQL, and Oracle.

## Architecture Overview

The system is built on a tiered trait architecture. `WrenDialect` acts as the primary interface, wrapping an `InnerDialect` which provides the specific implementation for a given `DataSource`.

### Dialect Trait Hierarchy

1.  **`datafusion::sql::unparser::dialect::Dialect`**: The base trait from Apache DataFusion that defines standard SQL unparsing hooks.
2.  **`WrenDialect`**: Implements the base `Dialect` trait. It handles common Wren-specific logic such as strict identifier quoting and delegating to specialized inner dialects [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:36-40]().
3.  **`InnerDialect`**: A Wren-defined trait that allows for granular overrides of scalar functions, UDF registration, and syntax styles (e.g., date extraction) [core/wren-core/core/src/mdl/dialect/inner_dialect.rs:42-94]().

### SQL Unparsing Data Flow

The following diagram illustrates how a logical plan is converted into dialect-specific SQL:

**Logical Plan to Dialect SQL Flow**
```mermaid
graph TD
    subgraph "LogicalPlanSpace"
        LP["LogicalPlan"]
    end

    subgraph "TransformationEngine"
        UN["Unparser"]
        WD["WrenDialect"]
        ID["InnerDialect"]
    end

    subgraph "DialectImplementations"
        BQ["BigQueryDialect"]
        SF["SnowflakeDialect"]
        MY["MySQLDialect"]
        CH["ClickHouseDialect"]
        OR["OracleDialect"]
    end

    LP --> UN
    UN --> WD
    WD --> ID
    ID -- "get_inner_dialect()" --> BQ
    ID -- "get_inner_dialect()" --> SF
    ID -- "get_inner_dialect()" --> MY
    ID -- "get_inner_dialect()" --> CH
    ID -- "get_inner_dialect()" --> OR
    
    BQ --> SQL["Final SQL String"]
    SF --> SQL
    MY --> SQL
    CH --> SQL
    OR --> SQL
```
Sources: [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:127-133](), [core/wren-core/core/src/mdl/dialect/inner_dialect.rs:96-108]()

## The InnerDialect Trait and Factory

The `InnerDialect` trait defines the behavior for specific database backends. Key methods include:

| Method | Description |
| :--- | :--- |
| `scalar_function_to_sql_overrides` | Rewrites DataFusion scalar functions to vendor-specific SQL expressions [core/wren-core/core/src/mdl/dialect/inner_dialect.rs:45-52](). |
| `date_field_extract_style` | Determines if the dialect uses `EXTRACT`, `DATE_PART`, or `STRFTIME` syntax [core/wren-core/core/src/mdl/dialect/inner_dialect.rs:76-78](). |
| `identifier_quote_style` | Defines the character used for quoting (e.g., backticks for MySQL, double quotes for Postgres) [core/wren-core/core/src/mdl/dialect/inner_dialect.rs:59-61](). |
| `supported_udfs` | Returns a list of `ScalarUDF` objects supported by the dialect. Defaults to `scalar_functions()` [core/wren-core/core/src/mdl/dialect/inner_dialect.rs:81-83](). |

### Dialect Factory
The `get_inner_dialect` function serves as a factory, returning a boxed `InnerDialect` based on the `DataSource` enum [core/wren-core/core/src/mdl/dialect/inner_dialect.rs:96-108]().

Sources: [core/wren-core/core/src/mdl/dialect/inner_dialect.rs:42-108](), [core/wren-core/core/src/mdl/mod.rs:6]()

## Dialect-Specific Overrides

### BigQuery
BigQuery requires significant overrides due to its unique handling of unnesting and column aliasing:
*   **Unnesting**: Sets `unnest_as_table_factor` to `true` [core/wren-core/core/src/mdl/dialect/inner_dialect.rs:152-154]().
*   **Aliasing**: Implements `col_alias_overrides` to encode special characters into safe BigQuery identifiers using `_` followed by the Unicode code point [core/wren-core/core/src/mdl/dialect/inner_dialect.rs:156-177]().
*   **Functions**: Provides a custom list of scalar, aggregate, and window functions [core/wren-core/core/src/mdl/dialect/inner_dialect.rs:140-150]().
*   **Bypass UDFs**: Uses `ByPassScalarUDF`, `ByPassAggregateUDF`, and `ByPassWindowFunction` to register native functions without executing them locally in Rust [core/wren-core/core/src/mdl/function/remote_function.rs:174-179]() .

### MySQL, ClickHouse, and Others
*   **MySQL**: Overrides `btrim` to use the standard `trim` function via `scalar_function_to_sql_internal` and sets `DateFieldExtractStyle::Extract` [core/wren-core/core/src/mdl/dialect/inner_dialect.rs:117-135]().
*   **ClickHouse**: Uses the `ClickHouseDialect` implementation returned by the factory [core/wren-core/core/src/mdl/dialect/inner_dialect.rs:105]().

Sources: [core/wren-core/core/src/mdl/dialect/inner_dialect.rs:117-200](), [core/wren-core/core/src/mdl/function/remote_function.rs:1-179]()

## SQL Unparsing Mechanisms

### Identifier Quoting Policy
`WrenDialect` enforces a strict quoting policy. Identifiers are quoted if:
1.  They are reserved keywords in `ALL_KEYWORDS` [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:47]().
2.  They contain non-alphanumeric characters (via regex `^[a-zA-Z_][a-zA-Z0-9_]*$`) [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:46-48]().
3.  They contain any uppercase letters via the `non_lowercase` check [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:49-50](), [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:134-137]().

### Scalar Function Translation and Mapping (`to_char`)
Functions are translated via `scalar_function_to_sql_overrides`. If an `InnerDialect` provides a specific rewrite, it is used; otherwise, `WrenDialect` falls back to default translations for functions like `date_part`, `character_length`, and scalar mapping functions such as `to_char` [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:61-83]().

**Function Translation Logic**
```mermaid
graph TD
    subgraph "WrenDialect_ScalarFunctionToSqlOverrides"
        START["FunctionCall(name, args)"]
        TRY_INNER["InnerDialect::scalar_function_to_sql_overrides"]
        CHECK_INNER{"OverrideFound"}
        
        WREN_DEFAULT["WrenDefaultLogic(date_part, character_length, to_char)"]
        DF_DEFAULT["DataFusionDefaultUnparser"]
    end

    START --> TRY_INNER
    TRY_INNER --> CHECK_INNER
    CHECK_INNER -- "Yes" --> RETURN["Return Custom ast::Expr"]
    CHECK_INNER -- "No" --> WREN_DEFAULT
    WREN_DEFAULT -- "Match Found" --> RETURN
    WREN_DEFAULT -- "No Match" --> DF_DEFAULT
```
Sources: [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:61-83](), [core/wren-core/core/src/mdl/dialect/inner_dialect.rs:45-52]()

### Remote Functions and Session Handling
Remote functions defined in the MDL manifest are registered as bypass functions (`ByPassScalarUDF`, `ByPassAggregateUDF`, `ByPassWindowFunction`), enabling validation and unparsing against remote catalogs without local execution engine overhead [core/wren-core/core/src/mdl/function/remote_function.rs:1-179]().

Sources: [core/wren-core/core/src/mdl/dialect/wren_dialect.rs:1-119](), [core/wren-core/core/src/mdl/function/remote_function.rs:1-179]()

---

# Page: Access Control (RLAC and CLAC)

# Access Control (RLAC and CLAC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren-core/core/README.md](core/wren-core/core/README.md)
- [core/wren-core/core/src/lib.rs](core/wren-core/core/src/lib.rs)
- [core/wren-core/core/src/logical_plan/analyze/access_control/mod.rs](core/wren-core/core/src/logical_plan/analyze/access_control/mod.rs)
- [core/wren-core/core/src/logical_plan/analyze/access_control/provider.rs](core/wren-core/core/src/logical_plan/analyze/access_control/provider.rs)
- [core/wren-core/core/src/logical_plan/analyze/access_control/wren_provider.rs](core/wren-core/core/src/logical_plan/analyze/access_control/wren_provider.rs)
- [core/wren-core/core/src/logical_plan/analyze/plan.rs](core/wren-core/core/src/logical_plan/analyze/plan.rs)
- [core/wren-core/core/src/logical_plan/analyze/relation_chain.rs](core/wren-core/core/src/logical_plan/analyze/relation_chain.rs)
- [core/wren-core/core/tests/access_control.rs](core/wren-core/core/tests/access_control.rs)
- [core/wren-core/wren-example/examples/custom-access-control.rs](core/wren-core/wren-example/examples/custom-access-control.rs)

</details>



Access control in WrenAI is implemented at the semantic layer, allowing for granular security policies that are automatically injected into SQL queries during transformation. The system supports **Row-Level Access Control (RLAC)** for filtering rows based on session context and **Column-Level Access Control (CLAC)** for restricting access to specific fields. Additionally, WrenAI provides a pluggable `AccessControlProvider` trait [core/wren-core/core/src/logical_plan/analyze/access_control/provider.rs:35-68]() allowing Rust applications to substitute custom access control mechanisms.

## Overview of Access Control Mechanisms

The access control logic is primarily handled within `wren-core` during the logical plan analysis phase. Policies are defined in the MDL manifest (or evaluated via custom providers) and enforced by the `ModelAnalyzeRule` and `ModelGenerationRule`.

| Feature | Mechanism | Purpose |
| :--- | :--- | :--- |
| **RLAC** | Condition Injection / Provider `row_filter` | Appends `FILTER` nodes to logical plans based on session properties or custom logic. |
| **CLAC** | Column Filtering / Provider `column_access` | Validates column access during planning; denies access if rules are violated. |
| **Session Properties** | Context Injection | Key-value pairs (e.g., `@user_id`) used to parameterize access rules, normalized to lowercase keys. |
| **Access Control Providers** | Pluggable Trait (`AccessControlProvider`) | Enables custom Rust applications to inject dynamic row/column access decisions without relying strictly on MDL manifest declarations. |

Sources: [core/wren-core/core/src/logical_plan/analyze/access_control/provider.rs:35-68](), [core/wren-core/core/README.md:50-88]()

## Pluggable Access Control Providers

WrenAI exposes the `AccessControlProvider` trait, letting embedders and host applications define custom security logic [core/wren-core/core/src/logical_plan/analyze/access_control/provider.rs:35-68](). 

### The `AccessControlProvider` Trait
Defined in `core/src/logical_plan/analyze/access_control/provider.rs`, the trait requires three core methods:
- `row_filter`: Returns an optional DataFusion expression (`Option<Expr>`) over semantic model columns, or a permission error to reject access to the entire model [core/wren-core/core/src/logical_plan/analyze/access_control/provider.rs:39-46]().
- `column_access`: Evaluates whether a specific column is `Allow` or `Deny { rule_name }` [core/wren-core/core/src/logical_plan/analyze/access_control/provider.rs:50-56]().
- `collect_required_fields`: Specifies semantic columns needed to evaluate the row filter even when absent from the user's projection [core/wren-core/core/src/logical_plan/analyze/access_control/provider.rs:61-67]().

`WrenAccessControlProvider` serves as the default implementation, evaluating static MDL row and column rules and session properties [core/wren-core/core/src/logical_plan/analyze/access_control/wren_provider.rs:15-83]().

Sources: [core/wren-core/core/src/logical_plan/analyze/access_control/provider.rs:35-68](), [core/wren-core/core/src/logical_plan/analyze/access_control/wren_provider.rs:15-83](), [core/wren-core/core/README.md:50-67]()

## Row-Level Access Control (RLAC)

RLAC allows administrators to define SQL-like conditions that must be satisfied for a row to be returned. These conditions can reference model columns and session properties (prefixed with `@`).

### Implementation Flow
1. **Condition Collection**: During `ModelAnalyzeRule`, `collect_condition` parses the RLAC string to identify required columns and session properties [core/wren-core/core/src/logical_plan/analyze/access_control/mod.rs:57-84]().
2. **Filter Construction**: `build_filter_expression` substitutes session property placeholders with actual values from the session properties reference [core/wren-core/core/src/logical_plan/analyze/access_control/mod.rs:177-191]().
3. **Plan Attachment**: The parsed filter expression is stored in `ModelPlanNode::rlac_filter` [core/wren-core/core/src/logical_plan/analyze/plan.rs:67-75]().
4. **Access Scopes**: Supports `AccessScope::DirectQuery` (user-written queries and subqueries) and `AccessScope::InternalSubquery` (subqueries introduced by provider row filters, which are analyzed recursively) [core/wren-core/core/src/logical_plan/analyze/access_control/provider.rs:13-20]().

### RLAC Logical Data Flow
The following diagram illustrates how a natural language concept of "User Identity" travels through code entities to become a SQL `WHERE` clause.

Title: "RLAC Rule Injection Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Identity (e.g. '@session_user_id')"]
    end

    subgraph "Code Entity Space (wren-core)"
        Manifest["Manifest (mdl::manifest)"]
        SessProps["SessionPropertiesRef (HashMap)"]
        Provider["AccessControlProvider (provider.rs)"]
        WrenProv["WrenAccessControlProvider (wren_provider.rs)"]
        AnalyzeRule["ModelAnalyzeRule (model_anlayze.rs)"]
        PlanNode["ModelPlanNode (plan.rs)"]
    end

    User -->|Injected via| SessProps
    Manifest -->|Defines| WrenProv
    SessProps --> WrenProv
    WrenProv -->|Implements| Provider
    Provider --> AnalyzeRule
    AnalyzeRule -->|Stores Filter in| PlanNode
    PlanNode -->|Injects| Filter["DataFusion Filter Node"]
    Filter -->|Unparses to| SQL["SQL WHERE Clause"]
```
Sources: [core/wren-core/core/src/logical_plan/analyze/access_control/mod.rs:57-191](), [core/wren-core/core/src/logical_plan/analyze/access_control/wren_provider.rs:15-83](), [core/wren-core/core/src/logical_plan/analyze/plan.rs:67-75]()

## Column-Level Access Control (CLAC)

CLAC determines if a user has permission to access a specific column. In WrenAI, this is validated during the model analysis phase via `check_column_access` [core/wren-core/core/src/logical_plan/analyze/access_control/provider.rs:70-88]().

### CLAC Validation and Decisions
The `column_access` method on the access control provider returns a `ColumnAccessDecision` (`Allow` or `Deny { rule_name }`) [core/wren-core/core/src/logical_plan/analyze/access_control/provider.rs:22-27](). If denied, `check_column_access` returns a `WrenError::PermissionDenied` error [core/wren-core/core/src/logical_plan/analyze/access_control/provider.rs:70-88](). Denied columns are automatically omitted from wildcard expansions.

Sources: [core/wren-core/core/src/logical_plan/analyze/access_control/provider.rs:22-88]()

## Diagnostic and Validation Functions

To ensure the integrity of access control policies, WrenAI provides internal validation utilities.

### Key Functions
- `validate_rlac_rule`: Validates the syntax of RLAC conditions and checks for missing session properties [core/wren-core/core/src/logical_plan/analyze/access_control/mod.rs:137-170]().
- `collect_condition`: Uses a `ConditionVisitor` to traverse the SQL AST of an access rule to identify bare-identifier column references and session properties [core/wren-core/core/src/logical_plan/analyze/access_control/mod.rs:57-84]().
- `ConditionVisitor`: A specialized visitor that skips identifiers inside subqueries to ensure correct scoping [core/wren-core/core/src/logical_plan/analyze/access_control/mod.rs:86-135]().

### Code Association: Validation Logic
Title: "Access Control Validation and Parsing"
```mermaid
graph LR
    subgraph "Validation Layer"
        V_RLAC["validate_rlac_rule (mod.rs)"]
        C_COND["collect_condition (mod.rs)"]
    end

    subgraph "DataFusion SQL Integration"
        Parser["DFParserBuilder"]
        Visitor["ConditionVisitor (Visitor trait)"]
        Expr["ast::Expr"]
    end

    V_RLAC --> C_COND
    C_COND --> Parser
    Parser --> Visitor
    Visitor -->|Inspects| Expr
```
Sources: [core/wren-core/core/src/logical_plan/analyze/access_control/mod.rs:57-170]()

## Usage Example (Custom Access Control Provider)

Host applications can implement `AccessControlProvider` to pass runtime context (such as tenant IDs) directly into query planning [core/wren-core/wren-example/examples/custom-access-control.rs:15-67]().

```rust
use wren_core::{AccessControlProvider, AccessScope, ColumnAccessDecision};
use wren_core::mdl::manifest::{Column, Model};
use wren_core::mdl::context::SessionPropertiesRef;
use wren_core::AnalyzedWrenMDL;
use datafusion::common::Result;
use datafusion::prelude::Expr;

#[derive(Debug)]
struct TenantAccess {
    tenant_id: i64,
}

impl AccessControlProvider for TenantAccess {
    fn row_filter(
        &self,
        model: &Model,
        _state: &SessionStateRef,
        _properties: &SessionPropertiesRef,
        _mdl: Option<Arc<AnalyzedWrenMDL>>,
        _scope: AccessScope,
    ) -> Result<Option<Expr>> {
        // Injects tenant isolation filter
        Ok(Some(col(format!("{}.tenant_id", model.name())).eq(lit(self.tenant_id))))
    }

    fn column_access(
        &self,
        _model_name: &str,
        column: &Column,
        _properties: &SessionPropertiesRef,
        _mdl: Option<Arc<AnalyzedWrenMDL>>,
    ) -> Result<ColumnAccessDecision> {
        Ok(if column.name() == "internal_note" {
            ColumnAccessDecision::Deny { rule_name: "internal notes".into() }
        } else {
            ColumnAccessDecision::Allow
        })
    }

    fn collect_required_fields(
        &self,
        model: &Model,
        _state: &SessionStateRef,
        _properties: &SessionPropertiesRef,
        _mdl: Option<Arc<AnalyzedWrenMDL>>,
    ) -> Result<Vec<Expr>> {
        Ok(vec![col(format!("{}.tenant_id", model.name()))])
    }
}
```

Sources: [core/wren-core/wren-example/examples/custom-access-control.rs:15-67](), [core/wren-core/core/README.md:50-92]()

---

# Page: Cubes and Cube Query API

# Cubes and Cube Query API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren-core-py/tests/test_cube.py](core/wren-core-py/tests/test_cube.py)
- [core/wren-core/core/src/mdl/cube.rs](core/wren-core/core/src/mdl/cube.rs)
- [core/wren-core/core/tests/cube_public_api.rs](core/wren-core/core/tests/cube_public_api.rs)
- [core/wren/src/wren/cube_cli.py](core/wren/src/wren/cube_cli.py)
- [core/wren/src/wren/mcp_server.py](core/wren/src/wren/mcp_server.py)
- [core/wren/src/wren/skills_content/usage/SKILL.md](core/wren/src/wren/skills_content/usage/SKILL.md)
- [core/wren/tests/unit/test_cube_cli.py](core/wren/tests/unit/test_cube_cli.py)
- [core/wren/tests/unit/test_mcp_server.py](core/wren/tests/unit/test_mcp_server.py)

</details>



## Purpose and Scope
This document details the **Cube** abstraction and the **Cube Query API** within `wren-core` (`cube.rs`) [core/wren-core/core/src/mdl/cube.rs:1-182](). Cubes provide a structured, metric-oriented semantic layer abstraction over underlying models and views. The Cube Query API translates declarative JSON or struct-based metric queries (`CubeQuery`) into governed `SELECT ... GROUP BY` SQL strings. This interface is exposed via Rust native APIs, PyO3 Python bindings (`wren-core-py`), WebAssembly bindings (`wren-core-wasm`), the `wren cube` CLI command group [core/wren/src/wren/cube_cli.py:1-15](), and AI agent MCP servers [core/wren/src/wren/mcp_server.py:123-174]().

---

## 1. Cube Abstraction in `wren-core` (`cube.rs`)

The cube abstraction is anchored in `core/wren-core/core/src/mdl/cube.rs`, which serves as the Rust port of reference metric query translation logic. A cube defines a namespace over a base model or view (`base_object`), containing a collection of measures, dimensions, and time dimensions.

### Data Structures
The primary entry point for querying a cube is the `CubeQuery` struct [core/wren-core/core/src/mdl/cube.rs:27-42](). Designed with default-trait serialization (`#[serde(rename_all = "camelCase")]`), it accepts:
- `cube`: The target cube identifier string.
- `measures`: A list of measure names to aggregate.
- `dimensions`: A list of grouping dimensions.
- `time_dimensions`: Temporal filters with granularity and date ranges (`TimeDimensionFilter`) [core/wren-core/core/src/mdl/cube.rs:69-74]().
- `filters`: Predicate conditions (`CubeFilter`, `FilterOperator`, `FilterValue`) [core/wren-core/core/src/mdl/cube.rs:103-136]().
- `order_by`: Sorting specifiers (`CubeOrderBy`, `SortDirection`) [core/wren-core/core/src/mdl/cube.rs:44-56]().
- `limit` and `offset`: Result pagination limits.

```rust
// Representative shape of CubeQuery in core/wren-core/core/src/mdl/cube.rs
pub struct CubeQuery {
    pub cube: String,
    pub measures: Vec<String>,
    pub dimensions: Vec<String>,
    pub time_dimensions: Vec<TimeDimensionFilter>,
    pub filters: Vec<CubeFilter>,
    pub order_by: Vec<CubeOrderBy>,
    pub limit: Option<usize>,
    pub offset: Option<usize>,
}
```

### Bridge: Natural Language Space to Code Entity Space (Cube Query Architecture)

```mermaid
graph TD
    subgraph "Natural Language & Client Space"
        NL["User Question / Agent Query"]
        CLI["wren cube query CLI"]
        MCP["MCP Server query_cube()"]
    end

    subgraph "Code Entity Space"
        CUBE_CLI["core/wren/src/wren/cube_cli.py:_build_cube_query()"]
        MCP_HANDLER["core/wren/src/wren/mcp_server.py:_query_cube_with_limit_probe()"]
        CUBE_RS["core/wren-core/core/src/mdl/cube.rs:cube_query_to_sql()"]
        STRUCT_Q["core/wren-core/core/src/mdl/cube.rs:CubeQuery"]
        MANIFEST["core/wren-core/core/src/mdl/manifest.rs:Manifest"]
    end

    NL --> CLI
    NL --> MCP
    CLI --> CUBE_CLI
    MCP --> MCP_HANDLER
    CUBE_CLI --> STRUCT_Q
    MCP_HANDLER --> CUBE_RS
    STRUCT_Q --> CUBE_RS
    MANIFEST --> CUBE_RS
```
*Sources: [core/wren-core/core/src/mdl/cube.rs:25-42](), [core/wren-core/core/src/mdl/cube.rs:159-182](), [core/wren/src/wren/cube_cli.py:126-153](), [core/wren/src/wren/mcp_server.py:74-92]() *

---

## 2. Cube Public API and Translation Logic

The translation pipeline converts a validated `CubeQuery` against a `Manifest` into executable SQL.

### Translation Execution Flow
1. **Cube Resolution**: `find_cube()` locates the target `Cube` within the `Manifest` collections, raising a plan error if missing [core/wren-core/core/src/mdl/cube.rs:184-194]().
2. **Map Construction**: Indexes measures, dimensions, and time dimensions into lookup hash maps.
3. **Validation**: `validate_query()` ensures that at least one measure, dimension, or time dimension is requested, and that all referenced members exist in the cube definition [core/wren-core/core/src/mdl/cube.rs:196-213]().
4. **SQL Generation**: `build_sql()` constructs the `SELECT`, `FROM`, `GROUP BY`, `WHERE`, `ORDER BY`, `LIMIT`, and `OFFSET` clauses.

### Bridge: Translation Flow & Code Entities

```mermaid
graph TD
    subgraph "Input Manifest & Query"
    M["Manifest"] --> FC["find_cube()"]
    Q["CubeQuery"] --> VQ["validate_query()"]
    end

    subgraph "Translation Core"
    FC --> BC["cube_query_to_sql()"]
    VQ --> BC
    BC --> RM["resolve_measures()"]
    BC --> BS["build_sql()"]
    end

    subgraph "Generated SQL Clauses"
    BS --> SEL["SELECT expressions"]
    BS --> FR["FROM base_object"]
    BS --> WH["WHERE filters / dateRange"]
    BS --> GB["GROUP BY ordinals"]
    BS --> OB["ORDER BY members"]
    BS --> LO["LIMIT / OFFSET"]
    end
```
*Sources: [core/wren-core/core/src/mdl/cube.rs:159-182](), [core/wren-core/core/src/mdl/cube.rs:184-213]() *

### Time Dimensions and Granularity
Time dimensions support date truncation (`DATE_TRUNC`) and range filtering. When a `TimeDimensionFilter` specifies a granularity (e.g., `Granularity::Month`) and a `date_range` tuple `(start, end)`, the translator injects both a truncated selection/grouping column and bounding inequality predicates (`>= start` and `< end`) against the underlying column [core/wren-core-py/tests/test_cube.py:111-129]().

### Ordering and Ordinals
Ordering rules ensure that queries ordering by selected metrics or dimensions utilize native ordinals or column references correctly. For instance, selecting dimensions and measures and sorting by a measure maps to ordinal grouping [core/wren-core/core/tests/cube_public_api.rs:8-41]():
```sql
SELECT status AS status, SUM(amount) AS revenue FROM orders GROUP BY 1 ORDER BY 2 DESC
```

Sources: 
- [core/wren-core/core/src/mdl/cube.rs:1-182]()
- [core/wren-core/core/tests/cube_public_api.rs:1-41]()
- [core/wren-core-py/tests/test_cube.py:96-199]()

---

## 3. CLI, Python, and WASM Cube APIs

The cube query API is exposed across multiple ecosystem interfaces, allowing seamless integration into CLI scripts, Python pipelines, and agent runtimes.

### The `wren cube` CLI Sub-App
Managed via Typer in `core/wren/src/wren/cube_cli.py`, the CLI provides commands to inspect and query cubes:
- `wren cube list`: Lists all cubes defined in `target/mdl.json`.
- `wren cube describe <cube_name>`: Outputs the full JSON schema of a specific cube.
- `wren cube query`: Executes or transpiles cube queries via options such as `--cube`, `--measures`, `--dimensions`, `--time-dimension`, `--filter`, and `--order-by`.

| CLI Option / Parser Function | Target Code Representation | Description |
|-----------------------------|---------------------------|-------------|
| `--filter dim:op:val` | `_parse_filter()` [core/wren/src/wren/cube_cli.py:40-72]() | Parses dimension filters, supporting operators like `eq`, `in`, `is_null`. |
| `--time-dimension name:gran:start,end` | `_parse_time_dimension()` [core/wren/src/wren/cube_cli.py:75-90]() | Parses temporal grouping and date range tuples. |
| `--order-by member:dir` | `_parse_order_by_specs()` [core/wren/src/wren/cube_cli.py:106-123]() | Parses sort direction rules (`asc`/`desc`). |

### Python Bindings and MCP Server Integration
Through `wren-core-py`, python callers invoke `cube_query_to_sql(query_json, manifest_json)` directly [core/wren-core-py/tests/test_cube.py:6](). 

In agent-serving environments, the FastMCP server (`core/wren/src/wren/mcp_server.py`) exposes the `query_cube` tool [core/wren/src/wren/mcp_server.py:123-145](). It builds the query dictionary via `_build_cube_query()` [core/wren/src/wren/cube_cli.py:126-153](), compiles the MDL via `context.build_json()` [core/wren/src/wren/mcp_server.py:156](), translates it to SQL using `cube_query_to_sql()` [core/wren/src/wren/mcp_server.py:174](), and executes an N+1 truncation probe against the engine [core/wren/src/wren/mcp_server.py:74-92]().

Sources:
- [core/wren/src/wren/cube_cli.py:1-153]()
- [core/wren/src/wren/mcp_server.py:74-174]()
- [core/wren-core-py/tests/test_cube.py:1-220]()
- [core/wren/tests/unit/test_cube_cli.py:1-217]()

---

# Page: Python Bindings and WASM SDK

# Python Bindings and WASM SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren-core-py/CHANGELOG.md](core/wren-core-py/CHANGELOG.md)
- [core/wren-core-py/pyproject.toml](core/wren-core-py/pyproject.toml)
- [core/wren-core-py/uv.lock](core/wren-core-py/uv.lock)
- [core/wren-core-wasm/CHANGELOG.md](core/wren-core-wasm/CHANGELOG.md)
- [core/wren-core-wasm/package.json](core/wren-core-wasm/package.json)

</details>



This page provides an overview of the cross-language interfaces for the WrenAI semantic engine. These interfaces allow the Rust-based `wren-core` engine to be utilized in diverse environments, bridging the gap between high-performance semantic query planning and external application runtimes like Python AI agent frameworks and browser-native TypeScript/JavaScript applications.

The two primary SDKs covered are:
1. **wren-core-py**: Python bindings built with PyO3 and Maturin [core/wren-core-py/pyproject.toml:35-44]().
2. **wren-core-wasm**: A WebAssembly SDK bringing DataFusion and the Wren semantic layer to the browser [core/wren-core-wasm/package.json:2-4]().

### Cross-Language Architecture

The following diagram associates natural language concepts with the underlying code entities that implement cross-language bridging from `wren-core`.

**Bridge Architecture: Rust to Language Runtimes**

```mermaid
graph TD
    subgraph "RustSpace[wren-core]"
        Core["wren_semantic_core"]
        Base["wren_core_base"]
    end

    subgraph "PythonSpace[wren-core-py]"
        PyO3["PyO3_Maturin"]
        PySession["PySessionContext"]
    end

    subgraph "BrowserSpace[wren-core-wasm]"
        WasmPack["wasm_pack_bindgen"]
        WrenEngine["WrenEngine_TS"]
    end

    Core --> PyO3
    Base --> PyO3
    PyO3 --> PySession
    
    Core --> WasmPack
    WasmPack --> WrenEngine
```
Sources: [core/wren-core-py/pyproject.toml:35-44](), [core/wren-core-wasm/package.json:19-22]()

---

## wren-core-py: Python Bindings

`wren-core-py` provides Python bindings for the Wren Engine semantic layer [core/wren-core-py/pyproject.toml:2-4](). It enables Python applications to load MDL manifests, transform SQL queries according to semantic rules, and manage session execution contexts.

The bindings are packaged using Maturin and PyO3 [core/wren-core-py/pyproject.toml:35-44](), integrating cleanly with Python packaging standards while maintaining direct memory access to the underlying Rust structures. Recent performance enhancements include releasing the Python Global Interpreter Lock (GIL) during blocking Tokio tasks and sharing a single Tokio runtime across session contexts [core/wren-core-py/CHANGELOG.md:36-37]().

For detailed documentation on `PySessionContext` methods, initialization patterns, remote function registration, and `CoreError` bridging, see **[wren-core-py: Python Bindings](#3.1)**.

Sources: [core/wren-core-py/pyproject.toml:1-44](), [core/wren-core-py/CHANGELOG.md:34-38]()

---

## wren-core-wasm: Browser WebAssembly SDK

`wren-core-wasm` is a browser-native semantic SQL engine powered by Apache DataFusion compiled to WebAssembly [core/wren-core-wasm/package.json:2-4](). It allows developers to execute SQL and semantic queries directly inside client-side applications or static web browsers without requiring an active backend database connection server.

The SDK supports zero-server execution, dataset registration across multiple formats (JSON, Parquet, CSV), inline vs. URL mode via HTTP range requests, and comprehensive multidimensional analytics through `cubeQuery()` and `listCubes()`. It is published on npm as `@wrenai/wren-core-wasm` [core/wren-core-wasm/package.json:2]().

For details on the `WrenEngine` API, initialization, data registration, and examples, see **[wren-core-wasm: Browser WebAssembly SDK](#3.2)**.

Sources: [core/wren-core-wasm/package.json:1-55](), [core/wren-core-wasm/CHANGELOG.md:1-28]()

---

## Interface Comparison

The following table highlights the primary differences between the Python bindings and the WebAssembly browser SDK:

| Feature | wren-core-py (Python) | wren-core-wasm (WASM) |
| :--- | :--- | :--- |
| **Primary Use Case** | AI Agents (LangChain / Pydantic AI) | Browser Dashboards / Static Sites |
| **Execution Engine** | Remote Warehouses & Local Data | Local Client-Side DataFusion |
| **Data Sources** | Cloud Warehouses & Local Files | Parquet, CSV, JSON, HTTP Range |
| **Binding Technology** | PyO3 / Maturin [core/wren-core-py/pyproject.toml:44]() | wasm-pack / wasm-bindgen [core/wren-core-wasm/package.json:19]() |
| **Distribution** | PyPI Wheels [core/wren-core-py/pyproject.toml:2-4]() | npm package [core/wren-core-wasm/package.json:2]() |

**Code Entity Space: SDK Entry Points**

```mermaid
graph LR
    subgraph "PythonSDK[wren_core]"
        PC["Class:SessionContext"]
        RP["Method:register_parquet"]
        LM["Method:load_mdl"]
        TS["Method:transform_sql"]
    end

    subgraph "WASMSDK[wren_core_wasm]"
        WE["Class:WrenEngine"]
        WI["Method:init"]
        WLM["Method:loadMDL"]
        WQ["Method:query"]
        CQ["Method:cubeQuery"]
    end

    PC -- "interop_via" --> Arrow["Arrow_IPC_Stream"]
    WE -- "interop_via" --> Arrow
```
Sources: [core/wren-core-py/pyproject.toml:35-44](), [core/wren-core-wasm/package.json:19-22]()

---

# Page: wren-core-py: Python Bindings

# wren-core-py: Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/CLAUDE.md](.claude/CLAUDE.md)
- [core/wren-core-py/CHANGELOG.md](core/wren-core-py/CHANGELOG.md)
- [core/wren-core-py/Cargo.lock](core/wren-core-py/Cargo.lock)
- [core/wren-core-py/Cargo.toml](core/wren-core-py/Cargo.toml)
- [core/wren-core-py/pyproject.toml](core/wren-core-py/pyproject.toml)
- [core/wren-core-py/src/context.rs](core/wren-core-py/src/context.rs)
- [core/wren-core-py/tests/test_modeling_core.py](core/wren-core-py/tests/test_modeling_core.py)
- [core/wren-core-py/uv.lock](core/wren-core-py/uv.lock)
- [core/wren-core-wasm/.claude/CLAUDE.md](core/wren-core-wasm/.claude/CLAUDE.md)
- [core/wren-core-wasm/Cargo.toml](core/wren-core-wasm/Cargo.toml)
- [core/wren-core/.claude/CLAUDE.md](core/wren-core/.claude/CLAUDE.md)
- [core/wren-core/Cargo.toml](core/wren-core/Cargo.toml)

</details>



## Purpose and Scope

The `wren-core-py` package provides high-performance Python bindings for the Rust-based Wren Semantic Engine (`wren-core`) [core/wren-core-py/pyproject.toml:1-4](). It leverages PyO3 and Maturin to expose semantic modeling, SQL transformation, manifest extraction, and query execution capabilities to Python applications [core/wren-core-py/pyproject.toml:35-44](). This page documents the core classes, Tokio runtime and GIL management, remote function registration, error bridging, and the build system.

Sources: [core/wren-core-py/pyproject.toml:1-4](), [core/wren-core-py/pyproject.toml:35-44]()

## System Architecture and Data Flow

The bindings bridge Python application code and the Rust semantic layer. The `PySessionContext` class orchestrates interaction between modeled definitions and DataFusion query planning [core/wren-core-py/src/context.rs:83-92]().

**Diagram: Python Space to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Python_Space"
        PY_CTX["SessionContext PySessionContext"]
        PY_EXT["ManifestExtractor PyManifestExtractor"]
        PY_MANIFEST["Manifest to_manifest"]
        PY_ERR["CoreError FromPyException"]
    end

    subgraph "Code_Entity_Space"
        RS_CTX["SessionContext wren_core::SessionContext"]
        RS_MDL["AnalyzedWrenMDL AnalyzedWrenMDL"]
        RS_PLAN["LogicalPlan LogicalPlan"]
        RS_ERR["WrenError WrenError"]
    end

    PY_CTX -- "wraps" --> RS_CTX
    PY_CTX -- "maintains" --> RS_MDL
    PY_EXT -- "analyzes" --> RS_MDL
    PY_MANIFEST -- "to_manifest" --> RS_MDL
    RS_ERR -- "bridged_to" --> PY_ERR
    
    PY_CTX -- "transform_sql" --> RS_PLAN
    RS_PLAN -- "unparsed_to" --> SQL["Governed SQL"]
```
Sources: [core/wren-core-py/src/context.rs:83-92](), [core/wren-core-py/src/extractor.rs:16-21](), [core/wren-core-py/src/errors.rs:25-29](), [core/wren-core-py/src/lib.rs:1-20]()

## Key Classes and Implementation

### PySessionContext
The `PySessionContext` (exposed as `SessionContext` in Python) maintains three distinct Rust contexts [core/wren-core-py/src/context.rs:83-92]():
1. `base_ctx`: Registers physical tables (CSV/Parquet) and acts as the base for `load_mdl()` [core/wren-core-py/src/context.rs:87-87]().
2. `ctx`: Holds semantic MDL rules and transformations [core/wren-core-py/src/context.rs:88-88]().
3. `exec_ctx`: Handles local query planning and execution [core/wren-core-py/src/context.rs:89-89]().

| Function | Description |
| :--- | :--- |
| `new` | Initializes context with optional base64 MDL, remote functions, properties, and data source [core/wren-core-py/src/context.rs:119-127](). |
| `transform_sql` | Rewrites raw SQL into governed SQL via MDL rules [core/wren-core-py/src/context.rs:205-208](). |
| `load_mdl` | Updates semantic rules by analyzing a manifest against `base_ctx` [core/wren-core-py/src/context.rs:275-285](). |
| `register_parquet` / `register_csv` | Registers files as physical tables in `base_ctx` [core/wren-core-py/src/context.rs:431-460](). |
| `query` | Executes queries and returns Arrow IPC stream bytes [core/wren-core-py/src/context.rs:308-311](). |

### ManifestExtractor
The `PyManifestExtractor` (exposed as `ManifestExtractor`) performs static SQL analysis against an MDL manifest [core/wren-core-py/src/extractor.rs:16-21]().
- `resolve_used_table_names(sql)`: Identifies referenced models and views [core/wren-core-py/src/extractor.rs:37-39]().
- `extract_by(used_datasets)`: Produces a pruned manifest containing only necessary dependencies and relationship chains [core/wren-core-py/src/extractor.rs:45-47]().

Sources: [core/wren-core-py/src/context.rs:83-111](), [core/wren-core-py/src/extractor.rs:16-48]()

## Two-Phase Initialization Pattern

WrenAI decouples physical source registration from semantic modeling using a two-phase initialization sequence.

**Diagram: Initialization Sequence Flow**
```mermaid
sequenceDiagram
    participant App as Python_Application
    participant PyCtx as SessionContext_PySessionContext
    participant Rust as wren_core_SessionContext

    Note over App,Rust: Phase_1_Physical_Registration
    App->>PyCtx: register_parquet("data.parquet", "table_name")
    PyCtx->>Rust: base_ctx.register_parquet(...)

    Note over App,Rust: Phase_2_Semantic_Loading
    App->>PyCtx: load_mdl(base64_manifest)
    PyCtx->>Rust: AnalyzedWrenMDL::analyze(manifest)
    PyCtx->>Rust: apply_wren_on_ctx(base_ctx, analyzed_mdl)
    
    Note over App,Rust: Query_Transformation
    App->>PyCtx: transform_sql("SELECT ...")
    PyCtx-->>App: Governed_SQL_String
```
Sources: [core/wren-core-py/src/context.rs:84-89](), [core/wren-core-py/src/context.rs:275-285](), [core/wren-core-py/src/context.rs:205-208]()

## Tokio Runtime and GIL Handling

To interact smoothly with Python's multithreading and multiprocess model, `wren-core-py` implements strict runtime and GIL management:
- **Shared Tokio Runtime**: A process-wide Tokio runtime (`RUNTIME`) is managed via a mutex and recreated lazily if a process fork is detected (`std::process::id()`) [core/wren-core-py/src/context.rs:58-72]().
- **GIL Release**: When blocking on asynchronous Rust operations via `block_on`, the Python Global Interpreter Lock (GIL) is released to allow concurrent Python threads to execute [CHANGELOG.md:11]().

Sources: [core/wren-core-py/src/context.rs:58-72](), [CHANGELOG.md:11]()

## Remote Function Registration

Wren supports custom or dialect-specific functions supplied via CSV files [core/wren-core-py/src/context.rs:118-127]().
- **Registration**: `register_function_by_data_source` parses CSV entries into `PyRemoteFunction` instances [core/wren-core-py/src/context.rs:136-141]().
- **Types and Bypass**: Functions are designated as `scalar`, `aggregate`, or `window` and wrapped in bypass UDFs (`ByPassScalarUDF`, `ByPassAggregateUDF`, `ByPassWindowFunction`) to survive translation and unparsing [core/wren-core-py/src/context.rs:41-44](), [core/wren-core-py/src/remote_functions.rs:30-43]().

Sources: [core/wren-core-py/src/context.rs:41-44](), [core/wren-core-py/src/context.rs:118-141](), [core/wren-core-py/src/remote_functions.rs:26-43]()

## CoreError Bridging

Internal Rust errors are translated into Python exceptions through `CoreError` [core/wren-core-py/src/errors.rs:11-15]().
- **Extraction**: Unwraps nested `DataFusionError` and `WrenError` wrappers to expose actionable diagnostic messages [core/wren-core-py/src/errors.rs:55-65]().
- **Conversion**: Implements `From<CoreError> for PyErr` to raise standard Python exceptions [core/wren-core-py/src/errors.rs:25-29]().

Sources: [core/wren-core-py/src/errors.rs:11-96]()

## Maturin Build and Packaging

The package is built and packaged using [Maturin](https://github.com/PyO3/maturin), which compiles the Rust extension into a Python-compatible shared library (`wren_core`) [core/wren-core-py/pyproject.toml:35-44]().
- **Metadata**: Defined in `pyproject.toml` with `requires-python = ">=3.11"` and `maturin` build-backend [core/wren-core-py/pyproject.toml:1-44]().
- **Compatibility Checks**: Includes `is_backward_compatible` to verify manifest versions against engine capabilities [core/wren-core-py/src/manifest.rs:39-52]().

Sources: [core/wren-core-py/pyproject.toml:1-44](), [core/wren-core-py/src/manifest.rs:39-52]()

---

# Page: wren-core-wasm: Browser WebAssembly SDK

# wren-core-wasm: Browser WebAssembly SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren-core-wasm/AGENT_GUIDE.md](core/wren-core-wasm/AGENT_GUIDE.md)
- [core/wren-core-wasm/CHANGELOG.md](core/wren-core-wasm/CHANGELOG.md)
- [core/wren-core-wasm/examples/cube-explorer.html](core/wren-core-wasm/examples/cube-explorer.html)
- [core/wren-core-wasm/package.json](core/wren-core-wasm/package.json)
- [core/wren-core-wasm/sdk/src/index.ts](core/wren-core-wasm/sdk/src/index.ts)
- [core/wren-core-wasm/sdk/tests/index.test.mjs](core/wren-core-wasm/sdk/tests/index.test.mjs)
- [docs/core/sdk/wasm.md](docs/core/sdk/wasm.md)

</details>



## Purpose and Scope
The `wren-core-wasm` package provides a browser-native semantic SQL engine, compiling the Rust `wren-core` engine to WebAssembly and wrapping it in a TypeScript SDK [docs/core/sdk/wasm.md:3-5](). It enables client-side analytics applications, notebooks, and in-browser AI agents to query Parquet, CSV, and JSON files through a governed semantic layer (`MDL`) entirely within the browser, requiring no backend server [docs/core/sdk/wasm.md:3-9](). This document details the `WrenEngine` JS/TS API (`init`, `registerJson`, `registerParquet`, `registerCsv`, `loadMDL`, `query`, `cubeQuery`, `listCubes`), data loading modes (inline vs URL mode), examples, npm packaging, and key differences from the Python SDK.

Sources: [core/wren-core-wasm/package.json:2-5](), [docs/core/sdk/wasm.md:3-9]()

---

## Architecture and Execution Model

Unlike the Python SDK (`wren-core-py`), which unparses MDL queries into dialect-specific SQL for remote database execution, `wren-core-wasm` uses Apache DataFusion directly as the in-browser execution engine [docs/core/sdk/wasm.md:20-25]().

### System Architecture: Natural Language to Code Entity Space
The following diagram bridges natural language concepts (such as user agent requests and data sources) to the precise code entities and Rust/TypeScript classes executing them within `wren-core-wasm`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery[""UserAnalyticsQuery or AgentPrompt""]
        DataFiles[""RemoteParquetOrLocalFiles""]
    end

    subgraph "CodeEntitySpace"
        subgraph "TypeScriptSDK [core/wren-core-wasm/sdk/src/index.ts]"
            JSClass[""class WrenEngine""]
            JSInit[""static init(options)""]
            JSLoad[""async loadMDL(mdl, profile)""]
            JSQuery[""async query(sql)""]
            JSCube[""async cubeQuery(input)""]
        end

        subgraph "WasmRustCore [core/wren-core-wasm/src/lib.rs]"
            RustEngine[""struct WrenEngine""]
            WasmRuntime[""tokio::runtime::Runtime""]
            DataFusionCtx[""datafusion::SessionContext""]
            WrenAnalyzer[""wren_core::mdl::AnalyzedWrenMDL""]
        end
    end

    UserQuery --> JSQuery
    UserQuery --> JSCube
    DataFiles --> JSLoad
    JSClass --> JSInit
    JSInit --> RustEngine
    JSLoad --> WrenAnalyzer
    JSQuery --> WasmRuntime
    JSCube --> WasmRuntime
    WasmRuntime --> DataFusionCtx
    DataFusionCtx --> WrenAnalyzer
```
Sources: [core/wren-core-wasm/sdk/src/index.ts:169-281](), [core/wren-core-wasm/src/lib.rs:39-82]()

### Execution Flow and Data Binding
1. **Initialization**: `WrenEngine.init()` initializes the WebAssembly module and sets up a current-thread `tokio::runtime::Runtime` to manage async tasks [core/wren-core-wasm/sdk/src/index.ts:180-188]().
2. **Data Registration**: Data sources are loaded via `registerJson()`, `registerParquet()`, or `registerCsv()`, populating in-memory Apache Arrow `MemTable` or remote `ListingTable` instances inside DataFusion's `SessionContext` [core/wren-core-wasm/sdk/src/index.ts:206-265]().
3. **Manifest Compilation**: `loadMDL()` takes an MDL manifest object, serializes it to JSON, and passes it to the Rust engine to construct an `AnalyzedWrenMDL` instance [core/wren-core-wasm/sdk/src/index.ts:202-205]().
4. **Query Execution**: When `query()` or `cubeQuery()` is invoked, the engine analyzes the query against the semantic layer, generates the logical plan, and executes it via DataFusion [docs/core/sdk/wasm.md:20-25]().

Sources: [core/wren-core-wasm/sdk/src/index.ts:180-281](), [docs/core/sdk/wasm.md:20-25]()

---

## SDK API Reference

The SDK is published as the `@wrenai/wren-core-wasm` npm package [core/wren-core-wasm/package.json:2-3](). Below is the complete API surface exposed by `WrenEngine`.

### Core Methods Summary

| Method | Signature | Description |
| :--- | :--- | :--- |
| `init` | `static init(options?: WrenEngineOptions): Promise<WrenEngine>` | Initializes the WASM module and instantiates the engine [core/wren-core-wasm/sdk/src/index.ts:180-188](). |
| `loadMDL` | `async loadMDL(mdl: object, profile: WrenProfile): Promise<void>` | Loads the MDL manifest and configures the semantic layer [core/wren-core-wasm/sdk/src/index.ts:202-205](). |
| `registerParquet` | `async registerParquet(name: string, data: BufferSource): Promise<void>` | Registers raw Parquet bytes as an in-memory table [core/wren-core-wasm/sdk/src/index.ts:214-220](). |
| `registerJson` | `async registerJson(name: string, data: object[]): Promise<void>` | Registers an array of JSON objects as a table [core/wren-core-wasm/sdk/src/index.ts:226-228](). |
| `registerCsv` | `async registerCsv(name: string, data: string \| BufferSource, options?: CsvReadOptions): Promise<void>` | Registers CSV text or bytes with optional schema and format options [core/wren-core-wasm/sdk/src/index.ts:231-265](). |
| `query` | `async query(sql: string): Promise<Record<string, unknown>[]>` | Executes raw SQL against the semantic layer and returns record objects [docs/core/sdk/wasm.md:123-130](). |
| `cubeQuery` | `async cubeQuery(input: CubeQueryInput): Promise<Record<string, unknown>[]>` | Executes a structured aggregation query against a defined Cube [docs/core/sdk/wasm.md:151-169](). |
| `listCubes` | `listCubes(): CubeInfo[]` | Returns metadata for all cubes defined in the loaded MDL manifest [docs/core/sdk/wasm.md:144-147](). |

Sources: [core/wren-core-wasm/sdk/src/index.ts:169-281](), [docs/core/sdk/wasm.md:123-169]()

### Detailed Method Specifications

#### `WrenEngine.init(options?)`
Initializes the engine, loading the WASM binary. Must be called once per page lifecycle [core/wren-core-wasm/sdk/src/index.ts:176-188]().
* `options.wasmUrl`: Accepts a URL string, URL object, or `BufferSource` (`ArrayBuffer`, `Uint8Array`, or Node.js `Buffer`). Defaults to fetching `wren_core_wasm_bg.wasm` via `import.meta.url` [core/wren-core-wasm/sdk/src/index.ts:164-167]().

#### `engine.loadMDL(mdl, profile)`
Loads an MDL manifest object and binds it to a session profile [core/wren-core-wasm/sdk/src/index.ts:202-205]().
* `profile.source`: Controls table binding behavior:
  * `"https://..."` / `"http://..."`: **URL Mode**. Automatically registers `ListingTable` instances for each model pointing to `{source}/{table_name}.parquet` [core/wren-core-wasm/sdk/src/index.ts:195-198]().
  * `""` (Empty string): **Auto-detect Mode**. Inspects `tableReference` fields to determine whether to use URL mode or pre-registered tables [docs/core/sdk/wasm.md:98-101]().
  * Any other string: **Strict Local Mode**. Expects all tables to be pre-registered via `registerParquet`, `registerJson`, or `registerCsv` [core/wren-core-wasm/sdk/src/index.ts:199-200]().

Sources: [core/wren-core-wasm/sdk/src/index.ts:169-205](), [docs/core/sdk/wasm.md:98-101]()

---

## Data Loading Modes

### Inline Mode
Inline mode is recommended for datasets under ~50 MB, or when running offline in Node.js environments [docs/core/sdk/wasm.md:20-21](). Data is registered in memory prior to calling `loadMDL` [docs/core/sdk/wasm.md:98-101]().
* **Methods**: `registerJson()`, `registerCsv()`, and `registerParquet()` [docs/core/sdk/wasm.md:28-29]()
* **MDL Configuration**: `profile.source` is set to `""` (empty string) [docs/core/sdk/wasm.md:127-127]()

### URL Mode
URL mode is designed for large Parquet files hosted on a remote CDN or object store [docs/core/sdk/wasm.md:45-54]().
* **Mechanism**: DataFusion utilizes HTTP **Range Requests** to fetch only the necessary file footers and row groups without downloading entire multi-gigabyte files [docs/core/sdk/wasm.md:80-81]().
* **Server Requirements**: The hosting server **must** support CORS and HTTP `Range:` headers [docs/core/sdk/wasm.md:55-56](). Standard development servers like Python's `http.server` lack range request support and will cause queries to hang [docs/core/sdk/wasm.md:83-86]().

Sources: [docs/core/sdk/wasm.md:20-56](), [docs/core/sdk/wasm.md:80-86]()

---

## Implementation Details and Internals

### Threading and Async Runtime Integration
Because WebAssembly environments execute in a single-threaded event loop by default, complex physical query operators in DataFusion (such as partitioning and parallel scans) require a reactor [core/wren-core-wasm/AGENT_GUIDE.md:43-43](). The Rust implementation in `core/wren-core-wasm/src/lib.rs` instantiates a `tokio::runtime::Runtime` configured with `current_thread`, driving asynchronous execution futures via synchronous `block_on` bridges exposed to the WASM boundary [docs/core/sdk/wasm.md:3-5]().

### Differences from the Python SDK
| Feature | `wren-core-py` (Python SDK) | `wren-core-wasm` (Browser WASM SDK) |
| :--- | :--- | :--- |
| **Execution Environment** | Python server environment | Browser or Node.js WebAssembly |
| **Data Execution** | Unparses MDL to target dialect SQL; database executes | Local DataFusion WASM execution engine |
| **Connection Profile** | Required (`wren profile add` to Postgres, BigQuery, etc.) | None (uses local memory bytes or HTTP URL mode) |
| **MDL Source** | Loaded from `target/mdl.json` per tool call | Passed as a JavaScript object per session initialization |
| **Agent Tools & Memory** | Built-in LangChain/Pydantic tools and LanceDB memory | Low-level primitives (`register*`, `query`, `cubeQuery`) |

Sources: [docs/core/sdk/wasm.md:16-26]()

### Entity Mapping: SDK to Core
The following diagram maps JavaScript SDK functions to their underlying WebAssembly bindings and DataFusion execution structures.

```mermaid
graph LR
    subgraph "JSSDKLayer [core/wren-core-wasm/sdk/src/index.ts]"
        Engine[""WrenEngine""]
        RegParquet[""registerParquet()""]
        LoadMDL[""loadMDL()""]
        Query[""query()""]
    end

    subgraph "WasmRustCore [core/wren-core-wasm/src/lib.rs]"
        WasmStruct[""struct WrenEngine""]
        RsRegister[""pub fn register_parquet""]
        RsLoad[""pub fn load_mdl""]
        RsQuery[""pub fn query""]
    end

    subgraph "DataFusionEngine"
        Session[""SessionContext""]
        Mem[""MemTable""]
        Listing[""ListingTable""]
    end

    Engine --> WasmStruct
    RegParquet --> RsRegister
    LoadMDL --> RsLoad
    Query --> RsQuery
    RsRegister --> Mem
    RsLoad --> Listing
    RsQuery --> Session
    Mem --> Session
    Listing --> Session
```
Sources: [core/wren-core-wasm/sdk/src/index.ts:169-281](), [core/wren-core-wasm/src/lib.rs:39-140]()

---

## Distribution, Packaging, and Node Usage

### NPM Packaging and Build Scripts
The package is configured as an ES module (`"type": "module"`) with standard build targets defined in `core/wren-core-wasm/package.json`:
* `build:wasm`: Compiles Rust code via `wasm-pack build --target web --release` [core/wren-core-wasm/package.json:19-19]()
* `build:ts`: Compiles TypeScript declarations using `tsc` [core/wren-core-wasm/package.json:20-20]()
* `test`: Executes test suites via Node.js test runner [core/wren-core-wasm/package.json:24-24]()

### CDN Import Cautions
When loading the SDK directly via script tags in the browser, **unpkg** must be used instead of jsDelivr [docs/core/sdk/wasm.md:45-54](). jsDelivr enforces a strict 50 MB per-file limit, whereas the uncompressed WebAssembly binary exceeds 60 MB [docs/core/sdk/wasm.md:53-54]().

### Node.js Usage and Buffer Handling
In Node.js environments, `WrenEngine.init()` defaults to fetching the WASM binary using `import.meta.url` [core/wren-core-wasm/AGENT_GUIDE.md:63-64](). Because Node's `fetch` implementation does not support `file://` resolution, initialization will throw an error unless the binary is read directly from disk and passed as a `BufferSource` [core/wren-core-wasm/AGENT_GUIDE.md:63-64]().

```javascript
import { readFileSync } from 'node:fs';
import { WrenEngine } from '@wrenai/wren-core-wasm';

const wasmBuffer = readFileSync('node_modules/@wrenai/wren-core-wasm/dist/wren_core_wasm_bg.wasm');
const engine = await WrenEngine.init({
  wasmUrl: wasmBuffer.buffer.slice(wasmBuffer.byteOffset, wasmBuffer.byteOffset + wasmBuffer.byteLength),
});
```
Sources: [core/wren-core-wasm/package.json:1-55](), [docs/core/sdk/wasm.md:45-56](), [core/wren-core-wasm/AGENT_GUIDE.md:63-75]()

---

# Page: Wren CLI and Python SDK (wrenai)

# Wren CLI and Python SDK (wrenai)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [core/wren/CHANGELOG.md](core/wren/CHANGELOG.md)
- [core/wren/docs/cli.md](core/wren/docs/cli.md)
- [core/wren/pyproject.toml](core/wren/pyproject.toml)
- [core/wren/src/wren/_json_values.py](core/wren/src/wren/_json_values.py)
- [core/wren/src/wren/cli.py](core/wren/src/wren/cli.py)
- [core/wren/src/wren/serve_cli.py](core/wren/src/wren/serve_cli.py)
- [core/wren/tests/unit/test_cli_output.py](core/wren/tests/unit/test_cli_output.py)
- [core/wren/tests/unit/test_json_values.py](core/wren/tests/unit/test_json_values.py)
- [core/wren/uv.lock](core/wren/uv.lock)
- [docs/core/reference/cli.md](docs/core/reference/cli.md)

</details>



The `wrenai` package is the primary entry point for developers and data engineers interacting with the Wren AI ecosystem. It provides a unified Command Line Interface (CLI) and a Python SDK that wraps the high-performance `wren-core-py` engine [core/wren/pyproject.toml:22-23](). 

While `wren-core` handles the heavy lifting of SQL transpilation and logical planning, `wrenai` adds the governance and management layer: project scaffolding, multi-database connectivity, semantic memory, and AI agent skills [core/wren/pyproject.toml:5-13]().

### Package Overview

The package is distributed on PyPI as `wrenai` [core/wren/pyproject.toml:6-7](). It supports Python 3.11+ and includes a comprehensive set of optional dependencies for connecting to over 20 data sources [core/wren/pyproject.toml:10-48]().

| Feature | Description |
|---|---|
| **CLI Tool** | A `typer`-based utility for project lifecycle and query execution [core/wren/src/wren/cli.py:14-14](). |
| **SDK** | Programmatic access to the `WrenEngine` for MDL-governed SQL execution [core/wren/pyproject.toml:8-8](). |
| **Connectors** | Native support for PostgreSQL, MySQL, BigQuery, Snowflake, and more [core/wren/pyproject.toml:50-62](). |
| **Memory** | A LanceDB-backed vector store for schema and query retrieval [core/wren/pyproject.toml:63-63](). |
| **GenBI** | Build and deploy shareable semantic web apps [core/wren/README.md:146-158](). |
| **MCP** | Model Context Protocol server for AI client integration [core/wren/pyproject.toml:66-66](). |

Sources: [core/wren/pyproject.toml:5-75](), [core/wren/README.md:1-33](), [core/wren/src/wren/cli.py:1-14]()

---

### System Integration: Natural Language to Executed Code

The following diagram illustrates how `wrenai` bridges the gap between a user's natural language intent and the final executed code on a physical database, associating high-level actions with internal code entities.

**Diagram: NL-to-SQL Execution Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserQuestion(NL)"]
        B["wren_memory_fetch(wren.cli)"]
        C["AIAgent/LLM"]
    end

    subgraph "CodeEntitySpace"
        D["WrenEngine(engine.py)"]
        E["cte_rewriter.py"]
        F["ConnectorABC(connector/base.py)"]
        P["expand_profile_secrets(profile.py)"]
    end

    subgraph "DatabaseSpace"
        G["PhysicalSQL(e.g.Snowflake/BigQuery)"]
        H["pyarrow.Table/ResultSet"]
    end

    A --> B
    B -->|"SemanticContext"| C
    C -->|"MDL-compliantSQL"| D
    D --> P
    P -->|"ResolvedCredentials"| F
    D --> E
    E -->|"Dialect-SpecificSQL"| F
    F --> G
    G --> H
    H --> D
```
Sources: [core/wren/src/wren/cli.py:197-210](), [core/wren/src/wren/profile.py:122-131](), [docs/core/reference/cli.md:3-30]()

---

### Project and Context Management

`wrenai` manages the lifecycle of a Wren project through a structured directory format containing `wren_project.yml`, `models/`, and `views/` [core/wren/README.md:37-44](). The `wren context` command group handles initialization and compilation of these YAML assets into a deployable `target/mdl.json` manifest [core/wren/README.md:89-95](). Project discovery is handled by `discover_project_path` which walks up the directory tree [core/wren/src/wren/cli.py:28-33]().

For details, see [Project and Context Management](#4.2).

Sources: [core/wren/README.md:37-95](), [core/wren/src/wren/cli.py:28-33]()

---

### CLI Commands Reference

The `wren` CLI provides a suite of tools for querying, debugging, and managing AI agent skills. Key commands include `wren query` for execution, `wren dry-plan` for transpilation, and `wren memory` for semantic search [docs/core/reference/cli.md:1-131](). It also includes `wren serve mcp` to expose the project to AI clients via the Model Context Protocol [core/wren/README.md:165-172](). The CLI is implemented using `typer` [core/wren/src/wren/cli.py:10-14]().

For details, see [CLI Commands Reference](#4.1).

Sources: [core/wren/src/wren/cli.py:10-14](), [docs/core/reference/cli.md:1-131]()

---

### Data Source Connectors

The SDK utilizes a pluggable connector architecture defined by the `ConnectorABC` interface. This allows `wrenai` to execute queries against backends including PostgreSQL, MySQL, BigQuery, Snowflake, ClickHouse, and Trino [core/wren/pyproject.toml:50-62](). Connection information is normalized to handle both flat and nested properties formats [core/wren/src/wren/cli.py:65-75]().

For details, see [Data Source Connectors](#4.3).

Sources: [core/wren/pyproject.toml:50-62](), [core/wren/src/wren/cli.py:65-75]()

---

### CTE Rewriter and Query Engine

To ensure governed execution, `wrenai` employs a `cte_rewriter.py` pipeline. This component expands high-level MDL models into Common Table Expressions (CTEs), ensuring that business logic and relationships are correctly injected into the final SQL statement [core/wren/pyproject.toml:25-27](). The `WrenEngine` orchestrates this by loading the manifest and applying dialect-specific transformations [core/wren/src/wren/cli.py:197-205]().

For details, see [CTE Rewriter and Query Engine](#4.4).

Sources: [core/wren/pyproject.toml:25-27](), [core/wren/src/wren/cli.py:197-205]()

---

### Memory System

The memory system provides a semantic layer for AI agents. It uses LanceDB to index the MDL schema and NL-SQL pairs stored in `knowledge/sql/` [docs/core/reference/cli.md:131-135](). It features a hybrid retrieval strategy that automatically switches between full-text descriptions and vector search based on a character threshold [docs/core/reference/cli.md:153-167](). Heavy dependencies like `torch` and `lancedb` are lazily loaded to keep the CLI lightweight for non-memory commands [core/wren/tests/test_cli_memory_detection.py:32-37]().

**Diagram: Memory Subsystem Components**
```mermaid
graph LR
    subgraph "Input"
        MDL["target/mdl.json"]
        SQL["knowledge/sql/*.md"]
    end

    subgraph "wrenai.memory"
        IDX["schema_indexer.py"]
        EMB["embeddings.py"]
        STR["MemoryStore(store.py)"]
    end

    subgraph "Storage"
        LDB["LanceDB(~/.wren/memory/)"]
    end

    MDL --> IDX
    IDX --> STR
    SQL --> STR
    STR --> EMB
    EMB --> STR
    STR --> LDB
```
Sources: [core/wren/src/wren/cli.py:16-17](), [docs/core/reference/cli.md:131-151](), [core/wren/pyproject.toml:63-63]()

For details, see [Memory System](#4.5).

Sources: [core/wren/pyproject.toml:63-63](), [docs/core/reference/cli.md:131-167]()

---

### Profiles and Wren Cloud

Connection credentials and environment-specific settings are managed through `profiles.yml` [core/wren/README.md:182-185](). The CLI supports adding profiles via a browser-based UI, interactive prompts, or file imports [core/wren/README.md:76-87](). It supports environment variable expansion (e.g., `${VAR}`) via `python-dotenv` [core/wren/pyproject.toml:37-39](). Secrets are resolved at connection time by `expand_profile_secrets` [core/wren/src/wren/profile.py:3-7]().

For details, see [Profiles and Wren Cloud](#4.6).

Sources: [core/wren/pyproject.toml:37-39](), [core/wren/src/wren/profile.py:3-7]()

---

### GenBI: Build and Deploy Dashboards

The GenBI system allows users to transform a semantic layer into shareable web applications. The `wren genbi` command group supports building, previewing, and deploying these apps to providers like Vercel or Cloudflare Pages [core/wren/README.md:146-163](). It manages deployment tokens via environment variables to prevent leaking secrets in CLI flags [core/wren/README.md:160-161]().

For details, see [GenBI: Build and Deploy Dashboards](#4.7).

Sources: [core/wren/README.md:146-163]()

---

# Page: CLI Commands Reference

# CLI Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/docs/cli.md](core/wren/docs/cli.md)
- [core/wren/src/wren/_json_values.py](core/wren/src/wren/_json_values.py)
- [core/wren/src/wren/cli.py](core/wren/src/wren/cli.py)
- [core/wren/src/wren/serve_cli.py](core/wren/src/wren/serve_cli.py)
- [core/wren/tests/unit/test_cli_output.py](core/wren/tests/unit/test_cli_output.py)
- [core/wren/tests/unit/test_json_values.py](core/wren/tests/unit/test_json_values.py)
- [docs/core/reference/cli.md](docs/core/reference/cli.md)
- [docs/core/reference/operational.md](docs/core/reference/operational.md)

</details>



## Purpose and Scope

The Wren CLI (`wren`) is the primary interface for managing the WrenAI semantic layer. It provides tools for executing governed SQL queries, managing connection profiles, building semantic contexts (MDL), and interacting with the LanceDB-backed memory system. It is designed to be used both by human operators and by AI coding agents through a "discovery stub" architecture that prevents version drift between agent instructions and the installed CLI [core/wren/README.md:1-31]().

## CLI Architecture and Data Flow

The CLI acts as a Python wrapper around the `wren-core-py` bindings, which in turn interface with the Rust-based semantic engine (`wren-core`).

### Query Execution Flow
```mermaid
flowchart TD
    User["User/Agent Command"] --> CLI["wren/cli.py"]
    CLI --> Profile["wren/profile.py: expand_profile_secrets"]
    Profile --> Engine["wren/engine.py: WrenEngine"]
    Engine --> Rewriter["wren/cte_rewriter.py: CteRewriter"]
    Rewriter --> CorePy["wren-core-py: transform_sql"]
    CorePy --> CoreRust["wren-core: ModelAnalyzeRule"]
    CoreRust --> Connector["wren/connector/: ConnectorABC"]
    Connector --> DB[("Target Database")]
    DB --> Result["SQL Result Set"]
    Result --> CLI
    CLI --> Output["Table/CSV/JSON Output"]
```
Sources: [core/wren/src/wren/cli.py:197-220](), [core/wren/src/wren/profile.py:122-132](), [core/wren/README.md:9-10]()

## Core Execution Commands

### `wren query` (Default)
Executes a SQL query against the modeled semantic layer. If no subcommand is provided, `wren` defaults to `query` [docs/core/reference/cli.md:3-5]().

| Flag | Description | Default |
|------|-------------|---------|
| `--sql` | The SQL query to execute. | Required |
| `--output` | Output format: `table`, `csv`, `json`. | `table` |
| `--limit` | Row limit for the result set. | None |
| `--mdl` | Path to a specific `mdl.json` file or base64 string. | Auto-discovered |

**Example:**
```bash
wren query --sql 'SELECT customer_name, total_revenue FROM "customers" LIMIT 5' --output json
```
Sources: [docs/core/reference/cli.md:5-21](), [core/wren/src/wren/cli.py:14-17](), [core/wren/src/wren/cli.py:46-62]()

### `wren dry-plan`
Translates MDL-compliant SQL into the native dialect of the target data source without executing it. This command does not require an active database connection if the `--datasource` flag is provided [docs/core/reference/cli.md:23-30]().

**Example:**
```bash
wren dry-plan --sql 'SELECT * FROM "orders"' --datasource postgres
```
Sources: [docs/core/reference/cli.md:23-30](), [core/wren/src/wren/cli.py:185-195]()

### `wren dry-run`
Validates SQL against the live database without returning rows. It prints `OK` on success or an error reason on failure [docs/core/reference/cli.md:32-42]().

Sources: [docs/core/reference/cli.md:32-42](), [core/wren/src/wren/cli.py:222-235]()

---

## Context and Project Management

Managed via the `wren context` sub-app, these commands handle the lifecycle of a Wren project (YAML files to compiled MDL) [core/wren/src/wren/cli.py:12]().

### Context Commands
*   `wren context init`: Scaffolds a new project structure (`models/`, `views/`, `wren_project.yml`) [core/wren/README.md:37-42]().
*   `wren context build`: Compiles YAML definitions into the `target/mdl.json` manifest used by the engine [core/wren/README.md:89-95]().
*   `wren context upgrade`: Upgrades a project to the latest layout (e.g., `schema_version: 5`), creating the `knowledge/` skeleton [docs/core/reference/cli.md:99-108]().
*   `wren context import dbt`: Generates MDL from dbt `manifest.json` and `catalog.json` artifacts [docs/core/reference/cli.md:86-95]().
*   `wren context show`: Displays the current semantic models and their metadata [core/wren/src/wren/ask_templates/guided.md.tmpl:5]().

Sources: [docs/core/reference/cli.md:86-95](), [core/wren/src/wren/cli.py:12-14](), [core/wren/README.md:37-95](), [core/wren/src/wren/osi.py:1-21]()

---

## Profile Management

Profiles store connection credentials in `~/.wren/profiles.yml` [core/wren/src/wren/profile.py:21-22](). Secrets are stored as `${VAR}` placeholders and resolved at connection time via `expand_profile_secrets` [core/wren/src/wren/profile.py:122-132]().

### `wren profile add`
Adds a new connection profile. Supports several modes:
1.  `--ui`: Opens a browser-based form (requires `wrenai[ui]`) [core/wren/README.md:79-80]().
2.  `--interactive`: Guided terminal prompts [core/wren/README.md:82-83]().
3.  `--from-file`: Imports from an existing connection file [core/wren/README.md:85-87]().

### `wren profile import dbt`
Imports the active dbt target from `profiles.yml` into Wren profiles [docs/core/reference/cli.md:75-84]().

**Example:**
```bash
wren profile add my-db --ui
```
Sources: [core/wren/src/wren/profile.py:1-40](), [core/wren/README.md:182-189](), [docs/core/reference/cli.md:75-84](), [core/wren/src/wren/dbt.py:104-106]()

---

## Memory System Commands

The memory system uses LanceDB for semantic retrieval of schema items and past NL-SQL pairs.

### Memory Data Flow
```mermaid
flowchart LR
    MDL["mdl.json"] --> Index["wren memory index"]
    Index --> LanceDB[("LanceDB: ~/.wren/memory/")]
    Query["NL Question"] --> Fetch["wren memory fetch"]
    Fetch --> Search{"Strategy?"}
    Search -->|Small Schema| FullText["Full Plain Text"]
    Search -->|Large Schema| Vector["Vector Search"]
    Vector --> LanceDB
    FullText --> MDL
```
Sources: [docs/core/reference/cli.md:131-167](), [docs/core/reference/cli.md:75-85]()

### Commands
*   `wren memory index`: Builds the semantic index from schema items and `knowledge/sql/*.md` pairs [docs/core/reference/cli.md:171-181]().
*   `wren memory fetch -q <query>`: Retrieves relevant schema context for an LLM. Automatically switches between full-text and vector search at a 30,000 character threshold [docs/core/reference/cli.md:148-167]().
*   `wren memory store --nl "..." --sql "..."`: Saves a natural-language-to-SQL pair into `knowledge/sql/` [docs/core/reference/cli.md:170-171]().
*   `wren memory watch`: Polls `target/mdl.json` and `knowledge/sql/*.md` for changes and auto-reindexes [docs/core/reference/cli.md:183-194]().
*   `wren memory recall`: Retrieves similar past queries from the index [docs/core/reference/cli.md:142]().
*   `wren memory forget`: Removes specific entries from the memory index.
*   `wren memory list`: Lists stored NL-SQL pairs.
*   `wren memory dump/load`: Exports and imports the memory state.

Sources: [docs/core/reference/cli.md:131-203](), [core/wren/src/wren/cli.py:136-151]()

---

## Pre-Aggregation Queries (Cubes)

Cubes allow structured aggregation queries without manual `GROUP BY` SQL [core/wren/README.md:107-109]().

*   `wren cube list`: Lists defined cubes [core/wren/README.md:111]().
*   `wren cube describe <name>`: Shows dimensions and measures of a cube [core/wren/README.md:112]().
*   `wren cube query`: Executes a structured query using `--measures`, `--dimensions`, and `--time-dimension` [core/wren/README.md:113-114]().

**Example:**
```bash
wren cube query --cube revenue --measures total --time-dimension "order_date:month"
```
Sources: [core/wren/README.md:107-120](), [core/wren/src/wren/cube_cli.py:1-20]()

---

## Agent Skills and AI Interface

### `wren skills`
Manages the agent workflow guides [docs/core/get_started/quickstart.md:24]().
*   `wren skills list`: Lists available workflow guides [core/wren/src/wren/ask_templates/guided.md.tmpl:13]().
*   `wren skills get <name>`: Fetches a specific guide for an AI agent [core/wren/src/wren/ask_templates/guided.md.tmpl:14]().

### `wren ask`
Provides a natural language interface for generating SQL and project instructions [core/wren/src/wren/ask_cli.py:1-10]().
*   `--guided`: Multi-step interactive workflow based on `guided.md.tmpl` [core/wren/src/wren/ask_templates/guided.md.tmpl:1-21]().
*   `--direct`: Single-shot generation from prompt using `direct.md.tmpl` [core/wren/src/wren/ask_templates/direct.md.tmpl:1-4]().

Sources: [core/wren/src/wren/ask_cli.py:1-15](), [core/wren/src/wren/ask.py:1-20](), [core/wren/tests/unit/test_ask_cli.py:28-48]()

---

## GenBI and Serving

### `wren genbi`
Facilitates building and deploying browser-side dashboards [core/wren/README.md:146-151]().
*   `wren genbi build`: Generates build instructions for an agent [core/wren/README.md:152]().
*   `wren genbi preview`: Local preview of the generated dashboard.
*   `wren genbi register`: Records the agent-authored app [core/wren/README.md:154]().
*   `wren genbi verify`: Preflight checks for files and data [core/wren/README.md:155]().
*   `wren genbi deploy`: Ships the app to Vercel or Cloudflare [core/wren/README.md:157]().
*   `wren genbi open`: Opens the deployed or registered app [core/wren/README.md:156]().

### `wren serve`
Exposes the Wren project via standard protocols [core/wren/README.md:165-168]().
*   `wren serve mcp`: Starts an MCP (Model Context Protocol) server for AI clients [core/wren/README.md:169-172]().

Sources: [core/wren/README.md:146-178](), [core/wren/src/wren/cli.py:1-10]()

---

## Utility and Documentation

### `wren docs connection-info <datasource>`
Prints the required and optional connection fields for a specific data source [docs/core/reference/cli.md:117-125]().

### `wren profile list/switch/remove/debug`
Commands for managing and troubleshooting connection profiles [core/wren/README.md:187-190](). `wren profile debug` allows testing connectivity without exposing secrets [core/wren/src/wren/profile.py:5-7]().

Sources: [docs/core/reference/cli.md:115-128](), [core/wren/src/wren/profile.py:1-40](), [core/wren/src/wren/docs_cli.py:1-10]()

---

# Page: Project and Context Management

# Project and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/src/wren/context.py](core/wren/src/wren/context.py)
- [core/wren/src/wren/context_cli.py](core/wren/src/wren/context_cli.py)
- [core/wren/tests/unit/test_context.py](core/wren/tests/unit/test_context.py)
- [core/wren/tests/unit/test_context_cli.py](core/wren/tests/unit/test_context_cli.py)
- [core/wren/tests/unit/test_convert_mdl.py](core/wren/tests/unit/test_convert_mdl.py)
- [docs/core/guides/model.md](docs/core/guides/model.md)
- [docs/core/guides/refine.md](docs/core/guides/refine.md)

</details>



## Purpose and Scope

WrenAI manages semantic context through a structured project layout that separates version-controlled model definitions from runtime connection profiles. This page provides a high-level overview of the project directory structure, schema version layouts (`v1` through `v5`), the context compilation lifecycle (`build`, `validate`, `show`, `upgrade`), and the context compilation engine. 

For deep technical details on external interchange paths—such as Apache Ossie (OSI) import/export via `core/wren/src/wren/osi.py`, dbt manifest imports via `core/wren/src/wren/dbt.py`, and OpenMetadata catalog ingestion—see [Importing and Exporting: Ossie, dbt, OpenMetadata](#4.2.1).

Sources: `core/wren/src/wren/context.py:1-20](), [core/wren/src/wren/context_cli.py:11-24]()

---

## Project Structure and Layout

A Wren project follows a directory-based layout designed for Git-backed version control. It is anchored by a root configuration file (`wren_project.yml`) and organizes semantic definitions across dedicated subdirectories (`models/`, `views/`, `cubes/`, and `knowledge/`).

### Key Files and Directories

| File / Directory | Purpose | Code Reference |
| :--- | :--- | :--- |
| `wren_project.yml` | Project metadata, namespace configuration, schema version, and data source bindings. | `core/wren/src/wren/context.py:17-19]() |
| `models/` | Subdirectories per model containing `metadata.yml` and optional `ref_sql.sql`. | `core/wren/src/wren/context.py:110-179]()` |
| `relationships.yml` | Global relationship definitions and join constraints between models. | `core/wren/src/wren/context.py:155-195]()` |
| `views/` | Logic for virtual tables, holding `metadata.yml` and `sql.yml` or inline statements. | `core/wren/src/wren/context.py:196-210]()` |
| `cubes/` | Multi-dimensional pre-aggregation definitions for governed analytics. | `core/wren/src/wren/context.py:21-25]()` |
| `knowledge/` | Natural language business rules (`knowledge/rules/`) and saved SQL pairs (`knowledge/sql/`). | `core/wren/src/wren/context.py:47-50]()` |
| `target/mdl.json` | The compiled, single-file Modeling Definition Language (MDL) JSON manifest consumed by `wren-core`. | `core/wren/src/wren/context.py:18-19]()` |

Sources: `core/wren/src/wren/context.py:14-50](), [docs/core/guides/model.md:9-15]()

---

## Schema Versions (v1–v5 Layouts)

Wren projects evolve through structured schema versions (`schema_version: 1` through `5` in `wren_project.yml`). These versions define how models, views, and business context files are discovered and parsed.

- **v1–v2**: Legacy flat structures where models were defined inline or in single-file JSON manifests.
- **v3–v4**: Introduced directory-per-model layouts (`models/<name>/metadata.yml`), composite primary keys, and split SQL files (`ref_sql.sql`).
- **v5**: The current native layout incorporating decentralized knowledge organization under `knowledge/rules/` and `knowledge/sql/`, replacing legacy top-level instruction files.

Sources: `core/wren/src/wren/context.py:171-180](), [core/wren/src/wren/context.py:102-190]()

---

## Context Compilation Engine and Lifecycle

The management of context relies on a deterministic lifecycle managed via the `wren context` CLI sub-app (`core/wren/src/wren/context_cli.py`).

```mermaid
graph TD
    subgraph "Natural Language & Authoring Space"
        A1["User Edit: models/orders/metadata.yml"]
        A2["User Edit: knowledge/rules/revenue.md"]
    end

    subgraph "Code Entity Space: wren_context"
        B1["wren context validate\n[core/wren/src/wren/context.py: validate_project]"]
        B2["wren context build\n[core/wren/src/wren/context.py: build_manifest]"]
        B3["Key Conversion\n[core/wren/src/wren/context.py: _convert_keys]"]
    end

    subgraph "Target Artifact Space"
        C1["Compiled Manifest\ntarget/mdl.json"]
    end

    A1 --> B1
    A2 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> C1
```
Sources: `core/wren/src/wren/context_cli.py:11-24](), [core/wren/src/wren/context.py:1-28]()

### Lifecycle Operations

1. **Initialization (`wren context init`)**: Scaffolds a blank project directory, a native v5 layout, or converts existing MDL JSON manifests (`convert_mdl_to_project`) into YAML structures.
2. **Validation (`wren context validate`)**: Inspects project files against the declared `schema_version` via `require_schema_version`, reporting syntax or structural malformations.
3. **Compilation (`wren context build`)**: Reads distributed YAML files, converts snake_case keys to camelCase using `_convert_keys`, packs external SQL files, and serializes the result into `target/mdl.json`.
4. **Inspection and Upgrades (`wren context show`, `wren context upgrade`)**: Displays loaded semantic components and plans or executes layout version migrations.

Sources: `core/wren/src/wren/context_cli.py:72-184](), [core/wren/src/wren/context.py:1-45]()

---

## External Interchange

Project context can be synchronized, imported, or exported across third-party tools. 

For complete details on importing and exporting pipelines—including Apache Ossie (OSI) definitions (`core/wren/src/wren/osi.py`), dbt `manifest.json` and `catalog.json` adapters (`core/wren/src/wren/dbt.py`), and OpenMetadata catalog integration via `wren context import`—see [Importing and Exporting: Ossie, dbt, OpenMetadata](#4.2.1).

Sources: `core/wren/src/wren/context_cli.py:72-184](), [core/wren/src/wren/context.py:180-210]()

---

# Page: Importing and Exporting: Ossie, dbt, OpenMetadata

# Importing and Exporting: Ossie, dbt, OpenMetadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/.claude/CLAUDE.md](core/wren/.claude/CLAUDE.md)
- [core/wren/src/wren/dbt.py](core/wren/src/wren/dbt.py)
- [core/wren/src/wren/openmetadata.py](core/wren/src/wren/openmetadata.py)
- [core/wren/src/wren/ossie.py](core/wren/src/wren/ossie.py)
- [core/wren/src/wren/skills_content/generate-mdl/SKILL.md](core/wren/src/wren/skills_content/generate-mdl/SKILL.md)
- [core/wren/tests/fixtures/dbt/quoted_columns/README.md](core/wren/tests/fixtures/dbt/quoted_columns/README.md)
- [core/wren/tests/fixtures/dbt/quoted_columns/catalog.json](core/wren/tests/fixtures/dbt/quoted_columns/catalog.json)
- [core/wren/tests/fixtures/dbt/quoted_columns/manifest.json](core/wren/tests/fixtures/dbt/quoted_columns/manifest.json)
- [core/wren/tests/fixtures/dbt/quoted_columns/run_results.json](core/wren/tests/fixtures/dbt/quoted_columns/run_results.json)
- [core/wren/tests/fixtures/openmetadata/README.md](core/wren/tests/fixtures/openmetadata/README.md)
- [core/wren/tests/fixtures/openmetadata/database_service.json](core/wren/tests/fixtures/openmetadata/database_service.json)
- [core/wren/tests/fixtures/openmetadata/system_version.json](core/wren/tests/fixtures/openmetadata/system_version.json)
- [core/wren/tests/fixtures/openmetadata/tables_page_1.json](core/wren/tests/fixtures/openmetadata/tables_page_1.json)
- [core/wren/tests/fixtures/openmetadata/tables_page_2.json](core/wren/tests/fixtures/openmetadata/tables_page_2.json)
- [core/wren/tests/fixtures/ossie/minimal.yaml](core/wren/tests/fixtures/ossie/minimal.yaml)
- [core/wren/tests/fixtures/ossie/multi_semantic_model.yaml](core/wren/tests/fixtures/ossie/multi_semantic_model.yaml)
- [core/wren/tests/fixtures/ossie/ref_sql_source.yaml](core/wren/tests/fixtures/ossie/ref_sql_source.yaml)
- [core/wren/tests/fixtures/ossie/tpcds_full.yaml](core/wren/tests/fixtures/ossie/tpcds_full.yaml)
- [core/wren/tests/unit/test_dbt.py](core/wren/tests/unit/test_dbt.py)
- [core/wren/tests/unit/test_openmetadata.py](core/wren/tests/unit/test_openmetadata.py)
- [core/wren/tests/unit/test_ossie.py](core/wren/tests/unit/test_ossie.py)
- [docs/core/README.md](docs/core/README.md)
- [docs/core/guides/dbt-integration.md](docs/core/guides/dbt-integration.md)
- [docs/core/guides/manage_project.md](docs/core/guides/manage_project.md)
- [docs/core/guides/openmetadata-integration.md](docs/core/guides/openmetadata-integration.md)
- [docs/core/guides/ossie.md](docs/core/guides/ossie.md)

</details>



## Purpose and Scope
This document details the external interchange pathways supported by WrenAI for importing and exporting semantic metadata and catalog definitions. WrenAI serves as an open context layer, enabling bidirectional synchronization with standard industry specifications: Apache Ossie (formerly OSI), dbt core artifacts (`manifest.json`, `catalog.json`), and OpenMetadata catalogs. These pathways feed or extract from WrenAI's internal Semantic Model Definition (MDL) layer.

---

## 1. Apache Ossie (OSI) Import and Export (`ossie.py`)

Apache Ossie is a vendor-neutral semantic model specification. The engine uses `core/wren/src/wren/ossie.py` to translate Ossie YAML/JSON payloads into Wren MDL manifests and vice versa [core/wren/src/wren/ossie.py:1-7].

### Spec Versions and Layouts
Two document versions are supported [core/wren/src/wren/ossie.py:48-50, docs/core/guides/ossie.md:28-32]:
- **`0.1.1`**: Released specification utilizing a `semantic_model: [...]` wrapper list.
- **`0.2.0.dev0`**: Draft layout featuring document root definitions (`name`, `datasets`, `relationships`, `metrics`) and `datatype` enums on fields.

### Key Classes and Functions
- `WrenConfig`: Dataclass aggregating configuration resolved from vendor blocks, specifying `dialect`, `metrics_mode`, `default_semantic_model`, `column_types`, and `primary_key_pick` [core/wren/src/wren/ossie.py:84-104].
- `parse_ossie()`: Reads YAML or JSON structures based on file suffixes [core/wren/src/wren/ossie.py:109-114].
- `select_semantic_model()`: Resolves a single model from multi-model files using explicit names, root configuration, or fallback logic [core/wren/src/wren/ossie.py:148-182].
- `_extract_wren_block()`: Parses custom extensions under `custom_extensions: [{vendor_name: "WREN", data: "..."}]` [core/wren/src/wren/ossie.py:121-145].

### CLI Usage
```bash
# Build target/mdl.json from Ossie without persistence
wren context build --from-ossie semantic_model.yaml --data-source postgres

# Import Ossie file as a native wren project
wren context import ossie --file semantic_model.yaml --data-source postgres --path my_project

# Export native Wren MDL to Ossie spec
wren context export ossie --output semantic_model.yaml
```

Diagram: Ossie Interchange Architecture
```mermaid
graph TD
    A["Ossie YAML/JSON File"] -->|parse_ossie| B[parse_ossie]
    B -->|select_semantic_model| C[_extract_wren_block]
    C -->|WrenConfig Resolution| D[WrenConfig]
    D -->|build_manifest_from_ossie| E["target/mdl.json"]
    E -->|export_ossie_from_manifest| F["Ossie Export File"]
```
Sources: `core/wren/src/wren/ossie.py:1-114`, `core/wren/tests/unit/test_ossie.py:44-54`, `docs/core/guides/ossie.md:9-18`

---

## 2. dbt Manifest and Profile Import (`dbt.py`)

WrenAI imports models, dependencies, relationships, and connection profiles directly from dbt projects via `core/wren/src/wren/dbt.py` [core/wren/src/wren/dbt.py:1-12].

### Key Classes and Structures
- `DbtTarget`: Resolved dbt profile configuration holding project directories, adapter types, and datasource mappings [core/wren/src/wren/dbt.py:69-82].
- `DbtArtifacts`: Holds loaded contents of `manifest.json`, `catalog.json`, `run_results.json`, and compiled SQL paths [core/wren/src/wren/dbt.py:84-94].
- `DbtProjectImport`: Summary metrics of imported assets including model and source counts [core/wren/src/wren/dbt.py:96-106].

### Core Resolution Logic
- `map_dbt_adapter_to_wren()`: Translates dbt adapter names (e.g., `duckdb`, `snowflake`, `sqlserver`) to Wren's native datasource vocabulary [core/wren/src/wren/dbt.py:113-123].
- `resolve_env_vars()`: Recursively processes `{{ env_var('VAR', 'default') }}` expressions inside dbt YAML configurations [core/wren/src/wren/dbt.py:125-148].
- `resolve_dbt_target()`: Validates `dbt_project.yml` and `profiles.yml` targets [core/wren/src/wren/dbt.py:190-218].

### CLI Usage
```bash
wren context import dbt --project-dir ./my_dbt_project --profile jaffle_shop --target dev
```
Sources: `core/wren/src/wren/dbt.py:1-106`, `core/wren/tests/unit/test_dbt.py:14-29`

---

## 3. OpenMetadata Catalog Import (`openmetadata.py`)

The OpenMetadata integration (`core/wren/src/wren/openmetadata.py`) connects to an OpenMetadata REST API endpoint, traverses database schemas using pagination cursors, and translates catalog metadata into Wren MDL models.

### Key Components
- `OpenMetadataClient`: Handles authenticated API sessions, version checks against supported servers (e.g., `2.0.5`), and endpoint paging (`/api/v1/tables` with `after` cursors) [core/wren/tests/unit/test_openmetadata.py:52-73, 177-191].
- `OpenMetadataSelection`: Filters entities by service name, database, schema, and specific table lists [core/wren/tests/unit/test_openmetadata.py:83-85].
- Fully Qualified Name (FQN) Helpers: `split_fqn()` and `build_fqn()` manage complex dotted and quoted database namespaces [core/wren/tests/unit/test_openmetadata.py:145-155].
- `map_service_type_to_wren()`: Converts service types (e.g., `Postgres` $\to$ `postgres`, `MariaDB` $\to$ `mysql`) [core/wren/tests/unit/test_openmetadata.py:156-160].

### CLI Usage
```bash
wren context import openmetadata --host http://localhost:8585 --token <jwt> --service shop_pg --database shop --schema shop --path ./my_project
```

Diagram: OpenMetadata Catalog to Wren Project Flow
```mermaid
graph TD
    A["OpenMetadata Server API"] -->|OpenMetadataClient.list_tables| B[OpenMetadataClient]
    B -->|Pagination Cursor after| C[split_fqn]
    C -->|map_service_type_to_wren| D[OpenMetadataSelection]
    D -->|import_openmetadata_project| E["Wren MDL Project Files"]
```
Sources: `core/wren/src/wren/openmetadata.py:1-30`, `core/wren/tests/unit/test_openmetadata.py:19-115`

---

## 4. Test Fixtures and Verification

Interchange pathways are verified through comprehensive test suites utilizing recorded and synthetic fixtures:

- **Ossie Fixtures**: Located under `core/wren/tests/fixtures/ossie/` (e.g., `minimal.yaml`, `tpcds_full.yaml`), tested via `core/wren/tests/unit/test_ossie.py` [core/wren/tests/unit/test_ossie.py:34-38].
- **dbt Fixtures**: Located under `core/wren/tests/fixtures/dbt/` (e.g., `quoted_columns/`), exercising manifest parsing, catalog metadata mapping, and run results verification [core/wren/tests/unit/test_dbt.py:32-89].
- **OpenMetadata Fixtures**: Located under `core/wren/tests/fixtures/openmetadata/` (`system_version.json`, `database_service.json`, `tables_page_1.json`, `tables_page_2.json`), replayed via `RecordedSession` mocks in `core/wren/tests/unit/test_openmetadata.py` [core/wren/tests/fixtures/openmetadata/README.md:1-24, core/wren/tests/unit/test_openmetadata.py:52-73].

Sources: `core/wren/tests/unit/test_ossie.py:32-38`, `core/wren/tests/unit/test_dbt.py:32-90`, `core/wren/tests/unit/test_openmetadata.py:38-74`, `core/wren/tests/fixtures/openmetadata/README.md:1-24`

---

# Page: Data Source Connectors

# Data Source Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/docs/connections.md](core/wren/docs/connections.md)
- [core/wren/src/wren/connector/athena.py](core/wren/src/wren/connector/athena.py)
- [core/wren/src/wren/connector/base.py](core/wren/src/wren/connector/base.py)
- [core/wren/src/wren/connector/bigquery.py](core/wren/src/wren/connector/bigquery.py)
- [core/wren/src/wren/connector/canner.py](core/wren/src/wren/connector/canner.py)
- [core/wren/src/wren/connector/clickhouse.py](core/wren/src/wren/connector/clickhouse.py)
- [core/wren/src/wren/connector/databricks.py](core/wren/src/wren/connector/databricks.py)
- [core/wren/src/wren/connector/datafusion.py](core/wren/src/wren/connector/datafusion.py)
- [core/wren/src/wren/connector/duckdb.py](core/wren/src/wren/connector/duckdb.py)
- [core/wren/src/wren/connector/mssql.py](core/wren/src/wren/connector/mssql.py)
- [core/wren/src/wren/connector/oracle.py](core/wren/src/wren/connector/oracle.py)
- [core/wren/src/wren/connector/redshift.py](core/wren/src/wren/connector/redshift.py)
- [core/wren/src/wren/connector/trino.py](core/wren/src/wren/connector/trino.py)
- [core/wren/src/wren/model/__init__.py](core/wren/src/wren/model/__init__.py)
- [core/wren/src/wren/model/data_source.py](core/wren/src/wren/model/data_source.py)
- [core/wren/src/wren/model/field_registry.py](core/wren/src/wren/model/field_registry.py)
- [core/wren/tests/unit/test_bigquery_adc.py](core/wren/tests/unit/test_bigquery_adc.py)
- [core/wren/tests/unit/test_bigquery_semicolon.py](core/wren/tests/unit/test_bigquery_semicolon.py)
- [core/wren/tests/unit/test_canner_semicolon.py](core/wren/tests/unit/test_canner_semicolon.py)
- [core/wren/tests/unit/test_clickhouse_helpers.py](core/wren/tests/unit/test_clickhouse_helpers.py)
- [core/wren/tests/unit/test_databricks_semicolon.py](core/wren/tests/unit/test_databricks_semicolon.py)
- [core/wren/tests/unit/test_datafusion_semicolon.py](core/wren/tests/unit/test_datafusion_semicolon.py)
- [core/wren/tests/unit/test_duckdb_concurrency.py](core/wren/tests/unit/test_duckdb_concurrency.py)
- [core/wren/tests/unit/test_duckdb_file_listing.py](core/wren/tests/unit/test_duckdb_file_listing.py)
- [core/wren/tests/unit/test_duckdb_semicolon_unlimited.py](core/wren/tests/unit/test_duckdb_semicolon_unlimited.py)
- [core/wren/tests/unit/test_mssql_connection.py](core/wren/tests/unit/test_mssql_connection.py)
- [core/wren/tests/unit/test_oracle_semicolon.py](core/wren/tests/unit/test_oracle_semicolon.py)
- [core/wren/tests/unit/test_redshift_semicolon.py](core/wren/tests/unit/test_redshift_semicolon.py)
- [core/wren/tests/unit/test_trino_semicolon_unlimited.py](core/wren/tests/unit/test_trino_semicolon_unlimited.py)
- [docs/core/guides/connect.md](docs/core/guides/connect.md)

</details>



## Purpose and Scope

The Data Source Connector system provides a unified execution interface for WrenAI to interact with diverse relational databases, data warehouses, and object-store file formats. It abstracts the complexities of connection management, query execution, and dialect-specific behaviors into a consistent Python API that returns results as Apache Arrow tables (`pyarrow.Table`).

Key responsibilities and architectural components include:
- **Unified Abstract Interface**: Providing `ConnectorABC` defining `query`, `dry_run`, and `close` contracts across all backends [core/wren/src/wren/connector/base.py:8-19]().
- **Model Validation & Connection Management**: Utilizing Pydantic models inheriting from base connection classes to validate connection parameters, credentials, and timeouts [core/wren/src/wren/model/data_source.py:40-61]().
- **Native Driver Integration**: Employing performance-optimized native drivers (such as `psycopg`, `clickhouse-connect`, `pyodbc`, and `duckdb`) while bypassing bulky translation frameworks where possible.
- **Query Rewriting & Safety**: Handling statement timeouts, case-insensitive file discovery, concurrency locking, and semicolon/limit normalization [core/wren/src/wren/connector/duckdb.py:53-118](), [core/wren/src/wren/connector/mssql.py:32-79]().

Sources: [core/wren/src/wren/connector/base.py:1-20](), [core/wren/src/wren/model/data_source.py:40-61]()

## Core Architecture

The connector system utilizes a factory pattern where a `DataSource` enum identifies the backend, and a connector factory dynamically imports and instantiates the matching implementation module [core/wren/src/wren/connector/factory.py:6-66]().

### Connector Interface (`ConnectorABC`)

All concrete connectors must subclass `ConnectorABC` and implement the core execution methods:

| Method | Signature | Description |
|--------|-----------|-------------|
| `query` | `(sql: str, limit: int | None) -> pa.Table` | Executes `sql` and returns results as a PyArrow Table. Applies outer subquery wrapping for `LIMIT` pushdown when requested [core/wren/src/wren/connector/duckdb.py:80-103](), [core/wren/src/wren/connector/bigquery.py:10-25](). |
| `dry_run` | `(sql: str) -> None` | Validates `sql` syntax and schema against the remote backend using execution safety checks (e.g., `LIMIT 0` subquery wrapping) without fetching rows or triggering side effects [core/wren/src/wren/connector/duckdb.py:104-118](). |
| `close` | `() -> None` | Safely tears down the underlying client or session connection [core/wren/src/wren/connector/bigquery.py:79-84](). |

Sources: [core/wren/src/wren/connector/base.py:8-19](), [core/wren/src/wren/connector/duckdb.py:80-118]()

### Connector Factory Data Flow

The diagram below maps natural language requests and factory invocation calls to specific code entities within `wren.connector` during connector instantiation.

```mermaid
graph TD
    "UserRequest[User_Request_DataSource_Config]" --> "get_connector[wren.connector.factory.get_connector]"
    "get_connector[wren.connector.factory.get_connector]" --> "Registry[_REGISTRY_Mapping]"
    "Registry[_REGISTRY_Mapping]" --> "ImportModule[importlib.import_module]"
    "ImportModule[importlib.import_module]" --> "CreateFunc[module.create_connector]"
    "CreateFunc[module.create_connector]" --> "ConnectorInst[ConnectorABC_Subclass_Instance]"
```

Sources: [core/wren/src/wren/connector/factory.py:6-66]()

## Supported Backends and Connection Models

WrenAI validates connection configurations using Pydantic models [core/wren/src/wren/model/data_source.py:106-163](). The following backends are fully supported through dedicated connector modules:

| DataSource Enum | Connector Module | Connection Info Model | Primary Driver / Dependency |
|-----------------|------------------|-----------------------|------------------------------|
| `postgres` | `wren.connector.postgres` | `PostgresConnectionInfo` | `psycopg` |
| `mysql` / `doris` | `wren.connector.mysql` | `MySqlConnectionInfo` / `DorisConnectionInfo` | `mysqlclient` |
| `bigquery` | `wren.connector.bigquery` | `BigQueryProjectConnectionInfo` | `google-cloud-bigquery` |
| `snowflake` | `wren.connector.snowflake` | `SnowflakeConnectionInfo` | `snowflake-connector-python` |
| `clickhouse` | `wren.connector.clickhouse` | `ClickHouseConnectionInfo` | `clickhouse-connect` |
| `athena` | `wren.connector.athena` | `AthenaConnectionInfo` | `pyathena`, `boto3` |
| `trino` | `wren.connector.trino` | `TrinoConnectionInfo` | `trino`, `sqlglot` |
| `databricks` | `wren.connector.databricks` | `DatabricksTokenConnectionInfo` | `databricks-sql-python` |
| `redshift` | `wren.connector.redshift` | `RedshiftConnectionInfo` | `redshift_connector` |
| `oracle` | `wren.connector.oracle` | `OracleConnectionInfo` | `oracledb` |
| `duckdb` | `wren.connector.duckdb` | `DuckDBConnector` | `duckdb`, `opendal` |
| `mssql` | `wren.connector.mssql` | `MSSqlConnectionInfo` | `pyodbc` |
| `datafusion` | `wren.connector.datafusion` | `DataFusionConnectionInfo` | `wren-core-py` |

Sources: [core/wren/src/wren/connector/factory.py:6-27](), [core/wren/src/wren/model/data_source.py:106-163](), [core/wren/src/wren/model/__init__.py:21-220]()

## Implementation Details

### Statement Timeout Handling

Timeouts are configured at the `DataSource` model level and injected into connection initialization parameters:
- **PostgreSQL**: Appends `-c statement_timeout=...s` to the `options` connection argument [core/wren/src/wren/model/data_source.py:73-83]().
- **ClickHouse**: Sets `max_execution_time` in client settings [core/wren/src/wren/model/data_source.py:84-89]().
- **Trino**: Sets `query_max_execution_time` in session properties [core/wren/src/wren/model/data_source.py:90-99]().
- **Snowflake**: Maps `statement_timeout` to `STATEMENT_TIMEOUT_IN_SECONDS` in session parameters [core/wren/src/wren/connector/snowflake.py:31-37]().

Sources: [core/wren/src/wren/model/data_source.py:73-103](), [core/wren/src/wren/connector/snowflake.py:31-37]()

### Concurrency and Result Isolation (`DuckDBConnector`)

The `DuckDBConnector` maintains a connection execution lock (`self._connection_lock = Lock()`) to ensure that `execute` and subsequent Arrow fetches are atomic and thread-safe, preventing interleaved queries from overwriting result sets [core/wren/src/wren/connector/duckdb.py:61-64](), [core/wren/src/wren/connector/duckdb.py:99-102](). It also supports object storage file attachments (`S3FileConnectionInfo`, `MinioFileConnectionInfo`, `GcsFileConnectionInfo`) via OpenDAL listing and case-insensitive `.duckdb` extension discovery [core/wren/src/wren/connector/duckdb.py:21-75](), [core/wren/src/wren/connector/duckdb.py:125-161]().

Sources: [core/wren/src/wren/connector/duckdb.py:53-161](), [core/wren/tests/unit/test_duckdb_file_listing.py:23-60]()

### Semicolon Stripping and Limit Handling

To prevent syntax errors during subquery limit wrapping or `EXPLAIN`/`LIMIT 0` dry runs, connectors use `strip_trailing_semicolon` or interior subquery nesting [core/wren/src/wren/connector/duckdb.py:80-118](), [core/wren/src/wren/connector/bigquery.py:10-25](). Trailing statement terminators and semicolons are safely stripped while preserving string literals [core/wren/tests/unit/test_duckdb_file_listing.py:135-146]().

Sources: [core/wren/src/wren/connector/base.py:8-19](), [core/wren/src/wren/connector/duckdb.py:80-118](), [core/wren/src/wren/connector/bigquery.py:10-25]()

### Native Driver Optimizations

The following sequence details query execution flow from semantic query generation through connector processing to PyArrow result generation:

```mermaid
sequenceDiagram
    participant Engine as "wren_core_SessionContext"
    participant Connector as "ConnectorABC_Implementation"
    participant Driver as "Native_Database_Driver"
    
    Engine->>Connector: query(sql, limit)
    Connector->>Connector: strip_trailing_semicolon / coerce_limit
    Connector->>Driver: execute(sql)
    Driver-->>Connector: cursor_results / query_result
    Connector->>Connector: build_arrow_schema / coerce_types
    Connector-->>Engine: pa.Table
```

Sources: [core/wren/src/wren/connector/base.py:8-19](), [core/wren/src/wren/connector/duckdb.py:80-103](), [core/wren/src/wren/connector/clickhouse.py:173-189]()

## Optional Extras System

Connectors are packaged with optional dependency extras to maintain a lightweight core installation. The factory raises descriptive errors if a required backend package is missing [core/wren/src/wren/connector/factory.py:30-62]().

Sources: [core/wren/src/wren/connector/factory.py:30-62](), [core/wren/justfile:16-25]()

## Testing Strategy

Testing for connectors is split into unit tests with mocked drivers and integration tests requiring live database instances [core/wren/tests/unit/test_clickhouse_helpers.py:1-4](), [core/wren/tests/conftest.py:6-29]().
- **Unit Tests**: Exercise utility logic, URL parsing, case-insensitive file discovery, and semicolon stripping without external servers [core/wren/tests/unit/test_duckdb_file_listing.py:23-60](), [core/wren/tests/unit/test_datafusion_semicolon.py:1-92]().
- **Integration Tests**: Marked per backend (e.g., `@pytest.mark.postgres`) and run via task runners [core/wren/tests/conftest.py:6-29](), [core/wren/justfile:66-85]().

Sources: [core/wren/tests/conftest.py:6-29](), [core/wren/justfile:54-86](), [core/wren/tests/unit/test_duckdb_file_listing.py:1-60]()

---

# Page: CTE Rewriter and Query Engine

# CTE Rewriter and Query Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/src/wren/mdl/clickhouse_compat.py](core/wren/src/wren/mdl/clickhouse_compat.py)
- [core/wren/src/wren/mdl/cte_rewriter.py](core/wren/src/wren/mdl/cte_rewriter.py)
- [core/wren/src/wren/policy.py](core/wren/src/wren/policy.py)
- [core/wren/tests/unit/test_clickhouse_compat.py](core/wren/tests/unit/test_clickhouse_compat.py)
- [core/wren/tests/unit/test_cte_rewriter.py](core/wren/tests/unit/test_cte_rewriter.py)
- [core/wren/tests/unit/test_policy.py](core/wren/tests/unit/test_policy.py)
- [core/wren/tests/unit/test_trino_parser.py](core/wren/tests/unit/test_trino_parser.py)

</details>



The **CTE Rewriter and Query Engine** is the core execution pipeline of the WrenAI Python SDK. It intercepts user SQL queries that reference MDL (Modeling Definition Language) model names, validates them against security policies, expands model references into Common Table Expressions (CTEs) via the Rust semantic engine (`wren-core`), translates dialect-specific incompatibilities (such as ClickHouse translations), and executes the final governed SQL through a data source connector.

---

## Overview and Execution Pipeline

The execution flow transforms user queries referencing abstract models into fully governed, executable SQL queries targeting concrete physical tables or views.

### System Data Flow: NL to Result

The following diagram maps user intent and agent-generated SQL into code entity spaces across `WrenEngine`, `CTERewriter`, `wren-core`, and data connectors.

```mermaid
graph TD
    User["User Question"] -- "Agent SDK" --> UserSQL["User SQL (Model Names)"]
    
    subgraph "WrenEngine (core/wren/src/wren/engine.py)"
        UserSQL -- "dry_plan()" --> Policy["validate_sql_policy() (core/wren/src/wren/policy.py)"]
        Policy -- "Success" --> Rewriter["CTERewriter.rewrite() (core/wren/src/wren/mdl/cte_rewriter.py)"]
        Rewriter -- "transform_sql()" --> Core["wren-core SessionContext"]
        Core -- "Expanded Model SQL" --> Rewriter
        Rewriter -- "Injected CTEs" --> FinalSQL["Final Dialect SQL"]
    end
    
    FinalSQL -- "query()" --> Connector["ConnectorABC.query() (core/wren/src/wren/connector/base.py)"]
    Connector -- "Execute" --> DB[("Target Database DataSource")]
    DB -- "Arrow Table" --> Result["User Result"]
```

Sources: [core/wren/src/wren/engine.py:93-134](), [core/wren/src/wren/mdl/cte_rewriter.py:1-12](), [core/wren/src/wren/policy.py:173-200]()

---

## CTE-Based Rewriting Pipeline (`cte_rewriter.py`)

The `CTERewriter` class implemented in `core/wren/src/wren/mdl/cte_rewriter.py` uses a CTE injection strategy rather than monolithic AST translation.

### Key Implementation Steps
1. **Parsing and Qualification**: Uses `sqlglot` to parse the incoming query and runs `qualify_columns` and `qualify_tables` to resolve table and column references [core/wren/src/wren/mdl/cte_rewriter.py:19-25]().
2. **Model Extraction**: Identifies references to models defined in the manifest. For each referenced model, it issues a request to `wren-core` via `session_context.transform_sql()` with a base query (`SELECT ... FROM model`) [core/wren/src/wren/mdl/cte_rewriter.py:3-6]().
3. **CTE Injection**: Wraps the expanded model definitions into CTE blocks and prepends them to the root query [core/wren/src/wren/mdl/cte_rewriter.py:5-6]().
4. **View Handling**: Referenced views are handled differently. Because view statements are native SQL referencing models, they are injected verbatim as CTEs without passing through `wren-core`, while their underlying referenced models are emitted as preceding CTEs [core/wren/src/wren/mdl/cte_rewriter.py:8-12]().

Sources: [core/wren/src/wren/mdl/cte_rewriter.py:1-160]()

---

## `sqlglot` Dialect Mapping and Case-Sensitivity Handling

`CTERewriter` maps `DataSource` enum values to valid `sqlglot` dialect strings using `_SQLGLOT_DIALECT_MAP` [core/wren/src/wren/mdl/cte_rewriter.py:36-44]():

```python
_SQLGLOT_DIALECT_MAP: dict[DataSource, str] = {
    DataSource.canner: "trino",
    DataSource.datafusion: "wren",
    DataSource.mssql: "tsql",
    DataSource.local_file: "duckdb",
    DataSource.s3_file: "duckdb",
    DataSource.minio_file: "duckdb",
    DataSource.gcs_file: "duckdb",
}
```

### Case Sensitivity Handling
Backing databases handle column and identifier casing differently. Dialects where physical column names are case-sensitive are explicitly enumerated in `_CASE_SENSITIVE_COLUMN_DIALECTS` (`postgres`, `oracle`, `snowflake`, `clickhouse`) [core/wren/src/wren/mdl/cte_rewriter.py:65-67](). 
- **Quoted Identifiers**: Must match model and column definitions case-sensitively [core/wren/src/wren/policy.py:164-165]().
- **Unquoted Identifiers**: Prefer exact matching, falling back to case-insensitive scans [core/wren/src/wren/policy.py:166-170]().
- **Collision Detection**: If a model declares case-distinct columns (e.g., `Year` and `year`) on a case-insensitive dialect, initialization fails with an `INVALID_MDL` error [core/wren/src/wren/mdl/cte_rewriter.py:119-124]().

Sources: [core/wren/src/wren/mdl/cte_rewriter.py:36-67](), [core/wren/src/wren/policy.py:152-170]()

---

## ClickHouse Compatibility Translation (`clickhouse_compat.py`)

When targeting ClickHouse, standard SQL constructs can fail or produce semantic divergences. `core/wren/src/wren/mdl/clickhouse_compat.py` provides AST-level translation via `translate()` right before final rendering [core/wren/src/wren/mdl/clickhouse_compat.py:1-6]:

- **`LAG` / `LEAD`**: Translated to `lagInFrame` / `leadInFrame` with explicit whole-partition frames (`ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`) and `toNullable` wrappers to preserve SQL `NULL` semantics [core/wren/src/wren/mdl/clickhouse_compat.py:65-90]().
- **`CUME_DIST()`**: Rewritten as `count(*) OVER (same window) / count(*) OVER (partition)` [core/wren/src/wren/mdl/clickhouse_compat.py:125-144]().
- **`EXTRACT(DOW FROM d)`**: Mapped to `toDayOfWeek(d) % 7` (Sunday = 0), and `ISODOW` mapped to `toDayOfWeek(d)` [core/wren/src/wren/mdl/clickhouse_compat.py:146-158]().
- **`CAST(NULL AS T)`**: Translated to `CAST(NULL AS Nullable(T))` [core/wren/src/wren/mdl/clickhouse_compat.py:21-21]().
- **Correlated `EXISTS`**: Converted to NULL-safe `IN` clauses when correlated solely by equality predicates [core/wren/src/wren/mdl/clickhouse_compat.py:22-23]().

Sources: [core/wren/src/wren/mdl/clickhouse_compat.py:1-51](), [core/wren/src/wren/mdl/clickhouse_compat.py:65-158]()

---

## WrenEngine Orchestration

The `WrenEngine` class coordinates parsing, validation, rewriting, and execution.

| Method | Role | Implementation Summary |
| :--- | :--- | :--- |
| `dry_plan(sql)` | Rewrites and plans query | Parses SQL, invokes `validate_sql_policy()`, and runs `CTERewriter.rewrite()` [core/wren/src/wren/engine.py:93-107]() |
| `query(sql)` | Executes governed query | Calls `dry_plan()`, then executes the result via `ConnectorABC.query()` to return a `pyarrow.Table` [core/wren/src/wren/engine.py:113-134]() |
| `dry_run(sql)` | Validates physical execution | Calls `dry_plan()`, then executes dry-run validation against the database connector [core/wren/src/wren/engine.py:136-152]() |

Sources: [core/wren/src/wren/engine.py:45-152]()

---

## Read-Only and Policy Enforcement (`policy.py`)

Security and governance rules are enforced by `core/wren/src/wren/policy.py` prior to query execution:

- **Read-Only Statements**: Always enabled. Only `SELECT`-family queries are accepted by `validate_read_only_ast()`, preventing mutating statements (`INSERT`, `UPDATE`, `DELETE`, `DROP`, etc.) from reaching autocommit connectors [core/wren/src/wren/policy.py:3-8]().
- **Strict Mode**: Opt-in governance check ensuring all table references correspond to models declared in the MDL manifest. Unknown tables raise `ErrorCode.MODEL_NOT_FOUND` [core/wren/src/wren/policy.py:9-11](), [core/wren/src/wren/policy.py:33-39]().
- **Denied Functions**: Blocks unauthorized functions (such as file readers `read_csv`, `pg_read_file`, or remote connectors like `dblink`) across all AST positions using canonical sqlglot class keys [core/wren/src/wren/policy.py:40-118]().
- **Synthetic Generators**: Blocks unbounded range generators like `generate_series` in source positions unless explicitly allowed via `allowed_source_functions` [core/wren/src/wren/policy.py:120-130]().

Sources: [core/wren/src/wren/policy.py:1-165]()

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/wren-ci.yml](.github/workflows/wren-ci.yml)
- [core/wren/README.md](core/wren/README.md)
- [core/wren/src/wren/memory/cli.py](core/wren/src/wren/memory/cli.py)
- [core/wren/src/wren/memory/embeddings.py](core/wren/src/wren/memory/embeddings.py)
- [core/wren/src/wren/memory/index_backend.py](core/wren/src/wren/memory/index_backend.py)
- [core/wren/src/wren/memory/store.py](core/wren/src/wren/memory/store.py)
- [core/wren/src/wren/memory/watch.py](core/wren/src/wren/memory/watch.py)
- [core/wren/tests/unit/test_index_backend.py](core/wren/tests/unit/test_index_backend.py)
- [core/wren/tests/unit/test_memory.py](core/wren/tests/unit/test_memory.py)
- [core/wren/tests/unit/test_memory_watch.py](core/wren/tests/unit/test_memory_watch.py)
- [examples/serve-agent/README.md](examples/serve-agent/README.md)

</details>



## Purpose and Scope
The WrenAI Memory System is a LanceDB-backed subsystem designed to bridge the gap between Natural Language (NL) and the Code Entity Space (MDL). It provides semantic search capabilities for database schemas and historical NL-SQL pairs. The subsystem supports pluggable indexing backends (`lancedb` vs dependency-free `grep`), interchangeable embedding runtimes (`sentence-transformers` vs torch-free `onnx`), automatic file watching for reindexing, and a Typer-backed CLI toolset.

Sources: [core/wren/src/wren/memory/index_backend.py:1-14](), [core/wren/src/wren/memory/embeddings.py:1-15](), [core/wren/src/wren/memory/watch.py:1-17]()

---

## System Architecture and Backend Selection

The memory system supports a pluggable backend architecture defined by the `MemoryIndex` interface in [core/wren/src/wren/memory/index_backend.py:48-71](). Depending on whether the `memory` or `memory-onnx` extra is installed (or forced via environment variables), the system chooses between `LanceDBIndex` and `GrepIndex`.

### Memory Architecture and Data Flow

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL["NaturalLanguageQuery"]
    end

    subgraph "Backend_Routing_wren.memory.index_backend"
        Resolve["resolve_backend()"]
        GetIndex["get_index()"]
    end

    subgraph "Index_Backends"
        Grep["GrepIndex (knowledge/sql/*.md)"]
        Lance["LanceDBIndex (MemoryStore)"]
    end

    subgraph "Code_Entity_Space"
        MDL["MDL Manifest (target/mdl.json)"]
        Schema["schema_items table"]
        Queries["query_history table"]
    end

    NL --> Resolve
    Resolve --> GetIndex
    GetIndex -->|grep backend| Grep
    GetIndex -->|lancedb backend| Lance
    MDL --> Schema
    Lance --> Schema
    Lance --> Queries
```

Sources: [core/wren/src/wren/memory/index_backend.py:48-186]()

---

## Index Backends and Grep Fallback

The subsystem implements two distinct backends under `MemoryIndex`:

- **`GrepIndex`**: A dependency-free token-overlap and substring search implementation [core/wren/src/wren/memory/index_backend.py:73-108](). It uses `knowledge/sql/*.md` as the direct source of truth without building a derived vector index.
- **`LanceDBIndex`**: A semantic search backend [core/wren/src/wren/memory/index_backend.py:110-141]() utilizing LanceDB and embedding models.

Backend selection is managed by `resolve_backend(env)` [core/wren/src/wren/memory/index_backend.py:153-170](), which honors `WREN_MEMORY_BACKEND` or auto-detects based on `_extra_available()`.

Sources: [core/wren/src/wren/memory/index_backend.py:48-186]()

---

## Schema Indexing and Embeddings

Schema indexing extracts models, columns, relationships, and views into flattened text chunks.

### Embeddings Subsystem

The embedding engine [core/wren/src/wren/memory/embeddings.py:1-175]() supports two interchangeable backends producing compatible 384-dimensional vectors (`_DEFAULT_DIM = 384`):
- **`sentence-transformers`**: Requires the `memory` extra [core/wren/src/wren/memory/embeddings.py:131-134]().
- **`onnx`**: Requires the `memory-onnx` extra [core/wren/src/wren/memory/embeddings.py:126-128](), running weights through `onnxruntime` and `tokenizers` without PyTorch dependency.

Errors in ONNX execution raise `OnnxBackendError` or its subclasses (`UnsupportedPoolingError`, `MissingOnnxExportError`) [core/wren/src/wren/memory/embeddings.py:40-57]().

### Natural Language to Code Entity Space Mapping

```mermaid
sequenceDiagram
    participant User as "NaturalLanguageSpace"
    participant CLI as "wren.memory.cli.fetch"
    participant Store as "MemoryStore (store.py)"
    participant Embed as "embeddings.py"
    participant Lance as "LanceDB (schema_items)"
    participant MDL as "CodeEntitySpace (mdl.json)"

    User->>CLI: "Show revenue by region"
    CLI->>Store: recall_queries() / fetch_context()
    Store->>Embed: get_embedding_function()
    Embed-->>Store: vector [0.12, 0.34, ...]
    Store->>Lance: search(vector).limit(5)
    Lance-->>Store: schema_items records
    Store->>MDL: Map search hits to models and columns
    Store-->>User: Structured schema / NL-SQL context
```

Sources: [core/wren/src/wren/memory/embeddings.py:1-175](), [core/wren/src/wren/memory/store.py:106-187]()

---

## NL-SQL Pair Store and Recall

The `MemoryStore` class [core/wren/src/wren/memory/store.py:106-745]() manages two primary PyArrow tables:
- `schema_items`: Stores indexed schema fragments with embeddings (`_schema_items_arrow_schema`) [core/wren/src/wren/memory/store.py:67-81]().
- `query_history`: Stores NL-SQL pairs (`_query_history_arrow_schema`) [core/wren/src/wren/memory/store.py:84-95]().

Markdown-backed query pairs under `knowledge/sql/*.md` are synced into `query_history` via `sync_markdown_queries()` using `_MARKDOWN_SYNC_TAG` to track provenance [core/wren/src/wren/memory/store.py:38-38]().

Sources: [core/wren/src/wren/memory/store.py:67-95]()

---

## File Watching and Auto-Reindexing

The watcher module [core/wren/src/wren/memory/watch.py:1-211]() provides a dependency-free polling loop (`watch_loop`, `poll_once`) that detects changes in `target/mdl.json` and `knowledge/sql/*.md` via a SHA-256 content fingerprint (`compute_fingerprint`) [core/wren/src/wren/memory/watch.py:54-86](). If reindexing fails, the fingerprint is not advanced, ensuring pending changes are retried.

Sources: [core/wren/src/wren/memory/watch.py:54-148]()

---

## Memory CLI Commands Reference

The `wren memory` sub-app [core/wren/src/wren/memory/cli.py:1-1158]() exposes management commands through `Typer`:
- `index`: Builds the semantic index [core/wren/src/wren/memory/cli.py:178-196]().
- `store`: Stores an NL-SQL pair.
- `recall`: Recalls relevant past queries.
- `fetch`: Retrieves schema context.
- `status`: Reports backend and table counts.
- `reset`: Drops derived indices.
- `watch`: Runs the file watching loop.

`_MemoryGroup` intercepts `OnnxBackendError` to print actionable remediation steps (`WREN_EMBEDDING_BACKEND=sentence-transformers`) and exit gracefully [core/wren/src/wren/memory/cli.py:16-38]().

Sources: [core/wren/src/wren/memory/cli.py:16-44](), [core/wren/src/wren/memory/cli.py:178-196]()

---

# Page: Profiles and Wren Cloud

# Profiles and Wren Cloud

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/src/wren/cloud.py](core/wren/src/wren/cloud.py)
- [core/wren/src/wren/cloud_cli.py](core/wren/src/wren/cloud_cli.py)
- [core/wren/src/wren/profile.py](core/wren/src/wren/profile.py)
- [core/wren/src/wren/profile_cli.py](core/wren/src/wren/profile_cli.py)
- [core/wren/tests/unit/test_cli_profile_resolve.py](core/wren/tests/unit/test_cli_profile_resolve.py)
- [core/wren/tests/unit/test_cloud.py](core/wren/tests/unit/test_cloud.py)
- [core/wren/tests/unit/test_cloud_cli.py](core/wren/tests/unit/test_cloud_cli.py)
- [core/wren/tests/unit/test_profile_cli_flags.py](core/wren/tests/unit/test_profile_cli_flags.py)
- [core/wren/tests/unit/test_profile_env_expansion.py](core/wren/tests/unit/test_profile_env_expansion.py)

</details>



## Purpose and Scope
This page documents the profile management subsystem (`profiles.yml`, `wren profile` CLI, environment variable expansion, and profile resolution) and Wren Cloud integration (`wren cloud` Git sync, project API keys, short-TTL git tokens, and the credential helper protocol). 

---

## 1. Overview of `profiles.yml` and Profile Management

Data source connection credentials are managed through profiles stored in `profiles.yml`, located by default under `~/.wren/profiles.yml` [core/wren/src/wren/profile.py:21-22](). The configuration structure uses top-level keys for the active profile pointer and a dictionary of named connection profiles [core/wren/src/wren/profile.py:172]().

### Profile Persistence and Normalization

Title: Profile Persistence and Normalization Pipeline
```mermaid
graph TD
    InputSources["CLIArgsDataSource or FileInput"] --> NormalizeConn["_normalize_conn()"]
    NormalizeConn --> FlattenEnvelope["_flatten_connection_envelope()"]
    FlattenEnvelope --> AddProfileFunc["add_profile()"]
    AddProfileFunc --> SaveRaw["_save_raw()"]
    SaveRaw --> ProfilesYaml["profiles.yml"]

    subgraph "CodeEntitySpace"
        NormalizeConn
        FlattenEnvelope
        AddProfileFunc
        SaveRaw
    end
```
Sources: [core/wren/src/wren/cli.py:65-75](), [core/wren/src/wren/profile_cli.py:148-151](), [core/wren/src/wren/profile.py:214-233]()

---

## 2. CLI Commands for Profiles

The `wren profile` sub-app manages profile operations via Typer [core/wren/src/wren/profile_cli.py:11-14]().

| Command | Description | Code Implementation |
| :--- | :--- | :--- |
| `add` | Creates profiles via `--ui`, `--interactive`, `--from-file`, or inline `--datasource`. | [core/wren/src/wren/profile_cli.py:38-73]() |
| `list` | Displays profiles and marks the active profile [core/wren/src/wren/profile_cli.py:17-19](). | [core/wren/src/wren/profile_cli.py:17-35]() |
| `switch` | Updates the active profile pointer in `profiles.yml`. | [core/wren/src/wren/profile.py:252-264]() |
| `remove` | Deletes a specified profile from storage. | [core/wren/src/wren/profile.py:267-285]() |
| `import dbt` | Imports connection configurations from a dbt `profiles.yml`. | [core/wren/src/wren/profile_cli.py:173-203]() |

Sources: [core/wren/src/wren/profile_cli.py:1-203](), [core/wren/src/wren/profile.py:252-305]()

---

## 3. Profile Resolution Chain

WrenAI employs a hierarchical resolution mechanism to determine the active engine profile for operations, preventing accidental cross-database executions [core/wren/tests/unit/test_cli_profile_resolve.py:1-3]().

### Connection Resolution Hierarchy

Title: Connection Resolution Hierarchy and Discovery
```mermaid
flowchart TD
    OperationRequest["OperationRequest"] --> CheckFlags{"ExplicitFlagsPresent?"}
    CheckFlags -- "Yes" --> UseExplicit["UseInlineJsonConnectionInfo"]
    CheckFlags -- "No" --> DiscoverProject["_discover_project_for_engine()"]
    
    DiscoverProject --> CheckPin{"wren_project.yml Has Profile?"}
    CheckPin -- "Yes" --> ResolvePin["resolve_profile_for_project()"]
    CheckPin -- "No" --> GetActive["get_active_profile()"]
    
    ResolvePin --> ReturnDict["ConnectionDict"]
    GetActive --> ReturnDict
    UseExplicit --> ReturnDict

    subgraph "CodeEntitySpace"
        DiscoverProject
        ResolvePin["_resolve_engine_profile()"]
        GetActive["get_active_name()"]
    end
```
Sources: [core/wren/src/wren/cli.py:130-149](), [core/wren/src/wren/profile.py:341-364](), [core/wren/tests/unit/test_cli_profile_resolve.py:19-188]()

---

## 4. Credential Management and Environment Variables

Profiles support `${VAR}` syntax for credential injection [core/wren/src/wren/profile.py:3-7]().

### Variable Expansion Rules
- **Lazy Evaluation**: Expansion is deferred to connection time via `expand_profile_secrets()` [core/wren/src/wren/profile.py:122-132]().
- **Strict Pattern Matching**: `_SecretTemplate` restricts variables to `UPPER_SNAKE_CASE` (`r"[_A-Z][_A-Z0-9]*"`) to avoid conflicts with literal braces in URLs [core/wren/src/wren/profile.py:30-35]().
- **Dotenv Search Order**: `_ensure_env_loaded()` loads `.env` files in priority order [core/wren/src/wren/profile.py:45-63]():
  1. `$CWD/.env` [core/wren/src/wren/profile.py:73-75]()
  2. Project root containing `wren_project.yml` [core/wren/src/wren/profile.py:79-84]()
  3. User global fallback `~/.wren/.env` [core/wren/src/wren/profile.py:86-88]()

Sources: [core/wren/src/wren/profile.py:45-120](), [core/wren/tests/unit/test_profile_env_expansion.py:1-182]()

---

## 5. Security and Encryption

- **Sensitive Field Masking**: `debug_profile()` masks sensitive fields based on the `FieldDef` registry [core/wren/src/wren/profile.py:307-316](), [core/wren/src/wren/model/field_registry.py:94-110]().
- **Atomic File Writes**: `_save_raw()` uses `tempfile.mkstemp` and applies `0600` permissions via `os.chmod()` to protect stored credentials [core/wren/src/wren/profile.py:181-197]().

Sources: [core/wren/src/wren/profile.py:181-316](), [core/wren/src/wren/model/field_registry.py:94-110]()

---

## 6. Wren Cloud and Git Sync

`wren cloud` links local project directories to remote Wren Cloud repositories through git integration [core/wren/src/wren/cloud.py:1-27]().

### Credential Lifetimes
- **Project API Key**: Durable credential stored locally in `~/.wren/cloud.yml` with `0600` permissions [core/wren/src/wren/cloud.py:41-42](). Used exclusively to mint git tokens [core/wren/src/wren/cloud.py:7-8]().
- **Git Token**: Short-TTL JWT minted on-demand during git operations via the `git-credential` helper (`wren cloud git-credential`). Never written to disk [core/wren/src/wren/cloud.py:9-13]().

### Credential & Token Flow

Title: Wren Cloud Authentication and Git Token Flow
```mermaid
sequenceDiagram
    participant Git as GitClient
    participant Helper as wren cloud git-credential
    participant Storage as ~/.wren/cloud.yml
    participant API as WrenCloudAPI

    Git->>Helper: Provide protocol, host, path via stdin
    Helper->>Storage: Read project API key
    Helper->>API: POST /api/v2/projects/{id}/git-token
    API-->>Helper: Return short-TTL GitToken
    Helper-->>Git: Output username=x-access-token & password=JWT
    Git->>API: Push/Pull over HTTPS with minted JWT
```
Sources: [core/wren/src/wren/cloud.py:1-67](), [core/wren/src/wren/cloud_cli.py:1-35]()

---

# Page: GenBI: Build and Deploy Dashboards

# GenBI: Build and Deploy Dashboards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/src/wren/genbi/cli.py](core/wren/src/wren/genbi/cli.py)
- [core/wren/src/wren/genbi/index.py](core/wren/src/wren/genbi/index.py)
- [core/wren/src/wren/genbi/verify.py](core/wren/src/wren/genbi/verify.py)
- [core/wren/src/wren/skills_content/dlt-connector/scripts/introspect_dlt.py](core/wren/src/wren/skills_content/dlt-connector/scripts/introspect_dlt.py)
- [core/wren/tests/conftest.py](core/wren/tests/conftest.py)
- [core/wren/tests/unit/test_genbi_verify.py](core/wren/tests/unit/test_genbi_verify.py)

</details>



GenBI (Generative Business Intelligence) transforms a WrenAI context layer into shareable, browser-side dashboards powered by `wren-core-wasm`, enabling the Wren engine to execute queries entirely within the client's browser [docs/core/guides/genbi.md:7-9]().

The GenBI subsystem is architected around an agent-driven workflow where natural language requests trigger precise CLI subcommands via Typer [core/wren/src/wren/genbi/cli.py:10-13]().

## System Architecture and Data Flow

The GenBI subsystem bridges the gap between local development storage and public static hosting providers (Vercel or Cloudflare).

### Natural Language to Code Entity Mapping

The following diagram details how natural language commands map to internal Python classes, CLI operations, and data stores.

**Figure 1: GenBI Workflow Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        UserPrompt["\"Show me last week's forecast\""]
        DeployReq["\"Deploy it to Vercel\""]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (wrenai CLI)"]
        CLI_Build["wren.genbi.cli.build()"]
        CLI_Register["wren.genbi.cli.register()"]
        CLI_Verify["wren.genbi.verify.verify_app()"]
        CLI_Deploy["wren.genbi.cli.deploy()"]
    end

    subgraph "LogicAndState" ["Logic & State"]
        Composer["wren.genbi.composer.compose_build_instruction()"]
        Index["wren.genbi.index.register_app()"]
        Verifier["wren.genbi.verify._scan_for_secrets()"]
        AppsYml[".wren/apps.yml"]
    end

    UserPrompt --> CLI_Build
    CLI_Build --> Composer
    Composer -- "Instruction Set" --> Agent["AI Agent"]
    Agent -- "Writes HTML/JS/Parquet" --> AppDir["apps/<name>/"]
    AppDir --> CLI_Register
    CLI_Register --> Index
    Index --> AppsYml
    DeployReq --> CLI_Deploy
    CLI_Verify --> Verifier
```
Sources: [core/wren/src/wren/genbi/cli.py:64-84](), [core/wren/src/wren/genbi/cli.py:160-193](), [core/wren/src/wren/genbi/index.py:83-100](), [core/wren/src/wren/genbi/verify.py:68-102]()

## GenBI CLI Subcommands

The Typer sub-app `genbi_app` defined in `core/wren/src/wren/genbi/cli.py` exposes subcommands for managing the app lifecycle [core/wren/src/wren/genbi/cli.py:10-13]().

| Command | Purpose | Key Implementation Details |
|:---|:---|:---|
| `build` | Generates a project-hydrated build instruction for the agent. | Compiles `target/mdl.json` if absent and invokes `compose_build_instruction` [core/wren/src/wren/genbi/cli.py:123-145](). |
| `register` | Records an agent-authored app in the project index. | Validates that `apps/<name>/` exists and records state in `.wren/apps.yml` via `register_app` [core/wren/src/wren/genbi/cli.py:182-192](). |
| `list` | Lists registered apps with data mode and status. | Loads the index map via `load_index` [core/wren/src/wren/genbi/index.py:32-71]() and prints entries [core/wren/src/wren/genbi/cli.py:201-212](). |
| `preview` | Serves the built app on a local web server. | Spins up a local static server for browser testing. |
| `verify` | Performs structural and security preflight checks. | Executes `verify_app` to check for required files and scans for inlined secrets [core/wren/src/wren/genbi/verify.py:111-160](). |
| `deploy` | Uploads the verified app to a cloud provider. | Dispatches to `DeployProvider` adapters. |

Sources: [core/wren/src/wren/genbi/cli.py:1-215](), [core/wren/src/wren/genbi/index.py:32-71](), [core/wren/src/wren/genbi/verify.py:111-160]()

## App Lifecycle: Snapshot vs. Live Data

The `data_mode` parameter governs how browser-side queries fetch data [core/wren/src/wren/genbi/composer.py:17]():

1. **Snapshot Mode**: Data assets (e.g., `.parquet` or `.duckdb` files) are bundled directly inside `apps/<name>/data/`. The browser's WASM engine queries these files locally. The preflight verifier (`verify_app`) enforces that snapshot apps include at least one valid data asset [core/wren/src/wren/genbi/verify.py:145-155]().
2. **Live Mode**: The application connects to a remote data warehouse or endpoint at query time. Live mode does not require local data assets [core/wren/src/wren/genbi/verify.py:127-134]().

Sources: [core/wren/src/wren/genbi/verify.py:111-160](), [core/wren/src/wren/genbi/composer.py:17-43]()

## Deployment Architecture and Verification

Deployment relies on a modular provider interface while ensuring tight security constraints.

### Deployment Provider Architecture

**Figure 2: Deployment Provider and Verification Flow**
```mermaid
classDiagram
    class DeployProvider {
        <<interface>>
        +name: str
        +env_token_var: str
        +deploy(build_dir, app_name, token, prod, link) Deployment
    }
    class VercelProvider {
        +name: "vercel"
        +env_token_var: "VERCEL_TOKEN"
        -_collect_files(build_dir)
    }
    class CloudflareProvider {
        +name: "cloudflare"
        +env_token_var: "CLOUDFLARE_API_TOKEN"
        -_run(cmd)
    }
    class VerifyResult {
        +passed: bool
        +failures: list[str]
    }
    DeployProvider <|.. VercelProvider
    DeployProvider <|.. CloudflareProvider
    VerifyResult <-- verify_app : returns
```
Sources: [core/wren/src/wren/genbi/providers/base.py:10-40](), [core/wren/src/wren/genbi/providers/vercel.py:63-102](), [core/wren/src/wren/genbi/verify.py:105-160]()

### Security Verification (`verify.py`)

Because generated apps deploy to public static hosts, `verify_app` runs a default-deny security scan via `_scan_for_secrets` [core/wren/src/wren/genbi/verify.py:68-102](). It flags:
* `.env` files or environment files [core/wren/src/wren/genbi/verify.py:83-88]().
* Inlined connection strings with credentials [core/wren/src/wren/genbi/verify.py:48-52]().
* AWS access keys (`AKIA[0-9A-Z]{16}`) [core/wren/src/wren/genbi/verify.py:54-57]().
* Variable assignments containing passwords, secrets, or API keys (`password`, `secret`, `api_key`, etc.) [core/wren/src/wren/genbi/verify.py:58-65]().

Sources: [core/wren/src/wren/genbi/verify.py:1-160]()

## App Indexing (`.wren/apps.yml`)

The `index` module manages application metadata in `.wren/apps.yml` under `INDEX_SCHEMA_VERSION = 1` [core/wren/src/wren/genbi/index.py:16-18](). 

Apps transition through the state machine: `scaffolded` → `built` → `deployed` [core/wren/src/wren/genbi/index.py:21]().

* `load_index(project_path)`: Reads and parses `.wren/apps.yml`, raising `MalformedIndexError` if the YAML structure or top-level mapping is invalid [core/wren/src/wren/genbi/index.py:28-71]().
* `register_app(project_path, name, data_mode)`: Initializes or updates an app entry with `source`, `status`, `created_at`, and `data_mode` [core/wren/src/wren/genbi/index.py:83-100]().
* `update_app(project_path, name, **fields)`: Merges deployment metadata or status updates into an existing entry [core/wren/src/wren/genbi/index.py:129-142]().

Sources: [core/wren/src/wren/genbi/index.py:1-142]()

---

# Page: Serving Agents: MCP and Governed Runtime

# Serving Agents: MCP and Governed Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/src/wren/agent_service.py](core/wren/src/wren/agent_service.py)
- [core/wren/src/wren/cube_cli.py](core/wren/src/wren/cube_cli.py)
- [core/wren/src/wren/mcp_server.py](core/wren/src/wren/mcp_server.py)
- [core/wren/src/wren/skills_content/usage/SKILL.md](core/wren/src/wren/skills_content/usage/SKILL.md)
- [core/wren/tests/unit/test_cube_cli.py](core/wren/tests/unit/test_cube_cli.py)
- [core/wren/tests/unit/test_mcp_server.py](core/wren/tests/unit/test_mcp_server.py)

</details>



## Purpose and Scope

WrenAI provides an open context layer designed to safely serve business semantics, live data models, and governed query execution tools to autonomous AI agents. This page covers the architectural boundaries and serving mechanisms that expose Wren to agent frameworks, including the in-process Model Context Protocol (`MCP`) server, the governed `stdio` execution contract, the profile-bound Warble agent runtime, and the Rust-based `wren-context-loader` crate. 

As a parent overview, this page introduces the core components at a high level. For implementation depths, transport configurations, and runtime walkthroughs, follow the child page links below:
- **MCP Server**: See [MCP Server](#5.1)
- **Governed Query Path**: See [Governed Query Path](#5.2)
- **Warble Agent Runtime and serve-agent Example**: See [Warble Agent Runtime and serve-agent Example](#5.3)
- **wren-context-loader (Rust)**: See [wren-context-loader (Rust)](#5.4)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AgentClient["AI Agent Client"]
        NaturalQuery["Natural Language Question"]
    end

    subgraph "CodeEntitySpace"
        MCPServer["core/wren/src/wren/mcp_server.py"]
        GovernedPath["core/wren/src/wren/agent_sql.py"]
        AgentRuntime["core/wren/src/wren/agent_service.py"]
        ContextLoader["wren-context-loader (Rust)"]
    end

    AgentClient --> MCPServer
    NaturalQuery --> AgentRuntime
    AgentRuntime --> GovernedPath
    ContextLoader --> AgentRuntime
```
*Sources: [core/wren/src/wren/mcp_server.py:1-35](), [core/wren/src/wren/agent_service.py:30-58]() *

---

## 5.1. MCP Server

The Model Context Protocol (`MCP`) server implementation exposes WrenEngine query capabilities, schema descriptions, structured cube queries, and local semantic memory directly to MCP-compatible AI clients (such as Claude Desktop or custom agents). Implemented via FastMCP, the server captures shared project state at startup and registers read-only or write-enabled tools based on CLI flags.

The server handles robust result serialization via `_table_to_result` and applies N+1 query truncation probes (`_query_with_limit_probe` and `_query_cube_with_limit_probe`) to bound resource consumption when agents execute arbitrary SQL or structured metrics queries.

For details on stdio versus HTTP transports, exposed tools, MDL staleness checks, and client configurations, see [MCP Server](#5.1).

Sources: [core/wren/src/wren/mcp_server.py:1-174](), [core/wren/tests/unit/test_mcp_server.py:1-40]()

---

## 5.2. Governed Query Path

For secure, production-grade agent environments, Wren implements a governed query contract (`governed_stdio.py` and `governed_query.py`) that enforces strict execution guardrails. This includes `QueryLifetime` management, task cancellation handles, and classification passes (`sql_classify`) to distinguish between ad-hoc queries (`AdHocSQL`) and private tenant-isolated queries (`PrivateSQL`).

The governing layer applies read-only gates, policy presets, and declared-default checks before passing query requests down to the underlying connectors. This guarantees that agent-generated code cannot bypass schema-level permissions or execute unvetted write operations unless explicitly permitted by policy flags.

For details on query shapes, classification rules, and policy presets, see [Governed Query Path](#5.2).

Sources: [core/wren/src/wren/agent_service.py:35-64]()

---

## 5.3. Warble Agent Runtime and serve-agent Example

The Warble agent runtime (`wren serve agent`) binds a Wren project profile to a managed execution loop (`agent_service.py` and `agent_project.py`). It manages runtime inter-process communication (`agent_ipc`), tracks context snapshots alongside project fingerprints, and enforces security boundaries using `service.yml` configuration parameters and Cedar policies.

The `examples/serve-agent` project demonstrates how to orchestrate a planner client alongside the Warble runtime, maintaining execution budgets, timeouts, and structured retry counters across multi-turn agent interactions.

For details on service configuration, project fingerprints, and the planner walkthrough, see [Warble Agent Runtime and serve-agent Example](#5.3).

Sources: [core/wren/src/wren/agent_service.py:65-180](), [core/wren/tests/unit/test_mcp_server.py:45-70]()

```mermaid
graph TD
    subgraph "ExecutionSpace"
        InitConfig["execution_from_config()"]
        RunLoop["agent_service.py"]
        IPC["RuntimeIPC"]
    end

    subgraph "PolicySpace"
        CedarPolicy["service.yml Cedar Policies"]
        ProjectPin["agent_project.py"]
    end

    InitConfig --> RunLoop
    RunLoop --> IPC
    ProjectPin --> CedarPolicy
    CedarPolicy --> RunLoop
```
*Sources: [core/wren/src/wren/agent_service.py:106-164](), [core/wren/src/wren/agent_project.py:30-36]() *

---

## 5.4. wren-context-loader (Rust)

To bridge high-level Wren MDL definitions into Warble's native `ContextLoader`, the Rust-based `wren-context-loader` crate serializes and projects project structures into structured representations. It handles MDL assembly, constructs capability catalogs, builds lineage graphs, tracks project digests, and evaluates declared defaults.

This crate generates a standardized prepared-context document that can be ingested rapidly by agent runtimes without incurring Python-side compilation penalties on every tool turn.

For details on the Rust implementation, `MdlContext` assembly, and consumer protocols, see [wren-context-loader (Rust)](#5.4).

Sources: [core/wren/src/wren/mcp_server.py:150-160]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/docs/cli.md](core/wren/docs/cli.md)
- [core/wren/src/wren/_json_values.py](core/wren/src/wren/_json_values.py)
- [core/wren/src/wren/cli.py](core/wren/src/wren/cli.py)
- [core/wren/src/wren/cube_cli.py](core/wren/src/wren/cube_cli.py)
- [core/wren/src/wren/mcp_server.py](core/wren/src/wren/mcp_server.py)
- [core/wren/src/wren/serve_cli.py](core/wren/src/wren/serve_cli.py)
- [core/wren/src/wren/skills_content/usage/SKILL.md](core/wren/src/wren/skills_content/usage/SKILL.md)
- [core/wren/tests/unit/test_cli_output.py](core/wren/tests/unit/test_cli_output.py)
- [core/wren/tests/unit/test_cube_cli.py](core/wren/tests/unit/test_cube_cli.py)
- [core/wren/tests/unit/test_json_values.py](core/wren/tests/unit/test_json_values.py)
- [core/wren/tests/unit/test_mcp_server.py](core/wren/tests/unit/test_mcp_server.py)
- [docs/core/reference/cli.md](docs/core/reference/cli.md)

</details>



## Purpose and Scope

This page documents the implementation of the Model Context Protocol (MCP) server in WrenAI (`wren serve mcp`), which exposes the Wren Semantic Engine's capabilities—governed SQL execution, schema inspection, structured cube queries, and semantic memory—directly to AI agents and IDE clients. It covers transport layers (`stdio` vs. `http`), initialization and runtime context (`ServeContext`), MDL staleness detection, tool definitions, write-governance flags, and client registration.

Sources: `core/wren/src/wren/mcp_server.py:1-35`, `core/wren/src/wren/serve_cli.py:121-182` [core/wren/src/wren/mcp_server.py:1-35](), [core/wren/src/wren/serve_cli.py:121-182]()

---

## 1. Transports: Stdio vs. HTTP

The `wren serve mcp` subcommand supports two distinct communication transports handled via `serve_mcp` in `core/wren/src/wren/serve_cli.py`:

*   **`stdio` (Default):** Runs the MCP server over standard input and output streams. This is designed for local IDE integrations (Claude Desktop, Cursor, VS Code) where the client spawns the `wren` process as a subprocess.
*   **`http`:** Binds an HTTP server to the configured `--host` and `--port` (defaulting to `127.0.0.1:8080`), exposing the streaming MCP endpoint at `/mcp`.

When launching either transport, WrenAI writes client-registration help guidance to `stderr` (via `_print_connection_help`) rather than `stdout`, ensuring that protocol channels on `stdio` are never polluted with human-readable banners.

```mermaid
graph TD
    Client["AI Agent / IDE Client"] -->|--transport stdio| StdioPipe["Stdin / Stdout Streams"]
    Client -->|--transport http| HttpServer["FastMCP HTTP Server (/mcp)"]
    
    StdioPipe --> CLI["wren serve mcp"]
    HttpServer --> CLI
    
    CLI --> SC["ServeContext Initialization"]
    SC --> Engine["WrenEngine Instance"]

    subgraph "Code Entity Space"
        CLI["serve_mcp() (core/wren/src/wren/serve_cli.py:121)"]
        SC["ServeContext (core/wren/src/wren/mcp_server.py:26)"]
        Engine["WrenEngine (core/wren/src/wren/engine.py)"]
    end
```
*Sources: `core/wren/src/wren/serve_cli.py:59-182`, `core/wren/src/wren/mcp_server.py:26-35` [core/wren/src/wren/serve_cli.py:59-182](), [core/wren/src/wren/mcp_server.py:26-35]()*

---

## 2. Runtime Context and MDL Staleness Checks

The server state is encapsulated inside the `ServeContext` dataclass, which is initialized once at startup and passed to all tool handlers:

```python
@dataclass
class ServeContext:
    project: Path
    engine: Any  # wren.engine.WrenEngine
    allow_write: bool
    no_connect: bool
```

### Staleness Validation (`_mdl_is_stale`)
Before dispatching queries or loading definitions, the server checks whether the compiled model definition manifest (`target/mdl.json`) is out of sync with project source files (`wren_project.yml`, `relationships.yml`, and directories like `models/`, `views/`, `cubes/`). 

The helper `_mdl_is_stale` compares file modification timestamps (`st_mtime`):

```python
def _mdl_is_stale(project: Path, mdl_path: Path) -> bool:
    mdl_mtime = mdl_path.stat().st_mtime
    for name in _SOURCE_FILES:
        f = project / name
        if f.exists() and f.stat().st_mtime > mdl_mtime:
            return True
    for dirname in _SOURCE_DIRS:
        d = project / dirname
        if not d.is_dir():
            continue
        for f in d.rglob("*"):
            if f.is_file() and f.stat().st_mtime > mdl_mtime:
                return True
    return False
```

Sources: `core/wren/src/wren/mcp_server.py:26-35`, `core/wren/src/wren/serve_cli.py:25-43` [core/wren/src/wren/mcp_server.py:26-35](), [core/wren/src/wren/serve_cli.py:25-43]()

---

## 3. Exposed Tools and Resources

The FastMCP server instance registers query tools, validation tools, structured metric queries, and semantic memory operations unless disabled by `--no-connect` or constrained by `--allow-write`.

```mermaid
graph TD
    FastMCPInstance["FastMCP Server Instance"] --> QueryTools["_register_query_tools()"]
    FastMCPInstance --> MemoryTools["Memory & Context Tools"]

    QueryTools --> RunSQL["run_sql(sql, limit)"]
    QueryTools --> DryRun["dry_run(sql)"]
    QueryTools --> QueryCube["query_cube(...)"]

    MemoryTools --> Recall["recall_queries()"]
    MemoryTools --> GetCtx["get_context()"]
    MemoryTools --> Store["store_query() [gated by allow_write]"]

    RunSQL --> LimitProbe["_query_with_limit_probe()"]
    QueryCube --> CubeProbe["_query_cube_with_limit_probe()"]

    subgraph "Code Entity Space"
        RunSQL["run_sql (core/wren/src/wren/mcp_server.py:100)"]
        DryRun["dry_run (core/wren/src/wren/mcp_server.py:113)"]
        QueryCube["query_cube (core/wren/src/wren/mcp_server.py:125)"]
        LimitProbe["_query_with_limit_probe (core/wren/src/wren/mcp_server.py:57)"]
        CubeProbe["_query_cube_with_limit_probe (core/wren/src/wren/mcp_server.py:74)"]
    end
```
*Sources: `core/wren/src/wren/mcp_server.py:94-174` [core/wren/src/wren/mcp_server.py:94-174]()*

### Query Execution & Truncation Probes
Query tools enforce strict output bounds via truncation probes:
*   **`run_sql`**: Executes arbitrary SQL against MDL models rather than raw database tables. Applies a default row limit of `1000` (`DEFAULT_ROW_LIMIT`) and a hard ceiling of `10000` (`MAX_ROW_LIMIT`). Negative limits are rejected. It relies on `_query_with_limit_probe` to perform an $N+1$ fetch to detect truncation.
*   **`dry_run`**: Validates user queries against the connected data source without materializing rows.
*   **`query_cube`**: Executes structured metric queries over MDL cubes, translating parameters (dimensions, measures, time dimensions with granularity and filters) into SQL via `cube_query_to_sql` from `wren_core`.

---

## 4. Allow-Write Flag and Security Gating

By default, write operations to semantic memory (such as persisting new natural language to SQL training pairs via `store_query`) are locked. 
*   Passing `--allow-write` to `wren serve mcp` activates state-mutating tool registrations.
*   Passing `--no-connect` puts the server into a transpile-only mode where execution tools (`run_sql`, `dry_run`, `query_cube`) are omitted, allowing schema inspection and translation without database connectivity.

Sources: `core/wren/src/wren/mcp_server.py:30-34`, `core/wren/src/wren/serve_cli.py:141-151` [core/wren/src/wren/mcp_server.py:30-34](), [core/wren/src/wren/serve_cli.py:141-151]()

---

## 5. Client Integration Guide

When `wren serve mcp` starts interactively, `_print_connection_help` generates snippets for registering the server with MCP-compatible clients:

### Claude Code / Codex (Stdio)
```bash
claude mcp add wren -e WREN_HOME=/path/to/.wren -- wren serve mcp
```

### IDE Configuration (`mcp.json` / Claude Desktop)
```json
{
  "mcpServers": {
    "wren": {
      "command": "wren",
      "args": ["serve", "mcp", "--project", "/path/to/project"],
      "env": {
        "WREN_HOME": "/home/user/.wren"
      }
    }
  }
}
```

### HTTP Transport Integration
When launched with `--transport http`:
```bash
wren serve mcp --transport http --port 8080
```
Clients can connect via Streamable HTTP at `http://127.0.0.1:8080/mcp`, or inspected using the MCP Inspector:
```bash
npx @modelcontextprotocol/inspector
```

Sources: `core/wren/src/wren/serve_cli.py:59-120` [core/wren/src/wren/serve_cli.py:59-120]()

---

# Page: Governed Query Path

# Governed Query Path

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/src/wren/agent_sql.py](core/wren/src/wren/agent_sql.py)
- [core/wren/src/wren/declared_default_check.py](core/wren/src/wren/declared_default_check.py)
- [core/wren/src/wren/governed_query.py](core/wren/src/wren/governed_query.py)
- [core/wren/src/wren/governed_stdio.py](core/wren/src/wren/governed_stdio.py)
- [core/wren/src/wren/service_presets.py](core/wren/src/wren/service_presets.py)
- [core/wren/tests/unit/test_declared_default_check.py](core/wren/tests/unit/test_declared_default_check.py)

</details>



## Purpose and Scope

This document details the architecture and implementation of the governed query path in WrenAI. The governed query path ensures that raw or agent-generated SQL cannot access unauthorized data, bypass semantic context, violate business-defined constraints, or exhaust system resources. It covers the secure stdio transport (`governed_stdio.py`), process-isolated execution and cancellation (`governed_query.py`), query shape analysis and authorization (`agent_sql.py`), read-only gating, syntax classification, declared-default validation (`declared_default_check.py`), and policy preset configurations (`service_presets.py`).

---

## 1. Governed Stdio Transport (`governed_stdio.py`)

The governed stdio protocol (`wren-governed/2` and `wren-governed/3`) provides a bounded, host-owned query transport mechanism. It accepts requests exclusively via standard input (`stdin`) and returns framed responses via standard output (`stdout`), preventing any command-line argument injection or credential leaks [core/wren/src/wren/governed_stdio.py:1-45]().

### Protocol Mechanics and Limits
- **Request Bounds**: `MAX_REQUEST` is set to `65,536` bytes [core/wren/src/wren/governed_stdio.py:39]().
- **Result Bounds**: `MAX_RESULT` is set to `1,048,576` bytes [core/wren/src/wren/governed_stdio.py:40]().
- **Closed Error Vocabulary**: `ERROR_MESSAGES` defines strict, sanitized error sentences (`invalid_request`, `model_not_found`, `cube_not_queryable`, `ungrounded_literal`, `declared_default_missing`, `declared_default_undetermined`, `policy_rejected`, `invalid_sql`, `execution_failed`, `timeout`, `datasource_unavailable`, `result_too_large`, `internal`) [core/wren/src/wren/governed_stdio.py:49-92](). None of the underlying exception details, file paths, or credentials are exposed in error frames.
- **Arrow Result Verification**: `_copy_remaining` checks logical Apache Arrow values before constructing Python rows to prevent out-of-memory allocations from oversized strings or nested arrays [core/wren/src/wren/governed_stdio.py:138-177]().

```
Sources: core/wren/src/wren/governed_stdio.py
```

---

## 2. Process Isolation and Cancellation (`governed_query.py`)

To guarantee absolute isolation and prompt termination for long-running or runaway queries, `governed_query.py` executes queries in child interpreters using anonymous pipes and process groups [core/wren/src/wren/governed_query.py:1-35]().

### `QueryLifetime` and Cancellation
The `QueryLifetime` class manages execution deadlines, thread-safe synchronization locks, and child process collections across multiple threads [core/wren/src/wren/governed_query.py:71-81]().

- **Deadline Enforcement**: `QueryLifetime.check()` raises `QueryCancelled` if cancelled, or `DatabaseTimeoutError` if `time.monotonic()` exceeds the absolute deadline [core/wren/src/wren/governed_query.py:86-91]().
- **Child Process Termination**: `_stop(process)` reaps worker processes and their process groups on POSIX systems, escalating from `SIGTERM` to `SIGKILL` [core/wren/src/wren/governed_query.py:41-70]().
- **Context Binding**: `QueryLifetime.bind()` acts as a context manager exposing the active lifetime via a `contextvars.ContextVar` (`_CURRENT`) [core/wren/src/wren/governed_query.py:28,92-100]().

```
Sources: core/wren/src/wren/governed_query.py
```

---

## 3. Query Shapes and Authorization (`agent_sql.py`)

The `agent_sql.py` module enforces opt-in private SQL execution over configured semantic models, parsing and qualifying statements before authorization takes place [core/wren/src/wren/agent_sql.py:1-25]().

### Query Shapes and Exception Hierarchy
- **`PrivateSQL`**: A Pydantic model enforcing schema rules and string length limits (`min_length=1`, `max_length=16384`) [core/wren/src/wren/agent_sql.py:167-170]().
- **`QueryShapeError`**: Raised when the output shape is unsupported (`unsupported_result_shape`) [core/wren/src/wren/agent_sql.py:54-64]().
- **`QueryFormError`**: Raised when SQL cannot be planned against bound models (e.g., unknown alias, join limit exceeded, correlated reference, parse error) [core/wren/src/wren/agent_sql.py:65-76]().
- **`DeclaredDefaultMissing`**: Subclass of `QueryFormError` indicating that the statement breaks declared default rules [core/wren/src/wren/agent_sql.py:78-82]().
- **`QueryDenied`**: Permission error raised for authorization failures (`query_denied:<sub>`), such as access to non-read-only queries, denied columns, or external sources [core/wren/src/wren/agent_sql.py:90-96]().

### View Expansion
Before structural validation or authorization checks run, views referenced in statements are expanded in place. Each view becomes a marked subquery over its underlying models so that denylist checks, source tracking, and declared rules evaluate against the actual underlying tables [core/wren/src/wren/agent_sql.py:21-25]().

```
Sources: core/wren/src/wren/agent_sql.py
```

---

## 4. Read-Only Gating and SQL Classification

The execution pipeline enforces strict read-only guarantees on all incoming query text.

- **Read-Only Checks**: Statements are inspected using `check_read_only_query()` to ensure they contain only safe analytical operations [core/wren/src/wren/agent_sql.py:46-51]().
- **Form Codes**: The set `FORM_CODES` defines recognized structural refusaLs such as `complexity_limit`, `recursive_query`, `join_limit`, `unsupported_source`, `unresolved_column`, `natural_join`, and `unsupported_function` [core/wren/src/wren/agent_sql.py:98-114]().

```
Sources: core/wren/src/wren/agent_sql.py
```

---

## 5. Declared Default Checking (`declared_default_check.py`)

The `DefaultsChecker` inspects parsed SQL expressions against semantic project manifests to ensure that business rules (such as row exclusions or required rate joins) are explicitly present in the query [core/wren/src/wren/declared_default_check.py:1-12]().

### Implementation Architecture
- **Pure SQL Inspection**: The checker operates strictly on parsed syntax trees and table/column origins (`_Origin`), ignoring rule prose, comments, or arbitrary string names [core/wren/src/wren/declared_default_check.py:3-12,35-45]().
- **`_Statement` Analysis**: The `_Statement` helper class traverses scopes, identifies active `WHERE`, `JOIN` (`ON`), `HAVING`, and `QUALIFY` clauses, and evaluates conjunctive and disjunctive predicates [core/wren/src/wren/declared_default_check.py:119-182]().
- **Atom Recognition**: Recognizes exclusion conditions (e.g., `NOT c.is_test`, `c.is_test = FALSE`, `COALESCE(c.is_test, FALSE) = FALSE`, anti-joins, and `NOT IN` constructs) to verify row exclusion rules [core/wren/tests/unit/test_declared_default_check.py:40-172]().

```
Sources: core/wren/src/wren/declared_default_check.py, core/wren/tests/unit/test_declared_default_check.py
```

---

## 6. Service Policy Presets (`service_presets.py`)

The `service_presets.py` module manages service configuration policy presets and prevents legacy configuration key usage [core/wren/src/wren/service_presets.py:1-8]().

### Key Validation Functions
- **`reject_legacy`**: Rejects pre-context-layer configuration keys (such as `dataset`, `adhoc`, `metadata`, `rules`, and `query_scope`), raising a `ValueError` with migration instructions [core/wren/src/wren/service_presets.py:23-46]().
- **`read_policy_presets`**: Validates operator-named presets, ensuring each override targets only permitted keys (`metadata_selection`, `policy`) [core/wren/src/wren/service_presets.py:48-67]().

```
Sources: core/wren/src/wren/service_presets.py
```

---

## Architecture Diagrams

### Diagram 1: Governed Query Path Execution Flow
This diagram maps natural language requests and raw SQL inputs from client/agent code into internal system components (`governed_stdio.py`, `agent_sql.py`, `DefaultsChecker`, and `WrenEngine`).

```mermaid
graph TD
    ClientAgent["ClientAgentInput"] -->|SendsPayload| GovernedStdio["governed_stdio.py"]
    GovernedStdio -->|ParsesSQL| AgentSQL["agent_sql.py"]
    AgentSQL -->|ExpandsViews| ViewReader["read_view_bodies"]
    AgentSQL -->|ValidatesReadOnly| ReadOnlyCheck["check_read_only_query"]
    AgentSQL -->|ChecksRules| DefaultsChecker["DefaultsChecker"]
    DefaultsChecker -->|ValidatesAST| DeclaredDefaults["declared_default_check.py"]
    DefaultsChecker -->|PassesSafeSQL| GovernedQuery["governed_query.py"]
    GovernedQuery -->|ExecutesIsolated| WrenEngine["WrenEngine"]
    WrenEngine -->|ReturnsArrowResults| GovernedStdio
```
Sources: `core/wren/src/wren/governed_stdio.py`, `core/wren/src/wren/agent_sql.py`, `core/wren/src/wren/declared_default_check.py`, `core/wren/src/wren/governed_query.py`

### Diagram 2: Process Lifetime & Cancellation Architecture
This diagram illustrates the relationship between query lifetime management, subprocess orchestration, and signal handling across code entities.

```mermaid
graph TD
    TaskThread["TaskExecutionThread"] -->|Instantiates| QueryLifetime["QueryLifetime"]
    QueryLifetime -->|BindsContext| ContextVar["_CURRENT"]
    QueryLifetime -->|EnforcesDeadline| TimeoutCheck["QueryLifetime.check"]
    QueryLifetime -->|SpawnsWorker| SubprocessPopen["subprocess.Popen"]
    SubprocessPopen -->|ManagedBy| ProcessStop["_stop"]
    ProcessStop -->|SendsSignal| PosixProcessGroup["os.killpg"]
    QueryLifetime -->|ExchangesPayload| Selector["selectors.DefaultSelector"]
```
Sources: `core/wren/src/wren/governed_query.py`

---

# Page: Warble Agent Runtime and serve-agent Example

# Warble Agent Runtime and serve-agent Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/src/wren/agent_project.py](core/wren/src/wren/agent_project.py)
- [core/wren/src/wren/agent_service.py](core/wren/src/wren/agent_service.py)
- [core/wren/src/wren/project_fingerprint.py](core/wren/src/wren/project_fingerprint.py)
- [core/wren/tests/unit/test_agent_service.py](core/wren/tests/unit/test_agent_service.py)
- [examples/serve-agent/planner-client/client.mjs](examples/serve-agent/planner-client/client.mjs)

</details>



This page documents the Warble Agent Runtime and the `serve-agent` example implementation within WrenAI [core/wren/src/wren/agent_service.py:1-1()]. It details how agent projects are discovered, bound, fingerprinted, protected via Cedar policies, and integrated with external planners through the Model Context Protocol (MCP) and IPC mechanisms.

---

## 1. Agent Runtime Architecture and Project Binding

The Warble agent runtime manages profile-bound stdio agent execution and governed direct MCP facades [core/wren/src/wren/agent_service.py:1-1()]. Project discovery and trusted state handling are coordinated via `agent_project.py` [core/wren/src/wren/agent_project.py:1-102].

### Discovery and Profile Pinned Enforcement
- `discover(explicit: Path | None) -> Path`: Resolves the project root by checking either an explicit path or walking up parent directories from the current working directory until `wren_project.yml` is found [core/wren/src/wren/agent_project.py:17-30].
- `require_profile_pin(project: Path) -> None`: Refuses to resolve a connection through a machine-wide active profile. A bound project must explicitly pin its connection profile in `wren_project.yml` [core/wren/src/wren/agent_project.py:32-46].
- `contained(root: Path, relative: str) -> Path`: Validates that requested file paths remain strictly relative to the project root and point to regular files [core/wren/src/wren/agent_project.py:48-53].

### Project Class and Execution Limits
The `Project` class manages the context snapshot, planner documents, and engine instances [core/wren/src/wren/agent_project.py:55-102]. Execution parameters are validated using `execution_from_config(config: dict) -> Execution` [core/wren/src/wren/agent_service.py:119-164], which parses limits like `deadline_ms`, `max_sql_attempts`, thinking configurations, and anchor dates (`as_of`) [core/wren/src/wren/agent_service.py:105-164].

```mermaid
graph TD
    A["discover"] -->|Locate| B["wren_project.yml"]
    B -->|Check Pin| C["require_profile_pin"]
    C -->|Instantiate| D["Project"]
    D -->|Builds| E["Snapshot"]
    D -->|Fingerprints| F["project_fingerprint"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for project binding and initialization.*

Sources: [core/wren/src/wren/agent_project.py:1-101](), [core/wren/src/wren/agent_service.py:105-183]()

---

## 2. Context Snapshots and Project Fingerprints

Project integrity and change detection rely on pure filesystem fingerprint algorithms defined in `project_fingerprint.py` [core/wren/src/wren/project_fingerprint.py:1-172].

### Fingerprinting Algorithm
- `project_digest(root: Path) -> str`: Computes a SHA-256 hash over covered source files (`wren_project.yml`, `relationships.yml`, `cubes.yml`, `dashboards.yml`, `instructions.md`, and directories `models/`, `cubes/`, `views/`, `knowledge/`) [core/wren/src/wren/project_fingerprint.py:18-86].
- On POSIX systems, `_descriptor_digest(root)` uses captured directory descriptors (`os.open` with `O_DIRECTORY` and `O_NOFOLLOW`) to prevent symlink race conditions and directory replacements [core/wren/src/wren/project_fingerprint.py:84-112].
- `_hash_source(stream, name, digest)` frames files with their exact `fstat` byte length, throwing `SourceChangedDuringRead` if file sizes change concurrently [core/wren/src/wren/project_fingerprint.py:50-67].

```mermaid
graph TD
    A["project_digest"] -->|POSIX Mode| B["_descriptor_digest"]
    A -->|Fallback Mode| C["_path_digest"]
    B -->|Open Trusted FDs| D["_hash_entries"]
    D -->|Check Length & Fstat| E["_hash_source"]
    E -->|SHA-256 Update| F["digest.hexdigest"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Code Entity flow for project fingerprint generation and tamper resistance.*

Sources: [core/wren/src/wren/project_fingerprint.py:1-172](), [core/wren/src/wren/agent_project.py:82-96]()

---

## 3. Service Configuration and Cedar Policies

The agent service binds structured execution parameters with Cedar policy enforcement [core/wren/src/wren/agent_service.py:1-208]. 

### Service Lifecycle and Policy Integration
- `create_service(...)` initializes the agent service with a project root, connection profile, service configuration file, and runtime compiler paths [core/wren/tests/unit/test_agent_service.py:57-113].
- Cedar policies regulate capabilities such as `invoke_component`, `execute_query`, and `receive_answer` [core/wren/tests/unit/test_agent_service.py:193-203].
- Concurrency conflicts and resource exhaustion are handled via `Conflict` (raising session revision mismatches or busy states) and `BudgetExhausted` exceptions [core/wren/src/wren/agent_service.py:188-208].

```mermaid
graph TD
    A["create_service"] -->|Read Config| B["service.yml"]
    B -->|Evaluate Policy| C["policy.cedar"]
    C -->|Enforce Access| D["execute"]
    D -->|Check Revision| E["Conflict"]
    D -->|Track Budget| F["BudgetExhausted"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Policy evaluation and exception routing in agent service execution.*

Sources: [core/wren/src/wren/agent_service.py:188-208](), [core/wren/tests/unit/test_agent_service.py:57-113]()

---

## 4. `examples/serve-agent` Walkthrough and Planner Client

The `examples/serve-agent` directory provides an end-to-end integration testbed using an external Model Context Protocol (MCP) planner client (`client.mjs`) [examples/serve-agent/planner-client/client.mjs:1-120].

### Client Workflow
- `client.mjs` acts as an independent Pi planner with an MCP client over `StdioClientTransport` [examples/serve-agent/planner-client/client.mjs:7-67].
- It reads configuration, questions, and trace output paths from command-line arguments [examples/serve-agent/planner-client/client.mjs:10-13].
- Tool execution is governed by `serviceReplyTimeoutMs` and bounded tool call budgets (`tool_budget`), writing immutable JSON trace outputs safely using exclusive file flags (`O_EXCL`, `O_NOFOLLOW`) [examples/serve-agent/planner-client/client.mjs:15-54].

```mermaid
graph TD
    A["client.mjs"] -->|StdioClientTransport| B["agent_service.py"]
    B -->|MCP Protocol| C["FastMCP Server"]
    C -->|Governed Query| D["Project"]
    D -->|Transforms SQL| E["wren-core"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4: Integration walkthrough connecting external planner client to agent runtime.*

Sources: [examples/serve-agent/planner-client/client.mjs:1-119](), [core/wren/src/wren/agent_service.py:1-35]()

---

# Page: wren-context-loader (Rust)

# wren-context-loader (Rust)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren-context-loader/src/catalog.rs](core/wren-context-loader/src/catalog.rs)
- [core/wren-context-loader/src/consumers.rs](core/wren-context-loader/src/consumers.rs)
- [core/wren-context-loader/src/digest.rs](core/wren-context-loader/src/digest.rs)
- [core/wren-context-loader/src/main.rs](core/wren-context-loader/src/main.rs)
- [core/wren-context-loader/src/project.rs](core/wren-context-loader/src/project.rs)
- [core/wren-context-loader/src/source_fs.rs](core/wren-context-loader/src/source_fs.rs)
- [core/wren-context-loader/tests/consumer_lineage.rs](core/wren-context-loader/tests/consumer_lineage.rs)
- [core/wren-context-loader/tests/declared_defaults_catalog.rs](core/wren-context-loader/tests/declared_defaults_catalog.rs)
- [core/wren-context-loader/tests/digest.rs](core/wren-context-loader/tests/digest.rs)
- [core/wren-context-loader/tests/project_reading.rs](core/wren-context-loader/tests/project_reading.rs)
- [core/wren-context-loader/tests/semantics_catalog.rs](core/wren-context-loader/tests/semantics_catalog.rs)
- [core/wren-context-loader/tests/view_columns_catalog.rs](core/wren-context-loader/tests/view_columns_catalog.rs)
- [core/wren/src/wren/context_adapter.py](core/wren/src/wren/context_adapter.py)

</details>



## Purpose and Scope
The `wren-context-loader` crate is a Rust library and binary (`wren-context-loader`) that compiles a split-file Wren Semantic Layer (MDL) project into Warble's `ContextLoader` input format. It parses authored YAML projects (`schema_version: 2` through `5` layouts), extracts capability catalogs, builds lineage graphs from consumer artifacts, computes cryptographic project digests, and emits a prepared-context document for external AI agent runtimes without requiring Warble to depend directly on the Wren core engine.

---

## 1. Project Assembly and `MdlContext`

The loader consumes authored files (`wren_project.yml`, `models/<name>/metadata.yml`, `relationships.yml`, `cubes/<name>/metadata.yml`, and `views/<name>/{metadata,sql}.yml`) and assembles them into a canonical `wren_core_base::mdl::Manifest`. 

Execution concerns such as expanding `ref_sql` or resolving calculated columns are deferred since the front-end operates without live data access.

```mermaid
graph TD
    A["wren_project.yml"] -->|read_project_dir| B["ProjectSources"]
    C["models/metadata.yml"] --> B
    D["relationships.yml"] --> B
    E["cubes/metadata.yml"] --> B
    B -->|assemble| F["LoadedProject"]
    F -->|Manifest| G["wren_core_base::mdl::Manifest"]
    
    classDef default stroke:#333,stroke-width:2px;
```
*Figure 1: Project assembly data flow from authored source files to the canonical MDL manifest.*

- **Files and Symbols**: 
  - `core/wren-context-loader/src/project.rs` defines `LoadedProject`, `ProjectSnapshot`, `LoadError`, and `assemble` [core/wren-context-loader/src/project.rs:1-48]().
  - Schema version validation is handled by `validate_native_schema_version` supporting versions 1 through 5 [core/wren-context-loader/src/project.rs:131-156]().
  - Tests validating project reading behaviors are located in `core/wren-context-loader/tests/project_reading.rs:1-201`.

Sources: `core/wren-context-loader/src/project.rs:1-183`, `core/wren-context-loader/tests/project_reading.rs:1-201`

---

## 2. Capability Catalog and Declared Defaults

The **capability catalog** represents the descriptive, SQL-free slice of a Wren project designed to be handed to a planner outside the data zone. It extracts names, types, descriptions, relationships, cube members, and declared default rule identifiers from `knowledge/rules/*.md` front-matter.

```mermaid
graph TD
    R["knowledge/rules/*.md"] -->|read_knowledge_rules| C["CapabilityCatalog"]
    M["models/metadata.yml"] -->|capability_catalog| C
    V["views/metadata.yml"] -->|capability_catalog| C
    C -->|catalog_document| J["catalog.json"]
    
    classDef default stroke:#333,stroke-width:2px;
```
*Figure 2: Capability catalog generation pipeline mapping rule files and metadata to JSON descriptors.*

- **Files and Symbols**:
  - `core/wren-context-loader/src/catalog.rs` defines `CATALOG_VERSION` (version 1), `CatalogModel`, `CatalogColumn`, `CatalogRelationship`, and `CatalogCube` [core/wren-context-loader/src/catalog.rs:1-188]().
  - `core/wren-context-loader/tests/declared_defaults_catalog.rs` tests `declared_default_ids` extraction and front-matter preservation [core/wren-context-loader/tests/declared_defaults_catalog.rs:1-192]().
  - `core/wren-context-loader/tests/semantics_catalog.rs` tests semantic rule declarations [core/wren-context-loader/tests/semantics_catalog.rs:1-181]().
  - `core/wren-context-loader/tests/view_columns_catalog.rs` verifies view column assertions [core/wren-context-loader/tests/view_columns_catalog.rs:1-187]().

Sources: `core/wren-context-loader/src/catalog.rs:1-188`, `core/wren-context-loader/tests/declared_defaults_catalog.rs:1-192`, `core/wren-context-loader/tests/semantics_catalog.rs:1-181`, `core/wren-context-loader/tests/view_columns_catalog.rs:1-187`

---

## 3. Consumer Parsing and Lineage Graph

Consumer artifacts—specifically confirmed natural language queries stored under `knowledge/sql/<slug>.md` and declarative dashboard specs in `dashboards.yml`—establish downstream lineage dependencies against the semantic layer.

```mermaid
graph TD
    K["knowledge/sql/slug.md"] -->|knowledge_sql| P["ParsedQuery"]
    D["dashboards.yml"] -->|parse_dashboards| E["DashboardSpec"]
    P -->|sql_table_names| S["sqlparser::Parser"]
    P -->|sql_column_names| S
    S -->|RelationReference| L["LineageGraph"]
    
    classDef default stroke:#333,stroke-width:2px;
```
*Figure 3: Consumer lineage analysis mapping raw SQL statements to semantic layer dependencies.*

- **Files and Symbols**:
  - `core/wren-context-loader/src/consumers.rs` implements `knowledge_sql`, `parse_dashboards`, `sql_table_names`, and `sql_column_names` using `sqlparser` (`GenericDialect`) [core/wren-context-loader/src/consumers.rs:1-158]().
  - `core/wren-context-loader/tests/consumer_lineage.rs` exercises relationship calculations, multi-hop dependencies, and fallback degradation paths [core/wren-context-loader/tests/consumer_lineage.rs:1-193]().

Sources: `core/wren-context-loader/src/consumers.rs:1-158`, `core/wren-context-loader/tests/consumer_lineage.rs:1-193`

---

## 4. Project Digest and Content Hashing

To detect modifications, the loader computes a lowercase hex SHA-256 content digest over covered source files (`wren_project.yml`, `relationships.yml`, `cubes.yml`, `dashboards.yml`, `instructions.md`, and files under `models/`, `cubes/`, `views/`, and `knowledge/`).

- **Files and Symbols**:
  - `core/wren-context-loader/src/digest.rs` implements `project_digest`, `is_hidden`, and `source_name` [core/wren-context-loader/src/digest.rs:1-178]().
  - `core/wren-context-loader/tests/digest.rs` verifies stability, sensitivity to byte mutations, and exclusion of build artifacts like `target/` [core/wren-context-loader/tests/digest.rs:1-186]().

Sources: `core/wren-context-loader/src/digest.rs:1-178`, `core/wren-context-loader/tests/digest.rs:1-186`

---

## 5. Native Source-Tree Access and Security

On Unix platforms, source tree traversal avoids TOCTOU race conditions by opening directories using `openat` with `O_DIRECTORY |O_NOFOLLOW` flags.

- **Files and Symbols**:
  - `core/wren-context-loader/src/source_fs.rs` defines `SourceDir`, `open_root`, `open_dir`, `open_dir_if_exists`, and `entry_kind` [core/wren-context-loader/src/source_fs.rs:1-175]().

Sources: `core/wren-context-loader/src/source_fs.rs:1-175`

---

## 6. CLI Binary and Prepared-Context Document

The standalone binary compiles the project and outputs the serialized JSON context or capability catalog. Unparseable semantic layers are encapsulated gracefully with `parseable: false` rather than aborting execution.

- **Files and Symbols**:
  - `core/wren-context-loader/src/main.rs` implements `main`, argument parsing (`parse_args`), size checks (`check_output_sizes`), and atomic file persistence (`write_output`) [core/wren-context-loader/src/main.rs:1-178]().

Sources: `core/wren-context-loader/src/main.rs:1-178`

---

# Page: Agent Framework SDKs

# Agent Framework SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/wren-langchain/CHANGELOG.md](sdk/wren-langchain/CHANGELOG.md)
- [sdk/wren-langchain/pyproject.toml](sdk/wren-langchain/pyproject.toml)
- [sdk/wren-langchain/src/wren_langchain/__init__.py](sdk/wren-langchain/src/wren_langchain/__init__.py)
- [sdk/wren-pydantic/CHANGELOG.md](sdk/wren-pydantic/CHANGELOG.md)
- [sdk/wren-pydantic/pyproject.toml](sdk/wren-pydantic/pyproject.toml)
- [sdk/wren-pydantic/src/wren_pydantic/__init__.py](sdk/wren-pydantic/src/wren_pydantic/__init__.py)

</details>



The Agent Framework SDKs provide high-level Python adapters that expose a CLI-prepared Wren project as a toolkit for popular AI agent frameworks. These SDKs allow agents to perform schema resolution, memory recall, and governed SQL execution by leveraging the underlying semantic layer (MDL) and memory subsystem [sdk/wren-langchain/pyproject.toml:31-32](), [sdk/wren-pydantic/pyproject.toml:31-32]().

### Overview of Integration
Wren AI supports two primary Python agent frameworks. Each SDK acts as a thin wrapper around the `wrenai` core logic, ensuring that business rules captured in instructions and context indexed in memory are available to the LLM [sdk/wren-langchain/pyproject.toml:5-15](), [sdk/wren-pydantic/pyproject.toml:5-15]().

| Framework | Package Name | Primary Use Case |
| --- | --- | --- |
| **LangChain / LangGraph** | `wren-langchain` | Building ReAct agents or complex stateful graphs with LangGraph [sdk/wren-langchain/pyproject.toml:6-16]() |
| **Pydantic AI** | `wren-pydantic` | Building agents with strong type safety and structured output support [sdk/wren-pydantic/pyproject.toml:6-16]() |

### Bridging Natural Language to Code Entities

The following diagrams illustrate how the SDKs bridge the "Natural Language Space" (user questions) to the "Code Entity Space" (Wren's internal planning and execution components).

**SDK Orchestration Flow**
This diagram shows how a `WrenToolkit` instance coordinates between framework-specific tools and the core `wrenai` CLI/SDK logic.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    User["UserQuestion"]
  end

  subgraph "AgentFrameworkSDKs"
    WT["WrenToolkit"]
    subgraph "Tools"
      WQ["wren_query"]
      WDP["wren_dry_plan"]
      WFC["wren_fetch_context"]
    end
  end

  subgraph "CodeEntitySpace"
    WE["WrenEngine"]
    MS["MemoryStore"]
    CTER["cte_rewriter.py"]
    Conn["ConnectorABC"]
  end

  User --> WT
  WT --> WQ & WDP & WFC
  WQ --> WE
  WFC --> MS
  WE --> CTER
  CTER --> Conn
```
Sources: [sdk/wren-langchain/pyproject.toml:30-41](), [sdk/wren-pydantic/pyproject.toml:30-37](), [sdk/wren-langchain/src/wren_langchain/__init__.py:3-15](), [sdk/wren-pydantic/src/wren_pydantic/__init__.py:5-15]()

**Query Execution Sequence**
This sequence traces a request from an LLM tool call through the SDK components to the governed SQL output.

```mermaid
sequenceDiagram
  participant LLM as "LLM / Agent"
  participant SDK as "WrenToolkit (SDK)"
  participant Core as "WrenEngine (Python)"
  participant Rust as "wren-core-py (Python Bindings)"
  participant DB as "Data Source"

  LLM->>SDK: call wren_query(sql)
  SDK->>Core: query(sql)
  Core->>Rust: transform_sql(sql)
  Rust-->>Core: Transpiled SQL (CTEs)
  Core->>DB: execute via ConnectorABC
  DB-->>LLM: Result (pyarrow.Table)
```
Sources: [sdk/wren-langchain/src/wren_langchain/__init__.py:3-15](), [sdk/wren-pydantic/src/wren_pydantic/__init__.py:5-15]()

---

### [wren-langchain: LangChain and LangGraph Integration](#6.1)

The `wren-langchain` SDK provides a `WrenToolkit` [sdk/wren-langchain/src/wren_langchain/__init__.py:3-3]() that integrates with LangChain agents and LangGraph state graphs. It exposes runtime tools (`wren_query`, `wren_dry_plan`, `wren_list_models`) and memory tools (`wren_fetch_context`, `wren_recall_queries`, `wren_store_query`). 

The toolkit automatically detects memory index availability and generates system prompts incorporating project instructions. For details, see [wren-langchain: LangChain and LangGraph Integration](#6.1).

### [wren-pydantic: Pydantic AI Integration](#6.2)

The `wren-pydantic` SDK is tailored for Pydantic AI [sdk/wren-pydantic/src/wren_pydantic/__init__.py:5-5](), focusing on type safety and structured outputs. It provides a `toolset()` method returning a `FunctionToolset` compatible with Pydantic AI agents, along with automatic `ModelRetry` conversion for SQL errors and strict validation. For details, see [wren-pydantic: Pydantic AI Integration](#6.2).

### [Shared SDK Internals: Prompts and Providers](#6.3)

Both SDKs share internal infrastructure for instruction generation (`_prompt.py`, `_instructions.py`), MDL source providers, and conftest test fixtures. For details, see [Shared SDK Internals: Prompts and Providers](#6.3).

### Shared Prerequisites
Both SDKs require a CLI-prepared Wren project. Before initializing `WrenToolkit.from_project()`, ensure the project is set up:
1. `wren profile add` — Setup connection credentials.
2. `wren context init` — Initialize project structure.
3. `wren context build` — Produces the `target/mdl.json` manifest.
4. `wren memory index` — (Optional) Required for memory tools.

Sources: [sdk/wren-langchain/pyproject.toml:30-41](), [sdk/wren-pydantic/pyproject.toml:30-37]()

---

# Page: wren-langchain: LangChain and LangGraph Integration

# wren-langchain: LangChain and LangGraph Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/wren-langchain/CHANGELOG.md](sdk/wren-langchain/CHANGELOG.md)
- [sdk/wren-langchain/pyproject.toml](sdk/wren-langchain/pyproject.toml)
- [sdk/wren-langchain/src/wren_langchain/__init__.py](sdk/wren-langchain/src/wren_langchain/__init__.py)
- [sdk/wren-langchain/src/wren_langchain/_envelope.py](sdk/wren-langchain/src/wren_langchain/_envelope.py)
- [sdk/wren-langchain/src/wren_langchain/_toolkit.py](sdk/wren-langchain/src/wren_langchain/_toolkit.py)
- [sdk/wren-langchain/tests/integration/test_runtime_tools.py](sdk/wren-langchain/tests/integration/test_runtime_tools.py)
- [sdk/wren-langchain/tests/unit/test_envelope.py](sdk/wren-langchain/tests/unit/test_envelope.py)
- [sdk/wren-langchain/tests/unit/test_toolkit_runtime.py](sdk/wren-langchain/tests/unit/test_toolkit_runtime.py)
- [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py](sdk/wren-pydantic/src/wren_pydantic/_toolkit.py)
- [sdk/wren-pydantic/tests/unit/test_toolkit_runtime.py](sdk/wren-pydantic/tests/unit/test_toolkit_runtime.py)

</details>



The `wren-langchain` package bridges the Wren AI semantic engine and the LangChain/LangGraph ecosystem. It attaches a CLI-prepared Wren project to an AI agent as a structured toolkit, restricting generated SQL to the business logic, relationships, and calculations defined in the semantic layer (MDL).

Sources: `[sdk/wren-langchain/src/wren_langchain/__init__.py:1-15]()`, `[sdk/wren-langchain/pyproject.toml:5-16]()`

---

## 1. WrenToolkit Initialization and Architecture

The core facade is `WrenToolkit`, which orchestrates project loading, profile resolution, and tool generation. Instantiation is typically handled via the `WrenToolkit.from_project()` factory method, which inspects project metadata, resolves connection profiles, and prepares the underlying `WrenEngine` [sdk/wren-langchain/src/wren_langchain/_toolkit.py:29-52]().

### Initialization and Code Entity Mapping

The diagram below maps natural language space queries and agent initialization requests to code entities within `wren-langchain` and `wrenai`.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Init["Agent_Bootstrap_Request"]
        NL_Query["Natural_Language_Data_Question"]
    end

    subgraph "Code_Entity_Space"
        DT["WrenToolkit.from_project()"] --> MDS["ProjectMDLSource"]
        DT --> PCP["ProfileConnectionProvider"]
        DT --> LMP["LocalLanceDBMemoryProvider"]
        DT --> WE["WrenEngine"]
        WE --> QC["_engine_with_connector()"]
    end

    NL_Init --> DT
    NL_Query --> WE
```
Sources: `[sdk/wren-langchain/src/wren_langchain/_toolkit.py:29-52]()`, `[sdk/wren-langchain/src/wren_langchain/_toolkit.py:151-171]()`

---

## 2. LLM-Facing Tools and Envelope Serialization

`WrenToolkit` exposes runtime tools and memory tools to agents [sdk/wren-langchain/src/wren_langchain/_toolkit.py:97-122](). All tool responses follow a strict envelope contract defined in `_envelope.py` to ensure type safety and proper serialization for LLM consumers [sdk/wren-langchain/src/wren_langchain/_envelope.py:1-6]().

### Available Toolkit Tools

| Tool Name | Purpose | Return Type / Structure |
| :--- | :--- | :--- |
| `wren_query` | Execute SQL through Wren's semantic layer. | Arrow Table converted to JSON rows (capped) `[sdk/wren-langchain/src/wren_langchain/_envelope.py:77-95]()` |
| `wren_dry_plan` | Plan SQL without execution; verifies MDL targets. | Expanded target-dialect SQL string `[sdk/wren-langchain/src/wren_langchain/_toolkit.py:80-86]()` |
| `wren_list_models` | List project models with column counts and descriptions. | JSON manifest summary `[sdk/wren-langchain/src/wren_langchain/_toolkit.py:103-122]()` |
| `wren_fetch_context` | Retrieve schema and business context for a question. | Semantic context dict |
| `wren_recall_queries` | Surface similar past NL→SQL pairs as few-shot examples. | Recalled pairs list |
| `wren_store_query` | Persist a confirmed NL→SQL pair for future recall. | Confirmation string |

### Envelope Contract and Serialization Helpers

Tool responses are wrapped via `make_success` and `make_error`, utilizing recursive safety transformations [sdk/wren-langchain/src/wren_langchain/_envelope.py:77-125]().

- **`json_safe()`**: Recursively converts non-JSON types (such as `datetime`, `date`, `time` to ISO 8601 strings, and `Decimal` to string to preserve numeric precision) [sdk/wren-langchain/src/wren_langchain/_envelope.py:20-38]().
- **`cap_size()`**: Enforces maximum payload boundaries (default 16KB for content, 4KB for metadata) returning truncation sentinels when limits are exceeded [sdk/wren-langchain/src/wren_langchain/_envelope.py:16-17](), `[sdk/wren-langchain/src/wren_langchain/_envelope.py:41-53]().`
- **`redact_secrets()`**: Scans nested dictionaries and lists case-insensitively for keys matching patterns like `password`, `secret`, `token`, or `credential`, masking them with `***` [sdk/wren-langchain/src/wren_langchain/_envelope.py:15](), `[sdk/wren-langchain/src/wren_langchain/_envelope.py:56-74]().`

Sources: `[sdk/wren-langchain/src/wren_langchain/_envelope.py:1-125]()`, `[sdk/wren-langchain/src/wren_langchain/_toolkit.py:97-122]()`

---

## 3. MDL Source Providers and Memory Auto-Detection

### MDL Source Management
The toolkit relies on `ProjectMDLSource` to retrieve the compiled manifest (`target/mdl.json`) [sdk/wren-langchain/src/wren_langchain/_toolkit.py:157](). Manifest bytes are base64-encoded and passed into the underlying `WrenEngine` initialization parameters [sdk/wren-langchain/src/wren_langchain/_toolkit.py:158-163]().

### Memory Auto-Detection and Configuration
Memory capabilities are managed by `LocalLanceDBMemoryProvider` or `NoopMemoryProvider` [sdk/wren-langchain/src/wren_langchain/_toolkit.py:38-43](). 
- **Auto-Detection**: The toolkit checks for the presence of the `.wren/memory/` directory within the project path and verifies that the `memory` package extra is installed `[sdk/wren-langchain/pyproject.toml:66-73]()`. If absent, memory tools are automatically excluded from `get_tools()` [sdk/wren-langchain/src/wren_langchain/_toolkit.py:114-122]().
- **Write-Gating**: The `include_memory_write` parameter controls whether the `wren_store_query` mutation tool is registered alongside read-only search tools [sdk/wren-langchain/src/wren_langchain/_toolkit.py:100-121]().

Sources: `[sdk/wren-langchain/pyproject.toml:66-73]()`, `[sdk/wren-langchain/src/wren_langchain/_toolkit.py:38-43](),` `[sdk/wren-langchain/src/wren_langchain/_toolkit.py:114-122]()`

---

## 4. System Prompt Generation (`system_prompt()`)

The `system_prompt()` method compiles runtime workflow rules, tool descriptions derived from active tool definitions, and project instructions from `instructions.md` [sdk/wren-langchain/src/wren_langchain/_toolkit.py:124-147]().

### Prompt Generation and Code Entity Mapping

The diagram below connects natural language agent prompts to the internal toolkit and provider code structures.

```mermaid
graph LR
    subgraph "Natural_Language_Prompt_Space"
        SP["toolkit.system_prompt()"]
        INSTRUCTION["instructions.md"]
    end

    subgraph "Code_Entity_Space"
        BT["build_system_prompt()"]
        GT["toolkit.get_tools()"]
        MS["_prompt.py"]
    end

    SP --> BT
    BT --> GT
    BT --> MS
    INSTRUCTION --> SP
```
Sources: `[sdk/wren-langchain/src/wren_langchain/_toolkit.py:124-147]()`, `[sdk/wren-langchain/src/wren_langchain/_prompt.py:1-2]()`

---

## 5. Direct Python API and Profile Resolution

### Direct Execution API
In addition to agent toolsets, `WrenToolkit` exposes synchronous methods for programmatic evaluations `[sdk/wren-langchain/src/wren_langchain/_toolkit.py:63-93]()`:
- `toolkit.query(sql, limit, properties)`: Executes SQL through the semantic layer, returning a PyArrow table `[sdk/wren-langchain/src/wren_langchain/_toolkit.py:63-78]()`.
- `toolkit.dry_plan(sql, properties)`: Validates and plans SQL through MDL, returning expanded target dialect SQL `[sdk/wren-langchain/src/wren_langchain/_toolkit.py:80-86]()`.
- `toolkit.dry_run(sql, properties)`: Validates query semantics against the underlying database without pulling rows `[sdk/wren-langchain/src/wren_langchain/_toolkit.py:88-93]()`.

### Profile Resolution Chain
Connection profile parameters (such as credentials, endpoints, and data source types) are resolved using the following order of precedence:
1. **Explicit argument**: Passed directly during initialization.
2. **Project default**: Defined via the `profile:` property in `wren_project.yml`.
3. **Globally active profile**: Selected through the local environment configuration in `~/.wren/profiles.yml`.

Sources: `[sdk/wren-langchain/src/wren_langchain/_toolkit.py:63-93]()`

---

## 6. Compatibility and Installation

`wren-langchain` requires Python `>=3.11` and integrates with `langchain >=1.0` and `wrenai >=0.13.1` `[sdk/wren-langchain/pyproject.toml:10-41]()`. 

Database connector dependencies are exposed as optional extras matching the project's target data source `[sdk/wren-langchain/pyproject.toml:43-64]()`:
```bash
pip install "wren-langchain[postgres,memory]"
```

Sources: `[sdk/wren-langchain/pyproject.toml:1-127]()`

---

# Page: wren-pydantic: Pydantic AI Integration

# wren-pydantic: Pydantic AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/wren-langchain/src/wren_langchain/_providers/mdl_source.py](sdk/wren-langchain/src/wren_langchain/_providers/mdl_source.py)
- [sdk/wren-langchain/src/wren_langchain/_toolkit.py](sdk/wren-langchain/src/wren_langchain/_toolkit.py)
- [sdk/wren-langchain/tests/conftest.py](sdk/wren-langchain/tests/conftest.py)
- [sdk/wren-langchain/tests/unit/test_providers_mdl.py](sdk/wren-langchain/tests/unit/test_providers_mdl.py)
- [sdk/wren-langchain/tests/unit/test_toolkit_runtime.py](sdk/wren-langchain/tests/unit/test_toolkit_runtime.py)
- [sdk/wren-pydantic/CHANGELOG.md](sdk/wren-pydantic/CHANGELOG.md)
- [sdk/wren-pydantic/pyproject.toml](sdk/wren-pydantic/pyproject.toml)
- [sdk/wren-pydantic/src/wren_pydantic/__init__.py](sdk/wren-pydantic/src/wren_pydantic/__init__.py)
- [sdk/wren-pydantic/src/wren_pydantic/_providers/mdl_source.py](sdk/wren-pydantic/src/wren_pydantic/_providers/mdl_source.py)
- [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py](sdk/wren-pydantic/src/wren_pydantic/_toolkit.py)
- [sdk/wren-pydantic/tests/conftest.py](sdk/wren-pydantic/tests/conftest.py)
- [sdk/wren-pydantic/tests/unit/test_providers_mdl.py](sdk/wren-pydantic/tests/unit/test_providers_mdl.py)
- [sdk/wren-pydantic/tests/unit/test_toolkit_runtime.py](sdk/wren-pydantic/tests/unit/test_toolkit_runtime.py)

</details>



`wren-pydantic` provides a native integration for [Pydantic AI](https://ai.pydantic.dev/), allowing developers to attach a CLI-prepared Wren project to an agent as a set of structured tools. Unlike the LangChain integration which supports asynchronous execution, `wren-pydantic` is currently sync-only and focuses on leveraging Pydantic AI's robust structured output and dependency injection capabilities.

## Overview and Purpose

The primary entry point for the integration is the `WrenToolkit` class defined in `sdk/wren-pydantic/src/wren_pydantic/_toolkit.py`. It serves as a bridge between a Wren project's semantic layer (MDL) and the Pydantic AI `Agent`. It automates the exposure of tools for SQL generation, dry-planning, and memory retrieval while handling error conversion into Pydantic AI's native `ModelRetry` exceptions to facilitate self-correction by the LLM.

### Key Features
- **Project-Based Initialization**: Load a full context layer directly from a `wren_project.yml` file via `WrenToolkit.from_project()` [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:31-173]().
- **Structured Toolset**: Automatically generates a `FunctionToolset` compatible with Pydantic AI [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:68-102]().
- **System Instructions**: Generates a dynamic instructions string based on the current project's MDL and toolset [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:104-120]().
- **ModelRetry Integration**: Converts Wren-specific execution errors into LLM retries via Pydantic AI tool declarations [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:123-154]().
- **Context Mixing**: Supports `takes_ctx=True` to allow Wren tools to coexist with agent-specific dependencies (`deps_type`) [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:70-71]().

Sources: [sdk/wren-pydantic/src/wren_pydantic/__init__.py:1-15](), [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:31-173]()

---

## Technical Architecture and Data Flow

The `wren-pydantic` SDK acts as a high-level wrapper around the `wrenai` core package. It orchestrates the flow from a natural language request to a governed SQL result by managing the lifecycle of the `WrenEngine` and `ProjectMDLSource`.

### Tool Execution Flow

The following diagram illustrates how a Pydantic AI `Agent` interacts with `WrenToolkit` to resolve a query, bridging the Natural Language space to the Code Entity space.

**Diagram: Pydantic AI to WrenAI Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Agent["Agent[MyDeps]"] -- "calls" --> WrenQuery["wren_query"]
        RunContext["RunContext[MyDeps]"] -- "injects" --> Agent
    end

    subgraph "CodeEntitySpace"
        WrenQuery -- "invokes" --> RunQuery["_run_query"]
        RunQuery -- "calls" --> ToolkitQuery["WrenToolkit.query"]
        RunQuery -- "catches" --> WrenError["WrenError"]
        WrenError -- "converts" --> ModelRetry["ModelRetry"]
    end

    subgraph "DataLayer"
        ToolkitQuery -- "transforms" --> WrenEngine["WrenEngine.transform_sql"]
        WrenEngine -- "executes via" --> Connector["ConnectorABC"]
    end

    RunContext -. "passed to" .-> RunQuery
```
Sources: [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:123-138](), [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:157-173]()

---

## Key Components

### 1. WrenToolkit.from_project()
This factory method is the standard way to initialize the integration. It resolves the project path, loads the `wren_project.yml`, and initializes the underlying `WrenEngine` via `ProjectMDLSource` [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:157-173]() and `ProfileConnectionProvider` [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:39-44]().

- **Parameters**:
    - `project_path`: `Path` - Project root directory containing `wren_project.yml`.
    - `mdl_source`: `ProjectMDLSource` - Resolves manifest source files [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:38-38]().
    - `connection_provider`: `ProfileConnectionProvider` - Resolves database profile configuration [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:39-39]().
    - `memory_provider`: `LocalLanceDBMemoryProvider | NoopMemoryProvider` - Manages local LanceDB memory integration [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:40-40]().

Memory tools are auto-detected: if memory is enabled, the toolkit exposes memory subscopes and tools [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:57-63]().

Sources: [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:31-54](), [sdk/wren-pydantic/src/wren_pydantic/_providers/mdl_source.py:1-46]()

### 2. toolset() and instructions()
The toolkit provides two primary methods for agent configuration:
- `toolset(*, include_memory_write=True, takes_ctx=False)`: Returns a Pydantic AI `FunctionToolset` [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:68-102](). 
    - `include_memory_write`: Set `False` to drop `wren_store_query` while keeping read-only memory tools [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:96-101]().
    - `takes_ctx`: Set `True` to inject `ctx: RunContext` as the first parameter, enabling compatibility with `deps_type` tools [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:71-86]().
- `instructions(*, toolset=None)`: Returns a string containing the system prompt adapted to the provided toolset and project instructions [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:104-120]().

Sources: [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:68-120]()

### 3. Direct Python API (Sync-Only)
`WrenToolkit` provides direct synchronous methods for executing queries and planning against the semantic layer [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:121-154]().

| Method | Returns | Purpose |
| :--- | :--- | :--- |
| `query(sql, limit, properties)` | `pa.Table` | Execute SQL through Wren's semantic layer, returning a PyArrow Table [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:123-138](). |
| `dry_plan(sql, properties)` | `str` | Plan SQL through MDL and return expanded target-dialect SQL [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:140-146](). |
| `dry_run(sql, properties)` | `None` | Validate SQL by planning without executing [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:148-154](). |

Sources: [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:121-154]()

---

## Implementation Details

### ModelRetry Error Conversion
`wren-pydantic` tools catch model-level errors during execution and convert them into Pydantic AI `ModelRetry` exceptions, allowing the LLM agent to self-correct its generated queries [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:123-154](). Infrastructure failures propagate directly to halt execution.

Sources: [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:123-154]()

### Sync-Only Architecture
The underlying engine uses synchronous I/O. Pydantic AI automatically bridges sync tools to its async run loop. `wren-pydantic` does not wrap engine calls in `asyncio.to_thread` since the underlying engine is synchronous [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:1-7]().

Sources: [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:1-7]()

### Dependency Flow and Context Integration
The toolkit supports Pydantic AI's dependency injection via the `takes_ctx` parameter in `toolset()` [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:68-102]().

**Diagram: Context and Dependency Flow**
```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Toolkit as "WrenToolkit"
    participant Engine as "WrenEngine"
    
    Agent->>Toolkit: "toolset(takes_ctx=True)"
    Toolkit-->>Agent: "FunctionToolset"
    
    Note over Agent: "Agent calls tool with RunContext"
    
    Agent->>Toolkit: "query(sql, limit, properties)"
    Toolkit->>Engine: "WrenEngine.query(sql, limit, properties)"
    Engine-->>Toolkit: "pa.Table"
    Toolkit-->>Agent: "WrenQueryResult"
```
Sources: [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:68-138]()

---

## Differences from the LangChain SDK

| Feature | `wren-langchain` | `wren-pydantic` |
| :--- | :--- | :--- |
| **Execution** | Sync & Async Support (`get_tools`) [sdk/wren-langchain/src/wren_langchain/_toolkit.py:97-122]() | Sync Only (auto-bridged by Pydantic AI) [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:1-7]() |
| **Tool Definition** | LangChain `BaseTool` instances [sdk/wren-langchain/src/wren_langchain/_toolkit.py:97-122]() | Pydantic AI `FunctionToolset` [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:68-102]() |
| **Error Handling** | Optional raising via `raise_on_error` [sdk/wren-langchain/src/wren_langchain/_toolkit.py:100-101]() | Automatic `ModelRetry` conversion for self-correction [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:123-154]() |
| **Context Injection** | N/A (LangChain callback system) | `takes_ctx=True` for `RunContext` integration [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:70-71]() |

Sources: [sdk/wren-langchain/src/wren_langchain/_toolkit.py:97-122](), [sdk/wren-pydantic/src/wren_pydantic/_toolkit.py:1-102]()

---

# Page: Shared SDK Internals: Prompts and Providers

# Shared SDK Internals: Prompts and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/wren-langchain/README.md](sdk/wren-langchain/README.md)
- [sdk/wren-langchain/src/wren_langchain/_prompt.py](sdk/wren-langchain/src/wren_langchain/_prompt.py)
- [sdk/wren-langchain/src/wren_langchain/_providers/mdl_source.py](sdk/wren-langchain/src/wren_langchain/_providers/mdl_source.py)
- [sdk/wren-langchain/tests/conftest.py](sdk/wren-langchain/tests/conftest.py)
- [sdk/wren-langchain/tests/unit/test_prompt.py](sdk/wren-langchain/tests/unit/test_prompt.py)
- [sdk/wren-langchain/tests/unit/test_providers_mdl.py](sdk/wren-langchain/tests/unit/test_providers_mdl.py)
- [sdk/wren-pydantic/README.md](sdk/wren-pydantic/README.md)
- [sdk/wren-pydantic/src/wren_pydantic/_instructions.py](sdk/wren-pydantic/src/wren_pydantic/_instructions.py)
- [sdk/wren-pydantic/src/wren_pydantic/_providers/mdl_source.py](sdk/wren-pydantic/src/wren_pydantic/_providers/mdl_source.py)
- [sdk/wren-pydantic/tests/conftest.py](sdk/wren-pydantic/tests/conftest.py)
- [sdk/wren-pydantic/tests/unit/test_instructions.py](sdk/wren-pydantic/tests/unit/test_instructions.py)
- [sdk/wren-pydantic/tests/unit/test_providers_mdl.py](sdk/wren-pydantic/tests/unit/test_providers_mdl.py)

</details>



### Purpose and Scope
This page documents the shared internal design patterns across the agent framework SDKs (`wren-langchain` and `wren-pydantic`). Specifically, it covers prompt and instruction synthesis (`_prompt.py` and `_instructions.py`), the MDL manifest resolution provider (`ProjectMDLSource`), and the shared test fixtures (`conftest.py`) used to validate toolkit behavior.

---

## 1. Prompt and Instruction Generation (`_prompt.py` & `_instructions.py`)

Both `wren-langchain` and `wren-pydantic` generate LLM guidance strings dynamically (`toolkit.system_prompt()` and `toolkit.instructions()`). Rather than serving static prompt files, these SDKs inspect the active toolset and project directory to assemble tailored instructions.

### Dynamic Workflow Construction
The workflow section is compiled conditionally based on the presence of specific tools in the active toolkit (`_build_workflow_section`). If optional tools (such as memory writes or context fetching) are excluded or disabled, the prompt omits those steps and dynamically re-numbers the sequence.

```
Title: "Prompt Generation Data Flow from Natural Language to Code Entities"
mermaid
graph TD
    UserQuery["User Query Space"] --> ToolkitInit["WrenToolkit.from_project()"]
    ToolkitInit --> ToolList["Active Tool List (toolkit.get_tools())"]
    ToolList --> WorkflowBuilder["_build_workflow_section()"]
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        WorkflowBuilder --> HasRecall{"wren_recall_queries in tool_names?"}
        HasRecall -- Yes --> StepRecall["Append _STEP_RECALL"]
        HasRecall -- No --> StepFallback["Check wren_list_models"]
        WorkflowBuilder --> HasStore{"wren_store_query in tool_names?"}
        HasStore -- Yes --> StepStore["Append _STEP_STORE"]
        RulesLoader["load_rules()"] --> RuleFiles["knowledge/rules/*.md & instructions.md"]
        RuleFiles --> FinalPrompt["toolkit.system_prompt() / toolkit.instructions()"]
    end
```
*Sources: [sdk/wren-langchain/src/wren_langchain/_prompt.py:84-118](), [sdk/wren-pydantic/src/wren_pydantic/_instructions.py:84-118]()*

### Strong-Default Phrasing
Empirical testing against models like GPT-4o demonstrated that hedge words (such as "for non-trivial questions" or "when useful") cause agents to reliably skip memory operations. Consequently, the prompt builders inject strict imperative framing ("Store BY DEFAULT", "Do NOT skip this step") [sdk/wren-langchain/src/wren_langchain/_prompt.py:7-10]().

### Project-Specific Instructions Integration
Both instruction builders integrate business rules stored in project files using `wren.context.load_rules` [sdk/wren-langchain/src/wren_langchain/_prompt.py:30](). They scan both the legacy `instructions.md` file and individual markdown files located in `knowledge/rules/*.md`, sorting and combining them under a unified section heading.

Sources: [sdk/wren-langchain/src/wren_langchain/_prompt.py:1-169](), [sdk/wren-pydantic/src/wren_pydantic/_instructions.py:1-169]()

---

## 2. MDL Source Providers (`ProjectMDLSource`)

MDL source providers handle the abstraction layer for locating, reading, and parsing the semantic manifest (`target/mdl.json`) generated by the Wren CLI.

### `ProjectMDLSource` Implementation
The `ProjectMDLSource` class reads the compiled manifest from disk on every invocation of `load_manifest()`. This read-through design ensures that external CLI executions of `wren context build` are immediately reflected in subsequent agent tool calls without requiring a manual toolkit reload.

```
Title: "MDL Manifest Resolution Architecture"
mermaid
graph TD
    CLICommand["wren context build"] --> TargetFile["<project>/target/mdl.json"]
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        ProjectMDL["ProjectMDLSource.__init__()"] --> CheckPath["mdl_path.exists()"]
        CheckPath -- Missing --> RaiseInitError["raise WrenToolkitInitError"]
        CheckPath -- Exists --> ReadText["mdl_path.read_text(encoding=utf-8)"]
        ReadText --> DecodeJSON["json.loads()"]
        DecodeJSON -- Success --> ReturnManifest["return dict[str, Any]"]
        DecodeJSON -- Failure --> TranslateError["Normalize to WrenToolkitInitError"]
    end
    
    TargetFile --> ReadText
```
*Sources: [sdk/wren-langchain/src/wren_langchain/_providers/mdl_source.py:16-46](), [sdk/wren-pydantic/src/wren_pydantic/_providers/mdl_source.py:16-46]()*

### Error Normalization
To prevent upstream consumers from needing to catch raw JSON decoding exceptions or encoding errors, `ProjectMDLSource.load_manifest()` catches `json.JSONDecodeError` and `UnicodeDecodeError` and translates them into structured `WrenToolkitInitError` exceptions with actionable remediation messages [sdk/wren-langchain/src/wren_langchain/_providers/mdl_source.py:29-42]().

Sources: [sdk/wren-langchain/src/wren_langchain/_providers/mdl_source.py:1-46](), [sdk/wren-pydantic/src/wren_pydantic/_providers/mdl_source.py:1-46]()

---

## 3. Test Infrastructure and Conftest Fixtures

Both SDK test suites leverage a shared set of pytest fixtures defined in `conftest.py` to establish predictable test environments.

### Key Fixtures
* `tmp_project`: Creates a minimal valid Wren project directory containing `wren_project.yml` and a pre-initialized `target/mdl.json` file [sdk/wren-langchain/tests/conftest.py:10-22]().
* `fake_active_profile`: Monkeypatches profile resolution functions (`list_profiles` and `get_active_profile`) to return a safe in-memory DuckDB profile (`:memory:`) [sdk/wren-langchain/tests/conftest.py:26-36]().
* `simulate_cp936_default_encoding`: Mocks Python's text encoding hook to simulate a legacy Windows CP936 system locale, ensuring UTF-8 fallback handling is explicitly tested [sdk/wren-langchain/tests/conftest.py:39-47]().

Sources: [sdk/wren-langchain/tests/conftest.py:1-47](), [sdk/wren-pydantic/tests/conftest.py:1-47]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/src/wren/cube_cli.py](core/wren/src/wren/cube_cli.py)
- [core/wren/src/wren/mcp_server.py](core/wren/src/wren/mcp_server.py)
- [core/wren/src/wren/skills_content/usage/SKILL.md](core/wren/src/wren/skills_content/usage/SKILL.md)
- [core/wren/tests/unit/test_cube_cli.py](core/wren/tests/unit/test_cube_cli.py)
- [core/wren/tests/unit/test_mcp_server.py](core/wren/tests/unit/test_mcp_server.py)

</details>



The purpose of this page is to provide a high-level overview of the WrenAI agent skills system, including its discovery stub architecture, tiered content model, and delivery/installation mechanism. For granular details, see the child pages: [Built-in Skills](#7.1) and [Authoring and Installing Skills](#7.2).

The WrenAI **Skills System** is a delivery framework that provides AI agents with up-to-date, version-aligned workflow guides and tool-use instructions. Unlike traditional static documentation, skills are served dynamically from the installed `wren` CLI to prevent version drift between the agent's instructions and the underlying software [skills/SKILLS.md:3-5]().

## Discovery Stub Architecture

The system utilizes a "Discovery Stub" architecture. A lightweight metadata file is installed into the AI client (e.g., Claude Code, Cursor, or Cline), which teaches the agent how to fetch more detailed instructions from the CLI on demand [skills/README.md:3-7](). This architecture ensures that the agent always uses the documentation matching the currently installed `wrenai` package version, as the actual content is bundled within the Python wheel rather than being hardcoded in the agent's skill directory [skills/AUTHORING.md:4-8]().

### Tiered Content Model
The system follows a **progressive disclosure** pattern to manage LLM context windows efficiently [skills/AUTHORING.md:51-59]():

| Tier | Component | Location | Role |
| :--- | :--- | :--- | :--- |
| **Tier 1** | **Discovery Stub** | `skills/wren/SKILL.md` | Minimal frontmatter (~few hundred tokens) that teaches the agent to call `wren skills list` and `wren skills get` [skills/index.json:8-21](), [skills/AUTHORING.md:55](). |
| **Tier 2** | **Main Guide** | `wren skills get <name>` | A focused markdown guide (under 500 lines) containing the core agent workflow and decision logic [skills/AUTHORING.md:60-70](). |
| **Tier 3** | **References** | `wren skills get <name> --full` | Deep technical details, output templates, and lookup tables [skills/AUTHORING.md:72-76](). |
| **Tier 3** | **Scripts** | `wren skills get <name> --script <s>` | Executable helper scripts (e.g., Python scripts for SaaS introspection) bundled with the skill [skills/AUTHORING.md:28-29](). |

### Mapping Natural Language to CLI Skills
This diagram illustrates how the Discovery Stub bridges the gap between a user's natural language intent and the specific code-backed skill content located in the Python source tree.

**Agent Intent Resolution**
```mermaid
graph TD
    UserIntent["Natural Language Question<br/>'How do I connect my DB?'"] --> DiscoveryStub["skills/wren/SKILL.md<br/>(Discovery Stub)"]
    DiscoveryStub --> CLI_Call["wren skills get onboarding"]
    CLI_Call --> SkillRegistry["core/wren/src/wren/skills_content/"]
    
    subgraph "Code Entity Space (wrenai CLI)"
        SkillRegistry --> Onboarding["onboarding/SKILL.md"]
        SkillRegistry --> Usage["usage/SKILL.md"]
        SkillRegistry --> MDL["generate-mdl/SKILL.md"]
        SkillRegistry --> GenBI["genbi/SKILL.md"]
        SkillRegistry --> Enrich["enrich-context/SKILL.md"]
    end
    
    CLI_Call -.-> |"triggers lookup in"| SkillRegistry
```
Sources: [skills/index.json:1-22](), [skills/SKILLS.md:1-21](), [skills/AUTHORING.md:20-29](), [docs/core/reference/skills.md:31-42]()

## Core Workflow Integration

Skills are not just documentation; they are operational guides that the agent executes turn-by-turn. The `wren` CLI provides several commands specifically for agent interaction [skills/SKILLS.md:11-21]():

*   `wren skills list`: Enumerates all available workflow guides [skills/SKILLS.md:12]().
*   `wren skills get <name>`: Retrieves the markdown content of a specific skill [skills/SKILLS.md:13]().
*   `wren ask "<question>" --guided|--direct`: Wraps a user prompt with system instructions tailored for either weaker or stronger LLMs [skills/SKILLS.md:19-20]().
*   `wren docs connection-info <ds>`: Provides schema-level requirements for specific data source connectors [skills/SKILLS.md:17]().

### Content Delivery Pipeline
The following diagram shows how skill content is stored within the Python package and delivered to the agent's runtime environment.

**Skill Delivery Flow**
```mermaid
graph LR
    subgraph "Python Package (wrenai)"
        Content["core/wren/src/wren/skills_content/"]
        CLI_Entry["wren/cli.py"]
    end

    subgraph "AI Client (e.g. Claude Code)"
        Stub["~/.claude/skills/wren/SKILL.md"]
        Agent["LLM Agent"]
    end

    Agent -- "1. Reads" --> Stub
    Agent -- "2. Executes 'wren skills get'" --> CLI_Entry
    CLI_Entry -- "3. Fetches from" --> Content
    CLI_Entry -- "4. Returns Markdown" --> Agent
```
Sources: [skills/AUTHORING.md:3-8](), [skills/install.sh:18-19](), [docs/core/reference/skills.md:55-64]()

## Detailed Skill Documentation

The system includes several built-in skills that cover the lifecycle of a Wren project:

### [Built-in Skills](#7.1)
Covers the specific workflows for:
*   **onboarding**: Entry point for environment checks, project scaffolding, and profile setup [docs/core/reference/skills.md:35]().
*   **usage**: Day-to-day workflow including schema context gathering and memory recall/store [docs/core/reference/skills.md:36]().
*   **generate-mdl**: One-time setup for exploring database schemas and scaffolding MDL projects [docs/core/reference/skills.md:37]().
*   **enrich-context**: Deepening business context (units, enums, cubes) via `grill` or `auto-pilot` modes [docs/core/reference/skills.md:38]().
*   **dlt-connector**: Connecting SaaS APIs (Stripe, HubSpot, Salesforce) into DuckDB using `dlt` [docs/core/reference/skills.md:39]().
*   **genbi**: Building and deploying shareable GenBI web apps to Vercel or Cloudflare [docs/core/reference/skills.md:40]().

For details, see [Built-in Skills](#7.1).

### [Authoring and Installing Skills](#7.2)
Explains the technical requirements for creating and distributing new skills:
*   **Installation**: Using `npx skills add`, `install.sh`, or the Claude Code plugin marketplace [skills/README.md:19-42]().
*   **Authoring**: Creating directories in `core/wren/src/wren/skills_content/` and following the `SKILL.md` frontmatter and progressive disclosure patterns [skills/AUTHORING.md:20-59]().
*   **Validation**: Using the `test_served_content_guard.py` CI check to ensure guides only reference valid CLI commands and flags [docs/core/reference/skills.md:76-79]().

For details, see [Authoring and Installing Skills](#7.2).

Sources: [skills/index.json:1-22](), [skills/README.md:1-59](), [skills/install.sh:1-69](), [skills/SKILLS.md:1-42](), [skills/AUTHORING.md:1-115](), [docs/core/reference/skills.md:1-180]()

---

# Page: Built-in Skills

# Built-In Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/src/wren/genbi/cli.py](core/wren/src/wren/genbi/cli.py)
- [core/wren/src/wren/genbi/index.py](core/wren/src/wren/genbi/index.py)
- [core/wren/src/wren/genbi/verify.py](core/wren/src/wren/genbi/verify.py)
- [core/wren/src/wren/openmetadata.py](core/wren/src/wren/openmetadata.py)
- [core/wren/src/wren/skills_content/dlt-connector/scripts/introspect_dlt.py](core/wren/src/wren/skills_content/dlt-connector/scripts/introspect_dlt.py)
- [core/wren/src/wren/skills_content/generate-mdl/SKILL.md](core/wren/src/wren/skills_content/generate-mdl/SKILL.md)
- [core/wren/tests/conftest.py](core/wren/tests/conftest.py)
- [core/wren/tests/fixtures/openmetadata/README.md](core/wren/tests/fixtures/openmetadata/README.md)
- [core/wren/tests/fixtures/openmetadata/database_service.json](core/wren/tests/fixtures/openmetadata/database_service.json)
- [core/wren/tests/fixtures/openmetadata/system_version.json](core/wren/tests/fixtures/openmetadata/system_version.json)
- [core/wren/tests/fixtures/openmetadata/tables_page_1.json](core/wren/tests/fixtures/openmetadata/tables_page_1.json)
- [core/wren/tests/fixtures/openmetadata/tables_page_2.json](core/wren/tests/fixtures/openmetadata/tables_page_2.json)
- [core/wren/tests/unit/test_genbi_verify.py](core/wren/tests/unit/test_genbi_verify.py)
- [core/wren/tests/unit/test_openmetadata.py](core/wren/tests/unit/test_openmetadata.py)
- [docs/core/README.md](docs/core/README.md)
- [docs/core/guides/openmetadata-integration.md](docs/core/guides/openmetadata-integration.md)

</details>



## Purpose and Scope
This document provides a comprehensive technical reference for the built-in skills subsystem in WrenAI, located under `core/wren/src/wren/skills_content/`. The skills system provides structured, agent-executable workflow guides that bridge natural language user intent to governed operations via the `wren` CLI and underlying Python SDK modules. This page covers all six built-in skills (`onboarding`, `generate-mdl`, `enrich-context`, `usage`, `genbi`, `dlt-connector`), detailing their execution phases, supporting scripts, reference documents, and architectural integration.

Sources: [core/wren/src/wren/skills_content/generate-mdl/SKILL.md:1-168](), [core/wren/src/wren/genbi/cli.py:1-60]()

---

## 1. Skill Delivery Architecture and Tiered Content Model

WrenAI utilizes a progressive disclosure architecture. AI coding assistants or agent runtimes load a lightweight discovery stub, which then fetches detailed multi-step workflows, reference documents, and executable helper scripts dynamically from the installed `wrenai` Python package via `importlib.resources`.

### Natural Language Space to Code Entity Space Mapping

```mermaid
graph TD
    User["UserIntentNaturalLanguage"] --> Agent["AIClientRuntime"]
    Agent -- "Reads discovery stub" --> Stub["DiscoveryStubSkillsWrenSKILLmd"]
    Stub -- "Invokes command" --> CLI["WrenCLIAppCodeEntitySpace"]
    
    subgraph "CodeEntitySpace:wrenai_package"
        CLI --> SkillsCli["wren.skills_cli"]
        SkillsCli --> DeliveryMod["wren.skills_delivery.py"]
        DeliveryMod -- "importlib.resources" --> ContentDir["skills_content/"]
        ContentDir --> SkillMD["SKILL.md"]
        ContentDir --> RefDir["references/"]
        ContentDir --> ScriptDir["scripts/introspect_dlt.py"]
    end
    
    CLI -- "Returns structured instructions" --> Agent
    Agent -- "Executes tool call / CLI command" --> Engine["WrenEngine / DataFusion"]
```
Sources: [core/wren/src/wren/skills_content/generate-mdl/SKILL.md:1-20]()

---

## 2. Onboarding Skill (`onboarding`)

### Purpose and Execution Flow
The `onboarding` skill orchestrates the initial setup of a semantic project environment. It guides the AI agent through verifying dependencies, initializing directory structures, and binding connection profiles.

1. **Preflight Environment Validation:** Checks for Python virtual environments and verifies that the `wrenai` package is installed with appropriate datasource extras (e.g., `pip install "wrenai[postgres]"`).
2. **Project Scaffolding:** Executes `wren context init` [docs/core/README.md:13-14]() to generate the canonical v5 project layout containing `models/`, `views/`, `cubes/`, and `knowledge/` directories, alongside `wren_project.yml`.
3. **Connection Profile Binding:** Assists the user in defining connection credentials via `profiles.yml` and linking them using `wren context set-profile`.

Sources: [docs/core/README.md:13-16]()

---

## 3. Generate-MDL Skill (`generate-mdl`)

### Technical Workflow
The `generate-mdl` skill guides an agent through database introspection, type normalization, and MDL YAML manifest generation [core/wren/src/wren/skills_content/generate-mdl/SKILL.md:9-15]().

```mermaid
graph TD
    Start["Phase 0: Detect Existing Project"] --> Phase1["Phase 1: Establish Connection & Scope"]
    Phase1 --> Phase2["Phase 2: Discover Schema (SQLAlchemy/Drivers/InformationSchema)"]
    Phase2 --> Phase3["Phase 3: Normalize Types (wren.type_mapping.parse_type)"]
    Phase3 --> Phase4["Phase 4: Scaffold Models & Relationships (models/ and relationships.yml)"]
    Phase4 --> Phase5["Phase 5: Validate & Build (wren context validate & build)"]
```
Sources: [core/wren/src/wren/skills_content/generate-mdl/SKILL.md:9-168]()

### Key Phases & Functions
* **Phase 0 (Project Detection):** Inspects the working directory for `wren_project.yml`. If found, prompts the user to reset or target a new path [core/wren/src/wren/skills_content/generate-mdl/SKILL.md:52-64]().
* **Phase 1 & 2 (Introspection):** Leverages SQLAlchemy (`inspect(engine)`), direct database drivers, or raw SQL queries against `information_schema` to extract tables, columns, primary keys, and foreign keys [core/wren/src/wren/skills_content/generate-mdl/SKILL.md:69-131]().
* **Phase 3 (Type Normalization):** Converts raw database types into canonical types compatible with `wren-core` using Python API calls to `wren.type_mapping.parse_type` and `parse_types`, or CLI utilities `wren utils parse-type` [core/wren/src/wren/skills_content/generate-mdl/SKILL.md:135-167]().
* **Alternative Import:** Supports bootstrapping directly from OpenMetadata catalogs using `wren context import openmetadata` [docs/core/guides/openmetadata-integration.md:78-85]().

Sources: [core/wren/src/wren/skills_content/generate-mdl/SKILL.md:48-168](), [docs/core/guides/openmetadata-integration.md:78-85]()

---

## 4. Enrich-Context Skill (`enrich-context`)

### Purpose and Features
The `enrich-context` skill injects business logic, documentation, and aggregation semantics into the semantic layer that cannot be reverse-engineered from raw schemas alone.

* **Interaction Modes:** Operates in *Grill Mode* (asking the user targeted questions one-by-one to clarify enums, units, and magic sentinels like `-1 = unknown`) or *Auto-Pilot Mode* (inferring context from documents and proposing changes).
* **Cube Proposals:** Guides the creation of `CUBE` YAML definitions under `cubes/`. It specifies how to construct `measures` (aggregations such as `SUM(amount)`), `dimensions`, and `time_dimensions` [core/wren/src/wren/skills_content/enrich-context/SKILL.md:1-48]().
* **References:** Includes deep-dive documentation files under `references/cube_proposals.md` that define manifest schema compliance for advanced metric modeling.

Sources: [core/wren/src/wren/skills_content/enrich-context/SKILL.md:1-48]()

---

## 5. Usage Skill (`usage`)

### Day-to-Day Execution and Learning Loop
The `usage` skill governs day-to-day data retrieval, prompt memory recall, validation, and execution.

```mermaid
graph TD
    NLQuery["UserQuestionNLSpace"] --> MemoryFetch["wren memory fetch -q"]
    MemoryFetch --> Recall["wren memory recall --limit 3"]
    Recall --> ContextLoad["wren context instructions"]
    ContextLoad --> DryPlan["wren dry-plan --sql"]
    
    subgraph "ExecutionCodeEntitySpace"
        DryPlan -- "Valid" --> RunSQL["wren --sql"]
        DryPlan -- "Invalid" --> Diag["Error Diagnosis & MDL Fix"]
    end
    
    RunSQL --> Store["wren memory store --nl --sql"]
```
Sources: [core/wren/src/wren/skills_content/usage/SKILL.md:81-173]()

* **Memory Retrieval:** Uses `wren memory fetch` and `wren memory recall` to fetch past verified (NL, SQL) pairs from the LanceDB memory backend.
* **Dry-Planning:** Validates generated SQL against the compiled semantic model using `wren dry-plan` before executing queries against the warehouse.
* **Feedback Loop:** Automatically records successful queries back into memory via `wren memory store`.

Sources: [core/wren/src/wren/skills_content/usage/SKILL.md:81-173]()

---

## 6. DLT-Connector Skill (`dlt-connector`)

### Ingestion and Introspection Scripts
The `dlt-connector` skill handles data ingestion pipelines originating from SaaS sources (e.g., HubSpot, Stripe) loaded via the `dlt` library into DuckDB [core/wren/src/wren/skills_content/dlt-connector/SKILL.md:11-49]().

* **Introspection Script (`scripts/introspect_dlt.py`):** Connects to DuckDB files, inspects tables, filters out internal bookkeeping columns (such as `_dlt_id` and `_dlt_load_id`), and resolves parent-child relations through `_dlt_parent_id`.
* **Catalog Naming:** Automatically derives DuckDB catalog names from the database file stem (e.g., `stripe_data.duckdb` maps to catalog `stripe_data`) to align with underlying `ATTACH` operations.
* **References:** Supported by `references/dlt_sources.md` for configuring source-specific extraction manifests.

Sources: [core/wren/src/wren/skills_content/dlt-connector/SKILL.md:11-151]()

---

## 7. GenBI Skill (`genbi`)

### Application Scaffolding and Deployment
The `genbi` skill orchestrates the building, registration, and deployment of lightweight web applications powered by the project's semantic context layer [core/wren/src/wren/genbi/cli.py:1-13]().

```mermaid
graph TD
    Command["wren genbi build --prompt --data-mode snapshot"] --> Discover["wren.context.discover_project_path"]
    Discover --> Compile["wren.context.build_json / save_target"]
    Compile --> Compose["wren.genbi.composer.compose_build_instruction"]
    Compose --> Output["Print Build Instructions for Agent"]
    Output --> Register["wren genbi register -> .wren/apps.yml"]
    Register --> Deploy["wren genbi deploy -> Vercel/Cloudflare"]
```
Sources: [core/wren/src/wren/genbi/cli.py:63-147](), [core/wren/src/wren/genbi/index.py:1-40]()

* **Build Subcommand:** `wren genbi build` compiles the MDL manifest (`target/mdl.json`) if missing and executes `compose_build_instruction` in [core/wren/src/wren/genbi/cli.py:123-147]().
* **Data Modes:** Supports `snapshot` (embedding static Parquet/DuckDB data for client-side querying via `wren-core-wasm`) and `live` (connecting directly to a governed warehouse endpoint) [core/wren/src/wren/genbi/cli.py:79-84]().
* **Registration & Indexing:** `wren genbi register` records agent-authored apps in the project index located at `.wren/apps.yml` [core/wren/src/wren/genbi/cli.py:160-193]().

Sources: [core/wren/src/wren/genbi/cli.py:63-193]()

---

# Page: Authoring and Installing Skills

# Authoring and Installing Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/wren/src/wren/cube_cli.py](core/wren/src/wren/cube_cli.py)
- [core/wren/src/wren/mcp_server.py](core/wren/src/wren/mcp_server.py)
- [core/wren/src/wren/skills_content/usage/SKILL.md](core/wren/src/wren/skills_content/usage/SKILL.md)
- [core/wren/tests/unit/test_cube_cli.py](core/wren/tests/unit/test_cube_cli.py)
- [core/wren/tests/unit/test_mcp_server.py](core/wren/tests/unit/test_mcp_server.py)
- [misc/wren-ai-architecture-dark.png](misc/wren-ai-architecture-dark.png)
- [misc/wren-ai-architecture.png](misc/wren-ai-architecture.png)
- [misc/wren-ai-banner-dark.png](misc/wren-ai-banner-dark.png)
- [misc/wren-ai-banner.png](misc/wren-ai-banner.png)

</details>



This leaf page explains the technical architecture, authoring guidelines, distribution mechanisms, and plugin integrations for the WrenAI agent skills system. The skills system provides a lightweight bridge between AI client environments (such as Claude Code, Cursor, or MCP agents) and the local WrenAI CLI and semantic engine.

---

## 1. Progressive Disclosure Architecture and SKILL.md Frontmatter

The WrenAI skills system uses a **discovery stub architecture** to prevent context window bloat in AI agents while ensuring that instructions never fall out of sync with the installed CLI version. 

The system implements a three-tier progressive disclosure model:
- **Tier 1 (Discovery Stub):** Installed into the AI client's global skills directory (e.g., `~/.claude/skills/wren/SKILL.md`). It contains high-level trigger keywords and basic command routing [skills/SKILLS.md:3-21]().
- **Tier 2 (Main Guide):** Fetched dynamically at runtime via `wren skills get <name>` [skills/SKILLS.md:13](), providing granular step-by-step workflows.
- **Tier 3 (Depth and Assets):** Deep reference documentation (`references/`) and executable helper scripts (`scripts/`) retrieved via `--full` or `--script` flags [skills/SKILLS.md:14-15]().

**Sources:** [skills/SKILLS.md:3-21](), [skills/AUTHORING.md:51-59](), [skills/README.md:3-7]()

---

## 2. Authoring New Skills and Package Structure

New skills are authored within the Python package source tree rather than the distribution stubs directory [skills/AUTHORING.md:3-8](). This guarantees that skill content ships inside the `wrenai` wheel and matches the exact CLI release [skills/AUTHORING.md:46-47]().

### Directory Layout
Skills reside under `core/wren/src/wren/skills_content/<name>/` [skills/AUTHORING.md:39-40]():
```text
core/wren/src/wren/skills_content/<name>/
├── SKILL.md              # Required: Frontmatter + core workflow
├── references/           # Optional: Deep-dive markdown documentation
│   └── topic.md
└── scripts/              # Optional: Executable helpers for agents
    └── helper.py
```

### Frontmatter and Constraints
Every `SKILL.md` must start with YAML frontmatter. The `version` field is omitted because versioning is bound to the package wheel release [skills/AUTHORING.md:46-47]().

```yaml
---
name: <name>              # kebab-case, must match directory name
description: "Trigger keywords and intent-matching summary"
license: Apache-2.0
metadata:
  author: wrenai
---
```

- **Line Limit:** `SKILL.md` files must stay under 500 lines. Verbose lookup tables or specifications should be offloaded to `references/` [skills/AUTHORING.md:60-61]().
- **Naming Conventions:** Directory names and the `name` property must use `kebab-case` [skills/AUTHORING.md:98-101]().
- **Validation:** Newly authored skills must be accompanied by unit tests in `core/wren/tests/unit/test_skills_cli.py` to validate `wren skills get` command behavior [skills/AUTHORING.md:109-112]().

**Sources:** [skills/AUTHORING.md:20-44](), [skills/AUTHORING.md:60-82](), [skills/AUTHORING.md:109-112]()

---

## 3. Skills Delivery and CLI Implementation (`skills_delivery.py`)

The CLI exposes subcommands under `wren skills` managed by `wren.skills_cli` and `skills_delivery.py`. These modules locate package data inside `wren.skills_content` using Python's resource loading APIs, streaming content back to stdout or executing helper scripts on demand.

### Core CLI Commands
- `wren skills list`: Enumerates all available workflow guides [skills/SKILLS.md:12]().
- `wren skills get <name>`: Retrieves the Tier 2 main guide [skills/SKILLS.md:13]().
- `wren skills get <name> --full`: Pulls Tier 2 along with all Tier 3 reference files [skills/SKILLS.md:14]().
- `wren skills get <name> --script <filename>`: Extracts specific helper scripts [skills/SKILLS.md:15]().

**Sources:** [skills/SKILLS.md:11-21](), [skills/README.md:46-53](), [skills/AUTHORING.md:51-59]()

---

## 4. Installation Mechanisms (`install.sh` and `npx skills add`)

Users can install the discovery stub into their development environment using automated shell scripts or Node package runners.

- **NPX Skills (`npx skills add Canner/WrenAI`):** Installs the remote stub configuration directly into the local AI client's skill registry [skills/README.md:28-32]().
- **Shell Script (`install.sh`):** Automates local directory target cloning or tarball downloading from GitHub [skills/install.sh:48-62](). It respects the `CLAUDE_SKILLS_DIR` environment variable to locate non-standard client installations [skills/install.sh:18]().

**Sources:** [skills/README.md:28-32](), [skills/install.sh:18-62]()

---

## 5. Claude Plugin Marketplace and Plugin Files

For integration with Claude Code and marketplace clients, WrenAI provides dedicated plugin configuration manifests under the `.claude-plugin/` and `skills/` directories.

- **`plugin.json`:** Declares plugin metadata, author identification, and data source keyword bindings (e.g., `postgres`, `snowflake`, `bigquery`) [skills/.claude-plugin/plugin.json:1-33]().
- **`marketplace.json`:** Supplies catalog descriptions and relative source pathways for marketplace validation [skills/.claude-plugin/marketplace.json:7-13]().

**Sources:** [skills/.claude-plugin/plugin.json:1-33](), [skills/.claude-plugin/marketplace.json:7-13](), [skills/index.json:7-21]()

---

## 6. Diagrams: Natural Language to Code Entity Space

The following diagrams map natural language requests from AI agents to underlying code execution entities within the WrenAI codebase.

### Skill Discovery and Execution Flow

```mermaid
graph TD
    User["User: 'How do I connect Postgres?'"] -- "1. Intent Match" --> Agent["AI Agent (Claude/Cursor)"]
    Agent -- "2. Read Stub" --> Stub["~/.claude/skills/wren/SKILL.md"]
    Stub -- "3. Execute Command" --> CLI["wren skills get onboarding"]
    
    subgraph "Wren CLI Entity Space"
        CLI --> ContentLoader["wren.skills_cli:get_skill_content"]
        ContentLoader --> PkgData["wren/skills_content/onboarding/SKILL.md"]
        PkgData --> Agent
    end
    
    Agent -- "4. Follow Workflow" --> Final["wren profile add postgres"]
```

**Sources:** [skills/README.md:44-53](), [skills/install.sh:18-19](), [skills/SKILLS.md:7-15](), [skills/index.json:1-10]()

### Agent-to-CLI Interaction Mapping

```mermaid
classDiagram
    class AgentSkillStub {
        +String name: "wren"
        +String description: "Wren CLI discovery stub"
        +call_cli(cmd)
    }
    
    class WrenCLI {
        +skills_list()
        +skills_get(name, full, script)
        +ask(prompt, mode)
        +docs_connection_info(ds)
    }
    
    class SkillContent {
        +SKILL_md
        +references_dir
        +scripts_dir
    }

    AgentSkillStub --> WrenCLI : "Invokes via Shell"
    WrenCLI --> SkillContent : "Reads from wren.skills_content"
```

**Sources:** [skills/index.json:7-21](), [skills/SKILLS.md:11-21](), [skills/AUTHORING.md:107-112](), [skills/README.md:46-53]()

---

# Page: Testing and Evaluation

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren-core/sqllogictest/test_files/tpch/q22.slt.part](core/wren-core/sqllogictest/test_files/tpch/q22.slt.part)
- [core/wren/src/wren/genbi/cli.py](core/wren/src/wren/genbi/cli.py)
- [core/wren/src/wren/genbi/index.py](core/wren/src/wren/genbi/index.py)
- [core/wren/src/wren/genbi/verify.py](core/wren/src/wren/genbi/verify.py)
- [core/wren/src/wren/skills_content/dlt-connector/scripts/introspect_dlt.py](core/wren/src/wren/skills_content/dlt-connector/scripts/introspect_dlt.py)
- [core/wren/tests/conftest.py](core/wren/tests/conftest.py)
- [core/wren/tests/unit/test_genbi_verify.py](core/wren/tests/unit/test_genbi_verify.py)

</details>



This page provides a high-level overview of the testing and evaluation strategies employed across the WrenAI monorepo. The project utilizes a multi-layered testing approach to ensure the correctness of the Rust-based semantic engine (`wren-core`), the Python CLI and connectors (`wrenai`), and the end-to-end performance of AI agents.

## Testing Strategy Overview

The testing framework is distributed across the following core areas:

*   **`wren-core` (Rust)**: Validated using `sqllogictest` for SQL transformation correctness and DataFusion compatibility [core/wren-core/sqllogictest/Cargo.toml:1-43]().
*   **`wren-core-py` (Python Bindings)**: Integration tests using `pytest` and `maturin develop` to ensure the PyO3 bridge correctly exposes Rust functionality to Python [core/wren-core-py/justfile:14-23]().
*   **`wrenai` (CLI & Connectors)**: Comprehensive `pytest` suites covering connector integration (Postgres, MySQL, etc.) and project lifecycle [CONTRIBUTING.md:15-21](), supported by root fixtures in `core/wren/tests/conftest.py` [core/wren/tests/conftest.py:1-41]().
*   **Evaluation Framework**: The Spodbtify A/B framework for measuring agent performance on complex analytical tasks.

### Monorepo Testing Architecture

The following diagram illustrates how different testing frameworks target specific layers of the system, bridging natural language descriptions to exact code entities.

**System Testing Layers**
```mermaid
graph TD
    subgraph "Rust Layer [wren-core]"
        A["wren_semantic_core"]
        B["wren_sqllogictest"]
    end

    subgraph "Bridge Layer [wren-core-py]"
        C["PySessionContext"]
        D["pytest_wren_core_py"]
    end

    subgraph "Python Layer [wrenai]"
        E["wren_cli_and_sdk"]
        F["ConnectorABC"]
    end

    subgraph "Evaluation"
        G["run_eval_py"]
    end

    B -- "validates SQL" --> A
    D -- "tests bindings" --> C
    C -- "wraps" --> A
    F -- "validates" --> E
    E -- "uses" --> C
    G -- "evaluates" --> E
```
Sources: [core/wren-core/sqllogictest/Cargo.toml:26-26](), [core/wren-core-py/src/context.rs:8-10](), [core/wren-core-py/justfile:20-23](), [CONTRIBUTING.md:15-21]()

## Rust Engine Tests (sqllogictest)

The core semantic engine is tested using the `sqllogictest` framework, which is standard for database engines. These tests verify that the semantic engine correctly transforms incoming SQL into governed, dialect-specific SQL.

*   **Runner**: The `wren-sqllogictest` crate executes `.slt` files via `bin/sqllogictests.rs` [core/wren-core/sqllogictest/Cargo.toml:40-43]().
*   **Test Context**: The setup involves a `test_context.rs` (referenced in the test runner) that initializes `wren-semantic-core` [core/wren-core/sqllogictest/Cargo.toml:26-26]().
*   **Coverage**: Tests cover MDL analysis, logical plan optimization, and SQL generation via Apache DataFusion [core/wren-core/.claude/CLAUDE.md:3-4]().
*   **Examples**: The `wren-example` crate provides runnable Rust examples like `row-level-access-control` and `datafusion-apply` to demonstrate engine capabilities [core/wren-core/.claude/CLAUDE.md:14-14]().

For details, see [Rust Engine Tests (sqllogictest)](#8.1).

Sources: [core/wren-core/sqllogictest/Cargo.toml:1-43](), [core/wren-core/.claude/CLAUDE.md:3-14]()

## Python and Connector Tests

The `wrenai` Python package uses `pytest` for unit and integration testing. A major focus is placed on the `ConnectorABC` implementations, the `wren-core-py` bridge, and components like GenBI preflight validation (`core/wren/tests/unit/test_genbi_verify.py`) [core/wren/tests/unit/test_genbi_verify.py:1-25]().

*   **Integration Tests**: Developers use `just test-py` to run suites for connectors like PostgreSQL, MySQL, and Snowflake [core/wren-core-py/justfile:20-21]().
*   **PyO3 Bindings**: `wren-core-py` validates the `PySessionContext` [core/wren-core-py/src/context.rs:8-10]() and error mapping via `CoreError` [core/wren-core-py/src/errors.rs:1-13]().
*   **Bridge Validation**: Tests ensure that Python can successfully trigger Rust-based `transform_sql` and handle remote function registrations [core/wren-core-py/src/remote_functions.rs:1-10]().

For details, see [Python and Connector Tests](#8.2).

Sources: [core/wren/tests/conftest.py:1-41](), [core/wren-core-py/justfile:20-21](), [core/wren-core-py/src/context.rs:8-10](), [core/wren-core-py/src/errors.rs:1-13]()

## A/B Evaluation Framework

The Spodbtify A/B evaluation framework is used to measure the "semantic gain" provided by WrenAI. It compares different agent workflows (e.g., `schema_only` vs `dbt_integrated`) on analytical questions.

*   **Execution**: The framework uses `run_eval.py` to validate, prompt, run agents, and score results against an evaluation spec (`spodbtify_ab_eval.json`).
*   **Scoring**: Uses a defined contract (0/1/2 per question) to grade agent-generated SQL against ground truth.

For details, see [A/B Evaluation Framework](#8.3).

Sources: [CONTRIBUTING.md:15-21]()

## Testing Data Flow

The following diagram bridges the testing entities to the code entities they validate within the codebase.

**Test to Code Mapping**
```mermaid
graph LR
    subgraph "Test Suites"
        SLT["sqllogictests_rs"]
        PYT["pytest_wren_core_py"]
        BNC["benchmarks"]
    end

    subgraph "Code Entities"
        SC["WrenMDL"]
        PSC["PySessionContext"]
        AMDL["AnalyzedWrenMDL"]
        TS["transform_sql"]
    end

    SLT -- "Validates" --> SC
    SLT -- "Checks" --> AMDL
    PYT -- "Validates" --> PSC
    PYT -- "Tests" --> TS
    BNC -- "Benchmarks" --> TS
```
Sources: [core/wren-core/sqllogictest/Cargo.toml:40-43](), [core/wren-core-py/src/context.rs:8-10](), [core/wren-core/.claude/CLAUDE.md:11-20]()

## Summary of Testing Tools

| Layer | Framework | Key Components |
| :--- | :--- | :--- |
| **wren-core** | `sqllogictest` | `wren-semantic-core`, `.slt` files, `insta` snapshots [core/wren-core/.claude/CLAUDE.md:33-37]() |
| **wren-core-py** | `pytest` + `PyO3` | `PySessionContext`, `maturin`, `CoreError` [core/wren-core-py/.claude/CLAUDE.md:1-13]() |
| **wrenai (CLI)** | `pytest` | `ConnectorABC`, `uv`, `justfile` [CONTRIBUTING.md:15-21]() |
| **Evaluation** | Spodbtify | `run_eval.py`, `spodbtify_ab_eval.json` |
| **Examples** | `wren-example` | `row-level-access-control`, `datafusion-apply` [core/wren-core/.claude/CLAUDE.md:14-14]() |

Sources: [core/wren-core/.claude/CLAUDE.md:1-38](), [core/wren-core-py/.claude/CLAUDE.md:1-25](), [CONTRIBUTING.md:15-21]()

---

# Page: Rust Engine Tests (sqllogictest)

# Rust Engine Tests (sqllogictest)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren-context-loader/tests/view_columns_catalog.rs](core/wren-context-loader/tests/view_columns_catalog.rs)
- [core/wren-core/sqllogictest/test_files/tpch/q22.slt.part](core/wren-core/sqllogictest/test_files/tpch/q22.slt.part)
- [core/wren-core/wren-example/examples/custom-access-control.rs](core/wren-core/wren-example/examples/custom-access-control.rs)

</details>



This page documents the testing infrastructure for `wren-core`, the Rust-based semantic engine, along with companion validation layers such as benchmarks, runnable examples, and crate-level integration tests in `wren-context-loader`. The primary testing mechanism relies on the `sqllogictest` framework, executing declarative SQL test suites against model manifests compiled on Apache DataFusion.

## Overview and Test Architecture

The `wren-sqllogictest` crate provides a specialized test runner and environment that bridges the `sqllogictest` crate with `wren-core`'s semantic transformation pipeline. 

The test architecture ensures that queries are rewritten correctly under multiple MDL layouts, evaluated against local datasets (Parquet/CSV), and benchmarked against standard analytical workloads.

**Wren Test Execution Flow**
```mermaid
graph TD
    subgraph "TestRunner"
        A[".slt File"] --> B["sqllogictest::Runner"]
    end

    subgraph "WrenEngine"
        B --> C["DataFusionEngine"]
        C --> D["TestContext Setup"]
        D --> E["AnalyzedWrenMDL"]
    end

    subgraph "CoreTransformation"
        C --> F["transform_sql_with_ctx"]
        F --> G["DataFusion Execution"]
    end

    G --> H["Result Verification"]
```

Sources: [core/wren-core/sqllogictest/bin/sqllogictests.rs:137-160](), [core/wren-core/sqllogictest/src/test_context.rs:38-53]()

---

## Test Runner Implementation

The entry point for engine tests is located at `core/wren-core/sqllogictest/bin/sqllogictests.rs`. This binary discovers `.slt` files and executes them concurrently using a multi-threaded Tokio runtime.

### Key Components

| Component | Description | File Reference |
| :--- | :--- | :--- |
| `run_tests` | Main execution loop spawning parallel tasks for each discovered `.slt` test file. | [core/wren-core/sqllogictest/bin/sqllogictests.rs:88-135]() |
| `TestFile` | Struct representing a parsed test file tracking absolute and relative paths. | [core/wren-core/sqllogictest/bin/sqllogictests.rs:199-205]() |
| `setup_scratch_dir` | Prepares a clean temporary scratch directory for tests requiring persistence. | [core/wren-core/sqllogictest/bin/sqllogictests.rs:74-86]() |
| `value_normalizer` | Normalizes and trims trailing whitespace to ensure deterministic comparisons. | [core/wren-core/sqllogictest/bin/sqllogictests.rs:65-67]() |

The runner queries available CPU threads via `num_cpus::get()` to scale parallelism [core/wren-core/sqllogictest/bin/sqllogictests.rs:114](). Each `.slt` file executes inside an isolated `SessionContext` to eliminate cross-test pollution [core/wren-core/sqllogictest/bin/sqllogictests.rs:97-99](). On Windows platforms, threads are spawned with an explicit 2 MB stack size allocation to handle deep execution stacks during TPC-H query verification [core/wren-core/sqllogictest/bin/sqllogictests.rs:39-41]().

Sources: [core/wren-core/sqllogictest/bin/sqllogictests.rs:1-210]()

---

## Test Context and Data Setup

The `TestContext` struct manages state across query execution, binding the DataFusion `SessionContext` with the compiled `AnalyzedWrenMDL`.

### Context Initialization
The helper `try_new_for_test_file` inspects test file names to configure appropriate mock schemas:
*   **`view.slt` / `model.slt`**: Registers e-commerce source entities including `Customers`, `Orders`, and `Order_items` [core/wren-core/sqllogictest/src/test_context.rs:70-73]().
*   **`tpch.slt`**: Registers standard TPC-H schema benchmarks [core/wren-core/sqllogictest/src/test_context.rs:74-77]().
*   **Default**: Falls back to an empty MDL context [core/wren-core/sqllogictest/src/test_context.rs:78-91]().

**Entity Mapping: Test Setup to Code**
```mermaid
graph LR
    subgraph "CodeEntities"
        MB["ManifestBuilder"]
        MLB["ModelBuilder"]
        CB["ColumnBuilder"]
        RB["RelationshipBuilder"]
    end

    subgraph "TestData"
        T1["Customers Model"]
        T2["Order_items Model"]
        R1["Orders_order_items Rel"]
    end

    MB -- "model()" --> MLB
    MLB -- "column()" --> CB
    MB -- "relationship()" --> RB
    
    MLB --> T1
    MLB --> T2
    RB --> R1
```

Sources: [core/wren-core/sqllogictest/src/test_context.rs:60-132](), [core/wren-core/sqllogictest/src/test_context.rs:137-190]()

---

## .slt Test File Format and TPC-H Benchmarks

Test definitions conform to the standard `sqllogictest` syntax, supporting statement validation (DDL/DML) and query assertions (DQL). For instance, complex analytical scenarios like TPC-H Query 22 validate correctness of groupings, filters, and subqueries [core/wren-core/sqllogictest/test_files/tpch/q22.slt.part:19-64]().

The `benchmarks` crate measures SQL translation performance by iterating through TPC-H manifests [core/wren-core/benchmarks/src/tpch/run.rs:54-58](), invoking `transform_sql_with_ctx` [core/wren-core/benchmarks/src/tpch/run.rs:66-73](), and averaging latency metrics across iterations [core/wren-core/benchmarks/src/tpch/run.rs:76-83]().

Sources: [core/wren-core/sqllogictest/test_files/tpch/q22.slt.part:1-64](), [core/wren-core/benchmarks/src/tpch/run.rs:29-92]()

---

## Runnable Rust Examples (`wren-example`)

Standalone applications in the `wren-example` crate double as end-to-end integration tests and API references:
*   `plan-sql.rs`: Demonstrates SQL rewriting targeting specific dialects like BigQuery [core/wren-core/wren-example/examples/plan-sql.rs:21-28]().
*   `custom-access-control.rs`: Implements `AccessControlProvider` (e.g., `TenantAccess`) to enforce row-level filtering and column-level denial rules dynamically during `transform_sql_with_ctx_with_access_control` [core/wren-core/wren-example/examples/custom-access-control.rs:15-67]().

**Access Control Logic Space**
```mermaid
graph TD
    subgraph "CodeEntities"
        P["TenantAccess"]
        M["ManifestBuilder"]
        A["AnalyzedWrenMDL"]
    end

    subgraph "Execution"
        S["transform_sql_with_ctx_with_access_control"]
    end

    P -- "row_filter()" --> S
    P -- "column_access()" --> S
    M --> A --> S
    S --> Out["Governed SQL with Tenant Filters"]
```

Sources: [core/wren-core/wren-example/examples/custom-access-control.rs:1-97](), [core/wren-core/wren-example/examples/plan-sql.rs:1-107]()

---

## Context-Loader Crate Tests

The `wren-context-loader` crate tests validate how project layouts, view metadata, and capabilities are assembled into a uniform catalog for host adapters (such as the Warble adapter). 

For example, `view_columns_catalog.rs` verifies that view column declarations (`columns:`) are accurately preserved in the capability catalog as author assertions, and that malformed declarations trigger proper diagnostic errors [core/wren-core/wren-context-loader/tests/view_columns_catalog.rs:1-187]().

**Context Loader Validation Flow**
```mermaid
graph TD
    subgraph "CrateFunctions"
        RP["read_project_dir"]
        AC["assemble"]
        CC["capability_catalog"]
        CD["catalog_document"]
    end

    subgraph "TestFixtures"
        F["view-columns-wren"]
    end

    F --> RP --> AC
    RP --> CC --> CD
    CD --> Out["JSON Catalog Output & Diagnostics"]
```

Sources: [core/wren-context-loader/tests/view_columns_catalog.rs:1-187]()

---

# Page: Python and Connector Tests

# Python and Connector Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren-core-base/manifest-macro/src/lib.rs](core/wren-core-base/manifest-macro/src/lib.rs)
- [core/wren-core-base/src/mdl/manifest.rs](core/wren-core-base/src/mdl/manifest.rs)
- [core/wren-core/core/src/mdl/dialect/inner_dialect.rs](core/wren-core/core/src/mdl/dialect/inner_dialect.rs)
- [core/wren-mdl/mdl.schema.json](core/wren-mdl/mdl.schema.json)
- [core/wren/justfile](core/wren/justfile)
- [core/wren/src/wren/connector/factory.py](core/wren/src/wren/connector/factory.py)
- [core/wren/src/wren/connector/mysql.py](core/wren/src/wren/connector/mysql.py)
- [core/wren/src/wren/connector/postgres.py](core/wren/src/wren/connector/postgres.py)
- [core/wren/src/wren/genbi/cli.py](core/wren/src/wren/genbi/cli.py)
- [core/wren/src/wren/genbi/index.py](core/wren/src/wren/genbi/index.py)
- [core/wren/src/wren/genbi/verify.py](core/wren/src/wren/genbi/verify.py)
- [core/wren/src/wren/skills_content/dlt-connector/scripts/introspect_dlt.py](core/wren/src/wren/skills_content/dlt-connector/scripts/introspect_dlt.py)
- [core/wren/tests/conftest.py](core/wren/tests/conftest.py)
- [core/wren/tests/connectors/test_postgres.py](core/wren/tests/connectors/test_postgres.py)
- [core/wren/tests/unit/test_connector_factory.py](core/wren/tests/unit/test_connector_factory.py)
- [core/wren/tests/unit/test_genbi_verify.py](core/wren/tests/unit/test_genbi_verify.py)
- [core/wren/tests/unit/test_postgres_semicolon_unlimited.py](core/wren/tests/unit/test_postgres_semicolon_unlimited.py)

</details>



This page documents the `pytest`-based test suite for the WrenAI Python package (`wrenai`). The suite covers integration tests for data source connectors, unit tests for query rewriters, connection mechanics, GenBI verification pipelines, and test task automation via `justfile`.

## Overview of Testing Strategy

The WrenAI Python test suite validates end-to-end data integration, type mapping, query transformations, and preflight security checks. It relies on `pytest` fixtures, markers, and environment separation managed through `uv` [core/wren/justfile:10-15](), [core/wren/tests/conftest.py:8-39]().

### Test Categories and Markers

The test suite is structured around distinct functional boundaries:

| Category | Scope & Requirements | Key Test Modules / Files |
| :--- | :--- | :--- |
| **Unit Tests** | Logic that requires no external database or Docker instance. | `tests/unit/test_postgres_semicolon_unlimited.py`, `tests/unit/test_genbi_verify.py` [core/wren/tests/unit/test_postgres_semicolon_unlimited.py:17](), [core/wren/tests/unit/test_genbi_verify.py:17]() |
| **Connector Tests** | Integration tests against real database backends (Docker or local). | `tests/connectors/test_postgres.py`, `tests/connectors/test_mysql.py` [core/wren/tests/connectors/test_postgres.py:35]() |
| **Memory Tests** | LanceDB-backed semantic memory and vector compatibility. | `tests/unit/test_memory.py` [core/wren/justfile:98-104]() |

Sources: [core/wren/tests/conftest.py:8-39](), [core/wren/justfile:54-104]()

---

## Test Infrastructure and Configuration

Root configuration is maintained in `tests/conftest.py`, which defines custom `pytest` markers (`unit`, `postgres`, `mysql`, `duckdb`, `datafusion`, `slow`, etc.) [core/wren/tests/conftest.py:8-39]() and environmental helper fixtures such as `cp1252_default_encoding` which simulates Windows-style file path read/write encodings during tests [core/wren/tests/conftest.py:42-59]().

### Execution via Justfile

Tasks are automated using `just`:
- `just test-unit`: Runs unit test files while ignoring tests that require optional extras like `memory` or `mcp` [core/wren/justfile:57-66]().
- `just test-postgres`: Executes PostgreSQL connector integration tests [core/wren/justfile:74-75]().
- `just test-connector <marker>`: Dynamically runs connector tests matching a specific backend marker [core/wren/justfile:95-96]().
- `just test-memory-slow`: Invokes slow memory tests involving real model loads and persistent LanceDB instances [core/wren/justfile:103-104]().

Sources: [core/wren/justfile:54-104](), [core/wren/tests/conftest.py:8-59]()

---

## Connector Integration Tests

Connector integration tests verify that backend-specific `ConnectorABC` subclasses correctly process raw queries, manage limits, execute dry-runs, and transform cursor payloads into `pyarrow.Table` structures.

### PostgreSQL Connector Integration Flow

PostgreSQL testing utilizes `testcontainers-python` to spin up a ephemeral `postgres:16` instance [core/wren/tests/connectors/test_postgres.py:195-197](). TPC-H sample data is generated via DuckDB (`dbgen`) and bulk-loaded using `psycopg` [core/wren/tests/connectors/test_postgres.py:156-190]().

Title: "Postgres Connector Execution and Arrow Table Building"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL[("User_Query_or_TPCH_Suite")]
    end

    subgraph "Code_Entity_Space"
        TS["TestPostgres"] -->|calls| PC["PostgresConnector.query()"]
        PC -->|executes via cursor| CUR["psycopg.Cursor"]
        CUR -->|raw rows and description| BAPT["_build_pg_arrow_table()"]
        BAPT -->|maps OIDs| OIDMap["_PG_OID_TO_ARROW"]
        BAPT -->|coerces decimals| DecInf["_get_pg_decimal_type()"]
        BAPT -->|returns| PATable["pyarrow.Table"]
    end

    NL --> TS
    PATable --> TS
```
Sources: [core/wren/tests/connectors/test_postgres.py:156-212](), [core/wren/src/wren/connector/postgres.py:28-196]()

### Type Mapping and Decimal Handling

The native `PostgresConnector` bypasses `ibis`, utilizing a hand-rolled OID-to-Arrow type map (`_PG_OID_TO_ARROW`) and advanced precision/scale inference for unconstrained numeric columns [core/wren/src/wren/connector/postgres.py:1-27](), [core/wren/src/wren/connector/postgres.py:101-161](). If decimal values exceed standard `decimal128` thresholds, `_make_pg_decimal_type` automatically upgrades the schema to `decimal256`, or falls back to string representation for non-finite values (`NaN`, `Infinity`) [core/wren/src/wren/connector/postgres.py:90-137]().

Sources: [core/wren/src/wren/connector/postgres.py:1-196](), [core/wren/tests/connectors/test_postgres.py:68-155]()

---

## Unit Tests for Semicolon Stripping and Query Rewriting

Unit tests such as `tests/unit/test_postgres_semicolon_unlimited.py` validate connector string manipulation helpers without needing an active database backend [core/wren/tests/unit/test_postgres_semicolon_unlimited.py:17-34]().

### Query Semicolon and Line Comment Safety

Queries that include trailing semicolons or SQL line comments (e.g., `--`) must be safely sanitized before subquery wrapping or `LIMIT` clause injection [core/wren/tests/unit/test_postgres_semicolon_unlimited.py:36-93](). 

- **Unlimited queries**: Strip trailing semicolons and whitespace [core/wren/tests/unit/test_postgres_semicolon_unlimited.py:36-48]().
- **Limited queries / Dry Runs**: Wrap statements inside subqueries while preserving trailing line comments so that optimization hints or annotations are not accidentally truncated [core/wren/tests/unit/test_postgres_semicolon_unlimited.py:50-93]().

Sources: [core/wren/tests/unit/test_postgres_semicolon_unlimited.py:1-93](), [core/wren/src/wren/connector/mysql.py:31-43]()

---

## GenBI Verification and Preflight Tests

GenBI app generation and deployment are governed by preflight verification tests (`tests/unit/test_genbi_verify.py`) which ensure that agent-authored apps meet strict structural and security requirements before registration or deployment [core/wren/tests/unit/test_genbi_verify.py:1-14]().

### Verification Pipeline Data Flow

Title: "GenBI Preflight Verification and Security Gate"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        REQ["wren genbi verify myapp"]
    end

    subgraph "Code_Entity_Space"
        CLI["genbi_app (cli.py)"] -->|invokes| Verify["verify_app() in verify.py"]
        Verify -->|checks files| IndexChk["Load .wren/apps.yml via index.py"]
        Verify -->|validates mdl| JSONChk["json.loads(mdl.json)"]
        Verify -->|inspects assets| AssetChk["rglob for parquet/duckdb"]
        Verify -->|executes scan| SecScan["_scan_for_secrets()"]
        SecScan -->|default-deny match| PatMatch["_SECRET_PATTERNS"]
    end

    REQ --> CLI
    PatMatch -->|failures list| Verify
```
Sources: [core/wren/src/wren/genbi/verify.py:68-160](), [core/wren/src/wren/genbi/index.py:32-71](), [core/wren/tests/unit/test_genbi_verify.py:69-116]()

### Security Scanning (Default-Deny Rule)

The preflight verifier (`verify_app`) enforces a default-deny security scan across all app files via `_scan_for_secrets()` [core/wren/src/wren/genbi/verify.py:68-102](). It flags any presence of `.env` files, hardcoded connection strings containing credentials, AWS access keys, or secret token assignments, ensuring public static GenBI apps never leak infrastructure secrets [core/wren/src/wren/genbi/verify.py:79-102]().

Sources: [core/wren/src/wren/genbi/verify.py:1-160](), [core/wren/tests/unit/test_genbi_verify.py:136-174]()

---

# Page: A/B Evaluation Framework

# A/B Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren/src/wren/dbt.py](core/wren/src/wren/dbt.py)
- [core/wren/src/wren/genbi/cli.py](core/wren/src/wren/genbi/cli.py)
- [core/wren/src/wren/genbi/index.py](core/wren/src/wren/genbi/index.py)
- [core/wren/src/wren/genbi/verify.py](core/wren/src/wren/genbi/verify.py)
- [core/wren/src/wren/skills_content/dlt-connector/scripts/introspect_dlt.py](core/wren/src/wren/skills_content/dlt-connector/scripts/introspect_dlt.py)
- [core/wren/tests/conftest.py](core/wren/tests/conftest.py)
- [core/wren/tests/fixtures/dbt/quoted_columns/README.md](core/wren/tests/fixtures/dbt/quoted_columns/README.md)
- [core/wren/tests/fixtures/dbt/quoted_columns/catalog.json](core/wren/tests/fixtures/dbt/quoted_columns/catalog.json)
- [core/wren/tests/fixtures/dbt/quoted_columns/manifest.json](core/wren/tests/fixtures/dbt/quoted_columns/manifest.json)
- [core/wren/tests/fixtures/dbt/quoted_columns/run_results.json](core/wren/tests/fixtures/dbt/quoted_columns/run_results.json)
- [core/wren/tests/unit/test_dbt.py](core/wren/tests/unit/test_dbt.py)
- [core/wren/tests/unit/test_genbi_verify.py](core/wren/tests/unit/test_genbi_verify.py)

</details>



The **A/B Evaluation Framework** (internally referred to as the **Spodbtify** framework) is a technical benchmarking system within the WrenAI ecosystem. Located under `evals/`, it is designed to compare different agentic workflows—specifically the **schema-only** approach (standard structural schema-linking) versus the **dbt-integrated** approach (semantic enrichment using dbt metrics and models)—on complex analytical questions [core/wren/tests/conftest.py:1-42]().

## Overview and Purpose

The framework automates the end-to-end lifecycle of an evaluation: validating questions, generating prompts for specific agent configurations, executing agent workflows through the Wren context layer, and scoring the resulting SQL against a ground-truth dataset. This follows the WrenAI philosophy of scaffold-fast and enrich-deep, allowing developers to measure the accuracy lift provided by semantic enrichment [core/wren/src/wren/dbt.py:1-30]().

### Key Objectives
*   **Workflow Comparison**: Quantify the performance difference between agents with only raw schema access and agents with full MDL/dbt context [core/wren/src/wren/dbt.py:69-95]().
*   **Regression Testing**: Ensure updates to `wren-core` transformation rules or the query rewriter do not degrade query accuracy [core/wren/tests/unit/test_dbt.py:92-102]().
*   **Prompt Engineering**: Iteratively refine system prompts used in agent toolkits [core/wren/src/wren/genbi/cli.py:53-84]().

Sources: [core/wren/tests/conftest.py:1-42](), [core/wren/src/wren/dbt.py:1-30](), [core/wren/src/wren/dbt.py:69-95](), [core/wren/tests/unit/test_dbt.py:92-102](), [core/wren/src/wren/genbi/cli.py:53-84]()

## Evaluation Specification (`spodbtify_ab_eval.json`)

The evaluation is governed by a JSON specification file that defines the dataset, questions, and expected outcomes [core/wren/src/wren/dbt.py:31-62]().

| Field | Description |
| :--- | :--- |
| `questions` | An array of natural language analytical queries. |
| `ground_truth_sql` | The reference SQL expected to be generated or equivalent to. |
| `difficulty` | Categorization (Easy, Medium, Hard) for weighted scoring. |
| `context_requirements` | Specific MDL models or dbt metrics required for a correct answer. |

Sources: [core/wren/src/wren/dbt.py:31-62]()

## Data Flow and Execution Pipeline

The evaluation framework follows a structured pipeline managed by `run_eval.py`. It bridges the gap between natural language questions and governed SQL execution by coordinating the underlying engine and data source connectors [core/wren/src/wren/genbi/verify.py:1-160]().

### Evaluation Data Flow

The following diagram illustrates the transition from the "Natural Language Space" (user questions) to the "Code Entity Space" where core transformation modules and connectors operate.

"Evaluation Data Flow: Question to Governed SQL"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Q["AnalyticalQuestion"]
        GT["GroundTruthSQL"]
    end

    subgraph "EvaluationEngine"
        V["validate_spec"]
        P["build_prompt"]
        RA["run_agent_cli"]
        S["score_execution"]
    end

    subgraph "CodeEntitySpace"
        Agent["WrenToolkit"]
        Core["PySessionContext"]
        Rewriter["cte_rewriter"]
        Conn["ConnectorABC"]
    end

    Q --> V
    V --> P
    P --> RA
    RA --> Agent
    Agent --> Core
    Core --> Rewriter
    Rewriter --> Conn
    Conn --> S
    GT --> S
    S --> Result["AccuracyScore"]
```
Sources: [core/wren/src/wren/genbi/verify.py:1-160](), [core/wren/src/wren/genbi/index.py:1-81]()

## Commands Reference (`run_eval.py`)

The framework is operated through four primary sub-commands:

### 1. `validate`
Ensures that the evaluation specification is syntactically correct and that the connected data source contains the necessary tables and columns defined in the MDL [core/wren/src/wren/genbi/verify.py:111-160]().

### 2. `prompt`
Generates system prompts for the agents by pulling metadata from the semantic engine to populate schema context and semantic definitions [core/wren/src/wren/genbi/cli.py:136-147]().

### 3. `run-agent`
Executes the agent against the evaluation questions using different agent configurations (schema-only vs dbt-integrated) [core/wren/tests/unit/test_genbi_verify.py:69-86]().

### 4. `score`
Applies the scoring contract by executing both the generated SQL and ground-truth SQL on the target database via the connector abstraction [core/wren/tests/unit/test_genbi_verify.py:127-149]().

Sources: [core/wren/src/wren/genbi/verify.py:111-160](), [core/wren/src/wren/genbi/cli.py:136-147](), [core/wren/tests/unit/test_genbi_verify.py:69-86](), [core/wren/tests/unit/test_genbi_verify.py:127-149]()

## Scoring Contract

The framework uses a quantitative scoring system (0/1/2) to provide granular feedback:

| Score | Status | Definition |
| :--- | :--- | :--- |
| **0** | **Failure** | The agent failed to generate SQL, or the SQL resulted in a syntax/schema error [core/wren/tests/unit/test_genbi_verify.py:78-87](). |
| **1** | **Partial** | The SQL executed successfully but the result set did not match the ground truth [core/wren/tests/unit/test_genbi_verify.py:88-97](). |
| **2** | **Success** | The SQL executed and the result set matches the ground truth exactly [core/wren/tests/unit/test_genbi_verify.py:69-76](). |

Sources: [core/wren/tests/unit/test_genbi_verify.py:69-97]()

## Implementation Details

The framework leverages agent toolkits to expose the semantic layer to language models. During execution, the system monitors interactions with the core semantic engine [core/wren/src/wren/dbt.py:69-95]().

### Agent Interaction Bridge

This diagram shows how evaluation runners interact with internal SDK components and the Rust-based core via Python bindings, bridging natural language spaces to concrete code execution entities.

"Agent Interaction Bridge: SDK to Core"
```mermaid
sequenceDiagram
    participant RE as run_eval.py
    participant TK as WrenToolkit
    participant WE as WrenEngine
    participant CR as PySessionContext
    participant CF as ConnectorABC

    RE->>TK: from_project(path)
    TK->>WE: InitializeContext
    WE->>CR: load_mdl(target/mdl.json)
    RE->>TK: AskQuestion(NL)
    TK->>CR: transform_sql(query)
    CR-->>TK: GovernedSQL
    TK->>CF: execute_query()
    CF-->>TK: ArrowTable
    TK-->>RE: ExecutionResult
```
Sources: [core/wren/src/wren/dbt.py:69-95](), [core/wren/src/wren/genbi/verify.py:111-160]()

### Key Functions and Classes
*   `WrenToolkit`: The primary interface used by agents to access tools like query execution and dry planning [core/wren/src/wren/dbt.py:69-95]().
*   `DataSource`: An enum that defines supported backend integrations [core/wren/src/wren/dbt.py:47-62]().
*   `PySessionContext`: The Python bindings interface to the Rust semantic engine for SQL transformation [core/wren/src/wren/dbt.py:1-30]().
*   `run_eval.py`: The evaluation entry point managing state and execution loops [core/wren/src/wren/genbi/cli.py:63-84]().

Sources: [core/wren/src/wren/dbt.py:69-95](), [core/wren/src/wren/dbt.py:47-62](), [core/wren/src/wren/dbt.py:1-30](), [core/wren/src/wren/genbi/cli.py:63-84]()

---

# Page: CI/CD and Release Management

# CI/CD and Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-please.yml](.github/workflows/release-please.yml)
- [.github/workflows/wren-ci.yml](.github/workflows/wren-ci.yml)
- [.release-please-manifest.json](.release-please-manifest.json)
- [core/wren/CHANGELOG.md](core/wren/CHANGELOG.md)
- [core/wren/README.md](core/wren/README.md)
- [core/wren/pyproject.toml](core/wren/pyproject.toml)
- [core/wren/src/wren/memory/embeddings.py](core/wren/src/wren/memory/embeddings.py)
- [core/wren/tests/unit/test_index_backend.py](core/wren/tests/unit/test_index_backend.py)
- [core/wren/uv.lock](core/wren/uv.lock)
- [examples/serve-agent/README.md](examples/serve-agent/README.md)
- [release-please-config.json](release-please-config.json)

</details>



This page documents the automation infrastructure used to build, test, and distribute the WrenAI ecosystem. The project utilizes a monorepo structure with independent versioning for various components across Rust, Python, and TypeScript/WASM.

## Overview of Release Orchestration

WrenAI uses **release-please** to automate versioning and changelog generation based on Conventional Commits. The release process is governed by two primary workflows:

1.  **Stable Releases**: Triggered automatically when a release PR from `release-please` is merged into `main` [` .github/workflows/release-please.yml:4-6`]().
2.  **RC (Release Candidate) Releases**: Manually triggered via `workflow_dispatch` to test features before a stable release [` .github/workflows/rc-release.yml:4-5`]().

### Release Version Tracking
Versions are tracked in two configuration files at the repository root:
*   `release-please-config.json`: Defines the packages, their paths, and component names [`release-please-config.json:6-121`](). It maps components like `wren` to their directory `core/wren` [`release-please-config.json:20-21`]().
*   `.release-please-manifest.json`: Stores the current version for every managed package [` .github/workflows/release-please.yml:42-42`]().

### Release Flow Diagram
The following diagram illustrates how code changes flow from commits to published artifacts.

**WrenAI Release Pipeline**
```mermaid
graph TD
    subgraph "Natural_Language_Commits"
        [ "feat: add snowflake support" ] --> [ "Pull Request" ]
        [ "fix: resolve join ambiguity" ] --> [ "Pull Request" ]
        [ "Pull Request" ] --> [ "Merge to main" ]
    end

    subgraph "Release_Orchestration_Logic"
        [ "Merge to main" ] --> [ "release-please-action" ]
        [ "release-please-action" ] --> [ "Release PR Created/Updated" ]
        [ "Release PR Created/Updated" ] -- "Merge PR" --> [ "release-please.yml" ]
        
        [ "workflow_dispatch" ] --> [ "rc-release.yml" ]
    end

    subgraph "Artifact_Publishing_Jobs"
        [ "release-please.yml" ] -- "calls" --> [ "publish-wren.yml" ]
        [ "release-please.yml" ] -- "calls" --> [ "publish-wren-core-py.yml" ]
        [ "rc-release.yml" ] -- "calls" --> [ "publish-wren-core-wasm-rc.yml" ]
    end

    [ "publish-wren.yml" ] --> [ "PyPI: wrenai" ]
    [ "publish-wren-core-wasm-rc.yml" ] --> [ "npm: @rc tag" ]
```
Sources: [` .github/workflows/release-please.yml:1-37`](), [` .github/workflows/rc-release.yml:1-20`](), [`release-please-config.json:1-127`]()

---

## Component Publishing

The monorepo contains several distinct packages, each with its own publishing logic and target registry.

### Python Packages (PyPI)
The following packages are published to PyPI using GitHub's Trusted Publishing (OIDC):
*   `wren-core-py`: Rust-based Python bindings [` .github/workflows/release-please.yml:44-54`]().
*   `wren`: The main `wrenai` CLI and SDK [` .github/workflows/release-please.yml:68-78`]().
*   `wren-langchain` & `wren-pydantic`: Agent framework toolkits [` .github/workflows/release-please.yml:93-114`]().

The `wren-core-py` release includes a synchronization step: `sync-wren-core-py-lock.yml` automatically opens a PR to bump the `uv.lock` and `pyproject.toml` floor in the downstream `core/wren` package [` .github/workflows/sync-wren-core-py-lock.yml:1-5`]().

### Rust Crates (crates.io)
The core Rust logic is published to crates.io. Because these crates have internal dependencies, they are published "bottom-up":
1.  `wren-manifest-macro` [` .github/workflows/publish-wren-crates.yml:59-62`]()
2.  `wren-core-base` [` .github/workflows/publish-wren-crates.yml:64-67`]()
3.  `wren-semantic-core` [` .github/workflows/publish-wren-crates.yml:69-72`]()

### WebAssembly (npm)
The `wren-core-wasm` package is published to npm. It utilizes two different authentication methods:
*   **Stable**: Uses OIDC-based Trusted Publishing [` .github/workflows/publish-wren-core-wasm.yml:29-32`]().
*   **RC**: Uses a classic `NPM_TOKEN` secret because npm limits a package to a single Trusted Publisher [` .github/workflows/publish-wren-core-wasm-rc.yml:4-7`]().

The build uses `wasm-pack` with the `--target web` flag [` .github/workflows/publish-wren-core-wasm.yml:84-84`]().

---

## Build System and Tooling

WrenAI employs a multi-language build system managed primarily through GitHub Actions and standard package managers.

| Package | Language | Build Tool | Dependency Manager |
| :--- | :--- | :--- | :--- |
| `wren-core` | Rust | `cargo` | `Cargo` |
| `wren-core-py` | Rust/Python | `maturin` | `uv` / `Cargo` |
| `wren-core-wasm`| Rust/TS | `wasm-pack` | `npm` |
| `wren` (CLI) | Python | `hatchling` | `uv` |

The `wren` package uses `uv` for dependency management and `just` as a task runner for local development commands. The CI pipeline `wren-ci.yml` executes linting and unit tests for the Python SDK, including specific connector tests for PostgreSQL and MySQL [` .github/workflows/wren-ci.yml:80-93`]().

For details, see [Build System and Tooling](#9.1).

Sources: [` .github/workflows/wren-ci.yml:1-132`](), [`release-please-config.json:6-121`](), [` .github/workflows/publish-wren-core-wasm.yml:38-59`]()

---

## Documentation and Sync

Documentation is maintained within the `docs/` directory and synchronized to external platforms.
*   **Sync Logic**: A specialized workflow handles the propagation of documentation updates to the production site.
*   **Integration**: Quickstart guides are provided for over 50 AI client integrations.

For details, see [Documentation and Sync](#9.2).

---

## Versioning and RC Workflow

The `rc-release.yml` workflow allows developers to trigger a release candidate for any specific component [` .github/workflows/rc-release.yml:5-15`](). It determines the next version by inspecting the pending `release-please` branch to find the projected version number [` .github/workflows/rc-release.yml:58-66`]().

For Python packages, the version is converted to PEP 440 format (e.g., `0.25.0-rc.1` becomes `0.25.0rc1`) [` .github/workflows/rc-release.yml:112-113`]().

**CI/CD Entity Mapping**
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        [ "release-please-config.json" ]
        [ ".release-please-manifest.json" ]
        [ "Cargo.toml" ]
        [ "uv.lock" ]
        [ "pyproject.toml" ]
    end

    subgraph "Automation_Workflows"
        [ "release-please.yml" ]
        [ "rc-release.yml" ]
        [ "sync-wren-core-py-lock.yml" ]
    end

    [ "release-please.yml" ] -- "reads config" --> [ "release-please-config.json" ]
    [ "release-please.yml" ] -- "updates version" --> [ ".release-please-manifest.json" ]
    [ "rc-release.yml" ] -- "calculates next version" --> [ "release-please-config.json" ]
    [ "sync-wren-core-py-lock.yml" ] -- "uv add rewrites" --> [ "pyproject.toml" ]
    [ "sync-wren-core-py-lock.yml" ] -- "updates" --> [ "uv.lock" ]
```
Sources: [` .github/workflows/release-please.yml:38-43`](), [` .github/workflows/rc-release.yml:72-85`](), [` .github/workflows/sync-wren-core-py-lock.yml:65-81`](), [`release-please-config.json:1-127`]()

---

# Page: Build System and Tooling

# Build System and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-wren-core-py.yml](.github/workflows/publish-wren-core-py.yml)
- [.github/workflows/sync-wren-core-py-lock.yml](.github/workflows/sync-wren-core-py-lock.yml)
- [core/wren-core-base/manifest-macro/src/lib.rs](core/wren-core-base/manifest-macro/src/lib.rs)
- [core/wren-core-base/src/mdl/manifest.rs](core/wren-core-base/src/mdl/manifest.rs)
- [core/wren-core-py/Cargo.lock](core/wren-core-py/Cargo.lock)
- [core/wren-core-py/Cargo.toml](core/wren-core-py/Cargo.toml)
- [core/wren-core-py/README.md](core/wren-core-py/README.md)
- [core/wren-core/Cargo.toml](core/wren-core/Cargo.toml)
- [core/wren-core/core/src/mdl/dialect/inner_dialect.rs](core/wren-core/core/src/mdl/dialect/inner_dialect.rs)
- [core/wren-mdl/mdl.schema.json](core/wren-mdl/mdl.schema.json)
- [core/wren/justfile](core/wren/justfile)
- [core/wren/src/wren/connector/factory.py](core/wren/src/wren/connector/factory.py)
- [core/wren/src/wren/connector/mysql.py](core/wren/src/wren/connector/mysql.py)

</details>



WrenAI utilizes a multi-language, monorepo-friendly build system designed to bridge high-performance Rust logic with accessible Python and JavaScript interfaces. The system coordinates Cargo workspaces for the core engine, Maturin for Python native extensions, and modern Python package managers (`uv`) for dependency resolution, lockfiles, and the lock-sync workflow.

## Multi-Language Workspace Architecture

The build system is organized into distinct layers, each utilizing the appropriate toolchain for its language while maintaining tight integration through task runners and workspace configurations.

### Rust Workspace
The foundation of the system is a set of Rust crates managed via a Cargo workspace [core/wren-core/Cargo.toml:1-3]().
- **`wren-core-base`**: Contains foundational MDL data structures and the `python-binding` feature flag [core/wren-core-py/Cargo.toml:17-17]().
- **`wren-semantic-core`**: The primary semantic engine built on Apache DataFusion [core/wren-core/Cargo.toml:17-26]().
- **`wren-core-py`**: The native Python extension (cdylib) that uses PyO3 to expose Rust functionality to Python [core/wren-core-py/Cargo.toml:10-15]().

### Python Ecosystem
WrenAI manages Python dependencies and builds across several primary packages:
1. **`wren-core-py`**: Managed by `uv` and `maturin`. It serves as the low-level binding to the Rust engine [core/wren-core-py/Cargo.toml:1-37]().
2. **`wrenai` (`core/wren`)**: Managed by `uv` with Hatchling packaging. This is the high-level CLI and SDK that consumes the `wren-core-py` wheels [core/wren/justfile:11-11]().

### Tooling Orchestration

| Tool | Role | Scope |
| :--- | :--- | :--- |
| **Cargo** | Rust compilation and testing | `wren-core`, `wren-core-base`, `wren-core-py` |
| **Maturin** | Build backend for Rust-Python packages | `wren-core-py` |
| **uv** | Fast dependency resolution, workspace syncing, and lock management | `wren-core-py`, `core/wren` |
| **just** | Task runner for cross-package workflows | Global and package-specific `justfile` |
| **wasm-pack** | WASM build and packaging | `wren-core-wasm` |

Sources: [core/wren-core/Cargo.toml:1-37](), [core/wren-core-py/Cargo.toml:1-37](), [core/wren/justfile:1-118]()

---

## Task Runner: `justfile` Workflows

WrenAI uses `justfile` to standardize development tasks across different language stacks. The package-specific justfiles allow developers to build and test modules in isolation or as part of an integrated flow.

### Development Lifecycle
The `justfile` in `core/wren` defines the standard lifecycle for the CLI and engine integration:
1. **`just install`**: Synchronizes Python dependencies using `uv sync` [core/wren/justfile:10-11]().
2. **`just build-core`**: Navigates to the Rust binding directory to trigger a native build via Maturin [core/wren/justfile:34-35]().
3. **`just use-local-core`**: Rebuilds the Rust engine and overlays the local wheel into the current `.venv` using `uv pip install --reinstall` [core/wren/justfile:38-40]().
4. **`just test`**: Orchestrates `pytest` runs, including specialized connector tests [core/wren/justfile:54-85]().

### Code Entity Space: Build Task Flow
This diagram maps high-level development tasks to the underlying code entities and tools they invoke, bridging natural language intent with code entities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        J_BUILD_CORE["BuildLocalRustEngine"]
        J_USE_LOCAL["OverlayLocalWheelIntoVenv"]
        J_TEST_CONN["RunConnectorTests"]
    end

    subgraph "CodeEntitySpace"
        J_FILE["core/wren/justfile"]
        CARGO_TOML["core/wren-core/Cargo.toml"]
        WCP_TOML["core/wren-core-py/Cargo.toml"]
        PYTEST_MODULE["core/wren/tests/connectors/"]
        WHEEL_DIR["core/wren-core-py/target/wheels/"]
    end

    J_BUILD_CORE --> J_FILE
    J_FILE --> CARGO_TOML
    J_FILE --> WCP_TOML
    J_USE_LOCAL --> WHEEL_DIR
    J_TEST_CONN --> PYTEST_MODULE
```
Sources: [core/wren/justfile:34-85](), [core/wren-core-py/Cargo.toml:10-15](), [core/wren-core/Cargo.toml:1-37]()

---

## Python Binding Generation (Maturin & PyO3)

The `wren-core-py` package is a bridge between Rust and Python, utilizing PyO3 and Maturin [core/wren-core-py/README.md:1-3]().

### Configuration Highlights
- **ABI Support**: Uses `abi3-py311` to ensure compatibility across Python 3.11+ versions without recompilation for every patch release [core/wren-core-py/Cargo.toml:15-15]().
- **Crate Type**: Defined as `cdylib` to produce a shared library suitable for loading by the Python interpreter [core/wren-core-py/Cargo.toml:10-12]().
- **Dependencies**: Links directly to the local workspace paths for `wren-core` and `wren-core-base` [core/wren-core-py/Cargo.toml:16-17]().

Sources: [core/wren-core-py/Cargo.toml:1-37](), [core/wren-core-py/README.md:1-33]()

---

## Dependency Management: `uv` Lockfiles and Lock-Sync Workflow

WrenAI uses `uv` lockfiles (`uv.lock`) across Python packages to guarantee reproducible builds. Because `wren-core-py` is published independently to PyPI, updating the engine requires a downstream lock-sync workflow in `core/wren`.

### The Lock-Sync Workflow
When a new version of `wren-core-py` is published, the repository automatically triggers `.github/workflows/sync-wren-core-py-lock.yml` to update `core/wren/pyproject.toml` and relock `core/wren/uv.lock` [.github/workflows/sync-wren-core-py-lock.yml:1-6]().

1. **Version Resolution**: Extracts the released version from inputs or `.release-please-manifest.json` [.github/workflows/sync-wren-core-py-lock.yml:48-61]().
2. **Floor Bump and Relock**: Runs `uv add --no-sync "wren-core-py>=${VERSION}"` inside `core/wren` with retry logic to accommodate PyPI index propagation delays [.github/workflows/sync-wren-core-py-lock.yml:65-86]().
3. **Consistency Check**: Validates the generated lockfile via `uv lock --check` [.github/workflows/sync-wren-core-py-lock.yml:87-90]().
4. **Pull Request Automation**: Automatically commits changes to `pyproject.toml` and `uv.lock`, opens a tracking PR, or updates an existing one [.github/workflows/sync-wren-core-py-lock.yml:100-126]().

### Code Entity Space: Lock-Sync Data Flow
This diagram illustrates the lock-sync workflow components and their interactions with lockfiles.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RELEASE_CORE["PublishWrenCorePyToPyPI"]
        SYNC_LOCK["RelockWrenAgainstNewEngine"]
        VALIDATE_LOCK["CheckUvLockConsistency"]
    end

    subgraph "CodeEntitySpace"
        WORKFLOW_FILE[".github/workflows/sync-wren-core-py-lock.yml"]
        PUBLISH_WORKFLOW[".github/workflows/publish-wren-core-py.yml"]
        WREN_PYPROJECT["core/wren/pyproject.toml"]
        WREN_LOCK["core/wren/uv.lock"]
    end

    RELEASE_CORE --> PUBLISH_WORKFLOW
    PUBLISH_WORKFLOW --> SYNC_LOCK
    SYNC_LOCK --> WORKFLOW_FILE
    WORKFLOW_FILE --> WREN_PYPROJECT
    WORKFLOW_FILE --> WREN_LOCK
    WREN_LOCK --> VALIDATE_LOCK
```
Sources: [.github/workflows/sync-wren-core-py-lock.yml:1-126](), [.github/workflows/publish-wren-core-py.yml:187-207]()

---

## High-Level Python Packaging (`wrenai` with Hatchling)

The high-level Python package `wrenai` (`core/wren`) uses Hatchling as its build backend (declared in its `pyproject.toml`). It bundles CLI commands, project generators, memory management, and data source connectors.

- **Connector Modules**: Connectors such as PostgreSQL, MySQL, DuckDB, and Snowflake are dynamically loaded via `wren.connector.factory` [core/wren/src/wren/connector/factory.py:50-78]().
- **Optional Extras**: Optional dependencies like MySQL or DuckDB are managed via extras (`uv sync --extra mysql`) to keep lightweight installations clean [core/wren/justfile:16-26](), [core/wren/src/wren/connector/factory.py:32-40]().

Sources: [core/wren/justfile:10-29](), [core/wren/src/wren/connector/factory.py:1-78]()

---

## Publish Workflows for PyPI and npm

Releasing components across the monorepo is managed through GitHub Actions workflows coordinated by `release-please` and specialized publishing pipelines.

- **PyPI Publishing (`publish-wren-core-py.yml`)**: Builds cross-platform wheels for Linux, macOS, and Windows via `PyO3/maturin-action`, performs smoke tests on installed wheels, and publishes to PyPI using trusted OIDC publishers [.github/workflows/publish-wren-core-py.yml:25-207]().
- **npm Publishing (`publish-wren-core-wasm.yml`)**: Compiles `wren-core-wasm` using `wasm-pack` and publishes the WebAssembly package to the npm registry with trusted publishing [.github/workflows/publish-wren-core-wasm.yml:1-98]().

Sources: [.github/workflows/publish-wren-core-py.yml:1-207](), [.github/workflows/publish-wren-core-wasm.yml:1-98]()

---

# Page: Documentation and Sync

# Documentation and Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/core/guides/refine.md](docs/core/guides/refine.md)
- [docs/core/reference/mdl.md](docs/core/reference/mdl.md)
- [docs/core/reference/operational.md](docs/core/reference/operational.md)

</details>



The documentation system for Wren AI is designed as a single source of truth that bridges the gap between the technical implementation in the monorepo and the external documentation site (`docs.getwren.ai`) [docs/core/README.md:1-6](). It utilizes a combination of structured Markdown files, automated sync workflows, and agent-specific "discovery stubs" to ensure that both human developers and AI agents have access to up-to-date system information.

Sources: [docs/core/README.md:1-6]()

---

## Documentation Structure

The primary documentation resides in the `docs/core/` directory [docs/core/README.md:1-3](). This directory is organized into specific domains to support different user journeys and technical requirements:

| Directory | Content Type | Purpose |
| :--- | :--- | :--- |
| `concepts/` | High-level architecture | Explains the "why" behind the system (e.g., MDL, agent learning loops) [docs/core/README.md:17-22](). |
| `get_started/` | Onboarding | Installation guides, quickstarts, and database connection basics [docs/core/README.md:11-15](). |
| `guides/` | Practical recipes | Deep dives into modeling, memory management, and dbt integration [docs/core/README.md:24-33](). |
| `reference/` | Technical API | CLI command details, skill schemas, and architecture specs [docs/core/README.md:35-38](). |
| `sdk/` | Framework integration | Documentation for `wren-langchain`, `wren-pydantic`, and `wren-core-wasm` [docs/core/sdk/overview.md:1-10](). |

### Agent Quickstart Guides
Wren AI provides specialized agent-specific quickstart guides for over 50 AI client integrations located in `docs/core/get_started/quickstart-with-agent/` [docs/core/get_started/quickstart-with-agent/adal.md:1-5](). These are tailored for AI clients such as **Claude Code**, **AdaL**, **Antigravity**, and **Aider**, providing specific instructions for installing the Wren discovery stub via `npx skills add Canner/WrenAI --agent <name>` [docs/core/get_started/quickstart-with-agent/adal.md:15-17]().

Sources: [docs/core/README.md:1-38](), [docs/core/sdk/overview.md:1-10](), [docs/core/get_started/quickstart-with-agent/adal.md:1-17]()

---

## Documentation Sync Mechanism

The documentation is synced from the main repository to an external documentation site (published at `docs.getwren.ai`) using an **additive overlay** strategy [docs/core/README.md:5-6]().

### Sync Configuration (`.sync.yml`)
The `.sync.yml` file provides a declarative configuration for the sync process [docs/core/.sync.yml:1-3]().
- **Target**: Files are mapped to `docs/oss` in the target repository [docs/core/.sync.yml:4]().
- **Mode**: `additive` ensures that the sync only copies or overwrites files; it never deletes them automatically to prevent accidental loss of legacy content [docs/core/.sync.yml:6-11]().
- **Scope**: Explicitly lists `sync_files` (like `introduction.mdx`) and `sync_dirs` (get_started, concepts, guides, reference, and sdk) [docs/core/.sync.yml:13-26]().

### Sync Execution Flow
The sync is performed by the `sync-docs.yml` GitHub Action, which triggers on pushes to the `main` branch involving changes within the `docs/core/` path [.github/workflows/sync-docs.yml:3-12](). A local script `scripts/sync-docs.sh` is also provided for manual synchronization using the GitHub CLI (`gh`) [scripts/sync-docs.sh:1-13]().

Title: Documentation Sync Data Flow
```mermaid
graph TD
    SourceRepo["docs/core/"] --> SyncConfig[".sync.yml"]
    SyncConfig --> Script["scripts/sync-docs.sh"]
    Script --> Action["sync-docs.yml"]
    Action --> TargetRepo["docs/oss/"]

    subgraph "WrenAI Repo Source"
        SourceRepo
        SyncConfig
        Script
    end

    subgraph "GitHub Actions Workflow"
        Action
    end

    subgraph "Docs Site Repo Target"
        TargetRepo
    end
```
Sources: [.github/workflows/sync-docs.yml:18-75](), [docs/core/.sync.yml:1-26](), [scripts/sync-docs.sh:14-99]()

---

## Skill Delivery and Discovery

Wren AI uses a "served content" model for agent skills to prevent version drift between the CLI and the documentation the agent reads [docs/core/reference/skills.md:16-29]().

### Implementation Details
1. **Discovery Stub**: A small (~50 line) Markdown file (`SKILL.md`) is installed into the agent's local directory (e.g., `~/.claude/skills/wren/SKILL.md` for Claude Code) [docs/core/reference/skills.md:19-21](). It teaches the agent how to fetch full guides from the CLI [docs/core/reference/skills.md:20-21]().
2. **CLI Serving**: The `wren skills get <name>` command prints the actual workflow guides to `stdout`. This ensures the guide matches the installed `wrenai` package version [docs/core/reference/skills.md:22-23]().
3. **CI Guard**: A bundled CI guard (`tests/unit/test_served_content_guard.py`) validates every CLI command mentioned in served skill content against the real CLI command tree to ensure guides never reference non-existent flags [docs/core/reference/skills.md:76-79]().

Title: Agent Skill Retrieval and Execution
```mermaid
sequenceDiagram
    participant AIAgent as "AI Agent (Claude/Cursor)"
    participant DiscoveryStub as "Discovery Stub (SKILL.md)"
    participant WrenCLI as "Wren CLI (wrenai)"
    participant ReferenceDocs as "Reference Docs (Web)"

    AIAgent->>DiscoveryStub: "Read instructions on start"
    AIAgent->>WrenCLI: "Execute 'wren skills get usage'"
    WrenCLI-->>AIAgent: "Return Markdown Workflow Guide"
    AIAgent->>AIAgent: "Reason about steps (Recall -> Fetch -> Query)"
    AIAgent->>WrenCLI: "Execute 'wren memory recall -q ...'"
    AIAgent->>WrenCLI: "Execute 'wren query --sql ...'"
    AIAgent->>ReferenceDocs: "(Optional) Browse deep reference via URL"
```
Sources: [docs/core/reference/skills.md:54-73](), [docs/core/reference/skills.md:76-79]()

---

## SDK Documentation

Wren AI maintains specific documentation for its agent framework adapters. These SDKs allow developers to embed the Wren AI context layer directly into custom agent loops [docs/core/sdk/overview.md:1-10]().

### Integration Primitives
The SDKs (LangChain and Pydantic AI) expose the same primitives available in the CLI to the agent's tool-calling interface:

| SDK Tool | CLI Equivalent | Purpose |
| :--- | :--- | :--- |
| `wren_query` | `wren query` | Governed SQL execution [docs/core/sdk/langchain.md:99](). |
| `wren_dry_plan` | `wren dry-plan` | Shows expanded SQL/joins [docs/core/sdk/langchain.md:100](). |
| `wren_fetch_context`| `wren memory fetch` | Retrieves relevant MDL snippets [docs/core/sdk/langchain.md:102](). |
| `wren_recall_queries`| `wren memory recall`| Finds similar past NL-SQL pairs [docs/core/sdk/langchain.md:103](). |

### Memory Management
The `wren-langchain` and `wren-pydantic` SDKs automatically detect the presence of the `.wren/memory/` directory to enable or disable memory-related tools [docs/core/sdk/langchain.md:78-79](). Developers can toggle `include_memory_write=False` to provide agents with read-only access to curated business context [docs/core/sdk/langchain.md:86-87]().

Sources: [docs/core/sdk/langchain.md:67-105](), [docs/core/sdk/pydantic.md:67-107]()

---

# Page: Glossary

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