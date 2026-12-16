<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenAgentCore · page 5 Public Contracts and Client SDK · fetched 2026-12-14 -->

# Public Contracts and Client SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contracts/agents-api/index.md](contracts/agents-api/index.md)
- [contracts/agents-api/runtime.openapi.yaml](contracts/agents-api/runtime.openapi.yaml)
- [contracts/agents-api/v1/events.go](contracts/agents-api/v1/events.go)
- [contracts/agents-api/v1/events_test.go](contracts/agents-api/v1/events_test.go)
- [contracts/agents-api/zh/index.md](contracts/agents-api/zh/index.md)
- [packages/agents-client/src/admin-client.test.ts](packages/agents-client/src/admin-client.test.ts)
- [packages/agents-client/src/admin-client.ts](packages/agents-client/src/admin-client.ts)
- [packages/agents-client/src/admin-projection.ts](packages/agents-client/src/admin-projection.ts)
- [packages/agents-client/src/admin-types.ts](packages/agents-client/src/admin-types.ts)
- [packages/agents-client/src/index.ts](packages/agents-client/src/index.ts)
- [packages/agents-client/src/provider-observations.test.ts](packages/agents-client/src/provider-observations.test.ts)
- [packages/agents-client/src/types.ts](packages/agents-client/src/types.ts)
- [scripts/generate-public-api.py](scripts/generate-public-api.py)
- [scripts/generate-public-api.test.py](scripts/generate-public-api.test.py)
- [services/core/internal/api/core_errors.go](services/core/internal/api/core_errors.go)
- [services/core/internal/api/core_metrics.go](services/core/internal/api/core_metrics.go)
- [services/core/internal/api/installation.go](services/core/internal/api/installation.go)
- [services/core/internal/processconfig/config.go](services/core/internal/processconfig/config.go)
- [services/core/internal/processconfig/config_test.go](services/core/internal/processconfig/config_test.go)

</details>



This page provides a high-level overview of the public contracts that define the OpenAgentCore API, primarily focusing on the Agents API specification. It also introduces the TypeScript `agents-client` package, which facilitates interaction with these APIs. Detailed information on each topic is provided in linked child pages.

## Agents API (/v1) Specification

The Agents API specification defines the primary interface for interacting with OpenAgentCore. It is based on a pinned version of the upstream OpenAI Agents API, ensuring compatibility and a familiar developer experience. OpenAgentCore extends this specification with its own `x_agents_core` extensions to provide additional functionality.

The specification is managed through a set of files in `contracts/agents-api/` [contracts/agents-api/index.md:9-16]():
- `upstream.json`: Pins the specific version of the `openai-python` SDK used as the baseline [contracts/agents-api/index.md:11]().
- `upstream/openapi.json`: The unmodified official OpenAPI 3.1 specification from OpenAI [contracts/agents-api/index.md:12]().
- `upstream-routes.json`: A normalized inventory of methods and paths generated from the official schema [contracts/agents-api/index.md:13]().
- `openapi.yaml`: The public contract, which includes Core's `x_agents_core` extensions on Agent and Session request/response objects [contracts/agents-api/index.md:14]().
- `go-bindings.json`: Defines Go names, field representations, encoding order, and stored projections for Core's internal use [contracts/agents-api/index.md:15]().

The `make openapi` command regenerates public Go types, Agent request shapes, the route inventory, and the OpenAPI documents [contracts/agents-api/index.md:17](). The `scripts/generate-public-api.py` script is responsible for reading the official source and generating the various API artifacts, including the TypeScript client types [scripts/generate-public-api.py:1-16]().

Core aims to support the complete OpenAI Agents API as pinned, with any known differences and open gaps documented [contracts/agents-api/index.md:5](). Core's own fields are located within `x_agents_core` [contracts/agents-api/index.md:53]().

