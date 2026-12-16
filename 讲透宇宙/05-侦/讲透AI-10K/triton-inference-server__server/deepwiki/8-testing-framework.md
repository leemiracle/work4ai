<!-- source: DeepWiki mcp.deepwiki.com · repo triton-inference-server/server · page 8 Testing Framework · fetched 2026-11-19 -->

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

