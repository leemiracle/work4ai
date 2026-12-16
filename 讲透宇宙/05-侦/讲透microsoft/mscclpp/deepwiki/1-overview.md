<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/mscclpp · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure-pipelines/rccl-api-test.yml](.azure-pipelines/rccl-api-test.yml)
- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [VERSION](VERSION)
- [docs/Doxyfile](docs/Doxyfile)
- [docs/cpp_api.rst](docs/cpp_api.rst)
- [docs/index.rst](docs/index.rst)
- [docs/programming_guide.rst](docs/programming_guide.rst)
- [docs/py_api.rst](docs/py_api.rst)
- [docs/quickstart.md](docs/quickstart.md)
- [docs/tutorials/00-before-you-start.md](docs/tutorials/00-before-you-start.md)
- [pyproject.toml](pyproject.toml)
- [python/mscclpp/__init__.py](python/mscclpp/__init__.py)
- [python/test/CMakeLists.txt](python/test/CMakeLists.txt)
- [python/test/configs/mscclpp_lang_test_config.json](python/test/configs/mscclpp_lang_test_config.json)
- [src/ext/nccl/nccl.cc](src/ext/nccl/nccl.cc)

</details>



MSCCL++ (Microsoft Collective Communications Library for Parallel Processing) is a GPU-driven communication stack that redefines inter-GPU communication interfaces for scalable AI applications. It delivers a highly efficient and customizable communication stack specifically tailored to accommodate diverse performance optimization scenarios often encountered in state-of-the-art AI applications, such as LLM inference scaling. [README.md:1-27]()

Currently at version 0.8.0, MSCCL++ offers a comprehensive solution for both same-node and inter-node GPU communication with support for multiple hardware platforms including NVIDIA CUDA (Volta or later) and AMD ROCm (CDNA 2 or later). [VERSION:1](), [docs/quickstart.md:6-20]()

## Core Design Principles

MSCCL++ is built on several key architectural pillars designed to maximize throughput and minimize latency:

*   **Light-weight and multi-layer abstractions**: Provides low-level primitives close to hardware and high-level application APIs. [README.md:35-36]()
*   **1-sided 0-copy synchronous and asynchronous abstracts**: Offers fine-grained primitives like `put()`, `get()`, `signal()`, `flush()`, and `wait()`. This allows GPUs to push data to remote peers as soon as it is ready without remote-side receive instructions. [README.md:37-38]()
*   **Unified abstractions for diverse hardware**: Consistent interfaces regardless of whether the connection uses NVLink/xGMI or InfiniBand/RoCE. [README.md:39-40]()
*   **GPU-Driven Control**: Communication logic can be implemented directly inside GPU kernels, reducing CPU-GPU synchronization overhead. [README.md:55-58]()

Sources: [README.md:25-40](), [README.md:55-65]()

## System Architecture

MSCCL++ is organized into several logical layers that provide a flexible infrastructure, from high-level application APIs down to low-level hardware interfaces.

### Overall System Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        NCCL["NCCL Compatibility Layer<br/>nccl.cc"]
        PYTHON["Python API<br/>mscclpp/__init__.py"]
        CPP["C++ Core API<br/>core.hpp"]
    end
    
    subgraph "Execution Layer"
        EXECUTOR["Executor<br/>executor.hpp"]
        PLANS["ExecutionPlan<br/>execution_plan.hpp"]
        KERNELS["GPU Kernels<br/>reduce_kernel.hpp"]
    end
    
    subgraph "Communication Abstraction"
        COMM["Communicator<br/>CppCommunicator"]
        CONTEXT["Context<br/>Context"]
        CONNECTIONS["Connections<br/>Connection"]
    end
    
    subgraph "Device-Side Primitives"
        MEMORY_CH["MemoryChannel<br/>MemoryChannelDeviceHandle"]
        PORT_CH["PortChannel<br/>PortChannelDeviceHandle"]
        NVLS_CH["SwitchChannel<br/>SwitchChannelDeviceHandle"]
        SEMAPHORES["Device Semaphores<br/>DeviceSemaphore"]
        FIFO["FIFO<br/>FifoDeviceHandle"]
    end
    
    subgraph "Host-Side Services"
        PROXY["ProxyService<br/>ProxyService"]
        BOOTSTRAP["TcpBootstrap<br/>TcpBootstrap"]
        REG_MEM["RegisteredMemory<br/>RegisteredMemory"]
    end
    
    subgraph "Infrastructure"
        GPU_UTILS["GPU Utilities<br/>gpu_utils.hpp"]
        IB["InfiniBand<br/>ib.hpp"]
        ENV["Environment<br/>env.hpp"]
    end
    
    NCCL --> EXECUTOR
    PYTHON --> COMM
    CPP --> COMM
    
    EXECUTOR --> PLANS
    EXECUTOR --> KERNELS
    
    COMM --> CONTEXT
    COMM --> BOOTSTRAP
    CONTEXT --> CONNECTIONS
    CONTEXT --> REG_MEM
    
    PORT_CH --> FIFO
    FIFO --> PROXY
    MEMORY_CH --> SEMAPHORES
    
    CONNECTIONS --> IB
    GPU_UTILS --> REG_MEM
    ENV --> COMM
