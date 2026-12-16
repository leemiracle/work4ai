<!-- source: DeepWiki mcp.deepwiki.com · repo triton-inference-server/server · page 1 Overview · fetched 2026-11-19 -->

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

