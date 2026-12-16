<!-- source: DeepWiki mcp.deepwiki.com · repo ARM-software/ComputeLibrary · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an introduction to the Arm Compute Library (ACL), a collection of low-level machine learning functions optimized for Arm® Cortex®-A, Arm® Neoverse™, and Arm® Mali™ GPU architectures. This document covers the library's purpose, key features, and general architecture. For build instructions, see [Building the Library](#2), and for detailed architecture information, see [Architecture Overview](#1.1).

## Purpose and Scope

The Arm Compute Library is designed to provide highly optimized implementations of common machine learning operations on Arm processors. It serves as a foundation for machine learning frameworks and applications targeting Arm-based devices, from embedded systems to high-performance computing platforms.

Sources: [README.md:12-17]()

## Key Components

The library is organized into three primary components:

```mermaid
flowchart TD
    ACL["Arm Compute Library"]
    ACL --> Core["Core Library (arm_compute)"]
    ACL --> Runtime["Runtime System"]
    ACL --> Graph["Graph API (arm_compute_graph)"]
    
    Core --> NEON["NEON Kernels"]
    Core --> SVE["SVE Kernels (arm_compute_sve)"]
    Core --> SVE2["SVE2 Kernels (arm_compute_sve2)"]
    Core --> Generic["Generic CPU Kernels"]
    Core --> GPU["OpenCL Kernels"]
    
    Runtime --> Scheduler["Scheduler System"]
    Runtime --> MemoryMgmt["Memory Management"]
    Runtime --> TensorMgmt["Tensor Management"]
    
    Graph --> Nodes["Layer Nodes"]
    Graph --> Execution["Graph Execution"]
    Graph --> Optimization["Graph Optimization"]
```

**Diagram: Main Components of the Arm Compute Library**

Sources: [README.md:12-17]()

### Core Library

The Core Library (`arm_compute`) contains the fundamental computational kernels that implement machine learning operations. These kernels are optimized for different Arm architectures:

- NEON-optimized kernels for Arm Cortex-A processors
- SVE-optimized kernels for Arm Neoverse processors
- SVE2-optimized kernels for newer Arm architectures
- Generic CPU implementations for fallback
- OpenCL kernels for Arm Mali GPUs

For more details on the Core Library components, see [Core Library Components](#3).

### Runtime System

The Runtime provides infrastructure for:
- Scheduling operations for execution
- Memory management for tensors
- Execution threading and synchronization

For more details on the Runtime system, see [Runtime](#5).

### Graph API

The Graph API (`arm_compute_graph`) provides a higher-level interface for constructing and executing neural network graphs. It handles:
- Network topology management
- Automatic memory management
- Execution optimization

For more details on the Graph API, see [Graph API](#6).

## Execution Flow

The following diagram illustrates how operations flow from the API level down to optimized hardware execution:

```mermaid
flowchart TD
    subgraph "API Level"
        DirectAPI["Direct C++ API\n(Functions, NEFunctions, CLFunctions)"]
        GraphAPI["Graph API\n(Graph, INode)"]
    end
    
    subgraph "Operator Level"
        Operators["Operators\n(NEConvolutionLayer, CLConvolutionLayer, etc.)"]
    end
    
    subgraph "Kernel Level"
        CPUKernels["CPU Kernels\n(NEGEMMAssemblyDispatch, etc.)"]
        GPUKernels["GPU Kernels\n(CLGEMMMatrixMultiplyKernel, etc.)"]
    end
    
    subgraph "Hardware Level"
        NEON["Arm NEON"]
        SVE["Arm SVE/SVE2"]
        Mali["Arm Mali GPU"]
    end
    
    DirectAPI --> Operators
    GraphAPI --> Operators
    
    Operators --> CPUKernels
    Operators --> GPUKernels
    
    CPUKernels --> NEON
    CPUKernels --> SVE
    GPUKernels --> Mali
```

**Diagram: Execution Flow from API to Hardware**

Sources: [README.md:12-29]()

## Key Features

The Arm Compute Library provides:

| Feature | Description |
|---------|-------------|
| Optimized Kernels | Over 100 machine learning functions optimized for CPU and GPU |
| Multiple Convolution Methods | GEMM, Winograd, FFT, Direct and indirect-GEMM approaches |
| Data Type Support | FP32, FP16, INT8, UINT8, BFLOAT16 |
| Micro-architecture Optimizations | Architecture-specific tuning for key ML primitives |
| Configurable Build | Highly configurable options for lightweight integration |
| Advanced Optimizations | Kernel fusion, fast math, and GPU texture utilization |
| Tuning Capabilities | Device and workload specific tuning via OpenCL tuner and GEMM heuristics |

Sources: [README.md:19-28]()

## Supported Hardware

### CPUs
- Arm® Cortex®-A processor family using Arm® Neon™ technology
- Arm® Neoverse™ processor family
- Arm® Cortex®-R processor family with Armv8-R AArch64 architecture
- Arm® Cortex®-X1 processor
- x86 (with reduced performance)

### GPUs
- Arm® Mali™-G processor family
- Arm® Mali™-T processor family

For detailed information on supported hardware, see [Supported Hardware](#1.2).

Sources: [README.md:73-86]()

## Supported Systems

The library supports multiple operating systems:

- Android™
- Bare Metal
- Linux®
- OpenBSD®
- macOS®
- Tizen™
- QNX® (Experimental)

Sources: [README.md:90-97]()

## Data Management

Tensors are the primary data structures in the library, handling:

```mermaid
flowchart LR
    subgraph "Memory Management"
        TensorAlloc["TensorAllocator"]
        MemMgr["Memory Manager"]
    end
    
    subgraph "Tensor Interface"
        ITensor["ITensor Interface"]
        Tensor["Tensor"]
        SubTensor["SubTensor"]
        TensorInfo["TensorInfo\n(shape, data type, layout)"]
    end
    
    subgraph "Function Execution"
        IFunction["IFunction"]
        NEFunction["NEFunction"]
        CLFunction["CLFunction"]
    end
    
    ITensor --> Tensor
    ITensor --> SubTensor
    Tensor --> TensorInfo
    Tensor --> TensorAlloc
    TensorAlloc --> MemMgr
    
    IFunction --> ITensor
    NEFunction --> ITensor
    CLFunction --> ITensor
```

**Diagram: Tensor System and Data Management**

Sources: [README.md:12-29]()

## Licensing and Contributions

The Arm Compute Library is open source software available under a permissive MIT license. Contributions to the project are accepted under the same license. For information on how to contribute, see [this guide](#).

Sources: [README.md:136-137]()

## Related Resources

The library includes examples, benchmarks, and validation tools to help users understand and effectively utilize the library's capabilities. For more information on using these resources, see [Using the Library](#7).

Sources: [README.md:101-106]()

---