```

Sources: [python/mscclpp/__init__.py:23-57](), [src/ext/nccl/nccl.cc:43-65](), [README.md:55-92]()

### Communication Channel Architecture

The library utilizes "Channels" as the primary abstraction for peer-to-peer data movement.

```mermaid
graph TB
    subgraph "GPU Device Side"
        KERNEL["GPU Kernel"]
        
        subgraph "Direct Memory Channels"
            MEM_CH["MemoryChannelDeviceHandle"]
            NVLS_CH["SwitchChannelDeviceHandle"]
        end
        
        subgraph "Proxy-Based Channels"
            PORT_CH["PortChannelDeviceHandle"]
            FIFO_HANDLE["FifoDeviceHandle"]
        end
    end
    
    subgraph "Host Side"
        PROXY_SVC["ProxyService"]
        FIFO_HOST["Fifo (Host)"]
        
        subgraph "Transport Layer"
            CUDA_IPC["CudaIpcConnection"]
            IB_CONN["IbConnection"]
            NVLS_CONN["NvlsConnection"]
        end
    end
    
    KERNEL --> MEM_CH
    KERNEL --> PORT_CH
    KERNEL --> NVLS_CH
    
    MEM_CH -.->|"Direct RDMA/IPC"| CUDA_IPC
    PORT_CH --> FIFO_HANDLE
    FIFO_HANDLE --> FIFO_HOST
    FIFO_HOST --> PROXY_SVC
    
    PROXY_SVC --> IB_CONN
    NVLS_CH --> NVLS_CONN
```

Sources: [README.md:55-92](), [python/mscclpp/__init__.py:34-45]()

## Key Components

### Bootstrap and Communicator
The `TcpBootstrap` system handles initial rank discovery and process group coordination. The `Communicator` (and its Python counterpart `CppCommunicator`) orchestrates the setup of `Connections` and `RegisteredMemory`.
For details, see [Architecture Overview](#1.2).

### Proxy System and FIFO
A critical component for off-node communication. The `ProxyService` runs on the host and polls a `Fifo` (shared between GPU and CPU). When a GPU kernel pushes a trigger to the `FifoDeviceHandle`, the `ProxyService` executes the corresponding InfiniBand or network operation. [README.md:94-153]()
For details, see [Proxy System and FIFO Mechanism](#2.1).

### Transport Layers
MSCCL++ supports multiple transport mechanisms:
*   **CUDA IPC**: For intra-node GPU communication.
*   **InfiniBand (IB)**: For high-performance inter-node RDMA.
*   **NVLS (NVLink Switch)**: For hardware-accelerated multicast on supported NVIDIA platforms. [python/mscclpp/__init__.py:55]()
For details, see [Transport Layers](#3).

### Execution System
The library includes an `Executor` that can run `ExecutionPlan` objects. These plans define how collective operations (like AllReduce) are mapped to the underlying channels and kernels. [python/mscclpp/__init__.py:49-50]()
For details, see [Execution System](#5).

## Performance Context
MSCCL++ is optimized for the small-to-medium message sizes common in LLM serving (e.g., 384KB for token sampling or 48MB for prompt processing). Benchmarks show significant speedups over NCCL in these regimes for both single-node and multi-node AllReduce. [README.md:41-50]()

## Getting Started
MSCCL++ can be installed from source for both C++ and Python. Development is supported via Docker and VSCode Dev Containers. [docs/quickstart.md:38-50](), [docs/quickstart.md:109-125]()
For details, see [Getting Started](#1.1).

## Documentation Map

- **[Getting Started](#1.1)**: Installation, Docker setup, and basic usage.
- **[Architecture Overview](#1.2)**: Deep dive into the layered system design.
- **[Core Communication Infrastructure](#2)**: Details on Bootstrap, Proxy, and Memory management.
- **[Transport Layers](#3)**: IB, CUDA IPC, and NVLS implementations.
- **[Device-Side Primitives](#4)**: GPU-side handles and synchronization.
- **[Execution System](#5)**: Plans, Algorithms, and Kernels.
- **[NCCL Compatibility Layer](#6)**: Using MSCCL++ as a NCCL drop-in.
- **[Collective Communication Operations](#7)**: AllReduce and AllGather implementations.
- **[Python Interface](#8)**: High-level Python API and DSL.

Sources: [docs/index.rst:11-17](), [README.md:19-22]()

---

