<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/tinyengine · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/figures/imagenet_result.png](assets/figures/imagenet_result.png)
- [assets/figures/layer_vs_patch.gif](assets/figures/layer_vs_patch.gif)
- [assets/figures/mbv2_mem_compare.gif](assets/figures/mbv2_mem_compare.gif)
- [examples/vww.py](examples/vww.py)
- [examples/vww_patchbased.py](examples/vww_patchbased.py)
- [tutorial/inference/README.md](tutorial/inference/README.md)
- [tutorial/training/README.md](tutorial/training/README.md)

</details>



TinyEngine is a memory-efficient neural network library designed specifically for microcontrollers (MCUs) and IoT devices with tight memory constraints. It enables the deployment of deep learning models on resource-limited hardware by significantly reducing memory usage while maintaining or improving inference speed compared to existing solutions.

This page provides a high-level overview of TinyEngine's architecture, key features, and optimizations. For detailed information about specific memory optimization techniques, please see [Memory Optimization Techniques](#1.1). For installation instructions, refer to [Installation and Setup](#1.2).

## Purpose and Context

TinyEngine is a critical component of the MCUNet framework, which takes a system-algorithm co-design approach to enable deep learning on microcontrollers that have memory budgets up to 50,000x smaller than GPUs. MCUNet consists of two main components:

1. **TinyNAS**: A Neural Architecture Search (NAS) framework for designing memory-efficient models
2. **TinyEngine**: A memory-efficient inference engine optimized for microcontrollers

Together, these components enable the deployment of deep learning models that were previously impossible to run on microcontroller-class devices.

Sources: [README.md:3-6](), [README.md:41-45]()

## System Architecture Overview

TinyEngine's architecture consists of several interconnected components that work together to optimize neural network execution on resource-constrained devices.

```mermaid
flowchart TB
    subgraph "Development Pipeline"
        TFLite["TensorFlow Lite Models"]
        CodeGen["Code Generation System"]
        Models["MCUNet Model Zoo"]
    end

    subgraph "TinyEngine Core"
        MemOpt["Memory Optimizer"]
        Kernels["Optimized Kernels"]
        IntInf["Integer Inference"]
        FPReq["FP Requantization"]
        API["TinyEngine API"]
    end

    subgraph "Deployment Targets"
        STM32["STM32 MCUs"]
        OpenMV["OpenMV Cameras"]
        Other["Other ARM Cortex-M"]
    end

    TFLite --> CodeGen
    Models --> CodeGen
    CodeGen --> MemOpt
    MemOpt --> API
    Kernels --> API
    IntInf --> API
    FPReq --> API
    API --> STM32
    API --> OpenMV
    API --> Other
```

Sources: [README.md:87-97](). [tutorial/inference/README.md:1-34](), [tutorial/training/README.md:1-34]()

The TinyEngine system encompasses:

1. **Development Pipeline**: Converts TensorFlow Lite models into optimized code for microcontrollers
2. **TinyEngine Core**: Provides memory-efficient operators and execution logic
3. **Deployment Targets**: Supports various microcontroller platforms

## Code Generation Pipeline

TinyEngine uses a sophisticated code generation pipeline to convert neural network models into optimized C code that can run efficiently on microcontrollers.

```mermaid
flowchart LR
    TFLite["TFLite Model"] --> Convertor["TfliteConvertor"]
    Convertor --> LayerInfo["Layer Information"]
    
    LayerInfo --> PatchCheck{"Patch-based?"}
    PatchCheck -->|"Yes"| PatchResizer["Patch Resizer"]
    PatchCheck -->|"No"| MemScheduler["Memory Scheduler"]
    PatchResizer --> MemScheduler
    
    MemScheduler --> CodeGenerator["Code Generator"]
    CodeGenerator --> SourceC["Generated C Source"]
    CodeGenerator --> HeaderH["Generated H Header"]

    SourceC --> Compiler["C Compiler"]
    HeaderH --> Compiler
    Compiler --> Binary["Deployable Binary"]
```

Sources: [examples/vww.py:18-32](), [examples/vww_patchbased.py:19-89]()

The code generation process involves:

1. **TFLite Conversion**: Converting TensorFlow Lite models to TinyEngine's internal representation
2. **Memory Scheduling**: Optimizing memory allocation for network layers
3. **Optional Patch-based Processing**: Breaking down computations into smaller spatial patches to reduce memory usage
4. **Code Generation**: Creating optimized C code that can be compiled for target platforms

## Memory Optimization Techniques

TinyEngine employs several key techniques to minimize memory usage while maintaining high performance:

```mermaid
graph TD
    subgraph "Memory Optimization Techniques"
        InPlace["In-place Depth-wise Convolution"]
        PatchBased["Patch-based Inference"]
        OpFusion["Operator Fusion"]
        SIMD["SIMD Optimizations"]
        HWC["HWC to CHW Transformation"]
        Loop["Loop Optimizations"]
    end
    
    subgraph "Performance Impact"
        MemReduction["Memory Reduction\n1.3-3.6x"]
        SpeedUp["Speed Improvement\n1.1-18.6x"]
    end
    
    InPlace --> MemReduction
    PatchBased --> MemReduction
    OpFusion --> SpeedUp
    SIMD --> SpeedUp
    HWC --> SpeedUp
    Loop --> SpeedUp
```

Sources: [README.md:51-60](), [README.md:73-74](), [README.md:77-85]()

