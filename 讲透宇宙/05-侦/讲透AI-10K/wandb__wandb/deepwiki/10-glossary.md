<!-- source: DeepWiki mcp.deepwiki.com · repo wandb/wandb · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG.unreleased.md](CHANGELOG.unreleased.md)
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
- [core/internal/version/version.go](core/internal/version/version.go)
- [core/pkg/service_go_proto/wandb_internal.pb.go](core/pkg/service_go_proto/wandb_internal.pb.go)
- [wandb/__init__.py](wandb/__init__.py)
- [wandb/__init__.pyi](wandb/__init__.pyi)
- [wandb/__init__.template.pyi](wandb/__init__.template.pyi)
- [wandb/env.py](wandb/env.py)
- [wandb/proto/v5/wandb_internal_pb2.py](wandb/proto/v5/wandb_internal_pb2.py)
- [wandb/proto/v5/wandb_internal_pb2.pyi](wandb/proto/v5/wandb_internal_pb2.pyi)
- [wandb/proto/v6/wandb_internal_pb2.py](wandb/proto/v6/wandb_internal_pb2.py)
- [wandb/proto/v6/wandb_internal_pb2.pyi](wandb/proto/v6/wandb_internal_pb2.pyi)
- [wandb/proto/v7/wandb_internal_pb2.py](wandb/proto/v7/wandb_internal_pb2.py)
- [wandb/proto/v7/wandb_internal_pb2.pyi](wandb/proto/v7/wandb_internal_pb2.pyi)
- [wandb/proto/wandb_internal.proto](wandb/proto/wandb_internal.proto)
- [wandb/proto/wandb_internal_pb2.py](wandb/proto/wandb_internal_pb2.py)
- [wandb/wandb_run.py](wandb/wandb_run.py)
- [xpu/src/wandb_internal.rs](xpu/src/wandb_internal.rs)

</details>



This glossary defines key codebase-specific terms, abbreviations, and domain concepts used throughout the Weights & Biases (W&B) codebase. It bridges the natural language jargon with precise code entities (functions, classes, modules, protobuf messages) to aid developers and contributors in understanding the system architecture and workflow in full technical detail.

---

## Run / Run Object

A **Run** is the conceptual core of W&B. It represents a single ML experiment execution that logs metrics, parameters, artifacts, and metadata.

- The Python SDK exposes the user-facing `Run` class (`wandb.sdk.wandb_run.Run`), which manages the lifecycle and API of a run.
- Runs can be initialized with `wandb.init()` from the Python SDK interface.
  
Details:
- `Run` handles logging via methods like `.log()`, `.save()`, `.watch()`, and interacts with artifact APIs (`log_artifact`, `use_artifact`).
- The global variable `wandb.run` may hold the current active run instance.
- Run lifecycle includes starting, active logging, and finishing.

References in code:
- Python SDK run class: `wandb.sdk.wandb_run.Run` (defined near `wandb/__init__.py` lines ~80-110, and referenced in `wandb/__init__.py` lines 31, 87-105)
- Initialization `wandb.init()` creates or reuses `Run` objects and configures the environment (`wandb/__init__.py` lines 31-1320 approx).

---

## Record

A **Record** is an internal, serialized unit of data representing updates to the run’s state.

- Records capture logged data: metrics, config, output logs, artifacts, system stats, alerts, telemetry, run metadata, etc.
- Stored persistently on disk in a transaction log (`.wandb` files).
- Protobuf message defined in `wandb/proto/wandb_internal.proto`: `Record` message.
- Records form the transaction log for a run: used for replay, synchronization, and upload.

Key protobuf message snippet:
```protobuf
message Record {
  int64 num = 1;
  oneof record_type {
    HistoryRecord history = 2;
    SummaryRecord summary = 3;
    ...
    RunRecord run = 17;
    RunExitRecord exit = 18;
    FinalRecord final = 20;
    ...
  }
  Control control = 16;
  string uuid = 19;
  ...
}
```

These are sent from the SDK process(s) to the core service for handling and eventual upload to the backend.

Codebase usage:
- `RunRecord` represents run metadata such as run_id, project, entity, tags, notes (`RunRecord` is a protobuf message within Record).
- Other specialized records include HistoryRecord (metrics), OutputRecord (console logs), ArtifactRecord (artifact changes).

References:
- `wandb/proto/wandb_internal.proto` lines ~30-230.

---

## Stream

A **Stream** is a central internal component in the Go `wandb-core` service process.

- It manages asynchronous processing of incoming Records for a single run.
- The stream has components arranged in a pipeline:
  - **Handler**: preprocesses incoming work to metric handlers, summaries, system monitoring.
  - **Writer**: persists records to transaction log on disk.
  - **Sender**: uploads data, files, artifacts asynchronously.
