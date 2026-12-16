<!-- source: DeepWiki mcp.deepwiki.com · repo triton-inference-server/server · page 6 Backends · fetched 2026-11-19 -->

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