For details, see [Agents API (/v1) Specification](#5.1).

### Agents API Generation Process
```mermaid
graph TD
    A["contracts/agents-api/upstream.json"] --> B["scripts/generate-public-api.py"]
    C["contracts/agents-api/upstream/openapi.json"] --> B
    D["contracts/agents-api/go-bindings.json"] --> B
    B -- "Generates" --> E["contracts/agents-api/openapi.yaml"]
    B -- "Generates" --> F["services/core/internal/api/official_shapes.gen.go"]
    B -- "Generates" --> G["packages/agents-client/src/generated/public-api.ts"]
    B -- "Generates" --> H["packages/agents-client/src/generated/core-api.ts"]
    B -- "Generates" --> I["contracts/agents-api/upstream-routes.json"]

    subgraph "OpenAPI Specification"
        E
    end

    subgraph "Go Core Service"
        F
    end

    subgraph "TypeScript Client"
        G
        H
    end

    subgraph "Internal Route Inventory"
        I
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bfb,stroke:#333,stroke-width:2px
    style F fill:#bfb,stroke:#333,stroke-width:2px
    style G fill:#bfb,stroke:#333,stroke-width:2px
    style H fill:#bfb,stroke:#333,stroke-width:2px
    style I fill:#bfb,stroke:#333,stroke-width:2px
```
Sources:
- [contracts/agents-api/index.md:9-17]()
- [scripts/generate-public-api.py:1-16]()

## `agents-client` TypeScript Package

The `packages/agents-client` TypeScript package provides a client-side interface for interacting with the OpenAgentCore APIs. It includes `client.ts` for the public Agents API, `admin-client.ts` for administrative operations, and `sandbox-client.ts` for sandbox-related interactions.

The package leverages generated types from the public and core API specifications:
- `packages/agents-client/src/generated/public-api.ts`: Contains types, enum values, and field names generated from the public OpenAPI schema [contracts/agents-api/index.md:17]().
- `packages/agents-client/src/generated/core-api.ts`: Contains types projected from the internal `/core/v1` document, importing public types from `public-api.ts` [contracts/agents-api/index.md:17]().

The `AdminClient` [packages/agents-client/src/admin-client.ts:67-72]() provides methods for managing projects, API keys, agents, skills, environment templates, vaults, and sessions, among other administrative tasks [packages/agents-client/src/admin-client.test.ts:26-80](). It uses a `CoreRequester` [packages/agents-client/src/admin-client.ts:71]() to handle HTTP requests to the `/core/v1` endpoint.

The client also includes projections for various API responses, ensuring type safety and consistency. For example, `projectAdminProject` [packages/agents-client/src/admin-projection.ts:37-44]() projects raw API responses into `AdminProject` types.

For details, see [agents-client TypeScript Package](#5.2).

### `agents-client` Structure
```mermaid
graph TD
    A["packages/agents-client/src/index.ts"] --> B["packages/agents-client/src/client.ts"]
    A --> C["packages/agents-client/src/admin-client.ts"]
    A --> D["packages/agents-client/src/sandbox-client.ts"]
    A --> E["packages/agents-client/src/types.ts"]
    A --> F["packages/agents-client/src/generated/public-api.ts"]
    A --> G["packages/agents-client/src/generated/core-api.ts"]

    C --> H["packages/agents-client/src/core-request.ts"]
    C --> I["packages/agents-client/src/admin-projection.ts"]
    C --> J["packages/agents-client/src/session-diagnostics.ts"]

    E --> F
    E --> G

    subgraph "agents-client Package"
        A
        B
        C
        D
        E
        F
        G
        H
        I
        J
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bfb,stroke:#333,stroke-width:2px
    style C fill:#bfb,stroke:#333,stroke-width:2px
    style D fill:#bfb,stroke:#333,stroke-width:2px
    style E fill:#bfb,stroke:#333,stroke-width:2px
    style F fill:#bfb,stroke:#333,stroke-width:2px
    style G fill:#bfb,stroke:#333,stroke-width:2px
    style H fill:#bfb,stroke:#333,stroke-width:2px
    style I fill:#bfb,stroke:#333,stroke-width:2px
    style J fill:#bfb,stroke:#333,stroke-width:2px
```
Sources:
- [packages/agents-client/src/index.ts:1-23]()
- [contracts/agents-api/index.md:17]()
- [packages/agents-client/src/admin-client.ts:67-72]()
- [packages/agents-client/src/admin-client.test.ts:26-80]()
- [packages/agents-client/src/admin-projection.ts:37-44]()

## Error Model and Diagnostics Contracts

OpenAgentCore defines a consistent error model across its APIs. Errors are structured to provide clear information, including a `code`, `message`, `param` (if applicable), and `type` [contracts/agents-api/runtime.openapi.yaml:4-26](). Sensitive details, request echoes, or native provider error text are explicitly excluded from error details [contracts/agents-api/runtime.openapi.yaml:9-12]().

The `agents-client` package includes types for diagnostic information, such as `DiagnosticFailureCode`, `SessionDiagnosticFailure`, and `TurnDiagnostics` [packages/agents-client/src/index.ts:19](). These diagnostics provide insights into session execution, including connection failures, provisioning issues, and timing information for individual turns. Provider observations, such as `last_error_code` and `last_error_error_at` for model configurations, are also part of the diagnostic contracts [packages/agents-client/src/provider-observations.test.ts:4]().

For details, see [Error Model and Diagnostics Contracts](#5.3).

Sources:
- [contracts/agents-api/runtime.openapi.yaml:4-26]()
- [packages/agents-client/src/index.ts:19]()
- [packages/agents-client/src/provider-observations.test.ts:4]()

---

