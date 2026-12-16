<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/distrifuser · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distrifuser/__version__.py](distrifuser/__version__.py)

</details>



This document provides an introduction to DistriFusion, a training-free distributed inference system designed to accelerate high-resolution diffusion model inference across multiple GPUs without sacrificing image quality. For installation instructions, see [Installation and Setup](#1.1). For quick usage examples, see [Quick Start Guide](#1.2).

## What is DistriFusion?

DistriFusion is a distributed inference framework that enables efficient execution of diffusion models (like Stable Diffusion and SDXL) across multiple GPUs. Unlike naive distributed approaches that create boundary artifacts, DistriFusion implements specialized communication strategies to maintain image quality while achieving near-linear speedup with additional GPUs.

```mermaid
graph TD
    subgraph "System Purpose"
        A["High-resolution diffusion models"] --> B["Slow inference on single GPU"]
        B --> C["DistriFusion distributed inference"]
        C --> D["Near-linear speedup with multiple GPUs"]
        C --> E["Preserved image quality"]
    end
```

Sources: [README.md:1-20](), [README.md:21-23]()

## Core Components

DistriFusion extends Hugging Face's diffusion pipelines with distributed execution capabilities through several key components:

```mermaid
graph TD
    subgraph "DistriFusion Architecture"
        Config["DistriConfig
        Configuration parameters"]
        
        subgraph "Pipelines"
            SDXL["DistriSDXLPipeline
            SDXL implementation"]
            SD["DistriSDPipeline
            SD1.4/2.0 implementation"]
        end
        
        subgraph "Parallelism Strategies"
            PP["Patch Parallelism
            DistriUNetPP"]
            TP["Tensor Parallelism
            DistriUNetTP"]
            NP["Naive Patch
            NaivePatchUNet"]
        end
        
        subgraph "Communication"
            Comm["Communication Manager
            Synchronous/Asynchronous"]
            GNSync["GroupNorm
            Synchronization"]
        end
        
        Config --> SDXL
        Config --> SD
        SDXL --> PP
        SDXL --> TP
        SDXL --> NP
        SD --> PP
        SD --> TP
        SD --> NP
        PP --> Comm
        TP --> Comm
        NP --> Comm
        Comm --> GNSync
    end
```

Sources: [README.md:76-111]()

## Key Concepts

### 1. Pipeline Integration

DistriFusion integrates seamlessly with the Hugging Face diffusion ecosystem by wrapping standard pipelines like `StableDiffusionXLPipeline` with distributed equivalents (`DistriSDXLPipeline`). This maintains API compatibility while adding distributed execution capabilities.

### 2. Parallelism Strategies

DistriFusion offers three parallelism strategies:

1. **Patch Parallelism**: Divides the image spatially across GPUs with sophisticated boundary handling
2. **Tensor Parallelism**: Splits model layers across GPUs
3. **Naive Patch**: A baseline approach that divides the image without boundary handling (for comparison)

### 3. Two-Phase Communication Strategy

DistriFusion's key innovation is its communication approach:

```mermaid
sequenceDiagram
    participant GPU1
    participant GPU2
    
    Note over GPU1, GPU2: Phase 1: Synchronous Communication
    GPU1->>GPU2: Exchange boundary information at first step
    GPU2->>GPU1: Full synchronization for global context
    
    Note over GPU1, GPU2: Phase 2: Asynchronous Communication
    par Asynchronous Operation
        GPU1->>GPU2: Send boundary data
        GPU2->>GPU1: Send boundary data
    and
        GPU1->>GPU1: Continue computation
        GPU2->>GPU2: Continue computation
    end
    
    Note over GPU1, GPU2: Communication overhead hidden in computation
```

Sources: [README.md:21-23]()

## Code Structure and Execution Flow

The main execution path in DistriFusion begins with configuration and pipeline setup, followed by distributed inference:

```mermaid
graph TD
    subgraph "Initialization"
        Config["DistriConfig
        Configure resolution, parallelism, etc."]
        Pipeline["DistriSDXLPipeline.from_pretrained()
        Load model with distributed settings"]
    end
    
    subgraph "Execution"
        Call["pipeline(prompt, generator)
        Execute distributed inference"]
        UNet["DistriUNet models
        Process patches in parallel"]
        Comm["Communication between devices
        Exchange boundary information"]
        Output["Return generated image"]
    end
    
    Config --> Pipeline
    Pipeline --> Call
    Call --> UNet
    UNet --> Comm
    Comm --> UNet
    UNet --> Output
```

Sources: [README.md:76-111]()

## Performance Characteristics

DistriFusion achieves significant speedups while maintaining image quality:

- Near-linear speedup with increasing GPU count for high-resolution images
- Quality preservation through sophisticated boundary handling
- Particularly effective for very high-resolution images (3840×3840 and higher)

When generating 3840×3840 images with SDXL, DistriFusion achieves:
- 1.8× speedup with 2 GPUs
- 3.4× speedup with 4 GPUs
- 6.1× speedup with 8 GPUs

Sources: [README.md:25-30](), [README.md:34-37]()

## Implementation Details

DistriFusion implements several optimizations to maximize performance:

1. **CUDA Graph optimization** for reduced kernel launch overhead
2. **Asynchronous communication** to hide latency
3. **GroupNorm synchronization modes** to balance accuracy and performance
4. **Batch splitting options** for classifier-free guidance

Sources: [README.md:146-163]()

## Relation to Other Wiki Pages

For more detailed information about specific components:

- For detailed architecture information, see [Core Architecture](#2)
- For in-depth explanation of parallelism strategies, see [Parallelism Strategies](#3)
- For practical usage instructions, see [Usage Guide](#4)
- For performance optimization details, see [Performance Optimization](#5)

---

