<!-- source: DeepWiki mcp.deepwiki.com · repo triton-inference-server/server · page 3 Server Components · fetched 2026-11-19 -->

# Server Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/protocol/README.md](docs/protocol/README.md)
- [docs/protocol/extension_binary_data.md](docs/protocol/extension_binary_data.md)
- [docs/protocol/extension_classification.md](docs/protocol/extension_classification.md)
- [docs/protocol/extension_generate.md](docs/protocol/extension_generate.md)
- [docs/protocol/extension_model_configuration.md](docs/protocol/extension_model_configuration.md)
- [docs/protocol/extension_schedule_policy.md](docs/protocol/extension_schedule_policy.md)
- [docs/protocol/extension_sequence.md](docs/protocol/extension_sequence.md)
- [docs/protocol/extension_shared_memory.md](docs/protocol/extension_shared_memory.md)
- [docs/protocol/extension_statistics.md](docs/protocol/extension_statistics.md)
- [qa/L0_grpc/python_grpc_aio_test.py](qa/L0_grpc/python_grpc_aio_test.py)
- [qa/L0_grpc/test.sh](qa/L0_grpc/test.sh)
- [qa/L0_http/generate_endpoint_test.py](qa/L0_http/generate_endpoint_test.py)
- [qa/L0_http/http_input_size_limit_test.py](qa/L0_http/http_input_size_limit_test.py)
- [qa/L0_http/http_test.py](qa/L0_http/http_test.py)
- [qa/L0_http/test.sh](qa/L0_http/test.sh)
- [qa/L0_lifecycle/lifecycle_test.py](qa/L0_lifecycle/lifecycle_test.py)
- [qa/L0_lifecycle/test.sh](qa/L0_lifecycle/test.sh)
- [qa/L0_response_statistics/response_statistics_test.py](qa/L0_response_statistics/response_statistics_test.py)
- [qa/L0_response_statistics/test.sh](qa/L0_response_statistics/test.sh)
- [qa/L0_secure_grpc/test.sh](qa/L0_secure_grpc/test.sh)
- [qa/L0_server_status/server_status_test.py](qa/L0_server_status/server_status_test.py)
- [qa/L0_server_status/test.sh](qa/L0_server_status/test.sh)
- [src/command_line_parser.cc](src/command_line_parser.cc)
- [src/command_line_parser.h](src/command_line_parser.h)
- [src/common.cc](src/common.cc)
- [src/common.h](src/common.h)
- [src/grpc/grpc_server.cc](src/grpc/grpc_server.cc)
- [src/grpc/grpc_server.h](src/grpc/grpc_server.h)
- [src/http_server.cc](src/http_server.cc)
- [src/http_server.h](src/http_server.h)
- [src/main.cc](src/main.cc)

</details>



This page is the landing page for all server-side implementation topics. It describes the structure of the `tritonserver` process: how the command-line parser, core inference engine, network endpoint servers, and support services relate to each other.

