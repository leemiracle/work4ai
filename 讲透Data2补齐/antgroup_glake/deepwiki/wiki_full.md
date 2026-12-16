# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figures/glake_arch_en.png](docs/figures/glake_arch_en.png)
- [docs/figures/gmlake-wechat.jpg](docs/figures/gmlake-wechat.jpg)
- [docs/readme_cn.md](docs/readme_cn.md)

</details>



This page details the layered architecture of GLake, a GPU memory and IO optimization library designed to address memory and IO bottlenecks in AI model training and inference. For installation instructions, see [Installation and Usage](#1.2).

## Overview of GLake Architecture

GLake implements a comprehensive layered architecture that spans from hardware interfaces to applications, providing optimizations at multiple levels of the GPU computing stack.

```mermaid
flowchart TB
    subgraph "Application Layer"
        Training["AI Training"]
        Inference["AI Inference"]
        Future["Future Applications<br>(Graph Computing, Rendering)"]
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
    
    subgraph "GPU Memory Pool Layer"
        GlobalPool["Global Memory Pools"]
        Defrag["Fragmentation Optimization"]
        MemReuse["Multi-stream/process Memory Reuse"]
        Security["Memory Security"]
    end
    
    subgraph "Hardware Interface Layer"
        NVGPU["NVIDIA GPUs"]
        DomesticGPU["Domestic AI Cards"]
        NVLink["NVLink"]
        P2P["P2P"]
        UA["Unified Addressing"]
        VMM["VMM"]
        IPC["IPC"]
        Future2["Future Interconnections (CXL)"]
    end
    
    "Application Layer" --> "Extension Layer"
    "Extension Layer" --> "Core Optimization Layer"
    "Core Optimization Layer" --> "GPU Memory Pool Layer"
    "GPU Memory Pool Layer" --> "Hardware Interface Layer"
```

Sources: [README.md:27-38](), [docs/readme_cn.md:23-33]()

### Layer Descriptions

1. **Hardware Interface Layer**
   - Interfaces with GPU hardware and interconnects
   - Currently supports NVIDIA GPUs with NVLink, P2P, Unified Addressing, VMM, and IPC
   - Future plans to support domestic AI cards and new interconnection technologies like CXL

2. **GPU Memory Pool Layer**
   - Provides global and heterogeneous GPU memory pools
   - Implements memory fragmentation optimization
   - Enables multi-stream and multi-process memory reuse
   - Handles memory security features

3. **Core Optimization Layer**
   - Provides value-added optimization functions
   - Implements global memory allocation
   - Enables multi-channel concurrency for IO
   - Manages memory tiering across different storage hierarchies
   - Implements memory deduplication and KV-cache optimization

4. **Extension Layer**
   - Integrates with deep learning frameworks like PyTorch
   - Provides compatibility with VGPU solutions

5. **Application Layer**
   - Currently focuses on AI training and inference
   - Future support for graph computing and graphic rendering applications

Sources: [README.md:30-38](), [docs/readme_cn.md:29-33]()

## Key Components of GLake

GLake consists of several key components that address different aspects of GPU memory and IO optimization:

```mermaid
flowchart LR
    GLake["GLake System"]
    
    subgraph "Memory Optimization"
        GMLake["GMLake: Memory Defragmentation"]
        Dedup["Data Deduplication"]
        KVCache["KV Cache Optimization"]
    end
    
    subgraph "IO Optimization"
        MultiPath["Multi-Path: IO Acceleration"]
    end
    
    GLake --> GMLake
    GLake --> MultiPath
    GLake --> Dedup
    GLake --> KVCache
    
    GMLake --> VirtualMemory["Virtual Memory Stitching"]
    MultiPath --> MultiChannel["Multi-Channel Concurrency"]
    MultiPath --> GDR["GPU Direct RDMA Integration"]
```

Sources: [README.md:54-71](), [docs/readme_cn.md:50-65]()

### GMLake: Memory Defragmentation

GMLake optimizes GPU memory by addressing fragmentation. When there is no continuous free buffer to satisfy an allocation request, GMLake combines multiple memory fragments to create a virtually continuous memory space.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GMLake as "GMLake"
    participant GPU as "GPU Memory"
    
    App->>GMLake: Request memory allocation
    GMLake->>GPU: Check for continuous free buffer
    GPU-->>GMLake: No continuous buffer available
    
    GMLake->>GPU: Identify memory fragments
    GPU-->>GMLake: Return available fragments
    
    GMLake->>GMLake: Stitch fragments using VMM
    
    GMLake-->>App: Return virtual continuous buffer
    
    App->>GMLake: Access memory
    GMLake->>GPU: Translate to physical fragments
    GPU-->>App: Return requested data
```

Sources: [README.md:55-59](), [docs/readme_cn.md:51-55]()

### Multi-Path: IO Acceleration

Multi-Path optimizes CPU-GPU data transfers by utilizing multiple transfer paths concurrently, improving IO throughput by 3-12 times.

```mermaid
flowchart TB
    CPU["CPU Memory"]
    
    subgraph "Multi-Path System"
        Controller["Path Controller"]
        PCIePath["PCIe Path"]
        NVLinkPath["NVLink Path"]
    end
    
    GPU1["GPU 1 Memory"]
    GPU2["GPU 2 Memory"]
    
    CPU <-->|"Direct Path"| PCIePath
    PCIePath --> GPU1
    
    CPU <-->|"Indirect Path"| Controller
    Controller --> NVLinkPath
    NVLinkPath --> GPU2
    GPU2 <-->|"NVLink (High Bandwidth)"| GPU1
```

Sources: [README.md:61-65](), [docs/readme_cn.md:57-60]()

### Data Deduplication

For inference scenarios, GLake provides automatic memory deduplication to identify and share duplicate memory content between processes, significantly reducing memory usage.

```mermaid
flowchart TD
    subgraph "Process 1"
        ModelWeight1["Model Weights"]
        Tensors1["Tensors"]
    end
    
    subgraph "Process 2"
        ModelWeight2["Model Weights"]
        Tensors2["Tensors"]
    end
    
    subgraph "GLake Deduplication"
        Detection["Duplicate Detection"]
        SharedMem["Shared Memory Manager"]
    end
    
    subgraph "GPU Memory"
        UniqueContent["Single Copy of Unique Content"]
    end
    
    ModelWeight1 --> Detection
    ModelWeight2 --> Detection
    Detection --> SharedMem
    SharedMem --> UniqueContent
    UniqueContent -.->|"Virtual Mapping"| ModelWeight1
    UniqueContent -.->|"Virtual Mapping"| ModelWeight2
```

Sources: [README.md:67-71](), [docs/readme_cn.md:62-65]()

### KV Cache Optimization

GLake provides specialized optimizations for LLM inference, particularly focusing on KV cache management to improve efficiency.

## Integration with PyTorch

GLake integrates with PyTorch to provide transparent memory and IO optimizations without requiring significant code changes.

```mermaid
flowchart TD
    subgraph "PyTorch Application"
        Model["PyTorch Model"]
        DataLoader["Data Loader"]
    end
    
    subgraph "GLake"
        GMLakeIntegration["GMLake Integration"]
        MultiPathIntegration["Multi-Path Integration"]
    end
    
    subgraph "CUDA Runtime"
        CUDAMemory["CUDA Memory Management"]
        CUDAIO["CUDA IO Operations"]
    end
    
    Model -->|"Memory Allocation"| GMLakeIntegration
    DataLoader -->|"Data Transfer"| MultiPathIntegration
    
    GMLakeIntegration -->|"Optimized Memory Management"| CUDAMemory
    MultiPathIntegration -->|"Optimized Data Transfer"| CUDAIO
```

## Relationship Between Components

The following diagram illustrates how the different components of GLake interact with each other and with external systems:

```mermaid
flowchart TD
    subgraph "Applications"
        Training["AI Training"]
        Inference["AI Inference"]
    end
    
    subgraph "GLake System"
        GMLake["GMLake: Memory Defragmentation"]
        MultiPath["Multi-Path: IO Acceleration"]
        Dedup["Data Deduplication"]
        KVCache["KV Cache Optimization"]
    end
    
    subgraph "PyTorch Framework"
        TorchMemory["PyTorch Memory Management"]
        TorchIO["PyTorch IO Operations"]
    end
    
    subgraph "Hardware"
        GPU["NVIDIA GPUs"]
        NVLink["NVLink"]
        PCIe["PCIe"]
    end
    
    Training --> TorchMemory
    Training --> TorchIO
    Inference --> TorchMemory
    Inference --> TorchIO
    
    TorchMemory --> GMLake
    TorchIO --> MultiPath
    
    Inference --> Dedup
    Inference --> KVCache
    
    GMLake --> GPU
    MultiPath --> NVLink
    MultiPath --> PCIe
    Dedup --> GPU
    KVCache --> GPU
```

## Performance and Benefits

GLake's architecture is designed to provide several key benefits:

1. **Efficiency**: The two-layer GPU memory management and global optimization provide significant benefits:
   - GPU memory pooling, sharing, and tiering to provide larger effective GPU memory
   - Multi-path acceleration of CPU-GPU transmission by 3-12x
   - Reduction of memory fragmentation by up to 27%
   - Saving of up to 25GB of GPU memory in typical scenarios
   - Increased training throughput of a 10B model by up to 4 times

2. **Ease of Use**:
   - Core functions are transparent to the model with no code modification required
   - Easy integration with existing engines like PyTorch
   - Real-time monitoring of GPU memory internals (including fragmentation)

3. **Extensibility**:
   - Configurable strategies for compression, data verification, and security checks
   - Support for a wide range of hardware through the hardware interface layer

4. **Security**:
   - Built-in GPU memory out-of-bounds detection mechanism for easier troubleshooting

Sources: [README.md:40-48](), [docs/readme_cn.md:35-44]()

## Technical Implementation Details

The core architecture of GLake revolves around intercepting and optimizing memory management and IO operations:

1. **GMLake Implementation**: Uses GPU Virtual Memory Management (VMM) techniques to stitch together fragmented memory blocks into a contiguous virtual address space.

2. **Multi-Path Implementation**: Implements a client-server architecture that routes data through optimal paths, exploiting high-bandwidth interconnects like NVLink when available.

3. **Deduplication Implementation**: Uses content-aware detection to identify identical memory blocks and map them to a single physical copy, particularly effective for shared model weights.

4. **Framework Integration**: Integrates with PyTorch by either replacing underlying libraries (e.g., libcuda.so or libc10_cuda.so) or through more graceful integration approaches.

Sources: [README.md:22](), [README.md:54-71]()

## Future Directions

GLake's architecture is designed to be extended in several directions:

1. **Hardware Support**: Adaptation to support domestic AI cards and new interconnection technologies like CXL.

2. **Additional Optimizations**: Development of new optimizations such as:
   - Enhanced LLM KV cache management
   - Cache prefetching for fine-tuning and inference
   - More sophisticated memory tiering
   - Advanced data deduplication techniques
   - Memory debugging tools

3. **New Application Domains**: Extension to support additional applications beyond AI training and inference, such as graph computing and graphic rendering.

Sources: [README.md:73-81](), [docs/readme_cn.md:67-75]()

## Conclusion

GLake's layered architecture provides a comprehensive solution to address GPU memory and IO challenges in AI workloads. By providing optimizations at multiple levels of the stack—from hardware interfaces to application-specific optimizations—GLake enables more efficient utilization of GPU resources, resulting in improved performance for both training and inference workloads.

For details on installing and using GLake, see [Installation and Usage](#1.2).

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/figures/glake_arch_en.png](docs/figures/glake_arch_en.png)
- [docs/figures/gmlake-wechat.jpg](docs/figures/gmlake-wechat.jpg)
- [docs/readme_cn.md](docs/readme_cn.md)

</details>



This document provides comprehensive instructions for installing GLake and configuring it for use with existing systems. GLake is a GPU memory and IO optimization library that addresses challenges in AI large model training and inference by optimizing GPU memory usage and accelerating data transmission.

For detailed information about the overall architecture of GLake, see [Architecture](#1.1). For specific component usage guides, refer to [GMLake Usage and Configuration](#2.2) or [Multi-Path Usage and Configuration](#3.2).

## System Requirements

Before installing GLake, ensure your system meets the following requirements:

### Hardware Requirements

- **GPUs**: NVIDIA GPUs (current focus of testing and verification)
- **Interconnections**: Support for NVLink, P2P, Unified Addressing, VMM, and IPC

### Software Requirements

- **PyTorch**: Compatible with PyTorch (specific versions available, including PyTorch-1.13.1)
- **CUDA**: Compatible CUDA toolkit

Sources: [README.md:27-38]()

## Installation Methods

GLake can be installed using several methods, depending on your requirements and environment.

```mermaid
flowchart LR
    subgraph "Installation Methods"
        A["Library Replacement"] 
        B["PyTorch Integration"]
        C["Wheel Package"]
        D["Docker Image"]
    end
    
    User --> Installation Methods
    A --> System["System Integration"]
    B --> System
    C --> System
    D --> System
    System --> Verification["Verify Installation"]
```

### Method 1: Library Replacement

The simplest way to use GLake is to replace the underlying libraries:

1. Replace the default `libcuda.so` with GLake's version
2. Or replace PyTorch's `libc10_cuda.so` with GLake's version

### Method 2: PyTorch Wheel Package

For PyTorch 1.13.1 compatibility, use the provided wheel package from the `torch-1.13.1` branch.

```bash
# Install the GLake PyTorch wheel package
pip install <glake_pytorch_wheel>.whl
```

### Method 3: Building from Source

Clone the repository and build from source:

```bash
git clone https://github.com/antgroup/glake.git
cd glake
# Follow build instructions in component directories
```

Sources: [README.md:21-22](), [README.md:11-13]()

## Configuration

GLake's behavior can be customized through environment variables and configuration options.

```mermaid
flowchart TD
    subgraph "Configuration Categories"
        A["Environment Variables"]
        B["Memory Management Settings"]
        C["IO Optimization Settings"]
        D["Feature Toggles"]
    end
    
    A --> GLake["GLake System"]
    B --> GLake
    C --> GLake
    D --> GLake
    
    GLake --> GMLake["GMLake Memory Manager"]
    GLake --> MultiPath["Multi-path IO Accelerator"]
    GLake --> Dedup["Data Deduplication"]
    GLake --> KVCache["KV Cache Optimizer"]
```

### Common Environment Variables

| Environment Variable | Description | Default Value | Component |
|---------------------|-------------|---------------|-----------|
| `GLAKE_ENABLE` | Master switch to enable/disable GLake | `1` (enabled) | All |
| `GMLAKE_ENABLE` | Enable memory defragmentation | `1` (enabled) | GMLake |
| `MULTIPATH_ENABLE` | Enable IO acceleration | `1` (enabled) | Multi-Path |
| `GLAKE_LOG_LEVEL` | Logging verbosity (0-4) | `2` (INFO) | All |

### Memory Management Configuration

Configure GMLake's memory management behavior:

- **Memory Pool Size**: Control the amount of memory allocated to the global pool
- **Fragmentation Threshold**: Define when memory defragmentation is triggered
- **Virtual Memory Stitching**: Configure how memory fragments are combined

### IO Acceleration Configuration

Configure Multi-Path IO behavior:

- **Path Selection**: Define which paths are used for data transmission
- **Bandwidth Allocation**: Control how bandwidth is distributed across paths
- **Chunking Strategy**: Configure how data is divided for parallel transmission

Sources: [README.md:40-44]()

## Basic Usage

Using GLake requires minimal changes to your existing workflow once properly installed.

### Using GMLake for Memory Defragmentation

GMLake operates transparently by intercepting memory allocation requests. When there is no continuous free buffer available, GMLake will automatically combine memory fragments to satisfy the request.

```mermaid
sequenceDiagram
    participant App as "AI Application"
    participant GMLAKE as "GMLake Memory Manager"
    participant GPU as "GPU Memory"
    
    Note over App, GPU: Normal memory allocation path
    App->>GMLAKE: Request memory allocation
    GMLAKE->>GPU: Check for contiguous memory
    GPU-->>GMLAKE: Return available memory
    GMLAKE-->>App: Return memory pointer
    
    Note over App, GPU: Fragmented memory scenario
    App->>GMLAKE: Request large memory allocation
    GMLAKE->>GPU: Check for contiguous memory
    GPU-->>GMLAKE: No contiguous block available
    GMLAKE->>GMLAKE: Identify and stitch fragments
    GMLAKE-->>App: Return virtual contiguous memory
```

### Using Multi-Path for IO Acceleration

Multi-Path improves CPU-GPU data transfer by utilizing multiple transfer paths concurrently, including both direct PCIe and indirect NVLink paths.

```mermaid
flowchart LR
    subgraph "Multi-Path Data Transfer"
        CPU["CPU Memory"]
        GPU1["GPU 1"]
        GPU2["GPU 2"]
        
        CPU -->|"Direct PCIe Path"| GPU1
        CPU -->|"Path via GPU2"| GPU2
        GPU2 -->|"NVLink"| GPU1
    end
    
    Controller["Path Controller"] --- Multi-Path Data Transfer
```

### Using Data Deduplication

For inference scenarios, GLake can automatically identify and share duplicate memory between processes to reduce memory usage.

### Using KV Cache Optimization

For LLM inference, GLake provides KV cache optimization to improve performance.

Sources: [README.md:51-71]()

## Integration with PyTorch

GLake seamlessly integrates with PyTorch to provide memory and IO optimizations without requiring significant code modifications.

### Basic PyTorch Integration

```python
# Standard PyTorch code remains unchanged
import torch

# Create and train models as usual
model = torch.nn.Linear(1000, 1000).cuda()
optimizer = torch.optim.SGD(model.parameters(), lr=0.01)

# GLake works transparently in the background
# optimizing memory allocations and data transfers
```

### Advanced PyTorch Integration

For more advanced use cases, GLake provides APIs to control memory management and IO acceleration:

```python
# Import GLake PyTorch extensions (if using the API approach)
import glake.torch as glake

# Configure GLake behavior
glake.set_memory_fraction(0.8)  # Use 80% of GPU memory for pooling

# Continue with normal PyTorch operations
```

Sources: [README.md:40-44]()

## Monitoring and Debugging

GLake provides tools to monitor GPU memory usage and detect issues.

### Memory Statistics

Monitor GPU memory statistics in real-time using GLake's RPC interface to observe memory usage, fragmentation, and allocation patterns.

### Memory Debugging

GLake includes built-in GPU memory out-of-bounds detection to help diagnose memory-related issues.

Sources: [README.md:42-44]()

## Example Workflows

### Large Model Training Example

```python
# Standard PyTorch imports
import torch
import torch.nn as nn
import torch.optim as optim

# Define a large model
model = nn.Sequential(*[nn.Linear(10000, 10000) for _ in range(10)]).cuda()

# Train as usual - GLake optimizes memory behind the scenes
optimizer = optim.Adam(model.parameters())
for epoch in range(10):
    # Training loop
    optimizer.zero_grad()
    # Forward pass, loss computation, backward pass
    optimizer.step()
```

### Large Model Inference Example

```python
# Load a large language model
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

# GLake optimizes memory usage during model loading and inference
model = AutoModelForCausalLM.from_pretrained("large-model").cuda()
tokenizer = AutoTokenizer.from_pretrained("large-model")

# Run inference - GLake optimizes KV cache and memory usage
input_text = "Example prompt for the model"
input_ids = tokenizer(input_text, return_tensors="pt").input_ids.cuda()
output = model.generate(input_ids, max_length=100)
```

Sources: [README.md:15-22](), [README.md:45-49]()

## Troubleshooting

### Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Library not found | Incorrect installation | Verify library path and installation method |
| Memory allocation errors | Insufficient GPU memory | Check memory usage or adjust application requirements |
| Performance degradation | Suboptimal configuration | Adjust environment variables and configuration options |
| Integration failures | Version incompatibility | Ensure PyTorch version compatibility |

### Support Channels

For additional help, join the GLake community:
- GitHub issues
- WeChat group (see README for the latest contact information)

Sources: [README.md:83-87]()

## Additional Resources

For more detailed information about specific components, refer to:
- [GMLake tutorial](GMLake/docs/GMLake-tutorial.md)
- [Multi-Path tutorial](MultiPath/README.md)

For information about ongoing developments and future features, see the roadmap in the main README.

Sources: [README.md:52-53](), [README.md:73-81]()

---

# Page: GMLake: Memory Defragmentation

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

# Page: Virtual Memory Stitching

# Virtual Memory Stitching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GMLake/README.md](GMLake/README.md)
- [GMLake/docs/figures/GMLake.png](GMLake/docs/figures/GMLake.png)
- [GMLake/include/cuda_vmm_allocator.h](GMLake/include/cuda_vmm_allocator.h)
- [GMLake/src/CUDACachingAllocator.cpp](GMLake/src/CUDACachingAllocator.cpp)

</details>



This document explains the virtual memory stitching mechanism in GMLake, a core technique for memory defragmentation in GPU workloads. Virtual memory stitching allows non-contiguous physical memory blocks to be presented as a single continuous virtual memory space, effectively combating memory fragmentation during large model training and inference.

For detailed information on configuring GMLake's memory defragmentation capabilities, see [GMLake Usage and Configuration](#2.2).

## Overview of the Problem: GPU Memory Fragmentation

Modern deep learning frameworks like PyTorch implement caching allocators on top of CUDA's native memory management to improve allocation efficiency. However, these allocators often lead to memory fragmentation, especially in large-scale DNN training scenarios with dynamic memory usage patterns.

Memory fragmentation occurs when free memory is available in small, non-contiguous blocks that cannot satisfy large allocation requests, even though the total free memory is sufficient.

```mermaid
flowchart LR
    subgraph "GPU Memory State"
        direction TB
        subgraph "Physical Memory"
            Used1["Used Block"]
            Free1["Free Block (2MB)"]
            Used2["Used Block"]
            Free2["Free Block (4MB)"]
            Used3["Used Block"]
            Free3["Free Block (3MB)"]
            
            Used1 --- Free1
            Free1 --- Used2
            Used2 --- Free2
            Free2 --- Used3
            Used3 --- Free3
        end
    end
    
    Problem["Problem: Cannot allocate 8MB\neven though 9MB free memory exists"]
    
    "Physical Memory" --> Problem
```

Sources: [GMLake/README.md:6-10]()

## Virtual Memory Stitching: The Solution

Virtual Memory Stitching (VMS) is a mechanism that combines multiple scattered physical memory blocks into a single, logically contiguous virtual address space. This technique allows applications to allocate large memory blocks even when physical memory is fragmented.

```mermaid
flowchart TB
    subgraph "Virtual Memory Stitching"
        direction TB
        subgraph "Physical Memory"
            Used1["Used Block"]
            Free1["Free Block (2MB)"]
            Used2["Used Block"]
            Free2["Free Block (4MB)"]
            Used3["Used Block"]
            Free3["Free Block (3MB)"]
            
            Used1 --- Free1
            Free1 --- Used2
            Used2 --- Free2
            Free2 --- Used3
            Used3 --- Free3
            
            style Free1 fill:none,stroke-dasharray: 5 5
            style Free2 fill:none,stroke-dasharray: 5 5
            style Free3 fill:none,stroke-dasharray: 5 5
        end
        
        subgraph "Virtual Memory (9MB Contiguous Block)"
            VBlock["Single Contiguous 9MB Block"]
        end
        
        Map1["Virtual Memory Mapping"] --> Free1
        Map2["Virtual Memory Mapping"] --> Free2
        Map3["Virtual Memory Mapping"] --> Free3
        
        VBlock --> Map1
        VBlock --> Map2
        VBlock --> Map3
    end
```

Sources: [GMLake/README.md:16-22](), [GMLake/include/cuda_vmm_allocator.h:385-646]()

## Core Components

GMLake implements virtual memory stitching through several key components:

```mermaid
classDiagram
    class VmmSegment {
        +phy_blocks: vector~PhyBlock~
        +vir_blocks: vector~VirBlock~
        +segment_ptr: void*
        +free_blocks: size_t
        +used_blocks: size_t
        +fused: bool
        +split(): VmmSegment
        +mapVirAddr(): void*
    }
    
    class PhyBlock {
        +device_id: int
        +block_size: size_t
        +alloc_handle: CUmemGenericAllocationHandle
        +free: bool
        +mapped_blocks: vector~BlockSegment~
    }
    
    class VirBlock {
        +vir_dev_ptr: VirDevPtr
        +block_ptr: void*
        +phy_block: PhyBlock
    }
    
    class VirDevPtr {
        +virAddr: void*
        +allocSize: size_t
        +mapped: bool
    }
    
    class BlockSegment {
        +block: Block*
        +offset: size_t
    }
    
    VmmSegment "1" --* "many" PhyBlock: contains
    VmmSegment "1" --* "many" VirBlock: contains
    VirBlock "1" --* "1" PhyBlock: references
    VirBlock "1" --* "1" VirDevPtr: uses
    PhyBlock "1" --o "many" BlockSegment: tracked by
```

Sources: [GMLake/include/cuda_vmm_allocator.h:207-646]()

### VmmSegment

The central component of the virtual memory stitching mechanism is the `VmmSegment` class, which manages a segment of virtual memory and its mapping to physical memory blocks. Key features include:

- Management of multiple physical blocks (`phy_blocks`) and their virtual representations (`vir_blocks`)
- Ability to split segments when only a portion is needed
- Tracking of free and used blocks within the segment
- Support for "fused" segments (segments that combine multiple physical blocks)

Sources: [GMLake/include/cuda_vmm_allocator.h:385-646]()

### PhyBlock and VirBlock

- `PhyBlock`: Represents a physical memory block allocated through CUDA memory APIs
- `VirBlock`: Maps a section of virtual memory to a physical block
- The relationship between these blocks enables the stitching mechanism

Sources: [GMLake/include/cuda_vmm_allocator.h:216-382]()

## How Virtual Memory Stitching Works

The virtual memory stitching process in GMLake involves several steps:

```mermaid
sequenceDiagram
    participant App as Application
    participant Allocator as CUDACachingAllocator
    participant VMS as VmmSegment
    participant CUDA as CUDA Memory APIs
    
    App->>Allocator: Request memory allocation (size)
    Allocator->>Allocator: Check for continuous block
    
    alt Continuous block available
        Allocator->>App: Return block
    else Fragmented memory
        Allocator->>VMS: Create VmmSegment
        VMS->>CUDA: Allocate multiple PhyBlocks
        CUDA-->>VMS: Return physical memory handles
        VMS->>CUDA: Reserve virtual address space
        CUDA-->>VMS: Return virtual address pointer
        VMS->>CUDA: Map virtual to physical memory
        CUDA-->>VMS: Mapping complete
        VMS->>Allocator: Return virtual segment
        Allocator->>App: Return virtual contiguous block
    end
    
    Note over App,CUDA: Application can now use memory as if it were contiguous
```

Sources: [GMLake/src/CUDACachingAllocator.cpp:1058-1536](), [GMLake/include/cuda_vmm_allocator.h:385-646]()

### 1. Virtual Address Reservation

When the allocator needs to create a stitched memory block:

1. It allocates multiple physical memory blocks through CUDA
2. It reserves a contiguous region of virtual address space large enough to accommodate all the physical blocks
3. The virtual address space is managed by `VirDevPtr`

Sources: [GMLake/include/cuda_vmm_allocator.h:270-326]()

### 2. Memory Mapping

For each physical block:

1. A `VirBlock` is created that maps a portion of the virtual address space to a physical block
2. The CUDA memory mapping APIs are used to create these mappings
3. Memory access permissions are set to allow read/write operations

Sources: [GMLake/include/cuda_vmm_allocator.h:329-382](), [GMLake/include/cuda_vmm_allocator.h:493-526]()

### 3. Segment Management

The `VmmSegment` manages these mappings and provides:

1. A contiguous virtual memory pointer (`segment_ptr`) that applications can use
2. Tracking of free and used blocks within the segment
3. Ability to split segments when only a portion is needed
4. Support for merging adjacent segments

Sources: [GMLake/include/cuda_vmm_allocator.h:550-629]()

## Memory Allocation and Deallocation

```mermaid
flowchart TB
    subgraph "Memory Allocation Process"
        direction TB
        Request["Memory Allocation Request"]
        Check["Check for Continuous Block"]
        Stitch["Create Stitched Memory"]
        Alloc["Allocate Physical Blocks"]
        Map["Map Virtual Address Space"]
        Return["Return Virtual Block to Application"]
        
        Request --> Check
        Check -->|"Block Found"| Return
        Check -->|"No Continuous Block"| Stitch
        Stitch --> Alloc
        Alloc --> Map
        Map --> Return
    end
    
    subgraph "Memory Deallocation Process"
        direction TB
        Free["Free Request"]
        UpdateBlock["Update Block State"]
        ReleasePhys["Release Physical Blocks"]
        
        Free --> UpdateBlock
        UpdateBlock --> ReleasePhys
    end
```

Sources: [GMLake/src/CUDACachingAllocator.cpp:1058-1591]()

### Allocation Process

The allocation process in GMLake's caching allocator handles virtual memory stitching when needed:

1. The allocator first attempts to find a contiguous free block from existing pools
2. If no suitable block is found, it tries to create a stitched memory block
3. The `realloc_block` and `get_fused_fragmented_blocks` functions are used to create stitched memory

Key code logic is implemented in `malloc` function, which tries different strategies in the following order:
- Try to get a free block from the pool
- Trigger memory callbacks and retry
- Get a fused fragmented block (lowest fragmentation level)
- Reallocate a block
- Release cached blocks and retry allocation
- Try higher fragmentation levels for fused blocks

Sources: [GMLake/src/CUDACachingAllocator.cpp:1058-1536]()

### Deallocation Process

When memory is freed:

1. The block is marked as not allocated
2. If the block uses virtual memory stitching, the physical blocks are not immediately released
3. Instead, they're marked as free and potentially reused for future allocations
4. The `update_block` function handles the deallocation logic for stitched memory

Sources: [GMLake/src/CUDACachingAllocator.cpp:1538-1591](), [GMLake/src/CUDACachingAllocator.cpp:1593-1753]()

## Implementation Details

### VmmSegment Split and Merge

VmmSegment provides methods to split segments and merge adjacent segments:

- `split(size_t keep_size)`: Splits a segment, keeping a specified size and returning the remainder as a new segment
- `remerge(VmmSegment& segment)`: Merges an adjacent segment with the current one

These operations are crucial for efficient memory management, allowing the allocator to adapt to changing memory requirements.

Sources: [GMLake/include/cuda_vmm_allocator.h:550-629]()

### Handling Memory Fragmentation

The caching allocator includes logic to handle memory fragmentation through virtual memory stitching:

1. Fragmentation detection in the allocator
2. Creation of stitched memory blocks
3. Management of fragmentation levels
4. Garbage collection of unused memory blocks

Sources: [GMLake/src/CUDACachingAllocator.cpp:1093-1114]()

## Configuration and Usage

### Environment Variables

GMLake's virtual memory stitching can be configured with environment variables:

| Variable | Purpose | Default |
|----------|---------|---------|
| `vmmDefragment` | Enable/disable virtual memory stitching (1=enable, 0=disable) | 1 |
| `autoGC` | Set garbage collection threshold percentage | 80 |
| `fragLimit` | Set minimum block size for fragmentation handling | 1073741824 (1GB) |
| `reuseLimit` | Maximum number of reuses for a memory block | 10 |
| `defragLevel` | Defragmentation aggressiveness level (0-2) | 0 |

Sources: [GMLake/README.md:46-53]()

### Enabling Virtual Memory Stitching

To use virtual memory stitching, simply set the environment variables before running your PyTorch application:

```bash
export vmmDefragment=1
export autoGC=80
export fragLimit=1073741824
export reuseLimit=10
export defragLevel=0
```

Sources: [GMLake/README.md:46-53]()

## Benefits and Performance Impact

### Improved Memory Utilization

Virtual memory stitching significantly improves memory utilization by reducing fragmentation. According to benchmarks:

- Memory utilization ratio can increase by 5-29%
- Reserved memory consumption can be reduced by up to 17GB
- Fragmentation ratio can be maintained below 10% even with scale-out to multiple GPUs

Sources: [GMLake/README.md:62-66](), [GMLake/README.md:69-72]()

### End-to-End Performance

In end-to-end evaluations:

- GMLake consistently reduces peak memory consumption across model sizes from 1.3B to 20B parameters
- Memory efficiency can exceed 95% for large models (13B and 20B parameters)
- Virtual memory stitching enables higher batch sizes for the same GPU memory capacity

Sources: [GMLake/README.md:80-84]()

## Limitations and Considerations

While virtual memory stitching provides significant memory efficiency benefits, there are some considerations:

1. There may be a small overhead due to the virtual memory mapping process
2. Very small allocations may not benefit from stitching (controlled by `fragLimit`)
3. For optimal performance, appropriate garbage collection settings should be used (`autoGC`)

## Conclusion

Virtual Memory Stitching in GMLake provides an effective solution to GPU memory fragmentation, enabling more efficient training and inference of large AI models. By combining non-contiguous physical memory blocks into a single virtual address space, it significantly improves memory utilization and enables working with larger models and batch sizes on the same hardware.

---

# Page: GMLake Usage and Configuration

# GMLake Usage and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GMLake/README.md](GMLake/README.md)
- [GMLake/docs/GMLake-tutorial.md](GMLake/docs/GMLake-tutorial.md)
- [GMLake/docs/figures/GMLake.png](GMLake/docs/figures/GMLake.png)

</details>



This document provides detailed instructions for using GMLake, the GPU memory defragmentation component of the GLake system. It covers environment variables, integration with PyTorch, and configuration options for optimizing memory usage during large model training and inference. For information about GMLake's architecture and internal mechanisms, see [Virtual Memory Stitching](#2.1).

## Overview of GMLake

GMLake addresses GPU memory fragmentation by enabling virtual memory stitching, a technique that combines non-contiguous memory fragments to create larger usable blocks. This significantly improves memory utilization, particularly for large-scale deep learning models using memory optimization techniques like recomputation, offloading, and distributed training.

### Memory Defragmentation Process

```mermaid
sequenceDiagram
    participant "Application" as App
    participant "GMLake" as GMLake
    participant "CUDA Memory" as CUDA
    
    App->>GMLake: Request memory allocation
    GMLake->>CUDA: Check for contiguous memory block
    alt Sufficient contiguous memory available
        CUDA-->>GMLake: Return contiguous memory block
        GMLake-->>App: Return memory address
    else Fragmented memory
        CUDA-->>GMLake: No sufficient contiguous block available
        GMLake->>GMLake: Identify memory fragments
        GMLake->>GMLake: Apply virtual memory stitching
        GMLake-->>App: Return virtual contiguous address
    end
    
    Note over App,CUDA: Virtual address provides the illusion of contiguous memory
```

Sources: [GMLake/README.md:10-22](), [GMLake/docs/GMLake-tutorial.md:1-18]()

## Configuration via Environment Variables

GMLake is primarily configured through environment variables that control its behavior. These variables determine when and how memory defragmentation occurs.

### Core Environment Variables

```mermaid
flowchart TD
    subgraph "GMLake Configuration"
        vmmDefragment["vmmDefragment
        Enables/disables memory stitching"]
        
        fragLimit["fragment_limit/fragLimit
        Size threshold for stitch operations"]
        
        reuseLimit["reuseLimit
        Limit for reusing stitched blocks"]
        
        defragLevel["defragment_level/defragLevel
        When to perform stitch operations"]
        
        autoGC["auto_gc_limits/autoGC
        Threshold for garbage collection"]
    end
    
    vmmDefragment --> Enable["Enable/disable GMLake"]
    fragLimit --> Size["Block size threshold"]
    reuseLimit --> Reuse["Block reuse policy"]
    defragLevel --> Timing["Stitch timing policy"]
    autoGC --> GC["Garbage collection policy"]
```

Sources: [GMLake/docs/GMLake-tutorial.md:1-17](), [GMLake/README.md:45-53]()

| Environment Variable | Description | Default Value | Acceptable Values |
|---------------------|-------------|---------------|-------------------|
| `vmmDefragment` | Enables or disables GMLake's memory stitch functionality | 1 (enabled) | 0 (disabled), 1 (enabled) |
| `fragment_limit` / `fragLimit` | Size threshold above which memory blocks are considered for stitching | 512MB | Positive integer (bytes) |
| `reuseLimit` | Maximum size ratio for reusing stitched blocks (requestedSize * reuseLimit) | 10 | Positive float |
| `defragment_level` / `defragLevel` | When to perform stitch operations: 0 = whenever possible, 1 = only when out of memory | 0 | 0, 1 |
| `auto_gc_limits` / `autoGC` | Threshold (in GB) for garbage collection of stitched blocks | 1000 | Positive integer |

Sources: [GMLake/docs/GMLake-tutorial.md:1-17](), [GMLake/README.md:45-53]()

### Setting Environment Variables

To configure GMLake for model training, set the appropriate environment variables before launching your training script:

```bash
export vmmDefragment=1
export autoGC=80
export fragLimit=1073741824  # 1GB in bytes
export reuseLimit=10
export defragLevel=0
```

Sources: [GMLake/README.md:45-53]()

## Installation and Integration with PyTorch

GMLake is designed to integrate with PyTorch's memory allocator. Installation involves replacing PyTorch's CUDA memory allocator with GMLake's implementation.

### Installation Process

```mermaid
flowchart LR
    Clone["Clone PyTorch
    Repository"] --> Submodule["Update Submodules"]
    Submodule --> Replace["Replace CUDACachingAllocator.cpp 
    with GMLake version"]
    Replace --> AddHeader["Add cuda_vmm_allocator.h"]
    AddHeader --> UpdateCMake["Update CMakeLists.txt"]
    UpdateCMake --> BuildPyTorch["Build and Install
    Modified PyTorch"]
```

Sources: [GMLake/README.md:24-37]()

Detailed installation steps:

1. Clone the PyTorch repository:
   ```bash
   git clone -b release/2.0 https://github.com/pytorch/pytorch
   cd pytorch
   git submodule sync
   git submodule update --init --recursive
   ```

2. Replace PyTorch's memory allocator with GMLake's implementation:
   ```bash
   cp ~/GMLake/CUDACachingAllocator.cpp ~/pytorch/c10/cuda
   cp ~/GMLake/cuda_vmm_allocator.h ~/pytorch/c10/cuda
   ```

3. Update CMakeLists.txt:
   ```bash
   vim ~/pytorch/c10/cuda/CMakeLists.txt
   # Modify: target_link_libraries(c10_cuda PUBLIC c10 torch::cudart)
   # To: target_link_libraries(c10_cuda PUBLIC c10 torch::cudart caffe2::cuda)
   ```

4. Build and install PyTorch with GMLake:
   ```bash
   TORCH_CUDA_ARCH_LIST="8.0" USE_CUDA=1 python setup.py install
   ```

Alternatively, you can use a pre-built Docker image:
```bash
sudo docker run -td --net=host --ipc=host -e NVIDIA_VISIBLE_DEVICES=all -e NVIDIA_DRIVER_CAPABILITIES=all easydl/glake:v1
```

Sources: [GMLake/README.md:24-43]()

## Usage Examples

### Basic Configuration for Model Training

For a simple training configuration with GMLake enabled:

```bash
# Enable GMLake with basic settings
export vmmDefragment=1
export autoGC=80
export fragLimit=1073741824
export reuseLimit=10
export defragLevel=0

# Run your PyTorch training script
python train.py
```

Sources: [GMLake/README.md:45-53](), [GMLake/docs/GMLake-tutorial.md:42-101]()

### Example: Fine-tuning OPT-1.3B

This example demonstrates using GMLake for fine-tuning the OPT-1.3B model with DeepSpeed:

```mermaid
flowchart TD
    Config["Set GMLake
    Environment Variables"] --> Launch["Launch DeepSpeed
    Training"]
    Launch --> Monitor["Monitor Memory
    Usage and Fragmentation"]
    Monitor --> Compare["Compare with/without
    GMLake Enabled"]
    
    subgraph "Memory Optimization"
        vmmDefrag["vmmDefragment=1"]
        fragLim["fragLimit=268435456"]
        reuse["reuseLimit=10"]
        defrag["defragLevel=0"]
        autoGC["autoGC=10000"]
    end
    
    Config --- Memory Optimization
```

Sources: [GMLake/docs/GMLake-tutorial.md:42-103]()

Example command for running the fine-tuning:

```bash
# Set GMLake environment variables
export vmmDefragment=1
export autoGC=10000
export fragLimit=268435456  # 256MB
export reuseLimit=10
export defragLevel=0

# Run DeepSpeed fine-tuning
bash training_scripts/single_node/finetune.sh 4 160 facebook/opt-1.3b True 1 1 0
```

After running for some time, you can check memory usage and optimization results:

```bash
# View memory usage summary
tail -f output/output_opt-1.3b/training_opt-1.3b_G4_B160_GLAKE-True_L1_R1_O0_GC1000_FL268435456_RL10ori.log
```

The memory utilization (active memory / GPU reserved memory) should improve from around 64% without GMLake to approximately 88% with GMLake enabled.

Sources: [GMLake/docs/GMLake-tutorial.md:42-103]()

## Performance Tuning

### Adjusting Configuration for Different Models

Different model sizes and training configurations require different GMLake settings. The `fragLimit` parameter is particularly important to adjust based on your specific setup.

```mermaid
flowchart TD
    ModelSize["Model Size
    and Complexity"] --> GPUCount["Number of 
    GPUs"]
    GPUCount --> MemOptStrat["Memory Optimization
    Strategies"]
    MemOptStrat --> GMLakeConfig["GMLake Configuration"]
    
    GMLakeConfig --> fragLimitAdj["Adjust fragLimit"]
    GMLakeConfig --> defragLevelSet["Set defragLevel"]
    GMLakeConfig --> autoGCSet["Set autoGC threshold"]
    
    subgraph "Larger Models"
        LM["Increase fragLimit
        for larger models"]
    end
    
    subgraph "Multi-GPU Setups"
        MG["Increase fragLimit
        with more GPUs"]
    end
    
    fragLimitAdj --- LM
    fragLimitAdj --- MG
```

Sources: [GMLake/docs/GMLake-tutorial.md:18-20](), [GMLake/README.md:62-84]()

General guidelines for tuning GMLake:

1. **For larger models (>10B parameters)**:
   - Increase `fragLimit` to reduce the number of stitch operations
   - Example: `export fragLimit=1073741824` (1GB)

2. **For multi-GPU setups**:
   - As GPU count increases, consider increasing `fragLimit` to reduce stitch operations per GPU
   - Maintain `autoGC` at an appropriate level based on available memory

3. **For models with high memory optimization**:
   - When using multiple memory optimization strategies (LoRA, recomputation, offload)
   - Decrease `fragLimit` to optimize memory utilization
   - Example: `export fragLimit=268435456` (256MB)

Sources: [GMLake/docs/GMLake-tutorial.md:18-20](), [GMLake/README.md:62-84]()

### Monitoring and Optimization

To achieve optimal performance, monitor GMLake's behavior through log messages:

1. If you see frequent "fuse" log messages and operations don't stabilize over time, consider increasing the `fragLimit` value.

2. If memory utilization improvement is not as expected, try reducing the `fragLimit` value to increase stitch operations.

3. Monitor memory utilization ratio by examining PyTorch's memory summaries (`torch.cuda.memory_summary()`).

Sources: [GMLake/docs/GMLake-tutorial.md:18-20]()

## Memory Utilization Improvements

GMLake significantly improves memory utilization across various models and training configurations:

| Model | Without GMLake | With GMLake | Improvement |
|-------|----------------|-------------|-------------|
| OPT-1.3B | ~64% utilization | ~88% utilization | +24% |
| OPT-13B | ~70% utilization | ~90-93% utilization | +20-23% |
| Vicuna-13B | ~75% utilization | ~91% utilization | +16% |
| GPT-NeoX-20B | ~72% utilization | ~95% utilization | +23% |

When used with memory-efficient strategies like LoRA, recomputation, and offloading, GMLake consistently reduces memory fragmentation to less than 10%.

Sources: [GMLake/README.md:59-84]()

## Integration with Other GLake Components

GMLake works as part of the broader GLake system and can be used alongside other components:

```mermaid
flowchart TD
    subgraph "GLake System"
        GMLake["GMLake
        Memory Defragmentation"]
        MultiPath["Multi-Path
        IO Acceleration"]
        Dedup["Data Deduplication"]
        KVCache["KV Cache Optimization"]
    end
    
    PyTorch["PyTorch Application"] --> GMLake
    PyTorch --> MultiPath
    PyTorch --> Dedup
    PyTorch --> KVCache
    
    GMLake --> VirtualMemStitch["Virtual Memory
    Stitching"]
    
    LargeModelTraining["Large Model
    Training"] --> PyTorch
    LargeModelInference["Large Model
    Inference"] --> PyTorch
```

For details on other GLake components, refer to:
- [Multi-Path IO Acceleration](#3)
- [Data Deduplication](#4.1)
- [KV Cache Optimization](#4.2)

Sources: [GMLake/README.md:1-22]()

---

# Page: Memory Optimization Performance

# Memory Optimization Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GMLake/README.md](GMLake/README.md)
- [GMLake/docs/figures/GMLake.png](GMLake/docs/figures/GMLake.png)
- [GMLake/docs/figures/scale-neox-20b.png](GMLake/docs/figures/scale-neox-20b.png)
- [GMLake/docs/figures/scale-opt-13b.png](GMLake/docs/figures/scale-opt-13b.png)
- [GMLake/docs/figures/scale-vicuna-13b.png](GMLake/docs/figures/scale-vicuna-13b.png)

</details>



This document presents benchmark results and performance metrics for GMLake's memory optimization techniques. It focuses on quantifying the improvements in memory utilization and fragmentation reduction across different model sizes, training strategies, and hardware configurations. For information about how the memory stitching mechanism works, see [Virtual Memory Stitching](#2.1), and for usage information, see [GMLake Usage and Configuration](#2.2).

## Memory Performance Metrics

To effectively measure memory optimization performance, we use the following key metrics:

- **Memory Utilization Ratio** = Peak Active Memory ÷ Peak Reserved Memory
- **Fragmentation Ratio** = 1 - Utilization Ratio

Where:
- **Active Memory**: The cumulative memory occupied by all active blocks, currently allocated by high-level tensors and utilized within DNN computations
- **Reserved Memory**: The total memory allocation set aside by the framework (PyTorch or GMLake)

These metrics are recorded at their respective peak values during model training or inference. While reserved memory typically stabilizes as the training process runs, active memory fluctuates more substantially due to tensor allocations and deallocations during model execution.

Sources: [GMLake/README.md:59-60]()

## Memory Optimization Across Memory-Efficient Strategies

GMLake's performance was evaluated across various memory-efficient training strategies to assess its adaptability and effectiveness in different scenarios.

```mermaid
flowchart LR
    subgraph "Strategy Codes"
        N["N: No Strategy"]
        R["R: Recomputation"]
        LR["LR: LoRA + Recomputation"]
        RO["RO: Recomputation + Offload"]
        LRO["LRO: LoRA + Recomputation + Offload"]
    end

    subgraph "Evaluation Models"
        OPT1["OPT-1.3B"]
        Vicuna["Vicuna-13B"]
        NeoX["GPT-NeoX-20B"]
    end

    DS["DeepSpeed Zero3"] --> OPT1
    DS --> Vicuna
    DS --> NeoX

    N --> DS
    R --> DS
    LR --> DS
    RO --> DS
    LRO --> DS
```

### Experimental Setup

- **Models**: OPT-1.3B, Vicuna-13B, and GPT-NeoX-20B
- **Framework**: DeepSpeed Zero3 with four NVIDIA A100 (80 GB) GPUs
- **Strategies**:
  - N: No memory-efficient strategy
  - R: Recomputation (gradient checkpointing)
  - LR: LoRA + Recomputation
  - RO: Recomputation + Offload
  - LRO: LoRA + Recomputation + Offload

### Results

| Model | Strategy | PyTorch Utilization | GMLake Utilization | Improvement | Reserved Memory Reduction |
|-------|----------|---------------------|-------------------|-------------|--------------------------|
| OPT-1.3B | LRO | ~70% | ~85% | ~15% | ~4 GB |
| Vicuna-13B | LRO | ~65% | ~85% | ~20% | ~10 GB |
| GPT-NeoX-20B | LRO | ~60% | ~89% | ~29% | ~17 GB |

Key observations:
- More complex memory-efficient strategies (e.g., LRO) tend to introduce more fragmentation in standard PyTorch
- GMLake significantly improves memory utilization across all strategies
- The improvement is more pronounced for larger models and more complex strategies
- Average improvement ranges from approximately 5% to 29% in utilization ratio

Sources: [GMLake/README.md:62-66]()

## Memory Optimization with GPU Scale-Out

This evaluation examines how GMLake's memory optimization performs as the number of GPUs increases, which is crucial for distributed training of large models.

```mermaid
flowchart TD
    subgraph "GPU Scaling Process"
        M["Model Training"] --> Split["Split Model Across GPUs"]
        Split --> AL["Allocate Memory on Each GPU"]
        AL --> Train["Execute Training Process"]
        Train --> Measure["Measure Memory Metrics"]
    end

    subgraph "Test Configuration"
        Models["Models: OPT-13B, Vicuna-13B, GPT-NeoX-20B"]
        GPUs["Hardware: 1-16 NVIDIA A100 GPUs"]
        Strategy["Strategy: LoRA + Recomputation (LR)"]
        Platform["Platform: DeepSpeed"]
    end

    Measure --> Results["Results Analysis"]
    Models --> Split
    GPUs --> Split
    Strategy --> Train
    Platform --> Train
```

### Experimental Setup

- **Models**: OPT-13B, Vicuna-13B, and GPT-NeoX-20B
- **Strategy**: LoRA + Recomputation (LR)
- **Platform**: DeepSpeed
- **Hardware**: Scaling from 1 GPU to 16 GPUs incrementally
- **GPU Type**: NVIDIA A100 (80 GB)

### Results

| Model | GPU Count | PyTorch Utilization | GMLake Utilization | Reserved Memory Reduction |
|-------|-----------|---------------------|-------------------|--------------------------|
| OPT-13B | 4 | ~70% | ~88% | ~12 GB |
| OPT-13B | 8 | ~75% | ~90% | ~8 GB |
| OPT-13B | 16 | ~78% | ~92% | ~5 GB |
| Vicuna-13B | 4 | ~68% | ~85% | ~13 GB |
| GPT-NeoX-20B | 4 | ~67% | ~90% | ~17 GB |

Key observations:
- GMLake consistently maintains a utilization ratio of approximately 90% across different GPU configurations
- For GPT-NeoX-20B, the improvement can be as substantial as 23% in utilization ratio or 17 GB in reserved memory reduction
- The benefits of GMLake remain consistent as the number of GPUs increases, indicating good scalability
- The absolute memory savings per GPU decrease as more GPUs are used, but the utilization improvement remains significant

Sources: [GMLake/README.md:68-72](), [GMLake/docs/figures/scale-opt-13b.png](), [GMLake/docs/figures/scale-neox-20b.png](), [GMLake/docs/figures/scale-vicuna-13b.png]()

## Memory Optimization Across Training Platforms

GMLake was evaluated across multiple distributed training frameworks to ensure its optimization benefits are framework-agnostic.

```mermaid
flowchart LR
    subgraph "Training Platforms"
        DS["DeepSpeed"]
        FSDP["FSDP (PyTorch)"]
        ColossalAI["Colossal-AI"]
    end
    
    subgraph "Models"
        OPT["OPT-13B"]
        GLM["GLM-10B"]
        GPT2["GPT-2"]
    end
    
    GMLake["GMLake Memory Manager"] --> DS
    GMLake --> FSDP
    GMLake --> ColossalAI
    
    DS --> OPT
    FSDP --> GLM
    ColossalAI --> GPT2
    
    VMS["Virtual Memory Stitching"] --> GMLake
    optimizer["Memory Optimizers (LoRA + Recomputation)"] --> DS
    optimizer --> FSDP
    optimizer --> ColossalAI
```

### Experimental Setup

- **Platforms**: DeepSpeed, FSDP (PyTorch), Colossal-AI
- **Models**: OPT-13B (DeepSpeed), GLM-10B (FSDP), GPT-2 (Colossal-AI)
- **Strategy**: LoRA + Recomputation
- **Hardware**: Four NVIDIA A100 (80 GB) GPUs

### Results

| Platform | Model | PyTorch Utilization | GMLake Utilization | Reserved Memory Reduction |
|----------|-------|---------------------|-------------------|--------------------------|
| DeepSpeed | OPT-13B | ~70% | ~90% | ~25 GB |
| FSDP | GLM-10B | ~75% | ~90% | ~15 GB |
| Colossal-AI | GPT-2 | ~80% | ~90% | ~7 GB |

Key observations:
- GMLake demonstrates consistent improvements across all evaluated platforms
- Reduction in fragmentation ranges from approximately 10% to 30%
- Reserved memory reduction ranges from 7 GB to 25 GB
- The results confirm GMLake's high adaptability to different optimized training platforms

Sources: [GMLake/README.md:74-78]()

## End-to-End Training Performance

To evaluate real-world performance benefits, end-to-end fine-tuning experiments were conducted comparing GMLake to the standard PyTorch caching allocator.

```mermaid
flowchart TD
    subgraph "Training Process Comparison"
        direction LR
        subgraph PyTorch["PyTorch Memory Management"]
            PTalloc["PyTorch Caching Allocator"]
            PTfrag["Memory Fragmentation"]
            PTwaste["Wasted Memory"]
        end
        
        subgraph GMLake["GMLake Memory Management"]
            VMS["Virtual Memory Stitching"]
            Defrag["Fragment Recombination"]
            MemPool["Optimized Memory Pool"]
        end
    end
    
    Model["LLM Model (1.3B - 20B parameters)"] --> PyTorch
    Model --> GMLake
    
    PyTorch -- "High Fragmentation" --> Results["Training Results"]
    GMLake -- "Low Fragmentation" --> Results
    
    Batch["Batch Size Variation"] --> PyTorch
    Batch --> GMLake
    
    Opts["Optimization Techniques\n(LoRA, Recomputation, Zero3)"] --> PyTorch
    Opts --> GMLake
```

### Experimental Setup

- **Comparison**: GMLake vs. PyTorch caching allocator
- **Task**: End-to-end fine-tuning of LLMs
- **Models**: OPT-1.3B, OPT-13B, GPT-NeoX-20B
- **Hardware**: Four NVIDIA A100 GPUs
- **Optimizations**: LoRA, Recomputation, Zero3 (enabled for both frameworks)
- **Variable**: Batch size

### Results

| Model | Batch Size | PyTorch Utilization | GMLake Utilization | Peak Memory Reduction |
|-------|------------|---------------------|-------------------|----------------------|
| OPT-1.3B | 8 | ~80% | ~88% | ~8% |
| OPT-1.3B | 16 | ~78% | ~90% | ~12% |
| OPT-13B | 8 | ~70% | ~95% | ~25% |
| GPT-NeoX-20B | 8 | ~65% | ~95% | ~30% |

Key observations:
- GMLake consistently demonstrates substantial reduction in peak memory consumption across all model sizes
- Memory usage efficiency increases with model size, exceeding 95% for the 13B and 20B parameter models
- The memory optimization benefits are maintained across different batch sizes
- Larger models show more significant improvements, indicating GMLake's particular effectiveness for very large models

Sources: [GMLake/README.md:80-84]()

## Memory Optimization Impact on Batch Size

One of the key practical benefits of improved memory efficiency is the ability to use larger batch sizes during training, which can improve convergence and training efficiency.

```mermaid
flowchart LR
    subgraph "Memory Reclamation Process"
        Frag["Fragmented Memory"] --> VMS["Virtual Memory Stitching"]
        VMS --> Reclaimed["Reclaimed Memory Space"]
        Reclaimed --> Batch["Increased Batch Size"]
    end
    
    subgraph "Training Benefits"
        Batch --> Convergence["Faster Convergence"]
        Batch --> Throughput["Higher Training Throughput"]
        Batch --> Efficiency["Better GPU Utilization"]
    end
```

### Experimental Results

GMLake's memory optimization allows for increasing batch sizes by approximately:
- 20-30% for OPT-1.3B models
- 15-25% for OPT-13B models 
- 10-20% for GPT-NeoX-20B models

This batch size increase directly translates to better hardware utilization and potentially faster training convergence.

Sources: [GMLake/README.md:80-84]()

## Summary of Performance Improvements

GMLake's memory optimization techniques consistently deliver significant improvements across different scenarios:

| Scenario | Utilization Improvement | Memory Reduction | Key Benefit |
|----------|-------------------------|------------------|-------------|
| Memory-Efficient Strategies | 5-29% | 4-17 GB | Better compatibility with memory optimization techniques |
| GPU Scale-Out | 12-23% | 5-17 GB | Consistent performance with increasing GPU count |
| Various Platforms | 10-30% | 7-25 GB | Framework-agnostic optimization |
| End-to-End Training | 8-30% | Varies by model size | Practical benefits in real training scenarios |

The performance results demonstrate that GMLake effectively addresses GPU memory fragmentation across:
- Different model sizes (1.3B to 20B parameters)
- Various memory-efficient strategies (recomputation, LoRA, offload)
- Multiple training frameworks (DeepSpeed, FSDP, Colossal-AI)
- Different GPU configurations (1-16 GPUs)

For most large-scale training scenarios, GMLake can maintain memory utilization above 90%, significantly reducing wasted GPU memory and enabling more efficient training of large models.

Sources: [GMLake/README.md:59-84]()

---

# Page: Multi-Path: IO Acceleration

# Multi-Path: IO Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MultiPath/README.md](MultiPath/README.md)
- [README.md](README.md)
- [docs/figures/glake_arch_en.png](docs/figures/glake_arch_en.png)
- [docs/figures/gmlake-wechat.jpg](docs/figures/gmlake-wechat.jpg)
- [docs/figures/multi_path_view.png](docs/figures/multi_path_view.png)

</details>



Multi-Path is a component of GLake that addresses the CPU-GPU IO transmission bottleneck by utilizing multiple data transfer paths simultaneously. It exploits the high-bandwidth NVLink connections between GPUs and multiple PCIe paths to achieve significantly higher IO throughput than traditional direct PCIe transfers.

## Problem Statement: The IO Transmission Wall

In modern AI workloads, especially large model training and inference, GPU computing power has increased dramatically. However, the bandwidth of PCIe connections between CPU and GPU (~24GB/s for PCIe gen4) hasn't kept pace, creating an "IO transmission wall" that limits overall system performance.

When large amounts of data need to be moved between CPU memory and GPU memory, this limited bandwidth becomes a major bottleneck that can't be solved through computational optimizations alone.

Sources: [MultiPath/README.md:1-2](), [README.md:15-17](), [README.md:25-26]()

## Multi-Path Architecture

Multi-Path works by identifying and utilizing alternative data transfer paths beyond the direct PCIe connection. It recognizes that:

1. GPU-to-GPU NVLink connections offer significantly higher bandwidth than PCIe
2. Multiple PCIe paths may exist in multi-GPU systems
3. These paths can be used in parallel to maximize throughput

### System Architecture Diagram

```mermaid
flowchart TD
    subgraph "CPU Memory"
        CPUMem["Host Memory"]
    end

    subgraph "Multi-Path System"
        Hook["CUDA API Hooks"]
        Controller["Path Controller"]
        Scheduler["Path Scheduler"]
        GDR["GDR Integration"]
    end

    subgraph "GPU Interconnect"
        PCIe["PCIe Connections"]
        NVLink["NVLink Mesh"]
    end

    subgraph "GPU Memory"
        GPU0["GPU 0 Memory"]
        GPU1["GPU 1 Memory"]
        GPU2["GPU 2 Memory"]
        GPUn["GPU n Memory"]
    end

    CPUMem <--> Hook
    Hook <--> Controller
    Controller <--> Scheduler
    Controller <--> GDR
    Scheduler <--> PCIe
    Scheduler <--> NVLink
    PCIe <--> GPU0
    PCIe <--> GPU1
    PCIe <--> GPU2
    PCIe <--> GPUn
    NVLink <--> GPU0
    NVLink <--> GPU1
    NVLink <--> GPU2
    NVLink <--> GPUn
```

Sources: [README.md:61-65](), [MultiPath/README.md:4-5]()

### Data Path Selection

Multi-Path optimizes data transfers by selecting the most efficient combination of paths:

```mermaid
flowchart LR
    subgraph "Host"
        CPU[("CPU Memory")]
    end

    subgraph "Multi-Path Transfer Options"
        P1["Direct PCIe Path"]
        P2["NVLink Indirect Path"]
    end

    subgraph "GPUs"
        GPU0[("Target GPU")]
        GPU1[("Intermediate GPU")]
    end

    CPU -->|"Path 1"| P1
    P1 -->|"PCIe Direct"| GPU0
    
    CPU -->|"Path 2"| P2
    P2 -->|"PCIe to intermediate"| GPU1
    GPU1 -->|"NVLink (high bandwidth)"| GPU0
```

Sources: [README.md:61-65]()

In the diagram above, data traveling from CPU to the target GPU can take either:
- Direct path (Path 1): CPU → PCIe → Target GPU
- Indirect path (Path 2): CPU → PCIe → Intermediate GPU → NVLink → Target GPU

The indirect path may be faster when NVLink bandwidth substantially exceeds PCIe bandwidth.

## Implementation Details

Multi-Path is implemented by intercepting CUDA driver API calls that perform memory transfers. It dynamically replaces standard transfer operations with optimized multi-path transfers without requiring any code changes.

### CUDA API Hooks

Multi-Path intercepts key CUDA API functions related to memory transfer, including:
- `cuMemcpyHtoDAsync`
- `cuMemcpyDtoHAsync`
- And other memory transfer functions

By hooking these functions, Multi-Path can transparently redirect data transfers through optimal paths.

Sources: [MultiPath/README.md:18-18]()

### GDR Integration

Multi-Path integrates with NVIDIA's GPUDirect RDMA (GDR) technology to further optimize data transfers. GDR allows direct access to GPU memory from third-party devices, eliminating the need for CPU-side buffering.

Sources: [MultiPath/README.md:10-14]()

## Installation and Configuration

### Build Instructions

To build Multi-Path with GDR support:

```bash
cd src
wget https://github.com/NVIDIA/gdrcopy/archive/refs/tags/v2.4.tar.gz
tar xvzf v2.4.tar.gz
cd gdrcopy-2.4/src; make
cd -; make
```

Sources: [MultiPath/README.md:8-15]()

### Configuration Options

Multi-Path can be enabled using the following environment variable:

| Environment Variable | Value | Description |
|----------------------|-------|-------------|
| GLAKE_MULTI_PATH     | 1     | Enables Multi-Path IO acceleration |

Sources: [MultiPath/README.md:18-18]()

## Usage and Performance

Using Multi-Path requires no code changes to your application. Simply set the environment variable `GLAKE_MULTI_PATH=1` before running your application, and Multi-Path will automatically optimize data transfers.

### Performance Benefits

Multi-Path can dramatically improve data transfer rates between CPU and GPU:

| Direction      | Standard PCIe (Gen4) | With Multi-Path | Improvement |
|----------------|----------------------|-----------------|-------------|
| Host to Device | ~24 GB/s             | ~83.1 GB/s      | ~3.5x       |
| Device to Host | ~24 GB/s             | ~71.2 GB/s      | ~3x         |

These benchmarks were measured on a node with 8 NVIDIA A100 (80GB) GPUs connected via NVLink and four PCIe paths.

Sources: [MultiPath/README.md:26-27](), [README.md:48]()

### Benchmarking

To run the Multi-Path benchmark:

```bash
cd test
sudo make bench
```

Sources: [MultiPath/README.md:22-24]()

## Integration with GLake

Multi-Path is one of the core components of GLake, complementing other optimizations like memory defragmentation ([GMLake](#2)) and data deduplication ([Data Deduplication](#4.1)).

```mermaid
flowchart TD
    subgraph "GLake Core Optimizations"
        GMLake["GMLake: Memory Defragmentation"]
        MultiPath["Multi-Path: IO Acceleration"]
        Dedup["Data Deduplication"]
        KVCache["KV Cache Optimization"]
    end

    subgraph "System Integration"
        PyTorch["PyTorch Integration"]
        Apps["AI Applications"]
    end

    subgraph "Hardware Resources"
        CPU["CPU"]
        PCIe["PCIe Bus"]
        NVLink["NVLink"]
        GPUs["NVIDIA GPUs"]
    end

    Apps --> PyTorch
    PyTorch --> GMLake
    PyTorch --> MultiPath
    PyTorch --> Dedup
    PyTorch --> KVCache
    
    GMLake --> GPUs
    MultiPath --> PCIe
    MultiPath --> NVLink
    MultiPath --> CPU
    MultiPath --> GPUs
    Dedup --> GPUs
    KVCache --> GPUs
```

Sources: [README.md:15-22](), [README.md:40-44]()

## Use Cases and Applications

Multi-Path provides the most significant benefits in scenarios where CPU-GPU data transfer is a bottleneck:

1. **Large Model Training**: When loading large datasets from CPU memory to GPU
2. **Distributed Training**: When communicating between multiple GPUs through CPU memory
3. **Inference with Large Inputs/Outputs**: When processing large inputs or generating large outputs
4. **Data Pre-processing**: When CPU processing is required before GPU computation

Sources: [README.md:15-20]()

## Limitations and Future Work

While Multi-Path significantly improves IO performance, it works best in systems with:

1. Multiple GPUs connected via NVLink
2. Multiple PCIe paths between CPU and GPU

The effectiveness of Multi-Path depends on the hardware topology and the specific data transfer patterns of the application.

Sources: [MultiPath/README.md:4-5](), [MultiPath/README.md:26-27]()

## Conclusion

Multi-Path: IO Acceleration addresses one of the fundamental bottlenecks in GPU computing - the limited bandwidth between CPU and GPU. By leveraging alternative data paths through NVLink and multiple PCIe connections, it can achieve significant performance improvements without requiring application code changes.

This transparent optimization can boost IO throughput by 3-12x, unlocking the full potential of GPU computing for data-intensive AI workloads.

Sources: [README.md:40-42]()

---

# Page: Multi-Path Architecture

# Multi-Path Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MultiPath/src/gmm_client.h](MultiPath/src/gmm_client.h)
- [MultiPath/src/gmm_client_impl.cpp](MultiPath/src/gmm_client_impl.cpp)
- [docs/figures/cpu_gpu_bw.png](docs/figures/cpu_gpu_bw.png)

</details>



## Purpose and Overview

The Multi-Path architecture is GLake's I/O acceleration component designed to optimize data transfers between CPU and GPU memory by utilizing multiple data transfer paths simultaneously. This system addresses the I/O transmission bottleneck commonly encountered in AI workloads, especially for large model training and inference.

Unlike traditional approaches that rely solely on direct PCIe connections between CPU and GPU, Multi-Path intelligently leverages alternative paths - such as indirect routes through other GPUs via high-bandwidth NVLink connections - to maximize throughput and reduce latency.

For usage instructions and configuration options, see [Multi-Path Usage and Configuration](#3.2), and for specific integration with GPU Direct RDMA, see [GDR Integration](#3.3).

Sources: [MultiPath/src/gmm_client.h:1-21]()

## Architecture Overview

The Multi-Path system employs a client-server architecture with three main components:

1. **Client**: Interfaces with user applications
2. **Admin**: Manages path selection and orchestrates data transfers
3. **Workers**: Execute data transfers on specific devices

```mermaid
flowchart TB
    subgraph "Client Application"
        APP["User Application"]
        CLIENT["Multi-Path Client (gmm_client_ctx)"]
    end
    
    subgraph "Multi-Path System"
        ADMIN["Admin Thread"]
        WORKERS["Worker Threads"]
        CONFIG["Shared Configuration (config_shm)"]
    end
    
    subgraph "Hardware"
        GPU1["GPU 1"]
        GPU2["GPU 2"]
        GPU3["GPU 3"]
        CPU["CPU Memory"]
    end
    
    APP --> CLIENT
    CLIENT -- "Path Query" --> ADMIN
    CLIENT -- "Data Transfer Requests" --> WORKERS
    ADMIN -- "Path Selection" --> CONFIG
    WORKERS -- "Read/Write Config" --> CONFIG
    
    WORKERS -- "Transfer Execution" --> GPU1
    WORKERS -- "Transfer Execution" --> GPU2
    WORKERS -- "Transfer Execution" --> GPU3
    WORKERS -- "Transfer Execution" --> CPU
    
    GPU1 -- "NVLink" --> GPU2
    GPU1 -- "NVLink" --> GPU3
    GPU2 -- "NVLink" --> GPU3
    GPU1 -- "PCIe" --> CPU
    GPU2 -- "PCIe" --> CPU
    GPU3 -- "PCIe" --> CPU
```

Sources: [MultiPath/src/gmm_client_impl.cpp:146-322](), [MultiPath/src/gmm_client.h:145-146]()

## Communication Protocol

Multi-Path uses Unix domain sockets for IPC (Inter-Process Communication) between clients, the admin, and worker threads. The system employs several communication patterns:

1. **Connection Establishment**: Client connects to admin and worker threads
2. **Path Query**: Client requests optimal transfer paths from admin
3. **Data Transfer**: Client sends transfer requests to workers
4. **Synchronization**: CUDA events are used for cross-process synchronization

```mermaid
sequenceDiagram
    participant App as Application
    participant Client as gmm_client_ctx
    participant Admin as Admin Thread
    participant Worker as Worker Thread
    participant GPU as GPU Memory
    
    App->>Client: Request data transfer
    Client->>Admin: Path query request
    Admin->>Client: Return optimal paths
    
    Client->>Client: Split data based on path weights
    
    loop For each path
        Client->>Worker: Send transfer request
        Worker->>GPU: Execute transfer
        Worker->>Client: Return completion status
    end
    
    Client->>App: Transfer complete
```

Sources: [MultiPath/src/gmm_client_impl.cpp:247-304](), [MultiPath/src/gmm_client_impl.cpp:461-466]()

## Path Selection and Data Splitting

### Path Selection

The admin thread determines optimal paths based on:

1. **Link Bandwidth**: Preferring high-bandwidth connections (e.g., NVLink over PCIe)
2. **Current Workload**: Balancing across available resources
3. **Hardware Topology**: Utilizing the most efficient routes given the hardware setup

### Data Splitting Algorithm

Once paths are selected, data is split across these paths proportionally to their bandwidth:

```mermaid
flowchart LR
    DATA["Original Data Buffer"]
    
    subgraph "Split Logic"
        WEIGHT["Calculate Path Weights"]
        SPLIT["Split Data Based on Weights"]
        ASSIGN["Assign Ranges to Workers"]
    end
    
    subgraph "Paths"
        PATH1["Path 1 (High BW)"]
        PATH2["Path 2 (Medium BW)"]
        PATH3["Path 3 (Low BW)"]
    end
    
    DATA --> WEIGHT
    WEIGHT --> SPLIT
    SPLIT --> ASSIGN
    
    ASSIGN --> PATH1
    ASSIGN --> PATH2
    ASSIGN --> PATH3
    
    PATH1 -- "60% of data" --> DEST1["Destination"]
    PATH2 -- "30% of data" --> DEST2["Destination"]
    PATH3 -- "10% of data" --> DEST3["Destination"]
```

The splitting algorithm distributes data based on the relative bandwidth of each path, ensuring that higher bandwidth paths handle more data:

1. Calculate total weight of all paths
2. Assign portions of data to each path proportional to its weight
3. Split from the end of the buffer to accommodate granularity requirements

Sources: [MultiPath/src/gmm_client_impl.cpp:55-145]()

## Key Components

### Client (gmm_client_ctx)

The `gmm_client_ctx` class is the primary interface for applications to interact with the Multi-Path system:

| Method | Description |
|--------|-------------|
| `htod_async` | Host to Device transfer |
| `dtoh_async` | Device to Host transfer |
| `dtod_async` | Device to Device transfer |
| `scatter` | Distribute data across multiple devices |
| `gather` | Collect distributed data to a target location |

Sources: [MultiPath/src/gmm_client.h:145-163](), [MultiPath/src/gmm_client.h:207-216]()

### Data Transfer Process

The data transfer process involves several steps:

1. **Path Query**: Client asks admin for optimal paths
2. **Data Splitting**: Data is divided based on path bandwidth
3. **Transfer Request**: Split requests are sent to appropriate workers
4. **Synchronization**: CUDA events coordinate the transfers
5. **Completion**: Results are gathered and returned to the client

```mermaid
flowchart TD
    START["Start Transfer"]
    QUERY["Query Admin for Paths"]
    SPLIT["Split Data by Path Weights"]
    PREEVT["Record Pre-Event"]
    
    subgraph "Parallel Transfers"
        PATH1["Send to Worker 1"]
        PATH2["Send to Worker 2"]
        PATH3["Send to Worker n"]
    end
    
    WAIT["Wait for Completion Events"]
    FINISH["Complete Transfer"]
    
    START --> QUERY
    QUERY --> SPLIT
    SPLIT --> PREEVT
    PREEVT --> PATH1
    PREEVT --> PATH2
    PREEVT --> PATH3
    PATH1 --> WAIT
    PATH2 --> WAIT
    PATH3 --> WAIT
    WAIT --> FINISH
```

Sources: [MultiPath/src/gmm_client_impl.cpp:472-682]()

## Memory Management Integration

Multi-Path integrates with GLake's memory management systems:

1. **Shared Memory**: Host memory is mapped for cross-process access
2. **Device Memory**: CUDA memory is managed for efficient access
3. **GDR Support**: GPU Direct RDMA for optimized small transfers

This integration enables optimized data transfers with minimal overhead.

Sources: [MultiPath/src/gmm_client_impl.cpp:758-849](), [MultiPath/src/gmm_client_impl.cpp:1194-1256]()

## Optimizations and Special Features

### Scatter-Gather Operations

The Multi-Path system supports scatter-gather operations for more complex data movement patterns:

1. **Scatter**: Distributes a buffer across multiple devices or memory regions
2. **Gather**: Collects distributed data back to a single location

These operations are particularly useful for optimizing memory access patterns in distributed training scenarios.

Sources: [MultiPath/src/gmm_client.h:171-205](), [MultiPath/src/gmm_client_impl.cpp:884-1010]()

### Asynchronous Operation

Multi-Path supports both synchronous and asynchronous operations:

1. **Synchronous**: Blocks until transfer completes
2. **Asynchronous**: Returns immediately and uses CUDA events for synchronization

Asynchronous transfers integrate with CUDA streams for efficient pipelining.

Sources: [MultiPath/src/gmm_client_impl.cpp:657-670](), [MultiPath/src/gmm_client.h:252-275]()

## Implementation Details

### Client-Server Communication

The Multi-Path architecture establishes connections between clients and the admin/worker components through Unix domain sockets:

```mermaid
flowchart TD
    CLIENT["gmm_client_ctx"]
    
    subgraph "Admin Connection"
        ADMIN_SOCKET["Admin Socket (gmm_admin_socket)"]
        ADMIN_THREAD["Admin Thread"]
    end
    
    subgraph "Worker Connections"
        WORKER_SOCKET0["Worker Socket (GPU 0)"]
        WORKER_SOCKET1["Worker Socket (GPU 1)"]
        WORKER_SOCKETN["Worker Socket (GPU n)"]
        
        WORKER0["Worker Thread (GPU 0)"]
        WORKER1["Worker Thread (GPU 1)"]
        WORKERN["Worker Thread (GPU n)"]
    end
    
    CLIENT -- "connect()" --> ADMIN_SOCKET
    ADMIN_SOCKET -- "accept()" --> ADMIN_THREAD
    
    CLIENT -- "connect()" --> WORKER_SOCKET0
    CLIENT -- "connect()" --> WORKER_SOCKET1
    CLIENT -- "connect()" --> WORKER_SOCKETN
    
    WORKER_SOCKET0 -- "accept()" --> WORKER0
    WORKER_SOCKET1 -- "accept()" --> WORKER1
    WORKER_SOCKETN -- "accept()" --> WORKERN
```

Sources: [MultiPath/src/gmm_client_impl.cpp:247-322](), [MultiPath/src/gmm_client_impl.cpp:400-438]()

### Cross-Process Synchronization

Multi-Path uses CUDA events and IPC handles for cross-process synchronization:

1. **Event Creation**: The worker creates CUDA events
2. **IPC Sharing**: Events are shared via IPC handles
3. **Synchronization**: The client waits on these events

This mechanism allows efficient synchronization across process boundaries.

Sources: [MultiPath/src/gmm_client_impl.cpp:376-396](), [MultiPath/src/gmm_client_impl.cpp:589-640]()

## Performance Considerations

The Multi-Path architecture optimizes performance in several ways:

1. **Path Selection**: Chooses optimal paths based on bandwidth
2. **Weighted Splitting**: Distributes data proportionally to path bandwidth
3. **Parallel Execution**: Transfers data in parallel
4. **Adaptive Behavior**: Adjusts to hardware topology and current load

These optimizations result in significant performance improvements for large data transfers.

Sources: [MultiPath/src/gmm_client_impl.cpp:76-106](), [MultiPath/src/gmm_client.h:278-291]()

## Example Data Transfer Flow

Below is a detailed flow of an H2D (Host to Device) transfer using Multi-Path:

```mermaid
sequenceDiagram
    participant App as Application
    participant Client as gmm_client_ctx
    participant Admin as Admin Thread
    participant Worker1 as Worker Thread 1
    participant Worker2 as Worker Thread 2
    participant GPU as GPU Memory
    
    App->>Client: htod_async(tgt_addr, host_addr, bytes, stream)
    Client->>Admin: Send GMM_OP_PATH_QUERY request
    Admin->>Client: Return path information
    
    Client->>Client: Split data using gmm_split_data()
    Client->>Client: Record pre-event on stream
    
    par Path 1
        Client->>Worker1: Send transfer request
        Worker1->>GPU: Execute transfer
        Worker1->>Worker1: Record completion event
        Worker1->>Client: Send response
    and Path 2
        Client->>Worker2: Send transfer request
        Worker2->>GPU: Execute transfer
        Worker2->>Worker2: Record completion event
        Worker2->>Client: Send response
    end
    
    Client->>Client: Stream wait on worker events
    Client->>Client: Record post-event
    Client->>App: Return control
```

Sources: [MultiPath/src/gmm_client_impl.cpp:472-682](), [MultiPath/src/gmm_client_impl.cpp:902-936]()

## Integration with GLake

The Multi-Path architecture integrates with other GLake components:

1. **GMLake**: For memory defragmentation
2. **Data Deduplication**: For memory sharing
3. **KV Cache Optimization**: For LLM inference

This integration creates a comprehensive solution for GPU memory and I/O optimization.

Sources: [MultiPath/src/gmm_client.h:3-19]()

---

# Page: Multi-Path Usage and Configuration

# Multi-Path Usage and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MultiPath/README.md](MultiPath/README.md)
- [MultiPath/src/gmm_client.h](MultiPath/src/gmm_client.h)

</details>



This document details how to configure and use the Multi-Path IO acceleration system in GLake. Multi-Path significantly improves CPU-GPU data transfer speeds by utilizing multiple transfer paths, including both PCIe and NVLink connections between GPUs. For information about the Multi-Path architecture and internal design, see [Multi-Path Architecture](#3.1).

## Introduction to Multi-Path

Multi-Path addresses the IO bottleneck that exists in GPU computing due to limited PCIe bandwidth (~24GB/s for PCIe gen4). By leveraging multiple transfer paths—including indirect paths through other GPUs via NVLink—Multi-Path can achieve substantially higher effective bandwidth for data transfers.

```mermaid
flowchart LR
    subgraph "CPU Memory"
        CPU_Mem["Host Memory"]
    end
    
    subgraph "Transfer Paths"
        PCIe["Direct PCIe Path"]
        Indirect["Indirect NVLink Path"]
    end
    
    subgraph "GPU Memory"
        GPU0["GPU 0 Memory"]
        GPU1["GPU 1 Memory"]
    end
    
    CPU_Mem --> PCIe --> GPU0
    CPU_Mem --> Indirect --> GPU1
    GPU1 <--> |"NVLink"| GPU0
```

Sources: [MultiPath/README.md:1-5]()

## Enabling Multi-Path

Multi-Path works by intercepting CUDA driver API calls (such as `cuMemcpyHtoDAsync`), so you don't need to modify your existing CUDA code. To enable Multi-Path, set the `GLAKE_MULTI_PATH` environment variable:

```bash
export GLAKE_MULTI_PATH=1
```

Multi-Path will then automatically optimize data transfers that exceed a minimum size threshold (configurable via environment variables).

Sources: [MultiPath/README.md:17-18]()

## Configuration Parameters

Multi-Path behavior can be customized through several environment variables:

| Environment Variable | Description | Default Value | Example |
|---------------------|-------------|---------------|---------|
| `GLAKE_MULTI_PATH` | Enables or disables Multi-Path | 0 | `GLAKE_MULTI_PATH=1` |
| `GMM_MP_OFF` | Temporarily disables Multi-Path | 0 | `GMM_MP_OFF=1` |
| `GMM_MP_MIN_SIZE` | Minimum transfer size for Multi-Path activation | 1MB | `GMM_MP_MIN_SIZE=2097152` |
| `GMM_GDR_MAX_SIZE` | Maximum size for GDR transfers | 64KB | `GMM_GDR_MAX_SIZE=131072` |
| `GMM_DEBUG` | Enables debug logging | 0 | `GMM_DEBUG=1` |

The Multi-Path system checks these configuration parameters to determine when to engage the optimized transfer paths:

```mermaid
flowchart TD
    Start["Data Transfer Request"] --> CheckEnabled{"GLAKE_MULTI_PATH=1?"}
    CheckEnabled -->|"No"| StandardPath["Use Standard CUDA Transfer"]
    CheckEnabled -->|"Yes"| CheckDisabled{"GMM_MP_OFF=1?"}
    CheckDisabled -->|"Yes"| StandardPath
    CheckDisabled -->|"No"| CheckSize{"Transfer Size >= GMM_MP_MIN_SIZE?"}
    CheckSize -->|"No"| StandardPath
    CheckSize -->|"Yes"| MultiPath["Use Multi-Path Transfer"]
    
    StandardPath --> End["Complete Transfer"]
    MultiPath --> End
```

Sources: [MultiPath/src/gmm_client.h:278-285]()

## GDR Integration

For small transfers (≤64KB by default) with pinned host memory, Multi-Path can utilize GPU Direct RDMA (GDR) to achieve lower latency. The system automatically determines when to use GDR based on:

1. Whether the transfer size is below the configured GDR maximum size
2. Whether the host memory is pinned
3. Whether the proper GDR support is available

```mermaid
flowchart TD
    Start["Small Transfer Request"] --> CheckGDR{"GDR Support Available?"}
    CheckGDR -->|"No"| StandardPath["Use Standard Transfer"]
    CheckGDR -->|"Yes"| CheckSize{"Size <= GMM_GDR_MAX_SIZE?"}
    CheckSize -->|"No"| StandardPath
    CheckSize -->|"Yes"| CheckPinned{"Is Host Memory Pinned?"}
    CheckPinned -->|"No"| StandardPath
    CheckPinned -->|"Yes"| GDRPath["Use GDR Transfer Path"]
    
    StandardPath --> End["Complete Transfer"]
    GDRPath --> End
```

Sources: [MultiPath/src/gmm_client.h:294-304]()

## Path Selection Logic

Multi-Path implements automatic path selection logic to determine the optimal transfer route based on available hardware connections and transfer characteristics:

```mermaid
sequenceDiagram
    participant App as Application
    participant MP as Multi-Path Client
    participant PCIe as PCIe Direct Path
    participant NVLink as NVLink Path
    
    App->>MP: Request data transfer
    MP->>MP: Check transfer size and configuration
    
    alt Transfer size < minimum threshold
        MP->>PCIe: Use standard CUDA transfer
        PCIe->>App: Transfer complete
    else Transfer size >= minimum threshold
        MP->>MP: Determine optimal path(s)
        MP->>PCIe: Transfer portion via PCIe
        MP->>NVLink: Transfer portion via NVLink
        PCIe-->>App: PCIe portion complete
        NVLink-->>App: NVLink portion complete
        MP->>App: All transfers complete
    end
```

The `mp_ok` method in the client class determines whether a transfer should use Multi-Path based on size and configuration:

```cpp
bool mp_ok(size_t bytes) {
    char *tmp_ = getenv("GMM_MP_OFF");  // client may set GMM_MP_OFF=1 to temp disable MP
    return (config_shm && (bytes >= config_shm->min_mp_size) && 
            ((tmp_ ? atoi(tmp_) : 0) == 0)) ? true : false;
}
```

Sources: [MultiPath/src/gmm_client.h:278-291]()

## Code Integration

Multi-Path is designed to work transparently with existing CUDA code. Here's how it integrates with common CUDA operations:

### Host to Device Transfers

For transfers from CPU to GPU memory:

```mermaid
flowchart LR
    subgraph "Code Integration"
        CUDA_API["cuMemcpyHtoDAsync()"]
        MP_Hook["Multi-Path Hook"]
        MP_Client["gmm_client_ctx::htod_async()"]
    end
    
    CUDA_API --> MP_Hook
    MP_Hook --> MP_Client
    MP_Client --> Transfer["Optimized Transfer"]
```

Sources: [MultiPath/src/gmm_client.h:152-158]()

### Device to Host Transfers

Similarly, for GPU to CPU transfers:

```mermaid
flowchart LR
    subgraph "Code Integration"
        CUDA_API["cuMemcpyDtoHAsync()"]
        MP_Hook["Multi-Path Hook"]
        MP_Client["gmm_client_ctx::dtoh_async()"]
    end
    
    CUDA_API --> MP_Hook
    MP_Hook --> MP_Client
    MP_Client --> Transfer["Optimized Transfer"]
```

Sources: [MultiPath/src/gmm_client.h:160-163](), [MultiPath/src/gmm_client.h:207-208]()

## Advanced Features

### Scatter-Gather Operations

Multi-Path supports scatter-gather operations to optimize data distribution across multiple GPUs:

```mermaid
flowchart TD
    subgraph "Scatter-Gather Operations"
        Scatter["scatter()"] --> SG_Info["insert_sg_info()"]
        Gather["gather()"] --> Find_SG["find_sg_info()"]
    end
    
    subgraph "GPU Memory Management"
        SG_Info --> Store["store_mgr.new_store()"]
        Find_SG --> Find["store_mgr.find_store()"]
    end
```

These operations enable efficient data distribution and collection across multiple GPUs by leveraging the optimal transfer paths between them.

Sources: [MultiPath/src/gmm_client.h:171-205](), [MultiPath/src/gmm_client.h:213-216]()

## Performance Considerations

When using Multi-Path, consider these factors to achieve optimal performance:

1. **Transfer Size**: Multi-Path is most effective for large transfers (typically >1MB), as smaller transfers don't benefit from the parallelization overhead.

2. **GPU Connectivity**: The performance improvement depends on the available connections between GPUs. Systems with NVLink connections between GPUs will see the most benefit.

3. **Asynchronous Operations**: Using asynchronous operations (with CUDA streams) allows Multi-Path to better utilize available bandwidth.

4. **Memory Pinning**: For best performance, use pinned host memory for transfers.

```mermaid
flowchart TD
    subgraph "Performance Factors"
        Size["Large Transfer Size"]
        NVLink["NVLink Availability"]
        Async["Asynchronous Operations"]
        Pinned["Pinned Host Memory"]
    end
    
    subgraph "Performance Impact"
        High["High Bandwidth"]
        Low["Low Bandwidth"]
    end
    
    Size -->|"Increases"| High
    NVLink -->|"Available"| High
    Async -->|"Utilized"| High
    Pinned -->|"Used"| High
    
    Size -->|"Small"| Low
    NVLink -->|"Unavailable"| Low
    Async -->|"Not used"| Low
    Pinned -->|"Not used"| Low
```

Sources: [MultiPath/README.md:26-27]()

## Benchmarking

You can benchmark Multi-Path performance on your hardware using the provided benchmark tool:

```bash
cd test
sudo make bench
```

On a system with 8 NVIDIA A100 GPUs (80GB) connected with NVLink and four PCIe paths between CPU and GPUs, benchmark results showed:
- Host to Device: 83.1 GB/s (compared to ~24 GB/s with standard PCIe)
- Device to Host: 71.2 GB/s

Sources: [MultiPath/README.md:20-27]()

## Troubleshooting

If you're experiencing issues with Multi-Path, try these troubleshooting steps:

1. **Verify Multi-Path is enabled**: Check that `GLAKE_MULTI_PATH=1` is set
2. **Check transfer size**: Make sure your transfers are large enough to trigger Multi-Path (>1MB by default)
3. **Temporarily disable Multi-Path**: Set `GMM_MP_OFF=1` to compare performance with and without Multi-Path
4. **Check hardware configuration**: Verify that GPUs are properly connected via NVLink (if applicable)
5. **Enable debugging**: Set `GMM_DEBUG=1` for more verbose output

If Multi-Path doesn't engage automatically, check the `mp_ok` method's conditions:

Sources: [MultiPath/src/gmm_client.h:278-291]()

---

# Page: GDR Integration

# GDR Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MultiPath/src/gmm_client_impl.cpp](MultiPath/src/gmm_client_impl.cpp)
- [MultiPath/src/gmm_gdr_plugin.h](MultiPath/src/gmm_gdr_plugin.h)

</details>



This document explains how GPU Direct RDMA (GDR) integration works within GLake's Multi-Path IO acceleration system. GDR enables direct memory access between GPU memory and third-party devices, bypassing CPU memory to improve data transfer efficiency. For information about the overall Multi-Path architecture, see [Multi-Path Architecture](#3.1).

## Overview

GPU Direct RDMA is a technology that allows direct memory access between GPU memory and storage or network devices without CPU involvement. In GLake, GDR integration provides an alternative optimized data path for certain memory operations, particularly for small to medium-sized memory transfers.

```mermaid
flowchart TB
    subgraph "GLake"
        subgraph "Multi-Path System"
            direction TB
            MPC["Multi-Path Controller"]
            Routes["Path Selection"]
            GDR["GDR Integration"]
        end
    end
    
    CPU["Host Memory"]
    NIC["Network Interface"]
    Storage["Storage Devices"]
    GPU1["GPU Memory"]
    
    MPC --> Routes
    Routes --> GDR
    Routes --> PCIe["Standard PCIe Path"]
    GDR <--> GPU1
    GDR <-.-> NIC
    GDR <-.-> Storage
    PCIe <--> CPU
    CPU <--> GPU1
```

The diagram shows how GDR integration fits within the Multi-Path system, providing a direct path between GPU memory and other devices that bypasses host memory.

Sources: [MultiPath/src/gmm_client_impl.cpp:172-176](), [MultiPath/src/gmm_gdr_plugin.h:78-88]()

## Initialization and Support Detection

GDR support in GLake is optional and can be enabled at runtime through environment variables. The system first checks if the hardware and drivers support GDR operations before enabling this feature.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GLake as "GLake Client"
    participant GDRDrv as "GDR Driver"
    participant GPU as "GPU"
    
    App->>GLake: Initialize
    Note over GLake: Check GMM_GDR_ENABLE environment variable
    GLake->>GDRDrv: Check driver availability
    GDRDrv-->>GLake: Driver status
    GLake->>GPU: Check device GDR support
    GPU-->>GLake: Support status
    
    alt GDR Supported
        GLake->>GLake: Enable GDR integration
    else GDR Not Supported
        GLake->>GLake: Fall back to standard paths
    end
    
    GLake-->>App: Initialization complete
```

Sources: [MultiPath/src/gmm_client_impl.cpp:170-176](), [MultiPath/src/gmm_gdr_plugin.h:78-88]()

### Support Detection Process

The system follows these steps to determine GDR support:

1. Check if the `GMM_GDR_ENABLE` environment variable is set and true
2. Verify that the GDR driver (/dev/gdrdrv) is available
3. Open a connection to the driver
4. Check if the current NVIDIA GPU device supports GDR operations

```mermaid
flowchart TD
    Start["Start GDR Initialization"]
    EnvVar["Check GMM_GDR_ENABLE environment variable"]
    Driver["Check if GDR driver is available"]
    OpenDriver["Open connection to GDR driver"]
    DeviceSupport["Check GPU device GDR support"]
    EnableGDR["Enable GDR integration"]
    DisableGDR["Disable GDR integration"]
    End["End initialization"]
    
    Start --> EnvVar
    EnvVar -- "Enabled" --> Driver
    EnvVar -- "Disabled" --> DisableGDR
    Driver -- "Available" --> OpenDriver
    Driver -- "Not available" --> DisableGDR
    OpenDriver -- "Success" --> DeviceSupport
    OpenDriver -- "Failed" --> DisableGDR
    DeviceSupport -- "Supported" --> EnableGDR
    DeviceSupport -- "Not supported" --> DisableGDR
    EnableGDR --> End
    DisableGDR --> End
```

Sources: [MultiPath/src/gmm_gdr_plugin.h:60-73](), [MultiPath/src/gmm_gdr_plugin.h:78-88]()

## Memory Mapping for GDR

For GPU memory to be accessible through GDR, it must go through a mapping process that pins the memory and creates appropriate virtual addresses. This mapping happens after memory allocation.

### Memory Mapping Process

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GMem as "GLake Memory Manager"
    participant GDR as "GDR Driver"
    participant GPU as "GPU Memory"
    
    App->>GMem: Allocate GPU memory
    GMem->>GPU: Allocate device memory
    GPU-->>GMem: Return device pointer
    
    Note over GMem: Check if allocation qualifies for GDR
    
    alt Size <= GDR_max_sz
        GMem->>GDR: Pin GPU memory
        GDR-->>GMem: Return memory handle
        GMem->>GDR: Map to virtual address
        GDR-->>GMem: Return mapped address
        GMem->>GMem: Mark memory as GDR-enabled
    else Size > GDR_max_sz
        GMem->>GMem: Use standard memory path
    end
    
    GMem-->>App: Return memory pointer
```

Sources: [MultiPath/src/gmm_client_impl.cpp:1296-1307](), [MultiPath/src/gmm_gdr_plugin.h:97-99]()

### GDR Mapping Criteria

Memory is mapped for GDR access only if all these conditions are met:

1. GDR is enabled and supported
2. The memory size is less than or equal to the configured maximum GDR size
3. The memory is not Unified Memory (UM) or Zero-Copy memory

```
if (gdr_handle && orig_size <= client_cfg->get_GDR_max_sz() &&
    (ent->get_type() != GMM_MEM_TYPE_UM) &&
    (ent->get_type() != GMM_MEM_TYPE_ZEROCOPY)) {
    // Map for GDR access
    ...
}
```

Sources: [MultiPath/src/gmm_client_impl.cpp:1296-1300]()

## Data Transfer Operations

Once memory is mapped for GDR access, it can be used for optimized data transfers. GLake implements two primary data transfer operations using GDR:

1. Host-to-Device (H2D): `gmm_gdr_htod()`
2. Device-to-Host (D2H): `gmm_gdr_dtoh()`

### Data Transfer Workflow

```mermaid
flowchart TD
    Start["Data transfer request"]
    CheckDevEntry["Check device memory entry"]
    CheckHostEntry["Check host memory entry"]
    EvalGDR["Evaluate GDR eligibility"]
    UseGDR["Use GDR path\ngmm_gdr_htod/gmm_gdr_dtoh"]
    UseMPPath["Use Multi-Path\nmp_dma_internal"]
    UseStdPath["Use standard CUDA path"]
    End["Transfer complete"]
    
    Start --> CheckDevEntry
    CheckDevEntry -- "Entry found" --> CheckHostEntry
    CheckDevEntry -- "Entry not found" --> UseStdPath
    CheckHostEntry -- "Entry found" --> EvalGDR
    CheckHostEntry -- "Entry not found" --> UseStdPath
    EvalGDR -- "GDR eligible" --> UseGDR
    EvalGDR -- "GDR not eligible but MP eligible" --> UseMPPath
    EvalGDR -- "Neither eligible" --> UseStdPath
    UseGDR --> End
    UseMPPath --> End
    UseStdPath --> End
```

Sources: [MultiPath/src/gmm_client_impl.cpp:902-936](), [MultiPath/src/gmm_gdr_plugin.h:105-114]()

### H2D Transfer Implementation

For Host-to-Device transfers, GLake first checks if GDR can be used before deciding on the transfer method:

```
if (dev_ent && host_ent && gdr_ok(dev_ent, host_ent, bytes)) {
    return gmm_gdr_htod(dev_ent->get_mHandle_ref(), dev_ent->get_va_dptr_ref(),
                      host_addr, bytes);
} else if (dev_ent && host_ent && mp_ok(bytes)) {
    int dev_idx;
    CHECK_DRV(cuPointerGetAttribute(
        &dev_idx, CU_POINTER_ATTRIBUTE_DEVICE_ORDINAL, (CUdeviceptr)tgt_addr));
    int ret = 0;
    ret = mp_dma_internal(tgt_addr, dev_idx, host_addr, CPU_DEV, bytes, stream,
                          GMM_OP_H2D);
    return ret;
}
```

Sources: [MultiPath/src/gmm_client_impl.cpp:913-924](), [MultiPath/src/gmm_gdr_plugin.h:105-109]()

## Performance Considerations

### When to Use GDR

GDR provides performance benefits in specific scenarios:

| Scenario | GDR Recommended | Reason |
|----------|-----------------|--------|
| Small to medium transfers (≤ client_cfg->get_GDR_max_sz()) | Yes | Reduced overhead compared to PCIe transfers |
| Frequent small transfers | Yes | Eliminates PCIe roundtrip latency |
| Large transfers (> client_cfg->get_GDR_max_sz()) | No | Multi-Path using NVLink may be more efficient |
| Zero-copy or unified memory | No | Not compatible with GDR |

Sources: [MultiPath/src/gmm_client_impl.cpp:1296-1307](), [MultiPath/src/gmm_client_impl.cpp:913-915]()

### Memory Cleanup

When memory mapped for GDR is no longer needed, proper cleanup is necessary to avoid memory leaks:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GMem as "GLake Memory Manager"
    participant GDR as "GDR Driver"
    
    App->>GMem: Free GPU memory
    GMem->>GMem: Find memory entry
    
    alt Is GDR Memory
        GMem->>GDR: Unmap mapped memory
        GDR-->>GMem: Unmap complete
        GMem->>GMem: Reset memory type
    end
    
    GMem->>GMem: Free memory
    GMem-->>App: Free complete
```

Sources: [MultiPath/src/gmm_client_impl.cpp:1361-1369](), [MultiPath/src/gmm_gdr_plugin.h:102-103]()

## Interaction with Other GLake Components

The GDR integration works alongside other GLake components, especially within the Multi-Path system. When deciding on the optimal data transfer path, the system considers GDR as one of the available options.

```mermaid
flowchart LR
    UserCode["User Application"]
    MemMgr["GLake Memory Manager"]
    MPController["Multi-Path Controller"]
    GDRPath["GDR Path"]
    NVLinkPath["NVLink Path"]
    PCIePath["PCIe Path"]
    
    UserCode --> MemMgr
    MemMgr --> MPController
    MPController --> GDRPath
    MPController --> NVLinkPath
    MPController --> PCIePath
    
    subgraph "Decision Logic"
        CheckSize["Check transfer size"]
        CheckGDR["Check GDR eligibility"]
        CheckNVLink["Check NVLink availability"]
        UsePath["Select optimal path"]
        
        CheckSize --> CheckGDR
        CheckGDR --> CheckNVLink
        CheckNVLink --> UsePath
    end
    
    MPController --> Decision Logic
```

Sources: [MultiPath/src/gmm_client_impl.cpp:902-936]()

## Configuration Options

GDR integration in GLake can be configured through environment variables:

| Environment Variable | Purpose | Default |
|----------------------|---------|---------|
| GMM_GDR_ENABLE | Enable/disable GDR integration | 0 (disabled) |

The maximum size for GDR transfers is configured through the `client_cfg->get_GDR_max_sz()` method, which determines the upper limit for memory transfers that can use the GDR path.

Sources: [MultiPath/src/gmm_client_impl.cpp:172-173](), [MultiPath/src/gmm_client_impl.cpp:1296]()

---

# Page: Additional Optimizations

# Additional Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figures/glake_arch_en.png](docs/figures/glake_arch_en.png)
- [docs/figures/gmlake-wechat.jpg](docs/figures/gmlake-wechat.jpg)
- [docs/readme_cn.md](docs/readme_cn.md)

</details>



## Purpose and Scope

This page provides an overview of additional optimization techniques implemented in GLake beyond the core memory defragmentation (GMLake) and IO acceleration (Multi-Path) components. These optimizations further enhance GPU memory utilization and performance, particularly for large language model (LLM) inference workloads.

For detailed information about memory defragmentation, see [GMLake: Memory Defragmentation](#2). For IO acceleration details, see [Multi-Path: IO Acceleration](#3).

Sources: [README.md:67-71](), [README.md:73-78]()

## Key Additional Optimizations

GLake implements several specialized optimizations that target specific bottlenecks in AI workloads:

```mermaid
flowchart TD
    subgraph "GLake Additional Optimizations"
        Dedup["Data Deduplication"]
        KVCache["KV Cache Optimization"]
    end
    
    Dedup -->|"Saves memory by sharing<br>duplicate data between processes"| Memory["GPU Memory Savings"]
    KVCache -->|"Optimizes LLM inference<br>KV cache management"| Performance["LLM Inference Performance"]
    
    subgraph "Benefits"
        Memory
        Performance
    end
```

Sources: [README.md:67-71](), [README.md:73-78]()

### Data Deduplication

Data deduplication automatically identifies and shares duplicate memory content between processes, particularly useful for inference scenarios where multiple instances of the same model might be running simultaneously. This optimization operates at a fine-grained memory level, enabling significant memory savings without requiring application-level changes.

```mermaid
sequenceDiagram
    participant Process1 as "Process 1"
    participant Process2 as "Process 2"
    participant DeduplicationEngine as "GLake Dedup Engine"
    participant GPUMemory as "GPU Memory"
    
    Note over Process1, Process2: Model weights loaded separately
    
    Process1->>GPUMemory: Load model weights
    Process2->>GPUMemory: Load duplicate weights
    
    DeduplicationEngine->>GPUMemory: Scan for duplicate content
    DeduplicationEngine->>DeduplicationEngine: Hash and identify duplicates
    
    DeduplicationEngine->>GPUMemory: Merge duplicate memory blocks
    DeduplicationEngine->>Process2: Redirect memory access to shared blocks
    
    Note over Process1, Process2: Both processes now access same physical memory
```

#### Implementation Approach

The data deduplication system operates transparently to the applications using it:

1. **Memory Content Analysis**: Scans GPU memory to identify blocks with identical content
2. **Hash-based Identification**: Uses efficient hashing to quickly identify potential duplicates
3. **Memory Sharing**: Maps duplicate memory regions to the same physical memory
4. **Cross-process Sharing**: Enables memory sharing even between different processes

This optimization can provide up to 3x memory savings for inference workloads running multiple model instances.

Sources: [README.md:67-71](), [docs/readme_cn.md:62-65]()

### KV Cache Optimization

KV (Key-Value) cache optimization targets a specific bottleneck in LLM inference: the management of attention key and value tensors. As sequence length grows during inference, managing these caches efficiently becomes crucial for performance and memory utilization.

GLake implements a system called "LayerKV" for CPU-GPU KV cache management that differs from other approaches like vLLM's PagedAttention.

```mermaid
flowchart TD
    subgraph "KV Cache Optimization Components"
        LayerKV["LayerKV"]
        vTensor["vTensor"]
        VMM["Virtual Memory<br>Management"]
    end
    
    LLMInference["LLM Inference"] --> KVCache["KV Cache"]
    
    KVCache --> Challenges
    
    subgraph "Challenges"
        FragmentationIssue["Cache Fragmentation"]
        MemoryWall["Memory Constraints"]
        TTFTLatency["TTFT Latency"]
    end
    
    LayerKV --> Solutions
    vTensor --> Solutions
    VMM --> Solutions
    
    subgraph "Solutions"
        EfficientMemoryMgmt["Efficient Memory<br>Management"]
        ReducedFragmentation["Reduced<br>Fragmentation"]
        CPUGPU["CPU-GPU<br>Tiering"]
    end
    
    Solutions --> Benefits
    
    subgraph "Benefits"
        ReducedTTFT["Reduced Time<br>To First Token"]
        IncreasedThroughput["Increased<br>Throughput"]
        MoreTokens["Support for<br>Longer Sequences"]
    end
```

#### Key Features of KV Cache Optimization

1. **Virtual Memory Technique**: Utilizes GPU virtual memory mechanisms to efficiently manage KV cache
2. **CPU-GPU Tiering**: Intelligently moves cache data between CPU and GPU memory
3. **Reduced Fragmentation**: Minimizes KV cache fragmentation during inference
4. **Decreased TTFT**: Optimizes Time To First Token for better user experience

The system balances efficient memory usage with performance, making it particularly valuable for serving multiple LLM inference requests simultaneously or handling long sequence lengths.

Sources: [README.md:4-5](), [README.md:9](), [README.md:75]()

## Integration with Core GLake Architecture

The additional optimizations are integrated into GLake's layered architecture, enhancing the core functionality provided by GMLake and Multi-Path components.

```mermaid
flowchart TD
    subgraph "GLake System Architecture"
        subgraph "Core Components"
            GMLake["GMLake:<br>Memory Defragmentation"]
            MultiPath["Multi-Path:<br>IO Acceleration"]
        end
        
        subgraph "Additional Optimizations"
            Dedup["Data<br>Deduplication"]
            KVCache["KV Cache<br>Optimization"]
        end
        
        subgraph "Hardware Interface"
            GPUMem["GPU Memory"]
            CPUMem["CPU Memory"]
            Interconnect["GPU Interconnect<br>(NVLink, PCIe)"]
        end
        
        subgraph "Applications"
            Training["AI Training"]
            Inference["AI Inference"]
        end
    end
    
    Training --> GMLake
    Training --> MultiPath
    
    Inference --> GMLake
    Inference --> MultiPath
    Inference --> Dedup
    Inference --> KVCache
    
    GMLake --> GPUMem
    MultiPath --> Interconnect
    MultiPath --> CPUMem
    Dedup --> GPUMem
    KVCache --> GPUMem
    KVCache --> CPUMem
```

This integration ensures that:

1. **Complementary Functionality**: Each optimization addresses specific bottlenecks in the AI workflow
2. **Unified Framework**: All optimizations work together within the same system
3. **Transparent Operation**: Applications can benefit without major code changes
4. **Flexible Deployment**: Optimizations can be used together or individually as needed

Sources: [README.md:27-38](), [docs/readme_cn.md:23-34]()

## Use Cases and Benefits

The additional optimizations in GLake are particularly valuable for specific use cases:

| Optimization | Primary Use Case | Key Benefits | Improvement Factor |
|--------------|------------------|--------------|-------------------|
| Data Deduplication | Multi-instance inference | Memory savings across processes | Up to 3x memory reduction |
| KV Cache Optimization | LLM inference | Reduced TTFT, improved throughput | Significant latency reduction |

### Memory Savings from Data Deduplication

Data deduplication provides substantial memory savings when running multiple model instances, allowing more efficient resource utilization:

```mermaid
graph LR
    subgraph "Without Deduplication"
        M1["Model Instance 1<br>24 GB"]
        M2["Model Instance 2<br>24 GB"]
        M3["Model Instance 3<br>24 GB"]
    end
    
    subgraph "With Deduplication"
        M1D["Model Instance 1<br>24 GB"]
        M2D["Model Instance 2<br>8 GB Unique + 16 GB Shared"]
        M3D["Model Instance 3<br>8 GB Unique + 16 GB Shared"]
        Shared["Shared Memory<br>16 GB"]
        
        M2D --> Shared
        M3D --> Shared
    end
```

This optimization allows more concurrent inference instances to operate within limited GPU memory, improving overall system throughput and resource utilization.

Sources: [README.md:67-71](), [docs/readme_cn.md:62-65]()

### Performance Improvements from KV Cache Optimization

KV Cache optimization improves several key performance metrics for LLM inference:

1. **Reduced Memory Fragmentation**: Better utilization of available GPU memory
2. **Lower Latency**: Decreased Time To First Token (TTFT)
3. **Longer Sequence Support**: Ability to handle longer input and output sequences
4. **Higher Throughput**: More efficient processing of concurrent requests

These improvements are particularly important for production LLM serving systems where memory constraints and response time are critical factors.

Sources: [README.md:4-5](), [README.md:75]()

## Future Directions

GLake continues to evolve these additional optimizations with ongoing development in several areas:

1. **Enhanced KV Cache Management**: Further refinements to the LayerKV approach
2. **More Efficient Deduplication**: Improving the detection and sharing mechanisms
3. **Integration with More Frameworks**: Supporting additional AI frameworks beyond PyTorch
4. **Extended Hardware Support**: Adapting optimizations for domestic AI cards and other accelerators

For more details on specific optimizations, see [Data Deduplication](#4.1) and [KV Cache Optimization](#4.2).

Sources: [README.md:73-82](), [docs/readme_cn.md:67-75]()

---

# Page: Data Deduplication

# Data Deduplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figures/dedup.png](docs/figures/dedup.png)
- [docs/figures/dedup1.png](docs/figures/dedup1.png)
- [docs/figures/glake_arch_en.png](docs/figures/glake_arch_en.png)
- [docs/figures/gmlake-wechat.jpg](docs/figures/gmlake-wechat.jpg)

</details>



This document explains GLake's data deduplication feature, which optimizes memory usage by identifying and sharing identical memory content between processes. Data deduplication is particularly important for inference scenarios where multiple model instances may contain duplicate data.

For information about related optimization techniques, see [GMLake: Memory Defragmentation](#2), [Multi-Path: IO Acceleration](#3), and [KV Cache Optimization](#4.2).

## Overview

GLake's data deduplication component automatically identifies duplicate memory usage and enables memory sharing between processes at a fine-grained level. It operates transparently without requiring application code changes, making it ideal for inference workloads.

**Key capabilities:**
- Automatic identification of duplicate memory across processes
- Fine-grained memory block sharing
- Memory savings of up to 3x in inference scenarios
- Transparent operation without code changes

Sources: [README.md:66-71](). [README.md:77-79]().

## Architecture

Data deduplication is a core component of GLake's optimization layer, working alongside memory defragmentation, IO acceleration, and KV cache optimization to provide comprehensive GPU memory management.

### GLake Memory Optimization Architecture

```mermaid
flowchart TD
    subgraph "Application Layer"
        Inference["LLM Inference"]
        Serverless["Serverless Workloads"]
    end
    
    subgraph "GLake Core Components"
        Dedup["Data Deduplication"]
        GMLake["GMLake"]
        MultiPath["Multi-Path"]
        KVCache["KV Cache"]
    end
    
    subgraph "Hardware Interface"
        GPU["GPU Memory"]
    end
    
    Inference --> Dedup
    Inference --> GMLake
    Inference --> MultiPath
    Inference --> KVCache
    Serverless --> Dedup
    
    Dedup --> GPU
    GMLake --> GPU
    MultiPath --> GPU
    KVCache --> GPU
```

Sources: [README.md:27-38]().

## Conceptual Workflow

The following diagram illustrates the conceptual workflow of data deduplication in GLake:

### Data Deduplication Workflow

```mermaid
sequenceDiagram
    participant Process1 as "Process 1"
    participant Process2 as "Process 2"
    participant Dedup as "Deduplication System"
    participant GPUMem as "GPU Memory"
    
    Note over Process1, Process2: Multiple processes loading identical data
    
    Process1->>GPUMem: Allocate memory for model weights
    GPUMem-->>Process1: Memory allocated
    
    Process2->>Dedup: Allocate memory for identical weights
    Dedup->>GPUMem: Check for existing identical content
    GPUMem-->>Dedup: Found identical content
    Dedup->>Process2: Return reference to existing memory
    
    Note over Process1, Process2: Both processes share the same physical memory
```

Sources: [README.md:66-71]().

## Memory Efficiency

The following diagram illustrates the memory savings achieved through deduplication:

### Memory Savings through Deduplication

```mermaid
flowchart TD
    subgraph "Without Deduplication"
        P1["Process 1"] --- M1["Model Instance 1"]
        P2["Process 2"] --- M2["Model Instance 2"]
        P3["Process 3"] --- M3["Model Instance 3"]
        
        M1 --- W1["Weights Copy 1 (5GB)"]
        M2 --- W2["Weights Copy 2 (5GB)"]
        M3 --- W3["Weights Copy 3 (5GB)"]
        
        TMem1["Total Memory: 15GB"]
    end
    
    subgraph "With Deduplication"
        PP1["Process 1"] --- MM1["Model Instance 1"]
        PP2["Process 2"] --- MM2["Model Instance 2"]
        PP3["Process 3"] --- MM3["Model Instance 3"]
        
        MM1 --- SW["Shared Weights (5GB)"]
        MM2 --- SW
        MM3 --- SW
        
        TMem2["Total Memory: 5GB"]
    end
```

By maintaining only a single copy of duplicate data, GLake can reduce memory usage by up to 3x in scenarios with multiple model instances.

Sources: [README.md:48]().

## Integration with GLake

The data deduplication component is integrated with the overall GLake architecture as shown below:

### GLake Component Integration

```mermaid
flowchart LR
    subgraph "GLake System"
        GMLake["GMLake: Memory Defragmentation"]
        MultiPath["Multi-Path: IO Acceleration"]
        Dedup["Data Deduplication"]
        KVCache["KV Cache Optimization"]
    end
    
    subgraph "Workload Types"
        Training["AI Training"]
        Inference["AI Inference"]
    end
    
    Training --> GMLake
    Training --> MultiPath
    
    Inference --> GMLake
    Inference --> MultiPath
    Inference --> Dedup
    Inference --> KVCache
```

Data deduplication is primarily focused on inference workloads, while other components like GMLake and Multi-Path benefit both training and inference.

Sources: [README.md:40-44]().

## Use Cases

GLake's data deduplication is particularly effective for:

1. **Multi-Instance Inference**: When running multiple instances of the same LLM model
2. **Serverless Deployments**: For efficient resource sharing in on-demand computing environments
3. **Multi-Tenant Systems**: When multiple users are running similar models

The memory optimization is most beneficial for static data like model weights and parameters that remain unchanged during inference.

Sources: [README.md:77-79]().

## Performance Impact

According to the GLake documentation, data deduplication can save up to 3 times the memory in inference scenarios. This allows for:

- Higher model serving density
- More efficient resource utilization
- Ability to serve more concurrent requests

Sources: [README.md:48]().

## Implementation Mechanism

The data deduplication system in GLake works by:

1. **Memory Content Analysis**: Scanning memory allocations to identify potential duplicates
2. **Content Sharing**: Establishing shared access to identical memory regions across process boundaries
3. **Reference Tracking**: Ensuring memory is only released when no longer needed by any process

This process happens automatically without requiring application code changes.

Sources: [README.md:66-71]().

## Technical Considerations

While data deduplication offers significant memory savings, there are some considerations:

- Most effective for static data like model weights
- Primarily designed for inference rather than training workloads
- Works across process boundaries for maximum memory savings

## Conclusion

GLake's data deduplication component provides significant memory optimization for inference workloads by identifying and sharing duplicate memory across processes. By maintaining only a single copy of identical data, it enables more efficient GPU memory utilization and higher model serving density. This is particularly valuable in serverless and multi-tenant environments where multiple instances of the same model may be running simultaneously.

Sources: [README.md:66-71](). [README.md:77-79]().

---

# Page: KV Cache Optimization

# KV Cache Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figures/glake_arch_en.png](docs/figures/glake_arch_en.png)
- [docs/figures/gmlake-wechat.jpg](docs/figures/gmlake-wechat.jpg)
- [docs/readme_cn.md](docs/readme_cn.md)

</details>



## Purpose and Scope

This document provides a technical overview of the KV Cache Optimization system in GLake. It describes how GLake addresses memory fragmentation and efficiency issues in Large Language Model (LLM) inference by optimizing key-value (KV) cache management. The focus is on the architectural design, key components, and implementation strategies that enable more efficient memory utilization during inference.

For information about other memory optimizations such as data deduplication, see [Data Deduplication](#4.1). For details about using these optimizations in LLM inference workflows, see [Large Model Inference](#5.3).

## KV Cache: Background and Challenges

KV Cache is a memory optimization technique that stores previously computed key and value tensors from the attention mechanism in transformer-based LLMs. During auto-regressive inference, these cached tensors eliminate redundant computation by reusing previous attention results. However, this approach presents several challenges:

1. **Memory Growth**: The KV cache grows linearly with sequence length, consuming substantial GPU memory
2. **Fragmentation**: Dynamic sequence lengths create memory fragmentation when managing multiple concurrent requests
3. **Memory-Speed Tradeoff**: Naïve KV cache implementations often require trading memory efficiency for inference speed
4. **Batch Inefficiency**: Varying sequence lengths in batched inference lead to memory wastage with traditional fixed-size allocations

Sources: [README.md:74-75](), [README.md:7-9]()

## Architectural Overview

GLake's KV Cache optimization comprises two main components: vTensor and LayerKV, which work together to provide efficient memory management for LLM inference.

```mermaid
flowchart TD
    subgraph "GLake KV Cache Optimization"
        direction TB
        VMM["Virtual Memory Manager (VMM)"]
        vTensor["vTensor: VMM-based KV Management"]
        LayerKV["LayerKV: CPU-GPU KV Cache Management"]
        MemPool["GPU Memory Pool"]
        Scheduler["KV Cache Scheduler"]
    end

    subgraph "LLM Inference System"
        ModelWeights["Model Weights"]
        AttentionLayers["Attention Layers"]
        InferenceEngine["Inference Engine"]
    end

    InferenceEngine --> AttentionLayers
    AttentionLayers --> vTensor
    vTensor --> VMM
    VMM --> MemPool
    LayerKV --> MemPool
    LayerKV --> Scheduler
    Scheduler <--> VMM
```

Sources: [README.md:4-5](), [README.md:74-75]()

## Key Components

### vTensor: VMM-based KV Cache Management

vTensor leverages Virtual Memory Management (VMM) techniques for efficient KV cache handling. It presents a continuous logical memory space to the model while physically storing KV cache in potentially fragmented memory.

```mermaid
sequenceDiagram
    participant "AttentionLayer" as AL
    participant "vTensor Manager" as vT
    participant "Virtual Memory Manager" as VMM
    participant "Physical GPU Memory" as GPU

    AL->>vT: Request KV cache for token X
    alt Cache exists
        vT->>VMM: Translate virtual address
        VMM->>GPU: Fetch from physical location(s)
        GPU-->>AL: Return KV tensors
    else New token
        vT->>VMM: Allocate new cache space
        VMM->>VMM: Find available memory fragments
        VMM->>VMM: Create virtual mapping
        VMM-->>vT: Return virtual address
        vT-->>AL: Return KV cache handle
    end

    AL->>vT: Update KV cache with new values
    vT->>VMM: Write to virtual address
    VMM->>GPU: Write to physical locations
```

vTensor provides:
- Unified logical view of potentially fragmented physical memory
- Dynamic allocation and deallocation of KV cache memory
- Efficient memory reuse without complex management logic in the model code
- Compatible with existing model implementations with minimal changes

Sources: [README.md:5]()

### LayerKV: CPU-GPU Tiered KV Cache Management

LayerKV is specifically designed to reduce Time To First Token (TTFT) by efficiently managing KV cache between CPU and GPU memory tiers. It optimizes memory usage by selectively storing and moving KV cache data.

```mermaid
flowchart TB
    subgraph "LayerKV System"
        Prefetcher["Cache Prefetcher"]
        Eviction["Eviction Policy Manager"]
        CPUCache["CPU KV Cache Storage"]
        GPUCache["GPU KV Cache Storage"]
        Predictor["Access Pattern Predictor"]
    end

    subgraph "Inference Flow"
        Request["Inference Request"]
        Attention["Attention Computation"]
        Response["Token Generation"]
    end

    Request --> Attention
    Attention --> Predictor
    Predictor --> Prefetcher
    Prefetcher --> CPUCache
    CPUCache <--> GPUCache
    GPUCache --> Attention
    Eviction --> CPUCache
    Eviction --> GPUCache
    Attention --> Response
```

LayerKV's key features:
- Intelligent prefetching of KV cache data from CPU to GPU
- Efficient eviction policies to optimize GPU memory usage
- Reduced TTFT through predictive KV cache management
- Handles memory pressure during high-throughput inference

Sources: [README.md:4]()

## Implementation Strategy

GLake's KV cache optimization differs from approaches like PagedAttention (used in vLLM) by prioritizing flexibility and compatibility with existing models. The key differentiators include:

### Comparison with PagedAttention

| Feature | GLake KV Cache | PagedAttention |
|---------|---------------|----------------|
| Memory Management | Virtual memory stitching | Fixed-size paged blocks |
| Integration Model | Minimal change to existing code | May require more adaptation |
| Flexibility | Supports variable allocation sizes | Fixed page size |
| GPU Kernel Reuse | Reuses existing efficient kernels | May need custom kernels |
| Multi-GPU Support | Native multi-GPU design | Requires additional coordination |
| CPU-GPU Tiering | Integrated with LayerKV | Separate implementation |

Sources: [README.md:9](), [README.md:69]()

### Fragmentation Handling

Unlike traditional approaches that allocate fixed blocks regardless of sequence length, GLake's KV cache optimization addresses fragmentation through:

1. **Virtual Memory Stitching**: Creates a continuous virtual address space from fragmented physical memory
2. **Dynamic Allocation**: Allocates only the memory needed for actual sequences
3. **Efficient Reuse**: Quickly reclaims and repurposes freed memory blocks

```mermaid
flowchart TD
    subgraph "Physical GPU Memory"
        Frag1["Fragment 1"]
        Frag2["Fragment 2"]
        Frag3["Fragment 3"]
        style Frag1 stroke-width:2px
        style Frag2 stroke-width:2px
        style Frag3 stroke-width:2px
    end

    subgraph "Virtual Memory Layer"
        VMM["Virtual Memory Manager"]
        style VMM stroke-width:2px
    end

    subgraph "Logical KV Cache"
        KV1["Sequence 1 KV Cache"]
        KV2["Sequence 2 KV Cache"]
        style KV1 stroke-width:2px
        style KV2 stroke-width:2px
    end

    KV1 --> VMM
    KV2 --> VMM
    VMM --> Frag1
    VMM --> Frag2
    VMM --> Frag3
```

Sources: [README.md:74-75]()

## Integration with GLake Ecosystem

The KV Cache optimization integrates with other GLake components to provide comprehensive memory and IO optimization:

```mermaid
flowchart TD
    subgraph "LLM Inference Workflow"
        ModelLoad["Model Loading"]
        InferencePrep["Inference Preparation"]
        TokenGen["Token Generation"]
        BatchProc["Batch Processing"]
    end

    subgraph "GLake Components"
        GMLake["GMLake: Memory Defragmentation"]
        MultiPath["Multi-Path: IO Acceleration"]
        Dedup["Data Deduplication"]
        KVCache["KV Cache Optimization"]
    end

    ModelLoad --> GMLake
    ModelLoad --> Dedup
    InferencePrep --> KVCache
    TokenGen --> KVCache
    BatchProc --> KVCache
    BatchProc --> MultiPath

    KVCache <--> GMLake
    KVCache <--> Dedup
```

Sources: [README.md:15-20]()

## Usage and Configuration

Using GLake's KV Cache optimization doesn't require major code changes. The system is designed to integrate seamlessly with existing models, especially those built with PyTorch.

### Basic Integration Steps

1. Set up GLake with PyTorch (see [PyTorch Integration](#5.1))
2. Enable KV Cache optimization via environment variables:
   ```
   export GLAKE_ENABLE_KV_CACHE=1
   ```
3. Optionally configure LayerKV for CPU-GPU tiering:
   ```
   export GLAKE_LAYERKV_CPU_RATIO=0.7  # Store 70% of KV cache in CPU memory
   ```

### Advanced Configuration

For fine-tuning KV cache behavior, additional parameters can be set:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `GLAKE_KV_PREFETCH_DEPTH` | How many tokens to prefetch from CPU to GPU | 8 |
| `GLAKE_KV_BLOCK_SIZE` | Size of memory blocks for allocation | 2MB |
| `GLAKE_KV_MAX_SEQUENCES` | Maximum concurrent sequences to handle | 32 |
| `GLAKE_KV_STRATEGY` | Memory management strategy (static/dynamic) | dynamic |

Sources: [README.md:74-75]()

## Performance Benefits

GLake's KV Cache optimization delivers several key benefits for LLM inference:

1. **Reduced Memory Fragmentation**: More efficient use of available GPU memory
2. **Improved Throughput**: Faster inference by reducing memory-related bottlenecks
3. **Lower Latency**: Particularly first-token latency through intelligent CPU-GPU management
4. **Higher Concurrency**: Support for more simultaneous inference requests with the same hardware
5. **Scaling Efficiency**: Better performance across both small and large batch sizes

Sources: [README.md:9](), [README.md:4]()

## Future Developments

The GLake team continues to enhance KV Cache optimization capabilities, with planned improvements including:

1. More advanced prefetching and eviction strategies
2. Better integration with hardware-specific features
3. Enhanced support for multi-modal models
4. Optimizations for specific attention mechanisms
5. Support for quantized KV caches

Sources: [README.md:74-75]()

---

# Page: Integration and Use Cases

# Integration and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figures/glake_arch_en.png](docs/figures/glake_arch_en.png)
- [docs/figures/gmlake-wechat.jpg](docs/figures/gmlake-wechat.jpg)
- [docs/figures/gmlake-wechat.png](docs/figures/gmlake-wechat.png)
- [docs/readme_cn.md](docs/readme_cn.md)

</details>



This document provides an overview of how GLake integrates with AI frameworks and explores common usage scenarios. It focuses on how to incorporate GLake's optimization components into existing AI workflows and the specific benefits they provide in different contexts. For details about individual components, see [GMLake: Memory Defragmentation](#2), [Multi-Path: IO Acceleration](#3), or [Additional Optimizations](#4).

## Integration Architecture

GLake is designed with a layered architecture that makes integration with AI frameworks like PyTorch straightforward. The extension layer serves as the bridge between applications and GLake's core optimization components.

### GLake Integration Architecture

```mermaid
flowchart TD
    subgraph "Applications"
        Training["Training Applications"]
        Inference["Inference Applications"]
        DevOps["DevOps Tools"]
    end
    
    subgraph "Extension Layer"
        PyTorchInteg["PyTorch Integration"]
        VGPU["VGPU Solution"]
    end
    
    subgraph "Core Components"
        GMLake["GMLake Memory Manager"]
        MultiPath["Multi-Path IO System"]
        Dedup["Data Deduplication"]
        KVCache["KV Cache Optimizer"]
    end
    
    subgraph "Hardware Interfaces"
        NVGPU["NVIDIA GPUs"]
        DomesticGPU["Domestic AI Cards"]
        NVLink["NVLink"]
        PCIe["PCIe"]
    end
    
    Training --> PyTorchInteg
    Inference --> PyTorchInteg
    DevOps --> PyTorchInteg
    
    PyTorchInteg --> GMLake
    PyTorchInteg --> MultiPath
    PyTorchInteg --> Dedup
    PyTorchInteg --> KVCache
    
    VGPU --> GMLake
    VGPU --> MultiPath
    
    GMLake --> NVGPU
    GMLake --> DomesticGPU
    MultiPath --> NVLink
    MultiPath --> PCIe
    Dedup --> NVGPU
    KVCache --> NVGPU
```

Sources: [README.md:27-38]()

## Integration Methods

GLake offers multiple integration approaches, depending on your specific requirements and environment:

| Method | Description | Use Case |
|--------|-------------|----------|
| Library Replacement | Replace underlying libraries (libcuda.so or PyTorch libc10_cuda.so) | Minimal code changes, system-wide optimization |
| API Integration | Use GLake's provided APIs within your applications | Fine-grained control over optimizations |
| Environment Variables | Configure GLake behavior through environment variables | Quick enablement without code changes |

Sources: [README.md:20-22](), [README.md:40-44]()

## Integration with PyTorch

GLake's primary integration is with PyTorch, enabling optimizations for both training and inference workflows. The integration preserves the PyTorch API while enhancing GPU memory management and IO operations beneath the surface.

### PyTorch Integration Flow

```mermaid
flowchart LR
    subgraph "PyTorch Application"
        Tensors["PyTorch Tensors"]
        Models["AI Models"]
        DataLoaders["Data Loaders"]
    end
    
    subgraph "GLake Integration"
        MemoryMgmt["Memory Management"]
        IOAccel["IO Acceleration"]
        KVOptimize["KV Cache Management"]
        Sharing["Memory Sharing"]
    end
    
    Tensors --> MemoryMgmt
    Models --> MemoryMgmt
    Models --> KVOptimize
    DataLoaders --> IOAccel
    
    MemoryMgmt --> GMLake["GMLake Manager"]
    IOAccel --> MultiPath["Multi-Path System"]
    KVOptimize --> KVCache["KV Cache System"]
    Sharing --> Dedup["Data Deduplication"]
    
    GMLake --> GPUMem["GPU Memory"]
    MultiPath --> DataTransfer["Data Transfer Paths"]
    KVCache --> GPUMem
    Dedup --> GPUMem
```

For detailed configuration instructions and code examples, see [PyTorch Integration](#5.1).

Sources: [README.md:40-42]()

## Use Cases

### Large Model Training

Training large AI models often encounters both memory and IO bottlenecks. GLake addresses these challenges through:

1. **Memory Defragmentation**: GMLake combines memory fragments to provide continuous buffers for large tensors, reducing out-of-memory errors.
2. **IO Acceleration**: Multi-Path leverages all available data paths, increasing data loading speed by 3-12x.

This combination enables training larger models and improves throughput by up to 4x.

### Large Model Training Workflow

```mermaid
sequenceDiagram
    participant App as Training Application
    participant PT as PyTorch
    participant GM as GMLake
    participant MP as Multi-Path
    participant GPU as GPU Memory
    
    App->>PT: Load model and data
    PT->>GM: Allocate memory for model
    GM->>GPU: Optimize memory allocation (defragmentation)
    GPU-->>GM: Memory allocated
    GM-->>PT: Return optimized memory pointers
    
    App->>PT: Begin training loop
    PT->>MP: Load batch data
    MP->>PT: Accelerated data transfer (3-12x)
    PT->>GM: Request memory for activations/gradients
    GM->>GPU: Optimize memory allocation
    GPU-->>GM: Memory allocated
    GM-->>PT: Return optimized memory pointers
    PT-->>App: Complete training iteration
```

For detailed optimization techniques for training, see [Large Model Training](#5.2).

Sources: [README.md:15-20](), [README.md:46-47](), [README.md:54-59]()

### Large Model Inference

GLake provides specialized optimizations for inference workloads:

1. **KV Cache Optimization**: Tackles LLM inference KV cache fragmentation efficiently
2. **Data Deduplication**: Shares memory between processes to save up to 3x memory
3. **Memory Efficiency**: Combines GMLake and data deduplication for maximum memory utilization

These optimizations allow serving larger models and handling more concurrent requests.

### Large Model Inference Workflow

```mermaid
flowchart TD
    subgraph "Inference Request Handling"
        Request["Inference Request"]
        ModelLoad["Model Loading"]
        KVMgmt["KV Cache Management"]
        Output["Generate Output"]
    end
    
    subgraph "GLake Optimizations"
        GMLakeOpt["GMLake Memory Optimization"]
        DedupOpt["Data Deduplication"]
        KVOpt["KV Cache Optimization"]
        MPOpt["Multi-Path Acceleration"]
    end
    
    Request --> ModelLoad
    ModelLoad --> DedupOpt
    DedupOpt --> GMLakeOpt
    GMLakeOpt --> ProcessInput["Process Input"]
    ProcessInput --> KVMgmt
    KVMgmt --> KVOpt
    KVOpt --> Output
    
    ModelLoad --> MPOpt
    MPOpt --> ProcessInput
```

For detailed optimization techniques for inference, see [Large Model Inference](#5.3).

Sources: [README.md:15-20](), [README.md:48](), [README.md:67-71]()

### Other Use Cases

Beyond standard training and inference, GLake optimizations also benefit:

- **DevOps environments** like Jupyter Notebooks - enabling larger models in interactive environments
- **Model conversion** to TensorRT or ONNX Runtime on NVIDIA A10/3090 cards
- **Future applications** in graph computing and rendering, as noted in the roadmap

Sources: [README.md:20](), [README.md:38](), [README.md:80-81]()

## Integration Examples

### Basic PyTorch Integration

To integrate GLake with an existing PyTorch application:

1. Install GLake using the provided packages
2. Configure environment variables for your workload
3. Import and initialize GLake components

For large model training, GMLake handles memory fragmentation while Multi-Path accelerates data loading:

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        DataLoad["Data Loading"] --> MultiPath
        MultiPath --> Model["Model Forward Pass"]
        Model --> GMLake["Memory Management"]
        GMLake --> Backward["Backward Pass"]
        Backward --> GMLake
        GMLake --> Optimizer["Optimizer Step"]
    end
```

For inference scenarios, memory sharing and KV cache optimization provide additional benefits:

```mermaid
flowchart LR
    subgraph "Inference Pipeline"
        ModelLoad["Model Loading"] --> Dedup["Data Deduplication"]
        Dedup --> GMLake["Memory Management"]
        InputProc["Input Processing"] --> MultiPath
        MultiPath --> ForwardPass["Forward Pass"]
        ForwardPass --> KVCache["KV Cache Optimization"]
        KVCache --> TokenGen["Token Generation"]
    end
```

Sources: [README.md:52-53]()

## Integration Best Practices

To maximize benefits from GLake integration:

1. **Identify bottlenecks** in your application (memory constraints, data loading overhead)
2. **Select appropriate components** for your specific bottlenecks:
   - Memory fragmentation issues → GMLake
   - Data loading bottlenecks → Multi-Path
   - Inference memory constraints → Data Deduplication and KV Cache optimization

3. **Configure environment variables** based on your hardware configuration:
   - GPU memory size and count
   - Available interconnects (NVLink, PCIe)
   - Memory tiering options

4. **Monitor performance** through GLake's online querying interfaces to identify further optimization opportunities

Sources: [README.md:42-44]()

## Conclusion

GLake integration enables significant improvements in GPU memory utilization and IO performance for AI workloads. By selecting the appropriate components and integration methods for your specific use case, you can overcome memory and IO bottlenecks that would otherwise limit model size or performance.

For component-specific details, refer to:
- [GMLake: Memory Defragmentation](#2)
- [Multi-Path: IO Acceleration](#3)
- [Additional Optimizations](#4)

---

# Page: PyTorch Integration

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GMLake/docs/GMLake-tutorial.md](GMLake/docs/GMLake-tutorial.md)
- [README.md](README.md)
- [docs/figures/glake_arch_en.png](docs/figures/glake_arch_en.png)
- [docs/figures/gmlake-wechat.jpg](docs/figures/gmlake-wechat.jpg)

</details>



This document provides detailed instructions for integrating GLake with PyTorch for both training and inference workflows. GLake optimizes GPU memory management and IO transmission for PyTorch applications without requiring model code changes, allowing you to run larger models with better performance.

For information on specific use cases with large models, see [Large Model Training](#5.2) and [Large Model Inference](#5.3).

## Overview of GLake-PyTorch Integration

GLake integrates with PyTorch at the extension layer by intercepting memory management and IO operations. This integration enables GLake's core optimizations (memory defragmentation, IO acceleration, data deduplication, and KV cache optimization) to work transparently with existing PyTorch applications.

```mermaid
flowchart TD
    subgraph "PyTorch Application"
        PTApp["PyTorch Model Code"]
        PTTensor["torch.Tensor Operations"]
        PTCuda["torch.cuda Functions"]
    end
    
    subgraph "GLake Integration Layer"
        C10["libc10_cuda.so Replacement"]
        CudaLib["libcuda.so Interception"]
        EnvVars["Environment Variables"]
    end
    
    subgraph "GLake Core Components"
        GMLake["GMLake Memory Manager"]
        MultiPath["Multi-Path IO"]
        Dedup["Data Deduplication"]
        KVCache["KV Cache Optimization"]
    end
    
    PTApp --> PTTensor
    PTTensor --> PTCuda
    PTCuda --> C10
    C10 --> GMLake
    C10 --> MultiPath
    
    EnvVars --> GMLake
    EnvVars --> MultiPath
    EnvVars --> Dedup
    EnvVars --> KVCache
    
    CudaLib --> GMLake
    CudaLib --> MultiPath
```

Sources: [README.md:20-22](), [GMLake/docs/GMLake-tutorial.md:36-37]()

## Integration Methods

GLake provides two primary methods for integrating with PyTorch:

1. **Library Replacement**: Replace PyTorch's native CUDA libraries with GLake-optimized versions
2. **Environment Variable Configuration**: Configure GLake behavior through environment variables

### Library Replacement Method

The simplest way to integrate GLake with PyTorch is by replacing PyTorch's CUDA libraries with GLake's optimized versions:

```mermaid
flowchart LR
    subgraph "Before Integration"
        PyTorch["PyTorch"] --> OrigLib["Original libc10_cuda.so"]
        OrigLib --> CUDA["CUDA Runtime"]
    end
    
    subgraph "After Integration"
        PyTorch2["PyTorch"] --> GlakeLib["GLake libc10_cuda.so"]
        GlakeLib --> GlakeOpt["GLake Optimizations"]
        GlakeOpt --> CUDA2["CUDA Runtime"]
    end
```

To replace the PyTorch CUDA library with GLake's version:

1. Locate your PyTorch installation's library directory (typically in the Python site-packages):
   ```
   TORCH_LIB_PATH=$(python -c "import torch; print(torch.__path__[0] + '/lib')")
   ```

2. Backup the original library:
   ```
   cp $TORCH_LIB_PATH/libc10_cuda.so $TORCH_LIB_PATH/libc10_cuda.so.backup
   ```

3. Replace with GLake's library:
   ```
   cp /path/to/glake/libc10_cuda.so $TORCH_LIB_PATH/
   ```

Sources: [README.md:22](), [GMLake/docs/GMLake-tutorial.md:35-37]()

## Environment Variables for Configuration

GLake's behavior can be configured through environment variables. Below are the key environment variables for controlling GLake components when used with PyTorch:

### GMLake Environment Variables

| Environment Variable | Description | Default | Accepted Values |
|---------------------|-------------|---------|-----------------|
| `vmmDefragment` | Enable/disable memory fragment stitching | 1 (enabled) | 0 (disabled), 1 (enabled) |
| `fragment_limit` | Minimum size threshold (in bytes) for fragment stitching | 512MB | Positive integer |
| `reuseLimit` | Maximum size multiplier for reusing stitched blocks | 10 | Positive float |
| `defragment_level` | When to perform stitching operations | 0 | 0 (proactive), 1 (on-demand) |
| `auto_gc_limits` | Threshold (in GB) for garbage collection of stitched blocks | 1000 | Positive integer |

Example configuration:

```bash
# Enable GMLake with optimized settings for a specific workload
export vmmDefragment=1
export fragment_limit=268435456  # 256MB
export reuseLimit=10
export defragment_level=0
export auto_gc_limits=10000
```

Sources: [GMLake/docs/GMLake-tutorial.md:2-17](), [GMLake/docs/GMLake-tutorial.md:86-92]()

## Integration with GLake Components

### GMLake Integration

GMLake optimizes GPU memory management by stitching together memory fragments using virtual memory techniques. When integrated with PyTorch:

1. GMLake intercepts PyTorch's CUDA memory allocation calls
2. When contiguous memory is unavailable, GMLake stitches together memory fragments
3. Provides a virtual contiguous memory buffer to PyTorch
4. Transparently handles memory accesses across the stitched fragments

```mermaid
sequenceDiagram
    participant PyTorch
    participant GMLake as "GMLake Memory Manager"
    participant GPU as "GPU Memory"
    
    PyTorch->>GMLake: torch.cuda.malloc(size)
    GMLake->>GPU: Check for contiguous memory
    
    alt Memory available
        GPU-->>GMLake: Return contiguous block
        GMLake-->>PyTorch: Return memory pointer
    else Fragmented memory
        GPU-->>GMLake: No contiguous block available
        GMLake->>GPU: Find multiple fragments
        GPU-->>GMLake: Return fragment locations
        GMLake->>GMLake: Create virtual memory mapping
        GMLake-->>PyTorch: Return virtual memory pointer
    end
    
    PyTorch->>GMLake: Memory access operation
    GMLake->>GPU: Translate and execute access
    GPU-->>PyTorch: Return results
```

Sources: [README.md:55-59](), [GMLake/docs/GMLake-tutorial.md:1-17]()

### Multi-Path Integration

Multi-Path optimizes data transfer between CPU and GPU by utilizing multiple transfer paths concurrently. When integrated with PyTorch:

1. Multi-Path intercepts PyTorch's data transfer operations
2. Analyzes available transfer paths (PCIe, NVLink)
3. Distributes data transfer across multiple paths
4. Consolidates results back to the original destination

For PyTorch applications, this acceleration is especially beneficial for:
- Loading large datasets from CPU to GPU
- Checkpoint loading and saving
- Multi-GPU training with data parallelism

Sources: [README.md:61-65]()

### Data Deduplication Integration

Data deduplication identifies and shares duplicate memory across PyTorch processes, particularly useful for inference scenarios where multiple instances of the same model may be running:

1. When multiple PyTorch processes load the same model weights
2. GLake identifies duplicate tensors across processes
3. Shared memory is established for these duplicates
4. Memory consumption is significantly reduced

This is especially effective for:
- Multi-instance serving of the same model
- Parallel inference pipelines

Sources: [README.md:67-71]()

## Using PyTorch with GLake: Example Workflow

Below is an example workflow demonstrating how to use PyTorch with GLake for training:

1. Install GLake and replace the PyTorch CUDA library
2. Configure environment variables
3. Run your PyTorch training script as usual

```bash
# 1. Replace PyTorch CUDA library
cp /path/to/glake/libc10_cuda.so /path/to/pytorch/lib/

# 2. Configure environment variables for GMLake
export vmmDefragment=1
export fragment_limit=268435456  # 256MB for smaller models
export reuseLimit=10
export defragment_level=0

# 3. Run your PyTorch training script normally
python train.py
```

### Verifying Integration

To verify that GLake is correctly integrated with PyTorch, you can check the memory utilization:

```python
import torch

# Run your model
# ...

# Check memory statistics
print(torch.cuda.memory_summary())
```

With GMLake enabled, you should observe higher memory utilization efficiency (higher ratio of active memory to reserved memory) compared to standard PyTorch.

Sources: [GMLake/docs/GMLake-tutorial.md:59-102]()

## Performance Considerations

When integrating GLake with PyTorch, consider the following performance factors:

1. **Model Size**: Adjust `fragment_limit` based on model size
   - Larger models may benefit from larger fragment limits
   - Smaller models may perform better with smaller fragment limits

2. **GPU Configuration**:
   - Multi-GPU setups may require adjusting `auto_gc_limits` to avoid excessive garbage collection
   - When using many GPUs, consider increasing `fragment_limit` to reduce the number of stitching operations per GPU

3. **Training vs. Inference**:
   - For training, GMLake's memory defragmentation provides the most benefit
   - For inference, data deduplication and KV cache optimization are more impactful

4. **Memory Utilization Monitoring**:
   - Monitor the ratio of active memory to reserved memory using `torch.cuda.memory_summary()`
   - Adjust environment variables if utilization is below expected levels

Sources: [GMLake/docs/GMLake-tutorial.md:18-19](), [GMLake/docs/GMLake-tutorial.md:102-104]()

## Troubleshooting

### Common Issues

1. **Performance Degradation**:
   - If you observe performance degradation after enabling GLake, try adjusting `fragment_limit` and `defragment_level`
   - Too many stitching operations can cause overhead; increase `fragment_limit` to reduce the number of operations

2. **Memory Allocation Errors**:
   - If your application encounters CUDA out-of-memory errors even with GLake enabled, try decreasing `fragment_limit` to enable more aggressive memory defragmentation
   - Check if `vmmDefragment` is set to 1 (enabled)

3. **Stability Issues**:
   - If your application becomes unstable, ensure you're using a compatible version of GLake for your PyTorch version
   - GLake has been tested with PyTorch 1.13.1 and newer versions

Sources: [README.md:11](), [GMLake/docs/GMLake-tutorial.md:18-19]()

## Comparison: PyTorch with and without GLake

The following table summarizes the typical performance differences when using PyTorch with and without GLake integration:

| Metric | Standard PyTorch | PyTorch with GLake | Improvement |
|--------|------------------|-------------------|-------------|
| Memory Utilization | ~64% | ~88% | +24% |
| Memory Saved | Baseline | Up to 18GB (per GPU) | Significant |
| Training Throughput | Baseline | Up to 4x | Substantial |
| IO Transfer Speed | Baseline | 3-12x faster | Substantial |

These metrics are based on benchmark tests with models like OPT-1.3B and may vary depending on the specific model, hardware configuration, and workload.

Sources: [README.md:45-48](), [GMLake/docs/GMLake-tutorial.md:62](), [GMLake/docs/GMLake-tutorial.md:102]()

---

# Page: Large Model Training

# Large Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GMLake/docs/figures/batch-neox-20b.png](GMLake/docs/figures/batch-neox-20b.png)
- [GMLake/docs/figures/stra-neox-20b.png](GMLake/docs/figures/stra-neox-20b.png)
- [README.md](README.md)
- [docs/figures/glake_arch_en.png](docs/figures/glake_arch_en.png)
- [docs/figures/gmlake-wechat.jpg](docs/figures/gmlake-wechat.jpg)

</details>



This page documents how GLake optimizes large model training through memory management and IO acceleration techniques. It explains the key components and configurations that enable efficient training of large AI models by addressing memory fragmentation and IO bottlenecks. For information about large model inference optimization, see [Large Model Inference](#5.3).

## Challenges in Large Model Training

Training large AI models faces two critical technical barriers:

### Memory Wall

As model sizes continue to grow, GPU memory capacity has become a significant constraint. During training, GPU memory must simultaneously store:
- Model parameters
- Gradients for backpropagation
- Optimizer states (e.g., momentum, variance)
- Activation maps
- Temporary buffers

This creates two primary issues:
1. **Out-of-memory errors** that prevent training altogether
2. **Memory fragmentation** where freed memory becomes scattered, preventing allocation of large contiguous blocks

### IO Transmission Wall

Large model training involves massive data transfers:
- Loading mini-batches from CPU to GPU
- Transferring gradients and parameters 
- Moving tensors between GPUs in distributed training

The bandwidth limitations between CPU and GPU (typically via PCIe) create bottlenecks that significantly slow down training.

Sources: README.md

## GLake Architecture for Training

GLake provides a comprehensive solution for large model training through its layered architecture:

```mermaid
flowchart TD
    subgraph "Training Workloads"
        LLM["Large Language Models"]
        Vision["Vision Transformers"]
        Other["Other Deep Learning Models"]
    end
    
    subgraph "PyTorch Integration"
        PTIntegration["PyTorch Integration"]
        LibReplacement["Library Replacement"]
    end
    
    subgraph "GLake Core Components"
        GMLake["GMLake: Memory Defragmentation"]
        MultiPath["Multi-Path: IO Acceleration"]
        GlobalAlloc["Global Memory Allocation"]
    end
    
    subgraph "Hardware Interface"
        NVGPU["NVIDIA GPUs"]
        NVLink["NVLink Connections"]
        PCIe["PCIe Bus"]
    end
    
    LLM --> PTIntegration
    Vision --> PTIntegration
    Other --> PTIntegration
    
    PTIntegration --> GMLake
    PTIntegration --> MultiPath
    LibReplacement --> GMLake
    LibReplacement --> MultiPath
    
    GMLake --> GlobalAlloc
    MultiPath --> GlobalAlloc
    
    GlobalAlloc --> NVGPU
    GlobalAlloc --> NVLink
    GlobalAlloc --> PCIe
```

Sources: README.md

## GMLake: Memory Defragmentation

GMLake addresses the memory fragmentation problem that commonly occurs during model training. In training workflows, tensors are constantly allocated and deallocated as computation progresses through forward passes, backward passes, and optimization steps, leading to fragmented memory.

### Memory Fragmentation in Training

```mermaid
flowchart LR
    subgraph "Without GMLake"
        direction TB
        A1["Initial Memory"] --> A2["Forward Pass Allocations"]
        A2 --> A3["Backward Pass Allocations"]
        A3 --> A4["Optimizer Step"]
        A4 --> A5["Free Activations"]
        A5 --> A6["Fragmented Memory"]
        A6 --> A7["OOM Error despite\ntotal free memory"]
    end
    
    subgraph "With GMLake"
        direction TB
        B1["Initial Memory"] --> B2["Forward Pass Allocations"]
        B2 --> B3["Backward Pass Allocations"]
        B3 --> B4["Optimizer Step"]
        B4 --> B5["Free Activations"]
        B5 --> B6["Virtual Memory Stitching"]
        B6 --> B7["Continue Training"]
    end
```

### Virtual Memory Stitching Mechanism

When a training operation requires a large contiguous memory allocation but only fragmented memory is available, GMLake employs virtual memory stitching:

```mermaid
sequenceDiagram
    participant Model as Training Model
    participant GMLake as GMLake Memory Manager
    participant VM as Virtual Memory Map
    participant GPU as Physical GPU Memory
    
    Model->>GMLake: Request large tensor allocation
    GMLake->>GPU: Check for continuous free buffer
    GPU-->>GMLake: No continuous buffer available
    
    GMLake->>GPU: Identify multiple memory fragments
    GPU-->>GMLake: Return available fragments
    
    GMLake->>VM: Create virtual memory mapping
    
    loop For each fragment
        GMLake->>GPU: Allocate fragment
        GPU-->>GMLake: Return fragment address
        GMLake->>VM: Map to virtual address space
    end
    
    GMLake->>Model: Return virtual continuous buffer
    
    Note over Model,GPU: During model computation
    
    Model->>GMLake: Access tensor via virtual address
    GMLake->>VM: Translate virtual address
    VM->>GPU: Access corresponding physical fragments
    GPU-->>Model: Return data transparently
```

This mechanism allows GMLake to:
- Combine scattered memory fragments into a virtually contiguous space
- Present a unified view of memory to the training process
- Transparently handle address translation between virtual and physical memory
- Enable the allocation of large tensors even when the memory is fragmented

Sources: README.md

## Multi-Path: IO Acceleration

Multi-Path optimizes data transfers between CPU and GPU memory, significantly improving training throughput by addressing IO bottlenecks.

### IO Pathways in Training

```mermaid
flowchart LR
    subgraph "Host System"
        CPU[("CPU Memory")]
        DataLoader["PyTorch DataLoader"]
        Checkpoint["Checkpoint Manager"]
    end
    
    subgraph "GPU System"
        GPU1[("GPU 1")]
        GPU2[("GPU 2")]
        GPU3[("GPU 3")]
    end
    
    subgraph "Multi-Path System"
        PathController["Path Controller"]
        RouteSelector["Route Selector"]
        Scheduler["Transfer Scheduler"]
    end
    
    DataLoader --> CPU
    Checkpoint --> CPU
    
    CPU <-->|"Standard PCIe Path"| GPU1
    CPU <--->|"Path Selection"| PathController
    
    PathController <--> RouteSelector
    PathController <--> Scheduler
    
    RouteSelector <-->|"Indirect Path"| GPU2
    GPU2 <-->|"NVLink (High Bandwidth)"| GPU1
    
    GPU1 <-->|"NVLink"| GPU3
    GPU2 <-->|"NVLink"| GPU3
```

### Multi-Path Benefits for Training

Multi-Path optimizes data transfers by:

1. Utilizing high-bandwidth GPU-to-GPU connections like NVLink
2. Dynamically selecting optimal transfer routes based on current system state
3. Leveraging indirect paths when they offer higher throughput than direct PCIe
4. Parallelizing data transfers across multiple paths

For large model training, this means:
- Faster loading of training data batches
- Reduced I/O wait time in training loops
- More efficient checkpoint saving and loading
- 3-12x acceleration in data transfer speeds

Sources: README.md

## Integration with PyTorch

GLake integrates with PyTorch to accelerate large model training with minimal code changes.

```mermaid
flowchart TD
    subgraph "PyTorch Training Pipeline"
        DataLoader["DataLoader"]
        Model["Model Definition"]
        Optimizer["Optimizer"]
        TrainingLoop["Training Loop"]
    end
    
    subgraph "GLake Integration Points"
        MemoryMgmt["Memory Management\n(GMLake)"]
        IOAccel["IO Acceleration\n(Multi-Path)"]
        CUDAInt["CUDA Runtime Integration"]
    end
    
    DataLoader -->|"Data loading acceleration"| IOAccel
    Model -->|"Tensor allocation optimization"| MemoryMgmt
    Optimizer -->|"Parameter update optimization"| MemoryMgmt
    TrainingLoop --> CUDAInt
    
    MemoryMgmt --> CUDAInt
    IOAccel --> CUDAInt
    
    CUDAInt -->|"Optimized operations"| GPU["GPU Hardware"]
```

### Integration Methods

GLake provides two primary integration methods:

1. **Library Replacement Method**:
   - Replace the system `libcuda.so` with GLake's optimized version
   - Replace PyTorch's `libc10_cuda.so` with GLake's version

2. **PyTorch Extensions Method**:
   - Use GLake's provided Python extensions/wrappers

Both methods require minimal changes to existing PyTorch training scripts.

Sources: README.md

## Performance Benefits

GLake delivers significant performance improvements for large model training:

### Memory Optimization Results

| Metric | Without GLake | With GLake | Improvement |
|----------|--------------|-----------|-------------|
| Memory Fragmentation | 27% | <1% | ~27% reduction |
| Usable GPU Memory | Baseline | +25GB | Significant increase |
| Maximum Batch Size (10B model) | Limited by fragmentation | 4x larger | 4x increase |

### Training Throughput Improvements

| Scenario | Speedup with GLake |
|------------|---------|
| 10B Parameter Model Training | Up to 4x |
| IO-bound Training Workloads | 3-12x |

These improvements enable:
- Training larger models on the same hardware
- Using larger batch sizes for better convergence
- Reducing training time significantly
- More efficient resource utilization

Sources: README.md

## Configuration and Best Practices

To achieve optimal training performance with GLake:

### Hardware Recommendations

- Use GPUs with NVLink connections for best Multi-Path performance
- For multi-GPU setups, ensure proper NVLink topology for optimal throughput
- Balance CPU and GPU memory capacity for efficient data loading

### Software Configuration

- Configure batch size based on available memory after fragmentation reduction
- For large model training, enable both GMLake and Multi-Path components
- Monitor memory fragmentation to identify optimization opportunities

### Integration Best Practices

- Use GLake from the beginning of your training project to avoid memory layout issues
- For distributed training, ensure GLake is configured on all nodes
- When checkpointing large models, leverage Multi-Path for faster I/O operations

Sources: README.md

## Conclusion

GLake effectively addresses the two critical challenges in large model training:

1. **Memory Wall**: GMLake's virtual memory stitching virtually eliminates memory fragmentation, allowing larger models to be trained with bigger batch sizes on the same hardware.

2. **IO Transmission Wall**: Multi-Path's intelligent data routing dramatically accelerates data transfers, reducing training iteration time and improving overall throughput.

These optimizations work together to enable more efficient large model training, with up to 4x higher throughput and significantly better memory utilization.

For more information on specific components, see [GMLake: Memory Defragmentation](#2) and [Multi-Path: IO Acceleration](#3). To learn about integrating GLake with PyTorch, see [PyTorch Integration](#5.1).

Sources: README.md

---

# Page: Large Model Inference

# Large Model Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GMLake/docs/figures/batch-opt-1.3b.png](GMLake/docs/figures/batch-opt-1.3b.png)
- [GMLake/docs/figures/stra-opt-1.3b.png](GMLake/docs/figures/stra-opt-1.3b.png)
- [README.md](README.md)
- [docs/figures/glake_arch_en.png](docs/figures/glake_arch_en.png)
- [docs/figures/gmlake-wechat.jpg](docs/figures/gmlake-wechat.jpg)

</details>



This page details how GLake optimizes large language model (LLM) inference through specialized memory and I/O optimization techniques. The focus is on reducing memory usage, accelerating I/O operations, and improving overall inference performance for large models.

For information about optimizing large model training, see [Large Model Training](#5.2).

## Inference Optimization Challenges

Large language model inference faces several critical challenges that GLake addresses:

| Challenge | Description | GLake Solution |
|-----------|-------------|----------------|
| KV Cache Growth | KV cache size grows with sequence length, consuming large amounts of GPU memory | KV Cache Optimization (vTensor, LayerKV) |
| Memory Fragmentation | Dynamic allocations and deallocations lead to memory fragmentation | Memory Defragmentation (GMLake) |
| Memory Redundancy | Multiple model instances cause duplicate memory usage | Data Deduplication |
| I/O Bottlenecks | Slow data movement between CPU and GPU memory | Multi-Path I/O Acceleration |
| First Token Latency | Time to first token (TTFT) affects user experience | LayerKV CPU-GPU Management |

Sources: [README.md:16-24](), [README.md:40-44]()

## GLake Inference Optimization Architecture

GLake provides a comprehensive stack of optimizations specifically designed for LLM inference:

```mermaid
flowchart TD
    subgraph "LLM Inference Workload"
        ModelParams["Model Parameters"]
        KVCacheData["KV Cache"]
        MemoryMgmt["Memory Management"]
        DataMovement["Data Movement"]
    end
    
    subgraph "GLake Optimizations"
        KVOpt["KV Cache Optimization<br>(vTensor & LayerKV)"]
        Dedup["Data Deduplication"]
        GMLake["Memory Defragmentation<br>(GMLake)"]
        MultiPath["I/O Acceleration<br>(Multi-Path)"]
    end
    
    ModelParams --> Dedup
    KVCacheData --> KVOpt
    MemoryMgmt --> GMLake
    DataMovement --> MultiPath
    
    Dedup --> ReducedModelMem["Reduced Model<br>Memory Usage"]
    KVOpt --> OptimizedKVCache["Optimized<br>KV Cache"]
    GMLake --> MaxMemoryUtil["Maximized Memory<br>Utilization"]
    MultiPath --> FastDataTransfer["Accelerated<br>Data Transfer"]
    
    ReducedModelMem --> ImprovedInference["Improved LLM<br>Inference Performance"]
    OptimizedKVCache --> ImprovedInference
    MaxMemoryUtil --> ImprovedInference
    FastDataTransfer --> ImprovedInference
```

Sources: [README.md:27-38](), [README.md:67-71]()

## KV Cache Optimization

The KV cache (key-value cache) is a critical memory structure in transformer-based models that stores previous attention keys and values to avoid redundant computation. GLake provides two specialized solutions for KV cache optimization.

### vTensor: VMM-based KV Cache Management

vTensor is GLake's LLM serving and KV cache management system that uses Virtual Memory Management (VMM) techniques:

```mermaid
flowchart TD
    subgraph "vTensor System"
        VMM["Virtual Memory<br>Management"]
        DynamicAlloc["Dynamic Allocation"]
        MemCompaction["Memory Compaction"]
    end
    
    InferenceRequest["Inference Request"] --> TokenProcess["Token Processing"]
    TokenProcess --> AttentionLayer["Attention Layers"]
    
    AttentionLayer <--> KVCache["KV Cache"]
    KVCache --> VMM
    KVCache --> DynamicAlloc
    KVCache --> MemCompaction
    
    VMM --> VirtMapping["Virtual-to-Physical<br>Memory Mapping"]
    DynamicAlloc --> AdaptiveSize["Adaptive Size<br>Allocation"]
    MemCompaction --> ReducedFrag["Reduced<br>Fragmentation"]
    
    VirtMapping --> EffMemory["Efficient Memory<br>Usage"]
    AdaptiveSize --> EffMemory
    ReducedFrag --> EffMemory
```

Key features:
1. **Virtual Memory Stitching**: Combines fragmented physical memory regions into contiguous virtual blocks, similar to the approach used in GMLake.
2. **Dynamic Allocation**: Allocates KV cache memory based on actual needs rather than maximum possible space.
3. **Memory Compaction**: Reorganizes KV cache memory to minimize fragmentation.

Sources: [README.md:5-6](), [README.md:75-76]()

### LayerKV: CPU-GPU KV Cache Management

LayerKV is GLake's specialized CPU-GPU KV cache management system designed to decrease Time To First Token (TTFT):

```mermaid
flowchart TD
    subgraph "LayerKV System"
        CPUCache["CPU KV Cache"]
        GPUCache["GPU KV Cache"]
        TransferMgr["Transfer Manager"]
        Prefetcher["Prefetch Engine"]
    end
    
    Query["User Query"] --> TokenGen["Token Generation"]
    TokenGen <--> KVManager["KV Cache Manager"]
    
    KVManager <--> CPUCache
    KVManager <--> GPUCache
    KVManager --> TransferMgr
    KVManager --> Prefetcher
    
    CPUCache <-->|"Offload/Load"| TransferMgr
    GPUCache <-->|"Offload/Load"| TransferMgr
    Prefetcher -->|"Proactive Loading"| GPUCache
    
    TransferMgr --> OptPlacement["Optimal KV Placement"]
    Prefetcher --> ReducedLatency["Reduced TTFT"]
```

Key features:
1. **CPU-GPU Tiering**: Distributes KV cache data between CPU and GPU memory based on access patterns.
2. **Proactive Prefetching**: Predicts and prefetches required KV data before it's needed.
3. **Efficient Transfer Management**: Optimizes data movement between CPU and GPU.
4. **TTFT Optimization**: Specifically designed to reduce the time to first token, improving user experience.

Sources: [README.md:4](), [README.md:9]()

## Data Deduplication for Inference

GLake's data deduplication automatically identifies duplicate memory content across different model instances and processes:

```mermaid
flowchart TD
    subgraph "Data Deduplication"
        Detection["Content Detection"]
        Sharing["Memory Sharing"]
        RefTracking["Reference Tracking"]
    end
    
    Instance1["Model Instance 1"] --> Parameters1["Parameters"]
    Instance2["Model Instance 2"] --> Parameters2["Parameters"]
    Instance3["Model Instance 3"] --> Parameters3["Parameters"]
    
    Parameters1 --> Detection
    Parameters2 --> Detection
    Parameters3 --> Detection
    
    Detection --> Sharing
    Sharing --> RefTracking
    
    RefTracking --> SingleCopy["Single Memory Copy"]
    SingleCopy --> MemorySaving["Up to 3x Memory<br>Savings"]
```

Deduplication process:
1. **Content Detection**: Identifies identical memory content across model instances.
2. **Memory Sharing**: Enables sharing of identical content between processes.
3. **Fine-grained Blocks**: Operates at a memory block level to maximize sharing.
4. **Reference Management**: Tracks references to ensure proper memory lifecycle.

This approach allows GLake to save up to 3 times memory during inference.

Sources: [README.md:67-71](), [README.md:78]()

## Integrated Inference Optimization

For LLM inference, GLake combines its optimization technologies for comprehensive performance improvement:

```mermaid
flowchart TD
    subgraph "Inference Request Flow"
        ModelLoading["Model Loading"]
        TokenProcessing["Token Processing"]
        KVCacheAccess["KV Cache Access"]
        MemoryManagement["Memory Management"]
    end
    
    ModelLoading --> Deduplication["Data Deduplication"]
    KVCacheAccess --> KVOptimization["KV Cache Optimization"]
    MemoryManagement --> Defragmentation["Memory Defragmentation"]
    
    Deduplication --> SharedModels["Shared Model Parameters"]
    KVOptimization --> OptimizedKV["Optimized KV Cache"]
    Defragmentation --> MaxMemUtil["Maximized Memory Utilization"]
    
    SharedModels --> EnhancedCapacity["Enhanced Inference Capacity"]
    OptimizedKV --> EnhancedCapacity
    MaxMemUtil --> EnhancedCapacity
```

Benefits of integrated optimization:
1. **Reduced Memory Usage**: Through deduplication and efficient KV cache management.
2. **Maximized Memory Utilization**: Through defragmentation and virtual memory stitching.
3. **Accelerated I/O**: Through Multi-Path I/O acceleration.
4. **Improved TTFT**: Through LayerKV's CPU-GPU management.
5. **Support for Larger Models**: Enable inference for models that would otherwise not fit in GPU memory.

Sources: [README.md:55-65]()

## PyTorch Integration for Inference

GLake integrates with PyTorch to optimize LLM inference through two primary methods:

```mermaid
flowchart TD
    subgraph "Integration Methods"
        LibReplacement["Library Replacement<br>(libcuda.so/libc10_cuda.so)"]
        APIIntegration["API Integration"]
    end
    
    PyTorchApp["PyTorch Inference<br>Application"] --> Integration["Integration<br>Options"]
    
    Integration --> LibReplacement
    Integration --> APIIntegration
    
    LibReplacement --> GLake["GLake<br>Optimizations"]
    APIIntegration --> GLake
    
    GLake --> KV["KV Cache<br>Optimization"]
    GLake --> Dedup["Data<br>Deduplication"]
    GLake --> GMLake["Memory<br>Defragmentation"]
    GLake --> MP["Multi-Path<br>I/O"]
    
    KV --> OptInference["Optimized<br>Inference"]
    Dedup --> OptInference
    GMLake --> OptInference
    MP --> OptInference
```

Integration methods:
1. **Library Replacement**: Replacing the underlying CUDA or PyTorch CUDA libraries.
   ```
   # Example: Replacing PyTorch's CUDA library
   LD_PRELOAD=/path/to/glake/libc10_cuda.so python inference_script.py
   ```

2. **API Integration**: Using GLake's API for granular control over optimizations.

Sources: [README.md:21-22]()

## Performance Results

GLake significantly improves LLM inference performance:

| Metric | Improvement | Details |
|--------|-------------|---------|
| Memory Usage | Up to 3x reduction | Through data deduplication and KV cache optimization |
| I/O Transmission | 3-12x acceleration | Via Multi-Path technology |
| Inference Capability | Enhanced support | Enables large model inference on mainstream inference GPUs (A10/3090) |
| Model Conversion | Facilitated conversion | Supports converting large models to TensorRT or ONNX Runtime |

Sources: [README.md:20](), [README.md:48]()

## Example: Memory Optimization Comparison

This diagram illustrates how GLake optimizes memory usage for LLM inference compared to standard approaches:

```mermaid
flowchart TD
    subgraph "Standard Approach"
        Std_Model1["Model 1<br>Full Memory Copy"]
        Std_Model2["Model 2<br>Full Memory Copy"]
        Std_KV1["KV Cache 1<br>Fixed Size"]
        Std_KV2["KV Cache 2<br>Fixed Size"]
        Std_Frag["Memory<br>Fragmentation"]
    end
    
    subgraph "GLake Optimized"
        GLake_Model["Deduplicated<br>Model Memory"]
        GLake_KV1["Optimized KV<br>Cache 1"]
        GLake_KV2["Optimized KV<br>Cache 2"]
        GLake_Defrag["Defragmented<br>Memory"]
    end
    
    Requests["Inference<br>Requests"] --> Standard["Standard<br>Approach"]
    Requests --> GLake["GLake<br>Approach"]
    
    Standard --> Std_Model1
    Standard --> Std_Model2
    Standard --> Std_KV1
    Standard --> Std_KV2
    Standard --> Std_Frag
    
    GLake --> GLake_Model
    GLake --> GLake_KV1
    GLake --> GLake_KV2
    GLake --> GLake_Defrag
    
    Std_Model1 --> HighMemory["High Memory Usage<br>Limited Throughput"]
    GLake_Model --> LowMemory["Low Memory Usage<br>Higher Throughput"]
```

Sources: [README.md:67-71](), [GMLake/docs/figures/stra-opt-1.3b.png]()

## Real-world Case Study: Optimizing LLM Inference

When serving multiple LLM inference instances, GLake's optimizations work together to significantly improve performance:

| Scenario | Without GLake | With GLake |
|----------|---------------|------------|
| Multiple model instances | Each instance requires full memory copy | Shared memory through deduplication |
| KV cache management | Fixed-size allocations with fragmentation | Dynamic allocation with virtual memory stitching |
| Memory utilization | Low due to fragmentation | High due to GMLake defragmentation |
| IO performance | Limited by standard PCIe | Accelerated through Multi-Path |
| GPU support | Limited to high-memory GPUs | Support for A10/3090 GPUs (24GB) |

The combined effect of these optimizations allows GLake to save up to 3x memory during inference and accelerate IO transmission by 3-12x, making it possible to run larger models on mainstream inference GPUs.

Sources: [README.md:46-48]()

## Related Components

For more information about GLake's other optimization components:

- [Memory Defragmentation (GMLake)](#2)
- [IO Acceleration (Multi-Path)](#3)
- [PyTorch Integration](#5.1)
- [Large Model Training](#5.2)