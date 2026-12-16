<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/tinyengine · page 5 Visual Wake Words (VWW) Example · fetched 2026-11-22 -->

# Visual Wake Words (VWW) Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/vww.py](examples/vww.py)
- [examples/vww_patchbased.py](examples/vww_patchbased.py)

</details>



## Purpose and Scope

This document describes the Visual Wake Words (VWW) example in TinyEngine, which demonstrates how to deploy a lightweight person detection model on resource-constrained microcontrollers. The VWW task involves detecting whether a person is present in an image, making it suitable for always-on, low-power applications. This page covers the implementation of both standard and patch-based VWW models, the deployment process, and memory optimization techniques. For information about other applications like face mask detection, see [Face Mask Detection Example](#5.2).

Sources: [README.md:24-27](), [README.md:133-135]()

## VWW Model Overview

The Visual Wake Words task is a binary classification problem that detects the presence of a specific object (typically a person) in an image. The TinyEngine VWW models are designed for microcontroller deployment with strict memory constraints.

TinyEngine provides several pre-trained VWW models in the MCUNet model zoo:

| Model ID | Latency (STM32H743) | Peak Memory (SRAM) | Flash Memory Usage |
|----------|---------------------|---------------------|-------------------|
| mcunet-vww0 | 27ms | 59kB | 453kB |
| mcunet-vww1 | 51ms | 92kB | 521kB |
| mcunet-vww2 | 234ms | 174kB | 741kB |

These models are specifically optimized for memory-constrained environments and offer a balance between accuracy, speed, and memory usage.

Sources: [README.md:148-153](), [README.md:170-175](), [README.md:189-194]()

## VWW Deployment Workflow

The deployment process for VWW models follows a systematic workflow from model selection to on-device execution.

**VWW Deployment Pipeline**
```mermaid
flowchart TD
    A["Download Pre-trained VWW Model"]
    B["Convert TFLite to TinyEngine IR"]
    C["Memory Scheduling"]
    D["Code Generation"]
    E["Compile and Deploy to MCU"]
    F["On-device Inference"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    subgraph "Memory Optimization Options"
        G["Standard Inference"]
        H["Patch-based Inference"]
    end
    
    C --> G
    C --> H
    G --> D
    H --> D

    class A,B,C,D,E,F,G,H box
```

Sources: [examples/vww.py:22-32](), [examples/vww_patchbased.py:29-89]()

## Standard VWW Implementation

The standard implementation of VWW in TinyEngine provides a straightforward approach to deploy person detection models on microcontrollers. This implementation processes the entire input image at once.

**Standard VWW Implementation Process**
```mermaid
sequenceDiagram
    participant User
    participant TfliteConvertor as "TfliteConvertor"
    participant MemoryScheduler as "GeneralMemoryScheduler"
    participant CodeGenerator as "CodeGenerator"
    
    User->>TfliteConvertor: Download TFLite model
    Note over User,TfliteConvertor: mcunet-vww1
    
    TfliteConvertor->>TfliteConvertor: parseOperatorInfo()
    TfliteConvertor->>MemoryScheduler: Layer information
    
    MemoryScheduler->>MemoryScheduler: allocateMemory()
    MemoryScheduler->>CodeGenerator: Memory allocation plan
    
    CodeGenerator->>CodeGenerator: codeGeneration()
    CodeGenerator->>User: Generated C code
    
    User->>User: Deploy to MCU
```

The standard implementation requires only a few lines of code to convert a pre-trained VWW model to C code for deployment:

```python
tflite_path = download_tflite(net_id="mcunet-vww1")
peakmem = GenerateSourceFilesFromTFlite(
    tflite_path,
    life_cycle_path="./lifecycle.png",
)
print(f"Peak memory: {peakmem} bytes")
```

Sources: [examples/vww.py:19-32]()

## Patch-based VWW Implementation

The patch-based implementation is a memory optimization technique that processes the input image in smaller patches, significantly reducing peak memory usage. This approach is particularly valuable for larger models that would otherwise exceed the memory constraints of microcontrollers.

**Patch-based VWW Implementation Process**
```mermaid
graph TD
    A["Input Image"] --> B["Image Patches"]
    B --> C["Patch-based Inference"]
    C --> D["Feature Aggregation"]
    D --> E["Final Classification"]
    
    subgraph "Patch Division"
        B1["Patch 1"] 
        B2["Patch 2"]
        B3["Patch 3"]
        B4["Patch 4"]
        B --> B1
        B --> B2
        B --> B3
        B --> B4
    end
    
    subgraph "Patch Processing"
        C1["Process Patch 1"]
        C2["Process Patch 2"]
        C3["Process Patch 3"]
        C4["Process Patch 4"]
        B1 --> C1
        B2 --> C2
        B3 --> C3
        B4 --> C4
        C1 --> C
        C2 --> C
        C3 --> C
        C4 --> C
    end
    
    class A,B,C,D,E box
    class B1,B2,B3,B4,C1,C2,C3,C4 box
```

Key parameters for patch-based implementation:
- `n_patches`: Number of patches (default: 2x2 = 4 patches)
- `split_index`: Layer at which to split the network (default: 5th convolutional layer)
- `use_inplace`: Whether to use in-place operations to further reduce memory (default: True)

The patch-based approach processes each spatial region separately, reducing peak memory requirements at the cost of slightly increased computation.

Sources: [examples/vww_patchbased.py:34-38](), [examples/vww_patchbased.py:52-55](), [README.md:77-85]()

## Memory Optimization Comparison

The patch-based approach offers significant memory savings compared to the standard layer-by-layer processing approach.

**Memory Lifecycle Comparison**
```mermaid
graph LR
    subgraph "Layer-by-Layer Processing"
        L1["Layer 1"] --> L2["Layer 2"]
        L2 --> L3["Layer 3"]
        L3 --> L4["Layer 4"]
        
        M1["Memory Usage"] --> M2["Peak Memory Usage"]
        M2 --> M3["Memory Release"]
    end
    
    subgraph "Patch-based Processing"
        P1["Patch 1 Processing"] --> P2["Patch 2 Processing"]
        P2 --> P3["Patch 3 Processing"]
        P3 --> P4["Patch 4 Processing"]
        P4 --> P5["Feature Aggregation"]
        
        PM1["Lower Memory Allocation"] --> PM2["Consistent Memory Usage"]
        PM2 --> PM3["Lower Peak Memory"]
    end
```

For VWW models, patch-based inference can reduce peak memory by 1.5-2x, allowing larger and more accurate models to run on memory-constrained devices.

Sources: [README.md:77-85]()

## Implementation Details

The VWW example in TinyEngine provides two implementation files:

1. **Standard Implementation** ([examples/vww.py]()):
   - Uses `GenerateSourceFilesFromTFlite` function to convert TFLite to C code
   - Processes the entire image at once
   - Simpler implementation but requires more memory

2. **Patch-based Implementation** ([examples/vww_patchbased.py]()):
   - Uses a more detailed workflow with explicit memory scheduling
   - Divides the image into patches for processing
   - Requires setting patch parameters
   - Reduces peak memory usage

The patch-based implementation involves several key steps:
1. Convert TFLite model to TinyEngine's internal representation
2. Configure patch parameters (number of patches and split index)
3. Apply patch resizing to the layers
4. Schedule memory allocation
5. Generate code with patch-based processing

Sources: [examples/vww.py:1-32](), [examples/vww_patchbased.py:1-89]()

## Code Generation Process

**TinyEngine Code Generation Pipeline**
```mermaid
graph TD
    A["TFLite Model"] --> B["TfliteConvertor"]
    B --> C["Layer Information"]
    
    C --> D{"Patch-based?"}
    D -->|"Yes"| E["PatchResizer"]
    D -->|"No"| F["GeneralMemoryScheduler"]
    
    E --> F
    F --> G["CodeGenerator"]
    
    G --> H1["model.c"]
    G --> H2["model.h"]
    
    class A,B,C,D,E,F,G,H1,H2 box
```

This process generates optimized C code that can be compiled and deployed on target microcontrollers. The generated code includes:

- Model initialization functions
- Layer-specific computation functions
- Memory management routines
- Inference entry point

Sources: [examples/vww_patchbased.py:46-84](), [examples/vww.py:28-31]()

## Running the Example

To run the VWW example:

1. Install the TinyEngine dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Generate code for standard VWW:
   ```bash
   python examples/vww.py
   ```

3. Or generate code for patch-based VWW:
   ```bash
   python examples/vww_patchbased.py
   ```

4. The generated files (model.c and model.h) can be integrated into your microcontroller project.

5. Compile and deploy using STM32CubeIDE or other appropriate toolchains.

For a complete tutorial on deploying the VWW model to actual hardware, refer to the [Inference Tutorial](#7.1).

Sources: [README.md:105-123](), [README.md:134-135]()

## Performance Metrics

TinyEngine's VWW implementation significantly outperforms other inference libraries in terms of speed and memory efficiency. The table below shows the comparative performance on an STM32H743 microcontroller:

| Metric | TF-Lite Micro | CMSIS-NN | X-CUBE-AI | TinyEngine |
|--------|---------------|----------|-----------|------------|
| Latency (mcunet-vww1) | 1120ms | 97ms | 57ms | 51ms |
| Peak Memory (mcunet-vww1) | 220kB | 220kB | 113kB | 92kB |
| Flash Usage (mcunet-vww1) | 718kB | 736kB | 534kB | 521kB |

The optimizations in TinyEngine deliver 1.1-18.6x speed improvement and 1.3-3.6x memory reduction compared to existing libraries.

Sources: [README.md:148-153](), [README.md:170-175](), [README.md:189-194](), [README.md:73-74]()

## Conclusion

The Visual Wake Words example demonstrates TinyEngine's capability to deploy efficient person detection models on resource-constrained microcontrollers. By leveraging optimizations like in-place depth-wise convolution and patch-based inference, TinyEngine achieves significant improvements in both speed and memory usage. 

This makes it possible to run sophisticated computer vision tasks on microcontrollers with as little as 256KB of SRAM, enabling always-on, energy-efficient AI applications at the extreme edge.

Sources: [README.md:41-47](), [README.md:73-74]()

---

