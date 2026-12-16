<!-- source: DeepWiki mcp.deepwiki.com · repo triton-inference-server/server · page 4 Model Management · fetched 2026-11-19 -->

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

