<!-- source: DeepWiki mcp.deepwiki.com · repo gojue/ecapture · page 4 Integration and Deployment · fetched 2026-11-16 -->

# Integration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/cmd/ecaptureq.go](cli/cmd/ecaptureq.go)
- [cli/http/logger.go](cli/http/logger.go)
- [cli/http/resp.go](cli/http/resp.go)
- [cli/http/server.go](cli/http/server.go)
- [docs/event-forward-api.md](docs/event-forward-api.md)
- [docs/remote-config-update-api-zh_Hans.md](docs/remote-config-update-api-zh_Hans.md)
- [docs/remote-config-update-api.md](docs/remote-config-update-api.md)
- [examples/ecaptureq_client/main.go](examples/ecaptureq_client/main.go)
- [internal/output/writers/iowriter_adapter.go](internal/output/writers/iowriter_adapter.go)
- [pkg/ecaptureq/client.go](pkg/ecaptureq/client.go)
- [pkg/ecaptureq/hub.go](pkg/ecaptureq/hub.go)
- [pkg/ecaptureq/server.go](pkg/ecaptureq/server.go)
- [pkg/util/ws/server.go](pkg/util/ws/server.go)
- [pkg/util/ws/server_test.go](pkg/util/ws/server_test.go)

</details>



This page provides guidance for SREs and security engineers deploying eCapture in production environments. It covers mechanisms for remote management, high-performance event streaming, and logging configurations. eCapture is designed to be integrated into larger observability stacks (like ELK, Kafka, or custom security dashboards) through its structured Protobuf API and dynamic configuration server.

## Remote Event Streaming (eCaptureQ)

For production deployments where captured data must be aggregated centrally, eCapture provides **eCaptureQ**, a unified event forwarding mechanism. It uses a WebSocket server to stream both runtime logs and captured events as structured Protobuf messages.

*   **Unified Interface**: Streams `LOG_TYPE_HEARTBEAT`, `LOG_TYPE_PROCESS_LOG`, and `LOG_TYPE_EVENT` [pkg/ecaptureq/server.go:100-110]().
*   **Reliability**: Includes a 128-message startup buffer (`logbuff`) to ensure early initialization logs are available to clients that connect shortly after startup [pkg/ecaptureq/server.go:29-45]().
*   **Protocol**: Uses the `LogEntry` Protobuf message format [protobuf/proto/v1/ecaptureq.proto]().

For details, see [Remote Event Streaming (eCaptureQ WebSocket)](#4.1).

### eCaptureQ Data Flow
The following diagram shows how the `Server` entity in `pkg/ecaptureq` bridges internal writers to remote WebSocket clients.

```mermaid
graph TD
    subgraph "eCapture Internal"
        LW["ecaptureQLogWriter"]
        EW["ecaptureQEventWriter"]
    end

    subgraph "pkg/ecaptureq/ (Server)"
        S["Server (server.go)"]
        HUB["Hub (hub.go)"]
        BUFF["logbuff (History Buffer)"]
        
        LW -- "WriteLog()" --> S
        EW -- "WriteEvent()" --> S
        S -- "Initial Connect" --> BUFF
        S -- "Live Broadcast" --> HUB
    end

    subgraph "External Consumers"
        C1["Go Demo Client"]
        C2["Custom Python/Rust Client"]
    end

    HUB -- "WebSocket (Binary Protobuf)" --> C1
    HUB -- "WebSocket (Binary Protobuf)" --> C2
    BUFF -- "Replay on Connect" --> C1
```
Sources: [cli/cmd/ecaptureq.go:21-36](), [pkg/ecaptureq/server.go:31-57](), [pkg/ecaptureq/server.go:91-124]()

---

## Remote Dynamic Configuration API

eCapture includes a built-in HTTP server that allows operators to modify capture parameters at runtime without restarting the process. This is critical for long-running deployments where you may need to pivot targets (e.g., changing a target PID or adding a process filter) dynamically.

*   **Activation**: Enabled via the `--listen` flag (e.g., `--listen 127.0.0.1:28256`) [docs/remote-config-update-api.md:7]().
*   **Endpoints**: Provides paths like `/tls`, `/gotls`, `/bash`, and `/mysqld` [cli/http/server.go:57-74]().
*   **Mechanism**: Decodes JSON requests into `domain.Configuration` objects and sends them to a internal `confChan` for the probe to hot-reload [cli/http/server.go:108-178]().

For details, see [Remote Dynamic Configuration API](#4.2).

### Configuration Update Logic
This diagram associates the HTTP route handlers with the internal configuration validation and dispatch logic.

```mermaid
sequenceDiagram
    participant Admin as Admin (curl/UI)
    participant HS as HttpServer (cli/http/server.go)
    participant DC as decodeConf()
    participant CFG as domain.Configuration
    participant CH as confChan (Internal)

    Admin->>HS: POST /tls {json_config}
    HS->>DC: Tls(context)
    DC->>DC: createOpensslConfig(c)
    DC->>CFG: Validate()
    alt is Valid
        DC->>CH: Send to confChan
        HS-->>Admin: 200 OK (RespOK)
    else is Invalid
        HS-->>Admin: 400 Bad Request (RespConfigCheckFailed)
    end
```
Sources: [cli/http/server.go:80-82](), [cli/http/server.go:108-178](), [cli/http/resp.go:20-35]()

---

## Logging and Output Configuration

eCapture offers flexible output routing to balance human readability with machine-parsable requirements.

*   **Output Priority**: If both `--ecaptureq` (WebSocket) and `--eventaddr` (TCP/File) are set, eCapture prioritizes the structured eCaptureQ stream [docs/event-forward-api.md:64-70]().
*   **Target Types**: Supports local files, `tcp://` addresses, and `ws://` endpoints for both runtime logs (`--logaddr`) and capture data (`--eventaddr`) [docs/event-forward-api.md:24-37]().
*   **Log Rotation**: Supports size-based and time-based rotation to prevent disk exhaustion in high-traffic environments.

For details, see [Logging and Output Configuration](#4.3).

---

## Performance Overhead and Benchmarks

Running eBPF uprobes introduces overhead at the function entry and exit points. eCapture is optimized to minimize this impact, but production users should be aware of the performance model.

*   **Uprobe Latency**: Typically 1-2 microseconds per hook.
*   **Data Path**: Uses `perf_buffer` or `ring_buffer` for efficient kernel-to-userspace transfer.
*   **Resource Control**: The `--mapsize` flag allows tuning the eBPF map memory footprint [cli/cmd/root.go:165]().

For details, see [Performance Overhead and Benchmarks](#4.4).

---

## Summary Table: Integration Flags

| Flag | Purpose | Format |
| :--- | :--- | :--- |
| `--listen` | Enables the HTTP Dynamic Config API | JSON over HTTP |
| `--ecaptureq` | Enables WebSocket Protobuf streaming | Protobuf (LogEntry) |
| `--eventaddr` | Redirects captured events to file/network | Plain Text / Hex |
| `--logaddr` | Redirects eCapture runtime logs | Plain Text |

Sources: [docs/remote-config-update-api.md:7-10](), [docs/event-forward-api.md:11-16]()

---

