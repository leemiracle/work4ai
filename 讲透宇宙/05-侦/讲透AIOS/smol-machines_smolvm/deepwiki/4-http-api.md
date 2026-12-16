<!-- source: DeepWiki mcp.deepwiki.com · repo smol-machines/smolvm · page 4 HTTP API · fetched 2026-11-16 -->

# HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/handlers/health.rs](src/api/handlers/health.rs)
- [src/api/handlers/machines.rs](src/api/handlers/machines.rs)
- [src/api/mod.rs](src/api/mod.rs)
- [src/api/state.rs](src/api/state.rs)
- [src/api/supervisor.rs](src/api/supervisor.rs)
- [src/api/types.rs](src/api/types.rs)
- [src/cli/serve.rs](src/cli/serve.rs)

</details>



The `smolvm` HTTP API provides a RESTful interface for managing microVM lifecycles, executing commands, and handling file transfers without CLI overhead [src/api/mod.rs:1-4](). Built using the `axum` web framework, it is designed for integration with higher-level SDKs and automation tooling [src/api/mod.rs:36-43]().

The API surface is versioned under `/api/v1` [src/api/mod.rs:36-133]() and includes a built-in Swagger UI for interactive documentation when the server runs [src/api/mod.rs:50-57]().

## API Architecture and Routing

The API server is initialized via the `smolvm serve` command [src/cli/serve.rs:15-18](). It configures a layered middleware stack including tracing layers, CORS, and request timeouts [src/api/mod.rs:46-55](). Specialized routes like `/health` provide liveness monitoring [src/api/handlers/health.rs:32-53](), while `/readyz` performs a round-trip through the tokio blocking pool to detect if the node's dispatch path is wedged [src/api/handlers/health.rs:64-82]().

Title: System Connectivity
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Client["HttpClient"]
        VM["GuestMicroVM"]
    end

    subgraph "CodeEntitySpace"
        Router["axum::Router"]
        ApiState["ApiState"]
        Handler["handlers::machines::create_machine"]
        AgentClient["AgentClient"]
    end

    Client -- "REST /api/v1" --> Router
    Router --> Handler
    Handler -- "get_machine()" --> ApiState
    Handler -- "with_machine_client_traced()" --> AgentClient
    AgentClient -- "vsock" --> VM
```
Sources: [src/api/mod.rs:36-55](), [src/api/state.rs:71-136](), [src/api/handlers/machines.rs:25-60]()

## Error Envelope and Trace ID Propagation

The API uses a structured error response model mapped through `ApiError` and `IntoResponse` [src/api/mod.rs:26-27](). Errors return a consistent JSON envelope containing an error message and a stable machine-readable error code. Request tracing relies on tower-http tracing middleware propagation across the host-guest boundary [src/api/mod.rs:51-55](), ensuring that logs and diagnostics generated during command execution or machine provisioning can be correlated with the originating HTTP call.

Title: Request Payload Mapping
```mermaid
graph LR
    subgraph "JSONRequestSpace"
        CreateJSON["CreateMachineJSON"]
        ExecJSON["ExecRequestJSON"]
    end

    subgraph "CodeEntitySpace"
        CreateMachineRequest["types::CreateMachineRequest"]
        ExecRequest["types::ExecRequest"]
        ResourceSpec["types::ResourceSpec"]
    end

    CreateJSON -.-> CreateMachineRequest
    CreateMachineRequest --> ResourceSpec
    ExecJSON -.-> ExecRequest
```
Sources: [src/api/mod.rs:39-40](), [src/api/types.rs:23-176]()

## Health and Readiness Endpoints

Node monitoring relies on decoupled health checks:
*   `GET /health` evaluates server uptime and authoritative machine counts directly from `SmolvmDb` [src/api/handlers/health.rs:32-53]().
*   `GET /readyz` executes a `tokio::task::spawn_blocking` round-trip bounded by a timeout budget to confirm that the tokio blocking pool is responsive and not dispatch-wedged [src/api/handlers/health.rs:64-82]().

Sources: [src/api/handlers/health.rs:1-82]()

## Core Components Summary

| Component | Description | Reference |
| :--- | :--- | :--- |
| **ApiState** | Thread-safe registry of machine handles, database reference, and lifecycle locks. | [src/api/state.rs:71-136]() |
| **ApiDoc** | OpenAPI documentation structure using `utoipa`. | [src/api/mod.rs:62-194]() |
| **Supervisor** | Background task for health checks, restart policy enforcement, and log rotation. | [src/api/supervisor.rs:31-42]() |

Sources: [src/api/mod.rs:62-194](), [src/api/state.rs:71-136](), [src/api/supervisor.rs:31-42]()

## API Subsystems and Child Pages

The API is organized into functional handler groups under `/api/v1` [src/api/mod.rs:36-133](). Detailed specifications for each group are covered in their respective child pages:

- **Machine Lifecycle API** (#4.1) — REST endpoints for machine management and their request/response types, ReservationGuard pattern [src/api/handlers/machines.rs:1-60]().
- **Execution and Log Streaming API** (#4.2) — exec, exec/stream (SSE), run, logs tail/follow endpoints, semaphores, log rotation.
- **Image, File, Volume and P2P APIs** (#4.3) — Image pull endpoints, file transfer, volume management, node info, P2P blob streaming.
- **API State Management and Supervisor** (#4.4) — ApiState internals, machine registry, startup reconciliation, Supervisor loop, restart backoff, metrics [src/api/state.rs:71-136](), [src/api/supervisor.rs:31-42]().
- **Fork Pool API** (#4.5) — Held-fork worker pool endpoints, pool records and leases, controller reconciliation, admission control.
- **Rollout Engine API** (#4.6) — Fused rollout system: executors, policies, generate, device policies, idempotency, cohort batching, Python SDK.

Sources: [src/api/mod.rs:36-133](), [src/api/state.rs:71-136](), [src/api/supervisor.rs:31-42]()

## Authentication and Security

The API enforces strict local security boundaries and input validation:
*   **CORS:** Configurable allowed origins via `serve` arguments [src/cli/serve.rs:71-74]().
*   **Network Egress:** Configured via `ResourceSpec` with network filtering properties [src/api/types.rs:145-176]().
*   **Secrets Validation:** HTTP API callers are evaluated under untrusted resolution scopes, rejecting any `from_env` or `from_file` secret sources in request bodies [src/api/types.rs:7-17]().

Sources: [src/cli/serve.rs:71-74](), [src/api/types.rs:7-17]()

---

