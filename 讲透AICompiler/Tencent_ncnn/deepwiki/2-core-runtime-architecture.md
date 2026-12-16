<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent/ncnn · page 2 Core Runtime Architecture · fetched 2026-11-17 -->

# Core Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [docs/how-to-use-and-FAQ/ncnn-load-model.md](docs/how-to-use-and-FAQ/ncnn-load-model.md)
- [examples/squeezenet_c_api.cpp](examples/squeezenet_c_api.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/allocator.cpp](src/allocator.cpp)
- [src/allocator.h](src/allocator.h)
- [src/c_api.cpp](src/c_api.cpp)
- [src/c_api.h](src/c_api.h)
- [src/command.cpp](src/command.cpp)
- [src/command.h](src/command.h)
- [src/convert_ycbcr.comp](src/convert_ycbcr.comp)
- [src/cpu.cpp](src/cpu.cpp)
- [src/cpu.h](src/cpu.h)
- [src/gpu.cpp](src/gpu.cpp)
- [src/gpu.h](src/gpu.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/net.cpp](src/net.cpp)
- [src/net.h](src/net.h)
- [src/option.cpp](src/option.cpp)
- [src/option.h](src/option.h)
- [src/pipeline.cpp](src/pipeline.cpp)
- [src/pipeline.h](src/pipeline.h)
- [src/platform.h.in](src/platform.h.in)
- [src/vulkan_header_fix.h](src/vulkan_header_fix.h)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)

</details>



## Purpose and Scope

This document explains the fundamental components of ncnn's runtime system that execute neural network inference. It covers the architecture of the `Net` class (network manager), the layer system, tensor data structures (`Mat` and `VkMat`), memory allocators, and the configuration system.

