<!-- source: DeepWiki mcp.deepwiki.com · repo Canner/WrenAI · page 4 Wren CLI and Python SDK (wrenai) · fetched 2026-11-19 -->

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

