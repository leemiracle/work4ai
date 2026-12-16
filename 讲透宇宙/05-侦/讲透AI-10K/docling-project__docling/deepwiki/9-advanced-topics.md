<!-- source: DeepWiki mcp.deepwiki.com · repo docling-project/docling · page 9 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/.agents/skills/docling/SKILL.md](docling/.agents/skills/docling/SKILL.md)
- [docling/.agents/skills/docling/references/python-sdk.md](docling/.agents/skills/docling/references/python-sdk.md)
- [docling/cli/models.py](docling/cli/models.py)
- [docling/cli/tools.py](docling/cli/tools.py)
- [docling/pipeline/native_pdf_pipeline.py](docling/pipeline/native_pdf_pipeline.py)
- [docling/utils/model_downloader.py](docling/utils/model_downloader.py)
- [docs/getting_started/installation.md](docs/getting_started/installation.md)
- [docs/getting_started/quickstart.md](docs/getting_started/quickstart.md)
- [docs/usage/advanced_options.md](docs/usage/advanced_options.md)
- [tests/test_cli_tools.py](tests/test_cli_tools.py)

</details>



This section covers advanced usage patterns for production deployments and performance optimization. Topics include the multi-threaded pipeline architecture, error handling strategies, GPU acceleration configuration, remote service client SDK usage, cloud and serverless deployment options, and the modular docling-slim package split.

