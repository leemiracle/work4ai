<!-- source: DeepWiki mcp.deepwiki.com · repo xiph/rnnoise · page 7 Advanced Topics · fetched 2026-11-25 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/_kiss_fft_guts.h](src/_kiss_fft_guts.h)
- [src/arch.h](src/arch.h)
- [src/common.h](src/common.h)
- [src/opus_types.h](src/opus_types.h)
- [torch/sparsification/__init__.py](torch/sparsification/__init__.py)
- [torch/sparsification/common.py](torch/sparsification/common.py)
- [torch/sparsification/gru_sparsifier.py](torch/sparsification/gru_sparsifier.py)

</details>



This page covers specialized and advanced capabilities of the RNNoise library for developers who need to customize, optimize, or extend its functionality beyond standard usage. For basic library usage and integration, see [RNNoise Overview](#1) and [Library API Reference](#5). For details on the training pipeline, see [Training Pipeline](#4).

## Custom Memory Management

RNNoise provides the ability to override its default memory allocation functions, enabling integration with custom memory management systems.

```mermaid
flowchart LR
    subgraph "Application Memory Management"
        CustomAlloc["Custom Allocator"]
        CustomFree["Custom Free"]
    end
    
    subgraph "RNNoise Default Memory Management"
        RNNoiseAlloc["rnnoise_alloc()"]
        RNNoiseFree["rnnoise_free()"]
    end
    
    CustomAlloc -->|"#define OVERRIDE_RNNOISE_ALLOC"| RNNoiseAlloc
    CustomFree -->|"#define OVERRIDE_RNNOISE_FREE"| RNNoiseFree
    
    RNNoiseAlloc -->|"Default Implementation"| malloc["malloc()"]
    RNNoiseFree -->|"Default Implementation"| free["free()"]
```

The library provides macros for overriding memory operations:

1. `OVERRIDE_RNNOISE_ALLOC` - Override memory allocation function
2. `OVERRIDE_RNNOISE_FREE` - Override memory deallocation function
3. `OVERRIDE_RNN_COPY` - Override memory copy operation
4. `OVERRIDE_RNN_MOVE` - Override memory move operation
5. `OVERRIDE_RNN_CLEAR` - Override memory clearing operation

### Implementation Example

To override the default memory management:

1. Define your custom allocation functions
2. Define the override macros before including RNNoise headers

```c
// Custom allocation function
void* my_custom_alloc(size_t size) {
    // Custom allocation logic
    return my_allocator_alloc(size);
}

// Custom free function
void my_custom_free(void* ptr) {
    // Custom deallocation logic
    my_allocator_free(ptr);
}

// Define overrides
#define OVERRIDE_RNNOISE_ALLOC
#define OVERRIDE_RNNOISE_FREE

// Define the implementation
static RNN_INLINE void *rnnoise_alloc(size_t size) {
    return my_custom_alloc(size);
}

static RNN_INLINE void rnnoise_free(void *ptr) {
    my_custom_free(ptr);
}

// Now include the RNNoise headers
#include "rnnoise.h"
```

This approach allows RNNoise to be integrated into systems with specialized memory requirements, such as real-time applications with pre-allocated memory pools.

Sources: [src/common.h:12-44]()

## Model Sparsification

RNNoise supports neural network sparsification to reduce computational requirements while maintaining noise suppression quality.

```mermaid
flowchart TB
    subgraph "Model Training"
        Train["Train Full Model"]
        Sparsify["Apply Sparsification"]
        Retrain["Fine-tune Sparse Model"]
    end
    
    subgraph "Deployment"
        DeployDense["Dense Model\n(Higher Quality)"]
        DeploySparse["Sparse Model\n(Lower Compute)"]
    end
    
    Train --> DeployDense
    Train --> Sparsify
    Sparsify --> Retrain
    Retrain --> DeploySparse
```

### GRU Sparsification Implementation

The repository includes a PyTorch-based sparsification tool for GRU (Gated Recurrent Unit) layers. This tool can be used to:

1. Systematically reduce the density of weight matrices
2. Apply different sparsity levels to different parts of the network
3. Control the sparsification process during training

The `GRUSparsifier` class provides a gradual sparsification approach that progressively increases sparsity during training, helping to maintain model performance.

```mermaid
sequenceDiagram
    participant Trainer as "Training Loop"
    participant Sparsifier as "GRUSparsifier"
    participant GRU as "GRU Layers"
    
    Note over Trainer,GRU: Training begins with dense model
    
    loop For each training step
        Trainer->>GRU: Forward pass
        Trainer->>GRU: Backward pass
        Trainer->>GRU: Optimizer step
        Trainer->>Sparsifier: sparsifier.step()
        alt If step >= start and (step < stop or step % interval == 0)
            Sparsifier->>GRU: Apply sparsification mask
            Note over Sparsifier,GRU: Gradually increases sparsity over time
        end
    end
    
    Note over Trainer,GRU: Training completes with sparse model
```

#### Sparsification Options

The sparsification can be configured for different weight matrices within GRU layers:

| Weight Matrix | Description | Common Sparsity Range |
|---------------|-------------|------------------------|
| W_ir | Input weights for reset gate | 0.3-0.7 |
| W_iz | Input weights for update gate | 0.3-0.7 |
| W_in | Input weights for new gate | 0.3-0.7 |
| W_hr | Recurrent weights for reset gate | 0.1-0.5 |
| W_hz | Recurrent weights for update gate | 0.1-0.5 |
| W_hn | Recurrent weights for new gate | 0.1-0.5 |

Sources: [torch/sparsification/gru_sparsifier.py:35-188](), [torch/sparsification/common.py:32-89](), [torch/sparsification/__init__.py:1-2]()

## Architecture-Specific Optimizations

RNNoise provides multiple implementation paths optimized for different hardware architectures.

```mermaid
flowchart TD
    subgraph "Architecture Detection"
        Detect["Detect CPU Capabilities"]
    end
    
    subgraph "Implementation Selection"
        Generic["Generic Implementation"]
        ARM64["ARM64/NEON Implementation"]
        ARMV5E["ARMv5E/EDSP Implementation"]
        ARMV4["ARMv4 Implementation"]
        AVX["x86 AVX Implementation"]
        SSE["x86 SSE Implementation"]
    end
    
    Detect -->|"ARM64"| ARM64
    Detect -->|"ARMv5E"| ARMV5E
    Detect -->|"ARMv4"| ARMV4
    Detect -->|"x86 with AVX"| AVX
    Detect -->|"x86 with SSE"| SSE
    Detect -->|"Other"| Generic
    
    ARM64 & ARMV5E & ARMV4 & AVX & SSE & Generic -->|"Compile-time selection"| Optimized["Optimized RNNoise Implementation"]
```

### Fixed-Point vs Floating-Point Arithmetic

RNNoise supports both fixed-point and floating-point arithmetic, selectable at compile time. Fixed-point arithmetic can be beneficial for platforms without floating-point units or where deterministic behavior is required.

The implementation is controlled by the `FIXED_POINT` compile-time definition:

```mermaid
flowchart LR
    subgraph "Arithmetic Implementation"
        direction TB
        FIXED["FIXED_POINT defined"]
        FLOAT["FIXED_POINT not defined"]
    end
    
    subgraph "Data Types"
        direction TB
        FIX_TYPES["opus_int16/32/64 types\ncelt_sig: opus_val32\ncelt_norm: opus_val16"]
        FLOAT_TYPES["float types\ncelt_sig: float\ncelt_norm: float"]
    end
    
    subgraph "Operations"
        direction TB
        FIX_OPS["Specialized fixed-point operations\nMULT16_16, ADD32, etc."]
        FLOAT_OPS["Direct floating-point operations"]
    end
    
    FIXED --> FIX_TYPES
    FLOAT --> FLOAT_TYPES
    
    FIX_TYPES --> FIX_OPS
    FLOAT_TYPES --> FLOAT_OPS
```

### Platform-Specific Math Operations

To maximize performance, RNNoise provides optimized math operations for various platforms:

| Architecture | File Path | Optimizations |
|--------------|-----------|---------------|
| ARM64/NEON | arm/fixed_arm64.h | NEON SIMD instructions |
| ARMv5E | arm/fixed_armv5e.h | EDSP instructions |
| ARMv4 | arm/fixed_armv4.h | ARM assembly |
| x86 with AVX/SSE | (various) | SIMD vectorization |
| Generic | fixed_generic.h | Portable C implementation |

These optimizations primarily target the computationally intensive parts of the codebase, such as neural network operations and signal processing.

Sources: [src/arch.h:93-147](), [src/arch.h:31-261](), [src/_kiss_fft_guts.h:93-102]()

## Custom Model Integration

For applications requiring specialized noise suppression models, RNNoise supports loading custom models at runtime.

```mermaid
flowchart TB
    subgraph "Custom Model Development"
        Train["Train Custom Model"]
        Convert["Convert to RNNoise Format"]
        Export["Export Model Weights"]
    end
    
    subgraph "Runtime Integration"
        Load["Load Custom Model\nrnnoise_model_from_file()"]
        Create["Create Denoiser\nrnnoise_create()"]
        Process["Process Audio\nrnnoise_process_frame()"]
    end
    
    Train --> Convert
    Convert --> Export
    Export --> Load
    Load --> Create
    Create --> Process
```

### Training Custom Models with Modified Parameters

You can create models with alternative configurations:

1. Different model sizes (adjusting GRU layer dimensions)
2. Trade-offs between quality and computational requirements
3. Domain-specific models trained on particular noise environments
4. Models with specific VAD (Voice Activity Detection) thresholds

### Sparsification for Performance Optimization

Custom models can be sparsified to reduce computational requirements while maintaining quality. The sparsification process described earlier can be adjusted to meet specific performance targets.

```mermaid
flowchart LR
    subgraph "Performance Metrics"
        FLOPS["FLOPS Calculation\ncalculate_gru_flops_per_step()"]
    end
    
    subgraph "Sparsification Parameters"
        DensityParams["Matrix Density\n(0.0-1.0)"]
        BlockSize["Block Size\n[m,n]"]
        DiagPreserve["Preserve Diagonal\n(true/false)"]
    end
    
    subgraph "Target Platforms"
        Mobile["Mobile Devices"]
        Desktop["Desktop Systems"]
        Embedded["Embedded Systems"]
    end
    
    DensityParams & BlockSize & DiagPreserve --> FLOPS
    FLOPS -->|"Optimize for"| Mobile & Desktop & Embedded
```

The `calculate_gru_flops_per_step()` function can be used to estimate the computational cost of different model configurations, helping to optimize for specific hardware targets.

Sources: [torch/sparsification/common.py:91-121]()

## Advanced Memory Optimization

Beyond the custom memory allocation discussed earlier, additional memory optimization techniques can be applied:

### Static Memory Allocation

For embedded systems or real-time applications with strict memory constraints, RNNoise can be modified to use static memory allocation:

1. Pre-allocate the necessary buffers
2. Override memory functions to use these pre-allocated buffers
3. Ensure buffer sizes meet the requirements of the specific model

### Memory Footprint Reduction

Techniques to reduce memory usage include:

1. Using smaller models (fewer GRU units)
2. Quantizing model weights
3. Using fixed-point arithmetic (`FIXED_POINT` definition)
4. Customizing frame size (requires source modification)

```mermaid
flowchart TD
    subgraph "Memory Reduction Techniques"
        FixedPoint["Use Fixed-Point\n(FIXED_POINT)"]
        SmallerModel["Reduce Model Size"]
        Quantize["Weight Quantization"]
        Static["Static Allocation"]
    end
    
    subgraph "Memory Requirements"
        StateMemory["DenoiseState Memory"]
        ModelMemory["Neural Network Model"]
        BufferMemory["Processing Buffers"]
    end
    
    FixedPoint -->|"Reduces"| StateMemory
    SmallerModel -->|"Reduces"| ModelMemory
    Quantize -->|"Reduces"| ModelMemory
    Static -->|"Controls"| BufferMemory
    
    StateMemory & ModelMemory & BufferMemory -->|"Determine"| TotalFootprint["Total Memory Footprint"]
```

Sources: [src/common.h:12-44](), [src/arch.h:152-259]()

## Thread Safety and Concurrent Processing

RNNoise is designed for per-stream processing, with each audio stream requiring its own `DenoiseState` instance. For applications processing multiple audio streams concurrently:

1. Create a separate `DenoiseState` for each stream using `rnnoise_create()`
2. Use these instances in separate threads without synchronization
3. Ensure custom memory allocators are thread-safe if using memory overrides

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Streams as "Audio Streams"
    participant Instances as "RNNoise Instances"
    
    App->>Streams: Receive multiple audio streams
    loop For each stream
        App->>Instances: rnnoise_create()
        Note right of Instances: One DenoiseState per stream
    end
    
    par Process Stream 1
        App->>Instances: rnnoise_process_frame(state1, ...)
    and Process Stream 2
        App->>Instances: rnnoise_process_frame(state2, ...)
    and Process Stream N
        App->>Instances: rnnoise_process_frame(stateN, ...)
    end
```

This approach allows efficient processing of multiple audio streams in parallel without requiring internal synchronization mechanisms.