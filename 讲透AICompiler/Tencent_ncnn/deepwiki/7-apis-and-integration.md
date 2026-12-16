<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent/ncnn · page 7 APIs and Integration · fetched 2026-11-17 -->

# APIs and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [docs/how-to-use-and-FAQ/ncnn-load-model.md](docs/how-to-use-and-FAQ/ncnn-load-model.md)
- [examples/squeezenet_c_api.cpp](examples/squeezenet_c_api.cpp)
- [pyproject.toml](pyproject.toml)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/README.md](python/README.md)
- [python/setup.py.i](python/setup.py.i)
- [python/src/main.cpp](python/src/main.cpp)
- [python/src/pybind11_allocator.h](python/src/pybind11_allocator.h)
- [python/src/pybind11_datareader.h](python/src/pybind11_datareader.h)
- [python/src/pybind11_layer.h](python/src/pybind11_layer.h)
- [python/src/pybind11_mat.h](python/src/pybind11_mat.h)
- [python/src/pybind11_modelbin.h](python/src/pybind11_modelbin.h)
- [python/tests/benchmark.py](python/tests/benchmark.py)
- [python/tests/custom_layer.param](python/tests/custom_layer.param)
- [python/tests/test_blob.py](python/tests/test_blob.py)
- [python/tests/test_mat.py](python/tests/test_mat.py)
- [python/tests/test_net.py](python/tests/test_net.py)
- [python/tests/test_option.py](python/tests/test_option.py)
- [python/tests/test_paramdict.py](python/tests/test_paramdict.py)
- [setup.py](setup.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/c_api.cpp](src/c_api.cpp)
- [src/c_api.h](src/c_api.h)
- [src/cpu.cpp](src/cpu.cpp)
- [src/cpu.h](src/cpu.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/net.h](src/net.h)
- [src/platform.h.in](src/platform.h.in)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)

</details>



This page provides an overview of the APIs and integration methods available for using ncnn in applications. ncnn offers multiple API layers to support different languages and use cases: a native C++ API, a C wrapper API, and Python bindings. This document explains the architecture of these APIs, their relationship to each other, and common integration patterns.

