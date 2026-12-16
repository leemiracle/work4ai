<!-- source: DeepWiki mcp.deepwiki.com · repo googleapis/mcp-toolbox · page 1 MCP Toolbox for Databases — Overview · fetched 2026-11-19 -->

# MCP Toolbox for Databases — Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/integration.cloudbuild.yaml](.ci/integration.cloudbuild.yaml)
- [.ci/test_with_coverage.sh](.ci/test_with_coverage.sh)
- [.golangci.yaml](.golangci.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [cmd/internal/flags.go](cmd/internal/flags.go)
- [cmd/root.go](cmd/root.go)
- [cmd/root_test.go](cmd/root_test.go)
- [cmd/version.txt](cmd/version.txt)
- [docs/en/documentation/connect-to/ides/looker_mcp.md](docs/en/documentation/connect-to/ides/looker_mcp.md)
- [docs/en/documentation/connect-to/ides/mssql_mcp.md](docs/en/documentation/connect-to/ides/mssql_mcp.md)
- [docs/en/documentation/connect-to/ides/mysql_mcp.md](docs/en/documentation/connect-to/ides/mysql_mcp.md)
- [docs/en/documentation/connect-to/ides/neo4j_mcp.md](docs/en/documentation/connect-to/ides/neo4j_mcp.md)
- [docs/en/documentation/connect-to/ides/oracle_mcp.md](docs/en/documentation/connect-to/ides/oracle_mcp.md)
- [docs/en/documentation/connect-to/ides/postgres_mcp.md](docs/en/documentation/connect-to/ides/postgres_mcp.md)
- [docs/en/documentation/connect-to/ides/sqlite_mcp.md](docs/en/documentation/connect-to/ides/sqlite_mcp.md)
- [docs/en/documentation/getting-started/mcp_quickstart/_index.md](docs/en/documentation/getting-started/mcp_quickstart/_index.md)
- [docs/en/documentation/getting-started/quickstart/shared/configure_toolbox.md](docs/en/documentation/getting-started/quickstart/shared/configure_toolbox.md)
- [docs/en/documentation/introduction/_index.md](docs/en/documentation/introduction/_index.md)
- [docs/en/integrations/bigtable/prebuilt-configs/_index.md](docs/en/integrations/bigtable/prebuilt-configs/_index.md)
- [docs/en/integrations/bigtable/prebuilt-configs/bigtable.md](docs/en/integrations/bigtable/prebuilt-configs/bigtable.md)
- [gemini-extension.json](gemini-extension.json)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/prebuiltconfigs/prebuiltconfigs_test.go](internal/prebuiltconfigs/prebuiltconfigs_test.go)
- [internal/prebuiltconfigs/tools/bigtable.yaml](internal/prebuiltconfigs/tools/bigtable.yaml)
- [internal/server/config.go](internal/server/config.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/telemetry/telemetry.go](internal/telemetry/telemetry.go)
- [server.json](server.json)
- [tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go](tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go)

</details>



The **MCP Toolbox for Databases** is an open-source Model Context Protocol (MCP) server designed to bridge the gap between AI agents and enterprise data stores. It allows large language models (LLMs) to interact with databases through structured, secure, and observable tools.

