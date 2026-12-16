<!-- source: DeepWiki mcp.deepwiki.com · repo volcengine/OpenViking · page 12 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/api/01-overview.md](docs/en/api/01-overview.md)
- [docs/en/api/05-sessions.md](docs/en/api/05-sessions.md)
- [docs/zh/api/01-overview.md](docs/zh/api/01-overview.md)
- [docs/zh/api/05-sessions.md](docs/zh/api/05-sessions.md)
- [openviking/message/message.py](openviking/message/message.py)
- [openviking/server/routers/sessions.py](openviking/server/routers/sessions.py)
- [openviking/service/session_service.py](openviking/service/session_service.py)
- [openviking/session/session.py](openviking/session/session.py)
- [tests/server/test_api_sessions.py](tests/server/test_api_sessions.py)
- [tests/server/test_http_client_sdk.py](tests/server/test_http_client_sdk.py)
- [tests/session/test_session_commit.py](tests/session/test_session_commit.py)
- [tests/session/test_session_context.py](tests/session/test_session_context.py)
- [tests/unit/test_context.py](tests/unit/test_context.py)
- [tests/unit/test_message.py](tests/unit/test_message.py)
- [tests/unit/test_time_utils_comprehensive.py](tests/unit/test_time_utils_comprehensive.py)

</details>



OpenViking provides three API surfaces that expose identical functionality through different transports: a **Python SDK** for programmatic access, a **Go SDK** for service integration, a **CLI tool** for shell scripting, and **HTTP endpoints** for language-agnostic integration. All three surfaces implement the same operations defined in the `BaseClient` interface [openviking_cli/client/base.py:8-315]() and ultimately invoke the same service layer methods in `OpenVikingService` [openviking/service/core.py:34-120]().

This page documents the common conventions, connection modes, response formats, error codes, and authentication mechanisms shared across all API surfaces. For detailed method signatures and parameters:

