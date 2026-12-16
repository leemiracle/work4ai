<!-- source: DeepWiki mcp.deepwiki.com · repo wandb/wandb · page 3 wandb-core Service · fetched 2026-11-19 -->

# wandb-core Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/internal/runsync/wire.go](core/internal/runsync/wire.go)
- [core/internal/runsync/wire_gen.go](core/internal/runsync/wire_gen.go)
- [core/internal/stream/handler.go](core/internal/stream/handler.go)
- [core/internal/stream/handler_test.go](core/internal/stream/handler_test.go)
- [core/internal/stream/recordparser.go](core/internal/stream/recordparser.go)
- [core/internal/stream/sender.go](core/internal/stream/sender.go)
- [core/internal/stream/sender_test.go](core/internal/stream/sender_test.go)
- [core/internal/stream/stream.go](core/internal/stream/stream.go)
- [core/internal/stream/streaminject.go](core/internal/stream/streaminject.go)
- [core/internal/stream/wire_gen.go](core/internal/stream/wire_gen.go)

</details>



## Purpose and Scope

The `wandb-core` service is a Go-based background process responsible for performance-critical tasks during Weights & Biases runs, including asynchronous file uploads, system metrics collection, TensorBoard ingestion, and backend communication via GraphQL [core/internal/stream/stream.go:38-44](). It operates as an independent process from the Python SDK, communicating through Protocol Buffer messages over IPC [core/internal/stream/stream.go:40-44]().

As a parent page, this document provides a high-level architectural summary of the Go service components. For deep implementation details, refer to the individual child pages linked below.

Sources: [core/go.mod:1-42](), [core/internal/stream/stream.go:38-44]()

---

## Core Service Architecture & Code Entities

```mermaid
graph TB
    subgraph "Natural Language Space"
        Client["User SDK Process"]
        Pipeline["Stream Pipeline"]
        Uploads["File Manager"]
        Metrics["System Metrics"]
    end

    subgraph "Code Entity Space"
        IPC["ipc.Server<br/>core/internal/ipc"]
        StreamStruct["stream.Stream<br/>core/internal/stream/stream.go"]
        HandlerStruct["stream.Handler<br/>core/internal/stream/handler.go"]
        SenderStruct["stream.Sender<br/>core/internal/stream/sender.go"]
        UploaderStruct["runfiles.Uploader<br/>core/internal/runfiles/uploader.go"]
        MonitorStruct["monitor.SystemMonitor<br/>core/internal/monitor"]
    end

    Client -->|"Protobuf"| IPC
    IPC --> StreamStruct
    StreamStruct --> HandlerStruct
    StreamStruct --> SenderStruct
    HandlerStruct --> MonitorStruct
    SenderStruct --> UploaderStruct
```

**Diagram: Bridging Natural Language Concepts to Code Entities**

Sources: [core/internal/stream/stream.go:44-94](), [core/internal/stream/handler.go:66-122](), [core/internal/stream/sender.go:72-160]()

---

## Sub-Topics and Child Pages

### 3.1 Service Architecture
The service architecture encompasses Go module dependencies, server and connection management, multi-cloud storage support (AWS, GCP, Azure), and the overall lifecycle of the `wandb-core` process. It initializes required transports and manages concurrency barriers between workers.

For details, see [Service Architecture](#3.1).

Sources: [core/go.mod:1-42](), [core/internal/stream/stream.go:100-155]()

---

### 3.2 File Management
The file management subsystem handles run file uploads through `runfiles.Uploader`, `savedFile`, `uploadBatcher`, and `filetransfer` backends. It applies upload policies (`NOW`, `LIVE`, `END`), deduplicates payloads, and interacts with cloud storage providers.

For details, see [File Management](#3.2).

Sources: [core/internal/runfiles/uploader.go:28-108](), [core/internal/runfiles/saved_file.go:17-75]()

---

### 3.3 Protocol Communication
Protocol communication relies on Protocol Buffer definitions (`wandb_internal.proto`, `wandb_server.proto`, telemetry) to define messages passed between the Python client and the Go service. `RecordParser` translates incoming raw records into structured work units.

For details, see [Protocol Communication](#3.3).

Sources: [core/internal/stream/recordparser.go:27-34]()

---

### 3.4 Stream Pipeline
The stream pipeline coordinates the flow of work using `stream.Stream`, `stream.Handler`, and `stream.Sender`. Incoming records pass through a non-blocking preprocessing `Handler` and are processed via blocking operations in the `Sender`, supported by transaction log persistence and flow control.

For details, see [Stream Pipeline](#3.4).

Sources: [core/internal/stream/stream.go:44-94](), [core/internal/stream/handler.go:66-122](), [core/internal/stream/sender.go:72-160]()

---

### 3.5 FileStream and Run State
`FileStream` manages collect and transmit loops to push run history, summary dictionaries, configuration trees, and console log streams back to the W&B backend service asynchronously.

For details, see [FileStream and Run State](#3.5).

Sources: [core/internal/stream/sender.go:98-101]()

---

### 3.6 System Metrics and Observability
The `monitor` package orchestrates system metric collection across host resources and accelerators (via xpu Rust GPU collectors), integrates core logging, and exposes an OpenTelemetry analytics proxy.

For details, see [System Metrics and Observability](#3.6).

Sources: [core/internal/monitor/monitor.go:1-50]()

---

### 3.7 TensorBoard Ingestion
TensorBoard event ingestion reads `tfevent` files via `tensorboard.TBHandler`, parses them, converts them into equivalent W&B metric values, and routes them through the emitter pipeline.

For details, see [TensorBoard Ingestion](#3.7).

Sources: [core/internal/tensorboard/tbhandler.go:1-50]()

---

### 3.8 Offline Sync and Run Reading
Offline sync functionality uses the beta sync CLI and `runsync` package to read persisted run data (using Parquet or LevelDB history readers) and replay or synchronize runs to the W&B cloud when connectivity is restored.

For details, see [Offline Sync and Run Reading](#3.8).

Sources: [core/internal/runsync/wire_gen.go:30-114]()

---

