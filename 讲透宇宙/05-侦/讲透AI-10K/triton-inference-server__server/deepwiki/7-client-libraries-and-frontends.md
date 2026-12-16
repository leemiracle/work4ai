<!-- source: DeepWiki mcp.deepwiki.com · repo triton-inference-server/server · page 7 Client Libraries and Frontends · fetched 2026-11-19 -->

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

