<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT · page 10 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [VERSION](VERSION)
- [cmake/toolchains/cmake_qnx.toolchain](cmake/toolchains/cmake_qnx.toolchain)
- [cmake/toolchains/cmake_qnx_safe.toolchain](cmake/toolchains/cmake_qnx_safe.toolchain)
- [docker/rockylinux8.Dockerfile](docker/rockylinux8.Dockerfile)
- [docker/rockylinux9.Dockerfile](docker/rockylinux9.Dockerfile)
- [docker/ubuntu-22.04.Dockerfile](docker/ubuntu-22.04.Dockerfile)
- [docker/ubuntu-24.04-aarch64.Dockerfile](docker/ubuntu-24.04-aarch64.Dockerfile)
- [docker/ubuntu-24.04.Dockerfile](docker/ubuntu-24.04.Dockerfile)
- [docker/ubuntu-cross-aarch64.Dockerfile](docker/ubuntu-cross-aarch64.Dockerfile)
- [include/NvInfer.h](include/NvInfer.h)
- [include/NvInferImpl.h](include/NvInferImpl.h)
- [include/NvInferLegacyDims.h](include/NvInferLegacyDims.h)
- [include/NvInferPlugin.h](include/NvInferPlugin.h)
- [include/NvInferPluginUtils.h](include/NvInferPluginUtils.h)
- [include/NvInferRuntime.h](include/NvInferRuntime.h)
- [include/NvInferRuntimeCommon.h](include/NvInferRuntimeCommon.h)
- [include/NvInferRuntimePlugin.h](include/NvInferRuntimePlugin.h)
- [include/NvInferVersion.h](include/NvInferVersion.h)
- [plugin/README.md](plugin/README.md)
- [plugin/multiscaleDeformableAttnPlugin/CMakeLists.txt](plugin/multiscaleDeformableAttnPlugin/CMakeLists.txt)
- [plugin/multiscaleDeformableAttnPlugin/README.md](plugin/multiscaleDeformableAttnPlugin/README.md)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.cu](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.cu)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.h](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttn.h)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.cpp)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.h](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableAttnPlugin.h)
- [plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableIm2ColCuda.cuh](plugin/multiscaleDeformableAttnPlugin/multiscaleDeformableIm2ColCuda.cuh)
- [samples/CMakeLists.txt](samples/CMakeLists.txt)
- [samples/common/CMakeLists.txt](samples/common/CMakeLists.txt)
- [samples/sampleCudla/CMakeLists.txt](samples/sampleCudla/CMakeLists.txt)
- [samples/trtSafeExec/trtSafeExec.cpp](samples/trtSafeExec/trtSafeExec.cpp)
- [samples/trtexec/trtexec.cpp](samples/trtexec/trtexec.cpp)
- [tools/onnx-graphsurgeon/CHANGELOG.md](tools/onnx-graphsurgeon/CHANGELOG.md)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/importers/onnx_importer.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/node.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/tensor.py)
- [tools/onnx-graphsurgeon/onnx_graphsurgeon/util/misc.py](tools/onnx-graphsurgeon/onnx_graphsurgeon/util/misc.py)
- [tools/onnx-graphsurgeon/tests/ir/test_graph.py](tools/onnx-graphsurgeon/tests/ir/test_graph.py)
- [tools/onnx-graphsurgeon/tests/test_api.py](tools/onnx-graphsurgeon/tests/test_api.py)
- [tools/onnx-graphsurgeon/tests/test_importers.py](tools/onnx-graphsurgeon/tests/test_importers.py)
- [tools/onnx-graphsurgeon/tests/test_ir.py](tools/onnx-graphsurgeon/tests/test_ir.py)

</details>



## Purpose and Scope

This page provides a comprehensive technical glossary of codebase-specific terms, architectural abstractions, core C++ classes, Python toolkits, and hardware concepts used across the NVIDIA TensorRT Open Source Software (OSS) repository and General Availability (GA) runtime ecosystem. Each entry defines the theoretical concept, its architectural role, and maps it directly to the corresponding source code entities, namespaces, or build configurations.

---

## 1. General & Build Concepts

