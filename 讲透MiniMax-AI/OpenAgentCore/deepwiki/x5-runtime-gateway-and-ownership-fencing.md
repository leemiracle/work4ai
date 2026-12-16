<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenAgentCore · extra page Runtime Gateway and Ownership Fencing · fetched 2026-12-14 -->

# Runtime Gateway and Ownership Fencing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/internal/dispatch/router.go](apps/daemon/internal/dispatch/router.go)
- [contracts/agents-api/runtime-observability-api.md](contracts/agents-api/runtime-observability-api.md)
- [contracts/agents-api/zh/runtime-observability-api.md](contracts/agents-api/zh/runtime-observability-api.md)
- [contracts/agents-api/zh/runtime-observability.md](contracts/agents-api/zh/runtime-observability.md)
- [services/core/cmd/server/managed_nodes.go](services/core/cmd/server/managed_nodes.go)
- [services/core/cmd/server/managed_setup_test.go](services/core/cmd/server/managed_setup_test.go)
- [services/core/internal/runtimegateway/owner_test.go](services/core/internal/runtimegateway/owner_test.go)
- [services/core/internal/runtimegateway/session.go](services/core/internal/runtimegateway/session.go)
- [services/core/internal/runtimegateway/session_test.go](services/core/internal/runtimegateway/session_test.go)
- [services/core/internal/runtimeobs/sampler.go](services/core/internal/runtimeobs/sampler.go)
- [services/core/internal/runtimeobs/sampler_test.go](services/core/internal/runtimeobs/sampler_test.go)
- [services/web/config.go](services/web/config.go)
- [services/web/config_test.go](services/web/config_test.go)
- [services/web/main.go](services/web/main.go)

</details>



This page details the implementation of the WebSocket runtime gateway, focusing on how sessions are managed, how ownership fencing prevents stale connections, the use of device credentials for authentication, and the mechanisms for runtime observability sampling.

## WebSocket Runtime Gateway Sessions

The `runtimegateway` package in `services/core` is responsible for managing WebSocket connections from agent daemons. Each daemon establishes a WebSocket connection to the Core service, which is then encapsulated in a `Session` object. This `Session` handles the bidirectional communication, dispatching inbound messages to appropriate handlers and serializing outbound messages.

A `Session` [services/core/internal/runtimegateway/session.go:74-141]() manages its own read and write loops. The `readLoop` continuously reads messages from the WebSocket, while the `writeLoop` sends messages from a buffered channel (`sendCh` [services/core/internal/runtimegateway/session.go:130]()). This design ensures that concurrent `Send` operations do not violate the WebSocket protocol's single-writer requirement.

Key tunable parameters for a session include `DefaultHeartbeatInterval` [services/core/internal/runtimegateway/session.go:24-26](), `HeartbeatTimeout` [services/core/internal/runtimegateway/session.go:28-30](), and `WriteTimeout` [services/core/internal/runtimegateway/session.go:32-34](). These parameters control the liveness detection and message delivery reliability. For instance, if no inbound frame is received within `HeartbeatTimeout`, the session is declared unhealthy and closed.

The `Session` also maintains various maps for managing subscriptions to different types of events, such as `subs` for general run events, `preparations` for runtime preparation requests, and `ackWaiters` for interaction decision acknowledgments [services/core/internal/runtimegateway/session.go:109-126]().

