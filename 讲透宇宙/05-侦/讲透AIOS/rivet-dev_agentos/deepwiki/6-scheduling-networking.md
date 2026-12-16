<!-- source: DeepWiki mcp.deepwiki.com · repo rivet-dev/agentos · page 6 Scheduling & Networking · fetched 2026-11-16 -->

# Scheduling & Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/client/src/command_line.rs](crates/client/src/command_line.rs)
- [crates/client/src/cron.rs](crates/client/src/cron.rs)
- [crates/client/src/fs.rs](crates/client/src/fs.rs)
- [crates/client/src/net.rs](crates/client/src/net.rs)
- [crates/client/src/process.rs](crates/client/src/process.rs)
- [crates/client/src/shell.rs](crates/client/src/shell.rs)
- [crates/client/src/stream.rs](crates/client/src/stream.rs)
- [crates/client/tests/exec_command_line_e2e.rs](crates/client/tests/exec_command_line_e2e.rs)
- [crates/client/tests/module_layout_e2e.rs](crates/client/tests/module_layout_e2e.rs)
- [crates/client/tests/mount_e2e.rs](crates/client/tests/mount_e2e.rs)
- [packages/core/tests/cross-session-event-isolation.test.ts](packages/core/tests/cross-session-event-isolation.test.ts)
- [packages/core/tests/cross-session-permission-reply.test.ts](packages/core/tests/cross-session-permission-reply.test.ts)
- [packages/core/tests/session-id-collision.test.ts](packages/core/tests/session-id-collision.test.ts)
- [website/src/content/docs/docs/architecture/networking.mdx](website/src/content/docs/docs/architecture/networking.mdx)

</details>



This section covers how AgentOS manages time-based execution and virtualized network communication. These subsystems allow agents to perform background tasks via cron jobs and interact with services running inside the VM via a secure, port-based fetching mechanism.

## Cron Scheduling

The scheduling system is managed by the `CronManager`, which supports complex time-based triggers using 5, 6, or 7-field cron expressions (via the `croner` grammar) or one-shot ISO-8601 timestamps [crates/client/src/cron.rs:3-5](). It provides a robust mechanism for running background actions without manual polling.

### Architecture Overview
The system is split between a high-level manager that tracks job state and a `ScheduleDriver` that handles the actual timing logic [crates/client/src/cron.rs:8-11]().

*   **CronAction**: Jobs can trigger three types of actions: starting a new agent session (`CronAction::Session`), executing a shell command (`CronAction::Exec`), or invoking a host-side callback (`CronAction::Callback`) [crates/client/src/cron.rs:45-61]().
*   **Overlap Policies**: To handle cases where a new tick occurs while the previous job is still running, the system supports three `CronOverlap` policies: `Allow` (run concurrently), `Skip` (ignore the new tick), or `Queue` (run immediately after the current one finishes) [crates/client/src/cron.rs:35-43]().
*   **Event Stream**: Lifecycle events defined in `CronEvent` (`Fire`, `Complete`, `Error`) are broadcast to subscribers [crates/client/src/cron.rs:166-182]().

### Cron System Mapping
The following diagram illustrates the relationship between the TypeScript management layer and the underlying Rust client implementation.

**Cron Management Entity Mapping**
```mermaid
graph TD
    subgraph "TypeScript (packages/core)"
        TS_CM["CronManager"] -- "schedules" --> TS_Job["CronJobState"]
        TS_CM -- "delegates to" --> TS_Driver["ScheduleDriver"]
    end

    subgraph "Rust Client (crates/client)"
        R_CM["CronManager"] -- "manages" --> R_Job["CronJobState"]
        R_CM -- "uses" --> R_Driver["ScheduleDriver trait"]
        R_Timer["TimerScheduleDriver"] -- "implements" --> R_Driver
    end

    TS_CM -. "Mirrors" .-> R_CM
    TS_Job -. "Mirrors" .-> R_Job
```
Sources: [crates/client/src/cron.rs:203-210](), [crates/client/src/cron.rs:153-162](), [crates/client/src/cron.rs:8-11]()

For details on expression parsing and overlap logic, see [Cron Scheduling](#6.1).

---

## Virtual Networking (vm.fetch)

AgentOS provides a virtualized networking layer through `vm.fetch`. Unlike standard network requests that exit to the internet, `vm.fetch` is strictly routed to guest servers listening on specific ports inside the VM kernel [crates/client/src/net.rs:3-6]().

### Request Lifecycle
1.  **Dispatch**: The host calls `AgentOs::http_request`. The host/authority part of the URL is discarded; only the `path` and `method` are used for the `HttpRequest` [crates/client/src/net.rs:40-49](), [crates/client/src/net.rs:69-77]().
2.  **Serialization**: Headers are converted to a JSON object, and the body is captured (for non-GET/HEAD methods) [crates/client/src/net.rs:94-107]().
3.  **Wire Protocol**: The request is wrapped in a `wire::VmFetchRequest` and sent via the Sidecar transport [crates/client/src/net.rs:123-133]().
4.  **Response**: The guest's response is base64-encoded in the `VmFetchResponsePayload`. The client decodes this back into a standard `HttpResponse` [crates/client/src/net.rs:28-37](), [crates/client/src/net.rs:167-181]().

### Networking Entity Mapping
This diagram shows how a host-side `fetch` call traverses the system to reach a service inside the VM.

**Virtual Networking Data Flow**
```mermaid
sequenceDiagram
    participant H as Host (AgentOs.http_request)
    participant C as crates/client/src/net.rs
    participant S as Sidecar (ACP)
    participant K as Kernel (Socket Table)

    H->>C: http_request(HttpRequest)
    Note over C: Serialize to VmFetchRequest
    C->>S: RequestPayload::VmFetchRequest
    S->>K: socket_connect_inet_loopback
    K-->>S: Byte Stream
    S-->>C: ResponsePayload::VmFetchResponse
    Note over C: Base64 Decode body
    C-->>H: HttpResponse
```
Sources: [crates/client/src/net.rs:69-136](), [crates/client/src/net.rs:155-182](), [website/src/content/docs/docs/architecture/networking.mdx:43-45]()

### Security and Limits
To prevent resource exhaustion and SSRF (Server-Side Request Forgery), the networking layer enforces strict limits:
*   **Buffer Limits**: Components like headers, paths, and bodies are checked against `VM_FETCH_BUFFER_LIMIT_BYTES` (defaulting to `DEFAULT_MAX_FRAME_BYTES`) [crates/client/src/net.rs:20-23](), [crates/client/src/net.rs:84-100]().
*   **Loopback Isolation**: The kernel socket table enforces that `socket_connect_inet_loopback` only succeeds against sockets bound within the same VM [website/src/content/docs/docs/architecture/networking.mdx:43-46]().

For details on the wire protocol and SSRF protection, see [Virtual Networking (vm.fetch)](#6.2).

---

## Child Pages
- [Cron Scheduling](#6.1) — CronManager architecture, CronExpr parsing, and overlap policies.
- [Virtual Networking (vm.fetch)](#6.2) — VmFetch wire protocol, serialization, and security boundaries.

---