### TensorRT GA vs OSS
* **TensorRT GA (General Availability)**: The complete, precompiled enterprise binary release of the TensorRT inference engine distributed through NVIDIA developer channels. It contains the proprietary core runtime libraries (`libnvinfer.so`), parsers, and proprietary optimization heuristics.
* **TensorRT OSS**: The open-source companion repository (`https://github.com/NVIDIA/TensorRT`) providing source code for TensorRT plugins, ONNX and safety parsers, sample applications, Python bindings, and tooling (Polygraphy, ONNX GraphSurgeon). OSS components are built alongside or linked against the TensorRT GA headers and runtime libraries.
* **Sources**: `README.md:14-17()`, `CMakeLists.txt:100-114()`

### Strongly Typed Network
* **Definition**: A strict network definition discipline introduced in TensorRT 10.x/11.x where every tensor, layer parameter, and weight must be explicitly assigned a non-default data type (`DataType`). Weakly-typed networks (which relied heavily on automatic precision casting or implicit defaults) have been completely removed. Strong typing ensures deterministic precision boundaries, especially when mixing FP32, FP16, BF16, INT8, and INT4 types.
* **Sources**: `README.md:5-9()`

### Engine Capability (`EngineCapability`)
* **Definition**: An enumeration specifying the operational target constraints of an engine during the builder phase. Controls whether an engine targets standard desktop/server GPUs, safety-certified runtimes (`kSAFETY`), or Direct Learning Accelerators (`kDLA`).
* **Sources**: `CHANGELOG.md:103-103()`, `include/NvInfer.h:1-50()`

### SM Architectures (`CMAKE_CUDA_ARCHITECTURES`)
* **Definition**: Target Streaming Multiprocessor (SM) architectures for CUDA compilation. TensorRT builds PTX and SASS code tailored to specific NVIDIA GPU compute capabilities (e.g., SM 75 for Turing, SM 80/86/89 for Ampere/Ada Lovelace, SM 90 for Hopper, and SM 100/120/110 for Blackwell/Thor).
* **Sources**: `CMakeLists.txt:24-30()`, `CMakeLists.txt:92-97()`

### Safe Runtime (`trtSafeExec`)
* **Definition**: A hardened, deterministic execution runtime designed for automotive and safety-critical environments (ISO 26262 ASIL-D). Uses safety-certified allocators (`nvinfer_safe_shared`), static memory graphs, and disallows dynamic runtime re-allocations.
* **Sources**: `CHANGELOG.md:90-91()`, `CMakeLists.txt:140-143()`

### trtexec Build Route (`--helpBuildRoute`)
* **Definition**: A diagnostic and benchmarking feature in `trtexec` that inspects, tunes, and replays engine build phases. It allows developers to capture the exact optimization sequence, timing cache states, and layer builder choices as parent/child execution profiles.
* **Sources**: `CHANGELOG.md:49-49()`, `samples/trtexec/trtexec.cpp:1-50()`

---

Diagram: System-to-Code Mapping for Build & Runtime Infrastructure
```mermaid
graph TD
    A["TensorRTGA_Binary"] -->|Links| B["nvinfer1::IRuntime"]
    C["TensorRTOSS_Source"] -->|Builds| D["trt_plugins"]
    C -->|Builds| E["nvonnxparser"]
    F["SafeRuntime_Target"] -->|Enforces| G["nvinfer_safe_shared"]
    H["trtexecTool"] -->|Executes| I["trtexecMain"]

    subgraph "Code Entity Space"
        B
        D
        E
        G
        I
    end

    subgraph "Natural Language Space"
        A
        C
        F
        H
    end
```
*Sources: `README.md:14-17()`, `CMakeLists.txt:127-147()`, `samples/trtexec/trtexec.cpp:1-50()`*

---

## 2. Core API & Network Concepts

### `nvinfer1` Namespace
* **Definition**: The primary C++ namespace encapsulating all public interfaces of the TensorRT inference library, including network definition (`INetworkDefinition`), builders (`IBuilder`), execution contexts (`IExecutionContext`), and serialization primitives.
* **Sources**: `include/NvInferVersion.h:20-45()`, `include/NvInfer.h:1-50()`