- The Stream interacts with event queues, flow control, and run state for efficient multi-run, multi-client operation.
  
Key Go types:
- `Stream` struct in `core/internal/stream/stream.go` initializes with a runWork channel, `Handler`, `Sender`, and other components.
- Methods:
  - `Start()` runs goroutines for handler and sender processing.
  - Handles transaction log saving to `.wandb` file, replay, and run history streaming.

Core flow (simplified):

```mermaid
flowchart TD
  A["Python SDK (Run/Record)"]
  B["Stream (go)"]
  C["Handler"]
  D["Transaction Log Writer"]
  E["Sender"]
  F["Backend Server"]

  A -->|RPC sends Record| B
  B --> C
  C --> D
  D --> E
  E --> F
```

References:
- `core/internal/stream/stream.go` lines 40-180
- `core/internal/stream/handler.go` lines 50-160
- `core/internal/stream/sender.go` lines 40-200

---

## Handler

The **Handler** processes incoming `Work` derived from Records in a non-blocking manner.

- Responsible for:
  - Applying metric updates,
  - Interacting with system monitors,
  - Forwarding processed work downstream to Writer and Sender.

Key details:
- Defined in `core/internal/stream/handler.go`.
- Holds current run state such as summaries and partial history.
- Maintains rate limiting for logs.
- Has a method `Do(<-chan Work)` processing work from the stream.

---

## Sender

The **Sender** executes blocking operations for a run:

- Uploading files, artifacts, and aggregated data to the backend.
- Interacts with Go services managing network, file transfers, and run lifecycle.
- Runs synchronously handling file uploads in batches and network requests.

Details:
- Defined in `core/internal/stream/sender.go`.
- Uses dependencies like `FileStream`, `FileTransferManager`, `UploaderFactory`.
- Coordinates with run summary, run handle, and step tracking.
- Maintains a waitgroup for artifact uploads and manages flow control.

---

## Transaction Log

- The **Transaction Log** is a local disk file storing a sequential log of all run Records.
- Enables replay of runs offline or resuming uploads.
- Saves every run-modifying change persistently.
- The file location is typically `.wandb/0/runID/wandb-history.jsonl` or `.wandb/transaction.log`.
- Managed by Writer and Reader components inside the `core/internal/transactionlog` package.
- Stream uses the Transaction Log to ensure data durability and consistency.

---

## Artifact

Artifacts are snapshots of data or models versioned and tracked across runs.

- Managed by `wandb.sdk.Artifact` in Python.
- Artifacts have manifests, content addressable storage, and history.
- Uploads/downloads handled in Go service using the ArtifactSaveManager.
- Artifacts include datasets, model files, or other large files.

---

## Metric

- Metrics are numeric values recorded per step during runs.
- Managed in Python using `wandb.define_metric()` and logged with `run.log()`.
- Internally, metrics feed into HistoryRecords.
- Handled in Go by `runmetric.MetricHandler`.
- Summaries aggregate metric statistics.
- Step assignment and updates handled by `HistoryStepTracker` in the sender.

---

## Configuration (Settings & Config)

- **Settings**: Global environment/process-level configuration controlling operation mode, backend URLs, API keys, etc.
  - Represented by `wandb.sdk.Settings` class in Python and `settings.Settings` Go struct.
- **Config**: Per-run hyperparameter and experiment configuration, defined at run startup (via `wandb.init(config=...)`).
  - Stored as part of the run state and shared via ConfigRecords.
- Environment variables for configuration (e.g. `WANDB_ENTITY`, `WANDB_PROJECT`) are defined in `wandb/env.py`.
- Settings impact offline mode, resume behavior, and storage policies.

---

## IPC and Protocol Buffers

Communication between Python SDK and Go service uses gRPC and Protocol Buffers messages.

- The `Record`, `Result`, `Request`, and `Response` protobuf messages are defined in `wandb/proto/wandb_internal.proto`.
- Python SDK sends Records to the service, which sends back Results and Responses asynchronously.
- Messages are versioned to ensure forward and backward compatibility.
- IPC implements flow control and message queuing.

---

## W&B Backend API

- The backend GraphQL API is accessed via GraphQL clients:
  - Python uses internal API clients.
  - Go sends GraphQL requests via `graphql.Client` interface.
- Metadata about runs, artifacts, sweeps, users, projects are stored and queried here.
- Backend authentication is managed via API keys or tokens; managed by the `CredentialProvider`.

---

## W&B LEET TUI

