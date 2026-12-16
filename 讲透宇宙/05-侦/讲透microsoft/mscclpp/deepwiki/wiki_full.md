# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/devcontainer_amd.json](.devcontainer/devcontainer_amd.json)
- [CITATION.cff](CITATION.cff)
- [VERSION](VERSION)
- [docker/base-dev-x.dockerfile](docker/base-dev-x.dockerfile)
- [docker/base-x.dockerfile](docker/base-x.dockerfile)
- [docker/build.sh](docker/build.sh)
- [docs/quickstart.md](docs/quickstart.md)
- [pyproject.toml](pyproject.toml)
- [python/mscclpp/__init__.py](python/mscclpp/__init__.py)
- [python/requirements_cuda13.txt](python/requirements_cuda13.txt)
- [python/requirements_rocm6.txt](python/requirements_rocm6.txt)
- [python/test/CMakeLists.txt](python/test/CMakeLists.txt)
- [python/test/configs/mscclpp_lang_test_config.json](python/test/configs/mscclpp_lang_test_config.json)
- [tools/install.sh](tools/install.sh)

</details>



This page provides a comprehensive guide to setting up the MSCCL++ development environment, installing the library from source, and utilizing the provided Docker and VSCode Dev Container infrastructures. MSCCL++ supports both NVIDIA (CUDA) and AMD (ROCm) GPU architectures and provides both C++ and Python interfaces.

## Prerequisites

Before installing MSCCL++, ensure your system meets the following hardware and software requirements.

### Hardware Requirements
*   **NVIDIA GPUs**: CUDA architecture 7.0 (Volta) or later. High-performance features are optimized for 8.0 (Ampere) and 9.0 (Hopper) [docs/quickstart.md:6-7]().
*   **AMD GPUs**: CDNA 2 architecture (GFX90a) or later. Optimized for CDNA 3 (GFX942) [docs/quickstart.md:6-7]().
*   **Connectivity**: Peer-to-peer connectivity (NVLink/xGMI or same PCIe switch) is required for many features [docs/quickstart.md:8-10]().
*   **RDMA**: For InfiniBand/RoCE, GPUDirect RDMA must be supported [docs/quickstart.md:35]().

### Software Requirements
*   **OS**: Ubuntu 20.04 or later [docs/quickstart.md:21-22]().
*   **Libraries**: `libnuma-dev` is required [docs/quickstart.md:24-27]().
*   **Python**: Version 3.8 or later (if building Python bindings) [docs/quickstart.md:28-30]().
*   **CMake**: Version 3.25 or later [docs/quickstart.md:57]().

**Sources:** [docs/quickstart.md:3-37](), [docs/quickstart.md:57]()

---

## Installation from Source

MSCCL++ uses CMake for its build system. The build process differs slightly between NVIDIA and AMD platforms.

### C++ Library Build

| Platform | Compiler | CMake Command Example |
| :--- | :--- | :--- |
| **NVIDIA** | Default (`g++`/`nvcc`) | `cmake -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr ..` |
| **AMD** | `hipcc` | `CXX=/opt/rocm/bin/hipcc cmake -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr ..` |

#### Build Steps:
1.  Clone the repository: `git clone https://github.com/microsoft/mscclpp.git` [docs/quickstart.md:60]().
2.  Create build directory: `mkdir -p mscclpp/build && cd mscclpp/build` [docs/quickstart.md:61]().
3.  Run CMake with desired options (see table below).
4.  Compile: `make -j$(nproc)` [docs/quickstart.md:69]().
5.  Install: `sudo make install` [docs/quickstart.md:83]().

#### Common CMake Options
*   `-DMSCCLPP_GPU_ARCHS`: Specify target architectures (e.g., `"80,90"` for A100/H100) [docs/quickstart.md:88]().
*   `-DMSCCLPP_BYPASS_GPU_CHECK=ON`: Allows building on systems without physical GPUs (e.g., CI nodes) [docs/quickstart.md:89-90]().
*   `-DMSCCLPP_BUILD_PYTHON_BINDINGS=OFF`: Disables Python module generation [docs/quickstart.md:92]().
*   `-DMSCCLPP_USE_IB=OFF`: Disables InfiniBand support [docs/quickstart.md:91]().

### Python Module Build
The Python module uses `scikit-build-core` as the backend [pyproject.toml:9](). It can be installed directly via `pip`:
```bash
# NVIDIA
pip install .
# AMD
CXX=/opt/rocm/bin/hipcc pip install .
```
**Sources:** [docs/quickstart.md:53-107](), [pyproject.toml:4-24]()

---

## Development Environment

MSCCL++ provides robust containerization support to ensure reproducible development environments.

### Docker Images
Pre-configured images are available via GitHub Container Registry (`ghcr.io`). These images include necessary drivers (OFED), MPI, and Python dependencies [docker/base-x.dockerfile:31-49](), [docker/base-dev-x.dockerfile:67-76]().

*   **NVIDIA**: `ghcr.io/microsoft/mscclpp/mscclpp:base-dev-cuda12.9` [docs/quickstart.md:45]().
*   **AMD**: `ghcr.io/microsoft/mscclpp/mscclpp:base-dev-rocm6.2` [docs/quickstart.md:47]().

### VSCode Dev Container
Contributors can use the VSCode Dev Container extension for an automated setup.
1.  **Configuration**: The environment is defined in `.devcontainer/devcontainer.json` [1-51]().
2.  **GPU Access**: The container is configured with `--gpus all` and `--ipc=host` for high-performance communication [devcontainer.json:43-45]().
3.  **Automation**: On creation, it runs `tools/install.sh` to build and install MSCCL++ within the container [devcontainer.json:50]().

#### Environment Orchestration Diagram
The following diagram illustrates how the development environment bridges the host hardware to the MSCCL++ code entities.

```mermaid
graph TD
    subgraph "Host Hardware"
        GPU["Physical GPU (NVIDIA/AMD)"]
        NIC["InfiniBand/Ethernet NIC"]
    end

    subgraph "Docker Container (.devcontainer)"
        direction TB
        B_IMG["Base Image (CUDA/ROCm)"]
        ENV["Environment Variables (MSCCLPP_HOME)"]
        DEV_USER["devuser (sudo)"]
    end

    subgraph "MSCCL++ Code Entities"
        C_COMM["CppCommunicator (python/mscclpp/__init__.py:28)"]
        C_BOOT["CppTcpBootstrap (python/mscclpp/__init__.py:44)"]
        C_TRANS["CppTransport (python/mscclpp/__init__.py:45)"]
    end

    GPU -->|"--gpus all"| B_IMG
    NIC -->|"--net=host"| B_IMG
    B_IMG --> DEV_USER
    DEV_USER --> ENV
    ENV --> C_COMM
    C_COMM --> C_BOOT
    C_COMM --> C_TRANS
```
**Sources:** [.devcontainer/devcontainer.json:1-51](), [python/mscclpp/__init__.py:23-57](), [docs/quickstart.md:38-50]()

---

## Quickstart: Python API

The Python API wraps the core C++ entities using `pybind11`. The `mscclpp` module exposes the primary classes for communication.

### Component Mapping
The Python interface maps high-level names to the underlying C++ implementation (`Cpp*` classes).

| Python Name | C++ Implementation Entity | Description |
| :--- | :--- | :--- |
| `Communicator` | `CppCommunicator` [python/mscclpp/__init__.py:28]() | Manages group communication. |
| `TcpBootstrap` | `CppTcpBootstrap` [python/mscclpp/__init__.py:44]() | Handles initial rank discovery. |
| `RegisteredMemory` | `CppRegisteredMemory` [python/mscclpp/__init__.py:40]() | Manages RDMA-registered buffers. |
| `Connection` | `CppConnection` [python/mscclpp/__init__.py:29]() | Represents a point-to-point link. |
| `Executor` | `CppExecutor` [python/mscclpp/__init__.py:49]() | Executes collective plans. |

### Data Flow for Initialization
The following diagram shows the initialization flow from a user script to the core MSCCL++ entities.

```mermaid
sequenceDiagram
    participant User as User Script
    participant Py as mscclpp Python Module
    participant Core as C++ Core (via pybind11)

    User->>Py: import mscclpp
    Py->>Core: Set MSCCLPP_HOME [python/mscclpp/__init__.py:15]
    User->>Py: TcpBootstrap(rank, size)
    Py->>Core: Instantiate CppTcpBootstrap [python/mscclpp/__init__.py:44]
    User->>Py: Communicator(bootstrap)
    Py->>Core: Instantiate CppCommunicator [python/mscclpp/__init__.py:28]
    User->>Py: RegisteredMemory(buffer, transport)
    Py->>Core: Instantiate CppRegisteredMemory [python/mscclpp/__init__.py:40]
```

**Sources:** [python/mscclpp/__init__.py:1-103](), [pyproject.toml:37-40]()

---

## Building and Running Tests

### Unit Tests
Unit tests are located in the `build/test` directory and require at least one GPU [docs/quickstart.md:129-131]().
```bash
cd build
ctest -R unit_tests
```

### Python Tests
Python tests use `pytest` and require `cupy` and `mpi4py` [python/requirements_cuda13.txt:1-5]().
```bash
pytest python/test/
```

**Sources:** [docs/quickstart.md:129-131](), [python/requirements_cuda13.txt:1-10]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/algorithm.hpp](include/mscclpp/algorithm.hpp)
- [include/mscclpp/copy_device.hpp](include/mscclpp/copy_device.hpp)
- [include/mscclpp/core.hpp](include/mscclpp/core.hpp)
- [include/mscclpp/memory_channel.hpp](include/mscclpp/memory_channel.hpp)
- [python/csrc/algorithm.cpp](python/csrc/algorithm.cpp)
- [python/csrc/ext/algorithm_collection_builder_py.cpp](python/csrc/ext/algorithm_collection_builder_py.cpp)
- [python/mscclpp/_core/algorithm.py](python/mscclpp/_core/algorithm.py)
- [python/mscclpp/ext/algorithm_collection_builder.py](python/mscclpp/ext/algorithm_collection_builder.py)
- [python/test/memory_channel_test.cu](python/test/memory_channel_test.cu)
- [python/test/port_channel_test.cu](python/test/port_channel_test.cu)
- [src/core/algorithm.cc](src/core/algorithm.cc)
- [src/core/env.cpp](src/core/env.cpp)

</details>



MSCCL++ is designed as a high-performance, GPU-driven communication stack that minimizes CPU involvement during the critical path of collective operations. The architecture is strictly layered, moving from low-level bootstrapping and transport abstractions to high-level algorithm definitions and execution plans.

## Layered Architecture Summary

The system is organized into the following logical layers:

1.  **Bootstrap Layer**: Handles initial out-of-band coordination, rank discovery, and unique ID exchange using TCP sockets.
2.  **Context & Communicator Layer**: Manages the lifecycle of the communication group, resource registration, and connection orchestration.
3.  **Transport Layer**: Abstrates hardware-specific data movement (InfiniBand, CUDA IPC, NVLink Switch).
4.  **Channel Layer**: Provides high-level abstractions (Memory, Port, and Switch channels) for data transfer and synchronization.
5.  **Execution System**: Interprets execution plans (DSL) or launches native CUDA kernels to perform collective operations.
6.  **Algorithm Abstraction**: Provides a unified interface for selecting and triggering collective algorithms (AllReduce, AllGather, etc.).

### System Data Flow and Entity Mapping

The following diagram maps the conceptual layers to specific code entities and illustrates how a collective operation flows from the host-side trigger to device-side execution.

**Entity Interaction Diagram**
```mermaid
graph TD
    subgraph "Host Space (C++/Python)"
        A["mscclpp::TcpBootstrap"] -- "initialize()" --> B["mscclpp::Communicator"]
        B -- "setup connections" --> C["mscclpp::Connection"]
        D["mscclpp::AlgorithmCollection"] -- "selectAlgorithm()" --> E["mscclpp::NativeAlgorithm / DslAlgorithm"]
        E -- "execute()" --> F["mscclpp::Executor"]
    end

    subgraph "Device Space (CUDA Kernels)"
        F -- "launch kernel" --> G["Device Kernel"]
        G -- "put/get/signal" --> H["mscclpp::MemoryChannelDeviceHandle"]
        G -- "copy/reduce" --> I["mscclpp::DeviceSemaphore"]
        H -- "RDMA/IPC" --> J["Remote GPU Memory"]
    end

    B -. "registers" .-> K["mscclpp::RegisteredMemory"]
    K -. "used by" .-> H
```
Sources: [include/mscclpp/core.hpp:29-109](), [include/mscclpp/algorithm.hpp:50-115](), [include/mscclpp/memory_channel.hpp:48-82](), [src/core/algorithm.cc:41-57]()

---

## 1. Bootstrap Layer
The `Bootstrap` class is the foundation for rank coordination. It provides basic primitives like `send`, `recv`, `allGather`, and `barrier` before the high-performance interconnects are established [include/mscclpp/core.hpp:29-87](). 

*   **TcpBootstrap**: The primary implementation using TCP sockets. It uses a `UniqueId` to allow ranks to find each other and establish a fully connected mesh for initial metadata exchange [include/mscclpp/core.hpp:109-131]().

Sources: [include/mscclpp/core.hpp:21-22](), [include/mscclpp/core.hpp:109-131]()

---

## 2. Context and Communicator Layer
The `Communicator` is the central object for the user. It orchestrates:
*   **Connection Management**: Creating `Connection` objects between ranks for specific transports.
*   **Memory Registration**: Mapping local GPU memory into `RegisteredMemory` objects that can be shared with peers [include/mscclpp/memory_channel.hpp:48-53]().

Sources: [include/mscclpp/memory_channel.hpp:48-53]()

---

## 3. Transport and Channel Layer
MSCCL++ abstracts hardware into **Channels**. Channels combine a data transport mechanism with a synchronization primitive (Semaphore).

| Channel Type | Transport Used | Primary Use Case |
| :--- | :--- | :--- |
| `MemoryChannel` | CUDA IPC / NVLink | Direct SM-driven P2P access within a node or via NVLink [include/mscclpp/memory_channel.hpp:48-53](). |
| `PortChannel` | InfiniBand (IB) | Cross-node communication using IB Verbs [include/mscclpp/algorithm.hpp:10-11](). |
| `SwitchChannel` | NVLink Switch (NVLS) | Multi-GPU multicast and reduction via hardware switch [include/mscclpp/algorithm.hpp:11-11](). |

### Device-Side Interaction
Channels provide `DeviceHandle` structures (e.g., `MemoryChannelDeviceHandle`) that are passed into CUDA kernels. These handles allow threads to perform `put()` or `get()` operations directly [python/test/memory_channel_test.cu:8-28]().

**Channel Architecture**
```mermaid
graph LR
    subgraph "Host Handle"
        MC["mscclpp::MemoryChannel"]
    end
    subgraph "Device Handle"
        MCDH["mscclpp::MemoryChannelDeviceHandle"]
    end
    subgraph "Functionality"
        P["put()"]
        S["signal() / wait()"]
        PK["putPackets()"]
    end

    MC -- "deviceHandle()" --> MCDH
    MCDH --> P
    MCDH --> S
    MCDH --> PK
```
Sources: [include/mscclpp/memory_channel.hpp:75-81](), [python/test/memory_channel_test.cu:18-25]()

---

## 4. Execution System and Algorithm Abstraction
MSCCL++ supports two types of algorithms defined by the `AlgorithmType` enum [include/mscclpp/algorithm.hpp:26-29]():

1.  **NativeAlgorithm**: C++/CUDA implementations where the user provides a `KernelFunc` to be launched [include/mscclpp/algorithm.hpp:173-188]().
2.  **DslAlgorithm**: Algorithms defined via the MSCCL++ Python DSL, which generates an `ExecutionPlan` [src/core/algorithm.cc:137-139]().

### The Executor
The `Executor` is responsible for taking an `ExecutionPlan` and managing the device-side execution state. It handles the mapping of logical ranks to physical hardware and triggers the appropriate kernels [src/core/algorithm.cc:170-178]().

### Algorithm Selection
The `AlgorithmCollection` manages a map of available algorithms indexed by the collective name (e.g., "allreduce") [src/core/algorithm.cc:85-88](). It uses an `algoSelector` to pick the best implementation based on `CollectiveRequest` parameters like message size and world size [src/core/algorithm.cc:90-102]().

**Algorithm Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant AC as mscclpp::AlgorithmCollection
    participant NA as mscclpp::NativeAlgorithm
    participant EX as mscclpp::Executor

    User->>AC: selectAlgorithm(request)
    AC-->>User: Algorithm SharedPtr
    User->>NA: execute(comm, input, output, ...)
    NA->>NA: contextInitFunc_()
    NA->>EX: execute() / kernelLaunchFunc_()
    EX->>GPU: Launch CUDA Kernel
```
Sources: [include/mscclpp/algorithm.hpp:50-115](), [src/core/algorithm.cc:41-57](), [src/core/algorithm.cc:90-102]()

---

## 5. Environment and Configuration
The library behavior is heavily influenced by environment variables managed by the `Env` class [src/core/env.cpp:48-68]().
*   **Debug/Logging**: `MSCCLPP_DEBUG`, `MSCCLPP_LOG_LEVEL` [src/core/env.cpp:49-52]().
*   **Hardware Control**: `MSCCLPP_HCA_DEVICES`, `MSCCLPP_FORCE_DISABLE_NVLS` [src/core/env.cpp:55-68]().
*   **Compatibility**: `MSCCLPP_NCCL_LIB_PATH` for fallback mechanisms [src/core/env.cpp:65-65]().

Sources: [src/core/env.cpp:48-68]()

---

# Page: Core Communication Infrastructure

# Core Communication Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/core.hpp](include/mscclpp/core.hpp)

</details>



## Purpose and Scope

This document provides an overview of the fundamental communication components that form the backbone of MSCCL++. The core infrastructure abstracts transport mechanisms, manages resources, and orchestrates inter-process communication between GPU nodes. It provides the necessary primitives for both low-latency signaling and high-throughput data movement.

For detailed coverage of specific subsystems, see the following child pages:
*   [Proxy System and FIFO Mechanism](#2.1) — Details the asynchronous GPU-to-CPU communication via triggers.
*   [Bootstrap and Rank Discovery](#2.2) — Explains the `TcpBootstrap` system for initial process group setup.
*   [Memory Registration and Management](#2.3) — Covers `RegisteredMemory` for inter-process and InfiniBand memory handling.
*   [Communicator and Connection](#2.4) — Describes the orchestration layer and transport abstractions.

## Architecture Overview

The core communication infrastructure is built around several key abstractions that work together to enable efficient GPU-to-GPU communication across different transport mechanisms.

### Core Infrastructure Components

The following diagram maps high-level functional blocks to their corresponding C++ classes and internal components.

```mermaid
graph TB
    subgraph "High-Level Orchestration"
        COMM["Communicator<br/>(src/include/communicator.hpp)"]
        CONTEXT["Context<br/>(src/include/context.hpp)"]
    end
    
    subgraph "Connection Abstraction Layer"
        CONN_BASE["Connection (base class)<br/>(include/mscclpp/connection.hpp)"]
        CUDA_IPC["CudaIpcConnection<br/>(src/connection.cc)"]
        IB_CONN["IBConnection<br/>(src/connection.cc)"]
        ETH_CONN["EthernetConnection<br/>(src/connection.cc)"]
    end
    
    subgraph "Synchronization Primitives"
        H2D_SEM["Host2DeviceSemaphore"]
        H2H_SEM["Host2HostSemaphore"] 
        D2D_SEM["MemoryDevice2DeviceSemaphore"]
        SEM_STUB["Semaphore::Impl::Stub<br/>(src/semaphore.cc)"]
    end
    
    subgraph "Memory Management"
        REG_MEM["RegisteredMemory<br/>(include/mscclpp/registered_memory.hpp)"]
        ENDPOINT["Endpoint<br/>(include/mscclpp/endpoint.hpp)"]
    end
    
    subgraph "Bootstrap & Discovery"
        BOOTSTRAP["TcpBootstrap<br/>(include/mscclpp/core.hpp)"]
        UNIQUE_ID["UniqueId<br/>(include/mscclpp/core.hpp)"]
    end
    
    COMM --> CONTEXT
    COMM --> BOOTSTRAP
    CONTEXT --> CONN_BASE
    CONTEXT --> REG_MEM
    CONTEXT --> ENDPOINT
    
    CONN_BASE --> CUDA_IPC
    CONN_BASE --> IB_CONN
    CONN_BASE --> ETH_CONN
    
    COMM --> H2D_SEM
    COMM --> H2H_SEM
    COMM --> D2D_SEM
    
    H2D_SEM --> SEM_STUB
    H2H_SEM --> SEM_STUB
    D2D_SEM --> SEM_STUB
```

**Sources:** [src/include/communicator.hpp:59-83](), [include/mscclpp/connection.hpp:18-90](), [src/include/context.hpp:38-45](), [include/mscclpp/semaphore.hpp:16-106](), [include/mscclpp/core.hpp:109-172]()

## Core Components

### Context: Resource Management Hub

The `Context` class (defined in [src/include/context.hpp:38-45]()) serves as the central resource manager. It maintains transport-specific resources and provides factory methods for creating communication primitives. It acts as a container for InfiniBand contexts and CUDA IPC streams, ensuring that resources are shared efficiently across multiple connections.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Context::Impl::ibContexts_` | InfiniBand context management | `getIbContext()` |
| `Context::Impl::ipcStreams_` | CUDA IPC stream management | `getIpcStream()` |
| `Context` | Public interface | `registerMemory()`, `createEndpoint()` |

**Sources:** [src/context.cc:46-113](), [src/include/context.hpp:38-45]()

### Communicator: High-Level Orchestration

The `Communicator` (defined in [src/include/communicator.hpp:59-83]()) provides the main interface for establishing connections and coordinating communication between processes. It utilizes the `Bootstrap` for out-of-band metadata exchange (such as memory handles or endpoint information) during the connection phase.

```mermaid
graph TB
    subgraph "Communicator Operations"
        SEND_MEM["sendMemory()"]
        RECV_MEM["recvMemory()"]
        CONNECT["connect()"]
        BUILD_SEM["buildSemaphore()"]
    end
    
    subgraph "Internal State Management"
        LAST_RECV["lastRecvItems_<br/>(std::list&lt;RecvItem&gt;)"]
        LOCAL_MEM["localRecvMemories_<br/>(std::map&lt;int, RegisteredMemory&gt;)"]
        CONN_INFO["connectionInfos_<br/>(std::map&lt;int, ConnectionInfo&gt;)"]
    end
    
    subgraph "Dependencies"
        BOOTSTRAP_DEP["Bootstrap<br/>(include/mscclpp/core.hpp)"]
        CONTEXT_DEP["Context<br/>(src/include/context.hpp)"]
    end
    
    SEND_MEM --> LOCAL_MEM
    RECV_MEM --> LAST_RECV
    CONNECT --> CONN_INFO
    BUILD_SEM --> LAST_RECV
    
    SEND_MEM --> BOOTSTRAP_DEP
    RECV_MEM --> BOOTSTRAP_DEP
    CONNECT --> CONTEXT_DEP
```

**Sources:** [src/communicator.cc:11-172](), [src/include/communicator.hpp:59-83]()

### Connection Abstractions

The `Connection` hierarchy provides a unified interface for different transport mechanisms while handling transport-specific optimizations. All connections support basic RDMA-like operations such as `write()`.

| Connection Type | Transport | Primary Use Case | Key Operations |
|----------------|-----------|------------------|----------------|
| `CudaIpcConnection` | `Transport::CudaIpc` | Same-node GPU communication | `cudaMemcpyAsync` via IPC handles |
| `IBConnection` | InfiniBand (IB) | Cross-node RDMA | `ibv_post_send` for RDMA Write |
| `EthernetConnection` | `Transport::Ethernet` | TCP-based fallback | Buffered socket `send`/`recv` |

**Sources:** [src/connection.cc:21-424](), [include/mscclpp/connection.hpp:18-90]()

### Synchronization Primitives

MSCCL++ provides specialized semaphore types for different synchronization boundaries, all inheriting from a common logic but optimized for their respective paths:

*   **Host2DeviceSemaphore**: Used for host threads to signal GPU kernels. Defined in [include/mscclpp/semaphore.hpp:16-44]().
*   **Host2HostSemaphore**: Facilitates cross-process host coordination using polling. Defined in [include/mscclpp/semaphore.hpp:47-78]().
*   **MemoryDevice2DeviceSemaphore**: Enables direct GPU-to-GPU signaling via memory operations, bypassing the CPU for low-latency synchronization. Defined in [include/mscclpp/semaphore.hpp:81-106]().

**Sources:** [src/semaphore.cc:15-198](), [include/mscclpp/semaphore.hpp:16-106]()

## Communication Flow

Establishing a connection involves an out-of-band exchange of endpoint information via the `Bootstrap` system before the high-performance data path is ready.

### Connection Establishment Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Comm as "Communicator"
    participant Bootstrap as "TcpBootstrap"
    participant Context as "Context"
    participant Conn as "Connection"
    participant Remote as "Remote Process"
    
    App->>Comm: connect(remoteRank, tag, transport)
    Comm->>Context: createEndpoint(transport)
    Context-->>Comm: localEndpoint
    
    Comm->>Bootstrap: send(localEndpoint.serialize(), remoteRank, tag)
    Bootstrap->>Remote: TCP message (UniqueId based)
    
    par Async receive
        Comm->>Bootstrap: recv(data, remoteRank, tag)
        Bootstrap-->>Comm: remoteEndpoint data
        Comm->>Context: connect(localEndpoint, remoteEndpoint)
        Context-->>Comm: Connection object
    end
    
    Context->>Conn: Instantiate transport-specific connection
    alt Transport::CudaIpc
        Conn->>Conn: CudaIpcConnection setup [src/connection.cc:42]
    else Transport::IB
        Conn->>Conn: IBConnection setup [src/connection.cc:118]
    end
    
    Comm-->>App: std::shared_future<Connection>
```

**Sources:** [src/communicator.cc:102-135](), [src/context.cc:71-111](), [include/mscclpp/core.hpp:147-172]()

## Transport Layer Abstraction

The infrastructure selects the appropriate `Connection` implementation based on the requested `Transport` type and hardware availability.

| Transport | Mechanism | Memory Requirements | Synchronization |
|-----------|-----------|-------------------|-----------------|
| **CudaIpc** | Direct GPU memory mapping | CUDA IPC handles | Stream synchronization |
| **InfiniBand** | RDMA operations | Registered host/device memory | Completion queue (CQ) polling |
| **Ethernet** | TCP socket buffering | Host buffer management | Socket blocking/async |

The transport selection logic is encapsulated within `Context::connect()`, which validates compatibility between local and remote endpoints before instantiating the concrete connection type.

**Sources:** [src/context.cc:71-111](), [src/connection.cc:42-114](), [src/connection.cc:118-133](), [src/connection.cc:233-272]()

---

# Page: Proxy System and FIFO Mechanism

# Proxy System and FIFO Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/concurrency_device.hpp](include/mscclpp/concurrency_device.hpp)
- [include/mscclpp/device.hpp](include/mscclpp/device.hpp)
- [include/mscclpp/fifo.hpp](include/mscclpp/fifo.hpp)
- [include/mscclpp/fifo_device.hpp](include/mscclpp/fifo_device.hpp)
- [include/mscclpp/packet_device.hpp](include/mscclpp/packet_device.hpp)
- [include/mscclpp/port_channel.hpp](include/mscclpp/port_channel.hpp)
- [include/mscclpp/port_channel_device.hpp](include/mscclpp/port_channel_device.hpp)
- [include/mscclpp/proxy.hpp](include/mscclpp/proxy.hpp)
- [src/core/proxy.cc](src/core/proxy.cc)
- [test/unit/fifo_tests.cu](test/unit/fifo_tests.cu)
- [test/unit/numa_tests.cc](test/unit/numa_tests.cc)

</details>



## Purpose and Scope

The Proxy System and FIFO Mechanism forms the core asynchronous communication infrastructure in MSCCL++, enabling GPU kernels to offload operations to host-side threads without blocking device execution. This system provides a thread-safe, lock-free communication channel between GPU device code and CPU host code through a shared memory FIFO queue and background proxy service.

This document covers the `Proxy` and `Fifo` classes, their device-side handles, trigger processing, and memory management. This system is the foundation for `PortChannel` operations and asynchronous RDMA transfers.

## Architecture Overview

The proxy system implements a producer-consumer pattern where GPU kernels act as producers of work items (`ProxyTrigger` objects) and a host-side proxy thread acts as the consumer that processes these triggers asynchronously.

### System Architecture

```mermaid
graph TB
    subgraph "GPU Device Side"
        KERNEL["GPU Kernel"]
        FIFO_DEV["FifoDeviceHandle"]
        TRIGGERS_GPU["ProxyTrigger Queue<br/>(GPU Memory)"]
    end
    
    subgraph "Host Side"
        FIFO_HOST["Fifo"]
        PROXY["Proxy"]
        HANDLER["ProxyHandler"]
        PROXY_THREAD["Background Thread"]
    end
    
    subgraph "Shared Memory"
        TRIGGERS_SHARED["ProxyTrigger Array<br/>(Pinned Host Memory)"]
        HEAD_PTR["Head Pointer<br/>(GPU Memory)"]
        TAIL_PTR["Tail Pointer<br/>(Host Memory)"]
        TAIL_CACHE["Tail Cache<br/>(GPU Memory)"]
    end
    
    subgraph "External Systems"
        CONNECTIONS["Connection Objects"]
        SEMAPHORES["Semaphores"]
        MEMORY["Remote Memory"]
    end
    
    KERNEL --> FIFO_DEV
    FIFO_DEV --> TRIGGERS_SHARED
    FIFO_DEV --> HEAD_PTR
    FIFO_DEV --> TAIL_CACHE
    
    FIFO_HOST --> TRIGGERS_SHARED
    FIFO_HOST --> TAIL_PTR
    PROXY --> FIFO_HOST
    PROXY --> PROXY_THREAD
    PROXY_THREAD --> HANDLER
    
    HANDLER --> CONNECTIONS
    HANDLER --> SEMAPHORES
    HANDLER --> MEMORY
```

**Sources:** [include/mscclpp/proxy.hpp:28-59](), [include/mscclpp/fifo.hpp:16-46](), [include/mscclpp/fifo_device.hpp:100-112](), [src/core/proxy.cc:20-34]()

## Core Components

### Proxy Class

The `Proxy` class manages a background thread that continuously polls a FIFO for triggers and processes them using a user-provided handler function.

| Component | Type | Purpose |
|-----------|------|---------|
| `ProxyHandler` | `std::function<ProxyHandlerResult(ProxyTrigger)>` | User-defined function to process triggers [include/mscclpp/proxy.hpp:25-25]() |
| `threadInit` | `std::function<void()>` | Optional initialization function for proxy thread (sets CUDA device/NUMA) [src/core/proxy.cc:44-49]() |
| `fifo` | `std::shared_ptr<Fifo>` | Shared FIFO instance for trigger communication [src/core/proxy.cc:31-31]() |
| `service` | `std::thread` | Background thread for processing triggers [src/core/proxy.cc:61-61]() |
| `running` | `std::atomic_bool` | Thread-safe flag to control proxy execution [src/core/proxy.cc:26-26]() |

**Sources:** [include/mscclpp/proxy.hpp:28-59](), [src/core/proxy.cc:20-51]()

### Fifo Class

The `Fifo` class provides a lock-free, thread-safe queue for `ProxyTrigger` objects using shared memory between GPU and CPU.

| Component | Type | Purpose |
|-----------|------|---------|
| `triggers` | `ProxyTrigger*` | Pinned host memory array for trigger storage [include/mscclpp/fifo_device.hpp:118-118]() |
| `head` | `uint64_t*` | GPU-side pointer tracking next write position [include/mscclpp/fifo_device.hpp:107-107]() |
| `tail` | `uint64_t*` | Host-side pointer tracking next read position [include/mscclpp/fifo_device.hpp:142-142]() |
| `tailCache` | `uint64_t*` | GPU-side cache of tail to avoid unnecessary PCIe reads [include/mscclpp/fifo_device.hpp:114-116]() |
| `size` | `int` | Fixed size of the trigger array (Default: 512) [include/mscclpp/fifo.hpp:13-13]() |

**Sources:** [include/mscclpp/fifo.hpp:16-46](), [include/mscclpp/fifo_device.hpp:96-100]()

### ProxyTrigger Structure

The `ProxyTrigger` is a 128-bit union used as a work element in the concurrent FIFO. It contains bit-fields for transfer metadata.

| Field | Bits | Purpose |
|-------|------|---------|
| `size` | 32 | Bytes of the transfer [include/mscclpp/fifo_device.hpp:41-41]() |
| `srcOffset` | 32 | Offset into source memory [include/mscclpp/fifo_device.hpp:42-42]() |
| `dstOffset` | 32 | Offset into destination memory [include/mscclpp/fifo_device.hpp:45-45]() |
| `srcMemoryId` | 9 | ID of source memory region [include/mscclpp/fifo_device.hpp:46-46]() |
| `dstMemoryId` | 9 | ID of destination memory region [include/mscclpp/fifo_device.hpp:47-47]() |
| `type` | 3 | Trigger type (Data, Flag, Sync) [include/mscclpp/fifo_device.hpp:48-48]() |
| `semaphoreId` | 10 | ID of the semaphore for signaling [include/mscclpp/fifo_device.hpp:49-49]() |
| `reserved` | 1 | Most significant bit used for polling safety [include/mscclpp/fifo_device.hpp:52-52]() |

**Sources:** [include/mscclpp/fifo_device.hpp:18-53]()

## Communication Flow

### Trigger Processing Sequence

The host-side proxy thread and device-side kernel coordinate using a specific bit-flipping protocol on the 63rd bit of the `snd` field to ensure data validity.

```mermaid
sequenceDiagram
    participant GPU as "GPU Kernel (FifoDeviceHandle)"
    participant Shared as "Shared Memory (Triggers/Tail)"
    participant Host as "Proxy Thread (Fifo/Handler)"
    
    GPU->>GPU: atomicFetchAdd(head, 1)
    GPU->>GPU: trigger.snd ^= (1 << 63) // Flip for safety
    GPU->>Shared: Write ProxyTrigger to triggers[head % size]
    
    loop Polling
        Host->>Shared: poll() -> Read triggers[tail % size]
        Note over Host: Check if fst/snd != 0
        Host->>Host: trigger.snd ^= (1 << 63) // Revert bit
        Host->>Host: result = handler(trigger)
        Host->>Shared: pop() -> Increment tail
    end
    
    GPU->>Shared: sync(head) -> Poll tail until tail > head-size
```

**Sources:** [include/mscclpp/fifo_device.hpp:106-135](), [src/core/proxy.cc:78-100](), [test/unit/fifo_tests.cu:20-27]()

## Implementation Details

### Device-Side Push and Sync

The `FifoDeviceHandle` provides the device-side interface. When a kernel calls `push()`, it increments the head atomically and writes the trigger. If the FIFO is full (head >= size + tailCache), it calls `sync()` to wait for the host to process items.

```cpp
// From include/mscclpp/fifo_device.hpp
uint64_t prevHead = atomicFetchAdd<uint64_t, scopeDevice>(head, 1, memoryOrderRelaxed);
// ... wait until freed ...
if (prevHead >= size + *tailCache) {
  sync(prevHead - size, maxSpinCount);
}
```

**Sources:** [include/mscclpp/fifo_device.hpp:106-116](), [include/mscclpp/fifo_device.hpp:153-157]()

### Proxy Service and PortChannels

The `ProxyService` acts as a high-level manager for semaphores and memory regions, providing a `ProxyHandler` that decodes triggers and performs actual data transfers (RDMA) or signaling.

| Trigger Type | Value | Action |
|--------------|-------|--------|
| `TriggerData` | `0x1` | Initiate data transfer via connection [include/mscclpp/fifo_device.hpp:19-19]() |
| `TriggerFlag` | `0x2` | Signal a semaphore [include/mscclpp/fifo_device.hpp:20-20]() |
| `TriggerSync` | `0x4` | Flush pending transfers [include/mscclpp/fifo_device.hpp:21-21]() |

**Sources:** [include/mscclpp/fifo_device.hpp:18-21](), [include/mscclpp/port_channel.hpp:27-89](), [include/mscclpp/port_channel_device.hpp:37-110]()

### NUMA and Affinity

The `Proxy` constructor automatically detects the CUDA device of the calling thread and creates an initialization function that binds the background thread to the corresponding NUMA node. This is critical for minimizing latency when the proxy accesses pinned host memory.

**Sources:** [src/core/proxy.cc:40-51](), [test/unit/numa_tests.cc:9-20]()

## Device-Side Primitives

GPU kernels interact with the proxy system through `BasePortChannelDeviceHandle` and `PortChannelDeviceHandle`. These handles wrap the `FifoDeviceHandle` to provide high-level operations like `put()`, `signal()`, and `flush()`.

| Function | Trigger Bitmask |
|----------|-----------------|
| `put()` | `TriggerData` |
| `signal()` | `TriggerFlag` |
| `putWithSignal()` | `TriggerData \| TriggerFlag` |
| `putWithSignalAndFlush()` | `TriggerData \| TriggerFlag \| TriggerSync` |
| `flush()` | `TriggerSync` |

**Sources:** [include/mscclpp/port_channel_device.hpp:37-110]()

---

# Page: Bootstrap and Rank Discovery

# Bootstrap and Rank Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/mp_unit/bootstrap_tests.cc](test/mp_unit/bootstrap_tests.cc)
- [test/mp_unit/mp_unit_tests.cc](test/mp_unit/mp_unit_tests.cc)
- [test/unit/CMakeLists.txt](test/unit/CMakeLists.txt)
- [test/unit/compile_tests.cu](test/unit/compile_tests.cu)
- [test/unit/core_tests.cc](test/unit/core_tests.cc)
- [test/unit/gpu_utils_tests.cc](test/unit/gpu_utils_tests.cc)
- [test/unit/socket_tests.cc](test/unit/socket_tests.cc)
- [test/unit/utils_internal_tests.cc](test/unit/utils_internal_tests.cc)
- [test/unit/utils_tests.cc](test/unit/utils_tests.cc)

</details>



The Bootstrap and Rank Discovery system provides the foundational mechanism for establishing initial communication between distributed MSCCL++ processes. This system enables process group formation, rank assignment, and network interface discovery before higher-level communication channels can be established.

This document covers the TCP-based bootstrap protocol and rank coordination mechanisms. For information about higher-level communication abstractions built on top of bootstrap, see [Communicator and Connection](2.4). For details about memory registration that occurs after bootstrap, see [Memory Registration and Management](2.3).

## System Overview

The bootstrap system coordinates the initial setup phase where distributed processes discover each other, establish their ranks within the process group, and exchange network addressing information. The system uses a root-coordinator pattern where rank 0 acts as a central hub for initial coordination.

## Bootstrap Coordination Flow

The coordination flow ensures that every rank in the world size eventually knows the network address of every other rank to facilitate point-to-point and collective bootstrap operations.

```mermaid
sequenceDiagram
    participant R0 as "Rank 0 (Root)"
    participant R1 as "Rank 1"
    participant R2 as "Rank 2"
    participant RN as "Rank N"
    
    Note over R0,RN: "UniqueId Creation and Distribution"
    R0->>R0: "createUniqueId()"
    Note right of R0: "Contains Root IP:Port"
    R0->>R1: "Broadcast UniqueId (via MPI/OOB)"
    R0->>R2: "Broadcast UniqueId (via MPI/OOB)"
    R0->>RN: "Broadcast UniqueId (via MPI/OOB)"
    
    Note over R0,RN: "Initial Connection to Root"
    R1->>R0: "Connect & Send ExtInfo"
    R2->>R0: "Connect & Send ExtInfo"
    RN->>R0: "Connect & Send ExtInfo"
    
    Note over R0,RN: "Root Collects All Rank Info"
    R0->>R0: "bootstrapRoot() loop"
    R0->>R0: "Collect all rankAddresses"
    
    Note over R0,RN: "Ring Formation"
    R0->>R1: "Send next rank address (R2)"
    R0->>R2: "Send next rank address (R3)"
    R0->>RN: "Send next rank address (R0)"
    
    Note over R0,RN: "AllGather Ring Setup"
    R1->>R2: "Establish ringRecvSocket"
    R2->>RN: "Establish ringRecvSocket"
    RN->>R0: "Establish ringRecvSocket"
    
    Note over R0,RN: "Exchange Peer Addresses"
    R0->>R1: "AllGather peer addresses via ring"
    R1->>R2: "Forward addresses"
    R2->>RN: "Forward addresses"
    RN->>R0: "Complete ring"
```

The bootstrap process follows a structured sequence where the root rank collects connection information from all ranks and then facilitates the formation of a communication ring for subsequent operations.

Sources: [src/bootstrap/bootstrap.cc:267-309](), [src/bootstrap/bootstrap.cc:352-423]()

## TcpBootstrap Implementation

### Core Components

The `TcpBootstrap` class provides the main interface for bootstrap operations, implemented using the pimpl idiom with `TcpBootstrap::Impl` containing the actual implementation.

```mermaid
classDiagram
    class TcpBootstrap {
        +createUniqueId() UniqueId
        +TcpBootstrap(rank, nRanks)
        +initialize(uniqueId, timeout)
        +initialize(ipPortPair, timeout)
        +send(data, size, peer, tag)
        +recv(data, size, peer, tag)
        +allGather(data, size)
        +broadcast(data, size, root)
        +barrier()
        +getRank() int
        +getNranks() int
        +getNranksPerNode() int
        -pimpl_ unique_ptr~Impl~
    }
    
    class TcpBootstrap_Impl {
        -rank_ int
        -nRanks_ int
        -nRanksPerNode_ int
        -uniqueId_ UniqueIdInternal
        -listenSockRoot_ unique_ptr~Socket~
        -listenSock_ unique_ptr~Socket~
        -ringRecvSocket_ unique_ptr~Socket~
        -ringSendSocket_ unique_ptr~Socket~
        -peerCommAddresses_ vector~SocketAddress~
        -peerSendSockets_ unordered_map
        -peerRecvSockets_ unordered_map
        +bootstrapCreateRoot()
        +bootstrapRoot()
        +establishConnections(timeout)
        +allGather(data, size)
        +netInit(ipPortPair, interface, netIfAddr)
    }
    
    class UniqueIdInternal {
        +magic uint64_t
        +addr SocketAddress
    }
    
    class Socket {
        +bind()
        +bindAndListen()
        +connect(timeout)
        +accept(listenSocket, timeout)
        +send(ptr, size)
        +recv(ptr, size)
        -fd_ int
        -state_ SocketState
        -addr_ SocketAddress
    }
    
    TcpBootstrap --> TcpBootstrap_Impl
    TcpBootstrap_Impl --> UniqueIdInternal
    TcpBootstrap_Impl --> Socket
```

The implementation manages multiple socket connections including root listener sockets, ring communication sockets, and peer-to-peer sockets for tagged communication.

Sources: [src/bootstrap/bootstrap.cc:71-126](), [src/bootstrap/bootstrap.cc:144-152]()

### UniqueId and Session Management

The bootstrap system uses `UniqueId` structures to identify and coordinate bootstrap sessions across distributed processes. In tests, rank 0 typically creates this ID and broadcasts it via MPI.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `UniqueIdInternal` | Internal representation with magic number and socket address | [src/bootstrap/bootstrap.cc:65-69]() |
| `magic` field | Random identifier for session validation | [src/bootstrap/bootstrap.cc:132]() |
| `addr` field | Root coordinator's network address | [src/bootstrap/bootstrap.cc:133]() |

Sources: [src/bootstrap/bootstrap.cc:128-142](), [src/bootstrap/bootstrap.cc:256-260](), [test/mp_unit/bootstrap_tests.cc:53-56]()

## Network Interface Discovery

### Interface Selection Algorithm

The network interface discovery system automatically selects appropriate network interfaces for communication, with fallback mechanisms for various network configurations.

```mermaid
flowchart TD
    A["netInit()"] --> B{"User specified interface?"}
    B -->|Yes| C["findInterfaces(interface)"]
    B -->|No| D{"MSCCLPP_SOCKET_IFNAME set?"}
    D -->|Yes| E["findInterfaces(socketIfname)"]
    D -->|No| F["Try InfiniBand interfaces"]
    F --> G["findInterfaces('ib')"]
    G --> H{"Found IB interfaces?"}
    H -->|No| I{"COMM_ID available?"}
    I -->|Yes| J["FindInterfaceMatchSubnet()"]
    I -->|No| K["findInterfaces('^docker,lo')"]
    J --> L{"Found matching subnet?"}
    L -->|No| K
    H -->|Yes| M["Use IB interface"]
    K --> N{"Found interfaces?"}
    N -->|No| O["Try docker interfaces"]
    O --> P["findInterfaces('docker')"]
    P --> Q{"Found docker?"}
    Q -->|No| R["Try loopback"]
    R --> S["findInterfaces('lo')"]
    C --> M
    E --> M
    S --> M
    Q -->|Yes| M
    N -->|Yes| M
    L -->|Yes| M
```

The interface selection prioritizes InfiniBand for high-performance networking, falls back to subnet matching when possible, and ultimately uses any available interface including docker and loopback.

Sources: [src/bootstrap/bootstrap.cc:311-338](), [src/bootstrap/socket.cc:301-337]()

### Socket Address Management

The system supports both IPv4 and IPv6 addressing through a unified `SocketAddress` union type. Utility functions like `SocketGetAddrFromString` facilitate address parsing.

| Address Type | Structure | Usage |
|--------------|-----------|--------|
| IPv4 | `sockaddr_in` | Standard IPv4 communication |
| IPv6 | `sockaddr_in6` | IPv6 with scope ID support |
| Generic | `sockaddr` | Family-agnostic operations |

Sources: [src/include/socket.h:24-28](), [src/bootstrap/socket.cc:225-299](), [test/unit/socket_tests.cc:17]()

## Communication Protocols

### Ring-Based AllGather

The bootstrap system implements a ring-based AllGather algorithm for exchanging data across all ranks in the process group.

```mermaid
graph LR
    R0["Rank 0"] --> R1["Rank 1"]
    R1 --> R2["Rank 2"]  
    R2 --> R3["Rank 3"]
    R3 --> R0
    
    subgraph "Internal Logic"
    L1["ringSendSocket_"]
    L2["ringRecvSocket_"]
    end
```

Each rank maintains ring send and receive sockets, enabling efficient data propagation with O(n) communication steps for n ranks.

| Operation | Implementation | Complexity |
|-----------|----------------|------------|
| AllGather | Ring-based forwarding | O(n) steps |
| Broadcast | Ring propagation from root | O(n) steps |
| Barrier | AllGather of dummy data | O(n) steps |

Sources: [src/bootstrap/bootstrap.cc:445-467](), [src/bootstrap/bootstrap.cc:469-501](), [src/bootstrap/bootstrap.cc:561](), [test/mp_unit/bootstrap_tests.cc:8-15]()

### Tagged Point-to-Point Communication

The bootstrap system provides tagged send/receive operations for arbitrary peer communication after the initial setup phase. This is used extensively in unit tests to verify connectivity.

```mermaid
sequenceDiagram
    participant S as "Sender (TcpBootstrap)"
    participant R as "Receiver (TcpBootstrap)"
    
    S->>S: "getPeerSendSocket(peer, tag)"
    S->>R: "Connect to peer listen socket"
    S->>R: "Send rank and tag"
    R->>R: "accept() on listenSock_"
    R->>R: "Receive rank and tag"
    R->>R: "Store in peerRecvSockets_"
    S->>R: "Send actual data"
    R->>R: "Receive data"
```

Sources: [src/bootstrap/bootstrap.cc:503-533](), [src/bootstrap/bootstrap.cc:551-559](), [test/mp_unit/bootstrap_tests.cc:19-43]()

## Connection Establishment Flow

### Bootstrap Phases

The complete bootstrap process consists of several coordinated phases that establish the communication infrastructure.

```mermaid
stateDiagram-v2
    [*] --> UniqueIdCreation
    UniqueIdCreation --> NetworkInit: "netInit()"
    NetworkInit --> RootCoordination: "initialize()"
    RootCoordination --> AddressCollection: "bootstrapRoot()"
    AddressCollection --> RingFormation: "establishConnections()"
    RingFormation --> PeerDiscovery: "AllGather addresses"
    PeerDiscovery --> Ready
    Ready --> [*]
    
    state NetworkInit {
        [*] --> InterfaceDiscovery: "findInterfaces()"
        InterfaceDiscovery --> SocketCreation: "listenSock_"
        SocketCreation --> [*]
    }
    
    state RootCoordination {
        [*] --> RootListener: "listenSockRoot_"
        RootListener --> ClientConnections: "accept()"
        ClientConnections --> [*]
    }
```

### Rank-per-Node Detection

The system automatically detects the number of ranks per physical node by comparing IP addresses of all ranks in the process group. This can also be verified by comparing host hashes.

| Address Family | Comparison Method | Implementation |
|----------------|-------------------|----------------|
| IPv4 | Compare `sin_addr.s_addr` | [src/bootstrap/bootstrap.cc:430-433]() |
| IPv6 | Compare `sin6_addr` and `sin6_scope_id` | [src/bootstrap/bootstrap.cc:435-438]() |
| Host Hash | `getHostHash()` | [test/mp_unit/mp_unit_tests.cc:165-179]() |

This information is crucial for optimizing intra-node vs inter-node communication strategies in higher-level components.

Sources: [src/bootstrap/bootstrap.cc:425-443](), [test/mp_unit/mp_unit_tests.cc:165-179]()

### Error Handling and Timeouts

The bootstrap system includes comprehensive error handling and timeout mechanisms to handle network failures and coordination issues.

| Error Type | Handling Strategy | Implementation |
|------------|------------------|----------------|
| Connection timeout | Exponential backoff with retries | [src/bootstrap/bootstrap.cc:352-368]() |
| Magic mismatch | Reject and retry connection | [src/bootstrap/socket.cc:620-627]() |
| Rank count mismatch | Immediate error with details | [src/bootstrap/bootstrap.cc:230-234]() |
| API Timeout | Throw `mscclpp::Error` | [test/mp_unit/bootstrap_tests.cc:98-103]() |

Sources: [src/bootstrap/bootstrap.cc:340-350](), [src/bootstrap/socket.cc:613-641](), [test/mp_unit/bootstrap_tests.cc:91-108]()

---

# Page: Memory Registration and Management

# Memory Registration and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/gpu.hpp](include/mscclpp/gpu.hpp)
- [include/mscclpp/gpu_data_types.hpp](include/mscclpp/gpu_data_types.hpp)
- [include/mscclpp/gpu_utils.hpp](include/mscclpp/gpu_utils.hpp)
- [python/mscclpp/utils.py](python/mscclpp/utils.py)
- [src/core/executor/execution_kernel.cu](src/core/executor/execution_kernel.cu)
- [src/core/include/execution_kernel.hpp](src/core/include/execution_kernel.hpp)
- [src/ext/collectives/allreduce/allreduce_packet.cu](src/ext/collectives/allreduce/allreduce_packet.cu)
- [src/ext/collectives/include/allreduce/common.hpp](src/ext/collectives/include/allreduce/common.hpp)
- [src/ext/nccl/datatype_conversion.hpp](src/ext/nccl/datatype_conversion.hpp)
- [test/torch/memory_report.py](test/torch/memory_report.py)

</details>



## Purpose and Scope

This page documents the memory registration and management system in MSCCL++, which is fundamental for enabling efficient data sharing across different GPUs and nodes in a distributed system. Memory registration makes GPU memory accessible by remote processes and devices, which is essential for collective communication operations.

The system supports multiple transport mechanisms:
- CUDA IPC for same-node GPU communication.
- InfiniBand for high-performance network communication.
- NVLS (NVLink Switch) for high-bandwidth multicast GPU communication.

For details on the specific transport implementations, see [Transport Layers](#3) and its subpages.

Sources: [src/registered_memory.cc:46-105](), [src/include/registered_memory.hpp:14-69]()

## Memory Registration Architecture

### Core Components

The central class is `RegisteredMemory`, which encapsulates memory allocation and makes it accessible through various transport mechanisms. Its implementation (`RegisteredMemory::Impl`) holds metadata required for cross-process and cross-node mapping.

- **Data pointer**: The virtual address that can be accessed.
- **Original data pointer**: The initial memory address registered.
- **Size**: The size of the registered memory.
- **Host hash**: A hash identifying the host to detect if remote mapping is needed.
- **PID hash**: A hash identifying the process.
- **Transport flags**: Bitmask of supported transport mechanisms.
- **TransportInfo entries**: Details required for each transport (e.g., IB MR info or CUDA IPC handles).

#### Memory Registration Architecture Diagram

```mermaid
graph TD
    subgraph "mscclpp::RegisteredMemory"
        RM["RegisteredMemory Class"]
        Impl["RegisteredMemory::Impl"]
        TransInfo["TransportInfo (Union)"]
    end
    
    subgraph "Memory Properties"
        Data["data (void*)"]
        OrigData["originalDataPtr (void*)"]
        Size["size (size_t)"]
        HostHash["hostHash (uint64_t)"]
        PidHash["pidHash (uint64_t)"]
        Transports["transports (Transport)"]
    end
    
    subgraph "Transport Specifics"
        CudaIpc["CudaIpc (struct)"]
        IB["Ib (struct)"]
        NVLS["Nvls (struct)"]
    end
    
    RM --> Impl
    Impl --> Data
    Impl --> OrigData
    Impl --> Size
    Impl --> HostHash
    Impl --> PidHash
    Impl --> Transports
    Impl --> TransInfo
    
    TransInfo -->|"Member"| CudaIpc
    TransInfo -->|"Member"| IB
    TransInfo -->|"Member"| NVLS
    
    CudaIpc --> CudaHandle["cudaIpcBaseHandle\noffsetFromBase"]
    IB --> IBMr["ibMr (void*)\nibMrInfo"]
    NVLS --> ShareHandle["shareableHandle\noffsetFromBase"]
```

Sources: [src/include/registered_memory.hpp:14-69](), [src/registered_memory.cc:46-105]()

### TransportInfo Structure

The `TransportInfo` structure holds transport-specific information using a union to efficiently store different data for each transport type:

| Transport Type | Stored Information | File Reference |
|----------------|-------------------|----------------|
| CUDA IPC       | `cudaIpcMemHandle_t` and `size_t` offset | [src/include/registered_memory.hpp:20-23]() |
| InfiniBand     | `IbMr` pointer and `IbMrInfo` | [src/include/registered_memory.hpp:25-28]() |
| NVLS           | `CUmemGenericAllocationHandle` and `size_t` offset | [src/include/registered_memory.hpp:30-33]() |

Sources: [src/include/registered_memory.hpp:16-42]()

## Registration Process

### How Memory is Registered

The memory registration process differs based on the transport mechanism requested during the `RegisteredMemory` construction.

#### Memory Registration Process Diagram

```mermaid
flowchart TD
    Start["RegisteredMemory::RegisteredMemory()"]
    --> CheckTransports["Iterate requested Transport flags"]
    
    CheckTransports -->|"Transport::CudaIpc"| CudaIPC["Register for CUDA IPC"]
    CheckTransports -->|"Transport::IB0-IB7"| IB["Register for InfiniBand"]
    
    CudaIPC --> GetAddrRange["cuMemGetAddressRange()"]
    --> CheckCuMemMap["isCuMemMapAllocated()"]
    
    CheckCuMemMap -->|"Yes"| CuMemMap["cuMemRetainAllocationHandle()\ncuMemExportToShareableHandle()"]
    CheckCuMemMap -->|"No"| CudaIpcGet["cudaIpcGetMemHandle()"]
    
    CuMemMap --> StoreCudaInfo["Store in TransportInfo::cudaIpc"]
    CudaIpcGet --> StoreCudaInfo
    
    IB --> IbReg["IbContext::registerMr()\nStore in TransportInfo::ib"]
    
    StoreCudaInfo --> FinishReg["Registration Complete"]
    IbReg --> FinishReg
```

Sources: [src/registered_memory.cc:46-105]()

### CUDA IPC Registration

For CUDA IPC transport, memory registration involves:
1. Obtaining the base address and size with `cuMemGetAddressRange` [src/registered_memory.cc:54-54]().
2. Checking if the memory was allocated with `cuMemMap` using `isCuMemMapAllocated` [src/registered_memory.cc:58-58]().
3. For `cuMemMap` allocated memory (often used for NVLS or symmetric memory):
   - Retaining the allocation handle via `cuMemRetainAllocationHandle` [src/registered_memory.cc:63-63]().
   - Exporting to a shareable handle (file descriptor) via `cuMemExportToShareableHandle` [src/registered_memory.cc:64-65]().
4. For regular CUDA memory:
   - Getting a CUDA IPC handle with `cudaIpcGetMemHandle` [src/registered_memory.cc:75-75]().

Sources: [src/registered_memory.cc:52-84]()

### InfiniBand Registration

For InfiniBand transport(s), registration involves:
1. Accessing the `IbContext` corresponding to the requested IB device index [src/registered_memory.cc:90-91]().
2. Registering the memory region with `ibCtx->registerMr(ptr, size)` [src/registered_memory.cc:92-92]().
3. Storing the resulting `IbMr` pointer and `IbMrInfo` in the `TransportInfo` structure [src/registered_memory.cc:93-94]().

Sources: [src/registered_memory.cc:86-105]()

## Memory Serialization and Deserialization

### Serialization Process

To share registered memory references across processes, MSCCL++ serializes the metadata into a byte vector.

```mermaid
sequenceDiagram
    participant Src as "Source Process"
    participant Dst as "Destination Process"
    
    Src->>Src: RegisteredMemory::serialize()
    Note over Src: Writes hostHash, pidHash, transports,<br/>originalDataPtr, and TransportInfo array.
    Src->>Dst: Transport serialized vector<uint8_t>
    Dst->>Dst: RegisteredMemory::deserialize()
    Note over Dst: If same host but different PID,<br/>maps CUDA IPC handles.
```

The serialization process captures all fields in `RegisteredMemory::Impl`, including the `TransportInfo` array for all active transports.

Sources: [src/registered_memory.cc:120-162]()

### Deserialization Process

When `deserialize()` is called in another process, the system determines the local virtual address:
- **Same process**: Uses the `originalDataPtr` directly [src/registered_memory.cc:184-184]().
- **Same host, different process**: Performs a local mapping of the IPC handle [src/registered_memory.cc:190-276]().
  - For `cuMemMap` memory: Uses `cuMemImportFromShareableHandle` and `cuMemMap` [src/registered_memory.cc:210-223]().
  - For regular memory: Uses `cudaIpcOpenMemHandle` [src/registered_memory.cc:253-253]().
- **Different host**: Sets the local `data` pointer to `nullptr` [src/registered_memory.cc:187-187](). Remote access is handled by the transport layer (e.g., InfiniBand) using the stored `IbMrInfo`.

Sources: [src/registered_memory.cc:164-276]()

## GPU Memory Allocation Utilities

### GpuBuffer Class

MSCCL++ provides the `GpuBuffer` class for efficient GPU memory allocation. It abstractly handles the differences between NVIDIA (CUDA) and AMD (HIP) platforms.

| Feature | Implementation Detail | File Reference |
|---------|-----------------------|----------------|
| Allocation | `detail::gpuCalloc` or `gpuCallocPhysical` | [include/mscclpp/gpu_utils.hpp:149-157]() |
| NVLS Support | Uses `gpuCallocPhysical` if NVLS is available | [include/mscclpp/gpu_utils.hpp:240-244]() |
| AMD Uncached | Uses `gpuCallocUncached` for low-latency visibility | [include/mscclpp/gpu_utils.hpp:152-153]() |

Sources: [include/mscclpp/gpu_utils.hpp:223-278](), [src/gpu_utils.cc:47-146]()

### Memory Allocation Types

MSCCL++ supports several specialized allocation strategies:

| Allocation Type | Function | Usage |
|----------------|----------|-------|
| Standard GPU | `gpuCalloc` | Regular zero-initialized device memory. |
| Host Pinned | `gpuCallocHost` | Pinned host memory (e.g., for Proxy FIFOs). |
| Physical (NVLS) | `gpuCallocPhysical` | Uses `cuMemCreate` for granular multicast mapping. |
| AMD Uncached | `gpuCallocUncached` | Coherent memory for ROCm platforms. |

Sources: [src/gpu_utils.cc:47-146](), [include/mscclpp/gpu_utils.hpp:59-187]()

## NVLS Memory Management

For systems supporting NVLS (NVLink Switch), memory must be allocated as "physical" chunks that can be bound to a multicast group.

```mermaid
flowchart TD
    Alloc["gpuCallocPhysical()"]
    --> CreateMC["CUmulticastObject (via NvlsConnection)"]
    --> Bind["cuMulticastBindMem()"]
    --> Map["cuMemMap() to Virtual Address"]
    --> Access["cuMemSetAccess()"]
```

NVLS management ensures that memory is aligned to the required granularity (`cuMemGetAllocationGranularity`) and exported as shareable handles for other GPUs in the switch fabric.

Sources: [src/nvls.cc:19-280](), [include/mscclpp/gpu_utils.hpp:154-157]()

## Memory Cleanup

The `RegisteredMemory` destructor ensures that any IPC handles opened during deserialization are properly closed to prevent resource leaks.

1. If `cuMemMap` was used: Unmaps the address and releases the imported handle [src/registered_memory.cc:285-294]().
2. If `cudaIpcOpenMemHandle` was used: Calls `cudaIpcCloseMemHandle` [src/registered_memory.cc:298-298]().
3. Closes any open file descriptors in `TransportInfo` [src/registered_memory.cc:302-302]().

Sources: [src/registered_memory.cc:278-305]()

## Memory Registration in the MSCCL++ Architecture

Memory management bridges the gap between high-level communication plans and low-level hardware transports.

```mermaid
graph TD
    subgraph "Execution Layer"
        Exec["ExecutionKernel"]
        Op["Operation (PUT/GET)"]
    end
    
    subgraph "Memory Layer"
        RegMem["RegisteredMemory"]
        GpuBuf["GpuBuffer"]
    end
    
    subgraph "Transport Layer"
        CudaIpc["CUDA IPC Transport"]
        IB["IB Transport"]
    end
    
    Exec --> Op
    Op -->|"Uses Data Ptr"| RegMem
    RegMem -->|"Wraps"| GpuBuf
    RegMem -->|"Provides Handles to"| CudaIpc
    RegMem -->|"Provides MR to"| IB
```

Sources: [src/core/include/execution_kernel.hpp:128-180](), [src/registered_memory.cc]()

---

# Page: Communicator and Connection

# Communicator and Connection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/core.hpp](include/mscclpp/core.hpp)
- [test/mp_unit/communicator_tests.cu](test/mp_unit/communicator_tests.cu)
- [test/mp_unit/ib_tests.cu](test/mp_unit/ib_tests.cu)
- [test/mp_unit/memory_channel_tests.cu](test/mp_unit/memory_channel_tests.cu)
- [test/mp_unit/mp_unit_tests.hpp](test/mp_unit/mp_unit_tests.hpp)
- [test/mp_unit/port_channel_tests.cu](test/mp_unit/port_channel_tests.cu)

</details>



## Purpose and Scope

This document describes the high-level orchestration layer (`Communicator`) and transport abstraction layer (`Connection`) that form the foundation of MSCCL++'s communication infrastructure. The `Communicator` provides a simplified interface for establishing connections and managing memory across ranks, while `Connection` abstractions encapsulate different transport mechanisms including CUDA IPC, InfiniBand, and Ethernet.

For lower-level transport implementation details, see [InfiniBand Transport](3.1), [CUDA IPC Transport](3.2), and [Ethernet details](3.3). For the bootstrap coordination system, see [Bootstrap and Rank Discovery](2.2). For memory management specifics, see [Memory Registration and Management](2.3).

## Communicator Architecture

The `Communicator` class serves as the primary orchestration layer, providing a unified interface for establishing connections, exchanging memory registrations, and building synchronization primitives across distributed ranks.

### Communicator Class Structure
```mermaid
classDiagram
    class Communicator {
        +bootstrap() Bootstrap
        +context() Context  
        +registerMemory(ptr, size, transports) RegisteredMemory
        +sendMemory(memory, remoteRank, tag) void
        +recvMemory(remoteRank, tag) shared_future~RegisteredMemory~
        +connect(localConfig, remoteRank, tag) shared_future~Connection~
        +buildSemaphore(connection, remoteRank, tag) shared_future~Semaphore~
        +remoteRankOf(connection) int
        +tagOf(connection) int
    }
    
    class CommunicatorImpl["Communicator::Impl"] {
        +bootstrap_ : shared_ptr~Bootstrap~
        +context_ : shared_ptr~Context~
        +connectionInfos_ : unordered_map~Connection*, ConnectionInfo~
        +lastRecvItems_ : unordered_map~pair~int,int~, BaseRecvItem~
        +localRecvMemories_ : unordered_map~int, list~LocalRecvMemory~~
        +setLastRecvItem(remoteRank, tag, item) void
        +getLastRecvItem(remoteRank, tag) BaseRecvItem
    }
    
    class Bootstrap {
        <<abstract>>
        +getRank() int
        +send(data, size, peer, tag) void
        +recv(data, size, peer, tag) void
        +allGather(allData, size) void
        +barrier() void
    }
    
    class Context {
        +registerMemory(ptr, size, transports) RegisteredMemory
        +createEndpoint(config) Endpoint
        +connect(localEndpoint, remoteEndpoint) Connection
    }
    
    class ConnectionInfo {
        +remoteRank : int
        +tag : int
    }
    
    Communicator --> CommunicatorImpl : pimpl_
    CommunicatorImpl --> Bootstrap : bootstrap_
    CommunicatorImpl --> Context : context_
    CommunicatorImpl --> ConnectionInfo : connectionInfos_
```
**Sources**: [include/mscclpp/core.hpp:29-106](), [include/mscclpp/core.hpp:424-486](), [test/mp_unit/communicator_tests.cu:34-35]()

The `Communicator::Impl` manages the state necessary for asynchronous rank coordination:

| Component | Purpose |
|-----------|---------|
| `bootstrap_` | Coordinates initial rank discovery and data exchange via TCP sockets or other implementations. |
| `context_` | Manages transport resources and endpoint creation. |
| `connectionInfos_` | Maps connection objects to their remote rank and tag for identification. |
| `lastRecvItems_` | Tracks pending asynchronous receive operations to ensure ordering. |
| `localRecvMemories_` | Handles self-to-self memory operations (loopback). |

**Sources**: [include/mscclpp/core.hpp:424-486]()

## Connection Abstraction Layer

The `Connection` base class provides a transport-agnostic interface for data transfer operations. It supports both CPU-driven and device-triggered operations.

### Connection Inheritance
```mermaid
classDiagram
    class Connection {
        <<abstract>>
        +transport() Transport
        +remoteTransport() Transport
        +write(dst, dstOffset, src, srcOffset, size) void
        +updateAndSync(dst, dstOffset, src, newValue) void
        +flush(timeoutUsec) void
        +localDevice() Device
        +getMaxWriteQueueSize() int
    }
    
    class CudaIpcConnection {
        +transport() Transport::CudaIpc
        +write() void
    }
    
    class IBConnection {
        +transport() Transport::IB
        +write() void
    }
    
    class EthernetConnection {
        +transport() Transport::Ethernet
        +write() void
    }
    
    Connection <|-- CudaIpcConnection
    Connection <|-- IBConnection  
    Connection <|-- EthernetConnection
```
**Sources**: [include/mscclpp/core.hpp:339-398](), [test/mp_unit/mp_unit_tests.hpp:117-118]()

### Transport-Specific Implementations

Each connection type implements the abstract interface for its specific transport:

*   **CudaIpcConnection**: Used for same-node GPU-to-GPU communication. It leverages CUDA IPC handles and `cudaMemcpyAsync` for high-speed transfers within a single node. [test/mp_unit/communicator_tests.cu:51-52]()
*   **IBConnection**: Used for cross-node RDMA communication. It manages InfiniBand Queue Pairs (`IbQp`) and Memory Regions (`IbMr`). [test/mp_unit/ib_tests.cu:42-43]()
*   **EthernetConnection**: Used for standard TCP/socket-based communication when RDMA or IPC is unavailable. [test/mp_unit/communicator_tests.cu:57-58]()

## Context and Connection Establishment

The `Context` class bridges the gap between the `Communicator` and raw `Connection` objects. It is responsible for creating endpoints based on hardware configuration and connecting them.

### Connection Data Flow
```mermaid
flowchart TD
    Context["Context"] --> CreateEndpoint["createEndpoint(config)"]
    Context --> RegisterMemory["registerMemory(ptr, size, transports)"]
    Context --> ConnectEndpoints["connect(localEndpoint, remoteEndpoint)"]
    
    CreateEndpoint --> Endpoint["Endpoint"]
    RegisterMemory --> RegMem["RegisteredMemory"]
    
    ConnectEndpoints --> TransportCheck{"Transport Type?"}
    
    TransportCheck -->|"Transport::CudaIpc"| CudaIpcConn["CudaIpcConnection"]
    TransportCheck -->|"Transport::IB"| IBConn["IBConnection"] 
    TransportCheck -->|"Transport::Ethernet"| EthConn["EthernetConnection"]
```
**Sources**: [include/mscclpp/core.hpp:424-445](), [test/mp_unit/communicator_tests.cu:46-61]()

## Communication Workflow

The typical workflow for establishing and using connections involves coordination between `Communicator`, `Bootstrap`, and `Context`.

### Establishment Sequence
```mermaid
sequenceDiagram
    participant App as "Application"
    participant Comm as "Communicator"
    participant Bootstrap as "Bootstrap"
    participant Context as "Context"
    participant Conn as "Connection"
    
    App->>Comm: connect(transport, remoteRank, tag)
    Comm->>Context: createEndpoint(config)
    Context-->>Comm: localEndpoint
    
    Comm->>Bootstrap: send(localEndpoint.serialize(), size, remoteRank, tag)
    
    par Async Future Creation
        Comm-->>App: shared_future<Connection>
    and Background Resolution
        Bootstrap->>Bootstrap: recv(remoteEndpointData, size, remoteRank, tag)
        Comm->>Context: connect(localEndpoint, remoteEndpoint)
        Context-->>Comm: connection
    end
    
    App->>App: connection.get()
    App->>Conn: write(dst, dstOffset, src, srcOffset, size)
    App->>Conn: flush()
```
**Sources**: [include/mscclpp/core.hpp:463-465](), [test/mp_unit/communicator_tests.cu:46-70](), [test/mp_unit/communicator_tests.cu:155-167]()

## Memory and Semaphore Integration

The `Communicator` facilitates the exchange of `RegisteredMemory` and the construction of `Semaphore` objects across ranks. This is essential for building higher-level primitives like `MemoryChannel` and `PortChannel`.

| Function | Purpose |
|----------|---------|
| `registerMemory` | Registers a local buffer for a specific transport (e.g., IB, IPC). [test/mp_unit/communicator_tests.cu:77]() |
| `sendMemory` | Sends the serialized metadata of a `RegisteredMemory` to a remote rank. [test/mp_unit/communicator_tests.cu:81]() |
| `recvMemory` | Receives metadata and reconstructs a `RegisteredMemory` handle for a remote buffer. [test/mp_unit/communicator_tests.cu:82]() |
| `buildSemaphore` | Creates a synchronized `Semaphore` using an established `Connection`. [test/mp_unit/port_channel_tests.cu:68]() |

### Semaphore Building Logic
```mermaid
flowchart LR
    subgraph "Memory Exchange"
        RegMem["registerMemory()"] --> SendMem["sendMemory()"]
        SendMem --> Bootstrap1["Bootstrap::send()"]
        RecvMem["recvMemory()"] --> Bootstrap2["Bootstrap::recv()"]
    end
    
    subgraph "Semaphore Building"
        BuildSem["buildSemaphore()"] --> Conn["Connection"]
        BuildSem --> Bootstrap3["Bootstrap::send(stub)"]
        Bootstrap4["Bootstrap::recv()"] --> Sem["Semaphore"]
    end
```
**Sources**: [test/mp_unit/communicator_tests.cu:73-90](), [test/mp_unit/port_channel_tests.cu:68-74]()

---

# Page: Transport Layers

# Transport Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/switch_channel.hpp](include/mscclpp/switch_channel.hpp)
- [python/csrc/switch_channel_py.cpp](python/csrc/switch_channel_py.cpp)
- [python/mscclpp_benchmark/allreduce.cu](python/mscclpp_benchmark/allreduce.cu)
- [python/test/nvls_test.cu](python/test/nvls_test.cu)

</details>



The transport layers in MSCCL++ provide the fundamental communication mechanisms for data transfer between processes and devices. This system abstracts different network and inter-device communication protocols through a common `Connection` interface, enabling efficient data movement across CUDA IPC, InfiniBand, and NVLink Switch (NVLS) transports.

For device-side communication primitives that use these transports, see [Device-Side Primitives](#4). For the higher-level orchestration layer that manages these connections, see [Communicator and Connection](#2.4).

## Transport Architecture Overview

The transport layer implements a design where transport-specific connection types provide a unified interface for data operations regardless of the underlying hardware mechanism. While the base `Connection` class defines the standard host-side interface, specialized handles like `SwitchChannelDeviceHandle` or `MemoryChannelDeviceHandle` are used for direct device-side operations.

### Connection and Channel Entity Mapping

```mermaid
graph TD
    subgraph "Host Space (C++ Classes)"
        C[Connection]
        NC[NvlsConnection]
        SC[SwitchChannel]
    end

    subgraph "Device Space (CUDA Kernels)"
        MCDH["MemoryChannelDeviceHandle"]
        SCDH["SwitchChannelDeviceHandle"]
    end

    subgraph "Transport Implementations"
        IB["InfiniBand (IbQp/IbMr)"]
        IPC["CUDA IPC"]
        NVLS["NVLink Switch (Multicast)"]
    end

    C --> IB
    C --> IPC
    NC --> NVLS
    SC --> SCDH
    MCDH -.-> C
    SCDH -.-> NC
```
Sources: [include/mscclpp/switch_channel.hpp:14-28](), [include/mscclpp/switch_channel.hpp:30-47](), [python/mscclpp_benchmark/allreduce.cu:127-130]()

## Supported Transport Types

MSCCL++ supports three primary transport types, each optimized for specific hardware topologies:

| Transport | Use Case | Key Code Entities | Child Page |
|-----------|----------|-------------------|------------|
| **InfiniBand (IB)** | High-performance inter-node | `IbCtx`, `IbMr`, `IbQp` | [InfiniBand (IB) Transport](#3.1) |
| **CUDA IPC** | Same-node GPU-to-GPU | `CudaIpcConnection` | [CUDA IPC Transport](#3.2) |
| **NVLS** | NVLink Switch Multicast | `NvlsConnection`, `SwitchChannel` | [NVLS (NVLink Switch) Transport](#3.3) |

### InfiniBand (IB) Transport
The IB transport handles high-performance RDMA communication. It manages InfiniBand Contexts (`IbCtx`), Memory Regions (`IbMr`), and Queue Pairs (`IbQp`) to facilitate direct hardware-offloaded data transfers between nodes.
For details, see [InfiniBand (IB) Transport](#3.1).

### CUDA IPC Transport
CUDA Inter-Process Communication is used for high-bandwidth, low-latency data transfers between GPUs on the same node. It allows one process to open a memory handle from another process for direct peer-to-peer access.
For details, see [CUDA IPC Transport](#3.2).

### NVLS (NVLink Switch) Transport
NVLS leverages NVIDIA's Virtual Link Switch hardware to perform multicast operations. This transport uses `NvlsConnection` to manage multicast groups and `SwitchChannel` to provide device-side handles for `multimem` instructions.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Conn as "NvlsConnection"
    participant Dev as "SwitchChannelDeviceHandle"
    
    App->>Conn: bindAllocatedMemory(devicePtr, size)
    Conn-->>App: SwitchChannel
    App->>Dev: deviceHandle()
    Note over Dev: Inside CUDA Kernel
    Dev->>Dev: multimemLoadReduce()
    Dev->>Dev: multimemStore()
```
Sources: [include/mscclpp/switch_channel.hpp:42-42](), [python/test/nvls_test.cu:42-45]()

For details, see [NVLS (NVLink Switch) Transport](#3.3).

## Device-Side Integration

Transports are often consumed on the device through "Channels". For example, `MemoryChannelDeviceHandle` provides `read`, `write`, and `signal/wait` primitives that abstract the underlying transport for the GPU kernel.

```cpp
// Example of transport usage in a kernel via MemoryChannelDeviceHandle
// [python/mscclpp_benchmark/allreduce.cu:153-160]
val = memChans[peerIdx].read<int4>(indexOffset4 + idx);
tmp = add_vectors<TYPE>(tmp, val);
memChans[peerIdx].write<int4>(indexOffset4 + idx, tmp);
```

Similarly, NVLS operations use specialized device handles to invoke hardware multicast:
```cpp
// Example of NVLS multicast usage in a kernel
// [python/test/nvls_test.cu:43-44]
mscclpp::f32x4 val = mscclpp::SwitchChannelDeviceHandle::multimemLoadReduce(mc_ptr + idx);
mscclpp::SwitchChannelDeviceHandle::multimemStore(val, mc_ptr + idx);
```

Sources: [python/mscclpp_benchmark/allreduce.cu:153-160](), [python/test/nvls_test.cu:43-44]()

## Connection Lifecycle

Connections are typically established during the initialization phase of a `Communicator`. For collective-specific transports like NVLS, the `connectNvlsCollective` function orchestrates the setup across all participating ranks.

```cpp
// [include/mscclpp/switch_channel.hpp:60-61]
std::shared_ptr<NvlsConnection> connectNvlsCollective(
    std::shared_ptr<Communicator> comm, 
    std::vector<int> allRanks, 
    size_t bufferSize);
```

Sources: [include/mscclpp/switch_channel.hpp:60-61]()

---

# Page: InfiniBand (IB) Transport

# InfiniBand (IB) Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/communicator.cc](src/core/communicator.cc)
- [src/core/connection.cc](src/core/connection.cc)
- [src/core/endpoint.cc](src/core/endpoint.cc)
- [src/core/gpu_utils.cc](src/core/gpu_utils.cc)
- [src/core/ib.cc](src/core/ib.cc)
- [test/mp_unit/communicator_tests.cu](test/mp_unit/communicator_tests.cu)
- [test/mp_unit/ib_tests.cu](test/mp_unit/ib_tests.cu)
- [test/mp_unit/memory_channel_tests.cu](test/mp_unit/memory_channel_tests.cu)
- [test/mp_unit/mp_unit_tests.hpp](test/mp_unit/mp_unit_tests.hpp)
- [test/mp_unit/port_channel_tests.cu](test/mp_unit/port_channel_tests.cu)

</details>



## Purpose and Scope

The InfiniBand (IB) Transport provides high-performance RDMA (Remote Direct Memory Access) communication capabilities for inter-node GPU-to-GPU data transfer in MSCCL++. This transport layer enables direct memory access between GPUs on different nodes using InfiniBand network adapters, bypassing the CPU for data transfers and achieving low-latency, high-bandwidth communication.

This document details the implementation of the InfiniBand transport stack, including the `IbCtx`, `IbMr`, and `IbQp` classes which manage the underlying `ibverbs` resources.

## InfiniBand Architecture Overview

The InfiniBand transport is built around three main components that manage the RDMA communication stack:

```mermaid
graph TB
    subgraph "MSCCLPP IB Transport Entities"
        IbCtx["IbCtx<br/>(Context Manager)"]
        IbQp["IbQp<br/>(Queue Pair Manager)"]
        IbMr["IbMr<br/>(Memory Region Manager)"]
    end
    
    subgraph "ibverbs Resources"
        Device["ibv_context<br/>(HCA Device)"]
        PD["ibv_pd<br/>(Protection Domain)"]
        CQ["ibv_cq<br/>(Completion Queue)"]
        QP["ibv_qp<br/>(Queue Pair)"]
        MR["ibv_mr<br/>(Memory Region)"]
    end
    
    subgraph "RDMA Data Flow"
        Write["stageSendWrite()"]
        Atomic["stageSendAtomicAdd()"]
        Post["postSend()"]
        Poll["pollSendCq()"]
    end
    
    IbCtx --> Device
    IbCtx --> PD
    IbCtx --> IbQp
    IbCtx --> IbMr
    
    IbQp --> QP
    IbQp --> CQ
    IbQp --> Write
    IbQp --> Atomic
    IbQp --> Post
    IbQp --> Poll
    
    IbMr --> MR
    
    PD --> QP
    PD --> MR
```
**Sources:** [src/core/ib.cc:67-132](), [src/core/ib.cc:133-210]()

## Device Context Management (`IbCtx`)

The `IbCtx` class serves as the primary interface for managing InfiniBand devices and resources. It handles device discovery, context creation, and resource allocation.

### Device Discovery and Selection

The selection of InfiniBand devices is typically driven by the `Transport` enum (e.g., `IB0` through `IB7`).

```mermaid
graph LR
    Comm["Communicator::connect()"] --> Trans["Transport Enum<br/>(IB0...IB7)"]
    Trans --> GetDev["getIBDeviceName()"]
    GetDev --> IbCtxCons["IbCtx Constructor"]
    IbCtxCons --> OpenDev["ibv_open_device()"]
    OpenDev --> AllocPD["ibv_alloc_pd()"]
```
**Sources:** [test/mp_unit/ib_tests.cu:11-18](), [src/core/endpoint.cc:52-55](), [src/core/communicator.cc:101-131]()

### Context Initialization
The context initialization ensures that the environment is ready for RDMA. On NVIDIA platforms, it may verify if `nvidia_peermem` is loaded to support Peer-Direct RDMA [src/core/ib.cc:30-37]().

## Memory Registration (`IbMr`)

The `IbMr` class handles registration of GPU and CPU memory with the InfiniBand subsystem.

### Memory Registration Flow
MSCCL++ prioritizes DMA-BUF for GPU memory registration when supported by the hardware and driver.

```mermaid
flowchart TD
    Start["IbMr::IbMr(pd, buff, size)"] --> IsGpu{"Is GPU Buffer?"}
    IsGpu -- "Yes" --> DmaBuf{"DMA-BUF Supported?"}
    DmaBuf -- "Yes" --> GetFd["cuMemGetHandleForAddressRange<br/>(DMA_BUF_FD)"]
    GetFd --> RegDma["ibv_reg_dmabuf_mr()"]
    DmaBuf -- "No" --> PeerMem{"Check nvidia_peermem"}
    PeerMem --> RegNormal["ibv_reg_mr()"]
    IsGpu -- "No" --> RegNormal
    RegNormal --> Done["MR Created"]
    RegDma --> Done
```
**Sources:** [src/core/ib.cc:79-115]()

### Memory Region Information
Once registered, memory info is exchanged between ranks using `IbMrInfo`, which contains the virtual address and the remote key (`rkey`) required for RDMA operations [src/core/ib.cc:122-127]().

## Queue Pair Management (`IbQp`)

The `IbQp` class manages InfiniBand Queue Pairs (QP) and Completion Queues (CQ).

### QP State Transitions
For a connection to be functional, the QP must transition through several states:
1.  **INIT**: Initialized with port and flags.
2.  **RTR (Ready to Receive)**: Configured with remote QP information (`IbQpInfo`) [test/mp_unit/ib_tests.cu:57]().
3.  **RTS (Ready to Send)**: Final state allowing data transmission [test/mp_unit/ib_tests.cu:58]().

### RDMA Operations
The `IbQp` class provides methods to stage various RDMA work requests:

| Function | ibverbs Opcode | Description |
| :--- | :--- | :--- |
| `stageSendWrite()` | `IBV_WR_RDMA_WRITE` | Direct memory write to remote buffer [test/mp_unit/ib_tests.cu:64-68](). |
| `stageSendAtomicAdd()` | `IBV_WR_ATOMIC_FETCH_AND_ADD` | Remote atomic addition [test/mp_unit/ib_tests.cu:70-73](). |
| `stageSendWriteWithImm()` | `IBV_WR_RDMA_WRITE_WITH_IMM` | Write with an immediate notification value [test/mp_unit/ib_tests.cu:75-79](). |

### Posting and Polling
Staged requests are not sent to the hardware until `postSend()` is called [test/mp_unit/ib_tests.cu:99](). Completion is tracked by polling the CQ using `pollSendCq()` and checking the status via `getSendWcStatus()` [test/mp_unit/ib_tests.cu:103-110]().

## Integration with MSCCL++ Core

The IB transport is encapsulated within the `Connection` abstraction. When a `Communicator` connects two ranks via an IB transport, it creates an `IbQp` and exchanges `IbQpInfo` and `IbMrInfo` using the `Bootstrap` mechanism [src/core/communicator.cc:101-131]().

### Connection Setup Sequence
1.  **Registration**: Local memory is registered via `communicator->registerMemory()`, creating an `IbMr` [src/core/communicator.cc:44-46]().
2.  **Exchange**: `RegisteredMemory` handles are serialized and sent to remote ranks [src/core/communicator.cc:48-66]().
3.  **Connection**: `communicator->connect()` establishes the `IbQp` and performs the RTR/RTS handshake [src/core/endpoint.cc:52-55]().

**Sources:** [src/core/communicator.cc:44-131](), [src/core/endpoint.cc:20-67](), [test/mp_unit/ib_tests.cu:49-62]()

---

# Page: CUDA IPC Transport

# CUDA IPC Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/core.hpp](include/mscclpp/core.hpp)
- [src/core/gpu_ipc_mem.cc](src/core/gpu_ipc_mem.cc)
- [src/core/include/gpu_ipc_mem.hpp](src/core/include/gpu_ipc_mem.hpp)

</details>



## Purpose and Scope

The CUDA IPC Transport provides high-performance, same-node GPU-to-GPU communication using CUDA Inter-Process Communication mechanisms. This transport enables direct memory access between GPU processes on the same physical node without involving the CPU or network infrastructure. It supports multiple handle types, including legacy CUDA IPC handles, POSIX file descriptors, and NVIDIA Fabric handles for NVLink-enabled systems.

## Overview

CUDA IPC (Inter-Process Communication) transport leverages CUDA's native IPC capabilities to enable direct memory transfers between GPU processes running on the same node. This transport provides the lowest latency and highest bandwidth for same-node GPU communication by bypassing traditional network stacks and utilizing direct GPU memory access.

The transport is orchestrated via `CudaIpcConnection`, while the underlying memory handles are managed by the `GpuIpcMemHandle` and `GpuIpcMem` classes.

Sources: [src/connection.cc:40-51](), [src/include/connection.hpp:18-35](), [src/core/include/gpu_ipc_mem.hpp:22-28]()

## Transport Architecture and Memory Handles

MSCCL++ generalizes GPU memory export/import through the `GpuIpcMemHandle` structure. This structure encapsulates different methods of sharing memory across process boundaries.

```mermaid
graph TB
    subgraph "GpuIpcMemHandle Types"
        RT["RuntimeIpc<br/>(cudaIpcMemHandle_t)"]
        PFD["PosixFd<br/>(File Descriptor)"]
        FAB["Fabric<br/>(CUmemGenericAllocationHandle)"]
    end

    subgraph "Core Entities"
        GIMH["GpuIpcMemHandle"]
        GIM["GpuIpcMem"]
        CIC["CudaIpcConnection"]
    end

    subgraph "CUDA Runtime / Driver"
        CIGMH["cudaIpcGetMemHandle"]
        CMEASH["cuMemExportToShareableHandle"]
        CMRAH["cuMemRetainAllocationHandle"]
    end

    GIMH -- "contains" --> RT
    GIMH -- "contains" --> PFD
    GIMH -- "contains" --> FAB

    GIMH -- "created by" --> CIGMH
    GIMH -- "created by" --> CMEASH
    GIMH -- "retained by" --> CMRAH

    GIM -- "imports" --> GIMH
    CIC -- "uses" --> GIM
```

Sources: [src/core/include/gpu_ipc_mem.hpp:22-49](), [src/core/gpu_ipc_mem.cc:152-206]()

### Handle Types
| Type | Enum Value | Description |
|------|------------|-------------|
| `RuntimeIpc` | `1` | Original CUDA IPC methods using `cudaIpcMemHandle_t`. |
| `PosixFd` | `2` | Uses POSIX file descriptors, typically for virtual memory management APIs. |
| `Fabric` | `4` | Uses NVIDIA IMEX service fabric handles for multi-GPU scaling. |

Sources: [src/core/include/gpu_ipc_mem.hpp:23-28]()

## Implementation Detail: GpuIpcMemHandle

The `GpuIpcMemHandle` is designed to be trivially copyable for easy serialization across processes via the `Bootstrap` layer.

### Creation and Cleanup
- **`GpuIpcMemHandle::create(ptr)`**: Queries the memory range of a device pointer using `cuMemGetAddressRange` and populates available IPC handles (Runtime, POSIX, or Fabric). [src/core/gpu_ipc_mem.cc:152-168]()
- **`GpuIpcMemHandle::deleter`**: Handles the cleanup of OS-level resources, such as unregistering file descriptors from the `UnixSocketServer` and releasing `CUmemGenericAllocationHandle` via `cuMemRelease`. [src/core/gpu_ipc_mem.cc:137-150]()

### ROCm Compatibility
On ROCm platforms (`MSCCLPP_DEVICE_HIP`), MSCCL++ implements a cache for IPC handles (`openCudaIpcMemHandleMap`) to avoid exceeding system limits on `vm.max_map_count` when opening handles multiple times. [src/core/gpu_ipc_mem.cc:83-117]()

## CudaIpcConnection Implementation

The `CudaIpcConnection` class serves as the primary interface for CUDA IPC operations, managing stream-based communication between GPU processes.

### Connection Validation

```mermaid
flowchart TD
    START["CudaIpcConnection Constructor"] --> VALIDATE_TRANSPORT{"Validate Transport Types"}
    
    VALIDATE_TRANSPORT -->|"localEndpoint.transport() != Transport::CudaIpc"| ERROR1["Throw Error:<br/>CudaIpc transport required"]
    VALIDATE_TRANSPORT -->|"remoteEndpoint.transport() != Transport::CudaIpc"| ERROR1
    
    VALIDATE_TRANSPORT -->|"Both CudaIpc"| VALIDATE_DEVICE{"Validate Device Types"}
    
    VALIDATE_DEVICE -->|"No GPU endpoints"| ERROR2["Throw Error:<br/>At least one GPU endpoint required"]
    VALIDATE_DEVICE -->|"At least one GPU"| SUCCESS["Connection Established"]
    
    ERROR1 --> FAIL["ErrorCode::InvalidUsage"]
    ERROR2 --> FAIL
    SUCCESS --> READY["Ready for Operations"]
```

Sources: [src/connection.cc:45-50]()

## Data Transfer Operations

### Device-to-Device Write Operation
The `write` method performs bulk data transfers. It validates that both source and destination `RegisteredMemory` objects support `Transport::CudaIpc` before initiating a `memcpyD2D` via the internal `CudaIpcStream`.

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant CONN as "CudaIpcConnection"
    participant STREAM as "CudaIpcStream"
    participant CUDA as "CUDA Runtime"
    
    APP->>CONN: write(dst, dstOffset, src, srcOffset, size)
    CONN->>CONN: validateTransport(dst, CudaIpc)
    CONN->>CONN: validateTransport(src, CudaIpc)
    
    CONN->>STREAM: memcpyD2D(dstPtr, srcPtr, size)
    STREAM->>CUDA: cudaMemcpyAsync(..., stream)
```

Sources: [src/connection.cc:57-76]()

### Atomic Update and Sync Operation
The `updateAndSync` method is used for signaling. It updates a local host-side value and then performs a `memcpyH2D` (Host-to-Device) to the remote GPU memory to signal completion or state changes.

Sources: [src/connection.cc:78-96]()

## Performance Characteristics

### NPKit Integration
CUDA IPC operations are instrumented with NPKit events for profiling:
- `NPKIT_EVENT_CONN_CUDA_IPC_WRITE_ENTRY` / `EXIT` [src/connection.cc:59-75]()
- `NPKIT_EVENT_CONN_CUDA_IPC_UPDATE_AND_SYNC_ENTRY` / `EXIT` [src/connection.cc:79-95]()
- `NPKIT_EVENT_CONN_CUDA_IPC_FLUSH_ENTRY` / `EXIT` [src/connection.cc:99-113]()

### Advantages and Limitations
- **Minimal Latency**: Direct GPU-to-GPU communication without CPU involvement.
- **Zero Copy**: No intermediate copying through host memory for D2D transfers.
- **Same-Node Only**: Limited to processes on the same physical machine.
- **No Timeout Support**: The `flush` operation ignores the `timeoutUsec` parameter as CUDA stream synchronization is blocking. [src/connection.cc:103-105]()

Sources: [src/connection.cc:98-114](), [src/core/gpu_ipc_mem.cc:127-135]()

---

# Page: NVLS (NVLink Switch) Transport

# NVLS (NVLink Switch) Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/switch_channel.hpp](include/mscclpp/switch_channel.hpp)
- [include/mscclpp/switch_channel_device.hpp](include/mscclpp/switch_channel_device.hpp)
- [python/csrc/switch_channel_py.cpp](python/csrc/switch_channel_py.cpp)
- [python/mscclpp_benchmark/allreduce.cu](python/mscclpp_benchmark/allreduce.cu)
- [python/test/nvls_test.cu](python/test/nvls_test.cu)
- [src/ext/collectives/allreduce/allreduce_allpair_packet.cu](src/ext/collectives/allreduce/allreduce_allpair_packet.cu)
- [src/ext/collectives/allreduce/allreduce_fullmesh.cu](src/ext/collectives/allreduce/allreduce_fullmesh.cu)
- [test/mp_unit/switch_channel_tests.cu](test/mp_unit/switch_channel_tests.cu)

</details>



The NVLS (NVLink Switch) Transport is a high-performance GPU communication mechanism in MSCCL++ that enables direct memory sharing and hardware-accelerated reduction between NVIDIA GPUs using CUDA's multicast functionality. This transport leverages the NVLink Switch Fabric to provide efficient collective communication with significantly higher bandwidth than traditional point-to-point inter-GPU communication.

## 1. Overview

NVLS transport enables multiple GPUs to share a unified view of memory, allowing for efficient collective operations like `AllReduce`. It uses CUDA's multicast memory APIs to create a shared memory region that all participating GPUs can access simultaneously. Crucially, it supports hardware-level reduction operations via specialized PTX instructions.

The NVLS transport is available on Hopper architecture (Compute Capability 9.0) or newer systems that meet the following requirements:
- NVIDIA GPUs with NVLink Switch (NVLS) capability.
- CUDA version 12.1 or higher (with specific headers for 12.3+ features).
- Support for the `multimem` PTX instructions.

### Architecture to Code Mapping

The following diagram bridges the high-level NVLS concepts to the specific classes and handles used in the MSCCL++ implementation.

```mermaid
graph TD
    subgraph "Host Space (Management)"
        NC["NvlsConnection"]
        SC["SwitchChannel"]
        CNC["connectNvlsCollective()"]
    end

    subgraph "Device Space (Execution)"
        SCDH["SwitchChannelDeviceHandle"]
        MLR["multimemLoadReduce()"]
        MS["multimemStore()"]
    end

    CNC -- "Initializes" --> NC
    NC -- "Binds Memory" --> SC
    SC -- "Provides" --> SCDH
    SCDH -- "Invokes" --> MLR
    SCDH -- "Invokes" --> MS

    subgraph "CUDA/Hardware Layer"
        MC["CUmulticastObject"]
        PTX["multimem.ld_reduce / multimem.st"]
    end

    NC -- "Wraps" --> MC
    MLR -- "Generates" --> PTX
```

Sources: [include/mscclpp/switch_channel.hpp:30-61](), [include/mscclpp/switch_channel_device.hpp:24-111](), [test/mp_unit/switch_channel_tests.cu:57-61]()

## 2. Key Components

### 2.1. NvlsConnection Class
The `NvlsConnection` class is the primary host-side interface for managing NVLS resources. It orchestrates the creation of multicast groups and handles the serialization of connection metadata across processes.

- **Initialization**: Created via `connectNvlsCollective`, which performs a barrier and exchanges multicast handles between ranks [include/mscclpp/switch_channel.hpp:60-61]().
- **Memory Binding**: The `bindAllocatedMemory` method maps an existing `CUdeviceptr` (typically from a `GpuBuffer`) to the NVLS multicast group [include/mscclpp/switch_channel.hpp:42]().

### 2.2. SwitchChannel
A `SwitchChannel` represents a specific bound memory region. It holds:
- `devicePtr_`: The local view of the buffer [include/mscclpp/switch_channel.hpp:16]().
- `mcPtr_`: The multicast (shared) view of the buffer [include/mscclpp/switch_channel.hpp:17]().
- `bufferSize_`: The size of the shared region [include/mscclpp/switch_channel.hpp:18]().

### 2.3. SwitchChannelDeviceHandle
This is the lightweight structure passed to CUDA kernels. It provides the low-level API for NVLS operations.

| Member | Description |
| :--- | :--- |
| `devicePtr` | Local memory address for standard loads/stores. |
| `mcPtr` | Multicast address for `multimem` instructions. |
| `bufferSize` | Size of the NVLS-mapped region. |

Sources: [include/mscclpp/switch_channel_device.hpp:24-27]()

## 3. Device-Side Implementation

The core of NVLS performance lies in the `multimem` PTX instructions wrapped by `SwitchChannelDeviceHandle`. These instructions allow a GPU to perform a reduction directly into the switch fabric or broadcast data to all participants.

### 3.1. Multicast Reduction and Store
The handle provides template methods for different vector types (e.g., `f32x4`, `f16x8`, `bf16x8`) [include/mscclpp/switch_channel_device.hpp:40-107]().

- **`multimemLoadReduce`**: Performs a reduction across all GPUs' local buffers and returns the result to the calling thread.
- **`multimemStore`**: Broadcasts the value in the calling thread to the local buffers of all GPUs in the multicast group.

```mermaid
sequenceDiagram
    participant G1 as GPU Rank 0
    participant G2 as GPU Rank 1
    participant SW as NVLink Switch (NVLS)
    
    Note over G1, G2: Phase 1: Local Write
    G1->>G1: Write local data to devicePtr
    G2->>G2: Write local data to devicePtr
    
    Note over G1, G2: Phase 2: Hardware Reduction
    G1->>SW: multimem.ld_reduce.add.f32
    G2->>SW: multimem.ld_reduce.add.f32
    SW-->>G1: Sum of all Ranks
    SW-->>G2: Sum of all Ranks
    
    Note over G1, G2: Phase 3: Multicast Broadcast
    G1->>SW: multimem.st.f32 (Sum)
    SW->>G1: Update local memory
    SW->>G2: Update local memory
```

Sources: [include/mscclpp/switch_channel_device.hpp:41-111](), [python/test/nvls_test.cu:42-45]()

### 3.2. Supported Data Types
MSCCL++ implements NVLS support for a wide range of types including:
- **Floating Point**: `f32` (single), `f16` (half), `bf16` (bfloat16), and `f8` (e4m3/e5m2 variants) [include/mscclpp/switch_channel_device.hpp:47-106]().
- **Integers**: `i32` and `u32` [include/mscclpp/switch_channel_device.hpp:43-46]().
- **Vectorization**: Supports `v2` and `v4` vector instructions (e.g., `f32x4`) to maximize NVLink throughput [include/mscclpp/switch_channel_device.hpp:54-58]().

## 4. Usage Example: Simple AllReduce

To perform an AllReduce using NVLS, the application follows these steps:

1.  **Setup**: Call `connectNvlsCollective` to create the connection [test/mp_unit/switch_channel_tests.cu:57]().
2.  **Binding**: Bind local buffers to the connection to get a `SwitchChannel` [test/mp_unit/switch_channel_tests.cu:58]().
3.  **Kernel Launch**: Pass the `SwitchChannelDeviceHandle` to a global function [test/mp_unit/switch_channel_tests.cu:59-67]().
4.  **Reduction**: Inside the kernel, use `reduce<T>(index)` and `broadcast(index, val)` [test/mp_unit/switch_channel_tests.cu:31-32]().

```cpp
// Inside a CUDA kernel
__global__ void nvls_allreduce(mscclpp::SwitchChannelDeviceHandle handle) {
    // 1. Perform hardware-accelerated reduction
    auto sum = handle.reduce<mscclpp::f32x1>(threadIdx.x);
    
    // 2. Broadcast the result back to all participating GPUs
    handle.broadcast(threadIdx.x, sum);
}
```

Sources: [test/mp_unit/switch_channel_tests.cu:29-34](), [include/mscclpp/switch_channel_device.hpp:30-38]()

## 5. Performance and Constraints

### 5.1. Synchronization
NVLS operations are asynchronous. MSCCL++ uses `DeviceSyncer` or semaphores to ensure that all ranks have finished writing their local data before a `multimemLoadReduce` is issued [python/test/nvls_test.cu:23-34]().

### 5.2. Granularity
NVLS memory allocation and binding must adhere to hardware-specific granularity. The library manages this internally during the `NvlsConnection` setup, ensuring buffers are aligned to the recommended multicast granularity.

Sources: [test/mp_unit/switch_channel_tests.cu:15-17](), [python/test/nvls_test.cu:47-58]()

---

# Page: Device-Side Primitives

# Device-Side Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/assert_device.hpp](include/mscclpp/assert_device.hpp)
- [include/mscclpp/concurrency_device.hpp](include/mscclpp/concurrency_device.hpp)
- [include/mscclpp/device.hpp](include/mscclpp/device.hpp)
- [include/mscclpp/fifo_device.hpp](include/mscclpp/fifo_device.hpp)
- [include/mscclpp/memory_channel_device.hpp](include/mscclpp/memory_channel_device.hpp)
- [include/mscclpp/packet_device.hpp](include/mscclpp/packet_device.hpp)
- [include/mscclpp/poll_device.hpp](include/mscclpp/poll_device.hpp)
- [include/mscclpp/port_channel_device.hpp](include/mscclpp/port_channel_device.hpp)
- [include/mscclpp/semaphore.hpp](include/mscclpp/semaphore.hpp)
- [include/mscclpp/semaphore_device.hpp](include/mscclpp/semaphore_device.hpp)
- [python/csrc/semaphore_py.cpp](python/csrc/semaphore_py.cpp)
- [src/core/semaphore.cc](src/core/semaphore.cc)
- [test/mp_unit/CMakeLists.txt](test/mp_unit/CMakeLists.txt)
- [test/mp_unit/semaphore_perf_tests.cu](test/mp_unit/semaphore_perf_tests.cu)

</details>



Device-Side Primitives provide GPU kernel-level communication and synchronization mechanisms that enable direct GPU-to-GPU data transfer and coordination without CPU intervention. These primitives form the foundation for high-performance collective communication operations in MSCCL++.

For host-side proxy systems and FIFO mechanisms that complement these device primitives, see [Core Communication Infrastructure](#2). For high-level execution systems and kernels that utilize these primitives, see [Execution System](#5).

## Memory Channels and Device Handles

Memory channels enable direct device-to-device memory operations through mapped remote memory regions, supporting both raw memory access and packet-based protocols.

### Channel Architecture

```mermaid
graph LR
    subgraph "Local GPU [mscclpp::MemoryChannelDeviceHandle]"
        KERNEL["GPU Kernel"] --> MEM_HANDLE["MemoryChannelDeviceHandle"]
        MEM_HANDLE --> SRC_PTR["src_ (local memory)"]
        MEM_HANDLE --> DST_PTR["dst_ (remote memory)"]
        MEM_HANDLE --> PACKET_BUF["packetBuffer_"]
        MEM_HANDLE --> SEM_HANDLE["MemoryDevice2DeviceSemaphoreDeviceHandle"]
    end
    
    subgraph "Remote GPU"
        REMOTE_MEM["Remote Memory"]
        REMOTE_SEM["Remote Semaphore"]
    end
    
    DST_PTR -.->|"Direct Access"| REMOTE_MEM
    SEM_HANDLE -.->|"signal()/wait()"| REMOTE_SEM
```

### Memory Operations

`MemoryChannelDeviceHandle` provides multiple operation modes:

**Direct Access Operations:**
- `read<T>(index)`: Load values from remote memory [include/mscclpp/memory_channel_device.hpp:74-76]().
- `write<T>(index, value)`: Store values to remote memory [include/mscclpp/memory_channel_device.hpp:83-85]().

**Bulk Transfer Operations:**
- `put<Alignment>()`: Copy from local to remote memory [include/mscclpp/memory_channel_device.hpp:102-106]().
- `get<Alignment>()`: Copy from remote to local memory [include/mscclpp/memory_channel_device.hpp:129-133]().

**Packet-Based Operations:**
- `putPackets<PacketType>()`: Write data as packets with flags [include/mscclpp/memory_channel_device.hpp:148-154]().
- `getPackets<PacketType>()`: Read and validate packet data [include/mscclpp/memory_channel_device.hpp:172-178]().

For details, see [Memory Channels and Device Handles](#4.1).

**Sources:** [include/mscclpp/memory_channel_device.hpp:15-224]()

## Device Synchronization Primitives

MSCCL++ provides fundamental synchronization primitives for coordinating GPU kernel execution across thread blocks and managing resource access.

### DeviceSyncer - Device-Wide Barrier

`DeviceSyncer` implements a device-wide barrier that synchronizes multiple thread blocks within a kernel using atomic operations and a multi-counter approach to avoid race conditions.

```mermaid
graph TB
    subgraph "DeviceSyncer Architecture"
        TB1["ThreadBlock_1"] --> COUNTER1["count_[0]"]
        TB2["ThreadBlock_2"] --> COUNTER1
        TB3["ThreadBlock_3"] --> COUNTER1
        
        COUNTER1 --> COUNTER2["count_[1]"]
        COUNTER2 --> COUNTER3["count_[2]"]
        COUNTER3 --> COUNTER1
        
        CURRENT["currentCountIdx_"] --> COUNTER1
    end
    
    subgraph "Sync Process [mscclpp::DeviceSyncer::sync]"
        SYNC_START["sync(blockNum)"] --> ATOMIC_ADD["atomicFetchAdd(count, 1)"]
        ATOMIC_ADD --> POLL_WAIT["POLL_MAYBE_JAILBREAK"]
        POLL_WAIT --> NEXT_COUNTER["Switch currentCountIdx_"]
        NEXT_COUNTER --> SYNC_COMPLETE["All blocks synchronized"]
    end
```

**Sources:** [include/mscclpp/concurrency_device.hpp:28-69]()

### DeviceSemaphore - Resource Access Control

`DeviceSemaphore` provides counting semaphore functionality for controlling access to shared resources across thread blocks using atomic fetch-and-add operations [include/mscclpp/concurrency_device.hpp:97-132]().

| Operation | Purpose | Memory Ordering |
|-----------|---------|-----------------|
| `set(value)` | Initialize semaphore value | `memoryOrderRelease` |
| `acquire()` | Decrease counter, wait if needed | `memoryOrderAcquire` |
| `release()` | Increase counter | `memoryOrderRelease` |

### Low-Latency Packet Structures

MSCCL++ implements `LL16Packet` (16 bytes) and `LL8Packet` (8 bytes) for low-latency communication with built-in synchronization through flag validation [include/mscclpp/packet_device.hpp:19-159](). Readers use `read()` or `readOnce()` to spin until the expected flag value appears.

For details, see [Device Synchronization Primitives](#4.2).

**Sources:** [include/mscclpp/concurrency_device.hpp:97-132](), [include/mscclpp/packet_device.hpp:19-161]()

## FIFO and Semaphore Device Handles

These handles enable asynchronous operations through the proxy system or direct peer-to-peer signaling.

### FIFO Device Handles

The `FifoDeviceHandle` allows GPU threads to push `ProxyTrigger` objects to a concurrent FIFO [include/mscclpp/fifo_device.hpp:100-135](). The host-side proxy consumes these triggers to execute offloaded operations like InfiniBand RDMA.

### Semaphore Device Handles

MSCCL++ provides specialized handles for different signaling directions:
- `Host2DeviceSemaphoreDeviceHandle`: Allows the device to `wait()` or `poll()` for signals from the host [include/mscclpp/semaphore_device.hpp:17-58]().
- `MemoryDevice2DeviceSemaphoreDeviceHandle`: Enables direct GPU-to-GPU signaling via atomic increments on remote memory [include/mscclpp/semaphore_device.hpp:61-135]().

### Port Channel Device Handles

`PortChannelDeviceHandle` combines a FIFO handle and a semaphore handle to provide a high-level interface for proxy-based communication [include/mscclpp/port_channel_device.hpp:123-150]().

```mermaid
graph TB
    subgraph "PortChannel Logic [mscclpp::PortChannelDeviceHandle]"
        KERNEL["GPU Kernel"] --> PC_PUT["put(offset, size)"]
        PC_PUT --> FIFO_PUSH["fifo_.push(TriggerData)"]
        
        KERNEL --> PC_SIGNAL["signal()"]
        PC_SIGNAL --> FIFO_PUSH_SIG["fifo_.push(TriggerFlag)"]
        
        KERNEL --> PC_WAIT["wait()"]
        PC_WAIT --> SEM_WAIT["semaphore_.wait()"]
    end
    
    FIFO_PUSH --> PROXY["Proxy Service (Host)"]
    FIFO_PUSH_SIG --> PROXY
    PROXY -.->|"Signals Completion"| SEM_WAIT
```

For details, see [FIFO and Semaphore Device Handles](#4.3).

**Sources:** [include/mscclpp/fifo_device.hpp:100-135](), [include/mscclpp/semaphore_device.hpp:17-135](), [include/mscclpp/port_channel_device.hpp:123-150]()

---

# Page: Memory Channels and Device Handles

# Memory Channels and Device Handles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/assert_device.hpp](include/mscclpp/assert_device.hpp)
- [include/mscclpp/copy_device.hpp](include/mscclpp/copy_device.hpp)
- [include/mscclpp/memory_channel.hpp](include/mscclpp/memory_channel.hpp)
- [include/mscclpp/memory_channel_device.hpp](include/mscclpp/memory_channel_device.hpp)
- [include/mscclpp/poll_device.hpp](include/mscclpp/poll_device.hpp)
- [python/test/memory_channel_test.cu](python/test/memory_channel_test.cu)
- [python/test/port_channel_test.cu](python/test/port_channel_test.cu)

</details>



This document covers the device-side primitives for direct GPU-to-GPU memory operations through `MemoryChannelDeviceHandle` and related structures. These handles enable high-performance data transfers, packet-based communication, and device-side synchronization for collective communication patterns.

## Core Device Handle Structures

Memory channels provide device-side handles that encapsulate remote memory access capabilities with integrated synchronization. The system defines a hierarchy of handle types with increasing functionality.

Title: Memory Channel Device Handle Hierarchy
```mermaid
classDiagram
    class BaseMemoryChannelDeviceHandle {
        +MemoryDevice2DeviceSemaphoreDeviceHandle semaphore_
        +signal()
        +relaxedSignal()
        +poll() bool
        +wait(maxSpinCount)
        +relaxedWait(maxSpinCount)
    }
    
    class MemoryChannelDeviceHandle {
        +void* dst_
        +void* src_
        +void* packetBuffer_
        +read~T~(index) T
        +write~T~(index, value)
        +put~Alignment~(targetOffset, originOffset, bytes, threadId, numThreads)
        +get~Alignment~(targetOffset, originOffset, bytes, threadId, numThreads)
        +putPackets~PacketType~(targetOffset, originOffset, bytes, threadId, numThreads, flag)
        +unpackPackets~PacketType~(targetOffset, originOffset, bytes, threadId, numThreads, flag, maxSpinCount)
    }
    
    class MemoryDevice2DeviceSemaphoreDeviceHandle {
        +signal()
        +relaxedSignal() 
        +poll() bool
        +wait(maxSpinCount)
        +relaxedWait(maxSpinCount)
    }
    
    BaseMemoryChannelDeviceHandle --|> MemoryChannelDeviceHandle : extends
    BaseMemoryChannelDeviceHandle --> MemoryDevice2DeviceSemaphoreDeviceHandle : contains
```

The `BaseMemoryChannelDeviceHandle` provides core synchronization through an embedded semaphore, while `MemoryChannelDeviceHandle` adds memory pointers and transfer operations.

Sources: [include/mscclpp/memory_channel_device.hpp:15-67](), [include/mscclpp/memory_channel.hpp:16-45]()

## Memory Operation Types

Memory channels support three distinct operation categories, each optimized for different communication patterns and performance requirements.

Title: Memory Channel Data Flow and Operations
```mermaid
graph TB
    subgraph "Direct Access Operations"
        READ["read&lt;T&gt;(index)"]
        WRITE["write&lt;T&gt;(index, value)"]
    end
    
    subgraph "Bulk Transfer Operations" 
        PUT["put&lt;Alignment&gt;(targetOffset, originOffset, bytes, threadId, numThreads)"]
        GET["get&lt;Alignment&gt;(targetOffset, originOffset, bytes, threadId, numThreads)"]
    end
    
    subgraph "Packet-Based Operations"
        PUT_PACKETS["putPackets&lt;PacketType&gt;(targetOffset, originOffset, bytes, threadId, numThreads, flag)"]
        UNPACK_PACKETS["unpackPackets&lt;PacketType&gt;(targetOffset, originOffset, bytes, threadId, numThreads, flag, maxSpinCount)"]
    end
    
    subgraph "Memory Pointers"
        DST["void* dst_<br/>(remote memory)"]
        SRC["void* src_<br/>(local memory)"] 
        PACKET_BUF["void* packetBuffer_<br/>(local packet buffer)"]
    end
    
    READ --> DST
    WRITE --> DST
    PUT --> DST
    PUT --> SRC
    GET --> DST
    GET --> SRC
    PUT_PACKETS --> DST
    PUT_PACKETS --> SRC
    UNPACK_PACKETS --> PACKET_BUF
    UNPACK_PACKETS --> SRC
```

### Direct Access Operations

Direct access operations provide single-element read and write capabilities to remote memory with type safety and index-based addressing.

```cpp
// Read a single value from remote memory
template <typename T>
T value = memChan.read<T>(index);

// Write a single value to remote memory  
template <typename T>
memChan.write<T>(index, value);
```

These operations calculate byte offsets as `index * sizeof(T)` and operate directly on the `dst_` pointer for remote memory access.

Sources: [include/mscclpp/memory_channel_device.hpp:69-85](), [include/mscclpp/copy_device.hpp:131-140]()

### Bulk Transfer Operations

Bulk transfer operations enable efficient multi-threaded copying of large data blocks with configurable alignment and remainder handling.

```cpp
// Copy from local to remote memory (put operation)
memChan.put<16, true>(targetOffset, originOffset, bytes, threadId, numThreads);

// Copy from remote to local memory (get operation)  
memChan.get<16, true>(targetOffset, originOffset, bytes, threadId, numThreads);
```

The template parameters control alignment (4, 8, or 16 bytes) and whether to copy remainder bytes that don't align to the specified boundary. These operations are designed for collective execution across multiple threads. The underlying implementation uses `copyHelper` to manage aligned `int`, `long long`, or `longlong2` transfers.

Sources: [include/mscclpp/memory_channel_device.hpp:87-139](), [include/mscclpp/copy_device.hpp:68-128]()

## Packet-Based Communication

Packet-based operations enable reliable data transfer with embedded flags for synchronization and ordering. The system supports two packet types: `LL16Packet` and `LL8Packet`.

Title: Packet-Based Transfer Logic
```mermaid
sequenceDiagram
    participant LT as "Local Thread"
    participant RM as "Remote Memory"
    participant LPB as "Local Packet Buffer"
    participant RT as "Remote Thread"
    
    Note over LT,RT: Packet-based Put Operation
    LT->>LT: "Read data from src_"
    LT->>RM: "putPackets() with flag"
    Note over RM: "Data + flag written as packets"
    
    Note over LT,RT: Packet-based Unpack Operation  
    RT->>LPB: "unpackPackets() waits for flag"
    LPB->>LPB: "Flag validation & data extraction"
    LPB->>RT: "Write unpacked data to local memory"
```

### Packet Structure Integration

Packets embed synchronization flags within data payloads, enabling lock-free coordination between producers and consumers.

```cpp
// Write data as packets with flag
memChan.putPackets<LL16Packet>(offset, bytes, threadId, numThreads, flag);

// Read and unpack packets waiting for specific flag
memChan.unpackPackets<LL16Packet>(offset, bytes, threadId, numThreads, flag, maxSpinCount);
```

The packet buffer (`packetBuffer_`) stores incoming packet data locally, while the flag parameter ensures ordering and completion detection via the `POLL_MAYBE_JAILBREAK` mechanism.

Sources: [include/mscclpp/memory_channel_device.hpp:141-223](), [include/mscclpp/copy_device.hpp:142-162](), [include/mscclpp/poll_device.hpp:12-18]()

## Synchronization Integration

Memory channels integrate device-to-device semaphores for coordination between memory operations and remote processes.

Title: Synchronization Flow between Peers
```mermaid
graph LR
    subgraph "Local GPU"
        LC["Local Compute"]
        MEM_OP["Memory Operation"]
        SIG["signal()"]
    end
    
    subgraph "Remote GPU"
        WAIT["wait()"]
        REM_OP["Remote Operation"]
        RC["Remote Compute"]
    end
    
    LC --> MEM_OP
    MEM_OP --> SIG
    SIG -.->|"Network/IPC"| WAIT
    WAIT --> REM_OP
    REM_OP --> RC
```

### Synchronization Operations

The embedded semaphore provides both strict and relaxed synchronization modes:

```cpp
// Signal completion (with memory ordering guarantees)
memChan.signal();

// Signal completion (relaxed, requires manual fencing)
memChan.relaxedSignal();

// Check for signal without blocking
if (memChan.poll()) {
    // Signal received
}

// Wait for signal with timeout
memChan.wait(maxSpinCount);
```

Strict operations like `signal()` guarantee that all preceding memory operations are completed before the remote semaphore is updated. Relaxed operations provide no such guarantee and require manual fencing.

Sources: [include/mscclpp/memory_channel_device.hpp:24-52](), [include/mscclpp/poll_device.hpp:22-33]()

## Usage in Collective Operations

Memory channels serve as the foundation for implementing collective communication algorithms, particularly where direct memory access enables efficient data reduction.

### Implementation Pattern

Title: Collective Execution via Memory Channels
```mermaid
graph TB
    subgraph "Collective Operation Pattern"
        SETUP["Setup Phase<br/>channels[peerIdx].signal()<br/>channels[peerIdx].wait()"]
        
        COMPUTE["Compute/Transfer Phase<br/>if use_packet:<br/>  channels[bid].putPackets(...)<br/>else:<br/>  channels[bid].put(...)"]
        
        SYNC["Sync Phase<br/>__syncthreads()<br/>channels[bid].signal()"]
    end
    
    SETUP --> COMPUTE
    COMPUTE --> SYNC
```

### Multi-Channel Coordination

Collective operations typically manage arrays of memory channels, one per peer in the communication group. In a typical kernel, threads coordinate using these handles to move data between ranks.

```cpp
// Example from memory_channel_test.cu
if (bid < nranks && bid != my_rank) {
  if (use_packet) {
    channels[bid].putPackets(2 * my_offset, my_offset, size_per_rank, tid, blockDim.x, flag);
    channels[bid].unpackPackets(2 * my_nghr_offset, my_nghr_offset, size_per_rank, tid, blockDim.x, flag);
  } else {
    channels[bid].put(my_offset, my_offset, size_per_rank, tid, blockDim.x);
    __syncthreads();
    if (tid == 0) {
      channels[bid].signal();
      channels[bid].wait();
    }
  }
}
```

This pattern enables GPU threads to directly access and modify data in peer GPU memory without host intervention or separate transfer operations.

Sources: [python/test/memory_channel_test.cu:7-29](), [python/test/port_channel_test.cu:8-35]()

---

# Page: Device Synchronization Primitives

# Device Synchronization Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/concurrency_device.hpp](include/mscclpp/concurrency_device.hpp)
- [include/mscclpp/device.hpp](include/mscclpp/device.hpp)
- [include/mscclpp/fifo_device.hpp](include/mscclpp/fifo_device.hpp)
- [include/mscclpp/packet_device.hpp](include/mscclpp/packet_device.hpp)
- [include/mscclpp/port_channel_device.hpp](include/mscclpp/port_channel_device.hpp)
- [include/mscclpp/semaphore.hpp](include/mscclpp/semaphore.hpp)
- [include/mscclpp/semaphore_device.hpp](include/mscclpp/semaphore_device.hpp)
- [python/csrc/semaphore_py.cpp](python/csrc/semaphore_py.cpp)
- [src/core/semaphore.cc](src/core/semaphore.cc)
- [test/mp_unit/CMakeLists.txt](test/mp_unit/CMakeLists.txt)
- [test/mp_unit/semaphore_perf_tests.cu](test/mp_unit/semaphore_perf_tests.cu)

</details>



This document covers the low-level GPU device-side synchronization primitives used for coordination between threads, thread blocks, and different GPU operations within MSCCL++. These primitives form the foundation for higher-level communication patterns and ensure correct ordering and visibility of memory operations across the GPU device.

For information about higher-level memory channels that use these primitives, see [Memory Channels and Device Handles](4.1). For details about FIFO and semaphore device handles that build upon these primitives, see [FIFO and Semaphore Device Handles](4.3).

## Core Synchronization Components

MSCCL++ provides several device-side synchronization primitives that enable efficient coordination within GPU kernels:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `DeviceSyncer` | [include/mscclpp/concurrency_device.hpp:28-69]() | Device-wide barrier for thread block synchronization |
| `DeviceSemaphore` | [include/mscclpp/concurrency_device.hpp:97-132]() | Device-wide semaphore for resource access control |
| `LL16Packet` | [include/mscclpp/packet_device.hpp:19-97]() | 16-byte low-latency packet with flag-based synchronization |
| `LL8Packet` | [include/mscclpp/packet_device.hpp:100-159]() | 8-byte low-latency packet with flag-based synchronization |
| `MemoryDevice2DeviceSemaphoreDeviceHandle` | [include/mscclpp/semaphore_device.hpp:61-135]() | Direct GPU-to-GPU signaling handle |

These primitives are designed for high-performance GPU workloads where traditional CPU synchronization mechanisms would be too slow or inappropriate.

**Sources:** [include/mscclpp/concurrency_device.hpp:1-136](), [include/mscclpp/packet_device.hpp:1-166](), [include/mscclpp/semaphore_device.hpp:1-144]()

## DeviceSyncer: Device-Wide Barrier

Device Synchronization Architecture

```mermaid
graph TB
    subgraph "GPU_Kernel" ["GPU Kernel"]
        TB1["Thread Block 0"]
        TB2["Thread Block 1"] 
        TB3["Thread Block N"]
    end
    
    subgraph "DeviceSyncer_Memory" ["DeviceSyncer Memory"]
        C1["count_[0]"]
        C2["count_[1]"]
        C3["count_[2]"]
        CI["currentCountIdx_"]
    end
    
    subgraph "Sync_Process" ["Synchronization Process"]
        AT["atomicFetchAdd<unsigned int, scopeDevice>()"]
        POLL["POLL_MAYBE_JAILBREAK()"]
        ST["__syncthreads()"]
    end
    
    TB1 --> DeviceSyncer["mscclpp::DeviceSyncer"]
    TB2 --> DeviceSyncer  
    TB3 --> DeviceSyncer
    
    DeviceSyncer --> C1
    DeviceSyncer --> C2
    DeviceSyncer --> C3
    DeviceSyncer --> CI
    
    DeviceSyncer --> AT
    AT --> POLL
    POLL --> ST
```

The `DeviceSyncer` provides a device-wide barrier that synchronizes multiple thread blocks within a single kernel launch. It uses a round-robin approach with multiple counters to avoid race conditions between successive synchronization calls.

**Key Implementation Details:**

- **Multiple Counters**: Uses `NumCounters = 3` atomic counters to prevent interference between consecutive sync operations [include/mscclpp/concurrency_device.hpp:37]().
- **Round-Robin Strategy**: Cycles through counters using `currentCountIdx_` to ensure clean state for each sync [include/mscclpp/concurrency_device.hpp:49-56]().
- **Thread Block Coordination**: Only thread 0 of each block participates in the atomic counter operations [include/mscclpp/concurrency_device.hpp:48]().
- **Polling with Timeout**: Uses `POLL_MAYBE_JAILBREAK` macro to prevent infinite spinning [include/mscclpp/concurrency_device.hpp:54-55]().

**Usage Pattern:**
```cpp
__global__ void myKernel(mscclpp::DeviceSyncer* syncer, int numBlocks) {
  // Do some work here
  syncer->sync(numBlocks);
  // All blocks have reached this point
}
```

**Sources:** [include/mscclpp/concurrency_device.hpp:28-69](), [include/mscclpp/atomic_device.hpp:1-15](), [include/mscclpp/poll_device.hpp:1-15]()

## DeviceSemaphore: Resource Access Control

The `DeviceSemaphore` provides a device-wide counting semaphore for controlling access to shared resources across thread blocks. Unlike traditional mutexes, it supports multiple concurrent accesses up to a specified limit.

DeviceSemaphore State Transitions

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Available: "set(value)"
    Available --> Acquired: "acquire() [oldVal > 0]"
    Available --> Blocked: "acquire() [oldVal <= 0]"
    Acquired --> Available: "release()"
    Blocked --> Available: "release() [by other thread]"
    Blocked --> Blocked: "spin wait"
    
    note right of Available
        semaphore_ > 0
        Resource available
    end note
    
    note right of Acquired
        Thread has resource
        semaphore_ decremented via atomicFetchAdd
    end note
    
    note right of Blocked
        semaphore_ <= 0
        Thread spins in POLL_MAYBE_JAILBREAK
    end note
```

**Core Operations:**

- **Initialization**: `set(value)` establishes the initial semaphore count using `atomicStore` with `memoryOrderRelease` [include/mscclpp/concurrency_device.hpp:113]().
- **Acquisition**: `acquire()` decrements the counter and spins if resources are unavailable [include/mscclpp/concurrency_device.hpp:118-123]().
- **Release**: `release()` increments the counter, potentially unblocking waiting threads [include/mscclpp/concurrency_device.hpp:126]().

The semaphore uses atomic operations with `scopeDevice` to ensure visibility across all threads on the GPU device [include/mscclpp/concurrency_device.hpp:119]().

**Sources:** [include/mscclpp/concurrency_device.hpp:97-132](), [include/mscclpp/atomic_device.hpp:1-15]()

## Low-Latency Packet Synchronization

MSCCL++ provides specialized packet structures for high-performance data transfer with built-in synchronization through flag-based protocols.

Packet Structure and Flag Synchronization

```mermaid
graph TB
    subgraph "LL16Packet_Layout" ["LL16Packet (16 bytes)"]
        D1["data1 (4B)"]
        F1["flag1 (4B)"]  
        D2["data2 (4B)"]
        F2["flag2 (4B)"]
    end
    
    subgraph "LL8Packet_Layout" ["LL8Packet (8 bytes)"]
        D["data (4B)"]
        F["flag (4B)"]
    end
    
    subgraph "Operations" ["Packet Operations"]
        WOP["write(data, flag)"]
        ROP["read(flag) -> data"]
        COP["clear()"]
    end
    
    subgraph "Sync_Protocol" ["Flag-Based Synchronization"]
        WRITER["Writer Thread"]
        READER["Reader Thread"]
        CHECK["readOnce() flag check"]
        SPIN["Spin until flag matches"]
    end
    
    WOP --> D1
    WOP --> F1
    WOP --> D2  
    WOP --> F2
    
    ROP --> CHECK
    CHECK --> SPIN
    SPIN --> D1
    SPIN --> D2
    
    WRITER --> WOP
    READER --> ROP
```

**LL16Packet Features:**

- **16-byte aligned structure** with 8 bytes data and 8 bytes flags [include/mscclpp/packet_device.hpp:19]().
- **Atomic writes**: Uses `st.volatile.global.v4.u32` for CUDA [include/mscclpp/packet_device.hpp:42]() or `__builtin_nontemporal_store` for HIP [include/mscclpp/packet_device.hpp:47-48]().
- **Flag-based reading**: `readOnce()` returns true if flags don't match [include/mscclpp/packet_device.hpp:66-82](). `read()` spins until both flags match the expected value [include/mscclpp/packet_device.hpp:88-92]().

**LL8Packet Features:**

- **8-byte aligned structure** with 4 bytes data and 4 bytes flags [include/mscclpp/packet_device.hpp:100]().
- **Simpler synchronization**: Polling logic checks a single flag field [include/mscclpp/packet_device.hpp:132-143]().

**Sources:** [include/mscclpp/packet_device.hpp:19-159](), [include/mscclpp/atomic_device.hpp:1-15](), [include/mscclpp/poll_device.hpp:1-15]()

## Device-to-Device Signaling

For direct synchronization between peer GPUs without host intervention, MSCCL++ uses the `MemoryDevice2DeviceSemaphoreDeviceHandle`.

**Key Capabilities:**
- **signal()**: Atomically increments a remote inbound token using `red.release.sys.global.add.u64` (CUDA) or `atomicFetchAdd` (HIP) [include/mscclpp/semaphore_device.hpp:84-90]().
- **wait()**: Spins until the local `inboundToken` exceeds the `expectedInboundToken` [include/mscclpp/semaphore_device.hpp:72-75]().
- **Relaxed Variants**: `relaxedSignal()` and `relaxedWait()` provide synchronization without strict memory completion guarantees for cases where only execution order matters [include/mscclpp/semaphore_device.hpp:78-81, 93-99]().

**Sources:** [include/mscclpp/semaphore_device.hpp:61-135](), [test/mp_unit/semaphore_perf_tests.cu:22-42]()

## Integration with Channel Systems

The synchronization primitives integrate closely with MSCCL++'s channel-based communication system, particularly through trigger mechanisms and semaphore coordination.

Channel Synchronization Integration

```mermaid
graph TB
    subgraph "PortChannelDeviceHandle" ["PortChannelDeviceHandle"]
        SEM_ID["semaphoreId_"]
        H2D_SEM["Host2DeviceSemaphoreDeviceHandle"]
        FIFO_HANDLE["FifoDeviceHandle"]
    end
    
    subgraph "Trigger_Types" ["Trigger Types"]
        T_DATA["TriggerData (0x1)"]
        T_FLAG["TriggerFlag (0x2)"] 
        T_SYNC["TriggerSync (0x4)"]
    end
    
    subgraph "Channel_Operations" ["Channel Operations"]
        PUT["put()"]
        SIGNAL["signal()"] 
        FLUSH["flush()"]
        WAIT["wait()"]
        POLL["poll()"]
    end
    
    subgraph "Sync_Flow" ["Synchronization Flow"]
        PUSH_FIFO["FifoDeviceHandle::push()"]
        PROXY_PROC["ProxyService Processing"]
        SEM_SIGNAL["Semaphore Signal"]
        DEV_WAIT["semaphore_.wait()"]
    end
    
    PUT --> T_DATA
    SIGNAL --> T_FLAG
    FLUSH --> T_SYNC
    
    PUT --> PUSH_FIFO
    SIGNAL --> PUSH_FIFO
    FLUSH --> PUSH_FIFO
    
    PUSH_FIFO --> PROXY_PROC
    PROXY_PROC --> SEM_SIGNAL
    SEM_SIGNAL --> H2D_SEM
    H2D_SEM --> WAIT
    H2D_SEM --> POLL
```

**Trigger-Based Synchronization:**

- **TriggerFlag**: Signals completion of operations through proxy-mediated semaphore updates [include/mscclpp/fifo_device.hpp:20]().
- **TriggerSync**: Forces flush operations with synchronous waiting [include/mscclpp/fifo_device.hpp:21]().
- **Combined Operations**: `putWithSignalAndFlush()` pushes a trigger with `TriggerData | TriggerFlag | TriggerSync` and then calls `fifo_.sync()` to wait for host processing [include/mscclpp/port_channel_device.hpp:87-92]().

**Sources:** [include/mscclpp/port_channel_device.hpp:20-121](), [include/mscclpp/fifo_device.hpp:16-156](), [include/mscclpp/semaphore_device.hpp:17-58]()

## Common Synchronization Patterns

MSCCL++ employs several common synchronization patterns that combine these primitives for efficient collective communication operations.

1.  **Producer-Consumer (Packet)**: A producer writes data and flags using `LL16Packet::write()`; the consumer spins on `LL16Packet::read()` [include/mscclpp/packet_device.hpp:88-92]().
2.  **Multi-Block Coordination**: Multiple thread blocks use `DeviceSyncer::sync()` to reach a global barrier within a kernel [include/mscclpp/concurrency_device.hpp:44-61]().
3.  **Resource Pool Management**: Threads use `DeviceSemaphore::acquire()` and `release()` to manage access to a fixed number of buffers or channel slots [include/mscclpp/concurrency_device.hpp:118-126]().
4.  **Device-Host-Device Pipeline**: A GPU thread pushes a `ProxyTrigger` to a `FifoDeviceHandle` [include/mscclpp/fifo_device.hpp:106-135](). The host proxy processes the trigger and signals a `Host2DeviceSemaphoreDeviceHandle`, which the GPU thread polls via `semaphore_.poll()` [include/mscclpp/semaphore_device.hpp:21-25]().

**Sources:** [include/mscclpp/concurrency_device.hpp:17-27, 76-96](), [include/mscclpp/packet_device.hpp:84-92](), [include/mscclpp/port_channel_device.hpp:113-118](), [include/mscclpp/fifo_device.hpp:106-135]()

---

# Page: FIFO and Semaphore Device Handles

# FIFO and Semaphore Device Handles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/concurrency_device.hpp](include/mscclpp/concurrency_device.hpp)
- [include/mscclpp/device.hpp](include/mscclpp/device.hpp)
- [include/mscclpp/fifo_device.hpp](include/mscclpp/fifo_device.hpp)
- [include/mscclpp/packet_device.hpp](include/mscclpp/packet_device.hpp)
- [include/mscclpp/port_channel_device.hpp](include/mscclpp/port_channel_device.hpp)
- [include/mscclpp/semaphore.hpp](include/mscclpp/semaphore.hpp)
- [include/mscclpp/semaphore_device.hpp](include/mscclpp/semaphore_device.hpp)
- [python/csrc/semaphore_py.cpp](python/csrc/semaphore_py.cpp)
- [src/core/semaphore.cc](src/core/semaphore.cc)
- [test/mp_unit/CMakeLists.txt](test/mp_unit/CMakeLists.txt)
- [test/mp_unit/semaphore_perf_tests.cu](test/mp_unit/semaphore_perf_tests.cu)
- [test/unit/fifo_tests.cu](test/unit/fifo_tests.cu)
- [test/unit/numa_tests.cc](test/unit/numa_tests.cc)

</details>



## Purpose and Scope

This document covers the device-side handles for FIFO (First-In-First-Out) operations and semaphore synchronization primitives in MSCCL++. These device handles provide GPU kernels with direct access to communication triggers and synchronization mechanisms that enable efficient host-device and device-device coordination.

The FIFO device handle (`FifoDeviceHandle`) facilitates asynchronous GPU-to-host communication by allowing device threads to push triggers that are processed by the host-side proxy system. The semaphore device handles (`Host2DeviceSemaphoreDeviceHandle` and `MemoryDevice2DeviceSemaphoreDeviceHandle`) provide fine-grained synchronization capabilities between different execution contexts.

For information about the host-side proxy system that processes FIFO triggers, see [Proxy System and FIFO Mechanism](#2.1). For broader device-side communication primitives, see [Memory Channels and Device Handles](#4.1) and [Device Synchronization Primitives](#4.2).

## Device Handle Architecture

The device handle architecture provides GPU kernels with lightweight, high-performance interfaces to the underlying communication infrastructure. These handles abstract the complexities of cross-device and host-device communication while maintaining minimal overhead.

### Device Handle Types and Relationships

```mermaid
graph TB
    subgraph "GPU Device Kernel Context"
        KERNEL["CUDA/HIP Kernel"]
    end
    
    subgraph "Device Handle Layer"
        FIFO_HANDLE["FifoDeviceHandle"]
        H2D_SEM["Host2DeviceSemaphoreDeviceHandle"]
        D2D_SEM["MemoryDevice2DeviceSemaphoreDeviceHandle"]
    end
    
    subgraph "Memory Structures"
        PROXY_TRIGGERS["ProxyTrigger[]<br/>(triggers buffer)"]
        HEAD["uint64_t* head<br/>(device memory)"]
        TAIL["uint64_t* tail<br/>(host memory)"]
        TAIL_CACHE["uint64_t* tailCache<br/>(device memory)"]
        
        INBOUND_TOKEN["uint64_t* inboundToken"]
        EXPECTED_TOKEN["uint64_t* expectedInboundToken"]
        REMOTE_TOKEN["uint64_t* remoteInboundToken"]
    end
    
    subgraph "Host-Side Objects"
        HOST_H2D["Host2DeviceSemaphore"]
        HOST_D2D["MemoryDevice2DeviceSemaphore"]
    end
    
    KERNEL --> FIFO_HANDLE
    KERNEL --> H2D_SEM
    KERNEL --> D2D_SEM
    
    FIFO_HANDLE --> PROXY_TRIGGERS
    FIFO_HANDLE --> HEAD
    FIFO_HANDLE --> TAIL
    FIFO_HANDLE --> TAIL_CACHE
    
    H2D_SEM --> INBOUND_TOKEN
    H2D_SEM --> EXPECTED_TOKEN
    
    D2D_SEM --> INBOUND_TOKEN
    D2D_SEM --> EXPECTED_TOKEN
    D2D_SEM --> REMOTE_TOKEN
    
    HOST_H2D -.-> H2D_SEM
    HOST_D2D -.-> D2D_SEM
```

Sources: [include/mscclpp/fifo_device.hpp:100-163](), [include/mscclpp/semaphore_device.hpp:17-135](), [include/mscclpp/semaphore.hpp:16-105]()

## FifoDeviceHandle

The `FifoDeviceHandle` [include/mscclpp/fifo_device.hpp:100-100]() provides a concurrent FIFO mechanism that enables multiple device threads to push triggers for asynchronous processing by the host-side proxy system. This handle forms the core of MSCCL++'s asynchronous communication architecture.

### FIFO Structure and Components

| Component | Type | Purpose |
|-----------|------|---------|
| `triggers` | `ProxyTrigger*` | Buffer storing trigger pairs [include/mscclpp/fifo_device.hpp:161-161]() |
| `head` | `uint64_t*` | Current write position on device [include/mscclpp/fifo_device.hpp:159-159]() |
| `tail` | `uint64_t*` | Current read position on host [include/mscclpp/fifo_device.hpp:160-160]() |
| `tailCache` | `uint64_t*` | Cached tail for avoiding unnecessary host reads [include/mscclpp/fifo_device.hpp:162-162]() |
| `size` | `uint32_t` | FIFO buffer capacity [include/mscclpp/fifo_device.hpp:158-158]() |

### ProxyTrigger Structure

The `ProxyTrigger` [include/mscclpp/fifo_device.hpp:33-33]() is a 16-byte aligned union containing two 64-bit values. It encodes various operation types:
* `TriggerData` (0x1): Trigger a data transfer [include/mscclpp/fifo_device.hpp:19-19]().
* `TriggerFlag` (0x2): Trigger a signaling operation [include/mscclpp/fifo_device.hpp:20-20]().
* `TriggerSync` (0x4): Trigger a flush [include/mscclpp/fifo_device.hpp:21-21]().

```mermaid
graph LR
    subgraph "ProxyTrigger (16 bytes, aligned)"
        FST["fst: uint64_t<br/>(size + srcOffset)"]
        SND["snd: uint64_t<br/>(dstOffset + IDs + type + semId)"]
    end
    
    subgraph "Bitfields"
        SIZE["size: 32 bits"]
        SRCOFF["srcOffset: 32 bits"]
        DSTOFF["dstOffset: 32 bits"]
        MEMID["Memory IDs: 9 bits each"]
        TYPE["type: 3 bits"]
        SEMID["semaphoreId: 10 bits"]
    end
    
    FST --- SIZE
    FST --- SRCOFF
    SND --- DSTOFF
    SND --- TYPE
    SND --- SEMID
```

Sources: [include/mscclpp/fifo_device.hpp:33-53]()

### FIFO Operations

* **push()**: Atomically increments the `head` and writes the trigger [include/mscclpp/fifo_device.hpp:106-135](). It applies a `flipMask` (bit 63) to `snd` for safe polling by the host [include/mscclpp/fifo_device.hpp:110-111]().
* **poll()**: Checks if a specific `fifoHead` index has been popped by the host [include/mscclpp/fifo_device.hpp:140-148]().
* **sync()**: Spins until the host updates the `tail` beyond the specified `fifoHead` [include/mscclpp/fifo_device.hpp:153-157]().

## Semaphore Device Handles

MSCCL++ provides specialized device handles for synchronization.

### Host2DeviceSemaphoreDeviceHandle

This handle [include/mscclpp/semaphore_device.hpp:17-17]() enables device threads to wait for signals from host threads.

* **poll()**: Returns true if `loadInbound()` is greater than the `loadExpectedInbound()` [include/mscclpp/semaphore_device.hpp:21-25]().
* **wait()**: Blocks until the host increments the `inboundToken` [include/mscclpp/semaphore_device.hpp:28-31]().

### MemoryDevice2DeviceSemaphoreDeviceHandle

This handle [include/mscclpp/semaphore_device.hpp:61-61]() (formerly `SmDevice2DeviceSemaphoreDeviceHandle`) enables direct device-to-device synchronization.

* **signal()**: Uses atomic addition to increment the `remoteInboundToken` [include/mscclpp/semaphore_device.hpp:84-90]().
* **wait()**: Blocks with `memoryOrderAcquire` to ensure prior memory operations are visible [include/mscclpp/semaphore_device.hpp:72-75]().
* **relaxedSignal() / relaxedWait()**: Provides synchronization without memory completion guarantees for pure execution coordination [include/mscclpp/semaphore_device.hpp:78-81](), [include/mscclpp/semaphore_device.hpp:93-99]().

## Architecture-Specific Optimizations

The device handles include specialized code paths for different GPU architectures to maximize throughput and minimize latency.

| Feature | CUDA Optimization | HIP/ROCm Optimization |
|-------------|-------------|---------------|
| **FIFO Push** | Uses `st.global.release.sys.v2.u64` or `__threadfence_system()` for A100 [include/mscclpp/fifo_device.hpp:121-127]() | Uses `atomicStore` with `memoryOrderRelease` [include/mscclpp/fifo_device.hpp:130-131]() |
| **D2D Signal** | Inline assembly `red.release.sys.global.add.u64` [include/mscclpp/semaphore_device.hpp:86-86]() | `atomicFetchAdd` with `memoryOrderRelease` [include/mscclpp/semaphore_device.hpp:88-88]() |
| **Packet Write** | Inline assembly `st.volatile.global.v4.u32` [include/mscclpp/packet_device.hpp:42-43]() | `__builtin_nontemporal_store` [include/mscclpp/packet_device.hpp:47-48]() |

## Low Latency (LL) Packets

For synchronization involving small data payloads, MSCCL++ uses `LL16Packet` [include/mscclpp/packet_device.hpp:19-19]() and `LL8Packet` [include/mscclpp/packet_device.hpp:100-100](). These structures interleave data and flags to ensure that the data is valid as soon as the flag is observed.

```mermaid
classDiagram
    class LL16Packet {
        +uint32_t data1
        +uint32_t flag1
        +uint32_t data2
        +uint32_t flag2
        +write(val, flag)
        +read(flag)
    }
    class LL8Packet {
        +uint32_t data
        +uint32_t flag
        +write(val, flag)
        +read(flag)
    }
```

Sources: [include/mscclpp/packet_device.hpp:19-161]()

## Port Channel Integration

The `BasePortChannelDeviceHandle` [include/mscclpp/port_channel_device.hpp:20-20]() combines a `FifoDeviceHandle` and a `Host2DeviceSemaphoreDeviceHandle` to provide a high-level interface for proxy-based operations.

* **put()**: Pushes a `TriggerData` to the FIFO [include/mscclpp/port_channel_device.hpp:43-46]().
* **signal()**: Pushes a `TriggerFlag` [include/mscclpp/port_channel_device.hpp:58-58]().
* **flush()**: Pushes a `TriggerSync` and waits for completion via `fifo_.sync()` [include/mscclpp/port_channel_device.hpp:107-110]().
* **wait()**: Delegates to the internal semaphore's `wait()` [include/mscclpp/port_channel_device.hpp:118-118]().

Sources: [include/mscclpp/port_channel_device.hpp:20-121]()

---

# Page: Execution System

# Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/algorithm.hpp](include/mscclpp/algorithm.hpp)
- [include/mscclpp/executor.hpp](include/mscclpp/executor.hpp)
- [python/csrc/algorithm.cpp](python/csrc/algorithm.cpp)
- [python/csrc/ext/algorithm_collection_builder_py.cpp](python/csrc/ext/algorithm_collection_builder_py.cpp)
- [python/mscclpp/_core/algorithm.py](python/mscclpp/_core/algorithm.py)
- [python/mscclpp/ext/algorithm_collection_builder.py](python/mscclpp/ext/algorithm_collection_builder.py)
- [src/core/algorithm.cc](src/core/algorithm.cc)
- [src/core/env.cpp](src/core/env.cpp)

</details>



The MSCCL++ Execution System orchestrates the execution of collective communication operations on GPUs. It provides a flexible architecture for defining, loading, and executing communication patterns through a plan-based execution system and an abstraction layer that supports both native C++/CUDA and DSL-defined algorithms.

## System Architecture

The execution system is divided into high-level orchestration, algorithm management, and device-side kernel execution.

### Execution System Components

```mermaid
flowchart TD
    subgraph "Algorithm Abstraction Layer"
        AlgoCol["AlgorithmCollection<br>mscclpp::AlgorithmCollection"]
        Algo["Algorithm (Base Class)<br>mscclpp::Algorithm"]
        NativeAlgo["NativeAlgorithm<br>mscclpp::NativeAlgorithm"]
        DslAlgo["DslAlgorithm<br>mscclpp::DslAlgorithm"]
    end

    subgraph "Execution Orchestration"
        Exec["Executor<br>mscclpp::Executor"]
        Plan["ExecutionPlan<br>mscclpp::ExecutionPlan"]
        Context["ExecutionContext<br>Internal State"]
    end

    subgraph "Device Execution"
        Kernel["ExecutionKernel<br>mscclpp::ExecutionKernel"]
        DevPlan["DeviceExecutionPlan<br>GPU Plan Representation"]
    end

    AlgoCol -->|"selectAlgorithm"| Algo
    Algo <|-- NativeAlgo
    Algo <|-- DslAlgo
    DslAlgo -->|"uses"| Plan
    DslAlgo -->|"calls"| Exec
    Exec -->|"manages"| Context
    Exec -->|"launches"| Kernel
    Kernel -->|"interprets"| DevPlan
```

Sources: [include/mscclpp/algorithm.hpp:50-115](), [include/mscclpp/executor.hpp:58-93](), [src/core/algorithm.cc:90-102]()

### Execution Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Coll as AlgorithmCollection
    participant Algo as Algorithm (Native/DSL)
    participant Exec as Executor
    participant Kernel as ExecutionKernel (GPU)

    App->>Coll: selectAlgorithm(CollectiveRequest)
    Coll-->>App: Algorithm Instance
    App->>Algo: execute(comm, buffers, stream, executor)
    
    alt is DSL Algorithm
        Algo->>Exec: execute(rank, buffers, plan, stream)
        Exec->>Exec: setupExecutionContext()
        Exec->>Kernel: launchKernel<T, PacketType>()
    else is Native Algorithm
        Algo->>Algo: kernelLaunchFunc_(ctx, buffers, stream)
    end
    
    Kernel-->>App: Collective Complete
```

Sources: [src/core/algorithm.cc:41-57](), [src/core/algorithm.cc:166-180](), [include/mscclpp/executor.hpp:87-88]()

## Core Components

### Executor and ExecutionPlan
The `Executor` is the high-level component responsible for invoking execution plans on a communicator [include/mscclpp/executor.hpp:58-63](). It manages the `ExecutionContext`, which caches connections, registered memories, and channels to avoid redundant setup [src/executor/executor.cc:142-194]().

The `ExecutionPlan` represents a compiled collective algorithm, often loaded from a serialized file [include/mscclpp/executor.hpp:25-30](). It encapsulates the metadata and operation sequences required for the `Executor` to function.

For details, see [Executor and ExecutionPlan](#5.1).

### Algorithm Abstraction Layer
MSCCL++ provides a unified interface for collective operations through the `Algorithm` base class [include/mscclpp/algorithm.hpp:50-51](). This allows the library to support two distinct types of implementations:
*   **NativeAlgorithm**: Custom C++/CUDA implementations that provide direct control over kernel launches [include/mscclpp/algorithm.hpp:173-176]().
*   **DslAlgorithm**: Algorithms defined via the MSCCL++ Python DSL and executed via the `Executor` [src/core/algorithm.cc:137-139]().

The `AlgorithmCollection` and `AlgorithmCollectionBuilder` provide the infrastructure for registering these algorithms and selecting the optimal one for a given `CollectiveRequest` (based on message size, world size, etc.) [src/core/algorithm.cc:85-102]().

For details, see [Algorithm Abstraction Layer](#5.2).

### Device Execution and Kernels
The `ExecutionKernel` is the GPU-side component that interprets the `DeviceExecutionPlan` [src/include/execution_kernel.hpp:516-520](). It contains highly optimized handlers for various communication primitives:
*   **Data Movement**: `PUT`, `GET`, `COPY`, and packet-based variants [src/include/execution_common.hpp:32-45]().
*   **Computation**: `REDUCE`, `READ_REDUCE_COPY_SEND`, and NVLS-specific multicast reductions [src/include/execution_common.hpp:46-52]().
*   **Synchronization**: `SIGNAL`, `WAIT`, and `BARRIER` [src/include/execution_common.hpp:53-54]().

The kernel utilizes `MemoryChannel`, `PortChannel`, and `SwitchChannel` device handles to perform these operations directly from the GPU [src/include/execution_common.hpp:10-14]().

For details, see [Device Execution and Kernels](#5.3).

## Execution Context and Caching

To minimize overhead during the critical path of collective execution, the system employs extensive caching.

| Entity | Cached By | Purpose |
| :--- | :--- | :--- |
| `ExecutionContext` | `sendBuff`, `recvBuff`, `plan` | Reuses registered memory and established connections [src/executor/executor.cc:15-22](). |
| `AlgorithmCtx` | `AlgorithmCtxKey` (Buffers + Tag) | Reuses native algorithm state for repeated calls [include/mscclpp/algorithm.hpp:135-146](). |
| `DeviceExecutionPlan` | `DeviceExecutionPlanKey` | Reuses GPU-side plan representation when message sizes change [src/executor/executor.cc:43-52](). |

Sources: [src/core/algorithm.cc:49-54](), [src/executor/executor.cc:142-150]()

## Summary of Operation Types

The execution system supports a wide range of primitives defined in `OperationType` [src/include/execution_common.hpp:32-54]():

| Category | Operations |
| :--- | :--- |
| **Point-to-Point** | `PUT`, `GET`, `PUT_WITH_SIGNAL`, `PUT_WITH_SIGNAL_AND_FLUSH` |
| **Packet-based** | `PUT_PACKET`, `REDUCE_SEND_PACKET`, `COPY_PACKET` |
| **Collective/Reduce** | `REDUCE`, `REDUCE_SEND`, `READ_REDUCE_COPY_SEND`, `MULTI_LOAD_REDUCE_STORE` |
| **Control** | `SIGNAL`, `WAIT`, `BARRIER`, `FLUSH`, `NOP` |

Sources: [src/include/execution_common.hpp:32-54]()

---

# Page: Executor and ExecutionPlan

# Executor and ExecutionPlan

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/executor.hpp](include/mscclpp/executor.hpp)
- [test/execution-files/allreduce.json](test/execution-files/allreduce.json)
- [test/execution-files/allreduce_packet.json](test/execution-files/allreduce_packet.json)
- [test/executor_test.cc](test/executor_test.cc)
- [test/mp_unit/executor_tests.cc](test/mp_unit/executor_tests.cc)

</details>



## Purpose and Scope

This document describes the `Executor`, `ExecutionPlan`, and `ExecutionKernel` components, which form the core execution system of MSCCL++. These components are responsible for loading, preparing, and executing collective communication operations on GPUs. The `ExecutionPlan` loads operation definitions from JSON files, the `Executor` manages resources and execution context setup, and the `ExecutionKernel` handles the actual device-side execution of operations.

## Architecture Overview

The execution system in MSCCL++ consists of three main components: the `ExecutionPlan`, the `Executor`, and the `ExecutionKernel`. The `ExecutionPlan` loads operation definitions from JSON files, the `Executor` sets up resources and manages execution contexts, and the `ExecutionKernel` performs the actual device-side execution.

### Relationship Between Core Execution Components

```mermaid
graph TD
    subgraph "Host-Side Execution System"
        ExecutorClass["Executor"]
        ExecutionPlanClass["ExecutionPlan"] 
        ExecutionContext["ExecutionContext"]
        DeviceExecutionPlan["DeviceExecutionPlan"]
        ExecutionKernelClass["ExecutionKernel"]
        
        ExecutorClass -- "uses" --> ExecutionPlanClass
        ExecutorClass -- "creates" --> ExecutionContext
        ExecutorClass -- "calls" --> ExecutionKernelClass
        ExecutionContext -- "contains" --> DeviceExecutionPlan
        ExecutionKernelClass -- "launches" --> DeviceKernel
    end
    
    subgraph "Plan Definition"
        Operation["Operation"]
        ChannelInfo["ChannelInfo"] 
        NvlsInfo["NvlsInfo"]
        JSONPlan["JSON Plan File"]
        
        ExecutionPlanClass -- "defines" --> Operation
        ExecutionPlanClass -- "defines" --> ChannelInfo
        ExecutionPlanClass -- "defines" --> NvlsInfo
        JSONPlan -- "loaded by" --> ExecutionPlanClass
    end
    
    subgraph "Managed Resources"
        Connections["connections"]
        MemoryChannels["memoryChannels"]
        PortChannels["portChannels"]
        NvlsChannels["nvlsChannels"]
        RegisteredMemory["registeredMemories"]
        ProxyService["proxyService"]
        
        ExecutionContext -- "manages" --> Connections
        ExecutionContext -- "manages" --> MemoryChannels
        ExecutionContext -- "manages" --> PortChannels
        ExecutionContext -- "manages" --> NvlsChannels
        ExecutionContext -- "manages" --> RegisteredMemory
        ExecutionContext -- "manages" --> ProxyService
    end
    
    subgraph "Device-Side Execution"
        DeviceKernel["executionKernel<<__global__>>"]
        HandlePut["handlePut"]
        HandleGet["handleGet"]
        HandleReduceSend["handleReduceSend"]
        HandleSignal["handleSignal"]
        HandleWait["handleWait"]
        
        DeviceKernel -- "calls" --> HandlePut
        DeviceKernel -- "calls" --> HandleGet
        DeviceKernel -- "calls" --> HandleReduceSend
        DeviceKernel -- "calls" --> HandleSignal
        DeviceKernel -- "calls" --> HandleWait
        DeviceExecutionPlan -- "used by" --> DeviceKernel
    end
```

Sources: [include/mscclpp/executor.hpp:25-55](), [include/mscclpp/executor.hpp:58-93]()

### Execution Workflow

```mermaid
sequenceDiagram
    participant App as Application
    participant Executor as Executor
    participant ExecPlan as ExecutionPlan
    participant ExecKernel as ExecutionKernel
    participant Device as GPU Device
    
    App->>ExecPlan: "Create ExecutionPlan(planPath, rank)"
    ExecPlan->>ExecPlan: "Load plan from JSON file"
    
    App->>Executor: "execute(rank, sendbuff, recvbuff, ...)"
    
    Executor->>ExecKernel: "ExecutionKernel::launchKernel()"
    ExecKernel->>Device: "executionKernel<<<blocks, threads>>>()"
    
    Device->>Device: "Load DeviceExecutionPlan to shared memory"
    Device->>Device: "Execute operations loop"
    
    loop For each operation
        Device->>Device: "Call operation handler (handlePut, handleGet, etc.)"
    end
    
    Device-->>ExecKernel: "Kernel complete"
    ExecKernel-->>Executor: "Return"
    Executor-->>App: "Return"
```

Sources: [include/mscclpp/executor.hpp:30-30](), [include/mscclpp/executor.hpp:87-88](), [test/executor_test.cc:72-74](), [test/mp_unit/executor_tests.cc:62-63]()

## ExecutionPlan

The `ExecutionPlan` is responsible for loading and interpreting a JSON-based execution plan, which defines the operations to be performed for collective communication.

### Structure

The `ExecutionPlan` encapsulates metadata about a collective algorithm. The concrete implementation is hidden behind a PIMPL pointer `impl_` [include/mscclpp/executor.hpp:51-52]().

Key properties accessible via the public API include:
- **Name**: Human-readable name of the plan [include/mscclpp/executor.hpp:36-36]().
- **Collective**: The collective operation implemented (e.g., "allreduce") [include/mscclpp/executor.hpp:39-39]().
- **Message Size Range**: Minimum and maximum valid message sizes [include/mscclpp/executor.hpp:42-45]().
- **In-Place**: Whether the plan performs operations in-place [include/mscclpp/executor.hpp:48-48]().

### JSON Definition

Plans are defined in JSON files that specify threadblock-level operations, channel types, and buffer mappings.

| Field | Description | Example |
|-------|-------------|---------|
| `protocol` | Communication protocol | "Simple", "LL" [test/execution-files/allreduce.json:4](), [test/execution-files/allreduce_packet.json:4]() |
| `threadblocks` | List of threadblock configurations | [test/execution-files/allreduce.json:13]() |
| `ops` | Sequence of primitives (e.g., `ppkt`, `respkt`, `signal`) | [test/execution-files/allreduce_packet.json:16]() |
| `channel_type` | Transport abstraction used | "memory" [test/execution-files/allreduce.json:22]() |

Sources: [test/execution-files/allreduce.json:1-10](), [test/execution-files/allreduce_packet.json:1-10]()

## Executor

The `Executor` is the high-level class responsible for invoking execution plans on a `Communicator` [include/mscclpp/executor.hpp:57-58]().

### Construction and Resources

An `Executor` is constructed using a `Communicator` instance and an optional default scratch buffer [include/mscclpp/executor.hpp:63-63](). It manages internal resources required to translate an `ExecutionPlan` into active GPU kernels.

### The Execute Method

The core function of the `Executor` is the `execute` method [include/mscclpp/executor.hpp:87-88]():

```cpp
void execute(int rank, void* sendbuff, void* recvBuff, size_t sendBuffSize, size_t recvBuffSize, 
             DataType dataType, const ExecutionPlan& plan, cudaStream_t stream, 
             PacketType packetType = PacketType::LL16);
```

This method dispatches the given plan on the provided CUDA stream. It handles:
1. Mapping application buffers (send/recv) to the plan's requirements.
2. Selecting the appropriate low-latency packet format (`LL8` or `LL16`) [include/mscclpp/executor.hpp:15-18]().
3. Dispatching the operation to the GPU.

Sources: [include/mscclpp/executor.hpp:57-93](), [test/executor_test.cc:72-74]()

## Execution System Integration

The interaction between the `Executor` and `ExecutionPlan` is typically observed in benchmarking and unit tests.

### Execution Workflow in Code

A typical execution sequence follows these steps:
1. **Initialize Bootstrap and Communicator**: Setup the communication group [test/executor_test.cc:118-124]().
2. **Instantiate Executor**: `std::make_shared<mscclpp::Executor>(communicator)` [test/executor_test.cc:125-125]().
3. **Load Plan**: `mscclpp::ExecutionPlan plan(executionPlanPath, rank)` [test/executor_test.cc:131-131]().
4. **Execute**: Call `executor->execute(...)` within a CUDA stream [test/executor_test.cc:72-74]().

### Packet Types

The system supports two packet formats for low-latency (`LL`) transports:
- **LL8**: 8-byte low-latency packet [include/mscclpp/executor.hpp:16-16]().
- **LL16**: 16-byte low-latency packet [include/mscclpp/executor.hpp:17-17]().

These are selected at execution time via the `PacketType` enum [include/mscclpp/executor.hpp:15-18]().

Sources: [test/executor_test.cc:53-62](), [test/executor_test.cc:113-116](), [test/mp_unit/executor_tests.cc:38-38]()

## Testing and Validation

The execution system is validated through multi-process unit tests and performance benchmarks.

- **ExecutorTest**: Validates collectives like `TwoNodesAllreduce` by loading JSON plans and verifying execution on a `cudaStream_t` [test/mp_unit/executor_tests.cc:53-65]().
- **Benchmark Tooling**: `test/executor_test.cc` provides a utility to measure latency of plans using `cudaGraph` for stable timing [test/executor_test.cc:64-92]().

Sources: [test/mp_unit/executor_tests.cc:53-65](), [test/executor_test.cc:64-92]()

---

# Page: Algorithm Abstraction Layer

# Algorithm Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/mscclpp-torch-integration.md](docs/guide/mscclpp-torch-integration.md)
- [examples/torch-integration/customized_comm_with_default_algo.py](examples/torch-integration/customized_comm_with_default_algo.py)
- [examples/torch-integration/customized_comm_with_tuning.py](examples/torch-integration/customized_comm_with_tuning.py)
- [include/mscclpp/algorithm.hpp](include/mscclpp/algorithm.hpp)
- [python/csrc/algorithm.cpp](python/csrc/algorithm.cpp)
- [python/csrc/ext/algorithm_collection_builder_py.cpp](python/csrc/ext/algorithm_collection_builder_py.cpp)
- [python/mscclpp/_core/algorithm.py](python/mscclpp/_core/algorithm.py)
- [python/mscclpp/ext/algorithm_collection_builder.py](python/mscclpp/ext/algorithm_collection_builder.py)
- [python/mscclpp/language/collectives.py](python/mscclpp/language/collectives.py)
- [python/mscclpp/language/program.py](python/mscclpp/language/program.py)
- [python/test/executor_test.py](python/test/executor_test.py)
- [python/test/executor_test_verifier.cu](python/test/executor_test_verifier.cu)
- [src/core/algorithm.cc](src/core/algorithm.cc)
- [src/core/env.cpp](src/core/env.cpp)
- [src/ext/collectives/algorithm_collection_builder.cc](src/ext/collectives/algorithm_collection_builder.cc)
- [src/ext/collectives/allreduce/allreduce_nvls_block_pipeline.cu](src/ext/collectives/allreduce/allreduce_nvls_block_pipeline.cu)
- [src/ext/collectives/allreduce/allreduce_nvls_packet.cu](src/ext/collectives/allreduce/allreduce_nvls_packet.cu)
- [src/ext/collectives/allreduce/allreduce_nvls_warp_pipeline.cu](src/ext/collectives/allreduce/allreduce_nvls_warp_pipeline.cu)
- [src/ext/collectives/allreduce/allreduce_nvls_zero_copy.cu](src/ext/collectives/allreduce/allreduce_nvls_zero_copy.cu)
- [src/ext/collectives/include/allreduce/allreduce_nvls_block_pipeline.hpp](src/ext/collectives/include/allreduce/allreduce_nvls_block_pipeline.hpp)
- [src/ext/collectives/include/allreduce/allreduce_nvls_packet.hpp](src/ext/collectives/include/allreduce/allreduce_nvls_packet.hpp)
- [src/ext/collectives/include/collective_utils.hpp](src/ext/collectives/include/collective_utils.hpp)
- [src/ext/nccl/algorithm_selector.cc](src/ext/nccl/algorithm_selector.cc)

</details>



The Algorithm Abstraction Layer provides a unified interface for registering, selecting, and executing collective communication algorithms in MSCCL++. It abstracts the differences between native C++/CUDA implementations and DSL-based algorithms (defined via execution plans), allowing the library to choose the most efficient implementation based on hardware capabilities, message sizes, and data types.

## Architecture Overview

The abstraction layer is built around several key classes that manage the lifecycle of an algorithm from definition to execution.

### Key Components

*   **`Algorithm`**: The base abstract class defining the interface for all collective operations [include/mscclpp/algorithm.hpp:50-115]().
*   **`NativeAlgorithm`**: A C++ implementation that wraps native CUDA/HIP kernels and manages context caching [include/mscclpp/algorithm.hpp:173-200]().
*   **`DslAlgorithm`**: An implementation that executes MSCCL++ DSL programs via the `Executor` [src/core/algorithm.cc:137-142]().
*   **`AlgorithmCollection`**: A registry that stores algorithms mapped by collective name and provides selection logic [src/core/algorithm.cc:85-115]().
*   **`AlgorithmCollectionBuilder`**: A factory for creating and populating collections with default or custom algorithms [src/ext/collectives/algorithm_collection_builder.cc:21-50]().

### Entity Relationship Diagram

```mermaid
classDiagram
    class Algorithm {
        <<abstract>>
        +name() string
        +collective() string
        +execute() CommResult
        +messageRange() pair
    }
    class NativeAlgorithm {
        -initFunc_
        -kernelLaunchFunc_
        -contexts_ map
        +execute()
    }
    class DslAlgorithm {
        -plan_ ExecutionPlan
        +execute()
    }
    class AlgorithmCollection {
        -algoMapByCollective_ map
        -algoSelector_ function
        +selectAlgorithm(request)
    }
    class AlgorithmCollectionBuilder {
        -algoBuilders_ vector
        +build() AlgorithmCollection
        +buildDefaultAlgorithms()
    }

    Algorithm <|-- NativeAlgorithm
    Algorithm <|-- DslAlgorithm
    AlgorithmCollection o-- Algorithm
    AlgorithmCollectionBuilder ..> AlgorithmCollection : creates
```

Sources: [include/mscclpp/algorithm.hpp:50-188](), [src/core/algorithm.cc:85-139](), [src/ext/collectives/algorithm_collection_builder.cc:42-50]()

## Algorithm Execution Flow

When a collective operation is requested, the system selects an algorithm and executes it. Native algorithms utilize a context-caching mechanism to avoid repeated setup overhead for the same buffer configurations.

### Native Algorithm Execution Logic

Native algorithms use an `AlgorithmCtxKey` to cache `AlgorithmCtx` objects. These contexts contain pre-initialized channels, semaphores, and device handles [src/ext/collectives/include/collective_utils.hpp:71-88]().

```mermaid
sequenceDiagram
    participant User
    participant NA as NativeAlgorithm
    participant Ctx as ContextCache
    participant Kernel as CUDA_Kernel

    User->>NA: execute(comm, input, output, size, dtype)
    NA->>NA: Check if initialized
    opt Not Initialized
        NA->>NA: call initFunc_(comm)
    end
    NA->>NA: generateCtxKey(input, output, size)
    NA->>Ctx: find(key)
    alt Context Missing
        NA->>NA: call contextInitFunc_(comm, ...)
        NA->>Ctx: store(new_ctx)
    end
    NA->>Kernel: launch(ctx, input, output, size, stream)
    Kernel-->>User: CommResult
```

Sources: [src/core/algorithm.cc:41-57](), [include/mscclpp/algorithm.hpp:135-146](), [src/ext/collectives/include/collective_utils.hpp:71-88]()

## Algorithm Selection and Registration

The `AlgorithmCollection` uses an `AlgoSelectFunc` to match a `CollectiveRequest` to the best available algorithm.

### Selection Logic

The selection process evaluates several constraints:
1.  **Collective Type**: (e.g., "allreduce", "allgather") [src/ext/nccl/algorithm_selector.cc:47]().
2.  **Message Size**: Must fall within the algorithm's `messageRange` [src/ext/nccl/algorithm_selector.cc:51-52]().
3.  **Topology**: `worldSize` and `nRanksPerNode` must match algorithm constraints [src/ext/nccl/algorithm_selector.cc:45-46]().
4.  **Hardware Features**: Availability of NVLS (NVLink Switch) or specific GPU architectures (e.g., Blackwell) [src/ext/nccl/algorithm_selector.cc:63-68]().

### Algorithm Selector Diagram

```mermaid
graph TD
    REQ["CollectiveRequest"] --> SELECTOR["AlgorithmCollection::selectAlgorithm"]
    SELECTOR --> PRIMARY["Primary AlgoSelectFunc"]
    PRIMARY -- "Match Found" --> SUCCESS["Return Algorithm"]
    PRIMARY -- "No Match" --> FALLBACK["Fallback AlgoSelectFunc"]
    FALLBACK -- "Match Found" --> SUCCESS
    FALLBACK -- "No Match" --> NCCL["Fallback to NCCL/RCCL"]
    
    subgraph "Selection Criteria"
        C1["World Size / Ranks per Node"]
        C2["Message Size Range"]
        C3["DataType (NVLS support)"]
        C4["Symmetric Memory Mode"]
    end
    
    PRIMARY -.-> C1
    PRIMARY -.-> C2
```

Sources: [src/core/algorithm.cc:90-102](), [src/ext/nccl/algorithm_selector.cc:44-56](), [src/ext/nccl/algorithm_selector.cc:97-145]()

## Default Algorithm Collection

The `AlgorithmCollectionBuilder` provides a standard set of algorithms optimized for different message sizes and transports.

| Algorithm Name | Collective | Transport / Feature | Message Size Range (Typical) |
| :--- | :--- | :--- | :--- |
| `default_allreduce_nvls_packet` | allreduce | NVLS + LL8 Packet | <= 32KB [src/ext/nccl/algorithm_selector.cc:66-68]() |
| `default_allreduce_packet` | allreduce | LL16 Packet | <= 1MB [src/ext/nccl/algorithm_selector.cc:88-89]() |
| `default_allreduce_nvls_zero_copy` | allreduce | NVLS + cuMemMap | Large messages [src/ext/nccl/algorithm_selector.cc:90-92]() |
| `default_allreduce_rsag` | allreduce | Reduce-Scatter + All-Gather | > 2MB (Non-symmetric) [src/ext/nccl/algorithm_selector.cc:79-81]() |
| `default_allgather_fullmesh2` | allgather | Direct Peer Memory | <= 32MB [src/ext/nccl/algorithm_selector.cc:152-155]() |

Sources: [src/ext/collectives/algorithm_collection_builder.cc:68-103](), [src/ext/nccl/algorithm_selector.cc:58-167]()

## Python Interface

The abstraction layer is exposed to Python through `nanobind` and high-level wrapper classes in `mscclpp._core.algorithm`.

*   **`mscclpp.Algorithm`**: Wraps `CppAlgorithm`. Supports execution and property inspection [python/mscclpp/_core/algorithm.py:28-41]().
*   **`mscclpp.AlgorithmCollectionBuilder`**: Allows Python users to build collections and register custom DSL-based algorithms [python/mscclpp/_core/algorithm.py:218-232]().

### Python Integration Example
Python users can load default algorithms and select them by name or via the automated selector:
```python
collection = mscclpp.AlgorithmCollectionBuilder().build_default_algorithms(
    scratch_buffer=ptr, scratch_buffer_size=size, rank=my_rank
)
algo = collection.get_algorithms_by_collective("allreduce")["default_allreduce_nvls_packet"]
algo.execute(comm, input_ptr, output_ptr, size, size, dtype, mscclpp.ReduceOp.SUM, stream)
```
Sources: [python/mscclpp/_core/algorithm.py:165-180](), [docs/guide/mscclpp-torch-integration.md:98-106](), [docs/guide/mscclpp-torch-integration.md:139-148]()

---

# Page: Device Execution and Kernels

# Device Execution and Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/gpu_data_types.hpp](include/mscclpp/gpu_data_types.hpp)
- [python/mscclpp/utils.py](python/mscclpp/utils.py)
- [src/core/executor/execution_kernel.cu](src/core/executor/execution_kernel.cu)
- [src/core/include/execution_kernel.hpp](src/core/include/execution_kernel.hpp)
- [src/core/include/reduce_kernel.hpp](src/core/include/reduce_kernel.hpp)
- [src/ext/collectives/allreduce/allreduce_packet.cu](src/ext/collectives/allreduce/allreduce_packet.cu)
- [src/ext/collectives/include/allreduce/common.hpp](src/ext/collectives/include/allreduce/common.hpp)
- [src/ext/nccl/datatype_conversion.hpp](src/ext/nccl/datatype_conversion.hpp)

</details>



This page describes the device-side execution environment of MSCCL++, focusing on the kernel implementations, the plan-based execution system, and the reduction infrastructure used for collective operations. MSCCL++ offloads communication logic to the GPU, allowing kernels to drive data movement and synchronization directly.

## Overview of Device Execution

MSCCL++ utilizes a specialized execution system where collective algorithms are represented as a sequence of operations (e.g., `Signal`, `Wait`, `Put`, `Get`, `Reduce`). These operations are executed by a persistent or on-demand CUDA/HIP kernel that interprets an `ExecutionPlan`.

### Execution Context Management

The execution context on the device is managed through shared memory and global device handles. When a kernel is launched, it initializes shared memory pointers to various channel types and buffer metadata to minimize global memory latency during the execution loop.

| Entity | Role |
| :--- | :--- |
| `DeviceSyncer` | Provides barrier synchronization across thread blocks within a kernel [src/core/include/execution_kernel.hpp:26-26](). |
| `DeviceSemaphore` | Manages synchronization between different GPUs or the host [src/core/include/execution_kernel.hpp:27-27](). |
| `DeviceHandle` | A device-side pointer/structure used to access `MemoryChannel`, `PortChannel`, or `SwitchChannel` [src/core/include/execution_kernel.hpp:29-31](). |

### Data Flow in Execution Kernels

The following diagram illustrates how the `executionKernel` processes operations from the `DeviceExecutionPlan`.

**Execution Kernel Operation Flow**
```mermaid
graph TD
    subgraph "Device Execution Loop"
        Start["executionKernel Start"] --> LoadPlan["Load Operation from DeviceExecutionPlan"]
        LoadPlan --> OpType{"Operation Type?"}
        
        OpType -- "BARRIER" --> HandleBarrier["handleBarrier() via DeviceSyncer"]
        OpType -- "SIGNAL" --> HandleSignal["handleSignal() via Channel"]
        OpType -- "WAIT" --> HandleWait["handleWait() via Channel"]
        OpType -- "PUT" --> HandlePut["handlePut() Data Transfer"]
        OpType -- "GET" --> HandleGet["handleGet() Data Transfer"]
        OpType -- "REDUCE" --> HandleReduce["handleReduce() via reduce_kernel.hpp"]
        
        HandleBarrier --> Next["Next Operation"]
        HandleSignal --> Next
        HandleWait --> Next
        HandlePut --> Next
        HandleGet --> Next
        HandleReduce --> Next
        Next --> LoadPlan
    end

    subgraph "Memory Buffers"
        InputBuff[("Input Buffer")]
        OutputBuff[("Output Buffer")]
        ScratchBuff[("Scratch Buffer")]
    end

    HandlePut -.-> InputBuff
    HandleGet -.-> OutputBuff
    HandleReduce -.-> ScratchBuff
```
**Sources:** [src/core/include/execution_kernel.hpp:70-130](), [src/core/include/execution_kernel.hpp:147-165]().

---

## Core Kernel Implementation

### The Execution Kernel
The primary entry point for plan-based execution is `executionKernel`. It is templated by data type, packet type, and scratch memory reuse policy.

- **Kernel Launching**: The `ExecutionKernel::launchKernel` function dispatches the correct template instantiation based on the `DataType` (e.g., `INT32`, `FLOAT16`, `BFLOAT16`) [src/core/executor/execution_kernel.cu:14-85]().
- **Buffer Mapping**: The kernel uses `getBuffer` to resolve virtual buffer types (`INPUT`, `OUTPUT`, `SCRATCH`) to actual device pointers [src/core/include/execution_kernel.hpp:45-56]().
- **Scratch Management**: If `ReuseScratch` is enabled, offsets into the scratch buffer are calculated modulo the `scratchChunkSize_` to allow pipelined operations in limited memory [src/core/include/execution_kernel.hpp:59-67]().

### Primitive Operations
Individual operations are implemented as inline device functions:
- **`handleSignal` / `handleWait`**: Interacts with `MemoryChannel` or `PortChannel` to coordinate data availability [src/core/include/execution_kernel.hpp:82-117]().
- **`handlePut` / `handleGet`**: Performs bulk data transfers. For `PORT` channels, it uses `putWithSignal` to combine data movement and synchronization [src/core/include/execution_kernel.hpp:167-180]().
- **`handleFlush`**: Ensures that remote memory writes are visible, typically used with InfiniBand transports [src/core/include/execution_kernel.hpp:119-126]().

**Sources:** [src/core/include/execution_kernel.hpp:74-185](), [src/core/executor/execution_kernel.cu:10-86]().

---

## Reduction Infrastructure

MSCCL++ provides a highly optimized reduction infrastructure in `reduce_kernel.hpp`. This system supports multiple data types and vectorization to saturate memory bandwidth.

### Vectorized Reductions
The library uses `VectorType` aliases (e.g., `f16x2`, `f32x4`) to perform SIMD-like operations on the GPU [include/mscclpp/gpu_data_types.hpp:151-172](). 

- **`cal_elements`**: The basic scalar reduction logic for `SUM` and `MIN` operations [src/core/include/reduce_kernel.hpp:16-24]().
- **`cal_vector`**: A wrapper that automatically selects the appropriate vector computation type based on the underlying element type. For example, `__half` elements are reduced using `f16x2` vector helpers [src/core/include/reduce_kernel.hpp:57-77]().

### NVLS (NVIDIA Link Switch) Reductions
For hardware supporting NVLS (Hopper architecture and newer), MSCCL++ utilizes specialized multi-memory instructions:
- **`multimemLoadReduce`**: Loads data from a remote NVLS multicast group and reduces it into a local register [src/ext/collectives/include/allreduce/common.hpp:57-57]().
- **`multimemStore`**: Stores the reduced result back to the multicast group [src/ext/collectives/include/allreduce/common.hpp:58-58]().

**Sources:** [src/core/include/reduce_kernel.hpp:15-78](), [src/ext/collectives/include/allreduce/common.hpp:40-70]().

---

## Specialized Collective Kernels

While the `ExecutionKernel` is generic, MSCCL++ also includes specialized kernels for high-performance collectives like `allreducePacket`.

### Packet-Based AllReduce
The `allreducePacket` kernel implements a multi-step reduction using `LLPacket` structures to achieve low-latency communication on single-node systems [src/ext/collectives/allreduce/allreduce_packet.cu:15-24]().

1.  **Step 1**: Write local data to peer scratch buffers using `putPackets` [src/ext/collectives/allreduce/allreduce_packet.cu:89-91]().
2.  **Step 2**: Read packets from scratch, reduce them locally, and write the result to a remote result scratch area [src/ext/collectives/allreduce/allreduce_packet.cu:93-115]().
3.  **Step 3**: Collect the final reduced results from the result scratch area [src/ext/collectives/allreduce/allreduce_packet.cu:117-124]().

**Kernel Architecture Mapping**
```mermaid
graph LR
    subgraph "GPU Kernel Space"
        K[allreducePacket]
        SHM["Shared Memory (Channels)"]
    end

    subgraph "Communication Primitives"
        MC["MemoryChannel::putPackets"]
        LLP["LLPacket::read/write"]
    end

    subgraph "Reduction Logic"
        CV["cal_vector<T, OpType>"]
    end

    K --> SHM
    K --> MC
    MC --> LLP
    K --> CV
```
**Sources:** [src/ext/collectives/allreduce/allreduce_packet.cu:83-115](), [src/core/include/reduce_kernel.hpp:57-77]().

---

## Data Type Support

MSCCL++ defines a unified `DataType` enum and provides conversion utilities for integration with other libraries like NCCL.

| MSCCLPP DataType | Underlying C++ Type | Bytes |
| :--- | :--- | :--- |
| `INT32` | `int32_t` | 4 |
| `FLOAT16` | `half` / `__half` | 2 |
| `BFLOAT16` | `__bfloat16` | 2 |
| `FLOAT8_E4M3` | `__fp8_e4m3` | 1 |
| `UINT8` | `uint8_t` | 1 |

**Sources:** [include/mscclpp/gpu_data_types.hpp:70-79](), [src/ext/nccl/datatype_conversion.hpp:41-57]().

---

# Page: NCCL Compatibility Layer

# NCCL Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/mscclpp-torch-integration.md](docs/guide/mscclpp-torch-integration.md)
- [examples/customized-collective-algorithm/customized_allgather.cu](examples/customized-collective-algorithm/customized_allgather.cu)
- [examples/torch-integration/customized_comm_with_default_algo.py](examples/torch-integration/customized_comm_with_default_algo.py)
- [examples/torch-integration/customized_comm_with_tuning.py](examples/torch-integration/customized_comm_with_tuning.py)
- [include/mscclpp/executor.hpp](include/mscclpp/executor.hpp)
- [src/ext/collectives/algorithm_collection_builder.cc](src/ext/collectives/algorithm_collection_builder.cc)
- [src/ext/collectives/allreduce/allreduce_nvls_block_pipeline.cu](src/ext/collectives/allreduce/allreduce_nvls_block_pipeline.cu)
- [src/ext/collectives/allreduce/allreduce_nvls_packet.cu](src/ext/collectives/allreduce/allreduce_nvls_packet.cu)
- [src/ext/collectives/allreduce/allreduce_nvls_warp_pipeline.cu](src/ext/collectives/allreduce/allreduce_nvls_warp_pipeline.cu)
- [src/ext/collectives/allreduce/allreduce_nvls_zero_copy.cu](src/ext/collectives/allreduce/allreduce_nvls_zero_copy.cu)
- [src/ext/collectives/include/allreduce/allreduce_nvls_block_pipeline.hpp](src/ext/collectives/include/allreduce/allreduce_nvls_block_pipeline.hpp)
- [src/ext/collectives/include/allreduce/allreduce_nvls_packet.hpp](src/ext/collectives/include/allreduce/allreduce_nvls_packet.hpp)
- [src/ext/collectives/include/collective_utils.hpp](src/ext/collectives/include/collective_utils.hpp)
- [src/ext/nccl/algorithm_selector.cc](src/ext/nccl/algorithm_selector.cc)
- [test/nvls_test.cu](test/nvls_test.cu)
- [tools/lint.sh](tools/lint.sh)

</details>



## Purpose and Scope

The NCCL Compatibility Layer provides a high-level interface for MSCCL++ that can serve as a drop-in replacement for NVIDIA's NCCL (NVIDIA Collective Communications Library) or AMD's RCCL. It implements standard collective communication APIs while leveraging MSCCL++'s low-latency transport and GPU-driven execution model.

This layer handles the complexity of selecting the optimal communication strategy—whether using MSCCL++'s native kernels, compiled execution plans, or falling back to an external NCCL library.

For implementation details, see [NCCL API Implementation](#6.1). For the decision logic behind performance optimization, see [Algorithm Selection and Fallback](#6.2).

## Architecture Overview

The compatibility layer translates high-level collective requests into specific MSCCL++ primitives. It bridges the gap between the standard NCCL API and the underlying `Executor`, `Algorithm`, and `Channel` systems.

### Code Entity Mapping: NCCL to MSCCL++

The following diagram illustrates how standard NCCL concepts map to specific MSCCL++ code entities.

```mermaid
graph TD
    subgraph "NCCL Concept Space"
        NCCL_COMM["ncclComm_t"]
        NCCL_OP["ncclAllReduce/ncclAllGather"]
        NCCL_DTYPE["ncclDataType_t"]
    end

    subgraph "MSCCL++ Code Entity Space"
        MS_COMM["mscclpp::Communicator<br/>(src/ext/collectives/include/collective_utils.hpp)"]
        MS_ALGO["mscclpp::Algorithm<br/>(include/mscclpp/algorithm.hpp)"]
        MS_EXEC["mscclpp::Executor<br/>(include/mscclpp/executor.hpp)"]
        MS_COLL["mscclpp::AlgorithmCollection<br/>(src/ext/collectives/algorithm_collection_builder.cc)"]
    end

    NCCL_COMM --> MS_COMM
    NCCL_OP --> MS_ALGO
    NCCL_OP --> MS_EXEC
    NCCL_DTYPE --> MS_COLL
```

**Sources:** [src/ext/collectives/include/collective_utils.hpp:71-88](), [include/mscclpp/executor.hpp:58-93](), [src/ext/collectives/algorithm_collection_builder.cc:42-50]()

## Algorithm Selection and Dispatch

A key responsibility of this layer is selecting the most efficient algorithm for a given message size and hardware configuration. MSCCL++ provides a rich set of native algorithms, particularly for NVLink Switch (NVLS) enabled systems like NVIDIA Hopper and Blackwell.

### Algorithm Selection Logic

The selection logic evaluates several criteria to dispatch the best kernel:
1.  **Hardware Capability:** Presence of NVLS (NVLink SHARP) [src/ext/nccl/algorithm_selector.cc:14-42]().
2.  **Message Size:** Different algorithms are used for "Very Small" (<=16KB), "Small" (<=32KB), and "Large" messages [src/ext/nccl/algorithm_selector.cc:112-134]().
3.  **Memory Type:** Whether the buffer is allocated via symmetric memory (`cuMemMap`) [src/ext/nccl/algorithm_selector.cc:110-111]().

| Algorithm Name | Use Case | Implementation File |
| :--- | :--- | :--- |
| `default_allreduce_nvls_packet` | Small messages via NVLS | [src/ext/collectives/allreduce/allreduce_nvls_packet.cu:14-53]() |
| `default_allreduce_rsag_zero_copy` | Large messages, zero-copy | [src/ext/collectives/algorithm_collection_builder.cc:95-97]() |
| `default_allreduce_fullmesh` | General fallback for AMD/Non-NVLS | [src/ext/nccl/algorithm_selector.cc:135-141]() |

For details, see [Algorithm Selection and Fallback](#6.2).

## Execution Strategy

When a collective operation is invoked, the compatibility layer uses either a **Native Algorithm** (C++/CUDA kernels) or an **Execution Plan** (compiled DSL).

### Execution Flow

The `Executor` class is responsible for dispatching these operations onto CUDA streams.

```mermaid
sequenceDiagram
    participant API as NCCL API Wrapper
    participant Selector as AlgorithmSelector
    participant Exec as mscclpp::Executor
    participant Kernel as GPU Kernel

    API->>Selector: selectSingleNodeAllreduce(request)
    Selector-->>API: returns mscclpp::Algorithm
    API->>Exec: execute(plan/algo, stream)
    Exec->>Kernel: Launch (e.g., allreduceNvlsPacket)
```

**Sources:** [src/ext/nccl/algorithm_selector.cc:97-145](), [include/mscclpp/executor.hpp:87-88](), [src/ext/collectives/allreduce/allreduce_nvls_packet.cu:102-129]()

## Resource Management

The compatibility layer manages a complex set of resources via the `AlgorithmCtx` (Algorithm Context). This context caches the necessary `MemoryChannel`, `SwitchChannel`, and `Semaphore` handles to avoid expensive re-initialization during the data path.

*   **Memory Channels:** Used for direct Peer-to-Peer (P2P) transfers [src/ext/collectives/include/collective_utils.hpp:38-41]().
*   **NVLS Channels:** Used for hardware-accelerated multicast and reduction [src/ext/collectives/include/collective_utils.hpp:53-54]().
*   **Scratch Buffers:** Managed memory for intermediate reduction steps [src/ext/collectives/include/collective_utils.hpp:33]().

**Sources:** [src/ext/collectives/include/collective_utils.hpp:71-88](), [src/ext/collectives/allreduce/allreduce_nvls_packet.cu:88-100]()

## Child Pages
- [NCCL API Implementation](#6.1) — Detailed mapping of NCCL functions to MSCCL++ internal logic.
- [Algorithm Selection and Fallback](#6.2) — Deep dive into the `AlgorithmSelector` and external library fallback mechanisms.

---

# Page: NCCL API Implementation

# NCCL API Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure-pipelines/rccl-api-test.yml](.azure-pipelines/rccl-api-test.yml)
- [README.md](README.md)
- [examples/customized-collective-algorithm/customized_allgather.cu](examples/customized-collective-algorithm/customized_allgather.cu)
- [include/mscclpp/executor.hpp](include/mscclpp/executor.hpp)
- [src/ext/nccl/nccl.cc](src/ext/nccl/nccl.cc)
- [test/nvls_test.cu](test/nvls_test.cu)
- [tools/lint.sh](tools/lint.sh)

</details>



## Purpose and Scope

This document details the NCCL-compatible API implementation in MSCCL++, which provides a drop-in replacement layer for standard NCCL collective communication operations. The implementation translates NCCL API calls to MSCCL++ primitives while maintaining full compatibility with existing NCCL-based applications.

The implementation is primarily located in the `src/ext/nccl/` directory, providing an `extern "C"` interface that mirrors the standard NCCL header. It supports both native MSCCL++ execution paths and a dynamic fallback mechanism to an external NCCL shared library.

## Architecture Overview

The NCCL API implementation acts as a compatibility bridge between standard NCCL applications and the MSCCL++ communication stack. It implements the complete NCCL API surface while leveraging MSCCL++ primitives for actual communication.

### API Layer Architecture

```mermaid
graph TB
    subgraph "NCCL API Layer"
        API["NCCL API Functions<br/>ncclCommInitRank<br/>ncclAllReduce<br/>ncclAllGather<br/>ncclBroadcast"]
    end
    
    subgraph "Translation Layer"
        COMM["ncclComm Structure<br/>Wraps mscclpp::Communicator"]
        FALLBACK["Fallback Logic<br/>mscclppNcclInFallbackList"]
        SELECTOR["AlgorithmSelector<br/>GetAlgorithm()"]
    end
    
    subgraph "MSCCL++ Core"
        MSCCLPP_COMM["mscclpp::Communicator"]
        EXECUTOR["mscclpp::Executor"]
        ALGO_COLL["AlgorithmCollection"]
    end
    
    subgraph "External Fallback"
        EXT_NCCL["External NCCL Library<br/>mscclppNcclOps"]
    end
    
    API --> COMM
    API --> FALLBACK
    COMM --> SELECTOR
    COMM --> MSCCLPP_COMM
    COMM --> EXECUTOR
    
    SELECTOR --> ALGO_COLL
    FALLBACK -->|If available| EXT_NCCL
    
    EXECUTOR --> ALGO_COLL
```

Sources: [src/ext/nccl/nccl.cc:27-65](), [src/ext/nccl/nccl.cc:435-470](), [src/ext/nccl/nccl.cc:83-124]()

## Core Data Structures

### ncclComm Structure

The `ncclComm` structure (defined internally) serves as the central state container that wraps MSCCL++ components and manages communication resources. It holds the `mscclpp::Communicator` and `mscclpp::Executor` instances.

```mermaid
classDiagram
    class ncclComm_t {
        +shared_ptr~Communicator~ comm
        +shared_ptr~Executor~ executor
        +AlgorithmSelector selector
        +ncclComm_t externalComm
        +int rank
        +int nranks
    }
    ncclComm_t --> Communicator
    ncclComm_t --> Executor
    ncclComm_t --> AlgorithmSelector
```

Sources: [src/ext/nccl/nccl.cc:180-198]()

### Fallback Operation Management

The implementation uses a function pointer table `mscclppNcclOps_t` to store addresses of functions loaded from the external NCCL library.

| Field | Type | Description |
|-------|------|-------------|
| `CommInitRank` | Function Pointer | Initializes external NCCL communicator |
| `AllReduce` | Function Pointer | Standard NCCL AllReduce |
| `GroupStart/End` | Function Pointer | NCCL Group semantics |

Sources: [src/ext/nccl/nccl.cc:43-65]()

## API Function Implementation

### Communicator Initialization

The `ncclCommInitRank` function establishes the MSCCL++ context and optionally initializes an external NCCL communicator if fallback is required.

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant API as "ncclCommInitRank"
    participant BOOT as "mscclpp::TcpBootstrap"
    participant COMM as "mscclpp::Communicator"
    participant DL as "dlopen (External NCCL)"
    
    APP->>API: ncclCommInitRank(comm, nranks, commId, rank)
    API->>DL: mscclppNcclDlopenInit()
    Note over API: Load ncclSharedLibPath from Env
    API->>BOOT: TcpBootstrap(rank, nranks)
    API->>COMM: Communicator(bootstrap)
    API->>API: Initialize AlgorithmSelector
    opt Fallback Active
        API->>DL: mscclppNcclOps.CommInitRank(...)
    end
    API->>APP: ncclSuccess
```

Sources: [src/ext/nccl/nccl.cc:82-124](), [src/ext/nccl/nccl.cc:435-490]()

### Operation Execution Strategy

The API implements a multi-tier execution strategy. When a collective like `ncclAllReduce` is called, it first checks if the operation is in the fallback list defined by the environment variable `MSCCLPP_NCCL_FALLBACK_OPS`.

```mermaid
flowchart TD
    START["ncclAllReduce(...)"] --> FB_CHECK{"In Fallback List?"}
    FB_CHECK -- Yes --> EXT_CALL["mscclppNcclOps.AllReduce(...)"]
    FB_CHECK -- No --> ALGO_CHECK{"Algorithm Found?"}
    ALGO_CHECK -- Yes --> EXEC_CALL["executor->execute(...)"]
    ALGO_CHECK -- No --> EXT_CALL
    EXT_CALL --> END["Return ncclResult_t"]
    EXEC_CALL --> END
```

Sources: [src/ext/nccl/nccl.cc:133-149](), [src/ext/nccl/nccl.cc:538-578]()

## Collective Operations

### AllReduce Implementation

The `ncclAllReduce` implementation translates NCCL data types and reduction ops to MSCCL++ equivalents using `mscclppNcclToMscclppDataType` and `mscclppNcclToMscclppReduceOp`.

1. **Fallback Check**: Checks if "allreduce" or "all" is in the fallback string [src/ext/nccl/nccl.cc:539-541]().
2. **Algorithm Selection**: Uses `AlgorithmSelector::getAlgorithm` to find a matching plan or native algorithm [src/ext/nccl/nccl.cc:546-547]().
3. **Execution**: If an algorithm is found, it calls `executor->execute()` [src/ext/nccl/nccl.cc:551-553]().
4. **Fallback**: If no MSCCL++ algorithm matches, it transparently falls back to the loaded external NCCL `AllReduce` [src/ext/nccl/nccl.cc:575-577]().

Sources: [src/ext/nccl/nccl.cc:538-578](), [src/ext/nccl/datatype_conversion.hpp:11-53]()

### AllGather and Broadcast

Similar to AllReduce, `ncclAllGather` and `ncclBroadcast` attempt to use the MSCCL++ `Executor` before falling back.

* **AllGather**: Maps `sendcount` and `datatype` to calculate total `recvBuffSize` [src/ext/nccl/nccl.cc:592-595]().
* **Broadcast**: Identifies the root rank and selects an algorithm based on the broadcast collective name [src/ext/nccl/nccl.cc:631-634]().

Sources: [src/ext/nccl/nccl.cc:580-619](), [src/ext/nccl/nccl.cc:621-660]()

## Fallback Mechanism Details

### Dynamic Library Loading

The system uses `dlopen` to load the library specified in `MSCCLPP_NCCL_LIB_PATH` [src/ext/nccl/nccl.cc:83-94](). It uses `dlsym` to map standard NCCL symbols to the internal `mscclppNcclOps` structure [src/ext/nccl/nccl.cc:100-121]().

### Group Semantics

MSCCL++ supports NCCL group calls (`ncclGroupStart`/`ncclGroupEnd`). These are currently passed directly to the external NCCL library to ensure compatibility with applications using standard NCCL group synchronization [src/ext/nccl/nccl.cc:741-751]().

Sources: [src/ext/nccl/nccl.cc:741-751](), [src/ext/nccl/nccl.cc:79-124]()

---

# Page: Algorithm Selection and Fallback

# Algorithm Selection and Fallback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/mscclpp-torch-integration.md](docs/guide/mscclpp-torch-integration.md)
- [examples/customized-collective-algorithm/customized_allgather.cu](examples/customized-collective-algorithm/customized_allgather.cu)
- [examples/torch-integration/customized_comm_with_default_algo.py](examples/torch-integration/customized_comm_with_default_algo.py)
- [examples/torch-integration/customized_comm_with_tuning.py](examples/torch-integration/customized_comm_with_tuning.py)
- [include/mscclpp/algorithm.hpp](include/mscclpp/algorithm.hpp)
- [python/csrc/algorithm.cpp](python/csrc/algorithm.cpp)
- [python/csrc/ext/algorithm_collection_builder_py.cpp](python/csrc/ext/algorithm_collection_builder_py.cpp)
- [python/mscclpp/_core/algorithm.py](python/mscclpp/_core/algorithm.py)
- [python/mscclpp/ext/algorithm_collection_builder.py](python/mscclpp/ext/algorithm_collection_builder.py)
- [src/core/algorithm.cc](src/core/algorithm.cc)
- [src/core/env.cpp](src/core/env.cpp)
- [src/ext/collectives/algorithm_collection_builder.cc](src/ext/collectives/algorithm_collection_builder.cc)
- [src/ext/collectives/allreduce/allreduce_nvls_block_pipeline.cu](src/ext/collectives/allreduce/allreduce_nvls_block_pipeline.cu)
- [src/ext/collectives/allreduce/allreduce_nvls_packet.cu](src/ext/collectives/allreduce/allreduce_nvls_packet.cu)
- [src/ext/collectives/allreduce/allreduce_nvls_warp_pipeline.cu](src/ext/collectives/allreduce/allreduce_nvls_warp_pipeline.cu)
- [src/ext/collectives/allreduce/allreduce_nvls_zero_copy.cu](src/ext/collectives/allreduce/allreduce_nvls_zero_copy.cu)
- [src/ext/collectives/include/allreduce/allreduce_nvls_block_pipeline.hpp](src/ext/collectives/include/allreduce/allreduce_nvls_block_pipeline.hpp)
- [src/ext/collectives/include/allreduce/allreduce_nvls_packet.hpp](src/ext/collectives/include/allreduce/allreduce_nvls_packet.hpp)
- [src/ext/collectives/include/collective_utils.hpp](src/ext/collectives/include/collective_utils.hpp)
- [src/ext/nccl/algorithm_selector.cc](src/ext/nccl/algorithm_selector.cc)
- [test/nvls_test.cu](test/nvls_test.cu)
- [tools/lint.sh](tools/lint.sh)

</details>



This page explains the algorithm selection logic within MSCCL++, the integration with the NCCL compatibility layer, and the multi-tiered fallback system used when optimized execution plans are unavailable.

## Overview

MSCCL++ uses a structured approach to select the best communication algorithm for a given collective request. The selection process considers hardware capabilities (e.g., NVIDIA Blackwell, NVLS support), message size, data type, and memory configuration (e.g., symmetric memory).

```mermaid
graph TD
    subgraph "Request Handling"
        Req["CollectiveRequest"] --> Coll["AlgorithmCollection::selectAlgorithm"]
    end

    subgraph "Selection Logic"
        Coll --> Selector["algoSelector_ (Primary)"]
        Selector -- "No Match" --> Fallback["fallbackAlgoSelector_"]
        Fallback -- "No Match" --> NCCL["External NCCL Fallback"]
    end

    subgraph "Code Entities"
        Selector --> Native["NativeAlgorithm (C++/CUDA)"]
        Selector --> DSL["DslAlgorithm (Execution Plan)"]
    end
```
Sources: [src/core/algorithm.cc:90-102](), [src/ext/nccl/algorithm_selector.cc:44-56]()

## Algorithm Selection Logic

The `AlgorithmCollection` class manages a mapping of collective operations to their available implementations. Selection is performed by an `AlgoSelectFunc`, which evaluates a `CollectiveRequest`.

### Primary Selection Criteria
The selection logic in `src/ext/nccl/algorithm_selector.cc` uses the following parameters:
1.  **Hardware Generation**: Special logic for Blackwell (Compute Capability 10.x) vs. Hopper/Ampere.
2.  **Message Size**: Algorithms are tiered by size (e.g., `<16KB`, `<1MB`, `>32MB`).
3.  **Data Type**: Certain algorithms (like NVLS) do not support `UINT8` or have specific requirements for `FP8`.
4.  **Memory Type**: Check if `symmetricMemory` is enabled or if `cuMemMap` was used for allocation.

### Single-Node AllReduce Selection (NVIDIA)
The `selectSingleNodeAllreduce` function implements the decision tree for NVIDIA GPUs:

| Message Size | NVLS Supported? | Selected Algorithm |
| :--- | :--- | :--- |
| $\le$ 16 KB | Any | `default_allreduce_allpair_packet` |
| $\le$ 32 KB | Yes | `default_allreduce_nvls_packet` |
| $\le$ 1 MB | No | `default_allreduce_packet` |
| Large | Yes (Zero-Copy) | `default_allreduce_nvls_zero_copy` |
| Large | Yes (No Zero-Copy) | `default_allreduce_nvls_block_pipeline` |
| Large | No | `default_allreduce_fullmesh` |

Sources: [src/ext/nccl/algorithm_selector.cc:97-145](), [src/ext/nccl/algorithm_selector.cc:58-95]()

### Single-Node AllGather Selection
For AllGather, the selection is primarily driven by message size and platform:
- **Messages $\le$ 32 MB**: Uses `default_allgather_fullmesh2`.
- **AMD Platform**: Always defaults to `default_allgather_fullmesh2`.
- **NVIDIA Large Messages**: Uses `default_allgather_fullmesh` if no external NCCL fallback is available.

Sources: [src/ext/nccl/algorithm_selector.cc:147-167]()

## Hardware Capability Detection

MSCCL++ detects hardware features at runtime to gate algorithm availability. A key component is `isNvlsSupportedForDataType`, which checks both hardware support and data type compatibility.

```mermaid
flowchart TD
    Start["Check NVLS Support"] --> DType{"Data Type?"}
    DType -- "UINT8" --> Unsupported["Return False (No HW Byte Reduction)"]
    DType -- "FP8" --> ArchCheck{"Compute Cap >= 10?"}
    ArchCheck -- "No" --> Unsupported
    ArchCheck -- "Yes" --> Supported["Return True"]
    DType -- "Other" --> GlobalNVLS["Check config.nvlsSupported"]
```
Sources: [src/ext/nccl/algorithm_selector.cc:14-42]()

## External NCCL Fallback

When MSCCL++ cannot find a suitable internal algorithm (e.g., for multi-node collectives which are not yet fully implemented in the native selector), it falls back to the system's NCCL/RCCL library.

1.  **Dynamic Loading**: The library attempts to `dlopen` the NCCL shared library if `ncclDlopenSharedLib` is configured.
2.  **Multi-Node Handling**: Currently, `selectMultiNodeAlgorithm` returns `nullptr`, triggering a fallback to the external library.
3.  **Result**: If `algoSelector_` and `fallbackAlgoSelector_` both return `nullptr`, the compatibility layer invokes the original NCCL symbols.

Sources: [src/ext/nccl/algorithm_selector.cc:169-182](), [src/core/algorithm.cc:98-101]()

## Algorithm Collection Building

The `AlgorithmCollectionBuilder` is responsible for assembling the suite of available algorithms. It combines:
- **Native Algorithms**: C++ classes like `AllreduceNvlsPacket` or `AllreduceRsAg`.
- **DSL Algorithms**: Execution plans loaded from JSON files (e.g., `allreduce_2nodes_1K_64K.json`).

```mermaid
classDiagram
    class AlgorithmCollectionBuilder {
        +getInstance()
        +addAlgorithmBuilder(builder)
        +buildDefaultAlgorithms()
        -algoBuilders_ : vector~AlgorithmBuilder~
    }
    class AlgorithmCollection {
        +registerAlgorithm()
        +selectAlgorithm(request)
        -algoMapByCollective_ : map
    }
    AlgorithmCollectionBuilder ..> AlgorithmCollection : creates
```
Sources: [src/ext/collectives/algorithm_collection_builder.cc:25-50](), [src/ext/collectives/algorithm_collection_builder.cc:54-62]()

## Execution Context Caching

To minimize overhead during the hot path, `NativeAlgorithm` caches its execution context (`AlgorithmCtx`).

1.  **Key Generation**: A `AlgorithmCtxKey` is generated based on buffer pointers, sizes, and tags.
2.  **Context Initialization**: If a key is not found in the cache, `initFunc_` and `contextInitFunc_` are called to setup semaphores and channels.
3.  **Hot Path**: Subsequent calls with the same buffer configuration reuse the cached context and proceed directly to `kernelLaunchFunc_`.

Sources: [include/mscclpp/algorithm.hpp:135-146](), [src/core/algorithm.cc:41-57]()

## Limitations

1.  **Multi-node**: Native MSCCL++ multi-node selection is currently a placeholder; it defaults to NCCL/RCCL fallback.
2.  **Symmetric Memory**: Some high-performance zero-copy algorithms (like `default_allreduce_nvls_zero_copy`) strictly require `cuMemMap` allocated symmetric memory.
3.  **DSL vs Native**: `setMessageSizeRange` is only supported for native algorithms; DSL algorithms have their ranges fixed within the execution plan JSON.

Sources: [src/ext/nccl/algorithm_selector.cc:179-181](), [src/core/algorithm.cc:151-153]()

---

# Page: Collective Communication Operations

# Collective Communication Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/executor.hpp](include/mscclpp/executor.hpp)
- [src/core/include/reduce_kernel.hpp](src/core/include/reduce_kernel.hpp)
- [src/ext/collectives/allreduce/allreduce_rsag.cu](src/ext/collectives/allreduce/allreduce_rsag.cu)
- [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu](src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu)
- [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu](src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu)
- [src/ext/collectives/include/allreduce/allreduce_rsag.hpp](src/ext/collectives/include/allreduce/allreduce_rsag.hpp)
- [src/ext/collectives/include/allreduce/allreduce_rsag_pipeline.hpp](src/ext/collectives/include/allreduce/allreduce_rsag_pipeline.hpp)
- [src/ext/collectives/include/allreduce/allreduce_rsag_zero_copy.hpp](src/ext/collectives/include/allreduce/allreduce_rsag_zero_copy.hpp)

</details>



This page provides an overview of the collective communication operations implemented in MSCCL++, including AllGather, AllReduce, AllToAll, and Send/Recv primitives. These operations form the core building blocks for distributed GPU communication patterns.

For detailed implementation specifics of individual operations, see [AllReduce Operation](#7.1) and [AllGather and Other Collectives](#7.2). For the underlying communication infrastructure that enables these operations, see [Core Communication Infrastructure](#2).

## Overview of Collective Operations

MSCCL++ implements several collective communication primitives, each with multiple algorithm variants optimized for different scenarios. The operations are designed to leverage both intra-node (NVLink/CUDA IPC/NVLS) and inter-node (InfiniBand/Ethernet) communication paths efficiently.

### Supported Collective Operations

| Operation | Purpose | Key Implementations |
|-----------|---------|-------------------|
| **AllGather** | Gather data from all ranks to all ranks | 8 kernel variants (0-7) |
| **AllReduce** | Reduction across all ranks, result on all ranks | RSAG, RSAG Zero-Copy, Pipelined, NVLS, Packet-based |
| **AllToAll** | Each rank sends different data to every other rank | 2 kernel variants (0-1) |
| **SendRecv** | Point-to-point communication primitive | 1 kernel variant |

Sources: [include/mscclpp/executor.hpp:38-39](), [src/ext/collectives/allreduce/allreduce_rsag.cu:12-27](), [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu:14-37](), [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu:57-83]()

## Collective Operations Architecture

The following diagram bridges the high-level collective request to the specific code entities responsible for execution.

```mermaid
graph TB
    subgraph "Execution Layer"
        EXEC["Executor"]
        PLAN["ExecutionPlan"]
    end
    
    subgraph "Algorithm Abstraction"
        ALGO_BASE["Algorithm (Base Class)"]
        BUILDER["AlgorithmBuilder"]
        RSAG["AllreduceRsAg"]
        RSAG_ZC["AllreduceRsAgZeroCopy"]
        RSAG_PIPE["AllreduceRsAgPipeline"]
    end
    
    subgraph "GPU Kernels & Logic"
        REDUCE_KERN["reduce_kernel.hpp"]
        RSAG_KERN["allreduceRsAg kernel"]
        ZC_KERN["allreduceRsAgZeroCopy kernel"]
        PIPE_KERN["allreduceRsAgPipeline kernel"]
    end
    
    subgraph "Device Primitives"
        MEM_CHAN["BaseMemoryChannel"]
        SW_CHAN["SwitchChannel (NVLS)"]
        SEM["DeviceSemaphore"]
        SYNCER["DeviceSyncer"]
    end
    
    EXEC --> PLAN
    PLAN --> ALGO_BASE
    BUILDER --> RSAG
    BUILDER --> RSAG_ZC
    BUILDER --> RSAG_PIPE
    
    RSAG --> RSAG_KERN
    RSAG_ZC --> ZC_KERN
    RSAG_PIPE --> PIPE_KERN
    
    RSAG_KERN --> REDUCE_KERN
    ZC_KERN --> REDUCE_KERN
    PIPE_KERN --> REDUCE_KERN
    
    RSAG_KERN --> MEM_CHAN
    ZC_KERN --> MEM_CHAN
    PIPE_KERN --> SEM
```

Sources: [include/mscclpp/executor.hpp:25-58](), [src/ext/collectives/include/allreduce/allreduce_rsag.hpp:12-16](), [src/ext/collectives/include/allreduce/allreduce_rsag_zero_copy.hpp:12-15](), [src/ext/collectives/include/allreduce/allreduce_rsag_pipeline.hpp:12-16](), [src/core/include/reduce_kernel.hpp:11-24]()

## Communication Mechanisms

### MemoryChannel-based Operations

MemoryChannel operations provide direct GPU-to-GPU memory access, primarily for intra-node communication via CUDA IPC. In AllReduce variants like `AllreduceRsAg`, these channels are used to synchronize peers and read/write data directly to remote scratch or result buffers.

**Key Operations:**
- `mscclpp::read<T>()` - Read data from remote memory handles [src/ext/collectives/allreduce/allreduce_rsag.cu:89]().
- `mscclpp::write<T>()` - Write data to remote memory handles [src/ext/collectives/allreduce/allreduce_rsag.cu:95]().
- `signal()` / `wait()` - Synchronize with remote peers via semaphores [src/ext/collectives/allreduce/allreduce_rsag.cu:78-79]().

Sources: [src/ext/collectives/allreduce/allreduce_rsag.cu:82-104](), [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu:84-96]()

### NVLS and SwitchChannel Operations

For hardware supporting NVIDIA NVLink Switch (NVLS), MSCCL++ utilizes `SwitchChannel` to perform multicast writes and hardware-accelerated reductions. This significantly reduces the number of messages required for operations like AllReduce.

For details, see [NVLS (NVLink Switch) Transport](#3.3).

## Algorithm Strategies

### Reduce-Scatter + All-Gather (RSAG)

Most intra-node AllReduce implementations in MSCCL++ follow the RSAG pattern. This pattern divides the data into chunks, reduces them across ranks (Reduce-Scatter), and then shares the reduced chunks with all ranks (All-Gather).

1.  **Standard RSAG**: Uses a scratch buffer to stage data before reduction [src/ext/collectives/allreduce/allreduce_rsag.cu:14-27]().
2.  **Zero-Copy RSAG**: Eliminates the scratch buffer by reading directly from peers' input buffers and writing to their output buffers [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu:14-37]().
3.  **Pipelined RSAG**: Overlaps communication and computation by splitting data into smaller pipeline stages, using circular scratch buffers [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu:57-83]().

### Pipelined Communication and Synchronization

Advanced kernels use `DeviceSemaphore` and `DeviceSyncer` to coordinate complex pipelined stages directly from the GPU.

```mermaid
graph LR
    subgraph "Pipeline Roles (allreduce_rsag_pipeline.cu)"
        PUT["PUT blocks"]
        RED["REDUCE blocks"]
        REC["RECV blocks"]
    end
    
    subgraph "Synchronization Entities"
        SEM_SEND["semaphoreForSend"]
        SEM_RED["semaphoreForReduce"]
        SEM_REC["semaphoreForRecv"]
    end
    
    PUT -- "release" --> SEM_RED
    RED -- "acquire" --> SEM_RED
    RED -- "release" --> SEM_REC
    REC -- "acquire" --> SEM_REC
    REC -- "release" --> SEM_SEND
    PUT -- "acquire" --> SEM_SEND
```

Sources: [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu:11-17](), [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu:103-136]()

## Kernel Implementation Patterns

### Reduction Infrastructure

Collective operations that involve computation (like AllReduce) rely on a centralized reduction header that provides vectorized math operations for various data types (`__half`, `__bfloat16`, `fp8`, etc.).

- **`cal_elements`**: Performs scalar reduction (SUM, MIN) [src/core/include/reduce_kernel.hpp:16-24]().
- **`cal_vector`**: A wrapper that converts scalar types to vectorized types (e.g., `f16x2`, `u8x4`) to utilize high-bandwidth memory instructions [src/core/include/reduce_kernel.hpp:56-77]().

### Execution System

The `Executor` class is the primary interface for running these operations. It takes an `ExecutionPlan` (which contains the compiled algorithm logic) and dispatches it to a CUDA stream.

- **`Executor::execute()`**: Dispatches the plan, handling buffer pointers, data types, and packet formats [include/mscclpp/executor.hpp:87-88]().
- **`ExecutionPlan`**: Encapsulates metadata like collective type and message size constraints [include/mscclpp/executor.hpp:25-49]().

Sources: [include/mscclpp/executor.hpp:58-93](), [src/core/include/reduce_kernel.hpp:1-84]()

## Performance Optimization Techniques

### Vectorized Memory Access
Kernels use `int4` (16-byte) loads and stores to maximize memory throughput. The `loadVec` and `storeVec` helpers handle alignment and tail elements [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu:20-55]().

### Device-Side Coordination
To minimize host-to-device latency, MSCCL++ uses `globalSyncer` (a `DeviceSyncer`) to perform barriers across all thread blocks within a single kernel launch [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu:12](), [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu:98]().

For more details on specific operations:
- [AllReduce Operation](#7.1)
- [AllGather and Other Collectives](#7.2)

---

# Page: AllReduce Operation

# AllReduce Operation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/executor.hpp](include/mscclpp/executor.hpp)
- [include/mscclpp/switch_channel_device.hpp](include/mscclpp/switch_channel_device.hpp)
- [src/core/include/reduce_kernel.hpp](src/core/include/reduce_kernel.hpp)
- [src/ext/collectives/allreduce/allreduce_allpair_packet.cu](src/ext/collectives/allreduce/allreduce_allpair_packet.cu)
- [src/ext/collectives/allreduce/allreduce_fullmesh.cu](src/ext/collectives/allreduce/allreduce_fullmesh.cu)
- [src/ext/collectives/allreduce/allreduce_rsag.cu](src/ext/collectives/allreduce/allreduce_rsag.cu)
- [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu](src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu)
- [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu](src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu)
- [src/ext/collectives/include/allreduce/allreduce_rsag.hpp](src/ext/collectives/include/allreduce/allreduce_rsag.hpp)
- [src/ext/collectives/include/allreduce/allreduce_rsag_pipeline.hpp](src/ext/collectives/include/allreduce/allreduce_rsag_pipeline.hpp)
- [src/ext/collectives/include/allreduce/allreduce_rsag_zero_copy.hpp](src/ext/collectives/include/allreduce/allreduce_rsag_zero_copy.hpp)

</details>



AllReduce is a fundamental collective communication operation that performs element-wise reduction across all ranks and distributes the result to all participants. In MSCCL++, AllReduce is implemented through multiple GPU kernels optimized for different scenarios, data sizes, and network topologies, including specialized support for NVLink Switch (NVLS) and various Reduce-Scatter + All-Gather (RSAG) patterns.

## Overview

AllReduce combines data from all processes using a reduction operation (typically summation) and distributes the result back to all processes. Each process contributes input data and receives the combined result.

**AllReduce Operation Flow**
```mermaid
graph TD
    Input0["rank0: [1,2,3,4]"] --> Combine["Reduction Operation<br/>(cal_vector)"]
    Input1["rank1: [5,6,7,8]"] --> Combine
    Input2["rank2: [9,10,11,12]"] --> Combine
    Input3["rank3: [13,14,15,16]"] --> Combine
    
    Combine --> Output0["rank0: [28,32,36,40]"]
    Combine --> Output1["rank1: [28,32,36,40]"]
    Combine --> Output2["rank2: [28,32,36,40]"]
    Combine --> Output3["rank3: [28,32,36,40]"]
```

Sources: [src/core/include/reduce_kernel.hpp:16-24](), [src/ext/collectives/allreduce/allreduce_allpair_packet.cu:44-53]()

## AllReduce Kernel Implementations

MSCCL++ provides multiple CUDA kernel implementations, each optimized for specific scenarios:

### Kernel Variants and Use Cases

| Kernel / Class | Implementation | Optimization Target | Key Features |
|--------|----------------|-------------------|--------------|
| `AllreduceAllpairPacket` | Packet-based | Single-node, low latency | Uses `LL8Packet` for reduced overhead and synchronization via flags. [src/ext/collectives/allreduce/allreduce_allpair_packet.cu:15-61]() |
| `AllreduceFullmesh` | Full-mesh ring | Single-node, bandwidth | Uses `MemoryChannel` for direct writes to peer scratch buffers. [src/ext/collectives/allreduce/allreduce_fullmesh.cu:14-145]() |
| `AllreduceRsAg` | Standard RSAG | Intra-node | Three phases: Scatter to scratch, Reduce-Scatter, and All-Gather. [src/ext/collectives/allreduce/allreduce_rsag.cu:32-124]() |
| `AllreduceRsAgZeroCopy` | Zero-copy RSAG | Intra-node, memory traffic | Reads directly from peer input and writes to peer output buffers. [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu:40-103]() |
| `AllreduceRsAgPipeline` | Pipelined RSAG | Overlapping compute/comm | Uses circular scratch buffers and `DeviceSemaphore` for 3-stage pipelining. [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu:86-160]() |
| `SwitchChannel` (NVLS) | Hardware Multicast | NVLink Switch | Uses `multimem.ld_reduce` and `multimem.st` PTX instructions. [include/mscclpp/switch_channel_device.hpp:31-111]() |

Sources: [src/ext/collectives/allreduce/allreduce_allpair_packet.cu:15-61](), [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu:40-103](), [include/mscclpp/switch_channel_device.hpp:24-111]()

### Core Algorithm Pattern: Reduce-Scatter + All-Gather

Many MSCCL++ AllReduce implementations follow a multi-phase pattern to maximize throughput.

**RSAG Pipeline Architecture**
```mermaid
graph TB
    subgraph "Phase 1: PUT (Reduce-Scatter Start)"
        P_Input["Local Input Buffer"] --> P_Write["write&lt;int4&gt; to Peer Scratch"]
        P_Write --> P_Signal["Signal REDUCE blocks"]
    end
    
    subgraph "Phase 2: REDUCE (Reduce-Scatter End)"
        R_Wait["Wait for PUT Signal"] --> R_Read["read&lt;int4&gt; from Peer Scratch"]
        R_Read --> R_Op["cal_vector&lt;T, OpType&gt;"]
        R_Op --> R_Write["Write Reduced to Local Result & Peer Scratch"]
    end
    
    subgraph "Phase 3: RECV (All-Gather)"
        AG_Wait["Wait for REDUCE Signal"] --> AG_Copy["Copy Peer Reduced Chunks from Scratch"]
        AG_Copy --> AG_Final["Complete Result Buffer"]
    end
    
    P_Signal -.-> R_Wait
    R_Write -.-> AG_Wait
```

Sources: [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu:57-84](), [src/ext/collectives/allreduce/allreduce_rsag.cu:12-30]()

## Channel Types and Transport Mechanisms

AllReduce implementations use different channel types based on the communication requirements:

### Channel Architecture

**Channel Entity Mapping**
```mermaid
flowchart TD
    Start["AllReduce Execution"] --> Selector{"Algorithm Selection"}
    
    Selector -- "NVLS Transport" --> SwitchChan["SwitchChannelDeviceHandle"]
    Selector -- "CudaIpc / Same Node" --> MemChan["MemoryChannel / BaseMemoryChannel"]
    
    SwitchChan --> Multimem["multimemLoadReduce() / multimemStore()"]
    MemChan --> DirectOps["write&lt;int4&gt; / read&lt;int4&gt; / putPackets&lt;LL8Packet&gt;"]
    
    Multimem --> NVLink["NVLink Switch Hardware"]
    DirectOps --> SharedMem["Peer GPU Memory (CudaIpc)"]
```

Sources: [include/mscclpp/switch_channel_device.hpp:24-41](), [src/ext/collectives/allreduce/allreduce_allpair_packet.cu:40-41](), [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu:84-93]()

### Device-Side Channel Operations

**Memory and Switch Channel Primitives**
```mermaid
graph TB
    subgraph "SwitchChannelDeviceHandle (NVLS)"
        S_Reduce["reduce(index)"] --> S_LD["multimem.ld_reduce.add"]
        S_Bcast["broadcast(index, val)"] --> S_ST["multimem.st"]
    end
    
    subgraph "MemoryChannelDeviceHandle"
        M_Put["putPackets&lt;PacketType&gt;"]
        M_Signal["signal()"]
        M_Wait["wait()"]
    end
    
    subgraph "Global Synchronization"
        G_Sync["DeviceSyncer::sync()"]
        G_Sem["DeviceSemaphore::acquire() / release()"]
    end
```

Sources: [include/mscclpp/switch_channel_device.hpp:30-38](), [src/ext/collectives/allreduce/allreduce_allpair_packet.cu:40-41](), [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu:15-17]()

## Key Implementation Functions

### Core Reduction Functions

The `cal_vector` helper in `reduce_kernel.hpp` performs vectorized reduction operations across different data types (float16, bfloat16, float32, etc.):

**Vectorized Reduction Logic**
```mermaid
graph LR
    Input["DataType a, DataType b"] --> CalVec["cal_vector&lt;T, OpType&gt;"]
    CalVec --> Dispatch["Type Dispatch"]
    Dispatch --> F16["f16x2 / f16x8"]
    Dispatch --> BF16["bf16x2 / bf16x8"]
    Dispatch --> F32["f32x1 / f32x4"]
    
    F16 --> Op["Intrinsic / ASM Add"]
    BF16 --> Op
    F32 --> Op
```

Sources: [src/core/include/reduce_kernel.hpp:56-77](), [src/core/include/reduce_kernel.hpp:16-24]()

### Executor and Plan Dispatch

The `Executor` class is responsible for dispatching an `ExecutionPlan` to the GPU.

| Function | Role |
|----------|------|
| `Executor::execute` | Dispatches the collective kernel on a CUDA stream. [include/mscclpp/executor.hpp:87-88]() |
| `allreduceKernelFunc` | Entry point for collective implementations to launch kernels. [src/ext/collectives/allreduce/allreduce_allpair_packet.cu:94-123]() |
| `dispatch<Adapter>` | Selects the correct template instantiation based on `DataType` and `ReduceOp`. [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu:150]() |

Sources: [include/mscclpp/executor.hpp:58-93](), [src/ext/collectives/allreduce/allreduce_allpair_packet.cu:94-123]()

## Performance Optimizations

### Pipelining and Overlap

The `AllreduceRsAgPipeline` uses a circular scratch buffer to overlap iterations.

**Pipelined Iterations**
- **PUT Blocks**: Write chunk $i+1$ to peer scratch while REDUCE is processing chunk $i$. [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu:103-135]()
- **REDUCE Blocks**: Perform reduction on chunk $i$ and signal RECV. [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu:136-160]()
- **RECV Blocks**: Finalize All-Gather for chunk $i$.

### Memory Access Patterns

**Vectorized Memory Operations**
MSCCL++ heavily utilizes `int4` (16-byte) loads and stores to maximize memory throughput.
- **Alignment**: Buffers are checked for `sizeof(int4)` alignment. [src/ext/collectives/allreduce/allreduce_rsag_zero_copy.cu:46-47]()
- **Tail Handling**: `loadVec` and `storeVec` helpers handle non-multiple-of-16-byte remainders. [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu:20-55]()

### NVLS (NVLink Switch) Optimization
The `SwitchChannelDeviceHandle` uses specialized PTX instructions for hardware-accelerated reduction:
- `multimem.ld_reduce.relaxed.sys.global.add.f32`: Performs reduction at the switch level during the load. [include/mscclpp/switch_channel_device.hpp:48]()
- `multimem.st.relaxed.sys.global.v4.f32`: Performs multicast stores across the switch. [include/mscclpp/switch_channel_device.hpp:127]()

Sources: [include/mscclpp/switch_channel_device.hpp:41-111](), [src/ext/collectives/allreduce/allreduce_rsag_pipeline.cu:20-55]()

---

# Page: AllGather and Other Collectives

# AllGather and Other Collectives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/executor.hpp](include/mscclpp/executor.hpp)
- [test/allgather_test_cpp.cu](test/allgather_test_cpp.cu)
- [test/allgather_test_host_offloading.cu](test/allgather_test_host_offloading.cu)
- [test/mscclpp-test/CMakeLists.txt](test/mscclpp-test/CMakeLists.txt)
- [test/mscclpp-test/allgather_test.cu](test/mscclpp-test/allgather_test.cu)
- [test/mscclpp-test/allreduce_test.cu](test/mscclpp-test/allreduce_test.cu)
- [test/mscclpp-test/alltoall_test.cu](test/mscclpp-test/alltoall_test.cu)
- [test/mscclpp-test/common.cc](test/mscclpp-test/common.cc)
- [test/mscclpp-test/common.hpp](test/mscclpp-test/common.hpp)
- [test/mscclpp-test/sendrecv_test.cu](test/mscclpp-test/sendrecv_test.cu)

</details>



This document covers the AllGather collective communication operation implementation in MSCCL++, including its various kernel algorithms, host offloading strategies, performance optimizations, and other supported collectives like AllToAll and SendRecv.

## Operation Overview

The AllGather operation collects data from all participating processes and distributes the complete dataset to every process. Each process contributes a chunk of data and receives all chunks from all processes, resulting in every process having identical copies of the combined data.

```mermaid
graph TB
    subgraph "AllGather Operation Flow"
        Input["Each Process Input Data"] --> Gather["Gather All Data"]
        Gather --> Distribute["Distribute Complete Dataset"]
        Distribute --> Output["Each Process Has All Data"]
    end
    
    subgraph "Implementation Layers"
        TestEngine["AllGatherTestEngine"] --> TestColl["AllGatherTestColl"]
        TestColl --> Kernels["GPU Kernels (0-7)"]
        TestColl --> ProxyService["AllGatherProxyService"]
        
        Kernels --> PortChannels["PortChannels"]
        Kernels --> MemoryChannels["MemoryChannels"]
        ProxyService --> HostOffload["Host CPU Offloading"]
    end
```

Sources: [test/mscclpp-test/allgather_test.cu:31-164](), [test/allgather_test_host_offloading.cu:81-166]()

## Kernel Algorithm Implementations

MSCCL++ provides eight different AllGather kernel implementations, each optimized for different scenarios and data sizes.

### Basic Algorithms (Kernels 0-2)

```mermaid
graph TD
    subgraph "Kernel Implementations"
        K0["allgather0<br/>Simple All-to-All"] --> Simple["Direct peer exchange<br/>putWithSignal + wait"]
        K1["allgather1<br/>Local Ring AllGather"] --> Ring["Ring algorithm within node<br/>localAllGather function"]
        K2["allgather2<br/>Pipelined Hierarchical"] --> Pipeline["3-stage pipeline<br/>Cross-node + Local phases"]
    end
    
    subgraph "Advanced Memory Optimizations"
        K4["allgather4<br/>Memory Channel Pipeline"] --> MemPipe["localAllGatherMem<br/>Block-level parallelism"]
        K5["allgather5<br/>Memory Get Operations"] --> MemGet["Optimized memory.get<br/>Warp-level transfers"]
        K6["allgather6<br/>Memory Put Operations"] --> MemPut["Optimized memory.put<br/>Symmetric to get"]
        K7["allgather7<br/>Packet-based Transfer"] --> Packets["putPackets/unpackPackets<br/>Double buffering"]
    end
```

**Kernel 0** (`allgather0`) implements the simplest approach as a direct all-to-all exchange:
- Each warp handles communication with one remote rank [test/mscclpp-test/allgather_test.cu:32-35]().
- Uses `putWithSignal` for asynchronous data transfer [test/mscclpp-test/allgather_test.cu:42]().
- Synchronizes with `flush` and `wait` operations [test/mscclpp-test/allgather_test.cu:47-50]().

**Kernel 1** (`allgather1`) uses a local ring algorithm optimized for NVLink:
- Implements `localAllGather` with stepped data exchange [test/mscclpp-test/allgather_test.cu:53-78]().
- GPU rank i sends to (i+1) % nRanksPerNode and receives from (i-1) % nRanksPerNode [test/mscclpp-test/allgather_test.cu:61-70]().
- Uses assembly barriers (`bar.sync`) for fine-grained synchronization on NVIDIA hardware [test/mscclpp-test/allgather_test.cu:75]().

**Kernel 2** (`allgather2`) implements a 3-stage pipelined hierarchical algorithm for multi-node scenarios:
- Stage 1: Local AllGather + cross-node exchange via IB [test/mscclpp-test/allgather_test.cu:148-151]().
- Stage 2: Local AllGather on received data + exchange remaining portion [test/mscclpp-test/allgather_test.cu:152-154]().
- Stage 3: Final local AllGather on remaining data [test/mscclpp-test/allgather_test.cu:155]().

Sources: [test/mscclpp-test/allgather_test.cu:31-164]()

### Memory Channel Optimizations (Kernels 4-7)

The advanced kernels leverage `MemoryChannel` for direct memory access and block-level parallelism:

```mermaid
graph LR
    subgraph "Memory Channel Pipeline (Kernel 4)"
        Blocks["Multiple Thread Blocks"] --> MemChans["constMemChans[peerIdx]"]
        MemChans --> DirectMem["Direct Memory Access"]
        DirectMem --> Chunks["128-byte Aligned Chunks"]
    end
    
    subgraph "Packet-based Transfer (Kernel 7)"
        GlobalFlag["globalFlag"] --> DoubleBuffer["Double Buffering Logic"]
        DoubleBuffer --> PacketOps["putPackets/unpackPackets"]
        PacketOps --> ScratchMem["scratchPacketBuff"]
    end
```

**Kernel 4** (`allgather4`) uses memory channels with block-level work distribution and implements the same 3-stage pipeline as Kernel 2 but with `localAllGatherMem` for better memory bandwidth utilization [test/mscclpp-test/allgather_test.cu:83-126]().

**Kernels 5-6** (`allgather5`, `allgather6`) optimize for pure memory operations:
- Kernel 5: Optimized for memory `get` operations using `constMemOutOfPlaceChans` [test/mscclpp-test/allgather_test.cu:401-443]().
- Kernel 6: Symmetric implementation using memory `put` operations [test/mscclpp-test/allgather_test.cu:445-484]().

**Kernel 7** (`allgather7`) implements packet-based transfers with double buffering:
- Uses `putPackets` and `unpackPackets` for data movement [test/mscclpp-test/allgather_test.cu:496-499]().
- Implements double buffering controlled by `globalFlag` [test/mscclpp-test/allgather_test.cu:29]().

Sources: [test/mscclpp-test/allgather_test.cu:83-126, 401-501]()

## Host Offloading Strategy

For latency-sensitive scenarios, MSCCL++ provides a host offloading mechanism where the CPU proxy handles the communication asynchronously.

```mermaid
graph TB
    subgraph "Host Offloading Architecture"
        GPU["GPU Kernel"] --> Trigger["ProxyTrigger"]
        Trigger --> FIFO["FifoDeviceHandle"]
        FIFO --> ProxyService["MyProxyService"]
        
        ProxyService --> CPUWork["CPU handleTrigger"]
        CPUWork --> Connections["Connection.write()"]
        Connections --> Semaphores["Signal Completion"]
        
        GPU --> Wait["handles[tid].wait()"]
        Semaphores --> Wait
    end
```

The host offloading implementation works as follows:
1. **GPU Trigger**: The GPU kernel pushes a `ProxyTrigger` to the `mscclpp::FifoDeviceHandle` [test/allgather_test_host_offloading.cu:42-44]().
2. **CPU Processing**: The `handleTrigger` callback in `MyProxyService` executes the data transfer logic [test/allgather_test_host_offloading.cu:135-155]().
3. **Data Movement**: The proxy calls `connections_[nghr].write()` to move data via IB or CudaIpc [test/allgather_test_host_offloading.cu:141-142]().
4. **GPU Synchronization**: The proxy signals completion via `deviceSemaphores1_[nghr]->signal()`, and the GPU kernel waits [test/allgather_test_host_offloading.cu:144, 47]().

Sources: [test/allgather_test_host_offloading.cu:36-50, 81-166]()

## Other Collective Operations

### AllToAll
The AllToAll implementation (`alltoall_test.cu`) supports multiple strategies:
- **Kernel 0**: Direct `putWithSignal` to all peers [test/mscclpp-test/alltoall_test.cu:42-55]().
- **Kernel 1**: Local AllToAll ring [test/mscclpp-test/alltoall_test.cu:57-59]().
- **Kernel 2/3**: Optimized `MemoryChannel` versions using `put` and `get` semantics with chunked iterations to maximize bandwidth [test/mscclpp-test/alltoall_test.cu:61-132, 134-203]().

### SendRecv
A point-to-point collective implementation used for testing and simple exchanges:
- Uses `MemoryChannel.put()` for data movement [test/mscclpp-test/sendrecv_test.cu:47]().
- Synchronizes using `signal()` and `wait()` on `MemoryChannel` handles [test/mscclpp-test/sendrecv_test.cu:50-51]().
- Employs `mscclpp::DeviceSyncer` to coordinate blocks across the grid [test/mscclpp-test/sendrecv_test.cu:48]().

Sources: [test/mscclpp-test/alltoall_test.cu:42-203](), [test/mscclpp-test/sendrecv_test.cu:39-53]()

## Communication Channel Integration

| Kernel Type | Primary Channel Entity | Data Flow Mechanism |
| :--- | :--- | :--- |
| **Proxy-Based** | `mscclpp::PortChannel` | `putWithSignal()` / `wait()` |
| **Direct-Memory** | `mscclpp::MemoryChannel` | `put()` / `get()` / `signal()` |
| **Packet-Based** | `mscclpp::MemoryChannel` | `putPackets()` / `unpackPackets()` |

```mermaid
classDiagram
    class DeviceHandle {
        <<template>>
    }
    class PortChannel {
        +putWithSignal()
        +wait()
        +flush()
    }
    class MemoryChannel {
        +put()
        +get()
        +signal()
        +wait()
    }
    DeviceHandle ..> PortChannel : wraps
    DeviceHandle ..> MemoryChannel : wraps
```

Sources: [test/mscclpp-test/allgather_test.cu:24-28](), [test/mscclpp-test/alltoall_test.cu:18-19](), [test/mscclpp-test/sendrecv_test.cu:27]()

## Performance Characteristics and Restrictions

Collective algorithms in MSCCL++ define restrictions to ensure correctness based on hardware topology and data alignment:

| Collective | Kernel | Multi-Node | Alignment | Source |
| :--- | :--- | :--- | :--- | :--- |
| **AllGather** | 0 | Yes | 4 * worldSize | [test/mscclpp-test/allgather_test.cu:673]() |
| **AllGather** | 1 | No | 4 * worldSize | [test/mscclpp-test/allgather_test.cu:674]() |
| **AllGather** | 4 | Yes | 16 * worldSize | [test/mscclpp-test/allgather_test.cu:677]() |
| **AllToAll** | 0 | Yes | 4 * worldSize | [test/mscclpp-test/alltoall_test.cu:311]() |
| **SendRecv** | 0 | No | 16 bytes | [test/mscclpp-test/sendrecv_test.cu:85]() |

Sources: [test/mscclpp-test/allgather_test.cu:672-682](), [test/mscclpp-test/alltoall_test.cu:310-315](), [test/mscclpp-test/sendrecv_test.cu:83-86]()

---

# Page: Python Interface

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [VERSION](VERSION)
- [docs/quickstart.md](docs/quickstart.md)
- [pyproject.toml](pyproject.toml)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/mscclpp/__init__.py](python/mscclpp/__init__.py)
- [python/test/CMakeLists.txt](python/test/CMakeLists.txt)

</details>



This document covers the Python bindings for MSCCL++, providing a high-level Python API for GPU-driven collective communications. The Python interface exposes core MSCCL++ functionality through `nanobind`-generated bindings, enabling seamless integration with Python-based machine learning frameworks and applications.

The Python interface is organized into several modules that handle communication primitives, GPU resource management, and high-level collective definitions. For detailed information on specific subsystems, refer to the child pages linked below.

## Python API Structure

The MSCCL++ Python package is structured to provide both low-level bindings to C++ entities and high-level Pythonic abstractions.

```mermaid
graph TD
    subgraph "Python Package (mscclpp)"
        init["__init__.py"]
        core["_core module"]
        mscclpp_bin["_mscclpp (Native Bindings)"]
    end

    subgraph "High-Level API"
        CommGroup["CommGroup"]
        GpuBuffer["GpuBuffer"]
        Algorithm["Algorithm"]
    end

    subgraph "Native Entities (C++)"
        CppComm["CppCommunicator"]
        CppConn["CppConnection"]
        CppRegMem["CppRegisteredMemory"]
        CppBootstrap["CppTcpBootstrap"]
    end

    init --> core
    init --> mscclpp_bin
    core --> Algorithm
    core --> CommGroup
    mscclpp_bin --> CppComm
    mscclpp_bin --> CppConn
    mscclpp_bin --> CppRegMem
    mscclpp_bin --> CppBootstrap
```

The `mscclpp` package exports key classes like `Communicator`, `Connection`, and `TcpBootstrap` which are aliased from their native C++ counterparts prefix with `Cpp`.

**Sources:** [python/mscclpp/__init__.py:23-57](), [python/mscclpp/__init__.py:59-103]()

---

## Child Pages

### [Core Python API](#8.1)
Details the Python bindings for fundamental MSCCL++ components. This includes:
* **Bootstrap & Coordination**: Using `TcpBootstrap` for rank discovery and initial synchronization.
* **Communication Entities**: `Communicator`, `Context`, and `Connection` management.
* **Memory Management**: `RegisteredMemory` for RDMA and IPC-ready buffers.
* **Synchronization**: `Fifo` and `Semaphore` (Host-to-Device, Host-to-Host, and Device-to-Device) bindings.

### [MSCCL++ DSL (Domain-Specific Language)](#8.2)
Covers the Python-based DSL used to author custom collective algorithms.
* **Algorithm Definition**: Using `CollectiveProgram`, `Rank`, and `Channel` to define data movement.
* **Compilation**: The `DslCompiler` (aliased as `mscclpp.compile`) which transforms DSL code into MSCCL++ IR/DAGs.
* **Native Compilation**: `NativeCodeCompiler` for generating optimized CUDA/HIP kernels from algorithm definitions.

### [GPU Utilities and NVLS Python Bindings](#8.3)
Explains the utility layer for GPU resource management and specialized hardware support.
* **Memory Utilities**: `RawGpuBuffer` and `GpuBuffer` for allocation and DLPack-based tensor interoperability.
* **NVLS Integration**: Detection via `is_nvls_supported` and specialized connection methods like `connect_nvls_collective`.
* **System Discovery**: NUMA-aware allocation and topology utilities.

### [PyTorch Integration](#8.4)
Focuses on how MSCCL++ integrates with the PyTorch ecosystem.
* **Tensor Interop**: Zero-copy data sharing between `torch.Tensor` and MSCCL++ buffers.
* **Integration Patterns**: Using default algorithms, DSL-defined custom collectives, or native C++/CUDA extensions within PyTorch workflows.
* **Algorithm Selection**: Using `AlgorithmCollectionBuilder` to manage sets of optimized collectives.

---

## Installation and Setup

MSCCL++ can be installed from source using `pip`, which triggers a `cmake` build via `scikit-build-core`.

| Requirement | Details |
| :--- | :--- |
| **Python Version** | >= 3.8 |
| **Build System** | `scikit-build-core`, `setuptools-scm` |
| **C++ Compiler** | `g++` (NVIDIA) or `hipcc` (AMD) |
| **CMake** | >= 3.25 |

To install the Python module from the repository root:
```bash
# For NVIDIA platforms
python -m pip install .

# For AMD platforms
CXX=/opt/rocm/bin/hipcc python -m pip install .
```

**Sources:** [pyproject.toml:4-15](), [docs/quickstart.md:97-107]()

## Versioning and Metadata

The Python interface provides access to versioning information and library paths for downstream integration (e.g., when building custom C++ extensions that link against MSCCL++).

* `mscclpp.__version__`: The current version string (e.g., `0.8.0`).
* `mscclpp.get_include()`: Returns the path to MSCCL++ header files.
* `mscclpp.get_lib()`: Returns the path to the MSCCL++ shared libraries.

**Sources:** [python/mscclpp/__init__.py:106-113](), [VERSION:1-1]()

---

# Page: Core Python API

# Core Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/csrc/core_py.cpp](python/csrc/core_py.cpp)
- [python/csrc/env_py.cpp](python/csrc/env_py.cpp)
- [python/csrc/executor_py.cpp](python/csrc/executor_py.cpp)
- [python/csrc/fifo_py.cpp](python/csrc/fifo_py.cpp)
- [python/csrc/memory_channel_py.cpp](python/csrc/memory_channel_py.cpp)
- [python/csrc/port_channel_py.cpp](python/csrc/port_channel_py.cpp)
- [python/mscclpp/_core/comm.py](python/mscclpp/_core/comm.py)
- [python/mscclpp_benchmark/allreduce_bench.py](python/mscclpp_benchmark/allreduce_bench.py)
- [python/mscclpp_benchmark/mscclpp_op.py](python/mscclpp_benchmark/mscclpp_op.py)
- [python/test/_cpp/proxy_test.cpp](python/test/_cpp/proxy_test.cpp)
- [python/test/test_mscclpp.py](python/test/test_mscclpp.py)

</details>



## Purpose and Scope

The Core Python API provides Python bindings for the fundamental MSCCL++ communication infrastructure classes. This includes the bootstrap system, communicators, connections, memory registration, and transport abstractions that form the foundation of GPU-to-GPU communication. It also details the `_core` module components such as `Algorithm`, `ExecutionPlan`, and `Executor` which facilitate high-level collective execution.

The Core Python API enables Python applications to leverage MSCCL++'s high-performance communication primitives while maintaining the ease of use and flexibility of Python development environments.

## Python Binding Architecture

The Python bindings are implemented using `nanobind` and expose core MSCCL++ classes as Python objects. The entry point for these bindings is `python/csrc/core_py.cpp`, which orchestrates the registration of various sub-modules.

| Sub-module Registration | Purpose | Source File |
|:---|:---|:---|
| `register_core` | Bootstrap, UniqueId, Transport, Device, Communicator | [python/csrc/core_py.cpp:39-40]() |
| `register_env` | Environment variable access (`Env`) | [python/csrc/env_py.cpp:13-13]() |
| `register_fifo` | `ProxyTrigger`, `Fifo`, `FifoDeviceHandle` | [python/csrc/fifo_py.cpp:11-11]() |
| `register_executor` | `ExecutionPlan`, `Executor`, `PacketType` | [python/csrc/executor_py.cpp:17-17]() |
| `register_port_channel` | `ProxyService`, `PortChannel` | [python/csrc/port_channel_py.cpp:13-13]() |
| `register_memory_channel`| `MemoryChannel`, `BaseMemoryChannel` | [python/csrc/memory_channel_py.cpp:13-13]() |

**Sources:** [python/csrc/core_py.cpp:16-32](), [python/csrc/core_py.cpp:39-40]()

## Bootstrap System

The bootstrap system provides initial process coordination and rank discovery for distributed MSCCL++ applications. It is the first component initialized in a typical MSCCL++ workflow.

### TcpBootstrap Class

The `CppTcpBootstrap` class (exposed as `TcpBootstrap` in the high-level API) implements TCP-based bootstrapping.

| Method | Purpose | Parameters |
|:---|:---|:---|
| `create(rank, nRanks)` | Factory method to create bootstrap instance | `rank`: Process rank, `nRanks`: Total processes |
| `create_unique_id()` | Generate a unique coordination ID (Rank 0 only) | None |
| `initialize(unique_id, timeout_sec)` | Initialize bootstrap using a `UniqueId` | `unique_id`: Coordination ID, `timeout_sec`: Timeout (default 30s) |
| `initialize(if_ip_port_trio, ...)`| Initialize using an IP/Port string | `if_ip_port_trio`: "interface:ip:port" |
| `barrier()` | Synchronize all processes in the bootstrap group | None |
| `send(data, peer, tag)` | Send data to a specific peer rank | `data`: bytes/buffer, `peer`: int, `tag`: int |
| `recv(data, peer, tag)` | Receive data from a specific peer rank | `data`: bytes/buffer, `peer`: int, `tag`: int |

The `initialize` method is wrapped with `nb::call_guard<nb::gil_scoped_release>()` to prevent blocking the Python Global Interpreter Lock (GIL) during network setup [python/csrc/core_py.cpp:94-97]().

**Sources:** [python/csrc/core_py.cpp:87-97](), [python/mscclpp/_core/comm.py:46-69]()

## CommGroup and Communicator

While `CppCommunicator` is the low-level C++ binding, the `CommGroup` class in `python/mscclpp/_core/comm.py` provides a more Pythonic interface, often used in conjunction with MPI or PyTorch Distributed.

### Connection Establishment Pattern

The `CommGroup` simplifies the process of connecting ranks and registering memory.

```mermaid
graph TD
    subgraph "CommGroup Initialization"
        A["CommGroup(mpi_comm)"] --> B["CppTcpBootstrap.create"]
        B --> C["bootstrap.initialize"]
        C --> D["CppCommunicator(bootstrap)"]
    end
    
    subgraph "Connection Setup"
        E["make_connection(ranks, transport)"] --> F["communicator.connect(rank)"]
        F --> G["dict[int, CppConnection]"]
    end
    
    subgraph "Channel Creation"
        G --> H["make_memory_channels(tensor, connections)"]
        H --> I["dict[int, CppMemoryChannel]"]
    end
```

**Sources:** [python/mscclpp/_core/comm.py:30-72](), [python/mscclpp/_core/comm.py:106-127]()

### Key CommGroup Methods

*   **`make_connection`**: Establishes point-to-point connections or NVLS collective handles. If `use_switch=True` is passed with `CudaIpc`, it calls `connect_nvls_collective` [python/mscclpp/_core/comm.py:122-123]().
*   **`register_tensor_with_connections`**: Handles the exchange of memory registration handles between ranks [python/mscclpp/_core/comm.py:129-141]().
*   **`make_memory_channels`**: Automates the creation of semaphores and memory registration to produce `MemoryChannel` objects for device-to-device communication [python/mscclpp/_core/comm.py:162-172]().

## Transport and Device Abstractions

### Transports

MSCCL++ defines transports via the `CppTransport` enum.

| Enum Value | Hardware Mapping |
|:---|:---|
| `CudaIpc` | Local GPU-to-GPU via CUDA IPC |
| `IB0` - `IB7` | InfiniBand Verbs (HCAs 0 through 7) |

**Sources:** [python/csrc/core_py.cpp:99-110]()

### Devices

The `CppDevice` class represents the execution target.

*   **`CppDeviceType`**: `Unknown`, `CPU`, or `GPU` [python/csrc/core_py.cpp:136-139]().
*   **`CppDevice`**: Contains `type` and `id` (e.g., GPU index) [python/csrc/core_py.cpp:141-151]().

## Execution and Planning

The `_core` module includes the `Executor` and `ExecutionPlan` for running pre-compiled collective algorithms.

### ExecutionPlan

Loads a collective communication plan from a file path.
*   **Attributes**: `name`, `collective`, `min_message_size`, `max_message_size`.
*   **Constructor**: `ExecutionPlan(planPath, rank)` [python/csrc/executor_py.cpp:20-25]().

### Executor

The `Executor` class manages the execution of an `ExecutionPlan` on a specific stream.

*   **`execute()`**: Launches the plan. It requires `send_buff`, `recv_buff`, `DataType`, and a `PacketType` (either `LL8` or `LL16`) [python/csrc/executor_py.cpp:27-38]().

```mermaid
graph LR
    subgraph "Execution Logic"
        Plan["ExecutionPlan"]
        Comm["Communicator"]
        Exec["Executor(Comm)"]
        Stream["CUDA Stream"]
    end
    
    Exec -->|"execute(plan, stream)"| GPU["GPU Execution"]
```

**Sources:** [python/csrc/executor_py.cpp:27-38]()

## Channels and Proxy Services

### Memory Channels

`CppMemoryChannel` provides direct device-to-device communication handles.
*   **Device Handle**: `device_handle()` returns a structure containing pointers to the remote `dst_`, local `src_`, and the synchronization `semaphore_` [python/csrc/memory_channel_py.cpp:45-53]().

### Port Channels and Proxy Service

`PortChannel` objects are used when communication involves a host-side proxy (e.g., for InfiniBand or complex triggers).
*   **`CppProxyService`**: Manages a background thread and a FIFO for processing communication triggers [python/csrc/port_channel_py.cpp:18-32]().
*   **`CppPortChannel`**: Connects a device-side trigger to the `ProxyService`. Its `DeviceHandle` includes a `fifo_` handle to send requests to the proxy [python/csrc/port_channel_py.cpp:55-64]().

**Sources:** [python/csrc/port_channel_py.cpp:14-65](), [python/csrc/memory_channel_py.cpp:13-54]()

## Synchronization Primitives

MSCCL++ uses semaphores to coordinate data transfers.

*   **`Host2DeviceSemaphore`**: Used for host-to-device signaling.
*   **`MemoryDevice2DeviceSemaphore`**: Used for direct GPU-to-GPU signaling.
*   **`Fifo`**: A queue mechanism for `ProxyTrigger` objects, allowing the GPU to offload work to the `ProxyService` [python/csrc/fifo_py.cpp:12-34]().

**Sources:** [python/csrc/fifo_py.cpp:12-34](), [python/csrc/core_py.cpp:21]()

---

# Page: MSCCL++ DSL (Domain-Specific Language)

# MSCCL++ DSL (Domain-Specific Language)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dsl.rst](docs/dsl.rst)
- [docs/dsl/concepts.md](docs/dsl/concepts.md)
- [docs/dsl/figs/2node_all_reduce_results.png](docs/dsl/figs/2node_all_reduce_results.png)
- [docs/dsl/figs/single_node_allreduce_results_1K_to_1M.png](docs/dsl/figs/single_node_allreduce_results_1K_to_1M.png)
- [docs/dsl/figs/single_node_allreduce_results_1M_to_1G.png](docs/dsl/figs/single_node_allreduce_results_1M_to_1G.png)
- [docs/dsl/integration.md](docs/dsl/integration.md)
- [docs/dsl/quick_start.md](docs/dsl/quick_start.md)
- [docs/dsl/results.md](docs/dsl/results.md)
- [docs/figs/zero_copy_offset_diagram.png](docs/figs/zero_copy_offset_diagram.png)
- [include/mscclpp/npkit/npkit_event.hpp](include/mscclpp/npkit/npkit_event.hpp)
- [python/mscclpp/__main__.py](python/mscclpp/__main__.py)
- [python/mscclpp/language/channel.py](python/mscclpp/language/channel.py)
- [python/mscclpp/language/collectives.py](python/mscclpp/language/collectives.py)
- [python/mscclpp/language/internal/operations.py](python/mscclpp/language/internal/operations.py)
- [python/mscclpp/language/internal/types.py](python/mscclpp/language/internal/types.py)
- [python/mscclpp/language/program.py](python/mscclpp/language/program.py)
- [python/mscclpp/language/rank.py](python/mscclpp/language/rank.py)
- [python/mscclpp/language/tests/multi_node/allgather_tbg.py](python/mscclpp/language/tests/multi_node/allgather_tbg.py)
- [python/mscclpp/language/tests/single_node/allgather_pkt_rppkt.py](python/mscclpp/language/tests/single_node/allgather_pkt_rppkt.py)
- [python/mscclpp/language/tests/single_node/allgather_tbg.py](python/mscclpp/language/tests/single_node/allgather_tbg.py)
- [python/mscclpp/language/tests/unit_tests/reduce_copy_packet_test.py](python/mscclpp/language/tests/unit_tests/reduce_copy_packet_test.py)
- [python/mscclpp/language/tests/unit_tests/reduce_copy_send_packet_test.py](python/mscclpp/language/tests/unit_tests/reduce_copy_send_packet_test.py)
- [python/mscclpp/language/tests/unit_tests/tbg/tbg_copy_test.py](python/mscclpp/language/tests/unit_tests/tbg/tbg_copy_test.py)
- [python/mscclpp/language/tests/unit_tests/tbg/tbg_reduce_fuse_test.py](python/mscclpp/language/tests/unit_tests/tbg/tbg_reduce_fuse_test.py)
- [python/mscclpp/language/tests/unit_tests/tbg/tbg_reduce_send_test.py](python/mscclpp/language/tests/unit_tests/tbg/tbg_reduce_send_test.py)
- [python/mscclpp/language/tests/unit_tests/tbg/tbg_reduce_test.py](python/mscclpp/language/tests/unit_tests/tbg/tbg_reduce_test.py)
- [python/mscclpp/language/thread_block_group.py](python/mscclpp/language/thread_block_group.py)
- [python/mscclpp/language/utils.py](python/mscclpp/language/utils.py)
- [python/test/executor_test.py](python/test/executor_test.py)
- [python/test/executor_test_verifier.cu](python/test/executor_test_verifier.cu)

</details>



The MSCCL++ DSL is a high-level Python-based framework for defining custom collective communication algorithms. It allows developers to specify complex communication patterns—such as AllReduce, AllGather, and ReduceScatter—using a declarative syntax that is subsequently compiled into an execution plan (JSON) for the MSCCL++ runtime.

## Overview and Purpose

The DSL abstracts the underlying complexity of GPU memory mapping, InfiniBand queue pairs, and CUDA synchronization. By defining algorithms in Python, developers can:
1.  **Customize Topologies**: Optimize for specific hardware interconnects (NVLink, NVLS, IB).
2.  **Granular Control**: Manually assign operations to specific GPU Thread Blocks (TBs).
3.  **Protocol Selection**: Choose between "Simple" (standard RDMA) and "LL" (Low-Latency packet-based) protocols [python/mscclpp/language/program.py:49-49]().
4.  **Optimization**: Leverage automatic instruction fusion and buffer alignment [python/mscclpp/language/program.py:50-56]().

### System Architecture Flow

The following diagram illustrates the transformation from a DSL definition to a running collective operation.

**DSL Compilation and Execution Flow**
```mermaid
graph TD
    subgraph "Python DSL Space"
        A["CollectiveProgram Context"] --> B["Rank & Buffer Definition"]
        B --> C["Channel Setup (Memory/Port)"]
        C --> D["Operation Sequence (put, get, signal)"]
        D --> E["JSON() Serialization"]
    end

    subgraph "Compiler & Artifacts"
        E --> F["Execution Plan (JSON)"]
        F --> G["DslCompiler / NativeCodeCompiler"]
    end

    subgraph "Runtime Space"
        G --> H["Executor (C++)"]
        H --> I["GPU Kernel Execution"]
        I --> J["Inter-GPU Communication"]
    end
    
    style A fill:none,stroke-width:2px
    style F fill:none,stroke-width:2px
    style H fill:none,stroke-width:2px
```
Sources: [python/mscclpp/language/program.py:16-41](), [python/mscclpp/language/channel.py:13-25](), [python/test/executor_test.py:185-212]()

---

## Core DSL Entities

The DSL uses several key classes to represent the physical and logical components of a collective.

### CollectiveProgram
The `CollectiveProgram` class is the main container for an algorithm. It manages the lifecycle of the definition and provides the entry point for serialization via `to_json()` [python/mscclpp/language/program.py:16-41]().

*   **Key Parameters**: `num_ranks`, `instances` (for replication), `protocol` ("Simple" or "LL"), and `num_threads_per_block` [python/mscclpp/language/program.py:43-59]().
*   **Buffer Initialization**: Automatically calls `init_buffers()` on the associated `Collective` object to set up input/output regions [python/mscclpp/language/program.py:106-111]().

### Rank and Buffers
Each GPU in the collective is represented by a `Rank` object.
*   **Buffers**: Ranks access `input`, `output`, and `scratch` buffers [python/mscclpp/language/rank.py]().
*   **Chunks**: Buffers are sliced into `Chunk` objects, which represent the atomic unit of data for a single communication operation [python/mscclpp/language/internal/types.py]().

### Channels
Channels define the transport path between two ranks.
*   **MemoryChannel**: Used for intra-node communication via direct memory mapping [python/mscclpp/language/channel.py:13-25]().
*   **PortChannel**: Typically used for inter-node communication via IB or Ethernet.
*   **Operations**: Channels support `put`, `get`, `signal`, and `wait` [python/mscclpp/language/channel.py:61-157]().

**Entity Mapping: DSL to Runtime**
```mermaid
classDiagram
    class CollectiveProgram {
        +name: str
        +collective: Collective
        +gpus: List~Gpu~
        +to_json()
    }
    class Rank {
        +rank_id: int
        +get_input_buffer()
        +get_output_buffer()
    }
    class MemoryChannel {
        +src_rank: int
        +dst_rank: int
        +put(dst, src, tb)
        +signal(tb)
    }
    class BaseOperation {
        +name: Instruction
        +local_data_access()
    }
    
    CollectiveProgram "1" *-- "n" Rank
    Rank "1" -- "n" MemoryChannel : uses
    MemoryChannel ..> BaseOperation : generates
```
Sources: [python/mscclpp/language/program.py:16-41](), [python/mscclpp/language/channel.py:13-25](), [python/mscclpp/language/internal/operations.py:21-35]()

---

## Operations and IR (Intermediate Representation)

The DSL defines a set of internal operations that map to GPU instructions. These are stored in an internal DAG (Directed Acyclic Graph) for dependency analysis.

| Operation Class | DSL Method | Description |
| :--- | :--- | :--- |
| `CopyOperation` | `rank.copy()` | Local GPU memory copy [python/mscclpp/language/internal/operations.py:146-166](). |
| `PutOperation` | `channel.put()` | Write local chunk to remote rank memory [python/mscclpp/language/channel.py:157-180](). |
| `GetOperation` | `channel.get()` | Read remote chunk into local memory [python/mscclpp/language/channel.py:103-120](). |
| `SignalOperation` | `channel.signal()` | Update a remote semaphore [python/mscclpp/language/channel.py:61-80](). |
| `WaitOperation` | `channel.wait()` | Block TB until semaphore reaches value [python/mscclpp/language/channel.py:82-101](). |
| `ReduceOperation` | `rank.reduce()` | Perform math (e.g., Sum) on local/remote chunks [python/mscclpp/language/internal/operations.py:321-340](). |

### Synchronization Types
Operations use `SyncType` to define thread-block synchronization (equivalent to `__syncthreads()`):
*   `none`: No synchronization.
*   `before`: Sync threads before the operation.
*   `after`: Sync threads after the operation.
*   `both`: Sync both before and after [python/mscclpp/language/internal/types.py:10-10]().

---

## Execution Plan Generation

The final output of a DSL script is an `ExecutionPlan`. This plan is a JSON file that describes every operation assigned to every thread block on every rank.

### Example: 2-GPU AllGather Logic
In a simple AllGather, the DSL logic typically follows this pattern:
1.  **Rank 0** slices its `input_buffer` into a `src_chunk` [docs/dsl/quick_start.md:54-60]().
2.  **Rank 0** creates a `MemoryChannel` to **Rank 1** [docs/dsl/quick_start.md:73-74]().
3.  **Rank 0** performs a `signal()` to indicate it is ready [docs/dsl/quick_start.md:77-77]().
4.  **Rank 0** performs a `put()` of its chunk into the correct offset of **Rank 1**'s `output_buffer` [docs/dsl/quick_start.md:83-83]().
5.  **Rank 1** performs reciprocal operations.

### Instruction Fusion
The DSL compiler can fuse multiple operations into a single kernel instruction if they are compatible (e.g., fusing a `Wait` and a `Copy`). This is controlled by the `instr_fusion` flag in `CollectiveProgram` [python/mscclpp/language/program.py:50-50]().

---

## Integration and Testing

Once a program is serialized to JSON, it is loaded by the `Executor` class in the C++ runtime.

### Executor and Verification
The `executor_test.py` utility is used to verify the correctness of DSL-generated plans. It:
1.  Loads the JSON plan into an `ExecutionPlan` object [python/test/executor_test.py:189-189]().
2.  Initializes an `Executor` [python/test/executor_test.py:185-185]().
3.  Calls `executor.execute()` with GPU pointers and data types [python/test/executor_test.py:202-212]().
4.  Verifies data using CUDA kernels (e.g., `test_data_all_reduce`) [python/test/executor_test_verifier.cu:55-71]().

### Performance Profiling
MSCCL++ DSL integrates with **NpKit** for event-based profiling. The `Executor` emits events such as `NPKIT_EVENT_EXECUTOR_OP_BASE_ENTRY` during the execution of DSL instructions [include/mscclpp/npkit/npkit_event.hpp:43-44]().

Sources: [python/test/executor_test.py:183-231](), [docs/dsl/quick_start.md:146-163](), [include/mscclpp/npkit/npkit_event.hpp:1-46]()

---

# Page: GPU Utilities and NVLS Python Bindings

# GPU Utilities and NVLS Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/test/d2d_semaphore_test.cu](python/test/d2d_semaphore_test.cu)
- [python/test/fifo_test.cu](python/test/fifo_test.cu)
- [python/test/h2d_semaphore_test.cu](python/test/h2d_semaphore_test.cu)
- [python/test/proxy_test.cu](python/test/proxy_test.cu)
- [test/deploy/pytest.sh](test/deploy/pytest.sh)

</details>



This document covers Python interfaces for GPU memory management utilities and NVLS (NVLink Switch) operations in MSCCL++. It includes memory allocation functions, stream management, and multicast communication capabilities accessible from Python, as well as device-side testing utilities for semaphores and FIFOs.

For core C++ GPU utilities without Python bindings, see [GPU Resource Management](11.1). For the underlying communication primitives that these utilities support, see [Device-Side Primitives](4).

## GPU Memory Management Utilities

### Core Memory Allocation System

The GPU utilities provide a comprehensive memory allocation system with automatic resource management and cross-platform compatibility. The system includes specialized allocators for different memory types and use cases.

```mermaid
graph TB
    subgraph "Memory Allocation Types"
        Standard["gpuCalloc()<br/>Standard GPU memory"]
        Host["gpuCallocHost()<br/>Host-pinned memory"] 
        Physical["gpuCallocPhysical()<br/>NVLS-compatible memory"]
        Uncached["gpuCallocUncached()<br/>AMD uncached memory"]
    end
    
    subgraph "RAII Wrappers"
        GpuBuffer["GpuBuffer&lt;T&gt;<br/>Communication buffers"]
        UniquePtr["UniqueGpuPtr&lt;T&gt;<br/>Unique ownership"]
        SharedPtr["SharedGpuPtr&lt;T&gt;<br/>Shared ownership"]
    end
    
    subgraph "Python Interface"
        RawGpuBuffer["RawGpuBuffer<br/>Python wrapper"]
        DLPack["DLPack tensor<br/>Framework integration"]
    end
    
    Standard --> GpuBuffer
    Host --> SharedPtr
    Physical --> GpuBuffer
    Uncached --> UniquePtr
    
    GpuBuffer --> RawGpuBuffer
    RawGpuBuffer --> DLPack
```

**Sources:** [python/test/test_mscclpp.py:6-45](), [python/test/test_mscclpp.py:214-225]()

### Device-Side Utility Testing

MSCCL++ provides specialized CUDA kernels to validate GPU utilities and communication primitives. These are often used in conjunction with the Python test suite to ensure device-side logic (like semaphores and FIFOs) functions correctly when triggered from the host or other devices.

#### Semaphore Validation Kernels
Two primary semaphore types are validated:
1.  **Device-to-Device (D2D)**: Validated via `d2d_semaphore` kernel which performs a signal-wait handshake between ranks [python/test/d2d_semaphore_test.cu:8-15]().
2.  **Host-to-Device (H2D)**: Validated via `h2d_semaphore` kernel where the device waits for a signal initiated by the host [python/test/h2d_semaphore_test.cu:8-12]().

#### FIFO and Proxy Trigger Kernels
The `fifo` kernel demonstrates pushing a `ProxyTrigger` to the MSCCL++ proxy system [python/test/fifo_test.cu:6-10](). A more complex `proxy` kernel integrates both `FifoDeviceHandle` and `Host2DeviceSemaphoreDeviceHandle` to synchronize work between the CPU proxy and GPU execution [python/test/proxy_test.cu:7-22]().

```mermaid
graph TD
    subgraph "Device Execution Entities"
        K_D2D["d2d_semaphore kernel"]
        K_H2D["h2d_semaphore kernel"]
        K_Proxy["proxy kernel"]
        K_FIFO["fifo kernel"]
    end

    subgraph "MSCCL++ Device Handles"
        D2D_Sem["MemoryDevice2DeviceSemaphoreDeviceHandle"]
        H2D_Sem["Host2DeviceSemaphoreDeviceHandle"]
        FIFO_H["FifoDeviceHandle"]
        Trigger["ProxyTrigger"]
    end

    K_D2D --> D2D_Sem
    K_H2D --> H2D_Sem
    K_Proxy --> FIFO_H
    K_Proxy --> H2D_Sem
    K_FIFO --> FIFO_H
    FIFO_H --> Trigger
```

**Sources:** [python/test/d2d_semaphore_test.cu:9-14](), [python/test/h2d_semaphore_test.cu:9-11](), [python/test/fifo_test.cu:6-9](), [python/test/proxy_test.cu:7-16]()

## NVLS (NVLink Switch) System

### NVLS Connection Management

The NVLS system enables GPU multicast operations through NVLink switches. The system relies on creating multicast groups and binding physical memory to them.

```mermaid
graph TB
    subgraph "NVLS Logic Space"
        Conn["NvlsConnection"]
        MC_Group["Multicast Group"]
        Chan["SwitchChannel"]
    end

    subgraph "Code Entities"
        C_Conn["mscclpp::NvlsConnection"]
        C_SChan["mscclpp::SwitchChannel"]
        C_SChanDH["mscclpp::SwitchChannelDeviceHandle"]
    end

    Conn --- C_Conn
    MC_Group --- C_Conn
    Chan --- C_SChan
    C_SChan --> C_SChanDH
```

**Sources:** [python/test/test_mscclpp.py:157-180]()

### Python NVLS Interface

The Python bindings provide access to NVLS functionality, typically used in collective communication tests. The lifecycle involves connecting ranks, binding allocated memory, and retrieving device handles for use in kernels.

| Operation | Python/C++ Entity | Purpose |
|-----------|-------------------|---------|
| Connection | `mscclpp.connect_nvls_collective` | Establishes NVLS group across ranks |
| Memory Binding | `NvlsConnection.bind_allocated_memory` | Maps a `RawGpuBuffer` to the NVLS group |
| Device Access | `SwitchChannel.device_handle()` | Returns a handle for CUDA kernel arguments |

**Sources:** [python/test/test_mscclpp.py:165-175]()

## Benchmark and Testing Infrastructure

MSCCL++ includes a Python-based testing infrastructure that utilizes `pytest` to run distributed tests across multiple GPUs.

### Pytest Deployment
The deployment script `pytest.sh` orchestrates the execution of the Python test suite, ensuring that rank 0 captures full output while other ranks suppress non-error logs [test/deploy/pytest.sh:4-9]().

### Test Coverage
The `test_mscclpp.py` suite covers:
- **Registration**: Registering memory for different transports [python/test/test_mscclpp.py:100-115]().
- **Connections**: Establishing NVLS and IB connections [python/test/test_mscclpp.py:120-140]().
- **Semaphores**: Validating D2D and H2D synchronization [python/test/test_mscclpp.py:185-210]().
- **Proxy/FIFO**: Testing the host-offloading trigger mechanism [python/test/test_mscclpp.py:215-240]().

**Sources:** [test/deploy/pytest.sh:4-9](), [python/test/test_mscclpp.py:1-250]()

## Integration Patterns

### Proxy Trigger Flow
The interaction between the GPU device and the CPU proxy is a core utility pattern:
1.  **GPU**: Creates a `ProxyTrigger` object [python/test/proxy_test.cu:11-13]().
2.  **GPU**: Pushes the trigger to the `FifoDeviceHandle` [python/test/proxy_test.cu:14]().
3.  **GPU**: Synchronizes on the FIFO head to ensure the proxy has processed the request [python/test/proxy_test.cu:16]().
4.  **CPU Proxy**: Detects the trigger in the FIFO and executes the requested transport operation (e.g., IB Send).

**Sources:** [python/test/proxy_test.cu:10-17](), [python/test/fifo_test.cu:6-10]()

### Multi-Rank Synchronization
For collectives, MSCCL++ utilities facilitate rank-to-rank synchronization:
- **D2D Semaphore**: Each rank signals its peers and waits for signals from them [python/test/d2d_semaphore_test.cu:11-14]().
- **H2D Semaphore**: The device execution is gated by a host-side event, such as the completion of a memory registration or a proxy setup [python/test/h2d_semaphore_test.cu:11]().

**Sources:** [python/test/d2d_semaphore_test.cu:9-14](), [python/test/h2d_semaphore_test.cu:9-11]()

---

# Page: PyTorch Integration

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/mscclpp-torch-integration.md](docs/guide/mscclpp-torch-integration.md)
- [examples/torch-integration/customized_comm_with_default_algo.py](examples/torch-integration/customized_comm_with_default_algo.py)
- [examples/torch-integration/customized_comm_with_tuning.py](examples/torch-integration/customized_comm_with_tuning.py)
- [python/mscclpp_benchmark/allreduce_bench.py](python/mscclpp_benchmark/allreduce_bench.py)
- [python/mscclpp_benchmark/mscclpp_op.py](python/mscclpp_benchmark/mscclpp_op.py)
- [python/test/test_mscclpp.py](python/test/test_mscclpp.py)
- [src/ext/collectives/algorithm_collection_builder.cc](src/ext/collectives/algorithm_collection_builder.cc)
- [src/ext/collectives/allreduce/allreduce_nvls_block_pipeline.cu](src/ext/collectives/allreduce/allreduce_nvls_block_pipeline.cu)
- [src/ext/collectives/allreduce/allreduce_nvls_packet.cu](src/ext/collectives/allreduce/allreduce_nvls_packet.cu)
- [src/ext/collectives/allreduce/allreduce_nvls_warp_pipeline.cu](src/ext/collectives/allreduce/allreduce_nvls_warp_pipeline.cu)
- [src/ext/collectives/allreduce/allreduce_nvls_zero_copy.cu](src/ext/collectives/allreduce/allreduce_nvls_zero_copy.cu)
- [src/ext/collectives/include/allreduce/allreduce_nvls_block_pipeline.hpp](src/ext/collectives/include/allreduce/allreduce_nvls_block_pipeline.hpp)
- [src/ext/collectives/include/allreduce/allreduce_nvls_packet.hpp](src/ext/collectives/include/allreduce/allreduce_nvls_packet.hpp)
- [src/ext/collectives/include/collective_utils.hpp](src/ext/collectives/include/collective_utils.hpp)
- [src/ext/nccl/algorithm_selector.cc](src/ext/nccl/algorithm_selector.cc)
- [test/torch/correctness_test.py](test/torch/correctness_test.py)

</details>



The MSCCL++ PyTorch integration allows users to leverage high-performance collective communication within standard AI training and inference workflows. By bridging the gap between PyTorch's `torch.Tensor` objects and MSCCL++'s GPU-driven communication stack, users can replace or augment standard `torch.distributed` operations with highly optimized kernels tailored for specific hardware topologies like NVLink Switch (NVLS) and InfiniBand (IB).

## Integration Overview

MSCCL++ supports three primary levels of integration with PyTorch, catering to different requirements for customization and ease of use.

| Approach | Best For | Complexity |
| :--- | :--- | :--- |
| **Default Algorithms** | Standard collectives (AllReduce, AllGather) with minimal code changes. | Low |
| **DSL-based** | Defining custom communication patterns in Python without writing CUDA. | Medium |
| **Native C++/CUDA** | Maximum performance through custom kernel implementation and manual resource management. | High |

Sources: [docs/guide/mscclpp-torch-integration.md:9-14]()

## Core Components for PyTorch

The integration relies on several key classes that bridge the Python/Torch space to the C++ core.

### CommGroup and Communicator
The `CommGroup` [python/mscclpp_benchmark/mscclpp_op.py:37]() is the primary Python-side entry point. It manages the underlying `TcpBootstrap` and `Communicator` [python/test/test_mscclpp.py:14-33](). In a PyTorch context, it is typically initialized using environment variables provided by `torchrun` (e.g., `RANK`, `WORLD_SIZE`, `MASTER_ADDR`).

### AlgorithmCollectionBuilder
The `AlgorithmCollectionBuilder` [src/ext/collectives/algorithm_collection_builder.cc:25]() is a factory pattern used to assemble a suite of available algorithms. It can combine:
1.  **Native Algorithms:** Compiled C++/CUDA kernels like `AllreduceNvlsPacket` [src/ext/collectives/algorithm_collection_builder.cc:72-74]().
2.  **DSL Algorithms:** Custom patterns defined in Python and compiled into execution plans [src/ext/collectives/algorithm_collection_builder.cc:106-117]().

### Data Flow: Tensor to MSCCL++
When executing a collective, the PyTorch tensor's memory address is extracted using `.data_ptr()` and passed to the MSCCL++ `Algorithm::execute` method [docs/guide/mscclpp-torch-integration.md:139-148]().

### Mapping Code Entities to Systems
The following diagram illustrates how PyTorch entities map to MSCCL++ internal components during an AllReduce operation.

**PyTorch to MSCCL++ Entity Mapping**
```mermaid
graph TD
    subgraph "PyTorch Space"
        T["torch.Tensor"]
        S["torch.cuda.Stream"]
    end

    subgraph "MSCCL++ Python Bindings"
        CG["CommGroup"]
        AC["AlgorithmCollection"]
        AL["Algorithm"]
    end

    subgraph "MSCCL++ Core (C++)"
        C["Communicator"]
        AK["Algorithm::execute()"]
        ACX["AlgorithmCtx"]
        D["Device Kernel"]
    end

    T -- ".data_ptr()" --> AK
    S -- ".cuda_stream" --> AK
    CG -- "owns" --> C
    AC -- "contains" --> AL
    AL -- "calls" --> AK
    AK -- "uses" --> ACX
    AK -- "launches" --> D
```
Sources: [docs/guide/mscclpp-torch-integration.md:111-149](), [src/ext/collectives/include/collective_utils.hpp:71-88]()

## Approach 1: Default Built-in Algorithms

This approach uses the `AlgorithmCollectionBuilder` to load pre-optimized kernels. The library provides an `AlgorithmSelector` [src/ext/nccl/algorithm_selector.cc:44]() that can automatically pick the best kernel based on message size, data type, and hardware capabilities (e.g., Blackwell vs. Hopper).

### Implementation Pattern
1.  **Initialize `CommGroup`:** Set up the communicator using the master node's IP and port [docs/guide/mscclpp-torch-integration.md:60-82]().
2.  **Build Collection:** Use `build_default_algorithms` which requires a scratch buffer for operations like `AllreducePacket` [examples/torch-integration/customized_comm_with_default_algo.py:15-21]().
3.  **Execute:** Call `algo.execute()` on the target tensor [examples/torch-integration/customized_comm_with_default_algo.py:74-83]().

### Default AllReduce Selection Logic (NVIDIA)
| Message Size | Algorithm | Mechanism |
| :--- | :--- | :--- |
| $\le$ 16KB | `default_allreduce_allpair_packet` | LL8 Packets over NVLink |
| $\le$ 32KB (NVLS) | `default_allreduce_nvls_packet` | Multicast LL8 Packets |
| 1MB - 16MB | `default_allreduce_nvls_warp_pipeline` | NVLS with Warp-level pipelining |
| > 16MB | `default_allreduce_nvls_block_pipeline` | NVLS with Block-level pipelining |

Sources: [src/ext/nccl/algorithm_selector.cc:112-134](), [src/ext/collectives/algorithm_collection_builder.cc:68-98]()

## Approach 2: DSL-based Algorithms

The MSCCL++ DSL allows users to define custom communication DAGs (Directed Acyclic Graphs) in Python. This is ideal for research or non-standard topologies.

### Execution Flow
1.  **Define:** Use `CollectiveProgram` to define channels and operations (e.g., `SwitchChannel` for NVLS) [docs/guide/mscclpp-torch-integration.md:175-193]().
2.  **Compile:** The DSL compiler generates an `ExecutionPlan`.
3.  **Execute:** The `Executor` [python/test/test_mscclpp.py:19]() runs the plan on the GPU.

Sources: [docs/guide/mscclpp-torch-integration.md:160-210]()

## Approach 3: Native C++/CUDA Integration

For maximum performance, users can implement their own `AlgorithmBuilder` and CUDA kernels. This provides direct access to MSCCL++ device primitives like `MemoryChannelDeviceHandle` and `SwitchChannelDeviceHandle`.

### Kernel Execution Context
Native algorithms use an `AlgorithmCtx` [src/ext/collectives/include/collective_utils.hpp:71]() to cache resources. This context stores:
*   `memoryChannelDeviceHandles`: Handles for point-to-point memory channels [src/ext/collectives/include/collective_utils.hpp:81]().
*   `switchChannelDeviceHandles`: Handles for NVLS multicast channels [src/ext/collectives/include/collective_utils.hpp:82]().
*   `memorySemaphores`: Synchronization primitives for device-to-device coordination [src/ext/collectives/include/collective_utils.hpp:84]().

### Example: NVLS Packet Kernel
The `allreduceNvlsPacket` kernel [src/ext/collectives/allreduce/allreduce_nvls_packet.cu:13]() demonstrates the low-level data flow:
1.  **Store:** Ranks use `multimemStore` to write data to the NVLS multicast domain [src/ext/collectives/allreduce/allreduce_nvls_packet.cu:31]().
2.  **Load/Reduce:** Ranks read from their local scratch (where the switch hardware delivered the multicast data) and perform reductions [src/ext/collectives/allreduce/allreduce_nvls_packet.cu:39-40]().

**Native Algorithm Implementation Flow**
```mermaid
sequenceDiagram
    participant P as PyTorch (Python)
    participant B as AlgorithmBuilder (C++)
    participant C as Communicator (C++)
    participant K as CUDA Kernel

    P->>B: build()
    B->>C: setupNvlsConnections()
    C-->>B: Connections
    B->>B: initAllreduceContext()
    Note over B: Creates AlgorithmCtx with DeviceHandles
    P->>B: execute(tensor, stream)
    B->>K: Launch Kernel<<<blocks, threads, stream>>>
    Note over K: Uses DeviceHandles to communicate
    K-->>P: Execution Complete
```
Sources: [src/ext/collectives/allreduce/allreduce_nvls_packet.cu:78-100](), [src/ext/collectives/include/collective_utils.hpp:47-57]()

## Performance Tuning

MSCCL++ integration supports auto-tuning of kernel parameters (e.g., number of thread blocks, threads per block) within the PyTorch environment.

### Tuning Strategy
Users can iterate through `candidates_nblocks` and `candidates_nthreads` while measuring execution time using `torch.cuda.Event` [examples/torch-integration/customized_comm_with_tuning.py:83-135](). For stable measurements, it is recommended to use **CUDA Graphs** to eliminate host-side launch overhead during the tuning phase [examples/torch-integration/customized_comm_with_tuning.py:116-131]().

Sources: [examples/torch-integration/customized_comm_with_tuning.py:75-153]()

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure-pipelines/integration-test.yml](.azure-pipelines/integration-test.yml)
- [.azure-pipelines/multi-nodes-test.yml](.azure-pipelines/multi-nodes-test.yml)
- [.azure-pipelines/ut.yml](.azure-pipelines/ut.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/deploy/deploy.sh](test/deploy/deploy.sh)

</details>



This page covers the MSCCL++ build system configuration, library compilation, comprehensive testing infrastructure, and development workflow. MSCCL++ utilizes a unified build system for both NVIDIA and AMD platforms and includes a robust suite of unit, multi-process, and performance tests.

For details on specific areas, see the child pages:
- [Build System](#9.1) — Detailed CMake configuration, GPU detection, and dependency management.
- [Testing Infrastructure](#9.2) — Coverage of unit tests, multi-process tests, and benchmarks.
- [CI/CD Pipeline](#9.3) — Azure Pipelines and GitHub Actions integration.

## Build System Overview

The MSCCL++ build system is based on CMake and is designed to handle cross-platform GPU development. It automatically detects the hardware environment (NVIDIA CUDA or AMD ROCm) and configures the compilation flags accordingly [CMakeLists.txt:75-102]().

```mermaid
flowchart TB
    subgraph "Input Space"
        V["VERSION file"]
        C["CMakeLists.txt"]
        OPT["Build Options"]
    end

    subgraph "Logic Space (CMake)"
        DET["CheckNvidiaGpu / CheckAmdGpu"]
        FEAT["Feature Configuration"]
        DEP["Dependency Resolution"]
    end

    subgraph "Code Entity Space (Targets)"
        OBJ["mscclpp_obj (Object Lib)"]
        SH["mscclpp (Shared Lib)"]
        ST["mscclpp_static (Static Lib)"]
        UT["unit_tests (Executable)"]
    end

    V --> DET
    C --> DET
    OPT --> FEAT
    DET --> FEAT
    FEAT --> DEP
    DEP --> OBJ
    OBJ --> SH
    OBJ --> ST
    ST --> UT
```
**Build System Flow**

Sources: [CMakeLists.txt:4-102](), [test/CMakeLists.txt:42-53]()

### GPU Detection and Configuration
The build system prioritizes NVIDIA/CUDA if both platforms are detected [CMakeLists.txt:79-82](). It also supports a bypass mode (`MSCCLPP_BYPASS_GPU_CHECK`) for containerized builds or environments where GPUs are not accessible during compilation [CMakeLists.txt:63-74]().

- **CUDA:** Requires version 11.8 or higher. It automatically sets architectures (e.g., SM80, SM90) based on the toolkit version [CMakeLists.txt:170-182]().
- **ROCm:** Uses `hipcc` and sets the `__HIP_PLATFORM_AMD__` definition [test/CMakeLists.txt:13-20]().

Sources: [CMakeLists.txt:63-102](), [test/CMakeLists.txt:13-20]()

## Testing Infrastructure

MSCCL++ employs a tiered testing strategy to ensure correctness and performance across various transport layers and collective algorithms.

### Test Categories
| Test Type | Description | Target/Script |
|-----------|-------------|---------------|
| **Unit Tests** | Single-process functional tests for core components. | `unit_tests` [test/CMakeLists.txt:48-52]() |
| **Multi-Process Unit Tests** | Tests requiring MPI coordination to validate inter-process logic. | `mp_unit_tests` [test/CMakeLists.txt:55-59]() |
| **Collective Benchmarks** | Performance validation for AllReduce, AllGather, etc. | `mscclpp-test` [test/CMakeLists.txt:61-62]() |
| **Integration Tests** | End-to-end validation in real GPU clusters. | `integration-test.yml` [.azure-pipelines/integration-test.yml:29-69]() |

### Multi-Process Execution
Most tests use MPI for synchronization and rank discovery. The `add_test_executable` function in CMake wraps these tests with a `run_mpi_test.sh` script to facilitate execution across multiple ranks [test/CMakeLists.txt:22-31]().

Sources: [test/CMakeLists.txt:22-62](), [.azure-pipelines/ut.yml:31-151]()

## CI/CD and Quality Assurance

The codebase is continuously validated through Azure Pipelines and GitHub Actions.

```mermaid
flowchart LR
    subgraph "Quality Gates"
        direction TB
        QL["CodeQL Analysis"]
        UT["Unit Tests (A100/H100/MI300X)"]
        IT["Integration Tests"]
        MN["Multi-Node Tests"]
    end

    subgraph "Environments"
        direction TB
        C11["CUDA 11.8"]
        C12["CUDA 12.9"]
        R6["ROCm 6.2"]
    end

    QL --- C11
    UT --- C12
    IT --- R6
    MN --- C12
```
**CI Validation Matrix**

- **CodeQL:** Performs static analysis for C++ and Python to identify security vulnerabilities [.github/workflows/codeql-analysis.yml:28-117]().
- **Multi-Node Testing:** Automated deployment to VM Scale Sets to run tests across nodes using `parallel-ssh` and Docker [test/deploy/deploy.sh:24-62]().
- **Performance Baselines:** Integration tests compare current results against baseline files (e.g., `perf_ndmv5.jsonl`) to detect regressions [.azure-pipelines/integration-test.yml:67]().

Sources: [.github/workflows/codeql-analysis.yml:1-117](), [.azure-pipelines/multi-nodes-test.yml:26-96](), [test/deploy/deploy.sh:1-64]()

## Development Workflow

Contributors can use the provided Dockerfiles and devcontainer configurations to establish a consistent environment. The build supports code coverage reporting using `lcov` when `MSCCLPP_ENABLE_COVERAGE` is enabled [CMakeLists.txt:105-154]().

**Key Build Options:**
- `MSCCLPP_BUILD_TESTS`: Enables building the test suite [CMakeLists.txt:50]().
- `MSCCLPP_BUILD_PYTHON_BINDINGS`: Compiles the Python interface [CMakeLists.txt:51]().
- `MSCCLPP_NPKIT_FLAGS`: Enables NpKit profiling instrumentation [CMakeLists.txt:58]().

Sources: [CMakeLists.txt:49-61](), [CMakeLists.txt:105-154]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [SUPPORT.md](SUPPORT.md)
- [cmake/CheckAmdGpu.cmake](cmake/CheckAmdGpu.cmake)
- [cmake/CheckNvidiaGpu.cmake](cmake/CheckNvidiaGpu.cmake)
- [cmake/FindIBVerbs.cmake](cmake/FindIBVerbs.cmake)
- [cmake/FindNUMA.cmake](cmake/FindNUMA.cmake)
- [cmake/check_amd_gpu.hip](cmake/check_amd_gpu.hip)
- [cmake/check_nvidia_gpu.cu](cmake/check_nvidia_gpu.cu)
- [docs/guide/customized-algorithm-with-nccl-api.md](docs/guide/customized-algorithm-with-nccl-api.md)
- [include/CMakeLists.txt](include/CMakeLists.txt)
- [include/mscclpp/version.hpp.in](include/mscclpp/version.hpp.in)
- [python/mscclpp/.gitignore](python/mscclpp/.gitignore)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



The MSCCL++ build system uses CMake to configure and build the library for both NVIDIA CUDA and AMD ROCm backends. It handles complex GPU detection, architecture-specific flag management, and dependency resolution for high-performance networking (InfiniBand) and system-level optimizations (NUMA).

## Build System Overview

MSCCL++ utilizes a modern CMake architecture (version 3.25+) centered around an `OBJECT` library pattern. This allows the core logic to be compiled once and then linked into various output formats, including shared and static libraries, Python bindings, and NCCL compatibility layers.

### CMake Configuration Flow

The configuration process follows a specific sequence to ensure that the environment is correctly characterized before compilation begins.

```mermaid
graph TD
    subgraph "Initialization"
        A["Read VERSION file"] --> B["Extract MAJOR.MINOR.PATCH"]
        B --> C["find_package(Git)"]
        C --> D["Generate version.hpp"]
    end

    subgraph "Hardware Detection"
        D --> E{"MSCCLPP_BYPASS_GPU_CHECK?"}
        E -- "No" --> F["CheckNvidiaGpu.cmake / CheckAmdGpu.cmake"]
        E -- "Yes" --> G["Use MSCCLPP_USE_CUDA/ROCM flags"]
        F --> H["Set MSCCLPP_USE_CUDA or MSCCLPP_USE_ROCM"]
        G --> H
    end

    subgraph "Dependency Resolution"
        H --> I["find_package(NUMA)"]
        I --> J["find_package(Threads)"]
        J --> K["find_package(IBVerbs) if MSCCLPP_USE_IB"]
        K --> L["FetchContent(nlohmann_json)"]
    end

    subgraph "Target Generation"
        L --> M["mscclpp_obj (OBJECT)"]
        M --> N["mscclpp (SHARED)"]
        M --> O["mscclpp_static (STATIC)"]
        M --> P["Python Bindings / NCCL Apps"]
    end
```

Sources: [CMakeLists.txt:4-17](), [CMakeLists.txt:40-44](), [CMakeLists.txt:75-102](), [CMakeLists.txt:240-255]()

## GPU Detection and Architecture Support

MSCCL++ implements automated detection for both NVIDIA and AMD hardware to simplify the build process on heterogeneous clusters.

### Detection Logic
The system uses specialized CMake modules to attempt compilation and execution of small test programs (`check_nvidia_gpu.cu` and `check_amd_gpu.hip`) to verify hardware availability.

*   **NVIDIA Detection**: Uses `CheckNvidiaGpu.cmake` which invokes `cudaGetDeviceCount` [cmake/check_nvidia_gpu.cu:8-15]().
*   **AMD Detection**: Uses `CheckAmdGpu.cmake` which invokes `hipGetDeviceCount` [cmake/check_amd_gpu.hip:8-15]().

If both are found, the system prioritizes NVIDIA/CUDA by default [CMakeLists.txt:79-82]().

### Architecture Management
Users can specify target architectures via `MSCCLPP_GPU_ARCHS`. If left unset, the system defaults to:
*   **CUDA**: 80 (Ampere), and conditionally 90 (Hopper) or 100 (Blackwell) based on `CUDAToolkit_VERSION` [CMakeLists.txt:170-181]().
*   **ROCm**: `gfx90a`, `gfx941`, and `gfx942` [CMakeLists.txt:184-186]().

Sources: [CMakeLists.txt:159-188](), [cmake/CheckNvidiaGpu.cmake:1-36](), [cmake/CheckAmdGpu.cmake:1-33]()

## Dependency Management

The build system categorizes dependencies into system-provided and automatically fetched components.

| Dependency | Purpose | Detection Method | File Pointer |
| :--- | :--- | :--- | :--- |
| **NUMA** | Memory affinity | `find_package(NUMA)` | [cmake/FindNUMA.cmake:18-33]() |
| **IBVerbs** | InfiniBand RDMA | `find_package(IBVerbs)` | [cmake/FindIBVerbs.cmake:18-33]() |
| **MPI** | Test coordination | `find_package(MPI)` | [test/CMakeLists.txt:4]() |
| **JSON** | Config parsing | `FetchContent` | [CMakeLists.txt:240-244]() |
| **CUDA/HIP** | GPU Runtimes | `find_package(CUDAToolkit/hip)` | [CMakeLists.txt:66-71]() |

Sources: [CMakeLists.txt:233-255](), [test/CMakeLists.txt:4-9]()

## Core Library Targets

The build system is designed to produce a unified core while supporting different linkage requirements.

### Target Relationship Diagram

```mermaid
flowchart RL
    subgraph "Output Artifacts"
        Shared["mscclpp (libmscclpp.so)"]
        Static["mscclpp_static (libmscclpp_static.a)"]
        NCCL["mscclpp_nccl (libmscclpp_nccl.so)"]
    end

    subgraph "Intermediate"
        Obj["mscclpp_obj (Object Files)"]
    end

    subgraph "External Dependencies"
        CUDA["CUDA/HIP Runtimes"]
        IB["libibverbs"]
        NUMA["libnuma"]
        JSON["nlohmann_json"]
    end

    Shared -- "links" --> Obj
    Static -- "links" --> Obj
    NCCL -- "links" --> Obj
    
    Obj -- "requires" --> CUDA
    Obj -- "requires" --> IB
    Obj -- "requires" --> NUMA
    Obj -- "requires" --> JSON
```

### Library Configuration
The `mscclpp_obj` target is configured with `POSITION_INDEPENDENT_CODE` enabled to ensure it can be linked into shared libraries [CMakeLists.txt:261](). Versioning is applied to the final shared library using `SOVERSION` [CMakeLists.txt:273-274]().

Sources: [CMakeLists.txt:257-278](), [include/CMakeLists.txt:4-13]()

## Test System Integration

The `test/CMakeLists.txt` manages the compilation of unit tests and multi-process benchmarks.

*   **MPI Integration**: Tests require MPI for rank coordination [test/CMakeLists.txt:4]().
*   **Conditional Compilation**: If `MSCCLPP_USE_ROCM` is active, `.cu` files are treated as CXX and compiled with `--offload-arch` flags [test/CMakeLists.txt:13-20]().
*   **Test Wrapper**: The `add_test_executable` function automatically wraps binaries with a `run_mpi_test.sh` script to facilitate multi-node/multi-process execution [test/CMakeLists.txt:22-31]().

Sources: [test/CMakeLists.txt:22-31](), [test/CMakeLists.txt:48-62]()

## Code Coverage and Quality

For development builds, the system includes optional instrumentation:
*   **Coverage**: Enabled via `MSCCLPP_ENABLE_COVERAGE`. It adds `--coverage -O0 -g` to CXX targets and provides a `coverage` custom target that runs tests and generates an `lcov` report [CMakeLists.txt:105-158]().
*   **Tracing**: Enabled via `MSCCLPP_ENABLE_TRACE`, which sets a preprocessor definition used by the internal logger [CMakeLists.txt:49]().

Sources: [CMakeLists.txt:105-158](), [CMakeLists.txt:49-60]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/allgather_test_cpp.cu](test/allgather_test_cpp.cu)
- [test/allgather_test_host_offloading.cu](test/allgather_test_host_offloading.cu)
- [test/deploy/perf_ndmv4.jsonl](test/deploy/perf_ndmv4.jsonl)
- [test/mp_unit/bootstrap_tests.cc](test/mp_unit/bootstrap_tests.cc)
- [test/mp_unit/communicator_tests.cu](test/mp_unit/communicator_tests.cu)
- [test/mp_unit/ib_tests.cu](test/mp_unit/ib_tests.cu)
- [test/mp_unit/memory_channel_tests.cu](test/mp_unit/memory_channel_tests.cu)
- [test/mp_unit/mp_unit_tests.cc](test/mp_unit/mp_unit_tests.cc)
- [test/mp_unit/mp_unit_tests.hpp](test/mp_unit/mp_unit_tests.hpp)
- [test/mp_unit/port_channel_tests.cu](test/mp_unit/port_channel_tests.cu)
- [test/mscclpp-test/CMakeLists.txt](test/mscclpp-test/CMakeLists.txt)
- [test/mscclpp-test/allgather_test.cu](test/mscclpp-test/allgather_test.cu)
- [test/mscclpp-test/allreduce_test.cu](test/mscclpp-test/allreduce_test.cu)
- [test/mscclpp-test/alltoall_test.cu](test/mscclpp-test/alltoall_test.cu)
- [test/mscclpp-test/check_perf_result.py](test/mscclpp-test/check_perf_result.py)
- [test/mscclpp-test/common.cc](test/mscclpp-test/common.cc)
- [test/mscclpp-test/common.hpp](test/mscclpp-test/common.hpp)
- [test/mscclpp-test/sendrecv_test.cu](test/mscclpp-test/sendrecv_test.cu)
- [test/unit/CMakeLists.txt](test/unit/CMakeLists.txt)
- [test/unit/compile_tests.cu](test/unit/compile_tests.cu)
- [test/unit/core_tests.cc](test/unit/core_tests.cc)
- [test/unit/gpu_utils_tests.cc](test/unit/gpu_utils_tests.cc)
- [test/unit/utils_internal_tests.cc](test/unit/utils_internal_tests.cc)
- [test/unit/utils_tests.cc](test/unit/utils_tests.cc)

</details>



The testing infrastructure provides a comprehensive framework for performance benchmarking, correctness validation, and regression testing of MSCCL++ collective communication operations. This system includes base test classes, collective operation implementations, multi-process unit tests, and performance baselining tools.

## Test Framework Architecture

The testing infrastructure is built around a modular architecture with base classes that define common interfaces and utilities for all collective operation tests.

### Base Test Framework

The `BaseTestEngine` [test/mscclpp-test/common.hpp:81-139]() serves as the main orchestrator, managing buffer allocation, connection setup, and the benchmarking loop. It interacts with `BaseTestColl` [test/mscclpp-test/common.hpp:50-79](), which defines the specific collective operation being tested.

```mermaid
classDiagram
    class BaseTestEngine {
        +TestArgs args_
        +string name_
        +shared_ptr~BaseTestColl~ coll_
        +shared_ptr~Communicator~ comm_
        +shared_ptr~BaseProxyService~ chanService_
        +cudaStream_t stream_
        +allocateBuffer()*
        +setupConnections()*
        +bootstrap()
        +setupTest()
        +runTest()
        +benchTime()
        +checkData()
    }
    
    class BaseTestColl {
        +size_t sendCount_
        +size_t recvCount_
        +int worldSize_
        +int kernelNum_
        +setupCollTest()*
        +runColl()*
        +initData()*
        +getBw()*
        +getKernelRestrictions()*
    }
    
    class TestArgs {
        +size_t minBytes
        +size_t maxBytes
        +int totalRanks
        +int rank
        +int kernelNum
    }
    
    class KernelRestriction {
        +int kernelNum
        +string kernelName
        +bool compatibleWithMultiNodes
        +int alignedBytes
    }
    
    BaseTestEngine --> BaseTestColl : "uses"
    BaseTestEngine --> TestArgs : "configured_with"
    BaseTestColl --> KernelRestriction : "validates_with"
```

**Test Framework Core Components**

Sources: [test/mscclpp-test/common.hpp:27-142](), [test/mscclpp-test/common.cc:187-364]()

### Multi-Process Unit Tests

Beyond benchmarks, MSCCL++ employs a multi-process unit testing framework defined in `mp_unit_tests.hpp` [test/mp_unit/mp_unit_tests.hpp:1-199](). This framework uses a `MultiProcessTestEnv` [test/mp_unit/mp_unit_tests.hpp:25-38]() to synchronize state across multiple ranks using MPI or a custom bootstrap.

| Test Class | Purpose | File |
|------------|---------|------|
| `BootstrapTest` | Validates `TcpBootstrap` barrier and AllGather. | [test/mp_unit/mp_unit_tests.hpp:51-63]() |
| `IbPeerToPeerTest` | Tests raw InfiniBand QP operations (Write, Atomic). | [test/mp_unit/mp_unit_tests.hpp:74-95]() |
| `CommunicatorTest` | Validates `Communicator` memory registration and mesh connectivity. | [test/mp_unit/mp_unit_tests.hpp:121-135]() |
| `PortChannelOneToOneTest` | Tests `ProxyService` and `PortChannel` ping-pong. | [test/mp_unit/mp_unit_tests.hpp:142-164]() |

Sources: [test/mp_unit/mp_unit_tests.hpp:4-199](), [test/mp_unit/communicator_tests.cu:11-42]()

## Test Execution Flow

The testing infrastructure follows a structured execution flow that handles initialization, benchmarking, and validation.

### Performance Benchmarking Logic

The framework uses CUDA graphs to minimize host-side overhead during benchmarking. The `benchTime()` function [test/mscclpp-test/common.cc:202-227]() captures the collective operation kernels and replays them multiple times.

```mermaid
flowchart TD
    StartBench["benchTime()"] --> CreateGraph["cudaStreamBeginCapture()"]
    CreateGraph --> CaptureOps["Capture BaseTestColl::runColl()<br/>for 'iters' iterations"]
    CaptureOps --> EndCapture["cudaStreamEndCapture()"]
    EndCapture --> InstantiateGraph["cudaGraphInstantiate()"]
    
    InstantiateGraph --> Barrier["MPI_Barrier()"]
    Barrier --> StartTimer["mscclpp::Timer reset"]
    StartTimer --> LaunchLoop["cudaGraphLaunch()<br/>'cudaGraphLaunches' times"]
    LaunchLoop --> Sync["cudaStreamSynchronize()"]
    Sync --> CalcTime["Calculate avg time per iteration"]
    CalcTime --> AllReduce["MPI_Allreduce(MPI_SUM) for avg across ranks"]
```

**Performance Measurement Flow**

Sources: [test/mscclpp-test/common.cc:202-227](), [test/mscclpp-test/common.cc:93-114]()

## Connection and Communication Setup

Tests utilize the `setupMeshConnections` utility [test/mscclpp-test/common.cc:366-528]() to establish the underlying transport layer between ranks.

### Connection Setup Architecture

The framework supports multiple transport configurations via `mscclpp::Transport` [test/mscclpp-test/common.cc:29-31]().

```mermaid
graph TB
    subgraph "Transport Entities"
        CudaIpc["mscclpp::Transport::CudaIpc"]
        IB["mscclpp::Transport::IB0-7"]
        Ethernet["mscclpp::Transport::Ethernet"]
    end
    
    subgraph "Setup Functions"
        S1["CommunicatorTestBase::connectMesh()"]
        S2["PortChannelOneToOneTest::setupMeshConnections()"]
    end
    
    subgraph "Code Components"
        Comm["mscclpp::Communicator"]
        RegMem["mscclpp::RegisteredMemory"]
        Proxy["mscclpp::ProxyService"]
    end
    
    S1 --> Comm
    S2 --> Proxy
    Comm --> CudaIpc
    Comm --> IB
    Proxy --> RegMem
```

**Natural Language to Code Entity Space: Connection Setup**

Sources: [test/mp_unit/communicator_tests.cu:46-70](), [test/mp_unit/port_channel_tests.cu:19-77](), [test/mscclpp-test/common.cc:366-528]()

## Collective Operation Tests

The framework includes comprehensive tests for all major collective operations with multiple kernel variants.

### AllGather Test Implementation

The `AllGatherTestColl` implements multiple kernel variants, such as `allgather0` [test/mscclpp-test/allgather_test.cu:31-51]() (port-based) and `localAllGatherMem` [test/mscclpp-test/allgather_test.cu:83-126]() (memory-based).

| Kernel | Implementation Detail | Source |
|--------|-----------------------|--------|
| `allgather0` | Uses `PortChannel::putWithSignal` for all-to-all pattern. | [test/mscclpp-test/allgather_test.cu:31-51]() |
| `allgather1` | Local ring-based AllGather. | [test/mscclpp-test/allgather_test.cu:128-137]() |
| `allgather3` | Host-offloading variant using `ProxyTrigger`. | [test/allgather_test_host_offloading.cu:36-50]() |

### AllReduce Test Implementation

The `AllReduceTestColl` [test/mscclpp-test/allreduce_test.cu:1108-1285]() tests variants of the AllReduce algorithm, including `localReduceScatter` [test/mscclpp-test/allreduce_test.cu:82-139]() which uses `DeviceHandle<mscclpp::PortChannel>` to coordinate data reduction across ranks.

```mermaid
sequenceDiagram
    participant GPU as "GPU Kernel"
    participant Port as "PortChannelDeviceHandle"
    participant Mem as "MemoryChannelDeviceHandle"
    
    GPU->>Port: putWithSignal(dstOffset, srcOffset, size)
    GPU->>Port: wait()
    Note over GPU: Perform vectorSum() reduction
    GPU->>Mem: signal()
    GPU->>Mem: wait()
```

**AllReduce Interaction Pattern**

Sources: [test/mscclpp-test/allreduce_test.cu:97-139](), [test/mscclpp-test/allreduce_test.cu:154-165]()

## Host Offloading Infrastructure

A specialized test `allgather_test_host_offloading.cu` [test/allgather_test_host_offloading.cu:1-210]() demonstrates the `Proxy` and `Fifo` system.

1.  **Triggering**: The GPU kernel pushes a `ProxyTrigger` to a `FifoDeviceHandle` [test/allgather_test_host_offloading.cu:42-45]().
2.  **Handling**: The `MyProxyService` on the host runs a `handleTrigger` callback [test/allgather_test_host_offloading.cu:135-155]().
3.  **Execution**: The host executes `connections_[nghr].write()` and signals `deviceSemaphores` to notify the GPU that data is ready [test/allgather_test_host_offloading.cu:141-146]().

Sources: [test/allgather_test_host_offloading.cu:36-50](), [test/allgather_test_host_offloading.cu:135-155]()

## Build and Execution

The test suite is integrated into the CMake build system [test/mscclpp-test/CMakeLists.txt:10-18]().

### Command Line Configuration

The `common.cc` file parses arguments to control the test parameters [test/mscclpp-test/common.cc:538-627]():
- `-m, --minbytes`: Minimum data size [test/mscclpp-test/common.cc:56-91]().
- `-k, --kernel_num`: Selects specific algorithm variant [test/mscclpp-test/common.cc:52]().
- `-c, --check`: Enables data validation [test/mscclpp-test/common.cc:47]().

Sources: [test/mscclpp-test/common.cc:43-54](), [test/mscclpp-test/common.cc:538-627]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure-pipelines/integration-test.yml](.azure-pipelines/integration-test.yml)
- [.azure-pipelines/multi-nodes-test.yml](.azure-pipelines/multi-nodes-test.yml)
- [.azure-pipelines/ut.yml](.azure-pipelines/ut.yml)
- [.clang-format](.clang-format)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/mscclpp-lang.yml](.github/workflows/mscclpp-lang.yml)
- [python/mscclpp/_core/comm.py](python/mscclpp/_core/comm.py)
- [test/deploy/deploy.sh](test/deploy/deploy.sh)
- [test/deploy/run_tests.sh](test/deploy/run_tests.sh)

</details>



The CI/CD pipeline for MSCCL++ provides comprehensive automated testing and validation across multiple GPU architectures, CUDA versions, and deployment scenarios. This system ensures code quality through unit tests, integration tests, multi-node validation, and security analysis across NVIDIA A100/H100 and AMD ROCm hardware platforms.

For information about the build system configuration, see [Build System](#9.1). For details about the testing framework implementation, see [Testing Infrastructure](#9.2).

## Pipeline Architecture Overview

The CI/CD system consists of multiple complementary pipelines that validate different aspects of the codebase:

```mermaid
graph TB
    subgraph "Trigger Sources"
        PUSH["Push to main/release/*"]
        PR["Pull Request"]
        SCHEDULE["Scheduled (CodeQL)"]
        MANUAL["Manual Trigger"]
    end
    
    subgraph "Azure Pipelines"
        UT["Unit Tests Pipeline"]
        IT["Integration Tests Pipeline"]
        MNT["Multi-Node Tests Pipeline"]
    end
    
    subgraph "GitHub Actions"
        CODEQL["CodeQL Security Analysis"]
        LINT["Linting (cpplint/pylint)"]
        LANG["MSCCLPPLang Diff"]
    end
    
    subgraph "Hardware Pools"
        A100["msccl-ci (A100)"]
        H100["msccl-ci-h100 (H100)"]
        MI300["msccl-ci-mi300x (MI300X)"]
        MN_POOL["mscclpp-it (Multi-node)"]
    end
    
    subgraph "Container Images"
        CUDA11["ghcr.io/.../cuda11.8"]
        CUDA12["ghcr.io/.../cuda12.9"]
        ROCM62["ghcr.io/.../rocm6.2"]
    end
    
    PUSH --> UT
    PUSH --> IT
    PUSH --> MNT
    PUSH --> CODEQL
    
    PR --> UT
    PR --> IT
    PR --> CODEQL
    PR --> LINT
    PR --> LANG
    
    SCHEDULE --> CODEQL
    MANUAL --> MNT
    
    UT --> A100
    UT --> H100
    UT --> MI300
    IT --> A100
    IT --> H100
    MNT --> MN_POOL
    
    A100 --> CUDA11
    A100 --> CUDA12
    H100 --> CUDA12
    MI300 --> ROCM62
    MN_POOL --> CUDA11
    MN_POOL --> CUDA12
```

Sources: [.azure-pipelines/ut.yml:1-151](), [.azure-pipelines/integration-test.yml:1-69](), [.azure-pipelines/multi-nodes-test.yml:1-96](), [.github/workflows/codeql-analysis.yml:1-117](), [.github/workflows/lint.yml:1-57](), [.github/workflows/mscclpp-lang.yml:1-50]()

## Azure Pipelines Infrastructure

### Unit Test Pipeline

The unit test pipeline (`ut.yml`) provides comprehensive validation across hardware platforms and CUDA versions, including specific jobs for ROCm and environments without InfiniBand:

| Job | Hardware | CUDA/ROCm Versions | Timeout | Special Features |
|-----|----------|--------------------|---------|------------------|
| `UnitTestA100` | A100 | 11.8, 12.9 | 40 min | Standard unit tests |
| `UnitTestWithNpKitA100` | A100 | 11.8, 12.9 | 30 min | NPKit profiling |
| `UnitTestH100` | H100 | 12.9 | 40 min | H100-specific tests |
| `UnitTestWithNpKitH100` | H100 | 12.9 | 30 min | NPKit profiling |
| `UnitTestNoIBEnv` | H100 | 12.9 | 60 min | Tests without IB network |
| `UnitTestMI300X` | MI300X | ROCm 6.2 | 40 min | ROCm/HIP validation |

Sources: [.azure-pipelines/ut.yml:30-151]()

### Integration Test Pipeline

The integration test pipeline validates end-to-end functionality with performance baseline validation:

```mermaid
graph LR
    subgraph "Integration Test Jobs"
        ITA100["IntegrationTestA100"]
        ITH100["IntegrationTestH100"]
    end
    
    subgraph "Test Matrix"
        CUDA11_A100["CUDA 11.8 + A100"]
        CUDA12_A100["CUDA 12.9 + A100"]
        CUDA12_H100["CUDA 12.9 + H100"]
    end
    
    subgraph "Template Execution"
        TEMPLATE["templates/integration-test.yml"]
        PERF_CHECK["Performance Validation"]
    end
    
    ITA100 --> CUDA11_A100
    ITA100 --> CUDA12_A100
    ITH100 --> CUDA12_H100
    
    CUDA11_A100 --> TEMPLATE
    CUDA12_A100 --> TEMPLATE
    CUDA12_H100 --> TEMPLATE
    
    TEMPLATE --> PERF_CHECK
```

The H100 pipeline includes performance baseline validation using `test/deploy/perf_ndmv5.jsonl` [ .azure-pipelines/integration-test.yml:67-68 ]().

Sources: [.azure-pipelines/integration-test.yml:28-69]()

### Multi-Node Test Pipeline

Multi-node testing validates distributed communication patterns across multiple physical nodes. It is triggered manually or on main branch pushes, but excluded from standard PRs [ .azure-pipelines/multi-nodes-test.yml:14-15 ]().

```mermaid
flowchart TD
    START["Multi-Node Pipeline Trigger"] --> MATRIX["CUDA Version Matrix"]
    MATRIX --> HOST_CONFIG["Add HostEntry to /etc/hosts"]
    HOST_CONFIG --> DEPLOY["templates/deploy.yml"]
    
    DEPLOY --> TEST_PHASE["Remote Task Execution"]
    
    subgraph "Remote Tasks (run_tests.sh)"
        MSCCLPP_TEST["mscclpp-test (Perf)"]
        MP_UT["mp-ut (Multi-Process Unit Tests)"]
        PY_TESTS["pytests (Python validation)"]
        PY_BENCH["py-benchmark (Python Perf)"]
    end
    
    TEST_PHASE --> MSCCLPP_TEST
    TEST_PHASE --> MP_UT
    TEST_PHASE --> PY_TESTS
    TEST_PHASE --> PY_BENCH
    
    PY_BENCH --> STOP["templates/stop.yml (Deallocate VMSS)"]
```

The pipeline uses `run-remote-task.yml` templates to execute the `test/deploy/run_tests.sh` script on the primary node (e.g., `mscclit-000000`) using `mpirun` across the cluster [ .azure-pipelines/multi-nodes-test.yml:59-90 ]().

Sources: [.azure-pipelines/multi-nodes-test.yml:18-96]()

## Container-Based Testing Infrastructure

### Container Image Strategy

The testing infrastructure relies on pre-built container images hosted on GitHub Container Registry (GHCR):

| Image Pattern | Usage | CUDA/ROCm Version |
|---------------|-------|-------------------|
| `ghcr.io/microsoft/mscclpp/mscclpp:base-dev-cuda11.8` | CUDA 11.8 testing | 11.8 |
| `ghcr.io/microsoft/mscclpp/mscclpp:base-dev-cuda12.9` | CUDA 12.9 testing | 12.9 |
| `ghcr.io/microsoft/mscclpp/mscclpp:base-dev-rocm6.2` | ROCm testing | 6.2 |

Sources: [.azure-pipelines/ut.yml:38-139](), [.azure-pipelines/integration-test.yml:34-55]()

### Container Deployment Process

The `test/deploy/deploy.sh` script coordinates the deployment of source code and Docker containers across the test cluster:

1.  **SSH Setup**: Configures SSH keys and waits for nodes to become reachable [ test/deploy/deploy.sh:21-32 ]().
2.  **Code Sync**: Uses `parallel-scp` to copy the source repository to `/tmp/mscclpp` on all nodes [ test/deploy/deploy.sh:35-36 ]().
3.  **Docker Pull**: Ensures the latest `CONTAINERIMAGE` is present on all nodes [ test/deploy/deploy.sh:43-44 ]().
4.  **Docker Run**: Launches containers with specific flags:
    *   **NVIDIA**: `--gpus=all` [ test/deploy/deploy.sh:46 ]().
    *   **ROCm**: `--device=/dev/kfd --device=/dev/dri --group-add=video` [ test/deploy/deploy.sh:48 ]().
    *   **Networking**: `--net=host --ipc=host` for RDMA and IPC performance [ test/deploy/deploy.sh:52-59 ]().
5.  **Setup**: Executes `test/deploy/setup.sh` inside the containers to prepare the environment [ test/deploy/deploy.sh:61-62 ]().

Sources: [test/deploy/deploy.sh:1-64]()

## Test Execution Framework

### run_tests.sh Orchestration

The `run_tests.sh` script is the entry point for remote execution, wrapping `mpirun` calls for different test suites:

| Function | Test Name | Description |
|----------|-----------|-------------|
| `run_mscclpp_test()` | `mscclpp-test` | Runs performance benchmarks for AllReduce, AllGather, and AllToAll with performance check against baseline [ test/deploy/run_tests.sh:4-49 ](). |
| `run_mp_ut()` | `mp-ut` | Executes `mp_unit_tests` binary at different scales (np=2 and np=16) [ test/deploy/run_tests.sh:51-62 ](). |
| `run_pytests()` | `pytests` | Runs Python-based tests via `pytest.sh` [ test/deploy/run_tests.sh:64-70 ](). |
| `run_py_benchmark()` | `py-benchmark` | Runs `allreduce_bench.py` with full NCCL environment configuration [ test/deploy/run_tests.sh:72-81 ](). |

### MPI Configuration

MPI execution uses specific flags to ensure low-latency communication and proper resource binding:
*   `--bind-to numa`: Ensures processes are bound to the correct NUMA node for GPU affinity [ test/deploy/run_tests.sh:7 ]().
*   `-x MSCCLPP_DEBUG=WARN`: Sets library logging level [ test/deploy/run_tests.sh:8 ]().
*   `-npernode 8`: Distributes 8 processes per node (one per GPU on standard NDv4/v5 nodes) [ test/deploy/run_tests.sh:9 ]().

Sources: [test/deploy/run_tests.sh:1-110]()

## GitHub Actions Workflows

### CodeQL Analysis

The CodeQL workflow performs static analysis for both C++ and Python across CUDA and ROCm build configurations [ .github/workflows/codeql-analysis.yml:42-88 ](). It uses `MSCCLPP_BYPASS_GPU_CHECK=ON` to allow compilation on standard GitHub runners without physical GPUs [ .github/workflows/codeql-analysis.yml:65 ]().

### Linting and Quality Control

*   **cpplint**: Runs Google-style linting for C++ code via `tools/lint.sh cpp dry` [ .github/workflows/lint.yml:22 ]().
*   **pylint**: Uses `black` to check Python formatting [ .github/workflows/lint.yml:40 ]().
*   **spelling**: Uses `misspell` to check for common English typos in the codebase [ .github/workflows/lint.yml:56 ]().

### MSCCLPPLang Validation

The `mscclpp-lang.yml` workflow ensures that changes to the MSCCL++ DSL or compiler do not cause regressions in generated output. It installs the current PR's version of the library and compares generated outputs against a known baseline [ .github/workflows/mscclpp-lang.yml:28-50 ]().

Sources: [.github/workflows/codeql-analysis.yml:1-117](), [.github/workflows/lint.yml:1-57](), [.github/workflows/mscclpp-lang.yml:1-50]()

---

# Page: Environment and Configuration

# Environment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure-pipelines/templates/deploy.yml](.azure-pipelines/templates/deploy.yml)
- [.azure-pipelines/templates/ut-npkit.yml](.azure-pipelines/templates/ut-npkit.yml)
- [include/mscclpp/env.hpp](include/mscclpp/env.hpp)
- [include/mscclpp/errors.hpp](include/mscclpp/errors.hpp)
- [include/mscclpp/npkit/npkit.hpp](include/mscclpp/npkit/npkit.hpp)
- [test/deploy/setup.sh](test/deploy/setup.sh)
- [test/unit/errors_tests.cc](test/unit/errors_tests.cc)
- [tools/npkit/build_and_run_npkit.sh](tools/npkit/build_and_run_npkit.sh)
- [tools/npkit/npkit_trace_generator.py](tools/npkit/npkit_trace_generator.py)

</details>



This document covers MSCCL++'s environment variable system, configuration management, and profiling instrumentation. The environment system provides centralized configuration control for debugging, transport selection, execution plans, and performance tuning across all MSCCL++ components.

For information about the broader communication infrastructure that these environment variables configure, see [Core Communication Infrastructure](#2). For details about execution plans referenced by some environment variables, see [Execution System](#5).

## Environment System Architecture

MSCCL++ uses a singleton `Env` class to manage all environment variables, providing a centralized configuration system that's accessible throughout the codebase via the `env()` function [include/mscclpp/env.hpp:16-20]().

TITILE: Environment Configuration Flow
```mermaid
graph TB
    subgraph "Environment Variable Sources"
        SHELL["Shell Environment<br/>'export MSCCLPP_DEBUG=INFO'"]
        LAUNCHER["MPI/SLURM Launcher<br/>'mpirun -x MSCCLPP_*'"]
        SCRIPT["Setup Scripts<br/>'setup.sh'"]
    end
    
    subgraph "Environment Processing"
        ENV_CLASS["mscclpp::Env class<br/>Constructor reads vars"]
        ENV_SINGLETON["mscclpp::env() function<br/>Returns shared_ptr&lt;Env&gt;"]
    end
    
    subgraph "Configuration Categories"
        DEBUG_CONFIG["Debug & Logging<br/>'MSCCLPP_LOG_LEVEL'"]
        TRANSPORT_CONFIG["Transport Selection<br/>'MSCCLPP_IBV_MODE'"]
        NPKIT_CONFIG["Profiling<br/>'MSCCLPP_NPKIT_DUMP_DIR'"]
        NCCL_CONFIG["NCCL Fallback<br/>'MSCCLPP_NCCL_LIB_PATH'"]
    end
    
    subgraph "Consumer Components"
        BOOTSTRAP["TcpBootstrap<br/>Socket configuration"]
        IB_CONN["IbConnection<br/>HCA selection"]
        NPKIT_CORE["NpKit::Init<br/>Trace activation"]
        NCCL_COMPAT["NCCL Compatibility<br/>Fallback logic"]
    end
    
    SHELL --> ENV_CLASS
    LAUNCHER --> ENV_CLASS
    SCRIPT --> ENV_CLASS
    
    ENV_CLASS --> ENV_SINGLETON
    
    ENV_SINGLETON --> DEBUG_CONFIG
    ENV_SINGLETON --> TRANSPORT_CONFIG
    ENV_SINGLETON --> NPKIT_CONFIG
    ENV_SINGLETON --> NCCL_CONFIG
    
    DEBUG_CONFIG --> BOOTSTRAP
    TRANSPORT_CONFIG --> IB_CONN
    NPKIT_CONFIG --> NPKIT_CORE
    NCCL_CONFIG --> NCCL_COMPAT
```
Sources: [include/mscclpp/env.hpp:10-117](), [test/deploy/setup.sh:34-38]()

## Configuration Categories

### Debug and Logging
MSCCL++ provides a sophisticated logging system controlled by environment variables. It distinguishes between "Debug" (legacy/internal) and "Log" (modern/structured) systems.

*   **`MSCCLPP_LOG_LEVEL`**: Sets the minimum severity to log (DEBUG, INFO, WARN, ERROR) [include/mscclpp/env.hpp:35-37]().
*   **`MSCCLPP_LOG_SUBSYS`**: Filters logs by subsystem (ENV, GPU, NET, CONN, EXEC, NCCL, ALL). Supports inversion using the `^` prefix [include/mscclpp/env.hpp:39-43]().
*   **`MSCCLPP_DEBUG`**: Legacy flag for controlling internal debug output (VERSION, WARN, INFO, ABORT, TRACE) [include/mscclpp/env.hpp:22-23]().

### Transport and Network
Variables in this category tune how MSCCL++ interacts with hardware:
*   **`MSCCLPP_IBV_MODE`**: Selects the IB stack implementation, such as `host` (RDMA atomics) or `host-no-atomic` [include/mscclpp/env.hpp:57-61]().
*   **`MSCCLPP_HCA_DEVICES`**: Manually specifies which InfiniBand HCA devices to use per GPU [include/mscclpp/env.hpp:48-51]().
*   **`MSCCLPP_SOCKET_IFNAME`**: Forces the `TcpBootstrap` to use a specific network interface [include/mscclpp/env.hpp:72-74]().

### NCCL Compatibility and Fallback
When running through the NCCL compatibility layer, MSCCL++ can fallback to a standard NCCL/RCCL library for unsupported operations.
*   **`MSCCLPP_NCCL_LIB_PATH`**: Path to the fallback library [include/mscclpp/env.hpp:92-94]().
*   **`MSCCLPP_FORCE_NCCL_FALLBACK_OPERATION`**: Comma-separated list of operations (e.g., `allreduce`, `broadcast`) to always run via the fallback library [include/mscclpp/env.hpp:96-99]().

For details, see [Environment Variables and Logging](#10.1).

## NpKit Profiling and Instrumentation
NpKit is a fine-grained profiling toolkit integrated into MSCCL++. It allows for high-fidelity event collection on both CPU and GPU with minimal overhead.

*   **Event Collection**: Enabled by setting `MSCCLPP_NPKIT_DUMP_DIR` [include/mscclpp/env.hpp:83-85]().
*   **Instrumentation**: Events are collected using `NpKit::CollectGpuEventShm` on the device [include/mscclpp/npkit/npkit.hpp:44-56]() and `NpKit::CollectCpuEvent` on the host [include/mscclpp/npkit/npkit.hpp:73]().
*   **Trace Generation**: A Python utility `npkit_trace_generator.py` converts raw binary dumps into Chrome Tracing JSON format [tools/npkit/npkit_trace_generator.py:11-159]().

TITLE: NpKit Data Flow and Code Entities
```mermaid
graph LR
    subgraph "Device Space (GPU)"
        KERNEL["GPU Kernel<br/>(Execution)"]
        NP_SHM["NpKitEventCollectContext<br/>(Shared Memory)"]
        NP_GPU_BUF["gpu_event_buffers_<br/>(Global Memory)"]
    end

    subgraph "Host Space (CPU)"
        NP_CPU_BUF["cpu_event_buffers_<br/>(Host Memory)"]
        NP_DUMP["NpKit::Dump()<br/>(File System)"]
    end

    subgraph "Post-Processing"
        PY_GEN["npkit_trace_generator.py"]
        JSON["npkit_event_trace.json"]
    end

    KERNEL -- "CollectGpuEventShm" --> NP_SHM
    NP_SHM -- "StoreGpuEventShm" --> NP_GPU_BUF
    NP_GPU_BUF -- "cudaMemcpy" --> NP_DUMP
    NP_CPU_BUF -- "fwrite" --> NP_DUMP
    NP_DUMP -- "Raw Binary" --> PY_GEN
    PY_GEN -- "JSON Trace" --> JSON
```
Sources: [include/mscclpp/npkit/npkit.hpp:29-101](), [tools/npkit/npkit_trace_generator.py:103-159]()

For details, see [NpKit Profiling and Instrumentation](#10.2).

## Error Handling
MSCCL++ uses a structured error system defined in `mscclpp::ErrorCode` [include/mscclpp/errors.hpp:12-20](). This includes specific exception classes for different layers:
*   `SysError`: For system call failures [include/mscclpp/errors.hpp:69-73]().
*   `CudaError` / `CuError`: For CUDA runtime and driver errors [include/mscclpp/errors.hpp:76-87]().
*   `IbError`: For InfiniBand verbs failures [include/mscclpp/errors.hpp:89-94]().

Sources: [include/mscclpp/errors.hpp:1-98](), [test/unit/errors_tests.cc:11-34]()

---

# Page: Environment Variables and Logging

# Environment Variables and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/env.hpp](include/mscclpp/env.hpp)
- [include/mscclpp/errors.hpp](include/mscclpp/errors.hpp)
- [test/unit/errors_tests.cc](test/unit/errors_tests.cc)

</details>



MSCCL++ provides a robust configuration and diagnostic infrastructure through environment variables and a centralized logging system. This system allows developers to control transport selection, debug internal state, and manage compatibility layers without recompiling the library.

## Configuration System (env.hpp)

The MSCCL++ configuration is managed by the `mscclpp::Env` class [include/mscclpp/env.hpp:20-117](). This class follows a singleton-like pattern where a global instance is accessed via the `mscclpp::env()` function [include/mscclpp/env.hpp:16-16](). Upon the first call to `env()`, the constructor reads all relevant environment variables and caches them as `const` members for thread-safe access throughout the library's lifecycle [include/mscclpp/env.hpp:18-20]().

### Environment Variable Reference

The following table details the primary environment variables supported by MSCCL++:

| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `MSCCLPP_DEBUG` | String | Unset | Debug flag level: `VERSION`, `WARN`, `INFO`, `ABORT`, or `TRACE`. [include/mscclpp/env.hpp:22-23]() |
| `MSCCLPP_DEBUG_SUBSYS` | String | Unset | Comma-separated subsystems for debug logging (e.g., `INIT,COLL,P2P`). Supports `^` prefix for inversion. [include/mscclpp/env.hpp:25-30]() |
| `MSCCLPP_LOG_LEVEL` | String | `ERROR` | Log severity: `DEBUG`, `INFO`, `WARN`, or `ERROR`. [include/mscclpp/env.hpp:35-37]() |
| `MSCCLPP_LOG_SUBSYS` | String | `ALL` | Subsystems for general logging: `ENV`, `GPU`, `NET`, `CONN`, `EXEC`, `NCCL`. [include/mscclpp/env.hpp:39-43]() |
| `MSCCLPP_HCA_DEVICES` | String | Auto | Comma-separated list of InfiniBand HCA devices (e.g., `mlx5_0,mlx5_1`). [include/mscclpp/env.hpp:48-51]() |
| `MSCCLPP_IBV_MODE` | String | `host` | IB stack mode: `host` (RDMA atomics) or `host-no-atomic` (write-with-immediate). [include/mscclpp/env.hpp:57-61]() |
| `MSCCLPP_CACHE_DIR` | String | `~/.cache/mscclpp` | Directory for caching execution plans and temporary files. [include/mscclpp/env.hpp:79-81]() |
| `MSCCLPP_NPKIT_DUMP_DIR`| String | Unset | Directory to dump NPKIT traces; setting this enables NPKIT. [include/mscclpp/env.hpp:83-85]() |
| `MSCCLPP_FORCE_DISABLE_NVLS`| Bool | `false` | Disables NVLink Switch support when set to `true`. [include/mscclpp/env.hpp:109-111]() |

### Data Flow for Environment Configuration

The following diagram illustrates how the `Env` class bridges environment variables to the rest of the MSCCL++ system.

**Environment Variable Resolution Flow**
```mermaid
graph TD
    subgraph "OS_Environment"
        ENV_VARS["Environment Variables (MSCCLPP_*)"]
    end

    subgraph "mscclpp::Env_Entity_Space"
        Env_Class["class Env"]
        Env_Func["env() function"]
        Env_Constructor["Env::Env()"]
    end

    subgraph "Consumer_Subsystems"
        Transport["Transport Layers (IB/NVLS)"]
        Executor["Execution System"]
        NCCL_Layer["NCCL Compatibility Layer"]
    end

    ENV_VARS -->|"Read via getenv()"| Env_Constructor
    Env_Func -->|"Instantiates (once)"| Env_Constructor
    Env_Constructor -->|"Populates members"| Env_Class
    
    Env_Class -->|"hcaDevices"| Transport
    Env_Class -->|"cacheDir"| Executor
    Env_Class -->|"ncclSharedLibPath"| NCCL_Layer
```
**Sources:** [include/mscclpp/env.hpp:12-117]()

## Logging and Debugging Infrastructure

MSCCL++ utilizes a dual-layered logging approach: a high-level logger for general operational status and a granular debug logger for deep-system inspection.

### Logging Control
General logging is controlled via `MSCCLPP_LOG_LEVEL` and `MSCCLPP_LOG_SUBSYS`. 
- **Subsystem Filtering**: Users can enable specific subsystems or use the `^` character to exclude them (e.g., `^NET,CONN` enables everything except Network and Connection logs) [include/mscclpp/env.hpp:41-42]().
- **File Output**: Logs can be redirected from `stderr` to a file using `MSCCLPP_LOG_FILE` [include/mscclpp/env.hpp:45-46]().

### Debug Output
The `MSCCLPP_DEBUG` and `MSCCLPP_DEBUG_SUBSYS` variables provide more verbose output than standard logging, specifically targeting developers. 
- **Subsystems**: Includes low-level components like `SHM` (Shared Memory), `GRAPH` (CUDA Graphs), `TUNING`, and `ALLOC` [include/mscclpp/env.hpp:28-29]().
- **Output**: Managed similarly to logging, with `MSCCLPP_DEBUG_FILE` providing a target for debug-specific output [include/mscclpp/env.hpp:32-33]().

## Error Handling

MSCCL++ implements a hierarchical error system defined in `mscclpp/errors.hpp`. All exceptions derive from `mscclpp::BaseError` [include/mscclpp/errors.hpp:29-58]().

### Error Categories
The library uses `mscclpp::ErrorCode` to categorize failures:
- `SystemError`: General OS-level failures [include/mscclpp/errors.hpp:13-13]().
- `InternalError`: Logic failures within MSCCL++ [include/mscclpp/errors.hpp:14-14]().
- `ExecutorError`: Failures specifically within the execution plan engine [include/mscclpp/errors.hpp:19-19]().
- `InvalidUsage`: API contract violations [include/mscclpp/errors.hpp:16-16]().

### Specialized Error Classes
To provide better context, MSCCL++ uses specialized subclasses that capture underlying library error codes:
- `SysError`: Captures `errno` from system calls [include/mscclpp/errors.hpp:69-73]().
- `CudaError` / `CuError`: Captures CUDA Runtime and Driver API errors [include/mscclpp/errors.hpp:76-87]().
- `IbError`: Captures errors from the `ibverbs` library [include/mscclpp/errors.hpp:89-93]().

**Error Hierarchy and Reporting**
```mermaid
classDiagram
    class std_runtime_error {
        <<external>>
    }
    class BaseError {
        -string message_
        -int errorCode_
        +getErrorCode() int
        +what() char*
    }
    class Error {
        +getErrorCode() ErrorCode
    }
    class SysError {
        +int errno
    }
    class CudaError {
        +int cudaError_t
    }
    class IbError {
        +int ibv_errno
    }

    std_runtime_error <|-- BaseError
    BaseError <|-- Error
    BaseError <|-- SysError
    BaseError <|-- CudaError
    BaseError <|-- IbError

    style BaseError font-weight:bold
```
**Sources:** [include/mscclpp/errors.hpp:12-95](), [test/unit/errors_tests.cc:11-34]()

## Compatibility and Fallback Controls

The `Env` system also manages how MSCCL++ interacts with legacy NCCL installations and hardware-specific features:

1.  **NCCL Fallback**: `MSCCLPP_NCCL_LIB_PATH` allows the library to load a standard NCCL/RCCL shared library as a backup [include/mscclpp/env.hpp:92-94]().
2.  **Force Fallback**: `MSCCLPP_FORCE_NCCL_FALLBACK_OPERATION` allows developers to force specific collectives (e.g., `allreduce`, `allgather`) to use the fallback NCCL implementation for debugging or performance comparison [include/mscclpp/env.hpp:96-99]().
3.  **Symmetric Memory**: `MSCCLPP_NCCL_SYMMETRIC_MEMORY` informs the library if it can optimize by caching memory handles across all ranks, assuming identical allocation patterns [include/mscclpp/env.hpp:101-107]().

**Sources:**
- `include/mscclpp/env.hpp`
- `include/mscclpp/errors.hpp`
- `test/unit/errors_tests.cc`

---

# Page: NpKit Profiling and Instrumentation

# NpKit Profiling and Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure-pipelines/templates/deploy.yml](.azure-pipelines/templates/deploy.yml)
- [.azure-pipelines/templates/ut-npkit.yml](.azure-pipelines/templates/ut-npkit.yml)
- [include/mscclpp/npkit/npkit.hpp](include/mscclpp/npkit/npkit.hpp)
- [include/mscclpp/npkit/npkit_event.hpp](include/mscclpp/npkit/npkit_event.hpp)
- [python/mscclpp/__main__.py](python/mscclpp/__main__.py)
- [python/mscclpp/language/channel.py](python/mscclpp/language/channel.py)
- [python/mscclpp/language/internal/operations.py](python/mscclpp/language/internal/operations.py)
- [python/mscclpp/language/internal/types.py](python/mscclpp/language/internal/types.py)
- [python/mscclpp/language/tests/single_node/allgather_pkt_rppkt.py](python/mscclpp/language/tests/single_node/allgather_pkt_rppkt.py)
- [python/mscclpp/language/tests/unit_tests/reduce_copy_packet_test.py](python/mscclpp/language/tests/unit_tests/reduce_copy_packet_test.py)
- [python/mscclpp/language/tests/unit_tests/reduce_copy_send_packet_test.py](python/mscclpp/language/tests/unit_tests/reduce_copy_send_packet_test.py)
- [test/deploy/setup.sh](test/deploy/setup.sh)
- [tools/npkit/build_and_run_npkit.sh](tools/npkit/build_and_run_npkit.sh)
- [tools/npkit/npkit_trace_generator.py](tools/npkit/npkit_trace_generator.py)

</details>



NpKit is a specialized profiling toolkit integrated into MSCCL++ designed to collect high-fidelity event data from both GPU and CPU execution contexts. It enables performance analysis by capturing fine-grained timestamps for communication primitives, kernel execution, and proxy operations, which are then transformed into standardized JSON traces compatible with the Chrome Trace Viewer (`about:tracing`).

## Overview and Purpose

The primary goal of NpKit is to provide visibility into the asynchronous execution model of MSCCL++. By instrumenting the code with event collection points, developers can analyze:
*   **Kernel Execution Time:** Precise entry and exit points for collective kernels like AllReduce [include/mscclpp/npkit/npkit_event.hpp:40-41]().
*   **Communication Latency:** Time spent in transport-specific operations such as CUDA IPC or InfiniBand writes [include/mscclpp/npkit/npkit_event.hpp:12-24]().
*   **Executor Operations:** Detailed breakdown of `ExecutionPlan` steps, including signals, waits, and packet-based transfers [tools/npkit/npkit_trace_generator.py:13-42]().
*   **CPU-GPU Synchronization:** Correlation of events across different clock domains using specialized sync events [include/mscclpp/npkit/npkit.hpp:9-10]().

### Data Flow and Trace Generation

The NpKit workflow involves three main stages: collection, dumping, and generation.

1.  **Collection:** Events are stored in pre-allocated buffers on the GPU (`UniqueGpuPtr`) and CPU (`unique_ptr[]`) [include/mscclpp/npkit/npkit.hpp:86-87]().
2.  **Dumping:** Upon calling `NpKit::Dump()`, these buffers are written to binary files in a specified directory [include/mscclpp/npkit/npkit.hpp:37]().
3.  **Generation:** The `npkit_trace_generator.py` script parses these binary files, scales timestamps based on hardware clock frequencies, and outputs a `npkit_event_trace.json` file [tools/npkit/npkit_trace_generator.py:103-159]().

```mermaid
graph TD
    subgraph "Execution Space"
        A["GPU Kernel/Executor"] -- "CollectGpuEventShm" --> B["GPU Event Buffers"]
        C["Proxy/CPU Thread"] -- "CollectCpuEvent" --> D["CPU Event Buffers"]
    end

    subgraph "Persistence"
        B -- "NpKit::Dump()" --> E["Binary Files (gpu_events_rank_X)"]
        D -- "NpKit::Dump()" --> F["Binary Files (cpu_events_rank_X)"]
    end

    subgraph "Post-Processing"
        G["npkit_trace_generator.py"]
        E --> G
        F --> G
        H["npkit_event.hpp (Header)"] --> G
        G --> I["npkit_event_trace.json"]
    end

    I -- "Visualization" --> J["Chrome Trace Viewer"]
```
Sources: [include/mscclpp/npkit/npkit.hpp:29-101](), [tools/npkit/npkit_trace_generator.py:103-162](), [.azure-pipelines/templates/ut-npkit.yml:24-27]()

## Event Collection Implementation

### GPU Event Collection
GPU events are collected using shared memory (SHM) for low-latency recording during kernel execution. The `CollectGpuEventShm` function records event types, sizes, and 64-bit timestamps into a temporary SHM buffer [include/mscclpp/npkit/npkit.hpp:44-56](). Subsequently, `StoreGpuEventShm` flushes these events to a global memory buffer using `int4` vectorized writes for maximum throughput [include/mscclpp/npkit/npkit.hpp:58-71]().

### CPU Event Collection
CPU events are captured via `NpKit::CollectCpuEvent`, which stores data in a `cpu_event_buffers_` array [include/mscclpp/npkit/npkit.hpp:73-87](). A dedicated thread, `CpuTimestampUpdateThread`, is used to maintain synchronization between the CPU and GPU time domains [include/mscclpp/npkit/npkit.hpp:78-99]().

### Clock Synchronization
To provide a unified timeline, NpKit uses synchronization events:
*   `NPKIT_EVENT_TIME_SYNC_GPU`: Captures the GPU hardware clock [include/mscclpp/npkit/npkit_event.hpp:9]().
*   `NPKIT_EVENT_TIME_SYNC_CPU`: Captures the CPU system clock [include/mscclpp/npkit/npkit_event.hpp:10]().

The trace generator uses these sync points to calculate the `cpu_clock_scale` and `gpu_clock_scale`, ensuring that events from different ranks and devices align correctly [tools/npkit/npkit_trace_generator.py:71-82]().

Sources: [include/mscclpp/npkit/npkit.hpp:44-71](), [include/mscclpp/npkit/npkit_event.hpp:7-11](), [tools/npkit/npkit_trace_generator.py:116-124]()

## System Architecture and Code Entities

The following diagram bridges the profiling concepts to the specific code entities implementing them.

```mermaid
classDiagram
    class NpKit {
        +Init(int rank)
        +Dump(string dump_dir)
        +Shutdown()
        +CollectGpuEventShm()
        +CollectCpuEvent()
        -gpu_event_buffers_
        -cpu_event_buffers_
    }
    
    class NpKitEvent {
        +uint8_t type
        +uint32_t size
        +uint32_t rsvd
        +uint64_t timestamp
    }

    class NpKitEventCollectContext {
        +NpKitEvent* event_buffer
        +uint64_t event_buffer_head
    }

    NpKit "1" *-- "many" NpKitEvent : stores
    NpKit "1" *-- "many" NpKitEventCollectContext : manages
    NpKitEventCollectContext --> NpKitEvent : points to
```
Sources: [include/mscclpp/npkit/npkit.hpp:29-101](), [include/mscclpp/npkit/npkit_struct.hpp:1-15]() (referenced via [include/mscclpp/npkit/npkit.hpp:10]())

## Integration and Usage

### Enabling NpKit in Build
NpKit is disabled by default to avoid performance overhead. It is enabled during compilation using the `NPKIT=1` flag or via CMake arguments:
*   **CMake Flag:** `-DMSCCLPP_NPKIT_FLAGS="-DENABLE_NPKIT ..."` [.azure-pipelines/templates/ut-npkit.yml:16]()
*   **Makefile:** `make NPKIT=1` [tools/npkit/build_and_run_npkit.sh:11]()

### Runtime Configuration
The dump directory is controlled by the `MSCCLPP_NPKIT_DUMP_DIR` environment variable [.azure-pipelines/templates/ut-npkit.yml:25]().

### CI Pipeline Integration
The MSCCL++ CI pipeline includes a dedicated NpKit validation step (`ut-npkit.yml`). It performs the following:
1.  Deploys a test environment with NpKit enabled [.azure-pipelines/templates/ut-npkit.yml:11-17]().
2.  Runs multi-process unit tests (e.g., `ExecutorTest.TwoNodesAllreduce`) [.azure-pipelines/templates/ut-npkit.yml:26]().
3.  Generates the trace file using `npkit_trace_generator.py` [.azure-pipelines/templates/ut-npkit.yml:27]().
4.  Verifies the presence of specific events like `NPKIT_EVENT_EXECUTOR_INIT_ENTRY` and `NPKIT_EVENT_EXECUTOR_WAIT_ENTRY` to ensure instrumentation is working [.azure-pipelines/templates/ut-npkit.yml:28-31]().

Sources: [.azure-pipelines/templates/ut-npkit.yml:1-58](), [tools/npkit/build_and_run_npkit.sh:1-23]()

## Instrumentation Points

The toolkit defines specific event IDs for various library components in `npkit_event.hpp`.

| Component | Event Type Range | Description |
| :--- | :--- | :--- |
| **Transport** | `0x3` - `0x18` | Covers CUDA IPC, IB, and Ethernet write/flush/sync entries and exits. |
| **Executor** | `0x19` - `0x1A` | Initialization of the execution system. |
| **Kernels** | `0x1B` - `0x1C` | AllReduce kernel execution duration. |
| **Executor Ops**| `0x1D` - `0x39` | Individual operations within a plan (Put, Signal, Wait, etc.). |

Sources: [include/mscclpp/npkit/npkit_event.hpp:12-45](), [tools/npkit/npkit_trace_generator.py:13-42]()

---

# Page: GPU Resource Management

# GPU Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/gpu.hpp](include/mscclpp/gpu.hpp)
- [include/mscclpp/gpu_data_types.hpp](include/mscclpp/gpu_data_types.hpp)
- [include/mscclpp/gpu_utils.hpp](include/mscclpp/gpu_utils.hpp)
- [python/mscclpp/utils.py](python/mscclpp/utils.py)
- [src/core/executor/execution_kernel.cu](src/core/executor/execution_kernel.cu)
- [src/core/include/execution_kernel.hpp](src/core/include/execution_kernel.hpp)
- [src/ext/collectives/allreduce/allreduce_packet.cu](src/ext/collectives/allreduce/allreduce_packet.cu)
- [src/ext/collectives/include/allreduce/common.hpp](src/ext/collectives/include/allreduce/common.hpp)
- [src/ext/nccl/datatype_conversion.hpp](src/ext/nccl/datatype_conversion.hpp)
- [test/torch/memory_report.py](test/torch/memory_report.py)

</details>



This document covers GPU memory allocation, stream management, and cross-platform GPU utilities that form the foundation of MSCCL++'s device resource management. This includes RAII-based memory allocation, stream pooling, NVLS physical memory support, and cross-platform abstractions for CUDA and ROCm (HIP). For transport-specific memory registration, see [Memory Registration and Management](#2.3). For device-side synchronization primitives, see [Device Synchronization Primitives](#4.2).

## Memory Allocation Architecture

MSCCL++ provides a comprehensive memory allocation system with automatic resource management, cross-platform support, and specialized allocation types for different use cases.

### Memory Allocation Types and RAII Wrappers

The allocation system uses template functions that combine allocation with automatic cleanup via smart pointers and custom deleters.

| Function Template | Purpose | Deleter Type |
|------------------|---------|-------------|
| `gpuCallocShared<T>()` | GPU memory with shared ownership | `GpuDeleter<T>` |
| `gpuCallocUnique<T>()` | GPU memory with unique ownership | `GpuDeleter<T>` |
| `gpuCallocHostShared<T>()` | Host-pinned memory with shared ownership | `GpuHostDeleter<T>` |
| `gpuCallocPhysicalShared<T>()` | NVLS-compatible physical memory | `GpuPhysicalDeleter<T>` |

The implementation provides low-level allocation functions in the `mscclpp::detail` namespace, such as `gpuCalloc` [include/mscclpp/gpu_utils.hpp:149](), `gpuCallocHost` [include/mscclpp/gpu_utils.hpp:150](), and `gpuCallocPhysical` [include/mscclpp/gpu_utils.hpp:156]().

### GpuBuffer Memory Management

The `GpuBuffer<T>` class [include/mscclpp/gpu_utils.hpp:300]() acts as a high-level wrapper that automatically selects the optimal allocation strategy based on the hardware environment.

```mermaid
graph LR
    subgraph "GpuBuffer Selection Logic"
        CTOR["GpuBuffer[T](nelems)"]
        CHECK_NVLS["isNvlsSupported()"]
        NVLS_ALLOC["gpuCallocPhysicalShared"]
        UNCACHED_CHECK["#ifdef MSCCLPP_DEVICE_HIP"]
        UNCACHED_ALLOC["gpuCallocUncachedShared"]
        REGULAR_ALLOC["gpuCallocShared"]
    end
    
    subgraph "Internal Code Entities"
        PHYS_ALLOC_FUNC["mscclpp::detail::gpuCallocPhysical"]
        UNCACHED_ALLOC_FUNC["mscclpp::detail::gpuCallocUncached"]
        STD_ALLOC_FUNC["mscclpp::detail::gpuCalloc"]
    end
    
    CTOR --> CHECK_NVLS
    CHECK_NVLS -->|"True"| NVLS_ALLOC
    CHECK_NVLS -->|"False"| UNCACHED_CHECK
    UNCACHED_CHECK -->|"HIP"| UNCACHED_ALLOC
    UNCACHED_CHECK -->|"CUDA"| REGULAR_ALLOC
    
    NVLS_ALLOC -.-> PHYS_ALLOC_FUNC
    UNCACHED_ALLOC -.-> UNCACHED_ALLOC_FUNC
    REGULAR_ALLOC -.-> STD_ALLOC_FUNC
```

Sources: [include/mscclpp/gpu_utils.hpp:300-356](), [src/gpu_utils.cc:214-233]()

## Stream Management System

MSCCL++ implements a pooled stream management system to efficiently reuse GPU streams across operations, avoiding the overhead of frequent `cudaStreamCreate` and `cudaStreamDestroy` calls.

### Stream Pool Architecture

The `GpuStreamPool` [include/mscclpp/gpu_utils.hpp:124]() manages a collection of `CudaStreamWithFlags` [include/mscclpp/gpu_utils.hpp:65](). It provides `GpuStream` [include/mscclpp/gpu_utils.hpp:100]() objects which are non-owning handles that return the underlying stream to the pool upon destruction.

```mermaid
graph TB
    subgraph "mscclpp::GpuStreamPool"
        STREAMS_MAP["streams_: unordered_map[int, vector[shared_ptr[CudaStreamWithFlags]]]"]
        GET_STREAM["getStream()"]
    end
    
    subgraph "Stream Lifecycle"
        RET_VAL["GpuStream Handle"]
        POOL_REF["pool_: shared_ptr[GpuStreamPool]"]
        STREAM_REF["stream_: shared_ptr[CudaStreamWithFlags]"]
        DTOR["~GpuStream()"]
    end
    
    GET_STREAM --> RET_VAL
    RET_VAL --> POOL_REF
    RET_VAL --> STREAM_REF
    DTOR -->|"Returns to"| STREAMS_MAP
```

All streams in the pool are created with the `cudaStreamNonBlocking` flag [include/mscclpp/gpu_utils.hpp:130](). For details on stream usage, see [GPU Memory Allocation and Utilities](#11.1).

Sources: [include/mscclpp/gpu_utils.hpp:65-142](), [src/gpu_utils.cc:31-74]()

## Cross-Platform GPU Abstractions

MSCCL++ provides a unified API across CUDA and ROCm (HIP) platforms through a header-only abstraction layer in `gpu.hpp`.

### Platform Abstraction Layer

The abstraction maps HIP functions and types to CUDA equivalents when `MSCCLPP_DEVICE_HIP` is defined [include/mscclpp/gpu.hpp:9]().

| Unified MSCCL++ Type/Macro | CUDA Implementation | HIP Implementation |
|---------------------------|---------------------|--------------------|
| `cudaStream_t`            | `cudaStream_t`      | `hipStream_t`      |
| `cudaMalloc(...)`         | `cudaMalloc`        | `hipMalloc`        |
| `cuMemCreate(...)`        | `cuMemCreate`       | `hipMemCreate`     |
| `cudaError_t`             | `cudaError_t`       | `hipError_t`       |

This allows the core logic of MSCCL++ to remain platform-agnostic while supporting both NVIDIA and AMD GPUs.

Sources: [include/mscclpp/gpu.hpp:9-130](), [include/mscclpp/gpu_data_types.hpp:9-65]()

## NVLS Physical Memory Support

NVLS (NVLink Switch) requires specialized memory allocation for multicast operations, utilizing the CUDA low-level virtual memory management API.

### NVLS Memory Allocation Flow

The system determines NVLS compatibility via `isNvlsSupported()` [src/gpu_utils.cc:106](), which checks for environment overrides like `MSCCLPP_FORCE_DISABLE_NVLS` [src/gpu_utils.cc:111]() and queries `CU_DEVICE_ATTRIBUTE_MULTICAST_SUPPORTED` [src/gpu_utils.cc:116]().

Physical memory handles are managed using either `CU_MEM_HANDLE_TYPE_FABRIC` or `CU_MEM_HANDLE_TYPE_POSIX_FILE_DESCRIPTOR` [src/gpu_utils.cc:124-138](). The allocation granularity is calculated using `cuMulticastGetGranularity` [src/gpu_utils.cc:144]().

Sources: [src/gpu_utils.cc:106-198](), [include/mscclpp/gpu_utils.hpp:154-163]()

## Error Handling and Utilities

MSCCL++ provides robust error handling macros and synchronization guards for GPU operations.

- **`MSCCLPP_CUDATHROW(cmd)`**: Throws `mscclpp::CudaError` if a CUDA Runtime API call fails [include/mscclpp/gpu_utils.hpp:17]().
- **`MSCCLPP_CUTHROW(cmd)`**: Throws `mscclpp::CuError` if a CUDA Driver API call fails [include/mscclpp/gpu_utils.hpp:28]().
- **`AvoidCudaGraphCaptureGuard`**: A RAII guard that sets the stream capture mode to `cudaStreamCaptureModeRelaxed` to prevent certain operations from being captured into CUDA/HIP graphs [include/mscclpp/gpu_utils.hpp:41]().
- **`CudaDeviceGuard`**: Ensures the correct GPU device is set and restored during scoped operations [include/mscclpp/gpu_utils.hpp:53]().

For details on NUMA-aware host memory management, see [NUMA and Platform Utilities](#11.2).

Sources: [include/mscclpp/gpu_utils.hpp:15-62](), [src/gpu_utils.cc:10-29]()

---

# Page: GPU Memory Allocation and Utilities

# GPU Memory Allocation and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/gpu.hpp](include/mscclpp/gpu.hpp)
- [include/mscclpp/gpu_data_types.hpp](include/mscclpp/gpu_data_types.hpp)
- [include/mscclpp/gpu_utils.hpp](include/mscclpp/gpu_utils.hpp)
- [python/mscclpp/utils.py](python/mscclpp/utils.py)
- [src/core/executor/execution_kernel.cu](src/core/executor/execution_kernel.cu)
- [src/core/include/execution_kernel.hpp](src/core/include/execution_kernel.hpp)
- [src/ext/collectives/allreduce/allreduce_packet.cu](src/ext/collectives/allreduce/allreduce_packet.cu)
- [src/ext/collectives/include/allreduce/common.hpp](src/ext/collectives/include/allreduce/common.hpp)
- [src/ext/nccl/datatype_conversion.hpp](src/ext/nccl/datatype_conversion.hpp)
- [test/torch/memory_report.py](test/torch/memory_report.py)

</details>



MSCCL++ provides a cross-platform abstraction layer for GPU resource management, ensuring that collective communication primitives can operate seamlessly on both NVIDIA (CUDA) and AMD (ROCm/HIP) hardware. This system encompasses memory allocation, stream management, event synchronization, and data type abstractions.

## Cross-Platform GPU Abstraction (gpu.hpp)

The library uses `include/mscclpp/gpu.hpp` to provide a unified interface for CUDA and HIP. When `MSCCLPP_DEVICE_HIP` is defined, the header maps standard CUDA symbols to their HIP equivalents using `using` aliases and preprocessor macros [include/mscclpp/gpu.hpp:9-130]().

### Key Type Aliases and Mappings

| CUDA Entity | HIP Equivalent (under MSCCLPP_DEVICE_HIP) | Role |
| :--- | :--- | :--- |
| `cudaStream_t` | `hipStream_t` | Command queue for GPU operations |
| `cudaError_t` | `hipError_t` | Error reporting type |
| `cudaEvent_t` | `hipEvent_t` | Synchronization marker |
| `CUdeviceptr` | `hipDeviceptr_t` | Driver-level memory pointer |
| `cudaMemcpyKind` | `hipMemcpyKind` | Direction of memory transfer |

The header also wraps functional calls like `cudaMalloc` to `hipMalloc` and `cudaStreamSynchronize` to `hipStreamSynchronize` [include/mscclpp/gpu.hpp:90-101]().

**Sources:** [include/mscclpp/gpu.hpp:9-130](), [include/mscclpp/gpu.hpp:132-136]()

---

## GPU Resource Management Utilities

MSCCL++ implements several RAII guards and management classes in `include/mscclpp/gpu_utils.hpp` to simplify GPU programming and prevent resource leaks.

### Error Handling
Two primary macros are used to enforce error checking:
*   `MSCCLPP_CUDATHROW(cmd)`: Executes a CUDA/HIP runtime command and throws `mscclpp::CudaError` on failure [include/mscclpp/gpu_utils.hpp:17-24]().
*   `MSCCLPP_CUTHROW(cmd)`: Executes a CUDA/HIP driver command and throws `mscclpp::CuError` on failure [include/mscclpp/gpu_utils.hpp:28-35]().

### RAII Guards
*   **`CudaDeviceGuard`**: Captures the current GPU device ID on construction and restores it on destruction, ensuring that scoped operations do not permanently alter the global device state [include/mscclpp/gpu_utils.hpp:53-62]().
*   **`AvoidCudaGraphCaptureGuard`**: Temporarily sets the stream capture mode to `relaxed` to prevent specific operations from being recorded into a CUDA Graph [include/mscclpp/gpu_utils.hpp:41-50]().

### Stream and Pool Management
The library provides a managed stream system to reduce the overhead of creating and destroying GPU streams:
*   **`CudaStreamWithFlags`**: A wrapper that manages the lifecycle of a `cudaStream_t` [include/mscclpp/gpu_utils.hpp:65-93]().
*   **`GpuStreamPool`**: A singleton pool that provides non-blocking streams for temporal use, categorized by device ID [include/mscclpp/gpu_utils.hpp:124-138]().
*   **`GpuStream`**: A lightweight object obtained from the pool. Upon destruction, it automatically returns the underlying stream to the `GpuStreamPool` rather than destroying it [include/mscclpp/gpu_utils.hpp:100-120]().

**Sources:** [include/mscclpp/gpu_utils.hpp:17-142]()

---

## GPU Data Types and Vectorization

MSCCL++ defines a robust set of data types and vectorization primitives to optimize memory throughput during collective operations.

### Supported Data Types
The `DataType` enum supports standard and specialized AI data formats [include/mscclpp/gpu_data_types.hpp:70-79]():
*   `INT32`, `UINT32`, `UINT8`
*   `FLOAT16`, `FLOAT32`, `BFLOAT16`
*   `FLOAT8_E4M3`, `FLOAT8_E5M2` (with cross-platform aliases for NVIDIA `__nv_fp8` and AMD `__hip_fp8` [include/mscclpp/gpu_data_types.hpp:19-65]())

### Vectorization Infrastructure
To maximize bandwidth, MSCCL++ uses `VectorType<T, N>` to group elements into 4-byte, 8-byte, or 16-byte words.

### Entity Relationship: Data Types to Vector Storage
This diagram shows how high-level data types are mapped to low-level GPU vector registers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        DT["DataType Enum"]
        VEC["Vectorized Operation"]
    end

    subgraph "Code Entity Space (include/mscclpp/gpu_data_types.hpp)"
        MS_DT["mscclpp::DataType"]
        VT["VectorType<T, N>"]
        VTH["VectorTypeHelper"]
        VTI["VectorTypeImpl"]
        WORDS["Words<Bytes>"]
        
        MS_DT -->|specifies| VT
        VT --> VTH
        VTH --> VTI
        VTI --> WORDS
        WORDS -->|storage| W["uint32_t w[N]"]
    end
```

**Sources:** [include/mscclpp/gpu_data_types.hpp:15-183]()

---

## Memory Allocation and Movement

The library provides internal utilities in the `mscclpp::detail` namespace for low-level memory operations.

### Allocation Functions
*   **`gpuCalloc`**: Allocates zero-initialized device memory [include/mscclpp/gpu_utils.hpp:149]().
*   **`gpuCallocHost`**: Allocates pinned host memory [include/mscclpp/gpu_utils.hpp:150]().
*   **`gpuCallocPhysical`**: (CUDA Only) Allocates physical memory handles for NVLS (NVLink Switch) support [include/mscclpp/gpu_utils.hpp:156]().

### Data Flow: Memory Allocation and Usage
The following diagram illustrates the flow from a request for memory to its usage in a communication kernel.

```mermaid
sequenceDiagram
    participant User as User Code
    participant Utils as gpu_utils.hpp
    participant GPU as GPU Driver (CUDA/HIP)
    participant Kernel as execution_kernel.hpp

    User->>Utils: gpuCalloc(bytes)
    Utils->>GPU: cudaMalloc / hipMalloc
    GPU-->>Utils: ptr
    Utils-->>User: ptr
    
    User->>Kernel: launchKernel(..., ptr, ...)
    Note over Kernel: executeDeviceFunction
    Kernel->>Kernel: getBuffer(ptr, bufferType)
    Note over Kernel: mscclpp::copy() or multimemLoadReduce()
```

### Specialized Memory Access
*   **`setReadWriteMemoryAccess`**: Configures memory permissions for driver-level handles [include/mscclpp/gpu_utils.hpp:146]().
*   **`gpuIdFromAddress`**: Retrieves the ordinal of the GPU that owns a specific memory pointer [include/mscclpp/gpu_utils.hpp:147]().

**Sources:** [include/mscclpp/gpu_utils.hpp:144-168](), [src/core/include/execution_kernel.hpp:45-56]()

---

## Device-Side Execution Utilities

Within GPU kernels, MSCCL++ provides optimized functions for data manipulation and synchronization.

### Buffer Resolution
The `getBuffer` function is used inside kernels to resolve pointers based on the `BufferType` (INPUT, OUTPUT, or SCRATCH) and the `scratchOffset` [src/core/include/execution_kernel.hpp:45-56]().

### Packet-Based Communication
For low-latency transfers, MSCCL++ utilizes "Packets" (e.g., `LLPacket`, `LL8Packet`, `LL16Packet`). These are used in kernels like `allreducePacket` to perform data movement with integrated flag synchronization [src/ext/collectives/allreduce/allreduce_packet.cu:90-115]().

### NVLS (NVLink Switch) Primitives
On supported NVIDIA hardware, specialized driver-level instructions are used:
*   `multimemLoadReduce`: Atomically loads and reduces data from multiple GPU memories via the NVLink Switch [src/ext/collectives/include/allreduce/common.hpp:57]().
*   `multimemStore`: Stores data to multicast groups [src/ext/collectives/include/allreduce/common.hpp:58]().

**Sources:** [src/core/include/execution_kernel.hpp:25-72](), [src/ext/collectives/include/allreduce/common.hpp:40-70](), [src/ext/collectives/allreduce/allreduce_packet.cu:145-153]()

---

# Page: NUMA and Platform Utilities

# NUMA and Platform Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/errors.hpp](include/mscclpp/errors.hpp)
- [include/mscclpp/utils.hpp](include/mscclpp/utils.hpp)
- [test/unit/errors_tests.cc](test/unit/errors_tests.cc)

</details>



MSCCL++ provides a set of internal utilities and platform-specific helpers designed to manage system resources that impact communication performance. This includes host-level discovery, InfiniBand device mapping, and robust error handling across different system layers (CUDA, IBVerbs, and standard OS calls).

## Host and InfiniBand Discovery

The library includes utilities to identify the execution environment and map hardware resources to communication transports. These utilities ensure that MSCCL++ can correctly identify local vs. remote ranks and select the appropriate InfiniBand verbs devices.

### System Identification
The `getHostName` function retrieves the system's hostname, allowing for truncation via a maximum length or a specific delimiter (e.g., stripping domain info) [include/mscclpp/utils.hpp:23-30](). This is primarily used during the bootstrap phase to determine node boundaries.

### InfiniBand Resource Mapping
MSCCL++ abstracts InfiniBand devices into `Transport` enums. The utility functions provide a bidirectional mapping between these internal enums and the system's `ibverbs` device names:
*   **Device Count**: `getIBDeviceCount()` returns the total number of IB devices available on the host [include/mscclpp/utils.hpp:35]().
*   **Name Lookup**: `getIBDeviceName(Transport ibTransport)` retrieves the string name (e.g., "mlx5_0") associated with a specific transport [include/mscclpp/utils.hpp:41]().
*   **Transport Lookup**: `getIBTransportByDeviceName(const std::string& ibDeviceName)` performs the inverse mapping to identify which transport enum corresponds to a physical device [include/mscclpp/utils.hpp:47]().

### Hardware Mapping Data Flow
The following diagram illustrates how platform utilities bridge the gap between physical hardware and the MSCCL++ transport layer.

**InfiniBand Device Discovery Flow**
```mermaid
graph TD
    subgraph "System Layer"
        A["/sys/class/infiniband"] -- "ibv_get_device_list()" --> B["ibv_device"]
    end

    subgraph "mscclpp::utils"
        B --> C["getIBDeviceCount()"]
        B --> D["getIBDeviceName()"]
        E["ibDeviceName (string)"] -- "Lookup" --> F["getIBTransportByDeviceName()"]
    end

    subgraph "Core Entities"
        F --> G["mscclpp::Transport (IB0...IB7)"]
        D --> H["mscclpp::IbCtx"]
    end
```
Sources: [include/mscclpp/utils.hpp:32-48]()

## Error Handling Infrastructure

MSCCL++ employs a hierarchical error handling system to categorize failures from different subsystems. This allows the library to provide specific diagnostic information whether the error originated in the CUDA driver, the InfiniBand stack, or internal logic.

### Error Hierarchy
The base of all exceptions is `BaseError`, which extends `std::runtime_error` [include/mscclpp/errors.hpp:29-58](). Specialized classes inherit from this to wrap specific error codes:

| Class | Purpose | Source |
| :--- | :--- | :--- |
| `Error` | General MSCCL++ internal or usage errors. | [include/mscclpp/errors.hpp:61-66]() |
| `SysError` | Errors from system calls that set `errno`. | [include/mscclpp/errors.hpp:69-73]() |
| `CudaError` | Failures from the CUDA Runtime API. | [include/mscclpp/errors.hpp:76-80]() |
| `CuError` | Failures from the CUDA Driver API. | [include/mscclpp/errors.hpp:83-87]() |
| `IbError` | Failures from the `libibverbs` library. | [include/mscclpp/errors.hpp:89-94]() |

### Error Codes
Internal errors are categorized by the `ErrorCode` enumeration, which includes states such as `SystemError`, `InternalError`, `Timeout`, and `ExecutorError` [include/mscclpp/errors.hpp:12-20](). These codes are converted to human-readable strings via `errorToString()` for logging and debugging [include/mscclpp/errors.hpp:26]().

**Error Entity Relationship**
```mermaid
classDiagram
    class std_runtime_error {
    }
    class BaseError {
        -int errorCode_
        -string message_
        +getErrorCode() int
        +what() char*
    }
    class Error {
        +getErrorCode() ErrorCode
    }
    class SysError {
    }
    class CudaError {
    }
    class IbError {
    }

    std_runtime_error <|-- BaseError
    BaseError <|-- Error
    BaseError <|-- SysError
    BaseError <|-- CudaError
    BaseError <|-- IbError

    class ErrorCode {
        <<enumeration>>
        SystemError
        InternalError
        RemoteError
        InvalidUsage
        Timeout
        ExecutorError
    }
    Error ..> ErrorCode : uses
```
Sources: [include/mscclpp/errors.hpp:12-94](), [test/unit/errors_tests.cc:11-33]()

## Internal Utilities

### Hash Combination
The library provides a `hashCombine` utility in the `mscclpp::detail` namespace [include/mscclpp/utils.hpp:16-19](). This is used to generate unique seeds for hashing multiple values (such as address ranges or transport identifiers) into a single hash value, following the Boost `hash_combine` pattern.

### Validation and Testing
The robustness of the error handling system is verified through unit tests that ensure error messages correctly reflect the `ErrorCode` and the provided context string [test/unit/errors_tests.cc:11-34](). For example, a `mscclpp::Error` with `ErrorCode::SystemError` must produce a `what()` string formatted as `"message (mscclpp failure: SystemError)"` [test/unit/errors_tests.cc:14-15]().

Sources: [include/mscclpp/utils.hpp:12-21](), [test/unit/errors_tests.cc:1-35]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mscclpp/algorithm.hpp](include/mscclpp/algorithm.hpp)
- [include/mscclpp/concurrency_device.hpp](include/mscclpp/concurrency_device.hpp)
- [include/mscclpp/core.hpp](include/mscclpp/core.hpp)
- [include/mscclpp/device.hpp](include/mscclpp/device.hpp)
- [include/mscclpp/executor.hpp](include/mscclpp/executor.hpp)
- [include/mscclpp/fifo_device.hpp](include/mscclpp/fifo_device.hpp)
- [include/mscclpp/packet_device.hpp](include/mscclpp/packet_device.hpp)
- [include/mscclpp/port_channel_device.hpp](include/mscclpp/port_channel_device.hpp)
- [python/csrc/algorithm.cpp](python/csrc/algorithm.cpp)
- [python/csrc/ext/algorithm_collection_builder_py.cpp](python/csrc/ext/algorithm_collection_builder_py.cpp)
- [python/mscclpp/_core/algorithm.py](python/mscclpp/_core/algorithm.py)
- [python/mscclpp/ext/algorithm_collection_builder.py](python/mscclpp/ext/algorithm_collection_builder.py)
- [python/mscclpp_benchmark/allreduce.cu](python/mscclpp_benchmark/allreduce.cu)
- [python/test/nvls_test.cu](python/test/nvls_test.cu)
- [src/core/algorithm.cc](src/core/algorithm.cc)
- [src/core/env.cpp](src/core/env.cpp)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout MSCCL++. It serves as a technical reference for engineers to map high-level communication concepts to specific code entities and implementations.

## Core Concepts and Infrastructure

### Bootstrap
The initial coordination mechanism used to establish out-of-band communication between participating GPU ranks. It is primarily used for exchanging connection information (like InfiniBand QPs or CUDA IPC handles) before the high-performance data plane is active.
*   **Code Entities**: `mscclpp::Bootstrap` [include/mscclpp/core.hpp:29-106](), `mscclpp::TcpBootstrap` [include/mscclpp/core.hpp:109-197]().
*   **Key Functions**: `initialize()` [include/mscclpp/core.hpp:131-136](), `allGather()` [include/mscclpp/core.hpp:77-84]().

### Proxy and FIFO
A background service (running on the host CPU) that polls a shared-memory FIFO queue for "triggers" sent by the GPU. This mechanism allows the GPU to offload complex or asynchronous tasks (like InfiniBand RDMA operations) to the CPU without blocking the GPU kernel.
*   **Code Entities**: `mscclpp::ProxyTrigger` [include/mscclpp/fifo_device.hpp:33-94](), `mscclpp::FifoDeviceHandle` [include/mscclpp/fifo_device.hpp:100-159]().
*   **Trigger Types**: `TriggerData` (0x1), `TriggerFlag` (0x2), `TriggerSync` (0x4) [include/mscclpp/fifo_device.hpp:18-21]().

### Device Handle
A lightweight, trivially copyable structure that can be passed into a CUDA kernel by value. It contains the device-side pointers and state necessary to perform operations (like `put`, `get`, or `signal`) directly from GPU threads.
*   **Code Entities**: `mscclpp::MemoryChannelDeviceHandle` [python/mscclpp_benchmark/allreduce.cu:127-128](), `mscclpp::PortChannelDeviceHandle` [include/mscclpp/port_channel_device.hpp:123-150]().

---

## Communication Primitives

### Channel
An abstraction representing a communication path between two or more ranks.
*   **MemoryChannel**: Uses direct memory access (CUDA IPC or IB RDMA) to move data. [python/mscclpp_benchmark/allreduce.cu:127-128]()
*   **PortChannel**: Uses the Proxy/FIFO system to offload operations to the host. [include/mscclpp/port_channel_device.hpp:123-150]()
*   **SwitchChannel**: Utilizes NVLink Switch (NVLS) capabilities for hardware-accelerated multicast and reduction. [include/mscclpp/switch_channel_device.hpp:7-13]()

### Semaphore
A synchronization primitive used to coordinate data readiness between ranks.
*   **DeviceSemaphore**: Used for intra-GPU block synchronization. [include/mscclpp/concurrency_device.hpp:97-132]()
*   **Host2DeviceSemaphore**: Allows the host (proxy) to signal the device or vice versa. [include/mscclpp/port_channel_device.hpp:23-23]()

### Packet (LL Protocol)
Low-Latency (LL) communication protocol where data and flags are bundled together to minimize memory round-trips. The receiver polls on the flag embedded within the data packet.
*   **Code Entities**: `mscclpp::LL16Packet` (16 bytes) [include/mscclpp/packet_device.hpp:19-97](), `mscclpp::LL8Packet` (8 bytes) [include/mscclpp/packet_device.hpp:100-159]().

---

## Execution and Algorithms

### Execution Plan
A serialized set of instructions or metadata that defines how a collective operation should be executed. Plans are typically generated by the MSCCL++ DSL compiler.
*   **Code Entities**: `mscclpp::ExecutionPlan` [include/mscclpp/executor.hpp:25-55]().

### Algorithm
A high-level definition of a collective (e.g., AllReduce). MSCCL++ supports two types:
1.  **NativeAlgorithm**: C++/CUDA kernels manually implemented for specific hardware. [include/mscclpp/algorithm.hpp:173-200]()
2.  **DslAlgorithm**: Algorithms defined via the Python DSL and executed via an `ExecutionPlan`. [src/core/algorithm.cc:137-140]()

### Executor
The component responsible for loading an `ExecutionPlan` and launching the corresponding kernels on a CUDA stream.
*   **Code Entities**: `mscclpp::Executor` [include/mscclpp/executor.hpp:58-93]().
*   **Key Functions**: `execute()` [include/mscclpp/executor.hpp:87-88]().

---

## Data Flow and Logic Diagrams

### Trigger and Proxy Data Flow
The following diagram illustrates how a GPU thread communicates a request to the host-side Proxy via the FIFO mechanism.

**GPU to Proxy Communication**
```mermaid
graph TD
    subgraph "GPU Device Space"
        A["Thread Block"] -- "1. push(ProxyTrigger)" --> B["FifoDeviceHandle"]
        B -- "2. atomicStore(trigger)" --> C["GPU-Resident FIFO Buffer"]
    end

    subgraph "Host CPU Space (Proxy)"
        D["Proxy Loop"] -- "3. Poll tail pointer" --> C
        C -- "4. Read TriggerData/Flag" --> D
        D -- "5. Execute IB/RDMA/IPC" --> E["Network/Peer GPU"]
    end

    subgraph "Synchronization"
        D -- "6. Signal Completion" --> F["Semaphore"]
        A -- "7. wait()" --> F
    end
```
*Sources: [include/mscclpp/fifo_device.hpp:100-135](), [include/mscclpp/port_channel_device.hpp:36-46]()*

### Algorithm Execution Logic
This diagram bridges the high-level `Algorithm` interface to the concrete execution entities.

**Algorithm Execution Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Coll["Collective Operation (AllReduce)"]
        Plan["Execution Strategy"]
    end

    subgraph "Code Entity Space"
        Coll --> Alg["mscclpp::Algorithm"]
        Alg -- "is DSL?" --> DslAlg["mscclpp::DslAlgorithm"]
        Alg -- "is Native?" --> NatAlg["mscclpp::NativeAlgorithm"]
        
        DslAlg --> Exec["mscclpp::Executor"]
        Exec --> EP["mscclpp::ExecutionPlan"]
        EP --> Kern["CUDA Kernel (Plan-based)"]
        
        NatAlg --> NKern["mscclpp::NativeAlgorithm::KernelFunc"]
    end
```
*Sources: [include/mscclpp/algorithm.hpp:50-115](), [src/core/algorithm.cc:41-57](), [src/core/algorithm.cc:166-178]()*

---

## Technical Terms Summary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Rank** | A unique integer ID assigned to each process in a communicator. | `mscclpp::Bootstrap::getRank()` [include/mscclpp/core.hpp:39-39]() |
| **UniqueId** | A 128-byte identifier used to bootstrap a connection. | `mscclpp::UniqueId` [include/mscclpp/core.hpp:19-22]() |
| **DeviceSyncer** | A barrier for synchronizing thread blocks within a single GPU kernel. | `mscclpp::DeviceSyncer` [include/mscclpp/concurrency_device.hpp:28-69]() |
| **MemoryId** | A numeric handle used by the Proxy to index into registered memory regions. | `mscclpp::MemoryId` [include/mscclpp/port_channel_device.hpp:18-18]() |
| **Symmetric Memory** | Optimization where memory is allocated at the same virtual address across all ranks. | `execute(..., symmetricMemory)` [include/mscclpp/algorithm.hpp:104-104]() |
| **NVLS** | NVIDIA Virtual Link Switch; hardware for multi-GPU memory fabric. | `mscclpp::SwitchChannelDeviceHandle` [include/mscclpp/switch_channel_device.hpp:7-13]() |
| **TriggerSync** | A specific trigger type that forces a memory flush on the proxy. | `mscclpp::TriggerSync` [include/mscclpp/fifo_device.hpp:21-21]() |

*Sources: [include/mscclpp/core.hpp:19-39](), [include/mscclpp/concurrency_device.hpp:28-69](), [include/mscclpp/fifo_device.hpp:18-21](), [include/mscclpp/port_channel_device.hpp:18-18]()*