For basic conversion workflows, see [Quick Start](#1.2). For pipeline configuration basics, see [Configuration and Pipeline Options](#2.3). For deployment considerations, see [Production Considerations](#11.2).

---

## Threading and Concurrency

Docling’s `StandardPdfPipeline` implements a multi-threaded pipeline architecture to maximize throughput by processing document pages concurrently across pipeline stages such as OCR, layout detection, and table structure analysis. This concurrency is achieved using isolated worker threads encapsulated in `ThreadedPipelineStage` instances, each owning its own thread and internal queue to communicate data flow with backpressure support. The isolation helps avoid mutable shared state issues via the `RunContext` object that carries per-run metadata and lifecycle information.

Bounded `ThreadedQueue` instances buffer data between stages to balance workload and prevent overload. The pipeline dynamically manages batch sizes and timeouts to maximize resource usage without blocking. This approach improves responsiveness, especially for large PDFs with complex multi-page layouts.

The `ThreadedDoclingParseDocumentBackend` is a concrete backend leveraging this threaded pipeline for efficient PDF processing.

### Diagram: StandardPdfPipeline Stage Pipeline and Threaded Components

```mermaid
graph TB
    subgraph "StandardPdfPipeline Initialization"
        Init["StandardPdfPipeline.__init__()"]
        InitModels["_initialize_models()"]
        CreateStages["_create_pipeline_stages()"]
    end

    subgraph "Per-Document Execution"
        Execute["execute()"]
        RunCtx["RunContext<br>run_id, timeout_tracker"]
        FeedLoop["_feed_pages_into_pipeline()"]
        DrainLoop["_drain_results_from_pipeline()"]
    end

    subgraph "Pipeline Stages (ThreadedPipelineStage)"
        S1["PreprocessStage"]
        Q1["ThreadedQueue"]
        S2["OcrStage"]
        Q2["ThreadedQueue"]
        S3["LayoutStage"]
        Q3["ThreadedQueue"]
        S4["TableStage"]
        Q4["ThreadedQueue"]
        S5["AssembleStage"]
        Q5["OutputQueue"]
    end

    Init --> InitModels
    InitModels --> CreateStages
    Execute --> RunCtx
    RunCtx --> FeedLoop
    RunCtx --> DrainLoop

    FeedLoop --> S1
    S1 --> Q1
    Q1 --> S2
    S2 --> Q2
    Q2 --> S3
    S3 --> Q3
    Q3 --> S4
    S4 --> Q4
    Q4 --> S5
    S5 --> Q5
    Q5 --> DrainLoop
```

Sources: [tests/test_threaded_pipeline.py:10-207](), [docling/pipeline/standard_pdf_pipeline.py:149-210](), [docling/pipeline/standard_pdf_pipeline.py:488-600]()

For an in-depth explanation and usage examples, see [Threading and Concurrency](#9.1).

---

## Error Handling and Partial Success

Docling implements robust error handling which supports granularity in success, partial success, failure, and skipped statuses aggregated in the `ConversionStatus` enumeration. This enables workflows that gracefully tolerate faults or degraded results during document processing.

When failures or issues arise during pipeline stages, errors are captured as `ErrorItem` entities, which are linked to specific pipeline components and failure categories (`FailureCategory`). These error objects are stored within the `ConversionResult`, allowing downstream code or users to inspect problems without aborting entire batch jobs. This approach supports partial success scenarios where parts of the document conversion succeed while others fail, preserving as much useful output as possible.

The conversion pipeline includes mechanisms to catch exceptions internally when `raises_on_error` is disabled, reporting failures while forwarding partial results. Confidence metrics and error provenance also assist in diagnosing complex pipeline behaviors.

### Diagram: Conversion Status and ErrorItem Associations

```mermaid
graph LR
    subgraph "Code Entities"
        DC["DocumentConverter"]
        CR["ConversionResult"]
        CS["ConversionStatus"]
        EI["ErrorItem"]
        DCT["DoclingComponentType"]
    end

    DC -- "returns" --> CR
    CR -- "has" --> CS
    CR -- "contains" --> EI
    EI -- "categorized by" --> DCT

    subgraph "Status Values [ConversionStatus]"
        SUCCESS["SUCCESS"]
        PARTIAL["PARTIAL_SUCCESS"]
        FAILURE["FAILURE"]
        SKIPPED["SKIPPED"]
    end

    CS -.-> SUCCESS
    CS -.-> PARTIAL
    CS -.-> FAILURE
    CS -.-> SKIPPED
```

Sources: [docling/datamodel/base_models.py:42-48](), [docling/pipeline/base_pipeline.py:83-93]()

For detailed concepts and API semantics, see [Error Handling and Partial Success](#9.2).

---

## GPU and Hardware Acceleration

To accelerate machine learning based tasks such as OCR and layout analysis, Docling supports configuration of hardware acceleration devices. The settings model exposes `AcceleratorDevice` (e.g., CUDA, MPS, XPU, CPU) and `AcceleratorOptions` to specify user preferences or automatic device selection.

The utility function `decide_device()` probes the system’s hardware availability and selects the optimal device at runtime, allowing fallback to CPU if needed. This automatic device resolution simplifies deployment across diverse environments.

Users can tune batch sizes for document, page, and element processing via settings (`BatchConcurrencySettings`) to strike the best balance between throughput and latency on accelerated hardware. With proper setup, GPU-based OCR engines such as RapidOCR utilize ONNX Runtime with CUDA or Torchscript models for faster inference.

### Diagram: GPU Device Selection and Acceleration Flow

```mermaid
graph TB
    subgraph "Hardware Acceleration Configuration"
        AO["AcceleratorOptions"]
        AD["AcceleratorDevice"]
        DU["decide_device()"]
    end

    subgraph "Hardware Backends"
        CUDA["CUDA (NVIDIA GPU)"]
        MPS["MPS (Apple GPU)"]
        XPU["XPU (Intel GPU)"]
        CPU["CPU (Fallback)"]
    end

    AO -- "selects" --> AD
    AD -- "input to" --> DU
    DU -- "probes" --> CUDA
    DU -- "probes" --> MPS
    DU -- "probes" --> XPU
    DU -- "fallback" --> CPU
```

Sources: [docling/datamodel/settings.py:32-40]()

For full details on configuration and GPU usage, see [GPU and Hardware Acceleration](#9.3).

---

## Cloud and Serverless Deployment

Docling is designed to be deployable in multiple environments including local machines, containerized cloud platforms, and serverless infrastructures.

Key deployment approaches include:

- **Docker Containerization**: Ready-to-use Docker images containerizing Docling with dependencies installed for fast cloud deployment.
- **Apify Actor Wrapper**: Enables Docling to run as an Apify serverless actor, supporting scalable document batch conversion in cloud runtime.
- **docling-serve API Server**: A standalone HTTP server exposing document conversion APIs for integration into microservice architectures.
- **Remote GPU Backends**: Support for remote vision and OCR model inference using externally hosted GPU-powered inference services (e.g., vLLM, Ollama).
- **KServe v2 Integration**: Supports Kubernetes standard inference serving APIs for scalable model hosting.

These deployment patterns enable flexible and scalable production use in cloud environments.

Sources: [docling/service_client/client.py:1-229](), [docs/examples/gpu_vlm_pipeline.py:71-79]()

For deployment stepwise details, see [Cloud and Serverless Deployment](#9.4) and [KServe v2 Inference Integration](#9.6).

---

## Service Client SDK

The `docling-client` SDK facilitates integration with remote `docling-serve` instances, enabling conversion requests and job management over HTTP or WebSocket protocols.

Key features include:

- **Async and Sync APIs**: `AsyncDoclingServiceClient` and `DoclingServiceClient` support asynchronous and synchronous workflows for managing conversion jobs.
- **Conversion Job Objects**: Abstractions like `ConversionJob` and `AsyncConversionJob` provide interfaces to submit documents, watch job progression, and retrieve results.
- **Request and Response Models**: Rich request/response datamodels enable specifying input sources (local files, cloud storage, HTTP URLs) and output targets.
- **Callback and Progress Support**: Custom callbacks to track long-running jobs allow detailed progress reporting.
- **Error and Timeout Handling**: Built-in exceptions handle conversion errors, request timeouts, and usage limits gracefully.

### Diagram: Service Client SDK Interaction Model

```mermaid
graph LR
    subgraph "User Interaction"
        User["UserCode"]
        CLI["doclingCLI"]
        PythonAPI["PythonSDK"]
    end

    subgraph "Client SDK"
        SyncClient["DoclingServiceClient"]
        AsyncClient["AsyncDoclingServiceClient"]
        Jobs["ConversionJob / AsyncConversionJob"]
        Watchers["PollingWatcher / WebSocketWatcher"]
    end

    subgraph "API Communication"
        Requests["ConvertDocumentsRequest / BatchConvertSourcesRequest"]
        Responses["ConvertDocumentResponse / TaskStatusResponse"]
        Errors["ErrorItem / FailureCategory"]
    end

    User --> CLI
    User --> PythonAPI
    PythonAPI --> SyncClient
    PythonAPI --> AsyncClient
    SyncClient --> Jobs
    AsyncClient --> Jobs
    Jobs --> Watchers
    Watchers --> Requests
    Requests --> Responses
    Responses --> Errors
```

Sources: [docling/service_client/client.py:1-229](), [docling/service_client/_async_client.py:1-202]()

For full API details and examples, see [Service Client SDK](#9.5).

---

## KServe v2 Inference Integration

Docling integrates with KServe v2 inference services to offload compute-intensive tasks like object detection, image classification, and OCR model inference to remote Kubernetes pods. This supports scaling and high-availability in cloud environments.

The integration uses `KserveV2Options` to configure endpoints and transport protocols (gRPC or HTTP), abstracting away communication details. This enables Docling’s pipelines to seamlessly utilize powerful cloud-hosted model serving without modifying local code.

Common use cases include remote layout detection or picture classification calls to KServe v2-compatible engines.

Sources: [docling/datamodel/pipeline_options.py:1-100]()

For configuration specifics, see [KServe v2 Inference Integration](#9.6).

---

## docling-slim Package

To enable minimal deployments and fine-grained dependency management, Docling provides the `docling-slim` package split. The `docling` meta-package depends on `docling-slim[standard]`, which installs a core minimal base package plus optional extras for formats, OCR engines, and CLI support.

This modular packaging strategy allows users to install only required features, reducing footprint and dependency bloat. Optional extras enable painless installation of specific OCR backends (e.g., EasyOCR or RapidOCR), document format backends (e.g., email support), or CLI utilities.

### Diagram: docling Packages and Optional Extras

```mermaid
graph TD
    A["docling (Meta-package)"] --> B["docling-slim[standard]"]
    B --> C["docling-slim (Minimal Base)"]
    B --> D["docling-slim[convert-core]"]
    B --> E["docling-slim[format-pdf]"]
    B --> F["docling-slim[feat-ocr-rapidocr]"]
    B --> G["docling-slim[cli]"]

    C -- "Core dependencies" --> C1["pydantic"]
    C -- "Core dependencies" --> C2["docling-core"]
    C -- "Core dependencies" --> C3["pluggy"]

    subgraph "Optional Extras"
        I["docling-slim[format-email]"]
        J["docling-slim[format-docx]"]
        K["docling-slim[feat-ocr-easyocr]"]
    end
```

Sources: [tests/test_backend_optional_dependencies.py:47-140](), [docling/backend/email_backend.py:24-38]()

For installation and migration guidance, see [docling-slim Package](#9.7).

---

This page presented high-level concepts and architectures across advanced features of Docling. Detailed explanations, APIs, and usage instructions for each topic are covered under their dedicated child pages:

- [Threading and Concurrency](#9.1)
- [Error Handling and Partial Success](#9.2)
- [GPU and Hardware Acceleration](#9.3)
- [Cloud and Serverless Deployment](#9.4)
- [Service Client SDK](#9.5)
- [KServe v2 Inference Integration](#9.6)
- [docling-slim Package](#9.7)

---

