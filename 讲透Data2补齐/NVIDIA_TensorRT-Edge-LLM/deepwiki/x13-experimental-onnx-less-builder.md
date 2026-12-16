<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page Experimental ONNX-less Builder · fetched 2026-11-22 -->

# Experimental ONNX-less Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/builder/builderUtils.cpp](cpp/builder/builderUtils.cpp)

</details>



The **Experimental ONNX-less Builder** is a direct checkpoint-to-engine compilation path introduced in version 0.10.0. It bypasses the traditional ONNX export step, allowing for faster iterations, lower memory overhead during builds, and tighter integration with the `ops.functional` API. This workflow is centered around the `tensorrt-edgellm-build` CLI, the `NetworkModule` abstraction, and underlying C++ builder utility functions implemented in `cpp/builder/builderUtils.cpp` [cpp/builder/builderUtils.cpp:31-33]().

## Overview and Data Flow

In the standard workflow, models are exported to ONNX before being consumed by the TensorRT builder. The ONNX-less path allows the builder to directly instantiate a model definition in Python using the functional API and populate weights from checkpoints.

### Direct Build Pipeline
The following diagram illustrates the transition from raw checkpoints to a finalized TensorRT engine without intermediate ONNX files.

**Diagram: ONNX-less Build Sequence**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Model Weights & Config"]
        B["Build Command"]
    end

    subgraph "CodeEntitySpace"
        C["llm_loader.AutoModel"]
        D["builder.NetworkModule"]
        E["ops.functional API"]
        F["tensorrt-edgellm-build CLI"]
        G["LLMBuilder (C++)"]
    end

    A --> C
    B --> F
    F --> C
    C --> D
    D --> E
    E --> G
    G --> H["TRT Engine (.engine)"]
```
Sources: [cpp/builder/builderUtils.cpp:31-93]()

## Key Components

### 1. `tensorrt-edgellm-build` CLI
This is the primary entry point for the experimental builder. It coordinates the model loading, network definition, and engine optimization process. It utilizes the `llm_loader` to parse model configurations and dispatch to the correct architecture implementation.

### 2. `NetworkModule` and `ops.functional`
The `NetworkModule` acts as a container for the model's computational graph. Instead of parsing an ONNX graph, it uses a functional API (`ops.functional`) to define layers directly as TensorRT network layers. This allows for:
* **Direct Plugin Insertion:** Seamlessly injecting plugins like `AttentionPlugin` or `MambaPlugin` without ONNX Intermediate Representation (OIR) matching.
* **Quantization Awareness:** Applying precision logic (FP8, NVFP4, INT4) during the graph construction phase.

### 3. Component Registry
The builder leverages a registry system similar to `llm_loader.AutoModel`. When a model family is specified, the builder looks up the corresponding `NetworkModule` implementation to construct the engine.

Sources: [cpp/builder/builderUtils.cpp:95-159]()

## C++ Builder Utilities and Compilation Workarounds

The underlying engine build process relies on robust C++ helper routines defined in `cpp/builder/builderUtils.cpp` [cpp/builder/builderUtils.cpp:31-33]() to handle version-specific compiler flags, dimension conversions, and optimization profile constraints.

### Key Functions
* `applyCompileWorkarounds()`: Automatically detects TensorRT version parameters (e.g., TRT 10 vs TRT 11) and GPU SM targets (such as Blackwell SM 100+) to configure environment flags like `__LUNOWUD` (e.g., disabling dual-GEMM fusions or adjusting CUDA tile quantization rules) [cpp/builder/builderUtils.cpp:52-93]().
* `createDims()`: Converts a standard vector of shape values into TensorRT `nvinfer1::Dims`, throwing an error if bounds exceed `nvinfer1::Dims::MAX_DIMS` [cpp/builder/builderUtils.cpp:98-112]().
* `setOptimizationProfile()`: Validates that minimum, optimal, and maximum profiles obey `min <= opt <= max` across all dimensions before attaching them to the builder profile [cpp/builder/builderUtils.cpp:119-159]().

Sources: [cpp/builder/builderUtils.cpp:37-159]()

## Implementation Details

### CuTe DSL Integration
The ONNX-less builder is tightly coupled with the **CuTe DSL** unified kernel library. During the build process, the builder identifies the target architecture and links the optimized kernel artifacts.

| Feature | Description |
| :--- | :--- |
| **Artifact Tag** | Auto-selected based on `EMBEDDED_TARGET` (e.g., `jetson-orin` -> `sm_87`). |
| **Kernel Groups** | Configurable via `ENABLE_CUTE_DSL` (e.g., `fmha`, `gdn`, `f16_moe`). |
| **Direct Linking** | The builder links generated static/dynamic archives directly into the runtime environment. |

### Mapping System Names to Code Entities
The following diagram maps high-level build concepts to specific C++ utility and configuration code entities.

**Diagram: Build System Mapping**
```mermaid
graph LR
    subgraph "SystemNames"
        ARCH["Target Architecture"]
        KERNELS["Kernel Selection"]
        BUILDER["Build Entry & Workarounds"]
    end

    subgraph "CodeEntities"
        TAG["CUTE_DSL_ARTIFACT_TAG"]
        ENABLE["ENABLE_CUTE_DSL"]
        CLI["tensorrt-edgellm-build"]
        WRKARND["applyCompileWorkarounds"]
    end

    ARCH -- "maps to" --> TAG
    KERNELS -- "controlled by" --> ENABLE
    BUILDER -- "invokes" --> CLI
    CLI -- "applies" --> WRKARND
```
Sources: [cpp/builder/builderUtils.cpp:52-93]()

## Adding a New Model Family

To support a new model family in the ONNX-less builder:
1. **Define the Network:** Create a new class inheriting from `NetworkModule` in the `experimental/builder` directory.
2. **Implement Layers:** Use `ops.functional` to define model blocks (e.g., `Attention`, `RMSNorm`) and map shapes using `createDims()`.
3. **Register the Model:** Add the model family to the builder registry, associating it with the new `NetworkModule`.
4. **Configure Precision & Workarounds:** Define how checkpoint weights map to layers, integrating with `applyCompileWorkarounds()` if target-specific compiler tweaks are necessary.
5. **Verify with CuTe DSL:** Ensure required compute kernels are enabled via CMake flags.

Sources: [cpp/builder/builderUtils.cpp:37-159]()

---

