<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorflow · page 4 Eager Execution and Language Bindings · fetched 2026-11-17 -->

# Eager Execution and Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow/c/eager/BUILD](tensorflow/c/eager/BUILD)
- [tensorflow/c/eager/c_api.cc](tensorflow/c/eager/c_api.cc)
- [tensorflow/c/eager/c_api_experimental.cc](tensorflow/c/eager/c_api_experimental.cc)
- [tensorflow/c/eager/c_api_experimental.h](tensorflow/c/eager/c_api_experimental.h)
- [tensorflow/c/eager/c_api_experimental_test.cc](tensorflow/c/eager/c_api_experimental_test.cc)
- [tensorflow/c/eager/c_api_test.cc](tensorflow/c/eager/c_api_test.cc)
- [tensorflow/c/eager/c_api_test_util.cc](tensorflow/c/eager/c_api_test_util.cc)
- [tensorflow/c/eager/c_api_test_util.h](tensorflow/c/eager/c_api_test_util.h)
- [tensorflow/c/eager/immediate_execution_context.h](tensorflow/c/eager/immediate_execution_context.h)
- [tensorflow/c/eager/immediate_execution_distributed_manager.h](tensorflow/c/eager/immediate_execution_distributed_manager.h)
- [tensorflow/core/api_def/base_api/api_def_Bitcast.pbtxt](tensorflow/core/api_def/base_api/api_def_Bitcast.pbtxt)
- [tensorflow/core/common_runtime/eager/BUILD](tensorflow/core/common_runtime/eager/BUILD)
- [tensorflow/core/common_runtime/eager/context.cc](tensorflow/core/common_runtime/eager/context.cc)
- [tensorflow/core/common_runtime/eager/context.h](tensorflow/core/common_runtime/eager/context.h)
- [tensorflow/core/common_runtime/eager/context_distributed_manager.cc](tensorflow/core/common_runtime/eager/context_distributed_manager.cc)
- [tensorflow/core/common_runtime/eager/context_distributed_manager.h](tensorflow/core/common_runtime/eager/context_distributed_manager.h)
- [tensorflow/core/common_runtime/eager/context_test.cc](tensorflow/core/common_runtime/eager/context_test.cc)
- [tensorflow/core/common_runtime/eager/execute.cc](tensorflow/core/common_runtime/eager/execute.cc)
- [tensorflow/core/common_runtime/eager/execute_node_test.cc](tensorflow/core/common_runtime/eager/execute_node_test.cc)
- [tensorflow/core/common_runtime/eager/kernel_and_device.cc](tensorflow/core/common_runtime/eager/kernel_and_device.cc)
- [tensorflow/core/common_runtime/eager/kernel_and_device.h](tensorflow/core/common_runtime/eager/kernel_and_device.h)
- [tensorflow/core/common_runtime/process_function_library_runtime.cc](tensorflow/core/common_runtime/process_function_library_runtime.cc)
- [tensorflow/core/common_runtime/process_function_library_runtime.h](tensorflow/core/common_runtime/process_function_library_runtime.h)
- [tensorflow/core/common_runtime/process_function_library_runtime_test.cc](tensorflow/core/common_runtime/process_function_library_runtime_test.cc)
- [tensorflow/core/common_runtime/stats_publisher_interface.cc](tensorflow/core/common_runtime/stats_publisher_interface.cc)
- [tensorflow/core/common_runtime/stats_publisher_interface.h](tensorflow/core/common_runtime/stats_publisher_interface.h)
- [tensorflow/core/distributed_runtime/eager/BUILD](tensorflow/core/distributed_runtime/eager/BUILD)
- [tensorflow/core/distributed_runtime/eager/cluster_function_library_runtime.cc](tensorflow/core/distributed_runtime/eager/cluster_function_library_runtime.cc)
- [tensorflow/core/distributed_runtime/eager/cluster_function_library_runtime.h](tensorflow/core/distributed_runtime/eager/cluster_function_library_runtime.h)
- [tensorflow/core/distributed_runtime/eager/destroy_tensor_handle_node.h](tensorflow/core/distributed_runtime/eager/destroy_tensor_handle_node.h)
- [tensorflow/core/distributed_runtime/eager/eager_client.h](tensorflow/core/distributed_runtime/eager/eager_client.h)
- [tensorflow/core/distributed_runtime/eager/eager_service_impl.cc](tensorflow/core/distributed_runtime/eager/eager_service_impl.cc)
- [tensorflow/core/distributed_runtime/eager/eager_service_impl.h](tensorflow/core/distributed_runtime/eager/eager_service_impl.h)
- [tensorflow/core/distributed_runtime/eager/eager_service_impl_test.cc](tensorflow/core/distributed_runtime/eager/eager_service_impl_test.cc)
- [tensorflow/core/distributed_runtime/eager/remote_copy_node.cc](tensorflow/core/distributed_runtime/eager/remote_copy_node.cc)
- [tensorflow/core/distributed_runtime/eager/remote_copy_node.h](tensorflow/core/distributed_runtime/eager/remote_copy_node.h)
- [tensorflow/core/distributed_runtime/eager/remote_execute_node.cc](tensorflow/core/distributed_runtime/eager/remote_execute_node.cc)
- [tensorflow/core/distributed_runtime/eager/remote_execute_node.h](tensorflow/core/distributed_runtime/eager/remote_execute_node.h)
- [tensorflow/core/distributed_runtime/eager/remote_mgr.cc](tensorflow/core/distributed_runtime/eager/remote_mgr.cc)
- [tensorflow/core/distributed_runtime/eager/remote_mgr.h](tensorflow/core/distributed_runtime/eager/remote_mgr.h)
- [tensorflow/core/distributed_runtime/eager/remote_mgr_test.cc](tensorflow/core/distributed_runtime/eager/remote_mgr_test.cc)
- [tensorflow/core/distributed_runtime/eager/remote_tensor_handle_data.cc](tensorflow/core/distributed_runtime/eager/remote_tensor_handle_data.cc)
- [tensorflow/core/distributed_runtime/eager/remote_tensor_handle_data.h](tensorflow/core/distributed_runtime/eager/remote_tensor_handle_data.h)
- [tensorflow/core/framework/function.cc](tensorflow/core/framework/function.cc)
- [tensorflow/core/framework/function.h](tensorflow/core/framework/function.h)
- [tensorflow/core/framework/function_test.cc](tensorflow/core/framework/function_test.cc)
- [tensorflow/go/op/wrappers.go](tensorflow/go/op/wrappers.go)
- [tensorflow/python/debug/lib/check_numerics_callback_test.py](tensorflow/python/debug/lib/check_numerics_callback_test.py)
- [tensorflow/python/eager/context.py](tensorflow/python/eager/context.py)
- [tensorflow/python/eager/context_test.py](tensorflow/python/eager/context_test.py)
- [tensorflow/python/eager/run_eager_op_as_function_test.py](tensorflow/python/eager/run_eager_op_as_function_test.py)
- [tensorflow/python/framework/config.py](tensorflow/python/framework/config.py)
- [tensorflow/python/framework/config_test.py](tensorflow/python/framework/config_test.py)
- [tensorflow/python/framework/node_file_writer_test.py](tensorflow/python/framework/node_file_writer_test.py)
- [tensorflow/python/tfe_wrapper.cc](tensorflow/python/tfe_wrapper.cc)
- [tensorflow/tools/api/golden/v1/tensorflow.config.experimental.pbtxt](tensorflow/tools/api/golden/v1/tensorflow.config.experimental.pbtxt)
- [tensorflow/tools/api/golden/v2/tensorflow.config.experimental.pbtxt](tensorflow/tools/api/golden/v2/tensorflow.config.experimental.pbtxt)