### Explicit Quantization / QDQ
* **Definition**: A model quantization paradigm where quantization parameters (scale and zero-point) are explicitly represented in the network graph using `QuantizeLinear` and `DequantizeLinear` (QDQ) nodes. Implicit quantization modes have been removed. TensorRT parses QDQ nodes to fuse them directly into kernel execution descriptors (e.g., INT8/FP8 GEMMs).
* **Sources**: `README.md:5-10()`, `tools/onnx-graphsurgeon/tests/ir/test_graph.py:149-170()`

### Optimization Profile (`IOptimizationProfile`)
* **Definition**: A specification object used during the build phase to define allowable minimum, optimum, and maximum dimensions for dynamic input tensors. Multiple profiles can be packed into a single serialized engine to handle varying batch sizes or sequence lengths at runtime.
* **Sources**: `include/NvInfer.h:1-50()`

### Shape vs Execution Tensor
* **Definition**: 
  * **Shape Tensor**: A 1D integer tensor that encodes dimensions or indices (e.g., output of a `Shape` or `Gather` operator) processed at runtime to dynamically compute downstream layer parameters.
  * **Execution Tensor**: A standard multi-dimensional tensor containing feature maps, activations, or weights subjected to arithmetic and neural network layers.
* **Sources**: `tools/onnx-graphsurgeon/tests/ir/test_graph.py:38-58()`

### Weight Stripping and Refit (`IParserRefitter`)
* **Definition**: The capability to serialize an inference engine without embedding large parameter weight arrays ("stripped"), followed by dynamically injecting or updating weights post-serialization using `IParserRefitter` or `IRefitterObserver`. This enables rapid model updates without full engine recompilation.
* **Sources**: `CHANGELOG.md:5-6()`, `CHANGELOG.md:147-148()`

---

## 3. Plugin & Extension System

### `IPluginV2` vs `IPluginV3`
* **Definition**: 
  * `IPluginV2` and its subclasses have been completely removed in TensorRT 11.x.
  * `IPluginV3` is the modern plugin architecture separating plugin creation (`IPluginCreatorV3One`), runtime execution, and metadata negotiation into distinct modular interfaces (`BasePlugin` in `plugin/common/plugin.h`).
* **Sources**: `README.md:5-10()`, `CHANGELOG.md:32-32()`

### `IPluginRegistry`
* **Definition**: A global registry singleton that tracks all available plugin creators (`IPluginCreator`) loaded within the process space. Libraries such as `libnvinfer_plugin.so` automatically register their plugins here upon initialization via `initLibNvInferPlugins()`.
* **Sources**: `include/NvInferPlugin.h:1-50()`

### Version Compatibility Plugin (VC Plugin)
* **Definition**: A specialized plugin compilation subset (`trt_vc_plugins`) structured to maintain binary forward and backward compatibility across minor TensorRT versions, isolating custom layer implementations from core internal ABI shifts.
* **Sources**: `CMakeLists.txt:127-152()`

### QKV Fused MHA (Multi-Head Attention)
* **Definition**: Highly optimized fused CUDA kernel sets (e.g., `QKVToContextPlugin` / `CustomQKVToContextPluginDynamic`) that combine Query-Key-Value projections, batched matrix multiplications, softmax scaling, and context output accumulation into a single kernel execution pass to eliminate intermediate global memory round-trips.
* **Sources**: `plugin/README.md:5-7()`

### NMS (Non-Maximum Suppression)
* **Definition**: Object detection post-processing routines (implemented via `EfficientNMSPlugin` and legacy TF-TRT variants) that filter overlapping bounding boxes based on Intersection over Union (IoU) scores directly on the GPU.
* **Sources**: `plugin/README.md:13-15()`

### ROI & Feature Pyramid (`PyramidROIAlign`, `MultilevelProposeROI`)
* **Definition**: Specialized spatial pooling and region-of-interest extraction plugins used in multi-scale object detection architectures (such as Mask R-CNN and Feature Pyramid Networks) to map arbitrary proposal boxes to fixed-size feature grids.
* **Sources**: `plugin/README.md:28-36()`