- The **LEET TUI** (Terminal User Interface) is a terminal-based UI for inspecting runs, metrics, logs, and history data locally.
- Reads from `.wandb` files and displays metrics, system stats, and console output interactively.
- Supports data sources like LevelDB and Parquet local history readers.

---

## Diagram: Natural Language Terms to Code Entities (Python Side)

```mermaid
flowchart TD
  run["Run (concept)"] -->|implemented by| RunClass["wandb.sdk.wandb_run.Run"]
  RunClass -->|logs data via| logMethod["Run.log()"]
  RunClass -->|initializes via| initFunction["wandb.init()"]
  run -->|has config| ConfigObj["wandb.sdk.wandb_config.Config"]
  run -->|has summary| SummaryObj["wandb.sdk.wandb_summary.Summary"]
  run -->|handles artifacts| ArtifactClass["wandb.sdk.Artifact"]
  ArtifactClass -->|manages TTL| ArtifactTTL["wandb.sdk.artifacts.artifact_ttl.ArtifactTTL"]
  wandbInit["wandb.init()"] --> RunClass
  logCall["wandb.log()"] --> logMethod

  subgraph PythonSDK
    RunClass
    logMethod
    initFunction
    ConfigObj
    SummaryObj
    ArtifactClass
  end
```

Sources: `wandb/__init__.py` (lines 31-110, 82-105), `wandb/wandb_run.py`(5-8)(), `wandb/sdk/artifacts/artifact_ttl.py`(1-50)()

---

## Diagram: Natural Language Terms to Code Entities (Go Service Side)

```mermaid
flowchart TD
  sdk["Python SDK"] -->|sends Record messages| stream["Stream (core/internal/stream/stream.go)"]
  stream --> handler["Handler (core/internal/stream/handler.go)"]
  handler --> writer["Writer (transactionlog.Writer)"]
  writer --> sender["Sender (core/internal/stream/sender.go)"]
  sender --> backend["Backend Server (GraphQL + Storage)"]

  subgraph WandbCoreService
    stream
    handler
    writer
    sender
  end
```

Sources: `core/internal/stream/stream.go` (lines 40-180), `core/internal/stream/handler.go` (lines 50-160), `core/internal/stream/sender.go` (lines 40-200)

---

## Key Terms Summary Table

| Term            | Description                                                                                             | Related Code Entities & Files                                   |
|-----------------|-----------------------------------------------------------------------------------------------------|----------------------------------------------------------------|
| Run             | Single ML experiment execution. Lifecycle managed in Python `Run` class.                             | `wandb.sdk.wandb_run.Run`, `wandb/__init__.py` [31-120]()     |
| Record          | Protobuf message representing atomic run update, persisted in transaction log.                      | `wandb_internal.proto` [35-229]()                              |
| Stream          | Go service component managing asynchronous processing of run Records.                               | `core/internal/stream/stream.go` [40-180]()                    |
| Handler         | Non-blocking preprocessor of incoming `Work` from Records.                                          | `core/internal/stream/handler.go` [50-160]()                   |
| Sender          | Blocking uploader of files, artifacts, and data to backend.                                         | `core/internal/stream/sender.go` [40-200]()                    |
| Transaction Log | Persistent on-disk file storing sequential run records.                                             | Implemented in `transactionlog` package (invoked by Stream)    |
| Artifact        | Versioned datasets/models tracked by W&B. Managed in Python and Go with upload/download handling.  | `wandb.sdk.Artifact`, `core/pkg/artifacts` package             |
| Metric          | Numeric measurement logged during a run.                                                           | `wandb.define_metric()`, backend metric handler `runmetric`    |
| Config / Settings | Configuration governing run and session behavior. Environment variables in `wandb/env.py`.        | `wandb.sdk.Settings`, `wandb.sdk.wandb_config.Config`          |
| IPC             | Inter-process communication with protobuf messages between Python SDK and Go service.               | `wandb_internal.proto`, gRPC transport                         |
| Backend API     | GraphQL API servicing run metadata, artifacts, sweeps, user management.                             | Used via `graphql.Client` in Go service                         |
| LEET TUI        | Terminal UI for interactive run inspection and metrics exploration.                                | Implemented in `wandb leet` CLI tooling                         |

---

This glossary connects the high-level W&B concepts with the detailed codebase implementation, enabling efficient navigation and understanding of the core system.

---

Sources:  
- `wandb/__init__.py` [11-125]()  
- `wandb/wandb_run.py` [6-8]()  
- `wandb/proto/wandb_internal.proto` [1-229]()  
- `core/internal/stream/stream.go` [40-180]()  
- `core/internal/stream/handler.go` [50-160]()  
- `core/internal/stream/sender.go` [40-200]()  
- `wandb/env.py` [1-238]()