</details>



## Purpose and Scope

This page documents TensorFlow's eager execution model and cross-language binding infrastructure that enables Python and Go programs to execute TensorFlow operations immediately without building a static computational graph. The eager execution runtime allows imperative programming while the language bindings provide seamless integration between native data types (Python scalars, NumPy arrays, Go slices) and TensorFlow's C++ tensor implementation.

As a parent page, this document provides a high-level overview of eager execution, language bindings, and cross-language data conversion. For detailed deep-dives, refer to the child pages:
- Python eager execution, `EagerTensor` lifecycle, and tracing: For details, see [Python Eager Execution](#4.1).
- Go language bindings, tensor creation, and op wrappers: For details, see [Go API](#4.2).
- Conversion pipelines, C API handles (`TF_Tensor`, `TFE_TensorHandle`), and memory management: For details, see [Cross-Language Data Conversion](#4.3).

For information about graph construction and compilation backends, see [MLIR Compiler Infrastructure](#5) and [XLA Compiler and Runtime](#6). For details on versioning and API compatibility, see [Versioning and Compatibility](#3).

---

## Python Eager Execution

### Overview

Python eager execution enables operations to be executed immediately as they are called, returning concrete values rather than symbolic graph nodes. The system centers around `EagerTensor` objects that wrap C++ `TFE_TensorHandle` instances and provide a Python-friendly interface.

```mermaid
graph TD
    subgraph "Python Layer [tensorflow/python/eager/]"
        PyUser["User Code"]
        QuickExecute["quick_execute()<br/>execute.py"]
        EagerTensor["EagerTensor<br/>pywrap_tensor.cc"]
        TFE_Wrapper["tfe_wrapper.cc"]
    end
    
    subgraph "C API Layer [tensorflow/c/eager/]"
        TFE_Py_Execute["TFE_Py_Execute<br/>c_api.cc"]
        TFE_TensorHandle["TFE_TensorHandle<br/>c_api.h"]
    end
    
    subgraph "C++ Core [tensorflow/core/common_runtime/eager/]"
        EagerContext["EagerContext<br/>context.cc"]
        TensorHandle["TensorHandle<br/>tensor_handle.h"]
        Execute["Execute()<br/>execute.cc"]
    end
    
    PyUser --> QuickExecute
    QuickExecute --> TFE_Wrapper
    TFE_Wrapper --> TFE_Py_Execute
    PyUser --> EagerTensor
    EagerTensor --> TFE_TensorHandle
    TFE_Py_Execute --> Execute
    Execute --> EagerContext
    TFE_TensorHandle --> TensorHandle
```

**Diagram: Python Eager Execution Architecture**

Sources: [tensorflow/python/eager/context.py:38-39](), [tensorflow/python/tfe_wrapper.cc:101-119](), [tensorflow/core/common_runtime/eager/execute.cc:150-157]()

### EagerTensor and Context

The `EagerTensor` C extension type maintains pointers to the underlying `TFE_TensorHandle`. The `EagerContext` (exposed in Python via `context.py`) manages the lifecycle of the execution environment, including device placement policies (e.g., `DEVICE_PLACEMENT_SILENT`) and asynchronous execution modes. The C++ `EagerContext` class [tensorflow/core/common_runtime/eager/context.h:92-111]() is the core component managing the eager execution environment.

| Class/Entity | File | Role |
|-------|------|---------|
| `EagerContext` | [tensorflow/core/common_runtime/eager/context.h:92-111]() | C++ core eager execution context |
| `Context` | [tensorflow/python/eager/context.py:534-600]() | Python wrapper for `EagerContext` |
| `TFE_Context` | [tensorflow/c/eager/c_api.h:40-60]() | C API opaque handle for the eager context |
| `EagerOperation` | [tensorflow/core/common_runtime/eager/eager_operation.h:1-50]() | C++ representation of an eager op to be executed |

For details on Python-specific execution mechanics, see [Python Eager Execution](#4.1).

Sources: [tensorflow/python/eager/context.py:534-600](), [tensorflow/c/eager/c_api.h:40-60](), [tensorflow/core/common_runtime/eager/context.h:92-111]()

---

## Go Language Bindings

### Overview

The Go bindings provide a native Go interface to TensorFlow. Unlike the Python bindings which heavily utilize the Eager C API for interactive execution, the Go API traditionally focuses on `Graph` and `Session` management for model inference. The `tensorflow/go/op/wrappers.go` file contains machine-generated wrappers for TensorFlow operations [tensorflow/go/op/wrappers.go:15-20]().

```mermaid
graph TD
    subgraph "Go Package [github.com/tensorflow/tensorflow/tensorflow/go]"
        GoApp["Go Application"]
        TensorGo["Tensor<br/>tensor.go"]
        OpGo["Abort / Abs / Add<br/>op/wrappers.go"]
    end
    
    subgraph "CGO Bridge"
        CgoTensor["C.TF_NewTensor"]
        CgoSession["C.TF_SessionRun"]
    end
    
    subgraph "C API [tensorflow/c/]"
        TF_Tensor["TF_Tensor"]
        TF_Session["TF_Session"]
    end
    
    GoApp --> OpGo
    GoApp --> TensorGo
    TensorGo --> CgoTensor
    CgoTensor --> TF_Tensor
    OpGo --> CgoSession
    CgoSession --> TF_Session
```

**Diagram: Go Binding Architecture**

Sources: [tensorflow/go/op/wrappers.go:23-40]()

### Tensor Creation and Operation Wrappers

The `NewTensor` function in Go uses reflection to map Go types (slices, scalars) to TensorFlow data types. The `tensorflow/go/op` package contains generated operation wrappers (such as `Abs` [tensorflow/go/op/wrappers.go:91-103]() and `Add` [tensorflow/go/op/wrappers.go:186-198]()) to construct computation graphs with static type checking. These wrappers interact with the underlying C API to add operations to a `Scope` [tensorflow/go/op/wrappers.go:83-84]().

For details on Go-specific tensor creation, reflection, and op wrappers, see [Go API](#4.2).

Sources: [tensorflow/go/op/wrappers.go:86-103](), [tensorflow/go/op/wrappers.go:186-198]()

---

## Cross-Language Data Conversion

### The C API Boundary

Both Python and Go bindings converge on the TensorFlow C API layer. This layer provides opaque handles like `TF_Tensor` and `TFE_TensorHandle` to represent data without exposing C++ internal classes across language boundaries. The `tensorflow/c/eager/c_api.cc` file implements the C API for eager execution.

### Type System Mapping

| Go/Python Type | TensorFlow DataType | C Type |
|---------|---------------------|--------|
| `float32` / `np.float32` | `TF_FLOAT` | `C.TF_FLOAT` |
| `int32` / `np.int32` | `TF_INT32` | `C.TF_INT32` |
| `string` / `bytes` | `TF_STRING` | `C.TF_STRING` |

### Memory Management and Error Handling

Memory management across language boundaries coordinates between Python reference counting, Go's garbage collector, and C++ reference-counted objects. Errors are captured via `TF_Status` and translated into Python exceptions or Go `error` values. The `tensorflow/c/eager/c_api.cc` file contains functions like `TFE_DeleteContextCapsule` [tensorflow/python/tfe_wrapper.cc:118]() which are crucial for managing the lifecycle of C objects from Python.

For details on data conversion pipelines, buffer sharing, and memory lifecycle management, see [Cross-Language Data Conversion](#4.3).

Sources: [tensorflow/c/eager/c_api.cc:24-30](), [tensorflow/python/tfe_wrapper.cc:118]()

---

## Key Implementation Files

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Python Eager Execution | [tensorflow/python/eager/context.py]() | Python-side op dispatch logic and context management |
| Python C++ Bindings | [tensorflow/python/tfe_wrapper.cc]() | Python C++ bindings for eager execution |
| Eager C API | [tensorflow/c/eager/c_api.cc]() | C interface for eager execution |
| Go Tensors | [tensorflow/go/tensor.go]() | Go tensor creation and conversion |
| Go Op Wrappers | [tensorflow/go/op/wrappers.go]() | Generated Go op wrappers |
| Eager C++ Runtime | [tensorflow/core/common_runtime/eager/context.cc]() | Core eager execution context implementation |
| Eager C++ Execution | [tensorflow/core/common_runtime/eager/execute.cc]() | C++ implementation of eager operation execution |

Sources: [tensorflow/python/eager/context.py:15-16](), [tensorflow/python/tfe_wrapper.cc:37-45](), [tensorflow/c/eager/c_api.cc:24-30](), [tensorflow/go/op/wrappers.go:15-20](), [tensorflow/core/common_runtime/eager/context.cc:16-26](), [tensorflow/core/common_runtime/eager/execute.cc:16-29]()

---

