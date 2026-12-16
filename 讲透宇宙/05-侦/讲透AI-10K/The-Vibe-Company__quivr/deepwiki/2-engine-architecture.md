<!-- source: DeepWiki mcp.deepwiki.com · repo The-Vibe-Company/quivr · page 2 Engine Architecture · fetched 2026-11-19 -->

# Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/client.gen.go](client/client.gen.go)
- [cmd/quivr/main_test.go](cmd/quivr/main_test.go)
- [contracts/http/v0/examples.json](contracts/http/v0/examples.json)
- [contracts/http/v0/openapi.yaml](contracts/http/v0/openapi.yaml)
- [docs-site/guides/search.mdx](docs-site/guides/search.mdx)
- [docs-site/openapi.yaml](docs-site/openapi.yaml)
- [docs-site/reference/configuration.mdx](docs-site/reference/configuration.mdx)
- [docs/reference/http-api.md](docs/reference/http-api.md)
- [internal/app/audit_config.go](internal/app/audit_config.go)
- [internal/app/backfill.go](internal/app/backfill.go)
- [internal/app/config_error.go](internal/app/config_error.go)
- [internal/app/monitoring.go](internal/app/monitoring.go)
- [internal/app/monitoring_test.go](internal/app/monitoring_test.go)
- [internal/app/process_config.go](internal/app/process_config.go)
- [internal/app/prune.go](internal/app/prune.go)
- [internal/app/run.go](internal/app/run.go)
- [internal/app/tls.go](internal/app/tls.go)
- [internal/logging/logger.go](internal/logging/logger.go)
- [internal/logging/logger_test.go](internal/logging/logger_test.go)
- [internal/transport/generated/transport.gen.go](internal/transport/generated/transport.gen.go)
- [internal/transport/httpapi/api.go](internal/transport/httpapi/api.go)

</details>



The Quivr engine runs as a unified Go binary with three distinct operational roles: `api` (serving HTTP clients and public endpoints), `worker` (processing asynchronous ingestion, background tasks, and Temporal orchestration workflows), and `migrate` (applying PostgreSQL schema migrations and initial indexes) [docs-site/reference/configuration.mdx:7-8](). 

The engine bootstrap sequence is coordinated by `Run()` in `internal/app/run.go`, which handles command dispatch, decodes configuration strictly into the `Config` struct, sets up OpenTelemetry telemetry, and orchestrates clean signal handling and graceful shutdowns [internal/app/run.go:1-133]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["API Process Role"]
    B["Worker Process Role"]
    C["Migration CLI Role"]
  end
  subgraph "Code Entity Space"
    D["app.Run internal/app/run.go"]
    E["workqueue.Worker internal/workqueue/"]
    F["postgres.Migrate internal/adapters/postgres/"]
  end
  A --> D
  B --> D
  C --> F
```

Sources: `internal/app/run.go:1-133`, `docs-site/reference/configuration.mdx:7-8`

---

## 2.1. Application Bootstrap and Configuration

The application bootstrap initializes foundational services by reading a unified JSON configuration file specified via the `QUIVR_CONFIG` environment variable [docs-site/reference/configuration.mdx:7-10](). The `internal/app` package handles strict configuration decoding, command dispatch (`run.go`), PostgreSQL database wiring (`postgres`), object storage initialization (`s3`), vector indexing adapters (`weaviate`), TLS configurations, and log directory routing [internal/app/run.go:53-125]().

For detailed information on configuration fields, strict decoding policies, and wiring specifics, see [Application Bootstrap and Configuration](#2.1).

Sources: `internal/app/run.go:53-125`, `docs-site/reference/configuration.mdx:7-10`

---

## 2.2. HTTP API Layer

The HTTP API layer processes incoming client requests using a multiplexed router built on top of generated strict server interfaces [internal/transport/httpapi/api.go:98-125](). Handlers defined in `internal/transport/httpapi` enforce authentication via bearer keys mapped to corpus scopes, bound request timeouts, concurrency limits for heavy search and facet operations, and return structured errors mapped from the public error catalog (`publicerr`) [internal/transport/httpapi/api.go:127-193]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    H1["HTTP Client Request"]
    H2["Bearer Token Authentication"]
    H3["OpenAPI Strict Routing"]
  end
  subgraph "Code Entity Space"
    I1["httpapi.API.serve internal/transport/httpapi/api.go"]
    I2["httpapi.API.serveAccess internal/transport/httpapi/api.go"]
    I3["transport.HandlerWithOptions internal/transport/generated/transport.gen.go"]
  end
  H1 --> I1
  H2 --> I2
  H3 --> I3
```

For detailed protocol definitions, change feed polling and Server-Sent Events (SSE) streaming, webhooks, and Model Context Protocol (MCP) surfaces, see [HTTP API Layer](#2.2).

Sources: `internal/transport/httpapi/api.go:98-193`, `contracts/http/v0/openapi.yaml:1-50`, `internal/transport/generated/transport.gen.go:1-20`

---

## 2.3. Background Workers and Orchestration

Background worker processes consume queued operations and execute durable asynchronous workflows using Temporal (`internal/orchestration/temporal`) [internal/app/run.go:38](). Workers manage ingestion batches, dispatch connector polling tasks across live and bulk queues, track workqueue backlogs, and enforce retry policies for external integrations [docs-site/reference/configuration.mdx:15-16]().

For details on queue concurrency, Temporal workflow definitions, and backlog telemetry metrics, see [Background Workers and Orchestration](#2.3).

Sources: `internal/app/run.go:38`, `docs-site/reference/configuration.mdx:15-16`

---

