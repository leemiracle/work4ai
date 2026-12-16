<!-- source: DeepWiki mcp.deepwiki.com · repo wandb/wandb · page 6 Internal Communication · fetched 2026-11-19 -->

# Internal Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wandb/sdk/interface/interface.py](wandb/sdk/interface/interface.py)
- [wandb/sdk/interface/interface_queue.py](wandb/sdk/interface/interface_queue.py)
- [wandb/sdk/interface/interface_shared.py](wandb/sdk/interface/interface_shared.py)
- [wandb/sdk/interface/interface_sock.py](wandb/sdk/interface/interface_sock.py)

</details>



The Weights & Biases (wandb) SDK employs a robust internal communication architecture to separate user-facing code from background processes that handle network communication, file uploads, and system metrics. This communication is realized via message-passing with Protocol Buffer (protobuf) messages between components, often crossing process boundaries. This page presents a high-level overview of the internal message protocol, the interface abstractions for sending and receiving messages, and the main components responsible for processing those messages.

Related child pages provide deeper technical insight into message handling ([Message Handling](#6.1)) and the interface layer ([Interface Layer](#6.2)).

---

## Overview

The SDK architecture separates the user Python process from an internal service process to isolate concerns such as network I/O and state persistence. Communication between the processes occurs over two Python queues:

- A **Record Queue** (`record_q`) carrying `Record` protobuf messages from the user process to the internal service process.
- A **Result Queue** (`result_q`) carrying `Result` protobuf messages from the internal service back to the user process.

The user-facing SDK methods (e.g., `wandb.init()`, `wandb.log()`) generate `Record` messages that are dispatched through an interface layer into the record queue. The internal service uses a `HandleManager` to consume records, invoking correct handlers based on message type, and a `SendManager` to perform backend API calls and emit results. Results flow back to the user via the result queue supporting request-response interactions.

```mermaid
flowchart LR
    subgraph UserProcess["User Process"]
        UC["User Code<br/>(e.g. wandb.init, wandb.log)"]
        InterfaceQ["InterfaceQueue"]
    end

    subgraph InternalProcess["Internal Service Process"]
        RQ["record_q<br/>(Queue[Record])"]
        HandleMgr["HandleManager"]
        SendMgr["SendManager"]
        ResQ["result_q<br/>(Queue[Result])"]
    end

    UC -->|create Record| InterfaceQ
    InterfaceQ -->|publish Record| RQ
    HandleMgr -->|consume Record| RQ
    HandleMgr -->|dispatch record| SendMgr
    SendMgr -->|send Result| ResQ
    InterfaceQ -->|consume Result| ResQ
```

This design enables stable, asynchronous communication with clear boundaries and failure isolation between user code and internal logic.

Sources: [wandb/sdk/interface/interface_queue.py:1-50](), [wandb/sdk/internal/handler.py:90-107](), [wandb/sdk/internal/sender.py:196-244]()

---

## Protocol Buffers and Message Types

Communication relies on strongly typed protobuf messages defined in `wandb_internal.proto`. The SDK supports protobuf versions 4, 5, and 6 using versioned generated code located in `wandb/proto/v4/`, `v5/`, and `v6/`. Dynamic import logic selects the correct version at runtime.

### Core Messages

| Message Type | Direction | Purpose |
|--------------|------------|---------|
| `Record` | User → Internal | Main message container sent from user to internal service; contains exactly one of several record types. |
| `Result` | Internal → User | Response message sent from internal service back to user; contains exactly one of several result or response types. |
| `Request` | Embedded in `Record` | Requests from user needing synchronous responses. |
| `Response` | Embedded in `Result` | Responses corresponding to `Request` messages. |
| `Control` | Metadata in all messages | Contains routing and flow control data like mailbox slot, request/response flag, connection IDs |

### Record Type Oneofs

`Record` messages include one of these record types:

| Record Type         | Typical API Trigger       | Description                                    |
|---------------------|---------------------------|------------------------------------------------|
| `RunRecord`         | `wandb.init()`            | Run initialization info (entity, project, config) |
| `HistoryRecord`     | `wandb.log()`             | Metric values logged at a step                  |
| `ConfigRecord`      | `wandb.config.update()`   | Configuration changes                           |
| `SummaryRecord`     | `run.summary.update()`    | Summarized metrics                              |
| `FilesRecord`       | `wandb.save()`            | Files to upload with policies                   |
| `ArtifactRecord`    | `artifact.save()`         | Artifact manifests and metadata                 |
| `OutputRecord`      | stdout/stderr capture     | Console output lines                            |
| `OutputRawRecord`   | raw console capture       | Raw console output with ANSI codes              |
| `MetricRecord`      | `wandb.define_metric()`   | Metric definition and properties                |
| `TelemetryRecord`   | Internal usage            | Telemetry data collection                        |
| `RunExitRecord`     | `wandb.finish()`          | Run finalization info and exit code             |
| `Request`           | Various                   | Request messages expecting synchronous response |

### Control Message Features

The `Control` message embedded in all `Record` and `Result` messages controls routing and messaging logic:

- `req_resp` (bool): Marks a message expecting a response (`Result`) message.
- `mailbox_slot`: String ID used to associate request and response in mailbox-based sync.
- `local`: Marks messages that are local and not persisted.
- `always_send`: Forces bypassing of any deduplication or debouncing.
- `end_offset`: Log offset for transaction ordering.
- `flow_control`: Enables backpressure to avoid flooding.

```mermaid
classDiagram
    class Record {
        +Control control
        +oneof record_type
        +Request request
        +RunRecord run
        +HistoryRecord history
        +ConfigRecord config
        +SummaryRecord summary
        +FilesRecord files
        +ArtifactRecord artifact
        +OutputRecord output
        +OutputRawRecord output_raw
        +MetricRecord metric
        +TelemetryRecord telemetry
        +RunExitRecord exit
    }

    class Result {
        +Control control
        +oneof result_type
        +Response response
        +RunUpdateResult run_result
        +HistoryResult log_result
        +SummaryResult summary_result
        +ConfigResult config_result
        +OutputResult output_result
        +RunExitResult exit_result
    }

    class Control {
        +bool req_resp
        +string mailbox_slot
        +bool local
        +bool always_send
        +int64 end_offset
        +bool flow_control
        +string connection_id
    }

    Record *-- Control
    Result *-- Control
    Record o-- Request
    Result o-- Response
```

Sources: [wandb/proto/wandb_internal.proto:27-61](), [wandb/proto/wandb_internal.proto:76-91](), [wandb/proto/wandb_internal.proto:580-667]()

---

## Interface Layer

The interface layer converts Python SDK calls into `Record` protobuf messages and manages queuing/publishing these to the internal process. It follows a layered class hierarchy with shared functionality and specific transport implementations.

```mermaid
classDiagram
    InterfaceBase <|-- InterfaceShared
    InterfaceShared <|-- InterfaceQueue
    InterfaceShared <|-- InterfaceSock

    class InterfaceBase {
        <<abstract>>
        +publish_header()
        +deliver_status()
        +publish_run(Run)
        +publish_config(...)
        +publish_summary(...)
        +publish_files(FilesDict)
        +deliver_link_artifact(...)
    }
    class InterfaceShared {
        +_publish(record, nowait=False)
        +_deliver(record)
        +_make_request(...)
        +_make_record(...)
        +many _publish_* helper methods
    }
    class InterfaceQueue {
        -_record_q: Queue[Record]
        -_result_q: Queue[Result]
        +_publish(record, nowait=False)
        +_deliver(record) -> MailboxHandle[Result]
    }
    class InterfaceSock {
        -_asyncer: AsyncioManager
        -_client: ServiceClient
        +_publish()
        +_deliver()
        +async deliver_async()
    }
```

### InterfaceBase

- Abstract base providing methods to construct various `Record` messages for user actions.
- Contains encoding telemetry and basic helpers.
- Declares abstract methods `_publish_header()`, `_deliver_status()`, and async `deliver_async()`.
- See: [wandb/sdk/interface/interface.py:107-214]()

### InterfaceShared

- Partial implementation of `InterfaceBase`.
- Implements message construction (_make_request, _make_record) for many protobuf record types.
- Declares abstract `_publish` and `_deliver` which subclasses implement for message transport.
- Implements helpers for output, history, telemetry publishing.
- See: [wandb/sdk/interface/interface_shared.py:19-187]()

### InterfaceQueue

- Concrete implementation using Python multiprocessing queues (`record_q` and `result_q`) for IPC.
- Publishes records to `record_q`.
- Creates `MailboxHandle` objects on synchronous request-response calls, wires mailbox slot ID into the record’s control field, then waits on the result queue.
- Typical for standalone internal service without wandb-core Go service.
- See: [wandb/sdk/interface/interface_queue.py:21-59]()

### InterfaceSock

- Interface implementation for async communication with wandb-core Go service via gRPC sockets.
- Uses `AsyncioManager` and `ServiceClient` for communication.
- Implements async `deliver_async` for non-blocking calls.
- See: [wandb/sdk/interface/interface_sock.py:22-59]()

---

## Message Flow Overview

A typical `wandb.init()` call triggers the flow below, highlighting how messages transition from the Python API into low-level backend API calls:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Run as "wandb.Run"
    participant IFace as "InterfaceQueue"
    participant RQ as "record_q"
    participant Handler as "HandleManager"
    participant Writer as "writer_q"
    participant Sender as "SendManager"
    participant API as "InternalApi"
    participant Backend as "W&B Backend"

    User->>Run: wandb.init()
    Run->>IFace: publish_run()
    IFace->>RQ: Record(run=RunRecord)
    Handler->>RQ: get()
    Handler->>Handler: handle_run()
    Handler->>Writer: _dispatch_record()
    Sender->>Writer: get()
    Sender->>Sender: send_run()
    Sender->>API: upsert_run()
    API->>Backend: GraphQL mutation
    Backend-->>API: run create response
    API-->>Sender: run data
    Sender->>IFace: _respond_result()
    IFace-->>Run: run initialized
    Run-->>User: Run object returned
```

---

## Message Handling Components

### HandleManager

- Pulls records from `record_q`.
- Dispatches handling based on message type (`handle_<record_type>`).
- Maintains run state aggregations, e.g., consolidated summary metrics.
- Produces sampled history and processes metric definitions.
- Initiates record forwarding to `SendManager`.

### SendManager

- Receives dispatched records from `HandleManager`.
- Executes backend API calls via `InternalApi` client.
- Handles jobs such as run start, config upload, history flush, file uploads.
- Manages defer state machine for coordinated shutdown.
- Coordinates with file uploaders and optionally the wandb-core service.
  
Both components dispatch processing via dynamic method lookup on record types.

Sources: [wandb/sdk/internal/handler.py:69-161](), [wandb/sdk/internal/sender.py:196-315]()

---

## Mailbox Request-Response Pattern

Certain operations require synchronous responses, implemented by the mailbox pattern:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Interface as "InterfaceQueue"
    participant Mailbox as "Mailbox"
    participant RQ as "record_q"
    participant Handler as "HandleManager"
    participant Sender as "SendManager"
    participant ResQ as "result_q"

    User->>Interface: deliver_link_artifact()
    Interface->>Mailbox: create_handle(slot_id)
    Mailbox-->>Interface: MailboxHandle
    Interface->>RQ: Record(control.mailbox_slot=slot_id, req_resp=True)
    Note over Interface: User blocks on handle.wait()

    Handler->>RQ: get()
    Handler->>Sender: process request
    Sender->>Sender: call API
    Sender->>ResQ: put(Result(control.mailbox_slot=slot_id))

    Interface->>ResQ: get()
    Interface->>Mailbox: deliver(slot_id, Result)
    Mailbox-->>Interface: unblock handle.wait()
    Interface-->>User: return response
```

- `MailboxHandle` is the user-visible future-like object returned when sending a request requiring a response.
- Handles robust failure if the internal service terminates before a response.
- Example usage: waiting on artifact linking or job inputs.

Sources: [wandb/sdk/interface/interface_queue.py:44-59](), [wandb/sdk/mailbox.py:1-100]()

---

## Defer State Machine (Shutdown Sequence)

To ensure consistent and reliable flushing of data on `wandb.finish()`, the SDK implements a multi-state defer mechanism through `DeferRequest` messages. These states dictate flushing order of data segments before run exit.

```mermaid
stateDiagram-v2
    [*] --> BEGIN
    BEGIN --> FLUSH_RUN : 1
    FLUSH_RUN --> FLUSH_STATS : 2
    FLUSH_STATS --> FLUSH_PARTIAL_HISTORY : 3
    FLUSH_PARTIAL_HISTORY --> FLUSH_TB : 4
    FLUSH_TB --> FLUSH_SUM : 5
    FLUSH_SUM --> FLUSH_DEBOUNCER : 6
    FLUSH_DEBOUNCER --> FLUSH_OUTPUT : 7
    FLUSH_OUTPUT --> FLUSH_JOB : 8
    FLUSH_JOB --> FLUSH_DIR : 9
    FLUSH_DIR --> FLUSH_FP : 10
    FLUSH_FP --> JOIN_FP : 11
    JOIN_FP --> FLUSH_FS : 12
    FLUSH_FS --> FLUSH_FINAL : 13
    FLUSH_FINAL --> END : 14
    END --> [*]
```

At each state, the respective component executes specific tasks, such as flushing partial history, finishing file uploaders, or publishing final telemetry. This guarantees that all logged data and files are properly synchronized before the run fully closes.

Sources: [wandb/proto/wandb_internal.proto:650-670](), [wandb/sdk/internal/sender.py:575-640](), [wandb/sdk/internal/handler.py:166-182]()

---

## API Client Integration

`SendManager` relies on an internal API client that wraps GraphQL and REST calls to the W&B backend. This client supports multiple authentication modes and handles retries transparently:

| Method                      | Purpose                            | Called by                 |
|-----------------------------|----------------------------------|---------------------------|
| `upsert_run()`              | Create/update run metadata        | `send_run()`              |
| `run_resume_status()`       | Fetch run state on resume         | Resume logic              |
| `upload_file_retry()`       | Upload single file with retries   | File uploaders            |
| `create_artifact()`         | Create artifact entries           | Artifact handling         |
| `use_artifact()`            | Mark artifact usage               | Artifact usage            |
| `push_to_run_queue()`       | Add job to launch queue           | Launch system             |
| `pop_from_run_queue()`      | Retrieve job from launch queue    | Launch agent              |

Authentication tokens can come from environment variables (`WANDB_API_KEY`), identity token files, or cached credentials.

This client ensures consistent, reliable communication with backend services from the internal process.

Sources: [wandb/sdk/internal/internal_api.py:1-100](), [wandb/apis/internal.py:1-50]()

---

## Summary

The internal communication system in the wandb SDK is designed for:

- Clear separation of user code and background service processes
- Strongly typed message passing using protobuf messages (`Record`, `Result`)
- Flexible interfaces (`InterfaceQueue`, `InterfaceSock`) abstracting transport
- Robust synchronous request-response via mailbox handles
- Coordinated shutdown using defer state machine
- Integration with backend APIs through an internal API client
- Optionally improved performance using a Go-based wandb-core service and grpc interface

This architecture offers extensibility and reliability while hiding the complexity of interprocess communication and backend synchronization from the user.

---

For detailed explanations of message dispatching, mailbox usage, and defer state handling, see the child pages:

- [Message Handling](#6.1)  
- [Interface Layer](#6.2)  
- [Internal API Client](#7.2)  

---

**Sources:**

- wandb/sdk/interface/interface.py:107-214  
- wandb/sdk/interface/interface_shared.py:19-187  
- wandb/sdk/interface/interface_queue.py:21-60  
- wandb/sdk/interface/interface_sock.py:22-60  
- wandb/sdk/internal/handler.py:69-161, 90-148, 166-182  
- wandb/sdk/internal/sender.py:192-244, 368-395, 575-640  
- wandb/sdk/mailbox.py:1-100  
- wandb/proto/wandb_internal.proto:27-91, 580-667, 650-670  
- wandb/sdk/internal/internal_api.py:1-100

---