The project serves a dual purpose:
1. **Build-Time Connectivity:** Instantly connect MCP-compatible IDEs (like Claude Desktop, Gemini CLI, or Cursor) and command-line interfaces (CLIs) to enterprise databases using [Prebuilt Configurations](#5) [[README.md:28-29]]().
2. **Run-Time Framework:** A robust Go-based framework for developers to build specialized, production-ready AI tools for custom agents using [Client SDKs & Integrations](#8) [[README.md:30-31]]().

---

## Key Concepts

The MCP Toolbox operates on a "flat-format" configuration schema where various entities are defined as `kind` objects in a `tools.yaml` file [[internal/server/config.go:167-206]](). These core concepts enable flexible, extensible, and secure integration with multiple data backends and AI tooling.

| Concept          | Code Entity                 | Description                                                                                              |
|------------------|-----------------------------|----------------------------------------------------------------------------------------------------------|
| **Source**       | `Source`                    | Connector interface to physical data backends (e.g., PostgreSQL, BigQuery, Cloud Storage) [[internal/server/config.go:160]](). |
| **Tool**         | `Tool`                      | Executable actions (e.g., `execute_sql`, `list_tables`) that operate on a connected Source [[internal/server/config.go:163]](). |
| **Group/Toolset**| `Group`                     | Logical grouping of tools and prompts, replacing the legacy `toolset` kind for coherent management [[internal/server/config.go:61-63]](), [[CHANGELOG.md:8]](). |
| **AuthService**  | `AuthService`               | Authentication providers securing tool invocations (Google OIDC, Generic JWT, etc.) [[internal/server/config.go:28]](). |
| **Prompt**       | `Prompt`                    | Templates for prompting LLMs with predefined instructions or query patterns [[internal/server/config.go:34]](). |
| **EmbeddingModel**| `EmbeddingModel`            | Models used for semantic vectorization of parameters to support search and embedding-assisted invocations [[internal/server/config.go:31]](). |

These primitives are loaded dynamically on server start or via hot-reload into a centralized manager facilitating invocation and lifecycle management [[cmd/root.go:136-152]]().

**Sources:** [[internal/server/config.go:160-206]](), [[README.md:28-31]](), [[CHANGELOG.md:8-10]]()

---

## High-Level Architecture

The following diagrams illustrate how MCP Toolbox bridges the natural language space to code entities and ultimately to enterprise data systems.

### Toolbox System Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LLM_Client["LLM Client (e.g., Gemini CLI, Claude Desktop)"]
    end

    subgraph "CodeEntitySpace"
        Server["server.Server"]
        PrimitiveMgr["primitives.PrimitiveManager"]
        Source["sources.Source"]
        Tool["tools.Tool"]
        AuthService["auth.AuthService"]
        EmbeddingModel["embeddingmodels.EmbeddingModel"]
        Prompt["prompts.Prompt"]
        Resource["resources.Resource"]
        Group["group.Group"]
    end

    subgraph "DataSpace"
        ExternalDB["External Databases (Postgres, BigQuery, etc.)"]
    end

    %% Interactions
    LLM_Client -- "MCP JSON-RPC (Stdio/SSE)" --> Server
    Server -- "Manages lifecycle" --> PrimitiveMgr
    PrimitiveMgr -- "Registry Lookup" --> Tool
    Tool -- "Uses" --> Source
    Tool -- "Authorization via" --> AuthService
    Tool -- "Embeddings via" --> EmbeddingModel
    Tool -- "Prompts & Templates" --> Prompt
    Tool -- "Static assets" --> Resource
    PrimitiveMgr -- "Group management" --> Group
    Source -- "Queries" --> ExternalDB
```

This layered design enables transparent mapping from AI-driven commands through tools and prompts to the underlying datasources.

**Sources:** [[internal/server/config.go:40-106]](), [[README.md:24-26]](), [[cmd/root.go:149-150]]()

---

### Request Flow: Natural Language to Executable Code

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Req["LLM Request: 'Show me the users table'"]
    end

    subgraph "CodeEntitySpace"
        NewCommand["cmd/serve.NewCommand()"]
        InitializeConfigs["server.InitializeConfigs()"]
        ToolInvoke["tools.Tool.Invoke()"]
        DBDriver["SQL Driver (e.g., pgx, mysqldriver)"]
    end

    Req --> NewCommand
    NewCommand -- "Load and parse config" --> InitializeConfigs
    InitializeConfigs -- "Resolve tool & group" --> ToolInvoke
    ToolInvoke -- "Execute against database" --> DBDriver
```

The command is parsed into structured invocations against appropriate tools which interact with the selected data source drivers.

**Sources:** [[cmd/root.go:185]](), [[internal/server/server.go:109-130]](), [[cmd/internal/serve/serve.go]]()

---

## Core Features

- **Dynamic Reloading:** The server automatically watches for configuration file changes and hot-reloads Sources, Tools, Authentication services, Prompts, Resources, EmbeddingModels, and Groups without restarts — unless disabled via the `--disable-reload` flag [[cmd/root.go:121]](), [[cmd/root.go:136-152]]().
- **Multi-Transport Support:** Supports various MCP communication modes including Stdio (for local CLI/IDE), HTTP/SSE, and JSON-RPC [[internal/server/config.go:80-81]]().
- **Authentication & Authorization:** Integrates Google OIDC and Generic JWT via pluggable `AuthService` implementations securing tool invocations [[internal/server/config.go:28-30]]().
- **Observability:** Includes integrated OpenTelemetry instrumentation with support for Google Cloud Operations and OTLP exporters for tracing and metrics [[internal/server/server.go:49-53]]().
- **Prebuilt Configurations:** Extensive prebuilt toolsets for over 30+ databases, cloud services, and analytics platforms minimize bootstrapping time [[internal/prebuiltconfigs/prebuiltconfigs_test.go:24-63]]().
- **Error Categorization:** Distinguishes programmatically recoverable `AgentError` (e.g., user input resolution) from infrastructure errors `ClientServerError` [[DEVELOPER.md:144-155]]().
- **Draft MCP Spec Support:** Optional opt-in support for draft MCP specifications like version v20260728 enhances future-proofing [[internal/server/server.go:72-73]](), [[CHANGELOG.md:16]]().

**Sources:** [[cmd/root.go:121]](), [[cmd/root.go:136-152]](), [[internal/server/config.go:70-81]](), [[CHANGELOG.md:16]](), [[internal/prebuiltconfigs/prebuiltconfigs_test.go:24-63]]()

---

## Project Structure & Navigation

| Topic                               | Description                                                                                       | Link                          |
|-----------------------------------|-------------------------------------------------------------------------------------------------|-------------------------------|
| **Getting Started & Quickstarts**  | Installation via `npm @toolbox-sdk/server`, `uvx toolbox-server`, or container; initial setup and tool execution samples for Python/JS/Go. | [Getting Started & Quickstarts](#1.1)  |
| **Core Concepts & Configuration** | Detailed reference for `tools.yaml` schema types (source, tool, group, prompt, authService, resource), environment variables, config reload, and migration tooling. | [Core Concepts & Configuration Reference](#1.2)  |
| **Server Architecture**            | Server initialization lifecycle, primitive manager, MCP version protocol support, HTTP endpoint routing, logging, and observability. | [Server Architecture](#2)  |
| **Sources — Data Connectors**       | Overview of the Source abstraction and supported backends like AlloyDB, Spanner, BigQuery, Postgres, NoSQL, and specialized sources. | [Sources — Data Connectors](#3)  |
| **Tools — Executable Actions**       | Overview of the Tool abstraction with deep dives into SQL, NoSQL, BigQuery, Cloud Service tools, and Looker integration tools. | [Tools — Executable Actions](#4)  |
| **Prebuilt Configurations**         | Using the `--prebuilt` flag to run prebuilt tools instantly; embedded YAML prebuilt config sets for popular databases. | [Prebuilt Configurations](#5)  |
| **Prompts, Resources & Embeddings** | Handling of dynamic prompts, MCP resources/resource templates, and embedding models (e.g., Gemini embeddings). | [Prompts, Resources & Embedding Models](#6)  |
| **CLI Reference**                  | Full command line interface reference covering server run, invoke, migrate, and skill generation commands. | [CLI Reference](#7)  |
| **Client SDKs & Integrations**      | SDKs ecosystem overview in Python, JavaScript, Go, and IDE integrations for working with MCP Toolbox programmatically. | [Client SDKs & Integrations](#8)  |
| **Testing Infrastructure**          | Multi-tier testing strategy including unit, integration, and conformance tests, organized by database-specific suites. | [Testing Infrastructure](#9)  |
| **CI/CD & Release Pipeline**        | GitHub Actions and Cloud Build pipeline automation, including release management and documentation deployment. | [CI/CD & Release Pipeline](#10)  |
| **Developer Guide & Contributing**  | Guidelines on contributing, adding new tools/sources, evaluation harness, and development conventions. | [Developer Guide & Contributing](#11)  |
| **Glossary**                      | Definitions of MCP Toolbox-specific terms and concepts with code references. | [Glossary](#12)  |

---

For detailed topics on installation, configuration, server internals, source connectors, tools, prompts, embeddings, CLI usage, SDKs, tests, CI/CD, contributing, and glossary, please navigate to the respective child pages listed above.

---

*This overview page serves as a starting point to understand the MCP Toolbox's primary components, architecture, and foundational design principles.*

---

**Sources:**  
- [README.md:21-31]()  
- [cmd/root.go:62-152]()  
- [internal/server/config.go:41-119]()  
- [internal/server/server.go:56-193]()  
- [internal/prebuiltconfigs/prebuiltconfigs_test.go:24-63]()  
- [CHANGELOG.md:8-16]()

---

