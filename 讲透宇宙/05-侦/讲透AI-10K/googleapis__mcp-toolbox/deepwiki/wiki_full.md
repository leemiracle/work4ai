# Page: MCP Toolbox for Databases — Overview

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

# Page: Getting Started & Quickstarts

# Getting Started & Quickstarts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/documentation/configuration/pre-post-processing/go/adk/go.mod](docs/en/documentation/configuration/pre-post-processing/go/adk/go.mod)
- [docs/en/documentation/configuration/pre-post-processing/go/adk/go.sum](docs/en/documentation/configuration/pre-post-processing/go/adk/go.sum)
- [docs/en/documentation/configuration/pre-post-processing/js/adk/package-lock.json](docs/en/documentation/configuration/pre-post-processing/js/adk/package-lock.json)
- [docs/en/documentation/configuration/pre-post-processing/js/adk/package.json](docs/en/documentation/configuration/pre-post-processing/js/adk/package.json)
- [docs/en/documentation/configuration/pre-post-processing/js/langchain/package-lock.json](docs/en/documentation/configuration/pre-post-processing/js/langchain/package-lock.json)
- [docs/en/documentation/configuration/pre-post-processing/js/langchain/package.json](docs/en/documentation/configuration/pre-post-processing/js/langchain/package.json)
- [docs/en/documentation/configuration/pre-post-processing/python/adk/requirements.txt](docs/en/documentation/configuration/pre-post-processing/python/adk/requirements.txt)
- [docs/en/documentation/configuration/pre-post-processing/python/langchain/requirements.txt](docs/en/documentation/configuration/pre-post-processing/python/langchain/requirements.txt)
- [docs/en/documentation/getting-started/colab_quickstart.ipynb](docs/en/documentation/getting-started/colab_quickstart.ipynb)
- [docs/en/documentation/getting-started/quickstart/go/adkgo/go.mod](docs/en/documentation/getting-started/quickstart/go/adkgo/go.mod)
- [docs/en/documentation/getting-started/quickstart/go/adkgo/go.sum](docs/en/documentation/getting-started/quickstart/go/adkgo/go.sum)
- [docs/en/documentation/getting-started/quickstart/go/genAI/go.mod](docs/en/documentation/getting-started/quickstart/go/genAI/go.mod)
- [docs/en/documentation/getting-started/quickstart/go/genAI/go.sum](docs/en/documentation/getting-started/quickstart/go/genAI/go.sum)
- [docs/en/documentation/getting-started/quickstart/go/langchain/go.mod](docs/en/documentation/getting-started/quickstart/go/langchain/go.mod)
- [docs/en/documentation/getting-started/quickstart/go/langchain/go.sum](docs/en/documentation/getting-started/quickstart/go/langchain/go.sum)
- [docs/en/documentation/getting-started/quickstart/go/openAI/go.mod](docs/en/documentation/getting-started/quickstart/go/openAI/go.mod)
- [docs/en/documentation/getting-started/quickstart/go/openAI/go.sum](docs/en/documentation/getting-started/quickstart/go/openAI/go.sum)
- [docs/en/documentation/getting-started/quickstart/js/adk/package-lock.json](docs/en/documentation/getting-started/quickstart/js/adk/package-lock.json)
- [docs/en/documentation/getting-started/quickstart/js/adk/package.json](docs/en/documentation/getting-started/quickstart/js/adk/package.json)
- [docs/en/documentation/getting-started/quickstart/js/genAI/package-lock.json](docs/en/documentation/getting-started/quickstart/js/genAI/package-lock.json)
- [docs/en/documentation/getting-started/quickstart/js/genAI/package.json](docs/en/documentation/getting-started/quickstart/js/genAI/package.json)
- [docs/en/documentation/getting-started/quickstart/js/genkit/package-lock.json](docs/en/documentation/getting-started/quickstart/js/genkit/package-lock.json)
- [docs/en/documentation/getting-started/quickstart/js/langchain/package-lock.json](docs/en/documentation/getting-started/quickstart/js/langchain/package-lock.json)
- [docs/en/documentation/getting-started/quickstart/js/langchain/package.json](docs/en/documentation/getting-started/quickstart/js/langchain/package.json)
- [docs/en/documentation/getting-started/quickstart/python/adk/requirements.txt](docs/en/documentation/getting-started/quickstart/python/adk/requirements.txt)
- [docs/en/documentation/getting-started/quickstart/python/core/quickstart.py](docs/en/documentation/getting-started/quickstart/python/core/quickstart.py)
- [docs/en/documentation/getting-started/quickstart/python/core/requirements.txt](docs/en/documentation/getting-started/quickstart/python/core/requirements.txt)
- [docs/en/documentation/getting-started/quickstart/python/langchain/quickstart.py](docs/en/documentation/getting-started/quickstart/python/langchain/quickstart.py)
- [docs/en/documentation/getting-started/quickstart/python/langchain/requirements.txt](docs/en/documentation/getting-started/quickstart/python/langchain/requirements.txt)
- [docs/en/documentation/getting-started/quickstart/python/llamaindex/quickstart.py](docs/en/documentation/getting-started/quickstart/python/llamaindex/quickstart.py)
- [docs/en/documentation/getting-started/quickstart/python/llamaindex/requirements.txt](docs/en/documentation/getting-started/quickstart/python/llamaindex/requirements.txt)

</details>



The MCP Toolbox for Databases is an open-source Model Context Protocol (MCP) server designed to connect AI agents and IDEs to enterprise databases. It functions both as a ready-to-use server with prebuilt tools for instant data exploration ("Build-Time") and as a robust framework for building specialized, secure production tools ("Run-Time") [docs/en/documentation/introduction/_index.md:9-13]().

---

## Installation

The MCP Toolbox can be installed or executed using several methods depending on your preference and environment:

### Using npx or npm (Node.js)

For quick testing or integration with MCP-compatible IDEs such as Claude Desktop or Gemini CLI, use `npx` to run the server without manual installation. This fetches and runs the `@toolbox-sdk/server` package directly.

```bash
npx -y @toolbox-sdk/server --prebuilt=postgres --stdio
```

This command launches the Toolbox server with a prebuilt PostgreSQL toolset using standard input/output (stdio) transport, the default suitable for local usage with MCP clients [docs/en/documentation/introduction/_index.md:63-69]().

### Using uvx (Python/uv)

If using the `uv` package manager which supports Python and related environments, run:

```bash
uvx toolbox-server --prebuilt=postgres --stdio
```

This runs a similar prebuilt server compatible with stdio transport [docs/en/documentation/introduction/_index.md:174-174]().

### Binary Installation

Precompiled native binaries are provided for multiple platforms and can be obtained from the official release storage. The version is maintained by automated release-please pipelines.

For example, on Linux AMD64:

```bash
export VERSION=1.8.0
curl -L -o toolbox https://storage.googleapis.com/mcp-toolbox-for-databases/v$VERSION/linux/amd64/toolbox
chmod +x toolbox
./toolbox --prebuilt=postgres --stdio
```

For macOS (Apple Silicon or Intel), adjust the URL to `darwin/arm64` or `darwin/amd64`. On Windows, download the corresponding `toolbox.exe` [docs/en/documentation/introduction/_index.md:104-172]().

---

## Quickstart: Prebuilt Tools

Prebuilt configurations allow immediate connection to standard databases like Postgres, BigQuery, MySQL, or Looker without writing a custom `tools.yaml`.

### Steps:

1. **Configure the MCP Client**

   Add the Toolbox server entry to your MCP client config JSON (such as `mcp.json` or a compatible IDE config):

   ```json
   {
     "toolsets": ["http://localhost:5000/my-toolset"],
     "auth": {...}
   }
   ```

   Replace the URL with your server address and port [docs/en/documentation/introduction/_index.md:58-73]().

2. **Set Required Environment Variables**

   Prebuilt tools depend on environment variables for database access, for example:

   - Postgres: `POSTGRES_HOST`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DATABASE`
   - SQL Server: `MSSQL_HOST`, `MSSQL_USER`, `MSSQL_PASSWORD`, `MSSQL_DATABASE`
   - Looker: `LOOKER_BASE_URL`, `LOOKER_CLIENT_ID`, `LOOKER_CLIENT_SECRET`

   Set these accordingly in your shell or host environment [docs/en/documentation/connect-to/ides/postgres_mcp.md:109-115](), [docs/en/documentation/connect-to/ides/mssql_mcp.md:98-104](), [docs/en/documentation/connect-to/ides/looker_mcp.md:79-83]().

3. **Run the Server**

   Launch the Toolbox with the prebuilt config flag:

   ```bash
   ./toolbox --prebuilt=postgres --stdio
   ```

   This exposes standard tools like `list_tables` and `execute_sql` immediately [docs/en/documentation/introduction/_index.md:77-78]().

---

## Quickstart: Custom Tools with `tools.yaml`

For customized and secure toolsets, define your tools and sources in a `tools.yaml` file.

### Sample `tools.yaml`

```yaml
kind: source
name: my-pg-source
type: postgres
host: 127.0.0.1
port: 5432
database: toolbox_db
user: toolbox_user
password: ${POSTGRES_PASSWORD}
---
kind: tool
name: search-hotels-by-name
type: postgres-sql
source: my-pg-source
description: Search for hotels based on name.
parameters:
  - name: name
    type: string
    description: The name of the hotel.
statement: SELECT * FROM hotels WHERE name ILIKE '%' || $1 || '%';
```

This example declares a PostgreSQL source connection and a simple SQL tool for hotel name search [docs/en/documentation/getting-started/quickstart/shared/configure_toolbox.md:75-94]().

### Running with Custom Config

Start the server with:

```bash
./toolbox --config tools.yaml
```

This loads and initializes your declared sources and tools [docs/en/documentation/getting-started/quickstart/shared/configure_toolbox.md:163-167]().

---

## Connecting an LLM Client

The Toolbox supports two main MCP transport modes for client-server communication:

| Transport Mode | Description | Enable Flag                      |
|----------------|-------------|--------------------------------|
| **Stdio**      | Uses standard input/output pipes. Best for local IDEs (Claude Desktop, Cursor, VS Code). | `--stdio`                       |
| **SSE**        | Server-Sent Events over HTTP transport for remote or web-based clients. | `--port <port>` (served HTTP endpoint) |

You can select either depending on your client environment. Stdio is default and suited for local IDE integration [docs/en/documentation/connect-to/ides/looker_mcp.md:163-163]().

---

## Request Flow: Natural Language to Code Entity

This diagram illustrates the flow from a user's natural language request to database query execution inside the MCP Toolbox server:

```mermaid
graph TD
    User["User Request: 'Find hotels in Basel'"]
    Client["MCP Client (e.g., Claude Desktop, Gemini CLI)"]
    Main["main.go (Server Entry)"]
    Router["Router (mcp/router.go)"]
    Tool["Tool Instance: 'search-hotels-by-name'"]
    Source["Source Instance: PostgresSource 'my-pg-source'"]
    DB["PostgreSQL Database Connection (sql.DB)"]

    User --> Client
    Client -- "JSON-RPC: tools/call" --> Main
    Main --> Router
    Router --> Tool
    Tool --> Source
    Source -- "sql.DB.QueryContext()" --> DB
```

Here, an LLM client sends a standardized JSON-RPC call which the MCP Toolbox server routes to the appropriate `Tool` implementation connected to its `Source` database [docs/en/documentation/getting-started/quickstart/shared/configure_toolbox.md:85-94]().

---

## SDK Quickstarts: Programmatic Client Integration

The MCP Toolbox ecosystem provides client SDKs in JavaScript, Python, and Go, enabling integration with AI applications.

### JavaScript (LangChain, GenAI)

- Install:

  ```bash
  npm install @toolbox-sdk/core langchain
  # For Google GenAI support
  npm install @google/genai
  ```

- Sample usage:

  ```javascript
  import { ToolboxClient } from "@toolbox-sdk/core";

  async function run() {
    const client = new ToolboxClient("http://127.0.0.1:5000");
    const tools = await client.loadToolset("my-toolset");
    // Use loaded tools for invocation
  }
  run();
  ```

This sample initiates a connection to a local Toolbox MCP server [docs/en/documentation/getting-started/quickstart/js/langchain/package.json:11-17](), [docs/en/documentation/getting-started/quickstart/js/genAI/package.json:11-14]().

### Python (LangChain, LlamaIndex, ADK)

- Install using `requirements.txt` per framework:

  - LangChain: `langchain-google-genai`
  - LlamaIndex: `llama-index-core`
  - ADK: via Node.js packages or Python bindings

- Example quickstart scripts are available in the Python quickstart directories [docs/en/documentation/getting-started/quickstart/python/langchain/requirements.txt:1-4](), [docs/en/documentation/getting-started/quickstart/python/llamaindex/requirements.txt:1-4]().

### Go (ADK)

- Requires Go modules for `google.golang.org/adk` and `github.com/googleapis/mcp-toolbox-sdk-go/tbadk`.
- Sample module declaration:

```go
module adkgo-quickstart

go 1.25

require (
	github.com/googleapis/mcp-toolbox-sdk-go/tbadk v0.6.0
	google.golang.org/adk v0.3.0
	google.golang.org/genai v1.45.0
)
```

Use the SDK to define and register Tool implementations programmatically [docs/en/documentation/getting-started/quickstart/go/adkgo/go.mod:1-10]().

---

## Server Initialization Architecture

The following diagram shows how the server loads configuration and initializes internal components for serving MCP requests:

```mermaid
graph TD
    subgraph "Code Entity Space"
        YAML["tools.yaml (Source & Tool configs)"]
        ResMgr["ResourceManager (core/resource_manager.go)"]
        SrcInt["Source Interface (sources/source.go)"]
        ToolInt["Tool Interface (tools/tool.go)"]
    end

    subgraph "Initialization Process"
        Load["LoadConfig()"]
        InitSrc["Source.Connect()"]
        Register["ResourceManager.Register()"]
        Serve["ServeMCP()"]
        Listen["Transport.Listen()"]
    end

    YAML -.-> Load
    Load --> InitSrc
    InitSrc --> Register
    Register -.-> ResMgr
    Serve --> Listen
    ToolInt -.-> Serve
    SrcInt -.-> InitSrc
```

The server loads `tools.yaml`, resolves and connects sources, registers resources, and starts listening on transports for MCP communications [docs/en/documentation/getting-started/quickstart/shared/configure_toolbox.md:75-167]().

---

**Sources:**

- [docs/en/documentation/introduction/_index.md:1-174]()
- [docs/en/documentation/getting-started/quickstart/shared/configure_toolbox.md:1-167]()
- [docs/en/documentation/connect-to/ides/postgres_mcp.md:103-119]()
- [docs/en/documentation/connect-to/ides/mssql_mcp.md:92-108]()
- [docs/en/documentation/connect-to/ides/looker_mcp.md:73-173]()
- [docs/en/documentation/getting-started/quickstart/js/langchain/package.json:1-18]()
- [docs/en/documentation/getting-started/quickstart/js/genAI/package.json:1-14]()
- [docs/en/documentation/getting-started/quickstart/python/langchain/requirements.txt:1-4]()
- [docs/en/documentation/getting-started/quickstart/go/adkgo/go.mod:1-10]()

---

# Page: Core Concepts & Configuration Reference

# Core Concepts & Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/integration.cloudbuild.yaml](.ci/integration.cloudbuild.yaml)
- [.ci/test_with_coverage.sh](.ci/test_with_coverage.sh)
- [.golangci.yaml](.golangci.yaml)
- [cmd/internal/config.go](cmd/internal/config.go)
- [cmd/internal/flags.go](cmd/internal/flags.go)
- [cmd/internal/migrate/command.go](cmd/internal/migrate/command.go)
- [cmd/internal/migrate/command_test.go](cmd/internal/migrate/command_test.go)
- [cmd/root.go](cmd/root.go)
- [cmd/root_test.go](cmd/root_test.go)
- [docs/en/documentation/configuration/tools/_index.md](docs/en/documentation/configuration/tools/_index.md)
- [docs/en/documentation/configuration/tools/url_parameter_binding.md](docs/en/documentation/configuration/tools/url_parameter_binding.md)
- [docs/en/documentation/connect-to/mcp-client/_index.md](docs/en/documentation/connect-to/mcp-client/_index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/_index.md](docs/en/documentation/connect-to/toolbox-sdks/_index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/go-sdk/_index.md](docs/en/documentation/connect-to/toolbox-sdks/go-sdk/_index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/go-sdk/tbgenkit/_index.md](docs/en/documentation/connect-to/toolbox-sdks/go-sdk/tbgenkit/_index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/javascript-sdk/_index.md](docs/en/documentation/connect-to/toolbox-sdks/javascript-sdk/_index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/_index.md](docs/en/documentation/connect-to/toolbox-sdks/python-sdk/_index.md)
- [docs/en/integrations/bigtable/prebuilt-configs/_index.md](docs/en/integrations/bigtable/prebuilt-configs/_index.md)
- [docs/en/integrations/bigtable/prebuilt-configs/bigtable.md](docs/en/integrations/bigtable/prebuilt-configs/bigtable.md)
- [docs/en/reference/sdk-api-reference.md](docs/en/reference/sdk-api-reference.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/prebuiltconfigs/prebuiltconfigs_test.go](internal/prebuiltconfigs/prebuiltconfigs_test.go)
- [internal/prebuiltconfigs/tools/bigtable.yaml](internal/prebuiltconfigs/tools/bigtable.yaml)
- [internal/server/config.go](internal/server/config.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/telemetry/telemetry.go](internal/telemetry/telemetry.go)
- [internal/util/parameters/parameters.go](internal/util/parameters/parameters.go)
- [internal/util/parameters/parameters_test.go](internal/util/parameters/parameters_test.go)
- [tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go](tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go)

</details>



The MCP Toolbox configuration is specified via a flat-format YAML schema in `tools.yaml` that declaratively defines all server primitives: sources, tools, groups, auth services, prompts, resources, and resource templates. This config controls how data sources are connected, security/authentication is performed, prompts are served, and actions (tools) are exposed to Model Context Protocol (MCP) clients.

This page details the configuration schema kinds, environment variable substitution system, dynamic configuration reloading, the parsing logic using `UnmarshalPrimitiveConfig`, and the `migrate` command for upgrading legacy configs.

---

## Flat-Format Configuration Schema

Starting with version 1.0.0, MCP Toolbox adopts a **flat** YAML configuration structure where every primitive is a top-level document marked by a `kind` key. Multiple primitives are separated by the standard YAML document separator (`---`) [[internal/server/config.go:173-175]]().

### Supported Kinds

| Kind | Description | Go Interface / Type |
|-------|------------|--------------------|
| `source` | Defines a connector to data sources (databases, cloud services etc.) | `sources.SourceConfig` |
| `tool` | Defines executable actions — operations on sources like SQL queries or API calls | `tools.Tool` |
| `group` (formerly `toolset`) | Logical collections of tools and prompts to organize capabilities | `group.Group` |
| `authService` | Authentication providers and mechanisms (e.g. Google OIDC, JWT) | `auth.AuthService` |
| `prompt` | Custom prompts served by the MCP `prompts/get` endpoints | `prompts.Prompt` |
| `resource` | Static/dynamic resources exposed to MCP clients | `resources.Resource` |
| `resourceTemplate` | Templates generating resources dynamically | `resources.ResourceTemplate` |
| `embeddingModel` | Semantic models (e.g. Gemini) used to embed parameters for LLM contexts | `embeddingmodels.EmbeddingModel` |

Every top-level YAML document must specify a `kind` field and a unique name. The server’s unmarshalling logic dispatches each config block to the respective package’s constructor based on `kind` [[internal/server/config.go:160-180]]().

### Unmarshaling and Parsing

- Parsing uses `github.com/goccy/go-yaml` for fast, strict decoding with AST node context [[internal/server/config.go:24-27]]().
- The key function `UnmarshalPrimitiveConfig` parses the full YAML file iteratively, splitting by `---` document separators.
- Each document is first examined for its `kind` field, then routed to the appropriate constructor to create a typed config object.
- Collected maps of sources, tools, auth services, prompts, resources, resource templates, groups, and embedding models are returned for server initialization [[internal/server/config.go:167-218]]().

#### Data Flow Diagram: Configuration Parsing and Initialization

```mermaid
graph TD
    A["tools.yaml File"] --> B["parser.ParseBytes"]
    B --> C["yaml.Decoder.DecodeFromNodeContext"]
    C --> D{"kind?"}
    D -- "source" --> E["sources.Register / NewSourceConfig"]
    D -- "tool" --> F["tools.Register / NewToolConfig"]
    D -- "authService" --> G["auth.Register / NewAuthConfig"]
    D -- "prompt" --> H["prompts.Register / NewPromptConfig"]
    D -- "resource" --> I["resources.Register / NewResourceConfig"]
    D -- "resourceTemplate" --> J["resources.Register / NewResourceTemplateConfig"]
    D -- "group" --> K["group.Register / NewGroupConfig"]
    D -- "embeddingModel" --> L["embeddingmodels.Register / NewEmbeddingModelConfig"]
    E & F & G & H & I & J & K & L --> M["maps of typed configs"]
    M --> N["server.InitializeConfigs(ctx, config)"]
    N --> O["PrimitiveManager.SetPrimitives(... maps ...)"]
```

**Sources:**  
[[internal/server/config.go:160-180]]()  
[[cmd/root.go:142-150]]()  
[[internal/sources/dataplex/dataplex.go:55-67]]()

---

## Environment Variable Substitution

MCP Toolbox supports environment variable interpolation in the configuration YAML using `${VAR}` or `${VAR:default}` syntax.

### Features & Behavior

- Variables without a default (e.g. `${PROJECT_ID}`) are **required** and must be set in the environment or a startup error is raised.
- Variables with defaults (e.g. `${REGION:us-central1}`) use the default value if the environment variable is unset.
- The parser avoids substitution in YAML comments.
- In offline or code-generation modes (like `skills-generate`), an option `AllowMissingEnvVars` permits unresolved replacements to be left as variable names, so static analysis can succeed without failing due to missing env.
- Substitution is performed by `ConfigParser.parseEnv` which scans and replaces the matches using regex and lexer tokenization for comments [[cmd/internal/config.go:66-170]]().

#### Diagram: Environment Variable Substitution Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        inputYAML["YAML fragment with env ${DB_PASS}"]
        missingEnvError["Missing env variable error"]
    end

    subgraph "Code Entity Space (internal/config.go)"
        configParser["ConfigParser struct"]
        parseEnvFunc["parseEnv(input string)"]
        optionalVars["OptionalEnvVars []string"]
        requiredVars["requiredEnvVars []string"]
    end

    inputYAML --> parseEnvFunc
    parseEnvFunc --> configParser
    parseEnvFunc -- "detect missing var error" --> missingEnvError
    parseEnvFunc -- "records optional vars" --> optionalVars
    parseEnvFunc -- "records required vars" --> requiredVars
```

**Sources:**  
[[cmd/internal/config.go:66-170]]()  
[[cmd/internal/config_test.go:40-163]]()

---

## Dynamic Configuration Reloading

MCP Toolbox supports live-reloading of the configuration to update resources without restarting, controlled by `--disable-reload` flag and file watchers.

### Implementation Details

- File system changes to config files are detected using `fsnotify`.
- On change, `handleDynamicReload` is called which attempts to parse and validate the new config using `validateReloadEdits`.
- `validateReloadEdits` loads and initializes all configs from the updated file — sources, auth services, embedding models, tools, prompts, resources, resource templates, and groups — in a sandbox context.
- If all initialize correctly, the server’s `PrimitiveManager.SetPrimitives` is called to atomically swap active resource maps to the new versions.
- Optionally, the `--poll-interval` flag can specify a polling frequency for config reloads in environments with unreliable events [[cmd/root.go:136-152]](), [[cmd/root.go:155-181]]().

#### Sequence Diagram: Dynamic Configuration Reloading

```mermaid
sequenceDiagram
    participant FS as "File System"
    participant WF as "fsnotify Watcher"
    participant R as "handleDynamicReload"
    participant V as "validateReloadEdits"
    participant S as "server.InitializeConfigs"
    participant PM as "PrimitiveManager"

    FS->>WF: File changed event
    WF->>R: Notify change
    R->>V: Parse + Validate new config
    V->>S: Initialize all resource maps
    S-->>V: Maps of initialized sources, tools, etc.
    V-->>R: Return validated maps
    R->>PM: SetPrimitives(new maps)
    Note over PM: Atomically switch active resources
```

**Sources:**  
[[cmd/root.go:136-152]]()  
[[cmd/root.go:155-181]]()  
[[internal/server/config.go:98-99]]()

---

## The `migrate` Command

The `migrate` subcommand provides automated conversion of legacy nested YAML configurations to the current v1.0.0 flat format.

### Legacy to Flat Conversion:

- Legacy format nested tools inside source objects. The migration extracts tools as separate top-level `kind: tool` entries.
- Legacy `toolset` kinds are converted to `group` kind for consistency.
- Tool names are converted to LLM-friendly underscored identifiers, but the internal `type` field retains original hyphenated style.
- This is implemented in `cmd/internal/migrate/command.go` where `ConvertConfig` performs the transformation, then `UnmarshalPrimitiveConfig` parses the updated flat config [[cmd/root.go:131]](), [[cmd/internal/config.go:181-201]]().

#### Diagram: Migration Command Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        legacyYAML["Legacy Nested YAML"]
        flatYAML["Flat v1.0.0 YAML"]
    end

    subgraph "Code Entity Space (cmd/internal/migrate)"
        migrateCmd["migrate.NewCommand(opts)"]
        convertConfigFunc["ConvertConfig(raw []byte)"]
        unmarshalFunc["UnmarshalPrimitiveConfig(raw []byte)"]
    end

    legacyYAML --> convertConfigFunc
    convertConfigFunc --> unmarshalFunc
    unmarshalFunc --> flatYAML
    migrateCmd -- "triggers conversion" --> convertConfigFunc
```

**Sources:**  
[[cmd/root.go:131]]()  
[[cmd/internal/config.go:181-201]]()

---

## Configuration Reference Table

Below is a summary reference table for the `ServerConfig` struct defining global server behaviors and options [[internal/server/config.go:40-106]](), [[cmd/root.go:117-124]]().

| Flag / Field                    | Description                                                                                 | Default           |
|-------------------------------|---------------------------------------------------------------------------------------------|-------------------|
| `--address`                   | Network interface address to bind the server                                                | `"127.0.0.1"`     |
| `--port`                      | TCP port to listen on                                                                       | `5000`            |
| `--disable-reload`            | Disables live config file reload and watcher                                               | `false`           |
| `--poll-interval`             | Poll interval (seconds) for config reload if file events are unavailable                   | `0` = disabled    |
| `--stdio`                    | Enables MCP server mode over standard input/output (stdio) transport                       | `false`           |
| `--ui`                       | Enables embedded Toolbox Web UI served at `/ui`                                           | `false`           |
| `--log-level`                | Minimum log verbosity (debug, info, warn, error)                                           | `info`            |
| `--http-max-request-bytes`   | Maximum MCP HTTP request body size in bytes                                               | `0` (system default) |
| `--telemetry-gcp`            | Enable GCP OpenTelemetry exporter                                                          | `false`           |
| `--telemetry-otlp`           | OTLP (OpenTelemetry Protocol) collector URL                                               | empty string       |
| `--toolbox-url`              | Public URL for the Toolbox server (used in MCP PRM generation)                            | unset             |
| `--mcp-prm-file`             | Path to manual Protected Resource Metadata (PRM) JSON file, overrides auto-generation     | unset             |
| `--allowed-origins`          | List of CORS origins allowed                                                              | `["*"]`           |
| `--allowed-hosts`            | List of allowed hosts (HTTP Host header check)                                           | `["*"]`           |
| `--enable-draft-specs`       | Enables experimental MCP protocol drafts                                                  | `false`           |
| `--disable-ext`              | List of disabled MCP extension URIs                                                      | empty list         |

---

This page reflects the core configuration implementation and concepts.  
For detailed references on each primitive kind (source, tool, prompt, etc.) and examples, please consult the respective wiki child pages.

---

**Sources:**  
- [internal/server/config.go:40-106]()  
- [internal/server/config.go:160-218]()  
- [cmd/root.go:117-152]()  
- [cmd/internal/config.go:66-170, 172-201]()  
- [cmd/root.go:131-152]()

---

# Page: Server Architecture

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/integration.cloudbuild.yaml](.ci/integration.cloudbuild.yaml)
- [.ci/test_with_coverage.sh](.ci/test_with_coverage.sh)
- [.golangci.yaml](.golangci.yaml)
- [cmd/internal/flags.go](cmd/internal/flags.go)
- [cmd/root.go](cmd/root.go)
- [cmd/root_test.go](cmd/root_test.go)
- [docs/en/integrations/bigtable/prebuilt-configs/_index.md](docs/en/integrations/bigtable/prebuilt-configs/_index.md)
- [docs/en/integrations/bigtable/prebuilt-configs/bigtable.md](docs/en/integrations/bigtable/prebuilt-configs/bigtable.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/log/handler.go](internal/log/handler.go)
- [internal/log/log.go](internal/log/log.go)
- [internal/log/log_test.go](internal/log/log_test.go)
- [internal/log/logger.go](internal/log/logger.go)
- [internal/prebuiltconfigs/prebuiltconfigs_test.go](internal/prebuiltconfigs/prebuiltconfigs_test.go)
- [internal/prebuiltconfigs/tools/bigtable.yaml](internal/prebuiltconfigs/tools/bigtable.yaml)
- [internal/server/api.go](internal/server/api.go)
- [internal/server/api_test.go](internal/server/api_test.go)
- [internal/server/common_test.go](internal/server/common_test.go)
- [internal/server/config.go](internal/server/config.go)
- [internal/server/mcp.go](internal/server/mcp.go)
- [internal/server/mcp/v20241105/method.go](internal/server/mcp/v20241105/method.go)
- [internal/server/mcp/v20250326/method.go](internal/server/mcp/v20250326/method.go)
- [internal/server/mcp/v20250618/method.go](internal/server/mcp/v20250618/method.go)
- [internal/server/mcp/v20251125/method.go](internal/server/mcp/v20251125/method.go)
- [internal/server/mcp_test.go](internal/server/mcp_test.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/telemetry/telemetry.go](internal/telemetry/telemetry.go)
- [internal/tools/tools.go](internal/tools/tools.go)
- [internal/tools/tools_test.go](internal/tools/tools_test.go)
- [internal/util/util.go](internal/util/util.go)
- [internal/util/util_test.go](internal/util/util_test.go)
- [tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go](tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go)

</details>



The MCP Toolbox server is a modular, scalable system that enables Language Model (LLM) agents to interact with a wide range of database backends through a standardized protocol: the Model Context Protocol (MCP). It organizes abstractions such as Sources, Tools, AuthServices, EmbeddingModels, and Prompts into a unified runtime, exposing them via multiple transport modes.

---

## System Overview

At the core of the server is the **PrimitiveManager** (previously named ResourceManager), which acts as an internal registry and lifecycle manager for all data sources, tools, embedding models, prompts, auth providers, and groups defined in the configuration.

The server supports two main MCP communication transports:
- **Stdio**: Used for local client integrations that communicate over standard input/output.
- **Server-Sent Events (SSE)**: Used for remote clients communicating over HTTP/HTTPS using long-lived event streams.

Additionally, a legacy REST API endpoint `/api` is exposed for backward compatibility and custom uses. The server is built with the **chi** router for composable HTTP routing and includes structured logging and OpenTelemetry observability.

---

## Code-to-System Mapping

The following diagram maps key natural-language components of the server architecture to their corresponding Go types and packages, facilitating navigation between documentation and source code.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Configuration Loader"]
        B["Primitive Manager"]
        C["Transport Layer"]
        D["Execution Layer (Tools, Prompts)"]
        E["HTTP Router & Middleware"]
        F["Logging & Telemetry"]
    end

    subgraph "Code Entity Space"
        A1["internal/server.ServerConfig"]
        A2["internal/server.InitializeConfigs()"]
        B1["internal/server/primitives.PrimitiveManager"]
        C1["internal/server/mcp.stdioSession"]
        C2["internal/server/mcp.sseManager"]
        D1["internal/tools.Tool.Invoke()"]
        D2["internal/prompts.Prompt.Get()"]
        E1["internal/server.server (implements chi.Router)"]
        E2["internal/server/apiRouter()"]
        F1["internal/log.Logger"]
        F2["internal/telemetry.Instrumentation"]
    end

    A --- A1
    A --- A2
    B --- B1
    C --- C1
    C --- C2
    D --- D1
    D --- D2
    E --- E1
    E --- E2
    F --- F1
    F --- F2
```

Sources: [internal/server/config.go:41-117](), [internal/server/server.go:56-85](), [internal/server/mcp.go:125-202](), [internal/server/primitives/primitives.go:25-110](), [internal/server/api.go:35-52]()


---

## Initialization Lifecycle

The server startup proceeds through a defined sequence to validate all configured components and prepare the server instance:

1. **Flag Parsing & Config Loading**: CLI flags are parsed, including addresses, ports, TLS cert/key, feature toggles, and configuration file paths via `cmd/root.go` [cmd/root.go:115-134](). A `ServerConfig` object is populated accordingly [internal/server/config.go:40-117]().

2. **Instantiate All Primitives**: The static configuration is parsed and primitives are instantiated through the function `InitializeConfigs`. This method initializes:
   - Sources (database connectors)
   - AuthServices (OIDC, Generic JWT providers)
   - EmbeddingModels (e.g., Gemini)
   - Tools (which rely on Sources and EmbeddingModels)
   - Prompts
   - Resources and ResourceTemplates
   - Groups (toolsets)

   `InitializeConfigs` ensures all components are fully validated and connected with the necessary dependencies [internal/server/server.go:75-193]().

3. **PrimitiveManager Setup**: The initialized primitives are loaded into the `PrimitiveManager` instance, which provides centralized retrieval and management at runtime [internal/server/primitives/primitives.go]().

4. **Transport & Router Initialization**: Depending on CLI flags, either:
   - A **stdioSession** is created and attached for JSON-RPC over stdio (local IPC),
   - Or an HTTP server is started exposing the MCP SSE endpoint, REST API, UI, and other HTTP routes [internal/server/mcp.go:125-202](), [internal/server/server.go:280-350]().

5. **Dynamic Reloading**: If enabled, filesystem watcher monitors `tools.yaml` for changes, invoking validation and live-reload updates to the `PrimitiveManager` in-process without server restart [cmd/root.go:136-152]().

### Resource Initialization Flow Diagram

```mermaid
graph LR
    A[ServerConfig with Primitive Configs] -->|InitializeConfigs(ctx, cfg)| B[Sources (sources.Source)]
    A -->|InitializeConfigs(ctx, cfg)| C[AuthServices (auth.AuthService)]
    A -->|InitializeConfigs(ctx, cfg)| D[EmbeddingModels (embeddingmodels.EmbeddingModel)]
    A -->|InitializeConfigs(ctx, cfg)| E[Tools (tools.Tool)]
    A -->|InitializeConfigs(ctx, cfg)| F[Prompts (prompts.Prompt)]
    A -->|InitializeConfigs(ctx, cfg)| G[Resources & ResourceTemplates]
    A -->|InitializeConfigs(ctx, cfg)| H[Groups (group.Group)]

    B --> I[PrimitiveManager]
    C --> I
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I

    I --> J[MCP JSON-RPC Protocol Layer]
    I --> K[REST API /api Endpoints]
```

Sources: [internal/server/server.go:75-193](), [cmd/root.go:136-152]()


---

## PrimitiveManager: Central Runtime Registry

The `PrimitiveManager` is the core runtime registry that stores and manages all active primitive instances under string keys. It allows retrieval of:

- **Sources**: Database connectors like AlloyDB, BigQuery, Postgres etc.
- **Tools**: Configured executable actions that wrap source operations and other logic.
- **AuthServices**: Authentication/Authorization providers.
- **EmbeddingModels**: For semantically embedding tool parameters.
- **Prompts**: Predefined prompt templates for agents.
- **Groups**: Collections of tools and prompts (toolsets).

It exposes setter methods to update all primitives atomically during dynamic reload.

**PrimitiveManager High-Level Interfaces**

| Primitive Type | Go Entity | Description |
|----------------|-----------|-------------|
| Sources        | `sources.Source` | Connectors to databases / data backends |
| Tools          | `tools.Tool` | Executable logic wrappers tied to sources |
| AuthServices   | `auth.AuthService` | Authentication providers (OAuth, JWT) |
| EmbeddingModels| `embeddingmodels.EmbeddingModel` | Embedding models for semantic search |
| Prompts        | `prompts.Prompt` | Prompt templates and instantiation |
| Groups         | `group.Group` | Collections of tools, prompts |

Sources: [internal/server/primitives/primitives.go:20-110](), [internal/server/server.go:102-193]()


---

## Transport Modes

The server supports multiple MCP protocol transport modes to serve different clients and deployment scenarios:

| Transport Mode | Description | Implementation | Details |
|----------------|-------------|----------------|---------|
| **Stdio**      | Local standard I/O JSON-RPC transport used for native integrations such as Claude Desktop plugin | `stdioSession` struct | Reads MCP JSON-RPC requests from stdin and writes responses to stdout. Handles protocol negotiation and tracing context. [internal/server/mcp.go:195-230]() |
| **SSE (Server-Sent Events)** | HTTP(S) long-lived streaming transport using Server-Sent Events for real-time interaction with remote clients | `sseManager` struct managing map of `sseSession` | Manages client SSE connections, with background cleanup. Supports sending events and receiving JSON-RPC messages over HTTP endpoints `/sse` and `/message`. [internal/server/mcp.go:59-123]() |
| **REST API (/api)** | Legacy HTTP JSON endpoints exposing toolbox tools and toolsets. Supports GET /toolset, GET /tool/{name}, POST /tool/{name}/invoke for backward-compatibility or integration with HTTP clients | `apiRouter(s *Server)` builds chi.Router | Organized under `/api` route group, leveraging standard HTTP verbs and JSON encoding. [internal/server/api.go:35-52]() |

Sources: [internal/server/mcp.go:59-230](), [internal/server/api.go:35-52](), [internal/server/server.go:280-350]()

---

## Router Assembly

Toolbox employs the **chi** HTTP router for modular routing assembly with middleware support.

- The main router handles:
  - MCP SSE endpoints `/sse` for client connections
  - `/message` for MCP JSON-RPC messages over HTTP POST
  - Legacy REST API under `/api` (conditional on `EnableAPI` flag)
  - Web UI static files served at `/ui` (if enabled)
  - Static endpoints for Protected Resource Metadata (PRM RFC 9728 compliance)
- Middleware includes:
  - CORS handling with configurable origins and hosts
  - HTTP logging via `httplog`
  - Content-type enforcement and request size limits
  - Tracing and instrumentation wrappers

This comprehensive router setup supports flexible deployment scenarios including secure HTTPS, local IPC, and robust observability.

Sources: [internal/server/server.go:280-350](), [internal/server/api.go:35-52]()

---

## Logging and Telemetry

The server integrates structured logging and OpenTelemetry tracing/metrics:

- **Logger**: Uses `internal/log.Logger`, supporting toggled verbosity (`debug`, `info`, `warn`, `error`) and `JSON` or standard console formats.
- **Telemetry**: `internal/telemetry.Instrumentation` manages OpenTelemetry tracer and meter instances, exporting spans and metrics via OTLP and Google Cloud Operations exporters.
- Trace context is extracted from MCP JSONRPC `_meta` fields (W3C Trace Context propagation) for end-to-end distributed tracing.
- Metrics include active MCP sessions, requests, and invocation latencies with rich attributes describing transport and protocol versions.

These features ensure observability of all server internal operations and tool invocations.

Sources: [internal/server/mcp.go:150-195](), [internal/telemetry/telemetry.go]()


---

## Related Documentation (Child Pages)

For more detailed information on each aspect of the server internals, please consult the following child pages:

- **[MCP Protocol Layer](#2.1)** — Detailed architecture of the MCP JSON-RPC protocol implementation, version negotiation, lifecycle, manifests, transports (SSE and stdio), and versioned sub-packages.
- **[REST API (Native /api Endpoint)](#2.2)** — Legacy RESTful HTTP API router endpoints, invocation lifecycle, error handling strategies.
- **[Authentication & Authorization](#2.3)** — Overview of `AuthService` interface implementations, authentication middleware, JWT/OIDC providers, and Protected Resource Metadata (PRM) handling.
- **[Toolbox Web UI](#2.4)** — Embedded static web user interface at `/ui`, architecture of JS modules, and enabling it.
- **[Telemetry & Observability](#2.5)** — OpenTelemetry setup, exporters, instrumentation points, and usage of SQLCommenter and structured logging.
- **[Groups, Toolsets & MCP Extensions](#2.6)** — The conceptual and code abstractions behind grouping tools and prompts, MCP extensions schemas for secure parameter handling.

---

This page presented a high-level architectural overview, linking core code entities to system concepts and operational flows. For implementation specifics, refer to the detailed child pages listed above.

---

Sources:  
- [cmd/root.go:115-152]()  
- [internal/server/server.go:56-193, 280-350]()  
- [internal/server/config.go:41-117]()  
- [internal/server/primitives/primitives.go:20-110]()  
- [internal/server/mcp.go:59-230]()  
- [internal/server/api.go:35-52]()  
- [internal/telemetry/telemetry.go]()

---

# Page: MCP Protocol Layer

# MCP Protocol Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/documentation/configuration/groups/_index.md](docs/en/documentation/configuration/groups/_index.md)
- [docs/en/documentation/configuration/toolsets/_index.md](docs/en/documentation/configuration/toolsets/_index.md)
- [internal/server/api.go](internal/server/api.go)
- [internal/server/api_test.go](internal/server/api_test.go)
- [internal/server/common_test.go](internal/server/common_test.go)
- [internal/server/mcp.go](internal/server/mcp.go)
- [internal/server/mcp/mcp.go](internal/server/mcp/mcp.go)
- [internal/server/mcp/util/url_binding.go](internal/server/mcp/util/url_binding.go)
- [internal/server/mcp/util/url_binding_test.go](internal/server/mcp/util/url_binding_test.go)
- [internal/server/mcp/util/util.go](internal/server/mcp/util/util.go)
- [internal/server/mcp/v20241105/manifests.go](internal/server/mcp/v20241105/manifests.go)
- [internal/server/mcp/v20241105/manifests_test.go](internal/server/mcp/v20241105/manifests_test.go)
- [internal/server/mcp/v20241105/method.go](internal/server/mcp/v20241105/method.go)
- [internal/server/mcp/v20241105/method_test.go](internal/server/mcp/v20241105/method_test.go)
- [internal/server/mcp/v20241105/types.go](internal/server/mcp/v20241105/types.go)
- [internal/server/mcp/v20250326/manifests.go](internal/server/mcp/v20250326/manifests.go)
- [internal/server/mcp/v20250326/manifests_test.go](internal/server/mcp/v20250326/manifests_test.go)
- [internal/server/mcp/v20250326/method.go](internal/server/mcp/v20250326/method.go)
- [internal/server/mcp/v20250326/method_test.go](internal/server/mcp/v20250326/method_test.go)
- [internal/server/mcp/v20250326/types.go](internal/server/mcp/v20250326/types.go)
- [internal/server/mcp/v20250618/manifests.go](internal/server/mcp/v20250618/manifests.go)
- [internal/server/mcp/v20250618/manifests_test.go](internal/server/mcp/v20250618/manifests_test.go)
- [internal/server/mcp/v20250618/method.go](internal/server/mcp/v20250618/method.go)
- [internal/server/mcp/v20250618/method_test.go](internal/server/mcp/v20250618/method_test.go)
- [internal/server/mcp/v20250618/types.go](internal/server/mcp/v20250618/types.go)
- [internal/server/mcp/v20251125/manifests.go](internal/server/mcp/v20251125/manifests.go)
- [internal/server/mcp/v20251125/manifests_test.go](internal/server/mcp/v20251125/manifests_test.go)
- [internal/server/mcp/v20251125/method.go](internal/server/mcp/v20251125/method.go)
- [internal/server/mcp/v20251125/method_test.go](internal/server/mcp/v20251125/method_test.go)
- [internal/server/mcp/v20251125/types.go](internal/server/mcp/v20251125/types.go)
- [internal/server/mcp/v20260728/extensions.go](internal/server/mcp/v20260728/extensions.go)
- [internal/server/mcp/v20260728/extensions_test.go](internal/server/mcp/v20260728/extensions_test.go)
- [internal/server/mcp/v20260728/manifests.go](internal/server/mcp/v20260728/manifests.go)
- [internal/server/mcp/v20260728/manifests_test.go](internal/server/mcp/v20260728/manifests_test.go)
- [internal/server/mcp/v20260728/method.go](internal/server/mcp/v20260728/method.go)
- [internal/server/mcp/v20260728/method_test.go](internal/server/mcp/v20260728/method_test.go)
- [internal/server/mcp/v20260728/types.go](internal/server/mcp/v20260728/types.go)
- [internal/server/mcp_test.go](internal/server/mcp_test.go)
- [internal/server/primitives/primitives.go](internal/server/primitives/primitives.go)
- [internal/tools/tools.go](internal/tools/tools.go)
- [internal/tools/tools_test.go](internal/tools/tools_test.go)
- [internal/util/util.go](internal/util/util.go)
- [internal/util/util_test.go](internal/util/util_test.go)

</details>



The Model Context Protocol (MCP) layer in the Toolbox provides a standardized JSON-RPC interface facilitating communication between LLMs, agents, and backend databases or services. It implements multiple protocol versions to ensure backward compatibility and enhanced functionality as the protocol evolves. The MCP layer supports multiple transport mechanisms (standard input/output and HTTP Server-Sent Events) and manages a strict lifecycle involving protocol negotiation, initialization, and operation.

---

## Protocol Implementation Overview

The MCP is implemented as a collection of versioned sub-packages inside `internal/server/mcp/` (e.g., `v20241105`, `v20260728`). Each sub-package encapsulates the request and response types, method handlers, and manifests specific to that protocol version. This design allows the Toolbox server to support multiple simultaneous protocol versions and negotiate the highest mutually supported version between client and server [internal/server/mcp.go:37-41]().

All MCP communication is carried over JSON-RPC 2.0, utilizing a structured message format with standard fields: `"jsonrpc"` version string ("2.0"), a unique message `"id"`, a `"method"` name string, and optional `"params"` payload. The JSON-RPC implementation resides in the `jsonrpc` package, defining message types, error types, and utility functions for encoding and decoding [internal/server/mcp/jsonrpc/jsonrpc.go:1-40]().

---

## Protocol Lifecycle & Version Negotiation

MCP client-server interactions follow a standardized session lifecycle governing message exchanges over the transport:

- **Uninitialized**: After transport connection but before protocol negotiation.
- **Initializing**: After receiving and processing the `initialize` JSON-RPC request.
- **Operational**: After both parties acknowledge initialization and the client sends `notifications/initialized`.

### Initialize Request and Response

The client begins by sending an `initialize` request specifying its supported protocol version(s) and capabilities. The server responds with the highest supported protocol version and its features, such as listing tools and prompts support [internal/server/mcp/v20241105/method.go:75-116]().

The initialization response also includes server metadata such as name and version, derived from the server context during negotiation.

---

### Supported Protocol Versions

| Protocol Version | Versioned Package | Key Implementation File                                |
|------------------|-------------------|--------------------------------------------------------|
| `2024-11-05`     | `v20241105`       | [internal/server/mcp/v20241105/method.go:1-70]()       |
| `2025-03-26`     | `v20250326`       | [internal/server/mcp/v20250326/method.go:1-70]()       |
| `2025-06-18`     | `v20250618`       | [internal/server/mcp/v20250618/method.go:1-70]()       |
| `2025-11-25`     | `v20251125`       | [internal/server/mcp/v20251125/method.go:1-70]()       |
| `2026-07-28`     | `v20260728`       | [internal/server/mcp/v20260728/method.go:1-70]()       |

The server dispatches incoming MCP requests to the protocol sub-package handlers depending on the negotiated version during session initialization. This ensures backward compatibility while enabling progressive feature additions in newer versions.

**Sources:** [internal/server/mcp.go:37-41](), [internal/server/mcp/v20241105/method.go:45-70](), [internal/server/mcp_test.go:47-51]()

---

## Transport Mechanisms

The Toolbox MCP layer supports two primary transport modes:

### 1. Stdio Transport

Used mostly for local environments (e.g., integration with Claude Desktop), it reads JSON-RPC messages line-by-line from the standard input and outputs JSON-RPC responses to standard output.

- **Entity:** `stdioSession` struct encapsulates the reading and writing streams and manages session lifecycle [internal/server/mcp.go:125-131]().
- **Key Method:** `readInputStream` reads inputs continuously, extracts trace context and telemetry, and dispatches messages to versioned MCP handlers [internal/server/mcp.go:209-245]().

Tracing and telemetry attributes are extracted from the `_meta` field in JSON-RPC parameters and augmented to the context for monitoring [internal/server/mcp.go:153-193]().

---

### 2. SSE (Server-Sent Events) Transport

Designed for remote clients over HTTP, using two endpoints:

- **GET `/mcp/sse`** to establish a persistent SSE connection where the server pushes events (like notifications).
- **POST `/mcp/message`** where the client sends JSON-RPC requests; the server processes them and replies asynchronously via SSE.

The `sseManager` manages active SSE sessions, maintaining goroutine-safe access, session creation, activity tracking, and cleanup of stale sessions [internal/server/mcp.go:59-123](). Each `sseSession` manages the HTTP response writer, event queuing, and last activity timestamp for timeout detection [internal/server/mcp.go:50-56]().

---

## Data Flow: Client Request to Tool Execution

The following sequence diagram shows the runtime flow for a typical `tools/call` JSON-RPC request from an MCP client through the Toolbox MCP layer into the internal primitives that execute the tool invocation.

### MCP Message Routing Flow

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "Toolbox MCP Router"
    participant Dispatcher as "processMcpMessage()"
    participant VersionHandler as "v20250618.ProcessMethod()"
    participant PrimitiveMgr as "PrimitiveManager"

    Client->>Server: POST /mcp/message (tools/call)
    Server->>Dispatcher: extractMeta() to extract trace and telemetry
    Dispatcher->>VersionHandler: Dispatch request based on negotiated protocol version
    VersionHandler->>PrimitiveMgr: GetTool(toolName)
    PrimitiveMgr-->>VersionHandler: Tool instance
    VersionHandler->>VersionHandler: tool.Invoke(params)
    VersionHandler-->>Dispatcher: JSON-RPC response
    Dispatcher-->>Server: Encoded JSON-RPC response
    Server-->>Client: 200 OK (SSE event payload)
```

**Sources:** [internal/server/mcp.go:153-193](), [internal/server/mcp/v20250618/method.go:42-60](), [internal/server/primitives/primitives.go:23-40]()

---

## Code Entity Mapping

The table below relates MCP protocol entities and session concepts to their corresponding code implementations:

| Protocol / Transport Entity               | Go Code Entity / Type                 | Description                                  |
|------------------------------------------|-------------------------------------|----------------------------------------------|
| JSON-RPC Request Message                  | `jsonrpc.JSONRPCRequest`             | Represents a decoded JSON-RPC request message |
| Stdio MCP Session                        | `stdioSession`                      | Local stdio stream session for message I/O   |
| SSE MCP Session                         | `sseSession`                       | Event stream connection for SSE transport      |
| MCP Server Instance                      | `Server`                           | Top-level MCP server maintaining primitives, SSE sessions, and routing |
| Primitive Manager (tools, prompts, etc) | `primitives.PrimitiveManager`      | Manages registration and access to tools, sources, prompts, resources |

### Protocol Entity Map Diagram

```mermaid
classDiagram
    class JSONRPCRequest {
        +String Jsonrpc
        +String Method
        +RequestId Id
        +Any Params
    }
    class stdioSession {
        +Server server
        +Reader reader
        +Writer writer
        +Start(ctx)
    }
    class sseSession {
        +ResponseWriter writer
        +chan eventQueue
        +time lastActive
    }
    class Server {
        +PrimitiveManager PrimitiveMgr
        +sseManager sseManager
    }
    class PrimitiveManager {
        +map[string]Tool tools
        +map[string]Prompt prompts
        +GetTool(name string)
    }

    JSONRPCRequest --> v20260728_ProcessMethod : "Unmarshaled to"
    stdioSession ..> Server : "Uses for primitive access"
    sseSession ..> Server : "Managed & created by"
    Server --> PrimitiveManager : "Contains & manages"
    Server --> sseManager : "Controls active SSE connections"
```

**Sources:** [internal/server/mcp/jsonrpc/jsonrpc.go:1-40](), [internal/server/mcp.go:50-62](), [internal/server/mcp.go:125-130](), [internal/server/server.go:53-67](), [internal/server/primitives/primitives.go:23-40]()

---

## Key Implementation Details

### Metadata and Trace Context Extraction

The MCP layer supports propagation of W3C trace context and client telemetry attributed via the `_meta` parameter object in each JSON-RPC request. This reduces tracing gaps across client-server communication by ensuring server-side spans have correct parent context. The function `extractMeta` parses this metadata in one pass, extracting:

- `traceparent` and `tracestate` for OpenTelemetry propagation
- Toolbox-specific telemetry attributes (client name, version, user id, agent id)
- MCP protocol version agreed upon by client and server

The extracted context is then used for subsequent telemetry instrumentation including metrics and logging [internal/server/mcp.go:153-193]().

---

### Primitive Management

Toolbox primitives (Sources, Tools, Prompts, Resource Templates, Groups) are registered and managed centrally by the `PrimitiveManager`. MCP handlers access primitives through this manager to validate requests, generate manifests, and invoke tools. This design modularizes cross-cutting concerns such as authentication, resource lifecycle, and versioned feature flags [internal/server/server.go:63](), [internal/server/primitives/primitives.go:23-40]().

---

### Session Telemetry & Metrics

Each MCP session, whether Stdio or SSE, accrues metrics tracked via OpenTelemetry:

- **Active sessions gauge:** Tracks currently active MCP client sessions by transport (`pipe` for stdio, `http` for SSE) and protocol version.
- **Session duration histogram:** Measures lifespan of MCP sessions.

Attributes such as transport type and negotiated protocol version are included for detailed operational observability [internal/server/mcp.go:221-245]().

---

## Summary

The MCP Protocol Layer in Toolbox is a robust, versioned JSON-RPC server implementation that supports multiple protocols from `v20241105` to `v20260728`. It manages a strict negotiation lifecycle, centralized primitives management, and supports both local stdio and remote SSE transports. Integrated tracing and telemetry provide deep observability, ensuring that Toolbox can safely and efficiently serve LLM clients and agents through a standardized, extensible interface.

---

**Sources:**

- [internal/server/mcp.go:15-245]()
- [internal/server/mcp/v20241105/method.go:1-117]()
- [internal/server/mcp/v20250326/method.go:1-71]()
- [internal/server/mcp/v20250618/method.go:1-117]()
- [internal/server/mcp/v20251125/method.go:1-117]()
- [internal/server/mcp/v20260728/method.go:1-110]()
- [internal/server/mcp/jsonrpc/jsonrpc.go:1-40]()
- [internal/server/primitives/primitives.go:23-40]()
- [internal/server/server.go:53-67]()
- [internal/tools/tools.go:1-183]()

---

# Page: REST API (Native /api Endpoint)

# REST API (Native /api Endpoint)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/server/api.go](internal/server/api.go)
- [internal/server/api_test.go](internal/server/api_test.go)
- [internal/server/common_test.go](internal/server/common_test.go)
- [internal/server/mcp.go](internal/server/mcp.go)
- [internal/server/mcp/v20241105/method.go](internal/server/mcp/v20241105/method.go)
- [internal/server/mcp/v20250326/method.go](internal/server/mcp/v20250326/method.go)
- [internal/server/mcp/v20250618/method.go](internal/server/mcp/v20250618/method.go)
- [internal/server/mcp/v20251125/method.go](internal/server/mcp/v20251125/method.go)
- [internal/server/mcp_test.go](internal/server/mcp_test.go)
- [internal/tools/tools.go](internal/tools/tools.go)
- [internal/tools/tools_test.go](internal/tools/tools_test.go)
- [internal/util/parameters/parameters.go](internal/util/parameters/parameters.go)
- [internal/util/parameters/parameters_test.go](internal/util/parameters/parameters_test.go)
- [internal/util/util.go](internal/util/util.go)
- [internal/util/util_test.go](internal/util/util_test.go)

</details>



The `/api` endpoint provides the legacy RESTful interface to the MCP Toolbox server. While the modern and preferred communication is via the Model Context Protocol (MCP) using JSON-RPC over SSE or Stdio transports, the REST API endpoint remains supported primarily for legacy integrations and debugging or exploration using HTTP clients or browsers.

> **Note**: As of version 1.0.0, this legacy REST API is **disabled by default** and can be enabled explicitly by using the `--enable-api` command-line flag when starting the server. Enabling the legacy HTTP API is mutually exclusive with enabling MCP Authentication [internal/server/server.go:78-84]().

---

## Router Architecture and Endpoints

The REST API is implemented with the [chi](https://github.com/go-chi/chi) router middleware in the `internal/server` package. The router is constructed in the `apiRouter` function, which sets up handlers for routes under `/api` [internal/server/api.go:36-52]().

The router enforces:
- JSON content types via the `middleware.AllowContentType("application/json")`.
- Normalization of URL paths by stripping trailing slashes.
- JSON response content type for all responses.

### Supported Routes

| HTTP Method | Endpoint                | Description                                  |
|-------------|-------------------------|----------------------------------------------|
| `GET`       | `/toolset`              | Returns the default toolset manifest.        |
| `GET`       | `/toolset/{toolsetName}`| Returns a manifest for a named toolset.      |
| `GET`       | `/tool/{toolName}`      | Returns metadata (manifest) for a single tool.|
| `POST`      | `/tool/{toolName}/invoke`| Invokes a tool with JSON parameters.         |

### Key Request Handlers

- `toolsetHandler`: Handles `/toolset` and `/toolset/{toolsetName}` to retrieve toolsets (groups).
- `toolGetHandler`: Handles `/tool/{toolName}` to fetch a single tool's manifest.
- `toolInvokeHandler`: Handles `/tool/{toolName}/invoke` to execute a tool invocation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ListToolset["List toolsets"]
        GetToolset["Get single toolset"]
        GetTool["Get single tool"]
        InvokeTool["Invoke tool"]
    end

    subgraph "Code Entity Space (internal/server/api.go)"
        Router["apiRouter()"]
        HandleToolset["toolsetHandler()"]
        HandleToolGet["toolGetHandler()"]
        HandleToolInvoke["toolInvokeHandler()"]
    end

    subgraph "Primitive Access (internal/server/primitives)"
        PM["PrimitiveManager"]
    end

    ListToolset --> Router
    GetToolset --> Router
    GetTool --> Router
    InvokeTool --> Router

    Router -- "GET /toolset or /toolset/{toolsetName}" --> HandleToolset
    Router -- "GET /tool/{toolName}" --> HandleToolGet
    Router -- "POST /tool/{toolName}/invoke" --> HandleToolInvoke

    HandleToolset -- "GetGroup(name)" --> PM
    HandleToolGet -- "GetTool(name)" --> PM
    HandleToolInvoke -- "GetTool(name)" --> PM
```

**Sources:** [internal/server/api.go:36-52](), [internal/server/api.go:55-138]()

---

## Invocation Lifecycle for POST /tool/{name}/invoke

The core of this API lies in `toolInvokeHandler`, which processes tool invocation requests. This handler performs a carefully structured lifecycle:

### Steps in Invocation

1. **Tool Retrieval**  
   Retrieve the `Tool` instance from `PrimitiveManager`:
   ```go
   tool, ok := s.PrimitiveMgr.GetTool(toolName)
   ```
   If the tool does not exist, respond with `404 Not Found` [internal/server/api.go:157-162]().

2. **Source Lookup & Validation**  
   Obtain the `Source` (data connector) bound to the tool via:
   ```go
   srcName := tool.GetSourceName()
   src, ok = s.PrimitiveMgr.GetSource(srcName)
   ```
   Then validate source compatibility with the tool via:
   ```go
   err = tool.ValidateSource(src)
   ```
   If validation fails, return `404` error response [internal/server/api.go:165-182]().

3. **Authorization / Access Token Processing**
   - Extract any OAuth access token from the `Authorization` header:
   ```go
   accessToken := tools.AccessToken(r.Header.Get("Authorization"))
   ```
   - Check if tool requires client authorization (`RequiresClientAuthorization`):
   ```go
   clientAuth, _ := tool.RequiresClientAuthorization(src)
   ```
   - If required but missing token, abort with `401 Unauthorized` [internal/server/api.go:184-203]().

   - For each available `AuthService` registered in `PrimitiveManager`, retrieve claims from headers and validate:
   ```go
   claimsMap, err := aS.GetClaimsFromHeader(ctx, r.Header)
   ```
   - Check if tool is authorized for any verified services:
   ```go
   authorized := tool.Authorized(verifiedAuthServices)
   ```
   If authorization fails, return `403 Forbidden` [internal/server/api.go:204-226]().

4. **Parsing Request JSON Parameters**  
   Decode and parse input JSON body to get raw parameter map. Then, use `parameters.ParseParams` to map and validate parameters, including injecting authenticated claims for "Authenticated Parameters" [internal/server/api.go:230-244]().

5. **Embedding Parameters**  
   If configured, invoke:
   ```go
   embeddedParams, err := tool.EmbedParams(ctx, paramValues, s.PrimitiveMgr)
   ```
   This calls configured embedding models to vectorize string parameters when required [internal/server/api.go:260-267]().

6. **Tool Invocation**  
   Call:
   ```go
   result, toolboxErr := tool.Invoke(ctx, src, embeddedParams, accessToken)
   ```
   The tool executes its action and returns either a result or an instance of `ToolboxError` [internal/server/api.go:270-285]().

7. **Response and Error Handling**  
   - On success, respond with JSON result and HTTP 200 OK.
   - On error:
     - If error is a `ClientServerError` (infrastructure issue), return its specific non-200 status code.
     - If error is an `AgentError` (tool or input error), still respond HTTP 200 with error info in JSON body.
     
   This distinct error categorization allows the client (agent) to differentiate between errors it can fix and infrastructure/system errors.

---

### Data Flow Diagram: Tool Invocation Lifecycle

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant Handler as "toolInvokeHandler (internal/server/api.go)"
    participant PM as "PrimitiveManager (internal/server/primitives)"
    participant Tool as "Tool Interface (internal/tools/tools.go)"
    participant Src as "Source Interface (internal/sources)"

    Client->>Handler: POST /tool/{name}/invoke (JSON body + Authorization header)
    Handler->>PM: GetTool(name)
    PM-->>Handler: Tool instance
    Handler->>PM: GetSource(tool.GetSourceName())
    PM-->>Handler: Source instance
    Handler->>Tool: ValidateSource(Source)
    Handler->>Handler: Extract OAuth token from "Authorization"
    Handler->>Handler: For each AuthService, GetClaimsFromHeader()
    Handler->>Tool: Authorized(verifiedAuthServices)?
    Handler->>Handler: ParseParams(JSON body, claims) → ParamValues
    Handler->>Tool: EmbedParams(ctx, ParamValues, PrimitiveManager)
    Tool-->>Handler: Embedded ParamValues
    Handler->>Tool: Invoke(ctx, Source, Embedded Params, AccessToken)
    Tool->>Src: Execute tool logic on source
    Src-->>Tool: Execution result/data
    Tool-->>Handler: Result or ToolboxError
    alt Success
        Handler->>Client: HTTP 200 OK + JSON result
    else ToolboxError
        alt ClientServerError
            Handler->>Client: HTTP error code + JSON error
        else AgentError
            Handler->>Client: HTTP 200 OK + JSON error details
        end
    end
```

**Sources:**  
[internal/server/api.go:141-286](), [internal/tools/tools.go:125-144](), [internal/tools/tools.go:115-123]()

---

## Error Categories and Handling Strategy

The legacy REST API employs a nuanced error handling strategy to communicate failure types clearly to agents and clients.

| Error Category | Code Type            | Typical HTTP Status  | Behavior                                                        | Code Locations               |
|----------------|---------------------|---------------------|----------------------------------------------------------------|-----------------------------|
| **AgentError** | `util.AgentError`    | HTTP 200 OK         | Input or tool invocation errors such as parameter validations or SQL syntax errors that agents can self-correct. | [internal/server/api.go:284-285]() |
| **ClientServerError** | `util.ClientServerError` | HTTP status ≥ 400 (e.g. 401, 404, 500) | System errors such as authentication failures, resource not found, or DB/network issues that represent hard stops. | [internal/server/api.go:276-281]() |

The handler uses polymorphic type assertions on the error returned by `tool.Invoke()` to determine the error category and proper HTTP response code and message. Client errors appear to the caller as normal responses allowing retry or adjustment, while infrastructure errors produce explicit error statuses.

---

## Access Token Handling

- The REST API supports an OAuth 2.0 Bearer token in the standard HTTP `Authorization` header (e.g., `Authorization: Bearer <token>`).  
- Extracted using:
  ```go
  accessToken := tools.AccessToken(r.Header.Get("Authorization"))
  ```
- The `tools.AccessToken` type provides a method `ParseBearerToken()` that validates and parses the token format [internal/tools/tools.go:115-123]().
- When a tool demands client authorization (`tool.RequiresClientAuthorization` returns true), if the token is missing or malformed, the server responds with HTTP status `401 Unauthorized` [internal/server/api.go:186-203]().

---

## Summary

The legacy `/api` REST endpoint offers basic access to Toolbox's core concepts—toolsets, tools, and invocation—via clear RESTful routes. The invocation lifecycle includes detailed steps for:

- Tool lookup and source validation
- Authentication and authorization integration
- Parameter parsing with support for authenticated parameters and embedding
- Tool invocation and flexible error response handling

This endpoint, while legacy, remains useful for web or manual client interactions where MCP transports are not available or convenient.

---

# Appendix: Key Functions and Types

| Function / Type         | Location                          | Description                                              |
|------------------------|---------------------------------|----------------------------------------------------------|
| `apiRouter(s *Server)` | `internal/server/api.go:36-52`  | Constructs the chi router for `/api` endpoints.          |
| `toolsetHandler`       | `internal/server/api.go:55-86`  | Handles GET requests to fetch toolsets.                   |
| `toolGetHandler`       | `internal/server/api.go:89-138` | Handles GET requests for single tool manifests.           |
| `toolInvokeHandler`    | `internal/server/api.go:141-286`| Handles POST requests to invoke a tool (core lifecycle).  |
| `tools.AccessToken`    | `internal/tools/tools.go:115-123`| Type for bearer token processing.                         |
| `Tool` interface       | `internal/tools/tools.go:125-144`| Core interface for tools including `Invoke()` and `EmbedParams()`.|
| `parameters.ParseParams` | `internal/util/parameters/parameters.go:131-170`| Parses and validates invocation parameters.             |

---

**Sources:**  
- [internal/server/api.go:36-286]()  
- [internal/tools/tools.go:115-144]()  
- [internal/util/parameters/parameters.go:130-170]()  
- [internal/server/server.go:78-84]()

---

# Page: Authentication & Authorization

# Authentication & Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/documentation/configuration/authentication/generic.md](docs/en/documentation/configuration/authentication/generic.md)
- [docs/en/documentation/configuration/authentication/google.md](docs/en/documentation/configuration/authentication/google.md)
- [docs/en/documentation/configuration/toolbox_mcp_auth.md](docs/en/documentation/configuration/toolbox_mcp_auth.md)
- [internal/auth/auth.go](internal/auth/auth.go)
- [internal/auth/generic/generic.go](internal/auth/generic/generic.go)
- [internal/auth/generic/generic_test.go](internal/auth/generic/generic_test.go)
- [internal/auth/google/google.go](internal/auth/google/google.go)
- [internal/auth/google/google_test.go](internal/auth/google/google_test.go)
- [internal/server/mcp/util/auth.go](internal/server/mcp/util/auth.go)
- [internal/server/mcp/util/auth_test.go](internal/server/mcp/util/auth_test.go)
- [internal/server/prm.go](internal/server/prm.go)
- [internal/server/prm_test.go](internal/server/prm_test.go)
- [tests/auth/auth_integration_test.go](tests/auth/auth_integration_test.go)

</details>



The MCP Toolbox implements a multi-layered security model to protect database resources. It supports both **Service-to-Service** authentication (how the LLM/Client identifies to the Toolbox) and **End-User** authorization (how the Toolbox verifies the identity of the human user interacting with the LLM), following the Model Context Protocol (MCP) specifications for delegated authentication.

## AuthService Interface

The `AuthService` interface is the core abstraction for identity verification. It allows the server to extract and validate identity claims from incoming request headers.

| Method | Description |
| :--- | :--- |
| `GetName()` | Returns the unique identifier for the auth service instance [internal/auth/auth.go:30-35]() |
| `GetClaimsFromHeader()` | Parses `http.Header` and returns a map of verified claims for the legacy API [internal/auth/auth.go:30-35]() |
| `ValidateMCPAuth()` | Specific to MCP Auth (RFC 9728); validates bearer tokens and checks for required scopes [internal/auth/auth.go:47-53]() |
| `IsMCPEnabled()` | Returns true if the service is configured for the MCP authentication flow [internal/auth/auth.go:22-53]() |

### Interface Details

The interfaces are split across two:

- `AuthServiceConfig` which declares methods to identify the config’s auth service type, initialize it, and indicate if MCP authentication is enabled.
- `AuthService` which provides the runtime methods for authentication, including claims extraction and token validation.

An extending interface, `MCPAuthService`, adds MCP-specific validation with scopes and audience checks.

**Sources:**
- `internal/auth/auth.go` [internal/auth/auth.go:20-53]()

## Authentication Flow: Natural Language to Code Entity

This diagram bridges the conceptual request flow from user input to token validation in code:

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt"]
        LLM["LLM / Agent"]
    end

    subgraph "Code Entity Space (internal/server)"
        Header["http.Header"]
        Router["mcpRouter (internal/server/mcp.go)"]
        InvokeH["toolInvokeHandler (internal/server/api.go)"]
        AuthS["MCPAuthService (internal/auth)"]
        PrimMgr["PrimitiveManager (internal/server/primitives)"]
    end

    User -- "Requests Action" --> LLM
    LLM -- "JSON-RPC tools/call" --> Header
    Header -- "Authorization: Bearer <token>" --> Router
    Router -- "Check MCP Auth via ValidateMCPAuth()" --> AuthS
    AuthS -- "Returns Claims" --> InvokeH
    InvokeH -- "Fetch Auth Services Map" --> PrimMgr
    InvokeH -- "Validate tool scopes Required" --> AuthS
```

**Sources:**
- `internal/server/api.go` [internal/server/api.go:140-210]()
- `internal/server/mcp.go` [internal/server/mcp.go:150-190]()
- `internal/auth/auth.go` [internal/auth/auth.go:30-53]()

## Protected Resource Metadata (PRM): RFC 9728 Endpoint

Toolbox implements the Protected Resource Metadata as per [RFC 9728](https://datatracker.ietf.org/doc/html/rfc9728) to advertise OAuth 2.0 security requirements of the service.

- The PRM endpoint is served at `/.well-known/oauth-protected-resource`.
- It dynamically exposes the toolbox’s identity, authorization server URLs, supported scopes, and bearer authentication methods.
- This allows clients to discover the OAuth configuration in a standardized manner before invoking protected tools.

### ProtectedResourceMetadata struct

The server uses the `ProtectedResourceMetadata` Go struct to represent this data:

```go
type ProtectedResourceMetadata struct {
	Resource                            string   `json:"resource"`
	AuthorizationServers               []string `json:"authorization_servers,omitempty"`
	JWKSURI                            string   `json:"jwks_uri,omitempty"`
	ScopesSupported                    []string `json:"scopes_supported,omitempty"`
	BearerMethodsSupported             []string `json:"bearer_methods_supported,omitempty"`
	ResourceSigningAlgValuesSupported  []string `json:"resource_signing_alg_values_supported,omitempty"`
	ResourceName                      string   `json:"resource_name,omitempty"`
	ResourceDocumentation             string   `json:"resource_documentation,omitempty"`
	ResourcePolicyURI                 string   `json:"resource_policy_uri,omitempty"`
	ResourceTOSURI                   string   `json:"resource_tos_uri,omitempty"`
	TLSClientCertificateBoundAccessTokens *bool `json:"tls_client_certificate_bound_access_tokens,omitempty"`
	AuthorizationDetailsTypesSupported []string `json:"authorization_details_types_supported,omitempty"`
	DPoPSigningAlgValuesSupported    []string `json:"dpop_signing_alg_values_supported,omitempty"`
	DPoPBoundAccessTokensRequired    *bool    `json:"dpop_bound_access_tokens_required,omitempty"`
	SignedMetadata                   string   `json:"signed_metadata,omitempty"`
}
```

### PRM URL Generation

The PRM URL is derived from the `TOOLBOX_URL` configuration (or defaults):

- If absolute URL is provided, it appends `/.well-known/oauth-protected-resource` maintaining any path segments.
- Otherwise, it defaults to the relative `/ .well-known/oauth-protected-resource`.

**Sources:**
- `internal/server/prm.go:25-75`()
- `internal/server/prm.go:83-106`()

## Providers: Google OIDC and Generic JWT

Toolbox supports two main auth providers for token verification:

---

### Generic JWT Provider

Allows integration with any OpenID Connect (OIDC) compliant authorization server.

- **Config Parameters**: `audience`, `authorizationServer` URL, `scopesRequired`, `introspectionEndpoint` (optional), `mcpEnabled` flag.
- **Discovery**: Queries `.well-known/openid-configuration` to find `jwks_uri` and `introspection_endpoint`.
- **Operation Modes**:
  - **Toolbox Auth Mode (`mcpEnabled: false`)**: 
    - Extract token from `<name>_token` header.
    - Only JWT tokens supported (opaque tokens disallowed).
    - Signature and claims verified with JWKS keys.
  - **MCP Authorization Mode (`mcpEnabled: true`)**: 
    - Extract token from `Authorization: Bearer` header.
    - Supports JWT and opaque tokens.
    - JWT validated via JWKS, opaque tokens validated by introspecting with authorization server.
  - Checks presence of required scopes in the token claim.

Key functions:

- `Initialize()` – initializes by discovering OIDC config and loading JWKS keys.
- `ValidateMCPAuth()` – performs token extraction, JWT signature validation or opaque token introspection, audiences and scopes checking.

```go
func (a AuthService) ValidateMCPAuth(ctx context.Context, h http.Header) (map[string]any, error) {
	// Extract Bearer token, verify JWT format, validate signature via JWKS,
	// or fallback introspection with authorization server for opaque tokens.
	// Checks scopes and audience.
}
```

**Sources:**
- `internal/auth/generic/generic.go:41-219`()
- Documentation: `docs/en/documentation/configuration/authentication/generic.md`

---

### Google OIDC Provider

Specialized support for Google-issued OpenID Connect tokens.

- **Config Parameters**: `clientId`, `audience`, `scopesRequired`, `mcpEnabled` flag.
- **ID Tokens**: Validated using Google's `idtoken` client.
- **Opaque Tokens**: Validated via Google’s `tokeninfo` endpoint.
- Validates scopes presence.
- Uses `Authorization` header with Bearer token in MCP auth mode.
- Can also extract user claims from a `<name>_token` header in toolbox native mode.

Key functions:

- `Initialize()` – prepares HTTP client and config.
- `ValidateMCPAuth()` – validates JWT tokens using Google’s libraries or validates opaque tokens via `tokeninfo` API.
- `GetClaimsFromHeader()` – extracts claims from token in custom header for legacy validation.

**Sources:**
- `internal/auth/google/google.go:37-213`()
- Documentation: `docs/en/documentation/configuration/authentication/google.md`

---

## Authorized Invocations & Authenticated Parameters

Authorization for tool invocations occurs at two levels:

### Tool-Level Authorization and Scopes

- Tools specify required authService names in `authRequired`.
- Tools specify required OAuth scopes in `scopesRequired`.
- When an invocation request comes in, MCP auth middleware validates the bearer token's scopes against tool requirements.
- Toolbox will reject requests missing required scopes with HTTP 403 and an appropriate `WWW-Authenticate` header explaining missing scopes.

### Authenticated Parameters Injection

- Tool parameters can be configured to derive their values directly from verified claims in the auth token.
- This guarantees sensitive parameters like `user_id` are populated only from authentication data, preventing spoofing or injection by the client or LLM.
- The parameter configuration uses `authServices` with claim fields (e.g., `sub` or other claim keys) to fetch values directly from validated tokens.

### Invocation Authorization Data Flow

```mermaid
graph LR
    subgraph "Invocation Authorization Flow (internal/server/api.go)"
        ValidateMCP["ValidateMCPAuth()"]
        CheckAuth["IsAuthorized()"]
        ParseParams["parameters.ParseParams()"]
        InvokeTool["tool.Invoke()"]
    end

    subgraph "Authentication Claims"
        Claims["claimsFromAuth"]
    end

    ValidateMCP --> Claims
    Claims --> CheckAuth
    CheckAuth -- "Authorized?" --> ParseParams
    Claims -- "Inject claim values" --> ParseParams
    ParseParams --> InvokeTool
```

**Sources:**
- `internal/server/api.go:207-220`()
- `internal/tools/tools.go:150-175`()
- `internal/util/parameters/parameters.go`

## MCP Auth Middleware

The Toolbox's server integrates MCP authentication middleware primarily on MCP endpoints:

- **SSE Transport**: The MCP SSE router wraps all incoming `/mcp/sse` connections with authentication enforcement by intercepting and validating bearer tokens.
- **HTTP /api Endpoint**: Legacy API also validates auth service tokens according to the configured auth services per tool.
- **Stdio Transport**: Although local process pipes have security boundaries, MCP auth validation is applied on JSON-RPC requests by checking the `_meta` field.

### Configuration Example (Excerpt from `tools.yaml`)

```yaml
kind: authService
name: my-generic-auth
type: generic
mcpEnabled: true
authorizationServer: https://auth.example.com
scopesRequired: ["read:data"]

---
kind: tool
name: query-database
type: postgres-sql
authRequired: ["my-generic-auth"]
scopesRequired: ["execute:sql"]
```

### MCP Protected Resource Metadata (PRM) Endpoint

- Enabled automatically when an auth service has `mcpEnabled: true`.
- Publishes at URL: `/.well-known/oauth-protected-resource`.
- Clients use it to discover the MCP authorization parameters required by Toolbox.

**Sources:**
- `internal/auth/generic/generic.go:40-60`()
- `internal/auth/google/google.go:55-156`()
- `internal/server/server.go` (middleware integration) [internal/server/server.go:30-40]()
- `tests/auth/auth_integration_test.go` (MCP auth integration tests) [tests/auth/auth_integration_test.go:40-190]()

---

# Summary Diagram: Components Supporting Authentication & Authorization in MCP Toolbox

```mermaid
graph TD
    AuthConfig["AuthServiceConfig Interface\n(internal/auth/auth.go)"]
    AuthService["AuthService Interface\n(internal/auth/auth.go)"]
    MCPAuthService["MCPAuthService Interface\n(internal/auth/auth.go)"]

    GoogleAuth["Google Auth Provider\n(internal/auth/google)"]
    GenericAuth["Generic JWT Provider\n(internal/auth/generic)"]

    MCPRouter["MCP Router\n(internal/server/mcp.go)"]
    APIHandler["Tool Invoke Handler\n(internal/server/api.go)"]
    PrimitiveMgr["PrimitiveManager\n(internal/server/primitives)"]

    PRMEndpoint["Protected Resource Metadata Endpoint\n(internal/server/prm.go)"]

    UserReq["User / LLM Client Request"]

    UserReq --> MCPRouter
    MCPRouter --> AuthService
    AuthConfig --> AuthService
    AuthService --> MCPAuthService
    AuthService --> GoogleAuth
    AuthService --> GenericAuth

    MCPRouter --> APIHandler
    APIHandler --> PrimitiveMgr
    PrimitiveMgr --> AuthService

    MCPRouter --> PRMEndpoint
```

**Sources:**
- `internal/auth/auth.go` [internal/auth/auth.go:22-53]()
- `internal/auth/google/google.go` [internal/auth/google/google.go:30-130]()
- `internal/auth/generic/generic.go` [internal/auth/generic/generic.go:40-220]()
- `internal/server/mcp.go` [internal/server/mcp.go:20-40]()
- `internal/server/api.go` [internal/server/api.go:140-220]()
- `internal/server/prm.go` [internal/server/prm.go:20-75]()

---

# References and Further Reading

- Model Context Protocol (MCP) Auth Spec: https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization
- OAuth 2.0 Protected Resource Metadata RFC 9728: https://datatracker.ietf.org/doc/html/rfc9728
- Toolbox Generic OIDC Auth Documentation: `docs/en/documentation/configuration/authentication/generic.md`
- Toolbox Google OIDC Auth Documentation: `docs/en/documentation/configuration/authentication/google.md`
- MCP Auth Middleware and Integration Tests: `tests/auth/auth_integration_test.go`

---

# Additional Notes

- The MCP authorization in Toolbox strictly enforces OAuth scopes at the tool invocation level to prevent unauthorized access.
- The system supports flexible deployment configurations with either generic OIDC providers or native Google token validation.
- The internal cache and background refresh of JWKS keys ensure minimal latency and continuous validation without compromising security.
- To correctly enable MCP auth, the `TOOLBOX_URL` environment variable or flag must be set to an absolute URL for PRM endpoint generation.

---

**End of Section 2.3: Authentication & Authorization**

---

# Page: Toolbox Web UI

# Toolbox Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UPGRADING.md](UPGRADING.md)
- [internal/server/static/css/style.css](internal/server/static/css/style.css)
- [internal/server/static/index.html](internal/server/static/index.html)
- [internal/server/static/js/auth.js](internal/server/static/js/auth.js)
- [internal/server/static/js/loadTools.js](internal/server/static/js/loadTools.js)
- [internal/server/static/js/mainContent.js](internal/server/static/js/mainContent.js)
- [internal/server/static/js/navbar.js](internal/server/static/js/navbar.js)
- [internal/server/static/js/resize.js](internal/server/static/js/resize.js)
- [internal/server/static/js/runTool.js](internal/server/static/js/runTool.js)
- [internal/server/static/js/sanitize.js](internal/server/static/js/sanitize.js)
- [internal/server/static/js/toolDisplay.js](internal/server/static/js/toolDisplay.js)
- [internal/server/static/tools.html](internal/server/static/tools.html)
- [internal/server/static/toolsets.html](internal/server/static/toolsets.html)

</details>



The Toolbox Web UI is an embedded static web interface served directly by the MCP Toolbox server. It provides a graphical environment for developers to discover available toolsets, inspect individual tool schemas, and execute tools against configured data sources with real-time feedback.

## Enabling the UI

The Web UI is disabled by default. It must be explicitly enabled using the `--ui` CLI flag during server startup [internal/server/config.go:75-76](). When enabled, the server mounts a static file router and serves the interface at the `/ui` endpoint [internal/server/config.go:75-76]().

The UI respects the following server configurations:

- **Address/Port**: Accessible via the configured server address and port (default `127.0.0.1:5000`) [internal/server/config.go:40-42]().
- **Allowed Origins**: CORS settings configured via `AllowedOrigins` apply to requests made by the UI's JavaScript modules [internal/server/config.go:83-84]().
- **API Activation**: While the UI is served at `/ui`, it primarily interacts with the `/mcp` endpoint using standard JSON-RPC 2.0 calls [internal/server/static/js/loadTools.js:30-41](). The legacy `/api` endpoint is disabled by default as of v1.0.0 and must be enabled via `--enable-api` if required for legacy workflows [UPGRADING.md:28-33]().

Sources: [internal/server/config.go:40-90](), [UPGRADING.md:28-33](), [internal/server/static/js/loadTools.js:30-41]()

## Architecture and Data Flow

The UI is built as a Single Page Application (SPA) architecture using standard HTML5, CSS3, and modular JavaScript. It interacts with the Toolbox server through the `/mcp` endpoint to fetch resource metadata and trigger tool calls.

### Component Interaction Diagram

This diagram illustrates how the UI components bridge the user's natural language intent into executable code entities within the server.

**UI to Server Interaction Flow**

```mermaid
graph TD
    subgraph "Browser (Web UI Space)"
        UI_HTML["toolsets.html / tools.html"]
        JS_LOAD["loadTools.js"]
        JS_RUN["runTool.js"]
        JS_AUTH["auth.js"]
    end

    subgraph "Server (Code Entity Space)"
        R_ROUTER["chi.Router (internal/server/server.go)"]
        RES_MGR["ResourceManager (internal/server/resources/resources.go)"]
        T_INVOKE["Tool.Invoke() (internal/tools/tools.go)"]
        AUTH_SVC["AuthService (internal/auth/auth.go)"]
    end

    UI_HTML -- "Triggers" --> JS_LOAD
    JS_LOAD -- "POST /mcp (tools/list)" --> R_ROUTER
    R_ROUTER -- "Queries" --> RES_MGR
    
    UI_HTML -- "User Input" --> JS_RUN
    JS_RUN -- "POST /mcp (tools/call)" --> R_ROUTER
    R_ROUTER -- "Calls" --> T_INVOKE
    
    JS_RUN -- "Requests Token" --> JS_AUTH
    JS_AUTH -- "OIDC/JWT Flow" --> AUTH_SVC
```

Sources: [internal/server/static/toolsets.html:1-45](), [internal/server/static/js/runTool.js:83-103](), [internal/server/static/js/loadTools.js:30-41](), [internal/server/static/js/auth.js:23-67]()

## Key Interface Pages

The UI is organized into specialized views for managing different aspects of the MCP Toolbox.

| Page          | File Path                 | Purpose                                                                              |
|---------------|---------------------------|--------------------------------------------------------------------------------------|
| **Toolsets View** | `toolsets.html`            | Browsing and filtering collections of tools defined as `toolset` kinds. Features a search bar for specific toolsets [internal/server/static/toolsets.html:15-25](). |
| **Tools View** | `tools.html`               | Detailed inspection of all available tools, including parameter forms and execution interface [internal/server/static/tools.html:1-38](). |
| **Index**     | `index.html`                | Landing page providing navigation and introductory instructions [internal/server/static/index.html:1-24](). |

### Styling and Layout

The interface uses a flexible, multi-pane layout defined in `style.css` [internal/server/static/css/style.css:1-323]() (partial shown).

- **Navigation**: A global sidebar (`.left-nav`) provides access to Tools and Toolsets [internal/server/static/js/navbar.js:20-61]().
- **Secondary Panel**: A resizable panel (`.second-nav`) lists available items (tools or toolsets) [internal/server/static/css/style.css:82-96]().
- **Resizing**: The `resize.js` module implements a draggable handle between the navigation and content areas, saving the user's preferred width to `localStorage` [internal/server/static/js/resize.js:15-116]().

Sources: [internal/server/static/css/style.css:1-323](), [internal/server/static/js/navbar.js:20-61](), [internal/server/static/js/resize.js:15-116]()

## JavaScript Modules

The UI uses modular JavaScript to handle dynamic content rendering, tool execution, authentication, and utilities.

### `loadTools.js`

Responsible for discovering tools via the MCP protocol. It sends a `tools/list` JSON-RPC request to `/mcp` or `/mcp/{toolset}` [internal/server/static/js/loadTools.js:27-54]().

- Sends POST requests with header `"MCP-Protocol-Version": "2025-11-25"`.
- Parses the response JSON to render a list of tool buttons.
- Handles error states and empty lists.
- Extracts tool metadata such as required auth services from `_meta` fields.
- Maps `inputSchema.properties` to UI parameter controls, handling types like string, number, boolean, and array.

The module also handles user interaction for selecting a tool and displaying detailed parameter inputs for execution.

Sources: [internal/server/static/js/loadTools.js:1-174]()

### `runTool.js`

Handles the execution lifecycle of a tool by invoking the MCP `tools/call` method asynchronously [internal/server/static/js/runTool.js:18-118]().

- Maps form input values to typed JSON parameters, converting booleans, numbers, and arrays accordingly.
- Supports parsing arrays from JSON strings and validates element types.
- Sends a POST request with proper MCP headers to `/mcp` with the tool name and arguments.
- Displays the results or error messages in a textarea.
- Supports pretty-printing JSON responses.

This module couples closely with the UI form elements generated by `loadTools.js` to enable running tools interactively.

Sources: [internal/server/static/js/runTool.js:1-186]()

### `auth.js`

Provides UI components and logic to handle authentication token injection for tools that require authorization.

- Integrates with Google Identity Services (GIS) client library to render "Sign in with Google" buttons [internal/server/static/js/auth.js:23-67]().
- Handles Google OAuth credential responses and automatically inserts the ID token into the tool invocation request headers.
- Provides a reusable function to create Google authentication UI components linked to specific auth service profiles.
- Supports toggling auth UI detail views and client ID inputs.

This helps seamlessly handle tokens for authenticated tool invocations in the Web UI.

Sources: [internal/server/static/js/auth.js:1-113]()

### Additional Supporting Modules

- **`sanitize.js`**: Utility for safely escaping HTML entities to prevent XSS when rendering dynamic tool descriptions or error outputs [internal/server/static/js/sanitize.js:36-43]().
- **`navbar.js`**: Renders the main navigation sidebar linking to Tools and Toolsets views [internal/server/static/js/navbar.js:20-61]().
- **`mainContent.js`**: Manages content displayed in the main content area for each view (toolsets, tools, homepage) [internal/server/static/index.html:20-20]().

Sources: [internal/server/static/js/sanitize.js:1-43](), [internal/server/static/js/navbar.js:20-61](), [internal/server/static/index.html:20-20]()

## Execution Data Flow

When a user executes a tool, the data flows from the browser UI through multiple layers to the tool implementation and back.

**Tool Execution Logic Trace**

```mermaid
sequenceDiagram
    participant User
    participant JS as runTool.js
    participant Router as internal/server/server.go
    participant MCP as internal/server/mcp
    participant Tool as internal/tools/Tool

    User->>JS: Clicks "Run"
    JS->>JS: parseArrayParameter() / Type Conversion
    JS->>Router: POST /mcp (JSON-RPC: tools/call)
    Router->>MCP: Handle Tool Call Request
    MCP->>Tool: Execute with typed arguments
    Tool-->>Router: Tool Response (text/json)
    Router-->>JS: HTTP 200 (JSON-RPC Result)
    JS->>User: displayResults() in responseArea
```

Sources: [internal/server/static/js/runTool.js:82-118](), [internal/server/static/js/runTool.js:128-156](), [internal/server/static/js/runTool.js:161-186]()

## Utilities and Supporting Features

- **Panel Resizing**: The secondary navigation panel is resizable. The resize handle triggers mouse events that dynamically change the panel width, persisting the setting in `localStorage` [internal/server/static/js/resize.js:15-116]().

- **Parameterized Forms**: The UI dynamically builds input forms for tool parameters according to their JSON schema types, including text inputs, number inputs, checkboxes, and textareas for arrays [internal/server/static/js/toolDisplay.js:22-145]().

- **Request Header Editing**: The UI includes a modal editor for HTTP request headers associated with specific tools, useful for injecting tokens or other auth info inline [internal/server/static/js/toolDisplay.js:156-178]().

- **Google Auth Flow Details**: The auth.js module also manages the client ID input UI for Google OAuth, enforces setting the authorized origins on the Google Cloud Console, and handles error states during sign-in initialization.

## Summary

The Toolbox Web UI provides a self-contained, embedded interface for browsing, exploring, and executing tools managed by the MCP Toolbox server. It leverages modern web technologies and the MCP JSON-RPC protocol to offer a responsive and interactive user experience. Authentication flows seamlessly integrate Google OAuth tokens into tool invocations. The UI is organized into key pages for toolsets and tools, and supports dynamic parameter forms, detailed results rendering, and user preference persistence.

---

Sources:  
- [internal/server/config.go:40-90]()  
- [UPGRADING.md:28-33]()  
- [internal/server/static/toolsets.html:1-45]()  
- [internal/server/static/tools.html:1-38]()  
- [internal/server/static/index.html:1-24]()  
- [internal/server/static/css/style.css:1-323]()  
- [internal/server/static/js/loadTools.js:1-174]()  
- [internal/server/static/js/runTool.js:1-186]()  
- [internal/server/static/js/auth.js:1-113]()  
- [internal/server/static/js/navbar.js:20-61]()  
- [internal/server/static/js/resize.js:15-116]()  
- [internal/server/static/js/sanitize.js:1-43]()  
- [internal/server/static/js/toolDisplay.js:22-178]()  
- [internal/server/static/index.html:20-20]()

---

# Page: Telemetry & Observability

# Telemetry & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/integration.cloudbuild.yaml](.ci/integration.cloudbuild.yaml)
- [.ci/test_with_coverage.sh](.ci/test_with_coverage.sh)
- [.golangci.yaml](.golangci.yaml)
- [.hugo/layouts/shortcodes/production-security-warning.html](.hugo/layouts/shortcodes/production-security-warning.html)
- [cmd/internal/flags.go](cmd/internal/flags.go)
- [cmd/internal/serve/command.go](cmd/internal/serve/command.go)
- [cmd/root.go](cmd/root.go)
- [cmd/root_test.go](cmd/root_test.go)
- [docs/en/documentation/deploy-to/_index.md](docs/en/documentation/deploy-to/_index.md)
- [docs/en/documentation/monitoring/_index.md](docs/en/documentation/monitoring/_index.md)
- [docs/en/documentation/monitoring/sql_commenter.md](docs/en/documentation/monitoring/sql_commenter.md)
- [docs/en/documentation/monitoring/telemetry/index.md](docs/en/documentation/monitoring/telemetry/index.md)
- [docs/en/integrations/bigquery/prebuilt-configs/bigquery.md](docs/en/integrations/bigquery/prebuilt-configs/bigquery.md)
- [docs/en/integrations/bigquery/source.md](docs/en/integrations/bigquery/source.md)
- [docs/en/integrations/bigtable/prebuilt-configs/_index.md](docs/en/integrations/bigtable/prebuilt-configs/_index.md)
- [docs/en/integrations/bigtable/prebuilt-configs/bigtable.md](docs/en/integrations/bigtable/prebuilt-configs/bigtable.md)
- [docs/en/reference/faq.md](docs/en/reference/faq.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/log/handler.go](internal/log/handler.go)
- [internal/log/log.go](internal/log/log.go)
- [internal/log/log_test.go](internal/log/log_test.go)
- [internal/log/logger.go](internal/log/logger.go)
- [internal/prebuiltconfigs/prebuiltconfigs_test.go](internal/prebuiltconfigs/prebuiltconfigs_test.go)
- [internal/prebuiltconfigs/tools/bigquery.yaml](internal/prebuiltconfigs/tools/bigquery.yaml)
- [internal/prebuiltconfigs/tools/bigtable.yaml](internal/prebuiltconfigs/tools/bigtable.yaml)
- [internal/server/config.go](internal/server/config.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/sources/bigquery/bigquery.go](internal/sources/bigquery/bigquery.go)
- [internal/sources/bigquery/bigquery_test.go](internal/sources/bigquery/bigquery_test.go)
- [internal/sources/sqlcommenter/sqlcommenter.go](internal/sources/sqlcommenter/sqlcommenter.go)
- [internal/sources/sqlcommenter/sqlcommenter_test.go](internal/sources/sqlcommenter/sqlcommenter_test.go)
- [internal/telemetry/telemetry.go](internal/telemetry/telemetry.go)
- [internal/testutils/testutils.go](internal/testutils/testutils.go)
- [tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go](tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go)

</details>



MCP Toolbox integrates OpenTelemetry (OTel) to provide comprehensive observability into the server's lifecycle, including configuration loading, source initialization, and tool execution. The system supports exporting traces and metrics to both standard OTLP collectors and Google Cloud Operations (formerly Stackdriver).

This page details the implementation, data flow, key functions, and configuration flags related to telemetry and observability.

## Instrumentation Architecture

Telemetry is initialized during server startup and embedded into `context.Context` so all internal components share a consistent tracer and meter. The observability framework captures spans for critical operations such as source connections, tool invocations, and dynamic reloads.

### Data Flow & Component Mapping

The following diagram illustrates how telemetry flows from high-level user actions through server components into the OpenTelemetry SDK and outbound exporters.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User CLI Flags"]
        B["Tool Invocation"]
        C["Source Connection"]
        D["MCP Session"]
    end

    subgraph "Code Entity Space"
        E["internal/telemetry.SetupOTel()"]
        F["internal/telemetry.Instrumentation"]
        G["internal/server.Server"]
        H["internal/server.PrimitiveManager"]
        I["OTLP Exporter"]
        J["Google Cloud Operations Exporter"]
    end

    A -->|"Configures"| E
    E -->|"Creates instrumentation"| F
    G -->|"Uses instrumentation"| F
    H -->|"Starts spans for sources & tools"| F
    F -->|"Exports traces and metrics"| I
    F -->|"Exports traces and metrics"| J
    B -->|"Traced by server & tools via spans"| G
    C -->|"Traced by PrimitiveManager spans"| H
    D -->|"Emits metrics via instrumentation"| F
```

Sources: [internal/telemetry/telemetry.go:38-91](), [internal/server/server.go:121-133](), [internal/server/config.go:70-77]()

## Setup & Configuration

Telemetry is primarily configured through CLI flags passed to the server startup. These flags populate `ServerConfig` fields which are consumed by `telemetry.SetupOTel` during initialization.

### Available CLI Flags for Telemetry

| Flag | Description | Code Reference |
|-------|-------------|---------------|
| `--telemetry-gcp` | Enable Google Cloud Operations exporter for traces and metrics. | [internal/server/config.go:76-78]() |
| `--telemetry-otlp <url>` | OTLP collector endpoint URL for exporting traces and metrics (HTTP). | [internal/server/config.go:77-78]() |
| `--telemetry-service-name <name>` | Override `service.name` attribute in OTel resource (defaults to "toolbox"). | [internal/server/config.go:80-81]() |
| `--telemetry-gcp-project <project>` | Google Cloud project ID used for telemetry exports. | [internal/server/config.go:79-80]() |
| `--sql-commenter` | Enable SQLCommenter metadata comments for queries for attribution. | [internal/server/config.go:82-83]() |

These flags are registered and defined in the server configuration struct `ServerConfig` fields [internal/server/config.go:40-115]() and wired into the root command flags in `cmd/root.go`.

### Initialization of Telemetry Providers

The core function `SetupOTel` (in `internal/telemetry/telemetry.go`) initializes OpenTelemetry tracing and metrics pipelines based on the server config:

- If `telemetryGCP` is true, the Google Cloud Trace and Metrics exporters are created (`texporter`, `mexporter`) from [googleapis/opentelemetry-operations-go](https://github.com/GoogleCloudPlatform/opentelemetry-operations-go).
- If `telemetryOTLP` is set, OTLP HTTP exporters are instantiated via `otlptracehttp` and `otlpmetrichttp` to send raw traces and metrics to the collector endpoint.
- The installed exporters are combined in a multi-exporter and set as the global tracer and metric providers.
- The service name attribute (`resource.ServiceName`) is set from the config with fallback `"toolbox"`.

This setup allows flexible integration with both proprietary GCP telemetry backends and standard OTLP interfaces.

Sources: [internal/telemetry/telemetry.go:118-170](), [internal/server/config.go:40-115]()

## Trace Spans & Context Propagation

The MCP Toolbox runtime uses a dedicated instrumentation type (`Instrumentation`) that wraps OpenTelemetry's tracer and meter objects. This is embedded into the `context.Context` that is propagated throughout server execution paths.

### Key Spans and Their Usage

| Span Name | Purpose | Implementation Location |
|---------|---------|-------------------------|
| `toolbox/server/init` | Overall server startup and config initialization. | [internal/server/server.go:121-133]() |
| `toolbox/server/source/init` | Initialization of each individual data source. | [internal/server/server.go:145-176]() |
| `toolbox/server/tool/init` | Initialization of tool instances. | [internal/server/server.go:180-190]() |
| `toolbox/server/tool/invoke` | Entire execution lifecycle of a tool invocation. | [internal/tools/tool.go:215-240 (used)](not shown explicitly but integration suggested) |
| `toolbox/server/reload` | Configuration reload triggered by file watchers. | [cmd/root.go:169-173]() |

The server and primitive managers use these spans to trace events such as source initializes and tool invocations. For example, `InitializeConfigs` creates `toolbox/server/source/init` spans when loading each source, tagging attributes like source type and name.

"Tool Invocation Trace Path"
```mermaid
sequenceDiagram
    participant CLI as "cmd.run"
    participant SRV as "internal/server.Server"
    participant PRIM as "internal/server.InitializeConfigs"
    participant TOOL as "internal/tools.Tool"

    CLI->>CLI: SetupOTel(ctx)
    CLI->>SRV: Start(ctx)
    SRV->>PRIM: Start Span "toolbox/server/init"
    PRIM->>PRIM: Start Span "toolbox/server/source/init"
    PRIM-->>SRV: Ready
    SRV->>TOOL: Invoke(ctx, params)
    TOOL->>TOOL: Start Span "toolbox/server/tool/invoke"
    TOOL-->>SRV: Result
```

Context propagation is seamless over MCP sessions (including stdio transport), enabling distributed trace correlation with clients.

Sources: [internal/server/server.go:110-190](), [cmd/root.go:156-181](), [internal/telemetry/telemetry.go:86-130]()

## Metrics

The observability instrumentation exports standard runtime and custom metrics via OpenTelemetry metrics API.

### Metric Histogram Buckets

Duration metrics use predefined histogram buckets that match MCP semantic conventions, optimized for tool and session operations granularity.

- Bucket bounds (seconds):

  `[0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 30, 60, 120, 300]`

These buckets are applied for histograms such as:

- `mcp.server.operation.duration`
- `mcp.server.session.duration`
- `tool.execution.duration`

This bucket configuration improves precision for short-lived spans and long-running operations alike.

Sources: [internal/telemetry/telemetry.go:171-183]()

## Logging Integration

The server supports structured logging designed for rich interaction with OpenTelemetry traces and Google Cloud Logging.

### Structured Logger

Enabled via the `--logging-format=json` flag, the structured logger outputs log records in Google Cloud LogEntry format and correlates with traces by automatically embedding:

- `trace_id` matching the current OpenTelemetry trace context.
- `span_id` for the active span.
- The log `severity` mapped from Go's `slog` levels.
- The original log message under the `message` key.
- Log source location metadata under `logging.googleapis.com/sourceLocation`.

| slog Key | Cloud Logging Field | Implementation Reference |
| -------- | ------------------- | ------------------------ |
| `level`  | `severity`          | [internal/log/log.go:147-153]() |
| `msg`    | `message`           | [internal/log/log.go:154-158]() |
| `time`   | `timestamp`         | [internal/log/log.go:164-168]() |
| `source` | `logging.googleapis.com/sourceLocation` | [internal/log/log.go:159-163]() |

The logger is retrieved and configured during server setup (via the `util.LoggerFromContext` and `util.WithLogger` helper functions) and is integrated into request handling middleware.

This integration enables seamless log-to-trace correlation in production environments, especially when exporting telemetry to Google Cloud.

Sources: [internal/log/log.go:135-187, 219-236](), [internal/server/server.go:135-140]()

## SQLCommenter Support

When the `--sql-commenter` flag is enabled, SQL statements generated by tools are annotated with SQLCommenter standard formatted comments containing metadata such as:

- Source Name
- Tool Name and version
- Invocation/Session IDs

This metadata facilitates query attribution in database logs, enabling DBAs and developers to track the origin of SQL queries issued by the toolbox.

Instrumentation components in sources append these SQLCommenter comments as part of statement execution.

For example, the BigQuery source (`internal/sources/bigquery`) supports an `SQLCommenter` boolean configuration to control this feature per source.

Sources: [internal/server/config.go:78-83](), [internal/sources/bigquery/bigquery.go:90-181]() 

---

This telemetry framework offers layered observability for MCP Toolbox, combining flexible trace and metric exporting, span context management, SQL attribution, and structured logging to support monitoring and debugging in cloud and hybrid deployments.

# Summary Diagram: Telemetry System to Code Entity Map

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["User CLI Flags (--telemetry-gcp, --telemetry-otlp, etc)"]
        ToolInvoke["Tool Invocation (REST, MCP)"]
        SourceInit["Source Initialization"]
        Reload["Config Reload (Dynamic)"]
    end

    subgraph "Code Entity Space"
        SetupOTel["internal/telemetry.SetupOTel()"]
        Instrumentation["internal/telemetry.Instrumentation"]
        Server["internal/server.Server"]
        PrimitiveMgr["internal/server.PrimitiveManager"]
        RootCmd["cmd/root.go"]
        LogPkg["internal/log (StructuredLogger)"]
        SQLCommenter["internal/sources/sqlcommenter"]

        SetupOTel --> Instrumentation
        Server --> Instrumentation
        PrimitiveMgr --> Instrumentation
        RootCmd --> SetupOTel
        RootCmd --> Server
        Server --> PrimitiveMgr
        PrimitiveMgr --> SourceInit
        PrimitiveMgr --> ToolInvoke
        ToolInvoke -.-> SQLCommenter
        Server --> LogPkg
        LogPkg --> Instrumentation
    end

    CLI --> RootCmd
    ToolInvoke --> Server
    SourceInit --> PrimitiveMgr
    Reload --> RootCmd
```

Sources: [cmd/root.go:90-130](), [internal/telemetry/telemetry.go:37-171](), [internal/server/server.go:56-193](), [internal/log/log.go:135-187](), [internal/sources/sqlcommenter/sqlcommenter.go:10-60](not shown in detail but context inferred)

# CLI Flags Summary Related to Telemetry & Observability

| Flag | Description | Default / Notes |
|-------|-------------|-----------------|
| `--telemetry-gcp` | Enable Google Cloud Operations trace and metric exporting. | false |
| `--telemetry-otlp <url>` | OTLP collector URL for HTTP-based exporting. | unset |
| `--telemetry-service-name <name>` | Service name recorded for telemetry resource attributes. | "toolbox" |
| `--telemetry-gcp-project <project>` | GCP Project ID for telemetry exporter authentication. | auto-detected if empty |
| `--sql-commenter` | Inject SQLCommenter-style comments into SQL statements. | false |
| `--logging-format` | Set to `json` to enable structured logs for cloud logging integration. | "standard" |

These flags are wired into server startup and affect instrumentation globally.

# References

- [`internal/telemetry/telemetry.go`](internal/telemetry/telemetry.go)
- [`internal/server/server.go`](internal/server/server.go)
- [`internal/server/config.go`](internal/server/config.go)
- [`cmd/root.go`](cmd/root.go)
- [`internal/log/log.go`](internal/log/log.go)
- [`internal/sources/sqlcommenter/sqlcommenter.go`](internal/sources/sqlcommenter/sqlcommenter.go)

---

This completes the LLVM page documenting MCP Toolbox's telemetry and observability integration with OpenTelemetry, exporting features, span management, SQLCommenter support, structured logging, and CLI flags.

---

# Page: Groups, Toolsets & MCP Extensions

# Groups, Toolsets & MCP Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/documentation/configuration/_index.md](docs/en/documentation/configuration/_index.md)
- [docs/en/documentation/configuration/groups/_index.md](docs/en/documentation/configuration/groups/_index.md)
- [docs/en/documentation/configuration/security/_index.md](docs/en/documentation/configuration/security/_index.md)
- [docs/en/documentation/configuration/security/model-armor.md](docs/en/documentation/configuration/security/model-armor.md)
- [docs/en/documentation/configuration/security/read-only.md](docs/en/documentation/configuration/security/read-only.md)
- [docs/en/documentation/configuration/toolsets/_index.md](docs/en/documentation/configuration/toolsets/_index.md)
- [extensions/2026-07-28/README.md](extensions/2026-07-28/README.md)
- [extensions/2026-07-28/groups/schema/schema.ts](extensions/2026-07-28/groups/schema/schema.ts)
- [extensions/2026-07-28/groups/schema/spec.types.ts](extensions/2026-07-28/groups/schema/spec.types.ts)
- [extensions/2026-07-28/groups/specification/groups.md](extensions/2026-07-28/groups/specification/groups.md)
- [extensions/2026-07-28/secureParams/schema/schema.ts](extensions/2026-07-28/secureParams/schema/schema.ts)
- [extensions/2026-07-28/secureParams/schema/spec.types.ts](extensions/2026-07-28/secureParams/schema/spec.types.ts)
- [extensions/2026-07-28/secureParams/specification/secure_params.md](extensions/2026-07-28/secureParams/specification/secure_params.md)
- [extensions/README.md](extensions/README.md)
- [internal/auth/generic/parse_test.go](internal/auth/generic/parse_test.go)
- [internal/auth/google/parse_test.go](internal/auth/google/parse_test.go)
- [internal/group/group.go](internal/group/group.go)
- [internal/group/group_test.go](internal/group/group_test.go)
- [internal/server/mcp/mcp.go](internal/server/mcp/mcp.go)
- [internal/server/mcp/util/util.go](internal/server/mcp/util/util.go)
- [internal/server/mcp/v20260728/extensions.go](internal/server/mcp/v20260728/extensions.go)
- [internal/server/mcp/v20260728/extensions_test.go](internal/server/mcp/v20260728/extensions_test.go)
- [internal/server/mcp/v20260728/manifests.go](internal/server/mcp/v20260728/manifests.go)
- [internal/server/mcp/v20260728/manifests_test.go](internal/server/mcp/v20260728/manifests_test.go)
- [internal/server/mcp/v20260728/method.go](internal/server/mcp/v20260728/method.go)
- [internal/server/mcp/v20260728/method_test.go](internal/server/mcp/v20260728/method_test.go)
- [internal/server/mcp/v20260728/types.go](internal/server/mcp/v20260728/types.go)
- [internal/server/primitives/primitives.go](internal/server/primitives/primitives.go)
- [internal/server/primitives/primitives_test.go](internal/server/primitives/primitives_test.go)
- [internal/tools/toolsets.go](internal/tools/toolsets.go)

</details>



This section (2.6) details the implementation and role of **Groups**, **Toolsets**, and **the MCP protocol extensions** in the MCP Toolbox codebase. It focuses on the abstractions implemented in `internal/group`, `internal/tools/toolsets.go`, and the server primitives, as well as the versioned protocol extensions defined under `extensions/2026-07-28`. The page elaborates on how these concepts are integrated for grouping MCP primitives (tools, prompts, resources, resource templates) and how the protocol is extended to expose group-related capabilities and secure parameter handling.

---

## 1. Purpose and Scope

- **Groups and Toolsets** provide a way to organize MCP primitives under named collections, facilitating scoped MCP endpoints and structured introspection.
- While **Toolsets** group only tools, **Groups** are a superset capable of bundling tools, prompts, resources, and resource templates, accompanied by descriptive metadata.
- **MCP Extensions** enrich the protocol with versioned capabilities such as listing groups and separating standard versus secure parameters during invocation.
- This section explains how groups and toolsets are initialized, managed, and surfaced through MCP, along with how MCP extensions like groups and secure parameters are integrated server-side.

---

## 2. Group & Toolset Abstractions

### 2.1 Group Overview

The **Group** abstraction scopes *MCP primitives* such as tools, prompts, resources, and resource templates under a single named collection with optional descriptive metadata. Connecting to an MCP endpoint by group name (e.g., `/mcp/{groupName}`) filters and scopes MCP list operations according to that group.

#### Key functionality:

- Groups can include any combination of tools, prompts, resources, and resource templates.
- A **default group** (with an empty name) includes *all* primitives.
- Groups enforce constraints such as:
  - Unique and valid group names.
  - No UI resources or UI resource templates (those are global, not scoped to groups).
  - Validation of referenced primitives' existence.
- Groups are introspectable over MCP with extension methods `groups/list` and `groups/get`.

The main data structure is `GroupConfig` that represents a configuration for a group, with fields for `Name`, `Description`, and lists for each primitive kind.

Initialization of a group resolves these names into actual MCP primitives (tools, prompts, etc.) and validates references. This is implemented in `internal/group/group.go`.

### 2.2 Toolset Overview

A **Toolset** groups only a collection of tools under a single name. Originally distinct, toolsets now are considered a specialized case of groups with only tools.

- Toolsets are configured via `ToolsetConfig` (in `internal/tools/toolsets.go`) specifying a name and a list of tool names.
- Initialization links the toolset to actual `tools.Tool` instances and maintains fast membership lookup via a `map[string]struct{}`.
- Toolsets expose manifests describing each tool in the collection, resolved dynamically.
- Toolsets have no description metadata, unlike groups.

Toolsets continue to be supported but are parsed as groups internally to unify handling and enable richer features (e.g., including resources and prompts).

---

## 3. Implementation Details

### 3.1 Group Initialization (`internal/group`)

- The **Group** type is the main struct representing a group, created by initializing a `GroupConfig` with known primitives from the `PrimitiveManager`.
- On initialization (`GroupConfig.Initialize()`), it:
  - Validates the group name for allowed characters (alphanumeric, underscore, hyphen).
  - Resolves tool names to actual tool primitives; errors if any tool is missing.
  - Resolves prompt, resource, and resource template names similarly.
  - Denies any UI resources or UI resource templates in groups, enforcing global scope for them.
- The result is a `Group` instance containing slices of each primitive type and the list of tool names for fast lookup.

Multiple groups are maintained in the `PrimitiveManager`, which exposes methods to get groups by name.

Example validation errors cover missing referenced tools/resources or invalid naming.

### 3.2 Toolset Implementation (`internal/tools/toolsets.go`)

- `ToolsetConfig` holds the `Name` and a slice of `ToolNames`.
- `Toolset` embeds `ToolsetConfig` and adds:
  - A slice of pointers to concrete `Tool` structs.
  - A cached manifest (`ToolsetManifest`) built on demand.
  - A map for fast membership `toolNameSet`.
- When initializing a toolset (`ToolsetConfig.Initialize()`):
  - Checks each tool name exists in the master tool map.
  - Populates its `Tools` slice and lookup map.
- The manifest generation (`Toolset.BuildManifest()`):
  - Resolves the source for each tool.
  - Generates a manifest entry per tool including descriptions and parameters.
  - Returns a consolidated manifest for the toolset.
- Naming validation uses a regular expression to enforce allowed names.

### 3.3 Relationship Between Groups and Toolsets

- The **default group** exists implicitly as a nameless group containing all primitives.
- `kind: toolset` documents are parsed and loaded as groups internally (tools-only).
- Groups support additional primitives and descriptive metadata.
- Migration from toolsets to groups is recommended and can be automated with the `migrate` command.

---

## 4. MCP Extensions and Protocol Integration

### 4.1 MCP Protocol Version: 2026-07-28

Located under `internal/server/mcp/v20260728`, this protocol version introduces extension methods to support groups and secure parameters.

### 4.2 Supported MCP Methods

New MCP methods related to groups are registered:

- `groups/list`
- `groups/get`

These methods expose group metadata and the scoped primitives available within groups.

Other extended methods include:

- `tools/list`
- `tools/call`
- `resources/list`
- `resources/templates/list`
- `resources/read`
- `prompts/list`
- `prompts/get`

### 4.3 Secure Parameters Extension

- Introduces separation of **secure parameters** in tool invocation.
- Tools can declare certain parameters as secure; these parameters are managed separately in the `secureInputSchema` and `secureArguments` fields.
- The extension is identified by the URI: `com.google.cloud/toolbox.v1`.
- Clients must declare support for this extension to use the relevant methods successfully.

### 4.4 Extension Detection and Validation

- The server tracks enabled extensions in a global `ServerExtensions` map (`internal/server/mcp/v20260728/extensions.go`).
- Upon request, the server validates that the client supports the required extensions (e.g., the Toolbox extension).
- UI support extension (`io.modelcontextprotocol/ui`) is also supported for MCP Apps.

### 4.5 Data Flow Example on MCP Method Handling

When an MCP request arrives, the server:

1. Parses the MCP version and selects the appropriate protocol handler.
2. Uses the `ProcessMethod` dispatcher to route to the correct handler based on the method (e.g., `groups/list` dispatches to `groupsListHandler`).
3. Retrieves the `Group` from the `PrimitiveManager` by name to scope primitives.
4. Composes the response, applying filtering and extension rules (e.g., secure parameters only sent if the client supports them).
5. Returns the MCP-compliant JSON-RPC response.

This ensures dynamic, version-aware handling of groups and toolsets under MCP.

---

## 5. Data Structures and Key Code Entities

| Concept       | Code Entity / Type                | Description                                              | Location (lines)                      |
|---------------|---------------------------------|----------------------------------------------------------|-------------------------------------|
| Group Config  | `group.GroupConfig`              | User config for a group, with primitive name lists.     | `internal/group/group.go` (~lines 50-150)  |
| Group         | `group.Group`                   | Initialized group with resolved primitives.              | `internal/group/group.go`            |
| Toolset Config| `tools.ToolsetConfig`           | Config for a toolset (list of tools).                    | `internal/tools/toolsets.go:24-27`  |
| Toolset       | `tools.Toolset`                 | Initialized toolset with cached tools and manifest.     | `internal/tools/toolsets.go:29-54`  |
| MCP Extension | `ServerExtensions` (map[string]any) | Enabled MCP protocol extensions on server.               | `internal/server/mcp/v20260728/extensions.go` (lines 34-50) |
| MCP Methods   | Constants `GROUPS_LIST`, etc.   | Supported MCP methods strings.                           | `internal/server/mcp/v20260728/types.go:30-41`  |

---

## 6. Illustrative Diagrams

### 6.1 Natural Language Concepts to Code Entities: Groups & Toolsets

```mermaid
flowchart TD
  NL_Groups["Natural Language: Group"]
  NL_Toolsets["Natural Language: Toolset"]

  CodeGroupConfig["Code: group.GroupConfig"]
  CodeGroup["Code: group.Group"]
  CodeToolsetConfig["Code: tools.ToolsetConfig"]
  CodeToolset["Code: tools.Toolset"]
  CodePrimitiveMgr["Code: primitives.PrimitiveManager"]

  NL_Groups -->|Defines| CodeGroupConfig
  CodeGroupConfig -->|Initialize() validates & resolves| CodeGroup
  CodeGroup -.->|Stored in| CodePrimitiveMgr
  NL_Toolsets -->|Defines| CodeToolsetConfig
  CodeToolsetConfig -->|Initialize() validates & resolves| CodeToolset
  CodeToolset -.->|Toolset treated as group internally| CodePrimitiveMgr

  CodeGroup -- "scopes MCP lists & calls" --> MCP_Endpoint["/mcp/{groupName} endpoint"]
  CodeToolset -- "tools-only subset" --> CodeGroup
```

### 6.2 MCP Protocol & Extension Integration Flow

```mermaid
flowchart TD
  Client["MCP Client"]
  MCPServer["MCP Server (internal/server/mcp)"]
  ProtoV20260728["Protocol v20260728 (internal/server/mcp/v20260728)"]
  PrimitiveMgr["PrimitiveManager (internal/server/primitives/primitives.go)"]
  GroupHandler["groups/list, groups/get handlers"]
  ToolHandler["tools/list, tools/call handlers"]
  ExtManager["ServerExtensions & Extension Validation (extensions.go)"]

  Client -->|MCP request with method| MCPServer
  MCPServer -->|Dispatch by version| ProtoV20260728
  ProtoV20260728 -->|Validate client extensions| ExtManager
  ProtoV20260728 -->|Fetch group by name| PrimitiveMgr
  ProtoV20260728 -->|Invoke method handler| GroupHandler & ToolHandler
  GroupHandler & ToolHandler -->|Return filtered results scoped by Group| MCPServer
  MCPServer -->|MCP response| Client
```

---

## 7. Conclusion

The **Group** and **Toolset** abstractions, combined with the experimental MCP extensions in version `2026-07-28`, provide a powerful mechanism for scoping and introspecting collections of MCP primitives.

- **Groups** are the primary means for scoping collections of multiple primitives with metadata and protocol endpoints.
- **Toolsets** continue as simpler, tools-only subsets but are parsed and handled as groups internally.
- The MCP Toolbox server uses a centralized `PrimitiveManager` to manage primitives and groups, providing thread-safe lookup and validation.
- The MCP `2026-07-28` protocol extension exposes new methods to support introspection and querying of groups and secures parameters for runtime restrictions.
- Clients and servers negotiate extensions to enable enhanced features like secure parameter handling and UI capabilities.

This design ensures scalable, manageable, and extensible scoping of MCP primitives for both server maintainers and clients.

---

## Sources

- `internal/group/group.go` (group initialization and validation)  
- `internal/group/group_test.go` (group initialization tests and validation)  
- `internal/tools/toolsets.go` (toolset configuration, initialization, and manifest generation)  
- `internal/server/mcp/v20260728/method.go` (MCP request processing and method routing including group-related methods)  
- `internal/server/mcp/v20260728/extensions.go` (MCP extension management)  
- `internal/server/mcp/v20260728/types.go` (MCP method constants, meta fields, capabilities)  
- `internal/server/primitives/primitives.go` (PrimitiveManager holding groups and tools)  
- `docs/en/documentation/configuration/groups/_index.md` (Group specification and validation rules)  
- `extensions/2026-07-28/README.md` (Extension descriptions and capabilities)

---

# Page: Sources — Data Connectors

# Sources — Data Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/internal/config_test.go](cmd/internal/config_test.go)
- [cmd/internal/imports.go](cmd/internal/imports.go)
- [docs/KNOWLEDGE_CATALOG_README.md](docs/KNOWLEDGE_CATALOG_README.md)
- [docs/en/integrations/knowledge-catalog/prebuilt-configs/knowledge-catalog.md](docs/en/integrations/knowledge-catalog/prebuilt-configs/knowledge-catalog.md)
- [docs/en/integrations/knowledge-catalog/source.md](docs/en/integrations/knowledge-catalog/source.md)
- [docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-create-data-product.md](docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-create-data-product.md)
- [docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-get-data-product.md](docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-get-data-product.md)
- [docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-list-data-products.md](docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-list-data-products.md)
- [internal/prebuiltconfigs/tools/dataplex.yaml](internal/prebuiltconfigs/tools/dataplex.yaml)
- [internal/sources/alloydbpg/alloydb_pg.go](internal/sources/alloydbpg/alloydb_pg.go)
- [internal/sources/alloydbpg/alloydb_pg_test.go](internal/sources/alloydbpg/alloydb_pg_test.go)
- [internal/sources/cloudsqlmssql/cloud_sql_mssql.go](internal/sources/cloudsqlmssql/cloud_sql_mssql.go)
- [internal/sources/cloudsqlmssql/cloud_sql_mssql_test.go](internal/sources/cloudsqlmssql/cloud_sql_mssql_test.go)
- [internal/sources/cloudsqlmysql/cloud_sql_mysql.go](internal/sources/cloudsqlmysql/cloud_sql_mysql.go)
- [internal/sources/cloudsqlmysql/cloud_sql_mysql_test.go](internal/sources/cloudsqlmysql/cloud_sql_mysql_test.go)
- [internal/sources/cloudsqlpg/cloud_sql_pg.go](internal/sources/cloudsqlpg/cloud_sql_pg.go)
- [internal/sources/cloudsqlpg/cloud_sql_pg_test.go](internal/sources/cloudsqlpg/cloud_sql_pg_test.go)
- [internal/sources/dataplex/dataplex.go](internal/sources/dataplex/dataplex.go)
- [internal/sources/dialect.go](internal/sources/dialect.go)
- [internal/sources/ip_type.go](internal/sources/ip_type.go)
- [internal/sources/mssql/mssql.go](internal/sources/mssql/mssql.go)
- [internal/sources/mssql/mssql_test.go](internal/sources/mssql/mssql_test.go)
- [internal/sources/mysql/mysql.go](internal/sources/mysql/mysql.go)
- [internal/sources/mysql/mysql_test.go](internal/sources/mysql/mysql_test.go)
- [internal/sources/neo4j/neo4j_test.go](internal/sources/neo4j/neo4j_test.go)
- [internal/sources/postgres/postgres.go](internal/sources/postgres/postgres.go)
- [internal/sources/postgres/postgres_test.go](internal/sources/postgres/postgres_test.go)
- [internal/sources/spanner/spanner.go](internal/sources/spanner/spanner.go)
- [internal/sources/spanner/spanner_test.go](internal/sources/spanner/spanner_test.go)
- [internal/sources/sqlite/sqlite.go](internal/sources/sqlite/sqlite.go)
- [internal/sources/tidb/tidb.go](internal/sources/tidb/tidb.go)
- [internal/sources/util.go](internal/sources/util.go)
- [internal/sources/util_test.go](internal/sources/util_test.go)
- [internal/sources/yugabytedb/yugabytedb.go](internal/sources/yugabytedb/yugabytedb.go)
- [internal/tools/dataplex/dataplexcreatedataproduct/dataplexcreatedataproduct.go](internal/tools/dataplex/dataplexcreatedataproduct/dataplexcreatedataproduct.go)
- [internal/tools/dataplex/dataplexgetdataasset/dataplexgetdataasset.go](internal/tools/dataplex/dataplexgetdataasset/dataplexgetdataasset.go)
- [internal/tools/dataplex/dataplexgetdataproduct/dataplexgetdataproduct.go](internal/tools/dataplex/dataplexgetdataproduct/dataplexgetdataproduct.go)
- [internal/tools/dataplex/dataplexgetdataproduct/dataplexgetdataproduct_test.go](internal/tools/dataplex/dataplexgetdataproduct/dataplexgetdataproduct_test.go)
- [internal/tools/dataplex/dataplexlistdataassets/dataplexlistdataassets.go](internal/tools/dataplex/dataplexlistdataassets/dataplexlistdataassets.go)
- [internal/tools/dataplex/dataplexlistdataproducts/dataplexlistdataproducts.go](internal/tools/dataplex/dataplexlistdataproducts/dataplexlistdataproducts.go)
- [tests/dataplex/dataplex_integration_test.go](tests/dataplex/dataplex_integration_test.go)

</details>



The MCP Toolbox utilizes a standardized abstraction layer to connect to a vast array of data backends. By decoupling the connection logic (**Sources**) from the executable actions (**Tools**), the Toolbox allows a single database connection to power multiple specialized tools while maintaining consistent authentication, pooling, and telemetry.

## Source Abstraction & Lifecycle

Every data connector in the Toolbox implements a set of core interfaces that define its configuration and runtime behavior. This modularity allows the server to treat a local SQLite file and a massive BigQuery dataset through a unified management interface.

### Core Interfaces

The system relies on two primary interfaces defined in `internal/sources/sources.go`:

* **`SourceConfig`**: Represents the static configuration of a source (e.g., host, port, credentials). It includes an `Initialize` method that produces a live `Source` object [internal/sources/sources.go:28-32]().
* **`Source`**: Represents an active, initialized connection pool or client. It provides methods to identify its type and access the underlying driver (e.g., `PostgresPool()` or `MySQLPool()`) [internal/sources/sources.go:34-39]().

### Registration Pattern

Sources use a factory registration pattern. Each source package (e.g., `alloydbpg`, `postgres`, `mysql`) contains an `init()` function that registers its `SourceType` and a `newConfig` factory function with the global source registry [internal/sources/alloydbpg/alloydb_pg.go:38-42](), [internal/sources/postgres/postgres.go:39-43](), [internal/sources/mysql/mysql.go:38-42]().

This registration mechanism is centralized via side-effect imports in `cmd/internal/imports.go`, which imports all source packages to ensure their registration on server startup [cmd/internal/imports.go:15-74]().

### Connection Lifecycle

The following diagram illustrates how a raw YAML configuration is transformed into an active database connection within the server's ResourceManager.

```mermaid
%% Diagram: Source Initialization Flow mapping code entities
graph TD
    A["tools.yaml (kind: source)"] -->|Decode| B["SourceConfig (e.g., postgres.Config, alloydbpg.Config)"]
    B -->|Initialize(ctx, tracer)| C["Source (e.g., postgres.Source, alloydbpg.Source)"]
    C -->|Ping| D[("External Backend DB/Service")]
    C -->|Register| E["ResourceManager"]
    E -->|Provide with| F["Tool (ToolConfig uses a Source)"]

    subgraph "Code Entities"
    B
    C
    E
    F
    end
```

**Sources:** [internal/sources/sources.go:28-39](), [internal/sources/postgres/postgres.go:74-90](), [internal/sources/alloydbpg/alloydb_pg.go:38-42](), [cmd/internal/imports.go:15-74]()

---

## Configuration Schema

In the v1.0.0 "flat" configuration format, a source is defined by setting `kind: source`. The `type` field determines which backend driver is utilized.

| Field       | Description                                                                                       |
|-------------|-------------------------------------------------------------------------------------------------|
| `kind`      | Must be `source` to be processed by the configuration loader.                                   |
| `name`      | A unique identifier used by tools to reference this source.                                     |
| `type`      | The specific driver (e.g., `cloud-sql-postgres`, `mysql`, `dataplex`).                          |
| *Other fields* | Backend-specific parameters such as host, port, project, instance, user, password, IP type, etc.|

**Example: PostgreSQL Source**

```yaml
kind: source
name: main_db
type: postgres
host: localhost
port: "5432"
user: "admin"
password: "password123"
database: "inventory"
```

**Sources:** [internal/sources/postgres/postgres.go:53-68](), [cmd/internal/imports.go:15-74]()

---

## Supported Backends

The Toolbox categorizes sources into three main families. Each family shares common connection logic, such as IAM authentication for Google Cloud or standard DSN formats for relational databases.

### 1. Google Cloud Database Sources

These sources leverage Google Cloud's native security and connectivity features, including **Application Default Credentials (ADC)** for IAM-based authentication and the **Cloud SQL Auth Proxy** logic (via Go Dialers). They support multiple IP types (`public`, `private`, `psc`) to direct connections appropriately.

* **Key Backends:** AlloyDB Postgres, Cloud SQL (Postgres, MySQL, SQL Server), Spanner, BigQuery, Bigtable, Firestore, Dataplex, Data Lineage, Database Insights, Cloud GDA, Cloud Monitoring, Serverless Spark, Dataproc, AlloyDB/Cloud SQL Admin.
* **Features:**
  - Automatic IAM principal resolution with `GetIAMPrincipalEmailFromADC` [internal/sources/util.go:~]().
  - Dialers that support IP type selection, e.g., [internal/sources/alloydbpg/alloydb_pg.go:147-164]() shows IP type options and [internal/sources/cloudsqlpg/cloud_sql_pg.go:180-202]() uses Cloud SQL Dialers.
  - Connection pooling built with `pgxpool` (for Postgres-based backends) or `sql.DB` for other databases.
  - Optional `readOnly` flags to enable session-level constraints where supported.
  - SQL commenter integration for query telemetry [internal/sources/sqlcommenter/sqlcommenter.go:~]().

For details, see **[Google Cloud Database Sources](#3.1)**.

### 2. Relational Database Sources (Non-Cloud)

Standard SQL connectors that use traditional connection strings and drivers. These are suitable for on-premises databases, local development, or standard cloud-hosted instances not using specialized IAM proxies.

* **Key Backends:** PostgreSQL, MySQL, MSSQL, Oracle, SQLite, MariaDB, TiDB, OceanBase, YugabyteDB, SingleStore, Snowflake, Trino, CockroachDB, MindsDB, Firebird.
* **Features:**
  - Connection strings/URLs built with careful IP address formatting (e.g., `BuildPostgresURL` ensures RFC 3986 bracketed IPv6) [internal/sources/postgres/postgres.go:184-204]().
  - Query execution modes for PostgreSQL, e.g., `simple_protocol` vs `cache_statement`, for driver performance tuning [internal/sources/postgres/postgres.go:185-209]().
  - Connection pooling with `pgxpool.Pool` (Postgres family) or `sql.DB` (MySQL/MSSQL) [internal/sources/postgres/postgres.go:75-90](), [internal/sources/mysql/mysql.go:69-85](), [internal/sources/cloudsqlmssql/cloud_sql_mssql.go:40-108]().
  - SQL commenter integration at query time.

For connection string formats and dialect handling, see **[Relational Database Sources (Non-Cloud)](#3.2)**.

### 3. NoSQL, Graph & Specialized Sources

Connectors for non-relational data models, specialized analytics platforms, and protocol proxies.

* **Key Backends:** MongoDB, Redis, Valkey, Cassandra/ScyllaDB, Couchbase, Neo4j, FalkorDB, Dgraph, Elasticsearch, ClickHouse, Looker, HTTP, Cloud Storage, ArcadeDB, and other non-relational sources.
* **Features:**
  - May provide custom client libraries.
  - Usually do not use SQL connection pooling, but maintain their own connection management.
  - Frequently support specialized query languages (e.g., Cypher for Neo4j, CQL for Cassandra).

For details, see **[NoSQL, Graph & Specialized Sources](#3.3)**.

---

## IP Types and Connection Pooling

Several Google Cloud sources use an IP type abstraction (`public`, `private`, `psc`) to select how the TCP connection is established (direct public address, private VPC IP, or Private Service Connect). This affects how the dialers are configured.

Example from AlloyDB Postgres source connection options:

```go
switch strings.ToLower(ipType) {
case "private":
	opts = append(opts, alloydbconn.WithDefaultDialOptions(alloydbconn.WithPrivateIP()))
case "public":
	opts = append(opts, alloydbconn.WithDefaultDialOptions(alloydbconn.WithPublicIP()))
case "psc":
	opts = append(opts, alloydbconn.WithDefaultDialOptions(alloydbconn.WithPSC()))
default:
	return nil, fmt.Errorf("invalid ipType %s", ipType)
}
```

Connection pooling is provided via idiomatic Go packages:
- `pgxpool.Pool` for Postgres-compatible sources like AlloyDB, Cloud SQL Postgres, and standard PostgreSQL [internal/sources/alloydbpg/alloydb_pg.go:29-116](), [internal/sources/postgres/postgres.go:29-114]().
- `sql.DB` for MySQL, MSSQL, and similar [internal/sources/mysql/mysql.go:19-111](), [internal/sources/cloudsqlmssql/cloud_sql_mssql.go:19-113]().

Pooling initialization involves:
- Creating an underlying connection string or dialer with appropriate options.
- Applying user agent strings for telemetry.
- Using helper functions like `GetIAMPrincipalEmailFromADC` to support IAM identity-based connections for Google Cloud databases [internal/sources/util.go:~]().

---

## Mapping Natural Language Concepts to Code Entities

```mermaid
%% Diagram bridging natural language to code for Source abstraction
graph TD
    NL1["Source configuration (YAML)"]
    NL2["SourceConfig interface"]
    NL3["Source interface (runtime)"]
    NL4["Registration via init() in source package"]
    NL5["Connection pooling (pgxpool, sql.DB)"]
    NL6["IP type (public, private, psc)"]
    NL7["IAM authentication (ADC, GetIAMPrincipalEmailFromADC)"]

    C1["YAML parsed to concrete Config struct"]
    C2["Config.Initialize(ctx, tracer) → Source instance"]
    C3["Source methods: SourceType(), RunSQL(), ToConfig()"]
    C4["sources.Register(SourceType, newConfig) called in init()"]
    C5["pgxpool.Pool or sql.DB held in Source struct"]
    C6["IPType type and usage in dialers"]
    C7["Internal util function: GetIAMPrincipalEmailFromADC"]

    NL1 --> C1
    C1 --> C2
    C2 --> C3
    C4 --> C2
    NL4 --> C4
    NL5 --> C5
    NL6 --> C6
    NL7 --> C7
```

**Sources:** [internal/sources/alloydbpg/alloydb_pg.go:33-116](), [internal/sources/postgres/postgres.go:34-143](), [internal/sources/util.go:~](), [internal/sources/ip_type.go:~](), [cmd/internal/imports.go:15-74]()

---

## Supported Backend Source Types (High-Level Listing)

| Family                         | Example Source Types                         | Backend Features                        | Details Page       |
|-------------------------------|---------------------------------------------|---------------------------------------|--------------------|
| **Google Cloud Database Sources** | `alloydb-postgres`, `cloud-sql-postgres`, `cloud-sql-mysql`, `cloud-sql-mssql`, `spanner`, `bigquery`, `bigtable`, `firestore`, `dataplex` | IAM + ADC Integration, Cloud IAM Dialers, IP type selection, pooling | See [Google Cloud Database Sources](#3.1) |
| **Relational Database Sources (Non-Cloud)** | `postgres`, `mysql`, `mssql`, `oracle`, `sqlite`, `mariadb`, `tidb`, `snowflake`, `trino` | Standard SQL drivers, connection strings, dialect handling, pooling | See [Relational Database Sources (Non-Cloud)](#3.2) |
| **NoSQL, Graph & Specialized Sources** | `mongodb`, `redis`, `valkey`, `cassandra`, `neo4j`, `elasticsearch`, `clickhouse`, `looker`, `http`, `cloudstorage` | Specialized client libraries, diverse data models, custom APIs | See [NoSQL, Graph & Specialized Sources](#3.3) |

---

## Developer: Adding a New Source

To add a new database backend connector, developers must implement the standardized registration pattern, including configuration, initialization, and runtime source interfaces.

### Steps for Adding a New Source

1. Define a `Config` struct implementing the `SourceConfig` interface including the `Initialize()` method which returns a `Source` instance [internal/sources/postgres/postgres.go:53-90]().

2. Define a `Source` struct implementing the `Source` interface with methods such as `SourceType()`, `RunSQL()`, and `ToConfig()`. The struct typically holds a database connection pool or client [internal/sources/mysql/mysql.go:90-185]().

3. Register the source type and factory function in the package's `init()` function by calling `sources.Register(SourceType, newConfig)` [internal/sources/alloydbpg/alloydb_pg.go:38-42]().

4. Wire the new source package into the core import list via side-effect import in `cmd/internal/imports.go` [cmd/internal/imports.go:15-74]().

5. Use helpers such as `GetIAMPrincipalEmailFromADC` if supporting Google IAM authentication [internal/sources/util.go:~]().

6. Write unit and integration tests, including YAML parsing tests [internal/sources/postgres/postgres_test.go:29-153]().

```mermaid
%% Diagram: Mapping natural language to code for adding new source
graph TD
    NLConfig["SourceConfig interface + YAML schema"]
    NLRuntime["Source interface (active connection)"]
    NLRegister["Register SourceType & Factory in init()"]
    NLWiring["Include package import in imports.go"]

    CConfig["type Config struct {...}\nfunc (c Config) Initialize(...) (Source, error)"]
    CRuntime["type Source struct {...}\nfunc (s Source) RunSQL(...)"]
    CRegister["func init() { sources.Register(SourceType, newConfig) }"]
    CWiring["Add '_ \"pkg/internal/sources/mynewsource\"' in imports.go"]

    NLConfig --> CConfig
    NLRuntime --> CRuntime
    NLRegister --> CRegister
    NLWiring --> CWiring
```

**Sources:** [Adding a New Source or Tool](#11.1), [internal/sources/alloydbpg/alloydb_pg.go:38-42](), [cmd/internal/imports.go:15-74]()

---

# Summary

This page provided a high-level overview of the **Source** abstraction — the MCP Toolbox's method of connecting to external data backends. It covered:

- Core interfaces and lifecycle of Sources
- Registration via import wiring and factory pattern
- Configuration schema and example
- Categorization of supported backend source families
- Key connection features like IP types and IAM authentication
- How to add a new source integration, bridging natural language and code.

For detailed backend-specific information, please refer to the child pages:

- [Google Cloud Database Sources](#3.1)
- [Relational Database Sources (Non-Cloud)](#3.2)
- [NoSQL, Graph & Specialized Sources](#3.3)

---

**Sources:**  
[internal/sources/sources.go:28-39](),  
[internal/sources/alloydbpg/alloydb_pg.go:33-116](),  
[internal/sources/postgres/postgres.go:34-209](),  
[internal/sources/mysql/mysql.go:15-185](),  
[internal/sources/cloudsqlpg/cloud_sql_pg.go:15-203](),  
[internal/sources/cloudsqlmssql/cloud_sql_mssql.go:15-202](),  
[internal/sources/dataplex/dataplex.go:15-217](),  
[cmd/internal/imports.go:15-74](),  
[internal/sources/ip_type.go:~](),  
[internal/sources/util.go:~](),  
[internal/sources/postgres/postgres_test.go:29-153]()

---

# Page: Google Cloud Database Sources

# Google Cloud Database Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.hugo/layouts/shortcodes/list-prebuilt-configs.html](.hugo/layouts/shortcodes/list-prebuilt-configs.html)
- [.hugo/layouts/shortcodes/production-security-warning.html](.hugo/layouts/shortcodes/production-security-warning.html)
- [cmd/internal/config_test.go](cmd/internal/config_test.go)
- [cmd/internal/imports.go](cmd/internal/imports.go)
- [cmd/internal/serve/command.go](cmd/internal/serve/command.go)
- [docs/KNOWLEDGE_CATALOG_README.md](docs/KNOWLEDGE_CATALOG_README.md)
- [docs/en/documentation/deploy-to/_index.md](docs/en/documentation/deploy-to/_index.md)
- [docs/en/documentation/monitoring/_index.md](docs/en/documentation/monitoring/_index.md)
- [docs/en/documentation/monitoring/sql_commenter.md](docs/en/documentation/monitoring/sql_commenter.md)
- [docs/en/documentation/monitoring/telemetry/index.md](docs/en/documentation/monitoring/telemetry/index.md)
- [docs/en/integrations/alloydb-admin/prebuilt-configs/_index.md](docs/en/integrations/alloydb-admin/prebuilt-configs/_index.md)
- [docs/en/integrations/alloydb-admin/prebuilt-configs/alloydb-postgres-admin.md](docs/en/integrations/alloydb-admin/prebuilt-configs/alloydb-postgres-admin.md)
- [docs/en/integrations/alloydb/prebuilt-configs/_index.md](docs/en/integrations/alloydb/prebuilt-configs/_index.md)
- [docs/en/integrations/alloydb/prebuilt-configs/alloydb-postgres.md](docs/en/integrations/alloydb/prebuilt-configs/alloydb-postgres.md)
- [docs/en/integrations/alloydb/source.md](docs/en/integrations/alloydb/source.md)
- [docs/en/integrations/bigquery/prebuilt-configs/_index.md](docs/en/integrations/bigquery/prebuilt-configs/_index.md)
- [docs/en/integrations/bigquery/prebuilt-configs/bigquery.md](docs/en/integrations/bigquery/prebuilt-configs/bigquery.md)
- [docs/en/integrations/bigquery/source.md](docs/en/integrations/bigquery/source.md)
- [docs/en/integrations/cloud-sql-mysql/source.md](docs/en/integrations/cloud-sql-mysql/source.md)
- [docs/en/integrations/cloud-sql-pg/source.md](docs/en/integrations/cloud-sql-pg/source.md)
- [docs/en/integrations/cloud-storage/_index.md](docs/en/integrations/cloud-storage/_index.md)
- [docs/en/integrations/cloud-storage/source.md](docs/en/integrations/cloud-storage/source.md)
- [docs/en/integrations/cloud-storage/tools/_index.md](docs/en/integrations/cloud-storage/tools/_index.md)
- [docs/en/integrations/cloud-storage/tools/cloud-storage-list-objects.md](docs/en/integrations/cloud-storage/tools/cloud-storage-list-objects.md)
- [docs/en/integrations/cloud-storage/tools/cloud-storage-read-object.md](docs/en/integrations/cloud-storage/tools/cloud-storage-read-object.md)
- [docs/en/integrations/cloudmonitoring/prebuilt-configs/alloydb-postgres-observability.md](docs/en/integrations/cloudmonitoring/prebuilt-configs/alloydb-postgres-observability.md)
- [docs/en/integrations/databaseinsights/_index.md](docs/en/integrations/databaseinsights/_index.md)
- [docs/en/integrations/databaseinsights/source.md](docs/en/integrations/databaseinsights/source.md)
- [docs/en/integrations/databaseinsights/tools/_index.md](docs/en/integrations/databaseinsights/tools/_index.md)
- [docs/en/integrations/databaseinsights/tools/databaseinsights-get-advanced-aggregated-query-stats.md](docs/en/integrations/databaseinsights/tools/databaseinsights-get-advanced-aggregated-query-stats.md)
- [docs/en/integrations/databaseinsights/tools/databaseinsights-get-advanced-aggregated-wait-event-stats.md](docs/en/integrations/databaseinsights/tools/databaseinsights-get-advanced-aggregated-wait-event-stats.md)
- [docs/en/integrations/databaseinsights/tools/databaseinsights-get-advanced-time-series-query-stats.md](docs/en/integrations/databaseinsights/tools/databaseinsights-get-advanced-time-series-query-stats.md)
- [docs/en/integrations/databaseinsights/tools/databaseinsights-get-advanced-time-series-wait-event-stats.md](docs/en/integrations/databaseinsights/tools/databaseinsights-get-advanced-time-series-wait-event-stats.md)
- [docs/en/integrations/databaseinsights/tools/databaseinsights-get-index-recommendations.md](docs/en/integrations/databaseinsights/tools/databaseinsights-get-index-recommendations.md)
- [docs/en/integrations/datalineage/_index.md](docs/en/integrations/datalineage/_index.md)
- [docs/en/integrations/datalineage/source.md](docs/en/integrations/datalineage/source.md)
- [docs/en/integrations/datalineage/tools/_index.md](docs/en/integrations/datalineage/tools/_index.md)
- [docs/en/integrations/datalineage/tools/datalineage-search-lineage.md](docs/en/integrations/datalineage/tools/datalineage-search-lineage.md)
- [docs/en/integrations/firestore/tools/firestore-mongodb-execute-mql.md](docs/en/integrations/firestore/tools/firestore-mongodb-execute-mql.md)
- [docs/en/integrations/firestore/tools/firestore-mongodb-get-schema.md](docs/en/integrations/firestore/tools/firestore-mongodb-get-schema.md)
- [docs/en/integrations/knowledge-catalog/prebuilt-configs/knowledge-catalog.md](docs/en/integrations/knowledge-catalog/prebuilt-configs/knowledge-catalog.md)
- [docs/en/integrations/knowledge-catalog/source.md](docs/en/integrations/knowledge-catalog/source.md)
- [docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-create-data-product.md](docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-create-data-product.md)
- [docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-get-data-product.md](docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-get-data-product.md)
- [docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-list-data-products.md](docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-list-data-products.md)
- [docs/en/integrations/mysql/source.md](docs/en/integrations/mysql/source.md)
- [docs/en/integrations/postgres/source.md](docs/en/integrations/postgres/source.md)
- [docs/en/integrations/sqlite/source.md](docs/en/integrations/sqlite/source.md)
- [docs/en/reference/faq.md](docs/en/reference/faq.md)
- [internal/prebuiltconfigs/tools/bigquery.yaml](internal/prebuiltconfigs/tools/bigquery.yaml)
- [internal/prebuiltconfigs/tools/cloud-sql-mssql-admin.yaml](internal/prebuiltconfigs/tools/cloud-sql-mssql-admin.yaml)
- [internal/prebuiltconfigs/tools/cloud-sql-mysql-admin.yaml](internal/prebuiltconfigs/tools/cloud-sql-mysql-admin.yaml)
- [internal/prebuiltconfigs/tools/cloud-sql-postgres-admin.yaml](internal/prebuiltconfigs/tools/cloud-sql-postgres-admin.yaml)
- [internal/prebuiltconfigs/tools/dataplex.yaml](internal/prebuiltconfigs/tools/dataplex.yaml)
- [internal/sources/bigquery/bigquery.go](internal/sources/bigquery/bigquery.go)
- [internal/sources/bigquery/bigquery_test.go](internal/sources/bigquery/bigquery_test.go)
- [internal/sources/cloudsqladmin/cloud_sql_admin.go](internal/sources/cloudsqladmin/cloud_sql_admin.go)
- [internal/sources/cloudstorage/cloudstorage.go](internal/sources/cloudstorage/cloudstorage.go)
- [internal/sources/cloudstorage/cloudstorage_test.go](internal/sources/cloudstorage/cloudstorage_test.go)
- [internal/sources/databaseinsights/databaseinsights.go](internal/sources/databaseinsights/databaseinsights.go)
- [internal/sources/databaseinsights/databaseinsights_test.go](internal/sources/databaseinsights/databaseinsights_test.go)
- [internal/sources/datalineage/datalineage.go](internal/sources/datalineage/datalineage.go)
- [internal/sources/datalineage/datalineage_test.go](internal/sources/datalineage/datalineage_test.go)
- [internal/sources/dataplex/dataplex.go](internal/sources/dataplex/dataplex.go)
- [internal/sources/firestore/firestore.go](internal/sources/firestore/firestore.go)
- [internal/sources/firestore/firestore_test.go](internal/sources/firestore/firestore_test.go)
- [internal/sources/sqlcommenter/sqlcommenter.go](internal/sources/sqlcommenter/sqlcommenter.go)
- [internal/sources/sqlcommenter/sqlcommenter_test.go](internal/sources/sqlcommenter/sqlcommenter_test.go)
- [internal/testutils/testutils.go](internal/testutils/testutils.go)
- [internal/tools/cloudstorage/cloudstoragecommon/errors.go](internal/tools/cloudstorage/cloudstoragecommon/errors.go)
- [internal/tools/cloudstorage/cloudstoragecommon/errors_test.go](internal/tools/cloudstorage/cloudstoragecommon/errors_test.go)
- [internal/tools/cloudstorage/cloudstoragelistobjects/cloudstoragelistobjects.go](internal/tools/cloudstorage/cloudstoragelistobjects/cloudstoragelistobjects.go)
- [internal/tools/cloudstorage/cloudstoragelistobjects/cloudstoragelistobjects_test.go](internal/tools/cloudstorage/cloudstoragelistobjects/cloudstoragelistobjects_test.go)
- [internal/tools/cloudstorage/cloudstoragereadobject/cloudstoragereadobject.go](internal/tools/cloudstorage/cloudstoragereadobject/cloudstoragereadobject.go)
- [internal/tools/cloudstorage/cloudstoragereadobject/cloudstoragereadobject_test.go](internal/tools/cloudstorage/cloudstoragereadobject/cloudstoragereadobject_test.go)
- [internal/tools/dataplex/dataplexcreatedataproduct/dataplexcreatedataproduct.go](internal/tools/dataplex/dataplexcreatedataproduct/dataplexcreatedataproduct.go)
- [internal/tools/dataplex/dataplexgetdataasset/dataplexgetdataasset.go](internal/tools/dataplex/dataplexgetdataasset/dataplexgetdataasset.go)
- [internal/tools/dataplex/dataplexgetdataproduct/dataplexgetdataproduct.go](internal/tools/dataplex/dataplexgetdataproduct/dataplexgetdataproduct.go)
- [internal/tools/dataplex/dataplexgetdataproduct/dataplexgetdataproduct_test.go](internal/tools/dataplex/dataplexgetdataproduct/dataplexgetdataproduct_test.go)
- [internal/tools/dataplex/dataplexlistdataassets/dataplexlistdataassets.go](internal/tools/dataplex/dataplexlistdataassets/dataplexlistdataassets.go)
- [internal/tools/dataplex/dataplexlistdataproducts/dataplexlistdataproducts.go](internal/tools/dataplex/dataplexlistdataproducts/dataplexlistdataproducts.go)
- [internal/tools/firestoremongodb/firestoremongodbexecutemql/firestoremongodbexecutemql.go](internal/tools/firestoremongodb/firestoremongodbexecutemql/firestoremongodbexecutemql.go)
- [internal/tools/firestoremongodb/firestoremongodbexecutemql/firestoremongodbexecutemql_test.go](internal/tools/firestoremongodb/firestoremongodbexecutemql/firestoremongodbexecutemql_test.go)
- [internal/tools/firestoremongodb/firestoremongodbgetschema/firestoremongodbgetschema.go](internal/tools/firestoremongodb/firestoremongodbgetschema/firestoremongodbgetschema.go)
- [internal/tools/firestoremongodb/firestoremongodbgetschema/firestoremongodbgetschema_test.go](internal/tools/firestoremongodb/firestoremongodbgetschema/firestoremongodbgetschema_test.go)
- [tests/cloudsql/cloud_sql_restore_backup_test.go](tests/cloudsql/cloud_sql_restore_backup_test.go)
- [tests/cloudstorage/cloud_storage_integration_test.go](tests/cloudstorage/cloud_storage_integration_test.go)
- [tests/datalineage/datalineage_integration_test.go](tests/datalineage/datalineage_integration_test.go)
- [tests/dataplex/dataplex_integration_test.go](tests/dataplex/dataplex_integration_test.go)
- [tests/firestoremongodb/firestore_mongodb_integration_test.go](tests/firestoremongodb/firestore_mongodb_integration_test.go)

</details>



This page documents the Google Cloud database connectors supported by MCP Toolbox. These sources leverage Google Cloud's native IAM-based authentication, specialized connection dialers, and Google Cloud service APIs to provide tools for data exploration, manipulation, administrative tasks, metadata management, and observability.

---

## Architecture Overview

Google Cloud database sources are implemented as Go packages conforming to the `sources.SourceConfig` and `sources.Source` interfaces. These sources abstract connection management (via drivers or APIs), IAM token fetching, and provide typed clients for various Google Cloud services.

Depending on the service type:

- Relational databases (AlloyDB, Cloud SQL PostgreSQL/MySQL/MSSQL) use IAM-authenticated connection dialers (`cloudsqlconn`, `alloydbconn`).
- Analytical and NoSQL sources (BigQuery, Bigtable, Firestore, Spanner) use their respective Google Cloud Go client libraries.
- Metadata and catalog services (Dataplex, Knowledge Catalog, Data Lineage, Database Insights) use generated API clients to interface with rich metadata.
- Serverless Spark and Dataproc integration provide Spark batch/session control via Google Cloud Dataproc clients.
- Administrative APIs for AlloyDB and Cloud SQL leverage the corresponding Google API clients to enable instance and user management with IAM authentication.

---

### High-level Data Flow: Natural Language to Source Code Entities

The following diagram depicts how user requests (e.g., "Query BigQuery") flow through MCP Toolbox, resolving into Google Cloud source implementations via the resource manager and source registry.

```mermaid
graph TD
    NL["Natural Language Request: LLM User Prompt"]

    ServerCore["MCP Toolbox Core\n(internal/router/router.go,\ninternal/tools/tools.go)"]

    SourceBQ["BigQuery Source\n(internal/sources/bigquery/Source)"]
    SourceCSQLPG["Cloud SQL PostgreSQL Source\n(internal/sources/cloudsqlpg/Source)"]
    SourceAlloyDB["AlloyDB PostgreSQL Source\n(internal/sources/alloydbpg/Source)"]
    SourceDataplex["Dataplex Source\n(internal/sources/dataplex/Source)"]
    SourceFirestore["Firestore Source\n(internal/sources/firestore/Source)"]
    SourceCloudSQLAdmin["Cloud SQL Admin Source\n(internal/sources/cloudsqladmin/Source)"]

    GCPAPI_BQ["BigQuery Client\n(cloud.google.com/go/bigquery)"]
    GCPDialerCSQL["Cloud SQL Dialer\n(cloud.google.com/go/cloudsqlconn)"]
    GCPDialerAlloyDB["AlloyDB Dialer\n(cloud.google.com/go/alloydbconn)"]
    GCPAPI_Dataplex["Dataplex API Client\n(cloud.google.com/go/dataplex/apiv1)"]
    GCPAPI_Firestore["Firestore Client\n(cloud.google.com/go/firestore)"]
    GCPAPI_CloudSQLAdmin["Cloud SQL Admin API\n(google.golang.org/api/sqladmin/v1)"]

    NL --> ServerCore
    ServerCore -->|Resolve source by name| SourceBQ
    ServerCore -->|Resolve source by name| SourceCSQLPG
    ServerCore -->|Resolve source by name| SourceAlloyDB
    ServerCore -->|Resolve source by name| SourceDataplex
    ServerCore -->|Resolve source by name| SourceFirestore
    ServerCore -->|Resolve source by name| SourceCloudSQLAdmin

    SourceBQ --> GCPAPI_BQ
    SourceCSQLPG --> GCPDialerCSQL
    SourceAlloyDB --> GCPDialerAlloyDB
    SourceDataplex --> GCPAPI_Dataplex
    SourceFirestore --> GCPAPI_Firestore
    SourceCloudSQLAdmin --> GCPAPI_CloudSQLAdmin
```

**Note:** MCP Toolbox's internal resource manager centrally manages sources and tools, lazy-loading configurations and ensuring proper instrumentation/tracing.

Sources: [internal/sources/bigquery/bigquery.go:70-129](), [internal/sources/cloudsqlpg/cloud_sql_pg.go:40-80](), [internal/sources/alloydbpg/alloydb_pg.go:45-90](), [internal/sources/dataplex/dataplex.go:55-129](), [internal/sources/firestore/firestore.go:49-96](), [internal/sources/cloudsqladmin/cloud_sql_admin.go:40-110]()

---

## BigQuery

BigQuery source integrates closely with Google Cloud's data warehouse:

- Supports standard SQL execution, dry-run validation, forecasting, and conversational analytics.
- Supports multiple write modes:  
  - `allowed`: full read-write  
  - `blocked`: read-only  
  - `protected`: write operations restricted to session temporary datasets
- Authentication options:
  - Application Default Credentials (ADC)
  - Service Account impersonation
  - Client OAuth token passed on tool invocation  
- Can restrict query scope to specific allowed datasets.
- Manages both Go BigQuery client and REST API client to support advanced features.

### Core Implementation Details

- `Config` struct defines YAML/JSON configuration schema for the source, including project, location, scopes, and write mode.  
- `Initialize` method creates BigQuery clients and configures authentication.  
- `Source` struct holds instantiated clients and configuration parameters.

```go
type Config struct {
    Name            string `yaml:"name" validate:"required"`
    Type            string `yaml:"type" validate:"required"`
    Project         string `yaml:"project" validate:"required"`
    Location        string `yaml:"location"`
    ReadOnly        *bool  `yaml:"readOnly,omitempty"`
    WriteMode       string `yaml:"writeMode" validate:"omitempty,oneof=blocked protected allowed"`
    AllowedDatasets StringOrStringSlice `yaml:"allowedDatasets"`
    UseClientOAuth  string `yaml:"useClientOAuth"`
    QuotaProject    string `yaml:"quotaProject"`
    ImpersonateServiceAccount string `yaml:"impersonateServiceAccount"`
    Scopes          StringOrStringSlice `yaml:"scopes"`
    MaxQueryResultRows int `yaml:"maxQueryResultRows"`
    MaximumBytesBilled int64 `yaml:"maximumBytesBilled" validate:"gte=0"`
    APIEndpoint     string `yaml:"apiEndpoint"`
    SQLCommenter    *bool  `yaml:"sqlCommenter"`
}
```

Clients created during initialization:

- `bigqueryapi.Client`: official Go client for BigQuery  
- `bigqueryrestapi.Service`: lower-level REST service client used for dry runs and some advanced API calls.

Sources: [internal/sources/bigquery/bigquery.go:90-181](), [internal/sources/bigquery/bigquery.go:141-160](), [internal/sources/bigquery/bigquery.go:161-189]()

---

## Cloud SQL & AlloyDB (IAM Auth & Dialers)

For relational databases (PostgreSQL, MySQL, MSSQL via Cloud SQL, and AlloyDB Postgres), MCP Toolbox implements sources that:

- Use Google's IAM-based authentication to retrieve token credentials.
- Use native Go dialers for secure connection management without manual SSL key setup.
- Support `ipType` configuration to specify direct connectivity modes (`public`, `private`, `psc`).
- Attempt IAM principal email from ADC credentials if no username/password is supplied to enable passwordless login.

### AlloyDB & Cloud SQL Postgres Dialers

The AlloyDB Postgres source wraps the `alloydbconn` dialer to open secure TLS connections using the instance URI format:

```
projects/{project}/locations/{region}/clusters/{cluster}/instances/{instance}
```

Similarly, Cloud SQL Postgres source uses the `cloudsqlconn` dialer to open connections.

### Typical Lifecycle for Cloud SQL MySQL Source

```mermaid
sequenceDiagram
    participant Tool as Tool Invoker (e.g., mysql-execute-sql)
    participant Source as Cloud SQL MySQL Source
    participant Dialer as cloudsqlconn Dialer
    participant SQLDriver as go-sql-driver/mysql

    Tool->>Source: Initialize(context)
    Source->>Source: Determine username (load IAM principal) if empty
    Source->>Dialer: Create Dialer with instance and IAM token
    Source->>SQLDriver: Open sql.DB with dialer
    SQLDriver->>Dialer: Dial connection (IAM authenticated)
    Dialer-->>SQLDriver: TLS connection
    Source-->>Tool: sql.DB connection pool ready
```

Sources: [internal/sources/cloudsqlmysql/cloud_sql_mysql.go:150-242](), [internal/sources/alloydbpg/alloydb_pg.go:150-217]()

---

## Spanner

(Implementation is included in the larger Google Cloud sources but not detailed in this document due to provided file excerpts.)

---

## Firestore

Firestore source provides:

- Initialization of Firestore client with IAM authentication.
- Management of Firebase Rules client for security rules inspection.
- Query construction and execution with capability to enable query analysis via `ExplainOptions`.
- JSON translation of Firestore value types for simplified output.

Key entities:

- `Config`: Holds project, database (optional, defaults to `(default)`).
- `Source`: Wraps Firestore client and Firebase Rules client.
- `BuildQuery` and `ExecuteQuery` methods to prepare and run Firestore queries.

Sources: [internal/sources/firestore/firestore.go:50-145](), [internal/sources/firestore/firestore.go:174-238]()

---

## Dataplex / Knowledge Catalog / Data Lineage

Dataplex source enables rich metadata discovery and governance capabilities:

- Uses `dataplexapi.CatalogClient` and other specialized clients (`DataScanClient`, `DataProductClient`) for metadata operations.
- Supports impersonation, user-defined scopes, and resolves project numbers.
- Implements tools for:
  - Searching and looking up entries and aspect types.
  - Listing and manipulating data products and data assets.
  - Triggering and monitoring metadata enrichment workflows such as data insights, data profiles, discovery, and quality checks.
- Implements long-running operation (LRO) polling mechanisms with exponential backoff to avoid rate-limiting.

```mermaid
graph TD
    DataplexSource["Dataplex Source\n(internal/sources/dataplex/Source)"]
    CatalogClient["CatalogClient\n(cloud.google.com/go/dataplex/apiv1)"]
    DataScanClient["DataScanClient\n(cloud.google.com/go/dataplex/apiv1)"]
    DataProductClient["DataProductClient\n(cloud.google.com/go/dataplex/apiv1)"]
    ProjectsClient["ProjectsClient\n(cloud.google.com/go/resourcemanager/apiv3)"]

    DataplexSource --> CatalogClient
    DataplexSource --> DataScanClient
    DataplexSource --> DataProductClient
    DataplexSource --> ProjectsClient
```

Sources: [internal/sources/dataplex/dataplex.go:55-129](), [tests/dataplex/dataplex_integration_test.go:50-151]()

---

## Database Insights & Data Lineage

These specialized sources build on metadata extraction layers to provide insight and lineage tracking; implementation details and client management follow similar patterns to Dataplex and BigQuery.

---

## Cloud GDA (Gemini Data Analytics)

Cloud GDA acts as a proxy service connecting tool invocations with advanced AI-driven analytics capabilities, often integrating BigQuery context with LLM reasoning, enabling sophisticated data interaction.

---

## Cloud Monitoring

Cloud Monitoring source accesses Google Cloud's operations monitoring stack, usually with supporting clients from `google.golang.org/api/monitoring/v3`.

---

## Serverless Spark & Dataproc

These sources enable orchestration of Apache Spark clusters and jobs on Google Cloud's Dataproc environment:

- Use `BatchControllerClient` and `SessionTemplateControllerClient` for Spark batch and session control.
- Support project and location parameters to scope operations properly.
- Provide tools for job submission, monitoring, and session lifecycle management.

---

## Admin Sources: AlloyDB and Cloud SQL Admin

### AlloyDB Admin

- Provides tools to create clusters, instances, users, list resources, and wait for operations.
- Uses `cloud.google.com/go/alloydb/apiv1` API client.
- Supports IAM-authenticated operations enabling integration with Google Cloud IAM.

### Cloud SQL Admin

- Wraps the SQL Admin API client from `google.golang.org/api/sqladmin/v1`.
- Supports operations such as instance cloning, user creation (IAM and builtin), database creation.
- Honors client OAuth or ADC for authentication.
- Allows explicit user configurations like passwords or IAM user types.

```go
type Source struct {
    Config
    BaseURL string
    Service *sqladmin.Service
}

// GetService creates a new sqladmin.Service either by using client OAuth token or default service
func (s *Source) GetService(ctx context.Context, accessToken string) (*sqladmin.Service, error) {
    if s.UseClientOAuth {
        token := &oauth2.Token{AccessToken: accessToken}
        client := oauth2.NewClient(ctx, oauth2.StaticTokenSource(token))
        return sqladmin.NewService(ctx, option.WithHTTPClient(client))
    }
    return s.Service, nil
}
```

Sources: [internal/sources/cloudsqladmin/cloud_sql_admin.go:50-150]()

---

## Summary Table of Google Cloud Sources

| Source Kind             | Go Package Location                       | Primary Client / Driver / API                         |
|------------------------|-----------------------------------------|-----------------------------------------------------|
| `bigquery`             | `internal/sources/bigquery`              | `cloud.google.com/go/bigquery` + REST API client    |
| `cloud-sql-postgres`   | `internal/sources/cloudsqlpg`             | `jackc/pgx` driver + `cloudsqlconn` dialer          |
| `cloud-sql-mysql`      | `internal/sources/cloudsqlmysql`          | `go-sql-driver/mysql` + `cloudsqlconn` dialer       |
| `cloud-sql-mssql`      | `internal/sources/cloudsqlmssql`          | MSSQL driver + `cloudsqlconn` dialer                 |
| `alloydb-postgres`     | `internal/sources/alloydbpg`              | `jackc/pgx` driver + `alloydbconn` dialer            |
| `firestore`            | `internal/sources/firestore`              | `cloud.google.com/go/firestore` client               |
| `dataplex`             | `internal/sources/dataplex`                | `cloud.google.com/go/dataplex/apiv1` clients         |
| `databaseinsights`     | `internal/sources/databaseinsights`       | Metadata-focused APIs                                 |
| `cloudgda`             | `internal/sources/cloudgda`                | AI Analytics proxy                                   |
| `cloudmonitoring`      | `internal/sources/cloudmonitoring`         | Google Cloud Monitoring client                         |
| `serverless-spark`     | `internal/sources/serverlessspark`         | `cloud.google.com/go/dataproc/v1` Spark/Session APIs |
| `dataproc`             | `internal/sources/dataproc`                 | Dataproc batch and cluster management clients         |
| `alloydb-admin`        | `internal/sources/alloydbadmin`             | `cloud.google.com/go/alloydb/apiv1` admin API client |
| `cloud-sql-admin`      | `internal/sources/cloudsqladmin`            | `google.golang.org/api/sqladmin/v1`                   |

---

# Detailed Interaction Sequence: BigQuery Client Setup

```mermaid
sequenceDiagram
    participant SourceConfig as BigQuery Config
    participant Source as BigQuery Source
    participant TokenProvider as Token Source (ADC or Impersonate)
    participant BigQueryClient as bigqueryapi.Client
    participant RestClient as bigqueryrestapi.Service

    SourceConfig->>Source: Initialize(context)
    Source->>TokenProvider: Authenticate & Fetch Credentials
    TokenProvider-->>Source: OAuth Token
    Source->>BigQueryClient: Create Go Client (with token)
    Source->>RestClient: Create REST Service (with token)
    Source-->>Caller: Ready BigQuery Source with Clients
```

Sources: [internal/sources/bigquery/bigquery.go:141-181]()

---

# IAM Authentication and Dialer Lifecycle: Cloud SQL MySQL Example

```mermaid
sequenceDiagram
    participant Tool as SQL Tool (e.g., mysql-execute-sql)
    participant Source as Cloud SQL MySQL Source
    participant Dialer as cloudsqlconn Dialer
    participant SQLDriver as MySQL Driver

    Tool->>Source: PrepareConnection(ctx)
    Source->>Source: Fetch IAM email if no username provided
    Source->>Dialer: Create Dialer with Instance Params
    Source->>SQLDriver: sql.Open(driverName, dsn with dialer)
    SQLDriver->>Dialer: Dial and establish secure connection
    Dialer-->>SQLDriver: TLS connection
    Source-->>Tool: Return sql.DB connection pool
```

Sources: [internal/sources/cloudsqlmysql/cloud_sql_mysql.go:150-242](), [internal/sources/alloydbpg/alloydb_pg.go:150-217]()

---

# Conclusion

MCP Toolbox integrates deeply with Google Cloud databases and services offering a rich collection of sources and tools for data access, management, metadata discovery, and analytics.

- Sources for relational, NoSQL, columnar, and metadata services provide flexible configuration.
- IAM authentication and native dialers ensure secure, seamless connectivity.
- Tools leverage these sources to expose powerful query, observability, and administration operations.

For more details, please explore each source's package and the corresponding prebuilt configuration manifests for usage examples.

---

Sources:  
- [internal/sources/bigquery/bigquery.go:40-189]()  
- [internal/sources/cloudsqlmysql/cloud_sql_mysql.go:140-242]()  
- [internal/sources/alloydbpg/alloydb_pg.go:150-217]()  
- [internal/sources/dataplex/dataplex.go:55-129]()  
- [internal/sources/firestore/firestore.go:49-238]()  
- [internal/sources/cloudsqladmin/cloud_sql_admin.go:40-150]()  
- [internal/sources/dataproc/dataproc.go (not shown explicitly)]()  
- [internal/sources/serverlessspark/serverless_spark.go (not shown explicitly)]()  
- [internal/prebuiltconfigs/tools/bigquery.yaml]()  
- [internal/prebuiltconfigs/tools/dataplex.yaml]()

---

# Page: Relational Database Sources (Non-Cloud)

# Relational Database Sources (Non-Cloud)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/integrations/singlestore/source.md](docs/en/integrations/singlestore/source.md)
- [docs/en/integrations/singlestore/tools/singlestore-sql.md](docs/en/integrations/singlestore/tools/singlestore-sql.md)
- [internal/prebuiltconfigs/tools/alloydb-omni.yaml](internal/prebuiltconfigs/tools/alloydb-omni.yaml)
- [internal/prebuiltconfigs/tools/dataproc.yaml](internal/prebuiltconfigs/tools/dataproc.yaml)
- [internal/prebuiltconfigs/tools/oracledb.yaml](internal/prebuiltconfigs/tools/oracledb.yaml)
- [internal/sources/alloydbpg/alloydb_pg.go](internal/sources/alloydbpg/alloydb_pg.go)
- [internal/sources/cloudmonitoring/cloud_monitoring.go](internal/sources/cloudmonitoring/cloud_monitoring.go)
- [internal/sources/cloudmonitoring/cloud_monitoring_test.go](internal/sources/cloudmonitoring/cloud_monitoring_test.go)
- [internal/sources/cloudsqlmssql/cloud_sql_mssql.go](internal/sources/cloudsqlmssql/cloud_sql_mssql.go)
- [internal/sources/cloudsqlmysql/cloud_sql_mysql.go](internal/sources/cloudsqlmysql/cloud_sql_mysql.go)
- [internal/sources/cloudsqlpg/cloud_sql_pg.go](internal/sources/cloudsqlpg/cloud_sql_pg.go)
- [internal/sources/mindsdb/mindsdb.go](internal/sources/mindsdb/mindsdb.go)
- [internal/sources/mindsdb/mindsdb_test.go](internal/sources/mindsdb/mindsdb_test.go)
- [internal/sources/mssql/mssql.go](internal/sources/mssql/mssql.go)
- [internal/sources/mysql/mysql.go](internal/sources/mysql/mysql.go)
- [internal/sources/oceanbase/oceanbase.go](internal/sources/oceanbase/oceanbase.go)
- [internal/sources/oracle/oracle.go](internal/sources/oracle/oracle.go)
- [internal/sources/oracle/oracle_test.go](internal/sources/oracle/oracle_test.go)
- [internal/sources/postgres/postgres.go](internal/sources/postgres/postgres.go)
- [internal/sources/singlestore/singlestore.go](internal/sources/singlestore/singlestore.go)
- [internal/sources/singlestore/singlestore_test.go](internal/sources/singlestore/singlestore_test.go)
- [internal/sources/snowflake/snowflake.go](internal/sources/snowflake/snowflake.go)
- [internal/sources/sqlite/sqlite.go](internal/sources/sqlite/sqlite.go)
- [internal/sources/tidb/tidb.go](internal/sources/tidb/tidb.go)
- [internal/sources/trino/trino.go](internal/sources/trino/trino.go)
- [internal/sources/trino/trino_test.go](internal/sources/trino/trino_test.go)
- [internal/sources/util.go](internal/sources/util.go)
- [internal/sources/util_test.go](internal/sources/util_test.go)
- [internal/sources/yugabytedb/yugabytedb.go](internal/sources/yugabytedb/yugabytedb.go)
- [internal/sources/yugabytedb/yugabytedb_test.go](internal/sources/yugabytedb/yugabytedb_test.go)
- [internal/tools/cloudmonitoring/cloudmonitoring.go](internal/tools/cloudmonitoring/cloudmonitoring.go)
- [internal/tools/cloudmonitoring/cloudmonitoring_test.go](internal/tools/cloudmonitoring/cloudmonitoring_test.go)
- [internal/tools/mindsdb/mindsdbexecutesql/mindsdbexecutesql.go](internal/tools/mindsdb/mindsdbexecutesql/mindsdbexecutesql.go)
- [internal/tools/mindsdb/mindsdbsql/mindsdbsql.go](internal/tools/mindsdb/mindsdbsql/mindsdbsql.go)
- [internal/tools/oceanbase/oceanbaseexecutesql/oceanbaseexecutesql.go](internal/tools/oceanbase/oceanbaseexecutesql/oceanbaseexecutesql.go)
- [internal/tools/oceanbase/oceanbaseexecutesql/oceanbaseexecutesql_test.go](internal/tools/oceanbase/oceanbaseexecutesql/oceanbaseexecutesql_test.go)
- [internal/tools/oceanbase/oceanbasesql/oceanbasesql.go](internal/tools/oceanbase/oceanbasesql/oceanbasesql.go)
- [internal/tools/oceanbase/oceanbasesql/oceanbasesql_test.go](internal/tools/oceanbase/oceanbasesql/oceanbasesql_test.go)
- [internal/tools/oracle/oracleexecutesql/oracleexecutesql.go](internal/tools/oracle/oracleexecutesql/oracleexecutesql.go)
- [internal/tools/oracle/oracleexecutesql/oracleexecutesql_test.go](internal/tools/oracle/oracleexecutesql/oracleexecutesql_test.go)
- [internal/tools/oracle/oraclesql/oraclesql.go](internal/tools/oracle/oraclesql/oraclesql.go)
- [internal/tools/oracle/oraclesql/oraclesql_test.go](internal/tools/oracle/oraclesql/oraclesql_test.go)
- [internal/tools/redis/redis.go](internal/tools/redis/redis.go)
- [internal/tools/redis/redis_test.go](internal/tools/redis/redis_test.go)
- [internal/tools/singlestore/singlestoreexecutesql/singlestoreexecutesql.go](internal/tools/singlestore/singlestoreexecutesql/singlestoreexecutesql.go)
- [internal/tools/singlestore/singlestoreexecutesql/singlestoreexecutesql_test.go](internal/tools/singlestore/singlestoreexecutesql/singlestoreexecutesql_test.go)
- [internal/tools/singlestore/singlestoresql/singlestoresql.go](internal/tools/singlestore/singlestoresql/singlestoresql.go)
- [internal/tools/singlestore/singlestoresql/singlestoresql_test.go](internal/tools/singlestore/singlestoresql/singlestoresql_test.go)
- [internal/tools/snowflake/snowflakeexecutesql/snowflakeexecutesql.go](internal/tools/snowflake/snowflakeexecutesql/snowflakeexecutesql.go)
- [internal/tools/snowflake/snowflakeexecutesql/snowflakeexecutesql_test.go](internal/tools/snowflake/snowflakeexecutesql/snowflakeexecutesql_test.go)
- [internal/tools/snowflake/snowflakesql/snowflakesql.go](internal/tools/snowflake/snowflakesql/snowflakesql.go)
- [internal/tools/snowflake/snowflakesql/snowflakesql_test.go](internal/tools/snowflake/snowflakesql/snowflakesql_test.go)
- [internal/tools/sqlite/sqliteexecutesql/sqliteexecutesql.go](internal/tools/sqlite/sqliteexecutesql/sqliteexecutesql.go)
- [internal/tools/sqlite/sqliteexecutesql/sqliteexecutesql_test.go](internal/tools/sqlite/sqliteexecutesql/sqliteexecutesql_test.go)
- [internal/tools/sqlite/sqlitesql/sqlitesql.go](internal/tools/sqlite/sqlitesql/sqlitesql.go)
- [internal/tools/sqlite/sqlitesql/sqlitesql_test.go](internal/tools/sqlite/sqlitesql/sqlitesql_test.go)
- [internal/tools/trino/trinoexecutesql/trinoexecutesql.go](internal/tools/trino/trinoexecutesql/trinoexecutesql.go)
- [internal/tools/trino/trinosql/trinosql.go](internal/tools/trino/trinosql/trinosql.go)
- [internal/tools/yugabytedbsql/yugabytedbsql.go](internal/tools/yugabytedbsql/yugabytedbsql.go)
- [internal/tools/yugabytedbsql/yugabytedbsql_test.go](internal/tools/yugabytedbsql/yugabytedbsql_test.go)
- [internal/util/orderedmap/orderedmap.go](internal/util/orderedmap/orderedmap.go)
- [internal/util/orderedmap/orderedmap_test.go](internal/util/orderedmap/orderedmap_test.go)
- [tests/alloydbomni/alloydb_omni_integration_test.go](tests/alloydbomni/alloydb_omni_integration_test.go)
- [tests/cloudmonitoring/cloud_monitoring_integration_test.go](tests/cloudmonitoring/cloud_monitoring_integration_test.go)
- [tests/mindsdb/mindsdb_integration_test.go](tests/mindsdb/mindsdb_integration_test.go)
- [tests/oracle/oracle_integration_test.go](tests/oracle/oracle_integration_test.go)
- [tests/singlestore/singlestore_integration_test.go](tests/singlestore/singlestore_integration_test.go)
- [tests/snowflake/snowflake_integration_test.go](tests/snowflake/snowflake_integration_test.go)

</details>



This page documents the configuration and implementation of relational database connectors that do not rely on Google Cloud-specific connection dialers (such as Cloud SQL Connectors). These sources utilize standard network protocols (TCP/IP) and connection strings to interface with various SQL dialects including PostgreSQL, MySQL, MSSQL, Oracle, SQLite, MariaDB, TiDB, OceanBase, YugabyteDB, SingleStore, Snowflake, Trino, CockroachDB, MindsDB, and Firebird.

---

## Architecture Overview

The toolbox employs a standardized `Source` abstraction to encapsulate database connectivity and query execution. Each relational database source typically wraps either:

- A `*sql.DB` instance from Go's standard database/sql package, or
- A PostgreSQL-specific `*pgxpool.Pool` for enhanced PostgreSQL support.

This abstraction provides consistent methods such as `RunSQL` to execute queries with parameter interpolation and result normalization. Additionally, configuration options such as IP type settings allow flexible connectivity options including public, private, and Private Service Connect (PSC) network modes.

### Key Concepts

- **SourceConfig Interface:** Configuration struct defining connection parameters, dialect-specific options, and initialization logic.
- **Source Interface:** Runtime abstraction exposing methods like `RunSQL` and connection pool access.
- **IPType:** Specifies connection network type (e.g., `public`, `private`, `psc`) to select dialing strategy.
- **SQL Commenter:** Optional integration that prepends diagnostic comments to SQL queries for observability.

### Data Flow: Natural Language to SQL Execution

```mermaid
graph TD
  subgraph "Natural Language Space"
    LLM["LLM / Agent"] -- "mcp.callTool('my-sql-tool', {...})" --> MCP["MCP Server"]
  end

  subgraph "Code Entity Space (internal/server)"
    MCP --> RM["ResourceManager"]
    RM --> Tool["Tool (e.g., mysql-execute-sql)"]
  end

  subgraph "Source Layer (internal/sources)"
    Tool -- "RunSQL(ctx, stmt, params)" --> Source["mysql.Source / postgres.Source / ..."]
    Source -- "Database Pool Access" --> Pool["*sql.DB or *pgxpool.Pool"]
  end

  subgraph "External DB"
    Pool -- "TCP / IP Connection" --> DB["Relational Database Server"]
  end
```

Sources: [internal/sources/mysql/mysql.go:131-182](), [internal/sources/postgres/postgres.go:116-143](), [internal/sources/alloydbpg/alloydb_pg.go:118-144]()

---

## PostgreSQL

The PostgreSQL source leverages the `pgx` package (`pgx/v5`) for connection pooling and PostgreSQL-specific features.

| Configuration Field | Description | Required |
| -- | -- | -- |
| `host` | Database hostname or IP address | Yes |
| `port` | Database port, e.g., 5432 | Yes |
| `user` | User name for connection | Yes |
| `password` | Connection password | Yes |
| `database` | Target database name | Yes |
| `queryExecMode` | Query execution mode (`cache_statement`, `cache_describe`, `describe_exec`, `exec`, `simple_protocol`) | No |
| `queryParams` | Map of additional connection parameters for the DSN | No |
| `connectTimeout` | Connection timeout in seconds | No |
| `sqlCommenter` | Enables SQL comment injection if true | No |

### Implementation Details

- `Config.Initialize` creates a connection pool with `initPostgresConnectionPool` that builds a PostgreSQL connection URI supporting IPv6 hosts (wrapped in brackets) [internal/sources/postgres/postgres.go:74-90, 183-203]().
- `RunSQL` executes the query with SQL commenting if enabled, parses results into an ordered map preserving column order, and normalizes PostgreSQL UUID types to strings [internal/sources/postgres/postgres.go:116-143]().

Sources: [internal/sources/postgres/postgres.go:53-68](), [internal/sources/postgres/postgres.go:116-143]()

---

## MySQL & Compatible Dialects (MySQL, MariaDB, TiDB, SingleStore)

The MySQL source uses the official Go MySQL driver (`github.com/go-sql-driver/mysql`). It supports additional MySQL-compatible engines such as MariaDB, TiDB, and SingleStore.

```yaml
kind: source
name: my-mysql-source
type: mysql
host: ${MYSQL_HOST}
port: "3306"
user: ${MYSQL_USER}
password: ${MYSQL_PASSWORD}
queryParams:
  tls: "preferred"
  charset: "utf8mb4"
queryTimeout: "30s"
```

### Dialect Notes

- **TiDB**: Compatible with MySQL protocol; configured using same source (`mysql`) [internal/sources/mysql/mysql.go:33]().
- **SingleStore**: Uses a dedicated source type `singlestore`.
- **MariaDB**: Uses standard `mysql` source.
- **CockroachDB**: Uses a Postgres-compatible source with special handling.

### Implementation Details

- Configuration supports timeout, query parameters, and SQL commenting.
- Connection pooled via Go's `database/sql` package.
- Result rows converted into ordered maps; columns and types inspected to convert to Go native types [internal/sources/mysql/mysql.go:131-184]().

Sources: [internal/sources/mysql/mysql.go:53-63](), [internal/sources/mysql/mysql.go:131-184]()

---

## Oracle Database

The Oracle source supports two drivers:

- OCI Driver: `github.com/godror/godror`
- Pure Go Driver: `github.com/sijms/go-ora/v2`

The configuration supports multiple connection styles:

- TNS Alias with optional `tnsAdmin` directory.
- Full connection string.
- Host + port + service name.

### Configuration Highlights

| Field | Notes |
| -- | -- |
| `connectionString` | Full Oracle connection descriptor string |
| `tnsAlias` | Name of TNS alias to use |
| `tnsAdmin` | Directory for TNS config files (requires `useOCI` to be true) |
| `host` + `serviceName` | Host and service name to connect with |

### Implementation Details

- Validate that exactly one connection style is specified.
- Initialize connection via `sql.Open` using appropriate driver and DSN.
- Execution distinguishes read-only queries and DML statements.
- Supports scanning Oracle-specific data types and nullables into Go structs [internal/sources/oracle/oracle.go:37-180, 145-327]().

**Diagram: Oracle Source Initialization**

```mermaid
graph LR
  ConfigInitialize["Config.Initialize()"] --> InitOracleConn["initOracleConnection()"]
  InitOracleConn --> SqlOpen["sql.Open('godror', connStr)"]
  SqlOpen --> PingDb["db.PingContext()"]
  PingDb --> OracleDB["Oracle Database"]
```

Sources: [internal/sources/oracle/oracle.go:33-120](), [tests/oracle/oracle_integration_test.go:75-90]()

---

## MSSQL (Microsoft SQL Server)

The MSSQL source supports the `github.com/microsoft/go-mssqldb` driver, configured via an URL scheme `sqlserver://`.

### Configuration Fields

| Field | Description |
| -- | -- |
| `host` | Target server host |
| `port` | TCP port number |
| `user` | Database user |
| `password` | User password |
| `database` | Target database |
| `encrypt` | Encryption mode (e.g., `true`, `false`, `disable`) |

### Implementation Details

- Constructs a connection URL with user info, host:port, app name (user agent), and optional encryption.
- Uses `sql.Open` with `sqlserver` driver.
- Runs queries and scans them into ordered maps resembling column name -> value mappings [internal/sources/mssql/mssql.go:67-192]().
- Non-read-only mode supported; no separate read-only flag.

Sources: [internal/sources/mssql/mssql.go:50-60](), [internal/sources/mssql/mssql.go:113-153]()

---

## Cloud SQL Compatible Dialects (Postgres, MySQL, MSSQL)

Although Cloud SQL is a Google Cloud service, Cloud SQL sources (e.g., Cloud SQL Postgres, Cloud SQL MySQL, Cloud SQL MSSQL) rely on cloud-sql connectors and are documented separately in 3.1. This page covers standard non-cloud connection sources without Cloud SQL connectors.

---

## IP Type Configuration

Several sources accept an `IPType` configuration to control network dialing behavior. This is vital in hybrid cloud or private network setups.

| IP Type | Behavior |
| --- | --- |
| `public` | Connect via public/external IP address (default) |
| `private` | Connect via private/internal IP in VPC |
| `psc` | Connect via Private Service Connect endpoint |

This config influences the dialer options during pool initialization (e.g., for AlloyDB and Cloud SQL) [internal/sources/alloydbpg/alloydb_pg.go:135-162](), [internal/sources/cloudsqlpg/cloud_sql_pg.go:62-80]().

Sources: [internal/sources/util.go:62-81](), [internal/sources/alloydbpg/alloydb_pg.go:147-164]()

---

## Implementation Summary Table

| Database | `SourceType` String | Driver/Library | Connection Method/Protocol |
| --- | --- | --- | --- |
| PostgreSQL | `postgres` | `pgx/v5` | DSN URL (supports IPv6 brackets) |
| MySQL | `mysql` | `github.com/go-sql-driver/mysql` | DSN (host:port + params) |
| MariaDB | `mysql` | `github.com/go-sql-driver/mysql` | Same as MySQL |
| TiDB | `mysql` | `github.com/go-sql-driver/mysql` | Same as MySQL |
| SingleStore | `singlestore` | Custom driver wrapper | DSN (like MySQL) |
| CockroachDB | `cockroachdb` | `pgx/v5` | Postgres DSN + dialect tweaks |
| Oracle | `oracle` | `godror` or `go-ora` | Custom connection string or TNS |
| MSSQL | `mssql` | `github.com/microsoft/go-mssqldb` | `sqlserver://` URL via `database/sql` |
| SQLite | `sqlite` | `github.com/mattn/go-sqlite3` | Path to file |
| Snowflake | `snowflake` | Custom Go driver | Connection string with account |
| Trino | `trino` | `trino-go-client` | HTTP-based DSN |
| MindsDB | `mindsdb` | Custom driver | HTTP + SQL interface |
| Firebird | `firebird` | Custom driver | DSN string |

---

## Example: PostgreSQL Source Initialization

```go
func newConfig(ctx context.Context, name string, decoder *yaml.Decoder) (sources.SourceConfig, error) {
    actual := Config{Name: name}
    if err := decoder.DecodeContext(ctx, &actual); err != nil {
        return nil, err
    }
    return actual, nil
}

func (r Config) Initialize(ctx context.Context, tracer trace.Tracer) (sources.Source, error) {
    pool, err := initPostgresConnectionPool(ctx, tracer, r.Name, r.Host, r.Port, r.User, r.Password, r.Database, r.QueryParams, r.QueryExecMode, r.ConnectTimeout)
    if err != nil {
        return nil, fmt.Errorf("unable to create pool: %w", err)
    }
    err = pool.Ping(ctx)
    if err != nil {
        pool.Close()
        return nil, fmt.Errorf("unable to connect: %w", err)
    }
    return &Source{Config: r, Pool: pool}, nil
}
```

Sources: [internal/sources/postgres/postgres.go:45-91](), [internal/sources/postgres/postgres.go:145-182]()

---

## Detailed Call Diagram: PostgreSQL Source

```mermaid
graph TD
  Config_NewConfig["postgres.newConfig()"] --> Config_Initialize["postgres.Config.Initialize()"]
  Config_Initialize --> InitPool["initPostgresConnectionPool()"]
  InitPool --> pgxpool_New["pgxpool.NewWithConfig()"]
  Config_Initialize --> Pool_Ping["pool.Ping(ctx)"]
  Config_Initialize --> SourceInstance["postgres.Source{Pool}"]
  
  Source_RunSQL["postgres.Source.RunSQL()"] --> Pool_Query["pool.Query(ctx, statement, params)"]
  Pool_Query --> Rows_Iterate["Iterate sql.Rows"]
  Rows_Iterate --> OrderedMap_Row["orderedmap.Row"]
  Rows_Iterate --> Normalize["sources.NormalizeValue()"]

  Source_RunSQL --> Result["[]any of orderedmap.Row"]

  subgraph SourceLayer ["internal/sources/postgres"]
  Config_NewConfig
  Config_Initialize
  Source_RunSQL
  end
```

Sources: [internal/sources/postgres/postgres.go:34-143]()

---

## Detailed Call Diagram: MySQL Source

```mermaid
graph TD
  Config_NewConfig["mysql.newConfig()"] --> Config_Initialize["mysql.Config.Initialize()"]
  Config_Initialize --> InitPool["initMySQLConnectionPool()"]
  InitPool --> sqlOpen["sql.Open('mysql', dsn)"]
  Config_Initialize --> Pool_Ping["pool.PingContext(ctx)"]
  Config_Initialize --> SourceInstance["mysql.Source{Pool}"]
  
  Source_RunSQL["mysql.Source.RunSQL()"] --> Pool_Query["pool.QueryContext(ctx, statement, params)"]
  Pool_Query --> Rows_Iterate["Iterate sql.Rows"]
  Rows_Iterate --> Columns["Columns()"]
  Rows_Iterate --> ColTypes["ColumnTypes()"]
  Rows_Iterate --> OrderedMap_Row["orderedmap.Row"]
  Rows_Iterate --> ConvertType["mysqlcommon.ConvertToType()"]

  Source_RunSQL --> Result["[]any of orderedmap.Row"]

  subgraph SourceLayer ["internal/sources/mysql"]
  Config_NewConfig
  Config_Initialize
  Source_RunSQL
  end
```

Sources: [internal/sources/mysql/mysql.go:33-184]()

---

## Additional Notes on IP Type and Dialing

- IP type selection (`public`, `private`, `psc`) prominently influences connection setup for sources that target Google Cloud managed instances like AlloyDB or Cloud SQL.
- The `GetCloudSQLOpts` helper in `internal/sources/util.go` helps build dial options with the right IP mode and IAM authentication settings.
- For non-cloud sources, IP Type can still be used in hybrid or private networking contexts, especially for AlloyDB Postgres which supports multiple IP types.
  
---

This comprehensive overview consolidates support for all major relational databases in MCP Toolbox that operate with non-cloud, standard connection strings and protocols. For Cloud SQL or Google-managed services, refer to section 3.1.

---

Sources:  
- internal/sources/postgres/postgres.go:34-143  
- internal/sources/mysql/mysql.go:33-184  
- internal/sources/alloydbpg/alloydb_pg.go:33-145  
- internal/sources/oracle/oracle.go:22-240  
- internal/sources/mssql/mssql.go:31-192  
- internal/sources/cloudsqlpg/cloud_sql_pg.go:15-203  
- internal/sources/util.go:15-161

---

# Page: NoSQL, Graph & Specialized Sources

# NoSQL, Graph & Specialized Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/integrations/http/source.md](docs/en/integrations/http/source.md)
- [docs/en/integrations/http/tools/http-tool.md](docs/en/integrations/http/tools/http-tool.md)
- [internal/embeddingmodels/embeddingmodels.go](internal/embeddingmodels/embeddingmodels.go)
- [internal/embeddingmodels/embeddingmodels_test.go](internal/embeddingmodels/embeddingmodels_test.go)
- [internal/prebuiltconfigs/tools/alloydb-postgres-observability.yaml](internal/prebuiltconfigs/tools/alloydb-postgres-observability.yaml)
- [internal/prebuiltconfigs/tools/clickhouse.yaml](internal/prebuiltconfigs/tools/clickhouse.yaml)
- [internal/sources/bigtable/bigtable.go](internal/sources/bigtable/bigtable.go)
- [internal/sources/bigtable/bigtable_test.go](internal/sources/bigtable/bigtable_test.go)
- [internal/sources/cassandra/cassandra.go](internal/sources/cassandra/cassandra.go)
- [internal/sources/clickhouse/clickhouse.go](internal/sources/clickhouse/clickhouse.go)
- [internal/sources/cockroachdb/cockroachdb.go](internal/sources/cockroachdb/cockroachdb.go)
- [internal/sources/cockroachdb/cockroachdb_test.go](internal/sources/cockroachdb/cockroachdb_test.go)
- [internal/sources/cockroachdb/security_test.go](internal/sources/cockroachdb/security_test.go)
- [internal/sources/couchbase/couchbase.go](internal/sources/couchbase/couchbase.go)
- [internal/sources/couchbase/couchbase_test.go](internal/sources/couchbase/couchbase_test.go)
- [internal/sources/dgraph/dgraph.go](internal/sources/dgraph/dgraph.go)
- [internal/sources/dgraph/dgraph_test.go](internal/sources/dgraph/dgraph_test.go)
- [internal/sources/elasticsearch/elasticsearch.go](internal/sources/elasticsearch/elasticsearch.go)
- [internal/sources/elasticsearch/elasticsearch_test.go](internal/sources/elasticsearch/elasticsearch_test.go)
- [internal/sources/firebird/firebird.go](internal/sources/firebird/firebird.go)
- [internal/sources/http/http.go](internal/sources/http/http.go)
- [internal/sources/http/http_test.go](internal/sources/http/http_test.go)
- [internal/sources/mongodb/mongodb.go](internal/sources/mongodb/mongodb.go)
- [internal/sources/neo4j/neo4j.go](internal/sources/neo4j/neo4j.go)
- [internal/sources/redis/redis.go](internal/sources/redis/redis.go)
- [internal/sources/redis/redis_test.go](internal/sources/redis/redis_test.go)
- [internal/tools/cassandra/cassandracql/cassandracql.go](internal/tools/cassandra/cassandracql/cassandracql.go)
- [internal/tools/cassandra/cassandracql/cassandracql_test.go](internal/tools/cassandra/cassandracql/cassandracql_test.go)
- [internal/tools/clickhouse/clickhouseexecutesql/clickhouseexecutesql.go](internal/tools/clickhouse/clickhouseexecutesql/clickhouseexecutesql.go)
- [internal/tools/clickhouse/clickhouseexecutesql/clickhouseexecutesql_test.go](internal/tools/clickhouse/clickhouseexecutesql/clickhouseexecutesql_test.go)
- [internal/tools/clickhouse/clickhouselistdatabases/clickhouselistdatabases.go](internal/tools/clickhouse/clickhouselistdatabases/clickhouselistdatabases.go)
- [internal/tools/clickhouse/clickhouselistdatabases/clickhouselistdatabases_test.go](internal/tools/clickhouse/clickhouselistdatabases/clickhouselistdatabases_test.go)
- [internal/tools/clickhouse/clickhouselisttables/clickhouselisttables.go](internal/tools/clickhouse/clickhouselisttables/clickhouselisttables.go)
- [internal/tools/clickhouse/clickhouselisttables/clickhouselisttables_test.go](internal/tools/clickhouse/clickhouselisttables/clickhouselisttables_test.go)
- [internal/tools/clickhouse/clickhousesql/clickhousesql.go](internal/tools/clickhouse/clickhousesql/clickhousesql.go)
- [internal/tools/clickhouse/clickhousesql/clickhousesql_test.go](internal/tools/clickhouse/clickhousesql/clickhousesql_test.go)
- [internal/tools/couchbase/couchbase.go](internal/tools/couchbase/couchbase.go)
- [internal/tools/couchbase/couchbase_test.go](internal/tools/couchbase/couchbase_test.go)
- [internal/tools/dgraph/dgraph.go](internal/tools/dgraph/dgraph.go)
- [internal/tools/dgraph/dgraph_test.go](internal/tools/dgraph/dgraph_test.go)
- [internal/tools/elasticsearch/elasticsearchesql/elasticsearchesql.go](internal/tools/elasticsearch/elasticsearchesql/elasticsearchesql.go)
- [internal/tools/elasticsearch/elasticsearchesql/elasticsearchesql_test.go](internal/tools/elasticsearch/elasticsearchesql/elasticsearchesql_test.go)
- [internal/tools/firebird/firebirdexecutesql/firebirdexecutesql.go](internal/tools/firebird/firebirdexecutesql/firebirdexecutesql.go)
- [internal/tools/firebird/firebirdexecutesql/firebirdexecutesql_test.go](internal/tools/firebird/firebirdexecutesql/firebirdexecutesql_test.go)
- [internal/tools/firebird/firebirdsql/firebirdsql.go](internal/tools/firebird/firebirdsql/firebirdsql.go)
- [internal/tools/firebird/firebirdsql/firebirdsql_test.go](internal/tools/firebird/firebirdsql/firebirdsql_test.go)
- [internal/tools/http/http.go](internal/tools/http/http.go)
- [internal/tools/http/http_test.go](internal/tools/http/http_test.go)
- [internal/tools/http/http_url_test.go](internal/tools/http/http_url_test.go)
- [internal/tools/mongodb/mongodbaggregate/mongodbaggregate.go](internal/tools/mongodb/mongodbaggregate/mongodbaggregate.go)
- [internal/tools/mongodb/mongodbaggregate/mongodbaggregate_test.go](internal/tools/mongodb/mongodbaggregate/mongodbaggregate_test.go)
- [internal/tools/mongodb/mongodbdeletemany/mongodbdeletemany.go](internal/tools/mongodb/mongodbdeletemany/mongodbdeletemany.go)
- [internal/tools/mongodb/mongodbdeleteone/mongodbdeleteone.go](internal/tools/mongodb/mongodbdeleteone/mongodbdeleteone.go)
- [internal/tools/mongodb/mongodbfind/mongodbfind.go](internal/tools/mongodb/mongodbfind/mongodbfind.go)
- [internal/tools/mongodb/mongodbfind/mongodbfind_test.go](internal/tools/mongodb/mongodbfind/mongodbfind_test.go)
- [internal/tools/mongodb/mongodbfindone/mongodbfindone.go](internal/tools/mongodb/mongodbfindone/mongodbfindone.go)
- [internal/tools/mongodb/mongodbfindone/mongodbfindone_test.go](internal/tools/mongodb/mongodbfindone/mongodbfindone_test.go)
- [internal/tools/mongodb/mongodbinsertmany/mongodbinsertmany.go](internal/tools/mongodb/mongodbinsertmany/mongodbinsertmany.go)
- [internal/tools/mongodb/mongodbinsertone/mongodbinsertone.go](internal/tools/mongodb/mongodbinsertone/mongodbinsertone.go)
- [internal/tools/mongodb/mongodbupdatemany/mongodbupdatemany.go](internal/tools/mongodb/mongodbupdatemany/mongodbupdatemany.go)
- [internal/tools/mongodb/mongodbupdateone/mongodbupdateone.go](internal/tools/mongodb/mongodbupdateone/mongodbupdateone.go)
- [internal/tools/neo4j/neo4jcypher/neo4jcypher.go](internal/tools/neo4j/neo4jcypher/neo4jcypher.go)
- [internal/tools/neo4j/neo4jcypher/neo4jcypher_test.go](internal/tools/neo4j/neo4jcypher/neo4jcypher_test.go)
- [internal/tools/neo4j/neo4jexecutecypher/neo4jexecutecypher.go](internal/tools/neo4j/neo4jexecutecypher/neo4jexecutecypher.go)
- [internal/tools/neo4j/neo4jschema/cache/cache.go](internal/tools/neo4j/neo4jschema/cache/cache.go)
- [internal/tools/neo4j/neo4jschema/cache/cache_test.go](internal/tools/neo4j/neo4jschema/cache/cache_test.go)
- [internal/tools/neo4j/neo4jschema/helpers/helpers.go](internal/tools/neo4j/neo4jschema/helpers/helpers.go)
- [internal/tools/neo4j/neo4jschema/helpers/helpers_test.go](internal/tools/neo4j/neo4jschema/helpers/helpers_test.go)
- [internal/tools/neo4j/neo4jschema/neo4jschema.go](internal/tools/neo4j/neo4jschema/neo4jschema.go)
- [internal/tools/neo4j/neo4jschema/neo4jschema_test.go](internal/tools/neo4j/neo4jschema/neo4jschema_test.go)
- [internal/tools/neo4j/neo4jschema/types/types.go](internal/tools/neo4j/neo4jschema/types/types.go)
- [internal/tools/utility/wait/wait.go](internal/tools/utility/wait/wait.go)
- [internal/tools/utility/wait/wait_test.go](internal/tools/utility/wait/wait_test.go)
- [tests/cassandra/cassandra_integration_test.go](tests/cassandra/cassandra_integration_test.go)
- [tests/clickhouse/clickhouse_integration_test.go](tests/clickhouse/clickhouse_integration_test.go)
- [tests/cockroachdb/cockroachdb_integration_test.go](tests/cockroachdb/cockroachdb_integration_test.go)
- [tests/couchbase/couchbase_integration_test.go](tests/couchbase/couchbase_integration_test.go)
- [tests/elasticsearch/elasticsearch_integration_test.go](tests/elasticsearch/elasticsearch_integration_test.go)
- [tests/embedding.go](tests/embedding.go)
- [tests/http/http_integration_test.go](tests/http/http_integration_test.go)
- [tests/mongodb/mongodb_integration_test.go](tests/mongodb/mongodb_integration_test.go)
- [tests/neo4j/neo4j_integration_test.go](tests/neo4j/neo4j_integration_test.go)
- [tests/option.go](tests/option.go)
- [tests/utility/wait_integration_test.go](tests/utility/wait_integration_test.go)

</details>



This page covers the implementation and data flow for non-relational data sources within the MCP Toolbox, including NoSQL databases, Graph databases, Search engines, BI platforms, and generic HTTP proxies. These sources deviate from standard SQL patterns and often require specialized drivers and tool implementations to handle BSON, Cypher, CQL, or JSON payloads.

## Architecture Overview

Specialized sources follow the standard Toolbox pattern: a `Source` (e.g., `internal/sources/mongodb/mongodb.go`) provides connection lifecycle management and interaction methods, while specific `Tool` implementations (e.g., `internal/tools/mongodb/mongodbfind/mongodbfind.go`) define the operations exposed to clients.

### Data Flow: Natural Language to Specialized Query

The diagram below shows the interaction from a natural language input through MCP Toolbox components, ultimately executing a query or command in the specialized backend.

**Specialized Tool Invocation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["'Find users in New York'"]
    end

    subgraph "Code Entity Space (MCP Toolbox)"
        Router["mcp/server.go: CallTool"]
        ResMgr["ResourceManager (internal/resource/manager.go)"]
        
        subgraph "MongoDB Implementation"
            T_Find["Tool: mongodbfind.Tool"]
            S_Mongo["Source: mongodb.Source"]
            ParamProc["parameters.PopulateTemplateWithJSON"]
        end
    end

    subgraph "External Database"
        DB[("MongoDB Instance")]
    end

    NL --> Router
    Router --> T_Find
    T_Find --> ResMgr
    ResMgr --> S_Mongo
    T_Find -- "Injects parameters into filterPayload string" --> ParamProc
    ParamProc -- "Produces BSON Filter" --> S_Mongo
    S_Mongo -- "Uses mongo-driver/v2 to query" --> DB
```

Sources: [internal/tools/mongodb/mongodbfindone/mongodbfindone.go:40-160](), [internal/sources/mongodb/mongodb.go:60-180]()

---

## MongoDB Implementation

MongoDB integration supports rich CRUD operations and aggregation. The tools operate on JSON/BSON payload templates which are dynamically populated from tool parameters. 

### Key Classes and Interfaces

- **Source**: `mongodb.Source` manages the underlying `mongo.Client` connection and implements methods such as `FindOne`, `UpdateOne`, `DeleteMany`, and `Aggregate` to perform DB operations [internal/sources/mongodb/mongodb.go].
- **Tools**: Each MongoDB operation is encapsulated as a type of `Tool` implementing `tools.Tool` interface:
  - `mongodb-find-one` for fetching single documents
  - `mongodb-update-one` and `mongodb-update-many` for updates
  - `mongodb-insert-one` and `mongodb-insert-many` for inserts
  - `mongodb-aggregate` for aggregation pipeline execution

### Tool Implementation Details

The MongoDB tools use a common design pattern: 

- Config fields hold JSON strings as templates for filters, projections, updates, etc.
- Templates are filled with parameter values at runtime using `parameters.PopulateTemplateWithJSON`.
- Collections may be fixed or supplied at runtime through runtime parameters, supported by helper functions in `mongodbcommon`.
- Tools call corresponding methods on the Source interface after parameter substitution.

Example excerpt showing parameter acquisition and invocation for a find-one tool:

```go
func (t Tool) Invoke(ctx context.Context, s sources.Source, params parameters.ParamValues, _ tools.AccessToken) (any, util.ToolboxError) {
	source, ok := s.(compatibleSource)
	if !ok {
		return nil, util.NewClientServerError("source used is not compatible", http.StatusInternalServerError, nil)
	}
	paramsMap := params.AsMap()
	collection, tbErr := mongodbcommon.ResolveCollection(t.Cfg.Collection, paramsMap)
	if tbErr != nil {
		return nil, tbErr
	}
	filterString, err := parameters.PopulateTemplateWithJSON("MongoDBFindOneFilterString", t.Cfg.FilterPayload, paramsMap)
	if err != nil {
		return nil, util.NewAgentError("error populating filter", err)
	}
	resp, err := source.FindOne(ctx, filterString, t.Cfg.Database, collection, nil)
	if err != nil {
		return nil, util.ProcessGeneralError(err)
	}
	return resp, nil
}
```

### Configuration Example

```yaml
kind: tool
name: find-user
type: mongodb-find-one
source: my-mongo
database: app_db
collection: users
filterPayload: '{"id": {{.user_id}}}'
filterParams:
  - name: user_id
    type: integer
    required: true
description: "Find user by ID"
```

Sources: [internal/tools/mongodb/mongodbfindone/mongodbfindone.go:35-164](), [tests/mongodb/mongodb_integration_test.go:35-158]()

---

## Graph Databases: Neo4j & ArcadeDB

### Neo4j Integration

Neo4j support in the MCP Toolbox revolves around Cypher query execution and schema retrieval.

- **Source**: `neo4j.Source` manages database connections via `neo4j-go-driver` and exposes `RunQuery` methods.
- **Tools**:
  - `neo4j-cypher`: runs Cypher queries, providing read-only or update capabilities.
  - `neo4j-execute-cypher`: supports executing arbitrary Cypher with optional dry run validation.
  - `neo4j-schema`: retrieves the graph schema and caches it optionally.

Neo4j tool's compatible source interface and invocation:

```go
type compatibleSource interface {
	Neo4jDatabase() string // ensures source is Neo4j type
	RunQuery(context.Context, string, map[string]any, bool, bool) (any, error)
}

func (t Tool) Invoke(ctx context.Context, s sources.Source, params parameters.ParamValues, _ tools.AccessToken) (any, util.ToolboxError) {
	source, ok := s.(compatibleSource)
	if !ok {
		return nil, util.NewClientServerError("invalid source type", http.StatusInternalServerError, nil)
	}
	cypherStr := params.AsMap()["cypher"].(string)
	dryRun := params.AsMap()["dry_run"].(bool)
	resp, err := source.RunQuery(ctx, cypherStr, nil, t.Cfg.ReadOnly, dryRun)
	if err != nil {
		return nil, util.ProcessGeneralError(err)
	}
	return resp, nil
}
```

**Neo4j Cypher Execution Flow**

```mermaid
graph LR
    subgraph "Tool Layer"
        T_neo4j["neo4jexecutecypher.Tool"]
    end
    
    subgraph "Source Layer"
        S_neo4j["neo4j.Source"]
        RunQ["RunQuery(ctx, cypher, params, readOnly, dryRun)"]
    end

    T_neo4j -- "Invoke(cypher)" --> S_neo4j
    S_neo4j --> RunQ
    RunQ -- "Executes via neo4j-go-driver" --> Exec["Neo4j Driver"]
    Exec --> DB[("Neo4j Database")]
```

Sources: [internal/tools/neo4j/neo4jexecutecypher/neo4jexecutecypher.go:30-135](), [tests/neo4j/neo4j_integration_test.go:15-145]()

---

### ArcadeDB (Brief)

ArcadeDB is another graph DB supporting Cypher and SQL interfaces, with tools such as `arcadedb-execute-cypher` and `arcadedb-execute-sql`. These follow similar patterns to Neo4j in leveraging query execution via specialized Tool implementations. (Details not shown here.)

---

## Generic HTTP Source & Tool

The generic HTTP source and tool provide a programmable HTTP client capability to invoke arbitrary REST APIs.

### Source Implementation (`internal/sources/http/http.go`)

- **Config Fields** include `BaseURL`, HTTP headers, query params, timeouts, and security controls like SSRF protections and allowed IP ranges.
- **SSRFGuard**: Implements blocking rules for private IP ranges (including RFC6598 CGNAT, RFC6890 protocol assignments).
- **HTTP Client**: Configured with custom transports respecting SSL verification flags and timeouts. User-agent strings are assembled from context.
- **RunRequest** method executes the HTTP request and processes the response body, sanitizing error messages from sensitive data unless configured otherwise.

### Tool Implementation (`internal/tools/http/http.go`)

- Config has fields: `Path` (relative URL path with template params), `Method` (GET/POST/etc.), `Headers`, and parameter collections for path, query, body, and headers.
- Dynamic URL path construction is done with Go text/template functions incorporating URL escaping to prevent injection.
- The `Invoke` method constructs an HTTP request from configured base URL and parameters, applies headers, resolves path and query parameters, builds request body if needed, and uses the source's `RunRequest` to execute.
  
```go
func getURL(baseURL, path string, pathParams, queryParams parameters.Parameters, defaultQueryParams map[string]string, paramsMap map[string]any) (string, error) {
	// Template path with pathParams substitution and escaping
	// Concatenate default and dynamic query parameters escaped properly
	// Validate base URL and path are consistent and safe
	// Return full URL as string
}
```

This design allows the MCP Toolbox to act as a proxy or gateway for REST APIs with LLM-driven parameterization.

**Diagram: HTTP Source and Tool Interaction**

```mermaid
graph TD
    subgraph "MCP Toolbox"
        ToolHTTP["http.Tool"]
        SourceHTTP["http.Source"]
        RunReq["Source.RunRequest(ctx, *http.Request)"]
    end
    
    subgraph "External REST API"
        API["HTTP API Endpoint"]
    end
    
    ToolHTTP -- "Builds *http.Request" --> RunReq
    RunReq --> SourceHTTP
    SourceHTTP -- "Executes HTTP requests" --> API
    API --> SourceHTTP
    SourceHTTP --> ToolHTTP
```

Sources: [internal/tools/http/http.go:55-146](), [internal/sources/http/http.go:60-219](), [tests/http/http_integration_test.go:37-115]()

---

## Looker BI Integration

Looker is a specialized source that offers access to BI resources like dashboards, looks, and query metadata.

### Auth and Session Management

- The `GetLookerSDK` method creates a client based on the configured authentication approach:
  - Service Account OAuth via client ID/secret
  - User OAuth with bearer tokens (via `transportWithAuthHeader` wrapper)
- The client also propagates request headers such as `X-Forwarded-For` and `X-Real-Ip` for user IP forwarding, enhancing auditability.

### Tooling

- For example, the `looker-get-dashboards` tool queries dashboards filtered by title, description, limit, and offset using Looker SDK v4 structs.

Sources: [internal/sources/looker/looker.go:66-84](), [internal/sources/looker/looker.go:130-145](), [internal/tools/looker/lookergetdashboards/lookergetdashboards.go:74-83]()

---

## Specialized Source Support Matrix

| Source Type     | Source Implementation                                    | Notes                                               |
|-----------------|----------------------------------------------------------|-----------------------------------------------------|
| MongoDB         | internal/sources/mongodb/mongodb.go                      | Full CRUD and aggregation via BSON templates         |
| Redis / Valkey  | internal/sources/redis/redis.go                          | Key-Value commands, typical Redis commands            |
| Cassandra       | internal/sources/cassandra/cassandra.go                  | Supports CQL, integration test with cassandracql tool |
| Couchbase       | internal/sources/couchbase/couchbase.go                  | N1QL queries using couchbase-sql tool                 |
| Neo4j           | internal/sources/neo4j/neo4j.go                          | Cypher query execution, schema tools                  |
| FalkorDB        | internal/sources/falkordb/falkordb.go                    | (Not detailed here)                                   |
| Dgraph          | internal/sources/dgraph/dgraph.go                         | Supports DQL queries                                  |
| Elasticsearch   | internal/sources/elasticsearch/elasticsearch.go          | ESQL support and vector similarity search             |
| ClickHouse      | internal/sources/clickhouse/clickhouse.go                | SQL execution, analytic functions                       |
| Looker          | internal/sources/looker/looker.go                        | BI platform integration with OAuth                     |
| HTTP            | internal/sources/http/http.go                             | Generic HTTP Proxy source with SSRF protection        |
| Cloud Storage   | internal/sources/gcs/gcs.go                               | Cloud Storage access (details not shown)               |
| ArcadeDB        | internal/sources/arcadedb/arcadedb.go                     | Graph DB supporting Cypher, SQL (not detailed)        |
| Firebird        | internal/sources/firebird/firebird.go                     | Legacy relational with specialized tools               |

Sources: [internal/sources/http/http.go:1-219](), [tests/mongodb/mongodb_integration_test.go:35-158](), [tests/neo4j/neo4j_integration_test.go:36-145](), [tests/couchbase/couchbase_integration_test.go:32-157]()

---

## Testing Specialized Sources

Integration tests for these drivers are under `tests/`. They often utilize Docker Testcontainers for ephemeral environments and require environment variables for connection configuration:

- **MongoDB**: Full CRUD tests and aggregation verified with BSON content assertions.
- **Neo4j**: Tests include Cypher query execution, dry-run behavior, and schema fetching with cache.
- **Elasticsearch**: Integration tests loading index mappings, verifying vector search capabilities.
- **Couchbase**: Validates N1QL queries, template parameters, and scoped collections.

**Test Start Flow for MongoDB**

```mermaid
sequenceDiagram
    participant T as Test Function
    participant C as Testcontainers
    participant Cmd as MCP Toolbox CLI
    participant S as MongoDB Source
    participant M as MongoDB DB
    
    T->>C: Start MongoDB container (mongo:6)
    C-->>T: Connection string
    T->>Cmd: Launch MCP Toolbox with config (MongoDB source + tools)
    Cmd->>S: Initialize source with connection string
    Cmd->>S: Invoke tool with parameters
    S->>M: Execute MongoDB query using mongo-driver
    M-->>S: Return query results
    S-->>Cmd: Return results
    Cmd-->>T: Return invocation results
```

Sources: [tests/mongodb/mongodb_integration_test.go:35-158](), [tests/neo4j/neo4j_integration_test.go:15-145](), [tests/http/http_integration_test.go:37-115]()

---

# Summary

The MCP Toolbox accommodates a broad spectrum of non-relational and specialized data sources, with each source/tool pair carefully tailored to the backend’s query language and protocols. This includes:

- NoSQL databases like MongoDB and Redis.
- Graph databases such as Neo4j and ArcadeDB.
- Search and analytics engines like Elasticsearch and ClickHouse.
- BI platforms exemplified by Looker.
- Generic HTTP-based sources enabling REST API access.

Each source defines connection details, security, and query execution logic. Tools encapsulate request templates, parameter manifests, and invocation routines, facilitating natural language to API or query translation. Integration tests ensure robust operation in real containerized environments.

This extensible design enables MCP Toolbox to leverage diverse data platforms while keeping a uniform interface for tools and clients.

---

# References

- MongoDB tools: [internal/tools/mongodb/mongodbfindone/mongodbfindone.go:35-164]()
- MongoDB source: [internal/sources/mongodb/mongodb.go:60-180]()
- Neo4j execute cypher tool: [internal/tools/neo4j/neo4jexecutecypher/neo4jexecutecypher.go:30-135]()
- Neo4j integration tests: [tests/neo4j/neo4j_integration_test.go:15-145]()
- HTTP source & tools: [internal/sources/http/http.go:60-219](), [internal/tools/http/http.go:50-146](), [tests/http/http_integration_test.go:35-115]()
- Couchbase integration tests: [tests/couchbase/couchbase_integration_test.go:32-157]()
- Looker source: [internal/sources/looker/looker.go:66-84](), [internal/sources/looker/looker.go:130-145]()
- Elasticsearch integration: [tests/elasticsearch/elasticsearch_integration_test.go](not shown here)
- Redis source tests: [tests/redis/redis_test.go](not shown here)

Sources: All files above

---

# Page: Tools — Executable Actions

# Tools — Executable Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/auto-label.yaml](.github/auto-label.yaml)
- [.github/blunderbuss.yml](.github/blunderbuss.yml)
- [.github/labels.yaml](.github/labels.yaml)
- [DEVELOPER.md](DEVELOPER.md)
- [GEMINI.md](GEMINI.md)
- [internal/server/api.go](internal/server/api.go)
- [internal/server/api_test.go](internal/server/api_test.go)
- [internal/server/common_test.go](internal/server/common_test.go)
- [internal/server/mcp.go](internal/server/mcp.go)
- [internal/server/mcp/v20241105/method.go](internal/server/mcp/v20241105/method.go)
- [internal/server/mcp/v20250326/method.go](internal/server/mcp/v20250326/method.go)
- [internal/server/mcp/v20250618/method.go](internal/server/mcp/v20250618/method.go)
- [internal/server/mcp/v20251125/method.go](internal/server/mcp/v20251125/method.go)
- [internal/server/mcp_test.go](internal/server/mcp_test.go)
- [internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation_test.go](internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation_test.go)
- [internal/tools/tools.go](internal/tools/tools.go)
- [internal/tools/tools_test.go](internal/tools/tools_test.go)
- [internal/util/parameters/parameters.go](internal/util/parameters/parameters.go)
- [internal/util/parameters/parameters_test.go](internal/util/parameters/parameters_test.go)
- [internal/util/util.go](internal/util/util.go)
- [internal/util/util_test.go](internal/util/util_test.go)
- [maintainer-playbook.md](maintainer-playbook.md)
- [tests/alloydb/alloydb_wait_for_operation_test.go](tests/alloydb/alloydb_wait_for_operation_test.go)

</details>



The **Tool** abstraction in MCP Toolbox represents an executable action that a Model Context Protocol (MCP) client or a Large Language Model (LLM) can invoke. Serving as the interface for interacting with databases, cloud services, and APIs, tools act as the “hands” of the agent, executing commands and queries on behalf of an LLM in a controlled and parameterized manner.

This page provides a high-level overview of the key constructs involved in tooling: how tools are defined, registered, executed, described, and embedded for prompt augmentation. It also explains the supporting concepts like manifest generation, parameter handling, error categorization, and tool grouping. For detailed, family-specific tool implementations and patterns, links to child pages are provided.

---

## Tool Abstraction & Lifecycle

The core tool pattern centers on two main interfaces:

- **ToolConfig**: Responsible for decoding tool YAML configurations and producing runnable Tool instances.
- **Tool**: The executable interface that implements the business logic and metadata for a tool.

More precisely, the interfaces are defined in [internal/tools/tools.go:68-71]() and [internal/tools/tools.go:125-142](), with tools registered via factories in a global registry.

Each tool type (like `postgres-sql`, `bigquery-forecast`) registers a `ToolConfigFactory` with the `toolRegistry` to enable dynamic deserialization of tool configs declared in `tools.yaml`. The `ToolConfig.Initialize()` method initializes a concrete `Tool` instance from its configuration.

```mermaid
%% Diagram: Code Entity Space to Natural Language Space mapping for Tool abstraction
graph TD
    subgraph "Code Entity Space"
        TC["ToolConfig [internal/tools/tools.go]"]
        T["Tool (Invoke) [internal/tools/tools.go]"]
        TR["toolRegistry [internal/tools/tools.go]"]
        M["Manifest (Tool Manifest) [internal/tools/tools.go]"]
    end

    subgraph "Natural Language Space"
        Config["YAML Tool Configuration (kind: tool)"]
        Execution["Execution Logic (Invoke method)"]
        Registry["Global Registry for Tool Factories"]
        Metadata["LLM-readable Metadata: Description, Parameters, Auth Required"]
    end

    TC -.->|Parses| Config
    T -.->|Executes| Execution
    TR -.->|Stores| TC
    M -.->|Describes| Metadata
```

Tools are invoked by the MCP protocol layer or the legacy REST interface by name and parameter map. The lifecycle includes:

1. **Parsing Parameters**: Tools parse and validate incoming parameters before execution.
2. **Embedding Parameters**: Optionally, tools may embed semantic vector representations of parameters for retrieval or relevance tasks.
3. **Invocation**: The tool’s `Invoke()` method implements the core logic, performing queries or commands against the backend source.
4. **Manifest Generation**: Describes the tool’s input schema, description, and authentication requirements to the caller.

---

## Tool Manifests & Parameter Handling

For tooling introspection and self-description, tools provide a well-defined **Manifest** (see `tools.Manifest` in [internal/tools/tools.go:153-157]()). This manifest exposes metadata crucial for agent understanding and validation:

- `Description`: A plain-language explanation of what the tool performs.
- `InputSchema`: JSON Schema describing expected parameters including type and structure.
- `AuthRequired`: List of authentication services required for invocation.
- Annotations/Hints: MCP-specific hints (e.g. read-only, destructive) signaling semantic behaviors.

Parameter binding, validation, and embedding are managed through:

- **JSON Schema**: Defines the shape and types of parameters tools accept.
- **Parameter Embedding**: Tools implementing the `EmbedParams` interface can convert input params into embeddings for semantic reasoning [internal/tools/tools.go:132-132](). The helper `parameters.EmbedParams` coordinates embedding calculations with an `EmbeddingModel` ([internal/util/parameters/parameters.go:177-240]() ).

The toolbox supports *ToolAnnotations* to provide hints to clients and agents about idempotency or side effects:

| Annotation          | Purpose                                     | Factory Method                |
|---------------------|---------------------------------------------|------------------------------|
| `ReadOnlyHint`      | Tool does not modify state                   | `NewReadOnlyAnnotations()`   |
| `IdempotentHint`    | Can be repeated without side effects        | (also in annotations)        |
| `DestructiveHint`   | Tool will modify or delete data              | `NewDestructiveAnnotations()`|

These annotations are surfaced in manifests and used to guide tooling usage or agent decision-making.

```mermaid
%% Diagram: Tool Manifest and Parameter Flow
graph LR
    YamlConfig["YAML Tool Config (params, auth, type)"]
    ToolConfig["ToolConfig (Decode)"]
    ToolInstance["Tool Interface (Invoke, Manifest, EmbedParams)"]
    Manifest["Tool Manifest (Description, Inputs, Annotations)"]
    Params["Parameters (JSON Schema)"]
    Embedding["EmbeddingModel (Optional Semantic Embeddings)"]

    YamlConfig --> ToolConfig
    ToolConfig --> ToolInstance
    ToolInstance --> Manifest
    ToolInstance --> Params
    Params --> Embedding
```

---

## Error Categorization in Tool Invocation

Robust agent workflows require clear error semantics. MCP Toolbox distinguishes two main error categories (see [DEVELOPER.md:143-162]()):

| Category       | Description                             | When to Use                                | Agent Behavior                     |
|----------------|---------------------------------------|--------------------------------------------|----------------------------------|
| **Agent Error**| Errors due to input or execution logic (SQL syntax error, invalid params) | Wrap using `util.NewAgentError`               | Agent attempts to correct input. |
| **Server Error**| Infrastructure or internal failures (DB down, auth failure)            | Wrap as `util.NewClientServerError`            | Hard stop, signal failure.       |

When implementing `Invoke()` or `ParseParams()`, tools must provide these errors, enabling agents to discern recoverable errors versus stoppable exceptions.

```go
// simple example invoking a tool with error wrapping
func (t *MyTool) Invoke(ctx context.Context, sp tools.SourceProvider, params parameters.ParamValues, token tools.AccessToken) (any, util.ToolboxError) {
    res, err := t.db.Exec(ctx, params.SQL)
    if err != nil {
        return nil, util.NewAgentError("SQL syntax or logic error", err)
    }
    return res, nil
}
```

---

## Toolsets (Groups) as Logical Collections of Tools

Tools are grouped into named collections called **toolsets** (internally implemented as `Group`) which scope tools, prompts, and resources. Toolsets support logical authorization and configuration segmentation. The server exposes toolsets and tools manifests via API endpoints.

```mermaid
%% Diagram: Toolset and Tool Relationships
graph LR
    PrimitiveMgr["PrimitiveManager [internal/server/primitives/primitives.go]"]
    Group["Group (Toolset) [internal/group/group.go]"]
    ToolA["Tool A"]
    ToolB["Tool B"]
    TSM["ToolsetManifest [internal/tools/tools.go]"]
    API["/api/toolset/{name} [internal/server/api.go]"]

    PrimitiveMgr -->|Contains| Group
    Group -->|Contains| ToolA
    Group -->|Contains| ToolB
    Group -->|Generates| TSM
    TSM -->|Served via| API
```

This organization supports multi-tenant and fine-grained control over tooling access.

---

## Tool Families: Links to Detailed Child Pages

MCP Toolbox implements a wide variety of tools, grouped into distinct families by the database or service type. This parent page links to these child pages which hold detailed design patterns and usage:

- **[SQL Tool Types](#4.1)**  
  Covers common SQL tool patterns like `*-sql`, `*-execute-sql`, `*-list-tables`, and introspection, including DB dialect nuances and read-only query modes.

- **[BigQuery Tools](#4.2)**  
  Includes BigQuery-specific tools, e.g., `bigquery-sql`, dry-run validations, forecast tools, conversational analytics, and metadata operations.

- **[NoSQL & Graph Tool Types](#4.3)**  
  Documents MongoDB CRUD, Neo4j Cypher, Dgraph DQL, Firestore, Redis, Cassandra CQL, Bigtable SQL, Elasticsearch ESQL, Couchbase, FalkorDB, and more.

- **[Cloud Service & Admin Tools](#4.4)**  
  Explains AlloyDB Admin tools, Cloud SQL Admin, Dataplex, Serverless Spark, Cloud Monitoring/Logging, Healthcare APIs, Cloud Storage, HTTP proxies, and vector assistance for PG.

- **[Looker Tools](#4.5)**  
  Comprehensive Looker tool suite including query execution, metadata getters, dashboard management, embedding URLs, conversational analytics, and validation.

Each family contains tailored tooling conventions and advanced features specific to that backend.

---

# Summary

The **Tool** abstraction in MCP Toolbox is a powerful, extensible system representing callable actions driven by configuration and implemented via registered Go tool types. The system cleanly separates configuration parsing (`ToolConfig`), runtime execution (`Tool` interface), introspection (`Manifest`), and parameter embedding. The tooling layer also defines semantics around error handling and annotations, enabling agents and clients to reason about tool capabilities and side effects.

Tools are grouped in **toolsets (Groups)**, mapped to manifests exposed over both the REST API and MCP JSON-RPC layers. Users and developers should consult the child pages by tool family to understand specific platform conventions, patterns, and capabilities.

---

**Sources:**  
- [internal/tools/tools.go:1-172]()  
- [DEVELOPER.md:94-175]()  
- [internal/tools/tools.go:153-157]()  
- [internal/tools/tools.go:74-104]()  
- [internal/util/parameters/parameters.go:177-240]()  
- [internal/server/api.go:36-199]()  
- [internal/group/group.go]()  
- [internal/server/server.go:75-75](), [internal/server/api.go:55-86](), [internal/server/mcp.go:120-123]()

---

# Page: SQL Tool Types

# SQL Tool Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/integrations/mysql/tools/mysql-get-query-plan.md](docs/en/integrations/mysql/tools/mysql-get-query-plan.md)
- [internal/prebuiltconfigs/tools/cloud-sql-mssql-observability.yaml](internal/prebuiltconfigs/tools/cloud-sql-mssql-observability.yaml)
- [internal/prebuiltconfigs/tools/cloud-sql-mysql-observability.yaml](internal/prebuiltconfigs/tools/cloud-sql-mysql-observability.yaml)
- [internal/prebuiltconfigs/tools/cloud-sql-postgres-observability.yaml](internal/prebuiltconfigs/tools/cloud-sql-postgres-observability.yaml)
- [internal/sources/valkey/valkey.go](internal/sources/valkey/valkey.go)
- [internal/sources/valkey/valkey_test.go](internal/sources/valkey/valkey_test.go)
- [internal/tools/alloydbainl/alloydbainl.go](internal/tools/alloydbainl/alloydbainl.go)
- [internal/tools/mssql/mssqlexecutesql/mssqlexecutesql.go](internal/tools/mssql/mssqlexecutesql/mssqlexecutesql.go)
- [internal/tools/mssql/mssqlexecutesql/mssqlexecutesql_test.go](internal/tools/mssql/mssqlexecutesql/mssqlexecutesql_test.go)
- [internal/tools/mssql/mssqllisttables/mssqllisttables.go](internal/tools/mssql/mssqllisttables/mssqllisttables.go)
- [internal/tools/mssql/mssqllisttables/mssqllisttables_test.go](internal/tools/mssql/mssqllisttables/mssqllisttables_test.go)
- [internal/tools/mssql/mssqlsql/mssqlsql.go](internal/tools/mssql/mssqlsql/mssqlsql.go)
- [internal/tools/mssql/mssqlsql/mssqlsql_test.go](internal/tools/mssql/mssqlsql/mssqlsql_test.go)
- [internal/tools/mysql/mysqlcommon/mysqlcommon.go](internal/tools/mysql/mysqlcommon/mysqlcommon.go)
- [internal/tools/mysql/mysqlexecutesql/mysqlexecutesql.go](internal/tools/mysql/mysqlexecutesql/mysqlexecutesql.go)
- [internal/tools/mysql/mysqlgetqueryplan/mysqlgetqueryplan.go](internal/tools/mysql/mysqlgetqueryplan/mysqlgetqueryplan.go)
- [internal/tools/mysql/mysqlgetqueryplan/mysqlgetqueryplan_test.go](internal/tools/mysql/mysqlgetqueryplan/mysqlgetqueryplan_test.go)
- [internal/tools/mysql/mysqllistactivequeries/mysqllistactivequeries.go](internal/tools/mysql/mysqllistactivequeries/mysqllistactivequeries.go)
- [internal/tools/mysql/mysqllistactivequeries/mysqllistactivequeries_test.go](internal/tools/mysql/mysqllistactivequeries/mysqllistactivequeries_test.go)
- [internal/tools/mysql/mysqllisttablefragmentation/mysqllisttablefragmentation.go](internal/tools/mysql/mysqllisttablefragmentation/mysqllisttablefragmentation.go)
- [internal/tools/mysql/mysqllisttablefragmentation/mysqllisttablefragmentation_test.go](internal/tools/mysql/mysqllisttablefragmentation/mysqllisttablefragmentation_test.go)
- [internal/tools/mysql/mysqllisttables/mysqllisttables.go](internal/tools/mysql/mysqllisttables/mysqllisttables.go)
- [internal/tools/mysql/mysqllisttables/mysqllisttables_test.go](internal/tools/mysql/mysqllisttables/mysqllisttables_test.go)
- [internal/tools/mysql/mysqllisttablesmissinguniqueindexes/mysqllisttablesmissinguniqueindexes.go](internal/tools/mysql/mysqllisttablesmissinguniqueindexes/mysqllisttablesmissinguniqueindexes.go)
- [internal/tools/mysql/mysqllisttablesmissinguniqueindexes/mysqllisttablesmissinguniqueindexes_test.go](internal/tools/mysql/mysqllisttablesmissinguniqueindexes/mysqllisttablesmissinguniqueindexes_test.go)
- [internal/tools/mysql/mysqlsql/mysqlsql.go](internal/tools/mysql/mysqlsql/mysqlsql.go)
- [internal/tools/postgres/postgresdatabaseoverview/postgresdatabaseoverview.go](internal/tools/postgres/postgresdatabaseoverview/postgresdatabaseoverview.go)
- [internal/tools/postgres/postgresexecutesql/postgresexecutesql.go](internal/tools/postgres/postgresexecutesql/postgresexecutesql.go)
- [internal/tools/postgres/postgreslistactivequeries/postgreslistactivequeries.go](internal/tools/postgres/postgreslistactivequeries/postgreslistactivequeries.go)
- [internal/tools/postgres/postgreslistavailableextensions/postgreslistavailableextensions.go](internal/tools/postgres/postgreslistavailableextensions/postgreslistavailableextensions.go)
- [internal/tools/postgres/postgreslistindexes/postgreslistindexes.go](internal/tools/postgres/postgreslistindexes/postgreslistindexes.go)
- [internal/tools/postgres/postgreslistinstalledextensions/postgreslistinstalledextensions.go](internal/tools/postgres/postgreslistinstalledextensions/postgreslistinstalledextensions.go)
- [internal/tools/postgres/postgreslistschemas/postgreslistschemas.go](internal/tools/postgres/postgreslistschemas/postgreslistschemas.go)
- [internal/tools/postgres/postgreslistsequences/postgreslistsequences.go](internal/tools/postgres/postgreslistsequences/postgreslistsequences.go)
- [internal/tools/postgres/postgreslisttables/postgreslisttables.go](internal/tools/postgres/postgreslisttables/postgreslisttables.go)
- [internal/tools/postgres/postgreslisttables/postgreslisttables_test.go](internal/tools/postgres/postgreslisttables/postgreslisttables_test.go)
- [internal/tools/postgres/postgreslisttriggers/postgreslisttriggers.go](internal/tools/postgres/postgreslisttriggers/postgreslisttriggers.go)
- [internal/tools/postgres/postgreslistviews/postgreslistviews.go](internal/tools/postgres/postgreslistviews/postgreslistviews.go)
- [internal/tools/postgres/postgressql/postgressql.go](internal/tools/postgres/postgressql/postgressql.go)
- [internal/tools/spanner/spannerexecutesql/spannerexecutesql.go](internal/tools/spanner/spannerexecutesql/spannerexecutesql.go)
- [internal/tools/spanner/spannerlistgraphs/spannerlistgraphs.go](internal/tools/spanner/spannerlistgraphs/spannerlistgraphs.go)
- [internal/tools/spanner/spannerlistgraphs/spannerlistgraphs_test.go](internal/tools/spanner/spannerlistgraphs/spannerlistgraphs_test.go)
- [internal/tools/spanner/spannerlisttables/spannerlisttables.go](internal/tools/spanner/spannerlisttables/spannerlisttables.go)
- [internal/tools/spanner/spannersql/spannersql.go](internal/tools/spanner/spannersql/spannersql.go)
- [internal/tools/tidb/tidbexecutesql/tidbexecutesql.go](internal/tools/tidb/tidbexecutesql/tidbexecutesql.go)
- [internal/tools/tidb/tidbsql/tidbsql.go](internal/tools/tidb/tidbsql/tidbsql.go)
- [internal/tools/valkey/valkey.go](internal/tools/valkey/valkey.go)
- [internal/tools/valkey/valkey_test.go](internal/tools/valkey/valkey_test.go)
- [tests/mariadb/mariadb_integration_test.go](tests/mariadb/mariadb_integration_test.go)

</details>



The MCP Toolbox implements a standardized pattern for SQL-based tools across various relational and distributed databases. This pattern ensures consistent interface semantics for executing queries, managing schemas, and introspecting metadata, regardless of underlying engines like AlloyDB, Spanner, MySQL, Postgres, or MSSQL.

---

## Common SQL Tool Patterns

Relational database sources typically expose three primary categories of SQL-related tools:

| Tool Suffix          | Purpose                                           | Parameter Handling                    |
|---------------------|-------------------------------------------------|-------------------------------------|
| `*-sql`             | Executes a **pre-defined** SQL statement defined in the configuration. | Supports `parameters` (bound variables) and `templateParameters` (string substitution, e.g. table names). [internal/tools/mysql/mysqlsql/mysqlsql.go:50-132]() |
| `*-execute-sql`      | Executes **ad-hoc** SQL queries provided at invocation time, typically by LLM or agent. | Accepts a single `sql` string parameter. Usually annotated as destructive (write capable) except if configured read-only. [internal/tools/spanner/spannerexecutesql/spannerexecutesql.go:45-130]() |
| `*-list-tables`      | Returns comprehensive JSON schema information of user-accessible tables including columns, constraints, indexes. | Supports filters such as `table_names` and output modes like `simple` or `detailed`. Query varies per dialect. [internal/tools/spanner/spannerlisttables/spannerlisttables.go:15-175]() |

### 1. Pre-defined Statement Tools (`*-sql`)

These tools encapsulate complex or business-specific queries, maintained in configuration rather than generated dynamically.

**Implementation Details:**
- **Configuration:** Declares SQL in `statement` field alongside optional `parameters` and `templateParameters`.
- **Template Resolution:** Uses `parameters.ResolveTemplateParams` to perform safe string substitutions on the SQL template.
- **Bound Parameters:** Uses `parameters.GetParams` to extract and bind variables for prepared statements.
- **Execution:** Calls the source's `RunSQL` with the final statement and arguments.
  
This pattern allows parametrized queries for safety and flexibility over static queries.

Supported for MySQL, Postgres, MSSQL, SQLite, Oracle, Spanner, TiDB, CockroachDB, and others.

### 2. Ad-hoc Execution Tools (`*-execute-sql`)

These tools allow direct runtime SQL input, offering agents full dialect expressivity.

**Key Characteristics:**
- Accepts a single `sql` string parameter.
- Marked as destructive by default except when a `readOnly` flag is set.
- The `readOnly` flag triggers safer execution paths, such as using query-only methods and restricting mutation.

Read-only mode for Spanner is a simple boolean [internal/tools/spanner/spannerexecutesql/spannerexecutesql.go:50-114](), while other dialects like Oracle may have more complex handling.

### 3. Metadata and Observability Tools (`*-list-tables`, `*-list-active-queries`)

These tools introspect database catalogs, returning structured JSON describing schemas, tables, columns, and constraints.

**Dialect-aware SQL:**
- Queries vary significantly by dialect due to system catalog differences.
- For example, Spanner switches dialect-specific queries dynamically depending on the `DatabaseDialect()` method value [internal/tools/spanner/spannerlisttables/spannerlisttables.go:98-157]().
- MySQL and Postgres return rich JSON objects with nested arrays of columns and constraints [internal/tools/mysql/mysqllisttables/mysqllisttables.go:32-132]().
- Observability tools like `postgres-list-active-queries` provide useful runtime diagnostics [internal/tools/postgres/postgreslistactivequeries/postgreslistactivequeries.go:31-130]().

---

## Data Flow: Natural Language to SQL Execution Pattern

The diagram below illustrates the standard lifecycle when an LLM or client invokes a pre-defined SQL tool:

### Tool Invocation Lifecycle

```mermaid
sequenceDiagram
    participant LLM as "LLM / Client"
    participant Router as "Toolbox Router (/api/tool/{name}/invoke)"
    participant Tool as "Tool (e.g. mysqlsql.Tool)"
    participant Params as "parameters.Parameters"
    participant Source as "Source Implementation (e.g. MySQL Source)"
    participant DB as "Database (sql.DB, pgxpool, spanner.Client)"

    LLM->>Router: Invoke(tool_name, parameterValues)
    Router->>Tool: Tool.Invoke(ctx, sourceClient, params)
    Note over Tool, Params: Template resolution and parameter binding
    Tool->>Params: ResolveTemplateParams()
    Params-->>Tool: Final SQL statement string
    Tool->>Params: GetParams()
    Params-->>Tool: Slice/Map of bound parameters
    Tool->>Source: RunSQL(ctx, statement, parameters)
    Source->>DB: QueryContext/ExecContext(...)
    DB-->>Source: Rows / ExecResult
    Source-->>Tool: Result or error
    Tool-->>Router: Result JSON or error
    Router-->>LLM: Result response
```

---

## Technical Implementation Details

### The `compatibleSource` Interface

Each SQL tool declares a `compatibleSource` interface specifying required methods from the associated data source. For example, the MySQL `mysqlsql` tool expects:

```go
type compatibleSource interface {
    MySQLPool() *sql.DB
    RunSQL(context.Context, string, []any) (any, error)
}
```

This ensures the tool is only attached to sources that provide appropriate connection or client pools with a `RunSQL` method that can accept SQL statements plus parameters.

Similarly, Spanner tools receive a Spanner client and support dialect awareness to select the appropriate SQL.

### Parameter Handling in Pre-defined SQL Tools

SQL tools distinguish two types of parameters:

1. **`Parameters`:** Bound variables passed as query parameters to prevent injection. These become prepared statement arguments.
2. **`TemplateParameters`:** Used for safe string interpolation directly into the SQL string prior to preparing the statement.

During invocation:
- The raw SQL in the `statement` field is processed through `parameters.ResolveTemplateParams` substituting any `templateParameters` from invocation inputs.
- The remaining `parameters` are extracted and passed as bound variables.

This split ensures flexibility + security for dynamic SQL templates.

### `*-execute-sql` Tools

These tools accept an unstructured SQL string and execute it directly. Because this allows arbitrary queries, annotations mark them as "destructive" by default. A `readOnly` flag can override this to safer execution paths.

Invocation just forwards the provided SQL string as-is to the `RunSQL` function of the compatible source.

### Dialect Differences & Constraints

| Database/System        | Parameter Style                     | Metadata Queries                                  |
|-----------------------|-----------------------------------|--------------------------------------------------|
| Postgres              | Positional: `$1`, `$2`, ...       | `INFORMATION_SCHEMA` + `pg_catalog` views         |
| MySQL                 | Positional placeholders: `?`      | `INFORMATION_SCHEMA`                              |
| MSSQL                 | Named parameters: `@p1`, `@param` | `sys.tables`, `sys.columns`                       |
| Spanner (Dual Dialect)| Named parameters: `@param`         | `INFORMATION_SCHEMA` (supports `googlesql` and `postgresql`) dialects |
| Oracle                | Positional: `:1`, `:2`, ...       | `ALL_TAB_COLUMNS`, `ALL_CONSTRAINTS` catalogs    |
| TiDB                  | Positional: `?`                   | Compatible with MySQL system tables               |

### Dialect-Aware Metadata Queries Example

The Spanner `spanner-list-tables` tool dynamically switches SQL based on dialect:

```go
func getStatement(dialect string) string {
	switch strings.ToLower(dialect) {
	case "postgresql":
		return postgresqlStatement
	case "googlesql":
		return googleSQLStatement
	default:
		return googleSQLStatement
	}
}
```

[internal/tools/spanner/spannerlisttables/spannerlisttables.go:98-157]()

This ensures correctness regardless of selected dialect.

### AlloyDB AI Natural Language Tool

The `alloydb-ai-nl` tool wraps natural language queries against AlloyDB using a crafted SQL function call. It builds a SQL statement embedding the NL question, NL config, and parameters into the SQL call:

```sql
SELECT alloydb_ai_nl.execute_nl_query(
    nl_question => $1,
    nl_config_id => $2,
    param_names => ARRAY['param1', ...],
    param_values => ARRAY['val1', ...]
);
```

Parameters are automatically escaped and mapped, allowing users to query using natural language via SQL ecosystem tools.

This is specialized to AlloyDB AI NL extension and enforces parameterized safety while allowing rich NL queries.  
[source: internal/tools/alloydbainl/alloydbainl.go:66-113]()

---

## Technical Entity Associations

### SQL Source and Tool Association

```mermaid
classDiagram
    class ToolConfig {
        <<interface>>
        +ToolConfigType() string
        +Initialize(context.Context) Tool
    }
    class Tool {
        <<interface>>
        +Invoke(context.Context, Source, parameters.ParamValues, AccessToken) (any, ToolboxError)
        +ValidateSource(Source) error
    }
    class MySQLTool {
        +Config Cfg
        +Invoke()
    }
    class MySQLSource {
        +MySQLPool() *sql.DB
        +RunSQL(ctx, sql string, params []any) (any, error)
    }
    class Source {
        <<interface>>
        +SourceType() string
    }

    ToolConfig <|.. Config : "Implements"
    Tool <|.. Tool : "Implements"
    Config --> Tool : "Initialize() returns Tool"
    Tool ..> Source : "Uses via compatibleSource interface"
    MySQLTool ..> MySQLSource : "Casts Source to compatibleSource"
```

This class diagram shows the compile-time type checks ensuring tool/source compatibility.

---

## Summary

- The MCP Toolbox provides a uniform model for SQL-related tools with consistent parameter handling abstractions.
- Pre-defined SQL tools (`*-sql`) combine template substitution and bound variables for flexibility and safety.
- Ad-hoc SQL execution tools (`*-execute-sql`) enable direct dynamic query execution, with explicit support for read-only modes.
- Metadata tools (`*-list-tables`, etc.) introspect schemas with dialect-specific SQL, often returning JSON-rich results.
- Dialect-aware dispatch and parameter binding accommodate the nuances among Postgres, MySQL, MSSQL, Spanner, Oracle, and others.
- Specialized tools like AlloyDB AI NL provide advanced natural language SQL integrations.
  
These patterns facilitate building cross-database agent skills and diagnostics that behave uniformly regardless of backend.

---

Sources:  
- internal/tools/mysql/mysqlsql/mysqlsql.go:15-132  
- internal/tools/mysql/mysqlexecutesql/mysqlexecutesql.go:15-145  
- internal/tools/spanner/spannerexecutesql/spannerexecutesql.go:15-135  
- internal/tools/spanner/spannerlisttables/spannerlisttables.go:15-157  
- internal/tools/postgres/postgreslistactivequeries/postgreslistactivequeries.go:15-130  
- internal/tools/alloydbainl/alloydbainl.go:15-141  
- internal/tools/spanner/spannersql/spannersql.go:15-178  
- internal/sources/oracle/oracle.go:130-192

---

# Page: BigQuery Tools

# BigQuery Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/integrations/bigquery/tools/bigquery-analyze-contribution.md](docs/en/integrations/bigquery/tools/bigquery-analyze-contribution.md)
- [docs/en/integrations/bigquery/tools/bigquery-conversational-analytics.md](docs/en/integrations/bigquery/tools/bigquery-conversational-analytics.md)
- [docs/en/integrations/bigquery/tools/bigquery-execute-sql.md](docs/en/integrations/bigquery/tools/bigquery-execute-sql.md)
- [docs/en/integrations/bigquery/tools/bigquery-forecast.md](docs/en/integrations/bigquery/tools/bigquery-forecast.md)
- [docs/en/integrations/bigquery/tools/bigquery-get-dataset-info.md](docs/en/integrations/bigquery/tools/bigquery-get-dataset-info.md)
- [docs/en/integrations/bigquery/tools/bigquery-get-table-info.md](docs/en/integrations/bigquery/tools/bigquery-get-table-info.md)
- [docs/en/integrations/bigquery/tools/bigquery-list-table-ids.md](docs/en/integrations/bigquery/tools/bigquery-list-table-ids.md)
- [internal/tools/bigquery/bigqueryanalyzecontribution/bigqueryanalyzecontribution.go](internal/tools/bigquery/bigqueryanalyzecontribution/bigqueryanalyzecontribution.go)
- [internal/tools/bigquery/bigqueryanalyzecontribution/bigqueryanalyzecontribution_test.go](internal/tools/bigquery/bigqueryanalyzecontribution/bigqueryanalyzecontribution_test.go)
- [internal/tools/bigquery/bigquerycommon/mock_source.go](internal/tools/bigquery/bigquerycommon/mock_source.go)
- [internal/tools/bigquery/bigquerycommon/table_name_parser.go](internal/tools/bigquery/bigquerycommon/table_name_parser.go)
- [internal/tools/bigquery/bigquerycommon/table_name_parser_test.go](internal/tools/bigquery/bigquerycommon/table_name_parser_test.go)
- [internal/tools/bigquery/bigquerycommon/util.go](internal/tools/bigquery/bigquerycommon/util.go)
- [internal/tools/bigquery/bigquerycommon/util_test.go](internal/tools/bigquery/bigquerycommon/util_test.go)
- [internal/tools/bigquery/bigquerycommon/validators_test.go](internal/tools/bigquery/bigquerycommon/validators_test.go)
- [internal/tools/bigquery/bigqueryconversationalanalytics/bigqueryconversationalanalytics.go](internal/tools/bigquery/bigqueryconversationalanalytics/bigqueryconversationalanalytics.go)
- [internal/tools/bigquery/bigqueryexecutesql/bigqueryexecutesql.go](internal/tools/bigquery/bigqueryexecutesql/bigqueryexecutesql.go)
- [internal/tools/bigquery/bigqueryexecutesql/bigqueryexecutesql_test.go](internal/tools/bigquery/bigqueryexecutesql/bigqueryexecutesql_test.go)
- [internal/tools/bigquery/bigqueryforecast/bigqueryforecast.go](internal/tools/bigquery/bigqueryforecast/bigqueryforecast.go)
- [internal/tools/bigquery/bigqueryforecast/bigqueryforecast_test.go](internal/tools/bigquery/bigqueryforecast/bigqueryforecast_test.go)
- [internal/tools/bigquery/bigquerygetdatasetinfo/bigquerygetdatasetinfo.go](internal/tools/bigquery/bigquerygetdatasetinfo/bigquerygetdatasetinfo.go)
- [internal/tools/bigquery/bigquerygettableinfo/bigquerygettableinfo.go](internal/tools/bigquery/bigquerygettableinfo/bigquerygettableinfo.go)
- [internal/tools/bigquery/bigquerylistdatasetids/bigquerylistdatasetids.go](internal/tools/bigquery/bigquerylistdatasetids/bigquerylistdatasetids.go)
- [internal/tools/bigquery/bigquerylisttableids/bigquerylisttableids.go](internal/tools/bigquery/bigquerylisttableids/bigquerylisttableids.go)
- [internal/tools/bigquery/bigquerysql/bigquerysql.go](internal/tools/bigquery/bigquerysql/bigquerysql.go)
- [tests/bigquery/bigquery_integration_test.go](tests/bigquery/bigquery_integration_test.go)

</details>



The BigQuery toolset provides a comprehensive suite of tools for interacting with Google Cloud BigQuery, ranging from standard SQL execution and metadata discovery to advanced analytical features like time-series forecasting, contribution analysis, and conversational data insights.

## BigQuery Source Configuration

All BigQuery tools require a configured `bigquery` source. The source manages authentication (ADC, Service Account Impersonation, or Client OAuth), project defaults, and security restrictions such as `writeMode` and `allowedDatasets`.

### Implementation Details

The BigQuery source is initialized via the `Config` struct and registered in the global source registry.

| Field             | Description                                                                              |
|-------------------|------------------------------------------------------------------------------------------|
| `project`         | The default GCP project ID [internal/sources/bigquery/bigquery.go:87]()                  |
| `writeMode`       | `blocked` (SELECT only), `protected` (writes only to session temp datasets), or `allowed` (default) [internal/sources/bigquery/bigquery.go:51-58]() |
| `allowedDatasets` | A list of `project.dataset` or `dataset` strings to restrict access                     |
| `useClientOAuth`  | Enables passing the end-user's OAuth token via request headers                          |
| `maximumBytesBilled` | Limits the query cost by setting the maximum bytes billed                              |

The source interface exposes methods like `BigQueryClient()`, `BigQuerySession()`, `RetrieveClientAndService()`, dataset validation, and authorization controls essential for tools to interact with BigQuery safely.

**Sources:** [internal/sources/bigquery/bigquery.go:46-152](), [internal/sources/bigquery/bigquery_test.go:32-55]()

---

## SQL Execution Tools

### bigquery-sql

Executes a pre-defined SQL statement with support for both standard parameters and template parameters. Template parameters are resolved before the query is sent to BigQuery, allowing for dynamic table names or structural changes.

#### Data Flow

```mermaid
sequenceDiagram
    participant Client as "Client / Agent"
    participant Tool as "bigquerysql.Tool"
    participant Source as "bigquery.Source"
    participant BigQueryAPI as "BigQuery API"

    Client->>Tool: Invoke (with parameters)
    Tool->>Source: RetrieveClientAndService(accessToken)
    Source-->>Tool: *bigquery.Client & *bigqueryrestapi.Service
    Tool->>Tool: Resolve Template Parameters
    Tool->>BigQueryAPI: DryRunQuery (validate syntax)
    BigQueryAPI-->>Tool: Dry run statistics
    Tool->>Source: RunSQL with final statement and parameters
    Source-->>Tool: Query Result
    Tool-->>Client: Return Result
```

- Template parameters allow dynamic SQL customization at runtime.
- Parameters are converted to BigQuery query parameters.
- Dry-run is performed to validate SQL and cost estimate.
- The query executes only if validation succeeds.

**Sources:** [internal/tools/bigquery/bigquerysql/bigquerysql.go:61-69](), [internal/tools/bigquery/bigquerysql/bigquerysql.go:121-165]()

---

### bigquery-execute-sql

Allows agents to execute ad-hoc SQL with built-in safety checks based on the source's `writeMode` and `allowedDatasets`.

#### Key Features

- **Dry Run Validation:** Supports a `dry_run` boolean parameter; when true, returns execution statistics but does not run the query.
- **Write Modes:**
  - `blocked`: Restricts queries to `SELECT` statements only.
  - `protected`: Write operations only allowed in an anonymous dataset within a BigQuery session identified by `session_id`.
- **Dataset Restrictions:** If `allowedDatasets` is configured, the tool validates that all referenced datasets in the query are within the allow list. Explicit disallowed dataset references or unqualified table references to disallowed datasets are blocked.

#### Data Flow

```mermaid
sequenceDiagram
    participant Agent as "LLM / Client"
    participant Tool as "bigqueryexecutesql.Tool"
    participant Source as "bigquery.Source"
    participant BQ as "BigQuery API"

    Agent->>Tool: Invoke(sql, dry_run)
    Tool->>Source: RetrieveClientAndService(accessToken)
    Source-->>Tool: *bigquery.Client, *bigqueryrestapi.Service
    
    Tool->>BQ: DryRunQuery(sql)
    BQ-->>Tool: JobStatistics (StatementType, ReferencedTables)
    
    Note over Tool: Enforce WriteMode (blocked/protected) policies
    Note over Tool: Validate ReferencedTables against allowedDatasets
    
    alt dry_run == true
        Tool-->>Agent: Return DryRun Stats
    else dry_run == false
        Tool->>Source: RunSQL(statement)
        BQ-->>Tool: Result Rows
        Tool-->>Agent: JSON Result
    end
```

**Sources:** [internal/tools/bigquery/bigqueryexecutesql/bigqueryexecutesql.go:64-69](), [internal/tools/bigquery/bigqueryexecutesql/bigqueryexecutesql.go:120-210](), [internal/tools/bigquery/bigquerycommon/util.go:75-176]()

---

## Advanced Analytical Tools

### bigquery-conversational-analytics (GDA)

Integrates with Gemini Data Analytics (GDA) to provide natural language insights directly over BigQuery tables.

- Sends user queries appended with strict instructions to provide plain text answers with no visualization.
- Accepts a JSON string parameter `table_references` defining relevant BigQuery tables.
- Validates whether all tables belong to allowed datasets.
- Authenticates via either client OAuth or server credentials.

```mermaid
sequenceDiagram
    participant Client as "Client / Agent"
    participant Tool as "bigqueryconversationalanalytics.Tool"
    participant Source as "bigquery.Source"
    participant GDAAPI as "Gemini Data Analytics API"

    Client->>Tool: Invoke(user_query_with_context, table_references)
    Tool->>Source: Retrieve TokenSource (OAuth or Service Account)
    Tool->>GDAAPI: POST chat request with JSON payload
    GDAAPI-->>Tool: Response text (plain, no charts)
    Tool-->>Client: Return response
```

**Sources:** [internal/tools/bigquery/bigqueryconversationalanalytics/bigqueryconversationalanalytics.go:37-46](), [internal/tools/bigquery/bigqueryconversationalanalytics/bigqueryconversationalanalytics.go:165-230]()

---

### bigquery-forecast

Provides time-series forecasting capabilities leveraging BigQuery ML.

- Accepts historical data as SQL or query.
- Parameters include `history_data`, `timestamp_col`, `data_col`, `id_cols`, and forecast `horizon`.
- Validates column names using safe BigQuery identifier rules.
- Uses a session for isolated write operations.
- Constructs and runs SQL to generate forecasts.

**Sources:** [internal/tools/bigquery/bigqueryforecast/bigqueryforecast.go:34-42](), [internal/tools/bigquery/bigqueryforecast/bigqueryforecast.go:117-192]()

---

### bigquery-analyze-contribution

Performs contribution analysis on metric changes between groups using BigQuery ML.

- Parameters include input dataset, contribution metric, test group column, dimension IDs, pruning options.
- Creates a unique model ID per invocation.
- Validates parameters including column name safety.
- Runs SQL for contribution analysis and returns results.

**Sources:** [internal/tools/bigquery/bigqueryanalyzecontribution/bigqueryanalyzecontribution.go:36-42](), [internal/tools/bigquery/bigqueryanalyzecontribution/bigqueryanalyzecontribution.go:117-180]()

---

## Metadata & Discovery Tools

Tools for exploratory metadata access to BigQuery projects, datasets, and tables.

| Tool Type                | Description                      | Key Parameters                          |
|--------------------------|--------------------------------|---------------------------------------|
| `bigquery-list-dataset-ids` | List datasets in a project      | `project`                             |
| `bigquery-list-table-ids`   | List tables within a dataset    | `project`, `dataset`                  |
| `bigquery-get-dataset-info` | Fetch dataset metadata          | `project`, `dataset`                  |
| `bigquery-get-table-info`   | Fetch table schema and metadata | `project`, `dataset`, `table`         |

These tools respect dataset allow-lists and require project and dataset parameters accordingly, providing access to metadata objects such as dataset expiration, location, and table schemas.

**Sources:** 
- [internal/tools/bigquery/bigquerylistdatasetids/bigquerylistdatasetids.go:50-190]()
- [internal/tools/bigquery/bigquerylisttableids/bigquerylisttableids.go:35-195]()
- [internal/tools/bigquery/bigquerygetdatasetinfo/bigquerygetdatasetinfo.go:50-190]()
- [internal/tools/bigquery/bigquerygettableinfo/bigquerygettableinfo.go:50-190]()

---

## Utility Functions in bigquerycommon

The `bigquerycommon` package provides shared functions used by multiple BigQuery tools:

- `DryRunQuery`: Uses BigQuery REST API to perform a dry-run of a SQL statement for validation and metadata, without execution.
- `ValidateQueryAgainstAllowedDatasets`: Validates that a SQL query's referenced tables are within the allowed datasets to enforce security.
- `ValidColumnParam` & `ValidTableID`: Ensures that column and table identifiers conform to BigQuery naming rules to prevent injection or malformed SQL.
- Lexical scanning helpers to detect explicit table references in SQL and handle authorized views correctly.

**Sources:** [internal/tools/bigquery/bigquerycommon/util.go:30-180](), [internal/tools/bigquery/bigquerycommon/util_test.go:30-120]()

---

## Architecture Diagrams

### Tool Registration & Source Interface Binding
Shows how BigQuery tools register themselves and require a compatible BigQuery source interface.

```mermaid
graph TD
    subgraph "Code Entities"
        REG["tools.Register(resourceType, newConfig)"]
        BQS["bigquerysql.Tool"]
        BQE["bigqueryexecutesql.Tool"]
        BQC["bigqueryconversationalanalytics.Tool"]
        BQF["bigqueryforecast.Tool"]
        BAC["bigqueryanalyzecontribution.Tool"]

        IFACE["compatibleSource Interface"]
        SRC["bigquery.Source"]
    end

    subgraph "Natural Language Space"
        T1["bigquery-sql"]
        T2["bigquery-execute-sql"]
        T3["bigquery-conversational-analytics"]
        T4["bigquery-forecast"]
        T5["bigquery-analyze-contribution"]

        S1["BigQuery Data Source"]
    end

    T1 --> REG
    T2 --> REG
    T3 --> REG
    T4 --> REG
    T5 --> REG

    REG --> BQS
    REG --> BQE
    REG --> BQC
    REG --> BQF
    REG --> BAC

    BQS -- "depends on" --> IFACE
    BQE -- "depends on" --> IFACE
    BQC -- "depends on" --> IFACE
    BQF -- "depends on" --> IFACE
    BAC -- "depends on" --> IFACE

    SRC -- "implements" --> IFACE
    S1 --> SRC
```

**Sources:** 
- [internal/tools/bigquery/bigquerysql/bigquerysql.go:38-42]()
- [internal/tools/bigquery/bigqueryexecutesql/bigqueryexecutesql.go:37-41]()
- [internal/tools/bigquery/bigqueryconversationalanalytics/bigqueryconversationalanalytics.go:48-52]()
- [internal/tools/bigquery/bigqueryforecast/bigqueryforecast.go:36-40]()
- [internal/tools/bigquery/bigqueryanalyzecontribution/bigqueryanalyzecontribution.go:37-41]()
- [internal/sources/bigquery/bigquery.go:161-180]()

---

### Invocation Flow: bigquery-execute-sql

Illustrates ad-hoc SQL execution tool invocation with dry-run validation and write mode enforcement.

```mermaid
sequenceDiagram
    participant Agent as "LLM / Client"
    participant Tool as "bigqueryexecutesql.Tool"
    participant Source as "bigquery.Source"
    participant BQ as "BigQuery API"

    Agent->>Tool: Invoke(sql, dry_run)
    Tool->>Source: RetrieveClientAndService(accessToken)
    Source-->>Tool: *bigquery.Client, *bigqueryrestapi.Service
    
    Tool->>BQ: DryRunQuery(sql)
    BQ-->>Tool: JobStatistics (StatementType, ReferencedTables)
    
    Note over Tool: Check StatementType vs WriteMode
    Note over Tool: Validate ReferencedTables vs allowedDatasets
    
    alt dry_run == true
        Tool-->>Agent: Return DryRun Stats
    else dry_run == false
        Tool->>Source: RunSQL(statement)
        BQ-->>Tool: Result Rows
        Tool-->>Agent: JSON Result
    end
```

**Sources:** 
- [internal/tools/bigquery/bigqueryexecutesql/bigqueryexecutesql.go:120-210]()
- [internal/sources/bigquery/bigquery.go:198-210]()
- [internal/tools/bigquery/bigquerycommon/util.go:75-176]()

---

# Summary

The BigQuery tools in MCP Toolbox form a robust ecosystem supporting:

- Safe SQL execution with parameterization, template substitution, and access controls (`bigquery-sql`, `bigquery-execute-sql`).
- Interactive conversational querying using Gemini Data Analytics (`bigquery-conversational-analytics`).
- Custom analytical workloads like forecasting (`bigquery-forecast`) and contribution analysis (`bigquery-analyze-contribution`).
- Metadata discovery for datasets and tables for agent introspection.

They leverage common source-level abstractions and BigQuery client APIs, adhere to security policies configured in the source, and offer extensible parameter handling.

**Sources:** Entire contents of this page, compiled from respective sources listed after each section.

---

# Page: NoSQL & Graph Tool Types

# NoSQL & Graph Tool Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/integrations/firestore/tools/firestore-mongodb-execute-mql.md](docs/en/integrations/firestore/tools/firestore-mongodb-execute-mql.md)
- [docs/en/integrations/firestore/tools/firestore-mongodb-get-schema.md](docs/en/integrations/firestore/tools/firestore-mongodb-get-schema.md)
- [internal/sources/couchbase/couchbase.go](internal/sources/couchbase/couchbase.go)
- [internal/sources/couchbase/couchbase_test.go](internal/sources/couchbase/couchbase_test.go)
- [internal/sources/dgraph/dgraph.go](internal/sources/dgraph/dgraph.go)
- [internal/sources/dgraph/dgraph_test.go](internal/sources/dgraph/dgraph_test.go)
- [internal/sources/elasticsearch/elasticsearch.go](internal/sources/elasticsearch/elasticsearch.go)
- [internal/sources/elasticsearch/elasticsearch_test.go](internal/sources/elasticsearch/elasticsearch_test.go)
- [internal/sources/firebird/firebird.go](internal/sources/firebird/firebird.go)
- [internal/sources/firestore/firestore.go](internal/sources/firestore/firestore.go)
- [internal/sources/firestore/firestore_test.go](internal/sources/firestore/firestore_test.go)
- [internal/sources/mongodb/mongodb.go](internal/sources/mongodb/mongodb.go)
- [internal/sources/neo4j/neo4j.go](internal/sources/neo4j/neo4j.go)
- [internal/tools/couchbase/couchbase.go](internal/tools/couchbase/couchbase.go)
- [internal/tools/couchbase/couchbase_test.go](internal/tools/couchbase/couchbase_test.go)
- [internal/tools/dgraph/dgraph.go](internal/tools/dgraph/dgraph.go)
- [internal/tools/dgraph/dgraph_test.go](internal/tools/dgraph/dgraph_test.go)
- [internal/tools/elasticsearch/elasticsearchesql/elasticsearchesql.go](internal/tools/elasticsearch/elasticsearchesql/elasticsearchesql.go)
- [internal/tools/elasticsearch/elasticsearchesql/elasticsearchesql_test.go](internal/tools/elasticsearch/elasticsearchesql/elasticsearchesql_test.go)
- [internal/tools/firebird/firebirdexecutesql/firebirdexecutesql.go](internal/tools/firebird/firebirdexecutesql/firebirdexecutesql.go)
- [internal/tools/firebird/firebirdexecutesql/firebirdexecutesql_test.go](internal/tools/firebird/firebirdexecutesql/firebirdexecutesql_test.go)
- [internal/tools/firebird/firebirdsql/firebirdsql.go](internal/tools/firebird/firebirdsql/firebirdsql.go)
- [internal/tools/firebird/firebirdsql/firebirdsql_test.go](internal/tools/firebird/firebirdsql/firebirdsql_test.go)
- [internal/tools/firestore/firestoreadddocuments/firestoreadddocuments.go](internal/tools/firestore/firestoreadddocuments/firestoreadddocuments.go)
- [internal/tools/firestore/firestoredeletedocuments/firestoredeletedocuments.go](internal/tools/firestore/firestoredeletedocuments/firestoredeletedocuments.go)
- [internal/tools/firestore/firestoregetdocuments/firestoregetdocuments.go](internal/tools/firestore/firestoregetdocuments/firestoregetdocuments.go)
- [internal/tools/firestore/firestoregetrules/firestoregetrules.go](internal/tools/firestore/firestoregetrules/firestoregetrules.go)
- [internal/tools/firestore/firestorelistcollections/firestorelistcollections.go](internal/tools/firestore/firestorelistcollections/firestorelistcollections.go)
- [internal/tools/firestore/firestorequery/firestorequery.go](internal/tools/firestore/firestorequery/firestorequery.go)
- [internal/tools/firestore/firestorequerycollection/firestorequerycollection.go](internal/tools/firestore/firestorequerycollection/firestorequerycollection.go)
- [internal/tools/firestore/firestoreupdatedocument/firestoreupdatedocument.go](internal/tools/firestore/firestoreupdatedocument/firestoreupdatedocument.go)
- [internal/tools/firestore/firestoreupdatedocument/firestoreupdatedocument_test.go](internal/tools/firestore/firestoreupdatedocument/firestoreupdatedocument_test.go)
- [internal/tools/firestore/firestorevalidaterules/firestorevalidaterules.go](internal/tools/firestore/firestorevalidaterules/firestorevalidaterules.go)
- [internal/tools/firestore/util/converter.go](internal/tools/firestore/util/converter.go)
- [internal/tools/firestore/util/converter_test.go](internal/tools/firestore/util/converter_test.go)
- [internal/tools/firestoremongodb/firestoremongodbexecutemql/firestoremongodbexecutemql.go](internal/tools/firestoremongodb/firestoremongodbexecutemql/firestoremongodbexecutemql.go)
- [internal/tools/firestoremongodb/firestoremongodbexecutemql/firestoremongodbexecutemql_test.go](internal/tools/firestoremongodb/firestoremongodbexecutemql/firestoremongodbexecutemql_test.go)
- [internal/tools/firestoremongodb/firestoremongodbgetschema/firestoremongodbgetschema.go](internal/tools/firestoremongodb/firestoremongodbgetschema/firestoremongodbgetschema.go)
- [internal/tools/firestoremongodb/firestoremongodbgetschema/firestoremongodbgetschema_test.go](internal/tools/firestoremongodb/firestoremongodbgetschema/firestoremongodbgetschema_test.go)
- [internal/tools/mongodb/mongodbaggregate/mongodbaggregate.go](internal/tools/mongodb/mongodbaggregate/mongodbaggregate.go)
- [internal/tools/mongodb/mongodbaggregate/mongodbaggregate_test.go](internal/tools/mongodb/mongodbaggregate/mongodbaggregate_test.go)
- [internal/tools/mongodb/mongodbdeletemany/mongodbdeletemany.go](internal/tools/mongodb/mongodbdeletemany/mongodbdeletemany.go)
- [internal/tools/mongodb/mongodbdeleteone/mongodbdeleteone.go](internal/tools/mongodb/mongodbdeleteone/mongodbdeleteone.go)
- [internal/tools/mongodb/mongodbfind/mongodbfind.go](internal/tools/mongodb/mongodbfind/mongodbfind.go)
- [internal/tools/mongodb/mongodbfind/mongodbfind_test.go](internal/tools/mongodb/mongodbfind/mongodbfind_test.go)
- [internal/tools/mongodb/mongodbfindone/mongodbfindone.go](internal/tools/mongodb/mongodbfindone/mongodbfindone.go)
- [internal/tools/mongodb/mongodbfindone/mongodbfindone_test.go](internal/tools/mongodb/mongodbfindone/mongodbfindone_test.go)
- [internal/tools/mongodb/mongodbinsertmany/mongodbinsertmany.go](internal/tools/mongodb/mongodbinsertmany/mongodbinsertmany.go)
- [internal/tools/mongodb/mongodbinsertone/mongodbinsertone.go](internal/tools/mongodb/mongodbinsertone/mongodbinsertone.go)
- [internal/tools/mongodb/mongodbupdatemany/mongodbupdatemany.go](internal/tools/mongodb/mongodbupdatemany/mongodbupdatemany.go)
- [internal/tools/mongodb/mongodbupdateone/mongodbupdateone.go](internal/tools/mongodb/mongodbupdateone/mongodbupdateone.go)
- [internal/tools/neo4j/neo4jcypher/neo4jcypher.go](internal/tools/neo4j/neo4jcypher/neo4jcypher.go)
- [internal/tools/neo4j/neo4jcypher/neo4jcypher_test.go](internal/tools/neo4j/neo4jcypher/neo4jcypher_test.go)
- [internal/tools/neo4j/neo4jexecutecypher/neo4jexecutecypher.go](internal/tools/neo4j/neo4jexecutecypher/neo4jexecutecypher.go)
- [internal/tools/neo4j/neo4jschema/cache/cache.go](internal/tools/neo4j/neo4jschema/cache/cache.go)
- [internal/tools/neo4j/neo4jschema/cache/cache_test.go](internal/tools/neo4j/neo4jschema/cache/cache_test.go)
- [internal/tools/neo4j/neo4jschema/helpers/helpers.go](internal/tools/neo4j/neo4jschema/helpers/helpers.go)
- [internal/tools/neo4j/neo4jschema/helpers/helpers_test.go](internal/tools/neo4j/neo4jschema/helpers/helpers_test.go)
- [internal/tools/neo4j/neo4jschema/neo4jschema.go](internal/tools/neo4j/neo4jschema/neo4jschema.go)
- [internal/tools/neo4j/neo4jschema/neo4jschema_test.go](internal/tools/neo4j/neo4jschema/neo4jschema_test.go)
- [internal/tools/neo4j/neo4jschema/types/types.go](internal/tools/neo4j/neo4jschema/types/types.go)
- [tests/elasticsearch/elasticsearch_integration_test.go](tests/elasticsearch/elasticsearch_integration_test.go)
- [tests/embedding.go](tests/embedding.go)
- [tests/firestore/firestore_integration_test.go](tests/firestore/firestore_integration_test.go)
- [tests/firestoremongodb/firestore_mongodb_integration_test.go](tests/firestoremongodb/firestore_mongodb_integration_test.go)
- [tests/mongodb/mongodb_integration_test.go](tests/mongodb/mongodb_integration_test.go)
- [tests/neo4j/neo4j_integration_test.go](tests/neo4j/neo4j_integration_test.go)
- [tests/option.go](tests/option.go)
- [tests/redis/redis_test.go](tests/redis/redis_test.go)
- [tests/valkey/valkey_test.go](tests/valkey/valkey_test.go)

</details>



This page documents the specialized tool implementations designed for NoSQL, Graph, and document-oriented databases. Unlike traditional relational SQL tools, these tools manage diverse query languages such as MongoDB's JSON BSON queries, Neo4j's Cypher, Dgraph's DQL, Firestore's document and collection operations, Redis/Valkey key-value commands, Cassandra's CQL, Bigtable SQL, Elasticsearch's ESQL, Couchbase, and FalkorDB. The tooling abstracts backend-specific details through template-driven parameters and enforces validation and security mechanisms when applicable.

## MongoDB Tools

The MongoDB toolset covers comprehensive CRUD operations and aggregation pipelines. Each tool uses dynamic JSON templates populated with user parameters to build MongoDB queries or updates, leveraging BSON serialization for execution.

### CRUD Implementation

MongoDB tools implement the `tools.Tool` interface and expect the source to implement certain interfaces exposing the MongoDB client and operation methods. The typical workflow involves:

- Parsing the configuration YAML into a `Config` struct.
- Validating required parameters and collection constraints via `mongodbcommon`.
- Using template parameter resolution (`parameters.PopulateTemplateWithJSON`) to construct JSON strings for filters, projections, sorts, updates.
- Delegating to the source's methods (e.g., `Find()`, `FindOne()`, `UpdateOne()`, `DeleteOne()`, `Aggregate()`) for actual DB interaction.

| Tool Type               | Package                  | Description                                           |
|-------------------------|--------------------------|-------------------------------------------------------|
| `mongodb-find`           | `mongodbfind`            | Find multiple documents with sorting, projection, limit support [internal/tools/mongodb/mongodbfind/mongodbfind.go:33-35]() |
| `mongodb-find-one`       | `mongodbfindone`          | Find a single document matching a filter [internal/tools/mongodb/mongodbfindone/mongodbfindone.go:33-35]()           |
| `mongodb-insert-one`     | `mongodbinsertone`        | Insert a single document [internal/tools/mongodb/mongodbinsertone/mongodbinsertone.go:30-32]()                      |
| `mongodb-insert-many`    | `mongodbinsertmany`       | Insert multiple documents [internal/tools/mongodb/mongodbinsertmany/mongodbinsertmany.go:30-32]()                    |
| `mongodb-update-one`     | `mongodbupdateone`         | Update one document with optional upsert [internal/tools/mongodb/mongodbupdateone/mongodbupdateone.go:30-32]()        |
| `mongodb-update-many`    | `mongodbupdatemany`        | Update many documents matching a filter [internal/tools/mongodb/mongodbupdatemany/mongodbupdatemany.go:30-32]()      |
| `mongodb-delete-one`     | `mongodbdeleteone`         | Delete one document [internal/tools/mongodb/mongodbdeleteone/mongodbdeleteone.go:30-32]()                            |
| `mongodb-delete-many`    | `mongodbdeletemany`        | Delete multiple documents [internal/tools/mongodb/mongodbdeletemany/mongodbdeletemany.go:30-32]()                    |
| `mongodb-aggregate`      | `mongodbaggregate`         | Run aggregation pipeline [internal/tools/mongodb/mongodbaggregate/mongodbaggregate.go:32-34]()                       |

### Data Flow: MongoDB Find

This diagram shows the flow from a natural language request for a find operation to the final MongoDB client call:

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["User: 'Find user Sid in users collection'"]
    end

    subgraph "Code Entity Space"
        Router["REST / MCP Router"]
        Tool["mongodbfind.Tool"]
        Template["parameters.PopulateTemplateWithJSON"]
        Source["sources.mongodb.Source"]
        MongoClient["mongo.Client"]
    end

    NL -->|Invoke REST/MCP| Router
    Router -->|Calls Invoke()| Tool
    Tool -->|Resolves JSON filter| Template
    Template -->|Returns JSON query| Source
    Source -->|Uses BSON API| MongoClient
    MongoClient -->|Returns BSON| Source
    Source -->|Returns array JSON| Router
    Router --> NL
```

Sources: [internal/tools/mongodb/mongodbfind/mongodbfind.go:42-200](), [internal/sources/mongodb/mongodb.go:30-50](), [tests/mongodb/mongodb_integration_test.go:84-158]()

---

## Neo4j Graph Tools

Neo4j tools support execution of Cypher queries with a key focus on read-only enforcement and query validation by analyzing the Cypher statements.

### Cypher Execution & Validation

The `neo4j-execute-cypher` tool accepts arbitrary Cypher query strings, classifies them into read or write queries, and optionally performs dry-run validations:

- `classifier.QueryClassifier` analyzes Cypher to distinguish query types and enforce read-only mode [internal/sources/neo4j/neo4j.go:34-35]().
- Dry-run mode prepends an `EXPLAIN` clause returning a query plan without executing writes [internal/sources/neo4j/neo4j.go:115-153]().
- Query results are transformed into JSON-friendly maps after execution.

### Neo4j Tool Components

```mermaid
graph LR
    subgraph "Tool Layer"
        ExecCypher["neo4jexecutecypher.Tool"]
        Cypher["neo4jcypher.Tool"]
    end

    subgraph "Validation & Security"
        Classifier["classifier.QueryClassifier"]
    end

    subgraph "Source Layer"
        NeoSource["sources.neo4j.Source"]
        Driver["neo4j.Driver"]
    end

    ExecCypher --> Classifier
    Classifier --> NeoSource
    NeoSource --> Driver
```

Sources: [internal/tools/neo4j/neo4jexecutecypher/neo4jexecutecypher.go:90-135](), [internal/sources/neo4j/neo4j.go:110-168](), [tests/neo4j/neo4j_integration_test.go:67-211]()

---

## Firestore Tools

The Firestore toolset interfaces with Google Cloud Firestore, enabling document retrieval, querying, collection operations, rules management, and document modification.

### Firestore Source & Client Initialization

- The source config holds project and optional database info [internal/sources/firestore/firestore.go:63-130]().
- Initialization opens both Firestore client and Firebase Rules client to enable rules validation [internal/sources/firestore/firestore.go:76-96]().
- The source provides methods to build queries, execute them, and flatten Firestore value types to standard JSON [internal/sources/firestore/firestore.go:138-238]().

### Firestore Tool Types Include:

- `firestore-query-collection`: Query documents under a collection path with filters and orderings.
- `firestore-add-documents`: Add multiple documents to a collection.
- `firestore-get-rules`: Retrieve Firestore security rules.
- `firestore-validate-rules`: Test Firestore security rules for correctness.

### Query Execution Data Flow

```mermaid
graph TD
    UserRequest["'Get documents in collection X where age > 30'"]

    ToolInvoke["firestorequerycollection.Tool Invoke()"]
    Source["sources.firestore.Source"]
    FSClient["cloud.google.com/go/firestore.Client"]
    RulesClient["FirebaseRules.Service"]

    UserRequest --> ToolInvoke
    ToolInvoke --> Source
    Source --> FSClient
    FSClient --> Source
    Source --> ToolInvoke
    ToolInvoke --> UserRequest
```

Sources: [internal/sources/firestore/firestore.go:40-238](), [tests/firestore/firestore_integration_test.go:78-142]()

---

## Elasticsearch Tools

The Elasticsearch ESQL tools execute ES|QL statements providing flexible query capabilities with configurable formats (JSON, CSV, etc.).

### Implementation Details

- The `elasticsearchesql.Tool` translates tool parameters into ES|QL requests [internal/tools/elasticsearch/elasticsearchesql/elasticsearchesql.go:50-134]().
- It configures query timeout and format (default 60s and JSON).
- Results are directly returned as parsed JSON.

### Elasticsearch Invocation Flow

```mermaid
graph TD
    NL["User Natural Language Query"]
    ESQLTool["elasticsearchesql.Tool"]
    ESSource["sources.elasticsearch.Source"]
    ESClient["elasticsearch.BaseClient"]

    NL --> ESQLTool
    ESQLTool --> ESSource
    ESSource --> ESClient
    ESClient --> ESSource
    ESSource --> ESQLTool
```

Sources: [internal/tools/elasticsearch/elasticsearchesql/elasticsearchesql.go:109-140](), [tests/elasticsearch/elasticsearch_integration_test.go:120-140](), [internal/sources/elasticsearch/elasticsearch.go:30-50]()

---

## Other NoSQL & Specialized Tools

### Cassandra CQL

- Provides Cassandra Query Language execution through the `cassandra-cql` tool [internal/tools/cassandra/cassandracql/cassandracql.go:30-33]().

### Dgraph DQL

- Supports Dgraph's Graph Query Language (DQL) with graph traversal operations exposed by `dgraph-query` tools [internal/tools/dgraph/dgraph.go:30-33]().

### Redis & Valkey

- Offer basic commands and key-value operations exposed via Redis and Valkey test implementations [tests/redis/redis_test.go:36-50](), [tests/valkey/valkey_test.go:36-50]().

### Couchbase & FalkorDB

- Support document and key-value store interactions for Couchbase and FalkorDB; details in their respective source and tool implementations [internal/tools/couchbase/couchbase.go](), [internal/sources/falkordb/falkordb.go]().

### Bigtable SQL

- Bigtable supports a SQL-like query interface; tooling provides SQL execution and introspection.

---

## Summary Diagram: NoSQL & Graph Tools to Code Entities

```mermaid
graph TB
    NaturalLanguage["Natural Language Query"]

    subgraph "MongoDB Tools"
        MongoFind["mongodbfind.Tool"]
        MongoUpdateOne["mongodbupdateone.Tool"]
        MongoDeleteMany["mongodbdeletemany.Tool"]
        MongoSource["sources.mongodb.Source"]
        MongoClient["mongo.Client"]
    end

    subgraph "Neo4j Tools"
        NeoExecuteCypher["neo4jexecutecypher.Tool"]
        NeoSchemaTool["neo4jschema.Tool"]
        NeoSource["sources.neo4j.Source"]
        NeoDriver["neo4j.Driver"]
        QueryClassifier["classifier.QueryClassifier"]
    end

    subgraph "Firestore Tools"
        FirestoreQueryCollection["firestorequerycollection.Tool"]
        FirestoreAddDocs["firestoreadddocuments.Tool"]
        FirestoreSource["sources.firestore.Source"]
        FirestoreClient["cloud.google.com/go/firestore.Client"]
        RulesClient["firebaseRules.Service"]
    end

    subgraph "Elasticsearch Tools"
        ElasticsearchEsql["elasticsearchesql.Tool"]
        ElasticsearchSource["sources.elasticsearch.Source"]
        ElasticsearchClient["elasticsearch.BaseClient"]
    end

    subgraph "Others"
        CassandraCql["cassandracql.Tool"]
        DgraphQuery["dgraphquery.Tool"]
        RedisTool["redis.Tool"]
        ValkeyTool["valkey.Tool"]
    end

    NaturalLanguage --> MongoFind
    MongoFind --> MongoSource --> MongoClient
    MongoUpdateOne --> MongoSource
    MongoDeleteMany --> MongoSource

    NaturalLanguage --> NeoExecuteCypher
    NeoExecuteCypher --> QueryClassifier --> NeoSource --> NeoDriver
    NeoSchemaTool --> NeoSource

    NaturalLanguage --> FirestoreQueryCollection
    FirestoreQueryCollection --> FirestoreSource --> FirestoreClient
    FirestoreAddDocs --> FirestoreSource --> RulesClient

    NaturalLanguage --> ElasticsearchEsql
    ElasticsearchEsql --> ElasticsearchSource --> ElasticsearchClient

    NaturalLanguage --> CassandraCql
    NaturalLanguage --> DgraphQuery
    NaturalLanguage --> RedisTool
    NaturalLanguage --> ValkeyTool
```

---

This overview covers the wide range of NoSQL and graph database tooling available in MCP Toolbox, emphasizing template-based configuration, strong source-tool interface contracts, and specialized validation and execution flows.

---

Sources:  
- [internal/tools/mongodb/mongodbfind/mongodbfind.go:33-200]()  
- [internal/tools/mongodb/mongodbfindone/mongodbfindone.go:33-164]()  
- [internal/tools/mongodb/mongodbupdateone/mongodbupdateone.go:30-154]()  
- [internal/tools/mongodb/mongodbupdatemany/mongodbupdatemany.go:30-153]()  
- [internal/tools/neo4j/neo4jexecutecypher/neo4jexecutecypher.go:45-135]()  
- [internal/sources/neo4j/neo4j.go:30-168]()  
- [internal/sources/firestore/firestore.go:30-238]()  
- [internal/tools/elasticsearch/elasticsearchesql/elasticsearchesql.go:50-140]()  
- [internal/tools/cassandra/cassandracql/cassandracql.go:30-33]()  
- [internal/tools/dgraph/dgraph.go:30-33]()  
- [tests/mongodb/mongodb_integration_test.go:84-158]()  
- [tests/neo4j/neo4j_integration_test.go:67-211]()  
- [tests/firestore/firestore_integration_test.go:78-142]()  
- [tests/elasticsearch/elasticsearch_integration_test.go:120-140]()  
- [tests/redis/redis_test.go:36-50]()  
- [tests/valkey/valkey_test.go:36-50]()

---

# Page: Cloud Service & Admin Tools

# Cloud Service & Admin Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/integrations/cloudgda/prebuilt-configs/_index.md](docs/en/integrations/cloudgda/prebuilt-configs/_index.md)
- [docs/en/integrations/cloudgda/prebuilt-configs/conversational-analytics-with-data-agent.md](docs/en/integrations/cloudgda/prebuilt-configs/conversational-analytics-with-data-agent.md)
- [docs/en/integrations/cloudgda/tools/cloud-gda-query.md](docs/en/integrations/cloudgda/tools/cloud-gda-query.md)
- [docs/en/integrations/cloudgda/tools/conversational-analytics-list-accessible-data-agents.md](docs/en/integrations/cloudgda/tools/conversational-analytics-list-accessible-data-agents.md)
- [docs/en/integrations/http/source.md](docs/en/integrations/http/source.md)
- [docs/en/integrations/http/tools/http-tool.md](docs/en/integrations/http/tools/http-tool.md)
- [internal/prebuiltconfigs/tools/alloydb-postgres-admin.yaml](internal/prebuiltconfigs/tools/alloydb-postgres-admin.yaml)
- [internal/prebuiltconfigs/tools/conversational-analytics-with-data-agent.yaml](internal/prebuiltconfigs/tools/conversational-analytics-with-data-agent.yaml)
- [internal/prebuiltconfigs/tools/elasticsearch.yaml](internal/prebuiltconfigs/tools/elasticsearch.yaml)
- [internal/prebuiltconfigs/tools/mindsdb.yaml](internal/prebuiltconfigs/tools/mindsdb.yaml)
- [internal/prebuiltconfigs/tools/serverless-spark.yaml](internal/prebuiltconfigs/tools/serverless-spark.yaml)
- [internal/sources/alloydbadmin/alloydbadmin.go](internal/sources/alloydbadmin/alloydbadmin.go)
- [internal/sources/alloydbadmin/alloydbadmin_test.go](internal/sources/alloydbadmin/alloydbadmin_test.go)
- [internal/sources/cloudgda/cloud_gda.go](internal/sources/cloudgda/cloud_gda.go)
- [internal/sources/cloudgda/cloud_gda_test.go](internal/sources/cloudgda/cloud_gda_test.go)
- [internal/sources/http/http.go](internal/sources/http/http.go)
- [internal/sources/http/http_test.go](internal/sources/http/http_test.go)
- [internal/sources/serverlessspark/serverlessspark.go](internal/sources/serverlessspark/serverlessspark.go)
- [internal/sources/serverlessspark/url.go](internal/sources/serverlessspark/url.go)
- [internal/sources/serverlessspark/url_test.go](internal/sources/serverlessspark/url_test.go)
- [internal/tools/alloydb/alloydbcreatecluster/alloydbcreatecluster.go](internal/tools/alloydb/alloydbcreatecluster/alloydbcreatecluster.go)
- [internal/tools/alloydb/alloydbcreatecluster/alloydbcreatecluster_test.go](internal/tools/alloydb/alloydbcreatecluster/alloydbcreatecluster_test.go)
- [internal/tools/alloydb/alloydbcreateinstance/alloydbcreateinstance.go](internal/tools/alloydb/alloydbcreateinstance/alloydbcreateinstance.go)
- [internal/tools/alloydb/alloydbcreateinstance/alloydbcreateinstance_test.go](internal/tools/alloydb/alloydbcreateinstance/alloydbcreateinstance_test.go)
- [internal/tools/alloydb/alloydbcreateuser/alloydbcreateuser.go](internal/tools/alloydb/alloydbcreateuser/alloydbcreateuser.go)
- [internal/tools/alloydb/alloydbcreateuser/alloydbcreateuser_test.go](internal/tools/alloydb/alloydbcreateuser/alloydbcreateuser_test.go)
- [internal/tools/alloydb/alloydbgetcluster/alloydbgetcluster.go](internal/tools/alloydb/alloydbgetcluster/alloydbgetcluster.go)
- [internal/tools/alloydb/alloydbgetinstance/alloydbgetinstance.go](internal/tools/alloydb/alloydbgetinstance/alloydbgetinstance.go)
- [internal/tools/alloydb/alloydbgetuser/alloydbgetuser.go](internal/tools/alloydb/alloydbgetuser/alloydbgetuser.go)
- [internal/tools/alloydb/alloydblistclusters/alloydblistclusters.go](internal/tools/alloydb/alloydblistclusters/alloydblistclusters.go)
- [internal/tools/alloydb/alloydblistinstances/alloydblistinstances.go](internal/tools/alloydb/alloydblistinstances/alloydblistinstances.go)
- [internal/tools/alloydb/alloydblistusers/alloydblistusers.go](internal/tools/alloydb/alloydblistusers/alloydblistusers.go)
- [internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation.go](internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation.go)
- [internal/tools/cloudgda/cloudgda.go](internal/tools/cloudgda/cloudgda.go)
- [internal/tools/cloudgda/cloudgda_test.go](internal/tools/cloudgda/cloudgda_test.go)
- [internal/tools/cloudhealthcare/cloudhealthcarefhirfetchpage/cloudhealthcarefhirfetchpage.go](internal/tools/cloudhealthcare/cloudhealthcarefhirfetchpage/cloudhealthcarefhirfetchpage.go)
- [internal/tools/cloudhealthcare/cloudhealthcarefhirpatienteverything/cloudhealthcarefhirpatienteverything.go](internal/tools/cloudhealthcare/cloudhealthcarefhirpatienteverything/cloudhealthcarefhirpatienteverything.go)
- [internal/tools/cloudhealthcare/cloudhealthcarefhirpatientsearch/cloudhealthcarefhirpatientsearch.go](internal/tools/cloudhealthcare/cloudhealthcarefhirpatientsearch/cloudhealthcarefhirpatientsearch.go)
- [internal/tools/cloudhealthcare/cloudhealthcaregetdataset/cloudhealthcaregetdataset.go](internal/tools/cloudhealthcare/cloudhealthcaregetdataset/cloudhealthcaregetdataset.go)
- [internal/tools/cloudhealthcare/cloudhealthcaregetdicomstore/cloudhealthcaregetdicomstore.go](internal/tools/cloudhealthcare/cloudhealthcaregetdicomstore/cloudhealthcaregetdicomstore.go)
- [internal/tools/cloudhealthcare/cloudhealthcaregetdicomstoremetrics/cloudhealthcaregetdicomstoremetrics.go](internal/tools/cloudhealthcare/cloudhealthcaregetdicomstoremetrics/cloudhealthcaregetdicomstoremetrics.go)
- [internal/tools/cloudhealthcare/cloudhealthcaregetfhirresource/cloudhealthcaregetfhirresource.go](internal/tools/cloudhealthcare/cloudhealthcaregetfhirresource/cloudhealthcaregetfhirresource.go)
- [internal/tools/cloudhealthcare/cloudhealthcaregetfhirstore/cloudhealthcaregetfhirstore.go](internal/tools/cloudhealthcare/cloudhealthcaregetfhirstore/cloudhealthcaregetfhirstore.go)
- [internal/tools/cloudhealthcare/cloudhealthcaregetfhirstoremetrics/cloudhealthcaregetfhirstoremetrics.go](internal/tools/cloudhealthcare/cloudhealthcaregetfhirstoremetrics/cloudhealthcaregetfhirstoremetrics.go)
- [internal/tools/cloudhealthcare/cloudhealthcarelistdicomstores/cloudhealthcarelistdicomstores.go](internal/tools/cloudhealthcare/cloudhealthcarelistdicomstores/cloudhealthcarelistdicomstores.go)
- [internal/tools/cloudhealthcare/cloudhealthcarelistfhirstores/cloudhealthcarelistfhirstores.go](internal/tools/cloudhealthcare/cloudhealthcarelistfhirstores/cloudhealthcarelistfhirstores.go)
- [internal/tools/cloudsql/cloudsqlcloneinstance/cloudsqlcloneinstance.go](internal/tools/cloudsql/cloudsqlcloneinstance/cloudsqlcloneinstance.go)
- [internal/tools/cloudsql/cloudsqlcloneinstance/cloudsqlcloneinstance_test.go](internal/tools/cloudsql/cloudsqlcloneinstance/cloudsqlcloneinstance_test.go)
- [internal/tools/cloudsql/cloudsqlcreatedatabase/cloudsqlcreatedatabase.go](internal/tools/cloudsql/cloudsqlcreatedatabase/cloudsqlcreatedatabase.go)
- [internal/tools/cloudsql/cloudsqlcreateusers/cloudsqlcreateusers.go](internal/tools/cloudsql/cloudsqlcreateusers/cloudsqlcreateusers.go)
- [internal/tools/cloudsql/cloudsqlgetinstances/cloudsqlgetinstances.go](internal/tools/cloudsql/cloudsqlgetinstances/cloudsqlgetinstances.go)
- [internal/tools/cloudsql/cloudsqllistdatabases/cloudsqllistdatabases.go](internal/tools/cloudsql/cloudsqllistdatabases/cloudsqllistdatabases.go)
- [internal/tools/cloudsql/cloudsqllistinstances/cloudsqllistinstances.go](internal/tools/cloudsql/cloudsqllistinstances/cloudsqllistinstances.go)
- [internal/tools/cloudsql/cloudsqlwaitforoperation/cloudsqlwaitforoperation.go](internal/tools/cloudsql/cloudsqlwaitforoperation/cloudsqlwaitforoperation.go)
- [internal/tools/cloudsqladmin/cloudsqladminexecutemany/cloudsqladminexecutemany.go](internal/tools/cloudsqladmin/cloudsqladminexecutemany/cloudsqladminexecutemany.go)
- [internal/tools/cloudsqladmin/cloudsqladminexecutemany/cloudsqladminexecutemany_test.go](internal/tools/cloudsqladmin/cloudsqladminexecutemany/cloudsqladminexecutemany_test.go)
- [internal/tools/cloudsqladmin/cloudsqladminsqlmany/cloudsqladminsqlmany.go](internal/tools/cloudsqladmin/cloudsqladminsqlmany/cloudsqladminsqlmany.go)
- [internal/tools/cloudsqladmin/cloudsqladminsqlmany/cloudsqladminsqlmany_test.go](internal/tools/cloudsqladmin/cloudsqladminsqlmany/cloudsqladminsqlmany_test.go)
- [internal/tools/cloudsqlmssql/cloudsqlmssqlcreateinstance/cloudsqlmssqlcreateinstance.go](internal/tools/cloudsqlmssql/cloudsqlmssqlcreateinstance/cloudsqlmssqlcreateinstance.go)
- [internal/tools/cloudsqlmssql/cloudsqlmssqlcreateinstance/cloudsqlmssqlcreateinstance_test.go](internal/tools/cloudsqlmssql/cloudsqlmssqlcreateinstance/cloudsqlmssqlcreateinstance_test.go)
- [internal/tools/cloudsqlmysql/cloudsqlmysqlcreateinstance/cloudsqlmysqlcreateinstance.go](internal/tools/cloudsqlmysql/cloudsqlmysqlcreateinstance/cloudsqlmysqlcreateinstance.go)
- [internal/tools/cloudsqlpg/cloudsqlpgcreateinstances/cloudsqlpgcreateinstances.go](internal/tools/cloudsqlpg/cloudsqlpgcreateinstances/cloudsqlpgcreateinstances.go)
- [internal/tools/cloudsqlpg/cloudsqlpgcreateinstances/cloudsqlpgcreateinstances_test.go](internal/tools/cloudsqlpg/cloudsqlpgcreateinstances/cloudsqlpgcreateinstances_test.go)
- [internal/tools/cloudsqlpg/vectorassistdeletespec/vectorassistdeletespec.go](internal/tools/cloudsqlpg/vectorassistdeletespec/vectorassistdeletespec.go)
- [internal/tools/cloudsqlpg/vectorassistdeletespec/vectorassistdeletespec_test.go](internal/tools/cloudsqlpg/vectorassistdeletespec/vectorassistdeletespec_test.go)
- [internal/tools/cloudsqlpg/vectorassistgetspec/vectorassistgetspec.go](internal/tools/cloudsqlpg/vectorassistgetspec/vectorassistgetspec.go)
- [internal/tools/cloudsqlpg/vectorassistgetspec/vectorassistgetspec_test.go](internal/tools/cloudsqlpg/vectorassistgetspec/vectorassistgetspec_test.go)
- [internal/tools/cloudsqlpg/vectorassistimprovequeryrecall/vectorassistimprovequeryrecall.go](internal/tools/cloudsqlpg/vectorassistimprovequeryrecall/vectorassistimprovequeryrecall.go)
- [internal/tools/cloudsqlpg/vectorassistimprovequeryrecall/vectorassistimprovequeryrecall_test.go](internal/tools/cloudsqlpg/vectorassistimprovequeryrecall/vectorassistimprovequeryrecall_test.go)
- [internal/tools/cloudsqlpg/vectorassistlistspecs/vectorassistlistspecs.go](internal/tools/cloudsqlpg/vectorassistlistspecs/vectorassistlistspecs.go)
- [internal/tools/cloudsqlpg/vectorassistlistspecs/vectorassistlistspecs_test.go](internal/tools/cloudsqlpg/vectorassistlistspecs/vectorassistlistspecs_test.go)
- [internal/tools/conversationalanalytics/conversationalanalyticsaskdataagent/conversationalanalyticsaskdataagent.go](internal/tools/conversationalanalytics/conversationalanalyticsaskdataagent/conversationalanalyticsaskdataagent.go)
- [internal/tools/conversationalanalytics/conversationalanalyticsaskdataagent/conversationalanalyticsaskdataagent_test.go](internal/tools/conversationalanalytics/conversationalanalyticsaskdataagent/conversationalanalyticsaskdataagent_test.go)
- [internal/tools/conversationalanalytics/conversationalanalyticsgetdataagentinfo/conversationalanalyticsgetdataagentinfo.go](internal/tools/conversationalanalytics/conversationalanalyticsgetdataagentinfo/conversationalanalyticsgetdataagentinfo.go)
- [internal/tools/conversationalanalytics/conversationalanalyticslistaccessibledataagents/conversationalanalyticslistaccessibledataagents.go](internal/tools/conversationalanalytics/conversationalanalyticslistaccessibledataagents/conversationalanalyticslistaccessibledataagents.go)
- [internal/tools/conversationalanalytics/conversationalanalyticslistaccessibledataagents/pagination_test.go](internal/tools/conversationalanalytics/conversationalanalyticslistaccessibledataagents/pagination_test.go)
- [internal/tools/dataplex/dataplexlookupcontext/dataplexlookupcontext.go](internal/tools/dataplex/dataplexlookupcontext/dataplexlookupcontext.go)
- [internal/tools/dataplex/dataplexlookupcontext/dataplexlookupcontext_test.go](internal/tools/dataplex/dataplexlookupcontext/dataplexlookupcontext_test.go)
- [internal/tools/dataplex/dataplexlookupentry/dataplexlookupentry.go](internal/tools/dataplex/dataplexlookupentry/dataplexlookupentry.go)
- [internal/tools/dataplex/dataplexlookupentry/dataplexlookupentry_test.go](internal/tools/dataplex/dataplexlookupentry/dataplexlookupentry_test.go)
- [internal/tools/dataplex/dataplexsearchaspecttypes/dataplexsearchaspecttypes.go](internal/tools/dataplex/dataplexsearchaspecttypes/dataplexsearchaspecttypes.go)
- [internal/tools/dataplex/dataplexsearchentries/dataplexsearchentries.go](internal/tools/dataplex/dataplexsearchentries/dataplexsearchentries.go)
- [internal/tools/http/http.go](internal/tools/http/http.go)
- [internal/tools/http/http_test.go](internal/tools/http/http_test.go)
- [internal/tools/http/http_url_test.go](internal/tools/http/http_url_test.go)
- [internal/tools/serverlessspark/serverlesssparkcancelbatch/serverlesssparkcancelbatch.go](internal/tools/serverlessspark/serverlesssparkcancelbatch/serverlesssparkcancelbatch.go)
- [internal/tools/serverlessspark/serverlesssparklistbatches/serverlesssparklistbatches.go](internal/tools/serverlessspark/serverlesssparklistbatches/serverlesssparklistbatches.go)
- [internal/tools/utility/wait/wait.go](internal/tools/utility/wait/wait.go)
- [internal/tools/utility/wait/wait_test.go](internal/tools/utility/wait/wait_test.go)
- [internal/util/gda.go](internal/util/gda.go)
- [internal/util/gda_test.go](internal/util/gda_test.go)
- [tests/alloydb/alloydb_integration_test.go](tests/alloydb/alloydb_integration_test.go)
- [tests/cloudgda/cloud_gda_integration_test.go](tests/cloudgda/cloud_gda_integration_test.go)
- [tests/cloudhealthcare/cloud_healthcare_integration_test.go](tests/cloudhealthcare/cloud_healthcare_integration_test.go)
- [tests/cloudloggingadmin/cloud_logging_admin_helpers_test.go](tests/cloudloggingadmin/cloud_logging_admin_helpers_test.go)
- [tests/cloudloggingadmin/cloud_logging_admin_integration_test.go](tests/cloudloggingadmin/cloud_logging_admin_integration_test.go)
- [tests/cloudsql/cloud_sql_create_users_test.go](tests/cloudsql/cloud_sql_create_users_test.go)
- [tests/cloudsql/cloud_sql_get_instances_test.go](tests/cloudsql/cloud_sql_get_instances_test.go)
- [tests/cloudsql/cloudsql_list_instances_test.go](tests/cloudsql/cloudsql_list_instances_test.go)
- [tests/cloudsql/cloudsql_wait_for_operation_test.go](tests/cloudsql/cloudsql_wait_for_operation_test.go)
- [tests/cloudsqlmssql/cloud_sql_mssql_create_instance_integration_test.go](tests/cloudsqlmssql/cloud_sql_mssql_create_instance_integration_test.go)
- [tests/cloudsqlpg/cloud_sql_pg_create_instances_test.go](tests/cloudsqlpg/cloud_sql_pg_create_instances_test.go)
- [tests/dataproc/dataproc_integration_test.go](tests/dataproc/dataproc_integration_test.go)
- [tests/http/http_integration_test.go](tests/http/http_integration_test.go)
- [tests/serverlessspark/serverless_spark_integration_test.go](tests/serverlessspark/serverless_spark_integration_test.go)
- [tests/utility/wait_integration_test.go](tests/utility/wait_integration_test.go)

</details>



This page documents the administrative and specialized service tools provided by MCP Toolbox. These tools enable LLM-driven management and operational tasks for Google Cloud services including AlloyDB, Cloud SQL, Dataplex, Serverless Spark, Dataproc, Cloud Monitoring, Cloud Healthcare, Cloud Logging Admin, Cloud Storage, and provide HTTP proxy tooling for generic REST API interactions.

---

## AlloyDB Admin Tools

The AlloyDB Admin toolset offers a full suite to manage AlloyDB clusters, instances, and users using the Google Cloud AlloyDB Admin API.

### Implementation Details

- The AlloyDB Admin source `alloydb-admin` is the integration point to Google Cloud AlloyDB and is configured via `defaultProject` in YAML or environment variables.
- Each tool type (e.g., `alloydb-list-clusters`, `alloydb-create-cluster`) is implemented as a distinct tool configuration referencing the `alloydb-admin-source`.
- As many operations are asynchronous, the `alloydb-wait-for-operation` tool implements exponential backoff polling with parameters like `delay`, `multiplier`, `maxDelay`, and `maxRetries`.
- Tools are configured declaratively in YAML as shown in [`internal/prebuiltconfigs/tools/alloydb-postgres-admin.yaml`](), defining the source and the list of available tools.

### Supported Tools Summary

| Tool Name        | Tool Type             | Description                                                  |
|------------------|-----------------------|--------------------------------------------------------------|
| `create_cluster` | `alloydb-create-cluster` | Creates AlloyDB clusters.                                   |
| `wait_for_operation` | `alloydb-wait-for-operation` | Polls long-running operation status.                     |
| `create_instance` | `alloydb-create-instance` | Adds instances to clusters.                                |
| `list_clusters`  | `alloydb-list-clusters` | Lists all AlloyDB clusters in project/location.             |
| `list_instances` | `alloydb-list-instances` | Lists all instances of an AlloyDB cluster.                   |
| `list_users`     | `alloydb-list-users`    | Lists database users in clusters.                             |
| `create_user`    | `alloydb-create-user`   | Creates new users in clusters.                               |
| `get_cluster`    | `alloydb-get-cluster`   | Retrieves cluster metadata.                                  |
| `get_instance`   | `alloydb-get-instance`  | Retrieves instance metadata.                                 |
| `get_user`       | `alloydb-get-user`      | Retrieves user metadata.                                    |

These tools use the `alloydb-admin-source` as the backend, which handles Google Cloud API short- and long-running operations.

**Sources:** [internal/prebuiltconfigs/tools/alloydb-postgres-admin.yaml:15-87](), [cmd/internal/imports.go:69-78](), [internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation.go:1-31]().

---

## AlloyDB AI Natural Language (NL)

The `alloydb-ai-nl` tool bridges natural language questions to SQL queries and results inside AlloyDB.

### Data Flow Overview

1. The tool accepts a user's natural language `question` via the front-end or an LLM agent.
2. It constructs a SQL query calling the AlloyDB plpgsql function `execute_nl_query` that interprets the question into a query plan.
3. The tool invokes this query through an underlying AlloyDB-compatible source with SQL execution capabilities.
4. The tool returns the query result set or error to the caller.

This enables conversational-style querying against AlloyDB, allowing users to interact in natural language but operate over full SQL.

**Sources:** [internal/tools/alloydbainl/alloydbainl.go:1-157](), [cmd/internal/imports.go:79]().

---

## Dataplex & Knowledge Catalog Tools

Dataplex tools allow metadata discovery, search, and analytics within Google Cloud's unified data catalog.

### Key Tool Types

- **`dataplex-search-entries`**: Enables search over entries like tables or datasets based on user query strings.  
- **`dataplex-lookup-entry`**: Fetches detailed metadata about a specific catalog entry by ID.  
- **`dataplex-lookup-context`**: Provides hierarchical metadata context beyond the entry detail, like lineage and schema.  
- **`dataplex-generate-data-insights`**: Runs asynchronous generation of SQL queries and descriptive insights for data assets.

### Code Entity Bridge: Dataplex Tools

```mermaid
graph TD
  subgraph "Natural Language Space"
    UserQuery["User's metadata search query"]
  end

  subgraph "Toolbox Entity Space"
    ToolSearch["dataplex-search-entries (Tool)"]
    ToolLookup["dataplex-lookup-entry (Tool)"]
    SourceDataplex["dataplex (Source)"]
  end

  subgraph "Code Implementation"
    ImplSearch["internal/tools/dataplex/dataplexsearchentries"]
    ImplLookup["internal/tools/dataplex/dataplexlookupentry"]
    ImplSource["internal/sources/dataplex/dataplex.go"]
  end

  subgraph "Google Cloud SDK"
    SDKClient["dataplexapi.CatalogClient"]
    SDKSearch["SearchEntries() API"]
  end

  UserQuery --> ToolSearch
  ToolSearch --> ImplSearch
  ToolLookup --> ImplLookup
  ImplSearch --> SourceDataplex
  SourceDataplex --> ImplSource
  ImplSource --> SDKClient
  SDKClient --> SDKSearch
```

**Sources:** [internal/prebuiltconfigs/tools/dataplex.yaml:15-175](), [internal/sources/dataplex/dataplex.go:15-182](), [tests/dataplex/dataplex_integration_test.go:50-77]().

---

## Serverless Spark Tools

MCP Toolbox provides tools to manage Google Cloud Serverless Spark (Dataproc) workloads via the `serverless-spark` source.

### Functional Areas

- **Batch Management:** Create, list, and cancel Spark batches for PySpark or Spark kernels.
- **Session Management:** Handle interactive Spark sessions and session templates.
- **Authenticated Invocations:** Support Google Auth-based authorization.
- **Runtime Configuration:** Specify Spark runtime versions such as `2.3`.

### Source and Tool Interaction

- The source initializes Dataproc clients: BatchController, SessionTemplateController, SessionController, and LongRunning Operations clients.
- Tools invoke these clients to perform their respective operations.

### Code Entity Bridge: Serverless Spark

```mermaid
graph TD
  ServerlessSparkSource["serverlessspark.Source"]
  BatchClient["dataproc.BatchControllerClient"]
  SessionTempClient["dataproc.SessionTemplateControllerClient"]
  SessionClient["dataproc.SessionControllerClient"]
  OperationsClient["longrunning.OperationsClient"]

  ToolListBatches["serverless-spark-list-batches (Tool)"]
  ToolCreateBatch["serverless-spark-create-pyspark-batch (Tool)"]
  ToolCancelBatch["serverless-spark-cancel-batch (Tool)"]

  ToolListBatches --> ServerlessSparkSource
  ToolCreateBatch --> ServerlessSparkSource
  ToolCancelBatch --> ServerlessSparkSource

  ServerlessSparkSource --> BatchClient
  ServerlessSparkSource --> SessionTempClient
  ServerlessSparkSource --> SessionClient
  ServerlessSparkSource --> OperationsClient
```

**Sources:** [internal/sources/serverlessspark/serverlessspark.go:1-154](), [tests/serverlessspark/serverless_spark_integration_test.go:45-214]().

---

## HTTP Proxy Tools

The `http` tool implements a generic HTTP proxy that allows MCP Toolbox to call arbitrary REST APIs through dynamic path, query, header, and body templating.

### Implementation Details

- Supports templated URL paths via Go's `text/template` syntax with escaping helpers for path and query parameters.
- Supports templated request bodies filled with JSON via parameters.
- Ensures path security by forbidding dot segments (`..`) to prohibit directory traversal.
- Supports header parameter injection and authorization headers.
- Targets `compatibleSource` types (sources implementing HTTP requests).
- Handles HTTP method configuration (`GET`, `POST`, etc.).
- Supports the use of `AuthService` with JWT/OIDC headers integration.

### Main Functions / Classes

| Component                | Description                                                   |
|-------------------------|---------------------------------------------------------------|
| `Config`                | Tool configuration struct including method, path, headers.   |
| `Tool`                  | Extends BaseTool, implements compatibleSource validation.    |
| `getURL()`              | Constructs the full URL with parameter substitution and query params. |
| `getRequestBody()`      | Populates JSON body template with parameters on invocation.   |
| `Tool.Invoke()`         | Core tool action: builds the request and delegates to source. |

### Code Entity Bridge: HTTP Tool Execution

```mermaid
graph TD
  httpConfig["http.Config"]
  ToolInvoke["Tool.Invoke()"]
  getURL["getURL() - templated URL builder"]
  getBody["getRequestBody() - templated body builder"]
  sourceInterface["compatibleSource"]
  sourceRun["RunRequest()"]

  httpConfig --> ToolInvoke
  ToolInvoke --> getURL
  ToolInvoke --> getBody
  ToolInvoke --> sourceRun
  sourceRun --> sourceInterface
```

**Sources:** [internal/tools/http/http.go:14-230](), [tests/http/http_integration_test.go:17-115]().

---

## Dataproc Tools

In addition to serverless spark, MCP Toolbox includes tools for broader Dataproc management including cluster and job management. These are implemented similarly, using the Dataproc Go client libraries and integrated as sources/tools in the toolkit.

---

## Cloud Monitoring & Healthcare Tools

MCP Toolbox also integrates with Cloud Monitoring APIs for metrics querying and dashboard retrieval, plus Cloud Healthcare APIs for FHIR and DICOM resource queries and management. These tools provide parameterized querying capabilities and support for asynchronous operations where applicable.

---

## Cloud Logging Admin Tools

These tools allow listing of log names, monitored resource types, and querying log entries within Cloud Logging Admin.

- Tools include `list-log-names`, `list-resource-types`, and `query-logs`.
- Use `cloud-logging-admin` source implemented with Google Cloud Logging Admin API.
- Some tools support authentication via Google OAuth.

**Sources:** [tests/cloudloggingadmin/cloud_logging_admin_integration_test.go:1-137](), [cmd/internal/imports.go:30]().

---

## Cloud Storage Tools

- Allow management of buckets and objects via the `cloud-storage` source.
- Tools support bucket listing, object copying, moving, deletion, and metadata retrieval.
- Integrated as sources and tool configurations enabling LLMs to orchestrate file storage operations.

---

# Summary Diagram of "Natural Language Space" to "Code Entity Space" for Major Cloud Services

This diagram bridges user intent or system names to concrete code artifacts in MCP Toolbox for the key cloud services and admin tools discussed above.

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_AlloyDB["AlloyDB Admin Operations"]
    NL_AlloyDBAI["AlloyDB AI NL (Natural Language Query)"]
    NL_Dataplex["Dataplex Metadata / Knowledge Catalog"]
    NL_ServerlessSpark["Serverless Spark (Dataproc Batches/Sessions)"]
    NL_HTTPProxy["Generic HTTP Proxy"]
    NL_CloudSQL["Cloud SQL Admin Tools"]
    NL_CloudLogging["Cloud Logging Admin"]
    NL_CloudStorage["Cloud Storage Operations"]
  end

  subgraph "Toolbox Tool Types"
    T_AlloyDBAdmin["alloydb-create-cluster, list-instances, etc."]
    T_AlloyDBAI["alloydb-ai-nl"]
    T_DataplexSearch["dataplex-search-entries, lookup-entry"]
    T_ServerlessSparkBatch["serverless-spark-create-pyspark-batch, list-batches"]
    T_HTTP["http"]
    T_CloudSQLAdmin["cloud-sql-postgres-admin, cloud-sql-mysql-admin"]
    T_CloudLoggingAdmin["cloud-logging-admin-query-logs, list-log-names"]
    T_CloudStorageTools["cloud-storage-* tools"]
  end

  subgraph "Source Implementations"
    S_AlloyDBAdmin["alloydbadmin (internal/sources/alloydbadmin)"]
    S_AlloyDBAI["alloydbainl source"]
    S_Dataplex["dataplex source"]
    S_ServerlessSpark["serverlessspark source"]
    S_HTTP["http source"]
    S_CloudSQLAdmin["cloudsqladmin source"]
    S_CloudLoggingAdmin["cloudloggingadmin source"]
    S_CloudStorage["cloudstorage source"]
  end

  NL_AlloyDB --> T_AlloyDBAdmin
  T_AlloyDBAdmin --> S_AlloyDBAdmin

  NL_AlloyDBAI --> T_AlloyDBAI
  T_AlloyDBAI --> S_AlloyDBAI

  NL_Dataplex --> T_DataplexSearch
  T_DataplexSearch --> S_Dataplex

  NL_ServerlessSpark --> T_ServerlessSparkBatch
  T_ServerlessSparkBatch --> S_ServerlessSpark

  NL_HTTPProxy --> T_HTTP
  T_HTTP --> S_HTTP

  NL_CloudSQL --> T_CloudSQLAdmin
  T_CloudSQLAdmin --> S_CloudSQLAdmin

  NL_CloudLogging --> T_CloudLoggingAdmin
  T_CloudLoggingAdmin --> S_CloudLoggingAdmin

  NL_CloudStorage --> T_CloudStorageTools
  T_CloudStorageTools --> S_CloudStorage
```

---

# References and Further Reading

- Prebuilt tool configurations for admin tools are located under `internal/prebuiltconfigs/tools/`.
- HTTP tool and source implementation with detailed request templating under `internal/tools/http/`, `internal/sources/http/`.
- AlloyDB admin and AI NL tools primarily under `internal/tools/alloydb` and `internal/tools/alloydbainl`.
- Serverless Spark interactions under `internal/sources/serverlessspark` and corresponding tool packages.
- Integration tests in the `tests/` directory validate end-to-end functionality for these tools.

---

# Notes

This is a LEAF wiki page providing comprehensive technical detail on MCP Toolbox Cloud Service & Admin family of tools. It is intended for developers and maintainers seeking to understand the structure, data flow, implementation, and integration points of these cloud service administration tools.


**Sources:**  
- [internal/prebuiltconfigs/tools/alloydb-postgres-admin.yaml:15-87]()  
- [internal/tools/alloydb/alloydblistclusters/alloydblistclusters.go:1-31]()  
- [internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation.go:1-31]()  
- [internal/tools/alloydbainl/alloydbainl.go:1-157]()  
- [internal/prebuiltconfigs/tools/dataplex.yaml:15-175]()  
- [internal/sources/dataplex/dataplex.go:15-182]()  
- [tests/dataplex/dataplex_integration_test.go:50-77]()  
- [internal/sources/serverlessspark/serverlessspark.go:1-154]()  
- [tests/serverlessspark/serverless_spark_integration_test.go:45-214]()  
- [internal/tools/http/http.go:14-230]()  
- [tests/http/http_integration_test.go:17-115]()  
- [tests/cloudloggingadmin/cloud_logging_admin_integration_test.go:1-137]()  
- [cmd/internal/imports.go:21-94]()  
- [internal/tools/cloudgda/cloudgda.go:1-98]()  
- [internal/sources/http/http.go:15-219]()

---

# Page: Looker Tools

# Looker Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/integrations/clickhouse/tools/clickhouse-sql.md](docs/en/integrations/clickhouse/tools/clickhouse-sql.md)
- [docs/en/integrations/cloudgda/tools/conversational-analytics-ask-data-agent.md](docs/en/integrations/cloudgda/tools/conversational-analytics-ask-data-agent.md)
- [docs/en/integrations/cloudgda/tools/conversational-analytics-get-data-agent-info.md](docs/en/integrations/cloudgda/tools/conversational-analytics-get-data-agent-info.md)
- [docs/en/integrations/cockroachdb/source.md](docs/en/integrations/cockroachdb/source.md)
- [docs/en/integrations/cockroachdb/tools/cockroachdb-execute-sql.md](docs/en/integrations/cockroachdb/tools/cockroachdb-execute-sql.md)
- [docs/en/integrations/cockroachdb/tools/cockroachdb-list-schemas.md](docs/en/integrations/cockroachdb/tools/cockroachdb-list-schemas.md)
- [docs/en/integrations/cockroachdb/tools/cockroachdb-list-tables.md](docs/en/integrations/cockroachdb/tools/cockroachdb-list-tables.md)
- [docs/en/integrations/cockroachdb/tools/cockroachdb-sql.md](docs/en/integrations/cockroachdb/tools/cockroachdb-sql.md)
- [docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-search-dq-scans.md](docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-search-dq-scans.md)
- [docs/en/integrations/looker/prebuilt-configs/looker.md](docs/en/integrations/looker/prebuilt-configs/looker.md)
- [docs/en/integrations/looker/source.md](docs/en/integrations/looker/source.md)
- [docs/en/integrations/looker/tools/looker-create-dashboard-layout.md](docs/en/integrations/looker/tools/looker-create-dashboard-layout.md)
- [docs/en/integrations/looker/tools/looker-get-dashboard.md](docs/en/integrations/looker/tools/looker-get-dashboard.md)
- [docs/en/integrations/looker/tools/looker-get-dashboards.md](docs/en/integrations/looker/tools/looker-get-dashboards.md)
- [docs/en/integrations/looker/tools/looker-get-dimensions.md](docs/en/integrations/looker/tools/looker-get-dimensions.md)
- [docs/en/integrations/looker/tools/looker-get-explore.md](docs/en/integrations/looker/tools/looker-get-explore.md)
- [docs/en/integrations/looker/tools/looker-get-explores.md](docs/en/integrations/looker/tools/looker-get-explores.md)
- [docs/en/integrations/looker/tools/looker-get-filters.md](docs/en/integrations/looker/tools/looker-get-filters.md)
- [docs/en/integrations/looker/tools/looker-get-looks.md](docs/en/integrations/looker/tools/looker-get-looks.md)
- [docs/en/integrations/looker/tools/looker-get-measures.md](docs/en/integrations/looker/tools/looker-get-measures.md)
- [docs/en/integrations/looker/tools/looker-get-parameters.md](docs/en/integrations/looker/tools/looker-get-parameters.md)
- [docs/en/integrations/looker/tools/looker-query-sql.md](docs/en/integrations/looker/tools/looker-query-sql.md)
- [docs/en/integrations/looker/tools/looker-query-url.md](docs/en/integrations/looker/tools/looker-query-url.md)
- [docs/en/integrations/looker/tools/looker-query.md](docs/en/integrations/looker/tools/looker-query.md)
- [docs/en/integrations/looker/tools/looker-update-dashboard-element.md](docs/en/integrations/looker/tools/looker-update-dashboard-element.md)
- [docs/en/integrations/looker/tools/looker-update-dashboard-layout-component.md](docs/en/integrations/looker/tools/looker-update-dashboard-layout-component.md)
- [docs/en/integrations/looker/tools/looker-validate-project.md](docs/en/integrations/looker/tools/looker-validate-project.md)
- [docs/en/integrations/neo4j/tools/neo4j-cypher.md](docs/en/integrations/neo4j/tools/neo4j-cypher.md)
- [internal/prebuiltconfigs/tools/looker-conversational-analytics.yaml](internal/prebuiltconfigs/tools/looker-conversational-analytics.yaml)
- [internal/prebuiltconfigs/tools/looker.yaml](internal/prebuiltconfigs/tools/looker.yaml)
- [internal/sources/looker/looker.go](internal/sources/looker/looker.go)
- [internal/sources/looker/looker_test.go](internal/sources/looker/looker_test.go)
- [internal/tools/looker/looker_annotations_test.go](internal/tools/looker/looker_annotations_test.go)
- [internal/tools/looker/lookeradddashboardelement/lookeradddashboardelement.go](internal/tools/looker/lookeradddashboardelement/lookeradddashboardelement.go)
- [internal/tools/looker/lookercommon/lookercommon.go](internal/tools/looker/lookercommon/lookercommon.go)
- [internal/tools/looker/lookercommon/lookercommon_test.go](internal/tools/looker/lookercommon/lookercommon_test.go)
- [internal/tools/looker/lookerconversationalanalytics/lookerconversationalanalytics.go](internal/tools/looker/lookerconversationalanalytics/lookerconversationalanalytics.go)
- [internal/tools/looker/lookerconversationalanalytics/lookerconversationalanalytics_internal_test.go](internal/tools/looker/lookerconversationalanalytics/lookerconversationalanalytics_internal_test.go)
- [internal/tools/looker/lookercreatedashboardlayout/lookercreatedashboardlayout.go](internal/tools/looker/lookercreatedashboardlayout/lookercreatedashboardlayout.go)
- [internal/tools/looker/lookercreatedashboardlayout/lookercreatedashboardlayout_test.go](internal/tools/looker/lookercreatedashboardlayout/lookercreatedashboardlayout_test.go)
- [internal/tools/looker/lookercreateprojectfile/lookercreateprojectfile.go](internal/tools/looker/lookercreateprojectfile/lookercreateprojectfile.go)
- [internal/tools/looker/lookerdeleteprojectfile/lookerdeleteprojectfile.go](internal/tools/looker/lookerdeleteprojectfile/lookerdeleteprojectfile.go)
- [internal/tools/looker/lookerdevmode/lookerdevmode.go](internal/tools/looker/lookerdevmode/lookerdevmode.go)
- [internal/tools/looker/lookergenerateembedurl/lookergenerateembedurl.go](internal/tools/looker/lookergenerateembedurl/lookergenerateembedurl.go)
- [internal/tools/looker/lookergetconnectiondatabases/lookergetconnectiondatabases.go](internal/tools/looker/lookergetconnectiondatabases/lookergetconnectiondatabases.go)
- [internal/tools/looker/lookergetconnections/lookergetconnections.go](internal/tools/looker/lookergetconnections/lookergetconnections.go)
- [internal/tools/looker/lookergetconnectionschemas/lookergetconnectionschemas.go](internal/tools/looker/lookergetconnectionschemas/lookergetconnectionschemas.go)
- [internal/tools/looker/lookergetconnectiontablecolumns/lookergetconnectiontablecolumns.go](internal/tools/looker/lookergetconnectiontablecolumns/lookergetconnectiontablecolumns.go)
- [internal/tools/looker/lookergetconnectiontables/lookergetconnectiontables.go](internal/tools/looker/lookergetconnectiontables/lookergetconnectiontables.go)
- [internal/tools/looker/lookergetdashboard/lookergetdashboard.go](internal/tools/looker/lookergetdashboard/lookergetdashboard.go)
- [internal/tools/looker/lookergetdashboard/lookergetdashboard_test.go](internal/tools/looker/lookergetdashboard/lookergetdashboard_test.go)
- [internal/tools/looker/lookergetdashboards/lookergetdashboards.go](internal/tools/looker/lookergetdashboards/lookergetdashboards.go)
- [internal/tools/looker/lookergetdashboards/lookergetdashboards_test.go](internal/tools/looker/lookergetdashboards/lookergetdashboards_test.go)
- [internal/tools/looker/lookergetdimensions/lookergetdimensions.go](internal/tools/looker/lookergetdimensions/lookergetdimensions.go)
- [internal/tools/looker/lookergetexplore/lookergetexplore.go](internal/tools/looker/lookergetexplore/lookergetexplore.go)
- [internal/tools/looker/lookergetexplore/lookergetexplore_test.go](internal/tools/looker/lookergetexplore/lookergetexplore_test.go)
- [internal/tools/looker/lookergetexplores/lookergetexplores.go](internal/tools/looker/lookergetexplores/lookergetexplores.go)
- [internal/tools/looker/lookergetfilters/lookergetfilters.go](internal/tools/looker/lookergetfilters/lookergetfilters.go)
- [internal/tools/looker/lookergetlooks/lookergetlooks.go](internal/tools/looker/lookergetlooks/lookergetlooks.go)
- [internal/tools/looker/lookergetlooks/lookergetlooks_test.go](internal/tools/looker/lookergetlooks/lookergetlooks_test.go)
- [internal/tools/looker/lookergetmeasures/lookergetmeasures.go](internal/tools/looker/lookergetmeasures/lookergetmeasures.go)
- [internal/tools/looker/lookergetmodels/lookergetmodels.go](internal/tools/looker/lookergetmodels/lookergetmodels.go)
- [internal/tools/looker/lookergetparameters/lookergetparameters.go](internal/tools/looker/lookergetparameters/lookergetparameters.go)
- [internal/tools/looker/lookergetprojectfile/lookergetprojectfile.go](internal/tools/looker/lookergetprojectfile/lookergetprojectfile.go)
- [internal/tools/looker/lookergetprojectfiles/lookergetprojectfiles.go](internal/tools/looker/lookergetprojectfiles/lookergetprojectfiles.go)
- [internal/tools/looker/lookergetprojects/lookergetprojects.go](internal/tools/looker/lookergetprojects/lookergetprojects.go)
- [internal/tools/looker/lookermakedashboard/lookermakedashboard.go](internal/tools/looker/lookermakedashboard/lookermakedashboard.go)
- [internal/tools/looker/lookermakelook/lookermakelook.go](internal/tools/looker/lookermakelook/lookermakelook.go)
- [internal/tools/looker/lookerquery/lookerquery.go](internal/tools/looker/lookerquery/lookerquery.go)
- [internal/tools/looker/lookerquerysql/lookerquerysql.go](internal/tools/looker/lookerquerysql/lookerquerysql.go)
- [internal/tools/looker/lookerqueryurl/lookerqueryurl.go](internal/tools/looker/lookerqueryurl/lookerqueryurl.go)
- [internal/tools/looker/lookerrunlook/lookerrunlook.go](internal/tools/looker/lookerrunlook/lookerrunlook.go)
- [internal/tools/looker/lookerupdatedashboardelement/lookerupdatedashboardelement.go](internal/tools/looker/lookerupdatedashboardelement/lookerupdatedashboardelement.go)
- [internal/tools/looker/lookerupdatedashboardelement/lookerupdatedashboardelement_test.go](internal/tools/looker/lookerupdatedashboardelement/lookerupdatedashboardelement_test.go)
- [internal/tools/looker/lookerupdatedashboardlayoutcomponent/lookerupdatedashboardlayoutcomponent.go](internal/tools/looker/lookerupdatedashboardlayoutcomponent/lookerupdatedashboardlayoutcomponent.go)
- [internal/tools/looker/lookerupdatedashboardlayoutcomponent/lookerupdatedashboardlayoutcomponent_test.go](internal/tools/looker/lookerupdatedashboardlayoutcomponent/lookerupdatedashboardlayoutcomponent_test.go)
- [internal/tools/looker/lookerupdateprojectfile/lookerupdateprojectfile.go](internal/tools/looker/lookerupdateprojectfile/lookerupdateprojectfile.go)
- [tests/looker/looker_integration_test.go](tests/looker/looker_integration_test.go)

</details>



The Looker tool suite provides a comprehensive interface for interacting with Looker instances via MCP (Model Context Protocol). It includes tools for:

- Query execution (`query`, `query-sql`, `query-url`)
- Metadata discovery (models, explores, dimensions, measures, filters, parameters, field value suggestions)
- Content management (Looks, Dashboards, dashboard layout elements)
- Project and file management
- Developer mode toggling and health checks
- Conversational analytics integration
- Embed URL generation
- Project validation and administrative operations

These tools enable programmatic and AI-agent-driven workflows to dynamically explore, query, and manage Looker content and metadata, facilitating advanced analytics and operational tasks.

---

## Architecture & Data Flow

Looker tools rely on a shared infrastructure and the official Looker Go SDK (`github.com/looker-open-source/sdk-codegen/go/sdk/v4`) to interact with the Looker API. Each tool is implemented as a Go struct that follows the MCP `Tool` interface:

- **Configuration decoding** through `newConfig` which parses YAML to a typed config.
- **Initialization** with `Initialize` linking tool parameters, metadata, and source validation.
- **Invocation** via `Invoke` which processes input parameters, calls Looker SDK methods, and formats responses.

Cross-cutting utilities in `lookercommon` provide parameter definitions, field metadata extraction, and query construction.

### Looker Tool Invocation Sequence

```mermaid
sequenceDiagram
    participant C as "LLM Client / Agent"
    participant R as "ResourceManager"
    participant T as "LookerTool (e.g., looker-query)"
    participant S as "Source (internal/sources/looker)"
    participant L as "Looker SDK (v4.LookerSDK)"

    C->>R: Invoke Tool(params)
    R->>T: Invoke(ctx, source, params, accessToken)
    T->>R: Request Source Instance (GetCompatibleSource)
    R-->>T: Return Source
    T->>S: GetLookerSDK(ctx, accessToken)
    S-->>T: Return Looker SDK Instance
    T->>L: Run SDK API Call (e.g., RunInlineQuery)
    L-->>T: Return Response (JSON or Struct)
    T->>T: Process & Format Response (ExtractLookerFieldProperties)
    T-->>C: Return Tool Results
```

Sources:  
- `internal/tools/looker/lookerquery/lookerquery.go` [112-151]()  
- `internal/sources/looker/looker.go` [150-177]()  
- `internal/tools/looker/lookercommon/lookercommon.go` [30-106]()

---

## Metadata Discovery Tools

These tools query Looker's LookML metadata to explore models, explores, and field attributes that define the semantic layer.

| Tool Name                               | Type                    | Description                                                                                             | Key Parameters               |
|---------------------------------------|-------------------------|-----------------------------------------------------------------------------------------------------|------------------------------|
| `get_models`                          | `looker-get-models`     | Lists available LookML models in the Looker instance.                                               | None                         |
| `get_explores`                       | `looker-get-explores`   | Lists explores defined inside a given LookML model.                                                | `model`                      |
| `get_explore`                        | `looker-get-explore`    | Retrieves detailed metadata of a specific explore, including constraints and filters.              | `model`, `explore`            |
| `get_dimensions`                     | `looker-get-dimensions` | Lists dimensions in an explore, including attributes like type, label, description, suggestions.   | `model`, `explore`            |
| `get_measures`                      | `looker-get-measures`   | Lists measures (aggregatable metrics) for an explore.                                              | `model`, `explore`            |
| `get_filters`                       | `looker-get-filters`    | Lists filter-only fields explicitly defined in LookML.                                             | `model`, `explore`            |
| `get_parameters`                    | `looker-get-parameters` | Lists dynamic input parameters used to customize queries and dashboards at runtime.                 | `model`, `explore`            |
| `get_field_value_suggestions`       | `looker-get-field-value-suggestions` | Provides distinct valid values for suggestible fields to assist in query construction.                | `model`, `explore`, `field`  |

### Field Property Extraction

The common function `ExtractLookerFieldProperties` normalizes Looker field objects into maps. It implements filtering by field name suffix (`_raw`) and respects the source configuration's `show_hidden_fields` toggle to exclude hidden fields. This allows for a consistent representation of dimensions, measures, filters, and parameters.

```go
// Extracts relevant properties while skipping "_raw" suffix and optionally hidden fields
func ExtractLookerFieldProperties(ctx context.Context, fields *[]v4.LookmlModelExploreField, showHiddenFields bool) ([]any, error)
```

Sources: `internal/tools/looker/lookercommon/lookercommon.go` [38-106](), `internal/prebuiltconfigs/tools/looker.yaml` [28-154](), `internal/tools/looker/lookergetfieldvaluesuggestions/lookergetfieldvaluesuggestions.go` [30-60]()

---

## Query Execution Tools

These tools perform data extraction queries against Looker explores, returning results in different formats.

### `looker-query`

Executes a LookML inline query using the `WriteQuery` request built from parameters:

- **Parameters:** `model`, `explore`, `fields`, `filters`, `pivots`, `sorts`, `limit`, `tz`, `filter_expression`, `dynamic_fields`
- **Behavior:** Calls `RunInlineQuery` with format `"json"` and returns JSON-parsed row data.

### `looker-query-sql`

Same parameters as `looker-query` but returns the raw SQL generated by Looker instead of query results.

- **Behavior:** Calls `RunInlineQuery` with format `"sql"`.

### `looker-query-url`

Generates a shareable Looker URL embedding a query or visualization.

- **Parameters:** `type` (e.g. `dashboard`, `look`), `id`
- **Behavior:** Calls Looker SDK's `CreateEmbedUrlAsMe` with URL-encoded target and session parameters.

Relevant parameter definitions are shared from `lookercommon.GetQueryParameters()`.

Sources:  
- `internal/tools/looker/lookerquery/lookerquery.go` [111-150]()  
- `internal/tools/looker/lookerquerysql/lookerquerysql.go` [110-139]()  
- `internal/tools/looker/lookergenerateembedurl/lookergenerateembedurl.go` [118-165]()  
- `internal/tools/looker/lookercommon/lookercommon.go` [116-172]()

---

## Content & Dashboard Management Tools

These tools work with saved Looker content and dashboard structures:

- **Looks Management**  
  - `looker-get-looks`: Searches saved Looks by filters  
  - `looker-make-look`: Creates a new saved Look by parameters  
  - `looker-run-look`: Executes a saved Look by ID and returns results

- **Dashboards and Layouts**  
  - `looker-get-dashboards`: Lists dashboards filtered by title/description  
  - `looker-get-dashboard`: Retrieves detailed dashboard metadata and layout  
  - `looker-make-dashboard`: Creates a new dashboard  
  - `looker-run-dashboard`: Executes all elements of a dashboard concurrently, aggregating query results  
  - `looker-add-dashboard-filter`: Adds a filter widget to a dashboard  
  - `looker-add-dashboard-element`: Adds a visual element (tile) to a dashboard

These tools utilize the Looker SDK's Dashboard and Look endpoints and orchestrate requests to construct or modify dashboard JSON layout and content.

Sources:  
- `internal/tools/looker/lookergetdashboards/lookergetdashboards.go` [119-185]()  
- `internal/tools/looker/lookerrundashboard/lookerrundashboard.go` [116-164]()  
- `internal/prebuiltconfigs/tools/looker.yaml` [160-252]()

---

## Administrative & Project Tools

Designed for LookML project developers and system administrators, these tools provide project lifecycle, file management, validation, and health monitoring features:

### Project & File Management

- `looker-dev-mode`: Enables toggling between Production and Development mode in Looker to allow editing versus locked mode.
- `looker-get-projects`: Lists LookML projects.
- `looker-get-project-files`: Lists files within a LookML project.
- `looker-get-project-file`: Retrieves raw LookML file content.
- `looker-create-project-file`: Adds new files (requires dev mode).
- `looker-update-project-file`: Modifies existing files (requires dev mode).
- `looker-delete-project-file`: Deletes a file permanently (dev mode only).

### Health & Validation

- `looker-health-pulse`: Runs a suite of health checks (e.g., DB connection status, dashboard error checks).
- `looker-health-analyze`: Analyzes usage statistics for projects, models, and explores.
- `looker-health-vacuum`: Identifies unused or stale Looker content candidates for cleanup.
- `looker-validate-project`: Runs the LookML validator against a project to catch syntax and configuration errors.

Sources:  
- `internal/prebuiltconfigs/tools/looker-dev.yaml` (partial contents not fully shown but referenced)  
- `tests/looker/looker_integration_test.go` [190-215]()

---

## Conversational Analytics Integration

The tool `looker-conversational-analytics` facilitates natural language question answering over Looker data with strict formatting rules:

- Accepts user text queries with optional conversation history and explore references.
- Wraps context and credentials into a payload for a conversational analytics API.
- Disables chart or image generation output to enforce text-only response.

This tool is designed for AI-driven analytics workflows where conversation context and LookML references guide the query.

Sources: `internal/tools/looker/lookerconversationalanalytics/lookerconversationalanalytics.go` [15-181]()

---

## Configuration Reference

### Looker Source Configuration

Looker tools depend on a configured Looker source, which manages the API credentials, connection details, and authentication behavior.

```yaml
kind: source
name: looker-source
type: looker
base_url: ${LOOKER_BASE_URL}
client_id: ${LOOKER_CLIENT_ID:}
client_secret: ${LOOKER_CLIENT_SECRET:}
verify_ssl: ${LOOKER_VERIFY_SSL:true}
timeout: 600s
use_client_oauth: ${LOOKER_USE_CLIENT_OAUTH:false}
show_hidden_models: ${LOOKER_SHOW_HIDDEN_MODELS:true}
show_hidden_explores: ${LOOKER_SHOW_HIDDEN_EXPLORES:true}
show_hidden_fields: ${LOOKER_SHOW_HIDDEN_FIELDS:true}
```

The source config maps into:

- `Config` struct (internal/sources/looker) containing parameters like BaseURL, ClientId, ClientSecret, flags for hidden metadata visibility, OAuth usage, and session length.
- `Source` struct holding API settings (`rtl.ApiSettings`), a Looker SDK client (`v4.LookerSDK`), and OAuth token source management.

The source interface provides methods for:

- Retrieving the configured `LookerSDK` client, handling authentication and token refresh.
- Returning API settings and token header names.
- Managing client authorization modes (OAuth or basic client credentials).

### Looker API Settings (`rtl.ApiSettings`)

Encapsulates connection details:

- Base URL (Looker API endpoint)
- API Version (4.0)
- SSL verification flag
- Client ID and secret

### Source Initialization & Authentication Flow

- If `use_client_oauth` is false, the source initializes with `NewLookerSDK` using client ID/secret for direct authentication.
- If true, it expects OAuth tokens passed with each request and propagates the client IP from context headers for audit/logging purposes.

```mermaid
graph TD
    subgraph "Config (tools.yaml / looker.yaml)"
        Y[kind: source, name, base_url, client_id, client_secret, verify_ssl, use_client_oauth, ...]
    end

    subgraph Source
        SC[Config struct]
        S[Source struct]
        SDK[v4.LookerSDK]
        AS[rtl.ApiSettings]
    end

    Y --> SC
    SC --> S
    SC --> AS
    AS --> S
    S --> SDK
```

---

### Prebuilt Configuration Package

A fully configured Looker tool suite can be enabled via the `--prebuilt looker` flag. It leverages environment variables for credentials and secrets:

| Env Variable            | Description                         | Default  |
|------------------------|-----------------------------------|----------|
| `LOOKER_BASE_URL`       | Base URL of the Looker instance    | Required |
| `LOOKER_CLIENT_ID`      | API Client ID                      | Required |
| `LOOKER_CLIENT_SECRET`  | API Client Secret                  | Required |
| `LOOKER_VERIFY_SSL`     | SSL verification enabled           | true     |
| `LOOKER_USE_CLIENT_OAUTH`| Use client OAuth flow             | false    |

This setup loads a comprehensive suite of source and tool definitions covering metadata, queries, dashboards, looks, and admin operations.

---

## Summary Diagram: Natural Language Space to Code Entity Space

```mermaid
graph TD
    NL_NaturalLanguage["Natural Language / Agent Requests"]
    MCP_Invocation["MCP Invocation / ResourceManager"]

    Tool_LookerQuery["Tool: looker-query (internal/tools/looker/lookerquery)"]
    Tool_LookerQuerySql["Tool: looker-query-sql (internal/tools/looker/lookerquerysql)"]
    Tool_LookerGenerateEmbedUrl["Tool: looker-generate-embed-url (internal/tools/looker/lookergenerateembedurl)"]
    Tool_GetDashboards["Tool: looker-get-dashboards (internal/tools/looker/lookergetdashboards)"]

    Source_Looker["Source: Looker (internal/sources/looker)"]
    SDK_LookerGo["Looker SDK (v4.LookerSDK)"]

    NL_NaturalLanguage --> MCP_Invocation
    MCP_Invocation --> Tool_LookerQuery
    MCP_Invocation --> Tool_LookerQuerySql
    MCP_Invocation --> Tool_LookerGenerateEmbedUrl
    MCP_Invocation --> Tool_GetDashboards

    Tool_LookerQuery --> Source_Looker
    Tool_LookerQuerySql --> Source_Looker
    Tool_LookerGenerateEmbedUrl --> Source_Looker
    Tool_GetDashboards --> Source_Looker

    Source_Looker --> SDK_LookerGo
```

---

## Key Classes and Packages

| Code Entity                              | Responsibility                                                  | Notes                                      |
|----------------------------------------|----------------------------------------------------------------|--------------------------------------------|
| `internal/sources/looker.Config`       | Configuration for Looker Source                                 | Parses source YAML configuration           |
| `internal/sources/looker.Source`       | Looker API client management and connection                    | Provides `GetLookerSDK(ctx, token)`        |
| `internal/tools/looker/lookercommon`   | Shared utilities, parameter definitions, field extraction      | Contains `ExtractLookerFieldProperties`    |
| `internal/tools/looker/lookerquery`    | Implements the `looker-query` tool                             | Inline query execution                      |
| `internal/tools/looker/lookerquerysql` | Implements `looker-query-sql` tool                             | SQL generation                             |
| `internal/tools/looker/lookergenerateembedurl` | Generates embed URLs for Looker content               | Embedding URLs for dashboards, looks       |
| `internal/tools/looker/lookergetdashboards` | Lists and filters dashboards                                | Dashboard metadata retrieval                 |
| `internal/tools/looker/lookerconversationalanalytics` | Conversational analytics integration                       | Natural language query handling             |

---

# Sources

- `internal/tools/looker/lookerquery/lookerquery.go` [36-150]()
- `internal/tools/looker/lookerquerysql/lookerquerysql.go` [33-139]()
- `internal/tools/looker/lookergenerateembedurl/lookergenerateembedurl.go` [15-165]()
- `internal/tools/looker/lookergetdashboards/lookergetdashboards.go` [33-185]()
- `internal/tools/looker/lookercommon/lookercommon.go` [14-106]()
- `internal/tools/looker/lookerconversationalanalytics/lookerconversationalanalytics.go` [15-181]()
- `internal/sources/looker/looker.go` [14-230]()
- `internal/prebuiltconfigs/tools/looker.yaml` [1-149]()
- `tests/looker/looker_integration_test.go` [15-198]()

---

# Page: Prebuilt Configurations

# Prebuilt Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ALLOYDBADMIN_README.md](docs/ALLOYDBADMIN_README.md)
- [docs/ALLOYDBPG_README.md](docs/ALLOYDBPG_README.md)
- [docs/BIGQUERY_README.md](docs/BIGQUERY_README.md)
- [docs/CLOUDSQLMSSQLADMIN_README.md](docs/CLOUDSQLMSSQLADMIN_README.md)
- [docs/CLOUDSQLMSSQL_README.md](docs/CLOUDSQLMSSQL_README.md)
- [docs/CLOUDSQLMYSQLADMIN_README.md](docs/CLOUDSQLMYSQLADMIN_README.md)
- [docs/CLOUDSQLMYSQL_README.md](docs/CLOUDSQLMYSQL_README.md)
- [docs/CLOUDSQLPGADMIN_README.md](docs/CLOUDSQLPGADMIN_README.md)
- [docs/CLOUDSQLPG_README.md](docs/CLOUDSQLPG_README.md)
- [docs/LOOKER_README.md](docs/LOOKER_README.md)
- [docs/SPANNER_README.md](docs/SPANNER_README.md)
- [docs/en/integrations/spanner/prebuilt-configs/spanner-googlesql-dialect.md](docs/en/integrations/spanner/prebuilt-configs/spanner-googlesql-dialect.md)
- [docs/en/integrations/spanner/prebuilt-configs/spanner-postgresql-dialect.md](docs/en/integrations/spanner/prebuilt-configs/spanner-postgresql-dialect.md)
- [docs/en/integrations/spanner/tools/spanner-search-catalog.md](docs/en/integrations/spanner/tools/spanner-search-catalog.md)
- [internal/prebuiltconfigs/tools/alloydb-postgres.yaml](internal/prebuiltconfigs/tools/alloydb-postgres.yaml)
- [internal/prebuiltconfigs/tools/cloud-sql-mssql-observability.yaml](internal/prebuiltconfigs/tools/cloud-sql-mssql-observability.yaml)
- [internal/prebuiltconfigs/tools/cloud-sql-mssql.yaml](internal/prebuiltconfigs/tools/cloud-sql-mssql.yaml)
- [internal/prebuiltconfigs/tools/cloud-sql-mysql-observability.yaml](internal/prebuiltconfigs/tools/cloud-sql-mysql-observability.yaml)
- [internal/prebuiltconfigs/tools/cloud-sql-mysql.yaml](internal/prebuiltconfigs/tools/cloud-sql-mysql.yaml)
- [internal/prebuiltconfigs/tools/cloud-sql-postgres-observability.yaml](internal/prebuiltconfigs/tools/cloud-sql-postgres-observability.yaml)
- [internal/prebuiltconfigs/tools/cloud-sql-postgres.yaml](internal/prebuiltconfigs/tools/cloud-sql-postgres.yaml)
- [internal/prebuiltconfigs/tools/firestore.yaml](internal/prebuiltconfigs/tools/firestore.yaml)
- [internal/prebuiltconfigs/tools/mssql.yaml](internal/prebuiltconfigs/tools/mssql.yaml)
- [internal/prebuiltconfigs/tools/mysql.yaml](internal/prebuiltconfigs/tools/mysql.yaml)
- [internal/prebuiltconfigs/tools/postgres.yaml](internal/prebuiltconfigs/tools/postgres.yaml)
- [internal/prebuiltconfigs/tools/spanner-postgres.yaml](internal/prebuiltconfigs/tools/spanner-postgres.yaml)
- [internal/prebuiltconfigs/tools/spanner.yaml](internal/prebuiltconfigs/tools/spanner.yaml)
- [internal/sources/dataplex/searchcatalog/search_catalog.go](internal/sources/dataplex/searchcatalog/search_catalog.go)
- [internal/sources/dataplex/searchcatalog/search_catalog_test.go](internal/sources/dataplex/searchcatalog/search_catalog_test.go)

</details>



The MCP Toolbox provides **Prebuilt Configurations** to simplify deploying Model Context Protocol (MCP) servers customized for common database and service environments. Instead of manually authoring a `tools.yaml` configuration, users can employ the `--prebuilt` flag to load embedded, production-grade YAML configurations optimized for specific databases or Google Cloud services.

## The --prebuilt Flag

The `--prebuilt` flag instructs the MCP Toolbox server to initialize its data sources and tools from YAML configurations embedded in the binary. This facilitates zero-configuration startup without local config files, enabling quick demos or production usage.

Usage examples:

```bash
# Run MCP Toolbox with the BigQuery prebuilt configuration via npx
npx -y @toolbox-sdk/server@latest --prebuilt bigquery --stdio

# Run the compiled binary with PostgreSQL prebuilt config
./toolbox serve --prebuilt postgres
```

The key string passed to `--prebuilt` corresponds to YAML resource files embedded under `internal/prebuiltconfigs/tools`.

## Embedded Configuration Architecture

Prebuilt configurations are stored as YAML files in the `internal/prebuiltconfigs/tools` directory. These files are compiled into the Go binary using Go's embed package and exposed via the `prebuiltconfigs` package [internal/prebuiltconfigs/prebuiltconfigs.go:15-40]().

At runtime, when the `--prebuilt` flag is set, the server calls:

- `GetPrebuiltTool(key string) ([]byte, error)` which loads the raw YAML bytes for the given prebuilt key [internal/prebuiltconfigs/prebuiltconfigs.go:42-50]().

- These YAML documents often contain multiple resources separated by `---`.

- Environment variable placeholders (e.g. `${POSTGRES_HOST}`) are left in the YAML and later substituted dynamically by the server during unmarshalling [internal/server/config.go:167-193]().

### Data Flow: Loading a Prebuilt Configuration

```mermaid
sequenceDiagram
    participant CLI as "CLI (cmd/root.go)"
    participant Prebuilt as "prebuiltconfigs.GetPrebuiltTool"
    participant EmbeddedFS as "Embedded FS (internal/prebuiltconfigs/tools)"
    participant Server as "Server ResourceManager (internal/server)"
    participant Unmarshal as "UnmarshalPrimitiveConfig"

    CLI->>Prebuilt: Request config for key (--prebuilt)
    Prebuilt->>EmbeddedFS: Load <key>.yaml embedded bytes
    EmbeddedFS-->>Prebuilt: Return raw YAML
    Prebuilt-->>CLI: Return raw YAML with env placeholders
    CLI->>Server: InitializeConfigs with YAML
    Server->>Server: Substitute env vars
    Server->>Unmarshal: Parse YAML into sources, tools, groups, etc.
    Unmarshal-->>Server: Config primitives
    Server-->>CLI: Ready MCP Server primitives
```

Sources: [internal/prebuiltconfigs/prebuiltconfigs.go:42-50](), [internal/server/config.go:167-193](), [cmd/root.go:185-190]()

## Available Prebuilt Configurations

The following is a non-exhaustive list of prebuilt keys and their primary intended targets. Each typically defines at least one **Source** resource and multiple **Tool** resources (with optional groups/toolsets) to provide rich functionality.

| Prebuilt Key            | Target Service / Backend           | Key Environment Variables (examples)                                   |
|------------------------|----------------------------------|-----------------------------------------------------------------------|
| `postgres`             | Standard PostgreSQL               | `POSTGRES_HOST`, `POSTGRES_DATABASE`, `POSTGRES_USER` [..postgres.yaml:18-22..]()            |
| `mysql`                | Standard MySQL                   | `MYSQL_HOST`, `MYSQL_DATABASE`, `MYSQL_USER` [..mysql.yaml:18-22..]()                  |
| `mssql`                | Microsoft SQL Server             | `MSSQL_HOST`, `MSSQL_DATABASE`, `MSSQL_USER` [..mssql.yaml:18-22..]()            |
| `bigquery`             | Google BigQuery                  | `BIGQUERY_PROJECT`, `BIGQUERY_LOCATION` [..bigquery.yaml:18-19..]()          |
| `alloydb-postgres`     | Google Cloud AlloyDB (Postgres) | `ALLOYDB_POSTGRES_PROJECT`, `ALLOYDB_POSTGRES_CLUSTER` [..alloydb-postgres.yaml:18-20..]() |
| `cloud-sql-postgres`   | Cloud SQL for PostgreSQL         | `CLOUD_SQL_POSTGRES_INSTANCE`, `CLOUD_SQL_POSTGRES_PROJECT` [..cloud-sql-postgres.yaml:18-20..]() |
| `cloud-sql-mysql`      | Cloud SQL for MySQL              | `CLOUD_SQL_MYSQL_INSTANCE`, `CLOUD_SQL_MYSQL_PROJECT` [..cloud-sql-mysql.yaml:18-20..]()     |
| `cloud-sql-mssql`      | Cloud SQL for MSSQL              | `CLOUD_SQL_MSSQL_INSTANCE`, `CLOUD_SQL_MSSQL_PROJECT` [..cloud-sql-mssql.yaml:18-20..]()     |
| `spanner`              | Cloud Spanner                   | `SPANNER_PROJECT`, `SPANNER_INSTANCE`, `SPANNER_DATABASE` [..spanner.yaml:18-20..]()       |
| `firestore`            | Google Cloud Firestore           | `FIRESTORE_PROJECT`, `FIRESTORE_DATABASE` [..firestore.yaml:18-19..]()                   |
| `clickhouse`           | ClickHouse DB                   | `CLICKHOUSE_HOST`, `CLICKHOUSE_USER`, `CLICKHOUSE_PASSWORD` [internal/prebuiltconfigs/tools/clickhouse.yaml:18-22]() |
| `elasticsearch`        | Elasticsearch                   | `ELASTICSEARCH_ADDRESS`, `ELASTICSEARCH_USER` [internal/prebuiltconfigs/tools/elasticsearch.yaml:18-21]() |

The prebuilt configurations commonly define environment-variable-based connection parameters with fallbacks, for example:

```yaml
host: ${POSTGRES_HOST:localhost}
port: ${POSTGRES_PORT:5432}
database: ${POSTGRES_DATABASE}
```

Sources: [internal/prebuiltconfigs/tools/postgres.yaml:15-23](), [internal/prebuiltconfigs/tools/mysql.yaml:15-23](), [internal/prebuiltconfigs/tools/bigquery.yaml:15-25](), [internal/prebuiltconfigs/tools/alloydb-postgres.yaml:15-25]()

## Technical Implementation: Example of BigQuery Prebuilt

The `bigquery` prebuilt config illustrates typical structuring:

- One source named `bigquery-source` of kind `source` and type `bigquery`.
- Multiple tools linked to that source, such as `execute_sql`, `forecast`, and conversational analytics tools.
- Tools are grouped logically into **groups** or **toolsets** to define subsets of functionality, e.g., data querying vs analytics [internal/prebuiltconfigs/tools/bigquery.yaml]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Run a forecast on my BigQuery data'"]
    end

    subgraph "Code Entity Space (bigquery.yaml)"
        PrebuiltKey["--prebuilt bigquery"]
        SourceEntity["bigquery-source (kind: source, type: bigquery)"]
        
        subgraph "Group Entities"
            DataGroup["kind: group (name: data)"]
            AnalyticsGroup["kind: group (name: analytics)"]
        end

        subgraph "Tool Entities"
            ExecSQL["execute_sql (type: bigquery-execute-sql)"]
            Forecast["forecast (type: bigquery-forecast)"]
            AskInsights["ask_data_insights (type: bigquery-conversational-analytics)"]
        end
    end

    UserIntent --> PrebuiltKey
    PrebuiltKey --> SourceEntity
    SourceEntity --> ExecSQL
    SourceEntity --> Forecast
    SourceEntity --> AskInsights
    
    DataGroup --> ExecSQL
    AnalyticsGroup --> Forecast
    AnalyticsGroup --> AskInsights
```

### Configuration Loading Steps

1. `GetPrebuiltTool("bigquery")` returns embedded YAML with `${BIGQUERY_PROJECT}` and other variables.
2. Server substitutes environment variables dynamically.
3. YAML is unmarshalled into server internal structs: `SourceConfig`, `ToolConfig`, and `GroupConfig`.
4. Tools reference the source by name: e.g. `source: bigquery-source`.
5. Groups compile collections of tools for logical organization or UI presentation.

Sources: [internal/prebuiltconfigs/tools/bigquery.yaml:15-53](), [internal/server/config.go:167-193]()

## Advanced Prebuilt: AlloyDB and Cloud SQL Integration

Some modern prebuilts bundle multiple related sources for management and observability beyond simple query execution. For example, `cloud-sql-postgres` includes several sources:

- `cloudsql-pg-source`: The primary PostgreSQL SQL interface.
- `cloud-sql-admin-source`: Interfaces to Cloud SQL Admin APIs for instance management features such as backups and cloning.
- `cloud-monitoring-source`: Provides Cloud Monitoring metrics as tools.

Together these support a broad feature set, from query execution to instance lifecycle and performance monitoring.

```mermaid
graph LR
    subgraph "Cloud SQL Postgres Prebuilt Config"
        direction TB
        S1["Source: cloudsql-pg-source (Postgres SQL)"]
        S2["Source: cloud-sql-admin-source (Admin API)"]
        S3["Source: cloud-monitoring-source (Metrics)"]
    end

    subgraph "Tools"
        T1["execute_sql (postgres-execute-sql)"]
        T2["create_backup (cloud-sql-create-backup)"]
        T3["list_active_queries (postgres-list-active-queries)"]
    end

    S1 --> T1
    S2 --> T2
    S1 --> T3

    subgraph "Backend Services"
        DB[("Cloud SQL Instance")]
        API["Cloud SQL Admin API"]
        Mon["Cloud Monitoring Service"]
    end

    T1 --> DB
    T2 --> API
    T3 --> DB
```

This multi-source approach allows tooling for both data queries and administrative operations within a single MCP server instance.

Sources: [internal/prebuiltconfigs/tools/cloud-sql-postgres.yaml:15-90](), [internal/prebuiltconfigs/tools/cloud-sql-mysql.yaml:90-100](), [internal/sources/cloudsqladmin/cloud_sql_admin.go:32-52]()

### Example: Complex SQL Tools for Observability

Within `cloud-sql-postgres`, sophisticated SQL queries are embedded as tools, such as `list_memory_configurations` which runs a combined query to get memory settings from PostgreSQL system tables:

```yaml
kind: tool
name: list_memory_configurations
type: postgres-sql
source: cloudsql-pg-source
description: List PostgreSQL memory-related configurations from pg_settings.
statement: |
  (
      SELECT
      name,
      pg_size_pretty((setting::bigint * 1024)::bigint) setting
      FROM pg_settings
      WHERE name IN ('work_mem', 'maintenance_work_mem')
  )
  UNION ALL
  (
      SELECT
      name,
      pg_size_pretty((((setting::bigint) * 8) * 1024)::bigint)
      FROM pg_settings
      WHERE name IN ('shared_buffers', 'wal_buffers', 'effective_cache_size', 'temp_buffers')
  )
  ORDER BY 1 DESC;
```

This tool exemplifies embedding complex logic for database insight in a prebuilt tool.

Sources: [internal/prebuiltconfigs/tools/cloud-sql-postgres.yaml:95-115]()

## Summary

The prebuilt configurations system in MCP Toolbox is a key convenience and productivity feature enabling fast startup and standardized, robust tooling sets for popular databases and Google Cloud services:

- Embedded YAML configs under `internal/prebuiltconfigs/tools` are accessed by key name via `GetPrebuiltTool`.
- Environment variable substitution supports flexible deployment without YAML editing.
- Prebuilt definitions include sources for database connections and rich toolsets for querying, observability, administration, analytics, and management.
- Groups or toolsets organize tools into logical collections.
- Popular prebuilts cover PostgreSQL, MySQL, MSSQL, BigQuery, AlloyDB, Cloud SQL variants, Spanner, Firestore, Elasticsearch, ClickHouse, Looker, and others.

This design allows users to quickly launch MCP server instances with battle-tested default skills and extend or override them with custom YAML as needed.

Sources:  
[internal/prebuiltconfigs/prebuiltconfigs.go:1-60](),  
[internal/prebuiltconfigs/tools/postgres.yaml:1-175](),  
[internal/prebuiltconfigs/tools/mysql.yaml:1-86](),  
[internal/prebuiltconfigs/tools/cloud-sql-postgres.yaml:1-173](),  
[internal/prebuiltconfigs/tools/bigquery.yaml:1-104](),  
[internal/prebuiltconfigs/tools/alloydb-postgres.yaml:1-199](),  
[internal/prebuiltconfigs/tools/spanner.yaml:1-71](),  
[internal/prebuiltconfigs/tools/firestore.yaml:1-102](),  
[internal/prebuiltconfigs/tools/cloud-sql-mysql.yaml:1-139](),  
[internal/prebuiltconfigs/tools/mssql.yaml:1-40](),  
[internal/server/config.go:167-193](),  
[cmd/root.go:185-190](),  
[internal/sources/cloudsqladmin/cloud_sql_admin.go:32-52]()

---

# Page: Prompts, Resources & Embedding Models

# Prompts, Resources & Embedding Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/documentation/configuration/embedding-models/_index.md](docs/en/documentation/configuration/embedding-models/_index.md)
- [docs/en/documentation/configuration/embedding-models/gemini.md](docs/en/documentation/configuration/embedding-models/gemini.md)
- [docs/en/documentation/configuration/groups/_index.md](docs/en/documentation/configuration/groups/_index.md)
- [docs/en/documentation/configuration/prompts/_index.md](docs/en/documentation/configuration/prompts/_index.md)
- [docs/en/documentation/configuration/sources/_index.md](docs/en/documentation/configuration/sources/_index.md)
- [docs/en/documentation/configuration/toolsets/_index.md](docs/en/documentation/configuration/toolsets/_index.md)
- [internal/embeddingmodels/gemini/gemini.go](internal/embeddingmodels/gemini/gemini.go)
- [internal/embeddingmodels/gemini/gemini_test.go](internal/embeddingmodels/gemini/gemini_test.go)
- [internal/server/mcp/mcp.go](internal/server/mcp/mcp.go)
- [internal/server/mcp/util/util.go](internal/server/mcp/util/util.go)
- [internal/server/mcp/v20260728/extensions.go](internal/server/mcp/v20260728/extensions.go)
- [internal/server/mcp/v20260728/extensions_test.go](internal/server/mcp/v20260728/extensions_test.go)
- [internal/server/mcp/v20260728/manifests.go](internal/server/mcp/v20260728/manifests.go)
- [internal/server/mcp/v20260728/manifests_test.go](internal/server/mcp/v20260728/manifests_test.go)
- [internal/server/mcp/v20260728/method.go](internal/server/mcp/v20260728/method.go)
- [internal/server/mcp/v20260728/method_test.go](internal/server/mcp/v20260728/method_test.go)
- [internal/server/mcp/v20260728/types.go](internal/server/mcp/v20260728/types.go)
- [internal/server/primitives/primitives.go](internal/server/primitives/primitives.go)

</details>



This section provides a high-level overview of three important non-tool primitives exposed and managed by the MCP Toolbox server: **Prompts**, **Resources (and Resource Templates)**, and **Embedding Models**. These primitives extend the server’s capabilities beyond just tools, facilitating expressive and reusable LLM interactions, parameter embedding for semantic tasks, and flexible resource management.

We provide foundational context and relationships here, and link out to detailed child pages for in-depth technical and configuration details:

- [Prompts & Promptsets](#6.1)
- [Resources & Resource Templates](#6.2)
- [Embedding Models](#6.3)

---

## 6. Overview of Non-Tool Primitives

Within the MCP protocol, Toolbox manages several kinds of “primitive” entities beyond traditional executable tools. These primitives are exposed through MCP methods, and are scoped by Groups (or Toolsets) to allow organized discovery and invocation.

The **PrimitiveManager** is the core data structure that holds all registered primitives in the server, including:

- **Prompts** (`prompts` map)
- **Resources** (`resources` map)
- **Resource Templates** (`resourceTemplates` map)
- **Embedding Models** (`embeddingModels` map)

These primitives interact with each other and with tools during request processing, enabling advanced capabilities such as prompting strategies, resource resolution, and semantic parameter embedding.

```mermaid
flowchart TB
    subgraph Code_Entity_Space
        PM[PrimitiveManager (internal/server/primitives/primitives.go)]
        PM --> Prompts["prompts map (prompts.Prompt)"]
        PM --> Resources["resources map (resources.Resource)"]
        PM --> ResourceTemplates["resourceTemplates map (resources.ResourceTemplate)"]
        PM --> EmbeddingModels["embeddingModels map (embeddingmodels.EmbeddingModel)"]
    end

    subgraph Natural_Language_Space
        LLMClients[LLM / Agents / Clients]
        MCPProtocol[MCP JSON-RPC Protocol]
    end

    LLMClients -- "MCP Requests (prompts/list, resources/read, tools/call)" --> MCPProtocol
    MCPProtocol -- "Uses Primitives managed by PrimitiveManager" --> PM
```

**Sources:**  
- `[internal/server/primitives/primitives.go:33-71]()`

---

## 6.1 Prompts & Promptsets

**Prompts** constitute reusable templates or instructions shaped specifically for LLM interactions. They standardize how inputs and context are provided to language models for various tasks.

- Each prompt is represented by the `Prompt` interface and can be defined declaratively through a `PromptConfig`.
- Prompts are grouped into **Promptsets**, analogous to toolsets or groups, which aggregate related prompts under a common manifest.
- The Toolbox server exposes MCP methods `prompts/list` and `prompts/get` to enumerate and retrieve prompts within a group.

The prompt system integrates tightly with MCP’s JSON-RPC handlers. For example, handling a `prompts/list` method call enumerates all prompts registered in the group, generating a manifest describing their parameters and metadata.

This mechanism allows clients to discover and invoke LLM prompt templates programmatically, facilitating structured prompt usage across different agents and tools.

```mermaid
graph TD
    subgraph "Code Entity Space"
        RM["ResourceManager"]
        RM --> PS["Promptset (prompts.Promptset)"]
        PS --> P1["Prompt (prompts.Prompt)"]
        PS --> P2["Prompt"]
        P1 --> M1["Prompt Manifest (MCP)"]
        P2 --> M2["Prompt Manifest (MCP)"]
    end

    subgraph "Natural Language Space"
        MCPClient["MCP Client (LLM / Agent)"]
        MCPClient -->|prompts/list| PS
        MCPClient -->|prompts/get| P1
        M1 --> MCPClient
        M2 --> MCPClient
    end
```

For details, see the child page [Prompts & Promptsets](#6.1).

**Sources:**  
- `[internal/server/mcp/v20260728/method.go:59-62]()`  
- `[internal/server/mcp/v20260728/manifests.go:186-200]()`  
- `[internal/server/primitives/primitives.go:101-106]()`

---

## 6.2 Resources & Resource Templates

**Resources** are structured or unstructured pieces of data that can be exposed via MCP, typically serving as reference content or data assets for tools and prompts. Resources may be files, text blobs, or UI-related assets.

- The `internal/resources` package manages resource and resource template abstractions.
- **Resource Templates** provide URI templating to dynamically resolve resources based on parameters.
- UI-specific resources and templates provide the basis for MCP Apps integration, supporting rich user interfaces.
- MCP methods exposed include `resources/list`, `resources/templates/list`, and `resources/read`.

Groups scope resources alongside prompts and tools, facilitating modularity and access control.

```mermaid
flowchart LR
    subgraph Code_Entity_Space
        PM["PrimitiveManager"]
        PM --> R["Resource (resources.Resource)"]
        PM --> RT["ResourceTemplate"]
        R --> RHandler["resourcesReadHandler"]
    end
    subgraph Natural_Language_Space
        MCPClient["MCP Client"]
        MCPClient -->|resources/list| R
        MCPClient -->|resources/templates/list| RT
        MCPClient -->|resources/read| RHandler
    end
```

For a deep dive, see the child page [Resources & Resource Templates](#6.2).

**Sources:**  
- `[internal/server/mcp/v20260728/method.go:53-58]()`  
- `[internal/server/primitives/primitives.go:108-122]()`  
- `[docs/en/documentation/configuration/groups/_index.md]()`  

---

## 6.3 Embedding Models

**Embedding Models** are services that transform input text into vector embeddings—numerical multi-dimensional representations suitable for semantic similarity searches and machine learning workflows.

### Role in Toolbox

Embedding Models enable **semantic tasks** by embedding strings during tool invocation:

- Tools mark string parameters with an `embeddedBy` field that names an embedding model.
- Parameters with `valueFromParam` allow hidden vector parameters to derive values from visible text parameters and embed them automatically.
- Embeddings are produced before the tool’s main action, making semantic similarity queries and vector ingestion workflows possible.

### Gemini Embedding Model

The MCP Toolbox includes native support for the **Gemini** embedding model implementation.

Key config fields:

| Field       | Description                                        |
|-------------|--------------------------------------------------|
| `name`      | Unique model name referenced in `embeddedBy`     |
| `type`      | Model type, e.g., `"gemini"`                      |
| `model`     | Specific Gemini model name, e.g., `"gemini-embedding-001"` |
| `apiKey`    | API key for Google AI backend authentication      |
| `project`   | GCP Project for Vertex AI backend                 |
| `location`  | GCP Cloud location for Vertex AI                  |
| `dimension` | Output vector dimension if specified              |

The model config supports automatic fallback to environment variables and both **Google AI API** and **Vertex AI** authentication flows.

### Vector Formatting

Embedding outputs are formatted for target databases such as PostgreSQL with pgvector or ClickHouse.

- `FormatVectorForPgvector` produces PostgreSQL vector literal strings in the form `[x, y, z]`.
- `FormatVectorForClickHouse` returns the raw `[]float32` slice for direct binding.

### Embedding Flow During Tool Invocation

```mermaid
graph LR
    subgraph Natural_Language_Space
        UserInput["User Input / Agent"]
        UserInput --> MCPCall["Tool.Invoke() with params"]
    end

    subgraph Code_Entity_Space
        ToolInvoke["Tool.Invoke() (internal/tools/tool.go)"]
        ToolInvoke --> EmbedParams["EmbedParams() (internal/util/parameters/parameters.go)"]
        EmbedParams --> EmbeddingModel["EmbedParameters() (internal/embeddingmodels/gemini/gemini.go)"]
        EmbeddingModel --> GoogleGenAI["Google GenAI API client (genai)"]
        GoogleGenAI --> EmbeddingVectors["[]float32 Vectors"]

        EmbeddingVectors --> VectorFormat["VectorFormatter (internal/embeddingmodels/embeddingmodels.go)"]
        VectorFormat --> DataSource["Source.RunSQL() or equivalent"]
    end

    MCPCall --> ToolInvoke
```

For more information, see the child page [Embedding Models](#6.3).

**Sources:**  
- `[internal/embeddingmodels/gemini/gemini.go:33-172]()`
- `[internal/embeddingmodels/embeddingmodels.go:35-70]()`
- `[docs/en/documentation/configuration/embedding-models/_index.md]()`  
- `[internal/tools/clickhouse/clickhousesql/clickhousesql.go:131-132]()`

---

# Summary

The MCP Toolbox manages a broad set of reusable, composable non-tool primitives that enrich the MCP protocol beyond executing database and service tools:

| Primitive Type             | Description                               | MCP Methods                                  | Configuration & Implementation                                                    |
|----------------------------|-------------------------------------------|----------------------------------------------|------------------------------------------------------------------------------------|
| **Prompts & Promptsets**   | Templates for LLM task and context shaping | `prompts/list`, `prompts/get`                | `Prompt`, `PromptConfig`, `Promptset` interfaces (see Prompts & Promptsets #6.1)  |
| **Resources & Templates**  | Data assets, reference materials, UI assets | `resources/list`, `resources/templates/list`, `resources/read` | `resources.Resource`, `resources.ResourceTemplate` (see Resources & Resource Templates #6.2) |
| **Embedding Models**       | Text-to-vector semantic embedding services | Used during tool invocation parameter processing | `embeddingmodels.EmbeddingModel` interface and Gemini implementation (see Embedding Models #6.3) |

Each primitive type is scoped by **Groups**, enabling modular and secure access control and discovery. The Toolbox server uses the `PrimitiveManager` to hold and serve all primitives, exposing them over MCP JSON-RPC methods.

These features collectively empower rich LLM-based data workflows, combining prompt engineering, data resource lookup, and semantic search embedding in unified MCP endpoints.

---

# Child Pages for Details

- [Prompts & Promptsets](#6.1)  
  Detailed discussion of prompt abstractions, promptsets, prompt implementations, and MCP prompt endpoints.

- [Resources & Resource Templates](#6.2)  
  In-depth coverage of resource kinds, UI resources, resource templates, and resource MCP methods.

- [Embedding Models](#6.3)  
  Deep dive on embedding model abstraction, Gemini model, embedding of parameters, and vector formatting integration.

---

# Appendix: MCP v20260728 Method Routing for Non-Tool Primitives

The MCP server implementation dispatches requests for these primitives to dedicated handlers via `ProcessMethod` in `internal/server/mcp/v20260728/method.go`:

```go
switch method {
    // ...
    case PROMPTS_LIST:
        return promptsListHandler(ctx, id, primitiveMgr, g, body, header)
    case PROMPTS_GET:
        return promptsGetHandler(ctx, id, g, primitiveMgr, body, header)
    case RESOURCES_LIST:
        return resourcesListHandler(ctx, id, primitiveMgr, g, body, header)
    case RESOURCES_TEMPLATES_LIST:
        return resourceTemplatesListHandler(ctx, id, primitiveMgr, g, body, header)
    case RESOURCES_READ:
        return resourcesReadHandler(ctx, id, primitiveMgr, g, body, header)
    // ...
}
```

This architecture cleanly separates primitive-specific logic while enabling seamless integration of prompts, resources, and embedding into MCP client-server workflows.

**Source:** `[internal/server/mcp/v20260728/method.go:44-71]()`

---

# Page: Prompts & Promptsets

# Prompts & Promptsets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/documentation/configuration/embedding-models/_index.md](docs/en/documentation/configuration/embedding-models/_index.md)
- [docs/en/documentation/configuration/embedding-models/gemini.md](docs/en/documentation/configuration/embedding-models/gemini.md)
- [docs/en/documentation/configuration/groups/_index.md](docs/en/documentation/configuration/groups/_index.md)
- [docs/en/documentation/configuration/prompts/_index.md](docs/en/documentation/configuration/prompts/_index.md)
- [docs/en/documentation/configuration/sources/_index.md](docs/en/documentation/configuration/sources/_index.md)
- [docs/en/documentation/configuration/toolsets/_index.md](docs/en/documentation/configuration/toolsets/_index.md)
- [internal/embeddingmodels/gemini/gemini.go](internal/embeddingmodels/gemini/gemini.go)
- [internal/embeddingmodels/gemini/gemini_test.go](internal/embeddingmodels/gemini/gemini_test.go)
- [internal/server/mcp/mcp.go](internal/server/mcp/mcp.go)
- [internal/server/mcp/util/util.go](internal/server/mcp/util/util.go)
- [internal/server/mcp/v20260728/extensions.go](internal/server/mcp/v20260728/extensions.go)
- [internal/server/mcp/v20260728/extensions_test.go](internal/server/mcp/v20260728/extensions_test.go)
- [internal/server/mcp/v20260728/manifests.go](internal/server/mcp/v20260728/manifests.go)
- [internal/server/mcp/v20260728/manifests_test.go](internal/server/mcp/v20260728/manifests_test.go)
- [internal/server/mcp/v20260728/method.go](internal/server/mcp/v20260728/method.go)
- [internal/server/mcp/v20260728/method_test.go](internal/server/mcp/v20260728/method_test.go)
- [internal/server/mcp/v20260728/types.go](internal/server/mcp/v20260728/types.go)
- [internal/server/primitives/primitives.go](internal/server/primitives/primitives.go)

</details>



This page provides a detailed technical overview of the PromptConfig and Prompt interfaces, the custom "prompt" type in MCP Toolbox, the concept of promptsets (as part of MCP Groups), and the Model Context Protocol (MCP) methods related to prompts such as `prompts/list` and `prompts/get`. The scope includes how prompts are represented within the system, how they are managed and grouped, and how the MCP server processes related client requests.

---

## 1. Overview and Purpose

In MCP Toolbox, **Prompts** are a fundamental primitive along with tools, resources, and embedding models. They represent reusable, parameterizable configurations of text or query templates designed for use with language models or other AI components. Promptsets or prompt collections are scoped and exposed via **Groups**, similar to other primitives, enabling clients to discover and retrieve prompts available in a given context.

The MCP server exposes operations to list prompts available in a group or fetch details for a specific prompt. These operations form part of the MCP protocol surface (`prompts/list`, `prompts/get`) used by client SDKs and integrations.

---

## 2. Prompt Interfaces and Implementation

### 2.1 `Prompt` Interface and PromptConfig

The internal representation of prompts is defined by the `prompts.Prompt` interface, which encapsulates the methods and behaviors required by a prompt. This includes retrieving the prompt's name, description, and its arguments (parameters).

- **Arguments:** Similar to tools, prompts have typed arguments with descriptions and defaults, represented by `prompts.Arguments`.

- **Custom Prompt Type:** Prompts may use a custom type implementing the interface to define how the prompt text is constructed or processed.

Internally, the `PrimitiveManager` holds a map of prompts accessible by name, allowing thread-safe retrieval and management.

### 2.2 Prompt Manifest Generation for MCP

When the MCP server lists available prompts or gets a single prompt, it converts the internal prompt representation into an MCP-specific manifest object:

- This is done by the `generatePromptManifest` function in `internal/server/mcp/v20260728/manifests.go`.

- The manifest includes:
  - Name
  - Description
  - Arguments: each argument includes the name, description, and whether it is required.

This manifest format complies with the MCP schema for prompt objects, suitable for returning over JSON-RPC.

---
## 3. Promptsets and Group Scoping

**Promptsets** are conceptually defined as a collection of prompts grouped together under an MCP **Group**. Groups in MCP Toolbox are the main organizing unit that scope tools, prompts, resources, and resource templates.

- Groups are a superset of toolsets: they allow scoping prompts alongside tools.

- A Group defines a list of prompt names that it exposes.

- Connecting to a group's MCP endpoint restricts discovery and invocation methods to only the primitives in that group.

- The default (nameless) group contains **all** primitives including all prompts.

- Groups configurable fields for prompts include:
  - `prompts` list: the prompt names included.
  - Optional description and cache TTL.

- Trying to add UI resources to groups fails startup validation, and groups must be uniquely named.

Example group scoping prompts:

```yaml
kind: group
name: data_analyst
description: Prompts and tools for data exploration
prompts:
  - summarize_results
  - query_explanation
tools:
  - execute_sql
```

This aids clients in safe and contextually appropriate prompt usage.

See the Groups [documentation](docs/en/documentation/configuration/groups/_index.md) for full specification on prompt lists in groups.

---

## 4. MCP Protocol: Prompts Methods

The MCP server supports listing all prompts and retrieving individual prompts via JSON-RPC methods:

### 4.1 `prompts/list`

- Implemented in `internal/server/mcp/v20260728/method.go` in the `promptsListHandler` function.

- When a client calls `prompts/list`, the server:
  1. Validates request metadata and headers.
  2. Checks if the client supports the Toolbox MCP extension.
  3. Retrieves the current group from the `PrimitiveManager`.
  4. Iterates over all prompts declared in the group (or all prompts if default).
  5. Generates an MCP prompt manifest for each prompt.
  6. Constructs a `ListPromptsResult` containing all prompt manifests.
  7. Returns this result to the client.

- The response includes caching hints and metadata adhering to MCP caching specification.

### 4.2 `prompts/get`

- Implemented in `internal/server/mcp/v20260728/method.go` in the `promptsGetHandler` function.

- When a client calls `prompts/get` with a prompt name:
  1. Validates the request.
  2. Ensures the prompt exists in the group.
  3. Calls the same manifest generator function for that single prompt.
  4. Returns a `GetPromptResult` containing the prompt manifest.

These methods enable clients to dynamically discover prompts by name and fetch their input schema and description.

---

## 5. Data Flow and Key Functions

### 5.1 Loading Prompts in the Primitive Manager

```mermaid
flowchart TD
  A[Configuration Loading] --> B[PrimitiveManager.SetPrimitives]
  B --> C[Map of prompts (map[string]prompts.Prompt)]
  C -->|GetPrompt(name)| D[Return Prompt Interface]
```

The `PrimitiveManager` stores all prompt primitives and retrieves them by name on request.

### 5.2 MCP Request Processing for `prompts/list` and `prompts/get`

```mermaid
flowchart TD
  Client[Client Request] --> MCPServer[Toolbox MCP Server v20260728]
  MCPServer --> ValidateRequest[validateMetadata & validateHeader]
  ValidateRequest --> CheckExtensions[validateToolboxExtension]
  CheckExtensions --> PrimitiveManager[Get Group from PrimitiveManager]
  PrimitiveManager --> FetchPrompts{Prompts in Group?}
  FetchPrompts -->|Yes| GenerateManifest[generatePromptManifest for each prompt]
  GenerateManifest --> ComposeResponse[ListPromptsResult or GetPromptResult]
  ComposeResponse --> ClientResponse[Send JSON-RPC response]
```

### 5.3 Bridging Natural Language Clients to Prompt Code Entities

```mermaid
graph LR
  NLClient["Natural Language Client"] -->|calls| MCPMethod["MCP method: prompts/list or prompts/get"]
  MCPMethod --> v20260728_Method["internal/server/mcp/v20260728/method.go"]
  v20260728_Method --> PrimitiveMgr["internal/server/primitives/primitives.go: PrimitiveManager"]
  PrimitiveMgr --> PromptsMap["map[string]prompts.Prompt"]
  PromptsMap --> PromptEntity["prompts.Prompt Interface"]
  PromptEntity --> GenerateManifest["generatePromptManifest() in manifests.go"]
  GenerateManifest --> MCPResponse["MCP Prompt Manifest (JSON Schema)"]
```

---

## 6. Summary of Relevant Code Artifacts

| Artifact | Description |
| --- | --- |
| `prompts.Prompt` (interface) | Interface representing prompt objects in code. |
| `PrimitiveManager.GetPrompt` | Thread-safe retrieval method for prompts by name. [internal/server/primitives/primitives.go:101-106]() |
| `generatePromptManifest()` | Converts internal prompt to MCP JSON schema manifest. [internal/server/mcp/v20260728/manifests.go:186-200]() |
| MCP methods: `prompts/list`, `prompts/get` | Handlers processing prompt discovery and fetching. [internal/server/mcp/v20260728/method.go:59-71]() (ProcessMethod dispatch), prompt handlers around lines 59-70 in that file. |
| Group primitive | Scopes prompts (and other primitives) for MCP endpoint segregation. [docs/en/documentation/configuration/groups/_index.md]() |
| MCP Extensions | Toolbox MCP extension check to restrict methods to supported clients. [internal/server/mcp/v20260728/extensions.go:30-50]() |

---

## 7. Additional Notes

- Prompts support typed, named parameters with required flags, aiding client-side input validation.

- Groups ensure prompt scoping and visibility control per-use case or agent persona.

- The MCP protocol underscores careful client capability negotiation, especially around experimental extensions like Toolbox's.

---

# Appendix: Example Prompt Manifest Structure

The MCP prompt manifest exposed via `prompts/list` or `prompts/get` looks like:

```json
{
  "name": "summarize_results",
  "description": "Summarizes query results textually",
  "arguments": [
    {
      "name": "queryResults",
      "description": "Text of query results to summarize",
      "required": true
    },
    {
      "name": "summaryLength",
      "description": "Desired length of summary",
      "required": false
    }
  ]
}
```

This schema is generated programmatically by the server from `prompts.Prompt` implementations via `generatePromptManifest`.

---

# Mermaid Diagrams Recap

## Diagram 1: PrimitiveManager Prompt Storage and Retrieval

```mermaid
flowchart TD
  ConfigLoader["Config/Env Load"] --> PrimitiveManager
  PrimitiveManager["PrimitiveManager"]
  PrimitiveManager --> PromptsMap["map[string]prompts.Prompt"]
  ClientRequest["MCP Request prompts/get or prompts/list"] --> PrimitiveManager
  PrimitiveManager --> ReturnPrompt["prompts.Prompt Interface for PromptName"]
```

## Diagram 2: MCP Prompt Methods Request Flow

```mermaid
flowchart TD
  Client["MCP Client"] -->|calls| MCPServer["Server ProcessMethod"]
  MCPServer --> Validate["validateMetadata and validateHeader"]
  Validate --> ExtCheck["validateToolboxExtension"]
  ExtCheck --> GroupGet["PrimitiveManager.GetGroup"]
  GroupGet --> PromptsList["Get Prompts from Group"]
  PromptsList --> ManifestGen["generatePromptManifest()"]
  ManifestGen --> MCPResponse["Return ListPromptsResult/GetPromptResult"]
  MCPResponse --> Client
```

## Diagram 3: Bridging Natural Language to Prompt Code Entities

```mermaid
graph LR
  NaturalLangClient["Natural Language Client"]
  MCPCalls["MCP JSONRPC Method 'prompts/list' or 'prompts/get'"]
  ServerMethodHandler["internal/server/mcp/v20260728/method.go:ProcessMethod"]
  PrimitiveMgr["PrimitiveManager (Prompts Map)"]
  PromptInterface["prompts.Prompt Interface"]
  ManifestGen["generatePromptManifest() in manifests.go"]
  MCPJSONResponse["MCP-compliant Prompt Manifest (JSON)"]
  
  NaturalLangClient --> MCPCalls
  MCPCalls --> ServerMethodHandler
  ServerMethodHandler --> PrimitiveMgr
  PrimitiveMgr --> PromptInterface
  PromptInterface --> ManifestGen
  ManifestGen --> MCPJSONResponse
  MCPJSONResponse --> NaturalLangClient
```

---

# Sources

- `internal/server/mcp/v20260728/method.go:45-71` (MCP method dispatch, prompts handlers)
- `internal/server/mcp/v20260728/manifests.go:186-200` (`generatePromptManifest`)
- `internal/server/primitives/primitives.go:101-106` (`PrimitiveManager.GetPrompt`)
- `docs/en/documentation/configuration/groups/_index.md` (Group primitive and prompt scoping)
- `internal/server/mcp/v20260728/extensions.go:30-50` (Toolbox MCP extension support validation)

---

This detailed summary should help developers understand how prompts and promptsets are modeled, managed, and exposed over MCP, what key interfaces to interact with, and how requests are processed for dynamic prompt discovery.

---

# Page: Resources & Resource Templates

# Resources & Resource Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/integration.cloudbuild.yaml](.ci/integration.cloudbuild.yaml)
- [.ci/test_with_coverage.sh](.ci/test_with_coverage.sh)
- [.golangci.yaml](.golangci.yaml)
- [cmd/internal/flags.go](cmd/internal/flags.go)
- [cmd/root.go](cmd/root.go)
- [cmd/root_test.go](cmd/root_test.go)
- [docs/en/documentation/configuration/groups/_index.md](docs/en/documentation/configuration/groups/_index.md)
- [docs/en/documentation/configuration/toolsets/_index.md](docs/en/documentation/configuration/toolsets/_index.md)
- [docs/en/integrations/bigtable/prebuilt-configs/_index.md](docs/en/integrations/bigtable/prebuilt-configs/_index.md)
- [docs/en/integrations/bigtable/prebuilt-configs/bigtable.md](docs/en/integrations/bigtable/prebuilt-configs/bigtable.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/prebuiltconfigs/prebuiltconfigs_test.go](internal/prebuiltconfigs/prebuiltconfigs_test.go)
- [internal/prebuiltconfigs/tools/bigtable.yaml](internal/prebuiltconfigs/tools/bigtable.yaml)
- [internal/server/config.go](internal/server/config.go)
- [internal/server/mcp/mcp.go](internal/server/mcp/mcp.go)
- [internal/server/mcp/util/util.go](internal/server/mcp/util/util.go)
- [internal/server/mcp/v20260728/extensions.go](internal/server/mcp/v20260728/extensions.go)
- [internal/server/mcp/v20260728/extensions_test.go](internal/server/mcp/v20260728/extensions_test.go)
- [internal/server/mcp/v20260728/manifests.go](internal/server/mcp/v20260728/manifests.go)
- [internal/server/mcp/v20260728/manifests_test.go](internal/server/mcp/v20260728/manifests_test.go)
- [internal/server/mcp/v20260728/method.go](internal/server/mcp/v20260728/method.go)
- [internal/server/mcp/v20260728/method_test.go](internal/server/mcp/v20260728/method_test.go)
- [internal/server/mcp/v20260728/types.go](internal/server/mcp/v20260728/types.go)
- [internal/server/primitives/primitives.go](internal/server/primitives/primitives.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/telemetry/telemetry.go](internal/telemetry/telemetry.go)
- [tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go](tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go)

</details>



This document provides an in-depth technical reference for the `internal/resources` package within MCP Toolbox. It covers the implementation, data flow, and key functionalities related to file and text resource kinds, the UI resource, resource templates, and the handling of MCP resource-related RPC methods (`resources/list` and `resources/read`). These capabilities enable configurable resource management accessed via MCP protocol with strong integration into the server primitives system.

---

## Overview and Scope

Resources in MCP Toolbox represent configurable named data entities typically loaded from YAML/JSON configurations. They serve as general-purpose payloads or contents, used as inputs or parameters for tools, prompts, and UI features. 

### Key Concepts:

- **Resources**: Concrete resource instances defined by unique names with specific "kinds" (`file`, `text`, `ui` etc.).
- **Resource Templates**: Parameterized templates used to generate resource contents dynamically.
- **MCP Resources Protocol Methods**: RPC handlers for listing resources and reading resource contents in MCP requests.
- **UI Resource**: A special resource type to serve UI assets embedded in the server.

This page focuses solely on the implementation details within the `internal/resources` package and its integration with the MCP server.

---

## 1. Resources & Their Kinds

The `internal/resources` package defines resource abstractions and concrete implementations for the common kinds supported:

- **File Resource**: Represents raw file content loaded from disk.
- **Text Resource**: Represents embedded text snippets defined inline in the configuration.
- **UI Resource**: A special kind that serves web UI assets for the `/ui` route.

Each resource type corresponds to a `Resource` interface, with specific `ResourceConfig` for configuration unmarshaling. Resources are managed by a `PrimitiveManager` allowing lookup by name.

### Resource Interface and Configs

The package exposes:

- `Resource` interface (not viewed fully in provided snippets but inferred):
  - Methods to retrieve resource data by name.
- `ResourceConfig` and concrete structs which are unmarshaled from tool YAML files.

### File Resource

- Represents a file-based resource.
- Loads content from a specified path on disk.
- Allows serving static files or related content.

### Text Resource

- Holds plain text string content embedded directly in the config.
- Useful for adding small snippets or templates inline.

### UI Resource

- Associated with the web UI served at `/ui`.
- Provides embedded assets and static files for the UI frontend.
- Facilitates the Toolbox web interface with no external dependencies.

---

## 2. Resource Templates

Resource templates enable dynamic generation of resource contents based on parameters, supporting advanced use cases such as templated prompts, dynamic files, or generated UI components.

### ResourceTemplate Interface

The package implements `ResourceTemplate` abstractions that tie to configurable templates:

- They include parameter parsing.
- Support runtime generation of actual resource instances based on templates.
- Used by MCP handlers to resolve requests dynamically.

Resource templates are stored alongside resources in the primitive manager.

---

## 3. MCP Resources Handling

The MCP protocol handling of resources involves two major RPC methods:

- **resources/list** — Returns a list of all available resource names.
- **resources/read** — Fetches the content or details of a specified resource.

These are implemented primarily in `internal/server/mcp/v20260728/method.go` and call into the primitives manager which holds initialized resource instances.

### Method Handler Flow

1. The `ProcessMethod` function dispatches MCP RPC to various handlers including those for resources.
2. The `resourcesListHandler` enumerates resource names from the `PrimitiveManager`.
3. The `resourcesReadHandler` resolves requested resource by name and returns its content or metadata.
4. Validations are performed via helper functions to ensure protocol metadata and headers correctness.
5. Errors and response data are wrapped according to MCP JSON-RPC schema.

---

## 4. Integration with Server & Primitive Manager

At server startup or config reload (`internal/server/server.go`), resources and resource templates are initialized similarly to other primitives:

- The `InitializeConfigs` function reads all resource configs and creates resource instances.
- Resources and templates are stored in maps keyed by name.
- The `PrimitiveManager` holds references to these maps and provides thread-safe lookup.
- MCP handlers reference the `PrimitiveManager` to serve resource requests.

This integration pattern allows dynamic reloads and robust resource serving as part of the MCP server ecosystem.

---

## 5. Source to Code Entity Association Diagram

```mermaid
flowchart TD
  A["Natural Language: User requests resource via MCP resources/read method"]
  B["internal/server/mcp/v20260728/method.go:resourcesReadHandler()"]
  C["PrimitiveManager (internal/server/primitives/primitives.go)"]
  D["internal/resources package"]
  E["FileResource / TextResource / UIResource implementations"]
  F["ResourceTemplates management"]
  G["Server Initialization (internal/server/server.go InitializeConfigs)"]

  A --> B
  B --> C
  C --> D
  D --> E
  D --> F
  G --> D
```

- The MCP server receives a resources/read request.
- It calls `resourcesReadHandler` in the MCP v20260728 method dispatcher.
- The handler queries `PrimitiveManager` for the resource by name.
- The `PrimitiveManager` uses instances from the `internal/resources` package.
- Resources may be static like `FileResource`, `TextResource`, or dynamic via resource templates.
- Resources and templates are loaded and initialized during server startup or reload.

**Sources:**  
- `internal/server/mcp/v20260728/method.go:45-71`  
- `internal/server/server.go:75-193`  
- `cmd/root.go:136-181`  

---

## 6. Detailed Data Flow for MCP Resource Reads

```mermaid
sequenceDiagram
  participant Client
  participant MCPServer as MCP Server
  participant PrimitiveMgr as PrimitiveManager
  participant Resources as Resources Package

  Client->>MCPServer: Send MCP `resources/read` request (resource name)
  MCPServer->>MCPServer: Parse request and validate metadata and headers
  MCPServer->>PrimitiveMgr: primitiveMgr.GetResource(name)
  PrimitiveMgr->>Resources: Lookup resource instance by name
  alt Resource found
    Resources-->>PrimitiveMgr: Resource instance
    PrimitiveMgr-->>MCPServer: Resource instance
    MCPServer->>Resources: Read resource content (e.g. file read, text return)
    Resources-->>MCPServer: Resource content bytes
    MCPServer->>Client: Return resource data in response
  else Resource not found
    PrimitiveMgr-->>MCPServer: nil / error
    MCPServer->>Client: Return resource not found error
  end
```

- Client issues a `resources/read` MCP method specifying a resource name.
- Server validates request fields such as protocol version metadata.
- Server requests the resource instance from `PrimitiveManager`.
- Resource instance reads its content (loading file, or returning inline text).
- Server responds with the resource content or appropriate error.

**Sources:**  
- `internal/server/mcp/v20260728/method.go:57-58, 74-133`  
- `internal/server/primitives/primitives.go` (inferred)  
- `internal/resources/file/resource.go` (inferred)  

---

## 7. Resource Template Listing & Usage

MCP also supports listing resource templates via the `resources/templates/list` method.

- The handler `resourceTemplatesListHandler` returns available templates.
- Templates may be instantiated to produce new resources on demand.
- Templates are configured similar to resources and backed by parameter schema.

---

## 8. Bindings in CLI and Configuration

The command line interacts with resource configurations and templates through:

- `cmd/root.go` — The server code loads resource and template configs when starting (`validateReloadEdits`, calls `server.InitializeConfigs`).
- `internal/server/config.go` — Defines `ResourceConfigs` and `ResourceTemplateConfigs` as part of the server configuration struct.
- Flags exposed (e.g., `--config`, `--configs`) aggregate YAML files containing resource definitions.
- Resource kinds `file`, `text`, and `ui` correspond to config unmarshaling paths registered in `internal/resources`.

---

## Summary Table: Core Files Related to Resources & Resource Templates

| File                                   | Role / Description                                    | Line Range / Notes                      |
|---------------------------------------|------------------------------------------------------|---------------------------------------|
| `internal/resources`                   | Package for resources: file, text, UI resource kinds | Entire package inferred                |
| `internal/resources/file/resource.go` | FileResource implementation                          | Inferred                             |
| `internal/resources/text/resource.go` | TextResource implementation                          | Inferred                             |
| `internal/resources/ui/resource.go`   | UIResource implementation                            | Inferred                             |
| `internal/resources/templates.go`     | ResourceTemplate definitions                          | Inferred                             |
| `internal/server/mcp/v20260728/method.go` | MCP methods handling `resources/list`, `resources/read`, etc. | Lines 45-71 for dispatch, 53-58 for resources handlers |
| `internal/server/server.go`            | Server initialization loading resource configs       | Lines 75-193 (InitializeConfigs)       |
| `cmd/root.go`                         | Dynamic reload and config validation with resources  | Lines 136-181 (handleDynamicReload and validation) |
| `internal/server/config.go`            | ServerConfig struct including resource fields        | Lines 41-179                           |
| `cmd/internal/flags.go`                | CLI flags including prebuilt configs affecting resources | Lines 26-83                           |

---

## 9. Bridge Diagram: Natural Language Concepts to Code Entities

```mermaid
graph TD
  subgraph Natural Language Space
    NL_Resources["Resources (file/text/UI)"]
    NL_Template["Resource Templates (parametrized)"]
    NL_MCPList["resources/list MCP method"]
    NL_MCPRead["resources/read MCP method"]
    NL_Server["Toolbox Server"]
  end

  subgraph Code Entity Space
    ResourcesPackage["internal/resources package"]
    FileResourceImpl["FileResource struct"]
    TextResourceImpl["TextResource struct"]
    UIResourceImpl["UIResource struct"]
    ResourceTemplates["ResourceTemplate struct/interface"]
    MCP_Methods["MCP v20260728 method.go handlers"]
    PrimitiveManager["PrimitiveManager (primitives.go)"]
    ServerInitialize["server.go InitializeConfigs"]
    CmdRoot["cmd/root.go validation & reload"]
  end

  NL_Resources --> ResourcesPackage
  ResourcesPackage --> FileResourceImpl
  ResourcesPackage --> TextResourceImpl
  ResourcesPackage --> UIResourceImpl

  NL_Template --> ResourceTemplates
  NR_Template --> MCP_Methods

  NL_MCPList --> MCP_Methods
  NL_MCPRead --> MCP_Methods

  MCP_Methods --> PrimitiveManager
  PrimitiveManager --> ResourcesPackage
  PrimitiveManager --> ResourceTemplates

  NL_Server --> ServerInitialize
  ServerInitialize --> PrimitiveManager
  CmdRoot --> ServerInitialize
```

---

## Notes on Embedded UI Resource

- The UI resource serves the static web frontend available at `/ui`.
- It is compiled as embedded assets within the binary.
- This resource allows serving the embedded Toolbox Web UI without external dependencies.

---

# Conclusion

The MCP Toolbox `internal/resources` package is a foundational primitive set enabling resource management and templating capabilities described and implemented as part of the MCP protocol server. They are tightly integrated with server initialization, runtime primitive manager, and MCP JSON-RPC method handling.

By understanding this package, developers can extend resource types, configure embedded UI assets, and manage template-driven content dynamically served via MCP.

---

# References and Sources

- `internal/server/mcp/v20260728/method.go:45-71,53-58,74-133`  
- `internal/server/server.go:75-193`  
- `cmd/root.go:136-181`  
- `internal/server/config.go:41-179`  
- `cmd/internal/flags.go:26-83`

---

# Page: Embedding Models

# 6.3 Embedding Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/documentation/configuration/embedding-models/_index.md](docs/en/documentation/configuration/embedding-models/_index.md)
- [docs/en/documentation/configuration/embedding-models/gemini.md](docs/en/documentation/configuration/embedding-models/gemini.md)
- [docs/en/documentation/configuration/prompts/_index.md](docs/en/documentation/configuration/prompts/_index.md)
- [docs/en/documentation/configuration/sources/_index.md](docs/en/documentation/configuration/sources/_index.md)
- [internal/embeddingmodels/gemini/gemini.go](internal/embeddingmodels/gemini/gemini.go)
- [internal/embeddingmodels/gemini/gemini_test.go](internal/embeddingmodels/gemini/gemini_test.go)

</details>



This section documents the **EmbeddingModel** abstraction within MCP Toolbox and its implementation for the Gemini embedding model. It also explains how vector embeddings are formatted for vector databases such as PostgreSQL's `pgvector` extension and how semantic embedding is integrated at tool invocation via parameter annotations.

---

## Overview

Embedding models in the MCP Toolbox represent services that convert natural language text into vector embeddings. These vectors enable **semantic queries** — turning intuitive query strings into numerical representations suitable for efficient similarity search in vector databases.

The embedding functionality is primarily used in two key scenarios:

- **Vector Ingestion:** Generating vector embeddings from text input for ingestion into vector-enabled database columns (e.g., `vector(768)` columns in PostgreSQL).
- **Semantic Search:** Transforming search queries into vectors and performing similarity search using nearest neighbor algorithms.

To orchestrate this behavior, Tool parameters in `tools.yaml` can be annotated with the `embeddedBy` field that references an embedding model by name. The Toolbox server automatically intercepts these parameters during tool invocation and replaces them with generated embedding vectors.

A special mechanism, `valueFromParam`, supports hidden parameter duplication to use the same input text for both raw storage and embedding.

---

## EmbeddingModel Abstraction

The EmbeddingModel is represented in code as an interface abstraction defining how embedding models are configured, initialized, and invoked to generate embeddings.

The config interface is:
```go
type EmbeddingModelConfig interface {
  EmbeddingModelConfigType() string
  Initialize(ctx context.Context) (EmbeddingModel, error)
}
```

The EmbeddingModel interface has these core methods:
- `EmbeddingModelType() string` - returns the model type identifier.
- `ToConfig() EmbeddingModelConfig` - returns the configuration struct.
- `EmbedParameters(ctx context.Context, parameters []string) ([][]float32, error)` — accepts string parameters and returns their corresponding vector embeddings.

This design allows extending MCP Toolbox with multiple embedding model backends via config-driven initialization and polymorphic embedding calls.

Sources:  
[internal/embeddingmodels/gemini/gemini.go:28-172]()

---

## Gemini Embedding Model Implementation

### Structure and Initialization

Gemini is Google's embedding model integrated into MCP Toolbox under package `internal/embeddingmodels/gemini`.

The config struct:

```go
type Config struct {
	Name      string `yaml:"name" validate:"required"`
	Type      string `yaml:"type" validate:"required"`
	Model     string `yaml:"model" validate:"required"`
	ApiKey    string `yaml:"apiKey"`
	Project   string `yaml:"project"`
	Location  string `yaml:"location"`
	Dimension int32  `yaml:"dimension"`
}
```

- `Name`: unique name of the embedding model.
- `Type`: must be `"gemini"`.
- `Model`: Gemini model ID (e.g., `"gemini-embedding-001"`).
- `ApiKey`: API key for authentication (optional if using Vertex AI ADC).
- `Project` and `Location`: for Google Vertex AI ADC authentication.
- `Dimension`: vector output size (e.g., 768).

Initialization picks the authentication mode based on provided fields or environment variables:

- If `project` and `location` are set (or environment variables `GOOGLE_CLOUD_PROJECT`/`GOOGLE_CLOUD_LOCATION`), it uses Vertex AI API backend with ADC authentication.
- If `apiKey` is provided (or `GOOGLE_API_KEY`/`GEMINI_API_KEY` env vars), it uses Google AI Gemini API backend with API key authentication.
- If neither, initialization fails with an error about missing credentials.

During initialization:

- It reads user agent string from context for telemetry.
- Creates a `genai.Client` (Google AI Gemini client).
- Returns an `EmbeddingModel` struct wrapping config and the initialized client.

### Embedding API

The function `EmbedParameters`:

```go
func (m EmbeddingModel) EmbedParameters(ctx context.Context, parameters []string) ([][]float32, error) {
    contents := convertStringsToContents(parameters)
    
    embedConfig := &genai.EmbedContentConfig{
        TaskType: "SEMANTIC_SIMILARITY",
    }
    if m.Dimension > 0 {
        embedConfig.OutputDimensionality = genai.Ptr(m.Dimension)
    }
    
    result, err := m.Client.Models.EmbedContent(ctx, m.Model, contents, embedConfig)
    ...
    return embeddings, nil
}
```

- Converts input strings to `genai.Content` objects.
- Calls Gemini API's `EmbedContent` method with `SEMANTIC_SIMILARITY` task.
- Optionally constrains output dimension if configured.
- Collects embedding vectors from the response and returns them as slices of float32.

### Code Entity Diagram: Gemini Embedding Flow

```mermaid
graph TD
  A[Context with Logger & User-Agent] --> B[Config.Initialize()]
  B --> C{Check Credentials}
  C -->|project+location| D[Use Vertex AI Backend (ADC)]
  C -->|apiKey| E[Use Gemini API Backend (API key)]
  C -->|none| F[Return Initialization Error]
  D & E --> G[Create genai.Client]
  G --> H[EmbeddingModel Struct]
  H --> I[EmbedParameters()]
  I --> J[Convert strings to genai.Content]
  J --> K[Call genai.Client.Models.EmbedContent]
  K --> L[Return [][]float32 embeddings]
```

Sources:  
[internal/embeddingmodels/gemini/gemini.go:33-124, 128-172]()  
[internal/embeddingmodels/gemini/gemini_test.go:29-171]()  
[docs/en/documentation/configuration/embedding-models/gemini.md:10-96]()

---

## Vector Formatting for pgvector

The embedding vectors produced by Gemini are raw float32 slices. MCP Toolbox automatically formats these vectors as strings compatible with PostgreSQL's `pgvector` extension or other vector databases that accept vector literals in SQL statements.

Typically, the vector string format is a parenthesized, comma-separated list of floating-point numbers, e.g.:

```
'[0.123,0.456,0.789,...]'
```

This formatting happens during Tool invocation after embeddings are fetched.

---

## Semantic Parameter Embedding During Tool Invocation

Embedding models are integrated into the tool execution lifecycle via `embeddedBy` and `valueFromParam` fields in `tools.yaml` parameters.

### `embeddedBy` Field

- Assigning a parameter `embeddedBy: <embedding-model-name>` causes the Toolbox server to:
  - Identify that this parameter needs to be embedded.
  - Collect the raw string inputs of that parameter at invocation time.
  - Use the specified embedding model to generate a vector embedding.
  - Replace the parameter value with the vector string formatted for the target database column.

Only string-typed parameters support is embedding.

### `valueFromParam` Field (Hidden Parameter Duplication)

When ingesting vectors, often the same raw text is needed twice:

1. Stored as raw text in a text column.
2. Embedded as a vector for a vector column.

Requesting users/agents to provide the exact same string twice is inefficient and error-prone.

The `valueFromParam` field lets one parameter inherit the value of another parameter, which is hidden from the agent and automatically duplicated:

- The original parameter holds the raw text.
- The hidden parameter with `valueFromParam` copies the raw text.
- The hidden parameter also has `embeddedBy` set to invoke embedding.
- The hidden parameter is *excluded* from the manifest sent to LLM agents.

This mechanism simplifies vector ingestion workflows.

### Tool Invocation Example

```yaml
kind: embeddingModel
name: gemini-model
type: gemini
model: gemini-embedding-001
apiKey: ${GOOGLE_API_KEY}
dimension: 768

---

kind: tool
name: insert_embedding
type: postgres-sql
source: my-pg-instance
description: Insert a new document into the database.
statement: |
  INSERT INTO documents (content, embedding)
  VALUES ($1, $2);
parameters:
  - name: content
    type: string
    description: The raw text content to be stored in the database.
  - name: vector_string
    type: string
    description: A hidden parameter holding a copy of 'content' to be embedded as a vector.
    valueFromParam: content
    embeddedBy: gemini-model
```

In the example:

- User provides `content`.
- The hidden `vector_string` parameter duplicates `content` text.
- `vector_string` is embedded by `gemini-model` automatically.
- The `INSERT` statement receives `content` and the embedding vector string.

### Natural Language to Code Entity Mapping Diagram

```mermaid
flowchart LR
  NLText["Natural Language Text Input"]
  -> |"User inputs"|
  InputParam[/"Tool Param 'content'"/]

  HiddenParam[/"Hidden Tool Param 'vector_string'\nvalueFromParam: content\nembeddedBy: gemini-model"/]

  EmbeddingModel[/"EmbeddingModel 'gemini-model'\nCalls EmbedParameters()"/]
  GeminiClient["genai.Client (Gemini API)"]

  EmbeddingModel --> GeminiClient
  HiddenParam --> EmbeddingModel
  InputParam --> HiddenParam

  EmbeddingVector["Embedding Vector (float32 slice)"]
  VectorString["Formatted Vector String\n(e.g., for pgvector)"]

  GeminiClient --> EmbeddingVector
  EmbeddingVector --> VectorString
  VectorString --> |"Passed at invocation"| DBInsert["Database INSERT statement"]
```

---

## Summary Table: Key Classes and Config Fields

| Name                   | Type       | Description                                                       | Location                                          |
|------------------------|------------|-------------------------------------------------------------------|--------------------------------------------------|
| `EmbeddingModelConfig` | interface  | Config interface for embedding models                             | `internal/embeddingmodels`                        |
| `EmbeddingModel`       | interface  | Embedding interface to generate vector embeddings                 | `internal/embeddingmodels`                        |
| `Config`               | struct     | Gemini embedding model configuration                              | `internal/embeddingmodels/gemini/gemini.go:33-41`|
| `EmbeddingModel`       | struct     | Gemini embedding model implementation                             | `internal/embeddingmodels/gemini/gemini.go:128-131`|
| `EmbedParameters`      | method     | Produces vector embeddings from strings                           | `internal/embeddingmodels/gemini/gemini.go:142-172`|
| `embeddedBy`           | YAML field | Parameter field to request automatic embedding                    | Defined in `tools.yaml`                           |
| `valueFromParam`       | YAML field | Enables hidden parameter duplication from another parameter      | Defined in `tools.yaml`                           |

---

## References and Related Documentation

- [Embedding Models Overview and Examples](docs/en/documentation/configuration/embedding-models/_index.md)
- [Gemini Embedding Model Configuration and Usage](docs/en/documentation/configuration/embedding-models/gemini.md)
- Source code implementation in [`internal/embeddingmodels/gemini/gemini.go`](internal/embeddingmodels/gemini/gemini.go)
- Embedding model initialization and embedding calls in `Config.Initialize()` and `EmbedParameters()` methods
- Usage of `valueFromParam` explained for hidden parameter duplication in embedding ingestion workflows

---

This technical page details the internal mechanics of embedding models, specifically Google's Gemini embedding integration and how MCP Toolbox applies semantic embedding to tool parameters transparently for vector ingestion and semantic search.

Sources:  
- [docs/en/documentation/configuration/embedding-models/_index.md:10-107]()  
- [internal/embeddingmodels/gemini/gemini.go:15-183]()  
- [internal/embeddingmodels/gemini/gemini_test.go:29-171]()  
- [docs/en/documentation/configuration/embedding-models/gemini.md:10-96]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/integration.cloudbuild.yaml](.ci/integration.cloudbuild.yaml)
- [.ci/test_with_coverage.sh](.ci/test_with_coverage.sh)
- [.golangci.yaml](.golangci.yaml)
- [cmd/internal/config.go](cmd/internal/config.go)
- [cmd/internal/flags.go](cmd/internal/flags.go)
- [cmd/internal/invoke/command.go](cmd/internal/invoke/command.go)
- [cmd/internal/invoke/command_test.go](cmd/internal/invoke/command_test.go)
- [cmd/internal/migrate/command.go](cmd/internal/migrate/command.go)
- [cmd/internal/migrate/command_test.go](cmd/internal/migrate/command_test.go)
- [cmd/internal/options.go](cmd/internal/options.go)
- [cmd/internal/options_test.go](cmd/internal/options_test.go)
- [cmd/internal/skills/command.go](cmd/internal/skills/command.go)
- [cmd/internal/skills/command_test.go](cmd/internal/skills/command_test.go)
- [cmd/internal/skills/generator.go](cmd/internal/skills/generator.go)
- [cmd/internal/skills/generator_test.go](cmd/internal/skills/generator_test.go)
- [cmd/root.go](cmd/root.go)
- [cmd/root_test.go](cmd/root_test.go)
- [docs/en/documentation/configuration/prebuilt-configs/_index.md](docs/en/documentation/configuration/prebuilt-configs/_index.md)
- [docs/en/documentation/configuration/skills/_index.md](docs/en/documentation/configuration/skills/_index.md)
- [docs/en/integrations/bigtable/prebuilt-configs/_index.md](docs/en/integrations/bigtable/prebuilt-configs/_index.md)
- [docs/en/integrations/bigtable/prebuilt-configs/bigtable.md](docs/en/integrations/bigtable/prebuilt-configs/bigtable.md)
- [docs/en/reference/cli.md](docs/en/reference/cli.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/prebuiltconfigs/prebuiltconfigs_test.go](internal/prebuiltconfigs/prebuiltconfigs_test.go)
- [internal/prebuiltconfigs/tools/bigtable.yaml](internal/prebuiltconfigs/tools/bigtable.yaml)
- [internal/server/config.go](internal/server/config.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/telemetry/telemetry.go](internal/telemetry/telemetry.go)
- [internal/testutils/mocks.go](internal/testutils/mocks.go)
- [internal/tools/toolsets_test.go](internal/tools/toolsets_test.go)
- [tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go](tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go)

</details>



The `mcp-toolbox` binary serves as the primary command-line interface for interacting with the MCP Toolbox for Databases. This CLI provides comprehensive control and management capabilities through subcommands that enable running the server, invoking tools directly, generating AI agent-compatible skills, and migrating legacy configurations.

## Command Overview

The CLI leverages the `cobra` library framework to implement the root command named `toolbox`, which manages global flags and directs specific tasks to subcommands instantiated in the codebase [cmd/root.go:47-134]().

### Key Subcommands

| Subcommand        | Purpose                                                  |
|-------------------|----------------------------------------------------------|
| `serve`           | Start the MCP server supporting both Stdio and SSE transports. Initializes configured data sources, tools, and server resources. |
| `invoke`          | Directly execute a tool from the command line, useful for testing and scripting. |
| `skills-generate` | Generate portable skill packages (including `SKILL.md` and Node.js scripts) for AI agent integration. |
| `migrate`         | Convert legacy nested YAML configuration files into the v1.0.0 flat format for compatibility with modern MCP Toolbox versions. |

The subcommands are registered on the root CLI command during initialization and share common tooling options [cmd/root.go:97-134]().

## Global and Server Flags

These flags are defined globally and govern configuration, server lifecycle behavior, network settings, and observability options for the MCP Toolbox instance when serving or otherwise interacting with tools.

### Configuration and Reloading

- `--config`: Specifies a single YAML file path containing the tool configuration [docs/en/reference/cli.md:31-31]().
- `--configs`: Specifies multiple YAML files to merge as tool configurations [docs/en/reference/cli.md:32-32]().
- `--config-folder`: Directory path with YAML tool configuration files; all `.yaml` and `.yml` files are merged [docs/en/reference/cli.md:33-33]().
- `--prebuilt`: Load prebuilt database and tool configurations optimized for common sources like `postgres`, `bigquery`, and `alloydb-postgres` [internal/prebuiltconfigs/prebuiltconfigs_test.go:24-66]().
- `--disable-reload`: Disable dynamic auto-reloading of updated config files at runtime [cmd/root.go:121-121]().
- `--poll-interval`: Interval in seconds to poll config files for changes if auto-reload is enabled [cmd/root.go:123-123]().
- `--ignore-unknown-tools`: Skip and warn on unknown or unsupported tool types instead of failing at startup [cmd/root.go:122-122]().

### Network and Transport Configuration

- `--address` (`-a`): The network interface address for the server to bind (default `127.0.0.1`) [internal/server/config.go:44-44]().
- `--port` (`-p`): The port number the server listens on (default `5000`) [internal/server/config.go:46-46]().
- `--stdio`: Enables the MCP Server to use the Stdio transport protocol instead of HTTP [internal/server/config.go:81-81]().
- `--allowed-origins`: List of origins allowed for Cross-Origin Resource Sharing (CORS) [internal/server/config.go:97-97]().
- `--allowed-hosts`: List of hosts allowed to access the server (prevents DNS rebinding attacks) [internal/server/config.go:99-99]().
- `--tls-cert` / `--tls-key`: PEM encoded TLS certificate and private key files for HTTPS support [internal/server/config.go:48-50]().

### Observability, API, and Runtime

- `--log-level`: Logging verbosity threshold (`debug`, `info`, `warn`, `error`) [internal/server/config.go:134-153]().
- `--logging-format`: Logging format, either `standard` or `json` [internal/server/config.go:108-137]().
- `--ui`: Enables the embedded web UI served at `/ui` endpoint [internal/server/config.go:89-89]().
- `--enable-api`: Activate the legacy `/api` REST endpoint [internal/server/config.go:91-91]().
- `--telemetry-gcp`: Enable exporting traces and metrics to Google Cloud Monitoring [internal/server/config.go:75-76]().
- `--telemetry-otlp`: Export telemetry via OpenTelemetry Protocol to specified endpoint [internal/server/config.go:77-77]().
- `--sql-commenter`: Prepend SQLCommenter-formatted comments to executed SQL statements for observability [internal/server/config.go:83-83]().

Sources: [cmd/root.go:116-125](), [internal/server/config.go:40-115](), [docs/en/reference/cli.md:11-40]()

## Subcommand Overview

### serve

The `serve` subcommand launches the MCP server to listen for tool invocation requests. It initializes all configured data sources, authentication services, embedding models, tools, prompts, resources, and groups. The server supports SSE over HTTP as well as Stdio transport modes.

This command handles dynamic reloading of configuration files unless disabled, and manages telemetry and logging as per configured flags [cmd/internal/serve/command.go:20-58]().

### invoke

The `invoke` subcommand enables direct invocation of a specified tool from the CLI with parameters. This is primarily intended for testing and scripting purposes in a CLI context, without requiring an MCP client to send requests.

A typical usage pattern:
```
toolbox invoke <tool-name> [parameters...]
```
This executes the given tool with specified parameters and outputs the result, facilitating quick local validation or automation workflows [cmd/internal/invoke/command.go:10-46]().

### skills-generate

This command generates agent-ready skills from the toolbox configuration. It produces a `SKILL.md` manifest file summarizing the skill and a directory of Node.js scripts to invoke the tooling for AI agents.

Skill generation can target a specific toolset or group, or encompass all tools if not filtered. The generated skill structure is compatible with the agentskills.io format and supports several customization flags such as license headers and invocation mode (e.g., `npx` or binary) [cmd/internal/skills/command.go:40-80]().

For detailed usage and implementation, see [Agent Skills Generation](#7.1) child page.

### migrate

The `migrate` subcommand automates the process of upgrading legacy nested YAML configurations into the current flat v1.0.0 format. It validates the new configuration and supports dry-run mode for safety. This facilitates seamless upgrades of existing toolbox deployments [cmd/internal/migrate/command.go:30-60]().

For detailed instructions and design, see [Configuration Migration (migrate command)](#7.2) child page.

## CLI to Server Configuration Flow

The diagram below illustrates how the CLI input binds to server runtime entities, focusing on configuration parsing and initialization.

```mermaid
graph TD
    CLI["Command Line: toolbox <subcommand> [flags]"]
    PersistFlags["Global Flags Parsing\n(e.g. --config, --port)"]
    ToolboxOpts["internal.ToolboxOptions struct"]
    ServerCfg["server.ServerConfig"]
    Initialize["server.InitializeConfigs(ctx, cfg)"]
    Sources["sources.Source map"]
    Auths["auth.AuthService map"]
    Embeddings["embeddingmodels.EmbeddingModel map"]
    Tools["tools.Tool map"]
    Prompts["prompts.Prompt map"]
    Resources["resources.Resource map"]
    Groups["group.Group map"]

    CLI --> PersistFlags
    PersistFlags --> ToolboxOpts
    ToolboxOpts --> ServerCfg
    ServerCfg --> Initialize
    Initialize --> Sources
    Initialize --> Auths
    Initialize --> Embeddings
    Initialize --> Tools
    Initialize --> Prompts
    Initialize --> Resources
    Initialize --> Groups
```

Sources: [cmd/root.go:97-134](), [internal/server/server.go:75-193]()

## Skills-Generate Logical Flow

This diagram maps the natural user intent of generating skills for AI agents to the internal code modules handling skills generation and file output.

```mermaid
graph TD
  NL["Natural Language Input: 'Generate skills for my BigQuery toolset'"]

  SCmd["cmd/internal/skills/NewCommand()"]
  Run["cmd/internal/skills/command.go: run()"]
  Collect["collectContents() - Collect tools and descriptions"]
  Gen["cmd/internal/skills/generateSkillMarkdown()"]
  MDFile["Output: SKILL.md"]
  NodeJS["Node.js scripts (*.js)"]
  EnvMapping["Environment Variable Mapping"]
  ExecScripts["SpawnNodeProcess with child_process"]

  NL --> SCmd
  SCmd --> Run
  Run --> Collect
  Run --> Gen
  Gen --> MDFile
  Gen --> NodeJS
  NodeJS --> EnvMapping
  NodeJS --> ExecScripts
```

Sources: [cmd/internal/skills/command.go:56-80](), [cmd/internal/skills/generator.go:60-270]()

## Child Pages

- [Agent Skills Generation](#7.1) — Comprehensive detail on the `skills-generate` subcommand, including SKILL.md templates, Node.js script generation per tool, environment variable mappings, and integration with agentskills.io. Also covers maintainer skills for triaging and review automation.

- [Configuration Migration (migrate command)](#7.2) — Detailed description and examples of the `migrate` subcommand for upgrading legacy nested YAML tool configurations to the v1.0.0 flat format, including validation and dry-run options.

---

For a deep dive into the usage, flags, and behavior of each subcommand, please refer to their respective child pages listed above.

Sources:  
[cmd/root.go:47-134](), [cmd/internal/serve/command.go:10-75](), [cmd/internal/invoke/command.go:10-45](), [cmd/internal/skills/command.go:40-80](), [cmd/internal/migrate/command.go:25-60](), [internal/server/config.go:35-113](), [docs/en/reference/cli.md:10-41]()

---

# Page: Agent Skills Generation

# Agent Skills Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/internal/invoke/command.go](cmd/internal/invoke/command.go)
- [cmd/internal/invoke/command_test.go](cmd/internal/invoke/command_test.go)
- [cmd/internal/options.go](cmd/internal/options.go)
- [cmd/internal/options_test.go](cmd/internal/options_test.go)
- [cmd/internal/skills/command.go](cmd/internal/skills/command.go)
- [cmd/internal/skills/command_test.go](cmd/internal/skills/command_test.go)
- [cmd/internal/skills/generator.go](cmd/internal/skills/generator.go)
- [cmd/internal/skills/generator_test.go](cmd/internal/skills/generator_test.go)
- [docs/en/documentation/configuration/prebuilt-configs/_index.md](docs/en/documentation/configuration/prebuilt-configs/_index.md)
- [docs/en/documentation/configuration/skills/_index.md](docs/en/documentation/configuration/skills/_index.md)
- [docs/en/reference/cli.md](docs/en/reference/cli.md)
- [internal/testutils/mocks.go](internal/testutils/mocks.go)
- [internal/tools/toolsets_test.go](internal/tools/toolsets_test.go)
- [skills/README.md](skills/README.md)
- [skills/maintainer/docsite-link-sweep/SKILL.md](skills/maintainer/docsite-link-sweep/SKILL.md)
- [skills/maintainer/docsite-link-sweep/references/DEVELOPER.md](skills/maintainer/docsite-link-sweep/references/DEVELOPER.md)
- [skills/maintainer/docsite-link-sweep/references/link-forms.md](skills/maintainer/docsite-link-sweep/references/link-forms.md)
- [skills/maintainer/reproduce-bug/SKILL.md](skills/maintainer/reproduce-bug/SKILL.md)
- [skills/maintainer/reproduce-bug/references/DEVELOPER.md](skills/maintainer/reproduce-bug/references/DEVELOPER.md)
- [skills/maintainer/reproduce-bug/references/discriminators.md](skills/maintainer/reproduce-bug/references/discriminators.md)
- [skills/maintainer/reproduce-bug/references/repro-env.md](skills/maintainer/reproduce-bug/references/repro-env.md)
- [skills/maintainer/review-prs/SKILL.md](skills/maintainer/review-prs/SKILL.md)
- [skills/maintainer/review-prs/references/CONTRIBUTING.md](skills/maintainer/review-prs/references/CONTRIBUTING.md)
- [skills/maintainer/review-prs/references/DEVELOPER.md](skills/maintainer/review-prs/references/DEVELOPER.md)
- [skills/maintainer/review-prs/references/maintainer-playbook.md](skills/maintainer/review-prs/references/maintainer-playbook.md)
- [skills/maintainer/stale-sweep/SKILL.md](skills/maintainer/stale-sweep/SKILL.md)
- [skills/maintainer/stale-sweep/references/maintainer-playbook.md](skills/maintainer/stale-sweep/references/maintainer-playbook.md)
- [skills/maintainer/triage-issues/SKILL.md](skills/maintainer/triage-issues/SKILL.md)
- [skills/maintainer/triage-issues/references/maintainer-playbook.md](skills/maintainer/triage-issues/references/maintainer-playbook.md)

</details>



The `skills-generate` subcommand enables exporting MCP Toolbox toolsets or groups into self-contained Agent Skill packages that are fully compatible with the [agentskills.io specification](https://agentskills.io/specification). These skill packages provide a standardized interface that bridges MCP Toolbox configurations with agentic frameworks such as Claude Code, Gemini CLI, Codex, and others.

## Overview

A **Skill** package consists of documentation and executable Node.js wrapper scripts that expose Toolbox tools to an LLM through a `SKILL.md` file. Each skill is a directory that contains:

```text
output-dir/
└── <skill-name>/
    ├── SKILL.md          # Skill metadata, documentation, and schema for the tools
    ├── scripts/          # Node.js scripts to execute each tool
    │   └── <tool-name>.js
    └── assets/           # Copies of the original toolbox YAML configurations
        └── tools.yaml
```

The generated Node.js scripts wrap invocations to the `toolbox invoke` CLI, abstracting platform differences and environment variable mappings. This lets agents directly run the tools with proper environment settings [cmd/internal/skills/command.go:146-167](), [docs/en/documentation/configuration/skills/_index.md:82-95]().

---

## The `skills-generate` Command

This command is implemented in `cmd/internal/skills/command.go`. It processes MCP Toolbox configurations offline (it does not connect to data sources), loading toolsets or groups and generating a skill directory for each requested skill.

### Important Flags

| Flag                | Description                                                                                              | Default     |
|---------------------|------------------------------------------------------------------------------------------------------|-------------|
| `--name`            | Skill name for generated directory and metadata. When producing multiple skills, acts as a prefix.    | Calculated  |
| `--description`     | Description text for `SKILL.md` frontmatter, used as fallback if group description is missing.         | Optional    |
| `--group`           | Convert one named group into a single skill, using group's description preferentially. Mutually exclusive with `--toolset`. | Optional    |
| `--toolset`         | Convert one named toolset into a skill. If omitted, generates one skill per custom toolset or a unified skill for all tools. | All / none  |
| `--output-dir`      | Output directory for generated skill folders.                                                         | `skills`    |
| `--license-header`  | Optional license text prepended to generated Node.js scripts.                                         | None        |
| `--additional-notes`| Optional additional notes added below Usage section in `SKILL.md`.                                   | None        |
| `--invocation-mode` | How the script invokes toolbox CLI: `"npx"` (default) or `"binary"`.                                | `npx`       |
| `--toolbox-version` | Version of `@toolbox-sdk/server` used for `npx` invocation. Defaults to current toolbox version.     | Current     |

The command flags are mutually exclusive for `--group` and `--toolset` to avoid ambiguity [cmd/internal/skills/command.go:56-79](), [docs/en/documentation/configuration/skills/_index.md:35-45](), [docs/en/reference/cli.md:67-77]().

---

## SKILL.md Generation

The skill package uses a `SKILL.md` file containing a YAML frontmatter for metadata and detailed documentation for each tool. This file serves as the *discovery interface* for agents reading the skill.

### Contents Overview

- **YAML Frontmatter**:
  - `name`: skill name
  - `description`: skill description
- **Usage Section**:
  - Instructions for invoking scripts in Bash and PowerShell environments using Node.js.
- **Scripts Section**:
  - One entry per tool with:
    - Tool name and description
    - Parameter schema rendered as a Markdown table listing name, type, description, required status, and default values.

### Parameter Formatting

Tool parameters are formatted using `formatParameters` which generates a Markdown table excluding environment variables that map to the same default value to avoid redundancy. Parameter defaults influenced by environment variables are accounted for [cmd/internal/skills/generator.go:74-118](), [cmd/internal/skills/generator_test.go:59-174]().

---

## Node.js Script Generation

Each tool in the skill receives a dedicated Node.js script in the `scripts` folder that wraps launching `toolbox invoke <tool>`.

### Script Functionality

- **Environment Preparation**:  
  Detects execution environment flags:
  - `process.env.GEMINI_CLI` for Gemini CLI
  - `process.env.CLAUDECODE` for Claude Code
  - `process.env.CODEX_CI` for Codex CI  
  Sets `User-Agent` metadata accordingly to trace usage.

- **Env Var Mapping**:  
  For Claude Code, environment variables prefixed with `CLAUDE_PLUGIN_OPTION_` are mapped to toolbox parameters. For Gemini CLI, environment variables from a `.env` file adjacent to the skill directory are merged.

- **Omission of Empty Optional Vars**:  
  Optional environment variables passed but empty (commonly injected by IDEs) are deleted in the script before toolbox invocation to ensure toolbox falls back on config defaults.

- **Invocation Method**:  
  Supports two modes:
  - **`npx` mode**: Runs `npx --yes @toolbox-sdk/server@<version> invoke <tool> ...`
  - **`binary` mode**: Searches for the `toolbox` CLI binary using system commands (`which` on unix or `where` on Windows) and spawns it directly.

### Example Script Data Flow

```mermaid
graph TD
  subgraph "Natural Language Space"
    LLM["LLM / Agent Client"]
    LLM -->|Reads skill info| SKILL[SKILL.md]
    LLM -->|Runs tool| SCRIPT["scripts/<tool>.js"]
  end

  subgraph "Code Entity Space"
    SCRIPT --> ENV_PREP["prepareEnvironment()"]
    ENV_PREP --> ENV_MERGE["Merge environment vars, .env files"]
    SCRIPT --> SPAWN["spawn() - execute toolbox invoke <tool>"]
    SPAWN --> CLI[toolbox CLI]
    CLI --> CFG["tools.yaml (from assets/)"]
    CLI --> TOOL["tool.Invoke()"]
    TOOL --> DB["Database / Source"]
  end

  ENV_PREP -->|User-Agent metadata| SPAWN
```

Sources: [cmd/internal/skills/generator.go:120-313](), [cmd/internal/skills/command.go:176-199]()

---

## Environment Variable Handling

The generated scripts include a list of optional environment variables (`OPTIONAL_VARS_TO_OMIT_IF_EMPTY`) which, if present but empty, are deleted from the environment before invoking the toolbox. This prevents environment-injected empty strings from overriding parameter defaults in the config YAML.

This detail improves robustness when running in plugin or IDE environments that might inject empty parameters [cmd/internal/skills/generator.go:130-185](), [cmd/internal/skills/generator_test.go:120-146]().

---

## Full Generation Workflow

The main `run` function for the `skills-generate` command performs these steps conceptually:

```mermaid
sequenceDiagram
  participant CLI as skills.run
  participant Parser as internal.ConfigParser
  participant Collector as skillsCmd.collectContents
  participant Generator as skills/generator.go

  CLI ->> Parser: LoadConfig(AllowMissingEnvVars=true)
  Parser -->> CLI: Load tools, toolsets, groups
  CLI ->> Collector: collect contents by skill (tools + desc)
  Collector -->> CLI: map [skillName]skillContent
  loop for each skillName
    CLI ->> CLI: create skill directory and subdirs
    CLI ->> Generator: generateSkillMarkdown(skillName, tools)
    Generator -->> CLI: SKILL.md content
    loop for each tool in skill
      CLI ->> Generator: generateScriptContent(toolName)
      Generator -->> CLI: Node.js script content
    end
    CLI ->> CLI: copy config YAMLs into assets/
  end
```

The generation supports:

- Multiple skills (if multiple toolsets/groups or all tools)
- Single skill generation from a named group, inheriting group descriptions
- Copying related config files into the `assets` folder to ensure runtime invocations can locate configurations

Sources: [cmd/internal/skills/command.go:82-210](), [cmd/internal/skills/generator.go:74-118]()

---

## Maintainer Skills

In addition to generating skills from Toolbox toolsets and groups, the `skills/` directory in the repo maintains pre-generated skills for common repository maintenance tasks. These reside under `skills/maintainer/` and include:

- **triage-issues**: Guides for triaging GitHub issues with label proposals and completeness checks [skills/maintainer/triage-issues/SKILL.md]()
- **review-prs**: Instructions for reviewing pull requests for correctness, conventions, and security [skills/maintainer/review-prs/SKILL.md]()
- **stale-sweep**, **docsite-link-sweep**, **reproduce-bug**: Other maintainer automation-related skills

These skills are designed for use with the open-source `npx skills` CLI and agents that understand the Agent Skills spec. They help maintainers rapidly triage, review, and manage issues and PRs [skills/README.md:1-33]().

---

# Summary Diagram: From MCP Toolbox to Agent Skills

```mermaid
graph LR
  subgraph "MCP Toolbox Config Space"
    toolsYaml["tools.yaml"]
    groupsYaml["groups.yaml"]
    toolsetsYaml["toolsets.yaml"]
  end

  subgraph "Skills Generation (skills-generate)"
    CLI_Command["skills-generate command"]
    Parser["internal.ConfigParser"]
    Collection["collectContents (skillContent: tools + desc)"]
    Gen["generateSkillMarkdown + generateScriptContent"]
  end

  subgraph "Agent Skill Package"
    SKILL_MD["SKILL.md (metadata + docs)"]
    Scripts["scripts/*.js (node wrapper scripts)"]
    Assets["assets/*.yaml (copied configs)"]
  end

  subgraph "Agent Client Space"
    Agent["Agent or LLM Client"]
    GemCLI["Gemini CLI / Claude Code / Codex"]
    SkillsCLI["skills CLI (npx skills install / update)"]
  end

  toolsYaml & groupsYaml & toolsetsYaml --> Parser
  Parser --> Collection
  Collection --> Gen
  Gen --> SKILL_MD & Scripts & Assets
  Agent -->|Reads| SKILL_MD
  Agent -->|Executes| Scripts
  Scripts -->|Invoke| Assets
  Scripts -->|Invoke| CLI_Command
  GemCLI --> SkillsCLI
```

---

# References and Files of Interest

- `cmd/internal/skills/command.go` — main skills-generate command, skill directory creation, config copying, script generation [1-191]()
- `cmd/internal/skills/generator.go` — templates for `SKILL.md` and Node.js script generation [27-118]()
- `skills/maintainer/triage-issues/SKILL.md` — example maintainer skill for triaging issues
- `skills/maintainer/review-prs/SKILL.md` — example maintainer skill for reviewing PRs
- `skills/README.md` — overview and usage of skills for maintainers

---

# Summary

The MCP Toolbox `skills-generate` subcommand converts configured tools into structured skill packages compliant with agentskills.io, facilitating seamless integration with AI agent frameworks. It generates:

- A `SKILL.md` file documenting tools and parameters for LLM understanding
- Portable Node.js scripts wrapping `toolbox invoke` calls with environment adaptations
- Asset directories containing YAML configs for offline and scripted execution

Additionally, the repo contains several specialized maintainer skills to automate common project workflows, which are installable via the standard `skills` CLI tool.

---

Sources:  
[cmd/internal/skills/command.go:1-191](), [cmd/internal/skills/generator.go:1-313](), [cmd/internal/skills/generator_test.go:59-174](), [docs/en/documentation/configuration/skills/_index.md:1-139](), [skills/README.md:1-82](), [skills/maintainer/triage-issues/SKILL.md:1-130](), [skills/maintainer/review-prs/SKILL.md:1-126]()

---

# Page: Configuration Migration (migrate command)

# Configuration Migration (migrate command)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UPGRADING.md](UPGRADING.md)
- [cmd/internal/config.go](cmd/internal/config.go)
- [cmd/internal/migrate/command.go](cmd/internal/migrate/command.go)
- [cmd/internal/migrate/command_test.go](cmd/internal/migrate/command_test.go)
- [internal/server/static/css/style.css](internal/server/static/css/style.css)
- [internal/server/static/index.html](internal/server/static/index.html)
- [internal/server/static/js/auth.js](internal/server/static/js/auth.js)
- [internal/server/static/js/loadTools.js](internal/server/static/js/loadTools.js)
- [internal/server/static/js/mainContent.js](internal/server/static/js/mainContent.js)
- [internal/server/static/js/navbar.js](internal/server/static/js/navbar.js)
- [internal/server/static/js/resize.js](internal/server/static/js/resize.js)
- [internal/server/static/js/runTool.js](internal/server/static/js/runTool.js)
- [internal/server/static/js/sanitize.js](internal/server/static/js/sanitize.js)
- [internal/server/static/js/toolDisplay.js](internal/server/static/js/toolDisplay.js)
- [internal/server/static/tools.html](internal/server/static/tools.html)
- [internal/server/static/toolsets.html](internal/server/static/toolsets.html)

</details>



The `migrate` subcommand facilitates upgrading legacy nested YAML configuration files to the new, standardized v1.0.0 flat-format configuration schema. It automates the conversion from the deprecated nested resource maps to a stream of top-level YAML documents, each describing a single resource with an explicit `kind` field. This page details the technical implementation, data flow through key functions, validation rules applied during migration, and guidance drawn from the `UPGRADING.md` documentation.

---

## Purpose and Scope

In MCP Toolbox v1.0.0, the configuration format was modernized to a flat YAML style, abandoning deeply nested maps under plural top-level keys (e.g., `sources:`, `tools:`) in favor of single-document entries with explicit `kind` and `name` fields [cmd/internal/config.go:39-48](). The `migrate` command converts legacy configurations to this flat format.

The scope of migration includes:

- Flattening nested mappings for all primitive types (`sources`, `tools`, `prompts`, `authServices`, etc.) into multiple YAML documents, each marked with singular `kind` (e.g., `kind: tool`).
- Mapping the legacy `kind` field inside nested objects to the new `type` field.
- Renaming deprecated fields (e.g., `authServices` → `authService`, `embeddingModels` plural → singular).
- Converting legacy `toolsets` to the newer `group` kind with documented limitations.
- Supporting dry-run mode to preview output without writing files.
- Validating strict tool naming rules per the MCP SEP986 guideline.
- Backing up original config files safely prior to overwriting.

This command is an essential step in upgrading existing user configurations to fully align with the v1.0.0 stable APIs.

Sources: [cmd/internal/config.go:39-86](), [cmd/internal/migrate/command.go:28-133](), [UPGRADING.md:1-121]()

---

## Implementation Details

### High-Level Data Flow

The migration is implemented primarily in the `ConvertConfig` function within `cmd/internal/config.go`. This function reads raw YAML bytes, decodes the documents, identifies legacy nested structures, and rewrites them as multi-document YAML with flat individual entries.

The flow proceeds as follows:

- Decode input YAML stream into generic `yaml.Node` structures.
- Detect legacy plural top-level map keys such as `sources`, `tools`, `authServices`.
- For each nested map entry under these keys, transform it into a flat YAML document:
  - The new document has `kind` set to the singular resource kind (e.g., `source`).
  - The `name` is derived from the map key.
  - The legacy `kind` field nested inside the object becomes the `type` field in the flat doc.
  - All other fields are preserved at the top level.
- For `toolsets`, convert legacy toolset objects or lists to `group` kind documents accordingly, dropping unsupported fields with warnings.
- Encode the resulting slice of YAML documents back to bytes with proper YAML document separation `---`.
- Preserve top-level comments before the first document but drop inline/nested comments as part of migration.

### Diagram: Conversion Data Flow from Legacy to Flat Format

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["Legacy nested config YAML"]
        B["Migrated flat config YAML v1.0.0"]
    end

    subgraph CodeEntitySpace
        A --> C["ConvertConfig(raw []byte) []byte"]
        C --> D["yaml.NewDecoder"]
        D --> E["parse YAML nodes"]
        E --> F["identify nested plural keys"]
        F --> G["transform nested map entries"]
        G --> H["create flat yaml.MapSlice docs"]
        H --> I["yaml.NewEncoder writes flat docs"]
        I --> B
    end
```

Sources: [cmd/internal/config.go:172-233](), [cmd/internal/config.go:196-237]()

---

### Key Functions and Their Responsibilities

| Function / Method           | Responsibility |
|----------------------------|----------------|
| `ConvertConfig`             | Entry point for migration: reads raw bytes, decodes YAML, detects legacy top-level keys, triggers `transformDocs` for flattening, re-encodes and returns updated YAML bytes [cmd/internal/config.go:196-237]() |
| `transformDocs`             | Core logic transforming nested maps (e.g., `tools:` with map entries) into slices of `yaml.MapSlice` documents with singular `kind`, new `name` and `type` fields [cmd/internal/config.go:237-257]() |
| `processValue`              | Recursive helper to appropriately handle nested structures in value fields, especially to preserve arrays of tool names in toolsets [cmd/internal/config.go:258-269]() |
| `hasKindField`              | Checks if a document already uses the flat format (has a top-level `kind` field) to skip double migration [cmd/internal/config.go:226-233]() |
| `NewCommand` (migrateCmd)  | Constructs the cobra CLI command `migrate`, wires flags (`--dry-run`), and defines execution logic in `runMigrate` [cmd/internal/migrate/command.go:34-46]() |
| `runMigrate`                | Orchestrates reading config files, applying `ConvertConfig`, backs up originals, writes converted output, or prints to stdout in dry-run mode [cmd/internal/migrate/command.go:48-133]() |

This modular design cleanly separates YAML decoding/encoding from the business logic migration rules.

Sources: [cmd/internal/migrate/command.go:28-133](), [cmd/internal/config.go:172-269]()

---

## Validation Rules

### Tool Naming Validation

Migrated configuration enforces strict tool name validation according to MCP SEP986 guidelines as described in `UPGRADING.md`. Only valid characters are allowed:

- Letters (a-z, A-Z)
- Digits (0-9)
- Hyphens (-)
- Underscores (_)
- Periods (.)

During migration, keys are preserved as the new `name` field, but users must verify compliance after migration to avoid breakage at runtime [UPGRADING.md:38-41]().

### Field Normalization

- Plural resource keys mapped to singular `kind` fields (`sources` → `kind: source`).
- Legacy `kind` nested field remapped to `type` in flat entries.
- `toolsets` replaced by `groups`.
- Deprecated top-level keys like `authSources` removed in favor of `authService`.
- New format prominently uses `kind` and `type` fields distinctly.

These transformations are performed automatically during migration, reducing user manual effort [cmd/internal/config.go:196-237]().

Sources: [UPGRADING.md:38-50](), [cmd/internal/config.go:237-269]()

---

## `UPGRADING.md` Guidance

The `UPGRADING.md` document provides essential instructions and context for users migrating configurations to v1.0.0:

- Explains the breaking changes mandated in version 1.0.0, including repository rename, endpoint deprecation, and stricter validation [UPGRADING.md:1-40]().
- Emphasizes the introduction of the flat configuration format and how all new features will only target this layout [UPGRADING.md:66-78]().
- Details the usage of the `migrate` CLI command to automate this conversion on one or multiple config files [UPGRADING.md:94-101]().
- Lists deprecated CLI flags and renamings required for new config files [UPGRADING.md:103-109]().
- Encourages running `./toolbox migrate --config <path>` to safely upgrade legacy files with backup creation [cmd/internal/migrate/command.go:48-133]().
- States that the legacy nested format remains sometimes usable but is deprecated; new workflows require flat schema [UPGRADING.md:66-94]().

This guide is crucial pre-migration reading.

Sources: [UPGRADING.md:3-121](), [cmd/internal/migrate/command.go:48-133]()

---

## Usage

### CLI Flags

The `migrate` command supports specifying input configuration sources with flexible flags:

| Flag            | Description                                                                                        |
|-----------------|------------------------------------------------------------------------------------------------|
| `--tools-file`  | Single configuration file path (deprecated, replaced by `--config`).                           |
| `--config`      | Single YAML file containing configuration to migrate (recommended).                            |
| `--configs`     | Comma-separated list of config file paths to migrate independently.                            |
| `--config-folder` | Path to a directory containing multiple YAML configuration files to be migrated.              |
| `--dry-run`     | Preview the converted YAML on stdout without overwriting any files.                            |

### Dry-run

Set `--dry-run` to inspect the migrated output without modifying any files. This allows validation before committing.

Example:

```bash
./toolbox migrate --config tools.yaml --dry-run
```

### Safe Backup and Overwrite

By default (no `--dry-run`), files are renamed with a `.bak` extension before writing converted output. This safeguards original configs and supports rollback in case of migration issues [cmd/internal/migrate/command.go:99-127](). Errors during migration or writing restore the original file automatically.

---

## Workflow Integration

During runtime, the server and CLI implicitly apply the migration logic:

- When loading config files via `ParseConfig`, environment variable substitution and embedded migration are done in-memory [cmd/internal/config.go:172-192]().
- The CLI `invoke` subcommand triggers load and thus verifies the migrated config automatically [cmd/internal/invoke/command.go:60-65]() (not shown).
- This seamless integration allows users to migrate progressively with minimal manual intervention but encourages explicit migration for better auditability.

---

## Diagram: Relation of Migrate Command to Configuration Parser

```mermaid
graph LR
    subgraph "Natural Language Space"
        CLI["CLI: ./toolbox migrate"]
        UserFiles["Legacy nested YAML config files"]
        NewFiles["Migrated flat YAML config files"]
    end

    subgraph "Code Entity Space"
        MCmd["migrate.NewCommand() -> migrateCmd"]
        RunM["migrate.runMigrate()"]
        ConvCfg["internal.ConvertConfig()"]
        ParseCfg["internal.ConfigParser.ParseConfig()"]

        CLI --> MCmd
        MCmd --> RunM
        RunM --> UserFiles
        RunM --> ConvCfg
        ConvCfg --> NewFiles

        UserFiles --> ParseCfg
        ParseCfg --> ConvCfg
    end
```

This diagram shows both the standalone CLI migration process and the implicit migration during config loading.

Sources: [cmd/internal/migrate/command.go:34-133](), [cmd/internal/config.go:172-192]()

---

# Summary

The `migrate` command is a vital tool to upgrade legacy MCP Toolbox configuration YAML files to the new v1.0.0 flat format. It automates nested map flattening, faithfully maps legacy fields to current schema, enforces naming and validation rules, and safely backs up data during conversion. Users should run this command as part of major version upgrades and consult `UPGRADING.md` for important breaking changes and recommendations.

---

# References and Sources

- `cmd/internal/config.go` lines 15-269 (Config struct, `ConvertConfig`, `transformDocs`, `processValue`, `ConfigParser.ParseConfig`)
- `cmd/internal/migrate/command.go` lines 15-133 (`migrateCmd`, `NewCommand`, `runMigrate`)
- `UPGRADING.md` lines 1-124
- CLI integration notes from `cmd/internal/invoke/command.go`, not shown here but referenced.

This page is a leaf page with no child pages. For related workflow details, see CLI Reference and Configuration Reference pages.

---

# Page: Client SDKs & Integrations

# Client SDKs & Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/documentation/configuration/tools/_index.md](docs/en/documentation/configuration/tools/_index.md)
- [docs/en/documentation/configuration/tools/url_parameter_binding.md](docs/en/documentation/configuration/tools/url_parameter_binding.md)
- [docs/en/documentation/connect-to/ides/looker_mcp.md](docs/en/documentation/connect-to/ides/looker_mcp.md)
- [docs/en/documentation/connect-to/ides/mssql_mcp.md](docs/en/documentation/connect-to/ides/mssql_mcp.md)
- [docs/en/documentation/connect-to/ides/mysql_mcp.md](docs/en/documentation/connect-to/ides/mysql_mcp.md)
- [docs/en/documentation/connect-to/ides/neo4j_mcp.md](docs/en/documentation/connect-to/ides/neo4j_mcp.md)
- [docs/en/documentation/connect-to/ides/oracle_mcp.md](docs/en/documentation/connect-to/ides/oracle_mcp.md)
- [docs/en/documentation/connect-to/ides/postgres_mcp.md](docs/en/documentation/connect-to/ides/postgres_mcp.md)
- [docs/en/documentation/connect-to/ides/sqlite_mcp.md](docs/en/documentation/connect-to/ides/sqlite_mcp.md)
- [docs/en/documentation/connect-to/mcp-client/_index.md](docs/en/documentation/connect-to/mcp-client/_index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/_index.md](docs/en/documentation/connect-to/toolbox-sdks/_index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/go-sdk/_index.md](docs/en/documentation/connect-to/toolbox-sdks/go-sdk/_index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/go-sdk/tbgenkit/_index.md](docs/en/documentation/connect-to/toolbox-sdks/go-sdk/tbgenkit/_index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/javascript-sdk/_index.md](docs/en/documentation/connect-to/toolbox-sdks/javascript-sdk/_index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/_index.md](docs/en/documentation/connect-to/toolbox-sdks/python-sdk/_index.md)
- [docs/en/documentation/getting-started/mcp_quickstart/_index.md](docs/en/documentation/getting-started/mcp_quickstart/_index.md)
- [docs/en/documentation/getting-started/quickstart/shared/configure_toolbox.md](docs/en/documentation/getting-started/quickstart/shared/configure_toolbox.md)
- [docs/en/documentation/introduction/_index.md](docs/en/documentation/introduction/_index.md)
- [docs/en/reference/sdk-api-reference.md](docs/en/reference/sdk-api-reference.md)

</details>



The MCP Toolbox for Databases provides a multi-language SDK ecosystem and extensive IDE integrations to bridge the gap between AI orchestration frameworks and your database resources. While the Toolbox server runs independently as an MCP (Model Context Protocol) server, these SDKs empower developers to embed native database tool access within their custom AI workflows with minimal overhead and boilerplate [docs/en/documentation/connect-to/toolbox-sdks/_index.md:9-12]().

---

## SDK Ecosystem Overview

Toolbox offers native SDKs for Python, JavaScript/TypeScript, and Go, each designed to interface seamlessly with the server’s toolsets and to support modern AI orchestration frameworks. These client SDKs abstract the complexities of communicating over the MCP or REST protocols, provide idiomatic idioms for invoking tools, and integrate with popular AI frameworks, ensuring a smooth developer experience [docs/en/documentation/connect-to/toolbox-sdks/_index.md:13-17]().

| Language    | Core SDK Package       | Framework Integrations              | Reference                                |
|-------------|-----------------------|-----------------------------------|-----------------------------------------|
| **Python**  | `toolbox-core`        | LangChain, LlamaIndex, Google ADK | [py.mcp-toolbox.dev]()                  |
| **JavaScript** | `@toolbox-sdk/core`   | LangChain, Genkit, Google ADK, GenAI | [js.mcp-toolbox.dev]()                   |
| **Go**      | `core`                | Google ADK (tbadk), Genkit (tbgenkit) | [go.mcp-toolbox.dev]()                   |

---

### Integration Flow: Natural Language to Code

The following diagram illustrates how a natural language user request gets translated through the SDK layer into a specific database operation by the Toolbox server:

**Natural Language to Code Entity Mapping**

```mermaid
graph TD
    User["User ('Show me the latest orders')"] -- "Input" --> Agent["AI Agent (LangChain/ADK)"]
    
    subgraph "SDK Layer (e.g., toolbox-core)"
        Agent -- "calls" --> TClient["ToolboxClient / ToolboxToolset"]
        TClient -- "load_tool()" --> TEntity["Tool (Python/JS/Go Object)"]
    end

    subgraph "Toolbox Server"
        TEntity -- "Invoke(args)" --> Router["/api/tool/{name}/invoke"]
        Router -- "executes" --> SQL["SQL / NoSQL / HTTP Command"]
    end

    SQL -- "Result" --> DB[("Database Source")]
```

This end-to-end workflow demonstrates the bridging role the SDKs serve, from AI orchestration frameworks to actual data source interaction mediated by Toolbox tools.

---

## Python SDKs

The Python SDK ecosystem is centered on the `toolbox-core` package. It provides asynchronous clients (`ToolboxClient`) managing connection lifecycles and protocol negotiations with the MCP Toolbox server. Supplementary specialized packages like `toolbox-langchain` and `toolbox-llamaindex` enable direct integration with LangChain and LlamaIndex frameworks by wrapping Toolbox tools as native framework-compatible `BaseTool` instances [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/_index.md:31-57]().

**Key Points:**

- `toolbox-core`: Framework-agnostic client for general Python applications.
- `toolbox-langchain`: Adaptors that expose Toolbox tools as LangChain tools.
- `toolbox-llamaindex`: Integration package for LlamaIndex users.
- `toolbox-adk`: Designed for Google’s Agent Development Kit (ADK) ecosystem with support for auth propagation and header management.

For full details and usage, see [Python SDKs (toolbox-core, LangChain, LlamaIndex, ADK)](#8.1).

---

## JavaScript & Go SDKs

The JavaScript SDK (`@toolbox-sdk/core`) and Go SDK converge around cloud-native and web environments, facilitating rich integration with agent toolkits and frameworks like Genkit and Google ADK.

**Highlights:**

- **JavaScript SDK:**
  - Ships as an npm package with support for ES Modules and CommonJS.
  - Provides strong TypeScript typings and integration points for LangChain, Genkit, and GenAI workflows.
- **Go SDK:**
  - Multi-module design for core functionality (`core`) and integrations (`tbgenkit`).
  - Supports context-based invocations and configurable HTTP clients, fitting nicely in Go 1.20+ environments.

For more on these ecosystems, see [JavaScript/Go SDKs & IDE Integrations](#8.2).

---

### System Integration: Binary Distribution & IDE Clients

The MCP Toolbox server is often consumed in developer environments through binary wrapper packages and direct IDE/CLI integrations, facilitating ergonomic usage in coding sessions and workflows.

```mermaid
graph LR
    subgraph "Client Environment"
        IDE["IDE / CLI Client"] -- "spawns" --> Wrapper["npx @toolbox-sdk/server OR uvx toolbox-server"]
    end

    subgraph "Package Wrapper"
        Wrapper -- "downloads/runs" --> Binary["toolbox binary (OS-specific)"]
    end

    subgraph "Toolbox Server Process"
        Binary -- "--stdio" --> MCP["MCP Protocol Layer"]
        Binary -- "--config" --> YAML["tools.yaml"]
    end
```

**Key Components:**

- **Binary Distribution:**
  - `npm @toolbox-sdk/server` (JS) and `uvx toolbox-server` (various OS).
  - PyPI package `toolbox-server` for Python.
- **IDE/Client Integrations:**
  - **Claude Desktop & Claude Code:** Supports configuring MCP Toolbox servers for database querying.
  - **Gemini CLI:** Enables schema introspection and natural language access to database tools.
  - **MCP Inspector:** Provides MCP server debugging and tooling inspection.
  - Other IDEs like Visual Studio Code, Cline, Windsurf (Codium), and Cursor integrate via MCP configs.

This architecture simplifies setup while allowing seamless interaction with Toolbox-managed tools from within your favorite coding environments.

---

## Summary & Further Reading

The MCP Toolbox ecosystem offers comprehensive client SDKs for Python, JavaScript, and Go, designed for smooth integration with AI orchestration frameworks and development IDEs. By leveraging these SDKs and the binary distribution model, developers can rapidly build intelligent applications empowered by live database tooling.

- For extensive details on Python SDKs including `toolbox-core` and framework-specific integrations, see [Python SDKs (toolbox-core, LangChain, LlamaIndex, ADK)](#8.1).
- For insights into JavaScript and Go SDKs, the binary npm packages, and IDE integrations, see [JavaScript/Go SDKs & IDE Integrations](#8.2).

---

**Sources:**

- [docs/en/documentation/connect-to/toolbox-sdks/_index.md:9-22]()
- [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/_index.md:31-60]()
- [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/core/index.md:100-113]()
- [docs/en/documentation/connect-to/toolbox-sdks/javascript-sdk/_index.md:30-45]()
- [docs/en/documentation/connect-to/toolbox-sdks/javascript-sdk/core/index.md:13-20,63-72]()
- [docs/en/documentation/connect-to/toolbox-sdks/go-sdk/core/_index.md:26-30,46-62,83-85]()

---

# Page: Python SDKs (toolbox-core, LangChain, LlamaIndex, ADK)

# Python SDKs (toolbox-core, LangChain, LlamaIndex, ADK)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/documentation/configuration/pre-post-processing/python/adk/requirements.txt](docs/en/documentation/configuration/pre-post-processing/python/adk/requirements.txt)
- [docs/en/documentation/configuration/pre-post-processing/python/langchain/requirements.txt](docs/en/documentation/configuration/pre-post-processing/python/langchain/requirements.txt)
- [docs/en/documentation/connect-to/toolbox-sdks/go-sdk/core/_index.md](docs/en/documentation/connect-to/toolbox-sdks/go-sdk/core/_index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/go-sdk/tbadk/_index.md](docs/en/documentation/connect-to/toolbox-sdks/go-sdk/tbadk/_index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/javascript-sdk/adk/index.md](docs/en/documentation/connect-to/toolbox-sdks/javascript-sdk/adk/index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/javascript-sdk/core/index.md](docs/en/documentation/connect-to/toolbox-sdks/javascript-sdk/core/index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/adk/index.md](docs/en/documentation/connect-to/toolbox-sdks/python-sdk/adk/index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/core/index.md](docs/en/documentation/connect-to/toolbox-sdks/python-sdk/core/index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/langchain/index.md](docs/en/documentation/connect-to/toolbox-sdks/python-sdk/langchain/index.md)
- [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/llamaindex/index.md](docs/en/documentation/connect-to/toolbox-sdks/python-sdk/llamaindex/index.md)
- [docs/en/documentation/getting-started/quickstart/python/adk/requirements.txt](docs/en/documentation/getting-started/quickstart/python/adk/requirements.txt)
- [docs/en/documentation/getting-started/quickstart/python/core/quickstart.py](docs/en/documentation/getting-started/quickstart/python/core/quickstart.py)
- [docs/en/documentation/getting-started/quickstart/python/core/requirements.txt](docs/en/documentation/getting-started/quickstart/python/core/requirements.txt)
- [docs/en/documentation/getting-started/quickstart/python/langchain/quickstart.py](docs/en/documentation/getting-started/quickstart/python/langchain/quickstart.py)
- [docs/en/documentation/getting-started/quickstart/python/langchain/requirements.txt](docs/en/documentation/getting-started/quickstart/python/langchain/requirements.txt)
- [docs/en/documentation/getting-started/quickstart/python/llamaindex/quickstart.py](docs/en/documentation/getting-started/quickstart/python/llamaindex/quickstart.py)
- [docs/en/documentation/getting-started/quickstart/python/llamaindex/requirements.txt](docs/en/documentation/getting-started/quickstart/python/llamaindex/requirements.txt)
- [pypi/src/toolbox_server/__init__.py](pypi/src/toolbox_server/__init__.py)

</details>



The MCP Toolbox Python ecosystem provides a tiered integration strategy for developers to consume tools and toolsets in agentic workflows. This ecosystem spans from the low-level, framework-agnostic `toolbox-core` client for raw MCP communication, to higher-level integrations with popular orchestration frameworks such as LangChain and LlamaIndex. Additionally, it supports the Agent Development Kit (ADK) pattern, which standardizes pre- and post-processing of tool executions within ADK apps.

---

## Python SDK Architecture

The Python SDKs serve as the bridge between the Go-based MCP Toolbox server and Python-based AI applications. Data flows from the natural language input space through SDK abstractions—client, tools, toolsets—into the server, which executes the requested actions and returns structured results.

### Natural Language to Code Entity Mapping

This diagram depicts the flow of user intents expressed in natural language through the Python SDK layers to the underlying MCP Toolbox server code entities:

**LLM Intent to Python SDK and Server Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        LLM["LLM Prompt: 'Get weather for London'"]
    end

    subgraph "Python SDK Space"
        CoreClient["ToolboxClient (toolbox_core.ToolboxClient)"]
        LangChainTool["ToolboxTool (toolbox_langchain.BaseTool)"]
        ADKToolset["ToolboxToolset (toolbox_adk.ToolboxToolset)"]
    end

    subgraph "Code Entity Space (Toolbox Server)"
        ResourceMgr["ResourceManager (server/internal/resources)"]
        ToolImpl["Tool Implementation (e.g., get_weather)"]
        SourceConn["Source Connector (e.g., HTTP)"]
    end

    LLM -->|Invokes| LangChainTool
    LLM -->|Invokes| ADKToolset
    LangChainTool -->|Calls| CoreClient
    ADKToolset -->|Calls| CoreClient
    CoreClient -->|MCP JSON-RPC via SSE/HTTP| ResourceMgr
    ResourceMgr -->|Routes invocation| ToolImpl
    ToolImpl -->|Executes action| SourceConn
```

**Sources:**
- `ToolboxClient` usage and asynchronous execution [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/core/index.md:37-49]()
- `ToolboxToolset` ADK usage [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/adk/index.md:28-38]()
- SDK overview [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/_index.md:12-47]()

---

## toolbox-core: The Foundation

The `toolbox-core` package forms the foundational SDK providing a generic, framework-agnostic Python client interface to the MCP Toolbox server. It implements low-level protocol management, toolset loading, and invocation mechanics with asynchronous support built on `aiohttp`.

### Key Classes and Functions

- **`ToolboxClient`** ([docs/en/documentation/connect-to/toolbox-sdks/python-sdk/core/index.md:38-88]()):  
  The central async client managing HTTP sessions and MCP protocol negotiation. It supports multiple MCP versions (e.g., `Protocol.MCP_v20251125`). Key operations include:
  - `load_tool(name: str)`: Asynchronously fetches a single tool by name.
  - `load_toolset(name: Optional[str])`: Asynchronously loads all tools in a toolset group.
  - Lifecycle management: context manager support (`async with`) to manage session cleanup.

- **Protocol Negotiation** ([docs/en/documentation/connect-to/toolbox-sdks/python-sdk/core/index.md:94-140]()):  
  Supports strictly pinned single MCP versions or fallback among multiple versions.

- **Tool Invocation**: Tools are Python awaitables; invocation passes parameters matching the Toolbox tool definitions over MCP JSON-RPC and returns results asynchronously.

### Data Flow When Invoking a Tool

```mermaid
sequenceDiagram
    participant App as "Python App"
    participant SDK as "ToolboxClient"
    participant Server as "MCP Toolbox Server"

    App->>SDK: load_tool("get_weather")
    SDK->>Server: HTTP GET /mcp/v1/tools (via SSE/HTTP, MCP JSON-RPC)
    Server-->>SDK: Tool Definition Metadata
    App->>SDK: tool(location="London")  (await invocation)
    SDK->>Server: HTTP POST /mcp/v1/tools/call with params
    Server-->>SDK: Result JSON (e.g., "Cloudy, 15°C")
    SDK-->>App: Return Result
```

**Sources:**
- `ToolboxClient` chain of calls and tool invocation [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/core/index.md:37-88]()
- Protocol support details [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/core/index.md:100-140]()

---

## LangChain Integration

The `toolbox-langchain` package provides integrations for the popular LangChain framework, allowing MCP Toolbox tools to be used as LangChain `BaseTool` instances. This facilitates using Toolbox tools inside LangChain agents and LangGraph workflows.

### Implementation and Usage

- Tools loaded by the SDK implement or adapt to the `BaseTool` interface from LangChain, ensuring seamless integration.
- LangChain agents can therefore execute dynamic tool invocations based on user input, maintaining context or chaining as needed.

### Example Minimal Workflow

```python
from toolbox_langchain import ToolboxClient
from langchain_google_vertexai import ChatVertexAI

async with ToolboxClient("http://127.0.0.1:5000") as toolbox:
    tools = toolbox.load_toolset()
    model = ChatVertexAI(model="gemini-3-flash-preview")
    agent = model.bind_tools(tools)
    result = agent.invoke("Do something with the tools")
    print(result)
```

### Integration with LangGraph

Tools are also wrapped as LangGraph nodes, enabling graph-based workflows that mix LLM reasoning and tool execution, with conditional edges routing flow between LLM calls and tool invocation nodes.

```mermaid
graph LR
    Subgraph LangChain_Device["LangChain/LangGraph Agent"]
    AgentNode["LLM Node (ChatVertexAI)"]
    ToolsNode["ToolNode (toolbox_langchain.ToolboxTool)"]
    AgentNode -->|Tool Call| ToolsNode
    ToolsNode -->|Response| AgentNode
```

**Sources:**
- LangChain package overview and usage [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/langchain/index.md:10-144]()
- LangGraph integration snippet [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/langchain/index.md:148-200]()
- Requirements [docs/en/documentation/getting-started/quickstart/python/langchain/requirements.txt:1-4]()

---

## LlamaIndex Integration

The `toolbox-llamaindex` package provides an interface for integrating MCP Toolbox tools as LlamaIndex agents or workflows.

### Key Features

- Compatible with LlamaIndex's asynchronous agent workflows.
- Load toolsets or individual tools from the MCP Toolbox service using `ToolboxClient`.
- Enable tools to be invoked dynamically by the LLM-based agent with contextual memory support.

### Minimal Example for LlamaIndex

```python
import asyncio
from toolbox_llamaindex import ToolboxClient
from llama_index.llms.google_genai import GoogleGenAI
from llama_index.core.agent.workflow import AgentWorkflow

async def run_agent():
    async with ToolboxClient("http://127.0.0.1:5000") as toolbox:
        tools = toolbox.load_toolset()
        model = GoogleGenAI(model="gemini-3-flash-preview",
                            vertexai_config={"project": "project-id", "location": "us-central1"})
        agent = AgentWorkflow.from_tools_or_functions(tools, llm=model, system_prompt="You are a helpful assistant.")
        response = await agent.run(user_msg="Get some response from the agent.")
        print(response)

asyncio.run(run_agent())
```

### Manual Tool Invocation

Tools can be called directly via their `call` method with named parameters, useful for testing or in external workflows.

**Sources:**
- `toolbox-llamaindex` overview and usage [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/llamaindex/index.md:10-197]()
- LlamaIndex quickstart requirements [docs/en/documentation/getting-started/quickstart/python/llamaindex/requirements.txt:1-4]()

---

## ADK (Agent Development Kit) Integration

The `toolbox-adk` package facilitates integration with the Agent Development Kit (ADK) for Python, enabling standardized authentication handling and tool invocation patterns for ADK agents.

### Authentication Strategies

ADK tooling uses a `CredentialStrategy` factory to provide various authentication mechanisms for Toolbox server connectivity:

| Strategy                | Description                                           | Example                        |
|-------------------------|-------------------------------------------------------|-------------------------------|
| `workload_identity`     | Uses Google ADC/OIDC tokens, suited for Cloud Run/GKE | [lines 104-113]()              |
| `user_identity`         | ADK-native interactive OAuth2 user consent flows      | [lines 121-148]()              |
| `api_key`               | Static API key in header (default: `X-API-Key`)       | [lines 150-161]()              |
| `manual_token`          | Provide manual bearer token                            | [lines 163-169]()              |
| `manual_credentials`    | Use an existing `google.auth.credentials.Credentials`| [lines 172-181]()              |
| `toolbox_identity`      | No authentication (local dev)                         | [lines 183-190]()              |

### Example Initialization

```python
from google.adk.tools.toolbox_toolset import ToolboxToolset
from google.adk.agents import Agent
from toolbox_core.protocol import Protocol

toolset = ToolboxToolset(server_url="http://127.0.0.1:5000", protocol=Protocol.MCP)
agent = Agent(tools=[toolset])
```

### ADK Authentication & Toolset Diagram

```mermaid
classDiagram
    class Agent {
        +tools: List[ToolboxToolset]
    }
    class ToolboxToolset {
        +server_url: str
        +protocol: Protocol
        +credentials: CredentialStrategy
    }
    class CredentialStrategy {
        +workload_identity()
        +user_identity()
        +api_key()
        +manual_token()
        +manual_credentials()
        +toolbox_identity()
    }
    Agent --> ToolboxToolset : uses
    ToolboxToolset --> CredentialStrategy : authenticates with
```

**Sources:**
- `ToolboxToolset` and usage [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/adk/index.md:27-38]()
- Authentication strategy details [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/adk/index.md:98-184]()
- Transport protocol support [docs/en/documentation/connect-to/toolbox-sdks/python-sdk/adk/index.md:40-63]()

---

## Pre/Post Processing Patterns in Python SDKs

The Python SDKs enable flexible pre- and post-processing through:

- Parameter transformation before invocation (e.g., sanitization, embedding).
- Result enrichment or filtering after receiving tool outputs.
- Integration with orchestration frameworks (LangChain, LlamaIndex) to maintain conversation context, memories, or graph workflows.
- ADK integration supports injected authentication and user identity propagation for secure tool calls.

These patterns are typically implemented by wrapping or subclassing tools in Python code, often aligning with framework extension points.

---

## PyPI Packaging: `toolbox-server`

The MCP Toolbox Python server functionality and client SDKs are packaged for easy installation and distribution:

- The `toolbox-core` package is installable via PyPI using `pip install toolbox-core`, providing foundational SDKs.
- The PyPI package `toolbox-server` distributes the Toolbox server binary and related Python client SDKs under version `1.13.1` [pypi/src/toolbox_server/__init__.py:1-2]().
- Additional packages such as `toolbox-langchain`, `toolbox-llamaindex`, and `toolbox-adk` are separately available to match framework needs.

---

# Summary Table

| SDK/Package         | Main Use                                   | Key Classes/Functions          | Protocol Support                      | Python Package                 |
|---------------------|--------------------------------------------|-------------------------------|-------------------------------------|-------------------------------|
| `toolbox-core`      | Base MCP client for Python                  | `ToolboxClient`                | Supports multiple MCP versions      | `toolbox-core`                 |
| `toolbox-langchain` | LangChain-compatible tool wrappers          | Tool wrappers implementing `BaseTool` interface | MCP, wrapped call via core client  | `toolbox-langchain`            |
| `toolbox-llamaindex`| LlamaIndex agent integration                 | `ToolboxClient`, `BaseTool`   | MCP, async client                   | `toolbox-llamaindex`           |
| `toolbox-adk`        | ADK agent integration with advanced auth    | `ToolboxToolset`, `CredentialStrategy` | MCP with auth strategies           | `toolbox-adk`                  |

---

This page provides a comprehensive technical reference for the Python SDK ecosystem of MCP Toolbox. For step-by-step examples and quickstarts, refer to the [local quickstart tutorial](../../../../getting-started/local_quickstart.md).

# End of 8.1 Python SDKs

---

**Sources:**

- docs/en/documentation/connect-to/toolbox-sdks/python-sdk/core/index.md:9-140
- docs/en/documentation/connect-to/toolbox-sdks/python-sdk/langchain/index.md:10-215
- docs/en/documentation/connect-to/toolbox-sdks/python-sdk/llamaindex/index.md:10-197
- docs/en/documentation/connect-to/toolbox-sdks/python-sdk/adk/index.md:1-197
- pypi/src/toolbox_server/__init__.py:1-3

---

# Page: JavaScript/Go SDKs & IDE Integrations

# JavaScript/Go SDKs & IDE Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCP-TOOLBOX-EXTENSION.md](MCP-TOOLBOX-EXTENSION.md)
- [docs/en/documentation/configuration/pre-post-processing/go/adk/go.mod](docs/en/documentation/configuration/pre-post-processing/go/adk/go.mod)
- [docs/en/documentation/configuration/pre-post-processing/go/adk/go.sum](docs/en/documentation/configuration/pre-post-processing/go/adk/go.sum)
- [docs/en/documentation/configuration/pre-post-processing/js/adk/package-lock.json](docs/en/documentation/configuration/pre-post-processing/js/adk/package-lock.json)
- [docs/en/documentation/configuration/pre-post-processing/js/adk/package.json](docs/en/documentation/configuration/pre-post-processing/js/adk/package.json)
- [docs/en/documentation/configuration/pre-post-processing/js/langchain/package-lock.json](docs/en/documentation/configuration/pre-post-processing/js/langchain/package-lock.json)
- [docs/en/documentation/configuration/pre-post-processing/js/langchain/package.json](docs/en/documentation/configuration/pre-post-processing/js/langchain/package.json)
- [docs/en/documentation/connect-to/gemini-cli/_index.md](docs/en/documentation/connect-to/gemini-cli/_index.md)
- [docs/en/documentation/connect-to/ides/looker_mcp.md](docs/en/documentation/connect-to/ides/looker_mcp.md)
- [docs/en/documentation/connect-to/ides/mssql_mcp.md](docs/en/documentation/connect-to/ides/mssql_mcp.md)
- [docs/en/documentation/connect-to/ides/mysql_mcp.md](docs/en/documentation/connect-to/ides/mysql_mcp.md)
- [docs/en/documentation/connect-to/ides/neo4j_mcp.md](docs/en/documentation/connect-to/ides/neo4j_mcp.md)
- [docs/en/documentation/connect-to/ides/oracle_mcp.md](docs/en/documentation/connect-to/ides/oracle_mcp.md)
- [docs/en/documentation/connect-to/ides/postgres_mcp.md](docs/en/documentation/connect-to/ides/postgres_mcp.md)
- [docs/en/documentation/connect-to/ides/sqlite_mcp.md](docs/en/documentation/connect-to/ides/sqlite_mcp.md)
- [docs/en/documentation/getting-started/mcp_quickstart/_index.md](docs/en/documentation/getting-started/mcp_quickstart/_index.md)
- [docs/en/documentation/getting-started/quickstart/go/adkgo/go.mod](docs/en/documentation/getting-started/quickstart/go/adkgo/go.mod)
- [docs/en/documentation/getting-started/quickstart/go/adkgo/go.sum](docs/en/documentation/getting-started/quickstart/go/adkgo/go.sum)
- [docs/en/documentation/getting-started/quickstart/go/genAI/go.mod](docs/en/documentation/getting-started/quickstart/go/genAI/go.mod)
- [docs/en/documentation/getting-started/quickstart/go/genAI/go.sum](docs/en/documentation/getting-started/quickstart/go/genAI/go.sum)
- [docs/en/documentation/getting-started/quickstart/go/genkit/go.mod](docs/en/documentation/getting-started/quickstart/go/genkit/go.mod)
- [docs/en/documentation/getting-started/quickstart/go/genkit/go.sum](docs/en/documentation/getting-started/quickstart/go/genkit/go.sum)
- [docs/en/documentation/getting-started/quickstart/go/langchain/go.mod](docs/en/documentation/getting-started/quickstart/go/langchain/go.mod)
- [docs/en/documentation/getting-started/quickstart/go/langchain/go.sum](docs/en/documentation/getting-started/quickstart/go/langchain/go.sum)
- [docs/en/documentation/getting-started/quickstart/go/openAI/go.mod](docs/en/documentation/getting-started/quickstart/go/openAI/go.mod)
- [docs/en/documentation/getting-started/quickstart/go/openAI/go.sum](docs/en/documentation/getting-started/quickstart/go/openAI/go.sum)
- [docs/en/documentation/getting-started/quickstart/js/adk/package-lock.json](docs/en/documentation/getting-started/quickstart/js/adk/package-lock.json)
- [docs/en/documentation/getting-started/quickstart/js/adk/package.json](docs/en/documentation/getting-started/quickstart/js/adk/package.json)
- [docs/en/documentation/getting-started/quickstart/js/genAI/package-lock.json](docs/en/documentation/getting-started/quickstart/js/genAI/package-lock.json)
- [docs/en/documentation/getting-started/quickstart/js/genAI/package.json](docs/en/documentation/getting-started/quickstart/js/genAI/package.json)
- [docs/en/documentation/getting-started/quickstart/js/genkit/package-lock.json](docs/en/documentation/getting-started/quickstart/js/genkit/package-lock.json)
- [docs/en/documentation/getting-started/quickstart/js/langchain/package-lock.json](docs/en/documentation/getting-started/quickstart/js/langchain/package-lock.json)
- [docs/en/documentation/getting-started/quickstart/js/langchain/package.json](docs/en/documentation/getting-started/quickstart/js/langchain/package.json)
- [docs/en/documentation/getting-started/quickstart/shared/configure_toolbox.md](docs/en/documentation/getting-started/quickstart/shared/configure_toolbox.md)
- [docs/en/documentation/introduction/_index.md](docs/en/documentation/introduction/_index.md)
- [docs/en/integrations/bigquery/tools/bigquery-search-catalog.md](docs/en/integrations/bigquery/tools/bigquery-search-catalog.md)
- [docs/en/integrations/knowledge-catalog/_index.md](docs/en/integrations/knowledge-catalog/_index.md)
- [docs/en/integrations/knowledge-catalog/prebuilt-configs/_index.md](docs/en/integrations/knowledge-catalog/prebuilt-configs/_index.md)
- [docs/en/integrations/knowledge-catalog/tools/_index.md](docs/en/integrations/knowledge-catalog/tools/_index.md)
- [docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-lookup-context.md](docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-lookup-context.md)
- [docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-lookup-entry.md](docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-lookup-entry.md)
- [docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-search-aspect-types.md](docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-search-aspect-types.md)
- [docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-search-entries.md](docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-search-entries.md)
- [npm/server-darwin-arm64/package.json](npm/server-darwin-arm64/package.json)
- [npm/server-darwin-x64/package.json](npm/server-darwin-x64/package.json)
- [npm/server-linux-x64/package.json](npm/server-linux-x64/package.json)
- [npm/server-win32-arm64/package.json](npm/server-win32-arm64/package.json)
- [npm/server-win32-x64/package.json](npm/server-win32-x64/package.json)
- [npm/server/package.json](npm/server/package.json)

</details>



This page documents the client-side ecosystem for MCP Toolbox, focusing on the JavaScript and Go SDKs, cross-platform binary distribution via npm, and integration with popular IDEs and AI assistants via the Model Context Protocol (MCP).

## JavaScript SDK Ecosystem

The JavaScript ecosystem leverages the `@toolbox-sdk/core` package to provide a unified interface for connecting to MCP Toolbox servers across various AI frameworks. This SDK supports integrations for popular frameworks and agent toolkits, enabling seamless communication with the MCP server.

### Supported Frameworks

- **LangChain**: Integration uses the `@langchain/core`, `@langchain/google-genai`, and `@langchain/langgraph` packages along with the Toolbox SDK core client. This setup allows building AI agents that can invoke Toolbox tools with structured prompts [docs/en/documentation/getting-started/quickstart/js/langchain/package-lock.json:12-16]().

- **Genkit**: Utilizes the `@genkit-ai/google-genai` and `genkit` core library alongside the Toolbox SDK core package, enabling workflow orchestration with generative AI models and tool invocations [docs/en/documentation/getting-started/quickstart/js/genkit/package-lock.json:12-15]().

- **Agent Development Kit (ADK)**: Uses `@google/adk` together with `@toolbox-sdk/adk` to build sophisticated agents with rich pre-processing and post-processing capabilities surrounding MCP tool invocations [docs/en/documentation/getting-started/quickstart/js/adk/package-lock.json:12-14]().

- **Google GenAI SDK**: The `@google/genai` package includes optional peer dependencies to MCP clients, enabling direct interaction with generative AI models and Toolbox resources [docs/en/documentation/getting-started/quickstart/js/genAI/package-lock.json:16-33]().

### Data Flow: JavaScript Agent to Toolbox Server

The following diagram illustrates the data flow from a natural language user prompt, through the JavaScript SDK and agent framework, to the MCP Toolbox Server, and back:

```mermaid
title "JavaScript SDK Integration Flow"
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt"]
        LLM["Large Language Model (e.g., Gemini)"]
    end

    subgraph "JS SDK / Agent Space"
        Agent["Agent (e.g., quickstart.js)"]
        ToolboxCore["@toolbox-sdk/core"]
        ADK["@toolbox-sdk/adk"]
    end

    subgraph "Toolbox Server"
        MCP_Server["Toolbox Binary (serve)"]
        DB_Source["Database Source"]
    end

    UserPrompt --> Agent
    Agent --> LLM
    LLM -- "Generates Tool Call Request" --> Agent
    Agent -- "Invoke Tool via ToolboxClient" --> ToolboxCore
    ToolboxCore -- "HTTP POST /tool/{name}/invoke" --> MCP_Server
    MCP_Server --> DB_Source
    DB_Source --> MCP_Server
    MCP_Server -- "ToolResponse JSON" --> ToolboxCore
    ToolboxCore --> Agent
    Agent --> LLM
    LLM -- "Natural Language Response" --> UserPrompt
```

This flow captures how SDK clients use HTTP-based MCP invocations to request tools, which then query databases and return structured JSON responses wrapped by the MCP protocol and consumed back by the agent logic.

Sources:  
- [docs/en/documentation/getting-started/quickstart/js/genAI/package-lock.json:97-113]()  
- [docs/en/documentation/getting-started/quickstart/js/genkit/package-lock.json:12-15]()  
- [docs/en/documentation/getting-started/quickstart/js/adk/package-lock.json:12-14]()

## Go SDK Integrations

The Go ecosystem provides high-performance client libraries tailored to integrate MCP Toolbox servers with Go-native AI SDKs and toolkits, especially targeting Google's Agent Development Kit (ADK) and Genkit.

### Key Packages

- **`github.com/googleapis/mcp-toolbox-sdk-go/core`**: The base client library providing `ToolboxClient` communication abstractions compatible with JSON-RPC and REST protocols over the MCP interface [docs/en/documentation/getting-started/quickstart/go/adkgo/go.mod:6-8]().

- **`github.com/googleapis/mcp-toolbox-sdk-go/tbadk`**: An ADK-specific bindings layer that simplifies Toolbox client usage within Go ADK agents [docs/en/documentation/getting-started/quickstart/go/adkgo/go.mod:6-8]().

- **`google.golang.org/genai`**: Support for Google's official GenAI Go SDK allowing integration with generative AI models within MCP Toolbox workflows [docs/en/documentation/getting-started/quickstart/go/adkgo/go.mod:6-8]().

### Go SDK Entity Relationship Diagram

```mermaid
title "Go SDK Integration Components"
graph LR
    subgraph "Application"
        Main["main.go (User Agent)"]
    end

    subgraph "SDK Layers"
        TBADK["tbadk.NewClient() - ADK Client"]
        CoreClient["core.ToolboxClient"]
    end

    subgraph "External Components"
        Toolbox["Toolbox Server (e.g., localhost:8080)"]
    end

    Main --> TBADK
    TBADK --> CoreClient
    CoreClient -- "JSON-RPC / REST MCP Calls" --> Toolbox
```

This shows how a Go-based agent application constructs an ADK client, which uses the core ToolboxClient to perform JSON-RPC or REST calls to the running Toolbox server endpoint.

Sources:  
- [docs/en/documentation/getting-started/quickstart/go/adkgo/go.mod:1-9]()  
- [docs/en/documentation/getting-started/quickstart/go/langchain/go.mod:1-10]()

## Cross-Platform Binary Distribution via npm

To ease adoption in JavaScript/TypeScript environments and integration in developer workflows, the MCP Toolbox server is distributed as an npm package and several platform-specific packages wrapping native binaries:

- **Main npm package:** `@toolbox-sdk/server` acts as a wrapper that downloads and executes the correct platform binary automatically.
- **Platform-specific packages:**
  - `@toolbox-sdk/server-linux-x64`
  - `@toolbox-sdk/server-darwin-x64`
  - `@toolbox-sdk/server-darwin-arm64`
  - `@toolbox-sdk/server-win32-x64`
  - `@toolbox-sdk/server-win32-arm64`

These packages allow running Toolbox locally in development, testing, or as part of IDE integrations without requiring a complex setup or manual downloads.

For Python users, the `toolbox-server` package provides similar capabilities to install and run the server easily [pypi/src/toolbox_server/__init__.py:1-2]().

Sources:  
- [npm/server-linux-x64/package.json]()  
- [npm/server-darwin-x64/package.json]()  
- [npm/server-darwin-arm64/package.json]()  
- [npm/server-win32-x64/package.json]()  
- [npm/server-win32-arm64/package.json]()  
- [pypi/src/toolbox_server/__init__.py:1-2]()

## IDE Integrations

MCP Toolbox integrates smoothly with a variety of IDEs and command-line AI clients via MCP's standard `stdio` transport. This enables conversational and code-generation workflows directly inside development environments.

### Supported IDE & Client MCP Integrations

| Client            | Configuration File          | Key MCP Argument      |
|-------------------|-----------------------------|----------------------|
| Claude Desktop    | `claude_desktop_config.json` | `--stdio`            |
| Cursor           | `.cursor/mcp.json`            | `--stdio`            |
| VS Code (Copilot) | `.vscode/mcp.json`            | `--stdio`            |
| Windsurf         | `mcp_config.json`             | `--stdio`            |
| Gemini CLI       | `.gemini/settings.json`       | `--stdio`            |
| Cline            | `cline_mcp_settings.json`     | `--stdio`            |

### Database-Specific IDE Guides

The Toolbox project provides prebuilt configurations optimized for IDE workflows that connect to specific database types to streamline setup:

- **PostgreSQL**: Use `--prebuilt postgres` with necessary environment variables like `POSTGRES_HOST`, `POSTGRES_USER`, etc. This configuration enables native querying and schema introspection tools [docs/en/documentation/connect-to/ides/postgres_mcp.md:108-114]().

- **MSSQL**: Use `--prebuilt mssql` with environment variables to target SQL Server clusters [docs/en/documentation/connect-to/ides/mssql_mcp.md:97-103]().

- **Looker**: Use `--prebuilt looker` or `looker,looker-dev` for developer-focused Looker tools [docs/en/documentation/connect-to/ides/looker_mcp.md:78-95]().

- **SQLite**: Use `--prebuilt sqlite` pointing to a local SQLite file path via environment variables [docs/en/documentation/connect-to/ides/sqlite_mcp.md:1-20]().

### Example: Looker MCP Client Configuration (JSON snippet)

```json
{
  "mcpServers": {
    "looker": {
      "command": "npx",
      "args": ["-y", "@toolbox-sdk/server", "--prebuilt", "looker", "--stdio"],
      "env": {
        "LOOKER_BASE_URL": "https://looker.example.com",
        "LOOKER_CLIENT_ID": "your-client-id",
        "LOOKER_CLIENT_SECRET": "your-client-secret"
      }
    }
  }
}
```

This configuration enables Looker integration via `npx @toolbox-sdk/server` acting as an MCP server with stdio transport inside IDEs.

Sources:  
- [docs/en/documentation/connect-to/ides/postgres_mcp.md:108-114]()  
- [docs/en/documentation/connect-to/ides/mssql_mcp.md:97-103]()  
- [docs/en/documentation/connect-to/ides/looker_mcp.md:78-95]()  
- [docs/en/documentation/connect-to/ides/sqlite_mcp.md:1-20]()  
- [docs/en/documentation/introduction/_index.md:60-73]()

## MCP Inspector Integration

For interactive debugging, visualizing, and testing of MCP communication and tool invocations, the `mcp-inspector` tool is recommended.

### Using MCP Inspector

1. Run the inspector with your Toolbox server and configuration:

```sh
npx @modelcontextprotocol/inspector ./toolbox --stdio --config tools.yaml
```

2. The MCP Inspector provides a web UI that allows manual triggering of tools, inspecting JSON-RPC messages, and verifying request/response behavior with your MCP Toolbox server.

This significantly aids development and troubleshooting of custom tools and MCP interactions.

Sources:  
- [docs/en/documentation/getting-started/mcp_quickstart/_index.md:224-229]()  
- [docs/en/documentation/introduction/_index.md:54-73]()

---

# Bridging Natural Language to Code Entities

Below are two diagrams that correlate user-facing system components (Natural Language and AI frameworks) with the underlying MCP Toolbox codebase entities, helping developers locate relevant code artifacts.

### Diagram 1: JS SDK Ecosystem

```mermaid
title "Natural Language to JS SDK Code Entity Mapping"
graph LR
    NL["Natural Language (User Prompt)"]
    LLM["Gemini / Google GenAI LLM"]
    Agent["Agent Script (quickstart.js)"]
    SDKCore["@toolbox-sdk/core (ToolboxClient)"]
    SDKADK["@toolbox-sdk/adk (Agent Framework)"]
    MCPServer["Toolbox Server Binary (toolbox)"]
    Tool["Tool Executions (MCP: POST /tool/{name}/invoke)"]

    NL --> LLM
    LLM --> Agent
    Agent --> SDKCore
    SDKCore --> MCPServer
    MCPServer --> Tool
```

This diagram associates natural language components with their implementations in JavaScript packages and server endpoints.

### Diagram 2: Go SDK Ecosystem

```mermaid
title "Natural Language to Go SDK Code Entity Mapping"
graph RL
    NL["Natural Language (Prompt Input)"]
    GoAgent["Go-based Agent (main.go)"]
    ADKClient["tbadk.NewClient() - ADK SDK"]
    CoreClient["core.ToolboxClient"]
    ToolboxServer["Toolbox Binary Server"]
    ToolInvoke["Tool Invocation Endpoint"]

    NL --> GoAgent
    GoAgent --> ADKClient
    ADKClient --> CoreClient
    CoreClient --> ToolboxServer
    ToolboxServer --> ToolInvoke
```

This diagram clarifies how Go agent source code interfaces with MCP Toolbox client libraries and the server runtime.

---

# Summary

This page covered:

- The JavaScript SDK landscape supporting LangChain, Genkit, ADK, and GenAI integration.
- Go SDK client libraries integrating Toolbox tool invocation with ADK, Genkit, and OpenAI Go clients.
- The cross-platform distribution of the Toolbox MCP server as npm packages with platform binaries.
- IDE integrations including well-known clients like Claude Desktop, Gemini CLI, and VS Code Copilot using MCP stdio.
- Per-database guides and prebuilt configurations for rapid IDE connection setups.
- Usage of the MCP Inspector tool for interactive debugging and development.

This combined ecosystem enables developers to seamlessly integrate robust MCP Toolbox runtimes into AI agents, IDEs, and custom applications with minimal boilerplate and maximum interoperability.

---

Sources:  
[docs/en/documentation/getting-started/quickstart/js/genAI/package-lock.json:97-113](),  
[docs/en/documentation/getting-started/quickstart/js/genkit/package-lock.json:12-15](),  
[docs/en/documentation/getting-started/quickstart/js/adk/package-lock.json:12-14](),  
[docs/en/documentation/getting-started/quickstart/go/adkgo/go.mod:1-9](),  
[docs/en/documentation/getting-started/quickstart/go/langchain/go.mod:1-10](),  
[npm/server-linux-x64/package.json](),  
[npm/server-darwin-x64/package.json](),  
[npm/server-darwin-arm64/package.json](),  
[npm/server-win32-x64/package.json](),  
[npm/server-win32-arm64/package.json](),  
[pypi/src/toolbox_server/__init__.py:1-2](),  
[docs/en/documentation/connect-to/ides/postgres_mcp.md:108-114](),  
[docs/en/documentation/connect-to/ides/mssql_mcp.md:97-103](),  
[docs/en/documentation/connect-to/ides/looker_mcp.md:78-95](),  
[docs/en/documentation/connect-to/ides/sqlite_mcp.md:1-20](),  
[docs/en/documentation/introduction/_index.md:60-73](),  
[docs/en/documentation/getting-started/mcp_quickstart/_index.md:224-229](),  
[docs/en/documentation/introduction/_index.md:54-73]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/integration.cloudbuild.yaml](.ci/integration.cloudbuild.yaml)
- [.ci/test_with_coverage.sh](.ci/test_with_coverage.sh)
- [.golangci.yaml](.golangci.yaml)
- [cmd/internal/flags.go](cmd/internal/flags.go)
- [cmd/root.go](cmd/root.go)
- [cmd/root_test.go](cmd/root_test.go)
- [docs/en/integrations/bigtable/prebuilt-configs/_index.md](docs/en/integrations/bigtable/prebuilt-configs/_index.md)
- [docs/en/integrations/bigtable/prebuilt-configs/bigtable.md](docs/en/integrations/bigtable/prebuilt-configs/bigtable.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/prebuiltconfigs/prebuiltconfigs_test.go](internal/prebuiltconfigs/prebuiltconfigs_test.go)
- [internal/prebuiltconfigs/tools/bigtable.yaml](internal/prebuiltconfigs/tools/bigtable.yaml)
- [internal/server/config.go](internal/server/config.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/telemetry/telemetry.go](internal/telemetry/telemetry.go)
- [tests/alloydbpg/alloydb_pg_integration_test.go](tests/alloydbpg/alloydb_pg_integration_test.go)
- [tests/bigtable/bigtable_integration_test.go](tests/bigtable/bigtable_integration_test.go)
- [tests/cloudsqlmssql/cloud_sql_mssql_integration_test.go](tests/cloudsqlmssql/cloud_sql_mssql_integration_test.go)
- [tests/cloudsqlmysql/cloud_sql_mysql_integration_test.go](tests/cloudsqlmysql/cloud_sql_mysql_integration_test.go)
- [tests/cloudsqlpg/cloud_sql_pg_integration_test.go](tests/cloudsqlpg/cloud_sql_pg_integration_test.go)
- [tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go](tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go)
- [tests/common.go](tests/common.go)
- [tests/mssql/mssql_integration_test.go](tests/mssql/mssql_integration_test.go)
- [tests/mysql/mysql_integration_test.go](tests/mysql/mysql_integration_test.go)
- [tests/postgres/postgres_integration_test.go](tests/postgres/postgres_integration_test.go)
- [tests/spanner/spanner_integration_test.go](tests/spanner/spanner_integration_test.go)
- [tests/sqlite/sqlite_integration_test.go](tests/sqlite/sqlite_integration_test.go)
- [tests/tool.go](tests/tool.go)

</details>



The MCP Toolbox employs a multi-tier testing strategy designed to ensure the reliability of database connectors and the Model Context Protocol (MCP) server implementation. This strategy spans from local unit tests to complex integration tests that interact with live cloud resources.

## Testing Strategy Overview

The codebase follows a three-tiered testing approach:

1.  **Unit Tests**: Located alongside implementation files (e.g., `internal/sources/postgres/postgres_test.go`). These test isolated logic such as parameter parsing, configuration validation, and source/tool internal functions.

2.  **Integration Tests**: Located in the `tests/` directory. These tests run the full `toolbox` binary, launch a real server, and invoke tools against actual database instances or emulators, simulating realistic usage scenarios. The integration test framework includes helpers like `StartCmd`, `RunToolInvokeTest`, and configuration generators to establish the test environment dynamically [tests/common.go:15-41](), [tests/tool.go:44-237]().

3.  **Continuous Integration (CI)**: Managed via GitHub Actions and Google Cloud Build, the CI system shards extensive tests by database family, runs on multiple platforms (Linux, macOS, Windows), and enforces coverage thresholds and linting to maintain high code quality [.ci/integration.cloudbuild.yaml:15-210]().

### Code Entity Mapping

This diagram aligns testing concepts with codebase entities to clarify the responsibilities and flow in the testing infrastructure.

```mermaid
graph TD
    subgraph "Test Execution Space"
        GA["GitHub Actions"]
        CB["Cloud Build"]
        COV["test_with_coverage.sh"]
    end

    subgraph "Integration Layer (tests/)"
        SC["StartCmd (tests/tool.go)"]
        TC["GetToolsConfig (tests/common.go)"]
        RT["RunToolInvokeTest (tests/tool.go)"]
        RMCP["RunMCPToolCallMethod (tests/tool.go)"]
    end

    subgraph "Target Entities"
        SRV["Server (internal/server)"]
        SRC["Sources (internal/sources)"]
        TL["Tools (internal/tools)"]
    end

    GA --> SC
    CB --> SC
    COV --> SC
    SC --> SRV
    TC --> SRV
    RT --> SRV
    RMCP --> SRV
    SRV --> SRC
    SRV --> TL
```
Sources: [tests/tool.go:44-237](), [tests/common.go:15-41](), [.ci/integration.cloudbuild.yaml:15-210]()

---

## Integration Test Framework

The integration test framework targets full-stack testing of the MCP Toolbox server and tools, offering shared infrastructure to manage test lifecycle, configuration, and interaction.

- **Test Lifecycle & Process Management**: The `StartCmd` helper launches the `toolbox` binary with a dynamically generated `tools.yaml` configuration and specified CLI arguments. This function returns running command info and a cleanup callback [tests/postgres/postgres_integration_test.go:159-163](), [tests/tool.go:230-280]().

- **Waiting & Synchronization**: Tests wait for server readiness by monitoring process stdout for the `"Server ready to serve"` log message using `testutils.WaitForString`, ensuring the server is fully bootstrapped before sending requests [tests/postgres/postgres_integration_test.go:165-171]().

- **Request Helpers**: The framework contains functions to invoke REST API endpoints (`RunToolInvokeTest`) and the MCP JSON-RPC protocol (`RunMCPToolCallMethod`), including helpers to test parameter handling, error conditions, and tool validation [tests/tool.go:231-370]().

- **Dynamic Test Configurations**: Configuration helpers create tool and source definitions dynamically to support various test cases and parameter scenarios, including template parameters, authenticated parameters, and secure fields. These are commonly generated in `GetToolsConfig` and augmented for SQL execution or semantic search tests [tests/common.go:39-189]().

- **Testing Server Internals**: Some tests spawn the server in a test context directly (e.g., `internal/server/server_test.go`) allowing control over TLS, logging, and telemetry instrumentation, which helps unit and integration tests interface with server initialization and lifecycle management [internal/server/server_test.go:117-223]().

For comprehensive details on shared test infrastructure functions and server lifecycle management, see the child page **[Integration Test Framework](#9.1)**.

---

## Database-Specific Integration Tests

Integration tests for each supported database product or service are organized into per-database suites under `tests/`. These tests require environment variables to configure connections to live cloud instances or local containerized databases.

Key characteristics:

- **Environment Variables**: Each database suite defines required environment variables (e.g., `POSTGRES_USER`, `MYSQL_PASS`, `ALLOYDB_POSTGRES_PROJECT`) to connect and authenticate to an instance [tests/postgres/postgres_integration_test.go:34-41](), [tests/mysql/mysql_integration_test.go:33-39](), [tests/alloydbpg/alloydb_pg_integration_test.go:35-43]().

- **Containerized & Cloud Backends**: Where feasible, Docker containers or testcontainers integration is used for ephemeral test databases (e.g., Postgres, MySQL). For cloud services such as Spanner, BigQuery, or AlloyDB, tests connect to dedicated Google Cloud projects configured for CI [tests/postgres/postgres_integration_test.go:84-104]().

- **Data Seeding & Cleanup**: Tests create unique schema or table names using UUIDs to avoid collisions, insert test data, and teardown with cleanup functions registered to `t.Cleanup()` ensuring isolation and repeatability [tests/postgres/postgres_integration_test.go:120-145](), [tests/alloydbpg/alloydb_pg_integration_test.go:133-160]().

- **Extensive Coverage**: Suites cover SQL dialect-specific tests, prebuilt tool config tests, semantic vector search, authenticated parameter handling, template parameters, and error cases. Many suites invoke shared integration test helpers to reduce duplication.

| Database Family         | Implementation Path               | Env Var Prefix / Required Variables                        |
|------------------------|---------------------------------|------------------------------------------------------------|
| PostgreSQL             | `tests/postgres/`                | `POSTGRES_USER`, `POSTGRES_PASS`, `POSTGRES_DATABASE`      |
| MySQL                  | `tests/mysql/`                   | `MYSQL_USER`, `MYSQL_PASS`, `MYSQL_DATABASE`                |
| AlloyDB Postgres       | `tests/alloydbpg/`               | `ALLOYDB_POSTGRES_PROJECT`, `ALLOYDB_POSTGRES_CLUSTER` etc.|
| Cloud SQL (Postgres)   | `tests/cloudsqlpg/`              | `CLOUD_SQL_POSTGRES_PROJECT`, `CLOUD_SQL_POSTGRES_INSTANCE` |
| Spanner                | `tests/spanner/`                 | `SPANNER_PROJECT`, `SPANNER_INSTANCE`                       |
| Bigtable               | `tests/bigtable/`                | `BIGTABLE_INSTANCE`                                         |
| MSSQL                  | `tests/mssql/`                   | `MSSQL_USER`, `MSSQL_PASS`                                  |
| SQLite                 | `tests/sqlite/`                  | `SQLITE_DATABASE`                                           |

This table summarizes main database integration test locations and critical environment variables for setup.

```mermaid
sequenceDiagram
    participant T as Go Test (tests/*_integration_test.go)
    participant DB as Target Database Instance
    participant TB as Toolbox Server Process
    
    T->>DB: Create unique test schema and tables (UUID-suffixed)
    T->>DB: Insert seed data for tests
    T->>T: Generate tools.yaml with test configurations
    T->>TB: StartCmd (launch Toolbox server with config)
    TB->>DB: Execute tool (SQL or API call)
    DB-->>TB: Return query results
    TB-->>T: Return JSON or MCP protocol responses
    T->>T: Assert responses match expectations
    T->>DB: Cleanup test tables (via t.Cleanup)
```
Sources: [tests/postgres/postgres_integration_test.go:105-145](), [tests/alloydbpg/alloydb_pg_integration_test.go:121-175](), [tests/mysql/mysql_integration_test.go:35-90]()

For a detailed breakdown of environment variables, test data seeding, and invocation patterns by database, refer to the child page **[Database-Specific Integration Tests](#9.2)**.

---

## CI/CD and Quality Gates

The MCP Toolbox employs automated workflows in GitHub Actions and Google Cloud Build to maintain code quality and ensure tests cover the codebase thoroughly.

- **Sharded Testing**: Due to the wide range of database integrations and the complexity of cloud setup, tests are sharded by database families and run in parallel on Cloud Build. This reduces cycle time and isolates failures to relevant shards [.ci/integration.cloudbuild.yaml:15-210]().

- **Coverage Enforcement**: The `.ci/test_with_coverage.sh` script manages the compilation and invocation of tests with coverage instrumentation and race detection. It enforces coverage thresholds to prevent regressions and tracks coverage across internal packages [.ci/test_with_coverage.sh:1-40]().

- **Multi-Platform Runs**: GitHub Actions workflows also run tests on macOS and Windows, supplementing Linux runs in Cloud Build, ensuring cross-platform compatibility.

- **Change Detection for Efficient Runs**: The CI system detects file changes to run only relevant shards when possible, optimizing resource use and speed [.ci/integration.cloudbuild.yaml:16-35]().

**CI Workflow Highlights**
```mermaid
flowchart LR
    subgraph "Pull Request Trigger"
        LINT["Run golangci-lint"]
        TEST["Run Unit & Integration Tests"]
        SHARD["Trigger DB-backed Test Shards"]
    end

    subgraph "Quality Gates"
        COVERAGE["Run Coverage Script (test_with_coverage.sh)"]
        PASS["Pass Quality Gate?"]
    end

    LINT --> PASS
    TEST --> COVERAGE
    SHARD --> PASS
    COVERAGE --> PASS

    PASS -- "Yes" --> MERGE["Ready for Merge"]
    PASS -- "No" --> FAIL["Block PR"]
```
Sources: [.ci/integration.cloudbuild.yaml:15-210](), [.ci/test_with_coverage.sh:1-40]()

---

## Related Documentation

- [Integration Test Framework](#9.1) — Detailed discussion of shared helpers, test lifecycle management, and request invocation utilities.
- [Database-Specific Integration Tests](#9.2) — Per-database environment setup and integration suite details.
- [Continuous Integration Workflows](#10.1) — CI/CD pipeline orchestration of testing and linting steps.

---

This overview outlines the robust and comprehensive approach to testing in the MCP Toolbox repository, ensuring confidence in code functionality and stability across many source and tool integrations.

Sources:  
[tests/tool.go:15-237](), [tests/common.go:15-189](), [tests/postgres/postgres_integration_test.go:34-186](), [tests/alloydbpg/alloydb_pg_integration_test.go:15-175](), [.ci/integration.cloudbuild.yaml:1-210](), [.ci/test_with_coverage.sh:1-40](), [internal/server/server_test.go:67-223]()

---

# Page: Integration Test Framework

# Integration Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/alloydb/alloydb_mcp_test.go](tests/alloydb/alloydb_mcp_test.go)
- [tests/alloydb/alloydb_wait_for_operation_mcp_test.go](tests/alloydb/alloydb_wait_for_operation_mcp_test.go)
- [tests/alloydbainl/alloydb_ai_nl_integration_test.go](tests/alloydbainl/alloydb_ai_nl_integration_test.go)
- [tests/alloydbainl/alloydb_ai_nl_mcp_test.go](tests/alloydbainl/alloydb_ai_nl_mcp_test.go)
- [tests/alloydbpg/alloydb_pg_integration_test.go](tests/alloydbpg/alloydb_pg_integration_test.go)
- [tests/bigtable/bigtable_integration_test.go](tests/bigtable/bigtable_integration_test.go)
- [tests/cloudsqlmssql/cloud_sql_mssql_integration_test.go](tests/cloudsqlmssql/cloud_sql_mssql_integration_test.go)
- [tests/cloudsqlmysql/cloud_sql_mysql_create_instance_mcp_integration_test.go](tests/cloudsqlmysql/cloud_sql_mysql_create_instance_mcp_integration_test.go)
- [tests/cloudsqlmysql/cloud_sql_mysql_integration_test.go](tests/cloudsqlmysql/cloud_sql_mysql_integration_test.go)
- [tests/cloudsqlmysql/cloud_sql_mysql_mcp_test.go](tests/cloudsqlmysql/cloud_sql_mysql_mcp_test.go)
- [tests/cloudsqlpg/cloud_sql_pg_integration_test.go](tests/cloudsqlpg/cloud_sql_pg_integration_test.go)
- [tests/common.go](tests/common.go)
- [tests/http/http_mcp_test.go](tests/http/http_mcp_test.go)
- [tests/mcp_tool.go](tests/mcp_tool.go)
- [tests/mcp_types.go](tests/mcp_types.go)
- [tests/mssql/mssql_integration_test.go](tests/mssql/mssql_integration_test.go)
- [tests/mysql/mysql_integration_test.go](tests/mysql/mysql_integration_test.go)
- [tests/postgres/postgres_integration_test.go](tests/postgres/postgres_integration_test.go)
- [tests/server.go](tests/server.go)
- [tests/spanner/spanner_integration_test.go](tests/spanner/spanner_integration_test.go)
- [tests/sqlite/sqlite_integration_test.go](tests/sqlite/sqlite_integration_test.go)
- [tests/tool.go](tests/tool.go)

</details>



The Integration Test Framework provides a standardized infrastructure for full end-to-end testing of the toolbox server. It exercises the server via its HTTP REST endpoints and MCP JSON-RPC interface by performing realistic tool invocations, covering varied database sources and tool configurations. This framework is critical for verifying the correctness, robustness, and interoperability of Toolbox components in integration scenarios.

---

## Purpose and Scope

The framework is designed to:

- Launch the toolbox server as a subprocess with dynamically generated configurations.
- Perform tests against its REST API and MCP JSON-RPC protocol.
- Automate test data setup and cleanup on multiple database backends.
- Include helpers for parameterized tools, authenticated invocations, template parameters, and SQL execute tools.
- Verify output correctness and error handling for various invocation scenarios.

It is centered in the `tests/` package and accompanies corresponding per-database integration tests.

---

## Core Infrastructure

The integration test framework is largely implemented within the `tests/` package containing shared helpers and test executors.

### Key Files and Their Roles

| File | Responsibility Summary |
|-------|----------------------|
| `tests/tool.go` | Main helpers to run tool GET and INVOKE tests, MCP JSON-RPC calls, and SQL execute tests. Contains test cases for parameterized and template-parameter tools, plus semantic search tests. |
| `tests/common.go` | Provides utility functions to generate mock tool configurations dynamically for various backends, and helpers to enhance configurations with extras like SQL execute tools or prebuilt Postgres tools. |
| `tests/server.go` | Implements server subprocess lifecycle management helpers such as starting the server (`StartCmd`) and HTTP utilities to dispatch requests (`RunRequest`). |
| `tests/mcp_tool.go` | MCP JSON-RPC specific test helpers (not shown in detail here). |

### Server Lifecycle Management

- **`StartCmd(ctx context.Context, config map[string]any, args ...string)`**

  Launches the toolbox server as a subprocess with the given configuration (converted from the `map[string]any` into a YAML file internally) and command-line arguments. Returns the running command object and a cleanup function to terminate it gracefully.

- **`WaitForString(ctx context.Context, pattern *regexp.Regexp, input io.Reader)`**

  Utility that waits with a timeout to see a regular expression match on the process stdout before tests proceed (usually waits for `"Server ready to serve"`).

These ensure a reliable start/stop cycle of the real server for integration testing.

### Configuration Generators

The framework uses dynamically built `tools.yaml` config map generators to flexibly define sources, tools, auth services, and parameters.

- `GetToolsConfig(sourceConfig, toolType, paramToolStatement, idParamToolStmt, nameParamToolStmt, arrayToolStatement, authToolStatement) map[string]any`

  Returns a tools config including multiple tools:
  
  - `my-simple-tool`: A simple fetching tool.
  - `my-tool`: Parameterized with id and name.
  - `my-tool-by-id`: Parameterized by id only.
  - `my-tool-by-name`: Optional name param.
  - `my-array-tool`: Handles array parameters.
  - `my-auth-tool`: Authenticated param.
  - `my-auth-required-tool`: Requires auth for invocation.
  - `my-secure-tool`: Tests secure parameters.
  - `my-fail-tool`: Invalid statement tool for error testing.

- `AddExecuteSqlConfig(t, config, toolType)`

  Adds `execute-sql` and authenticated variants to the tools config.

- `AddTemplateParamConfig(t, config, toolType, tmplSelectCombined, tmplSelectFilterCombined, authToken)`

  Adds tools testing template parameters with combined and filtered templates.

- `AddPostgresPrebuiltConfig(t, config)`

  Adds prebuilt Postgres tools like list-tables, list-schemas, active queries.

- `AddSemanticSearchConfig(t, config, toolType, insertStmt, searchStmt)`

  Adds vector and semantic search tools for Postgres or Spanner.

These generators facilitate preparing comprehensive and realistic test scenarios for different backends.

**Sources:** [tests/tool.go:43-250](), [tests/common.go:39-218](), [tests/postgres/postgres_integration_test.go:134-153](), [tests/server.go:133]()

---

## Test Execution Flow

The testing workflow involves multiple stages, starting from configuration generation, server process management, invocation via HTTP REST or MCP protocol, and validation of outputs.

### Integration Test Execution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Define Test Case (e.g. Tool Invoke with Params)"]
        NL2["Define Expected Outputs"]
    end

    subgraph "Code Entity Space (tests/)"
        NL1 --> T1["RunToolInvokeTest / RunToolInvokeParametersTest"]
        NL1 --> T2["RunToolGetTest"]
        NL1 --> T3["RunMCPToolCallMethod"]
        NL1 --> T4["RunExecuteSqlToolInvokeTest"]
        NL1 --> T5["RunToolInvokeWithTemplateParameters"]

        T1 --> REQ["RunRequest() HTTP POST /api/tool/{tool}/invoke"]
        T2 --> REQ_GET["HTTP GET /api/tool/{tool}/"]
        T3 --> MCP_REQ["MCP JSON-RPC call (tools/call)"]

        REQ --> SERVER["Toolbox Server API via chi router"]
        REQ_GET --> SERVER
        MCP_REQ --> SERVER

        SERVER --> RESP["HTTP or MCP JSON-RPC response"]

        RESP --> VALID["Compare response with expected output"]
        VALID --> NL2
    end
```

This diagram shows test cases defined in human-readable terms translating into calls of helper functions that send HTTP requests or MCP calls to a running toolbox server and validate the responses against expected results.

**Sources:** [tests/tool.go:43-250](), [tests/server.go:133](), [tests/postgres/postgres_integration_test.go:150-160]()

---

## Key Test Functions

The framework exposes several core functions to manage and run integration tests on tools.

| Function | Purpose | Location (start lines) |
| ------------- | ----------- | ----------------------------- |
| `RunToolGetTest(t *testing.T)` | Tests retrieving tool metadata via GET API. | [tests/tool.go:43-88]() |
| `RunToolInvokeTest(t *testing.T, select1Want string, options ...InvokeTestOption)` | Runs a comprehensive suite of tool invoke tests including parameter, auth, failure cases. | [tests/tool.go:231-258]() |
| `RunToolInvokeParametersTest(t *testing.T, name string, params []byte, simpleWant string)` | Helper for invoking tools with specific parameters and validating output. | [tests/tool.go:182-229]() |
| `RunMCPToolCallMethod(t *testing.T, mcpMyFailToolWant, mcpSelect1Want string)` | Executes MCP JSON-RPC `tools/call` requests and checks responses. | [tests/tool.go:413-488]() |
| `RunExecuteSqlToolInvokeTest(t *testing.T, createTableStatement, wantResult string)` | Runs tests for SQL execute tools that perform ad-hoc SQL operations. | [tests/tool.go:616-633]() |
| `RunToolInvokeWithTemplateParameters(t *testing.T, tableName string)` | Tests tools that rely on templated parameters for SQL generation. | [tests/tool.go:736-769]() |
| `RunSemanticSearchToolInvokeTest(t *testing.T, insertStmt, searchStmt, wantResult string)` | Validates vector-based semantic search tools using embeddings. | [tests/tool.go:812-857]() |

### Dispatching Requests

- `RunRequest` sends HTTP requests with specified method, url, headers, and body, used by most invoke tests.
- `RunMCPToolCallMethod` builds and sends MCP protocol compliant JSON-RPC requests to test JSON-RPC backend integration.

---

## Authentication Helpers

The framework tests authentication flows primarily using Google OIDC tokens.

- **`GetGoogleIdToken(t *testing.T) (string, error)`**  
  Retrieves a valid Google ID token for authentication headers in tests from environment or local credentials.

- Shared constant **`ClientId`** used for validating Google OIDC client ID reference.

### Authentication Flow in Tests

```mermaid
sequenceDiagram
    participant Test as "Integration Test"
    participant GoogleOIDC as "Google OIDC Provider"
    participant Server as "Toolbox Server API"

    Test->>GoogleOIDC: GetGoogleIdToken()
    GoogleOIDC-->>Test: idToken (JWT)
    Test->>Server: POST /api/tool/{tool}/invoke (Header: my-google-auth_token=idToken)
    Server->>Server: internal/auth/google.Authenticate()
    Server-->>Test: 200 OK + Tool Result
```

This sequence captures the retrieval of an ID token by the test framework and its use in authorized tool invocation, exercising the server's auth middleware.

**Sources:** [tests/tool.go:252-253](), [tests/common.go:45-50](), (implied auth.go details)

---

## Database Integration Patterns

Integration test suites for each database type adhere to a well-defined pattern enabling consistency and test isolation.

### Common Workflow

1. **Environment Variable Checks**  
   Validate required environment vars for connection info, e.g., `POSTGRES_HOST`, `SPANNER_PROJECT`, `MYSQL_DATABASE` [e.g. tests/postgres/postgres_integration_test.go:43-65](), [tests/spanner/spanner_integration_test.go:48-64]().

2. **Data and Table Setup**  
   Create uniquely named tables with UUID suffixes and populate with test data using helper methods like `SetupPostgresSQLTable`, `SetupMySQLTable`, `setupSpannerTable` [tests/postgres/postgres_integration_test.go:97-117](), [tests/mysql/mysql_integration_test.go:99-101]().

3. **Config Generation and Enhancement**  
   Use `GetToolsConfig` to build tools.yaml structure with proper source and tools. Enhance with SQL execute tools, template param tools, and prebuilt tools [tests/postgres/postgres_integration_test.go:134-153](), [tests/common.go:39-218]().

4. **Server Start and Wait**  
   Call `StartCmd` to spawn server process and `WaitForString` for readiness [tests/postgres/postgres_integration_test.go:159-171]().

5. **Run Core Tests**  
   Execute canonical tests: tool GET, tool INVOKE, MCP tool call, ExecuteSQL, template param tools [tests/postgres/postgres_integration_test.go:176-182]().

6. **Run Backend-Specific Tests**  
   Run additional backend-specific tests like `RunPostgresListTablesTest`, `RunMySQLListActiveQueriesTest` [various integration tests].

7. **Cleanup**  
   Use `t.Cleanup()` to register table/data cleanup on test exit to maintain isolation [tests/postgres/postgres_integration_test.go:125-127]().

### Supported Backends

| Backend | Setup Helper | Connection Init Function |
|---------|--------------|--------------------------|
| Postgres | `SetupPostgresSQLTable` | `initPostgresConnectionPool` |
| AlloyDB Postgres | `SetupPostgresSQLTable` | `initAlloyDBPgConnectionPool` |
| Spanner | `setupSpannerTable` | `initSpannerClients` |
| MySQL | `SetupMySQLTable` | `initMySQLConnectionPool` |
| MSSQL | `SetupMsSQLTable` | `initMSSQLConnection` |
| Bigtable | Uses Bigtable AdminClient and data utilities | N/A (gRPC clients) |
| Cloud SQL variants | Similar to above with Cloud SQL connectors | N/A (specific connection init functions) |

### MongoDB Additional Testing

MongoDB tests include special helpers to test various CRUD operations:

- `runToolDeleteInvokeTest` - for delete-one and delete-many tools
- `runToolInsertInvokeTest` - for insert-one and insert-many tools
- `runToolUpdateInvokeTest` - for update tools

**Sources:**  
[tests/postgres/postgres_integration_test.go:43-182](), [tests/mysql/mysql_integration_test.go:78-147](), [tests/spanner/spanner_integration_test.go:84-184](), [tests/alloydbpg/alloydb_pg_integration_test.go:88-118](), [tests/mongodb/mongodb_integration_test.go:56-137]()

---

## Summary

The Integration Test Framework in `tests/` is a comprehensive, reusable suite enabling robust end-to-end testing of Toolbox servers and their associated tools across multiple backends. The framework abstracts server lifecycle, config generation, HTTP/MCP protocol calls, and assertions, promoting consistent test patterns and facilitating validation of a broad matrix of database sources, tool types, and authentication modes.

---

# Integration Test Framework: Mapping Natural Language to Code Entities

This diagram emphasizes the relationship between the test system's conceptual names/systems and their concrete code-level helpers.

```mermaid
graph TD
    NL1["Tool GET Test"] -->|calls| F1[RunToolGetTest()]
    NL2["Tool Invoke Test"] -->|calls| F2[RunToolInvokeTest()]
    NL3["MCP Tool Call"] -->|calls| F3[RunMCPToolCallMethod()]
    NL4["Execute SQL Tool Invoke"] -->|calls| F4[RunExecuteSqlToolInvokeTest()]
    NL5["Template Param Tool Test"] -->|calls| F5[RunToolInvokeWithTemplateParameters()]
    NL6["Semantic Search Tool Test"] -->|calls| F6[RunSemanticSearchToolInvokeTest()]

    subgraph "tests/tool.go"
        F1
        F2
        F3
        F4
        F5
        F6
    end

    SF1["Dynamic Configs"]
    SF2["Server Lifecycle Helpers"]

    SF1 -->|generated by| G1[GetToolsConfig()]
    SF1 --> G2[AddExecuteSqlConfig()]
    SF1 --> G3[AddTemplateParamConfig()]
    SF1 --> G4[AddPostgresPrebuiltConfig()]

    SF2 -->|functions| S1[StartCmd()]
    SF2 -->|functions| S2[WaitForString()]
    SF2 -->|functions| R1[RunRequest()]

    subgraph "tests/common.go"
        G1
        G2
        G3
        G4
    end

    subgraph "tests/server.go"
        S1
        S2
        R1
    end

    F1 --> R1
    F2 --> R1
    F3 -->|calls MCP JSON-RPC| MCP[jsonrpc.Request calls]

    style NL1 fill:#eee
    style NL2 fill:#eee
    style NL3 fill:#eee
    style NL4 fill:#eee
    style NL5 fill:#eee
    style NL6 fill:#eee
```

---

# Integration Test Framework: Server Lifecycle and Invocation Flow

```mermaid
sequenceDiagram
    participant TestRunner as "Integration Test Runner"
    participant StartCmd as "StartCmd()"
    participant ServerProc as "Toolbox Server Process"
    participant HttpClient as "HTTP Client (RunRequest)"
    participant JsonRpcClient as "MCP JSON-RPC Client"
    participant ServerAPI as "Toolbox HTTP Handlers / MCP Handler"

    TestRunner->>StartCmd: Start server subprocess with config
    StartCmd-->>ServerProc: Spawn process and return handles
    ServerProc->>TestRunner: Output "Server ready to serve"
    TestRunner->>HttpClient: Send HTTP GET/POST /api/tool/ endpoints
    ServerAPI->>ServerAPI: Handle request, invoke tool logic
    ServerAPI-->>HttpClient: Respond with JSON
    HttpClient-->>TestRunner: Returns response body

    TestRunner->>JsonRpcClient: Send MCP JSON-RPC tools/call
    ServerAPI->>ServerAPI: Handle MCP JSON-RPC call
    ServerAPI-->>JsonRpcClient: Return MCP JSON-RPC response
    JsonRpcClient-->>TestRunner: Returns parsed result

    TestRunner->>TestRunner: Compare responses with expected output
```

This shows how the testing framework starts the server, waits for readiness, performs tool invocations via both REST and MCP JSON-RPC, and verifies results.

---

# References

- `tests/tool.go` [lines:43-250, 413-488, 616-857]()
- `tests/common.go` [lines:39-218]()
- `tests/server.go` [lines:134-138, 201-224]()
- `tests/postgres/postgres_integration_test.go` [lines:43-186]()
- `tests/mysql/mysql_integration_test.go` [lines:78-150]()
- `tests/spanner/spanner_integration_test.go` [lines:48-176]()
- `tests/alloydbpg/alloydb_pg_integration_test.go` [lines:88-175]()
- `tests/mongodb/mongodb_integration_test.go` (not listed fully)
- `tests/auth.go` (not shown but referenced)

---

This concludes the detailed documentation for the MCP Toolbox Integration Test Framework.

---

# Page: Database-Specific Integration Tests

# Database-Specific Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/integrations/bigquery/tools/bigquery-analyze-contribution.md](docs/en/integrations/bigquery/tools/bigquery-analyze-contribution.md)
- [docs/en/integrations/bigquery/tools/bigquery-execute-sql.md](docs/en/integrations/bigquery/tools/bigquery-execute-sql.md)
- [docs/en/integrations/bigquery/tools/bigquery-forecast.md](docs/en/integrations/bigquery/tools/bigquery-forecast.md)
- [docs/en/integrations/looker/tools/looker-get-dimensions.md](docs/en/integrations/looker/tools/looker-get-dimensions.md)
- [docs/en/integrations/looker/tools/looker-get-filters.md](docs/en/integrations/looker/tools/looker-get-filters.md)
- [docs/en/integrations/looker/tools/looker-get-measures.md](docs/en/integrations/looker/tools/looker-get-measures.md)
- [docs/en/integrations/looker/tools/looker-get-parameters.md](docs/en/integrations/looker/tools/looker-get-parameters.md)
- [docs/en/integrations/looker/tools/looker-query-sql.md](docs/en/integrations/looker/tools/looker-query-sql.md)
- [docs/en/integrations/looker/tools/looker-query-url.md](docs/en/integrations/looker/tools/looker-query-url.md)
- [docs/en/integrations/looker/tools/looker-query.md](docs/en/integrations/looker/tools/looker-query.md)
- [internal/embeddingmodels/embeddingmodels.go](internal/embeddingmodels/embeddingmodels.go)
- [internal/embeddingmodels/embeddingmodels_test.go](internal/embeddingmodels/embeddingmodels_test.go)
- [internal/prebuiltconfigs/tools/alloydb-postgres-observability.yaml](internal/prebuiltconfigs/tools/alloydb-postgres-observability.yaml)
- [internal/prebuiltconfigs/tools/clickhouse.yaml](internal/prebuiltconfigs/tools/clickhouse.yaml)
- [internal/prebuiltconfigs/tools/looker.yaml](internal/prebuiltconfigs/tools/looker.yaml)
- [internal/prebuiltconfigs/tools/serverless-spark.yaml](internal/prebuiltconfigs/tools/serverless-spark.yaml)
- [internal/sources/bigtable/bigtable.go](internal/sources/bigtable/bigtable.go)
- [internal/sources/bigtable/bigtable_test.go](internal/sources/bigtable/bigtable_test.go)
- [internal/sources/cassandra/cassandra.go](internal/sources/cassandra/cassandra.go)
- [internal/sources/clickhouse/clickhouse.go](internal/sources/clickhouse/clickhouse.go)
- [internal/sources/serverlessspark/serverlessspark.go](internal/sources/serverlessspark/serverlessspark.go)
- [internal/sources/serverlessspark/url.go](internal/sources/serverlessspark/url.go)
- [internal/sources/serverlessspark/url_test.go](internal/sources/serverlessspark/url_test.go)
- [internal/sources/snowflake/snowflake.go](internal/sources/snowflake/snowflake.go)
- [internal/tools/bigquery/bigqueryanalyzecontribution/bigqueryanalyzecontribution.go](internal/tools/bigquery/bigqueryanalyzecontribution/bigqueryanalyzecontribution.go)
- [internal/tools/bigquery/bigqueryanalyzecontribution/bigqueryanalyzecontribution_test.go](internal/tools/bigquery/bigqueryanalyzecontribution/bigqueryanalyzecontribution_test.go)
- [internal/tools/bigquery/bigquerycommon/mock_source.go](internal/tools/bigquery/bigquerycommon/mock_source.go)
- [internal/tools/bigquery/bigquerycommon/table_name_parser.go](internal/tools/bigquery/bigquerycommon/table_name_parser.go)
- [internal/tools/bigquery/bigquerycommon/table_name_parser_test.go](internal/tools/bigquery/bigquerycommon/table_name_parser_test.go)
- [internal/tools/bigquery/bigquerycommon/util.go](internal/tools/bigquery/bigquerycommon/util.go)
- [internal/tools/bigquery/bigquerycommon/util_test.go](internal/tools/bigquery/bigquerycommon/util_test.go)
- [internal/tools/bigquery/bigquerycommon/validators_test.go](internal/tools/bigquery/bigquerycommon/validators_test.go)
- [internal/tools/bigquery/bigqueryexecutesql/bigqueryexecutesql.go](internal/tools/bigquery/bigqueryexecutesql/bigqueryexecutesql.go)
- [internal/tools/bigquery/bigqueryexecutesql/bigqueryexecutesql_test.go](internal/tools/bigquery/bigqueryexecutesql/bigqueryexecutesql_test.go)
- [internal/tools/bigquery/bigqueryforecast/bigqueryforecast.go](internal/tools/bigquery/bigqueryforecast/bigqueryforecast.go)
- [internal/tools/bigquery/bigqueryforecast/bigqueryforecast_test.go](internal/tools/bigquery/bigqueryforecast/bigqueryforecast_test.go)
- [internal/tools/bigquery/bigquerysql/bigquerysql.go](internal/tools/bigquery/bigquerysql/bigquerysql.go)
- [internal/tools/cassandra/cassandracql/cassandracql.go](internal/tools/cassandra/cassandracql/cassandracql.go)
- [internal/tools/cassandra/cassandracql/cassandracql_test.go](internal/tools/cassandra/cassandracql/cassandracql_test.go)
- [internal/tools/clickhouse/clickhouseexecutesql/clickhouseexecutesql.go](internal/tools/clickhouse/clickhouseexecutesql/clickhouseexecutesql.go)
- [internal/tools/clickhouse/clickhouseexecutesql/clickhouseexecutesql_test.go](internal/tools/clickhouse/clickhouseexecutesql/clickhouseexecutesql_test.go)
- [internal/tools/clickhouse/clickhouselistdatabases/clickhouselistdatabases.go](internal/tools/clickhouse/clickhouselistdatabases/clickhouselistdatabases.go)
- [internal/tools/clickhouse/clickhouselistdatabases/clickhouselistdatabases_test.go](internal/tools/clickhouse/clickhouselistdatabases/clickhouselistdatabases_test.go)
- [internal/tools/clickhouse/clickhouselisttables/clickhouselisttables.go](internal/tools/clickhouse/clickhouselisttables/clickhouselisttables.go)
- [internal/tools/clickhouse/clickhouselisttables/clickhouselisttables_test.go](internal/tools/clickhouse/clickhouselisttables/clickhouselisttables_test.go)
- [internal/tools/clickhouse/clickhousesql/clickhousesql.go](internal/tools/clickhouse/clickhousesql/clickhousesql.go)
- [internal/tools/clickhouse/clickhousesql/clickhousesql_test.go](internal/tools/clickhouse/clickhousesql/clickhousesql_test.go)
- [internal/tools/looker/lookercommon/lookercommon.go](internal/tools/looker/lookercommon/lookercommon.go)
- [internal/tools/looker/lookercommon/lookercommon_test.go](internal/tools/looker/lookercommon/lookercommon_test.go)
- [internal/tools/serverlessspark/serverlesssparkcancelbatch/serverlesssparkcancelbatch.go](internal/tools/serverlessspark/serverlesssparkcancelbatch/serverlesssparkcancelbatch.go)
- [internal/tools/serverlessspark/serverlesssparklistbatches/serverlesssparklistbatches.go](internal/tools/serverlessspark/serverlesssparklistbatches/serverlesssparklistbatches.go)
- [tests/alloydbpg/alloydb_pg_integration_test.go](tests/alloydbpg/alloydb_pg_integration_test.go)
- [tests/bigquery/bigquery_integration_test.go](tests/bigquery/bigquery_integration_test.go)
- [tests/bigtable/bigtable_integration_test.go](tests/bigtable/bigtable_integration_test.go)
- [tests/cassandra/cassandra_integration_test.go](tests/cassandra/cassandra_integration_test.go)
- [tests/clickhouse/clickhouse_integration_test.go](tests/clickhouse/clickhouse_integration_test.go)
- [tests/cloudhealthcare/cloud_healthcare_integration_test.go](tests/cloudhealthcare/cloud_healthcare_integration_test.go)
- [tests/cloudloggingadmin/cloud_logging_admin_helpers_test.go](tests/cloudloggingadmin/cloud_logging_admin_helpers_test.go)
- [tests/cloudloggingadmin/cloud_logging_admin_integration_test.go](tests/cloudloggingadmin/cloud_logging_admin_integration_test.go)
- [tests/cloudsqlmssql/cloud_sql_mssql_integration_test.go](tests/cloudsqlmssql/cloud_sql_mssql_integration_test.go)
- [tests/cloudsqlmysql/cloud_sql_mysql_integration_test.go](tests/cloudsqlmysql/cloud_sql_mysql_integration_test.go)
- [tests/cloudsqlpg/cloud_sql_pg_integration_test.go](tests/cloudsqlpg/cloud_sql_pg_integration_test.go)
- [tests/common.go](tests/common.go)
- [tests/couchbase/couchbase_integration_test.go](tests/couchbase/couchbase_integration_test.go)
- [tests/dataproc/dataproc_integration_test.go](tests/dataproc/dataproc_integration_test.go)
- [tests/looker/looker_integration_test.go](tests/looker/looker_integration_test.go)
- [tests/mindsdb/mindsdb_integration_test.go](tests/mindsdb/mindsdb_integration_test.go)
- [tests/mssql/mssql_integration_test.go](tests/mssql/mssql_integration_test.go)
- [tests/mysql/mysql_integration_test.go](tests/mysql/mysql_integration_test.go)
- [tests/postgres/postgres_integration_test.go](tests/postgres/postgres_integration_test.go)
- [tests/serverlessspark/serverless_spark_integration_test.go](tests/serverlessspark/serverless_spark_integration_test.go)
- [tests/snowflake/snowflake_integration_test.go](tests/snowflake/snowflake_integration_test.go)
- [tests/spanner/spanner_integration_test.go](tests/spanner/spanner_integration_test.go)
- [tests/sqlite/sqlite_integration_test.go](tests/sqlite/sqlite_integration_test.go)
- [tests/tool.go](tests/tool.go)

</details>



The MCP Toolbox employs a comprehensive suite of database-specific integration tests to validate the functionality and interoperability of Source and Tool components across a wide range of database backends and cloud services. These integration suites verify the full end-to-end lifecycle: from establishing connections, seeding data, configuring tools with environment-specific parameters, invoking tools through API calls, and validating responses against expectations.

This page details the implementation and environment requirements for per-database integration tests spanning popular relational databases, cloud-native data platforms, NoSQL and graph databases, search and analytics services, and specialized Google Cloud services.

---

## Test Infrastructure Overview

Integration tests reside primarily in the `tests/` directory, with each database or service family having a dedicated sub-package, for example:

- Relational: `postgres/`, `mysql/`, `mssql/`, `oracle/`, `sqlite/`
- Cloud Databases: `bigquery/`, `spanner/`, `bigtable/`, `cloudsqlpg/`, `cloudsqlmysql/`, `alloydbpg/`
- NoSQL & Graph: `mongodb/`, `neo4j/`, `redis/`, `cassandra/`, `couchbase/`, `dgraph/`
- Analytics & Search: `elasticsearch/`, `clickhouse/`, `looker/`, `serverlessspark/`
- Google Cloud Services: `dataplex/`, `cloudhealthcare/`, `cloudloggingadmin/`, `cloudstorage/`

### Shared Test Helpers

The shared testing framework centers largely around:
- `tests/tool.go` — Implements generic helpers like `RunToolGetTest`, `RunToolInvokeTest`, `RunExecuteSqlToolInvokeTest`, and options for detailed invocation testing.
- `tests/common.go` — Provides configuration builders for tools and sources, standard parameterized tool setup, and helper functions for table creation and teardown.
- `tests/mcp_tool.go`, `tests/option.go` — Contain MCP-specific test invocation utilities.
- `tests/server.go` — Manages the server lifecycle and command execution for tests.

These helpers yield a consistent integration test approach:
1. Generate unique resource names using UUIDs to isolate parallel test runs.
2. Validate required environment variables are present, failing early if not set.
3. Provision database objects (tables, datasets, graphs, or collections) and seed with test data.
4. Generate a dynamic `tools.yaml` configuration reflecting the source under test, tool definitions (SQL or API calls), authentication services, and optionally, semantic search or template param configurations.
5. Start the MCP Toolbox server binary with this configuration.
6. Perform HTTP or MCP protocol calls against tool endpoints, including get, invoke, and direct MCP method calls.
7. Assert results against expected JSON strings or regex matches.
8. Clean up all temporary database objects regardless of test success or failure.

### Data Flow Diagram

The following sequence diagram describes the typical data flow for a database-specific integration test:

```mermaid
sequenceDiagram
    participant Test as "Integration Test Suite (e.g. postgres_integration_test.go)"
    participant Cmd as "tests.StartCmd (Server Launcher)"
    participant Server as "MCP Toolbox Server (mcp-toolbox serve)"
    participant DB as "Target Database or Service"

    Test->>DB: Seed Database (CREATE TABLE, INSERT)
    Test->>Cmd: Generate tools.yaml and Config Files
    Cmd->>Server: Start Server Process with --config
    Server->>DB: Initialize Connection Pools and Clients (Source.Initialize)
    Test->>Server: HTTP POST /api/tool/{name}/invoke or MCP call
    Server->>DB: Execute Statement or API Call (Tool.Invoke)
    DB-->>Server: Return Query Results or API Response
    Server-->>Test: Return JSON Response
    Test->>Test: Assert Response Matches Expected Patterns
    Test->>DB: Cleanup (DROP TABLE, DELETE DATA)
```

---

## Relational Database Integration Tests

### PostgreSQL Family

The PostgreSQL-related integration tests cover `postgres`, `alloydb-postgres`, `cloud-sql-postgres` with largely shared data models and tooling verification. Core features tested include:

- Environment variables such as `POSTGRES_DATABASE`, `POSTGRES_USER`, `POSTGRES_PASS`, plus host/port or instance identifiers for cloud environments [tests/postgres/postgres_integration_test.go:36-65](), [tests/alloydbpg/alloydb_pg_integration_test.go:36-74](), [tests/cloudsqlpg/cloud_sql_pg_integration_test.go:35-70]().

- Test containers are used for local ephemeral databases (e.g., `pgvector/pgvector:pg16`) for isolated testing with pgvector extensions for semantic search [tests/postgres/postgres_integration_test.go:83-110](), [tests/tool.go:100-130]().

- Tables for parameterized tool validation include seeded rows of test users with IDs and names to verify parameter binding (int, string, and array) and query correctness.

- Configuration generation for tools includes:
  - Parameterized `postgres-sql` query tools with templated SQL statements.
  - `postgres-execute-sql` tools for direct SQL execution.
  - Prebuilt tools for introspecting database metadata (`postgres-list-tables`, `postgres-list-schemas`).
  - Semantic search vector table and query tools using pgvector [tests/common.go:140-178]().

- Cleanup procedures drop all temporary tables using UUID suffixed names ensuring no test pollution.

Example invocation tests use helper functions:
- `RunToolInvokeTest` — exercises /api tool invoke endpoints.
- `RunMCPToolCallMethod` — exercises MCP JSON-RPC calls for tools.
- `RunExecuteSqlToolInvokeTest` — tests SQL execution tool invocations.

### MySQL Family

MySQL and MariaDB integration tests similarly verify connection establishment, parameterized query execution, metadata querying, and query plan analysis:

- Connection parameters controlled via environment variables (`MYSQL_USER`, etc).
- Tests verify introspection with `RunMySQLListTablesTest`, active query listings, and fragmentation analysis.
- Query plans are validated through extracted EXPLAIN outputs [tests/mysql/mysql_integration_test.go:142-150]().

---

## Cloud-Native Databases

### BigQuery

BigQuery integration tests include extensive validations for the cloud-specific features:

- Requires `BIGQUERY_PROJECT` environment variable [tests/bigquery/bigquery_integration_test.go:46-60]().

- Uses Google Cloud client libraries and OAuth credentials within tests for authenticating queries.

- Dynamic creation of BigQuery datasets and tables with unique UUID-based names.

- Tools tested include:
  - `bigquery-sql` for query execution.
  - `bigquery-execute-sql` with dry-run and write-mode validations.
  - Forecasting (`bigquery-forecast`), contribution analysis (`bigquery-analyze-contribution`).
  - Semantic search via vector table integration.
  - Template parameterized SQL queries [tests/bigquery/bigquery_integration_test.go:76-182]().

- Validates dry-run query metadata, write mode enforcement (blocked, protected), and dataset visibility restrictions [internal/tools/bigquery/bigqueryexecutesql/bigqueryexecutesql.go:110-186](), [internal/tools/bigquery/bigquerysql/bigquerysql.go:120-163]().

### Spanner

Spanner tests similarly ensure environment readiness for GCP Spanner project, instance, and database environment variables [tests/spanner/spanner_integration_test.go:42-64]().

- Uses Spanner Admin API to create/drop tables dynamically.
- Verifies standard parameterized query tools and graph table tools.
- Adds Spanner-specific prebuilt tools (read-only views, listing graphs).
- Semantic search vector table setup and testing included [tests/spanner/spanner_integration_test.go:85-176]().

---

## NoSQL, Graph & Search Integration Tests

### Looker

Looker tests comprehensively cover the Looker SDK integration requiring environment variables for authentication and endpoint:

- `LOOKER_BASE_URL`, `LOOKER_CLIENT_ID`, `LOOKER_CLIENT_SECRET` etc. are mandatory [tests/looker/looker_integration_test.go:40-74]().

- Configures sources and a rich suite of tools for:
  - Fetching models, explores, dimensions, measures, filters, parameters.
  - Query execution modes to generate SQL or direct results.
  - Look and dashboard management and creation.
  - Health Pulse and Vacuum tools checking Looker system health [internal/prebuiltconfigs/tools/looker.yaml]().

- The toolkit leverages `lookercommon` utility functions for extracting field properties and parameter construction.
- Tests involve invoking various named tools and asserting successful response [tests/looker/looker_integration_test.go:75-200]().

### Other Databases and Services

Integration tests for these key systems are present and follow analogous patterns:

| Database / Service     | Highlights / Notes                                                                      |
|-----------------------|----------------------------------------------------------------------------------------|
| MongoDB               | CRUD and aggregate queries; authentication and connection string environment checking   |
| Neo4j                 | Cypher queries, graph metadata, and health diagnostics                                |
| Redis                 | Command invocation tests, authentication, and param binding                           |
| Cassandra             | CQL query execution, read consistency modes                                           |
| ClickHouse            | SQL query, list databases/tables tools                                               |
| Oracle                | Connection and basic SQL execution tests                                             |
| SQLite                | Local file-based tests with temporary DB files                                       |
| Dataplex              | Catalog search, data governance tools, handling of long-running operations            |
| Serverless Spark      | Batch job lifecycle tests, asynchronous management                                   |
| Elasticsearch         | Index query, search, and aggregation tools                                          |
| Couchbase             | Document and query operations                                                       |
| Dgraph                | Graph query and mutation tests                                                      |
| Cloud Healthcare      | FHIR interaction tests, dataset operations                                          |
| Cloud Logging         | Log query, sink management tests                                                   |
| Cloud Storage         | Bucket listing, object queries, and access control                                  |

Testing patterns adapt to each backend's access models and APIs, especially managing authentication, environment variable requirements, and resource cleanup.

---

## Environment Variable & Data Seeding Requirements

Each integration test suite mandates specific environment variables to locate and authenticate against resources. For example:

| Source Type                 | Required Environment Variables                                   |
|-----------------------------|-----------------------------------------------------------------|
| BigQuery                    | `BIGQUERY_PROJECT`                                              |
| PostgreSQL (cloud & local)  | `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_USER`, `POSTGRES_PASS`, `POSTGRES_DATABASE` |
| AlloyDB Postgres            | `ALLOYDB_POSTGRES_PROJECT`, `ALLOYDB_POSTGRES_REGION`, `ALLOYDB_POSTGRES_CLUSTER`, `ALLOYDB_POSTGRES_INSTANCE`, `ALLOYDB_POSTGRES_DATABASE`, `ALLOYDB_POSTGRES_USER`, `ALLOYDB_POSTGRES_PASSWORD` |
| Cloud SQL PostgreSQL        | `CLOUD_SQL_POSTGRES_PROJECT`, `CLOUD_SQL_POSTGRES_REGION`, `CLOUD_SQL_POSTGRES_INSTANCE`, `CLOUD_SQL_POSTGRES_DATABASE`, `CLOUD_SQL_POSTGRES_USER`, `CLOUD_SQL_POSTGRES_PASS` |
| Spanner                    | `SPANNER_PROJECT`, `SPANNER_INSTANCE`, `SPANNER_DATABASE`       |
| Looker                      | `LOOKER_BASE_URL`, `LOOKER_CLIENT_ID`, `LOOKER_CLIENT_SECRET`, `LOOKER_VERIFY_SSL`, `LOOKER_PROJECT`, `LOOKER_LOCATION` |
| MySQL                      | `MYSQL_USER`, `MYSQL_PASS`, `MYSQL_DATABASE`, `MYSQL_HOST`, `MYSQL_PORT` |
| Dataplex                   | `DATAPLEX_PROJECT`                                               |

Standard test data includes rows with IDs and names (e.g., "Alice", "Sid") to verify parameter binding, SQL execution, and response parsing. Semantic search tests insert vector embeddings in specialized vector tables for similarity search validation.

---

## Code Entity Mapping Diagrams

These diagrams visualize the mappings between natural language integration test concepts and the core code entities (functions, types, and files) that implement them.

### Relational Database Integration Tests to Code Entities

```mermaid
graph LR
    subgraph "Test Suites"
        PGTest["tests/postgres/postgres_integration_test.go:TestPostgres"]
        AlloyTest["tests/alloydbpg/alloydb_pg_integration_test.go:TestAlloyDBPgToolEndpoints"]
        CloudSQLPgTest["tests/cloudsqlpg/cloud_sql_pg_integration_test.go:TestCloudSQLPgSimpleToolEndpoints"]
        RunInvoke["tests/tool.go:RunToolInvokeTest"]
        RunMCPCall["tests/tool.go:RunMCPToolCallMethod"]
    end

    subgraph "Code Entities"
        PGConfig["internal/sources/postgres.go:PostgresSourceConfig"]
        PGTool["internal/tools/bigquerysql/bigquerysql.go:Tool"]
        AlloyConfig["internal/sources/alloydbpg.go:AlloyDBPGSourceConfig"]
        CloudSQLPgConfig["internal/sources/cloudsqlpg.go:CloudSQLPgSourceConfig"]
        TestHelper["tests/common.go:GetToolsConfig"]
    end

    PGTest --> PGConfig
    PGTest --> PGTool
    AlloyTest --> AlloyConfig
    AlloyTest --> PGTool
    CloudSQLPgTest --> CloudSQLPgConfig
    CloudSQLPgTest --> PGTool
    RunInvoke --> PGTool
    RunMCPCall --> PGTool
```

### BigQuery Integration Test to Source and Tool Entities

```mermaid
graph LR
    subgraph "BigQuery Test Suite"
        BQTest["tests/bigquery/bigquery_integration_test.go:TestBigQueryToolEndpoints"]
        RunInvoke["tests/tool.go:RunToolInvokeTest"]
        RunTemplateParam["tests/tool.go:RunToolInvokeWithTemplateParameters"]
    end

    subgraph "BigQuery Source & Tools"
        BQSourceCfg["internal/sources/bigquery/bigquery.go:Config"]
        BQSQLTool["internal/tools/bigquery/bigquerysql/bigquerysql.go:Tool"]
        BQExecTool["internal/tools/bigquery/bigqueryexecutesql/bigqueryexecutesql.go:Tool"]
        BQForecastTool["internal/tools/bigquery/bigqueryforecast/bigqueryforecast.go:Tool"]
        BQAnalyzeTool["internal/tools/bigquery/bigqueryanalyzecontribution/bigqueryanalyzecontribution.go:Tool"]
    end

    BQTest --> BQSourceCfg
    BQTest --> BQSQLTool
    BQTest --> BQExecTool
    BQTest --> BQForecastTool
    BQTest --> BQAnalyzeTool
    RunInvoke --> BQSQLTool
    RunTemplateParam --> BQSQLTool
```

---

## Summary

The MCP Toolbox's database-specific integration tests are essential for validating correct implementations of the Source and Tool interfaces against a variety of real-world databases and services. They employ dynamic configuration and environment variable-driven connectivity, data seeding, and cleanup mechanisms to provide reliable automated test coverage.

The shared framework in `tests/tool.go` and `tests/common.go` ensures consistent test execution patterns across technologies, while individual suites tailor configuration and test data for service-specific features and authentication requirements.

---

Sources:  
- [tests/tool.go:1-237](), [tests/common.go:1-218]()  
- [tests/postgres/postgres_integration_test.go:35-186]()  
- [tests/alloydbpg/alloydb_pg_integration_test.go:35-175]()  
- [tests/cloudsqlpg/cloud_sql_pg_integration_test.go:34-175]()  
- [tests/bigquery/bigquery_integration_test.go:43-182]()  
- [tests/spanner/spanner_integration_test.go:39-176]()  
- [tests/looker/looker_integration_test.go:39-198]()  
- [internal/prebuiltconfigs/tools/looker.yaml:1-149]()  
- [internal/tools/bigquery/bigqueryexecutesql/bigqueryexecutesql.go:1-189]()  
- [internal/tools/bigquery/bigquerysql/bigquerysql.go:1-164]()

---

# Page: CI/CD & Release Pipeline

# CI/CD & Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/continuous.release.cloudbuild.yaml](.ci/continuous.release.cloudbuild.yaml)
- [.ci/generate_release_table.sh](.ci/generate_release_table.sh)
- [.ci/npm_retry.cloudbuild.yaml](.ci/npm_retry.cloudbuild.yaml)
- [.ci/publish_pypi_to_ar.sh](.ci/publish_pypi_to_ar.sh)
- [.ci/pypi_retry.cloudbuild.yaml](.ci/pypi_retry.cloudbuild.yaml)
- [.ci/trigger_exit_gate.sh](.ci/trigger_exit_gate.sh)
- [.ci/versioned.release.cloudbuild.yaml](.ci/versioned.release.cloudbuild.yaml)
- [.github/release-please.yml](.github/release-please.yml)
- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [.github/workflows/sync-labels.yaml](.github/workflows/sync-labels.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/tests_fallback.yaml](.github/workflows/tests_fallback.yaml)
- [Dockerfile](Dockerfile)
- [npm/server-darwin-arm64/scripts/downloadBinary.js](npm/server-darwin-arm64/scripts/downloadBinary.js)
- [npm/server-darwin-x64/scripts/downloadBinary.js](npm/server-darwin-x64/scripts/downloadBinary.js)
- [npm/server-linux-x64/scripts/downloadBinary.js](npm/server-linux-x64/scripts/downloadBinary.js)
- [npm/server-win32-arm64/README.md](npm/server-win32-arm64/README.md)
- [npm/server-win32-arm64/scripts/downloadBinary.js](npm/server-win32-arm64/scripts/downloadBinary.js)
- [npm/server-win32-x64/scripts/downloadBinary.js](npm/server-win32-x64/scripts/downloadBinary.js)
- [npm/server/bin/run.js](npm/server/bin/run.js)
- [pypi/setup.py](pypi/setup.py)
- [pypi/tests/__init__.py](pypi/tests/__init__.py)
- [pypi/tests/test_main.py](pypi/tests/test_main.py)

</details>



The MCP Toolbox repository employs a comprehensive automated pipeline designed to streamline continuous integration (CI), continuous delivery (CD), and release management. This ensures all code changes are rigorously tested across multiple platforms, built efficiently with cross-compilation techniques, packaged as multi-architecture Docker containers and language-specific distributions, and safely published to registries including the MCP Registry.

This page provides a high-level overview of the key CI/CD components — GitHub Actions workflows, Cloud Build pipelines, cross-platform Docker and binary builds, npm and PyPI distribution, and MCP Registry publication. Detailed technical descriptions and configurations for each area are covered in their respective child pages.

---

## Pipeline Architecture Overview

The end-to-end lifecycle of a change begins as a pull request is submitted, runs through various automated quality checks, moves to main for semantic version release automation, and culminates in multi-platform binaries, container images, and published packages.

### Code to Artifact Lifecycle

```mermaid
graph TD
    PR["Pull Request"] --> LINT["lint.yaml (golangci-lint)"]
    PR --> TEST["tests.yaml (go test -race)"]

    MERGE["Merge to main"] --> RP["release-please-action"]
    RP -->|New Version Tag| CB["versioned.release.cloudbuild.yaml"]

    subgraph "Cloud Build Pipeline"
        ZIG["Zig CC Cross-Compilation"]
        BINARY["go build (ldflags -X commitSha, buildType)"]
        DOCKER["docker buildx (multi-arch)"]
        ZIG --> BINARY
    end

    CB --> DOCKER
    CB --> BINARY

    DOCKER --> AR["Google Artifact Registry (multi-arch Docker)"]
    BINARY --> GS["Google Cloud Storage (signed binaries)"]

    AR -->|Poll Manifest| PUB["publish-mcp.yml GitHub Actions"]
    PUB -->|mcp-publisher login github-oidc| REG["MCP Registry"]

    style PR stroke-dasharray: 5 5
```

This diagram shows the transition from GitHub Actions CI workflows testing pull requests, through the release automation triggered on main branch merges. The release uses Google Cloud Build pipelines to generate platform-specific Go binaries with Zig-assisted CGO cross-compilation and to produce multi-architecture Docker images using `docker buildx`. Binaries are stored signed in Google Cloud Storage (GCS). Released container images are stored in Artifact Registry.

An additional GitHub Actions workflow listens for new manifests in Artifact Registry and authorizes publication to the MCP Registry via `mcp-publisher` using GitHub OIDC authentication.

**Sources:**  
- [.github/workflows/tests.yaml:15-95]()  
- [.ci/versioned.release.cloudbuild.yaml:14-180]()  
- [.github/workflows/publish-mcp.yml:65-78]()  
  
---

## Continuous Integration (CI) Workflows

The repository employs GitHub Actions workflows to validate all changes early and across supported platforms.

- **Multi-Platform Testing:** The `tests.yaml` workflow runs unit and integration tests on a matrix with `ubuntu-latest`, `macos-latest`, and `windows-latest` runners. It runs tests with `-race` flags and coverage instrumentation, enforcing a minimum coverage threshold of 40% to maintain code quality [.github/workflows/tests.yaml:38-95]().

- **Static Analysis:** The `lint.yaml` workflow runs `go mod tidy` verification and `golangci-lint` to catch style and error-prone code issues before merge [.github/workflows/lint.yaml:48-58]().

- **Documentation and Link Checking:** Separate link checking workflows ensure documentation links remain valid and conformant.

- **Labels and Project Governance:** The `sync-labels.yaml` workflow synchronizes GitHub issue and PR labels based on centralized configuration [.github/workflows/sync-labels.yaml:15-39]().

These workflows run on pull requests and pushes to main, blocking merges on failures.

For an in-depth explanation of all CI workflows including fallback, nightly reports, conformance, and heuristics, see [Continuous Integration Workflows](#10.1).

**Sources:**  
- [.github/workflows/tests.yaml:15-95]()  
- [.github/workflows/lint.yaml:15-58]()  
- [.github/workflows/sync-labels.yaml:1-39]()  

---

## Release & Deployment (CD) Pipeline

Release automation revolves around `release-please` managing semantic version tags based on conventional commits. Upon tagging, Google Cloud Build pipelines orchestrate the following:

### Cross-Compilation & Binary Builds

- **Zig as CGO Compiler:** The pipeline installs Zig for CGO cross-compilation enabling multi-architecture builds on Linux workers targeting Linux amd64/arm64 and darwin arm64 (Apple Silicon) platforms [.ci/versioned.release.cloudbuild.yaml:75-140]().

- **Multi-Architecture Docker Releases:** Using Docker Buildx, the pipeline produces and pushes manifest-aware images for supported platforms (linux/amd64, linux/arm64) tagged with version and optionally `latest` [.ci/versioned.release.cloudbuild.yaml:48-70]().

- **Signed Binary Distribution:** Built binaries for platforms (Linux, macOS arm64/amd64, Windows amd64/arm64) are uploaded to GCS buckets, where they are signed and published for external use [.ci/generate_release_table.sh]().

### Language-Specific Package Releases

- **npm Packages:** Platform-specific Node.js binary packages under `@toolbox-sdk/server` are published to npmjs.org for easy installation.

- **PyPI Packages:** The Python `toolbox-server` package is built as wheels and published to PyPI.

Special retry pipelines `.ci/npm_retry.cloudbuild.yaml` and `.ci/pypi_retry.cloudbuild.yaml` exist to recover npm and PyPI publishes independently if failures occur after Go binaries are successfully uploaded [.ci/npm_retry.cloudbuild.yaml:10-60](), [.ci/pypi_retry.cloudbuild.yaml:20-76]().

### MCP Registry Publication

A dedicated GitHub Actions workflow `publish-mcp.yml` reacts to building artifacts in Artifact Registry and uses `mcp-publisher` with GitHub OIDC login to publish official MCP server images to the MCP Registry. This enables seamless MCP server deployment from official releases [.github/workflows/publish-mcp.yml:65-78]().

For full details, including multi-arch container builds, deployment targets, version tagging, and platform support, see [Release & Deployment Pipeline](#10.2).

**Sources:**  
- [.ci/versioned.release.cloudbuild.yaml:15-180]()  
- [.ci/npm_retry.cloudbuild.yaml:1-60]()  
- [.ci/pypi_retry.cloudbuild.yaml:1-76]()  
- [.github/release-please.yml:1-105]()  
- [.github/workflows/publish-mcp.yml:65-78]()  
- [.ci/generate_release_table.sh:1-94]()  

---

## Documentation Site (Hugo)

Documentation building and deployment is automated via Hugo static site generator with custom configurations:

- **Building:** Hugo builds the documentation with `hugo.toml` and `hugo.cloudflare.toml` to produce site assets and supports search indexing with `pagefind`.

- **Deployment:** The site is deployed to Cloudflare Pages using `peaceiris/actions-gh-pages` GitHub action which publishes to a dedicated deployment branch triggering Cloudflare.

- **Preview & Versioned Docs:** Pull request previews and versioned production documentation deployments are handled by separate GitHub workflows triggered by specific labels and release tags [.github/workflows/docs_preview_build_cf.yaml:31-80](), [.github/workflows/deploy_versioned_docs_to_cf.yaml:15-109]().

For detailed documentation deployment workflows, templates, and tooling, see [Documentation Site (Hugo)](#10.3).

**Sources:**  
- [.github/workflows/docs_preview_build_cf.yaml:30-80]()  
- [.github/workflows/deploy_versioned_docs_to_cf.yaml:15-109]()  

---

# Summary

The MCP Toolbox CI/CD and release pipeline integrates GitHub Actions workflows and Google Cloud Build pipelines to provide:

- Fast feedback loops on PRs via multi-platform testing and linting  
- Comprehensive multi-architecture build pipelines, leveraging Zig for CGO cross-compilation  
- Multi-platform signed binary distribution and Docker multi-arch images  
- npm and PyPI package publishing with retry pipelines  
- Automated MCP Registry publication via secure GitHub OIDC workflows  
- Robust document site building and deployment on Cloudflare Pages  
- Repository governance automation via label syncing  

This modular pipeline allows efficient iteration and trusted releases of the MCP Toolbox server, SDK packages, and tooling.

For technical deep-dives on each sub-component, please refer to:  

- [Continuous Integration Workflows](#10.1)  
- [Release & Deployment Pipeline](#10.2)  
- [Documentation Site (Hugo)](#10.3)  

---

**Sources:**  
- [.github/workflows/tests.yaml]()  
- [.github/workflows/lint.yaml]()  
- [.github/workflows/sync-labels.yaml]()  
- [.ci/versioned.release.cloudbuild.yaml]()  
- [.ci/continuous.release.cloudbuild.yaml]()  
- [.github/release-please.yml]()  
- [.ci/npm_retry.cloudbuild.yaml]()  
- [.ci/pypi_retry.cloudbuild.yaml]()  
- [.github/workflows/publish-mcp.yml]()  
- [.ci/generate_release_table.sh]()  
- [.github/workflows/docs_preview_build_cf.yaml]()  
- [.github/workflows/deploy_versioned_docs_to_cf.yaml]()  
- [Dockerfile]()

---

# Page: Continuous Integration Workflows

# Continuous Integration Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/header-checker-lint.yml](.github/header-checker-lint.yml)
- [.github/renovate.json5](.github/renovate.json5)
- [.github/workflows/cloud_build_failure_reporter.yml](.github/workflows/cloud_build_failure_reporter.yml)
- [.github/workflows/cloudflare_sync.yaml](.github/workflows/cloudflare_sync.yaml)
- [.github/workflows/conformance.yml](.github/workflows/conformance.yml)
- [.github/workflows/deploy_dev_docs_to_cf.yaml](.github/workflows/deploy_dev_docs_to_cf.yaml)
- [.github/workflows/deploy_previous_version_docs_to_cf.yaml](.github/workflows/deploy_previous_version_docs_to_cf.yaml)
- [.github/workflows/deploy_versioned_docs_to_cf.yaml](.github/workflows/deploy_versioned_docs_to_cf.yaml)
- [.github/workflows/docs_lint.yaml](.github/workflows/docs_lint.yaml)
- [.github/workflows/docs_preview_build_cf.yaml](.github/workflows/docs_preview_build_cf.yaml)
- [.github/workflows/docs_preview_clean_cf.yaml](.github/workflows/docs_preview_clean_cf.yaml)
- [.github/workflows/docs_preview_deploy_cf.yaml](.github/workflows/docs_preview_deploy_cf.yaml)
- [.github/workflows/link_checker.yaml](.github/workflows/link_checker.yaml)
- [.github/workflows/link_checker_report.yaml](.github/workflows/link_checker_report.yaml)
- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [.github/workflows/nightly_tier_report.yml](.github/workflows/nightly_tier_report.yml)
- [.github/workflows/sync-labels.yaml](.github/workflows/sync-labels.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/tests_fallback.yaml](.github/workflows/tests_fallback.yaml)
- [.github/workflows/update_release_docs_config.yml](.github/workflows/update_release_docs_config.yml)
- [.hugo/layouts/shortcodes/include.html](.hugo/layouts/shortcodes/include.html)
- [.hugo/layouts/shortcodes/regionInclude.html](.hugo/layouts/shortcodes/regionInclude.html)
- [.lycheeignore](.lycheeignore)
- [internal/tools/looker/lookervalidateproject/lookervalidateproject_test.go](internal/tools/looker/lookervalidateproject/lookervalidateproject_test.go)

</details>



The MCP Toolbox leverages a comprehensive suite of GitHub Actions workflows and related configurations to automate continuous integration, testing, linting, documentation deployment, labeling, and dependency management. These workflows ensure code correctness, maintain documentation health, and streamline team collaboration.

This page details the key CI workflows found primarily in the `.github/workflows` directory as well as associated config files. It explains the purpose and implementation of each, their triggers, key steps, data flows, and related automation.

---

## 1. Unit Testing & Coverage (`tests.yaml`)

The `tests.yaml` workflow forms the backbone of code validation, ensuring the codebase works correctly across multiple platforms with concurrency safety and minimum test coverage.

### Implementation Details

- **Trigger Conditions**: Activated on pushes to `main` and on pull requests affecting code (excluding docs, workflows, markdowns) [.github/workflows/tests.yaml:16-33]().

- **Matrix Strategy**: Runs on a matrix across three operating systems: `macos-latest`, `windows-latest`, and `ubuntu-latest` enabling multi-platform coverage [.github/workflows/tests.yaml:40-44]().

- **Race Detection**: All tests include the `-race` flag to catch race conditions in concurrent Go code [lines 75-76, 81-81]().

- **Package Segmentation**:
  - Core packages are tested with race and coverage analysis separately, excluding large implementation-heavy directories such as `internal/sources`, `internal/tools`, and `internal/prompts` to focus coverage [.github/workflows/tests.yaml:69-75]().
  - Implementation-heavy packages (`internal/sources`, `internal/tools`, `internal/prompts`, `internal/auth`) are tested with race detection but without coverage for efficiency [.github/workflows/tests.yaml:76-76]().

- **Coverage Enforcement**:
  - Coverage threshold of 40% total for code in core packages is enforced on the Linux runner only.
  - Specific boilerplate-heavy files (e.g., `internal/server/config.go`) are excluded from coverage report before evaluation to avoid skew [.github/workflows/tests.yaml:84-95]().

### Coverage Calculation Data Flow

| Step            | Action                                 | Command/Details                                 |
|-----------------|--------------------------------------|------------------------------------------------|
| Exclude File    | Remove `internal/server/config.go`   | `sed -i "/^${ESCAPED_PATH}:/d" coverage.out` [.github/workflows/tests.yaml:86-88]() |
| Calculate Total | Extract total coverage percentage    | `go tool cover -func=coverage.out | grep "total:"` [.github/workflows/tests.yaml:89]() |
| Validate       | Fail job if coverage < 40%            | Bash + `bc -l` numerical comparison [.github/workflows/tests.yaml:92-95]() |

This workflow uses Go modules and Go version pinning via `go.mod`, and caches dependencies implicitly through the `go get .` and `go build` steps.

---

## 2. Static Analysis & Linting (`lint.yaml`)

The `lint.yaml` workflow enforces coding standards and dependency hygiene via static analysis tools.

### Key Features

- **Trigger Conditions**: Runs on all pull requests modifying code files (excluding documentation and workflow yaml files) [.github/workflows/lint.yaml:16-24]().

- **Dependency Hygiene**: Runs `go mod tidy` and checks that the working tree is clean post-run, failing if any module or import changes are needed [.github/workflows/lint.yaml:48-52]().

- **Linter Suite**: Uses `golangci-lint-action` with a 10-minute timeout ensuring linting failures are surfaced [.github/workflows/lint.yaml:54-58]().

- **Concurrency Control**: Uses concurrency group based on workflow name and branch ref to cancel redundant runs on the same branch concurrently [.github/workflows/lint.yaml:32-34]().

---

## 3. Link Verification (`link_checker.yaml` & `link_checker_report.yaml`)

Ensuring documentation link integrity is handled by two related workflows leveraging the `lychee` link checker.

### Incremental Link Checker for PRs (`link_checker.yaml`)

- **Trigger**: Runs on pull requests, scanning only Markdown files changed in the diff against main, enabling fast incremental checks [.github/workflows/link_checker.yaml:16-54]().

- **Cache**: Caches `lychee` link cache directory `.lycheecache` to speed subsequent runs on the same commit [.github/workflows/link_checker.yaml:56-62]().

- **Special Exclusions**: Ignores database-specific URIs like those starting with `neo4j+` or `bolt://` which are unsuitable for HTTP link checking [.github/workflows/link_checker.yaml:75]().

- **Failure Reporting**:
  - Builds a human-readable `full-report.md` with additional guidance on fixing local vs docsite links.
  - Outputs report as GitHub Step Summary and fails the job to enforce fix before merging [.github/workflows/link_checker.yaml:86-104]().

### Periodic Weekly Report (`link_checker_report.yaml`)

- Runs weekly on Mondays to scan core documentation and README files comprehensively.
- Creates GitHub issues on failures with link checker reports for ongoing tracking [.github/workflows/link_checker_report.yaml:17-75]().

---

## 4. Documentation Preview & Deployment

Documentation is built and deployed automatically via several workflows using Hugo and Cloudflare Pages.

### Doc Preview Build (`docs_preview_build_cf.yaml`)

- Triggered on PRs labeled `docs: deploy-preview`.
- Steps include:
  - Checkout code at PR head SHA.
  - Initialize Hugo and Node (with caching of npm deps).
  - Run `hugo` site generation and `pagefind` search index builder.
  - Upload build artifact for deployment [.github/workflows/docs_preview_build_cf.yaml:31-70]().

### Preview Deployment (`docs_preview_deploy_cf.yaml`)

- Triggered on workflow completion or manually.
- Downloads artifact and deploys using Cloudflare Wrangler CLI to PR-specific branch.
- Posts a deployment link comment on the PR to notify contributors [.github/workflows/docs_preview_deploy_cf.yaml:53-118]().

### Versioned Documentation Deployment (`deploy_versioned_docs_to_cf.yaml`)

- Runs on release publish events.
- Checks out code at release tag and generates versioned doc site under subfolders (e.g., `/v0.15.0/`).
- Also updates root docs site for latest version.
- Deploys both versioned and root docs to Cloudflare Pages [.github/workflows/deploy_versioned_docs_to_cf.yaml:20-110]().

### Development Docs Deployment (`deploy_dev_docs_to_cf.yaml`)

- Runs on pushes with doc changes to main branch.
- Builds and deploys development docs to Cloudflare Pages for live site updates [.github/workflows/deploy_dev_docs_to_cf.yaml:21-107]().

### Cloudflare Sync (`cloudflare_sync.yaml`)

- Synchronizes consolidated docs built from prior workflows to Cloudflare Pages main branch.
- Assures only one deploy happens at a time to prevent conflicts [.github/workflows/cloudflare_sync.yaml:14-51]().

---

## 5. Workflow Orchestration & Label Synchronization

To streamline issue and PR triage, workflows automate label syncing and assignment.

### Label Synchronization (`sync-labels.yaml`)

- Keeps GitHub repo labels in sync with `.github/labels.yaml` canonical source.
- Runs on demand or scheduled to keep in alignment [.github/workflows/sync-labels.yaml]().

### Automated Reviewer Assignment

- The `.github/blunderbuss.yml` config maps labels (e.g., `product: bigquery`) to GitHub teams and individual reviewers.
- Combined with label sync, this automates PR owner assignments for faster triage [.github/blunderbuss.yml](), [.github/labels.yaml]().

---

## 6. Dependency Management (Renovate)

The repository uses Renovate bot configured in `.github/renovate.json5` to automate dependency updates while preserving stable semver ranges.

- Groups dependencies by ecosystem (Go, Node, Python, Hugo, GitHub Actions).
- Runs `go mod tidy` after Go module updates.
- Separate update groups for sample directories vs main code [.github/renovate.json5]().
- Semantic commits always use `chore` type.

---

## 7. Additional Maintenance Workflows

- **Cloud Build Failure Reporter** (`cloud_build_failure_reporter.yml`) to alert on CI failures.
- **Nightly Tier Report** (`nightly_tier_report.yml`) that runs conformance tests weekly and creates/upserts GitHub issues based on server tier status [.github/workflows/nightly_tier_report.yml:15-109]().

- **Header Checker** (`header-checker-lint.yml`) validates license headers and formatting in source files.

---

## System Diagrams

### CI Workflow Trigger & Data Flow

```mermaid
graph TD
    subgraph EVENT_SPACE
        PR["Pull Request Created"]
        PUSH["Push to main"]
        RELEASE["Release Published"]
        LABEL["Label: docs: deploy-preview"]
    end

    subgraph WORKFLOWS
        TESTS["tests.yaml"]
        LINT["lint.yaml"]
        LINKCHECK_PR["link_checker.yaml"]
        LINKCHECK_WEEKLY["link_checker_report.yaml"]
        DOCS_PREVIEW_BUILD["docs_preview_build_cf.yaml"]
        DOCS_PREVIEW_DEPLOY["docs_preview_deploy_cf.yaml"]
        DOCS_VERSIONED_DEPLOY["deploy_versioned_docs_to_cf.yaml"]
        DOCS_DEV_DEPLOY["deploy_dev_docs_to_cf.yaml"]
        SYNC_DOCS["cloudflare_sync.yaml"]
    end

    PR -->|Code & Tests| TESTS
    PR -->|Lint| LINT
    PR -->|Markdown changes| LINKCHECK_PR
    PR -->|docs: deploy-preview| DOCS_PREVIEW_BUILD
    
    DOCS_PREVIEW_BUILD --> DOCS_PREVIEW_DEPLOY

    PUSH --> TESTS
    PUSH --> DOCS_DEV_DEPLOY
    PUSH --> LINT

    RELEASE --> DOCS_VERSIONED_DEPLOY

    DOCS_PREVIEW_DEPLOY --> SYNC_DOCS
    DOCS_VERSIONED_DEPLOY --> SYNC_DOCS
    DOCS_DEV_DEPLOY --> SYNC_DOCS

    LINKCHECK_WEEKLY -.->|Scheduled Monday| LINKCHECK_PR
```

### Natural Language Labels to Code Entities & Teams

```mermaid
graph LR
    subgraph "Natural Language Labels"
        ALLOYDB["AlloyDB"]
        BIGQUERY["BigQuery"]
        SPANNER["Spanner"]
    end

    subgraph "GitHub Label Definitions"
        LB_ALLOYDB["product: alloydb"]
        LB_BIGQUERY["product: bigquery"]
        LB_SPANNER["product: spanner"]
    end

    subgraph "Automated Assignment Logic"
        BLUNDERBUSS[".github/blunderbuss.yml"]
    end

    subgraph "GitHub Teams"
        TEAM_ALLOYDB["toolbox-alloydb-team"]
        TEAM_BIGQUERY["toolbox-bigquery-team"]
        TEAM_SPANNER["toolbox-spanner-team"]
    end

    ALLOYDB --> LB_ALLOYDB
    BIGQUERY --> LB_BIGQUERY
    SPANNER --> LB_SPANNER

    LB_ALLOYDB --> BLUNDERBUSS
    LB_BIGQUERY --> BLUNDERBUSS
    LB_SPANNER --> BLUNDERBUSS

    BLUNDERBUSS --> TEAM_ALLOYDB
    BLUNDERBUSS --> TEAM_BIGQUERY
    BLUNDERBUSS --> TEAM_SPANNER
```

---

## Summary Table of Key Workflows

| Workflow File                   | Purpose                                    | Trigger(s)                               | Key Actions/Tools                             |
|--------------------------------|--------------------------------------------|-----------------------------------------|-----------------------------------------------|
| `.github/workflows/tests.yaml` | Unit testing with race detection and coverage enforcement | PR, push to main                         | `go test -race`, coverage report               |
| `.github/workflows/lint.yaml`  | Code style and dependency consistency      | PR                                      | `go mod tidy`, `golangci-lint`                |
| `.github/workflows/link_checker.yaml` | Incremental link checking for PRs         | PR affecting Markdown files              | `lychee` link checker                          |
| `.github/workflows/link_checker_report.yaml` | Weekly link checking scan & issue creation | Weekly schedule                         | `lychee` link checker, GitHub issues           |
| `.github/workflows/docs_preview_build_cf.yaml` | Build docs preview on PR label             | PR with label `docs: deploy-preview`    | Hugo site build, `pagefind`                     |
| `.github/workflows/docs_preview_deploy_cf.yaml` | Deploy docs preview to Cloudflare          | Workflow run success/Manual              | `wrangler` Cloudflare deploy                    |
| `.github/workflows/deploy_versioned_docs_to_cf.yaml` | Deploy versioned docs at release           | Release publish                         | Hugo build at tag, `peaceiris/actions-gh-pages`|
| `.github/workflows/deploy_dev_docs_to_cf.yaml` | Deploy dev docs on changes to main          | Push to main branch with docs changes    | Hugo build and deploy                            |
| `.github/workflows/sync-labels.yaml` | Sync GitHub labels with config             | Scheduled/Manual                        | Label sync                                       |
| `.github/renovate.json5`         | Dependency update configuration            | Renovate runs                          | Grouping, semantic commits, custom manager       |

---

**Sources:**  
- `.github/workflows/tests.yaml:1-96`()  
- `.github/workflows/lint.yaml:1-59`()  
- `.github/workflows/link_checker.yaml:1-106`()  
- `.github/workflows/link_checker_report.yaml:1-76`()  
- `.github/workflows/docs_preview_build_cf.yaml:1-119`()  
- `.github/workflows/docs_preview_deploy_cf.yaml:1-119`()  
- `.github/workflows/deploy_versioned_docs_to_cf.yaml:1-109`()  
- `.github/workflows/deploy_dev_docs_to_cf.yaml:1-108`()  
- `.github/workflows/cloudflare_sync.yaml:1-52`()  
- `.github/workflows/nightly_tier_report.yml:1-110`()  
- `.github/workflows/sync-labels.yaml`  
- `.github/blunderbuss.yml`  
- `.github/labels.yaml`  
- `.github/renovate.json5`

---

# Page: Release & Deployment Pipeline

# Release & Deployment Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/continuous.release.cloudbuild.yaml](.ci/continuous.release.cloudbuild.yaml)
- [.ci/generate_release_table.sh](.ci/generate_release_table.sh)
- [.ci/npm_retry.cloudbuild.yaml](.ci/npm_retry.cloudbuild.yaml)
- [.ci/publish_pypi_to_ar.sh](.ci/publish_pypi_to_ar.sh)
- [.ci/pypi_retry.cloudbuild.yaml](.ci/pypi_retry.cloudbuild.yaml)
- [.ci/trigger_exit_gate.sh](.ci/trigger_exit_gate.sh)
- [.ci/versioned.release.cloudbuild.yaml](.ci/versioned.release.cloudbuild.yaml)
- [.github/release-please.yml](.github/release-please.yml)
- [.github/workflows/publish-mcp.yml](.github/workflows/publish-mcp.yml)
- [Dockerfile](Dockerfile)
- [npm/server-darwin-arm64/package-lock.json](npm/server-darwin-arm64/package-lock.json)
- [npm/server-darwin-arm64/package.json](npm/server-darwin-arm64/package.json)
- [npm/server-darwin-arm64/scripts/downloadBinary.js](npm/server-darwin-arm64/scripts/downloadBinary.js)
- [npm/server-darwin-x64/package-lock.json](npm/server-darwin-x64/package-lock.json)
- [npm/server-darwin-x64/package.json](npm/server-darwin-x64/package.json)
- [npm/server-darwin-x64/scripts/downloadBinary.js](npm/server-darwin-x64/scripts/downloadBinary.js)
- [npm/server-linux-x64/package-lock.json](npm/server-linux-x64/package-lock.json)
- [npm/server-linux-x64/package.json](npm/server-linux-x64/package.json)
- [npm/server-linux-x64/scripts/downloadBinary.js](npm/server-linux-x64/scripts/downloadBinary.js)
- [npm/server-win32-arm64/README.md](npm/server-win32-arm64/README.md)
- [npm/server-win32-arm64/package-lock.json](npm/server-win32-arm64/package-lock.json)
- [npm/server-win32-arm64/package.json](npm/server-win32-arm64/package.json)
- [npm/server-win32-arm64/scripts/downloadBinary.js](npm/server-win32-arm64/scripts/downloadBinary.js)
- [npm/server-win32-x64/package-lock.json](npm/server-win32-x64/package-lock.json)
- [npm/server-win32-x64/package.json](npm/server-win32-x64/package.json)
- [npm/server-win32-x64/scripts/downloadBinary.js](npm/server-win32-x64/scripts/downloadBinary.js)
- [npm/server/README.md](npm/server/README.md)
- [npm/server/bin/run.js](npm/server/bin/run.js)
- [npm/server/package-lock.json](npm/server/package-lock.json)
- [npm/server/package.json](npm/server/package.json)
- [pypi/setup.py](pypi/setup.py)
- [pypi/src/toolbox_server/__init__.py](pypi/src/toolbox_server/__init__.py)
- [pypi/tests/__init__.py](pypi/tests/__init__.py)
- [pypi/tests/test_main.py](pypi/tests/test_main.py)

</details>



This page documents the automated release and deployment infrastructure of the MCP Toolbox. The pipeline encompasses automated versioning with `release-please`, multi-platform compilation with Zig-enabled cross-compilation in the Docker multi-stage build, distribution through npm and PyPI packages, continuous and versioned Google Cloud Build pipelines, Artifact Registry management, and final publication to the official Model Context Protocol (MCP) Registry via `mcp-publisher`.

---

## Release Automation with release-please

The MCP Toolbox uses [`release-please`](https://github.com/googleapis/release-please) to automate version management and changelog generation following Conventional Commits.

- **Configuration** is defined in `.github/release-please.yml`, which specifies:
  - The package name `genai-toolbox`,
  - Uses a simple release type,
  - Uses `cmd/version.txt` as the canonical version source,
  - Synchronizes version strings in multiple important files and packages across the repo,
  - Updates documentation quickstart and integration markdown files,
  - Ensures consistency between npm, Python, and MCP manifest versions.

- **Version Synchronization** details:
  - The version string in `cmd/version.txt` is treated as the primary source for all release artifacts.
  - `server.json` contains version fields that `release-please` updates to reflect the latest release.
  - The Python package version is synchronized in `pypi/src/toolbox_server/__init__.py`.
  - The root npm package `npm/server/package.json` plus all the platform-specific optional dependencies (for macOS, Linux, Windows architectures) are updated to the current release version.

- **Manifest Updates** also include `gemini-extension.json` and several key markdown docs for quickstarts and integrator guidance within the repository.

This automation ensures a single source of truth for the release version and consistent versioning flow across ecosystem components.

**Sources:** [`.github/release-please.yml:1-105`]()  
&nbsp;

---

## Multi-Stage Docker Build

The Dockerfile implements a multi-stage build with cross-architecture compilation support, shaping compact, secure, production-ready container images.

### Build Stage

- Uses `golang:1` base image.
- Installs Zig tooling (v0.15.2) to cross-compile CGO dependencies for different target platforms.
- Sets up build arguments `TARGETOS`, `TARGETARCH` to determine arch-specific compiler flags.
- Maps GO build environment variables and CC, CXX to Zig for cross-compilation.
- Injects build metadata such as `cmd.buildType` and git commit SHA (`cmd.commitSha`) into the binary with `-ldflags`.
- Builds the final binary named `mcp-toolbox`.

### Final Stage

- Uses `gcr.io/distroless/cc-debian12:nonroot` minimal base image.
- Copies the compiled binary from the build stage and drops privileges to run as `nonroot`.
- Adds the MCP server name label for registry clients.
- Uses an entrypoint that runs `/toolbox` to execute the binary.

This arrangement ensures that the container images are minimal and secure but still compatible across architectures with native CGO support via Zig.

**Sources:** [Dockerfile:14-55]()  
&nbsp;

---

## Cloud Build Release Pipelines

Two Cloud Build configurations exist to provide distinct release streams:

### Versioned Release Pipeline

Triggered on tagged releases, this pipeline generates production quality multi-platform artifacts with proper versioning.

Key steps include:

| Step ID                 | Description                                                                                  | Reference                                            |
|-------------------------|----------------------------------------------------------------------------------------------|-----------------------------------------------------|
| `install-dependencies`  | Fetches necessary Go dependencies.                                                          | [.ci/versioned.release.cloudbuild.yaml:14-25]()    |
| `run-tests`             | Runs unit tests with race detection and generates junit XML reports.                         | [.ci/versioned.release.cloudbuild.yaml:26-48]()    |
| `build-docker`          | Builds multi-platform container images for linux/amd64 and linux/arm64, tagging by version. | [.ci/versioned.release.cloudbuild.yaml:49-73]()    |
| `install-zig`           | Downloads and installs Zig 0.15.2 for cross-compilation.                                    | [.ci/versioned.release.cloudbuild.yaml:74-87]()    |
| `install-macos-sdk`     | Downloads macOS 14.5 SDK to support cross-building Darwin binaries on Linux.                 | [.ci/versioned.release.cloudbuild.yaml:88-104]()   |
| `build-linux-amd64`     | Compiles the Linux AMD64 binary using Zig and CGO.                                          | [.ci/versioned.release.cloudbuild.yaml:105-132]()  |
| `store-linux-amd64`     | Uploads the built binary to Google Cloud Storage.                                           | [.ci/versioned.release.cloudbuild.yaml:133-135]()  |
| `build-darwin-arm64`    | Compiles Darwin ARM64 (Apple Silicon) binary with SDK paths and minimum version flags.       | [.ci/versioned.release.cloudbuild.yaml:165-191]()  |
| `store-darwin-arm64`    | Uploads the Darwin ARM64 binary to GCS.                                                    | [.ci/versioned.release.cloudbuild.yaml:192-195]()  |
| *Additional platform targets* | Builds for other OS/arch combinations similarly.                                                    | [.ci/versioned.release.cloudbuild.yaml: remaining lines]() |

This pipeline produces signed releases per OS/architecture to GCS and pushes mature multi-arch container images to Artifact Registry.

### Continuous Release Pipeline

- Runs on every push to the main branch.
- Builds container images tagged with commit SHA and branch names.
- Uses similar Zig installation and compilation steps but tags and pushes snapshot builds.
- Includes simpler steps focusing on container images without binary uploads.

**Sources:** [.ci/versioned.release.cloudbuild.yaml:1-193](), [.ci/continuous.release.cloudbuild.yaml:1-181]()  
&nbsp;

---

## npm and PyPI Package Distribution

The MCP Toolbox server is distributed as both a Node.js package and a Python package to support diverse developer ecosystems.

### npm (@toolbox-sdk/server)

- The primary package is `@toolbox-sdk/server`.
- Contains a lightweight wrapper and references platform-specific optional dependencies for binaries:
  - `@toolbox-sdk/server-darwin-arm64`
  - `@toolbox-sdk/server-darwin-x64`
  - `@toolbox-sdk/server-linux-x64`
  - `@toolbox-sdk/server-win32-arm64`
  - `@toolbox-sdk/server-win32-x64`
- Each platform package includes a `prepack` script that runs `downloadBinary.js` to fetch the correct prebuilt binary for the OS/arch.
- Binaries are placed inside `bin/toolbox` or `bin/toolbox.exe` with proper versioning (`1.13.1` in current release).
- The main package uses `bin/run.js` to invoke the platform binary seamlessly.

### PyPI (toolbox-server)

- Managed under the `toolbox_server` package.
- Version is set in `pypi/src/toolbox_server/__init__.py`.
- Python package can be installed and run as `uvx toolbox-server`.
- Also version-aligned with all other release tracking.

**Sources:**  
- [npm/server/package.json:1-20]()  
- [npm/server-darwin-arm64/package.json:1-20]()  
- [pypi/src/toolbox_server/__init__.py:1-2]()  
- [npm/server-linux-x64/package.json]() and others  

&nbsp;
---

## Release Verification & MCP Registry Publication

### Signed Binary Polling and Release Table Generation

The script `.ci/generate_release_table.sh` automates post-release verification of signed binaries uploaded to Google Cloud Storage.

- It waits for signed artifacts of multiple platforms:
  - Linux/amd64
  - Darwin/arm64
  - Darwin/x64
  - Windows/amd64
  - Windows/arm64
- Polls until the signed binary and Linux GPG signature appear.
- Computes SHA256 checksums per binary and generates a Markdown table for the release notes embedding:
  - OS / Architecture with URLs
  - Descriptions for each platform
  - SHA256 hashes
  - Links to signatures where applicable

This ensures consumers can verify release integrity and cryptographic signatures prior to usage.

**Sources:** [.ci/generate_release_table.sh:1-94]()  

### Publishing to MCP Registry

- The GitHub Actions workflow `.github/workflows/publish-mcp.yml` triggers on new version tags (e.g., `v1.0.0`).
- Waits for the container image to be fully available in Artifact Registry by polling manifest URLs (with retries and delays).
- Downloads and installs the `mcp-publisher` CLI binary.
- Authenticates to the MCP Registry using GitHub OIDC tokens for secure login.
- Publishes the new version metadata and artifacts to the MCP Registry.

This final step propagates the server release into the Model Context Protocol ecosystem, making it discoverable and usable via MCP clients.

**Sources:** [.github/workflows/publish-mcp.yml:1-78]()  

---

## Visual Diagrams

### Deployment Pipeline Data Flow

```mermaid
graph TD
    subgraph "Source Space"
        V_TXT["cmd/version.txt"]
        S_JSON["server.json"]
        D_FILE["Dockerfile"]
        PY_INIT["pypi/src/toolbox_server/__init__.py"]
    end

    subgraph "Automation Space"
        RP["release-please"]
        CB["Cloud Build"]
        GEN_TBL[".ci/generate_release_table.sh"]
    end

    subgraph "Registry Space"
        AR["Artifact Registry"]
        GCS["Google Cloud Storage"]
        NPM["npm Registry"]
        PYPI["PyPI Registry"]
        MCP_REG["MCP Registry"]
    end

    V_TXT -->|"Reads version"| RP
    RP -->|"Updates version"| S_JSON
    RP -->|"Updates version"| PY_INIT
    RP -->|"Triggers"| CB
    
    D_FILE -->|"Zig Cross-Compile"| CB
    CB -->|"Push Image"| AR
    CB -->|"Upload Binaries"| GCS

    GCS -->|"Verify Signed Binaries"| GEN_TBL
    GEN_TBL -->|"Output Table"| RP
    
    CB -->|"Sync"| NPM
    CB -->|"Sync"| PYPI
    AR -->|"mcp-publisher"| MCP_REG
```

**Sources:**  
- [`.github/release-please.yml:1-105`]()  
- [`.ci/generate_release_table.sh:1-95`]()  
- [Dockerfile:1-55]()  
- [`.ci/versioned.release.cloudbuild.yaml:1-102`]()  

---

### Code Entity Association (Build & Release)

```mermaid
graph LR
    subgraph "Build Configs"
        VER_CB[".ci/versioned.release.cloudbuild.yaml"]
        CONT_CB[".ci/continuous.release.cloudbuild.yaml"]
    end

    subgraph "Code Symbols"
        BT_FLAG["cmd.buildType"]
        CS_FLAG["cmd.commitSha"]
    end

    subgraph "Platform Targets"
        LINUX["linux/amd64"]
        DARWIN["darwin/arm64"]
        WIN["windows/amd64"]
    end

    VER_CB -->|"Injects"| BT_FLAG
    VER_CB -->|"Injects"| CS_FLAG
    
    VER_CB -->|"Target"| LINUX
    VER_CB -->|"Target"| DARWIN
    VER_CB -->|"Target"| WIN

    D_FILE["Dockerfile"] -->|"Uses"| ZIG["Zig 0.15.2"]
    ZIG -->|"Produces"| BT_FLAG
```

**Sources:**  
- [`.ci/versioned.release.cloudbuild.yaml:82-169`]()  
- [Dockerfile:14-44]()  

---

# Summary

The MCP Toolbox’s release and deployment pipeline achieves robust, automated versioned releases and continuous snapshots with:

- Single source version management with `release-please`,
- Cross-platform binary compilation using Zig-enabled CGO cross-compilation,
- Multi-platform Docker images built and pushed via Cloud Build,
- Distribution through npm and PyPI packages aligned in versions,
- Verification through signed binaries and checksum generation,
- Final MCP Registry publication with OIDC-authenticated `mcp-publisher`.

This delivers a consistent, secure, and repeatable flow for releasing MCP Toolbox components to multiple ecosystems and cloud platforms.

---

# Page: Documentation Site (Hugo)

# Documentation Site (Hugo)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cloudflare_sync.yaml](.github/workflows/cloudflare_sync.yaml)
- [.github/workflows/conformance.yml](.github/workflows/conformance.yml)
- [.github/workflows/deploy_dev_docs_to_cf.yaml](.github/workflows/deploy_dev_docs_to_cf.yaml)
- [.github/workflows/deploy_previous_version_docs_to_cf.yaml](.github/workflows/deploy_previous_version_docs_to_cf.yaml)
- [.github/workflows/deploy_versioned_docs_to_cf.yaml](.github/workflows/deploy_versioned_docs_to_cf.yaml)
- [.github/workflows/docs_lint.yaml](.github/workflows/docs_lint.yaml)
- [.github/workflows/docs_preview_build_cf.yaml](.github/workflows/docs_preview_build_cf.yaml)
- [.github/workflows/docs_preview_deploy_cf.yaml](.github/workflows/docs_preview_deploy_cf.yaml)
- [.github/workflows/link_checker.yaml](.github/workflows/link_checker.yaml)
- [.github/workflows/link_checker_report.yaml](.github/workflows/link_checker_report.yaml)
- [.github/workflows/nightly_tier_report.yml](.github/workflows/nightly_tier_report.yml)
- [.github/workflows/update_release_docs_config.yml](.github/workflows/update_release_docs_config.yml)
- [.hugo/.browserslistrc](.hugo/.browserslistrc)
- [.hugo/browserslist-stats.json](.hugo/browserslist-stats.json)
- [.hugo/go.mod](.hugo/go.mod)
- [.hugo/go.sum](.hugo/go.sum)
- [.hugo/hugo.cloudflare.toml](.hugo/hugo.cloudflare.toml)
- [.hugo/hugo.toml](.hugo/hugo.toml)
- [.hugo/layouts/_default/home.releases.releases](.hugo/layouts/_default/home.releases.releases)
- [.hugo/layouts/partials/hooks/head-end.html](.hugo/layouts/partials/hooks/head-end.html)
- [.hugo/layouts/partials/navbar-version-selector.html](.hugo/layouts/partials/navbar-version-selector.html)
- [.hugo/package-lock.json](.hugo/package-lock.json)
- [.hugo/package.json](.hugo/package.json)
- [.hugo/static/js/custom-layout.js](.hugo/static/js/custom-layout.js)
- [.hugo/static/js/w3.js](.hugo/static/js/w3.js)

</details>



The MCP Toolbox documentation site is a static website built using the **Hugo** framework, employing the **Docsy** theme to provide a versioned, searchable, and responsive interface for the project's documentation, hosted at `mcp-toolbox.dev`. The site is automatically built and deployed to **Cloudflare Pages** via GitHub Actions workflows, supporting live previews for pull requests and versioned releases.

---

## Site Configuration

The documentation site configuration is organized under the `.hugo/` directory, separating site logic from raw Markdown content stored in the external `docs/en/` directory.

### hugo.toml

The primary Hugo configuration is located in `.hugo/hugo.toml` and defines global site parameters, modules, content mounts, versioning, output formats, and UI features.

Key configuration elements include:

| Parameter | Value / Purpose |
| :--- | :--- |
| `title` | `"MCP Toolbox for Databases"` [`.hugo/hugo.toml:1`](). |
| `module.imports` | Includes the `github.com/google/docsy` theme and `github.com/martignoni/hugo-notice` for enhanced UI features [`.hugo/hugo.toml:26-30`](). |
| `module.mounts` | Maps the external `../docs/en` directory into the Hugo `content` directory for documentation source files [`.hugo/hugo.toml:23-25`](). |
| `params.ui` | Configures Docsy UI options such as foldable sidebars, feedback toggles, reading time display, and breadcrumb controls [`.hugo/hugo.toml:44-55`](). |
| `params.versions` | Lists all supported documentation versions for the version selector menu, including `dev` and stable releases down to `v0.8.0` [`.hugo/hugo.toml:59-201`](). |
| `outputFormats` and `mediaTypes` | Defines additional output formats `LLMS` and `LLMS-FULL` for generating plaintext docs optimized for large language models [`.hugo/hugo.toml:240-258`](). |

Additional relevant parameters include:

- `enableGitInfo = true` enables content modification timestamps from Git.
- `ignoreFiles` skips certain quickstart directories from site build.

### Cloudflare Deployment Configuration

For builds targeted to Cloudflare Pages, there is a specialized config file `.hugo/hugo.cloudflare.toml` which largely mirrors the main config but tweaks URLs and environment specifics:

- Base URLs and global logo URLs are adjusted for the Cloudflare environment [`.hugo/hugo.cloudflare.toml:50-59`]().
- Permissions allow Node.js processes to run certain child processes (`tailwindcss`, `postcss`) used in site asset building [`.hugo/hugo.cloudflare.toml:27-29`]().
- Version menus and Docsy options are consistent with the main config.

This allows the exact same source files and content to build differently based on the deploy target environment.

---

## Deployment Architecture

The documentation site is deployed using GitHub Actions workflows that automatically build the static site with Hugo and deploy it to Cloudflare Pages. This includes handling:

- **Dev documentation** from the main branch.
- **Versioned releases** published under separate URL prefixes.
- **Pull request preview deployments** for testing doc changes before merging.

### Data Flow Diagram

```mermaid
graph TD
    subgraph "GitHub Repository"
        DOCS["docs/en/*.md"]
        HUGO_DIR[".hugo/"]
        WF_DEV["deploy_dev_docs_to_cf.yaml"]
        WF_VER["deploy_versioned_docs_to_cf.yaml"]
        WF_PREV_BUILD["docs_preview_build_cf.yaml"]
        WF_PREV_DEPLOY["docs_preview_deploy_cf.yaml"]
    end

    subgraph "GitHub Actions Build (Static Site)"
        HUGO_BIN["Hugo Extended (v0.163.3)"]
        PAGEFIND["Pagefind Search Indexer"]
        ARTIFACT["Artifact Upload/Download"]
        STAGING["Staging Directory"]
    end

    subgraph "Cloudflare Pages Hosting"
        CF_BRANCH["Git Branch: cloudflare-pages"]
        CF_PAGES["Cloudflare Pages (mcp-toolbox.dev)"]
        CF_PR_BRANCH["Cloudflare PR Preview Branch pr-<number>"]
    end

    DOCS --> HUGO_BIN
    HUGO_DIR --> HUGO_BIN
    WF_DEV --> HUGO_BIN
    WF_VER --> HUGO_BIN
    WF_PREV_BUILD --> HUGO_BIN
    HUGO_BIN --> PAGEFIND
    PAGEFIND --> STAGING
    STAGING --> CF_BRANCH
    ARTIFACT --> WF_PREV_DEPLOY
    WF_PREV_DEPLOY --> CF_PR_BRANCH
    CF_BRANCH --> CF_PAGES
    CF_PR_BRANCH --> CF_PAGES
```

---

### Versioned Docs Deployment Workflow

The site supports multiple versions hosted simultaneously with a UI dropdown selector.

- The **Dev docs** are built and deployed on pushes to the `main` branch by `.github/workflows/deploy_dev_docs_to_cf.yaml` [lines 20-107]() and live at `https://mcp-toolbox.dev/dev/`.
- **Versioned docs** are deployed on GitHub release events using `.github/workflows/deploy_versioned_docs_to_cf.yaml` [lines 20-176](). It:
  - Checks out the release tag.
  - Builds the site with base URLs set for versioned deployment (e.g., `/v1.10.0/`).
  - Deploys into a subdirectory named by the version.
  - Updates the root site to the latest version.
- A **manual backport deployment** is possible via `.github/workflows/deploy_previous_version_docs_to_cf.yaml` [lines 14-120](), which allows rebuilding docs for an older version tag on demand.

The version listing in the Hugo config ensures the UI shows all active versions with correct URLs.

---

### Pull Request Preview Workflows

For documentation changes in pull requests, the repository uses a two-stage workflow:

1. **Build Preview** (`.github/workflows/docs_preview_build_cf.yaml`) [lines 19-119]():
   - Runs when a PR is labeled `docs: deploy-preview`.
   - Runs Hugo build with `--config hugo.cloudflare.toml` and environment for preview.
   - Generates static files and a Pagefind search index.
   - Uploads the built docs as a GitHub artifact.

2. **Deploy Preview** (`.github/workflows/docs_preview_deploy_cf.yaml`) [lines 19-118]():
   - Triggered after the build workflow completes successfully.
   - Downloads the artifact, identifies the PR number.
   - Deploys the preview site to a Cloudflare branch named `pr-<PR number>`.
   - Posts a comment in the PR with the preview URL containing an invisible marker to avoid duplicate comments.

This allows reviewers to view a live, fully functional documentation site preview for any pending PR.

---

## Content Integrity and Search

Ensuring documentation quality and searchability is critical:

### Link Checking with Lychee

- The `link_checker.yaml` workflow [lines 16-106]() runs on pull requests to:
  - Detect changed Markdown files.
  - Use the `lychee` link checker tool to find broken internal or external hyperlinks.
  - Fail the check on broken links and prepare a detailed markdown report.
- The `link_checker_report.yaml` [lines 17-76]() runs weekly on a schedule, scanning all docs and opening GitHub issues if broken links are detected.

Link checking helps maintain link integrity both on GitHub and in the Hugo-generated site.

### Client-Side Search

- The site uses **Pagefind**, an offline/fallback-capable client-side search engine.
- After building the site, the workflow runs `npx pagefind --site public` to generate a search index.
- Enabled via `params.pagefind = true` in Hugo config.
- The search index is built after all static files and integrated into the deployed site.

---

## Large Language Model (LLM) Output Formats

The site generates plaintext documentation exports optimized for LLM consumption:

- Defined in Hugo config as custom output formats `LLMS` and `LLMS-FULL` [`.hugo/hugo.toml:240-252`]().
- Serve content at `/llms.txt` and `/llms-full.txt` respectively.
- Use `mediaType = "text/plain"` and are marked `isPlainText = true`.
- This supports external tooling or agents that consume the docs in a plain text format for natural language understanding or automated processing.

---

## Layouts and Shortcodes

The `.hugo/` directory contains custom Hugo layouts, partials, and shortcodes that integrate with the Docsy theme:

- `layouts/partials/navbar-version-selector.html` implements the versions dropdown selector UI.
- `layouts/_default/home.releases.releases` dynamically renders the release history dropdown.
- Static scripts such as `custom-layout.js` and `w3.js` under `.hugo/static/js/` add client-side interactive behavior.
- The site also generates a special `releases.releases` content file for use in rendering version menus.

These customizations tailor the Docsy theme for MCP Toolbox's documentation needs.

---

## Code-to-System Mapping Diagram

This diagram shows the relationship between key documentation site components and their corresponding configuration or workflow files, bridging natural language system concepts to specific code entities.

```mermaid
classDiagram
    class HugoConfig {
        +hugo.toml
        +hugo.cloudflare.toml
        +params.versions
    }
    class GitHubActionsWorkflows {
        +deploy_dev_docs_to_cf.yaml
        +deploy_versioned_docs_to_cf.yaml
        +deploy_previous_version_docs_to_cf.yaml
        +docs_preview_build_cf.yaml
        +docs_preview_deploy_cf.yaml
        +link_checker.yaml
        +link_checker_report.yaml
    }
    class ContentSource {
        +docs/en/*.md
        +.hugo/static/
    }
    class ExternalModules {
        +github.com/google/docsy
        +github.com/martignoni/hugo-notice
    }
    class CloudflarePages {
        +Branch: cloudflare-pages
        +Project: toolbox-docs
    }

    HugoConfig --> ContentSource : Mounts [module.mounts]
    GitHubActionsWorkflows --> HugoConfig : Build with [--config]
    GitHubActionsWorkflows --> ContentSource : Source content & Artifacts
    HugoConfig --> ExternalModules : UI Theme Imports
    GitHubActionsWorkflows --> CloudflarePages : Deploy to branch
    CloudflarePages --> Users : Hosts mcp-toolbox.dev site and PR previews
```

---

## Summary

- The MCP Toolbox documentation site is a Hugo static site using the Docsy theme configured in `.hugo/hugo.toml` and `.hugo/hugo.cloudflare.toml`.
- Documentation content resides in the external `docs/en/` directory, mounted for Hugo builds.
- Site builds are automated by GitHub Actions workflows that build with Hugo Extended, generate Pagefind indexes, and deploy to Cloudflare Pages.
- The deployment pipelines support:
  - Continuous deployment of dev docs,
  - Versioned releases under stable version URLs,
  - Manual backport rebuilds,
  - PR preview deployments with live preview URLs.
- Documentation integrity is checked by Lychee link checker workflows on PRs and on a weekly schedule.
- The site exports plaintext LLM-optimized formats to support AI and tooling.
- Customizations to Docsy layout and Javascript enrich the user experience.
- The entire documentation infrastructure is tightly integrated with versioning, CI/CD, and Cloudflare deployment, providing a robust and scalable documentation platform.

---

### Sources

- `.hugo/hugo.toml:1-259`  
- `.hugo/hugo.cloudflare.toml:1-148`  
- `.github/workflows/deploy_dev_docs_to_cf.yaml:20-107`  
- `.github/workflows/deploy_versioned_docs_to_cf.yaml:20-176`  
- `.github/workflows/deploy_previous_version_docs_to_cf.yaml:18-120`  
- `.github/workflows/docs_preview_build_cf.yaml:19-119`  
- `.github/workflows/docs_preview_deploy_cf.yaml:19-118`  
- `.github/workflows/link_checker.yaml:16-106`  
- `.github/workflows/link_checker_report.yaml:17-76`

---

# Page: Developer Guide & Contributing

# Developer Guide & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/evals.cloudbuild.yaml](.ci/evals.cloudbuild.yaml)
- [.ci/run_evals.sh](.ci/run_evals.sh)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/auto-label.yaml](.github/auto-label.yaml)
- [.github/blunderbuss.yml](.github/blunderbuss.yml)
- [.github/labels.yaml](.github/labels.yaml)
- [.github/workflows/schedule_reporter.yml](.github/workflows/schedule_reporter.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPER.md](DEVELOPER.md)
- [GEMINI.md](GEMINI.md)
- [evals/evalsets/bigquery.json](evals/evalsets/bigquery.json)
- [evals/evalsets/cloud-sql-mssql.json](evals/evalsets/cloud-sql-mssql.json)
- [evals/evalsets/cloud-sql-mysql.json](evals/evalsets/cloud-sql-mysql.json)
- [evals/evalsets/cloud-sql-postgres-admin.json](evals/evalsets/cloud-sql-postgres-admin.json)
- [evals/evalsets/cloud-sql-postgres-observability.json](evals/evalsets/cloud-sql-postgres-observability.json)
- [evals/evalsets/cloud-sql-postgres.json](evals/evalsets/cloud-sql-postgres.json)
- [evals/model_configs/claude_cli.yaml](evals/model_configs/claude_cli.yaml)
- [evals/model_configs/gemini_3.1_pro_model.yaml](evals/model_configs/gemini_3.1_pro_model.yaml)
- [evals/model_configs/gemini_cli.yaml](evals/model_configs/gemini_cli.yaml)
- [evals/run_configs/toolbox.yaml](evals/run_configs/toolbox.yaml)
- [evals/setup/bigquery.sh](evals/setup/bigquery.sh)
- [evals/setup/dispatch.sh](evals/setup/dispatch.sh)
- [evals/teardown/bigquery.sh](evals/teardown/bigquery.sh)
- [evals/teardown/cloud-sql-postgres-admin.sh](evals/teardown/cloud-sql-postgres-admin.sh)
- [evals/teardown/dispatch.sh](evals/teardown/dispatch.sh)
- [internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation_test.go](internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation_test.go)
- [maintainer-playbook.md](maintainer-playbook.md)
- [tests/alloydb/alloydb_wait_for_operation_test.go](tests/alloydb/alloydb_wait_for_operation_test.go)

</details>



This guide provides a high-level technical overview for developers looking to contribute to or extend the MCP Toolbox for Databases. It covers repository organization, coding and naming conventions, error handling, automation in issue triage and code review, and points to detailed child pages for extending Toolbox with new sources/tools and running evaluation harnesses.

---

## Repository Layout

The MCP Toolbox codebase is structured to cleanly separate core domains and facilitate modular development:

- `cmd/`: Application entry points, including the main `toolbox` server binary.  
- `internal/sources/`: Implementations and interface definitions for database and service connectors (Sources). Each source handles connection management and schema-specific behavior.  
- `internal/tools/`: Implementations of executable actions (Tools) that leverage Sources to perform SQL queries, CRUD operations, or metadata retrieval.  
- `internal/prebuiltconfigs/`: Embedded YAML manifest files defining prebuilt source+tool configurations ready for deployment.  
- `tests/`: Integration and end-to-end tests verifying source and tool behavior against real or emulated backend services.  
- `evals/`: Source and run configurations for automated evaluation harnesses using EvalBench (automated functional testing of prebuilt tool configs).  
- `docs/en/`: Developer and user documentation structured by topics (concepts, integrations, samples, references).

This modular layout fosters clear ownership, ease of adding new database backends (Sources) and capabilities (Tools), and strong testing infrastructure.  
Sources: [DEVELOPER.md:1-186](), [GEMINI.md:18-31](), [internal/sources/dataplex/dataplex.go:1-50]()

---

## Adding a New Source or Tool

### New Source

A **Source** represents a database or service connector supporting multiple tools. To add one:

1. Implement the `SourceConfig` interface: this struct declares YAML config parameters for connection and credentials.  
2. Implement the `Source` interface: manages the actual connection and client handles, exposes underlying APIs for tools.  
3. Register your source type with the global `sources.Register` map in an `init()` function.  
4. Implement an `Initialize()` method that sets up the connection using config parameters, often instrumented with telemetry (`sources.InitConnectionSpan`).  
5. Add the source's package import to `cmd/internal/imports.go` to ensure registration on binary startup.  

### New Tool

A **Tool** is an executable action, such as a SQL query or data fetch, running atop a Source. To add one:

1. Implement the `ToolConfig` interface—handles YAML config parsing and tool initialization with sources.  
2. Implement the `Tool` interface—defines the core logic in `Invoke()` using an associated Source.  
3. Provide Manifest structs for both native (SDK) and MCP protocol exposure.  
4. Register and wire your tool in prebuilt configurations (`internal/prebuiltconfigs/`).  
5. Add to `imports.go` for tool registration.  

High-level Data Flow Diagrams:

**Source Initialization Flow**

```mermaid
graph TD
  subgraph "Configuration Space"
    YAML["tools.yaml (kind: source)"] --> DECODER["yaml.Decoder"]
  end

  subgraph "Code Entity Space"
    DECODER -->|Lookup 'type' key| REGISTRY["sources.Register() map"]
    REGISTRY -->|Factory creates| CONFIG_STRUCT["SourceConfig struct"]
    CONFIG_STRUCT -->|Initialize()| SOURCE_STRUCT["Source struct instance"]
  end

  subgraph "Resource Management"
    SOURCE_STRUCT -->|Stored in| RES_MGR["resources.ResourceManager"]
  end
```

**Tool Invocation Flow**

```mermaid
graph LR
  subgraph "Natural Language Space"
    REQ["LLM Request ('Search for sales data')"]
  end

  subgraph "Code Entity Space"
    REQ --> ROUTER["server.toolInvokeHandler"]
    ROUTER -->|GetTool| RES_MGR["resources.ResourceManager"]
    RES_MGR -->|Return tool instance| TOOL_INST["tools.Tool"]
    ROUTER -->|ParseParams| PARAM_PARSE["parameters.ParseParams()"]
    TOOL_INST -->|Invoke()| TOOL_IMP["Concrete Tool Implementation"]
    TOOL_IMP -->|Uses Source| SOURCE_PROV["tools.SourceProvider"]
    SOURCE_PROV -->|Calls client| DB_CLIENT["DB SDK Client"]
  end
```

For a detailed step-by-step guide on adding new sources or tools, see the child page **[Adding a New Source or Tool](#11.1)**.  
Sources: [internal/sources/dataplex/dataplex.go:55-82, 83-129, 133-140, 183-184](), [DEVELOPER.md:181-213](), [GEMINI.md:18-31](), [internal/prebuiltconfigs/tools/dataplex.yaml:1-30]()

---

## Error Categorization & Handling

Proper error categorization aligns with MCP and improves agentic workflows. Toolbox classifies errors into two types:

| Category     | Type                    | Description                                 | MCP & HTTP Behavior           |
|--------------|-------------------------|---------------------------------------------|------------------------------|
| Agent Error  | `util.AgentError`        | Input or execution errors fixable by LLM (e.g. SQL syntax mistake, missing parameter) | Returns `isError: true` with HTTP 200, enabling LLM to retry. |
| Server Error | `util.ClientServerError` | Infrastructure errors requiring human action (e.g. DB down, auth failure) | Returns JSON-RPC error and HTTP 500, halting invocation. |

Tool implementations **must** return these typed errors from their `Invoke()` and `ParseParams()` methods to signal LLM-friendly errors vs. hard failures.

**Error Wrapping Example:**

```go
func (t *MyTool) Invoke(ctx context.Context, sp tools.SourceProvider, params parameters.ParamValues, token tools.AccessToken) (any, util.ToolboxError) {
    res, err := t.db.Exec(ctx, params.SQL)
    if err != nil {
        // Syntax or query error likely fixable by LLM
        return nil, util.NewAgentError("error executing SQL query", err)
    }
    return res, nil
}
```

For full conventions on error categorization in tools and parameters, see the detailed notes in the developer guide and child page **[Adding a New Source or Tool](#11.1)**.  
Sources: [DEVELOPER.md:145-178]()

---

## Naming Conventions

Consistent naming conventions optimize clarity and LLM usability.

| Aspect         | Definition                                  | Convention                                                                                     |
|----------------|---------------------------------------------|------------------------------------------------------------------------------------------------|
| Tool Name      | Identifier the LLM uses to invoke a tool. | Use `snake_case` with underscores, no product prefix. Example: `list_collections`             |
| Tool Type      | Categorizes a tool in YAML configs.        | Use `kebab-case` with hyphens, include product name prefix. Example: `firestore-list-collections` |

Tool names **should not** contain product names; tool types **should** include them. Changing tool type is a breaking change, while tool name changes are non-breaking.

Example snippet:

```yaml
kind: tool
name: cancel_hotel          # tool name (snake_case, no product prefix)
type: postgres-sql          # tool type (kebab-case, product-prefixed)
source: my_pg_source
```

Sources: [DEVELOPER.md:98-142](), [GEMINI.md:86-91]()

---

## Development Environment Setup & Building

Prerequisites:

- Install [Go 1.23+](https://go.dev/doc/install)  
- Configure access to required databases for integration testing  
- Manage dependencies via:  
  ```bash
  go get
  go mod tidy
  ```

Building and running:

- Run the server locally with:  
  ```bash
  go run .
  ```
- List CLI flags and options via:  
  ```bash
  go run . --help
  ```
- Test server endpoint via:  
  ```bash
  curl http://127.0.0.1:5000
  ```

### Cross-Compiling for Windows

Requires the Zig compiler (for CGO C/C++ cross compiling):

1. Download Zig for your platform.  
2. Build with environment variables:  
   ```bash
   GOOS=windows GOARCH=amd64 CGO_ENABLED=1 \
   CC="$HOME/zig-x86_64-linux-0.15.2/zig cc -target x86_64-windows-gnu" \
   CXX="$HOME/zig-x86_64-linux-0.15.2/zig c++ -target x86_64-windows-gnu" \
   go build -o toolbox.exe
   ```

Sources: [DEVELOPER.md:1-79]()

---

## Automated Issue & PR Triage

The project uses automated GitHub workflows and bots to assign issues and pull requests to relevant teams and maintainers:

- `.github/blunderbuss.yml` configures automatic assignment by product labels to specific owner teams and maintainers.  
- Labels defined in `.github/labels.yaml` categorize issues by type, priority, status, and product, enabling filtering and triage workflows.  
- PR template and contribution guide enforce best practices and conventional commit formats.  
- Gemini Code Assist bot provides automated code reviews and feedback on PRs, triggered by comments such as `/gemini review`.

---

## Testing

- Unit tests are co-located with source code and run with:  
  ```bash
  go test -race -v ./cmd/... ./internal/...
  ```
- Integration tests live in `tests/`, organized per source backend, requiring appropriate environment variables for credentials.  
- EvalBench harness in `evals/` runs automated scenario tests on prebuilt configurations, orchestrated by CI with Cloud Build steps described in `.ci/evals.cloudbuild.yaml` and helper script `.ci/run_evals.sh`.

For details on the evaluation harness setup and sample test pipelines, see the child page **[Evaluation Harness (evals/) & Sample Tests](#11.2)**.

---

## Contribution Process

- Contributions require signing the Google Contributor License Agreement (CLA) if not done previously.  
- Follow community guidelines as in the `CONTRIBUTING.md`, including PR size, scope, commit message format (Conventional Commits), testing, and documentation updates.  
- All contributions undergo review; maintainers aim for 2-5 day turnaround with possible automated bot feedback.  
- Use the label and assignment automation to properly surface issues and PRs to teams.  
- Maintainers follow a defined playbook for bug triage, including labeling, prioritization, and closure targets.

For in-depth implementation guidance on new Sources or Tools, testing, and documentation, see **[Adding a New Source or Tool](#11.1)**. For PR processes and community norms, consult the formal **[CONTRIBUTING.md](./CONTRIBUTING.md)** and maintainer playbook.

---

## Summary

This high-level overview introduces core topics critical for developers contributing to or extending the MCP Toolbox:

- Organized repo layout for modular development  
- Clear conventions for naming, error handling, and interfaces  
- Automation in issue/PR assignment and code review with Gemini  
- Thorough testing strategies including EvalBench harnesses  
- Stepwise expansion covered in detailed child pages  

For implementation details and hands-on guides, consult the following child pages:

- [Adding a New Source or Tool](#11.1)  
- [Evaluation Harness (evals/) & Sample Tests](#11.2)

These child pages contain technical instructions, sample code references, and walkthroughs essential for developing and verifying new sources, tools, and configurations.

---

**Sources:**  
[DEVELOPER.md:1-186](), [GEMINI.md:18-103](), [.github/blunderbuss.yml:1-202](), [CONTRIBUTING.md:1-122](), [.ci/evals.cloudbuild.yaml:1-178](), [.ci/run_evals.sh:1-155]()

---

# Page: Adding a New Source or Tool

# Adding a New Source or Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/auto-label.yaml](.github/auto-label.yaml)
- [.github/blunderbuss.yml](.github/blunderbuss.yml)
- [.github/labels.yaml](.github/labels.yaml)
- [DEVELOPER.md](DEVELOPER.md)
- [GEMINI.md](GEMINI.md)
- [cmd/internal/config_test.go](cmd/internal/config_test.go)
- [cmd/internal/imports.go](cmd/internal/imports.go)
- [docs/KNOWLEDGE_CATALOG_README.md](docs/KNOWLEDGE_CATALOG_README.md)
- [docs/en/integrations/knowledge-catalog/prebuilt-configs/knowledge-catalog.md](docs/en/integrations/knowledge-catalog/prebuilt-configs/knowledge-catalog.md)
- [docs/en/integrations/knowledge-catalog/source.md](docs/en/integrations/knowledge-catalog/source.md)
- [docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-create-data-product.md](docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-create-data-product.md)
- [docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-get-data-product.md](docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-get-data-product.md)
- [docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-list-data-products.md](docs/en/integrations/knowledge-catalog/tools/knowledge-catalog-list-data-products.md)
- [internal/prebuiltconfigs/tools/dataplex.yaml](internal/prebuiltconfigs/tools/dataplex.yaml)
- [internal/sources/alloydbpg/alloydb_pg.go](internal/sources/alloydbpg/alloydb_pg.go)
- [internal/sources/cloudsqlmssql/cloud_sql_mssql.go](internal/sources/cloudsqlmssql/cloud_sql_mssql.go)
- [internal/sources/cloudsqlmysql/cloud_sql_mysql.go](internal/sources/cloudsqlmysql/cloud_sql_mysql.go)
- [internal/sources/cloudsqlpg/cloud_sql_pg.go](internal/sources/cloudsqlpg/cloud_sql_pg.go)
- [internal/sources/dataplex/dataplex.go](internal/sources/dataplex/dataplex.go)
- [internal/sources/mssql/mssql.go](internal/sources/mssql/mssql.go)
- [internal/sources/mysql/mysql.go](internal/sources/mysql/mysql.go)
- [internal/sources/postgres/postgres.go](internal/sources/postgres/postgres.go)
- [internal/sources/sqlite/sqlite.go](internal/sources/sqlite/sqlite.go)
- [internal/sources/tidb/tidb.go](internal/sources/tidb/tidb.go)
- [internal/sources/util.go](internal/sources/util.go)
- [internal/sources/util_test.go](internal/sources/util_test.go)
- [internal/sources/yugabytedb/yugabytedb.go](internal/sources/yugabytedb/yugabytedb.go)
- [internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation_test.go](internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation_test.go)
- [internal/tools/dataplex/dataplexcreatedataproduct/dataplexcreatedataproduct.go](internal/tools/dataplex/dataplexcreatedataproduct/dataplexcreatedataproduct.go)
- [internal/tools/dataplex/dataplexgetdataasset/dataplexgetdataasset.go](internal/tools/dataplex/dataplexgetdataasset/dataplexgetdataasset.go)
- [internal/tools/dataplex/dataplexgetdataproduct/dataplexgetdataproduct.go](internal/tools/dataplex/dataplexgetdataproduct/dataplexgetdataproduct.go)
- [internal/tools/dataplex/dataplexgetdataproduct/dataplexgetdataproduct_test.go](internal/tools/dataplex/dataplexgetdataproduct/dataplexgetdataproduct_test.go)
- [internal/tools/dataplex/dataplexlistdataassets/dataplexlistdataassets.go](internal/tools/dataplex/dataplexlistdataassets/dataplexlistdataassets.go)
- [internal/tools/dataplex/dataplexlistdataproducts/dataplexlistdataproducts.go](internal/tools/dataplex/dataplexlistdataproducts/dataplexlistdataproducts.go)
- [internal/util/parameters/parameters.go](internal/util/parameters/parameters.go)
- [internal/util/parameters/parameters_test.go](internal/util/parameters/parameters_test.go)
- [maintainer-playbook.md](maintainer-playbook.md)
- [tests/alloydb/alloydb_wait_for_operation_test.go](tests/alloydb/alloydb_wait_for_operation_test.go)
- [tests/dataplex/dataplex_integration_test.go](tests/dataplex/dataplex_integration_test.go)

</details>



This section provides a detailed step-by-step guide for developers contributing new Sources (data connectors) or Tools (executable actions) to the MCP Toolbox codebase. It covers how to implement and register new SourceConfig/Source and ToolConfig/Tool types, wiring via the `imports.go` file, key naming conventions, error categorization, testing requirements, and documentation guidelines. This ensures contributions follow system patterns and integrate seamlessly into the MCP Toolbox framework.

---

## 1. Adding a New Source

### 1.1 SourceConfig and Source Interfaces

- Every data source must implement two main interfaces defined under `internal/sources`:
  - `SourceConfig` interface: Represents the configuration schema for the source, including required fields like connection parameters.
  - `Source` interface: Represents the live source connection and running functionality (e.g., executing queries).

- Define a `Config` struct for your source implementing `SourceConfig`.
- Implement the following methods for `Config`:
  - `SourceConfigType() string`: Returns the unique source type string, e.g., `"alloydb-postgres"`.
  - `Initialize(ctx, tracer) (Source, error)`: Creates and returns a connected `Source` object from the config.

- The `Source` type struct embeds the `Config` and adds connection/pool objects.

- Implement necessary `Source` methods such as:
  - `SourceType() string`
  - `RunSQL(ctx, stmt, params) (any, error)` to run SQL queries if applicable.
  - `IsReadOnly() bool` to signal if the source should be treated as read-only.
  - `ToConfig() SourceConfig` to return a serializable copy of the configuration.

#### Example: The AlloyDB Postgres source (`internal/sources/alloydbpg/alloydb_pg.go`)  
- `Config` defines fields like `Project`, `Region`, `Cluster`, `Instance`, `IPType`, `User`, `Password`, `Database`.  
- `Initialize()` builds a connection pool using these params, pings the DB, and returns a `Source` wrapping the pool.  
- `RunSQL()` executes parameterized SQL queries and returns structured rows.  
- The source is registered using the `sources.Register(sourceType, newConfig)` call in an `init()` function.  
[internal/sources/alloydbpg/alloydb_pg.go:15-93]()

---

### 1.2 Registration via `init()` and `imports.go` Wiring

- Each source package **must** contain an `init()` function that registers the source type with the global registry via:

  ```go
  func init() {
      if !sources.Register(SourceType, newConfig) {
          panic(fmt.Sprintf("source type %q already registered", SourceType))
      }
  }
  ```

- The `newConfig` function decodes YAML config into your `Config` struct.

- To make the source available application-wide, **add a blank import** of the source package for its side-effect registration in the `cmd/internal/imports.go` file. For example:

  ```go
  import (
      // ...
      _ "github.com/googleapis/mcp-toolbox/internal/sources/alloydbpg"
      // ...
  )
  ```
  
- This import management enables dynamic discovery without explicit manual registration calls.

--- 

### Data Flow Summary of a Source

```mermaid
flowchart TD
  A["tools.yaml config"] -->|YAML parse| B["SourceConfig struct (e.g. alloydbpg.Config)"]
  B -->|Initialize(ctx) called| C["Source struct (connection pool/client)"]
  C -->|RunSQL or other Source methods| D["Database or External Service"]

  style A fill:#f9f,stroke:#333,stroke-width:1px
  style B fill:#bbf,stroke:#333,stroke-width:1px
  style C fill:#bfb,stroke:#333,stroke-width:1px
  style D fill:#fcc,stroke:#333,stroke-width:1px
```

Sources:  
`internal/sources/alloydbpg/alloydb_pg.go:15-93`  
`cmd/internal/imports.go:14-110`  

---

## 2. Adding a New Tool

### 2.1 ToolConfig and Tool Interface with BaseTool

- A **Tool** is an executable action that operates on a source or independently.  

- Each tool must implement:
  - A `ToolConfig` struct describing the tool's YAML configuration schema.
  - A `Tool` struct implementing the `tools.Tool` interface, usually embedding `tools.BaseTool` for common functionality.

- The `Tool` interface requires these key methods:
  - `Name() string` - the identifier used to invoke the tool.
  - `Type() string` - the tool type used for categorization.
  - `Invoke(ctx, SourceProvider, ParamValues, AccessToken) (any, util.ToolboxError)` - the main execution entry point.
  - `ParseParams(inputs ParamValues) (ParamValues, util.ToolboxError)` - for validating and parsing params.

- `BaseTool` provides default implementations and helpers; embedding it gives robust basic behavior.

---

### 2.2 Manifest/McpManifest

- Tools advertise their capabilities, inputs, outputs, and metadata via manifests (`McpManifest`).

- You must provide manifest info for your tool for autogeneration and registration, specifying parameters and invocation details.

- The manifest is used by the MCP protocol layer to route calls and provide metadata.

---

### 2.3 Registration and Wiring in `imports.go`

- As with sources, tools require side-effect registration by importing their implementation packages in `cmd/internal/imports.go`.

- For example:

  ```go
  import (
      // ...
      _ "github.com/googleapis/mcp-toolbox/internal/tools/alloydb/alloydbcreatecluster"
      // ...
  )
  ```

- This mechanism enables the toolbox binary to discover all available tools dynamically.

---

## 3. Naming Conventions

Correct naming conventions are crucial for ensuring consistency and avoiding breaking changes.

| Name       | Description                                      | Conventions                                     | Notes                                  |
|------------|------------------------------------------------|------------------------------------------------|----------------------------------------|
| **Tool Name** | Unique identifier used by LLM to call tool    | snake_case (underscores), no product prefix     | User-customizable; change is non-breaking |
| **Tool Type** | Category/type defining tool family             | kebab-case (hyphens), product-prefixed          | Breaking changes if modified             |

Example:

```yaml
kind: tool
name: cancel_hotel         # Tool name (snake_case, LLM invocation)
type: postgres-sql         # Tool type (kebab-case with product prefix)
source: my_pg_source
```

You must follow these conventions strictly when adding prebuilt tools.

[DEVELOPER.md:98-141]()

---

## 4. Error Categorization in Tools

To align with MCP and agentic workflows:

| Error Category    | Description                             | Handling                                   | MCP Protocol Result              |
|-------------------|-------------------------------------|--------------------------------------------|---------------------------------|
| **Agent Error**   | Errors agent can fix (syntax, params) | Return error wrapped as `util.NewAgentError` | HTTP 200 + `isError: true` in result |
| **Server Error**  | Infrastructure errors (DB down, auth) | Return error wrapped as `util.NewClientServerError` | HTTP 500 + JSON-RPC Error       |

### Implementation Guidelines

- Implement `Invoke()` and `ParseParams()` methods to return `util.ToolboxError` for error handling.

- On validation failures or incorrect input, return `AgentError` to let the LLM attempt corrections.

- On critical failures (e.g., network failures), return `ClientServerError` to signal stopping.

#### Example snippet:

```go
func (t *MyTool) Invoke(ctx context.Context, sp tools.SourceProvider, params parameters.ParamValues, token tools.AccessToken) (any, util.ToolboxError) {
    res, err := t.db.Exec(ctx, params.SQL)
    if err != nil {
        // Driver error likely a syntax issue the LLM can fix
        return nil, util.NewAgentError("error executing SQL query", err)
    }
    return res, nil
}
```

[DEVELOPER.md:143-177]()

---

## 5. Testing Requirements

### 5.1 Unit Tests

- Add comprehensive **unit tests** beside your implementation files for parsing, connection creation, and method logic correctness.

- Use the standard `go test` conventions.

- Mock dependencies where feasible to isolate logic.

### 5.2 Integration Tests

- Integration tests for new sources or tools live under `tests/<source_or_tool_name>/`.

- Use provided test helpers (e.g., `RunToolInvokeTest`) to simulate tool invocation with realistic parameters.

- Tests must verify:
  - Configuration parsing correctness.
  - Connection establishment.
  - Invocation behavior including error paths.
  - Manifest correctness.

- Integration tests often require environment variables (e.g., project IDs, credentials) and real external connections.

---

## 6. Documentation Requirements

### 6.1 Doc Files

- For each new source or tool, provide relevant documentation files under `docs/en/integrations/<source_or_tool>/`.

- Write a **Reference Docs** file describing:
  - Source or tool overview.
  - Configuration options with schema references.
  - Detailed usage examples.
  - Error handling notes.
  - Testing and deployment notes if applicable.

### 6.2 Doc Styling and Placement

- Follow the markdown style and structure as existing docs.

- Include cross-links to MCP protocol, CLI usage, and YAML schema sections.

---

## Summary Workflow to Add a New Source or Tool

```mermaid
flowchart TD
  subgraph SourceAddition["Source Addition"]
    A1["Define SourceConfig struct"]
    A2["Implement Initialize() to produce Source"]
    A3["Implement Source interface methods"]
    A4["Add init() registration with sources.Register()"]
    A5["Add blank import to cmd/internal/imports.go"]
  end

  subgraph ToolAddition["Tool Addition"]
    B1["Define ToolConfig struct"]
    B2["Implement Tool struct embedding BaseTool"]
    B3["Implement Name(), Type(), Invoke(), ParseParams()"]
    B4["Provide McpManifest metadata"]
    B5["Add blank import to cmd/internal/imports.go"]
  end

  subgraph NamingAndErrors["Naming & Error Handling"]
    C1["Use snake_case tool name; kebab-case tool type"]
    C2["Return AgentError or ClientServerError as appropriate"]
  end

  subgraph TestingAndDocs["Testing & Documentation"]
    D1["Write unit tests next to implementation"]
    D2["Write integration tests in tests/ folder"]
    D3["Add docs in docs/en/integrations/"]
  end

  A1 --> A2 --> A3 --> A4 --> A5
  B1 --> B2 --> B3 --> B4 --> B5
  A5 --> C1
  B5 --> C1
  C1 --> C2 --> D1 --> D2 --> D3
```

---

## References and Further Reading

- Source example: `internal/sources/alloydbpg/alloydb_pg.go`  
- Tool naming and error handling: `DEVELOPER.md` (lines 98–177)  
- Imports registration: `cmd/internal/imports.go` (first ~110 lines)  
- Testing helpers and integration tests overview: `tests/dataplex/dataplex_integration_test.go`  
- Documentation site build and style: `GEMINI.md` (documentation sections)

---

**Sources**:  
- `internal/sources/alloydbpg/alloydb_pg.go:15-93`  
- `internal/sources/postgres/postgres.go:15-143`  
- `internal/sources/cloudsqlpg/cloud_sql_pg.go:15-182`  
- `internal/sources/cloudsqlmysql/cloud_sql_mysql.go:15-186`  
- `cmd/internal/imports.go:15-110`  
- `DEVELOPER.md:90-177`  
- `tests/dataplex/dataplex_integration_test.go:15-180`  
- `GEMINI.md:1-139`

---

# Page: Evaluation Harness (evals/) & Sample Tests

# Evaluation Harness (evals/) & Sample Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/evals.cloudbuild.yaml](.ci/evals.cloudbuild.yaml)
- [.ci/run_evals.sh](.ci/run_evals.sh)
- [.ci/sample_tests/pre_post_processing/go.integration.cloudbuild.yaml](.ci/sample_tests/pre_post_processing/go.integration.cloudbuild.yaml)
- [.ci/sample_tests/pre_post_processing/js.integration.cloudbuild.yaml](.ci/sample_tests/pre_post_processing/js.integration.cloudbuild.yaml)
- [.ci/sample_tests/pre_post_processing/py.integration.cloudbuild.yaml](.ci/sample_tests/pre_post_processing/py.integration.cloudbuild.yaml)
- [.ci/sample_tests/quickstart/go.integration.cloudbuild.yaml](.ci/sample_tests/quickstart/go.integration.cloudbuild.yaml)
- [.ci/sample_tests/quickstart/js.integration.cloudbuild.yaml](.ci/sample_tests/quickstart/js.integration.cloudbuild.yaml)
- [.ci/sample_tests/quickstart/py.integration.cloudbuild.yaml](.ci/sample_tests/quickstart/py.integration.cloudbuild.yaml)
- [.ci/sample_tests/run_tests.sh](.ci/sample_tests/run_tests.sh)
- [.ci/sample_tests/setup_hotels.sql](.ci/sample_tests/setup_hotels.sql)
- [.github/workflows/schedule_reporter.yml](.github/workflows/schedule_reporter.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/en/documentation/getting-started/local_quickstart_go.md](docs/en/documentation/getting-started/local_quickstart_go.md)
- [docs/en/documentation/getting-started/quickstart/go/genAI/quickstart.go](docs/en/documentation/getting-started/quickstart/go/genAI/quickstart.go)
- [docs/en/documentation/getting-started/quickstart/go/genkit/quickstart.go](docs/en/documentation/getting-started/quickstart/go/genkit/quickstart.go)
- [docs/en/documentation/getting-started/quickstart/go/langchain/quickstart.go](docs/en/documentation/getting-started/quickstart/go/langchain/quickstart.go)
- [evals/evalsets/bigquery.json](evals/evalsets/bigquery.json)
- [evals/evalsets/cloud-sql-mssql.json](evals/evalsets/cloud-sql-mssql.json)
- [evals/evalsets/cloud-sql-mysql.json](evals/evalsets/cloud-sql-mysql.json)
- [evals/evalsets/cloud-sql-postgres-admin.json](evals/evalsets/cloud-sql-postgres-admin.json)
- [evals/evalsets/cloud-sql-postgres-observability.json](evals/evalsets/cloud-sql-postgres-observability.json)
- [evals/evalsets/cloud-sql-postgres.json](evals/evalsets/cloud-sql-postgres.json)
- [evals/model_configs/claude_cli.yaml](evals/model_configs/claude_cli.yaml)
- [evals/model_configs/gemini_3.1_pro_model.yaml](evals/model_configs/gemini_3.1_pro_model.yaml)
- [evals/model_configs/gemini_cli.yaml](evals/model_configs/gemini_cli.yaml)
- [evals/run_configs/toolbox.yaml](evals/run_configs/toolbox.yaml)
- [evals/setup/bigquery.sh](evals/setup/bigquery.sh)
- [evals/setup/dispatch.sh](evals/setup/dispatch.sh)
- [evals/teardown/bigquery.sh](evals/teardown/bigquery.sh)
- [evals/teardown/cloud-sql-postgres-admin.sh](evals/teardown/cloud-sql-postgres-admin.sh)
- [evals/teardown/dispatch.sh](evals/teardown/dispatch.sh)

</details>



This page provides an in-depth technical overview of the evaluation harness used in the MCP Toolbox repository, located under the `evals/` directory. We will cover the EvalBench evaluation system—its core components like evalsets, model configurations, run configurations, and accompanying setup/teardown scripts. Additionally, we explain the integration with CI/CD pipelines via `.ci/run_evals.sh` and `.ci/evals.cloudbuild.yaml`, and highlight the quickstart and pre/post-processing sample test pipelines for practical usage. This page serves as a detailed technical guide bridging natural language concepts like "evaluation harness" to concrete code implementations.

---

## 1. Purpose and Scope

The evaluation harness in this repo is designed to run automated, configurable evaluation experiments against prebuilt Toolbox configurations. This allows validating that the system behaves as expected across different database backends and LLM models. Test scenarios are crafted as conversation flows (“evalsets”) which expect specific tool usage trajectories, facilitating systematic behavior testing and metric gathering.

The harness supports multiple LLM-based orchestration engines ("harnesses") such as Gemini CLI and Claude CLI, each having dedicated model configuration files. It is integrated tightly with the continuous integration (CI) pipeline for scheduled, pull-request, and nightly runs, ensuring quality and regressions are continuously checked.

---

## 2. Core Components and Their Roles

### 2.1 Evalsets (`evals/evalsets/`)

- **Description:** Evalsets are JSON files defining one or more scenarios that represent interaction sessions with the system.
- **Key contents per scenario:**
  - `id`: Unique scenario identifier.
  - `starting_prompt`: Initial user query.
  - `conversation_plan`: Explanation of conversation flow and success/failure criteria.
  - `expected_trajectory`: Ordered list of expected tool calls (e.g., `toolbox__list_instances`).
  - `kind`: Usually "tools", indicating these are tool-invocation focused tests.
  - `max_turns`: Maximum allowed conversational turns.

Evalsets model realistic conversational sequences to validate correct tool usage by the assistant. For example, `cloud-sql-postgres.json` includes scenarios auditing Cloud SQL Postgres instances by invoking database inspection tools in a required order.

### 2.2 Model Configurations (`evals/model_configs/`)

- YAML files specify how to instantiate an LLM-driven orchestration harness over the evalsets.
- Examples include:
  - `gemini_cli.yaml` for Gemini CLI orchestrator using a local Toolbox binary via stdio.
  - `claude_cli.yaml` for the Claude Code model CLI orchestrator.

These configurations specify concurrency limits, environment variables (to provide credentials and region data), what binary or API client to run, and setup environment for the harness subprocess. Special care is given to environment variable whitelisting to enable auth-sensitive keys only where required.

### 2.3 Run Configurations (`evals/run_configs/`)

- Defines the orchestrator to use over an evalset and how to report results.
- The main shared run config is `toolbox.yaml`, which references:
  - The dataset/evalset to run (`EVAL_DATASET` environment variable).
  - The eval harness model config (`EVAL_MODEL_CONFIG` environment variable).
  - Setup and teardown scripts.
  - Scorer configurations for automatic quality metrics collection including trajectory matching, goal completion, and behavioral metrics.
  - Reporting, typically to BigQuery for aggregated analytics.

The run config orchestrates the full evaluation lifecycle and reporting integration, focusing on consistent execution across all harnesses.

### 2.4 Setup and Teardown Scripts (`evals/setup/`, `evals/teardown/`)

- Setup scripts prepare the environment pre-evaluation, e.g., initialize datasets, create database schemas, or seed data.
- Teardown scripts clean up resources to avoid conflicts or resource leaks post-evaluation.
- The main dispatcher scripts dynamically select specific setup/teardown scripts based on the `TOOLBOX_PREBUILT` environment variable, linking the evaluation lifecycle tightly to the selected prebuilt config.

### 2.5 CI Integration ( `.ci/run_evals.sh` and `.ci/evals.cloudbuild.yaml` )

- `.ci/run_evals.sh` is a Bash script that acts as the entrypoint inside Cloud Build worker images. It:
  - Validates required environment variables and credentials.
  - Copies the eval files into the working directory expected by EvalBench.
  - Loops over all specified harnesses, running each against the configured evalset.
  - Collects and moves evaluation results to a shared workspace directory.
  - Supports a `--check-any` mode to quickly detect whether any evals should run based on changed files.
  - Provides robust error handling and reporting signals for CI failure detection.

- `.ci/evals.cloudbuild.yaml` is a Cloud Build specification defining multiple steps:
  - Detect changes in relevant directories and files to gate eval execution on pull requests.
  - Build the Toolbox binary.
  - Warm cache by pulling the EvalBench container image.
  - Execute eval steps for various database prebuilt configs (Cloud SQL Postgres, MySQL, BigQuery, etc.) with credentials injected.
  - Leverage `allowFailure` flags to enable partial failure without blocking the entire build.

This CI integration ensures evaluations run frequently and automatically against multiple supported databases and models.

### 2.6 Sample Test Pipelines (`.ci/sample_tests/`)

- These are demonstration test pipelines focused on:
  - Quickstart example integrations (`quickstart/`).
  - Pre-processing and post-processing integration tests (`pre_post_processing/`).
- These tests can run against the running Toolbox server in Go, Python, or JavaScript environments.
- `.ci/sample_tests/run_tests.sh` is the common script that orchestrates:
  - Installing dependencies.
  - Starting cloud proxies and the Toolbox server.
  - Setting up database tables with SQL.
  - Running native tests (e.g., using Go’s `go test`, Python’s `pytest`, Node’s `node --test`) or running agents directly.
  - Cleaning up background processes.

Sample tests validate actual Toolbox workflows programmatically and serve as integration verification for users and developers.

---

## 3. Data Flow and Execution Lifecycle

```mermaid
flowchart TD
  A["CI Trigger / Developer Run"] --> B[".ci/evals.cloudbuild.yaml (Cloud Build)"]
  B --> C["Build Toolbox Binary & Pull EvalBench Image"]
  C --> D["Run /ci/run_evals.sh for Each Database Prebuilt Config"]
  D --> E["EvalBench Harness"]
  E --> F["Load Evalset JSON & Model Config YAML"]
  F --> G["Setup Script (evals/setup/dispatch.sh)"]
  G --> H["LLM Harness (gemini_cli or claude_cli) Executes Scenarios"]
  H --> I["Scenario Conversation Flows -> Tool Invocations"]
  I --> J["Toolbox MCP Server (Tool Invokes on Database)"]
  J --> K["Response Collected by Harness"]
  K --> L["Score & Report Using Configured Scorers"]
  L --> M["Teardown Script (evals/teardown/dispatch.sh)"]
  M --> N["Results Saved to /workspace/results"]
  N --> O["Cloud Build Aggregates Reports / Stores Artifacts"]
```

**Explanation:**

- The process starts in Cloud Build or manually invoking the `.ci/run_evals.sh`.
- The evalset JSON and harness model config YAML files are loaded into EvalBench.
- The configured setup script prepares the target system.
- The LLM orchestrator runs, simulating a conversation based on scenarios, driving Tool calls through the Toolbox MCP server.
- Results and tool call trajectories are scored automatically.
- A cleanup teardown releases any reserved resources.
- Artifacts are stored for reporting and analysis.

Sources: `.ci/evals.cloudbuild.yaml:22-153`, `.ci/run_evals.sh:1-156`, `evals/run_configs/toolbox.yaml:1-61`, `evals/model_configs/gemini_cli.yaml:1-48`, `evals/model_configs/claude_cli.yaml:1-77`, `evals/evalsets/cloud-sql-postgres.json:1-73`

---

## 4. Key Files and Their Functions

| File | Purpose | Highlights |
|-------|---------|------------|
| `evals/evalsets/*.json` | Defines conversational test scenarios | Structured scenario JSONs specifying prompts, expected tool call trajectories, success conditions |
| `evals/model_configs/*.yaml` | Harness configurations specifying LLM clients | They define the CLI or API command, concurrency, environment, and starting binary |
| `evals/run_configs/toolbox.yaml` | Orchestrates how an evalset + harness run together | Sets evaluator scripts, scoring config, reporting destination, used by `run_evals.sh` |
| `evals/setup/dispatch.sh` | Selects and runs per-prebuilt setup script | Prepares DB or test environment depending on the config |
| `evals/teardown/dispatch.sh` | Selects and runs teardown: resource cleanup | Runs after evals to delete test data or close connections |
| `.ci/run_evals.sh` | Bash script run by Cloud Build steps | Validates env, copies eval files, runs tests per harness, collects results |
| `.ci/evals.cloudbuild.yaml` | CI Cloud Build config for evals | Includes steps for building toolbox, pulling images, and running evals for DBs |
| `.ci/sample_tests/run_tests.sh` | Sample quickstart/pre-post test orchestrator | Installs deps, starts proxies, toolbox server, runs tests in Go/JS/Python |

Sources: `.ci/run_evals.sh:1-156`, `.ci/evals.cloudbuild.yaml:1-178`, `evals/run_configs/toolbox.yaml:1-61`, `.ci/sample_tests/run_tests.sh:1-204`

---

## 5. EvalBench Harness: Natural Language to Code Mapping

```mermaid
graph LR
  NL_Nodes["Natural Language Concepts"] -->|Mapped to| Code_Entities["Code Entities"]
  
  subgraph "EvalBench Harness Concepts"
    EL["Evalsets (Scenario Definitions)"]
    MC["Model Configs (gemini_cli.yaml, claude_cli.yaml)"]
    RC["Run Configs (toolbox.yaml)"]
    ST["Setup/Teardown Scripts (dispatch.sh)"]
    CI["CI Runner (.ci/run_evals.sh, .ci/evals.cloudbuild.yaml)"]
  end
  
  subgraph "Codebase Artifacts"
    JSON["evals/evalsets/*.json"]
    YAML_MC["evals/model_configs/*.yaml"]
    YAML_RC["evals/run_configs/toolbox.yaml"]
    SH_SETUP["evals/setup/dispatch.sh"]
    SH_TEARDOWN["evals/teardown/dispatch.sh"]
    SCRIPT_RUN_EVALS[".ci/run_evals.sh"]
    CLOUDBUILD[".ci/evals.cloudbuild.yaml"]
  end

  EL --> JSON
  MC --> YAML_MC
  RC --> YAML_RC
  ST --> SH_SETUP
  ST --> SH_TEARDOWN
  CI --> SCRIPT_RUN_EVALS
  CI --> CLOUDBUILD
```

This diagram bridges the conceptual evaluation system terms into concrete files and code entities where they are implemented, helping contributors quickly locate relevant code to modify or extend.

Sources: See previous sections sources.

---

## 6. Quickstart and Pre/Post-Processing Sample Tests

These tests are complementary to the core EvalBench harness. They serve as simple demonstrations and integration verification for the toolbox in multiple programming languages.

### 6.1 Purpose

- Validate environment setup (database, proxies).
- Validate native test execution for sample quickstart and advanced pipelines.
- Showcase usage of pre/post processing hooks for agent orchestration pipelines in Python, JavaScript, and Go.
- Run in isolated, reproducible Cloud Build steps.

### 6.2 Implementation Details

- `.ci/sample_tests/run_tests.sh` script executes the test suite.
  - Installs required system packages.
  - Starts Cloud SQL Proxy.
  - Launches the Toolbox server with a provided `tools.yaml` config.
  - Executes SQL setup script for test data.
  - Detects test directories by scanning for agent files (e.g., `quickstart.go`, `quickstart.py`, `quickstart.js`).
  - Runs native or agent tests depending on language.
  - Cleans up spawned processes after test completion.

- Cloud Build YAML files like `.ci/sample_tests/quickstart/go.integration.cloudbuild.yaml` define container images (e.g., `golang:1`), environment variables, secrets injection, and timeouts for the tests.

- Supported languages include Go, Python, and JavaScript ensuring broad developer support.

### 6.3 Sample Data Flow in Quickstart Test Runs

```mermaid
flowchart TD
  A["Cloud Build Step (e.g., go.integration.cloudbuild.yaml)"]
  A --> B["Runs .ci/sample_tests/run_tests.sh"]
  B --> C["Installs deps & Cloud SQL Proxy"]
  C --> D["Starts Toolbox server with tools.yaml"]
  D --> E["Executes SQL setup script on test DB"]
  E --> F["Discovers agent test files in TARGET_ROOT"]
  F --> G{For each test file}
  G -->|Python| H["Run tests with pytest or agent.py"]
  G -->|JavaScript| I["Run tests with node --test or agent.js"]
  G -->|Go| J["Run tests with go test or go run agent.go"]
  H & I & J --> K["Report test results & clean up"]
```

Sources: `.ci/sample_tests/run_tests.sh:1-204`, `.ci/sample_tests/quickstart/go.integration.cloudbuild.yaml:1-53`

---

## 7. Summary

The evaluation harness under `evals/` is a comprehensive system combining:

- **Evalsets:** Detailed scenario-based tests in JSON.
- **Model configs:** Orchestration clients and environment setup.
- **Run configs:** Test lifecycle and scoring.
- **Setup/teardown scripts:** Environment preparation and cleanup.
- **CI integration:** Automated cloud builds to run these end-to-end.
- **Sample tests:** Quickstart and pre/post-processing tests demonstrating toolbox integration in multiple languages.

Together, these components enable reliable, automated validation of the MCP Toolbox's behavior across databases and language model orchestrators. Understanding their mapping into concrete files and scripts accelerates effective contributions and maintenance.

---

## Appendix: Key Entry Points for Contributors

| Intent | Starting Point |
|--------|----------------|
| Add new scenario or edit existing tests | `evals/evalsets/*.json` |
| Add or modify LLM harness config | `evals/model_configs/*.yaml` |
| Adjust run orchestration or evaluation scoring | `evals/run_configs/toolbox.yaml` |
| Customize setup or teardown step | `evals/setup/dispatch.sh`, `evals/teardown/dispatch.sh` |
| Debug CI eval failures or add new DB evals | `.ci/run_evals.sh`, `.ci/evals.cloudbuild.yaml` |
| Investigate sample quickstart tests | `.ci/sample_tests/run_tests.sh` and `.ci/sample_tests/*.cloudbuild.yaml` |

---

Sources:
- `.ci/run_evals.sh:1-156`  
- `.ci/evals.cloudbuild.yaml:1-178`  
- `evals/run_configs/toolbox.yaml:1-61`  
- `evals/model_configs/gemini_cli.yaml:1-48`  
- `evals/model_configs/claude_cli.yaml:1-77`  
- `evals/evalsets/cloud-sql-postgres.json:1-73`  
- `.ci/sample_tests/run_tests.sh:1-204`  
- `.ci/sample_tests/quickstart/go.integration.cloudbuild.yaml:1-53`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/integration.cloudbuild.yaml](.ci/integration.cloudbuild.yaml)
- [.ci/test_with_coverage.sh](.ci/test_with_coverage.sh)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/auto-label.yaml](.github/auto-label.yaml)
- [.github/blunderbuss.yml](.github/blunderbuss.yml)
- [.github/labels.yaml](.github/labels.yaml)
- [.golangci.yaml](.golangci.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [DEVELOPER.md](DEVELOPER.md)
- [GEMINI.md](GEMINI.md)
- [README.md](README.md)
- [cmd/internal/flags.go](cmd/internal/flags.go)
- [cmd/root.go](cmd/root.go)
- [cmd/root_test.go](cmd/root_test.go)
- [cmd/version.txt](cmd/version.txt)
- [docs/en/integrations/bigtable/prebuilt-configs/_index.md](docs/en/integrations/bigtable/prebuilt-configs/_index.md)
- [docs/en/integrations/bigtable/prebuilt-configs/bigtable.md](docs/en/integrations/bigtable/prebuilt-configs/bigtable.md)
- [gemini-extension.json](gemini-extension.json)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/prebuiltconfigs/prebuiltconfigs_test.go](internal/prebuiltconfigs/prebuiltconfigs_test.go)
- [internal/prebuiltconfigs/tools/bigtable.yaml](internal/prebuiltconfigs/tools/bigtable.yaml)
- [internal/server/api.go](internal/server/api.go)
- [internal/server/api_test.go](internal/server/api_test.go)
- [internal/server/common_test.go](internal/server/common_test.go)
- [internal/server/config.go](internal/server/config.go)
- [internal/server/mcp.go](internal/server/mcp.go)
- [internal/server/mcp/v20241105/method.go](internal/server/mcp/v20241105/method.go)
- [internal/server/mcp/v20250326/method.go](internal/server/mcp/v20250326/method.go)
- [internal/server/mcp/v20250618/method.go](internal/server/mcp/v20250618/method.go)
- [internal/server/mcp/v20251125/method.go](internal/server/mcp/v20251125/method.go)
- [internal/server/mcp_test.go](internal/server/mcp_test.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/telemetry/telemetry.go](internal/telemetry/telemetry.go)
- [internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation_test.go](internal/tools/alloydb/alloydbwaitforoperation/alloydbwaitforoperation_test.go)
- [internal/tools/tools.go](internal/tools/tools.go)
- [internal/tools/tools_test.go](internal/tools/tools_test.go)
- [internal/util/util.go](internal/util/util.go)
- [internal/util/util_test.go](internal/util/util_test.go)
- [maintainer-playbook.md](maintainer-playbook.md)
- [server.json](server.json)
- [tests/alloydb/alloydb_wait_for_operation_test.go](tests/alloydb/alloydb_wait_for_operation_test.go)
- [tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go](tests/cloudsqlpg/cloud_sql_pg_vectorassist_test.go)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the MCP Toolbox for Databases project. It explains their roles, implementation details, data flows, and relationships among key entities with references to relevant source files and line ranges.

---

## Core Entities

### Source
- **Definition:** A **Source** represents a connection to a specific database or data backend. It abstracts low-level communication including authentication (IAM, OIDC, etc.), connection pooling, and driver interactions.
- **Implementation:** The `Source` interface is defined in `internal/sources/sources.go`. Initialization is performed via its `Initialize` method.
- **Configuration:** Sources are declared as `kind: source` in the `tools.yaml` file, represented by `SourceConfig` structures.
- **Registration:** Source implementations register themselves via their package `init()` functions and are instantiated by the server during startup.
- **Role:** Sources provide the connection handles that **Tools** use to interact with specific databases.

**Code Pointers:**
- Interfaces: [internal/sources/sources.go:40-80]()
- Initialization: `Server.InitializeConfigs` builds `sourcesMap` by calling `sc.Initialize()` for each source config [internal/server/server.go:110-130]().
- Config mapping: represented in `ServerConfig.SourceConfigs` [internal/server/config.go:171-177]().

---

### Tool
- **Definition:** A **Tool** is a runnable action exposed by the Toolbox server, performing operations such as SQL query execution, schema inspection, data aggregation, or external calls.
- **Implementation:** Defined by the `Tool` interface in `internal/tools/tools.go`. Tools encapsulate invocation logic through an `Invoke` method which executes the desired operation against a Source.
- **Name vs Type:** Toolbox differentiates **Tool Name** (unique identifier used by LLMs/clients) and **Tool Type** (category defining the implementation such as `postgres-sql`) with distinct naming conventions.
- **Invocation:** The `Invoke(ctx, SourceProvider, params, token)` method executes the action. Tools parse parameters, perform database operations, and return results or errors.
- **Error Handling:** Tools return typed errors (`AgentError` vs `ServerError`) to distinguish user-fixable errors from infrastructure failures.

**Code Pointers:**
- Interface and base implementations: [internal/tools/tools.go:10-85]()
- Invocation conventions and error categorization: [DEVELOPER.md:140-177]()
- Tool config schema: `kind: tool` and `toolConfigs` in `ServerConfig` [internal/server/config.go:174-178]()

---

### Toolset / Group
- **Definition:** A **Group** (previously called Toolset) is a logical collection of Tools and Prompts exposed to MCP clients as a coherent component.
- **Implementation:** Groups are represented by `Group` structs and configurations via `GroupConfig`. Legacy `kind: toolset` configs map into groups at unmarshalling.
- **Purpose:** Organizes multiple related Tools/Prompts for simplified discovery and invocation by agents.
- **Loading:** Groups are initialized at server startup and held in a registry for lookup.

**Code Pointers:**
- Group config and types: [internal/server/config.go:178-179]()
- Initialization: [internal/server/server.go:189-193]()

---

### Prompt
- **Definition:** A **Prompt** is a reusable text or templated instruction set intended to guide the behavior of LLMs during invocations, including system messages or conversation context.
- **Implementation:** The `Prompt` interface is implemented by prompt kinds under `internal/prompts`. Prompts can be regular or custom and support parameterization.
- **Management:** Prompts are configured in `tools.yaml` (`kind: prompt`) and initialized to concrete instances.
- **Usage:** Exposed via MCP for clients to retrieve and embed in AI workflows.

**Code Pointers:**
- Interface and configs: [internal/prompts/prompts.go:20-70]() (implied by imports)
- Configuration: [internal/server/config.go:175-176]()
- Initialization: [internal/server/server.go:193-207]()

---

### Resource & Resource Template
- **Resource:** Represents external data or files that may be referenced by Tools or Prompts. Includes file/text resources or UI resources.
- **ResourceTemplate:** Parameterized templates that generate concrete Resource instances dynamically.
- **Management:** Resources and Templates declared as `kind: resource` and `kind: resourceTemplate` respectively in `tools.yaml`.
- **Usage:** Enables referencing external data assets or UI elements in tool workflows.

**Code Pointers:**
- Resource configs: [internal/server/config.go:176-177]()
- Resource interface: [internal/resources/resources.go]()

---

### AuthService
- **Definition:** An **AuthService** abstracts authentication providers used by the server and tools to authorize access. Includes Google OIDC, generic JWT, and others.
- **Implementation:** Implementations reside under `internal/auth` subpackages and satisfy the `AuthService` interface.
- **Configuration:** Declared as `kind: authService` in configs with provider-specific fields.
- **Usage:** Used by Toolbox and Tools to validate credentials and enforce security.

**Code Pointers:**
- AuthService interface and configs: [internal/server/config.go:172-174]()
- Initialization: [internal/server/server.go:137-157]()

---

### AgentError
- **Definition:** An error type representing user-input or execution errors (e.g., malformed SQL, invalid params) that the LLM or agent can attempt to fix.
- **Contrast:** Contrasts with `ServerError` which are infrastructure or system failures.
- **Behavior:** When Tools return `AgentError`, the MCP response includes `isError: true`, signaling the client this is a recoverable problem.
- **Implementation:** Defined as typed errors in `internal/util/errors.go`.
- **Usage:** Tools are encouraged to wrap error cases accordingly in `Invoke` and `ParseParams`.

**Code Pointers:**
- Error types and usage: [DEVELOPER.md:145-177]() (section on error handling)
- Implementation hints: [internal/util/util.go]()

---

### writeMode
- **Definition:** A mode parameter that controls how write operations behave in some tools, e.g., insert vs update vs upsert or transactional behavior.
- **Context:** Commonly used in SQL execute tools for controlling data mutations safely.
- **Implementation:** Enumerated or string parameters passed via invocation parameters and enforced by tool logic.

**Code Pointers:**
- Usage in SQL execute tools: [internal/tools/postgres/postgresexecutesql/postgresexecutesql.go]() (implied)

---

### Template Parameters
- **Definition:** Dynamic placeholders allowed in Tool or Prompt configurations which are resolved dynamically at invocation time.
- **Usage:** Enables templated SQL or text containing variables substituted from invocation parameters.
- **Implementation:** Tools parse and render template parameters when building queries or prompt texts.

**Code Pointers:**
- Template param support in tools: [internal/tools/tools.go]()
- Template param evaluation: [tests/tool.go:40-80]() (test helpers)

---

### PRM (Protected Resource Metadata)
- **Definition:** A JSON-based metadata document following [RFC 9728](https://datatracker.ietf.org/doc/html/rfc9728) naming the protected resources offered by the server and their access methods.
- **Usage:** Exposed by MCP Toolbox via a dedicated MCP endpoint to facilitate authentication discovery by clients.
- **Implementation:** The server can auto-generate or serve a manual PRM file specified by config.

**Code Pointers:**
- PRM handling in server config: [internal/server/config.go:95-96]()
- MCP PRM endpoint enabled in server [internal/server/server.go:61,69-72]()

---

### Prebuilt Config
- **Definition:** Prepackaged YAML configurations for common databases and toolsets that are embedded and shipped with Toolbox. They can be enabled via `--prebuilt` CLI flag, providing ready-made tools and sources without manual config.
- **Examples:** `postgres`, `bigquery`, `alloydb-postgres`, `elasticsearch`.
- **Usage:** Enables quick startup with tested, generic tool configurations to interact with a given database.
- **Locations:** Embedded YAMLs reside under `internal/prebuiltconfigs/`.

**Code Pointers:**
- Reference: README [README.md:69-104]()
- Embedded YAMLs: [internal/prebuiltconfigs/]()

---

### EvalBench
- **Definition:** The evaluation harness under `evals/` designed for model and tool testing via defined `evalsets` and configurations to run test pipelines.
- **Purpose:** Allows automated correctness and performance benchmarking of tools and prompts using real or synthetic inputs.
- **Implementation:** Includes run configs, setup/teardown scripts, and CI integration.

**Code Pointers:**
- Dev Guide references: [DEVELOPER.md:300-340]() (implied)
- Tests invoking EvalBench: [tests/]()

---

## MCP Protocol and Server Infrastructure

### MCP (Model Context Protocol)
- **Definition:** MCP is a JSON-RPC based communication protocol standard enabling clients (LLM agents, IDEs) to interact with servers exposing data sources and tools.
- **Versioning:** The Toolbox supports multiple MCP spec versions: `v20241105`, `v20250326`, and `v20260728`.
- **Transport:** Supports HTTP-based JSON-RPC, SSE (Server-Sent Events), and stdio transports.
- **Implementation:** MCP protocol handling is located in `internal/server/mcp.go` and versioned subpackages.

**Code Pointers:**
- MCP handling and SSE sessions: [internal/server/mcp.go:30-123]()
- MCP version modules: [internal/server/mcp/v20241105/method.go]()

---

### PrimitiveManager
- **Definition:** Central registry used by the server to manage and look up instances of all running Primitives: Sources, Tools, AuthServices, EmbeddingModels, Prompts, Resources, and Groups.
- **Functionality:** Supports atomic updating/reloading of primitives on config changes, ensuring thread-safe consistent lookups during runtime invocations.
- **Implementation:** Implemented in [internal/server/primitives/primitives.go](), with accessors like `GetTool(name string)`.

**Code Pointers:**
- Setting primitives at reload: [cmd/root.go:142-150]()
- PrimitiveManager structure and methods: [internal/server/primitives/primitives.go]()

---

### Server
- **Role:** Main executable server struct maintaining HTTP listeners, routers, primitive manager, telemetry, and auth handling.
- **Lifecycle:** Initializes config primitives, sets up MCP transports, HTTP handlers, and starts listening.
- **Config:** Server config parameters defined in `ServerConfig` struct.
- **Instrumentation:** Integrates with OpenTelemetry for tracing and metrics.
- **Reloading:** Supports dynamic reloading of YAML config files with validation.

**Code Pointers:**
- Server struct and initialization: [internal/server/server.go:56-193]()
- Configuration struct: [internal/server/config.go:40-117]()
- Dynamic reload validation: [cmd/root.go:135-181]()

---

## Abbreviations and Terminology Table

| Term           | Description | Code Reference/Context                          |
|----------------|-------------|------------------------------------------------|
| **MCP**        | Model Context Protocol, JSON-RPC protocol spec implemented in Toolbox. | [internal/server/mcp.go]()           |
| **SSE**        | Server-Sent Events, MCP transport for streaming. | [internal/server/mcp.go:50-62]()         |
| **PRM**        | Protected Resource Metadata (RFC 9728) for auth resources exposure. | [internal/server/config.go:95-96]()  |
| **OIDC**       | OpenID Connect, used by Google and Generic AuthServices. | [internal/auth/google/google.go]()   |
| **AgentError** | Agent-fixable errors returned by Tools (syntax, missing data). | [DEVELOPER.md:148-159]()               |
| **ServerError**| Infrastructure or internal fatal errors from Tools. | [DEVELOPER.md:153-166]()               |
| **writeMode**  | Parameter controlling write operation behaviors in Tools. | Implied in tool exec code [internal/tools/]() |
| **EmbeddingModel** | Abstraction for vector embedding models used for semantic parameter embedding. | [internal/embeddingmodels/embeddingmodels.go]() |
| **Toolset/Group** | Grouping of Tools and Prompts exposed as a single logical entity. | [internal/group/group.go]()            |
| **Prompt**     | Template or instruction text guiding LLM responses. | [internal/prompts/prompts.go]()        |
| **Prebuilt Config** | Packaged YAML tool/source configurations included in the repo for quick start. | [internal/prebuiltconfigs/]()          |
| **EvalBench**  | Evaluation framework to run tests on models and tools. | [evals/] (context from DEVELOPER.md)  |

---

## Diagrams

### Diagram 1: Natural Language Space to Code Entities

```mermaid
graph TD
  subgraph "Natural Language Space"
    NLInput["User Input: 'Show me the top 10 orders'"]
  end

  subgraph "MCP Client Space"
    LLM["LLM Client selects Tool"]
  end

  subgraph "MCP Toolbox Server"
    MCPHandler["internal/server/mcp.go: MCP JSON-RPC Handler"]
    PrimitiveMgr["internal/server/primitives.PrimitiveManager"]
    ToolInvoker["internal/tools.Tool.Invoke()"]
    SourceConn["internal/sources.Source.Initialize()"]
  end

  subgraph "Database Backend"
    Database["Relational DB / NoSQL DB"]
  end

  NLInput --> LLM
  LLM -->|MCP RPC call| MCPHandler
  MCPHandler --> PrimitiveMgr
  PrimitiveMgr --> ToolInvoker
  ToolInvoker --> SourceConn
  SourceConn --> Database
```

**Sources:** [internal/server/mcp.go:150-193](), [internal/server/primitives/primitives.go](), [internal/tools/tools.go](), [internal/sources/sources.go](), [DEVELOPER.md:170-177]()

---

### Diagram 2: Configuration to Runtime Initialization

```mermaid
graph LR
  subgraph "Configuration Files / Flags"
    YAML_Config["tools.yaml / --prebuilt YAML"]
  end

  subgraph "Server Initialization"
    ParseConfig["server.UnmarshalPrimitiveConfig()"]
    InitConfigs["server.InitializeConfigs()"]
  end

  subgraph "Runtime Entities (PrimitiveManager)"
    Sources["sources.Source"]
    Tools["tools.Tool"]
    AuthServices["auth.AuthService"]
    Embeddings["embeddingmodels.EmbeddingModel"]
    Prompts["prompts.Prompt"]
    Resources["resources.Resource"]
    Groups["group.Group"]
  end

  YAML_Config --> ParseConfig
  ParseConfig --> InitConfigs
  InitConfigs --> Sources
  InitConfigs --> Tools
  InitConfigs --> AuthServices
  InitConfigs --> Embeddings
  InitConfigs --> Prompts
  InitConfigs --> Resources
  InitConfigs --> Groups

  Sources --> PrimitiveMgr["PrimitiveManager"]
  Tools --> PrimitiveMgr
  AuthServices --> PrimitiveMgr
  Embeddings --> PrimitiveMgr
  Prompts --> PrimitiveMgr
  Resources --> PrimitiveMgr
  Groups --> PrimitiveMgr
```

**Sources:** [internal/server/config.go:165-179](), [internal/server/server.go:110-193](), [cmd/root.go:142-150](), [internal/server/primitives/primitives.go]()

---

## Summary

This glossary defines the foundational entities and concepts in the MCP Toolbox codebase, showing how user input traverses through MCP clients to invoke configured tools backed by database sources, mediated by authenticated services and shaped by prompts and resource data. It clarifies error handling conventions and core implementation packages, serving as an essential reference for both users and contributors to the system.

---

# References
- Source interface and initialization: `internal/sources/` [internal/server/server.go:110-130](), [internal/sources/sources.go]()
- Tool interface and error handling: [internal/tools/tools.go](), [DEVELOPER.md:140-177]()
- Prompt and resource configuration: [internal/server/config.go:175-178](), [internal/prompts/prompts.go]()
- Auth service implementations: [internal/auth/google/google.go](), [internal/auth/generic/generic.go]()
- PrimitiveManager methods: [internal/server/primitives/primitives.go]()
- MCP protocol handling: [internal/server/mcp.go:50-123](), [internal/server/mcp/v20241105/method.go]()
- Prebuilt configs location: [internal/prebuiltconfigs/]()
- CLI root and reload logic: [cmd/root.go:135-181]()

**Sources:**  
[cmd/root.go:135-181](), [internal/server/server.go:56-193](), [internal/server/config.go:40-179](), [internal/tools/tools.go:1-85](), [DEVELOPER.md:98-177](), [internal/server/mcp.go:50-123](), [internal/server/primitives/primitives.go](), [internal/sources/sources.go](), [README.md:69-104](), [internal/prebuiltconfigs/]()