For detailed C++ class reference documentation, see [C++ API Reference](#7.1). For C API and Python binding specifics, see [C API and Python Bindings](#7.2).

## API Layer Architecture

ncnn provides three primary API layers that build upon each other:

Title: ncnn API Layer Hierarchy
```mermaid
graph TB
    subgraph "Application_Layer"
        CppApp["C++ Application"]
        CApp["C Application"]
        PyApp["Python Application"]
    end
    
    subgraph "API_Layers"
        CppAPI["C++ API<br/>ncnn::Net<br/>ncnn::Extractor<br/>ncnn::Mat<br/>ncnn::Option"]
        CAPI["C API<br/>ncnn_net_t<br/>ncnn_extractor_t<br/>ncnn_mat_t<br/>ncnn_option_t"]
        PyAPI["Python Bindings<br/>ncnn.Net<br/>ncnn.Extractor<br/>ncnn.Mat<br/>ncnn.Option"]
    end
    
    subgraph "ncnn_Core"
        NetPrivate["Net/NetPrivate<br/>Model orchestration"]
        Layers["Layer Registry<br/>CPU/GPU implementations"]
        Memory["Memory Management<br/>Allocators, Mat/VkMat"]
        Vulkan["Vulkan Backend<br/>GPU compute"]
    end
    
    CppApp --> CppAPI
    CApp --> CAPI
    PyApp --> PyAPI
    
    CAPI --> CppAPI
    PyAPI --> CppAPI
    
    CppAPI --> NetPrivate
    CppAPI --> Layers
    CppAPI --> Memory
    CppAPI --> Vulkan
    
    NetPrivate --> Layers
    NetPrivate --> Memory
    Layers --> Memory
    Layers --> Vulkan
```
Sources: [src/c_api.cpp:22-31](), [src/c_api.h:1-150](), [python/src/main.cpp:106-160]()

The C API wraps C++ objects in opaque handles such as `ncnn_net_t` [src/c_api.h:21-80](), while Python bindings use `pybind11` to expose C++ classes directly to Python [python/src/main.cpp:4-21](). Both higher-level APIs ultimately invoke the native C++ implementation, ensuring consistent behavior across all interfaces.

## C++ API Overview

The C++ API is the primary interface to ncnn and provides the most direct access to all features. The core classes are defined in the `ncnn` namespace [src/platform.h.in:96-96]().

| Class | Purpose | Source Reference |
|-------|---------|-------------|
| `ncnn::Net` | Network model container and loader | [src/net.h:27-164]() |
| `ncnn::Extractor` | Inference execution state | [src/net.h:167-240]() |
| `ncnn::Mat` | CPU tensor data structure | [src/c_api.cpp:27-27]() |
| `ncnn::Option` | Runtime configuration (threads, precision, GPU) | [src/c_api.cpp:30-30]() |
| `ncnn::Layer` | Base class for all layer implementations | [src/layer.h:20-141]() |
| `ncnn::Allocator` | Memory allocation interface | [src/c_api.cpp:22-22]() |

Title: C++ Inference Sequence
```mermaid
sequenceDiagram
    participant App as "Application"
    participant Net as "ncnn::Net"
    participant Ext as "ncnn::Extractor"
    participant Mat as "ncnn::Mat"
    
    App->>Net: "construct Net()"
    App->>Net: "opt.use_vulkan_compute = true"
    App->>Net: "load_param(protopath)"
    App->>Net: "load_model(modelpath)"
    App->>Net: "create_extractor()"
    Net-->>Ext: "return Extractor"
    
    App->>Mat: "from_pixels(pixels, type, w, h)"
    Mat-->>App: "return Mat"
    
    App->>Ext: "input(blob_name, mat)"
    App->>Ext: "extract(blob_name, out_mat)"
    Ext-->>App: "return result"
```
Sources: [src/net.h:27-164](), [src/net.h:167-240]()

The C++ API supports multiple model loading methods including file paths, memory pointers, and framework-specific platform APIs like Android `AAssetManager` [src/net.h:67-125]().

## C API Wrapper

The C API provides a language-agnostic interface suitable for FFI bindings and non-C++ applications. All C++ objects are wrapped as opaque pointers [src/c_api.h:22-80]().

| C++ Type | C Type Opaque Handle | Creation Function |
|----------|----------------------|-------------------|
| `ncnn::Net` | `ncnn_net_t` | `ncnn_net_create()` |
| `ncnn::Extractor` | `ncnn_extractor_t` | `ncnn_extractor_create()` |
| `ncnn::Mat` | `ncnn_mat_t` | `ncnn_mat_create()` |
| `ncnn::Option` | `ncnn_option_t` | `ncnn_option_create()` |

Sources: [src/c_api.h:36-150](), [src/c_api.cpp:142-145](), [src/c_api.cpp:520-523]()

Key C API features:
- Explicit lifetime management via `destroy` functions such as `ncnn_net_destroy` [src/c_api.h:39-139]().
- Pixel format conversion utilities like `ncnn_mat_from_pixels` [src/c_api.h:130-140]().
- Support for custom allocators via function pointers in `__ncnn_allocator_t` [src/c_api.h:23-29]().

Example usage is demonstrated in the `squeezenet_c_api.cpp` example [examples/squeezenet_c_api.cpp]().

## Python Bindings

ncnn's Python bindings use `pybind11` to expose C++ classes with Pythonic interfaces. The bindings preserve the C++ object model while adding integration with NumPy [python/src/main.cpp:4-7]().

Title: Python Binding Components
```mermaid
graph TB
    subgraph "Python_Module_ncnn"
        PyNet["ncnn.Net"]
        PyExt["ncnn.Extractor"]
        PyMat["ncnn.Mat"]
        PyOpt["ncnn.Option"]
        PyLayer["ncnn.Layer"]
    end
    
    subgraph "pybind11_Bridge"
        PybindMat["pybind11_mat.h<br/>NumPy conversion"]
        PybindLayer["pybind11_layer.h<br/>Custom layer support"]
        PybindAlloc["pybind11_allocator.h"]
    end
    
    subgraph "Core_Entities"
        CoreNet["ncnn::Net"]
        CoreMat["ncnn::Mat"]
    end
    
    PyNet --> CoreNet
    PyMat --> PybindMat
    PybindMat --> CoreMat
    PyLayer --> PybindLayer
```
Sources: [python/src/main.cpp:106-200](), [python/src/pybind11_mat.h](), [python/src/pybind11_layer.h]()

Python-specific features:
- **NumPy Integration**: Automatic conversion between `numpy.ndarray` and `ncnn.Mat` [python/src/pybind11_mat.h]().
- **Custom Layers**: Python classes can provide custom logic via `LayerFactory` mechanics [python/src/main.cpp:39-75]().
- **Context Management**: Support for automatic resource cleanup via atexit registrations [python/src/main.cpp:108-115]().

## Configuration with Option

The `ncnn::Option` class centralizes runtime configuration for both CPU and GPU execution [src/c_api.cpp:142-231]().

| Parameter | Purpose | Source Reference |
|-----------|---------|---------|
| `num_threads` | CPU thread count | [src/c_api.cpp:152-160]() |
| `use_vulkan_compute` | Enable GPU acceleration | [src/c_api.cpp:172-180]() |
| `use_winograd_convolution` | Enable Winograd optimization | [src/c_api.cpp:187-190]() |
| `use_fp16_storage` | Enable FP16 storage | [src/c_api.cpp:208-211]() |
| `use_int8_arithmetic` | Enable quantized math | [src/c_api.cpp:227-230]() |

Sources: [src/c_api.cpp:152-250](), [src/c_api.h:41-77]()

## Custom Layer Registration

Applications can extend ncnn by registering custom layers. This is handled via factory functions [src/layer.cpp:143-157]().

1. **C++**: Custom layers are registered through `Net::register_custom_layer` [src/net.h:52-57]().
2. **C**: Use `ncnn_net_register_custom_layer_by_type` [src/c_api.cpp:644-647]().
3. **Python**: Define a class inheriting from `ncnn.Layer` and register it using the factory system [python/src/main.cpp:64-104]().

Title: Layer Registry Priority
```mermaid
graph LR
    NetLoad["Net::load_param"] --> SearchOverwrite["1. Overwrite Registry"]
    SearchOverwrite -- Not Found --> SearchCustom["2. Custom Registry"]
    SearchCustom -- Not Found --> SearchBuiltin["3. Built-in Registry"]
    SearchBuiltin -- Found --> Create["Instantiate Layer"]
```
Sources: [src/layer.cpp:143-196](), [src/CMakeLists.txt:65-175]()

## Build System Integration

ncnn uses a CMake-based build system [CMakeLists.txt:46-47](). Integration is typically handled via `find_package(ncnn)` or by including ncnn as a subproject.

**Key CMake Options:**
- `NCNN_VULKAN`: Enable Vulkan GPU support [CMakeLists.txt:81]().
- `NCNN_C_API`: Build the C wrapper [CMakeLists.txt:73]().
- `NCNN_PYTHON`: Build Python bindings [CMakeLists.txt:90]().
- `NCNN_SHARED_LIB`: Build as a shared library [CMakeLists.txt:61]().
- `NCNN_RUNTIME_CPU`: Enable runtime CPU feature detection and dispatch [CMakeLists.txt:84]().

Sources: [CMakeLists.txt:61-94](), [src/CMakeLists.txt:192-196](), [src/CMakeLists.txt:66-175]()

For details, see [C++ API Reference](#7.1) and [C API and Python Bindings](#7.2).

---

