<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-mlir · page 8 Runtime Library and Language Bindings · fetched 2026-11-17 -->

# Runtime Library and Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DockerInDocker.md](docs/DockerInDocker.md)
- [docs/doc_example/main.cpp](docs/doc_example/main.cpp)
- [include/onnx-mlir/Runtime/OMTensor.h](include/onnx-mlir/Runtime/OMTensor.h)
- [include/onnx-mlir/Runtime/OMTensorList.h](include/onnx-mlir/Runtime/OMTensorList.h)
- [include/onnx-mlir/Runtime/OnnxDataType.h](include/onnx-mlir/Runtime/OnnxDataType.h)
- [include/onnx-mlir/Runtime/OnnxDataTypeMetaData.inc](include/onnx-mlir/Runtime/OnnxDataTypeMetaData.inc)
- [src/Dialect/ONNX/ONNXOps/Additional/UpsampleAndPad.cpp](src/Dialect/ONNX/ONNXOps/Additional/UpsampleAndPad.cpp)
- [src/Runtime/CMakeLists.txt](src/Runtime/CMakeLists.txt)
- [src/Runtime/ExecutionSession.cpp](src/Runtime/ExecutionSession.cpp)
- [src/Runtime/ExecutionSession.hpp](src/Runtime/ExecutionSession.hpp)
- [src/Runtime/OMTensor.inc](src/Runtime/OMTensor.inc)
- [src/Runtime/OMTensorList.inc](src/Runtime/OMTensorList.inc)
- [src/Runtime/jni/CMakeLists.txt](src/Runtime/jni/CMakeLists.txt)
- [src/Runtime/jni/Jsoniter.cmake](src/Runtime/jni/Jsoniter.cmake)
- [src/Runtime/jni/jnilog.c](src/Runtime/jni/jnilog.c)
- [src/Runtime/jni/jnilog.h](src/Runtime/jni/jnilog.h)
- [src/Runtime/jni/jniwrapper.c](src/Runtime/jni/jniwrapper.c)
- [src/Runtime/python/PyExecutionSession.cpp](src/Runtime/python/PyExecutionSession.cpp)
- [src/Runtime/python/PyExecutionSession.hpp](src/Runtime/python/PyExecutionSession.hpp)
- [src/Runtime/python/PyFloat16.hpp](src/Runtime/python/PyFloat16.hpp)
- [src/Runtime/python/PyRuntime.py](src/Runtime/python/PyRuntime.py)
- [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/fx_utils.py](src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/fx_utils.py)
- [src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/register.py](src/Runtime/python/torch_onnxmlir/src/torch_onnxmlir/register.py)
- [src/Support/CMakeLists.txt](src/Support/CMakeLists.txt)

</details>



The ONNX-MLIR runtime library provides the execution infrastructure required to load and run compiled model shared libraries (`.so`, `.dll`, or `.dylib`) across multiple host languages (C, C++, Python, Java, and PyTorch). The runtime decouples statically compiled MLIR memrefs from dynamic host environments by defining a neutral data representation (`OMTensor`), managing shared library entry points, and exposing unified session abstractions.

