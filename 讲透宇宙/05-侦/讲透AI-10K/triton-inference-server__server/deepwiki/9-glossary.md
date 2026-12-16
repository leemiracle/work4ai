<!-- source: DeepWiki mcp.deepwiki.com · repo triton-inference-server/server · page 9 Glossary · fetched 2026-11-19 -->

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