For details on specific subsystems, see:
- Network loading and inference pipeline: [Network Loading and Inference Pipeline](#2.1)
- Layer implementation details: [Layer System and Registry](#2.2)
- Tensor data structure internals: [Mat and Tensor Data Structures](#2.3)
- Memory allocation strategies: [Memory Allocators](#2.4)
- Configuration options: [Option and Configuration System](#2.5)

## Core Components Overview

The runtime system consists of five primary components that work together to execute neural network inference:

```mermaid
graph TB
    Net["ncnn::Net<br/>src/net.h:27"]
    Layer["ncnn::Layer<br/>src/layer.h:20"]
    Mat["ncnn::Mat<br/>src/mat.h:50"]
    Allocator["ncnn::Allocator<br/>src/allocator.h:142"]
    Option["ncnn::Option<br/>src/option.h:22"]
    
    Net -->|"std::vector&lt;Layer*&gt; layers"| Layer
    Net -->|"create_extractor()"| Extractor["ncnn::Extractor<br/>src/net.h:167"]
    Layer -->|"forward(Mat&, Mat&, Option&)"| Mat
    Mat -->|"data allocated by"| Allocator
    Option -->|"Net::opt"| Net
    Option -->|"passed to Layer::forward()"| Layer
    Option -->|"blob_allocator<br/>workspace_allocator"| Allocator
    
    Extractor -->|"std::vector&lt;Mat&gt; blob_mats"| Mat
    Extractor -->|"invokes Layer::forward()"| Layer
```

**Diagram: Core Runtime Component Relationships (C++ Entity Level)**

Sources: [src/net.h:27-164](), [src/layer.h:20-141](), [src/mat.h:50-336](), [src/allocator.h:142-148](), [src/option.h:22-85]()

## Net Class - Network Manager

The `Net` class serves as the top-level container for a neural network model. It manages the network topology, layer instances, blob definitions, and provides the factory for creating `Extractor` instances that perform inference.

### Net Responsibilities

The `Net` class (defined in [src/net.h:27-164]()) is the public interface for loading and managing a neural network model. It uses the pimpl pattern: all mutable state is owned by the `NetPrivate` class ([src/net.cpp:27-84]()), which contains `std::vector<Blob>` for blob topology, `std::vector<Layer*>` for instantiated layer objects, local `PoolAllocator` instances for blob and workspace memory ([src/net.cpp:69-70]()), and optional Vulkan state ([src/net.cpp:76-83]()). The public `Net::opt` member ([src/net.h:37]()) is an `Option` struct that must be configured before calling any load method.

```mermaid
graph LR
    subgraph "ncnn::Net members"
        Blobs["std::vector&lt;Blob&gt; blobs<br/>topology definition"]
        Layers["std::vector&lt;Layer*&gt; layers<br/>computation units"]
        CustomReg["layer_creator_func<br/>custom_layer_registry"]
        NetOpt["Option opt<br/>src/net.h:37"]
    end
    
    LoadParam["int load_param(const char*)<br/>int load_param_bin(const char*)"]
    LoadModel["int load_model(const char*)"]
    CreateExt["Extractor create_extractor() const<br/>src/net.h:131"]
    
    LoadParam -->|"parses .param"| Blobs
    LoadParam -->|"calls create_custom_layer()<br/>or layer_to_index()"| Layers
    LoadModel -->|"calls Layer::load_model(ModelBin&)"| Layers
    NetOpt -->|"Layer::create_pipeline(opt)"| Layers
    CreateExt -->|"new ExtractorPrivate"| Extractor["ncnn::Extractor<br/>src/net.h:167"]
    
    Layers -->|"shared read-only"| Extractor
    Blobs -->|"blob_count copied"| Extractor
```

**Diagram: Net Class Structure and Lifecycle (Method Level)**

Sources: [src/net.h:27-164](), [src/net.cpp:27-84]()

### Network Loading API

The `Net` class provides multiple loading methods to support different deployment scenarios:

| Method Signature | Return Type | Use Case |
|------------------|-------------|----------|
| `int load_param(const char* protopath)` | 0 on success | Load text .param file from filesystem |
| `int load_param_bin(const char* protopath)` | 0 on success | Load binary .param.bin from filesystem |
| `int load_model(const char* modelpath)` | 0 on success | Load weight .bin file from filesystem |
| `size_t load_param(const unsigned char* mem)` | bytes consumed | Load .param from memory buffer |
| `size_t load_model(const unsigned char* mem)` | bytes consumed | Reference weights in memory (zero-copy) |
| `int load_param(const DataReader& dr)` | 0 on success | Custom I/O via DataReader interface |
| `int load_model(const DataReader& dr)` | 0 on success | Custom I/O for weights |

The memory-based `load_model(const unsigned char*)` does **not** copy weight data; the memory pointer must remain valid during the `Net` lifetime ([src/net.cpp:886-896]()). For encrypted or specialized models, implement a custom `DataReader` subclass ([src/datareader.h]()).

Sources: [src/net.h:60-108](), [src/net.cpp:616-1052]()

### Layer Registration and Creation

The `Net` class maintains layer factories through a two-tier dispatch system:

```mermaid
graph TB
    subgraph "Layer Creation Flow"
        TypeName["Layer type<br/>(const char* or int)"]
        BuiltinReg["layer_registry[]<br/>src/layer.cpp"]
        CustomReg["Net::custom_layer_to_index()<br/>Net::create_custom_layer()"]
        
        TypeName -->|"1. Net::register_custom_layer()"| CustomReg
        CustomReg -->|"if found"| CustomCreator["layer_creator_func creator<br/>from custom_layer_registry"]
        CustomReg -->|"if not found"| BuiltinReg
        BuiltinReg -->|"layer_to_index(type)<br/>create_layer(index)"| BuiltinCreator["layer_registry[i].creator()"]
        
        CustomCreator --> LayerInst["Layer* instance"]
        BuiltinCreator --> LayerInst
        
        LayerInst -->|"Layer::load_param(ParamDict&)"| InitParams["Parse layer params"]
        InitParams -->|"Layer::load_model(ModelBin&)"| InitWeights["Load weights"]
        InitWeights -->|"Layer::create_pipeline(Option&)"| InitPipeline["Setup resources"]
    end
```

**Diagram: Layer Factory and Initialization (Function Level)**

The `layer_registry[]` array is auto-generated by CMake at build time ([src/CMakeLists.txt:185-191]()). Each entry contains a `layer_creator_func` function pointer that returns a new `Layer*` instance.

Sources: [src/net.h:50-57](), [src/layer.cpp:143-196](), [src/CMakeLists.txt:66-175]()

## Extractor - Inference Session

The `Extractor` class (defined in [src/net.h:167-248]()) represents a single inference session. It manages the lifecycle of intermediate blobs and invokes layers in topological order.

### Extractor State Management

```mermaid
graph TB
    subgraph "Extractor Lifecycle"
        Create["Net::create_extractor() const<br/>returns Extractor"]
        Input["int input(const char* blob_name, const Mat& in)<br/>int input(int blob_index, const Mat& in)"]
        Execute["Internal: extract()<br/>executes layers in topology order"]
        Extract["int extract(const char* blob_name, Mat& feat, int type=0)<br/>int extract(int blob_index, Mat& feat, int type=0)"]
        Clear["void clear()<br/>releases blob_mats"]
    end
    
    Create --> Configure["Configuration Phase"]
    Configure -->|"void set_light_mode(bool)"| LightMode["light_mode flag"]
    Configure -->|"void set_blob_allocator(Allocator*)"| BlobAlloc["local_blob_allocator"]
    Configure -->|"void set_workspace_allocator(Allocator*)"| WorkAlloc["local_workspace_allocator"]
    
    Configure --> Input
    Input -->|"blob_mats[index] = in"| BlobStorage["std::vector&lt;Mat&gt; blob_mats<br/>ExtractorPrivate member"]
    Input --> Execute
    
    Execute -->|"layers[i]->forward(bottom, top, opt)"| LayerForward["Layer::forward()"]
    LayerForward -->|"stores in blob_mats[]"| IntermBlobs["Intermediate Mat objects"]
    IntermBlobs -->|"if lightmode=true"| Recycle["Mat::release()<br/>refcount decrement"]
    
    Execute --> Extract
    Extract -->|"feat = blob_mats[index]"| BlobStorage
    Extract --> Clear
```

**Diagram: Extractor Inference Flow (Implementation Level)**

The actual execution logic resides in `NetPrivate::forward_layer()` ([src/net.cpp:123-189]()), which is called recursively by the `Extractor`. It performs layout conversion logic via `NetPrivate::convert_layout()` ([src/net.cpp:358-549]()) before layer execution to ensure data satisfies requirements.

Sources: [src/net.h:166-248](), [src/net.cpp:123-189](), [src/net.cpp:358-549]()

### Light Mode Optimization

The `Extractor` supports "light mode" (controlled via `void set_light_mode(bool enable)` in [src/net.h:184]()) to reduce peak memory usage:

- **Light Mode Enabled (default)**: Intermediate `Mat` objects are released immediately after their last consumer layer finishes execution. This is managed by decrementing the `Mat` reference count ([src/mat.h:134]()).
- **Light Mode Disabled**: All intermediate `Mat` objects are retained in `blob_mats[]` until the `Extractor` is cleared, allowing for layer-by-layer debugging.

Sources: [src/net.h:181-184](), [src/net.cpp:123-189]()

## Layer System Architecture

Layers are the fundamental computation units. The `Layer` base class ([src/layer.h:20-141]()) defines the interface, while architecture-specific implementations provide optimizations.

### Layer Implementation Selection

NCNN uses a multi-level dispatch system to select the optimal layer implementation at runtime in `create_layer(int index)` ([src/layer.cpp:198-273]()):

```mermaid
graph TB
    LayerRequest["create_layer(int index)<br/>called by Net::load_param()"]
    
    LayerRequest --> CheckVulkan{"opt.use_vulkan_compute<br/>& layer_registry[index].support_vulkan?"}
    CheckVulkan -->|"true"| VulkanPath["return layer_registry_vulkan[index].creator()"]
    CheckVulkan -->|"false"| CPUPath["CPU dispatch"]
    
    CPUPath --> CheckRuntimeCPU{"NCNN_RUNTIME_CPU<br/>defined at compile time?"}
    CheckRuntimeCPU -->|"true"| DynamicDispatch["Runtime ISA detection"]
    CheckRuntimeCPU -->|"false"| StaticArch["layer_registry_arch[index].creator()"]
```

**Diagram: Layer Implementation Selection (Function Call Level)**

CPU capabilities are detected at runtime (e.g., AVX512, NEON, RVV) through platform-specific logic in `cpu.cpp` ([src/cpu.cpp:521-866]()).

Sources: [src/layer.cpp:198-273](), [src/cpu.cpp:521-866](), [src/platform.h.in:25]()

## Memory Management and Configuration

### Memory Allocators
Memory management is built on the `Allocator` interface ([src/allocator.h:142-148]()). The primary CPU allocator is `PoolAllocator` ([src/allocator.h:151-177]()), which uses a budget/payout system to reuse memory blocks. `PoolAllocator` provides methods like `set_size_compare_ratio` ([src/allocator.cpp:82-91]()) and `set_size_drop_threshold` ([src/allocator.cpp:93-96]()) to tune recycling behavior. For GPU execution, `VkAllocator` variants manage specialized memory types ([src/allocator.h:261-306]()).

### Option System
The `Option` class ([src/option.h:22-85]()) centralizes runtime configuration:
- **Execution**: `num_threads` ([src/option.h:32]()), `use_vulkan_compute` ([src/option.h:44]()), `use_local_pool_allocator` ([src/option.h:46]()).
- **Precision**: `use_fp16_storage` ([src/option.h:54]()), `use_fp16_arithmetic` ([src/option.h:55]()), `use_int8_inference` ([src/option.h:56]()).
- **Optimizations**: `use_winograd_convolution` ([src/option.h:49]()), `use_sgemm_convolution` ([src/option.h:50]()).

Sources: [src/allocator.h:142-306](), [src/allocator.cpp:30-200](), [src/option.h:22-85]()

---

