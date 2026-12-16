<!-- source: DeepWiki mcp.deepwiki.com · repo cocoindex-io/cocoindex · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [README.md](README.md)
- [docs/src/content/docs/common_resources/rate_limiting.mdx](docs/src/content/docs/common_resources/rate_limiting.mdx)
- [docs/src/content/docs/getting_started/quickstart.mdx](docs/src/content/docs/getting_started/quickstart.mdx)
- [docs/src/content/example-posts/multi-codebase-summarization.md](docs/src/content/example-posts/multi-codebase-summarization.md)
- [docs/src/content/example-posts/pdf-to-markdown.md](docs/src/content/example-posts/pdf-to-markdown.md)
- [docs/src/data/docs-sidebar.ts](docs/src/data/docs-sidebar.ts)
- [docs/src/data/section-grids.ts](docs/src/data/section-grids.ts)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



CocoIndex is a data transformation framework designed for AI applications that require continuously fresh context from diverse data sources [README.md:18-22](). It allows users to declare transformations using a **Target = F(Source)** mental model [docs/src/content/example-posts/multi-codebase-summarization.md:31-33](), where the engine automatically handles incremental processing, change detection, and state reconciliation [pyproject.toml:8-10]().

As a parent page, this overview provides a high-level introduction to CocoIndex, its architecture, and core programming concepts. For detailed implementation guides and tutorials, see our child pages:
- **Getting Started**: Installation via `pip`/`uv` with optional dependencies, the quickstart tutorial, project scaffolding via CLI, and first pipeline walkthrough. For details, see [Getting Started](#1.1).
- **Documentation Site**: Documentation infrastructure using the Astro site, layouts, sidebar/section-grid data, content collections, and release workflows. For details, see [Documentation Site](#1.2).

For broader details about architecture and core programming abstractions, see:
- Architecture and internals: [Architecture Overview](#2)
- Core programming model: [Core Programming Model](#3)

Sources: [pyproject.toml:8-10](), [README.md:18-22](), [docs/src/content/example-posts/multi-codebase-summarization.md:31-33]()

## Purpose and Mental Model

CocoIndex addresses the complexity of maintaining AI indices (vector stores, knowledge graphs, search databases) by moving away from imperative ETL scripts toward a declarative, state-driven paradigm.

### The Mental Model: Target = F(Source)
The framework treats your data pipeline like a reactive spreadsheet or UI framework:
- **Spreadsheets**: You declare formulas; cells recompute automatically when inputs change.
- **React**: You declare UI as a function of state; the runtime updates the DOM to match.
- **CocoIndex**: You declare **Target States** (what should exist in your downstream store) as a function of your source data. The engine computes the delta ($\Delta$) and synchronizes minimal inserts, updates, and deletes [README.md:18-22](), [docs/src/content/example-posts/multi-codebase-summarization.md:31-33]().

Sources: [README.md:18-22](), [docs/src/content/example-posts/multi-codebase-summarization.md:31-33]()

## Key Features

| Feature | Technical Implementation |
|:---|:---|
| **Incremental Processing** | Only the $\Delta$ (delta) is reprocessed on changes using LMDB-backed fingerprinting and stable key tracking. |
| **Declarative Sync** | Users define the desired state; CocoIndex handles the `INSERT`/`UPDATE`/`DELETE` lifecycle. |
| **Logic Change Detection** | The engine detects changes in Python code via AST fingerprinting and triggers re-indexing. |
| **Hybrid Engine** | A high-performance Rust core exposed via PyO3 bindings with a developer-friendly Python SDK. |
| **Live Mode** | Real-time updates for streaming sources like Kafka or file watchers. |

Sources: [pyproject.toml:59-63](), [README.md:18-22]()

## System Architecture

CocoIndex utilizes a multi-layered hybrid architecture where Python defines user-facing application logic and Rust manages high-concurrency execution, memory management, and state persistence.

### High-Level Data Flow

```mermaid
graph TD
    subgraph "Python Layer (SDK) [python/cocoindex/]"
        App["App [python/cocoindex/_internal/app.py]"]
        ProcComp["Processing Component [python/cocoindex/_internal/api.py]"]
        CocoFn["@coco.fn [python/cocoindex/_internal/function.py]"]
    end

    subgraph "Rust Layer (Core Engine) [rust/]"
        CoreEngine["Core Engine [rust/core/src/engine/]"]
        LMDB["State Store (LMDB) [rust/core/src/state/]"]
        Fingerprinter["Fingerprinter [rust/utils/src/fingerprint/]"]
    end

    subgraph "External Systems"
        Source["Sources (AmazonS3, GoogleDrive, LocalFS)"]
        Target["Targets (Postgres, Qdrant, LanceDB)"]
    end

    Source --> App
    App --> ProcComp
    ProcComp --> CocoFn
    CocoFn <--> CoreEngine
    CoreEngine --> LMDB
    CoreEngine --> Fingerprinter
    ProcComp --> Target
```
Sources: [README.md:18-22](), [pyproject.toml:59-63]()

### Code Entity Space Mapping

The following diagram bridges natural language concepts to their exact code entities across the Python SDK, PyO3 FFI layer, and the Rust core engine.

```mermaid
graph LR
    subgraph "User Code Space"
        U_App["coco.App"]
        U_Fn["@coco.fn"]
        U_Mount["coco.mount()"]
    end

    subgraph "Internal Python API [python/cocoindex/_internal/]"
        API_App["App [app.py]"]
        API_Ctx["ComponentContext [component_ctx.py]"]
        API_Tgt["TargetState [target_state.py]"]
    end

    subgraph "Rust FFI [rust/py/]"
        PyO3["PyO3 Bindings [rust/py/src/lib.rs]"]
    end

    subgraph "Rust Core Engine [rust/core/]"
        R_Engine["Engine [rust/core/src/engine/mod.rs]"]
        R_State["LMDB State [rust/core/src/state/mod.rs]"]
    end

    U_App --> API_App
    U_Mount --> API_Ctx
    API_App --> PyO3
    API_Ctx --> PyO3
    PyO3 --> R_Engine
    R_Engine --> R_State
    API_Tgt -.-> R_Engine
```
Sources: [pyproject.toml:59-66]()

## Core Programming Entities

### 1. App
The `App` is the top-level unit of execution. It bundles the main transformation logic, source directories, and configuration settings. When executed via the CLI (`cocoindex update`), it triggers the root processing component [docs/src/content/example-posts/multi-codebase-summarization.md:107-113]().
- **Python Module:** `python/cocoindex/_internal/app.py`
- **Key Operations:** `app.update()`, `app.setup()`, `app.drop()`

### 2. Processing Component
A unit of execution that owns a set of target states and isolates errors. It is identified by a stable **Component Path** (e.g., `project/my_project`). If a component path disappears in a subsequent run, CocoIndex automatically removes all target states associated with it [docs/src/content/example-posts/multi-codebase-summarization.md:157-175]().
- **Python Module:** `python/cocoindex/_internal/component_ctx.py`
- **Key Functions:** `coco.mount()`, `coco.use_mount()`, `coco.mount_each()` [docs/src/content/example-posts/pdf-to-markdown.md:92]()

### 3. Target State
A declarative description of what should exist in an external system. Users do not manually issue `INSERT` or `DELETE` statements; instead, they declare rows or files using helpers like `declare_row()` or `declare_file()` [docs/src/content/example-posts/pdf-to-markdown.md:133]().
- **Python Module:** `python/cocoindex/_internal/target_state.py`
- **Abstractions:** `TableTarget`, `DirTarget`, `CollectionTarget`

### 4. Memoized Functions (@coco.fn)
Functions decorated with `@coco.fn(memo=True)` cache execution outputs. The engine tracks input arguments, Python AST fingerprinting for logic changes, and context dependencies. If none change, execution is skipped [docs/src/content/example-posts/pdf-to-markdown.md:124-131]().
- **Python Module:** `python/cocoindex/_internal/function.py`

Sources: [docs/src/content/example-posts/multi-codebase-summarization.md:107-175](), [docs/src/content/example-posts/pdf-to-markdown.md:92-133]()

## Build and Runtime Environment

CocoIndex is built as a hybrid Python package with a native Rust extension module.
- **Build Tool:** `maturin` manages PyO3 compilation and package wheel generation [pyproject.toml:1-3]().
- **Python Support:** Supports Python versions `3.11` through `3.14`, including experimental free-threaded builds [pyproject.toml:11-36]().
- **CLI Entrypoint:** The `cocoindex` command-line utility administers pipeline lifecycles [pyproject.toml:56-57]().

Sources: [pyproject.toml:1-67]()

## Component Ecosystem

CocoIndex provides a rich suite of built-in connectors, storage integrations, and AI processing operations:
- **Sources:** Local File System, Amazon S3, Google Drive, PostgreSQL, Kafka, OCI Object Storage, and Azure Blob Storage [pyproject.toml:76-98]().
- **Processing Operations:** Text chunking (`RecursiveSplitter`), embeddings (`SentenceTransformerEmbedder`, `LiteLLMEmbedder`), and entity resolution [pyproject.toml:72-74](), [pyproject.toml:99-104]().
- **Target Stores:** PostgreSQL (pgvector), Qdrant, LanceDB, Neo4j, FalkorDB, SurrealDB, Apache Doris, BigQuery, Snowflake, SQLite (sqlite-vec), Turbopuffer, Valkey, and zvec [pyproject.toml:75-98]().

Sources: [pyproject.toml:71-139]()

## Getting Started and Documentation

For practical guides on installing CocoIndex and writing your first incremental pipeline, proceed to child page [Getting Started](#1.1). For details on the Astro documentation site infrastructure, see child page [Documentation Site](#1.2).

Sources: [docs/src/data/docs-sidebar.ts:23-33]()

---