For deep technical details, refer to the child pages:
- [OMTensor and Runtime C API](#8.1)
- [Python Runtime and PyTorch Integration](#8.2)
- [Java/JNI Runtime](#8.3)

---

## 8.1. OMTensor and Runtime C API

At the lowest level, compiled models expose standard C entry points (such as `run_main_graph`) that accept and return pointers to `OMTensorList` structures [src/Runtime/jni/jniwrapper.c:33-34]. The `OMTensor` struct mirrors MLIR memref descriptors dynamically, tracking data pointers, ranks, shapes, strides, and memory ownership (`_owning`) [src/Runtime/OMTensor.inc:72-141, include/onnx-mlir/Runtime/OMTensor.h:39-52]. 

The runtime C API (`cruntime`) also bundles helper kernels required during model execution, such as sorting (`OMSort`), top-k extraction (`OMTopK`), unique elements (`OMUnique`), image resizing (`OMResize`), and performance instrumentation (`OMInstrument`) [src/Runtime/CMakeLists.txt:18-45].

For full details on tensor memory management, creation functions (`omTensorCreate`, `omTensorCreateEmpty`), signature queries, and helper kernels, see [OMTensor and Runtime C API](#8.1).

```mermaid
graph TD
  subgraph "Runtime C Layer [src/Runtime/]"
    A["OMTensor [src/Runtime/OMTensor.inc:72-141]"] --> B["OMTensorList [src/Runtime/OMTensorList.inc:34-71]"]
    C["cruntime [src/Runtime/CMakeLists.txt:18-45]" --> A
    D["OMInstrument [src/Runtime/OMInstrument.h]()"] --> C
  end
```
Sources: `src/Runtime/OMTensor.inc:72-141`, `src/Runtime/CMakeLists.txt:18-45`, `src/Runtime/OMTensorList.inc:34-71`

---

## 8.2. Python Runtime and PyTorch Integration

The C++ `ExecutionSession` class (`[src/Runtime/ExecutionSession.hpp:69-140]()`) handles dynamic library loading (`dlopen` / `DynamicLibrary`), symbol resolution (`omQueryEntryPoints`, `omInputSignature`), and invocation safety (`[src/Runtime/ExecutionSession.cpp:61-186]()`). 

The `PyExecutionSession` class (`[src/Runtime/python/PyExecutionSession.hpp:28-64]()`) wraps `ExecutionSession` using pybind11, exposing `OMExecutionSession` to Python via the `PyRuntimeC` module (`[src/Runtime/python/PyExecutionSession.hpp:74-90]()`). The high-level Python wrapper (`[src/Runtime/python/PyRuntime.py:28-64]()`) further adapts NumPy arrays to underlying memory layouts. Additionally, `torch_onnxmlir` integrates ONNX-MLIR as a PyTorch execution backend with caching and metrics.

For complete coverage of packaging (`om_pyrt`), compilation bindings (`PyOMCompile`), and PyTorch integration, see [Python Runtime and PyTorch Integration](#8.2).

```mermaid
graph TD
  subgraph "Python Layer [src/Runtime/python/]"
    A["PyRuntime.py [src/Runtime/python/PyRuntime.py:28-64]"] --> B["PyExecutionSession [src/Runtime/python/PyExecutionSession.hpp:28-64]"]
  end
  subgraph "C++ Core [src/Runtime/]"
    B --> C["ExecutionSession [src/Runtime/ExecutionSession.hpp:69-140]"]
    C --> D["OMTensorUtils [src/Runtime/CMakeLists.txt:59-74]"]
  end
```
Sources: `src/Runtime/ExecutionSession.hpp:69-140`, `src/Runtime/python/PyExecutionSession.hpp:28-90`, `src/Runtime/python/PyRuntime.py:28-64`, `src/Runtime/CMakeLists.txt:59-74`

---

## 8.3. Java/JNI Runtime

Java integration is facilitated through a Java Native Interface (JNI) wrapper layer (`[src/Runtime/jni/jniwrapper.c:11-34]()`) that maps Java Native Methods to the underlying C runtime APIs and `OMTensor` operations. Thread-safe logging utilities (`[src/Runtime/jni/jnilog.c:15-34]`, `[src/Runtime/jni/jnilog.h:16-22]()`) handle diagnostic tracing and error propagation across the JNI boundary.

The Java runtime packaging (`EmitJNI`) provides `OMModel` and `OMTensor` Java classes for model loading and tensor manipulation.

For details on JNI packaging, class specifications, and error handling, see [Java/JNI Runtime](#8.3).

```mermaid
graph TD
  subgraph "Java JNI Layer [src/Runtime/jni/]"
    A["jniwrapper.c [src/Runtime/jni/jniwrapper.c:11-34]"] --> B["jnilog.c [src/Runtime/jni/jnilog.c:15-34]"]
    A --> C["OMTensor [src/Runtime/OMTensor.inc:72-141]"]
  end
```
Sources: `src/Runtime/jni/jniwrapper.c:11-34`, `src/Runtime/jni/jnilog.c:15-34`, `src/Runtime/jni/jnilog.h:16-22`

---