```mermaid
graph TD
    subgraph "Agent Daemon"
        AD[Agent Daemon]
    end

    subgraph "Core Service (runtimegateway)"
        WSConn[WebSocket Connection]
        Session[Session Object]
        ReadLoop[Read Loop Goroutine]
        WriteLoop[Write Loop Goroutine]
        SendCh[sendCh (Buffered Channel)]
        Registry[Registry]
    end

    AD -- "Establishes WS" --> WSConn
    WSConn -- "Encapsulated by" --> Session
    Session -- "Reads messages" --> ReadLoop
    Session -- "Writes messages" --> WriteLoop
    WriteLoop -- "Sends from" --> SendCh
    AD -- "Sends proto.Envelope" --> WSConn
    WSConn -- "Inbound Frames" --> ReadLoop
    ReadLoop -- "Dispatches to" --> Session
    Session -- "Queues for" --> SendCh
    SendCh -- "Outbound Frames" --> WriteLoop
    WriteLoop -- "Sends to" --> WSConn
    Session -- "Registers with" --> Registry
    Registry -- "Manages active sessions" --> Session

    style AD fill:#ace,stroke:#333,stroke-width:2px
    style WSConn fill:#f9f,stroke:#333,stroke-width:2px
    style Session fill:#bbf,stroke:#333,stroke-width:2px
    style ReadLoop fill:#ccf,stroke:#333,stroke-width:2px
    style WriteLoop fill:#ccf,stroke:#333,stroke-width:2px
    style SendCh fill:#ffc,stroke:#333,stroke-width:2px
    style Registry fill:#cfc,stroke:#333,stroke-width:2px
```
Title: WebSocket Session Management
Sources:
- [services/core/internal/runtimegateway/session.go:74-141]()
- [services/core/internal/runtimegateway/session.go:24-34]()
- [services/core/internal/runtimegateway/session.go:109-126]()
- [services/core/internal/runtimegateway/session.go:130]()

## Ownership Fencing and Device Credentials

In multi-pod deployments, it's crucial to prevent stale WebSocket connections from an older Core pod from handling prompts after a newer pod has claimed ownership of a device. This is achieved through "ownership fencing" using an `ownerLease` [services/core/internal/runtimegateway/session.go:88-91]().

When a new `Session` is created, it can be initialized with an `ownerLease` via `NewSessionWithOwner` [services/core/internal/runtimegateway/session.go:148-165](). This lease is backed by a database, and heartbeats from the agent daemon trigger a renewal of this lease. If the lease renewal fails (e.g., another pod has claimed ownership), the `Session` is closed, preventing the stale connection from continuing to operate. This mechanism is tested in `TestSessionOwnerLeaseLostClosesStaleConnection` [services/core/internal/runtimegateway/owner_test.go:46-75]().

Device credentials are used to authenticate agent daemons connecting to the Core. The `Registry` [services/core/internal/runtimegateway/session.go:82]() manages these connections, ensuring that only authenticated devices can establish sessions. The `Authenticate` function within the `node.Hub` [services/core/cmd/server/managed_nodes.go:44-50]() is responsible for verifying the node's ID and credential against the deployment service.

```mermaid
graph TD
    subgraph "Agent Daemon"
        AD[Agent Daemon]
    end

    subgraph "Core Service (Pod A)"
        SessionA[Session A]
        OwnerLeaseA[ownerLease A]
    end

    subgraph "Core Service (Pod B)"
        SessionB[Session B]
        OwnerLeaseB[ownerLease B]
    end

    subgraph "Persistence Layer"
        DB[Database (Owner Records)]
    end

    AD -- "Connects (Device ID, Credential)" --> SessionA
    SessionA -- "Claims Ownership" --> DB
    DB -- "Grants Lease (Generation X)" --> OwnerLeaseA
    OwnerLeaseA -- "Associated with" --> SessionA

    AD -- "Reconnects (e.g., Pod A restarts)" --> SessionB
    SessionB -- "Claims Ownership" --> DB
    DB -- "Grants Lease (Generation Y > X)" --> OwnerLeaseB
    OwnerLeaseB -- "Associated with" --> SessionB

    SessionA -- "Heartbeat (Generation X)" --> OwnerLeaseA
    OwnerLeaseA -- "Attempts Renew" --> DB
    DB -- "Denies Renewal (Stale Generation)" --> OwnerLeaseA
    OwnerLeaseA -- "Signals Loss" --> SessionA
    SessionA -- "Closes Connection" --> AD

    style AD fill:#ace,stroke:#333,stroke-width:2px
    style SessionA fill:#bbf,stroke:#333,stroke-width:2px
    style OwnerLeaseA fill:#ffc,stroke:#333,stroke-width:2px
    style SessionB fill:#bbf,stroke:#333,stroke-width:2px
    style OwnerLeaseB fill:#ffc,stroke:#333,stroke-width:2px
    style DB fill:#cfc,stroke:#333,stroke-width:2px
```
Title: Ownership Fencing with Owner Epochs
Sources:
- [services/core/internal/runtimegateway/session.go:88-91]()
- [services/core/internal/runtimegateway/session.go:148-165]()
- [services/core/internal/runtimegateway/owner_test.go:46-75]()
- [services/core/cmd/server/managed_nodes.go:44-50]()

