<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/glake · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figures/glake_arch_en.png](docs/figures/glake_arch_en.png)
- [docs/figures/gmlake-wechat.jpg](docs/figures/gmlake-wechat.jpg)
- [docs/readme_cn.md](docs/readme_cn.md)

</details>



This document provides a comprehensive introduction to GLake, a GPU memory and IO optimization library designed to address critical performance bottlenecks in AI large model training and inference. GLake works at the hardware abstraction layer and system level to optimize GPU memory usage and IO transmission, enabling AI workloads to more efficiently utilize underlying hardware resources.

For detailed information about GLake's architecture, see [Architecture](#1.1). For installation instructions, see [Installation and Usage](#1.2).

## Introduction to GLake

GLake addresses two primary challenges faced by modern AI systems:

1. **Memory Wall**: The growth of GPU memory capacity cannot keep up with the increasing size of AI models.
2. **IO Transmission Wall**: The bandwidth between CPU and GPU (via PCIe) has become a significant bottleneck as model sizes grow.

GLake provides a set of optimization components that work together to overcome these limitations:

```mermaid
flowchart TD
    subgraph "GLake System"
        GMLake["GMLake: Memory Defragmentation"]
        MultiPath["Multi-Path: IO Acceleration"]
        Dedup["Data Deduplication"]
        KVCache["KV Cache Optimization"]
    end
    
    GMLake -->|"Reduces fragmentation"| MemoryWall["Memory Wall"]
    MultiPath -->|"Accelerates transfers"| IOWall["IO Wall"]
    Dedup -->|"Shares memory"| MemoryWall
    KVCache -->|"Optimizes inference"| MemoryWall
```

Sources: [README.md:15-20](). [README.md:24-28]().

### Key Features and Benefits

GLake offers several key advantages:

| Feature | Description | Benefit |
|---------|-------------|---------|
| **Memory Defragmentation** | Combines fragmented memory blocks into continuous virtual memory | Reduces fragmentation by up to 27%, saving up to 25GB GPU memory |
| **Multi-Path IO** | Utilizes multiple transfer paths between CPU and GPU | Accelerates CPU-GPU data transfers by 3-12x |
| **Data Deduplication** | Shares memory between processes for duplicate content | Saves up to 3x memory in inference scenarios |
| **KV Cache Optimization** | Special handling for LLM inference KV caches | Improves inference efficiency |
| **Transparency** | Works without modifying model code | Easily integrates with existing systems |

Sources: [README.md:40-44](). [README.md:45-48]().

## System Architecture

GLake implements a layered architecture to separate concerns and provide clear interfaces between components:

```mermaid
flowchart TB
    subgraph "Application Layer"
        Training["AI Training Workloads"]
        Inference["AI Inference Workloads"]
    end
    
    subgraph "Extension Layer"
        PyTorch["PyTorch Integration"]
        VGPU["VGPU Solution"]
    end
    
    subgraph "Core Optimization Layer"
        GlobalAlloc["Global Allocation"]
        MultiChannel["Multi-channel Concurrency"]
        Tiering["Memory Tiering"]
        Dedup["Memory Deduplication"]
        KVCache["KV-cache Optimization"]
    end
    
    subgraph "GPU Memory Pool"
        GlobalPool["Global Memory Pools"]
        DefragMechanism["Fragmentation Optimization"]
        MemoryReuse["Multi-stream/process Memory Reuse"]
        Security["Memory Security"]
    end
    
    subgraph "Hardware Interface"
        NVGPUs["NVIDIA GPUs"]
        DomesticGPUs["Domestic AI Cards"]
        Interconnect["NVLink/P2P/UA/VMM/IPC"]
        Future["Future Interconnections (CXL)"]
    end
    
    Application Layer --> Extension Layer
    Extension Layer --> Core Optimization Layer
    Core Optimization Layer --> GPU Memory Pool
    GPU Memory Pool --> Hardware Interface
```

Sources: [README.md:27-38](). [docs/readme_cn.md:23-34]().

### Layer Descriptions

1. **Hardware Interface Layer**: Provides abstraction for GPU hardware and interconnects. Currently focused on NVIDIA GPUs with support for NVLink, P2P, Unified Addressing, VMM, and IPC. Future support is planned for domestic AI cards and new interconnection technologies like CXL.

2. **GPU Memory Pool Layer**: Implements global memory pools, built-in fragmentation optimization, multi-stream and multi-process memory reuse, and memory security features.

3. **Core Optimization Layer**: Contains the primary optimization components:
   - Global memory allocation across multiple GPUs
   - Multi-channel concurrency for IO operations
   - Memory tiering across different memory types
   - Memory deduplication to share data between processes
   - KV-cache optimization for LLM inference

4. **Extension Layer**: Integrates GLake with ML frameworks like PyTorch and with VGPU solutions.

5. **Application Layer**: Supports various workloads, currently focused on AI training and inference, with future plans for graph computing and rendering.

Sources: [README.md:30-38](). [docs/readme_cn.md:29-34]().

## Core Components

### GMLake: Memory Defragmentation

