<!-- source: DeepWiki mcp.deepwiki.com · repo googleapis/mcp-toolbox · page 2 Server Architecture · fetched 2026-11-19 -->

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