## Runtime Observability Sampling

Core collects and retains runtime observations for hosted Runtimes and sandbox nodes. This data is exposed through read-only administrator routes under `/core/v1`, as described in `contracts/agents-api/runtime-observability-api.md` [contracts/agents-api/runtime-observability-api.md:1-8](). These observations never create, wake, renew, or change compute resources.

The `RuntimeObservation` object [contracts/agents-api/runtime-observability-api.md:82-101]() provides details such as `session_id`, `environment_id`, `mode` (e.g., `none`, `self_hosted`, `openai_hosted`), `provider_type` (e.g., `docker`, `microsandbox`, `e2b`), `lifecycle_state`, and resource usage metrics like `cpu` and `memory`. Disk usage (`disk`) is also reported for some providers [contracts/agents-api/runtime-observability-api.md:136-140]().

The `services/core/internal/runtimeobs` package handles the parsing, sourcing, sampling, and exporting of these observations. The `Sampler` [services/core/internal/runtimeobs/sampler.go]() periodically sweeps through active sessions to collect observations. This process is protected by database leases to ensure only one worker performs sampling at a time [contracts/agents-api/zh/runtime-observability.md:87-91]().

Observations are categorized by their source: `on_read` for observations collected during API requests, and `periodic` for those collected by the sampler [contracts/agents-api/zh/runtime-observability.md:91-94](). These observations are then pushed to bounded queues for storage in PostgreSQL and optional export to OTLP/HTTP metrics endpoints [contracts/agents-api/zh/runtime-observability.md:94-97]().

```mermaid
graph TD
    subgraph "Core Service"
        RuntimeGateway[Runtime Gateway]
        RuntimeObsService[Runtime Observability Service]
        Sampler[Sampler]
        Resolver[Resolver]
        Source[Source (Provider Adapters)]
        HistoryStore[PostgreSQL History Store]
        OTLPExporter[OTLP Exporter]
    end

    subgraph "Agent Daemon"
        AD[Agent Daemon]
    end

    subgraph "Admin API"
        AdminAPI[Admin API (/core/v1)]
    end

    AD -- "WebSocket Connection" --> RuntimeGateway
    RuntimeGateway -- "Heartbeats" --> RuntimeObsService

    AdminAPI -- "GET /runtime-observations" --> RuntimeObsService
    RuntimeObsService -- "Lists Sessions" --> Sampler
    Sampler -- "Resolves Session Targets" --> Resolver
    Resolver -- "Queries DB for Session/Allocation" --> DB[(Database)]
    Sampler -- "Observes Targets" --> Source
    Source -- "Collects Metrics (e.g., Docker, E2B)" --> RuntimeObsService
    RuntimeObsService -- "Stores Observations" --> HistoryStore
    RuntimeObsService -- "Exports Metrics" --> OTLPExporter

    Sampler -- "Periodic Sweep" --> RuntimeObsService

    style AD fill:#ace,stroke:#333,stroke-width:2px
    style RuntimeGateway fill:#bbf,stroke:#333,stroke-width:2px
    style RuntimeObsService fill:#cfc,stroke:#333,stroke-width:2px
    style Sampler fill:#ccf,stroke:#333,stroke-width:2px
    style Resolver fill:#ffc,stroke:#333,stroke-width:2px
    style Source fill:#f9f,stroke:#333,stroke-width:2px
    style HistoryStore fill:#cfc,stroke:#333,stroke-width:2px
    style OTLPExporter fill:#cfc,stroke:#333,stroke-width:2px
    style AdminAPI fill:#ace,stroke:#333,stroke-width:2px
    style DB fill:#cfc,stroke:#333,stroke-width:2px
```
Title: Runtime Observability Data Flow
Sources:
- [contracts/agents-api/runtime-observability-api.md:1-8]()
- [contracts/agents-api/runtime-observability-api.md:82-101]()
- [contracts/agents-api/runtime-observability-api.md:136-140]()
- [contracts/agents-api/zh/runtime-observability.md:87-91]()
- [contracts/agents-api/zh/runtime-observability.md:91-94]()
- [contracts/agents-api/zh/runtime-observability.md:94-97]()
- [services/core/internal/runtimeobs/sampler.go]()

