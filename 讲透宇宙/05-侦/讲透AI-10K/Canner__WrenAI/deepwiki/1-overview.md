<!-- source: DeepWiki mcp.deepwiki.com · repo Canner/WrenAI · page 1 Overview · fetched 2026-11-19 -->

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