GMLake addresses GPU memory fragmentation by combining fragmented memory blocks into a continuous virtual memory space using virtual memory stitching.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GMLake as "GMLake Memory Manager"
    participant GPU as "GPU Physical Memory"
    
    App->>GMLake: "Allocate 10GB memory"
    GMLake->>GPU: "Check for continuous free buffer"
    GPU-->>GMLake: "No continuous buffer available"
    Note over GMLake: "Find fragmented memory blocks"
    GMLake->>GPU: "Allocate multiple smaller fragments"
    GPU-->>GMLake: "Fragments allocated"
    Note over GMLake: "Create virtual memory mapping"
    GMLake-->>App: "Return virtual continuous buffer"
    App->>GMLake: "Access memory"
    GMLake->>GPU: "Translate virtual to physical addresses"
```

When a memory allocation request cannot be satisfied with a continuous block of memory, GMLake allocates multiple smaller fragments and creates a virtual memory mapping that presents them as a continuous block to the application. This allows for more efficient memory utilization during training and inference.

Sources: [README.md:54-59](). [docs/readme_cn.md:50-55]().

### Multi-Path: IO Acceleration

Multi-Path accelerates CPU-GPU data transfers by utilizing multiple transfer paths concurrently, including indirect paths through other GPUs via NVLink.

```mermaid
flowchart LR
    CPU["CPU Memory"]
    GPU1["GPU 1 Memory"]
    GPU2["GPU 2 Memory"]
    
    subgraph "Multi-Path System"
        PCIe["PCIe Direct Path"]
        NVLink["NVLink Indirect Path"]
        PathController["Path Controller"]
    end
    
    CPU <-->|"Path 1 (PCIe)"| PCIe
    PCIe <--> GPU1
    
    CPU <-->|"Path 2"| PathController
    PathController <--> NVLink
    NVLink <--> GPU2
    GPU2 <-->|"NVLink Connection"| GPU1
```

Multi-Path improves data transfer by recognizing that NVLink connections between GPUs are often faster than direct PCIe connections between CPU and GPU. By routing data through intermediate GPUs connected via NVLink, it can achieve 3-12x higher throughput compared to standard paths.

Sources: [README.md:60-65](). [docs/readme_cn.md:56-60]().

### Data Deduplication

The data deduplication component automatically identifies duplicate memory content across different processes and enables sharing, particularly useful for inference scenarios.

```mermaid
flowchart TD
    subgraph "Process 1"
        Model1["Model Instance"]
        Weights1["Model Weights"]
    end
    
    subgraph "Process 2"
        Model2["Model Instance"]
        Weights2["Model Weights"]
    end
    
    subgraph "GLake Deduplication"
        ContentHash["Content Hash Table"]
        SharedMemory["Shared Memory Region"]
    end
    
    Weights1 -->|"Hash check"| ContentHash
    Weights2 -->|"Hash check"| ContentHash
    ContentHash -->|"Identical content detected"| SharedMemory
    SharedMemory -->|"Reference 1"| Weights1
    SharedMemory -->|"Reference 2"| Weights2
```

Instead of allocating separate memory for identical model weights in different processes, GLake enables fine-grained sharing of memory blocks with identical content, significantly reducing memory usage in multi-model or multi-instance inference scenarios.

Sources: [README.md:66-71](). [docs/readme_cn.md:62-65]().

### KV Cache Optimization

GLake includes specialized optimization for Key-Value caches in Large Language Model (LLM) inference, which is a significant consumer of GPU memory during inference.

This component provides a flexible and efficient alternative to other KV cache management approaches like PagedAttention, focusing on improving inference performance while maintaining compatibility with existing frameworks.

Sources: [README.md:74-75]().

## Integration with AI Frameworks

GLake is designed to integrate seamlessly with existing ML frameworks, with a primary focus on PyTorch integration. The simplest integration method replaces underlying libraries (e.g., `libcuda.so` or PyTorch's `libc10_cuda.so`), though more structured integration methods are also available.

### PyTorch Integration

GLake components integrate with PyTorch's memory management system to provide optimizations without requiring model code changes. This allows existing PyTorch models to benefit from GLake's optimizations with minimal adaptation.

For detailed instructions on PyTorch integration, see [PyTorch Integration](#5.1).

Sources: [README.md:21-22]().

## Performance Benefits

GLake provides significant performance improvements across various dimensions:

1. **Training Performance**:
   - Reduces memory fragmentation by up to 27%
   - Saves up to 25GB of GPU memory
   - Increases training throughput for a 10B parameter model by up to 4x

2. **Inference Performance**:
   - Saves up to 3x memory through cross-process and cross-model memory deduplication
   - Optimizes KV cache management for LLM inference

3. **IO Performance**:
   - Accelerates CPU-GPU data transfers by 3-12x through multi-path optimization

Sources: [README.md:45-48](). [docs/readme_cn.md:41-44]().

## Ongoing Development

GLake is an active project with several features under development:

1. **LLM KV Cache Optimization**: An efficient approach to KV cache management for LLM inference that differs from existing solutions like PagedAttention

2. **Serverless Capability**: On-demand GPU memory shrinking with checkpointing to CPU while keeping processes alive

3. **Cross-Stream Optimization**: GPU memory optimization across different CUDA streams

4. **Additional Hardware Support**: Support for various domestic AI accelerator cards beyond NVIDIA GPUs

5. **Memory Debugging**: Tools for troubleshooting GPU memory issues such as overflow and segmentation faults

For the complete roadmap, see [README.md:73-81]().

Sources: [README.md:3-13](). [README.md:73-81]().

---

