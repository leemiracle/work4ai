# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile.sdk](Dockerfile.sdk)
- [README.md](README.md)
- [TRITON_VERSION](TRITON_VERSION)
- [Triton-CCLA-v1.pdf](Triton-CCLA-v1.pdf)
- [build.py](build.py)
- [deploy/aws/values.yaml](deploy/aws/values.yaml)
- [deploy/gcp/values.yaml](deploy/gcp/values.yaml)
- [deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml](deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml)
- [deploy/gke-marketplace-app/server-deployer/build_and_push.sh](deploy/gke-marketplace-app/server-deployer/build_and_push.sh)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml)
- [deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml](deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml)
- [deploy/gke-marketplace-app/server-deployer/schema.yaml](deploy/gke-marketplace-app/server-deployer/schema.yaml)
- [docs/README.md](docs/README.md)
- [docs/client_guide/python.rst](docs/client_guide/python.rst)
- [docs/conf.py](docs/conf.py)
- [docs/contents.rst](docs/contents.rst)
- [docs/generate_docs.py](docs/generate_docs.py)
- [docs/getting_started/quick_deployment.rst](docs/getting_started/quick_deployment.rst)
- [docs/getting_started/quickstart.md](docs/getting_started/quickstart.md)
- [docs/index.md](docs/index.md)
- [docs/introduction/index.md](docs/introduction/index.md)
- [docs/llm_features/speculative_decoding.rst](docs/llm_features/speculative_decoding.rst)
- [docs/perf_benchmark/genai_perf.rst](docs/perf_benchmark/genai_perf.rst)
- [docs/perf_benchmark/model_analyzer.rst](docs/perf_benchmark/model_analyzer.rst)
- [docs/perf_benchmark/perf_analyzer.rst](docs/perf_benchmark/perf_analyzer.rst)
- [docs/user_guide/architecture.md](docs/user_guide/architecture.md)
- [docs/user_guide/debugging_guide.md](docs/user_guide/debugging_guide.md)
- [docs/user_guide/faq.md](docs/user_guide/faq.md)
- [docs/user_guide/jetson.md](docs/user_guide/jetson.md)
- [docs/user_guide/model_analyzer.md](docs/user_guide/model_analyzer.md)
- [docs/user_guide/model_configuration.md](docs/user_guide/model_configuration.md)
- [docs/user_guide/model_repository.md](docs/user_guide/model_repository.md)
- [docs/user_guide/optimization.md](docs/user_guide/optimization.md)
- [docs/user_guide/perf_analyzer.md](docs/user_guide/perf_analyzer.md)
- [enhancements/NNNN-template-complete.md](enhancements/NNNN-template-complete.md)
- [enhancements/NNNN-template-limited.md](enhancements/NNNN-template-limited.md)
- [enhancements/README.md](enhancements/README.md)
- [enhancements/teps/0000-tep-process.md](enhancements/teps/0000-tep-process.md)
- [qa/common/check_copyright.py](qa/common/check_copyright.py)

</details>



## Purpose and Scope

Triton Inference Server is an open-source production inference serving platform that enables deployment of machine learning models from multiple frameworks across diverse hardware environments. This page provides a high-level introduction to Triton's architecture, components, and operational flow.

This overview covers the fundamental system organization and how major subsystems interact. For detailed information on specific subsystems:
- **Architecture**: For details on the layered design and threading model, see [Architecture](#1.1).
- **Key Features**: For a summary of batching, caching, and observability, see [Key Features](#1.2).
- **Build and Deployment**: For build orchestration and Docker details, see pages 2.1 and 2.2.
- **Server Components**: For request handling and C/gRPC/HTTP APIs, see page 3.
- **Backend Integration**: For backend framework details, see page 6.
- **Client Usage**: For client library usage, see page 7.
- **Testing Infrastructure**: For QA and benchmarking, see page 8.

Sources: [README.md:35-48](), [build.py:44-55]()

## What is Triton Inference Server?

Triton Inference Server is designed to streamline AI inferencing by providing a unified serving platform that:

- Supports multiple deep learning frameworks (TensorRT, PyTorch, ONNX, OpenVINO, Python, and more) [README.md:38-42]().
- Deploys across cloud, data center, edge, and embedded devices [README.md:41-43]().
- Runs on NVIDIA GPUs, x86/ARM CPUs, and AWS Inferentia [README.md:42-43]().
- Optimizes performance through dynamic batching, concurrent execution, and sequence batching [README.md:55-60]().
- Provides HTTP/REST and gRPC inference protocols based on the community-developed KServe protocol [README.md:69-72]().

The current development version is `2.69.0dev` [TRITON_VERSION:1](), corresponding to the `26.05dev` container release [build.py:75]().

Sources: [README.md:35-78](), [TRITON_VERSION:1](), [build.py:73-83]()

## System Architecture

The following diagram illustrates the major subsystems and their relationships:

```mermaid
graph TB
    subgraph "Build Infrastructure"
        BuildPy["build.py<br/>Build Orchestrator"]
        DockerBuild["Multi-Stage Docker Build<br/>buildbase → server → sdk"]
        VersionMap["TRITON_VERSION<br/>DEFAULT_TRITON_VERSION_MAP"]
    end
    
    subgraph "Deployment Targets"
        LocalDeploy["Local/Bare Metal"]
        CloudDeploy["Cloud Platforms<br/>GKE, AWS EKS, GCP"]
        ContainerReg["Container Registry<br/>NGC, Custom"]
    end
    
    subgraph "Triton Server Core"
        MainCC["main.cc<br/>TRITONSERVER_Server"]
        HTTPServer["HTTP Server<br/>evhtp, Port 8000"]
        GRPCServer["gRPC Server<br/>Port 8001"]
        MetricsServer["Prometheus Metrics<br/>Port 8002"]
        ModelRepo["Model Repository Manager"]
        Scheduler["Request Scheduler<br/>Dynamic/Sequence Batching"]
    end
    
    subgraph "Backend Ecosystem"
        BackendAPI["TRITONBACKEND API<br/>Model Lifecycle Hooks"]
        TensorRT["tensorrt_backend"]
        ONNX["onnxruntime_backend"]
        PyTorch["pytorch_backend"]
        Python["python_backend"]
        Custom["custom_backends"]
    end
    
    subgraph "Client Ecosystem"
        ClientLibs["Client Libraries<br/>C++, Python, Java, Go"]
        PerfAnalyzer["perf_analyzer"]
        ModelAnalyzer["model_analyzer"]
        OpenAIFrontend["OpenAI-Compatible Frontend"]
    end
    
    subgraph "Storage Backends"
        LocalFS["Local Filesystem"]
        S3["AWS S3"]
        GCS["Google Cloud Storage"]
        Azure["Azure Blob Storage"]
    end
    
    subgraph "Testing Infrastructure"
        QADocker["Dockerfile.QA"]
        ModelGen["gen_qa_models.py"]
        L0Tests["L0 Test Suites<br/>lifecycle, infer, backends"]
    end
    
    BuildPy --> VersionMap
    BuildPy --> DockerBuild
    DockerBuild --> LocalDeploy
    DockerBuild --> CloudDeploy
    DockerBuild --> ContainerReg
    
    MainCC --> HTTPServer
    MainCC --> GRPCServer
    MainCC --> MetricsServer
    MainCC --> ModelRepo
    MainCC --> Scheduler
    
    Scheduler --> BackendAPI
    BackendAPI --> TensorRT
    BackendAPI --> ONNX
    BackendAPI --> PyTorch
    BackendAPI --> Python
    BackendAPI --> Custom
    
    ModelRepo --> LocalFS
    ModelRepo --> S3
    ModelRepo --> GCS
    ModelRepo --> Azure
    
    HTTPServer --> ClientLibs
    GRPCServer --> ClientLibs
    ClientLibs --> PerfAnalyzer
    ClientLibs --> ModelAnalyzer
    ClientLibs --> OpenAIFrontend
    
    QADocker --> ModelGen
    ModelGen --> L0Tests
    L0Tests --> MainCC
```

Sources: [build.py:1-100](), [README.md:49-78]()

## Build and Deployment Pipeline

### Build System

The build process is orchestrated by `build.py`, which manages dependencies and cross-platform targets [build.py:47-50]().

| Component | Purpose | Key Configuration |
|-----------|---------|-------------------|
| `build.py` | Main build orchestrator | `--backend`, `--enable-gpu`, `--target-platform` [build.py:120-138]() |
| `TRITON_VERSION` | Version tracking | `2.69.0dev` [TRITON_VERSION:1]() |
| `DEFAULT_TRITON_VERSION_MAP` | Component version mapping | ORT, OpenVINO, DCGM versions [build.py:73-82]() |

The build system supports multiple core backends such as `ensemble` [build.py:84]() and allows for dynamic integration of external backends.

Sources: [build.py:44-92](), [build.py:120-150]()

### Container Images

Triton uses multi-stage Docker builds to create optimized container images for serving and development.

```mermaid
graph LR
    subgraph "Base Images"
        BaseImage["Base Image<br/>nvcr.io/nvidia/tritonserver:26.03-py3-min"]
    end
    
    subgraph "Build Stage"
        SDKBuild["Dockerfile.sdk (sdk_build stage)<br/>Build dependencies<br/>CMake, Maven, Compilers"]
    end
    
    subgraph "Final Images"
        ServerFull["tritonserver:26.03-py3<br/>Full server + backends"]
        SDK["tritonserver:26.03-py3-sdk<br/>Client libraries + tools"]
    end
    
    BaseImage --> SDKBuild
    SDKBuild --> SDK
    BaseImage --> ServerFull
```

- **Full Server Image**: Contains Triton server with all compiled backends [README.md:98]().
- **SDK Image**: Includes C++, Python, and Java client libraries, `perf_analyzer`, and `model_analyzer` [Dockerfile.sdk:112-134]().

Sources: [Dockerfile.sdk:1-138](), [build.py:73-82]()

### Deployment Options

Triton can be deployed in multiple configurations, with specific support for cloud-native environments:

| Deployment Type | Configuration | Model Repository |
|----------------|---------------|------------------|
| Local/Docker | `docker run ... tritonserver` | Local filesystem [README.md:98]() |
| Google GKE | `deploy/gke-marketplace-app/` | `gs://` (GCS) [deploy/gke-marketplace-app/server-deployer/values.yaml:34]() |
| Amazon EKS | `deploy/aws/` | `s3://` (S3) [deploy/aws/values.yaml:32]() |
| Google Cloud | `deploy/gcp/` | `gs://` (GCS) [deploy/gcp/values.yaml:32]() |

Sources: [README.md:89-109](), [deploy/gke-marketplace-app/server-deployer/schema.yaml:89-92](), [deploy/aws/values.yaml:1-42]()

## Core Server Components

### Protocol Servers

Triton exposes network endpoints for inference and management:

| Protocol | Purpose | Implementation |
|----------|---------|---------------|
| HTTP/REST | Inference requests, model management | Based on KServe protocol [README.md:69-72]() |
| gRPC | Binary protocol, streaming inference | High-performance gRPC [README.md:69-72]() |
| Metrics | Prometheus metrics | GPU utilization, throughput, latency [README.md:76-77]() |

### Request Processing Flow

The server processes requests through a pipeline involving the scheduler and backend API:

```mermaid
graph LR
    Client["Client Request<br/>HTTP or gRPC"]
    
    InferReq["TRITONSERVER_InferenceRequest<br/>Input tensors<br/>Metadata"]
    
    Scheduler["Request Scheduler<br/>Dynamic batching<br/>Sequence batching"]
    
    BackendAPI["TRITONBACKEND API<br/>TRITONBACKEND_ModelExecute"]
    
    InferResp["TRITONSERVER_InferenceResponse<br/>Output tensors"]
    
    Client --> InferReq
    InferReq --> Scheduler
    Scheduler --> BackendAPI
    BackendAPI --> InferResp
    InferResp --> Client
```

Sources: [README.md:49-78](), [Dockerfile.sdk:112-125]()

## Backend Framework

Backends are the core execution engines for models. Triton provides a common C API (`TRITONBACKEND`) that allows different frameworks to be plugged into the server core [README.md:61-62]().

- **GPU-Accelerated**: TensorRT, PyTorch, ONNX Runtime.
- **CPU-Optimized**: OpenVINO, ONNX Runtime.
- **Extensible**: Python backend for custom logic and Business Logic Scripting (BLS) [README.md:63-68]().

Sources: [README.md:38-68](), [build.py:84]()

## Client Infrastructure

### Client Libraries and Tools

Triton provides native client libraries to simplify application integration:
- **Languages**: C++, Python, and Java [README.md:73-75]().
- **Performance Tools**: `perf_analyzer` for benchmarking and `model_analyzer` for optimizing model configurations [Dockerfile.sdk:43-44](), [Dockerfile.sdk:118]().
- **OpenAI Compatibility**: A FastAPI-based frontend for LLM workflows [README.md:70-73]().

Sources: [README.md:73-78](), [Dockerfile.sdk:112-134]()

## Model Management

### Model Repository and Control

Models must be organized in a specific directory structure within a "Model Repository" [README.md:98](). Triton supports different control modes for loading models:
- **Explicit**: Models are loaded/unloaded only via API calls [README.md:98]().
- **Poll**: The server monitors the repository for changes.
- **None**: All models in the repository are loaded at startup.

Sources: [README.md:92-110](), [deploy/gke-marketplace-app/server-deployer/schema.yaml:101-104]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/getting_started/quickstart.md](docs/getting_started/quickstart.md)
- [docs/protocol/README.md](docs/protocol/README.md)
- [docs/protocol/extension_binary_data.md](docs/protocol/extension_binary_data.md)
- [docs/protocol/extension_classification.md](docs/protocol/extension_classification.md)
- [docs/protocol/extension_generate.md](docs/protocol/extension_generate.md)
- [docs/protocol/extension_model_configuration.md](docs/protocol/extension_model_configuration.md)
- [docs/protocol/extension_schedule_policy.md](docs/protocol/extension_schedule_policy.md)
- [docs/protocol/extension_sequence.md](docs/protocol/extension_sequence.md)
- [docs/protocol/extension_shared_memory.md](docs/protocol/extension_shared_memory.md)
- [docs/protocol/extension_statistics.md](docs/protocol/extension_statistics.md)
- [docs/user_guide/architecture.md](docs/user_guide/architecture.md)
- [docs/user_guide/debugging_guide.md](docs/user_guide/debugging_guide.md)
- [docs/user_guide/faq.md](docs/user_guide/faq.md)
- [docs/user_guide/jetson.md](docs/user_guide/jetson.md)
- [docs/user_guide/model_analyzer.md](docs/user_guide/model_analyzer.md)
- [docs/user_guide/model_configuration.md](docs/user_guide/model_configuration.md)
- [docs/user_guide/model_repository.md](docs/user_guide/model_repository.md)
- [docs/user_guide/optimization.md](docs/user_guide/optimization.md)
- [docs/user_guide/perf_analyzer.md](docs/user_guide/perf_analyzer.md)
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



This page explains the high-level architecture of Triton Inference Server, including the layered design of frontends (HTTP/gRPC), the core engine, backends, and the asynchronous threading model.

## Core Components and Initialization

Triton is designed as a multi-layered system where the core engine (`TRITONSERVER_Server`) is decoupled from the communication protocols (frontends) and the execution frameworks (backends).

**Server Initialization Flow**

The initialization sequence begins in `main()` and follows a structured path to bring up the core and its endpoints.

```mermaid
graph TB
    main["main() (src/main.cc)"]
    TritonParser["TritonParser::Parse() (src/command_line_parser.cc)"]
    g_triton_params["g_triton_params (TritonServerParameters)"]
    
    TRITONSERVER_ServerNew["TRITONSERVER_ServerNew() (triton/core/tritonserver.h)"]
    server["TRITONSERVER_Server*"]
    
    StartTracing["StartTracing() (src/tracer.cc)"]
    TraceMgr["TraceManager*"]
    
    SharedMemoryManager["SharedMemoryManager::Create() (src/shared_memory_manager.cc)"]
    shm_manager["SharedMemoryManager*"]
    
    StartEndpoints["StartEndpoints() (src/main.cc)"]
    
    subgraph "Protocol Servers (Frontends)"
        StartGrpcService["StartGrpcService()"]
        g_grpc_service["g_grpc_service (src/grpc/grpc_server.cc)"]
        
        StartHttpService["StartHttpService()"]
        g_http_service["g_http_service (src/http_server.cc)"]
        
        StartMetricsService["StartMetricsService()"]
        g_metrics_service["g_metrics_service (src/http_server.cc)"]
    end
    
    main --> TritonParser
    TritonParser --> g_triton_params
    g_triton_params --> TRITONSERVER_ServerNew
    TRITONSERVER_ServerNew --> server
    
    main --> StartTracing
    StartTracing --> TraceMgr
    
    main --> SharedMemoryManager
    SharedMemoryManager --> shm_manager
    
    main --> StartEndpoints
    
    StartEndpoints --> StartGrpcService
    StartGrpcService --> g_grpc_service
    
    StartEndpoints --> StartHttpService
    StartHttpService --> g_http_service
    
    StartEndpoints --> StartMetricsService
    StartMetricsService --> g_metrics_service
```

Sources:
- [src/main.cc:439-636]()
- [src/main.cc:107-221]()
- [src/command_line_parser.cc:51-88]()

The initialization sequence:

1.  **Command-Line Parsing**: `TritonParser::Parse()` populates the `TritonServerParameters` struct within the `g_triton_params` global [src/command_line_parser.h:111-208]().
2.  **Core Server Creation**: `TRITONSERVER_ServerNew()` initializes the core engine, which handles model loading and backend management [src/main.cc:536-545]().
3.  **Tracing Setup**: `StartTracing()` creates the `TraceManager` for monitoring inference requests [src/main.cc:553-560]().
4.  **Shared Memory**: `SharedMemoryManager::Create()` prepares the subsystem for zero-copy data transfers [src/main.cc:562-568]().
5.  **Protocol Services**: `StartEndpoints()` initializes the specific server implementations:
    *   `StartGrpcService()`: Initializes the gRPC server [src/main.cc:107-126]().
    *   `StartHttpService()`: Initializes the HTTP/REST server [src/main.cc:130-152]().
    *   `StartMetricsService()`: Initializes the Prometheus metrics endpoint [src/main.cc:156-172]().

## High-Level Component Architecture

Triton's architecture is strictly layered to allow protocol and backend extensibility.

```mermaid
graph TB
    subgraph "Client Interfaces (Frontends)"
        HTTPAPIServer["HTTPAPIServer (src/http_server.cc)"]
        GRPCServer["grpc::Server (src/grpc/grpc_server.cc)"]
        HTTPMetricsServer["HTTPMetricsServer (src/http_server.cc)"]
    end
    
    subgraph "Core Server (C API Surface)"
        TRITONSERVER_Server["TRITONSERVER_Server (triton/core/tritonserver.h)"]
        TRITONSERVER_InferenceRequest["TRITONSERVER_InferenceRequest"]
        TRITONSERVER_InferenceResponse["TRITONSERVER_InferenceResponse"]
    end
    
    subgraph "Supporting Services"
        SharedMemoryManager["SharedMemoryManager (src/shared_memory_manager.cc)"]
        TraceManager["TraceManager (src/tracer.cc)"]
    end
    
    subgraph "Backend Framework"
        TRITONBACKEND_API["TRITONBACKEND API (triton/core/tritonbackend.h)"]
        BackendImpl["Backend Shared Libraries (TensorRT, Python, etc.)"]
    end
    
    HTTPAPIServer --> TRITONSERVER_Server
    GRPCServer --> TRITONSERVER_Server
    
    HTTPAPIServer --> SharedMemoryManager
    GRPCServer --> SharedMemoryManager
    
    HTTPAPIServer --> TraceManager
    GRPCServer --> TraceManager
    
    HTTPMetricsServer --> TRITONSERVER_Server
    
    TRITONSERVER_Server --> TRITONSERVER_InferenceRequest
    TRITONSERVER_InferenceRequest --> TRITONBACKEND_API
    TRITONBACKEND_API --> BackendImpl
    BackendImpl --> TRITONSERVER_InferenceResponse
    TRITONSERVER_InferenceResponse --> TRITONSERVER_Server
```

Sources:
- [src/http_server.h:80-127]()
- [src/grpc/grpc_server.h:111-158]()
- [src/shared_memory_manager.h:46-140]()

## Request Processing and Threading Model

Triton uses an asynchronous callback model to maximize throughput and minimize latency.

### HTTP Inference Flow

The HTTP server uses `libevent` and `evhtp` to handle requests. It dispatches requests to a pool of worker threads.

```mermaid
sequenceDiagram
    participant Client
    participant evhtp["evhtp (libevent)"]
    participant HTTPAPIServer["HTTPAPIServer::Handle()"]
    participant InferRequestClass["InferRequestClass (src/http_server.cc)"]
    participant Core["TRITONSERVER_Server"]
    participant Backend["Backend Library"]
    
    Client->>evhtp: POST /v2/models/{model}/infer
    evhtp->>HTTPAPIServer: Dispatch()
    HTTPAPIServer->>HTTPAPIServer: HandleInfer()
    
    HTTPAPIServer->>InferRequestClass: new InferRequestClass()
    InferRequestClass->>Core: TRITONSERVER_ServerInferAsync()
    
    Core->>Backend: Execute Inference
    Backend-->>InferRequestClass: InferResponseComplete callback
    
    InferRequestClass->>evhtp: evhtp_send_reply()
    evhtp->>Client: 200 OK + JSON/Binary Data
```

Sources:
- [src/http_server.cc:200-265]()
- [src/http_server.cc:1109-1282]()

### gRPC Inference State Machine

The gRPC server implements a complex state machine (`InferHandlerState`) to manage asynchronous completion queues.

```mermaid
stateDiagram-v2
    [*] --> START: ModelInfer RPC Received
    START --> READ: Register for Next Request
    READ --> ISSUED: TRITONSERVER_ServerInferAsync()
    ISSUED --> WRITEREADY: InferResponseComplete Callback
    WRITEREADY --> COMPLETE: Write Response to CQ
    COMPLETE --> [*]: Cleanup
```

Sources:
- [src/grpc/grpc_server.cc:147-192]()
- [src/grpc/grpc_server.cc:196-215]()

## Memory Management and Shared Memory

Triton supports zero-copy inference using shared memory. The `SharedMemoryManager` tracks registered regions.

| Memory Type | Implementation Entity | File Path |
| :--- | :--- | :--- |
| **System Shared Memory** | `shm_open`, `mmap` | [src/shared_memory_manager.cc:136-244]() |
| **CUDA Shared Memory** | `cudaIpcOpenMemHandle` | [src/shared_memory_manager.cc:248-316]() |
| **Pinned Memory Pool** | `pinned_memory_pool_byte_size_` | [src/command_line_parser.h:152]() |

Sources:
- [src/shared_memory_manager.h:46-140]()
- [src/command_line_parser.h:151-155]()

## Model Lifecycle and Repository Control

Triton manages model loading/unloading based on the `TRITONSERVER_ModelControlMode` [src/command_line_parser.h:131]().

1.  **NONE**: Loads all models in the repository at startup [docs/user_guide/model_configuration.md:89-94]().
2.  **POLL**: Periodically scans the repository for changes based on `repository_poll_secs_` [src/command_line_parser.h:134]().
3.  **EXPLICIT**: Models are only loaded/unloaded via explicit API calls (e.g., `/v2/repository/models/{model}/load`).

Sources:
- [src/command_line_parser.h:127-142]()
- [docs/user_guide/model_configuration.md:33-75]()

## Error Handling and Response Allocation

Triton uses a callback-based response allocation strategy. When a backend is ready to produce an output, it calls a provided `TRITONSERVER_ResponseAllocatorAllocFn`.

*   **HTTP Allocator**: Allocates memory within `evbuffer` objects for direct network transmission [src/http_server.cc:385-435]().
*   **gRPC Allocator**: Allocates memory within the protobuf response object or shared memory regions [src/grpc/grpc_server.cc:217-367]().

Sources:
- [src/http_server.h:218-361]()
- [src/http_server.cc:385-435]()
- [src/grpc/grpc_server.cc:217-367]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.sdk](Dockerfile.sdk)
- [README.md](README.md)
- [TRITON_VERSION](TRITON_VERSION)
- [build.py](build.py)
- [deploy/aws/values.yaml](deploy/aws/values.yaml)
- [deploy/gcp/values.yaml](deploy/gcp/values.yaml)
- [deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml](deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml)
- [deploy/gke-marketplace-app/server-deployer/build_and_push.sh](deploy/gke-marketplace-app/server-deployer/build_and_push.sh)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml)
- [deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml](deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml)
- [deploy/gke-marketplace-app/server-deployer/schema.yaml](deploy/gke-marketplace-app/server-deployer/schema.yaml)
- [docs/introduction/compatibility.md](docs/introduction/compatibility.md)
- [docs/user_guide/metrics.md](docs/user_guide/metrics.md)
- [docs/user_guide/response_cache.md](docs/user_guide/response_cache.md)
- [qa/L0_cuda_shared_memory/cuda_shared_memory_test.py](qa/L0_cuda_shared_memory/cuda_shared_memory_test.py)
- [qa/L0_cuda_shared_memory/test.sh](qa/L0_cuda_shared_memory/test.sh)
- [qa/L0_metrics/cpu_metrics_test.py](qa/L0_metrics/cpu_metrics_test.py)
- [qa/L0_metrics/ensemble_decoupled/async_execute_decouple/1/model.py](qa/L0_metrics/ensemble_decoupled/async_execute_decouple/1/model.py)
- [qa/L0_metrics/ensemble_decoupled/async_execute_decouple/config.pbtxt](qa/L0_metrics/ensemble_decoupled/async_execute_decouple/config.pbtxt)
- [qa/L0_metrics/ensemble_decoupled/ensemble/config.pbtxt](qa/L0_metrics/ensemble_decoupled/ensemble/config.pbtxt)
- [qa/L0_metrics/ensemble_delay/config.pbtxt](qa/L0_metrics/ensemble_delay/config.pbtxt)
- [qa/L0_metrics/histogram_metrics_test.py](qa/L0_metrics/histogram_metrics_test.py)
- [qa/L0_metrics/identity_delay/config.pbtxt](qa/L0_metrics/identity_delay/config.pbtxt)
- [qa/L0_metrics/metrics_config_test.py](qa/L0_metrics/metrics_config_test.py)
- [qa/L0_metrics/metrics_queue_size_test.py](qa/L0_metrics/metrics_queue_size_test.py)
- [qa/L0_metrics/pinned_memory_metrics_test.py](qa/L0_metrics/pinned_memory_metrics_test.py)
- [qa/L0_metrics/test.sh](qa/L0_metrics/test.sh)
- [qa/L0_response_cache/generate_random_data.py](qa/L0_response_cache/generate_random_data.py)
- [qa/L0_response_cache/models/decoupled_cache/config.pbtxt](qa/L0_response_cache/models/decoupled_cache/config.pbtxt)
- [qa/L0_response_cache/models/identity_cache/config.pbtxt](qa/L0_response_cache/models/identity_cache/config.pbtxt)
- [qa/L0_response_cache/test.sh](qa/L0_response_cache/test.sh)
- [qa/L0_shared_memory/shared_memory_test.py](qa/L0_shared_memory/shared_memory_test.py)
- [qa/L0_shared_memory/test.sh](qa/L0_shared_memory/test.sh)
- [qa/L0_storage_S3/test.sh](qa/L0_storage_S3/test.sh)
- [qa/L0_storage_S3_local/mock_s3_service.py](qa/L0_storage_S3_local/mock_s3_service.py)
- [qa/L0_storage_S3_local/test.sh](qa/L0_storage_S3_local/test.sh)
- [qa/L0_storage_azure/test.sh](qa/L0_storage_azure/test.sh)
- [qa/L0_storage_swiftstack/test.sh](qa/L0_storage_swiftstack/test.sh)
- [src/shared_memory_manager.cc](src/shared_memory_manager.cc)
- [src/shared_memory_manager.h](src/shared_memory_manager.h)

</details>



This page summarizes the major capabilities of Triton Inference Server available to operators and application developers. It covers backends, network protocols, batching modes, shared memory, response caching, storage integrations, and observability. Implementation details live in the referenced sub-pages; for the server's startup and lifecycle, see [Server Lifecycle and Main Entry Point](3.1). For model configuration options that activate most of these features, see [Model Configuration](4.2).

---

## Supported Backends

Triton loads model execution engines as dynamically-linked shared libraries called *backends*. Each backend is a separate repository and is conditionally compiled into the server image.

The table below lists major backends that `build.py` can incorporate, keyed to the CMake flag and the function that generates backend-specific CMake arguments.

| Backend | CMake enable flag | Build function in `build.py` | Notes |
|---|---|---|---|
| **TensorRT** | `TRITON_ENABLE_TENSORRT` | `tensorrt_cmake_args()` | Core backend, compiled into the server image [build.py:610-630]() |
| **TensorRT-LLM** | *(separate image)* | `tensorrtllm_cmake_args()` | LLM inference batcher [build.py:632-646]() |
| **ONNX Runtime** | `TRITON_ENABLE_ONNXRUNTIME` | `onnxruntime_cmake_args()` | Supports TensorRT and OpenVINO execution providers [build.py:664-748]() |
| **PyTorch (LibTorch)** | `TRITON_ENABLE_PYTORCH` | `pytorch_cmake_args()` | Supports TorchScript; optional TorchTRT extension [build.py:648-662]() |
| **OpenVINO** | `TRITON_ENABLE_OPENVINO` | `openvino_cmake_args()` | CPU inference acceleration [build.py:750-761]() |
| **Python** | `TRITON_ENABLE_PYTHON` | `python_cmake_args()` | Custom model logic via `TritonPythonModel` [build.py:763-784]() |
| **DALI** | `TRITON_ENABLE_DALI` | `dali_cmake_args()` | GPU data pre-processing pipelines [build.py:786-797]() |
| **FIL** | `TRITON_ENABLE_FIL` | `fil_cmake_args()` | Forest inference (XGBoost, cuML) [build.py:799-810]() |
| **Ensemble** | `TRITON_ENABLE_ENSEMBLE` | *(core)* | Model pipeline composition; always in `CORE_BACKENDS` [build.py:84-85]() |

**Backend discovery diagram** — how `build.py` maps a backend name to its CMake configuration:

```mermaid
flowchart TD
    B["build.py\nbackend_cmake_args()"] --> BE_ort["onnxruntime_cmake_args()"]
    B --> BE_pt["pytorch_cmake_args()"]
    B --> BE_py["python_cmake_args()"]
    B --> BE_trt["tensorrt_cmake_args()"]
    B --> BE_trtllm["tensorrtllm_cmake_args()"]
    B --> BE_ov["openvino_cmake_args()"]
    B --> BE_dali["dali_cmake_args()"]
    B --> BE_fil["fil_cmake_args()"]
    BE_ort --> FLAG_ort["TRITON_ENABLE_ONNXRUNTIME_TENSORRT\nTRITON_ENABLE_ONNXRUNTIME_OPENVINO"]
    BE_pt --> FLAG_pt["TRITON_PYTORCH_ENABLE_TORCHTRT"]
    BE_trt --> FLAG_trt["TRITON_ENABLE_TENSORRT (core flag)"]
```

Sources: [build.py:84-85](), [build.py:610-810](), [README.md:38-48]()

---

## Network Protocols and Frontends

Triton exposes inference through multiple network protocol implementations. Each is compiled via CMake flags set in `core_cmake_args()` in `build.py`.

| Protocol / Frontend | CMake flag | Standard |
|---|---|---|
| **HTTP/REST** | `TRITON_ENABLE_HTTP` | KServe Predict v2 [build.py:482]() |
| **gRPC** | `TRITON_ENABLE_GRPC` | KServe Predict v2 [build.py:483]() |
| **Amazon SageMaker** | `TRITON_ENABLE_SAGEMAKER` | SageMaker multi-model endpoint [build.py:488]() |
| **Vertex AI** | `TRITON_ENABLE_VERTEX_AI` | Google Vertex AI [build.py:489]() |
| **OpenAI-compatible** | *(separate process)* | OpenAI API v1 [README.md:173-176]() |

**Frontend architecture diagram:**

```mermaid
flowchart LR
    Client["Client"]

    subgraph "Triton_Process"
        HTTP["HTTPAPIServer\n(libevent/evhtp)"]
        GRPC["GRPCServer\n(gRPC_completion_queue)"]
        SM["SagemakerAPIServer"]
        VAI["VertexAIServer"]
        CORE["TRITONSERVER_Server\n(core_engine)"]
        HTTP --> CORE
        GRPC --> CORE
        SM --> CORE
        VAI --> CORE
    end

    subgraph "OpenAI_Frontend_Process"
        OAI["FastApiFrontend\n(uvicorn)"]
        ENGINE["TritonLLMEngine"]
        OAI --> ENGINE
        ENGINE --> |"tritonserver_Python_bindings"| CORE
    end

    Client --> |"HTTP/gRPC_KServe"| HTTP
    Client --> |"gRPC_KServe"| GRPC
    Client --> |"/invocations_/ping"| SM
    Client --> |"/v1/chat/completions_etc"| OAI
```

Sources: [build.py:482-489](), [README.md:69-75]()

---

## Batching Strategies

Triton implements specialized schedulers selectable per model via `config.pbtxt`.

| Strategy | Config field | Use case |
|---|---|---|
| **Default (none)** | *(no scheduler block)* | Single-request, stateless models |
| **Dynamic batching** | `dynamic_batching {}` | Stateless models; combines requests from multiple clients [README.md:57]() |
| **Sequence batching** | `sequence_batching {}` | Stateful models requiring correlation IDs and start/end flags [README.md:58-60]() |
| **Ensemble** | `ensemble_scheduling {}` | Pipelines composed of multiple model steps [README.md:65-68]() |

```mermaid
flowchart TD
    REQ["Inference_Requests"] --> SCHED{{"Model_Scheduler\n(per-model_instance)"}}
    SCHED --> |"dynamic_batching"| DYN["DynamicBatchScheduler\nBatches_requests_by_size/delay"]
    SCHED --> |"sequence_batching"| SEQ["SequenceBatchScheduler\nRoutes_by_correlation_id"]
    SCHED --> |"ensemble_scheduling"| ENS["EnsembleScheduler\nOrchestrates_model_DAG"]
    SCHED --> |"none"| PASS["DirectScheduler\n1_request_per_slot"]
    DYN --> BE["Backend_Execute()"]
    SEQ --> BE
    ENS --> BE
    PASS --> BE
```

Sources: [README.md:55-68]()

---

## Shared Memory

Triton supports zero-copy data transfer between client and server using two mechanisms, managed by the `SharedMemoryManager` class [src/shared_memory_manager.cc:27]().

| Type | Mechanism | Registration API |
|---|---|---|
| **System (CPU)** | POSIX shared memory (`shm_open`) | `RegisterSystemSharedMemory` [src/shared_memory_manager.cc:136]() |
| **CUDA** | CUDA IPC handles | `RegisterCudaSharedMemory` [src/shared_memory_manager.cc:47]() |

Clients use `tritonclient.utils.shared_memory` to create regions and register them with the server [qa/L0_shared_memory/shared_memory_test.py:44-128]().

Sources: [src/shared_memory_manager.cc:131-205](), [qa/L0_shared_memory/shared_memory_test.py:98-128]()

---

## Cloud Storage Integration

Model repositories can be located on cloud object stores. The filesystem abstraction is enabled via `--filesystem` flags in `build.py` [build.py:491-497]().

| Storage | CMake flag | URI scheme |
|---|---|---|
| **Google Cloud Storage** | `TRITON_ENABLE_GCS` | `gs://` [deploy/gke-marketplace-app/server-deployer/schema.yaml:92]() |
| **Amazon S3** | `TRITON_ENABLE_S3` | `s3://` [qa/L0_storage_S3/test.sh:56]() |
| **Azure Blob Storage** | `TRITON_ENABLE_AZURE_STORAGE` | `as://` |
| **Local filesystem** | *(always on)* | filesystem path |

Triton uses the `BUCKET_URL` to locate the repository root [qa/L0_storage_S3/test.sh:56-110](). Credentials can be provided via environment variables like `AWS_ACCESS_KEY_ID` or platform-specific configuration files [qa/L0_storage_S3/test.sh:51-53]().

Sources: [build.py:491-497](), [qa/L0_storage_S3/test.sh:51-110](), [deploy/gke-marketplace-app/server-deployer/schema.yaml:89-92]()

---

## Observability

Triton exposes metrics and tracing through compile-time configurable subsystems in `build.py` [build.py:461-471]().

| Capability | CMake flag | Description |
|---|---|---|
| **Prometheus metrics** | `TRITON_ENABLE_METRICS` | HTTP `/metrics` endpoint [build.py:463]() |
| **GPU metrics** | `TRITON_ENABLE_METRICS_GPU` | GPU utilization via DCGM [build.py:464]() |
| **CPU metrics** | `TRITON_ENABLE_METRICS_CPU` | CPU utilization [build.py:465]() |
| **Tracing** | `TRITON_ENABLE_TRACING` | OpenTelemetry-compatible span export [build.py:470]() |

GPU metrics require DCGM, which is installed in the SDK image using `DCGM_VERSION` [Dockerfile.sdk:44](), [Dockerfile.sdk:207-216](). In GKE deployments, users can toggle `allowGPUMetrics` to handle environments like A100 MIG where memory metrics may be restricted [deploy/gke-marketplace-app/server-deployer/schema.yaml:105-108]().

**Observability build flags:**

```mermaid
flowchart LR
    BUILD["core_cmake_args()\nbuild.py"] --> MET["TRITON_ENABLE_METRICS"]
    BUILD --> GPUMET["TRITON_ENABLE_METRICS_GPU\n(requires DCGM)"]
    BUILD --> CPUMET["TRITON_ENABLE_METRICS_CPU"]
    BUILD --> TRACE["TRITON_ENABLE_TRACING"]
    MET --> PROM["HTTP /metrics\n(Prometheus format)"]
    GPUMET --> DCGM["DCGM library"]
    TRACE --> OTEL["OpenTelemetry exporter"]
```

Sources: [build.py:461-471](), [Dockerfile.sdk:207-216](), [deploy/gke-marketplace-app/server-deployer/schema.yaml:85-108]()

---

## Cloud Deployment

Triton provides Helm and Kubernetes configurations for cloud platforms, supporting features like Horizontal Pod Autoscaling (HPA).

| Platform | Location | Autoscaling Metric |
|---|---|---|
| **GKE (Marketplace)** | `deploy/gke-marketplace-app/` | GPU utilization (Duty Cycle) [deploy/gke-marketplace-app/server-deployer/schema.yaml:86]() |
| **GCP** | `deploy/gcp/` | Configurable in `values.yaml` |
| **AWS** | `deploy/aws/` | Configurable in `values.yaml` |

The GKE deployer uses `HPATargetAverageValue` (default 85) to trigger pod scaling when GPU utilization targets are reached [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml:33](), [deploy/gke-marketplace-app/server-deployer/schema.yaml:85-88]().

Sources: [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml:27-34](), [deploy/gke-marketplace-app/server-deployer/schema.yaml:73-88]()

---

# Page: Building and Deployment

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile.sdk](Dockerfile.sdk)
- [README.md](README.md)
- [TRITON_VERSION](TRITON_VERSION)
- [build.py](build.py)
- [compose.py](compose.py)
- [deploy/alibaba-cloud/README.md](deploy/alibaba-cloud/README.md)
- [deploy/aws/values.yaml](deploy/aws/values.yaml)
- [deploy/gcp/values.yaml](deploy/gcp/values.yaml)
- [deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml](deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml)
- [deploy/gke-marketplace-app/server-deployer/build_and_push.sh](deploy/gke-marketplace-app/server-deployer/build_and_push.sh)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml)
- [deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml](deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml)
- [deploy/gke-marketplace-app/server-deployer/schema.yaml](deploy/gke-marketplace-app/server-deployer/schema.yaml)
- [qa/L0_infer/install_and_test.sh](qa/L0_infer/install_and_test.sh)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/grpc/CMakeLists.txt](src/grpc/CMakeLists.txt)
- [src/python/CMakeLists.txt](src/python/CMakeLists.txt)
- [src/python/tritonfrontend/CMakeLists.txt](src/python/tritonfrontend/CMakeLists.txt)

</details>



This page is a landing page for build and deployment topics. It summarizes the overall toolchain, the Docker images produced, and the cloud deployment configurations available in this repository. For detailed coverage of each area, see the sub-pages:

- **[Build System](#2.1)** — full `build.py` flag reference, CMake options, and platform targets.
- **[Docker Containers](#2.2)** — per-image contents, multi-stage structure, and the SDK image.
- **[Cloud Deployment](#2.3)** — Helm charts for GKE, GCP, AWS, and Alibaba Cloud.

---

## Toolchain Overview

Triton Inference Server is built via a two-layer system:

1.  **`build.py`** — the top-level Python orchestration script. It generates shell scripts, clones sub-repositories, invokes Docker (optionally), and drives CMake for each component.
2.  **CMake** — the underlying build system. The root `CMakeLists.txt` wires together third-party dependencies (fetched via `FetchContent`) and a nested `ExternalProject` for the server executable itself.

The version of a release is stored in [TRITON_VERSION]() and cross-referenced to container versions through the `DEFAULT_TRITON_VERSION_MAP` dictionary in [build.py:73-82]().

**Component version map (as of current `main` branch)**

| Key | Value |
|---|---|
| `release_version` | `2.69.0dev` |
| `triton_container_version` | `26.05dev` |
| `upstream_container_version` | `26.03` |
| `ort_version` | `1.24.4` |
| `ort_openvino_version` | `2026.0.0` |
| `standalone_openvino_version` | `2026.0.0` |
| `dcgm_version` | `4.5.3-1` |

Sources: [build.py:73-82](), [TRITON_VERSION:1-1]()

---

## Build Entry Points

**Overall build flow** (Docker path)

```mermaid
flowchart TD
    A["build.py"] -->|"generates"| B["BuildScript (bash/ps1)"]
    B -->|"git clone each sub-repo"| C["backend repos\nrepoagent repos\ncache repos"]
    B -->|"runs cmake"| D["CMakeLists.txt (root)"]
    D -->|"FetchContent"| E["repo-common\nrepo-core\nrepo-backend"]
    D -->|"ExternalProject_Add"| F["src/CMakeLists.txt\n(tritonserverexe project)"]
    F -->|"builds"| G["tritonserver executable\nlibtritonserver.so\nendpoint libraries"]
    B -->|"docker build"| H["Docker images"]
```

Sources: [build.py:150-202](), [src/CMakeLists.txt:29-55](), [src/CMakeLists.txt:96-108]()

---

The `build.py` script can operate in two modes:

| Mode | Description |
|---|---|
| Docker build (default) | Generates a `Dockerfile.buildbase` and runs the full build inside a container. |
| Non-Docker build | Runs CMake/make directly on the host using the `--no-container-build` flag. |

The `compose.py` script is an alternative entry point for creating a custom server image from an existing pre-built NGC container without rebuilding from source. It assembles a `Dockerfile` that copies only the requested backends, repoagents, and caches from a "full" image into a "minimal" base image [compose.py:60-110]().

Sources: [build.py:47-50](), [compose.py:60-110](), [compose.py:112-127]()

---

## CMake Feature Flags

The `src/CMakeLists.txt` controls optional features via CMake variables. `build.py` translates its command-line flags into the corresponding `-D` arguments for the build process.

**Feature flag summary**

| CMake Variable | Description |
|---|---|
| `TRITON_ENABLE_HTTP` | Enables HTTP/REST endpoint [src/CMakeLists.txt:222-227]() |
| `TRITON_ENABLE_GRPC` | Enables gRPC endpoint [src/CMakeLists.txt:57-60]() |
| `TRITON_ENABLE_SAGEMAKER` | Enables SageMaker endpoint [src/CMakeLists.txt:229-234]() |
| `TRITON_ENABLE_VERTEX_AI` | Enables Vertex AI endpoint [src/CMakeLists.txt:236-241]() |
| `TRITON_ENABLE_GPU` | Enables CUDA support [src/CMakeLists.txt:198-210]() |
| `TRITON_ENABLE_METRICS` | Enables Prometheus metrics [src/CMakeLists.txt:73-77]() |
| `TRITON_ENABLE_TRACING` | Enables OpenTelemetry tracing [src/CMakeLists.txt:81-87]() |
| `TRITON_ENABLE_ASAN` | Enables Address Sanitizer [src/CMakeLists.txt:187-196]() |

Sources: [src/CMakeLists.txt:57-241]()

---

## Build Targets and Output

**Diagram: CMake targets and their resulting artifacts**

```mermaid
flowchart LR
    subgraph "src/CMakeLists.txt"
        main["main (executable)\n→ tritonserver"]
        common["triton-common-logging\n(repo-common)"]
        core["triton-core-serverapi\n(repo-core)"]
        shm["shared_memory_manager.cc"]
    end
    main --> common
    main --> core
    main --> shm
```

Sources: [src/CMakeLists.txt:96-108](), [src/CMakeLists.txt:177-185]()

The `tritonserver` binary is generated from `main.cc` [src/CMakeLists.txt:101-101](). On Linux, it is configured with an `INSTALL_RPATH` set to `../lib` relative to the binary location to ensure it finds required shared libraries [src/CMakeLists.txt:167-175]().

---

## Docker Images

The build system produces several Docker images. At a high level:

```mermaid
flowchart TD
    upstream["nvcr.io/nvidia/tritonserver:XX.XX-py3-min\n(Base Image)"]
    sdk_build["sdk_build (Stage)\nCompiles clients"]
    sdk["nvcr.io/nvidia/tritonserver:XX.XX-py3-sdk\n(Final SDK Image)"]
    full["nvcr.io/nvidia/tritonserver:XX.XX-py3\n(Full Server)"]
    compose["Custom Image\n(via compose.py)"]

    upstream --> sdk_build
    sdk_build --> sdk
    full --> compose
```

Sources: [Dockerfile.sdk:32-53](), [Dockerfile.sdk:138-178](), [compose.py:69-91]()

The **SDK image** (`Dockerfile.sdk`) is a multi-stage build:
1.  **Stage `sdk_build`**: Installs build tools and compiles C++, Python, and Java client libraries [Dockerfile.sdk:53-125]().
2.  **Final Stage**: Copies the compiled artifacts and installs runtime dependencies like `grpcio` [Dockerfile.sdk:138-181]().

Sources: [Dockerfile.sdk:53-181]()

---

## Platform Targets

`build.py` evaluates the target platform and architecture, which affects how Dockerfiles are generated and which dependencies are included.

| `target_platform()` value | Description |
|---|---|
| `linux` | Debian/Ubuntu-based Linux distributions [build.py:127-128]() |
| `rhel` | Red Hat Enterprise Linux / CentOS [build.py:130-131]() |
| `windows` | Windows 10 (PowerShell based build) [build.py:132-133]() |

Sources: [build.py:118-133](), [build.py:135-141]()

---

## Cloud Deployment

The `deploy/` directory contains Helm charts and configuration files for running Triton on Kubernetes clusters across several cloud platforms.

**Deployment targets at a glance**

| Directory | Platform | Model storage |
|---|---|---|
| `deploy/gcp/` | Google Kubernetes Engine (manual Helm) | GCS bucket (`gs://...`) |
| `deploy/aws/` | Amazon EKS (manual Helm) | S3 bucket (`s3://...`) |
| `deploy/gke-marketplace-app/` | GKE Marketplace (deployer image) | GCS bucket (`gs://...`) |

**GKE Marketplace autoscaling** uses Horizontal Pod Autoscaler (HPA) based on GPU utilization (Duty Cycle):

```yaml
minReplicaCount: 1
maxReplicaCount: 3
HPATargetAverageValue: 85   # GPU utilization % target
tritonProtocol: HTTP        # Request protocol
```

Sources: [deploy/gcp/values.yaml:32-32](), [deploy/aws/values.yaml:32-32](), [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml:28-34]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile.sdk](Dockerfile.sdk)
- [README.md](README.md)
- [TRITON_VERSION](TRITON_VERSION)
- [build.py](build.py)
- [compose.py](compose.py)
- [deploy/alibaba-cloud/README.md](deploy/alibaba-cloud/README.md)
- [deploy/aws/values.yaml](deploy/aws/values.yaml)
- [deploy/gcp/values.yaml](deploy/gcp/values.yaml)
- [deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml](deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml)
- [deploy/gke-marketplace-app/server-deployer/build_and_push.sh](deploy/gke-marketplace-app/server-deployer/build_and_push.sh)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml)
- [deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml](deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml)
- [deploy/gke-marketplace-app/server-deployer/schema.yaml](deploy/gke-marketplace-app/server-deployer/schema.yaml)
- [docs/customization_guide/build.md](docs/customization_guide/build.md)
- [docs/customization_guide/test.md](docs/customization_guide/test.md)
- [docs/user_guide/custom_operations.md](docs/user_guide/custom_operations.md)
- [qa/L0_infer/install_and_test.sh](qa/L0_infer/install_and_test.sh)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/grpc/CMakeLists.txt](src/grpc/CMakeLists.txt)
- [src/python/CMakeLists.txt](src/python/CMakeLists.txt)
- [src/python/tritonfrontend/CMakeLists.txt](src/python/tritonfrontend/CMakeLists.txt)

</details>



## Overview

The Triton Inference Server build system is orchestrated by `build.py`, which automates the entire build process including backend selection, CMake configuration, dependency management, and artifact generation [build.py:43-55](). The system supports Docker-based builds (recommended), direct host builds, cross-compilation, and both GPU and CPU configurations [build.py:47-49]().

## Build Orchestrator: build.py

The [build.py]() script is the main entry point for building Triton. It manages versioning, detects the host environment, and generates platform-specific build scripts [build.py:150-151]().

### build.py Architecture

The following diagram illustrates the data flow and functional decomposition of the `build.py` orchestration script.

```mermaid
graph TB
    subgraph "build.py Entry"
        main["main()"] --> parse["argparse.ArgumentParser"]
        parse --> FLAGS["Global FLAGS Object"]
    end
    
    subgraph "Version Management"
        FLAGS --> container_versions["container_versions()"]
        DEFAULT_TRITON_VERSION_MAP["DEFAULT_TRITON_VERSION_MAP"] --> container_versions
        TRITON_VERSION_FILE["TRITON_VERSION File"] --> FLAGS
    end
    
    subgraph "Build Script Generation"
        FLAGS --> BuildScript["class BuildScript"]
        BuildScript --> script_methods["Methods: cmd(), cmake(), gitclone(), mkdir()"]
    end
    
    subgraph "CMake Configuration"
        FLAGS --> core_cmake_args["core_cmake_args()"]
        FLAGS --> backend_cmake_args["backend_cmake_args()"]
        core_cmake_args --> cmake_core_arg["cmake_core_arg()"]
        backend_cmake_args --> cmake_backend_arg["cmake_backend_arg()"]
    end
    
    subgraph "Platform Detection"
        FLAGS --> target_platform["target_platform()"]
        FLAGS --> target_machine["target_machine()"]
    end
```

Sources: [build.py:73-83](), [build.py:118-140](), [build.py:150-151](), [build.py:447](), [build.py:558]()

### BuildScript Class
The `BuildScript` class [build.py:150-181]() is a utility for writing the actual shell or PowerShell commands to a temporary file that is then executed. It abstracts platform differences between Bash (Linux/RHEL) and PowerShell (Windows) [build.py:204-226]().

- **`cmd(clist)`**: Writes a command to the script, handling exit codes [build.py:231-252]().
- **`cmake(args)`**: Formats a `cmake` command with specified arguments [build.py:291-300]().
- **`gitclone(repo, tag, subdir, org)`**: Generates logic to clone sub-repositories [build.py:311-331]().

Sources: [build.py:150-331]()

## Version Management

Triton uses a centralized versioning map to ensure compatibility between the server core and its numerous dependencies.

### DEFAULT_TRITON_VERSION_MAP
The `DEFAULT_TRITON_VERSION_MAP` [build.py:73-82]() defines the source of truth for component versions:

| Component | Key | Current Value |
|-----------|-----|---------------|
| Triton Version | `release_version` | `2.69.0dev` |
| Container Version | `triton_container_version` | `26.05dev` |
| Upstream Base | `upstream_container_version` | `26.03` |
| ONNX Runtime | `ort_version` | `1.24.4` |
| OpenVINO | `ort_openvino_version` | `2026.0.0` |

The `container_versions()` function [build.py:142-147]() resolves these versions, allowing command-line overrides via `FLAGS`.

Sources: [build.py:73-82](), [build.py:142-147](), [TRITON_VERSION:1]()

## Backend Selection and Building

Triton utilizes a modular backend architecture where each backend (e.g., PyTorch, ONNX Runtime, TensorRT) is built as a separate shared library.

### Backend Build Flow
The build system identifies requested backends via the `--backend` flag. Core backends like `ensemble` are included by default [build.py:84]().

```mermaid
graph LR
    subgraph "Backend Configuration Space"
        B_ARGS["backend_cmake_args()"]
        B_REPO["backend_repo()"]
    end

    subgraph "Code Entity Space"
        PY_ARGS["python_cmake_args()"]
        ORT_ARGS["onnxruntime_cmake_args()"]
        TRT_ARGS["tensorrt_cmake_args()"]
        PT_ARGS["pytorch_cmake_args()"]
    end

    B_ARGS --> PY_ARGS
    B_ARGS --> ORT_ARGS
    B_ARGS --> TRT_ARGS
    B_ARGS --> PT_ARGS
```

### Specialized Configuration Functions
Each major backend has a dedicated function to generate its specific CMake flags:
- **`onnxruntime_cmake_args()`**: Configures versions and accelerators like OpenVINO or TensorRT for ORT [build.py:670-748]().
- **`pytorch_cmake_args()`**: Handles TorchTRT and specific PyTorch Docker images [build.py:644-667]().
- **`python_cmake_args()`**: Manages `pybind11` and Python versioning [build.py:632-641]().
- **`tensorrt_cmake_args()`**: Configures NVTX and Windows-specific include paths [build.py:786-797]().

Sources: [build.py:84](), [build.py:558-845]()

## CMake Build System

The core server is built using CMake, defined in `src/CMakeLists.txt`.

### Core Dependencies
Triton uses `FetchContent` to pull in required internal repositories [src/CMakeLists.txt:39-55]():
- `repo-common`: [github.com/triton-inference-server/common.git]()
- `repo-core`: [github.com/triton-inference-server/core.git]()
- `repo-backend`: [github.com/triton-inference-server/backend.git]()

### Key Executable: tritonserver
The main executable is defined as `main` (renamed to `tritonserver` on Linux) [src/CMakeLists.txt:96-117](). It links against:
- `triton-core-serverapi` [src/CMakeLists.txt:183]()
- `triton-common-logging` [src/CMakeLists.txt:182]()
- `CUDA::cudart` (if `TRITON_ENABLE_GPU` is ON) [src/CMakeLists.txt:208]()

Sources: [src/CMakeLists.txt:39-208]()

## Platform and Architecture Configuration

The build system detects or targets specific platforms using `target_platform()` and `target_machine()`.

### Target Detection
- **`target_platform()`**: Identifies `linux`, `rhel`, or `windows` [build.py:118-132](). On Linux, it inspects `distro.like()` to distinguish between Debian-based and RHEL-based systems [build.py:127-130]().
- **`target_machine()`**: Identifies the CPU architecture (e.g., `x86_64`, `aarch64`) [build.py:135-139]().

### Docker-based vs. Non-Docker Builds
- **Docker Builds**: `build.py` generates a `Dockerfile.buildbase` [build.py:1035]() and uses `docker build` to create a consistent environment.
- **Non-Docker Builds**: Enabled via `--no-container-build`. The script generates a local build script (e.g., `triton_build.sh`) and executes it directly on the host [build.py:1238-1245]().

Sources: [build.py:118-139](), [build.py:1035](), [build.py:1238-1245]()

## SDK and Client Building

The SDK build is defined in `Dockerfile.sdk`. It is a multi-stage build that produces the client libraries and tools [Dockerfile.sdk:28-30]().

### SDK Components
1. **`sdk_build` stage**: Clones the `client` repository and builds C++, Python, and Java clients [Dockerfile.sdk:53-124]().
2. **Java Bindings**: Specifically handles `javacpp` presets for `linux/amd64` [Dockerfile.sdk:127-133]().
3. **Final Image**: Copies the built artifacts into a clean base image and installs `perf_analyzer` [Dockerfile.sdk:138-232]().

Sources: [Dockerfile.sdk:28-232]()

## Summary of Command-Line Flags

The `build.py` script supports extensive configuration via flags:

| Flag | Description | Code Reference |
|------|-------------|----------------|
| `--backend` | Specify backends to include (e.g., `tensorrt`, `pytorch`) | [build.py:84-85]() |
| `--enable-gpu` | Enable CUDA/GPU support | [build.py:461]() |
| `--target-platform` | Target OS (`linux`, `rhel`, `windows`) | [build.py:120]() |
| `--target-machine` | Target Architecture (`x86_64`, `aarch64`) | [build.py:137]() |
| `--build-parallel` | Number of parallel jobs for `make`/`cmake` | [build.py:305]() |
| `--filesystem` | Enable storage backends (`gcs`, `s3`, `azure`) | [build.py:481-488]() |

Sources: [build.py:84-488]()

---

# Page: Docker Containers

# Docker Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.QA](Dockerfile.QA)
- [Dockerfile.sdk](Dockerfile.sdk)
- [README.md](README.md)
- [TRITON_VERSION](TRITON_VERSION)
- [build.py](build.py)
- [deploy/aws/values.yaml](deploy/aws/values.yaml)
- [deploy/gcp/values.yaml](deploy/gcp/values.yaml)
- [deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml](deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml)
- [deploy/gke-marketplace-app/server-deployer/build_and_push.sh](deploy/gke-marketplace-app/server-deployer/build_and_push.sh)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml)
- [deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml](deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml)
- [deploy/gke-marketplace-app/server-deployer/schema.yaml](deploy/gke-marketplace-app/server-deployer/schema.yaml)
- [docker/entrypoint.d/10-banner.txt](docker/entrypoint.d/10-banner.txt)
- [docker/entrypoint.d/15-container-copyright.txt](docker/entrypoint.d/15-container-copyright.txt)
- [docker/entrypoint.d/50-gpu-driver-check2.sh](docker/entrypoint.d/50-gpu-driver-check2.sh)
- [docker/entrypoint.d/56-network-driver-version-check.sh](docker/entrypoint.d/56-network-driver-version-check.sh)
- [docker/entrypoint.d/70-shm-check.sh](docker/entrypoint.d/70-shm-check.sh)
- [docker/entrypoint.d/99-check-run-aip-mode.sh](docker/entrypoint.d/99-check-run-aip-mode.sh)
- [qa/L0_input_validation/input_validation_test.py](qa/L0_input_validation/input_validation_test.py)
- [qa/L0_input_validation/test.sh](qa/L0_input_validation/test.sh)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_non_linear_format_io/config.pbtxt](qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_non_linear_format_io/config.pbtxt)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_non_linear_format_io/expected](qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_non_linear_format_io/expected)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_outut_non_linear_format_io/config.pbtxt](qa/L0_model_config/autofill_noplatform/tensorrt/bad_outut_non_linear_format_io/config.pbtxt)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_outut_non_linear_format_io/expected](qa/L0_model_config/autofill_noplatform/tensorrt/bad_outut_non_linear_format_io/expected)
- [qa/L0_model_config/autofill_noplatform_success/tensorrt/no_config_non_linear_format_io/expected](qa/L0_model_config/autofill_noplatform_success/tensorrt/no_config_non_linear_format_io/expected)
- [qa/L0_trt_reformat_free/test.sh](qa/L0_trt_reformat_free/test.sh)
- [qa/L0_trt_reformat_free/trt_reformat_free_test.py](qa/L0_trt_reformat_free/trt_reformat_free_test.py)
- [src/test/CMakeLists.txt](src/test/CMakeLists.txt)
- [src/test/tensor_size_test.cc](src/test/tensor_size_test.cc)

</details>



This page describes each Docker image produced by the Triton Inference Server build system: what it contains, how it is constructed, and how images relate to each other. It covers the multi-stage build structure defined in the static Dockerfiles (`Dockerfile.sdk`, `Dockerfile.QA`) and the dynamically-generated Dockerfiles emitted by `build.py`.

For details on how `build.py` drives the overall build and how to invoke it, see [Build System](#2.1). For SDK container usage and the `perf_analyzer` tool, see [SDK Container and Tools](#7.3). For the QA image's test suite structure, see [QA Environment](#8.1).

---

## Image Inventory

The build produces five distinct Docker images. Each has a well-known local tag used as an intermediate artifact and a corresponding NGC publication tag.

| Local tag | NGC tag pattern | Primary role |
|---|---|---|
| `tritonserver` | `nvcr.io/nvidia/tritonserver:XX.YY-py3` | Production inference server |
| `tritonserver` (min) | `nvcr.io/nvidia/tritonserver:XX.YY-py3-min` | Minimal server, used as SDK base |
| `tritonserver_cibase` | *(internal)* | Build artifacts stage; feeds QA image |
| `tritonserver_sdk` | `nvcr.io/nvidia/tritonserver:XX.YY-py3-sdk` | Client libraries, perf tools |
| `tritonserver_qa` | *(internal)* | CI/QA test environment |

The version suffix `XX.YY` comes from `upstream_container_version` in `DEFAULT_TRITON_VERSION_MAP` inside `build.py`.

---

## Version Tracking

`build.py` centrally defines component versions in `DEFAULT_TRITON_VERSION_MAP`:

[build.py:73-83]()

| Key | Example value | Purpose |
|---|---|---|
| `release_version` | `2.69.0dev` | Triton software version |
| `triton_container_version` | `26.05dev` | Container label/tag for built images |
| `upstream_container_version` | `26.03` | NGC base container tag pulled for builds |
| `ort_version` | `1.24.4` | ONNX Runtime version |
| `dcgm_version` | `4.5.3-1` | DCGM version installed into SDK/server images |

The `TRITON_VERSION` file at the repository root holds the software version string and is `COPY`-ed into several images to embed it at build time.

[TRITON_VERSION:1-1]()

---

## Build Base Images

`build.py` dynamically generates two "build base" Dockerfiles used as the environment inside which the server and backends are compiled:

- `create_dockerfile_buildbase` — for Debian/Ubuntu targets [build.py:1035-1110]()
- `create_dockerfile_buildbase_rhel` — for RHEL targets [build.py:918-1033]()

Both functions produce a Dockerfile that:

1. Starts `FROM ${BASE_IMAGE}` (an NGC CUDA/PyTorch container derived from `upstream_container_version`).
2. Installs Docker CLI (`docker-buildx-plugin`) so the build-inside-Docker pattern works.
3. Installs build prerequisites: `cmake`, `autoconf`, `boost`, `rapidjson`, `libcurl`, `libb64`, `openssl`, etc.
4. Optionally installs `ccache` with remote storage if `CCACHE_REMOTE_STORAGE` is set.
5. Optionally installs DCGM libraries via `install_dcgm_libraries()` [build.py:848-915]() when GPU metrics are enabled.
6. Sets `WORKDIR /workspace` and `COPY . .` to bring in the repository source.

The RHEL variant additionally uses `pyenv` to pin the Python version via `change_default_python_version_rhel()` and uses `dnf` instead of `apt`.

---

## Server Image (`tritonserver`)

The main server image is built from a dynamically generated Dockerfile produced by `build.py`. The final image contains:

- `tritonserver` binary at `/opt/tritonserver/bin/tritonserver`
- Backend shared libraries under `/opt/tritonserver/backends/`
- Repository agent shared libraries under `/opt/tritonserver/repoagents/`
- Cache plugin shared libraries under `/opt/tritonserver/caches/`
- Header files and `libtritonserver.so` under `/opt/tritonserver/include/` and `/opt/tritonserver/lib/`

A minimal variant (`-py3-min`) is also produced. This variant omits most backends and is used as the base image for the SDK container.

**Image dependency diagram — Server image**

```mermaid
flowchart TD
  ngc_upstream["nvcr.io/nvidia/pytorch:XX.YY-py3 (upstream_container_version)"]
  buildbase["tritonserver_buildbase (generated by create_dockerfile_buildbase)"]
  cibase["tritonserver_cibase (build artifacts + test executables)"]
  server["tritonserver (nvcr.io/nvidia/tritonserver:XX.YY-py3)"]
  server_min["tritonserver:XX.YY-py3-min"]

  ngc_upstream --> buildbase
  buildbase --> cibase
  cibase --> server
  cibase --> server_min
```

Sources: [build.py:73-83](), [build.py:848-915](), [build.py:918-1033](), [build.py:1035-1110]()

---

## SDK Image (`tritonserver_sdk`)

Defined by `Dockerfile.sdk`, the SDK image is a two-stage build.

### Stage 1: `sdk_build`

[Dockerfile.sdk:53-133]()

- Base: `${BASE_IMAGE}` (defaults to `nvcr.io/nvidia/tritonserver:26.03-py3-min`) [Dockerfile.sdk:32]()
- Installs build tools: `autoconf`, `libb64-dev`, `openjdk-11-jdk`, `maven`, `rapidjson-dev`, etc. [Dockerfile.sdk:59-86]()
- Clones the client repository (pre-copied into `${TRITON_CLIENT_REPO_SUBDIR}` by `build.py`). [Dockerfile.sdk:109]()
- Runs `cmake` with the following flags: [Dockerfile.sdk:112-123]()

| CMake flag | Value |
|---|---|
| `TRITON_ENABLE_CC_HTTP` | `ON` |
| `TRITON_ENABLE_CC_GRPC` | `ON` |
| `TRITON_ENABLE_PYTHON_HTTP` | `ON` |
| `TRITON_ENABLE_PYTHON_GRPC` | `ON` |
| `TRITON_ENABLE_JAVA_HTTP` | `ON` |
| `TRITON_ENABLE_EXAMPLES` | `ON` |
| `TRITON_ENABLE_TESTS` | `ON` |
| `TRITON_ENABLE_PERF_ANALYZER` | `OFF` (perf_analyzer built separately) |

- Builds targets `cc-clients`, `java-clients`, `python-clients`. [Dockerfile.sdk:124]()
- On `linux/amd64`, installs Java API Bindings via `install_dependencies_and_build.sh` (JavaCPP presets). [Dockerfile.sdk:127-133]()
- Installs to `/workspace/install/`.

### Stage 2: Final SDK image

[Dockerfile.sdk:138-247]()

- Base: same `${BASE_IMAGE}` (`-py3-min`). [Dockerfile.sdk:138]()
- Copies `/workspace/client/` and `/workspace/install/` from `sdk_build`. [Dockerfile.sdk:177-178]()
- Packages the install directory as `/workspace/v$VERSION.clients.tar.gz`. [Dockerfile.sdk:179-181]()
- Installs `genai-perf` via pip.
- Installs DCGM (`datacenter-gpu-manager-4-core`, `datacenter-gpu-manager-4-dev`) when `TRITON_ENABLE_GPU=ON`.
- Installs `tritonclient[all]` (the Python wheel built in stage 1).
- Installs Model Analyzer from git.
- Sets environment variables:

```
PATH=/workspace/install/bin:${PATH}
LD_LIBRARY_PATH=/workspace/install/lib:${LD_LIBRARY_PATH}
LD_LIBRARY_PATH=/opt/hpcx/ompi/lib:${LD_LIBRARY_PATH}
NVIDIA_PRODUCT_NAME=Triton Server SDK
```

**SDK image multi-stage structure**

```mermaid
flowchart TD
  base_min["nvcr.io/nvidia/tritonserver:XX.YY-py3-min (BASE_IMAGE)"]

  subgraph "Dockerfile.sdk"
    sdk_build["sdk_build stage\n(cmake client build\ncc-clients java-clients python-clients)"]
    sdk_final["Final SDK image\n(tritonserver_sdk)"]
  end

  base_min --> sdk_build
  base_min --> sdk_final
  sdk_build -- "COPY /workspace/client/ /workspace/install/" --> sdk_final
  sdk_final --> artifact_tar["/workspace/v\$VERSION.clients.tar.gz"]
  sdk_final --> artifact_whl["install/python/tritonclient-*.whl"]
  sdk_final --> artifact_bin["install/bin/ (image_client, simple, ...)"]
  sdk_final --> artifact_lib["install/lib/ (libgrpcclient.so libhttpclient.so)"]
```

Sources: [Dockerfile.sdk:1-247]()

---

## QA Image (`tritonserver_qa`)

Defined by `Dockerfile.QA`, the QA image is a three-stage build that assembles test artifacts from both the server build and the SDK image.

[Dockerfile.QA:1-389]()

### Stage 1: `cibase`

[Dockerfile.QA:42-283]()

- Base: `${CIBASE_IMAGE}` (defaults to `tritonserver_cibase`), which is the server build image containing all compiled test binaries and backends. [Dockerfile.QA:42]()
- Installs additional build tools (`cmake`, `libboost-dev`, `rapidjson-dev`). [Dockerfile.QA:55-67]()
- Downloads `densenet_onnx/1/model.onnx` from ONNX Model Zoo into the example model repository. [Dockerfile.QA:76-78]()
- Copies compiled test executables and model artifacts into `qa/` subdirectories. For example: [Dockerfile.QA:82-140]()
  - `bin/simple` → `qa/L0_simple_lib/`
  - `bin/memory_alloc` → `qa/L0_io/`
  - `bin/response_cache_test` → `qa/L0_response_cache/`
  - Backend `.so` files → appropriate `qa/L0_*/models/` directories
- Rebuilds the identity backend with `TRITON_ENABLE_GPU=OFF` specifically for `L0_lifecycle` tests. [Dockerfile.QA:147-160]()
- Rebuilds the Python backend to get `triton_shm_monitor*.so` for `L0_backend_python`. [Dockerfile.QA:162-177]()
- Copies Python client wheel to `qa/pkgs/`. [Dockerfile.QA:275-281]()

### Stage 2: `sdk`

[Dockerfile.QA:286-303]()

- Base: `${SDK_IMAGE}` (defaults to `tritonserver_sdk`). [Dockerfile.QA:286]()
- Copies `qa/` from the `cibase` stage. [Dockerfile.QA:290]()
- Copies compiled client libraries into `qa/clients/`: [Dockerfile.QA:293-299]()
  - `install/bin/*`
  - `install/lib/libgrpcclient.so`
  - `install/lib/libhttpclient.so`
  - `install/python/*.py`
  - `install/python/tritonclient-*.whl`
  - `install/java/examples/*.jar`
- Copies gRPC-generated Go, JavaScript, and Java client stubs into the respective test directories. [Dockerfile.QA:301-303]()

### Stage 3: Final QA image

[Dockerfile.QA:305-389]()

- Base: `$BASE_IMAGE` (defaults to `tritonserver`, the full server image). [Dockerfile.QA:305]()
- Installs CI/QA-specific runtime packages: [Dockerfile.QA:310-343]()
  - `valgrind` (memory checking)
  - `libopencv-dev`, `libopencv-core-dev`
  - `openjdk-11-jdk`
  - `golang` (for Go client tests)
  - `nginx`, `npm`, `gdb`, `swig`, `protobuf-compiler`
- Installs Python packages: `numpy<2`, `pillow`, `grpcio<1.68`, `awscli`, `gsutil`, `check-jsonschema`, etc. [Dockerfile.QA:345-367]()
- Copies `qa/` from the `sdk` stage into `/opt/tritonserver/qa/` (owned by uid 1000). [Dockerfile.QA:369-373]()
- Installs `tritonclient[all]` from the `.whl` files in `qa/pkgs/`. [Dockerfile.QA:379-382]()
- Sets `LD_LIBRARY_PATH` to include `qa/clients/`, `/opt/hpcx/ompi/lib`, and HPC-X UCX/UCC paths. [Dockerfile.QA:384-388]()

**QA image multi-stage structure**

```mermaid
flowchart TD
  cibase_img["tritonserver_cibase\n(CIBASE_IMAGE)\n compiled test binaries"]
  sdk_img["tritonserver_sdk\n(SDK_IMAGE)\n client libs"]
  server_img["tritonserver\n(BASE_IMAGE)\n server runtime"]

  subgraph "Dockerfile.QA"
    stage_cibase["cibase stage\n(test artifacts assembly)"]
    stage_sdk["sdk stage\n(client library merge)"]
    stage_final["Final QA image\n(tritonserver_qa)"]
  end

  cibase_img --> stage_cibase
  sdk_img --> stage_sdk
  stage_cibase -- "COPY qa/" --> stage_sdk
  server_img --> stage_final
  stage_sdk -- "COPY qa/ → /opt/tritonserver/qa/" --> stage_final
```

Sources: [Dockerfile.QA:1-389]()

---

## Overall Image Dependency Graph

**Full image build dependency flow**

```mermaid
flowchart LR
  ngc_cuda["NGC CUDA base\n(nvcr.io/nvidia/cuda:...)"]
  ngc_pytorch["NGC PyTorch\n(nvcr.io/nvidia/pytorch:XX.YY-py3)"]
  ngc_triton_min["nvcr.io/nvidia/tritonserver:XX.YY-py3-min"]

  buildbase["tritonserver_buildbase\n(create_dockerfile_buildbase)"]
  cibase["tritonserver_cibase\n(build artifacts)"]
  server["tritonserver\n(nvcr.io/nvidia/tritonserver:XX.YY-py3)"]
  sdk["tritonserver_sdk\n(nvcr.io/nvidia/tritonserver:XX.YY-py3-sdk)\nDockerfile.sdk"]
  qa["tritonserver_qa\nDockerfile.QA"]

  ngc_pytorch --> buildbase
  buildbase --> cibase
  cibase --> server
  cibase --> qa
  ngc_triton_min --> sdk
  sdk --> qa
  server --> qa
  ngc_cuda --> ngc_triton_min
```

Sources: [build.py:73-83](), [Dockerfile.sdk:32](), [Dockerfile.QA:27-30]()

---

## Key Filesystem Paths Per Image

| Image | Significant paths | Contents |
|---|---|---|
| `tritonserver` | `/opt/tritonserver/bin/` | `tritonserver` executable |
| `tritonserver` | `/opt/tritonserver/backends/` | Backend shared libraries |
| `tritonserver` | `/opt/tritonserver/lib/` | `libtritonserver.so` |
| `tritonserver_sdk` | `/workspace/install/bin/` | Client example binaries (`image_client`, `simple`, etc.) |
| `tritonserver_sdk` | `/workspace/install/lib/` | `libgrpcclient.so`, `libhttpclient.so` |
| `tritonserver_sdk` | `/workspace/install/python/` | `tritonclient-*.whl` |
| `tritonserver_sdk` | `/workspace/install/java/` | Java client JARs |
| `tritonserver_qa` | `/opt/tritonserver/qa/` | All test scripts, client binaries, model subdirs |
| `tritonserver_qa` | `/opt/tritonserver/qa/clients/` | Native client binaries and `.so` files |
| `tritonserver_qa` | `/opt/tritonserver/qa/pkgs/` | Python wheel files for install in tests |

Sources: [Dockerfile.sdk:174-201](), [Dockerfile.QA:293-299](), [Dockerfile.QA:369-382]()

---

## DCGM Installation

Both the server and SDK images optionally include DCGM (Data Center GPU Manager) libraries for GPU metrics reporting. The `install_dcgm_libraries()` function in `build.py` generates the appropriate `RUN` block based on the target platform (`linux`/`rhel`) and architecture (`x86_64`/`aarch64`).

[build.py:848-915]()

The DCGM version is tracked in `DEFAULT_TRITON_VERSION_MAP` as `dcgm_version` and injected at build time via the `DCGM_VERSION` build argument — used in both `Dockerfile.sdk` [Dockerfile.sdk:44]() and the generated server Dockerfile.

---

# Page: Cloud Deployment

# Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.sdk](Dockerfile.sdk)
- [README.md](README.md)
- [TRITON_VERSION](TRITON_VERSION)
- [build.py](build.py)
- [deploy/aws/Chart.yaml](deploy/aws/Chart.yaml)
- [deploy/aws/README.md](deploy/aws/README.md)
- [deploy/aws/dashboard.json](deploy/aws/dashboard.json)
- [deploy/aws/templates/_helpers.tpl](deploy/aws/templates/_helpers.tpl)
- [deploy/aws/templates/deployment.yaml](deploy/aws/templates/deployment.yaml)
- [deploy/aws/templates/secrets.yaml](deploy/aws/templates/secrets.yaml)
- [deploy/aws/templates/service.yaml](deploy/aws/templates/service.yaml)
- [deploy/aws/values.yaml](deploy/aws/values.yaml)
- [deploy/fleetcommand/Chart.yaml](deploy/fleetcommand/Chart.yaml)
- [deploy/fleetcommand/README.md](deploy/fleetcommand/README.md)
- [deploy/fleetcommand/dashboard.json](deploy/fleetcommand/dashboard.json)
- [deploy/fleetcommand/templates/_helpers.tpl](deploy/fleetcommand/templates/_helpers.tpl)
- [deploy/fleetcommand/templates/configmap-grafana-dashboard.yaml](deploy/fleetcommand/templates/configmap-grafana-dashboard.yaml)
- [deploy/fleetcommand/templates/deployment.yaml](deploy/fleetcommand/templates/deployment.yaml)
- [deploy/fleetcommand/templates/secrets.yaml](deploy/fleetcommand/templates/secrets.yaml)
- [deploy/fleetcommand/templates/service.yaml](deploy/fleetcommand/templates/service.yaml)
- [deploy/fleetcommand/values.yaml](deploy/fleetcommand/values.yaml)
- [deploy/gcp/Chart.yaml](deploy/gcp/Chart.yaml)
- [deploy/gcp/README.md](deploy/gcp/README.md)
- [deploy/gcp/templates/deployment.yaml](deploy/gcp/templates/deployment.yaml)
- [deploy/gcp/values.yaml](deploy/gcp/values.yaml)
- [deploy/gke-marketplace-app/README.md](deploy/gke-marketplace-app/README.md)
- [deploy/gke-marketplace-app/benchmark/README.md](deploy/gke-marketplace-app/benchmark/README.md)
- [deploy/gke-marketplace-app/benchmark/model-store/bert_base_tf_cpu/config.pbtxt](deploy/gke-marketplace-app/benchmark/model-store/bert_base_tf_cpu/config.pbtxt)
- [deploy/gke-marketplace-app/benchmark/model-store/bert_base_tf_gpu/config.pbtxt](deploy/gke-marketplace-app/benchmark/model-store/bert_base_tf_gpu/config.pbtxt)
- [deploy/gke-marketplace-app/benchmark/model-store/bert_base_trt_gpu/config.pbtxt](deploy/gke-marketplace-app/benchmark/model-store/bert_base_trt_gpu/config.pbtxt)
- [deploy/gke-marketplace-app/benchmark/model-store/bert_base_trt_gpu_seqlen128/config.pbtxt](deploy/gke-marketplace-app/benchmark/model-store/bert_base_trt_gpu_seqlen128/config.pbtxt)
- [deploy/gke-marketplace-app/benchmark/model-store/bert_distill_tf_cpu/config.pbtxt](deploy/gke-marketplace-app/benchmark/model-store/bert_distill_tf_cpu/config.pbtxt)
- [deploy/gke-marketplace-app/benchmark/model-store/bert_distill_tf_gpu/config.pbtxt](deploy/gke-marketplace-app/benchmark/model-store/bert_distill_tf_gpu/config.pbtxt)
- [deploy/gke-marketplace-app/benchmark/perf-analyzer-script/perf_query.sh](deploy/gke-marketplace-app/benchmark/perf-analyzer-script/perf_query.sh)
- [deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml](deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml)
- [deploy/gke-marketplace-app/server-deployer/build_and_push.sh](deploy/gke-marketplace-app/server-deployer/build_and_push.sh)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml)
- [deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml](deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml)
- [deploy/gke-marketplace-app/server-deployer/schema.yaml](deploy/gke-marketplace-app/server-deployer/schema.yaml)
- [deploy/gke-marketplace-app/trt-engine/README.md](deploy/gke-marketplace-app/trt-engine/README.md)
- [deploy/k8s-onprem/Chart.yaml](deploy/k8s-onprem/Chart.yaml)
- [deploy/k8s-onprem/README.md](deploy/k8s-onprem/README.md)
- [deploy/k8s-onprem/dashboard.json](deploy/k8s-onprem/dashboard.json)
- [deploy/k8s-onprem/templates/_helpers.tpl](deploy/k8s-onprem/templates/_helpers.tpl)
- [deploy/k8s-onprem/templates/deployment.yaml](deploy/k8s-onprem/templates/deployment.yaml)
- [deploy/k8s-onprem/templates/hpa.yaml](deploy/k8s-onprem/templates/hpa.yaml)
- [deploy/k8s-onprem/templates/ingressroute.yaml](deploy/k8s-onprem/templates/ingressroute.yaml)
- [deploy/k8s-onprem/templates/rbac.yaml](deploy/k8s-onprem/templates/rbac.yaml)
- [deploy/k8s-onprem/templates/service.yaml](deploy/k8s-onprem/templates/service.yaml)
- [deploy/k8s-onprem/templates/serviceaccount.yaml](deploy/k8s-onprem/templates/serviceaccount.yaml)
- [deploy/k8s-onprem/values.yaml](deploy/k8s-onprem/values.yaml)
- [deploy/mlflow-triton-plugin/README.md](deploy/mlflow-triton-plugin/README.md)
- [deploy/mlflow-triton-plugin/examples/onnx_float32_int32_int32/1/model.onnx](deploy/mlflow-triton-plugin/examples/onnx_float32_int32_int32/1/model.onnx)
- [deploy/mlflow-triton-plugin/examples/onnx_float32_int32_int32/config.pbtxt](deploy/mlflow-triton-plugin/examples/onnx_float32_int32_int32/config.pbtxt)
- [deploy/mlflow-triton-plugin/mlflow_triton/__init__.py](deploy/mlflow-triton-plugin/mlflow_triton/__init__.py)
- [deploy/mlflow-triton-plugin/mlflow_triton/config.py](deploy/mlflow-triton-plugin/mlflow_triton/config.py)
- [deploy/mlflow-triton-plugin/mlflow_triton/deployments.py](deploy/mlflow-triton-plugin/mlflow_triton/deployments.py)
- [deploy/mlflow-triton-plugin/scripts/publish_model_to_mlflow.py](deploy/mlflow-triton-plugin/scripts/publish_model_to_mlflow.py)
- [deploy/mlflow-triton-plugin/scripts/triton_flavor.py](deploy/mlflow-triton-plugin/scripts/triton_flavor.py)
- [deploy/mlflow-triton-plugin/setup.py](deploy/mlflow-triton-plugin/setup.py)
- [deploy/oci/values.yaml](deploy/oci/values.yaml)
- [docs/examples/jetson/README.md](docs/examples/jetson/README.md)
- [docs/examples/jetson/concurrency_and_dynamic_batching/README.md](docs/examples/jetson/concurrency_and_dynamic_batching/README.md)
- [docs/protocol/extension_model_repository.md](docs/protocol/extension_model_repository.md)
- [qa/L0_mlflow/plugin_test.py](qa/L0_mlflow/plugin_test.py)
- [qa/L0_mlflow/test.sh](qa/L0_mlflow/test.sh)

</details>



This page describes the Kubernetes and cloud-platform–specific deployment configurations included in the repository, covering the Helm charts and configuration files for Google Kubernetes Engine (GKE) Marketplace, Google Cloud Platform (GCP), Amazon Web Services (AWS), and Alibaba Cloud PAI-EAS.

For information about building the Docker images that are deployed here, see [2.2. Docker Containers](). For information about loading model repositories from cloud storage buckets (GCS, S3, Azure), see [3.5. Storage Backends](). For information about the SageMaker and Vertex AI server endpoints that are distinct from Kubernetes-based deployment, see [3.6. SageMaker and Vertex AI Integration]().

---

## Directory Structure

All cloud deployment artifacts live under the `deploy/` directory:

```
deploy/
├── gcp/                         # Basic GCP Helm chart
│   └── values.yaml
├── aws/                         # Basic AWS Helm chart
│   └── values.yaml
├── gke-marketplace-app/         # GKE Marketplace deployer application
│   ├── server-deployer/
│   │   ├── chart/triton/
│   │   │   ├── Chart.yaml
│   │   │   └── values.yaml
│   │   ├── schema.yaml
│   │   ├── data-test/schema.yaml
│   │   └── build_and_push.sh
│   └── benchmark/
│       └── perf-analyzer-script/
│           └── triton_client.yaml
└── fleetcommand/                # NVIDIA Fleet Command deployment
    └── values.yaml
```

**Sources:** [deploy/gcp/values.yaml](), [deploy/aws/values.yaml](), [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml](), [deploy/gke-marketplace-app/server-deployer/schema.yaml]()

---

## Deployment Overview

**Architecture Diagram — Cloud Deployments**

```mermaid
flowchart TD
    subgraph "GKE / Kubernetes Space"
        H["Helm Chart (values.yaml)"] --> D["Deployment (tritonserver pods)"]
        D --> HPA["HorizontalPodAutoscaler"]
        HPA -- "scale based on HPATargetAverageValue" --> D
        D --> S["Service (LoadBalancer / NodePort)"]
    end
    subgraph "Cloud Storage Space"
        GCS["GCS Bucket (gs://)"]
        S3["S3 Bucket (s3://)"]
    end
    D -- "model-repository" --> GCS
    D -- "model-repository" --> S3
    subgraph "Build Entity Space"
        BPS["build_and_push.sh"] -- "docker push" --> GCR["GCR (gcr.io/...)"]
        GCR -- "image pull" --> D
        TRITON_VER["TRITON_VERSION"] -- "tags" --> BPS
    end
```

**Sources:** [deploy/gcp/values.yaml:27-37](), [deploy/aws/values.yaml:27-42](), [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml:27-67](), [deploy/gke-marketplace-app/server-deployer/build_and_push.sh:28-50]()

---

## GCP Deployment

The GCP deployment uses a minimal Helm chart suitable for a standard GKE cluster with GPU node pools.

**Key configuration — `deploy/gcp/values.yaml`:**

| Field | Default | Description |
|---|---|---|
| `replicaCount` | `1` | Number of Triton pod replicas |
| `image.imageName` | `nvcr.io/nvidia/tritonserver:26.03-py3` | Container image pulled from NGC |
| `image.pullPolicy` | `IfNotPresent` | Kubernetes image pull policy |
| `image.modelRepositoryPath` | `gs://triton-inference-server-repository/model_repository` | GCS bucket URI passed to `--model-repository` |
| `image.numGpus` | `1` | Number of GPUs to request per pod |
| `service.type` | `LoadBalancer` | Kubernetes service type |

The `modelRepositoryPath` value must point to a GCS bucket that the GKE node's service account has read access to. Triton reads models from this path at startup using its internal filesystem abstraction.

**Sources:** [deploy/gcp/values.yaml:27-37]()

---

## AWS Deployment

The AWS deployment targets an S3 model repository and requires AWS credential secrets to be mapped to the environment.

**Key configuration — `deploy/aws/values.yaml`:**

| Field | Default | Description |
|---|---|---|
| `replicaCount` | `1` | Number of Triton pod replicas |
| `image.imageName` | `nvcr.io/nvidia/tritonserver:26.03-py3` | NGC container image |
| `image.modelRepositoryPath` | `s3://triton-inference-server-repository/model_repository` | S3 bucket URI |
| `image.numGpus` | `1` | GPUs per pod |
| `service.type` | `LoadBalancer` | Kubernetes service type |
| `secret.region` | `AWS_REGION` | AWS region for the S3 bucket |
| `secret.id` | `AWS_SECRET_KEY_ID` | AWS access key ID |
| `secret.key` | `AWS_SECRET_ACCESS_KEY` | AWS secret access key |

The `secret.*` fields are typically passed to the Triton pod as environment variables (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION`) so the storage backend can authenticate.

**Sources:** [deploy/aws/values.yaml:27-42]()

---

## GKE Marketplace Deployment

The GKE Marketplace deployer is a more complete application that includes HPA-based autoscaling, Istio integration, and a GCP Marketplace-compatible schema.

### Helm Chart Configuration

The chart is defined at [deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml]() and values at [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml]().

**Parameter Reference:**

| Field | Default | Description |
|---|---|---|
| `initReplicaCount` | `1` | Initial pod count at deployment time [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml:27]() |
| `minReplicaCount` | `1` | HPA minimum replica count [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml:28]() |
| `maxReplicaCount` | `3` | HPA maximum replica count [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml:29]() |
| `tritonProtocol` | `HTTP` | Protocol for HPA metric source (`HTTP` or `gRPC`) [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml:31]() |
| `HPATargetAverageValue` | `85` | GPU duty cycle (%) target that triggers scale-out [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml:33]() |
| `modelRepositoryPath` | `gs://triton_sample_models/26.03` | GCS bucket for model repository [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml:34]() |
| `image.numGpus` | `1` | GPUs per pod [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml:44]() |
| `image.strictModelConfig`| `False` | If `True`, requires `config.pbtxt` per model [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml:45]() |
| `image.allowGPUMetrics` | `True` | Enable GPU metrics (disable for A100 MIG) [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml:49]() |

**Sources:** [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml:27-49]()

### GKE Marketplace Schema

The file [deploy/gke-marketplace-app/server-deployer/schema.yaml]() defines the GCP Marketplace application schema. Key constraints:

- **Kubernetes version**: `>= 1.18.7` [deploy/gke-marketplace-app/server-deployer/schema.yaml:39]()
- **GPU resources**: Requires `nvidia.com/gpu` node pool; auto-creation of GPU clusters is not supported [deploy/gke-marketplace-app/server-deployer/schema.yaml:41-46]()
- **Istio**: Required (`type: REQUIRED`) [deploy/gke-marketplace-app/server-deployer/schema.yaml:48]()
- **Published version**: `2.67.0` [deploy/gke-marketplace-app/server-deployer/schema.yaml:30]()

**Sources:** [deploy/gke-marketplace-app/server-deployer/schema.yaml:30-48]()

### Autoscaling Architecture

**HPA Autoscaling Flow Diagram**

```mermaid
flowchart LR
    subgraph "GKE Cluster Entity Space"
        HPA["HorizontalPodAutoscaler"]
        subgraph "Deployment"
            P1["tritonserver Pod 1"]
            P2["tritonserver Pod 2"]
            Pn["tritonserver Pod N"]
        end
        HPA -- "scale based on HPATargetAverageValue" --> Deployment
    end
    GDC["GPU Duty Cycle Metric"] -- "Target = 85%" --> HPA
    GCS["GCS Bucket (modelRepositoryPath)"] -- "model loading" --> P1
    Client["Inference Client"] -- "tritonProtocol (HTTP/gRPC)" --> P1
```

The `HPATargetAverageValue` field sets the GPU duty-cycle percentage at which GKE adds a new pod replica [deploy/gke-marketplace-app/server-deployer/schema.yaml:85-88](). The A100 MIG note in the schema (`allowGPUMetrics: False` for A100 MIG) is because current GPU metrics do not support A100 MIG configurations [deploy/gke-marketplace-app/server-deployer/schema.yaml:105-108]().

**Sources:** [deploy/gke-marketplace-app/server-deployer/schema.yaml:85-108]()

### Building and Pushing the Deployer Image

The script [deploy/gke-marketplace-app/server-deployer/build_and_push.sh]() handles tagging and pushing the Triton image and the deployer image to GCR:

1. Pulls `nvcr.io/nvidia/tritonserver:26.03-py3` from NGC [deploy/gke-marketplace-app/server-deployer/build_and_push.sh:34]().
2. Tags and pushes to `gcr.io/$PROJECT/tritonserver` at major (`2.67`), minor (`2.67.0`), and NGC (`26.03-py3`) versions [deploy/gke-marketplace-app/server-deployer/build_and_push.sh:36-42]().
3. Builds and pushes the deployer image to `gcr.io/$PROJECT/tritonserver/deployer` [deploy/gke-marketplace-app/server-deployer/build_and_push.sh:44-49]().

**Sources:** [deploy/gke-marketplace-app/server-deployer/build_and_push.sh:28-50]()

### Benchmark Client Pod

A Kubernetes Pod manifest for running `perf_analyzer` against a deployed Triton instance is provided at [deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml](). It runs the `nvcr.io/nvidia/tritonserver:26.03-py3-sdk` image [deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml:36]() in a long-running sleep loop [deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml:41-42]() so that `perf_analyzer` can be invoked interactively.

**Sources:** [deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml:30-42]()

---

## Comparison of Cloud Deployment Options

| Feature | GCP (Standard) | AWS (Standard) | GKE Marketplace |
|---|---|---|---|
| **Orchestration** | Kubernetes / Helm | Kubernetes / Helm | Kubernetes / Helm |
| **Model Storage** | GCS (`gs://`) | S3 (`s3://`) | GCS (`gs://`) |
| **Service Type** | `LoadBalancer` | `LoadBalancer` | `NodePort` + Istio |
| **Autoscaling** | Manual replica count | Manual replica count | HPA (GPU duty cycle) |
| **Credentials** | Workload Identity | `secret` fields in values | Workload Identity |
| **Min K8s Version** | — | — | 1.18.7 |

**Sources:** [deploy/gcp/values.yaml](), [deploy/aws/values.yaml](), [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml](), [deploy/gke-marketplace-app/server-deployer/schema.yaml]()

---

# Page: Server Components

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

# Page: Server Lifecycle and Main Entry Point

# Server Lifecycle and Main Entry Point

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/protocol/extension_parameters.md](docs/protocol/extension_parameters.md)
- [qa/L0_lifecycle/lifecycle_test.py](qa/L0_lifecycle/lifecycle_test.py)
- [qa/L0_lifecycle/test.sh](qa/L0_lifecycle/test.sh)
- [qa/L0_parameters/class_count_test.py](qa/L0_parameters/class_count_test.py)
- [qa/L0_parameters/model_repository/ensemble/config.pbtxt](qa/L0_parameters/model_repository/ensemble/config.pbtxt)
- [qa/L0_parameters/model_repository/identity/config.pbtxt](qa/L0_parameters/model_repository/identity/config.pbtxt)
- [qa/L0_parameters/model_repository/parameter/1/model.py](qa/L0_parameters/model_repository/parameter/1/model.py)
- [qa/L0_parameters/parameters_test.py](qa/L0_parameters/parameters_test.py)
- [qa/L0_parameters/test.sh](qa/L0_parameters/test.sh)
- [qa/L0_server_status/server_status_test.py](qa/L0_server_status/server_status_test.py)
- [qa/L0_server_status/test.sh](qa/L0_server_status/test.sh)
- [src/classification.cc](src/classification.cc)
- [src/classification.h](src/classification.h)
- [src/command_line_parser.cc](src/command_line_parser.cc)
- [src/command_line_parser.h](src/command_line_parser.h)
- [src/main.cc](src/main.cc)
- [src/memory_alloc.cc](src/memory_alloc.cc)
- [src/multi_server.cc](src/multi_server.cc)
- [src/simple.cc](src/simple.cc)

</details>



This page describes how the `tritonserver` process starts, how command-line arguments are parsed into a configuration object, how the `TRITONSERVER_Server` core object is created, how each network endpoint is started, and how graceful shutdown works.

For details on what the HTTP endpoints expose, see [3.3](). For gRPC internals, see [3.2](). For how models are loaded after the server is live, see [4.3]().

---

## Overview

The `tritonserver` binary is produced from [src/main.cc]() and a set of supporting source files. All network-facing services (HTTP, gRPC, metrics, SageMaker, Vertex AI) are started and stopped from `main.cc`. The inference core itself is a separate shared library (`libtritonserver.so`) accessed through the `TRITONSERVER_*` C API ([triton/core/tritonserver.h]()), which is referenced but not implemented in this repository.

**Startup Lifecycle Diagram**

```mermaid
flowchart TD
    A["main()"] --> B["TritonParser::Parse()"]
    B --> C["CheckPortCollision()"]
    C --> D["BuildTritonServerOptions()"]
    D --> E["Logging initialization"]
    E --> F["SharedMemoryManager::Create()"]
    F --> G["TRITONSERVER_ServerNew()"]
    G --> H["StartTracing()"]
    H --> I["RegisterSignalHandler()"]
    I --> J["StartEndpoints()"]
    J --> K["Main poll loop"]
    K -->|"signal_exiting_ == true"| L["StopEndpoints(exit_timeout_secs)"]
    L --> M["TRITONSERVER_ServerStop()"]
    M --> N["TRITONSERVER_ServerIsLive() polling"]
    N --> O["StopEndpoints() forceful"]
    O --> P["StopTracing()"]
    P --> Q["exit(0)"]
```

Sources: [src/main.cc:439-598](), [src/main.cc:223-300]()

---

## Command-Line Parsing

### TritonParser

`TritonParser` (declared in [src/command_line_parser.h](), implemented in [src/command_line_parser.cc]()) performs all argument parsing. Its key methods are:

| Method | Purpose |
|---|---|
| `SetupOptions()` | Registers all valid options into internal option lists [src/command_line_parser.cc:533-850]() |
| `Parse(argc, argv)` | Iterates `argv` via `getopt_long`, returns `{TritonServerParameters, bool}` [src/command_line_parser.cc:1034-1500]() |
| `Usage()` | Renders a formatted help string for stderr output [src/command_line_parser.cc:853-930]() |

`Parse()` throws `ParseException` on invalid input. `main()` catches this and calls `exit(1)` after printing usage ([src/main.cc:444-456]()).

### Option Groups

Options are partitioned into named groups. Each group is a `std::vector<Option>` ([src/command_line_parser.h:83-108]()):

| Group field | Example flags |
|---|---|
| `global_options_` | `--help` |
| `server_options_` | `--id`, `--exit-timeout-secs` |
| `model_repo_options_` | `--model-repository`, `--model-control-mode` |
| `http_options_` | `--allow-http`, `--http-port`, `--http-thread-count` |
| `grpc_options_` | `--allow-grpc`, `--grpc-port`, `--grpc-keepalive-time` |
| `metrics_options_` | `--allow-metrics`, `--metrics-port` |
| `sagemaker_options_` | `--allow-sagemaker`, `--sagemaker-port` |
| `vertex_ai_options_` | `--allow-vertex-ai`, `--vertex-ai-port` |
| `logging_options_` | `--log-verbose`, `--log-info` |
| `tracing_options_` | `--trace-file`, `--trace-level` |

**`TritonOptionId` enum** ([src/command_line_parser.cc:277-381]()) assigns a unique integer ID to every option. `getopt_long` returns these IDs, and a `switch` statement in `Parse()` maps each ID to a field in `TritonServerParameters`.

### TritonServerParameters

`TritonServerParameters` ([src/command_line_parser.h:111-350]()) is a plain struct that carries all parsed values. Key fields:

| Field | Type | Default | Description |
|---|---|---|---|
| `server_id_` | `string` | `"triton"` | Server identifier |
| `exit_timeout_secs_` | `int32_t` | `30` | Graceful shutdown timeout |
| `exit_on_error_` | `bool` | `true` | Whether startup errors abort |
| `model_repository_paths_` | `set<string>` | empty | One or more model repo paths |
| `control_mode_` | `TRITONSERVER_ModelControlMode` | `NONE` | none / poll / explicit |
| `repository_poll_secs_` | `int32_t` | `15` | Poll interval in seconds |
| `allow_http_` | `bool` | `true` | Enable HTTP endpoint |
| `http_port_` | `int32_t` | `8000` | HTTP listen port |
| `pinned_memory_pool_byte_size_` | `int64_t` | `1<<28` | Pinned CPU memory pool |

`BuildTritonServerOptions()` translates `TritonServerParameters` into a `TRITONSERVER_ServerOptions*` object consumed by `TRITONSERVER_ServerNew()` ([src/command_line_parser.cc:1551-1650]()).

Sources: [src/command_line_parser.h:111-350](), [src/command_line_parser.cc:1034-1500]()

---

## Server Initialization

After parsing, `main()` performs initialization in a fixed order:

1. `TritonParser::Parse()` → `TritonServerParameters g_triton_params` ([src/main.cc:444]())
2. `BuildTritonServerOptions()` → `TRITONSERVER_ServerOptions*` ([src/main.cc:469]())
3. Logging initialization → `LOG_ENABLE_INFO`, `LOG_SET_VERBOSE` ([src/main.cc:473-481]())
4. `SharedMemoryManager::Create()` → `shm_manager` ([src/main.cc:483]())
5. `TRITONSERVER_ServerNew()` → `TRITONSERVER_Server* server_ptr` ([src/main.cc:488]())
6. `StartTracing()` → `TraceManager* trace_manager` ([src/main.cc:497]())
7. `RegisterSignalHandler()` → traps SIGINT, SIGTERM ([src/main.cc:509]())
8. `StartEndpoints()` → all network services ([src/main.cc:511]())

The `TRITONSERVER_Server` object is wrapped in a `shared_ptr` with `TRITONSERVER_ServerDelete` as the deleter ([src/main.cc:488-494]()).

Sources: [src/main.cc:444-511]()

---

## Endpoint Startup

`StartEndpoints()` ([src/main.cc:223-300]()) iterates through enabled endpoint types and starts them.

**Endpoint Creation and Start Functions**

```mermaid
flowchart LR
    SE["StartEndpoints()"] --> SG["StartGrpcService()"]
    SE --> SH["StartHttpService()"]
    SE --> SSM["StartSagemakerService()"]
    SE --> SVA["StartVertexAiService()"]
    SE --> SM["StartMetricsService()"]

    SG --> GC["grpc::Server::Create()"]
    GC --> GS["grpc::Server::Start()"]

    SH --> HC["HTTPAPIServer::Create()"]
    HC --> HS["HTTPServer::Start()"]

    SSM --> SMC["SagemakerAPIServer::Create()"]
    SMC --> SMS["HTTPServer::Start()"]

    SVA --> VAC["VertexAiAPIServer::Create()"]
    VAC --> VAS["HTTPServer::Start()"]

    SM --> MC["HTTPMetricsServer::Create()"]
    MC --> MS["HTTPServer::Start()"]
```

Sources: [src/main.cc:107-209](), [src/main.cc:223-300]()

Each `Start*Service()` function follows the same pattern: call `Create()`, then `Start()`. If `Start()` fails, the service pointer is reset ([src/main.cc:118-123]()).

### Global Service Instances

Each enabled endpoint is stored as a file-scope `unique_ptr` in `main.cc`:

| Variable | Type | Enabled by |
|---|---|---|
| `g_http_service` | `unique_ptr<HTTPServer>` | `TRITON_ENABLE_HTTP` |
| `g_grpc_service` | `unique_ptr<grpc::Server>` | `TRITON_ENABLE_GRPC` |
| `g_metrics_service` | `unique_ptr<HTTPServer>` | `TRITON_ENABLE_METRICS` |
| `g_sagemaker_service` | `unique_ptr<HTTPServer>` | `TRITON_ENABLE_SAGEMAKER` |
| `g_vertex_ai_service` | `unique_ptr<HTTPServer>` | `TRITON_ENABLE_VERTEX_AI` |

Sources: [src/main.cc:84-103]()

---

## Main Event Loop

After all endpoints are started, `main()` enters a wait loop ([src/main.cc:513-538]()):

```cpp
while (!signal_exiting_) {
  uint32_t poll_secs = g_triton_params.repository_poll_secs_;
  if (poll_secs > 0) {
    TRITONSERVER_ServerPollModelRepository(server_ptr);
  }
  std::this_thread::sleep_for(std::chrono::seconds(poll_secs > 0 ? poll_secs : 1));
}
```

`signal_exiting_` is set to `true` by `SignalHandler` in [src/triton_signal.cc]() when SIGINT or SIGTERM is received.

Sources: [src/main.cc:513-538](), [src/triton_signal.h:35-45]()

---

## Graceful Shutdown

Shutdown proceeds in phases after `signal_exiting_` becomes `true`.

**Shutdown Sequence Diagram**

```mermaid
sequenceDiagram
    participant S as "signal handler"
    participant M as "main()"
    participant HTTP as "g_http_service"
    participant GRPC as "g_grpc_service"
    participant CORE as "TRITONSERVER_Server"

    S->>M: "signal_exiting_ = true"
    M->>HTTP: "Stop(exit_timeout_secs)"
    M->>GRPC: "GracefulStop(exit_timeout_secs)"
    M->>CORE: "TRITONSERVER_ServerStop()"
    loop "until live==false or timeout"
        M->>CORE: "TRITONSERVER_ServerIsLive()"
    end
    M->>GRPC: "Stop() (forceful)"
    M->>HTTP: "Stop() (forceful)"
    M->>M: "StopTracing()"
```

### Phase 1 — Graceful Stop

`StopEndpoints(uint32_t* exit_timeout_secs)` ([src/main.cc:302-331]()) attempts to drain in-flight requests:
- **HTTP**: `HTTPServer::Stop(uint32_t*)` stops accepting new connections and waits for existing ones to close.
- **gRPC**: `grpc::Server::GracefulStop(uint32_t)` triggers gRPC's internal graceful shutdown.

### Phase 2 — Core Server Stop

`TRITONSERVER_ServerStop(server_ptr)` is called to prevent new inference requests ([src/main.cc:540]()). The loop then polls `TRITONSERVER_ServerIsLive()` once per second until it returns false or the timeout expires ([src/main.cc:551-575]()).

### Phase 3 — Forceful Stop

`StopEndpoints()` (no arguments) is called to immediately terminate all endpoint threads and close sockets ([src/main.cc:333-397]()).

Sources: [src/main.cc:302-397](), [src/main.cc:540-575]()

---

## Key Code Entity Map

```mermaid
flowchart LR
    subgraph "src/main.cc"
        MAIN["main()"]
        SE["StartEndpoints()"]
        STE["StopEndpoints()"]
    end

    subgraph "src/command_line_parser.h/.cc"
        TP["TritonParser"]
        TSP["TritonServerParameters"]
        OPT["Option"]
    end

    subgraph "src/http_server.h/.cc"
        HTTPSERV["HTTPServer"]
        HTTPAPISERVER["HTTPAPIServer"]
    end

    subgraph "src/grpc/grpc_server.h"
        GRPCSERV["grpc::Server"]
    end

    subgraph "triton/core/tritonserver.h (C API)"
        CAPI["TRITONSERVER_ServerNew\nTRITONSERVER_ServerStop\nTRITONSERVER_ServerIsLive"]
    end

    MAIN --> TP
    TP --> TSP
    TSP --> MAIN
    MAIN --> SE
    SE --> HTTPAPISERVER
    SE --> GRPCSERV
    HTTPAPISERVER -.inherits.-> HTTPSERV
    MAIN --> CAPI
    MAIN --> STE
```

Sources: [src/main.cc](), [src/command_line_parser.h](), [src/http_server.h]()

---

# Page: gRPC Server

# gRPC Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/customization_guide/tritonfrontend.md](docs/customization_guide/tritonfrontend.md)
- [docs/protocol/README.md](docs/protocol/README.md)
- [docs/protocol/extension_binary_data.md](docs/protocol/extension_binary_data.md)
- [docs/protocol/extension_classification.md](docs/protocol/extension_classification.md)
- [docs/protocol/extension_model_configuration.md](docs/protocol/extension_model_configuration.md)
- [docs/protocol/extension_schedule_policy.md](docs/protocol/extension_schedule_policy.md)
- [docs/protocol/extension_sequence.md](docs/protocol/extension_sequence.md)
- [docs/protocol/extension_shared_memory.md](docs/protocol/extension_shared_memory.md)
- [docs/protocol/extension_statistics.md](docs/protocol/extension_statistics.md)
- [qa/L0_grpc_state_cleanup/cleanup_test.py](qa/L0_grpc_state_cleanup/cleanup_test.py)
- [qa/L0_grpc_state_cleanup/test.sh](qa/L0_grpc_state_cleanup/test.sh)
- [qa/L0_python_api/test_kserve.py](qa/L0_python_api/test_kserve.py)
- [qa/L0_python_api/test_model_repository/identity/config.pbtxt](qa/L0_python_api/test_model_repository/identity/config.pbtxt)
- [qa/L0_python_api/testing_utils.py](qa/L0_python_api/testing_utils.py)
- [qa/L0_request_cancellation/grpc_cancellation_test.py](qa/L0_request_cancellation/grpc_cancellation_test.py)
- [qa/L0_request_cancellation/scheduler_test.py](qa/L0_request_cancellation/scheduler_test.py)
- [qa/L0_request_cancellation/test.sh](qa/L0_request_cancellation/test.sh)
- [qa/L0_response_statistics/response_statistics_test.py](qa/L0_response_statistics/response_statistics_test.py)
- [qa/L0_response_statistics/test.sh](qa/L0_response_statistics/test.sh)
- [src/grpc/grpc_server.cc](src/grpc/grpc_server.cc)
- [src/grpc/grpc_server.h](src/grpc/grpc_server.h)
- [src/grpc/grpc_utils.cc](src/grpc/grpc_utils.cc)
- [src/grpc/grpc_utils.h](src/grpc/grpc_utils.h)
- [src/grpc/infer_handler.cc](src/grpc/infer_handler.cc)
- [src/grpc/infer_handler.h](src/grpc/infer_handler.h)
- [src/grpc/stream_infer_handler.cc](src/grpc/stream_infer_handler.cc)
- [src/grpc/stream_infer_handler.h](src/grpc/stream_infer_handler.h)
- [src/python/tritonfrontend/__init__.py](src/python/tritonfrontend/__init__.py)
- [src/python/tritonfrontend/__init__.pyi](src/python/tritonfrontend/__init__.pyi)
- [src/python/tritonfrontend/_api/__init__.py](src/python/tritonfrontend/_api/__init__.py)
- [src/python/tritonfrontend/_api/_error_mapping.py](src/python/tritonfrontend/_api/_error_mapping.py)
- [src/python/tritonfrontend/_api/_kservegrpc.py](src/python/tritonfrontend/_api/_kservegrpc.py)
- [src/python/tritonfrontend/_api/_kservegrpc.pyi](src/python/tritonfrontend/_api/_kservegrpc.pyi)
- [src/python/tritonfrontend/_api/_kservehttp.py](src/python/tritonfrontend/_api/_kservehttp.py)
- [src/python/tritonfrontend/_c/tritonfrontend_pybind.cc](src/python/tritonfrontend/_c/tritonfrontend_pybind.cc)

</details>



The Triton Inference Server provides a gRPC service that allows clients to make inference requests using the gRPC protocol. This implementation is designed for high-throughput, asynchronous processing using the gRPC C++ framework, supporting standard unary inference, bidirectional streaming, and decoupled model execution.

## 1. Architecture and Completion Queue Model

The gRPC server uses an asynchronous processing model based on gRPC `CompletionQueue` (CQ) objects. This allows a small pool of threads to handle a large number of concurrent connections and requests.

**gRPC Server Component Architecture**

```mermaid
graph TD
    subgraph "Client Space"
        Client["tritonclient.grpc.InferenceServerClient"]
    end

    subgraph "gRPC Server Entity Space"
        GRPCServer["triton::server::grpc::Server"]
        Service["inference::GRPCInferenceService::AsyncService"]
        ModelInferCQ["model_infer_cq_"]
        StreamInferCQ["model_stream_infer_cq_"]
        CommonCQ["common_cq_"]
        
        ModelInferHandler["ModelInferHandler"]
        ModelStreamInferHandler["ModelStreamInferHandler"]
        CommonCallData["CommonCallData"]
    end

    subgraph "Triton Core Space"
        TritonServer["TRITONSERVER_Server"]
        InferAsync["TRITONSERVER_ServerInferAsync"]
    end

    Client -- "gRPC Call" --> Service
    Service -- "Tag" --> ModelInferCQ
    Service -- "Tag" --> StreamInferCQ
    Service -- "Tag" --> CommonCQ

    ModelInferCQ --> ModelInferHandler
    StreamInferCQ --> ModelStreamInferHandler
    CommonCQ --> CommonCallData

    ModelInferHandler -- "Execute" --> InferAsync
    ModelStreamInferHandler -- "Execute" --> InferAsync
    InferAsync --> TritonServer
```

The server initializes separate completion queues for different types of RPCs to prevent slow metadata operations from blocking high-priority inference traffic:
*   **`model_infer_cq_`**: Dedicated to `ModelInfer` (unary) requests [src/grpc/grpc_server.h:157]().
*   **`model_stream_infer_cq_`**: Dedicated to `ModelStreamInfer` (streaming) requests [src/grpc/grpc_server.h:158]().
*   **`common_cq_`**: Used for health, metadata, and repository APIs [src/grpc/grpc_server.h:156]().

Sources: [src/grpc/grpc_server.h:148-163](), [src/grpc/grpc_server.cc:75-80]()

## 2. InferHandlerState Lifecycle

The lifecycle of an inference request is managed by the `InferHandler::State` class (and its derivatives). This state machine tracks the request from initial reception to final response delivery.

**Inference Request State Machine**

```mermaid
stateDiagram-v2
    [*] --> START: "RequestModelInfer/Stream"
    START --> READ: "OnRead (Data Received)"
    READ --> ISSUED: "TRITONSERVER_ServerInferAsync"
    ISSUED --> WRITEREADY: "InferResponseComplete Callback"
    WRITEREADY --> WRITTEN: "OnWrite (Data Sent)"
    WRITTEN --> COMPLETE: "All Responses Sent"
    COMPLETE --> FINISH: "Cleanup State"
    FINISH --> [*]

    ISSUED --> CANCELLED: "gRPC Notification (Client Cancel)"
    CANCELLED --> FINISH
```

### Key Lifecycle Components:
*   **`Steps`**: An enumeration defining the current progress of the RPC (e.g., `START`, `READ`, `ISSUED`, `WRITEREADY`) [src/grpc/grpc_utils.h:43-76]().
*   **`Process()`**: The core transition function called whenever an event completes in the CQ [src/grpc/infer_handler.cc:538-632]().
*   **`Context`**: For streaming RPCs, a `Context` object tracks the shared state across multiple requests on the same stream, managing response ordering and cancellation [src/grpc/infer_handler.h:709-720]().

Sources: [src/grpc/grpc_utils.h:43-76](), [src/grpc/infer_handler.h:702-774](), [src/grpc/infer_handler.cc:538-632]()

## 3. Unary vs. Streaming Handlers

Triton differentiates between simple unary calls and bidirectional streams to optimize resource usage.

### ModelInferHandler (Unary)
Handles the standard `ModelInfer` RPC. It expects exactly one request and produces exactly one response. It uses `GetNonDecoupledResponse()` to manage the single response object [src/grpc/infer_handler.cc:108-109]().

### ModelStreamInferHandler (Streaming)
Handles `ModelStreamInfer` bidirectional streams. This handler is more complex as it must support:
1.  **Multiple In-flight Requests**: Multiple requests can be sent over one stream before responses return.
2.  **Decoupled Models**: A single request may trigger zero, one, or many responses from the backend [src/grpc/stream_infer_handler.cc:106-108]().

Sources: [src/grpc/infer_handler.cc:96-114](), [src/grpc/stream_infer_handler.cc:110-130]()

## 4. Decoupled Model Support and ResponseQueue

Decoupled models (where the number of responses does not match the number of requests) require a sophisticated buffering mechanism. The `ResponseQueue` class manages this complexity.

**Decoupled Response Data Flow**

```mermaid
graph LR
    subgraph "Triton Backend"
        Compute["Execute Request"]
    end

    subgraph "gRPC ResponseQueue Entity"
        Queue["responses_ (deque)"]
        Pool["reusable_pool_"]
        Alloc["AllocateResponse()"]
        MarkReady["MarkNextResponseComplete()"]
    end

    subgraph "gRPC Stream Writer"
        Writer["ServerAsyncReaderWriter::Write()"]
    end

    Compute -- "Response 1" --> Alloc
    Alloc -- "Create/Reuse" --> Queue
    Compute -- "Final Flag" --> MarkReady
    Queue -- "Pop Ready" --> Writer
    Writer -- "Done" --> Pool
```

*   **`AllocateResponse()`**: Reserves a response object from the `reusable_pool_` or creates a new one [src/grpc/infer_handler.h:166-180]().
*   **`MarkNextResponseComplete()`**: Notifies the queue that a response buffer has been filled by the backend and is ready to be sent to the client [src/grpc/infer_handler.h:198-209]().
*   **`reusable_pool_`**: To minimize allocation overhead, `ModelStreamInferResponse` objects are recycled after the gRPC write completes [src/grpc/infer_handler.h:122-130]().

Sources: [src/grpc/infer_handler.h:109-210](), [src/grpc/stream_infer_handler.cc:61-72]()

## 5. Request Cancellation

The gRPC server monitors for client-side cancellations using `grpc::ServerContext::AsyncNotifyWhenDone`.

*   **Detection**: When a client cancels, a notification is queued in the CQ.
*   **Core Notification**: The handler calls `TRITONSERVER_InferenceRequestCancel` to inform the Triton Core and the backend that the results are no longer needed [src/grpc/infer_handler.h:928-932]().
*   **Synchronization**: The `step_mtx_` recursive mutex ensures that the CQ thread and the Triton Core callback thread (which may be trying to complete the response) do not conflict during cancellation cleanup [src/grpc/stream_infer_handler.cc:148-150]().

Sources: [src/grpc/infer_handler.h:899-950](), [src/grpc/stream_infer_handler.cc:147-166](), [qa/L0_request_cancellation/grpc_cancellation_test.py:95-106]()

## 6. Response Allocation Callbacks

Triton Core uses a callback mechanism to request memory for output tensors. The gRPC server provides these callbacks to write directly into the gRPC response protobufs.

| Callback | Function Name | Purpose |
| :--- | :--- | :--- |
| **Allocation** | `InferResponseAlloc` | Allocates/retrieves a buffer in the response message [src/grpc/infer_handler.cc:96-114](). |
| **Query** | `OutputBufferQuery` | Determines if a specific memory type (e.g., GPU shared memory) is available [src/grpc/infer_handler.cc:118-129](). |
| **Attributes** | `OutputBufferAttributes` | Provides metadata like CUDA IPC handles for shared memory [src/grpc/infer_handler.cc:134-145](). |
| **Start** | `StreamInferResponseStart` | Called for streaming responses to move to the next response object in the queue [src/grpc/stream_infer_handler.cc:61-72](). |

### Shared Memory Optimization
If the request specifies shared memory for an output, `ResponseAllocatorHelper` maps the output directly to that region instead of allocating a new protobuf buffer [src/grpc/infer_handler.cc:110-113]().

Sources: [src/grpc/infer_handler.cc:40-114](), [src/grpc/stream_infer_handler.cc:34-72](), [src/grpc/stream_infer_handler.h:87-99]()

---

# Page: HTTP Server and REST API

# HTTP Server and REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/customization_guide/deploy.md](docs/customization_guide/deploy.md)
- [docs/customization_guide/inference_protocols.md](docs/customization_guide/inference_protocols.md)
- [docs/customization_guide/tritonfrontend.md](docs/customization_guide/tritonfrontend.md)
- [docs/protocol/extension_generate.md](docs/protocol/extension_generate.md)
- [qa/L0_additional_dependency_dirs/test.sh](qa/L0_additional_dependency_dirs/test.sh)
- [qa/L0_data_compression/test.sh](qa/L0_data_compression/test.sh)
- [qa/L0_data_compression/validation.py](qa/L0_data_compression/validation.py)
- [qa/L0_grpc/python_grpc_aio_test.py](qa/L0_grpc/python_grpc_aio_test.py)
- [qa/L0_grpc/test.sh](qa/L0_grpc/test.sh)
- [qa/L0_http/generate_endpoint_test.py](qa/L0_http/generate_endpoint_test.py)
- [qa/L0_http/http_input_size_limit_test.py](qa/L0_http/http_input_size_limit_test.py)
- [qa/L0_http/http_test.py](qa/L0_http/http_test.py)
- [qa/L0_http/test.sh](qa/L0_http/test.sh)
- [qa/L0_python_api/test_kserve.py](qa/L0_python_api/test_kserve.py)
- [qa/L0_python_api/test_model_repository/identity/config.pbtxt](qa/L0_python_api/test_model_repository/identity/config.pbtxt)
- [qa/L0_python_api/testing_utils.py](qa/L0_python_api/testing_utils.py)
- [qa/L0_secure_grpc/test.sh](qa/L0_secure_grpc/test.sh)
- [qa/L0_vertex_ai/test.sh](qa/L0_vertex_ai/test.sh)
- [qa/L0_vertex_ai/vertex_ai_test.py](qa/L0_vertex_ai/vertex_ai_test.py)
- [src/common.cc](src/common.cc)
- [src/common.h](src/common.h)
- [src/data_compressor.h](src/data_compressor.h)
- [src/http_server.cc](src/http_server.cc)
- [src/http_server.h](src/http_server.h)
- [src/python/tritonfrontend/__init__.py](src/python/tritonfrontend/__init__.py)
- [src/python/tritonfrontend/__init__.pyi](src/python/tritonfrontend/__init__.pyi)
- [src/python/tritonfrontend/_api/__init__.py](src/python/tritonfrontend/_api/__init__.py)
- [src/python/tritonfrontend/_api/_error_mapping.py](src/python/tritonfrontend/_api/_error_mapping.py)
- [src/python/tritonfrontend/_api/_kservegrpc.py](src/python/tritonfrontend/_api/_kservegrpc.py)
- [src/python/tritonfrontend/_api/_kservegrpc.pyi](src/python/tritonfrontend/_api/_kservegrpc.pyi)
- [src/python/tritonfrontend/_api/_kservehttp.py](src/python/tritonfrontend/_api/_kservehttp.py)
- [src/python/tritonfrontend/_c/tritonfrontend_pybind.cc](src/python/tritonfrontend/_c/tritonfrontend_pybind.cc)
- [src/test/data_compressor_test.cc](src/test/data_compressor_test.cc)
- [src/vertex_ai_server.cc](src/vertex_ai_server.cc)
- [src/vertex_ai_server.h](src/vertex_ai_server.h)

</details>



This document describes the HTTP server implementation and REST API for Triton Inference Server. The HTTP server provides a RESTful interface for inference requests, model management, health checks, and metrics collection. It is built on the `libevent`/`evhtp` framework and implements the KServe-compatible inference protocol.

## Overview

The HTTP server in Triton is built on the `evhtp` library (a libevent-based HTTP framework) and listens on port 8000 by default. It implements the [KServe community standard inference protocol](https://github.com/kserve/kserve/tree/master/docs/predict-api/v2) with Triton-specific extensions. A separate HTTP server on port 8002 provides Prometheus-compatible metrics.

Key features include:
- **Request Routing**: High-performance routing using `re2` regex patterns.
- **KServe Compatibility**: Full support for KServe V2 Predict protocol.
- **Generate Extension**: Support for LLM-specific `/generate` and `/generate_stream` (SSE) endpoints.
- **Compression**: Support for Gzip and Deflate on-wire compression for requests and responses.
- **Input Size Limits**: Configurable maximum request size to prevent memory exhaustion.
- **Metrics**: Integrated Prometheus endpoint for observability.

**Sources**: [src/http_server.cc:31-49](), [src/http_server.h:79-100](), [docs/customization_guide/inference_protocols.md:37-68]()

## Server Architecture

The HTTP server is structured around a base `HTTPServer` class that manages the `evhtp` lifecycle, with specialized subclasses for the Inference API and Metrics.

```mermaid
graph TB
    subgraph "Code Entity Space"
        HTTPServer["class HTTPServer<br/>(http_server.h)"]
        HTTPAPIServer["class HTTPAPIServer<br/>(http_server.h)"]
        HTTPMetricsServer["class HTTPMetricsServer<br/>(http_server.h)"]
        VertexAiAPIServer["class VertexAiAPIServer<br/>(vertex_ai_server.h)"]
        
        Dispatch["HTTPServer::Dispatch<br/>(Static Callback)"]
        Handle["virtual Handle()<br/>(Request Router)"]
    end

    subgraph "Natural Language Space"
        Base["Base Lifecycle Manager"]
        InferenceAPI["KServe REST API"]
        MetricsAPI["Prometheus Endpoint"]
        VertexAPI["Google Vertex AI API"]
    end

    HTTPServer --- Base
    HTTPAPIServer --- InferenceAPI
    HTTPMetricsServer --- MetricsAPI
    VertexAiAPIServer --- VertexAPI

    HTTPServer <|-- HTTPAPIServer
    HTTPServer <|-- HTTPMetricsServer
    HTTPAPIServer <|-- VertexAiAPIServer

    Dispatch --> Handle
    Handle --> Infer["HandleInfer()"]
    Handle --> ModelMetadata["HandleModelMetadata()"]
    Handle --> Health["HandleServerHealth()"]
```

**Sources**: [src/http_server.h:80-250](), [src/vertex_ai_server.h:32-50](), [src/http_server.cc:101-117]()

### Request Routing via Regex
The server uses `re2::RE2` for efficient request routing. In `HTTPAPIServer`, various regex patterns are defined to match KServe endpoints.

| Route Name | Regex Pattern (Conceptual) | Handler Function |
|------------|----------------------------|------------------|
| `health_regex_` | `/v2/health/(live\|ready)` | `HandleServerHealth` |
| `model_regex_` | `/v2/models/([^/]+)(?:/versions/([^/]+))?(?:/(ready\|infer\|config\|stats\|generate\|generate_stream))?` | `Handle` (Router) |
| `repo_regex_` | `/v2/repository/index` | `HandleRepositoryIndex` |

**Sources**: [src/http_server.h:234-245](), [src/http_server.cc:1113-1160]()

## Inference and Generate Endpoints

Triton supports standard KServe inference and an optimized "Generate" extension specifically for Large Language Models (LLMs).

### The Generate Extension
The `/generate` and `/generate_stream` endpoints simplify LLM interaction by allowing a single JSON object for prompt and parameters, rather than the verbose KServe tensor format.

- **`HandleGenerate`**: Processes unary LLM requests. It maps JSON keys to model inputs and returns a single JSON response. [src/http_server.cc:2028-2100]()
- **`HandleGenerateStream`**: Uses Server-Sent Events (SSE) to stream partial tokens. It sets the `Content-Type` to `text/event-stream`. [src/http_server.cc:2102-2180]()

### Data Flow for Inference
```mermaid
sequenceDiagram
    participant Client
    participant evhtp as evhtp Thread
    participant API as HTTPAPIServer
    participant Core as Triton Core (C API)

    Client->>evhtp: POST /v2/models/{name}/infer
    evhtp->>API: Dispatch() -> Handle()
    API->>API: HandleInfer()
    API->>API: Parse JSON/Binary via EVBuffer
    API->>Core: TRITONSERVER_InferenceRequestNew()
    API->>Core: TRITONSERVER_ServerInferAsync()
    Note right of Core: Backend Execution
    Core-->>API: InferComplete Callback
    API->>API: DataCompressor::Compress() (Optional)
    API->>evhtp: evhtp_send_reply()
    evhtp-->>Client: HTTP 200 OK
```

**Sources**: [src/http_server.cc:1113-1250](), [src/http_server.cc:1380-1450](), [src/data_compressor.h:35-50]()

## Advanced Features

### Data Compression
Triton supports on-wire compression using the `DataCompressor` class. It checks the `Accept-Encoding` header for `gzip` or `deflate`.
- **Logic**: If the response size exceeds a threshold, the server compresses the payload before sending.
- **File**: `src/data_compressor.h`, `src/http_server.cc:152-180`

**Sources**: [src/data_compressor.h:35-60](), [src/http_server.cc:152-180]()

### Input Size Limits
To protect against OOM (Out of Memory) attacks, Triton enforces a maximum request size.
- **Default**: 64 MB (`HTTP_DEFAULT_MAX_INPUT_SIZE`). [src/common.h:61-62]()
- **Configuration**: Adjusted via `--http-max-input-size`.
- **Enforcement**: Checked during request parsing in `HandleInfer` and `HandleGenerate`. If exceeded, the server returns `400 Bad Request`. [qa/L0_http/http_input_size_limit_test.py:48-52]()

**Sources**: [src/common.h:61-62](), [qa/L0_http/http_input_size_limit_test.py:48-60]()

### Prometheus Metrics
The `HTTPMetricsServer` listens (usually on port 8002) for `GET /metrics`. It calls the Triton Core C API `TRITONSERVER_ServerMetrics` to retrieve counters and gauges formatted for Prometheus.

**Sources**: [src/http_server.h:131-158](), [src/http_server.cc:308-378]()

## Implementation Details

### Request Lifecycle Functions
| Function | File:Line | Description |
|----------|-----------|-------------|
| `HTTPServer::Start` | [src/http_server.cc:200-232]() | Initializes `event_base`, binds socket, and starts worker threads. |
| `HTTPServer::Stop` | [src/http_server.cc:234-265]() | Gracefully shuts down by waiting for `conn_cnt_` to hit zero. |
| `HTTPAPIServer::Handle` | [src/http_server.cc:1113-1160]() | The main regex-based router for all inference/metadata requests. |
| `EVBufferAddErrorJson` | [src/http_server.cc:119-137]() | Helper to format Triton errors into standard KServe JSON error responses. |

**Sources**: [src/http_server.cc:119-1160]()

### Error Code Mapping
Triton maps internal `TRITONSERVER_Error` codes to HTTP status codes in `HttpCodeFromError`:
- `TRITONSERVER_ERROR_NOT_FOUND` -> `404`
- `TRITONSERVER_ERROR_UNAVAILABLE` -> `503`
- `TRITONSERVER_ERROR_INVALID_ARG` -> `400`
- `TRITONSERVER_ERROR_INTERNAL` -> `500`

**Sources**: [src/http_server.cc:93-117](), [docs/customization_guide/inference_protocols.md:82-88]()

---

# Page: Shared Memory Management

# Shared Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qa/L0_cuda_shared_memory/cuda_shared_memory_test.py](qa/L0_cuda_shared_memory/cuda_shared_memory_test.py)
- [qa/L0_cuda_shared_memory/test.sh](qa/L0_cuda_shared_memory/test.sh)
- [qa/L0_shared_memory/shared_memory_test.py](qa/L0_shared_memory/shared_memory_test.py)
- [qa/L0_shared_memory/test.sh](qa/L0_shared_memory/test.sh)
- [src/shared_memory_manager.cc](src/shared_memory_manager.cc)
- [src/shared_memory_manager.h](src/shared_memory_manager.h)

</details>



## Purpose and Scope

This document describes Triton Inference Server's shared memory management system, which enables efficient data transfer between clients and the server. The shared memory mechanism avoids copying large input and output tensors by allowing clients and server to access the same physical memory regions. The document covers both system (CPU-based) and CUDA (GPU-based) shared memory implementations, their registration via the `SharedMemoryManager` class, and the Inter-Process Communication (IPC) handle mechanism for CUDA memory.

## Shared Memory Overview

Shared memory in Triton provides significant performance benefits by eliminating data copies during inference requests. Instead of serializing and transferring data through network protocols, clients can place data in shared memory regions that the server can directly access.

```mermaid
flowchart LR
    subgraph "Client Application Space"
        ClientData["Client Data"]
        ClientSHM["Shared Memory Region"]
    end
    
    subgraph "triton::server::SharedMemoryManager"
        ServerSHM["Memory Map (shared_memory_map_)"]
        InferenceEngine["Inference Engine Access"]
    end
    
    ClientData -->|"Write"| ClientSHM
    ClientSHM <-->|"Register/Map"| ServerSHM
    ServerSHM -->|"Direct Access"| InferenceEngine
```

Sources: [src/shared_memory_manager.h:48-50](), [qa/L0_shared_memory/shared_memory_test.py:98-131]()

## Shared Memory Types

Triton supports two types of shared memory, managed through distinct registration paths in `SharedMemoryManager`.

| Type | Description | Memory Location | Platforms | Primary Use Case |
|------|-------------|-----------------|-----------|------------------|
| System Shared Memory | POSIX shared memory (`shm_open`) | CPU memory | Linux (Unsupported on Windows) | CPU-based models and data processing |
| CUDA Shared Memory | CUDA IPC mechanism (`cudaIpcMemHandle_t`) | GPU memory | CUDA-enabled systems | GPU accelerated models and data processing |

Sources: [src/shared_memory_manager.cc:35-43](), [src/shared_memory_manager.cc:122-149](), [src/shared_memory_manager.h:112-125]()

## Architecture

The shared memory subsystem is centered around the `SharedMemoryManager` class, which maintains a registry of all shared memory regions available to the server.

```mermaid
classDiagram
    class SharedMemoryManager {
        +RegisterSystemSharedMemory(name, shm_key, offset, byte_size)
        +RegisterCUDASharedMemory(name, cuda_shm_handle, byte_size, device_id)
        +GetMemoryInfo(name, offset, byte_size, shm_mapped_addr, ...)
        +GetStatus(name, memory_type, shm_status)
        +Unregister(name, memory_type)
        -shared_memory_map_ : std::map
        -mu_ : std::mutex
    }
    
    class SharedMemoryInfo {
        +name_ : string
        +shm_key_ : string
        +offset_ : size_t
        +byte_size_ : size_t
        +shm_fd_ : int
        +mapped_addr_ : void*
        +kind_ : TRITONSERVER_MemoryType
        +device_id_ : int64_t
        +awaiting_unregister_ : bool
    }
    
    class CUDASharedMemoryInfo {
        +cuda_ipc_handle_ : cudaIpcMemHandle_t
    }
    
    SharedMemoryManager "1" --> "*" SharedMemoryInfo : tracks in shared_memory_map_
    SharedMemoryInfo <|-- CUDASharedMemoryInfo : specialized for GPU
```

Sources: [src/shared_memory_manager.h:48-96](), [src/shared_memory_manager.cc:346-350]()

## Shared Memory Lifecycle

### Creation and Registration Flow

Clients must first create the shared memory region on the host or device before informing Triton.

```mermaid
sequenceDiagram
    participant Client
    participant TritonClient as "tritonclient (Python/C++)"
    participant TritonServer as "TRITONSERVER_Server"
    participant SHMManager as "SharedMemoryManager"
    
    Client->>TritonClient: create_shared_memory_region(name, key, size)
    TritonClient->>Client: Return shm_handle
    Client->>TritonClient: set_shared_memory_region(shm_handle, data)
    
    Client->>TritonClient: register_system_shared_memory(name, key, size)
    TritonClient->>TritonServer: HTTP/gRPC: Register System SHM
    TritonServer->>SHMManager: RegisterSystemSharedMemory()
    SHMManager->>SHMManager: shm_open() & mmap()
    SHMManager->>SHMManager: Insert into shared_memory_map_
    SHMManager-->>TritonServer: Return TRITONSERVER_Error (Success)
    TritonServer-->>TritonClient: 200 OK / GRPC_OK
```

Sources: [qa/L0_shared_memory/shared_memory_test.py:98-129](), [src/shared_memory_manager.cc:352-417]()

### Usage for Inference

During inference, the server uses `GetMemoryInfo` to resolve logical shared memory names to physical pointers.

```mermaid
sequenceDiagram
    participant Client
    participant TritonServer as "Triton Core"
    participant SHMManager as "SharedMemoryManager"
    participant Backend as "Model Backend"
    
    Client->>TritonServer: Inference Request (SHM name + offset)
    TritonServer->>SHMManager: GetMemoryInfo(name, offset, size)
    Note over SHMManager: Validates bounds (offset + size <= byte_size_)
    SHMManager-->>TritonServer: Return mapped_addr_ + offset
    
    TritonServer->>Backend: Execute(TRITONBACKEND_Request)
    Backend->>Backend: Read/Write directly to SHM pointer
    TritonServer-->>Client: Inference Response (Success)
```

Sources: [src/shared_memory_manager.cc:456-513](), [src/shared_memory_manager.h:146-149]()

### Unregistration Flow

Triton supports "lazy" unregistration. If a region is currently being accessed by an inference request, it is marked for deletion but not immediately unmapped.

```mermaid
sequenceDiagram
    participant Client
    participant SHMManager as "SharedMemoryManager"
    
    Client->>SHMManager: Unregister(name)
    alt Reference Count > 0
        SHMManager->>SHMManager: awaiting_unregister_ = true
    else Reference Count == 0
        SHMManager->>SHMManager: munmap() / cudaFree()
        SHMManager->>SHMManager: Erase from shared_memory_map_
    end
    SHMManager-->>Client: Return Success
```

Sources: [src/shared_memory_manager.cc:622-678](), [src/shared_memory_manager.h:77-78]()

## Implementation Details

### System Shared Memory (CPU)
The implementation for Linux uses standard POSIX calls. `OpenSharedMemoryRegion` uses `shm_open` [src/shared_memory_manager.cc:135-149](). The server then verifies the size using `fstat` [src/shared_memory_manager.cc:152-174]() and maps it into its own address space using `mmap` [src/shared_memory_manager.cc:197-219]().

### CUDA Shared Memory (GPU)
For GPU memory, Triton utilizes CUDA Inter-Process Communication (IPC). The client provides a `cudaIpcMemHandle_t` [src/shared_memory_manager.h:94](). The server opens this handle using `cudaIpcOpenMemHandle` to get a device pointer [src/shared_memory_manager.cc:259-281](). This allows the backend to perform zero-copy GPU memory operations.

### Reference Counting
To prevent use-after-free scenarios, `GetMemoryInfo` returns a `std::shared_ptr<const SharedMemoryInfo>` [src/shared_memory_manager.h:149](). As long as the server or backend holds this shared pointer, the `SharedMemoryManager` will not destroy the underlying mapping, even if `Unregister` is called [src/shared_memory_manager.cc:680-723]().

## Client-Side API Usage

### System Shared Memory (Python)
```python
# Create and Register
shm_handle = shm.create_shared_memory_region("input_region", "/input_shm", 64)
triton_client.register_system_shared_memory("input_region", "/input_shm", 64)

# Inference
inputs[0].set_shared_memory("input_region", 64)
```
Sources: [qa/L0_shared_memory/shared_memory_test.py:98-119]()

### CUDA Shared Memory (Python)
```python
# Create and Register
shm_handle = cshm.create_shared_memory_region("cuda_region", 64, device_id=0)
triton_client.register_cuda_shared_memory(
    "cuda_region", cshm.get_raw_handle(shm_handle), 0, 64
)
```
Sources: [qa/L0_cuda_shared_memory/cuda_shared_memory_test.py:99-122]()

## Troubleshooting

| Error | Cause | File Reference |
|-------|-------|----------------|
| `TRITONSERVER_ERROR_ALREADY_EXISTS` | Attempting to register a name already in the map. | [src/shared_memory_manager.cc:362-368]() |
| `TRITONSERVER_ERROR_INVALID_ARG` | Offset + byte_size exceeds actual SHM region size. | [src/shared_memory_manager.cc:184-191]() |
| `TRITONSERVER_ERROR_NOT_FOUND` | Requesting info for a region that isn't registered. | [src/shared_memory_manager.cc:467-473]() |
| Windows Unsupported | SHM features are currently stubbed on Windows. | [src/shared_memory_manager.cc:30-43]() |

Sources: [src/shared_memory_manager.cc:30-120](), [src/shared_memory_manager.cc:177-194]()

---

# Page: Storage Backends

# Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qa/L0_storage_S3/test.sh](qa/L0_storage_S3/test.sh)
- [qa/L0_storage_S3_local/mock_s3_service.py](qa/L0_storage_S3_local/mock_s3_service.py)
- [qa/L0_storage_S3_local/test.sh](qa/L0_storage_S3_local/test.sh)
- [qa/L0_storage_azure/test.sh](qa/L0_storage_azure/test.sh)
- [qa/L0_storage_swiftstack/test.sh](qa/L0_storage_swiftstack/test.sh)

</details>



This document describes the storage backends supported by Triton Inference Server, which provide access to model repositories stored in various locations. Triton enables loading models from different storage systems, including local file systems and cloud storage services.

## Overview

Triton Inference Server supports multiple storage backends to provide flexible deployment options for model repositories. These backends allow Triton to load models directly from cloud storage or local file systems without requiring manual downloads or synchronization.

The storage backend is selected automatically based on the URI scheme passed to `--model-repository`. When a cloud URI is detected, Triton localizes (downloads) the model files to a temporary local directory before loading them. This localization directory is cleaned up when the server shuts down.

**Storage backend URI diagram:**

```mermaid
graph LR
    CLI["--model-repository=URI"]
    CLI -->|"no scheme / file path"| LocalFS["LocalFileSystem"]
    CLI -->|"s3://"| S3FS["S3FileSystem"]
    CLI -->|"gs://"| GCSFS["GCSFileSystem"]
    CLI -->|"as://"| AzureFS["AzureFileSystem"]
    S3FS -->|"custom endpoint in URI"| SwiftStack["SwiftStack / MinIO\n(S3-compatible)"]
    S3FS -->|"no custom endpoint"| AWSCloud["AWS S3"]
```

Sources: [qa/L0_storage_S3/test.sh:51-63](), [qa/L0_storage_azure/test.sh:64-72](), [qa/L0_storage_S3_local/test.sh:112-149](), [qa/L0_storage_swiftstack/test.sh:73-84]()

## Supported Storage Types

Triton supports several storage backends, each with its own URI format and authentication mechanisms:

| Storage Type | URI Scheme | Example URI | Authentication Methods |
|---|---|---|---|
| Local File System | (none) | `/path/to/models` | File system permissions |
| Amazon S3 | `s3://` | `s3://bucket-name/path/to/models` | Env vars, `~/.aws/credentials`, session token |
| Google Cloud Storage | `gs://` | `gs://bucket-name/path/to/models` | Service account, application credentials |
| Azure Blob Storage | `as://` | `as://account-name/container-name/path` | Storage account key, SAS token, Managed Identity |
| S3-compatible (e.g., MinIO, SwiftStack) | `s3://` | `s3://hostname:port/bucket-name` | Access key/secret via env vars |
| SwiftStack with explicit HTTPS endpoint | `s3://` | `s3://https://pbss.s8k.io:443/bucket-name` | Access key/secret via env vars |

When connecting to a local or custom S3-compatible endpoint (such as MinIO), the host and port are embedded in the URI directly: `s3://localhost:4572/bucket-name`. For SwiftStack with HTTPS, the full URL including protocol is embedded: `s3://https://endpoint:443/bucket-name`.

Sources: [qa/L0_storage_S3/test.sh:56-63](), [qa/L0_storage_azure/test.sh:64](), [qa/L0_storage_S3_local/test.sh:148-156](), [qa/L0_storage_swiftstack/test.sh:73-77]()

## Storage Backend Architecture

The storage backends provide a consistent filesystem interface regardless of where models are stored. When a cloud URI is used, the backend downloads model files to a temporary local directory (localization) before the model is loaded.

**Localization flow:**

```mermaid
sequenceDiagram
    participant Server as "tritonserver"
    participant FS as "StorageBackend\n(S3/GCS/Azure/Local)"
    participant LocalDir as "Local Temp Directory"
    participant Backend as "Inference Backend"

    Server->>FS: "GetDirectoryContents(uri)"
    FS-->>Server: "file listing"
    Server->>FS: "LocalizeDirectory(uri, local_path)"
    FS->>LocalDir: "download model files"
    LocalDir-->>FS: "done"
    FS-->>Server: "local_path"
    Server->>Backend: "LoadModel(local_path)"
    Backend-->>Server: "model ready"
    Note over Server,LocalDir: "On shutdown: DestroyLocalizedDirectory(local_path)"
```

**Storage backend interface and implementations:**

```mermaid
classDiagram
    class StorageBackend {
        <<interface>>
        +LocalizeDirectory(uri, local_path)
        +DestroyLocalizedDirectory(local_path)
        +FileExists(path) bool
        +IsDirectory(path) bool
        +GetDirectoryContents(path) list
        +GetDirectorySubdirs(path) list
        +GetDirectoryFiles(path) list
        +ReadTextFile(path) string
    }

    class LocalFileSystem {
        +LocalizeDirectory(uri, local_path)
        +DestroyLocalizedDirectory(local_path)
        +FileExists(path) bool
    }

    class S3FileSystem {
        +LocalizeDirectory(uri, local_path)
        +DestroyLocalizedDirectory(local_path)
        +FileExists(path) bool
        -ParseUri(uri) endpoint_bucket_prefix
    }

    class GCSFileSystem {
        +LocalizeDirectory(uri, local_path)
        +DestroyLocalizedDirectory(local_path)
        +FileExists(path) bool
    }

    class AzureFileSystem {
        +LocalizeDirectory(uri, local_path)
        +DestroyLocalizedDirectory(local_path)
        +FileExists(path) bool
    }

    StorageBackend <|.. LocalFileSystem
    StorageBackend <|.. S3FileSystem
    StorageBackend <|.. GCSFileSystem
    StorageBackend <|.. AzureFileSystem
```

Sources: [qa/L0_storage_S3/test.sh:298-334](), [qa/L0_storage_azure/test.sh:173-209](), [qa/L0_storage_S3_local/test.sh:112-187]()

## Configuration and Authentication

### Local File System

Local file system paths can be absolute. Example:

```
tritonserver --model-repository=/path/to/models
```

### Amazon S3

S3 authentication is resolved in priority order:

| Priority | Method | Variables / Files |
|---|---|---|
| 1 (highest) | Environment variables | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION` |
| 2 | AWS CLI config files | `~/.aws/credentials`, `~/.aws/config` |
| — | Temporary credentials | `AWS_SESSION_TOKEN` (used alongside access key/secret) |

The test suite in [qa/L0_storage_S3/test.sh:87-250]() explicitly validates all three scenarios: env-only, env overriding config-file, and config-file-only.

Standard AWS S3:
```
tritonserver --model-repository=s3://bucket-name/path/to/models
```

S3-compatible with custom endpoint (MinIO, local testing):
```
tritonserver --model-repository=s3://localhost:4572/bucket-name
```

SwiftStack with HTTPS endpoint embedded in URI:
```
tritonserver --model-repository=s3://https://pbss.s8k.io:443/bucket-name
```

The SwiftStack test in [qa/L0_storage_swiftstack/test.sh:52-76]() configures the `awscli_plugin_endpoint` plugin in `~/.aws/config` to route standard AWS CLI calls through the Swiftstack HTTPS endpoint, while Triton's own S3 client reads the embedded endpoint directly from the URI.

### Google Cloud Storage

GCS uses the `gs://` scheme. Credentials are typically provided via the application default credentials mechanism or a service account key file.

```
tritonserver --model-repository=gs://bucket-name/path/to/models
```

### Azure Blob Storage

Azure supports multiple authentication methods, configured via environment variables:

| Variable | Purpose |
|---|---|
| `AZURE_STORAGE_ACCOUNT` | Storage account name (required) |
| `AZURE_STORAGE_KEY` | Shared key authentication |
| `AZURE_STORAGE_SAS` | Shared Access Signature token (alternative to key) |
| `AZURE_STORAGE_AUTH_TYPE` | Set to `managed_identity` for MSI authentication |

```
tritonserver --model-repository=as://account-name/container-name/path/to/models
```

The test at [qa/L0_storage_azure/test.sh:144-173]() validates shared key access. Managed Identity authentication is tested at [qa/L0_storage_azure/test.sh:179-206]() by setting `AZURE_STORAGE_AUTH_TYPE="managed_identity"`.

Sources: [qa/L0_storage_S3/test.sh:87-250](), [qa/L0_storage_S3_local/test.sh:112-187](), [qa/L0_storage_swiftstack/test.sh:52-76](), [qa/L0_storage_azure/test.sh:42-185]()

## Model Repository Localization

When using cloud storage backends, Triton downloads the model repository to a local temporary directory before loading models. This process is called "localization." The local files are removed automatically when the server shuts down.

### Custom Localization Directory

Each cloud backend reads an environment variable to override the default temp location:

| Backend | Environment Variable |
|---|---|
| Amazon S3 | `TRITON_AWS_MOUNT_DIRECTORY` |
| Azure Blob Storage | `TRITON_AZURE_MOUNT_DIRECTORY` |
| Google Cloud Storage | `TRITON_GCS_MOUNT_DIRECTORY` |

When set, Triton copies model files into that directory. On shutdown, the directory is cleared. The tests verify both that the directory is non-empty while the server is running and that it is emptied after the server stops:

- S3 localization test: [qa/L0_storage_S3/test.sh:298-334]()
- Azure localization test: [qa/L0_storage_azure/test.sh:173-209]()

Sources: [qa/L0_storage_S3/test.sh:298-334](), [qa/L0_storage_azure/test.sh:173-209]()

## Common Features Across Storage Backends

### Model Control Modes

All storage backends support Triton's three model control modes. These are described in detail in section 4.3 (Model Lifecycle).

| Mode flag | Behavior |
|---|---|
| `--model-control-mode=none` (default) | Models are loaded at startup from the repository |
| `--model-control-mode=poll` | Triton periodically re-scans the repository for new/changed/removed models |
| `--model-control-mode=explicit` | Models are loaded/unloaded only via API calls (`/v2/repository/models/{name}/load`) |

The S3 test suite exercises polling mode at [qa/L0_storage_S3/test.sh:262-295](). Local S3 testing with polling is performed in [qa/L0_storage_S3_local/test.sh:190-221](), where a new model version is synced to MinIO and detected by the server.

### Multi-Repository Support

Multiple `--model-repository` flags can be specified, mixing local paths and cloud URIs:

```
tritonserver \
  --model-repository=s3://localhost:4572/bucket1 \
  --model-repository=s3://localhost:4572/bucket2 \
  --model-control-mode=explicit
```

This is tested in [qa/L0_storage_S3_local/test.sh:276-321](), where two separate MinIO buckets are used as distinct repositories.

Sources: [qa/L0_storage_S3/test.sh:262-295](), [qa/L0_storage_S3_local/test.sh:190-321](), [qa/L0_storage_azure/test.sh:212-238]()

## S3 Client HTTP/2 Behavior

Triton's S3 client is configured to not advertise HTTP/2 (h2c) upgrade support. Some S3-compatible endpoints behave incorrectly when a client requests HTTP/2 negotiation.

This is verified by the `MockS3Service` class in [qa/L0_storage_S3_local/mock_s3_service.py](), which starts an HTTP/1.1 server and checks that no incoming request contains `Connection: Upgrade`, `Upgrade: h2c`, or `HTTP2-Settings` headers [qa/L0_storage_S3_local/mock_s3_service.py:48-59](). The test in [qa/L0_storage_S3_local/test.sh:357-378]() starts Triton pointed at the mock service and asserts `TEST PASSED` is printed when the mock exits cleanly.

Sources: [qa/L0_storage_S3_local/mock_s3_service.py:34-93](), [qa/L0_storage_S3_local/test.sh:357-378]()

## Error Handling

When authentication fails or storage is unreachable, Triton fails to start and logs a message:

```
Unable to create S3 filesystem client. Check account credentials. Exception: '' Message: 'No response body.'
```

This is tested for both AWS S3 ([qa/L0_storage_S3/test.sh:432-452]()) and local MinIO ([qa/L0_storage_S3_local/test.sh:322-343]()). In both cases, the server is expected to exit non-zero rather than start successfully.

Sources: [qa/L0_storage_S3/test.sh:432-452](), [qa/L0_storage_S3_local/test.sh:322-343]()

---

# Page: SageMaker and Vertex AI Integration

# SageMaker and Vertex AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/sagemaker/serve](docker/sagemaker/serve)
- [docs/customization_guide/deploy.md](docs/customization_guide/deploy.md)
- [docs/customization_guide/inference_protocols.md](docs/customization_guide/inference_protocols.md)
- [qa/L0_additional_dependency_dirs/test.sh](qa/L0_additional_dependency_dirs/test.sh)
- [qa/L0_http/http_request_many_chunks.py](qa/L0_http/http_request_many_chunks.py)
- [qa/L0_sagemaker/sagemaker_generate_stream_test.py](qa/L0_sagemaker/sagemaker_generate_stream_test.py)
- [qa/L0_sagemaker/sagemaker_generate_test.py](qa/L0_sagemaker/sagemaker_generate_test.py)
- [qa/L0_sagemaker/sagemaker_multi_model_test.py](qa/L0_sagemaker/sagemaker_multi_model_test.py)
- [qa/L0_sagemaker/sagemaker_request_many_chunks.py](qa/L0_sagemaker/sagemaker_request_many_chunks.py)
- [qa/L0_sagemaker/sagemaker_test.py](qa/L0_sagemaker/sagemaker_test.py)
- [qa/L0_sagemaker/test.sh](qa/L0_sagemaker/test.sh)
- [qa/L0_vertex_ai/test.sh](qa/L0_vertex_ai/test.sh)
- [qa/L0_vertex_ai/vertex_ai_test.py](qa/L0_vertex_ai/vertex_ai_test.py)
- [qa/python_models/generate_models/mock_llm/1/model.py](qa/python_models/generate_models/mock_llm/1/model.py)
- [qa/python_models/generate_models/mock_llm/config.pbtxt](qa/python_models/generate_models/mock_llm/config.pbtxt)
- [src/sagemaker_server.cc](src/sagemaker_server.cc)
- [src/sagemaker_server.h](src/sagemaker_server.h)
- [src/vertex_ai_server.cc](src/vertex_ai_server.cc)
- [src/vertex_ai_server.h](src/vertex_ai_server.h)

</details>



## Purpose and Scope

This page describes the two managed cloud inference frontends that Triton provides as alternatives to the standard KServe HTTP and gRPC endpoints: the **SageMaker API server** and the **Vertex AI API server**. Both are implemented as subclasses of `HTTPAPIServer` and are compiled in only when their respective build flags are enabled.

This page covers the HTTP endpoint mappings, request routing logic, Multi-Model Endpoint (MME) lifecycle, binary data framing, OOM error handling, configuration options, and the `serve` startup script. For the standard KServe HTTP server that most clients use, see page [3.3](). For gRPC, see page [3.2](). For model loading mechanics that MME relies on, see page [4.3]().

---

## Class Architecture

Both platform servers extend `HTTPAPIServer` and override its `Handle()` method to implement platform-specific routing.

**Diagram: Class Hierarchy for Platform API Servers**

```mermaid
classDiagram
    direction TB
    class HTTPServer ["HTTPServer (http_server.h)"] {
        +Start()
        +Stop()
        #Handle(req)*
    }
    class HTTPAPIServer ["HTTPAPIServer (http_server.h)"] {
        +HandleInfer(req, model, version)
        +HandleGenerate(req, model, version, streaming)
        +HandleServerHealth(req, mode)
        #GetRequestCompressionType(req)*
        #GetResponseCompressionType(req)*
        #CreateInferRequest(req, triton_req)*
        #GetInferenceHeaderLength(req, len, out)*
    }
    class SagemakerAPIServer ["SagemakerAPIServer (sagemaker_server.h)"] {
        -ping_regex_
        -invocations_regex_
        -models_regex_
        -model_name_
        -inference_type_
        -sagemaker_models_list_
        -models_list_mutex_
        +Handle(req)
        +Create(...)
        -SageMakerMMELoadModel(req, parse_map)
        -SageMakerMMEUnloadModel(req, model_name)
        -SageMakerMMEHandleInfer(req, model, version)
        -SageMakerMMEListModel(req)
        -SageMakerMMEGetModel(req, model_name)
        -SageMakerMMECheckOOMError(err)
    }
    class VertexAiAPIServer ["VertexAiAPIServer (vertex_ai_server.h)"] {
        -default_model_
        +Handle(req)
        +Create(...)
    }
    class InferRequestClass ["InferRequestClass (http_server.h)"] {
        +InferRequestComplete(...)
        +InferResponseComplete(...)
        +FinalizeResponse(response)
    }
    class SagemakeInferRequestClass ["SagemakeInferRequestClass (sagemaker_server.h)"] {
        +InferResponseComplete(response, flags, userp)
        +SetResponseHeader(has_binary, header_len)
    }
    HTTPServer <|-- HTTPAPIServer
    HTTPAPIServer <|-- SagemakerAPIServer
    HTTPAPIServer <|-- VertexAiAPIServer
    InferRequestClass <|-- SagemakeInferRequestClass
    SagemakerAPIServer ..> SagemakeInferRequestClass : "creates via CreateInferRequest()"
```

Sources: [src/sagemaker_server.h:42-183](), [src/vertex_ai_server.h:33-82](), [src/sagemaker_server.cc:127-143]()

---

## Build-time Guards

Both servers are conditionally compiled and started only when the corresponding preprocessor flag is set.

| Server | Compile Flag | Start Function (main.cc) | Global Instance |
|---|---|---|---|
| `SagemakerAPIServer` | `TRITON_ENABLE_SAGEMAKER` | `StartSagemakerService()` | `g_sagemaker_service` |
| `VertexAiAPIServer` | `TRITON_ENABLE_VERTEX_AI` | `StartVertexAiService()` | `g_vertex_ai_service` |

Sources: [src/sagemaker_server.cc:1-25](), [src/vertex_ai_server.cc:1-25]()

---

## SageMaker Integration

### Endpoint Routing

`SagemakerAPIServer::Handle()` matches incoming requests against three compiled RE2 patterns and dispatches accordingly.

| Regex Field | Pattern | HTTP Methods | Handler |
|---|---|---|---|
| `ping_regex_` | `/ping` | GET | `HandleServerHealth(req, ping_mode_)` |
| `invocations_regex_` | `/invocations` | POST | `HandleInfer` / `HandleGenerate` (based on `inference_type_`) |
| `models_regex_` | `/models(?:/)?([^/]+)?(/invoke)?` | GET, POST, DELETE | MME dispatch |

Sources: [src/sagemaker_server.h:84-87](), [src/sagemaker_server.cc:144-247]()

**Diagram: SagemakerAPIServer::Handle() Routing Logic**

```mermaid
flowchart TD
    A["evhtp_request_t* req"] --> B{"ping_regex_\n/ping"}
    B -->|"match"| C["HandleServerHealth(req, ping_mode_)"]
    B -->|"no match"| D{"invocations_regex_\n/invocations"}
    D -->|"match"| E{"inference_type_"}
    E -->|"\"infer\""| F["HandleInfer(req, model_name_, version_str_)"]
    E -->|"\"generate\""| G["HandleGenerate(req, model_name_, version_str_, false)"]
    E -->|"\"generate_stream\""| H["HandleGenerate(req, model_name_, version_str_, true)"]
    D -->|"no match"| I{"models_regex_\n/models/..."}
    I -->|"GET /models"| J["SageMakerMMEListModel(req)"]
    I -->|"GET /models/name"| K["SageMakerMMEGetModel(req, name)"]
    I -->|"POST /models (action empty)"| L["ParseSageMakerRequest + SageMakerMMELoadModel(req, parse_map)"]
    I -->|"POST /models/name/invoke"| M{"model in\nsagemaker_models_list_?"}
    M -->|"yes"| N["SageMakerMMEHandleInfer(req, target_model, version_str_)"]
    M -->|"no"| O["evhtp_send_reply 404"]
    I -->|"DELETE /models/name"| P["SageMakerMMEUnloadModel(req, name)"]
    I -->|"no match"| Q["evhtp_send_reply EVHTP_RES_BADREQ"]
```

Sources: [src/sagemaker_server.cc:144-247]()

### Binary Data Format

SageMaker uses a custom MIME type to mix a JSON header with a binary tensor payload in a single request body. The MIME type string and the size of the JSON header are communicated through `Content-Type`.

- **MIME type prefix**: `application/vnd.sagemaker-triton.binary+json;json-header-size=N`
- The suffix `N` is the byte length of the JSON inference header that precedes the raw binary tensor data.
- `GetInferenceHeaderLength()` parses the `Content-Type` header to extract `N`. [src/sagemaker_server.cc:77-124]()
- `SagemakeInferRequestClass::SetResponseHeader()` writes this header back in the response when binary data is present. [src/sagemaker_server.cc:127-141]()

The constant `binary_mime_type_` is defined as:
`"application/vnd.sagemaker-triton.binary+json;json-header-size="` [src/sagemaker_server.cc:73-74]()

### Inference Type Selection (`/invocations`)

The environment variable `SAGEMAKER_TRITON_INFERENCE_TYPE` controls how the `/invocations` endpoint delegates to the underlying `HTTPAPIServer` handlers. [src/sagemaker_server.h:94-95]()

| `SAGEMAKER_TRITON_INFERENCE_TYPE` | Target Handler | Use Case |
|---|---|---|
| `"infer"` (default) | `HandleInfer()` | Standard KServe inference |
| `"generate"` | `HandleGenerate(..., false)` | Non-streaming LLM generation |
| `"generate_stream"` | `HandleGenerate(..., true)` | Streaming LLM generation (SSE) |

Sources: [src/sagemaker_server.cc:154-174]()

### Multi-Model Endpoint (MME)

In MME mode, SageMaker dynamically loads and unloads models. `SagemakerAPIServer` maintains the set of currently loaded models in `sagemaker_models_list_`. [src/sagemaker_server.h:173]()

**Diagram: MME Load / Invoke / Unload Sequence**

```mermaid
sequenceDiagram
    participant SM as "SageMaker Platform"
    participant H as "SagemakerAPIServer"
    participant T as "TRITONSERVER_Server"

    SM->>H: "POST /models {model_name, url}"
    H->>H: "ParseSageMakerRequest(req, parse_map, \"load\")"
    H->>T: "TRITONSERVER_ServerLoadModel(model_name)"
    T-->>H: "load result"
    alt "OOM error"
        H->>H: "SageMakerMMEHandleOOMError(req, err)"
        H-->>SM: "HTTP 507"
    else "success"
        H->>H: "sagemaker_models_list_[name] = url"
        H-->>SM: "HTTP 200"
    end

    SM->>H: "POST /models/name/invoke"
    H->>H: "SageMakerMMEHandleInfer(req, target_model, version_str_)"
    T-->>H: "SagemakeInferRequestClass::InferResponseComplete()"
    H-->>SM: "HTTP 200 or 507"

    SM->>H: "DELETE /models/name"
    H->>T: "TRITONSERVER_ServerUnloadModel(model_name)"
    H->>H: "Poll until UNAVAILABLE"
    H->>H: "sagemaker_models_list_.erase(name)"
    H-->>SM: "HTTP 200"
```

Sources: [src/sagemaker_server.cc:168-244](), [src/sagemaker_server.h:104-124]()

#### OOM Error Handling

`SageMakerMMECheckOOMError()` inspects a `TRITONSERVER_Error*` to determine whether it represents an out-of-memory condition. [src/sagemaker_server.cc:381-393]()
When detected during model load, `SageMakerMMEHandleOOMError()` sends HTTP 507 (Insufficient Storage), signaling SageMaker to select a different instance. [src/sagemaker_server.cc:396-401]()

### Data Compression

The SageMaker server overrides `GetRequestCompressionType()` and `GetResponseCompressionType()` to return `DataCompressor::Type::IDENTITY`. Compression is not currently defined in the SageMaker protocol.

Sources: [src/sagemaker_server.h:144-151]()

---

## Vertex AI Integration

`VertexAiAPIServer` implements the Vertex AI Online Prediction protocol. It supports a default model name and optional redirection via custom headers.

### Routing and Redirection

Vertex AI requests are routed to `HandleServerHealth()` or `HandleInfer()`. [src/vertex_ai_server.cc:113-125]()
A custom header `X-Vertex-Ai-Triton-Redirect` can be used to redirect requests to specific Triton endpoints like `/metrics` or `/v2/models/stats`. [src/vertex_ai_server.cc:121-154]()

### Binary Data Format

Similar to SageMaker, Vertex AI uses a custom MIME type for binary data:
`application/vnd.vertex-ai-triton.binary+json;json-header-size=` [src/vertex_ai_server.cc:34-35]()
`GetInferenceHeaderLength()` parses this to handle raw binary tensor data. [src/vertex_ai_server.cc:58-105]()

Sources: [src/vertex_ai_server.h:33-82](), [src/vertex_ai_server.cc:108-185]()

---

## The `serve` Script

The `docker/sagemaker/serve` script is the entry point for SageMaker containers. It configures the server based on environment variables.

| Variable | Description |
|---|---|
| `SAGEMAKER_MULTI_MODEL` | Set to `true` for MME mode. [docker/sagemaker/serve:49-50]() |
| `SAGEMAKER_TRITON_PING_MODE` | Default is `ready` for single model, `live` for MME. [docker/sagemaker/serve:30-36]() |
| `SAGEMAKER_BIND_TO_PORT` | Port to bind the SageMaker server. [docker/sagemaker/serve:70-72]() |
| `SAGEMAKER_TRITON_INFERENCE_TYPE` | Selection between `infer`, `generate`, or `generate_stream`. [docker/sagemaker/serve:144-150]() |

Sources: [docker/sagemaker/serve:1-153]()

---

## Testing

Comprehensive tests are provided for both integrations:
- **SageMaker**: `qa/L0_sagemaker/test.sh` runs unit tests covering ping, inference, MME load/unload, and LLM generate endpoints. [qa/L0_sagemaker/test.sh:57-64]()
- **Vertex AI**: `qa/L0_vertex_ai/test.sh` verifies health checks, prediction routes, and endpoint redirection. [qa/L0_vertex_ai/test.sh:129-211]()

Sources: [qa/L0_sagemaker/sagemaker_test.py:43-115](), [qa/L0_sagemaker/sagemaker_multi_model_test.py:44-206](), [qa/L0_vertex_ai/vertex_ai_test.py:42-156]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/getting_started/quickstart.md](docs/getting_started/quickstart.md)
- [docs/protocol/extension_logging.md](docs/protocol/extension_logging.md)
- [docs/user_guide/architecture.md](docs/user_guide/architecture.md)
- [docs/user_guide/debugging_guide.md](docs/user_guide/debugging_guide.md)
- [docs/user_guide/faq.md](docs/user_guide/faq.md)
- [docs/user_guide/jetson.md](docs/user_guide/jetson.md)
- [docs/user_guide/model_analyzer.md](docs/user_guide/model_analyzer.md)
- [docs/user_guide/model_configuration.md](docs/user_guide/model_configuration.md)
- [docs/user_guide/model_management.md](docs/user_guide/model_management.md)
- [docs/user_guide/model_repository.md](docs/user_guide/model_repository.md)
- [docs/user_guide/optimization.md](docs/user_guide/optimization.md)
- [docs/user_guide/perf_analyzer.md](docs/user_guide/perf_analyzer.md)
- [qa/L0_logging/log_format_test.py](qa/L0_logging/log_format_test.py)
- [qa/L0_logging/logging_endpoint_test.py](qa/L0_logging/logging_endpoint_test.py)
- [qa/L0_logging/test.sh](qa/L0_logging/test.sh)
- [qa/L0_model_update/instance_update_test.py](qa/L0_model_update/instance_update_test.py)
- [qa/L0_model_update/test.sh](qa/L0_model_update/test.sh)
- [qa/python_models/model_init_del/config.pbtxt](qa/python_models/model_init_del/config.pbtxt)
- [qa/python_models/model_init_del/model.py](qa/python_models/model_init_del/model.py)
- [qa/python_models/model_init_del/util.py](qa/python_models/model_init_del/util.py)

</details>



The Triton Inference Server provides a comprehensive model management system that controls how models are organized, configured, loaded, and served. This document serves as a high-level landing page for model repository structure, configuration options, and lifecycle management.

## Model Repository

Triton serves models from one or more model repositories specified at startup via the `--model-repository` flag [docs/user_guide/model_repository.md:33-39](). These repositories can reside on local file systems or cloud storage (Google Cloud Storage, Amazon S3, Azure Storage) [docs/user_guide/model_repository.md:90-91]().

### Repository Layout
The repository follows a strict directory structure where each model has its own subdirectory containing a configuration file and versioned subdirectories for the model artifacts [docs/user_guide/model_repository.md:47-72]().

```mermaid
graph TD
    subgraph "Model Repository Structure [Local or Cloud]"
        ModelRepo["Model Repository Root"]
        ModelA["model_name_A/"]
        ModelB["model_name_B/"]
        
        ConfigA["config.pbtxt"]
        Version1["1/"]
        Version2["2/"]
        Artifact["model.onnx / model.pt / etc."]
        
        ModelRepo --> ModelA
        ModelRepo --> ModelB
        ModelA --> ConfigA
        ModelA --> Version1
        ModelA --> Version2
        Version1 --> Artifact
    end
```

For details on directory conventions and cloud URI usage, see [Model Repository](#4.1).

Sources: [docs/user_guide/model_repository.md:47-72](), [docs/user_guide/model_repository.md:90-108]()

## Model Configuration

Each model must have a configuration (typically `config.pbtxt`) specified as a `ModelConfig` protobuf [docs/user_guide/model_configuration.md:33-34](). This file defines the backend, input/output tensors, and scheduling policies.

### Key Configuration Fields
*   **Platform/Backend**: Specifies the execution engine (e.g., `tensorrt_plan`, `onnxruntime_onnx`, `python`) [docs/user_guide/model_configuration.md:41-47]().
*   **Max Batch Size**: The maximum batching Triton can exploit for the model [docs/user_guide/model_configuration.md:87-91]().
*   **Instance Group**: Defines how many execution instances to create and on which device (CPU/GPU) [docs/README.md:98-102]().
*   **Scheduling**: Options for `dynamic_batching`, `sequence_batching`, or `ensemble_scheduling` [docs/user_guide/optimization.md:91-103]().

Triton can also "autofill" missing configuration for certain backends (TensorRT and ONNX) by inspecting the model files [docs/user_guide/model_configuration.md:35-37]().

For details on all `config.pbtxt` fields and backend-specific behaviors, see [Model Configuration](#4.2).

Sources: [docs/user_guide/model_configuration.md:33-94](), [docs/user_guide/optimization.md:91-103]()

## Model Lifecycle

The model lifecycle refers to how models are loaded, transitioned to a `READY` state, and eventually unloaded. Triton operates in one of three **Model Control Modes** [docs/user_guide/model_management.md:31-33]():

| Mode | Description | Command-line Flag |
| :--- | :--- | :--- |
| `NONE` | Loads all models at startup; ignores repository changes. | `--model-control-mode=none` |
| `POLL` | Periodically scans the repository for changes to load/unload models. | `--model-control-mode=poll` |
| `EXPLICIT` | Models are only loaded/unloaded via explicit API calls. | `--model-control-mode=explicit` |

### Lifecycle State Machine
Triton ensures graceful transitions, allowing in-flight requests to complete before a model version is fully unloaded [docs/user_guide/model_management.md:108-109]().

```mermaid
stateDiagram-v2
    [*] --> LOADING: Server Start / API Load
    LOADING --> READY: Success
    LOADING --> UNAVAILABLE: Failure
    READY --> UNLOADING: API Unload / Repo Change
    UNLOADING --> [*]: In-flight Requests Complete
    UNAVAILABLE --> LOADING: Retry Load
```

For details on version policies, graceful shutdown, and the Model Control API, see [Model Lifecycle](#4.3).

Sources: [docs/user_guide/model_management.md:31-123](), [qa/L0_model_update/instance_update_test.py:129-154]()

## System Interactions

Model management bridges the high-level user intent (defined in `config.pbtxt`) with the low-level C++ core and backend implementations.

```mermaid
flowchart LR
    subgraph "Natural Language / User Space"
        User["User / Admin"]
        Repo["Model Repository"]
    end

    subgraph "Code Entity Space (Triton Core)"
        Server["TRITONSERVER_Server"]
        ModelRepoManager["ModelRepositoryManager"]
        Backend["TRITONBACKEND_Backend"]
    end

    User -- "Sets Mode" --> Server
    Repo -- "Scanned by" --> ModelRepoManager
    ModelRepoManager -- "Calls" --> Backend
    
    style User stroke-dasharray: 5 5
    style Repo stroke-dasharray: 5 5
```

Sources: [docs/user_guide/architecture.md:31-44](), [docs/user_guide/model_management.md:31-33]()

---

# Page: Model Repository

# Model Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/aws/Chart.yaml](deploy/aws/Chart.yaml)
- [deploy/aws/README.md](deploy/aws/README.md)
- [deploy/aws/dashboard.json](deploy/aws/dashboard.json)
- [deploy/aws/templates/_helpers.tpl](deploy/aws/templates/_helpers.tpl)
- [deploy/aws/templates/deployment.yaml](deploy/aws/templates/deployment.yaml)
- [deploy/aws/templates/secrets.yaml](deploy/aws/templates/secrets.yaml)
- [deploy/aws/templates/service.yaml](deploy/aws/templates/service.yaml)
- [deploy/gcp/Chart.yaml](deploy/gcp/Chart.yaml)
- [deploy/gcp/README.md](deploy/gcp/README.md)
- [deploy/gcp/templates/deployment.yaml](deploy/gcp/templates/deployment.yaml)
- [docs/README.md](docs/README.md)
- [docs/getting_started/quickstart.md](docs/getting_started/quickstart.md)
- [docs/protocol/extension_model_repository.md](docs/protocol/extension_model_repository.md)
- [docs/user_guide/architecture.md](docs/user_guide/architecture.md)
- [docs/user_guide/debugging_guide.md](docs/user_guide/debugging_guide.md)
- [docs/user_guide/faq.md](docs/user_guide/faq.md)
- [docs/user_guide/jetson.md](docs/user_guide/jetson.md)
- [docs/user_guide/model_analyzer.md](docs/user_guide/model_analyzer.md)
- [docs/user_guide/model_configuration.md](docs/user_guide/model_configuration.md)
- [docs/user_guide/model_repository.md](docs/user_guide/model_repository.md)
- [docs/user_guide/optimization.md](docs/user_guide/optimization.md)
- [docs/user_guide/perf_analyzer.md](docs/user_guide/perf_analyzer.md)
- [qa/L0_triton_repo_agent/models/chain_relocation/config.pbtxt](qa/L0_triton_repo_agent/models/chain_relocation/config.pbtxt)
- [qa/L0_triton_repo_agent/models/relocation_sanity_check/config.pbtxt](qa/L0_triton_repo_agent/models/relocation_sanity_check/config.pbtxt)
- [qa/L0_triton_repo_agent/test.sh](qa/L0_triton_repo_agent/test.sh)
- [src/test/repoagent/relocation_repoagent/CMakeLists.txt](src/test/repoagent/relocation_repoagent/CMakeLists.txt)
- [src/test/repoagent/relocation_repoagent/cmake/TritonRelocationRepoAgentConfig.cmake.in](src/test/repoagent/relocation_repoagent/cmake/TritonRelocationRepoAgentConfig.cmake.in)
- [src/test/repoagent/relocation_repoagent/src/libtritonrepoagent_relocation.ldscript](src/test/repoagent/relocation_repoagent/src/libtritonrepoagent_relocation.ldscript)
- [src/test/repoagent/relocation_repoagent/src/relocation.cc](src/test/repoagent/relocation_repoagent/src/relocation.cc)

</details>



## Purpose and Scope

The Model Repository is the filesystem-based structure where Triton Inference Server discovers, organizes, and loads machine learning models. It defines the directory layout, file organization, version management, and storage backend configuration that enables Triton to serve models from local or remote storage locations.

This page covers the physical organization and storage aspects of models. For configuration file format and parameters, see [Model Configuration](4.2). For model loading/unloading behavior and control modes, see [Model Lifecycle](4.3).

---

## Repository Directory Structure

### Standard Layout

Triton serves models from one or more model repositories specified at startup using the `--model-repository` option [[docs/user_guide/model_repository.md:33-38]()] [[docs/user_guide/architecture.md:31-33]()]. The directories and files must follow a required layout [[docs/user_guide/model_repository.md:40-40]()]:

```
<model-repository-path>/
  <model-name>/
    [config.pbtxt]                # Model configuration (ModelConfig protobuf)
    [<output-labels-file> ...]    # Optional label files
    [configs]/                    # Optional custom configuration directory
      [<custom-config-file> ...]
    <version>/                    # Numeric version directory (e.g., 1)
      <model-definition-file>     # Backend-specific model (e.g., model.onnx)
    <version>/
      <model-definition-file>
    ...
```

**Key Components:**
- **Model Directory**: The `<model-name>` sub-directory contains all information for a specific model. If the `name` property is omitted in `config.pbtxt`, it defaults to this directory name [[docs/user_guide/model_repository.md:72-76]()].
- **Configuration**: The `config.pbtxt` file is typically required, though some backends support [Auto-Generated Configuration](4.2) [[docs/user_guide/model_repository.md:76-79]()].
- **Version Sub-directories**: Each model must have at least one numeric sub-directory representing a version [[docs/user_guide/model_repository.md:83-84]()].

**Sources:** [[docs/user_guide/model_repository.md:33-88]()], [[docs/user_guide/architecture.md:31-33]()]

### Version Directory Conventions

Triton enforces strict rules for version directory names to ensure proper identification:

| Directory Name | Status | Reason |
|----------------|--------|--------|
| `1`, `2`, `10` | **Valid** | Positive integers representing model versions. |
| `01`, `002`    | **Ignored** | Sub-directories with leading zeros are not considered version directories [[docs/user_guide/model_repository.md:164-165]()]. |
| `abc`, `v1`    | **Ignored** | Non-numeric names are ignored [[docs/user_guide/model_repository.md:162-163]()]. |

The server's [Version Policy](4.3) determines which of these valid versions are actually loaded into memory (e.g., `Latest`, `All`, or a specific `List`) [[docs/README.md:95-96]()].

**Sources:** [[docs/user_guide/model_repository.md:157-166]()], [[docs/README.md:95-96]()]

---

## Model Repository Locations

Triton can access models from local file paths or various cloud storage providers [[docs/user_guide/model_repository.md:88-91]()].

### Local File System
For locally accessible file systems, an absolute path must be provided [[docs/user_guide/model_repository.md:94-98]()]:
```bash
$ tritonserver --model-repository=/path/to/model/repository
```

### Cloud Storage Integration
Triton uses a filesystem abstraction layer to treat cloud URIs as repository roots. By default, Triton localizes remote models to a temporary folder [[docs/user_guide/model_repository.md:128-129]()].

#### Google Cloud Storage (GCS)
- **URI Prefix**: `gs://` [[docs/user_guide/model_repository.md:104-108]()]
- **Credentials**: Fetched via `GOOGLE_APPLICATION_CREDENTIALS` env var, attached service accounts, or anonymous access [[docs/user_guide/model_repository.md:110-122]()].
- **Localization**: Controlled via `TRITON_GCS_MOUNT_DIRECTORY` [[docs/user_guide/model_repository.md:129-131]()].

#### Amazon S3
- **URI Prefix**: `s3://` [[docs/user_guide/model_repository.md:139-143]()]
- **Credentials**: Fetched via `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION`, or standard AWS config files/IAM roles [[docs/user_guide/model_repository.md:145-154]()].

#### Azure Storage
- **URI Prefix**: `as://` [[docs/user_guide/model_repository.md:161-161]()] (Note: Documentation references `as://` as the prefix for Azure Storage).

**Sources:** [[docs/user_guide/model_repository.md:88-154]()], [[deploy/gcp/README.md:102-114]()], [[deploy/aws/README.md:109-121]()]

---

## Multiple Model Repositories

Triton can serve models from multiple repositories simultaneously by specifying the `--model-repository` flag multiple times [[docs/user_guide/model_repository.md:38-39]()].

### Code Entity Interaction: Repository Management
The server core manages these repositories and maps them to internal model objects.

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["CLI Command"]
        Repos["Model Repositories"]
        Storage["Cloud/Local Storage"]
    end

    subgraph "Code Entity Space"
        Main["main.cc (Entry Point)"]
        ServerObj["TRITONSERVER_Server (Server Instance)"]
        ModelRepoManager["ModelRepositoryManager (Internal)"]
        FileSystem["FileSystem Abstraction"]
    end

    CLI -- "--model-repository" --> Main
    Main -- "Initialize" --> ServerObj
    ServerObj -- "Manage" --> ModelRepoManager
    ModelRepoManager -- "Scan/List" --> FileSystem
    FileSystem -- "Read" --> Storage
    Repos -- "Mapped to" --> ModelRepoManager
```

**Sources:** [[docs/user_guide/model_repository.md:33-45]()], [[docs/user_guide/architecture.md:31-44]()]

---

## Implementation Detail: Model Discovery

When the server starts or when a repository is polled, Triton performs a recursive scan to identify valid model structures.

### Discovery Flow
1. **Repository Scan**: Iterate through sub-directories in the root path.
2. **Model Identification**: Each sub-directory is treated as a potential model.
3. **Configuration Check**: Look for `config.pbtxt`. If missing, attempt [Auto-Generated Configuration](4.2) [[docs/user_guide/model_configuration.md:33-35]()].
4. **Version Validation**: Identify sub-directories that are purely numeric and non-zero [[docs/user_guide/model_repository.md:157-166]()].
5. **Backend Mapping**: Match the model to its required backend (e.g., TensorRT, PyTorch) [[docs/user_guide/model_repository.md:84-87]()].

### Code Entity Mapping: Discovery and Loading
The following diagram bridges the high-level discovery process to the C API and internal logic.

```mermaid
graph LR
    subgraph "Process"
        Discovery["Discovery"]
        Config["Configuration"]
        Load["Loading"]
    end

    subgraph "Code Entities"
        TRITONSERVER_ServerIndex["TRITONSERVER_ServerIndex (API)"]
        ModelConfig["ModelConfig (Protobuf)"]
        BackendAPI["TRITONBACKEND_ModelInitialize (Backend API)"]
    end

    Discovery -- "Returns Index" --> TRITONSERVER_ServerIndex
    Config -- "Parsed into" --> ModelConfig
    Load -- "Triggers" --> BackendAPI
```

**Sources:** [[docs/protocol/extension_model_repository.md:59-101]()], [[docs/user_guide/model_repository.md:72-87]()], [[docs/user_guide/architecture.md:46-50]()]

---

## Summary of Repository Operations

| Operation | Description | API Endpoint (REST) |
|-----------|-------------|----------------------|
| **Index** | Returns information about every model available in the repository, including state (READY, UNAVAILABLE) [[docs/protocol/extension_model_repository.md:61-64]()]. | `POST v2/repository/index` |
| **Load** | Requests that a model be loaded or reloaded into Triton [[docs/protocol/extension_model_repository.md:116-118]()]. | `POST v2/repository/models/${MODEL_NAME}/load` |
| **Unload** | Requests that a model be unloaded from the server [[docs/protocol/extension_model_repository.md:200-201]()]. | `POST v2/repository/models/${MODEL_NAME}/unload` |

**Sources:** [[docs/protocol/extension_model_repository.md:48-57]()]

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/getting_started/quickstart.md](docs/getting_started/quickstart.md)
- [docs/user_guide/architecture.md](docs/user_guide/architecture.md)
- [docs/user_guide/debugging_guide.md](docs/user_guide/debugging_guide.md)
- [docs/user_guide/faq.md](docs/user_guide/faq.md)
- [docs/user_guide/jetson.md](docs/user_guide/jetson.md)
- [docs/user_guide/model_analyzer.md](docs/user_guide/model_analyzer.md)
- [docs/user_guide/model_configuration.md](docs/user_guide/model_configuration.md)
- [docs/user_guide/model_repository.md](docs/user_guide/model_repository.md)
- [docs/user_guide/optimization.md](docs/user_guide/optimization.md)
- [docs/user_guide/perf_analyzer.md](docs/user_guide/perf_analyzer.md)
- [qa/L0_backend_config/test.sh](qa/L0_backend_config/test.sh)
- [qa/L0_model_config/autofill_noplatform/common/no_version/expected](qa/L0_model_config/autofill_noplatform/common/no_version/expected)
- [qa/L0_model_config/autofill_noplatform/custom/no_delimiter/config.pbtxt](qa/L0_model_config/autofill_noplatform/custom/no_delimiter/config.pbtxt)
- [qa/L0_model_config/autofill_noplatform/custom/no_delimiter/expected](qa/L0_model_config/autofill_noplatform/custom/no_delimiter/expected)
- [qa/L0_model_config/autofill_noplatform/custom/unknown_backend.unknown/config.pbtxt](qa/L0_model_config/autofill_noplatform/custom/unknown_backend.unknown/config.pbtxt)
- [qa/L0_model_config/autofill_noplatform/custom/unknown_backend.unknown/expected](qa/L0_model_config/autofill_noplatform/custom/unknown_backend.unknown/expected)
- [qa/L0_model_config/autofill_noplatform/onnx/bad_input_dims/expected](qa/L0_model_config/autofill_noplatform/onnx/bad_input_dims/expected)
- [qa/L0_model_config/autofill_noplatform/onnx/bad_output_dims/expected](qa/L0_model_config/autofill_noplatform/onnx/bad_output_dims/expected)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_dynamic_shapes_max/expected](qa/L0_model_config/autofill_noplatform/tensorrt/bad_dynamic_shapes_max/expected)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_dynamic_shapes_min/expected](qa/L0_model_config/autofill_noplatform/tensorrt/bad_dynamic_shapes_min/expected)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_dims/expected](qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_dims/expected)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_type/expected](qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_type/expected)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_output_dims/expected](qa/L0_model_config/autofill_noplatform/tensorrt/bad_output_dims/expected)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_output_type/expected](qa/L0_model_config/autofill_noplatform/tensorrt/bad_output_type/expected)
- [qa/L0_model_config/autofill_noplatform_success/custom/empty_config.identity/config.pbtxt](qa/L0_model_config/autofill_noplatform_success/custom/empty_config.identity/config.pbtxt)
- [qa/L0_model_config/autofill_noplatform_success/custom/empty_config.identity/expected](qa/L0_model_config/autofill_noplatform_success/custom/empty_config.identity/expected)
- [qa/L0_model_config/autofill_noplatform_success/custom/no_backend.identity/config.pbtxt](qa/L0_model_config/autofill_noplatform_success/custom/no_backend.identity/config.pbtxt)
- [qa/L0_model_config/autofill_noplatform_success/custom/no_backend.identity/expected](qa/L0_model_config/autofill_noplatform_success/custom/no_backend.identity/expected)
- [qa/L0_model_config/autofill_noplatform_success/tensorrt/empty_config_variable/config.pbtxt](qa/L0_model_config/autofill_noplatform_success/tensorrt/empty_config_variable/config.pbtxt)
- [qa/L0_model_config/autofill_noplatform_success/tensorrt/empty_config_variable/expected](qa/L0_model_config/autofill_noplatform_success/tensorrt/empty_config_variable/expected)
- [qa/L0_model_config/autofill_noplatform_success/tensorrt/hint_for_no_batch/config.pbtxt](qa/L0_model_config/autofill_noplatform_success/tensorrt/hint_for_no_batch/config.pbtxt)
- [qa/L0_model_config/autofill_noplatform_success/tensorrt/hint_for_no_batch/expected](qa/L0_model_config/autofill_noplatform_success/tensorrt/hint_for_no_batch/expected)
- [qa/L0_model_config/autofill_noplatform_success/tensorrt/multi_prof_max_bs/config.pbtxt](qa/L0_model_config/autofill_noplatform_success/tensorrt/multi_prof_max_bs/config.pbtxt)
- [qa/L0_model_config/autofill_noplatform_success/tensorrt/multi_prof_max_bs/expected](qa/L0_model_config/autofill_noplatform_success/tensorrt/multi_prof_max_bs/expected)
- [qa/L0_model_config/autofill_noplatform_success/tensorrt/no_config_variable/expected](qa/L0_model_config/autofill_noplatform_success/tensorrt/no_config_variable/expected)
- [qa/L0_model_config/autofill_noplatform_success/tensorrt/no_name_platform_variable/config.pbtxt](qa/L0_model_config/autofill_noplatform_success/tensorrt/no_name_platform_variable/config.pbtxt)
- [qa/L0_model_config/autofill_noplatform_success/tensorrt/no_name_platform_variable/expected](qa/L0_model_config/autofill_noplatform_success/tensorrt/no_name_platform_variable/expected)

</details>



Each model loaded by Triton Inference Server is governed by a `config.pbtxt` file written in Protocol Buffers text format. This file specifies the model's backend, I/O tensor shapes and types, batching strategy, instance placement, warmup behavior, caching, and more.

For information about the model repository directory layout and version conventions, see page [4.1]().

## Configuration File Structure

Each model directory contains a `config.pbtxt` file at its root alongside version subdirectories that hold the actual model artifact files.

**Top-level config.pbtxt field reference:**

| Field | Protobuf Type | Description |
|-------|--------------|-------------|
| `name` | `string` | Model name; if omitted, defaults to directory name [docs/user_guide/model_configuration.md:72-74]() |
| `platform` | `string` | Backend platform string (e.g., `tensorrt_plan`, `onnxruntime_onnx`) [docs/user_guide/model_configuration.md:47-47]() |
| `backend` | `string` | Backend name (e.g., `python`, `onnxruntime`); alternative to `platform` [docs/user_guide/model_configuration.md:75-75]() |
| `max_batch_size` | `int32` | Maximum batch size; `0` disables batching [docs/user_guide/model_configuration.md:93-93]() |
| `input` | repeated `ModelInput` | Input tensor specifications [docs/user_guide/model_configuration.md:49-60]() |
| `output` | repeated `ModelOutput` | Output tensor specifications [docs/user_guide/model_configuration.md:61-67]() |
| `instance_group` | repeated `ModelInstanceGroup` | Execution instance placement and count [docs/user_guide/model_configuration.md:98-102]() |
| `dynamic_batching` | `ModelDynamicBatching` | Dynamic batching policy [docs/user_guide/optimization.md:102-102]() |
| `sequence_batching` | `ModelSequenceBatching` | Stateful/sequence batching policy |
| `ensemble_scheduling` | `ModelEnsembleScheduling` | Ensemble pipeline step definitions |
| `model_warmup` | repeated `ModelWarmup` | Requests to run during model load for warmup |
| `response_cache` | `ModelResponseCache` | Per-model response cache opt-in |
| `optimization` | `ModelOptimizationPolicy` | Execution accelerators, pinned memory, CUDA graphs [docs/user_guide/optimization.md:147-153]() |
| `model_transaction_policy` | `ModelTransactionPolicy` | Whether the model uses decoupled (streaming) transactions [docs/user_guide/model_configuration.md:79-86]() |

**Config.pbtxt and code entity map:**

```mermaid
graph TD
    subgraph "Disk Layout [docs/user_guide/model_repository.md:50-72]"
        ModelDir["model_directory/"]
        ConfigFile["config.pbtxt"]
        VersionDir["1/"]
        ModelArtifact["model.onnx / model.plan / model.py / ..."]
        ModelDir --> ConfigFile
        ModelDir --> VersionDir
        VersionDir --> ModelArtifact
    end

    subgraph "config.pbtxt Top-level Fields [docs/user_guide/model_configuration.md:39-105]"
        name["name"]
        platform["platform / backend"]
        max_batch_size["max_batch_size"]
        input["input[ ]"]
        output["output[ ]"]
        instance_group["instance_group[ ]"]
        dynamic_batching["dynamic_batching { }"]
        model_transaction_policy["model_transaction_policy { }"]
    end

    ConfigFile -.-> name
    ConfigFile -.-> platform
    ConfigFile -.-> max_batch_size
    ConfigFile -.-> input
    ConfigFile -.-> output
    ConfigFile -.-> instance_group
    ConfigFile -.-> dynamic_batching
    ConfigFile -.-> model_transaction_policy
```

Sources: [docs/user_guide/model_configuration.md:39-105](), [docs/user_guide/model_repository.md:50-72]()

## Essential Configuration Parameters

### Basic Parameters

A minimal configuration requires `platform` (or `backend`), `max_batch_size`, and I/O definitions [docs/user_guide/model_configuration.md:41-44]().

| Parameter | Example Values | Notes |
|-----------|---------------|-------|
| `name` | `"resnet50"` | Optional; must match directory name if provided [docs/user_guide/model_configuration.md:72-74]() |
| `platform` | `"tensorrt_plan"` | Legacy identifier for built-in backends [docs/user_guide/model_configuration.md:47-47]() |
| `backend` | `"python"` | Preferred for custom backends [docs/user_guide/model_configuration.md:75-75]() |
| `max_batch_size` | `8` | Enables Triton's batchers if > 0 [docs/user_guide/model_configuration.md:89-91]() |

### Input and Output Specifications

Each tensor must specify a `name`, `data_type`, and `dims` [docs/user_guide/model_configuration.md:98-98]().

```
input [
  {
    name: "input0"
    data_type: TYPE_FP32
    dims: [ 16 ]
  }
]
```

**Special Backend Conventions:**
* **PyTorch:** Due to lack of metadata, inputs must often follow naming like `<name>__<index>` or match `forward` function arguments [docs/user_guide/model_configuration.md:103-112]().
* **Dictionary Support:** PyTorch supports a single input of type "Dictionary of Tensors" [docs/user_guide/model_configuration.md:118-121]().

### Instance Groups

Instance groups allow multiple copies (instances) of a model to run concurrently on CPU or specific GPUs [docs/user_guide/optimization.md:149-153]().

```
instance_group [
  {
    count: 2
    kind: KIND_GPU
    gpus: [ 0 ]
  }
]
```

### Dynamic Batching

The dynamic batcher combines individual requests into a larger batch to improve throughput [docs/user_guide/optimization.md:93-95]().

```
dynamic_batching {
  preferred_batch_size: [ 4, 8 ]
  max_queue_delay_microseconds: 100
}
```

Enabling `dynamic_batching {}` can significantly increase inferences per second (e.g., from 73 to 272 in benchmarks) [docs/user_guide/optimization.md:113-126]().

Sources: [docs/user_guide/model_configuration.md:41-121](), [docs/user_guide/optimization.md:93-153]()

## Configuration Resolution and Autofill

Triton can automatically generate or complete a `config.pbtxt` by inspecting model artifacts. This is controlled by the `--disable-auto-complete-config` (or legacy `--strict-model-config`) flag [qa/L0_model_config/test.sh:71-71]().

**Configuration resolution pipeline:**

```mermaid
flowchart TD
    Start["Model loading begins"]
    CheckConfig{"config.pbtxt\npresent?"}
    AutocompleteFlag{"--disable-auto-complete-config\nor --strict-model-config=true?"}
    BackendAutofill["Backend autofill\n(backend reads model artifact,\npopulates missing fields)"]
    UseProvided["Use config.pbtxt as-is\n(strict validation)"]
    MergeConfig["Merge provided config.pbtxt\nwith autofilled values"]
    BackendDefaults["Apply --backend-config\nglobal defaults\n(e.g., default-max-batch-size)"]
    FinalConfig["Final ModelConfig\npassed to backend instance"]

    Start --> CheckConfig
    CheckConfig --> AutocompleteFlag
    AutocompleteFlag -->|"disabled"| UseProvided
    AutocompleteFlag -->|"enabled (default)"| BackendAutofill
    BackendAutofill --> MergeConfig
    UseProvided --> BackendDefaults
    MergeConfig --> BackendDefaults
    BackendDefaults --> FinalConfig
```

**Autofill Behavior:**
* **TensorRT/ONNX:** Can fully generate configuration if missing [docs/README.md:88-88]().
* **Validation:** If `max_batch_size > 0`, Triton expects an implicit batch dimension. Mismatched dimensions (e.g., model expects `[-1, 16]` but config implies `[-1, 7]`) will cause a load error [qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_dims/expected:1-1]().

Sources: [qa/L0_model_config/test.sh:71-71](), [docs/README.md:88-88](), [qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_dims/expected:1-1]()

## Backend Configuration (`--backend-config`)

The `--backend-config` argument provides global or backend-specific settings used during initialization.

### Syntax and Resolution

```bash
# Global setting
--backend-config=default-max-batch-size=5

# Backend-specific override
--backend-config=onnxruntime,default-max-batch-size=8
```

**Backend Configuration Logic:**

```mermaid
flowchart LR
    subgraph "CLI Arguments"
        GlobalCLI["--backend-config=key=value"]
        BackendCLI["--backend-config=backend,key=value"]
    end

    subgraph "Backend Model [qa/L0_backend_config/test.sh:31-31]"
        Log["backend_model.cc:503\nAdding default backend config setting"]
        Resolve["Resolve key/value map"]
    end

    GlobalCLI --> Resolve
    BackendCLI --> Resolve
    Resolve --> Log
```

| Key | Description |
|-----|-------------|
| `default-max-batch-size` | Sets the default `max_batch_size` during autofill (default is 4) [qa/L0_backend_config/test.sh:31-31](). |

If a setting is overwritten, Triton logs: `"Found overwritten default setting"` [qa/L0_backend_config/test.sh:131-131]().

Sources: [qa/L0_backend_config/test.sh:31-131]()

## Optimization and Transaction Policies

### Decoupled Models
The `model_transaction_policy { decoupled: true }` setting allows a model to send zero, one, or multiple responses for a single request, potentially out of order [docs/user_guide/model_configuration.md:81-86]().

### Response Caching
Enabling `response_cache { enable: true }` allows Triton to skip backend execution if the same request (hash) has been seen recently.

### Warmup
`model_warmup` allows specifying synthetic requests that Triton will run immediately after loading the model but before marking it "Ready", ensuring the framework (e.g., TensorRT) has initialized its internal kernels and buffers.

Sources: [docs/user_guide/model_configuration.md:81-86](), [docs/user_guide/optimization.md:147-153]()

---

# Page: Model Lifecycle

# Model Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/protocol/extension_logging.md](docs/protocol/extension_logging.md)
- [docs/user_guide/model_management.md](docs/user_guide/model_management.md)
- [qa/L0_backend_python/ensemble/test.sh](qa/L0_backend_python/ensemble/test.sh)
- [qa/L0_backend_python/lifecycle/lifecycle_test.py](qa/L0_backend_python/lifecycle/lifecycle_test.py)
- [qa/L0_backend_python/lifecycle/test.sh](qa/L0_backend_python/lifecycle/test.sh)
- [qa/L0_backend_python/model_control/model_control_test.py](qa/L0_backend_python/model_control/model_control_test.py)
- [qa/L0_backend_python/model_control/test.sh](qa/L0_backend_python/model_control/test.sh)
- [qa/L0_backend_python/restart/test.sh](qa/L0_backend_python/restart/test.sh)
- [qa/L0_config_json/max_priority_level.pbtxt](qa/L0_config_json/max_priority_level.pbtxt)
- [qa/L0_config_json/test.sh](qa/L0_config_json/test.sh)
- [qa/L0_lifecycle/lifecycle_test.py](qa/L0_lifecycle/lifecycle_test.py)
- [qa/L0_lifecycle/test.sh](qa/L0_lifecycle/test.sh)
- [qa/L0_logging/log_format_test.py](qa/L0_logging/log_format_test.py)
- [qa/L0_logging/logging_endpoint_test.py](qa/L0_logging/logging_endpoint_test.py)
- [qa/L0_logging/test.sh](qa/L0_logging/test.sh)
- [qa/L0_model_queue/model_queue_test.py](qa/L0_model_queue/model_queue_test.py)
- [qa/L0_model_queue/test.sh](qa/L0_model_queue/test.sh)
- [qa/L0_model_update/instance_update_test.py](qa/L0_model_update/instance_update_test.py)
- [qa/L0_model_update/test.sh](qa/L0_model_update/test.sh)
- [qa/L0_server_status/server_status_test.py](qa/L0_server_status/server_status_test.py)
- [qa/L0_server_status/test.sh](qa/L0_server_status/test.sh)
- [qa/python_models/decoupled_grpc_error/config.pbtxt](qa/python_models/decoupled_grpc_error/config.pbtxt)
- [qa/python_models/decoupled_grpc_error/model.py](qa/python_models/decoupled_grpc_error/model.py)
- [qa/python_models/model_init_del/config.pbtxt](qa/python_models/model_init_del/config.pbtxt)
- [qa/python_models/model_init_del/model.py](qa/python_models/model_init_del/model.py)
- [qa/python_models/model_init_del/util.py](qa/python_models/model_init_del/util.py)
- [qa/python_models/simple_identity_fp32/config.pbtxt](qa/python_models/simple_identity_fp32/config.pbtxt)
- [src/command_line_parser.cc](src/command_line_parser.cc)
- [src/command_line_parser.h](src/command_line_parser.h)
- [src/main.cc](src/main.cc)

</details>



This page documents how Triton manages the lifecycle of models from loading to unloading, including the different control modes, state transitions, and APIs for dynamic model management. For information about model repository structure and organization, see page 4.1. For details about model configuration files, see page 4.2.

## Overview

Triton provides three model control modes that determine how models are loaded, unloaded, and managed during server runtime:

| Mode | `--model-control-mode` value | Dynamic Loading | Dynamic Unloading | API Control |
|------|------------------------------|-----------------|-------------------|-------------|
| NONE | `none` | No | No | No |
| POLL | `poll` | Yes (filesystem) | Yes (filesystem) | No |
| EXPLICIT | `explicit` | Yes | Yes | Yes |

The server mode is configured using the `--model-control-mode` command-line argument, parsed in `command_line_parser.cc` [src/command_line_parser.cc:52-88](). Related parameters are stored in the `TritonServerParameters` struct [src/command_line_parser.h:111-169]().

The following diagram maps key server arguments and API routes to their functional roles:

**Control Mode Arguments and API Endpoints**
```mermaid
graph LR
    subgraph "Server_Arguments"
        A["--model-control-mode"]
        B["--repository-poll-secs"]
        C["--load-model"]
        D["--strict-readiness"]
        E["--exit-on-error"]
        F["--model-load-gpu-limit"]
        G["--model-load-thread-count"]
    end
    subgraph "TRITONSERVER_ModelControlMode"
        NONE["TRITONSERVER_MODEL_CONTROL_NONE"]
        POLL["TRITONSERVER_MODEL_CONTROL_POLL"]
        EXPLICIT["TRITONSERVER_MODEL_CONTROL_EXPLICIT"]
    end
    subgraph "KServe_API_Routes"
        R1["POST /v2/repository/models/{name}/load"]
        R2["POST /v2/repository/models/{name}/unload"]
        R3["POST /v2/repository/index"]
        R4["GET /v2/models/{name}/ready"]
    end
    A -->|"none"| NONE
    A -->|"poll"| POLL
    A -->|"explicit"| EXPLICIT
    B --> POLL
    C --> EXPLICIT
    EXPLICIT --> R1
    EXPLICIT --> R2
    EXPLICIT --> R3
    R4 --> NONE
    R4 --> POLL
    R4 --> EXPLICIT
```

Sources: [src/command_line_parser.h:131-136](), [docs/user_guide/model_management.md:31-33](), [qa/L0_lifecycle/test.sh:78-86]()

## Model Control Modes

### NONE Mode

In `NONE` mode, Triton attempts to load all models in the repository at startup. Models that fail to load are marked `UNAVAILABLE` [docs/user_guide/model_management.md:37-38]().

```bash
tritonserver --model-repository=/models --model-control-mode=none
```

**Characteristics:**
- Changes to the repository while running are ignored [docs/user_guide/model_management.md:40-41]().
- Model control protocol requests return an error [docs/user_guide/model_management.md:41-42]().
- This is the default model control mode [docs/user_guide/model_management.md:45]().

Sources: [docs/user_guide/model_management.md:35-49](), [qa/L0_lifecycle/lifecycle_test.py:752-846]()

### POLL Mode

In `POLL` mode, Triton periodically scans the model repository filesystem for changes [docs/user_guide/model_management.md:102-107]().

```bash
tritonserver --model-repository=/models \
             --model-control-mode=poll \
             --repository-poll-secs=15
```

**Automatic Actions:**
- **Model Added/Removed**: Detected via directory presence [docs/user_guide/model_management.md:129-131]().
- **Reloading**: If a reload succeeds, the new instance replaces the old without loss of availability [docs/user_guide/model_management.md:109-110]().
- **Failure**: If a reload fails, the existing model remains loaded [docs/user_guide/model_management.md:108]().

Sources: [docs/user_guide/model_management.md:102-131](), [src/command_line_parser.h:134](), [qa/L0_lifecycle/test.sh:587-613]()

### EXPLICIT Mode

In `EXPLICIT` mode, no models are loaded at startup unless specified via `--load-model` [docs/user_guide/model_management.md:52-57]().

```bash
tritonserver --model-repository=/models --model-control-mode=explicit --load-model=*
```

**API Operations:**
- Models are managed via the model control protocol [docs/user_guide/model_management.md:60-61]().
- Loading an already loaded model requires an explicit unload first, or a reload call [docs/user_guide/model_management.md:62]().

Sources: [docs/user_guide/model_management.md:50-65](), [qa/L0_lifecycle/lifecycle_test.py:1419-1603]()

## Model State and Transitions

The server tracks model versions through several states. These are exposed via the `TRITONSERVER_ServerModelIndex` API [qa/L0_lifecycle/lifecycle_test.py:1810-1983]().

| State | Description |
|-------|-------------|
| `READY` | Model is loaded and can handle inference requests [qa/L0_lifecycle/lifecycle_test.py:73-74](). |
| `UNAVAILABLE` | Model is not loaded or failed to load [docs/user_guide/model_management.md:38](). |
| `LOADING/UNLOADING` | Transient states during lifecycle operations. |

### Lifecycle Implementation Flow

The following diagram bridges the high-level lifecycle to internal components and test entities:

**Model Management Data Flow**
```mermaid
graph TD
    subgraph "Frontend_Layer"
        HTTP["HTTP_Server"]
        GRPC["GRPC_Server"]
    end
    subgraph "Core_Layer"
        TS["TRITONSERVER_Server"]
        MM["ModelRepositoryManager"]
    end
    subgraph "Backend_Layer"
        PB["Python_Backend"]
        TRT["TensorRT_Backend"]
    end

    HTTP -->|Load/Unload| TS
    GRPC -->|Load/Unload| TS
    TS --> MM
    MM -->|Initialize| PB
    MM -->|Initialize| TRT
    
    subgraph "Lifecycle_Events"
        Init["initialize()"]
        Exec["execute()"]
        Fini["finalize()"]
    end
    
    PB --> Init
    PB --> Exec
    PB --> Fini
```

Sources: [src/main.cc:107-153](), [qa/L0_backend_python/lifecycle/lifecycle_test.py:59-63](), [qa/L0_backend_python/lifecycle/test.sh:116-120]()

## Loading and Unloading Implementation

### Model Loading and Initialization
When a model is loaded (e.g., via `client.load_model()`), the backend's initialization logic is triggered. In the Python backend, this corresponds to the `initialize` function [qa/L0_backend_python/lifecycle/test.sh:116-120]().

- **Initialization Errors**: If a model's initialization fails (e.g., a script error), Triton captures the error and marks the model as unavailable [qa/L0_backend_python/lifecycle/test.sh:134-140]().
- **Instance Updates**: Triton supports updating the number of model instances dynamically without a full model reload in certain configurations [qa/L0_model_update/instance_update_test.py:129-155]().

### Graceful Shutdown and Unloading
Triton ensures that in-flight requests are completed before a model is fully unloaded or the server shuts down [qa/L0_backend_python/lifecycle/lifecycle_test.py:129-166]().

1. **Stop Accepting**: The server stops accepting new requests for the model.
2. **Drain In-flight**: Existing requests continue to process.
3. **Finalization**: Once idle, the backend `finalize` function is called [qa/L0_backend_python/lifecycle/test.sh:147-151]().
4. **Cleanup**: Resources like shared memory are released [qa/L0_backend_python/lifecycle/test.sh:103-109]().

Sources: [qa/L0_backend_python/lifecycle/lifecycle_test.py:129-166](), [qa/L0_backend_python/lifecycle/test.sh:103-109](), [qa/L0_model_update/instance_update_test.py:156-163]()

## Model Repository Index API

The index API provides a snapshot of the models available in the repository and their current status [qa/L0_server_status/test.sh:96]().

**Index Response Fields:**
- `name`: The model name.
- `version`: The specific version of the model.
- `state`: Current lifecycle state (e.g., `READY`, `UNAVAILABLE`).
- `reason`: Error message if the model is in a failed state.

Sources: [qa/L0_server_status/server_status_test.py:71-91](), [qa/L0_server_status/test.sh:96]()

## Summary of Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--model-control-mode` | `none` | Controls how models are loaded/unloaded [src/command_line_parser.h:131](). |
| `--repository-poll-secs` | `15` | Interval for POLL mode scans [src/command_line_parser.h:134](). |
| `--load-model` | N/A | Specific models to load in EXPLICIT mode [src/command_line_parser.h:132](). |
| `--model-load-thread-count` | `4` | Threads used for concurrent model loading [src/command_line_parser.h:136](). |
| `--exit-timeout-secs` | `30` | Time to wait for in-flight requests during shutdown [src/command_line_parser.h:116](). |

Sources: [src/command_line_parser.h:111-169](), [docs/user_guide/model_management.md:31-131]()

---

# Page: Inference Pipeline

# Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user_guide/response_cache.md](docs/user_guide/response_cache.md)
- [qa/L0_batcher/batcher_test.py](qa/L0_batcher/batcher_test.py)
- [qa/L0_batcher/test.sh](qa/L0_batcher/test.sh)
- [qa/L0_infer/infer_test.py](qa/L0_infer/infer_test.py)
- [qa/L0_infer/test.sh](qa/L0_infer/test.sh)
- [qa/L0_model_config/test.sh](qa/L0_model_config/test.sh)
- [qa/L0_response_cache/generate_random_data.py](qa/L0_response_cache/generate_random_data.py)
- [qa/L0_response_cache/models/decoupled_cache/config.pbtxt](qa/L0_response_cache/models/decoupled_cache/config.pbtxt)
- [qa/L0_response_cache/models/identity_cache/config.pbtxt](qa/L0_response_cache/models/identity_cache/config.pbtxt)
- [qa/L0_response_cache/test.sh](qa/L0_response_cache/test.sh)
- [qa/L0_sequence_batcher/sequence_batcher_test.py](qa/L0_sequence_batcher/sequence_batcher_test.py)
- [qa/L0_sequence_batcher/test.sh](qa/L0_sequence_batcher/test.sh)
- [qa/L0_trt_shape_tensors/test.sh](qa/L0_trt_shape_tensors/test.sh)
- [qa/L0_trt_shape_tensors/trt_shape_tensor_test.py](qa/L0_trt_shape_tensors/trt_shape_tensor_test.py)
- [qa/common/infer_util.py](qa/common/infer_util.py)
- [qa/common/sequence_util.py](qa/common/sequence_util.py)
- [qa/common/shm_util.py](qa/common/shm_util.py)
- [qa/common/util.sh](qa/common/util.sh)

</details>



## Purpose and Scope

This page provides a deep dive into how inference requests are processed, scheduled, and executed through Triton Inference Server. It covers the complete lifecycle of an inference request from the moment it arrives at a protocol endpoint (HTTP or gRPC) until the response is returned to the client.

This page focuses on the overall architecture and flow of the inference pipeline. For detailed information on specific components, see:
- [Request Processing Flow](#5.1) — Detailed request lifecycle, parsing, and validation.
- [Dynamic Batching](#5.2) — How requests are batched dynamically for throughput optimization.
- [Sequence Batching](#5.3) — Handling stateful sequence models.
- [Response Caching](#5.4) — Caching mechanisms for repeated requests.

Related pages:
- For protocol-specific implementation details, see [HTTP Server and REST API](#3.3) and [gRPC Server](#3.2).
- For backend execution details, see [Backend Architecture](#6.1).
- For memory management patterns, see [Shared Memory Management](#3.4).

---

## High-Level Pipeline Architecture

The inference pipeline in Triton follows a multi-stage architecture that processes requests from protocol endpoints through scheduling, backend execution, and response generation.

```mermaid
graph TB
    subgraph "Protocol Layer"
        HTTP["HTTP Server<br/>evhtp_request_t<br/>[src/http_server.cc]"]
        GRPC["gRPC Server<br/>ModelInferRequest<br/>[qa/common/infer_util.py]"]
    end
    
    subgraph "Request Processing"
        Parse["Request Parsing<br/>Input/Output specs"]
        Validate["Request Validation<br/>Model lookup<br/>Schema validation"]
        IRCreate["TRITONSERVER_InferenceRequest<br/>Creation"]
    end
    
    subgraph "Scheduling Layer"
        Scheduler["Request Scheduler"]
        DynBatch["Dynamic Batcher<br/>preferred_batch_size<br/>max_queue_delay"]
        SeqBatch["Sequence Batcher<br/>Control inputs<br/>Correlation ID"]
        Direct["Direct Execution"]
    end
    
    subgraph "Backend Execution"
        BackendAPI["TRITONBACKEND_ModelInstanceExecute"]
        ModelInst["Model Instance<br/>GPU/CPU placement"]
        Compute["Inference Computation"]
    end
    
    subgraph "Response Generation"
        Allocator["Response Allocator<br/>Memory callbacks"]
        IRResponse["TRITONSERVER_InferenceResponse"]
        Format["Response Formatting<br/>JSON/Binary"]
    end
    
    HTTP --> Parse
    GRPC --> Parse
    Parse --> Validate
    Validate --> IRCreate
    
    IRCreate --> Scheduler
    Scheduler --> DynBatch
    Scheduler --> SeqBatch
    Scheduler --> Direct
    
    DynBatch --> BackendAPI
    SeqBatch --> BackendAPI
    Direct --> BackendAPI
    
    BackendAPI --> ModelInst
    ModelInst --> Compute
    Compute --> Allocator
    
    Allocator --> IRResponse
    IRResponse --> Format
    Format --> HTTP
    Format --> GRPC
```

**Figure 1: Complete Inference Pipeline Architecture**

The pipeline consists of five major stages:

1.  **Protocol Layer**: Receives requests via HTTP or gRPC.
2.  **Request Processing**: Parses and validates incoming requests.
3.  **Scheduling Layer**: Applies batching strategies and queues requests.
4.  **Backend Execution**: Executes inference on the model.
5.  **Response Generation**: Allocates memory and formats responses.

Sources: [qa/common/infer_util.py:95-146](), [qa/L0_infer/infer_test.py:64-148](), [qa/L0_batcher/batcher_test.py:153-183]()

---

## Request Entry and Parsing

Inference requests enter Triton through two primary protocol endpoints: HTTP and gRPC. Each protocol has its own server implementation that handles the protocol-specific details before creating a unified internal representation.

### HTTP Request Handling

The HTTP server uses `evhtp` for handling requests. When an inference request arrives at `/v2/models/{model_name}/infer`, the server routes to the inference handler and parses the JSON payload to extract inputs, outputs, and parameters.

Key functions/classes involved:
*   `HTTPAPIServer::HandleInfer`: Inference-specific handling.
*   `TRITONSERVER_InferenceRequestNew`: C API for creating a new request object.

```mermaid
graph LR
    Client["Client Request<br/>POST /v2/models/model/infer"]
    Handle["HTTPAPIServer::HandleInfer"]
    ParseJSON["Parse JSON Body<br/>inputs, outputs, parameters"]
    ParseBinary["Extract Binary Data<br/>from body"]
    CreateIR["TRITONSERVER_InferenceRequestNew<br/>[tritonserver.h API]"]
    
    Client --> Handle
    Handle --> ParseJSON
    Handle --> ParseBinary
    ParseJSON --> CreateIR
    ParseBinary --> CreateIR
```

**Figure 2: HTTP Request Entry Flow**

Sources: [qa/common/infer_util.py:131-141](), [qa/L0_infer/infer_test.py:87-93]()

### gRPC Request Handling

gRPC requests follow a similar pattern but use protobuf for serialization. Deserialization is handled by the gRPC framework before the server constructs the internal request representation.

Sources: [qa/common/infer_util.py:143-145](), [qa/L0_batcher/batcher_test.py:85-88]()

### Unified Request Representation

Regardless of the protocol, all requests are converted to a `TRITONSERVER_InferenceRequest` object.

| Component | Description |
|-----------|-------------|
| **Input tensors** | Name, datatype, shape, and data buffers. |
| **Output specifications** | Requested outputs and their properties. |
| **Request parameters** | Model version, request ID, correlation ID, priority. |
| **Flags** | `START`, `END` flags for sequences. |

Sources: [qa/common/infer_util.py:113-118](), [qa/L0_sequence_batcher/sequence_batcher_test.py:151-153]()

---

## Scheduling Strategies

After validation, requests are passed to the scheduler. Triton supports three primary scheduling strategies determined by the model configuration (`config.pbtxt`).

```mermaid
graph TB
    InferRequest["TRITONSERVER_InferenceRequest"]
    CheckConfig["Check Model Config"]
    
    HasDynBatch{"dynamic_batching<br/>configured?"}
    HasSeqBatch{"sequence_batching<br/>configured?"}
    
    DynBatcher["Dynamic Batcher<br/>- preferred_batch_size<br/>- max_queue_delay"]
    
    SeqBatcher["Sequence Batcher<br/>- Correlation IDs<br/>- Sequence Slots"]
    
    DirectExec["Direct Execution<br/>- Immediate execution"]
    
    Execute["Backend Execution"]
    
    InferRequest --> CheckConfig
    CheckConfig --> HasDynBatch
    HasDynBatch -->|Yes| DynBatcher
    HasDynBatch -->|No| HasSeqBatch
    HasSeqBatch -->|Yes| SeqBatcher
    HasSeqBatch -->|No| DirectExec
    
    DynBatcher --> Execute
    SeqBatcher --> Execute
    DirectExec --> Execute
```

**Figure 3: Scheduling Strategy Decision Tree**

### Dynamic Batching Overview

Dynamic batching combines multiple independent requests into a single batch to improve GPU utilization.
*   `preferred_batch_size`: Optimal batch sizes the scheduler tries to form.
*   `max_queue_delay_microseconds`: Maximum time to wait to reach a preferred batch size.

For details, see [Dynamic Batching](#5.2).

Sources: [qa/L0_batcher/test.sh:115-125](), [qa/L0_batcher/batcher_test.py:76-77]()

### Sequence Batching Overview

Sequence batching handles stateful models where a series of requests form a logical sequence.
*   **Correlation IDs**: Identifies which requests belong to the same sequence.
*   **Control Inputs**: Signals like `START` and `READY` passed to the backend.

For details, see [Sequence Batching](#5.3).

Sources: [qa/L0_sequence_batcher/test.sh:131-137](), [qa/L0_sequence_batcher/sequence_batcher_test.py:110-120]()

---

## Backend Execution

Once scheduled, requests are dispatched to the backend. The backend implementation (e.g., TensorRT, ONNX Runtime, Python) executes the actual computation.

```mermaid
graph TB
    Batch["Batch of Requests"]
    SelectInst["Select Model Instance"]
    Backend["Backend Interface"]
    Execute["TRITONBACKEND_ModelInstanceExecute"]
    
    subgraph "Backend Implementation"
        PrepInputs["Prepare Input Tensors"]
        RunInference["Run Inference"]
        ExtractOutputs["Extract Output Tensors"]
    end
    
    Batch --> SelectInst
    SelectInst --> Backend
    Backend --> Execute
    Execute --> PrepInputs
    PrepInputs --> RunInference
    RunInference --> ExtractOutputs
```

**Figure 4: Backend Execution Flow**

Sources: [qa/L0_infer/test.sh:110-112](), [qa/L0_infer/infer_test.py:123-147]()

---

## Response Caching

Triton includes a response cache to avoid redundant computations for identical requests.

*   **Hashing**: Requests are hashed based on model, inputs, and parameters.
*   **Lookup**: On a cache hit, the cached response is returned immediately.
*   **Insertion**: On a cache miss, the result is computed and then stored in the cache.

For details, see [Response Caching](#5.4).

Sources: [qa/L0_response_cache/test.sh:31-57](), [qa/L0_response_cache/test.sh:79-82]()

---

## Summary

The Triton Inference Pipeline is designed to maximize hardware utilization while providing a flexible interface for various model types. By decoupling request handling, scheduling, and execution, Triton allows for advanced optimizations like dynamic batching and response caching without requiring changes to the underlying model.

For deep dives into specific pipeline components, see:
- [Request Processing Flow](#5.1)
- [Dynamic Batching](#5.2)
- [Sequence Batching](#5.3)
- [Response Caching](#5.4)

Sources: [qa/common/util.sh:180-205](), [qa/common/infer_util.py:128-146]()

---

# Page: Request Processing Flow

# Request Processing Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/protocol/extension_parameters.md](docs/protocol/extension_parameters.md)
- [qa/L0_batcher/batcher_test.py](qa/L0_batcher/batcher_test.py)
- [qa/L0_batcher/test.sh](qa/L0_batcher/test.sh)
- [qa/L0_dlpack_multi_gpu/test.sh](qa/L0_dlpack_multi_gpu/test.sh)
- [qa/L0_infer/infer_test.py](qa/L0_infer/infer_test.py)
- [qa/L0_infer/test.sh](qa/L0_infer/test.sh)
- [qa/L0_infer_reshape/infer_reshape_test.py](qa/L0_infer_reshape/infer_reshape_test.py)
- [qa/L0_infer_reshape/test.sh](qa/L0_infer_reshape/test.sh)
- [qa/L0_infer_variable/infer_variable_test.py](qa/L0_infer_variable/infer_variable_test.py)
- [qa/L0_infer_variable/test.sh](qa/L0_infer_variable/test.sh)
- [qa/L0_infer_zero/infer_zero_test.py](qa/L0_infer_zero/infer_zero_test.py)
- [qa/L0_infer_zero/test.sh](qa/L0_infer_zero/test.sh)
- [qa/L0_io/gen_libtorch_model.py](qa/L0_io/gen_libtorch_model.py)
- [qa/L0_io/test.sh](qa/L0_io/test.sh)
- [qa/L0_libtorch_instance_group_kind_model/client.py](qa/L0_libtorch_instance_group_kind_model/client.py)
- [qa/L0_libtorch_instance_group_kind_model/gen_models.py](qa/L0_libtorch_instance_group_kind_model/gen_models.py)
- [qa/L0_libtorch_instance_group_kind_model/models/libtorch_multi_device/config.pbtxt](qa/L0_libtorch_instance_group_kind_model/models/libtorch_multi_device/config.pbtxt)
- [qa/L0_libtorch_instance_group_kind_model/test.sh](qa/L0_libtorch_instance_group_kind_model/test.sh)
- [qa/L0_model_config/test.sh](qa/L0_model_config/test.sh)
- [qa/L0_nullchar_string/test.sh](qa/L0_nullchar_string/test.sh)
- [qa/L0_output_name/output_name_test.py](qa/L0_output_name/output_name_test.py)
- [qa/L0_output_name/test.sh](qa/L0_output_name/test.sh)
- [qa/L0_output_validation/lt_op_val_client.py](qa/L0_output_validation/lt_op_val_client.py)
- [qa/L0_output_validation/test.sh](qa/L0_output_validation/test.sh)
- [qa/L0_parameters/class_count_test.py](qa/L0_parameters/class_count_test.py)
- [qa/L0_parameters/model_repository/ensemble/config.pbtxt](qa/L0_parameters/model_repository/ensemble/config.pbtxt)
- [qa/L0_parameters/model_repository/identity/config.pbtxt](qa/L0_parameters/model_repository/identity/config.pbtxt)
- [qa/L0_parameters/model_repository/parameter/1/model.py](qa/L0_parameters/model_repository/parameter/1/model.py)
- [qa/L0_parameters/parameters_test.py](qa/L0_parameters/parameters_test.py)
- [qa/L0_parameters/test.sh](qa/L0_parameters/test.sh)
- [qa/L0_priority/test.sh](qa/L0_priority/test.sh)
- [qa/L0_python_api/test.sh](qa/L0_python_api/test.sh)
- [qa/L0_sequence_batcher/sequence_batcher_test.py](qa/L0_sequence_batcher/sequence_batcher_test.py)
- [qa/L0_sequence_batcher/test.sh](qa/L0_sequence_batcher/test.sh)
- [qa/L0_trt_shape_tensors/test.sh](qa/L0_trt_shape_tensors/test.sh)
- [qa/L0_trt_shape_tensors/trt_shape_tensor_test.py](qa/L0_trt_shape_tensors/trt_shape_tensor_test.py)
- [qa/L0_warmup/test.sh](qa/L0_warmup/test.sh)
- [qa/common/infer_util.py](qa/common/infer_util.py)
- [qa/common/sequence_util.py](qa/common/sequence_util.py)
- [qa/common/shm_util.py](qa/common/shm_util.py)
- [qa/common/util.sh](qa/common/util.sh)
- [qa/python_models/bls_onnx_warmup/config.pbtxt](qa/python_models/bls_onnx_warmup/config.pbtxt)
- [qa/python_models/bls_onnx_warmup/model.py](qa/python_models/bls_onnx_warmup/model.py)
- [src/classification.cc](src/classification.cc)
- [src/classification.h](src/classification.h)
- [src/memory_alloc.cc](src/memory_alloc.cc)
- [src/multi_server.cc](src/multi_server.cc)
- [src/python/setup.py](src/python/setup.py)

</details>



This page describes the end-to-end lifecycle of a single inference request: from arrival at a frontend, through request construction via the `TRITONSERVER` C API, into the scheduler, through backend execution, and back to the client via response callbacks. It covers memory type handling and the allocation callback model.

For details on how the gRPC server is structured (completion queues, handler threads), see [gRPC Server](#3.2). For the HTTP server routing, see [HTTP Server and REST API](#3.3). For batching behavior inside the scheduler, see [Dynamic Batching](#5.2) and [Sequence Batching](#5.3). For response caching, see [Response Caching](#5.4).

---

## Overview

Every inference request — regardless of whether it arrives over gRPC, HTTP, or through the in-process C API — is converted into a `TRITONSERVER_InferenceRequest` object and submitted to the Triton core via `TRITONSERVER_ServerInferAsync`. The core routes the request through the scheduler and ultimately invokes a backend. Results are delivered asynchronously via a response callback.

**End-to-End Request Lifecycle**

```mermaid
sequenceDiagram
    participant C as "Client"
    participant FE as "Frontend (gRPC/HTTP)"
    participant Core as "TRITONSERVER Core"
    participant Sched as "Scheduler"
    participant BE as "Backend"

    C->>FE: "Sends inference request"
    FE->>FE: "Parses request, validates inputs"
    FE->>Core: "TRITONSERVER_InferenceRequestNew()"
    FE->>Core: "SetInferenceRequestMetadata()"
    FE->>Core: "InferGRPCToInput() / HTTP input parsing"
    FE->>Core: "TRITONSERVER_InferenceRequestSetResponseCallback()"
    FE->>Core: "TRITONSERVER_ServerInferAsync()"
    Core->>Sched: "Enqueues request"
    Sched->>BE: "Dispatches batch to backend"
    BE-->>Core: "Returns outputs"
    Core-->>FE: "Invokes InferResponseComplete callback"
    FE-->>C: "Writes response to network"
```

Sources: [src/grpc/stream_infer_handler.cc:280-365](), [src/simple.cc:258-268]()

---

## Step 1 — Frontend Parsing

### gRPC Path

When a gRPC `ModelInfer` or `ModelStreamInfer` call arrives, the active handler (an instance of `InferHandler` or `ModelStreamInferHandler`) reads the `inference::ModelInferRequest` protobuf from the wire. The handler is driven by a gRPC completion queue; the step lifecycle is tracked by the `Steps` enum.

**gRPC Handler State Machine**

```mermaid
stateDiagram-v2
    [*] --> START
    START --> READ: "responder_->Read()"
    READ --> ISSUED: "TRITONSERVER_ServerInferAsync() succeeds"
    READ --> WRITEREADY: "TRITONSERVER_ServerInferAsync() fails (error path)"
    ISSUED --> WRITEREADY: "InferResponseComplete callback (non-decoupled)"
    ISSUED --> CANCELLATION_ISSUED: "gRPC context cancelled"
    WRITEREADY --> WRITTEN: "responder_->Write()"
    WRITTEN --> COMPLETE: "Write confirmed by completion queue"
    COMPLETE --> FINISH: "State released"
    CANCELLATION_ISSUED --> CANCELLED: "All callbacks drained"
```

The `Steps` enum is defined in [src/grpc/grpc_utils.h:43-77]().

`ModelStreamInferHandler::Process()` is the entry point for all step transitions; its source is in [src/grpc/stream_infer_handler.cc:133-583]().

For unary `ModelInfer`, the corresponding handler is `ModelInferHandler`, whose `Process()` method follows the same state machine but without a streaming loop.

### HTTP Path

For HTTP, the evhtp-based handler parses the JSON body (or binary data) and calls equivalent C API functions directly. The JSON input parsing and response serialization happen in the HTTP server source under `src/http_server.cc`. That server is described separately in [HTTP Server and REST API](#3.3).

Sources: [src/grpc/grpc_utils.h:43-77](), [src/grpc/stream_infer_handler.cc:133-210]()

---

## Step 2 — Building the TRITONSERVER_InferenceRequest

Once the wire-format request is parsed, the frontend constructs a `TRITONSERVER_InferenceRequest` via the C API. The key functions called in sequence are:

| C API Function | Purpose |
|---|---|
| `TRITONSERVER_InferenceRequestNew` | Allocate request for a named model and version |
| `TRITONSERVER_InferenceRequestSetId` | Set the client-supplied request ID string |
| `TRITONSERVER_InferenceRequestSetFlags` | Set sequence start/end flags |
| `TRITONSERVER_InferenceRequestSetCorrelationId` | Set sequence correlation ID (integer) |
| `TRITONSERVER_InferenceRequestSetCorrelationIdString` | Set sequence correlation ID (string) |
| `TRITONSERVER_InferenceRequestSetPriorityUInt64` | Set scheduling priority |
| `TRITONSERVER_InferenceRequestSetTimeoutMicroseconds` | Set per-request timeout |
| `TRITONSERVER_InferenceRequestAddInput` | Declare an input tensor (name, datatype, shape) |
| `TRITONSERVER_InferenceRequestAddInputContents` | Supply input tensor data buffer |
| `TRITONSERVER_InferenceRequestAddRequestedOutput` | Name a desired output tensor |

This is implemented in `SetInferenceRequestMetadata` in [src/grpc/infer_handler.cc:204-352](), which reads the `inference::ModelInferRequest` protobuf fields and translates them to C API calls.

**Request Construction — Code Entity Map**

```mermaid
flowchart TD
    proto["inference::ModelInferRequest (protobuf)"]
    meta["SetInferenceRequestMetadata()"]
    inputs["InferGRPCToInput()"]
    irequest["TRITONSERVER_InferenceRequest*"]
    flags["TRITONSERVER_InferenceRequestSetFlags()"]
    idin["TRITONSERVER_InferenceRequestSetId()"]
    addinput["TRITONSERVER_InferenceRequestAddInput()"]
    addcontents["TRITONSERVER_InferenceRequestAddInputContents()"]
    shmmgr["SharedMemoryManager::GetMemoryInfo()"]

    proto --> meta
    proto --> inputs
    meta --> idin
    meta --> flags
    meta --> irequest
    inputs --> addinput
    inputs --> addcontents
    inputs --> shmmgr
    addinput --> irequest
    addcontents --> irequest
```

Sources: [src/grpc/infer_handler.cc:204-352](), [src/grpc/infer_handler.cc:377-600]()

### Input Data Sources

`InferGRPCToInput` (defined in [src/grpc/infer_handler.cc:377-600]()) handles three input data sources per tensor:

| Source | Condition | Behavior |
|---|---|---|
| Raw binary (`raw_input_contents`) | Protobuf field populated | Pointer directly into protobuf memory |
| Explicit typed fields (`contents.*_contents`) | Fields like `int_contents`, `fp32_contents` populated | Copied or cast into a temporary `serialized_data` list |
| Shared memory | `shared_memory_region` parameter present | `SharedMemoryManager::GetMemoryInfo()` resolves to mapped pointer |

If the input is in CUDA shared memory, the `cudaIpcMemHandle_t` is retrieved and stored in `ShmInfo` [src/grpc/infer_handler.h:310-323]().

Sources: [src/grpc/infer_handler.cc:377-600](), [src/grpc/infer_handler.h:310-355]()

---

## Step 3 — The Response Allocator

Before submitting the request, the frontend registers a `TRITONSERVER_ResponseAllocator`. The core calls this allocator when it needs memory for each output tensor. This mechanism allows the frontend to control where output data lands (CPU heap, protobuf buffer, shared memory, or GPU memory).

**Allocator Interface**

```mermaid
flowchart LR
    core["Triton Core"]
    alloc["TRITONSERVER_ResponseAllocator"]
    cb_start["InferResponseStart callback"]
    cb_alloc["InferResponseAlloc callback"]
    cb_free["InferResponseFree callback"]
    cb_query["OutputBufferQuery callback"]
    cb_attrs["OutputBufferAttributes callback"]
    payload["AllocPayload<ResponseType>"]
    rqueue["ResponseQueue<ResponseType>"]
    buf["Output buffer (protobuf or shm)"]

    core --> alloc
    alloc --> cb_start
    alloc --> cb_alloc
    alloc --> cb_free
    alloc --> cb_query
    alloc --> cb_attrs
    cb_alloc --> payload
    payload --> rqueue
    rqueue --> buf
```

The allocator is created once per handler instance with `TRITONSERVER_ResponseAllocatorNew` and reused across requests. For the streaming handler, it is set up in the `ModelStreamInferHandler` constructor at [src/grpc/stream_infer_handler.h:87-99]() using `StreamInferResponseAlloc`, `InferResponseFree`, and `StreamInferResponseStart`.

**AllocPayload structure** (template over `ResponseType`):

- `response_queue_` — shared pointer to a `ResponseQueue<ResponseType>` holding pre-allocated response objects
- `shm_map_` — `TensorShmMap`: maps output tensor names to pre-resolved `ShmInfo` entries for outputs requested via shared memory
- `classification_map_` — maps output names to top-K classification counts
- `serialized_data_` — keeps serialized string tensors alive for the lifetime of the response

Defined in [src/grpc/infer_handler.h:334-355]().

### Allocation Decision Logic

`ResponseAllocatorHelper` (called from `InferResponseAlloc` and `StreamInferResponseAlloc`) implements the following policy:

1. If the tensor name is in `shm_map_`, write directly into the registered shared memory region.
2. If the requested `byte_size` is zero, return `nullptr` (no allocation needed).
3. Otherwise, allocate a `std::string` buffer inside the response protobuf's `raw_output_contents` and return a pointer to it.

This means that for normal (non-shared-memory) responses, output tensor data is written inline into the protobuf message, eliminating a copy when the message is serialized to the wire.

Sources: [src/grpc/infer_handler.cc:95-160](), [src/grpc/stream_infer_handler.cc:34-103](), [src/grpc/infer_handler.h:334-432]()

---

## Step 4 — Submitting the Request

After building the request object and registering callbacks, the frontend calls:

```
TRITONSERVER_ServerInferAsync(tritonserver, irequest, triton_trace)
```

This is the only call that hands ownership of `irequest` to the core. From this point, the frontend must not modify the request. The pointer is kept alive by a `std::shared_ptr` with a custom deleter that calls `TRITONSERVER_InferenceRequestDelete` once the release callback fires.

Two callbacks are registered before the call:

| Callback | Registration Function | Called When |
|---|---|---|
| `InferRequestComplete` | `TRITONSERVER_InferenceRequestSetReleaseCallback` | Core is done with the request (after all responses are sent) |
| `StreamInferResponseComplete` (or `InferResponseComplete`) | `TRITONSERVER_InferenceRequestSetResponseCallback` | Each response is ready |

The release callback receives a `RequestReleasePayload*` as `userp`, which holds the `shared_ptr` to the request, ensuring the request object is not freed until the core signals release [src/grpc/infer_handler.h:94-101]().

The response callback receives a `ResponseReleasePayload*`, which holds a pointer back to the `InferHandlerState` so the frontend can locate the correct response queue [src/grpc/stream_infer_handler.cc:330-346]().

Sources: [src/grpc/stream_infer_handler.cc:280-376](), [src/grpc/infer_handler.h:94-101]()

---

## Step 5 — Scheduler and Backend Execution

Once `TRITONSERVER_ServerInferAsync` returns, the request is owned by the Triton core. The core:

1. Looks up the target model and version.
2. Routes the request to the model's scheduler instance (direct, dynamic batcher, or sequence batcher).
3. Waits until the scheduler assembles a batch or the queue policy fires.
4. Calls the backend's execute function with the assembled batch.

The scheduler internals are covered in [Dynamic Batching](#5.2) and [Sequence Batching](#5.3). The backend API is covered in [Backend Architecture](#6.1).

---

## Step 6 — InferResponseComplete Callback

When the backend finishes executing, the core invokes the response callback registered in Step 4. For streaming (decoupled) models this may be called multiple times with partial responses before a final call with `TRITONSERVER_RESPONSE_COMPLETE_FINAL` set in the `flags` argument.

**Response Completion — gRPC Streaming Handler**

```mermaid
sequenceDiagram
    participant Core as "Triton Core"
    participant CB as "StreamInferResponseComplete()"
    participant RQ as "ResponseQueue<ModelStreamInferResponse>"
    participant CQ as "gRPC Completion Queue"
    participant Net as "Network (gRPC Write)"

    Core->>CB: "iresponse, flags, userp"
    CB->>CB: "InferResponseCompleteCommon() — populate protobuf"
    CB->>RQ: "MarkNextResponseComplete()"
    CB->>CQ: "PutTaskBackToQueue(state) via alarm"
    CQ->>Net: "responder_->Write(*response, state)"
    Net-->>CQ: "WRITTEN event"
    CQ->>CB: "state step_ = WRITTEN, check for next response"
```

`StreamInferResponseComplete` is a static method of `ModelStreamInferHandler`, defined in [src/grpc/stream_infer_handler.cc:637-900]().

### InferResponseCompleteCommon

`InferResponseCompleteCommon` (defined in [src/grpc/infer_handler.h:508-696]()) is called inside the response callback. It:

1. Calls `TRITONSERVER_InferenceResponseError` to check for errors.
2. Reads model name, version, and request ID from the response.
3. Iterates over outputs with `TRITONSERVER_InferenceResponseOutput`, retrieving: name, datatype, shape, base pointer, byte size, memory type, memory type ID.
4. Copies or references the output data into the gRPC response protobuf.
5. If an output was requested as a classification, invokes `TopkClassifications` and replaces raw data with class label strings [src/classification.cc:21-125]().
6. Checks that the serialized response does not exceed `MAX_GRPC_MESSAGE_SIZE`.

Sources: [src/grpc/infer_handler.h:508-696](), [src/grpc/stream_infer_handler.cc:637-765](), [src/classification.cc:21-125]()

---

## Memory Types

Triton uses three memory type identifiers throughout the request/response path:

| Constant | Description | Typical Allocator Behavior |
|---|---|---|
| `TRITONSERVER_MEMORY_CPU` | Standard heap memory (`malloc`) | Default for gRPC response buffers |
| `TRITONSERVER_MEMORY_CPU_PINNED` | CUDA page-locked host memory (`cudaHostAlloc`) | Used when the backend or client prefers pinned memory for DMA |
| `TRITONSERVER_MEMORY_GPU` | CUDA device memory (`cudaMalloc`) | Used when a GPU-resident backend can write outputs directly on-device |

The preferred memory type is a hint from the core to the allocator. The allocator may satisfy it or return a different actual type. The core adjusts accordingly.

The `memory_alloc.cc` utility [src/memory_alloc.cc:1-200]() and `simple.cc` example at [src/simple.cc:94-192]() show how to handle different memory types during request processing and allocation.

For shared memory inputs/outputs, the `ShmInfo` struct [src/grpc/infer_handler.h:310-323]() carries the resolved base pointer, byte size, memory type, memory type ID, and (for GPU) the `cudaIpcMemHandle_t` handle needed to map the region.

---

## Request Cancellation

A client may cancel an in-flight request. The gRPC frontend monitors the `gRPC::ServerContext` for cancellation events via `AsyncNotifyWhenDone`. When detected:

1. The `Context::IssueRequestCancellation()` method iterates all `inflight_states_` and calls `TRITONSERVER_InferenceRequestCancel` on each.
2. The state transitions to `CANCELLATION_ISSUED`.
3. The core eventually invokes the response callback with an error or `TRITONSERVER_RESPONSE_COMPLETE_FINAL`, at which point the state is cleaned up.

The cancellation flow is implemented in [src/grpc/infer_handler.h:854-892]() (`IssueRequestCancellation`) and handled in [src/grpc/stream_infer_handler.cc:680-703]() (the response callback skip path).

---

## Complete Request Path — Code Entity Reference

```mermaid
flowchart TD
    wire["Wire (gRPC/HTTP)"]
    handler["ModelStreamInferHandler::Process() / ModelInferHandler::Process()"]
    meta["SetInferenceRequestMetadata()"]
    inputs["InferGRPCToInput()"]
    allocpayload["InferAllocatorPayload()"]
    releasecb["InferRequestComplete (release callback)"]
    responsecb["StreamInferResponseComplete / InferResponseComplete"]
    serverinfer["TRITONSERVER_ServerInferAsync()"]
    core["Triton Core (scheduler + backend)"]
    allocfn["StreamInferResponseAlloc / InferResponseAlloc"]
    responsecommon["InferResponseCompleteCommon()"]
    write["responder_->Write()"]
    done["Client receives response"]

    wire --> handler
    handler --> meta
    handler --> inputs
    handler --> allocpayload
    handler --> releasecb
    handler --> responsecb
    handler --> serverinfer
    serverinfer --> core
    core --> allocfn
    core --> responsecb
    allocfn --> allocpayload
    responsecb --> responsecommon
    responsecommon --> write
    write --> done
```

Sources: [src/grpc/stream_infer_handler.cc:280-440](), [src/grpc/infer_handler.cc:204-600](), [src/grpc/infer_handler.h:508-696](), [src/grpc/stream_infer_handler.h:59-127]()

---

## Summary of Key TRITONSERVER C API Entry Points

| Function | Role in Request Flow |
|---|---|
| `TRITONSERVER_InferenceRequestNew` | Allocates a new request handle |
| `TRITONSERVER_InferenceRequestSetReleaseCallback` | Registers the function called when the core is done with the request object |
| `TRITONSERVER_InferenceRequestSetResponseCallback` | Registers the function called with each response (and the allocator to use) |
| `TRITONSERVER_ServerInferAsync` | Submits the request to the core asynchronously; returns immediately |
| `TRITONSERVER_InferenceRequestCancel` | Signals the core to cancel an in-flight request |
| `TRITONSERVER_InferenceResponseError` | Checks if the response carries an error |
| `TRITONSERVER_InferenceResponseOutput` | Retrieves name, shape, data pointer, memory type for one output tensor |
| `TRITONSERVER_InferenceResponseDelete` | Releases the response object (called by frontend after processing) |
| `TRITONSERVER_ResponseAllocatorNew` | Creates a reusable allocator with alloc/free/start callbacks |

Sources: [src/grpc/infer_handler.cc:204-352](), [src/grpc/stream_infer_handler.cc:280-376]()

---

# Page: Dynamic Batching

# Dynamic Batching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qa/L0_batch_input/batch_input_test.py](qa/L0_batch_input/batch_input_test.py)
- [qa/L0_batch_input/test.sh](qa/L0_batch_input/test.sh)
- [qa/L0_batcher/batcher_test.py](qa/L0_batcher/batcher_test.py)
- [qa/L0_batcher/test.sh](qa/L0_batcher/test.sh)
- [qa/L0_batcher/verify_timestamps.py](qa/L0_batcher/verify_timestamps.py)
- [qa/L0_infer/infer_test.py](qa/L0_infer/infer_test.py)
- [qa/L0_infer/test.sh](qa/L0_infer/test.sh)
- [qa/L0_model_config/test.sh](qa/L0_model_config/test.sh)
- [qa/L0_sequence_batcher/sequence_batcher_test.py](qa/L0_sequence_batcher/sequence_batcher_test.py)
- [qa/L0_sequence_batcher/test.sh](qa/L0_sequence_batcher/test.sh)
- [qa/L0_trt_shape_tensors/test.sh](qa/L0_trt_shape_tensors/test.sh)
- [qa/L0_trt_shape_tensors/trt_shape_tensor_test.py](qa/L0_trt_shape_tensors/trt_shape_tensor_test.py)
- [qa/common/infer_util.py](qa/common/infer_util.py)
- [qa/common/sequence_util.py](qa/common/sequence_util.py)
- [qa/common/shm_util.py](qa/common/shm_util.py)
- [qa/common/util.sh](qa/common/util.sh)

</details>



This page covers how Triton's dynamic batcher works: its configuration in `config.pbtxt`, the dispatch decision algorithm, queue policies, ragged batching, and the testing infrastructure used to verify behavior.

For stateful per-sequence batching, see [Sequence Batching](#5.3). For the end-to-end path a request takes before and after the batcher, see [Request Processing Flow](#5.1). For general model configuration fields, see [Model Configuration](#4.2).

---

## Overview

When a model sets `max_batch_size > 0` and includes a `dynamic_batching {}` block in `config.pbtxt`, Triton instantiates a dynamic batcher for that model. The batcher maintains a per-model request queue. As individual client requests arrive, the batcher accumulates them and dispatches them as a single batched call to a backend model instance when either a preferred batch size is reached or a time deadline expires.

The backend receives all batched requests as a single tensor with the batch size as the leading dimension. Each client's response is split out and returned independently.

**Dynamic Batching Request Flow**

```mermaid
flowchart LR
    C1["client 1"]
    C2["client 2"]
    C3["client 3"]
    Q["per-model request queue"]
    D{"dispatch decision\n(preferred size met\nor delay expired)"}
    B["backend model instance"]
    R1["response to client 1"]
    R2["response to client 2"]
    R3["response to client 3"]

    C1 --> Q
    C2 --> Q
    C3 --> Q
    Q --> D
    D --> B
    B --> R1
    B --> R2
    B --> R3
```

Sources: [qa/L0_batcher/test.sh:150-170](), [qa/L0_batcher/batcher_test.py:211-218]()

---

## Configuration

Dynamic batching is configured via the `dynamic_batching` block in the model's `config.pbtxt`. The top-level `max_batch_size` field must also be set to a value greater than zero.

```
max_batch_size: 8

dynamic_batching {
  preferred_batch_size: [ 2, 6 ]
  max_queue_delay_microseconds: 10000000
}
```

### Configuration Fields

| Field | Scope | Description |
|---|---|---|
| `max_batch_size` | top-level | Maximum number of requests per backend call. The batcher never exceeds this. |
| `preferred_batch_size` | `dynamic_batching` | List of target batch sizes. Batcher dispatches as soon as accumulated requests hit one of these values. |
| `max_queue_delay_microseconds` | `dynamic_batching` | Maximum time (µs) a request waits before the batcher dispatches whatever has accumulated. |

These values are independent controls that combine to form the dispatch policy.

Sources: [qa/L0_batcher/test.sh:150-213](), [qa/L0_batcher/batcher_test.py:211-218]()

### Mode Variants

**Preferred batch size with queue delay (standard):**

```
dynamic_batching {
  preferred_batch_size: [ 2, 6 ]
  max_queue_delay_microseconds: 10000000
}
```

The batcher dispatches immediately when a preferred size is reached, or after the delay expires if no preferred size is met.

**Preferred batch size only (no deadline):**

```
dynamic_batching { preferred_batch_size: [ 4, 6 ] }
```

Requests accumulate indefinitely until a preferred size is reached. Used in `preferred_batch_only_models/` in the L0_batcher test.

**Queue delay only (no preferred sizes):**

```
dynamic_batching { max_queue_delay_microseconds: 20000 }
```

The batcher always waits for the delay, then dispatches whatever has accumulated. Used in `custom_models/custom_zero_1_float32` in the L0_batcher test.

Sources: [qa/L0_batcher/test.sh:172-191](), [qa/L0_batcher/test.sh:533-553]()

---

## Dispatch Logic

The batcher evaluates dispatch conditions continuously as requests arrive and as time passes.

**Dispatch Decision Algorithm**

```mermaid
flowchart TD
    A["request arrives or timer fires"]
    B{"queue size matches\na preferred_batch_size?"}
    C{"queue size >=\nmax_batch_size?"}
    D{"max_queue_delay_microseconds\nexceeded?"}
    E["dispatch batch to backend"]
    F["continue waiting"]

    A --> B
    B -- "yes" --> E
    B -- "no" --> C
    C -- "yes" --> E
    C -- "no" --> D
    D -- "yes (or no delay configured)" --> E
    D -- "no" --> F
    F --> A
```

Sources: [qa/L0_batcher/batcher_test.py:297-600](), [qa/L0_batcher/test.sh:115-148]()

### Batch Size Selection

When the accumulated queue size exceeds the smallest preferred batch size but is between two preferred sizes, the batcher dispatches using the largest preferred size that fits. If accumulated requests exceed `max_batch_size`, the batch is capped at `max_batch_size` and remaining requests stay in the queue.

**Test cases in `BatcherTest` covering these scenarios:**

| Test Method | Scenario |
|---|---|
| `test_static_batch_preferred` | Queue exactly matches a preferred size; dispatches immediately |
| `test_static_batch_lt_any_preferred` | Queue smaller than any preferred size; waits for delay |
| `test_static_batch_not_preferred` | Queue between two preferred sizes; dispatches at smaller preferred |
| `test_static_batch_gt_max_preferred` | Queue exceeds max preferred; dispatches at `max_batch_size` |
| `test_multi_batch_use_biggest_preferred` | Multiple requests accumulate; batcher fills the largest preferred |
| `test_multi_batch_use_best_preferred` | Batcher selects preferred size closest to queue depth |
| `test_multi_batch_delayed_use_max_batch` | Queue delay triggers dispatch at `max_batch_size` |

Sources: [qa/L0_batcher/test.sh:115-148](), [qa/L0_batcher/batcher_test.py:297-600]()

---

## Ragged Batching

By default, requests can only be batched together if all non-batch tensor dimensions match. Requests with different input shapes are dispatched separately.

Setting `allow_ragged_batch: true` on an input in the model config permits the batcher to combine requests with differing shapes along that dimension. The tensors are concatenated rather than stacked, and the batch dimension is the total element count rather than the number of requests.

```
input [
  {
    name: "INPUT0"
    allow_ragged_batch: true
    dims: [ -1 ]
  }
]
```

When ragged inputs are combined into a batch, the model must be told how to scatter the output back to individual responses. The `batch_output` field with kind `BATCH_SCATTER_WITH_INPUT_SHAPE` handles this:

```
batch_output [{
  target_name: "OUTPUT0"
  kind: BATCH_SCATTER_WITH_INPUT_SHAPE
  source_input: "INPUT0"
}]
```

Relevant test methods: `test_multi_batch_different_shape_allow_ragged`, `test_multi_batch_not_preferred_different_shape`.

Sources: [qa/L0_batcher/test.sh:219-266](), [qa/L0_batcher/batcher_test.py:65-75]()

---

## Shape Tensor Constraints (TensorRT)

For TensorRT (plan) models that use shape tensors, an additional constraint applies: requests can only be batched together if their shape tensor values are identical. Requests with different shape tensor values are dispatched as separate batches.

| Test in `InferShapeTensorTest` | Behavior Verified |
|---|---|
| `test_dynamic_different_shape_values` | Different shape values → no batching; second request waits for full queue delay |
| `test_dynamic_identical_shape_values` | Identical shape values → batched immediately at preferred size |

The shape tensor model config is set up in `qa/L0_trt_shape_tensors/test.sh` with:

```bash
echo "dynamic_batching { preferred_batch_size: [ 2, 6 ], max_queue_delay_microseconds: 10000000 }" >> "$CONFIG_FILE"
```

Sources: [qa/L0_trt_shape_tensors/trt_shape_tensor_test.py:312-430](), [qa/L0_trt_shape_tensors/test.sh:129-168]()

---

## Statistics and Observability

After inference, Triton accumulates per-model statistics that expose dynamic batching behavior. These are queried via the model statistics endpoint.

| Statistic Field | Description |
|---|---|
| `batch_stats[n].batch_size` | A distinct batch size that was dispatched |
| `batch_stats[n].compute_infer.count` | Number of executions at that batch size |
| `execution_count` | Number of backend batch calls made |

The `check_status` method in `BatcherTest` queries these statistics to verify that the correct batch sizes were used and the correct number of backend executions occurred.

Sources: [qa/L0_batcher/batcher_test.py:220-296](), [qa/L0_trt_shape_tensors/trt_shape_tensor_test.py:146-210]()

---

## Code Entity Map

**Configuration and test code entities associated with dynamic batching:**

```mermaid
graph TD
    subgraph "config.pbtxt fields"
        MB["max_batch_size"]
        DB["dynamic_batching {}"]
        PBS["preferred_batch_size"]
        MQD["max_queue_delay_microseconds"]
        ARB["allow_ragged_batch"]
        BO["batch_output / BATCH_SCATTER_WITH_INPUT_SHAPE"]
    end

    subgraph "qa/L0_batcher/batcher_test.py"
        BT["BatcherTest (class)"]
        CS["check_setup()"]
        CST["check_status()"]
        CR["check_response()"]
    end

    subgraph "qa/L0_batcher/test.sh model repos"
        MODELS["models/ (fixed shape)"]
        VAR["var_models/ (variable shape)"]
        PBO["preferred_batch_only_models/"]
        CMZ["custom_zero_1_float32"]
        DS["TRITONSERVER_DELAY_SCHEDULER env var"]
    end

    DB --> PBS
    DB --> MQD
    MB -.->|"caps dispatch size"| DB
    ARB -.->|"enables concat batching"| BO

    BT --> CS
    BT --> CST
    BT --> CR
    CS -.->|"reads"| PBS
    CS -.->|"reads"| MQD

    MODELS -.->|"uses"| DB
    VAR -.->|"uses"| ARB
    DS -.->|"controls scheduler timing for"| BT
```

Sources: [qa/L0_batcher/batcher_test.py:83-296](), [qa/L0_batcher/test.sh:150-570]()

---

## Testing Infrastructure

### L0_batcher Test Suite

The primary test suite is `qa/L0_batcher/`.

| Component | Role |
|---|---|
| `test.sh` | Sets up model repositories, sets env vars, launches test groups |
| `batcher_test.py` | `BatcherTest` class with individual test methods |
| `verify_timestamps.py` | Verifies inference response timestamps |

The test suite creates several model repository variants in `test.sh`:

| Directory | Config |
|---|---|
| `models/` | Fixed-shape models, `preferred_batch_size: [2, 6]`, `max_queue_delay_microseconds: 10000000` |
| `var_models/` | Variable-shape models with `dims: -1`, same batching config, includes ragged models |
| `preferred_batch_only_models/` | `preferred_batch_size: [4, 6]`, no `max_queue_delay_microseconds` |

Sources: [qa/L0_batcher/test.sh:150-230](), [qa/L0_batcher/batcher_test.py:83-103]()

### TRITONSERVER_DELAY_SCHEDULER

`TRITONSERVER_DELAY_SCHEDULER` is a server-side testing hook that causes the dynamic batcher to pause before dispatching a batch. This allows test clients to send multiple requests that will accumulate in the queue, enabling deterministic batch-size verification.

The value is an integer count of scheduling ticks to delay. It is set as an environment variable before launching the server in `qa/L0_batcher/test.sh`:

```bash
export TRITONSERVER_DELAY_SCHEDULER=4
# ... start server, run test ...
```

Tests using this mechanism include `test_multi_batch_use_biggest_preferred` and `test_multi_batch_use_best_preferred`.

Sources: [qa/L0_batcher/test.sh:323-375](), [qa/L0_batcher/batcher_test.py:297-600]()

### Test Pattern

Each `BatcherTest` test follows a standard structure:

**Test execution sequence:**

```mermaid
sequenceDiagram
    participant "test method" as TM
    participant "check_setup()" as CS
    participant "thread N: check_response()" as CR
    participant "dynamic batcher queue" as Q
    participant "backend instance" as B
    participant "check_status()" as CST

    TM->>CS: "assert preferred_batch_size and max_queue_delay_microseconds"
    TM->>CR: "launch N threads with infer requests"
    CR->>Q: "infer request (bs, tensor_shape)"
    Note over Q: "accumulate until dispatch condition met"
    Q->>B: "dispatch combined batch"
    B-->>CR: "response"
    CR->>CR: "assert response time within (lt_ms, gt_ms)"
    TM->>CST: "assert batch_stats, execution_count"
```

The time-based assertions in `check_response` — `lt_ms` (must respond within) and `gt_ms` (must not respond faster than) — are how tests verify that batching occurred correctly without unnecessary waiting.

Sources: [qa/L0_batcher/batcher_test.py:143-296](), [qa/L0_batcher/batcher_test.py:297-450]()

---

## Relationship to Other Schedulers

| Scheduler | Enabled By | Intended Use |
|---|---|---|
| Dynamic Batcher | `dynamic_batching {}` | Stateless models; groups independent client requests |
| Sequence Batcher | `sequence_batching {}` | Stateful models; routes correlated requests to the same instance |
| No scheduler | `max_batch_size: 0` | Each request dispatched individually; no batch dimension |

Only one scheduler type may be active per model. See [Sequence Batching](#5.3) for the stateful variant.

Sources: [qa/L0_batcher/test.sh:1-30](), [qa/L0_sequence_batcher/test.sh:1-100]()

---

# Page: Sequence Batching

# Sequence Batching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qa/L0_batcher/batcher_test.py](qa/L0_batcher/batcher_test.py)
- [qa/L0_batcher/test.sh](qa/L0_batcher/test.sh)
- [qa/L0_dyna_sequence_batcher/dyna_sequence_batcher_test.py](qa/L0_dyna_sequence_batcher/dyna_sequence_batcher_test.py)
- [qa/L0_dyna_sequence_batcher/test.sh](qa/L0_dyna_sequence_batcher/test.sh)
- [qa/L0_implicit_state/implicit_state.py](qa/L0_implicit_state/implicit_state.py)
- [qa/L0_implicit_state/models/growable_memory/config.pbtxt](qa/L0_implicit_state/models/growable_memory/config.pbtxt)
- [qa/L0_implicit_state/models/no_implicit_state/config.pbtxt](qa/L0_implicit_state/models/no_implicit_state/config.pbtxt)
- [qa/L0_implicit_state/models/no_state_update/config.pbtxt](qa/L0_implicit_state/models/no_state_update/config.pbtxt)
- [qa/L0_implicit_state/models/single_state_buffer/config.pbtxt](qa/L0_implicit_state/models/single_state_buffer/config.pbtxt)
- [qa/L0_implicit_state/models/wrong_internal_state/config.pbtxt](qa/L0_implicit_state/models/wrong_internal_state/config.pbtxt)
- [qa/L0_implicit_state/test.sh](qa/L0_implicit_state/test.sh)
- [qa/L0_infer/infer_test.py](qa/L0_infer/infer_test.py)
- [qa/L0_infer/test.sh](qa/L0_infer/test.sh)
- [qa/L0_model_config/test.sh](qa/L0_model_config/test.sh)
- [qa/L0_sequence_batcher/sequence_batcher_test.py](qa/L0_sequence_batcher/sequence_batcher_test.py)
- [qa/L0_sequence_batcher/test.sh](qa/L0_sequence_batcher/test.sh)
- [qa/L0_sequence_corrid_batcher/sequence_corrid_batcher_test.py](qa/L0_sequence_corrid_batcher/sequence_corrid_batcher_test.py)
- [qa/L0_sequence_corrid_batcher/test.sh](qa/L0_sequence_corrid_batcher/test.sh)
- [qa/L0_sequence_stress/test.sh](qa/L0_sequence_stress/test.sh)
- [qa/L0_trt_shape_tensors/test.sh](qa/L0_trt_shape_tensors/test.sh)
- [qa/L0_trt_shape_tensors/trt_shape_tensor_test.py](qa/L0_trt_shape_tensors/trt_shape_tensor_test.py)
- [qa/common/infer_util.py](qa/common/infer_util.py)
- [qa/common/sequence_util.py](qa/common/sequence_util.py)
- [qa/common/shm_util.py](qa/common/shm_util.py)
- [qa/common/util.sh](qa/common/util.sh)
- [qa/custom_models/custom_dyna_sequence_int32/config.pbtxt](qa/custom_models/custom_dyna_sequence_int32/config.pbtxt)
- [qa/custom_models/custom_sequence_int32/config.pbtxt](qa/custom_models/custom_sequence_int32/config.pbtxt)
- [src/test/dyna_sequence/CMakeLists.txt](src/test/dyna_sequence/CMakeLists.txt)
- [src/test/dyna_sequence/cmake/TritonDynaSequenceBackendConfig.cmake.in](src/test/dyna_sequence/cmake/TritonDynaSequenceBackendConfig.cmake.in)
- [src/test/dyna_sequence/src/dyna_sequence.cc](src/test/dyna_sequence/src/dyna_sequence.cc)
- [src/test/dyna_sequence/src/libtriton_dyna_sequence.ldscript](src/test/dyna_sequence/src/libtriton_dyna_sequence.ldscript)
- [src/test/implicit_state/CMakeLists.txt](src/test/implicit_state/CMakeLists.txt)
- [src/test/implicit_state/cmake/TritonImplicitStateBackendConfig.cmake.in](src/test/implicit_state/cmake/TritonImplicitStateBackendConfig.cmake.in)
- [src/test/implicit_state/src/implicit_state.cc](src/test/implicit_state/src/implicit_state.cc)
- [src/test/implicit_state/src/libtriton_implicit_state.ldscript](src/test/implicit_state/src/libtriton_implicit_state.ldscript)
- [src/test/sequence/CMakeLists.txt](src/test/sequence/CMakeLists.txt)
- [src/test/sequence/cmake/TritonSequenceBackendConfig.cmake.in](src/test/sequence/cmake/TritonSequenceBackendConfig.cmake.in)
- [src/test/sequence/src/libtriton_sequence.ldscript](src/test/sequence/src/libtriton_sequence.ldscript)
- [src/test/sequence/src/sequence.cc](src/test/sequence/src/sequence.cc)

</details>



## Purpose and Scope

Sequence batching is a specialized scheduling mechanism in Triton Inference Server designed for stateful models that process sequences of correlated requests. Unlike dynamic batching (see [5.2]()) which treats each request independently, sequence batching maintains state across multiple requests that belong to the same sequence, enabling models like RNNs, LSTMs, and other stateful architectures to produce correct results.

This document covers the configuration, control mechanisms, scheduling strategies, and lifecycle management of sequences. For general batching concepts, see [5.2](). For overall request processing, see [5.1]().

## Overview

Sequence batching allows a model to process multiple independent sequences concurrently while maintaining separate state for each sequence. Each sequence is identified by a correlation ID and controlled through special control inputs that mark sequence boundaries and lifecycle events.

### Key Concepts

| Concept | Description |
|---------|-------------|
| **Sequence** | A series of inference requests with the same correlation ID that share state |
| **Correlation ID** | Unique identifier (int64 or string) that groups requests into sequences |
| **Sequence Slot** | A dedicated execution context for one sequence; number limited by configuration |
| **Control Inputs** | Special inputs (START, END, READY, CORRID) that manage sequence lifecycle |
| **Implicit State** | Internal model state maintained across requests in a sequence |

Sources: [qa/L0_sequence_batcher/sequence_batcher_test.py:1-120](), [qa/L0_sequence_batcher/test.sh:176-182]()

## Control Inputs

Sequence batching uses four special control inputs to manage sequence lifecycle. These are regular model input tensors named in the `config.pbtxt`; the scheduler fills them with the appropriate values before each model execution. The model receives them as ordinary tensors.

### Control Input Types

```mermaid
graph LR
    subgraph "Control Inputs"
        START["START<br/>(CONTROL_SEQUENCE_START)"]
        END["END<br/>(CONTROL_SEQUENCE_END)"]
        READY["READY<br/>(CONTROL_SEQUENCE_READY)"]
        CORRID["CORRID<br/>(CONTROL_SEQUENCE_CORRID)"]
    end
    
    subgraph "Sequence Lifecycle"
        INIT["Sequence<br/>Initialization"]
        EXEC["Request<br/>Execution"]
        TERM["Sequence<br/>Termination"]
    end
    
    START --> INIT
    CORRID --> INIT
    READY --> EXEC
    END --> TERM
```

| Control Input | Data Type | Purpose |
|---------------|-----------|---------|
| `CONTROL_SEQUENCE_START` | boolean/int32 | Marks the first request in a sequence; initializes state |
| `CONTROL_SEQUENCE_END` | boolean/int32 | Marks the last request in a sequence; triggers cleanup |
| `CONTROL_SEQUENCE_READY` | boolean/int32 | Indicates request is ready for execution (optional) |
| `CONTROL_SEQUENCE_CORRID` | int64/string | Correlation ID identifying the sequence |

### Control Input Configuration

Control inputs are declared in the `sequence_batching.control_input` field of `config.pbtxt`. Each entry maps a model input tensor name to a control kind. The scheduler writes the control values into those tensors at execution time.

```
sequence_batching {
  control_input [
    {
      name: "START"
      control [
        {
          kind: CONTROL_SEQUENCE_START
          int32_false_true: [ 0, 1 ]
        }
      ]
    },
    {
      name: "END"
      control [
        {
          kind: CONTROL_SEQUENCE_END
          int32_false_true: [ 0, 1 ]
        }
      ]
    },
    {
      name: "READY"
      control [
        {
          kind: CONTROL_SEQUENCE_READY
          int32_false_true: [ 0, 1 ]
        }
      ]
    },
    {
      name: "CORRID"
      control [
        {
          kind: CONTROL_SEQUENCE_CORRID
          data_type: TYPE_UINT64
        }
      ]
    }
  ]
}
```

The `data_type` for `CONTROL_SEQUENCE_CORRID` may be `TYPE_UINT64` (integer correlation ID) or `TYPE_STRING` (string correlation ID), depending on what the client sends.

Sources: [qa/L0_sequence_batcher/test.sh:243-276](), [qa/L0_sequence_batcher/sequence_batcher_test.py:169-289](), [qa/L0_sequence_batcher/sequence_batcher_test.py:374-447]()

## Sequence Batching Configuration

### Basic Configuration Structure

Sequence batching is configured in the model's `config.pbtxt` using the `sequence_batching` block. Exactly one of `direct` or `oldest` must be specified as the scheduling strategy.

```
name: "sequence_model"
max_batch_size: 4
sequence_batching {
  max_sequence_idle_microseconds: 5000000
  
  # Scheduling strategy: choose one
  direct { }
  # oldest { }
  
  # Control inputs
  control_input [ ... ]
  
  # State configuration (for implicit state models)
  state [ ... ]
}
```

### Configuration Parameters

| Parameter | Scope | Description | Default |
|-----------|-------|-------------|---------|
| `max_sequence_idle_microseconds` | global | Maximum time a sequence can be idle before cleanup | 5000000 (5s) |
| `oldest.max_candidate_sequences` | oldest | Maximum number of candidate sequences waiting for a slot | — |
| `oldest.max_queue_delay_microseconds` | oldest | Maximum delay before forcing batch execution | 0 |
| `direct.max_queue_delay_microseconds` | direct | Maximum delay before forcing batch execution | 0 |
| `direct.minimum_slot_utilization` | direct | Minimum fraction of slots with ready requests before executing | 0.0 |
| `preserve_ordering` | global | Whether to return responses in request order | false |

The tests in [qa/L0_sequence_batcher/test.sh:330-345]() use `_max_sequence_idle_ms = 5000` (see `sequence_batcher_test.py` line 110) for timeout validation.

Sources: [qa/L0_sequence_batcher/test.sh:330-345](), [qa/L0_sequence_batcher/sequence_batcher_test.py:110-154]()

## Scheduling Strategies

Sequence batching supports two scheduling strategies for managing how sequences are assigned to execution slots: **Direct** and **Oldest**.

### Direct Strategy

The **direct strategy** assigns each sequence to a fixed slot. The same correlation ID is always routed to the same slot on a given model instance. The slot is selected when a sequence begins (`START=1`), and subsequent requests with the same correlation ID are routed to that slot without lookup overhead.

**Direct Strategy Configuration:**

```
sequence_batching {
  direct {
    max_queue_delay_microseconds: 3000000
    minimum_slot_utilization: 0.5
  }
}
```

The test setup in [qa/L0_sequence_batcher/test.sh:334-344]() configures `queue_delay_models` variants with `minimum_slot_utilization` values of `0`, `0.5`, and `1` to validate the different delay behaviors.

**Characteristics:**
- Deterministic slot assignment per sequence start
- Low per-request routing overhead
- Potential for slot imbalance with skewed correlation ID distribution

### Oldest Strategy

The **oldest strategy** maintains a candidate pool. Sequences wait in a queue; when a slot becomes free, the sequence that has been waiting the longest is assigned to it. This is appropriate for workloads where sequences arrive unpredictably and fairness across sequences is important.

**Oldest Strategy Configuration:**

```
sequence_batching {
  oldest {
    max_candidate_sequences: 4
    max_queue_delay_microseconds: 5000000
  }
}
```

The `max_candidate_sequences` parameter bounds how many sequences can be queued waiting for a slot. This prevents unbounded memory growth under sustained load.

**Characteristics:**
- Age-based priority: older sequences execute first
- Better slot utilization for unpredictable arrival patterns
- Additional queue management overhead vs. direct strategy

**Strategy Comparison:**

```mermaid
graph LR
    subgraph "direct_strategy"
        DS_R1["req(corrID=A)"]
        DS_R2["req(corrID=B)"]
        DS_R3["req(corrID=A)"]
        DS_S1["slot_0(corrID=A)"]
        DS_S2["slot_1(corrID=B)"]
        DS_R1 --> DS_S1
        DS_R2 --> DS_S2
        DS_R3 --> DS_S1
    end

    subgraph "oldest_strategy"
        OS_Q["wait_queue(FIFO)"]
        OS_S1["slot_0(available)"]
        OS_S2["slot_1(busy)"]
        OS_Q -->|"oldest_first"| OS_S1
        OS_Q -.->|"waits"| OS_S2
    end
```

Sources: [qa/L0_sequence_batcher/test.sh:330-372](), [qa/L0_sequence_batcher/sequence_batcher_test.py:584-643]()

## Sequence Slots and Lifecycle

### Slot Management

Each model instance has a fixed number of **sequence slots** equal to its `max_batch_size`. Total concurrent sequences = `max_batch_size × instance_count`.

The test suite validates this with four equivalent configurations, each providing 4 total slots:

| Repository | `instance_count` | `max_batch_size` | Total Slots |
|-----------|-----------------|-----------------|-------------|
| `models0` | 4 | 0 (no-batch) | 4 |
| `models1` | 1 | 4 | 4 |
| `models2` | 2 | 2 | 4 |
| `models4` | 4 | 1 | 4 |

See [qa/L0_sequence_batcher/test.sh:176-372]() for the setup logic.

**Slot State Machine:**

```mermaid
stateDiagram-v2
    [*] --> Available: "Slot Created"
    Available --> Assigned: "New Sequence (START=1)"
    Assigned --> Executing: "Processing Request"
    Executing --> Assigned: "Request Complete (sequence continues)"
    Executing --> Idle: "Request Complete (no pending request)"
    Idle --> Executing: "New Request Arrives"
    Idle --> Available: "Timeout (max_sequence_idle_microseconds) or END=1"
    Assigned --> Available: "Sequence END=1"
    Available --> [*]: "Slot Destroyed"
```

### Sequence Lifecycle

A typical sequence progresses through the following stages:

1. **Initialization**: Client sends first request with START=true and correlation ID.
2. **Execution**: Subsequent requests with same correlation ID are routed to same slot.
3. **Idle Period**: No requests pending, but state maintained for `max_sequence_idle_microseconds`.
4. **Termination**: Client sends final request with END=true, or timeout expires.

**Example Sequence Flow:**

```mermaid
sequenceDiagram
    participant Client
    participant Scheduler as Sequence Scheduler
    participant Slot as Sequence Slot
    participant Model
    
    Client->>Scheduler: Request 1 (START=1, CORRID=42, data=x1)
    Scheduler->>Slot: Assign to Slot 2
    Slot->>Model: Initialize state, execute
    Model-->>Slot: Result 1
    Slot-->>Client: Response 1
    
    Client->>Scheduler: Request 2 (CORRID=42, data=x2)
    Scheduler->>Slot: Route to Slot 2
    Slot->>Model: Execute with state
    Model-->>Slot: Result 2
    Slot-->>Client: Response 2
    
    Note over Slot: Idle period (< timeout)
    
    Client->>Scheduler: Request 3 (END=1, CORRID=42, data=x3)
    Scheduler->>Slot: Route to Slot 2
    Slot->>Model: Execute with state
    Model-->>Slot: Result 3
    Slot-->>Client: Response 3
    Slot->>Slot: Cleanup state, mark available
```

Sources: [qa/common/sequence_util.py:82-195](), [qa/L0_sequence_batcher/sequence_batcher_test.py:169-289]()

## Implicit State Management

For models that maintain state internally (e.g., RNNs with hidden states), Triton supports **implicit state** where the model framework manages state directly without explicit state tensors in the API.

### Implicit State Configuration

```
sequence_batching {
  state [
    {
      input_name: "INPUT"
      output_name: "OUTPUT"
      data_type: TYPE_FP32
      dims: [ 128 ]
      
      # Optional: initial state from file
      initial_state {
        data_file: "initial_state.bin"
        name: "initial_state"
      }
      
      # Optional: zero initialization
      initial_state {
        zero_data: true
        name: "zero_initial_state"
      }
    }
  ]
}
```

### State Initialization Options

| Option | `config.pbtxt` field | Description |
|--------|----------------------|-------------|
| **Zero Data** | `initial_state { zero_data: true }` | Initialize state tensors with zeros at sequence start |
| **Data File** | `initial_state { data_file: "filename" }` | Load initial state from binary file |

**State File Format:**
- Raw binary file matching the tensor's dtype and shape.
- Placed in `<model_dir>/initial_state/` subdirectory.
- Example from tests: `echo -n -e "\\x64\\x00\\x00\\x00" > input_state_data` creates a 4-byte file representing the int32 value `100` in little-endian format.

The `INITIAL_STATE_FILE` and `INITIAL_STATE_ZERO` test flags in [qa/L0_sequence_batcher/test.sh:163-169]() switch between these modes. Both cannot be enabled simultaneously.

Sources: [qa/L0_sequence_batcher/test.sh:278-407](), [qa/L0_sequence_batcher/sequence_batcher_test.py:155-168]()

## Request Processing Flow

**Sequence Request Lifecycle:**

```mermaid
graph TB
    subgraph "Request Reception"
        REQ["incoming_request(corrID, data)"]
        PARSE["parse CONTROL_SEQUENCE_* tensors"]
    end

    subgraph "Sequence Identification"
        CHECK_NEW["START=1?"]
        CHECK_EXIST["lookup existing slot for corrID"]
        FIND_SLOT["find available slot"]
    end

    subgraph "Slot Assignment"
        DIRECT_MAP["direct: assign fixed slot for corrID"]
        OLDEST_QUEUE["oldest: enqueue in max_candidate_sequences pool"]
    end

    subgraph "Batch Formation"
        COLLECT["collect ready slots"]
        BATCH_CHECK["check minimum_slot_utilization"]
        WAIT_DELAY["wait max_queue_delay_microseconds"]
    end

    subgraph "Execution"
        FILL_CTRL["fill control tensors (START/END/READY/CORRID)"]
        EXEC_MODEL["model execute (batch of slots)"]
        UPDATE_STATE["update implicit state tensors"]
        CHECK_END["END=1?"]
    end

    subgraph "Completion"
        RETURN_RESP["InferResponseComplete callback"]
        CLEANUP["release slot, clear state"]
    end

    REQ --> PARSE
    PARSE --> CHECK_NEW
    CHECK_NEW -->|"yes"| FIND_SLOT
    CHECK_NEW -->|"no"| CHECK_EXIST
    CHECK_EXIST --> DIRECT_MAP
    CHECK_EXIST --> OLDEST_QUEUE
    FIND_SLOT --> DIRECT_MAP
    FIND_SLOT --> OLDEST_QUEUE
    DIRECT_MAP --> COLLECT
    OLDEST_QUEUE --> COLLECT
    COLLECT --> BATCH_CHECK
    BATCH_CHECK -->|"threshold met"| FILL_CTRL
    BATCH_CHECK -->|"threshold not met"| WAIT_DELAY
    WAIT_DELAY --> FILL_CTRL
    FILL_CTRL --> EXEC_MODEL
    EXEC_MODEL --> UPDATE_STATE
    UPDATE_STATE --> CHECK_END
    CHECK_END -->|"yes"| RETURN_RESP
    CHECK_END -->|"no"| RETURN_RESP
    RETURN_RESP --> CLEANUP
```

### Queue Delay and Slot Utilization

The `max_queue_delay_microseconds` and `minimum_slot_utilization` parameters control when a batch is executed:

- **max_queue_delay_microseconds**: Maximum time to wait for additional requests before executing.
- **minimum_slot_utilization**: Minimum fraction of slots that must have ready requests (0.0 to 1.0).

**Example Scenarios:**

| Scenario | Active Slots | Total Slots | Utilization | Action |
|----------|--------------|-------------|-------------|--------|
| Full utilization | 4 | 4 | 1.0 | Execute immediately |
| Half utilization, min=0.5 | 2 | 4 | 0.5 | Execute immediately |
| Half utilization, min=0.75 | 2 | 4 | 0.5 | Wait for queue delay |
| Single slot, any min | 1 | 4 | 0.25 | Wait for queue delay or timeout |

Sources: [qa/L0_sequence_batcher/test.sh:330-372](), [qa/L0_sequence_batcher/sequence_batcher_test.py:720-771]()

## Sequence Timeout and Error Handling

### Timeout Behavior

Sequences are automatically terminated if:
1. No requests received for `max_sequence_idle_microseconds`.
2. Slot becomes available and sequence needs to be evicted.
3. Server receives END flag.

**Timeout Configuration:**

```
sequence_batching {
  max_sequence_idle_microseconds: 5000000  # 5 seconds
}
```

### Error Conditions

| Error Condition | Error Message | Resolution |
|-----------------|---------------|------------|
| Batch size > 1 | "inference request must specify batch-size 1 due to requirements of sequence batcher" | Use batch_size=1 for each sequence |
| Missing correlation ID | "inference request must specify correlation ID" | Add correlation_id to request |
| Slot exhaustion | Queued until slot available | Increase max_batch_size or reduce concurrent sequences |
| Sequence timeout | Sequence terminated, state cleared | Send requests within idle timeout |

Sources: [qa/L0_sequence_batcher/sequence_batcher_test.py:291-372](), [qa/L0_sequence_batcher/sequence_batcher_test.py:374-447]()

## Preserve Ordering

The `preserve_ordering` field controls whether responses within a sequence are returned in the same order as the requests.

```
sequence_batching {
  preserve_ordering: true
}
```

| Value | Behavior |
|-------|----------|
| `true` | Responses returned strictly in request order. |
| `false` | Responses returned as soon as each is ready (lower latency possible). |

The `SequenceBatcherPreserveOrderingTest` in [qa/L0_sequence_batcher/sequence_batcher_test.py]() tests this using Python models (`seqpy_preserve_ordering_*` and `seqpy_no_preserve_ordering_*`) in both coupled and decoupled transaction modes. Models are set up in [qa/L0_sequence_batcher/test.sh:840-914]() using the `sequence_py` python model template from `qa/python_models/sequence_py/`.

Sources: [qa/L0_sequence_batcher/test.sh:832-914]()

## Testing and Validation

The sequence batcher implementation is extensively tested through multiple test suites:

### Test Coverage

| Test Category | Test File | Key Tests |
|---------------|-----------|-----------|
| Basic functionality | [qa/L0_sequence_batcher/sequence_batcher_test.py:169-289]() | Simple sequences, length-1 sequences |
| Batch size validation | [qa/L0_sequence_batcher/sequence_batcher_test.py:291-372]() | Error handling for batch_size > 1 |
| Control inputs | [qa/L0_sequence_batcher/sequence_batcher_test.py:374-548]() | Missing START, END, correlation ID |
| Scheduling strategies | [qa/L0_sequence_batcher/sequence_batcher_test.py:584-771]() | Direct vs oldest, backlog handling |
| Queue delay | [qa/L0_sequence_batcher/test.sh:716-771]() | max_queue_delay, minimum_slot_utilization |
| Implicit state | [qa/L0_sequence_batcher/test.sh:229-283]() | Initial state from file or zero |
| Timeout behavior | [qa/L0_sequence_batcher/sequence_batcher_test.py:136-195]() | Sequence idle timeout |

### Test Model Repository Setup

The test infrastructure creates multiple model configurations to validate different scenarios:

- **models0**: 4 instances with batch_size=0 (no batching).
- **models1**: 1 instance with batch_size=4.
- **models2**: 2 instances with batch_size=2.
- **models4**: 4 instances with batch_size=1.
- **modelsv**: Variable-size tensor models.
- **queue_delay_models**: Models with different queue delay configurations.

Sources: [qa/L0_sequence_batcher/test.sh:176-372](), [qa/L0_sequence_batcher/sequence_batcher_test.py:1-120]()

---

# Page: Response Caching

# Response Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user_guide/response_cache.md](docs/user_guide/response_cache.md)
- [qa/L0_response_cache/generate_random_data.py](qa/L0_response_cache/generate_random_data.py)
- [qa/L0_response_cache/models/decoupled_cache/config.pbtxt](qa/L0_response_cache/models/decoupled_cache/config.pbtxt)
- [qa/L0_response_cache/models/identity_cache/config.pbtxt](qa/L0_response_cache/models/identity_cache/config.pbtxt)
- [qa/L0_response_cache/test.sh](qa/L0_response_cache/test.sh)

</details>



Response caching allows Triton Inference Server to store inference responses and reuse them for identical future requests. When enabled on a model, responses are keyed by a hash of the request inputs. Subsequent identical requests are served from the cache without executing the model backend.

For information about other inference optimization features, see [Dynamic Batching](5.2) and [Sequence Batching](5.3). For model configuration fields, see [Model Configuration](4.2).

## Overview

Response caching operates at the model level, where each model can independently enable or disable caching. When a request arrives for a cache-enabled model, Triton generates a cache key based on the request inputs and checks if a matching response exists in the cache. On a cache hit, the stored response is returned immediately. On a cache miss, the request proceeds to normal inference execution, and the response is inserted into the cache for future use.

Triton uses the `TRITONCACHE` API to communicate with cache implementations. These implementations are shared libraries loaded at runtime [docs/user_guide/response_cache.md:102-108]().

Two cache backend implementations are supported out of the box:

| Backend | Storage | Eviction | Use Case |
|---------|---------|----------|----------|
| `local` | In-process CPU memory | LRU | Single-instance deployments [docs/user_guide/response_cache.md:124-132]() |
| `redis` | External Redis server | Redis policy | Multi-instance / distributed deployments [docs/user_guide/response_cache.md:133-152]() |

**Response Cache Request Flow**

```mermaid
graph TD
    A["InferenceRequest"] --> B{"response_cache\nenabled in\nconfig.pbtxt?"}
    B -->|No| C["Execute backend\n(scheduler)"]
    B -->|Yes| D["Hash inputs\n→ cache key"]
    D --> E{"Lookup\nin cache"}
    E -->|"cache_hit"| F["Return cached\nInferenceResponse"]
    E -->|"cache_miss"| C
    C --> G["Insert response\ninto cache"]
    G -->|"insertion failure\n(e.g. entry too large)"| H["Log error,\ncontinue normally"]
    G -->|success| I["Return response\nto client"]
    F --> I
```

Sources: [docs/user_guide/response_cache.md:31-51](), [qa/L0_response_cache/test.sh:378-382]()

**Cache and Model Configuration Entities**

```mermaid
graph LR
    subgraph "Server Startup (main.cc)"
        F1["--cache-config=local,size=N"]
        F2["--cache-config=redis,host=H,port=P"]
        F3["--response-cache-byte-size=N\n(deprecated)"]
    end
    subgraph "ModelConfig (config.pbtxt)"
        M["response_cache {\n  enable: true\n}"]
    end
    subgraph "TRITONSERVER_InferenceStatistics"
        S1["cache_hit"]
        S2["cache_miss"]
    end
    F1 --> LC["libtritoncache_local.so"]
    F2 --> RC["libtritoncache_redis.so"]
    F3 --> LC
    M --> LC
    M --> RC
    LC --> S1
    LC --> S2
    RC --> S1
    RC --> S2
```

Sources: [docs/user_guide/response_cache.md:59-78](), [docs/user_guide/response_cache.md:109-114]()

## Cache Backend Implementations

### Local Memory Cache

The local cache stores responses in the Triton server's process memory using an LRU eviction policy. Size is fixed at startup. When full, the least recently used entries are evicted [docs/user_guide/response_cache.md:124-132]().

```bash
# Preferred style
tritonserver --cache-config local,size=1048576

# Legacy style (deprecated)
tritonserver --response-cache-byte-size 1048576
```

Sources: [docs/user_guide/response_cache.md:61-70](), [qa/L0_response_cache/test.sh:256-264]()

### Redis Cache

The Redis backend uses an external Redis server, enabling shared caching across multiple Triton instances. The `redis_cache` implementation acts as a Redis client [docs/user_guide/response_cache.md:133-152]().

```bash
tritonserver --cache-config redis,host=localhost \
             --cache-config redis,port=6379
```

Redis authentication is supported via CLI arguments or environment variables:

| Method | Keys / Variables |
|--------|------|
| `--cache-config` | `redis,password=<secret>` |
| Environment variable | `REDISCLI_AUTH` (for tests), `TRITONCACHE_REDIS_PASSWORD` |

Sources: [qa/L0_response_cache/test.sh:117-130](), [qa/L0_response_cache/test.sh:276-355]()

## Model-Level Configuration

Response caching must be explicitly enabled per model in `config.pbtxt` [docs/user_guide/response_cache.md:82-98]():

```protobuf
# config.pbtxt
response_cache {
  enable: true
}
```

### Ensemble Models

Caching can be enabled at multiple levels in an ensemble pipeline. The behavior depends on which models have `response_cache { enable: true }` [qa/L0_response_cache/test.sh:79-82]().

**Ensemble Cache Behavior**

| Ensemble Enabled | Composing Enabled | Cache Hit Location | Effect |
|---|---|---|---|
| Yes | No | Ensemble model stats | Entire pipeline output cached; composing models not invoked on hit |
| No | Yes | Composing model stats | Individual composing model outputs cached; ensemble itself not cached |
| Yes | Yes | Ensemble model stats only | Ensemble-level cache takes priority; composing models not invoked on ensemble hit |

**Ensemble Cache Execution Paths**

```mermaid
graph TD
    subgraph "Ensemble Model (e.g. simple_onnx)"
        EI["Ensemble Request"] --> EL{"Ensemble\nCache Hit?"}
        EL -->|"Yes"| ER["Return Cached\nEnsemble Response"]
        EL -->|"No"| CM["Call Composing Model"]
    end
    subgraph "Composing Model (e.g. onnx_float32)"
        CM --> CL{"Composing\nCache Hit?"}
        CL -->|"Yes"| CR["Return Cached\nComposing Response"]
        CL -->|"No"| CE["Execute Backend"]
        CE --> CI["Insert into Cache"]
    end
    CR --> EA["Assemble Output"]
    CI --> EA
    EA --> EI2["Insert Ensemble\nOutput into Cache"]
    EI2 --> ER
```

Sources: [qa/L0_response_cache/test.sh:217-246]()

## Cache Key Generation

The cache key is a hash derived from the *inference request*, which includes [docs/user_guide/response_cache.md:33-41]():
- Model name and version
- Input tensor names, shapes, and datatypes
- Raw input tensor data

Any difference in inputs produces a distinct key. The cache does not perform partial matching; only exact matches produce a `cache_hit` [docs/user_guide/response_cache.md:43-51]().

Sources: [docs/user_guide/response_cache.md:31-51]()

## Limitations

### Decoupled Models Not Supported

Response caching is incompatible with decoupled models (`model_transaction_policy { decoupled: true }`). If `response_cache { enable: true }` is set on a decoupled model, the server fails model loading [qa/L0_response_cache/models/decoupled_cache/config.pbtxt:44-49]().

```bash
# Example error message
response cache does not currently support decoupled
```

Sources: [qa/L0_response_cache/test.sh:188-214](), [qa/L0_response_cache/test.sh:358-361]()

### Cache Size and Insertion Failures

If the cache (e.g., `local`) is too small to accommodate a given response, cache insertion fails. Triton logs an error but inference completes normally. Subsequent identical requests will continue to result in a `cache_miss` [qa/L0_response_cache/test.sh:378-382]().

Sources: [qa/L0_response_cache/test.sh:378-382]()

## Memory Management and Testing

The cache implementation is validated for memory leaks using Valgrind Massif. The test maximizes `cache_miss` events by sending unique random inputs [qa/L0_response_cache/generate_random_data.py:34-42]().

**Memory Growth Validation Process**

```mermaid
graph LR
    A["Start Server\nwith Massif"] --> B["generate_random_data.py\nUnique Inputs"]
    B --> C["perf_analyzer\nIdentity Model"]
    C --> D["Stop Server"]
    D --> E["Analyze Massif Output"]
    E --> F{"Growth <= 2MB?"}
    F -->|Pass| G["Success"]
    F -->|Fail| H["Failure"]
```

Sources: [qa/L0_response_cache/test.sh:385-484](), [qa/L0_response_cache/generate_random_data.py:1-59]()

## Configuration Examples

### Local Cache with 10MB Size
```bash
tritonserver --cache-config local,size=10485760
```

### Redis Cache with Host/Port
```bash
tritonserver --cache-config redis,host=127.0.0.1 --cache-config redis,port=6379
```

### Model Config (config.pbtxt)
```protobuf
# qa/L0_response_cache/models/identity_cache/config.pbtxt:27-47
backend: "identity"
max_batch_size: 0
input [ { name: "INPUT0", data_type: TYPE_FP32, dims: [ -1 ] } ]
output [ { name: "OUTPUT0", data_type: TYPE_FP32, dims: [ -1 ] } ]
response_cache {
  enable: True
}
```

Sources: [qa/L0_response_cache/models/identity_cache/config.pbtxt:27-47](), [docs/user_guide/response_cache.md:61-70]()

---

# Page: Backends

# Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.sdk](Dockerfile.sdk)
- [README.md](README.md)
- [TRITON_VERSION](TRITON_VERSION)
- [build.py](build.py)
- [deploy/aws/values.yaml](deploy/aws/values.yaml)
- [deploy/gcp/values.yaml](deploy/gcp/values.yaml)
- [deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml](deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml)
- [deploy/gke-marketplace-app/server-deployer/build_and_push.sh](deploy/gke-marketplace-app/server-deployer/build_and_push.sh)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml)
- [deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml](deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml)
- [deploy/gke-marketplace-app/server-deployer/schema.yaml](deploy/gke-marketplace-app/server-deployer/schema.yaml)
- [docs/customization_guide/build.md](docs/customization_guide/build.md)
- [docs/customization_guide/test.md](docs/customization_guide/test.md)
- [docs/user_guide/custom_operations.md](docs/user_guide/custom_operations.md)

</details>



Backends are the extensible components of Triton Inference Server that enable model execution for various machine learning frameworks. They provide a unified interface between the Triton core system and specific model formats, allowing Triton to serve models from frameworks like TensorRT, PyTorch, ONNX Runtime, TensorFlow, and custom implementations.

This page serves as a high-level landing page for Triton's backend architecture and individual backend documentation.

## Backend Architecture

Backends serve as the bridge between Triton's core server and the framework-specific model implementation. Each backend is a shared library loaded by Triton's core at runtime. The core interacts with backends through a C API, allowing for a decoupled development cycle where backends can be updated or added without modifying the main server binary.

For a deep dive into the C API, shared library loading, and the directory structure required for backend discovery, see **[Backend Architecture](#6.1)**.

### System-to-Code Mapping: Backend Loading
The following diagram illustrates how the Triton Core identifies and loads backend shared libraries based on the model configuration.

```mermaid
graph TD
    subgraph "Triton Core (C++ Space)"
        Main["main.cc"]
        Server["TRITONSERVER_Server"]
        ModelConfig["ModelConfig (config.pbtxt)"]
        BackendMgr["BackendManager"]
    end

    subgraph "Filesystem Space"
        BackendDir["/opt/tritonserver/backends/"]
        LibPython["python/libtriton_python.so"]
        LibTRT["tensorrt/libtriton_tensorrt.so"]
    end

    Main -->|"--backend-directory"| Server
    Server --> BackendMgr
    ModelConfig -->| "backend: 'python'" | BackendMgr
    BackendMgr -->| "dlopen()" | LibPython
    ModelConfig -->| "backend: 'tensorrt'" | BackendMgr
    BackendMgr -->| "dlopen()" | LibTRT
```
Sources:
- [build.py:84-90]()
- [README.md:61-64]()

## Python Backend

The Python backend allows users to implement custom logic and models using a native Python interface. It is highly flexible and supports advanced features like Business Logic Scripting (BLS), which allows one model to call another within the same server instance.

**Key Features:**
*   **TritonPythonModel Interface**: Standard methods for `initialize`, `execute`, and `finalize`.
*   **Decoupled Mode**: Support for models that send zero, one, or multiple responses per request.
*   **Shared Memory**: Efficient data transfer between the Triton C++ core and the Python stub process.

For details on implementing Python models, BLS, and managing multi-version Python environments, see **[Python Backend](#6.2)**.

Sources:
- [README.md:63-68]()

## TensorRT Backend

The TensorRT backend provides high-performance inference for NVIDIA GPUs by executing TensorRT engine plans. It is optimized for low latency and high throughput.

**Key Features:**
*   **Optimization Profiles**: Handling dynamic input shapes via TensorRT profiles.
*   **Execution Accelerators**: Integration with various hardware features.
*   **Model Autofill**: Automatic generation of `config.pbtxt` from the `.plan` file.

For details on building engines, optimization profiles, and shape tensor handling, see **[TensorRT Backend](#6.3)**.

Sources:
- [README.md:39-40]()
- [build.py:73-82]()

## ONNX Runtime Backend

The ONNX Runtime backend enables execution of ONNX models across various hardware backends (CPU, CUDA, OpenVINO). It is a versatile choice for cross-platform deployment.

**Key Features:**
*   **Execution Providers**: Support for CUDA, CPU, and OpenVINO execution.
*   **Dynamic Batching**: Native support for combining requests.
*   **Configuration**: Extensive options for thread pool sizes and memory limits.

For details on configuration options, data type support, and OpenVINO integration, see **[ONNX Runtime Backend](#6.4)**.

Sources:
- [build.py:73-82]()

## Backend Integration in Build System

The Triton build system (`build.py`) orchestrates the retrieval and compilation of these backends. While some backends are considered "core" (like `ensemble`), most reside in separate repositories and are integrated during the build process.

### Code Entity Mapping: Build Configuration
This diagram shows how `build.py` maps backend names to their respective build configurations and versions.

```mermaid
graph LR
    subgraph "build.py Logic"
        MAP["DEFAULT_TRITON_VERSION_MAP"]
        FLAGS["EXTRA_BACKEND_CMAKE_FLAGS"]
        CORE["CORE_BACKENDS"]
    end

    subgraph "External Repositories"
        RepoPython["triton-inference-server/python_backend"]
        RepoTRT["triton-inference-server/tensorrt_backend"]
        RepoONNX["triton-inference-server/onnxruntime_backend"]
    end

    MAP -->| "ort_version" | RepoONNX
    CORE -->| "ensemble" | CORE
    FLAGS -->| "cmake flags" | RepoPython
    FLAGS -->| "cmake flags" | RepoTRT
```
Sources:
- [build.py:73-90]()
- [Dockerfile.sdk:112-123]()

## Summary Table

| Backend | Typical File Extension | Primary Hardware Target | Documentation |
| :--- | :--- | :--- | :--- |
| **Python** | `.py` | CPU/GPU | [Python Backend](#6.2) |
| **TensorRT** | `.plan` / `.engine` | NVIDIA GPU | [TensorRT Backend](#6.3) |
| **ONNX Runtime** | `.onnx` | CPU/GPU/OpenVINO | [ONNX Runtime Backend](#6.4) |
| **Ensemble** | N/A (Config only) | N/A | [Backend Architecture](#6.1) |

Sources:
- [README.md:37-47]()
- [build.py:84-84]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile.sdk](Dockerfile.sdk)
- [README.md](README.md)
- [TRITON_VERSION](TRITON_VERSION)
- [build.py](build.py)
- [compose.py](compose.py)
- [deploy/alibaba-cloud/README.md](deploy/alibaba-cloud/README.md)
- [deploy/aws/values.yaml](deploy/aws/values.yaml)
- [deploy/gcp/values.yaml](deploy/gcp/values.yaml)
- [deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml](deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml)
- [deploy/gke-marketplace-app/server-deployer/build_and_push.sh](deploy/gke-marketplace-app/server-deployer/build_and_push.sh)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml)
- [deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml](deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml)
- [deploy/gke-marketplace-app/server-deployer/schema.yaml](deploy/gke-marketplace-app/server-deployer/schema.yaml)
- [docs/customization_guide/build.md](docs/customization_guide/build.md)
- [docs/customization_guide/test.md](docs/customization_guide/test.md)
- [docs/user_guide/custom_operations.md](docs/user_guide/custom_operations.md)
- [qa/L0_backend_identity/identity_test.py](qa/L0_backend_identity/identity_test.py)
- [qa/L0_backend_identity/test.sh](qa/L0_backend_identity/test.sh)
- [qa/L0_custom_ops/mod_op_test.py](qa/L0_custom_ops/mod_op_test.py)
- [qa/L0_custom_ops/onnx_op_test.py](qa/L0_custom_ops/onnx_op_test.py)
- [qa/L0_custom_ops/test.sh](qa/L0_custom_ops/test.sh)
- [qa/L0_custom_ops/vision_op_test.py](qa/L0_custom_ops/vision_op_test.py)
- [qa/L0_infer/install_and_test.sh](qa/L0_infer/install_and_test.sh)
- [qa/L0_large_payload/large_payload_test.py](qa/L0_large_payload/large_payload_test.py)
- [qa/L0_large_payload/test.sh](qa/L0_large_payload/test.sh)
- [qa/L0_nullchar_string/nullchar_string_client.py](qa/L0_nullchar_string/nullchar_string_client.py)
- [qa/L0_sequence_stress/sequence_stress.py](qa/L0_sequence_stress/sequence_stress.py)
- [qa/common/gen_qa_custom_ops_models.py](qa/common/gen_qa_custom_ops_models.py)
- [qa/python_models/model_env/config.pbtxt](qa/python_models/model_env/config.pbtxt)
- [qa/python_models/model_env/model.py](qa/python_models/model_env/model.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/grpc/CMakeLists.txt](src/grpc/CMakeLists.txt)
- [src/python/CMakeLists.txt](src/python/CMakeLists.txt)
- [src/python/tritonfrontend/CMakeLists.txt](src/python/tritonfrontend/CMakeLists.txt)

</details>



## Purpose and Scope

This page describes the general Triton backend framework: how backends are defined by a C API, how they are discovered and loaded as shared libraries, how they are configured via `--backend-config`, the directory layout they follow, and how the build system integrates external backend repositories.

For details on individual backend implementations, see:
- [6.2 Python Backend]()
- [6.3 TensorRT Backend]()
- [6.4 ONNX Runtime Backend]()

For the inference pipeline that invokes backends, see [5.1 Request Processing Flow](). For model configuration that selects a backend, see [4.2 Model Configuration]().

---

## What a Backend Is

A **backend** is a dynamically loaded shared library that Triton calls to execute model inference. Each backend encapsulates all logic needed to load a model artifact and run forward passes through it. Triton itself has no embedded knowledge of TensorRT, ONNX, PyTorch, or any other framework — all of that lives in the backend shared library.

The backend receives requests from Triton's core scheduler, executes inference on them, and returns results through a defined set of callback patterns. This separation means new execution frameworks can be added to Triton without modifying the core server.

**Sources:** [README.md:49-67](), [src/CMakeLists.txt:180-185]()

---

## The Backend C API

Backends expose a fixed set of C entry points that Triton's core loads via `dlopen`/`dlsym`. The following table lists the required and optional exported functions.

| Function | Required | When Called |
|---|---|---|
| `TRITONBACKEND_Initialize` | No | When backend shared library is first loaded |
| `TRITONBACKEND_Finalize` | No | When backend shared library is unloaded |
| `TRITONBACKEND_ModelInitialize` | No | When a model using this backend is loaded |
| `TRITONBACKEND_ModelFinalize` | No | When a model is unloaded |
| `TRITONBACKEND_ModelInstanceInitialize` | No | For each model instance created |
| `TRITONBACKEND_ModelInstanceFinalize` | No | When a model instance is destroyed |
| `TRITONBACKEND_ModelInstanceExecute` | **Yes** | For each inference batch dispatched |

`TRITONBACKEND_ModelInstanceExecute` is the only mandatory export. A backend that omits the initialize/finalize functions simply has those phases skipped.

The full API contract is defined in the `triton-inference-server/backend` repository. Each backend CMake build links against the backend utility library via the `TRITON_BACKEND_REPO_TAG` CMake variable [src/CMakeLists.txt:52-55]().

**Sources:** [build.py:85-90](), [src/CMakeLists.txt:52-55]()

---

## Backend Discovery and Loading

### Backend Directory Location

At server startup, Triton scans a configured backend directory. The default installation path is typically `/opt/tritonserver/backends`. The command-line flag `--backend-directory` overrides this path.

### Shared Library Naming and Location

Each backend occupies its own subdirectory under the backend directory. The shared library inside must follow the naming convention `libtriton_<name>.so`:

```text
/opt/tritonserver/backends/
    onnxruntime/
        libtriton_onnxruntime.so
    python/
        libtriton_python.so
    tensorrt/
        libtriton_tensorrt.so
    pytorch/
        libtriton_pytorch.so
```

Triton does not load all backends at startup. A backend is loaded on demand the first time a model specifying that backend name is requested for loading.

**Diagram: Backend Discovery and Loading Flow**
This diagram maps the natural language "Loading" process to the C API entities and filesystem structure.

```mermaid
flowchart TD
    A["tritonserver starts"] --> B["SetBackendDirectory\n('/opt/tritonserver/backends')"]
    B --> C["Model load requested\n(config.pbtxt: backend: 'onnxruntime')"]
    C --> D["Resolve path:\nbackend_dir/onnxruntime/libtriton_onnxruntime.so"]
    D --> E["dlopen('libtriton_onnxruntime.so')"]
    E --> F["dlsym: 'TRITONBACKEND_Initialize'\n(optional)"]
    F --> G["dlsym: 'TRITONBACKEND_ModelInitialize'\n(optional)"]
    G --> H["dlsym: 'TRITONBACKEND_ModelInstanceInitialize'\n(optional)"]
    H --> I["Model instance ready for inference"]
    I --> J["'TRITONBACKEND_ModelInstanceExecute'\n(per-request dispatch)"]
```

**Sources:** [compose.py:112-125](), [build.py:554-565]()

---

## Core Backends vs. External Backends

Triton distinguishes between backends that are part of the core build and those that are external repositories.

| Category | Examples | Build Integration |
|---|---|---|
| **Core Backends** | `ensemble` | Built as part of the main server build [build.py:84](). |
| **External Backends** | `python`, `onnxruntime`, `pytorch`, `openvino`, `tensorrtllm` | Cloned from separate repos and built as shared libraries [build.py:554-629](). |

The `CORE_BACKENDS` list in `build.py` defines which backends are treated as core:
```python
CORE_BACKENDS = ["ensemble"]
```
[build.py:84]()

### External Backend Repositories

The build system clones external backends using the organization defined in `TRITON_REPO_ORGANIZATION` [src/CMakeLists.txt:43]().

| Backend Name | Repository | CMake Variable for Tag |
|---|---|---|
| `onnxruntime` | `onnxruntime_backend` | `TRITON_BACKEND_REPO_TAG` |
| `python` | `python_backend` | `TRITON_BACKEND_REPO_TAG` |
| `pytorch` | `pytorch_backend` | `TRITON_BACKEND_REPO_TAG` |
| `tensorrtllm` | `tensorrt_llm_backend` | `TRITON_BACKEND_REPO_TAG` |

**Sources:** [build.py:84](), [src/CMakeLists.txt:41-55](), [build.py:554-629]()

---

## Build System Integration

The `build.py` script orchestrates the compilation of backends. It generates CMake flags that are passed to each backend's build system to ensure compatibility with the server core.

### Standard CMake Arguments
Every external backend receives a common set of CMake variables [build.py:558-629]():

| CMake Variable | Purpose |
|---|---|
| `TRITON_COMMON_REPO_TAG` | Version for common utility code [src/CMakeLists.txt:44]() |
| `TRITON_CORE_REPO_TAG` | Version for the core server API [src/CMakeLists.txt:49]() |
| `TRITON_BACKEND_REPO_TAG` | Version for the backend C API headers [src/CMakeLists.txt:54]() |
| `TRITON_ENABLE_GPU` | Enables/Disables CUDA support [src/CMakeLists.txt:66]() |

**Diagram: Build Orchestration to Artifact Generation**
This diagram bridges the `build.py` logic to the resulting `libtriton_<name>.so` files.

```mermaid
flowchart LR
    subgraph "build.py Orchestrator"
        A["backend_cmake_args()"] --> B["'cmake' configure"]
        B --> C["'cmake --build'"]
    end
    
    subgraph "Filesystem Artifacts"
        C --> D["/opt/tritonserver/backends/"]
        D --> E["python/libtriton_python.so"]
        D --> F["onnxruntime/libtriton_onnxruntime.so"]
    end

    subgraph "Server Core Build"
        G["src/CMakeLists.txt"] --> H["'tritonserver' executable"]
        H -.-> I["Loads via dlopen()"]
    end
    
    I --> E
    I --> F
```

**Sources:** [build.py:558-629](), [src/CMakeLists.txt:27-55](), [compose.py:112-125]()

---

## Backend Configuration (`--backend-config`)

Triton supports per-backend and global configuration parameters passed via the `--backend-config` flag.

### Syntax
```bash
--backend-config=[<backend_name>,]<key>=<value>
```
- If `<backend_name>` is omitted, the setting is global.
- If `<backend_name>` is specified, it applies only to that backend.

### Implementation in Core
The server parses these flags and provides them to the backend during `TRITONBACKEND_Initialize`. This allows users to tune backend-specific behavior (like execution provider settings for ONNX Runtime or interpreter paths for Python) without changing the model configuration files.

**Sources:** [build.py:86-90](), [deploy/gke-marketplace-app/server-deployer/schema.yaml:93-96]()

---

## Relationship Between Backend, Model, and Instance

The object hierarchy within Triton manages the lifecycle of backends from the shared library level down to individual execution instances.

| Entity | C API Handle | Scope |
|---|---|---|
| **Backend** | `TRITONBACKEND` | Represents the loaded `.so` library. Shared by all models using this backend. |
| **Model** | `TRITONBACKEND_Model` | Represents a specific model (e.g., `resnet50`). |
| **Instance** | `TRITONBACKEND_ModelInstance` | Represents a specific execution context (e.g., a copy of the model on GPU 0). |

When an inference request arrives, the scheduler groups requests into a batch and calls `TRITONBACKEND_ModelInstanceExecute` on the appropriate instance.

**Sources:** [src/CMakeLists.txt:180-185](), [build.py:554-565]()

---

# Page: Python Backend

# Python Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qa/L0_backend_bls/test.sh](qa/L0_backend_bls/test.sh)
- [qa/L0_backend_python/argument_validation/test.sh](qa/L0_backend_python/argument_validation/test.sh)
- [qa/L0_backend_python/bls/test.sh](qa/L0_backend_python/bls/test.sh)
- [qa/L0_backend_python/common.sh](qa/L0_backend_python/common.sh)
- [qa/L0_backend_python/custom_metrics/test.sh](qa/L0_backend_python/custom_metrics/test.sh)
- [qa/L0_backend_python/decoupled/decoupled_test.py](qa/L0_backend_python/decoupled/decoupled_test.py)
- [qa/L0_backend_python/decoupled/models/decoupled_bls/1/model.py](qa/L0_backend_python/decoupled/models/decoupled_bls/1/model.py)
- [qa/L0_backend_python/decoupled/models/decoupled_bls/config.pbtxt](qa/L0_backend_python/decoupled/models/decoupled_bls/config.pbtxt)
- [qa/L0_backend_python/decoupled/models/decoupled_bls_stream/1/model.py](qa/L0_backend_python/decoupled/models/decoupled_bls_stream/1/model.py)
- [qa/L0_backend_python/decoupled/models/decoupled_bls_stream/config.pbtxt](qa/L0_backend_python/decoupled/models/decoupled_bls_stream/config.pbtxt)
- [qa/L0_backend_python/decoupled/models/decoupled_execute_error/1/model.py](qa/L0_backend_python/decoupled/models/decoupled_execute_error/1/model.py)
- [qa/L0_backend_python/decoupled/models/decoupled_execute_error/config.pbtxt](qa/L0_backend_python/decoupled/models/decoupled_execute_error/config.pbtxt)
- [qa/L0_backend_python/decoupled/models/decoupled_raise_exception/1/model.py](qa/L0_backend_python/decoupled/models/decoupled_raise_exception/1/model.py)
- [qa/L0_backend_python/decoupled/models/decoupled_raise_exception/config.pbtxt](qa/L0_backend_python/decoupled/models/decoupled_raise_exception/config.pbtxt)
- [qa/L0_backend_python/decoupled/models/decoupled_return_response_error/1/model.py](qa/L0_backend_python/decoupled/models/decoupled_return_response_error/1/model.py)
- [qa/L0_backend_python/decoupled/models/decoupled_return_response_error/config.pbtxt](qa/L0_backend_python/decoupled/models/decoupled_return_response_error/config.pbtxt)
- [qa/L0_backend_python/decoupled/models/decoupled_send_after_close_error/1/model.py](qa/L0_backend_python/decoupled/models/decoupled_send_after_close_error/1/model.py)
- [qa/L0_backend_python/decoupled/models/decoupled_send_after_close_error/config.pbtxt](qa/L0_backend_python/decoupled/models/decoupled_send_after_close_error/config.pbtxt)
- [qa/L0_backend_python/decoupled/test.sh](qa/L0_backend_python/decoupled/test.sh)
- [qa/L0_backend_python/ensemble/test.sh](qa/L0_backend_python/ensemble/test.sh)
- [qa/L0_backend_python/env/test.sh](qa/L0_backend_python/env/test.sh)
- [qa/L0_backend_python/examples/test.sh](qa/L0_backend_python/examples/test.sh)
- [qa/L0_backend_python/io/io_test.py](qa/L0_backend_python/io/io_test.py)
- [qa/L0_backend_python/io/requested_output_model/config.pbtxt](qa/L0_backend_python/io/requested_output_model/config.pbtxt)
- [qa/L0_backend_python/io/requested_output_model/model.py](qa/L0_backend_python/io/requested_output_model/model.py)
- [qa/L0_backend_python/io/test.sh](qa/L0_backend_python/io/test.sh)
- [qa/L0_backend_python/lifecycle/lifecycle_test.py](qa/L0_backend_python/lifecycle/lifecycle_test.py)
- [qa/L0_backend_python/lifecycle/test.sh](qa/L0_backend_python/lifecycle/test.sh)
- [qa/L0_backend_python/logging/logging_test.py](qa/L0_backend_python/logging/logging_test.py)
- [qa/L0_backend_python/logging/test.sh](qa/L0_backend_python/logging/test.sh)
- [qa/L0_backend_python/model_control/model_control_test.py](qa/L0_backend_python/model_control/model_control_test.py)
- [qa/L0_backend_python/model_control/test.sh](qa/L0_backend_python/model_control/test.sh)
- [qa/L0_backend_python/model_readiness/test.sh](qa/L0_backend_python/model_readiness/test.sh)
- [qa/L0_backend_python/model_readiness/test_model_readiness.py](qa/L0_backend_python/model_readiness/test_model_readiness.py)
- [qa/L0_backend_python/model_readiness/test_models/is_ready_fn_returns_true_decoupled/config.pbtxt](qa/L0_backend_python/model_readiness/test_models/is_ready_fn_returns_true_decoupled/config.pbtxt)
- [qa/L0_backend_python/model_readiness/test_models/is_ready_fn_returns_true_decoupled/model.py](qa/L0_backend_python/model_readiness/test_models/is_ready_fn_returns_true_decoupled/model.py)
- [qa/L0_backend_python/model_readiness/test_models/readiness_coroutine_model.py](qa/L0_backend_python/model_readiness/test_models/readiness_coroutine_model.py)
- [qa/L0_backend_python/model_readiness/test_models/readiness_model.py](qa/L0_backend_python/model_readiness/test_models/readiness_model.py)
- [qa/L0_backend_python/parameters/response_parameters_test.py](qa/L0_backend_python/parameters/response_parameters_test.py)
- [qa/L0_backend_python/parameters/test.sh](qa/L0_backend_python/parameters/test.sh)
- [qa/L0_backend_python/python_test.py](qa/L0_backend_python/python_test.py)
- [qa/L0_backend_python/request_rescheduling/grpc_endpoint_test.py](qa/L0_backend_python/request_rescheduling/grpc_endpoint_test.py)
- [qa/L0_backend_python/request_rescheduling/test.sh](qa/L0_backend_python/request_rescheduling/test.sh)
- [qa/L0_backend_python/response_sender/response_sender_complete_final_test.py](qa/L0_backend_python/response_sender/response_sender_complete_final_test.py)
- [qa/L0_backend_python/response_sender/response_sender_test.py](qa/L0_backend_python/response_sender/response_sender_test.py)
- [qa/L0_backend_python/response_sender/test.sh](qa/L0_backend_python/response_sender/test.sh)
- [qa/L0_backend_python/restart/models/restart/1/model.py](qa/L0_backend_python/restart/models/restart/1/model.py)
- [qa/L0_backend_python/restart/models/restart/config.pbtxt](qa/L0_backend_python/restart/models/restart/config.pbtxt)
- [qa/L0_backend_python/restart/restart_test.py](qa/L0_backend_python/restart/restart_test.py)
- [qa/L0_backend_python/restart/test.sh](qa/L0_backend_python/restart/test.sh)
- [qa/L0_backend_python/setup_python_enviroment.sh](qa/L0_backend_python/setup_python_enviroment.sh)
- [qa/L0_backend_python/test.sh](qa/L0_backend_python/test.sh)
- [qa/L0_backend_python/variants/test.sh](qa/L0_backend_python/variants/test.sh)
- [qa/L0_backend_release/test.sh](qa/L0_backend_release/test.sh)
- [qa/L0_backend_tutorial/test.sh](qa/L0_backend_tutorial/test.sh)
- [qa/L0_batch_custom/test.sh](qa/L0_batch_custom/test.sh)
- [qa/L0_batcher/queue_timeout_test.py](qa/L0_batcher/queue_timeout_test.py)
- [qa/L0_client_build_variants/test.sh](qa/L0_client_build_variants/test.sh)
- [qa/L0_client_nobatch/client_test.py](qa/L0_client_nobatch/client_test.py)
- [qa/L0_client_nobatch/test.sh](qa/L0_client_nobatch/test.sh)
- [qa/L0_iterative_sequence/iterative_sequence_e2e.py](qa/L0_iterative_sequence/iterative_sequence_e2e.py)
- [qa/L0_iterative_sequence/models/iterative_sequence/config.pbtxt](qa/L0_iterative_sequence/models/iterative_sequence/config.pbtxt)
- [qa/L0_iterative_sequence/test.sh](qa/L0_iterative_sequence/test.sh)
- [qa/L0_perf_kaldi/test.sh](qa/L0_perf_kaldi/test.sh)
- [qa/L0_string_io/string_client_test.py](qa/L0_string_io/string_client_test.py)
- [qa/L0_string_io/test.sh](qa/L0_string_io/test.sh)
- [qa/python_models/bls/model.py](qa/python_models/bls/model.py)
- [qa/python_models/bls_async/model.py](qa/python_models/bls_async/model.py)
- [qa/python_models/bls_memory/model.py](qa/python_models/bls_memory/model.py)
- [qa/python_models/bls_memory_async/model.py](qa/python_models/bls_memory_async/model.py)
- [qa/python_models/bls_request_rescheduling/model.py](qa/python_models/bls_request_rescheduling/model.py)
- [qa/python_models/decoupled_grpc_error/config.pbtxt](qa/python_models/decoupled_grpc_error/config.pbtxt)
- [qa/python_models/decoupled_grpc_error/model.py](qa/python_models/decoupled_grpc_error/model.py)
- [qa/python_models/dlpack_square/model.py](qa/python_models/dlpack_square/model.py)
- [qa/python_models/execute_error/model.py](qa/python_models/execute_error/model.py)
- [qa/python_models/fini_error/model.py](qa/python_models/fini_error/model.py)
- [qa/python_models/identity_fp32/model.py](qa/python_models/identity_fp32/model.py)
- [qa/python_models/identity_fp32_timeout/model.py](qa/python_models/identity_fp32_timeout/model.py)
- [qa/python_models/init_args/model.py](qa/python_models/init_args/model.py)
- [qa/python_models/init_error/model.py](qa/python_models/init_error/model.py)
- [qa/python_models/iterative_sequence/config.pbtxt](qa/python_models/iterative_sequence/config.pbtxt)
- [qa/python_models/iterative_sequence/model.py](qa/python_models/iterative_sequence/model.py)
- [qa/python_models/python_version/config.pbtxt](qa/python_models/python_version/config.pbtxt)
- [qa/python_models/python_version/model.py](qa/python_models/python_version/model.py)
- [qa/python_models/pytorch_fp32_fp32/model.py](qa/python_models/pytorch_fp32_fp32/model.py)
- [qa/python_models/request_rescheduling_addsub/config.pbtxt](qa/python_models/request_rescheduling_addsub/config.pbtxt)
- [qa/python_models/response_parameters/config.pbtxt](qa/python_models/response_parameters/config.pbtxt)
- [qa/python_models/response_parameters/model.py](qa/python_models/response_parameters/model.py)
- [qa/python_models/response_parameters_bls/config.pbtxt](qa/python_models/response_parameters_bls/config.pbtxt)
- [qa/python_models/response_parameters_bls/model.py](qa/python_models/response_parameters_bls/model.py)
- [qa/python_models/response_parameters_decoupled/config.pbtxt](qa/python_models/response_parameters_decoupled/config.pbtxt)
- [qa/python_models/response_parameters_decoupled/model.py](qa/python_models/response_parameters_decoupled/model.py)
- [qa/python_models/response_sender_complete_final/config.pbtxt](qa/python_models/response_sender_complete_final/config.pbtxt)
- [qa/python_models/response_sender_complete_final/model.py](qa/python_models/response_sender_complete_final/model.py)
- [qa/python_models/response_sender_error/model.py](qa/python_models/response_sender_error/model.py)
- [qa/python_models/simple_identity_fp32/config.pbtxt](qa/python_models/simple_identity_fp32/config.pbtxt)
- [qa/python_models/string/config.pbtxt](qa/python_models/string/config.pbtxt)
- [qa/python_models/string/model.py](qa/python_models/string/model.py)
- [qa/python_models/string_fixed/config.pbtxt](qa/python_models/string_fixed/config.pbtxt)
- [qa/python_models/string_fixed/model.py](qa/python_models/string_fixed/model.py)
- [qa/python_models/string_identity/model.py](qa/python_models/string_identity/model.py)
- [qa/python_models/wrong_model/model.py](qa/python_models/wrong_model/model.py)
- [qa/python_models/wrong_return_type/config.pbtxt](qa/python_models/wrong_return_type/config.pbtxt)

</details>



This page describes the Python backend for Triton Inference Server: how to structure a Python model, the `TritonPythonModel` lifecycle interface, the `triton_python_backend_utils` (commonly imported as `pb_utils`) API, Business Logic Scripting (BLS), decoupled inference, DLPack GPU tensor support, custom Python environments, and shared memory configuration.

For the general backend loading and discovery mechanism, see [Backend Architecture](#6.1). For model configuration fields such as `instance_group`, `max_batch_size`, and `model_transaction_policy`, see [Model Configuration](#4.2).

---

## Overview

The Python backend lets you serve any Python-based inference logic as a Triton model. Each model instance runs inside a separate **stub process** (`triton_python_backend_stub`) that communicates with the Triton core over POSIX shared memory. The stub process is forked using the Python interpreter specified by the model's execution environment.

**Diagram: Python Backend Process Architecture**

```mermaid
graph TD
    TC["tritonserver (main process)"]
    SHM["POSIX shared memory\n(/dev/shm/triton_python_backend_shm*)"]
    STUB["triton_python_backend_stub\n(per model instance)"]
    MODEL["TritonPythonModel\n(model.py)"]
    PBUTILS["triton_python_backend_utils\n(pb_utils module)"]

    TC -- "request/response via" --> SHM
    SHM -- "request/response via" --> STUB
    STUB -- "calls" --> MODEL
    MODEL -- "imports" --> PBUTILS
```

Sources: [qa/L0_backend_python/test.sh:67-70](), [qa/L0_backend_python/common.sh:85-106]()

---

## Model File Structure

A Python model directory must contain a `model.py` file (or a file named by the `default_model_filename` config field) inside a version subdirectory.

```
models/
└── my_model/
    ├── config.pbtxt
    └── 1/
        └── model.py        # must define TritonPythonModel
```

Minimal `config.pbtxt`:

```
name: "my_model"
backend: "python"
max_batch_size: 8
input  [{ name: "INPUT0"  data_type: TYPE_FP32 dims: [16] }]
output [{ name: "OUTPUT0" data_type: TYPE_FP32 dims: [16] }]
```

Multi-file models are supported: all `.py` files in the version directory are available for import. Only `model.py` (or the file named by `default_model_filename`) is used as the entry point. See [qa/L0_backend_python/test.sh:126-131]() for an example.

Sources: [qa/L0_backend_python/test.sh:95-131](), [qa/L0_backend_python/test.sh:126-131]()

---

## TritonPythonModel Interface

Every Python model must define a class named `TritonPythonModel`. The backend calls specific methods at defined points in the model lifecycle.

**Diagram: TritonPythonModel Lifecycle**

```mermaid
sequenceDiagram
    participant Triton as "Triton Core"
    participant Stub as "triton_python_backend_stub"
    participant Model as "TritonPythonModel"

    Triton->>Stub: "load model"
    Stub->>Model: "auto_complete_config(auto_complete_model_config)"
    Stub->>Model: "initialize(args)"
    loop "per request batch"
        Triton->>Stub: "inference request(s)"
        Stub->>Model: "execute(requests)"
        Model-->>Stub: "list[InferenceResponse]"
        Stub-->>Triton: "responses"
    end
    Triton->>Stub: "unload model"
    Stub->>Model: "finalize()"
```

### Method Reference

| Method | Signature | Required | Purpose |
|---|---|---|---|
| `initialize` | `initialize(self, args: dict)` | No | Called once after model load. |
| `execute` | `execute(self, requests)` | Yes | Called per inference batch. Must return a list of `InferenceResponse`. |
| `finalize` | `finalize(self)` | No | Called before model unload. |
| `auto_complete_config` | `@staticmethod auto_complete_config(auto_complete_model_config)` | No | Called before `initialize` to programmatically fill model config. |

### `initialize(self, args)`

`args` is a dictionary containing configuration and environment metadata. Key keys include:

| Key | Type | Contents |
|---|---|---|
| `"model_config"` | `str` | JSON string of the model's `config.pbtxt` |
| `"model_name"` | `str` | Model name |
| `"model_version"` | `str` | Version directory name |
| `"model_repository"` | `str` | Path to the model repository |
| `"triton_version"` | `str` | Triton server version |

### `execute(self, requests)`

Receives a list of `pb_utils.InferenceRequest` objects. For standard models, it must return a list of `pb_utils.InferenceResponse` objects of equal length. For **decoupled** models, `execute` must return `None` and send responses through a `ResponseSender`.

`execute` may be an `async def` function to enable asynchronous BLS calls using `await infer_request.async_exec()`.

### `finalize(self)`

The `finalize` method is called just before the model is unloaded. This is used for cleaning up resources, such as closing database connections or freeing custom shared memory regions. Errors in `finalize` are logged by the server.

Sources: [qa/L0_backend_python/lifecycle/lifecycle_test.py:93-128](), [qa/L0_backend_python/lifecycle/test.sh:147-179](), [qa/python_models/bls/model.py:164-170]()

---

## triton_python_backend_utils (pb_utils) API

The `triton_python_backend_utils` module provides the necessary classes to interact with Triton's memory and request pipeline.

**Diagram: pb_utils Class and Function Map**

```mermaid
graph LR
    subgraph "Tensor Creation"
        T1["pb_utils.Tensor(name, numpy_array)"]
        T2["pb_utils.Tensor.from_dlpack(name, dlpack_obj)"]
        T3["tensor.as_numpy()"]
        T4["tensor.to_dlpack()"]
        T5["tensor.is_cpu()"]
    end

    subgraph "Request / Response"
        R1["pb_utils.InferenceRequest(model_name, inputs, requested_output_names, ...)"]
        R2["pb_utils.InferenceResponse(output_tensors, error)"]
        R3["pb_utils.TritonError(message)"]
        R4["pb_utils.TritonModelException(message)"]
    end

    subgraph "Utility Functions"
        U1["pb_utils.get_input_tensor_by_name(request, name)"]
        U2["pb_utils.get_output_tensor_by_name(response, name)"]
    end

    subgraph "Constants"
        C1["pb_utils.TRITONSERVER_MEMORY_CPU"]
        C2["pb_utils.TRITONSERVER_MEMORY_GPU"]
        C3["pb_utils.TRITONSERVER_RESPONSE_COMPLETE_FINAL"]
    end
```

### Tensor Operations

| Operation | Description |
|---|---|
| `pb_utils.Tensor(name, np_array)` | Wraps a NumPy array as a named Triton tensor. |
| `pb_utils.Tensor.from_dlpack(name, dlpack)` | Creates a tensor from a DLPack capsule (for GPU tensors). |
| `tensor.as_numpy()` | Returns the tensor data as a NumPy array (copies GPU tensor to CPU). |
| `tensor.to_dlpack()` | Returns a DLPack capsule for zero-copy interop with PyTorch/JAX/etc. |

Sources: [qa/python_models/bls/model.py:36-37](), [qa/python_models/bls/model.py:48-49](), [qa/python_models/bls/model.py:153-154]()

---

## Tensor Handling and DLPack

The Python backend supports both CPU and GPU tensors. CPU tensors are transferred through shared memory. GPU tensors leverage **DLPack** for zero-copy data exchange between the Python model and GPU frameworks like PyTorch or JAX.

**Diagram: Tensor Data Paths**

```mermaid
flowchart LR
    NP["numpy.ndarray\n(CPU)"]
    PT_GPU["torch.Tensor (CUDA)"]
    PBT_CPU["pb_utils.Tensor\n(is_cpu=True)"]
    PBT_GPU["pb_utils.Tensor\n(is_cpu=False)"]
    DLPACK["DLPack capsule"]
    SHM2["Shared Memory\n/dev/shm"]

    NP -- "pb_utils.Tensor(name, np_array)" --> PBT_CPU
    PBT_CPU -- ".as_numpy()" --> NP
    PBT_CPU -- "via" --> SHM2

    PT_GPU -- "to_dlpack()" --> DLPACK
    DLPACK -- "pb_utils.Tensor.from_dlpack()" --> PBT_GPU
    PBT_GPU -- ".to_dlpack()" --> DLPACK
    DLPACK -- "from_dlpack()" --> PT_GPU
```

A `pb_utils.Tensor` created from a GPU DLPack object stays on the GPU; calling `.as_numpy()` implicitly copies to CPU. The reference count of the originating Python object is incremented when `to_dlpack()` is called and decremented when the capsule is released, preventing premature memory deallocation.

Sources: [qa/python_models/bls/model.py:37-38](), [qa/python_models/bls/model.py:153-154](), [qa/L0_backend_python/io/test.sh:52-68]()

---

## Business Logic Scripting (BLS)

BLS allows a Python model's `execute` function to synchronously or asynchronously invoke other Triton models as sub-requests.

### Synchronous BLS

**Coupled target model:**
```python
infer_request = pb_utils.InferenceRequest(
    model_name="add_sub",
    inputs=[input0, input1],
    requested_output_names=["OUTPUT0", "OUTPUT1"],
)
infer_response = infer_request.exec()
```

**Decoupled target model** — `exec(decoupled=True)` returns a generator:
```python
infer_responses = infer_request.exec(decoupled=True)
for infer_response in infer_responses:
    # process response
```

### Async BLS

When `execute` is declared `async def`, the model can await BLS requests:

```python
class TritonPythonModel:
    async def execute(self, requests):
        infer_response = await infer_request.async_exec()
```

Sources: [qa/python_models/bls/model.py:43-55](), [qa/python_models/bls/model.py:76-82](), [qa/L0_backend_python/bls/test.sh:104-120]()

---

## Decoupled Inference

A decoupled model may send zero, one, or multiple responses per request. To enable, set `model_transaction_policy { decoupled: True }` in `config.pbtxt`.

### ResponseSender Pattern

The model calls `request.get_response_sender()` to obtain a `ResponseSender` object, then sends responses on it:

```python
def execute(self, requests):
    for request in requests:
        sender = request.get_response_sender()
        # send one or more responses
        sender.send(pb_utils.InferenceResponse(output_tensors=[...]))
        # mark stream complete
        sender.send(flags=pb_utils.TRITONSERVER_RESPONSE_COMPLETE_FINAL)
    return None
```

Sources: [qa/python_models/bls/model.py:82-106](), [qa/L0_backend_python/io/test.sh:60-68](), [qa/L0_backend_python/examples/test.sh:204-218]()

---

## Multi-Python-Version Environments

Each Python model can run in an isolated Python environment created with **conda-pack**.

### Configuration

Set the `EXECUTION_ENV_PATH` parameter in `config.pbtxt`:

```
parameters: {
    key: "EXECUTION_ENV_PATH"
    value: { string_value: "$$TRITON_MODEL_DIRECTORY/python_3_12_environment.tar.gz" }
}
```

### Custom Python Stub

When using a Python version other than the default, a custom `triton_python_backend_stub` binary must also be placed in the model directory.

Sources: [qa/L0_backend_python/env/test.sh:48-64](), [qa/L0_backend_python/env/test.sh:144-152](), [qa/L0_backend_python/common.sh:85-106]()

---

## Shared Memory Configuration

The Python backend uses POSIX shared memory for data exchange.

### Backend Config Arguments

Pass via `--backend-config=python,<key>=<value>`:

| Key | Description |
|---|---|
| `shm-default-byte-size` | Initial size of shared memory region. |
| `shm-growth-byte-size` | Amount by which shared memory grows. |

If the shared memory pool is exhausted and cannot grow, the backend returns an error: `"Failed to increase the shared memory pool size"`.

Sources: [qa/L0_backend_python/test.sh:70](), [qa/L0_backend_python/python_test.py:146-150](), [qa/L0_backend_python/lifecycle/test.sh:103-110]()

---

# Page: TensorRT Backend

# TensorRT Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qa/L0_compute_capability/test.sh](qa/L0_compute_capability/test.sh)
- [qa/L0_cuda_graph/test.sh](qa/L0_cuda_graph/test.sh)
- [qa/L0_cuda_graph/trt_cuda_graph_test.py](qa/L0_cuda_graph/trt_cuda_graph_test.py)
- [qa/L0_passive_instance/test.sh](qa/L0_passive_instance/test.sh)
- [qa/L0_perf_deeprecommender/run_test.sh](qa/L0_perf_deeprecommender/run_test.sh)
- [qa/L0_perf_deeprecommender/test.sh](qa/L0_perf_deeprecommender/test.sh)
- [qa/L0_perf_nomodel/run_test.sh](qa/L0_perf_nomodel/run_test.sh)
- [qa/L0_perf_nomodel/test.sh](qa/L0_perf_nomodel/test.sh)
- [qa/L0_perf_resnet/run_test.sh](qa/L0_perf_resnet/run_test.sh)
- [qa/L0_perf_resnet/test.sh](qa/L0_perf_resnet/test.sh)
- [qa/L0_pinned_memory/test.sh](qa/L0_pinned_memory/test.sh)
- [qa/L0_trt_compat/test.sh](qa/L0_trt_compat/test.sh)
- [qa/L0_trt_compat/trt_compatibility_test.py](qa/L0_trt_compat/trt_compatibility_test.py)
- [qa/L0_trt_dynamic_shape/test.sh](qa/L0_trt_dynamic_shape/test.sh)
- [qa/L0_trt_dynamic_shape/trt_dynamic_shape_test.py](qa/L0_trt_dynamic_shape/trt_dynamic_shape_test.py)
- [qa/L0_trt_plugin/test.sh](qa/L0_trt_plugin/test.sh)
- [qa/L0_trt_plugin/trt_plugin_test.py](qa/L0_trt_plugin/trt_plugin_test.py)
- [qa/common/gen_jetson_trt_models](qa/common/gen_jetson_trt_models)
- [qa/common/gen_qa_dyna_sequence_implicit_models.py](qa/common/gen_qa_dyna_sequence_implicit_models.py)
- [qa/common/gen_qa_dyna_sequence_models.py](qa/common/gen_qa_dyna_sequence_models.py)
- [qa/common/gen_qa_identity_models.py](qa/common/gen_qa_identity_models.py)
- [qa/common/gen_qa_implicit_models.py](qa/common/gen_qa_implicit_models.py)
- [qa/common/gen_qa_model_repository](qa/common/gen_qa_model_repository)
- [qa/common/gen_qa_models.py](qa/common/gen_qa_models.py)
- [qa/common/gen_qa_ragged_models.py](qa/common/gen_qa_ragged_models.py)
- [qa/common/gen_qa_reshape_models.py](qa/common/gen_qa_reshape_models.py)
- [qa/common/gen_qa_sequence_models.py](qa/common/gen_qa_sequence_models.py)
- [qa/common/gen_qa_torchtrt_models.py](qa/common/gen_qa_torchtrt_models.py)
- [qa/common/gen_qa_trt_data_dependent_shape.py](qa/common/gen_qa_trt_data_dependent_shape.py)
- [qa/common/gen_qa_trt_format_models.py](qa/common/gen_qa_trt_format_models.py)
- [qa/common/gen_qa_trt_plugin_models.py](qa/common/gen_qa_trt_plugin_models.py)
- [qa/common/test_util.py](qa/common/test_util.py)

</details>



## Purpose and Scope

The TensorRT Backend enables Triton Inference Server to execute NVIDIA TensorRT engines (serialized `.plan` files) for high-performance GPU inference. This backend provides deep integration with TensorRT's optimization capabilities including dynamic shapes, multiple optimization profiles, custom plugins, and various precision modes (FP32, FP16, INT8, BF16).

## Overview

The TensorRT backend is identified by the platform name `tensorrt_plan` in model configuration files. It loads pre-built TensorRT engines that have been serialized to disk, allowing models to leverage TensorRT's graph optimizations, kernel fusion, and precision calibration without runtime compilation overhead.

### Key Capabilities

| Feature | Description |
|---------|-------------|
| **Model Format** | Serialized TensorRT engines (`.plan` files) |
| **Platform Identifier** | `tensorrt_plan` |
| **Dynamic Shapes** | Full support via optimization profiles |
| **Precision Modes** | FP32, FP16, INT8, BF16 |
| **Custom Plugins** | Support for custom TensorRT plugin layers |
| **Batching** | Both static and dynamic batching |

Sources: [qa/common/gen_qa_models.py:686-843](), [qa/common/test_util.py:77-108]()

---

## Model Files and Engine Building

### TensorRT Plan Files

TensorRT models are stored as serialized engine files with the `.plan` extension. These engines contain the optimized network graph, kernel implementations, and all runtime metadata required for execution.

**Model Repository Structure:**
```
model_name/
├── config.pbtxt
└── 1/
    └── model.plan
```

### Building Engines with trtexec

The `trtexec` utility is the standard tool for building TensorRT engines from ONNX models or other formats. It is extensively used in Triton's performance testing suites to generate optimized plans for various batch sizes and shapes.

```bash
# Example building a ResNet50 engine with dynamic shapes
trtexec --onnx=model.onnx \
        --saveEngine=model.plan \
        --minShapes=input:1x3x224x224 \
        --optShapes=input:8x3x224x224 \
        --maxShapes=input:128x3x224x224
```

Sources: [qa/L0_perf_resnet/test.sh:56-56](), [qa/L0_perf_resnet/test.sh:101-103](), [qa/L0_perf_resnet/test.sh:163-165]()

### Programmatic Engine Building

The Triton QA suite demonstrates building engines programmatically using the TensorRT Python API. This approach is used to generate specialized test models for data-dependent shapes, shape tensors, and sequence batching.

**Building Process Diagram:**

```mermaid
graph TB
    Logger["trt.Logger"]
    Builder["trt.Builder"]
    Network["trt.INetworkDefinition"]
    Config["trt.IBuilderConfig"]
    Profile["trt.IOptimizationProfile"]
    Engine["Serialized Engine Bytes"]
    
    Logger --> Builder
    Builder --> Network
    Builder --> Config
    Builder --> Profile
    Network --> Engine
    Config --> Engine
    Profile --> Engine
    
    Network --> AddInput["network.add_input()"]
    Network --> AddLayer["network.add_elementwise()<br/>network.add_shuffle()<br/>network.add_identity()"]
    Network --> MarkOutput["network.mark_output()"]
    
    Config --> SetProfile["config.add_optimization_profile()"]
    Config --> SetFlags["trt.BuilderFlag.FP16<br/>trt.BuilderFlag.INT8"]
    
    Profile --> SetShape["profile.set_shape(min, opt, max)"]
```

**Key Code Entities:**
1. **`trt.Builder`**: The main interface for creating an engine [qa/common/gen_qa_models.py:82-82]().
2. **`trt.INetworkDefinition`**: Holds the graph structure [qa/common/gen_qa_models.py:83-83]().
3. **`trt.IOptimizationProfile`**: Defines shape ranges for dynamic inputs [qa/common/gen_qa_models.py:157-157]().
4. **`build_serialized_network`**: The function used to produce the final `.plan` bytes [qa/common/gen_qa_models.py:175-175]().

Sources: [qa/common/gen_qa_models.py:49-192](), [qa/common/gen_qa_models.py:194-362]()

---

## Supported Data Types

### Data Type Support Matrix

| NumPy Type | TensorRT Type | Support Status | Notes |
|------------|---------------|----------------|-------|
| `np.bool_` | `trt.bool` | ✓ | Boolean values |
| `np.int8` | `trt.int8` | ✓ | Requires dynamic range calibration |
| `np.int32` | `trt.int32` | ✓ | Primary integer type |
| `np.uint8` | `trt.uint8` | ✓ | TRT 8.5+, platform dependent (Jetson) |
| `np.float16` | `trt.float16` | ✓ | Half precision |
| `np.float32` | `trt.float32` | ✓ | Full precision |
| `np_dtype_bfloat16` | `trt.bfloat16` | ✓ | Brain floating point |

### Type Conversion and Restrictions

The backend uses helper functions like `np_to_trt_dtype` to map types [qa/common/gen_common.py:41-41]().

**Validation Logic Constraints:**
- **uint8 Support**: Platform-dependent. Jetson support is verified via `tu.support_trt_uint8()` [qa/common/test_util.py:97-98]().
- **Mixed Type Constraints**: 
  - `INT32` and `INT8` cannot be mixed in the same model [qa/common/test_util.py:109-110]().
  - `FP32` and `INT32` cannot be mixed in the same model [qa/common/test_util.py:111-112]().
- **Cast Requirements**: `uint8` inputs are often cast to `float32` via `network.add_identity()` before processing [qa/common/gen_qa_models.py:96-102]().

Sources: [qa/common/test_util.py:77-114](), [qa/common/gen_qa_models.py:63-65](), [qa/common/gen_qa_models.py:86-94]()

---

## Dynamic Shapes and Optimization Profiles

### Optimization Profile Selection

TensorRT optimization profiles define the range of input shapes (Min, Opt, Max) an engine can handle. Triton selects the profile that best matches the request shape.

```mermaid
graph LR
    subgraph "Optimization Profile Structure"
        MinShape["Min Shape<br/>[1, 3, 224, 224]"]
        OptShape["Opt Shape<br/>[8, 3, 224, 224]"]
        MaxShape["Max Shape<br/>[128, 3, 224, 224]"]
    end
    
    Request["InferRequest Shape<br/>[4, 3, 224, 224]"]
    
    ProfileSelect["Triton Profile Selection Logic"]
    
    MinShape --> ProfileSelect
    OptShape --> ProfileSelect
    MaxShape --> ProfileSelect
    Request --> ProfileSelect
    
    ProfileSelect --> ExecutionContext["trt.IExecutionContext"]
```

Sources: [qa/common/gen_qa_models.py:132-147](), [qa/common/gen_qa_models.py:149-151]()

### Creating Multiple Profiles

A single engine can contain multiple optimization profiles to optimize performance across different shape ranges. In test scenarios, multiple profiles are often added to a single `config` [qa/common/gen_qa_models.py:252-334]().

**Profile Mapping in Tests:**
- **Profile 0**: Default wide range.
- **Profiles 1-3**: Narrower ranges for specific batch sizes.
- **Profiles 7-9**: Static shapes where Min == Opt == Max.

### Profile Configuration in Triton

Specify which profiles to load in the `instance_group` section of `config.pbtxt`:

```protobuf
instance_group [
  {
    profile: "0"      # Use specific profile index
    # OR
    profile: ["0", "1", "2"]  # Load multiple profiles for this instance
  }
]
```

Sources: [qa/common/gen_qa_models.py:733-786](), [qa/L0_trt_dynamic_shape/test.sh:126-127]()

---

## Shape Tensor Handling

Shape tensors are special tensors that reside on the CPU and define dimensions for other tensors. Triton's TensorRT backend handles these via `is_shape_tensor: true` in the model configuration.

**Shape Tensor Model Pattern:**
1. **`network.add_input`**: Defined with a shape-tensor specific type [qa/common/gen_qa_sequence_models.py:72-72]().
2. **`profile.set_shape_input`**: Used instead of `set_shape` for shape tensors [qa/common/gen_qa_sequence_models.py:142-142]().
3. **`network.mark_output_for_shapes`**: Marks an output as a shape tensor [qa/common/gen_qa_sequence_models.py:94-94]().

**Example Sequence Model with Shape Tensors:**
The `create_plan_shape_tensor_modelfile` function demonstrates a model that resizes an input based on a `SHAPE_INPUT` tensor [qa/common/gen_qa_sequence_models.py:46-111]().

Sources: [qa/common/gen_qa_sequence_models.py:46-182](), [qa/common/gen_qa_dyna_sequence_models.py:45-105]()

---

## Execution Accelerators

TensorRT can be used as an execution accelerator for other backends, most notably the ONNX Runtime backend.

**Configuration for ONNX-TRT:**
```protobuf
optimization {
  execution_accelerators {
    gpu_execution_accelerator : [ {
      name : "tensorrt"
      parameters { key: "precision_mode" value: "FP16" }
      parameters { key: "max_workspace_size_bytes" value: "1073741824" }
      parameters { key: "trt_engine_cache_enable" value: "1" }
      parameters { key: "trt_engine_cache_path" value: "/cache/path" }
    } ]
  }
}
```

This configuration enables the ONNX Runtime backend to offload compatible subgraphs to TensorRT for acceleration [qa/L0_perf_resnet/test.sh:79-92]().

Sources: [qa/L0_perf_resnet/test.sh:79-92](), [qa/L0_perf_resnet/run_test.sh:62-65]()

---

## Precision Modes and Builder Flags

### TensorRT Builder Flags

The backend supports various precision modes and builder constraints:
- **`PREFER_PRECISION_CONSTRAINTS`**: Enforces strict data type usage [qa/common/gen_qa_models.py:161-161]().
- **`REJECT_EMPTY_ALGORITHMS`**: Ensures a valid kernel is found for the specified precision [qa/common/gen_qa_models.py:162-162]().
- **`DIRECT_IO`**: Minimizes reformatting overhead for inputs/outputs [qa/common/gen_qa_sequence_models.py:119-119]().

### INT8 and FP16 Support
If a model uses `int8` or `float16`, the corresponding builder flags must be set in the `trt.IBuilderConfig` [qa/common/gen_qa_models.py:166-170]().

Sources: [qa/common/gen_qa_models.py:153-173](), [qa/common/gen_qa_sequence_models.py:119-127]()

---

## Testing Framework Integration

The TensorRT backend is validated using a series of automated scripts that generate models and run performance benchmarks.

**Model Generation Pipeline:**
1. **`gen_qa_model_repository`**: Orchestrates the creation of various test repositories [qa/common/gen_qa_model_repository:91-118]().
2. **`gen_qa_models.py`**: Contains the core logic for building PLAN files via the TRT Python API [qa/common/gen_qa_models.py:57-180]().
3. **`test.sh` (L0_perf_resnet)**: Uses `trtexec` to build engines and `perf_analyzer` to measure latency/throughput [qa/L0_perf_resnet/test.sh:101-104]().

**Performance Analysis:**
Triton uses `perf_analyzer` to benchmark TensorRT models across different protocols (gRPC, HTTP, C API) and batch sizes [qa/L0_perf_resnet/run_test.sh:100-104]().

Sources: [qa/common/gen_qa_model_repository:1-118](), [qa/L0_perf_resnet/test.sh:1-165](), [qa/L0_perf_resnet/run_test.sh:1-152]()

---

# Page: ONNX Runtime Backend

# ONNX Runtime Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qa/L0_backend_onnxruntime/gen_add_bf16_onnx_model.py](qa/L0_backend_onnxruntime/gen_add_bf16_onnx_model.py)
- [qa/L0_backend_onnxruntime/test.py](qa/L0_backend_onnxruntime/test.py)
- [qa/L0_backend_onnxruntime/test.sh](qa/L0_backend_onnxruntime/test.sh)
- [qa/L0_onnx_optimization/test.sh](qa/L0_onnx_optimization/test.sh)
- [qa/L0_scalar_io/scalar_test.py](qa/L0_scalar_io/scalar_test.py)
- [qa/L0_scalar_io/test.sh](qa/L0_scalar_io/test.sh)
- [qa/common/gen_qa_ort_scalar_models.py](qa/common/gen_qa_ort_scalar_models.py)
- [qa/python_models/bls_model_loading/config.pbtxt](qa/python_models/bls_model_loading/config.pbtxt)
- [qa/python_models/bls_model_loading/model.py](qa/python_models/bls_model_loading/model.py)

</details>



## Purpose and Scope

This page describes Triton's ONNX Runtime backend: the model file format it expects, how `config.pbtxt` autofill works for ONNX models, supported data types, and how the backend integrates with optimization tools and execution providers.

The ONNX Runtime backend implementation lives in the external `onnxruntime_backend` repository, which is fetched as a subcomponent by the Triton build system. This page covers the server-side integration—configuration, data types, dynamic shapes, and execution providers—as observed from the main server repository and its QA infrastructure.

---

## Model Repository Layout

An ONNX model in the Triton model repository follows the standard versioned directory structure:

```
<model_name>/
├── config.pbtxt
└── 1/
    └── model.onnx
```

The backend expects the model file to be named `model.onnx` inside the version subdirectory. The `create_onnx_modelfile` function in the QA scripts saves models to exactly this path: [qa/common/gen_qa_ort_scalar_models.py:41-74]().

Sources: [qa/common/gen_qa_ort_scalar_models.py:41-74]()

---

## Platform and Backend Identifiers

Two identifiers appear in `config.pbtxt` for ONNX models:

| Field      | Value              | Notes                                         |
|------------|--------------------|-----------------------------------------------|
| `platform` | `onnxruntime_onnx` | Legacy style; still accepted                  |
| `backend`  | `onnxruntime`      | Preferred modern style                        |

The QA model generation scripts use the `platform` form: [qa/L0_backend_onnxruntime/gen_add_bf16_onnx_model.py:65-66]().

Sources: [qa/L0_backend_onnxruntime/gen_add_bf16_onnx_model.py:65-66]()

---

## Configuration Autofill

When `--disable-auto-complete-config` is **not** set (the default), Triton will parse the ONNX model file and fill in any missing fields in `config.pbtxt`:

- Input and output names
- Input and output data types
- Input and output shapes (including variable dimensions)
- `max_batch_size` (inferred from the batch dimension presence)

A model with an entirely empty config—or even no `config.pbtxt`—can be loaded successfully if the model file contains sufficient metadata. This is tested in the `L0_scalar_io` suite, where the server is expected to fail if a dimension is manually modified to be incompatible with the model file: [qa/L0_scalar_io/test.sh:77-85]().

Sources: [qa/L0_scalar_io/test.sh:77-85]()

---

## Supported Data Types

The ONNX Runtime backend supports standard deep learning types, including newer formats like BFLOAT16.

| Triton Type     | ONNX Proto Type      | Notes                                                              |
|-----------------|----------------------|--------------------------------------------------------------------|
| `TYPE_BOOL`     | `BOOL`               | Used in scalar and sequence control inputs                         |
| `TYPE_INT32`    | `INT32`              | Fully supported; common for scalar I/O [qa/L0_scalar_io/test.sh:79-79]() |
| `TYPE_FP32`     | `FLOAT`              | Standard floating point [qa/common/gen_qa_ort_scalar_models.py:131-131]() |
| `TYPE_BF16`     | `BFLOAT16`           | Requires opset 13+ [qa/L0_backend_onnxruntime/gen_add_bf16_onnx_model.py:57-58]() |

The `BFLOAT16` support is specifically validated by generating a model with `onnx.TensorProto.BFLOAT16` and ensuring the Triton `config.pbtxt` uses `TYPE_BF16`: [qa/L0_backend_onnxruntime/gen_add_bf16_onnx_model.py:38-70]().

Sources: [qa/L0_backend_onnxruntime/gen_add_bf16_onnx_model.py:38-70](), [qa/common/gen_qa_ort_scalar_models.py:131-131]()

---

## Optimization and Execution Providers

The ONNX Runtime backend supports a wide array of optimization parameters and Execution Providers (EPs). These are configured via the `parameters` block in `config.pbtxt` or the `optimization` field.

### CUDA EP Optimization
Parameters such as `cudnn_conv_algo_search`, `arena_extend_strategy`, and `gpu_mem_limit` can be passed directly:
[qa/L0_onnx_optimization/test.sh:74-81]()

```protobuf
parameters: { key: "cudnn_conv_algo_search" value: { string_value: "1" }}
parameters: { key: "gpu_mem_limit" value: { string_value: "18446744073709551614" }}
```

### TensorRT Execution Accelerator
Subgraphs can be offloaded to TensorRT using the `gpu_execution_accelerator`. This supports advanced tuning like precision modes and engine caching:
[qa/L0_onnx_optimization/test.sh:106-119]()

```protobuf
optimization { 
  execution_accelerators { 
    gpu_execution_accelerator : [ { 
      name : "tensorrt" 
      parameters { key: "precision_mode" value: "FP16" }
      parameters { key: "trt_engine_cache_enable" value: "1" }
    }]
  }
}
```

### Session and CPU Config
Global session settings like `session.use_device_allocator_for_initializers` and CPU-specific flags like `intra_op_thread_count` are also supported:
[qa/L0_onnx_optimization/test.sh:69-73](), [qa/L0_onnx_optimization/test.sh:91-99]().

Sources: [qa/L0_onnx_optimization/test.sh:69-133]()

---

## Data Flow and Code Entity Mapping

**ONNX Runtime Backend Model Execution Path:**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        req["Inference Request"]
        cfg["Model Configuration"]
        ep["Hardware Acceleration"]
    end

    subgraph "Code Entity Space"
        A["tritonserver::main"] --> B["TRITONSERVER_Server"]
        B --> C["onnxruntime_backend::OrtSession"]
        cfg --> D["config.pbtxt"]
        D --> C
        C --> E["Ort::SessionOptions"]
        E --> F["Ort::Session::Run()"]
        F --> G["CUDAExecutionProvider"]
        F --> H["TensorrtExecutionProvider"]
    end

    req --> B
    ep --> G
    ep --> H
```

**Model Generation and Validation Flow:**

```mermaid
flowchart LR
    A["gen_add_bf16_onnx_model.py"] -- "Generates" --> B["model.onnx"]
    A -- "Generates" --> C["config.pbtxt"]
    D["scalar_test.py"] -- "Validates" --> E["InferenceServerClient::infer()"]
    E -- "Calls" --> F["ONNX Runtime Backend"]
    F -- "Uses" --> B
    F -- "Parses" --> C
```

Sources: [qa/L0_backend_onnxruntime/gen_add_bf16_onnx_model.py:36-94](), [qa/L0_scalar_io/scalar_test.py:47-56](), [qa/L0_onnx_optimization/test.sh:48-51]()

---

## Runtime Model Loading and Overrides

Triton allows dynamic loading and unloading of ONNX models via the Python backend's Business Logic Scripting (BLS). This includes the ability to override the `config.pbtxt` or the `model.onnx` file itself at runtime:

[qa/python_models/bls_model_loading/model.py:71-78]()
[qa/python_models/bls_model_loading/model.py:85-90]()

```python
# Example of overriding config at runtime
config = '{"backend":"onnxruntime", "version_policy":{"specific":{"versions":[2]}}}'
pb_utils.load_model(self.model_name, config=config)

# Example of overriding model file at runtime
files = {"file:1/model.onnx": model_data}
pb_utils.load_model(model_name=override_name, config=config, files=files)
```

This mechanism is used to test model readiness and version policy enforcement for ONNX models: [qa/python_models/bls_model_loading/model.py:47-52]().

Sources: [qa/python_models/bls_model_loading/model.py:34-116]()

---

## Summary of Key Identifiers

| Symbol                          | Type             | Location                              | Role                                          |
|---------------------------------|------------------|---------------------------------------|-----------------------------------------------|
| `onnxruntime_onnx`              | platform string  | `config.pbtxt`                        | Identifies ONNX models to Triton              |
| `onnxruntime`                   | backend string   | `config.pbtxt`                        | Modern backend identifier                     |
| `model.onnx`                    | filename         | version directory                     | Required model file name                      |
| `tensorrt`                      | accelerator name | `config.pbtxt`                        | Enables TensorRT EP optimization              |
| `gpu_mem_limit`                 | parameter key    | `config.pbtxt`                        | Configures ORT memory limits                  |
| `create_onnx_modelfile()`       | function         | `qa/common/gen_qa_ort_scalar_models.py` | Utility for generating ONNX test models       |

Sources: [qa/L0_backend_onnxruntime/gen_add_bf16_onnx_model.py:65-65](), [qa/L0_onnx_optimization/test.sh:81-81](), [qa/common/gen_qa_ort_scalar_models.py:41-41]()

---

# Page: Client Libraries and Frontends

# Client Libraries and Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [python/openai/README.md](python/openai/README.md)
- [python/openai/openai_frontend/engine/triton_engine.py](python/openai/openai_frontend/engine/triton_engine.py)
- [python/openai/openai_frontend/engine/utils/chat.py](python/openai/openai_frontend/engine/utils/chat.py)
- [python/openai/openai_frontend/engine/utils/triton.py](python/openai/openai_frontend/engine/utils/triton.py)
- [python/openai/openai_frontend/frontend/fastapi/routers/chat.py](python/openai/openai_frontend/frontend/fastapi/routers/chat.py)
- [python/openai/openai_frontend/frontend/fastapi/routers/completions.py](python/openai/openai_frontend/frontend/fastapi/routers/completions.py)
- [python/openai/openai_frontend/frontend/fastapi/routers/embeddings.py](python/openai/openai_frontend/frontend/fastapi/routers/embeddings.py)
- [python/openai/openai_frontend/frontend/fastapi/routers/observability.py](python/openai/openai_frontend/frontend/fastapi/routers/observability.py)
- [python/openai/openai_frontend/schemas/openai.py](python/openai/openai_frontend/schemas/openai.py)
- [python/openai/openai_frontend/utils/utils.py](python/openai/openai_frontend/utils/utils.py)
- [python/openai/tests/conftest.py](python/openai/tests/conftest.py)
- [python/openai/tests/test_chat_completions.py](python/openai/tests/test_chat_completions.py)
- [python/openai/tests/test_completions.py](python/openai/tests/test_completions.py)
- [python/openai/tests/test_lora.py](python/openai/tests/test_lora.py)
- [python/openai/tests/test_models/mock_llm/config.pbtxt](python/openai/tests/test_models/mock_llm/config.pbtxt)
- [python/openai/tests/test_openai_client.py](python/openai/tests/test_openai_client.py)
- [qa/L0_client_java/test.sh](qa/L0_client_java/test.sh)
- [qa/L0_libtorch_io_names/io_names_client.py](qa/L0_libtorch_io_names/io_names_client.py)
- [qa/L0_libtorch_io_names/test.sh](qa/L0_libtorch_io_names/test.sh)
- [qa/L0_openai/test.sh](qa/L0_openai/test.sh)
- [qa/L0_sdk/grpc_test.cc](qa/L0_sdk/grpc_test.cc)
- [qa/L0_sdk/http_test.cc](qa/L0_sdk/http_test.cc)
- [qa/L0_sdk/test.sh](qa/L0_sdk/test.sh)
- [qa/L0_simple_go_client/test.sh](qa/L0_simple_go_client/test.sh)

</details>



## Purpose and Scope

This document describes the client-side components for interacting with Triton Inference Server. It covers three main areas:

1.  **Native Client Libraries**: Language-specific libraries (C++, Python, Java, Go) for sending inference requests via HTTP/REST or gRPC protocols.
2.  **OpenAI-Compatible Frontend**: A FastAPI-based frontend that provides OpenAI-compatible API endpoints for LLM inference, supporting vLLM and TensorRT-LLM backends.
3.  **SDK Container and Tools**: Performance analysis tools (`perf_analyzer`, `genai-perf`) and client examples packaged in the SDK container.

For information about server-side protocol implementation, see [HTTP Server and REST API](#3.3) and [gRPC Server](#3.2).

---

## Native Client Libraries

### Overview

Triton provides client libraries in multiple languages to simplify communication with the inference server. These libraries handle protocol details, input/output formatting, and advanced features like shared memory transfers.

```mermaid
graph TB
    subgraph "Client Applications"
        UserApp["User Application"]
    end
    
    subgraph "Client Libraries"
        CppHTTP["C++ HTTP Client<br/>libhttpclient.so"]
        CppGRPC["C++ gRPC Client<br/>libgrpcclient.so"]
        PyHTTP["Python HTTP Client<br/>tritonclient.http"]
        PyGRPC["Python gRPC Client<br/>tritonclient.grpc"]
        JavaClient["Java Client<br/>java-api-0.0.1.jar"]
        GoClient["Go Client<br/>grpc_generated/go"]
    end
    
    subgraph "Protocols"
        HTTP["HTTP/REST<br/>Port 8000"]
        GRPC["gRPC<br/>Port 8001"]
    end
    
    subgraph "Triton Server"
        HTTPServer["HTTP Server"]
        GRPCServer["gRPC Server"]
    end
    
    UserApp --> CppHTTP
    UserApp --> CppGRPC
    UserApp --> PyHTTP
    UserApp --> PyGRPC
    UserApp --> JavaClient
    UserApp --> GoClient
    
    CppHTTP --> HTTP
    CppGRPC --> GRPC
    PyHTTP --> HTTP
    PyGRPC --> GRPC
    JavaClient --> HTTP
    GoClient --> GRPC
    
    HTTP --> HTTPServer
    GRPC --> GRPCServer
```

**Sources:** [qa/L0_sdk/test.sh:48-53](), [qa/L0_sdk/test.sh:172-175](), [qa/L0_simple_go_client/test.sh:33-34](), [qa/L0_sdk/test.sh:188-190]()

### Python Client Library

The Python client is available through the `tritonclient` package. It includes modules for HTTP and gRPC, as well as utility modules for shared memory management.

**Key Components:**
*   **`tritonclient.http`**: Implements the KServe-compatible HTTP/REST protocol.
*   **`tritonclient.grpc`**: Implements the gRPC protocol for high-performance streaming.
*   **`tritonclient.utils.shared_memory`**: Utilities for system (CPU) shared memory.
*   **`tritonclient.utils.cuda_shared_memory`**: Utilities for CUDA (GPU) shared memory.

**Sources:** [qa/L0_sdk/test.sh:172-176](), [qa/L0_sdk/test.sh:154-162]()

### C++ Client Library

The C++ client provides high-performance bindings. It is often used for embedding Triton clients into larger C++ applications or for building custom performance tools.

**Library Files:**
*   `libhttpclient.so` / `libhttpclient_static.a` [qa/L0_sdk/test.sh:48-49]()
*   `libgrpcclient.so` / `libgrpcclient_static.a` [qa/L0_sdk/test.sh:48-49]()

**Sources:** [qa/L0_sdk/test.sh:48-53](), [qa/L0_sdk/grpc_test.cc:1-50](), [qa/L0_sdk/http_test.cc:1-50]()

### Java and Go Clients

*   **Java**: Distributed as `java-api-0.0.1.jar`. Examples include `SimpleInferClient.jar` and `SimpleInferPerf.jar` [qa/L0_sdk/test.sh:188-203]().
*   **Go**: Requires generating stubs from the Triton `common` repository using `gen_go_stubs.sh` [qa/L0_simple_go_client/test.sh:58-60]().

For details, see [Native Client Libraries](#7.1).

---

## OpenAI-Compatible Frontend

The OpenAI-compatible frontend is a FastAPI-based service that translates OpenAI API requests into Triton inference requests. This allows users to use standard OpenAI clients (like the `openai` Python package) with Triton-hosted models.

### Architecture

The frontend uses a `TritonLLMEngine` to interact with the underlying Triton Server instance.

```mermaid
graph LR
    subgraph "External Clients"
        OAI_Client["OpenAI Python Client"]
        Curl["cURL / HTTP"]
    end

    subgraph "FastAPI Frontend"
        Router["APIRouter<br/>chat.py, completions.py"]
        Engine["TritonLLMEngine<br/>triton_engine.py"]
    end

    subgraph "Triton Core"
        Server["tritonserver.Server"]
        vLLM["vLLM Backend"]
        TRTLLM["TensorRT-LLM Backend"]
    end

    OAI_Client --> Router
    Router --> Engine
    Engine --> Server
    Server --> vLLM
    Server --> TRTLLM
```

**Sources:** [python/openai/openai_frontend/engine/triton_engine.py:122-149](), [python/openai/openai_frontend/frontend/fastapi/routers/chat.py:1-40](), [python/openai/openai_frontend/engine/utils/triton.py:70-186]()

### Key Features
*   **Supported Endpoints**: `/v1/chat/completions`, `/v1/completions`, `/v1/embeddings`, and `/v1/models` [python/openai/openai_frontend/frontend/fastapi/routers/embeddings.py:37-38](), [python/openai/openai_frontend/engine/triton_engine.py:182-184]().
*   **Backend Translation**: Automatically converts OpenAI sampling parameters into vLLM or TensorRT-LLM specific inputs [python/openai/openai_frontend/engine/utils/triton.py:70-105]().
*   **LoRA Support**: Supports dynamic loading and selection of LoRA adapters using a separator convention (e.g., `model_lora_adapter`) [python/openai/openai_frontend/engine/triton_engine.py:156-179](), [python/openai/openai_frontend/engine/utils/triton.py:61-68]().
*   **Tool Calling**: Supports function and tool calling definitions in chat requests [python/openai/openai_frontend/engine/triton_engine.py:143-147]().

For details, see [OpenAI-Compatible Frontend](#7.2).

---

## SDK Container and Tools

The Triton SDK container provides a pre-configured environment containing all client libraries and benchmarking tools.

### Benchmarking Tools
*   **`perf_analyzer`**: The standard tool for measuring throughput and latency for any Triton model [qa/L0_sdk/test.sh:178-185]().
*   **`genai-perf`**: A specialized tool built on top of `perf_analyzer` designed specifically for Large Language Models (LLMs), providing metrics like Time-To-First-Token (TTFT) and Inter-Token Latency (ITL) [python/openai/README.md:163-177]().

### Container Contents
The SDK container includes:
1.  C++ and Python client libraries and headers [qa/L0_sdk/test.sh:48-56]().
2.  Pre-built Java API JARs [qa/L0_sdk/test.sh:188-190]().
3.  The `tritonclient` Python wheel files [qa/L0_sdk/test.sh:154-162]().
4.  Sample applications like `image_client` [qa/L0_sdk/test.sh:38-41]().

For details, see [SDK Container and Tools](#7.3).

**Sources:** [qa/L0_sdk/test.sh:1-203](), [python/openai/README.md:163-177]()

---

# Page: Native Client Libraries

# Native Client Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/customization_guide/tritonfrontend.md](docs/customization_guide/tritonfrontend.md)
- [qa/L0_client_java/test.sh](qa/L0_client_java/test.sh)
- [qa/L0_java_memory_growth/MemoryGrowthTest.java](qa/L0_java_memory_growth/MemoryGrowthTest.java)
- [qa/L0_java_memory_growth/test.sh](qa/L0_java_memory_growth/test.sh)
- [qa/L0_java_resnet/ResnetTest.java](qa/L0_java_resnet/ResnetTest.java)
- [qa/L0_java_resnet/test.sh](qa/L0_java_resnet/test.sh)
- [qa/L0_java_sequence_batcher/test.sh](qa/L0_java_sequence_batcher/test.sh)
- [qa/L0_java_simple_example/test.sh](qa/L0_java_simple_example/test.sh)
- [qa/L0_libtorch_io_names/io_names_client.py](qa/L0_libtorch_io_names/io_names_client.py)
- [qa/L0_libtorch_io_names/test.sh](qa/L0_libtorch_io_names/test.sh)
- [qa/L0_python_api/test_kserve.py](qa/L0_python_api/test_kserve.py)
- [qa/L0_python_api/test_model_repository/identity/config.pbtxt](qa/L0_python_api/test_model_repository/identity/config.pbtxt)
- [qa/L0_python_api/testing_utils.py](qa/L0_python_api/testing_utils.py)
- [qa/L0_pytorch_python_runtime/test.sh](qa/L0_pytorch_python_runtime/test.sh)
- [qa/L0_sdk/grpc_test.cc](qa/L0_sdk/grpc_test.cc)
- [qa/L0_sdk/http_test.cc](qa/L0_sdk/http_test.cc)
- [qa/L0_sdk/test.sh](qa/L0_sdk/test.sh)
- [qa/L0_simple_go_client/test.sh](qa/L0_simple_go_client/test.sh)
- [qa/L0_simple_lib/test.sh](qa/L0_simple_lib/test.sh)
- [src/python/tritonfrontend/__init__.py](src/python/tritonfrontend/__init__.py)
- [src/python/tritonfrontend/__init__.pyi](src/python/tritonfrontend/__init__.pyi)
- [src/python/tritonfrontend/_api/__init__.py](src/python/tritonfrontend/_api/__init__.py)
- [src/python/tritonfrontend/_api/_error_mapping.py](src/python/tritonfrontend/_api/_error_mapping.py)
- [src/python/tritonfrontend/_api/_kservegrpc.py](src/python/tritonfrontend/_api/_kservegrpc.py)
- [src/python/tritonfrontend/_api/_kservegrpc.pyi](src/python/tritonfrontend/_api/_kservegrpc.pyi)
- [src/python/tritonfrontend/_api/_kservehttp.py](src/python/tritonfrontend/_api/_kservehttp.py)
- [src/python/tritonfrontend/_c/tritonfrontend_pybind.cc](src/python/tritonfrontend/_c/tritonfrontend_pybind.cc)

</details>



This page documents the native client libraries provided by Triton Inference Server for C++, Python, Java, and Go. These libraries provide APIs to communicate with Triton Server via HTTP/REST and gRPC protocols, enabling inference requests, model management, and server health monitoring. For information about the OpenAI-compatible frontend interface, see [OpenAI-Compatible Frontend](#7.2). For client tools like `perf_analyzer`, see [SDK Container and Tools](#7.3).

## Overview and Purpose

The native client libraries provide language-specific bindings for interacting with Triton Inference Server through its HTTP/REST and gRPC inference protocols. These libraries abstract the underlying protocol details and provide convenient APIs for:

- Server health and metadata queries.
- Model loading, unloading, and metadata inspection.
- Synchronous and asynchronous inference execution.
- Streaming inference for stateful models (gRPC).
- Shared memory data transfer (system and CUDA) for zero-copy inference.
- Custom request parameters and headers.

The client libraries are distributed in the Triton SDK container and are also available as standalone packages for Python (`tritonclient` package) and Java (via JavaCPP bindings).

**Sources:** [qa/L0_sdk/test.sh:48-53](), [qa/L0_sdk/test.sh:172-175](), [qa/L0_java_simple_example/test.sh:45-46]()

## Client Library Language Support

Triton provides client libraries for multiple programming languages with varying levels of protocol and feature support:

| Language | HTTP/REST | gRPC | Shared Memory | Distribution Method |
|----------|-----------|------|---------------|---------------------|
| **C++** | ✓ | ✓ | System + CUDA | SDK container, built from source |
| **Python** | ✓ | ✓ | System + CUDA | SDK container, PyPI (`tritonclient`) |
| **Java** | ✓ | ✓ | System | SDK container, Maven artifacts (JavaCPP) |
| **Go** | - | ✓ | Not supported | Generated from protobuf |

**Sources:** [qa/L0_sdk/test.sh:48-53](), [qa/L0_sdk/test.sh:172-175](), [qa/L0_simple_go_client/test.sh:51-60](), [qa/L0_java_memory_growth/test.sh:34-35]()

## SDK Container Distribution

### Container Structure

The Triton SDK container packages all client libraries, examples, and tools. The test scripts verify the presence of these components in the following structure:

```
triton_client/
├── bin/
│   ├── image_client      # C++ example client
│   └── perf_analyzer     # Performance tool
├── lib/
│   ├── libgrpcclient.so  # C++ gRPC shared library
│   ├── libhttpclient.so  # C++ HTTP shared library
│   ├── libgrpcclient_static.a
│   └── libhttpclient_static.a
├── python/
│   └── tritonclient-*.whl # Python wheels
├── java/
│   ├── java-api-0.0.1.jar # Java API bindings
│   └── examples/          # JARs for SimpleInferClient, etc.
└── include/              # C++ headers (grpc_client.h, http_client.h)
```

**Sources:** [qa/L0_sdk/test.sh:29-56](), [qa/L0_sdk/test.sh:187-203]()

## Client Library Architecture

### Protocol and Communication Layers

The following diagram bridges the high-level application space to the specific code entities used for communication.

**Client Entity Mapping**
```mermaid
graph TB
    subgraph "Client Application Space"
        UserApp["User Application"]
    end
    
    subgraph "Code Entity Space (C++/Python)"
        subgraph "gRPC Implementation"
            GRPC_C["InferenceServerGrpcClient"]
            GRPC_H["grpc_client.h"]
            GRPC_SO["libgrpcclient.so"]
        end
        
        subgraph "HTTP Implementation"
            HTTP_C["InferenceServerHttpClient"]
            HTTP_H["http_client.h"]
            HTTP_SO["libhttpclient.so"]
        end
        
        subgraph "Data Entities"
            INPUT["InferInput"]
            OUTPUT["InferRequestedOutput"]
            RESULT["InferResult"]
        end
    end
    
    subgraph "Network Protocols"
        P_GRPC["gRPC (8001)"]
        P_HTTP["HTTP/REST (8000)"]
    end

    UserApp --> GRPC_C
    UserApp --> HTTP_C
    GRPC_C --> P_GRPC
    HTTP_C --> P_HTTP
    GRPC_C -.-> GRPC_H
    HTTP_C -.-> HTTP_H
```

**Sources:** [qa/L0_sdk/grpc_test.cc:36-40](), [qa/L0_sdk/http_test.cc:36-38](), [qa/L0_sdk/test.sh:48-53]()

## Python Client Library (`tritonclient`)

The Python package `tritonclient` is the most common way to interact with Triton. It supports both `http` and `grpc` modules, along with utilities for shared memory.

### Installation and Modules
The package includes the following core modules:
- `tritonclient.grpc`: gRPC client implementation.
- `tritonclient.http`: HTTP/REST client implementation.
- `tritonclient.utils`: Common utilities and exceptions (`InferenceServerException`).
- `tritonclient.utils.shared_memory`: POSIX shared memory support.
- `tritonclient.utils.cuda_shared_memory`: CUDA shared memory support.

**Sources:** [qa/L0_sdk/test.sh:172-175](), [qa/L0_python_api/test_kserve.py:33-36]()

### KServe Compatibility
Triton's Python frontend (`tritonfrontend`) provides `KServeHttp` and `KServeGrpc` options for configuring server-side behavior via the client API.

| Option Class | Key Parameters |
|--------------|----------------|
| `KServeHttp.Options` | `address`, `port`, `reuse_port`, `thread_count` |
| `KServeGrpc.Options` | `infer_compression_level`, `infer_allocation_pool_size`, `keepalive_time_ms` |

**Sources:** [qa/L0_python_api/test_kserve.py:40-66](), [src/python/tritonfrontend/_api/_kservegrpc.py:1-50]()

## Java API Bindings

The Java client is implemented using [JavaCPP](https://github.com/bytedeco/javacpp) to provide high-performance JNI bindings to the `TRITONSERVER` C API. This allows Java applications to run "in-process" inference or act as a client.

### Core Java Classes
- `TRITONSERVER_Server`: Represents the server instance.
- `TRITONSERVER_ResponseAllocator`: Manages memory allocation for inference results.
- `TRITONSERVER_InferenceRequest`: Encapsulates a single inference call.
- `TRITONSERVER_InferenceResponse`: Holds the results and metadata of an inference.

**Sources:** [qa/L0_java_memory_growth/MemoryGrowthTest.java:65-76](), [qa/L0_java_memory_growth/MemoryGrowthTest.java:101-139]()

### Java Inference Flow
The Java API uses a callback-based model for response allocation and completion.

**Java Native Mapping**
```mermaid
sequenceDiagram
    participant J as Java Application
    participant C as TRITONSERVER C API (JNI)
    participant A as ResponseAlloc (Callback)
    
    J->>C: TRITONSERVER_InferenceRequestNew()
    J->>C: TRITONSERVER_InferenceRequestAddInput()
    J->>C: TRITONSERVER_ServerInfer()
    Note over C: Engine Processes Request
    C->>A: call() (Allocate buffer for output)
    A-->>C: Return allocated Pointer
    C->>J: InferResponseComplete.call()
    J->>C: TRITONSERVER_InferenceResponseOutputData()
```

**Sources:** [qa/L0_java_memory_growth/MemoryGrowthTest.java:101-139](), [qa/L0_java_memory_growth/MemoryGrowthTest.java:172-183](), [qa/L0_java_resnet/ResnetTest.java:103-148]()

## Go Client

The Go client is primarily a gRPC client. It is generated from the Triton `common` and `client` protobuf definitions.

- **Generation**: Stubs are generated using `protoc-gen-go-grpc`.
- **Usage**: Uses standard Go gRPC patterns to communicate with the server on port 8001.

**Sources:** [qa/L0_simple_go_client/test.sh:51-65]()

## Shared Memory and Memory Types

Clients can enforce specific memory types for input and output tensors to optimize data movement.

| Memory Type | Description |
|-------------|-------------|
| `system` | Standard CPU memory. |
| `pinned` | Page-locked CPU memory for faster GPU transfers. |
| `gpu` | CUDA device memory. |

**Sources:** [qa/L0_simple_lib/test.sh:79-86](), [qa/L0_java_memory_growth/MemoryGrowthTest.java:87-91]()

### Shared Memory Registration
For large tensors, clients register memory regions with the server to avoid copying data over the network (IPC).
1. **System SHM**: Uses POSIX shared memory (`/dev/shm`).
2. **CUDA SHM**: Uses `cudaIpcMemHandle` to share GPU pointers between processes.

**Sources:** [qa/L0_sdk/test.sh:175](), [qa/L0_java_memory_growth/MemoryGrowthTest.java:126-135]()

## Testing and Verification

The client libraries are verified through extensive integration tests (`qa/L0_sdk`, `qa/L0_java_*`, `qa/L0_simple_go_client`).

- **C++**: Verified by linking against `libgrpcclient.so` and `libhttpclient.so` and performing liveness checks.
- **Python**: Verified by importing `tritonclient` and its submodules.
- **Java**: Verified using Maven (`mvn`) to run memory growth, ResNet, and sequence batcher tests.
- **Go**: Verified by running `go run grpc_simple_client.go`.

**Sources:** [qa/L0_sdk/test.sh:58-60](), [qa/L0_sdk/test.sh:172-175](), [qa/L0_java_resnet/test.sh:65-70](), [qa/L0_simple_go_client/test.sh:65-68]()

---

# Page: OpenAI-Compatible Frontend

# OpenAI-Compatible Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [python/openai/README.md](python/openai/README.md)
- [python/openai/openai_frontend/engine/engine.py](python/openai/openai_frontend/engine/engine.py)
- [python/openai/openai_frontend/engine/triton_engine.py](python/openai/openai_frontend/engine/triton_engine.py)
- [python/openai/openai_frontend/engine/utils/chat.py](python/openai/openai_frontend/engine/utils/chat.py)
- [python/openai/openai_frontend/engine/utils/triton.py](python/openai/openai_frontend/engine/utils/triton.py)
- [python/openai/openai_frontend/frontend/fastapi/middleware/api_restriction.py](python/openai/openai_frontend/frontend/fastapi/middleware/api_restriction.py)
- [python/openai/openai_frontend/frontend/fastapi/routers/chat.py](python/openai/openai_frontend/frontend/fastapi/routers/chat.py)
- [python/openai/openai_frontend/frontend/fastapi/routers/completions.py](python/openai/openai_frontend/frontend/fastapi/routers/completions.py)
- [python/openai/openai_frontend/frontend/fastapi/routers/embeddings.py](python/openai/openai_frontend/frontend/fastapi/routers/embeddings.py)
- [python/openai/openai_frontend/frontend/fastapi/routers/model_management.py](python/openai/openai_frontend/frontend/fastapi/routers/model_management.py)
- [python/openai/openai_frontend/frontend/fastapi/routers/models.py](python/openai/openai_frontend/frontend/fastapi/routers/models.py)
- [python/openai/openai_frontend/frontend/fastapi/routers/observability.py](python/openai/openai_frontend/frontend/fastapi/routers/observability.py)
- [python/openai/openai_frontend/frontend/fastapi_frontend.py](python/openai/openai_frontend/frontend/fastapi_frontend.py)
- [python/openai/openai_frontend/main.py](python/openai/openai_frontend/main.py)
- [python/openai/openai_frontend/schemas/openai.py](python/openai/openai_frontend/schemas/openai.py)
- [python/openai/openai_frontend/utils/utils.py](python/openai/openai_frontend/utils/utils.py)
- [python/openai/requirements-test.txt](python/openai/requirements-test.txt)
- [python/openai/requirements.txt](python/openai/requirements.txt)
- [python/openai/tests/conftest.py](python/openai/tests/conftest.py)
- [python/openai/tests/test_chat_completions.py](python/openai/tests/test_chat_completions.py)
- [python/openai/tests/test_completions.py](python/openai/tests/test_completions.py)
- [python/openai/tests/test_lora.py](python/openai/tests/test_lora.py)
- [python/openai/tests/test_model_management.py](python/openai/tests/test_model_management.py)
- [python/openai/tests/test_models/mock_llm/config.pbtxt](python/openai/tests/test_models/mock_llm/config.pbtxt)
- [python/openai/tests/test_openai_client.py](python/openai/tests/test_openai_client.py)
- [python/openai/tests/test_openai_restricted_apis.py](python/openai/tests/test_openai_restricted_apis.py)
- [python/openai/tests/utils.py](python/openai/tests/utils.py)
- [python/openai/tests/vllm_mistral_models/mistral-nemo-instruct-2407/1/model.json](python/openai/tests/vllm_mistral_models/mistral-nemo-instruct-2407/1/model.json)
- [python/openai/tests/vllm_models/llama-3.1-8b-instruct/1/model.json](python/openai/tests/vllm_models/llama-3.1-8b-instruct/1/model.json)
- [python/openai/tests/vllm_models/llama-3.1-8b-instruct/config.pbtxt](python/openai/tests/vllm_models/llama-3.1-8b-instruct/config.pbtxt)
- [qa/L0_openai/generate_engine.py](qa/L0_openai/generate_engine.py)
- [qa/L0_openai/test.sh](qa/L0_openai/test.sh)
- [qa/L0_orca/orca_http_test.py](qa/L0_orca/orca_http_test.py)
- [qa/L0_orca/test.sh](qa/L0_orca/test.sh)
- [qa/L0_perf_tensorrt_llm/test.sh](qa/L0_perf_tensorrt_llm/test.sh)
- [qa/L0_perf_vllm/test.sh](qa/L0_perf_vllm/test.sh)
- [qa/common/reporter.py](qa/common/reporter.py)
- [qa/common/trtllm_util.sh](qa/common/trtllm_util.sh)

</details>



## Purpose and Scope

The OpenAI-Compatible Frontend provides an HTTP API layer that implements the OpenAI API specification on top of Triton Inference Server. It translates incoming OpenAI-formatted requests into Triton inference requests and converts Triton responses back to OpenAI format. This allows clients using the OpenAI Python SDK or any OpenAI-compatible client to interact with models served by Triton without modification.

This document covers the FastAPI-based frontend implementation, request routing, and the conversion layer between OpenAI and Triton formats.

**Sources**: [python/openai/README.md:28-89]()

## System Architecture

The OpenAI-Compatible Frontend consists of three primary layers: the FastAPI application layer, the inference engine abstraction, and the Triton request conversion layer.

### Component Overview

```mermaid
graph TB
    subgraph "FastAPI Application Layer [fastapi_frontend.py]"
        FastAPI["FastApiFrontend"]
        ChatRouter["ChatRouter [routers/chat.py]"]
        CompletionsRouter["CompletionsRouter [routers/completions.py]"]
        EmbeddingsRouter["EmbeddingsRouter [routers/embeddings.py]"]
        ModelsRouter["ModelsRouter [routers/models.py]"]
        APIRestrictionMiddleware["APIRestrictionMiddleware [middleware/api_restriction.py]"]
    end
    
    subgraph "Engine Abstraction [engine/triton_engine.py]"
        LLMEngine["LLMEngine Protocol"]
        TritonLLMEngine["TritonLLMEngine"]
    end
    
    subgraph "Triton Conversion Layer [engine/utils/triton.py]"
        VLLMConverter["_create_vllm_generate_request"]
        TRTLLMConverter["_create_trtllm_generate_request"]
        ResponseParser["_get_output<br/>_get_usage_from_response"]
    end
    
    subgraph "Triton Server [tritonserver Python Bindings]"
        TritonServer["tritonserver.Server"]
        TritonModel["tritonserver.Model"]
    end
    
    FastAPI --> ChatRouter
    FastAPI --> CompletionsRouter
    FastAPI --> EmbeddingsRouter
    FastAPI --> ModelsRouter
    FastAPI --> APIRestrictionMiddleware
    
    ChatRouter --> TritonLLMEngine
    CompletionsRouter --> TritonLLMEngine
    EmbeddingsRouter --> TritonLLMEngine
    ModelsRouter --> TritonLLMEngine
    
    TritonLLMEngine -.implements.-> LLMEngine
    TritonLLMEngine --> VLLMConverter
    TritonLLMEngine --> TRTLLMConverter
    TritonLLMEngine --> ResponseParser
    
    VLLMConverter --> TritonModel
    TRTLLMConverter --> TritonModel
    TritonModel --> TritonServer
```

**Sources**: [python/openai/openai_frontend/frontend/fastapi_frontend.py:41-106](), [python/openai/openai_frontend/engine/triton_engine.py:122-149](), [python/openai/openai_frontend/engine/utils/triton.py:70-248]()

### Main Entry Point

The frontend is launched via `main.py`, which initializes the Triton server using the `tritonserver` Python bindings, creates the engine, and starts the FastAPI application.

```mermaid
graph LR
    main["main.py [main.py]"]
    Server["tritonserver.Server"]
    Engine["TritonLLMEngine [engine/triton_engine.py]"]
    Frontend["FastApiFrontend [frontend/fastapi_frontend.py]"]
    
    main --> Server
    Server --> Engine
    Engine --> Frontend
    Frontend -.starts.-> UvicornServer["Uvicorn Server"]
```

The initialization process:
1. Parse command-line arguments (model repository, tokenizer, etc.) via `parse_args()` [python/openai/openai_frontend/main.py:86-175]().
2. Instantiate `tritonserver.Server` with the specified model repository [python/openai/openai_frontend/main.py:195-201]().
3. Create `TritonLLMEngine` to wrap the server instance [python/openai/openai_frontend/main.py:214-222]().
4. Initialize `FastApiFrontend` which sets up the FastAPI `app` and includes routers [python/openai/openai_frontend/frontend/fastapi_frontend.py:74-106]().

**Sources**: [python/openai/openai_frontend/main.py:1-240](), [python/openai/openai_frontend/frontend/fastapi_frontend.py:74-106]()

## API Endpoints and Routing

The FastAPI application exposes several routers that implement the OpenAI API specification:

| Router | Endpoint | Method | Purpose |
|--------|----------|--------|---------|
| `chat` | `/v1/chat/completions` | POST | Chat completion requests |
| `completions` | `/v1/completions` | POST | Text completion requests |
| `embeddings` | `/v1/embeddings` | POST | Text embedding requests |
| `models` | `/v1/models` | GET | List available models |
| `observability`| `/metrics` | GET | Prometheus metrics |

**Sources**: [python/openai/openai_frontend/frontend/fastapi_frontend.py:89-106]()

### Request Flow for Chat Completions

When a request hits `/v1/chat/completions`, the `ChatRouter` calls `TritonLLMEngine.chat()`.

1. **Prompt Preparation**: The engine uses `parse_chat_messages` and `apply_chat_template` to convert the message list into a single prompt string [python/openai/openai_frontend/engine/triton_engine.py:189-204]().
2. **Request Translation**: Depending on the detected backend, it calls `_create_vllm_generate_request` or `_create_trtllm_generate_request` [python/openai/openai_frontend/engine/triton_engine.py:210-224]().
3. **Inference**: It calls `model.async_infer(request)` to communicate with the Triton core [python/openai/openai_frontend/engine/triton_engine.py:246-248]().
4. **Response Formatting**: Responses are parsed via `_get_output` and wrapped in `CreateChatCompletionResponse` schemas [python/openai/openai_frontend/engine/triton_engine.py:261-286]().

**Sources**: [python/openai/openai_frontend/engine/triton_engine.py:182-286](), [python/openai/openai_frontend/engine/utils/triton.py:70-248]()

## Engine Layer: TritonLLMEngine

The `TritonLLMEngine` class (defined in `engine/triton_engine.py`) implements the core logic for managing model metadata and executing inference.

### TritonModelMetadata

The engine maintains a mapping of model names to `TritonModelMetadata` [python/openai/openai_frontend/engine/triton_engine.py:102-120](). This metadata includes:
- **Backend**: Detected backend type (e.g., `vllm`, `tensorrtllm`) [python/openai/openai_frontend/engine/triton_engine.py:106]().
- **Converters**: Specific functions for translating OpenAI requests to Triton tensors [python/openai/openai_frontend/engine/triton_engine.py:118-119]().
- **LoRA Configs**: List of supported adapters for the model [python/openai/openai_frontend/engine/triton_engine.py:112]().

**Sources**: [python/openai/openai_frontend/engine/triton_engine.py:101-149]()

## Request Conversion

The frontend supports two primary LLM backends, each requiring different input tensor formats.

### vLLM Format Conversion
The `_create_vllm_generate_request` function handles vLLM-specific inputs [python/openai/openai_frontend/engine/utils/triton.py:70-176]().
- **Sampling Parameters**: Most OpenAI parameters (temperature, top_p, etc.) are bundled into a single JSON string input named `sampling_parameters` [python/openai/openai_frontend/engine/utils/triton.py:173]().
- **Text Input**: The prompt is passed as `text_input` [python/openai/openai_frontend/engine/utils/triton.py:168]().

### TensorRT-LLM Format Conversion
The `_create_trtllm_generate_request` function translates requests for the TensorRT-LLM backend [python/openai/openai_frontend/engine/utils/triton.py:179-248]().
- **Explicit Tensors**: Unlike vLLM, parameters like `max_tokens`, `temperature`, and `top_p` are passed as individual tensors [python/openai/openai_frontend/engine/utils/triton.py:194-208]().
- **Stream**: A boolean tensor `stream` controls decoupled execution [python/openai/openai_frontend/engine/utils/triton.py:189]().

**Sources**: [python/openai/openai_frontend/engine/utils/triton.py:70-248]()

## Advanced Features

### LoRA Adapter Support
The frontend supports dynamic LoRA adapter selection. If a `lora_separator` is configured, the engine splits the requested model name to identify the base model and the adapter [python/openai/openai_frontend/engine/triton_engine.py:185]().
- **vLLM**: The adapter name is passed inside the `sampling_parameters` JSON [python/openai/openai_frontend/engine/utils/triton.py:152]().
- **TensorRT-LLM**: Requires a `lora_task_id` and optional paths to weights [python/openai/openai_frontend/engine/utils/triton.py:221-224]().

**Sources**: [python/openai/openai_frontend/engine/triton_engine.py:182-187](), [python/openai/openai_frontend/engine/utils/triton.py:61-68]()

### Tool Calling
Tool calling is supported through specific parsers like `Llama3ToolCallParser` or `MistralToolCallParser` [python/openai/openai_frontend/engine/triton_engine.py:143-147]().
- The engine uses `ToolParserManager` to select the correct logic for extracting function calls from model-generated text [python/openai/openai_frontend/engine/triton_engine.py:143-147]().
- For vLLM, `structured_outputs` parameters are used to guide the model toward valid JSON tool calls [python/openai/openai_frontend/engine/utils/triton.py:154-160]().

**Sources**: [python/openai/openai_frontend/engine/triton_engine.py:143-147](), [python/openai/openai_frontend/engine/utils/triton.py:154-160]()

### API Restriction Middleware
The `APIRestrictionMiddleware` (in `middleware/api_restriction.py`) allows administrators to restrict access to specific endpoints based on custom headers and keys [python/openai/openai_frontend/frontend/fastapi/middleware/api_restriction.py:175-229]().
- It maps features like `inference`, `model-repository`, and `metrics` to specific URL paths [python/openai/openai_frontend/frontend/fastapi/middleware/api_restriction.py:53-70]().
- Requests to restricted paths are blocked unless they provide the correct `X-API-Key` or configured header [python/openai/openai_frontend/frontend/fastapi/middleware/api_restriction.py:118-132]().

**Sources**: [python/openai/openai_frontend/frontend/fastapi/middleware/api_restriction.py:1-229]()

## Deployment Instructions

To launch the OpenAI-compatible frontend:

1. **Install Dependencies**: Requirements are listed in `python/openai/requirements.txt`, including `fastapi`, `tritonserver` (Python bindings), and `openai` [python/openai/requirements.txt:27-41]().
2. **Run the Server**:
   ```bash
   python3 openai_frontend/main.py \
     --model-repository /path/to/repo \
     --tokenizer meta-llama/Meta-Llama-3.1-8B-Instruct
   ```
3. **Optional Flags**:
   - `--backend`: Force `vllm` or `tensorrtllm` translation logic [python/openai/openai_frontend/main.py:106-111]().
   - `--lora-separator`: Enable adapter support [python/openai/openai_frontend/main.py:112-117]().
   - `--openai-restricted-api`: Secure specific endpoints [python/openai/openai_frontend/main.py:177-183]().

**Sources**: [python/openai/README.md:52-58](), [python/openai/openai_frontend/main.py:86-183]()

---

# Page: SDK Container and Tools

# SDK Container and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.sdk](Dockerfile.sdk)
- [README.md](README.md)
- [TRITON_VERSION](TRITON_VERSION)
- [build.py](build.py)
- [deploy/aws/values.yaml](deploy/aws/values.yaml)
- [deploy/gcp/values.yaml](deploy/gcp/values.yaml)
- [deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml](deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml)
- [deploy/gke-marketplace-app/server-deployer/build_and_push.sh](deploy/gke-marketplace-app/server-deployer/build_and_push.sh)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml)
- [deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml](deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml)
- [deploy/gke-marketplace-app/server-deployer/schema.yaml](deploy/gke-marketplace-app/server-deployer/schema.yaml)
- [docs/customization_guide/compose.md](docs/customization_guide/compose.md)
- [docs/user_guide/performance_tuning.md](docs/user_guide/performance_tuning.md)
- [qa/L0_client_java/test.sh](qa/L0_client_java/test.sh)
- [qa/L0_libtorch_io_names/io_names_client.py](qa/L0_libtorch_io_names/io_names_client.py)
- [qa/L0_libtorch_io_names/test.sh](qa/L0_libtorch_io_names/test.sh)
- [qa/L0_sdk/grpc_test.cc](qa/L0_sdk/grpc_test.cc)
- [qa/L0_sdk/http_test.cc](qa/L0_sdk/http_test.cc)
- [qa/L0_sdk/test.sh](qa/L0_sdk/test.sh)
- [qa/L0_simple_go_client/test.sh](qa/L0_simple_go_client/test.sh)

</details>



## Purpose and Scope

This page describes the Triton SDK Docker container (`nvcr.io/nvidia/tritonserver:<version>-py3-sdk`), its build process, its contents, and the primary tools it ships: the client libraries, `perf_analyzer`, and `genai-perf`. The SDK container is the recommended environment for developing client applications, running performance benchmarks, and executing client-side QA tests against a running Triton server.

For information about the native C++, Python, and Java client library APIs themselves, see [7.1](). For the OpenAI-compatible frontend, see [7.2](). For how the QA image uses the SDK as a base, see [8.1]().

---

## Build Structure

The SDK container is defined in `Dockerfile.sdk` as a two-stage Docker build. The first stage (`sdk_build`) compiles the client libraries from source. The second stage assembles the final image by copying the compiled artifacts into a fresh copy of the base image.

**SDK Container Multi-Stage Build**

```mermaid
flowchart TD
  BaseImage["\"BASE_IMAGE\n(tritonserver:<ver>-py3-min)\""]
  SdkBuildStage["\"Stage: sdk_build\nInstall build tools\n(Maven, JDK, rapidjson, OpenCV...)\""]
  CmakeBuild["\"cmake client/\nTargets: cc-clients, java-clients, python-clients\nInstall prefix: /workspace/install\""]
  JavaBindings["\"install_dependencies_and_build.sh\n(linux/amd64 only)\nJava API bindings -> /workspace/install/java-api-bindings\""]
  FinalStage["\"Stage: final\nBASE_IMAGE (fresh copy)\""]
  CopyInstall["\"COPY --from=sdk_build /workspace/install/ install/\""]
  CopyClient["\"COPY --from=sdk_build /workspace/client/ client/\""]
  PipInstall["\"pip install tritonclient[all]\ngenai-perf\nModel Analyzer\""]
  DCGMInstall["\"apt install datacenter-gpu-manager\n(if TRITON_ENABLE_GPU=ON)\""]
  QACopy["\"COPY qa/L0_sdk\nCOPY qa/L0_client_build_variants\nCOPY client tests -> qa/python_client_unit_tests/\""]
  Tarball["\"tar zcf v\$VERSION.clients.tar.gz\n/workspace/install/*\""]

  BaseImage --> SdkBuildStage
  SdkBuildStage --> CmakeBuild
  CmakeBuild --> JavaBindings
  BaseImage --> FinalStage
  JavaBindings --> CopyInstall
  CmakeBuild --> CopyInstall
  CmakeBuild --> CopyClient
  CopyInstall --> FinalStage
  CopyClient --> FinalStage
  FinalStage --> PipInstall
  FinalStage --> DCGMInstall
  FinalStage --> QACopy
  CopyInstall --> Tarball
```

Sources: [Dockerfile.sdk:49-134](), [Dockerfile.sdk:136-247]()

---

## CMake Build Flags (sdk_build Stage)

The client library build in `sdk_build` uses the following CMake configuration:

| CMake Flag | Value | Effect |
|---|---|---|
| `TRITON_ENABLE_PERF_ANALYZER` | `OFF` | perf_analyzer not built from source in this stage |
| `TRITON_ENABLE_CC_HTTP` | `ON` | C++ HTTP client |
| `TRITON_ENABLE_CC_GRPC` | `ON` | C++ gRPC client |
| `TRITON_ENABLE_PYTHON_HTTP` | `ON` | Python HTTP client |
| `TRITON_ENABLE_PYTHON_GRPC` | `ON` | Python gRPC client |
| `TRITON_ENABLE_JAVA_HTTP` | `ON` | Java HTTP client |
| `TRITON_ENABLE_EXAMPLES` | `ON` | Client example binaries |
| `TRITON_ENABLE_TESTS` | `ON` | Test executables |
| `TRITON_ENABLE_GPU` | `${TRITON_ENABLE_GPU}` | GPU support in clients |

Sources: [Dockerfile.sdk:112-124]()

---

## Container Contents

**SDK Container Directory Layout**

```mermaid
flowchart LR
  Workspace["/workspace"]
  Install["/workspace/install/"]
  InstallBin["/workspace/install/bin/\n(image_client, simple_grpc_infer_client, ...)"]
  InstallLib["/workspace/install/lib/\n(libgrpcclient.so, libhttpclient.so, ...)"]
  InstallPython["/workspace/install/python/\n(tritonclient-*.whl)"]
  InstallJava["/workspace/install/java-api-bindings/\n(.jar files, linux/amd64 only)"]
  Client["/workspace/client/\n(full client source tree)"]
  QA["/workspace/qa/"]
  QAL0sdk["/workspace/qa/L0_sdk/"]
  QAL0client["/workspace/qa/L0_client_build_variants/"]
  QAPython["/workspace/qa/python_client_unit_tests/"]
  Images["/workspace/images/mug.jpg"]
  Tarball["/workspace/v\$VERSION.clients.tar.gz"]

  Workspace --> Install
  Install --> InstallBin
  Install --> InstallLib
  Install --> InstallPython
  Install --> InstallJava
  Workspace --> Client
  Workspace --> QA
  QA --> QAL0sdk
  QA --> QAL0client
  QA --> QAPython
  Workspace --> Images
  Workspace --> Tarball
```

Sources: [Dockerfile.sdk:174-204]()

### Installed System Packages

The final SDK stage installs the following runtime packages via `apt-get`:

| Package | Purpose |
|---|---|
| `default-jdk` | Java runtime for Java client |
| `libopencv-core-dev`, `libopencv-dev` | Image processing for example clients |
| `libb64-dev` | Base64 encoding (HTTP client) |
| `libgoogle-perftools-dev` | tcmalloc for performance |
| `libssl-dev` | TLS for gRPC/HTTP |
| `maven` | Java build tool |
| `python3`, `python3-pip` | Python client runtime |
| `python3-pdfkit` | PDF generation in tooling |
| `vim`, `wget`, `curl`, `git` | General utility tools |

Sources: [Dockerfile.sdk:150-172]()

---

## Python Client Package (`tritonclient`)

The `tritonclient` wheel is built from source in `sdk_build` and installed into the final image. The install command selects the `[all]` extras to pull in all protocol support:

```
find install/python/ -maxdepth 1 -type f -name "tritonclient-*linux*.whl" | \
    xargs printf -- '%s[all]' | xargs pip3 install --upgrade
```

This installs the `tritonclient` package with HTTP, gRPC, and utility modules. In addition, `numpy<2`, `pillow`, and `attrdict` are installed to support running the bundled client examples.

Sources: [Dockerfile.sdk:198-201]()

---

## genai-perf

`genai-perf` is installed unconditionally via pip:

```
pip3 install genai-perf
```

`genai-perf` is an LLM-focused benchmarking tool that wraps `perf_analyzer` to handle generative AI workload patterns, including token streaming and chat completion payloads. It is the primary tool for benchmarking LLM backends served through Triton.

Sources: [Dockerfile.sdk:204]()

---

## Model Analyzer

Model Analyzer is installed from its git repository using a tag passed in as a build argument:

```
ARG TRITON_MODEL_ANALYZER_REPO_TAG
ARG TRITON_MODEL_ANALYZER_REPO="${TRITON_REPO_ORGANIZATION}/model_analyzer@${TRITON_MODEL_ANALYZER_REPO_TAG}"
RUN pip3 install "git+${TRITON_MODEL_ANALYZER_REPO}"
```

Model Analyzer profiles Triton models across different configuration parameters (batch sizes, instance counts, etc.) and recommends optimal `config.pbtxt` settings. It depends on DCGM for GPU metrics collection.

Sources: [Dockerfile.sdk:223-225]()

---

## DCGM Integration

NVIDIA DCGM (Data Center GPU Manager) is installed conditionally when `TRITON_ENABLE_GPU=ON`. It installs `datacenter-gpu-manager-4-core` and `datacenter-gpu-manager-4-dev` at the version specified by the `DCGM_VERSION` build argument (default: `4.5.3-1`).

The installation detects architecture and selects the correct APT repository:

- `x86_64` → `ubuntu2404/x86_64/cuda-keyring`
- other (ARM) → `ubuntu2404/sbsa/cuda-keyring`

Model Analyzer uses DCGM to collect GPU utilization, memory, and power metrics during profiling runs.

Sources: [Dockerfile.sdk:207-216](), [Dockerfile.sdk:44](), [build.py:80]()

---

## Environment Variables

The final SDK image sets the following environment variables:

| Variable | Value | Purpose |
|---|---|---|
| `PATH` | `/workspace/install/bin:${PATH}` | Exposes compiled client binaries (e.g., `image_client`) |
| `LD_LIBRARY_PATH` | `/workspace/install/lib:${LD_LIBRARY_PATH}` | Exposes `libgrpcclient.so`, `libhttpclient.so` |
| `LD_LIBRARY_PATH` (append) | `/opt/hpcx/ompi/lib` | Required for Perf Analyzer CI tests (DLIS-3631) |
| `TCMALLOC_RELEASE_RATE` | `200` | tcmalloc tuning when `LD_PRELOAD` is used |
| `NVIDIA_PRODUCT_NAME` | `"Triton Server SDK"` | Banner identification |
| `DEBIAN_FRONTEND` | `noninteractive` | Suppress apt prompts during build |
| `PIP_BREAK_SYSTEM_PACKAGES` | `1` | Allow pip installs into system Python |

Sources: [Dockerfile.sdk:239-244]()

---

## Tool Relationships

**SDK Tools and Their Relationships**

```mermaid
flowchart LR
  SDKContainer["\"SDK Container\n(tritonserver:<ver>-py3-sdk)\""]

  CppClients["\"C++ Clients\n/workspace/install/bin/\nimage_client\nsimple_grpc_infer_client\nsimple_http_infer_client\""]
  libgrpc["\"libgrpcclient.so\n/workspace/install/lib/\""]
  libhttp["\"libhttpclient.so\n/workspace/install/lib/\""]

  PythonPkg["\"tritonclient[all]\ntritonclient.grpc\ntritonclient.http\ntritonclient.utils\""]
  JavaClient["\"Java HTTP Client\n/workspace/install/java-api-bindings/*.jar\""]

  GenAIPerf["\"genai-perf\n(pip installed)\nwraps perf_analyzer\""]
  ModelAnalyzer["\"model_analyzer\n(pip installed)\nrequires DCGM\""]
  DCGM["\"datacenter-gpu-manager\n(apt installed)\nGPU metrics\""]

  TritonServer["\"Triton Server\n(separate container)\nHTTP :8000\ngRPC :8001\""]

  SDKContainer --> CppClients
  SDKContainer --> PythonPkg
  SDKContainer --> JavaClient
  SDKContainer --> GenAIPerf
  SDKContainer --> ModelAnalyzer
  ModelAnalyzer --> DCGM
  CppClients --> libgrpc
  CppClients --> libhttp
  PythonPkg -.->|"inference requests"| TritonServer
  CppClients -.->|"inference requests"| TritonServer
  JavaClient -.->|"inference requests"| TritonServer
  GenAIPerf -.->|"benchmark requests"| TritonServer
  ModelAnalyzer -.->|"profile requests"| TritonServer
```

Sources: [Dockerfile.sdk:112-124](), [Dockerfile.sdk:195-225]()

---

## QA Tests Included

The SDK container ships two QA test suites for CI validation:

| Path in Container | Source | Purpose |
|---|---|---|
| `/workspace/qa/L0_sdk` | `qa/L0_sdk` | SDK smoke tests (client build, library loading) |
| `/workspace/qa/L0_client_build_variants` | `qa/L0_client_build_variants` | Tests alternate client build configurations |
| `/workspace/qa/python_client_unit_tests/` | `client/src/python/library/tests/*` | Python `tritonclient` unit tests |

Sources: [Dockerfile.sdk:185-190]()

---

## Using the SDK Container

### Quick Start (from README)

```bash
# Start the Triton server (separate terminal)
docker run --gpus=1 --rm --net=host \
    -v ${PWD}/model_repository:/models \
    nvcr.io/nvidia/tritonserver:26.03-py3 \
    tritonserver --model-repository=/models

# Run a client example from the SDK container
docker run -it --rm --net=host \
    nvcr.io/nvidia/tritonserver:26.03-py3-sdk \
    /workspace/install/bin/image_client \
    -m densenet_onnx -c 3 -s INCEPTION /workspace/images/mug.jpg
```

Sources: [README.md:97-102]()

### Kubernetes Pod (perf_analyzer)

The SDK container is used as a Kubernetes pod to run `perf_analyzer` against a Triton service in a cluster. The pod keeps running via a sleep loop so that `kubectl exec` can be used to invoke tools interactively.

```yaml
# deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml
spec:
  containers:
  - image: nvcr.io/nvidia/tritonserver:26.03-py3-sdk
    command: [ "/bin/bash", "-c", "--" ]
    args: [ "while true; do sleep 30; done;" ]
```

Sources: [deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml:36-43]()

### Building the SDK Image

The SDK image is produced by `build.py` as part of the standard Docker build workflow (see [2.1]()). The `Dockerfile.sdk` consumes the following key build arguments that must match the server build:

| Build Arg | Default | Description |
|---|---|---|
| `BASE_IMAGE` | `tritonserver:26.03-py3-min` | Base Triton minimum image |
| `TRITON_CLIENT_REPO_TAG` | `main` | Client repo branch/tag |
| `TRITON_COMMON_REPO_TAG` | `main` | Common repo branch/tag |
| `TRITON_CORE_REPO_TAG` | `main` | Core repo branch/tag |
| `TRITON_ENABLE_GPU` | `ON` | Whether to include DCGM |
| `DCGM_VERSION` | `4.5.3-1` | DCGM package version |
| `JAVA_BINDINGS_MAVEN_VERSION` | `3.8.4` | Maven version for Java bindings |
| `JAVA_BINDINGS_JAVACPP_PRESETS_TAG` | `1.5.8` | JavaCPP presets version |

Sources: [Dockerfile.sdk:32-48](), [build.py:73-82]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.QA](Dockerfile.QA)
- [qa/L0_batcher/batcher_test.py](qa/L0_batcher/batcher_test.py)
- [qa/L0_batcher/test.sh](qa/L0_batcher/test.sh)
- [qa/L0_infer/infer_test.py](qa/L0_infer/infer_test.py)
- [qa/L0_infer/test.sh](qa/L0_infer/test.sh)
- [qa/L0_input_validation/input_validation_test.py](qa/L0_input_validation/input_validation_test.py)
- [qa/L0_input_validation/test.sh](qa/L0_input_validation/test.sh)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_non_linear_format_io/config.pbtxt](qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_non_linear_format_io/config.pbtxt)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_non_linear_format_io/expected](qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_non_linear_format_io/expected)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_outut_non_linear_format_io/config.pbtxt](qa/L0_model_config/autofill_noplatform/tensorrt/bad_outut_non_linear_format_io/config.pbtxt)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_outut_non_linear_format_io/expected](qa/L0_model_config/autofill_noplatform/tensorrt/bad_outut_non_linear_format_io/expected)
- [qa/L0_model_config/autofill_noplatform_success/tensorrt/no_config_non_linear_format_io/expected](qa/L0_model_config/autofill_noplatform_success/tensorrt/no_config_non_linear_format_io/expected)
- [qa/L0_model_config/test.sh](qa/L0_model_config/test.sh)
- [qa/L0_sequence_batcher/sequence_batcher_test.py](qa/L0_sequence_batcher/sequence_batcher_test.py)
- [qa/L0_sequence_batcher/test.sh](qa/L0_sequence_batcher/test.sh)
- [qa/L0_trt_reformat_free/test.sh](qa/L0_trt_reformat_free/test.sh)
- [qa/L0_trt_reformat_free/trt_reformat_free_test.py](qa/L0_trt_reformat_free/trt_reformat_free_test.py)
- [qa/L0_trt_shape_tensors/test.sh](qa/L0_trt_shape_tensors/test.sh)
- [qa/L0_trt_shape_tensors/trt_shape_tensor_test.py](qa/L0_trt_shape_tensors/trt_shape_tensor_test.py)
- [qa/common/infer_util.py](qa/common/infer_util.py)
- [qa/common/sequence_util.py](qa/common/sequence_util.py)
- [qa/common/shm_util.py](qa/common/shm_util.py)
- [qa/common/util.sh](qa/common/util.sh)
- [src/test/CMakeLists.txt](src/test/CMakeLists.txt)
- [src/test/tensor_size_test.cc](src/test/tensor_size_test.cc)

</details>



This document is a landing page for the Triton Inference Server QA testing infrastructure. The framework enables automated testing of server functionality, model backends, protocol implementations, and performance characteristics. For information about building and deploying Triton, see page [2](). For details on specific backend testing, see page [6]().

---

## Overview

The Triton testing framework consists of four primary subsystems, each described in detail in sub-pages:

| Sub-page | Title | Summary |
|----------|-------|---------|
| [8.1]() | QA Environment | The `Dockerfile.QA` multi-stage build: what gets installed, the `/opt/tritonserver/qa/` directory layout |
| [8.2]() | Model Generation for Testing | The `gen_qa_model_repository` orchestration script and per-backend Python generators |
| [8.3]() | Test Suites | L0 functional test suites, the `util.sh` harness, `TestResultCollector` conventions |
| [8.4]() | Performance Testing | `perf_analyzer` benchmarks, Valgrind Massif memory profiling, nightly reporting |

The framework supports lifecycle management, inference correctness, backend functionality, protocol compliance, storage integration, and performance benchmarking.

Sources: [Dockerfile.QA:1-389](), [qa/common/gen_qa_model_repository:1-619]()

---

## QA Docker Environment

### Container Structure

The QA environment is built through a multi-stage Docker process that assembles test artifacts, client libraries, and test dependencies:

```mermaid
graph TB
    subgraph "Build Artifacts"
        CIBASE["CIBASE_IMAGE<br/>tritonserver_cibase<br/>Test Executables"]
        SDK["SDK_IMAGE<br/>tritonserver_sdk<br/>Client Libraries"]
    end
    
    subgraph "QA Container Build"
        BaseImage["BASE_IMAGE<br/>tritonserver<br/>Production Server"]
        TestDeps["Test Dependencies<br/>valgrind, opencv,<br/>protobuf, python3"]
        ClientTools["Client Tools<br/>grpcclient.so<br/>httpclient.so<br/>tritonclient whl"]
        TestArtifacts["Test Artifacts<br/>qa/ directory<br/>models/, clients/"]
    end
    
    subgraph "Final QA Image"
        QAEnv["/opt/tritonserver/qa/<br/>L0_lifecycle/<br/>L0_infer/<br/>L0_backend_python/<br/>clients/<br/>pkgs/"]
    end
    
    CIBASE -->|Copy test executables| TestArtifacts
    SDK -->|Copy client libraries| ClientTools
    BaseImage --> TestDeps
    TestDeps --> TestArtifacts
    ClientTools --> TestArtifacts
    TestArtifacts --> QAEnv
    
    style QAEnv fill:#e1ffe1
```

**Diagram: QA Container Build Pipeline**

The QA container is constructed from multiple source images and installs comprehensive test dependencies.

Sources: [Dockerfile.QA:27-43](), [Dockerfile.QA:288-304](), [Dockerfile.QA:308-389]()

> See page [8.1]() for the complete QA environment description.

### Test Dependencies Installation

The QA environment installs a complete set of testing tools and language support:

| Dependency Category | Packages | Purpose |
|---------------------|----------|---------|
| Memory Testing | `valgrind` | Memory leak detection and profiling |
| Image Processing | `libopencv-dev`, `libopencv-core-dev` | Computer vision model testing |
| Serialization | `protobuf-compiler`, `python3-protobuf` | Protocol buffer handling |
| Language Runtimes | `openjdk-11-jdk`, `python3-dev`, `npm` | Multi-language client testing |
| Build Tools | `cmake`, `build-essential`, `swig` | Native extension compilation |
| Cloud CLIs | `awscli`, `gsutil` | Cloud storage testing |
| Protocols | `libzmq3-dev`, `grpcio` | Communication protocol testing |

Sources: [Dockerfile.QA:327-353]()

### Test Artifact Organization

Test artifacts are copied from build containers and organized into the `/opt/tritonserver/qa/` directory structure:

```mermaid
graph LR
    subgraph "Test Artifacts from CIBASE"
        Executables["Test Executables<br/>simple<br/>memory_alloc<br/>multi_server<br/>query_test"]
        Backends["Backend Libraries<br/>libtriton_identity.so<br/>libtriton_repeat.so<br/>triton_shm_monitor.so"]
        Models["Test Models<br/>repeat_int32<br/>square_int32<br/>identity_fp32"]
    end
    
    subgraph "Artifacts from SDK"
        ClientLibs["Client Libraries<br/>libgrpcclient.so<br/>libhttpclient.so"]
        ClientScripts["Client Scripts<br/>Python clients<br/>Java JARs"]
        GeneratedCode["Generated Code<br/>Go protobuf<br/>JavaScript gRPC"]
    end
    
    subgraph "QA Directory Layout"
        L0Tests["L0_* Tests<br/>L0_lifecycle<br/>L0_infer<br/>L0_backend_python"]
        Common["qa/common/<br/>util.sh<br/>infer_util.py"]
        ClientsDir["qa/clients/<br/>perf_analyzer<br/>Client libraries"]
        PkgsDir["qa/pkgs/<br/>tritonclient*.whl"]
    end
    
    Executables --> L0Tests
    Backends --> L0Tests
    Models --> L0Tests
    ClientLibs --> ClientsDir
    ClientScripts --> ClientsDir
    GeneratedCode --> L0Tests
    
    style L0Tests fill:#e1ffe1
```

**Diagram: Test Artifact Organization in QA Container**

Test artifacts are systematically organized to support different test categories and execution patterns.

Sources: [Dockerfile.QA:80-232](), [Dockerfile.QA:241-284](), [Dockerfile.QA:291-303]()

---

## Model Generation Infrastructure

### Generation Script Architecture

The `gen_qa_model_repository` script orchestrates automated model generation across multiple ML frameworks using containerized environments:

```mermaid
graph TB
    subgraph "Orchestration Script"
        MainScript["gen_qa_model_repository<br/>Bash orchestrator"]
        Config["Configuration<br/>TRITON_VERSION<br/>PYTORCH_IMAGE<br/>TENSORRT_IMAGE<br/>CUDA_DEVICE"]
    end
    
    subgraph "Framework-Specific Scripts"
        ONNXScript["gen.ONNXRuntime...sh<br/>ONNX model generation<br/>onnx==1.16.1"]
        PyTorchScript["gen.PyTorch...sh<br/>PyTorch model generation<br/>libtorch models"]
        TRTScript["gen.TensorRT...sh<br/>TensorRT model generation<br/>.plan files"]
        OpenVINOScript["gen.OpenVINO...sh<br/>OpenVINO models<br/>openvino==2024.5.0"]
    end
    
    subgraph "Python Generators"
        GenQAModels["gen_qa_models.py<br/>Basic models"]
        GenIdentity["gen_qa_identity_models.py<br/>Identity models"]
        GenSequence["gen_qa_sequence_models.py<br/>Sequence models"]
        GenReshape["gen_qa_reshape_models.py<br/>Reshape models"]
        GenEnsemble["gen_qa_ensemble_models.py<br/>Ensemble models"]
    end
    
    subgraph "Output Repositories"
        QAModel["qa_model_repository"]
        QAVariable["qa_variable_model_repository"]
        QASequence["qa_sequence_model_repository"]
        QAEnsemble["qa_ensemble_model_repository"]
        QATRTPlugin["qa_trt_plugin_model_repository"]
    end
    
    MainScript --> Config
    Config --> ONNXScript
    Config --> PyTorchScript
    Config --> TRTScript
    Config --> OpenVINOScript
    
    ONNXScript --> GenQAModels
    PyTorchScript --> GenQAModels
    TRTScript --> GenQAModels
    OpenVINOScript --> GenQAModels
    
    GenQAModels --> QAModel
    GenIdentity --> QAModel
    GenSequence --> QASequence
    GenReshape --> QAModel
    GenQAModels --> QAEnsemble
    
    style MainScript fill:#fff4e1
    style QAModel fill:#e1ffe1
```

**Diagram: Model Generation Architecture**

The generation infrastructure uses containerized framework images to create consistent test models across backends.

Sources: [qa/common/gen_qa_model_repository:50-114](), [qa/common/gen_qa_model_repository:115-363]()

> See page [8.2]() for complete model generation documentation.

### Docker Volume Management

Model generation uses Docker volumes for persistent storage and efficient artifact transfer:

```mermaid
graph LR
    subgraph "Volume Setup"
        CreateVol["docker volume create<br/>DOCKER_VOLUME"]
        InitDirs["Create directory structure<br/>mkdir -p $TRITON_MDLS_BLD_DIR"]
    end
    
    subgraph "Container Operations"
        CopyScripts["docker cp scripts<br/>to volume"]
        RunONNX["docker run UBUNTU_IMAGE<br/>ONNX generation"]
        RunPyTorch["docker run PYTORCH_IMAGE<br/>PyTorch generation"]
        RunTRT["docker run TENSORRT_IMAGE<br/>TensorRT generation"]
    end
    
    subgraph "Output Structure"
        BldDir["/mnt/$CI_JOB_ID/$TRITON_VERSION/<br/>qa_model_repository/<br/>qa_variable_model_repository/<br/>qa_sequence_model_repository/"]
    end
    
    subgraph "Artifact Retrieval"
        CopyOut["docker cp models to /tmp/<br/>if not in CI"]
        Cleanup["docker volume rm<br/>if not in CI"]
    end
    
    CreateVol --> InitDirs
    InitDirs --> CopyScripts
    CopyScripts --> RunONNX
    CopyScripts --> RunPyTorch
    CopyScripts --> RunTRT
    
    RunONNX --> BldDir
    RunPyTorch --> BldDir
    RunTRT --> BldDir
    
    BldDir --> CopyOut
    CopyOut --> Cleanup
    
    style BldDir fill:#e1ffe1
```

**Diagram: Docker Volume-Based Model Generation Workflow**

Models are generated in Docker volumes to maintain isolation and enable parallel generation across frameworks.

Sources: [qa/common/gen_qa_model_repository:373-521]()

---

## Test Suite Organization

### L0 Test Categories

Tests are organized into L0 (Level 0) categories representing different functional areas:

```mermaid
graph TB
    subgraph "Model Lifecycle Tests"
        L0Lifecycle["L0_lifecycle<br/>Load/unload<br/>Polling<br/>Explicit control"]
        L0ModelControl["L0_model_control<br/>API-driven loading<br/>Version management"]
    end
    
    subgraph "Inference Tests"
        L0Infer["L0_infer<br/>Basic inference<br/>Batching<br/>Data types"]
        L0InferSHM["L0_infer_shm<br/>System shared memory"]
        L0InferCudaSHM["L0_infer_cudashm<br/>CUDA shared memory"]
    end
    
    subgraph "Backend Tests"
        L0Python["L0_backend_python<br/>Python models<br/>BLS<br/>Decoupled"]
        L0Identity["L0_backend_identity<br/>Identity backend<br/>CPU/GPU placement"]
        L0TRTPlugin["L0_trt_plugin<br/>Custom TRT plugins"]
    end
    
    subgraph "Protocol Tests"
        L0HTTP["L0_http<br/>REST API<br/>Generate extension"]
        L0GRPC["L0_grpc<br/>gRPC protocol<br/>Streaming"]
        L0SharedMem["L0_shared_memory<br/>L0_cuda_shared_memory<br/>Zero-copy transfer"]
    end
    
    subgraph "Batching Tests"
        L0Batcher["L0_batcher<br/>Dynamic batching<br/>Queue management"]
        L0SeqBatcher["L0_sequence_batcher<br/>Stateful models<br/>Control inputs"]
    end
    
    subgraph "Storage Tests"
        L0S3["L0_storage_S3<br/>AWS S3 integration"]
        L0GCS["L0_storage_GCS<br/>Google Cloud Storage"]
        L0Azure["L0_storage_azure<br/>Azure Blob Storage"]
    end
    
    style L0Lifecycle fill:#e1ffe1
    style L0Infer fill:#e1f5ff
    style L0Python fill:#fff4e1
```

**Diagram: L0 Test Category Organization**

Tests are categorized by functional area to enable targeted testing and parallel execution.

Sources: [Dockerfile.QA:82-149](), [Dockerfile.QA:204-231]()

> See page [8.3]() for full test suite documentation.

### Test Structure Pattern

Each L0 test follows a consistent structure using shell orchestration and Python implementations.

```mermaid
graph LR
    subgraph "Test Directory Structure"
        TestDir["L0_lifecycle/<br/>or L0_infer/<br/>or L0_backend_python/"]
        TestScript["test.sh<br/>Shell orchestrator"]
        PythonTest["lifecycle_test.py<br/>Python unit tests"]
        Models["models/<br/>Test model repository"]
        Config["config files<br/>config.pbtxt variants"]
    end
    
    subgraph "Common Utilities"
        Util["../common/util.sh<br/>run_server()<br/>wait_for_model_stable()"]
        InferUtil["../common/infer_util.py<br/>infer_exact()<br/>infer_zero()"]
        TestUtil["../common/test_util.py<br/>TestResultCollector"]
    end
    
    TestScript --> PythonTest
    TestScript --> Util
    PythonTest --> InferUtil
    PythonTest --> TestUtil
    TestScript --> Models
    PythonTest --> Models
    
    style TestScript fill:#fff4e1
```

**Diagram: Standard L0 Test Structure**

Sources: [qa/L0_infer/test.sh:111-114](), [qa/L0_infer/infer_test.py:29-39](), [qa/common/util.sh:180-203]()

### Common Utility Functions

The testing framework provides shared utilities for consistent test implementation.

**Server Management (`qa/common/util.sh`):**

| Function | Purpose |
|----------|---------|
| `run_server` | Start `tritonserver` and block until ready | [qa/common/util.sh:180-203]() |
| `wait_for_server_ready` | Poll health endpoint until 200 OK | [qa/common/util.sh:62-90]() |
| `wait_for_model_stable` | Poll until all models reach stable load state | [qa/common/util.sh:128-148]() |
| `gdb_helper` | Dump backtrace/core on server hang or segfault | [qa/common/util.sh:150-175]() |

**Python Test Utilities (`qa/common/infer_util.py`):**

| Function | Purpose |
|----------|---------|
| `infer_exact` | Run inference and validate outputs against exact expected values | [qa/common/infer_util.py:95-200]() |
| `completion_callback` | Handle async streaming inference results | [qa/common/infer_util.py:89-91]() |

**`TestResultCollector` (`qa/common/test_util.py`):**

The `TestResultCollector` class extends `unittest.TestCase`. Test classes inherit from it to write structured JSON results to `test_results.txt` via `tearDownClass`.

Sources: [qa/L0_infer/infer_test.py:64-65](), [qa/L0_batcher/batcher_test.py:83-84]()

---

## Performance Testing Infrastructure

### perf_analyzer Integration

Performance tests use `perf_analyzer` to measure throughput and latency under various conditions:

| Test Suite | Focus Area | Metrics Measured |
|------------|------------|------------------|
| `L0_batcher` | Dynamic batching | Throughput vs batch size, queue delay impact |
| `L0_sequence_batcher` | Stateful models | Latency across sequence steps |
| `L0_perf_resnet` | Standard benchmarks | ResNet-50 performance profile |

Sources: [qa/L0_batcher/test.sh:45-47](), [qa/L0_sequence_batcher/test.sh:49-51]()

> See page [8.4]() for the complete performance testing documentation.

---

## Specialized Testing

### Memory and Stress Testing

The framework includes variants for memory growth and leak detection:

- **Valgrind**: Used in suites like `L0_infer` and `L0_batcher` when `TEST_VALGRIND=1` is set. It executes the server under `valgrind --leak-check=full`.
- **Shared Memory**: Tests like `L0_infer` specifically validate system and CUDA shared memory paths via `TEST_SYSTEM_SHARED_MEMORY` and `TEST_CUDA_SHARED_MEMORY` flags.

Sources: [qa/L0_infer/test.sh:58-71](), [qa/L0_batcher/test.sh:49-60](), [qa/L0_sequence_batcher/test.sh:60-79]()

### Model Configuration Autofill

The `L0_model_config` suite validates Triton's ability to automatically derive model configurations (inputs, outputs, max batch size) from the model files themselves (TensorRT, ONNX, LibTorch).

Sources: [qa/L0_model_config/test.sh:52-114]()

---

## Summary

The Triton testing framework provides comprehensive validation through:

1. **Automated Model Generation** - Consistent test models across all supported backends.
2. **Organized Test Suites** - L0 categories covering functional areas like batching, sequences, and lifecycle.
3. **Multi-Protocol Testing** - Validation of HTTP and gRPC implementations.
4. **Memory Safety Testing** - Valgrind integration for leak detection.
5. **Shared Memory Validation** - Zero-copy path testing for system and CUDA memory.

The framework enables rapid validation of Triton changes and ensures consistent behavior across platforms and deployment configurations.

---

# Page: QA Environment

# QA Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.QA](Dockerfile.QA)
- [qa/L0_batcher/batcher_test.py](qa/L0_batcher/batcher_test.py)
- [qa/L0_batcher/test.sh](qa/L0_batcher/test.sh)
- [qa/L0_infer/infer_test.py](qa/L0_infer/infer_test.py)
- [qa/L0_infer/test.sh](qa/L0_infer/test.sh)
- [qa/L0_input_validation/input_validation_test.py](qa/L0_input_validation/input_validation_test.py)
- [qa/L0_input_validation/test.sh](qa/L0_input_validation/test.sh)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_non_linear_format_io/config.pbtxt](qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_non_linear_format_io/config.pbtxt)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_non_linear_format_io/expected](qa/L0_model_config/autofill_noplatform/tensorrt/bad_input_non_linear_format_io/expected)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_outut_non_linear_format_io/config.pbtxt](qa/L0_model_config/autofill_noplatform/tensorrt/bad_outut_non_linear_format_io/config.pbtxt)
- [qa/L0_model_config/autofill_noplatform/tensorrt/bad_outut_non_linear_format_io/expected](qa/L0_model_config/autofill_noplatform/tensorrt/bad_outut_non_linear_format_io/expected)
- [qa/L0_model_config/autofill_noplatform_success/tensorrt/no_config_non_linear_format_io/expected](qa/L0_model_config/autofill_noplatform_success/tensorrt/no_config_non_linear_format_io/expected)
- [qa/L0_model_config/test.sh](qa/L0_model_config/test.sh)
- [qa/L0_sequence_batcher/sequence_batcher_test.py](qa/L0_sequence_batcher/sequence_batcher_test.py)
- [qa/L0_sequence_batcher/test.sh](qa/L0_sequence_batcher/test.sh)
- [qa/L0_trt_reformat_free/test.sh](qa/L0_trt_reformat_free/test.sh)
- [qa/L0_trt_reformat_free/trt_reformat_free_test.py](qa/L0_trt_reformat_free/trt_reformat_free_test.py)
- [qa/L0_trt_shape_tensors/test.sh](qa/L0_trt_shape_tensors/test.sh)
- [qa/L0_trt_shape_tensors/trt_shape_tensor_test.py](qa/L0_trt_shape_tensors/trt_shape_tensor_test.py)
- [qa/common/infer_util.py](qa/common/infer_util.py)
- [qa/common/sequence_util.py](qa/common/sequence_util.py)
- [qa/common/shm_util.py](qa/common/shm_util.py)
- [qa/common/util.sh](qa/common/util.sh)
- [src/test/CMakeLists.txt](src/test/CMakeLists.txt)
- [src/test/tensor_size_test.cc](src/test/tensor_size_test.cc)

</details>



## Purpose and Scope

The QA Environment establishes a comprehensive testing infrastructure for Triton Inference Server. It provides a Docker-based container image that includes all test dependencies, client libraries, pre-generated test models, test executables, and common utilities required to execute the complete test suite. This environment is built on top of the base Triton server image and SDK image, inheriting their artifacts while adding testing-specific components.

For information about the actual test suites and test execution, see **Test Suites (8.3)**. For model generation scripts, see **Model Generation for Testing (8.2)**. For performance testing infrastructure, see **Performance Testing (8.4)**.

---

## QA Container Build Architecture

The QA environment is constructed through a multi-stage Docker build process defined in [Dockerfile.QA:1-420](). This process assembles test artifacts from multiple source images and adds testing-specific dependencies.

### Build Stage Flow

The build orchestrates data from three primary images: `CIBASE_IMAGE` (containing test binaries), `SDK_IMAGE` (containing client libraries), and the `BASE_IMAGE` (the production server image).

```mermaid
graph TB
    subgraph "Source Images"
        CIBASE["CIBASE_IMAGE [Dockerfile.QA:28]<br/>(tritonserver_cibase)<br/>Test Artifacts"]
        SDK["SDK_IMAGE [Dockerfile.QA:29]<br/>(tritonserver_sdk)<br/>Client Libraries"]
        BASE["BASE_IMAGE [Dockerfile.QA:27]<br/>(tritonserver)<br/>Server Runtime"]
    end
    
    subgraph "Build Stages"
        Stage1["Stage 1: cibase [Dockerfile.QA:42]<br/>Copy test executables<br/>Build test backends<br/>Organize test models"]
        Stage2["Stage 2: sdk [Dockerfile.QA:288]<br/>Copy client libraries<br/>Copy language bindings"]
        Stage3["Stage 3: Final QA Image [Dockerfile.QA:308]<br/>Install test dependencies<br/>Setup directory structure"]
    end
    
    subgraph "Output Artifacts"
        QAImage["QA Container Image<br/>/opt/tritonserver/qa/<br/>- Test executables<br/>- Client libraries<br/>- Test models<br/>- Common utilities"]
    end
    
    CIBASE --> Stage1
    SDK --> Stage2
    BASE --> Stage3
    
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> QAImage
```

**Sources:** [Dockerfile.QA:27-42](), [Dockerfile.QA:288-308]()

---

## Directory Structure and Test Artifacts

The QA container organizes all testing resources under `/opt/tritonserver/qa/` with a well-defined structure that separates test suites, models, utilities, and client libraries.

### QA Directory Layout

```mermaid
graph TB
    subgraph "QA Root: /opt/tritonserver/qa/ [Dockerfile.QA:81]"
        Common["common/ [Dockerfile.QA:82]<br/>triton_shm_monitor*.so<br/>util.sh<br/>infer_util.py"]
        Clients["clients/ [Dockerfile.QA:290]<br/>perf_analyzer<br/>libgrpcclient.so<br/>libhttpclient.so<br/>*.py client scripts"]
        Pkgs["pkgs/ [Dockerfile.QA:291]<br/>tritonclient*.whl<br/>tritonserver*.whl"]
        
        subgraph "Test Suites"
            L0Life["L0_lifecycle/ [Dockerfile.QA:177]<br/>libtriton_identity.so<br/>lifecycle tests"]
            L0Infer["L0_infer/ [Dockerfile.QA:206]<br/>L0_infer_shm/<br/>L0_infer_cudashm/"]
            L0Backend["L0_backend_python/ [Dockerfile.QA:251]<br/>L0_backend_identity/"]
            L0Protocol["L0_http/ [Dockerfile.QA:111]<br/>L0_grpc/ [Dockerfile.QA:101]"]
        end
        
        subgraph "Test Models"
            SimpleModels["L0_simple_example/models/ [Dockerfile.QA:85]<br/>L0_shared_memory/models/ [Dockerfile.QA:95]"]
            CustomModels["custom_models/ [Dockerfile.QA:169]<br/>custom_sequence_int32/"]
            DecoupledModels["L0_decoupled/models/ [Dockerfile.QA:83]<br/>repeat_int32/<br/>square_int32/"]
        end
    end
    
    Common -.->|"util.sh source [qa/L0_infer/test.sh:114]"| L0Infer
    Common -.->|"infer_util.py import [qa/L0_infer/infer_test.py:36]"| L0Infer
```

**Sources:** [Dockerfile.QA:81-149](), [qa/L0_infer/test.sh:114](), [qa/L0_infer/infer_test.py:36]()

### Test Artifact Organization

| Directory Pattern | Purpose | Example Contents |
|------------------|---------|------------------|
| `L0_*` | Level 0 test suites | `test.sh`, `infer_test.py` |
| `qa/common/` | Shared utilities | `util.sh` [qa/common/util.sh:1](), `infer_util.py` [qa/common/infer_util.py:1]() |
| `qa/clients/` | Client libraries | `libgrpcclient.so` [Dockerfile.QA:294]() |
| `qa/custom_models/` | Custom backend models | `libtriton_sequence.so` [Dockerfile.QA:171]() |
| `L0_*_shm/` | Shared memory variants | `L0_infer_shm` [Dockerfile.QA:206]() |

---

## Test Dependencies Installation

The QA environment includes dependencies for test execution, memory analysis, and language-specific testing frameworks.

### System Dependencies

The following system packages are installed in the QA container [Dockerfile.QA:327-345]():

| Category | Packages | Purpose |
|----------|----------|---------|
| Memory Analysis | `valgrind`, `gdb` | Leak detection [qa/L0_infer/test.sh:64]() and debugging |
| Language Runtimes | `openjdk-11-jdk`, `npm`, `python3-dev` | Java, Node.js, and Python development |
| Web Server | `nginx` | HTTP server for testing [Dockerfile.QA:343]() |
| Build Tools | `swig` | SWIG for language bindings [Dockerfile.QA:345]() |

**Sources:** [Dockerfile.QA:327-345](), [qa/L0_infer/test.sh:64]()

### Python Dependencies

Key Python packages installed via pip [Dockerfile.QA:351-353]():
- `numpy<2`
- `grpcio<1.68`
- `torch==2.3.1` (installed conditionally for `python_dlpack` tests [qa/L0_infer/test.sh:146-148]())
- `tritonclient` (installed from local wheels [Dockerfile.QA:377-380]())

---

## Test Executable Compilation and Placement

Several test executables are built during the `CIBASE` stage and copied into the QA environment. These test specific server functionality at the C/C++ API level.

| Executable | Location | Purpose |
|------------|----------|---------|
| `simple` | `qa/L0_simple_lib/` | Basic C API usage [Dockerfile.QA:122]() |
| `memory_alloc` | `qa/L0_io/` | Memory allocation API [Dockerfile.QA:123]() |
| `multi_server` | `qa/L0_multi_server/` | Multiple server instance test [Dockerfile.QA:124]() |
| `memory_test` | `qa/L0_memory/` | Memory management test [Dockerfile.QA:125]() |
| `repo_agent_test` | `qa/L0_triton_repo_agent/` | Repository agent test [Dockerfile.QA:128]() |
| `query_test` | `qa/L0_query/` | Query backend test [Dockerfile.QA:132]() |
| `data_compressor_test`| `qa/L0_data_compression/` | Compression unit tests [src/test/CMakeLists.txt:39]() |
| `tensor_size_test` | `qa/L0_input_validation/` | Backend tensor size APIs [src/test/CMakeLists.txt:87]() |

**Sources:** [Dockerfile.QA:122-132](), [src/test/CMakeLists.txt:39-87]()

---

## Model Repository Preparation

Test models are prepared by copying example models and generating specific scenarios for backend testing.

### Example Model Distribution

The QA build copies documentation examples into specific test suite directories [Dockerfile.QA:86-121]():
- `docs/examples/model_repository/simple` is copied to `L0_http`, `L0_grpc`, `L0_shared_memory`, etc.
- `docs/examples/model_repository/simple_sequence` is copied to `L0_grpc`, `L0_http`, and `L0_backend_release`.
- `densenet_onnx` is downloaded and placed in `L0_grpc/models` [Dockerfile.QA:76-108]().

### Test Variant Duplication

Test suites are duplicated to create variants that test different data transfer mechanisms [Dockerfile.QA:206-276]():
- **Shared Memory**: `L0_infer` -> `L0_infer_shm` [Dockerfile.QA:206]()
- **CUDA Shared Memory**: `L0_infer` -> `L0_infer_cudashm` [Dockerfile.QA:207]()
- **Valgrind**: `L0_infer` -> `L0_infer_valgrind` [Dockerfile.QA:208]()

---

## Backend-Specific Build Configurations

Certain backends require special build configurations for testing purposes.

### Identity Backend - CPU-Only Build
For `L0_lifecycle` tests, a CPU-only version of the identity backend is built by setting `TRITON_ENABLE_GPU=OFF` during CMake [Dockerfile.QA:177-186](). The resulting `libtriton_identity.so` is placed in `qa/L0_lifecycle/` [Dockerfile.QA:201]().

### Python Backend - Shared Memory Monitor
The Python backend build includes the `triton-shm-monitor` utility [Dockerfile.QA:198](). The `triton_shm_monitor*.so` is copied to `qa/common/` [Dockerfile.QA:203]() for use across test suites to track shared memory usage.

---

## Client Library Integration

The QA container includes pre-built client libraries and tools from the `SDK_IMAGE` [Dockerfile.QA:288-303]().

### Client Artifacts Structure

```mermaid
graph LR
    subgraph "SDK Image: /workspace/install/ [Dockerfile.QA:288]"
        BinDir["bin/<br/>perf_analyzer"]
        LibDir["lib/<br/>libgrpcclient.so<br/>libhttpclient.so"]
        PythonDir["python/<br/>triton*.whl"]
    end
    
    subgraph "QA Container: /opt/tritonserver/qa/ [Dockerfile.QA:290]"
        ClientsDir["clients/<br/>perf_analyzer [Dockerfile.QA:293]"]
        PkgsDir["pkgs/<br/>tritonclient*.whl [Dockerfile.QA:298]"]
    end
    
    BinDir --> ClientsDir
    LibDir --> ClientsDir
    PythonDir --> PkgsDir
```

The Triton Python client is installed with all optional dependencies using `pip3 install tritonclient[all]` [Dockerfile.QA:377-380]().

---

## Environment Configuration

The QA environment sets up `LD_LIBRARY_PATH` to ensure proper library loading [Dockerfile.QA:382-388]():
- `/opt/tritonserver/qa/clients` is added for client libraries.
- `/opt/hpcx/ompi/lib` is added for MPI support in `perf_analyzer`.
- `/opt/hpcx/ucc/lib/` and `/opt/hpcx/ucx/lib/` are added for PyTorch backend dependencies.

All QA artifacts are owned by the `triton-server` user (UID 1000) [Dockerfile.QA:373]().

**Sources:** [Dockerfile.QA:373-388]()

---

# Page: Model Generation for Testing

# Model Generation for Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qa/L0_trt_plugin/test.sh](qa/L0_trt_plugin/test.sh)
- [qa/L0_trt_plugin/trt_plugin_test.py](qa/L0_trt_plugin/trt_plugin_test.py)
- [qa/common/gen_ensemble_model_utils.py](qa/common/gen_ensemble_model_utils.py)
- [qa/common/gen_jetson_trt_models](qa/common/gen_jetson_trt_models)
- [qa/common/gen_qa_dyna_sequence_implicit_models.py](qa/common/gen_qa_dyna_sequence_implicit_models.py)
- [qa/common/gen_qa_dyna_sequence_models.py](qa/common/gen_qa_dyna_sequence_models.py)
- [qa/common/gen_qa_identity_models.py](qa/common/gen_qa_identity_models.py)
- [qa/common/gen_qa_implicit_models.py](qa/common/gen_qa_implicit_models.py)
- [qa/common/gen_qa_model_repository](qa/common/gen_qa_model_repository)
- [qa/common/gen_qa_models.py](qa/common/gen_qa_models.py)
- [qa/common/gen_qa_ragged_models.py](qa/common/gen_qa_ragged_models.py)
- [qa/common/gen_qa_reshape_models.py](qa/common/gen_qa_reshape_models.py)
- [qa/common/gen_qa_sequence_models.py](qa/common/gen_qa_sequence_models.py)
- [qa/common/gen_qa_torchtrt_models.py](qa/common/gen_qa_torchtrt_models.py)
- [qa/common/gen_qa_trt_data_dependent_shape.py](qa/common/gen_qa_trt_data_dependent_shape.py)
- [qa/common/gen_qa_trt_format_models.py](qa/common/gen_qa_trt_format_models.py)
- [qa/common/gen_qa_trt_plugin_models.py](qa/common/gen_qa_trt_plugin_models.py)
- [qa/common/test_util.py](qa/common/test_util.py)

</details>



This page describes the `gen_qa_model_repository` script and supporting Python utilities used to generate the comprehensive suite of models required for Triton Inference Server's Quality Assurance (QA) testing. These scripts automate the creation of TensorRT PLAN, ONNX, LibTorch, and OpenVINO models across diverse scenarios including dynamic shapes, sequence batching, and ragged tensors.

## Overview

The model generation system consists of a bash orchestration script that leverages Docker and Enroot to run framework-specific Python scripts. These scripts programmatically build model files and their corresponding `config.pbtxt` files to test specific Triton features.

```mermaid
graph TD
    subgraph "Orchestration Layer"
        Main["gen_qa_model_repository (Bash)"]
        Jetson["gen_jetson_trt_models (Bash)"]
    end

    subgraph "Execution Environment"
        Docker["Docker / Enroot Containers"]
        TRT_Img["nvcr.io/nvidia/tensorrt"]
        PT_Img["nvcr.io/nvidia/pytorch"]
    end

    subgraph "Generation Logic (Python)"
        GenCommon["gen_common.py"]
        GenQA["gen_qa_models.py"]
        GenSeq["gen_qa_sequence_models.py"]
        GenId["gen_qa_identity_models.py"]
        GenReshape["gen_qa_reshape_models.py"]
    end

    subgraph "Output Repositories"
        Repo1["qa_model_repository"]
        Repo2["qa_sequence_model_repository"]
        Repo3["qa_shapetensor_model_repository"]
    end

    Main --> Docker
    Jetson --> Docker
    Docker --> TRT_Img
    Docker --> PT_Img
    TRT_Img --> GenQA
    PT_Img --> GenQA
    GenQA --> GenCommon
    GenQA --> Repo1
    GenSeq --> Repo2
    GenId --> Repo3
```

Sources: [qa/common/gen_qa_model_repository:29-47](), [qa/common/gen_jetson_trt_models:29-32](), [qa/common/gen_qa_models.py:34-43]()

## Orchestration and Infrastructure

The primary entry point is `gen_qa_model_repository`. It defines environment variables for container images and output directories, then executes generation commands within isolated environments.

### Key Environment Variables
| Variable | Description | Default / Source |
|----------|-------------|------------------|
| `TRITON_VERSION` | Target Triton version for image tags | `26.03` [qa/common/gen_qa_model_repository:69]() |
| `PYTORCH_IMAGE` | Container for LibTorch/Python models | `nvcr.io/nvidia/pytorch` [qa/common/gen_qa_model_repository:74]() |
| `TENSORRT_IMAGE` | Container for TensorRT PLAN generation | `nvcr.io/nvidia/tensorrt` [qa/common/gen_qa_model_repository:75]() |
| `DOCKER_VOLUME` | Shared volume for model persistence | `volume.gen_qa_model_repository` [qa/common/gen_qa_model_repository:87]() |

### Implementation Flow
1. **Directory Setup**: The script defines over 20 specific repository paths (e.g., `TRITON_MDLS_QA_SEQUENCE_MODEL`) [qa/common/gen_qa_model_repository:91-115]().
2. **Container Execution**: It uses `docker run` with NVIDIA runtime and volume mounts to execute Python scripts [qa/common/gen_qa_model_repository:89-90]().
3. **Jetson Support**: A specialized script `gen_jetson_trt_models` handles iGPU-specific TensorRT image tags and configurations [qa/common/qa/common/gen_jetson_trt_models:37-41]().

Sources: [qa/common/gen_qa_model_repository:68-90](), [qa/common/gen_jetson_trt_models:33-45]()

## Model Generation Logic

The Python scripts use framework APIs (TensorRT, ONNX, PyTorch) to construct "Identity-style" models that perform basic arithmetic or data movement, allowing QA tests to verify bit-exact results.

### TensorRT PLAN Generation
The function `create_plan_dynamic_rf_modelfile` in `gen_qa_models.py` demonstrates how TensorRT engines are built with optimization profiles for dynamic shapes.

```mermaid
sequenceDiagram
    participant Script as gen_qa_models.py
    participant Builder as trt.Builder
    participant Network as trt.INetworkDefinition
    participant Profile as trt.IOptimizationProfile

    Script->>Builder: create_network()
    Script->>Network: add_input("INPUT0", dtype, shape)
    Note over Network: Shape includes -1 for dynamic dims
    Script->>Network: add_elementwise(SUM/SUB)
    Script->>Profile: set_shape(min, opt, max)
    Script->>Builder: build_serialized_network(network, config)
    Builder-->>Script: engine_bytes
    Script->>File: write("model.plan")
```

Sources: [qa/common/gen_qa_models.py:57-180](), [qa/common/gen_qa_reshape_models.py:48-110]()

### Sequence and State Models
`gen_qa_sequence_models.py` generates models that require control signals (START, READY, CORRID). For TensorRT, these are implemented using `add_elementwise` operations to simulate state accumulation [qa/common/gen_qa_sequence_models.py:82-96]().

### Supporting Utilities
*   **`gen_common.py`**: Provides mapping between NumPy dtypes and framework-specific types (e.g., `np_to_trt_dtype`, `np_to_onnx_dtype`) [qa/common/gen_qa_models.py:36-43]().
*   **`test_util.py`**: Contains validation logic to ensure a specific combination of dtypes and shapes is supported by a backend before attempting generation [qa/common/test_util.py:77-114]().

Sources: [qa/common/gen_qa_sequence_models.py:46-182](), [qa/common/test_util.py:153-181]()

## Specialized Test Scenarios

The generation system covers advanced Triton features through dedicated scripts:

| Feature | Script | Implementation Detail |
|---------|--------|-----------------------|
| **Shape Tensors** | `gen_qa_sequence_models.py` | Uses `network.mark_output_for_shapes()` to test TRT shape-dependent I/O [qa/common/gen_qa_sequence_models.py:94](). |
| **Ragged Tensors** | `gen_qa_ragged_models.py` | Generates models with `BATCH_AND_SIZE_INPUT` to test Triton's scatter/gather logic for non-uniform batches [qa/common/gen_qa_ragged_models.py:39-59](). |
| **Reshape** | `gen_qa_reshape_models.py` | Tests the `reshape` field in `config.pbtxt` by creating models where the framework-level shape differs from the Triton-level shape [qa/common/gen_qa_reshape_models.py:177-183](). |
| **TRT Plugins** | `gen_qa_trt_plugin_models.py` | Uses `trt.init_libnvinfer_plugins` to build engines containing custom layers like `CustomHardmax` [qa/common/gen_qa_trt_plugin_models.py:41-56](). |

Sources: [qa/common/gen_qa_ragged_models.py:38-107](), [qa/common/gen_qa_trt_plugin_models.py:222-244](), [qa/common/gen_qa_reshape_models.py:126-194]()

## Data Flow: From Script to Model Repository

The following diagram maps the logical data flow from the generation parameters to the physical Triton model repository structure.

```mermaid
graph LR
    subgraph "Input Parameters"
        DType["DType (e.g. np.float32)"]
        Shape["Shape (e.g. [-1, 16])"]
        Batch["Max Batch Size"]
    end

    subgraph "Code Entities"
        TU["test_util.validate_for_trt_model"]
        GC["gen_common.np_to_model_dtype"]
        EMU["gen_ensemble_model_utils.create_general_modelconfig"]
    end

    subgraph "FileSystem"
        PB["config.pbtxt"]
        MDL["model.plan / model.onnx"]
    end

    DType --> TU
    TU -- "If Valid" --> GC
    GC --> PB
    Shape --> PB
    Batch --> PB
    PB --> EMU
    MDL --> PB
```

Sources: [qa/common/gen_qa_models.py:182-205](), [qa/common/gen_qa_identity_models.py:146-158](), [qa/common/test_util.py:77-85]()

---

# Page: Test Suites

# Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user_guide/decoupled_models.md](docs/user_guide/decoupled_models.md)
- [docs/user_guide/ensemble_models.md](docs/user_guide/ensemble_models.md)
- [docs/user_guide/metrics.md](docs/user_guide/metrics.md)
- [docs/user_guide/trace.md](docs/user_guide/trace.md)
- [qa/L0_backend_python/python_test.py](qa/L0_backend_python/python_test.py)
- [qa/L0_backend_python/test.sh](qa/L0_backend_python/test.sh)
- [qa/L0_backend_release/test.sh](qa/L0_backend_release/test.sh)
- [qa/L0_batcher/batcher_test.py](qa/L0_batcher/batcher_test.py)
- [qa/L0_batcher/test.sh](qa/L0_batcher/test.sh)
- [qa/L0_client_nobatch/client_test.py](qa/L0_client_nobatch/client_test.py)
- [qa/L0_client_nobatch/test.sh](qa/L0_client_nobatch/test.sh)
- [qa/L0_cmdline_trace/test.sh](qa/L0_cmdline_trace/test.sh)
- [qa/L0_cuda_shared_memory/cuda_shared_memory_test.py](qa/L0_cuda_shared_memory/cuda_shared_memory_test.py)
- [qa/L0_cuda_shared_memory/test.sh](qa/L0_cuda_shared_memory/test.sh)
- [qa/L0_decoupled/decoupled_test.py](qa/L0_decoupled/decoupled_test.py)
- [qa/L0_decoupled/models/fan_repeat/config.pbtxt](qa/L0_decoupled/models/fan_repeat/config.pbtxt)
- [qa/L0_decoupled/models/identity_int32/config.pbtxt](qa/L0_decoupled/models/identity_int32/config.pbtxt)
- [qa/L0_decoupled/models/sequence_repeat/config.pbtxt](qa/L0_decoupled/models/sequence_repeat/config.pbtxt)
- [qa/L0_decoupled/models/simple_repeat/config.pbtxt](qa/L0_decoupled/models/simple_repeat/config.pbtxt)
- [qa/L0_decoupled/test.sh](qa/L0_decoupled/test.sh)
- [qa/L0_infer/infer_test.py](qa/L0_infer/infer_test.py)
- [qa/L0_infer/test.sh](qa/L0_infer/test.sh)
- [qa/L0_lifecycle/lifecycle_test.py](qa/L0_lifecycle/lifecycle_test.py)
- [qa/L0_lifecycle/test.sh](qa/L0_lifecycle/test.sh)
- [qa/L0_long_running_stress/crashing_client.py](qa/L0_long_running_stress/crashing_client.py)
- [qa/L0_long_running_stress/scenarios.py](qa/L0_long_running_stress/scenarios.py)
- [qa/L0_long_running_stress/stress.py](qa/L0_long_running_stress/stress.py)
- [qa/L0_long_running_stress/stress_mail.py](qa/L0_long_running_stress/stress_mail.py)
- [qa/L0_long_running_stress/test.sh](qa/L0_long_running_stress/test.sh)
- [qa/L0_memory/client.py](qa/L0_memory/client.py)
- [qa/L0_memory/test.sh](qa/L0_memory/test.sh)
- [qa/L0_metrics/cpu_metrics_test.py](qa/L0_metrics/cpu_metrics_test.py)
- [qa/L0_metrics/ensemble_decoupled/async_execute_decouple/1/model.py](qa/L0_metrics/ensemble_decoupled/async_execute_decouple/1/model.py)
- [qa/L0_metrics/ensemble_decoupled/async_execute_decouple/config.pbtxt](qa/L0_metrics/ensemble_decoupled/async_execute_decouple/config.pbtxt)
- [qa/L0_metrics/ensemble_decoupled/ensemble/config.pbtxt](qa/L0_metrics/ensemble_decoupled/ensemble/config.pbtxt)
- [qa/L0_metrics/ensemble_delay/config.pbtxt](qa/L0_metrics/ensemble_delay/config.pbtxt)
- [qa/L0_metrics/histogram_metrics_test.py](qa/L0_metrics/histogram_metrics_test.py)
- [qa/L0_metrics/identity_delay/config.pbtxt](qa/L0_metrics/identity_delay/config.pbtxt)
- [qa/L0_metrics/metrics_config_test.py](qa/L0_metrics/metrics_config_test.py)
- [qa/L0_metrics/metrics_queue_size_test.py](qa/L0_metrics/metrics_queue_size_test.py)
- [qa/L0_metrics/pinned_memory_metrics_test.py](qa/L0_metrics/pinned_memory_metrics_test.py)
- [qa/L0_metrics/test.sh](qa/L0_metrics/test.sh)
- [qa/L0_model_config/test.sh](qa/L0_model_config/test.sh)
- [qa/L0_sequence_batcher/sequence_batcher_test.py](qa/L0_sequence_batcher/sequence_batcher_test.py)
- [qa/L0_sequence_batcher/test.sh](qa/L0_sequence_batcher/test.sh)
- [qa/L0_server_status/server_status_test.py](qa/L0_server_status/server_status_test.py)
- [qa/L0_server_status/test.sh](qa/L0_server_status/test.sh)
- [qa/L0_shared_memory/shared_memory_test.py](qa/L0_shared_memory/shared_memory_test.py)
- [qa/L0_shared_memory/test.sh](qa/L0_shared_memory/test.sh)
- [qa/L0_simple_ensemble/backpressure_test_models/decoupled_producer/1/model.py](qa/L0_simple_ensemble/backpressure_test_models/decoupled_producer/1/model.py)
- [qa/L0_simple_ensemble/backpressure_test_models/decoupled_producer/config.pbtxt](qa/L0_simple_ensemble/backpressure_test_models/decoupled_producer/config.pbtxt)
- [qa/L0_simple_ensemble/backpressure_test_models/ensemble_disabled_max_inflight_requests/config.pbtxt](qa/L0_simple_ensemble/backpressure_test_models/ensemble_disabled_max_inflight_requests/config.pbtxt)
- [qa/L0_simple_ensemble/ensemble_backpressure_test.py](qa/L0_simple_ensemble/ensemble_backpressure_test.py)
- [qa/L0_simple_ensemble/test.sh](qa/L0_simple_ensemble/test.sh)
- [qa/L0_string_io/string_client_test.py](qa/L0_string_io/string_client_test.py)
- [qa/L0_string_io/test.sh](qa/L0_string_io/test.sh)
- [qa/L0_trace/models/input_all_required/1/model.py](qa/L0_trace/models/input_all_required/1/model.py)
- [qa/L0_trace/models/input_all_required/config.pbtxt](qa/L0_trace/models/input_all_required/config.pbtxt)
- [qa/L0_trace/opentelemetry_unittest.py](qa/L0_trace/opentelemetry_unittest.py)
- [qa/L0_trace/test.sh](qa/L0_trace/test.sh)
- [qa/L0_trace/trace-config.yaml](qa/L0_trace/trace-config.yaml)
- [qa/L0_trace/trace_context.py](qa/L0_trace/trace_context.py)
- [qa/L0_trace/trace_endpoint_test.py](qa/L0_trace/trace_endpoint_test.py)
- [qa/L0_trace/trace_stress_grpc_client.py](qa/L0_trace/trace_stress_grpc_client.py)
- [qa/L0_trt_shape_tensors/test.sh](qa/L0_trt_shape_tensors/test.sh)
- [qa/L0_trt_shape_tensors/trt_shape_tensor_test.py](qa/L0_trt_shape_tensors/trt_shape_tensor_test.py)
- [qa/common/infer_util.py](qa/common/infer_util.py)
- [qa/common/perf_analyzer_input_data_json/non_aligned_output.json](qa/common/perf_analyzer_input_data_json/non_aligned_output.json)
- [qa/common/perf_analyzer_input_data_json/output.json](qa/common/perf_analyzer_input_data_json/output.json)
- [qa/common/perf_analyzer_input_data_json/seq_output.json](qa/common/perf_analyzer_input_data_json/seq_output.json)
- [qa/common/perf_analyzer_input_data_json/seq_wrong_output.json](qa/common/perf_analyzer_input_data_json/seq_wrong_output.json)
- [qa/common/perf_analyzer_input_data_json/wrong_output.json](qa/common/perf_analyzer_input_data_json/wrong_output.json)
- [qa/common/sequence_util.py](qa/common/sequence_util.py)
- [qa/common/shm_util.py](qa/common/shm_util.py)
- [qa/common/trace_summary.py](qa/common/trace_summary.py)
- [qa/common/util.sh](qa/common/util.sh)
- [qa/python_models/ensemble_gpu/config.pbtxt](qa/python_models/ensemble_gpu/config.pbtxt)
- [qa/python_models/string/config.pbtxt](qa/python_models/string/config.pbtxt)
- [qa/python_models/string/model.py](qa/python_models/string/model.py)
- [qa/python_models/string_fixed/config.pbtxt](qa/python_models/string_fixed/config.pbtxt)
- [qa/python_models/string_fixed/model.py](qa/python_models/string_fixed/model.py)
- [qa/python_models/string_identity/model.py](qa/python_models/string_identity/model.py)
- [src/command_line_parser.cc](src/command_line_parser.cc)
- [src/command_line_parser.h](src/command_line_parser.h)
- [src/main.cc](src/main.cc)
- [src/shared_memory_manager.cc](src/shared_memory_manager.cc)
- [src/shared_memory_manager.h](src/shared_memory_manager.h)
- [src/tracer.cc](src/tracer.cc)
- [src/tracer.h](src/tracer.h)

</details>



This document describes Triton Inference Server's comprehensive test framework, focusing on the L0 (Level 0) test suites that validate core server functionality. Test suites verify server behavior across different backends, protocols, configurations, and features through automated testing.

For information about the QA environment setup and test model generation, see [QA Environment](#8.1) and [Model Generation for Testing](#8.2). For performance benchmarking, see [Performance Testing](#8.4).

## Test Organization

### Test Level Hierarchy

Triton's test suites are organized by level:

| Level | Purpose | Execution Time | Scope |
|-------|---------|----------------|-------|
| **L0** | Core functionality validation | Minutes | Individual features, basic scenarios |
| **L1** | Extended functionality | Hours | Complex scenarios, edge cases |
| **L2** | Integration and stress | Hours-Days | Multi-component, long-running tests |

L0 tests form the foundation of the test pyramid and run in continuous integration for every code change. Each L0 test directory follows the naming pattern `qa/L0_<feature>/`.

Sources: [qa/L0_lifecycle/test.sh:1-50](), [qa/L0_infer/test.sh:1-50](), [qa/L0_backend_python/test.sh:1-50]()

### Test Suite Architecture

```mermaid
graph TB
    subgraph "Test Infrastructure"
        Util["util.sh<br/>Server Management"]
        InferUtil["infer_util.py<br/>Inference Helpers"]
        SeqUtil["sequence_util.py<br/>Sequence Testing"]
        ShmUtil["shm_util.py<br/>Shared Memory"]
        TestUtil["test_util.py<br/>Common Utilities"]
    end
    
    subgraph "Core Test Suites"
        Lifecycle["L0_lifecycle<br/>Model Load/Unload<br/>Repository Polling"]
        Infer["L0_infer<br/>Basic Inference<br/>Multiple Backends"]
        Batcher["L0_batcher<br/>Dynamic Batching<br/>Queue Management"]
        SeqBatcher["L0_sequence_batcher<br/>Stateful Models<br/>Sequence Control"]
    end
    
    subgraph "Backend Tests"
        Python["L0_backend_python<br/>Python Backend<br/>BLS, Decoupled"]
        Tutorial["L0_backend_tutorial<br/>Custom Backend"]
        BLS["L0_backend_bls<br/>Business Logic"]
    end
    
    subgraph "Protocol & Transfer Tests"
        HTTP["L0_http<br/>REST API"]
        GRPC["L0_grpc<br/>gRPC Protocol"]
        SharedMem["L0_shared_memory<br/>Zero-copy Transfer"]
    end
    
    subgraph "Storage Tests"
        S3["L0_storage_S3"]
        Azure["L0_storage_azure"]
        GCS["L0_storage_GCS"]
    end
    
    Util --> Lifecycle
    Util --> Infer
    Util --> Batcher
    Util --> Python
    
    InferUtil --> Infer
    InferUtil --> Batcher
    InferUtil --> Python
    
    SeqUtil --> SeqBatcher
    ShmUtil --> SharedMem
    TestUtil --> Lifecycle
    TestUtil --> Infer
```

Sources: [qa/common/util.sh:1-50](), [qa/common/infer_util.py:1-50](), [qa/common/sequence_util.py:1-50]()

## Common Test Infrastructure

### Server Management Utilities

The `util.sh` script provides functions for managing the Triton server lifecycle during testing. It uses `curl` to poll health endpoints and `kill` signals for process control.

**Key Functions:**

| Function | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `run_server()` | Start server and wait for ready | Calls `wait_for_server_ready` [qa/common/util.sh:180-216]() |
| `run_server_nowait()` | Start server without waiting | Returns `SERVER_PID` immediately [qa/common/util.sh:220-244]() |
| `wait_for_server_ready()` | Poll `/v2/health/ready` | Retries until HTTP 200 [qa/common/util.sh:62-90]() |
| `wait_for_server_live()` | Poll `/v2/health/live` | Retries until HTTP 200 [qa/common/util.sh:94-122]() |
| `wait_for_model_stable()` | Poll repository index | Checks for `READY` or `UNAVAILABLE` [qa/common/util.sh:128-148]() |
| `gdb_helper()` | Debug hung/crashed server | Dumps backtrace via `thread apply all bt` [qa/common/util.sh:150-175]() |

**Server Startup Pattern:**
```bash
SERVER_ARGS="--model-repository=${MODELDIR} --backend-directory=${BACKEND_DIR}"
run_server
if [ "$SERVER_PID" == "0" ]; then
    echo "Failed to start server"
    exit 1
fi
```

Sources: [qa/common/util.sh:180-216](), [qa/common/util.sh:62-90](), [qa/common/util.sh:150-175]()

### Inference Test Utilities

The `infer_util.py` module provides reusable inference testing functions that abstract protocol-specific details.

**Core Function - `infer_exact()`:**
- Supports `httpclient.InferenceServerClient` and `grpcclient.InferenceServerClient` [qa/common/infer_util.py:132-145]().
- Performs data type mapping via `_range_repr_dtype` to avoid overflow during "addsub" verification [qa/common/infer_util.py:64-73]().
- Handles shared memory registration using `tritonclient.utils.shared_memory` or `cuda_shared_memory` [qa/common/infer_util.py:123-126]().
- Supports streaming inference with `completion_callback` and a `queue.Queue` for async results [qa/common/infer_util.py:83-92]().

Sources: [qa/common/infer_util.py:95-308](), [qa/common/infer_util.py:310-458]()

### Sequence Testing Utilities

The `sequence_util.py` module provides infrastructure for testing stateful models that require sequence control signals (START, END, CORRID).

**Key Components:**
- `SequenceBatcherTestUtil` - Base test class with sequence-specific helpers [qa/common/sequence_util.py:82]().
- `check_sequence()` - Verifies sequence inference by sending a series of requests and validating the accumulated state [qa/common/sequence_util.py:114-249]().

Sources: [qa/common/sequence_util.py:82-105](), [qa/common/sequence_util.py:114-249]()

## Core Test Suites

### L0_lifecycle - Model Lifecycle Tests

Tests model loading, unloading, and repository management across different control modes. It validates the `--exit-on-error` and `--strict-readiness` flags [qa/L0_lifecycle/test.sh:78-102]().

#### Key Test Cases

**Parse Error Handling:**
- `test_parse_error_noexit` - Verifies the server is running but reports not live/ready when started with an invalid repository [qa/L0_lifecycle/lifecycle_test.py:139-166]().
- `test_parse_error_modelfail` - Checks behavior when a model fails to load with strict readiness [qa/L0_lifecycle/lifecycle_test.py:168-185]().

**Port Collision:**
- Verifies that the server correctly logs errors when gRPC [qa/L0_lifecycle/test.sh:176-205]() or HTTP [qa/L0_lifecycle/test.sh:207-236]() ports are already in use.

Sources: [qa/L0_lifecycle/test.sh:78-236](), [qa/L0_lifecycle/lifecycle_test.py:139-185]()

### L0_infer - Basic Inference Tests

Validates inference functionality across multiple backends. The `test.sh` script dynamically generates model repositories for backends like `onnx`, `libtorch`, `plan`, and `python` [qa/L0_infer/test.sh:152-190]().

**Backend Coverage:**
- `BACKENDS` variable defaults to "onnx libtorch plan python python_dlpack openvino" [qa/L0_infer/test.sh:131]().
- Tests both batched and non-batched models [qa/L0_infer/test.sh:139-142]().
- Supports `TEST_VALGRIND=1` for leak checking [qa/L0_infer/test.sh:58-71]().

Sources: [qa/L0_infer/test.sh:130-150](), [qa/L0_infer/infer_test.py:64-95]()

### L0_batcher - Dynamic Batching Tests

Tests the dynamic batcher's ability to combine multiple requests. It uses `TRITONSERVER_DELAY_SCHEDULER` to simulate backend processing time, allowing the queue to accumulate requests [qa/L0_batcher/test.sh:84]().

**Batching Scenarios:**
- `test_static_batch_preferred` - Requests match `preferred_batch_size` [qa/L0_batcher/test.sh:115]().
- `test_multi_batch_use_biggest_preferred` - Verifies scheduler picks the largest possible preferred size [qa/L0_batcher/test.sh:129]().
- `test_multi_batch_different_shape_allow_ragged` - Tests ragged batching support [qa/L0_batcher/test.sh:136]().

Sources: [qa/L0_batcher/test.sh:116-145](), [qa/L0_batcher/batcher_test.py:142-280]()

### L0_sequence_batcher - Sequence Batching Tests

Tests stateful model inference. It configures multiple model repositories (`models0` to `models4`) with different instance counts and batch sizes to test various scheduling scenarios [qa/L0_sequence_batcher/test.sh:176-182]().

**Implicit State:**
- Tests models that maintain state internally without explicit state tensors [qa/L0_sequence_batcher/test.sh:160-162]().
- `INITIAL_STATE_FILE` and `INITIAL_STATE_ZERO` verify state initialization [qa/L0_sequence_batcher/test.sh:164-170]().

Sources: [qa/L0_sequence_batcher/test.sh:131-154](), [qa/L0_sequence_batcher/sequence_batcher_test.py:169-227]()

### L0_backend_python - Python Backend Tests

Tests the Python backend including Business Logic Scripting (BLS) and decoupled responses.

**Setup:**
- `setup_python_enviroment.sh` configures the Python environment [qa/L0_backend_python/test.sh:87]().
- Tests support for `default_model_filename` [qa/L0_backend_python/test.sh:126-131]().
- Validates various data types including `TYPE_BF16`, `TYPE_BOOL`, and `TYPE_STRING` [qa/L0_backend_python/test.sh:98-125]().

Sources: [qa/L0_backend_python/test.sh:67-158](), [qa/L0_backend_python/python_test.py:1-100]()

## Implementation Detail: Command Line Parsing

Triton uses a custom command-line parser to handle server configuration.

```mermaid
classDiagram
    class CommandLineParser {
        +getopt_long(argc, argv, optstring, longopts, longind) int
        +ParseOption(arg) T
        +StringTo(arg) T
    }
    class Main {
        +main(argc, argv)
    }
    Main --> CommandLineParser : Uses
```

Sources: [src/command_line_parser.cc:52-88](), [src/command_line_parser.cc:158-193]()

## Server Result Verification

The test harness uses `check_test_results` to verify the count of executed tests against a `test_results.txt` file generated by the Python `unittest` framework.

```mermaid
sequenceDiagram
    participant Harness as util.sh
    participant Python as unittest
    participant Server as tritonserver
    
    Harness->>Server: run_server()
    Harness->>Python: Execute test.py
    Python->>Server: HTTP/gRPC Inference
    Server-->>Python: Response
    Python->>Python: Assertions
    Python->>Harness: Write test_results.txt
    Harness->>Harness: check_test_results()
    Harness->>Server: kill $SERVER_PID
```

Sources: [qa/common/util.sh:343-361](), [qa/L0_lifecycle/test.sh:51-64]()

## Shared Memory and I/O Tests

Shared memory tests (L0_shared_memory, L0_cuda_shared_memory) verify zero-copy data transfer.

**Key Components:**
- `SharedMemoryManager` in the server handles the mapping of client-provided handles [src/shared_memory_manager.cc:1-100]().
- `shm_util.py` provides client-side wrappers for `sysv_ipc` and `cuda` shared memory [qa/common/shm_util.py:1-100]().

Sources: [src/shared_memory_manager.cc:1-100](), [qa/common/shm_util.py:1-100](), [qa/L0_shared_memory/test.sh:1-50]()

---

# Page: Performance Testing

# Performance Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/customization_guide/compose.md](docs/customization_guide/compose.md)
- [docs/user_guide/performance_tuning.md](docs/user_guide/performance_tuning.md)
- [python/openai/tests/vllm_mistral_models/mistral-nemo-instruct-2407/1/model.json](python/openai/tests/vllm_mistral_models/mistral-nemo-instruct-2407/1/model.json)
- [python/openai/tests/vllm_models/llama-3.1-8b-instruct/1/model.json](python/openai/tests/vllm_models/llama-3.1-8b-instruct/1/model.json)
- [qa/L0_client_memory_growth/client_memory_mail.py](qa/L0_client_memory_growth/client_memory_mail.py)
- [qa/L0_client_memory_growth/models/custom_identity_int32/config.pbtxt](qa/L0_client_memory_growth/models/custom_identity_int32/config.pbtxt)
- [qa/L0_client_memory_growth/test.sh](qa/L0_client_memory_growth/test.sh)
- [qa/L0_client_timeout/models/custom_identity_int32/config.pbtxt](qa/L0_client_timeout/models/custom_identity_int32/config.pbtxt)
- [qa/L0_client_valgrind/models/custom_identity_int32/config.pbtxt](qa/L0_client_valgrind/models/custom_identity_int32/config.pbtxt)
- [qa/L0_client_valgrind/test.sh](qa/L0_client_valgrind/test.sh)
- [qa/L0_memory_growth/server_memory_mail.py](qa/L0_memory_growth/server_memory_mail.py)
- [qa/L0_memory_growth/test.sh](qa/L0_memory_growth/test.sh)
- [qa/L0_orca/orca_http_test.py](qa/L0_orca/orca_http_test.py)
- [qa/L0_orca/test.sh](qa/L0_orca/test.sh)
- [qa/L0_passive_instance/test.sh](qa/L0_passive_instance/test.sh)
- [qa/L0_perf_deeprecommender/run_test.sh](qa/L0_perf_deeprecommender/run_test.sh)
- [qa/L0_perf_deeprecommender/test.sh](qa/L0_perf_deeprecommender/test.sh)
- [qa/L0_perf_nomodel/run_test.sh](qa/L0_perf_nomodel/run_test.sh)
- [qa/L0_perf_nomodel/test.sh](qa/L0_perf_nomodel/test.sh)
- [qa/L0_perf_resnet/run_test.sh](qa/L0_perf_resnet/run_test.sh)
- [qa/L0_perf_resnet/test.sh](qa/L0_perf_resnet/test.sh)
- [qa/L0_perf_tensorrt_llm/test.sh](qa/L0_perf_tensorrt_llm/test.sh)
- [qa/L0_perf_vllm/test.sh](qa/L0_perf_vllm/test.sh)
- [qa/L0_pinned_memory/test.sh](qa/L0_pinned_memory/test.sh)
- [qa/L0_trt_dynamic_shape/test.sh](qa/L0_trt_dynamic_shape/test.sh)
- [qa/L0_trt_dynamic_shape/trt_dynamic_shape_test.py](qa/L0_trt_dynamic_shape/trt_dynamic_shape_test.py)
- [qa/common/check_massif_log.py](qa/common/check_massif_log.py)
- [qa/common/check_valgrind_log.py](qa/common/check_valgrind_log.py)
- [qa/common/nightly_email_helper.py](qa/common/nightly_email_helper.py)
- [qa/common/reporter.py](qa/common/reporter.py)
- [qa/common/trtllm_util.sh](qa/common/trtllm_util.sh)

</details>



Performance testing in Triton Inference Server is a multi-faceted infrastructure designed to measure throughput, latency, and resource efficiency across a wide array of backends and hardware configurations. It utilizes standardized client tools, memory profilers, and automated reporting to ensure performance stability and identify regressions.

## Performance Testing Infrastructure

The infrastructure relies on the interaction between the Triton Server, the `perf_analyzer` client tool, and a set of orchestration scripts that manage model repositories and server lifecycles.

### Component Interaction and Data Flow

The following diagram illustrates how performance tests are orchestrated from shell scripts through to final reporting.

**Performance Test Orchestration Flow**
```mermaid
graph TD
    subgraph "Orchestration Layer (Shell/Python)"
        TS["test.sh (Entry Point)"]
        RT["run_test.sh (Runner)"]
        REP["reporter.py (Aggregator)"]
    end

    subgraph "Execution Layer"
        PA["perf_analyzer (Client)"]
        TIS["tritonserver (Process)"]
        VAL["valgrind --tool=massif"]
    end

    subgraph "Data Artifacts"
        CSV["Metrics (.csv)"]
        TJSON["Metadata (.tjson)"]
        MASS["Massif Log (.massif)"]
    end

    TS -->|Configures| RT
    RT -->|Starts| TIS
    RT -->|Executes| PA
    RT -->|Wraps| VAL
    PA -->|Benchmarks| TIS
    PA -->|Writes| CSV
    RT -->|Generates| TJSON
    VAL -->|Profiles| TIS
    VAL -->|Writes| MASS
    CSV & TJSON --> REP
    MASS -->|Check| CM["check_massif_log.py"]
```
Sources: [qa/L0_perf_resnet/test.sh:110-124](), [qa/L0_perf_nomodel/run_test.sh:43-53](), [qa/L0_memory_growth/test.sh:58-62]()

## Core Benchmark Suites

### ResNet and Identity Model Benchmarks
Triton uses two primary model types for baseline performance:
1.  **ResNet-50**: Used for real-world heavy computation benchmarking across TensorRT (`plan`), PyTorch (`libtorch`), and ONNX backends [qa/L0_perf_resnet/test.sh:45-47]().
2.  **Identity (No-Model)**: Used to measure pure server overhead. These models simply copy input to output, highlighting the latency of the gRPC/HTTP stack and the scheduler [qa/L0_perf_nomodel/run_test.sh:99-101]().

**Entity Mapping: Benchmark Configurations**
| Code Entity | Purpose | Key File |
|:---|:---|:---|
| `resnet50_fp32_plan` | TensorRT baseline | [qa/L0_perf_resnet/test.sh:45]() |
| `identity_fp32` | Minimal overhead test | [qa/L0_perf_nomodel/run_test.sh:72]() |
| `perf_analyzer` | Primary load generator | [qa/L0_perf_nomodel/run_test.sh:52]() |
| `reporter.py` | Consolidates CSV/TJSON | [qa/common/reporter.py:1]() |

Sources: [qa/L0_perf_resnet/test.sh:45-51](), [qa/L0_perf_nomodel/run_test.sh:72-76](), [qa/common/reporter.py:125-138]()

## Specialized Testing Scenarios

### TensorRT Dynamic Shape Tests
The `qa/L0_trt_dynamic_shape` suite validates how Triton handles TensorRT models with multiple optimization profiles. It tests:
*   **Boundary Enforcement**: Ensuring requests with shapes outside the min/max range of a profile are rejected with the expected error message [qa/L0_trt_dynamic_shape/test.sh:79-84]().
*   **Profile Selection**: Validating that Triton selects the "best fit" optimization profile for a given input shape by checking verbose server logs [qa/L0_trt_dynamic_shape/test.sh:186-193]().

### Memory Growth Monitoring
To detect memory leaks and unbounded growth, Triton uses **Valgrind Massif**.
*   **Implementation**: The server is wrapped in `valgrind --tool=massif --time-unit=B` [qa/L0_memory_growth/test.sh:58-59]().
*   **Thresholds**: Tests define a `MAX_ALLOWED_ALLOC` (e.g., 100MB). If the peak memory usage exceeds the average by more than this threshold over thousands of repetitions, the test fails [qa/L0_memory_growth/test.sh:101-102]().
*   **Verification**: The `check_massif_log.py` script parses the massif output to calculate the growth slope [qa/L0_memory_growth/test.sh:60]().

Sources: [qa/L0_trt_dynamic_shape/test.sh:72-84](), [qa/L0_memory_growth/test.sh:57-62](), [qa/L0_memory_growth/test.sh:147-152]()

## Reporting and Automation

### The Nightly Email System
Triton employs an automated reporting system to notify engineers of performance regressions.
*   **Data Collection**: `reporter.py` aggregates environment variables (like `CUDA_VERSION`, `TRT_VERSION`) and `perf_analyzer` CSV outputs into a final JSON report [qa/common/reporter.py:41-56]().
*   **Email Orchestration**: Scripts like `server_memory_mail.py` and `client_memory_mail.py` use `nightly_email_helper.py` to format results into HTML tables comparing current runs against historical baselines [qa/L0_client_memory_growth/test.sh:182-183]().

**Reporting Pipeline Data Flow**
```mermaid
graph LR
    subgraph "Collection"
        ENV["OS Environment Variables"]
        PA_CSV["perf_analyzer CSV"]
        TIS_METRICS["/metrics Endpoint"]
    end

    subgraph "Processing"
        REP["reporter.py"]
        MAIL_GEN["*_memory_mail.py"]
    end

    subgraph "Output"
        JSON["Performance JSON"]
        EMAIL["Nightly Email Report"]
    end

    ENV --> REP
    PA_CSV --> REP
    TIS_METRICS --> MAIL_GEN
    REP --> JSON
    JSON --> MAIL_GEN
    MAIL_GEN --> EMAIL
```
Sources: [qa/common/reporter.py:107-114](), [qa/L0_perf_deeprecommender/run_test.sh:105-109](), [qa/L0_client_memory_growth/test.sh:182-183]()

### Key Performance Tuning Parameters
The following parameters are frequently manipulated in `config.pbtxt` during performance testing to find optimal configurations:
*   `instance_group`: Controls concurrency by increasing the number of model instances [qa/L0_perf_resnet/run_test.sh:54]().
*   `dynamic_batching`: Enables the server to group individual requests into larger batches [qa/L0_memory_growth/test.sh:160]().
*   `max_batch_size`: Sets the upper limit for batching [qa/L0_memory_growth/test.sh:158]().

Sources: [qa/L0_perf_resnet/run_test.sh:29](), [qa/L0_memory_growth/test.sh:158-161]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile.sdk](Dockerfile.sdk)
- [README.md](README.md)
- [TRITON_VERSION](TRITON_VERSION)
- [build.py](build.py)
- [deploy/aws/values.yaml](deploy/aws/values.yaml)
- [deploy/gcp/values.yaml](deploy/gcp/values.yaml)
- [deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml](deploy/gke-marketplace-app/benchmark/perf-analyzer-script/triton_client.yaml)
- [deploy/gke-marketplace-app/server-deployer/build_and_push.sh](deploy/gke-marketplace-app/server-deployer/build_and_push.sh)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/Chart.yaml)
- [deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml](deploy/gke-marketplace-app/server-deployer/chart/triton/values.yaml)
- [deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml](deploy/gke-marketplace-app/server-deployer/data-test/schema.yaml)
- [deploy/gke-marketplace-app/server-deployer/schema.yaml](deploy/gke-marketplace-app/server-deployer/schema.yaml)
- [docs/README.md](docs/README.md)
- [docs/getting_started/quickstart.md](docs/getting_started/quickstart.md)
- [docs/protocol/README.md](docs/protocol/README.md)
- [docs/protocol/extension_binary_data.md](docs/protocol/extension_binary_data.md)
- [docs/protocol/extension_classification.md](docs/protocol/extension_classification.md)
- [docs/protocol/extension_generate.md](docs/protocol/extension_generate.md)
- [docs/protocol/extension_model_configuration.md](docs/protocol/extension_model_configuration.md)
- [docs/protocol/extension_schedule_policy.md](docs/protocol/extension_schedule_policy.md)
- [docs/protocol/extension_sequence.md](docs/protocol/extension_sequence.md)
- [docs/protocol/extension_shared_memory.md](docs/protocol/extension_shared_memory.md)
- [docs/protocol/extension_statistics.md](docs/protocol/extension_statistics.md)
- [docs/user_guide/architecture.md](docs/user_guide/architecture.md)
- [docs/user_guide/debugging_guide.md](docs/user_guide/debugging_guide.md)
- [docs/user_guide/faq.md](docs/user_guide/faq.md)
- [docs/user_guide/jetson.md](docs/user_guide/jetson.md)
- [docs/user_guide/model_analyzer.md](docs/user_guide/model_analyzer.md)
- [docs/user_guide/model_configuration.md](docs/user_guide/model_configuration.md)
- [docs/user_guide/model_repository.md](docs/user_guide/model_repository.md)
- [docs/user_guide/optimization.md](docs/user_guide/optimization.md)
- [docs/user_guide/perf_analyzer.md](docs/user_guide/perf_analyzer.md)
- [python/openai/README.md](python/openai/README.md)
- [python/openai/openai_frontend/engine/triton_engine.py](python/openai/openai_frontend/engine/triton_engine.py)
- [python/openai/openai_frontend/engine/utils/chat.py](python/openai/openai_frontend/engine/utils/chat.py)
- [python/openai/openai_frontend/engine/utils/triton.py](python/openai/openai_frontend/engine/utils/triton.py)
- [python/openai/openai_frontend/frontend/fastapi/routers/chat.py](python/openai/openai_frontend/frontend/fastapi/routers/chat.py)
- [python/openai/openai_frontend/frontend/fastapi/routers/completions.py](python/openai/openai_frontend/frontend/fastapi/routers/completions.py)
- [python/openai/openai_frontend/frontend/fastapi/routers/embeddings.py](python/openai/openai_frontend/frontend/fastapi/routers/embeddings.py)
- [python/openai/openai_frontend/frontend/fastapi/routers/observability.py](python/openai/openai_frontend/frontend/fastapi/routers/observability.py)
- [python/openai/openai_frontend/schemas/openai.py](python/openai/openai_frontend/schemas/openai.py)
- [python/openai/openai_frontend/utils/utils.py](python/openai/openai_frontend/utils/utils.py)
- [python/openai/tests/conftest.py](python/openai/tests/conftest.py)
- [python/openai/tests/test_chat_completions.py](python/openai/tests/test_chat_completions.py)
- [python/openai/tests/test_completions.py](python/openai/tests/test_completions.py)
- [python/openai/tests/test_lora.py](python/openai/tests/test_lora.py)
- [python/openai/tests/test_models/mock_llm/config.pbtxt](python/openai/tests/test_models/mock_llm/config.pbtxt)
- [python/openai/tests/test_openai_client.py](python/openai/tests/test_openai_client.py)
- [qa/L0_backend_python/python_test.py](qa/L0_backend_python/python_test.py)
- [qa/L0_backend_python/test.sh](qa/L0_backend_python/test.sh)
- [qa/L0_backend_release/test.sh](qa/L0_backend_release/test.sh)
- [qa/L0_batcher/batcher_test.py](qa/L0_batcher/batcher_test.py)
- [qa/L0_batcher/test.sh](qa/L0_batcher/test.sh)
- [qa/L0_client_nobatch/client_test.py](qa/L0_client_nobatch/client_test.py)
- [qa/L0_client_nobatch/test.sh](qa/L0_client_nobatch/test.sh)
- [qa/L0_cuda_shared_memory/cuda_shared_memory_test.py](qa/L0_cuda_shared_memory/cuda_shared_memory_test.py)
- [qa/L0_cuda_shared_memory/test.sh](qa/L0_cuda_shared_memory/test.sh)
- [qa/L0_grpc/python_grpc_aio_test.py](qa/L0_grpc/python_grpc_aio_test.py)
- [qa/L0_grpc/test.sh](qa/L0_grpc/test.sh)
- [qa/L0_http/generate_endpoint_test.py](qa/L0_http/generate_endpoint_test.py)
- [qa/L0_http/http_input_size_limit_test.py](qa/L0_http/http_input_size_limit_test.py)
- [qa/L0_http/http_test.py](qa/L0_http/http_test.py)
- [qa/L0_http/test.sh](qa/L0_http/test.sh)
- [qa/L0_infer/infer_test.py](qa/L0_infer/infer_test.py)
- [qa/L0_infer/test.sh](qa/L0_infer/test.sh)
- [qa/L0_lifecycle/lifecycle_test.py](qa/L0_lifecycle/lifecycle_test.py)
- [qa/L0_lifecycle/test.sh](qa/L0_lifecycle/test.sh)
- [qa/L0_model_config/test.sh](qa/L0_model_config/test.sh)
- [qa/L0_openai/test.sh](qa/L0_openai/test.sh)
- [qa/L0_response_statistics/response_statistics_test.py](qa/L0_response_statistics/response_statistics_test.py)
- [qa/L0_response_statistics/test.sh](qa/L0_response_statistics/test.sh)
- [qa/L0_secure_grpc/test.sh](qa/L0_secure_grpc/test.sh)
- [qa/L0_sequence_batcher/sequence_batcher_test.py](qa/L0_sequence_batcher/sequence_batcher_test.py)
- [qa/L0_sequence_batcher/test.sh](qa/L0_sequence_batcher/test.sh)
- [qa/L0_server_status/server_status_test.py](qa/L0_server_status/server_status_test.py)
- [qa/L0_server_status/test.sh](qa/L0_server_status/test.sh)
- [qa/L0_shared_memory/shared_memory_test.py](qa/L0_shared_memory/shared_memory_test.py)
- [qa/L0_shared_memory/test.sh](qa/L0_shared_memory/test.sh)
- [qa/L0_string_io/string_client_test.py](qa/L0_string_io/string_client_test.py)
- [qa/L0_string_io/test.sh](qa/L0_string_io/test.sh)
- [qa/L0_trt_plugin/test.sh](qa/L0_trt_plugin/test.sh)
- [qa/L0_trt_plugin/trt_plugin_test.py](qa/L0_trt_plugin/trt_plugin_test.py)
- [qa/L0_trt_shape_tensors/test.sh](qa/L0_trt_shape_tensors/test.sh)
- [qa/L0_trt_shape_tensors/trt_shape_tensor_test.py](qa/L0_trt_shape_tensors/trt_shape_tensor_test.py)
- [qa/common/gen_jetson_trt_models](qa/common/gen_jetson_trt_models)
- [qa/common/gen_qa_dyna_sequence_implicit_models.py](qa/common/gen_qa_dyna_sequence_implicit_models.py)
- [qa/common/gen_qa_dyna_sequence_models.py](qa/common/gen_qa_dyna_sequence_models.py)
- [qa/common/gen_qa_identity_models.py](qa/common/gen_qa_identity_models.py)
- [qa/common/gen_qa_implicit_models.py](qa/common/gen_qa_implicit_models.py)
- [qa/common/gen_qa_model_repository](qa/common/gen_qa_model_repository)
- [qa/common/gen_qa_models.py](qa/common/gen_qa_models.py)
- [qa/common/gen_qa_ragged_models.py](qa/common/gen_qa_ragged_models.py)
- [qa/common/gen_qa_reshape_models.py](qa/common/gen_qa_reshape_models.py)
- [qa/common/gen_qa_sequence_models.py](qa/common/gen_qa_sequence_models.py)
- [qa/common/gen_qa_torchtrt_models.py](qa/common/gen_qa_torchtrt_models.py)
- [qa/common/gen_qa_trt_data_dependent_shape.py](qa/common/gen_qa_trt_data_dependent_shape.py)
- [qa/common/gen_qa_trt_format_models.py](qa/common/gen_qa_trt_format_models.py)
- [qa/common/gen_qa_trt_plugin_models.py](qa/common/gen_qa_trt_plugin_models.py)
- [qa/common/infer_util.py](qa/common/infer_util.py)
- [qa/common/sequence_util.py](qa/common/sequence_util.py)
- [qa/common/shm_util.py](qa/common/shm_util.py)
- [qa/common/test_util.py](qa/common/test_util.py)
- [qa/common/util.sh](qa/common/util.sh)
- [qa/python_models/string/config.pbtxt](qa/python_models/string/config.pbtxt)
- [qa/python_models/string/model.py](qa/python_models/string/model.py)
- [qa/python_models/string_fixed/config.pbtxt](qa/python_models/string_fixed/config.pbtxt)
- [qa/python_models/string_fixed/model.py](qa/python_models/string_fixed/model.py)
- [qa/python_models/string_identity/model.py](qa/python_models/string_identity/model.py)
- [src/command_line_parser.cc](src/command_line_parser.cc)
- [src/command_line_parser.h](src/command_line_parser.h)
- [src/common.cc](src/common.cc)
- [src/common.h](src/common.h)
- [src/grpc/grpc_server.cc](src/grpc/grpc_server.cc)
- [src/grpc/grpc_server.h](src/grpc/grpc_server.h)
- [src/http_server.cc](src/http_server.cc)
- [src/http_server.h](src/http_server.h)
- [src/main.cc](src/main.cc)
- [src/shared_memory_manager.cc](src/shared_memory_manager.cc)
- [src/shared_memory_manager.h](src/shared_memory_manager.h)

</details>



This page provides definitions for codebase-specific terminology, architectural patterns, and domain concepts used throughout the Triton Inference Server repository.

## Core Architectural Terms

### Backend
A shared library that encapsulates the execution logic for a specific model framework (e.g., TensorRT, PyTorch, ONNX) or custom logic. Backends are loaded dynamically by the Triton core.
*   **Implementation**: Backends must implement the Triton Backend API.
*   **Code Pointers**:
    *   `src/core/tritonbackend.h`: Defines the C API that backends must implement.
    *   `src/core/model_config.proto`: Defines the configuration schema for backends.
    *   [build.py:84-84]() defines "ensemble" as a core backend.

### Model Repository
A file-system based storage structure where models and their configurations are organized for Triton to discover and load.
*   **Structure**: Typically organized as `<model-repository-root>/<model-name>/<version>/<model-definition-file>`.
*   **Code Pointers**:
    *   [qa/common/gen_qa_model_repository:91-117]() demonstrates the directory structure used in testing.
    *   [src/main.cc]() handles the `--model-repository` flag.

### Inference Request / Response
The fundamental units of data exchange in Triton. A request contains input tensors and parameters; a response contains output tensors and metadata.
*   **Implementation**: Represented by the `TRITONSERVER_InferenceRequest` and `TRITONSERVER_InferenceResponse` objects.
*   **Code Pointers**:
    *   [src/http_server.cc:153-187]() shows setting parameters on a `TRITONSERVER_InferenceRequest`.
    *   [src/grpc/grpc_server.cc]() manages the lifecycle of these objects for gRPC.

## System Components and Jargon

### Dynamic Batcher
A scheduler feature that combines multiple individual inference requests into a single larger batch to improve throughput, especially on GPUs.
*   **Logic**: It waits for a configured `max_queue_delay_microseconds` or until a `preferred_batch_size` is reached.
*   **Code Pointers**:
    *   [qa/L0_batcher/test.sh]() contains integration tests for this logic.
    *   [qa/L0_batcher/batcher_test.py]() validates batching behavior.

### Sequence Batcher
A specialized scheduler for stateful models where multiple requests are correlated (e.g., speech-to-text or LLM text generation). It ensures that requests with the same Correlation ID are routed to the same model instance to maintain state.
*   **Code Pointers**:
    *   [qa/L0_sequence_batcher/test.sh:130-150]() lists test cases for sequence start/end flags and correlation IDs.
    *   [qa/common/sequence_util.py]() provides utilities for testing sequences.

### Shared Memory (System & CUDA)
A mechanism to minimize data copying between the client and the server by placing input/output tensors in shared memory regions.
*   **System Shm**: Uses POSIX shared memory (CPU).
*   **CUDA Shm**: Uses CUDA Inter-Process Communication (IPC) handles (GPU).
*   **Code Pointers**:
    *   [src/shared_memory_manager.cc]() implements the management logic.
    *   [qa/L0_shared_memory/shared_memory_test.py]() and [qa/L0_cuda_shared_memory/cuda_shared_memory_test.py]() provide validation.

## Build and QA Terms

### Multi-stage Build
Triton uses a multi-stage Docker build process to produce optimized images for different environments (Server, SDK, QA).
*   **Code Pointers**:
    *   [Dockerfile.sdk:53-138]() shows the `sdk_build` stage and the final SDK image creation.
    *   [build.py:47-55]() orchestrates these stages.

### L0 Tests
The primary functional test suite in Triton. "L0" refers to the base level of integration tests that verify core server functionality, backends, and protocols.
*   **Structure**: Located in the `qa/` directory, usually prefixed with `L0_`.
*   **Code Pointers**:
    *   [qa/L0_lifecycle/test.sh]() (Lifecycle tests)
    *   [qa/L0_infer/test.sh]() (Inference tests)
    *   [qa/L0_backend_python/test.sh]() (Python backend tests)

## Mapping: Natural Language to Code Entities

The following diagrams bridge high-level system concepts to the specific classes and files that implement them.

### Request Handling Flow
This diagram maps the path of a request from the network layer to the internal Triton C API entities.

```mermaid
graph TD
    subgraph "Network Space"
        A["HTTP Request"] -->|evhtp_request_t| B["HTTP Server"]
        C["gRPC Request"] -->|InferRequest| D["gRPC Server"]
    end

    subgraph "Code Entity Space"
        B -->|EVBufferAddErrorJson| E["src/http_server.cc"]
        D -->|InferHandlerState| F["src/grpc/grpc_server.cc"]
        
        E -->|TRITONSERVER_InferenceRequestNew| G["TRITONSERVER_InferenceRequest"]
        F -->|TRITONSERVER_InferenceRequestNew| G
        
        G -->|TRITONSERVER_ServerInferAsync| H["Core Engine"]
    end
    
    subgraph "Source Files"
        E_File["src/http_server.cc"]
        F_File["src/grpc/grpc_server.cc"]
    end
```
**Sources**: [src/http_server.cc:93-117](), [src/http_server.cc:153-187](), [src/grpc/grpc_server.cc]().

### Model Lifecycle Management
This diagram maps the "Model Control Mode" concept to the internal functions that execute state transitions.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Mode["Model Control Mode: EXPLICIT"]
        Load["Load Model"]
        Unload["Unload Model"]
    end

    subgraph "Code Entities (src/main.cc & C API)"
        Parser["CommandLineParser"] -->|--model-control-mode| ServerInit["TRITONSERVER_ServerNew"]
        Load -->|TRITONSERVER_ServerLoadModel| LoadFunc["Server::LoadModel"]
        Unload -->|TRITONSERVER_ServerUnloadModel| UnloadFunc["Server::UnloadModel"]
    end
    
    subgraph "Validation Space (QA)"
        L0_Life["qa/L0_lifecycle/lifecycle_test.py"] -->|test_parse_error_noexit| Parser
    end
```
**Sources**: [src/main.cc](), [qa/L0_lifecycle/lifecycle_test.py:139-167](), [qa/L0_lifecycle/test.sh:77-88]().

## Summary Table of Key Terms

| Term | Definition | Primary Code Location |
| :--- | :--- | :--- |
| **Ensemble** | A pipeline of one or more models where the output of one model is the input to another. | [build.py:84-84]() |
| **BLS** | Business Logic Scripting; allows Python models to call other models. | [qa/L0_backend_python/test.sh]() |
| **evhtp** | The underlying library used for the high-performance HTTP server. | [src/http_server.cc:61-70]() |
| **Strict Readiness** | A mode where the server reports "ready" only if all models are loaded successfully. | [qa/L0_lifecycle/test.sh:78-79]() |
| **KServe Protocol** | The community-standard inference protocol that Triton's HTTP/gRPC APIs implement. | [README.md:69-72]() |
| **Perf Analyzer** | A tool used to characterize the performance of models running on Triton. | [Dockerfile.sdk:118-118]() |

**Sources**: [build.py](), [src/http_server.cc](), [qa/L0_lifecycle/test.sh](), [README.md](), [Dockerfile.sdk]().