### RuntimeObservation Structure

The `RuntimeObservation` object provides a comprehensive view of a runtime's state and resource usage.

| Field | Type | Meaning |
|---|---|---|
| `id` | string | The Session ID; stable identity. |
| `object` | string | `agent.runtime_observation`. |
| `session_id` | string | The Session. |
| `environment_id` | string or null | Null only for mode `none`. |
| `mode` | enum | `none`, `self_hosted` or `openai_hosted`. |
| `provider_type` | string or null | Source kind, such as `docker`, `microsandbox` or `e2b`. |
| `instance` | object | The current compute identity; see `RuntimeInstance`. |
| `lifecycle_state` | enum or null | Core's own lifecycle view of a managed allocation. |
| `status` | enum | `observed`, `unsupported` or `unavailable`. |
| `reason` | enum or null | Why the row has no sample. |
| `allocation_created_at` | integer or null | Unix seconds when the managed allocation was created. |
| `resolved_at` | integer | Unix seconds when Core resolved this row. |
| `observed_at` | integer or null | Unix seconds of the provider sample; null without a sample. |
| `started_at` | integer or null | Unix seconds when the current compute incarnation started. |
| `cpu` | object or null | Null when no CPU value was observed. |
| `memory` | object or null | Null when no memory value was observed. |

Sources:
- [contracts/agents-api/runtime-observability-api.md:82-101]()

### `RuntimeInstance`

| Field | Meaning |
|---|---|
| `kind` | `managed_allocation`, `self_hosted_connection` or `none`. |
| `allocation_id` | The managed allocation, which identifies the compute of a managed Session; null otherwise. |
| `device_id` | The Runtime device bound to the managed allocation, when there is one; null otherwise. |
| `connection_generation` | Always null: Core does not observe self-hosted connections. |

Sources:
- [contracts/agents-api/runtime-observability-api.md:113-120]()

### `cpu`

| Field | Meaning |
|---|---|
| `usage_seconds_total` | Cumulative CPU seconds of the current compute incarnation (Docker, microsandbox). |
| `capacity_cores` | Configured CPU capacity, greater than zero. |
| `usage_cores` | Always null. |
| `utilization_ratio` | Provider-reported share of `capacity_cores` (E2B), not clamped; null for providers that report cumulative CPU time. |

Sources:
- [contracts/agents-api/runtime-observability-api.md:125-131]()

### `memory`

`usage_bytes` and `limit_bytes` are safe JSON integers or null. Zero usage is observed zero; `limit_bytes` is at least 1, and an unknown or unlimited limit is null.

Sources:
- [contracts/agents-api/runtime-observability-api.md:133-134]()

### `disk`

Only list rows carry `disk`: null, or `{usage_bytes, limit_bytes}` with the rules of `memory`. E2B fills it when the sandbox reports both its disk usage and a nonzero capacity. Docker and microsandbox return null. A non-null `disk` appears only on an `observed` row.

Sources:
- [contracts/agents-api/runtime-observability-api.md:136-140]()

### Status and Reason

| Status | Reason | When |
|---|---|---|
| `observed` | null | The provider returned a sample. |
| `unsupported` | `runtime_mode_not_observable` | `none` and `self_hosted` Session. |
| `unavailable` | `allocation_pending` | Managed allocation not yet created or being created. |
| `unavailable` | `runtime_not_running` | Allocation being cleaned up or released, or provider reports Runtime not existing, stopped, or suspended. |
| `unavailable` | `sample_timeout` | Provider read exceeded its deadline. |
| `unavailable` | `sample_unavailable` | Provider unable to produce a current sample. |

Sources:
- [contracts/agents-api/runtime-observability-api.md:143-152]()

---