For build tooling and packaging, see [Building and Deployment](#2). For how models are loaded and managed, see [Model Management](#4). For the inference request pipeline, see [Inference Pipeline](#5).

---

## Source File Map

| File | Primary Role |
|---|---|
| `src/main.cc` | Binary entry point, endpoint orchestration, shutdown |
| `src/command_line_parser.h/.cc` | `TritonParser`, `TritonServerParameters` |
| `src/http_server.h/.cc` | `HTTPServer`, `HTTPAPIServer`, `HTTPMetricsServer` |
| `src/grpc/grpc_server.h/.cc` | `grpc::Server` |
| `src/sagemaker_server.h/.cc` | `SagemakerAPIServer` |
| `src/vertex_ai_server.h/.cc` | `VertexAiAPIServer` |
| `src/shared_memory_manager.h/.cc` | `SharedMemoryManager` |
| `src/tracer.h/.cc` | `TraceManager` |
| `src/common.h/.cc` | Shared constants, error macros, utility functions |

Sources: [src/main.cc:56-75](), [src/command_line_parser.h:81-110](), [src/http_server.h:79-128]()

---

## Component Topology

All endpoint servers are created in `src/main.cc`. They all hold a `shared_ptr` to the same `TRITONSERVER_Server` instance and to the single `SharedMemoryManager` instance.

**Diagram: Server Component Topology**

```mermaid
graph TB
    maincc["main()"]

    subgraph parsing["src/command_line_parser.cc"]
        TP["getopt_long"]
        TSP["TritonServerParameters"]
    end

    subgraph core["Core Library Entities"]
        TS["TRITONSERVER_Server"]
        SMM["SharedMemoryManager"]
        TM["TraceManager"]
    end

    subgraph endpoints["Endpoint Servers (src/main.cc)"]
        HTTP["HTTPAPIServer"]
        GRPC["triton::server::grpc::Server"]
        MET["HTTPMetricsServer"]
        SM["SagemakerAPIServer"]
        VAI["VertexAiAPIServer"]
    end

    maincc --> TP
    TP --> TSP
    TSP --> TS
    maincc --> SMM
    maincc --> TM

    maincc --> HTTP
    maincc --> GRPC
    maincc --> MET
    maincc --> SM
    maincc --> VAI

    HTTP --> TS
    HTTP --> SMM
    GRPC --> TS
    GRPC --> SMM
    MET --> TS
    SM --> TS
    SM --> SMM
    VAI --> TS
    VAI --> SMM
```

Sources: [src/main.cc:107-210](), [src/command_line_parser.cc:52-88](), [src/command_line_parser.h:111-248]()

---

## HTTP Server Class Hierarchy

The `HTTPServer` base class wraps `libevhtp` (libevent-based HTTP). `HTTPAPIServer` is the standard KServe-compatible REST endpoint. `SagemakerAPIServer` and `VertexAiAPIServer` extend `HTTPAPIServer` to remap routes for their respective cloud platforms.

**Diagram: HTTPServer Class Hierarchy**

```mermaid
classDiagram
    class HTTPServer {
        +Start() TRITONSERVER_Error*
        +Stop() TRITONSERVER_Error*
        #Handle(evhtp_request_t* req) void
        #evhtp_t* htp_
        #event_base* evbase_
        #thread worker_
        #uint32_t conn_cnt_
    }
    class HTTPAPIServer {
        +Create() TRITONSERVER_Error*
        #Handle(evhtp_request_t* req) void
    }
    class HTTPMetricsServer {
        +Create() TRITONSERVER_Error*
        #Handle(evhtp_request_t* req) void
        -RE2 api_regex_
    }
    class SagemakerAPIServer {
        +Create() TRITONSERVER_Error*
        #Handle(evhtp_request_t* req) void
    }
    class VertexAiAPIServer {
        +Create() TRITONSERVER_Error*
        #Handle(evhtp_request_t* req) void
    }
    HTTPServer <|-- HTTPAPIServer
    HTTPServer <|-- HTTPMetricsServer
    HTTPAPIServer <|-- SagemakerAPIServer
    HTTPAPIServer <|-- VertexAiAPIServer
```

Sources: [src/http_server.h:80-127](), [src/http_server.h:131-158](), [src/http_server.h:193-210]()

---

## Startup and Shutdown Sequence

The server initializes the core engine via `TRITONSERVER_ServerNew` and then starts the network services. It uses a signal handler to catch termination signals and trigger a graceful shutdown.

**Diagram: main() Startup and Shutdown Flow**

```mermaid
flowchart TD
    A["TritonParser::Parse()"] --> B["TRITONSERVER_ServerOptionsNew()"]
    B --> C["TRITONSERVER_ServerNew()"]
    C --> D["TraceManager::Create()"]
    D --> E["RegisterSignalHandler()"]
    E --> F["StartEndpoints()"]
    F --> G["StartGrpcService()"]
    F --> H["StartHttpService()"]
    F --> I["StartMetricsService()"]
    G --> J["Wait on signal_exiting_"]
    H --> J
    I --> J
    J --> K["StopEndpoints() Graceful"]
    K --> L["TRITONSERVER_ServerDelete()"]
```

Sources: [src/main.cc:107-152](), [src/main.cc:439-580]()

---

## Endpoint Configuration Reference

Each endpoint is controlled by both a compile-time feature flag and a runtime argument stored in `TritonServerParameters`.

| Endpoint | Class | Default Port | On by Default | Compile-time Flag |
|---|---|---|---|---|
| HTTP/REST API | `HTTPAPIServer` | 8000 | Yes | `TRITON_ENABLE_HTTP` |
| gRPC API | `triton::server::grpc::Server` | 8001 | Yes | `TRITON_ENABLE_GRPC` |
| Prometheus Metrics | `HTTPMetricsServer` | 8002 | Yes | `TRITON_ENABLE_METRICS` |
| SageMaker | `SagemakerAPIServer` | 8080 | No | `TRITON_ENABLE_SAGEMAKER` |
| Vertex AI | `VertexAiAPIServer` | 8080 | No | `TRITON_ENABLE_VERTEX_AI` |

Sources: [src/main.cc:84-103](), [src/command_line_parser.h:192-242]()

---

## Component Descriptions

### Server Lifecycle and Main Entry Point
*Details: [Server Lifecycle and Main Entry Point](#3.1)*

`src/main.cc` owns the top-level lifecycle. `TritonParser` parses `argv` into `TritonServerParameters` [src/command_line_parser.h:111-248](). The server enters a wait loop until `signal_exiting_` is true, then executes `StopEndpoints` [src/main.cc:550-570]().

### gRPC Server
*Details: [gRPC Server](#3.2)*

`triton::server::grpc::Server` manages the gRPC frontend. It uses a `CommonCallData` state machine to handle non-inference RPCs [src/grpc/grpc_server.cc:80-144]() and specialized handlers for inference requests.

### HTTP Server and REST API
*Details: [HTTP Server and REST API](#3.3)*

`HTTPAPIServer` implements the KServe-compatible API using `libevhtp`. It handles request routing via regex and manages data conversion between JSON/Binary and Triton's internal tensor format [src/http_server.cc:93-180]().

### Shared Memory Manager
*Details: [Shared Memory Management](#3.4)*

The `SharedMemoryManager` tracks registered system and CUDA shared memory regions [src/main.cc:58-61](). It allows endpoints to perform zero-copy data transfers by passing memory handles directly to the core.

### Storage Backends
*Details: [Storage Backends](#3.5)*

Triton supports loading models from various cloud providers (S3, GCS, Azure) through a filesystem abstraction. This is configured via the `--model-repository` flag parsed during startup [src/command_line_parser.h:130-131]().

### SageMaker and Vertex AI Integration
*Details: [SageMaker and Vertex AI Integration](#3.6)*

These servers wrap the `HTTPAPIServer` to provide compatibility with AWS and GCP inference protocols. `SagemakerAPIServer` maps requests to `/ping` and `/invocations` [src/main.cc:195-198]().

---

## Shared Utilities

`src/common.h` defines error-handling macros and constants used across the server:

- `RETURN_IF_ERR(X)`: Returns the error if `X` is not success.
- `FAIL_IF_ERR(X, MSG)`: Logs `MSG` and exits if `X` is an error.
- `HTTP_DEFAULT_MAX_INPUT_SIZE`: Default limit for HTTP request bodies [src/main.cc:183]().

Sources: [src/common.h:1-100](), [src/http_server.cc:51-70]()

---