### 1. In-place Depth-wise Convolution

This technique overwrites input data with intermediate/output data to reduce peak SRAM memory usage. It's particularly effective for depth-wise convolutions, which are common in modern efficient neural network architectures.

Sources: [README.md:53]()

### 2. Patch-based Inference

Instead of processing entire feature maps at once, patch-based inference operates on small spatial regions of the feature map sequentially, dramatically reducing the peak memory requirements. For example, with MobileNetV2, patch-based inference reduces peak memory by 8x.

Sources: [README.md:54](), [README.md:77-82]()

### 3. Operator Fusion

Multiple operators are merged together and executed sequentially without requiring additional memory for intermediate results, improving both memory usage and performance.

Sources: [README.md:55]()

### 4. SIMD Optimizations

Single Instruction Multiple Data (SIMD) programming allows parallel processing of data points, significantly improving computational efficiency.

Sources: [README.md:56]()

### 5. Memory Format Transformations

HWC (Height-Width-Channel) to CHW (Channel-Height-Width) weight format transformation increases cache hit ratio for in-place depth-wise convolution.

Sources: [README.md:57]()

### 6. Loop Optimizations

Several loop optimization techniques including reordering, unrolling, and tiling improve execution speed and memory access patterns.

Sources: [README.md:58-61]()

## Inference Execution Flow

The execution flow in TinyEngine follows a memory-efficient approach:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "TinyEngine API"
    participant MemSch as "Memory Scheduler"
    participant Ops as "Optimized Operators"
    
    App->>API: invoke()
    API->>MemSch: allocate buffers
    
    loop For each layer
        API->>Ops: execute operator
        Ops->>MemSch: get input/output pointers
        Ops->>Ops: perform computation
        Ops->>MemSch: release temporary buffers
    end
    
    API->>App: return results
```

Sources: [tutorial/inference/README.md:17-32](), [README.md:87-97]()

During inference:
1. The application invokes TinyEngine
2. Memory is efficiently allocated based on the pre-computed schedule
3. Operators are executed sequentially, reusing memory when possible
4. Results are returned to the application

## Measured Performance Results

TinyEngine significantly outperforms existing libraries in both execution speed and memory efficiency:

| Performance Aspect | Improvement |
|-------------------|-------------|
| Inference Speed | 1.1-18.6x faster |
| Peak Memory Usage | 1.3-3.6x less |

These improvements are measured against standard libraries like TF-Lite Micro, CMSIS-NN, and X-CUBE-AI when running on STM32H743 microcontrollers with limitations of 512KB peak memory and 2MB storage.

Sources: [README.md:73-74](), [README.md:139-146]()

### Performance on MCUNet Models

TinyEngine performs exceptionally well on models from the MCUNet model zoo:

| Model Type | Latency Improvement | Memory Reduction |
|------------|---------------------|------------------|
| VWW Models | 1.2-2.0x faster | 1.5-2.2x less memory |
| ImageNet Models | 1.4-1.8x faster | 1.4-2.0x less memory |

Sources: [README.md:149-165](), [README.md:169-184]()

## Deployment Examples

TinyEngine supports various deployment scenarios:

```mermaid
graph TD
    subgraph "Applications"
        VWW["Visual Wake Words\n(Person Detection)"]
        FaceMask["Face Mask Detection"]
        Training["On-device Training"]
    end
    
    subgraph "Platforms"
        STM32["STM32 MCUs"]
        OpenMV["OpenMV Camera"]
    end
    
    VWW --> STM32
    VWW --> OpenMV
    FaceMask --> OpenMV
    Training --> OpenMV
```

Sources: [tutorial/inference/README.md:36-48](), [tutorial/training/README.md:36-48](), [README.md:23-25]()

TinyEngine includes tutorials and examples for:
1. Visual Wake Words (person detection) deployment
2. Face mask detection
3. On-device training with limited memory (under 256KB)

These examples demonstrate how TinyEngine can be used for practical applications on resource-constrained devices.

## Code Structure

The TinyEngine repository is structured as follows:

```mermaid
graph TD
    Root["TinyEngine Repository"] --> CodeGen["code_generator/\nPython library for\nneural network compilation"]
    Root --> TinyEngine["TinyEngine/\nC/C++ library for\nmicrocontroller inference"]
    Root --> Examples["examples/\nTransforming TFLite models\nto TinyEngine models"]
    Root --> Tutorial["tutorial/\nDeployment tutorials for\ninference and training"]
```

Sources: [README.md:87-97]()

The main components include:
- **code_generator**: Python library for compiling neural networks into C/C++ code
- **TinyEngine**: C/C++ library that implements operators and performs inference
- **examples**: Examples of transforming TFLite models into TinyEngine models
- **tutorial**: Tutorials for deploying models onto microcontrollers

## Getting Started

TinyEngine requires:
- Python 3.6+
- STM32CubeIDE 1.5+

For detailed installation instructions and tutorials on deploying models, refer to the [Installation and Setup](#1.2) page.

Sources: [README.md:99-135]()

## Conclusion

TinyEngine addresses the challenge of deploying deep neural networks on highly resource-constrained microcontrollers through a combination of memory optimization techniques and efficient code generation. By significantly reducing memory usage and improving execution speed, TinyEngine enables new possibilities for on-device AI in IoT applications.

For more information on specific aspects of TinyEngine, please refer to the related pages in this wiki.

---