### DLA / cuDLA
* **Definition**: 
  * **DLA (Deep Learning Accelerator)**: NVIDIA's fixed-function hardware accelerator designed for executing deep learning inferences with low power consumption.
  * **cuDLA**: The low-level CUDA driver API (`sampleCudla`) that enables direct interaction, stream management, and TensorRT engine execution on DLA sub-devices.
* **Sources**: `CHANGELOG.md:94-94()`, `CHANGELOG.md:103-103()`

---

Diagram: Plugin & Core API Code Entity Mapping
```mermaid
graph TD
    A["PluginExtension"] -->|Implements| B["nvinfer1::IPluginV3"]
    B -->|ManagedBy| C["nvinfer1::IPluginRegistry"]
    D["NetworkDefinition"] -->|Builds| E["nvinfer1::INetworkDefinition"]
    E -->|OptimizedBy| F["nvinfer1::IBuilder"]
    F -->|Produces| G["nvinfer1::ICudaEngine"]

    subgraph "Code Entity Space"
        B
        C
        E
        F
        G
    end

    subgraph "Natural Language Space"
        A
        D
    end
```
*Sources: `include/NvInfer.h:1-50()`, `include/NvInferPlugin.h:1-50()`*

---

## 4. Tools & IR Ecosystem

### ONNX GraphSurgeon IR Terms
* **`Graph`**: The root container representing an ONNX compute graph consisting of nodes, inputs, outputs, and local functions (`tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:45-120()`).
* **`LazyValues`**: A deferred-evaluation mechanism for tensor weights or constants where raw NumPy arrays are loaded or computed on-demand rather than immediately populated in memory (`tools/onnx-graphsurgeon/onnx_graphsurgeon/tests/ir/test_graph.py:28-28()`).
* **`SynchronizedList`**: A specialized Python collection wrapper used across GraphSurgeon entities to maintain bidirectional consistency between node inputs/outputs and tensor producer/consumer references (`tools/onnx-graphsurgeon/tests/ir/test_graph.py:32-32()`).
* **Foreign Tensor**: A tensor reference that belongs to a parent or subgraph boundary scope outside the immediate local graph context.
* **Sources**: `tools/onnx-graphsurgeon/onnx_graphsurgeon/ir/graph.py:45-140()`, `tools/onnx-graphsurgeon/onnx_graphsurgeon/tests/ir/test_graph.py:28-33()`

### Polygraphy Components
* **Loader**: Modular backend parsers that ingest ONNX, TensorRT, or TensorFlow models into unified runtime representations.
* **Runner**: Execution wrappers (`TrtexecRunner`, `OnnxRuntimeRunner`) that execute inference across disparate backends under a common API interface.
* **Comparator**: Numerical validation engines that cross-reference output tensors between reference and test backends to compute absolute/relative tolerances (e.g., mean squared error).
* **Sources**: `CHANGELOG.md:28-28()`, `tools/onnx-graphsurgeon/CHANGELOG.md:1-20()`

### TF-TRT
* **Definition**: TensorFlow-TensorRT integration framework that identifies subgraphs within a TensorFlow model graph that can be accelerated by TensorRT, converting them into TensorRT execution nodes while leaving unsupported operations to the native TensorFlow runtime.
* **Sources**: `plugin/README.md:14-15()`

---

## Summary Table of Key API Namespaces and Artifacts

| Term / Concept | Primary Namespace / Module | Key Code Entity / Class | Purpose |
| :--- | :--- | :--- | :--- |
| **Core Inference** | `nvinfer1` | `ICudaEngine`, `IExecutionContext` | Runtime execution and inference dispatch (`enqueueV3`) |
| **Network API** | `nvinfer1` | `INetworkDefinition`, `ITensor` | Programmatic construction of layers and tensors |
| **Custom Plugins** | `nvinfer1` | `IPluginV3`, `BasePlugin` | Extending TensorRT with custom CUDA operations |
| **Graph Manipulation** | `onnx_graphsurgeon` | `Graph`, `Node`, `Constant` | Programmatic ONNX model surgery and refactoring |
| **Debugging / Validation** | `polygraphy` | `TrtexecRunner`, `Comparator` | Cross-backend execution comparison and profiling |

*Sources: `include/NvInfer.h:1-50()`, `tools/onnx-graphsurgeon/onnx_graphsurgeon/__init__.py:1-11()`*