- **Python SDK API** — see [Python SDK API](#12.1)
- **Go SDK API** — see [Go SDK API](#12.2)
- **TypeScript SDK API** — see [TypeScript SDK API](#12.3)
- **CLI Commands Reference** — see [CLI Commands Reference](#12.4)
- **HTTP API Endpoints** — see [HTTP API Endpoints](#12.5)
- **Authentication & Multi-tenancy** — see [Authentication, OAuth, and Multi-Tenancy](#12.6)
- **MCP Integration** — see [MCP Integration](#12.7)

Sources: [openviking_cli/client/base.py:8-315](), [openviking/service/core.py:34-120](), [openviking/server/app.py:30-53]()

## Overview

### Three API Surfaces

OpenViking exposes three API surfaces that provide access to the same functionality through different transports:

| Surface | Entry Point | Use Case | Documentation |
|---------|-------------|----------|---------------|
| **Python SDK** | `AsyncOpenViking`, `SyncOpenViking` | In-process Python applications | [Python SDK API](#12.1) |
| **Go SDK** | `openviking.NewClient` | Go-based agent services | [Go SDK API](#12.2) |
| **TypeScript SDK** | `OpenVikingClient` | Node.js/Browser applications | [TypeScript SDK API](#12.3) |
| **CLI** | `openviking` (Python), `ov` (Rust) | Shell scripts, agent tools | [CLI Commands Reference](#12.4) |
| **HTTP** | FastAPI server at `/api/v1/*` | Language-agnostic clients | [HTTP API Endpoints](#12.5) |

**API Surface Architecture**

```mermaid
graph TB
    subgraph "User_Space"
        SDK_PY["Python SDK<br/>(AsyncOpenViking)"]
        SDK_GO["Go SDK<br/>(openviking.Client)"]
        SDK_TS["TypeScript SDK<br/>(OpenVikingClient)"]
        CLI["CLI Tools<br/>(openviking / ov)"]
        HTTP_RAW["HTTP Clients<br/>(curl / MCP)"]
    end

    subgraph "Client_Layer"
        LocalClient["LocalClient<br/>[openviking/client/local.py]"]
        AsyncHTTPClient["AsyncHTTPClient<br/>[openviking_cli/client/http.py]"]
        GoClient["Client<br/>[sdk/go/client.go]"]
        TSClient["OpenVikingClient<br/>[sdk/typescript/src/client.ts]"]
        RustClient["HttpClient<br/>[crates/ov_cli/src/client.rs]"]
    end

    subgraph "Transport_Space"
        Direct["Direct Service Calls<br/>(embedded mode)"]
        HTTP_Wire["HTTP/JSON over network<br/>(client-server mode)"]
    end

    subgraph "Server_Process"
        FastAPI["FastAPI App<br/>[openviking/server/app.py]"]
        Service["OpenVikingService<br/>[openviking/service/core.py]"]
    end

    SDK_PY -->|"embedded"| LocalClient
    SDK_PY -->|"HTTP"| AsyncHTTPClient
    SDK_GO --> GoClient
    SDK_TS --> TSClient
    CLI --> RustClient
    HTTP_RAW --> FastAPI

    LocalClient --> Direct
    AsyncHTTPClient --> HTTP_Wire
    GoClient --> HTTP_Wire
    TSClient --> HTTP_Wire
    RustClient --> HTTP_Wire

    Direct --> Service
    HTTP_Wire --> FastAPI
    FastAPI --> Service
```

Sources: [openviking/server/app.py:187-201](), [openviking/client/local.py:51-73](), [openviking_cli/client/http.py:9](), [docs/en/api/01-overview.md:5-16](), [sdk/typescript/src/client.ts:73-81]()

## Connection Modes

OpenViking supports two connection modes that determine how API calls reach the service layer:

| Mode | Transport | Config File | Entry Points |
|------|-----------|-------------|--------------|
| **Embedded** | Direct in-process calls | `ov.conf` | `AsyncOpenViking`, `SyncOpenViking` |
| **HTTP** | JSON over HTTP | `ovcli.conf` | `AsyncHTTPClient`, `SyncHTTPClient`, Go SDK, TypeScript SDK, CLI tools |

### Embedded Mode (Python SDK Only)

In embedded mode, `AsyncOpenViking` instantiates an `OpenVikingService` via a `LocalClient` [openviking/client/local.py:51-73]() that runs all subsystems in the same process. This is ideal for local development or single-process agents.

**Configuration:** Reads from `ov.conf` [openviking/server/config.py:14-24](). Default path is `~/.openviking/ov.conf`.

Sources: [docs/en/api/01-overview.md:17-58](), [openviking/server/config.py:14-24]()

### HTTP Mode (All Surfaces)

In HTTP mode, clients connect to a running OpenViking server. The server manages multi-tenancy, authentication, and background tasks via FastAPI routers [openviking/server/app.py:30-54]().

**Identity Headers:** HTTP clients (Python, Go, TypeScript, CLI) send the following headers for identity resolution:
- `X-API-Key`: Main credential for authentication [openviking/server/identity.py:100-101]().
- `X-OpenViking-Account`: Explicit account ID (optional in API key mode).
- `X-OpenViking-User`: Explicit user ID (optional in API key mode).
- `X-OpenViking-Actor-Peer`: Identifies the specific peer/agent instance.

Sources: [docs/en/api/01-overview.md:97-105](), [openviking/server/app.py:146-157](), [openviking/server/config.py:92-108](), [sdk/go/client_test.go:99-110]()

## Common Conventions

### Response Format

**HTTP responses** use a unified JSON envelope.

```json
{
  "status": "ok",
  "result": { ... }
}
```

**Error responses** include a structured error object. Business routes raise `OpenVikingError` subclasses which are mapped to HTTP status codes via `ERROR_CODE_TO_HTTP_STATUS` [openviking/server/models.py:28]().

Sources: [docs/en/api/01-overview.md:268-297](), [openviking/server/app.py:146-157](), [openviking/server/error_mapping.py:26-26]()

### Authentication

OpenViking supports multiple modes via the `auth_mode` setting [openviking/server/config.py:12-13]():
- `api_key`: Default for multi-tenant. Resolves identity from the key.
- `trusted`: Trusts headers directly; requires `root_api_key` for administrative access.
- `dev`: No auth, always ROOT role for local development.

Sources: [openviking/server/app.py:66-104](), [openviking/server/config.py:12-13]()

## API Surface Mapping

All API surfaces invoke the same service layer operations. For example, `add_resource` flows from various entry points to the `ResourceService`.

**Cross-Surface Operation Flow**

```mermaid
graph TB
    subgraph "Client_Entry_Points"
        SDK_PY["LocalClient.add_resource()<br/>[openviking/client/local.py]"]
        SDK_GO["GoClient.AddResource()<br/>[sdk/go/client.go]"]
        SDK_TS["OpenVikingClient.addResource()<br/>[sdk/typescript/src/client.ts]"]
        CLI_CMD["handle_add_resource()<br/>[crates/ov_cli/src/handlers.rs]"]
        HTTP_POST["POST /api/v1/resources<br/>[openviking/server/routers/resources.py]"]
    end

    subgraph "Service_Implementation"
        RS["ResourceService.add_resource()<br/>[openviking/service/resource_service.py]"]
        VFS["VikingFS.write_file()<br/>[openviking/storage/viking_fs.py]"]
    end

    SDK_PY --> RS
    SDK_GO --> HTTP_POST
    SDK_TS --> HTTP_POST
    CLI_CMD --> HTTP_POST
    HTTP_POST --> RS
    RS --> VFS
```

Sources: [docs/en/api/02-resources.md:145-151](), [openviking/server/routers/resources.py:43-43](), [sdk/typescript/src/client.ts:131-169]()

### Core Operations Mapping

| Operation | Python SDK | Go SDK | TypeScript SDK | CLI Command | HTTP Endpoint |
|-----------|------------|--------|----------------|-------------|---------------|
| Add resource | `add_resource()` | `AddResource()` | `addResource()` | `add-resource` | `POST /api/v1/resources` |
| Search | `find()` | `Find()` | `find()` | `find` | `POST /api/v1/search/find` |
| Create session | `create_session()` | `CreateSession()` | `createSession()` | `session new` | `POST /api/v1/sessions` |
| List Files | `ls()` | `List()` | `list()` | `ls` | `GET /api/v1/fs/ls` |
| Read Content | `read()` | `Read()` | `read()` | `read` | `GET /api/v1/content/read` |
| Abstract Content | `abstract()` | `Abstract()` | `abstract()` | `abstract` | `GET /api/v1/content/abstract` |
| Overview Content | `overview()` | `Overview()` | `overview()` | `overview` | `GET /api/v1/content/overview` |
| Admin Ops | N/A | `Admin*()` | `admin*()` | `admin` commands | `POST /api/v1/admin/*` |

Sources: [docs/en/api/01-overview.md:202-224](), [docs/en/api/03-filesystem.md:11-81](), [docs/en/api/05-sessions.md:20-53](), [sdk/go/client.go:78](), [sdk/go/filesystem.go:10-20](), [sdk/go/retrieval.go:10-20](), [sdk/typescript/src/client.ts:131-169](), [sdk/typescript/src/client.ts:290-300](), [sdk/typescript/src/client.ts:310-320](), [crates/ov_cli/src/commands/content.rs:10-20](), [crates/ov_cli/src/commands/search.rs:10-20](), [openviking/server/routers/content.py:125-135]()

---

