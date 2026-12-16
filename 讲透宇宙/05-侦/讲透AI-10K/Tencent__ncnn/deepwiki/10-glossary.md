<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent/ncnn · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [benchmark/CMakeLists.txt](benchmark/CMakeLists.txt)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/RankCards/CMakeLists.txt](benchmark/RankCards/CMakeLists.txt)
- [benchmark/RankCards/README.md](benchmark/RankCards/README.md)
- [benchmark/RankCards/Rcards.h](benchmark/RankCards/Rcards.h)
- [benchmark/RankCards/main.cpp](benchmark/RankCards/main.cpp)
- [benchmark/benchncnn.cpp](benchmark/benchncnn.cpp)
- [benchmark/benchncnn_param_data.h.in](benchmark/benchncnn_param_data.h.in)
- [cmake/ncnn_add_layer.cmake](cmake/ncnn_add_layer.cmake)
- [cmake/ncnn_add_param.cmake](cmake/ncnn_add_param.cmake)
- [cmake/ncnn_generate_param_header.cmake](cmake/ncnn_generate_param_header.cmake)
- [docs/developer-guide/kvcache.md](docs/developer-guide/kvcache.md)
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
- [src/datareader.cpp](src/datareader.cpp)
- [src/datareader.h](src/datareader.h)
- [src/gpu.cpp](src/gpu.cpp)
- [src/gpu.h](src/gpu.h)
- [src/layer.cpp](src/layer.cpp)
- [src/layer.h](src/layer.h)
- [src/layer/arm/cast_arm.cpp](src/layer/arm/cast_arm.cpp)
- [src/layer/arm/cast_arm.h](src/layer/arm/cast_arm.h)
- [src/layer/arm/multiheadattention_arm.cpp](src/layer/arm/multiheadattention_arm.cpp)
- [src/layer/cast.cpp](src/layer/cast.cpp)
- [src/layer/cast.h](src/layer/cast.h)
- [src/layer/memorydata.cpp](src/layer/memorydata.cpp)
- [src/layer/memorydata.h](src/layer/memorydata.h)
- [src/layer/multiheadattention.cpp](src/layer/multiheadattention.cpp)
- [src/layer/multiheadattention.h](src/layer/multiheadattention.h)
- [src/layer/sdpa.cpp](src/layer/sdpa.cpp)
- [src/layer/sdpa.h](src/layer/sdpa.h)
- [src/layer/vulkan/absval_vulkan.cpp](src/layer/vulkan/absval_vulkan.cpp)
- [src/layer/vulkan/multiheadattention_vulkan.cpp](src/layer/vulkan/multiheadattention_vulkan.cpp)
- [src/layer/vulkan/multiheadattention_vulkan.h](src/layer/vulkan/multiheadattention_vulkan.h)
- [src/layer/x86/multiheadattention_x86.cpp](src/layer/x86/multiheadattention_x86.cpp)
- [src/layer_declaration.h.in](src/layer_declaration.h.in)
- [src/layer_registry.h.in](src/layer_registry.h.in)
- [src/layer_type_enum.h.in](src/layer_type_enum.h.in)
- [src/mat.cpp](src/mat.cpp)
- [src/mat.h](src/mat.h)
- [src/mat_pixel.cpp](src/mat_pixel.cpp)
- [src/mat_pixel_android.cpp](src/mat_pixel_android.cpp)
- [src/mat_pixel_drawing.cpp](src/mat_pixel_drawing.cpp)
- [src/mat_pixel_drawing_font.h](src/mat_pixel_drawing_font.h)
- [src/mat_pixel_resize.cpp](src/mat_pixel_resize.cpp)
- [src/modelbin.cpp](src/modelbin.cpp)
- [src/modelbin.h](src/modelbin.h)
- [src/net.cpp](src/net.cpp)
- [src/net.h](src/net.h)
- [src/option.cpp](src/option.cpp)
- [src/option.h](src/option.h)
- [src/paramdict.cpp](src/paramdict.cpp)
- [src/paramdict.h](src/paramdict.h)
- [src/pipeline.cpp](src/pipeline.cpp)
- [src/pipeline.h](src/pipeline.h)
- [src/platform.h.in](src/platform.h.in)
- [src/simplestl.cpp](src/simplestl.cpp)
- [src/simplestl.h](src/simplestl.h)
- [src/vulkan_header_fix.h](src/vulkan_header_fix.h)
- [tests/test_c_api.cpp](tests/test_c_api.cpp)
- [tests/test_mat_pixel.cpp](tests/test_mat_pixel.cpp)
- [tests/test_mat_pixel_resize.cpp](tests/test_mat_pixel_resize.cpp)
- [tests/test_multiheadattention.cpp](tests/test_multiheadattention.cpp)
- [tests/test_multiheadattention_kvcache.cpp](tests/test_multiheadattention_kvcache.cpp)
- [tests/test_paramdict.cpp](tests/test_paramdict.cpp)
- [tests/test_sdpa.cpp](tests/test_sdpa.cpp)
- [tests/test_sdpa_kvcache.cpp](tests/test_sdpa_kvcache.cpp)
- [tests/test_sdpa_oom.cpp](tests/test_sdpa_oom.cpp)
- [tests/test_squeezenet.cpp](tests/test_squeezenet.cpp)
- [toolchains/mips32r2-linux-gnu.toolchain.cmake](toolchains/mips32r2-linux-gnu.toolchain.cmake)
- [tools/ncnn2mem.cpp](tools/ncnn2mem.cpp)
- [tools/pnnx/tests/ncnn/test_F_scaled_dot_product_attention.py](tools/pnnx/tests/ncnn/test_F_scaled_dot_product_attention.py)
- [tools/pnnx/tests/test_F_scaled_dot_product_attention.py](tools/pnnx/tests/test_F_scaled_dot_product_attention.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the ncnn framework. It serves as a technical reference for onboarding engineers to understand the internal nomenclature and how these concepts map to specific code entities.

## Core Data Structures

### Mat
The primary CPU data structure for representing multi-dimensional tensors. It supports 1D, 2D, 3D, and 4D data layouts [src/mat.h:50-88]().
*   **Memory Layout**: Data is typically stored in Channel-Height-Width (CHW) order.
*   **Reference Counting**: `ncnn::Mat` uses an internal reference counter (`refcount`) to manage memory lifecycle, allowing for shallow copies [src/mat.h:172-175]().
*   **Packing**: Supports SIMD-friendly packing (**elempack**) via the `elempack` member, where multiple elements are grouped together (e.g., pack4, pack8) to match vector register widths [src/mat.h:63-70]().
*   **cstep**: The channel step, representing the number of elements between two consecutive channels in memory [src/mat.h:696]().
*   **elemsize**: The size of a single element in bytes, accounting for the `elempack` [src/mat.h:695]().
*   **elemtype**: The data type identifier (e.g., float32, float16, int8) stored within the `Mat` [src/mat.h:697]().

### VkMat & VkImageMat
GPU-side equivalents of `Mat` used in Vulkan-accelerated inference.
*   **VkMat**: Represents data stored in a `VkBuffer`. It is used for general-purpose compute shaders [src/mat.h:45]().
*   **VkImageMat**: Represents data stored in a `VkImage`, leveraging hardware texture sampling and hardware-specific layouts [src/mat.h:46]().

### Option
A configuration container that controls runtime behavior such as thread count, memory allocation strategies, and precision modes (FP16, BF16, INT8) [src/option.h:21-70]().
*   **Featmask**: A bitmask used to override specific options for individual layers, such as forcing a layer to run on CPU even if GPU is enabled [src/net.cpp:100-121]().
*   **lightmode**: A mode that enables aggressive memory recycling for intermediate blobs to reduce memory footprint [src/option.h:26]().

**Sources:**
* [src/mat.h:43-175]()
* [src/option.h:21-70]()
* [src/net.cpp:100-121]()

---

## Runtime Architecture

### Net
The top-level class representing a neural network. It manages the lifecycle of `Layer` and `Blob` objects [src/net.h:27-150]().
*   **param/bin files**: Networks are loaded from `.param` (plain text graph definition) and `.bin` (binary weight data) files [src/net.cpp:5-15]().
*   **Forward**: The process of executing inference. The `Net` class handles the dependency graph to ensure layers are executed in the correct order [src/net.cpp:123-189]().
*   **ParamDict**: A dictionary-like structure used to parse and store layer parameters from the `.param` file [src/paramdict.h:24-40]().
*   **ModelBin**: An abstraction for reading binary weight data from the `.bin` file [src/modelbin.h:25-45]().

### Extractor
A lightweight proxy object created from a `Net` instance to perform a single inference pass. It maintains the state of intermediate tensors (`blob_mats`) for a specific execution thread [src/net.h:153-200]().

### Layer
The fundamental unit of computation. Every operation (Convolution, ReLU, Pooling) is implemented as a class inheriting from `ncnn::Layer` [src/layer.h:32-150]().
*   **Layer Registry**: A factory mechanism that maps layer type strings (e.g., "Convolution") to their respective implementation classes [src/net.cpp:66-67]().
*   **blob**: Represents the connection between layers, essentially the edges in the computation graph [src/net.h:17-25]().
*   **dynamic_weight**: A feature allowing weights to be passed as input blobs rather than being static attributes, useful for models like dynamic convolutions [src/layer.h:105]().

### DataReader
An interface for loading model data [src/datareader.h:1-20](). Specialized versions include `DataReaderFromEmpty` (used in benchmarks to generate random weights) [benchmark/benchncnn.cpp:24-36]().

### Architecture Mapping: Natural Language to Code Entities

**Inference Pipeline Entity Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Concept"
        A["Neural_Network_Model"]
        B["Inference_Session"]
        C["Computational_Op"]
        D["Tensor_Data"]
        E["Intermediate_Connection"]
    end

    subgraph "Code_Entity_Space"
        A1["ncnn::Net"]
        B1["ncnn::Extractor"]
        C1["ncnn::Layer"]
        D1["ncnn::Mat"]
        E1["ncnn::Blob"]
    end

    A -- "Implemented_by" --> A1
    B -- "Managed_by" --> B1
    C -- "Abstracted_as" --> C1
    D -- "Represented_by" --> D1
    E -- "Defined_as" --> E1

    A1 -- "loads_params_via" --> PD["ncnn::ParamDict"]
    A1 -- "loads_weights_via" --> MB["ncnn::ModelBin"]
    B1 -- "holds_state" --> DM["blob_mats"]
    C1 -- "executes" --> CF["forward()"]
```

**Sources:**
* [src/net.h:27-200]()
* [src/net.cpp:5-189]()
* [src/layer.h:32-150]()
* [src/datareader.h:1-20]()
* [benchmark/benchncnn.cpp:24-36]()

---

## Vulkan & GPU Acceleration

### VkCompute & VkTransfer
*   **VkCompute**: A wrapper around Vulkan command buffers used to record and dispatch compute shaders [src/command.h:25-100]().
*   **VkTransfer**: Specializes in recording data transfer commands between CPU and GPU memory (staging buffers) [src/command.h:102-140]().

### Pipeline & GpuInfo
*   **Pipeline**: Encapsulates the shader code and state [src/pipeline.h:20-50](). `PipelineCache` is used to avoid redundant recompilation of SPIR-V shaders [src/pipelinecache.h:22-50]().
*   **GpuInfo**: A structure populated during `create_gpu_instance()` that contains hardware capabilities, such as support for FP16, subgroup operations, and memory limits [src/gpu.h:130-150]().
*   **VulkanDevice**: A high-level wrapper representing a physical GPU and its associated queues and allocators [src/gpu.h:160-180]().
*   **cooperative matrix (CM)**: A Vulkan extension (`VK_KHR_cooperative_matrix`) supported by ncnn to accelerate matrix multiplications on hardware like NVIDIA Tensor Cores [src/gpu.h:142]().

### GPU Resource Mapping

**Vulkan Runtime Entity Mapping**
```mermaid
graph LR
    subgraph "Vulkan_Concept"
        VK_INST["Vulkan_Instance"]
        VK_DEV["Physical_Device"]
        VK_CMD["Command_Buffer"]
        VK_SHAD["Compute_Shader"]
    end

    subgraph "ncnn_Code_Entities"
        HOLDER["__ncnn_vulkan_instance_holder"]
        DEV_WRAP["ncnn::VulkanDevice"]
        CMD_WRAP["ncnn::VkCompute"]
        PIPE["ncnn::Pipeline"]
    end

    VK_INST -- "Held_by" --> HOLDER
    VK_DEV -- "Wrapped_by" --> DEV_WRAP
    VK_CMD -- "Managed_by" --> CMD_WRAP
    VK_SHAD -- "Encapsulated_in" --> PIPE

    CMD_WRAP -- "records_to" --> VK_CMD
    DEV_WRAP -- "provides" --> VK_DEV
```

**Sources:**
* [src/gpu.cpp:37-78]()
* [src/gpu.h:130-180]()
* [src/command.h:25-140]()
* [src/pipelinecache.h:22-50]()

---

## Model Conversion and Optimization

### PNNX (PyTorch Neural Network Exchange)
The modern model converter designed for PyTorch. It converts TorchScript graphs into ncnn-compatible representations.
*   **PNNX IR**: The intermediate representation used by PNNX before lowering to ncnn.
*   **pass_level0-5**: Optimization levels in PNNX. Level 0 handles basic graph cleaning (e.g., shape inference), while higher levels perform complex module fusion and lowering to ncnn.
*   **solve_batch_index**: A specific PNNX pass that resolves batch dimensions during the ncnn conversion.

### Optimization Tools
*   **INT8 quantization**: Post-training quantization process using tools like `ncnn2int8` to generate scale tables for fixed-point inference [CMakeLists.txt:91]().
*   **benchncnn**: The standard benchmarking utility for measuring inference speed across different platforms [benchmark/benchncnn.cpp:246-320]().
*   **ncnn2mem**: Tool for converting model param/bin files into C++ source code for embedding models into binaries [tools/ncnn2mem.cpp:1-50]().

**Sources:**
* [CMakeLists.txt:89-91]()
* [tools/ncnn2mem.cpp:1-50]()
* [benchmark/benchncnn.cpp:246-320]()

---

## Domain Concepts & Algorithms

### Inference Techniques
*   **Winograd**: An algorithm used to accelerate small-kernel convolutions (e.g., 3x3) by reducing the number of multiplications [src/net.cpp:115]().
*   **im2col+GEMM**: A general convolution strategy that transforms the input image into a matrix (im2col) and performs a General Matrix Multiplication [src/net.cpp:114]().
*   **SDPA & KV-cache**: Components used in transformer models. **SDPA** (Scaled Dot Product Attention) is a core layer [src/CMakeLists.txt:174](), and **KV-cache** is used to speed up autoregressive decoding [tests/test_sdpa_kvcache.cpp:1-50]().

### Precision & Hardware
*   **FP16/BF16**: Half-precision floating-point formats used to reduce memory bandwidth and increase throughput [src/option.h:35-42]().
*   **big.LITTLE & powersave**: CPU scheduling concepts. `powersave` modes allow ncnn to bind threads to specific core types (0=all, 1=little, 2=big) [src/cpu.cpp:184-187]().
*   **SimpleOCV / SimpleST**: Minimal internal emulations of OpenCV and C++ STL headers to remove external dependencies [src/CMakeLists.txt:67-69]().

### Platform SIMD Extensions
| Abbreviation | Meaning | Context |
| :--- | :--- | :--- |
| **RVV** | RISC-V Vector Extension | RISC-V specific optimizations [src/cpu.cpp:241-245]() |
| **MSA** | MIPS SIMD Architecture | MIPS specific optimizations [src/mat.h:18-20]() |
| **LASX/LSX** | LoongArch SIMD Extensions | Loongson specific optimizations [src/mat.h:21-23]() |
| **NEON** | ARM SIMD Extension | ARM specific optimizations [src/mat.h:9-11]() |

**Sources:**
* [src/cpu.cpp:184-245]()
* [src/CMakeLists.txt:67-174]()
* [src/mat.h:1-23]()
* [src/net.cpp:114-115]()
* [tests/test_sdpa_kvcache.cpp:1-50]()