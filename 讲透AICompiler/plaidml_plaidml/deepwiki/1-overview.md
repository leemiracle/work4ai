<!-- source: DeepWiki mcp.deepwiki.com · repo plaidml/plaidml · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plaidml/__init__.py](plaidml/__init__.py)
- [plaidml/plaidml_setup.py](plaidml/plaidml_setup.py)

</details>



PlaidML is an advanced and portable tensor compiler designed to enable deep learning on diverse hardware platforms, including laptops, embedded devices, and systems where the available computing hardware lacks traditional deep learning support. This page provides a high-level introduction to PlaidML's architecture, components, and purpose.

For details about specific components, see [Architecture](#2) and [Core Components](#2.1). For information about the compilation process, see [Compiler Pipeline](#2.2).

## What is PlaidML?

PlaidML serves as a bridging layer that sits underneath common machine learning frameworks, enabling them to target hardware that might otherwise be unsupported. It achieves this through a sophisticated compilation pipeline that translates high-level operations into optimized code for various hardware targets.

The project currently focuses on x86 CPUs with AVX2/AVX512 support, with particular emphasis on performance optimization through advanced compiler techniques.

```mermaid
flowchart TB
    subgraph "Machine Learning Frameworks"
        Keras["Keras"]
        ONNX["ONNX"]
        nGraph["nGraph/OpenVINO"]
    end

    subgraph "PlaidML"
        EDSL["Embedded DSL (EDSL)"]
        Compiler["PlaidML Compiler"]
        Runtime["Execution Engine"]
    end

    subgraph "Hardware Targets"
        x86["Intel/AMD CPUs (AVX2/AVX512)"]
    end

    Keras --> EDSL
    ONNX --> EDSL
    nGraph --> EDSL
    
    EDSL --> Compiler
    Compiler --> Runtime
    Runtime --> x86
```

Sources: [README.md:47-65]()

## Core Components

PlaidML consists of three main components:

1. **Embedded Domain-Specific Language (EDSL)**: A C++/Python embedded language that improves programmability and serves as the entry point for machine learning operations.

2. **Compiler Pipeline**: Built using MLIR (Multi-Level Intermediate Representation), the compiler transforms high-level operations through a series of dialects and optimization passes.

3. **Execution Engine**: Responsible for running the compiled code on the target hardware with optimal performance.

```mermaid
flowchart LR
    subgraph "PlaidML Core"
        EDSL["EDSL\nplaidml/edsl"]
        OPS["Operation Library"]
        EXEC["Execution Engine\nplaidml/exec"]
    end

    subgraph "PlaidML Compiler (PMLC)"
        subgraph "MLIR Dialects"
            TILE["Tile Dialect"]
            PXA["PXA Dialect"]
            STDX["StdX Dialect"]
            LLVM["LLVM Dialect"]
        end
        
        PASSES["Optimization Passes"]
    end

    EDSL --> TILE
    TILE --> PXA --> STDX --> LLVM
    OPS --> EDSL
    LLVM --> EXEC
    
    TILE --> PASSES
    PXA --> PASSES
    PASSES --> TILE
    PASSES --> PXA
```

Sources: [README.md:22-32](), [plaidml/__init__.py:17-24](), [plaidml/plaidml_setup.py:12-14]()

## Compilation Pipeline

PlaidML transforms machine learning operations through a multi-stage compilation pipeline:

```mermaid
flowchart TB
    ML["ML Framework Operation"]
    EDSL["PlaidML EDSL"]
    AST["Abstract Syntax Tree"]
    TILE["Tile Dialect (High-level IR)"]
    PXA["PXA Dialect (Parallel Execution)"]
    OPT["Optimization Passes"]
    LLVM["LLVM IR"]
    MC["Machine Code"]
    
    ML --> EDSL --> AST --> TILE --> PXA --> OPT --> LLVM --> MC
    
    subgraph "Optimization Passes"
        HLO["High-Level Optimizations"]
        FUSION["Fusion & Memory Optimization"]
        LL["Low-Level Transformations"]
        BACKEND["Backend-Specific Optimizations"]
    end
    
    OPT --- HLO
    OPT --- FUSION
    OPT --- LL
    OPT --- BACKEND
```

Sources: [README.md:22-32](), [plaidml/plaidml_setup.py:83-98]()

## Framework Integration

PlaidML integrates with several machine learning frameworks, allowing them to run on hardware that might otherwise be unsupported:

```mermaid
flowchart LR
    subgraph "ML Frameworks"
        KERAS["Keras"]
        ONNX["ONNX"]
        NGRAPH["nGraph/OpenVINO"]
    end
    
    subgraph "PlaidML"
        BRIDGE["Framework Bridges"]
        CORE["PlaidML Core"]
    end
    
    KERAS --> BRIDGE
    ONNX --> BRIDGE
    NGRAPH --> BRIDGE
    
    BRIDGE --> CORE
```

Sources: [README.md:53-66]()

## Supported Hardware and Networks

PlaidML currently focuses on x86 CPUs with vectorization support:

- Intel CPUs with AVX2 and AVX512
- AMD CPUs with AVX2 and AVX512

PlaidML has been validated with several popular neural network architectures from Keras:

| Network Type | Validated Networks |
|-------------|-------------------|
| CNNs | Inception v3, ResNet50, VGG19, VGG16, Xception, DenseNet |

Sources: [README.md:124-145]()

## Getting Started

Setting up PlaidML involves:

1. **Installation**: Using conda environment for cross-platform compatibility
2. **Device Configuration**: Running the setup script to select appropriate hardware
3. **Target Selection**: Choosing the compiler configuration that matches your hardware

The `plaidml_setup.py` script guides users through this process, detecting available hardware, allowing selection of default devices and targets, and testing the setup with a simple matrix multiplication.

Sources: [README.md:70-101](), [plaidml/plaidml_setup.py:28-107]()

## Recent Developments

PlaidML has recently been restructured to address performance, programmability, and portability needs. Key improvements include:

- Adoption of MLIR, an extensible compiler infrastructure
- Extensive work on low-level intermediate representations
- Creation of the C++/Python embedded domain-specific language (EDSL)

PlaidML development now occurs on the `plaidml-v1` branch, which serves as a research project to rapidly prototype new compiler optimizations.

Sources: [README.md:11-45]()

---

