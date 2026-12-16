<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/glake · page 2 GMLake: Memory Defragmentation · fetched 2026-11-22 -->

# GMLake: Memory Defragmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GMLake/README.md](GMLake/README.md)
- [GMLake/docs/figures/GMLake.png](GMLake/docs/figures/GMLake.png)
- [README.md](README.md)
- [docs/figures/glake_arch_en.png](docs/figures/glake_arch_en.png)
- [docs/figures/gmlake-wechat.jpg](docs/figures/gmlake-wechat.jpg)
- [docs/figures/gmlake.png](docs/figures/gmlake.png)

</details>



GMLake is a core component of the GLake system that optimizes GPU memory utilization through innovative defragmentation techniques. It addresses the "memory wall" challenge in AI large model training and inference by efficiently managing memory fragmentation. This page explains GMLake's architecture, its Virtual Memory Stitching mechanism, implementation details, configuration options, and performance characteristics.

For information about IO acceleration, see [Multi-Path: IO Acceleration](#3). For other optimization techniques like data deduplication and KV cache optimization, see [Additional Optimizations](#4).

## The GPU Memory Fragmentation Problem

GPU memory fragmentation occurs when the memory available is divided into small, non-contiguous blocks that can't be efficiently used for large tensor allocations. This is a critical problem for deep learning frameworks, which typically use a caching allocator with best-fit-with-coalescing (BFC) algorithm.

As AI models grow larger and techniques like recomputation, offloading, and distributed training are employed, fragmentation can lead to up to 30% of GPU memory being wasted. This significantly limits the size of models that can be trained or the batch sizes that can be used.

```mermaid
graph TD
    subgraph "GPU Memory With Fragmentation"
        Frag1["Fragment 1 (Free - 1GB)"]
        AllocA["Allocated Block A (2GB)"]
        Frag2["Fragment 2 (Free - 2GB)"]
        AllocB["Allocated Block B (3GB)"]
        Frag3["Fragment 3 (Free - 1GB)"]
    end
    
    subgraph "Problem"
        LargeAlloc["4GB Allocation Request FAILS"]
        Explanation["Total free memory: 4GB<br/>But no contiguous 4GB block"]
    end
    
    Frag1 --> LargeAlloc
    Frag2 --> LargeAlloc
    Frag3 --> LargeAlloc
    LargeAlloc --> Explanation
```

Sources: [GMLake/README.md:8-10](), [README.md:24-26]()

## GMLake Architecture Overview

GMLake provides a solution to the fragmentation problem through its two-layer GPU memory management system:

1. **First Layer**: Handles memory allocations and deallocations using a modified caching allocator
2. **Second Layer**: Manages memory fragmentation through the Virtual Memory Stitching mechanism

This architecture allows GMLake to present seemingly contiguous memory blocks to applications even when the physical memory is fragmented.

```mermaid
graph TD
    subgraph "GMLake System Architecture"
        GMEntry["GMLake Memory Management"]
        VMMech["Virtual Memory Stitching Mechanism"]
        CAlloc["CUDA Caching Allocator"]
        VMAlloc["Virtual Memory Allocator"]
    end
    
    subgraph "Integration Points"
        PyTorch["PyTorch Framework"]
        CUDA["CUDA Runtime"]
        GPUMem["GPU Physical Memory"]
    end
    
    PyTorch --> GMEntry
    GMEntry --> VMMech
    GMEntry --> CAlloc
    VMMech --> VMAlloc
    CAlloc --> CUDA
    VMAlloc --> CUDA
    CUDA --> GPUMem
```

Sources: [GMLake/README.md:11-14](), [README.md:55-56]()

## How Virtual Memory Stitching Works

Virtual Memory Stitching (VMS) is GMLake's core innovation. When a contiguous memory block of the required size isn't available, GMLake:

1. Identifies multiple smaller memory fragments
2. Combines them using virtual memory mapping techniques
3. Presents a virtually contiguous memory block to the application

This mechanism is transparent to the application, which can use the stitched memory as if it were a single contiguous block.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GM as "GMLake"
    participant MP as "Memory Pool"
    
    App->>GM: Request 4GB Memory Allocation
    GM->>MP: Check for Contiguous Block
    MP-->>GM: No 4GB Continuous Block Available
    
    GM->>MP: Identify Available Fragments
    MP-->>GM: Return Fragments (1GB, 2GB, 1GB)
    
    GM->>GM: Stitch Fragments using Virtual Memory
    
    GM-->>App: Return Virtual 4GB Continuous Pointer
    
    App->>GM: Access Memory via Pointer
    GM->>MP: Translate Virtual to Physical Addresses
    MP-->>GM: Access Physical Memory Fragments
    GM-->>App: Return Data
```

When an application accesses the virtual memory address, GMLake transparently translates it to the appropriate physical memory location. This is achieved through CUDA virtual memory management APIs.

Sources: [README.md:56-59](), [GMLake/README.md:16-18]()

## Implementation Details

GMLake is implemented by replacing core components of PyTorch's memory management system. The main implementation involves:

1. Replacing PyTorch's `CUDACachingAllocator.cpp` with GMLake's enhanced version
2. Adding `cuda_vmm_allocator.h` to handle virtual memory management

The implementation follows a layered approach:

```mermaid
graph TD
    subgraph "Implementation Layers"
        App["PyTorch Application Layer"]
        GMApi["GMLake Memory API"]
        VMM["Virtual Memory Management Layer"]
        PhysMem["Physical Memory Management Layer"]
        CudaAPI["CUDA Memory Management API"]
    end
    
    App --> GMApi
    GMApi --> VMM
    GMApi --> PhysMem
    VMM --> CudaAPI
    PhysMem --> CudaAPI
```

GMLake maintains complete algorithms and data structures to support LRU-based StitchFree operations and provides multiple stitching strategies to handle different memory usage patterns.

Sources: [GMLake/README.md:18-22](), [README.md:27-39]()

## Configuration and Usage

GMLake can be configured through several environment variables that control its behavior:

| Environment Variable | Description | Default Value | Purpose |
|----------------------|-------------|---------------|---------|
| `vmmDefragment` | Enable/disable memory defragmentation | 1 (enabled) | Master switch for the defragmentation feature |
| `autoGC` | Percentage threshold for automatic garbage collection | 80 | Triggers memory cleanup when usage exceeds this percentage |
| `fragLimit` | Minimum fragment size for stitching (bytes) | 1073741824 | Controls minimum size of fragments considered for stitching |
| `reuseLimit` | Maximum number of fragments to stitch together | 10 | Limits complexity of virtual memory mapping |
| `defragLevel` | Defragmentation strategy level | 0 | Determines which stitching strategy to use |

To use GMLake with PyTorch, you need to:

1. Clone and modify PyTorch to integrate GMLake components
2. Build PyTorch with the GMLake modifications
3. Configure the environment variables as needed
4. Run your PyTorch application normally

```bash
# Example configuration
export vmmDefragment=1
export autoGC=80
export fragLimit=1073741824
export reuseLimit=10
export defragLevel=0
```

Alternatively, you can use a pre-built Docker image with GMLake already integrated:

```bash
sudo docker run -td --net=host --ipc=host -e NVIDIA_VISIBLE_DEVICES=all -e NVIDIA_DRIVER_CAPABILITIES=all easydl/glake:v1
```

Sources: [GMLake/README.md:45-53](), [GMLake/README.md:39-43]()

## Performance Metrics

GMLake significantly improves memory utilization and reduces fragmentation across various model sizes and training setups:

| Model | Memory Saving | Fragmentation Reduction | Throughput Improvement |
|-------|---------------|-------------------------|------------------------|
| OPT-1.3B | ~4 GB | ~5-10% | Improved scaling with batch size |
| Vicuna-13B | ~9 GB | ~15-20% | Up to 2x |
| GPT-NeoX-20B | ~17 GB | Up to 27% | Up to 4x |

The performance benefits of GMLake become more pronounced with:
- Larger model sizes
- More complex memory-efficient strategies (LoRA, gradient-checkpointing, offloading)
- Distributed training with more GPUs

GMLake maintains a utilization ratio of approximately 90% (fragmentation ratio less than 10%) even as the number of GPUs increases in scale-out scenarios.

Sources: [GMLake/README.md:60-77](), [README.md:46-48]()

## Integration with the GLake Ecosystem

GMLake is one component in the broader GLake system, which provides comprehensive solutions for GPU memory and IO optimization:

```mermaid
graph TD
    subgraph "GLake System"
        GLakeMain["GLake Optimization System"]
        GMLakeComponent["GMLake: Memory Defragmentation"]
        MultiPathComponent["Multi-Path: IO Acceleration"]
        DedupComponent["Data Deduplication"]
        KVCacheComponent["KV Cache Optimization"]
    end
    
    subgraph "Framework Integration"
        PyTorchIntegration["PyTorch Integration"]
        VGPUSolution["VGPU Solution"]
    end
    
    subgraph "Applications"
        AITraining["AI Training"]
        AIInference["AI Inference"]
    end
    
    GLakeMain --> GMLakeComponent
    GLakeMain --> MultiPathComponent
    GLakeMain --> DedupComponent
    GLakeMain --> KVCacheComponent
    
    GMLakeComponent --> PyTorchIntegration
    MultiPathComponent --> PyTorchIntegration
    DedupComponent --> PyTorchIntegration
    KVCacheComponent --> PyTorchIntegration
    
    PyTorchIntegration --> AITraining
    PyTorchIntegration --> AIInference
    VGPUSolution --> AITraining
    VGPUSolution --> AIInference
```

GMLake works alongside these components:
- **Multi-Path**: Accelerates CPU-GPU IO transmission
- **Data Deduplication**: Eliminates duplicate memory between processes
- **KV Cache Optimization**: Improves LLM inference performance

Together, these components address both the "memory wall" and "IO transmission wall" challenges in AI model training and inference.

Sources: [README.md:15-22](), [README.md:33-38]()

## Platform Compatibility and Scalability

GMLake demonstrates high scalability across:

1. **Memory-efficient strategies**: Works effectively with LoRA, gradient-checkpointing, and offloading
2. **GPU scale-out**: Maintains high utilization ratio from 1 to 16 GPUs
3. **Various platforms**: Compatible with DeepSpeed, FSDP, and Colossal-AI

The system is designed with extensibility in mind, with future plans to expand to more frameworks beyond PyTorch.

```mermaid
graph TD
    subgraph "Scalability Dimensions"
        MemStrat["Memory-Efficient Strategies"]
        GPUScale["GPU Scale-Out"]
        PlatComp["Platform Compatibility"]
    end
    
    subgraph "Memory-Efficient Strategies"
        Recomp["Recomputation"]
        LoRA["LoRA"]
        Offload["Memory Offloading"]
        ZeRO["ZeRO Optimization"]
    end
    
    subgraph "GPU Scale-Out"
        SingleGPU["Single GPU"]
        MultiGPU["Multi-GPU (4/8)"]
        LargeScale["Large-Scale (16+)"]
    end
    
    subgraph "Platform Compatibility"
        DS["DeepSpeed"]
        FSDP["PyTorch FSDP"]
        CAI["Colossal-AI"]
    end
    
    GMLake["GMLake System"] --> MemStrat
    GMLake --> GPUScale
    GMLake --> PlatComp
    
    MemStrat --> Recomp
    MemStrat --> LoRA
    MemStrat --> Offload
    MemStrat --> ZeRO
    
    GPUScale --> SingleGPU
    GPUScale --> MultiGPU
    GPUScale --> LargeScale
    
    PlatComp --> DS
    PlatComp --> FSDP
    PlatComp --> CAI
```

Sources: [GMLake/README.md:63-76]()

## Future Work

The GMLake roadmap includes several extensions and improvements:

1. LLM KV cache fragmentation optimization for inference
2. Further reducing memory fragmentation in training to below 5%
3. Expanding to more AI frameworks like TensorFlow and ONNXRuntime
4. Scaling from single-GPU to multi-GPU memory pool management

These planned enhancements will further improve memory utilization and model performance across a broader range of use cases.

Sources: [GMLake/README.md:87-93](), [README.md:74-81]()

---

